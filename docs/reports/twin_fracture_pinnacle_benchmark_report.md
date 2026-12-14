# Fracture at twin boundaries with PINNACLE: interface-weakened phase-field damage, a coupled twin, slip and damage solve, and a global-local pipeline (Part VII)

Status 2026-12-13. Verification stage: single cases against a closed form, against a
control, or against a fine run of the whole body (tier 2). No case of this part is
compared with a measurement yet, and no campaign was run; what is open is listed in
section 8. Plan: `docs/17_twin_boundary_fracture_research_plan.md`. Case documents:
`docs/19`, `docs/21` to `docs/24`. Reproduction: `docs/reproduce_twin.md`,
`docs/workflow_global_local_plate.md`. Set-up of a case: `docs/workflow_twin.md`. Every
deck named here is a complete input: `pinnacle run <deck>`. The companion report on the
twin models themselves is `twin_boundary_pinnacle_benchmark_report.md` (Part VI).

## Abstract

Twin boundaries and the places where a twin is blocked are sites of damage in hexagonal
metals, and a model of that damage has to let the crack path, the twin and plastic
relaxation compete without prescribing any of them. This report gives the first
verification of three capabilities added to the open framework PINNACLE for that purpose,
on magnesium and on the Al 2219 plate of Part II. First, the fracture energy of the
phase-field damage model became a field: with a prescribed twin lamella whose two
boundaries carry a quarter of the bulk fracture energy, the bulk damage agrees with the
closed form to 0.02 % and the damage on the boundaries lies inside its bounds. Second,
damage became a row of the same Newton solve as the displacement and the twin order
parameter: a thickening lamella breaks the plate where it meets a fixed face, at 2.6 %
strain with the weak boundary and at 3.2 % with a uniform fracture energy; with slip in
the parent and in the twin lattice the same corner reaches a damage of 0.84 at 3.2 %
strain and the plate has not broken. A control run showed that at two elements per
boundary half-width a part of the damage on an inclined twin boundary is a mesh effect
(1.75 times the matrix value where it should be 1), which falls to 1.4 at six elements.
Third, a global-local pipeline supplies that resolution locally: a fine patch driven by
the displacement of a coarse run reproduces the damage of a fine run of the whole lamella
plate to 4.7 % where the coarse run is off by 36 %, at a sixth of the cost; an
alternating Schwarz iteration feeds the patch back into the coarse run.
On the Al 2219 plate of Part II the same pipeline reproduces the fine plate to 3 to 4 %
in damage at 40 % of its cost while the coarse plate has not localized, but the patch
then breaks with the coarse plate that drives it (first damage of 0.8 at 16.25 % strain
against 17.50 % for the fine plate), and six alternating passes recover 0.16 % of that
difference without converging, at 3.4 times the cost of the fine plate: a patch that
holds only part of the failing zone corrects neither the fracture strain nor the crack
path.
The interface weakening is an input per interface type, the fracture values of the
magnesium cases are assumed, and cohesive interface elements, a trained operator as the
patch and every measured case are open.

## 1. Introduction

"Twin-boundary fracture" covers several mechanisms that the literature keeps apart
(`docs/17` section 4.1): voids and cracks at contraction and double twins of magnesium
alloys, where basal slip localizes inside the twin (ardeljan 2018 double;
russell 2020 contraction); cracks where an incident twin meets a barrier twin
(grilli 2021 boundaries); stress concentrations at twin tips and intersections measured
without a crack; fatigue initiation parallel to annealing twins in nickel alloys;
separation of a twin boundary under hydrogen (ueki 2019 separation). In the cryogenic
alloys twins toughen. A twin boundary is therefore not a weak plane in general, and a
model that lowers the toughness at every twin boundary would be wrong for part of the
evidence: the interface property has to be an input per interface type. Slip can relax
the stress at a blocked twin (liu 2022 interaction), so a fracture driving force built on
the twin geometry alone misses the competition with plasticity.

Among the model classes (`docs/17` section 4.2), cohesive elements with a twin model need
interface elements and the crack path in advance, which PINNACLE does not have and the
author named as the drawback; two coupled phase fields for twin and crack
(clayton 2015 shear; hu 2026 microcrack) and an interface-weakened fracture energy
(chen 2019 deflection; hansendorr 2019 interface) need neither. The route taken here
makes the fracture energy a function of an interface indicator, which may be a prescribed
lamella, a grain-boundary function, or the twin order parameter itself, and then solves
twin, displacement and damage together. The literature search behind these statements
was made on abstracts and index summaries (`docs/17` section 0); only
(hu 2026 microcrack) and (yaghoobi 2022 detwinning) were read in full.

Resolving a twin boundary for damage is expensive (section 4.5), and the search found no
global-local demonstration with a twin phase field. Global-local schemes with a Schwarz
iteration are established for phase-field fracture (noii 2019 globallocal;
aldakheel 2021 multilevel; gerasimov 2018 nonintrusive; mota 2022 schwarz); PINNACLE had
no transfer between two meshes. The third part of this report is that pipeline, checked
on the lamella plate and, by the author's decision, on the Al 2219 plate of Part II,
which is the most extensively documented case of the study.

Section 2 gives the components and revisions. Section 3 treats the prescribed lamella
with weak boundaries, section 4 the twin field with damage, section 5 the same with slip,
section 6 the global-local pipeline on the lamella plate, section 7 on the Al 2219 plate.
Section 8 lists the limits and what was not obtained, section 9 the cost.

## 2. Methods

### 2.1 Framework components

**Table 1.** PINNACLE components used in this part, all added on the branch
`feat/twin-boundary-fracture`.

