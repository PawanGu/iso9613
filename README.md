# iso9613

Outdoor sound propagation in Python, following the ISO 9613 series. The
package computes octave-band attenuation from a point source to a receiver
over flat or gently undulating ground, decomposed into geometric divergence,
atmospheric absorption, ground effect, and barrier screening.

![validation](docs/validation.png)

The atmospheric-absorption model has been validated against the tabulated
values in **ISO 9613-2:1996, Table 2**, across six temperature/humidity
combinations and all eight octave bands from 63 Hz to 8 kHz. Agreement is
within 3 % for bands ≥ 500 Hz; the apparent deviations at 63–250 Hz are
consistent with the table's rounding (the standard rounds those bands to
one significant figure).

## What this is

A clean, tested implementation of the two parts of ISO 9613 that engineers
use most often:

| Component | Standard | Status |
|---|---|---|
| Atmospheric absorption coefficient α(f, T, RH, p) | ISO 9613-1:1993 | Implemented, validated against ISO 9613-2 Table 2 |
| Geometric divergence A_div | ISO 9613-2 eq. 7 | Implemented |
| Atmospheric attenuation A_atm = α·d | ISO 9613-2 eq. 8 | Implemented |
| Ground effect A_gr (general method, Table 3) | ISO 9613-2 §7.3.1 | Implemented |
| Barrier attenuation A_bar (single thin screen) | ISO 9613-2 eq. 12, 14 | Implemented |
| A_misc (foliage, industrial sites, housing) | Annex A | Not implemented (roadmap) |
| Wind / temperature-gradient refraction | n/a in this standard | Not implemented (roadmap) |
| Alternative method A_gr (A-weighted only) | §7.3.2 | Not implemented |

The standard's downwind / inversion meteorology is assumed implicitly,
following ISO 9613-2 clause 5. Limitations described in clause 9 of the
standard apply: the engineering method is intended for distances up to
about 1 km from ground-based sources and degrades in complex terrain.

## Why this exists

Environmental noise assessments for industrial facilities, transport
corridors, and construction projects typically use ISO 9613-2 as the
prediction baseline. Commercial implementations (CadnaA, SoundPLAN,
WindPRO, OTL Suite) are expensive and closed. This package is a
transparent reference implementation suitable for teaching, prototyping,
and as a building block for richer propagation models.

## Quick start

```python
import numpy as np
from iso9613 import (
    Atmosphere, PropagationGeometry, propagate,
    OCTAVE_BAND_FREQUENCIES_HZ,
)

# Point source 4 m above ground, receiver 1.5 m, 500 m away over grass
geom = PropagationGeometry(
    source_height_m=4.0, receiver_height_m=1.5, distance_m=500.0,
    G_source=0.5, G_middle=1.0, G_receiver=1.0,
)
atm = Atmosphere(temperature_c=10.0, relative_humidity_pct=70.0)

result = propagate(geom, atm)

# Per-octave-band attenuation breakdown
print(f"{'f Hz':>6} {'A_div':>7} {'A_atm':>7} {'A_gr':>7} {'A_total':>8}")
for i, f in enumerate(OCTAVE_BAND_FREQUENCIES_HZ):
    print(f"{int(f):>6} {result.A_div[i]:>7.2f} {result.A_atm[i]:>7.2f} "
          f"{result.A_gr[i]:>7.2f} {result.A_total[i]:>8.2f}")

# Receiver A-weighted equivalent level given source band powers
Lw = np.array([95.0, 96.0, 98.0, 100.0, 102.0, 101.0, 99.0, 95.0])
print(f"\nL_Aeq at receiver = {result.receiver_LAeq(Lw):.1f} dB(A)")
```

## Examples

Two worked examples are included:

- **`examples/worked_example.py`** — receiver level vs distance for an
  industrial point source over grass vs hard ground, plus the per-band
  attenuation breakdown at one fixed distance.

  ![worked example](examples/worked_example.png)

