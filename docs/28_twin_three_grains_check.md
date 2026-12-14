# 28. Three grains, each with its own twin plane and slip systems (case B7c)

Made 2026-12-14 with PINNACLE branch `feat/twin-boundary-fracture` at ab1213d (Phase 62,
ADR 0080: `transformation_strain orientation_field = true`; `crystal_slip` follows the
lattice of its twin material; `[OrientationField]` from a point file on a two-dimensional
mesh). Case B7 of `docs/17_twin_boundary_fracture_research_plan.md` §8, third step after
`docs/21_twin_damage_check.md` (B7a: twin field with damage) and
`docs/24_twin_slip_check.md` (B7b: with slip). Row `twin-B7c` of `docs/run_ledger.md`;
command in `docs/reproduce_twin.md` §11; how the case is built in `docs/workflow_twin.md`
§6b.

**Tier (PROJECT_GUIDELINES §5): 2**, consistency: the planes of the twins against the
lattices, the stress level against the slip resistance, convergence. No measurement, and
no comparison with the figures of (hu 2026 microcrack), which case B7 names as its target:
the grains here are layers through the plate and the lamellae are seeded.

## 1. Question

Cases B7a and B7b have one lattice. Case B7 is posed for a polycrystal. With the lattice
of every element taken from an orientation field: does each grain twin on its own plane,
slip on its own systems, and where does the damage go when the twin boundaries and the
grain boundaries are equally weak?

## 2. Set-up

Deck `decks/twin/B7c_mg_three_grains_twin_slip_damage.i`, lattices in
`decks/twin/B7c_grains.csv`. The plate of case B7b three times on top of each other:
40 × 180 µm, plane strain, 7,200 linear elements of 1 µm, lower face fixed, upper face
pulled along y and free along x, side faces free.

| grain | y, µm | Bunge angles | c axis | twin-plane normal of variant 1, angle to x |
|---|---|---|---|---|
| 0 | 0 to 60 | 180 90 90 | along y | 46.8° |
| 1 | 60 to 120 | 172 90 270 | 8° from y | 125.2° |
| 2 | 120 to 180 | 188 90 90 | 8° from y | 54.8° |

Grain 1 is grain 2 turned by a half turn about y, so its lamella is inclined the other
way. The lattices are `assumed`, chosen so that each lamella runs from one free side face
to the other inside its grain: a lamella that ends inside a grain or crosses into a
neighbor on a plane that is no twin plane there does not grow in this model (PINNACLE
`docs/physics/transformation_strain.md`, limits).

Each grain holds a seeded lamella 8 µm thick through its middle, on its twin plane
(function `lamellae` of the deck, the profile of the initial condition of B7b). The load
starts at 1.893 µm, the elongation the three stress-free lamellae give, and grows by
3 µm/s, the strain rate of B7b; 24 steps of 0.05 s.

Values and provenance as cases B7a and B7b: elasticity `derived` from (hu 2026
microcrack) Table 1; slip resistances and hardening `reported_table`, (yaghoobi 2022
detwinning) Table 3, their use in this model and the rate law `assumed`; barrier,
gradient coefficient and mobility of the twin field `assumed` (boundary width 8 µm for
the 1 µm mesh); Gc = 67 MPa µm and l0 = 2 µm `assumed`. The fracture energy is reduced
to 0.25 on the twin boundaries (`assumed`, as B7a) and to 0.25 in a band of width l0 on
the two grain boundaries (`reported_table` for high-angle grain boundaries, (hu 2026
microcrack) Table 1; the band is `assumed`, and after `docs/26` a band of that width
acts as 0.48 of the bulk value).

## 3. Result

`results/twin/B7c_summary.csv`, written by `scripts/twin_polycrystal_check.py`. All 24
steps converged without a cut step, at most 17 Newton iterations, every stress update at
the quadrature points converged; 356 s on the compute host (4 threads).