| Capability (section) | Components | Executioner | Added in |
|---|---|---|---|
| Fracture energy as a field (3) | `pfd_fracture` with `Gc_scale_function` | `staggered` (mechanics and damage) | ADR 0069 (Phase 49) |
| Interfaces and the lattice in a fracture run (3) | function `interface_band` (planes, twin lamellae, Voronoi boundaries); twin lamellae in `[OrientationField]`; `pfd_fracture anisotropy = cleavage` with one structural tensor per element; aux kernel `function_field` | `staggered` | ADR 0070 (Phase 51) |
| Twin, displacement and damage in one solve (4) | `stress_divergence` with `eigenstrain` and `damage_variable`; `pfd_evolution` as a row of the block solve; `pfd_fracture` with `Gc_interface_variable`; kernel hook `commit_state` for the history field | `pf_fem_transient` | ADR 0073 (Phase 55) |
| Slip in that solve (5) | material `crystal_slip`; `stress_divergence plasticity` | `pf_fem_transient` with `line_search = backtracking` | ADR 0077 (Phase 59) |
| One-way sub-model (6, 7) | utility `field_series_recorder`; function `field_series` with components and interpolation in the elements of another mesh; `dirichlet value_functions` | any FE executioner | ADR 0074 (Phase 56) |
| Two-way iteration (6, 7) | executioner `schwarz_alternating`, which owns the global executioner and runs a local deck; `[Mesh] node_set_boxes` | `schwarz_alternating` | ADR 0075 (Phase 57) |
| Patch placed by an indicator (6) | `[Mesh] keep_box` (node set `cut`); `schwarz_alternating` with `indicator_file` | `schwarz_alternating` | ADR 0076 (Phase 58) |

### 2.2 Solution routes

All cases are solved on the finite-element route. On the PINN+FEM route a patch of the
global-local iteration may start each load step from a network prediction that Newton
corrects; a PINNACLE test runs the same crystal-plasticity and damage patch on both
routes inside the iteration (section 6.4). A network without the Newton correction as
the patch, the pure network route and a surrogate of the fracture result are not built
for these cases and are reported as open.

### 2.3 Independent references

Section 3: the closed form of the AT2 damage under a uniform tensile energy. Section 4:
the closed-form strength of the AT2 bar, and a control run with a uniform fracture
energy. Section 5: the run of section 4 as the limit without slip. Sections 6 and 7: a
fine run of the whole body, made with the same code; these comparisons measure the
error of the patch, not of the model.

### 2.4 Accuracy tiers and provenance

Accuracy tiers follow `PROJECT_GUIDELINES.md` section 5 (tier 1 consistency within the
code, tier 2 agreement with an independent numerical or closed-form solution, tier 3 with
a published result, tier 4 with experiment). Every case of this report is tier 2 or
below, as stated in its section. Every parameter carries a provenance tag. The fracture
parameters of the magnesium cases are `assumed` and chosen for a strength that lets the
case run; they are not properties of magnesium.

### 2.5 Hardware and revisions

Compute host rocm-server (AMD Ryzen AI Max+ 395, 16 cores), CPU only, float64. Magnesium
cases: NumPy backend, one process with four threads. Al 2219 plate: Torch on the CPU, two
threads per run. PINNACLE branch `feat/twin-boundary-fracture`: the cases of sections 3,
4 and 6 were first run in a cloud container at `29e244e` to `3f48ba3` and rerun on the
host at `804574a` with the same numbers (ledger row `twin-verify-804574a`); section 5 is
from `44b5a40`, at which section 4 was run once more with the same numbers; section 7
is from `804574a`. Wall times are those of the host.

## 3. A prescribed twin lamella with weak boundaries

### 3.1 Purpose

The smallest case in which a twin boundary enters a fracture run: the lamella is
prescribed, the plate is elastic, and the three pieces a twinned microstructure needs
(the lattice of the twin, a fracture energy that is lower on its boundaries, the cleavage
plane of the local lattice) act in one solve. Case B1 of `docs/17`.

### 3.2 Governing equations

AT2 phase-field damage (miehe 2010 thermodynamically) with a fracture energy scaled by a
function of position $s(x)$ and a structural tensor in the gradient term:

$$
\frac{G_c\, s(x)}{l_0}\, d - \nabla\cdot\left( G_c\, s(x)\, l_0\, A(x) \nabla d \right)
= 2 (1 - d)\, \mathcal H, \qquad A = I - w\, n_c \otimes n_c ,
$$

with $\mathcal H$ the largest tensile elastic energy reached and $n_c$ the cleavage-plane
normal of the lattice of the element (the basal plane here). The function `interface_band`
gives $s = 1$ in the bulk and a lower value on the two boundaries of the lamella, with a
smooth band of stated width; the lamella plane follows from the crystal, the twin family
and the variant. Under a uniform tensile energy the damage is

$$
d = \frac{2\mathcal H}{G_c\, s / l_0 + 2\mathcal H} .
$$

On a boundary of scale $s$ the damage lies between the bulk value and the value a band
much wider than $l_0$ would reach.

### 3.3 Parameters

A $100\times100$ µm plate of one magnesium crystal in plane stress, c axis along $y$,
pulled along $x$ to 0.1 % strain in one load step; one $\{10\bar12\}$ lamella 12 µm thick
through the center; $40\times40$ elements.

**Table 2.** Parameters of case B1.

| Quantity | Value | Provenance |
|---|---|---|
| $C_{11}$, $C_{12}$ | 63.5, 25.9 GPa | `reported_table`, (hu 2026 microcrack) Table 1 |
| Young modulus, Poisson ratio | 48,490 MPa, 0.2897 | `derived`, isotropic solid as in that paper |
| damage length $l_0$ | 5 µm | `reported_table`, same table |
| fracture-energy multiplier on the boundary | 0.25 | `reported_table`, same table (given there for high-angle grain boundaries); its use on a twin boundary is `assumed` |
| bulk fracture energy $G_c$ | 1.2 J/m² | `assumed` |
| band width | 5 µm | `assumed`: two elements |
| $c/a$, lamella thickness, cleavage weight $w$ | 1.624, 12 µm, 0.5 | `assumed` |

The source uses $G_c = 0.05$ J/m² in the grain interior and states that its parameters
serve a qualitative comparison; with $l_0 = 5$ µm that value puts the AT2 strength of the
bulk at about 7 MPa and is not taken over. The profile of the multiplier also differs:
the source solves a screened Poisson equation, `interface_band` is a Gaussian band; they
agree on the boundary and differ in the tails.

### 3.4 Cases and results

Deck `decks/twin/B1_mg_twin_lamella_plate.i`. For the plate, $2\mathcal H =
[\lambda^*(1-\nu)^2 + 2\mu]\,\varepsilon^2 = 0.04533$ MPa at $\varepsilon = 10^{-3}$.

**Table 3.** Case B1. Tier 2.

