#!/usr/bin/env python3
"""Case B7d: a notched Mg crystal with two twin variants, slip and a crack.

Comparison with the simulations of (hu 2026 microcrack), Example 1, Case 1 (c axis
along the notch: slip and a crack, no twin) and Case 5 (c axis along the load: a pair
of twins from the notch tip, then a crack between them). Accuracy tier 3; the two
start amplitudes (of the twin order parameter and of the damage) are not given by the
source and are calibrated here (docs/38).

Stages:
  deck      write a variant of decks/twin/B7d_mg_notched_crystal_twin_pair_crack.i to
            results/twin/B7/ (case, element size, the two start amplitudes)
  evaluate  stress-strain curve, twin fraction, crack length, images at four strains
            and an animation of one finished run, beside the digitized targets
  compare   one table of the finished runs named with --names

A run is started with `pinnacle run` from results/twin/B7 (docs/reproduce_twin.md).
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import animation
from matplotlib.collections import PolyCollection

ROOT = Path(__file__).resolve().parents[1]
DECK = ROOT / "decks" / "twin" / "B7d_mg_notched_crystal_twin_pair_crack.i"
OUT = ROOT / "results" / "twin"
TARGETS = ROOT / "data" / "extracted" / "mg_twin_fracture_hu2026_tables.csv"
FIGURES = ROOT / "figures" / "twin"

EULER = {
    1: "180 90 90",
    5: "90 90 90",
}  # Bunge angles: c along the notch (y) / the load (x)
SOURCE_NAME = {1: "sx_case1_theta0", 5: "sx_case5_theta90"}
LENGTH = 200.0  # um, edge of the crystal
L_C = 5.0  # um, the damage length of the source
RATE = 1.0e-3  # 1/s: 0.2 um/s on 200 um


def name_of(case: int, h: float, s: float, e: float, history: bool = False) -> str:
    """Name of a run: case, element size, the two seeds; ``_nh`` = no history field."""
    name = f"c{case}_h{h:g}_s{-np.log10(s):.0f}_e{-np.log10(e):.0f}".replace(".", "p")
    return name if history else name + "_nh"


def write_deck(case: int, h: float, s: float, e: float, history: bool = False) -> Path:
    text = DECK.read_text()
    name = name_of(case, h, s, e, history)
    n = round(LENGTH / h)
    for old, new in (
        ("../../results/twin/B7d_mg_notched_crystal_twin_pair_crack", f"../B7d_{name}"),
        ("divisions      = '100 100'", f"divisions      = '{n} {n}'"),
        ("euler_angles   = '90 90 90'", f"euler_angles   = '{EULER[case]}'"),
        ("s    = 1.0e-4 ", f"s    = {s:.1e} "),
        ("value    = 1.0e-16 ", f"value    = {e:.1e} "),
        (
            "    irreversible = false   ",
            "    irreversible = true    " if history else "    irreversible = false   ",
        ),
    ):
        if text.count(old) != 1:
            raise SystemExit(f"deck line not found once: {old}")
        text = text.replace(old, new)
    path = OUT / "B7" / f"B7d_{name}.i"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def targets(case: int) -> dict[str, list[tuple[float, float]]]:
    """Digitized curves of the source: stress, twin fraction, crack length against strain."""
    key = SOURCE_NAME[case]
    found: dict[str, list[tuple[float, float]]] = {
        "stress": [],
        "twin": [],
        "crack": [],
    }
    pattern = re.compile(
        rf"^{key}_(stress|twin_fraction|crack_length)_at_strain_([0-9.]+),([^,]+),"
    )
    for line in TARGETS.read_text().splitlines():
        m = pattern.match(line)
        if m:
            kind = {
                "stress": "stress",
                "twin_fraction": "twin",
                "crack_length": "crack",
            }[m.group(1)]
            found[kind].append((float(m.group(2)), float(m.group(3))))
    if case == 1:
        found["twin"] = [(0.0, 0.0), (0.85, 0.0)]
    return {k: sorted(v) for k, v in found.items()}


def read_frame(path: Path) -> dict[str, np.ndarray]:
    lines = path.read_text().split("\n")
    at = next(i for i, line in enumerate(lines) if line.startswith("POINTS"))
    n = int(lines[at].split()[1])
    nodes = np.array(" ".join(lines[at + 1 : at + 1 + n]).split(), float).reshape(n, 3)
    at = next(i for i, line in enumerate(lines) if line.startswith("CELLS"))
    count = int(lines[at].split()[1])
    cells = np.array(
        [line.split()[1:5] for line in lines[at + 1 : at + 1 + count]], int
    )
    out: dict[str, np.ndarray] = {"xy": nodes[:, :2], "cells": cells}
    for i, line in enumerate(lines):
        if line.startswith("SCALARS field_d "):
            out["d"] = np.array(lines[i + 2 : i + 2 + n], float)
        elif line.startswith("VECTORS field_eta "):
            out["eta"] = np.array(
                " ".join(lines[i + 1 : i + 1 + n]).split(), float
            ).reshape(n, 3)[:, :2]
        elif line.startswith("VECTORS field_u "):
            out["u"] = np.array(
                " ".join(lines[i + 1 : i + 1 + n]).split(), float
            ).reshape(n, 3)[:, :2]
    return out


def frames(folder: Path) -> list[tuple[float, Path]]:
    found = re.findall(
        r'timestep="([^"]+)".*?file="([^"]+)"', (folder / "fields.pvd").read_text()
    )
    return [(float(t), folder / f) for t, f in found]


def cell_geometry(xy: np.ndarray, cells: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Area of every four-node cell and the gradient operator at its center."""
    p = xy[cells]  # (cells, 4, 2)
    dn = 0.25 * np.array(
        [[-1.0, -1.0], [1.0, -1.0], [1.0, 1.0], [-1.0, 1.0]]
    )  # dN/dxi at 0
    jac = np.einsum("ai,caj->cij", dn, p)  # d x_j / d xi_i
    det = jac[:, 0, 0] * jac[:, 1, 1] - jac[:, 0, 1] * jac[:, 1, 0]
    inv = np.linalg.inv(jac)
    grad = np.einsum("cij,aj->cai", inv, dn)  # dN_a/dx_i
    return 4.0 * det, grad


