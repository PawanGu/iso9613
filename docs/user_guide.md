# User guide

## Installation

The package targets Python ≥ 3.10. Clone the repository and install in
editable mode:

```bash
git clone https://github.com/PawanGu/iso9613.git
cd iso9613
pip install -e .
```

For the examples and dashboard, install the optional extras:

```bash
pip install -e ".[examples]"      # matplotlib, pandas
pip install -e ".[dashboard]"     # adds streamlit
pip install -e ".[dev]"           # adds pytest
```

After installation, verify everything works:

```bash
pytest tests/
```

You should see `20 passed`.

## Basic usage

A complete calculation needs three things: a geometry, an atmosphere,
and (to get a number) a source spectrum.

```python
import numpy as np
from iso9613 import (
    PropagationGeometry, Atmosphere, propagate,
    OCTAVE_BAND_FREQUENCIES_HZ,
)

# Geometry: a 4 m high point source, receiver at ear height (1.5 m),
# 500 m horizontal distance, with grass between them
geom = PropagationGeometry(
    source_height_m=4.0,
    receiver_height_m=1.5,
    distance_m=500.0,
    G_source=0.5,         # half-grass, half-paved near the source
    G_middle=1.0,         # fully porous in between
    G_receiver=1.0,       # grass near the receiver
)

# Atmosphere: a typical Norwegian autumn day
atm = Atmosphere(
    temperature_c=10.0,
    relative_humidity_pct=70.0,
)

result = propagate(geom, atm)

# Source octave-band sound power levels (dB re 1 pW), e.g. an
# industrial fan
Lw = np.array([95.0, 96.0, 98.0, 100.0, 102.0, 101.0, 99.0, 95.0])

# A-weighted equivalent receiver level
print(f"L_Aeq = {result.receiver_LAeq(Lw):.1f} dB(A)")
```

The `propagate` call returns a `PropagationResult` that exposes the
per-band attenuation breakdown:

```python
for i, f in enumerate(OCTAVE_BAND_FREQUENCIES_HZ):
    print(f"{int(f):>5} Hz  "
          f"A_div={result.A_div[i]:5.1f}  "
          f"A_atm={result.A_atm[i]:5.1f}  "
          f"A_gr ={result.A_gr[i]:5.1f}  "
          f"total={result.A_total[i]:5.1f}")
```

## Choosing the inputs

### Source heights

Use the **effective acoustic centre** of the source. For machines, this
is usually the centre of the housing or radiating surface. For a stack
or vent, use the orifice height. The standard's accuracy degrades when
sources are very high (>30 m) or when source and receiver are at
extreme height differences.

### Ground factors

| Surface | G |
|---|---|
| Water, ice, packed snow | 0 |
| Asphalt, concrete, paving | 0 |
| Compacted industrial-site ground | 0 |
| Bare soil | 0.3–0.5 |
| Short grass, lawn | 0.7 |
| Tall grass, scrub, farmland | 1.0 |
| Forest floor | 1.0 |

When the path crosses multiple surface types, use the area-weighted
average within each of the three regions.

### Atmosphere

Use **average values for the locality**. For environmental noise
assessments, ISO 9613-2 recommends choosing temperature and humidity
representative of the noise-sensitive periods (e.g. night for sleep
disturbance studies). For exploratory work, 10 °C and 70 % RH are
reasonable Northern European defaults.

### Distance

The standard's accuracy is validated up to about 1 km from
ground-based sources. Beyond that, refraction and turbulence effects
not modelled by the engineering method start to dominate.

## Examples

Two ready-to-run examples ship with the package.

### `examples/worked_example.py`

Sweeps distance from 10 m to 2 km for an industrial point source over
two ground types and plots:

1. Receiver L_Aeq versus distance (log scale).
2. Per-band attenuation breakdown at a fixed distance.

Run:

```bash
python examples/worked_example.py
```

Output is written to `examples/worked_example.png`.

### `examples/noise_contour.py`

Builds a 2D grid of receivers around two industrial sources and computes
a noise contour map — the kind of plot produced for site-permit
applications. Run:

```bash
python examples/noise_contour.py
```

Output is written to `examples/noise_contour.png`.

## Streamlit dashboard

An interactive dashboard exposes every input parameter through sliders
and number inputs, and shows:

- Summary metrics (source `L_w,A`, receiver `L_Aeq`, total attenuation,
  geometric loss).
- A per-band attenuation table.
- A distance-sweep plot.
- A per-band attenuation bar chart.
- The atmospheric absorption curves for four temperatures at the
  selected humidity.

Run:

```bash
streamlit run app.py
```

The dashboard opens in your browser. It is useful for sensitivity
exploration (how does L_Aeq change as I vary ground type? as I add a
barrier? as the humidity changes?).

## Common pitfalls

**Negative ground attenuation.** A_gr can be negative; this is correct
and means that the coherent ground reflection amplifies the received
level relative to free-field propagation. Do not "clip at zero" — the
standard does not.

**Wrong distance.** The `distance_m` field is `d_p`, the horizontal
projection of the source-receiver distance, not the slant distance.
For low-altitude geometries the two are almost identical; for elevated
sources or receivers, project onto the ground first.

**Octave-band source power.** L_w must be supplied per octave band, not
as an A-weighted total. If you only have an A-weighted total
(`L_w,A`), you can either (a) use the alternative ground method (not
implemented here) or (b) assume a flat spectrum and assign the same
per-band L_w, but be aware this is a strong approximation.

**Free-field vs hemispherical sources.** ISO 9613-2's geometric
divergence formula assumes radiation into a full 4π sphere. For a
source on a hard reflecting plane radiating into a hemisphere, the
sound power level relative to that plane is 3 dB higher than the
free-field equivalent. The standard handles this through the directivity
correction `D_c`. This package does not currently include `D_c` — if
your source is hemispherical, add 3 dB to each `L_w` band yourself.

## What this package does not do

See [limitations.md](limitations.md) for the full list. The most
common gaps:

- **No A_misc** — no foliage, industrial-site, or housing attenuation
  per Annex A.
- **No multi-source aggregation built in** — you compute each source
  separately and sum the A-weighted levels yourself (see the noise
  contour example for the pattern).
- **No reflection from buildings/walls** — only direct + ground-
  reflected propagation is modelled. Image sources would need to be
  added by hand.
- **No long-term correction C_met** — only the short-term downwind /
  inversion result is computed.
