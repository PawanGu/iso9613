# Theory

This page summarises the physics underlying ISO 9613 parts 1 and 2 and
states the equations as implemented. Equation numbers follow the
standards.

## 1. Geometric divergence

A point source radiating into free space distributes its power over a
sphere of expanding area. Sound intensity falls as `1 / r²`, so the
sound pressure level falls by 6 dB per doubling of distance:

```
A_div = 20 log10(d / d_0) + 11   dB,    with d_0 = 1 m            (eq. 7)
```

The `+ 11 dB` constant arises because the reference for the sound power
level `L_w` is 1 pW, and 11 dB is the sound pressure level at 1 m from a
1 pW omnidirectional source in free space.

This term has no frequency dependence. The function `divergence_attenuation`
returns it as a scalar that is then broadcast across all bands.

## 2. Atmospheric absorption (ISO 9613-1)

Sound propagating through air loses energy to two physical mechanisms:

1. **Classical and rotational losses** — viscosity, heat conduction, and
   molecular rotational relaxation. These give a frequency-squared
   absorption that dominates at high frequencies and low humidity.
2. **Vibrational relaxation of O₂ and N₂** — oxygen and nitrogen
   molecules have low-lying vibrational states that exchange energy with
   the sound wave through collisions with water vapour. Each gas has a
   relaxation frequency where its contribution peaks; below and above
   that frequency the contribution falls off.

The total absorption coefficient `α` in dB/m is (ISO 9613-1 eq. 5,
ISO 9613-2 also calls this `α` and tabulates it in dB/km):

```
α = 8.686 · f² · [
      1.84e-11 · (p_r / p_a) · (T / T_0)^0.5
    + (T / T_0)^(−2.5) · (
          0.01275 · exp(−2239.1 / T) · [f_rO + f² / f_rO]^(−1)
        + 0.1068  · exp(−3352.0 / T) · [f_rN + f² / f_rN]^(−1)
      )
    ]                                                              (eq. 5)
```

Here `T` is the absolute temperature (K), `p_a` the ambient pressure
(kPa), `p_r = 101.325 kPa` and `T_0 = 293.15 K` the reference conditions.
`f_rO` and `f_rN` are the oxygen and nitrogen relaxation frequencies
(in Hz), which depend on humidity through the molar concentration of
water vapour `h` (in %):

```
f_rO = (p_a / p_r) · (24 + 4.04e4 · h · (0.02 + h) / (0.391 + h))   (eq. 3)

f_rN = (p_a / p_r) · (T / T_0)^(−1/2)
     · (9 + 280 · h · exp(−4.170 · ((T / T_0)^(−1/3) − 1)))         (eq. 4)
```

The water-vapour concentration `h` is obtained from the saturation
vapour pressure (eq. B.1 of the standard, an empirical fit to the
Antoine equation form):

```
p_sat = p_r · 10^(−6.8346 · (T_01 / T)^1.261 + 4.6151)

h = (h_r · p_sat) / p_a                                            (h_r in %)
```

with `T_01 = 273.16 K` the triple point of water.

**Physical interpretation.** At low frequencies the `f²` prefactor
dominates and α grows quadratically with frequency. Above the
relaxation frequencies the vibrational terms saturate; above the
relaxation frequencies of both gases (`f_rO ≈ 24 Hz`, `f_rN ≈ 100 Hz`
at sea level for dry air), only the classical `f²` term continues to
grow, giving the characteristic strong high-frequency absorption: a
2 kHz tone loses about 9 dB/km, while an 8 kHz tone can lose more than
60 dB/km at 20 °C.

**Atmospheric attenuation.** Over a propagation path of length `d`:

```
A_atm = α · d                                                      (eq. 8)
```

## 3. Ground effect (ISO 9613-2 general method)

Sound from an elevated point source reaches the receiver along two main
paths: the direct path and the path reflected from the ground.
Interference between these two coherent paths produces a frequency- and
geometry-dependent excess attenuation called the **ground effect**.

ISO 9613-2 does not solve this interference problem from first
principles. Instead, the standard provides a semi-empirical engineering
formula that has been fitted to measurements over a wide range of
conditions. The method partitions the propagation path into three
regions:

- **Source region** — length `30 h_s` (capped at the total horizontal
  distance `d_p`), where `h_s` is the source height.
- **Receiver region** — length `30 h_r` (capped at `d_p`).
- **Middle region** — the part of the path between the two end regions.
  If `d_p ≤ 30 (h_s + h_r)` the source and receiver regions overlap and
  there is no middle region.

Each region is characterised by a **ground factor** `G ∈ [0, 1]`:

- `G = 0` — hard ground (water, ice, asphalt, concrete, compacted ground)
- `G = 1` — porous ground (grass, vegetation, farmland)
- `0 < G < 1` — mixed ground (linearly weighted)

The total ground attenuation is the sum of three region contributions:

```
A_gr = A_s + A_m + A_r                                             (eq. 9)
```

For octave bands ≥ 125 Hz, the source and receiver contributions take
the form

```
A_s = −1.5 + G_s · f_band(h_s, d_p)
A_r = −1.5 + G_r · f_band(h_r, d_p)
```

where `f_band` is a band-specific function from Table 3 of the standard
(`a'(h)`, `b'(h)`, `c'(h)`, `d'(h)` for 125, 250, 500, 1000 Hz). Each
function has the structure

```
f(h, d_p) = 1.5 + A · exp(−B · h²) · (1 − exp(−d_p / 50))
```

