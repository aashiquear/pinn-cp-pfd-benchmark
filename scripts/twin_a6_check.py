#!/usr/bin/env python3
"""Case A6: a CrMnFeCoNi single crystal in tension along [-1 2 3], against (kawamura 2021 single).

Stage ``fit``: the three hardening numbers of the deck (k1, q_lat, q_forest) are set on
the measured engineering curve at 77 K and on the measured tensile axis with a model of
a long crystal whose tensile axis is a material line (rigid-plastic power law on the
twelve slip systems, the hardening law of the deck). It runs in seconds and is the
independent reference of the finite-element bar (tier 2) where both are in single slip.

Stage ``evaluate``: finished runs of decks/twin/A6_crmnfeconi_123_tension_77K.i and of
its room-temperature variant (tractions of unknown magnitude on the end faces, the
elongation prescribed: the end faces are free to tilt): engineering stress against
plastic strain beside the measured points and the material-line model, the tensile
axis in the crystal against strain, the resolved shear stress on the twin systems, and
the onset of twinning. Accuracy tier 4 for the onset (strain, true stress, axis, twin
system); the hardening numbers are calibrated (docs/39). The runs with held end faces
(the bar between rigid grips) are drawn beside them as far as they went.

Stage ``mesh``: the 77 K run on the mesh of the deck, with every element edge halved
and with second-order elements, against the material-line model.

    PYTHONPATH=<pinnacle>/src python3 scripts/twin_a6_check.py --stages fit
    PYTHONPATH=<pinnacle>/src python3 scripts/twin_a6_check.py --stages evaluate mesh
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pinnacle.materials.orientations import direction_to_bunge
from pinnacle.materials.rotations import bunge_rotation, quaternion_to_matrix
from pinnacle.materials.slip_systems import _fcc_twin_systems_raw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "twin"
FIGURES = ROOT / "figures" / "twin"
TARGETS = ROOT / "data" / "extracted" / "crmnfeconi_kawamura2021_tables.csv"

AXIS0 = np.array([-1.0, 2.0, 3.0]) / np.sqrt(14.0)
SLIP_NORMAL = np.array([1.0, 1.0, 1.0]) / np.sqrt(3.0)
SLIP_DIRECTION = np.array([-1.0, 0.0, 1.0]) / np.sqrt(2.0)
AREA = 4.0  # mm^2
E_AXIS = (
    197.6e3  # MPa [derived]: Young's modulus along [-1 2 3] from the elastic constants
)
APPARENT_SLOPE = (
    5000.0  # MPa [derived]: loading slope of the measured curve (machine compliance)
)
TWIN_STRESS = 378.0  # MPa [reported_text]
ALPHA_MU = 0.3 * 76100.0  # Taylor prefactor times shear modulus of the deck
TAYLOR = 0.3 * 76100.0 * 2.54e-7  # alpha0 mu b of the deck, MPa mm
BURGERS = 2.54e-7  # mm
RHO0 = 1.0e4  # 1/mm^2
RATE_EXPONENT = 20.0
# name of the result folder, slip resistance less the 2 MPa of rho0, color
RUNS = {
    "77K": ("A6_free_77K", 110.0, "tab:blue"),
    "RT": ("A6_free_RT", 42.0, "tab:red"),
}
# the same material with held end faces (Dirichlet conditions; bar of 2 x 2 x 20 mm):
# linear elements 40 x 4 x 4 (stopped at 43 % strain; room temperature at 10 %) and
# 20 x 2 x 2 (to 25 %), second-order elements 20 x 2 x 2
HELD_RUNS = {
    "held ends, 77K, 20 x 2 x 2 linear": ("A6_q2_check", "tab:blue", "-."),
    "held ends, 77K, 40 x 4 x 4 linear": ("A6_forest_77K", "tab:blue", "--"),
    "held ends, 77K, 20 x 2 x 2 second order": (
        "A6_held_q2_full",
        "tab:cyan",
        "-",
    ),
    "held ends, RT, 40 x 4 x 4 linear": ("A6_forest_RT", "tab:red", "--"),
}
MESH_RUNS = {
    "4 x 2 x 2 linear (deck)": "A6_free_77K",
    "8 x 4 x 4 linear": "A6_free_77K_fine",
    "4 x 2 x 2 second order": "A6_free_77K_q2",
}
FIT_FILE = OUT / "A6" / "fit.json"
REPORTED = {
    "onset, plastic strain": 0.80,
    "onset, true stress, MPa": 890.0,
    "onset, engineering stress, MPa (digitized)": 467.0,
    "onset, axis": np.array([-5.0, 4.0, 9.0]),
}


def measured(tag: str) -> np.ndarray:
    """Digitized points of Fig. 9(a) as (plastic strain, engineering stress)."""
    strain: dict[str, float] = {}
    stress: dict[str, float] = {}
    for line in TARGETS.read_text().splitlines():
        if not line.startswith(f"curve_{tag}_[-123]_tension_eng_point_"):
            continue
        key, value = line.split(",")[:2]
        point = key.split("_point_")[1][:2]
        (strain if key.endswith("strain") else stress)[point] = float(value)
    rows = [
        (strain[k] / 100.0 - stress[k] / APPARENT_SLOPE, stress[k])
        for k in sorted(strain)
    ]
    return np.array(rows)


def fcc_slip_systems() -> tuple[np.ndarray, np.ndarray]:
    normals = [(1, 1, 1), (-1, 1, 1), (1, -1, 1), (1, 1, -1)]
    directions = [(0, 1, -1), (1, 0, -1), (1, -1, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)]
    pairs = [(n, d) for n in normals for d in directions if np.dot(n, d) == 0]
    n = np.array([p[0] for p in pairs], float) / np.sqrt(3.0)
    d = np.array([p[1] for p in pairs], float) / np.sqrt(2.0)
    return n, d


def material_line(
    tau_c0: float,
    k1: float,
    q_lat: float,
    q_forest: float | None,
    strain_end: float = 1.25,
    steps: int = 1000,
) -> np.ndarray:
    """A long crystal in tension: the tensile axis is a material line of the crystal.

    Rigid-plastic power law on the twelve slip systems; resistance tau_c0 + alpha mu b
    sqrt(sum_b q_ab rho_b); storage k1 sqrt(rho_a + q_forest sum_(b != a) rho_b) / b per
    unit slip (q_forest None: the own density). The axis l follows dl = sum_a dgamma_a
    (n_a . l) b_a in the lattice frame; the stress follows from the given rate of
    elongation: the engineering strain rate is the reference rate, as in the deck and
    in the test (constant speed of the cross-head), so the rate of the logarithmic
    strain is the reference rate over the stretch. Columns: strain, engineering
    stress, true stress, axis (3), ratio of the second largest to the largest slip rate.
    """
    from scipy.optimize import brentq

    normals, directions = fcc_slip_systems()
    axis = AXIS0 * np.sqrt(14.0)
    length0 = np.linalg.norm(axis)
    rho = np.full(12, RHO0)
    eye = np.eye(12, dtype=bool)
    strength = np.where(eye, 1.0, q_lat)
    storage = np.eye(12) if q_forest is None else np.where(eye, 1.0, q_forest)
    rows = []
    stretch_before = 1.0
    for k in range(1, steps + 1):
        stretch = 1.0 + strain_end * k / steps
        d_log = (stretch - stretch_before) / stretch_before
        unit = axis / np.linalg.norm(axis)
        schmid = (normals @ unit) * (directions @ unit)
        resistance = tau_c0 + TAYLOR * np.sqrt(strength @ rho)

        def rates(
            stress: float,
            schmid: np.ndarray = schmid,
            resistance: np.ndarray = resistance,
        ) -> np.ndarray:
            return (
                np.sign(schmid) * np.abs(stress * schmid / resistance) ** RATE_EXPONENT
            )

        def excess(
            stress: float,
            schmid: np.ndarray = schmid,
            stretch_before: float = stretch_before,
        ) -> float:
            return float(rates(stress) @ schmid - 1.0 / stretch_before)

        upper = 1.5 * np.min(resistance / np.maximum(np.abs(schmid), 1.0e-9))
        stress = brentq(excess, 1.0e-6, upper)
        d_gamma = rates(stress) * stretch_before * d_log
        axis = axis + (directions.T * (normals @ axis)) @ d_gamma
        axis *= stretch * length0 / np.linalg.norm(axis)
        rho = rho + k1 * np.sqrt(storage @ rho) / BURGERS * np.abs(d_gamma)
        stretch_before = stretch
        size = np.sort(np.abs(d_gamma))
        rows.append(
            (stretch - 1.0, stress / stretch, stress, *unit, size[-2] / size[-1])
        )
    return np.array(rows)


def fit() -> dict[str, float]:
    """k1, q_lat and q_forest on the 77 K curve up to 80 % and on the axis at 80 %."""
    import json

    from scipy.optimize import least_squares

    points = measured("77K")
    points = points[(points[:, 0] > 0.01) & (points[:, 0] <= 0.80)]
    reported = REPORTED["onset, axis"] / np.linalg.norm(REPORTED["onset, axis"])

    def residual(p: np.ndarray, steps: int = 400) -> np.ndarray:
        run = material_line(110.0, p[0], p[1], p[2], strain_end=1.0, steps=steps)
        stress = np.interp(points[:, 0], run[:, 0], run[:, 1]) / points[:, 1] - 1.0
        at = int(np.argmin(np.abs(run[:, 0] - 0.80)))
        angle = np.degrees(np.arccos(np.clip(run[at, 3:6] @ reported, -1.0, 1.0)))
        return np.append(stress, 0.05 * angle)  # one degree counts as 5 % of stress

    best = None
    for start in ([0.002, 2.3, 100.0], [0.003, 3.0, 20.0], [0.004, 4.0, 5.0]):
        found = least_squares(
            residual,
            start,
            bounds=([1.0e-4, 1.0, 1.0], [0.05, 8.0, 1000.0]),
            x_scale=[1.0e-3, 1.0, 20.0],
            diff_step=2.0e-2,
        )
        if best is None or found.cost < best.cost:
            best = found
    k1, q_lat, q_forest = (float(v) for v in best.x)
    out = {"k1": k1, "q_lat": q_lat, "q_forest": q_forest}
    for tag, tau_c0 in (("77K", 110.0), ("RT", 42.0)):
        ref = measured(tag)
        ref = ref[(ref[:, 0] > 0.01) & (ref[:, 0] <= (0.80 if tag == "77K" else 0.94))]
        run = material_line(tau_c0, k1, q_lat, q_forest, steps=2000)
        diff = np.interp(ref[:, 0], run[:, 0], run[:, 1]) / ref[:, 1] - 1.0
        out[f"{tag}: rms difference of the stress, %"] = float(
            100 * np.sqrt(np.mean(diff**2))
        )
        out[f"{tag}: largest difference of the stress, %"] = float(
            100 * np.abs(diff).max()
        )
        at = int(np.argmin(np.abs(run[:, 0] - 0.80)))
        out[f"{tag}: angle of the axis to [-5 4 9] at 80 %, degrees"] = float(
            np.degrees(np.arccos(np.clip(run[at, 3:6] @ reported, -1.0, 1.0)))
        )

    # the law before Phase 73, one number: k1 on the same points
    def old_law(p: np.ndarray) -> np.ndarray:
        run = material_line(110.0, p[0], 1.4, None, strain_end=1.0, steps=400)
        return np.interp(points[:, 0], run[:, 0], run[:, 1]) / points[:, 1] - 1.0

    old = least_squares(old_law, [0.009], bounds=([1.0e-4], [0.05]), diff_step=2.0e-2)
    out["own density, q_lat 1.4: k1"] = float(old.x[0])
    out["own density, q_lat 1.4: rms difference of the stress at 77 K, %"] = float(
        100 * np.sqrt(np.mean(old.fun**2))
    )
    out["own density, q_lat 1.4: largest difference, %"] = float(
        100 * np.abs(old.fun).max()
    )
    FIT_FILE.parent.mkdir(parents=True, exist_ok=True)
    FIT_FILE.write_text(json.dumps(out, indent=2))
    return out


def deck_numbers() -> tuple[float, float, float]:
    """k1, q_lat, q_forest as the committed deck holds them."""
    import re

    text = (ROOT / "decks" / "twin" / "A6_crmnfeconi_123_tension_77K.i").read_text()
    return tuple(  # type: ignore[return-value]
        float(re.search(rf"^\s*{key}\s*=\s*([0-9.eE+-]+)", text, re.MULTILINE).group(1))
        for key in ("k1", "q_lat", "q_forest")
    )


def crystal_axes(folder: Path) -> tuple[np.ndarray, np.ndarray]:
    """Time of every lattice frame and the tensile axis in the crystal, middle third of the bar."""
    data = np.load(folder / "lattice_rotation.npz")
    angles = direction_to_bunge([-1.0, 2.0, 3.0])
    r0 = bunge_rotation(*[np.radians(a) for a in angles])
    if not np.allclose(r0.T @ np.array([1.0, 0.0, 0.0]), AXIS0, atol=1e-6):
        r0 = bunge_rotation(*angles)
    if not np.allclose(r0.T @ np.array([1.0, 0.0, 0.0]), AXIS0, atol=1e-6):
        raise SystemExit(
            "the crystal-to-sample rotation of the deck could not be rebuilt"
        )
    x = data["centroids"][:, 0]
    edge = np.ptp(x) / 3.0 + 1.0e-9
    middle = (x >= x.min() + edge - 2.0e-9) & (x <= x.max() - edge + 2.0e-9)
    axes = []
    for frame in data["rotation"]:
        q = frame[middle]
        q = q * np.sign(q[:, :1] + 1e-300)
        mean = q.mean(axis=0)
        rotation = quaternion_to_matrix(mean / np.linalg.norm(mean))
        axes.append(r0.T @ rotation.T @ np.array([1.0, 0.0, 0.0]))
    return np.asarray(data["times"], float), np.array(axes)


def twin_factors(axis: np.ndarray) -> np.ndarray:
    normals, directions = _fcc_twin_systems_raw()
    normals = normals / np.linalg.norm(normals, axis=1)[:, None]
    directions = directions / np.linalg.norm(directions, axis=1)[:, None]
    return (normals @ axis) * (directions @ axis)


def describe_system(index: int) -> str:
    normals, directions = _fcc_twin_systems_raw()
    plane = normals[index] / np.abs(normals[index]).min()
    direction = directions[index] / np.abs(directions[index]).min()
    return f"({plane[0]:.0f} {plane[1]:.0f} {plane[2]:.0f})[{direction[0]:.0f} {direction[1]:.0f} {direction[2]:.0f}]"


def load_curve(name: str) -> dict[str, np.ndarray]:
    """Strain, engineering stress, plastic strain, twin fraction and time of a run.

    The engineering stress is the magnitude of the controlled tractions where the run
    has them (free end faces), the reaction over the first area otherwise.
    """
    with (OUT / name / "solver_history.csv").open() as handle:
        rows = [r for r in csv.DictReader(handle) if float(r["converged"]) > 0.5]
    strain = np.array([float(r["gauge_strain"]) for r in rows])
    if "control_traction" in rows[0]:
        stress = np.array([float(r["control_traction"]) for r in rows])
    else:
        stress = np.array([float(r["reaction_x"]) for r in rows]) / AREA
    return {
        "strain": strain,
        "stress": stress,
        "plastic": strain - stress / E_AXIS,
        "twin": np.array([float(r["mean_twin_fraction"]) for r in rows]),
        "time": np.array([float(r["time"]) for r in rows]),
        "cutbacks": np.array([float(r["cutbacks"]) for r in rows]),
        "iterations": np.array([float(r["iterations"]) for r in rows]),
    }


def mesh_table() -> None:
    """The 77 K run on three meshes against the material-line model."""
    k1, q_lat, q_forest = deck_numbers()
    line = material_line(110.0, k1, q_lat, q_forest)
    grid = [0.02, 0.10, 0.20, 0.40, 0.60, 0.80]
    print("plastic strain, % | " + " | ".join(f"{100 * g:.0f}" for g in grid))
    print(
        "material-line model, MPa | "
        + " | ".join(f"{np.interp(g, line[:, 0], line[:, 1]):.1f}" for g in grid)
    )
    for label, name in MESH_RUNS.items():
        if not (OUT / name / "solver_history.csv").exists():
            continue
        run = load_curve(name)
        values = [np.interp(g, run["plastic"], run["stress"]) for g in grid]
        print(f"{label}, MPa | " + " | ".join(f"{v:.1f}" for v in values))
        print(
            f"{label}: steps {len(run['strain'])}, end {100 * run['strain'][-1]:.1f} %,"
            f" cut steps {int((run['cutbacks'] > 0).sum())},"
            f" Newton iterations {int(run['iterations'].min())} to {int(run['iterations'].max())}"
        )


def evaluate(tag: str, name: str) -> dict[str, object]:
    folder = OUT / name
    run = load_curve(name)
    strain, stress, plastic = run["strain"], run["stress"], run["plastic"]
    twin, time = run["twin"], run["time"]
    times, axes = crystal_axes(folder)
    frame_strain = np.interp(times, time, strain)
    frame_true = np.interp(times, time, stress * (1.0 + strain))
    factors = np.array([twin_factors(a) for a in axes])
    resolved = frame_true[:, None] * factors
    best = resolved.max(axis=1)
    out: dict[str, object] = {
        "run": name,
        "steps": len(strain),
        "cut steps": int((run["cutbacks"] > 0).sum()),
        "end of the run, strain": float(strain[-1]),
        "largest engineering stress, MPa": float(stress.max()),
        "strain there": float(strain[int(np.argmax(stress))]),
        "largest resolved shear stress on a twin system, MPa": float(best.max()),
        "twin fraction at the end (mean)": float(twin[-1]),
    }
    reference = measured("77K" if tag == "77K" else "RT")
    if len(reference):
        model = np.interp(reference[:, 0], plastic, stress)
        inside = reference[:, 0] <= min(plastic.max(), 0.80)
        difference = model[inside] / reference[inside, 1] - 1.0
        out["measured points up to 80 % plastic strain"] = int(inside.sum())
        out["root mean square difference to them, %"] = float(
            100.0 * np.sqrt(np.mean(difference**2))
        )
        out["largest difference to them, %"] = float(100.0 * np.max(np.abs(difference)))
        out["differences, %"] = np.round(100.0 * difference, 1).tolist()
    k1, q_lat, q_forest = deck_numbers()
    line = material_line(RUNS[tag][1], k1, q_lat, q_forest)
    grid = np.linspace(0.02, min(plastic.max(), 0.80), 40)
    ratio = np.interp(grid, plastic, stress) / np.interp(grid, line[:, 0], line[:, 1])
    out["run over material-line model up to 80 %: smallest, largest"] = [
        round(float(ratio.min()), 3),
        round(float(ratio.max()), 3),
    ]
    # the state at the measured onset of twinning (77 K: 80 % plastic strain)
    at_onset = float(REPORTED["onset, plastic strain"])
    if tag == "77K" and plastic.max() >= at_onset:
        strain_there = float(np.interp(at_onset, plastic, strain))
        stress_there = float(np.interp(at_onset, plastic, stress))
        k_frame = int(np.argmin(np.abs(frame_strain - strain_there)))
        axis_there = np.array(
            [np.interp(strain_there, frame_strain, axes[:, i]) for i in range(3)]
        )
        axis_there /= np.linalg.norm(axis_there)
        factor_there = twin_factors(axis_there)
        system = int(np.argmax(factor_there))
        reported_axis = REPORTED["onset, axis"] / np.linalg.norm(
            REPORTED["onset, axis"]
        )
        out["at 80 % plastic strain: engineering stress, MPa (measured 467)"] = (
            stress_there
        )
        out["at 80 %: true stress, MPa (reported 890)"] = stress_there * (
            1.0 + strain_there
        )
        out["at 80 %: tensile axis (largest component set to 9)"] = np.round(
            axis_there / np.abs(axis_there).max() * 9.0, 2
        ).tolist()
        out["at 80 %: angle of the axis to [-5 4 9], degrees"] = float(
            np.degrees(np.arccos(np.clip(axis_there @ reported_axis, -1.0, 1.0)))
        )
        out["at 80 %: twin system with the largest resolved shear stress"] = (
            describe_system(system)
        )
        out["at 80 %: its factor (0.4250 at [-5 4 9])"] = float(factor_there[system])
        out["at 80 %: resolved shear stress on it, MPa (reported 378)"] = float(
            stress_there * (1.0 + strain_there) * factor_there[system]
        )
        out["at 80 %: the same with the measured engineering stress, MPa"] = float(
            467.0 * (1.0 + strain_there) * factor_there[system]
        )
        out["at 80 %: mean twin fraction"] = float(
            np.interp(strain_there, strain, twin)
        )
        out["at 80 %: nearest lattice frame, strain"] = float(frame_strain[k_frame])
    over = np.nonzero(best >= TWIN_STRESS)[0]
    if len(over):
        k = int(over[0])
        f = 0.0 if k == 0 else (TWIN_STRESS - best[k - 1]) / (best[k] - best[k - 1])
        at = lambda v: (
            float(v[k]) if k == 0 else float(v[k - 1] + f * (v[k] - v[k - 1]))
        )
        onset_strain = at(frame_strain)
        axis = axes[k] / np.abs(axes[k]).max() * 9.0
        out["onset (378 MPa on a twin system): strain"] = onset_strain
        out["onset: plastic strain"] = float(np.interp(onset_strain, strain, plastic))
        out["onset: engineering stress, MPa"] = float(
            np.interp(onset_strain, strain, stress)
        )
        out["onset: true stress, MPa"] = at(frame_true)
        out["onset: twin system"] = describe_system(int(np.argmax(resolved[k])))
        out["onset: tensile axis (largest component set to 9)"] = np.round(
            axis, 2
        ).tolist()
        reported = REPORTED["onset, axis"] / np.linalg.norm(REPORTED["onset, axis"])
        out["onset: angle of the axis to [-5 4 9], degrees"] = float(
            np.degrees(np.arccos(np.clip(axes[k] @ reported, -1.0, 1.0)))
        )
        out["onset: mean twin fraction"] = float(np.interp(onset_strain, strain, twin))
    else:
        out["onset (378 MPa on a twin system)"] = "not reached"
    with (OUT / f"{name}_summary.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["quantity", "value"])
        writer.writerows(out.items())
    return {
        "summary": out,
        "strain": strain,
        "plastic": plastic,
        "stress": stress,
        "twin": twin,
        "frame_strain": frame_strain,
        "axes": axes,
        "best": best,
        "reference": reference,
    }


def figure(results: dict[str, dict[str, object]]) -> None:
    k1, q_lat, q_forest = deck_numbers()
    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.8))
    ax = axes[0]
    for tag, res in results.items():
        _, tau_c0, color = RUNS[tag]
        ax.plot(
            100 * res["plastic"],
            res["stress"],
            "-",
            color=color,
            lw=1.7,
            label=f"PINNACLE, {tag}",
        )
        line = material_line(tau_c0, k1, q_lat, q_forest)
        ax.plot(
            100 * line[:, 0],
            line[:, 1],
            ":",
            color=color,
            lw=1.1,
            label=f"material-line model, {tag}",
        )
        if len(res["reference"]):
            ax.plot(
                100 * res["reference"][:, 0],
                res["reference"][:, 1],
                "s",
                color=color,
                ms=4,
                mfc="none",
                label=f"measured, {tag} (digitized)",
            )
    for label, (name, color, style) in HELD_RUNS.items():
        if (OUT / name / "solver_history.csv").exists():
            held = load_curve(name)
            ax.plot(
                100 * held["plastic"],
                held["stress"],
                style,
                color=color,
                lw=0.9,
                alpha=0.75,
                label=f"{label} (first fit)",
            )
    ax.axvline(80.0, color="0.75", lw=0.7)
    ax.set_xlim(0.0, 125.0)
    ax.set_ylim(80.0, 860.0)
    ax.set_xlabel("plastic strain (%)")
    ax.set_ylabel("engineering stress (MPa)")
    ax.legend(frameon=False, fontsize=6.5, ncol=1, loc="upper left")
    ax = axes[1]
    for tag, res in results.items():
        ax.plot(
            100 * res["frame_strain"],
            res["best"],
            "-",
            color=RUNS[tag][2],
            lw=1.7,
            label=tag,
        )
    ax.axhline(
        TWIN_STRESS,
        color="k",
        lw=0.8,
        ls="--",
        label="twinning shear stress, 378 MPa (reported)",
    )
    ax.axvline(80.0, color="0.75", lw=0.7)
    ax.set_xlabel("strain (%)")
    ax.set_ylabel("largest resolved shear stress on a twin system (MPa)")
    ax.legend(frameon=False, fontsize=7.5, loc="lower right")
    ax = axes[2]
    for tag, res in results.items():
        cos_lam = np.clip(res["axes"] @ SLIP_DIRECTION, -1.0, 1.0)
        ax.plot(
            100 * res["frame_strain"],
            np.degrees(np.arccos(cos_lam)),
            "-",
            color=RUNS[tag][2],
            lw=1.7,
            label=f"PINNACLE, {tag}",
        )
    line = material_line(110.0, k1, q_lat, q_forest)
    ax.plot(
        100 * line[:, 0],
        np.degrees(np.arccos(np.clip(line[:, 3:6] @ SLIP_DIRECTION, -1.0, 1.0))),
        ":",
        color="tab:blue",
        lw=1.1,
        label="material-line model, 77K",
    )
    grid = np.linspace(0.0, 1.2, 121)
    lam0 = np.arccos(AXIS0 @ SLIP_DIRECTION)
    ax.plot(
        100 * grid,
        np.degrees(np.arcsin(np.sin(lam0) / (1.0 + grid))),
        "-",
        color="0.6",
        lw=0.8,
        label="single slip, closed form",
    )
    ax.axhline(30.0, color="0.75", lw=0.7, ls=":")
    ax.text(45.0, 30.3, "[0 0 1]-[-1 1 1] line", fontsize=7, color="0.4")
    reported = REPORTED["onset, axis"] / np.linalg.norm(REPORTED["onset, axis"])
    ax.plot(
        [80.0],
        [np.degrees(np.arccos(reported @ SLIP_DIRECTION))],
        "s",
        color="k",
        ms=5,
        label="axis at the onset of twinning, [-5 4 9] (reported)",
    )
    ax.set_xlabel("strain (%)")
    ax.set_ylabel("angle between the tensile axis and [-1 0 1] (degrees)")
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(FIGURES / "A6_crmnfeconi_123_tension.png", dpi=180)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--stages",
        nargs="+",
        default=["evaluate"],
        choices=["fit", "evaluate", "mesh"],
    )
    parser.add_argument("--tags", nargs="*", default=None, choices=list(RUNS))
    args = parser.parse_args()
    if "fit" in args.stages:
        for key, value in fit().items():
            print(f"fit: {key}: {value:.5g}")
    if "mesh" in args.stages:
        mesh_table()
    if "evaluate" not in args.stages:
        return
    tags = args.tags or [
        t for t in RUNS if (OUT / RUNS[t][0] / "lattice_rotation.npz").exists()
    ]
    factors = twin_factors(np.array([-5.0, 4.0, 9.0]) / np.sqrt(122.0))
    print(
        f"twin table at [-5 4 9]: largest factor {factors.max():.4f} on "
        f"{describe_system(int(np.argmax(factors)))};"
        f" 890 MPa times it = {890.0 * factors.max():.1f} MPa (reported 378)"
    )
    results = {tag: evaluate(tag, RUNS[tag][0]) for tag in tags}
    for tag, res in results.items():
        for key, value in res["summary"].items():
            print(f"{tag}: {key}: {value}")
    if results:
        figure(results)


if __name__ == "__main__":
    main()
