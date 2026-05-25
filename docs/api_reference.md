# API reference

This page documents every public function and class in the package.
All public names are accessible as `from iso9613 import X`.

## Constants

### `OCTAVE_BAND_FREQUENCIES_HZ`

A NumPy array of the eight octave-band centre frequencies used by
ISO 9613:

```python
array([  63., 125., 250., 500., 1000., 2000., 4000., 8000.])
```

### `A_WEIGHTING_DB`

A NumPy array of A-weighting values (IEC 61672-1) at those eight band
centres, in dB:

```python
array([-26.2, -16.1,  -8.6,  -3.2,   0.0,   1.2,   1.0,  -1.1])
```

## Atmospheric absorption

### `absorption_coefficient(frequency_hz, temperature_c=15.0, relative_humidity_pct=70.0, pressure_kpa=101.325)`

Returns the pure-tone atmospheric absorption coefficient `α` in dB/m,
computed per ISO 9613-1:1993.

**Parameters**

- `frequency_hz` (float or ndarray) — Frequency in Hz. Vectorised.
- `temperature_c` (float) — Ambient temperature in degrees Celsius.
- `relative_humidity_pct` (float) — Relative humidity in %.
- `pressure_kpa` (float) — Ambient pressure in kPa. Default 101.325.

**Returns**

- `alpha` (float or ndarray) — Absorption coefficient in dB/m.

**Example**

```python
from iso9613 import absorption_coefficient, OCTAVE_BAND_FREQUENCIES_HZ

alpha = absorption_coefficient(OCTAVE_BAND_FREQUENCIES_HZ, 10.0, 70.0)
# alpha in dB/m. Multiply by 1000 to get dB/km.
```

### `speed_of_sound(temperature_c)`

Returns the speed of sound in air (m/s) at temperature `temperature_c`
in degrees Celsius. Uses the ISO 9613-1 reference formula
`c = 343.2 · sqrt(T / 293.15)`.

## Propagation components

### `divergence_attenuation(distance_m)`

Geometric divergence attenuation `A_div` in dB for a point source.
Implements ISO 9613-2 eq. 7:

```
A_div = 20 · log10(d / 1 m) + 11
```

Vectorised over `distance_m`.

### `atmospheric_attenuation(distance_m, frequency_hz, temperature_c=15.0, relative_humidity_pct=70.0, pressure_kpa=101.325)`

Atmospheric absorption attenuation `A_atm = α · d` in dB. A thin wrapper
around `absorption_coefficient`. Returns a scalar for scalar inputs, an
ndarray for ndarray frequency input.

### `ground_attenuation(h_s_m, h_r_m, distance_m, G_source=0.0, G_middle=0.0, G_receiver=0.0, frequencies_hz=OCTAVE_BAND_FREQUENCIES_HZ)`

Octave-band ground attenuation `A_gr` in dB per the ISO 9613-2 general
method (§7.3.1, Table 3).

**Parameters**

- `h_s_m`, `h_r_m` (float) — Source and receiver heights above local
  ground (m).
- `distance_m` (float) — Horizontal source-to-receiver distance `d_p` (m).
- `G_source`, `G_middle`, `G_receiver` (float in [0, 1]) — Ground
  factors for the three regions. `G = 0` is fully hard, `G = 1` is fully
  porous.
- `frequencies_hz` (ndarray) — Band centre frequencies. Defaults to the
  standard octave bands 63–8000 Hz.

**Returns**

- `A_gr` (ndarray) — Per-band ground attenuation in dB. Negative values
  denote ground-reflection amplification relative to free-field; this is
  the standard's convention and is correct.

### `barrier_attenuation(path_difference_m, frequencies_hz=OCTAVE_BAND_FREQUENCIES_HZ, temperature_c=15.0, K_met=1.0, A_gr_without_barrier=None)`

Octave-band barrier attenuation `A_bar` in dB for a single thin screen
between source and receiver (ISO 9613-2 §7.4, eq. 14).

