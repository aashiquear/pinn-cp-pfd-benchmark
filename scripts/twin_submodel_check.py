"""Case C1a (docs/17 section 5, item M1), first check of the one-way sub-model (PINNACLE Phase 56).

Three runs of the twin lamella plate of case B7a to 0.7 s:

* ``C1a_global``: the deck of B7a (h = 1 um) with 14 steps and a ``field_series_recorder``
  on the displacement; written to results/twin/ by this script;
* ``C1a_mg_twin_lamella_patch`` (``decks/twin/``): the region 8 < x < 32, 14 < y < 46 um at
  h = 1/3 um, its four faces following the stored displacement of the global run;
* ``C1a_reference``: the whole plate at h = 1/3 um (the deck of B7a with 120 x 180
  elements and 14 steps), written to results/twin/ by this script.

The script compares, inside the patch and 2 um away from its faces, the twin order
parameter and the damage of the patch and of the global run with the reference.

Usage: python scripts/twin_submodel_check.py [--no-run]
Writes results/twin/C1a_summary.csv and figures/twin/C1a_mg_twin_lamella_patch.png.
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
SOURCE = "B7a_mg_twin_lamella_damage"
GLOBAL, PATCH, REFERENCE = "C1a_global", "C1a_mg_twin_lamella_patch", "C1a_reference"
X0, Y0, X1, Y1 = 8.0, 14.0, 32.0, 46.0  # the patch (um), as in its deck
MARGIN = 2.0  # um, left out next to the patch faces
NORMAL, CENTER = np.array([0.683986, 0.729495]), np.array([20.0, 30.0])
RECORDER = """
[Utilities]
  [./send]
    kind     = field_series_recorder
    variable = u
    file     = ../twin/C1a_global/displacement_series.npz
  []
[]
"""


def derived_deck(name: str, divisions: str | None, recorder: bool) -> Path:
    """The deck of B7a with 14 steps, written next to the results (run from results/twin)."""
    text = (ROOT / "decks" / "twin" / f"{SOURCE}.i").read_text()
    for old, new in (
        (f"../../results/twin/{SOURCE}\n", f"../twin/{name}\n"),
        ("n_steps                   = 24\n", "n_steps                   = 14\n"),
    ):
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    if divisions is not None:
        old = "divisions = '40 60' "
        assert text.count(old) == 1
        text = text.replace(old, f"divisions = '{divisions}'")
    if recorder:
        text += RECORDER
    path = ROOT / "results" / "twin" / f"{name}.i"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def run(deck: Path) -> float:
    start = time.time()
    # paths in a deck are relative to the working directory: run in the deck's folder
    subprocess.run(["pinnacle", "run", deck.name], check=True, cwd=deck.parent)
    return time.time() - start


def load(case: str) -> dict[str, np.ndarray]:
    folder = ROOT / "results" / "twin" / case
    nodes, eta = read_vtk_scalar(folder / "fields.vtk", "field_eta")
    _, damage = read_vtk_scalar(folder / "fields.vtk", "field_d")
    hist = np.genfromtxt(folder / "solver_history.csv", delimiter=",", names=True)
    return {
        "xy": nodes[:, :2],
        "eta": eta,
        "d": damage,
        "not_converged": float(np.sum(np.atleast_1d(hist["converged"]) < 0.5)),
        "newton": float(np.atleast_1d(hist["newton_iters"]).max()),
    }


def key(xy: np.ndarray) -> np.ndarray:
    """Integer node label on the 1/3 um lattice shared by the three meshes."""
    ij = np.rint(xy * 3.0).astype(np.int64)
    return ij[:, 0] * 100_000 + ij[:, 1]


def on_reference(
    run_: dict, ref: dict, name: str
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Values of a run and of the reference at the run's nodes inside the patch interior."""
    xy = run_["xy"]
    inside = (
        (xy[:, 0] >= X0 + MARGIN - 1e-9)
        & (xy[:, 0] <= X1 - MARGIN + 1e-9)
        & (xy[:, 1] >= Y0 + MARGIN - 1e-9)
        & (xy[:, 1] <= Y1 - MARGIN + 1e-9)
    )
    order = np.argsort(key(ref["xy"]))
    pos = np.searchsorted(key(ref["xy"])[order], key(xy[inside]))
    index = order[pos]
    assert np.allclose(ref["xy"][index], xy[inside], atol=1e-6)
    return xy[inside], run_[name][inside], ref[name][index]


