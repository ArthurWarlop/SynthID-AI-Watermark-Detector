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

from synthid_detector.correlate import C64, spectrum
from synthid_detector.image import DOMAINS, F32

MANIFEST = "patterns.json"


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
    info: dict[str, Any] = field(default_factory=dict[str, Any], repr=False)

    @property
    def has_jpeg(self) -> bool:
        return self.jpeg_rgb is not None and self.jpeg_chroma is not None


@dataclass(frozen=True)
class PatternSet:
    patterns: tuple[Pattern, ...]
    pce_threshold: float
    z_threshold: float
    info: dict[str, Any] = field(default_factory=dict[str, Any], repr=False)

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
            jr = jc = None
            if "jpeg_rgb" in z.files and noise:
                jr = (np.conj(spectrum(_f32(z["jpeg_rgb"]))) / noise["log_rgb"]).astype(
                    np.complex64
                )
                jc = (np.conj(spectrum(_f32(z["jpeg_chroma"]))) / noise["log_chroma"]).astype(
                    np.complex64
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
                info={k: v for k, v in entry.items() if k not in {"id", "company", "models"}},
            )
        )
    thresholds = manifest["thresholds"]
    return PatternSet(
        patterns=tuple(patterns),
        pce_threshold=float(thresholds["pce"]),
        z_threshold=float(thresholds["z"]),
        info={k: v for k, v in manifest.items() if k not in {"patterns", "thresholds"}},
    )
