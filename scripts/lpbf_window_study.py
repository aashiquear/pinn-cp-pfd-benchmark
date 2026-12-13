#!/usr/bin/env python3
"""Part V: the process-window study of the development note of 2026-12-02.

usage:
  scripts/lpbf_window_study.py tables     # the tables of the note as CSV files
  scripts/lpbf_window_study.py check      # the note against the NIST data and its own text
  scripts/lpbf_window_study.py figures    # the figures of report section 6.15

The note (`docs/notes/pinnacle_development_note_2026-12-02.md`) reports run set H200-A
(eight NVIDIA H200 cards, PINNACLE checkout with changelog entries to 2026-11-29, commit
not recorded, float64; table of run sets in report section 6.15). This script does not rerun
anything: it turns the tables of the note into data files
(`data/lpbf/in718/window/*.csv`, provenance `reported_table` of the note), checks the
measured values the note quotes against the NIST workbook values of this repository
(`data/lpbf/in718/k1_single_tracks.csv`) and the summary numbers of its text against its
tables, and draws the figures. Run with `python3` (matplotlib).
"""

from __future__ import annotations

import csv
import math
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NOTE = REPO / "docs/notes/pinnacle_development_note_2026-12-02.md"
OUT = REPO / "data/lpbf/in718/window"
FIG = REPO / "figures/lpbf"

TABLES = {
    "### 6.1": "tracks_ambench.csv",
    "### 6.2": "tracks_window.csv",
    "### 6.3": "patches_conduction.csv",
    "### 6.4": "element_size_check.csv",
    "### 6.5": "patches_free_surface.csv",
    "## 3.": "full_build_cost.csv",
}
HEADERS = {
    "tracks_ambench.csv": "line,power_W,speed_mm_s,d4sigma_um,depth_measured_um,width_measured_um,"
    "depth_um,width_um,depth_error_pct,width_error_pct,wall_s",
    "tracks_window.csv": "deck,power_W,speed_mm_s,d4sigma_um,plate_C,Ke,depth_um,width_um,"
    "depth_over_width,G_K_m,R_m_s,cooling_K_s,cos_build,wall_s",
    "patches_conduction.csv": "deck,power_W,speed_mm_s,d4sigma_um,hatch_um,layer_um,rotation_deg,Ke,"
    "pool_width_um,pool_depth_um,overlap_index,unmelted_pct,voids,largest_void_um,reported,"
    "relative_density_pct,wall_s",
    "element_size_check.csv": "deck,element_um,result,largest_void_um,cost",
    "patches_free_surface.csv": "patch,power_W,speed_mm_s,d4sigma_um,hatch_um,layer_um,rotation_deg,"
    "elements,mean_phi,gas_pores_pct,pockets_pct,unmelted_pct,intercept_x_y_bd_um,fibre_100,"
    "taylor_bd,note",
    "full_build_cost.csv": "deck,elements,dt_us,steps,s_per_step_8gpu,memory,days",
}


def note_tables() -> dict[str, list[list[str]]]:
    """The first table after each heading of TABLES, as rows of cell strings."""
    lines = NOTE.read_text(encoding="utf-8").splitlines()
    found: dict[str, list[list[str]]] = {}
    for start, name in TABLES.items():
        at = next(i for i, line in enumerate(lines) if line.startswith(start))
        rows: list[list[str]] = []
        for line in lines[at + 1 :]:
            if line.startswith("|"):
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                # the header of table 6.2 has |cos| in a cell: rejoin what the split cut
                rows.append(cells)
            elif rows:
                break
        body = [r for r in rows[2:]]
        found[name] = body
    return found


def clean(cell: str) -> str:
    cell = (
        cell.replace("–", "").replace("−", "-").replace(",", "") if cell != "–" else ""
    )
    return cell.strip()


