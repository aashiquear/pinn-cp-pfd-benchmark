# Reproduce: twin studies (A and B)

Commands that rebuild the results of `docs/18_twin_material_point_check.md`,
`docs/19_twin_boundary_fracture_check.md`, `docs/20_twin_phase_field_check.md`,
`docs/21_twin_damage_check.md`, `docs/22_twin_submodel_check.md`,
`docs/24_twin_slip_check.md`, `docs/26_weak_band_width_check.md`,
`docs/27_twin_plate_refined_during_the_run.md`, `docs/28_twin_three_grains_check.md`,
`docs/29_twin_class_v_against_class_p.md`,
`docs/30_twin_boundary_network_routes_check.md` and
`docs/31_weak_band_crack_propagation_check.md`, and with them the two reports
`docs/reports/twin_boundary_pinnacle_benchmark_report.md` (Part VI) and
`docs/reports/twin_fracture_pinnacle_benchmark_report.md` (Part VII). The plate runs of
`docs/23_global_local_plate_check.md` (Part VII, section 7) are in
`docs/workflow_global_local_plate.md`, those of
`docs/25_dynamic_refinement_plate_check.md` (Part VII, section 8) in
`docs/workflow_dynamic_refinement_plate.md` and `docs/reproduce_al2219_plate.md`.

Run from the study root with PINNACLE branch `feat/twin-boundary-fracture` at 44b5a40 or
later, installed with PyTorch (the A3 decks use the consistent tangent); sections 10 to
13 need b2c01bf (cases C1c, C1d) and ab1213d (cases B7c, A12) or later, and name their
revision. Earlier
revisions run the earlier cases with the same numbers (case A3: b91fd9b or later; B1:
29e244e; A2 and A4: 4d9df0f; B7a: cdc25f7; C1a: 0158554; C1b: 3f48ba3), but without the
mean stress and strain columns of the step history, so the figures of A4 and B7a then
have no stress-strain curve and `scripts/twin_slip_check.py` refuses the B7a result.
Units are mm, MPa, s in case A3, µm, MPa in case B1, dimensionless in cases A1 and A2 and
µm, MPa, s in cases A4, B7a, B7b and C1a. Solver output is written under `results/twin/`
and is not shipped; the figures under `figures/twin/` are. The runs are the rows
`twin-A3-mg`, `twin-B1-mg`, `twin-A2-A4`, `twin-A4-nucleation`, `twin-B7a`, `twin-C1a`,
`twin-C1b`, `twin-A1`, `twin-B7b`, `twin-B2-band-width`, `twin-C1c`, `twin-C1d`,
`twin-B7c`, `twin-A12`, `twin-A1-network`, `twin-B2-propagation` of `docs/run_ledger.md`; rows `twin-verify-804574a` and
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

## 10. Cases C1c and C1d, the lamella plate refined during the run (`docs/27`)

    python3 scripts/twin_dynamic_refinement_check.py --source B7a --threads 4    # C1c
    python3 scripts/twin_dynamic_refinement_check.py --source B7b --threads 4    # C1d

Needs PINNACLE at b2c01bf or later (Phase 61). Each command writes three decks derived
from its source deck to `results/twin/` (`<case>_coarse.i`, `<case>_dynamic.i` with the
executioner wrapped in `dynamic_refinement`, `<case>_reference.i` with 120 × 180
elements) and runs them one after the other with `pinnacle run` (C1c: 39 s, 509 s,
1,558 s on the compute host with 4 threads). Output: `results/twin/<case>_summary.csv`,
`results/twin/<case>_wall.json`, `figures/twin/<case>_dynamic_refinement.png` (damage at
0.7 s and at the last time the three runs share, stress-strain curves, largest damage
and number of elements against time) and `.gif` (the refined run with the mesh of the
time). `--only coarse|dynamic|reference` runs one of them; `--tag NAME --threshold T
--layers N` adds a refined run with other values; `--no-run` evaluates existing results.
On the compute host the wrapper `run_twin_dyn.sh` puts the source tree of b2c01bf
(`~/projects/pinnacle_twin61b`) on the path.

## 11. Case B7c, three grains (`docs/28`)

    python3 scripts/twin_polycrystal_check.py

