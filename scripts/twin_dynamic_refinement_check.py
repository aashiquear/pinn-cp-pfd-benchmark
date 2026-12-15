"""Case C1c (docs/17 section 9, item 18): the twin lamella plate refined during the run.

The plate of case B7a (or, with ``--source B7b``, of case B7b with slip: case C1d) on its
mesh of 1 um, with the resolution switched on during the run where the twin order
parameter varies over an element, that is on the twin boundaries (PINNACLE executioner
``dynamic_refinement`` owning ``pf_fem_transient``, Phase 61, ADR 0079). Three runs over
the whole path of the source deck:

* ``<case>_coarse``: the source deck (h = 1 um);
* ``<case>_dynamic``: the same deck with the executioner wrapped in ``dynamic_refinement``
  (marked elements divided 3 x 3: h = 1/3 um on the boundaries);
* ``<case>_reference``: the whole plate at h = 1/3 um (120 x 180 elements).

All three decks are written to results/twin/ by this script. Compared: the damage and the
twin order parameter at ``--compare-time`` (default 0.7 s, the time of case C1a) at the
nodes a run shares with the reference, over the whole plate and inside the patch region of
case C1a; the mean damage on the boundary, in the twin and in the matrix; the time at
which the largest damage first reaches ``--break-damage``; elements and wall time.

Usage:
  python scripts/twin_dynamic_refinement_check.py [--source B7a|B7b] [--threshold 0.15]
      [--layers 2] [--only coarse|dynamic|reference] [--tag NAME] [--no-run] [--threads 4]

``--tag`` names a further refined run (``<case>_dynamic_<tag>``) with other ``--threshold``
and ``--layers``; the coarse run and the reference are not repeated.

``--coarsen-threshold`` (with ``--coarsen-after``, ``--coarsen-min-fraction`` and
``--coarsen-hold FIELD VALUE``) adds the way back of PINNACLE Phase 64 (ADR 0082) to the
refined run: divided elements in which the order parameter no longer varies are joined
again (case C1e when run on case B7a with ``--tag coarsen``).

Writes results/twin/<case>_summary.csv, results/twin/<case>_wall.json and
figures/twin/<case>_dynamic_refinement.png and .gif.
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
from matplotlib.collections import LineCollection
from matplotlib.tri import Triangulation

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "B7a": ("B7a_mg_twin_lamella_damage", "C1c"),
    "B7b": ("B7b_mg_twin_lamella_slip_damage", "C1d"),
}
X0, Y0, X1, Y1 = 8.0, 14.0, 32.0, 46.0  # the patch of case C1a (um)
MARGIN = 2.0
WIDTH, HEIGHT = 40.0, 60.0
NORMAL, CENTER = np.array([0.683986, 0.729495]), np.array([20.0, 30.0])


def source_text(source: str) -> str:
    return (ROOT / "decks" / "twin" / f"{SOURCES[source][0]}.i").read_text()


def executioner_block(text: str) -> tuple[int, int]:
    start = text.index("[Executioner]\n")
    end = text.index("\n[]\n", start) + len("\n[]\n")
    return start, end


def derived_deck(
    source: str,
    name: str,
    *,
    divisions: str | None,
    dynamic: tuple[float, int] | None,
    coarsen: tuple[float, int, float, str, float] | None = None,
) -> Path:
    """The source deck with another output folder, mesh or executioner (run from results/twin)."""
    text = source_text(source)
    old = f"../../results/twin/{SOURCES[source][0]}\n"
    assert text.count(old) == 1, old
    text = text.replace(old, f"../twin/{name}\n")
    if divisions is not None:
        old = "divisions = '40 60' "
        assert text.count(old) == 1
        text = text.replace(old, f"divisions = '{divisions}'")
    if dynamic is not None:
        start, end = executioner_block(text)
        inner = text[start:end].splitlines()[1:-1]
        block = (
            "[Executioner]\n"
            "  # the resolution is switched on during the run: an element over which the twin\n"
            "  # order parameter varies by `threshold` or more (a twin boundary passes through\n"
            "  # it), and `layers` rings of elements around it, are divided 3 x 3; the state is\n"
            "  # carried over and the run continues at the step it had reached\n"
            "  type        = dynamic_refinement\n"
            "  indicator   = eta\n"
            "  measure     = variation\n"
            f"  threshold   = {dynamic[0]}\n"
            f"  layers      = {dynamic[1]}\n"
            "  check_every = 1\n"
            + (
                ""
                if coarsen is None
                else (
                    "  # the way back: a divided element in whose parts the order parameter has\n"
                    "  # varied by less than `coarsen_threshold` at `coarsen_after` checks in a\n"
                    "  # row, outside the rings of every element that varies more"
                    + (
                        " and of every\n  # element held by the damage"
                        if coarsen[3]
                        else ""
                    )
                    + ", becomes one\n  # element again\n"
                    f"  coarsen_threshold    = {coarsen[0]}\n"
                    f"  coarsen_after        = {coarsen[1]}\n"
                    f"  coarsen_min_fraction = {coarsen[2]}\n"
                    + (
                        f"  coarsen_hold_field   = {coarsen[3]}\n"
                        f"  coarsen_hold_value   = {coarsen[4]}\n"
                        if coarsen[3]
                        else ""
                    )
                )
            )
            + "  [./run]\n"
            + "\n".join("  " + line for line in inner)
            + "\n  []\n[]\n"
        )
        text = text[:start] + block + text[end:]
    path = ROOT / "results" / "twin" / f"{name}.i"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def run(deck: Path, threads: int) -> float:
    env = dict(os.environ)
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        env[key] = str(threads)
    start = time.time()
    # paths in a deck are relative to the working directory: run in the deck's folder
    subprocess.run(["pinnacle", "run", deck.name], check=True, cwd=deck.parent, env=env)
    return time.time() - start


def read_vtk(path: Path, names: tuple[str, ...]) -> dict[str, np.ndarray]:
    """Nodes, quadrilaterals and nodal scalars of a legacy ASCII VTK file of PINNACLE."""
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
                [row.split()[1:5] for row in lines[i + 1 : i + 1 + n_cells]],
                dtype=np.int64,
            )
        elif parts[:1] == ["SCALARS"] and parts[1] in names and n_nodes:
            out[parts[1]] = np.array(lines[i + 2 : i + 2 + n_nodes], dtype=float)
    missing = [name for name in ("xy", "cells", *names) if name not in out]
    if missing:
        raise SystemExit(f"{path}: no {missing}")
    return out


def frame(case: str, step: int) -> dict[str, np.ndarray]:
    data = read_vtk(
        ROOT / "results" / "twin" / case / f"fields_step{step:04d}.vtk",
        ("field_eta", "field_d"),
    )
    return {
        "xy": data["xy"],
        "cells": data["cells"],
        "eta": data["field_eta"],
        "d": data["field_d"],
    }


def frames_of(case: str) -> list[int]:
    folder = ROOT / "results" / "twin" / case
    return sorted(
        int(p.stem[len("fields_step") :]) for p in folder.glob("fields_step*.vtk")
    )


def frame_times(case: str) -> list[float]:
    """Time of every stored frame (the number in a file name counts frames, not steps)."""
    text = (ROOT / "results" / "twin" / case / "fields.pvd").read_text()
    return [float(value) for value in re.findall(r'timestep="([^"]+)"', text)]


def frame_at(case: str, when: float) -> dict[str, np.ndarray]:
    """The stored frame of a run at a time; the run must have stored one there."""
    times = frame_times(case)
    index = int(np.argmin(np.abs(np.array(times) - when)))
    if abs(times[index] - when) > 1.0e-9:
        raise SystemExit(f"{case}: no frame at t = {when:g} s (frames at {times})")
    return frame(case, index)


def history(case: str) -> dict[str, np.ndarray]:
    data = np.genfromtxt(
        ROOT / "results" / "twin" / case / "solver_history.csv",
        delimiter=",",
        names=True,
    )
    return {name: np.atleast_1d(data[name]) for name in data.dtype.names}


def key(xy: np.ndarray) -> np.ndarray:
    """Integer node label on the 1/3 um lattice (every node of every mesh lies on it)."""
    ij = np.rint(xy * 3.0).astype(np.int64)
    return ij[:, 0] * 100_000 + ij[:, 1]


def against(
    run_: dict, ref: dict, name: str, inside: np.ndarray
) -> tuple[float, float]:
    """Relative L2 and largest difference of a nodal field from the reference at the run's nodes."""
    order = np.argsort(key(ref["xy"]))
    pos = np.searchsorted(key(ref["xy"])[order], key(run_["xy"][inside]))
    index = order[pos]
    assert np.allclose(ref["xy"][index], run_["xy"][inside], atol=1e-6)
    mine, theirs = run_[name][inside], ref[name][index]
    return (
        float(np.linalg.norm(mine - theirs) / np.linalg.norm(theirs)),
        float(np.abs(mine - theirs).max()),
    )


