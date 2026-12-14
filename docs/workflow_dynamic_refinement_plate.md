# Workflow: resolution switched on during the run, Part II plate

How the dynamic multiscale check of `docs/25_dynamic_refinement_plate_check.md` is set up
and run. PINNACLE branch `feat/twin-boundary-fracture` with Phase 60 (ADR 0078:
`mesh/refinement.py`, `[Mesh] refine_boxes`, executioner `dynamic_refinement`); the
framework side is described in PINNACLE's `docs/physics/dynamic_refinement.md`.

## 1. What the scheme does

One deck, one run. The run starts on the coarse mesh. After every accepted load step an
indicator is evaluated on the starting mesh; where it reaches its threshold the elements
(with `layers` rings of neighbors) are divided 3 × 3 in the plane, the state of the run is
carried to the new mesh and the run goes on at the step it had reached. Nothing is placed
before the run, and there is no second deck, no cut boundary and no iteration between two
models: the refined zone is part of the one mesh, joined to the coarse elements by
transition elements without hanging nodes.

| piece | choice in this study |
|---|---|
| indicator | damage, measure `excess`: largest nodal damage of an element minus the mean nodal damage of the body |
| threshold | 0.10, 0.05 and 0.03 (three runs) |
| layers | 1 ring of starting elements around a marked one |
| checked | after every accepted step |
| carried state | displacement and damage by interpolation in the old mesh; crystal-plasticity state, orientation and crack driving force of a quadrature point from the nearest old quadrature point of the same starting element |

Why `excess`: the damage of the AT2 model grows over the whole plate (mean 0.41 at the peak
stress of the coarse run), so its value marks every element; its variation inside an
element is largest at the grips, where the damage is held at zero. The excess over the mean
singles out the ligament.

## 2. Files

| file | content |
|---|---|
| `decks/pfd_study/j2/dynamic_h20.i` | the same pipeline for the J2 base case of Part II (`docs/25` §6): thresholds 0.05, 0.02, 0.01, one run with three rings, a control, the uniformly divided plate; results under `results/pfd_study/j2/dynamic_h20_j2`, figure `figures/pfd/dynamic_h20_j2.png` |
| `decks/pfd_study/cp/bunge/dynamic_h20.i` | pipeline deck: `[Plate]` (the Part II base case on mesh h20, as in `global_local_h20_h80.i`) and `[DynamicRefinement]` (indicator, threshold, further thresholds `series`, layers, box of the uniformly divided mesh, reference run, box of the comparison) |
| `decks/pfd_study/cp/bunge/dynamic_h40.i` | the same pipeline from mesh h40 (`docs/25` §9): threshold 0.05, three rings, a control, the plate with every element divided; results under `results/pfd_study/cp/bunge/dynamic_h40`, figure `figures/pfd/dynamic_h40.png`. Keys `coarse_label` and `uniform_label` of `[DynamicRefinement]` give the legend text of those runs (default: the text for mesh h20) |
| `scripts/pfd_dynamic_refinement.py` | driver: stages `deck`, `coarse`, `dynamic`, `uniform`, `series:<t>`, `static:<run>`, `compare`, `figure` |
| `scripts/pfd_global_local.py`, `scripts/pfd_plate.py` | used by the driver (deck rendering from the Part II template, run, history, comparison in a box) |

The driver renders every PINNACLE deck from the Part II template through
`pfd_plate.stage_deck`. The runs differ in three places only: `uniform` adds
`refine_boxes` over the whole plate to `[Mesh]`; `dynamic` and `dynamic_<t>` wrap the
`[Executioner]` block of the plate in `type = dynamic_refinement` with the block of the
plate as `[./run]`; `static_<t>` adds `[Mesh] refine_marks_file` with the file
`solver/dynamic_refinement/marks.npz` of the finished run `dynamic_<t>`, so the plate is
solved from its first step on the last mesh of that run and no state is carried.

**Runs of a pipeline deck.** `threshold` and `layers` of `[DynamicRefinement]` belong to
the run `dynamic`. Every entry `<t>` of `series` is a further run `dynamic_<t>` with that
threshold; an entry `<t>L<n>` has `<n>` rings instead of `layers` (run
`dynamic_<t>L<n>`, stage `series:<t>L<n>`). Every entry of `static` names a refined run
whose last mesh is run from the first step. The figure and the animation are named after
the folder of `out_root`, so two pipeline decks need two folder names.

**End of a run.** `coarse`, `uniform` and the h80 run follow the path until the mechanics
solve fails (`[Plate] stop_damage = 0`). The refined runs and the controls end once a node
reaches `[DynamicRefinement] stop_damage = 0.95`. The first three refined runs were
started without that stop; after the plate had separated, one failed attempt of the
mechanics solve took more than half an hour (ten inner cutbacks inside every cutback of
the coupled step), and a refined run holds its field snapshots in memory until it ends,
so those runs were stopped and repeated with the stop (`docs/25` §3). Nothing that is
compared lies past d = 0.95.

## 3. Steps