| Quantity | PINNACLE | Closed form | Deviation |
|---|---|---|---|
| damage far from the lamella | 0.158919 | 0.158882 | +0.02 % |
| spread of the damage there | 0.00034 | 0 | |
| peak damage on the twin boundaries | 0.2609 | between 0.1589 and 0.4304 | inside the bounds |
| maximum of the damage over the plate | 0.2609 | on a twin boundary | as expected |
| damage in the middle of the lamella | 0.2003 | none | |
| multiplier at the nodes, minimum and maximum | 0.2502, 1.0000 | 0.25 on the plane, 1 | |
| elements given the twinned lattice | 262 of 1,600 | | |

![B1](../../figures/twin/B1_mg_twin_lamella_plate.png)

**Figure 1.** Case B1. Multiplier of the fracture energy, damage field, and damage against
the distance from the lamella. One load step in an elastic plate: the case has no
stress-strain curve and no animation.

The damage is uniform away from the lamella and rises in two parallel bands along the
trace of the twin plane, 43° from the $x$ axis. The middle of the lamella is above the
bulk value because the two bands, each of the order of $l_0$ wide, overlap across 12 µm.

### 3.5 What to expect when the parameters change

- **Multiplier on the boundary.** The damage on the boundary moves between the two
  bounds with it; the bulk does not change.
- **Band width against $l_0$.** The peak on the boundary is bounded, not predicted: for a
  band of the width of $l_0$ the apparent toughness differs from the assigned one and has
  to be calibrated numerically (hansendorr 2019 interface). The dependence on the ratio is
  case B2 of `docs/17`, a series of runs that was not made.
- **Cleavage weight.** In a uniform field the gradient term vanishes, so the tensor acts
  only across the bands; its own check is a PINNACLE unit test of the direction-dependent
  crack energy.
- **The weakening itself** is an input. Whether a coherent twin boundary of magnesium is
  weaker than the lattice, and by how much, is not established by this run.

### 3.6 Cost

Below 1 s on the host (1,681 nodes, one load step).

## 4. A twin that grows, with damage

### 4.1 Purpose

The twin is now the order parameter of Part VI and evolves under load; the damage has to
follow a boundary that moves, and the twin has to feel the damage. This is the first step
toward case B7 of `docs/17` and is named B7a: it has no slip.

### 4.2 Governing equations

Three fields in one Newton iteration per time step: displacement $u$, twin order
parameter $\eta$, damage $d$.

$$
\nabla\cdot\left[ (1-d)^2\, C : (\varepsilon - \varepsilon^*) \right] = 0, \qquad
\varepsilon^* = h(\eta)\, \gamma_{tw}\, \mathrm{sym}(m\otimes n),
$$

$$
\dot\eta = -L \left[ f'(\eta) - \kappa\nabla^2\eta - (1-d)^2\, h'(\eta)\, \sigma_0 : \varepsilon_0 \right],
$$

$$
v\, \dot d + \frac{G_c\, s(\eta)}{l_0}\, d - \nabla\cdot\left( G_c\, s(\eta)\, l_0 \nabla d \right) = 2(1-d)\, \mathcal H,
\qquad s(\eta) = 1 - (1-k)\, 16\, \eta^2 (1-\eta)^2 .
$$

$\sigma_0$ is the stress without damage, $\mathcal H$ the largest
$\psi_0 = \tfrac12(\varepsilon-\varepsilon^*):C:(\varepsilon-\varepsilon^*)$ over the
accepted steps, $v$ a viscosity. $s$ is 1 in parent and twin and $k$ in the middle of the
boundary. Twin and crack are coupled in three ways: damage removes the stress that drives
the twin; the twin strain changes the energy that drives the damage; the fracture energy
is lower on the twin boundary. Not in the model: a split of the energy into tension and
compression, crack faces that stop a twin by contact, and the degradation of the
twin-boundary energy by the crack that (hu 2026 microcrack) has.

### 4.3 Parameters

The magnesium plate of Part VI, section 5 ($40\times60$ µm, plane strain, c axis along
$y$, 1 µm elements), with a lamella 8 µm thick and a boundary half-width of 2 µm. The top
face moves at 1 µm/s from the stress-free elongation of the seeded twin (0.705 µm), 24
steps of 0.05 s; the bottom face is fixed in both directions.

**Table 4.** Parameters of case B7a that differ from Part VI, Table 6.

| Quantity | Value | Provenance |
|---|---|---|
| gradient coefficient $\kappa$ | 70.8 MPa µm² | `assumed`: half-width 2 µm, two elements |
| mobility $L$ | 0.03 /(MPa s) | `assumed`: the table value 0.56 lets the twin follow the load without stress; it is lowered so that stress builds within the run |
| fracture energy $G_c$, length $l_0$ | 67 J/m², 2 µm | `assumed`, chosen for the strength below; not a property of magnesium |
| viscosity $v$ | 0.5 MPa s | `assumed` |
| multiplier $k$ on the boundary | 0.25 | `reported_table` for high-angle grain boundaries, (hu 2026 microcrack) Table 1; on a twin boundary `assumed` |

Closed-form strength of the AT2 bar, $(9/16)\sqrt{E G_c/(3 l_0)}$: 414 MPa in the crystal
and 207 MPa in the middle of the boundary.

### 4.4 Cases and results

Deck `decks/twin/B7a_mg_twin_lamella_damage.i` and a control with $k = 1$ (uniform
fracture energy), written by the check script.

**Table 5.** Case B7a and its control. Tier 2 (consistency; the control separates the
effect of the weak boundary).

| Quantity | Boundary at $0.25\,G_c$ | Uniform $G_c$ (control) |
|---|---|---|
| twin fraction, first step → end | 0.182 → 0.403 | 0.182 → 0.407 |
| damage first above 0.99 at | $t = 0.85$ s, 2.59 % strain | $t = 1.20$ s, 3.18 % strain |
| where | bottom right corner, $x \ge 36$ µm, $y \le 1$ µm | the same corner |
| largest damage at the upper end of the lamella | 0.48 | 0.18 |
| damage on the twin boundary ($0.3 < \eta < 0.7$) | 0.116 | 0.050 |
| damage in the middle of the twin | 0.038 | 0.037 |
| damage in the matrix, more than 18 µm away | 0.027 | 0.028 |
| boundary over matrix | 4.3 | 1.75 |
| largest mean axial stress | 208.7 MPa at 2.84 % strain | 225.5 MPa at the end, still rising |
| steps not converged | 0 of 24 | 0 of 24 |
| Newton iterations per step | 6 at most | 6 at most |

