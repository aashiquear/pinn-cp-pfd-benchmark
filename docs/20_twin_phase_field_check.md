# 20. Twin phase field, first check: boundary under shear (case A2), a magnesium lamella and its nucleation (case A4, first and second step)

Made 2026-12-13 with PINNACLE branch `feat/twin-boundary-fracture` at 30eb904 (Phase 52,
ADR 0071; §2, §3) and 4d9df0f (Phase 54, ADR 0072; §4). These are the cases checked before any campaign of Route 2
(`docs/17_twin_boundary_fracture_research_plan.md`, §7, cases A2 and A4). Three runs, rows
`twin-A2-A4` and `twin-A4-nucleation` of `docs/run_ledger.md`; command in `docs/reproduce_twin.md` §3; how the cases
are set up in `docs/workflow_twin.md` §4.

**Tier (PROJECT_GUIDELINES §5): 2**, agreement with an independent closed form. Nothing here
is compared with a measurement. The model has no slip, small strain and one isotropic
stiffness for parent and twin. In §2 and §3 the twin is seeded; in §4 it nucleates.

## 1. Model

Order parameter η (0 parent, 1 twin), displacement u, as in (liu 2018 integrated) and
(hu 2026 microcrack), restated:

    ψ = ½ (ε − ε*) : C : (ε − ε*) + W η²(1 − η)² + ½ κ |∇η|²,   ε* = (3η² − 2η³) γ_tw sym(m ⊗ n)
    div σ = 0,   ∂η/∂t = −L [∂ψ/∂η − κ ∇²η]

n and m are the twin-plane normal and the shear direction in the sample frame. The elastic
part of the driving force is the resolved shear stress on the twin system times the twin
shear. PINNACLE solves u and η in one Newton iteration per step (`pf_fem_transient`); the
parts are the material `transformation_strain`, the kernel `stress_divergence` with
`eigenstrain`, and the kernels `ac_bulk`, `ac_interface`, `ac_transformation_driving`.
The flat boundary has the half-width δ = √(κ / 2W), the energy √(2κW) / 6, and moves at
v = 6 L δ γ_tw τ under a resolved shear stress τ.

## 2. Case A2: planar boundary in a strip under a held shear

Strip of height H = 1, twin plane normal to y, twin shear γ_tw = 0.1 along x; the lower 30 %
is twin. The top face is displaced by U = 0.05 along x and held. The stress is uniform,
τ = µ (U − γ_tw T) / H with T the twin thickness, so

    T(t) = U/γ_tw − (U/γ_tw − T0) e^(−t/t_r),   t_r = H / (6 L δ µ γ_tw²)

All values are dimensionless verification values (`assumed`): µ = 1 (E = 2.6, ν = 0.3),
W = 1, κ = 8e-4 (δ = 0.02), L = 10, so t_r = 83.3. Mesh 1 x 200 linear elements (δ = 4 h),
60 steps of 2 (second-order backward differences), NumPy, float64. Deck:
`decks/twin/A2_twin_boundary_shear_strip.i`, the PINNACLE example with another output
folder. A2 of `docs/17` is stated for a constant stress; the held displacement is used
because the block executioner has no vector traction condition, and it tests the same
velocity law at every stress between the first and the last step.

| quantity | PINNACLE | closed form | deviation |
|---|---|---|---|
| twin thickness after the first step (t = 2) | 0.305676 | 0.304743 | +0.31 % |
| twin thickness at the end (t = 120) | 0.452866 | 0.452614 | +0.06 % |
| largest difference over the run | 0.00093 | 0 | 0.31 % of the thickness |
| largest increase of the free energy in a step | −1.1e-8 (it decreases in every step) | ≤ 0 | |
| Newton iterations per step | 4 at most | | |

![Twin thickness against time and difference to the closed form](../figures/twin/A2_twin_boundary_shear_strip.png)

The difference is largest in the first step and decays: the seeded profile is the
equilibrium profile of the stress-free boundary sampled on the mesh, and it adjusts once.
Wall time 4.5 s.

## 3. Case A4, first step: a seeded {10-12} lamella in a magnesium plate