def patch_interior(xy: np.ndarray) -> np.ndarray:
    return (
        (xy[:, 0] >= X0 + MARGIN - 1e-9)
        & (xy[:, 0] <= X1 - MARGIN + 1e-9)
        & (xy[:, 1] >= Y0 + MARGIN - 1e-9)
        & (xy[:, 1] <= Y1 - MARGIN + 1e-9)
    )


def zone_means(run_: dict) -> dict[str, float]:
    """Mean damage on the twin boundary, in the twin and in the matrix (patch interior of C1a).

    The reference has the nodes of the 1/3 um lattice. A run with fewer nodes is read at
    its own nodes, so the three zones are sampled where the run has its resolution.
    """
    xy = run_["xy"]
    inside = patch_interior(xy)
    distance = (xy - CENTER) @ NORMAL
    eta, d = run_["eta"], run_["d"]
    return {
        "boundary": float(d[inside & (eta > 0.3) & (eta < 0.7)].mean()),
        "twin": float(d[inside & (np.abs(distance) < 1.5)].mean()),
        "matrix": float(d[inside & (np.abs(distance) > 10.0)].mean()),
    }


def break_time(h: dict[str, np.ndarray], level: float) -> float:
    hit = np.nonzero(h["d_max"] >= level)[0]
    return float(h["t"][hit[0]]) if hit.size else float("nan")


