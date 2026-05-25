"""Generate the headline validation figure for the README."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from iso9613 import (
    OCTAVE_BAND_FREQUENCIES_HZ,
    absorption_coefficient,
)


def main() -> None:
    # ISO 9613-2:1996 Table 2 reference data
    cases = [
        (10, 70, [0.1, 0.4, 1.0, 1.9, 3.7, 9.7, 32.8, 117]),
        (20, 70, [0.1, 0.3, 1.1, 2.8, 5.0, 9.0, 22.9, 76.6]),
        (15, 20, [0.3, 0.6, 1.2, 2.7, 8.2, 28.2, 88.8, 202]),
        (15, 80, [0.1, 0.3, 1.1, 2.4, 4.1, 8.3, 23.7, 82.8]),
    ]

    fig, ax = plt.subplots(figsize=(9, 5))
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]

    for (T, RH, ref), c in zip(cases, colors):
        ref = np.array(ref)
        computed = absorption_coefficient(OCTAVE_BAND_FREQUENCIES_HZ, T, RH) * 1000.0
        ax.loglog(OCTAVE_BAND_FREQUENCIES_HZ, ref, "o", color=c, markersize=8,
                  markeredgecolor="black", markeredgewidth=0.5,
                  label=f"ISO Table 2: {T} C / {RH}% RH")
        ax.loglog(OCTAVE_BAND_FREQUENCIES_HZ, computed, "-", color=c,
                  lw=1.5, alpha=0.85)

    ax.set_xlabel("Octave-band centre frequency (Hz)", fontsize=11)
    ax.set_ylabel(r"Atmospheric absorption $\alpha$ (dB/km)", fontsize=11)
    ax.set_title(
        "Validation against ISO 9613-2:1996 Table 2\n"
        "Lines: this implementation. Points: standard's tabulated values.",
        fontsize=12,
    )
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(loc="lower right", fontsize=9)
    fig.tight_layout()
    fig.savefig("docs/validation.png", dpi=150)
    print("Saved docs/validation.png")


if __name__ == "__main__":
    main()
