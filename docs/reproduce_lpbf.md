# Reproducing Part V (laser powder bed fusion process chain)

Requirements: PINNACLE on branch `feat/multi-gpu-and-am-process` (0d7befe or later)
importable (`pip install -e`, or `PYTHONPATH=<pinnacle>/src`), Python 3.10+, NumPy, SciPy,
PyTorch for the GPU and mechanics runs, matplotlib for figures. Commands run from the
root of this repository. On an AMD GPU export `TORCH_BLAS_PREFER_HIPBLASLT=0` and
`TORCH_ROCM_AOTRITON_ENABLE_EXPERIMENTAL=1`.

## 1. Verification (PINNACLE)

```bash
cd <pinnacle>
pytest -q tests/unit/components/test_additive_thermal.py tests/unit/components/test_additive_grains.py \
          tests/unit/components/test_additive_thermomechanics.py tests/unit/framework/test_device_pool.py \
          tests/integration/fem/test_additive_process.py
pinnacle run examples/fem/additive_process/melting_front_stefan_1d.i      # and the other decks there
```

## 2. Single tracks (case K1)

```bash
# targets from the NIST workbook (path in the study deck; record mds2-2718)
python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/k1_study_h10.i targets
# decks, runs (GPU: 23 s per case at 10 um), table, figure
python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/k1_study_h10.i decks
python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/k1_study_h10.i run
python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/k1_study_h10.i collect
python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/k1_study_h10.i figure
python3 scripts/lpbf_figures.py track results/lpbf/in718/k1/h10/case0/process_state.npz 139.7 136.3 figures/lpbf/k1_case0_section_h10.png
# the starting source and the fit step that led to the calibrated deck
python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/k1_study_h10_start.i decks
python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/k1_study_h10_start.i run
python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/k1_study_h10_start.i fit
```

A single generated deck runs alone: `pinnacle run decks/lpbf/in718/k1/cases/h10/case0.i`.
For a CPU run set `backend = numpy` and `use_gpu = false` in the study deck (141 s per
case at 10 um on eight threads). Standalone decks at 5 um: `k1_study_h5.i`.

## 3. Build column (case K2)

```bash
python3 scripts/lpbf_column.py decks/lpbf/in718/k2/k2_column_h10.i run       # four layers, 10 um
python3 scripts/lpbf_column.py decks/lpbf/in718/k2/k2_column_h10.i grains
python3 scripts/lpbf_column.py decks/lpbf/in718/k2/k2_column_h10.i figure
# one-layer checks with another selection exponent
python3 scripts/lpbf_column.py decks/lpbf/in718/k2/k2_column_h10.i run utilities.scan.layers=1 \
        executioner.end_time=5.6e-3 kernels.grains.selection_exponent=1.0 \
        global.output_dir=../../../../results/lpbf/in718/k2/layer1_sel1.0
```

Standalone decks of the full measured column: `k2_column_full_h5.i` (2.97 million
elements, float64, about 80 GB, 162,000 steps) and `k2_column_full_h2p5.i` (23.8 million
elements, float32). Add `devices = 'cuda:0 cuda:1 ...'` to `[Global]` to split the element
loop over several GPUs. They have not been run for this report.

## 4. 316L single track

```bash
cd decks/lpbf/ss316l && pinnacle run track_thermal_h8.i && cd ../../..      # 138 s on a CPU
python3 scripts/lpbf_orientations.py decks/lpbf/ss316l/grains_seed1.csv 200e-6 160e-6 108e-6 16e-6 1
python3 scripts/lpbf_mechanics.py decks/lpbf/ss316l/track_mechanics_h8.i run   # scan, cooling, wall release, relaxation
python3 scripts/lpbf_figures.py stress results/lpbf/ss316l/mechanics_h8 \
        results/lpbf/ss316l/thermal_h8/process_state.npz figures/lpbf/ss316l_stress_h8.png
```

The mechanics deck has two stages in one run: 178 steps with the side walls fixed, then
the walls x = 200 um and y = 160 um are released (`release_time` on the two boundary
conditions) and 22 relaxation steps follow. `history.csv` holds the mean stress of every
step; the stress field written is the one after the relaxation.

