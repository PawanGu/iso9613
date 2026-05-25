"""
Outdoor sound propagation per ISO 9613-2:1996.

Implements the engineering method for calculating the attenuation of sound
during outdoor propagation. The standard predicts the equivalent continuous
A-weighted sound pressure level downwind from a point source over flat or
gently undulating terrain.

The total attenuation A from source to receiver (per octave band) is:

    A = A_div + A_atm + A_gr + A_bar + A_misc              (eq. 4)

where
    A_div   geometric divergence (spherical spreading)
    A_atm   atmospheric absorption (uses ISO 9613-1)
    A_gr    ground effect
    A_bar   barrier (screen) attenuation
    A_misc  miscellaneous (foliage, industrial sites, housing); not
            implemented in v0.1.

The receiver octave-band level is

    L_p = L_w + D_c - A                                    (eq. 3)

where L_w is the source sound power level and D_c the directivity
correction.

This module covers A_div, A_atm (via ISO 9613-1), the general-method
A_gr (Table 3), and the screen attenuation A_bar for a single thin
barrier with optional ground-effect subtraction (eq. 12).

References
----------
ISO 9613-2:1996, "Acoustics -- Attenuation of sound during propagation
outdoors -- Part 2: General method of calculation."
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .atmospheric import (
    OCTAVE_BAND_FREQUENCIES_HZ,
    absorption_coefficient,
    speed_of_sound,
)
from ._ground import ground_attenuation


# ---------------------------------------------------------------------------
# Geometric divergence
# ---------------------------------------------------------------------------

def divergence_attenuation(distance_m):
    """
    Geometric divergence attenuation A_div [dB] for a point source.

    ISO 9613-2 eq. 7:
        A_div = 20 log10(d / d_0) + 11   with d_0 = 1 m.
    """
    d = np.asarray(distance_m, dtype=float)
    return 20.0 * np.log10(d) + 11.0


# ---------------------------------------------------------------------------
# Atmospheric absorption (wraps ISO 9613-1)
# ---------------------------------------------------------------------------

def atmospheric_attenuation(
    distance_m,
    frequency_hz,
    temperature_c: float = 15.0,
    relative_humidity_pct: float = 70.0,
    pressure_kpa: float = 101.325,
):
    """
    Atmospheric absorption attenuation A_atm = alpha * d [dB] (eq. 8).
    """
    alpha = absorption_coefficient(
        frequency_hz, temperature_c, relative_humidity_pct, pressure_kpa
    )
    d = np.asarray(distance_m, dtype=float)
    return alpha * d


# ---------------------------------------------------------------------------
# Barrier / screen attenuation (section 7.4 of ISO 9613-2)
# ---------------------------------------------------------------------------

def barrier_attenuation(
    path_difference_m: float,
    frequencies_hz: np.ndarray = OCTAVE_BAND_FREQUENCIES_HZ,
    temperature_c: float = 15.0,
    K_met: float = 1.0,
    A_gr_without_barrier: np.ndarray | None = None,
) -> np.ndarray:
    """
    Octave-band barrier (screen) attenuation A_bar [dB] for a single thin
    screen between source and receiver.

    The path difference z = (a + b) - d where a is the source-to-edge
    distance, b the edge-to-receiver distance and d the direct line
    (positive when the barrier blocks the direct path; <= 0 when the
    direct line clears the edge).

    ISO 9613-2 eq. 14:
        D_z = 10 log10(3 + (C_2 / lambda) C_3 z K_met)   [dB]

    with C_2 = 20 (thin screen with ground effect via subtraction) and
    C_3 = 1 (single diffraction).

    Then A_bar = max(D_z - A_gr, 0), capped at 20 dB per ISO 9613-2.
    """
    z = float(path_difference_m)
    f = np.asarray(frequencies_hz, dtype=float)
    c = speed_of_sound(temperature_c)
    wavelength = c / f
    C2, C3 = 20.0, 1.0

    if z <= 0:
        return np.zeros_like(f)

    D_z = 10.0 * np.log10(3.0 + (C2 / wavelength) * C3 * z * K_met)
    D_z = np.minimum(D_z, 20.0)

    if A_gr_without_barrier is None:
        A_bar = np.maximum(D_z, 0.0)
    else:
        A_bar = np.maximum(D_z - np.asarray(A_gr_without_barrier), 0.0)
    return A_bar


# ---------------------------------------------------------------------------
# A-weighting (IEC 61672-1, octave-band centres 63..8000 Hz)
# ---------------------------------------------------------------------------

A_WEIGHTING_DB = np.array(
    [-26.2, -16.1, -8.6, -3.2, 0.0, 1.2, 1.0, -1.1]
)


# ---------------------------------------------------------------------------
# High-level propagation calculation
# ---------------------------------------------------------------------------

@dataclass
class PropagationGeometry:
    """Geometry of a source-receiver pair over the ground."""
    source_height_m: float
    receiver_height_m: float
    distance_m: float              # horizontal distance dp
    G_source: float = 0.0
    G_middle: float = 0.0
    G_receiver: float = 0.0
    barrier_path_difference_m: float = 0.0   # 0 = no barrier


@dataclass
class Atmosphere:
    """Atmospheric conditions."""
    temperature_c: float = 15.0
    relative_humidity_pct: float = 70.0
    pressure_kpa: float = 101.325


@dataclass
class PropagationResult:
    """Octave-band attenuation breakdown from source to receiver."""
    frequencies_hz: np.ndarray
    A_div: np.ndarray
    A_atm: np.ndarray
    A_gr: np.ndarray
    A_bar: np.ndarray
    A_total: np.ndarray

    def receiver_band_levels(self, Lw_band_db: np.ndarray) -> np.ndarray:
        """Octave-band receiver levels [dB] from band-wise source power L_w."""
        return Lw_band_db - self.A_total

    def receiver_LAeq(self, Lw_band_db: np.ndarray) -> float:
        """Total A-weighted equivalent receiver level [dB(A)]."""
        L_band = Lw_band_db - self.A_total + A_WEIGHTING_DB
        return 10.0 * np.log10(np.sum(10.0 ** (L_band / 10.0)))


def propagate(
    geometry: PropagationGeometry,
    atmosphere: Atmosphere | None = None,
    frequencies_hz: np.ndarray = OCTAVE_BAND_FREQUENCIES_HZ,
) -> PropagationResult:
    """
    Compute octave-band attenuation from source to receiver per ISO 9613-2.

    Returns
    -------
    PropagationResult
        Per-band attenuation breakdown and helpers for receiver levels.
    """
    if atmosphere is None:
        atmosphere = Atmosphere()

    d = geometry.distance_m
    f = np.asarray(frequencies_hz, dtype=float)

    A_div = np.full_like(f, divergence_attenuation(d))
    A_atm = atmospheric_attenuation(
        d, f,
        atmosphere.temperature_c,
        atmosphere.relative_humidity_pct,
        atmosphere.pressure_kpa,
    )
    A_gr = ground_attenuation(
        geometry.source_height_m,
        geometry.receiver_height_m,
        d,
        geometry.G_source,
        geometry.G_middle,
        geometry.G_receiver,
        f,
    )
    if geometry.barrier_path_difference_m > 0:
        A_bar = barrier_attenuation(
            geometry.barrier_path_difference_m,
            f,
            atmosphere.temperature_c,
            A_gr_without_barrier=A_gr,
        )
    else:
        A_bar = np.zeros_like(f)

    A_total = A_div + A_atm + A_gr + A_bar
    return PropagationResult(
        frequencies_hz=f,
        A_div=A_div,
        A_atm=A_atm,
        A_gr=A_gr,
        A_bar=A_bar,
        A_total=A_total,
    )
