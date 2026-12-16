"""Case A7 (docs/17 section 7): extruded Mg-4Al in compression and unloading, class V.

Stages:
  prepare   reads the data set of (yaghoobi 2022 detwinning) from --dataset (not in this
            repository): the reconstructed microstructure of the source's calibration
            (grain ids on 144^3 voxels, one Rodrigues vector per grain) and the measured
            curve; checks that the crystal frame and the twin systems of the source and of
            PINNACLE agree; writes results/twin/A7/orientations_n<N>.csv (Bunge angles of
            the voxel at each element center of an N^3 mesh), texture.csv and
            measured_curve.csv.
  run       pinnacle run on decks/twin/A7_mg4al_compression_unloading.i (N = 8), or on a
            copy with other divisions written to results/twin/A7 (--cells N).
  evaluate  model against the measured curve and the reported twin area fractions:
            results/twin/A7_summary.csv, figures/twin/A7_mg4al_compression_unloading.png.

Usage: python scripts/twin_a7_check.py [--stages prepare run evaluate] [--cells 8]
"""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "twin" / "A7"
DECK = ROOT / "decks" / "twin" / "A7_mg4al_compression_unloading.i"
#: the set-up with the hardening law, slip family and twin resistances of the source
#: (``--law source``; PINNACLE Phase 70)
DECK_SOURCE = ROOT / "decks" / "twin" / "A7_mg4al_source_law.i"
LAW = "taylor"
DATASET = (
    Path.home() / "projects" / "deformation-twinning-and-detwinning-in-extruded-mg-4al"
)
VOXELS = 144
#: edge of the corner of the microstructure that fills the cube (``--voxels``): the whole
#: reconstruction, or a part of it for a run with more elements per grain
SUB = VOXELS
#: with the source's resistance to the formation of a twin (``--formation-barrier``),
#: taken at the twin fraction of the start of the load step (PINNACLE Phase 68)
BARRIER = False


def tag(cells: int) -> str:
    """Name of a variant: the mesh, and the part of the microstructure if not all of it."""
    name = f"n{cells}" if SUB == VOXELS else f"v{SUB}_n{cells}"
    return name + ("_barrier" if BARRIER else "")


def is_base(cells: int) -> bool:
    return cells == 8 and SUB == VOXELS and not BARRIER


def base_deck() -> Path:
    return DECK_SOURCE if LAW == "source" else DECK


def base_name() -> str:
    """Name of the result folder of the deck as committed."""
    return (
        "A7_mg4al_source_law" if LAW == "source" else "A7_mg4al_compression_unloading"
    )


def orientation_tag(cells: int) -> str:
    """Orientation files do not depend on the law or on the barrier."""
    return f"n{cells}" if SUB == VOXELS else f"v{SUB}_n{cells}"


C_OVER_A = 1.624
# twin area fractions of the source, reported_text (approximate), at the DIC strains
REPORTED_TWIN = [
    (-0.0117, "loading", 0.14),
    (-0.0186, "loading", 0.22),
    (-0.0124, "unloading", 0.18),
]
REPORTED_REVERSE_STRESS = (
    107.0  # MPa near zero strain after the reversal, reported_text
)


def rodrigues_to_matrix(r: np.ndarray) -> np.ndarray:
    """Rotation (crystal to sample) of a Rodrigues vector, as ``odfpoint`` of the source."""
    rr = float(r @ r)
    skew = np.array([[0.0, -r[2], r[1]], [r[2], 0.0, -r[0]], [-r[1], r[0], 0.0]])
    return ((1.0 - rr) * np.eye(3) + 2.0 * (np.outer(r, r) + skew)) / (1.0 + rr)