The 4 um decks (`track_thermal_h4.i`, `track_mechanics_h4.i`) are the paper's fine mesh
and have not been run for this report.

## 5. Single tracks with melt-pool flow (case K1, section 6.5 of the report)

```bash
python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/k1_flow_study_h10.i decks     # 7 decks from k1_flow_template.i
python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/k1_flow_study_h10.i run       # 510 s each on the GPU host
python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/k1_flow_study_h10.i collect
python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/k1_flow_study_h10.i figure
# animation (GIF and PNG frame stack) of one track
python3 scripts/lpbf_animate.py track results/lpbf/in718/k1/flow_h10/case0 \
        figures/lpbf/animations/k1_flow_h10_case0.gif
# one case without the recoil pressure
python3 scripts/lpbf_run.py decks/lpbf/in718/k1/cases/flow_h10/case0.i \
        kernels.marangoni.recoil_coefficient=0.0 \
        global.output_dir=../../../../../../results/lpbf/in718/k1/flow_h10_norecoil/case0
```

Every case is run by `scripts/lpbf_run.py`, which keeps the field series of the deck's
`snapshots_every` in `fields.npz`. The verification decks of the flow kernels are PINNACLE
examples (`examples/fem/additive_process/lid_driven_cavity_2d.i`,
`heated_cavity_convection_2d.i`, `thermocapillary_layer_2d.i`).

## 6. Tensile case and calibration (case K3, section 6.6)

```bash
# targets from the raw NIST records
python3 scripts/lpbf_k3_targets.py "<ambench-data>/nist/DATA_AMB2025_02/raw tensile data" \
        data/lpbf/in718/k3_tensile_mean_curve.csv data/lpbf/in718/k3_tensile_summary.json
# grains of the cube (three seeds)
python3 scripts/lpbf_orientations.py decks/lpbf/in718/k3/grains_seed1.csv 120e-6 120e-6 120e-6 20e-6 1
# starting set, then the Gauss-Newton calibration (4 runs per iteration, in parallel)
python3 scripts/lpbf_k3.py run decks/lpbf/in718/k3/k3_cube_n6_start.i
python3 scripts/lpbf_k3.py calibrate decks/lpbf/in718/k3/k3_cube_n6_start.i \
        data/lpbf/in718/k3_tensile_mean_curve.csv 6
# calibrated set on three grain seeds, and the figure
for s in 1 2 3; do python3 scripts/lpbf_k3.py run decks/lpbf/in718/k3/k3_cube_n6_seed$s.i; done
python3 scripts/lpbf_k3.py figure data/lpbf/in718/k3_tensile_mean_curve.csv \
        figures/lpbf/k3_tensile_calibration.png "start=results/lpbf/in718/k3/start_n6" \
        "seed 1=results/lpbf/in718/k3/calibrated_n6_seed1"
# the chain: a cube of the simulated column
python3 scripts/lpbf_k3.py cube results/lpbf/in718/k2/column_h10 \
        decks/lpbf/in718/k3/grains_k2_column_seed1.csv 240e-6 240e-6 220e-6 120e-6
python3 scripts/lpbf_k3.py run decks/lpbf/in718/k3/k3_cube_k2structure_seed1.i
```

The decks `k3_cube_n6_seed<n>.i` hold the calibrated values; `cal_<i>_<name>.i` are the
decks of the calibration iterations.

## 7. Grain realizations and animations of the column (case K2)

```bash
for s in 2 3; do
  python3 scripts/lpbf_column.py decks/lpbf/in718/k2/k2_column_h10_seed$s.i run
  python3 scripts/lpbf_column.py decks/lpbf/in718/k2/k2_column_h10_seed$s.i grains
  python3 scripts/lpbf_column.py decks/lpbf/in718/k2/k2_column_h10_seed$s.i thermal
done
python3 scripts/lpbf_animate.py grains results/lpbf/in718/k2/column_h10 figures/lpbf/animations/k2_column_h10.gif
```

## 8. Heat-source depth from the keyhole number and defect indicators (sections 6.7, 6.8)

