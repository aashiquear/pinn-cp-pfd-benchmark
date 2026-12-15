# 36. The crack of case B2 on a cohesive interface (case B10, first part)

Made 2026-12-15 with PINNACLE branch `feat/twin-boundary-fracture`, at 5f3bafa
(Phase 69, ADR 0085: `[Mesh] split_boxes`, BC `cohesive_interface`), on the
workstation. This document belongs to `docs/17_twin_boundary_fracture_research_plan.md`
§8 (case B10) and item 28, step 6 (piece C). It follows
`docs/31_weak_band_crack_propagation_check.md`, whose strip it repeats.

**State: run** (ledger row `twin-B10-cohesive-strip`). Steps: `docs/reproduce_twin.md`
§19. The second half of case B10 as planned (the plates of cases B1 and B4, where the
interface is inclined to the mesh) is not run: see section 6.

**Tier (PROJECT_GUIDELINES §5):** Tier 2: PINNACLE runs against a closed form (the load
at which the energy of the strip equals the fracture energy) and against the PINNACLE
runs of `docs/31`. No published simulation and no measured datum.

## 1. Question

`docs/31` found that the weak band of the phase-field damage (multiplier 0.25 at its
center, width l0 = 5 µm) is run by a crack at 0.55 to 0.74 of the load of the bulk,
depending on the elements on the path, and at 0.48 for elements of zero size. The energy
written for the band, 0.25 of the bulk value, is not the energy the crack finds. The
alternative of the literature for a boundary whose place is known is an interface
element with a traction-separation law (`docs/17` §6, routes F3 and F4; (paggi 2017
impinging), (grilli 2021 cohesive)). PINNACLE has one since Phase 69. On the strip of
case B2: does the crack run at the fracture energy written for the interface, on which
elements, and what does a run cost?

## 2. Set-up

The strip of `docs/31` §2, meshed whole: 300 × 100 µm, plane strain, a pre-crack of
75 µm on the middle line, the two edges displaced by +Δ and −Δ normal to the line and
held along it, the end far from the pre-crack held along the line. The nodes of the
middle line are doubled (`[Mesh] split_boxes`: the lower half is one side) and a
bilinear traction-separation law acts between the two sides; the pairs of the pre-crack
start separated. The bulk is elastic: there is no damage field.

Far ahead of the tip the strip is in uniaxial strain, far behind it is unloaded, so the
energy released per unit of advance is that of the strip far ahead, G = σ_far Δ, for any
length of the crack and of the process zone. With the stiffness k0 of the rising branch
of the law in series with the strip,

    σ_far = K · 2Δ,    1/K = 2H/M + 1/k0,    M = E (1 − ν) / ((1 + ν)(1 − 2ν)),

the crack runs when G equals the fracture energy Γ of the interface:
Δ = 0.01541 µm, σ_far = 19.47 MPa (H = 50 µm, M = 63,494 MPa, k0 = 133,333 MPa/µm).

| quantity | value | provenance |
|---|---|---|
| E, ν | 48,490 MPa, 0.2897, isotropic | as in case B2 (`derived` in case B7a from C11, C12 of (hu 2026 microcrack) Table 1) |
| fracture energy of the interface Γ | 0.3 MPa µm | 0.25 of the bulk value 1.2 MPa µm of case B2: the multiplier written for the band there (`assumed`) |
| strength | 40 MPa; one run with 60 MPa | `assumed`: about twice σ_far at the critical load, so that the interface far ahead stays intact |
| stiffness of the rising branch | 133,333 MPa/µm (peak at 1/50 of the final opening 0.015 µm) | default of the condition (`assumed`) |
| shear ratio | 1 | default; the loading is in opening |
| relaxation time of the damage | 0.0005 s; one run with 0.00025 s | `assumed`, numerical (section 3) |
| loading | Δ raised at 0.003 µm/s from 0.0145 µm (G = 0.266 MPa µm) in 50 steps of 0.02 s | `assumed` |
| elements at the interface | 2.5 µm and 1.25 µm (uniform meshes of 120 × 40 and 240 × 80), 0.83 µm (the first mesh divided 1:3 for \|y\| < 10 µm); linear elements, 2 × 2 Gauss | variable of the series; the sizes of `docs/31` without the finest |

The process zone at the tip is about E′Γ/strength² = 10 µm long with E′ = E/(1 − ν²)
(`derived`; 4.4 µm at 60 MPa): 4, 8 and 12 node pairs on the three meshes.