def prepare(dataset: Path, cells: int) -> None:
    from pinnacle.materials import orientations, slip_systems
    from scipy.io import loadmat

    cal = dataset / "PRISMS-Plasticity Simulation" / "Calibration"
    # crystal frame: the twin systems of the source and of PINNACLE, one by one
    systems = slip_systems.hcp_slip_systems(
        c_over_a=C_OVER_A,
        slip_families=["basal", "prismatic", "pyramidal_ca"],
        twin_families=["tensile_1012"],
    )
    normals, directions = (
        np.loadtxt(cal / "twinNormals.txt"),
        np.loadtxt(cal / "twinDirections.txt"),
    )
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    directions /= np.linalg.norm(directions, axis=1, keepdims=True)
    frame = min(
        float(np.min(np.sum(normals * systems["twin_normals"], axis=1))),
        float(np.min(np.sum(directions * systems["twin_directions"], axis=1))),
    )
    if frame < 0.9999:
        raise SystemExit(
            f"twin systems of the source and of PINNACLE differ (cosine {frame})"
        )
    # basal and prismatic systems: the same planes and directions up to order and sign
    sn, sd = (
        np.loadtxt(cal / "slipNormalsNoPyrA.txt"),
        np.loadtxt(cal / "slipDirectionsNoPyrA.txt"),
    )
    for k in range(6):
        score = np.abs(systems["normals"] @ sn[k]) + np.abs(
            systems["directions"] @ sd[k]
        )
        if score.max() < 1.9999:
            raise SystemExit(
                f"slip system {k} of the source is not in the PINNACLE table"
            )

    rows = [
        line.split()
        for line in (cal / "orientations_3D_Reconstructed.txt").read_text().splitlines()
        if line.strip() and not line.strip().startswith("*")
    ]
    grain_number = np.array([int(row[0]) for row in rows])
    rodrigues = np.array([[float(v) for v in row[1:4]] for row in rows])
    matrices = np.array([rodrigues_to_matrix(r) for r in rodrigues])
    bunge = orientations.matrix_to_bunge(matrices)
    lookup = {int(g): k for k, g in enumerate(grain_number)}

    ids = np.loadtxt(
        cal / "grainID_Cut_2.txt", dtype=int
    )  # one row of x per line; y, then z
    ids = ids.reshape(VOXELS, VOXELS, VOXELS)  # [z, y, x]
    OUT.mkdir(parents=True, exist_ok=True)
    centers = (np.arange(cells) + 0.5) / cells
    voxel = np.minimum((centers * SUB).astype(int), SUB - 1)
    picked: list[int] = []
    with (OUT / f"orientations_{orientation_tag(cells)}.csv").open("w") as handle:
        handle.write(
            "# Case A7: lattice of the voxel at each element center of the reconstructed "
            "microstructure of (yaghoobi 2022 detwinning); Bunge angles, degrees.\n"
        )
        handle.write("x,y,z,phi1,Phi,phi2,grain_id\n")
        for kz, z in enumerate(centers):
            for ky, y in enumerate(centers):
                for kx, x in enumerate(centers):
                    grain = int(ids[voxel[kz], voxel[ky], voxel[kx]])
                    k = lookup[grain]
                    picked.append(k)
                    a = bunge[k]
                    handle.write(
                        f"{x:.6f},{y:.6f},{z:.6f},{a[0]:.6f},{a[1]:.6f},{a[2]:.6f},{grain}\n"
                    )

    # texture: the c axis against the sample axes, all voxels and the sample of the mesh
    c_axis = matrices[:, :, 2]
    index_of = np.zeros(int(grain_number.max()) + 1, dtype=int)
    index_of[grain_number] = np.arange(len(grain_number))
    all_voxels = np.abs(c_axis[index_of[ids.ravel()]]).mean(axis=0)
    sample = np.abs(c_axis[np.array(picked)]).mean(axis=0)
    texture_name = "texture.csv" if is_base(cells) else f"texture_{tag(cells)}.csv"
    with (OUT / texture_name).open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["set", "grains", "mean |c.x|", "mean |c.y|", "mean |c.z|"])
        writer.writerow(["all voxels", len(np.unique(ids)), *np.round(all_voxels, 4)])
        writer.writerow(
            [
                f"mesh of {cells}^3 on {SUB}^3 voxels",
                len(set(picked)),
                *np.round(sample, 4),
            ]
        )
        if SUB != VOXELS:
            part = ids[:SUB, :SUB, :SUB]
            writer.writerow(
                [
                    f"the {SUB}^3 voxels",
                    len(np.unique(part)),
                    *np.round(np.abs(c_axis[index_of[part.ravel()]]).mean(axis=0), 4),
                ]
            )
    print(
        f"texture, mean |c.x| |c.y| |c.z|: all voxels {np.round(all_voxels, 3)}, mesh {np.round(sample, 3)}"
    )

    curve = loadmat(
        dataset
        / "SEM-DIC Experiment"
        / "Mg4Al_S1"
        / "Curve"
        / "Mg4Al_S1_compression_curve_data.mat"
    )
    strain = curve["exx_interped_by_dic_r"].ravel()
    gauge = curve["strain_r"].ravel()
    stress = curve["stress_r"].ravel()
    np.savetxt(
        OUT / "measured_curve.csv",
        np.column_stack([strain, gauge, stress]),
        delimiter=",",
        header="strain (elongation scaled to the DIC strains at the stops),strain (strain gage),stress MPa",
        comments="",
    )
    print(
        f"measured curve: {len(stress)} points, strain {strain.min():.5f} to {strain.max():.5f}"
    )


