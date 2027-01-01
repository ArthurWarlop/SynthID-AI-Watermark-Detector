"""The shipped pattern files and their manifest.

``patterns/patterns.json`` lists every pattern: which company and models it covers, the residual
domain it lives in, the file holding it, that file's SHA-256, and where it was learned from. Files
are checked against their SHA-256 when loaded.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from functools import cache
from importlib import resources
from pathlib import Path
from typing import Any

import numpy as np

from synthid_detector.correlate import C64, notch_block_lines, remove_periodic, spectrum
from synthid_detector.image import DOMAINS, F32, HALF

MANIFEST = "patterns.json"


@dataclass(frozen=True)
class Templates:
    """A pattern's templates in image space, each without its 8-pixel periodic part."""

    template: F32 = field(repr=False)
    jpeg_rgb: F32 = field(repr=False)
    jpeg_chroma: F32 = field(repr=False)


@dataclass(frozen=True)
class Pattern:
    """One fixed watermark pattern, as learned from public images."""

    id: str
    company: str
    models: tuple[str, ...]
    domain: str
    conj_template: C64 = field(repr=False)
    jpeg_rgb: C64 | None = field(default=None, repr=False)
    jpeg_chroma: C64 | None = field(default=None, repr=False)
    template: F32 | None = field(default=None, repr=False)
    """The template in image space, for resampling to other frame sizes."""
    jpeg_chroma_template: F32 | None = field(default=None, repr=False)
    chroma_noise: F32 | None = field(default=None, repr=False)
    """Power spectrum of JPEG-compressed negatives in the chroma domain (HALF x HALF//2+1)."""
    rgb_noise: F32 | None = field(default=None, repr=False)
    """The same in the full-resolution RGB domain (SIZE x SIZE//2+1)."""
    square: Templates | None = field(default=None, repr=False)
    wide: Templates | None = field(default=None, repr=False)
    """The templates learned on square images and on wide ones, for patterns that have both. Part
    of such a pattern stretches with the image and part stays at fixed pixels from the top-left
    corner, so a frame that is not square takes its templates from both (see detector.py)."""
    combine_jpeg: bool = False
    """Add the JPEG matched filter's map to the phase-only map before taking the PCE."""
    native_grid: bool = False
    """The pattern sits on the pixel grid of the NATIVE_SIZES outputs, so crops and uniformly
    rescaled copies of those outputs are also searched on that grid."""
    info: dict[str, Any] = field(default_factory=dict[str, Any], repr=False)

    @property
    def has_jpeg(self) -> bool:
        return self.jpeg_rgb is not None and self.jpeg_chroma is not None


@dataclass(frozen=True)
class PatternSet:
    patterns: tuple[Pattern, ...]
    pce_thresholds: dict[str, float]
    """PCE threshold per pattern id."""
    z_threshold: float
    info: dict[str, Any] = field(default_factory=dict[str, Any], repr=False)

    def pce_threshold(self, pattern: str) -> float:
        return self.pce_thresholds[pattern]

    def domains(self) -> list[str]:
        return sorted({p.domain for p in self.patterns})


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _verified(folder: Path, name: str, digest: str) -> Path:
    path = folder / name
    actual = sha256_file(path)
    if actual != digest:
        raise ValueError(f"{name}: SHA-256 {actual} does not match the manifest ({digest})")
    return path


def _f32(a: Any) -> F32:
    return np.asarray(a, dtype=np.float32)


def load_patterns(folder: str | Path | None = None) -> PatternSet:
    """Load and verify the pattern set in ``folder`` (default: the one shipped in the package)."""
    if folder is None:
        return _shipped()
    return _load(Path(folder))


@cache
def _shipped() -> PatternSet:
    with resources.as_file(resources.files("synthid_detector") / "patterns") as folder:
        return _load(Path(folder))


def _load(folder: Path) -> PatternSet:
    manifest: dict[str, Any] = json.loads((folder / MANIFEST).read_text())
    noise: dict[str, F32] = {}
    if "jpeg_noise" in manifest:
        entry = manifest["jpeg_noise"]
        with np.load(_verified(folder, entry["file"], entry["sha256"])) as z:
            noise = {k: np.exp(_f32(z[k])) for k in ("log_rgb", "log_chroma")}
    patterns: list[Pattern] = []
    for entry in manifest["patterns"]:
        if entry["domain"] not in DOMAINS:
            raise ValueError(f"{entry['id']}: unknown domain {entry['domain']!r}")
        with np.load(_verified(folder, entry["file"], entry["sha256"])) as z:
            template = _f32(z["template"])
            jr = jc = jct = None
            square = wide = None
            if "jpeg_rgb" in z.files and noise:
                jr = notch_block_lines(
                    (np.conj(spectrum(_f32(z["jpeg_rgb"]))) / noise["log_rgb"]).astype(
                        np.complex64
                    ),
                    (HALF, HALF),
                )
                jct = _f32(z["jpeg_chroma"])
                jc = notch_block_lines(
                    (np.conj(spectrum(jct)) / noise["log_chroma"]).astype(np.complex64),
                    (HALF, HALF),
                )
                if "wide" in entry:
                    square = Templates(
                        remove_periodic(template),
                        remove_periodic(_f32(z["jpeg_rgb"])),
                        remove_periodic(jct),
                    )
                    part = entry["wide"]
                    with np.load(_verified(folder, part["file"], part["sha256"])) as zw:
                        wide = Templates(
                            *(_f32(zw[k]) for k in ("template", "jpeg_rgb", "jpeg_chroma"))
                        )
        patterns.append(
            Pattern(
                id=entry["id"],
                company=entry["company"],
                models=tuple(entry["models"]),
                domain=entry["domain"],
                conj_template=np.conj(spectrum(template)).astype(np.complex64),
                jpeg_rgb=jr,
                jpeg_chroma=jc,
                template=template,
                jpeg_chroma_template=jct,
                chroma_noise=noise.get("log_chroma") if jct is not None else None,
                rgb_noise=noise.get("log_rgb") if square is not None else None,
                square=square,
                wide=wide,
                combine_jpeg=bool(entry.get("combine_jpeg", False)) and jc is not None,
                native_grid=bool(entry.get("native_grid", False)),
                info={
                    k: v
                    for k, v in entry.items()
                    if k not in {"id", "company", "models", "combine_jpeg", "native_grid"}
                },
            )
        )
    thresholds = manifest["thresholds"]
    pce = thresholds["pce"]
    if isinstance(pce, dict):
        per: dict[str, Any] = pce
        missing = [p.id for p in patterns if p.id not in per]
        if missing:
            raise ValueError(f"no PCE threshold for {', '.join(missing)}")
        pce_thresholds = {p.id: float(per[p.id]) for p in patterns}
    else:
        pce_thresholds = {p.id: float(pce) for p in patterns}
    return PatternSet(
        patterns=tuple(patterns),
        pce_thresholds=pce_thresholds,
        z_threshold=float(thresholds["z"]),
        info={k: v for k, v in manifest.items() if k not in {"patterns", "thresholds"}},
    )
