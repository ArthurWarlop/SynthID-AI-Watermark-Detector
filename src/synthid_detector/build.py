"""Learning a pattern from images that carry it.

A fixed pattern is the mean residual of many images that carry it: content varies from image to
image and averages away, while the pattern stays. About 200 images are enough for a clear
template. The part that repeats every 8 pixels of the residual domain is removed: generators and
codecs leave such grids too, and keeping it would match images that do not carry the watermark.

This module only reads images and writes averages. It never alters an image.
"""

from __future__ import annotations

import hashlib
import io
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from synthid_detector.correlate import spectrum
from synthid_detector.image import DOMAINS, F32, ImageInput, jpeg_domains, load_rgb, normalise

PERIOD = 8


def remove_periodic(t: F32, period: int = PERIOD) -> F32:
    """Remove the part of ``t`` (C, N, N) that repeats every ``period`` pixels, and the mean."""
    c, n, _ = t.shape
    tile = t.reshape(c, n // period, period, n // period, period).mean(axis=(1, 3))
    out = t - np.tile(tile, (1, n // period, n // period))
    out -= out.mean(axis=(1, 2), keepdims=True)
    return out.astype(np.float32)


def _jpeg(frame: np.ndarray, key: str) -> np.ndarray:
    quality = 60 + int(hashlib.sha256(key.encode()).hexdigest(), 16) % 36
    buf = io.BytesIO()
    Image.fromarray(frame).save(buf, "JPEG", quality=quality, subsampling=2)
    return np.asarray(Image.open(buf).convert("RGB"))


def pattern_template(images: Iterable[ImageInput], domain: str) -> tuple[F32, int]:
    """Mean residual of ``images`` in ``domain``, periodic part removed; and the image count."""
    acc: F32 | None = None
    n = 0
    for src in images:
        r = DOMAINS[domain](normalise(load_rgb(src)))
        acc = r if acc is None else acc + r
        n += 1
    if acc is None:
        raise ValueError("no images")
    return remove_periodic((acc / n).astype(np.float32)), n


def jpeg_templates(images: Iterable[tuple[str, ImageInput]]) -> tuple[F32, F32, int]:
    """Mean JPEG-domain residuals of keyed images after a JPEG round trip (quality 60 to 95,
    drawn from the key), for the zero-shift JPEG statistic."""
    r_acc: F32 | None = None
    c_acc: F32 | None = None
    n = 0
    for key, src in images:
        r, c = jpeg_domains(_jpeg(normalise(load_rgb(src)), key))
        r_acc = r if r_acc is None else r_acc + r
        c_acc = c if c_acc is None else c_acc + c
        n += 1
    if r_acc is None or c_acc is None:
        raise ValueError("no images")
    return (r_acc / n).astype(np.float32), (c_acc / n).astype(np.float32), n


def jpeg_noise(images: Iterable[tuple[str, ImageInput]]) -> tuple[F32, F32, int]:
    """Log mean power spectra of JPEG-domain residuals of images without the pattern."""
    r_acc: F32 | None = None
    c_acc: F32 | None = None
    n = 0
    for key, src in images:
        r, c = jpeg_domains(_jpeg(normalise(load_rgb(src)), key))
        pr = (np.abs(spectrum(r)) ** 2).astype(np.float32)
        pc = (np.abs(spectrum(c)) ** 2).astype(np.float32)
        r_acc = pr if r_acc is None else r_acc + pr
        c_acc = pc if c_acc is None else c_acc + pc
        n += 1
    if r_acc is None or c_acc is None:
        raise ValueError("no images")
    lr = np.log(r_acc / n + 1e-2).astype(np.float32)
    lc = np.log(c_acc / n + 1e-2).astype(np.float32)
    return lr, lc, n


def save_pattern(path: str | Path, template: F32, jpeg: tuple[F32, F32] | None = None) -> None:
    """Write a pattern file (float16, compressed)."""
    arrays: dict[str, Any] = {"template": template.astype(np.float16)}
    if jpeg is not None:
        arrays["jpeg_rgb"] = jpeg[0].astype(np.float16)
        arrays["jpeg_chroma"] = jpeg[1].astype(np.float16)
    np.savez_compressed(path, **arrays)