Needs PINNACLE at ab1213d or later (Phase 62). Runs
`decks/twin/B7c_mg_three_grains_twin_slip_damage.i` with the lattices of
`decks/twin/B7c_grains.csv` (356 s on the compute host with 4 threads, NumPy). Output:
`results/twin/B7c_summary.csv`, `figures/twin/B7c_mg_three_grains_twin_slip_damage.png`
(twin order parameter, damage at the largest stress and at the end, accumulated slip,
stress-strain curve) and `..._evolution.gif`. `--no-run` evaluates existing results; the
wall time is then read from `results/twin/B7c_wall.json`. On the compute host the deck
was run with the wrapper `run_twin62.sh` (source tree of ab1213d,
`~/projects/pinnacle_twin62`).

## 12. Case A12, class V against class P (`docs/29`)

    python3 scripts/twin_a12_check.py

Needs PyTorch (the class V decks use the consistent tangent). Runs, one after the other
on one machine, `decks/twin/A12_mg_c_tension_class_v.i` (8 s),
`decks/twin/A12_mg_c_tension_class_v_plate.i` (400 s),
`decks/twin/A4_mg_twin_lamella_thickening.i` (141 s) and
`decks/twin/A4_mg_twin_nucleation_at_boundary.i` (203 s); times of the workstation with
two threads. The two A4 decks are those of §3 and overwrite their result folders with
the same numbers. Output: `results/twin/A12_summary.csv`, `results/twin/A12_wall.json`
and `figures/twin/A12_class_v_against_class_p.png`. `--no-run` evaluates existing
results.

## 13. Case A1 on the network routes (`docs/30`)

    python3 scripts/twin_boundary_rest_network_check.py

Needs PyTorch. Runs `decks/twin/A1_twin_boundary_at_rest_pinn.i` and
`decks/twin/A1_twin_boundary_at_rest_pinn_fem.i`, each for the seeds 0, 1 and 2 of the
network (seed 0 is the deck; the others are copies in `results/twin/A1_network/`), 7 to
10 s per run on the workstation with two threads. Output:
`results/twin/A1_network_summary.csv`, `results/twin/A1_network_wall.json` and
`figures/twin/A1_twin_boundary_at_rest_network.png`. `--no-run` evaluates existing
results.

## 14. Case B2, a crack that runs along the band (`docs/31`)

    python3 scripts/twin_b2_propagation_check.py --only band_2.50 bulk_2.50    # first: 3 and 8 min
    python3 scripts/twin_b2_propagation_check.py

Needs PINNACLE at b2c01bf or later (the coupled block solve with damage; run at 76984c2).
The script writes one copy of `decks/twin/B2_weak_band_crack_propagation.i` per run to
`results/twin/B2_propagation/<run>/deck.i` (with and without the band on elements of
2.5, 1.25, 0.83 and 0.42 µm at the crack, one run with a quarter of the viscosity, one
started at a lower load) and runs them one after the other with two threads. Wall times
as run (workstation, two to four runs side by side): 175 s and 505 s on 2.5 µm, 2,851 s
and 1,214 s on 1.25 µm, 1,684 s and 1,626 s on 0.83 µm (bulk, band); the two runs on
0.42 µm were made on the compute host with four threads (3,111 s and 3,604 s). A run
writes its fields when it ends; a run that is stopped leaves nothing. Output:
`results/twin/B2_propagation_summary.csv` (per run: G at the start of growth, G for a
tip at rest, surface energy behind and ahead of the tip),
`results/twin/B2_propagation_ratios.csv` (band over bulk per element size and at zero
size), `results/twin/B2_propagation_wall.json`,
`figures/twin/B2_weak_band_crack_propagation.png` and `.gif`. `--no-run` evaluates
existing results; `--only NAME ...` runs the named runs and evaluates all that exist.

## 15. Cases A2b and A12b, a threshold of boundary motion (`docs/33`)

    python3 scripts/twin_threshold_check.py        # A2b: seven held-load runs and the cycle, about 4 min
    python3 scripts/twin_a12_check.py              # case A12, if its results are not there (about 13 min)
    python3 scripts/twin_a12b_check.py             # A12b: the lamella plate with the threshold, about 7 min

