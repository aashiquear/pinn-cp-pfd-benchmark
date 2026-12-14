# 24. Twin boundary at rest (case A1) and the twin field with damage and slip (case B7b)

Made 2026-12-13 with PINNACLE branch `feat/twin-boundary-fracture` at 44b5a40 (Phase 59,
ADR 0077) on the compute host. Two single cases, one of each study of
`docs/17_twin_boundary_fracture_research_plan.md` (§7 case A1, §8 case B7); rows `twin-A1`
and `twin-B7b` of `docs/run_ledger.md`; commands in `docs/reproduce_twin.md` §7 and §8; how
the cases are set up in `docs/workflow_twin.md` §4 and §6a. The same revision reran cases
A2, A4 and B7a for the stress-strain curves of their figures (§4).

**Tier (PROJECT_GUIDELINES §5).** Case A1: 2, agreement with a closed form. Case B7b: 2, a
consistency check against case B7a and against the limits of the model; nothing in it is
compared with a measurement, and it is not yet case B7 of `docs/17` (small strain, one
orientation, assumed fracture values).

## 1. What Phase 59 added to PINNACLE

Case B7 of `docs/17` was open "until slip acts with the twin field" (`docs/17` §9, item 10).
PINNACLE at 804574a had slip only in the crystal-plasticity route (`stress_divergence_cp`,
finite strain, load stepping), which has no order parameter in its solve, and the twin
field only in the block route (`pf_fem_transient`), which was elastic. Phase 59 puts slip
into the block route at small strain:

    σ = (1 − d)² C : (ε − ε*(η) − ε_p),      ε* = h(η) γ_tw sym(m ⊗ n),   h = 3η² − 2η³
    dε_p/dt = Σ_L w_L(η) Σ_a (dγ_a/dt) sym(s_a ⊗ n_a)
    dγ_a/dt = γ0 sign(τ_a) (|τ_a| / g_a)^n,      τ_a = (C : ε_el) : sym(s_a ⊗ n_a)
    dg_a/dt = h0 (1 − g_a/g_s)^a Σ_b q_ab |dγ_b/dt|

L runs over two lattices: the parent with weight 1 − h(η) and the twin with weight h(η).
The slip systems of the twin are those of the parent turned by the half turn about the
twin plane. In the diffuse boundary both lattices slip in proportion to their weight; that
rule is a choice of the implementation and was not compared with the rule of
(liu 2018 integrated) or (hu 2026 microcrack). The slip of a step is integrated by backward
Euler at every quadrature point (the stress is the minimum of a convex potential), inside
the Newton iteration that solves u, η and d together; the twin row and the damage row read
the stress that slip leaves. The step history now holds the volume means of stress and
strain, so every block run has a stress-strain curve. Details: PINNACLE
`docs/physics/transformation_strain.md` and ADR 0077.

## 2. Case A1: a planar twin boundary at rest

**Case.** The strip of case A2 (`docs/20` §2: height 1, twin plane normal to y, twin shear
0.1 along x, the lower 30 % twin; W = 1, κ = 8e-4, L = 10, µ = 1; all dimensionless,
`assumed`). The top face is held at U = γ_tw T0 = 0.03, the shear of a stress-free twin of
thickness 0.3, so nothing drives the boundary. The boundary is seeded with twice its
equilibrium width and relaxes. Mesh 1 × 200 linear elements (four per half-width δ), 120
steps of 0.025 (the profile relaxes in about 1/(L W) = 0.1), second-order backward
differences, NumPy, float64. Deck `decks/twin/A1_twin_boundary_at_rest.i`.

**Closed form** of the free energy W η²(1 − η)² + ½ κ |∇η|²:

    η(y) = ½ [1 − tanh((y − y0) / (2δ))],   δ = √(κ / 2W) = 0.02
    energy per unit area = √(2κW) / 6 = 6.6667e-3
    distance between η = 0.9 and η = 0.1 = 2δ ln 9 = 0.08789

| quantity | PINNACLE | closed form | deviation |
|---|---|---|---|
| largest difference of the profile at t = 3 | 1.4e-4 | 0 | 1.4e-4 of the step of η |
| width between η = 0.9 and η = 0.1 | 0.087993 | 0.087889 | +0.12 % |
| energy per unit area of the boundary, t = 3 | 6.6703e-3 | 6.6667e-3 | +0.054 % |
| energy per unit area after the first step (seeded width) | 7.745e-3 | | |
| largest increase of the energy in a step | 0 (it falls or stays in every step) | ≤ 0 | |
| position of the boundary (η = 0.5), t = 3 | 0.30000 | 0.3 | below 1e-5 |
| largest mean shear stress over the run | 5e-10 | 0 | |
| Newton iterations per step | 4 at most | | |

![Profile of the order parameter, its difference from the closed form, and the energy of
the boundary against time](../figures/twin/A1_twin_boundary_at_rest.png)

