# 19. Twin boundary in a fracture run, first check: magnesium plate with one lamella (case B1)

Made 2026-12-13 with PINNACLE branch `feat/twin-boundary-fracture` at 29e244e (Phase 51,
ADR 0070, and the fix that writes aux fields of a coupled run to the VTK file). This is the
one case checked before any campaign of Study B
(`docs/17_twin_boundary_fracture_research_plan.md`, §7, case B1; material: Mg as decided by
the author). One run, row `twin-B1-mg` of `docs/run_ledger.md`; command in
`docs/reproduce_twin.md`; how the case is set up in `docs/workflow_twin.md` §2 to §4.

**Tier (PROJECT_GUIDELINES §5): 2**, agreement with an independent closed form. Nothing here
is compared with a measurement. The run has no slip and no twin growth: the lamella is
prescribed and the plate is elastic.

## 1. Case

A 100 x 100 µm plate of one Mg crystal (plane stress, the default of the kernel
`stress_divergence`), c axis along y, pulled along x to 0.1 % strain in one load step. One
{10-12} extension twin lamella, 12 µm thick, crosses the plate through its center. 40 x 40
elements (h = 2.5 µm), AT2 damage model, staggered mechanics and damage solves, NumPy,
float64. Deck: `decks/twin/B1_mg_twin_lamella_plate.i`.

The three PINNACLE parts of Phase 51 the deck uses:

| part | what it does here |
|---|---|
| `[OrientationField] [./twins]` | the elements within 6 µm of the twin plane get the twinned lattice, R_parent (2 n nᵀ − I); the plane follows from the crystal (c/a, family, variant), it is not typed in |
| function `interface_band` | the multiplier of the fracture energy: 1 in the bulk, 0.25 on the two twin boundaries, a smooth band 5 µm wide |
| `pfd_fracture`, `anisotropy = cleavage` | structural tensor A = I − w n nᵀ with n the basal normal of each element's lattice, w = 0.5 |

| quantity | value | provenance |
|---|---|---|
| C11, C12 | 63.5, 25.9 GPa | `reported_table`, (hu 2026 microcrack) Table 1 |
| Young modulus, Poisson ratio | 48,490 MPa, 0.2897 | `derived`: isotropic solid with µ = (C11 − C12)/2, λ = C12, as in that paper |
| damage length l0 | 5 µm | `reported_table`, (hu 2026 microcrack) Table 1 |
| fracture energy multiplier on the boundary | 0.25 | `reported_table`, (hu 2026 microcrack) Table 1 (minimum toughness coefficient, given there for high-angle grain boundaries); its use on a twin boundary is `assumed` |
| bulk fracture energy Gc | 1.2 J/m² | `assumed` |
| band width | 5 µm | `assumed`: two elements; the 2 µm of the paper is below the element size |
| c/a | 1.624 | `assumed` (pure Mg) |
| lamella thickness, cleavage weight | 12 µm, 0.5 | `assumed` |

(hu 2026 microcrack) uses Gc = 0.05 J/m² in the grain interior and states that its
parameters serve a qualitative comparison. That value is not taken over: with l0 = 5 µm it
puts the AT2 strength of the bulk at about 7 MPa. The profile of the multiplier also
differs: the paper solves a screened Poisson equation, which gives an exponential decay
from the boundary; `interface_band` is a Gaussian band. The two agree in the value on the
boundary and differ in the tails.

## 2. Closed form

Under a uniform tensile energy H the AT2 damage is d = 2H / (Gc/l0 + 2H). For the plate
(plane stress, lateral face free, in-plane strains ε and −νε, spectral split, so that the
compressive principal strain does not drive damage)

    2H = [λ* (1 − ν)² + 2µ] ε²,   λ* = E ν / (1 − ν²)

which is 0.04533 MPa at ε = 1e-3 and gives d = 0.15888 in the bulk. On a boundary whose
fracture energy is s Gc the damage lies between the bulk value and 2H / (s Gc/l0 + 2H) =
0.4304, the value a band much wider than l0 would reach. Where the damage settles between
the two depends on the ratio of band width to l0 (case B2 of `docs/17`, not run).

## 3. Result

| quantity | PINNACLE | closed form | deviation |
|---|---|---|---|
| damage far from the lamella (mean over nodes more than 30 µm from the mid-plane) | 0.158919 | 0.158882 | +0.02 % |
| spread of the damage there (max − min) | 0.00034 | 0 | |
| peak damage on the twin boundaries | 0.2609 | between 0.1589 and 0.4304 | inside the bounds |
| maximum of the damage over the plate | 0.2609 | on a twin boundary | as expected |
| damage in the middle of the lamella | 0.2003 | none | |
| multiplier field: minimum, maximum at the nodes | 0.2502, 1.0000 | 0.25 on the plane, 1 | |
| elements given the twinned lattice | 262 of 1,600 | | |

![Multiplier of the fracture energy, damage field and damage against the distance from the
lamella](../figures/twin/B1_mg_twin_lamella_plate.png)

The damage is uniform away from the lamella and rises in two parallel bands along the trace
of the twin plane, 43° from the x axis. The middle of the lamella is above the bulk value
because the two bands, each of the order of l0 wide, overlap across the 12 µm.

Wall time 3 s (cloud container, one process). No animation: the run has one load step.

## 4. What the check does and does not show

- The interface multiplier, the lamella in the orientation field and the cleavage tensor run
  together in one staggered solve, and the bulk value agrees with the closed form.
- The peak on the boundary is bounded, not predicted: there is no closed form for a band of
  the width of l0. The dependence on the ratio is case B2.
- The contribution of the cleavage tensor is not separated here. In a uniform field the
  gradient term vanishes, so the tensor acts only across the bands; its own check is the
  PINNACLE unit test of the tensor and the direction-dependent crack energy (Phase 51).
- The weakening of a twin boundary is an input. Whether a coherent twin boundary in Mg is
  weaker than the lattice, and by how much, is not established by this run; the plan
  (`docs/17` §3) records that the evidence is per interface type.
- No slip, no twin growth, no stress concentration at a twin tip: those need Routes 2 and
  3b.
