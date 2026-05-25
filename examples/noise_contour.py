"""
Noise contour map example.

Compute L_Aeq on a 2D grid around two industrial point sources and
plot the noise contours over a 2 km x 2 km area. This is the kind of
visualisation used for site-permit applications.

Run:
    python examples/noise_contour.py
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from iso9613 import (
    A_WEIGHTING_DB,
    Atmosphere,
    PropagationGeometry,
    propagate,
)


def laeq_at(
    source_xyz: tuple[float, float, float],
    receiver_xyz: tuple[float, float, float],
    Lw_band: np.ndarray,
    atm: Atmosphere,
    G_middle: float = 1.0,
) -> float:
    """Compute L_Aeq at a single receiver from a single point source."""
    sx, sy, sz = source_xyz
    rx, ry, rz = receiver_xyz
    dx = rx - sx
    dy = ry - sy
    distance = np.sqrt(dx * dx + dy * dy)
    if distance < 1.0:           # avoid singularity
        distance = 1.0
    geom = PropagationGeometry(
        source_height_m=sz, receiver_height_m=rz,
        distance_m=distance,
        G_source=0.0, G_middle=G_middle, G_receiver=G_middle,
    )
    res = propagate(geom, atm)
    return res.receiver_LAeq(Lw_band)


def sum_dba(levels_db):
    """Energetic (incoherent) sum of A-weighted sound levels."""
    return 10 * np.log10(np.sum(10 ** (np.asarray(levels_db) / 10.0)))


def main() -> None:
    atm = Atmosphere(temperature_c=10.0, relative_humidity_pct=70.0)

    # Two industrial sources -- e.g. a compressor (high-frequency) and
    # a low-frequency fan stack.
    sources = [
        # (x, y, z, L_w per band)
        (500.0, 500.0, 4.0,
         np.array([95.0, 96.0, 98.0, 100.0, 102.0, 101.0, 99.0, 95.0])),
        (1200.0, 1100.0, 6.0,
         np.array([105.0, 103.0, 100.0, 97.0, 94.0, 91.0, 88.0, 84.0])),
    ]

    # Build a grid of receivers
    xs = np.linspace(0, 2000, 121)
    ys = np.linspace(0, 2000, 121)
    XX, YY = np.meshgrid(xs, ys)
    receiver_z = 1.5

    LAeq_total = np.full(XX.shape, -np.inf)
    for sx, sy, sz, Lw in sources:
        L_grid = np.zeros_like(XX)
        for i in range(XX.shape[0]):
            for j in range(XX.shape[1]):
                L_grid[i, j] = laeq_at(
                    (sx, sy, sz),
                    (XX[i, j], YY[i, j], receiver_z),
                    Lw, atm,
                )
        # Energetic sum across sources (incoherent)
        LAeq_total = 10 * np.log10(
            10 ** (LAeq_total / 10.0) + 10 ** (L_grid / 10.0)
        )

    fig, ax = plt.subplots(figsize=(8, 7))
    levels = [35, 40, 45, 50, 55, 60, 65, 70, 75]
    cs = ax.contourf(XX, YY, LAeq_total, levels=levels,
                     cmap="YlOrRd", extend="both")
    cs2 = ax.contour(XX, YY, LAeq_total, levels=levels,
                     colors="k", linewidths=0.5, alpha=0.5)
    ax.clabel(cs2, inline=True, fontsize=8, fmt="%d dB(A)")

    # Mark sources
    for sx, sy, sz, _ in sources:
        ax.plot(sx, sy, "k*", markersize=14, markeredgecolor="white",
                markeredgewidth=1.2)
        ax.annotate(f"{sz:.0f} m source",
                    xy=(sx, sy), xytext=(sx + 30, sy + 30),
                    fontsize=8, color="black",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none",
                              alpha=0.7))

    cbar = fig.colorbar(cs, ax=ax, shrink=0.85)
    cbar.set_label("L_Aeq [dB(A)]")
    ax.set_aspect("equal")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title("Industrial noise contour map\n"
                 "ISO 9613-2, porous ground, 10 C / 70% RH, receivers at 1.5 m")
    fig.tight_layout()
    fig.savefig("examples/noise_contour.png", dpi=130)
    print("Saved: examples/noise_contour.png")


if __name__ == "__main__":
    main()