def measures(frame: dict[str, np.ndarray]) -> dict[str, float]:
    area, grad = cell_geometry(frame["xy"], frame["cells"])
    eta = frame["eta"][frame["cells"]]  # (cells, 4, 2)
    f = (3.0 * eta**2 - 2.0 * eta**3).mean(axis=1)  # the twin fraction of the source
    d_nodes = frame["d"][frame["cells"]]
    d = d_nodes.mean(axis=1)
    grad_d = np.einsum("cai,ca->ci", grad, d_nodes)
    density = d**2 / (2.0 * L_C) + 0.5 * L_C * np.sum(grad_d**2, axis=1)
    broken = d > 0.9
    return {
        "twin_1": float(np.sum(f[:, 0] * area) / np.sum(area)),
        "twin_2": float(np.sum(f[:, 1] * area) / np.sum(area)),
        "crack_length": float(np.sum(density[broken] * area[broken])),
        "crack_length_all": float(np.sum(density * area)),
        "d_max": float(frame["d"].max()),
        "eta_max": float(frame["eta"].max()),
    }


def band(frame: dict[str, np.ndarray]) -> tuple[float, float, float]:
    """One arm of the twin pair: angle to the notch line (degrees), width (um), fraction.

    The arm on the left of the notch line, both variants together (an arm may change
    its variant along its length). The axis is the principal axis of the twin fraction
    f = h(eta_1) + h(eta_2) of the cells with f > 0.25; the width is the twinned area
    of the arm, the integral of f, over its length along that axis, the width of a
    band that is twinned completely; the third value is the mean of f in those cells.
    """
    area, _ = cell_geometry(frame["xy"], frame["cells"])
    eta = frame["eta"][frame["cells"]]
    f = (3.0 * eta**2 - 2.0 * eta**3).mean(axis=1).sum(axis=1)
    centers = frame["xy"][frame["cells"]].mean(axis=1)
    left = centers[:, 0] < 0.5 * LENGTH - 2.0
    inside = left & (f > 0.25)
    if inside.sum() < 5:
        return float("nan"), float("nan"), float("nan")
    center = centers[inside]
    weights = area[inside] * f[inside]
    mean = np.average(center, axis=0, weights=weights)
    cov = np.cov((center - mean).T, aweights=weights)
    _values, vectors = np.linalg.eigh(cov)
    axis = vectors[:, -1]
    angle = np.degrees(np.arctan2(abs(axis[0]), abs(axis[1])))  # the notch runs along y
    along = (center - mean) @ axis
    length = along.max() - along.min()
    twinned = float(np.sum(area[left] * f[left]))
    return (
        float(angle),
        twinned / float(length),
        float(np.average(f[inside], weights=area[inside])),
    )


def history(folder: Path) -> dict[str, np.ndarray]:
    with (folder / "solver_history.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    return {
        k: np.array([float(r[k]) for r in rows])
        for k in ("t", "mean_stress_00", "d_max")
    }


def series(folder: Path) -> dict[str, np.ndarray]:
    rows = []
    for t, path in frames(folder):
        m = measures(read_frame(path))
        rows.append(
            [100.0 * RATE * t, m["twin_1"], m["twin_2"], m["crack_length"], m["d_max"]]
        )
    data = np.array(rows)
    return {
        "strain": data[:, 0],
        "twin_1": data[:, 1],
        "twin_2": data[:, 2],
        "crack": data[:, 3],
        "d_max": data[:, 4],
    }


