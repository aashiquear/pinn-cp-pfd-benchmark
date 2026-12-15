"""Case B10, first part: the crack of case B2 on a cohesive interface (docs/36).

Copies of ``decks/twin/B10_cohesive_interface_crack_propagation.i`` are run with
``pinnacle run`` on three element sizes at the interface, with half the relaxation
time and with a higher strength. Read from every run, as in
``twin_b2_propagation_check.py``:

* the crack tip: the last point of the interface whose normal opening is at least
  the final opening of the law (2 fracture_energy / strength), interpolated;
* G = sigma_far * Delta, sigma_far from the displacement at the end far from the
  pre-crack, Delta the displacement of an edge;
* G when the tip first moves (0.25 um past the pre-crack), G at the start of growth
  as in case B2 (tip 2 um past the pre-crack) and G for a tip at rest
  (tip speed against G, 5 to 25 um past the pre-crack, extended to zero speed);
* the energy dissipated on the interface per unit of advance in that window.

The figure shows the run on 0.83 um beside the band of case B2 on the same
elements (results of ``twin_b2_propagation_check.py``, if they are on disk).

    python scripts/twin_b10_cohesive_check.py            # run and evaluate
    python scripts/twin_b10_cohesive_check.py --no-run   # evaluate what is on disk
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
from matplotlib.collections import PolyCollection

ROOT = Path(__file__).resolve().parents[1]
DECK = ROOT / "decks" / "twin" / "B10_cohesive_interface_crack_propagation.i"
OUT = ROOT / "results" / "twin" / "B10_cohesive"
FIGURE = ROOT / "figures" / "twin" / "B10_cohesive_interface_crack_propagation.png"
B2_SUMMARY = ROOT / "results" / "twin" / "B2_propagation_summary.csv"
B2_WALL = ROOT / "results" / "twin" / "B2_propagation_wall.json"
# as in the deck: MPa um, um (half height), um, MPa, -, s
ENERGY, HEIGHT, PRECRACK, YOUNG, POISSON, DT = 0.3, 50.0, 75.0, 48490.0, 0.2897, 0.02
MODULUS = YOUNG * (1 - POISSON) / ((1 + POISSON) * (1 - 2 * POISSON))  # uniaxial strain
# name, divisions, 1:3 along the interface, edge displacement at start and end (um),
# steps, strength (MPa), relaxation time (s). The number in the name is the element
# size at the interface (um).
CASES = (
    ("cohesive_2.50", (120, 40), False, 0.0145, 0.0175, 50, 40.0, 5.0e-4),
    ("cohesive_1.25", (240, 80), False, 0.0145, 0.0175, 50, 40.0, 5.0e-4),
    ("cohesive_0.83", (120, 40), True, 0.0145, 0.0175, 50, 40.0, 5.0e-4),
    ("cohesive_0.83_slow", (120, 40), True, 0.0145, 0.0175, 50, 40.0, 2.5e-4),
    ("cohesive_0.83_strong", (120, 40), True, 0.0145, 0.0175, 50, 60.0, 5.0e-4),
)
SHOWN = "cohesive_0.83"


def size(name: str) -> float:
    return float(name.split("_")[1])


def closed_form(strength: float) -> tuple[float, float]:
    """Edge displacement and far stress at which G equals the fracture energy."""
    stiffness = 50.0 * strength / (2.0 * ENERGY / strength)  # default of the BC
    series = 1.0 / (2.0 * HEIGHT / MODULUS + 1.0 / stiffness)
    delta = float(np.sqrt(ENERGY / (2.0 * series)))
    return delta, 2.0 * series * delta


def render(case: tuple) -> Path:
    name, divisions, refined, start, end, steps, strength, relaxation = case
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
    rate = (end - start) / (steps * DT)
    put("expression", f"{start!r}+{rate!r}*t", "./elongation")
    put("strength", repr(strength), "./gb")
    put("relaxation_time", repr(relaxation), "./gb")
    put("n_steps", str(steps), "Executioner")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "deck.i").write_text(text)
    return folder / "deck.i"


def run(deck: Path, threads: int) -> float:
    env = dict(os.environ, OMP_NUM_THREADS=str(threads))
    start = time.time()
    subprocess.run(["pinnacle", "run", str(deck)], check=True, env=env, cwd=deck.parent)
    return time.time() - start


def read_vtk(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Nodes, cells (corner nodes) and displacement of one frame."""
    lines = path.read_text().split("\n")
    at = next(i for i, line in enumerate(lines) if line.startswith("POINTS"))
    n = int(lines[at].split()[1])
    nodes = np.array(" ".join(lines[at + 1 : at + 1 + n]).split(), float).reshape(n, 3)
    at = next(i for i, line in enumerate(lines) if line.startswith("CELLS"))
    count = int(lines[at].split()[1])
    cells = np.array(
        [line.split()[1:5] for line in lines[at + 1 : at + 1 + count]], int
    )
    at = next(i for i, line in enumerate(lines) if line.startswith("VECTORS field_u"))
    u = np.array(" ".join(lines[at + 1 : at + 1 + n]).split(), float).reshape(n, 3)
    return nodes[:, :2], cells, u[:, :2]


