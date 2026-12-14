"""Case A12 (docs/17 section 7): twinning in the constitutive law against the twin phase field.

One magnesium crystal pulled along its c axis without strain in the third direction:

* class V, ``decks/twin/A12_mg_c_tension_class_v.i``: the twin volume fraction is a state of
  the crystal-plasticity law (PINNACLE ADR 0068), two elements, uniform fields;
* class V on the plate mesh, ``decks/twin/A12_mg_c_tension_class_v_plate.i``: the same law
  on 2,400 elements, for the cost;
* class P, ``decks/twin/A4_mg_twin_lamella_thickening.i``: the twin is an order parameter,
  a seeded lamella thickens;
* class P, ``decks/twin/A4_mg_twin_nucleation_at_boundary.i``: the lamella nucleates.

The script runs the four decks with ``pinnacle run`` on one machine and compares the stress
against the strain, the twin fraction against the strain and the wall time. Both classes
share the kinematics of the twin: a fraction f lengthens the crystal by gamma_tw m f, with
gamma_tw m = 0.0643 (m the Schmid factor of the twin system for a load along c). The twin
fraction of each run is compared with that lever rule; the stress levels are not expected
to agree and the record says why.

Usage: python scripts/twin_a12_check.py [--no-run]
Writes results/twin/A12_summary.csv and figures/twin/A12_class_v_against_class_p.png.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "twin"
V_POINT = "A12_mg_c_tension_class_v"
V_PLATE = "A12_mg_c_tension_class_v_plate"
P_SEED = "A4_mg_twin_lamella_thickening"
P_NUC = "A4_mg_twin_nucleation_at_boundary"
CASES = [V_POINT, V_PLATE, P_SEED, P_NUC]

# class V (decks A12): elastic constants of the deck, MPa; c axis along x
C11, C12, C13, C33 = 59400.0, 25610.0, 21440.0, 61600.0
C_OVER_A = 1.624
# class P (decks A4): isotropic stiffness of the deck, plate height, um
YOUNG, POISSON, HEIGHT, AREA = 48490.0, 0.2897, 60.0, 2400.0


def twin_shear() -> float:
    """Shear of the {10-12} extension twin for c/a (the value both classes compute)."""
    return abs(C_OVER_A**2 - 3.0) / (math.sqrt(3.0) * C_OVER_A)


def schmid_c_axis() -> float:
    """Schmid factor of a {10-12} twin system for a load along c."""
    angle = math.atan2(C_OVER_A, math.sqrt(3.0))  # twin-plane normal against the c axis
    return 0.5 * math.sin(2.0 * angle)


def history(case: str) -> dict[str, np.ndarray]:
    with (RESULTS / case / "solver_history.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    return {
        key: np.array([float(row[key]) for row in rows])
        for key in rows[0]
        if rows[0][key] not in ("", None)
    }


def run(case: str) -> float:
    start = time.time()
    subprocess.run(
        ["pinnacle", "run", f"{case}.i"], check=True, cwd=ROOT / "decks" / "twin"
    )
    return time.time() - start


def class_v(case: str, eps0: float) -> dict[str, np.ndarray]:
    """Strain, stress, fraction and lever rule of a class V run (load along x, c along x)."""
    h = history(case)
    strain = h["mean_strain_00"]
    stress, lateral = h["mean_stress_00"], h["mean_stress_22"]
    # elastic strain along c under the stresses along c (x) and along z; hexagonal symmetry
    det = C33 * (C11 + C12) - 2.0 * C13**2
    s33, s13 = (C11 + C12) / det, -C13 / det
    elastic = s33 * stress + s13 * lateral
    return {
        "strain": strain,
        "stress": stress,
        "fraction": h["mean_twin_fraction"],
        "lever": (strain - elastic) / eps0,
    }


def class_p(case: str, eps0: float) -> dict[str, np.ndarray]:
    """Strain, stress, fraction and lever rule of a class P run (load along y, c along y)."""
    h = history(case)
    strain, stress = h["mean_strain_11"], h["mean_stress_11"]
    elastic = stress * (1.0 - POISSON**2) / YOUNG
    return {
        "t": h["t"],
        "strain": strain,
        "stress": stress,
        "fraction": h["mass"] / AREA,
        "lever": (strain - elastic) / eps0,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--no-run", action="store_true", help="evaluate existing results"
    )
    args = parser.parse_args()

    wall_path = RESULTS / "A12_wall.json"
    wall = json.loads(wall_path.read_text()) if wall_path.exists() else {}
    if not args.no_run:
        for case in CASES:
            wall[case] = run(case)
            RESULTS.mkdir(parents=True, exist_ok=True)
            wall_path.write_text(json.dumps(wall, indent=1))

    gamma_tw, m = twin_shear(), schmid_c_axis()
    eps0 = gamma_tw * m
    v, v_plate = class_v(V_POINT, eps0), class_v(V_PLATE, eps0)
    seed, nuc = class_p(P_SEED, eps0), class_p(P_NUC, eps0)

    rows: list[tuple[str, str, float, float]] = [
        ("both", "twin shear gamma_tw", gamma_tw, math.nan),
        (
            "both",
            "strain of the crystal per unit twin fraction, gamma_tw m",
            eps0,
            math.nan,
        ),
    ]

    def add(
        case: str, quantity: str, value: float, reference: float = math.nan
    ) -> None:
        rows.append((case, quantity, float(value), float(reference)))

    # class V
    growing = v["fraction"] > 1.0e-3
    add(
        V_POINT,
        "stress when the twin fraction passes 0.001, MPa",
        v["stress"][growing][0],
    )
    add(V_POINT, "stress at the end, MPa", v["stress"][-1])
    add(V_POINT, "strain at the end", v["strain"][-1])
    add(
        V_POINT,
        "twin fraction at the end (reference: lever rule)",
        v["fraction"][-1],
        v["lever"][-1],
    )
    add(
        V_POINT,
        "largest difference of the twin fraction from the lever rule",
        np.abs(v["fraction"] - v["lever"]).max(),
        0.0,
    )
    add(
        V_PLATE,
        "largest difference of the stress from the two-element run, MPa",
        np.abs(v_plate["stress"] - v["stress"]).max(),
        0.0,
    )
    add(
        V_PLATE,
        "largest difference of the twin fraction from the two-element run",
        np.abs(v_plate["fraction"] - v["fraction"]).max(),
        0.0,
    )
    # class P, seeded lamella: the ramp ends at t = 3 s
    ramp = seed["t"] <= 3.0 + 1.0e-9
    add(P_SEED, "stress at the start (after the first step), MPa", seed["stress"][0])
    add(P_SEED, "largest stress during the ramp, MPa", seed["stress"][ramp].max())
    add(P_SEED, "stress at the end of the ramp, MPa", seed["stress"][ramp][-1])
    add(P_SEED, "strain at the end of the ramp", seed["strain"][ramp][-1])
    add(
        P_SEED,
        "twin fraction at the end of the ramp (reference: lever rule)",
        seed["fraction"][ramp][-1],
        seed["lever"][ramp][-1],
    )
    # class P, nucleation
    first = int(np.argmax(nuc["fraction"] > 1.0e-3))
    add(P_NUC, "stress before the nucleation event, MPa", nuc["stress"][first - 1])
    add(P_NUC, "strain before the nucleation event", nuc["strain"][first - 1])
    add(P_NUC, "stress at the end, MPa", nuc["stress"][-1])
    add(P_NUC, "strain at the end", nuc["strain"][-1])
    add(
        P_NUC,
        "twin fraction at the end (reference: lever rule)",
        nuc["fraction"][-1],
        nuc["lever"][-1],
    )
    # the two classes at one strain
    at = min(v["strain"][-1], nuc["strain"][-1], seed["strain"][-1])
    add("both", "strain of the comparison", at)
    f_v = float(np.interp(at, v["strain"], v["fraction"]))
    f_seed = float(np.interp(at, seed["strain"], seed["fraction"]))
    f_nuc = float(np.interp(at, nuc["strain"], nuc["fraction"]))
    add(V_POINT, "twin fraction at that strain", f_v)
    add(P_SEED, "twin fraction at that strain (reference: class V)", f_seed, f_v)
    add(P_NUC, "twin fraction at that strain (reference: class V)", f_nuc, f_v)
    add(V_POINT, "stress at that strain, MPa", np.interp(at, v["strain"], v["stress"]))
    add(
        P_SEED,
        "stress at that strain, MPa",
        np.interp(at, seed["strain"], seed["stress"]),
    )
    add(
        P_NUC, "stress at that strain, MPa", np.interp(at, nuc["strain"], nuc["stress"])
    )
    for case in CASES:
        if case in wall:
            add(case, "wall time, s", wall[case])
        add(case, "steps", len(history(case)["step"]))

    RESULTS.mkdir(parents=True, exist_ok=True)
    with (RESULTS / "A12_summary.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", "quantity", "pinnacle", "reference"])
        writer.writerows(rows)
    for case, quantity, value, reference in rows:
        print(f"{case:38s} {quantity:66s} {value:12.5g} {reference:12.5g}")

    # figure: stress against strain (whole range and the low-stress range), fraction
    plt.rcParams.update(
        {"font.size": 11, "font.weight": "bold", "axes.labelweight": "bold"}
    )
    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.4))
    curves = [
        (v, "tab:red", "-", "class V: fraction in the constitutive law"),
        (seed, "tab:blue", "-", "class P: seeded lamella"),
        (nuc, "tab:green", "-", "class P: lamella nucleates"),
    ]
    for ax, upper in ((axes[0], None), (axes[1], 60.0)):
        for data, color, style, label in curves:
            ax.plot(
                np.concatenate([[0.0], 100.0 * data["strain"]])
                if data is not seed
                else 100.0 * data["strain"],
                np.concatenate([[0.0], data["stress"]])
                if data is not seed
                else data["stress"],
                style,
                color=color,
                lw=2.0,
                label=label,
            )
        ax.set_xlabel("strain along c, %")
        ax.set_ylabel("stress along c, MPa")
        ax.set_xlim(left=0.0)
        if upper is None:
            ax.set_title("stress against strain")
            ax.set_ylim(0.0, 1.3 * float(nuc["stress"].max()))
            ax.legend(frameon=False, fontsize=9, loc="upper right")
        else:
            ax.set_title("the same below 60 MPa")
            ax.set_ylim(
                1.1 * min(float(nuc["stress"].min()), float(seed["stress"].min())),
                upper,
            )
            ax.axhline(0.0, color="0.6", lw=0.8)
    strain_line = np.linspace(0.0, 0.019, 50)
    axes[2].plot(
        100.0 * strain_line,
        strain_line / eps0,
        ":",
        color="k",
        lw=1.5,
        label="all strain carried by the twin",
    )
    for data, color, style, label in curves:
        axes[2].plot(
            100.0 * data["strain"],
            data["fraction"],
            style,
            color=color,
            lw=2.0,
            label=label,
        )
    axes[2].set_xlabel("strain along c, %")
    axes[2].set_ylabel("twin volume fraction")
    axes[2].set_title("twin fraction against strain")
    axes[2].set_xlim(left=0.0)
    axes[2].set_ylim(bottom=0.0)
    axes[2].legend(frameon=False, fontsize=9, loc="upper left")
    for ax in axes:
        for label in ax.get_xticklabels() + ax.get_yticklabels():
            label.set_fontweight("bold")
    fig.tight_layout()
    figures = ROOT / "figures" / "twin"
    figures.mkdir(parents=True, exist_ok=True)
    fig.savefig(figures / "A12_class_v_against_class_p.png", dpi=200)


if __name__ == "__main__":
    main()