```bash
python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/k1_keyhole_study_h10_b.i decks      # then run, collect
python3 scripts/lpbf_defects.py law <gan supplementary data 1 .xlsx> data/lpbf/defects/gan2021_depth_law_check.json
python3 scripts/lpbf_defects.py tracks <k1 targets.csv> data/lpbf/defects/k1_keyhole_numbers.csv 0.35 0.50 0.7724
for h in 110 150 190 230; do python3 scripts/lpbf_run.py decks/lpbf/in718/defects/lof_hatch${h}_h10.i; done
python3 scripts/lpbf_defects.py column results/lpbf/in718/k2/column_h10 80e-6 80e-6 520e-6 520e-6 200e-6
```

The downloaded data sets and their sources: `data/lpbf/defects/raw/*/SOURCE.md` (the data
files themselves are not tracked).

## 9. Solidification-cracking indicators (section 6.10)

```bash
python3 scripts/lpbf_run.py decks/lpbf/in718/defects/cracking_hatch110_h10.i
python3 scripts/lpbf_defects.py cracking results/lpbf/in718/defects/cracking_hatch110_h10 \
    figures/lpbf/defects_cracking_hatch110.png data/lpbf/defects/cracking_hatch110_h10.csv linear scheil
```

## 10. EBSD cube, column stress, 316L seeds, column with flow (sections 6.6, 6.9, 7, 6.11)

```bash
python3 scripts/lpbf_k3.py decks/lpbf/in718/k3/k3_cube_ebsd_cube1.i run
python3 scripts/lpbf_mechanics.py decks/lpbf/in718/k4/k4_column_stress_h30.i run     # after cooldown, see the ledger row
python3 scripts/lpbf_mechanics.py decks/lpbf/ss316l/track_mechanics_h8_seed2.i run   # and _seed3
python3 scripts/lpbf_column.py decks/lpbf/in718/k2/k2_column_flow_h10.i run          # 13 h on the GPU host; then grains, thermal, figure
python3 scripts/lpbf_animate.py column results/lpbf/in718/k2/column_flow_h10 figures/lpbf/animations/k2_column_flow_h10 10
```

The exact argument lists of the stress runs are in their ledger rows (`lpbf-K4-*`,
`lpbf-K3-ebsd-cube1`, `lpbf-316L-*`).

## 11. Several GPUs: decomposed runs (section 8.2)

A deck runs cut into parts, one process and one GPU per part, when `rank_devices` is
given (in `[Global]` or as an override). Kept scripts:

```bash
# a single run against its cut run: times, differences per field, per-rank statistics
python3 scripts/lpbf_parts_check.py <deck.i> "cuda:0 cuda:1 cuda:2 cuda:3" [key=value ...]
# any thermal or flow deck on several cards
python3 scripts/lpbf_run.py <deck.i> global.rank_devices="cuda:0 cuda:1"
# the measurements of the report on a cloud node (prices and limits: the script header)
.venv-modal/bin/modal run scripts/modal_multigpu.py::cut --gpu A100 --steps 20,60
.venv-modal/bin/modal run scripts/modal_multigpu.py::chain
# run anything under a memory guard (stops the run before memory runs out)
python3 scripts/memory_guard.py <min available GB> <max seconds> <command ...>
```

## 12. The wide build column with flow on a multi-GPU machine

```bash
python3 scripts/lpbf_column_wide.py 10 8 5 4            # writes k2_column_flow_wide_h<size>.i
python3 scripts/gpu_free.py 60 4                        # cards with 60 GB free, at most four
python3 scripts/lpbf_column.py decks/lpbf/in718/k2/k2_column_flow_wide_h5.i run \
    global.rank_devices="cuda:1 cuda:4 cuda:6"          # the cards named by gpu_free.py
python3 scripts/lpbf_column.py decks/lpbf/in718/k2/k2_column_flow_wide_h5.i dwell   # all 0: every track started on solid
python3 scripts/lpbf_column.py decks/lpbf/in718/k2/k2_column_flow_wide_h5.i grains  # then thermal, figure
python3 scripts/lpbf_animate.py column results/lpbf/in718/k2/column_flow_wide_h5 figures/lpbf/animations/k2_column_flow_wide_h5 10
```

