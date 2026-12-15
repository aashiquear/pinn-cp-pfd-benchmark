"""Case A2b (docs/17 item 27): a twin boundary with a threshold of motion (PINNACLE Phase 65).

The strip of case A2 with the kernel ``ac_dissipation_threshold`` on the row of the twin
order parameter: the rate-independent dissipation ``f_c |d eta/dt|`` beside the viscous one.
The boundary moves only while the resolved shear stress exceeds ``tau_c = f_c / gamma``.

Held load, ``decks/twin/A2b_twin_boundary_threshold_strip.i`` and variants written here:

    T(t) = T_inf - (T_inf - T0) exp(-t / t_r),   T_inf = (U -/+ tau_c H / mu) / gamma,
    t_r = H / (6 L delta mu gamma^2)

for growth (U = 0.05, minus sign) and for the way back (U = 0, plus sign); no motion for a
stress inside the band (U = 0.035). The sign of the rate is smoothed over ``rate_scale``;
the growth case is run with three values.

Load cycle, ``decks/twin/A2b_twin_boundary_threshold_cycle.i``: U goes 0.03 -> 0.06 -> 0 ->
0.06 at the rate 2e-5. The stress follows U while it lies within ``tau_c`` of zero and stays
at ``+/- (tau_c + tau_v)`` while the boundary moves, ``tau_v = (dU/dt) / (6 L delta gamma^2)``.

The twin thickness is measured as the integral of h(eta) = 3 eta^2 - 2 eta^3 over the height
(the transformed fraction, which sets the stress) and as the place of eta = 1/2.

Usage: python scripts/twin_threshold_check.py [--no-run] [--threads 2]
Writes results/twin/A2b_summary.csv, results/twin/A2b_cycle.csv,
figures/twin/A2b_twin_boundary_threshold.png.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DECKS = ROOT / "decks" / "twin"
RESULTS = ROOT / "results" / "twin"
HELD, CYCLE = "A2b_twin_boundary_threshold_strip", "A2b_twin_boundary_threshold_cycle"
# as in the decks (dimensionless)
GAMMA, START, MOBILITY, DELTA, MU, HEIGHT, F_C = 0.1, 0.3, 10.0, 0.02, 1.0, 1.0, 1.0e-3
TAU_C = F_C / GAMMA
T_R = HEIGHT / (6.0 * MOBILITY * DELTA * MU * GAMMA**2)
KNOTS = np.array([[0.0, 0.03], [1500.0, 0.06], [4500.0, 0.0], [7500.0, 0.06]])
RATE = 2.0e-5
TAU_V = RATE / (6.0 * MOBILITY * DELTA * GAMMA**2)

# variants of the held deck: name -> (top displacement, rate_scale, kernel kept)
VARIANTS = {
    "A2b_growth_rate_scale_1e-4": (0.05, 1.0e-4, True),
    "A2b_growth_rate_scale_1e-6": (0.05, 1.0e-6, True),
    "A2b_back": (0.0, 1.0e-5, True),
    "A2b_band": (0.035, 1.0e-5, True),
    "A2b_band_viscous": (0.035, None, False),
    "A2b_growth_viscous": (0.05, None, False),
}


def variant_deck(name: str, top: float, rate_scale: float | None, kept: bool) -> Path:
    text = (DECKS / f"{HELD}.i").read_text()

    def swap(old: str, new: str) -> None:
        nonlocal text
        if text.count(old) != 1:
            raise SystemExit(f"{HELD}.i: expected one {old!r}")
        text = text.replace(old, new)

    # the variant deck lies in results/twin; paths in a deck are relative to its folder
    swap(f"../../results/twin/{HELD}", f"../twin/{name}")
    swap("values     = [0.05, 0.0]", f"values     = [{top!r}, 0.0]")
    if kept:
        swap("rate_scale = 1.0e-5", f"rate_scale = {rate_scale!r}")
    else:
        start = text.index("  [./resistance]")
        end = text.index("  []\n", start) + len("  []\n")
        text = text[:start] + text[end:]
    path = RESULTS / f"{name}.i"
    path.write_text(text)
    return path


def run(deck: Path, threads: int) -> float:
    env = dict(os.environ)
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        env[key] = str(threads)
    start = time.time()
    subprocess.run(["pinnacle", "run", deck.name], check=True, cwd=deck.parent, env=env)
    return time.time() - start


def history(case: str) -> dict[str, np.ndarray]:
    path = RESULTS / case / "solver_history.csv"
    with path.open() as handle:
        names = handle.readline().strip().split(",")
    data = np.atleast_2d(np.loadtxt(path, delimiter=",", skiprows=1))
    return {name: data[:, i] for i, name in enumerate(names)}


def profile(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Height and eta along the left edge of the strip, from a VTK file of PINNACLE."""
    lines = path.read_text().splitlines()
    nodes = values = None
    for i, line in enumerate(lines):
        parts = line.split()
        if parts[:1] == ["POINTS"]:
            n = int(parts[1])
            nodes = np.array(
                [row.split() for row in lines[i + 1 : i + 1 + n]], dtype=float
            )
        elif parts[:2] == ["SCALARS", "field_eta"] and nodes is not None:
            values = np.array(lines[i + 2 : i + 2 + nodes.shape[0]], dtype=float)
    if nodes is None or values is None:
        raise SystemExit(f"{path}: no field_eta")
    column = nodes[:, 0] == nodes[:, 0].min()
    order = np.argsort(nodes[column, 1])
    return nodes[column, 1][order], values[column][order]


