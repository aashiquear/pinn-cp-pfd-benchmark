#!/usr/bin/env python3
"""Dynamic multiscale run of the Part II perforated plate (docs/25).

The crystal-plasticity + phase-field damage case of Part II on a coarse mesh whose
resolution is switched on during the run where an indicator asks for it (PINNACLE
executioner ``dynamic_refinement``, ADR 0078): marked elements are divided 3 x 3 in
the plane, the state is carried to the new mesh, the run continues. No region is
chosen before the run and there is one deck.

The pipeline deck holds the ``[Plate]`` block of ``scripts/pfd_plate.py`` (the coarse
plate) and one more block:

  [DynamicRefinement]
    out_root      = ../../../../results/pfd_study/cp/bunge/dynamic_h20
    indicator     = damage
    measure       = excess            # excess | variation | value
    threshold     = 0.10
    series        = '0.05 0.03'       # further thresholds, each a run of its own (optional);
                                      # an entry <t>L<n> has <n> rings instead of ``layers``
    stop_damage   = 0.95              # refined runs end at this damage (optional; 0 = full path)
    static        = 'dynamic_0.05'    # refined runs whose last mesh is also run from the start
    layers        = 1                 # rings of coarse elements divided around a marked one
    check_every   = 1                 # load steps between two evaluations of the indicator
    uniform_box   = '-1 -1 -1 101 51 2'   # box of the run `uniform` (every element inside is divided)
    coarse_label  = 'coarse plate (h40, 2.5 um)'   # optional: legend text of the runs `coarse`,
                                      # `uniform`, `reference` (keys <run>_label; default: mesh h20)
    reference_run = <folder of a finished pfd_plate run on a fine mesh>   # optional
    compare_box   = '35 10 65 40'     # um, x_min y_min x_max y_max of the compared zone
  []

Every deck is rendered from the Part II template by ``pfd_plate.stage_deck`` and then
changed here as text. Layout (the Part II layout in each folder):

  <out_root>/coarse/pfd.i    -> solver/     the coarse plate
  <out_root>/dynamic/pfd.i   -> solver/     the coarse plate with refinement during the run
                                solver/dynamic_refinement.csv (one row per segment),
                                solver/dynamic_refinement/marks.npz (the divided elements)
  <out_root>/uniform/pfd.i   -> solver/     every element divided before the run
  <out_root>/dynamic_<t>/pfd.i  -> solver/  as `dynamic` with threshold <t> (one per entry of `series`)

Stages:
  deck      write the three decks;
  coarse | dynamic | uniform   run one of them (``run_pfd.log``, ``run_pfd_exit.txt`` with
            exit status and wall seconds); a stage that finds ``solver/summary.json`` skips;
  series:<t>  run the entry <t> of ``series`` (folder ``dynamic_<t>``);
  static:<run>  run the last mesh of the refined run <run> (an entry of ``static``, for
            example ``dynamic_0.05``) from the first step (folder ``static_<t>``);
  compare   <out_root>/compare.json and compare_by_strain.csv: for each run the strain
            at which a node first reaches ``damage_threshold``, the peak nominal stress
            (reaction over height x thickness) and its strain, the stress at
            ``compare_strains``, elements, wall time; the damage of every run against
            ``uniform`` and against ``reference_run`` at every strain both hold a
            snapshot, at the run's nodes inside ``compare_box`` (relative L2 difference);
            the segments of the dynamic run;
  figure    figures/pfd/<out_root name>.png: damage with the mesh at ``figure_strain``
            (default: the last shared snapshot before any run reaches the threshold) and
            at the end of each run, stress-strain curves, largest damage, elements of the
            dynamic run and the difference to ``uniform`` against strain; and
            figures/pfd/<out_root name>.gif: the dynamic run with its mesh at every
            snapshot (the mesh of the time, rebuilt from marks.npz).

Usage: pfd_dynamic_refinement.py PIPELINE.i deck|coarse|dynamic|uniform|series:<t>|static:<run>|compare|figure ...
"""

from __future__ import annotations

import csv
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pfd_plate
from pfd_global_local import (
    _block,
    _once,
    _render,
    _run,
    _wall,
    _words,
    box_difference,
    history,
    read_vtk,
    snapshots,
)
from pfd_plate import _resolve, read_pipeline