A 40 x 60 µm plate (plane strain) of one Mg crystal, c axis along y. A {10-12} extension twin
lamella, 12 µm thick, crosses the plate through its center; its plane normal is
(0.684, 0.729), computed from the crystal. The bottom face is fixed, the top face is moved
along y (free along x), the sides are free. A stress-free lamella of volume fraction f
lengthens the plate by f ε0_yy H with ε0_yy = γ_tw m_y n_y = 0.0643, so the fraction that
removes the stress is the lever rule f = elongation / (H ε0_yy). The top starts at 0.90 µm,
the elongation of the seeded lamella, rises by 0.50 µm in 3 s and is held for 1 s. Mesh
40 x 60 linear elements (h = 1 µm), 80 steps of 0.05 s (backward Euler), NumPy, float64.
Deck: `decks/twin/A4_mg_twin_lamella_thickening.i`.

| quantity | value | provenance |
|---|---|---|
| C11, C12 | 63.5, 25.9 GPa | `reported_table`, (hu 2026 microcrack) Table 1 |
| Young modulus, Poisson ratio | 48,490 MPa, 0.2897 | `derived`: isotropic solid with µ = (C11 − C12)/2, λ = C12, as in that paper |
| twin shear γ_tw | 0.1289 | `derived` from c/a = 1.624 (`assumed`, pure Mg); the paper lists 0.129 |
| barrier W | 8.85 MJ/m³ | `reported_table`, same table; the normalization of the double well of the paper was not compared, so the value is an order of magnitude (`assumed`) |
| mobility L | 0.56 /(MPa s) | `reported_table`, same table |
| gradient coefficient κ | 39.8 MPa µm² | `assumed`: δ = 1.5 µm, resolved by 1 µm elements |
| plate, lamella, load | | `assumed` |

With these values the boundary energy is √(2κW)/6 = 4.4 J/m². That is a numerical boundary,
far above a coherent twin boundary of Mg; it is the price of resolving the boundary with
1 µm elements, and it is why the result is compared with the lever rule and not with a
measured twin thickness.

| quantity | PINNACLE | lever rule | deviation |
|---|---|---|---|
| twin fraction after the first step | 0.2414 | 0.2354 | +2.6 % |
| twin fraction at the end of the ramp (t = 3 s) | 0.3537 | 0.3627 | −2.5 % |
| twin fraction at the end (t = 4 s) | 0.3546 | 0.3627 | −2.2 % |
| area with η > 0.5 at the end | 0.3648 | | |
| smallest η within 3 µm of the mid-plane (5 µm away from the side faces) | 0.860 | 1 | |
| largest η more than 20 µm from the mid-plane | 0.005 | 0 | |
| range of η | 8.9e-8 to 0.9935 | 0 to 1 | |
| steps not converged | 0 of 80 | | |
| Newton iterations per step | 9 at most | | |

![Order parameter at the end and twin fraction against time](../figures/twin/A4_mg_twin_lamella_thickening.png)

The lamella keeps its plane and thickens while the plate is stretched, and it stops when the
top is held. The fraction stays 2 to 3 % below the lever rule: the boundaries need a stress
to move, and the curved ends carry boundary energy. The thickening is not uniform. Where the
lamella meets the left face near the held top face it widens toward the top, because the
top face is kept flat and the upper part can only slide. In the first two steps the
fraction drops slightly (0.2414 to 0.236) before it rises: the seeded profile relaxes.

Wall time 72 s (cloud container, one process). No animation: the VTK file of this
executioner holds the last state only; the history is the twin fraction per step.

## 4. Case A4, second step: the twin nucleates at a boundary band

The same plate without a twin, pulled at 0.5 µm/s from zero. Nuclei are Poisson events over
the elements (`nucleation_inserter`); per element of volume V and step Δt the probability is

    p = 1 − exp(−I s Δt V),   s = r(x) (max(G, 0) / G0)^m,   G = σ : ε0

