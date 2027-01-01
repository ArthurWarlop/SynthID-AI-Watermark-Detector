"""Correlation statistics.

* ``phase_pce``: phase-only correlation of a residual with a template over every circular shift,
  summarised by the peak-to-correlation energy (PCE): the squared peak over the mean squared
  correlation outside an 11 x 11 window around it. Phase-only means the image spectrum is divided
  by its magnitude first, so strong content frequencies do not drown the pattern. Under no match,
  PCE sits around 20 to 40 whatever the image; a match gives hundreds to tens of thousands.
* ``combined_pce``: for patterns with a JPEG filter, the phase-only map and the whitened matched
  filter map, each divided by its spread, are summed before the PCE. The phase-only map carries
  clean images; the matched filter carries the low and middle frequencies that survive JPEG. The
  matched-filter map is standardised separately at each shift modulo 8 (see ``grid_standardised``).
* ``whitened_z``: a whitened matched filter read at zero shift only, in units of the spread of the
  whole correlation map. It survives JPEG better than the PCE search, but only when the image has
  not been moved, cropped or resized.
"""

from __future__ import annotations

import numpy as np
import scipy.fft as sfft
from numpy.typing import NDArray

from synthid_detector.image import F32

C64 = NDArray[np.complex64]


def spectrum(x: F32) -> C64:
    """Real 2-D FFT over the last two axes, in single precision."""
    return np.asarray(sfft.rfft2(x, axes=(-2, -1)), dtype=np.complex64)


def pce(c: F32, radius: int = 5) -> float:
    """Peak-to-correlation energy of a correlation map; 0 when its peak is not positive."""
    h, w = c.shape
    i = int(np.argmax(c))
    dy, dx = divmod(i, w)
    peak = float(c[dy, dx])
    if peak <= 0:
        return 0.0
    mask = np.ones_like(c, dtype=bool)
    rows = [(dy + k) % h for k in range(-radius, radius + 1)]
    cols = [(dx + k) % w for k in range(-radius, radius + 1)]
    mask[np.ix_(rows, cols)] = False
    energy = float(np.mean(np.square(c[mask], dtype=np.float64)))
    return peak * peak / energy if energy > 0 else 0.0


def whitened_spectrum(x: F32) -> C64:
    """Spectrum of ``x`` (C, N, N), mean removed, divided by its magnitude summed over channels."""
    x = x - x.mean(axis=(1, 2), keepdims=True)
    f = spectrum(x)
    mag = np.sqrt(np.sum(np.abs(f) ** 2, axis=0, keepdims=True)) + 1e-6
    return (f / mag).astype(np.complex64)


def pce_of(white: C64, conj_template: C64, n: int) -> float:
    """PCE of the correlation of a ``whitened_spectrum`` with a template, for N = ``n``."""
    c = np.asarray(
        sfft.irfft2(white * conj_template, s=(n, n), axes=(-2, -1)), dtype=np.float32
    ).sum(axis=0)
    return pce(c)


def phase_pce(x: F32, conj_template: C64) -> float:
    """PCE of the phase-only correlation of residual ``x`` (C, N, N) with a template.

    ``conj_template`` is the complex conjugate of the template's ``spectrum``.
    """
    return pce_of(whitened_spectrum(x), conj_template, x.shape[-1])


def notch_block_lines(filt: C64, shape: tuple[int, int], period: int = 8) -> C64:
    """``filt`` (an rfft2 grid for a frame of ``shape``) with every frequency that is a multiple of
    1/``period`` cycles per pixel along either axis set to zero. JPEG's 8 x 8 block edges put
    their energy on these lines, and on the native grid every JPEG shares their position, so a
    filter learned from JPEG-compressed images would otherwise answer to any JPEG."""
    h, w = shape
    if h % period or w % period:
        return filt
    out = filt.copy()
    out[..., :: h // period, :] = 0
    out[..., :, :: w // period] = 0
    return out


def remove_periodic(t: F32, period: int = 8) -> F32:
    """Remove the part of ``t`` (C, H, W) that repeats every ``period`` pixels, and the mean."""
    c, h, w = t.shape
    tile = t.reshape(c, h // period, period, w // period, period).mean(axis=(1, 3))
    out = t - np.tile(tile, (1, h // period, w // period))
    out -= out.mean(axis=(1, 2), keepdims=True)
    return out.astype(np.float32)


def whitened_z(x: F32, matched_filter: C64) -> float:
    """Zero-shift value of the whitened matched filter, over the spread of the correlation map."""
    c = np.asarray(
        sfft.irfft2(spectrum(x) * matched_filter, s=x.shape[-2:], axes=(-2, -1)), dtype=np.float32
    ).sum(axis=0)
    sd = float(np.std(c))
    return float(c[0, 0]) / sd if sd > 0 else 0.0


def _map(spec: C64, filt: C64, shape: tuple[int, int]) -> F32:
    return np.asarray(sfft.irfft2(spec * filt, s=shape, axes=(-2, -1)), dtype=np.float32).sum(
        axis=0
    )


def grid_standardised(c: F32, period: int = 8) -> F32:
    """``c`` with each class of shifts modulo ``period`` (in both axes) brought to zero mean and
    unit spread on its own. After JPEG, a matched filter answers more strongly at shifts where two
    8 x 8 block grids line up; this judges those shifts against their own noise level."""
    h, w = c.shape
    if h % period or w % period:
        sd = float(np.std(c))
        return (c / sd).astype(np.float32) if sd > 0 else c
    v = c.reshape(h // period, period, w // period, period)
    m = v.mean(axis=(0, 2), keepdims=True)
    sd = v.std(axis=(0, 2), keepdims=True)
    return ((v - m) / np.where(sd > 0, sd, 1.0)).reshape(h, w).astype(np.float32)


def combined_pce(
    white: C64,
    conj_template: C64,
    shape: tuple[int, int],
    spec2: C64 | None = None,
    matched_filter: C64 | None = None,
) -> float:
    """PCE of the phase-only map, plus the grid-standardised matched-filter map when both of its
    inputs are given."""
    a = _map(white, conj_template, shape)
    if spec2 is None or matched_filter is None:
        return pce(a)
    b = _map(spec2, matched_filter, shape)
    sa = float(np.std(a))
    if sa <= 0 or float(np.std(b)) <= 0:
        return pce(a)
    return pce(((a / sa) + grid_standardised(b)).astype(np.float32))
