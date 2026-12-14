#!/usr/bin/env python3
"""Case B2, second part (docs/17 section 8): a crack that runs along a weak band.

``docs/26`` gives the apparent fracture energy of a weak band for a crack at rest, in one
dimension. Here the crack runs: a strip with a pre-crack on its middle line is pulled
until the crack grows along the line, once with the band of the plates B1 and B7 on the
line and once without it, on four element sizes at the crack. Copies of
``decks/twin/B2_weak_band_crack_propagation.i`` are run with ``pinnacle run``.

For every run the script reads, at every step,

* the place of the crack tip (the last point of the middle line with d >= 0.95);
* the stress far ahead of the tip (column x = 300 um) and with it the energy release
  rate of the strip, G = sigma_far * Delta (Delta: elongation of the half strip);
* the surface energy of the damage profile across the middle line,
  2 * integral Gc s(y) [d^2 / (2 l0) + (l0 / 2) |grad d|^2] dy, behind the tip and far
  ahead of it.

It reports G at the onset (tip 2 um past the pre-crack), G extrapolated to a tip at rest
(straight line through tip speed against G while the tip is between 5 and 25 um past
the pre-crack) and the surface energy the crack leaves behind, each for the band over
the bulk, beside the value of ``docs/26``.

Usage: python scripts/twin_b2_propagation_check.py [--no-run] [--only NAME ...]
       [--threads N]
Writes results/twin/B2_propagation_summary.csv, results/twin/B2_propagation_ratios.csv,
results/twin/B2_propagation_wall.json, figures/twin/B2_weak_band_crack_propagation.png
and .gif.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import animation
from matplotlib.tri import Triangulation
from scipy.interpolate import LinearNDInterpolator

ROOT = Path(__file__).resolve().parents[1]
DECK = ROOT / "decks" / "twin" / "B2_weak_band_crack_propagation.i"
OUT = ROOT / "results" / "twin" / "B2_propagation"
FIGURE = ROOT / "figures" / "twin" / "B2_weak_band_crack_propagation.png"
# as in the deck: MPa um, um, um, um, um, MPa, -, s
GC, L0, WIDTH, HEIGHT, PRECRACK, YOUNG, POISSON, DT = (
    1.2,
    5.0,
    5.0,
    50.0,
    75.0,
    48490.0,
    0.2897,
    0.02,
)
MODULUS = YOUNG * (1 - POISSON) / ((1 + POISSON) * (1 - 2 * POISSON))  # uniaxial strain
AT_REST = 0.483  # docs/26: smooth band, w = l0, r = 0.25, resolved
# name, multiplier, divisions, 1:3 along the crack, elongation at start and end (um),
# steps, viscosity (MPa s); the element size at the crack (um) is the number in the name.
# "slow": a quarter of the viscosity; "early": the same run started at a lower load.
CASES = (
    ("bulk_2.50", 1.0, (120, 20), False, 0.032, 0.044, 50, 1.0e-3),
    ("band_2.50", 0.25, (120, 20), False, 0.030, 0.042, 50, 1.0e-3),
    ("bulk_1.25", 1.0, (240, 40), False, 0.032, 0.044, 50, 1.0e-3),
    ("band_1.25", 0.25, (240, 40), False, 0.024, 0.0312, 30, 1.0e-3),
    ("bulk_0.83", 1.0, (120, 20), True, 0.033, 0.041, 33, 1.0e-3),
    ("band_0.83", 0.25, (120, 20), True, 0.023, 0.031, 33, 1.0e-3),
    ("bulk_0.42", 1.0, (240, 40), True, 0.033, 0.041, 33, 1.0e-3),
    ("band_0.42", 0.25, (240, 40), True, 0.023, 0.031, 33, 1.0e-3),
    ("band_0.83_slow", 0.25, (120, 20), True, 0.023, 0.031, 33, 2.5e-4),
    ("band_2.50_early", 0.25, (120, 20), False, 0.024, 0.036, 50, 1.0e-3),
)
SHOWN = ("band_0.83", "bulk_0.83")


def size(name: str) -> float:
    return float(name.split("_")[1])


def render(case: tuple) -> Path:
    name, r, divisions, refined, start, end, steps, viscosity = case
    text = DECK.read_text()

    def put(key: str, value: str, block: str) -> None:
        nonlocal text
        begin = text.index(f"[{block}]")
        pattern = re.compile(
            rf"^(\s*{re.escape(key)}\s*=\s*)([^#\n]*?)(\s*(#.*)?)$", re.MULTILINE
        )
        match = pattern.search(text, begin)
        assert match, key
        text = (
            text[: match.start()]
            + match.group(1)
            + value
            + match.group(3)
            + text[match.end() :]
        )

    folder = OUT / name
    put("output_dir", str(folder / "out"), "Global")
    put("divisions", f"'{divisions[0]} {divisions[1]}'", "Mesh")
    if not refined:
        text, count = re.subn(r"(?m)^\s*refine_boxes\s*=.*\n", "", text)
        assert count == 1
    put("value_interface", repr(r), "./band")
    rate = (end - start) / (steps * DT)
    put("expression", f"{start!r}+{rate!r}*t", "./elongation")
    put("coefficient", repr(viscosity), "./dd_dt")
    put("n_steps", str(steps), "Executioner")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "deck.i").write_text(text)
    return folder / "deck.i"


def run(deck: Path, threads: int) -> float:
    env = dict(os.environ, OMP_NUM_THREADS=str(threads))
    start = time.time()
    subprocess.run(["pinnacle", "run", str(deck)], check=True, env=env, cwd=deck.parent)
    return time.time() - start


def read_vtk(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Nodes, cells (corner nodes), damage and displacement of one frame."""
    lines = path.read_text().split("\n")
    at = next(i for i, line in enumerate(lines) if line.startswith("POINTS"))
    n = int(lines[at].split()[1])
    nodes = np.array(" ".join(lines[at + 1 : at + 1 + n]).split(), float).reshape(n, 3)
    at = next(i for i, line in enumerate(lines) if line.startswith("CELLS"))
    count = int(lines[at].split()[1])
    cells = np.array(
        [line.split()[1:5] for line in lines[at + 1 : at + 1 + count]], int
    )
    fields = {}
    for i, line in enumerate(lines):
        if line.startswith("SCALARS field_d"):
            fields["d"] = np.array(lines[i + 2 : i + 2 + n], float)
        if line.startswith("VECTORS field_u"):
            fields["u"] = np.array(
                " ".join(lines[i + 1 : i + 1 + n]).split(), float
            ).reshape(n, 3)
    return nodes[:, :2], cells, fields["d"], fields["u"][:, :2]


