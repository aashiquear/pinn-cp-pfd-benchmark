# Fracture at twin boundaries with PINNACLE: interface-weakened phase-field damage, a coupled twin, slip and damage solve, a global-local pipeline, resolution switched on and taken back during the run, a cohesive interface, and a notched crystal against a published simulation (Part VII)

Status 2026-12-16, PINNACLE branch `feat/twin-boundary-fracture` at `5ee59a4`.
Validation stage of the plan. The cases of sections 3 to 9 are single cases against a
closed form, against a control, or against a fine run of the whole body (tier 2).
Section 10 compares two cases with a published phase-field simulation (tier 3, with two
calibrated seeds and stated differences). No case of this revision is compared with a
measurement, and no campaign was run; what is open is listed in section 11. Plan: `docs/17_twin_boundary_fracture_research_plan.md`.
Case documents: `docs/19`, `docs/21` to `docs/28`, `docs/31`, `docs/32`, `docs/35`,
`docs/36`, `docs/38`. Reproduction: `docs/reproduce_twin.md`,
`docs/workflow_global_local_plate.md`, `docs/workflow_dynamic_refinement_plate.md`.
Set-up of a case: `docs/workflow_twin.md`. Every
deck named here is a complete input: `pinnacle run <deck>`. The companion report on the
twin models themselves is `twin_boundary_pinnacle_benchmark_report.md` (Part VI).

## Abstract

Twin boundaries and the places where a twin is blocked are sites of damage in hexagonal
metals, and a model of that damage has to let the crack path, the twin and plastic
relaxation compete without prescribing any of them. This report gives the first
verification of five capabilities added to the open framework PINNACLE for that purpose
and a first comparison with a published simulation,
on magnesium and on the Al 2219 plate of Part II. First, the fracture energy of the
phase-field damage model became a field: with a prescribed twin lamella whose two
boundaries carry a quarter of the bulk fracture energy, the bulk damage agrees with the
closed form to 0.02 % and the damage on the boundaries lies inside its bounds. For a
crack at rest in such a band the apparent fracture energy follows a closed form to
0.003 %; a band one damage length wide acts as 0.48 of the bulk value, not as the
written 0.25. A crack that runs along such a band on a pre-cracked strip finds that value
as the elements go to zero size (0.49 to 0.50), and needs 0.74 of the load of a crack in
the bulk on the two elements per damage length of the plates. Second,
damage became a row of the same Newton solve as the displacement and the twin order
parameter: a thickening lamella breaks the plate where it meets a fixed face, at 2.6 %
strain with the weak boundary and at 3.2 % with a uniform fracture energy; with slip in
the parent and in the twin lattice the plate has not broken at 3.2 % strain (largest
damage 0.30 on a mesh that resolves the corner, 0.84 on the 1 µm mesh). With a lattice
per element, three grains twin each on its own plane and slip each on its own systems;
the damage follows the twin boundaries and not equally weak grain boundaries that
carry no mismatch. A control run showed that at two elements per
boundary half-width a part of the damage on an inclined twin boundary is a mesh effect
(1.75 times the matrix value where it should be 1), which falls to 1.4 at six elements.
The effect belongs to the linear element: on second-order elements of 1 µm the damage of
the plate is within 4.3 % of the plate with every element divided, against 35 % on
linear elements of the same size.
Third, a global-local pipeline supplies that resolution locally: a fine patch driven by
the displacement of a coarse run reproduces the damage of a fine run of the whole lamella
plate to 4.7 % where the coarse run is off by 36 %, at a sixth of the cost; an
alternating Schwarz iteration feeds the patch back into the coarse run.
On the Al 2219 plate of Part II the same pipeline reproduces the fine plate to 3 to 4 %
in damage at 40 % of its cost while the coarse plate has not localized, but the patch
then breaks with the coarse plate that drives it (first damage of 0.8 at 16.25 % strain
against 17.50 % for the fine plate), and six alternating passes recover 0.16 % of that
difference without converging, at 3.4 times the cost of the fine plate.
Fourth, the resolution is switched on during the run, without a patch: where the damage
of the coarse run exceeds its mean the elements are divided without hanging nodes, the
state is carried to the new mesh and the run continues. On a J2 plate the run refined on
the way joins the run on a mesh divided beforehand to 1.2 % in the load, with 45 % of
its elements. On the Al 2219 plate with J2 plasticity, where the fine plate fails
at 15.23 % and the coarse one at 17.34 %, the refined run reaches 15.47 % when its zone
is kept three rings of elements ahead of the damage, and 16.09 % with one ring. On the
polycrystal plate every locally refined run fails earlier than the coarse plate (15.3
to 15.9 % against 16.17 %; 17.27 % with all elements divided), and a control on the
final mesh from the first step fails within 0.15 % strain of the run that refined on
the way: the coarse polycrystal is stiffer than the fine one over the whole plate, so
that a fine zone takes a larger share of the elongation. From a starting mesh of half
the element size, whose stress is 1.9 % instead of 4.8 % above the fine plate, the
refined run recovers the stress-strain curve and the inclined crack path of the fine
plate, and the early failure falls from 0.70 % to 0.23 % strain without changing sign.
A local scheme, patch or
refinement, therefore requires a starting mesh on which the response away from the
failing zone is converged, and a refined zone that leads the damage. The same scheme
owns the coupled solve of twin, slip and damage: refined where the twin order parameter
varies, the lamella plate follows the plate with every element divided to 4 to 6 % in
damage (27 to 35 % on the starting mesh) and 0.5 % in stress, with 47 % of its elements
and a third of its time, and no region is chosen before the run. The fine mesh is also
taken back: divided elements in which the order parameter has become uniform and that
carry no damage are joined again. On the lamella plate this does not change the result
(peak stress 219.320 against 219.315 MPa) and joins 117 of 886 divided elements, late in
the run, because the lamella is present from the start; the saving comes with a boundary
that travels.
Fifth, a boundary whose place is known is represented by a cohesive interface on a split
mesh, with a traction-separation law. On the pre-cracked strip the crack leaves the
pre-crack at an energy release rate 1.0 to 2.1 % above the fracture energy written for
the interface, and the element size on the path changes the load at the start of growth
by 1 %; the weak band of the phase-field damage needs 3.6 times the energy written for
it on elements of half the damage length and 2.2 times on elements six times smaller. A
run with the interface takes a fifth to an eleventh of the time of the run with the
band. Only this straight boundary along the mesh, loaded in opening, was run.
Last, the coupled solve of two twin variants, slip and damage was compared with the
published phase-field simulation of a notched magnesium crystal by (hu 2026 microcrack)
(tier 3). The model as published is at rest at zero twin field and zero damage and does
not bound its damage; run as an input deck it needed a continuation of its cubic
degradation outside the unit interval, without which the solve fails when the crack
starts to run, and two seeds, with whose logarithm the onsets move. With the seeds
calibrated, the stress up to the peak agrees in both orientations (68.0 against
69.8 MPa with a twin pair, 71.7 against 71.4 MPa without twins), as do the onset of the
twin pair, the sequence of twin pair, stress drop and crack between the twins, and the
first crack of the case without twins. The stress after the twins have formed (15
against 4 MPa), the twin fraction (6.9 against 11.1 %) and the growth of the crack
without twins, which is sudden and branches where that of the source is steady, do not
agree; the twin boundaries are not resolved on the 2 µm mesh of these runs.
The interface weakening is an input per interface type, the fracture values of the
magnesium cases are assumed, and a cohesive interface inclined to the mesh or beside the
twin field, a trained operator as the patch, a polycrystal with nucleated twins and
every measured case are open.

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
interface elements and the crack path in advance, and PINNACLE had no interface
elements when this part began; two coupled phase fields for twin and crack
(clayton 2015 shear; hu 2026 microcrack) and an interface-weakened fracture energy
(chen 2019 deflection; hansendorr 2019 interface) need neither. The route taken first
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
on the lamella plate and on the Al 2219 plate of Part II, the most extensively
documented case of the study, whose fracture strain is known to depend on the mesh.

A patch has to be placed, and the Al 2219 plate showed what a patch that holds only
part of the failing zone cannot do. The fourth part of the report therefore tests a
scheme without a patch: the coarse run evaluates an indicator after every load step,
the marked elements are divided, the state is carried over and the run continues on the
new mesh. Refinement steered by the phase field is established for brittle fracture
(goswami 2019 dual) and has been combined with crystal plasticity
(cheng 2020 wavelet). A twin boundary moves, so the fine zone should follow it: the
scheme is extended by the way back, in which divided elements are joined again, and it
is compared with second-order elements on the starting mesh.

The weak band of the first part does not give a running crack the fracture energy that
is written for it (section 3.5). For a boundary whose place is known, the alternative in
the literature is an interface element with a traction-separation law, alone or beside a
phase field of the bulk (paggi 2017 impinging; grilli 2021 cohesive). The fifth part of
the report builds such an interface on a split mesh and repeats the crack of section 3.5
with it, which is the first part of case B10 of `docs/17`.

Section 2 gives the components and revisions. Section 3 treats the prescribed lamella
with weak boundaries, section 4 the twin field with damage, section 5 the same with slip
and with three grains, section 6 the global-local pipeline on the lamella plate, section
7 on the Al 2219 plate, section 8 the resolution switched on during the run, on the
plates of Part II and on the lamella plate, with the fine mesh taken back (section 8.10)
and the comparison with second-order elements (section 8.11). Section 9 treats the
cohesive interface on the pre-cracked strip. Section 10 compares the coupled solve of
twin fields, slip and damage with a published phase-field simulation of a notched
magnesium crystal. Section 11 lists the limits and what was not obtained, section 12
the cost.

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
| A lattice per element in the coupled solve (5.5) | `transformation_strain orientation_field = true`; `crystal_slip` follows the twin material it names; `[OrientationField]` from a point file on a two-dimensional mesh | `pf_fem_transient` | ADR 0080 (Phase 62) |
| Resolution switched on during the run (8) | conforming 1:3 division of marked elements (`[Mesh] refine_boxes`, `refine_marks_file`); transfer of nodal fields and of the state at the quadrature points; executioner `dynamic_refinement`, which owns the executioner of the run | `dynamic_refinement` over `staggered` | ADR 0078 (Phase 60) |
| The same for the coupled solve (8.9) | kernel hooks `checkpoint_state` and `restore_checkpoint_state` (damage history, slip state) in the run state of the block transient; the record of a `[Utilities]` service (nucleation events) carried from mesh to mesh | `dynamic_refinement` over `pf_fem_transient` | ADR 0079 (Phase 61), ADR 0081 (Phase 63) |
| The fine mesh taken back during the run (8.10) | `dynamic_refinement` with `coarsen_threshold`, `coarsen_after`, `coarsen_min_fraction`, `coarsen_hold_field`, `coarsen_hold_value` | `dynamic_refinement` over `pf_fem_transient` | ADR 0082 (Phase 64) |
| Second-order elements (8.11) | `[Mesh] second_order = true`: three-node lines, nine-node quadrilaterals and 27-node hexahedra from a generated or read mesh | `pf_fem_transient` | ADR 0084 (Phase 66) |
| A cohesive interface on a split mesh (9) | `[Mesh] split_boxes` (the nodes between the elements in a box and the other elements doubled); boundary condition `cohesive_interface` (bilinear traction-separation law on the displacement jump, contact in closing, pre-crack, relaxation time); boundary condition `interface_tie` (a scalar variable kept continuous across the split) | `pf_fem_transient` | ADR 0085 (Phase 69) |

### 2.2 Solution routes

All cases are solved on the finite-element route. On the PINN+FEM route a patch of the
global-local iteration may start each load step from a network prediction that Newton
corrects; a PINNACLE test runs the same crystal-plasticity and damage patch on both
routes inside the iteration (section 6.4). A network without the Newton correction as
the patch, the pure network route and a surrogate of the fracture result are not built
for these cases and are reported as open. The refinement during the run of section 8 is
built for the finite-element route, for the staggered mechanics and damage solve and
for the block solve of twin, slip and damage; the way back of section 8.10 belongs to
the same executioner. The cohesive interface of section 9 is assembled by the block
solve `pf_fem_transient` only.

### 2.3 Independent references

Section 3: the closed form of the AT2 damage under a uniform tensile energy, and for
the band width a closed form of the crack at rest with an independent finite-volume
solution. Section 4:
the closed-form strength of the AT2 bar, and a control run with a uniform fracture
energy. Section 5: the run of section 4 as the limit without slip. Sections 6 and 7: a
fine run of the whole body, made with the same code; these comparisons measure the
error of the patch, not of the model. Section 8: the run on the mesh divided before the
run, the fine run of section 7, a control on the final mesh of a refined run, and for
the lamella plate the fine run of section 6. Section 5.5: the twin planes of the three
lattices and the stress at which basal slip saturates, both derived from the crystal.
Section 8.10: the refined run without the way back, and the fine run of section 6.
Section 8.11: the fine run of section 6. Section 9: the closed-form load at which the
energy released by the strip equals the fracture energy of the interface, and the runs
of section 3.5 with the weak band.

### 2.4 Accuracy tiers and provenance

Accuracy tiers follow `PROJECT_GUIDELINES.md` section 5 (tier 1 consistency within the
code, tier 2 agreement with an independent numerical or closed-form solution, tier 3 with
a published result, tier 4 with experiment). The cases of sections 3 to 9 are tier 2 or
below and those of section 10 tier 3, as stated in each section. Every parameter carries a provenance tag. The fracture
parameters of the magnesium cases are `assumed` and chosen for a strength that lets the
case run; they are not properties of magnesium.

### 2.5 Hardware and revisions

Compute host rocm-server (AMD Ryzen AI Max+ 395, 16 cores), CPU only, float64. Magnesium
cases: NumPy backend, one process with four threads. Al 2219 plate: Torch on the CPU, two
threads per run. PINNACLE branch `feat/twin-boundary-fracture`: the cases of sections 3,
4 and 6 were first run in a cloud container at `29e244e` to `3f48ba3` and rerun on the
host at `804574a` with the same numbers (ledger row `twin-verify-804574a`); section 5 is
from `44b5a40`, at which section 4 was run once more with the same numbers; section 7
is from `804574a`; sections 3.5 and 8 are from the tree committed as `3674a15`
(section 3.5 on the workstation, two threads; its strip runs at `76984c2`, the two
largest on the host with the source of `ab1213d`); section 8.9 is from `b2c01bf`
(Phase 61) and section 5.5 from `ab1213d` (Phase 62); sections 8.10 and 8.11 are from
the tree committed as `f8bc34f` (Phases 64 and 66; workstation, one process with four
threads), at which the three runs of section 8.9 without slip were repeated with the
same numbers to six digits; section 9 is from the tree committed as `5f3bafa`
(Phase 69; workstation, two threads); section 10 is from copies of the source trees of
`5332ae7` (Phase 71) and of the tree committed as `5ee59a4` (Phases 72 and 73) on the
host, one process with eight threads. The current revision of the branch is
`5ee59a4`. Wall times are those of the host unless stated.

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

### 3.5 Apparent fracture energy of the band against its width

The multiplier 0.25 of Table 2 is the value at the center of a band as wide as the damage
length. The damage profile of a crack is wider than such a band, so a crack that runs
along the boundary also damages the tougher material beside it; the effect is known for
interface-weakened phase-field models (hansendorr 2019 interface), from which no value is
taken here. Case B2 measures what the crack pays. A crack at rest in the middle of the band is solved in the direction normal to
it: the damage is held at 1 on the crack plane, nothing drives it elsewhere, and the
surface energy per unit crack area of the resulting profile,

