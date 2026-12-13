# 23. Global-local pipeline on the Al 2219 perforated plate of Part II: package and dry run (the runs are still to be made)

Made 2026-12-13 with PINNACLE branch `feat/twin-boundary-fracture` (Phases 56 to 58; the
revision is in `README.md`). This document belongs to Route 4 of
`docs/17_twin_boundary_fracture_research_plan.md` (§5, items M1 and M2) and to the
author's decision 3 in its §9: the global-local pipeline is verified first on Part II,
because that case is the most extensively documented one of the study.

**State: the verification has not been run.** It needs the Part II meshes, the grain file
and runs of hours on the compute host, none of which the cloud container has. What exists
is the package (decks, driver, hand-over note) and a dry run of the whole chain on
stand-in meshes. §4, the result, is empty.

**Tier (PROJECT_GUIDELINES §5):** none yet. The planned comparison is Tier 2 (a patch
against a fine run of the whole plate, both PINNACLE). The dry run of §3 is a software
check and carries no tier.

## 1. Question

Part II found that the strain at which the first node reaches d = 0.8 moves with the mesh
at fixed damage length l0 = 5 µm: 16.17 % on h20 (5 µm), 17.11 % on h40, 17.50 % on h80
(1.25 µm) [`docs/run_ledger.md`, rows of the bunge mesh sweep; provenance: computed in
this study]. The h80 plate costs 56 min to 1.7 h, the h20 plate 5 min. Can a fine patch
around the hole, driven by the h20 plate, give the h80 answer near the hole, and at what
cost? And when the h20 plate has already localized (after 16.17 %), does feeding the
patch back into it (two-way) repair the boundary data of the patch?

## 2. Set-up

All runs are the base case of Part II (`decks/pfd_study/cp/bunge/base_h40.i`: recalibrated
Part I crystal-plasticity set, Bunge angles, 30 grains, total-Lagrangian balance, implicit
state update, AT2 damage with plastic-work driving force, Gc = 1122.66 MPa µm at
l0 = 5 µm), with the same strain increment (0.2/256 per step at 1e-3 /s), over 232 steps
to 18.125 %, without the stop at d = 0.95, so that every run ends at the same strain.

| run | mesh | conditions |
|---|---|---|
| global | h20, whole plate | Part II; displacement recorded at every accepted step |
| patch | elements of h80 with centroid in 30..70 × 5..45 µm (`[Mesh] keep_box`) | cut faces: the global displacement, three components, interpolated in the global elements and linearly in time; z- face u_z = 0; no damage condition |
| patch, two-way | same | and the global nodes in 40..60 × 15..35 µm follow the patch; alternating Schwarz, tolerance 1e-3 on the patch displacement series, Aitken relaxation, 6 passes at most |
| reference | h80, whole plate | Part II |

The patch is a part of the reference mesh: same nodes, same grains (the grains are
assigned at element centroids from the same point file). The comparison is made in the
patch less a band of 5 µm at its cut faces.

Pipeline deck `decks/pfd_study/cp/bunge/global_local_h20_h80.i`, driver
`scripts/pfd_global_local.py`; the steps, the checks to make first and the known limits
are in `docs/workflow_global_local_plate.md`.

## 3. Dry run in the container (software check, not the case)

Stand-in meshes without a hole (`scripts/tools/exodus_box_plate.py`), written as Exodus
files with the set names of the hexaform plate; six made-up grains; the Part II material
set; fracture energy lowered to 20 MPa µm so that damage appears; 6 steps to 0.6 %
strain. Ledger row `gl-plate-dryrun`.

Two dry runs were made, one for each form of the patch the driver knows.

| dry run | patch | path | stages run | outcome |
|---|---|---|---|---|
| A | cut out of the reference mesh (`patch_box`, 16 × 16 of its 40 × 20 elements) | 3 steps to 0.3 % | deck, one-way, reference, two-way (tolerance 2e-2), compare | all finished; two-way converged in 2 passes (change 9.2e-3; rerun at 804574a, the pass table read from `schwarz_alternating.csv`); wall times global 10 s, patch 8 s, reference 23 s, two-way 22 s |
| B | a mesh of its own (`patch_mesh`, 16 × 16 elements, moved by `patch_origin`) | 6 steps to 0.6 % | deck, one-way, reference, compare; the two-way run was stopped by the container's time limit in its fourth pass (changes 3.4e-2, 1.7e-2 in passes 1 and 2) | one-way and reference finished (global 196 s, patch 182 s, reference 452 s, on cores shared with a test run) |

Damage at the end of the path against the reference, in the patch less 5 µm, relative L2:
dry run A: global 1.5 %, patch one-way 1.1 %, patch two-way 1.7 %; dry run B: global
4.5 %, patch one-way 5.2 %. These numbers are not a result: without a hole the coarse
plate is as good as the patch, and the differences are of the size of the grain-boundary
resolution. They only show that the comparison stage runs.

One defect of the package was found and removed by dry run A: a patch cut out of the
interior has no node on the plate's loaded face, and PINNACLE refuses an empty
`reaction_node_set`; the driver now names the set `cut` for the patch.

What the dry run shows: the rendered decks pass `pinnacle validate`; the chain Exodus
mesh, 3-D crystal plasticity with damage (`staggered`), displacement recorder, patch
conditions, feedback set, `schwarz_alternating` runs; the comparison stage reads the
results and interpolates the reference at the patch nodes. What it does not show: any
accuracy on the real case (no hole, no stress concentration, a few load steps, mostly
elastic), the hexaform meshes, the full path.

## 4. Result

Not run. To be filled from `compare.csv` and the figure
`figures/pfd/global_local_h20_h80.png` (driver stages `compare` and `figure`).

## 5. Limits known before the runs

1. No damage is handed to the patch. The comparison holds while the damage zone is away
   from the cut faces; the crack of Part II runs from the hole toward the plate edges in y.
2. The feedback is a displacement (no force); the convergence rate depends on the
   overlap.
3. A patch placed by an indicator (PINNACLE Phase 58) is not available for this case: the
   recorder of a `staggered` run stores the displacement only. The patch box is given by
   hand.
4. One patch size is prepared. The sensitivity to the patch size and to the overlap is a
   campaign of several runs and needs the author's go-ahead.
