# 31. A crack that runs along a weak band (case B2, second part)

Made 2026-12-14 with PINNACLE branch `feat/twin-boundary-fracture` at 76984c2 on the
workstation (the two runs with 0.42 µm elements on the compute host, source of ab1213d;
the block solve used here is the same in both). This document belongs to
`docs/17_twin_boundary_fracture_research_plan.md` §8 (case B2) and follows
`docs/26_weak_band_width_check.md`, which left the propagating crack open (its §5).

**State: run** (ledger row `twin-B2-propagation`). Steps:
`docs/reproduce_twin.md` §14.

**Tier (PROJECT_GUIDELINES §5):** Tier 2: PINNACLE runs against each other (band against
bulk, four element sizes) and against the one-dimensional value of `docs/26`, which is
itself a tier 2 result. No measured datum.

## 1. Question

`docs/26` found that the weak band of the plates B1 and B7 (smooth profile, width
l0 = 5 µm, multiplier 0.25 at its center) has an apparent fracture energy of 0.48 of the
bulk value for a crack at rest, in one dimension. Does a crack that runs along the band
find that value: at which load does it run, compared with the same strip without the
band, and how does the answer depend on the elements along the crack path?

## 2. Set-up

The upper half of a strip of 300 × 100 µm, plane strain, with a pre-crack of 75 µm on
its middle line (damage held at 1 on the nodes of that part of the line). The middle
line is a symmetry line (no normal displacement); the upper edge is displaced normal to
the line by Δ and held in the direction of the line; the end far from the pre-crack is
held in the direction of the line. Far ahead of the tip the strip is in uniaxial strain,
far behind it is unloaded, so that an advance of the crack by a length a releases the
elastic energy of a length a of the loaded strip:

    G = 2 H w = σ_far Δ,        w = σ_far Δ / (2 H),   H = 50 µm,

with σ_far the stress normal to the line far ahead of the tip, read from the run (it
includes the damage that AT2 produces everywhere under load). The load at which the
crack runs therefore measures the fracture energy the crack finds on its path, per unit
of crack area of the whole strip.

| quantity | value | provenance |
|---|---|---|
| E, ν | 48,490 MPa, 0.2897, isotropic | as in case B7a (`derived` there from C11, C12 of (hu 2026 microcrack) Table 1) |
| Gc (bulk), l0 | 1.2 MPa µm, 5 µm | as in case B1 (`assumed` there; l0 `reported_table` there) |
| band | smooth profile, width 5 µm = l0, multiplier 0.25, on the middle line | the band of the plates B1 and B7 (`docs/26` §2) |
| damage model | AT2, no threshold, history field; damage degrades the whole stiffness (no split) | as in case B1 |
| viscosity of the damage | 0.001 MPa s; one run with 0.00025 MPa s | `assumed`; second value for the rate dependence |
| loading | Δ raised at 0.012 µm/s from a value below the start of growth, steps of 0.02 s; one run started at a lower load | `assumed` |
| elements at the crack | 2.5 µm and 1.25 µm (uniform meshes of 120 × 20 and 240 × 40), 0.83 µm and 0.42 µm (the same meshes divided 1:3 for y < 10 µm); linear elements, 2 × 2 Gauss, as in every plate of the twin studies (2.5 µm is the mesh of plate B1) | variable of the series |

Displacement and damage are one block solve (`pf_fem_transient`, `stress_divergence`
with `damage_variable`): the stiffness is degraded by the damage. The staggered route
with this elastic kernel drives the damage from the elastic energy and does not degrade
the stiffness (a first trial showed a linear reaction and a pre-crack that did not
open); it is the route of case B1, which is a one-way check by design.

Deck: `decks/twin/B2_weak_band_crack_propagation.i` (the band, 0.83 µm);
`scripts/twin_b2_propagation_check.py` writes one copy per run and evaluates them.

## 3. What is read from a run

