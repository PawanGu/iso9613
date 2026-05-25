# iso9613 — documentation

This documentation covers the physics, the implementation, and the use of
the `iso9613` package: a Python implementation of the engineering method
for outdoor sound propagation defined in ISO 9613-1:1993 and
ISO 9613-2:1996.

The standard is the workhorse of environmental noise prediction in
Europe. It is used in industrial-site assessments, transport-corridor
studies, wind-farm permitting, and EU strategic noise mapping (in
slightly modified form). It is fast, transparent, and intentionally
approximate: it gives an octave-band sound pressure level at a receiver
given a point source over locally flat ground, decomposed into a small
set of physical attenuation terms.

This documentation is organised as follows.

| Page | Contents |
|---|---|
| [Theory](theory.md) | The physics: which equations, what they mean, what assumptions they encode. |
| [API reference](api_reference.md) | Every public function and class, with parameter descriptions and return values. |
| [Validation](validation.md) | How the implementation was checked against the published tables in the standard. |
| [User guide](user_guide.md) | Installation, the canonical worked examples, and the Streamlit dashboard. |
| [Limitations and roadmap](limitations.md) | What this implementation cannot do, and what's planned. |

If you are new to outdoor sound propagation, read **theory.md** first.
If you already know ISO 9613 and just want to call the code, jump to
**user_guide.md** or **api_reference.md**.

## Quick orientation

The total octave-band attenuation from source to receiver is

```
A = A_div + A_atm + A_gr + A_bar + A_misc                       (eq. 4)
```

and the receiver octave-band sound pressure level is

```
L_p = L_w + D_c − A                                              (eq. 3)
```

where:

- `A_div` — geometric divergence (spherical spreading from a point source)
- `A_atm` — atmospheric absorption (computed per ISO 9613-1)
- `A_gr`  — ground effect (interference of direct and ground-reflected paths)
- `A_bar` — screening by a barrier (single-edge diffraction)
- `A_misc` — miscellaneous: foliage, industrial sites, housing (not implemented)
- `L_w`   — source sound power level per band
- `D_c`   — directivity correction

A_weighting is applied at the receiver to give `L_Aeq`.

## Citation

If you use this package in published work, please cite the underlying
standards:

> ISO 9613-1:1993, *Acoustics — Attenuation of sound during propagation
> outdoors — Part 1: Calculation of the absorption of sound by the
> atmosphere.* International Organization for Standardization, Geneva.

> ISO 9613-2:1996, *Acoustics — Attenuation of sound during propagation
> outdoors — Part 2: General method of calculation.* International
> Organization for Standardization, Geneva.
