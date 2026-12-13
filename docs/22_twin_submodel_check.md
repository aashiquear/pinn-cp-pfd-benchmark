# 22. Global-local pipeline, first checks: the middle of the magnesium lamella plate as a fine patch, one-way (case C1a) and two-way (case C1b)

Made 2026-12-13 with PINNACLE branch `feat/twin-boundary-fracture` at 0158554 (Phase 56,
ADR 0074; §1 to §5), at 3f48ba3 (Phase 57, ADR 0075; §6) and at 804574a (Phase 58, ADR 0076; §7). This is the case checked before any use of Route 4
(`docs/17_twin_boundary_fracture_research_plan.md`, §5 item M1, §8 and §9). Three runs, row
`twin-C1a` of `docs/run_ledger.md`, and one iteration, row `twin-C1b`; command in `docs/reproduce_twin.md` §5; how the case is
set up in `docs/workflow_twin.md` §7.

**Tier (PROJECT_GUIDELINES §5): 2**, a consistency check against a fine run of the whole
plate. Nothing here is compared with a measurement. It is not the verification on the
Al 2219 plate of Part II that the author asked for (§9 of `docs/17`, decision 3): that
needs runs of hours on the compute host and is still to be done (§5 below).

## 1. Method

A one-way sub-model in two runs.

1. **Global run.** The whole plate on a coarse mesh with the real boundary conditions. The
   displacement at the nodes is stored at every accepted step.
2. **Local run.** A region around the feature on a fine mesh, with the same equations. On
   its faces the displacement is prescribed at every node: the stored field, interpolated
   with the shape functions of the coarse mesh in space and linearly between the stored
   steps in time.

Only the displacement is passed. The twin order parameter and the damage of the patch
start from the same initial condition as in the global run (a formula, evaluated on the
fine mesh) and evolve on their own. The patch does not act back on the global run.

## 2. Set-up

The plate of case B7a (`docs/21` §2: magnesium, 40 × 60 µm, plane strain, a {10-12} lamella
8 µm thick, boundary half-width 2 µm, fracture energy on the boundary 0.25 Gc; all values
and their provenance as in B7a), run to 0.7 s in 14 steps, before it breaks at its fixed
face (0.85 s).

| run | region | element size | nodes | deck |
|---|---|---|---|---|
| global | whole plate | 1 µm | 2,501 | B7a with 14 steps and a recorder; written by the script to `results/twin/C1a_global.i` |
| patch | 8 < x < 32, 14 < y < 46 µm | 1/3 µm | 7,081 | `decks/twin/C1a_mg_twin_lamella_patch.i` |
| reference | whole plate | 1/3 µm | 21,901 | B7a with 120 × 180 elements and 14 steps; written by the script to `results/twin/C1a_reference.i` |

The patch is 14 µm away from the loaded and the fixed face. The lamella crosses it from
its left to its right face, so the twin boundary meets the patch faces. One-third of a
micrometer is six elements per boundary half-width, the resolution `docs/21` §4 asks for.

The comparison is made at 0.7 s at the nodes the meshes share, inside the patch and 2 µm
away from its faces.

## 3. Result

All 14 steps converged in the three runs, at most 5 Newton iterations per step.

| quantity (patch interior, 0.7 s) | global, 1 µm | patch, 1/3 µm | reference, 1/3 µm |
|---|---|---|---|
| damage: relative L2 difference from the reference | 36.0 % | 4.7 % | |
| damage: largest difference | 0.035 | 0.006 | |
| twin order parameter: relative L2 difference | 1.6 % | 1.1 % | |
| damage on the twin boundary (0.3 < η < 0.7) | 0.093 | 0.0653 | 0.0652 |
| damage in the middle of the twin | 0.041 | 0.0347 | 0.0374 |
| damage in the matrix (more than 10 µm away) | 0.036 | 0.0335 | 0.0327 |
| boundary over matrix | 2.62 | 1.95 | 1.99 |
| mean of η | 0.547 | 0.558 | 0.559 |
| wall time, 4 cores | 30 s | 104 s | 835 s |