Needs PINNACLE at f8bc34f or later (Phase 65: kernel `ac_dissipation_threshold`).
`twin_threshold_check.py` runs `decks/twin/A2b_twin_boundary_threshold_strip.i`, writes
six variants of it to `results/twin/A2b_*.i` (other `rate_scale`, other top displacement,
the kernel taken out) and runs them, then runs
`decks/twin/A2b_twin_boundary_threshold_cycle.i`; two threads. It reads the field series
of every run (`fields_step*.vtk`) and writes `results/twin/A2b_summary.csv`,
`results/twin/A2b_cycle.csv`, `results/twin/A2b_wall.json` and
`figures/twin/A2b_twin_boundary_threshold.png`. `twin_a12b_check.py` runs
`decks/twin/A12b_mg_twin_lamella_threshold.i` and compares it with the class V run and
the seeded lamella of case A12: `results/twin/A12b_summary.csv`,
`figures/twin/A12b_class_p_threshold.png`. Both scripts take `--no-run`.

## 16. Case C1e, the fine mesh taken back during the run (`docs/32`)

    python3 scripts/twin_dynamic_refinement_check.py --source B7a --threads 4    # case C1c, if not there
    python3 scripts/twin_dynamic_refinement_check.py --source B7a --tag coarsen \
        --coarsen-threshold 0.03 --coarsen-after 3 --coarsen-min-fraction 0.02 \
        --coarsen-hold d 0.3 --threads 4

Needs PINNACLE at ff58a52 or later (Phase 64). The second command writes
`results/twin/C1c_dynamic_coarsen.i` (the refined deck of case C1c with the five
`coarsen_*` keys), runs it and compares it with the three runs of case C1c, which must be
in `results/twin/`. Output: `results/twin/C1c_coarsen_summary.csv`,
`results/twin/C1c_dynamic_coarsen/dynamic_refinement.csv` (one row per mesh with the
elements divided and joined), `figures/twin/C1c_dynamic_coarsen_refinement.png` and
`.gif`. About 20 to 25 minutes on four threads of the workstation. `--no-run` evaluates
existing results.

## 17. Piece Q, the lamella plate on second-order cells (`docs/35`)

    python3 scripts/twin_dynamic_refinement_check.py --source B7a --threads 4    # case C1c, if not there
    python3 scripts/twin_second_order_check.py --threads 4

Needs PINNACLE at f8bc34f or later (Phase 66). The second command writes
`results/twin/C1c_second_order.i` (the coarse deck of case C1c with
`[Mesh] second_order = true`), runs it (about 12 minutes on four threads of the
workstation) and compares it with the three runs of case C1c at the nodes the meshes
share. Output: `results/twin/C1c_second_order_summary.csv`,
`figures/twin/C1c_second_order.png` and `.gif`. `--no-run` evaluates existing results.
The strip values of `docs/35`, Table 1, are those of the PINNACLE example decks
`twin_boundary_shear_strip_2d.i` and `twin_boundary_shear_strip_2d_second_order.i` with
their `divisions` changed.

## 18. Case A7, extruded Mg-4Al in compression and unloading (`docs/34`)

    python3 scripts/twin_a7_check.py                                 # prepare, run, evaluate: 512 elements
    python3 scripts/twin_a7_check.py --voxels 72 --cells 4           # one eighth of the microstructure, 64 elements
    python3 scripts/twin_a7_check.py --voxels 72 --cells 8           # the same part on 512 elements

Needs PINNACLE at 4e002ab or later (Phase 67; before it the run stands still at the first
twins that shrink) and the data set of (yaghoobi 2022 detwinning) in
`~/projects/deformation-twinning-and-detwinning-in-extruded-mg-4al` (`--dataset PATH`
for another place; the data set is not in this repository). Set `OMP_NUM_THREADS=2`.
The stage `prepare` checks the slip and twin systems of the source against the PINNACLE
tables, writes the lattice of every element (`results/twin/A7/orientations_<tag>.csv`),
the texture record and the measured curve as used; `run` calls `pinnacle run` on
`decks/twin/A7_mg4al_compression_unloading.i` (a copy with other divisions for a
variant); `evaluate` writes `results/twin/A7_summary.csv` (variants
`A7_summary_<tag>.csv`) and `figures/twin/A7_mg4al_compression_unloading.png`. The first
command takes about 21 minutes on two threads of the workstation, the second about
2 minutes.