Deck: `decks/twin/B10_cohesive_interface_crack_propagation.i` (0.83 µm);
`scripts/twin_b10_cohesive_check.py` writes one copy per run and evaluates them.

## 3. A crack in this strip needs a rate

A first trial without a relaxation time stopped at Δ = 0.018 µm with step cutbacks down
to 2.5·10⁻⁸ s. This is the problem, not the solver: the energy release rate of the strip
does not depend on the crack length, so above the critical load there is no equilibrium
with a partial crack, and a rate-independent law lets the crack cross the strip within
one load step. The runs of `docs/31` have the viscosity of the damage for the same
reason. The condition has a relaxation time for it: the damage of a node pair follows
its value of the law with a delay, dD/dt = (D(κ) − D)/τ. The crack then advances at a
speed that grows with the excess of G over Γ. Its effect on the result is measured by
the run with half the value.

## 4. What is read from a run

- **Crack tip**: the last point of the interface whose normal opening is at least the
  final opening of the law (2Γ/strength), interpolated between node pairs.
- **G** = σ_far Δ, with σ_far from the displacement of the nodes at the end far from the
  pre-crack and Δ the displacement of an edge.
- **G at first motion**: G when the tip is 0.25 µm past the pre-crack.
- **G at the start of growth**, as in `docs/31`: G when the tip is 2 µm past.
- **G for a tip at rest**, as in `docs/31`: the straight line through tip speed against G
  while the tip is 5 to 25 µm past, extended to zero speed.
- **Energy dissipated per unit of advance** in that window, from the column
  `gb_dissipated_energy` of the step history (work of the tractions less the change of
  the stored energy of the interface).

## 5. Result

Five runs. Workstation, NumPy, float64, two threads; the first run (0.83 µm) beside a
test run of PINNACLE on two threads, the other four one after another. All steps of all
runs converged, with at most 7 Newton iterations.

G in MPa µm; the fracture energy of the interface is 0.300:

| elements at the interface | nodes | strength (MPa) | τ (s) | G at first motion | G at the start of growth | energy dissipated per advance | wall (s) |
|---|---|---|---|---|---|---|---|
| 2.5 µm | 5,082 | 40 | 0.0005 | 0.3035 | 0.3128 | 0.328 | 46 |
| 1.25 µm | 19,762 | 40 | 0.0005 | 0.3043 | 0.3096 | 0.323 | 259 |
| 0.83 µm | 14,460 | 40 | 0.0005 | 0.3045 | 0.3095 | 0.323 | 182 |
| 0.83 µm | 14,460 | 40 | 0.00025 | 0.3029 | 0.3070 | 0.318 | 177 |
| 0.83 µm | 14,460 | 60 | 0.0005 | 0.3062 | 0.3167 | 0.350 | 126 |

The same strip with the weak band of the phase-field damage (`docs/31`, Table of §4;
half the strip, damage viscosity 0.001 MPa s), for comparison:

| elements on the path | interface energy written | G at the start of growth, band | over the written value | G at the start of growth, cohesive interface | over the written value | wall, band (s) | wall, interface (s) |
|---|---|---|---|---|---|---|---|
| 2.5 µm | 0.300 | 1.076 | 3.59 | 0.3128 | 1.043 | 505 | 46 |
| 1.25 µm | 0.300 | 0.829 | 2.76 | 0.3096 | 1.032 | 1,214 | 259 |
| 0.83 µm | 0.300 | 0.734 | 2.45 | 0.3095 | 1.032 | 1,626 | 182 |
| 0.42 µm | 0.300 | 0.647 | 2.16 | not run | | 3,604 (compute host) | |

![Strip](../figures/twin/B10_cohesive_interface_crack_propagation.png)

Figure: the strip with the cohesive interface (0.83 µm elements) at the start of growth
and at the end of the run, colored by the stress normal to the interface, displacement
magnified 300 times, with the opening along the interface; below, the load curve with
the closed-form point, the advance of the tip against G for the five runs, and G at the
start of growth over the written interface energy for the interface and for the band
of `docs/31`. Animation: `figures/twin/B10_cohesive_interface_crack_propagation.gif`.

1. **The crack runs at the fracture energy written for the interface.** The tip leaves
   the pre-crack at G = 0.303 to 0.306 MPa µm, 1.0 to 2.1 % above 0.300, in all five
   runs, and is 2 µm past it at 0.307 to 0.317 (2.3 to 5.6 % above). The stress far
   ahead at the start of growth is 19.8 to 20.0 MPa against 19.47 MPa of the closed
   form (19.50 MPa at 60 MPa strength), and stays below 22.2 MPa to the end of the runs:
   the interface far ahead of the tip stays intact.