![C1a](../figures/twin/C1a_mg_twin_lamella_patch.png)

*Damage at 0.7 s in the patch region for the three runs (same color scale), and along a
line across the lamella through the plate center.*

1. The patch reproduces the damage of the fine whole plate to 4.7 %; the coarse run it is
   driven by is off by 36 %. The damage on the twin boundary agrees to 0.2 %.
2. Global run and patch together take 134 s against 835 s, a factor of 6.2.
3. The coarse run overestimates the damage on the boundary by 43 %. This is the mesh effect
   of `docs/21` §4, and the patch removes it: the coarse displacement is good enough as
   boundary data even though the coarse damage is not good enough as a result.

## 4. Limits seen and expected

- **Where the patch differs.** The largest differences are in the middle of the twin (7 %
  low) and near the patch faces. The coarse displacement carries the coarse twin, whose
  boundary is wider on 1 µm elements, and the patch is held to it on its faces.
- **One-way.** At 0.7 s the largest damage is 0.07: the patch has hardly softened. Once a
  crack forms in the patch the true displacement of its faces changes and the coarse run
  does not know. The check says nothing about that regime; it is what the two-way
  iteration (item M2) is for.
- **Initial state.** Passing the displacement alone works here because the initial lamella
  is a formula. A patch that is switched on during a run, or one with plastic history,
  needs the state as well (item M3).
- **Face conditions on η and d.** Zero flux on the patch faces, where the lamella crosses
  them. No effect is visible 2 µm inside; the 2 µm next to the faces are left out of the
  comparison.

## 5. What the check does and does not show

Shown: the transfer chain works on a three-field problem (recorder, interpolation on the
coarse mesh, displacement per node on the patch faces); a patch at the resolution `docs/21`
requires gives the fine result at a sixth of the cost. In PINNACLE a run driven by its own
stored displacement reproduces itself, on the block route, the crystal-plasticity route and
the staggered crystal-plasticity and damage route
(`tests/integration/fem/test_one_way_submodel.py`; row `pinnacle-tests-0158554`).

Not shown: the Al 2219 plate of Part II. Its route (staggered crystal plasticity with
damage on a hexahedral mesh) is covered in PINNACLE by a small test only. The verification
needs three runs on the compute host (the coarse plate with a recorder, a patch around the
void, and the existing fine run as reference) and a patch mesh from the mesh generator on
the workstation. It is a multi-run job on the author's machines and has not been started.

## 6. Two-way iteration (case C1b, PINNACLE Phase 57)

**Method.** The alternating Schwarz method. In addition to §1, the coarse nodes inside an
inner box of the patch follow the displacement of the patch; the global run and the local
run are repeated, each over the whole history, until the displacement the patch hands
back changes by less than a tolerance. The first pass is the one-way sub-model.

**Set-up.** Plate, patch and reference of §2. Inner box 14 < x < 26, 22 < y < 38 µm (221
coarse nodes); the overlap between it and the patch faces is 6 µm wide in x and 8 µm in y.
Tolerance 1e-3 on the relative change, Aitken acceleration. Both decks are derived by
`scripts/twin_two_way_check.py` and written to `results/twin/`.

**Result.** Two passes, 292 s. The change of the fed-back displacement in the second pass
is 9.5e-4: the coarse run already had the displacement of the patch to a part in a
thousand.

| quantity (patch interior, 0.7 s) | one-way (C1a) | two-way (C1b) | reference |
|---|---|---|---|
| damage: relative L2 difference from the reference | 4.7 % | 4.2 % | |
| damage: largest difference | 0.0063 | 0.0059 | |
| twin order parameter: relative L2 difference | 1.07 % | 0.94 % | |
| damage on the twin boundary | 0.0653 | 0.0654 | 0.0652 |
| damage in the middle of the twin | 0.0347 | 0.0350 | 0.0374 |
| boundary over matrix | 1.95 | 1.95 | 1.99 |

![C1b](../figures/twin/C1b_mg_twin_lamella_two_way.png)

