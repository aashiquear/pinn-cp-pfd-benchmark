#!/usr/bin/env python3
"""Part V: the acceptance runs of run set H200-B (note of 2026-12-03).

usage:
  scripts/lpbf_window_acceptance.py tables     # the tables of the note as CSV files
  scripts/lpbf_window_acceptance.py check      # the summary numbers of the note against its tables
  scripts/lpbf_window_acceptance.py figures    # the figures of report section 6.16
  scripts/lpbf_window_acceptance.py reset      # the layer-reset pair run for this repository

The note (`docs/notes/pinnacle_development_note_2_2026-12-03.md`) reports run set H200-B:
56 decks on eight H200 cards, one deck per card, PINNACLE update of 2026-12-02 (ADR 0061
to 0064, commit not recorded), float64 (table of run sets in report section 6.15). This
script reruns nothing. It turns the tables of the note into data files
(`data/lpbf/in718/window/acceptance_*.csv`, provenance `reported_table` of the note),
recomputes the numbers its text states from those tables, and draws the figures. Run with
`python3` (matplotlib, numpy).
"""

from __future__ import annotations

import csv
import math
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NOTE = REPO / "docs/notes/pinnacle_development_note_2_2026-12-03.md"
OUT = REPO / "data/lpbf/in718/window"
FIG = REPO / "figures/lpbf"
SETTINGS = ("constant065", "cavity030", "cavity045", "cavity055")
#: measured lack of fusion (%) of the three published builds of the acceptance test
MEASURED = {"W_f_watring_bc1": 6.62, "W_f_liu_s1": 3.46, "W_f_sharma_19": 3.0}
#: measured porosity (%) of the three keyhole builds (100 - relative density)
KEYHOLE = {"W_f_c11_keyhole": 7.1, "W_f_c14_keyhole": 5.2, "W_f_c19_keyhole": 2.3}


def table_after(heading: str) -> list[list[str]]:
    """Body rows of the first table after a heading of the note."""
    lines = NOTE.read_text(encoding="utf-8").splitlines()
    at = next(i for i, line in enumerate(lines) if line.startswith(heading))
    rows: list[list[str]] = []
    for line in lines[at + 1 :]:
        if line.startswith("|"):
            rows.append(
                [
                    c.strip()
                    for c in line.replace("\\|", "!").strip().strip("|").split("|")
                ]
            )
        elif rows:
            break
    return rows[2:]


def number(cell: str) -> str:
    return (
        cell.replace("−", "-")
        .replace("**", "")
        .replace("+", "")
        .replace(",", "")
        .strip()
    )


def pair(cell: str) -> list[str]:
    return [number(part) for part in cell.split("/")]


def write(name: str, header: str, rows: list[list[str]]) -> None:
    columns = header.split(",")
    path = OUT / name
    with open(path, "w", newline="", encoding="utf-8") as fh:
        fh.write(
            f"# {name}: table of docs/notes/pinnacle_development_note_2_2026-12-03.md ("
            "8 x H200, PINNACLE update of 2026-12-02 (ADR 0061 to 0064), commit not recorded, float64, one deck per card: run set H200-B); "
            "provenance reported_table\n"
        )
        writer = csv.writer(fh)
        writer.writerow(columns)
        for row in rows:
            if len(row) != len(columns):
                raise SystemExit(
                    f"{name}: {len(row)} cells for {len(columns)} columns: {row}"
                )
            writer.writerow(row)
    print(f"wrote {path.relative_to(REPO)}: {len(rows)} rows")


