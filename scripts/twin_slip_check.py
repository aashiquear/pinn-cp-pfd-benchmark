"""Case B7b (docs/17 section 8, case B7): the twin field with damage and slip (PINNACLE Phase 59).

``decks/twin/B7b_mg_twin_lamella_slip_damage.i``: the plate of case B7a
(``B7a_mg_twin_lamella_damage.i``) with crystallographic slip in the parent and in the
twin lattice. The script runs both decks with the same PINNACLE revision and reports

* convergence of the block Newton and of the stress update at the quadrature points,
* the stress-strain curve (mean axial stress against mean axial strain of the plate),
* the largest damage, its place and the time at which it reaches 1 (if it does),
* the twin fraction, the damage on the twin boundary, in the twin and in the matrix,
* the accumulated slip: largest value, its place, and the means in the twin, beside it
  and far from it.

Usage: python scripts/twin_slip_check.py [--no-run] [--reuse-b7a]
Writes results/twin/B7b_summary.csv, figures/twin/B7b_mg_twin_lamella_slip_damage.png,
and from the field series of the two runs (``snapshots_every`` of the decks)
figures/twin/B7b_mg_twin_lamella_slip_damage_evolution.png (damage where the largest
damage first passes 0.5 and at the end) and ..._evolution.gif (the damage of both runs
over the load path).
"""

from __future__ import annotations

import argparse
import csv
import subprocess
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from twin_phase_field_check import read_vtk_scalar

ROOT = Path(__file__).resolve().parents[1]
SLIP, ELASTIC = "B7b_mg_twin_lamella_slip_damage", "B7a_mg_twin_lamella_damage"
# as in the decks (um)
PLATE_X, PLATE_Y, NX, NY = 40.0, 60.0, 40, 60
NORMAL, CENTER = np.array([0.683986, 0.729495]), np.array([20.0, 30.0])


def history(case: str) -> dict[str, np.ndarray]:
    path = ROOT / "results" / "twin" / case / "solver_history.csv"
    data = np.genfromtxt(path, delimiter=",", names=True)
    return {name: np.atleast_1d(data[name]) for name in data.dtype.names}


def run(case: str) -> float:
    start = time.time()
    # output_dir of the deck is relative to the working directory: run in the deck folder
    subprocess.run(
        ["pinnacle", "run", f"{case}.i"], check=True, cwd=ROOT / "decks" / "twin"
    )
    return time.time() - start


def cell_scalar(path: Path, name: str, n_cells: int) -> np.ndarray | None:
    """An element field of a legacy ASCII VTK file written by PINNACLE (None if absent)."""
    lines = path.read_text().splitlines()
    for i, line in enumerate(lines):
        if line.startswith(f"SCALARS {name} "):
            values = " ".join(lines[i + 2 : i + 2 + n_cells]).split()
            return np.array(values, dtype=float)[:n_cells]
    return None


def series(case: str) -> list[tuple[float, Path]]:
    """Time and file of every field snapshot of a run (from the .pvd index)."""
    folder = ROOT / "results" / "twin" / case
    index = folder / "fields.pvd"
    if not index.exists():
        return []
    frames = []
    for line in index.read_text().splitlines():
        if "DataSet" in line:
            stamp = float(line.split('timestep="')[1].split('"')[0])
            frames.append((stamp, folder / line.split('file="')[1].split('"')[0]))
    return frames


def evolution(data: dict, figures: Path) -> None:
    """Damage at initiation and at the end for both runs, and an animation."""
    from matplotlib.animation import FuncAnimation, PillowWriter

    cases = ((SLIP, "with slip (B7b)"), (ELASTIC, "no slip (B7a)"))
    frames = {case: series(case) for case, _ in cases}
    if not all(frames.values()):
        print(
            "no field series (snapshots_every = 0): evolution figure and animation not written"
        )
        return
    extent = (0, PLATE_X, 0, PLATE_Y)
    fields = {
        case: [
            (t, read_vtk_scalar(path, "field_d")[1].reshape(-1, NX + 1))
            for t, path in frames[case]
        ]
        for case, _ in cases
    }

    def strain(case: str, t: float) -> float:
        h = data[case]["h"]
        return float(np.interp(t, h["t"], 100.0 * h["mean_strain_11"]))

    fig, axes = plt.subplots(2, 2, figsize=(9.6, 9.6))
    for row, (case, label) in enumerate(cases):
        over = [k for k, (_, d) in enumerate(fields[case]) if d.max() >= 0.5]
        first = over[0] if over else len(fields[case]) - 1
        for col, k in enumerate((first, len(fields[case]) - 1)):
            t, d = fields[case][k]
            image = axes[row, col].imshow(
                d, origin="lower", extent=extent, cmap="magma", vmin=0, vmax=1
            )
            stage = "largest damage first above 0.5" if col == 0 else "end of the run"
            axes[row, col].set_title(
                f"{label}: {stage}\nt = {t:.2f} s, strain {strain(case, t):.2f} %, largest {d.max():.2f}",
                fontsize=8,
            )
            axes[row, col].set_xlabel("x (um)")
            if col == 0:
                axes[row, col].set_ylabel("y (um)")
            fig.colorbar(
                image, ax=axes[row, col], fraction=0.046, pad=0.03, label="damage"
            )
    fig.tight_layout()
    fig.savefig(figures / f"{SLIP}_evolution.png", dpi=200)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(9.0, 5.0))
    images = []
    for ax, (case, label) in zip(axes, cases):
        images.append(
            ax.imshow(
                fields[case][0][1],
                origin="lower",
                extent=extent,
                cmap="magma",
                vmin=0,
                vmax=1,
            )
        )
        ax.set_xlabel("x (um)")
        fig.colorbar(images[-1], ax=ax, fraction=0.046, pad=0.03, label="damage")
    axes[0].set_ylabel("y (um)")
    n_frames = min(len(fields[case]) for case, _ in cases)

    def draw(k: int):
        for ax, image, (case, label) in zip(axes, images, cases):
            t, d = fields[case][k]
            image.set_data(d)
            ax.set_title(
                f"{label}\nstrain {strain(case, t):.2f} %, largest damage {d.max():.2f}",
                fontsize=8,
            )
        return images

    fig.tight_layout()
    FuncAnimation(fig, draw, frames=n_frames, blit=False).save(
        figures / f"{SLIP}_evolution.gif", writer=PillowWriter(fps=2), dpi=110
    )
    plt.close(fig)