def measures(y: np.ndarray, eta: np.ndarray) -> tuple[float, float, float]:
    """Transformed thickness (integral of h), place of eta = 1/2, integral of eta."""
    transformed = float(np.trapezoid(eta * eta * (3.0 - 2.0 * eta), y))
    place = float(np.interp(0.5, eta[::-1], y[::-1])) if eta.max() > 0.5 else 0.0
    return transformed, place, float(np.trapezoid(eta, y))


def series(case: str) -> dict[str, np.ndarray]:
    """Time, thickness measures of every recorded step of a run."""
    folder = RESULTS / case
    steps = sorted(
        int(p.stem[len("fields_step") :]) for p in folder.glob("fields_step*.vtk")
    )
    rows = [measures(*profile(folder / f"fields_step{step:04d}.vtk")) for step in steps]
    return {"index": np.array(steps), "measures": np.array(rows)}


def snapshot_times(case: str, count: int, every: int) -> np.ndarray:
    """Times of the field series: the initial state, every k-th step, the last step."""
    t = history(case)["t"]
    picked = [0.0] + [float(t[i]) for i in range(every - 1, len(t), every)]
    if abs(picked[-1] - t[-1]) > 1e-9:
        picked.append(float(t[-1]))
    if len(picked) != count:
        raise SystemExit(
            f"{case}: {count} field files for {len(picked)} expected times"
        )
    return np.array(picked)