def triangles(cells: np.ndarray) -> np.ndarray:
    return np.vstack([cells[:, [0, 1, 2]], cells[:, [0, 2, 3]]])


def edges(xy: np.ndarray, cells: np.ndarray) -> np.ndarray:
    pairs = np.sort(
        np.concatenate([cells[:, [i, (i + 1) % 4]] for i in range(4)]), axis=1
    )
    return xy[np.unique(pairs, axis=0)]


def mesh_at(case: str, step: int) -> np.ndarray:
    """Element edges of the refined run at a load step, rebuilt from its stored marks."""
    from pinnacle.mesh.mesh import Mesh
    from pinnacle.mesh.refinement import refine_elements

    xs, ys = np.linspace(0.0, WIDTH, 41), np.linspace(0.0, HEIGHT, 61)
    nodes = np.array([[x, y] for y in ys for x in xs])
    cells = np.array(
        [
            [j * 41 + i, j * 41 + i + 1, (j + 1) * 41 + i + 1, (j + 1) * 41 + i]
            for j in range(60)
            for i in range(40)
        ]
    )
    marks = np.load(
        ROOT / "results" / "twin" / case / "dynamic_refinement" / "marks.npz"
    )
    done = [k for k, at in enumerate(marks["steps"]) if int(at) < step]
    marked = marks[f"elements_{done[-1]}"] if done else np.zeros(0, dtype=np.int64)
    refined, _ = refine_elements(Mesh(nodes, cells, dim=2), marked)
    return edges(np.asarray(refined.nodes), np.asarray(refined.connectivity))