with r = 1 in a band 3 µm wide along y = 30 µm (it stands for a grain boundary) and 0
elsewhere. G is the resolved shear stress on the twin system times the twin shear, reported
by the kernel `ac_transformation_driving`. Before the event the plate is elastic, so
G = ε0_yy E/(1 − ν²) U/H = 28.37 MPa per second. A nucleus is a plate on the twin plane,
12 µm thick, held for 0.3 s by a penalty and then left to the kinetics. Deck:
`decks/twin/A4_mg_twin_nucleation_at_boundary.i`; 60 steps of 0.05 s, cut around the event.

| quantity | value | provenance |
|---|---|---|
| rate density I, exponent m | 0.005 /(µm² s), 20 | `assumed` |
| threshold G0 | 40 MPa | `assumed`; set by the mesh, see below. It is a resolved shear stress of 310 MPa and NOT a twinning stress of Mg |
| nucleus thickness, hold time, penalty | 12 µm, 0.3 s, 40 MPa | `assumed` |
| elasticity, barrier, mobility, κ | as in §3 | as in §3 |

| quantity | PINNACLE | reference |
|---|---|---|
| threshold reached | | t = 1.410 s (closed form) |
| step with the first event starts at | t = 1.775 s | after 1.410 s |
| driving force at the event over the threshold | 1.26 | above 1, of order 1 |
| largest η before the event | 0 | 0 |
| events in the run | 1 (seed 0) | |
| mid-plane of the lamella meets the band at | x = 29.1 µm | on the band |
| largest η more than 20 µm from the mid-plane | 4e-5 | 0 |
| twin fraction at the end (t = 2.069 s) | 0.2703 | lever rule 0.2680 (+0.9 %) |
| steps not converged | 0 of 60 | |

![Order parameter at the end and twin fraction against time](../figures/twin/A4_mg_twin_nucleation_at_boundary.png)

The event falls after the threshold and not far above it: with m = 20 the rate rises by a
factor of 100 for a quarter more driving force. When the plate forms, the stress drops and
the fraction jumps to the lever rule, then follows it. Wall time 104 s; the steps around
the event are cut down to 0.003 s.

**A limit found on the way (it decides how such a case can be set up).** The first version
of this case used a plate nucleus 8 µm thick and a threshold of 12 MPa (a resolved shear
stress of 93 MPa). The event then came at an elongation of 0.18 µm, while a plate of that
thickness needs 0.70 µm to be free of stress. The held nucleus put the plate under strong
compression, and after the hold the twin did not stay a lamella: over 40 % of the nodes
ended with η between 0.3 and 0.7 (a half-transformed state), with a block at the top
face. A four times higher barrier did not change that. The cause is the scale: a nucleus
has to be at least two boundary widths thick (12 µm with 1 µm elements), so the elongation
it needs is a property of the mesh. The threshold of the case above is therefore placed
where the load is close to that elongation (0.70 µm at the threshold, 0.89 µm at the
event, 1.06 µm needed). A threshold equal to a twinning stress of Mg (some 10 MPa
resolved) needs a boundary of physical width, hence elements of nanometres: not a
grain-scale run. For the polycrystal cases this means that the resolved twin field can
carry the growth of twins that exist, and a nucleation law only with thresholds scaled to
the mesh, or the twin fraction of the constitutive law (Route 1) where the twinning
stress itself matters.

## 5. What the check does and does not show

- Displacement and twin order parameter are solved together with a consistent tangent, and
  the boundary velocity law v = 6 L δ γ_tw τ is reproduced to 0.3 %.
- A lamella on an inclined twin plane computed from the crystal thickens to the amount the
  applied elongation asks for, within 3 %.
- The Mg values are of the right order, not a calibration. Mobility and barrier are those a
  model paper used for a qualitative comparison; the boundary energy is numerical.
- Nucleation follows the declared law (no event below the threshold, the event at a
  driving force of 1.26 times it, on the band), with a threshold that the mesh dictates (§4).
- Not in the model: slip and the lattice of the twin for slip (T4), anisotropic stiffness,
  finite strain; variants do not compete at nucleation. The twin shear of 0.13 is at the edge of a
  small-strain statement; (liu 2018 integrated) uses finite strain.
- A4 of `docs/17` is a twin growing from a seed in a crystal under simple shear, with a
  lens shape and a tip. This run is its first step: a through-thickness lamella has no tip.
- The result was not compared with the twin thickness or the stress of any experiment.