RUNS = ("coarse", "dynamic", "uniform")
LABELS = {
    "coarse": "coarse plate (h20, 5 um)",
    "dynamic": "refined during the run",
    "uniform": "all elements divided (1.67 um)",
    "reference": "fine plate (h80, 1.25 um)",
}
COLORS = {
    "coarse": "#888888",
    "dynamic": "#c0392b",
    "uniform": "#1f77b4",
    "reference": "k",
}
SERIES_COLORS = ("#e67e22", "#8e44ad", "#16a085", "#7f8c8d")


def _series(dr: dict) -> list[str]:
    """Thresholds of the further dynamic runs, as written in the deck."""
    return _words(dr["series"]) if dr.get("series") not in (None, "") else []


def _static(dr: dict) -> list[str]:
    """Refined runs whose last mesh is also run from the first step (names of such runs)."""
    return _words(dr["static"]) if dr.get("static") not in (None, "") else []


def _modes(dr: dict) -> tuple[str, ...]:
    refined = [f"dynamic_{t}" for t in _series(dr)]
    controls = [name.replace("dynamic", "static", 1) for name in _static(dr)]
    return (*RUNS, *refined, *controls)


def _spec(dr: dict, mode: str) -> tuple[float, int]:
    """Threshold and rings of a refined run.

    ``dynamic`` has those of the block; ``dynamic_<t>`` the threshold ``<t>`` and the
    rings of the block; ``dynamic_<t>L<n>`` the threshold ``<t>`` and ``<n>`` rings.
    """
    layers = int(dr.get("layers", 1))
    if "_" not in mode:
        return float(dr["threshold"]), layers
    word = mode.split("_", 1)[1]
    if "L" in word:
        threshold, rings = word.split("L", 1)
        return float(threshold), int(rings)
    return float(word), layers


def _threshold(dr: dict, mode: str) -> float:
    return _spec(dr, mode)[0]


def _label(dr: dict, name: str) -> str:
    threshold, rings = (
        _spec(dr, name) if name.startswith(("dynamic", "static")) else (0, 0)
    )
    more = f", {rings} rings" if rings != int(dr.get("layers", 1)) else ""
    if name.startswith("dynamic"):
        return f"refined during the run, threshold {threshold:g}{more}"
    if name.startswith("static"):
        return f"mesh of threshold {threshold:g}{more} from the start"
    text = dr.get(f"{name}_label") or LABELS[name]
    return " ".join(str(word) for word in text) if isinstance(text, list) else str(text)


def _color(dr: dict, name: str) -> str:
    if name.startswith("static"):
        return _color(dr, name.replace("static", "dynamic", 1))
    if name.startswith("dynamic_"):
        names = [f"dynamic_{t}" for t in _series(dr)]
        return SERIES_COLORS[names.index(name) % len(SERIES_COLORS)]
    return COLORS[name]


def _style(name: str) -> str:
    return "--" if name.startswith("static") else "-"


def read_block(path: Path) -> dict:
    from pinnacle.io.i_parser import InputParser
    from pinnacle.io.translator import Translator

    cfg = Translator().translate(InputParser().parse(path.read_text()))
    key = next(
        (k for k in cfg if k.lower().replace("_", "") == "dynamicrefinement"), None
    )
    if key is None:
        raise SystemExit(f"{path}: missing [DynamicRefinement] block")
    return cfg[key]


