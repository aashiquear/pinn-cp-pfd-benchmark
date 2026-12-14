# Workflow: global-local verification on the Part II plate (hand-over note)

Written in a cloud container for the person or agent with access to the workstation and
the compute host; the container had neither the Part II meshes, nor hexaform, nor the
grain file. **The runs were made on the compute host on 2026-12-13**; what was done, and
where it departed from the steps below, is in §7, the result in
`docs/23_global_local_plate_check.md` §4. §1 to §6 are kept as written before the runs.
Read first: `PROJECT_GUIDELINES.md`, the sections of `.claude/FINDINGS.md` on the twin
branch (the last ones), `docs/22_twin_submodel_check.md`.

## 1. What is being verified

The global-local transfer of PINNACLE (branch `feat/twin-boundary-fracture`, Phases 56 to
58) on the best documented case of this study, as the author decided (`docs/17` §9,
decision 3): the Al 2219 perforated polycrystal plate of Part II, crystal plasticity with
phase-field damage, staggered.

| run | mesh | role |
|---|---|---|
| global | h20 (5 µm), whole plate | sends its displacement to the patch |
| patch, one-way | the elements of h80 (1.25 µm) in the box 30..70 × 5..45 µm | cut faces follow the global run |
| patch, two-way | same | and the global nodes in 40..60 × 15..35 µm follow the patch (alternating Schwarz) |
| reference | h80, whole plate | the answer the patch should give near the hole |

Part II measured the nominal strain at which a node first reaches d = 0.8 as 16.17 % (h20),
17.11 % (h40) and 17.50 % (h80) [`docs/run_ledger.md`, bunge mesh sweep]. The question:
does the patch, driven by the h20 plate, give the h80 answer near the hole, at what cost,
and what does the two-way iteration add once the coarse plate has localized too early.

## 2. Files of the package

| file | content |
|---|---|
| `decks/pfd_study/cp/bunge/global_local_h20_h80.i` | pipeline deck: `[Plate]` (the Part II base case on h20, 232 steps to 18.125 %, `stop_damage = 0`) and `[GlobalLocal]` (reference mesh, patch box, inner box, tolerance, margin) |
| `scripts/pfd_global_local.py` | driver: stages `deck`, `oneway`, `twoway`, `reference`, `compare`, `figure` |
| `decks/pfd_study/mesh/patch40_h80_hole5.i` | optional: a patch mesh of its own (form B of the driver), not needed for the default deck |
| `scripts/tools/exodus_box_plate.py` | stand-in mesh without a hole, for a dry run only (needs netCDF4) |

