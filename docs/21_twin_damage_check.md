# 21. Twin field with damage, first check: a magnesium lamella that thickens against a fixed face (case B7a)

Made 2026-12-13 with PINNACLE branch `feat/twin-boundary-fracture` at cdc25f7 (Phase 55,
ADR 0073). This is the case checked before any campaign of Route 3b
(`docs/17_twin_boundary_fracture_research_plan.md`, §8 and §9). Two runs, row `twin-B7a` of
`docs/run_ledger.md`; command in `docs/reproduce_twin.md` §4; how the case is set up in
`docs/workflow_twin.md` §6.

**Tier (PROJECT_GUIDELINES §5): 2**, a consistency check. Nothing here is compared with a
measurement, and the case is not case B7 of `docs/17`: it has no slip. It is named B7a, the
first step toward B7. The fracture parameters are assumed.

## 1. Model

Three fields, solved in one Newton iteration per time step: displacement u, twin order
parameter η (0 parent, 1 twin), damage d (0 intact, 1 broken).

    u:   div[ (1 − d)² C : (ε − ε*) ] = 0,             ε* = h(η) γ_tw sym(m ⊗ n)
    η:   η' = −L [ f'(η) − κ ∇²η − (1 − d)² h'(η) σ0 : ε0 ]
    d:   v d' + (Gc s / l0) d − div( Gc s l0 ∇d ) = 2 (1 − d) H
    H = largest ψ0 over the accepted steps,   ψ0 = ½ (ε − ε*) : C : (ε − ε*)
    s(η) = 1 − (1 − k) 16 η² (1 − η)²     (1 in parent and twin, k in the middle of the boundary)

σ0 is the stress without damage. The u and η rows are those of `docs/20` §1 with the factor
(1 − d)². The d row is the AT2 form with a history field (damage does not heal) and a
viscosity v. The twin and the crack are coupled in three ways: damage removes the stress
that drives the twin; the twin strain changes the energy that drives damage; the fracture
energy is lower on the twin boundary.

Not in the model: slip, finite strain, a split of the energy into tension and compression,
crack faces that stop a twin by contact, a term that pulls the boundary toward damaged
material. (hu 2026 microcrack) has slip and a degradation of the twin-boundary energy by
the crack; neither is here.

## 2. Set-up

Deck `decks/twin/B7a_mg_twin_lamella_damage.i`. The plate, the twin system and the
orientation are those of case A4 (`docs/20` §3): 40 µm × 60 µm, plane strain, c axis along
y, 1 µm elements. Differences: the lamella is 8 µm thick, the boundary half-width is 2 µm,
the top face moves at 1 µm/s from the stress-free elongation of the seeded twin (0.705 µm),
24 steps of 0.05 s. The bottom face is fixed in both directions; the top face may slide
along x.

| quantity | value | provenance |
|---|---|---|
| Young modulus, Poisson ratio | 48,490 MPa, 0.2897 | `derived` from C11, C12 of (hu 2026 microcrack) Table 1, as in `docs/20` |
| barrier W | 8.85 MJ/m³ | `reported_table`, same table |
| gradient coefficient κ | 70.8 MPa µm² | `assumed`: half-width 2 µm, two elements |
| mobility L | 0.03 /(MPa s) | `assumed`. The table value 0.56 lets the twin follow the load without stress; it is lowered so that stress builds within the run |
| fracture energy Gc, length l0 | 67 J/m², 2 µm | `assumed`, chosen for the strength below; not a property of magnesium |
| viscosity v | 0.5 MPa s | `assumed` |
| multiplier k on the boundary | 0.25 | `reported_table` for high-angle grain boundaries, (hu 2026 microcrack) Table 1; its use on a twin boundary is `assumed` (as in `docs/19`) |

Closed form of the AT2 model for a bar in uniaxial stress: strength (9/16) √(E Gc / (3 l0))
= 414 MPa in the crystal and 207 MPa in the middle of the boundary.

A control run uses the same deck with k = 1 (uniform fracture energy); the script writes it
to `results/twin/B7a_control_uniform_gc.i`.

## 3. Result

![Twin field and damage at the end, with and without the weak boundary](../figures/twin/B7a_mg_twin_lamella_damage.png)

