"""Case B1 with magnesium (docs/17 section 7): a plate with one prescribed twin lamella.

Runs ``decks/twin/B1_mg_twin_lamella_plate.i`` with ``pinnacle run`` and compares the damage
field with the closed form of the AT2 model under a uniform driving energy ``H``:

* bulk, far from the lamella:  d = 2H / (Gc/l0 + 2H);
* twin boundaries, fracture energy ``s Gc``: the damage lies between the bulk value and
  2H / (s Gc/l0 + 2H), the value a band much wider than ``l0`` would reach.

``H`` is the tensile part (spectral split) of the plane-stress elastic energy of the plate at
the prescribed strain with the lateral face free: the in-plane strains are eps and -nu eps,
so 2H = [lambda* (1 - nu)^2 + 2 mu] eps^2 with lambda* = E nu / (1 - nu^2); the compressive
principal strain does not drive damage.

Usage: python scripts/twin_b1_check.py [--no-run]
Writes results/twin/B1_summary.csv and figures/twin/B1_mg_twin_lamella_plate.png.
"""

from __future__ import annotations

import argparse
import csv
import subprocess
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pinnacle.materials.rotations import bunge_rotation
from pinnacle.materials.twin_geometry import twin_system

ROOT = Path(__file__).resolve().parents[1]
CASE = "B1_mg_twin_lamella_plate"
YOUNG, POISSON = 48490.0, 0.2897  # MPa, as in the deck
GC, L0, SCALE = 1.2, 5.0, 0.25  # MPa um, um, interface multiplier
STRAIN, SIDE, THICKNESS = 1.0e-3, 100.0, 12.0  # -, um, um


def read_vtk(path: Path) -> dict[str, np.ndarray]:
    """Nodes and the nodal scalars of a legacy ASCII VTK file written by PINNACLE."""
    lines = path.read_text().splitlines()
    out: dict[str, np.ndarray] = {}
    i = 0
    while i < len(lines):
        parts = lines[i].split()
        if parts[:1] == ["POINTS"]:
            n = int(parts[1])
            out["nodes"] = np.array(
                [row.split() for row in lines[i + 1 : i + 1 + n]], dtype=float
            )
            i += n
        elif parts[:1] == ["SCALARS"]:
            n = out["nodes"].shape[0]
            out[parts[1]] = np.array(lines[i + 2 : i + 2 + n], dtype=float)
            i += n + 1
        i += 1
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--no-run", action="store_true", help="only evaluate existing results"
    )
    args = parser.parse_args()

    wall = float("nan")
    if not args.no_run:
        start = time.time()
        # output_dir of the deck is relative to the working directory: run in the deck folder
        subprocess.run(
            ["pinnacle", "run", f"{CASE}.i"], check=True, cwd=ROOT / "decks" / "twin"
        )
        wall = time.time() - start

    fields = read_vtk(ROOT / "results" / "twin" / CASE / "fields.vtk")
    nodes, damage, scale = fields["nodes"], fields["damage"], fields["gc_scale"]

    normal, _, _ = twin_system("hcp", "tensile_1012", 1, 1.624)
    n_sample = bunge_rotation(180.0, 90.0, 90.0) @ normal
    distance = (nodes[:, 0] - SIDE / 2) * n_sample[0] + (
        nodes[:, 1] - SIDE / 2
    ) * n_sample[1]
    far = np.abs(distance) > 0.3 * SIDE
    on_boundary = np.abs(np.abs(distance) - THICKNESS / 2) < 1.5
    middle = np.abs(distance) < 1.0

    lam = YOUNG * POISSON / (1.0 - POISSON**2)  # plane-stress Lame constant
    mu = YOUNG / (2.0 * (1.0 + POISSON))
    two_h = (lam * (1.0 - POISSON) ** 2 + 2.0 * mu) * STRAIN**2
    closed_bulk = two_h / (GC / L0 + two_h)
    closed_band = two_h / (SCALE * GC / L0 + two_h)
    bulk, spread = float(damage[far].mean()), float(np.ptp(damage[far]))
    peak, mid = float(damage[on_boundary].max()), float(damage[middle].mean())

    rows = [
        ["quantity", "model", "closed_form", "relative_deviation"],
        [
            "bulk damage",
            f"{bulk:.6g}",
            f"{closed_bulk:.6g}",
            f"{(bulk - closed_bulk) / closed_bulk:.3g}",
        ],
        ["bulk damage spread (max - min)", f"{spread:.3g}", "0", ""],
        [
            "peak damage on the twin boundaries",
            f"{peak:.6g}",
            f"between {closed_bulk:.6g} and {closed_band:.6g}",
            "",
        ],
        [
            "damage maximum of the plate",
            f"{float(damage.max()):.6g}",
            "equals the peak on the boundaries",
            "",
        ],
        ["damage in the middle of the lamella", f"{mid:.6g}", "", ""],
        [
            "gc_scale minimum",
            f"{float(scale.min()):.6g}",
            f"{SCALE:.6g} on the plane, above it at the nodes",
            "",
        ],
        ["gc_scale maximum", f"{float(scale.max()):.6g}", "1", ""],
        ["wall time (s)", f"{wall:.3g}", "", ""],
    ]
    with (ROOT / "results" / "twin" / "B1_summary.csv").open("w", newline="") as handle:
        csv.writer(handle).writerows(rows)
    for row in rows:
        print(" | ".join(row))

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2))
    n_side = round(np.sqrt(nodes.shape[0]))
    order = np.lexsort((nodes[:, 0], nodes[:, 1]))
    grid = lambda v: v[order].reshape(n_side, n_side)
    extent = (0.0, SIDE, 0.0, SIDE)
    im = axes[0].imshow(grid(scale), origin="lower", extent=extent, cmap="viridis")
    axes[0].set_title("fracture energy multiplier $G_c(x)/G_c$")
    fig.colorbar(im, ax=axes[0], shrink=0.85)
    im = axes[1].imshow(grid(damage), origin="lower", extent=extent, cmap="magma")
    axes[1].set_title("damage $d$ at 0.1 % strain")
    fig.colorbar(im, ax=axes[1], shrink=0.85)
    for ax in axes[:2]:
        ax.set_xlabel("x (µm), load direction")
        ax.set_ylabel("y (µm)")
    idx = np.argsort(distance)
    axes[2].plot(
        distance[idx], damage[idx], ".", ms=2, color="0.35", label="model, all nodes"
    )
    axes[2].axhline(closed_bulk, color="tab:blue", ls="--", label="closed form, bulk")
    axes[2].axhline(
        closed_band,
        color="tab:red",
        ls=":",
        label="closed form, wide band of 0.25 $G_c$",
    )
    for sign in (-1, 1):
        axes[2].axvline(sign * THICKNESS / 2, color="0.7", lw=0.8)
    axes[2].set_xlabel("signed distance from the lamella mid-plane (µm)")
    axes[2].set_ylabel("damage $d$")
    axes[2].set_ylim(bottom=0.0)
    axes[2].legend(fontsize=8)
    fig.suptitle(
        "Case B1: Mg plate with a prescribed {10-12} twin lamella (PINNACLE Phase 51)"
    )
    fig.tight_layout()
    out = ROOT / "figures" / "twin" / "B1_mg_twin_lamella_plate.png"
    fig.savefig(out, dpi=160)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