def cmd_tables() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in note_tables().items():
        header = HEADERS[name].split(",")
        path = OUT / name
        with open(path, "w", newline="", encoding="utf-8") as fh:
            fh.write(
                f"# {name}: table of docs/notes/pinnacle_development_note_2026-12-02.md "
                "(8 x H200, PINNACLE checkout with changelog to 2026-11-29, commit not recorded, float64: run set H200-A); "
                "provenance reported_table\n"
            )
            writer = csv.writer(fh)
            writer.writerow(header)
            for row in rows:
                if name in ("element_size_check.csv", "full_build_cost.csv"):
                    cells = [
                        c.replace(",", "") if re.fullmatch(r"[\d,]+", c) else c
                        for c in row
                    ]
                elif name == "patches_free_surface.csv":
                    cells = [
                        clean(c) if i < 12 or i in (13, 14) else c
                        for i, c in enumerate(row)
                    ]
                else:
                    cells = [clean(c) for c in row]
                if len(cells) != len(header):
                    raise SystemExit(
                        f"{name}: {len(cells)} cells for {len(header)} columns: {row}"
                    )
                writer.writerow(cells)
        print(f"wrote {path.relative_to(REPO)}: {len(rows)} rows")


def read(name: str) -> list[dict[str, str]]:
    with open(OUT / name, encoding="utf-8") as fh:
        return list(csv.DictReader(line for line in fh if not line.startswith("#")))


def rms_ln(pairs: list[tuple[float, float]]) -> float:
    return math.sqrt(sum(math.log(c / m) ** 2 for c, m in pairs) / len(pairs))


def cmd_check() -> None:
    tracks = read("tracks_ambench.csv")
    with open(REPO / "data/lpbf/in718/k1_single_tracks.csv", encoding="utf-8") as fh:
        nist = {
            r["line"]: r
            for r in csv.DictReader(l for l in fh if not l.startswith('"#'))
        }
    worst = 0.0
    for row in tracks:
        ref = nist[row["line"]]
        worst = max(
            worst,
            abs(float(row["depth_measured_um"]) - float(ref["depth_um"])),
            abs(float(row["width_measured_um"]) - float(ref["width_um"])),
        )
    print(
        f"measured values of the note against the NIST workbook values: largest difference {worst:.2f} um"
    )
    depth = rms_ln(
        [(float(r["depth_um"]), float(r["depth_measured_um"])) for r in tracks]
    )
    width = rms_ln(
        [(float(r["width_um"]), float(r["width_measured_um"])) for r in tracks]
    )
    print(
        f"rms of ln(computed / measured): depth {depth:.3f} (note: 0.151), width {width:.3f} (note: 0.122)"
    )
    pct = lambda key: math.sqrt(sum(float(r[key]) ** 2 for r in tracks) / len(tracks))  # noqa: E731
    print(
        f"rms error in percent: depth {pct('depth_error_pct'):.1f}, width {pct('width_error_pct'):.1f}"
    )
    patches = [r for r in read("patches_conduction.csv") if r["relative_density_pct"]]
    hit = 0
    for r in patches:
        computed_lof = float(r["unmelted_pct"]) > 0.1
        reported_lof = r["reported"] == "LOF"
        hit += computed_lof == reported_lof
    print(
        f"lack of fusion yes/no (unmelted > 0.1 %) against the reported regime, points with a "
        f"measured density: {hit} of {len(patches)} (note: 18 of 19)"
    )
    lof = [r for r in patches if r["reported"] == "LOF"]
    ratios = [
        (100.0 - float(r["relative_density_pct"])) / float(r["unmelted_pct"])
        for r in lof
    ]
    print(
        "measured porosity over computed unmelted share at the lack-of-fusion points: "
        + ", ".join(f"{r['deck']} {x:.1f}" for r, x in zip(lof, ratios))
    )
    cost = read("tracks_window.csv")
    walls = sorted(float(r["wall_s"]) for r in cost)
    print(
        f"window tracks: {len(cost)} runs, wall {walls[0]:.0f} to {walls[-1]:.0f} s, sum {sum(walls) / 3600:.2f} h"
    )
    walls = [float(r["wall_s"]) for r in read("patches_conduction.csv")]
    print(f"conduction patches: {len(walls)} runs, sum {sum(walls) / 3600:.2f} h")
    walls = [
        float(m.group(1))
        for r in read("patches_free_surface.csv")
        if (m := re.match(r"(\d+) s", r["note"]))
    ]
    print(
        f"free-surface patches that finished: {len(walls)} runs, sum {sum(walls) / 3600:.1f} h"
    )