![B7a](../../figures/twin/B7a_mg_twin_lamella_damage.png)

**Figure 2.** Case B7a. From the left: $\eta$ at the end; damage at the end with the weak
boundary and with a uniform fracture energy (color scale cut at 0.3; the bright corners
are at 1); largest damage and twin fraction against time; mean axial stress against mean
axial strain of the plate.

1. **The plate breaks where the thickening twin reaches the fixed face.** The bottom face
   cannot follow the twin shear, the elastic energy concentrates at the lower end of the
   lamella, and the damage runs to 1 there. At the upper end, where the face may slide, it
   stays at 0.18 to 0.48. This happens with a uniform fracture energy as well: it is a
   result of the twin strain against a constraint, not of the weak boundary.
2. **The weak boundary brings the break forward**, from 3.18 % to 2.59 % strain, and the
   stress-strain curve passes its peak at 209 MPa.
3. **The twin fraction is the same in both runs** to 1 %: up to the break the damage does
   not change the thickening.
4. **Damage does not decrease** in any step, in the mean or at the least damaged node.

### 4.5 A limit of the resolution, found with the control

A planar twin boundary in an isotropic crystal carries no stress of its own: the twin
strain is a shear on the boundary plane and is compatible across it. With a uniform
fracture energy the damage on the boundary should equal the damage beside it. In the
control it is 1.75 times the matrix value. The excess is a discretization effect of a
diffuse boundary inclined to the mesh.

**Table 6.** Damage on the boundary over damage in the matrix with a uniform fracture
energy, against the mesh (PINNACLE example of the same plate: 0.3 s, lamella 12 µm,
half-width 1.5 µm).

| Elements per boundary half-width | 1.5 | 3 | 6 |
|---|---|---|---|
| boundary over matrix | 5.5 | 2.4 | 1.4 |

Consequences. Of the ratio 4.3 in Table 5, the 1.75 of the control is this effect: the
statement "the weak boundary raises the damage on it by a factor of about 2.3 over the
control" is supported, an absolute value of the damage on the boundary is not. A case in
which the damage on a twin boundary is the result needs six or more elements per
half-width, or a boundary aligned with the mesh; for this plate that is nine times the
elements. The break at the fixed face is present in both runs at a damage of 1 and does
not rest on this effect.

### 4.6 What to expect when the parameters change

- **Multiplier $k$.** A weaker boundary brings the break forward and widens it; the place
  of the break does not move.
- **Mobility against the loading rate.** With the table mobility the twin follows the
  load at a few MPa (Part VI, section 5) and nothing breaks; the break needs a twin that
  lags the load or is blocked.
- **$G_c$, $l_0$, viscosity.** The time of the break depends on all three; they are
  assumed.
- **Boundary conditions.** The break is at the face that is fixed in both directions; a
  lamella two boundary half-widths away from such a corner does not start there.
- **Compression.** The whole elastic energy drives the damage, so a compressed region is
  damaged as a stretched one. A case with compressive regions needs the split.

### 4.7 Cost

39 s and 37 s on the host (2,501 nodes, four unknowns per node, 24 steps).

## 5. The same plate with slip

### 5.1 Purpose

In a real crystal the stress at a blocked twin is relaxed by slip, and this is the main
difference between section 4 and the model of (hu 2026 microcrack). With slip in the
solve (Part VI, section 7) the question is what it changes in the damage.

### 5.2 Governing equations

Those of section 4.2 with the stress $(1-d)^2\, C : (\varepsilon - \varepsilon^*(\eta) -
\varepsilon^p)$ and the slip law of Part VI, section 7.2: power-law slip on the systems
of the parent, weight $1 - h(\eta)$, and of the reoriented twin lattice, weight
$h(\eta)$, with saturation hardening. The twin row and the damage row read the stress
that slip leaves; the energy that drives the damage is the elastic energy
$\tfrac12 \varepsilon^{el} : C : \varepsilon^{el}$. The plastic work can be added to the
driving energy with a prefactor and a threshold, as in Part II; it is not used here.

### 5.3 Parameters

Those of section 4.3 and the slip set of Part VI, Table 9: initial resistances 5, 45 and
70 MPa, hardening moduli 7,000, 12,000 and 10,000 MPa, saturation resistances 20, 97 and
150 MPa and exponents 1, 1, 2 for basal, prismatic and pyramidal $\langle c+a\rangle$
slip (`reported_table`, (yaghoobi 2022 detwinning) Table 3, calibrated there for Mg-4Al
in a finite-strain polycrystal model; their use here is `assumed`); reference rate
$10^{-3}$ /s and exponent 20 (`assumed`).

### 5.4 Cases and results

Deck `decks/twin/B7b_mg_twin_lamella_slip_damage.i` against the deck of section 4.

**Table 7.** The lamella plate with and without slip, weak boundary in both. Tier 2
(consistency with the limit without slip).

| Quantity | With slip (B7b) | Without slip (B7a) |
|---|---|---|
| largest damage at the end (3.18 % strain) | 0.84 | 1.00 |
| damage first above 0.99 | not in the run | 2.59 % strain |
| largest damage first above 0.5 | $t = 1.10$ s, 3.01 % strain | $t = 0.70$ s, 2.34 % strain |
| place of the largest damage | $x = 40$, $y = 0$ µm | $x = 38$, $y = 0$ µm |
| largest damage at the upper end of the lamella | 0.155 | 0.481 |
| damage on the twin boundary | 0.072 | 0.116 |
| damage in the middle of the twin | 0.030 | 0.038 |
| damage in the matrix | 0.022 | 0.027 |
| mean axial stress at the end | 193.0 MPa, rising | 206.8 MPa, past its peak of 208.7 MPa |
| largest accumulated slip | 0.29 at $x = 39.5$, $y = 0.5$ µm | |
| elastic energy / plastic work at the end | 1,680 / 1,200 MPa µm² | 2,170 MPa µm² / none |
| steps converged; Newton iterations per step at most | 24 of 24; 8 | 24 of 24; 6 |
| stress updates at a quadrature point that did not converge | 0 | |

