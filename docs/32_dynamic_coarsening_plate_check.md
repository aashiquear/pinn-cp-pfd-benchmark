# 32. The fine mesh taken back during the run (case C1e)

Made 2026-12-14 with PINNACLE branch `feat/twin-boundary-fracture` at f8bc34f (Phase 64,
ADR 0082, commit ff58a52: `dynamic_refinement` with `coarsen_threshold`, `coarsen_after`,
`coarsen_min_fraction`, `coarsen_hold_field`, `coarsen_hold_value`). This document belongs
to Route 4 of `docs/17_twin_boundary_fracture_research_plan.md` (§9, item 26) and follows
`docs/27_twin_plate_refined_during_the_run.md` (case C1c), where the lamella plate was
refined during the run where the twin order parameter varies.

**State: run on the workstation** (ledger rows `twin-C1e` and `twin-C1c-rerun`); command
in `docs/reproduce_twin.md` §16.

**Tier (PROJECT_GUIDELINES §5): 2.** The run with coarsening against the run without it
and against the plate with every element divided, same code. The comparison measures the
error of the scheme, not of the model.

## 1. Question

Case C1c divides the elements in which the twin order parameter varies and keeps them
divided until the end of the run. The author asked (2026-12-14) for the way back: once a
twin boundary has left a region and nothing there asks for the fine mesh any more, the
divided elements should become one element again, so that the fine zone follows the
boundary and the element count does not only grow. Does the run with that rule give the
fields and the failure of the run without it, and how many elements does it save on the
lamella plate?

## 2. The rule

A divided element of the starting mesh is joined again when all of the following hold
(PINNACLE ADR 0082):

1. the indicator (here the variation of the order parameter `eta` over the element) has
   been below `coarsen_threshold` in each of its parts at `coarsen_after` checks in a row;
2. it is not within the rings (`layers`) of an element that is still above the refinement
   threshold, so the transition zone around a boundary stays;
3. the hold field is below its value in every part (`coarsen_hold_field = d`,
   `coarsen_hold_value = 0.3`: an element that carries damage is never joined, because
   the damage length needs the fine mesh after the boundary has gone);
4. the elements that could be joined at this check are at least `coarsen_min_fraction` of
   the starting mesh, so the mesh is not rebuilt for a handful of elements.

The state returns by the rules of the refinement: shared nodes keep their values, a
quadrature point of the joined element takes the state of the nearest point of the former
parts. Nothing is averaged. The band between `coarsen_threshold` and `threshold` is a
hysteresis: an element is not divided and joined in turns.

## 3. Set-up

The deck of case B7a (`decks/twin/B7a_mg_twin_lamella_damage.i`), unchanged in material,
load and steps, as in case C1c.
`scripts/twin_dynamic_refinement_check.py` writes the deck of the refined run with the
five keys added (`results/twin/C1c_dynamic_coarsen.i`):

| key | value | provenance |
|---|---|---|
| `indicator`, `measure` | `eta`, `variation` | as case C1c |
| `threshold`, `layers` | 0.15, 2 | as case C1c |
| `check_every` | 1 | as case C1c |
| `coarsen_threshold` | 0.03 | assumed (a fifth of the refinement threshold) |
| `coarsen_after` | 3 | assumed |
| `coarsen_min_fraction` | 0.02 | assumed (48 of 2,400 elements) |
| `coarsen_hold_field`, `coarsen_hold_value` | `d`, 0.3 | assumed |

The three runs of case C1c (coarse, refined, every element divided) were repeated with the
same PINNACLE revision, so that the four runs share the code. The repeated runs give the
numbers of `docs/27` §3 to six digits (the block assembly of Phase 66 adds its terms in
another order); `docs/27` keeps its numbers and wall times.

## 4. Result

**Table 1.** Changes of the mesh. 2,400 starting elements of 1 µm; a divided element
becomes nine.

| after step | time (s) | divided starting elements | joined again at this change | elements |
|---|---|---|---|---|
| start | 0 | 0 | | 2,400 |
| 1 | 0.05 | 874 | 0 | 10,164 |
| 11 | 0.55 | 886 | 0 | 10,252 |
| 21 | 0.925 | 817 | 69 | 10,055 |
| 23 | 0.975 | 769 | 48 | 9,912 |

The run ends at 1.0 s after 24 steps (16 steps of 0.05 s and 8 of 0.025 s, as in the
refined run of case C1c).

Without coarsening the run ends on 10,252 elements; the plate with every element divided
has 21,600.

**Table 2.** The run with coarsening against the run without it. Differences from the
plate with every element divided are taken at 0.7 s, as in `docs/27`.