def closed(
    time_: np.ndarray, top: float, direction: float, tau_c: float = TAU_C
) -> np.ndarray:
    limit = (top - direction * tau_c * HEIGHT / MU) / GAMMA
    return limit - (limit - START) * np.exp(-time_ / T_R)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--no-run", action="store_true")
    parser.add_argument("--threads", type=int, default=2)
    args = parser.parse_args()
    figures = ROOT / "figures" / "twin"
    figures.mkdir(parents=True, exist_ok=True)
    wall_path = RESULTS / "A2b_wall.json"
    wall: dict[str, float] = (
        json.loads(wall_path.read_text()) if wall_path.exists() else {}
    )
    if not args.no_run:
        wall[HELD] = run(DECKS / f"{HELD}.i", args.threads)
        for name, (top, rate_scale, kept) in VARIANTS.items():
            wall[name] = run(variant_deck(name, top, rate_scale, kept), args.threads)
        wall[CYCLE] = run(DECKS / f"{CYCLE}.i", args.threads)
        wall_path.write_text(json.dumps(wall, indent=1))

    rows: list[tuple[str, str, float, float]] = []
    held: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    cases = {HELD: (0.05, 1.0e-5, True), **VARIANTS}
    for name in cases:
        data = series(name)
        times = snapshot_times(name, len(data["index"]), 2)
        held[name] = (times, data["measures"])
    labels = {
        HELD: ("growth, U = 0.05, rate_scale 1e-5", closed(120.0, 0.05, 1.0)),
        "A2b_growth_rate_scale_1e-4": (
            "growth, rate_scale 1e-4",
            closed(120.0, 0.05, 1.0),
        ),
        "A2b_growth_rate_scale_1e-6": (
            "growth, rate_scale 1e-6",
            closed(120.0, 0.05, 1.0),
        ),
        "A2b_growth_viscous": (
            "growth, viscous law (no kernel)",
            closed(120.0, 0.05, 1.0, 0.0),
        ),
        "A2b_back": ("way back, U = 0", closed(120.0, 0.0, -1.0)),
        "A2b_band": ("inside the band, U = 0.035", START),
        "A2b_band_viscous": (
            "U = 0.035, viscous law (no kernel)",
            closed(120.0, 0.035, 1.0, 0.0),
        ),
    }
    for name, (label, reference) in labels.items():
        times, m = held[name]
        rows.append(
            (name, f"{label}: transformed thickness at t = 120", m[-1, 0], reference)
        )
        rows.append(
            (name, f"{label}: place of eta = 1/2 at t = 120", m[-1, 1], reference)
        )
        rows.append((name, f"{label}: integral of eta at t = 120", m[-1, 2], reference))
        rows.append(
            (
                name,
                f"{label}: largest number of Newton iterations",
                float(history(name)["newton_iters"].max()),
                float("nan"),
            )
        )
        rows.append(
            (name, f"{label}: wall time, s", wall.get(name, float("nan")), float("nan"))
        )

    # ---- the cycle
    data = series(CYCLE)
    times = snapshot_times(CYCLE, len(data["index"]), 5)
    top = np.interp(times, KNOTS[:, 0], KNOTS[:, 1])
    thickness = data["measures"][:, 0]
    stress = MU * (top - GAMMA * thickness) / HEIGHT
    with (RESULTS / "A2b_cycle.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "t",
                "top_displacement",
                "transformed_thickness",
                "place_eta_half",
                "shear_stress",
            ]
        )
        writer.writerows(
            zip(times, top, thickness, data["measures"][:, 1], stress, strict=True)
        )
    plateau = TAU_C + TAU_V

    def window(t0: float, t1: float) -> np.ndarray:
        return (times >= t0) & (times <= t1)

    up1, down, up2 = (
        window(1000.0, 1500.0),
        window(3500.0, 4500.0),
        window(6500.0, 7500.0),
    )
    # After the reversal at U = 0 the boundary still moves back while the viscous part of
    # the stress relaxes (for the time t_r ln 2, by tau_v (1 - ln 2) / gamma); then it
    # stands still until the stress reaches +tau_c.
    relax = window(4500.0, 4500.0 + 200.0)
    still = window(4500.0 + 200.0, 4500.0 + 0.8 * 2.0 * TAU_C / RATE)
    slope = np.polyfit(top[still], stress[still], 1)[0]
    moved = float(np.ptp(thickness[still]))
    relaxed = float(thickness[relax][0] - thickness[relax][-1])
    turn_high = thickness[np.argmin(np.abs(times - 1500.0))]
    turn_low = thickness[np.argmin(np.abs(times - 4500.0))]
    rows += [
        (
            CYCLE,
            "stress while the boundary moves forward, first loading",
            stress[up1].mean(),
            plateau,
        ),
        (CYCLE, "stress while the boundary moves back", stress[down].mean(), -plateau),
        (
            CYCLE,
            "stress while the boundary moves forward, second loading",
            stress[up2].mean(),
            plateau,
        ),
        (
            CYCLE,
            "height of the loop of stress against displacement",
            stress[up2].mean() - stress[down].mean(),
            2.0 * plateau,
        ),
        (
            CYCLE,
            "slope of stress against displacement inside the band (mu / H)",
            slope,
            MU / HEIGHT,
        ),
        (
            CYCLE,
            "way back after the reversal while the viscous stress relaxes",
            relaxed,
            TAU_V * (1.0 - np.log(2.0)) * HEIGHT / (MU * GAMMA),
        ),
        (
            CYCLE,
            "change of the thickness while the stress crosses the band",
            moved,
            0.0,
        ),
        (
            CYCLE,
            "transformed thickness at U = 0.06 (first turn)",
            turn_high,
            (0.06 - plateau * HEIGHT / MU) / GAMMA,
        ),
        (
            CYCLE,
            "transformed thickness at U = 0 (second turn)",
            turn_low,
            (0.0 + plateau * HEIGHT / MU) / GAMMA,
        ),
        (
            CYCLE,
            "largest number of Newton iterations",
            float(history(CYCLE)["newton_iters"].max()),
            float("nan"),
        ),
        (
            CYCLE,
            "steps not converged",
            float(np.sum(history(CYCLE)["converged"] < 0.5)),
            0.0,
        ),
        (CYCLE, "wall time, s", wall.get(CYCLE, float("nan")), float("nan")),
    ]

    # ---- figure
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 3.9))
    t = np.linspace(0.0, 120.0, 200)
    ax = axes[0]
    for name, color, text in (
        ("A2b_growth_viscous", "tab:gray", "U = 0.05, viscous law"),
        (HELD, "tab:blue", "U = 0.05, threshold"),
        ("A2b_band_viscous", "silver", "U = 0.035, viscous law"),
        ("A2b_band", "tab:green", "U = 0.035, threshold (in the band)"),
        ("A2b_back", "tab:red", "U = 0, threshold (way back)"),
    ):
        times_, m = held[name]
        ax.plot(times_, m[:, 0], "o", ms=2.5, color=color, label=text)
    for top_, direction, tau in (
        (0.05, 1.0, 0.0),
        (0.05, 1.0, TAU_C),
        (0.035, 1.0, 0.0),
        (0.0, -1.0, TAU_C),
    ):
        ax.plot(t, closed(t, top_, direction, tau), "k-", lw=0.8)
    ax.plot(t, np.full_like(t, START), "k-", lw=0.8, label="closed form")
    ax.set_xlabel("time (dimensionless)")
    ax.set_ylabel("transformed thickness / strip height")
    ax.set_title("(a) held load")
    ax.set_ylim(0.13, 0.60)
    ax.legend(frameon=False, fontsize=7, ncol=2, loc="upper left")
    ax = axes[1]
    for name, color, text in (
        ("A2b_growth_rate_scale_1e-4", "tab:orange", "rate_scale 1e-4"),
        (HELD, "tab:blue", "rate_scale 1e-5"),
        ("A2b_growth_rate_scale_1e-6", "tab:purple", "rate_scale 1e-6"),
    ):
        times_, m = held[name]
        ax.plot(
            times_,
            100.0
            * (m[:, 0] - closed(times_, 0.05, 1.0))
            / (closed(times_, 0.05, 1.0) - START + 1e-30).clip(1e-4),
            color=color,
            label=text,
        )
    ax.axhline(0.0, color="k", lw=0.6)
    ax.set_ylim(-1.0, 2.0)
    ax.set_xlabel("time (dimensionless)")
    ax.set_ylabel("difference to closed form\n(% of the distance moved)")
    ax.set_title("(b) growth: smoothing of the sign")
    ax.legend(frameon=False, fontsize=8)
    ax = axes[2]
    ax.plot(top, stress, "-", color="tab:blue", lw=1.4, label="PINNACLE")
    for level, style, text in (
        (TAU_C, ":", r"$\pm\tau_c$"),
        (plateau, "--", r"$\pm(\tau_c+\tau_v)$"),
    ):
        ax.axhline(level, color="k", ls=style, lw=0.8, label=text)
        ax.axhline(-level, color="k", ls=style, lw=0.8)
    ax.axhline(0.0, color="gray", lw=0.5)
    ax.set_xlabel("top displacement U")
    ax.set_ylabel(r"shear stress $\tau=\mu\,(U-\gamma T)/H$")
    ax.set_title("(c) load cycle")
    ax.legend(
        frameon=False, fontsize=8, loc="lower center", bbox_to_anchor=(0.47, 0.07)
    )
    fig.tight_layout()
    fig.savefig(figures / "A2b_twin_boundary_threshold.png", dpi=200)
    plt.close(fig)

    with (RESULTS / "A2b_summary.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", "quantity", "pinnacle", "reference"])
        writer.writerows(rows)
    for case, name, value, reference in rows:
        print(f"{case[:28]:28s} {name:78s} {value:12.6g} {reference:12.6g}")


if __name__ == "__main__":
    main()
