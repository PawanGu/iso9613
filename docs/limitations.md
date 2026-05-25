# Limitations and roadmap

This page is the honest list of what the package does not do. Keeping
it visible is a deliberate choice: a reference implementation is only
useful if its scope is unambiguous.

## What is implemented

| Term | Standard | Section | Status |
|---|---|---|---|
| Atmospheric absorption coefficient | ISO 9613-1 | eqs. 3–5 | Complete |
| Geometric divergence A_div | ISO 9613-2 | eq. 7 | Complete |
| Atmospheric attenuation A_atm | ISO 9613-2 | eq. 8 | Complete |
| Ground effect A_gr (general method) | ISO 9613-2 | §7.3.1, Table 3 | Complete |
| Barrier A_bar (single thin screen) | ISO 9613-2 | §7.4, eqs. 12, 14 | Complete |
| A-weighting at octave centres | IEC 61672-1 | — | Complete |

## What is not implemented

### Within ISO 9613-2 scope

| Item | Section | Why not (yet) |
|---|---|---|
| Alternative ground method (A-weighted only) | §7.3.2 | Less informative than the band-resolved method; common practice is to use the general method anyway. Adding this is straightforward and is a planned extension. |
| Reflection from surfaces (image sources) | §7.5 | Requires geometry handling beyond a single source-receiver pair. The pattern for image-source bookkeeping is straightforward to add. |
| Double-diffraction barriers | §7.4 | The single-barrier `D_z` formula generalises with a second `e` parameter; this is on the roadmap. |
| Directivity correction D_c | eq. 3 | Currently omitted (D_c = 0 assumed, i.e. omnidirectional source in free space). |
| Meteorological correction C_met (long-term average) | clause 8 | Currently omitted. |
| Annex A miscellaneous attenuations: foliage A_fol, industrial sites A_site, housing A_hous | Annex A | Informative annex; deliberately deprioritised because EU INTERIM and CNOSSOS-EU do not use these terms. Including them adds complexity and is debated in the practitioner community. |

### Outside ISO 9613-2 scope

The engineering method has known limits. The list below describes
problem regimes where this method (and therefore this package) is the
wrong tool, and what would be needed instead.

| Problem regime | Why ISO 9613-2 is wrong here | Better methods |
|---|---|---|
| Range > 1–2 km, ground-based sources | Refraction, turbulent scattering, and inhomogeneous meteorology start to dominate. The standard's empirical fits were not validated at these ranges. | Parabolic Equation (PE) solvers; Nord2000; ray tracing with effective-sound-speed profiles. |
| Wind turbine noise at large hub heights and long distances | Source heights > 50 m are explicitly outside the standard's validation range; the IoA Good Practice Guide and the ISO 9613-2:2024 Annex D give modifications. | ISO 9613-2:2024 Annex D for wind turbines; Nord2000. |
| Complex terrain (valleys, hills, multiple barriers) | The standard assumes locally flat ground. Terrain shielding requires identifying diffraction edges from a DEM and tracking the propagation path explicitly. | DEM-aware ray tracing; PE with terrain-following coordinates; CNOSSOS-EU for transport applications. |
| Inversion conditions over water | Explicitly excluded by ISO 9613-2 §5; can give levels much higher than predicted. | Specialised over-water propagation models. |
| Aircraft noise in flight | Explicitly excluded. | AEDT, INM, NPD curves. |
| Sonic booms, blast waves | Explicitly excluded. | Linear and nonlinear acoustic blast models. |
| Indoor noise, room acoustics | Outside the outdoor-propagation scope. | Sabine/Eyring, ray tracing in rooms, FDTD for low frequencies. |

## Roadmap

The following extensions are planned, in roughly the order I find them
most worth doing:

### Short term (incremental additions to the engineering method)

1. **Directivity correction D_c.** A_div currently implicitly assumes
   D_c = 0. Adding a configurable directivity index makes
   hemispherical and directional sources straightforward to handle.
2. **Alternative ground method (§7.3.2).** Useful when only an
   A-weighted source level is available.
3. **Multi-source aggregation helper.** Currently users iterate over
   sources and sum levels manually. A small helper that takes a list
   of sources and a grid of receivers and returns the energetically-
   summed L_Aeq grid would simplify the noise-contour use case.
4. **Image-source reflections.** A clean API for adding reflecting
   walls / facades and computing image-source contributions.
5. **Double diffraction.** For barriers with a top edge and a wall
   edge, or two parallel walls.

### Medium term (extending the physics)

6. **Effective-sound-speed profile + ray bending.** Replace the
   "favourable propagation" assumption with an explicit `c_eff(z)`
   profile from temperature and wind data. Integrate ray paths
   numerically and use them to drive the ground-reflection geometry.
7. **DEM integration.** Read SRTM tiles, compute the source-receiver
   ground profile, identify shielding edges automatically, and feed
   them into the screening calculation. This is where the package
   becomes useful for real-site assessments.
8. **CNOSSOS-EU comparison.** Add an option to compute attenuation
   per the EU's harmonised method (Commission Directive
   (EU) 2015/996) for road, rail, aircraft, and industrial sources.
   This is the legally mandated method for strategic noise maps in
   EU member states.

### Long term (different physics)

9. **Parabolic Equation solver.** A split-step Fourier PE in 2D for
   range-dependent atmospheres. For ranges where the engineering
   method is no longer accurate, this is the standard approach in
   long-range outdoor propagation work.
10. **Coupling to atmospheric data.** Take reanalysis or local
    meteorological measurements (temperature/wind/humidity profiles)
    and compute the resulting effective-sound-speed profile, with
    error bars from the meteorological variability.

The first five are tractable as small focused contributions. The
later items are research-scale projects.