Memory per card and the number of steps are in the header of each deck. The result does
not depend on which cards, or how many, are named. Start with a short check
(`executioner.end_time=2e-5 global.output_dir=/tmp/check`) to see the memory per card in
`wall.json` (`ranks[*].device_peak_bytes`) before the long run.

## 13. Validation of the defect indicators, free surface, pores (sections 6.12 to 6.14)

```bash
# indicators against the published data sets (download as in data/lpbf/defects/raw/*/SOURCE.md)
PYTHONPATH=<pinnacle>/src python3 scripts/lpbf_defects_validate.py all

# the seven tracks with a free surface: absorptivity of the conduction fit, then refitted
for study in k1_free_surface_study_h10.i k1_free_surface_study_h10_b.i; do
  python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/$study decks
  python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/$study run
  python3 scripts/lpbf_k1.py decks/lpbf/in718/k1/$study collect
done
python3 scripts/lpbf_defects.py compare figures/lpbf/k1_free_surface_compare.png \
    "conduction, fitted depth=results/lpbf/in718/k1/h10/k1_cross_sections.csv" \
    "flow, flat surface=results/lpbf/in718/k1/flow_h10/k1_cross_sections.csv" \
    "free surface, absorptivity 0.77=results/lpbf/in718/k1/free_surface_h10/k1_cross_sections.csv" \
    "free surface, absorptivity 0.65=results/lpbf/in718/k1/free_surface_fit_h10/k1_cross_sections.csv"
for c in case0 case1.1 case1.2 case2.1 case2.2 case3.1 case3.2; do
  python3 scripts/lpbf_defects.py pockets results/lpbf/in718/k1/free_surface_h10/$c 350e-6 \
      data/lpbf/defects/free_surface_pockets_$c.json
  python3 scripts/lpbf_animate.py track results/lpbf/in718/k1/free_surface_h10/$c \
      figures/lpbf/animations/k1_free_surface_h10_$c.gif
done

# gas pores as tracers
python3 scripts/lpbf_run.py decks/lpbf/in718/defects/pores_flow_h10.i executioner.snapshots_every=400
python3 scripts/lpbf_defects.py pores results/lpbf/in718/defects/pores_flow_h10 \
    figures/lpbf/defects_pores_flow_h10.png 240e-6
```

## 14. Process-window study on eight H200 cards, run set H200-A (section 6.15)

The runs are those of `docs/notes/pinnacle_development_note_2026-12-02.md` (eight H200
cards, PINNACLE checkout with changelog entries to 2026-11-29, commit not recorded,
float64; table of run sets in report section 6.15); they are not rerun here. What this repository does with them:

```bash
python3 scripts/lpbf_window_study.py tables    # the tables of the note -> data/lpbf/in718/window/*.csv
python3 scripts/lpbf_window_study.py check     # against the NIST values and the text of the note
python3 scripts/lpbf_window_study.py figures   # figures/lpbf/window_*.png (Figures 24 to 27)
```

To repeat the runs, PINNACLE alone is enough (`master` at 4dfa958,
ADR 0064; `examples/applications/lpbf_process_window/README.md`). The decks of the note
are those of these commands at 10 um:

```bash
# a single track with a free surface (Table 31; add --plate-temperature 296.65 for the NIST tracks)
pinnacle lpbf deck track --power 285 --speed 960 --spot 77 -o track.i
# a conduction patch (section 6.15.3)
pinnacle lpbf deck patch --power 168 --speed 1475 --spot 77 --hatch 100 --layer 30 -o patch_c.i
# a free-surface patch with grains and pores (section 6.15.4); --packing 0.6 for the powder model
pinnacle lpbf deck patch --power 285 --speed 960 --spot 77 --hatch 110 --layer 40 \
    --model free_surface --grains 30 --pores --rotation 90 -o patch_f.i
pinnacle run track.i
pinnacle lpbf reduce out/track -o tracks.csv    # depth from the recorded plate surface (ADR 0065)
```