def stage_deck(pl: dict, dr: dict, pipe: Path) -> None:
    root = _resolve(str(dr["out_root"]), pipe)
    for mode in _modes(dr):
        folder = root / mode
        folder.mkdir(parents=True, exist_ok=True)
        text = _render(pl, pipe, folder)
        if mode == "uniform":
            box = " ".join(_words(dr["uniform_box"]))
            text = _once(
                text,
                "  verify = true\n",
                "  verify = true\n"
                "  # every element with its centroid in the box is divided 3 x 3 in the plane\n"
                f"  refine_boxes = '{box}'\n",
            )
        if mode.startswith("static"):
            # the mesh a refined run ended on, used from the first step: what refining
            # that zone gives without switching it on during the run
            source = mode.replace("static", "dynamic", 1)
            marks = root / source / "solver" / "dynamic_refinement" / "marks.npz"
            text = _once(
                text,
                "  verify = true\n",
                "  verify = true\n"
                f"  # the elements the run `{source}` had divided at its end\n"
                f"  refine_marks_file = {marks}\n",
            )
        if mode.startswith("dynamic"):
            start, end = _block(text, "Executioner")
            body = text[start:end].splitlines()[1:-1]
            wrapped = (
                "[Executioner]\n"
                "  # resolution switched on during the run (PINNACLE ADR 0078): an element whose\n"
                "  # indicator measure reaches the threshold is divided 3 x 3 in the plane, with\n"
                "  # `layers` rings of elements around it; the state is carried over and the run\n"
                "  # continues at the step it had reached\n"
                "  type        = dynamic_refinement\n"
                f"  indicator   = {dr.get('indicator', 'damage')}\n"
                f"  measure     = {dr.get('measure', 'excess')}\n"
                f"  threshold   = {_threshold(dr, mode):g}\n"
                f"  layers      = {_spec(dr, mode)[1]}\n"
                f"  check_every = {int(dr.get('check_every', 1))}\n"
                "  [./run]\n"
                + "\n".join("  " + line if line else line for line in body)
                + "\n  []\n[]\n"
            )
            text = text[:start] + wrapped + text[end:]
        refined_mesh = mode.startswith(("dynamic", "static"))
        if refined_mesh and dr.get("stop_damage") not in (None, ""):
            # the refined runs end once a node reaches this damage: past separation the
            # mechanics of a refined mesh neither converges nor gives up in useful time
            text, count = re.subn(
                r"(?m)^(\s*stop_damage\s*=\s*)\S+",
                rf"\g<1>{float(dr['stop_damage']):g}",
                text,
            )
            if count != 1:
                raise SystemExit(
                    "stop_damage: expected one such key in the rendered deck"
                )
        (folder / "pfd.i").write_text(text)
        print("wrote", folder / "pfd.i")


def _stage_run(mode: str):
    def stage(pl: dict, dr: dict, pipe: Path) -> None:
        folder = _resolve(str(dr["out_root"]), pipe) / mode
        done = folder / "solver" / "summary.json"
        if done.exists():
            print("exists, skipping run:", done)
            return
        start = time.time()
        _run(pl, folder, "pfd.i", done)
        (folder / "run_wall.txt").write_text(f"{time.time() - start:.1f}\n")

    return stage


# ---------------------------------------------------------------------- compare


def _folders(dr: dict, pipe: Path) -> dict[str, Path]:
    """Finished runs of this deck (``run_wall.txt`` is written when a run has ended)."""
    root = _resolve(str(dr["out_root"]), pipe)
    names = _modes(dr)
    out = {
        mode: root / mode for mode in names if (root / mode / "run_wall.txt").exists()
    }
    if dr.get("reference_run"):
        out["reference"] = _resolve(str(dr["reference_run"]), pipe)
    return {
        k: v for k, v in out.items() if (v / "solver" / "solver_history.csv").exists()
    }


def _stress(run: dict, pl: dict) -> np.ndarray:
    area = float(pl.get("height", 50.0)) * float(pl.get("thickness", 1.0))
    return np.asarray(run["reaction_x"], dtype=float) / area


def _segments(folder: Path) -> list[dict]:
    path = folder / "solver" / "dynamic_refinement.csv"
    if not path.exists():
        return []
    return [
        {k: float(v) for k, v in row.items()} for row in csv.DictReader(path.open())
    ]


def _displacement(path: Path, n_nodes: int) -> np.ndarray:
    """Nodal displacement of a legacy ASCII VTK file written by PINNACLE."""
    lines = path.read_text().splitlines()
    start = next(
        i for i, line in enumerate(lines) if line.startswith("VECTORS displacement")
    )
    flat = " ".join(lines[start + 1 : start + 1 + n_nodes]).split()
    return np.array(flat, dtype=float).reshape(n_nodes, 3)