def cmd_figures() -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    FIG.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3})
    tracks = read("tracks_ambench.csv")
    with open(REPO / "data/lpbf/in718/k1_single_tracks.csv", encoding="utf-8") as fh:
        nist = {
            r["line"]: r
            for r in csv.DictReader(l for l in fh if not l.startswith('"#'))
        }
    # figure 1: the seven AM Bench tracks
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.6))
    for ax, key, label in (
        (axes[0], "depth", "pool depth"),
        (axes[1], "width", "pool width"),
    ):
        measured = [float(r[f"{key}_measured_um"]) for r in tracks]
        computed = [float(r[f"{key}_um"]) for r in tracks]
        sd = [float(nist[r["line"]][f"{key}_sd_um"]) for r in tracks]
        low, high = 0.9 * min(measured + computed), 1.08 * max(measured + computed)
        ax.plot([low, high], [low, high], color="0.3", lw=0.8)
        ax.fill_between(
            [low, high],
            [0.9 * low, 0.9 * high],
            [1.1 * low, 1.1 * high],
            color="0.85",
            lw=0,
        )
        ax.errorbar(measured, computed, xerr=sd, fmt="o", color="C0", ms=5, capsize=2)
        for r, x, y in zip(tracks, measured, computed):
            ax.annotate(
                r["line"],
                (x, y),
                textcoords="offset points",
                xytext=(5, -9),
                fontsize=8,
            )
        ax.set_xlabel(f"measured {label} (um), NIST AMB2022-03")
        ax.set_ylabel(f"computed {label} (um), free surface, 10 um")
        ax.set_xlim(low, high)
        ax.set_ylim(low, high)
        ax.set_aspect("equal")
    axes[0].set_title("band: within 10 % of the measurement", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "window_tracks_ambench.png", dpi=200)
    plt.close(fig)
    # figure 2: the window tracks against the keyhole number
    window = read("tracks_window.csv")
    ke = [float(r["Ke"]) for r in window]
    from matplotlib.ticker import ScalarFormatter

    fig, axes = plt.subplots(2, 2, figsize=(9.0, 6.4), layout="constrained")
    panels = (
        ("depth_um", "pool depth (um)", True),
        ("width_um", "pool width (um)", False),
        ("cooling_K_s", "median cooling rate at freezing (K/s)", True),
        ("cos_build", "median |cos| of freezing direction to BD", False),
    )
    spot = [float(r["d4sigma_um"]) for r in window]
    for index, (ax, (key, label, log)) in enumerate(zip(axes.ravel(), panels)):
        points = ax.scatter(
            ke, [float(r[key]) for r in window], c=spot, cmap="viridis", s=22
        )
        if index >= 2:
            ax.set_xlabel("keyhole number Ke (absorptivity 0.70, as in the note)")
        ax.set_ylabel(label)
        ax.set_xscale("log")
        ax.set_xticks([10, 15, 20, 30, 40, 60])
        ax.xaxis.set_major_formatter(ScalarFormatter())
        ax.xaxis.set_minor_formatter(plt.NullFormatter())
        if log:
            ax.set_yscale("log")
            if key == "depth_um":
                ax.set_yticks([60, 100, 200, 400, 600])
                ax.yaxis.set_major_formatter(ScalarFormatter())
                ax.yaxis.set_minor_formatter(plt.NullFormatter())
    fig.colorbar(
        points, ax=axes.ravel().tolist(), label="beam diameter D4sigma (um)", shrink=0.8
    )
    fig.savefig(FIG / "window_tracks_keyhole_number.png", dpi=200)
    plt.close(fig)
    # figure 3: conduction patches, unmelted share against measured porosity and overlap index
    patches = read("patches_conduction.csv")
    style = {
        "LOF": ("C3", "s"),
        "dense": ("C0", "o"),
        "keyhole": ("C1", "^"),
        "cracks": ("C4", "D"),
        "": ("0.5", "x"),
    }
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.7))
    for name, (color, marker) in style.items():
        chosen = [r for r in patches if r["reported"] == name]
        if not chosen:
            continue
        axes[0].scatter(
            [float(r["overlap_index"]) for r in chosen],
            [max(float(r["unmelted_pct"]), 2e-3) for r in chosen],
            color=color,
            marker=marker,
            s=24,
            label=name or "variation (no report)",
        )
        dense = [r for r in chosen if r["relative_density_pct"]]
        axes[1].scatter(
            [100.0 - float(r["relative_density_pct"]) for r in dense],
            [max(float(r["unmelted_pct"]), 2e-3) for r in dense],
            color=color,
            marker=marker,
            s=24,
            label=name,
        )
    axes[0].axvline(1.0, color="0.3", lw=0.8)
    axes[0].set_xlabel("overlap index (H/W)^2 + (t/D)^2 of the computed pool")
    axes[0].set_ylabel("computed unmelted share (%); 0 drawn at 0.002")
    axes[0].set_yscale("log")
    axes[0].legend(fontsize=7, title="regime reported in the article", title_fontsize=7)
    line = [0.05, 10.0]
    axes[1].plot(line, line, color="0.3", lw=0.8)
    axes[1].plot(line, [v / 10.0 for v in line], color="0.3", lw=0.8, ls="--")
    axes[1].set_xlabel("measured porosity, 100 - relative density (%)")
    axes[1].set_ylabel("computed unmelted share (%); 0 drawn at 0.002")
    axes[1].set_xscale("log")
    axes[1].set_yscale("log")
    axes[1].set_title("solid: equal; dashed: one tenth", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "window_patches_lack_of_fusion.png", dpi=200)
    plt.close(fig)
    # figure 4: cost
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.4))
    gpus, seconds = [1, 4, 8], [7.09, 1.73, 0.79]
    axes[0].plot(
        gpus,
        [seconds[0] / s for s in seconds],
        "o-",
        color="C0",
        label="measured (note)",
    )
    axes[0].plot(gpus, gpus, color="0.3", lw=0.8, label="ideal")
    axes[0].set_xlabel("GPUs (H200), 5 um free-surface deck, 2.0 M elements")
    axes[0].set_ylabel("speed-up over one GPU")
    axes[0].legend(fontsize=8)
    build = read("full_build_cost.csv")
    names = [r["deck"] for r in build]
    days = [float(r["days"]) for r in build]
    axes[1].barh(names, days, color="C0")
    axes[1].set_xscale("log")
    axes[1].set_xlabel("days on 8 GPUs for the 12-layer reference box (extrapolated)")
    for name, value in zip(names, days):
        axes[1].annotate(
            f"{value:g}",
            (value, name),
            textcoords="offset points",
            xytext=(3, -3),
            fontsize=8,
        )
    fig.tight_layout()
    fig.savefig(FIG / "window_cost.png", dpi=200)
    plt.close(fig)
    for name in (
        "window_tracks_ambench",
        "window_tracks_keyhole_number",
        "window_patches_lack_of_fusion",
        "window_cost",
    ):
        print("wrote", (FIG / f"{name}.png").relative_to(REPO))


def main() -> None:
    commands = {"tables": cmd_tables, "check": cmd_check, "figures": cmd_figures}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        raise SystemExit(__doc__)
    commands[sys.argv[1]]()


if __name__ == "__main__":
    main()
