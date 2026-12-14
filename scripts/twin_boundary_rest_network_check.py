"""Case A1 on the network routes: a planar twin boundary at rest, against the closed form.

``decks/twin/A1_twin_boundary_at_rest_pinn.i`` (a network trained on the stationary
residual) and ``decks/twin/A1_twin_boundary_at_rest_pinn_fem.i`` (the network as the
starting state of a Newton solve of the FE equations), each for three seeds of the
network. Seed 0 is the deck itself; the other seeds run copies written to
``results/twin/A1_network/``. Reported per run, as for the FE run of case A1
(``scripts/twin_boundary_rest_check.py``):

* the profile against ``1/2 [1 - tanh((x - x0) / (2 delta))]``, with ``x0`` where the
  profile passes 0.5,
* the width between eta = 0.9 and eta = 0.1 against ``2 delta ln 9``,
* the energy of the boundary (postprocessor of the deck) against ``sqrt(2 kappa W) / 6``,
* the position of the boundary against the seeded one.

Usage: python scripts/twin_boundary_rest_network_check.py [--no-run]
Writes results/twin/A1_network_summary.csv and
figures/twin/A1_twin_boundary_at_rest_network.png.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from twin_boundary_rest_check import crossing
from twin_phase_field_check import read_vtk_scalar

ROOT = Path(__file__).resolve().parents[1]
ROUTES = {
    "PINN": "A1_twin_boundary_at_rest_pinn",
    "PINN+FEM": "A1_twin_boundary_at_rest_pinn_fem",
}
SEEDS = (0, 1, 2)
# as in the decks (dimensionless)
WELL, KAPPA, START = 1.0, 8.0e-4, 0.3
DELTA = np.sqrt(KAPPA / (2.0 * WELL))


def folder(case: str, seed: int) -> Path:
    if seed == 0:
        return ROOT / "results" / "twin" / case
    return ROOT / "results" / "twin" / "A1_network" / f"{case}_seed{seed}"


def run(case: str, seed: int) -> float:
    """Run the deck (seed 0) or a copy of it with another seed; wall time in s."""
    source = ROOT / "decks" / "twin" / f"{case}.i"
    if seed == 0:
        deck, cwd = source.name, source.parent
    else:
        out = folder(case, seed)
        out.mkdir(parents=True, exist_ok=True)
        text = source.read_text()
        text, n_seed = re.subn(r"(?m)^(\s*seed\s*=\s*)0\b", rf"\g<1>{seed}", text)
        text, n_out = re.subn(r"(?m)^(\s*output_dir\s*=\s*).*$", r"\g<1>.", text)
        if (n_seed, n_out) != (1, 1):
            raise RuntimeError(f"{source}: seed or output_dir not found once")
        (out / "deck.i").write_text(text)
        deck, cwd = "deck.i", out
    start = time.time()
    subprocess.run(["pinnacle", "run", deck], check=True, cwd=cwd)
    return time.time() - start


def evaluate(case: str, seed: int) -> dict[str, float]:
    out = folder(case, seed)
    nodes, eta = read_vtk_scalar(out / "fields.vtk", "field_eta")
    order = np.argsort(nodes[:, 0])
    x, profile = nodes[order, 0], eta[order]
    position = crossing(x, profile, 0.5)
    closed = 0.5 * (1.0 - np.tanh((x - position) / (2.0 * DELTA)))
    summary = json.loads((out / "summary.json").read_text())
    return {
        "x": x,
        "profile": profile,
        "closed": closed,
        "difference": float(np.abs(profile - closed).max()),
        "width": crossing(x, profile, 0.1) - crossing(x, profile, 0.9),
        "energy": float(summary["postprocessors"]["boundary_energy"]),
        "position": position,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--no-run", action="store_true", help="only evaluate existing results"
    )
    args = parser.parse_args()
    wall_file = ROOT / "results" / "twin" / "A1_network_wall.json"
    wall = json.loads(wall_file.read_text()) if wall_file.exists() else {}
    if not args.no_run:
        for case in ROUTES.values():
            for seed in SEEDS:
                wall[f"{case}_seed{seed}"] = run(case, seed)
        wall_file.write_text(json.dumps(wall, indent=1))

    closed_width = 2.0 * DELTA * np.log(9.0)
    closed_energy = np.sqrt(2.0 * KAPPA * WELL) / 6.0
    rows = []
    results = {}
    for route, case in ROUTES.items():
        for seed in SEEDS:
            r = results[route, seed] = evaluate(case, seed)
            name = f"{case}, seed {seed}"
            rows += [
                (
                    name,
                    "largest difference of the profile from the closed form",
                    r["difference"],
                    0.0,
                ),
                (
                    name,
                    "width between eta = 0.9 and eta = 0.1",
                    r["width"],
                    closed_width,
                ),
                (
                    name,
                    "energy per unit area of the boundary",
                    r["energy"],
                    closed_energy,
                ),
                (
                    name,
                    "position of the boundary (reference: the seeded one)",
                    r["position"],
                    START,
                ),
                (
                    name,
                    "wall time, s",
                    wall.get(f"{case}_seed{seed}", float("nan")),
                    float("nan"),
                ),
            ]

    figures = ROOT / "figures" / "twin"
    figures.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(13.0, 3.6))
    colors = {"PINN": "tab:red", "PINN+FEM": "tab:blue"}
    first = results["PINN", 0]
    x = first["x"]
    near = np.abs(x - first["position"]) < 10.0 * DELTA
    seeded = 0.5 * (1.0 - np.tanh((x - START) / (4.0 * DELTA)))
    axes[0].plot(
        x[near], seeded[near], color="gray", ls=":", label="seeded (twice the width)"
    )
    axes[0].plot(x[near], first["closed"][near], "k-", lw=1.2, label="closed form")
    for route in ROUTES:
        r = results[route, 0]
        axes[0].plot(
            r["x"][near][:: 2 if route == "PINN" else 3],
            r["profile"][near][:: 2 if route == "PINN" else 3],
            "o" if route == "PINN" else "s",
            ms=3,
            color=colors[route],
            mfc="none",
            label=f"{route}, seed 0",
        )
    axes[0].set_xlabel("x")
    axes[0].set_ylabel("eta")
    axes[0].legend(frameon=False, fontsize=8)
    for route in ROUTES:
        for seed in SEEDS:
            r = results[route, seed]
            s = r["x"] - r["position"]
            keep = np.abs(s) < 10.0 * DELTA
            axes[1].plot(
                s[keep] / DELTA,
                (r["profile"] - r["closed"])[keep],
                color=colors[route],
                lw=1.0,
                alpha=0.4 + 0.3 * (2 - seed),
                label=route if seed == 0 else None,
            )
    axes[1].axhline(0.0, color="k", lw=0.6)
    axes[1].set_xlabel("(x - x0) / delta")
    axes[1].set_ylabel("eta, PINNACLE - closed form")
    axes[1].legend(frameon=False, fontsize=8)
    offset = {"PINN": -0.12, "PINN+FEM": 0.12}
    for route in ROUTES:
        for k, (key, ref) in enumerate(
            (("width", closed_width), ("energy", closed_energy))
        ):
            values = [100.0 * (results[route, seed][key] / ref - 1.0) for seed in SEEDS]
            axes[2].plot(
                [k + offset[route]] * len(SEEDS),
                values,
                "o" if route == "PINN" else "s",
                color=colors[route],
                mfc="none",
                label=route if k == 0 else None,
            )
    axes[2].axhline(0.0, color="k", lw=0.6)
    axes[2].set_xticks([0, 1])
    axes[2].set_xticklabels(["10-90 width", "energy"])
    axes[2].set_xlim(-0.6, 1.6)
    axes[2].set_ylabel("difference from the closed form, %")
    axes[2].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(figures / "A1_twin_boundary_at_rest_network.png", dpi=200)
    plt.close(fig)

    out = ROOT / "results" / "twin" / "A1_network_summary.csv"
    with out.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", "quantity", "pinnacle", "closed_form"])
        writer.writerows(rows)
    for name, quantity, value, reference in rows:
        print(f"{name:46s} {quantity:56s} {value:14.6g} {reference:14.6g}")


if __name__ == "__main__":
    main()