![B7b](../../figures/twin/B7b_mg_twin_lamella_slip_damage.png)

**Figure 3.** Case B7b. From the left: $\eta$ at the end; accumulated slip at the end
(color scale cut at 0.1; 0.29 in the corner); damage at the end with and without slip
(color scale cut at 0.3); mean axial stress (lines) and largest damage (dashed) against
the mean axial strain.

![B7b evolution](../../figures/twin/B7b_mg_twin_lamella_slip_damage_evolution.png)

**Figure 4.** Damage where its largest value first passes 0.5 (left) and at the end of
the run (right), with slip (top) and without (bottom), on the full scale. Animation of
the two runs over the load path:
`figures/twin/B7b_mg_twin_lamella_slip_damage_evolution.gif`.

1. **Slip relaxes the place where the twin is blocked.** The largest slip is in the
   element of the corner where case B7a breaks. The damage there passes 0.5 at 3.01 %
   strain instead of 2.34 % and is 0.84 at the end of the run; it is still rising, so the
   break is delayed, not removed.
2. **The damage on the twin boundary falls** from 0.116 to 0.072, and at the upper end of
   the lamella from 0.48 to 0.16. Slip is largest beside the boundaries (Part VI,
   Table 10).
3. **The stress-strain curve has no peak within the run**: 193 MPa and rising, against a
   peak of 209 MPa without slip.
4. **The solve is as robust as without slip**: every step and every stress update
   converge, and the damage does not decrease in any step.

### 5.5 What to expect when the parameters change

- **Hardening.** It decides how much of the misfit slip can take. With the source's
  hardening basal slip saturates at 20 MPa after a slip of about 0.01, and the corner
  reaches 0.84. The PINNACLE example of this kind of plate uses slow demonstration
  hardening (moduli 50, 200, 200 MPa) and a 12 µm lamella, and its largest damage is 0.33
  against 1 without slip. A statement on a real twin tip needs the hardening of the
  material at the strains of the tip (0.3 here, far beyond the 2 % of the source's
  calibration).
- **Plastic work in the driving force.** Not used. With it, the corner of largest slip
  would be driven toward damage by the work as well; the two effects of slip then
  compete, as in the ductile cases of Parts II and III.
- **Rate.** Slip rate and twin mobility are rates per second; a slower pull gives slip
  and twin more time and lowers the stress at the corner.

### 5.6 Cost

72 s on the host against 39 s without slip.

## 6. A fine patch in a coarse run: the global-local pipeline on the lamella plate

### 6.1 Purpose

Section 4.5 asks for six elements per boundary half-width where the damage on a twin
boundary is the result. A global-local scheme supplies that resolution in a patch and
leaves the rest of the body coarse. This section checks the pipeline on the plate of
section 4, where the fine run of the whole plate is affordable as a reference. Cases C1a
and C1b.

### 6.2 Method

**One-way sub-model.** The whole plate is run on a coarse mesh with its real boundary
conditions, and the nodal displacement is stored at every accepted step. A region around
the feature is run on a fine mesh with the same equations; on its faces the displacement
is prescribed at every node, interpolated from the stored field with the shape functions
of the coarse mesh in space and linearly in time. Only the displacement is passed; the
twin order parameter and the damage of the patch start from the same initial condition
and evolve on their own.

**Two-way iteration.** The alternating Schwarz method over whole histories: in addition,
the coarse nodes inside an inner box of the patch follow the displacement of the patch,
and the two runs are repeated until the displacement the patch hands back changes by
less than a tolerance. The first pass is the one-way sub-model. No traction or stiffness
is passed back, so the meshes need not match on an interface.

**Patch placed by an indicator.** The local deck may hold a fine mesh of the whole body;
the elements inside a box are kept and the cut faces get the coarse displacement. The
box is put around the nodes where a stored field of the coarse run passed a threshold,
with a margin, and grows by union from pass to pass.

### 6.3 Parameters

The plate of section 4.3, run to 0.7 s in 14 steps, before it breaks at its fixed face.

**Table 8.** Runs of cases C1a and C1b.

| Run | Region | Element size | Nodes |
|---|---|---|---|
| global | whole plate | 1 µm | 2,501 |
| patch | $8 < x < 32$, $14 < y < 46$ µm | 1/3 µm | 7,081 |
| reference | whole plate | 1/3 µm | 21,901 |

The patch is 14 µm away from the loaded and the fixed face; the lamella crosses it from
its left to its right face. One-third of a micrometer is six elements per boundary
half-width. Two-way: inner box $14 < x < 26$, $22 < y < 38$ µm (221 coarse nodes),
tolerance $10^{-3}$ on the relative change, Aitken acceleration. The comparison is made
at 0.7 s at the nodes the meshes share, inside the patch and 2 µm away from its faces.

### 6.4 Cases and results

Decks: `decks/twin/C1a_mg_twin_lamella_patch.i`; the global, reference and two-way decks
are derived from the deck of section 4 by the check scripts.

**Table 9.** Patch interior at 0.7 s against the fine run of the whole plate. Tier 2.

| Quantity | Global, 1 µm | Patch, one-way | Patch, two-way | Reference, 1/3 µm |
|---|---|---|---|---|
| damage: relative L2 difference from the reference | 36.0 % | 4.7 % | 4.2 % | |
| damage: largest difference | 0.035 | 0.0063 | 0.0059 | |
| twin order parameter: relative L2 difference | 1.6 % | 1.07 % | 0.94 % | |
| damage on the twin boundary | 0.093 | 0.0653 | 0.0654 | 0.0652 |
| damage in the middle of the twin | 0.041 | 0.0347 | 0.0350 | 0.0374 |
| boundary over matrix | 2.62 | 1.95 | 1.95 | 1.99 |
| wall time | 19 s | 63 s (with the global run 82 s) | 182 s, two passes | 471 s |

![C1a](../../figures/twin/C1a_mg_twin_lamella_patch.png)

**Figure 5.** Case C1a. Damage at 0.7 s in the patch region for the coarse run, the patch
and the reference (same color scale), and along a line across the lamella through the
plate center. The runs end before the break; the stress-strain curve of the plate is that
of Figure 2 up to 2.3 % strain.