def _zone_strain(path: Path, lo, hi, height: float, locate, interpolate) -> float:
    """Mean elongation of the strip lo_x <= x <= hi_x over its length, from a snapshot.

    The displacement along x is read on the two lines x = lo_x and x = hi_x (25 points over
    the height, mid thickness). Against the nominal strain of the plate it tells which share
    of the elongation the strip with the hole carries.
    """
    field = read_vtk(path)
    u = _displacement(path, field["nodes"].shape[0])
    y = np.linspace(0.02 * height, 0.98 * height, 25)
    z = float(field["nodes"][:, 2].mean())
    ends = []
    for x in (lo[0], hi[0]):
        points = np.column_stack([np.full_like(y, x), y, np.full_like(y, z)])
        location = locate(field["nodes"], field["cells"], points)
        ends.append(float(np.mean(interpolate(location, field["cells"], u[:, 0]))))
    return (ends[1] - ends[0]) / float(hi[0] - lo[0])


def stage_compare(pl: dict, dr: dict, pipe: Path) -> dict:
    from pinnacle.fem.point_location import interpolate, locate_points

    root = _resolve(str(dr["out_root"]), pipe)
    folders = _folders(dr, pipe)
    every = int(pl.get("snapshots_every", 0))
    strain_per_step = float(pl["strain"]) / int(pl["n_steps"])
    box = np.array([float(v) for v in _words(dr.get("compare_box", "35 10 65 40"))])
    lo, hi = box[:2], box[2:]
    wanted = [
        float(v) for v in _words(dr.get("compare_strains", "0.05 0.10 0.14 0.15 0.16"))
    ]
    report: dict = {"box_um": [lo.tolist(), hi.tolist()], "runs": {}, "by_strain": {}}
    series: dict[str, list[tuple[float, Path]]] = {}
    for name, folder in folders.items():
        run = history(folder / "solver" / "solver_history.csv", pl)
        stress = _stress(run, pl)
        eps = np.asarray(run["strain"])
        peak = int(np.nanargmax(stress))
        final = read_vtk(folder / "solver" / "fields.vtk")
        run.update(
            peak_stress=float(stress[peak]),
            peak_strain=float(eps[peak]),
            stress_at={
                f"{w:g}": float(np.interp(w, eps, stress))
                for w in wanted
                if w <= eps[-1]
            },
            elements=int(final["cells"].shape[0]),
            nodes=int(final["nodes"].shape[0]),
            wall_s=_wall(folder / "run_wall.txt"),
        )
        report["runs"][name] = run
        series[name] = snapshots(folder / "solver", run["strain"], every)
        height = float(pl.get("height", 50.0))
        run["zone_strain"] = [
            [e, _zone_strain(path, lo, hi, height, locate_points, interpolate)]
            for e, path in series[name]
        ]
    base = report["runs"].get("coarse", {}).get("elements")
    for name in [n for n in folders if n.startswith("dynamic")]:
        segments = _segments(folders[name])
        if not segments:
            continue
        table = [
            dict(row, strain=(row["refined_after_step"] + 1) * strain_per_step)
            if row["refined_after_step"] >= 0
            else row
            for row in segments
        ]
        report.setdefault("segments", {})[name] = table
        run = report["runs"][name]
        run["threshold"] = _threshold(dr, name)
        run["refinements"] = len(segments) - 1
        run["first_refinement_strain"] = (
            table[0].get("strain") if len(segments) > 1 else None
        )
        if base:
            run["divided_fraction"] = segments[-1]["divided_elements"] / base
    rows = []
    for target in ("uniform", "reference"):
        if target not in series:
            continue
        cache: dict[Path, dict] = {}
        for name in folders:
            if name == target:
                continue
            for eps, path in series[name]:
                match = [
                    p
                    for e, p in series[target]
                    if abs(e - eps) < 0.25 * strain_per_step
                ]
                if not match:
                    continue
                ref = cache.setdefault(match[0], read_vtk(match[0]))
                diff = box_difference(
                    read_vtk(path), ref, (lo, hi), locate_points, interpolate
                )
                row = {"run": name, "against": target, "strain": eps, **diff}
                rows.append(row)
                report["by_strain"].setdefault(f"{name}_vs_{target}", []).append(row)
    if rows:
        with (root / "compare_by_strain.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    (root / "compare.json").write_text(json.dumps(report, indent=1))
    for name, run in report["runs"].items():
        fracture = run["fracture_strain"]
        print(
            f"{name:10s} elements {run['elements']:5d}  d >= threshold at "
            f"{'none' if fracture is None else f'{100 * fracture:.2f} %'}  peak "
            f"{run['peak_stress']:.1f} MPa at {100 * run['peak_strain']:.2f} %  end "
            f"{100 * run['end_strain']:.2f} %  wall {run['wall_s']}"
        )
    for name, run in report["runs"].items():
        zone = np.array(run["zone_strain"])
        if zone.size:
            picks = [
                zone[np.argmin(np.abs(zone[:, 0] - w))]
                for w in wanted
                if w <= zone[-1, 0]
            ]
            print(
                f"{name:10s} strain of the zone at",
                " ".join(f"{100 * e:.2f}%:{100 * z:.2f}%" for e, z in picks),
            )
    for key, table in report["by_strain"].items():
        picks = [min(table, key=lambda r: abs(r["strain"] - w)) for w in wanted]
        print(
            key,
            " ".join(
                f"{100 * r['strain']:.2f}%:{100 * r['damage_rel_l2']:.1f}"
                for r in picks
            ),
        )
    return report


# ---------------------------------------------------------------------- figure


def _faces(field: dict) -> np.ndarray:
    """The lower face of every hexahedron as a polygon in the plane, ``(n, 4, 2)``."""
    nodes, cells = field["nodes"], field["cells"]
    out = np.zeros((cells.shape[0], 4, 2))
    for i, cell in enumerate(cells):
        low = cell[np.argsort(nodes[cell, 2], kind="stable")[:4]]
        xy = nodes[low, :2]
        center = xy.mean(axis=0)
        order = np.argsort(np.arctan2(xy[:, 1] - center[1], xy[:, 0] - center[0]))
        out[i] = xy[order]
        field.setdefault("_low", []).append(low[order])
    return out


def _draw(ax, field: dict, title: str, edges: float = 0.15):
    from matplotlib.collections import PolyCollection

    polygons = _faces(field)
    low = np.array(field["_low"][-polygons.shape[0] :])
    values = field["damage"][low].mean(axis=1)
    collection = PolyCollection(
        polygons, array=values, cmap="magma_r", edgecolors="k", linewidths=edges
    )
    collection.set_clim(0.0, 1.0)
    ax.add_collection(collection)
    ax.set_xlim(polygons[..., 0].min(), polygons[..., 0].max())
    ax.set_ylim(polygons[..., 1].min(), polygons[..., 1].max())
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=8)
    ax.set_xticks([])
    ax.set_yticks([])
    return collection