def unconverged_points(case: str) -> int:
    """Stress updates that did not converge, summed over the log (0 without slip)."""
    log = ROOT / "results" / "twin" / case / "pinnacle.log"
    return sum(
        "local Newton did not converge" in line for line in log.read_text().splitlines()
    )


def evaluate(case: str, wall: float) -> tuple[list[tuple[str, str, float]], dict]:
    h = history(case)
    path = ROOT / "results" / "twin" / case / "fields.vtk"
    nodes, eta = read_vtk_scalar(path, "field_eta")
    _, damage = read_vtk_scalar(path, "field_d")
    distance = (nodes[:, :2] - CENTER) @ NORMAL
    inner = (nodes[:, 0] > 8.0) & (
        nodes[:, 0] < 32.0
    )  # away from the ends of the lamella
    reached = h["d_max"] > 0.99
    worst = int(np.argmax(damage))
    peak = int(np.argmax(h["mean_stress_11"]))
    rows = [
        (case, "steps", float(len(h["t"]))),
        (case, "steps not converged", float(np.sum(h["converged"] < 0.5))),
        (case, "largest number of Newton iterations", float(h["newton_iters"].max())),
        (
            case,
            "assemblies with a stress update that did not converge",
            float(unconverged_points(case)),
        ),
        (case, "twin fraction (mean of eta), first step", float(h["eta_mean"][0])),
        (case, "twin fraction (mean of eta), end", float(h["eta_mean"][-1])),
        (case, "mean axial strain at the end", float(h["mean_strain_11"][-1])),
        (case, "largest mean axial stress, MPa", float(h["mean_stress_11"][peak])),
        (
            case,
            "mean axial strain at the largest stress",
            float(h["mean_strain_11"][peak]),
        ),
        (case, "mean axial stress at the end, MPa", float(h["mean_stress_11"][-1])),
        (case, "largest damage at the end", float(damage.max())),
        (case, "x of the largest damage, um", float(nodes[worst, 0])),
        (case, "y of the largest damage, um", float(nodes[worst, 1])),
        (
            case,
            "time at which the damage first exceeds 0.99, s",
            float(h["t"][np.argmax(reached)]) if reached.any() else float("nan"),
        ),
        (
            case,
            "mean axial strain at which the damage first exceeds 0.99",
            float(h["mean_strain_11"][np.argmax(reached)])
            if reached.any()
            else float("nan"),
        ),
        (
            case,
            "largest damage at the upper end of the lamella",
            float(damage[(nodes[:, 0] < 12.0) & (nodes[:, 1] > 55.0)].max()),
        ),
        (
            case,
            "damage on the twin boundary (0.3 < eta < 0.7)",
            float(damage[inner & (eta > 0.3) & (eta < 0.7)].mean()),
        ),
        (
            case,
            "damage in the middle of the twin",
            float(damage[inner & (np.abs(distance) < 2.0)].mean()),
        ),
        (
            case,
            "damage in the matrix (more than 18 um away)",
            float(damage[inner & (np.abs(distance) > 18.0)].mean()),
        ),
        (
            case,
            "smallest change of the mean damage in a step",
            float(np.diff(h["d_mean"]).min()),
        ),
        (case, "elastic energy at the end, MPa um^2", float(h["energy"][-1])),
        (case, "wall time, s", wall),
    ]
    data = {"h": h, "nodes": nodes, "eta": eta, "damage": damage, "slip": None}
    slip = cell_scalar(path, "accumulated_slip", NX * NY)
    if slip is not None:
        work = cell_scalar(path, "plastic_work", NX * NY)
        centers = np.column_stack(
            [np.arange(NX * NY) % NX + 0.5, np.arange(NX * NY) // NX + 0.5]
        ) * np.array([PLATE_X / NX, PLATE_Y / NY])
        away = np.abs((centers - CENTER) @ NORMAL)
        top = int(np.argmax(slip))
        rows += [
            (case, "largest accumulated slip", float(slip.max())),
            (case, "x of the largest slip, um", float(centers[top, 0])),
            (case, "y of the largest slip, um", float(centers[top, 1])),
            (case, "mean accumulated slip of the plate", float(slip.mean())),
            (
                case,
                "mean slip within 2 um of the mid-plane of the twin",
                float(slip[away < 2.0].mean()),
            ),
            (
                case,
                "mean slip 4 to 8 um from the mid-plane (the boundaries)",
                float(slip[(away > 4.0) & (away < 8.0)].mean()),
            ),
            (
                case,
                "mean slip more than 18 um from the mid-plane",
                float(slip[away > 18.0].mean()),
            ),
            (case, "smallest accumulated slip", float(slip.min())),
            (case, "largest plastic work, MPa", float(work.max())),
            (
                case,
                "plastic work of the plate, MPa um^2",
                float(work.mean() * PLATE_X * PLATE_Y),
            ),
        ]
        data["slip"] = slip
    return rows, data


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--no-run", action="store_true", help="only evaluate existing results"
    )
    parser.add_argument(
        "--reuse-b7a",
        action="store_true",
        help="do not rerun case B7a (its result must come from PINNACLE Phase 59 or later)",
    )
    args = parser.parse_args()
    wall = {SLIP: float("nan"), ELASTIC: float("nan")}
    if not args.no_run:
        for case in (SLIP,) if args.reuse_b7a else (ELASTIC, SLIP):
            wall[case] = run(case)
    if "mean_stress_11" not in history(ELASTIC):
        raise SystemExit(
            f"{ELASTIC}: its history has no mean stress; rerun it with PINNACLE Phase 59 or later"
        )

    rows: list[tuple[str, str, float]] = []
    data = {}
    for case in (SLIP, ELASTIC):
        case_rows, data[case] = evaluate(case, wall[case])
        rows += case_rows

    figures = ROOT / "figures" / "twin"
    figures.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(
        1,
        5,
        figsize=(16.0, 4.0),
        gridspec_kw={"width_ratios": [1.0, 1.0, 1.0, 1.0, 1.6]},
    )
    extent = (0, PLATE_X, 0, PLATE_Y)
    slip = data[SLIP]["slip"]
    panels = [
        (
            data[SLIP]["eta"].reshape(-1, NX + 1),
            "eta at the end, with slip",
            "viridis",
            1.0,
        ),
        (slip.reshape(NY, NX), "accumulated slip at the end", "cividis", 0.1),
        (
            data[SLIP]["damage"].reshape(-1, NX + 1),
            "damage at the end, with slip",
            "magma",
            0.3,
        ),
        (
            data[ELASTIC]["damage"].reshape(-1, NX + 1),
            "damage at the end, no slip (B7a)",
            "magma",
            0.3,
        ),
    ]
    for ax, (field, title, cmap, top) in zip(axes[:4], panels):
        image = ax.imshow(
            field, origin="lower", extent=extent, cmap=cmap, vmin=0, vmax=top
        )
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("x (um)")
        fig.colorbar(
            image, ax=ax, fraction=0.046, extend="max" if top < 1 else "neither"
        )
    axes[0].set_ylabel("y (um), c axis and load")
    ax = axes[4]
    twin_axis = ax.twinx()
    for case, color, label in (
        (SLIP, "tab:blue", "with slip"),
        (ELASTIC, "gray", "no slip (B7a)"),
    ):
        h = data[case]["h"]
        strain = 100.0 * h["mean_strain_11"]
        ax.plot(strain, h["mean_stress_11"], color=color, label=f"stress, {label}")
        twin_axis.plot(
            strain, h["d_max"], color=color, ls="--", label=f"largest damage, {label}"
        )
    ax.set_xlabel("mean axial strain (%)")
    ax.set_ylabel("mean axial stress (MPa)")
    twin_axis.set_ylabel("largest damage (dashed)")
    twin_axis.set_ylim(0.0, 1.05)
    ax.set_ylim(0.0, None)
    lines = ax.get_lines() + twin_axis.get_lines()
    ax.legend(
        lines,
        [line.get_label() for line in lines],
        frameon=False,
        fontsize=7,
        loc="upper left",
    )
    fig.tight_layout()
    fig.savefig(figures / f"{SLIP}.png", dpi=200)
    plt.close(fig)
    evolution(data, figures)

    out = ROOT / "results" / "twin" / "B7b_summary.csv"
    with out.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", "quantity", "pinnacle"])
        writer.writerows(rows)
    for case, name, value in rows:
        tag = "B7b" if case == SLIP else "B7a"
        print(f"{tag}  {name:62s} {value:14.6g}")


if __name__ == "__main__":
    main()
