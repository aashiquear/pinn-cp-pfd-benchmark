"""Case A1 (docs/17 section 7): a planar twin boundary at rest, against the closed form.

``decks/twin/A1_twin_boundary_at_rest.i``: the strip of case A2 held at the displacement
that leaves it free of stress, with a boundary seeded at twice its equilibrium width. The
script reports

* the profile of the order parameter at the end against
  ``1/2 [1 - tanh((y - y0) / (2 delta))]``, with ``y0`` where the profile passes 0.5,
* the width between eta = 0.9 and eta = 0.1 against ``2 delta ln 9``,
* the energy of the strip per unit area of the boundary against ``sqrt(2 kappa W) / 6``,
* the position of the boundary over the run and the largest mean shear stress.

Usage: python scripts/twin_boundary_rest_check.py [--no-run]
Writes results/twin/A1_summary.csv and figures/twin/A1_twin_boundary_at_rest.png.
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
from twin_phase_field_check import read_vtk_scalar

ROOT = Path(__file__).resolve().parents[1]
CASE = "A1_twin_boundary_at_rest"
# as in the deck (dimensionless)
HEIGHT, WIDTH, WELL, KAPPA, START = 1.0, 0.02, 1.0, 8.0e-4, 0.3


def history() -> dict[str, np.ndarray]:
    path = ROOT / "results" / "twin" / CASE / "solver_history.csv"
    data = np.genfromtxt(path, delimiter=",", names=True)
    return {name: np.atleast_1d(data[name]) for name in data.dtype.names}


def crossing(y: np.ndarray, eta: np.ndarray, level: float) -> float:
    """Height at which the profile (falling with y) passes ``level``, linear between nodes."""
    k = int(np.nonzero(eta < level)[0][0])
    return float(
        y[k - 1] + (eta[k - 1] - level) / (eta[k - 1] - eta[k]) * (y[k] - y[k - 1])
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--no-run", action="store_true", help="only evaluate existing results"
    )
    args = parser.parse_args()
    wall = float("nan")
    if not args.no_run:
        start = time.time()
        subprocess.run(
            ["pinnacle", "run", f"{CASE}.i"], check=True, cwd=ROOT / "decks" / "twin"
        )
        wall = time.time() - start

    h = history()
    nodes, eta = read_vtk_scalar(
        ROOT / "results" / "twin" / CASE / "fields.vtk", "field_eta"
    )
    left = np.isclose(nodes[:, 0], nodes[:, 0].min())
    order = np.argsort(nodes[left, 1])
    y, profile = nodes[left, 1][order], eta[left][order]
    delta = np.sqrt(KAPPA / (2.0 * WELL))
    position = crossing(y, profile, 0.5)
    closed = 0.5 * (1.0 - np.tanh((y - position) / (2.0 * delta)))
    width = crossing(y, profile, 0.1) - crossing(y, profile, 0.9)
    energy = float(h["energy"][-1]) / WIDTH
    closed_energy = np.sqrt(2.0 * KAPPA * WELL) / 6.0
    stress = (
        np.abs(h["mean_stress_01"]).max() if "mean_stress_01" in h else float("nan")
    )
    rows = [
        ("half-width delta (closed form)", float("nan"), delta),
        (
            "largest difference of the profile from the closed form",
            float(np.abs(profile - closed).max()),
            0.0,
        ),
        ("width between eta = 0.9 and eta = 0.1", width, 2.0 * delta * np.log(9.0)),
        ("energy per unit area of the boundary, end", energy, closed_energy),
        (
            "energy per unit area of the boundary, first step",
            float(h["energy"][0]) / WIDTH,
            closed_energy,
        ),
        (
            "largest increase of the energy in a step",
            float(np.diff(h["energy"]).max()),
            0.0,
        ),
        ("position of the boundary (eta = 0.5), end", position, START),
        (
            "largest change of the mean of eta in a step, times the height",
            float(np.abs(np.diff(h["eta_mean"])).max()) * HEIGHT,
            0.0,
        ),
        ("largest mean shear stress over the run", float(stress), 0.0),
        (
            "largest number of Newton iterations",
            float(h["newton_iters"].max()),
            float("nan"),
        ),
        ("steps not converged", float(np.sum(h["converged"] < 0.5)), 0.0),
        ("wall time, s", wall, float("nan")),
    ]
    rows = [row for row in rows if not (np.isnan(row[1]) and np.isnan(row[2]))]

    figures = ROOT / "figures" / "twin"
    figures.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(13.0, 3.6))
    near = np.abs(y - position) < 8.0 * delta
    seeded = 0.5 * (1.0 - np.tanh((y - START) / (4.0 * delta)))
    axes[0].plot(
        y[near], seeded[near], color="gray", ls=":", label="seeded (twice the width)"
    )
    axes[0].plot(y[near], closed[near], "k-", lw=1.2, label="closed form")
    axes[0].plot(
        y[near],
        profile[near],
        "o",
        ms=3,
        color="tab:blue",
        label=f"PINNACLE, t = {h['t'][-1]:.0f}",
    )
    axes[0].set_xlabel("y")
    axes[0].set_ylabel("eta")
    axes[0].legend(frameon=False, fontsize=8)
    axes[1].plot(y[near], profile[near] - closed[near], color="tab:blue")
    axes[1].axhline(0.0, color="k", lw=0.6)
    axes[1].set_xlabel("y")
    axes[1].set_ylabel("eta, PINNACLE - closed form")
    axes[2].plot(h["t"], h["energy"] / WIDTH, color="tab:blue", label="PINNACLE")
    axes[2].axhline(closed_energy, color="k", lw=1.0, label="sqrt(2 kappa W) / 6")
    axes[2].set_xlabel("time")
    axes[2].set_ylabel("energy per unit area of the boundary")
    axes[2].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(figures / f"{CASE}.png", dpi=200)
    plt.close(fig)

    out = ROOT / "results" / "twin" / "A1_summary.csv"
    with out.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", "quantity", "pinnacle", "closed_form"])
        writer.writerows((CASE, *row) for row in rows)
    for name, value, reference in rows:
        print(f"{name:62s} {value:14.6g} {reference:14.6g}")


if __name__ == "__main__":
    main()