![C1b](../../figures/twin/C1b_mg_twin_lamella_two_way.png)

**Figure 6.** Case C1b. Difference of the damage from the reference for the one-way and
the two-way patch (same color scale), and the change of the fed-back displacement per
pass.

1. The one-way patch reproduces the damage of the fine whole plate to 4.7 %; the coarse
   run that drives it is off by 36 %. The damage on the twin boundary agrees to 0.2 %.
   The coarse displacement is good enough as boundary data even though the coarse damage
   is not good enough as a result.
2. Global run and patch together take 82 s against 471 s, a factor of 5.7 (6.2 in the
   cloud container, where the runs were made first).
3. The two-way iteration converges in two passes (change of the fed-back displacement
   $9.5\times10^{-4}$) and changes little: 4.2 % against 4.7 %. That is the finding. The
   iteration corrects the stiffness the coarse run assigns to the patch region; here the
   coarse mesh resolves the lamella in the displacement and the damage is below 0.1, so
   that stiffness is already right. The remaining 4 % sits in the middle of the twin and
   near the patch faces, where the patch is held to the wider boundary of the coarse
   twin.
4. An indicator-placed patch saves nothing on this plate: the lamella crosses the plate
   and the damage is highest along the whole boundary and at the fixed face, so a box
   around the indicated nodes is the plate. No such case was run here. On the framework's
   own example of an elastic plate with a hole and damage (generic constants, not a case
   of this study) the indicated patch holds 21 % of the fine nodes and gives the damage
   near the hole within 0.6 % of the fine plate, against 13 % for the first pass alone.
5. A patch on the PINN+FEM route runs inside the iteration: in a PINNACLE test the same
   crystal-plasticity and damage patch is solved by Newton and by a network prediction
   corrected by Newton (four load steps, two passes); the patch displacement of the two
   agrees to $10^{-4}$ of its largest value. The case is too small for a statement on
   cost.

### 6.5 What to expect when the parameters change

- **What the coarse run lacks.** Where it lacks only the resolution of a field inside the
  patch (the damage on a twin boundary), the one-way sub-model is enough. Where the patch
  holds what the coarse run cannot represent in its stiffness (a void the coarse mesh
  barely resolves, a crack, a strongly damaged zone), the two-way iteration is needed; on
  the framework's plate whose hole the coarse mesh barely resolves it takes the patch
  from 7.6 % to 0.5 % of the fine plate in four passes. The condition is that the patch
  holds the whole of that zone: on the Al 2219 plate it does not, and the iteration
  neither converges nor repairs the coarse run (section 7).
- **Distance of the patch faces from the feature.** The differences are largest near the
  faces; 2 µm are left out of the comparison here.
- **State of the patch.** Passing the displacement alone works because the initial
  lamella is a formula. A patch with plastic history that is switched on during a run
  would need the state as well; in this pipeline a pass is a whole history.

### 6.6 Cost

Table 9. The patch costs 13 % of the fine plate, the coarse run 4 %.

## 7. The global-local pipeline on the Al 2219 plate of Part II

### 7.1 Purpose

By the author's decision the pipeline is verified on the perforated Al 2219 plate of
Part II, the most extensively documented case of the study. Part II found that the strain
at which the first node reaches a damage of 0.8 moves with the mesh at a fixed damage
length: 16.17 % at 5 µm elements (h20) and 17.50 % at 1.25 µm (h80). The questions: does
a fine patch around the hole, driven by the coarse plate, give the answer of the fine
plate near the hole, at what cost, and what happens when the coarse plate localizes
before the fine one.

### 7.2 Model and set-up

The base case of Part II without change: the 100 × 50 × 1 µm plate with a 5 µm hole and
30 grains of (rezwan 2025 intragranular), crystal plasticity with the set calibrated in
Part I against the tensile curve of (vaughan 2024 mechanistic) (`calibrated`),
total-Lagrangian balance, AT2 damage with the plastic work in the driving force,
$G_c = 1{,}122.66$ MPa µm at $l_0 = 5$ µm (`calibrated`, Part II), solved staggered. Strain
increment 0.2/256 per step at $10^{-3}$ /s, 232 steps planned (18.125 %).

**Table 10.** Runs of the plate check (deck
`decks/pfd_study/cp/bunge/global_local_h20_h80.i`, driver `scripts/pfd_global_local.py`).

| Run | Mesh | Elements / nodes | Conditions |
|---|---|---|---|
| global | h20, whole plate | 308 / 700 | Part II; displacement stored at every accepted step |
| patch, one-way | elements of h80 in $30 < x < 70$, $5 < y < 45$ µm | 1,056 / 2,272 | cut faces follow the stored displacement; no damage condition on them |
| patch, two-way | the same | | and the global nodes in $40 < x < 60$, $15 < y < 35$ µm follow the patch; tolerance $10^{-3}$, Aitken, 6 passes at most |
| reference | h80, whole plate | 3,232 / 6,736 | Part II |

The patch is a part of the reference mesh, with the same nodes and the same grains. The
comparison is made in the patch less 5 µm at its cut faces, at equal nominal strain
(every run writes its fields every fourth step).

### 7.3 Results

**Table 11.** The runs. Tier 2.

| Run | Ended at | First node at $d = 0.8$ | Largest nominal stress | Wall time |
|---|---|---|---|---|
| global, h20 | 16.33 % (step 209) | 16.17 % | 559.9 MPa at 14.38 % | 502 s |
| patch, one-way | 16.33 %, with the stored displacement | 16.25 % | | 2,162 s |
| reference, h80 | 17.58 % (step 225) | 17.50 % | 537.5 MPa at 15.70 % | 6,461 s |
| two-way, last of 6 passes | patch 16.41 % (step 210) | patch 16.41 %; global 16.33 % | global 554.2 MPa at 14.77 % | 22,041 s |

The two whole plates reproduce the mesh sweep of Part II. Each stops when its mechanics
no longer converges while the ligament below the hole breaks; none reaches 18.125 %.

**Table 12.** Damage in the patch interior against the fine plate at equal strain,
relative L2 difference. Tier 2.

