# Reproduce: twin studies (A and B)

Commands that rebuild the results of `docs/18_twin_material_point_check.md`,
`docs/19_twin_boundary_fracture_check.md`, `docs/20_twin_phase_field_check.md`,
`docs/21_twin_damage_check.md`, `docs/22_twin_submodel_check.md`,
`docs/24_twin_slip_check.md` and `docs/26_weak_band_width_check.md`, and with them the
two reports
`docs/reports/twin_boundary_pinnacle_benchmark_report.md` (Part VI) and
`docs/reports/twin_fracture_pinnacle_benchmark_report.md` (Part VII). The plate runs of
`docs/23_global_local_plate_check.md` (Part VII, section 7) are in
`docs/workflow_global_local_plate.md`, those of
`docs/25_dynamic_refinement_plate_check.md` (Part VII, section 8) in
`docs/workflow_dynamic_refinement_plate.md` and `docs/reproduce_al2219_plate.md`.

Run from the study root with PINNACLE branch `feat/twin-boundary-fracture` at 44b5a40 or
later, installed with PyTorch (the A3 decks use the consistent tangent). Earlier
revisions run the earlier cases with the same numbers (case A3: b91fd9b or later; B1:
29e244e; A2 and A4: 4d9df0f; B7a: cdc25f7; C1a: 0158554; C1b: 3f48ba3), but without the
mean stress and strain columns of the step history, so the figures of A4 and B7a then
have no stress-strain curve and `scripts/twin_slip_check.py` refuses the B7a result.
Units are mm, MPa, s in case A3, µm, MPa in case B1, dimensionless in cases A1 and A2 and
µm, MPa, s in cases A4, B7a, B7b and C1a. Solver output is written under `results/twin/`
and is not shipped; the figures under `figures/twin/` are. The runs are the rows
`twin-A3-mg`, `twin-B1-mg`, `twin-A2-A4`, `twin-A4-nucleation`, `twin-B7a`, `twin-C1a`,
`twin-C1b`, `twin-A1`, `twin-B7b`, `twin-B2-band-width` of `docs/run_ledger.md`; rows `twin-verify-804574a` and
`twin-rerun-44b5a40` are their reruns on the compute host. Wall times below are those of
the compute host (one process, four threads); the cloud container, where the first runs
were made, took 1.4 to 1.8 times as long.

On a machine where PINNACLE is not installed but a copy of the source tree exists (the
compute host: `~/projects/pinnacle_twin59`, a `git archive` of 44b5a40), put it on the
path instead: `export PYTHONPATH=<tree>/src` with the environment that holds PINNACLE's
dependencies active. `run_twin59.sh` on the host is that wrapper.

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

## 7. Case A1, twin boundary at rest (`docs/24` §2)

    python3 scripts/twin_boundary_rest_check.py

Runs `decks/twin/A1_twin_boundary_at_rest.i` (3 s, NumPy), reads `solver_history.csv` and
`fields.vtk`, writes `results/twin/A1_summary.csv` (PINNACLE against the closed form of the
boundary) and `figures/twin/A1_twin_boundary_at_rest.png`. `--no-run` evaluates existing
results.

## 8. Case B7b, twin field with damage and slip (`docs/24` §3)

    python3 scripts/twin_damage_check.py          # case B7a and its control, 39 s and 37 s
    python3 scripts/twin_slip_check.py --reuse-b7a

The second command runs `decks/twin/B7b_mg_twin_lamella_slip_damage.i` (72 s, NumPy) and
compares it with the B7a result of the first; without `--reuse-b7a` it runs B7a as well.
Both decks write a field series (`snapshots_every = 2`: `fields_step*.vtk` with a `.pvd`
index). Output: `results/twin/B7b_summary.csv`,
`figures/twin/B7b_mg_twin_lamella_slip_damage.png` (twin field, accumulated slip, damage
with and without slip, stress-strain curves),
`figures/twin/B7b_mg_twin_lamella_slip_damage_evolution.png` (damage where its largest
value first passes 0.5 and at the end) and `..._evolution.gif` (animation of both runs).
`--no-run` evaluates existing results.

## 9. Case B2, apparent fracture energy of a weak band (`docs/26`)

    python3 scripts/twin_b2_check.py --one     # the base deck alone, 1 s
    python3 scripts/twin_b2_check.py           # the series: 48 runs, 94 s in all

Runs copies of `decks/twin/B2_weak_band_width.i` (written to
`results/twin/B2_weak_band_width/<profile>_w<width/l0>_r<multiplier>_<mesh>/deck.i`), one
per width, profile, multiplier and mesh; integrates the surface energy of each damage
profile and compares it with the closed form of the sharp band and with a finite-volume
solution written in the script. Output: `results/twin/B2_summary.csv`,
`results/twin/B2_multiplier.csv` (the multiplier to write for a wanted apparent ratio) and
`figures/twin/B2_weak_band_width.png`. `--no-run` evaluates existing results (the wall
times of the summary are then empty). NumPy, workstation; row `twin-B2-band-width` of the
ledger.
