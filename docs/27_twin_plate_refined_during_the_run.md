# 27. The twin lamella plate refined during the run (cases C1c and C1d)

Made 2026-12-14 with PINNACLE branch `feat/twin-boundary-fracture`, Phase 61 (ADR 0079:
the state of the kernels in the run state of `pf_fem_transient`; executioner
`dynamic_refinement` owning that block solve; commit b2c01bf). This document belongs to
Route 4 of `docs/17_twin_boundary_fracture_research_plan.md` (§9, item 18) and follows
`docs/22_twin_submodel_check.md`, where the middle of the same plate was solved as a fine
patch under a coarse run (cases C1a and C1b), and
`docs/25_dynamic_refinement_plate_check.md`, where the resolution was switched on during
the run of the Al 2219 plate. Here the two meet: the plate with the twin field, refined
where the twin boundaries are, in one run.

**State: run on the compute host** (ledger rows `twin-C1c` and `twin-C1d`); command in
`docs/reproduce_twin.md` §10; how the case is built in `docs/workflow_twin.md` §6c.

**Tier (PROJECT_GUIDELINES §5): 2.** The refined run against the plate with every element
divided, same code. The comparison measures the error of the scheme, not of the model.

## 1. Question

The twin boundaries of the plates of cases B7a and B7b are 8 µm wide on a mesh of 1 µm,
and the damage that forms on them is resolved by two elements per damage length. Cases
C1a and C1b resolved the middle of the plate with a patch of 1/3 µm that had to be placed
before the run. Does a run that divides its own elements where the twin order parameter
varies give the fields and the failure of the plate with every element divided, over the
whole load path, and at what cost?

## 2. Set-up

The decks of cases B7a (`decks/twin/B7a_mg_twin_lamella_damage.i`) and, for case C1d, B7b
(`decks/twin/B7b_mg_twin_lamella_slip_damage.i`), unchanged in material, load and steps
(24 steps of 0.05 s). `scripts/twin_dynamic_refinement_check.py` writes three decks per
case to `results/twin/`:

| run | mesh | deck |
|---|---|---|
| coarse | 40 × 60 elements of 1 µm | the source deck |
| refined during the run | starts on the coarse mesh | the source deck with its executioner wrapped in `dynamic_refinement` |
| reference | 120 × 180 elements of 1/3 µm | the source deck with `divisions = '120 180'` |

The refinement block of the second deck:

    [Executioner]
      type        = dynamic_refinement
      indicator   = eta
      measure     = variation
      threshold   = 0.15
      layers      = 2
      check_every = 1
      [./run]
        ... the executioner block of the source deck (pf_fem_transient) ...
      []
    []

After every accepted step an element of the starting mesh is marked when the twin order
parameter varies by 0.15 or more over it, that is when a twin boundary passes through it;
the marked elements and two rings of neighbors are divided 3 × 3, with transition
elements without hanging nodes; the nodal fields are interpolated to the new mesh, the
state of the kernels (the crack driving force, and in case C1d the slip state) is taken
from the nearest quadrature point of the same starting element, and the run goes on at
the step it had reached. The values 0.15 and 2 are `assumed` (a boundary of width 8 µm
changes η by about 0.18 over one element in its middle; two rings keep the boundary
inside the fine zone while it moves by 2 µm).

The runs are compared at 0.7 s, the time of cases C1a and C1b, at the nodes a run shares
with the reference, over the whole plate and inside the patch region of case C1a
(8 < x < 32, 14 < y < 46 µm, 2 µm away from its edge), and over the load path.

## 3. Case C1c: the plate without slip

All 24 steps converged in the three runs. The refined run divides 874 of the 2,400
starting elements after the first step and 12 more after step 10, when the boundaries
have moved; its mesh has 10,252 elements at the end (47 % of the reference). The refined
run and the reference cut the step at t = 0.8 s, when the damage localizes, and end at
1.0 s; the coarse run keeps its step and ends at 1.2 s.