$$G_\mathrm{app} = 2\int_0^\infty G_c\, s(x)\left[\frac{d^2}{2 l_0} + \frac{l_0}{2}\, d'^2\right]\mathrm dx,\qquad d(0) = 1,$$

is the apparent fracture energy of the boundary; for $s = 1$ it equals $G_c$. For a sharp
band of width $w$ with the multiplier $r$ the profile is a hyperbolic function inside the
band and an exponential outside, with $d$ and the flux $s\,d'$ continuous at the edge, and

$$\frac{G_\mathrm{app}}{G_c} = \frac{r\,(1 + r\tanh a)}{r + \tanh a},\qquad a = \frac{w}{2 l_0},$$

which is 1 for $w\to0$ and $r$ for $w\gg l_0$ (`derived`). The smooth band of
`interface_band` has no closed form; its reference is a finite-volume solution of the same
boundary-value problem on 40,000 cells, written for this case and independent of PINNACLE,
which reproduces the closed form of the sharp band within 0.03 %.

Deck `decks/twin/B2_weak_band_width.i` ($G_c$ and $l_0$ of Table 2; a line of $16\,l_0$;
linear elements, $h = l_0/40$), run for six widths, both profiles and two multipliers, and
once more with the resolution of the plates of this report ($h = l_0/2$, linear
elements): 48 runs.

**Table 4.** Case B2: apparent fracture energy over the bulk value, PINNACLE on the
resolved mesh. Tier 2: within 0.003 % of the closed form (sharp band) and within 0.10 % of
the finite-volume solution (both profiles) in all 24 cases.

| $w/l_0$ | sharp, $r = 0.25$ | smooth, $r = 0.25$ | sharp, $r = 0.5$ | smooth, $r = 0.5$ |
|---|---|---|---|---|
| 0.25 | 0.689 | 0.761 | 0.851 | 0.870 |
| 0.5 | 0.536 | 0.626 | 0.753 | 0.785 |
| 1 | 0.392 | 0.483 | 0.640 | 0.683 |
| 2 | 0.294 | 0.367 | 0.547 | 0.592 |
| 4 | 0.256 | 0.297 | 0.506 | 0.536 |
| 8 | 0.250 | 0.265 | 0.500 | 0.511 |

![B2](../../figures/twin/B2_weak_band_width.png)

**Figure 2.** Case B2. Left: apparent fracture energy against the band width (lines:
closed form of the sharp band; filled symbols: resolved mesh; open symbols: the mesh of the
plates). Center: damage profile of the crack for three widths. Right: multiplier that gives
a wanted apparent fracture energy. A profile at rest without a load: the case has no
stress-strain curve and no animation.

The band of cases B1, B7a and B7b (smooth, $w = l_0$, $r = 0.25$) therefore represents a
boundary with 0.48 of the bulk fracture energy for a crack at rest on it, and 0.53 on
the mesh of those plates, whose two elements per $l_0$ add 9 %; a sharp band of the same
width, with its edges on element boundaries, gives 0.39 on both meshes. The written multiplier is reached within 3 % from
$w = 4\,l_0$ for the sharp band; the smooth band is still 6 % above it at $8\,l_0$. A
deck that is to represent a boundary of a given apparent fracture energy takes its
multiplier from the right panel of Figure 2: 0.061 for a smooth band of width $l_0$ and
an apparent ratio of 0.25, 0.142 for a sharp one. The damage values of Table 3 are
compared with closed forms that use the band as written and do not depend on this
reading.

**A crack that runs along the band.** The value above is the surface energy of a
straight crack at rest. Whether a running crack finds it was measured on a pre-cracked
strip: the upper half of a strip of 300 × 100 µm in plane strain, with a pre-crack of
75 µm on its middle line, is pulled at its upper edge by a displacement $\Delta$ until
the crack grows along the line, once with the band of cases B1 and B7 on the line and
once without it. Far ahead of the tip the strip is in uniaxial strain and far behind it
is unloaded, so that the energy released per unit of crack advance is
$G = \sigma_\mathrm{far}\,\Delta$, with $\sigma_\mathrm{far}$ the stress far ahead of
the tip, and the load at which the crack runs measures the fracture energy on its path.
The middle line is a symmetry line, and the pre-crack is the part of it on which the
damage is held at 1; $\Delta$ is raised at 0.012 µm/s in steps of 0.02 s from a value
below the start of growth (`assumed`).
Displacement and damage are solved in one block with the stiffness degraded by the
damage (isotropic elasticity, $E = 48{,}490$ MPa, $\nu = 0.2897$; $G_c$ and $l_0$ of
Table 2; viscosity of the damage 0.001 MPa s, `assumed`); the staggered solve of case
B1 drives the damage from the elastic energy without degrading the stiffness and does
not open a crack. Deck
`decks/twin/B2_weak_band_crack_propagation.i`, run with square linear elements of 2.5,
1.25, 0.83 and 0.42 µm along the crack path (uniform meshes for the two larger sizes;
the same meshes divided 1:3 within 10 µm of the line for the two smaller ones); steps in
`docs/reproduce_twin.md` section 14.

Three quantities are read from a run, with the crack tip taken as the last point of the
line with $d \ge 0.95$: $G$ when the tip is 2 µm past the pre-crack (the start of
growth); $G$ for a tip at rest, from the straight line through the tip speed against $G$
while the tip is 5 to 25 µm past the pre-crack, extended to zero speed, which removes
the part of $G$ that the viscosity takes at the speed of the run; and the surface energy
the crack leaves behind, the integral that defines $G_\mathrm{app}$ above, taken across
the line 15 µm behind the tip, less the same integral far ahead of the tip, where the
strip carries the homogeneous damage of the load.

**Table 5.** Case B2, crack that runs along the band: energy release rate $G$ at which
the tip has advanced by 2 µm, in MPa µm, and its ratio band over bulk. Tier 2 (against
the one-dimensional value of Table 4 at zero element size).

| Elements at the crack | Bulk | Band | Band over bulk |
|---|---|---|---|
| 2.5 µm ($l_0/2$, the plates of this report) | 1.459 | 1.076 | 0.737 |
| 1.25 µm ($l_0/4$) | 1.281 | 0.829 | 0.647 |
| 0.83 µm ($l_0/6$) | 1.231 | 0.734 | 0.596 |
| 0.42 µm ($l_0/12$) | 1.181 | 0.647 | 0.548 |
| zero size, straight line through the four sizes | 1.120 | 0.564 | 0.504 |
| zero size, straight line through the three finest | 1.131 | 0.554 | 0.490 |
| crack at rest, one dimension (Table 4) | | | 0.483 |

![B2 propagation](../../figures/twin/B2_weak_band_crack_propagation.png)

**Figure 3.** Case B2, crack that runs along the band. Top: damage in the strip with the
band (left) and without it (right) on 0.83 µm elements, when the crack starts and at the
end of the run. Bottom: stress far ahead of the tip against the elongation; position of
the crack tip against $G$ for all runs; ratio band over bulk against the element size,
read from $G$ at the start of growth, from $G$ extrapolated to a tip at rest and from
the surface energy the crack leaves behind. The animation of the run with the band is
`figures/twin/B2_weak_band_crack_propagation.gif`.

$G$ at the start of growth is a straight line in the element size within 0.008 MPa µm
for both runs, and at zero size the ratio band over bulk is 0.49 to 0.50, against 0.483
for the crack at rest: the running crack finds the apparent fracture energy of Table 4.
Read from $G$ for a tip at rest, the ratio is 0.736, 0.641, 0.584 and 0.538 on the four
element sizes, and read from the surface energy the crack leaves behind 0.682, 0.611,
0.571 and 0.541; the three readings agree within 0.06, and within 0.01 on the finest
mesh.
The mesh, however, adds more to the band than to the bulk, 0.21 to 0.22 MPa µm per µm of
element against 0.12 to 0.13 (relative to the values at zero size, 36 to 40 % per µm
against 11 to 12 % per µm),
because the damage profile across a crack in the band is
steeper and the same elements resolve it less well: 15 µm behind the tip on 0.83 µm
elements the damage 2.5 µm from the line is 0.63 in the band and 0.78 in the bulk. On
the mesh of the plates of this
report, with two elements per $l_0$, a crack therefore runs along the band at 0.74 of
the load of a crack in the bulk; the bulk needs $1.22\,G_c$ there and the band
$0.90\,G_c$. One band is thus described by three numbers: the
written multiplier (0.25), the apparent fracture energy of a resolved crack (0.48) and
the ratio of the loads at which a crack runs on the mesh in use (0.74 here), and a local
refinement along a boundary moves the third toward the second. In the runs refined
during the run (section 8.9) this is a second reason, beside the resolution of the twin
boundary, why the damage on the boundary depends on the mesh. A deck that is to
represent a boundary of a given toughness for a running crack has to resolve the band
(the ratio is within 0.07 of its limit only from twelve elements per $l_0$) or to take
the mesh into the calibration; the multipliers of Figure 2 hold for the resolved crack.
The absolute values at
zero size, 0.93 to 0.94 $G_c$ for the bulk and 0.95 to 0.97 of the value at rest for the
band, lie below
the surface energy of a crack in undamaged material because the AT2 model damages the
loaded strip everywhere before the crack arrives (a damage of about 0.12 in the bulk run
and of 0.07 outside the band in the band run at the start of growth, on 0.83 µm
elements). A quarter of the viscosity changes $G$
at the start of growth by 1.6 % (0.722 against 0.734 MPa µm on 0.83 µm elements), and a
lower starting load by 0.3 %; the other two readings move by 3.9 % and 2.6 % with the
starting load, so the start of growth is the robust reading. All steps of all runs
converged, with at most 19 Newton iterations.

The crack of this case is held on the band by symmetry. An inclined band, on which the
crack can choose between the boundary and the bulk, is not covered. One band, one damage
length and isotropic elasticity were run, without a twin field and without slip, and
the element size was varied along the path and across it together. The damage is not
bounded above: its largest nodal value is 1.035 on 2.5 µm elements and 1.002 to 1.007 on
0.42 µm elements. A comparison with (hansendorr 2019 interface), which would be tier 3,
was not made, because the full text was not available.

### 3.6 What to expect when the parameters change

- **Multiplier on the boundary.** The damage on the boundary moves between the two
  bounds with it; the bulk does not change.
- **Band width against $l_0$.** The apparent fracture energy of the boundary falls from
  the bulk value to the written multiplier as the band widens (section 3.5, Table 4);
  that a band of finite width needs such a calibration is known for this class of model
  (hansendorr 2019 interface). The peak of the damage on the boundary in a loaded plate
  stays bounded by the two closed forms, not predicted.
- **Elements along the band.** The load at which a crack runs along the band, relative
  to the bulk, falls with the element size on the path: 0.74 at two elements per $l_0$,
  0.65 at four, 0.60 at six and 0.55 at twelve, toward 0.48 at zero size (Table 5). With
  a cohesive interface in place of the band, the element size changes the load by 1 %
  (section 9).
- **Cleavage weight.** In a uniform field the gradient term vanishes, so the tensor acts
  only across the bands; its own check is a PINNACLE unit test of the direction-dependent
  crack energy.
- **The weakening itself** is an input. Whether a coherent twin boundary of magnesium is
  weaker than the lattice, and by how much, is not established by this run.

### 3.7 Cost

Case B1: below 1 s on the host (1,681 nodes, one load step). Case B2: 0.8 to 4.4 s per
run, 94 s for the 48 runs of the crack at rest on the workstation; 175 to 2,851 s for the
strip runs on the workstation (2,541 to 9,881 nodes, 30 to 50 steps, two to four runs
side by side) and 3,111 and 3,604 s for the two runs with 26,938 nodes on the host.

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

**Table 6.** Parameters of case B7a that differ from Part VI, Table 6.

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

**Table 7.** Case B7a and its control. Tier 2 (consistency; the control separates the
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

**Figure 4.** Case B7a. From the left: $\eta$ at the end; damage at the end with the weak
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
diffuse boundary inclined to a mesh of linear elements.

**Table 8.** Damage on the boundary over damage in the matrix with a uniform fracture
energy, against the mesh (PINNACLE example of the same plate: 0.3 s, lamella 12 µm,
half-width 1.5 µm).

| Elements per boundary half-width | 1.5 | 3 | 6 |
|---|---|---|---|
| boundary over matrix | 5.5 | 2.4 | 1.4 |

Consequences. Of the ratio 4.3 in Table 7, the 1.75 of the control is this effect: the
statement "the weak boundary raises the damage on it by a factor of about 2.3 over the
control" is supported, an absolute value of the damage on the boundary is not. A case in
which the damage on a twin boundary is the result needs six or more linear elements per
half-width, or a boundary aligned with the mesh; for this plate that is nine times the
elements. The break at the fixed face is present in both runs at a damage of 1 and does
not rest on this effect.

The effect belongs to the linear element. On second-order elements of the same size
(1 µm) the damage of the plate of section 4.4 is within 4.3 % of the plate with every
element divided, against 35 % on linear elements, and the damage on the twin boundary at
0.7 s is 0.0616 against 0.0652 for that plate and 0.0935 on linear elements (section
8.11, tier 2). Second-order elements on the 1 µm mesh are therefore a third way to meet the
requirement, beside the patch of section 6 and the refinement during the run of section
8.9.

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

**Table 9.** The lamella plate with and without slip, weak boundary in both, on the
1 µm mesh. Tier 2 (consistency with the limit without slip). The largest damage with
slip depends on the mesh (section 8.9).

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

**Figure 5.** Case B7b. From the left: $\eta$ at the end; accumulated slip at the end
(color scale cut at 0.1; 0.29 in the corner); damage at the end with and without slip
(color scale cut at 0.3); mean axial stress (lines) and largest damage (dashed) against
the mean axial strain.

![B7b evolution](../../figures/twin/B7b_mg_twin_lamella_slip_damage_evolution.png)

**Figure 6.** Damage where its largest value first passes 0.5 (left) and at the end of
the run (right), with slip (top) and without (bottom), on the full scale. Animation of
the two runs over the load path:
`figures/twin/B7b_mg_twin_lamella_slip_damage_evolution.gif`.

1. **Slip relaxes the place where the twin is blocked.** The largest slip is in the
   element of the corner where case B7a breaks. The damage there passes 0.5 at 3.01 %
   strain instead of 2.34 % and is 0.84 at the end of the run on this mesh. That corner
   value is not resolved by 1 µm elements: on 1/3 µm it is 0.30 at the same strain
   (section 8.9), so slip keeps the corner far from a break within the run. The rows of
   Table 9 on the largest damage are values of the 1 µm mesh; the stress at the end
   changes by 2.5 % with the mesh (193.0 against 197.8 MPa).
2. **The damage on the twin boundary falls** from 0.116 to 0.072, and at the upper end of
   the lamella from 0.48 to 0.16. Slip is largest beside the boundaries (Part VI,
   Table 11).
3. **The stress-strain curve has no peak within the run**: 193 MPa and rising, against a
   peak of 209 MPa without slip.
4. **The solve is as robust as without slip**: every step and every stress update
   converge, and the damage does not decrease in any step.

### 5.5 Three grains, each with its own lattice

The plate of section 5.4 has one lattice. With the lattice of every element read from an
orientation field (PINNACLE Phase 62), the twin plane, the twin strain and the slip
systems are those of the grain an element lies in. The case asks three things: whether
each grain twins on its own plane, whether each slips on its own systems, and where the
damage goes when twin boundaries and grain boundaries carry the same reduced fracture
energy.

*Set-up.* Deck `decks/twin/B7c_mg_three_grains_twin_slip_damage.i`: the plate of case
B7b three times on top of each other ($40\times180$ µm, 7,200 elements of 1 µm, lower
face fixed, upper face pulled along $y$ at the strain rate of B7b, 24 steps of 0.05 s).
The three grains are layers of 60 µm with Bunge angles 180 90 90, 172 90 270 and
188 90 90 (`assumed`): the c axis along the load in the lowest grain and 8° from it, to
either side, in the other two. The lattices were chosen so that the twin plane of each
grain runs from one free side face to the other inside the grain. Each grain holds a
seeded lamella 8 µm thick on its own twin plane. The fracture energy is multiplied by
0.25 on the twin boundaries (`assumed`) and by 0.25 in a band one damage length wide on
the two grain boundaries (`reported_table` for high-angle grain boundaries,
(hu 2026 microcrack) Table 1; by section 3.5 a band of that width acts as 0.48 of the
bulk value). All other values are those of section 5.3.

**Table 10.** Case B7c. Tier 2 (consistency: the planes of the twins against the
lattices, the stress level against the slip resistance; no measurement).

| Quantity | Grain 0 | Grain 1 | Grain 2 |
|---|---|---|---|
| Bunge angles | 180 90 90 | 172 90 270 | 188 90 90 |
| twin-plane normal of the lattice, angle to $x$ | 46.84° | 125.16° | 54.84° |
| normal of the twin boundaries at the end | 46.91° | 125.72° | 54.36° |
| twin fraction, first step → end | 0.182 → 0.353 | 0.163 → 0.312 | 0.163 → 0.310 |
| mean accumulated slip, twin / parent | 0.003 / 0.001 | 0.099 / 0.040 | 0.098 / 0.042 |
| largest damage | 0.295 (0.384 at a node of the fixed corner) | 0.127 | 0.070 |

Plate: largest mean axial stress 154.2 MPa at 1.89 % strain, 149.3 MPa at the end
(3.05 %); mean damage 0.056 on the twin boundaries ($0.3 < \eta < 0.7$), 0.023 within
1 µm of the grain boundaries, 0.024 elsewhere. All 24 steps converged without a cut
step, with at most 17 Newton iterations; every stress update converged.

![B7c](../../figures/twin/B7c_mg_three_grains_twin_slip_damage.png)

**Figure 7.** Case B7c. From the left: $\eta$ at the end with the twin-plane normal of
each lattice (red); damage at the largest stress and at the end, with the twin
boundaries ($\eta = 0.5$, cyan) and the grain boundaries (dashed), each on its own color
scale; accumulated slip at the end; mean axial stress and largest damage against the
mean axial strain. Animation: `figures/twin/B7c_mg_three_grains_twin_slip_damage_evolution.gif`.

1. **Each grain twins on its own plane.** The boundaries of the three lamellae keep the
   twin-plane normal of their lattice within 0.6° while the twin fraction doubles.
2. **Each grain slips on its own systems.** With the c axis along the load basal and
   prismatic slip are not driven, and the mean slip of grain 0 stays below 0.003. In the
   two tilted grains basal slip is driven: 0.04 in the parent and 0.10 in the twin, in a
   band along the basal plane.
3. **The stress level is that of basal slip in the tilted grains.** The saturation
   resistance of basal slip over its Schmid factor for a c axis 8° from the load,
   $20\,\mathrm{MPa}/(\tfrac12\sin 16°) = 145$ MPa (`derived`), is passed at 1.6 %
   strain; the plate peaks at 154.2 MPa and falls slowly to 149.3 MPa at the end. The
   plate of one grain (Table 9) was at 193 MPa and rising at the same strain.
4. **The damage follows the twin boundaries, not the grain boundaries.** With the same
   multiplier on both, the mean damage on the twin boundaries is 2.4 times that of the
   bulk, and that on the grain boundaries equals the bulk. The grain boundaries of this
   plate are normal to the load and the three layers carry the same axial stress, so
   nothing concentrates on them; the twin boundaries carry the mismatch of the twin
   strain.
5. **No break within the run.** The largest damage is 0.38, at the corner where the
   lamella of grain 0 meets the fixed face, as in section 5.4; away from that corner it
   stays below 0.13.

The case is a first step toward the polycrystal of (hu 2026 microcrack), not a
comparison with it: the grains are layers, their boundaries carry no shear and no
normal mismatch, and the lamellae are seeded. With the slip resistances of Part VI,
Table 10, the tilted grains yield at about 150 MPa, while the nucleation rule of Part VI,
section 6, needs several hundred MPa with its demonstration values (Part VI, section
8): a twin does not nucleate in this plate. The order parameter is one field over the
mesh, so a twin boundary that reaches a grain boundary would continue into the neighbor
as the twin of that lattice without resistance. The run took 356 s on the host.

### 5.6 What to expect when the parameters change

- **Hardening.** It decides how much of the misfit slip can take. With the source's
  hardening basal slip saturates at 20 MPa after a slip of about 0.01, and the corner
  reaches 0.84 on the 1 µm mesh (0.30 on 1/3 µm). The PINNACLE example of this kind of plate uses slow demonstration
  hardening (moduli 50, 200, 200 MPa) and a 12 µm lamella, and its largest damage is 0.33
  against 1 without slip. A statement on a real twin tip needs the hardening of the
  material at the strains of the tip (0.3 here, far beyond the 2 % of the source's
  calibration).
- **Plastic work in the driving force.** Not used. With it, the corner of largest slip
  would be driven toward damage by the work as well; the two effects of slip then
  compete, as in the ductile cases of Parts II and III.
- **Rate.** Slip rate and twin mobility are rates per second; a slower pull gives slip
  and twin more time and lowers the stress at the corner.

### 5.7 Cost

72 s on the host against 39 s without slip; the plate of three grains 356 s.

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

**Table 11.** Runs of cases C1a and C1b.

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

**Table 12.** Patch interior at 0.7 s against the fine run of the whole plate. Tier 2.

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

**Figure 8.** Case C1a. Damage at 0.7 s in the patch region for the coarse run, the patch
and the reference (same color scale), and along a line across the lamella through the
plate center. The runs end before the break; the stress-strain curve of the plate is that
of Figure 4 up to 2.3 % strain.

![C1b](../../figures/twin/C1b_mg_twin_lamella_two_way.png)

**Figure 9.** Case C1b. Difference of the damage from the reference for the one-way and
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

Table 12. The patch costs 13 % of the fine plate, the coarse run 4 %.

## 7. The global-local pipeline on the Al 2219 plate of Part II

### 7.1 Purpose

The perforated Al 2219 plate of Part II is the most extensively documented case of the
study and has a known mesh dependence, which makes it a demanding test. Part II found that the strain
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

**Table 13.** Runs of the plate check (deck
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

**Table 14.** The runs. Tier 2.

| Run | Ended at | First node at $d = 0.8$ | Largest nominal stress | Wall time |
|---|---|---|---|---|
| global, h20 | 16.33 % (step 209) | 16.17 % | 559.9 MPa at 14.38 % | 502 s |
| patch, one-way | 16.33 %, with the stored displacement | 16.25 % | | 2,162 s |
| reference, h80 | 17.58 % (step 225) | 17.50 % | 537.5 MPa at 15.70 % | 6,461 s |
| two-way, last of 6 passes | patch 16.41 % (step 210) | patch 16.41 %; global 16.33 % | global 554.2 MPa at 14.77 % | 22,041 s |

The two whole plates reproduce the mesh sweep of Part II. Each stops when its mechanics
no longer converges while the ligament below the hole breaks; none reaches 18.125 %.

**Table 15.** Damage in the patch interior against the fine plate at equal strain,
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

**Figure 10.** Al 2219 plate. Left: damage in the patch region for the reference, the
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
   holds part of the zone that fails. Section 8.6 adds a reason that the runs of that
   section do check: the coarse polycrystal is stiffer than the fine one over the whole
   plate, so the displacement that drives the patch is that of a stiffer body.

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
  the plate's free faces instead of two cut faces; by section 8.6 it would still be
  driven by a coarse plate that is too stiff.
- **Overlap and kind of the feedback.** The feedback is a displacement on the inner
  box, 10 µm inside the cut faces; a wider box or a feedback of forces changes what the
  coarse plate takes from the patch.

Patch size, overlap and the global mesh are each a series of runs and were not varied.

### 7.5 Cost

Table 14. The patch holds 33 % of the fine elements and takes 33 % of the time of the
fine plate; the coarse plate takes 8 %; the two-way iteration 3.4 times the fine plate.

## 8. Resolution switched on during the run

### 8.1 Purpose

The patch of sections 6 and 7 is a second model. Its place has to be known before the
run, or taken from an indicator of a finished coarse run, it has cut faces that carry
the coarse displacement, and its coupling back into the coarse run is an iteration over
the whole load path. On the Al 2219 plate that construction corrected neither the
fracture strain nor the crack path. This section tests the alternative in which the
coarse run decides during the load path where it needs resolution: an indicator is
evaluated after every load step, the elements it marks are divided, the state of the
run is carried to the new mesh, and the same run continues. There is one deck, one mesh
at any time, no cut face and no iteration between two models. Refinement steered by the
phase field is established for brittle fracture (goswami 2019 dual) and has been
combined with crystal plasticity (cheng 2020 wavelet); PINNACLE had no refinement of a
mesh during a run.

Two questions are asked. Does a run refined on the way reproduce the run on a mesh that
is fine everywhere, where the material is the same in both? And on the polycrystal plate
of section 7: does it give the fracture strain and the crack path of the fine plate?

### 8.2 Method

**Refinement.** A marked hexahedron of a plate meshed in layers is divided into
$3\times3$ in the plane. The division is expressed on the nodes, so that no hanging node
arises: an edge with two marked ends receives two new nodes, an edge with one marked end
receives one, at a third of its length from that end, and an element is divided by a
template that depends on the number of its marked corners (one: 3 parts; two on an
edge: 7; four: 9). The mesh stays conforming and of one element type, without
constraint equations. The refinement is always applied to the starting mesh with the
set of the elements that are marked at that time, so the mesh at any time depends on
that set only and the cell size in the refined zone is one third of the starting size.
In sections 8.3 to 8.9 the set only grows; in section 8.10 elements leave it again.

**Indicator.** With $d_a$ the nodal damage, an element $K$ of the starting mesh is
marked when

$$ e_K = \max_{a\in K} d_a - \frac{1}{N}\sum_{a=1}^{N} d_a \;\ge\; \theta , $$

together with one ring of elements around it. The damage of an AT2 model grows over the
whole body, so its value marks every element, and its variation inside an element is
largest where the damage is prescribed; the excess over the mean marks the zone in which
the damage runs ahead. It is an indicator of a feature, not an estimate of the
discretization error.

**Transfer.** A node of the new mesh takes the value of the old finite-element field at
its place, $u'(\mathbf{x}_b) = \sum_a N_a(\mathbf{x}_b)\,u_a$, for displacement and
damage. A quadrature point takes the state of the nearest old quadrature point inside
the same element of the starting mesh (plastic deformation, hardening variables,
lattice orientation, crack driving force). No state is averaged, so every point holds a
state that the constitutive law produced, and no state crosses a boundary of a starting
element. The first Newton solve on the new mesh restores equilibrium.

### 8.3 Verification on a plate of one material

A plane-strain plate $2\times1$ with a hole of radius 0.15, J2 plasticity with AT2
damage driven by the plastic work, dimensionless ($E = 1000$, $\sigma_{y0} = 10$,
$G_c = 0.15$; all `assumed`, the case checks the scheme and no material), pulled to
separation in 40 steps; PINNACLE example deck
`examples/fem/phase_field_damage/ductile_j2/plate_with_hole_2d_dynamic_refinement.i`,
$\theta = 0.05$.

**Table 16.** J2 plate, reaction per unit thickness. Tier 2 (the run refined on the way
against the mesh divided before the run, same code).

| | Coarse, $24\times12$ | Refined during the run | All elements divided |
|---|---|---|---|
| Elements at the end | 276 | 1,110 | 2,484 |
| Largest reaction | 8.83 | 8.83 | 8.19 |
| Reaction at step 11 / 15 / 19 | 8.43 / 6.83 / 4.68 | 7.00 / 4.43 / 2.24 | 6.94 / 4.47 / 2.25 |
| First step with $d \ge 0.8$ | 21 | 16 | 16 |
| First step with $d \ge 0.95$ | 26 | 21 | 21 |

The mesh is refined three times, after steps 8, 10 and 13 (32, 64 and 84 of the 276
elements divided; 704, 966 and 1,110 elements). The largest reaction is that of the coarse mesh, because the excess
reaches 0.05 only there; from the third step after the first refinement on, the
reaction is within 1.2 % of the mesh divided before the run, and both reach $d = 0.8$
and $d = 0.95$ at the same steps, five steps before the coarse plate. A threshold of
0.02 refines before the peak (largest reaction 8.58). With one material the scheme
reproduces the fine run with 45 % of its elements.

### 8.4 The Al 2219 plate: set-up

The plate of section 7.2 without change. All runs start from the h20 mesh.

**Table 17.** Runs of the plate (deck `decks/pfd_study/cp/bunge/dynamic_h20.i`, driver
`scripts/pfd_dynamic_refinement.py`). Strain at the first node with $d = 0.8$; largest
nominal stress; wall time on the compute host with up to five runs side by side. Tier 2.

| Run | Elements at the end | h20 elements divided | First refinement | First $d = 0.8$ | Largest nominal stress | Wall time |
|---|---|---|---|---|---|---|
| coarse, h20 | 308 | 0 | | 16.17 % | 559.9 MPa at 14.38 % | 539 s |
| refined during the run, $\theta = 0.10$ | 1,088 | 24 % | 8.52 % | 15.94 % | 558.1 MPa at 13.75 % | 1,144 s |
| refined during the run, $\theta = 0.05$ | 1,676 | 47 % | 3.36 % | 15.47 % | 551.1 MPa at 13.67 % | 1,050 s |
| refined during the run, $\theta = 0.03$ | 1,876 | 55 % | 1.88 % | 15.31 % | 544.4 MPa at 14.06 % | 1,445 s |
| control: last mesh of $\theta = 0.05$ from the first step | 1,676 | 47 % | | 15.62 % | 548.7 MPa at 13.91 % | 1,871 s |
| all elements divided (1.67 µm) | 2,772 | 100 % | | 17.27 % | 539.9 MPa at 15.62 % | 12,425 s |
| reference, h80 (1.25 µm) | 3,232 | | | 17.50 % | 537.5 MPa at 15.70 % | 6,461 s |

The coarse plate, the plate with all elements divided and the reference follow the path
until the mechanics solve fails. The refined runs and the control end when a node
reaches $d = 0.95$: past separation the mechanics solve on a refined crystal-plasticity
mesh took more than half an hour per failed attempt, and nothing that is compared lies
past that point. The control uses the mesh that the run with $\theta = 0.05$ had at its
end, from the first step and with the orientations sampled at its own quadrature points,
so that no state is carried between meshes.

### 8.5 Results

**Table 18.** Nominal stress, strain of the strip $35 < x < 65$ µm (mean elongation of
the strip that holds the hole) and damage in the box $35 < x < 65$, $10 < y < 40$ µm
against the plate with all elements divided (relative L2 difference), at equal nominal
strain; last column: strain of the strip when the first node reaches $d = 0.8$. Tier 2.

| Run | Stress at 10 % | Strip strain at 10 % | Strip strain at 14.06 % | Damage difference at 10.31 % / 14.06 % | Strip strain at first $d = 0.8$ |
|---|---|---|---|---|---|
| coarse, h20 | 535.2 MPa | 11.79 % | 17.00 % | 5.8 % / 7.7 % | 21.0 % |
| $\theta = 0.10$ | 534.9 MPa | 11.82 % | 17.11 % | 6.1 % / 8.6 % | 20.8 % |
| $\theta = 0.05$ | 529.5 MPa | 12.13 % | 17.80 % | 7.5 % / 10.6 % | 21.3 % |
| $\theta = 0.03$ | 527.7 MPa | 12.39 % | 18.08 % | 8.4 % / 10.7 % | 20.6 % |
| control | 526.8 MPa | 12.40 % | 17.99 % | 6.9 % / 9.4 % | 21.1 % |
| all elements divided | 513.0 MPa | 11.60 % | 16.58 % | | 21.6 % |
| reference, h80 | 510.5 MPa | 11.53 % | 16.45 % | 1.2 % / 1.2 % | 22.1 % |

![Plate](../../figures/pfd/dynamic_h20.png)

**Figure 11.** Al 2219 plate with the resolution switched on during the run. Top: damage
and mesh of every run at 15.00 % strain, at the last strain all runs share (15.31 %)
and at the end of each run. Bottom, from the left: nominal stress against nominal
strain; largest nodal damage, with the number of elements of the refined runs (dotted,
right axis); difference of the damage in the box from the plate with all elements
divided; strain of the strip with the hole over the nominal strain. The animation of
the run with $\theta = 0.10$ is `figures/pfd/dynamic_h20.gif`.

1. **A cell of 1.67 µm everywhere is enough.** The plate with all elements divided
   reaches $d = 0.8$ at 17.27 % against 17.50 % for the reference, with the same peak
   stress to 0.5 % and the damage in the box within 1.4 % up to 15.9 % strain. The cell
   size of the refined zone does not limit the refined runs.
2. **Every locally refined run fails earlier than the coarse plate**, and the earlier
   the larger its zone: 15.94 %, 15.47 % and 15.31 % against 16.17 %. The error of the
   coarse plate in the fracture strain, 1.1 % strain, grows to 1.3 to 2.0 % strain, and
   the damage near the hole at equal nominal strain moves away from the fine plate
   (Table 18).
3. **The mesh of two resolutions is the cause, not its change during the run.** The
   control fails at 15.62 %, the run that reached the same mesh on the way at 15.47 %:
   of the 1.80 % strain to the plate with all elements divided, 1.65 % belongs to the
   mesh and 0.15 %, two load steps, to the carried state.
4. **The crack path remains that of the coarse plate**, straight below the hole.
5. **The stress stays near the coarse level**: 527 to 530 MPa at 10 % strain with half
   of the plate refined, against 535 MPa (coarse) and 513 MPa (all elements divided).

### 8.6 A fine zone in a coarse polycrystal

The coarse polycrystal is stiffer than the fine one over the whole plate, 535 against
513 MPa at 10 % strain. This is the mesh sensitivity of the crystal-plasticity response
itself (lim 2019 sensitivity), measured in Part I on the plate without a hole, and it
does not depend on the damage. Along the loading direction the plate is a series of
cross-sections that carry the same force. Where the mesh is fine the material is softer
and strains more to carry it, and the hardening of the alloy is low: the nominal stress
rises by 20 MPa between 10 and 13 % strain, a tangent of about 700 MPa, so that the
22 MPa between the two resolutions correspond to a strain of the order of 3 % where
each zone could follow its own curve. The refined zone is constrained by its
surroundings and the measured difference is smaller, but it is there from the start:
in the control the strip with the hole strains 1.23 to 1.24 times the plate from 2.5 %
strain on, against 1.15 to 1.18 in the three plates of one resolution (Figure 11, bottom
right), and a run refined on the way moves from the lower curve to the upper one as its
zone grows.

Measured by the strain of that strip, all runs built on the h20 mesh reach $d = 0.8$
between 20.6 and 21.6 % (Table 18), a spread of 1.0 % strain without order, where the
nominal strains spread over 2.0 % in the order of the refined fraction. The refined
zone therefore fails at about the local strain of the fine plate; it arrives there
early because the coarse remainder of the plate hands it a larger share of the
elongation.

The mesh error of this plate thus has two parts, the resolution of the failing zone
and the stress response of the polycrystal everywhere. A local scheme removes the first
and exposes the second, with the wrong sign for the fracture strain. This applies to
the refinement during the run, to a mesh that is locally fine from the start, and to
the patch of section 7, whose faces carried the displacement of the stiffer coarse
plate. An indicator built on the failing zone cannot detect an error of the bulk
stress.

### 8.7 The same plate with one material

The reading of section 8.6 is tested by its opposite. With J2 plasticity the plate has
one material, its stress away from the hole cannot depend on the mesh, and a mesh of two
resolutions should be sound. The J2 case of Part II is used on the h20 mesh: the
piecewise hardening law fitted there, finite strain, AT2 damage driven by the plastic
work above a threshold of 200 MPa, $G_c = 385.5$ MPa µm at $l_0 = 5$ µm (`calibrated`,
Part II); deck `decks/pfd_study/j2/dynamic_h20.i`. The reference is the plate with all
elements divided.

**Table 19.** J2 plate. Strain at the first node with $d = 0.8$, largest nominal stress,
and damage in the box of Table 18 against the plate with all elements divided (relative
L2 difference). Tier 2.

| Run | Elements at the end | First refinement | First $d = 0.8$ | Largest nominal stress | Damage difference at 10 % / 12.5 % / 15 % | Wall time |
|---|---|---|---|---|---|---|
| coarse, h20 | 308 | | 17.34 % | 569.9 MPa at 13.75 % | 18.7 % / 49.1 % / 49.6 % | 253 s |
| $\theta = 0.05$, one ring | 1,752 | 12.27 % | 16.64 % | 562.5 MPa at 13.05 % | 18.0 % / 43.9 % / 36.9 % | 945 s |
| $\theta = 0.02$, one ring | 1,752 | 10.31 % | 16.33 % | 560.9 MPa at 12.81 % | 18.0 % / 35.2 % / 29.7 % | 941 s |
| $\theta = 0.01$, one ring | 1,752 | 3.36 % | 16.09 % | 559.1 MPa at 12.89 % | 6.8 % / 26.8 % / 24.9 % | 1,229 s |
| $\theta = 0.01$, three rings | 2,092 | 3.36 % | 15.47 % | 552.5 MPa at 12.42 % | 7.8 % / 14.5 % / 6.7 % | 1,303 s |
| control: last mesh of $\theta = 0.01$, one ring, from the first step | 1,752 | | 15.31 % | 552.4 MPa at 12.27 % | 1.1 % / 5.9 % / 1.8 % | 1,641 s |
| all elements divided (1.67 µm) | 2,772 | | 15.23 % | 550.1 MPa at 12.11 % | | 2,521 s |

![J2 plate](../../figures/pfd/dynamic_h20_j2.png)

**Figure 12.** The plate with J2 plasticity, as Figure 11. The animation of the run with
$\theta = 0.01$ and three rings is `figures/pfd/dynamic_h20_j2.gif`.

1. **The stress of the plate does not depend on the mesh before the damage acts**, 537.1
   against 533.7 MPa at 10 % strain, where the polycrystal differs by 4.3 %. The mesh
   dependence lies in the failing zone, and it has the opposite order: the fine plate
   reaches $d = 0.8$ at 15.23 %, the coarse one at 17.34 %.
2. **The mesh of two resolutions is sound.** The control reaches $d = 0.8$ at 15.31 %,
   with the peak stress within 0.4 % and the damage within 6 % of the plate with all
   elements divided, on 63 % of its elements. On the polycrystal the corresponding
   control was 1.65 % strain early. The two controls together support section 8.6: the
   early failure of the refined polycrystal plate belongs to the mesh-dependent
   response of the polycrystal and not to the scheme.
3. **Refined on the way, the run approaches the fine plate from the coarse side**, the
   closer the earlier it refines: 33 %, 48 % and 59 % of the 2.11 % strain between the
   coarse plate and the plate with all elements divided for a first refinement at
   12.3 %, 10.3 % and 3.4 % strain.
4. **The remainder is the lag of the refined zone behind the damage.** The three runs
   with one ring end on the mesh of the control, so the 0.8 % strain that separates them
   from it arises on the way: the zone grows only where the damage has already run
   ahead on coarse elements, and a newly divided element starts with the plastic work
   of the coarse mesh. With three rings at the same threshold the zone leads the
   damage, and the run reaches $d = 0.8$ at 15.47 %, 89 % of the difference, with the
   peak stress within 0.5 % and in half the wall time of the plate with all elements
   divided.
5. **An indicator read from the coarse solution is late.** The excess reaches 0.05 at
   12.3 % strain on the coarse mesh and at 9.5 % on the fine one, which peaks at
   12.1 %. The threshold has to be low enough to fire before the fine solution departs,
   and the rings have to cover the distance the damage travels before the next
   refinement.

### 8.8 The polycrystal plate from a finer starting mesh

Section 8.6 makes a prediction that can be tested: on a starting mesh whose stress away
from the hole lies closer to that of the fine plate, the early failure of the refined
plate shrinks in proportion, and what the refined zone adds becomes visible. The h40
mesh of Part II is used (2.5 µm, 860 elements). Its nominal stress at 10 % strain is
520.4 MPa, 9.9 MPa above the h80 plate, where the h20 mesh lies 24.7 MPa above. The run
has $\theta = 0.05$ and three rings of h40 elements around a marked one (7.5 µm), which
gives cells of 0.83 µm in the refined zone; deck
`decks/pfd_study/cp/bunge/dynamic_h40.i`. The reference is the h80 plate.

**Table 20.** The plate from the h40 mesh. Damage difference: relative L2 difference of
the damage in the box of Table 18 against the h80 plate at 10.31 % and 15.00 % strain.
Strip: strain of the strip $35 < x < 65$ µm over the nominal strain at 10 % strain.
Tier 2.

| Run | Elements at the end | First $d = 0.8$ | Largest nominal stress | Nominal stress at 10 % | Strip | Damage difference | Wall time |
|---|---|---|---|---|---|---|---|
| coarse, h40 | 860 | 17.11 % | 547.7 MPa at 15.47 % | 520.4 MPa | 1.150 | 2.1 % / 2.7 % | 2,320 s |
| refined on the way, 500 of 860 elements divided | 5,100 | 16.88 % | 537.4 MPa at 15.31 % | 514.3 MPa | 1.185 | 2.7 % / 2.7 % | 4,386 s |
| control: that mesh from the first step | 5,100 | 16.95 % | 536.0 MPa at 15.31 % | 510.6 MPa | 1.185 | 1.8 % / 2.1 % | 6,803 s |
| all elements divided (0.83 µm) | 7,740 | 17.66 % | 533.5 MPa at 15.94 % | 506.6 MPa | 1.157 | 1.5 % / 2.0 % | 22,973 s |
| reference, h80 | 3,232 | 17.50 % | 537.5 MPa at 15.70 % | 510.5 MPa | 1.153 | | 6,461 s |

![Plate from h40](../../figures/pfd/dynamic_h40.png)

**Figure 13.** The Al 2219 plate refined during the run from the h40 mesh, as Figure 11;
the damage difference in the lower row is taken against the plate with all elements
divided. The animation of the refined run
is `figures/pfd/dynamic_h40.gif`.

The mesh is refined five times between 3.0 % and 10.2 % strain (41, 130, 206, 305 and
500 elements divided) and not afterwards.

1. **The stress of the plate becomes that of the fine plate.** The refined run leaves
   the coarse curve as its zone grows and ends on the curve of the h80 plate, with a
   largest nominal stress of 537.4 MPa against 537.5 MPa; the plate with all elements
   divided gives 533.5 MPa and the coarse plate 547.7 MPa. The control lies within
   0.4 MPa of the h80 plate up to 14 % strain. From the
   h20 mesh the refined runs stayed near the coarse curve (Table 18).
2. **The crack takes the inclined path of the two fine plates**, from the hole down and
   toward the right, where the coarse h40 plate breaks straight below and above the
   hole as every run on the h20 mesh did (Figure 13, third row).
3. **The fracture strain is not improved.** The refined run reaches $d = 0.8$ at
   16.88 %, 0.23 % strain before the coarse plate, 0.62 % before the h80 plate and
   0.78 % before the plate with all elements divided, which differ by 0.16 %. From
   the h20 mesh the same threshold moved it by 0.70 % strain in that direction, so the
   shift has fallen to a third, in step with the stress difference between the two
   resolutions (9.9 against 24.7 MPa), and it has kept its sign.
4. **The cause is that of section 8.6.** The strip with the hole takes 1.185 times the
   nominal strain in the two plates with a fine zone and 1.150 and 1.153 in the plates
   of one resolution, 1.157 with all elements divided. Measured by the strain of that
   strip, the three runs built on the h40 mesh reach $d = 0.8$ at 21.6 to 21.7 %, the
   h80 plate at 22.1 % and the plate with all elements divided at 23.0 %, so the series
   effect accounts for most of the difference and not for all of it.
5. **The transfer of the state costs one load step**, 0.08 % strain between the run
   refined on the way and the control.

On a starting mesh whose bulk stress is within 2 % of the fine plate, the refinement
during the run thus recovers the stress-strain curve and the crack path of the fine
plate at 0.68 of the wall time of the h80 plate, and leaves the fracture strain 0.2 %
strain further from the fine plates than the coarse plate has it. The remainder is the series effect: a difference
of the bulk stress between the two resolutions, however small, moves elongation into
the fine zone, and it disappears only on a starting mesh with a converged polycrystal
response.

### 8.9 The lamella plate with the twin field, refined during the run

The scheme of section 8.2 was built for the staggered mechanics and damage solve. The
plates of sections 4 and 5 are block solves of displacement, twin order parameter and
damage, with the history field of the damage and the slip state held at the quadrature
points by the kernels. PINNACLE Phase 61 puts that state into the run state of the block
transient, so that the same executioner owns it: after every accepted step the
indicator is evaluated, the marked elements of the starting mesh are divided, the nodal
fields are interpolated, the state at the quadrature points is taken over inside the
element it belongs to, and the run continues at the step it had reached. The question
is the one section 6 answered with a patch placed before the run: does a run that
divides its own elements where the twin boundaries are give the fields and the failure
of the plate with every element divided, over the whole load path?

*Set-up.* The decks of sections 4.4 and 5.4 (cases B7a and B7b), unchanged in material,
load and steps. The indicator is the twin order parameter with the measure
`variation`: an element is marked when $\eta$ varies by 0.15 or more over it, that is
when a twin boundary passes through it (a boundary 8 µm wide changes $\eta$ by about
0.18 over a 1 µm element in its middle); two rings of elements around a marked one are
divided with it. Both values are `assumed`. Three runs per case: the 1 µm mesh, the run
refined on the way, and the plate with every element divided ($120\times180$ elements of
1/3 µm), which is the reference of section 6.

**Table 21.** The lamella plate refined during the run, without slip (case C1c) and
with slip (case C1d). Fields compared at $t = 0.7$ s, the time of section 6. Tier 2:
against the plate with every element divided, same code; the comparison measures the
error of the scheme, not of the model.

| Quantity | 1 µm | Refined during the run | 1/3 µm everywhere |
|---|---|---|---|
| *Without slip (C1c)* | | | |
| elements at the end | 2,400 | 10,252 | 21,600 |
| damage, whole plate: relative $L_2$ difference from the reference | 35.4 % | 4.3 % | |
| damage, patch region of section 6: relative $L_2$ difference | 36.0 % | 4.0 % | |
| twin order parameter: relative $L_2$ difference | 1.68 % | 0.31 % | |
| damage on the twin boundary / in the matrix | 2.62 | 2.01 | 1.99 |
| mean axial stress at 0.7 s | 203.1 MPa | 209.8 MPa | 209.9 MPa |
| largest mean axial stress | 208.7 MPa | 219.3 MPa | 218.7 MPa |
| largest damage reaches 0.95 at | 0.850 s | 0.850 s | 0.825 s |
| wall time | 39 s | 509 s | 1,558 s |
| *With slip (C1d)* | | | |
| elements at the end | 2,400 | 10,252 | 21,600 |
| damage, whole plate: relative $L_2$ difference from the reference | 27.0 % | 6.3 % | |
| damage, patch region of section 6: relative $L_2$ difference | 27.6 % | 5.1 % | |
| twin order parameter: relative $L_2$ difference | 1.18 % | 0.35 % | |
| damage on the twin boundary / in the matrix | 2.45 | 2.01 | 1.97 |
| mean axial stress at 0.7 s | 182.2 MPa | 185.5 MPa | 184.5 MPa |
| mean axial stress at the end (3.18 % strain) | 193.0 MPa | 198.7 MPa | 197.8 MPa |
| largest damage at the end, at the blocked corner | 0.839 | 0.347 | 0.301 |
| wall time | 76 s | 558 s | 1,811 s |

![C1c](../../figures/twin/C1c_dynamic_refinement.png)

**Figure 14.** Case C1c, the lamella plate without slip. Damage at 0.7 s (upper row)
and at the last time the three runs share (lower row) on the 1 µm mesh, in the run
refined on the way (with its mesh) and on 1/3 µm, with the twin boundaries
($\eta = 0.5$, cyan); mean axial stress against mean axial strain; largest damage
against time, with the number of elements of the refined run. Animation of the refined
run with the mesh of the time: `figures/twin/C1c_dynamic_refinement.gif`.

![C1d](../../figures/twin/C1d_dynamic_refinement.png)

**Figure 15.** Case C1d, the same plate with slip, as Figure 14; the lower row is the
end of the run (1.2 s). Animation: `figures/twin/C1d_dynamic_refinement.gif`.

1. **The refined run reproduces the plate with every element divided.** Without slip
   the stress differs by 0.05 % at 0.7 s and by 0.3 % at the peak, the damage by 4.3 %
   in the $L_2$ norm (the 1 µm mesh: 35 %), the order parameter by 0.3 %; the break
   comes one cut step later (0.850 against 0.825 s) at the same corner. With slip the
   stress is within 0.5 % over the path and the damage within 6.3 % (the 1 µm mesh:
   27 %). The slip state carried to the divided elements does not disturb the solve:
   no step is cut, and a step takes at most 10 Newton iterations (12 in the reference).
2. **No region is chosen before the run.** 874 of the 2,400 starting elements are
   divided after the first step and 12 more when the boundaries have moved (at 0.55 s
   without slip, at 0.80 s with). In the patch region of section 6 the refined run is
   as close to the reference as the patch was (4.0 % against 4.7 % one-way and 4.2 %
   two-way in damage, 0.28 % against 1.07 % and 0.94 % in the order parameter), and it
   gives this over the whole plate and the whole path. The patch region of section 6
   does not contain the corner where the plate breaks.
3. **The corner damage of the plate with slip (section 5.4) is a mesh effect.** On the
   1 µm mesh the corner where the lamella meets the fixed face reaches a damage of 0.84
   at 3.18 % strain; on 1/3 µm it reaches 0.30, and 0.35 in the refined run. Stress,
   twin fraction and the damage away from the corner change by a few percent between
   the meshes; the corner value changes by a factor of 2.8. Section 5.4 concluded that
   slip delays the break and does not remove it within reach of the run; on the
   resolved mesh the corner is far from a break at the end of the run. Without slip the
   plate breaks at that corner on all three meshes.
4. **At that corner the refined run is 15 % above the reference** (0.347 against
   0.301), where every other quantity of Table 21 is within 6 %. It is the end of a
   twin boundary on a fixed face. The refined run takes its first step on the coarse
   mesh and has transition elements two rings from the boundary; which of the two
   makes the difference was not separated.
5. **Cost.** A third of the reference (509 against 1,558 s, 558 against 1,811 s) with
   47 % of its elements, and 7 to 13 times the 1 µm run. On this plate two fifths of
   the area is boundary, twin interior between two close boundaries, or rings around
   them; the saving grows with the share of the body that holds no boundary.

A twin that is not there at the start is refined when it forms. The record of the
nucleation service (its events, each a place, a time and a plane) is carried from mesh
to mesh since PINNACLE Phase 63; on the nucleation plate of Part VI, section 6, the run
stays on the 1 µm mesh until the event and is refined on the boundaries of the new twin
from two steps after it (654 of 2,400 elements at first, 1,027 at the end), with the
same event and the same twin fraction as the run without refinement (0.4086 at 2.67 %
strain). That run is an example deck of the framework and not a case of this study.

### 8.10 The fine mesh taken back during the run

In sections 8.3 to 8.9 a divided element stays divided to the end of the run. For a
feature that stays where it formed, a crack or a notch, nothing else is needed. A twin
boundary moves: it leaves behind a twin in which the order parameter and the state are
uniform, and the fine mesh that the boundary needed there keeps its cost for the rest of
the run. PINNACLE Phase 64 adds the way back to the executioner `dynamic_refinement`.
Case C1e asks whether the run with that rule gives the fields and the failure of the run
without it, and how many elements it saves on the lamella plate.

*Rule.* A divided element of the starting mesh is joined again when all of the following
hold:

1. the measure of the indicator (here the variation of $\eta$ over an element) has been
   below `coarsen_threshold` in each of its parts at `coarsen_after` checks in a row;
2. it does not lie within the rings of an element that is still above the refinement
   threshold, so that the transition zone around a boundary stays;
3. a second field is below a hold value in every part (`coarsen_hold_field`,
   `coarsen_hold_value`; here the damage): an element that carries damage is never
   joined, because the damage length needs the fine mesh after the boundary has gone;
4. the elements that can be joined at a check are at least `coarsen_min_fraction` of the
   starting mesh, so that the mesh is not rebuilt for a few elements.

The new mesh is the starting mesh divided with the smaller set of elements, as in
section 8.2: there is still one level, and no template for joining. The state returns by
the rules of the refinement. A node that the two meshes share keeps its value, and a
quadrature point of the joined element takes the state of the nearest point of its
former parts; nothing is averaged. The band between `coarsen_threshold` and the
refinement threshold is a hysteresis, so that an element is not divided and joined in
turn.

*Set-up.* The refined run of case C1c (section 8.9, without slip) with the keys of the
way back added. The deck is written by `scripts/twin_dynamic_refinement_check.py` from
`decks/twin/B7a_mg_twin_lamella_damage.i`; steps in `docs/reproduce_twin.md` section 16.
The three runs of case C1c were repeated at the same PINNACLE revision, so that the four
runs share the code; the repetition gives the numbers of Table 21 to six digits
(tier 1).

**Table 22.** Keys of the executioner `dynamic_refinement` in case C1e.

| Key | Value | Provenance |
|---|---|---|
| `indicator`, `measure` | `eta`, `variation` | `assumed`, as case C1c (section 8.9) |
| `threshold`, `layers` | 0.15, 2 | `assumed`, as case C1c |
| `check_every` | 1 | `assumed`, as case C1c |
| `coarsen_threshold` | 0.03 | `assumed`: a fifth of the refinement threshold |
| `coarsen_after` | 3 | `assumed` |
| `coarsen_min_fraction` | 0.02 | `assumed`: 48 of 2,400 elements |
| `coarsen_hold_field`, `coarsen_hold_value` | `d`, 0.3 | `assumed` |

**Table 23.** Case C1e: changes of the mesh. 2,400 starting elements of 1 µm; the run
ends at 1.0 s after 24 steps (16 steps of 0.05 s and 8 of 0.025 s, as the refined run of
case C1c).

| After step | Time | Divided starting elements | Joined again at this change | Elements |
|---|---|---|---|---|
| start | 0 s | 0 | | 2,400 |
| 1 | 0.05 s | 874 | 0 | 10,164 |
| 11 | 0.55 s | 886 | 0 | 10,252 |
| 21 | 0.925 s | 817 | 69 | 10,055 |
| 23 | 0.975 s | 769 | 48 | 9,912 |

**Table 24.** Case C1e: the run with the way back against the run without it.
Differences from the plate with every element divided are taken at 0.7 s, as in Table
21. Tier 2: against the run without the way back and against the plate with every
element divided, same code; the comparison measures the error of the scheme, not of the
model.

| Quantity | With the way back | Without | 1/3 µm everywhere |
|---|---|---|---|
| damage, whole plate: relative $L_2$ difference from the reference | 4.29 % | 4.29 % | |
| damage: largest difference | 0.0170 | 0.0170 | |
| twin order parameter: relative $L_2$ difference | 0.32 % | 0.31 % | |
| mean axial stress at 0.7 s | 209.798 MPa | 209.798 MPa | 209.909 MPa |
| damage on the twin boundary at 0.7 s | 0.0672 | 0.0672 | 0.0652 |
| largest mean axial stress | 219.320 MPa | 219.315 MPa | 218.665 MPa |
| largest damage reaches 0.95 at | 0.850 s | 0.850 s | 0.825 s |
| largest damage at the end | 1.00365 | 1.00365 | 1.00371 |
| elements at the end | 9,912 | 10,252 | 21,600 |
| steps converged; Newton iterations per step at most | 24 of 24; 8 | 24 of 24; 8 | 24 of 24; 7 |

![C1e](../../figures/twin/C1c_dynamic_coarsen_refinement.png)

**Figure 16.** Case C1e, the lamella plate without slip, refined during the run with the
way back. Damage at 0.7 s (upper row) and at 1 s (lower row) on the 1 µm mesh, in the
refined run (with its mesh) and on 1/3 µm, with the twin boundaries ($\eta = 0.5$,
cyan); mean axial stress against mean axial strain; largest damage against time, with
the number of elements of the refined run. Animation of the refined run with the mesh of
the time: `figures/twin/C1c_dynamic_coarsen_refinement.gif`.

1. **The way back does not change the result.** Up to the first joining, after step 21,
   the two refined runs are the same run. After it the peak stress differs by 0.004 MPa
   (2 parts in 100,000) and the largest damage at the end in the seventh digit. The
   joined elements carried a uniform state, so the rule that a quadrature point takes
   the state of the nearest former point loses nothing.
2. **On this plate it saves little**: 117 of 886 divided elements (13 %), 340 of 10,252
   elements (3.3 %), and only in the last three of 24 steps. The reason is the case and
   not the rule. The lamella is present from the first step, and its two boundaries move
   by a few micrometers only while it thickens. The fine zone of case C1c is already the
   zone of the two boundaries with their rings, and the middle of the lamella is coarse
   from the start, so there is no region that a boundary has left. The elements joined
   late in the run lie inside the lamella at the two free edges, where the boundaries
   have moved apart (Figure 16, lower row).
3. **The saving comes with a boundary that travels.** The framework verifies the rule on
   a strip in which a held shear drives a twin boundary through 15 % of the height, with
   a closed form for the twin thickness (example deck
   `twin_boundary_shear_strip_2d_dynamic_coarsening.i`; not a case of this study). The
   fine zone follows the boundary: 13 to 16 of the 67 starting elements are divided at
   any time, against 24 at the end without the way back; the run ends on 207 elements
   against 271, and 603 with every element divided; the twin thickness is 0.45241 with
   and without the way back, against 0.4526 of the closed form.
4. **The hold on the damage is needed.** Without it the elements behind a boundary that
   carries damage would be joined as soon as the order parameter is uniform there, and
   the damage band, with a length of 2 µm in this deck, would be left on elements of
   1 µm, which section 8.9 showed to be too coarse (35 % in the $L_2$ norm). The hold
   excludes every element with a damage of 0.3 or more.

One case was run, with one set of the three values of Table 22 (0.03, three checks,
0.02), which were not varied. A plate in which a twin nucleates and crosses a grain
during the run, the case in which the rule would pay on a plate, was not run. Neither
was the plate with slip (case C1d): a quadrature point of a joined element takes the
state of the nearest former point, which is a loss for a state that varies inside the
element, and the indicator here is the order parameter and not the slip.

### 8.11 The lamella plate on second-order elements

Section 4.5 found that on linear elements of 1 µm a part of the damage on a twin
boundary inclined to the mesh is an effect of the mesh; sections 6 and 8.9 removed it
with smaller elements at the boundary. Every run up to here uses linear elements.
PINNACLE Phase 66 adds second-order elements, selected by one key of the mesh block
(`second_order = true`). The questions: do nine-node elements of 1 µm give the fields of
the plate with every element divided, and what do they cost against linear elements
refined where the boundary is?

*Set-up.* The deck of case B7a on its mesh of $40\times60$ elements of 1 µm with that
key added (2,400 nine-node elements, 9,801 nodes), against the three runs of case C1c
(section 8.9). The fields are compared at 0.7 s at the nodes that all four meshes share,
the corners of the starting mesh; the column of the refined run therefore differs
slightly from Table 21, which compares at all nodes of that run. The deck is written by
`scripts/twin_second_order_check.py`; steps in `docs/reproduce_twin.md` section 17.

**Table 25.** The lamella plate without slip on second-order elements, at 0.7 s and at
its failure. Tier 2: against the plate with every element divided, same code.

| Quantity | Linear, 1 µm | Second-order, 1 µm | Linear, refined during the run | Linear, 1/3 µm everywhere |
|---|---|---|---|---|
| nodes | 2,501 | 9,801 | 10,396 | 21,901 |
| damage: relative $L_2$ difference from the reference | 35.4 % | 4.26 % | 4.23 % | |
| damage: largest difference | 0.141 | 0.0211 | 0.0170 | |
| twin order parameter: relative $L_2$ difference | 1.68 % | 0.25 % | 0.36 % | |
| twin order parameter: largest difference | 0.0320 | 0.0038 | 0.0130 | |
| damage on the twin boundary ($0.3 < \eta < 0.7$) | 0.0935 | 0.0616 | 0.0672 | 0.0652 |
| damage in the matrix, more than 10 µm away | 0.0356 | 0.0323 | 0.0334 | 0.0327 |
| largest damage at 0.7 s | 0.533 | 0.389 | 0.414 | 0.410 |
| largest mean axial stress | 208.66 MPa | 219.96 MPa | 219.32 MPa | 218.67 MPa |
| largest damage reaches 0.95 at | 0.850 s | 0.850 s | 0.850 s | 0.825 s |
| steps converged; Newton iterations per step at most | 24 of 24; 6 | 24 of 24; 10 | 24 of 24; 8 | 24 of 24; 7 |
| wall time | 39 s (host) | 708 s (workstation, shared) | 509 s (host) | 1,558 s (host) |

![Second-order elements](../../figures/twin/C1c_second_order.png)

**Figure 17.** The lamella plate without slip on linear elements of 1 µm, on
second-order elements of 1 µm and on linear elements of 1/3 µm. Damage at 0.7 s, before
the failure (upper row), and after the failure, each run at its stored time nearest to
1 s (lower row), with the twin boundaries ($\eta = 0.5$, cyan); mean axial stress
against mean axial strain and largest damage against time, with the run refined during
the run. Animation of the run on second-order elements:
`figures/twin/C1c_second_order.gif`.

1. **The mesh effect of section 4.5 is an effect of the linear element.** On the same
   elements of 1 µm the damage on the inclined boundary falls from 0.0935 to 0.0616 with
   nine-node elements (reference 0.0652), the difference of the damage field from the
   reference falls from 35 % to 4.3 % in the $L_2$ norm, and the peak stress rises from
   208.7 to 220.0 MPa (reference 218.7 MPa). Which part of the linear element causes the
   effect, the order parameter, the strain, or the damage on a boundary that crosses the
   element at 47°, was not separated.
2. **Second-order elements of 1 µm and linear elements refined to 1/3 µm at the boundary
   are equally close to the reference** in damage (4.3 % and 4.2 %). The second-order
   elements are closer in the order parameter (largest difference 0.004 against 0.013),
   the refined run in the peak stress (0.3 % against 0.6 %). The two meshes have about
   the same number of nodes, 9,801 and 10,396.
3. **Cost.** The wall times of Table 25 come from two machines, one of them shared, and
   do not rank the two routes. On one machine and with the same number of nodes, the
   block solve on second-order elements takes about five times as long as on linear
   elements (framework example of a twin boundary with damage on the same elements:
   1,027 s against 96 s), because a nine-node element couples 9 nodes at 9 Gauss points
   where four linear elements couple 4 nodes at 4 points each. On this plate that puts
   the second-order run above the refined run in time at equal accuracy. The refinement
   during the run remains the cheaper route for a boundary that fills a small part of
   the body; second-order elements need no indicator, no transition elements and no
   transfer of state.
4. **The largest damage of the second-order run stays at 0.99 after the failure**, where
   the linear runs reach 1.004. The cause was not examined.

The framework verifies the element on the shear strip of case A2 of Part VI, which has a
closed form for the twin thickness (0.45261; example decks, not cases of this study): 50
second-order elements across the strip give 0.45260, where linear elements give 0.45399
on 50 and 0.45296 on 100 elements; a boundary that is not resolved does not move (25
linear or 13 second-order elements). The framework example with slip did not finish on
second-order elements within the 3,000 s given to it, and the plate with slip (case C1d)
was not run on them: no result with slip on second-order elements is reported.

### 8.12 What to expect when the parameters change

- **Threshold.** A lower threshold refines earlier and a larger zone (Table 17). With
  one material this brings the run closer to the fine one (sections 8.3 and 8.7); in
  the polycrystal it enlarges the soft zone and moves the failure earlier.
- **Starting mesh.** The scheme needs a starting mesh on which the response away from
  the failing zone is converged. For this polycrystal the h20 mesh is 4.8 % and the h40
  mesh 1.9 % above the h80 plate in stress at 10 % strain; the early failure of the
  refined plate falls from 0.70 % to 0.23 % strain between them (section 8.8), and the
  stress-strain curve and the crack path of the fine plate are recovered from h40 only.
- **Indicator.** An indicator that also marks the error of the bulk, for example the
  heterogeneity of the plastic strain, would mark every grain boundary of a polycrystal
  and approach the uniform refinement.
- **Rings and levels.** Three rings instead of one brought the J2 plate from 59 % to
  89 % of the way to the fine plate at 19 % more elements (Table 19). On the
  polycrystal more rings enlarge the fine zone and, by section 8.6, move the failure
  earlier. A second level of 1:3 needs a finer starting mesh or boxes divided before
  the run.
- **The way back.** What it saves depends on the case: little where a boundary stays
  (3.3 % of the elements on the lamella plate, late in the run), and the elements
  behind the boundary where it travels (section 8.10). A `coarsen_threshold` closer to the
  refinement threshold narrows the hysteresis between dividing and joining. Without the
  hold on the damage, a damage band is left on elements of the starting mesh.
- **Element order.** Second-order elements on the starting mesh reach the accuracy of
  linear elements refined to a third at the boundary, with about the same number of
  nodes; at the same number of nodes the block solve takes about five times as long
  (section 8.11). They act everywhere, so they do not replace a refinement where a
  boundary fills a small part of the body.

The indicator was not varied; the starting mesh was varied once on the polycrystal
(h20 and h40, with one and three rings) and the rings once on the J2 plate. The values
of the way back were not varied.

### 8.13 Cost

Table 17 and Table 19. On the J2 plate the run with three rings takes half the wall
time of the plate with all elements divided and five times that of the coarse plate.
On the polycrystal plate the refined runs take 2 to 3 times the
coarse plate and a sixth to a quarter of the reference, most of it in the last segment
on the largest mesh (with $\theta = 0.10$: 505 s for the 200 steps before the last
refinement, 632 s for the five steps after it). The control, on its final mesh from the
first step, takes 1.8 times the run that reaches that mesh on the way. From the h40 mesh
the refined run takes 1.9 times the coarse plate and 0.68 of the reference (4,386 s
against 2,320 s and 6,461 s), its control 6,803 s and the plate with all elements
divided 22,973 s, more than half of it after the first node had reached $d = 0.8$
(Table 20). The wall times
were taken with up to five runs side by side and are not a measure of single runs.

The lamella plate refined during the run takes a third of the time of the plate with
every element divided (Table 21). The runs of sections 8.10 and 8.11 were made on a
workstation that ran other work. For the way back no wall time is reported: the refined
run without it took 2,088 s there against 509 s on the host, and with 3.3 % fewer
elements in three of 24 steps the saving in time on this plate is below 1 % in any case.
The run on second-order elements took 708 s there (Table 25), which is not comparable
with the host times of the other three runs.

## 9. A cohesive interface on a split mesh

### 9.1 Purpose

Section 3.5 found that a crack runs along the weak band of the phase-field damage at
0.55 to 0.74 of the load of the bulk, depending on the elements on its path, and at 0.48
for elements of zero size. The energy written for the band, 0.25 of the bulk value, is
not the energy the crack finds. For a boundary whose place is known, the alternative in
the literature is an interface element with a traction-separation law
(paggi 2017 impinging; grilli 2021 cohesive), in which the strength and the fracture
energy of the interface are parameters of the deck. PINNACLE Phase 69 adds such an
interface. This section repeats the strip of section 3.5 with it and asks whether the
crack runs at the fracture energy written for the interface, on which elements, and
what a run costs. It is the first part of case B10 of `docs/17`. The second part of that
case, the plates of cases B1 and B4, on which the interface is inclined to the mesh, was
not run (section 9.4).

### 9.2 Governing equations

**Split mesh.** The elements whose centroid lies in a box (`[Mesh] split_boxes`)
receive their own copies of the nodes they share with the other elements. The faces that
were shared are the interface, with a pair of nodes at every place; it follows element
faces. A Dirichlet condition on an outer face holds both copies of a node.

**Traction-separation law.** With the jump $g$ of the displacement between the two nodes
of a pair, the normal $n$ of the interface, the normal opening $\delta_n = g\cdot n$ and
the tangential jump $g_t$, the boundary condition `cohesive_interface` applies

$$
\delta = \sqrt{\langle\delta_n\rangle^2 + \beta^2 |g_t|^2}, \qquad
\kappa = \max_{\text{history}} \delta, \qquad
D(\kappa) = \frac{\delta_f\,(\kappa - \delta_0)}{\kappa\,(\delta_f - \delta_0)}
\quad (0 \text{ below } \delta_0,\ 1 \text{ above } \delta_f),
$$

$$
t = (1 - D)\, k_0 \left( \langle\delta_n\rangle\, n + \beta^2 g_t \right)
+ k_0 \min(\delta_n, 0)\, n, \qquad
\delta_0 = \frac{\sigma_c}{k_0}, \quad \delta_f = \frac{2\Gamma}{\sigma_c},
$$

with the strength $\sigma_c$, the fracture energy $\Gamma$, the stiffness $k_0$ of the
rising branch and the shear ratio $\beta$. In pure opening the traction rises with the
slope $k_0$ to $\sigma_c$ and falls linearly to zero at the final opening $\delta_f$;
the area under the law is $\Gamma$. Unloading returns to the origin. The last term is
contact: closing is resisted with $k_0$ whatever the damage, without friction. One law
acts per node pair, weighted with the area of the interface that belongs to the pair,
and the pairs inside a pre-crack box start separated. The bulk is elastic: there is no
damage field.

**Relaxation time.** The energy release rate of the strip does not depend on the crack
length, so above the critical load there is no equilibrium with a partial crack, and a
rate-independent law lets the crack cross the strip within one load step; a run without
a rate stops with step cuts once that load is passed. The runs of section 3.5 have the
viscosity of the damage for the same reason. Here the damage of a node pair follows its
value of the law with a delay,

$$
\dot D = \frac{D(\kappa) - D}{\tau},
$$

and the crack advances at a speed that grows with the excess of $G$ over $\Gamma$. The
effect of $\tau$ on the result is measured by a run with half the value.

**Closed form.** Far ahead of the tip the strip is in uniaxial strain and far behind it
is unloaded, so the energy released per unit of advance is
$G = \sigma_\mathrm{far}\,\Delta$ for any length of the crack and of the process zone,
with $\Delta$ the displacement of one edge. With $H$ the half height of the strip and
the rising branch of the law in series with the strip,

$$
\sigma_\mathrm{far} = K \cdot 2\Delta, \qquad
\frac{1}{K} = \frac{2H}{M} + \frac{1}{k_0}, \qquad
M = \frac{E\,(1-\nu)}{(1+\nu)(1-2\nu)},
$$

and the crack runs when $G = \Gamma$: at $\Delta = 0.01541$ µm and
$\sigma_\mathrm{far} = 19.47$ MPa for the values of Table 26 ($H = 50$ µm,
$M = 63{,}494$ MPa; `derived`).

**A second field on the split.** Every variable has two values on a split interface. For
a scalar field, an order parameter or a damage, the interface is then a wall without
flux; the boundary condition `interface_tie` keeps the field continuous with a penalty.
The strip has the displacement only, and no case of this report uses the tie.

### 9.3 Parameters

The strip of section 3.5, meshed whole: $300\times100$ µm in plane strain, with a
pre-crack of 75 µm on the middle line. The two edges parallel to that line are displaced
by $+\Delta$ and $-\Delta$ normal to it and held along it; the end far from the
pre-crack is held along the line. The nodes of the middle line are doubled, the lower
half of the strip being one side of the split.

**Table 26.** Parameters of case B10, first part.

| Quantity | Value | Provenance |
|---|---|---|
| Young modulus, Poisson ratio | 48,490 MPa, 0.2897, isotropic | `derived`, as in section 3.5 |
| fracture energy of the interface $\Gamma$ | 0.3 MPa µm | `assumed`: 0.25 of the bulk value of section 3.5 (1.2 MPa µm, the 1.2 J/m² of Table 2), the multiplier written for the band there |
| strength $\sigma_c$ | 40 MPa; one run with 60 MPa | `assumed`: about twice $\sigma_\mathrm{far}$ at the critical load, so that the interface far ahead of the tip stays intact |
| stiffness of the rising branch $k_0$ | 133,333 MPa/µm (peak at 1/50 of the final opening of 0.015 µm) | `assumed`: default of the boundary condition |
| shear ratio $\beta$ | 1 | `assumed`: default; the loading is in opening |
| relaxation time $\tau$ | 0.0005 s; one run with 0.00025 s | `assumed`, numerical |
| loading | $\Delta$ raised at 0.003 µm/s from 0.0145 µm ($G = 0.266$ MPa µm) in 50 steps of 0.02 s | `assumed` |
| elements at the interface | 2.5 µm and 1.25 µm (uniform meshes of $120\times40$ and $240\times80$), 0.83 µm (the first mesh divided 1:3 for $\lvert y\rvert < 10$ µm); linear elements, $2\times2$ Gauss points | variable of the series: the sizes of section 3.5 without the smallest |

The process zone at the tip is about $E'\,\Gamma/\sigma_c^2 = 10$ µm long, with
$E' = E/(1-\nu^2)$ (`derived`; 4.4 µm at 60 MPa): 4, 8 and 12 node pairs on the three
meshes.

### 9.4 Cases and results

Deck `decks/twin/B10_cohesive_interface_crack_propagation.i` (0.83 µm elements);
`scripts/twin_b10_cohesive_check.py` writes one copy per run and evaluates them; steps
in `docs/reproduce_twin.md` section 19. Five runs: the three element sizes, one run with
half the relaxation time and one with a strength of 60 MPa. All steps of all runs
converged, with at most 7 Newton iterations.

The crack tip is the last point of the interface whose normal opening is at least the
final opening of the law, interpolated between node pairs. $G = \sigma_\mathrm{far}\,
\Delta$ is formed with $\sigma_\mathrm{far}$ from the displacement of the nodes at the
end far from the pre-crack. Read from a run are $G$ at first motion, when the tip is
0.25 µm past the pre-crack; $G$ at the start of growth, when it is 2 µm past, as in
section 3.5; and the energy dissipated per unit of advance while the tip is 5 to 25 µm
past the pre-crack, from the work of the tractions less the change of the stored energy
of the interface.

**Table 27.** Case B10, first part: energy release rate $G$ in MPa µm; the fracture
energy of the interface is 0.300. Tier 2: against the closed form $G = \Gamma$, and
against the runs of section 3.5 with the same code (Table 28).

| Elements at the interface | Nodes | Strength | $\tau$ | $G$ at first motion | $G$ at the start of growth | Energy dissipated per advance | Wall time |
|---|---|---|---|---|---|---|---|
| 2.5 µm | 5,082 | 40 MPa | 0.0005 s | 0.3035 | 0.3128 | 0.328 | 46 s |
| 1.25 µm | 19,762 | 40 MPa | 0.0005 s | 0.3043 | 0.3096 | 0.323 | 259 s |
| 0.83 µm | 14,460 | 40 MPa | 0.0005 s | 0.3045 | 0.3095 | 0.323 | 182 s |
| 0.83 µm | 14,460 | 40 MPa | 0.00025 s | 0.3029 | 0.3070 | 0.318 | 177 s |
| 0.83 µm | 14,460 | 60 MPa | 0.0005 s | 0.3062 | 0.3167 | 0.350 | 126 s |

**Table 28.** The same strip with the weak band of the phase-field damage (section 3.5,
Table 5; half of the strip, viscosity of the damage 0.001 MPa s) and with the cohesive
interface: $G$ at the start of growth in MPa µm, and its ratio to the interface energy
written in the deck. Tier 2.

| Elements on the path | Interface energy written | Band | Band over the written value | Cohesive interface | Interface over the written value | Wall time, band | Wall time, interface |
|---|---|---|---|---|---|---|---|
| 2.5 µm | 0.300 | 1.076 | 3.59 | 0.3128 | 1.043 | 505 s | 46 s |
| 1.25 µm | 0.300 | 0.829 | 2.76 | 0.3096 | 1.032 | 1,214 s | 259 s |
| 0.83 µm | 0.300 | 0.734 | 2.45 | 0.3095 | 1.032 | 1,626 s | 182 s |
| 0.42 µm | 0.300 | 0.647 | 2.16 | not run | | 3,604 s (host) | |

![B10](../../figures/twin/B10_cohesive_interface_crack_propagation.png)

**Figure 18.** Case B10, first part. Top and center: the strip with the cohesive
interface on 0.83 µm elements at the start of growth and at the end of the run, colored
by the stress normal to the interface, with the displacement magnified 300 times, and
the opening along the interface. Bottom: stress far ahead of the tip against the
displacement of an edge, with the closed-form point; advance of the tip against $G$ for
the five runs; $G$ at the start of growth over the written interface energy for the
interface and for the band of section 3.5. The case has no damage field. Animation:
`figures/twin/B10_cohesive_interface_crack_propagation.gif`.

1. **The crack runs at the fracture energy written for the interface.** In all five
   runs the tip leaves the pre-crack at $G = 0.303$ to 0.306 MPa µm, 1.0 to 2.1 % above
   0.300, and is 2 µm past it at 0.307 to 0.317 (2.3 to 5.6 % above). The stress far
   ahead of the tip at the start of growth is 19.8 to 20.0 MPa, against 19.47 MPa of the
   closed form (19.50 MPa at a strength of 60 MPa), and stays below 22.2 MPa to the end
   of the runs: the interface far ahead of the tip stays intact.
2. **The element size on the path hardly matters.** $G$ at the start of growth is
   0.3128, 0.3096 and 0.3095 on 2.5, 1.25 and 0.83 µm, a spread of 1 %, with 4 to 12
   node pairs in the process zone. With the weak band it falls from 1.076 to 0.734 on
   the same three sizes (32 %).
3. **What is left above the fracture energy is the rate.** With half the relaxation
   time $G$ at the start of growth falls from 0.3095 to 0.3070; a straight line through
   the two values gives 0.3045 for a relaxation time of zero, 1.5 % above the fracture
   energy. The energy dissipated per unit of advance, 0.318 to 0.328 (0.350 at 60 MPa),
   lies inside the range of $G$ of the window in which it is taken (0.314 to 0.343;
   0.329 to 0.378 at 60 MPa): the delay adds 6 to 9 % to the fracture energy at the
   speeds of these runs, and 17 % at 60 MPa.
4. **The strength changes the speed, not the load.** At 60 MPa the tip leaves the
   pre-crack at 0.3062 and then advances at less than half the speed for the same $G$:
   with a shorter final opening and a shorter process zone the same relaxation time
   costs more. A deck with a higher strength needs a shorter relaxation time.
5. **$G$ for a tip at rest, read as in section 3.5, is not a measure here.** The
   straight line through the tip speed against $G$ gives 0.249 to 0.290, below the
   fracture energy, which no crack at rest can have: the speed is not linear in $G$ in
   that window (Figure 18, bottom center). The first motion of the tip is the measure of
   the load of a crack at rest for these runs.
6. **Against the weak band.** For a boundary whose place is known and that lies along
   element faces, the interface gives the written interface energy to 1 to 2 % on
   elements of half the damage length. The weak band gives 3.6 times the written value
   there, 2.2 times on elements six times smaller, and 1.9 times for elements of zero
   size (the 0.48 of the bulk value of Table 4). The band is not a model of an interface
   with the written energy unless it is several damage lengths wide (Table 4); the
   interface is. The interface has a strength of its own, 40 MPa here, which the band
   does not have: the strength of a band follows from its energy and the damage length.

**What of case B10 is done.** The comparison is made on the one geometry on which both
routes can be set up alike: a straight boundary along the mesh, loaded in opening. Not
done:

- the plates of cases B1 and B4, as case B10 is posed in `docs/17` (a crack path on a
  boundary inclined to the mesh). The split follows element faces, so an inclined twin
  boundary needs a mesh with faces along it. PINNACLE reads meshes from files and
  generates meshes with marked grain boundaries, but the split takes a box of elements
  and not a marked boundary, and none of these meshes was tried with it;
- mixed-mode loading (the law has one fracture energy for opening and shear);
- the interface beside the twin field or beside slip, where the order parameter and the
  damage have two values on the interface and have to be tied or left as a wall;
- the interface beside a damage field of the bulk (deflection against penetration);
- a comparison with a published simulation: (grilli 2021 boundaries) names an interface
  strength and a cohesive energy, and its geometry was not set up.

### 9.5 What to expect when the parameters change

- **Fracture energy of the interface.** The load at which the crack runs follows from
  $G = \Gamma$ (section 9.2); unlike the multiplier of a weak band, the written value is
  the value the crack finds.
- **Strength.** It has to lie above the stress the interface carries far from the crack
  while the crack runs, or the whole interface fails at once. A higher strength shortens
  the process zone (10 µm at 40 MPa, 4.4 µm at 60 MPa), which then needs smaller
  elements for the same number of node pairs, and it slows the crack at a given
  relaxation time.
- **Relaxation time.** The result depends on it by 1 to 2 % at the values used. It is a
  numerical parameter and is reported with a result, together with a run at half the
  value.
- **Element size.** 1 % between 4 and 12 node pairs in the process zone. Fewer pairs
  were not run.
- **Loading mode.** The law has one fracture energy for opening and shear; no run with
  shear was made.
- **Orientation of the boundary.** The interface lies on element faces. A boundary
  inclined to the mesh needs a mesh made with faces along it.

### 9.6 Cost

A run with the interface takes 46 to 259 s on two threads of the workstation (5,082 to
19,762 nodes, two unknowns per node, at most 7 Newton iterations per step). The run with
the band on the same element size takes 505 to 1,626 s (three unknowns per node, up to
19 iterations): a factor of 5 to 11, for a mesh of the whole strip against half of it.
The wall times were taken in different sessions on a machine that ran other work and
give the order only.

## 10. Twin pair and crack at a notch, against a published phase-field simulation

### 10.1 Purpose

Sections 4 and 5 verified the coupled solve of twin field, slip and damage against
controls. This section, case B7d of `docs/17`, compares it with a published simulation:
(hu 2026 microcrack) couples crystal plasticity, a phase field for two twin variants
and a phase field for fracture, and pulls notched single crystals of a magnesium alloy.
Two of its cases are run. In case 5 (tension along the c axis) a symmetric pair of
$\{10\bar12\}$ twins starts at the notch root, the stress drops, and a crack starts
later on the boundary between the two twins. In case 1 (tension normal to the c axis,
c along the notch) no twin forms and a crack runs from the notch root. Case 1 tests the
fracture part alone, case 5 the three fields together. It is the first comparison of
this part with a published simulation (tier 3).

### 10.2 Governing equations

The model of the source, with $\eta_1$, $\eta_2$ the two twin fields and $d$ the damage:

$$
\boldsymbol\varepsilon = \boldsymbol\varepsilon_e + \boldsymbol\varepsilon_{slip} + \sum_{v} h(\eta_v)\,\gamma_{tw}\,\mathbf S_v ,
\qquad h(\eta) = 3\eta^2 - 2\eta^3 ,
\qquad \boldsymbol\sigma = g(d)\,\mathbb C:\boldsymbol\varepsilon_e ,
$$

$$
\psi_{tw} = \sum_v \big[W\,\eta_v^2(1-\eta_v)^2 + \kappa\,|\nabla\eta_v|^2\big] + W_a\,\eta_1^2\eta_2^2 ,
\qquad \dot\eta_v = -L\,\frac{\delta\Psi}{\delta\eta_v} ,
$$

$$
g(d) = k + (1-k)\,\big[1 - (3d^2 - 2d^3)\big] ,
\qquad
\frac{1}{M}\,\dot d = G_c\,l\,\nabla^2 d - \frac{G_c}{l}\,d - g'(d)\,\psi^+ ,
$$

with $\psi^+ = \tfrac12 K\langle\mathrm{tr}\,\boldsymbol\varepsilon_e\rangle_+^2 + \mu\,\mathrm{dev}\,\boldsymbol\varepsilon_e:\mathrm{dev}\,\boldsymbol\varepsilon_e$.
Slip follows a power law on each system, $\dot\gamma^\alpha = \dot\gamma_0\,|\tau^\alpha/g^\alpha|^{n}\,\mathrm{sign}\,\tau^\alpha$,
in the parent and in the twin lattices, with the hardening
$\dot g^\alpha = \sum_\beta q^{\alpha\beta}\,h_0\,\mathrm{sech}^2\!\big(h_0\Gamma/(g_s-g_0)\big)\,|\dot\gamma^\beta|$
on the accumulated slip $\Gamma$ of the point. PINNACLE solves these as rows of one block
solve (section 5.2); the keys for the split of the driving energy, the hardening law and
the cubic degradation in all rows were added for this case (PINNACLE Phase 71,
ADR 0087).

Two properties of these equations decide how a run starts. At $\eta = 0$ and $d = 0$
both evolution equations are at rest for any load, because $h'(0) = 0$ and $g'(0) = 0$.
And nothing in them keeps $d$ between zero and one. The source states neither a seed
nor an initial field nor a bound. Two additions to the framework follow from this.

*The degradation outside $0 \le d \le 1$ (PINNACLE Phase 72, ADR 0088).* Beside a crack
the damage of a Galerkin solve with a viscosity undershoots zero, and at the crack it
overshoots one. The cubic formula pushes a negative damage further down, $g''(0) < 0$,
and is a negative stiffness for $d < -0.5$. With `tangent_continuation = true` the
function follows its tangents outside the interval: $g$ and $g'$ are continuous, the
stiffness stays positive and the driving force bounded.

*Damage driven by the present energy (ADR 0088, addendum).* PINNACLE's damage row is
driven by the largest $\psi^+$ a point has seen (the history field of section 4.2). The
source states no such field. With `irreversible = false` on the driving-force material
the row is driven by $\psi^+$ of the present state.

*Seeds.* A constant source $\dot\eta_v = e$ on both twin fields, and an initial slope of
the degradation, $g'(0) = -s$ (the cubic form of PINNACLE with the parameter $s$).

### 10.3 Parameters

**Table 29.** The model of the source and what was carried over. Values of the source:
`data/extracted/mg_twin_fracture_hu2026_tables.csv`, read from the full text once and
not checked by a second reading.

| Part | Source | Deck |
|---|---|---|
| kinematics | small strain, two-dimensional | small strain, plane strain |
| elastic constants | $C_{11}$ 63.5, $C_{12}$ 25.9 GPa, isotropic [`reported_table`] | the same |
| slip | exponent 20, $\dot\gamma_0 = 1$ /s; basal, prismatic, pyramidal with $g_0$ 10, 40, 80 MPa, $g_s$ 50, 90, 180 MPa, $h_0$ 40, 1,500, 2,400 MPa; $q = 0.5$ [`reported_table`] | the same numbers on the three-dimensional families, the pyramidal one as first-order $\langle c+a\rangle$ [`assumed`: the in-plane slip systems of the source are not listed] |
| twin field | $W$ 8.85 MPa, gradient tensor with $\Lambda_{33}$ 5.6 MPa µm² and $\Lambda_{11} = \Lambda_{22} = 15\,\Lambda_{33}$, $L$ 0.56 /(MPa s), $\gamma_{tw}$ 0.129, $W_a$ 90 MPa [`reported_table`] | the same well, mobility, shear and penalty; $\kappa$ = 84 MPa µm² in the plane, half-width of a twin boundary 3.1 µm [`assumed`: with axes along the shear direction, the plane normal and their cross product, as printed, the tensor is isotropic in the model plane with the larger value] |
| damage | $l$ 5 µm, $G_c$ 0.05 J/m², $M$ 1.6 /(MPa s) [`reported_table`] | the same |
| rest stiffness $k$ | "a small positive parameter" | $10^{-6}$ [`assumed`] |
| history field | none stated | none (`irreversible = false`) |
| seeds | none stated | $e = 10^{-16}$ /s, $s = 10^{-4}$ [`calibrated`, Tables 30 and 31] |
| body | crystal of $200\times200$ µm between two elastic strips of 50 µm; slot of $4\times100$ µm with a round end [`reported_text`] | the crystal without the strips; slot with a square end |
| elements | quadratic triangles of 1 to 3 µm [`reported_text`] | bilinear quadrilaterals of 2 µm; 4 µm for the seeds |
| load | $10^{-3}$ /s to 1 % [`reported_text`] | the same, 200 steps |

### 10.4 Cases and results

Deck `decks/twin/B7d_mg_notched_crystal_twin_pair_crack.i` (case 5 on 2 µm); the script
`scripts/twin_b7d_check.py` writes the other case, the other mesh and the variants.

*The degradation.* Without the continuation the run of case 1 on the 4 µm mesh stopped
converging at the step at which the crack started to run. One step before, the damage
was 1.29 at the node of the notch root, 1.16 at its two neighbors and −0.46 at the next
two. Four restarts from a checkpoint before that step did not pass it: unchanged, a
quarter of the time step, the whole elastic energy as driving energy, and a rest
stiffness of $10^{-3}$. With the continuation the step converged in six Newton
iterations at the step of the deck. All runs below use it.

*The history field.* On the 4 µm mesh the crack of case 1 with the history field
widens to a wedge behind its tip: 4,544 µm² of damaged area at 0.80 % strain and
11,898 µm² at 0.88 %, against 3,287 and 6,282 µm² without it, where the crack is narrow
along the notch line. The crack length as the source defines it (the crack energy over
the region with $d > 0.9$, divided by $G_c$) is 1,456 µm at the end of the run with the
history field and 145 µm without, on a crystal of 200 µm; the source reports 93 µm at
0.85 %. The stress curve is the same in both up to the collapse. Case 5 hardly differs
between the two. The runs below have no history field.

**Table 30.** Twin source, case 5 on the 4 µm mesh. Onset: strain at which the summed
twin field passes 400 µm².

| $e$, 1/s | Onset | Peak stress | Strain at the peak |
|---|---|---|---|
| $10^{-4}$ | 0.159 % | – | – |
| $10^{-8}$ | 0.203 % | 56.9 MPa | 0.205 % |
| $10^{-12}$ | 0.227 % | 63.2 MPa | 0.225 % |
| $10^{-16}$ | 0.249 % | 67.4 MPa | 0.245 % |
| source [`digitized`] | first twin between 0.25 and 0.30 % | 69.8 MPa | 0.25 % |

**Table 31.** Slope of the degradation, case 1 on the 4 µm mesh (runs with the history
field). Onset: strain at which the summed damage passes 10 µm².

| $s$ | Onset |
|---|---|
| $10^{-4}$ | 0.327 % |
| $10^{-6}$ | 0.377 % |
| $10^{-8}$ | 0.417 % |
| source [`digitized`] | first crack between 0.30 and 0.35 % |

Both onsets move with the logarithm of the seed, the twin onset by 0.011 % strain per
decade. The twin source was set on the peak of case 5. The slope is the largest of the
three values; a larger one was not tried, because the slope is also a loss of stiffness
at small damage (the peak of case 1 falls from 76.0 to 73.5 MPa between $10^{-6}$ and
$10^{-4}$).

![Case B7d, case 5](../../figures/twin/B7d_c5_h2_s4_e16_nh.png)

**Figure 19.** Case B7d, case 5 (tension along the c axis) on the 2 µm mesh. Top: mean
stress along the load, twin fraction and crack length against strain, with the
digitized values of (hu 2026 microcrack). Middle: the difference of the two twin order
parameters at 0.27, 0.59, 0.80 and 1.00 % strain, the strains of the points A to D of
the source. Bottom: the damage at the same strains. Animation:
`figures/twin/B7d_c5_h2_s4_e16_nh.gif`.

**Table 32.** Case 5, tension along the c axis. Source values [`digitized`].

| Quantity | Source | 4 µm | 2 µm |
|---|---|---|---|
| stress at 0.10 % | 31.4 MPa | 29.5 | 29.1 |
| stress at 0.20 % | 59.7 MPa | 56.9 | 56.2 |
| peak stress | 69.8 MPa at 0.25 % | 67.4 at 0.245 % | 68.0 at 0.250 % |
| first twin (fraction above 0.03 %) | 0.25 to 0.30 % | 0.255 % | 0.260 % |
| stress at 0.50 % | 3.7 MPa | 17.2 | 15.3 |
| twin fraction at 0.50 % | 5.1 % | 3.5 | 3.4 |
| twin fraction at 1.00 % | 11.1 % | 6.9 | 6.9 |
| first crack ($d > 0.9$) | 0.55 to 0.60 % | 0.565 % | 0.420 % |
| crack length at 1.00 % | 11.0 µm | 18.9 | 15.1 |
| stress at 1.00 % | 3.1 MPa | 11.8 | 9.0 |
| inclination of a twin band to the notch line at 1.00 % | 42° | 46° | 47° |
| width of a twin band at 1.00 % | 16 µm | 10.6 µm | 10.5 µm |
| largest twin order parameter at 1.00 % | 1 (color of the bands in Fig. 11(c) of the source) | 0.53 | 0.82 |
| mean twin fraction inside a band at 1.00 % | – | 0.33 | 0.44 |

The band of the runs is one arm of the pair, both variants together, and its width is
the twinned area over its length. The sequence is that of the source: two twin bands
grow from the notch root toward the lower corners, the stress drops when they form, and
the crack starts later at the notch root between the two, with the shield shape of the
source's crack.

The twin bands differ from those of the source in three respects. They are not twinned
completely: the order parameter reaches 0.82 on the 2 µm mesh and 0.53 on the 4 µm mesh
at 1 % strain, where the bands of the source are at 1; the twinned area is the same on
both meshes and sits in a narrower, fuller band on the finer one. With the gradient
coefficient of the deck the half-width of a twin boundary is 3.1 µm [`derived`], 1.5
elements of 2 µm, against the six linear elements per half-width that a result on a
twin boundary needs (section 4.5): the bands are not resolved. Second, each arm changes
its variant along its length, the variant of the source's band near the notch root and
the other one in the outer part. In the model plane the transformation strains of the
two variants are nearly the same tensor (normalized product 0.992 [`derived`]: the twin
plane of one variant is 3.7° from the conjugate plane of the other), so a gradient
energy that is isotropic in the plane does not select the variant of a band. Third, the
crack starts earlier on the finer mesh, at 0.42 % against 0.565 % strain: the agreement
of the 4 µm run with the source in this number does not hold on the finer mesh.

Not reproduced: after the drop the stress falls from 21 MPa at 0.30 % to 9 MPa at
1.00 % strain (2 µm) where the source is at 4 MPa from 0.40 % on, and the twin fraction
grows at about two thirds of the rate of the source. In the source the twins carry most of
the strain after the drop (accumulated twin shear 1.47 % against basal slip 0.66 % at
the end of loading [`digitized`]); in these runs slip carries about half. Five
candidates were not separated: the in-plane slip systems of the source; the reading of
its gradient tensor (a coefficient of 5.6 MPa µm² across the twin plane instead of 84
would give a boundary half-width of 0.8 µm and a preference of each variant for its
habit plane, and would fit the three differences above; the key `gradient_normal`
holds one tensor for all components of a variable, so two variants with different
planes need two variables); the mesh; the elastic strips; and the slip resistances
inside a twin, whose initial values the source does not give.

![Case B7d, case 1](../../figures/twin/B7d_c1_h2_s4_e16_nh.png)

**Figure 20.** Case B7d, case 1 (tension normal to the c axis) on the 2 µm mesh. Top:
mean stress along the load, twin fraction and crack length against strain, with the
digitized values of (hu 2026 microcrack). Middle: the twin order parameters, which stay
zero. Bottom: the damage at 0.20, 0.33, 0.50 and 0.85 % strain. Animation:
`figures/twin/B7d_c1_h2_s4_e16_nh.gif`.

**Table 33.** Case 1, tension normal to the c axis. Source values [`digitized`].

| Quantity | Source | 4 µm | 2 µm |
|---|---|---|---|
| stress at 0.20 % | 58.3 MPa | 54.0 | 53.4 |
| peak stress | 71.4 MPa at 0.35 % | 73.5 at 0.385 % | 71.7 at 0.415 % |
| stress at 0.50 % | 62.6 MPa | 71.0 | 70.7 |
| stress at 0.70 % | 39.9 MPa | 7.6 | 7.3 |
| twin fraction | 0 | 0 | 0 |
| first crack ($d > 0.9$) | 0.30 to 0.35 % | 0.405 % | 0.336 % |
| crack length at 0.50 % | 16.6 µm | 7.5 | 4.1 |
| crack length at 0.70 % | 52.0 µm | 75.7 | 54.1 |
| crack length at 0.85 % | 93.0 µm | 210 | 136 |

No twin forms, as in the source. Up to the peak the run follows the source: 53.4 against
58.3 MPa at 0.20 % strain (−8 %), a peak of 71.7 against 71.4 MPa, the first crack at
0.336 % against 0.30 to 0.35 %. The peak of the run is a plateau between 69 and 72 MPa
from 0.35 to 0.55 %, where the source has fallen to 62.6 MPa at 0.50 %.

After that the run and the source differ in kind. In the source the crack grows steadily
to 93 µm at 0.85 % and the stress falls gradually to 5 MPa. In the run the crack grows
slowly to 19 µm at 0.68 % (source: 40 µm at 0.65 %) and then runs, 54 µm at 0.70 % and
85 µm at 0.72 %, and the stress falls from 64 MPa at 0.60 % to below 5 MPa at 0.705 %.
The equal crack length at 0.70 % is the crossing of two different curves. The crack of
the run branches into two arms toward the lower corners about 30 µm below the notch
root, with a wide zone of partial damage between and below them and a band of damage
along the lower edge; the source shows one crack along the notch line. The run of the
crack depends on the seed: with a slope of $10^{-6}$ on the same mesh the first crack is
at 0.370 %, the stress is still 67.8 MPa at 0.70 % and 10.9 MPa at 0.85 %, and the crack
is 10.8 and 36.9 µm long at 0.70 and 0.85 %. Neither slope gives the gradual fall of the
source.

*Accuracy statement.* Tier 3 with two calibrated seeds; numbers of the 2 µm mesh. In
agreement: the stress up to the peak in both cases (peak values within 2.6 % in case 5
and 0.4 % in case 1), the strain of the first twin in case 5, the first crack of
case 1, the sequence of case 5 and the inclination of its twin bands (47° against 42°).
Not in agreement: the stress of case 5 after the drop and its twin fraction, its twin
bands (not twinned completely, not resolved, a change of variant along each band), its
first crack (0.42 % against 0.55 to 0.60 %), and the growth of the crack of case 1 (a
sudden run with branching and a collapse of the stress at 0.70 % strain, against steady
growth and a gradual fall to 0.85 %).

### 10.5 What to expect when the parameters change

- **Seeds.** The onsets move with the logarithm of the seeds (Tables 30 and 31). A
  comparison of onsets with a model that states no seed is a calibration of the seed.
  What does not depend on the seeds is the order of the events, the stress after the
  twins have formed and the rate of the twin fraction.
- **Degradation.** With the cubic form in a block solve the continuation is needed as
  soon as a crack runs. With the quadratic form of sections 3 to 5 the stiffness returns
  beyond $d = 1$ and the run does not fail there.
- **History field.** With it the damaged region behind a moving tip is wider and the
  crack length of the source's definition is not a length. Without it a damage can
  decrease where the energy falls; the viscosity limits the rate.
- **Mesh.** Between 4 µm and 2 µm elements the peak stress, the strain of the first twin
  and the twin fraction of case 5 change by less than 1 %. The stress after the drop
  (17.2 and 15.3 MPa at 0.5 %), the first crack (0.565 and 0.420 %) and the filling of
  the twin bands (largest order parameter 0.53 and 0.82) change: what depends on the
  twin boundary and on the crack is not converged at 2 µm.
  In case 1 the peak (73.5 and 71.7 MPa) and the first crack (0.405 and 0.336 %) change,
  the strain of the collapse does not (0.707 and 0.705 %).

### 10.6 Cost

**Table 34.** Case B7d: the final runs on eight threads of the compute host (one
process, NumPy, float64; 200 load steps of 0.05 s).

| Run | Elements | Accepted steps | Smallest step | Newton iterations (least, most, mean) | Wall time |
|---|---|---|---|---|---|
| case 5, 4 µm | 2,450 | 201 | 0.025 s | 3, 14, 5.9 | 655 s |
| case 5, 2 µm | 9,900 | 204 | 0.025 s | 3, 23, 6.6 | 5,013 s |
| case 1, 4 µm | 2,450 | 202 | 0.025 s | 3, 22, 6.9 | 834 s |
| case 1, 2 µm | 9,900 | 252 | 0.00625 s | 3, 25, 8.4 | 17,218 s |

No step failed to converge after its cuts. From 4 µm to 2 µm the wall time grows by a
factor of 7.7 in case 5 and 21 in case 1 for four times the elements: the sparse direct
solve of the coupled system and, in case 1, the cut steps while the crack runs.

## 11. Limits and what was not obtained

**Limits of the models as built.**

- The weakening of an interface is an input per interface type; nothing here establishes
  it for a twin boundary of magnesium.
- The fracture parameters of the magnesium cases are assumed. The damage row has no
  tension-compression split, no contact of crack faces, no degradation of the
  twin-boundary energy by the crack.
- Small strain in the coupled solve. The lattice may differ from element to element
  (section 5.5), but the twin order parameter is one field over the mesh: a twin that
  reaches a grain boundary continues into the neighbor as the twin of that lattice,
  without resistance, and variants do not compete. The stiffness is isotropic.
- With the slip resistances of the alloy a grain whose c axis is tilted from the load
  yields by basal slip at about 150 MPa, far below the stress at which the nucleation
  rule of Part VI, section 6, fires with its mesh-bound threshold. A polycrystal with
  slip therefore does not nucleate twins with these values; the lamellae of section 5.5
  are seeded.
- Two linear elements per boundary half-width overstate the damage on an inclined twin
  boundary (section 4.5). On second-order elements of the same size the damage is within
  4.3 % of the plate with every element divided (section 8.11), but they were run on the
  plate without slip only, and the framework example with slip did not finish on them.
  Linear elements of 1 µm overstate the damage where a lamella
  is blocked by a fixed face by a factor of 2.8 when slip relaxes the corner (section
  8.9).
- The weak band does not give a running crack the fracture energy that is written for
  it: on the two elements per damage length of the plates of this report a crack runs
  along it at 0.74 of the load of the bulk, where the multiplier is 0.25 and the
  resolved value 0.48 (section 3.5). The damage values of sections 3 to 5 are those of
  their decks; a boundary written there with a quarter of the bulk fracture energy
  resists a running crack on those meshes with about three quarters of the load of the
  bulk.
- On the Al 2219 plate the patch does not correct the fracture strain or the crack path
  of the coarse plate, and the two-way iteration does not converge there (section 7).
- On the same plate the refinement during the run moves the failure earlier, because
  the coarse polycrystal around the refined zone is stiffer than the fine one (section
  8.6): by 0.70 % strain from the h20 mesh and by 0.23 % from the h40 mesh, from which
  the stress-strain curve and the crack path of the fine plate are recovered (section
  8.8). The scheme needs a starting mesh on which the response away from the failing
  zone is converged, and its indicator does not estimate a discretization error. With
  one material the run refined on the way stays 0.2 to 1.4 % strain later than the fine
  plate, depending on threshold and rings (section 8.7).
- The refinement during the run has one level of 1:3 in the plane of a layered mesh of
  quadrilaterals or hexahedra. In a zone refined on the way the
  lattice orientation keeps the resolution of the starting mesh. On the lamella plate
  one threshold and one number of rings were run; at the blocked corner the refined run
  is 15 % above the plate with every element divided (section 8.9).
- Divided elements are joined again by the rule of section 8.10, which was run on one
  case with one set of values. On the lamella plate it saves 3.3 % of the elements,
  because the boundaries stay where they are. A quadrature point of a joined element
  takes the state of the nearest former point, which is a loss for a state that varies
  inside the element; the plate with slip was not run with the rule.
- The cohesive interface follows element faces, on linear elements at small strain, with
  one fracture energy for opening and shear and without friction, and it is assembled by
  the block solve `pf_fem_transient` only. On the strip its result depends on the
  relaxation time by 1 to 2 % at the values used (section 9).
- The global-local pipeline passes the displacement only. No damage or state is handed to
  the patch, the feedback is a displacement and not a force, a pass is a whole history,
  and several indicated zones give one box. On the `staggered` route the recorder stores
  the displacement only, so the patch box is given by hand there.

**Not obtained.**

- Any tier 4 agreement, and any tier 3 comparison beyond the two notched single
  crystals of section 10. Open cases of `docs/17` section 8: crack deflection
  against penetration at an inclined weak interface (B1 as posed there), a series of
  runs; the apparent toughness of a band against its width for a crack that propagates
  (B2; section 3.5 treats the widths for a crack at rest and one width for a running
  crack); twin or crack in simple shear (B3); an incident twin on a barrier twin (B4); the twinned 304 bicrystal with and
  without hydrogen (B5), the one direct measurement found; first damage at a contraction
  twin (B6); case B7 as posed, with grains side by side, nucleated twins and the
  comparison with the polycrystal figures of (hu 2026 microcrack) (section 5.5 is three
  layers with seeded lamellae; section 10 is its notched single crystals); annealing twins of a nickel alloy (B8); misorientation-dependent
  void sites in 316H (B9).
- The second part of case B10: the cohesive interface against the interface-weakened
  phase field on the plates of cases B1 and B4, where the boundary is inclined to the
  mesh. Also not run with the interface: mixed-mode loading, the interface beside the
  twin field, beside slip or beside a damage field of the bulk, and a comparison with a
  published simulation (section 9.4). The first part, a straight boundary along the
  mesh loaded in opening, is section 9.
- A crack that grows along a twin boundary (the cracks of sections 3.5 and 9 run along a
  band and along an interface in a strip without a twin field), and a case with a crack
  inside the patch of the lamella plate.
- A trained operator as the patch, and the network routes of the coupled twin and damage
  solve.
- The refinement during the run with an indicator of the error of the bulk, with a
  second level, or on a twin case with more than one lamella; the way back on a plate in
  which a twin nucleates and crosses a grain, or on a plate with slip; second-order
  elements on a plate with slip.
- Case B7d (section 10): the two seeds are calibrated, so the onsets are not
  predictions. Not obtained: the stress of case 5 after the stress drop and its twin
  fraction; twin bands that are twinned completely and keep one variant; a steady
  growth of the crack of case 1. Not run: a mesh finer than 2 µm, on which the twin
  boundaries would be resolved (the first crack of case 5 moves with the mesh); a
  gradient energy with its own twin plane per variant; the elastic strips and the
  rounded slot of the source; the seeds on the 2 µm mesh beyond one other pair in
  case 1; cases 2 to 4 of the source and its polycrystals.

## 12. Computational cost

**Table 35.** Wall times on the compute host (float64; magnesium cases one process with
four threads, plate runs two threads each), except where a row names the workstation.

| Case | Section | Size | Wall time |
|---|---|---|---|
| B1, prescribed lamella | 3 | 1,681 nodes, 1 load step | below 1 s |
| B2, band width, 48 runs (workstation) | 3.5 | 641 or 33 nodes | 0.8 to 4.4 s each, 94 s |
| B2, crack along the band, 10 runs (workstation, two threads; the two largest on the host) | 3.5 | 2,541 to 26,938 nodes, 30 to 50 steps | 175 to 3,604 s each |
| B7a, twin with damage, and its control | 4 | 2,501 nodes, 24 steps | 39 s, 37 s |
| B7b, with slip | 5 | 2,501 nodes, 24 steps | 72 s |
| B7c, three grains with slip | 5.5 | 7,421 nodes, 24 steps | 356 s |
| C1a: global, patch, reference | 6 | 2,501 / 7,081 / 21,901 nodes, 14 steps | 19 s, 63 s, 471 s |
| C1b, two passes | 6 | as C1a | 182 s |
| Al 2219 plate: global h20, one-way patch, reference h80 | 7 | 308 / 1,056 / 3,232 elements, 209 to 225 steps | 502 s, 2,162 s, 6,461 s |
| Al 2219 plate, two-way, six passes | 7 | as above | 22,041 s |
| Al 2219 plate refined during the run, $\theta$ = 0.10 / 0.05 / 0.03 | 8 | 308 elements at the start, 1,088 / 1,676 / 1,876 at the end, 197 to 205 steps | 1,144 s, 1,050 s, 1,445 s |
| Al 2219 plate, control and all elements divided | 8 | 1,676 and 2,772 elements, 201 and 223 steps | 1,871 s, 12,425 s |
| J2 plate: coarse, refined during the run (four runs), control, all elements divided | 8.7 | 308, 1,752 to 2,092, 1,752 and 2,772 elements, 212 to 256 steps | 253 s, 941 to 1,303 s, 1,641 s, 2,521 s |
| Al 2219 plate from the h40 mesh: coarse, refined during the run, control, all elements divided | 8.8 | 860, 5,100, 5,100 and 7,740 elements, 218 to 228 steps | 2,320 s, 4,386 s, 6,803 s, 22,973 s |
| Lamella plate refined during the run: 1 µm, refined, 1/3 µm everywhere | 8.9 | 2,501 / 10,396 / 21,901 nodes, 24 steps | 39 s, 509 s, 1,558 s |
| The same with slip | 8.9 | as above | 76 s, 558 s, 1,811 s |
| C1e, the lamella plate refined during the run with the way back (workstation, four threads, shared) | 8.10 | 2,400 elements at the start, 9,912 at the end, 24 steps | not reported (section 8.13) |
| The lamella plate on second-order elements (workstation, four threads, shared) | 8.11 | 2,400 nine-node elements, 9,801 nodes, 24 steps | 708 s |
| B10, first part: cohesive interface on the strip, 5 runs (workstation, two threads) | 9 | 5,082 to 19,762 nodes | 46 to 259 s each |
| B7d, notched crystal: case 5 and case 1 on 4 µm and on 2 µm elements (eight threads) | 10 | 2,576 and 10,151 nodes, 201 to 252 steps | 655 s and 834 s; 5,013 s and 17,218 s |

## 13. References

- (aldakheel 2021 multilevel) F. Aldakheel et al., "Multilevel global-local techniques for adaptive ductile phase-field fracture", Computer Methods in Applied Mechanics and Engineering (2021). doi:10.1016/j.cma.2021.114175
- (ardeljan 2018 double) M. Ardeljan et al., "Explicit modeling of double twinning in AZ31 using crystal plasticity finite elements for predicting the mechanical fields for twin variant selection and fracture analyses", Acta Materialia (2018). doi:10.1016/j.actamat.2018.07.045
- (chen 2019 deflection) H. Chen et al., "A two-set order parameters phase-field modeling of crack deflection/penetration in a heterogeneous microstructure", Computer Methods in Applied Mechanics and Engineering (2019). doi:10.1016/j.cma.2019.01.014
- (cheng 2020 wavelet) J. Cheng et al., "Wavelet-enriched adaptive hierarchical FE model for coupled crystal plasticity-phase field modeling of crack propagation in polycrystalline microstructures", Computer Methods in Applied Mechanics and Engineering (2020). doi:10.1016/j.cma.2019.112757
- (clayton 2015 shear) J. D. Clayton et al., "Nonlinear phase field theory for fracture and twinning with analysis of simple shear", Philosophical Magazine (2015). doi:10.1080/14786435.2015.1076176
- (gerasimov 2018 nonintrusive) T. Gerasimov et al., "A non-intrusive global/local approach applied to phase-field modeling of brittle fracture", Advanced Modeling and Simulation in Engineering Sciences (2018). doi:10.1186/s40323-018-0105-8
- (goswami 2019 dual) S. Goswami et al., "Adaptive phase field analysis with dual hierarchical meshes for brittle fracture", Engineering Fracture Mechanics (2019). doi:10.1016/j.engfracmech.2019.106608
- (grilli 2021 boundaries) N. Grilli et al., "Modelling the nucleation and propagation of cracks at twin boundaries", International Journal of Fracture (2021). doi:10.1007/s10704-021-00606-y
- (grilli 2021 cohesive) N. Grilli et al., "Coupling a discrete twin model with cohesive elements to understand twin-induced fracture", International Journal of Fracture (2021). doi:10.1007/s10704-020-00504-9
- (hansendorr 2019 interface) A. C. Hansen-Dörr et al., "Phase-field modelling of interface failure in brittle materials", Computer Methods in Applied Mechanics and Engineering (2019). doi:10.1016/j.cma.2018.11.020
- (hu 2026 microcrack) J. Hu, B. Xu, J. Xiong, C. Yu, G. Kang, "Crystal plasticity-twinning-fracture coupled phase field modeling of plastic deformation and microcrack initiation and propagation in Mg alloys", Journal of the Mechanics and Physics of Solids 217 (2026) 106823. doi:10.1016/j.jmps.2026.106823
- (lim 2019 sensitivity) H. Lim, C. Battaile, J. Bishop, J. Foulk, "Investigating mesh sensitivity and polycrystalline RVEs in crystal plasticity finite element simulations", International Journal of Plasticity 121 (2019) 101-115. doi:10.1016/j.ijplas.2019.06.001
- (liu 2022 interaction) C.-L. Liu et al., "Finite strain crystal plasticity-phase field modeling of twin, dislocation, and grain boundary interaction in hexagonal materials", Acta Materialia (2022). doi:10.1016/j.actamat.2022.118444
- (miehe 2010 thermodynamically) C. Miehe, F. Welschinger, M. Hofacker, "Thermodynamically consistent phase-field models of fracture: Variational principles and multi-field FE implementations", International Journal for Numerical Methods in Engineering 83 (2010) 1273-1311. doi:10.1002/nme.2861
- (mota 2022 schwarz) A. Mota et al., "The Schwarz alternating method for transient solid dynamics", International Journal for Numerical Methods in Engineering (2022). doi:10.1002/nme.6982
- (noii 2019 globallocal) N. Noii et al., "An adaptive global-local approach for phase-field modeling of anisotropic brittle fracture", Computer Methods in Applied Mechanics and Engineering (2019). doi:10.1016/j.cma.2019.112744
- (paggi 2017 impinging) M. Paggi et al., "Revisiting the problem of a crack impinging on an interface: A modeling framework for the interaction between the phase field approach for brittle fracture and the interface cohesive zone model", Computer Methods in Applied Mechanics and Engineering (2017). doi:10.1016/j.cma.2017.04.004
- (rezwan 2025 intragranular) A. Rezwan, N. Aragon, D. de Oca Zapiain, H. Lim, "Coupled phase field damage and crystal plasticity analysis of intragranular fracture: The role of crystallographic orientation and voids", International Journal of Plasticity 191 (2025) 104372. doi:10.1016/j.ijplas.2025.104372
- (russell 2020 contraction) W. D. Russell et al., "In situ characterization of the effect of twin-microstructure interactions on {10-12} tension and {10-11} contraction twin nucleation, growth and damage in magnesium", Metals (2020). doi:10.3390/met10111403
- (ueki 2019 separation) S. Ueki et al., "Crystallographic characterisation of hydrogen-induced twin boundary separation in type 304 stainless steel using micro-tensile testing", ISIJ International (2019). doi:10.2355/isijinternational.ISIJINT-2018-608
- (vaughan 2024 mechanistic) M. Vaughan, H. Lim, B. Pham, R. Seede, A. Polonsky, K. Johnson et al., "The mechanistic origins of heterogeneous void growth during ductile failure", Acta Materialia 274 (2024) 119977. doi:10.1016/j.actamat.2024.119977
- (yaghoobi 2022 detwinning) M. Yaghoobi et al., "Deformation twinning and detwinning in extruded Mg-4Al: in-situ experiment and crystal plasticity simulation", International Journal of Plasticity (2022). doi:10.1016/j.ijplas.2022.103345