| quantity | with coarsening | without | every element divided |
|---|---|---|---|
| damage, relative L2 difference, whole plate | 0.0429 | 0.0429 | |
| damage, largest difference | 0.0170 | 0.0170 | |
| order parameter, relative L2 difference | 0.0032 | 0.0031 | |
| mean axial stress at 0.7 s (MPa) | 209.798 | 209.798 | 209.909 |
| damage on the twin boundary at 0.7 s | 0.0672 | 0.0672 | 0.0652 |
| peak mean axial stress (MPa) | 219.320 | 219.315 | 218.665 |
| time at which the largest damage reaches 0.95 (s) | 0.850 | 0.850 | 0.825 |
| largest damage at the end | 1.00365 | 1.00365 | 1.00371 |
| elements at the end | 9,912 | 10,252 | 21,600 |
| steps converged | 24 of 24 | 24 of 24 | 24 of 24 |
| largest number of Newton iterations in a step | 8 | 8 | 7 |

![Figure 1](../figures/twin/C1c_dynamic_coarsen_refinement.png)

**Figure 1.** Case C1e. Damage at 0.7 s (top) and at 1 s (bottom) on the mesh of 1 µm, in
the run refined during the run with coarsening (mesh drawn) and on the plate with every
element divided; the lines are the twin boundaries (order parameter 1/2). Right: mean
axial stress against mean axial strain, and the largest damage and the number of elements
of the refined run against time. Animation of the refined run with the mesh of the time:
`figures/twin/C1c_dynamic_coarsen_refinement.gif`.

## 5. Findings

1. **The way back does not change the result.** Up to the first joining (after step 21) the two
   refined runs are the same run. After it the peak stress differs by 0.004 MPa (2 parts
   in 100,000) and the largest damage at the end in the seventh digit. The joined elements
   carried a uniform state, so the rule that a quadrature point takes the state of the
   nearest former point loses nothing.
2. **On this plate it saves little: 117 of 886 divided elements (13 %), 340 of 10,252
   elements (3.3 %), and only in the last three of 24 steps.** The reason is the case, not
   the rule. The lamella is there from the first step and its two boundaries stay where
   they are; they only move by a few µm while the lamella thickens. The fine zone of case
   C1c is already the zone of the two boundaries with their rings (the middle of the
   lamella is coarse from the start), so there is no region that a boundary has left. The
   elements joined late in the run lie inside the lamella at the two free edges, where
   the boundaries moved apart (Figure 1, bottom, the two dark patches inside the fine
   band).
3. **The saving comes with a boundary that travels.** The verification of the rule in
   PINNACLE is a strip in which a held shear drives a twin boundary through 15 % of the
   height (example `twin_boundary_shear_strip_2d_dynamic_coarsening.i`, closed form for
   the twin thickness): the fine zone follows the boundary, 13 to 16 of 67 starting
   elements are divided at any time against 24 at the end without coarsening, the run
   ends on 207 elements against 271 (603 with every element divided), and the twin
   thickness is 0.45241 with and without coarsening (closed form 0.45261; 200 linear
   elements give 0.45263). A twin that nucleates and crosses a grain during the run is
   the case in which the rule pays on a plate; that case is not run here (§6).
4. **The damage hold is needed.** Without `coarsen_hold_field` the elements behind a
   boundary that carries damage would be joined as soon as the order parameter is uniform
   there, and the damage band (length 2 µm in this deck) would be left on elements of
   1 µm, which case C1c showed to be too coarse (35 % in L2). The hold excludes every
   element with damage of 0.3 or more from joining.
5. **Wall time is not reported.** The four runs of this session shared the workstation
   with other runs (the refined run without coarsening took 2,088 s here and 509 s on the
   compute host in `docs/27`). With 3.3 % fewer elements in three of 24 steps the saving
   in time on this plate is below 1 % in any case.

## 6. Limits and open points

- One case, one set of the three assumed values (0.03, 3 checks, 0.02). They were not
  varied.
- The plate in which a twin nucleates and grows across a grain (the deck of case B7c with
  refinement during the run) is the natural second case; it needs the author's go-ahead
  as a run of its own.
- A point of the joined element takes the state of the nearest former point. For a state
  that varies inside the element (plastic slip in the plate with slip, case C1d) that is
  a loss; the rule joins only elements in which the indicator is uniform, but the
  indicator here is the order parameter, not the slip. Case C1d was not run with
  coarsening.

## 7. Files

| what | where |
|---|---|
| source deck | `decks/twin/B7a_mg_twin_lamella_damage.i` |
| written decks | `results/twin/C1c_dynamic_coarsen.i` (and the three of case C1c) |
| script | `scripts/twin_dynamic_refinement_check.py` (`--tag coarsen --coarsen-threshold 0.03 --coarsen-after 3 --coarsen-min-fraction 0.02 --coarsen-hold d 0.3`) |
| summary | `results/twin/C1c_coarsen_summary.csv`; mesh changes `results/twin/C1c_dynamic_coarsen/dynamic_refinement.csv` |
| repeated runs of case C1c | `results/twin/C1c_summary_rerun_f8bc34f.csv` |
| figure, animation | `figures/twin/C1c_dynamic_coarsen_refinement.png`, `.gif` |
