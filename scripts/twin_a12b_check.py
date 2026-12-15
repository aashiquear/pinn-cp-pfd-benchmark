"""Case A12b (docs/17 item 27): class P with a threshold of boundary motion against class V.

Case A12 compared the twin phase field (class P, the seeded lamella of case A4) with
twinning in the constitutive law (class V) on one crystal and one load, and found that the
classes agree in the twin fraction and differ in the stress: class V carries the critical
resolved shear stress of twin growth, the phase field without a threshold only the viscous
part of the boundary motion. Here the lamella plate gets the kernel
``ac_dissipation_threshold`` (PINNACLE Phase 65) with the threshold of class V as a driving
force, ``f_c = 16 MPa * gamma_tw`` (``decks/twin/A12b_mg_twin_lamella_threshold.i``).

Usage: python scripts/twin_a12b_check.py [--no-run]
Needs the runs of scripts/twin_a12_check.py in results/twin.
Writes results/twin/A12b_summary.csv and figures/twin/A12b_class_p_threshold.png.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import twin_a12_check as a12

CASE = "A12b_mg_twin_lamella_threshold"
TAU_GROWTH = 16.0  # MPa, reported_table (yaghoobi 2022 detwinning) Table 3
RAMP_END = 3.0  # s: the elongation of the A4 deck rises until t = 3 s and is held


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--no-run", action="store_true")
    args = parser.parse_args()
    wall_file = a12.RESULTS / "A12b_wall.json"
    wall = json.loads(wall_file.read_text()) if wall_file.exists() else {}
    if not args.no_run:
        wall[CASE] = a12.run(CASE)
        wall_file.write_text(json.dumps(wall, indent=1))
    eps0 = a12.twin_shear() * a12.schmid_c_axis()
    v = a12.class_v(a12.V_POINT, eps0)
    viscous = a12.class_p(a12.P_SEED, eps0)
    held = a12.class_p(CASE, eps0)
    plateau = TAU_GROWTH / a12.schmid_c_axis()
    rows: list[tuple[str, str, float, float]] = [
        (
            "both",
            "threshold as a driving force, f_c = tau_growth gamma_tw, MPa",
            TAU_GROWTH * a12.twin_shear(),
            float("nan"),
        ),
        (
            "both",
            "stress along c at the threshold, tau_growth / m, MPa",
            plateau,
            float("nan"),
        ),
    ]
    for label, run_ in (
        ("class P, viscous law (case A4)", viscous),
        ("class P, threshold", held),
    ):
        ramp = run_["t"] <= RAMP_END + 1e-9
        growing = ramp & (np.gradient(run_["fraction"], run_["t"]) > 0.01)
        at_end = int(np.nonzero(ramp)[0][-1])
        # the strain at which class V is compared: the end of its run if inside the ramp
        strain_c = min(float(v["strain"][-1]), float(run_["strain"][at_end]))
        rows += [
            (
                label,
                "stress at the start (after the first step), MPa",
                float(run_["stress"][0]),
                float("nan"),
            ),
            (
                label,
                "strain at which the twin fraction starts to rise",
                float(run_["strain"][growing][0]) if growing.any() else float("nan"),
                float("nan"),
            ),
            (
                label,
                "mean stress while the twin thickens (reference: class V), MPa",
                float(run_["stress"][growing].mean())
                if growing.any()
                else float("nan"),
                float(np.interp(strain_c, v["strain"], v["stress"])),
            ),
            (
                label,
                "stress at the end of the ramp (reference: tau_growth / m), MPa",
                float(run_["stress"][at_end]),
                plateau,
            ),
            (
                label,
                "twin fraction at the end of the ramp (reference: lever rule)",
                float(run_["fraction"][at_end]),
                float(run_["lever"][at_end]),
            ),
            (
                label,
                "mean stress over the last 0.3 % of strain of the ramp, MPa",
                float(
                    run_["stress"][
                        ramp & (run_["strain"] >= run_["strain"][at_end] - 0.003)
                    ].mean()
                ),
                plateau,
            ),
            (
                label,
                "stress at the end of the hold, MPa",
                float(run_["stress"][-1]),
                float("nan"),
            ),
            (
                label,
                "twin fraction at the end of the hold",
                float(run_["fraction"][-1]),
                float("nan"),
            ),
            (
                label,
                "stress at the comparison strain (reference: class V), MPa",
                float(np.interp(strain_c, run_["strain"][ramp], run_["stress"][ramp])),
                float(np.interp(strain_c, v["strain"], v["stress"])),
            ),
            (
                label,
                "twin fraction at the comparison strain (reference: class V)",
                float(
                    np.interp(strain_c, run_["strain"][ramp], run_["fraction"][ramp])
                ),
                float(np.interp(strain_c, v["strain"], v["fraction"])),
            ),
        ]
    h = a12.history(CASE)
    rows += [
        (
            "class P, threshold",
            "largest number of Newton iterations",
            float(h["newton_iters"].max()),
            float("nan"),
        ),
        (
            "class P, threshold",
            "steps not converged",
            float(np.sum(h["converged"] < 0.5)),
            0.0,
        ),
        (
            "class P, threshold",
            "wall time, s",
            float(wall.get(CASE, float("nan"))),
            float("nan"),
        ),
    ]

    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.7))
    ax = axes[0]
    ax.plot(
        100 * v["strain"],
        v["stress"],
        "-",
        color="k",
        lw=1.4,
        label="class V (constitutive law)",
    )
    ax.plot(
        100 * viscous["strain"],
        viscous["stress"],
        "-",
        color="tab:gray",
        lw=1.2,
        label="class P, viscous law",
    )
    ax.plot(
        100 * held["strain"],
        held["stress"],
        "-",
        color="tab:blue",
        lw=1.6,
        label="class P, threshold of boundary motion",
    )
    ax.axhline(plateau, color="k", ls=":", lw=0.8, label=r"$\tau_{growth}/m$ = 32 MPa")
    ax.set_xlabel("strain along c (%)")
    ax.set_ylabel("stress along c (MPa)")
    ax.set_ylim(-62.0, 60.0)
    ax.legend(frameon=False, fontsize=8)
    ax = axes[1]
    ax.plot(100 * v["strain"], v["fraction"], "-", color="k", lw=1.4, label="class V")
    ax.plot(
        100 * viscous["strain"],
        viscous["fraction"],
        "-",
        color="tab:gray",
        lw=1.2,
        label="class P, viscous law",
    )
    ax.plot(
        100 * held["strain"],
        held["fraction"],
        "-",
        color="tab:blue",
        lw=1.6,
        label="class P, threshold",
    )
    ax.set_xlabel("strain along c (%)")
    ax.set_ylabel("twin fraction")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    figures = a12.ROOT / "figures" / "twin"
    fig.savefig(figures / "A12b_class_p_threshold.png", dpi=200)
    plt.close(fig)

    with (a12.RESULTS / "A12b_summary.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", "quantity", "pinnacle", "reference"])
        writer.writerows(rows)
    for case, name, value, reference in rows:
        print(f"{case:32s} {name:66s} {value:12.6g} {reference:12.6g}")


if __name__ == "__main__":
    main()
