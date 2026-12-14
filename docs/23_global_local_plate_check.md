# 23. Global-local pipeline on the Al 2219 perforated plate of Part II

Made 2026-12-13 with PINNACLE branch `feat/twin-boundary-fracture` (Phases 56 to 58). This
document belongs to Route 4 of `docs/17_twin_boundary_fracture_research_plan.md` (§5,
items M1 and M2) and to the author's decision 3 in its §9: the global-local pipeline is
verified first on Part II, because that case is the most extensively documented one of the
study.

**State: run on the compute host on 2026-12-13** (PINNACLE 804574a; ledger rows
`gl-plate-oneway`, `gl-plate-reference`, `gl-plate-twoway`). The package (decks, driver,
hand-over note) and the dry run of §3 were made in a cloud container before that. The
result is §4.

**Tier (PROJECT_GUIDELINES §5):** Tier 2: a patch against a fine run of the whole plate,
both PINNACLE. The comparison measures the error of the patch, not of the model; the
model against the tensile curve is Part II. The dry run of §3 is a software check and
carries no tier.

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

Compute host, Torch on the CPU, two threads per run, float64. The reference and the
two-way run were made at the same time as each other, after the one-way run had been
checked. Every run writes its fields every fourth step (`snapshots_every = 4`, added to
the pipeline deck for this purpose), so the runs can be compared at equal strain.

### 4.1 The runs

| run | elements / nodes | ended | first node at d = 0.8 | largest nominal stress | wall time |
|---|---|---|---|---|---|
| global, h20 | 308 / 700 | step 209 of 232, 16.33 % strain: mechanics failure after the plate has localized | 16.17 % | 559.9 MPa at 14.38 % | 502 s |
| patch, one-way | 1,056 / 2,272 | step 209, with the stored displacement of the global run (13 cutbacks) | 16.25 % | (not a whole plate) | 2,162 s |
| reference, h80 | 3,232 / 6,736 | step 225 of 232, 17.58 % strain: mechanics failure after the plate has localized | 17.50 % | 537.5 MPa at 15.70 % | 6,461 s |
| two-way, last of 6 passes: global / patch | 308 / 700 and 1,056 / 2,272 | patch: step 210, 16.41 %; global: to the end of the path, but from 16.41 % on its inner nodes are held at the last displacement of the patch (not a result) | patch 16.41 %; global 16.33 % | global 554.2 MPa at 14.77 % | 22,041 s for the six passes |

The strains of first d = 0.8 of the two whole plates are those of Part II (16.17 % and
17.50 %): the runs reproduce the mesh sweep there. None of the runs reaches the planned
18.125 %: each stops when its mechanics no longer converges after ten cutbacks, in the
load steps in which the ligament below the hole breaks. The check "the stored
displacement reaches 181.25 s" of the hand-over note therefore fails as written (it ends
at 164.06 s), and the path was not shortened: the comparison below is made at equal
strain up to 16.25 %, the last strain at which all runs have a snapshot.

### 4.2 The patch against the fine plate at equal strain

Damage in the patch less 5 µm at its cut faces (35..65 × 10..40 µm), relative L2
difference from the reference at the nodes of each run (file `compare_by_strain.csv`).

| nominal strain | global, h20 | patch, one-way | global, two-way | patch, two-way | largest damage in the box: global / patch one-way / patch two-way / reference |
|---|---|---|---|---|---|
| 2.19 % | 4.9 % | 3.2 % | 3.7 % | 2.8 % | 0.097 / 0.096 / 0.095 / 0.094 |
| 6.25 % | 5.2 % | 2.6 % | 4.9 % | 3.1 % | 0.264 / 0.261 / 0.261 / 0.256 |
| 10.31 % | 5.7 % | 2.9 % | 5.8 % | 3.5 % | 0.412 / 0.407 / 0.408 / 0.398 |
| 14.06 % | 7.6 % | 4.0 % | 7.9 % | 4.6 % | 0.552 / 0.542 / 0.545 / 0.522 |
| 15.62 % | 12.1 % | 6.5 % | 10.9 % | 6.5 % | 0.653 / 0.622 / 0.622 / 0.580 |
| 15.94 % | 15.6 % | 8.6 % | 12.6 % | 7.7 % | 0.709 / 0.658 / 0.647 / 0.594 |
| 16.25 % | 29.8 % | 19.3 % | 17.2 % | 11.1 % | 0.892 / 0.818 / 0.707 / 0.609 |

![Damage of the reference, the global run and the patch at three strains; stress-strain
curves of the whole plates; largest damage and difference from the reference against
strain](../figures/pfd/global_local_h20_h80.png)

*Figure 1. Left: damage in the patch region for the reference, the global run and the
patch, one-way and two-way (last pass), at the last snapshot before any run reaches
d = 0.8 (15.94 %, initiation), at the last strain all runs share (16.25 %) and at the end
of each run. The global run of the two-way mode is shown up to the end of its patch
(16.41 %; last snapshot 16.25 %): after that its inner nodes are held and it is not a
result. Right, from the top:
nominal stress (reaction over the gross section) against nominal strain of the two whole
plates; largest nodal damage of each run; relative L2 difference of the damage in the box
from the reference. The field series of every run (`fields.pvd` in its result folder) is
the animation.*

1. **Up to 14 % strain the patch halves the error of the coarse plate**: 2.6 to 4.0 %
   against 5.2 to 7.6 %. The damage of this ductile model is diffuse (the plastic work
   drives it everywhere), so the coarse plate is already within 8 %, and the gain is
   smaller than on the magnesium plate (`docs/22`: 4.7 % against 36 %).
