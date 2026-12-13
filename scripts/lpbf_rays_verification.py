#!/usr/bin/env python3
"""Part V: verification of the beam followed as rays (PINNACLE ADR 0066) on drawn surfaces.

usage: PYTHONPATH=<pinnacle>/src python3.11 scripts/lpbf_rays_verification.py
       python3 scripts/lpbf_rays_verification.py figure

No deck is run: the functions behind `beam_heat_source absorptivity_model = rays`
(`pinnacle.components.additive.beam_rays`) are called on phase fields drawn by hand.

1. V groove in two dimensions (100 um wide, full angle 90, 60 and 45 degrees), constant
   absorptivity A = 0.4. Every ray parallel to the axis of a groove of full angle
   180 / n degrees is reflected n times (the unfolded wedge), so the absorbed share is
   exactly 1 - (1 - A)^n. Element sizes 10, 5, 2.5 and 1.25 um.
   -> data/lpbf/verification/rays_groove.csv
2. Conical depression of the radius of a Gaussian beam (35 um), depth 0 to 4 radii, flat
   absorptivity 0.3, 5 um elements: absorbed share with a constant share per hit and
   with Fresnel's angle dependence, hits per ray, beside the formula of
   `absorptivity_model = cavity` (a cone with diffusely reflecting walls). No exact value.
   -> data/lpbf/verification/rays_cone.csv
3. Balance of the power in every case: absorbed + escaped + cut - sent.

provenance of both files: computed.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "data/lpbf/verification"
GROOVES = ((45.0, 2), (30.0, 3), (22.5, 4))
SIZES_UM = (10.0, 5.0, 2.5, 1.25)
ASPECTS = (0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0)


def compute() -> None:
    import numpy as np
    from pinnacle.components.additive._phase import cavity_absorptivity
    from pinnacle.components.additive.beam_rays import (
        RayGrid,
        beam_pattern,
        fresnel_absorptivity,
        fresnel_epsilon,
        trace_rays,
    )
    from pinnacle.components.additive.free_surface import tanh_profile

    def grid_of(shape, h):
        axes = [(np.arange(n) + 0.5) * h for n in shape]
        mesh = np.meshgrid(*axes, indexing="ij")
        return RayGrid(np.stack([m.ravel() for m in mesh], axis=1)), mesh

    def groove(half_angle, h, absorptivity):
        length, width = 200.0e-6, 100.0e-6
        beta = np.radians(half_angle)
        depth = 0.5 * width / np.tan(beta)
        grid, (x, z) = grid_of((round(length / h), round((depth + 80.0e-6) / h)), h)
        top = grid.high[1] - 20.0e-6
        off = np.abs(x - 0.5 * length)
        distance = np.where(
            off < 0.5 * width,
            (top - depth + off / np.tan(beta) - z) * np.sin(beta),
            top - z,
        )
        phi = tanh_profile(distance, 0.7 * h)
        count = 800
        origins = np.column_stack(
            [
                0.5 * length + np.linspace(-0.4, 0.4, count) * width,
                np.full(count, grid.high[1] - 1e-12),
            ]
        )
        return trace_rays(
            grid,
            phi,
            origins,
            np.tile([0.0, -1.0], (count, 1)),
            np.full(count, 1.0 / count),
            lambda c: 0.0 * c + absorptivity,
            reflections=40,
        )[1]

    def cone(aspect, radius, flat, fresnel, h=5.0e-6):
        depth = aspect * radius
        side, plate = 8.0 * radius, depth + 60.0e-6
        grid, (x, y, z) = grid_of(
            (round(side / h), round(side / h), round((plate + 30.0e-6) / h)), h
        )
        r = np.hypot(x - 0.5 * side, y - 0.5 * side)
        surface = plate - depth * np.clip(1.0 - r / radius, 0.0, 1.0)
        slope = np.where(r < radius, depth / radius, 0.0)
        phi = tanh_profile((surface - z) / np.sqrt(1.0 + slope**2), 0.7 * h)
        count = 4000
        offsets = beam_pattern(count, 3) * radius
        origins = np.column_stack(
            [
                0.5 * side + offsets[:, 0],
                0.5 * side + offsets[:, 1],
                np.full(count, grid.high[2] - 1e-12),
            ]
        )
        epsilon = fresnel_epsilon(flat)
        absorb = (
            (lambda c: fresnel_absorptivity(c, epsilon))
            if fresnel
            else (lambda c: 0.0 * c + flat)
        )
        return trace_rays(
            grid,
            phi,
            origins,
            np.tile([0.0, 0.0, -1.0], (count, 1)),
            np.full(count, 1.0 / count),
            absorb,
        )[1]

    OUT.mkdir(parents=True, exist_ok=True)
    absorptivity, worst = 0.4, 0.0
    with (OUT / "rays_groove.csv").open("w", newline="", encoding="utf-8") as handle:
        handle.write(
            "# rays_groove.csv: sheet of light into a V groove 100 um wide, constant absorptivity 0.4, mirror\n"
            "# reflection; exact absorbed share 1 - 0.6^n for the full angle 180/n degrees. provenance: computed by\n"
            "# scripts/lpbf_rays_verification.py with pinnacle.components.additive.beam_rays (PINNACLE ADR 0066)\n"
        )
        writer = csv.writer(handle)
        writer.writerow(
            [
                "full_angle_deg",
                "reflections_exact",
                "absorbed_exact",
                "element_um",
                "elements_across",
                "absorbed",
                "error_pct",
                "hits_per_ray",
                "balance_error",
            ]
        )
        for half, hits in GROOVES:
            exact = 1.0 - (1.0 - absorptivity) ** hits
            for size in SIZES_UM:
                report = groove(half, size * 1e-6, absorptivity)
                balance = (
                    report["absorbed"]
                    + report["escaped"]
                    + report["cut"]
                    - report["power"]
                )
                worst = max(worst, abs(balance))
                writer.writerow(
                    [
                        f"{2 * half:g}",
                        hits,
                        f"{exact:.4f}",
                        f"{size:g}",
                        f"{100.0 / size:g}",
                        f"{report['absorbed']:.4f}",
                        f"{100.0 * (report['absorbed'] / exact - 1.0):.2f}",
                        f"{report['hits']:.3f}",
                        f"{balance:.1e}",
                    ]
                )
                print(2 * half, size, round(report["absorbed"], 4), round(exact, 4))
    radius, flat = 35.0e-6, 0.3
    with (OUT / "rays_cone.csv").open("w", newline="", encoding="utf-8") as handle:
        handle.write(
            "# rays_cone.csv: Gaussian beam (1/e^2 radius 35 um, 4,000 rays) over a conical depression of the same\n"
            "# radius, flat absorptivity 0.3, 5 um elements, up to 8 reflections; cavity_formula: Gouffe's formula of\n"
            "# absorptivity_model = cavity. provenance: computed by scripts/lpbf_rays_verification.py (PINNACLE ADR 0066)\n"
        )
        writer = csv.writer(handle)
        writer.writerow(
            [
                "depth_over_radius",
                "absorbed_constant",
                "absorbed_fresnel",
                "hits_per_ray_fresnel",
                "cut_fresnel",
                "cavity_formula",
                "balance_error",
            ]
        )
        for aspect in ASPECTS:
            constant = cone(aspect, radius, flat, False)
            angle = cone(aspect, radius, flat, True)
            balance = (
                angle["absorbed"] + angle["escaped"] + angle["cut"] - angle["power"]
            )
            worst = max(worst, abs(balance))
            writer.writerow(
                [
                    f"{aspect:g}",
                    f"{constant['absorbed']:.4f}",
                    f"{angle['absorbed']:.4f}",
                    f"{angle['hits']:.3f}",
                    f"{angle['cut']:.4f}",
                    f"{cavity_absorptivity(flat, aspect):.4f}",
                    f"{balance:.1e}",
                ]
            )
            print(aspect, round(constant["absorbed"], 4), round(angle["absorbed"], 4))
    print(f"largest error of the power balance: {worst:.1e}")


def figure() -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def read(name):
        with (OUT / name).open(encoding="utf-8") as handle:
            return list(
                csv.DictReader(line for line in handle if not line.startswith("#"))
            )

    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.4))
    rows = read("rays_groove.csv")
    for angle in sorted(
        {row["full_angle_deg"] for row in rows}, key=float, reverse=True
    ):
        mine = [row for row in rows if row["full_angle_deg"] == angle]
        axes[0].plot(
            [float(r["elements_across"]) for r in mine],
            [-float(r["error_pct"]) for r in mine],
            "o-",
            label=f"{angle} degrees: {mine[0]['reflections_exact']} reflections, exact {mine[0]['absorbed_exact']}",
        )
    axes[0].set_xscale("log")
    axes[0].set_yscale("log")
    axes[0].set_xlabel("elements across the groove")
    axes[0].set_ylabel("absorbed share below the exact value (%)")
    axes[0].set_title("V groove, constant absorptivity 0.4")
    axes[0].grid(True, which="both", lw=0.3)
    axes[0].legend(fontsize=8)
    rows = read("rays_cone.csv")
    x = [float(r["depth_over_radius"]) for r in rows]
    for key, label, style in (
        ("absorbed_constant", "rays, constant share 0.3 per hit", "o-"),
        ("absorbed_fresnel", "rays, Fresnel with 0.3 at normal incidence", "s-"),
        ("cavity_formula", "formula of a cone with diffuse walls", "k--"),
    ):
        axes[1].plot(x, [float(r[key]) for r in rows], style, label=label)
    axes[1].set_xlabel("depth of the depression over the beam radius")
    axes[1].set_ylabel("absorbed share of the beam")
    axes[1].set_ylim(0.0, 1.0)
    axes[1].set_title("conical depression under a Gaussian beam")
    axes[1].grid(True, lw=0.3)
    axes[1].legend(fontsize=8)
    fig.tight_layout()
    out = REPO / "figures/lpbf/rays_verification.png"
    fig.savefig(out, dpi=200)
    print(f"wrote {out.relative_to(REPO)}")


if __name__ == "__main__":
    figure() if sys.argv[1:] == ["figure"] else compute()