| quantity | coarse, 1 µm | refined during the run | reference, 1/3 µm |
|---|---|---|---|
| elements at the end | 2,400 | 10,252 | 21,600 |
| wall time, 4 threads | 39 s | 509 s | 1,558 s |
| damage at 0.7 s, whole plate: relative L2 difference from the reference | 35.4 % | 4.3 % | |
| damage at 0.7 s, whole plate: largest difference | 0.141 | 0.017 | |
| damage at 0.7 s, patch region of C1a: relative L2 difference | 36.0 % | 4.0 % | |
| twin order parameter at 0.7 s, whole plate: relative L2 difference | 1.68 % | 0.31 % | |
| damage on the twin boundary (0.3 < η < 0.7) at 0.7 s | 0.0935 | 0.0672 | 0.0652 |
| damage in the middle of the twin | 0.0408 | 0.0386 | 0.0374 |
| damage in the matrix (more than 10 µm away) | 0.0356 | 0.0334 | 0.0327 |
| boundary over matrix | 2.62 | 2.01 | 1.99 |
| largest damage at 0.7 s | 0.533 | 0.414 | 0.410 |
| twin fraction at 0.7 s (integral of η over the area) | 0.2968 | 0.2969 | 0.2969 |
| mean axial stress at 0.7 s | 203.1 MPa | 209.8 MPa | 209.9 MPa |
| largest mean axial stress | 208.7 MPa | 219.3 MPa | 218.7 MPa |
| time at which the largest damage reaches 0.95 | 0.850 s | 0.850 s | 0.825 s |

![C1c](../figures/twin/C1c_dynamic_refinement.png)

*Damage at 0.7 s (upper row) and at 1.0 s (lower row) for the three runs, with the mesh
of the refined run and the twin boundaries (η = 0.5, cyan); mean axial stress against
mean axial strain; largest damage against time, with the number of elements of the
refined run. Animation of the refined run with the mesh of the time:
`figures/twin/C1c_dynamic_refinement.gif`.*

Reading:

1. The refined run reproduces the reference. The stress differs by 0.05 % at 0.7 s and
   by 0.3 % at the peak, the damage by 4.3 % in the L2 norm over the whole plate (the
   coarse run: 35 %), the twin order parameter by 0.3 %. The largest damage and the ratio
   of the damage on the boundary to that in the matrix are those of the reference within
   1 %.
2. The coarse plate is 3.2 % low in stress at 0.7 s and 4.6 % low at the peak, and its
   damage on the boundary is 43 % too high. The twin fraction is the same in the three
   runs within 0.06 %: the mesh of 1 µm resolves the motion of the boundary and does not
   resolve the damage on it.
3. The break (largest damage 0.95) comes at 0.850 s in the refined run and at 0.825 s in
   the reference, one cut step apart. The place is the same in the three runs: the corner
   (39, 0) µm where the lamella meets the fixed lower face, which lies inside the refined
   zone.
4. Against the patch of cases C1a and C1b: in the patch region the damage of the refined
   run is as close to the reference as that of the patch (4.0 % against 4.7 % one-way and
   4.2 % two-way), and the twin order parameter is closer (0.28 % against 1.07 % and
   0.94 %). The refined run gives this over the whole plate and the whole path, without a
   region chosen before the run; the patch region of C1a does not contain the corner
   where the plate breaks.
5. Cost: a third of the reference (509 s against 1,558 s) with 47 % of its elements, and
   13 times the coarse run. Two fifths of the plate are boundary, twin or rings around
   them on this plate, so the saving is small; it grows with the share of the plate that
   holds no boundary.

## 4. Case C1d: the plate with slip

All 24 steps converged in the three runs, and none cut a step: the three end at 1.2 s
(3.18 % strain), so they are also compared at the end. The refined run divides 874 of
the 2,400 starting elements after the first step and 12 more after step 15. The slip
state of a divided element (plastic strain, slip resistances, accumulated slip) is
taken over inside the element.

