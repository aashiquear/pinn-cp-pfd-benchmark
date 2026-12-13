# Reproduce: twin studies (A and B)

Commands that rebuild the results of `docs/18_twin_material_point_check.md`,
`docs/19_twin_boundary_fracture_check.md`, `docs/20_twin_phase_field_check.md`, `docs/21_twin_damage_check.md` and `docs/22_twin_submodel_check.md`. Run from the study root with PINNACLE branch
`feat/twin-boundary-fracture` (case A3: b91fd9b or later; case B1: 29e244e or later; cases A2 and A4: 4d9df0f or later; case B7a: cdc25f7 or later; case C1a: 0158554 or later; case C1b: 3f48ba3 or later),
installed with PyTorch (the A3 decks use the consistent tangent). Units are mm, MPa, s in
case A3, µm, MPa in case B1, dimensionless in case A2 and µm, MPa, s in cases A4, B7a and C1a. Solver output is
written under `results/twin/` and is not shipped; the figures under `figures/twin/` are. The
runs are the rows `twin-A3-mg`, `twin-B1-mg`, `twin-A2-A4`, `twin-A4-nucleation`, `twin-B7a`, `twin-C1a` and `twin-C1b` of `docs/run_ledger.md`.

## 1. Case A3, magnesium along the c axis (`docs/18`)

    python3 scripts/twin_a3_check.py

Runs `decks/twin/A3_mg_c_tension_cycle.i`, `A3_mg_c_compression.i` and
`A3_mg_c_tension_cycle_nucleation.i` with `pinnacle run` (about 40 s, 10 s and 40 s on one
CPU), writes `results/twin/A3_summary.csv` (PINNACLE against the closed form) and
`figures/twin/A3_mg_c_axis.png`. `--no-run` evaluates existing results.

The peak stress with small load steps (last row of the table in `docs/18` §3) is the same
deck with `n_steps = 32`, `t_end = 2.0` in `[Executioner]`.

## 2. Case B1, magnesium plate with a twin lamella (`docs/19`)

    python3 scripts/twin_b1_check.py

Runs `decks/twin/B1_mg_twin_lamella_plate.i` with `pinnacle run` (about 3 s on one CPU, NumPy),
reads `results/twin/B1_mg_twin_lamella_plate/fields.vtk`, writes `results/twin/B1_summary.csv`
(PINNACLE against the closed form) and `figures/twin/B1_mg_twin_lamella_plate.png`. `--no-run`
evaluates existing results.

## 3. Cases A2 and A4, twin phase field (`docs/20`)

    python3 scripts/twin_phase_field_check.py

Runs `decks/twin/A2_twin_boundary_shear_strip.i` (about 5 s),
`decks/twin/A4_mg_twin_lamella_thickening.i` (about 75 s) and
`decks/twin/A4_mg_twin_nucleation_at_boundary.i` (about 105 s) with `pinnacle run` on one CPU
(NumPy), reads `solver_history.csv` of each and `fields.vtk` of the last two, writes
`results/twin/A2_A4_summary.csv` (PINNACLE against the closed form and the lever rule) and
`figures/twin/A2_twin_boundary_shear_strip.png`, `figures/twin/A4_mg_twin_lamella_thickening.png`,
`figures/twin/A4_mg_twin_nucleation_at_boundary.png`.
`--no-run` evaluates existing results.

## 4. Case B7a, twin field with damage (`docs/21`)

    python3 scripts/twin_damage_check.py

Runs `decks/twin/B7a_mg_twin_lamella_damage.i` and a control with a uniform fracture energy
(the same deck with `Gc_interface_value = 1`, written to
`results/twin/B7a_control_uniform_gc.i`), about 60 s each with `pinnacle run` on one CPU
(NumPy). Reads `solver_history.csv` and `fields.vtk` of both, writes
`results/twin/B7a_summary.csv` and `figures/twin/B7a_mg_twin_lamella_damage.png`.
`--no-run` evaluates existing results.

## 5. Case C1a, one-way sub-model (`docs/22`)

    python3 scripts/twin_submodel_check.py

Writes two decks derived from `decks/twin/B7a_mg_twin_lamella_damage.i` to `results/twin/`
(`C1a_global.i`: 14 steps and a recorder of the displacement; `C1a_reference.i`: 120 × 180
elements, 14 steps) and runs, in this order, the global run (30 s), the patch
`decks/twin/C1a_mg_twin_lamella_patch.i` (104 s) and the reference (14 min) with
`pinnacle run` on 4 cores (NumPy). The patch reads
`results/twin/C1a_global/displacement_series.npz`. Writes `results/twin/C1a_summary.csv`
and `figures/twin/C1a_mg_twin_lamella_patch.png`. `--no-run` evaluates existing results.

## 6. Case C1b, two-way global-local iteration (`docs/22` §6)

    python3 scripts/twin_two_way_check.py

Needs the reference of §5 (`results/twin/C1a_reference/`). Writes `results/twin/C1b_global.i`
and `results/twin/C1b_patch.i` and runs the first with `pinnacle run`, which runs both decks
in every pass (2 passes, about 5 min on 4 cores). Writes `results/twin/C1b_summary.csv` and
`figures/twin/C1b_mg_twin_lamella_two_way.png`. `--no-run` evaluates existing results.
