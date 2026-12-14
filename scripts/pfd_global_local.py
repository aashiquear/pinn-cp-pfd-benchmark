#!/usr/bin/env python3
"""Global-local verification on the Part II perforated plate (docs/17 section 5, M1-M2).

A coarse run of the whole plate (the global run) and a fine patch around the hole (the
local run), both the crystal-plasticity + phase-field damage case of Part II, coupled
with the PINNACLE transfer of Phases 56-57:

* one-way: the displacement of the global run is recorded at every accepted step and
  prescribed on the four in-plane faces of the patch;
* two-way: in addition the global nodes inside ``inner_box`` follow the patch, and the
  two runs are repeated until the patch displacement no longer changes (alternating
  Schwarz iteration over the whole history, executioner ``schwarz_alternating``);
* reference: the whole plate on the mesh of the patch's cell size.

The pipeline deck holds the ``[Plate]`` block of ``scripts/pfd_plate.py`` (the global
run) and one more block:

  [GlobalLocal]
    out_root       = ../../../../results/pfd_study/cp/bunge/global_local_h20_h80
    reference_mesh = ../../../../results/pfd_study/mesh/h80_hole5/mesh.e
    # the patch, form A: the elements of the reference mesh with their centroid in a box
    # (PINNACLE `[Mesh] keep_box`); the cut faces follow the global run
    patch_box      = '30 5 -1 70 45 2'   # um, x_min y_min z_min x_max y_max z_max
    # the patch, form B (instead of patch_box): a mesh of its own, built at the origin
    # patch_mesh   = ../../../../results/pfd_study/mesh/patch40_h80_hole5/mesh.e
    # patch_origin = '30 5 0'            # um, plate coordinates of the patch mesh origin
    inner_box      = '40 15 -1 60 35 2'  # um: the global nodes inside follow the patch (two-way)
    tolerance      = 1.0e-3              # two-way: relative change of the patch series
    max_iterations = 6                   # two-way: passes at most
    acceleration   = aitken              # two-way: none | aitken
    margin         = 5.0                 # um, band at the patch faces left out of the comparison
    patch_damage_set = none              # node set of the patch with d = 0 (none: natural)
  []

Every deck is rendered from the Part II template by ``pfd_plate.stage_deck`` and then
changed here as text; nothing is edited by hand. In form A the patch deck keeps the
conditions of the plate (they act only where the patch reaches the plate's faces) and
adds one on the node set `cut`; in form B the four in-plane faces of the patch mesh
follow the global run. The decks of one mode share a folder,
because the paths of the archives are relative to the working directory:

  <out_root>/oneway/global.i, patch.i      -> global/, patch/, global_u.npz
  <out_root>/twoway/global.i, patch.i      -> global/, patch/, global_u.npz, patch_u.npz
  <out_root>/reference/pfd.i               -> solver/        (the Part II layout)

Stages:
  deck       write the decks of the three modes;
  oneway     run global.i, then patch.i, in <out_root>/oneway;
  twoway     run global.i in <out_root>/twoway (it runs the patch itself);
  reference  run the reference plate (``pfd_plate.stage_run``);
  compare    <out_root>/compare.json and compare.csv: for each run, the nominal strain at
             which a node first reaches ``damage_threshold`` and the damage history; for
             the patch runs and the global run, the damage at the end of the path against
             the reference, interpolated at the patch nodes away from the patch faces by
             ``margin`` (relative L2 difference, largest difference, damage maximum);
             the wall time of each run; the passes of the two-way run (change of the
             patch displacement, wall time of the two runs per pass).
             With field snapshots (``snapshots_every`` of ``[Plate]``) the same
             difference at every strain at which a run and the reference both hold a
             snapshot: compare_by_strain.csv (the runs end at different strains, so the
             end states are not at equal strain). ``compare_strains`` of
             ``[GlobalLocal]`` names the strains printed.
  figure     figures/pfd/<out_root name>.png from compare.json and the field files:
             damage fields at equal strain (``figure_strain``; default the last
             snapshot before any run reaches the threshold), at the last strain all
             runs share and at the end of each run; stress-strain curve, largest
             damage and the difference to the reference against strain (matplotlib).

A stage that finds ``summary.json`` of its run skips the run. Each run writes
``run_<deck>.log`` and ``run_<deck>_exit.txt`` (exit status, wall seconds) beside its deck.

Usage: pfd_global_local.py PIPELINE.i deck|oneway|twoway|reference|compare|figure ...
"""