def frames(name: str) -> list[tuple[float, Path]]:
    folder = OUT / name / "out"
    found = re.findall(
        r'timestep="([^"]+)".*?file="([^"]+)"', (folder / "fields.pvd").read_text()
    )
    return [(float(t), folder / f) for t, f in found]


def interface_sides(
    xy: np.ndarray, cells: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Places along the interface and the nodes of its upper and lower side there."""
    centroid = xy[cells].mean(axis=1)[:, 1]
    upper = np.unique(cells[centroid > 0])
    lower = np.unique(cells[centroid < 0])
    upper = upper[np.isclose(xy[upper, 1], 0.0)]
    lower = lower[np.isclose(xy[lower, 1], 0.0)]
    upper = upper[np.argsort(xy[upper, 0])]
    lower = lower[np.argsort(xy[lower, 0])]
    assert np.allclose(xy[upper, 0], xy[lower, 0])
    return xy[upper, 0], upper, lower


def far_stress(xy: np.ndarray, u: np.ndarray) -> float:
    """Stress normal to the interface at the end far from the pre-crack (MPa)."""
    far = np.isclose(xy[:, 0], xy[:, 0].max())
    order = np.lexsort((u[far, 1], xy[far, 1]))
    y, u_y = xy[far, 1][order], u[far, 1][order]
    solid = np.diff(y) > 0  # not the pair of the interface
    return float(np.sum(MODULUS * np.diff(u_y)[solid]) / np.sum(np.diff(y)[solid]))


def evaluate(case: tuple) -> dict:
    name, strength = case[0], case[6]
    final = 2.0 * ENERGY / strength
    rows, files = [], []
    sides = None
    for t, path in frames(name):
        xy, cells, u = read_vtk(path)
        if sides is None:
            sides = interface_sides(xy, cells)
        x, upper, lower = sides
        opening = u[upper, 1] - u[lower, 1]
        ahead = (x > PRECRACK - 1.0e-9) & (opening >= final)
        tip = PRECRACK
        if ahead.any():
            k = int(np.nonzero(ahead)[0].max())
            tip = x[k]
            if k + 1 < len(x) and opening[k] > opening[k + 1]:
                tip += (
                    (opening[k] - final)
                    / (opening[k] - opening[k + 1])
                    * (x[k + 1] - x[k])
                )
        delta = float(u[np.isclose(xy[:, 1], HEIGHT), 1].mean())
        sigma = far_stress(xy, u)
        rows.append((t, tip, delta, sigma, sigma * delta))
        files.append(path)
    t, tip, delta, sigma, g = np.array(rows).T
    history = list(csv.DictReader((OUT / name / "out" / "solver_history.csv").open()))
    dissipated = np.array([float(r["gb_dissipated_energy"]) for r in history])
    time_h = np.array([float(r["t"]) for r in history])
    iterations = np.array([float(r["newton_iters"]) for r in history])
    result = {
        "t": t,
        "tip": tip,
        "delta": delta,
        "sigma": sigma,
        "g": g,
        "files": files,
        "sides": sides,
        "final": final,
        "iterations": int(iterations.max()),
        "steps": len(history),
        "nodes": len(xy),
    }
    advance = tip - PRECRACK
    started = advance >= 0.25
    if started.any() and not started[0]:
        k = int(np.argmax(started))
        result["first"] = float(
            np.interp(0.25, advance[k - 1 : k + 1], g[k - 1 : k + 1])
        )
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
        d_first = np.interp(t[index[0]], time_h, dissipated)
        d_last = np.interp(t[index[-1]], time_h, dissipated)
        result["dissipated"] = float(
            (d_last - d_first) / (tip[index[-1]] - tip[index[0]])
        )
    return result


def strip_panel(ax, path: Path, title: str, magnify: float):
    """The strip with its displacement magnified, colored by the stress normal to the line."""
    xy, cells, u = read_vtk(path)
    corners = xy[cells]
    height = corners[:, :, 1].max(axis=1) - corners[:, :, 1].min(axis=1)
    top = corners[:, :, 1] > corners[:, :, 1].mean(axis=1)[:, None]
    u_y = u[cells, 1]
    strain = (
        (u_y * top).sum(axis=1) / top.sum(axis=1)
        - (u_y * ~top).sum(axis=1) / (~top).sum(axis=1)
    ) / height
    moved = xy + magnify * u
    patches = PolyCollection(
        moved[cells], array=MODULUS * strain, cmap="viridis", edgecolors="none"
    )
    patches.set_clim(0.0, 40.0)
    ax.add_collection(patches)
    ax.set_xlim(0, 300)
    ax.set_ylim(-HEIGHT - 16, HEIGHT + 16)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("x (µm)")
    ax.set_ylabel("y (µm)")
    return patches


def b2_reference() -> dict:
    """G of the band and bulk runs of case B2, by case name, if they are on disk."""
    if not B2_SUMMARY.exists():
        return {}
    return {
        row["case"]: row for row in csv.DictReader(B2_SUMMARY.open()) if row["G_onset"]
    }


def figure(results: dict, cases: dict) -> None:
    shown = results[SHOWN]
    magnify = 300.0
    fig = plt.figure(figsize=(13.5, 9.6))
    grid = fig.add_gridspec(
        3, 3, height_ratios=[1.0, 1.0, 1.25], hspace=0.55, wspace=0.3
    )
    first = shown.get("onset_frame", len(shown["t"]) // 2)
    last = len(shown["t"]) - 1
    for row, frame, label in (
        (0, first, "start of growth"),
        (1, last, "end of the run"),
    ):
        ax = fig.add_subplot(grid[row, :2])
        patches = strip_panel(
            ax,
            shown["files"][frame],
            f"Cohesive interface, 0.83 µm elements, {label}:\nG = {shown['g'][frame]:.3f} MPa µm,"
            f" tip at {shown['tip'][frame]:.1f} µm (displacement × {magnify:.0f})",
            magnify,
        )
        fig.colorbar(patches, ax=ax, label="normal stress (MPa)", pad=0.01)
        _, _, u = read_vtk(shown["files"][frame])
        x, upper, lower = shown["sides"]
        ax2 = fig.add_subplot(grid[row, 2])
        ax2.plot(x, (u[upper, 1] - u[lower, 1]) * 1000.0, color="tab:red")
        ax2.axhline(shown["final"] * 1000.0, color="0.4", ls="--", lw=0.8)
        ax2.text(
            296,
            shown["final"] * 1000.0 * 1.04,
            "final opening of the law",
            ha="right",
            fontsize=8,
        )
        ax2.axvline(PRECRACK, color="0.6", ls=":", lw=0.8)
        ax2.set_xlim(0, 300)
        ax2.set_ylim(0, 45)
        ax2.set_xlabel("x (µm)")
        ax2.set_ylabel("opening (nm)")
        ax2.set_title(f"Opening of the interface,\n{label}", fontsize=10)

    ax = fig.add_subplot(grid[2, 0])
    ax.plot(shown["delta"] * 1000.0, shown["sigma"], color="tab:blue")
    delta_c, sigma_c = closed_form(cases[SHOWN][6])
    ax.plot(
        [delta_c * 1000.0],
        [sigma_c],
        "k+",
        ms=11,
        mew=1.6,
        label="closed form: G = fracture energy",
    )
    ax.set_xlabel("displacement of an edge (nm)")
    ax.set_ylabel("stress far ahead of the tip (MPa)")
    ax.set_title("Load curve, 0.83 µm elements", fontsize=10)
    ax.legend(fontsize=8)

    ax = fig.add_subplot(grid[2, 1])
    colors = {
        "cohesive_2.50": "tab:blue",
        "cohesive_1.25": "tab:green",
        "cohesive_0.83": "tab:red",
        "cohesive_0.83_slow": "tab:orange",
        "cohesive_0.83_strong": "tab:purple",
    }
    labels = {
        "cohesive_2.50": "2.5 µm",
        "cohesive_1.25": "1.25 µm",
        "cohesive_0.83": "0.83 µm",
        "cohesive_0.83_slow": "0.83 µm, half the relaxation time",
        "cohesive_0.83_strong": "0.83 µm, strength 60 MPa",
    }
    for name, res in results.items():
        ax.plot(res["g"], res["tip"] - PRECRACK, color=colors[name], label=labels[name])
    ax.axvline(ENERGY, color="k", ls="--", lw=0.9)
    ax.text(
        ENERGY,
        0.45,
        " fracture energy",
        transform=ax.get_xaxis_transform(),
        va="top",
        fontsize=8,
    )
    ax.set_xlim(0.28, 0.40)
    ax.set_ylim(-2, 80)
    ax.set_xlabel("G = σ_far Δ (MPa µm)")
    ax.set_ylabel("advance of the tip (µm)")
    ax.set_title("Tip against the energy release rate", fontsize=10)
    ax.legend(fontsize=7, loc="upper left")

    ax = fig.add_subplot(grid[2, 2])
    sizes = [
        size(n)
        for n in ("cohesive_2.50", "cohesive_1.25", "cohesive_0.83")
        if n in results
    ]
    onset = [
        results[n]["onset"] / ENERGY
        for n in ("cohesive_2.50", "cohesive_1.25", "cohesive_0.83")
        if n in results
    ]
    ax.plot(
        sizes,
        onset,
        "o-",
        color="tab:red",
        label="cohesive interface: G at the start / 0.3",
    )
    reference = b2_reference()
    band = [
        (size(n), float(r["G_onset"]) / ENERGY)
        for n, r in reference.items()
        if n.startswith("band_") and n.count("_") == 1
    ]
    if band:
        band.sort()
        ax.plot(
            *zip(*band),
            "s-",
            color="tab:blue",
            label="weak band (case B2): G at the start / 0.3",
        )
    ax.axhline(1.0, color="k", ls="--", lw=0.9)
    ax.set_xlabel("element size on the crack path (µm)")
    ax.set_ylabel("G at the start of growth / 0.3 MPa µm")
    ax.set_ylim(0, 4.0)
    ax.set_title(
        "Energy the crack finds over the written\ninterface energy (0.25 of the bulk)",
        fontsize=10,
    )
    ax.legend(fontsize=8)
    fig.savefig(FIGURE, dpi=170, bbox_inches="tight")
    plt.close(fig)

    fig, (ax, ax2) = plt.subplots(
        2,
        1,
        figsize=(9.5, 6.4),
        gridspec_kw={"height_ratios": [1.5, 1.0], "hspace": 0.35},
    )
    x, upper, lower = shown["sides"]

    def draw(frame: int):
        ax.clear()
        ax2.clear()
        strip_panel(
            ax,
            shown["files"][frame],
            f"Cohesive interface, 0.83 µm: G = {shown['g'][frame]:.3f} MPa µm, "
            f"tip at {shown['tip'][frame]:.1f} µm (displacement × {magnify:.0f})",
            magnify,
        )
        _, _, u = read_vtk(shown["files"][frame])
        ax2.plot(x, (u[upper, 1] - u[lower, 1]) * 1000.0, color="tab:red")
        ax2.axhline(shown["final"] * 1000.0, color="0.4", ls="--", lw=0.8)
        ax2.axvline(PRECRACK, color="0.6", ls=":", lw=0.8)
        ax2.set_xlim(0, 300)
        ax2.set_ylim(0, 45)
        ax2.set_xlabel("x (µm)")
        ax2.set_ylabel("opening (nm)")

    movie = animation.FuncAnimation(fig, draw, frames=range(0, len(shown["files"]), 2))
    movie.save(FIGURE.with_suffix(".gif"), writer=animation.PillowWriter(fps=6))
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--no-run", action="store_true")
    parser.add_argument("--only", nargs="*", default=None)
    parser.add_argument("--threads", type=int, default=2)
    args = parser.parse_args()
    wall_file = ROOT / "results" / "twin" / "B10_cohesive_wall.json"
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
    b2_wall = json.loads(B2_WALL.read_text()) if B2_WALL.exists() else {}

    with (ROOT / "results" / "twin" / "B10_cohesive_summary.csv").open("w") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "case",
                "element_at_interface_um",
                "nodes",
                "strength_MPa",
                "relaxation_time_s",
                "steps",
                "max_newton_iterations",
                "wall_s",
                "G_first_motion",
                "G_onset",
                "G_tip_at_rest",
                "dissipated_per_advance",
                "G_closed_form",
                "sigma_far_at_onset",
                "sigma_far_closed_form",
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
                    size(case[0]),
                    res["nodes"],
                    case[6],
                    case[7],
                    res["steps"],
                    res["iterations"],
                    wall.get(case[0], ""),
                    *(
                        f"{res[key]:.4f}" if key in res else ""
                        for key in ("first", "onset", "rest", "dissipated")
                    ),
                    ENERGY,
                    f"{res['sigma'][first]:.3f}" if first else "",
                    f"{closed_form(case[6])[1]:.3f}",
                    f"{res['delta'][first]:.5f}" if first else "",
                    f"{res['tip'][-1]:.1f}",
                ]
            )
    print(
        f"{'case':22s} {'nodes':>6s} {'G first':>8s} {'G onset':>8s} {'G rest':>8s} {'diss/adv':>9s}"
        f" {'its':>4s} {'wall':>7s} {'tip end':>8s}   (fracture energy {ENERGY})"
    )
    for case in done:
        res = results[case[0]]
        print(
            f"{case[0]:22s} {res['nodes']:6d} "
            + " ".join(
                f"{res[key]:8.4f}" if key in res else f"{'':8s}"
                for key in ("first", "onset", "rest", "dissipated")
            )
            + f" {res['iterations']:4d} {wall.get(case[0], float('nan')):7.1f}"
            f" {res['tip'][-1]:8.1f}"
        )
    for name in ("band_2.50", "band_1.25", "band_0.83"):
        row = b2_reference().get(name)
        if row:
            print(
                f"case B2 {name}: G onset {row['G_onset']}, at rest {row['G_tip_at_rest']},"
                f" wall {b2_wall.get(name, '?')} s"
            )
    if SHOWN in results:
        figure(results, {c[0]: c for c in done})
        print("figure:", FIGURE)


if __name__ == "__main__":
    main()
