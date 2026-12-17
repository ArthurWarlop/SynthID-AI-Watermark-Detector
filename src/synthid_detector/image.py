"""Image loading and the residual domains the patterns live in.

Every image is first stretched to 1024 x 1024: the patterns are defined in normalised image
coordinates, so a 2048 px original and its 1024 px downscale line up, and so does a non-square
image once stretched. The residual is the image minus a light Gaussian blur, which keeps the fine
noise (where the watermark is) and drops most of the content.
"""

from __future__ import annotations

import io
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image

SIZE = 1024
"""Side of the normalised frame, in pixels."""

HALF = SIZE // 2
"""Side of the half-resolution domains that the search runs on."""

MIN_SIDE = 256
"""Images with a shorter side than this are too small to carry a usable pattern."""

F32 = NDArray[np.float32]
U8 = NDArray[np.uint8]
ImageInput = str | Path | bytes | bytearray | Image.Image | NDArray[np.uint8]

Image.MAX_IMAGE_PIXELS = 300_000_000


def load_rgb(src: ImageInput) -> U8:
    """Return ``src`` as an RGB ``uint8`` array of shape (H, W, 3)."""
    if isinstance(src, np.ndarray):
        arr = src
    else:
        if isinstance(src, (bytes, bytearray)):
            im = Image.open(io.BytesIO(src))
        elif isinstance(src, Image.Image):
            im = src
        else:
            im = Image.open(src)
        im.load()
        arr = np.asarray(im.convert("RGB"))
    if arr.ndim != 3 or arr.shape[2] != 3:
        raise ValueError(f"expected an RGB image of shape (H, W, 3), got {arr.shape}")
    return np.ascontiguousarray(arr, dtype=np.uint8)


def normalise(rgb: U8) -> U8:
    """Stretch an image to the SIZE x SIZE frame (bicubic), whatever its aspect ratio."""
    if rgb.shape[:2] == (SIZE, SIZE):
        return rgb
    out = Image.fromarray(rgb).resize((SIZE, SIZE), Image.Resampling.BICUBIC)
    return np.asarray(out, dtype=np.uint8)


def gaussian_kernel(sigma: float) -> F32:
    radius = int(3 * sigma + 0.5)
    x = np.arange(-radius, radius + 1, dtype=np.float64)
    k = np.exp(-(x * x) / (2 * sigma * sigma))
    return (k / k.sum()).astype(np.float32)


def blur(x: F32, sigma: float) -> F32:
    """Separable Gaussian blur over the last two axes, with reflect padding."""
    k = gaussian_kernel(sigma)
    r = len(k) // 2
    lead = [(0, 0)] * (x.ndim - 2)
    p = np.pad(x, [*lead, (r, r), (0, 0)], mode="reflect")
    y = np.zeros_like(x)
    for i in range(len(k)):
        y += k[i] * p[..., i : i + x.shape[-2], :]
    p = np.pad(y, [*lead, (0, 0), (r, r)], mode="reflect")
    out = np.zeros_like(x)
    for i in range(len(k)):
        out += k[i] * p[..., :, i : i + x.shape[-1]]
    return out


def _halve(planes: F32) -> F32:
    c, h, w = planes.shape
    return planes.reshape(c, h // 2, 2, w // 2, 2).mean(axis=(2, 4), dtype=np.float32)


def chroma_half(frame: U8, sigma: float = 1.0) -> F32:
    """Cb and Cr at half resolution, minus their blur: shape (2, HALF, HALF)."""
    ycc = np.asarray(Image.fromarray(frame).convert("YCbCr"), dtype=np.float32)[..., 1:]
    planes = _halve(np.ascontiguousarray(ycc.transpose(2, 0, 1)))
    return planes - blur(planes, sigma)


def rgb_half(frame: U8, sigma: float = 1.0) -> F32:
    """R, G and B at half resolution, minus their blur: shape (3, HALF, HALF)."""
    planes = _halve(np.ascontiguousarray(frame.astype(np.float32).transpose(2, 0, 1)))
    return planes - blur(planes, sigma)


def chroma_sigma2(frame: U8) -> F32:
    """Half-size chroma minus its sigma-2 blur, means removed: the matched-filter domain."""
    ycc = np.asarray(Image.fromarray(frame).convert("YCbCr"), dtype=np.float32)[..., 1:]
    c = _halve(np.ascontiguousarray(ycc.transpose(2, 0, 1)))
    c = c - blur(c, 2.0)
    return (c - c.mean(axis=(1, 2), keepdims=True)).astype(np.float32)


def jpeg_domains(frame: U8) -> tuple[F32, F32]:
    """The two domains of the JPEG statistic: full-size RGB and half-size chroma, sigma 2."""
    x = np.ascontiguousarray(frame.astype(np.float32).transpose(2, 0, 1))
    r = x - blur(x, 2.0)
    r -= r.mean(axis=(1, 2), keepdims=True)
    return r, chroma_sigma2(frame)


DOMAINS = {"chroma_half": chroma_half, "rgb_half": rgb_half}
"""Residual domains a pattern can be searched in, by name."""


def trim_border(rgb: U8, tolerance: int = 2, keep: int = 16) -> U8:
    """``rgb`` without the flat rows and columns along its edges (a screenshot's bars or a
    letterbox), unless that would leave fewer than ``keep`` pixels in a dimension."""
    a = rgb.astype(np.int16)

    def run(lines: NDArray[np.int16]) -> int:
        n = 0
        for line in lines:
            if int(np.abs(line - line[0]).max()) > tolerance:
                break
            n += 1
        return n

    cols = a.transpose(1, 0, 2)
    top, bottom, left, right = run(a), run(a[::-1]), run(cols), run(cols[::-1])
    h, w = rgb.shape[:2]
    if top + bottom > h - keep or left + right > w - keep:
        return rgb
    return rgb[top : h - bottom, left : w - right]
