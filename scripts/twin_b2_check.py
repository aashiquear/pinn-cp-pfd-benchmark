#!/usr/bin/env python3
"""Case B2 (docs/17 section 8): apparent fracture energy of a weak band against its width.

Runs copies of ``decks/twin/B2_weak_band_width.i`` with ``pinnacle run``: one per band width,
band profile and mesh. Each run gives the damage profile of a crack at rest in the middle of
a band with the fracture energy ``r Gc``; the script integrates its surface energy,

    G_app = 2 * integral Gc s(x) [d^2 / (2 l0) + (l0 / 2) d'^2] dx,

with the shape functions of the run and the function ``interface_band`` of PINNACLE, and
compares it with

* the closed form of the sharp band, G_app / Gc = r (1 + r tanh a) / (r + tanh a),
  a = w / (2 l0);
* a finite-volume solution of the same boundary-value problem on 40,000 cells, written here
  and independent of PINNACLE (the only reference of the smooth profile).

The last step inverts the measured curve: the multiplier to write in a deck so that a band
of a given width has a wanted apparent fracture energy.

Usage: python scripts/twin_b2_check.py [--no-run] [--one]
Writes results/twin/B2_summary.csv, results/twin/B2_multiplier.csv and
figures/twin/B2_weak_band_width.png.
"""

from __future__ import annotations

import argparse
import csv
import re
import subprocess
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pinnacle.components.microstructure.interface_band import InterfaceBandFunction

ROOT = Path(__file__).resolve().parents[1]
DECK = ROOT / "decks" / "twin" / "B2_weak_band_width.i"
OUT = ROOT / "results" / "twin" / "B2_weak_band_width"
GC, L0, LENGTH = 1.2, 5.0, 80.0  # MPa um, um, um: as in the deck
RATIOS = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0)  # width / l0
MULTIPLIERS = (0.25, 0.5)
# (label, divisions, order): the resolved mesh and the mesh of the plates of B1 and B7.
# ``order`` of a PINNACLE variable is the number of Gauss points per direction of a linear
# element (one point on the fine line, two as in the plates); the elements are linear.
MESHES = (("fine", 640, 1), ("plate", 32, 2))
GAUSS_X, GAUSS_W = np.polynomial.legendre.leggauss(8)