- **`examples/noise_contour.py`** — 2D noise contour map for two
  industrial sources over a 2 km × 2 km area. The kind of plot produced
  for site-permit applications.

  ![noise contour](examples/noise_contour.png)

## Interactive dashboard

A Streamlit dashboard exposes every input parameter interactively and
shows the per-band breakdown, the distance sweep, and the atmospheric
absorption curves at the chosen humidity:

```bash
streamlit run app.py
```

## Installation

```bash
git clone https://github.com/PawanGu/iso9613
cd iso9613
pip install -e .
pytest tests/
```

Python ≥ 3.10. Runtime dependencies: numpy. Examples and dashboard add
matplotlib, pandas, streamlit.

## Documentation

Full documentation lives in `docs/`:

- [`docs/index.md`](docs/index.md) — landing page and quick orientation
- [`docs/theory.md`](docs/theory.md) — physics and equations behind each term
- [`docs/api_reference.md`](docs/api_reference.md) — every public function and class
- [`docs/validation.md`](docs/validation.md) — how the implementation was checked against the standard
- [`docs/user_guide.md`](docs/user_guide.md) — installation, examples, and the dashboard
- [`docs/limitations.md`](docs/limitations.md) — what is not implemented, and the roadmap

## Tests

The test suite (`pytest tests/`) covers:

- **Atmospheric absorption** — exact-formula limits (alpha → 0 as f → 0,
  α ∝ f² at low frequencies), and a quantitative validation against ISO
  9613-2 Table 2 at 6 (T, RH) combinations × 8 octave bands.
- **Geometric divergence** — 6 dB per doubling of distance, 11 dB at 1 m.
- **Ground effect** — known limits (hard ground gives −3 dB at short
  range with q = 0, additional middle-region term at long range, height
  scaling of source/receiver region functions).
- **Barrier** — frequency scaling of screening, single-barrier cap at
  20 dB, no attenuation when the direct line clears the edge.
- **End-to-end propagation** — far-field high-frequency dominance by
  atmospheric absorption, ~6 dB drop per doubling distance when
  atmospheric absorption is non-dominant, barrier insertion reduces
  receiver level.

```
$ pytest tests/ -v
========================== 20 passed in 0.09s ==========================
```

## Project layout

```
iso9613/
├── iso9613/
│   ├── __init__.py
│   ├── atmospheric.py     # ISO 9613-1 absorption coefficient
│   ├── _ground.py         # ISO 9613-2 Table 3 ground attenuation
│   └── propagation.py     # A_div, A_atm, A_bar, total propagation
├── tests/
│   └── test_propagation.py
├── examples/
│   ├── worked_example.py
│   └── noise_contour.py
├── docs/
│   ├── validation.png
│   └── make_validation_figure.py
├── app.py                 # Streamlit dashboard
└── README.md
```

## Roadmap

The current scope is the engineering method of ISO 9613-2 over locally
flat ground. Planned extensions:

1. **A_misc per Annex A** — foliage, industrial-site, and built-up-area
   attenuations.
2. **Ray-bending under wind/temperature gradients** — moving from the
   engineering "favourable propagation" assumption to a true effective
   sound-speed profile and a curved-ray integration.
3. **Parabolic equation (PE) solver** — for longer ranges and stratified
   atmospheres where the engineering method's accuracy clause limits
   apply.
4. **DEM integration** — using SRTM tiles to compute path profiles and
   automatic identification of diffraction edges over real terrain.

## References

- ISO 9613-1:1993, "Acoustics — Attenuation of sound during propagation
  outdoors — Part 1: Calculation of the absorption of sound by the
  atmosphere."
- ISO 9613-2:1996, "Acoustics — Attenuation of sound during propagation
  outdoors — Part 2: General method of calculation."
- IEC 61672-1:2013, "Electroacoustics — Sound level meters — Part 1:
  Specifications." (A-weighting coefficients at octave-band centres.)

## License

MIT. See `LICENSE`.