- **Crack tip**: the last point of the middle line with d ≥ 0.95, interpolated between
  nodes.
- **G at the start of growth**: G = σ_far Δ when the tip is 2 µm past the pre-crack.
- **G for a tip at rest**: the straight line through tip speed against G, while the tip
  is 5 to 25 µm past the pre-crack, extended to zero speed. It removes the part of G
  that the viscosity of the damage takes at the speed of the run.
- **Surface energy made**: 2 ∫ Gc s(y) [d²/(2 l0) + (l0/2) |∇d|²] dy across the line,
  15 µm behind the tip, less the same integral far ahead of the tip (x = 250 µm), where
  the strip carries the homogeneous damage of the load. It is what the crack has
  written into the damage field per unit of advance.

## 4. Result

Eight runs of the series and two checks. Workstation, NumPy, float64, two threads per
run, two to four runs side by side (175 to 2,851 s each); the two runs on 0.42 µm
elements on the compute host with four threads (3,604 s and 3,111 s). All steps of all
runs converged (at most 19 Newton iterations).

G in MPa µm (Gc of the bulk is 1.2):

| elements at the crack | nodes | run | G at the start of growth | G for a tip at rest | surface energy made |
|---|---|---|---|---|---|
| 2.5 µm (h = l0/2) | 2,541 | bulk | 1.459 | 1.395 | 1.378 |
| | | band | 1.076 | 1.027 | 0.940 |
| 1.25 µm (l0/4) | 9,881 | bulk | 1.281 | 1.234 | 1.306 |
| | | band | 0.829 | 0.791 | 0.799 |
| 0.83 µm (l0/6) | 7,230 | bulk | 1.231 | 1.196 | 1.281 |
| | | band | 0.734 | 0.699 | 0.732 |
| 0.42 µm (l0/12) | 26,938 | bulk | 1.181 | 1.142 | 1.186 |
| | | band | 0.647 | 0.615 | 0.642 |

Band over bulk:

| elements at the crack | G at the start of growth | G for a tip at rest | surface energy made |
|---|---|---|---|
| 2.5 µm | 0.737 | 0.736 | 0.682 |
| 1.25 µm | 0.647 | 0.641 | 0.611 |
| 0.83 µm | 0.596 | 0.584 | 0.571 |
| 0.42 µm | 0.548 | 0.538 | 0.541 |
| zero size, straight line through all four | 0.504 | | |
| zero size, straight line through the three finest | 0.490 | | |
| crack at rest, one dimension (`docs/26`) | 0.483 | | |

![Strip](../figures/twin/B2_weak_band_crack_propagation.png)

Figure: damage in the strip with the band and without it (0.83 µm elements) when the
crack starts and at the end of the run; below, the stress far ahead of the tip against
the elongation (the load curve of the case; the first steps show the homogeneous damage
settling), the place of the tip against G for all runs, and the ratio band over bulk
against the element size. Animation of the run with the band:
`figures/twin/B2_weak_band_crack_propagation.gif`.

1. **The crack runs along the band at a lower load than in the bulk, and the ratio
   depends strongly on the elements along the path**: 0.74 at two elements per l0, 0.65
   at four, 0.60 at six, 0.55 at twelve. The three ways of reading it agree within 0.06
   and within 0.01 on the finest mesh.
2. **With the element size the ratio goes to the value of the crack at rest.** G at the
   start of growth is a straight line in the element size within 0.008 MPa µm for both
   runs (band 0.564 + 0.206 h, bulk 1.120 + 0.134 h, h in µm). At zero size the ratio is
   0.50 (0.49 from the three finest sizes), against 0.483 for the crack at rest. The
   propagating crack therefore finds the apparent fracture energy of `docs/26`; what the
   mesh adds is not the same for the two.