def deck_for(cells: int) -> Path:
    if is_base(cells):
        return base_deck()
    text = base_deck().read_text()
    for old, new in (
        ("divisions = '8 8 8'", f"divisions = '{cells} {cells} {cells}'"),
        (
            "results/twin/A7/orientations_n8.csv",
            f"results/twin/A7/orientations_{orientation_tag(cells)}.csv",
        ),
        (
            f"../../results/twin/{base_name()}\n",
            f"../{base_name()}_{tag(cells)}\n",
        ),
        ("path          = ../../results/twin/A7/", "path          = "),
        *(
            (
                (
                    # the source-law deck holds 21 MPa at every fraction (operation A of
                    # the source); the variant lets a twin that exists grow at 16 MPa
                    # (the resistance of operation B) after forming at 21 MPa
                    f"    twin_tau_c0              = '{'21.0' if LAW == 'source' else '16.0'}'",
                    (
                        "    twin_nucleation_tau_c0   = '21.0'      # reported_table, Table 3\n"
                        "    twin_nucleation_lagged   = true\n"
                        "    twin_tau_c0              = '16.0'"
                    ),
                ),
            )
            if BARRIER
            else ()
        ),
    ):
        if text.count(old) != 1:
            raise SystemExit(f"deck text not found once: {old}")
        text = text.replace(old, new)
    path = OUT / f"{base_name()}_{tag(cells)}.i"
    path.write_text(text)
    return path


def result_dir(cells: int) -> Path:
    name = base_name() + ("" if is_base(cells) else f"_{tag(cells)}")
    return ROOT / "results" / "twin" / name


def wall_key(cells: int) -> str:
    return tag(cells) + ("_source" if LAW == "source" else "")


def run(cells: int) -> None:
    deck = deck_for(cells)
    start = time.time()
    subprocess.run(["pinnacle", "run", deck.name], check=True, cwd=deck.parent)
    wall_file = OUT / "wall.json"
    wall = json.loads(wall_file.read_text()) if wall_file.exists() else {}
    wall[wall_key(cells)] = time.time() - start
    wall_file.write_text(json.dumps(wall, indent=1))


def history(cells: int) -> dict[str, np.ndarray]:
    with (result_dir(cells) / "solver_history.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    return {
        k: np.array([float(r[k]) for r in rows])
        for k in rows[0]
        if rows[0][k] not in ("", None)
    }


def legs(strain: np.ndarray) -> tuple[slice, slice]:
    turn = int(np.argmin(strain))
    return slice(0, turn + 1), slice(turn, len(strain))