2. **The patch inherits the early localization of the coarse plate.** Its first node
   reaches d = 0.8 at 16.25 %, the coarse plate at 16.17 %, the fine plate at 17.50 %. The
   cut faces of the patch carry the displacement of a plate that is breaking on the coarse
   mesh, and the patch breaks with it: at 16.25 % its difference from the reference is
   19 % (coarse: 30 %). A one-way patch does not correct a fracture strain. This is the
   case the hand-over note names as the one the two-way iteration exists for (§4.3).
3. **The crack path follows the coarse plate too.** In the coarse run and in the patch
   the ligament breaks straight below the hole (largest damage at x = 50 µm); in the fine
   plate the band leaves the hole toward x = 55 µm at the lower edge.
4. **The stress-strain curve is not improved by a one-way patch**, because it comes from
   the coarse plate: 535 MPa against 511 MPa at 10 % strain (+4.8 %), peak 559.9 against
   537.5 MPa (+4.2 %), and the drop 1.3 % strain early.
5. **Damage on the cut faces.** No damage is handed to the patch and its cut faces are
   free for the damage field. The largest damage on them passes 0.1 at 2.5 % strain and is
   0.76 at 16.25 %: the criterion of §5, item 1, cannot be kept in a model whose damage
   is diffuse. The differences of the table are nonetheless at 3 to 4 % as long as the
   plate has not localized, so the free cut faces are not what limits the patch here.
6. **Cost.** Global run and patch: 2,664 s against 6,461 s, a factor of 2.4. The patch
   holds 33 % of the fine elements and takes 33 % of the time of the fine plate.

### 4.3 The two-way iteration

| pass | change of the fed-back (patch) displacement | change of the global displacement | relaxation | global run | patch run |
|---|---|---|---|---|---|
| 0 | (first pass, the one-way sub-model) | | | 579 s | 2,189 s |
| 1 | 6.9e-2 | 1.8e-1 | 1.00 | 802 s | 4,336 s |
| 2 | 4.0e-2 | 8.1e-2 | 1.00 | 784 s | 3,554 s |
| 3 | 3.1e-2 | 2.9e-2 | 1.37 | 982 s | 2,807 s |
| 4 | 3.8e-2 | 3.4e-2 | 0.74 | 1,153 s | 2,284 s |
| 5 | 2.8e-2 | 2.4e-2 | 1.05 | 823 s | 1,744 s |

(File `twoway/global/schwarz_alternating.csv`. Passes 0 and 1 shared the machine with the
reference run.)

1. **The iteration does not converge.** The tolerance is 1e-3; the change falls to 3e-2 in
   three passes and stays there. PINNACLE reports "not converged in 6 passes" and keeps
   the last pass, which is what the table of §4.2 and the figure show.
2. **The feedback delays the localization a little and does not repair it.** First node
   at d = 0.8: patch 16.41 % (one-way 16.25 %), coarse plate 16.33 % (16.17 % without
   feedback), fine plate 17.50 %. Of the 1.25 % strain between the one-way patch and the
   fine plate the iteration recovers 0.16 %. At 16.25 % the patch is 11 % from the
   reference instead of 19 %.
3. **Before localization the two-way patch is not better than the one-way patch**
   (2.8 to 4.6 % against 2.6 to 4.0 % up to 14 % strain); the two differ by about the
   change at which the iteration stalls.
4. **The stress-strain curve of the coarse plate moves a quarter of the way**: 529 MPa at
   10 % strain with feedback, 535 MPa without, 511 MPa for the fine plate; peak 554.2 MPa
   at 14.77 %.
5. **Cost: 22,041 s, 3.4 times the fine plate.** On this case the two-way iteration is
   not worth its cost; the fine plate itself is cheaper.
6. **A trap.** The global run of a pass goes on after the stored displacement of the
   patch has ended (the patch stops at its own mechanics failure, step 210); from there
   its inner nodes are held at the last patch displacement and the plate appears to
   survive to the end of the path. That part is not a result. `compare.csv` lists it
   (end strain 18.125 %); the figure cuts it.

**Reading of 1 and 2 (an interpretation, not checked by a further run).** The band that
breaks the plate runs from the hole to the lower plate edge. The patch ends at y = 5 µm
and the fed-back box at y = 15 µm, so the coarse elements between that box and the plate
edge still localize on the coarse mesh, and the feedback is a displacement, not a force.
In the magnesium case of `docs/22` the patch held the whole feature; here it holds a part
of the zone that fails. The two histories also break in different load steps, and the
difference between two histories that break at different steps does not fall below the
size of one step of the break, which would explain the stall at 3e-2.

### 4.4 What the check says about the pipeline

- The chain runs on a production case: hexaform meshes, 30 grains, crystal plasticity
  with damage, 209 to 232 steps, cutbacks, six alternating passes.
- A one-way patch is a valid and cheap refinement **as long as the coarse plate has not
  localized** (3 to 4 % of the fine plate at 40 % of its cost).
- A fracture strain or a crack path that the coarse mesh gets wrong is not repaired by a
  patch that holds only part of the failing zone, neither one-way nor two-way. The next
  steps that could change this are a patch that spans the plate height, the h40 plate as
  the global run, and a feedback of forces; each is a series of runs or a framework step
  and none was made.
- Added 2026-12-14 from `docs/25` §5: the h20 polycrystal is also stiffer than the fine
  one away from the hole (535 against 511 MPa at 10 % strain), and a fine zone in a
  coarse plate takes a larger share of the elongation. A mesh that is fine around the
  hole and coarse elsewhere fails 1.65 % strain earlier than the plate that is fine
  everywhere. A taller patch on the h20 plate would therefore not repair the fracture
  strain either; the starting mesh has to be converged away from the failing zone.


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