The acceptance runs of the note are decks of this repository: `decks/lpbf/in718/window/`
(twelve decks and a README with the commands, the columns to read and the outcome), from
`PYTHONPATH=<pinnacle>/src python3.11 scripts/lpbf_window_decks.py`. They were run on
the H200 machine as run set H200-B (next section), not here.

Runs made for section 6.15.6 (run ledger, rows `lpbf-window-*`): the PINNACLE examples
`lpbf_process_chain/06_layers_with_free_surface_3d.i` and `lpbf_process_window/0[1-3]_*.i`,
a float32 against float64 track, and NIST tracks 1.1 and 1.2 with
`--absorptivity-model cavity`.

## 15. Acceptance runs of the PINNACLE update (section 6.16)

The 56 runs are those of `docs/notes/pinnacle_development_note_2_2026-12-03.md` (eight
H200 cards, PINNACLE update of 2026-12-02); they are not rerun here.

```bash
python3 scripts/lpbf_window_acceptance.py tables    # tables of run set H200-B (note of 2026-12-03) -> data/lpbf/in718/window/acceptance_*.csv
python3 scripts/lpbf_window_acceptance.py check     # the numbers of its text recomputed from its tables
python3 scripts/lpbf_window_acceptance.py figures   # figures/lpbf/acceptance_*.png (Figures 28 to 31)
```

The decks of run set H200-B beyond the twelve of `decks/lpbf/in718/window/` come from
these commands (all with `--element 10`):

```bash
# the seven NIST tracks: constant 0.65, then the cavity model at a flat 0.30, 0.45, 0.55
pinnacle lpbf deck track --power 285 --speed 960 --spot 67 --plate-temperature 296.65 -o t0.i
pinnacle lpbf deck track --power 285 --speed 960 --spot 67 --plate-temperature 296.65 \
    --absorptivity-model cavity --absorptivity 0.45 -o t0_cavity045.i
# free-surface patches with grains and pores at a packing of 0.6
pinnacle lpbf deck patch --power 285 --speed 960 --spot 77 --hatch 110 --layer 40 --rotation 90 \
    --model free_surface --grains 30 --pores --packing 0.6 --plate-thickness 200 -o k_amb.i
# conduction patches with the layer reset
pinnacle lpbf deck patch --power 285 --speed 960 --spot 77 --hatch 110 --layer 40 --rotation 90 \
    --model conduction --grains 30 --layer-reset 353.15 --plate-thickness 200 -o r_rot90.i
```

`--plate-thickness 200` gives the plate of the runs of the note; without it the writer
sizes the plate to the pool (PINNACLE ADR 0065).

The layer-reset pair of section 6.16.6 was run for this report (run ledger
`lpbf-window-reset-pair`, GPU host, 2 x about 11 min):

```bash
cd decks/lpbf/in718/window_next
pinnacle run r_power200_noreset.i
pinnacle run r_power200_reset.i
cd ../../../..
python3 scripts/lpbf_window_acceptance.py reset     # data/lpbf/in718/window/reset_pair_layers.csv (Table 43)
```

The other decks of `decks/lpbf/in718/window_next/` (three keyhole patches and the 600 mm/s
patch with the plate sized to the pool) are not run; its README has the commands, the
expected time and what must hold before a result is accepted.

## 16. Reference values from the NIST records (section 6.17)

The NIST files are not in this repository (`/mnt/extended/projects/ambench-data`, record
mds2-2767; the scripts take another folder as their first argument).

```bash
# grain statistics of the 3-D EBSD volume in the convention of PINNACLE grain_statistics (about 2 min, 12 GB of memory)
PYTHONPATH=<pinnacle>/src python3.11 scripts/lpbf_ebsd3d_grains.py      # data/lpbf/in718/k5_ebsd3d_grain_statistics.csv (Table 46)
# enclosed voids of the tomography stack (about 5 min)
python3.11 scripts/lpbf_xrct_porosity.py                                # data/lpbf/in718/k5_xrct_porosity.csv, k5_xrct_pores.csv (Table 47)
python3 scripts/lpbf_reference_values.py                                # figures/lpbf/reference_grains_porosity.png (Figure 32)
```

Follow-up runs on the GPU host (section 6.17.4; on a machine without this repository
the output paths inside the deck are rewritten to a local folder first):

