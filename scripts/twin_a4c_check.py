#!/usr/bin/env python3
"""Case A4c: one seeded twin in a compressed Mg crystal, against (liu 2018 integrated).

Evaluates finished runs of decks/twin/A4c_mg_seeded_twin_compression.i (and of its
variant with twice the mobility): applied stress against strain, twin area fraction
against strain, the stress while the twin thickens against the closed form of two
flat boundaries, and images of the twin at four strains with an animation. Accuracy
tier 3 for the comparison with the simulation of the source (digitized or read from
its text, data/extracted/mg_twin_liu2018_tables.csv); tier 2 for the closed form.

    python3 scripts/twin_a4c_check.py                      # both runs on disk
    python3 scripts/twin_a4c_check.py --names A4c_first_square_plate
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
OUT = ROOT / "results" / "twin"
FIGURES = ROOT / "figures" / "twin"

RATE = 1.0e-3  # 1/s
GAMMA = 0.129  # twin shear [reported_table]
SCHMID = 0.499  # of the variant under compression along x, c along y
STRAIN_OF_TWIN = GAMMA * SCHMID  # 0.0644: strain along x of a fully twinned crystal
SPEED_PER_FORCE = (
    0.718  # um/(s MPa): 2 kappa M / boundary energy of the source [derived]
)
BAND_ANGLE = np.radians(46.85)  # of the twin plane to the x axis

# the source, single-crystal example (reported_text unless noted)
SOURCE = {
    "applied stress when the nucleus is set, MPa": 34.0,
    "peak of the applied stress, MPa": 46.0,
    "strain at the stress drop, %": 0.10,
    "stress while the twin thickens, MPa (digitized: 1.8 to 4.2)": 3.0,
}
RUNS = {
    "A4c_mg_seeded_twin_compression": (
        "mobility as read from Eq. (10)",
        1.0,
        "tab:blue",
    ),
    "A4c_mobility_2": ("twice that mobility (other reading)", 2.0, "tab:orange"),
    "A4c_first_square_plate": (
        "first run, square plate, nucleus from the start",
        1.0,
        "0.5",
    ),
}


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
    at = next(
        i for i, line in enumerate(lines) if line.startswith("SCALARS field_eta ")
    )
    eta = np.array(lines[at + 2 : at + 2 + n], float)
    return {"xy": nodes[:, :2], "cells": cells, "eta": eta}


def frames(folder: Path) -> list[tuple[float, Path]]:
    found = re.findall(
        r'timestep="([^"]+)".*?file="([^"]+)"', (folder / "fields.pvd").read_text()
    )
    return [(float(t), folder / f) for t, f in found]


def areas(xy: np.ndarray, cells: np.ndarray) -> np.ndarray:
    p = xy[cells]
    x, y = p[:, :, 0], p[:, :, 1]
    return 0.5 * np.abs(
        np.sum(x * np.roll(y, -1, axis=1) - y * np.roll(x, -1, axis=1), axis=1)
    )


def twin_fraction(frame: dict[str, np.ndarray]) -> float:
    area = areas(frame["xy"], frame["cells"])
    return float(
        np.sum(frame["eta"][frame["cells"]].mean(axis=1) * area) / np.sum(area)
    )


def history(folder: Path) -> tuple[np.ndarray, np.ndarray]:
    with (folder / "solver_history.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    t = np.array([float(r["t"]) for r in rows])
    stress = np.array([float(r["mean_stress_00"]) for r in rows])
    return 100.0 * RATE * t, -stress  # compression positive


def plateau_closed_form(folder: Path, factor: float) -> float:
    """Applied stress at which two flat boundaries across the plate take up the strain rate."""
    xy = read_frame(frames(folder)[0][1])["xy"]
    width, height = np.ptp(xy[:, 0]), np.ptp(xy[:, 1])
    length = height / np.sin(BAND_ANGLE)
    speed = RATE / STRAIN_OF_TWIN * width * height / (2.0 * length)
    return speed / (SPEED_PER_FORCE * factor) / GAMMA / SCHMID


def summary(name: str) -> dict[str, float]:
    folder = OUT / name
    strain, stress = history(folder)
    factor = RUNS[name][1]
    series = np.array(
        [[100.0 * RATE * t, twin_fraction(read_frame(p))] for t, p in frames(folder)]
    )
    peak = int(np.argmax(stress))
    after = strain > strain[peak]
    low = int(np.argmin(np.where(after, stress, np.inf)))
    late = strain >= strain[-1] - 0.3
    slope = np.polyfit(
        series[series[:, 0] >= strain[low], 0],
        series[series[:, 0] >= strain[low], 1],
        1,
    )[0]
    out = {
        "peak of the applied stress, MPa": float(stress[peak]),
        "strain at the peak, %": float(strain[peak]),
        "lowest stress after the peak, MPa": float(stress[low]),
        "strain there, %": float(strain[low]),
        "mean stress over the last 0.3 % of strain, MPa": float(stress[late].mean()),
        "closed form of two flat boundaries, MPa": plateau_closed_form(folder, factor),
        "twin fraction at the end": float(series[-1, 1]),
        "strain at the end over the strain of a twinned crystal": float(
            strain[-1] / 100.0 / STRAIN_OF_TWIN
        ),
        "rate of the twin fraction after the drop, per unit strain": float(
            100.0 * slope
        ),
        "its kinematic value 1/0.0644": float(1.0 / STRAIN_OF_TWIN),
        "end of the run, %": float(strain[-1]),
    }
    with (OUT / f"{name}_summary.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["quantity", "value"])
        writer.writerows(out.items())
    np.savetxt(
        OUT / f"{name}_series.csv",
        series,
        delimiter=",",
        header="strain_percent,twin_area_fraction",
        comments="",
    )
    return out


def draw(ax, frame: dict[str, np.ndarray]):
    collection = PolyCollection(
        frame["xy"][frame["cells"]],
        array=frame["eta"][frame["cells"]].mean(axis=1),
        cmap="viridis",
        edgecolors="face",
        linewidths=0.3,
        antialiaseds=False,
        rasterized=True,
    )
    collection.set_clim(0.0, 1.0)
    ax.add_collection(collection)
    ax.set_xlim(frame["xy"][:, 0].min(), frame["xy"][:, 0].max())
    ax.set_ylim(frame["xy"][:, 1].min(), frame["xy"][:, 1].max())
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    return collection


def figure(names: list[str]) -> None:
    main = names[0]
    fig = plt.figure(figsize=(12.0, 7.4))
    grid = fig.add_gridspec(2, 4, height_ratios=[1.2, 1.0], wspace=0.32)
    ax_stress = fig.add_subplot(grid[0, 0:2])
    ax_twin = fig.add_subplot(grid[0, 2:4])
    for name in names:
        label, factor, color = RUNS[name]
        strain, stress = history(OUT / name)
        series = np.loadtxt(OUT / f"{name}_series.csv", delimiter=",", skiprows=1)
        ax_stress.plot(strain, stress, "-", color=color, lw=1.5, label=label)
        ax_stress.axhline(
            plateau_closed_form(OUT / name, factor), color=color, lw=0.7, ls=":"
        )
        ax_twin.plot(series[:, 0], series[:, 1], "-", color=color, lw=1.5, label=label)
    ax_stress.axhspan(
        1.8,
        4.2,
        color="k",
        alpha=0.12,
        label="source while the twin thickens (digitized)",
    )
    ax_stress.plot(
        [0.10], [46.0], "s", color="k", ms=5, label="source: peak (reported)"
    )
    ax_stress.plot(
        [0.0721], [34.0], "^", color="k", ms=5, label="source: nucleus set (reported)"
    )
    ax_stress.set_xlabel("compressive strain (%)")
    ax_stress.set_ylabel("applied compressive stress (MPa)")
    ax_stress.legend(frameon=False, fontsize=7.5)
    x = np.linspace(0.0, ax_twin.get_xlim()[1], 2)
    ax_twin.plot(
        x, x / 100.0 / STRAIN_OF_TWIN, "--", color="k", lw=0.9, label="strain / 0.0644"
    )
    ax_twin.set_xlabel("compressive strain (%)")
    ax_twin.set_ylabel("twin area fraction")
    ax_twin.legend(frameon=False, fontsize=7.5)
    all_frames = frames(OUT / main)
    times = np.array([100.0 * RATE * t for t, _ in all_frames])
    strain, stress = history(OUT / main)
    peak = strain[int(np.argmax(stress))]
    for column, stop in enumerate(
        [peak, peak + 0.08, 0.5 * (peak + times[-1]), times[-1]]
    ):
        index = int(np.argmin(np.abs(times - stop)))
        ax = fig.add_subplot(grid[1, column])
        image = draw(ax, read_frame(all_frames[index][1]))
        ax.set_title(f"{times[index]:.2f} %", fontsize=9)
    fig.colorbar(
        image, ax=fig.axes[2:], shrink=0.8, pad=0.01, label="twin order parameter"
    )
    fig.savefig(
        FIGURES / "A4c_mg_seeded_twin_compression.png", dpi=170, bbox_inches="tight"
    )
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.8))
    axes[0].set_xlim(0.0, strain[-1])
    axes[0].set_ylim(min(0.0, stress.min()), 1.1 * stress.max())
    axes[0].set_xlabel("compressive strain (%)")
    axes[0].set_ylabel("applied compressive stress (MPa)")
    (line,) = axes[0].plot([], [], "-", color="tab:blue", lw=1.5)
    chosen = list(range(0, len(all_frames), max(1, len(all_frames) // 50)))

    def step(k: int):
        index = chosen[k]
        axes[1].clear()
        draw(axes[1], read_frame(all_frames[index][1]))
        axes[1].set_title(f"twin order parameter, {times[index]:.2f} %", fontsize=9)
        keep = strain <= times[index] + 1e-9
        line.set_data(strain[keep], stress[keep])
        return (line,)

    movie = animation.FuncAnimation(fig, step, frames=len(chosen), interval=200)
    movie.save(
        FIGURES / "A4c_mg_seeded_twin_compression.gif",
        writer=animation.PillowWriter(fps=5),
        dpi=80,
    )
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--names", nargs="*", default=None)
    args = parser.parse_args()
    names = args.names or [n for n in RUNS if (OUT / n / "solver_history.csv").exists()]
    for name in names:
        for key, value in summary(name).items():
            print(f"{name}: {key}: {value:.3f}")
    for key, value in SOURCE.items():
        print(f"source: {key}: {value}")
    figure(names)


if __name__ == "__main__":
    main()