def evaluate(cells: int) -> None:
    measured = np.loadtxt(OUT / "measured_curve.csv", delimiter=",", skiprows=1)
    m_strain, m_stress = measured[:, 0], measured[:, 2]
    h = history(cells)
    strain = np.concatenate([[0.0], h["gauge_strain"]])
    stress = np.concatenate([[0.0], h["mean_stress_00"]])
    twin = np.concatenate([[0.0], h["mean_twin_fraction"]])
    m_load, m_unload = legs(m_strain)
    load, unload = legs(strain)

    def on_leg(x: float, xs: np.ndarray, ys: np.ndarray, rising: bool) -> float:
        order = np.argsort(xs) if rising else np.argsort(-xs)
        return float(
            np.interp(
                x if rising else -x, xs[order] if rising else -xs[order], ys[order]
            )
        )

    rows: list[tuple[str, float, float]] = []
    differences = []
    for value in (-0.002, -0.005, -0.010, -0.015, -0.0186):
        model = on_leg(value, strain[load], stress[load], rising=False)
        test = on_leg(value, m_strain[m_load], m_stress[m_load], rising=False)
        differences.append(model - test)
        rows.append((f"stress at {100 * value:.2f} % in compression, MPa", model, test))
    for value in (-0.015, -0.010, -0.005, 0.0):
        model = on_leg(value, strain[unload], stress[unload], rising=True)
        test = on_leg(value, m_strain[m_unload], m_stress[m_unload], rising=True)
        differences.append(model - test)
        rows.append(
            (f"stress at {100 * value:.2f} % after the reversal, MPa", model, test)
        )
    rows.append(
        (
            "root mean square of the nine stress differences, MPa",
            float(np.sqrt(np.mean(np.square(differences)))),
            0.0,
        )
    )
    rows.append(
        (
            "largest of the nine stress differences, MPa",
            float(np.max(np.abs(differences))),
            0.0,
        )
    )
    rows.append(
        (
            "tensile stress at zero strain after the reversal (reference: reported_text), MPa",
            on_leg(0.0, strain[unload], stress[unload], rising=True),
            REPORTED_REVERSE_STRESS,
        )
    )
    small = strain[load] > -0.0008
    rows.append(
        (
            "slope of the first steps, GPa (reference: measured by strain gage, data set)",
            float(np.polyfit(strain[load][small], stress[load][small], 1)[0]) / 1000.0,
            38.5,
        )
    )
    for value, leg, reported in REPORTED_TWIN:
        part = load if leg == "loading" else unload
        model = on_leg(value, strain[part], twin[part], rising=leg == "unloading")
        rows.append(
            (
                f"twin fraction at {100 * value:.2f} % ({leg}; reference: area fraction, reported_text)",
                model,
                reported,
            )
        )
    rows.append(("twin fraction at the end", float(twin[-1]), float("nan")))
    rows.append(("steps", float(len(h["step"])), float("nan")))
    rows.append(
        (
            "largest number of Newton iterations",
            float(h["iterations"].max()),
            float("nan"),
        )
    )
    wall_file = OUT / "wall.json"
    wall = json.loads(wall_file.read_text()) if wall_file.exists() else {}
    rows.append(
        ("wall time, s", float(wall.get(wall_key(cells), float("nan"))), float("nan"))
    )

    suffix = ("_source" if LAW == "source" else "") + (
        "" if is_base(cells) else f"_{tag(cells)}"
    )
    with (ROOT / "results" / "twin" / f"A7_summary{suffix}.csv").open(
        "w", newline=""
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(["quantity", "pinnacle", "reference"])
        writer.writerows(rows)
    for name, value, reference in rows:
        print(f"{name:88s} {value:12.5g} {reference:12.5g}")

    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.8))
    ax = axes[0]
    ax.plot(
        100 * m_strain,
        m_stress,
        "-",
        color="k",
        lw=1.2,
        label="measured (data set of the source)",
    )
    ax.plot(
        100 * strain,
        stress,
        "-",
        color="tab:blue",
        lw=1.6,
        label=f"PINNACLE, class V, {cells}$^3$ elements"
        + (", formation barrier" if BARRIER else "")
        + (", law of the source" if LAW == "source" else ""),
    )
    ax.axhline(0.0, color="0.7", lw=0.6)
    ax.set_xlabel("strain along the extrusion direction (%)")
    ax.set_ylabel("stress (MPa)")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax = axes[1]
    ax.plot(
        100 * strain,
        twin,
        "-",
        color="tab:blue",
        lw=1.6,
        label="PINNACLE, twin volume fraction",
    )
    ax.plot(
        [100 * v for v, _, _ in REPORTED_TWIN],
        [f for _, _, f in REPORTED_TWIN],
        "s",
        color="k",
        ms=5,
        label="twin area fraction, SEM-DIC (reported)",
    )
    ax.set_xlabel("strain along the extrusion direction (%)")
    ax.set_ylabel("twin fraction")
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(
        ROOT / "figures" / "twin" / f"A7_mg4al_compression_unloading{suffix}.png",
        dpi=200,
    )
    plt.close(fig)


