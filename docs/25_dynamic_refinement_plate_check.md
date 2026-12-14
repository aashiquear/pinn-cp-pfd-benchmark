# 25. Resolution switched on during the run: the Al 2219 perforated plate of Part II

Made 2026-12-13 and 2026-12-14 with PINNACLE branch `feat/twin-boundary-fracture`,
Phase 60 (ADR 0078: executioner `dynamic_refinement`, `mesh/refinement.py`; commit
3674a15). This document belongs to Route 4 of
`docs/17_twin_boundary_fracture_research_plan.md` (§5, item M5) and follows
`docs/23_global_local_plate_check.md`: the patch of `docs/23` has to be placed before the
run and did not correct the fracture strain or the crack path of the coarse plate. Here
nothing is placed. The coarse run marks its own elements, the mesh is refined there, the
state is carried over and the same run goes on.

**State: run on the compute host** (ledger rows `dyn-plate-first-attempts`,
`dyn-plate-cp`, `dyn-plate-cp-uniform`, `dyn-plate-cp-static`, `dyn-plate-j2`,
`dyn-plate-j2-rings`). Set-up
and steps: `docs/workflow_dynamic_refinement_plate.md`.

**Tier (PROJECT_GUIDELINES §5):** Tier 2: refined runs against the uniformly divided
plate and against the h80 plate, all PINNACLE. The comparison measures the error of the
scheme, not of the model; the model against the tensile curve is Part II.

## 1. Question

`docs/23` left two errors of the coarse plate (h20, 5 µm) standing: the strain at which
the first node reaches d = 0.8 (16.17 % against 17.50 % on h80) and the crack path
(straight below the hole against a band toward x = 55 µm). Does a run that refines its
own mesh where the damage runs ahead give the answer of the fine plate, and at what
cost? If it does not: is it the change of the mesh during the run (the carried state) or
the mesh of two resolutions itself?

## 2. Set-up

The base case of Part II as in `docs/23` §2 (recalibrated Part I crystal-plasticity set,
Bunge angles, 30 grains, total-Lagrangian balance, implicit state update, AT2 damage with
plastic-work driving force, Gc = 1122.66 MPa µm at l0 = 5 µm [`calibrated`, Part II]),
strain increment 0.2/256 per step at 1e-3 /s, 232 steps planned (18.125 %), fields every
fourth step. Pipeline deck `decks/pfd_study/cp/bunge/dynamic_h20.i`, driver
`scripts/pfd_dynamic_refinement.py`.

| run | mesh | elements | how it ends |
|---|---|---|---|
| coarse | h20, whole plate | 308 | mechanics failure |
| dynamic, threshold 0.10 / 0.05 / 0.03 | h20; an element is divided 3 × 3 in the plane (5 µm to 1.67 µm) with one ring of neighbors once its largest nodal damage exceeds the mean nodal damage of the plate by the threshold; checked after every step | 308 at the start, 1,088 / 1,676 / 1,876 at the end | first node at d = 0.95 |
| static 0.05 (control) | the last mesh of the run with threshold 0.05, used from the first step (`[Mesh] refine_marks_file`); orientations sampled from the grain file at the quadrature points of that mesh | 1,676 | first node at d = 0.95 |
| uniform | every element of h20 divided 3 × 3 before the run (`[Mesh] refine_boxes`) | 2,772 | mechanics failure |
| reference | h80 (1.25 µm), the run of `docs/23` | 3,232 | mechanics failure |

Carried state at a refinement: displacement and damage by interpolation in the old mesh;
crystal-plasticity state, orientation and crack driving force of a quadrature point from
the nearest old quadrature point inside the same h20 element (PINNACLE
`docs/physics/dynamic_refinement.md`).

**Indicator.** The damage of this AT2 model grows over the whole plate (mean 0.41 at the
peak stress of the coarse run), so its value marks every element; its variation inside an
element is largest at the grips, where the damage is held at zero. The excess of the
element over the mean singles out the ligament: in the coarse run the largest excess is
0.07 at 5 % strain, 0.12 at 10 % and 0.17 at the peak stress; 0.10 is first reached at
8.5 % strain.