## 19. Case B10, first part: the crack of case B2 on a cohesive interface (`docs/36`)

    python3 scripts/twin_b10_cohesive_check.py            # five runs, evaluation, figure
    python3 scripts/twin_b10_cohesive_check.py --no-run   # evaluate what is on disk

Needs PINNACLE at 5f3bafa or later (Phase 69, ADR 0085: `[Mesh] split_boxes`, BC `cohesive_interface`).
The script writes one copy of `decks/twin/B10_cohesive_interface_crack_propagation.i`
per case into `results/twin/B10_cohesive/<case>/` (element size at the interface, half
the relaxation time, strength 60 MPa) and runs them one after another: 46 to 259 s each
on two threads of the workstation. `--only <case> ...` runs a part. Output:
`results/twin/B10_cohesive_summary.csv`, `results/twin/B10_cohesive_wall.json`,
`figures/twin/B10_cohesive_interface_crack_propagation.png` and `.gif`. The last panel
of the figure reads `results/twin/B2_propagation_summary.csv` (§14); without it the
band of case B2 is left out.

## 20. Case A7 with the hardening law of the source, and its mesh series (`docs/37`)

    python3 scripts/twin_a7_check.py --law source                          # 8³ elements: prepare, run, evaluate
    python3 scripts/twin_a7_check.py --law source --voxels 72 --cells 4    # one eighth, 64 elements
    python3 scripts/twin_a7_check.py --law source --cells 12 --stages prepare deck   # deck and lattices for the host
    python3 scripts/twin_a7_check.py --law source --cells 12 --formation-barrier --stages prepare deck
    python3 scripts/twin_a7_check.py --stages series                       # table and figure of all runs on disk

Needs PINNACLE at 05f09c3 or later (Phase 70: `hardening_law = saturation`,
`pyramidal_ca2`) and the data set as in §18. The deck is
`decks/twin/A7_mg4al_source_law.i`; a variant is a copy with other divisions and its own
orientation file in `results/twin/A7/`. 64 and 512 elements were run on the workstation
(94 s and 801 s on two threads).

The meshes of 12³, 16³ and 24³ elements were run on the compute host with a copy of the
PINNACLE source of Phase 70 (`~/projects/pinnacle_twin70`: the folders `src` and `schemas` of the tree that became 05f09c3)
and the wrapper `run_twin70.sh` in the copy of this repository there:

    rsync -a results/twin/A7/A7_mg4al_source_law_n12.i results/twin/A7/orientations_n12.csv \
          rocm-server:projects/pinn-cp-pfd-benchmark/results/twin/A7/
    ssh rocm-server 'cd ~/projects/pinn-cp-pfd-benchmark && nohup setsid ./run_twin70.sh A7_mg4al_source_law_n12.i 8 < /dev/null > /dev/null 2>&1 &'
    rsync -a --exclude "*.pkl" rocm-server:projects/pinn-cp-pfd-benchmark/results/twin/A7_mg4al_source_law_n12/ \
          results/twin/A7_mg4al_source_law_n12/

The wrapper writes the log and a file `<deck>.exit` (exit code and seconds) to `logs/` on
the host; the seconds go by hand into `results/twin/A7/wall.json` under the key
`n12_source` (`n16_source`, `n24_source`, `n12_barrier_source`), from which the stage
`series` reads them. Never copy with `--delete`. Wall times on the host: 1,230 s (12³),
3,141 s (16³), 19,423 s (24³), eight threads. The stage `series` writes
`results/twin/A7/series_source_law.csv` and `figures/twin/A7_mg4al_source_law_series.png`.