def segments(case: str) -> list[dict[str, float]]:
    path = ROOT / "results" / "twin" / case / "dynamic_refinement.csv"
    with path.open() as handle:
        return [{k: float(v) for k, v in row.items()} for row in csv.DictReader(handle)]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", choices=sorted(SOURCES), default="B7a")
    parser.add_argument("--threshold", type=float, default=0.15)
    parser.add_argument("--layers", type=int, default=2)
    parser.add_argument("--tag", default="", help="name of a further refined run")
    parser.add_argument(
        "--only", choices=("coarse", "dynamic", "reference"), default=""
    )
    parser.add_argument(
        "--no-run", action="store_true", help="only evaluate existing results"
    )
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--coarsen-threshold", type=float, default=None)
    parser.add_argument("--coarsen-after", type=int, default=3)
    parser.add_argument("--coarsen-min-fraction", type=float, default=0.05)
    parser.add_argument(
        "--coarsen-hold", nargs=2, default=("", "0"), metavar=("FIELD", "VALUE")
    )
    parser.add_argument("--compare-time", type=float, default=0.7)
    parser.add_argument("--break-damage", type=float, default=0.95)
    args = parser.parse_args()

    case = SOURCES[args.source][1]
    dynamic = f"{case}_dynamic" + (f"_{args.tag}" if args.tag else "")
    names = {
        "coarse": f"{case}_coarse",
        "dynamic": dynamic,
        "reference": f"{case}_reference",
    }
    decks = {
        "coarse": derived_deck(
            args.source, names["coarse"], divisions=None, dynamic=None
        ),
        "dynamic": derived_deck(
            args.source,
            dynamic,
            divisions=None,
            dynamic=(args.threshold, args.layers),
            coarsen=None
            if args.coarsen_threshold is None
            else (
                args.coarsen_threshold,
                args.coarsen_after,
                args.coarsen_min_fraction,
                args.coarsen_hold[0],
                float(args.coarsen_hold[1]),
            ),
        ),
        "reference": derived_deck(
            args.source, names["reference"], divisions="120 180", dynamic=None
        ),
    }
    wall_file = ROOT / "results" / "twin" / f"{case}_wall.json"
    wall = json.loads(wall_file.read_text()) if wall_file.is_file() else {}
    if not args.no_run:
        todo = [args.only] if args.only else (["dynamic"] if args.tag else list(decks))
        for role in todo:
            wall[names[role]] = run(decks[role], args.threads)
            wall_file.write_text(json.dumps(wall, indent=1))
    if args.only:
        return

    hist = {role: history(name) for role, name in names.items()}
    # row of the step history at the compared time (a run may have cut a step before it)
    row_at = {
        role: int(np.argmin(np.abs(h["t"] - args.compare_time)))
        for role, h in hist.items()
    }
    data = {role: frame_at(name, args.compare_time) for role, name in names.items()}
    # the runs end at different times when a step was cut: the last time all three stored
    shared = set.intersection(
        *({round(t, 9) for t in frame_times(name)} for name in names.values())
    )
    t_last = max(shared)
    last = {role: frame_at(name, t_last) for role, name in names.items()}
    ref = data["reference"]
    rows: list[tuple[str, str, float]] = []
    for role in ("coarse", "dynamic"):
        for field, label in (("d", "damage"), ("eta", "twin order parameter")):
            for zone, mask in (
                ("whole plate", np.ones(data[role]["xy"].shape[0], dtype=bool)),
                ("patch interior of C1a", patch_interior(data[role]["xy"])),
            ):
                l2, largest = against(data[role], ref, field, mask)
                rows.append(
                    (names[role], f"{label}, {zone}: relative L2 difference", l2)
                )
                rows.append(
                    (names[role], f"{label}, {zone}: largest difference", largest)
                )
    for role, name in names.items():
        zones = zone_means(data[role])
        h = hist[role]
        rows += [
            (
                name,
                "damage on the twin boundary (0.3 < eta < 0.7)",
                zones["boundary"],
            ),
            (name, "damage in the middle of the twin", zones["twin"]),
            (
                name,
                "damage in the matrix (more than 10 um away)",
                zones["matrix"],
            ),
            (name, "boundary over matrix", zones["boundary"] / zones["matrix"]),
            (
                name,
                "largest damage at the compared time",
                float(data[role]["d"].max()),
            ),
            (
                name,
                "twin fraction at the compared time (integral of eta over the area)",
                float(h["mass"][row_at[role]] / (WIDTH * HEIGHT)),
            ),
            (
                name,
                "mean axial stress at the compared time, MPa",
                float(h["mean_stress_11"][row_at[role]]),
            ),
            (
                name,
                "peak mean axial stress, MPa",
                float(h["mean_stress_11"].max()),
            ),
            (
                name,
                "time of the peak mean axial stress, s",
                float(h["t"][int(np.argmax(h["mean_stress_11"]))]),
            ),
            (
                name,
                f"time at which the largest damage reaches {args.break_damage}, s",
                break_time(h, args.break_damage),
            ),
            (name, "largest damage at the end", float(h["d_max"][-1])),
            (
                name,
                "x of the largest damage at the end, um",
                float(last[role]["xy"][int(np.argmax(last[role]["d"])), 0]),
            ),
            (
                name,
                "y of the largest damage at the end, um",
                float(last[role]["xy"][int(np.argmax(last[role]["d"])), 1]),
            ),
            (name, "elements at the end", float(last[role]["cells"].shape[0])),
            (name, "nodes at the end", float(last[role]["xy"].shape[0])),
            (name, "steps", float(h["t"].size)),
            (name, "steps not converged", float(np.sum(h["converged"] < 0.5))),
            (
                name,
                "largest number of Newton iterations",
                float(h["newton_iters"].max()),
            ),
            (name, "wall time, s", float(wall.get(name, float("nan")))),
        ]
    parts = segments(dynamic)
    for part in parts[:-1]:
        rows.append(
            (
                dynamic,
                f"refinement after step {int(part['refined_after_step'])}: divided elements",
                part["divided_elements"],
            )
        )
    rows.append(
        (
            dynamic,
            "largest number of divided starting elements",
            max(part["divided_elements"] for part in parts),
        )
    )
    rows.append(
        (
            dynamic,
            "starting elements joined again over the run",
            sum(part.get("released_elements", 0.0) for part in parts),
        )
    )
    rows.append(
        (
            dynamic,
            "divided fraction of the starting elements at the end",
            parts[-1]["divided_elements"] / 2400.0,
        )
    )

    out = ROOT / "results" / "twin" / f"{dynamic.replace('_dynamic', '')}_summary.csv"
    with out.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", "quantity", "value"])
        writer.writerows(rows)
    for name, quantity, value in rows:
        print(f"{name:22s} {quantity:70s} {value:14.6g}")

    # ---- figure: fields at the compared time and at the end, curves ---------------------
    figures = ROOT / "figures" / "twin"
    figures.mkdir(parents=True, exist_ok=True)
    titles = {
        "coarse": "h = 1 um",
        "dynamic": f"refined during the run\n(threshold {args.threshold:g}, {args.layers} rings"
        + (
            ")"
            if args.coarsen_threshold is None
            else f";\njoined again below {args.coarsen_threshold:g})"
        ),
        "reference": "h = 1/3 um everywhere",
    }
    fig = plt.figure(figsize=(16.0, 10.5))
    grid = fig.add_gridspec(
        2, 6, width_ratios=[1, 1, 1, 0.06, 0.22, 1.55], wspace=0.32, hspace=0.25
    )
    for row, (which, when) in enumerate(
        ((data, f"t = {args.compare_time:g} s"), (last, f"t = {t_last:g} s"))
    ):
        top = max(float(which[role]["d"].max()) for role in names)
        top = min(top, 1.0)
        for col, role in enumerate(names):
            ax = fig.add_subplot(grid[row, col])
            field = which[role]
            tri = Triangulation(
                field["xy"][:, 0], field["xy"][:, 1], triangles(field["cells"])
            )
            image = ax.tripcolor(
                tri,
                np.clip(field["d"], 0.0, top),
                shading="gouraud",
                cmap="magma",
                vmin=0.0,
                vmax=top,
            )
            if role == "dynamic":
                ax.add_collection(
                    LineCollection(
                        edges(field["xy"], field["cells"]),
                        colors="white",
                        linewidths=0.12,
                        alpha=0.6,
                    )
                )
            ax.tricontour(
                tri, field["eta"], levels=[0.5], colors="cyan", linewidths=0.6
            )
            ax.set_aspect("equal")
            ax.set_xlim(0, WIDTH)
            ax.set_ylim(0, HEIGHT)
            ax.set_title(f"damage, {titles[role]}\n{when}", fontsize=8)
            ax.set_xlabel("x (um)")
            if col == 0:
                ax.set_ylabel("y (um), c axis and load")
        fig.colorbar(image, cax=fig.add_subplot(grid[row, 3]), label="damage")
    colors = {"coarse": "gray", "dynamic": "tab:red", "reference": "black"}
    styles = {"coarse": ":", "dynamic": "--", "reference": "-"}
    ax = fig.add_subplot(grid[0, 5])
    for role in names:
        h = hist[role]
        ax.plot(
            100.0 * h["mean_strain_11"],
            h["mean_stress_11"],
            styles[role],
            color=colors[role],
            label=titles[role].replace("\n", " "),
        )
    ax.set_xlabel("mean axial strain (%)")
    ax.set_ylabel("mean axial stress (MPa)")
    ax.legend(frameon=False, fontsize=7)
    ax = fig.add_subplot(grid[1, 5])
    for role in names:
        h = hist[role]
        ax.plot(h["t"], h["d_max"], styles[role], color=colors[role])
    ax.set_xlabel("time (s)")
    ax.set_ylabel("largest damage")
    ax.set_ylim(0, 1.05)
    twin = ax.twinx()
    times = [0.0] + [
        float(hist["dynamic"]["t"][int(part["refined_after_step"])])
        for part in parts[:-1]
    ]
    counts = [parts[0]["elements"]] + [part["elements_after"] for part in parts[:-1]]
    twin.step(
        [*times, float(hist["dynamic"]["t"][-1])],
        [*counts, counts[-1]],
        where="post",
        color="tab:blue",
        linewidth=0.9,
    )
    twin.set_ylabel("elements of the refined run", color="tab:blue")
    twin.set_ylim(0, 21600 * 1.05)
    fig.savefig(figures / f"{dynamic}_refinement.png", dpi=170, bbox_inches="tight")
    plt.close(fig)

    # ---- animation: the refined run with the mesh of the time ---------------------------
    steps = frames_of(dynamic)
    times = frame_times(dynamic)
    fig, (ax, curve) = plt.subplots(1, 2, figsize=(9.6, 6.4), width_ratios=[1, 1.25])
    h = hist["dynamic"]
    final = frame(dynamic, steps[-1])
    tri = Triangulation(final["xy"][:, 0], final["xy"][:, 1], triangles(final["cells"]))
    top = min(float(final["d"].max()), 1.0)

    def draw(index: int) -> None:
        ax.clear()
        curve.clear()
        at = steps[index]
        when = times[at]
        done = int(
            np.searchsorted(h["t"], when + 1.0e-9)
        )  # load steps taken at this frame
        field = frame(dynamic, at)  # every frame is stored on the last mesh
        ax.tripcolor(
            tri,
            np.clip(field["d"], 0.0, top),
            shading="gouraud",
            cmap="magma",
            vmin=0.0,
            vmax=top,
        )
        ax.add_collection(
            LineCollection(
                mesh_at(dynamic, done), colors="white", linewidths=0.12, alpha=0.6
            )
        )
        ax.tricontour(tri, field["eta"], levels=[0.5], colors="cyan", linewidths=0.6)
        ax.set_aspect("equal")
        ax.set_xlim(0, WIDTH)
        ax.set_ylim(0, HEIGHT)
        ax.set_xlabel("x (um)")
        ax.set_ylabel("y (um), c axis and load")
        ax.set_title(
            f"damage and mesh, t = {when:.2f} s (twin boundary: cyan)", fontsize=8
        )
        for role in names:
            other = hist[role]
            curve.plot(
                100.0 * other["mean_strain_11"],
                other["mean_stress_11"],
                styles[role],
                color=colors[role],
                label=titles[role].replace("\n", " "),
            )
        if done > 0:
            curve.plot(
                100.0 * h["mean_strain_11"][done - 1],
                h["mean_stress_11"][done - 1],
                "o",
                color="tab:red",
            )
        curve.set_xlabel("mean axial strain (%)")
        curve.set_ylabel("mean axial stress (MPa)")
        curve.legend(frameon=False, fontsize=7, loc="lower right")

    movie = animation.FuncAnimation(fig, draw, frames=len(steps), interval=500)
    movie.save(
        figures / f"{dynamic}_refinement.gif", writer=animation.PillowWriter(fps=2)
    )
    plt.close(fig)


if __name__ == "__main__":
    main()