```bash
pinnacle run decks/lpbf/in718/window/f_watring_bc1.i                                          # even bed, 8.3 h on one Radeon card
pinnacle run decks/lpbf/in718/window/f_watring_bc1.i --set utilities.state.packing_spread=0.1   # uneven bed, 8.3 h
pinnacle run decks/lpbf/in718/window_next/f_amb_deep.i
```

Float32 against float64 on cut free-surface decks at 5 um (multi-GPU report section 4.7;
PINNACLE branch `bugfix/multi-gpu-resolution` at 39a265b; four A10G cards on Modal, about
25 minutes and 2 US dollars; fixed step counts, no case runs to its end):

```bash
.venv-modal/bin/modal run scripts/modal_float32_smoke.py
```

The idle step in the dwells against the standard run (multi-GPU report section 4.8;
PINNACLE branch `bugfix/multi-gpu-resolution` at 30a2805; workstation CPU, NumPy; 27 and 13
minutes for the two-layer pair, 4 and 2.5 minutes for a one-layer run; one process at a
time or `OMP_NUM_THREADS` set):

```bash
python3.11 scripts/idle_step_check.py base 2 0            # two layers to the end
python3.11 scripts/idle_step_check.py idle 2 0
python3.11 scripts/idle_step_check.py base 1 1.12e-3      # end of the first dwell
python3.11 scripts/idle_step_check.py idle 1 1.12e-3 0.8  # also 0.4 and 0.2
python3.11 scripts/idle_step_check.py --compare results/lpbf/hardware/idle_step/base_1_0.00112_0.8 results/lpbf/hardware/idle_step/idle_1_0.00112_0.8
```

## 17. The beam followed as rays (section 6.18)

PINNACLE with ADR 0066 (`absorptivity_model = rays`). The decks are written by
PINNACLE's deck writer through the script and are stored in
`decks/lpbf/in718/k1_absorptivity/<tag>/` with their `settings.json`.

```bash
# the trace on fixed surfaces: V grooves and a conical depression (no solve, about 1 min)
PYTHONPATH=<pinnacle>/src python3.11 scripts/lpbf_rays_verification.py     # data/lpbf/verification/rays_*.csv
python3 scripts/lpbf_rays_verification.py figure                            # figures/lpbf/rays_verification.png (Figure 33)

# measured laser coupling per condition from the NIST record (doi:10.18434/mds2-3842, unpacked beside this repository)
python3.11 scripts/lpbf_k1_coupling_targets.py                              # data/lpbf/in718/k1_laser_coupling.csv

# decks: <tag> <model> <flat absorptivity> [cases=coupling] [element_um=5] [laser setting=value ...]
python3.11 scripts/lpbf_k1_absorptivity.py decks const065 constant 0.65
python3.11 scripts/lpbf_k1_absorptivity.py decks rays045 rays 0.45
python3.11 scripts/lpbf_k1_absorptivity.py decks coupling_rays032 rays 0.32 cases=coupling
python3.11 scripts/lpbf_k1_absorptivity.py decks coupling_rays032_h5 rays 0.32 cases=coupling element_um=5

# runs (about 14 min per 10 um track on the Radeon host); lines after the tag select tracks
python3.11 scripts/lpbf_k1_absorptivity.py run rays045 0 1.2
python3.11 scripts/lpbf_k1_absorptivity.py run coupling_rays032
python3.11 scripts/lpbf_k1_absorptivity.py run coupling_rays032_h5 1.1

python3.11 scripts/lpbf_k1_absorptivity.py collect     # data/lpbf/in718/k1_absorptivity.csv, rms per tag
python3 scripts/lpbf_k1_absorptivity.py figure         # figures/lpbf/k1_absorptivity.png (Figure 34)
```

A deck of one's own: `pinnacle lpbf deck track --absorptivity-model rays --absorptivity 0.32 ...`;
example `examples/applications/lpbf_process_window/04_track_rays_3d.i` of PINNACLE.

## 18. Hosts and revisions

Every run with its deck, script, PINNACLE revision, host, precision and wall time is a
row of `docs/run_ledger.md` (rows `lpbf-*`).
