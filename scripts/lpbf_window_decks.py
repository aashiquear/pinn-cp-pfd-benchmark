#!/usr/bin/env python3
"""Part V: decks of the acceptance runs of the development note, for the H200 machine.

usage: PYTHONPATH=<pinnacle>/src python3.11 scripts/lpbf_window_decks.py

Writes `decks/lpbf/in718/window/*.i` with PINNACLE's own deck writer
(`pinnacle.components.additive.lpbf_decks.patch_deck`, ADR 0064; the same decks come from
`pinnacle lpbf deck patch`). Every deck is a patch of three layers of three tracks of
310 um at 10 um elements on one card. The cases are the acceptance tests of
`docs/notes/pinnacle_development_note_2026-12-02.md`:

* 4.8: the 200 W patch with a free surface must keep its metal and give the unmelted
  share of the conduction patch at the same point;
* 4.2: three published lack-of-fusion builds, amount within a factor of 2;
* 4.9 and 4.5: the three keyhole patches that became non-finite (now with the recovery
  of PINNACLE ADR 0062), and their gas pockets;
* the other patches of the note that lost their powder.

The packing fraction of the powder, 0.6, is ASSUMED (not measured for these builds).

These twelve decks are part of run set H200-B (note of 2026-12-03); their plates (200 um,
400 um for the keyhole points) are given here so that the script keeps writing the decks
that were run. `decks/lpbf/in718/window_next/` holds the decks of the tests that
note leaves open, with the plate sized to the pool by the writer (PINNACLE ADR 0065):

* the three keyhole patches again (their pools reached the bottom of the 400 um plate);
* the 285 W, 600 mm/s patch, whose pool reached the bottom of the 200 um plate;
* the pair that isolates the layer reset (conduction, same deck with and without it).
"""

from __future__ import annotations

from pathlib import Path

from pinnacle.components.additive.lpbf_decks import deck_summary, patch_deck

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "decks/lpbf/in718/window"
RESULTS = "../../../../results/lpbf/in718/window"
UM = 1.0e-6

# name: power W, speed mm/s, hatch um, layer um, rotation deg, plate um, model, packing, what
CASES = {
    "c_power200": (
        200,
        960,
        110,
        40,
        90,
        200,
        "conduction",
        1.0,
        "4.8 reference: conduction patch at the 200 W point",
    ),
    "f_power200_dense": (
        200,
        960,
        110,
        40,
        90,
        200,
        "free_surface",
        1.0,
        "4.8: powder laid as dense material, to compare with c_power200",
    ),
    "f_power200": (
        200,
        960,
        110,
        40,
        90,
        200,
        "free_surface",
        0.6,
        "4.8: powder at a packing of 0.6",
    ),
    "f_watring_bc1": (
        168,
        1475,
        100,
        30,
        67,
        200,
        "free_surface",
        0.6,
        "4.2: Watring 2020 BC1, measured lack of fusion 6.62 %",
    ),
    "f_liu_s1": (
        210,
        1200,
        100,
        40,
        67,
        200,
        "free_surface",
        0.6,
        "4.2: Liu 2023 S1, measured 3.46 %",
    ),
    "f_sharma_19": (
        180,
        960,
        110,
        40,
        67,
        200,
        "free_surface",
        0.6,
        "4.2: Sharma 2024 #19, measured 3.0 %",
    ),
    "f_hatch170": (
        285,
        960,
        170,
        40,
        90,
        200,
        "free_surface",
        0.6,
        "patch of the note that lost its powder",
    ),
    "f_speed1400": (
        285,
        1400,
        110,
        40,
        90,
        200,
        "free_surface",
        0.6,
        "patch of the note that lost its powder",
    ),
    "f_c09": (
        240,
        1400,
        110,
        40,
        67,
        200,
        "free_surface",
        0.6,
        "patch of the note that lost its powder",
    ),
    "f_c11_keyhole": (
        240,
        300,
        110,
        40,
        67,
        400,
        "free_surface",
        0.6,
        "4.9, 4.5: non-finite at 12.35 ms in the note; measured density 92.9 %",
    ),
    "f_c14_keyhole": (
        400,
        300,
        110,
        40,
        67,
        400,
        "free_surface",
        0.6,
        "4.9, 4.5: non-finite at 14.95 ms; measured density 94.8 %",
    ),
    "f_c19_keyhole": (
        400,
        520,
        110,
        40,
        67,
        400,
        "free_surface",
        0.6,
        "4.9, 4.5: non-finite at 12.27 ms; measured density 97.7 %",
    ),
}


