"""Case B7c (docs/17 section 8, case B7): three grains, each with its own twin plane and slip.

``decks/twin/B7c_mg_three_grains_twin_slip_damage.i``: the plate of case B7b three times on
top of each other, each third with another lattice (PINNACLE Phase 62, ADR 0080: the twin
strain, the twin plane and the slip systems follow the lattice of each element). The
script runs the deck and reports

* convergence of the block Newton and of the stress update at the quadrature points,
* the stress-strain curve of the plate,
* per grain: the twin fraction at the start and at the end, the normal of the twin
  boundaries at the end against the twin-plane normal of the lattice, the mean slip in the
  twin and in the parent, the largest damage,
* the damage on the twin boundaries, on the grain boundaries and in the bulk, and the
  time and place at which the largest damage first passes 0.5 and 0.95.

Usage: python scripts/twin_polycrystal_check.py [--no-run]
Writes results/twin/B7c_summary.csv, figures/twin/B7c_mg_three_grains_twin_slip_damage.png
(fields where the largest damage first passes 0.5 and at the end, with the stress-strain
curve) and ..._evolution.gif (the damage and the twin boundaries over the load path).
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
from twin_phase_field_check import read_vtk_scalar
from twin_slip_check import cell_scalar, series, unconverged_points

ROOT = Path(__file__).resolve().parents[1]
CASE = "B7c_mg_three_grains_twin_slip_damage"
# as in the deck (um)
NX, NY, PLATE_X, PLATE_Y, GRAIN_Y = 40, 180, 40.0, 180.0, 60.0
# twin-plane normal of variant 1 for the lattices of decks/twin/B7c_grains.csv (degrees to x)
PLANE_NORMAL = (46.844, 125.156, 54.844)
LATTICE = ("180 90 90", "172 90 270", "188 90 90")


def history() -> dict[str, np.ndarray]:
    path = ROOT / "results" / "twin" / CASE / "solver_history.csv"
    data = np.genfromtxt(path, delimiter=",", names=True)
    return {name: np.atleast_1d(data[name]) for name in data.dtype.names}


def grid(values: np.ndarray) -> np.ndarray:
    """A nodal field as rows of constant y."""
    return values.reshape(NY + 1, NX + 1)


def element_mean(nodal: np.ndarray) -> np.ndarray:
    """Mean of a nodal field over each element, rows of constant y."""
    g = grid(nodal)
    return 0.25 * (g[:-1, :-1] + g[1:, :-1] + g[:-1, 1:] + g[1:, 1:])


def boundary_normal(eta: np.ndarray, grain: int) -> tuple[float, float]:
    """Angle to x of the normal of the twin boundaries of a grain, and how sharp it is.

    Largest eigenvector of the sum of grad(eta) grad(eta)^T over the grain, 4 um away from
    the grain boundaries and from the side faces (the lamella bends where it meets a face).
    """
    gy, gx = np.gradient(grid(eta), 1.0, 1.0)
    rows = slice(int(grain * GRAIN_Y) + 4, int((grain + 1) * GRAIN_Y) - 3)
    g = np.stack([gx[rows, 8:-8].ravel(), gy[rows, 8:-8].ravel()], axis=1)
    values, vectors = np.linalg.eigh(g.T @ g)
    n = vectors[:, -1] if vectors[1, -1] > 0 else -vectors[:, -1]
    return float(np.degrees(np.arctan2(n[1], n[0]))), float(values[-1] / values.sum())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--no-run", action="store_true", help="evaluate existing results"
    )
    args = parser.parse_args()
    wall_file = ROOT / "results" / "twin" / "B7c_wall.json"
    if not args.no_run:
        start = time.time()
        subprocess.run(
            ["pinnacle", "run", f"{CASE}.i"], check=True, cwd=ROOT / "decks" / "twin"
        )
        wall_file.write_text(json.dumps({CASE: time.time() - start}))
    wall = (
        json.loads(wall_file.read_text())[CASE] if wall_file.exists() else float("nan")
    )

    h = history()
    frames = series(CASE)
    if not frames:
        raise SystemExit("no field series: the deck needs snapshots_every")
    n_cells = NX * NY
    fields = []
    for stamp, path in frames:
        nodes, eta = read_vtk_scalar(path, "field_eta")
        _, damage = read_vtk_scalar(path, "field_d")
        slip = cell_scalar(path, "accumulated_slip", n_cells)
        fields.append({"t": stamp, "eta": eta, "d": damage, "slip": slip})
    first, last = fields[0], fields[-1]
    y_el = (np.arange(NY) + 0.5)[:, None] * np.ones((1, NX))
    grain_el = np.minimum((y_el // GRAIN_Y).astype(int), 2)
    y_node = nodes[:, 1]

    rows: list[tuple[str, float]] = [
        ("steps", float(len(h["t"]))),
        ("steps not converged", float(np.sum(h["converged"] < 0.5))),
        ("largest number of Newton iterations", float(h["newton_iters"].max())),
        ("smallest time step, s", float(h["dt"].min())),
        (
            "assemblies with a stress update that did not converge",
            float(unconverged_points(CASE)),
        ),
        ("time at the end, s", float(h["t"][-1])),
        ("mean axial strain at the end", float(h["mean_strain_11"][-1])),
        ("largest mean axial stress, MPa", float(h["mean_stress_11"].max())),
        (
            "mean axial strain at the largest stress",
            float(h["mean_strain_11"][int(np.argmax(h["mean_stress_11"]))]),
        ),
        ("mean axial stress at the end, MPa", float(h["mean_stress_11"][-1])),
        ("twin fraction of the plate, start", float(element_mean(first["eta"]).mean())),
        ("twin fraction of the plate, end", float(element_mean(last["eta"]).mean())),
    ]
    for level in (0.5, 0.95):
        passed = h["d_max"] >= level
        rows.append(
            (
                f"time at which the largest damage first passes {level}, s",
                float(h["t"][int(np.argmax(passed))]) if passed.any() else float("nan"),
            )
        )
    worst = int(np.argmax(last["d"]))
    rows += [
        ("largest damage at the end", float(last["d"].max())),
        ("x of the largest damage at the end, um", float(nodes[worst, 0])),
        ("y of the largest damage at the end, um", float(nodes[worst, 1])),
    ]
    # damage by zone at the end (nodes away from the loaded faces)
    inner = (y_node > 4.0) & (y_node < PLATE_Y - 4.0)
    on_twin = (last["eta"] > 0.3) & (last["eta"] < 0.7)
    on_grain = (np.abs(y_node - GRAIN_Y) <= 1.0) | (np.abs(y_node - 2 * GRAIN_Y) <= 1.0)
    bulk = ~on_twin & ~on_grain
    for label, mask in (
        ("on the twin boundaries (0.3 < eta < 0.7)", on_twin & ~on_grain),
        ("on the grain boundaries (within 1 um)", on_grain & ~on_twin),
        ("where a twin boundary meets a grain boundary", on_twin & on_grain),
        ("elsewhere", bulk),
    ):
        chosen = mask & inner
        rows.append(
            (
                f"mean damage at the end {label}",
                float(last["d"][chosen].mean()) if chosen.any() else float("nan"),
            )
        )
        rows.append(
            (
                f"largest damage at the end {label}",
                float(last["d"][chosen].max()) if chosen.any() else float("nan"),
            )
        )
    # per grain
    eta_el_first, eta_el_last = element_mean(first["eta"]), element_mean(last["eta"])
    d_el_last = element_mean(last["d"])
    slip_last = last["slip"].reshape(NY, NX) if last["slip"] is not None else None
    for grain in range(3):
        chosen = grain_el == grain
        angle, sharp = boundary_normal(last["eta"], grain)
        rows += [
            (
                f"grain {grain}: twin-plane normal of the lattice, degrees to x",
                PLANE_NORMAL[grain],
            ),
            (
                f"grain {grain}: normal of the twin boundaries at the end, degrees to x",
                angle,
            ),
            (f"grain {grain}: share of the gradient of eta along that normal", sharp),
            (
                f"grain {grain}: twin fraction, start",
                float(eta_el_first[chosen].mean()),
            ),
            (f"grain {grain}: twin fraction, end", float(eta_el_last[chosen].mean())),
            (
                f"grain {grain}: largest damage at the end",
                float(d_el_last[chosen].max()),
            ),
        ]
        if slip_last is not None:
            twin = chosen & (eta_el_last > 0.9)
            parent = chosen & (eta_el_last < 0.1)
            rows += [
                (
                    f"grain {grain}: mean accumulated slip in the twin",
                    float(slip_last[twin].mean()),
                ),
                (
                    f"grain {grain}: mean accumulated slip in the parent",
                    float(slip_last[parent].mean()),
                ),
                (
                    f"grain {grain}: largest accumulated slip",
                    float(slip_last[chosen].max()),
                ),
            ]
    rows.append(("wall time, s", float(wall)))

    with (ROOT / "results" / "twin" / "B7c_summary.csv").open(
        "w", newline=""
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", "quantity", "value"])
        writer.writerows((CASE, name, value) for name, value in rows)
    for name, value in rows:
        print(f"{name:76s} {value:12.5g}")

    # ---- figure: fields where the damage starts and at the end, and the curve ------------
    plt.rcParams.update(
        {"font.size": 11, "font.weight": "bold", "axes.labelweight": "bold"}
    )
    started = next((f for f in fields if f["d"].max() >= 0.5), None)
    mark = "largest damage passes 0.5"
    if (
        started is None
    ):  # no damage of 0.5 within the run: the frame at the largest stress
        t_peak = float(h["t"][int(np.argmax(h["mean_stress_11"]))])
        started = min(fields, key=lambda f: abs(f["t"] - t_peak))
        mark = "largest stress"
    extent = (0.0, PLATE_X, 0.0, PLATE_Y)
    xs, ys = np.linspace(0.0, PLATE_X, NX + 1), np.linspace(0.0, PLATE_Y, NY + 1)

    def show(ax, values, title, cmap, top, label, eta=None):
        image = ax.imshow(
            values,
            origin="lower",
            extent=extent,
            cmap=cmap,
            vmin=0.0,
            vmax=top,
            aspect="equal",
        )
        for y in (GRAIN_Y, 2 * GRAIN_Y):
            ax.axhline(y, color="white", lw=0.8, ls="--")
        if eta is not None:
            ax.contour(xs, ys, grid(eta), levels=[0.5], colors="cyan", linewidths=0.7)
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.set_xlabel("x (um)")
        fig.colorbar(image, ax=ax, fraction=0.09, pad=0.04, label=label)

    fig, axes = plt.subplots(
        1, 5, figsize=(17.5, 8.2), gridspec_kw={"width_ratios": [1, 1, 1, 1, 2.3]}
    )
    show(
        axes[0],
        grid(last["eta"]),
        f"twin order parameter\nt = {last['t']:.2f} s",
        "viridis",
        1.0,
        "eta",
    )
    for grain in range(3):
        angle = np.radians(PLANE_NORMAL[grain])
        center = np.array([20.0, (grain + 0.5) * GRAIN_Y])
        axes[0].annotate(
            "",
            xy=center + 9.0 * np.array([np.cos(angle), np.sin(angle)]),
            xytext=center,
            arrowprops={"arrowstyle": "->", "color": "red", "lw": 1.6},
        )
    show(
        axes[1],
        grid(started["d"]),
        f"damage\nt = {started['t']:.2f} s",
        "magma",
        max(float(started["d"].max()), 1e-6),
        "d",
        started["eta"],
    )
    show(
        axes[2],
        grid(last["d"]),
        f"damage\nt = {last['t']:.2f} s",
        "magma",
        min(float(last["d"].max()), 1.0),
        "d",
        last["eta"],
    )
    if slip_last is not None:
        show(
            axes[3],
            slip_last,
            f"accumulated slip\nt = {last['t']:.2f} s",
            "cividis",
            float(np.percentile(slip_last, 99.5)),
            "slip",
            last["eta"],
        )
    axes[0].set_ylabel("y (um), load")
    curve = axes[4]
    curve.plot(
        100.0 * h["mean_strain_11"],
        h["mean_stress_11"],
        "-",
        color="tab:blue",
        lw=2.2,
        label="mean axial stress",
    )
    for f, marker, label in (
        (started, "o", mark),
        (last, "s", "end of the run"),
    ):
        k = int(np.argmin(np.abs(h["t"] - f["t"])))
        curve.plot(
            100.0 * h["mean_strain_11"][k],
            h["mean_stress_11"][k],
            marker,
            color="tab:red",
            ms=8,
            label=label,
        )
    curve.set_xlabel("mean axial strain (%)")
    curve.set_ylabel("mean axial stress (MPa)")
    curve.set_title("stress against strain", fontsize=10, fontweight="bold")
    other = curve.twinx()
    other.plot(
        100.0 * h["mean_strain_11"],
        h["d_max"],
        "--",
        color="0.35",
        lw=1.6,
        label="largest damage",
    )
    other.set_ylabel("largest damage")
    other.set_ylim(0.0, 1.05)
    lines = curve.get_lines() + other.get_lines()
    curve.legend(
        lines,
        [line.get_label() for line in lines],
        frameon=False,
        fontsize=9,
        loc="lower right",
    )
    for ax in (*axes, other):
        for tick in ax.get_xticklabels() + ax.get_yticklabels():
            tick.set_fontweight("bold")
    fig.tight_layout(rect=(0.02, 0.0, 1.0, 1.0))
    figures = ROOT / "figures" / "twin"
    figures.mkdir(parents=True, exist_ok=True)
    fig.savefig(figures / f"{CASE}.png", dpi=170)
    plt.close(fig)

    # ---- animation: damage and twin boundaries over the load path -------------------------
    from matplotlib.animation import FuncAnimation, PillowWriter

    fig, (field_ax, curve) = plt.subplots(
        1, 2, figsize=(9.0, 7.6), gridspec_kw={"width_ratios": [1, 2.2]}
    )

    def draw(index: int) -> None:
        f = fields[index]
        field_ax.clear()
        curve.clear()
        field_ax.imshow(
            grid(f["d"]),
            origin="lower",
            extent=extent,
            cmap="magma",
            vmin=0.0,
            vmax=1.0,
            aspect="equal",
        )
        for y in (GRAIN_Y, 2 * GRAIN_Y):
            field_ax.axhline(y, color="white", lw=0.8, ls="--")
        field_ax.contour(
            xs, ys, grid(f["eta"]), levels=[0.5], colors="cyan", linewidths=0.7
        )
        field_ax.set_title(
            f"damage, t = {f['t']:.2f} s\n(twin boundaries: cyan)",
            fontsize=9,
            fontweight="bold",
        )
        field_ax.set_xlabel("x (um)")
        field_ax.set_ylabel("y (um), load")
        curve.plot(
            100.0 * h["mean_strain_11"],
            h["mean_stress_11"],
            "-",
            color="tab:blue",
            lw=2.0,
        )
        if f["t"] > 0.0:
            k = int(np.argmin(np.abs(h["t"] - f["t"])))
            curve.plot(
                100.0 * h["mean_strain_11"][k],
                h["mean_stress_11"][k],
                "o",
                color="tab:red",
                ms=8,
            )
        curve.set_xlabel("mean axial strain (%)")
        curve.set_ylabel("mean axial stress (MPa)")

    movie = FuncAnimation(fig, draw, frames=len(fields), interval=500)
    movie.save(figures / f"{CASE}_evolution.gif", writer=PillowWriter(fps=2))
    plt.close(fig)


if __name__ == "__main__":
    main()
