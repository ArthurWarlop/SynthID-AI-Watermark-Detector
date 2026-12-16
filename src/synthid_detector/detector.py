"""The detector: normalise, take residuals, search over shift and scale, apply thresholds."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from PIL import Image

from synthid_detector.correlate import pce_of, whitened_spectrum, whitened_z
from synthid_detector.image import (
    DOMAINS,
    F32,
    HALF,
    MIN_SIDE,
    ImageInput,
    jpeg_domains,
    load_rgb,
    normalise,
)
from synthid_detector.patterns import Pattern, PatternSet, load_patterns

Scale = tuple[float, float]


@dataclass(frozen=True)
class PatternScore:
    pattern: str
    pce: float
    """Best phase-only PCE over every shift and searched scale."""
    scale: Scale
    """(horizontal, vertical) scale at which the best PCE was found."""
    z: float | None
    """Zero-shift whitened z of the JPEG statistic, for patterns that have one."""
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

    def _hit(self, p: Pattern, pce: float, z: float | None) -> bool:
        return pce > self.patterns.pce_threshold or (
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
        if jpeg_ps:
            r, c = jpeg_domains(frame)
            for p in jpeg_ps:
                assert p.jpeg_rgb is not None and p.jpeg_chroma is not None
                zs[p.id] = (whitened_z(r, p.jpeg_rgb) + whitened_z(c, p.jpeg_chroma)) / np.sqrt(2)
        best: dict[str, tuple[float, Scale]] = {
            p.id: (0.0, (1.0, 1.0)) for p in self.patterns.patterns
        }

        def evaluate(scale: Scale) -> float:
            top = 0.0
            for domain, planes in residuals.items():
                white = whitened_spectrum(reframe(planes, scale))
                for p in self.patterns.patterns:
                    if p.domain != domain:
                        continue
                    v = pce_of(white, p.conj_template, HALF)
                    if v > best[p.id][0]:
                        best[p.id] = (v, scale)
                    top = max(top, v)
            return top

        coarse: list[tuple[float, Scale]] = []
        for scale in self.candidates:
            coarse.append((evaluate(scale), scale))
            if self.early_exit and any(
                self._hit(p, best[p.id][0], zs[p.id]) for p in self.patterns.patterns
            ):
                break
        else:
            if self.search:
                self._refine(sorted(coarse, reverse=True)[:3], evaluate)
        return tuple(
            PatternScore(
                pattern=p.id,
                pce=best[p.id][0],
                scale=best[p.id][1],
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
