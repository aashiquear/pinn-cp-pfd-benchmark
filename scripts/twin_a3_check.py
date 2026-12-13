"""Case A3 with magnesium (docs/17 section 7): one crystal, c axis along the load.

Runs the three decks of ``decks/twin/A3_mg_c_*.i`` with ``pinnacle run`` and compares the
history with the closed form of the pseudo-slip twin law (PINNACLE ADR 0068):

* plateau stress  sigma = tau_tw / m * (gamma_dot / gamma0)^(1/n) * (1 - f)^(-1/n),
  with gamma_dot = eps_dot_p / (6 m) on each of the six {10-12} variants;
* twin fraction   f = eps_p / (gamma_tw m), eps_p = ln(1 + eps) - sigma / E_c;
* nucleation peak (21 / 16) of the plateau stress at f = 0;
* compression along c: no twinning.

``m`` is the Schmid factor of the twin systems for a load along c, ``gamma_tw`` the twin
shear, ``E_c = C33 - 2 C13^2 / (C11 + C12)`` the Young modulus along c.

Usage: python scripts/twin_a3_check.py [--no-run]
Writes results/twin/A3_summary.csv and figures/twin/A3_mg_c_axis.png.
"""

from __future__ import annotations

import argparse
import csv
import math
import subprocess
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pinnacle.materials.slip_systems import hcp_slip_systems

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    "A3_mg_c_tension_cycle",
    "A3_mg_c_compression",
    "A3_mg_c_tension_cycle_nucleation",
]
C11, C12, C13, C33 = 59400.0, 25610.0, 21440.0, 61600.0  # MPa, as in the decks
TAU_TW, TAU_NUC, TAU_PYR = 16.0, 21.0, 70.0  # MPa
GAMMA0, N_RATE, EPS_DOT = 1.0e-3, 20.0, 1.0e-3


def history(case: str) -> list[dict[str, float]]:
    path = ROOT / "results" / "twin" / case / "solver_history.csv"
    with path.open() as handle:
        return [
            {k: float(v) for k, v in row.items() if v not in ("", None)}
            for row in csv.DictReader(handle)
        ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--no-run", action="store_true", help="only evaluate existing results"
    )
    args = parser.parse_args()

    table = hcp_slip_systems(c_over_a=1.624, twin_families=["tensile_1012"])
    gamma_tw = float(table["twin_shear"][0])
    m = abs(float(table["twin_directions"][0][2] * table["twin_normals"][0][2]))
    e_c = C33 - 2.0 * C13**2 / (C11 + C12)
    rate = (EPS_DOT / (6.0 * m) / GAMMA0) ** (1.0 / N_RATE)

    wall = {}
    if not args.no_run:
        for case in CASES:
            start = time.time()
            # output_dir of the decks is relative to the working directory: run in the deck folder
            deck_dir = ROOT / "decks" / "twin"
            subprocess.run(["pinnacle", "run", f"{case}.i"], check=True, cwd=deck_dir)
            wall[case] = time.time() - start

    rows = {case: history(case) for case in CASES}
    out = []

    def add(case: str, quantity: str, model: float, closed: float) -> None:
        dev = (model - closed) / closed if closed else model - closed
        out.append([case, quantity, f"{model:.6g}", f"{closed:.6g}", f"{dev:.3g}"])

    for case in ("A3_mg_c_tension_cycle", "A3_mg_c_tension_cycle_nucleation"):
        hist = rows[case]
        for row in hist[: len(hist) // 2]:
            eps = row["gauge_strain"]
            if not any(abs(eps - target) < 1e-9 for target in (0.005, 0.01)):
                continue
            sigma, f = row["reaction_x"], row["mean_twin_fraction"]
            add(
                case,
                f"stress at {eps:.3f} (MPa)",
                sigma,
                TAU_TW / m * rate * (1.0 - f) ** (-1.0 / N_RATE),
            )
            add(
                case,
                f"twin fraction at {eps:.3f}",
                f,
                (math.log1p(eps) - sigma / e_c) / (gamma_tw * m),
            )
        back = hist[-1]
        add(
            case,
            "twin fraction at the end of the return",
            back["mean_twin_fraction"],
            0.0,
        )
        add(
            case,
            "stress at 0.005 on the return (MPa)",
            hist[29]["reaction_x"],
            -TAU_TW / m * rate,
        )
    peak = max(r["reaction_x"] for r in rows["A3_mg_c_tension_cycle_nucleation"])
    add(
        "A3_mg_c_tension_cycle_nucleation",
        "peak stress (MPa)",
        peak,
        TAU_NUC / m * rate,
    )
    comp = rows["A3_mg_c_compression"]
    add(
        "A3_mg_c_compression",
        "largest twin fraction",
        max(r["mean_twin_fraction"] for r in comp),
        0.0,
    )
    add(
        "A3_mg_c_compression",
        "stress at -0.002 (MPa)",
        comp[3]["reaction_x"],
        e_c * math.log1p(-0.002),
    )

    summary = ROOT / "results" / "twin" / "A3_summary.csv"
    with summary.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            ["case", "quantity", "pinnacle", "closed_form", "relative_deviation"]
        )
        writer.writerows(out)
    for line in out:
        print(" | ".join(line))
    for case, seconds in wall.items():
        print(f"wall {case}: {seconds:.0f} s")
    print(
        f"gamma_tw = {gamma_tw:.4f}, m = {m:.4f}, E_c = {e_c:.0f} MPa, rate factor = {rate:.4f}"
    )

    fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.6))
    labels = {
        "A3_mg_c_tension_cycle": "tension along c and back",
        "A3_mg_c_tension_cycle_nucleation": "with nucleation resistance 21 MPa",
        "A3_mg_c_compression": "compression along c",
    }
    for case, style in zip(CASES, ("-o", "-s", "--^"), strict=True):
        eps = [0.0] + [100.0 * r["gauge_strain"] for r in rows[case]]
        axes[0].plot(
            eps,
            [0.0] + [r["reaction_x"] for r in rows[case]],
            style,
            ms=3,
            lw=1,
            label=labels[case],
        )
        axes[1].plot(
            eps,
            [0.0] + [r["mean_twin_fraction"] for r in rows[case]],
            style,
            ms=3,
            lw=1,
            label=labels[case],
        )
    plateau = TAU_TW / m * rate
    axes[0].axhline(plateau, color="0.5", lw=0.8, ls=":")
    axes[0].axhline(-plateau, color="0.5", lw=0.8, ls=":")
    axes[0].axhline(TAU_NUC / m * rate, color="0.5", lw=0.8, ls="-.")
    grid = [i * 1e-4 for i in range(8, 101)]
    axes[1].plot(
        [100 * e for e in grid],
        [(math.log1p(e) - plateau / e_c) / (gamma_tw * m) for e in grid],
        color="0.5",
        lw=0.8,
        ls=":",
        label="closed form (loading)",
    )
    axes[0].set_xlabel("strain along c (%)")
    axes[0].set_ylabel("stress (MPa)")
    axes[0].set_ylim(-120, 60)
    axes[1].set_xlabel("strain along c (%)")
    axes[1].set_ylabel("twin volume fraction")
    axes[0].legend(fontsize=7)
    axes[1].legend(fontsize=7)
    fig.tight_layout()
    figure = ROOT / "figures" / "twin" / "A3_mg_c_axis.png"
    fig.savefig(figure, dpi=200)
    print(f"wrote {summary.relative_to(ROOT)} and {figure.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
