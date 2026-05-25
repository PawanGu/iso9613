"""
Streamlit dashboard for the iso9613 package.

Run:
    streamlit run app.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

from iso9613 import (
    A_WEIGHTING_DB,
    OCTAVE_BAND_FREQUENCIES_HZ,
    Atmosphere,
    PropagationGeometry,
    absorption_coefficient,
    propagate,
)


st.set_page_config(page_title="ISO 9613-2 outdoor noise propagation",
                   layout="wide")


# ---------------------------------------------------------------------------
# Sidebar inputs
# ---------------------------------------------------------------------------

st.title("ISO 9613-2 outdoor sound propagation")
st.caption(
    "Interactive computation of the engineering-method attenuation per "
    "ISO 9613-2:1996, using ISO 9613-1 for atmospheric absorption."
)

with st.sidebar:
    st.header("Source")
    h_s = st.number_input("Source height h_s (m)", 0.5, 100.0, 4.0, 0.5)
    # Default L_w spectrum: industrial noise centered around 1 kHz
    default_lw = [95.0, 96.0, 98.0, 100.0, 102.0, 101.0, 99.0, 95.0]
    Lw_band = []
    st.write("Octave-band L_w (dB re 1 pW):")
    for f, lw in zip(OCTAVE_BAND_FREQUENCIES_HZ, default_lw):
        Lw_band.append(st.number_input(
            f"{int(f)} Hz", 0.0, 160.0, lw, 1.0,
            key=f"lw_{int(f)}",
        ))
    Lw_band = np.array(Lw_band)

    st.header("Receiver")
    h_r = st.number_input("Receiver height h_r (m)", 0.5, 50.0, 1.5, 0.5)
    distance = st.number_input("Distance d_p (m)", 1.0, 5000.0, 500.0, 10.0)

    st.header("Ground")
    G_source = st.slider("G source region", 0.0, 1.0, 0.5, 0.05)
    G_middle = st.slider("G middle region", 0.0, 1.0, 1.0, 0.05)
    G_receiver = st.slider("G receiver region", 0.0, 1.0, 1.0, 0.05)
    st.caption("G = 0 (asphalt/water), G = 1 (grass), in-between = mixed.")

    st.header("Barrier")
    z = st.number_input("Path difference z (m)", 0.0, 20.0, 0.0, 0.1,
                        help="Set > 0 for a screening barrier.")

    st.header("Atmosphere")
    T_c = st.slider("Temperature (deg C)", -20.0, 40.0, 10.0, 1.0)
    RH = st.slider("Relative humidity (%)", 10.0, 100.0, 70.0, 5.0)
    p_kpa = st.number_input("Pressure (kPa)", 80.0, 110.0, 101.325, 0.5)


atm = Atmosphere(temperature_c=T_c, relative_humidity_pct=RH, pressure_kpa=p_kpa)
geom = PropagationGeometry(
    source_height_m=h_s, receiver_height_m=h_r, distance_m=distance,
    G_source=G_source, G_middle=G_middle, G_receiver=G_receiver,
    barrier_path_difference_m=z,
)
res = propagate(geom, atm)


# ---------------------------------------------------------------------------
# Summary metrics
# ---------------------------------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

L_aeq = res.receiver_LAeq(Lw_band)
Lw_aeq = 10 * np.log10(np.sum(10 ** ((Lw_band + A_WEIGHTING_DB) / 10)))

col1.metric("Source L_w,A", f"{Lw_aeq:.1f} dB(A)")
col2.metric("Receiver L_Aeq", f"{L_aeq:.1f} dB(A)")
col3.metric("Total attenuation",
            f"{Lw_aeq - L_aeq:.1f} dB(A)")
col4.metric("Geometric loss (A_div)", f"{res.A_div[0]:.1f} dB")


# ---------------------------------------------------------------------------
# Per-band table
# ---------------------------------------------------------------------------

st.subheader("Per-band attenuation breakdown")

df = pd.DataFrame({
    "Frequency (Hz)": [int(f) for f in OCTAVE_BAND_FREQUENCIES_HZ],
    "L_w (dB)": [f"{x:.1f}" for x in Lw_band],
    "A_div": [f"{x:.2f}" for x in res.A_div],
    "A_atm": [f"{x:.2f}" for x in res.A_atm],
    "A_gr": [f"{x:.2f}" for x in res.A_gr],
    "A_bar": [f"{x:.2f}" for x in res.A_bar],
    "A_total": [f"{x:.2f}" for x in res.A_total],
    "L_p at receiver (dB)": [f"{x:.1f}" for x in (Lw_band - res.A_total)],
})
st.dataframe(df, hide_index=True, use_container_width=True)


# ---------------------------------------------------------------------------
# Plots
# ---------------------------------------------------------------------------

st.subheader("Plots")

tab1, tab2, tab3 = st.tabs([
    "Receiver level vs distance",
    "Per-band attenuation",
    "Atmospheric absorption",
])

with tab1:
    distances = np.geomspace(10, 5000, 120)
    L_sweep = []
    for d in distances:
        g = PropagationGeometry(
            source_height_m=h_s, receiver_height_m=h_r, distance_m=d,
            G_source=G_source, G_middle=G_middle, G_receiver=G_receiver,
            barrier_path_difference_m=z,
        )
        L_sweep.append(propagate(g, atm).receiver_LAeq(Lw_band))

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.semilogx(distances, L_sweep, lw=2)
    ax.axvline(distance, color="r", ls="--", alpha=0.5, label=f"current d = {distance:.0f} m")
    ax.axhline(L_aeq, color="r", ls="--", alpha=0.5)
    ax.set_xlabel("Distance d_p (m)")
    ax.set_ylabel("L_Aeq (dB(A))")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    ax.set_title("Receiver A-weighted level vs distance")
    st.pyplot(fig)

with tab2:
    fig, ax = plt.subplots(figsize=(8, 4))
    bands = np.arange(8)
    width = 0.18
    ax.bar(bands - 1.5 * width, res.A_div, width, label="A_div")
    ax.bar(bands - 0.5 * width, res.A_atm, width, label="A_atm")
    ax.bar(bands + 0.5 * width, res.A_gr, width, label="A_gr")
    if z > 0:
        ax.bar(bands + 1.5 * width, res.A_bar, width, label="A_bar")
    ax.set_xticks(bands)
    ax.set_xticklabels([f"{int(f)}" for f in OCTAVE_BAND_FREQUENCIES_HZ])
    ax.set_xlabel("Octave-band centre frequency (Hz)")
    ax.set_ylabel("Attenuation (dB)")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend()
    ax.set_title("Component attenuation per band")
    st.pyplot(fig)

with tab3:
    fig, ax = plt.subplots(figsize=(8, 4))
    f_dense = np.geomspace(50, 10000, 400)
    for T in (0, 10, 20, 30):
        alpha = absorption_coefficient(f_dense, T, RH, p_kpa) * 1000
        ax.loglog(f_dense, alpha, label=f"T = {T} deg C")
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("alpha (dB/km)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    ax.set_title(f"Atmospheric absorption per ISO 9613-1 (RH = {RH:.0f}%)")
    st.pyplot(fig)


# ---------------------------------------------------------------------------
# Notes
# ---------------------------------------------------------------------------

with st.expander("About this tool"):
    st.markdown("""
This dashboard implements the ISO 9613-2:1996 engineering method for outdoor
sound propagation. It is intended for educational and exploratory use.

**What is implemented**

- Geometric divergence (A_div)
- Atmospheric absorption (A_atm) per ISO 9613-1:1993, validated against
  Table 2 of ISO 9613-2 across six (T, RH) combinations
- Ground effect (A_gr) per the general method of section 7.3.1 / Table 3
- Single-screen barrier attenuation (A_bar) per eq. 14 with the C_2 = 20
  thin-screen formulation

**What is not yet implemented**

- A_misc (foliage, industrial sites, housing) per Annex A
- Multiple barriers / double diffraction
- Wind- and temperature-gradient refraction (the standard assumes
  meteorology favourable to propagation -- this implementation follows
  the same convention)
- True ray-tracing over real terrain (sources are treated as point
  sources, ground as locally flat between source and receiver)

The standard explicitly notes accuracy degrades with distance and
in complex terrain; see clause 9 of ISO 9613-2.
""")