| Nominal strain | Global, h20 | Patch, one-way | Global, two-way | Patch, two-way | Largest damage: global / patch one-way / patch two-way / reference |
|---|---|---|---|---|---|
| 2.19 % | 4.9 % | 3.2 % | 3.7 % | 2.8 % | 0.097 / 0.096 / 0.095 / 0.094 |
| 6.25 % | 5.2 % | 2.6 % | 4.9 % | 3.1 % | 0.264 / 0.261 / 0.261 / 0.256 |
| 10.31 % | 5.7 % | 2.9 % | 5.8 % | 3.5 % | 0.412 / 0.407 / 0.408 / 0.398 |
| 14.06 % | 7.6 % | 4.0 % | 7.9 % | 4.6 % | 0.552 / 0.542 / 0.545 / 0.522 |
| 15.62 % | 12.1 % | 6.5 % | 10.9 % | 6.5 % | 0.653 / 0.622 / 0.622 / 0.580 |
| 15.94 % | 15.6 % | 8.6 % | 12.6 % | 7.7 % | 0.709 / 0.658 / 0.647 / 0.594 |
| 16.25 % | 29.8 % | 19.3 % | 17.2 % | 11.1 % | 0.892 / 0.818 / 0.707 / 0.609 |

![Plate](../../figures/pfd/global_local_h20_h80.png)

**Figure 7.** Al 2219 plate. Left: damage in the patch region for the reference, the
global run and the patch, one-way and two-way (last pass), at initiation (15.94 %, the
last snapshot before any run reaches $d = 0.8$), at the last strain all runs share
(16.25 %) and at the end of each run; the global run of the two-way mode is shown up to
the end of its patch. Right,
from the top: nominal stress against nominal strain of the two whole plates; largest
nodal damage; difference of the damage from the reference. The field series of each run
is its animation.

1. **Before localization the patch halves the error of the coarse plate**, 2.6 to 4.0 %
   against 5.2 to 7.6 % up to 14 % strain. The damage of this ductile model is diffuse,
   so the coarse plate is already close and the gain is smaller than on the lamella plate
   (4.7 % against 36 %).
2. **The one-way patch inherits the early localization of the coarse plate.** Its first
   node reaches $d = 0.8$ at 16.25 %, next to the coarse plate (16.17 %) and far from the
   fine plate (17.50 %). Its faces carry the displacement of a plate that is breaking on
   the coarse mesh. A one-way patch does not correct a fracture strain, and it does not
   correct the crack path: the coarse run and the patch break straight below the hole,
   the fine plate along a band that leaves the hole toward $x = 55$ µm.
3. **The stress-strain curve stays that of the coarse plate**: 4.8 % above the fine
   plate at 10 % strain, peak 559.9 against 537.5 MPa, and the drop 1.3 % strain early.
4. **Free cut faces are not what limits the patch.** The damage on them passes 0.1 at
   2.5 % strain and reaches 0.76; the difference in the interior is nonetheless 3 to 4 %
   until the plate localizes.
5. **Cost.** Global run and patch take 2,664 s against 6,461 s, a factor of 2.4.
6. **The two-way iteration does not converge and repairs little.** The change of the
   fed-back displacement falls from $6.9\times10^{-2}$ to $3\times10^{-2}$ in three
   passes and stays there (tolerance $10^{-3}$, six passes). In the last pass the patch
   reaches $d = 0.8$ at 16.41 % and the coarse plate at 16.33 %: of the 1.25 % strain
   between the one-way patch and the fine plate, 0.16 % is recovered. At 16.25 % the
   patch is 11 % from the fine plate instead of 19 %; before localization it is not
   better than the one-way patch (2.8 to 4.6 %). The stress of the coarse plate moves a
   quarter of the way to the fine plate (529 against 535 and 511 MPa at 10 % strain).
   The six passes take 22,041 s, 3.4 times the fine plate.
7. **Why, as far as the runs show** (an interpretation, not checked by a further run).
   The band that breaks the plate runs from the hole to the lower plate edge. The patch
   ends 5 µm and the fed-back box 15 µm above that edge, so coarse elements of the
   ligament still localize on the coarse mesh, and the feedback is a displacement and not
   a force. On the lamella plate of section 6 the patch held the whole feature; here it
   holds part of the zone that fails.

For the use of the pipeline this gives a rule: a one-way patch is a cheap and valid
refinement while the coarse body has not localized; a fracture strain or a crack path
that the coarse mesh gets wrong is not repaired by a patch that holds only part of the
failing zone.

### 7.4 What to expect when the parameters change

- **A coarser or finer global mesh.** The patch can only be as good as the boundary data
  near the end of the path; with the h40 plate as the global run (first $d = 0.8$ at
  17.11 % in Part II) the gap to close is a third as large.
- **A taller patch.** The band of the fine plate reaches the lower plate edge outside the
  patch ($y < 5$ µm). A patch that spans the plate height holds the whole ligament and has
  the plate's free faces instead of two cut faces.
- **Overlap and kind of the feedback.** The feedback is a displacement on the inner
  box, 10 µm inside the cut faces; a wider box or a feedback of forces changes what the
  coarse plate takes from the patch.

Patch size, overlap and the global mesh are each a series of runs and were not varied.

### 7.5 Cost

Table 11. The patch holds 33 % of the fine elements and takes 33 % of the time of the
fine plate; the coarse plate takes 8 %; the two-way iteration 3.4 times the fine plate.

## 8. Limits and what was not obtained

**Limits of the models as built.**

- The weakening of an interface is an input per interface type; nothing here establishes
  it for a twin boundary of magnesium.
- The fracture parameters of the magnesium cases are assumed. The damage row has no
  tension-compression split, no contact of crack faces, no degradation of the
  twin-boundary energy by the crack.
- Small strain and one crystal orientation in the coupled solve; a polycrystal with a
  resolved twin, the setting of (hu 2026 microcrack), cannot be stated yet.
- Two elements per boundary half-width overstate the damage on an inclined twin boundary
  (section 4.5).
- On the Al 2219 plate the patch does not correct the fracture strain or the crack path
  of the coarse plate, and the two-way iteration does not converge there (section 7).
- The global-local pipeline passes the displacement only. No damage or state is handed to
  the patch, the feedback is a displacement and not a force, a pass is a whole history,
  and several indicated zones give one box. On the `staggered` route the recorder stores
  the displacement only, so the patch box is given by hand there.

**Not obtained.**