def cmd_tables() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for cells in table_after("### 4.1"):
        if not re.fullmatch(r"[\d.]+", cells[0]):
            continue
        row = [number(c) for c in cells[:4]] + pair(cells[4])
        for cell in cells[5:]:
            row += pair(cell)
        rows.append(row)
    header = "line,power_W,speed_mm_s,d4sigma_um,depth_measured_um,width_measured_um"
    for name in SETTINGS:
        header += f",depth_error_pct_{name},width_error_pct_{name}"
    write("acceptance_tracks_absorptivity.csv", header, rows)

    rows = []
    for cells in table_after("### 4.2"):
        deck = cells[0].split(" (")[0]
        packing = (
            "1"
            if "dense" in deck
            else (m.group(1) if (m := re.search(r"pack([\d.]+)", deck)) else "0.6")
        )
        pockets = re.match(r"(\d+)(?: \(([\d.]+) %\))?", cells[13])
        assert pockets is not None
        rows.append(
            [deck, packing]
            + [number(c) for c in cells[1:8]]
            + pair(cells[8])
            + [number(cells[9])]
            + pair(cells[10])
            + [
                number(cells[11]),
                number(cells[12]),
                pockets.group(1),
                pockets.group(2) or "0",
            ]
            + [number(c) for c in cells[14:17]]
        )
    write(
        "acceptance_patches_free_surface.csv",
        "deck,packing,power_W,speed_mm_s,d4sigma_um,hatch_um,layer_um,rotation_deg,Ke,pool_width_um,"
        "pool_depth_um,floor_um,unmelted_reported_pct,unmelted_enclosed_pct,voids,gas_pores_pct,"
        "pockets,pocket_porosity_pct,metal_ratio,recoveries,wall_h",
        rows,
    )

    rows = []
    for cells in table_after("### 4.3"):
        deck = cells[0].split(" (")[0]
        model = "conduction_reset" if deck.startswith("R_") else "free_surface"
        rows.append(
            [deck, model]
            + [number(c) for c in cells[1:5]]
            + pair(cells[5])
            + pair(cells[6])
            + [number(c) for c in cells[7:11]]
        )
    write(
        "acceptance_solidification_grains.csv",
        "deck,model,G_K_m,cooling_K_s,R_m_s,cos_build,intercept_x_um,intercept_y_um,intercept_bd_um,"
        "complete_x_um,complete_y_um,complete_bd_um,d_complete_um,fibre_100,taylor_bd,unlabelled_share",
        rows,
    )


def read(name: str) -> list[dict[str, str]]:
    with open(OUT / name, encoding="utf-8") as fh:
        return list(csv.DictReader(line for line in fh if not line.startswith("#")))


def rms_ln_of_errors(errors: list[float]) -> float:
    return math.sqrt(sum(math.log(1.0 + e / 100.0) ** 2 for e in errors) / len(errors))


def clear_of_floor(patches: list[dict[str, str]]) -> list[str]:
    """Free-surface patches whose pool stayed above the bottom of the mesh."""
    return [r["deck"] for r in patches if float(r["floor_um"]) > 0.0]


def fit_power(x: list[float], y: list[float]) -> tuple[float, float, float]:
    """``y = a x^b`` by least squares of the logarithms; leave-one-out rms of ln."""
    import numpy as np

    lx, ly = np.log(x), np.log(y)
    slope, intercept = np.polyfit(lx, ly, 1)
    errors = []
    for k in range(len(x)):
        keep = np.arange(len(x)) != k
        s, c = np.polyfit(lx[keep], ly[keep], 1)
        errors.append(ly[k] - (s * lx[k] + c))
    return (
        float(np.exp(intercept)),
        float(slope),
        float(np.sqrt(np.mean(np.square(errors)))),
    )