The driver renders every PINNACLE deck from the Part II template
(`decks/pfd_study/templates/cp_pfd_plate_template.i`) through `pfd_plate.stage_deck` and
changes the text: a displacement recorder; for the patch `[Mesh] keep_box` and a condition
on the node set `cut` (the plate's own conditions stay and act only where the patch
reaches the plate's faces); for the two-way global run `[Mesh] node_set_boxes`, the
feedback condition, and the executioner `schwarz_alternating` around `staggered`. The decks
of one mode share a folder, because the archive paths are relative to the working
directory:

```
results/pfd_study/cp/bunge/global_local_h20_h80/
  oneway/global.i, patch.i   -> global/, patch/, global_u.npz
  twoway/global.i, patch.i   -> global/, patch/, global_u.npz, patch_u.npz
  reference/pfd.i            -> solver/          (the Part II layout)
  compare.json, compare.csv
```

## 3. Steps

PINNACLE: branch `feat/twin-boundary-fracture` at the revision named in `README.md`.
`keep_box` needs Phase 58, `schwarz_alternating` around `staggered` needs the commit
9a24b92 or later; an older revision rejects the decks. Install it in the environment the
Part II runs used (`pip install -e .`), then, from the repository root:

1. **Whole PINNACLE suite on the workstation** (`pytest -q -n <cores>`): the container
   could not finish it. Failures that predate the branch are listed in `.claude/FINDINGS.md`
   (torch-path kinetic anisotropy, the split Cahn-Hilliard energy test, the JAX ROCm alias
   test). Ledger row.
2. **Decks** (host; the meshes h20 and h80 and the Bunge grain file of Part II must be in
   `results/`):

   ```bash
   python scripts/pfd_global_local.py decks/pfd_study/cp/bunge/global_local_h20_h80.i deck
   ```

   then `pinnacle validate` on `global.i` and `patch.i` in `oneway/` and `twoway/`.
3. **One case first** (rule 5 of `CLAUDE.md`):

   ```bash
   python scripts/pfd_global_local.py decks/pfd_study/cp/bunge/global_local_h20_h80.i oneway
   ```

   It runs the global plate (Part II: 5 min for h20 to its own stop; longer here, the path
   continues to 18.125 %) and then the patch (about a quarter of the h80 elements; Part II:
   56 min to 1.7 h for the whole h80 plate). Check before anything else:
   - `oneway/global_u.npz`: `times` reach 181.25 s;
   - `oneway/patch/pinnacle.log`: the mesh line shows the reduced element count, and the
     node set `cut` is not empty; `oneway/patch/solver_history.csv` ends at 181.25 s;
   - the global run survives its own localization after 16.17 %. If its mechanics stops
     (`stop_on_mechanics_failure`), shorten the path in the pipeline deck (`n_steps`,
     `strain`, `t_end` together, same increment 0.2/256) and note it in the report;
   - the damage condition of the patch: `patch_damage_set = none` (no damage condition on
     the patch; the plate has d = 0 on `grips`, far from the patch).
4. **Ask the author** before the rest: the reference and the two-way run (each pass is one
   global and one patch run; up to 6 passes).
5. Stages `reference`, `twoway`, then `compare` (host; NumPy, SciPy and PINNACLE only) and
   `figure` (workstation, matplotlib; copy the result folder back first).
6. **Record**: ledger rows `gl-plate-oneway`, `gl-plate-reference`, `gl-plate-twoway`;
   `docs/23` §4 with the numbers of `compare.csv` and the figure; `README.md`;
   `.claude/FINDINGS.md`; `docs/reproduce_al2219_plate.md`.

## 4. What to look at in the result

- `fracture_strain` of the patch against 17.50 % (reference) and 16.17 % (global).
- `damage_rel_l2` of the patch against the reference in the box 35..65 × 10..40 µm (the
  patch less `margin`) at the end of the path, and the same number for the global run:
  the gain of the patch.
- Two-way: passes, convergence (`schwarz_converged`, `schwarz_iterations` in
  `compare.json`; the changes per pass in `twoway/global/pinnacle.log`), and whether the
  early localization of the global run is removed by the feedback. Without feedback the
  cut faces of the patch carry the displacement of a plate that has already cracked on
  the coarse mesh. This is the case the two-way iteration exists for, and its first test
  with a strong difference between the two runs (`docs/22` §6 saw almost none).
- Cost: wall time of global + patch against the reference.

## 5. Known limits of the package

- No damage is handed to the patch; its cut faces are free for the damage field. The
  comparison is valid while the damage zone stays `margin` away from the cut. The crack of
  Part II leaves the hole toward the plate edges (y), so late in the path the zone reaches
  y = 5 and 45 µm. Report the strain at which the damage on the cut exceeds 0.1 and
  compare before it; a taller box (`patch_box`, up to the plate edges 0 and 50 µm, where
  the plate's free faces then apply) is the remedy.
- The feedback prescribes displacement only (Dirichlet on both sides, PINNACLE ADR 0075);
  no force is returned. The convergence rate depends on the overlap (10 µm here). In the
  dry run of §6 the change fell by about a factor of two per pass with an overlap of two
  coarse elements; if the iteration is slow, make `inner_box` smaller.
- A pass with cutbacks has more frames than another; the iteration compares the passes
  on the times of the newer one.
- The patch placed by an indicator (PINNACLE Phase 58, `indicator_file`) cannot be used
  on this case yet: with `staggered` the recorder stores the displacement only, not the
  damage. The box is therefore given by hand.
- Same damage length (l0 = 5 µm) and fracture energy in every run: the mesh convergence
  of Part II at fixed l0 is the effect under test.

## 6. What was checked in the container, and on what

Not the case itself. A dry run of the driver and of the PINNACLE chain on stand-in meshes
without a hole (`scripts/tools/exodus_box_plate.py`: plate 100 × 50 × 1 µm with 20 × 10
elements, reference 40 × 20, six made-up grains, Gc lowered, 6 steps to 0.6 %): see
`docs/23` §3 and the ledger row `gl-plate-dryrun`. It shows that the decks are valid, run
(Exodus mesh, 3-D, `staggered` under `schwarz_alternating`, recorder, feedback), and that
the comparison stage works. It says nothing about accuracy on the real case.

## 7. What was run on the compute host (2026-12-13), and what differed from §3

PINNACLE 804574a as a source copy on the host (`~/projects/pinnacle_twin`, a `git archive`
of the commit, on the path through `PYTHONPATH`; the environment is that of the Part II
runs). Ledger rows `gl-plate-oneway`, `gl-plate-reference`, `gl-plate-twoway`.

- **Step 1** (whole suite): run on the workstation, ledger row `pinnacle-tests-44b5a40`.
- **Step 2**: the four decks were rendered by the stage `deck` and are the ones that ran.
- **Step 3**, the checks: the node set `cut` of the patch is not empty (256 nodes on the
  cut faces) and the patch has 1,056 of 3,232 elements. **The global run does not survive
  its localization**: its mechanics fails after step 209 (16.33 % strain), the stored
  displacement ends at 164.06 s and the patch ends with it. The path was not shortened as
  §3 proposes, because the reference would then have ended before its own break
  (17.50 %); instead the comparison is made at equal strain.
- **For that comparison** the pipeline deck got `snapshots_every = 4` (Part II field
  series), and the driver got: the comparison at every common snapshot
  (`compare_by_strain.csv`), the keys `compare_strains` and `figure_strain` of
  `[GlobalLocal]`, and a figure with the damage at initiation, at the last shared strain
  and at the end of each run beside the stress-strain curves of the whole plates.
- **Step 4**: the author asked for the deck to be run; reference and two-way run were
  started together after the one-way run had been checked.
- **Step 5**: `compare` and `figure` both on the host (matplotlib was added to its
  environment); the figure is copied back.
- **A trap of the comparison at the end of each run** (`compare.csv`): the runs end at
  different strains, each after its own break, so the end-state differences (6 % and 4 %)
  compare broken plates and say little. Use `compare_by_strain.csv`.
- **Nominal stress** in the figure is the reaction over the gross section
  (`height` × `thickness` of `[Plate]`), as in `scripts/pfd_plate.py`.
- **The two-way run** made six passes without converging (changes of the fed-back
  displacement 6.9e-2, 4.0e-2, 3.1e-2, 3.8e-2, 2.8e-2; tolerance 1e-3) in 22,041 s.
  **Trap:** the global run of a pass goes on after the stored displacement of the patch
  has ended (the patch stops at its own mechanics failure); from there its inner nodes are
  held at the last patch displacement and the plate appears to survive to the end of the
  path. `compare.csv` lists that end (18.125 %); it is not a result, and the figure stage
  cuts the two-way global run at the end of its patch.
