"""
iso9613 -- ISO 9613-1 / ISO 9613-2 outdoor sound propagation in Python.

Top-level convenience imports.
"""

from .atmospheric import (
    OCTAVE_BAND_FREQUENCIES_HZ,
    absorption_coefficient,
    speed_of_sound,
)
from ._ground import ground_attenuation
from .propagation import (
    A_WEIGHTING_DB,
    Atmosphere,
    PropagationGeometry,
    PropagationResult,
    atmospheric_attenuation,
    barrier_attenuation,
    divergence_attenuation,
    propagate,
)

__version__ = "0.1.0"

__all__ = [
    "OCTAVE_BAND_FREQUENCIES_HZ",
    "A_WEIGHTING_DB",
    "Atmosphere",
    "PropagationGeometry",
    "PropagationResult",
    "absorption_coefficient",
    "atmospheric_attenuation",
    "barrier_attenuation",
    "divergence_attenuation",
    "ground_attenuation",
    "propagate",
    "speed_of_sound",
]