def onset(strain: np.ndarray, values: np.ndarray, level: float) -> float:
    over = np.nonzero(values > level)[0]
    return float(strain[over[0]]) if len(over) else float("nan")


def summary(name: str, case: int) -> dict[str, float]:
    folder = OUT / f"B7d_{name}"
    h = history(folder)
    strain = 100.0 * RATE * h["t"]
    stress = h["mean_stress_00"]
    s = series(folder)
    twin = 100.0 * (s["twin_1"] + s["twin_2"])
    peak = int(np.argmax(stress))
    last = read_frame(frames(folder)[-1][1])
    angle, width, filling = band(last)
    out = {
        "peak stress, MPa": float(stress[peak]),
        "strain at the peak, %": float(strain[peak]),
        "stress at 0.10 %, MPa": float(np.interp(0.10, strain, stress)),
        "stress at 0.20 %, MPa": float(np.interp(0.20, strain, stress)),
        "stress at 0.50 %, MPa": float(np.interp(0.50, strain, stress)),
        "strain of the first twin (fraction 0.03 %), %": onset(s["strain"], twin, 0.03),
        "twin fraction at 0.50 %, %": float(np.interp(0.50, s["strain"], twin)),
        "twin fraction at the end, %": float(twin[-1]),
        "strain of the first crack (d > 0.9), %": onset(s["strain"], s["crack"], 0.0),
        "crack length at the end, um": float(s["crack"][-1]),
        "end of the run, %": float(strain[-1]),
        "band angle to the notch line, degrees": angle,
        "band width (twinned area over length), um": width,
        "mean twin fraction in the band": filling,
        "largest twin order parameter": float(last["eta"].max()),
    }
    with (OUT / f"B7d_{name}_summary.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["quantity", "value"])
        writer.writerows(out.items())
    np.savetxt(
        OUT / f"B7d_{name}_series.csv",
        np.column_stack([s["strain"], twin, s["crack"], s["d_max"]]),
        delimiter=",",
        header="strain_percent,twin_fraction_percent,crack_length_um,d_max",
        comments="",
    )
    return out


def draw_field(ax, frame: dict[str, np.ndarray], what: str):
    xy = frame["xy"] + frame.get("u", 0.0) * 0.0
    polygons = xy[frame["cells"]]
    if what == "twin":
        values = (frame["eta"][:, 0] - frame["eta"][:, 1])[frame["cells"]].mean(axis=1)
        collection = PolyCollection(
            polygons, array=values, cmap="RdBu_r", edgecolors="none"
        )
        collection.set_clim(-1.0, 1.0)
    else:
        values = frame["d"][frame["cells"]].mean(axis=1)
        collection = PolyCollection(
            polygons, array=values, cmap="magma_r", edgecolors="none"
        )
        collection.set_clim(0.0, 1.0)
    ax.add_collection(collection)
    ax.set_xlim(0.0, LENGTH)
    ax.set_ylim(0.0, LENGTH)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    return collection


def figure(name: str, case: int, stops: list[float]) -> None:
    folder = OUT / f"B7d_{name}"
    h = history(folder)
    strain = 100.0 * RATE * h["t"]
    s = series(folder)
    target = targets(case)
    all_frames = frames(folder)
    times = np.array([100.0 * RATE * t for t, _ in all_frames])
    fig = plt.figure(figsize=(12.5, 8.2))
    grid = fig.add_gridspec(3, 4, height_ratios=[1.15, 1.0, 1.0], hspace=0.38)
    top = grid[0, :].subgridspec(1, 3, width_ratios=[2.0, 1.0, 1.0], wspace=0.3)
    ax = fig.add_subplot(top[0])
    ax.plot(
        strain, h["mean_stress_00"], "-", color="tab:blue", lw=1.6, label="PINNACLE"
    )
    if target["stress"]:
        ax.plot(
            *zip(*target["stress"]), "s", color="k", ms=4, label="source (digitized)"
        )
    for stop in stops:
        ax.axvline(stop, color="0.8", lw=0.6)
    ax.set_xlabel("strain (%)")
    ax.set_ylabel("mean stress along the load (MPa)")
    ax.legend(frameon=False, fontsize=8)
    ax = fig.add_subplot(top[1])
    twin_percent = 100.0 * (s["twin_1"] + s["twin_2"])
    ax.plot(s["strain"], twin_percent, "-", color="tab:blue", lw=1.6)
    if target["twin"]:
        ax.plot(*zip(*target["twin"]), "s", color="k", ms=4)
    if twin_percent.max() < 1.0e-3:  # no twin: do not show rounding noise
        ax.set_ylim(-0.05, 1.0)
    ax.set_xlabel("strain (%)")
    ax.set_ylabel("twin fraction (%)")
    ax = fig.add_subplot(top[2])
    ax.plot(s["strain"], s["crack"], "-", color="tab:blue", lw=1.6)
    if target["crack"]:
        ax.plot(*zip(*target["crack"]), "s", color="k", ms=4)
    ax.set_xlabel("strain (%)")
    ax.set_ylabel("crack length (um)")
    for column, stop in enumerate(stops):
        index = int(np.argmin(np.abs(times - stop)))
        frame = read_frame(all_frames[index][1])
        ax = fig.add_subplot(grid[1, column])
        twin_image = draw_field(ax, frame, "twin")
        ax.set_title(f"{times[index]:.2f} %", fontsize=9)
        if column == 0:
            ax.set_ylabel("twin variants, eta1 - eta2")
        ax = fig.add_subplot(grid[2, column])
        damage_image = draw_field(ax, frame, "damage")
        if column == 0:
            ax.set_ylabel("damage d")
    fig.colorbar(
        twin_image, ax=fig.axes[3 : 3 + 2 * len(stops) : 2], shrink=0.8, pad=0.01
    )
    fig.colorbar(
        damage_image, ax=fig.axes[4 : 4 + 2 * len(stops) : 2], shrink=0.8, pad=0.01
    )
    fig.savefig(FIGURES / f"B7d_{name}.png", dpi=170, bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.9))
    (line,) = axes[0].plot([], [], "-", color="tab:blue", lw=1.6)
    if target["stress"]:
        axes[0].plot(*zip(*target["stress"]), "s", color="k", ms=3)
    axes[0].set_xlim(0.0, max(1.0, strain[-1]))
    axes[0].set_ylim(0.0, 1.1 * max(h["mean_stress_00"].max(), 72.0))
    axes[0].set_xlabel("strain (%)")
    axes[0].set_ylabel("stress (MPa)")
    step = max(1, len(all_frames) // 50)
    chosen = list(range(0, len(all_frames), step))

    def draw(k: int):
        index = chosen[k]
        frame = read_frame(all_frames[index][1])
        for ax in axes[1:]:
            ax.clear()
        draw_field(axes[1], frame, "twin")
        draw_field(axes[2], frame, "damage")
        axes[1].set_title(f"twin variants, {times[index]:.2f} %", fontsize=9)
        axes[2].set_title("damage", fontsize=9)
        keep = strain <= times[index] + 1e-9
        line.set_data(strain[keep], h["mean_stress_00"][keep])
        return (line,)

    movie = animation.FuncAnimation(fig, draw, frames=len(chosen), interval=200)
    movie.save(
        FIGURES / f"B7d_{name}.gif", writer=animation.PillowWriter(fps=5), dpi=80
    )
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--stages",
        nargs="+",
        default=["evaluate"],
        choices=["deck", "evaluate", "compare"],
    )
    parser.add_argument("--case", type=int, default=5, choices=[1, 5])
    parser.add_argument("--h", type=float, default=2.0, help="element size, um")
    parser.add_argument(
        "--damage-seed", type=float, default=1.0e-4, help="s of the cubic degradation"
    )
    parser.add_argument(
        "--twin-seed", type=float, default=1.0e-16, help="source of eta, 1/s"
    )
    parser.add_argument(
        "--history",
        action="store_true",
        help="deck with the history field of the damage (the deck itself has none)",
    )
    parser.add_argument(
        "--names", nargs="*", default=None, help="result names (after B7d_)"
    )
    parser.add_argument(
        "--stops", nargs="*", type=float, default=None, help="strains of the images, %%"
    )
    args = parser.parse_args()
    name = name_of(args.case, args.h, args.damage_seed, args.twin_seed, args.history)
    if "deck" in args.stages:
        print(
            write_deck(
                args.case, args.h, args.damage_seed, args.twin_seed, args.history
            )
        )
    if "evaluate" in args.stages:
        for item in args.names or [name]:
            case = int(item[1])
            result = summary(item, case)
            for key, value in result.items():
                print(f"{item}: {key}: {value:.3f}")
            stops = args.stops or (
                [0.20, 0.33, 0.50, 0.85] if case == 1 else [0.27, 0.59, 0.80, 1.00]
            )
            figure(item, case, stops)
    if "compare" in args.stages:
        rows = {}
        for item in args.names or []:
            with (OUT / f"B7d_{item}_summary.csv").open() as handle:
                rows[item] = {
                    r["quantity"]: float(r["value"]) for r in csv.DictReader(handle)
                }
        keys = list(next(iter(rows.values())))
        print("quantity | " + " | ".join(rows))
        for key in keys:
            print(key + " | " + " | ".join(f"{rows[item][key]:.2f}" for item in rows))


if __name__ == "__main__":
    main()