def band(width: float, profile: str, r: float) -> InterfaceBandFunction:
    return InterfaceBandFunction(
        "band",
        {
            "kind": "interface_band",
            "value_bulk": 1.0,
            "value_interface": r,
            "width": width,
            "profile": profile,
            "planes": [0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        },
    )


def scale(function: InterfaceBandFunction, x: np.ndarray) -> np.ndarray:
    points = np.zeros((x.size, 3))
    points[:, 0] = x
    return np.asarray(function.spatial_values(points), dtype=float).reshape(-1)


def closed_form(ratio: float, r: float) -> float:
    """G_app / Gc of a sharp band of width ``ratio * l0``."""
    t = np.tanh(0.5 * ratio)
    return float(r * (1.0 + r * t) / (r + t))


def reference(function: InterfaceBandFunction, cells: int = 40000) -> float:
    """G_app / Gc from a finite-volume solve of  s d / l0 - l0 (s d')' = 0,  d(0) = 1."""
    h = LENGTH / cells
    faces = scale(function, np.linspace(0.0, LENGTH, cells + 1))  # s at the cell faces
    centers = scale(function, (np.arange(cells) + 0.5) * h)
    # unknowns at the cell centers; the value 1 at the face x = 0 by a half-cell flux
    lower = -L0 * faces[1:-1] / h
    diag = centers * h / L0
    diag[:-1] += L0 * faces[1:-1] / h
    diag[1:] += L0 * faces[1:-1] / h
    diag[0] += 2.0 * L0 * faces[0] / h
    rhs = np.zeros(cells)
    rhs[0] = 2.0 * L0 * faces[0] / h
    # Thomas algorithm
    c = np.zeros(cells - 1)
    d = np.zeros(cells)
    c[0] = lower[0] / diag[0]
    d[0] = rhs[0] / diag[0]
    for i in range(1, cells):
        m = diag[i] - lower[i - 1] * c[i - 1]
        if i < cells - 1:
            c[i] = lower[i] / m
        d[i] = (rhs[i] - lower[i - 1] * d[i - 1]) / m
    for i in range(cells - 2, -1, -1):
        d[i] -= c[i] * d[i + 1]
    # for a solution of the equation the energy is the flux at the crack: -l0 s(0) d'(0)
    return float(2.0 * L0 * faces[0] * (1.0 - d[0]) / h)


def read_vtk(path: Path) -> tuple[np.ndarray, np.ndarray]:
    lines = path.read_text().splitlines()
    i = next(k for k, line in enumerate(lines) if line.startswith("POINTS"))
    n = int(lines[i].split()[1])
    x = np.array([float(line.split()[0]) for line in lines[i + 1 : i + 1 + n]])
    j = next(k for k, line in enumerate(lines) if line.startswith("SCALARS damage"))
    d = np.array([float(v) for line in lines[j + 2 :] for v in line.split()][:n])
    order = np.argsort(x)
    return x[order], d[order]


def surface_energy(x: np.ndarray, d: np.ndarray, function) -> float:
    """G_app / Gc of the nodal field with the linear shape functions of the run (8-point Gauss)."""
    total = 0.0
    for first in range(x.size - 1):
        nodes = x[first : first + 2]
        values = d[first : first + 2]
        poly = np.polynomial.Polynomial.fit(nodes, values, 1)
        a, b = nodes[0], nodes[-1]
        xq = 0.5 * (b - a) * GAUSS_X + 0.5 * (a + b)
        s = scale(function, xq)
        density = s * (poly(xq) ** 2 / (2.0 * L0) + 0.5 * L0 * poly.deriv()(xq) ** 2)
        total += 0.5 * (b - a) * float(np.dot(GAUSS_W, density))
    return 2.0 * total


def render(
    folder: Path, width: float, profile: str, r: float, divisions: int, order: int
):
    text = DECK.read_text()

    def put(key: str, value: str, block: str) -> None:
        nonlocal text
        start = text.index(f"[{block}]")
        pattern = re.compile(
            rf"^(\s*{re.escape(key)}\s*=\s*)([^#\n]*?)(\s*(#.*)?)$", re.MULTILINE
        )
        match = pattern.search(text, start)
        assert match, key
        text = (
            text[: match.start()]
            + match.group(1)
            + value
            + match.group(3)
            + text[match.end() :]
        )

    put("output_dir", str(folder), "Global")
    put("divisions", str(divisions), "Mesh")
    put("order", str(order), "./d")
    put("value_interface", repr(r), "./band")
    put("width", repr(width), "./band")
    put("profile", profile, "./band")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "deck.i").write_text(text)
    return folder / "deck.i"


