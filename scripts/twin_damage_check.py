"""Case B7a (docs/17 section 8), first check of the twin field with damage (PINNACLE Phase 55).

``decks/twin/B7a_mg_twin_lamella_damage.i``: a {10-12} twin lamella in a Mg plate thickens
under c-axis tension; displacement, twin order parameter and damage are solved together.
The script runs the deck and a control with a uniform fracture energy
(``Gc_interface_value = 1``, written to results/twin/), and reports

* convergence, the time and the place at which the damage reaches 1,
* the damage on the twin boundary, in the middle of the twin and in the matrix,
* the AT2 strength of the crystal and of the boundary (closed form),
* that the mean and the minimum of the damage never decrease.

Usage: python scripts/twin_damage_check.py [--no-run]
Writes results/twin/B7a_summary.csv and figures/twin/B7a_mg_twin_lamella_damage.png.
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
CASE, CONTROL = "B7a_mg_twin_lamella_damage", "B7a_control_uniform_gc"
# as in the deck (um, MPa)
PLATE_X, PLATE_Y, YOUNG, GC, L0, WEAK = 40.0, 60.0, 48490.0, 67.0, 2.0, 0.25
NORMAL, CENTER = np.array([0.683986, 0.729495]), np.array([20.0, 30.0])


def history(case: str) -> dict[str, np.ndarray]:
    path = ROOT / "results" / "twin" / case / "solver_history.csv"
    data = np.genfromtxt(path, delimiter=",", names=True)
    return {name: np.atleast_1d(data[name]) for name in data.dtype.names}


def run(deck: Path) -> float:
    start = time.time()
    # output_dir of the deck is relative to the working directory: run in the deck folder
    subprocess.run(["pinnacle", "run", str(deck)], check=True, cwd=ROOT / "decks" / "twin")
    return time.time() - start


def control_deck() -> Path:
    """The case deck with a uniform fracture energy, written next to the results."""
    text = (ROOT / "decks" / "twin" / f"{CASE}.i").read_text()
    old = "Gc_interface_value    = 0.25"
    assert text.count(old) == 1 and text.count(f"twin/{CASE}\n") == 1
    text = text.replace(old, "Gc_interface_value    = 1.0 ")
    text = text.replace(f"twin/{CASE}\n", f"twin/{CONTROL}\n")
    path = ROOT / "results" / "twin" / f"{CONTROL}.i"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def fields(case: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    path = ROOT / "results" / "twin" / case / "fields.vtk"
    nodes, eta = read_vtk_scalar(path, "field_eta")
    _, damage = read_vtk_scalar(path, "field_d")
    return nodes, eta, damage


def evaluate(case: str, wall: float) -> tuple[list[tuple[str, str, float, float]], dict]:
    h = history(case)
    nodes, eta, damage = fields(case)
    distance = (nodes[:, :2] - CENTER) @ NORMAL
    inner = (nodes[:, 0] > 8.0) & (nodes[:, 0] < 32.0)  # away from the ends of the lamella
    boundary = damage[inner & (eta > 0.3) & (eta < 0.7)].mean()
    twin = damage[inner & (np.abs(distance) < 2.0)].mean()
    matrix = damage[inner & (np.abs(distance) > 18.0)].mean()
    broken = nodes[damage > 0.9]
    reached = h["d_max"] > 0.99
    t_break = h["t"][np.argmax(reached)] if reached.any() else float("nan")
    top_left = (nodes[:, 0] < 12.0) & (nodes[:, 1] > 55.0)
    rows = [
        (case, "twin fraction (mean of eta), first step", h["eta_mean"][0], float("nan")),
        (case, "twin fraction (mean of eta), end", h["eta_mean"][-1], float("nan")),
        (case, "time at which the damage first exceeds 0.99, s", t_break, float("nan")),
        (case, "nodes with damage above 0.9", float(len(broken)), float("nan")),
        (
            case,
            "smallest x of a node with damage above 0.9, um",
            broken[:, 0].min() if len(broken) else float("nan"),
            float("nan"),
        ),
        (
            case,
            "largest y of a node with damage above 0.9, um",
            broken[:, 1].max() if len(broken) else float("nan"),
            float("nan"),
        ),
        (case, "largest damage at the upper end of the lamella", damage[top_left].max(), float("nan")),
        (case, "largest damage", damage.max(), 1.0),
        (case, "damage on the twin boundary (0.3 < eta < 0.7)", boundary, float("nan")),
        (case, "damage in the middle of the twin", twin, float("nan")),
        (case, "damage in the matrix (more than 18 um away)", matrix, float("nan")),
        (case, "boundary over matrix", boundary / matrix, float("nan")),
        (case, "smallest change of the mean damage in a step", np.diff(h["d_mean"]).min(), 0.0),
        (case, "smallest change of the least damage in a step", np.diff(h["d_min"]).min(), 0.0),
        (case, "end time, s", h["t"][-1], float("nan")),
        (case, "steps not converged", float(np.sum(h["converged"] < 0.5)), 0.0),
        (case, "largest number of Newton iterations", h["newton_iters"].max(), float("nan")),
        (case, "wall time, s", wall, float("nan")),
    ]
    return rows, {"h": h, "nodes": nodes, "eta": eta, "damage": damage}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-run", action="store_true", help="only evaluate existing results")
    args = parser.parse_args()
    wall = {CASE: float("nan"), CONTROL: float("nan")}
    control = control_deck()
    if not args.no_run:
        wall[CASE] = run(ROOT / "decks" / "twin" / f"{CASE}.i")
        wall[CONTROL] = run(control)

    strength = 9.0 / 16.0 * np.sqrt(YOUNG * GC / (3.0 * L0))
    rows: list[tuple[str, str, float, float]] = [
        (CASE, "AT2 uniaxial strength of the crystal (closed form), MPa", float("nan"), strength),
        (
            CASE,
            "AT2 uniaxial strength in the middle of the boundary, MPa",
            float("nan"),
            strength * np.sqrt(WEAK),
        ),
    ]
    data = {}
    for case in (CASE, CONTROL):
        case_rows, data[case] = evaluate(case, wall[case])
        rows += case_rows

    figures = ROOT / "figures" / "twin"
    figures.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(
        1, 5, figsize=(17.5, 4.0), gridspec_kw={"width_ratios": [1.0, 1.0, 1.0, 1.5, 1.5]}
    )
    nodes = data[CASE]["nodes"]
    nx = np.unique(nodes[:, 0]).size
    extent = (0, PLATE_X, 0, PLATE_Y)
    panels = [
        (data[CASE]["eta"], "eta at the end", "viridis", 1.0),
        (data[CASE]["damage"], "damage, boundary at 0.25 Gc", "magma", 0.3),
        (data[CONTROL]["damage"], "damage, uniform Gc (control)", "magma", 0.3),
    ]
    for ax, (field, title, cmap, top) in zip(axes[:3], panels):
        image = ax.imshow(
            field.reshape(-1, nx), origin="lower", extent=extent, cmap=cmap, vmin=0, vmax=top
        )
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("x (um)")
        fig.colorbar(image, ax=ax, fraction=0.046, extend="max" if top < 1 else "neither")
    axes[0].set_ylabel("y (um), c axis and load")
    for case, color, label in ((CASE, "tab:red", "boundary at 0.25 Gc"), (CONTROL, "gray", "uniform Gc")):
        h = data[case]["h"]
        axes[3].plot(h["t"], h["d_max"], color=color, label=f"largest damage, {label}")
        axes[3].plot(h["t"], h["eta_mean"], color=color, ls="--", label=f"twin fraction, {label}")
    axes[3].set_xlabel("time (s)")
    axes[3].legend(frameon=False, fontsize=7)
    # stress-strain curve of the plate (history columns of PINNACLE from Phase 59 on)
    if "mean_stress_11" in data[CASE]["h"]:
        for case, color, label in ((CASE, "tab:red", "boundary at 0.25 Gc"), (CONTROL, "gray", "uniform Gc")):
            h = data[case]["h"]
            axes[4].plot(100.0 * h["mean_strain_11"], h["mean_stress_11"], color=color, label=label)
        axes[4].set_xlabel("mean axial strain (%)")
        axes[4].set_ylabel("mean axial stress (MPa)")
        axes[4].set_ylim(0.0, None)
        axes[4].legend(frameon=False, fontsize=7)
    else:
        axes[4].set_axis_off()
    fig.tight_layout()
    fig.savefig(figures / f"{CASE}.png", dpi=200)
    plt.close(fig)

    out = ROOT / "results" / "twin" / "B7a_summary.csv"
    with out.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", "quantity", "pinnacle", "reference"])
        writer.writerows(rows)
    for case, name, value, reference in rows:
        tag = "ctl" if case == CONTROL else "B7a"
        print(f"{tag}  {name:58s} {value:14.6g} {reference:14.6g}")


if __name__ == "__main__":
    main()