def cmd_check() -> None:
    import numpy as np

    tracks = read("acceptance_tracks_absorptivity.csv")
    print(
        "seven AM Bench tracks, from the rounded percent errors of the table (note in brackets):"
    )
    stated = {
        "constant065": (0.154, 0.116, 4),
        "cavity030": (0.300, 0.092, 0),
        "cavity045": (0.086, 0.162, 5),
        "cavity055": (0.107, 0.188, 4),
    }
    for name in SETTINGS:
        depth = [float(r[f"depth_error_pct_{name}"]) for r in tracks]
        width = [float(r[f"width_error_pct_{name}"]) for r in tracks]
        within = sum(abs(e) <= 10.0 for e in depth)
        print(
            f"  {name}: rms of ln depth {rms_ln_of_errors(depth):.3f} ({stated[name][0]:.3f}), "
            f"width {rms_ln_of_errors(width):.3f} ({stated[name][1]:.3f}), depth within 10 %: "
            f"{within} ({stated[name][2]}) of 7"
        )
    patches = read("acceptance_patches_free_surface.csv")
    ratio = [float(r["metal_ratio"]) for r in patches]
    print(
        f"metal ratio of {len(patches)} free-surface patches: {min(ratio):.3f} to {max(ratio):.3f} (note: 1.002 to 1.019 in 23)"
    )
    by_deck = {r["deck"]: r for r in patches}
    print("lack of fusion, measured over computed:")
    for deck, measured in MEASURED.items():
        r = by_deck[deck]
        reported, enclosed = (
            float(r["unmelted_reported_pct"]),
            float(r["unmelted_enclosed_pct"]),
        )
        factor = f"{measured / enclosed:.0f}" if enclosed > 0.0 else "no enclosed void"
        print(
            f"  {deck}: reported {reported} %, factor {measured / reported:.0f}; enclosed {enclosed} %, factor {factor}"
        )
    half = by_deck["P_bc1_pack0.5"]
    print(
        f"  Watring BC1 at packing 0.5: factor {6.62 / float(half['unmelted_reported_pct']):.0f} "
        f"(reported), {6.62 / float(half['unmelted_enclosed_pct']):.0f} (enclosed; note: 24)"
    )
    print(
        "keyhole patches: pocket porosity against the measured porosity, and the floor:"
    )
    for deck, measured in KEYHOLE.items():
        r = by_deck[deck]
        print(
            f"  {deck}: {r['pocket_porosity_pct']} % against {measured} %, {r['pockets']} pockets, pool floor {r['floor_um']} um above the mesh bottom"
        )
    floor = [r for r in patches if float(r["floor_um"]) <= 0.0]
    close = [r for r in patches if 0.0 < float(r["floor_um"]) <= 40.0]
    print(
        f"pool at the bottom of the mesh: {len(floor)} patches ({', '.join(r['deck'] for r in floor)}); within 40 um: {len(close)} ({', '.join(r['deck'] for r in close)})"
    )
    wall = [float(r["wall_h"]) for r in patches]
    print(
        f"cost of the {len(patches)} free-surface patches: {sum(wall):.1f} card-hours ({min(wall)} to {max(wall)} h each)"
    )
    amb = by_deck["K_amb"]
    print(
        f"gas porosity at the AM Bench point: {amb['gas_pores_pct']} % against 0.013 % (CT, quoted by the note): factor {float(amb['gas_pores_pct']) / 0.013:.0f}"
    )
    # the grain laws of the note
    grains = {r["deck"]: r for r in read("acceptance_solidification_grains.csv")}
    chosen = [d for d in clear_of_floor(patches) if d in grains]
    for label, decks in (
        ("all clear of the floor", chosen),
        (
            "clear of the floor, packing 0.6",
            [d for d in chosen if by_deck[d]["packing"] == "0.6"],
        ),
    ):
        rate = [float(grains[d]["cooling_K_s"]) for d in decks]
        size = [float(grains[d]["d_complete_um"]) for d in decks]
        a, b, loo = fit_power(rate, size)
        print(
            f"grain size law d = a (cooling rate)^b, {label} ({len(decks)} patches): a {a:.0f} um, b {b:.3f}, leave-one-out rms of ln {loo:.3f} (note: 653, -0.242, 0.043 over 17)"
        )
        ke = np.array([float(by_deck[d]["Ke"]) for d in decks])
        taylor = np.array([float(grains[d]["taylor_bd"]) for d in decks])
        for scale, name in ((1.0, "Ke of PINNACLE"), (22.97 / 16.55, "Ke of the note")):
            slope, intercept = np.polyfit(scale * ke, taylor, 1)
            r = float(np.corrcoef(ke, taylor)[0, 1])
            print(
                f"  Taylor factor M = {intercept:.3f} + {slope:.4f} Ke ({name}), r {r:.2f} (note: 2.516 + 0.0217 Ke, r 0.95)"
            )
    bd = [
        float(r["intercept_bd_um"]) / float(r["complete_bd_um"])
        for r in grains.values()
        if r["model"] == "free_surface"
    ]
    print(
        f"intercept along BD, all runs over complete runs, free-surface patches: {min(bd):.2f} to {max(bd):.2f}"
    )