**Parameters**

- `path_difference_m` (float) — Path difference `z = (a + b) − d` in
  metres. Positive when the barrier blocks the line of sight; ≤ 0 means
  no screening and the function returns zeros.
- `frequencies_hz` (ndarray) — Band centre frequencies.
- `temperature_c` (float) — Used to compute the wavelength `λ = c / f`.
- `K_met` (float) — Meteorological correction (default 1.0).
- `A_gr_without_barrier` (ndarray, optional) — Ground attenuation
  computed without the barrier; subtracted from `D_z` per eq. 12. If
  `None`, treated as zero.

**Returns**

- `A_bar` (ndarray) — Per-band screening attenuation in dB, ≥ 0, capped
  at 20 dB per the standard.

## High-level interface

### `class Atmosphere`

Dataclass holding atmospheric conditions:

```python
@dataclass
class Atmosphere:
    temperature_c: float = 15.0
    relative_humidity_pct: float = 70.0
    pressure_kpa: float = 101.325
```

### `class PropagationGeometry`

Dataclass holding the source-receiver geometry:

```python
@dataclass
class PropagationGeometry:
    source_height_m: float
    receiver_height_m: float
    distance_m: float                      # horizontal distance d_p
    G_source: float = 0.0
    G_middle: float = 0.0
    G_receiver: float = 0.0
    barrier_path_difference_m: float = 0.0    # 0 = no barrier
```

### `class PropagationResult`

Returned by `propagate`. Holds the per-octave-band attenuation
breakdown:

```python
@dataclass
class PropagationResult:
    frequencies_hz: ndarray
    A_div:   ndarray
    A_atm:   ndarray
    A_gr:    ndarray
    A_bar:   ndarray
    A_total: ndarray
```

**Methods**

- `receiver_band_levels(Lw_band_db)` — Returns the per-band receiver
  sound pressure levels in dB, given a per-band source power array.
- `receiver_LAeq(Lw_band_db)` — Returns the A-weighted equivalent
  receiver level in dB(A) as a single float, computed by energetic
  summation across bands after applying `A_WEIGHTING_DB`.

### `propagate(geometry, atmosphere=None, frequencies_hz=OCTAVE_BAND_FREQUENCIES_HZ)`

Top-level entry point. Computes octave-band attenuation from source to
receiver per ISO 9613-2.

**Parameters**

- `geometry` (`PropagationGeometry`) — Source-receiver geometry and
  ground properties.
- `atmosphere` (`Atmosphere`, optional) — Atmospheric conditions.
  Defaults to 15 °C, 70 % RH, 101.325 kPa.
- `frequencies_hz` (ndarray) — Band centre frequencies. Defaults to
  the standard octave bands.

**Returns**

- `PropagationResult` — Per-band attenuation breakdown.

**Example**

```python
import numpy as np
from iso9613 import (
    PropagationGeometry, Atmosphere, propagate,
    OCTAVE_BAND_FREQUENCIES_HZ,
)

geom = PropagationGeometry(
    source_height_m=4.0, receiver_height_m=1.5, distance_m=500.0,
    G_source=0.5, G_middle=1.0, G_receiver=1.0,
)
atm = Atmosphere(temperature_c=10.0, relative_humidity_pct=70.0)

result = propagate(geom, atm)

Lw = np.array([95., 96., 98., 100., 102., 101., 99., 95.])
print(f"L_Aeq at receiver = {result.receiver_LAeq(Lw):.1f} dB(A)")
print("Per-band attenuation:")
for i, f in enumerate(OCTAVE_BAND_FREQUENCIES_HZ):
    print(f"  {int(f):>5} Hz: A_div={result.A_div[i]:.2f}, "
          f"A_atm={result.A_atm[i]:.2f}, A_gr={result.A_gr[i]:.2f}, "
          f"total={result.A_total[i]:.2f}")
```