**Comparison.** Damage in the box 35..65 × 10..40 µm (as `docs/23`) at equal nominal
strain, interpolated to the nodes of the run that is compared, relative L2 difference.
Strain of the strip 35 < x < 65 µm: its mean elongation over its length, from the
displacement at mid thickness on 25 lines across the plate height.

## 3. The runs

The first three refined runs (2026-12-13) had no stop at d = 0.95. After the plate had
separated, one failed attempt of the mechanics solve on the refined mesh took more than
half an hour (ten inner cutbacks inside each cutback of the coupled step). A
`dynamic_refinement` run keeps its field snapshots in memory until it ends, so stopping
these runs would have left no fields. They were stopped (threshold 0.10 after 1 h 12 min
at load factor 0.889, where d = 1.0 had been reached at step 205 and a sixth refinement
had brought the mesh to 1,466 elements; thresholds 0.05 and 0.03 after 53.5 min each at
load factors 0.866 and 0.862), their output was kept aside
(`solver_full_path_stopped/` in each folder) and the runs were repeated with
`[DynamicRefinement] stop_damage = 0.95`. Everything below is from the repeated runs.
The repeated runs refine after the same steps as the first attempts (the checkpoints
kept in both folders carry the step numbers); a comparison of the step histories is not
possible, because a stopped run leaves the history of its last segment only.

**Table 1.** The runs. Compute host, Torch CPU, two threads per run, float64; up to five
runs at the same time, so the wall times are not those of a machine with one run.

| run | elements at the end | h20 elements divided | first refinement | first node at d = 0.8 | largest nominal stress | end of the run | wall time |
|---|---|---|---|---|---|---|---|
| coarse | 308 | 0 | | 16.17 % | 559.9 MPa at 14.38 % | 16.33 % (step 209) | 539 s |
| dynamic, 0.10 | 1,088 | 74 (24 %) | 8.52 % | 15.94 % | 558.1 MPa at 13.75 % | 16.09 % (step 205) | 1,144 s |
| dynamic, 0.05 | 1,676 | 146 (47 %) | 3.36 % | 15.47 % | 551.1 MPa at 13.67 % | 15.62 % (step 199) | 1,050 s |
| dynamic, 0.03 | 1,876 | 168 (55 %) | 1.88 % | 15.31 % | 544.4 MPa at 14.06 % | 15.47 % (step 197) | 1,445 s |
| static 0.05 | 1,676 | 146 (47 %) | from the start | 15.62 % | 548.7 MPa at 13.91 % | 15.78 % (step 201) | 1,871 s |
| uniform | 2,772 | 308 (100 %) | from the start | 17.27 % | 539.9 MPa at 15.62 % | 17.42 % (step 223) | 12,425 s (7,865 s to step 223) |
| reference, h80 | 3,232 | | | 17.50 % | 537.5 MPa at 15.70 % | 17.58 % (step 225) | 6,461 s (4,559 s to step 225) |

The coarse run repeats the global run of `docs/23` (same strain at d = 0.8, same peak;
539 s here, 502 s there). For the runs that end with a mechanics failure the time up to
the last accepted step is given too: the failed last step of the uniformly divided plate
alone took 76 min.

**Table 2.** Refinements (after step: nominal strain, h20 elements divided so far,
elements of the mesh).

| threshold | refinements |
|---|---|
| 0.10 | 108: 8.52 %, 15, 498 · 175: 13.75 %, 28, 668 · 183: 14.38 %, 36, 784 · 192: 15.08 %, 50, 932 · 200: 15.70 %, 74, 1,088 |
| 0.05 | 42: 3.36 %, 12, 468 · 74: 5.86 %, 30, 648 · 89: 7.03 %, 43, 812 · 111: 8.75 %, 62, 1,052 · 128: 10.08 %, 84, 1,196 · 176: 13.83 %, 118, 1,504 · 198: 15.55 %, 146, 1,676 |
| 0.03 | 23: 1.88 %, 15, 498 · 39: 3.12 %, 30, 648 · 46: 3.67 %, 43, 812 · 63: 5.00 %, 81, 1,238 · 76: 6.02 %, 97, 1,322 · 130: 10.23 %, 156, 1,768 · 188: 14.77 %, 168, 1,876 |