- Any tier 3 or tier 4 agreement. Open cases of `docs/17` section 8: crack deflection
  against penetration at an inclined weak interface (B1 as posed there) and the apparent
  toughness of a band against its width (B2), both series of runs; twin or crack in simple
  shear (B3); an incident twin on a barrier twin (B4); the twinned 304 bicrystal with and
  without hydrogen (B5), the one direct measurement found; first damage at a contraction
  twin (B6); case B7 as posed, with grain boundaries; annealing twins of a nickel alloy
  (B8); misorientation-dependent void sites in 316H (B9).
- Cohesive interface elements with a traction-separation law, and their comparison with
  the interface-weakened phase field (case B10; by the author's decision the last route).
- A crack that grows along a twin boundary, and a case with a crack inside the patch of
  the lamella plate.
- A trained operator as the patch, and the network routes of the coupled twin and damage
  solve.

## 9. Computational cost

**Table 13.** Wall times on the compute host (float64; magnesium cases one process with
four threads, plate runs two threads each).

| Case | Section | Size | Wall time |
|---|---|---|---|
| B1, prescribed lamella | 3 | 1,681 nodes, 1 load step | below 1 s |
| B7a, twin with damage, and its control | 4 | 2,501 nodes, 24 steps | 39 s, 37 s |
| B7b, with slip | 5 | 2,501 nodes, 24 steps | 72 s |
| C1a: global, patch, reference | 6 | 2,501 / 7,081 / 21,901 nodes, 14 steps | 19 s, 63 s, 471 s |
| C1b, two passes | 6 | as C1a | 182 s |
| Al 2219 plate: global h20, one-way patch, reference h80 | 7 | 308 / 1,056 / 3,232 elements, 209 to 225 steps | 502 s, 2,162 s, 6,461 s |
| Al 2219 plate, two-way, six passes | 7 | as above | 22,041 s |

## 10. References

- (aldakheel 2021 multilevel) F. Aldakheel et al., "Multilevel global-local techniques for adaptive ductile phase-field fracture", Computer Methods in Applied Mechanics and Engineering (2021). doi:10.1016/j.cma.2021.114175
- (ardeljan 2018 double) M. Ardeljan et al., "Explicit modeling of double twinning in AZ31 using crystal plasticity finite elements for predicting the mechanical fields for twin variant selection and fracture analyses", Acta Materialia (2018). doi:10.1016/j.actamat.2018.07.045
- (chen 2019 deflection) H. Chen et al., "A two-set order parameters phase-field modeling of crack deflection/penetration in a heterogeneous microstructure", Computer Methods in Applied Mechanics and Engineering (2019). doi:10.1016/j.cma.2019.01.014
- (clayton 2015 shear) J. D. Clayton et al., "Nonlinear phase field theory for fracture and twinning with analysis of simple shear", Philosophical Magazine (2015). doi:10.1080/14786435.2015.1076176
- (gerasimov 2018 nonintrusive) T. Gerasimov et al., "A non-intrusive global/local approach applied to phase-field modeling of brittle fracture", Advanced Modeling and Simulation in Engineering Sciences (2018). doi:10.1186/s40323-018-0105-8
- (grilli 2021 boundaries) N. Grilli et al., "Modelling the nucleation and propagation of cracks at twin boundaries", International Journal of Fracture (2021). doi:10.1007/s10704-021-00606-y
- (hansendorr 2019 interface) A. C. Hansen-Dörr et al., "Phase-field modelling of interface failure in brittle materials", Computer Methods in Applied Mechanics and Engineering (2019). doi:10.1016/j.cma.2018.11.020
- (hu 2026 microcrack) J. Hu, B. Xu, J. Xiong, C. Yu, G. Kang, "Crystal plasticity-twinning-fracture coupled phase field modeling of plastic deformation and microcrack initiation and propagation in Mg alloys", Journal of the Mechanics and Physics of Solids 217 (2026) 106823. doi:10.1016/j.jmps.2026.106823
- (liu 2022 interaction) C.-L. Liu et al., "Finite strain crystal plasticity-phase field modeling of twin, dislocation, and grain boundary interaction in hexagonal materials", Acta Materialia (2022). doi:10.1016/j.actamat.2022.118444
- (miehe 2010 thermodynamically) C. Miehe, F. Welschinger, M. Hofacker, "Thermodynamically consistent phase-field models of fracture: Variational principles and multi-field FE implementations", International Journal for Numerical Methods in Engineering 83 (2010) 1273-1311. doi:10.1002/nme.2861
- (mota 2022 schwarz) A. Mota et al., "The Schwarz alternating method for transient solid dynamics", International Journal for Numerical Methods in Engineering (2022). doi:10.1002/nme.6982
- (noii 2019 globallocal) N. Noii et al., "An adaptive global-local approach for phase-field modeling of anisotropic brittle fracture", Computer Methods in Applied Mechanics and Engineering (2019). doi:10.1016/j.cma.2019.112744
- (rezwan 2025 intragranular) A. Rezwan, N. Aragon, D. de Oca Zapiain, H. Lim, "Coupled phase field damage and crystal plasticity analysis of intragranular fracture: The role of crystallographic orientation and voids", International Journal of Plasticity 191 (2025) 104372. doi:10.1016/j.ijplas.2025.104372
- (russell 2020 contraction) W. D. Russell et al., "In situ characterization of the effect of twin-microstructure interactions on {10-12} tension and {10-11} contraction twin nucleation, growth and damage in magnesium", Metals (2020). doi:10.3390/met10111403
- (ueki 2019 separation) S. Ueki et al., "Crystallographic characterisation of hydrogen-induced twin boundary separation in type 304 stainless steel using micro-tensile testing", ISIJ International (2019). doi:10.2355/isijinternational.ISIJINT-2018-608
- (vaughan 2024 mechanistic) M. Vaughan, H. Lim, B. Pham, R. Seede, A. Polonsky, K. Johnson et al., "The mechanistic origins of heterogeneous void growth during ductile failure", Acta Materialia 274 (2024) 119977. doi:10.1016/j.actamat.2024.119977
- (yaghoobi 2022 detwinning) M. Yaghoobi et al., "Deformation twinning and detwinning in extruded Mg-4Al: in-situ experiment and crystal plasticity simulation", International Journal of Plasticity (2022). doi:10.1016/j.ijplas.2022.103345