(plus a second term in the 125 Hz case). The form encodes two pieces of
physics: the ground effect decays with source/receiver height (the `h²`
in the exponent) and saturates with distance (the `1 − exp(−d_p/50)`
factor). At 2, 4, and 8 kHz the formula simplifies to `−1.5 (1 − G)`,
because at high frequencies the interference is so closely spaced that
it averages to a frequency-independent value.

For 63 Hz the formula is degenerate (`A_s = A_r = −1.5`).

The middle-region term is

```
A_m = −3 q                       at 63 Hz
A_m = −3 q (1 − G_m)             at ≥ 125 Hz                       (Table 3)
```

where the geometric factor `q` is

```
q = 0                            if d_p ≤ 30(h_s + h_r)
q = 1 − 30(h_s + h_r) / d_p      otherwise                         (eq. 11)
```

**Sign convention.** Per the standard, `A_gr` can be **negative**, which
denotes amplification relative to free-field (the ground reflection adds
coherently). This is not a bug — at short range over hard ground, e.g.
`A_gr = −3 dB` is the expected outcome.

**Limitations.** The general method is valid for approximately flat
terrain (horizontal or constant slope). It does not handle terrain
shielding, mounded barriers, or strong refraction. Comparisons with
exact wavelength-dependent solutions show errors of up to several dB at
short range and at sharp incidence angles; see clause 9 of the standard.

## 4. Barrier (screen) attenuation

A barrier between source and receiver causes diffraction over its top
(and, separately, around its vertical edges). The standard treats only
the dominant top-edge diffraction in the implementation here.

The relevant geometric quantity is the **path difference** `z`:

```
z = (a + b) − d
```

where `a` is the straight-line distance from source to the top edge of
the barrier, `b` is the distance from the top edge to the receiver, and
`d` is the direct source-receiver distance. When the line of sight is
not blocked, `z ≤ 0` and the barrier has no net effect in this
simplified form.

The per-band screening attenuation `D_z` is given by

```
D_z = 10 log10(3 + (C_2 / λ) · C_3 · z · K_met)   dB              (eq. 14)
```

where `λ = c / f` is the wavelength at the band centre, `C_2 = 20`
(thin screen with ground effect handled via subtraction), `C_3 = 1`
(single diffraction), and `K_met ≈ 1` is a meteorological correction
that is close to unity for the path lengths typical of environmental
noise problems.

The barrier attenuation `A_bar` is then

```
A_bar = max(D_z − A_gr, 0)                                         (eq. 12)
```

i.e. the screening is the **excess** loss over the ground attenuation
that would have applied without the barrier. The standard also caps a
single barrier at 20 dB.

**Physics.** The `(C_2 / λ) · z` term in the logarithm is the Fresnel
number scaled by `C_2 = 2π² / (relevant geometric factor)`. The 3 inside
the log is an asymptotic correction that prevents `D_z` from going
negative when `z` is small. Higher frequency (smaller `λ`) means a
larger Fresnel number and stronger screening, which is why barriers
are far more effective at high frequencies than at low ones.

## 5. A-weighting and the receiver level

The receiver sound pressure level in each octave band is

```
L_p,band = L_w,band − A_band                                       (eq. 3)
```

(omitting `D_c` since we assume an omnidirectional source). The
A-weighted equivalent level sums the bands energetically with the
A-weighting `W_A` from IEC 61672-1 applied at each band centre:

```
L_Aeq = 10 log10(Σ_band 10^((L_w,band − A_band + W_A,band) / 10))
```

The A-weighting values at the octave-band centres 63 Hz to 8 kHz used by
this package are

```
W_A = [−26.2, −16.1, −8.6, −3.2, 0.0, 1.2, 1.0, −1.1]   dB
```

These are the standard A-weighting values rounded to one decimal place.

## 6. Meteorological assumptions

ISO 9613-2 assumes meteorology **favourable to propagation**:
specifically, downwind propagation with the wind direction within ±45°
of the source-to-receiver line and a wind speed of 1–5 m/s at 3–11 m
above the ground, or equivalently a well-developed moderate
ground-based temperature inversion (typical of clear, calm nights).

Under these conditions the effective sound-speed profile increases with
height, and the ray paths curve downward — which prevents the
"shadow zone" effect that would otherwise drastically reduce far-field
levels. This is why the engineering method does not include explicit
ray-tracing or refraction terms: the assumed meteorology has already
been baked into the empirical fits, and the result represents a
**near-worst-case** prediction relative to typical conditions.

The long-term average level `L_AT(LT)` can be obtained by subtracting
a meteorological correction `C_met` (clause 8 of the standard), which
accounts for the fraction of time during which propagation is downwind.
This package does not currently implement `C_met`.

## 7. What this method is — and is not

**Strengths.**

- Fast (closed-form per band, no PDE solve).
- Transparent (every term has a physical interpretation).
- Validated empirically against measurements on industrial sites,
  transport corridors, and wind turbines.
- Standardised — comparable results across consultancies and
  regulators.

**Limitations.**

- Engineering accuracy: clause 9 of ISO 9613-2 states the method is
  intended for distances ≤ 1000 m from ground-based sources with
  heights ≤ 30 m, and gives expected accuracy of ±3 dB(A) under
  favourable conditions.
- No explicit treatment of refraction, scattering by turbulence, or
  complex terrain.
- The ground-effect formula is semi-empirical and known to deviate
  from wave-equation solutions in some geometries (low source/receiver
  heights, short range, hard ground).
- A_misc (foliage, industrial sites, housing) is informative only and
  is not implemented in this package.

For problems outside the engineering method's regime — long-range
propagation, wind-turbine noise at receivers > 1 km, complex terrain,
or aircraft noise — different methods are required (parabolic equation
solvers, Nord2000, CNOSSOS-EU, AEDT, etc.).