VARIANTS = (
    # folder suffix, label, color, line
    ("", "whole microstructure, 8$^3$ elements", "tab:blue", "-"),
    ("_v72_n4", "one eighth, 4$^3$ elements", "tab:orange", "--"),
    ("_v72_n8", "one eighth, 8$^3$ elements", "tab:red", "-"),
    ("_v72_n4_barrier", "one eighth, 4$^3$, formation barrier", "tab:green", ":"),
)


def compare() -> None:
    """One figure with the measured curve and every variant that has been run."""
    measured = np.loadtxt(OUT / "measured_curve.csv", delimiter=",", skiprows=1)
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.0))
    axes[0].plot(
        100 * measured[:, 0], measured[:, 2], "-", color="k", lw=1.2, label="measured"
    )
    for suffix, label, color, line in VARIANTS:
        folder = ROOT / "results" / "twin" / f"A7_mg4al_compression_unloading{suffix}"
        if not (folder / "solver_history.csv").exists():
            continue
        with (folder / "solver_history.csv").open() as handle:
            rows = list(csv.DictReader(handle))
        strain = np.array([0.0] + [float(r["gauge_strain"]) for r in rows])
        stress = np.array([0.0] + [float(r["mean_stress_00"]) for r in rows])
        twin = np.array([0.0] + [float(r["mean_twin_fraction"]) for r in rows])
        axes[0].plot(100 * strain, stress, line, color=color, lw=1.3, label=label)
        axes[1].plot(100 * strain, twin, line, color=color, lw=1.3, label=label)
    axes[1].plot(
        [100 * v for v, _leg, _f in REPORTED_TWIN],
        [f for _v, _leg, f in REPORTED_TWIN],
        "s",
        color="k",
        label="twin area fraction, SEM-DIC (reported)",
    )
    axes[0].axhline(0.0, color="0.7", lw=0.6)
    for ax, name in zip(axes, ("stress (MPa)", "twin fraction")):
        ax.set_xlabel("strain along the extrusion direction (%)")
        ax.set_ylabel(name)
    axes[0].legend(frameon=False, fontsize=7.5, loc="upper left")
    axes[1].legend(frameon=False, fontsize=7.5, loc="upper right")
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "twin" / "A7_mg4al_variants.png", dpi=200)
    plt.close(fig)


SERIES = (
    # folder suffix, label, color, line, elements
    ("_v72_n4", "one eighth of the microstructure, 4$^3$", "0.55", ":", 64),
    ("", "whole microstructure, 8$^3$", "tab:blue", "-", 512),
    ("_n12", "12$^3$", "tab:green", "-", 1728),
    ("_n16", "16$^3$", "tab:orange", "-", 4096),
    ("_n24", "24$^3$", "tab:red", "-", 13824),
    ("_n8_barrier", "8$^3$, formation 21 MPa, growth 16 MPa", "tab:cyan", "--", 512),
    (
        "_n12_barrier",
        "12$^3$, formation 21 MPa, growth 16 MPa",
        "tab:purple",
        "--",
        1728,
    ),
)
POINTS_LOAD = (-0.002, -0.005, -0.010, -0.015, -0.0186)
POINTS_BACK = (-0.015, -0.010, -0.005, 0.0)


