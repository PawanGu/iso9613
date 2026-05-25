"""
ISO 9613-2 ground attenuation (general method, section 7.3.1).

Implements Table 3 of ISO 9613-2:1996 exactly, including the band-specific
height functions a'(h), b'(h), c'(h), d'(h).

Note on signs: Per the standard, "attenuation" values can be negative,
which means the ground reflection increases the level relative to free
field. This is the standard's convention and is correct.
"""

from __future__ import annotations

import numpy as np

from .atmospheric import OCTAVE_BAND_FREQUENCIES_HZ


def _a_prime(h: float, dp: float) -> float:
    """125 Hz height function a'(h, d_p)."""
    return (
        1.5
        + 3.0 * np.exp(-0.12 * (h - 5) ** 2) * (1 - np.exp(-dp / 50.0))
        + 5.7 * np.exp(-0.09 * h ** 2) * (1 - np.exp(-2.8e-6 * dp ** 2))
    )


def _b_prime(h: float, dp: float) -> float:
    """250 Hz height function b'(h, d_p)."""
    return 1.5 + 8.6 * np.exp(-0.09 * h ** 2) * (1 - np.exp(-dp / 50.0))


def _c_prime(h: float, dp: float) -> float:
    """500 Hz height function c'(h, d_p)."""
    return 1.5 + 14.0 * np.exp(-0.46 * h ** 2) * (1 - np.exp(-dp / 50.0))


def _d_prime(h: float, dp: float) -> float:
    """1000 Hz height function d'(h, d_p)."""
    return 1.5 + 5.0 * np.exp(-0.9 * h ** 2) * (1 - np.exp(-dp / 50.0))


def _A_s_or_A_r(band_index: int, h: float, dp: float, G: float) -> float:
    """
    Source or receiver region contribution A_s (or A_r) per Table 3.

    band_index: 0..7 -> 63, 125, 250, 500, 1000, 2000, 4000, 8000 Hz.
    """
    if band_index == 0:           # 63 Hz: constant
        return -1.5
    if band_index == 1:           # 125 Hz
        return -1.5 + G * _a_prime(h, dp)
    if band_index == 2:           # 250 Hz
        return -1.5 + G * _b_prime(h, dp)
    if band_index == 3:           # 500 Hz
        return -1.5 + G * _c_prime(h, dp)
    if band_index == 4:           # 1000 Hz
        return -1.5 + G * _d_prime(h, dp)
    # 2000, 4000, 8000 Hz
    return -1.5 * (1.0 - G)


def _A_m(band_index: int, dp: float, hs: float, hr: float, Gm: float) -> float:
    """
    Middle region contribution A_m per Table 3.

    A_m = -3 q              for 63 Hz
    A_m = -3 q (1 - G_m)    for >= 125 Hz

    with q = 0 if dp <= 30(hs + hr), else q = 1 - 30(hs + hr)/dp.
    """
    boundary = 30.0 * (hs + hr)
    if dp <= boundary:
        q = 0.0
    else:
        q = 1.0 - boundary / dp
    if band_index == 0:
        return -3.0 * q
    return -3.0 * q * (1.0 - Gm)


def ground_attenuation(
    h_s_m: float,
    h_r_m: float,
    distance_m: float,
    G_source: float = 0.0,
    G_middle: float = 0.0,
    G_receiver: float = 0.0,
    frequencies_hz: np.ndarray = OCTAVE_BAND_FREQUENCIES_HZ,
) -> np.ndarray:
    """
    Octave-band ground attenuation A_gr [dB] (ISO 9613-2 section 7.3.1).

    A_gr = A_s + A_r + A_m, where:
      - A_s depends on source height h_s, dp, and G_s
      - A_r depends on receiver height h_r, dp, and G_r
      - A_m depends on dp, hs+hr, and G_m

    Ground factor convention:
      G = 0 : hard (water, asphalt, concrete, compacted ground)
      G = 1 : porous (grass, vegetation)
      0 < G < 1 : mixed (fraction porous)

    Returns
    -------
    A_gr : ndarray
        Per-octave-band ground attenuation [dB]. Negative values denote
        amplification due to ground reflection coherence; this is the
        standard's convention.
    """
    dp = float(distance_m)
    f = np.asarray(frequencies_hz, dtype=float)
    n_bands = len(f)

    A_gr = np.zeros(n_bands)
    for i in range(n_bands):
        A_s = _A_s_or_A_r(i, h_s_m, dp, G_source)
        A_r = _A_s_or_A_r(i, h_r_m, dp, G_receiver)
        A_m = _A_m(i, dp, h_s_m, h_r_m, G_middle)
        A_gr[i] = A_s + A_r + A_m
    return A_gr