2. **The element size on the path hardly matters**: G at the start of growth is 0.3128,
   0.3096 and 0.3095 on 2.5, 1.25 and 0.83 µm, a spread of 1 %, with 4 to 12 node pairs
   in the process zone. With the weak band it falls from 1.076 to 0.734 on the same
   three sizes (32 %).
3. **What is left above the fracture energy is the rate.** With half the relaxation
   time G at the start of growth falls from 0.3095 to 0.3070; a straight line through
   the two values gives 0.3045 for a relaxation time of zero, 1.5 % above the fracture
   energy. The energy dissipated per unit of advance, 0.318 to 0.328 (0.350 at 60 MPa),
   lies inside the range of G of the window in which it is taken (0.314 to 0.343; 0.329
   to 0.378 at 60 MPa): the delay adds 6 to 9 % to the fracture energy at the speeds of
   these runs (17 % at 60 MPa).
4. **The strength changes the speed, not the load.** At 60 MPa the tip leaves the
   pre-crack at 0.3062 and then advances at less than half the speed for the same G:
   with a shorter final opening and a shorter process zone the same relaxation time
   costs more. A deck with a higher strength needs a shorter relaxation time.
5. **G for a tip at rest, read as in `docs/31`, is not a measure here.** The straight
   line through speed against G gives 0.249 to 0.290, below the fracture energy, which
   no crack at rest can have: the speed is not linear in G in that window (the figure,
   lower middle panel). The first motion of the tip is the measure of the load of a
   crack at rest for these runs.
6. **Cost.** A run with the interface takes 46 to 259 s, the run with the band on the
   same element size 505 to 1,626 s: a factor 5 to 11 for a mesh of the whole strip
   against half of it. The interface run has two unknowns per node and at most 7 Newton
   iterations per step; the band run has three and up to 19. The wall times were taken
   in different sessions on a machine that ran other work: they give the order.

## 6. Findings and open points

- For a boundary whose place is known and that lies along element faces, the interface
  element gives the written interface energy to 1 to 2 % on elements of half the damage
  length, where the weak band of the phase-field damage gives 3.6 times the written
  value there and 2.2 times on elements six times smaller (and 1.9 times for elements of
  zero size, the value 0.48 of the bulk of `docs/26`). The band is not a model of an
  interface with that energy unless it is several damage lengths wide (`docs/26`); the
  interface element is.
- The interface has a strength of its own (40 MPa here) which the band does not have: the
  strength of the band follows from its energy and the damage length.
- The comparison is on the one geometry where both routes can be set up alike: a
  straight boundary along the mesh, loaded in opening. **Not done:** the plates of cases
  B1 and B4, as case B10 is written in the plan (crack path on a boundary inclined to
  the mesh). `split_boxes` follows element faces, so an inclined twin boundary needs a
  mesh made with faces along it; PINNACLE reads meshes from files and
  generates meshes with marked grain boundaries (`bicrystal_2d`, the Voronoi meshes), but
  the split takes a box of elements, not a marked boundary, and none of these meshes was
  tried with it.
- **Not done:** mixed-mode loading (the law has one fracture energy for opening and
  shear); the interface beside the twin field or beside slip (both run in the same block
  solve; a split mesh gives the order parameter and the damage two values on the
  interface, which have to be tied or left as a wall); the interface beside bulk damage
  (route F3: deflection against penetration); a comparison with a published simulation
  ((grilli 2021 boundaries) names an interface strength and a cohesive energy; its
  geometry was not set up).
- The relaxation time is a numerical parameter that the result depends on by 1 to 2 %
  at the values used; it has to be reported with a result, with a run at half the value.

## 7. Files

| what | where |
|---|---|
| deck (0.83 µm) | `decks/twin/B10_cohesive_interface_crack_propagation.i` |
| script | `scripts/twin_b10_cohesive_check.py` |
| figure, animation | `figures/twin/B10_cohesive_interface_crack_propagation.png`, `.gif` |
| results (not in the repository) | `results/twin/B10_cohesive/<case>/`, `results/twin/B10_cohesive_summary.csv`, `results/twin/B10_cohesive_wall.json` |
| framework | PINNACLE ADR 0085, `docs/physics/cohesive_interface.md`, example `examples/fem/solid_mechanics/interfaces/cohesive_interface_bar_2d.i` |
