"""The everyday edits the detector is tested under: crop, JPEG 75, half size and a screenshot.

These are ordinary degradations, the same kind a photo goes through when shared. Parameters are
drawn from a seed per image, so every run of an evaluation sees the same edited files.
"""

from __future__ import annotations

import hashlib
import io

import numpy as np
from PIL import Image

from synthid_detector.image import U8

CONDITIONS = ("none", "crop", "jpeg75", "half", "screenshot")
SOURCE_JPEG = "src95+"
"""Prefix of a condition applied to the image first saved as JPEG quality 95 with 4:2:0 chroma,
the settings Gemini uses for the JPEG files it serves (the same quantisation tables)."""
ALL_CONDITIONS = CONDITIONS + tuple(SOURCE_JPEG + c for c in CONDITIONS)


def _rng(key: str, condition: str) -> np.random.Generator:
    seed = int(hashlib.sha256(f"{condition}:{key}".encode()).hexdigest()[:15], 16)
    return np.random.default_rng(seed)


def _resized(im: Image.Image, factor: float, method: Image.Resampling) -> Image.Image:
    w, h = max(1, round(im.width * factor)), max(1, round(im.height * factor))
    return im.resize((w, h), method)


def apply(rgb: U8, condition: str, key: str) -> U8:
    """``rgb`` after ``condition``; ``key`` seeds the random parameters."""
    if condition.startswith(SOURCE_JPEG):
        buf = io.BytesIO()
        Image.fromarray(rgb).save(buf, "JPEG", quality=95, subsampling=2, optimize=False)
        rgb = np.asarray(Image.open(buf).convert("RGB"))
        condition = condition[len(SOURCE_JPEG) :]
    im = Image.fromarray(rgb)
    r = _rng(key, condition)
    if condition == "none":
        return rgb
    if condition == "crop":
        keep = float(r.uniform(0.6, 0.95))
        x, y = float(r.uniform(0, 1)), float(r.uniform(0, 1))
        w, h = round(im.width * keep), round(im.height * keep)
        left, top = round((im.width - w) * x), round((im.height - h) * y)
        return np.asarray(im.crop((left, top, left + w, top + h)))
    if condition == "jpeg75":
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=75, subsampling=2, optimize=False)
        return np.asarray(Image.open(buf).convert("RGB"))
    if condition == "half":
        return np.asarray(_resized(im, 0.5, Image.Resampling.BICUBIC))
    if condition == "screenshot":
        scale = float(r.uniform(0.6, 1.4))
        border = int(r.integers(8, 41))
        gray = int(r.integers(0, 256))
        scaled = _resized(im, scale, Image.Resampling.BILINEAR)
        canvas = Image.new("RGB", (scaled.width, scaled.height + border), (gray, gray, gray))
        canvas.paste(scaled, (0, border))
        buf = io.BytesIO()
        canvas.save(buf, "PNG")
        return np.asarray(Image.open(buf).convert("RGB"))
    raise ValueError(f"unknown condition {condition!r}")
