"""
Worked example: industrial point source over flat ground.

Reproduces a typical ISO 9613-2 calculation: a 4 m high industrial point
source with given octave-band sound power levels, receiver at 1.5 m,
varying distance over porous ground in 10 deg C, 70% RH conditions.

Run:
    python examples/worked_example.py
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from iso9613 import (
    A_WEIGHTING_DB,
    OCTAVE_BAND_FREQUENCIES_HZ,
    Atmosphere,
    PropagationGeometry,
    propagate,
)


def main() -> None:
    # ----- Source: typical small industrial fan, L_w per band -----
    Lw_band = np.array([95.0, 96.0, 98.0, 100.0, 102.0, 101.0, 99.0, 95.0])

    print("=" * 64)
    print("ISO 9613-2 worked example")
    print("=" * 64)
    print(f"Source L_w per octave band (63..8000 Hz, dB re 1 pW):")
    print("  " + "  ".join(f"{x:5.1f}" for x in Lw_band))

    Lw_A_total = 10 * np.log10(np.sum(10 ** ((Lw_band + A_WEIGHTING_DB) / 10)))
    print(f"A-weighted total sound power: {Lw_A_total:.1f} dB(A)")
    print()

    atm = Atmosphere(temperature_c=10.0, relative_humidity_pct=70.0)

    # ----- Sweep distance, plot LAeq vs distance for two ground types -----
    distances = np.geomspace(10, 2000, 80)

    L_grass = []
    L_hard = []
    for d in distances:
        g_grass = PropagationGeometry(
            source_height_m=4.0, receiver_height_m=1.5, distance_m=d,
            G_source=0.5, G_middle=1.0, G_receiver=1.0,
        )
        g_hard = PropagationGeometry(
            source_height_m=4.0, receiver_height_m=1.5, distance_m=d,
            G_source=0.0, G_middle=0.0, G_receiver=0.0,
        )
        L_grass.append(propagate(g_grass, atm).receiver_LAeq(Lw_band))
        L_hard.append(propagate(g_hard, atm).receiver_LAeq(Lw_band))

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

    ax = axes[0]
    ax.semilogx(distances, L_grass, label="Porous ground (G=1)", lw=2)
    ax.semilogx(distances, L_hard, label="Hard ground (G=0)", lw=2, ls="--")
    ax.axhline(40, color="k", lw=0.5, alpha=0.5)
    ax.text(11, 41, "40 dB(A) night limit", fontsize=8, alpha=0.7)
    ax.set_xlabel("Distance d_p (m)")
    ax.set_ylabel("L_Aeq at receiver (dB(A))")
    ax.set_title(f"Receiver level vs distance\n(L_w,A = {Lw_A_total:.1f} dB(A), h_s = 4 m, h_r = 1.5 m, 10 C, 70% RH)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()

    # ----- Per-band attenuation breakdown at 500 m, grass -----
    g500 = PropagationGeometry(4.0, 1.5, 500.0, 0.5, 1.0, 1.0)
    res = propagate(g500, atm)
    ax = axes[1]
    bands = np.arange(8)
    width = 0.18
    ax.bar(bands - 1.5 * width, res.A_div, width, label="A_div")
    ax.bar(bands - 0.5 * width, res.A_atm, width, label="A_atm")
    ax.bar(bands + 0.5 * width, res.A_gr, width, label="A_gr")
    ax.bar(bands + 1.5 * width, res.A_total, width, label="A_total",
           color="black", alpha=0.6)
    ax.set_xticks(bands)
    ax.set_xticklabels([f"{int(f)}" for f in OCTAVE_BAND_FREQUENCIES_HZ])
    ax.set_xlabel("Octave-band centre frequency (Hz)")
    ax.set_ylabel("Attenuation (dB)")
    ax.set_title("Per-band attenuation breakdown at 500 m")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(loc="upper left")

    fig.tight_layout()
    fig.savefig("examples/worked_example.png", dpi=130)
    print(f"Saved: examples/worked_example.png")
    print()

    # ----- Receiver level table -----
    print(f"{'Distance (m)':>13} {'L_Aeq grass':>13} {'L_Aeq hard':>12}")
    for d, lg, lh in zip(distances[::10], L_grass[::10], L_hard[::10]):
        print(f"{d:>13.0f} {lg:>13.1f} {lh:>12.1f}")


if __name__ == "__main__":
    main()