*Figure 1. Left: seeded profile (dotted), closed form (line) and PINNACLE at t = 3
(points). Middle: difference from the closed form. Right: energy per unit area of the
boundary against time. The run has no stress-strain curve to show: the strip is free of
stress (mean shear stress below 1e-9 of µ).*

Reading: with four linear elements per half-width the profile is right to 1.4e-4 and the
energy to 0.05 %; the stress-free twin does not move. This is the resolution of case A2
and twice that of the magnesium plates (two elements per half-width on 1 µm elements, three
to six in the patches). One point about the time step was found on the way: with steps of
0.25 (2.5 times the relaxation time of the profile) the second-order scheme overshoots and
the energy rises by 1.6e-4 of its value in one step before it settles on the same end
state. A run in which the profile itself relaxes needs steps below 1/(L W); the runs of
cases A2 and A4 start from the equilibrium profile and do not meet this.

Not in the case: an anisotropic boundary energy (the second half of case A1 in `docs/17`;
the kernel `ac_interface_anisotropic` exists and was not used here).

## 3. Case B7b: the lamella plate of case B7a with slip

> **Added 2026-12-14 (`docs/27` §4, case C1d).** The same plate on 1/3 µm elements has a
> largest damage of 0.30 at the end of the run, not 0.84: the damage at the blocked
> corner is not resolved by the 1 µm mesh of this case. Stress, twin fraction and the
> damage away from the corner change by a few percent only. Read the corner values
> below with that in mind.

**Case.** Deck `decks/twin/B7b_mg_twin_lamella_slip_damage.i`: the deck of case B7a
(`docs/21` §2: magnesium, 40 × 60 µm, plane strain, c axis along y, a {10-12} lamella 8 µm
thick, boundary half-width 2 µm, 1 µm elements, top face pulled at 1 µm/s from the
stress-free elongation of the seeded twin, 24 steps of 0.05 s, fracture energy on the twin
boundary 0.25 Gc) with the material `crystal_slip` and `line_search = backtracking`. All
other values and their provenance as in B7a.

| quantity | basal | prismatic | pyramidal <c+a> | provenance |
|---|---|---|---|---|
| initial slip resistance, MPa | 5 | 45 | 70 | `reported_table`, (yaghoobi 2022 detwinning) Table 3 (Mg-4Al, calibrated there) |
| hardening modulus h0, MPa | 7,000 | 12,000 | 10,000 | `reported_table`, same table |
| saturation resistance, MPa | 20 | 97 | 150 | `reported_table`, same table |
| hardening exponent a | 1 | 1 | 2 | `reported_table`, same table |
| latent ratio q | 1 | | | `reported_text`, same source |
| reference rate γ0, rate exponent n | 1e-3 /s, 20 | | | `assumed`; the source model is rate independent |

The source calibrated these values in a finite-strain crystal-plasticity code on a
polycrystal with a twin volume fraction per grain. Their use in a small-strain model with
a resolved twin is `assumed`: the case tests the coupling, it is not a calibration.

**Result.** The run of case B7a at the same revision is the comparison (its numbers equal
those of `docs/21` §3).

![Twin field, accumulated slip, damage with and without slip, and the stress-strain
curves](../figures/twin/B7b_mg_twin_lamella_slip_damage.png)

*Figure 2. From the left: η at the end with slip; accumulated slip at the end (color scale
cut at 0.1; 0.29 in the corner); damage at the end with slip and without (color scale cut
at 0.3); mean axial stress of the plate (lines) and largest damage (dashed) against the
mean axial strain.*

![Damage where its largest value first passes 0.5 and at the end, with and without
slip](../figures/twin/B7b_mg_twin_lamella_slip_damage_evolution.png)

*Figure 3. Damage on the full scale where its largest value first passes 0.5 (left) and at
the end of the run (right), with slip (top) and without (bottom). Both decks write the
nodal fields every second step (`snapshots_every = 2`); the animation of the two runs over
the load path is `figures/twin/B7b_mg_twin_lamella_slip_damage_evolution.gif`.*

