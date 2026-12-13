"""Cases A2 and A4 (docs/17 section 7), first check of the twin phase field (PINNACLE Phase 52).

A2, ``decks/twin/A2_twin_boundary_shear_strip.i``: a planar twin boundary in a strip under a
held shear displacement U. The stress is uniform, the boundary moves at v = 6 L delta gamma tau
and the twin thickness follows

    T(t) = U/gamma - (U/gamma - T0) exp(-t / t_r),   t_r = H / (6 L delta mu gamma^2),

with delta = sqrt(kappa / (2 W)) the half-width of the boundary.

A4 (first step), ``decks/twin/A4_mg_twin_lamella_thickening.i``: a seeded {10-12} lamella in a
Mg plate pulled along the c axis. The twin fraction that removes the stress is the lever rule
elongation / (H eps0_yy), eps0_yy the y-y component of the twin strain.

Usage: python scripts/twin_phase_field_check.py [--no-run]
Writes results/twin/A2_A4_summary.csv and figures/twin/A2_twin_boundary_shear_strip.png,
figures/twin/A4_mg_twin_lamella_thickening.png.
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
A2, A4 = "A2_twin_boundary_shear_strip", "A4_mg_twin_lamella_thickening"
# A2, as in the deck (dimensionless)
GAMMA, TOP, START, MOBILITY, KAPPA, WELL, MU, HEIGHT = (
    0.1,
    0.05,
    0.3,
    10.0,
    8.0e-4,
    1.0,
    1.0,
    1.0,
)
# A4, as in the deck (um, s)
PLATE_X, PLATE_Y, THICKNESS = 40.0, 60.0, 12.0


def history(case: str) -> dict[str, np.ndarray]:
    """Columns of solver_history.csv."""
    path = ROOT / "results" / "twin" / case / "solver_history.csv"
    with path.open() as handle:
        names = handle.readline().strip().split(",")
    data = np.atleast_2d(np.loadtxt(path, delimiter=",", skiprows=1))
    return {name: data[:, i] for i, name in enumerate(names)}


def read_vtk_scalar(path: Path, name: str) -> tuple[np.ndarray, np.ndarray]:
    """Nodes and one nodal scalar of a legacy ASCII VTK file written by PINNACLE."""
    lines = path.read_text().splitlines()
    nodes = values = None
    for i, line in enumerate(lines):
        parts = line.split()
        if parts[:1] == ["POINTS"]:
            n = int(parts[1])
            nodes = np.array(
                [row.split() for row in lines[i + 1 : i + 1 + n]], dtype=float
            )
        elif parts[:2] == ["SCALARS", name] and nodes is not None:
            values = np.array(lines[i + 2 : i + 2 + nodes.shape[0]], dtype=float)
    if nodes is None or values is None:
        raise SystemExit(f"{path}: no nodal scalar {name!r}")
    return nodes, values


def run(case: str) -> float:
    start = time.time()
    # output_dir of the deck is relative to the working directory: run in the deck folder
    subprocess.run(
        ["pinnacle", "run", f"{case}.i"], check=True, cwd=ROOT / "decks" / "twin"
    )
    return time.time() - start


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--no-run", action="store_true", help="only evaluate existing results"
    )
    args = parser.parse_args()
    wall = {A2: float("nan"), A4: float("nan")}
    if not args.no_run:
        wall = {case: run(case) for case in (A2, A4)}
    rows: list[tuple[str, str, float, float]] = []
    figures = ROOT / "figures" / "twin"
    figures.mkdir(parents=True, exist_ok=True)

    # ---- A2
    h = history(A2)
    delta = np.sqrt(KAPPA / (2.0 * WELL))
    t_r = HEIGHT / (6.0 * MOBILITY * delta * MU * GAMMA**2)
    closed = TOP / GAMMA - (TOP / GAMMA - START) * np.exp(-h["t"] / t_r)
    error = h["eta_mean"] - closed
    rows += [
        (A2, "relaxation time t_r (closed form)", float("nan"), t_r),
        (A2, "twin thickness after the first step", h["eta_mean"][0], closed[0]),
        (A2, "twin thickness at the end", h["eta_mean"][-1], closed[-1]),
        (A2, "largest difference of the thickness", np.max(np.abs(error)), 0.0),
        (
            A2,
            "largest increase of the free energy in a step",
            np.max(np.diff(h["energy"])),
            0.0,
        ),
        (
            A2,
            "largest number of Newton iterations",
            h["newton_iters"].max(),
            float("nan"),
        ),
        (A2, "wall time, s", wall[A2], float("nan")),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.4))
    axes[0].plot(h["t"], closed, "k-", lw=1.2, label="closed form")
    axes[0].plot(h["t"], h["eta_mean"], "o", ms=3, color="tab:blue", label="PINNACLE")
    axes[0].axhline(TOP / GAMMA, color="gray", ls=":", lw=0.8)
    axes[0].set_xlabel("time (dimensionless)")
    axes[0].set_ylabel("twin thickness / strip height")
    axes[0].legend(frameon=False)
    axes[1].plot(h["t"], 100.0 * error / closed, color="tab:blue")
    axes[1].set_xlabel("time (dimensionless)")
    axes[1].set_ylabel("difference to the closed form (%)")
    fig.tight_layout()
    fig.savefig(figures / f"{A2}.png", dpi=200)
    plt.close(fig)

    # ---- A4
    h = history(A4)
    normal, direction, shear = twin_system("hcp", "tensile_1012", 1, 1.624)
    rotation = bunge_rotation(180.0, 90.0, 90.0)
    n_s, m_s = rotation @ normal, rotation @ direction
    eps_yy = shear * m_s[1] * n_s[1]
    elongation = 0.90 + 0.25 * (h["t"] / 3.0 + 1.0 - np.abs(h["t"] / 3.0 - 1.0))
    lever = elongation / (PLATE_Y * eps_yy)
    nodes, eta = read_vtk_scalar(
        ROOT / "results" / "twin" / A4 / "fields.vtk", "field_eta"
    )
    distance = (nodes[:, 0] - PLATE_X / 2) * n_s[0] + (nodes[:, 1] - PLATE_Y / 2) * n_s[
        1
    ]
    inner = (nodes[:, 0] > 5.0) & (nodes[:, 0] < PLATE_X - 5.0)
    rows += [
        (A4, "twin shear", float("nan"), shear),
        (A4, "y-y component of the twin strain", float("nan"), eps_yy),
        (A4, "twin fraction after the first step", h["eta_mean"][0], lever[0]),
        (
            A4,
            "twin fraction at the end of the ramp (t = 3 s)",
            np.interp(3.0, h["t"], h["eta_mean"]),
            np.interp(3.0, h["t"], lever),
        ),
        (A4, "twin fraction at the end (t = 4 s)", h["eta_mean"][-1], lever[-1]),
        (
            A4,
            "smallest eta within 3 um of the mid-plane, away from the sides",
            eta[inner & (np.abs(distance) < 3.0)].min(),
            1.0,
        ),
        (
            A4,
            "largest eta farther than 20 um from the mid-plane",
            eta[np.abs(distance) > 20.0].max(),
            0.0,
        ),
        (A4, "smallest and largest eta: smallest", eta.min(), 0.0),
        (A4, "smallest and largest eta: largest", eta.max(), 1.0),
        (
            A4,
            "largest number of Newton iterations",
            h["newton_iters"].max(),
            float("nan"),
        ),
        (A4, "steps not converged", float(np.sum(h["converged"] < 0.5)), 0.0),
        (A4, "wall time, s", wall[A4], float("nan")),
    ]
    fig, axes = plt.subplots(
        1, 2, figsize=(9.0, 4.2), gridspec_kw={"width_ratios": [1.0, 1.25]}
    )
    nx = np.unique(nodes[:, 0]).size
    grid = eta.reshape(-1, nx)
    image = axes[0].imshow(
        grid,
        origin="lower",
        extent=(0, PLATE_X, 0, PLATE_Y),
        cmap="viridis",
        vmin=0,
        vmax=1,
    )
    x = np.array([0.0, PLATE_X])
    for offset in (-THICKNESS / 2, THICKNESS / 2):  # the seeded lamella
        y = PLATE_Y / 2 + (offset - (x - PLATE_X / 2) * n_s[0]) / n_s[1]
        axes[0].plot(x, y, "w--", lw=0.9)
    axes[0].set_xlim(0, PLATE_X)
    axes[0].set_ylim(0, PLATE_Y)
    axes[0].set_xlabel("x (um)")
    axes[0].set_ylabel("y (um), c axis and load")
    axes[0].set_title("eta at t = 4 s; dashed: seeded lamella", fontsize=9)
    fig.colorbar(image, ax=axes[0], fraction=0.046)
    axes[1].plot(h["t"], lever, "k-", lw=1.2, label="lever rule (stress-free)")
    axes[1].plot(h["t"], h["eta_mean"], color="tab:blue", label="PINNACLE, mean of eta")
    axes[1].set_xlabel("time (s)")
    axes[1].set_ylabel("twin volume fraction")
    axes[1].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(figures / f"{A4}.png", dpi=200)
    plt.close(fig)

    out = ROOT / "results" / "twin" / "A2_A4_summary.csv"
    with out.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", "quantity", "pinnacle", "reference"])
        writer.writerows(rows)
    for case, name, value, reference in rows:
        print(f"{case[:2]}  {name:62s} {value:14.6g} {reference:14.6g}")


if __name__ == "__main__":
    main()