from __future__ import annotations

import csv
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pfd_plate
from pfd_plate import _resolve, read_pipeline

FIELDS = ("gx", "gy", "gz")
BACK = ("lx", "ly", "lz")


def read_block(path: Path) -> dict:
    from pinnacle.io.i_parser import InputParser
    from pinnacle.io.translator import Translator

    cfg = Translator().translate(InputParser().parse(path.read_text()))
    key = next((k for k in cfg if k.lower().replace("_", "") == "globallocal"), None)
    if key is None:
        raise SystemExit(f"{path}: missing [GlobalLocal] block")
    return cfg[key]


def _words(value) -> list[str]:
    return (
        [str(v) for v in value]
        if isinstance(value, (list, tuple))
        else str(value).split()
    )


def _once(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise SystemExit(
            f"deck text {old!r} found {text.count(old)} times, expected once"
        )
    return text.replace(old, new)


def _block(text: str, name: str) -> tuple[int, int]:
    """Span of the top-level block ``[name] ... []`` in a deck."""
    match = re.search(rf"^\[{name}\]\n.*?^\[\]\n", text, flags=re.DOTALL | re.MULTILINE)
    if match is None:
        raise SystemExit(f"deck has no [{name}] block")
    return match.span()


def _functions(names: tuple[str, ...], archive: str) -> str:
    return "".join(
        f"  [./{name}]\n    # component {i} of the displacement stored in {archive}\n"
        f"    kind      = field_series\n    file      = {archive}\n    component = {i}\n  []\n"
        for i, name in enumerate(names)
    )


def _recorder(archive: str) -> str:
    return (
        "[Utilities]\n  [./record]\n    # the displacement at every accepted load step, with the mesh\n"
        f"    kind     = field_series_recorder\n    variable = u\n    file     = {archive}\n  []\n[]\n"
    )


def _render(pl: dict, pipe: Path, folder: Path, **changes) -> str:
    """The Part II deck of ``pl`` with ``changes``, rendered for the folder ``folder``."""
    case = dict(pl, out_dir=str(folder), checkpoint_every=0, **changes)
    if str(case.get("predictor", "none")).lower() != "none":
        raise SystemExit("global-local decks: predictor = none only (the FE route)")
    pfd_plate.stage_deck(case, pipe)
    text = (folder / "pfd.i").read_text()
    (folder / "pfd.i").unlink()
    (folder / "case.json").unlink()
    return text


def global_deck(pl: dict, gl: dict, pipe: Path, folder: Path, two_way: bool) -> None:
    text = _render(pl, pipe, folder)
    text = _once(text, "output_dir = solver\n", "output_dir = global\n")
    text = _once(text, "[Output]\n", _recorder("global_u.npz") + "[Output]\n")
    if two_way:
        box = " ".join(_words(gl["inner_box"]))
        text = _once(
            text,
            "  verify = true\n",
            "  verify = true\n"
            "  # two-way coupling: the nodes inside this box follow the patch\n"
            f"  node_set_boxes = 'inner {box}'\n",
        )
        text = _once(
            text, "[Functions]\n", "[Functions]\n" + _functions(BACK, "patch_u.npz")
        )
        start, end = _block(text, "BCs")
        feedback = (
            "  [./inner]\n    # displacement of the patch on the global nodes inside the box\n"
            "    variable        = u\n    kind            = dirichlet\n    node_set        = inner\n"
            "    components      = [0, 1, 2]\n"
            f"    value_functions = '{' '.join(BACK)}'\n  []\n"
        )
        text = text[: end - 3] + feedback + text[end - 3 :]
        start, end = _block(text, "Executioner")
        body = text[start:end].splitlines()[1:-1]
        wrapped = (
            "[Executioner]\n"
            "  # alternating Schwarz iteration over the whole history (PINNACLE Phase 57):\n"
            "  # this run and the patch are repeated until the patch displacement settles\n"
            "  type           = schwarz_alternating\n"
            "  local_deck     = patch.i\n"
            "  feedback_bcs   = 'inner'\n"
            f"  tolerance      = {float(gl.get('tolerance', 1.0e-3)):g}\n"
            f"  max_iterations = {int(gl.get('max_iterations', 6))}\n"
            f"  acceleration   = {gl.get('acceleration', 'aitken')}\n"
            "  [./global]\n"
            + "\n".join("  " + line if line else line for line in body)
            + "\n  []\n[]\n"
        )
        text = text[:start] + wrapped + text[end:]
    (folder / "global.i").write_text(text)


def patch_deck(pl: dict, gl: dict, pipe: Path, folder: Path, two_way: bool) -> None:
    cut = bool(gl.get("patch_box"))
    mesh = gl["reference_mesh"] if cut else gl["patch_mesh"]
    text = _render(
        pl,
        pipe,
        folder,
        mesh=str(_resolve(str(mesh), pipe)),
        points=str(_resolve(str(pl["points"]), pipe)),
        damage_set=str(gl.get("patch_damage_set", "none")),
        # the reaction of a patch is not a result; the set must not be empty, and the
        # plate's loaded face has no node in a patch cut out of the interior
        **({"reaction_set": "cut"} if cut else {}),
    )
    text = _once(text, "output_dir = solver\n", "output_dir = patch\n")
    text = _once(
        text, "[Functions]\n", "[Functions]\n" + _functions(FIELDS, "global_u.npz")
    )
    follow = (
        "    variable        = u\n    kind            = dirichlet\n    node_set        = {}\n"
        "    components      = [0, 1, 2]\n"
        f"    value_functions = '{' '.join(FIELDS)}'\n  []\n"
    )
    start, end = _block(text, "BCs")
    if cut:
        box = " ".join(_words(gl["patch_box"]))
        text_mesh = (
            "  verify = true\n"
            "  # the patch: the elements of this mesh with their centroid in the box; the nodes\n"
            "  # on the cut faces form the node set `cut`\n"
            f"  keep_box = '{box}'\n"
        )
        # the conditions of the plate stay (empty sets where the patch does not reach the
        # plate's faces); the cut faces follow the global run
        bcs = (
            text[start : end - 3]
            + "  [./cut]\n    # displacement of the global run on the cut faces (all three\n"
            "    # components, interpolated in its elements and linearly in time)\n"
            + follow.format("cut")
            + "[]\n"
        )
    else:
        origin = " ".join(_words(gl["patch_origin"]))
        text_mesh = (
            "  verify = true\n"
            "  # the patch mesh is built at the origin; this puts it in plate coordinates\n"
            f"  translate = '{origin}'\n"
        )
        faces = "".join(
            f"  [./face_{label}]\n" + follow.format(node_set)
            for label, node_set in (
                ("x0", "x-"),
                ("x1", "x+"),
                ("y0", "y-"),
                ("y1", "y+"),
            )
        )
        bcs = (
            "[BCs]\n"
            "  # the four in-plane faces follow the displacement of the global run (all three\n"
            "  # components, interpolated in its elements and linearly in time); the load of\n"
            "  # the plate reaches the patch through these faces only\n"
            + faces
            + "  [./z_back]\n"
            "    variable   = u\n    kind       = dirichlet\n    node_set   = z-\n"
            "    components = [2]\n    values     = [0.0]\n  []\n[]\n"
        )
    text = text[:start] + bcs + text[end:]
    text = _once(text, "  verify = true\n", text_mesh)
    if two_way:
        text = _once(text, "[Output]\n", _recorder("patch_u.npz") + "[Output]\n")
    (folder / "patch.i").write_text(text)


def stage_deck(pl: dict, gl: dict, pipe: Path) -> None:
    root = _resolve(str(gl["out_root"]), pipe)
    for mode in ("oneway", "twoway"):
        folder = root / mode
        folder.mkdir(parents=True, exist_ok=True)
        global_deck(pl, gl, pipe, folder, mode == "twoway")
        patch_deck(pl, gl, pipe, folder, mode == "twoway")
        print("wrote", folder / "global.i", "and patch.i")
    pfd_plate.stage_deck(_reference(pl, gl, pipe), pipe)


def _reference(pl: dict, gl: dict, pipe: Path) -> dict:
    root = _resolve(str(gl["out_root"]), pipe)
    return dict(
        pl,
        out_dir=str(root / "reference"),
        mesh=str(_resolve(str(gl["reference_mesh"]), pipe)),
        points=str(_resolve(str(pl["points"]), pipe)),
        checkpoint_every=0,
    )


def _run(pl: dict, folder: Path, deck: str, done: Path) -> None:
    if done.exists():
        print("exists, skipping run:", done)
        return
    threads = str(int(pl.get("threads", 2)))
    env = dict(
        os.environ,
        OMP_NUM_THREADS=threads,
        MKL_NUM_THREADS=threads,
        PYTHONFAULTHANDLER="1",
    )
    cmd, limit = pfd_plate._capped(
        [pfd_plate.PINNACLE, "run", deck], float(pl.get("memory_cap_gb", 16))
    )
    start = time.time()
    with (folder / f"run_{Path(deck).stem}.log").open("w") as log:
        rc = subprocess.run(
            cmd,
            check=False,
            cwd=folder,
            stdout=log,
            stderr=subprocess.STDOUT,
            env=env,
            preexec_fn=limit,
        ).returncode
    wall = time.time() - start
    (folder / f"run_{Path(deck).stem}_exit.txt").write_text(f"{rc}\n{wall:.1f}\n")
    print(f"pinnacle run {deck}: exit {rc}, {wall:.0f} s -> {folder}")
    if rc != 0:
        raise SystemExit(f"{folder / deck} failed, see run_{Path(deck).stem}.log")


def stage_oneway(pl: dict, gl: dict, pipe: Path) -> None:
    folder = _resolve(str(gl["out_root"]), pipe) / "oneway"
    _run(pl, folder, "global.i", folder / "global" / "summary.json")
    _run(pl, folder, "patch.i", folder / "patch" / "summary.json")


def stage_twoway(pl: dict, gl: dict, pipe: Path) -> None:
    folder = _resolve(str(gl["out_root"]), pipe) / "twoway"
    _run(pl, folder, "global.i", folder / "global" / "summary.json")


def stage_reference(pl: dict, gl: dict, pipe: Path) -> None:
    ref = _reference(pl, gl, pipe)
    start = time.time()
    fresh = not (Path(ref["out_dir"]) / "solver" / "summary.json").exists()
    pfd_plate.stage_run(ref, pipe)
    if fresh:
        (Path(ref["out_dir"]) / "run_wall.txt").write_text(
            f"{time.time() - start:.1f}\n"
        )


# ---------------------------------------------------------------------- compare
def read_vtk(path: Path) -> dict[str, np.ndarray]:
    """Nodes, cells and the nodal damage of a legacy ASCII VTK file written by PINNACLE."""
    lines = path.read_text().splitlines()
    out: dict[str, np.ndarray] = {}
    for i, line in enumerate(lines):
        parts = line.split()
        if parts[:1] == ["POINTS"]:
            n = int(parts[1])
            out["nodes"] = np.array(
                " ".join(lines[i + 1 : i + 1 + n]).split(), dtype=float
            ).reshape(n, 3)
        elif parts[:1] == ["CELLS"]:
            n = int(parts[1])
            rows = np.array(
                [row.split() for row in lines[i + 1 : i + 1 + n]], dtype=np.int64
            )
            out["cells"] = rows[:, 1:]
        elif parts[:2] == ["SCALARS", "damage"] and "nodes" in out:
            n = out["nodes"].shape[0]
            out["damage"] = np.array(
                " ".join(lines[i + 2 : i + 2 + n]).split(), dtype=float
            )[:n]
    missing = {"nodes", "cells", "damage"} - set(out)
    if missing:
        raise SystemExit(f"{path}: no {sorted(missing)}")
    return out


def history(path: Path, pl: dict) -> dict:
    """Damage history of a run and the strain at which a node first reaches the threshold."""
    rows = [
        r
        for r in csv.DictReader(path.open())
        if r.get("max_damage") not in (None, "", "nan")
    ]
    rows = [r for r in rows if r.get("time") not in (None, "", "nan")]
    strain, t_end = float(pl.get("strain", 0.2)), float(pl.get("t_end", 200.0))
    threshold = float(pl.get("damage_threshold", 0.8))
    # The load factor is the fraction of the path in every mechanics executioner; the
    # time column is the pseudo-time of the load step in a rate-independent (J2) run.
    if all(r.get("load_factor") not in (None, "", "nan") for r in rows):
        eps = np.array([float(r["load_factor"]) for r in rows]) * strain
    else:
        eps = np.array([float(r["time"]) for r in rows]) / t_end * strain
    damage = np.array([float(r["max_damage"]) for r in rows])
    order = np.argsort(eps, kind="stable")
    eps, damage = eps[order], damage[order]
    reaction = np.array([float(r.get("reaction_x") or "nan") for r in rows])[order]
    above = np.nonzero(damage >= threshold)[0]
    return {
        "strain": eps.tolist(),
        "max_damage": damage.tolist(),
        "reaction_x": reaction.tolist(),
        "fracture_strain": float(eps[above[0]]) if above.size else None,
        "end_strain": float(eps[-1]) if eps.size else None,
        "end_max_damage": float(damage[-1]) if damage.size else None,
        "steps": int(eps.size),
    }


def snapshots(
    folder: Path, strains: list[float], every: int
) -> list[tuple[float, Path]]:
    """Nominal strain and file of every field snapshot of a run.

    With ``snapshots_every = n`` the executioner writes ``fields_stepNNNN.vtk`` after
    every n-th accepted step, so file ``i`` belongs to row ``(i + 1) n - 1`` of the
    step history (checked on the one-way global run: the largest nodal damage of the
    file equals ``max_damage`` of that row).
    """
    if every <= 0:
        return []
    files = sorted(folder.glob("fields_step*.vtk"))
    rows = [(i + 1) * every - 1 for i in range(len(files))]
    return [(strains[k], f) for k, f in zip(rows, files) if k < len(strains)]


def box_difference(field: dict, ref: dict, box, locate, interpolate) -> dict:
    """Damage of a run against the reference at the run's nodes inside ``box``."""
    xy = field["nodes"][:, :2]
    inside = np.all((xy >= box[0] - 1e-9) & (xy <= box[1] + 1e-9), axis=1)
    location = locate(ref["nodes"], ref["cells"], field["nodes"][inside])
    target = interpolate(location, ref["cells"], ref["damage"])
    diff = field["damage"][inside] - target
    return {
        "nodes_compared": int(inside.sum()),
        "damage_rel_l2": float(
            np.linalg.norm(diff) / max(np.linalg.norm(target), 1e-300)
        ),
        "damage_max_abs": float(np.abs(diff).max()),
        "box_max_damage": float(field["damage"][inside].max()),
        "reference_box_max_damage": float(target.max()),
    }


def _wall(path: Path) -> float | None:
    if not path.exists():
        return None
    return float(path.read_text().split()[-1])


def stage_compare(pl: dict, gl: dict, pipe: Path) -> dict:
    from pinnacle.fem.point_location import interpolate, locate_points

    root = _resolve(str(gl["out_root"]), pipe)
    runs = {
        "reference": root / "reference" / "solver",
        "global": root / "oneway" / "global",
        "patch_oneway": root / "oneway" / "patch",
        "global_twoway": root / "twoway" / "global",
        "patch_twoway": root / "twoway" / "patch",
    }
    walls = {
        "reference": _wall(root / "reference" / "run_wall.txt"),
        "global": _wall(root / "oneway" / "run_global_exit.txt"),
        "patch_oneway": _wall(root / "oneway" / "run_patch_exit.txt"),
        "global_twoway": _wall(
            root / "twoway" / "run_global_exit.txt"
        ),  # both runs, all passes
        "patch_twoway": None,
    }
    if not (runs["reference"] / "fields.vtk").exists():
        raise SystemExit("compare: the reference run is missing")
    ref = read_vtk(runs["reference"] / "fields.vtk")
    margin = float(gl.get("margin", 5.0))
    report: dict = {"pipeline": str(pipe), "margin_um": margin, "runs": {}}
    box = None
    for name, folder in runs.items():
        # the patch of the two-way mode is finished when the iteration is (its global run)
        done = (
            runs["global_twoway"] if name == "patch_twoway" else folder
        ) / "summary.json"
        if not done.exists() or not (folder / "summary.json").exists():
            print("compare: no finished run", name)
            continue
        entry = history(folder / "solver_history.csv", pl)
        entry["wall_s"] = walls[name]
        field = read_vtk(folder / "fields.vtk")
        if name.startswith("patch") and box is None:
            lo, hi = field["nodes"].min(axis=0), field["nodes"].max(axis=0)
            box = (lo[:2] + margin, hi[:2] - margin)
        entry["field_max_damage"] = float(field["damage"].max())
        report["runs"][name] = entry
        report["runs"][name]["_field"] = field  # removed before writing
    if box is None:
        raise SystemExit("compare: no finished patch run")
    report["box_um"] = [box[0].tolist(), box[1].tolist()]
    for name, entry in report["runs"].items():
        field = entry.pop("_field")
        entry.update(box_difference(field, ref, box, locate_points, interpolate))
    # The runs end at different strains (a run stops when its mechanics fails after the
    # crack), so the end states are not at equal strain. With field snapshots the same
    # comparison is made at every strain at which the run and the reference both hold a
    # snapshot.
    every = int(float(pl.get("snapshots_every", 0)))
    series = {
        name: snapshots(runs[name], entry["strain"], every)
        for name, entry in report["runs"].items()
    }
    by_strain: dict[str, list[dict]] = {}
    if series.get("reference"):
        reference_fields: dict[float, dict] = {}
        for name, frames in series.items():
            if name == "reference":
                continue
            rows = []
            for strain, path in frames:
                match = [f for s, f in series["reference"] if abs(s - strain) < 1e-9]
                if not match:
                    continue
                if strain not in reference_fields:
                    reference_fields[strain] = read_vtk(match[0])
                row = {"strain": strain, "file": path.name}
                row.update(
                    box_difference(
                        read_vtk(path),
                        reference_fields[strain],
                        box,
                        locate_points,
                        interpolate,
                    )
                )
                rows.append(row)
            by_strain[name] = rows
            report["runs"][name]["last_common_strain"] = (
                rows[-1]["strain"] if rows else None
            )
    report["by_strain"] = by_strain
    report["snapshot_strains"] = {
        name: [s for s, _ in frames] for name, frames in series.items()
    }
    passes = root / "twoway" / "global" / "schwarz_alternating.csv"
    if passes.exists():
        rows = list(csv.DictReader(passes.open()))
        report["schwarz_iterations"] = len(rows)
        report["schwarz_converged"] = bool(rows) and rows[-1]["converged"] == "True"
        report["schwarz_changes"] = [float(r["feedback_change"]) for r in rows]
        report["schwarz_time_s"] = [
            [float(r["global_time_s"]), float(r["local_time_s"])] for r in rows
        ]
    (root / "compare.json").write_text(json.dumps(report, indent=1))
    keys = (
        "fracture_strain",
        "end_strain",
        "end_max_damage",
        "box_max_damage",
        "reference_box_max_damage",
        "damage_rel_l2",
        "damage_max_abs",
        "nodes_compared",
        "steps",
        "wall_s",
    )
    with (root / "compare.csv").open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(("run", *keys))
        for name, entry in report["runs"].items():
            writer.writerow((name, *(entry.get(k) for k in keys)))
    print((root / "compare.csv").read_text())
    if by_strain:
        wanted = [float(v) for v in _words(gl.get("compare_strains", ""))]
        columns = (
            "damage_rel_l2",
            "damage_max_abs",
            "box_max_damage",
            "reference_box_max_damage",
            "nodes_compared",
        )
        with (root / "compare_by_strain.csv").open("w", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(("run", "strain", *columns))
            for name, rows in by_strain.items():
                for row in rows:
                    writer.writerow((name, row["strain"], *(row[k] for k in columns)))
        print(
            "equal strain (nearest snapshot to each of compare_strains, and the last common one):"
        )
        for name, rows in by_strain.items():
            if not rows:
                continue
            strains = np.array([row["strain"] for row in rows])
            picks = sorted(
                {int(np.argmin(np.abs(strains - w))) for w in wanted} | {len(rows) - 1}
            )
            for k in picks:
                row = rows[k]
                print(
                    f"  {name:14s} strain {row['strain']:.5f}  rel L2 {row['damage_rel_l2']:.4f}  "
                    f"max abs {row['damage_max_abs']:.4f}  box max {row['box_max_damage']:.4f}  "
                    f"reference {row['reference_box_max_damage']:.4f}"
                )
    return report


def stage_figure(pl: dict, gl: dict, pipe: Path) -> None:
    """Damage fields at equal strain and at the end of each run, with the curves.

    Rows of field panels: the strain nearest to ``figure_strain`` (default: the last
    snapshot before any run reaches ``damage_threshold``), the last strain all runs
    share, and the end of each run (its own strain, in the panel title). Right column:
    stress-strain curve of the runs of the whole plate, largest nodal damage against
    strain, and the difference to the reference against strain.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection

    root = _resolve(str(gl["out_root"]), pipe)
    report = json.loads((root / "compare.json").read_text())
    panels = [
        ("reference", root / "reference" / "solver", "reference (fine plate)"),
        ("global", root / "oneway" / "global", "global (coarse plate)"),
        ("patch_oneway", root / "oneway" / "patch", "patch, one-way"),
        ("global_twoway", root / "twoway" / "global", "global, two-way"),
        ("patch_twoway", root / "twoway" / "patch", "patch, two-way"),
    ]
    panels = [p for p in panels if p[0] in report["runs"]]
    # The global run of the two-way mode goes on after its patch has ended; from there on
    # its inner nodes are held at the last displacement the patch handed back, which is
    # not a result. Its curves and its last image stop where the patch stops.
    held = None
    if {"global_twoway", "patch_twoway"} <= set(report["runs"]):
        held = report["runs"]["patch_twoway"]["end_strain"]
        run = report["runs"]["global_twoway"]
        keep = [i for i, e in enumerate(run["strain"]) if e <= held + 1e-9]
        for key in ("strain", "max_damage", "reaction_x"):
            run[key] = [run[key][i] for i in keep]
        report.setdefault("by_strain", {})["global_twoway"] = [
            row
            for row in report.get("by_strain", {}).get("global_twoway", [])
            if row["strain"] <= held + 1e-9
        ]
    lo, hi = (np.array(v) for v in report["box_um"])
    margin = report["margin_um"]
    threshold = float(pl.get("damage_threshold", 0.8))
    every = int(float(pl.get("snapshots_every", 0)))
    frames = {
        name: snapshots(folder, report["runs"][name]["strain"], every)
        for name, folder, _ in panels
    }
    # strains held by every run
    common = None
    for name, items in frames.items():
        strains = {round(s, 9) for s, _ in items}
        common = strains if common is None else common & strains
    common = sorted(common or [])
    rows: list[tuple[str, float | None]] = []
    if common:
        intact = [
            s
            for s in common
            if all(
                max(
                    d for e, d in zip(run["strain"], run["max_damage"]) if e <= s + 1e-9
                )
                < threshold
                for run in report["runs"].values()
            )
        ]
        early = (
            float(gl["figure_strain"])
            if "figure_strain" in gl
            else (intact or common)[-1]
        )
        early = min(common, key=lambda s: abs(s - early))
        rows.append((f"strain {100 * early:.2f} %", early))
        if common[-1] != early:
            rows.append((f"strain {100 * common[-1]:.2f} % (last shared)", common[-1]))
    rows.append(("end of each run", None))

    n_col = len(panels)
    fig = plt.figure(figsize=(2.6 * n_col + 4.2, 2.75 * len(rows)), dpi=200)
    grid = fig.add_gridspec(
        len(rows),
        n_col + 1,
        width_ratios=[1.0] * n_col + [1.75],
        wspace=0.28,
        hspace=0.42,
    )
    coll = None
    field_axes = []
    for r, (label, strain) in enumerate(rows):
        for c, (name, folder, title) in enumerate(panels):
            ax = fig.add_subplot(grid[r, c])
            field_axes.append(ax)
            if (
                strain is None
                and name == "global_twoway"
                and held is not None
                and frames[name]
            ):
                last, path = frames[name][-1]
                # last snapshot before its patch ends (see above)
                note = f"{100 * last:.2f} %"
            elif strain is None:
                path = folder / "fields.vtk"
                note = f"{100 * report['runs'][name]['end_strain']:.2f} %"
            else:
                path = next(f for s, f in frames[name] if abs(s - strain) < 1e-9)
                note = f"{100 * strain:.2f} %"
            field = read_vtk(path)
            quads = field["nodes"][field["cells"][:, :4]][:, :, :2]
            values = field["damage"][field["cells"][:, :4]].mean(axis=1)
            coll = PolyCollection(
                quads,
                array=values,
                cmap="viridis",
                clim=(0.0, 1.0),
                edgecolors="face",
                linewidths=0.2,
            )
            ax.add_collection(coll)
            ax.set_xlim(lo[0] - margin, hi[0] + margin)
            ax.set_ylim(lo[1] - margin, hi[1] + margin)
            ax.set_aspect("equal")
            ax.set_title(f"{title}, {note}", fontsize=7)
            ax.tick_params(labelsize=6)
            if r == len(rows) - 1:
                ax.set_xlabel("x (um)", fontsize=7)
            if c == 0:
                ax.set_ylabel(f"{label}\ny (um)", fontsize=7)
    bar = fig.colorbar(coll, ax=field_axes, shrink=0.6, pad=0.015)
    bar.set_label("damage d", fontsize=7)
    bar.ax.tick_params(labelsize=6)

    colors = {
        "reference": "black",
        "global": "tab:orange",
        "patch_oneway": "tab:blue",
        "global_twoway": "tab:red",
        "patch_twoway": "tab:green",
    }
    labels = {name: title for name, _, title in panels}
    # engineering stress as in scripts/pfd_plate.py: reaction over the gross section
    area = float(pl.get("height", 50.0)) * float(pl.get("thickness", 1.0))
    curve_rows = min(len(rows), 3)
    side = grid[:, n_col].subgridspec(3, 1, hspace=0.55) if curve_rows else None
    ax = fig.add_subplot(side[0])
    for name in ("reference", "global", "global_twoway"):
        if name not in report["runs"]:
            continue
        run = report["runs"][name]
        ax.plot(
            100 * np.array(run["strain"]),
            np.array(run["reaction_x"]) / area,
            color=colors[name],
            lw=1,
            label=labels[name],
        )
    ax.set_xlabel("nominal strain (%)", fontsize=7)
    ax.set_ylabel("nominal stress (MPa)", fontsize=7)
    ax.set_ylim(0.0, None)
    ax.tick_params(labelsize=6)
    ax.legend(fontsize=6, frameon=False)
    ax = fig.add_subplot(side[1])
    for name, run in report["runs"].items():
        ax.plot(
            100 * np.array(run["strain"]),
            run["max_damage"],
            color=colors[name],
            lw=1,
            label=labels[name],
        )
    ax.axhline(threshold, color="gray", lw=0.5, ls=":")
    ax.set_xlabel("nominal strain (%)", fontsize=7)
    ax.set_ylabel("largest nodal damage", fontsize=7)
    ax.tick_params(labelsize=6)
    ax.legend(fontsize=6, frameon=False)
    ax = fig.add_subplot(side[2])
    for name, items in report.get("by_strain", {}).items():
        if not items:
            continue
        ax.semilogy(
            [100 * row["strain"] for row in items],
            [row["damage_rel_l2"] for row in items],
            color=colors[name],
            lw=1,
            label=labels.get(name, name),
        )
    ax.set_xlabel("nominal strain (%)", fontsize=7)
    ax.set_ylabel("damage in the box,\nrel. L2 difference to the reference", fontsize=7)
    ax.tick_params(labelsize=6)
    ax.legend(fontsize=6, frameon=False)
    out = Path(pfd_plate.STUDY_ROOT) / "figures" / "pfd" / f"{root.name}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, bbox_inches="tight")
    print("wrote", out)


STAGES = {
    "deck": stage_deck,
    "oneway": stage_oneway,
    "twoway": stage_twoway,
    "reference": stage_reference,
    "compare": stage_compare,
    "figure": stage_figure,
}


def main(argv: list[str]) -> int:
    if len(argv) < 3 or any(stage not in STAGES for stage in argv[2:]):
        print(__doc__)
        return 2
    pipe = Path(argv[1]).resolve()
    pl, gl = read_pipeline(pipe), read_block(pipe)
    for stage in argv[2:]:
        STAGES[stage](pl, gl, pipe)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