def stage_figure(pl: dict, dr: dict, pipe: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    root = _resolve(str(dr["out_root"]), pipe)
    report = json.loads((root / "compare.json").read_text())
    folders = _folders(dr, pipe)
    refined = ["dynamic", *(f"dynamic_{t}" for t in _series(dr))]
    order = ["coarse"]
    for name in refined:
        order += [name, name.replace("dynamic", "static", 1)]
    order += ["uniform", "reference"]
    names = [n for n in order if n in folders]
    every = int(pl.get("snapshots_every", 0))
    threshold = float(pl.get("damage_threshold", 0.8))
    series = {
        n: snapshots(folders[n] / "solver", report["runs"][n]["strain"], every)
        for n in names
    }
    shared = sorted(
        e
        for e, _ in series[names[0]]
        if all(any(abs(e - x) < 1e-9 for x, _ in series[n]) for n in names)
    )
    first = min(
        (report["runs"][n]["fracture_strain"] or report["runs"][n]["end_strain"])
        for n in names
    )
    before = [e for e in shared if e < first - 1e-9]
    pick = float(dr.get("figure_strain", before[-1] if before else shared[-1]))
    pick = min(shared, key=lambda e: abs(e - pick))

    def at(name: str, strain: float) -> Path:
        return min(series[name], key=lambda item: abs(item[0] - strain))[1]

    fig = plt.figure(figsize=(max(3.4 * len(names), 15.0), 11.0))
    grid = fig.add_gridspec(
        4, len(names), height_ratios=[1.0, 1.0, 1.0, 2.1], hspace=0.22, wspace=0.06
    )
    last = None
    for col, name in enumerate(names):
        run = report["runs"][name]
        rows = [
            (at(name, pick), f"{_label(dr, name)}\n{100 * pick:.2f} % strain"),
            (at(name, shared[-1]), f"{100 * shared[-1]:.2f} % strain (last shared)"),
            (
                folders[name] / "solver" / "fields.vtk",
                f"end of the run, {100 * run['end_strain']:.2f} %",
            ),
        ]
        for row, (path, title) in enumerate(rows):
            field = read_vtk(path)
            fine = field["cells"].shape[0] > 1500
            last = _draw(
                fig.add_subplot(grid[row, col]), field, title, 0.05 if fine else 0.15
            )
    field_axes = list(fig.axes)
    fig.colorbar(
        last,
        ax=field_axes,
        location="right",
        fraction=0.012,
        pad=0.01,
        label="damage d",
    )
    lower = grid[3, :].subgridspec(1, 4, wspace=0.6)
    ax = fig.add_subplot(lower[0])
    for name in names:
        run = report["runs"][name]
        ax.plot(
            100 * np.array(run["strain"]),
            _stress(run, pl),
            _style(name),
            color=_color(dr, name),
            label=_label(dr, name),
        )
    ax.set_xlabel("nominal strain (%)")
    ax.set_ylabel("nominal stress (MPa)")
    ax.legend(fontsize=6.5)
    ax = fig.add_subplot(lower[1])
    for name in names:
        run = report["runs"][name]
        ax.plot(
            100 * np.array(run["strain"]),
            run["max_damage"],
            _style(name),
            color=_color(dr, name),
        )
    ax.axhline(threshold, color="k", lw=0.5, ls=":")
    ax.set_xlabel("nominal strain (%)")
    ax.set_ylabel("largest nodal damage")
    twin = ax.twinx()
    for name, table in report.get("segments", {}).items():
        segs = [s for s in table if s["refined_after_step"] >= 0]
        if segs:
            twin.step(
                [100 * s["strain"] for s in segs]
                + [100 * report["runs"][name]["end_strain"]],
                [s["elements_after"] for s in segs] + [segs[-1]["elements_after"]],
                where="post",
                color=_color(dr, name),
                lw=0.8,
                ls=":",
            )
    twin.set_ylabel("elements of the runs refined on the way (dotted)", fontsize=7)
    ax = fig.add_subplot(lower[2])
    for key, table in report["by_strain"].items():
        name, target = key.split("_vs_")
        if target != ("uniform" if "uniform" in names else "reference") or not table:
            continue
        ax.plot(
            [100 * r["strain"] for r in table],
            [100 * r["damage_rel_l2"] for r in table],
            _style(name),
            color=_color(dr, name),
            label=_label(dr, name),
        )
    ax.set_yscale("log")
    ax.set_xlabel("nominal strain (%)")
    reference_name = "all elements divided" if "uniform" in names else "the fine plate"
    ax.set_ylabel(f"damage in the zone against {reference_name} (%)", fontsize=8)
    ax = fig.add_subplot(lower[3])
    for name in names:
        zone = np.array(report["runs"][name].get("zone_strain", []))
        if zone.size:
            ax.plot(
                100 * zone[:, 0],
                zone[:, 1] / zone[:, 0],
                _style(name),
                color=_color(dr, name),
            )
    ax.set_xlabel("nominal strain (%)")
    box = report["box_um"]
    ax.set_ylabel(
        f"strain of the strip {box[0][0]:g} < x < {box[1][0]:g} um / nominal strain",
        fontsize=8,
    )
    out = pfd_plate.STUDY_ROOT / "figures" / "pfd" / f"{root.name}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("wrote", out)
    shown = str(dr.get("animation_run", "dynamic"))
    if shown in folders:
        _animation(pl, dr, pipe, report, shown, folders[shown], series[shown], root)


def _animation(pl, dr, pipe, report, name, folder, frames, root) -> None:
    """A refined run: damage with the mesh of the time, and the stress-strain curve."""
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, PillowWriter
    from matplotlib.collections import LineCollection
    from pinnacle.mesh.refinement import refine_elements
    from pinnacle.system.problem import build_mesh

    marks_path = folder / "solver" / "dynamic_refinement" / "marks.npz"
    meshes: list[
        tuple[int, np.ndarray]
    ] = []  # (first step with this mesh, edge segments)

    def edges(mesh) -> np.ndarray:
        nodes = np.asarray(mesh.nodes)
        low = np.array(
            [c[np.argsort(nodes[c, 2], kind="stable")[:4]] for c in mesh.connectivity]
        )
        xy = nodes[low, :2]
        center = xy.mean(axis=1, keepdims=True)
        angle = np.arctan2(xy[..., 1] - center[..., 1], xy[..., 0] - center[..., 0])
        xy = np.take_along_axis(xy, np.argsort(angle, axis=1)[..., None], axis=1)
        return np.concatenate(
            [np.stack([xy[:, i], xy[:, (i + 1) % 4]], axis=1) for i in range(4)]
        )

    base = build_mesh(
        {
            "mesh": {
                "type": "file",
                "path": str(_resolve(str(pl["mesh"]), pipe)),
                "format": "exodus",
            }
        }
    )
    meshes.append((0, edges(base)))
    if marks_path.exists():
        with np.load(marks_path) as archive:
            for k, step in enumerate(archive["steps"]):
                refined, _ = refine_elements(base, archive[f"elements_{k}"])
                meshes.append((int(step) + 1, edges(refined)))
    run = report["runs"][name]
    strain_per_step = float(pl["strain"]) / int(pl["n_steps"])
    fig, (ax, curve) = plt.subplots(1, 2, figsize=(11.5, 4.2), width_ratios=[1.6, 1.0])
    stress = _stress(run, pl)
    eps = 100 * np.array(run["strain"])
    curve.plot(eps, stress, color=_color(dr, name), label=_label(dr, name))
    for other_name in ("coarse", "uniform", "reference"):
        if other_name in report["runs"]:
            other = report["runs"][other_name]
            curve.plot(
                100 * np.array(other["strain"]),
                _stress(other, pl),
                color=COLORS[other_name],
                lw=0.8,
                label=_label(dr, other_name),
            )
    curve.legend(fontsize=7)
    curve.set_xlabel("nominal strain (%)")
    curve.set_ylabel("nominal stress (MPa)")
    marker = curve.plot([eps[0]], [stress[0]], "o", color=_color(dr, name))[0]

    def frame(i: int):
        strain, path = frames[i]
        ax.clear()
        _draw(ax, read_vtk(path), "", edges=0.0)
        step = round(strain / strain_per_step) - 1
        current = [segments for first, segments in meshes if first <= step][-1]
        ax.add_collection(LineCollection(current, colors="k", linewidths=0.15))
        ax.set_title(
            f"{_label(dr, name)}: {100 * strain:.2f} % strain, {len(current) // 4} elements",
            fontsize=9,
        )
        k = int(np.argmin(np.abs(eps - 100 * strain)))
        marker.set_data([eps[k]], [stress[k]])
        return []

    out = pfd_plate.STUDY_ROOT / "figures" / "pfd" / f"{root.name}.gif"
    FuncAnimation(fig, frame, frames=len(frames)).save(
        out, writer=PillowWriter(fps=6), dpi=110
    )
    plt.close(fig)
    print("wrote", out)


STAGES = {
    "deck": stage_deck,
    "coarse": _stage_run("coarse"),
    "dynamic": _stage_run("dynamic"),
    "uniform": _stage_run("uniform"),
    "compare": stage_compare,
    "figure": stage_figure,
}


def _stage(name: str):
    if name.startswith("series:"):
        return _stage_run(f"dynamic_{name.split(':', 1)[1]}")
    if name.startswith("static:"):
        return _stage_run(name.split(":", 1)[1].replace("dynamic", "static", 1))
    return STAGES[name]


def main(argv: list[str]) -> int:
    if len(argv) < 3 or any(
        s not in STAGES and not s.startswith(("series:", "static:")) for s in argv[2:]
    ):
        print(__doc__)
        return 2
    pipe = Path(argv[1]).resolve()
    pl, dr = read_pipeline(pipe), read_block(pipe)
    for stage in argv[2:]:
        _stage(stage)(pl, dr, pipe)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