def frames(name: str) -> list[tuple[float, Path]]:
    folder = OUT / name / "out"
    found = re.findall(
        r'timestep="([^"]+)".*?file="([^"]+)"', (folder / "fields.pvd").read_text()
    )
    return [(float(t), folder / f) for t, f in found]


def scale(y: np.ndarray, r: float) -> np.ndarray:
    return 1.0 - (1.0 - r) * np.exp(-np.pi * (y / WIDTH) ** 2)


def surface_energy(xy: np.ndarray, d: np.ndarray, r: float, x: float) -> float:
    """Energy of the damage profile on the line of constant x, both halves (MPa um)."""
    y = np.concatenate([np.linspace(0, 10, 1201), np.linspace(10, HEIGHT, 801)[1:]])
    near = np.abs(xy[:, 0] - x) < 8.0
    field = LinearNDInterpolator(xy[near], d[near])
    step = 0.05
    here = field(np.full_like(y, x), y)
    d_x = (
        field(np.full_like(y, x + step), y) - field(np.full_like(y, x - step), y)
    ) / (2 * step)
    d_y = np.gradient(here, y)
    density = GC * scale(y, r) * (here**2 / (2 * L0) + L0 / 2 * (d_x**2 + d_y**2))
    return float(2 * np.sum(0.5 * (density[1:] + density[:-1]) * np.diff(y)))