| quantity | grain 0 | grain 1 | grain 2 |
|---|---|---|---|
| twin-plane normal of the lattice, angle to x | 46.84° | 125.16° | 54.84° |
| normal of the twin boundaries at the end | 46.91° | 125.72° | 54.36° |
| twin fraction, start | 0.182 | 0.163 | 0.163 |
| twin fraction, end | 0.353 | 0.312 | 0.310 |
| mean accumulated slip in the twin | 0.003 | 0.099 | 0.098 |
| mean accumulated slip in the parent | 0.001 | 0.040 | 0.042 |
| largest damage | 0.295 (0.384 at a node of the fixed corner) | 0.127 | 0.070 |

| quantity of the plate | value |
|---|---|
| largest mean axial stress | 154.2 MPa at 1.89 % strain |
| mean axial stress at the end | 149.3 MPa at 3.05 % strain |
| twin fraction, start and end | 0.170, 0.325 |
| mean damage on the twin boundaries (0.3 < η < 0.7) | 0.056 |
| mean damage on the grain boundaries (within 1 µm) | 0.023 |
| mean damage elsewhere | 0.024 |
| largest damage, place | 0.384 at (40, 0) µm |

![B7c](../figures/twin/B7c_mg_three_grains_twin_slip_damage.png)

*Twin order parameter at the end with the twin-plane normal of each lattice (red);
damage at the largest stress and at the end with the twin boundaries (η = 0.5, cyan) and
the grain boundaries (dashed), each on its own color scale; accumulated slip at the end;
mean axial stress and largest damage against mean axial strain. Animation:
`figures/twin/B7c_mg_three_grains_twin_slip_damage_evolution.gif`.*

Reading:

1. **Each grain twins on its own plane.** The boundaries of the three lamellae keep the
   twin-plane normal of their lattice within 0.6° while the lamellae thicken to twice
   their fraction.
2. **Each grain slips on its own systems.** In grain 0, with the c axis along the load,
   basal and prismatic slip are not driven and the mean slip stays below 0.003. In grains 1 and 2 the basal plane is 8° from the plane normal to the
   load, basal slip is driven, and the slip is 0.04 in the parent and 0.10 in the twin,
   in a band along the basal plane through the middle of the grain.
3. **The stress level is that of basal slip in the tilted grains.** The saturation
   resistance of basal slip, 20 MPa, over its Schmid factor for a c axis 8° from the
   load, sin(16°)/2 = 0.138, is 145 MPa for a uniaxial stress (`derived`). The plate
   reaches 154 MPa and stays within 3.2 % of it to the end. Case B7b, one grain with the c
   axis along the load, was at 193 MPa and rising at the same strain.
4. **The damage follows the twin boundaries, not the grain boundaries.** With the same
   multiplier on both, the mean damage on the twin boundaries is 2.4 times that of the
   bulk and that on the grain boundaries equals the bulk. The grain boundaries of this
   plate are normal to the load and the three grains carry the same axial stress, so no
   stress concentrates on them; the twin boundaries carry the mismatch of the twin
   strain.
5. **No break within the run.** The largest damage is 0.38, at the corner where the
   lamella of grain 0 meets the fixed face, as in cases B7a and B7b; away from that
   corner it stays below 0.13 on every boundary. The slip of the tilted grains holds the stress below the level at which the
   plate of B7a broke (209 MPa).

## 4. Limits

- Three grains in layers, their boundaries normal to the load; no triple line, no grain
  boundary that carries a shear or a normal mismatch. A statement on which interface
  fails first in a polycrystal needs inclined boundaries and grains side by side.
- The lamellae are seeded. With the slip resistances of the table the tilted grains
  yield at about 150 MPa, while the nucleation rule of case A4 needs several hundred MPa
  (`docs/29` §3): a twin does not nucleate in this plate with those values.
- The twin order parameter is one field: a twin boundary that reaches a grain boundary
  would move on into the neighbor as the twin of that lattice, without resistance
  (PINNACLE ADR 0080). In this run the lamellae stay inside their grains; the upper
  boundary of the lamella of grain 0 reaches the grain boundary at the left face at the
  end.
- Isotropic stiffness (the frame rule of the slip update needs it), small strains, one
  variant per grain, plane strain; the lattice of the twinned volume is that of the
  twin for the slip, as in B7b.
- One mesh (1 µm); case C1d (`docs/27` §4) gives the error of that mesh for the plate
  of one grain.
- The values of the twin field and of the fracture energy are `assumed`; nothing here is
  a prediction for an alloy.