def cmd_figures() -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    FIG.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3})
    tracks = read("acceptance_tracks_absorptivity.csv")
    labels = {
        "constant065": "constant 0.65",
        "cavity030": "cavity, flat 0.30",
        "cavity045": "cavity, flat 0.45",
        "cavity055": "cavity, flat 0.55",
    }
    colors = {
        "constant065": "0.35",
        "cavity030": "C0",
        "cavity045": "C1",
        "cavity055": "C3",
    }
    # figure 1: depth and width error of the seven tracks for the four absorptivity settings
    order = sorted(tracks, key=lambda r: float(r["depth_measured_um"]))
    x = np.arange(len(order))
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.6), sharey=True)
    for ax, key, title in (
        (axes[0], "depth", "pool depth"),
        (axes[1], "width", "pool width"),
    ):
        ax.axhspan(-10, 10, color="0.88", lw=0)
        ax.axhline(0.0, color="0.3", lw=0.8)
        for k, name in enumerate(SETTINGS):
            ax.bar(
                x + 0.2 * (k - 1.5),
                [float(r[f"{key}_error_pct_{name}"]) for r in order],
                0.2,
                color=colors[name],
                label=labels[name],
            )
        ax.set_xticks(x)
        ax.set_xticklabels(
            [
                f"{r['line']}\n{float(r['depth_measured_um']):.0f} um\nd {r['d4sigma_um']}"
                for r in order
            ],
            fontsize=7,
        )
        ax.set_title(f"{title}: error against NIST AMB2022-03 (%)", fontsize=9)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("computed - measured (%); band: within 10 %")
    axes[0].set_xlabel("track, measured depth, D4sigma (um)")
    axes[1].legend(fontsize=7, ncol=2)
    fig.tight_layout()
    fig.savefig(FIG / "acceptance_tracks_absorptivity.png", dpi=200)
    plt.close(fig)

    # figure 2: the metal kept, before and after the update; lack of fusion against measurement
    patches = read("acceptance_patches_free_surface.csv")
    by_deck = {r["deck"]: r for r in patches}
    with open(OUT / "patches_free_surface.csv", encoding="utf-8") as fh:
        before = [
            r
            for r in csv.DictReader(l for l in fh if not l.startswith("#"))
            if r["mean_phi"]
        ]
    twin = {
        "F_hatch170": "W_f_hatch170",
        "F_power200": "W_f_power200",
        "F_speed1400": "W_f_speed1400",
        "F_C01": "W_f_watring_bc1",
        "F_C09": "W_f_c09",
        "F_rot90": "K_amb",
        "F_rot67": "G_rot67",
        "F_rot45": "G_rot45",
        "F_hatch150": "G_hatch150",
        "F_power370": "K_p370",
        "F_speed600": "G_speed600",
    }
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.8))
    names = [r["patch"] for r in before if r["patch"] in twin]
    y = np.arange(len(names))
    axes[0].barh(
        y - 0.2,
        [float(r["mean_phi"]) for r in before if r["patch"] in twin],
        0.4,
        color="0.6",
        label="before: mean phase field of the built region",
    )
    axes[0].barh(
        y + 0.2,
        [float(by_deck[twin[n]]["metal_ratio"]) for n in names],
        0.4,
        color="C0",
        label="after (ADR 0061): metal held / metal laid",
    )
    axes[0].axvline(1.0, color="0.3", lw=0.8)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels([n.replace("F_", "") for n in names], fontsize=7)
    axes[0].set_xlabel("share of the metal kept")
    axes[0].set_xlim(0, 1.1)
    axes[0].legend(fontsize=7, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    axes[0].grid(axis="y", visible=False)
    shown = [
        ("W_f_watring_bc1", "Watring BC1", 6.62),
        ("W_f_liu_s1", "Liu S1", 3.46),
        ("W_f_sharma_19", "Sharma 19", 3.0),
        ("P_bc1_pack0.5", "Watring BC1\npacking 0.5", 6.62),
        ("P_bc1_pack0.7", "Watring BC1\npacking 0.7", 6.62),
    ]
    x = np.arange(len(shown))
    floor = 2.0e-3
    axes[1].bar(
        x - 0.27,
        [m for _, _, m in shown],
        0.27,
        color="0.3",
        label="measured (as quoted by the note)",
    )
    axes[1].bar(
        x,
        [max(float(by_deck[d]["unmelted_reported_pct"]), floor) for d, _, _ in shown],
        0.27,
        color="C1",
        label="computed: unmelted, as reported",
    )
    axes[1].bar(
        x + 0.27,
        [max(float(by_deck[d]["unmelted_enclosed_pct"]), floor) for d, _, _ in shown],
        0.27,
        color="C3",
        label="computed: enclosed under consolidated metal",
    )
    axes[1].set_yscale("log")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels([n for _, n, _ in shown], fontsize=7)
    axes[1].set_ylabel("lack of fusion (%); 0 drawn at 0.002")
    axes[1].set_ylim(1.5e-3, 300.0)
    axes[1].legend(fontsize=7, loc="upper right")
    axes[1].grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(FIG / "acceptance_metal_and_lack_of_fusion.png", dpi=200)
    plt.close(fig)

    # figure 3: the pool against the plate
    fig, ax = plt.subplots(figsize=(6.4, 3.9))
    ke = np.array([float(r["Ke"]) for r in patches])
    cut = np.array([float(r["floor_um"]) <= 0.0 for r in patches])
    # plate of the decks that were run: 400 um in the three keyhole decks, 200 um otherwise
    plate = np.array([400.0 if "keyhole" in r["deck"] else 200.0 for r in patches])
    reach = plate - np.array([float(r["floor_um"]) for r in patches])
    ax.scatter(
        ke[~cut],
        reach[~cut],
        color="C0",
        s=24,
        label="deepest liquid below the plate surface",
    )
    ax.scatter(
        ke[cut],
        reach[cut],
        color="C3",
        marker="^",
        s=34,
        label="pool cut by the bottom of the mesh (lower bound)",
    )
    ax.scatter(
        ke,
        plate,
        color="0.3",
        marker="_",
        s=120,
        label="plate of the deck that was run",
    )
    line = np.linspace(7.0, 43.0, 100)
    radius = 38.5
    rule = np.maximum(
        200.0, 1.5 * (np.maximum(0.4 * (line - 1.4), 1.0) * radius + 80.0)
    )
    ax.plot(
        line,
        rule,
        color="C2",
        lw=1.2,
        label="plate of the writer since ADR 0065 (40 um layers)",
    )
    ax.set_xlabel("keyhole number Ke (PINNACLE: absorptivity 0.7, liquidus properties)")
    ax.set_ylabel("depth below the plate surface (um)")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(FIG / "acceptance_pool_and_plate.png", dpi=200)
    plt.close(fig)

    # figure 4: grain size against cooling rate, Taylor factor against Ke, the two intercepts
    grains = {r["deck"]: r for r in read("acceptance_solidification_grains.csv")}
    clear = set(clear_of_floor(patches))
    fig, axes = plt.subplots(1, 3, figsize=(11.0, 3.6))
    groups = (
        (
            "free surface, pool clear of the mesh bottom",
            "C0",
            "o",
            [d for d in grains if d in clear],
        ),
        (
            "free surface, pool cut by the mesh bottom",
            "C3",
            "^",
            [d for d in grains if d in by_deck and d not in clear],
        ),
        (
            "conduction with layer reset",
            "0.4",
            "s",
            [d for d in grains if grains[d]["model"] != "free_surface"],
        ),
    )
    for label, color, marker, decks in groups:
        axes[0].scatter(
            [float(grains[d]["cooling_K_s"]) for d in decks],
            [float(grains[d]["d_complete_um"]) for d in decks],
            color=color,
            marker=marker,
            s=24,
            label=label,
        )
        axes[2].scatter(
            [float(grains[d]["intercept_bd_um"]) for d in decks],
            [float(grains[d]["complete_bd_um"]) for d in decks],
            color=color,
            marker=marker,
            s=24,
        )
        with_ke = [d for d in decks if d in by_deck]
        axes[1].scatter(
            [float(by_deck[d]["Ke"]) for d in with_ke],
            [float(grains[d]["taylor_bd"]) for d in with_ke],
            color=color,
            marker=marker,
            s=24,
        )
    decks = groups[0][3]
    a, b, _ = fit_power(
        [float(grains[d]["cooling_K_s"]) for d in decks],
        [float(grains[d]["d_complete_um"]) for d in decks],
    )
    rate = np.geomspace(5.0e4, 6.0e5, 50)
    axes[0].plot(rate, a * rate**b, color="C0", lw=0.9)
    axes[0].axhline((16.9 * 19.6 * 18.4) ** (1 / 3), color="C2", lw=1.0, ls="--")
    axes[0].annotate(
        "AM Bench 2022 3D EBSD,\nas quoted by the note",
        (1.6e4, 18.8),
        fontsize=7,
        color="C2",
    )
    axes[0].set_xscale("log")
    axes[0].set_yscale("log")
    axes[0].set_xticks([2.0e4, 5.0e4, 1.0e5, 2.0e5, 5.0e5])
    axes[0].set_xticklabels(["2e4", "5e4", "1e5", "2e5", "5e5"])
    axes[0].xaxis.set_minor_formatter(plt.NullFormatter())
    axes[0].yaxis.set_minor_formatter(plt.NullFormatter())
    axes[0].set_ylim(17.0, 64.0)
    axes[0].set_yticks([20, 30, 40, 50])
    axes[0].set_yticklabels(["20", "30", "40", "50"])
    axes[0].set_xlabel("median cooling rate at freezing (K/s)")
    axes[0].set_ylabel("grain size d, complete runs (um)")
    axes[0].legend(fontsize=6, loc="upper right")
    axes[1].axhline(3.07, color="0.3", lw=0.8, ls=":")
    axes[1].annotate("random texture 3.07", (8.0, 3.075), fontsize=7)
    axes[1].set_xlabel("keyhole number Ke (PINNACLE)")
    axes[1].set_ylabel("Taylor factor along BD")
    axes[2].plot([15, 70], [15, 70], color="0.3", lw=0.8)
    axes[2].set_xlabel("intercept along BD, all runs (um)")
    axes[2].set_ylabel("intercept along BD, complete runs (um)")
    fig.tight_layout()
    fig.savefig(FIG / "acceptance_grains.png", dpi=200)
    plt.close(fig)
    for name in (
        "acceptance_tracks_absorptivity",
        "acceptance_metal_and_lack_of_fusion",
        "acceptance_pool_and_plate",
        "acceptance_grains",
    ):
        print("wrote", (FIG / f"{name}.png").relative_to(REPO))


def cmd_reset() -> None:
    """Cooling at freezing per layer of the pair of conduction patches with and without reset.

    Reads `results/lpbf/in718/window_next/r_power200_{noreset,reset}/process_state.npz`
    (PINNACLE output, not in the repository) and writes
    `data/lpbf/in718/window/reset_pair_layers.csv`.
    """
    import numpy as np

    um = 1.0e-6
    plate, layer, low, high = 360.0 * um, 40.0 * um, 190.0 * um, 410.0 * um
    # start of the scan of layers 2 and 3: three tracks of 310 um at 0.96 m/s with 0.2 ms
    # between them, 2.5 ms between layers
    scan = 3 * 310.0e-6 / 0.96 + 2 * 2.0e-4
    starts = [0.0, scan + 2.5e-3, 2 * (scan + 2.5e-3)]
    rows = []
    for name in ("noreset", "reset"):
        record = np.load(
            REPO / f"results/lpbf/in718/window_next/r_power200_{name}/process_state.npz"
        )
        c, rate, when = (
            record["centroid"],
            record["freeze_cooling_rate"],
            record["freeze_time"],
        )
        inside = (
            np.all((c[:, :2] >= low) & (c[:, :2] <= high), axis=1)
            & np.isfinite(rate)
            & (rate > 0)
        )
        for k in range(-1, 3):
            z0 = plate + k * layer if k >= 0 else plate - 2 * layer
            z1 = plate + (k + 1) * layer if k >= 0 else plate
            chosen = inside & (c[:, 2] > z0) & (c[:, 2] < z1)
            last = when[chosen]
            share = [
                float(
                    np.mean(
                        (last >= starts[j])
                        & (last < (starts[j + 1] if j < 2 else np.inf))
                    )
                )
                for j in range(3)
            ]
            rows.append(
                [
                    name,
                    "plate, top 80 um" if k < 0 else f"layer {k + 1}",
                    int(chosen.sum()),
                    f"{np.median(rate[chosen]):.4g}",
                ]
                + [f"{v:.3f}" for v in share]
            )
        chosen = inside & (c[:, 2] > plate)
        rows.append(
            [
                name,
                "layers 1 to 3",
                int(chosen.sum()),
                f"{np.median(rate[chosen]):.4g}",
                "",
                "",
                "",
            ]
        )
    path = OUT / "reset_pair_layers.csv"
    with open(path, "w", newline="", encoding="utf-8") as fh:
        fh.write(
            "# reset_pair_layers.csv: median cooling rate at the last freezing per layer, and the share of the\n"
            "# elements whose last freezing fell in the scan of layer 1, 2, 3; conduction patches at 200 W,\n"
            "# 960 mm/s with and without layer_reset_temperature (ledger lpbf-window-reset-pair);\n"
            "# provenance: computed (PINNACLE run of this repository)\n"
        )
        writer = csv.writer(fh)
        writer.writerow(
            "deck,elements_of,elements,median_cooling_K_s,last_frozen_in_layer1,last_frozen_in_layer2,last_frozen_in_layer3".split(
                ","
            )
        )
        writer.writerows(rows)
    for row in rows:
        print(*row, sep="  ")
    print(f"wrote {path.relative_to(REPO)}")


def main() -> None:
    commands = {
        "tables": cmd_tables,
        "check": cmd_check,
        "figures": cmd_figures,
        "reset": cmd_reset,
    }
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        raise SystemExit(__doc__)
    commands[sys.argv[1]]()


if __name__ == "__main__":
    main()