*Difference of the damage from the reference for the one-way and the two-way patch (same
color scale), and the change of the fed-back displacement per pass.*

**Reading.** The feedback changes little here, and that is the finding. The two-way
iteration corrects the stiffness the coarse run assigns to the patch region. In this case
the coarse mesh resolves the lamella in the displacement (8 elements across it) and the
damage is below 0.1, so that stiffness is already right; the remaining 4 % is not carried
by the boundary displacement. It sits in the middle of the twin (§4) and is the same in
both columns. For comparison, in the PINNACLE example of a plate whose hole the coarse
mesh barely resolves, the same iteration takes the patch from 7.6 % to 0.5 % of the fine
plate in 4 passes (`examples/fem/solid_mechanics/submodel/`; not a run of this study).

Consequence for the cases of `docs/17`: the two-way iteration is needed where the patch
holds what the coarse run cannot represent in its stiffness (a void, a crack, a strongly
damaged zone), and the one-way sub-model is enough where the coarse run only lacks
resolution of a field inside the patch (the damage on a twin boundary). A case with a
crack in the patch has not been run.

## 7. A patch placed by an indicator (PINNACLE Phase 58): built, not usable on this plate

**What was built** (PINNACLE ADR 0076; item M3 of `docs/17` §5). The patch need not be a
mesh made by hand. The local deck holds a fine mesh of the whole body; `[Mesh] keep_box`
keeps the elements in a box and names the cut faces `cut`. The executioner
`schwarz_alternating` reads a stored field of the coarse run (`indicator_file`, a second
recorder), puts a box around the nodes where it reached a threshold, adds a margin, and
uses that box as the patch. The first coarse run is the predictor; every later pass
repeats the test, also with the fine run's field, and the patch grows by union. If no
node reaches the threshold the patch is not started.

**Checked on this plate, without a run.** The stored fields of case C1a were tested
against thresholds:

| damage threshold | coarse run: box of the nodes over it | fine run: the same |
|---|---|---|
| 0.03 to 0.10 | 0..40 × 0..60 µm (the whole plate) | the whole plate |
| twin order parameter over 0.5 | 0..40 × 3..57 µm | 0..40 × 2.7..57.3 µm |

The lamella crosses the plate from side to side, and the damage is highest at the fixed
face (0.53 in the coarse run, 0.41 in the fine run) and along the whole twin boundary. One
box around the indicated nodes is the plate. An indicator-placed patch saves nothing here,
so no case C1c was run. The plate was built to study a boundary that crosses the
specimen (`docs/21`), not a local feature.

**Where it works** (the framework's own example, not a case of this study; PINNACLE
`examples/fem/solid_mechanics/submodel/plate_hole_indicator_global_2d.i`, an elastic plate
with a hole and damage, generic constants): the coarse damage indicates the hole, the
patch grows once from the fine damage and then holds 21 % of the fine nodes; 5 passes,
23 s against 33 s for the fine plate; the damage within 0.3 mm of the hole center is
within 0.6 % of the fine plate (first pass alone, one-way: 13 %). Provenance: computed
with PINNACLE at the revision above; row `pinnacle-tests-804574a`.

**Limits.** One box, also for several separate zones. The patch exists for the whole
history or not at all. The indicator must be a nodal variable the recorder stores: on
the solve of this document (`pf_fem_transient`) every variable; on `staggered` (the Al
2219 plate, `docs/23`) the displacement only, so the box is given by hand there.

**The patch on the network route.** The local deck is an ordinary deck, so its mechanics
may start each load step from a network prediction corrected by Newton
(`load_step_predictor`, the PINN+FEM route of Part I). A PINNACLE test runs the same
crystal-plasticity and damage patch on both routes inside the iteration (four load steps,
two passes each): the prediction serves from the third load step, and the patch
displacement of the two routes agrees to 1e-4 of its largest value. The test shows that
the route works inside the iteration; the case is too small for a statement on cost. That
is the first half of item M4; a patch replaced by a trained operator (no Newton
correction) has not been built.