def _on_leg(x: float, xs: np.ndarray, ys: np.ndarray, rising: bool) -> float:
    order = np.argsort(xs) if rising else np.argsort(-xs)
    return float(
        np.interp(x if rising else -x, xs[order] if rising else -xs[order], ys[order])
    )


def series() -> None:
    """The mesh series with the law of the source: one figure, one table.

    Beside every run: the measured curve of the data set (accuracy tier 4) and the
    source's own simulation, digitized from its Fig. 4(a) (accuracy tier 3).
    """
    measured = np.loadtxt(OUT / "measured_curve.csv", delimiter=",", skiprows=1)
    m_strain, m_stress = measured[:, 0], measured[:, 2]
    m_load, m_back = legs(m_strain)
    digitized = ROOT / "data" / "extracted" / "mg4al_yaghoobi2022_fig4a_simulation.csv"
    sim: dict[str, list[tuple[float, float]]] = {"loading": [], "unloading": []}
    with digitized.open() as handle:
        for line in handle:
            if line.startswith("#") or not line.strip():
                continue
            branch, strain, stress, _ = line.strip().split(",")
            sim.setdefault(branch, []).append((float(strain), float(stress)))
    sim_load = np.array(sim["loading"])
    sim_back = np.array([v for k, rows in sim.items() if k != "loading" for v in rows])

    def reference(xs_load, ys_load, xs_back, ys_back) -> list[float]:
        return [_on_leg(v, xs_load, ys_load, rising=False) for v in POINTS_LOAD] + [
            _on_leg(v, xs_back, ys_back, rising=True) for v in POINTS_BACK
        ]

    test = reference(
        m_strain[m_load], m_stress[m_load], m_strain[m_back], m_stress[m_back]
    )
    theirs = reference(sim_load[:, 0], sim_load[:, 1], sim_back[:, 0], sim_back[:, 1])
    wall = json.loads((OUT / "wall.json").read_text())
    header = (
        ["run", "elements"]
        + [f"load {100 * v:.2f} %" for v in POINTS_LOAD]
        + [f"back {100 * v:.2f} %" for v in POINTS_BACK]
        + ["rms to measured", "rms to source simulation"]
        + [f"twin {100 * v:.2f} % ({leg})" for v, leg, _ in REPORTED_TWIN]
        + ["twin end", "wall s"]
    )
    table = [header]
    table.append(
        ["measured (data set; twin: reported area fraction)", ""]
        + [f"{v:.1f}" for v in test]
        + ["", ""]
        + [f"{f:.2f}" for _, _, f in REPORTED_TWIN]
        + ["", ""]
    )
    table.append(
        ["simulation of the source (digitized)", "373248"]
        + [f"{v:.1f}" for v in theirs]
        + [f"{float(np.sqrt(np.mean(np.square(np.subtract(theirs, test))))):.1f}"]
        + [""] * (3 + len(REPORTED_TWIN))
    )
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.2))
    axes[0].plot(100 * m_strain, m_stress, "-", color="k", lw=1.4, label="measured")
    axes[0].plot(
        100 * np.concatenate([sim_load[:, 0], sim_back[:, 0]]),
        np.concatenate([sim_load[:, 1], sim_back[:, 1]]),
        "--",
        color="k",
        lw=1.0,
        label="simulation of the source, 72$^3$ (digitized)",
    )
    for suffix, label, color, line, elements in SERIES:
        folder = ROOT / "results" / "twin" / f"A7_mg4al_source_law{suffix}"
        if not (folder / "solver_history.csv").exists():
            continue
        with (folder / "solver_history.csv").open() as handle:
            rows = list(csv.DictReader(handle))
        strain = np.array([0.0] + [float(r["gauge_strain"]) for r in rows])
        stress = np.array([0.0] + [float(r["mean_stress_00"]) for r in rows])
        twin = np.array([0.0] + [float(r["mean_twin_fraction"]) for r in rows])
        if len(rows) < 96:
            label += f" (step {len(rows)} of 96)"
        axes[0].plot(100 * strain, stress, line, color=color, lw=1.2, label=label)
        axes[1].plot(100 * strain, twin, line, color=color, lw=1.2, label=label)
        if len(rows) < 96:
            continue
        load, back = legs(strain)
        ours = reference(strain[load], stress[load], strain[back], stress[back])
        key = (suffix.lstrip("_") or "n8") + "_source"
        table.append(
            [label.replace("$", ""), str(elements)]
            + [f"{v:.1f}" for v in ours]
            + [
                f"{float(np.sqrt(np.mean(np.square(np.subtract(ours, test))))):.1f}",
                f"{float(np.sqrt(np.mean(np.square(np.subtract(ours, theirs))))):.1f}",
            ]
            + [
                "{:.3f}".format(
                    _on_leg(v, strain[load], twin[load], rising=False)
                    if leg == "loading"
                    else _on_leg(v, strain[back], twin[back], rising=True)
                )
                for v, leg, _ in REPORTED_TWIN
            ]
            + [f"{twin[-1]:.3f}", f"{wall.get(key, float('nan')):.0f}"]
        )
    axes[1].plot(
        [100 * v for v, _leg, _f in REPORTED_TWIN],
        [f for _v, _leg, f in REPORTED_TWIN],
        "s",
        color="k",
        label="twin area fraction, SEM-DIC (reported)",
    )
    axes[0].axhline(0.0, color="0.7", lw=0.6)
    for ax, name in zip(axes, ("stress (MPa)", "twin fraction")):
        ax.set_xlabel("strain along the extrusion direction (%)")
        ax.set_ylabel(name)
    axes[0].legend(frameon=False, fontsize=7, loc="upper left")
    axes[1].legend(frameon=False, fontsize=7, loc="upper right")
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "twin" / "A7_mg4al_source_law_series.png", dpi=200)
    plt.close(fig)
    with (OUT / "series_source_law.csv").open("w", newline="") as handle:
        csv.writer(handle).writerows(table)
    for row in table:
        print(" | ".join(row))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--stages",
        nargs="+",
        default=["prepare", "run", "evaluate"],
        choices=["prepare", "deck", "run", "evaluate", "compare", "series"],
    )
    parser.add_argument("--cells", type=int, default=8)
    parser.add_argument("--dataset", type=Path, default=DATASET)
    parser.add_argument(
        "--voxels",
        type=int,
        default=VOXELS,
        help="edge of the corner of the reconstruction that fills the cube (default: all 144)",
    )
    parser.add_argument(
        "--law",
        choices=["taylor", "source"],
        default="taylor",
        help="source: saturation hardening, second-order pyramidal slip and the twin "
        "resistances of the source's model (decks/twin/A7_mg4al_source_law.i)",
    )
    parser.add_argument(
        "--formation-barrier",
        action="store_true",
        help="twin_nucleation_tau_c0 = 21 MPa with twin_nucleation_lagged (PINNACLE Phase 68)",
    )
    args = parser.parse_args()
    global SUB, BARRIER, LAW
    SUB = args.voxels
    LAW = args.law
    BARRIER = args.formation_barrier
    if "prepare" in args.stages:
        prepare(args.dataset, args.cells)
    if "deck" in args.stages:
        # the deck alone, for a run on another machine (docs/reproduce_twin.md)
        print(deck_for(args.cells))
    if "run" in args.stages:
        run(args.cells)
    if "evaluate" in args.stages:
        evaluate(args.cells)
    if "compare" in args.stages:
        compare()
    if "series" in args.stages:
        series()


if __name__ == "__main__":
    main()
