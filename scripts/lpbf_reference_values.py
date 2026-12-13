#!/usr/bin/env python3
"""Part V: figure of the NIST reference values in the convention of the model (section 6.17).

usage: python3 scripts/lpbf_reference_values.py

Reads `data/lpbf/in718/k5_ebsd3d_grain_statistics.csv` (scripts/lpbf_ebsd3d_grains.py),
`k5_xrct_porosity.csv` (scripts/lpbf_xrct_porosity.py) and the patch of the reference
point in `window/acceptance_*.csv`; writes `figures/lpbf/reference_grains_porosity.png`.
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "data/lpbf/in718"


def read(path: Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(line for line in fh if not line.startswith("#")))


def main() -> None:
    plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3})
    ebsd = {int(r["step"]): r for r in read(DATA / "k5_ebsd3d_grain_statistics.csv")}
    grains = {
        r["deck"]: r for r in read(DATA / "window/acceptance_solidification_grains.csv")
    }
    patch = {
        r["deck"]: r for r in read(DATA / "window/acceptance_patches_free_surface.csv")
    }
    model = grains["K_amb"]
    sets = [
        (
            "NIST map at 2 um",
            [float(ebsd[1][f"intercept_complete_{a}_um"]) for a in ("x", "y", "bd")],
            "C2",
        ),
        (
            "NIST map, every fifth voxel (10 um)",
            [float(ebsd[5][f"intercept_complete_{a}_um"]) for a in ("x", "y", "bd")],
            "C9",
        ),
        (
            "NIST map at 2 um, connected sets",
            [float(ebsd[1][f"intercept_connected_{a}_um"]) for a in ("x", "y", "bd")],
            "0.6",
        ),
        (
            "model, 10 um elements (reference point)",
            [float(model[f"complete_{a}_um"]) for a in ("x", "y", "bd")],
            "C0",
        ),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.7))
    x = np.arange(3)
    for k, (label, values, color) in enumerate(sets):
        axes[0].bar(x + 0.2 * (k - 1.5), values, 0.2, color=color, label=label)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(["X", "Y", "build direction"])
    axes[0].set_ylabel("mean linear intercept, 15 degree boundaries (um)")
    axes[0].set_ylim(0, 78)
    axes[0].legend(fontsize=7, loc="upper left", ncol=2)
    axes[0].grid(axis="x", visible=False)
    ct = [
        r
        for r in read(DATA / "k5_xrct_porosity.csv")
        if r["region"].startswith("built") and r["smallest_pore_voxels"] == "8"
    ]
    labels = [f"tomography,\nthreshold {int(r['threshold']) // 1000}k" for r in ct] + [
        "model, 1 % gas\nin the powder\n(assumed)"
    ]
    values = [float(r["porosity_pct"]) for r in ct] + [
        float(patch["K_amb"]["gas_pores_pct"])
    ]
    axes[1].bar(np.arange(len(values)), values, 0.6, color=["C2"] * len(ct) + ["C0"])
    axes[1].set_yscale("log")
    axes[1].set_xticks(np.arange(len(values)))
    axes[1].set_xticklabels(labels, fontsize=7)
    axes[1].set_ylabel("porosity of the built material (%)")
    axes[1].grid(axis="x", visible=False)
    for k, value in enumerate(values):
        axes[1].annotate(
            f"{value:.4g}",
            (k, value),
            textcoords="offset points",
            xytext=(0, 3),
            ha="center",
            fontsize=8,
        )
    fig.tight_layout()
    target = REPO / "figures/lpbf/reference_grains_porosity.png"
    fig.savefig(target, dpi=200)
    print("wrote", target.relative_to(REPO))


if __name__ == "__main__":
    main()