3. **The mesh adds more to the band than to the bulk**: 0.21 to 0.22 MPa µm per µm of
   element against 0.12 to 0.13. Relative to the values at zero size that is 36 to 40 %
   per µm for the band and 11 to 12 % per µm for the bulk. The damage profile across a
   crack in the band is steeper (d = 0.63 at 2.5 µm from the line against 0.78 in the
   bulk, 15 µm behind the tip on 0.83 µm elements), so the same elements resolve it
   less well.
4. **On the mesh of plate B1 the band is 0.74 of the bulk, not 0.25 and not 0.48.**
   There (2.5 µm, l0 = 5 µm) the bulk needs 1.22 Gc and the band 0.90 Gc. The plates of
   case B7 have the same two elements per l0 (1 µm, l0 = 2 µm). Three numbers describe
   one band: the written multiplier (0.25), the apparent fracture energy of a resolved
   crack (0.48), and the ratio of the loads at which a crack runs on the mesh used.
5. **Absolute values.** At zero element size the bulk gives G = 1.12 to 1.13 MPa µm,
   0.93 to 0.94 Gc, and the band 0.55 to 0.56 MPa µm, 0.95 to 0.97 of its value at rest
   (0.483 × 1.2 = 0.58). Both are below the surface energy of a crack in undamaged
   material because AT2 has no threshold: the loaded strip is damaged everywhere before
   the crack arrives (d of about 0.12 in the bulk run and 0.07 outside the band in the
   band run on 0.83 µm elements at the start of growth), and that part of the surface
   energy is already paid.

Checks:

- **Viscosity.** With a quarter of the viscosity (band, 0.83 µm) G at the start of
  growth is 0.722 against 0.734 (−1.6 %) and G for a tip at rest 0.701 against 0.699.
  The tip speed at equal G hardly changes; it is set by the step, not by the viscosity.
- **Starting load.** The band run on 2.5 µm elements started at Δ = 0.024 µm instead of
  0.030 µm gives 1.072 against 1.076 at the start of growth (−0.3 %), 0.987 against
  1.027 for a tip at rest (−3.9 %) and 0.916 against 0.940 for the surface energy made
  (−2.6 %). The start of growth is the robust reading; the other two depend on the
  stretch of the path they are taken from at the level of a few per cent.

## 5. What follows for the other cases

- The damage values of cases B1, B7a, B7b and B7c are those of their decks and do not
  change. Their reading does: where those documents say that a twin boundary carries
  "0.25 of the bulk fracture energy", a crack along that boundary on those meshes needs
  about three quarters of the load of a crack in the bulk.
- A deck that should represent a boundary of a given toughness for a running crack has
  to resolve the band (the ratio is within 0.07 of its limit only from twelve elements
  per l0) or take the mesh into the calibration. The multiplier table of `docs/26`
  gives the resolved value only.
- A local refinement along the boundary changes the effective toughness of the boundary
  relative to the bulk (from 0.74 toward 0.5 here). In the runs refined during the run
  (`docs/27`) this is a second reason, beside the resolution of the twin boundary, why
  the damage on the boundary depends on the mesh.

## 6. Limits

- One band (smooth, width l0, multiplier 0.25), one damage length, isotropic elasticity,
  no twin and no slip. The crack is held on the band by symmetry: it cannot leave it, so
  the competition between a path along the band and a path through the bulk (an
  inclined band, case B1 as posed in `docs/17` §8) is not measured.
- The element size was varied along the path and across it together (square elements).
- G is read from the stress far ahead of the tip. The strip is 10 l0 high and 60 l0
  long; the tip was followed over 15 to 150 µm, with the far end at 300 µm.
- The damage is not bounded: the largest nodal value is 1.035 on 2.5 µm elements and
  1.002 to 1.007 on 0.42 µm.
- The runs cut their steps while the crack runs, so they end before the last load of
  their deck (`n_steps` counts steps); what is read lies inside the stretch they
  covered.
- Tier 3 against (hansendorr 2019 interface) remains open: the paper is not held
  (`docs/26`, header).