def evaluate(case: tuple) -> dict:
    name, r = case[0], case[1]
    rows, files = [], []
    for t, path in frames(name):
        xy, _, d, u = read_vtk(path)
        line = np.isclose(xy[:, 1], 0.0)
        order = np.argsort(xy[line, 0])
        x, on_line = xy[line, 0][order], d[line][order]
        if not (on_line >= 0.95).any():
            continue  # the frame before the first step: no damage yet
        k = int(np.nonzero(on_line >= 0.95)[0].max())
        tip = x[k]
        if k + 1 < len(x) and on_line[k] > on_line[k + 1]:
            tip += (
                (on_line[k] - 0.95) / (on_line[k] - on_line[k + 1]) * (x[k + 1] - x[k])
            )
        far = np.isclose(xy[:, 0], xy[:, 0].max())
        order = np.argsort(xy[far, 1])
        y, u_y, d_far = xy[far, 1][order], u[far, 1][order], d[far][order]
        stress = (
            (1 - 0.5 * (d_far[1:] + d_far[:-1])) ** 2
            * MODULUS
            * np.diff(u_y)
            / np.diff(y)
        )
        sigma = float(np.sum(stress * np.diff(y)) / HEIGHT)
        rows.append((t, tip, u_y[-1], sigma, sigma * u_y[-1]))
        files.append(path)
    t, tip, delta, sigma, g = np.array(rows).T
    result = {
        "t": t,
        "tip": tip,
        "delta": delta,
        "sigma": sigma,
        "g": g,
        "r": r,
        "files": files,
    }
    advance = tip - PRECRACK
    moving = advance >= 2.0
    if not moving.any():
        return result
    first = int(np.argmax(moving))
    result["onset"] = float(
        np.interp(2.0, advance[first - 1 : first + 1], g[first - 1 : first + 1])
    )
    result["onset_frame"] = first
    window = (advance >= 5.0) & (advance <= 25.0)
    index = np.nonzero(window)[0]
    if len(index) >= 3:
        speed = (tip[index[1:]] - tip[index[:-1]]) / (t[index[1:]] - t[index[:-1]])
        middle = 0.5 * (g[index[1:]] + g[index[:-1]])
        slope, intercept = np.polyfit(middle, speed, 1)
        result["rest"] = float(-intercept / slope)
        result["speed"] = (middle, speed)
        last = int(index[-1])
        xy, _, d, _ = read_vtk(files[last])
        result["wake"] = surface_energy(xy, d, r, tip[last] - 15.0)
        result["ahead"] = surface_energy(xy, d, r, 250.0)
        result["precrack"] = surface_energy(xy, d, r, 30.0)
        result["wake_frame"] = last
    return result