# name: power W, speed mm/s, hatch um, layer um, rotation deg, model, packing, reset K, what
NEXT = {
    "f_c11_keyhole_deep": (
        240,
        300,
        110,
        40,
        67,
        "free_surface",
        0.6,
        None,
        "4.5: keyhole patch, measured density 92.9 %; plate sized to the pool",
    ),
    "f_c14_keyhole_deep": (
        400,
        300,
        110,
        40,
        67,
        "free_surface",
        0.6,
        None,
        "4.5: keyhole patch, measured density 94.8 %; plate sized to the pool",
    ),
    "f_c19_keyhole_deep": (
        400,
        520,
        110,
        40,
        67,
        "free_surface",
        0.6,
        None,
        "4.5: keyhole patch, measured density 97.7 %; plate sized to the pool",
    ),
    "f_speed600_deep": (
        285,
        600,
        110,
        40,
        90,
        "free_surface",
        0.6,
        None,
        "pool reached the bottom of the 200 um plate; plate sized to the pool",
    ),
    "f_amb_deep": (
        285,
        960,
        110,
        40,
        90,
        "free_surface",
        0.6,
        None,
        "reference point on the sized plate, to compare the cooling rates and grains with the run on the 200 um plate",
    ),
    "r_power200_noreset": (
        200,
        960,
        110,
        40,
        90,
        "conduction",
        1.0,
        None,
        "4.3: the layer reset isolated, without it",
    ),
    "r_power200_reset": (
        200,
        960,
        110,
        40,
        90,
        "conduction",
        1.0,
        353.15,
        "4.3: the layer reset isolated, block at 353.15 K at each new layer",
    ),
}
NEXT_OUT = REPO / "decks/lpbf/in718/window_next"
NEXT_RESULTS = "../../../../results/lpbf/in718/window_next"


OUTCOME = {
    "c_power200": "unmelted 0 %; pool 171 x 127 um; 8 min",
    "f_power200_dense": "metal ratio 1.002; unmelted 0 %; 3.7 h",
    "f_power200": "metal ratio 1.014; unmelted 0 %; 3.0 h",
    "f_watring_bc1": "metal ratio 1.012; unmelted 0.083 % (0.056 % enclosed); 2.5 h",
    "f_liu_s1": "metal ratio 1.012; unmelted 0.187 % (0 enclosed); 2.9 h",
    "f_sharma_19": "metal ratio 1.011; unmelted 0.207 % (0 enclosed); 3.0 h",
    "f_hatch170": "metal ratio 1.019; unmelted 0.966 % (0.837 % enclosed); 3.2 h",
    "f_speed1400": "metal ratio 1.013; unmelted 0 %; 3.0 h",
    "f_c09": "metal ratio 1.012; unmelted 0.103 % (0 enclosed); 3.1 h",
    "f_c11_keyhole": "finished, 0 recoveries; pool at the mesh bottom; 12.1 h",
    "f_c14_keyhole": "finished, 1 recovery; pool at the mesh bottom; 18.8 h",
    "f_c19_keyhole": "finished, 1 recovery; pool at the mesh bottom; 16.2 h",
}


def write_next() -> None:
    NEXT_OUT.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Decks of the tests run set H200-B leaves open",
        "",
        "Written by `scripts/lpbf_window_decks.py` with PINNACLE's deck writer after ADR 0065:",
        "the plate is sized to the pool (1.5 times the depth expected from the keyhole number",
        "plus the layers below the last). Three layers of three tracks of 310 um, 10 um, beam",
        "diameter 77 um, plate at 80 C, one card per deck.",
        "",
        "| deck | elements | plate (um) | case |",
        "|---|---|---|---|",
    ]
    for name, (
        power,
        speed,
        hatch,
        layer,
        rotation,
        model,
        packing,
        reset,
        what,
    ) in NEXT.items():
        free = model == "free_surface"
        text = patch_deck(
            float(power),
            speed * 1.0e-3,
            77.0 * UM,
            hatch * UM,
            layer * UM,
            model=model,
            layer_rotation=float(rotation),
            packing_fraction=packing,
            layer_reset_temperature=reset,
            grains=30 if free else 0,
            pores=free,
            checkpoint_every=20000 if free else 0,
            output_dir=f"{NEXT_RESULTS}/{name}",
        )
        note = (
            f"# Part V, open test of the development note of 2026-12-03: {what}.\n"
            "# GENERATED by scripts/lpbf_window_decks.py.\n"
            + ("# The packing fraction of the powder is ASSUMED.\n" if free else "")
        )
        (NEXT_OUT / f"{name}.i").write_text(note + text)
        size = deck_summary(text)
        plate = float(text.split("substrate_top")[1].split("=")[1].split()[0]) * 1.0e6
        lines.append(f"| `{name}.i` | {size['elements']:,} | {plate:.0f} | {what} |")
        print(
            f"window_next/{name}.i: {size['elements']:,} elements, plate {plate:.0f} um"
        )
    lines += NEXT_README
    (NEXT_OUT / "README.md").write_text("\n".join(lines) + "\n")