The zone starts at the hole and grows down the ligament and sideways; at threshold 0.03
it holds more than half of the plate.

![Plate](../figures/pfd/dynamic_h20.png)

**Figure 1.** Damage with the mesh of every run at 15.00 % strain, at the last strain all
runs share (15.31 %) and at the end of each run. Below, from the left: nominal stress
against nominal strain; largest nodal damage (dotted, right axis: elements of the refined
runs); difference of the damage in the box from the uniformly divided plate; strain of
the strip 35 < x < 65 µm over the nominal strain. Animation of the run with threshold
0.10: `figures/pfd/dynamic_h20.gif`.

## 4. Result

**Table 3.** Nominal stress (MPa) at equal nominal strain.

| run | 5 % | 10 % | 14 % | 15 % |
|---|---|---|---|---|
| coarse | 472.3 | 535.2 | 559.2 | 559.3 |
| dynamic, 0.10 | 472.3 | 534.9 | 555.4 | 555.1 |
| dynamic, 0.05 | 472.1 | 529.5 | 546.6 | 542.8 |
| dynamic, 0.03 | 469.6 | 527.7 | 544.4 | 535.9 |
| static 0.05 | 466.1 | 526.8 | 548.4 | 545.4 |
| uniform | 454.5 | 513.0 | 536.6 | 539.3 |
| reference, h80 | 452.8 | 510.5 | 533.9 | 536.6 |

**Table 4.** Damage in the box against the uniformly divided plate at equal nominal
strain, relative L2 difference in per cent.

| run | 2.19 % | 6.25 % | 10.31 % | 14.06 % | 15.00 % | 15.31 % |
|---|---|---|---|---|---|---|
| coarse | 4.6 | 5.1 | 5.8 | 7.7 | 9.4 | 10.4 |
| dynamic, 0.10 | 4.5 | 5.1 | 6.1 | 8.6 | 10.8 | 12.3 |
| dynamic, 0.05 | 4.6 | 5.5 | 7.5 | 10.6 | 14.0 | 18.2 |
| dynamic, 0.03 | 5.1 | 7.4 | 8.4 | 10.7 | 14.6 | 21.0 |
| static 0.05 | 6.3 | 6.4 | 6.9 | 9.4 | 12.2 | 14.8 |
| reference, h80 | 1.1 | 1.2 | 1.2 | 1.2 | 1.3 | 1.3 |

1. **The uniformly divided plate agrees with h80.** First d = 0.8 at 17.27 % against
   17.50 %, peak 539.9 against 537.5 MPa, damage in the box within 1.1 to 1.4 % up to
   15.9 % strain. A cell of 1.67 µm everywhere is therefore enough for this plate, and
   the cell size of the refined zone is not what limits the refined runs.
2. **Every locally refined run fails earlier than the coarse plate**, and the earlier
   the more of the plate is refined: 15.94 %, 15.47 % and 15.31 % at 24 %, 47 % and 55 %
   of the h20 elements divided, against 16.17 % (coarse) and 17.27 % (all divided). The
   error of the coarse plate in the fracture strain (1.1 % strain below the uniformly
   divided plate) grows to 1.3 to 2.0 % strain.
3. **The damage in the box is not closer to the fine plate either** (Table 4): from the
   first refinement on the refined runs lie farther from the uniformly divided plate
   than the coarse run does.
4. **The stress of the plate stays near the coarse level.** With half of the plate
   refined it is 527 to 530 MPa at 10 % strain, between the coarse plate (535.2 MPa) and
   the uniformly divided one (513.0 MPa) and closer to the former.
5. **The crack path stays that of the coarse plate**: straight below the hole in every
   refined run. The uniformly divided plate also breaks nearly straight below the hole;
   the inclined band of h80 is the one feature in which the two fine plates differ.