| quantity | with slip (B7b) | without slip (B7a) |
|---|---|---|
| steps converged | 24 of 24 | 24 of 24 |
| Newton iterations per step, at most | 8 | 6 |
| stress updates at a quadrature point that did not converge | 0 | |
| mean axial stress at the end (3.175 % strain) | 193.0 MPa, rising | 206.8 MPa, past its peak |
| largest mean axial stress | 193.0 MPa at the end | 208.7 MPa at 2.84 % |
| largest damage at the end | 0.84 | 1.00 |
| damage first above 0.99 | not in the run | t = 0.85 s, 2.59 % strain |
| largest damage first above 0.5 (image of initiation) | t = 1.10 s, 3.01 % strain (0.58) | t = 0.70 s, 2.34 % strain (0.53) |
| place of the largest damage | x = 40, y = 0 µm (bottom right corner) | x = 38, y = 0 µm |
| largest damage at the upper end of the lamella | 0.155 | 0.481 |
| damage on the twin boundary (0.3 < η < 0.7) | 0.072 | 0.116 |
| damage in the middle of the twin | 0.030 | 0.038 |
| damage in the matrix, more than 18 µm away | 0.022 | 0.027 |
| twin fraction (mean of η), first step → end | 0.182 → 0.384 | 0.182 → 0.403 |
| elastic energy at the end | 1,680 MPa µm² | 2,170 MPa µm² |
| plastic work at the end | 1,200 MPa µm² | |
| largest accumulated slip | 0.29 at x = 39.5, y = 0.5 µm | |
| mean accumulated slip: plate / within 2 µm of the twin mid-plane / 4 to 8 µm from it / more than 18 µm from it | 0.0071 / 0.0061 / 0.0096 / 0.0044 | |
| smallest change of the mean damage in a step | +0.0007 | +0.0019 |

(The damage values of the three middle rows are means over nodes with 8 µm < x < 32 µm,
as in `docs/21`.)

What the run shows:

1. **Slip relaxes the place where the twin is blocked.** The largest slip, 0.29, is in the
   element of the corner where the lamella meets the fixed face, the place where case B7a
   breaks. The damage there is 0.84 at the end of the run against 1 at 2.59 % strain
   without slip. The plate has not broken within the run; the damage in the corner is
   still rising (the dashed blue curve of Figure 2), so the break is delayed, not removed.
2. **Slip is largest beside the twin boundaries, not inside the twin.** The mean slip 4 to
   8 µm from the mid-plane (the two boundaries and the matrix next to them) is 0.0096,
   against 0.0061 in the middle of the twin and 0.0044 far from it. The damage on the twin
   boundary falls from 0.116 to 0.072.
3. **The stress-strain curve bends over without a peak.** Without slip the plate carries
   209 MPa before it breaks; with slip it is at 193 MPa and rising at the end. Both curves
   start alike: at 1.3 % strain the lamella is nearly stress-free and nothing has slipped.
4. **The twin thickens a little less** (0.384 against 0.403): slip takes a part of the
   strain that the twin would take.
5. **The solve is as robust as without slip.** Every step converges, with two more Newton
   iterations at most; the stress update converges at every point of every assembly; the
   damage does not decrease in any step.

**What the result depends on.** The amount of relaxation is set by the hardening. With
the hardening of the source (basal slip saturates at 20 MPa after a slip of about 0.01)
the corner reaches a damage of 0.84. The PINNACLE example of the same plate uses slow
demonstration hardening (moduli 50, 200, 200 MPa) and a 12 µm lamella, and stays at 0.33.
A statement on a real twin tip therefore needs the hardening of the material at the
strains of the tip (0.3 here, far beyond the 2 % of the source's calibration), and the
rate dependence, which is assumed.

**Limits.** Small strain, although the slip in the corner reaches 0.29 and the twin shear
is 0.13. Isotropic elasticity. One orientation: the plate is a single crystal. Plane
strain holds the out-of-plane strain at zero, and slip systems with an out-of-plane part
work against that. The whole elastic energy drives the damage (no split into tension and
compression); the plastic work does not (`plastic_work_prefactor` is not set). The mesh
effect of `docs/21` §4 (damage on an inclined boundary at two elements per half-width) is
in both columns. The lattice of the twin for slip follows h(η), so a half-transformed
point slips on both lattices.

Wall time on the compute host (one process, four threads): B7b 72 s, B7a 39 s.

## 4. Reruns of earlier cases at this revision

Cases A2, A4 (both steps) and B7a with its control were rerun at 44b5a40 so that their
histories hold the mean stress and strain. Every number of their summary tables equals the
one obtained at 804574a to the last digit written (65 rows of `A2_A4_summary.csv` and `B7a_summary.csv`, wall times aside). The figures `figures/twin/A4_*.png` and
`figures/twin/B7a_mg_twin_lamella_damage.png` now carry the stress-strain curve of the
plate. Row `twin-rerun-44b5a40` of the ledger.

## 5. What the two cases do and do not show

Shown: the boundary of the twin model has the profile, width and energy of its closed form
on the mesh density the study uses; slip in the parent and in the twin lattice runs in the
same Newton iteration as the twin field and the damage, converges, and changes the
fracture result in the direction the literature gives for a blocked twin (plastic
relaxation competes with cracking, `docs/17` §4.1).

Not shown: agreement with a measurement; case B7 of `docs/17` as posed (a polycrystal with
grain boundaries, as in (hu 2026 microcrack)), which needs an orientation per element for
the twin and slip materials; finite strain; the anisotropic boundary energy of case A1.