def field_panel(ax, path: Path, title: str):
    xy, cells, d, _ = read_vtk(path)
    triangles = np.vstack([cells[:, [0, 1, 2]], cells[:, [0, 2, 3]]])
    image = ax.tripcolor(
        Triangulation(xy[:, 0], xy[:, 1], triangles),
        d,
        cmap="magma_r",
        vmin=0,
        vmax=1,
        shading="gouraud",
        rasterized=True,
    )
    ax.set_aspect("equal")
    ax.set_xlim(0, 300)
    ax.set_ylim(0, HEIGHT)
    ax.set_title(title, fontsize=8)
    ax.set_ylabel("y (um)")
    return image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--no-run", action="store_true")
    parser.add_argument("--only", nargs="*", default=None)
    parser.add_argument("--threads", type=int, default=2)
    args = parser.parse_args()
    wall_file = ROOT / "results" / "twin" / "B2_propagation_wall.json"
    wall = json.loads(wall_file.read_text()) if wall_file.exists() else {}
    for case in CASES:
        if args.only is not None and case[0] not in args.only:
            continue
        deck = render(case)
        if not args.no_run:
            wall[case[0]] = round(run(deck, args.threads), 1)
            wall_file.write_text(json.dumps(wall, indent=1))
    done = [c for c in CASES if (OUT / c[0] / "out" / "fields.pvd").exists()]
    results = {c[0]: evaluate(c) for c in done}

    with (ROOT / "results" / "twin" / "B2_propagation_summary.csv").open("w") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "case",
                "multiplier",
                "element_at_crack_um",
                "steps",
                "wall_s",
                "G_onset",
                "G_tip_at_rest",
                "surface_energy_precrack",
                "surface_energy_wake",
                "surface_energy_ahead",
                "sigma_far_at_onset",
                "elongation_at_onset",
                "tip_at_end_um",
            ]
        )
        for case in done:
            res = results[case[0]]
            first = res.get("onset_frame")
            writer.writerow(
                [
                    case[0],
                    case[1],
                    size(case[0]),
                    case[6],
                    wall.get(case[0], ""),
                    *(
                        f"{res[key]:.4f}" if key in res else ""
                        for key in ("onset", "rest", "precrack", "wake", "ahead")
                    ),
                    f"{res['sigma'][first]:.3f}" if first else "",
                    f"{res['delta'][first]:.5f}" if first else "",
                    f"{res['tip'][-1]:.1f}",
                ]
            )
    print(
        f"{'case':16s} {'G onset':>8s} {'G rest':>8s} {'precrack':>9s} {'wake':>7s} {'ahead':>7s} tip at end"
    )
    for case in done:
        res = results[case[0]]
        print(
            f"{case[0]:16s} "
            + " ".join(
                f"{res[key]:8.4f}" if key in res else f"{'':8s}"
                for key in ("onset", "rest", "precrack", "wake", "ahead")
            )
            + f"  {res['tip'][-1]:.1f}"
        )
    sizes = sorted({size(c[0]) for c in done if c[0].count("_") == 1})
    print("element  onset band/bulk  at rest band/bulk  made band/bulk")

    def ratio(h: float) -> list[float]:
        band, bulk = results.get(f"band_{h:.2f}"), results.get(f"bulk_{h:.2f}")
        if not band or not bulk or "onset" not in band or "onset" not in bulk:
            return []
        row = [h, band["onset"] / bulk["onset"]]
        if "rest" in band and "rest" in bulk:
            row += [
                band["rest"] / bulk["rest"],
                (band["wake"] - band["ahead"]) / (bulk["wake"] - bulk["ahead"]),
            ]
        print("  ".join(f"{v:.3f}" for v in row))
        return row

    ratios = [row for row in (ratio(h) for h in sizes) if row]
    with (ROOT / "results" / "twin" / "B2_propagation_ratios.csv").open("w") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "element_at_crack_um",
                "G_onset_band_over_bulk",
                "G_tip_at_rest_band_over_bulk",
                "surface_energy_made_band_over_bulk",
            ]
        )
        for row in ratios:
            writer.writerow([row[0], *(f"{v:.4f}" for v in row[1:])])
        # straight line through G at the start of growth against the element size
        exact = {size(c[0]): 300.0 / c[2][0] / (3 if c[3] else 1) for c in CASES}
        limits = {}
        for label, count in (("all sizes", len(ratios)), ("three finest", 3)):
            use = [row[0] for row in ratios][:count]
            if len(use) < 3:
                continue
            h = np.array([exact[v] for v in use])
            at_zero = [
                np.polyfit(h, [results[f"{kind}_{v:.2f}"]["onset"] for v in use], 1)
                for kind in ("band", "bulk")
            ]
            limits[label] = (at_zero[0][1], at_zero[1][1], at_zero[0][0], at_zero[1][0])
            writer.writerow(
                [f"0 (straight line, {label})", f"{at_zero[0][1] / at_zero[1][1]:.4f}"]
            )
            print(
                f"zero element size ({label}): band {at_zero[0][1]:.4f} bulk {at_zero[1][1]:.4f} "
                f"ratio {at_zero[0][1] / at_zero[1][1]:.4f}; per um of element: "
                f"band {at_zero[0][0]:.4f} bulk {at_zero[1][0]:.4f}"
            )

    if not all(name in results and "onset" in results[name] for name in SHOWN):
        return
    fig = plt.figure(figsize=(13, 9.2))
    grid = fig.add_gridspec(3, 6, height_ratios=[1, 1, 2.3], hspace=0.38, wspace=0.9)
    image = None
    for column, name in enumerate(SHOWN):
        res = results[name]
        label = "weak band on the line" if res["r"] < 1 else "no band"
        first, last = res["onset_frame"], len(res["t"]) - 1
        for row, frame in enumerate((first, last)):
            ax = fig.add_subplot(grid[row, 3 * column : 3 * column + 3])
            what = "crack starts" if row == 0 else "end of the run"
            image = field_panel(
                ax,
                res["files"][frame],
                f"{label}: {what}, elongation {1e3 * res['delta'][frame]:.1f} nm, "
                f"G = {res['g'][frame]:.2f} MPa um",
            )
            if row == 1:
                ax.set_xlabel("x (um)")
    fig.colorbar(image, ax=fig.axes, fraction=0.012, pad=0.01, label="damage d")
    ax = fig.add_subplot(grid[2, 0:2])
    for name, color in zip(SHOWN, ("#c0392b", "k")):
        res = results[name]
        ax.plot(
            1e3 * res["delta"], res["sigma"], color=color, label=name.replace("_", ", ")
        )
        first = res["onset_frame"]
        ax.plot(1e3 * res["delta"][first], res["sigma"][first], "o", color=color, ms=4)
    ax.set_xlabel("elongation of the half strip (nm)")
    ax.set_ylabel("stress far ahead of the tip (MPa)")
    ax.legend(fontsize=7, title="dot: crack starts", title_fontsize=7)
    ax = fig.add_subplot(grid[2, 2:4])
    shades = {2.5: "#bbbbbb", 1.25: "#888888", 0.83: "#444444", 0.42: "#000000"}
    for case in done:
        if case[0].count("_") != 1:
            continue
        res = results[case[0]]
        ax.plot(
            res["g"] / GC,
            res["tip"],
            color=shades[size(case[0])],
            ls="-" if res["r"] < 1 else "--",
            label=f"{'band' if res['r'] < 1 else 'bulk'}, {size(case[0]):.2f} um",
        )
    ax.axvline(AT_REST, color="#c0392b", lw=0.8)
    ax.axvline(1.0, color="#c0392b", lw=0.8, ls="--")
    ax.set_ylim(PRECRACK - 2, 165)
    ax.set_xlabel("G / Gc of the bulk")
    ax.set_ylabel("crack tip (um)")
    ax.legend(
        fontsize=6, ncol=2, title="red: crack at rest (docs/26)", title_fontsize=6
    )
    ax = fig.add_subplot(grid[2, 4:6])
    if ratios:
        table = np.array([row for row in ratios if len(row) == 4])
        every = np.array([row[:2] for row in ratios])
        ax.plot(
            every[:, 0], every[:, 1], "o-", color="k", label="G at the start of growth"
        )
        for label, (band_0, bulk_0, _, _) in limits.items():
            ax.plot(
                0.0,
                band_0 / bulk_0,
                "o",
                color="k",
                mfc="w",
                clip_on=False,
                label="straight line to zero size" if label == "all sizes" else None,
            )
        if len(table):
            ax.plot(
                table[:, 0],
                table[:, 2],
                "s--",
                color="#1f77b4",
                label="G for a tip at rest",
            )
            ax.plot(
                table[:, 0],
                table[:, 3],
                "^:",
                color="#2ca02c",
                label="surface energy made",
            )
    ax.axhline(AT_REST, color="#c0392b", lw=0.8, label="crack at rest, one dimension")
    ax.set_xlim(0, 2.7)
    ax.set_ylim(0.4, 0.8)
    ax.set_xlabel("element size at the crack (um)")
    ax.set_ylabel("band over bulk")
    ax.legend(fontsize=7)
    fig.savefig(FIGURE, dpi=150, bbox_inches="tight")
    plt.close(fig)

    name = SHOWN[0]
    res = results[name]
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 5.2), height_ratios=[1, 1.6])

    def draw(index: int) -> None:
        top.clear()
        bottom.clear()
        field_panel(
            top,
            res["files"][index],
            f"weak band on the line, {size(name):.2f} um elements at the crack: "
            f"elongation {1e3 * res['delta'][index]:.1f} nm, tip at {res['tip'][index]:.0f} um",
        )
        bottom.plot(1e3 * res["delta"], res["sigma"], color="#cccccc")
        bottom.plot(
            1e3 * res["delta"][: index + 1], res["sigma"][: index + 1], color="#c0392b"
        )
        bottom.set_xlabel("elongation of the half strip (nm)")
        bottom.set_ylabel("stress far ahead of the tip (MPa)")

    movie = animation.FuncAnimation(fig, draw, frames=len(res["t"]), interval=250)
    movie.save(FIGURE.with_suffix(".gif"), writer=animation.PillowWriter(fps=4), dpi=90)
    plt.close(fig)


if __name__ == "__main__":
    main()
