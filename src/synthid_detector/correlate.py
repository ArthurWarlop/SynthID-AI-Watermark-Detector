"""Correlation statistics.

* ``phase_pce``: phase-only correlation of a residual with a template over every circular shift,
  summarised by the peak-to-correlation energy (PCE): the squared peak over the mean squared
  correlation outside an 11 x 11 window around it. Phase-only means the image spectrum is divided
  by its magnitude first, so strong content frequencies do not drown the pattern. Under no match,
  PCE sits around 20 to 40 whatever the image; a match gives hundreds to tens of thousands.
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


def whitened_z(x: F32, matched_filter: C64) -> float:
    """Zero-shift value of the whitened matched filter, over the spread of the correlation map."""
    c = np.asarray(
        sfft.irfft2(spectrum(x) * matched_filter, s=x.shape[-2:], axes=(-2, -1)), dtype=np.float32
    ).sum(axis=0)
    sd = float(np.std(c))
    return float(c[0, 0]) / sd if sd > 0 else 0.0