## 21. Case B7d, a notched Mg crystal with a twin pair and a crack (`docs/38`)

    python3 scripts/twin_b7d_check.py --stages deck --case 5 --h 2     # results/twin/B7/B7d_c5_h2_s4_e16_nh.i
    python3 scripts/twin_b7d_check.py --stages deck --case 1 --h 2
    python3 scripts/twin_b7d_check.py --stages deck --case 5 --h 4     # the 4 um mesh of the seeds
    python3 scripts/twin_b7d_check.py --stages deck --case 1 --h 4
    (cd results/twin/B7 && OMP_NUM_THREADS=8 pinnacle run B7d_c5_h2_s4_e16_nh.i)
    python3 scripts/twin_b7d_check.py --stages evaluate --names c5_h2_s4_e16_nh c1_h2_s4_e16_nh
    python3 scripts/twin_b7d_check.py --stages compare  --names c5_h4_s4_e16_nh c5_h2_s4_e16_nh

Needs PINNACLE at 5ee59a4 or later (Phase 72: `tangent_continuation` of
`pfd_degradation`, `irreversible` of `pfd_driving_force`). The deck
`decks/twin/B7d_mg_notched_crystal_twin_pair_crack.i` is case 5 on 2 µm; the stage `deck`
writes a copy for a case (`--case 1|5`), an element size (`--h`), a slope of the
degradation (`--damage-seed`, default 1e-4), a twin source (`--twin-seed`, default 1e-16)
and with the history field (`--history`; the deck has none). A run is named
`c<case>_h<size>_s<-log10 slope>_e<-log10 source>`, with `_nh` for no history field.
The stage `evaluate` writes `results/twin/B7d_<name>_summary.csv`,
`figures/twin/B7d_<name>.png` and `.gif`.

The runs of `docs/38` were made on the compute host with a copy of the PINNACLE source
of the working tree of 2026-12-16 (`~/projects/pinnacle_twin72`: `src` and `schemas`)
and the wrapper `run_twin72.sh B7 <deck> <threads>` (as §20), and copied back with
`rsync -a`. Frames and `solver_history.csv` of a `pf_fem_transient` run are written at
its end; `progress.jsonl` is written during the run (the seed tables of `docs/38` §4 use
its columns `integral.eta` and `integral.d`). Wall times on eight threads: case 5, 655 s (4 µm) and 5,013 s (2 µm); case 1, 834 s
(4 µm) and 17,218 s (2 µm).

The runs of 2026-12-15 before the continued degradation (the three seed runs that were
stopped, the checkpoint run `B7d_diag_base` and its restarts `B7d_diag_a` to `_e`) were
made with decks that are not kept as files in the repository; their settings are in
`docs/38` §3 and §4 and in the ledger.

## 22. Case A6, a CrMnFeCoNi single crystal in tension (`docs/39`)

    PYTHONPATH=<pinnacle>/src python3 scripts/twin_a6_check.py --stages fit     # k1, q_lat, q_forest; seconds
    mkdir -p results/twin/A6
    sed 's#../../results/twin/A6_crmnfeconi_123_tension_77K#../A6_free_77K#' \
        decks/twin/A6_crmnfeconi_123_tension_77K.i > results/twin/A6/A6_free_77K.i
    sed -e 's#../A6_free_77K#../A6_free_RT#' -e 's#tau_c0          = 110.0 #tau_c0          = 42.0  #' \
        -e 's#= 9500.0#= 12000.0#' -e 's#n_steps            = 190 #n_steps            = 240 #' \
        -e 's#control_displacement = 4.75#control_displacement = 6.0 #' \
        results/twin/A6/A6_free_77K.i > results/twin/A6/A6_free_RT.i
    sed -e 's#../A6_free_77K#../A6_free_77K_fine#' -e "s#divisions = '4 2 2'#divisions = '8 4 4'#" \
        results/twin/A6/A6_free_77K.i > results/twin/A6/A6_free_77K_fine.i
    sed -e 's#../A6_free_77K#../A6_free_77K_q2#' -e "s#divisions = '4 2 2'#divisions = '4 2 2'\n  second_order = true#" \
        results/twin/A6/A6_free_77K.i > results/twin/A6/A6_free_77K_q2.i
    (cd results/twin/A6 && OMP_NUM_THREADS=4 pinnacle run A6_free_77K.i)       # and the three others
    PYTHONPATH=<pinnacle>/src python3 scripts/twin_a6_check.py --stages evaluate mesh