From the repository root, with mesh h20 and the Bunge grain file in `results/` (steps 9 of
`docs/reproduce_al2219_plate.md`) and the h80 run of `docs/23` as the reference:

```bash
python scripts/pfd_dynamic_refinement.py decks/pfd_study/cp/bunge/dynamic_h20.i deck
python scripts/pfd_dynamic_refinement.py decks/pfd_study/cp/bunge/dynamic_h20.i coarse
python scripts/pfd_dynamic_refinement.py decks/pfd_study/cp/bunge/dynamic_h20.i dynamic
python scripts/pfd_dynamic_refinement.py decks/pfd_study/cp/bunge/dynamic_h20.i uniform
python scripts/pfd_dynamic_refinement.py decks/pfd_study/cp/bunge/dynamic_h20.i series:0.05
python scripts/pfd_dynamic_refinement.py decks/pfd_study/cp/bunge/dynamic_h20.i series:0.03
python scripts/pfd_dynamic_refinement.py decks/pfd_study/cp/bunge/dynamic_h20.i deck
python scripts/pfd_dynamic_refinement.py decks/pfd_study/cp/bunge/dynamic_h20.i static:dynamic_0.05
python scripts/pfd_dynamic_refinement.py decks/pfd_study/cp/bunge/dynamic_h20.i compare figure
```

The control `static:dynamic_0.05` needs the finished run `dynamic_0.05`; `deck` is run
once more before it, because the control's deck is rendered only when the marks file of
that run exists.

The other run stages are independent of each other and can run side by side (two threads
each).
A stage that finds `solver/summary.json` in its folder skips. Each run folder holds
`pfd.i`, `run_pfd.log`, `run_pfd_exit.txt` (exit status and wall seconds) and `solver/`;
a refined run adds `solver/dynamic_refinement.csv` (one row per segment: elements, nodes,
wall time, step after which the mesh was refined, indicator, divided elements) and
`solver/dynamic_refinement/marks.npz` (the divided starting elements after every
refinement: the mesh of any time of the run can be rebuilt from the starting mesh and this
file).

`compare` reads finished runs only (a folder with `run_wall.txt`) and writes
`compare.json` and `compare_by_strain.csv` under the result root: for every run the
strain at the first d = 0.8, the end of the run, elements and wall time, and at every
common snapshot the difference of displacement and damage inside `compare_box` against
the uniformly divided run and against the h80 run, and the strain of the strip of the
plate between the x limits of `compare_box` (mean elongation of the strip over its
length, from the displacement at mid thickness on 25 lines). `figure` writes
`figures/pfd/dynamic_h20.png` (damage fields with the meshes; below them the
stress-strain curves, the largest damage with the element count, the difference of the
damage, and the strain of the strip over the nominal strain) and
`figures/pfd/dynamic_h20.gif` (the refined run with the mesh of the time and the
stress-strain curve; the run is named by `[DynamicRefinement] animation_run`, default
`dynamic`).

## 4. On the compute host

The host has no PINNACLE installation of this branch; a copy of the source tree is put on
the path (`~/projects/pinnacle_twin60`: `src/` and `schemas/`), with the environment that
holds PINNACLE's dependencies. `run_dyn.sh` in the study root on the host is that wrapper
(`run_dyn_h40.sh` is the same with the h40 deck):

```bash
export PATH=$HOME/venvs/pinnacle/bin:$PATH
export PYTHONPATH=$HOME/projects/pinnacle_twin60/src:$PWD/scripts
python scripts/pfd_dynamic_refinement.py decks/pfd_study/cp/bunge/dynamic_h20.i "$@"
```

## 5. What to look at

- Where and when the mesh was refined (`dynamic_refinement.csv`, the animation): the zone
  has to appear before the coarse solution has chosen its failure path, otherwise the fine
  mesh inherits that path (`docs/25` §4).
- The strain at the first d = 0.8 against the uniformly divided run: that run has the cell
  size of the refined zone everywhere.
- The strain of the strip with the hole against the nominal strain: a refined strip in a
  coarse plate takes a larger share of the elongation than the same strip in a plate of
  one resolution, because the coarse polycrystal is stiffer (`docs/25` §5).
- The control `static_<t>` against `dynamic_<t>`: the difference is what the change of
  the mesh during the run adds to the effect of a mesh of two resolutions. On the
  polycrystal the control fails early with the refined run (the mesh is the cause); on
  the J2 plate the control agrees with the uniformly divided plate and the refined run
  lags (the way to the mesh is the cause).
- When the threshold fires on the coarse mesh against when the damage of the fine plate
  departs, and how far the zone reaches ahead of the damage (`layers`): on the J2 plate
  one ring left the zone behind the damage, three rings did not (`docs/25` §6).
- The cost: elements over the run and wall time against the uniformly divided run.
- The carried state: the crystal orientation of a quadrature point in the refined zone is
  that of the nearest quadrature point of the coarse element, so the grain boundaries of the
  refined zone keep the staircase of the coarse mesh; the uniformly divided run samples the
  grain file at its own quadrature points.
