"""Piece Q (docs/17 item 28): the lamella plate of case C1c on second-order cells.

The plate of case B7a (a twin lamella at 47 degrees to the mesh, twin order parameter,
damage and displacement in one solve) is run on the 40 x 60 starting mesh with
``[Mesh] second_order = true`` (PINNACLE Phase 66, ADR 0084): 2,400 nine-node cells, 9,801
nodes. It is compared with the runs of ``scripts/twin_dynamic_refinement_check.py`` on the
same mesh with linear cells (2,501 nodes), with the mesh refined during the run (about
10,400 nodes) and on the reference mesh with every element divided 3 x 3 (21,901 nodes),
at the nodes all meshes share (the corners of the starting mesh) and at ``--compare-time``.

Usage: python scripts/twin_second_order_check.py [--no-run] [--threads 4] [--compare-time 0.7]
Needs the field series of C1c_coarse, C1c_dynamic and C1c_reference in results/twin.
Writes results/twin/C1c_second_order_summary.csv, figures/twin/C1c_second_order.png (damage
at the compared time and at the last time the three meshes share, stress-strain curves,
largest damage against time) and figures/twin/C1c_second_order.gif (the run on
second-order cells).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import twin_dynamic_refinement_check as base

ROOT = base.ROOT
NAME = "C1c_second_order"


def deck() -> Path:
    text = (ROOT / "results" / "twin" / "C1c_coarse.i").read_text()
    for old, new in (
        ("output_dir = ../twin/C1c_coarse", f"output_dir = ../twin/{NAME}"),
        (
            "  divisions = '40 60'",
            "  second_order = true           # Quad9 (Phase 66)\n  divisions = '40 60'",
        ),
    ):
        if text.count(old) != 1:
            raise SystemExit(f"C1c_coarse.i: expected one {old!r}")
        text = text.replace(old, new)
    path = ROOT / "results" / "twin" / f"{NAME}.i"
    path.write_text(text)
    return path


def corners(xy: np.ndarray) -> np.ndarray:
    """Nodes on the 1 um lattice of the starting mesh (shared by every run)."""
    return np.all(np.abs(xy - np.rint(xy)) < 1e-9, axis=1)


def nine_node_frame(step: int) -> dict[str, np.ndarray]:
    """A stored frame of the second-order run with all nine nodes of a cell."""
    path = ROOT / "results" / "twin" / NAME / f"fields_step{step:04d}.vtk"
    lines = path.read_text().splitlines()
    out: dict[str, np.ndarray] = {}
    n_nodes = 0
    for i, line in enumerate(lines):
        parts = line.split()
        if parts[:1] == ["POINTS"]:
            n_nodes = int(parts[1])
            out["xy"] = np.array(
                [row.split() for row in lines[i + 1 : i + 1 + n_nodes]], dtype=float
            )[:, :2]
        elif parts[:1] == ["CELLS"]:
            n_cells = int(parts[1])
            out["cells"] = np.array(
                [row.split()[1:10] for row in lines[i + 1 : i + 1 + n_cells]],
                dtype=np.int64,
            )
        elif parts[:1] == ["SCALARS"] and parts[1] in ("field_eta", "field_d"):
            out[parts[1][6:]] = np.array(lines[i + 2 : i + 2 + n_nodes], dtype=float)
    return out


def nine_node_triangles(cells: np.ndarray) -> np.ndarray:
    """Eight triangles per nine-node cell (corners 0-3, edges 4-7, center 8)."""
    ring = [0, 4, 1, 5, 2, 6, 3, 7]
    return np.vstack([cells[:, [ring[i], ring[(i + 1) % 8], 8]] for i in range(8)])


def figure(compare_time: float) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import animation
    from matplotlib.tri import Triangulation

    runs = (
        ("linear cells, h = 1 um", "C1c_coarse"),
        ("second-order cells, h = 1 um", NAME),
        ("linear cells, h = 1/3 um", "C1c_reference"),
    )
    after = 1.0  # after the failure: every run at its stored frame nearest to this time

    def load(
        name: str, when: float
    ) -> tuple[Triangulation, np.ndarray, np.ndarray, float]:
        stored = np.array(base.frame_times(name))
        index = int(np.argmin(np.abs(stored - when)))
        if name == NAME:
            data = nine_node_frame(index)
            tri = nine_node_triangles(data["cells"])
        else:
            data = base.frame(name, index)
            tri = base.triangles(data["cells"])
        mesh = Triangulation(data["xy"][:, 0], data["xy"][:, 1], tri)
        return mesh, data["d"], data["eta"], float(stored[index])

    fig = plt.figure(figsize=(15.5, 9.6))
    grid = fig.add_gridspec(
        2, 6, width_ratios=[1, 1, 1, 0.06, 0.2, 1.55], wspace=0.42, hspace=0.42
    )
    for row, when in enumerate((compare_time, after)):
        loaded = [load(name, when) for _label, name in runs]
        top = max(float(d.max()) for _m, d, _e, _t in loaded)
        image = None
        for col, ((label, _name), (mesh, d, eta, at)) in enumerate(zip(runs, loaded)):
            ax = fig.add_subplot(grid[row, col])
            image = ax.tripcolor(
                mesh, d, shading="gouraud", cmap="magma", vmin=0.0, vmax=top
            )
            ax.tricontour(mesh, eta, levels=[0.5], colors="cyan", linewidths=0.8)
            ax.set_aspect("equal")
            ax.set_title(f"damage, {label}\nt = {at:g} s", fontsize=9)
            ax.set_xlabel("x (um)")
            if col == 0:
                ax.set_ylabel("y (um), c axis and load")
        fig.colorbar(image, cax=fig.add_subplot(grid[row, 3]), label="damage")
    styles = {
        "C1c_coarse": ("linear cells, h = 1 um", "tab:gray", ":"),
        NAME: ("second-order cells, h = 1 um", "tab:red", "--"),
        "C1c_dynamic": ("linear cells, refined during the run", "tab:blue", "-."),
        "C1c_reference": ("linear cells, h = 1/3 um", "black", "-"),
    }
    ax_s = fig.add_subplot(grid[0, 5])
    ax_d = fig.add_subplot(grid[1, 5])
    for name, (label, color, line) in styles.items():
        h = base.history(name)
        ax_s.plot(
            100.0 * h["mean_strain_11"],
            h["mean_stress_11"],
            line,
            color=color,
            label=label,
        )
        ax_d.plot(h["t"], h["d_max"], line, color=color, label=label)
    ax_s.set_xlabel("mean axial strain (%)")
    ax_s.set_ylabel("mean axial stress (MPa)")
    ax_s.legend(fontsize=8, frameon=False)
    ax_d.set_xlabel("time (s)")
    ax_d.set_ylabel("largest damage")
    figures = ROOT / "figures" / "twin"
    fig.savefig(figures / f"{NAME}.png", dpi=170, bbox_inches="tight")
    plt.close(fig)

    steps = list(range(len(base.frame_times(NAME))))
    stamp = base.frame_times(NAME)
    fig, ax = plt.subplots(figsize=(4.6, 6.2))

    def draw(index: int) -> None:
        ax.clear()
        data = nine_node_frame(steps[index])
        mesh = Triangulation(
            data["xy"][:, 0], data["xy"][:, 1], nine_node_triangles(data["cells"])
        )
        ax.tripcolor(
            mesh, data["d"], shading="gouraud", cmap="magma", vmin=0.0, vmax=1.0
        )
        ax.tricontour(mesh, data["eta"], levels=[0.5], colors="cyan", linewidths=0.8)
        ax.set_aspect("equal")
        ax.set_title(
            f"damage, second-order cells, t = {stamp[index]:.2f} s", fontsize=9
        )
        ax.set_xlabel("x (um)")
        ax.set_ylabel("y (um)")

    movie = animation.FuncAnimation(fig, draw, frames=len(steps), interval=500)
    movie.save(figures / f"{NAME}.gif", writer=animation.PillowWriter(fps=2))
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--no-run", action="store_true")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--compare-time", type=float, default=0.7)
    args = parser.parse_args()
    wall_file = ROOT / "results" / "twin" / "C1c_wall.json"
    wall = json.loads(wall_file.read_text()) if wall_file.exists() else {}
    if not args.no_run:
        wall[NAME] = base.run(deck(), args.threads)
        wall_file.write_text(json.dumps(wall, indent=1))
    names = {
        "linear cells, 40 x 60": "C1c_coarse",
        "second-order cells, 40 x 60": NAME,
        "linear cells, refined during the run": "C1c_dynamic",
        "linear cells, 120 x 180 (reference)": "C1c_reference",
    }
    ref = base.frame_at("C1c_reference", args.compare_time)
    rows: list[tuple[str, str, float]] = []
    for label, name in names.items():
        data = base.frame_at(name, args.compare_time)
        h = base.history(name)
        mask = corners(data["xy"])
        rows.append((label, "nodes", float(data["xy"].shape[0])))
        if name != "C1c_reference":
            for field, text in (("d", "damage"), ("eta", "twin order parameter")):
                l2, largest = base.against(data, ref, field, mask)
                rows.append(
                    (label, f"{text}: relative L2 difference to the reference", l2)
                )
                rows.append(
                    (label, f"{text}: largest difference to the reference", largest)
                )
        zones = base.zone_means(data)
        rows += [
            (label, "peak mean axial stress, MPa", float(h["mean_stress_11"].max())),
            (label, "largest damage at the compared time", float(data["d"].max())),
            (label, "damage on the twin boundary (0.3 < eta < 0.7)", zones["boundary"]),
            (label, "damage in the matrix (more than 10 um away)", zones["matrix"]),
            (
                label,
                "time at which the largest damage reaches 0.95, s",
                base.break_time(h, 0.95),
            ),
            (label, "steps", float(len(h["t"]))),
            (
                label,
                "largest number of Newton iterations",
                float(h["newton_iters"].max()),
            ),
            (label, "wall time, s", float(wall.get(name, float("nan")))),
        ]
    out = ROOT / "results" / "twin" / "C1c_second_order_summary.csv"
    with out.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["run", "quantity", "value"])
        writer.writerows(rows)
    for label, quantity, value in rows:
        print(f"{label:40s} {quantity:60s} {value:12.6g}")
    figure(args.compare_time)


if __name__ == "__main__":
    main()