NEXT_README = [
    "",
    "## State",
    "",
    "- `r_power200_noreset.i` and `r_power200_reset.i` were run (ledger row",
    "  `lpbf-window-reset-pair`, report section 6.16.6).",
    "- `f_amb_deep.i` was run (ledger row `lpbf-followup-amb-deep`, report section 6.17.4;",
    "  20.7 h on the Radeon host).",
    "- The four other free-surface decks were not run. Expected time on one H200 card, from the",
    "  runs of the same points on the thinner plate scaled by the number of elements:",
    "  about 18 h (`f_c11_keyhole_deep`), 40 h (`f_c14_keyhole_deep`), 28 h",
    "  (`f_c19_keyhole_deep`), 8 h (`f_speed600_deep`).",
    "",
    "## Running and reducing",
    "",
    "```bash",
    "cd decks/lpbf/in718/window_next",
    "pinnacle lpbf gpus --free 24",
    "pinnacle run f_c11_keyhole_deep.i --device cuda:3 > f_c11_keyhole_deep.log 2>&1 &",
    "pinnacle lpbf reduce ../../../../results/lpbf/in718/window_next/* --no-pool -o window_next.csv",
    "```",
    "",
    "## Before a keyhole deck is accepted",
    "",
    "| column of the table | must be |",
    "|---|---|",
    "| `defects.pool_reaches_mesh_bottom` | false |",
    "| `defects.pool_floor_clearance_min` | at least three elements (30 um) |",
    "| `pores.pockets_at_boundary` | stated beside the result; these pockets are not in `pores.pocket_porosity` |",
    "| `metal_ratio` | within 2 % of 1 |",
    "",
    "The test of request 4.5: `pores.pocket_porosity` (pockets away from the mesh boundary)",
    "within a factor of 2 of the measured 7.1 %, 5.2 %, 2.3 % (100 - density, as quoted by",
    "the note from Reddy 2024 and Sharma 2024; not verified against the articles here).",
]