6. **The control separates the two possible causes.** The last mesh of the run with
   threshold 0.05, used from the first step and with the orientations sampled at its own
   quadrature points, reaches d = 0.8 at 15.62 %; the run that arrived at that mesh on the
   way reaches it at 15.47 %. Of the 1.80 % strain between that run and the uniformly
   divided plate, 1.65 % belongs to the mesh of two resolutions and 0.15 % (two load
   steps) to the change of the mesh during the run, the carried state included.

## 5. Why a fine zone in a coarse polycrystal fails early

**Table 5.** Strain of the strip 35 < x < 65 µm (per cent) at equal nominal strain, and
at the nominal strain at which the first node reaches d = 0.8 (interpolated between
snapshots; extrapolated by at most one snapshot interval for the uniformly divided run).

| run | at 5 % | at 10 % | at 14.06 % | at 15 % | at first d = 0.8 |
|---|---|---|---|---|---|
| coarse | 5.88 | 11.79 | 17.00 | 18.35 | 21.0 |
| dynamic, 0.10 | 5.88 | 11.82 | 17.11 | 18.54 | 20.8 |
| dynamic, 0.05 | 5.89 | 12.13 | 17.80 | 19.39 | 21.3 |
| dynamic, 0.03 | 6.00 | 12.39 | 18.08 | 19.70 | 20.6 |
| static 0.05 | 6.15 | 12.40 | 17.99 | 19.50 | 21.1 |
| uniform | 5.80 | 11.60 | 16.58 | 17.80 | 21.6 |
| reference, h80 | 5.77 | 11.53 | 16.45 | 17.65 | 22.1 |

The strip with the hole always strains more than the plate (factor 1.15 to 1.18 at 5 to
10 % strain in the plates of one resolution). In a plate whose strip is fine and whose
remainder is coarse the factor is 1.23 to 1.24 from 2.5 % strain on
(control, Figure 1 lower right), and a run that refines on the way moves from the coarse
curve to that curve as its zone grows.

The reason is in Table 3. The coarse polycrystal is stiffer than the fine one over the
whole plate, not only at the hole: 535 against 513 MPa at 10 % strain, 4.3 %. This is
the mesh dependence of the crystal-plasticity response that Part I measured on the plain
plate, and it has nothing to do with the damage. The plate is loaded in series along x,
so every cross-section carries the same force. Where the mesh is fine the material is
softer and has to strain more to carry it, and the hardening of this alloy is low: the
nominal stress of the coarse plate rises by 20 MPa between 10 and 13 % strain (535.2 to
555.6 MPa), a tangent of about 700 MPa [`derived` from the step history of the coarse
run], so a stress difference of 22 MPa
between the two resolutions corresponds to a strain difference of the order of 3 %
strain where the two were free to follow their own curves. The refined zone is not free,
and the difference found is smaller (0.8 % strain in the strip at 10 % nominal strain),
but it has the sign and the order that the fracture strains show.

The last column of Table 5 supports this reading: measured by the strain of its own
strip, the plate reaches d = 0.8 at 20.6 to 21.6 % in every run built on h20, a spread
of 1.0 % strain where the nominal strains spread over 2.0 %, and without the ordering
of the nominal strains. The refined zone fails at about the local strain at which the
fine plate fails; it gets there earlier because the coarse remainder of the plate hands
it more of the elongation.

Consequences:

- The mesh error of this plate has two parts: the resolution of the failing zone, and
  the stress response of the polycrystal everywhere. A local scheme repairs the first
  and makes the second visible, with the wrong sign for the fracture strain. This holds
  for the refinement during the run, for the mesh that is locally fine from the start
  (the control) and, by the same argument, for the patch of `docs/23`.
- The indicator is not the cause. Damage as the indicator does what was asked of it: the
  zone appears at the hole before the coarse plate has localized (at 3.4 % strain for
  threshold 0.05) and grows along the ligament. No indicator built on the failing zone
  can see an error that sits in the bulk stress.
- The transfer of the state is a small part (0.15 % strain).
- What would be needed on this plate: a starting mesh on which the stress-strain curve
  of the polycrystal is converged, with refinement for the failing zone on top; or an
  indicator that also marks the bulk error, which in a polycrystal marks every grain
  boundary and approaches the uniform refinement. Neither was run.