*Figure 1. Left: η at t = 1.2 s. Middle: damage with the boundary at 0.25 Gc, and with a
uniform Gc (color scale cut at 0.3; the bright corners are at 1). Right: largest damage and
twin fraction over time for the two runs, and the mean axial stress against the mean axial
strain of the plate. The last panel was added 2026-12-13 with PINNACLE 44b5a40, whose step
history holds the mean stress and strain (largest mean axial stress 208.7 MPa at 2.84 %
strain with the weak boundary; 225.5 MPa and rising at the end of the control); the deck
now also writes the nodal fields every second step. The numbers of the table are
unchanged (`docs/24` §4); the image where the damage first passes 0.5 and the animation
are in `docs/24` §3.*

| quantity | boundary at 0.25 Gc | uniform Gc (control) |
|---|---|---|
| twin fraction (mean of η), first step → end | 0.182 → 0.403 | 0.182 → 0.407 |
| damage first above 0.99 at | t = 0.85 s | t = 1.20 s |
| where | bottom right corner, x ≥ 36 µm, y ≤ 1 µm (10 nodes above 0.9) | the same corner (2 nodes) |
| largest damage at the upper end of the lamella | 0.48 | 0.18 |
| damage on the twin boundary (0.3 < η < 0.7) | 0.116 | 0.050 |
| damage in the middle of the twin | 0.038 | 0.037 |
| damage in the matrix, more than 18 µm away | 0.027 | 0.028 |
| boundary over matrix | 4.3 | 1.75 |
| largest damage | 1.003 | 1.008 |
| smallest change of the mean and of the least damage in a step | +0.0019, +0.0003 | +0.0011, +0.0001 |
| steps not converged | 0 of 24 | 0 of 24 |
| Newton iterations per step | 6 at most | 6 at most |
| wall time | 60 s | 58 s |

(The damage values of the middle rows are means over nodes with 8 µm < x < 32 µm, away from
the ends of the lamella.)

What the runs show:

1. **The plate breaks where the thickening twin reaches the fixed face.** The bottom face
   cannot follow the twin shear, the elastic energy concentrates at the lower end of the
   lamella, and the damage runs to 1 there. At the upper end, where the face may slide, it
   stays at 0.18 to 0.48. This happens with a uniform fracture energy as well; it is a
   result of the twin strain against a constraint, not of the weak boundary.
2. **The weak boundary brings the break forward** (0.85 s against 1.20 s) and widens it.
3. **The twin fraction is the same in both runs** to 1 %: up to this point the damage does
   not change the thickening of the lamella.
4. **Damage does not decrease** in any step, in the mean and at the least damaged node.

## 4. A limit of the resolution, found with the control

A planar twin boundary in an isotropic crystal carries no stress of its own: the twin
strain is a shear on the boundary plane and is compatible across it. With a uniform
fracture energy the damage on the boundary should then equal the damage beside it. In the
control it is 1.75 times the matrix value. The excess is a discretization effect of a
diffuse boundary that is inclined to the mesh. Measured with the PINNACLE example of the
same plate (uniform Gc, 0.3 s, lamella 12 µm, half-width 1.5 µm):

| elements per boundary half-width | 1.5 | 3 | 6 |
|---|---|---|---|
| damage on the boundary over damage in the matrix | 5.5 | 2.4 | 1.4 |

It falls toward 1 as the elements shrink. Consequences:

- Of the ratio 4.3 in §3, a part (the 1.75 of the control) is this effect. The statement
  "the weak boundary raises the damage on it by a factor of about 2.3 over the control" is
  supported; an absolute value of the damage on the boundary is not.
- A case in which the damage on a twin boundary is the result (B6, B7) needs six or more
  elements per boundary half-width, or a boundary aligned with the mesh. For
  this plate and a half-width of 2 µm that is nine times the elements of this run.
- The break at the fixed face (§3, item 1) is present in both runs and at a damage of 1; it
  does not rest on this effect.

## 5. What the check does and does not show

Shown: the three fields converge together (4 to 6 Newton iterations per step, no cutback);
the history field keeps the damage from healing; the weak boundary acts as declared; the
qualitative mechanism of a crack where a twin is blocked. In PINNACLE the tangents of all
three rows equal finite differences and a uniformly strained strip follows the closed form
of the damage row to 1e-8 through loading and unloading
(`tests/unit/phase_field_damage/test_block_damage_row.py`,
`tests/integration/phase_field/test_twin_boundary_damage.py`; row `pinnacle-tests-cdc25f7`).

Not shown: any agreement with a measurement; a crack that grows along a twin boundary; the
effect of slip, which blunts the stress at a blocked twin in a real crystal and is the main
difference from (hu 2026 microcrack); behavior under compression (the whole elastic energy
drives the damage, so a compressed region is damaged as a stretched one). The time of the
break depends on the assumed Gc, l0, viscosity and mobility.