Needs PINNACLE at 5ee59a4 or later (Phase 73: `q_forest`; Phase 74:
`control_side_sets`, `control_displacement`). The room-temperature deck differs in the
slip resistance (42 MPa) and the elongation (120 %: `t_end = 12000.0` in the function and
in the executioner, 240 steps, `control_displacement = 6.0`). The stage `fit` writes
`results/twin/A6/fit.json`; the deck holds its three numbers rounded. The stage
`evaluate` writes `results/twin/A6_free_<tag>_summary.csv` and
`figures/twin/A6_crmnfeconi_123_tension.png`; it draws the runs with held end faces
(`A6_forest_77K`, `A6_forest_RT`, `A6_q2_check`, `A6_held_q2_full`) where their folders
exist. Wall times on the workstation, three threads a run, the four runs side by side:
414 s (77 K), 607 s (room temperature), 944 s (second-order elements), 1,441 s
(8 × 4 × 4 elements).

The runs with held end faces of `docs/39` §4 are copies of an earlier state of the deck
(bar of 2 × 2 × 20 mm³, Dirichlet conditions on both end faces, `reaction_node_set =
xmax`; hardening numbers of the first fit, `k1 = 0.00535`, `q_lat = 4.22`, `q_forest =
20.6`, or no storage with `q_lat = 1.4`), kept in `results/twin/A6/` (`A6_long_k0.i`,
`A6_fine_k0.i`, `A6_forest_77K.i`, `A6_forest_RT.i`, `A6_q2_check.i`, `A6_held_q2.i`,
`A6_held_q2_full.i`), not in the repository. They were run on the workstation
(`A6_long_*`) and on the compute host (wrappers `run_twin70.sh` and `run_twin72.sh`).
The four runs with free end faces and the numbers of the first fit are kept beside
them as `A6_free_*_fit1`.

## 23. Case A4c, one twin from a nucleus in a compressed Mg crystal (`docs/40`)

    mkdir -p results/twin/A4c
    sed 's#../../results/twin/A4c_mg_seeded_twin_compression#../A4c_mg_seeded_twin_compression#' \
        decks/twin/A4c_mg_seeded_twin_compression.i > results/twin/A4c/A4c_mg_seeded_twin_compression.i
    sed -e 's#../A4c_mg_seeded_twin_compression#../A4c_mobility_2#' -e 's#= 0.1525#= 0.305#' \
        results/twin/A4c/A4c_mg_seeded_twin_compression.i > results/twin/A4c/A4c_mobility_2.i
    (cd results/twin/A4c && OMP_NUM_THREADS=5 pinnacle run A4c_mg_seeded_twin_compression.i)
    (cd results/twin/A4c && OMP_NUM_THREADS=5 pinnacle run A4c_mobility_2.i)
    python3 scripts/twin_a4c_check.py          # summary, figure, animation of the runs on disk

Needs PINNACLE at 5332ae7 or later (Phase 71: `gradient_normal`,
`gradient_coefficient_normal` of `ac_interface`). The second deck is the second reading
of the source's mobility (three `mobility` keys: 0.1525 becomes 0.305). `pinnacle run`
resolves `output_dir` against the working directory, hence the copies in
`results/twin/A4c/`. The runs of `docs/40` were made on the compute host with the copy of
the PINNACLE source of Phase 71 (`~/projects/pinnacle_twin71`) and the wrapper
`run_twin71.sh A4c <deck> 5` (as §20), 3,250 s and 3,021 s on five threads, and copied
back with `rsync -a --exclude "*.pkl"`. The script reads
`results/twin/A4c_mg_seeded_twin_compression`, `A4c_mobility_2` and, if present,
`A4c_first_square_plate`, and writes `results/twin/<run>_summary.csv`, `_series.csv`,
`figures/twin/A4c_mg_seeded_twin_compression.png` and `.gif`.

The first run (gray curve of the figure) was made with an earlier state of the deck that
is not kept as a file; its configuration is in `summary.json` of the result folder
`A4c_first_square_plate` (key `config`): `domain = '0 0 40 40'`, `divisions = '50 50'`, the
nucleus as the initial field `0.5*(1-tanh((r-1.6)/0.8))` around the center, held on the
node set of the box `18.9 18.9 21.1 21.1`, shortening `0.04*t`, `end_time = 12.0`. Its
result folder is needed only for item 4 of `docs/40` §3.