- §6 tests the reading on a plate where the bulk error is absent.

## 6. The same plate with J2 plasticity

A test of §5 by its opposite. The J2 plate of Part II has one material, so its stress
away from the hole cannot depend on the mesh; if §5 is right, a mesh of two resolutions
is sound here and the scheme has only its own errors.

Deck `decks/pfd_study/j2/dynamic_h20.i`: the J2 base case of Part II on mesh h20
(piecewise hardening law fitted in Part II, finite strain, AT2 damage with plastic-work
driving force and threshold W_c = 200 MPa, Gc = 385.515 MPa µm at l0 = 5 µm
[`calibrated`, Part II, ledger row `pfd-j2-wc200`]), 256 steps to 20 %, every run ends
at d = 0.95. Indicator and comparison as in §2; there is no h80 run at this revision, the
reference is the uniformly divided plate. Runs: coarse; refined during the run at
thresholds 0.05, 0.02 and 0.01 with one ring; at 0.01 with three rings; the control (last
mesh of the 0.01 run from the first step); all elements divided. The coarse run was
made first and alone; it reproduces Part II (first d = 0.8 at 17.34 %, peak 569.9 MPa).

**Table 6.** J2 plate. Compute host, Torch CPU, two threads per run; at most two runs
side by side. Tier 2.

| run | elements at the end | h20 elements divided | first refinement | first node at d = 0.8 | largest nominal stress | end of the run | wall time |
|---|---|---|---|---|---|---|---|
| coarse | 308 | 0 | | 17.34 % | 569.9 MPa at 13.75 % | 20.00 % (end of the path) | 253 s |
| dynamic, 0.05 | 1,752 | 162 (53 %) | 12.27 % | 16.64 % | 562.5 MPa at 13.05 % | 18.20 % | 945 s |
| dynamic, 0.02 | 1,752 | 162 (53 %) | 10.31 % | 16.33 % | 560.9 MPa at 12.81 % | 17.66 % (mechanics failure at d = 0.94) | 941 s |
| dynamic, 0.01 | 1,752 | 162 (53 %) | 3.36 % | 16.09 % | 559.1 MPa at 12.89 % | 17.73 % | 1,229 s |
| dynamic, 0.01, 3 rings | 2,092 | 208 (68 %) | 3.36 % | 15.47 % | 552.5 MPa at 12.42 % | 16.80 % | 1,303 s |
| static 0.01 | 1,752 | 162 (53 %) | from the start | 15.31 % | 552.4 MPa at 12.27 % | 16.56 % | 1,641 s |
| uniform | 2,772 | 308 (100 %) | from the start | 15.23 % | 550.1 MPa at 12.11 % | 16.56 % | 2,521 s |

**Table 7.** J2 plate: damage in the box against the uniformly divided plate at equal
nominal strain, relative L2 difference in per cent.

| run | 5 % | 10 % | 12.5 % | 14.06 % | 15 % |
|---|---|---|---|---|---|
| coarse | 6.9 | 18.7 | 49.1 | 57.2 | 49.6 |
| dynamic, 0.05 | 6.9 | 18.0 | 43.9 | 45.5 | 36.9 |
| dynamic, 0.02 | 6.9 | 18.0 | 35.2 | 37.5 | 29.7 |
| dynamic, 0.01 | 5.7 | 6.8 | 26.8 | 30.5 | 24.9 |
| dynamic, 0.01, 3 rings | 4.5 | 7.8 | 14.5 | 10.2 | 6.7 |
| static 0.01 | 0.1 | 1.1 | 5.9 | 3.1 | 1.8 |

![J2 plate](../figures/pfd/dynamic_h20_j2.png)

**Figure 2.** J2 plate, as Figure 1; the difference of the damage is taken against the
uniformly divided plate. Animation of the run with threshold 0.01 and three rings:
`figures/pfd/dynamic_h20_j2.gif`.

1. **The stress of the plate does not depend on the mesh before the damage acts**: 537.1
   (coarse) against 533.7 MPa (all divided) at 10 % strain, 0.6 %, where the polycrystal
   differs by 4.3 %. The mesh dependence is in the failing zone: the fine plate reaches
   d = 0.8 at 15.23 %, the coarse one at 17.34 %, the opposite order to the polycrystal.