def main() -> None:
    write_next()
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, (
        power,
        speed,
        hatch,
        layer,
        rotation,
        plate,
        model,
        packing,
        what,
    ) in CASES.items():
        free = model == "free_surface"
        text = patch_deck(
            float(power),
            speed * 1.0e-3,
            77.0 * UM,
            hatch * UM,
            layer * UM,
            model=model,
            layer_rotation=float(rotation),
            first_layer_angle=0.0 if free else 90.0,
            plate_thickness=plate * UM,
            packing_fraction=packing,
            grains=30 if free else 0,
            pores=free,
            checkpoint_every=20000 if free else 0,
            output_dir=f"{RESULTS}/{name}",
        )
        note = (
            f"# Part V, acceptance run of the development note of 2026-12-02: {what}.\n"
            f"# GENERATED by scripts/lpbf_window_decks.py. Run on H200 cards as run set H200-B\n"
            f"# (docs/notes/pinnacle_development_note_2_2026-12-03.md, report section 6.16).\n"
            + (
                "# The packing fraction of the powder is ASSUMED.\n"
                if free and packing < 1.0
                else ""
            )
        )
        (OUT / f"{name}.i").write_text(note + text)
        size = deck_summary(text)
        rows.append((name, what, size))
        print(
            f"{name}.i: {size['elements']:,} elements, at most {size['steps']:,} steps"
        )
    lines = [
        "# Decks of the acceptance runs (H200)",
        "",
        "Written by `scripts/lpbf_window_decks.py` with PINNACLE's deck writer (branch",
        "`feat/multi-gpu-and-am-feature-update`). Three layers of three tracks of 310 um, 10 um,",
        "beam diameter 77 um, plate at 80 C. One card per deck.",
        "",
        "All twelve were run as run set H200-B: eight NVIDIA H200 cards, one deck per card,",
        "float64, PINNACLE update of 2026-12-02 (ADR 0061 to 0064, commit not recorded; source",
        "`docs/notes/pinnacle_development_note_2_2026-12-03.md`). The results are in",
        "`data/lpbf/in718/window/acceptance_*.csv` and in section 6.16 of the Part V report.",
        "",
        "| deck | elements | case | outcome (run set H200-B) |",
        "|---|---|---|---|",
    ]
    lines += [
        f"| `{n}.i` | {s['elements']:,} | {w} | {OUTCOME[n]} |" for n, w, s in rows
    ]
    lines += [
        "",
        "## Running",
        "",
        "```bash",
        "cd decks/lpbf/in718/window",
        "pinnacle lpbf gpus --free 12            # cards with 12 GB free",
        "pinnacle run f_power200.i --device cuda:3 > f_power200.log 2>&1 &",
        "tail -f ../../../../results/lpbf/in718/window/f_power200/progress.jsonl",
        "```",
        "",
        "A free-surface deck holds the scan until the material is solid and ends when all is",
        "solid; `end_time` is an upper limit. Measured on one H200 card: 2.5 to 3.7 h for the",
        "nine ordinary free-surface decks, 12.1, 18.8 and 16.2 h for the keyhole decks, 8 min",
        "for the conduction deck. A run that stops continues from its checkpoint (same deck):",
        "",
        "```bash",
        "pinnacle run f_power200.i --device cuda:3 \\",
        "    --set executioner.restart_file='\"../../../../results/lpbf/in718/window/f_power200/checkpoint.pkl\"'",
        "```",
        "",
        "The keyhole decks return to a kept state with half the step when a field is",
        "non-finite or beyond 20,000 K or 1,000 m/s (`recoveries` in the progress lines).",
        "",
        "## Reducing",
        "",
        "```bash",
        "pinnacle lpbf reduce ../../../../results/lpbf/in718/window/* --no-pool -o window_acceptance.csv",
        "```",
        "",
        "For a single track the depth is measured from the plate surface. PINNACLE records it",
        "since ADR 0065 (2026-12-04); for a record written before, give it:",
        "`pinnacle lpbf reduce <run> --surface <plate top in um>` (without it the 50 um of gas",
        "of a free-surface track were counted as depth).",
        "",
        "## What to read",
        "",
        "| test of the note | columns | passed when | result |",
        "|---|---|---|---|",
        "| 4.8 metal kept | `metal_ratio` (`state.metal_volume` over `state.deposited_metal`) | within 2 % of 1 | 1.002 to 1.019: pass |",
        "| 4.8 unmelted share | `defects.lack_of_fusion.unmelted_fraction` of `f_power200_dense` and `c_power200` | the two agree | 0 and 0: pass |",
        "| 4.2 amount of lack of fusion | `defects.lack_of_fusion.enclosed_fraction` of `f_watring_bc1`, `f_liu_s1`, `f_sharma_19` | within a factor of 2 of 6.62 %, 3.46 %, 3.0 % | 0.056 %, 0, 0 enclosed (0.083, 0.187, 0.207 % as reported then): fail |",
        "| 4.9 stability | `progress.recoveries`, the run ends | the three keyhole decks finish | 0, 1, 1 recoveries: pass |",
        "| 4.5 keyhole porosity | `pores.pocket_porosity` with `defects.pool_reaches_mesh_bottom` false | within a factor of 2 of 7.1 %, 5.2 %, 2.3 % (100 - density) | not testable: the pools reached the bottom of the 400 um plate and all nine pockets lay there |",
        "",
        "- The metal ratio reads above 1 when the liquid cannot follow the compaction of the",
        "  powder; see PINNACLE ADR 0061.",
        "- `enclosed_fraction`, `pool_reaches_mesh_bottom`, `pockets_at_boundary` and",
        "  `metal_ratio` exist since PINNACLE ADR 0065. The runs of run set H200-B were made",
        "  before it; its enclosed count was made by hand from `process_state.npz`.",
        "- The keyhole test is repeated with the decks of `../window_next/` (plate sized to the",
        "  pool).",
    ]
    (OUT / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