def cases(one: bool):
    if one:
        yield ("sharp", 1.0, 0.25, MESHES[0])
        return
    for r in MULTIPLIERS:
        for profile in ("sharp", "smooth"):
            for ratio in RATIOS:
                for mesh in MESHES:
                    yield (profile, ratio, r, mesh)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--no-run", action="store_true", help="evaluate the stored runs"
    )
    parser.add_argument(
        "--one", action="store_true", help="the single case of the base deck"
    )
    args = parser.parse_args()
    rows = []
    for profile, ratio, r, (mesh, divisions, order) in cases(args.one):
        width = ratio * L0
        folder = OUT / f"{profile}_w{ratio:g}_r{r:g}_{mesh}"
        wall = float("nan")
        if not args.no_run:
            deck = render(folder, width, profile, r, divisions, order)
            start = time.perf_counter()
            with open(folder / "run.log", "w") as log:
                subprocess.run(
                    ["python3.11", "-m", "pinnacle", "run", str(deck)],
                    check=True,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                )
            wall = time.perf_counter() - start
        x, d = read_vtk(folder / "fields.vtk")
        function = band(width, profile, r)
        measured = surface_energy(x, d, function)
        target = reference(function)
        h = LENGTH / divisions
        rows.append(
            {
                "profile": profile,
                "width_over_l0": ratio,
                "multiplier": r,
                "mesh": mesh,
                "h_um": h,
                "order": order,
                "edge_on_element_boundary": bool(abs((0.5 * width / h) % 1.0) < 1e-9),
                "G_app_over_Gc": measured,
                "reference_finite_volume": target,
                "closed_form_sharp": closed_form(ratio, r)
                if profile == "sharp"
                else float("nan"),
                "difference_percent": 100.0 * (measured / target - 1.0),
                "wall_s": wall,
            }
        )
        print(
            f"{profile:6s} w/l0 {ratio:5.2f} r {r:4.2f} {mesh:5s}: G_app/Gc {measured:.4f}  "
            f"reference {target:.4f}  ({rows[-1]['difference_percent']:+.2f} %)"
        )
    if args.one:
        return
    with open(OUT.parent / "B2_summary.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    # multiplier to write for a wanted apparent ratio, from the reference solution
    wanted = (0.25, 0.5)
    table = []
    for profile in ("sharp", "smooth"):
        for ratio in RATIOS:
            for goal in wanted:
                low, high = 1.0e-4, 1.0
                if reference(band(ratio * L0, profile, low)) > goal:
                    table.append((profile, ratio, goal, float("nan")))
                    continue
                for _ in range(40):
                    mid = 0.5 * (low + high)
                    if reference(band(ratio * L0, profile, mid), cells=8000) < goal:
                        low = mid
                    else:
                        high = mid
                table.append((profile, ratio, goal, 0.5 * (low + high)))
    with open(OUT.parent / "B2_multiplier.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            ["profile", "width_over_l0", "wanted_G_app_over_Gc", "multiplier"]
        )
        writer.writerows(table)

    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.4))
    dense = np.geomspace(0.2, 10.0, 60)
    # the plate mesh cannot place the edges of a sharp band narrower than two elements
    colors = {0.25: "#1f77b4", 0.5: "#c0392b"}
    ax = axes[0]
    for r in MULTIPLIERS:
        ax.plot(dense, [closed_form(v, r) for v in dense], color=colors[r], lw=1.0)
        ax.axhline(r, color=colors[r], lw=0.5, ls=":")
        for profile, marker in (("sharp", "s"), ("smooth", "o")):
            for mesh, fill in (("fine", colors[r]), ("plate", "none")):
                pick = [
                    row
                    for row in rows
                    if (row["profile"], row["multiplier"], row["mesh"])
                    == (profile, r, mesh)
                ]
                ax.plot(
                    [row["width_over_l0"] for row in pick],
                    [row["G_app_over_Gc"] for row in pick],
                    marker,
                    color=colors[r],
                    markerfacecolor=fill,
                    label=f"{profile} band, multiplier {r:g}, h = l0/{L0 / pick[0]['h_um']:g}",
                )
    ax.set_xscale("log")
    ax.set_xticks(RATIOS, [f"{v:g}" for v in RATIOS])
    ax.minorticks_off()
    ax.set_xlabel("band width / l0")
    ax.set_ylabel("apparent fracture energy / bulk")
    ax.set_title(
        "lines: closed form of the sharp band; dotted: the multiplier", fontsize=9
    )
    ax.legend(fontsize=6.5)
    ax = axes[1]
    for ratio, color in zip((0.5, 1.0, 4.0), ("#888888", "k", "#16a085")):
        for profile, style in (("sharp", "-"), ("smooth", "--")):
            x, d = read_vtk(OUT / f"{profile}_w{ratio:g}_r0.25_fine" / "fields.vtk")
            ax.plot(
                x / L0, d, style, color=color, label=f"{profile}, width {ratio:g} l0"
            )
    far = np.linspace(0.0, 6.0, 120)
    ax.plot(far, np.exp(-far), ":", color="#c0392b", label="uniform material")
    ax.set_xlim(0.0, 6.0)
    ax.set_xlabel("distance from the crack / l0")
    ax.set_ylabel("damage d")
    ax.set_title("crack profile, multiplier 0.25", fontsize=9)
    ax.legend(fontsize=7)
    ax = axes[2]
    for profile, marker in (("sharp", "s-"), ("smooth", "o--")):
        for goal, color in zip(wanted, ("#1f77b4", "#c0392b")):
            pick = [t for t in table if t[0] == profile and t[2] == goal]
            ax.plot(
                [t[1] for t in pick],
                [t[3] for t in pick],
                marker,
                color=color,
                label=f"{profile} band, wanted {goal:g}",
            )
    ax.set_xscale("log")
    ax.set_xticks(RATIOS, [f"{v:g}" for v in RATIOS])
    ax.minorticks_off()
    ax.set_xlabel("band width / l0")
    ax.set_ylabel("multiplier to write in the deck")
    ax.set_title(
        "multiplier that gives the wanted apparent fracture energy", fontsize=9
    )
    ax.legend(fontsize=7)
    fig.tight_layout()
    out = ROOT / "figures" / "twin" / "B2_weak_band_width.png"
    fig.savefig(out, dpi=160)
    print("wrote", out)


if __name__ == "__main__":
    main()
