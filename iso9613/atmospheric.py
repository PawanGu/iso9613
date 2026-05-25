"""
Atmospheric absorption coefficient per ISO 9613-1:1993.

Computes the pure-tone atmospheric absorption coefficient ``alpha`` [dB/m]
as a function of frequency, temperature, relative humidity, and ambient
pressure. The coefficient is the sum of a classical/rotational term plus
contributions from the molecular vibrational relaxation of oxygen and
nitrogen.

References
----------
ISO 9613-1:1993, "Acoustics -- Attenuation of sound during propagation
outdoors -- Part 1: Calculation of the absorption of sound by the
atmosphere."

Cross-checked against the reference implementation in the Universite
Gustave Eiffel acoustic-toolbox package and the tables given in the
standard.
"""

from __future__ import annotations

import numpy as np

# Reference conditions defined in ISO 9613-1
T_REF = 293.15            # Reference temperature (K), 20 deg C
T_01 = 273.16             # Triple-point isotherm temperature (K)
P_REF = 101.325           # Reference ambient pressure (kPa)
SOUND_SPEED_REF = 343.2   # Speed of sound at T_REF (m/s)

# Standard octave-band center frequencies used in ISO 9613-2
OCTAVE_BAND_FREQUENCIES_HZ = np.array(
    [63.0, 125.0, 250.0, 500.0, 1000.0, 2000.0, 4000.0, 8000.0]
)


def speed_of_sound(temperature_c: float) -> float:
    """Speed of sound in air [m/s] from ambient temperature [deg C]."""
    T = temperature_c + 273.15
    return SOUND_SPEED_REF * np.sqrt(T / T_REF)


def _saturation_pressure_kpa(temperature_k: float) -> float:
    """Saturation vapor pressure [kPa], ISO 9613-1 eq. B.1."""
    C = -6.8346 * (T_01 / temperature_k) ** 1.261 + 4.6151
    return P_REF * 10.0 ** C


def _molar_humidity(
    relative_humidity_pct: float,
    temperature_k: float,
    pressure_kpa: float,
) -> float:
    """Molar concentration of water vapor h [%] per ISO 9613-1."""
    p_sat = _saturation_pressure_kpa(temperature_k)
    return relative_humidity_pct * p_sat / pressure_kpa


def absorption_coefficient(
    frequency_hz,
    temperature_c: float = 15.0,
    relative_humidity_pct: float = 70.0,
    pressure_kpa: float = P_REF,
):
    """
    Atmospheric absorption coefficient alpha in dB/m.

    Parameters
    ----------
    frequency_hz : float or ndarray
        Frequency in Hz.
    temperature_c : float, default 15
        Ambient temperature in degrees Celsius.
    relative_humidity_pct : float, default 70
        Relative humidity in %.
    pressure_kpa : float, default 101.325
        Ambient pressure in kPa (sea level by default).

    Returns
    -------
    alpha : float or ndarray
        Pure-tone atmospheric absorption coefficient in dB/m.
    """
    f = np.asarray(frequency_hz, dtype=float)
    T = temperature_c + 273.15
    p_a = pressure_kpa

    h = _molar_humidity(relative_humidity_pct, T, p_a)

    # Relaxation frequencies (Hz) per ISO 9613-1 eqs. 3 and 4
    f_rO = (p_a / P_REF) * (
        24.0 + 4.04e4 * h * (0.02 + h) / (0.391 + h)
    )
    f_rN = (
        (p_a / P_REF)
        * (T / T_REF) ** -0.5
        * (9.0 + 280.0 * h * np.exp(-4.170 * ((T / T_REF) ** (-1.0 / 3.0) - 1)))
    )

    # Pure-tone absorption coefficient in dB/m (ISO 9613-1 eq. 5)
    alpha = (
        8.686
        * f ** 2
        * (
            1.84e-11 * (P_REF / p_a) * (T / T_REF) ** 0.5
            + (T / T_REF) ** -2.5
            * (
                0.01275
                * np.exp(-2239.1 / T)
                * (f_rO + f ** 2 / f_rO) ** -1
                + 0.1068
                * np.exp(-3352.0 / T)
                * (f_rN + f ** 2 / f_rN) ** -1
            )
        )
    )
    return alpha
