# Changelog

All notable changes to `iso9613` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] — 2026-05-24

Initial release. Implements the engineering method of ISO 9613-2:1996
for outdoor sound propagation, with atmospheric absorption per
ISO 9613-1:1993.

### Added

- `absorption_coefficient` — pure-tone atmospheric absorption per
  ISO 9613-1, validated against ISO 9613-2 Table 2 across six (T, RH)
  combinations and all eight octave bands.
- `divergence_attenuation` — geometric divergence (ISO 9613-2 eq. 7).
- `atmospheric_attenuation` — A_atm = α · d (ISO 9613-2 eq. 8).
- `ground_attenuation` — A_gr per the general method (ISO 9613-2
  §7.3.1, Table 3), including the band-specific height functions
  a'(h), b'(h), c'(h), d'(h) and the middle-region q factor.
- `barrier_attenuation` — A_bar for a single thin screen
  (ISO 9613-2 §7.4, eqs. 12 and 14), with the 20 dB cap.
- `propagate` — top-level function returning a per-band attenuation
  breakdown and helpers for the receiver L_p and L_Aeq.
- A-weighting values at octave centres per IEC 61672-1.
- Two worked examples: distance sweep + per-band breakdown, and a 2D
  noise contour map for two industrial sources.
- A Streamlit dashboard exposing every input parameter and showing
  the per-band breakdown, distance sweep, and atmospheric absorption
  curves.
- 20-test pytest suite covering atmospheric absorption (including
  the quantitative ISO 9613-2 Table 2 validation), divergence, ground
  attenuation limiting cases, barrier behaviour, and end-to-end
  propagation properties.
- Documentation under `docs/` covering theory, API reference,
  validation, user guide, and limitations.

### Not in this release

The following are documented in `docs/limitations.md` and are on the
roadmap:

- Directivity correction D_c
- Alternative ground method (§7.3.2)
- Image-source reflections
- Double-diffraction barriers
- A_misc (foliage, industrial sites, housing) per Annex A
- Long-term meteorological correction C_met
- Wind- and temperature-gradient refraction
- DEM integration for real-terrain propagation
