"""The detector: normalise, take residuals, search over shift and scale, apply thresholds."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from PIL import Image

from synthid_detector.correlate import (
    C64,
    combined_pce,
    notch_block_lines,
    spectrum,
    whitened_spectrum,
    whitened_z,
)
from synthid_detector.image import (
    DOMAINS,
    F32,
    HALF,
    MIN_SIDE,
    U8,
    ImageInput,
    chroma_sigma2,
    jpeg_domains,
    load_rgb,
    normalise,
    trim_border,
)
from synthid_detector.patterns import Pattern, PatternSet, load_patterns

Scale = tuple[float, float]

NATIVE_SIZES: tuple[tuple[int, int], ...] = (
    # Every model: 1:1
    (1024, 1024),
    # Nano Banana (Gemini 2.5 Flash Image)
    (832, 1248),
    (1248, 832),
    (864, 1184),
    (1184, 864),
    (896, 1152),
    (1152, 896),
    (768, 1344),
    (1344, 768),
    (672, 1536),
    (1536, 672),
    (1024, 1536),
    (1536, 1024),
    # Nano Banana 2 (Gemini 3.1 Flash Image) and Nano Banana Pro (Gemini 3 Pro Image), 1K
    (848, 1264),
    (1264, 848),
    (896, 1200),
    (1200, 896),
    (928, 1152),
    (1152, 928),
    (768, 1376),
    (1376, 768),
    (1584, 672),
    (512, 2048),
    (2048, 512),
    (384, 3072),
    (3072, 384),
    # Nano Banana Pro at 16:9 as found in public image sets
    (1408, 768),
)
"""Output sizes (width, height) of the models covered, at about one megapixel, from Google's image
generation documentation and from public image sets. A crop of an image of one of these sizes
keeps its pixel grid, so it is searched unscaled on a canvas of that size: no resampling, and far
fewer hypotheses than the scale search. A 2K or 4K image is resized back to the size with its
aspect ratio and searched there."""

ASPECT_TOLERANCE = 0.015
"""How far (relative) an image's aspect ratio may be from a native size's to be rescaled to it."""


@dataclass(frozen=True)
class PatternScore:
    pattern: str
    pce: float
    """Best PCE over every shift and searched scale (of the phase-only map, plus the JPEG matched
    filter's map for patterns that combine them)."""
    scale: Scale
    """(horizontal, vertical) scale at which the best PCE was found."""
    native: str | None
    """Native canvas (width x height, "rescaled" when the image was resized back to it) where the
    best PCE was found, if it came from that search."""
    z: float | None
    """Zero-shift whitened z of the JPEG statistic, for patterns that have one (on the image's own
    pixel grid when it has a native size that is not square)."""
    detected: bool


@dataclass(frozen=True)
class Result:
    detected: bool
    pattern: str | None
    company: str | None
    models: tuple[str, ...]
    scores: tuple[PatternScore, ...]
    abstained: str | None = None
    """Why no decision was made (for example, an image that is too small), else None."""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def scale_candidates(step: float = 0.005, low: float = 0.55, high: float = 1.075) -> list[Scale]:
    """Scales searched: isotropic shrinks (crops, which enlarge the content less than the frame)
    from 1 down to ``low``, and one-axis stretches up to ``high`` (screenshot borders)."""
    iso = np.arange(1.0, low - 1e-9, -step)
    up = np.arange(1.0 + step, high + 1e-9, step)
    out: list[Scale] = [(round(float(k), 4), round(float(k), 4)) for k in iso]
    out += [(1.0, round(float(k), 4)) for k in up]
    out += [(round(float(k), 4), 1.0) for k in up]
    return out


def reframe(planes: F32, scale: Scale) -> F32:
    """Resize residual planes by (kx, ky) and place them at the top-left of a HALF x HALF frame."""
    kx, ky = scale
    if (kx, ky) == (1.0, 1.0):
        return planes
    w = max(8, round(HALF * kx))
    h = max(8, round(HALF * ky))
    out = np.zeros((planes.shape[0], HALF, HALF), dtype=np.float32)
    for i, plane in enumerate(planes):
        img = Image.fromarray(plane, mode="F").resize((w, h), Image.Resampling.BILINEAR)
        out[i, : min(h, HALF), : min(w, HALF)] = np.asarray(img)[:HALF, :HALF]
    return out


def _resize_planes(planes: F32, h: int, w: int) -> F32:
    if planes.shape[-2:] == (h, w):
        return planes
    return np.stack(
        [
            np.asarray(Image.fromarray(p, mode="F").resize((w, h), Image.Resampling.BILINEAR))
            for p in planes
        ]
    ).astype(np.float32)


def _resize_noise(noise: F32, h: int, w: int) -> F32:
    """Resample a power spectrum on an rfft grid to the rfft grid of an h x w frame."""
    shifted = np.fft.fftshift(noise, axes=-2)
    out = _resize_planes(shifted, h, w // 2 + 1)
    return np.fft.ifftshift(out, axes=-2)


def _place(planes: F32, h: int, w: int) -> F32:
    out = np.zeros((planes.shape[0], h, w), dtype=np.float32)
    out[:, : planes.shape[1], : planes.shape[2]] = planes[:, :h, :w]
    return out


def _off_square(square: F32, wide: F32, h: int, w: int, *, fixed: bool) -> F32:
    """A pattern's template for an h x w frame that is not square, from the two learned ones, both
    stretched to the frame. With ``fixed``, both are also placed unstretched: each holds a part
    that stretches with the image and a part that stays at fixed pixels, and what does not belong
    to this frame acts as noise. The JPEG filters gain from the fixed part; the phase-only
    template, which gives every frequency the same weight, loses more to the noise."""
    t = _resize_planes(square, h, w) + _resize_planes(wide, h, w)
    if fixed:
        t = t + _place(square, h, w) + _place(wide, h, w)
    return t.astype(np.float32)


class Detector:
    """Offline detector of fixed SynthID-style patterns.

    ``search=False`` skips the scale search: faster, and enough for unmodified, re-encoded or
    shifted images, but not for crops, resizes inside a larger canvas or screenshots.
    """

    def __init__(
        self,
        patterns: PatternSet | None = None,
        *,
        search: bool = True,
        early_exit: bool = True,
        step: float = 0.005,
    ) -> None:
        self.patterns = patterns or load_patterns()
        self.search = search
        self.early_exit = early_exit
        self.candidates = scale_candidates(step) if search else [(1.0, 1.0)]
        self.step = step
        self._filters: dict[tuple[str, int, int], tuple[C64, C64 | None]] = {}
        self._jpeg_filters: dict[tuple[str, int, int], tuple[C64, C64]] = {}

    def _filters_for(self, p: Pattern, h: int, w: int) -> tuple[C64, C64 | None]:
        """The pattern's phase-only template and matched filter for an h x w half-size frame."""
        key = (p.id, h, w)
        if key not in self._filters:
            if (h, w) == (HALF, HALF) or p.template is None:
                self._filters[key] = (p.conj_template, p.jpeg_chroma)
            else:
                if h != w and p.square is not None and p.wide is not None:
                    planes = _off_square(p.square.template, p.wide.template, h, w, fixed=False)
                else:
                    planes = _resize_planes(p.template, h, w)
                t = np.conj(spectrum(planes)).astype(np.complex64)
                mf: C64 | None = None
                if p.jpeg_chroma_template is not None and p.chroma_noise is not None:
                    if h != w and p.square is not None and p.wide is not None:
                        jt = _off_square(p.square.jpeg_chroma, p.wide.jpeg_chroma, h, w, fixed=True)
                    else:
                        jt = _resize_planes(p.jpeg_chroma_template, h, w)
                    noise = _resize_noise(p.chroma_noise, h, w)
                    mf = notch_block_lines(
                        (np.conj(spectrum(jt)) / noise).astype(np.complex64), (h, w)
                    )
                self._filters[key] = (t, mf)
        return self._filters[key]

    def _own_grid_z(self, p: Pattern, rgb: U8) -> float | None:
        """The JPEG statistic on the image's own pixel grid, for an unstretched image of a native
        size that is not square; None when it does not apply. Stretching such an image to a square
        would move its 8 x 8 JPEG blocks and lose the part of the pattern at fixed pixels."""
        h, w = rgb.shape[:2]
        if p.square is None or p.wide is None or h == w or (w, h) not in NATIVE_SIZES:
            return None
        assert p.rgb_noise is not None
        key = (p.id, h, w)
        if key not in self._jpeg_filters:
            t = _off_square(p.square.jpeg_rgb, p.wide.jpeg_rgb, h, w, fixed=True)
            mf = (np.conj(spectrum(t)) / _resize_noise(p.rgb_noise, h, w)).astype(np.complex64)
            chroma = self._filters_for(p, h // 2, w // 2)[1]
            assert chroma is not None
            self._jpeg_filters[key] = (notch_block_lines(mf, (h, w)), chroma)
        r, c = jpeg_domains(rgb)
        fr, fc = self._jpeg_filters[key]
        return (whitened_z(r, fr) + whitened_z(c, fc)) / float(np.sqrt(2))

    def _on_canvas(
        self,
        sub: U8,
        sizes: list[tuple[int, int]],
        label: str,
        best: dict[str, tuple[float, Scale, str | None]],
    ) -> None:
        """Score ``sub`` (even height and width) placed at the top-left of each native canvas."""
        ps = [p for p in self.patterns.patterns if p.native_grid]
        res = {d: DOMAINS[d](sub) for d in sorted({p.domain for p in ps})}
        c2 = chroma_sigma2(sub) if any(p.combine_jpeg for p in ps) else None
        for w, h in sizes:
            hh, hw = h // 2, w // 2
            whites = {d: whitened_spectrum(_place(r, hh, hw)) for d, r in res.items()}
            spec2 = spectrum(_place(c2, hh, hw)) if c2 is not None else None
            for p in ps:
                t, mf = self._filters_for(p, hh, hw)
                v = combined_pce(
                    whites[p.domain], t, (hh, hw), spec2 if p.combine_jpeg else None, mf
                )
                if v > best[p.id][0]:
                    best[p.id] = (v, (1.0, 1.0), label.format(w=w, h=h))

    def _native(self, rgb: U8, best: dict[str, tuple[float, Scale, str | None]]) -> None:
        """Search crops of the NATIVE_SIZES unscaled, over every shift and the four pixel phases."""
        h0, w0 = rgb.shape[:2]
        sizes = [
            (w, h) for w, h in NATIVE_SIZES if w0 <= w and h0 <= h and 2 * w0 >= w and 2 * h0 >= h
        ]
        if not sizes:
            return
        for py in (0, 1):
            for px in (0, 1):
                sub = rgb[py:, px:]
                sub = sub[: sub.shape[0] // 2 * 2, : sub.shape[1] // 2 * 2]
                self._on_canvas(sub, sizes, "{w}x{h}", best)

    def _rescaled(self, rgb: U8, best: dict[str, tuple[float, Scale, str | None]]) -> None:
        """Undo a uniform rescale: trim flat borders (a screenshot's bars), and when the aspect
        ratio left matches a native size's, resize the image back to that size and search it on
        the native grid."""
        sub = trim_border(rgb)
        h0, w0 = sub.shape[:2]
        for w, h in NATIVE_SIZES:
            if (w0, h0) == (w, h) or abs((w0 / h0) / (w / h) - 1) > ASPECT_TOLERANCE:
                continue
            back = np.asarray(Image.fromarray(sub).resize((w, h), Image.Resampling.BICUBIC))
            self._on_canvas(back, [(w, h)], "{w}x{h} rescaled", best)

    def _hit(self, p: Pattern, pce: float, z: float | None) -> bool:
        return pce > self.patterns.pce_threshold(p.id) or (
            z is not None and z > self.patterns.z_threshold
        )

    def scores(self, image: ImageInput) -> tuple[PatternScore, ...] | str:
        """Raw scores per pattern, or the reason for abstaining."""
        rgb = load_rgb(image)
        if min(rgb.shape[:2]) < MIN_SIDE:
            return f"image too small ({rgb.shape[1]} x {rgb.shape[0]}, need {MIN_SIDE} px)"
        frame = normalise(rgb)
        residuals = {d: DOMAINS[d](frame) for d in self.patterns.domains()}
        zs: dict[str, float | None] = {p.id: None for p in self.patterns.patterns}
        jpeg_ps = [p for p in self.patterns.patterns if p.has_jpeg]
        c2: F32 | None = None
        if jpeg_ps:
            r, c2 = jpeg_domains(frame)
            for p in jpeg_ps:
                assert p.jpeg_rgb is not None and p.jpeg_chroma is not None
                z = self._own_grid_z(p, rgb)
                if z is None:
                    z = (whitened_z(r, p.jpeg_rgb) + whitened_z(c2, p.jpeg_chroma)) / np.sqrt(2)
                zs[p.id] = z
        best: dict[str, tuple[float, Scale, str | None]] = {
            p.id: (0.0, (1.0, 1.0), None) for p in self.patterns.patterns
        }

        def found() -> bool:
            return any(self._hit(p, best[p.id][0], zs[p.id]) for p in self.patterns.patterns)

        if self.search and any(p.native_grid for p in self.patterns.patterns):
            self._native(rgb, best)
            self._rescaled(rgb, best)

        def evaluate(scale: Scale) -> float:
            top = 0.0
            spec2 = spectrum(reframe(c2, scale)) if c2 is not None else None
            for domain, planes in residuals.items():
                white = whitened_spectrum(reframe(planes, scale))
                for p in self.patterns.patterns:
                    if p.domain != domain:
                        continue
                    v = combined_pce(
                        white,
                        p.conj_template,
                        (HALF, HALF),
                        spec2 if p.combine_jpeg else None,
                        p.jpeg_chroma,
                    )
                    if v > best[p.id][0]:
                        best[p.id] = (v, scale, None)
                    top = max(top, v)
            return top

        coarse: list[tuple[float, Scale]] = []
        if not (self.early_exit and found()):
            for scale in self.candidates:
                coarse.append((evaluate(scale), scale))
                if self.early_exit and found():
                    break
            else:
                if self.search:
                    self._refine(sorted(coarse, reverse=True)[:3], evaluate)
        return tuple(
            PatternScore(
                pattern=p.id,
                pce=best[p.id][0],
                scale=best[p.id][1],
                native=best[p.id][2],
                z=zs[p.id],
                detected=self._hit(p, best[p.id][0], zs[p.id]),
            )
            for p in self.patterns.patterns
        )

    def _refine(self, top: Iterable[tuple[float, Scale]], evaluate: Any) -> None:
        d = self.step
        for _, (kx, ky) in top:
            for off in (-0.6 * d, -0.4 * d, -0.2 * d, 0.2 * d, 0.4 * d, 0.6 * d):
                if kx == ky:
                    k = min(1.0, kx + off)
                    evaluate((round(k, 4), round(k, 4)))
                elif kx == 1.0:
                    evaluate((1.0, round(max(1.0, ky + off), 4)))
                else:
                    evaluate((round(max(1.0, kx + off), 4), 1.0))

    def detect(self, image: ImageInput) -> Result:
        out = self.scores(image)
        if isinstance(out, str):
            return Result(False, None, None, (), (), abstained=out)
        hits = [s for s in out if s.detected]
        if not hits:
            return Result(False, None, None, (), out)
        best = max(hits, key=lambda s: s.pce)
        p = next(p for p in self.patterns.patterns if p.id == best.pattern)
        return Result(True, p.id, p.company, p.models, out)


def detect(image: ImageInput) -> Result:
    """Detect with the shipped patterns and default settings."""
    return _default().detect(image)


_DEFAULT: list[Detector] = []


def _default() -> Detector:
    if not _DEFAULT:
        _DEFAULT.append(Detector())
    return _DEFAULT[0]