2. **A mesh of two resolutions is sound here.** The control (53 % of the h20 elements
   divided, from the first step) reaches d = 0.8 at 15.31 % against 15.23 %, with the
   peak stress within 0.4 % and the damage within 6 %. On the polycrystal the same kind
   of control was 1.65 % strain early. This is the contrast §5 predicts.
3. **Refined on the way, the run moves toward the fine plate, never away from it**, and
   the further the earlier it refines: 16.64 %, 16.33 % and 16.09 % for a first
   refinement at 12.3 %, 10.3 % and 3.4 % strain, which is 33 %, 48 % and 59 % of the
   2.11 % strain between the coarse and the uniformly divided plate.
4. **The rest is the lag of the zone behind the damage.** All three runs end on the
   same mesh as the control, which is within 0.08 % strain of the fine plate, so the
   remaining 0.8 % belongs to the way there: with one ring the zone grows only where the
   damage has already run ahead on coarse elements, and every newly divided element
   starts with the plastic work of the coarse mesh. With three rings at the same
   threshold the zone leads the damage: d = 0.8 at 15.47 % (89 % of the difference),
   peak stress within 0.5 %, damage within 15 % at the peak and 7 % at 15 % strain, with
   2,092 elements and half the wall time of the uniformly divided plate.
5. **The threshold has to fire on the coarse mesh before the fine solution departs.** In
   the coarse run the excess reaches 0.05 at 12.3 % strain; in the uniformly divided run
   it does so at 9.5 %, and that plate peaks at 12.1 %. An indicator read from a coarse
   solution is late by construction, and the rings are what compensates for it.

The three-ring run was made for the J2 plate only. On the polycrystal the rings would
enlarge the fine zone and, by §5, move the failure earlier still.

## 7. Cost

Tables 1 and 6. On the J2 plate the run with three rings takes 1,303 s against 2,521 s
for the uniformly divided plate and 253 s for the coarse one. On the polycrystal plate
the refined runs, which end at d = 0.95, take 2 to 3 times the coarse plate
and a sixth to a quarter of the h80 plate (1,050 to 1,445 s against 539 s and 6,461 s;
4,559 s for h80 up to its last accepted step). The
wall time of a refined run is dominated by its last segment: with threshold 0.10 the
five segments up to step 200 take 505 s and the five steps after it 632 s. The control
(1,676 elements from the first step) takes 1,871 s, the run that reaches the same mesh
on the way 1,050 s. The uniformly divided plate took 1.7 times the time of h80 up to
the last accepted step, with fewer elements; it ran beside four other runs and h80
beside one, so the two times are not a measure of the two meshes.

## 8. Limits

- One plate, one grain realization, one starting mesh; thresholds 0.10, 0.05 and 0.03,
  one ring of neighbors, one level of 1:3 on the polycrystal. A starting mesh h40 was
  not run. The number of rings was varied once, on the J2 plate (1 and 3).
- The J2 plate has no run on mesh h80 at this revision; its reference is the uniformly
  divided plate (1.67 µm).
- The orientation of a quadrature point in a zone refined during the run is that of the
  nearest quadrature point of the h20 element, so the grain boundaries keep the
  resolution of h20 there; the control and the uniformly divided run sample the grain
  file at their own quadrature points. The 0.15 % strain of result 6 contains this
  difference together with the carried history.
- The mean in the measure `excess` is taken over the nodes of the mesh of the time, so
  it moves toward the values of the refined zone as the zone grows (PINNACLE
  `docs/physics/dynamic_refinement.md`, Limits).
- The explanation of §5 rests on the strain of one strip and on the control; the stress
  response was not separated further (for example by a run with the bulk fine and the
  zone coarse).
- Field snapshots of a refined run are written when the run ends; a run that is stopped
  has its step history and its refinement table only.
- Past separation the mechanics solve on a refined crystal-plasticity mesh is slow (§3);
  the refined runs end at d = 0.95.