| quantity | coarse, 1 µm | refined during the run | reference, 1/3 µm |
|---|---|---|---|
| elements at the end | 2,400 | 10,252 | 21,600 |
| wall time, 4 threads | 76 s | 558 s | 1,811 s |
| damage at 0.7 s, whole plate: relative L2 difference from the reference | 27.0 % | 6.3 % | |
| damage at 0.7 s, patch region of C1a: relative L2 difference | 27.6 % | 5.1 % | |
| twin order parameter at 0.7 s, whole plate: relative L2 difference | 1.18 % | 0.35 % | |
| damage on the twin boundary (0.3 < η < 0.7) at 0.7 s | 0.0639 | 0.0500 | 0.0480 |
| damage in the middle of the twin | 0.0318 | 0.0301 | 0.0288 |
| damage in the matrix (more than 10 µm away) | 0.0260 | 0.0248 | 0.0243 |
| boundary over matrix | 2.45 | 2.01 | 1.97 |
| largest damage at 0.7 s | 0.137 | 0.114 | 0.083 |
| twin fraction at 0.7 s | 0.2889 | 0.2900 | 0.2899 |
| mean axial stress at 0.7 s | 182.2 MPa | 185.5 MPa | 184.5 MPa |
| mean axial stress at the end (the largest of the run) | 193.0 MPa | 198.7 MPa | 197.8 MPa |
| largest damage at the end, at (40, 0) µm | 0.839 | 0.347 | 0.301 |

![C1d](../figures/twin/C1d_dynamic_refinement.png)

*As the figure of case C1c, for the plate with slip: damage at 0.7 s (upper row) and at
1.2 s (lower row), mean axial stress against mean axial strain, largest damage against
time with the number of elements of the refined run. Animation:
`figures/twin/C1d_dynamic_refinement.gif`.*

Reading:

1. **The refined run follows the reference with slip as without.** Stress within 0.5 %
   at 0.7 s and at the end, twin fraction within 0.03 %, damage within 6.3 % in the L2
   norm at 0.7 s (coarse: 27 %), the ratio of the damage on the boundary to that in the
   matrix 2.01 against 1.97 (coarse: 2.45). The carried slip state does not disturb the
   run: no step is cut, and the Newton iterations per step stay at 10 or below (12 in
   the reference).
2. **The damage at the blocked corner of case B7b is not resolved on 1 µm.** Case B7b
   reported a largest damage of 0.84 at the corner where the lamella meets the fixed
   face (`docs/24` §3). On 1/3 µm it is 0.30 at the same strain, and 0.35 in the refined
   run. The statement of B7b that slip keeps the plate from breaking within the run
   holds, more strongly than reported; the number 0.84, and the reading that the corner
   is close to a break at 3.2 % strain, do not. The same corner without slip breaks in
   all three runs of case C1c, so the comparison "with slip against without" is not
   reversed.
3. **At that corner the refined run is 15 % above the reference** (0.347 against
   0.301), where every other quantity of the table is within 6 %. The corner is the end
   of a twin boundary on a fixed face, the place of the largest gradients of the plate.
   The refined run takes its first step on the coarse mesh and has transition elements
   two rings away from the boundary; which of the two makes the difference was not
   separated.
4. Cost: 31 % of the reference (558 s against 1,811 s) with 47 % of its elements, and
   7.4 times the coarse run.

## 5. Limits

- One plate, one lamella, one threshold and one number of rings; no study of either.
- The reference is the same model on a finer mesh: the comparison says nothing on the
  model (the values of the plate are those of cases B7a and B7b, with their provenance).
- The refinement is one level (3 × 3). A boundary 8 µm wide is then resolved by 24
  elements; whether a sharper boundary can be reached with a second level was not tried.
- The mesh is not coarsened where a boundary has left.
- The break of the plate is at a corner of the fixed face, as in case B7a; it is a
  feature of that boundary condition.
- The lamella is seeded. A twin that nucleates during the run is refined on the way
  since PINNACLE Phase 63 (ADR 0081: the event log of `nucleation_inserter` is carried
  from mesh to mesh); that is a PINNACLE example
  (`twin_nucleation_at_boundary_2d_dynamic_refinement.i`) and not a case of this study.