def zone_means(run_: dict) -> dict[str, float]:
    """Mean damage on the twin boundary, in the twin and in the matrix, inside the patch interior."""
    xy = run_["xy"]
    inside = (
        (xy[:, 0] >= X0 + MARGIN)
        & (xy[:, 0] <= X1 - MARGIN)
        & (xy[:, 1] >= Y0 + MARGIN)
        & (xy[:, 1] <= Y1 - MARGIN)
    )
    distance = (xy - CENTER) @ NORMAL
    eta, d = run_["eta"], run_["d"]
    return {
        "boundary": d[inside & (eta > 0.3) & (eta < 0.7)].mean(),
        "twin": d[inside & (np.abs(distance) < 1.5)].mean(),
        "matrix": d[inside & (np.abs(distance) > 10.0)].mean(),
        "eta_mean": eta[inside].mean(),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--no-run", action="store_true", help="only evaluate existing results"
    )
    args = parser.parse_args()
    decks = {
        GLOBAL: derived_deck(GLOBAL, None, recorder=True),
        PATCH: ROOT / "decks" / "twin" / f"{PATCH}.i",
        REFERENCE: derived_deck(REFERENCE, "120 180", recorder=False),
    }
    wall = dict.fromkeys(decks, float("nan"))
    if not args.no_run:
        for (
            case,
            deck,
        ) in decks.items():  # the global run first: the patch reads its series
            wall[case] = run(deck)

    data = {case: load(case) for case in decks}
    ref = data[REFERENCE]
    rows: list[tuple[str, str, float]] = []
    for case in (GLOBAL, PATCH):
        for name, label in (("eta", "twin order parameter"), ("d", "damage")):
            _, mine, theirs = on_reference(data[case], ref, name)
            rows.append(
                (
                    case,
                    f"{label}: relative L2 difference from the reference",
                    float(np.linalg.norm(mine - theirs) / np.linalg.norm(theirs)),
                )
            )
            rows.append(
                (
                    case,
                    f"{label}: largest difference",
                    float(np.abs(mine - theirs).max()),
                )
            )
    for case in decks:
        zones = zone_means(data[case])
        rows += [
            (case, "mean of eta in the patch interior", zones["eta_mean"]),
            (case, "damage on the twin boundary (0.3 < eta < 0.7)", zones["boundary"]),
            (case, "damage in the middle of the twin", zones["twin"]),
            (case, "damage in the matrix (more than 10 um away)", zones["matrix"]),
            (case, "boundary over matrix", zones["boundary"] / zones["matrix"]),
            (case, "nodes", float(len(data[case]["eta"]))),
            (case, "steps not converged", data[case]["not_converged"]),
            (case, "largest number of Newton iterations", data[case]["newton"]),
            (case, "wall time, s", wall[case]),
        ]

    figures = ROOT / "figures" / "twin"
    figures.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 4, figsize=(13.5, 4.2))
    top = float(ref["d"][(ref["xy"][:, 1] > Y0) & (ref["xy"][:, 1] < Y1)].max())
    for ax, case, title in (
        (axes[0], GLOBAL, "damage, global run (h = 1 um)"),
        (axes[1], PATCH, "damage, patch (h = 1/3 um)"),
        (axes[2], REFERENCE, "damage, whole plate at h = 1/3 um"),
    ):
        xy, d = data[case]["xy"], data[case]["d"]
        nx = np.unique(np.rint(xy[:, 0] * 3.0)).size
        extent = (xy[:, 0].min(), xy[:, 0].max(), xy[:, 1].min(), xy[:, 1].max())
        image = ax.imshow(
            d.reshape(-1, nx),
            origin="lower",
            extent=extent,
            cmap="magma",
            vmin=0,
            vmax=top,
        )
        ax.set_xlim(X0, X1)
        ax.set_ylim(Y0, Y1)
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("x (um)")
        fig.colorbar(image, ax=ax, fraction=0.046)
    axes[0].set_ylabel("y (um), c axis and load")
    # damage along the normal of the twin plane through the plate center
    for case, color, style, label in (
        (REFERENCE, "black", "-", "whole plate, h = 1/3 um"),
        (PATCH, "tab:red", "--", "patch"),
        (GLOBAL, "gray", ":", "global run, h = 1 um"),
    ):
        xy = data[case]["xy"]
        along = (xy - CENTER) @ np.array([NORMAL[1], -NORMAL[0]])
        distance = (xy - CENTER) @ NORMAL
        near = (np.abs(along) < 0.75) & (np.abs(distance) < 11.0)
        order = np.argsort(distance[near])
        axes[3].plot(
            distance[near][order],
            data[case]["d"][near][order],
            style,
            color=color,
            label=label,
        )
    axes[3].set_xlabel("distance from the twin mid-plane (um)")
    axes[3].set_ylabel("damage")
    axes[3].legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(figures / f"{PATCH}.png", dpi=200)
    plt.close(fig)

    out = ROOT / "results" / "twin" / "C1a_summary.csv"
    with out.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", "quantity", "value"])
        writer.writerows(rows)
    for case, name, value in rows:
        print(f"{case:28s} {name:62s} {value:14.6g}")


if __name__ == "__main__":
    main()
