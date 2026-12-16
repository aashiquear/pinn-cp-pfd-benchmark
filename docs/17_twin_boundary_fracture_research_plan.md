# 17. Research plan: twin boundaries (Study A) and twin-boundary fracture (Study B)

Started 2026-12-12. This document is the literature research and the capability survey on
which the author decided what is implemented in PINNACLE and which benchmarks are run here.
**State after the author's decisions of 2026-12-12 (§9):** the first part of Routes 1 and 3 is
implemented in PINNACLE (`feat/twin-boundary-fracture` at edad965: twin systems and twin
fraction in the constitutive law, hexagonal elasticity, per-family slip strengths; the
fracture energy as a field), and one case is checked, A3 with magnesium
(`docs/18_twin_material_point_check.md`). **State of 2026-12-13:** Route 3 is finished
(PINNACLE Phase 51: interface function, prescribed twin lamellae, cleavage tensor; case B1,
`docs/19_twin_boundary_fracture_check.md`) and the first part of Route 2 is built (Phase 52,
4d9df0f: twin order parameter with a transformation strain, solved with the displacement,
and its nucleation from the stress; cases A2 and A4, `docs/20_twin_phase_field_check.md`), and Route 3b is built without slip (Phase 55, cdc25f7: the twin field with damage; case B7a, `docs/21_twin_damage_check.md`), and the first step of Route 4 (Phase 56, 0158554: one-way sub-model; cases C1a and C1b, `docs/22_twin_submodel_check.md`; Phase 57, 3f48ba3: two-way iteration). **State of 2026-12-13, compute host:** every case above was rerun on the compute host with the same numbers; slip acts with the twin field (Phase 59, 44b5a40; cases A1 and B7b, `docs/24_twin_slip_check.md`); the global-local pipeline was run on the Al 2219 plate of Part II (`docs/23_global_local_plate_check.md`); the two reports named below are written. No campaign was run. §2 and §6
describe PINNACLE before that work.

Two studies are planned and reported separately:

- **Study A, twin boundaries:** nucleation, propagation and thickening of deformation twins
  inside grains of FCC and HCP metals. Report (verification stage, Part VI):
  `docs/reports/twin_boundary_pinnacle_benchmark_report.md`.
- **Study B, twin-boundary fracture:** damage, cracking and delamination at twin boundaries and at
  twin intersections. Report (verification stage, Part VII):
  `docs/reports/twin_fracture_pinnacle_benchmark_report.md`.

The framework side is developed on the PINNACLE branch `feat/twin-boundary-fracture` (opened
2026-12-12 at `master` 3aafe4f; it holds the framework-side note
`docs/research/twin_boundary_fracture_plan.md`). The capability survey of §2 was made at that
commit.

## 0. How the literature was searched, and what that supports

| item | value |
|---|---|
| tool | Undermind deep search (four searches, 2026-12-12), then targeted semantic searches for the application gaps |
| searches | twin nucleation and growth models (146 relevant papers ranked); twin-boundary fracture models (139); experimental benchmark data (242); multiscale and global-local coupling (140) |
| reading level | titles, abstracts and the index's summaries; for the works the index holds in full text, its full-text summary. **No paper was read in full by the author of this document** |
| bibliography | 91 entries added to `bib/references.bib`, all flagged in `bib/citation_keys.md`: DOI taken from the index, Crossref not queried (not reachable from the session), author lists beyond the first author not recorded |

Consequences, by PROJECT_GUIDELINES §4: every number quoted below from a paper has provenance
`reported_text` **as relayed by the index summary** and is not yet extracted from the primary
source. None may enter a deck before it is extracted and reconciled. Crystallographic values that
are stated without a citation (§3.1) are textbook values written from memory, provenance
`assumed` until extracted.

The author's starting position (2026-12-12), which this research tests: phase field is the first
choice for both studies; a cheaper model is taken if it fits PINNACLE's modular structure;
cohesive zones need the crack path in advance; a multi-scale route (small resolved domain inside
a coarse mechanics domain, or a multi-app as in MOOSE) is wanted; the benchmarks must rest on
published measurements and on a practical use.

## 1. Summary

1. **Twin models fall into three cost classes** (§3): (i) a twin volume fraction per twin system
   inside the crystal-plasticity law (pseudo-slip), which adds no field equation; (ii) regularized
   or discrete twin bands inside crystal-plasticity FE; (iii) a phase field for the twin, coupled
   to crystal plasticity, which resolves the boundary and needs elements of the order of the
   interface width. The literature found gives **no controlled cost and accuracy comparison**
   between the classes on one problem; that comparison is itself a result this study can produce.
2. **Phase field is the best supported choice when the boundary itself is the result** (shape,
   thickening, stress at the boundary, transmission across a grain boundary), which is the case
   for Study B. Validation is concentrated in HCP magnesium. For FCC, the found record is one
   aluminum model and one TWIP-steel conference paper; an FCC phase-field twin benchmark would
   reach tier 3 at most.
3. **The volume-fraction model is the computationally attractive alternative** for
   stress-strain response, twin fraction against strain and texture. It is the only class with
   direct single-crystal and polycrystal measurements for FCC alloys of practical interest
   (CrMnFeCoNi, CrCoNi, additively manufactured 316L), and the only one that fits all four
   PINNACLE routes without a structural limit.
4. **For fracture, interface-weakened phase-field damage is the route that fits PINNACLE**
   (§4): the fracture energy becomes a function of an interface indicator (twin order parameter,
   grain boundary), with the existing Lorentz (Wu) degradation giving a cohesive-like law without
   interface elements. PINNACLE has no interface element, no traction-separation law and no
   mechanical contact, so a discrete cohesive zone model is the most expensive option to add,
   and it needs the path in advance. The closest published model, crystal plasticity with
   twinning and fracture phase fields for Mg (hu 2026 microcrack), was found by title only and
   must be obtained before Study B is fixed.
5. **Direct measurements of twin-boundary fracture are scarce.** The clearest one found is the
   micro-tension of twinned 304 bicrystals with and without hydrogen (ueki 2019 separation).
   Most other "damage" evidence is a stress or dislocation concentration at a twin tip or
   intersection, not a measured crack. Study B will therefore be mostly tier 2 and tier 3.
6. **The multi-scale route is a global-local scheme, not FE2** (§5). FE2 and FE-FFT attach a
   cell to every integration point and return an average; they do not place a resolved twin or
   crack in space. Global-local coupling with a Schwarz iteration does, and has measured
   speedups for phase-field fracture (8 to 12 times, and 15 to 90 times in ductile cases). No
   paper found combines it with crystal plasticity and a twin phase field.
7. **Proposed order** (§9): volume-fraction twinning (Route 1), interface-weakened fracture
   (Route 3, on a prescribed twin first), twin phase field (Route 2), global-local pipeline
   (Route 4). Routes 1 and 3 are independent and can start together.

## 2. What PINNACLE has at `master` 3aafe4f

Surveyed in the source (`@register` declarations, `docs/user_guide.md` §1.1 and §1.2, ADR series
to 0067, `docs/roadmap.md`). `docs/roadmap.md` lists deformation twinning under "Beyond" (not
implemented).

| need | present | missing |
|---|---|---|
| lattices and slip | `crystal fcc`, `bcc`, `hcp` (c/a, basal, prismatic, pyramidal a and c+a) | twin systems of either lattice |
| crystal-plasticity laws | `dislocation_density_cp` (Kocks-Mecking, Taylor), `kalidindi`, backstress, Hall-Petch, GND; small and finite strain (F = Fe Fp, total Lagrangian, implicit update with consistent tangent); extra factors in the split exist for thermal strain (F = Fe Fp Ftheta Fa, ADR 0049) | twin volume fraction, twin shear in the velocity gradient, reorientation, twin-slip hardening |
| order-parameter kernels | `allen_cahn`, `ac_bulk`, `ac_interface`, `ac_interface_anisotropic`, multi-order-parameter energies (`grain_growth_energy`, `multiphase_free_energy`), `parsed_free_energy`, `sum_free_energy`, switching and barrier functions, nucleation (`nucleation_inserter`, `nucleation_penalty`, `langevin_noise`), implicit and explicit executioners, several GPUs | **any mechanical driving force on an order parameter**: no elastic-energy closure, no eigenstrain or transformation strain of a phase field, no stiffness that depends on an order parameter |
| phase-field damage | `pfd_fracture` (AT1, AT2; structural tensor in the gradient term: `isotropic`, `constant`, `slip_plane`), `pfd_driving_force` (elastic and plastic-work history), `pfd_degradation` (`quadratic`, `cubic`, `lorentz`, `parsed`), spectral split, staggered and monolithic CP-PFD coupling | **`Gc` is one scalar**: no field, function or dependence on another variable; no interface-specific strength |
| interfaces | `bc grain_boundary` on tagged side sets (2-D, small strain), `m_prime` slip transmission, per-grain orientations, Voronoi and bicrystal meshes and initial conditions, `bnds` aux kernel | grain-boundary or twin-boundary indicator usable by the damage kernels; cohesive elements; traction-separation laws; contact |
| multi-scale | mean-field homogenization (Taylor, Sachs, self-consistent), `restrict_mesh` (sub-mesh), `history_bridge` (mesh to points), `fixed_point_loop`, decomposed runs over ranks and GPUs, the `[./generator]` sub-block of `parametric_surrogate` (an executioner that owns another executioner) | sub-application, transfer between two meshes, global-local or FE2 loop, solution-adaptive refinement |
| routes | FE; PINN+FEM (`pinn_fem_hybrid`, `pinn_fem_hybrid_coupled_physics`); PINN (`cp_constitutive`, `pf_pinn`, `pf_pinn_stationary`, ...); surrogate (`parametric_surrogate`) | - |
| elements | Line2, Quad4, Tri3, Tet4, Hex8 (all linear) | quadratic elements (see §3.3, mesh demand of the twin phase field) |

Structural rules that carry over (ADR 0017, ADR 0037, user guide §1.1): a fully neural coupled
solve exists only for 1-D elasticity; path-dependent state stays on quadrature points; the pure
PINN route covers stationary phase-field states and the 0-D constitutive law. A transient twin
phase field coupled to crystal plasticity will therefore be FE and PINN+FEM only, and that is
reported as a structural limit, not as a missing benchmark.

## 3. Study A: twin nucleation and growth

### 3.1 Physics to represent

A deformation twin is a sheared and reoriented lamella. Three effects matter for the solver: the
twinning shear on a fixed system (unidirectional, unlike slip), the lattice reorientation inside
the twin (which changes the slip systems, the elastic stiffness in the sample frame and the
cleavage planes), and the boundary (coherent on the twin plane, energy of tens to about a hundred
mJ/m2, with a mobility).

| lattice | twin system | shear | note |
|---|---|---|---|
| FCC | {111}<11-2>, 12 systems | 1/sqrt(2) = 0.707 | low stacking-fault energy alloys: TWIP steel, 316L, CrCoNi, CrMnFeCoNi, CoCrMo, nanotwinned Cu |
| HCP | {10-12}<-1011> extension, 6 systems | (3 - (c/a)^2) / (sqrt(3) c/a); 0.129 for Mg at c/a = 1.624 | reorientation about 86 deg about <11-20>; Mg, Ti, Zr |
| HCP | {10-11}<10-1-2> contraction, 6 systems; double twin {10-11}-{10-12} | about 0.14 for Mg | the damage-relevant twin of Mg (§4.1) |
| HCP | {11-22}<11-2-3> compression | - | Ti, Zr |

Values of this table: `assumed` (textbook, from memory); to be extracted before use.

### 3.2 Model classes

| class | representative works | what it adds to the solver | resolves | does not resolve |
|---|---|---|---|---|
| **V. Volume fraction (pseudo-slip)** | (kalidindi 1998 twinning), (wang 2013 detwinning), compared in (cheng 2022 comparison) | per twin system a fraction f in the state of the material point; shear rate f_dot gamma_tw (s x n) in the plastic velocity gradient; reorientation by a predominant-twin rule or a parent-twin composite; no new field | stress-strain, twin fraction, texture, detwinning under load reversal | lamella shape, spacing, boundary stress, the boundary as a crack site |
| **B. Bands and discrete twins in CPFE** | (cheng 2015 nucleation), (cheng 2017 discrete), (qiao 2016 propagation), (ardeljan 2015 explicit), (ardeljan 2018 double), (jin 2019 embedded), (cheng 2021 localization) | nonlocal nucleation criterion, stress relaxation, explicit lamella remeshing, embedded weak discontinuity or a global twin-force vector | band localization, transmission across a boundary, stress reversal at the band | boundary energy and mobility; each scheme is a specialized algorithm |
| **G. Twin variable with regularization** | (grilli 2020 thickness) | twin variable driven by resolved shear stress with power-law kinetics and a nonlocal interaction length; no gradient energy | twin spacing and arrested thickening; calibrated on in-situ EBSD of alpha-uranium | no calibrated interface width; detwinning excluded |
| **P. Phase field coupled to crystal plasticity** | (clayton 2011 twinning), (heo 2011 twinning), (kondo 2014 detwinning), (liu 2018 integrated), (liu 2021 kinetics), (liu 2022 interaction), (rezaeehajidehi 2022 displacive), (sadowski 2024 computational), (ma 2020 splitting), (mo 2022 dual), (hu 2021 spectral), (zhao 2020 microelasticity) | one order parameter per twin variant (or per conjugate pair); free energy = double well or double obstacle + gradient energy (anisotropic) + elastic energy with the twinning shear as transformation strain and the stiffness of the reoriented crystal; Allen-Cahn relaxation; nucleation at grain boundaries (stochastic or by criterion) | nucleation site, propagation, thickening, twin-twin and twin-grain-boundary interaction, boundary stress | nothing of the above, at the price of the mesh |

Equations of class P in the notation PINNACLE already uses for an Allen-Cahn field eta in [0, 1]
(restated, not copied):

- kinematics, finite strain: F = Fe Ftw(eta) Fp with Ftw = I + phi(eta) gamma_tw s x n, phi an
  interpolation function with phi(0) = 0, phi(1) = 1; small strain: eps_tw = phi(eta) gamma_tw
  sym(s x n);
- energy: Psi = W g(eta) + kappa/2 grad eta . A grad eta + psi_el(Fe, eta), with the stiffness
  rotated between parent and twin by phi(eta);
- evolution: eta_dot = -L dPsi/d eta; the mechanical part of the driving force is
  tau_tw gamma_tw phi'(eta) plus the stiffness term, tau_tw the resolved shear stress on the twin
  system;
- slip: the slip systems and the dislocation densities of a point are those of the parent for
  eta = 0 and of the reoriented crystal for eta = 1.

(sadowski 2024 computational) gives for the double-obstacle form, with interface energy Gamma
and length l: barrier 4 Gamma/(pi l), gradient coefficient 4 Gamma l/pi, interface width pi l.
(liu 2021 kinetics) ties the mobility to measured twinning rates and the width to measured
interface energies. (ma 2020 splitting) compares monolithic, alternating and operator-split
solution of the coupled problem, which maps on PINNACLE's `monolithic` and `staggered`
executioners.

### 3.3 Cost

The only mesh study found is (sadowski 2024 computational): 2-D, four HCP grains, l = 10 nm,
70 x 70 to 400 x 400 elements (43 to 7.5 nm). Linear quadrilaterals reproduce the sequence of
twin events only on the two finest meshes; quadratic elements do so on intermediate meshes.
PINNACLE has linear elements only. With a physical interface width (nanometers) a grain of
10 um is out of reach in 3-D; every polycrystal application of class P therefore widens the
interface numerically and rescales barrier and gradient coefficient to keep the interface
energy, as PINNACLE's Part IV and Part V decks already do for solid-liquid and grain-boundary
interfaces. Class V costs one crystal-plasticity update with more systems.

No paper found reports class P against class V on one problem with wall time. (cheng 2022
comparison) compares three crystal-plasticity twin models for Mg; its outcome was not read.

### 3.4 Recommendation for Study A

Implement class V first and class P second, sharing one description of the twin systems
(§6, T1), so that both are available to any deck and the comparison of §3.3 can be made on the
same single crystal. Class G is a cheaper variant of class P that needs no elasticity coupling of
the order parameter; it is kept as a fallback if the mesh demand of class P is not met. Class B
is not proposed: each scheme is an algorithm of its own inside the element loop and none
composes with the existing kernels.

## 4. Study B: fracture, damage and delamination at twin boundaries

### 4.1 Mechanisms a model should reproduce

"Twin-boundary fracture" is several mechanisms, which the literature keeps apart:

| mechanism | material | evidence found |
|---|---|---|
| void and crack at {10-11} contraction and double twins; basal slip localizes inside the twin, traction gradient across the twin-parent boundary | Mg alloys | explicit-twin simulation (ardeljan 2018 double); in-situ observation (russell 2020 contraction); oligocrystals (vasilev 2021 oligocrystalline) |
| crack where an incident twin meets a barrier twin, then a staircase path along twin interfaces | alpha-uranium model compared with a TWIP-steel pattern | (grilli 2021 boundaries) |
| twin tips load a grain boundary, which cracks (the twin boundary does not) | alpha-uranium | (grilli 2021 cohesive) |
| stress and dislocation concentration at twin tips and twin intersections | Zircaloy-2, Ti | HR-EBSD and FIB-DIC, measured after unloading, no crack measured: (abdolvand 2016 tips), (basu 2017 local), (guo 2017 growth) |
| fatigue crack initiation on slip planes parallel to coherent annealing twin boundaries, driven by elastic anisotropy and the 60 deg twist | Ni-base disk alloys | (stein 2014 initiation), (zhang 2021 nucleation), (zhang 2023 coherent) |
| separation of a twin boundary under hydrogen | 304 stainless steel bicrystal | (ueki 2019 separation) |
| twins as a toughening mechanism (bridging, hardening) | CrCoNi and CrMnFeCoNi at 77 K and 20 K, nanotwinned Cu | (gludovatz 2016 cryogenic), (liu 2022 kelvin), (singh 2011 nanotwinned), (shute 2011 detwinning) |

The last row matters for the model form: a twin boundary is not a weak plane in general. A model
that only lowers the toughness at every twin boundary will be wrong for the cryogenic alloys.
The interface property has to be an input per interface type.

(liu 2022 interaction) adds that slip can relax the stress at a twin intersection, so a fracture
driving force built on twin geometry alone misses the competition with plastic relaxation; the
plastic-work term of PINNACLE's `pfd_driving_force` is the existing hook for that.

### 4.2 Model classes

| class | representative works | fit to PINNACLE | remark |
|---|---|---|---|
| **F1. Two phase fields, twin and crack** | (clayton 2015 shear), (clayton 2016 coupled), (amirian 2022 thermodynamically), (hu 2026 microcrack) | twin field of §3 class P plus the existing damage kernels; needs the coupling terms | the first three have no slip; in simple shear the mechanism that localizes is set by the ratio of twin-boundary to fracture surface energy (clayton 2015 shear). (hu 2026 microcrack) includes crystal plasticity; not read |
| **F2. Interface-weakened fracture energy** | (chen 2019 deflection), (salvini 2023 misorientation), (riad 2021 unified), (nguyen 2017 polycrystalline), (hansendorr 2019 interface) | `Gc` (and strength) as a function of an interface indicator; small revision of `pfd_fracture` | (salvini 2023 misorientation) validates a misorientation-dependent critical energy release rate against void statistics in 316H. (hansendorr 2019 interface): when the weak band is as wide as the damage length the apparent toughness differs from the assigned one and must be calibrated numerically |
| **F3. Bulk phase field plus cohesive interface** | (paggi 2017 impinging), (rezaei 2021 direction) | needs interface elements: not present | deflection against penetration depends on the toughness ratio and on the cohesive process-zone size against the damage length |
| **F4. Cohesive elements with a twin model** | (grilli 2021 boundaries), (grilli 2021 cohesive), (lai 2023 bicrystals) | needs interface elements and mesh splitting: not present | (grilli 2021 boundaries): twin-interface strength about 250 MPa against 650 MPa in the bulk, cohesive energy 162.5 J/m2, fitted to give the staircase path, not measured independently |
| **F5. Diffuse grain-boundary damage zone** | (elhabyb 2026 diffuse) | a damage law in a finite-thickness boundary band; material-level | mesh-objective mixed-mode bicrystal results; Ni-base superalloy |
| **F6. Crack as a discontinuity (XFEM)** | (zhang 2023 coherent) | not present | short cracks near coherent twins in reconstructed microstructures |

No paper found compares cohesive, phase-field and continuum damage on one twinned microstructure
at equal mesh and cost.

### 4.3 Recommendation for Study B

F2 with the Lorentz degradation that PINNACLE already has (the phase-field form of a cohesive
law, (wu 2018 insensitive)): the interface gets its own fracture energy **and** strength, the
path is not prescribed, bulk and interface cracking compete, and no interface element is needed.
The interface indicator comes from whatever describes the interface in the deck: a twin order
parameter (4 eta (1 - eta), class P), a prescribed lamella (an initial condition), or a
grain-boundary indicator of a polycrystal. That makes Study B independent of Study A's twin
model: it can start on a prescribed twin and later take the evolving one. F1 follows from F2 once
class P exists. F3 and F4 (the cohesive zone model the author named as the alternative) are the
most expensive to add to PINNACLE and carry the limitation the author stated; they are proposed
only as a later comparison case (§9, Route 5).

The cleavage anisotropy needs one more piece: inside a twin the structural tensor of
`pfd_fracture` (`slip_plane`) must be built from the reoriented lattice.

## 5. Multi-scale pipeline

| scheme | exchange | evidence | fit to the author's aim |
|---|---|---|---|
| FE2, FE-FFT | deformation history to a periodic cell at each integration point; average stress and tangent back | (gierden 2022 fefft), (han 2020 spectral), (hutter 2026 bridging) | the fine scale is a cell per point, not a twin or crack placed in space; fails when softening localizes |
| **global-local with Schwarz iteration** | displacement or Robin data on the boundary of a fine patch; traction or stiffness back; patch grows by an indicator (predictor-corrector) | (noii 2019 globallocal): up to 12 times faster than the resolved model; (aldakheel 2021 multilevel): nested plasticity and fracture patches, about 15 to 90 times in its examples; (gerasimov 2018 nonintrusive): non-intrusive variant about 4 times **slower**, and displacement mismatch alone understates the coupling error; (mota 2022 schwarz): different meshes, elements and time integrators per subdomain | this is the coarse mechanics domain with a resolved sub-grain patch |
| dual mesh | elasticity on a coarse mesh, phase field on a fine mesh of the same domain | (goswami 2019 dual), (cheng 2020 wavelet) | cheaper to build than a patch; no separate fine physics |
| on-demand microdomains | homogenized background, damage domains activated by a criterion | (ammendolea 2025 twoscale) | the adaptive switch |
| neural local solver | FE outside, neural operator in the patch, overlapping Schwarz | (yin 2022 interfacing), (wang 2025 marching): 1 to 2 % subdomain error in elastic and hyperelastic tests, patch placed by hand, gain only after the training is amortized | the PINN+FEM form of the patch |
| neural constitutive surrogate | recurrent neural operator in place of the cell | (liu 2023 internal) (Mg with tensile twinning as pseudo-slip), (hollenweger 2026 operator) | the surrogate route for class V |
| multi-app | separately built applications exchanging fields through transfers, fixed-point iteration between them | (permann 2020 moose) | the software form of the above |

Recommended form for PINNACLE: a global-local executioner that owns two executioners, in the way
`parametric_surrogate` owns its `[./generator]`, plus transfer components. Steps: (M1) one-way
sub-model, coarse displacement as boundary condition of the patch, compared with a fully
resolved run; (M2) two-way alternating iteration with convergence on displacement mismatch
**and** force imbalance; (M3) activation and growth of the patch by an indicator (twin driving
force, damage, plastic localization); (M4) the patch solved on the PINN+FEM route or replaced by
a trained operator. The gap in the literature (no global-local demonstration with crystal
plasticity and a twin phase field, with a measured speedup) is the contribution of this part.

## 6. What has to be implemented in PINNACLE

Rule of PINNACLE: reuse first, revise second, new general component third; no block that only one
deck can use. "Used by" names other decks that gain from the piece.

| id | piece | kind | detail | used by |
|---|---|---|---|---|
| T1 | twin systems of `crystal fcc` and `crystal hcp` | revise | twin families beside the slip families: plane, direction, shear (from c/a for HCP), reorientation operator | every piece below |
| T2 | twin volume fraction in the crystal-plasticity laws (class V) | revise `kalidindi` and `dislocation_density_cp` | fraction per system as state, unidirectional kinetics, twin shear in the velocity gradient, saturation of the summed fraction, twin-slip latent hardening, predominant-twin reorientation; optional detwinning. Off by default (goldens unchanged) | any FCC or HCP deck; `cp_constitutive` (PINN, 0-D); `parametric_surrogate` |
| T3 | elastic energy and transformation strain of an order parameter | new closure and material in the phase-field family | transformation strain phi(eta) eps* per order parameter, stiffness interpolated between variants, elastic driving force for `ac_bulk` through `sum_free_energy`; the mechanics kernel subtracts the transformation strain | twins; martensite and precipitate decks; solid-state transformations of the additive chain |
| T4 | order parameter in the crystal-plasticity kinematics (class P) | revise `stress_divergence_cp` and the action `cp_phasefield_field` | F = Fe Ftw(eta) Fp, in the way the thermal factor entered (ADR 0049); orientation and slip systems taken from the variant; resolved shear stress on twin systems as an aux field | class P and class G |
| T5 | twin nucleation | reuse and revise | `nucleation_inserter` with a mechanical criterion (resolved shear stress on the twin system, optional stochastic threshold at a grain boundary) | any stress-driven nucleation |
| T6 | twin-lamella initial condition and twin postprocessors | new `ic`, new `postprocessor` | lamella by plane, thickness and variant inside a grain; twin area or volume fraction, lamella thickness, boundary position and velocity | Studies A and B; verification of T3 |
| F1 | fracture energy and strength as fields | revise `pfd_fracture`, `pfd_degradation` | `Gc`, and the strength of the Lorentz form, from a function or a coupled variable; default the scalar | heterogeneous toughness of any deck (grain boundaries, layers, powder, weld) |
| F2 | interface indicator | new `auxkernel` (beside `bnds`) | from order parameters (twin, grain) or from element grain ids, with a width; feeds F1 | grain-boundary damage of the existing polycrystal decks |
| F3 | cleavage tensor of the reoriented lattice | revise `build_slip_plane_anisotropy_tensor` | structural tensor from the variant orientation | class P with damage |
| F4 | twin-damage coupling strategy | revise `cp_pfd_strategy` | staggered order twin, mechanics, damage; damage degrades the twin driving force | Study B with an evolving twin |
| M1-M4 | global-local executioner and transfers | new executioner and transfer components | §5 | every costly local feature: cracks of Parts II and III, melt pool of Part V |
| Q | quadratic elements (Quad8/9, Hex20/27) | new | only if the linear elements fail the mesh study of class P (§3.3) | all FE decks |
| C | interface elements and traction-separation law | new | only for Route 5 | delamination, contact |

Each piece ships with its tests, its `params()` documentation, the regenerated syntax pages and
schema, an example deck, an ADR where it decides something (kinematic split of T4, field `Gc` of
F1, executioner of M), and a user-guide entry, as PINNACLE's rules require.

Routes of PINNACLE each piece reaches:

| piece | FE | PINN+FEM | PINN | surrogate |
|---|---|---|---|---|
| T2 class V | yes | yes (existing CP hybrid modes) | 0-D constitutive law only | yes: stress and twin fraction against orientation, temperature, rate |
| T3-T5 class P | yes | yes (warm start, predictor-corrector); to be measured | stationary states only (profile, energy); transient coupled case structurally absent (ADR 0017, ADR 0037) | reduced targets (twin fraction, lamella thickness against load and orientation) |
| F1-F4 | yes | yes (`cp_pfd` mode) | structurally absent for the coupled case | initiation load and crack-path class against interface toughness ratio and misorientation |
| M | yes | M4 | - | M4 with a trained operator |

## 7. Benchmark problems of Study A

Tier: PROJECT_GUIDELINES §5. "Class" is the model class of §3.2 the case needs.

| id | case | class | target | tier |
|---|---|---|---|---|
| A1 | planar twin boundary at rest: profile, energy, width; anisotropic boundary energy | P | closed form | 2 |
| A2 | planar twin boundary under constant resolved shear stress: steady velocity = mobility x driving force; threshold stress | P | closed form | 2 |
| A3 | one twin system at a material point: stress-strain with the twin plateau, fraction against strain, reorientation at saturation, detwinning on reversal | V | closed form for single system; (kalidindi 1998 twinning), (wang 2013 detwinning) | 2, 3 |
| A4 | twin lamella from a seed in a single crystal: lens shape, tip stress, thickening. Simple shear in (clayton 2011 twinning); uniaxial compression of a periodic cube with a nucleus inserted at a resolved stress of 17 MPa in (liu 2018 integrated) (read in full 2026-12-15; case A4c, `docs/40`) | P | (clayton 2011 twinning), (liu 2018 integrated), (rezaeehajidehi 2022 displacive) | 3 |
| A5 | Mg single crystal oriented for extension twinning: micro- and macropillar stress-strain, twinning stress | V, P | (prasad 2014 micropillar), (liu 2017 micropillars) | 4 |
| A6 | CrMnFeCoNi single crystals, 77 K and room temperature, defined orientations; polycrystal twin onset (reported 7.4 % true strain at 77 K, 25 % at room temperature; twinning stress 235 +/- 10 MPa) and CrCoNi (260 +/- 30 MPa) | V | (kawamura 2021 single), (laplanche 2016 critical), (laplanche 2017 superior), (slone 2018 nanoscale) | 4 |
| A7 | extruded Mg-4Al polycrystal, compression and unloading: stress-strain, twin area fraction against strain, variant statistics, detwinning | V | (yaghoobi 2022 detwinning) | 4 |
| A8 | AZ31B cyclic compression-tension: twinning and detwinning (calibrated resolved stresses 46.5 and 23 MPa in that work) | V | (zhang 2019 az31b), (louca 2021 annihilation) | 4 |
| A9 | stress around one twin in its parent grain: reversal of the resolved shear stress beside the twin (AZ31, 0.5 um resolution); stress fields around growing twins in Ti | P | (kumar 2018 partitioning), (mccabe 2021 local), (aydiner 2009 stress) | 4 |
| A10 | transmission of a twin across the grain boundary of a bicrystal in simple shear (in (liu 2018 integrated) the twin starts from a nucleus inserted in the upper grain, not at the boundary; nucleation at grain boundaries by a random threshold is in its polycrystal example only; read in full 2026-12-15); 3-D twin shapes and order of appearance in one Mg-4Al grain | P | (liu 2018 integrated), (sadowski 2024 computational); (lee 2025 threedimensional) | 3; 4 (morphology) |
| A11 | additively manufactured 316L: orientation-dependent tension with twinning | V | (pham 2017 316l), (wang 2019 orientation) | 4 |
| A12 | class V against class P on A5: same crystal, same load, stress-strain, twin fraction, wall time | V, P | own comparison | 2 |

A6 and A11 are the FCC cases with a practical use; A7 to A9 are the best measured cases overall.
A11 connects to the 316L track of Part V (grain structure from the process chain as the input
microstructure). Zirconium (abdolvand 2020 early), (abdolvand 2016 reorientation) and Ti-4Al
(nervo 2016 tomography) data exist as further HCP cases.

## 8. Benchmark problems of Study B

| id | case | needs | target | tier |
|---|---|---|---|---|
| B1 | crack meeting an inclined weak interface: deflection against penetration over the toughness ratio and the angle | F1, F2 | linear elastic fracture mechanics criterion; (paggi 2017 impinging), (chen 2019 deflection) | 2, 3 |
| B2 | apparent toughness of a weak band against its width over the damage length | F1, F2 | (hansendorr 2019 interface) | 3 |
| B3 | single crystal in simple shear: twin or crack, by the ratio of twin-boundary to surface energy | T3, F4 | (clayton 2015 shear) | 3 |
| B4 | incident twin on a barrier twin: crack nucleation and staircase path; interface strength as the parameter | twin (prescribed or class P), F1, F2 | (grilli 2021 boundaries) | 3 |
| B5 | twinned 304 bicrystal in micro-tension: uncharged (deforms across the boundary, necks) against hydrogen-charged (separates at the boundary); hydrogen enters as a reduced interface energy, not as a transport model | prescribed annealing twin, F1 to F3 | (ueki 2019 separation) | 4 |
| B6 | Mg grain with a contraction or double twin: location of the first damage at the twin-parent boundary | T2 or prescribed twin, F1 to F3 | (ardeljan 2018 double) (simulation); (russell 2020 contraction), (vasilev 2021 oligocrystalline) (observation) | 3; 4 (location only) |
| B7 | Mg with crystal plasticity, twin and crack phase fields | T3 to T5, F1 to F4 | (hu 2026 microcrack), read 2026-12-13 | 3 |
| B8 | annealing twin in a Ni-base alloy under monotonic load: stress and slip localization parallel to the boundary, effect of elastic anisotropy and of the twist | prescribed twin; no fracture piece for the stress part | (zhang 2021 nucleation), (zhang 2023 coherent), (stein 2014 initiation) | 3 |
| B9 | 316H notch: void sites against grain-boundary misorientation | F1, F2 with a misorientation law | (salvini 2023 misorientation) | 3, 4 |
| B10 | interface-weakened phase field against the cohesive element on B1 and B4 (cost and path) | Route 5 | own comparison | 2 |

Not reachable as posed: fatigue crack initiation and growth (B8 under cycles, nanotwinned Cu,
Ti-6Al-4V dwell fatigue (lavogiez 2020 dwell), commercially pure Ti (bosh 2019 cpti)) needs a
cyclic damage law, which PINNACLE does not have; the fracture toughness of CrCoNi at 20 K
(liu 2022 kelvin) and of nanotwinned Cu (singh 2011 nanotwinned) is a specimen-scale quantity
with nanometer twins. These are the applications that motivate the work, not first benchmarks.

By the project rule, every run of Study B ships an image of the damage field at initiation and
at the end and an animation (or the damage history table).

## 9. Practical use, and the routes proposed

Where the two studies have a use, with the evidence found:

| field | role of twins | cases |
|---|---|---|
| additive manufacturing | twinning gives LPBF 316L its hardening and ductility; annealing twins of heat-treated Ni alloys are fatigue initiation sites | A11, B8; microstructure input from Part V |
| cryogenic and hydrogen service (LNG, liquid hydrogen, space) | nanotwinning gives CrCoNi-type alloys their toughness at 77 K and 20 K; hydrogen separates twin boundaries in austenitic steel | A6, B5 |
| biomedical and lightweight | Mg alloys (AZ31, WE43) deform by twinning and fail at contraction twins; commercially pure Ti and Ti-6Al-4V twin under fatigue | A5, A7 to A9, B6 |
| nuclear | Zr alloys twin; stress concentrations at twin tips measured | further HCP cases of §7 |

Gap, stated by the search itself: little or no benchmark-grade data was found for twins in
additively manufactured CoCrMo, Ti-6Al-4V or alloy 718, for hydrided or irradiated Zr cladding
fracture, and no twin-boundary fatigue or toughness data set with a resolved geometry.

Routes. Effort is relative (S, M, L), judged from §2 and §6, not measured.

| route | content | pieces | benchmarks | effort | routes of PINNACLE |
|---|---|---|---|---|---|
| **1. Twinning in the constitutive law** | class V for FCC and HCP | T1, T2 | A3, A5 to A8, A11 | S to M | all four |
| **2. Twin phase field** | class P on the existing Allen-Cahn kernels | T1, T3 to T6 (Q if needed) | A1, A2, A4, A9, A10, A12 | M to L | FE, PINN+FEM; PINN for A1 |
| **3. Interface-weakened phase-field fracture** | field `Gc` and strength, interface indicator, on a prescribed twin first | F1 to F3, T6 | B1, B2, B4 to B6, B8, B9 | S to M | FE, PINN+FEM, surrogate |
| **3b. Coupled twin and fracture** | Route 2 with Route 3 | F4 | B3, B7 | S after 2 and 3 | FE, PINN+FEM |
| **4. Global-local pipeline** | resolved patch in a coarse mechanics domain | M1 to M4 | A10 and B4 as patch in a polycrystal, against the resolved run | L | FE; PINN+FEM in M4 |
| **5. Cohesive elements** | interface element and traction-separation law, for comparison | C | B10 | L | FE |

Proposed order: Routes 1 and 3 first (independent of each other, each gives a report with
tier 4 cases: A6, A7, B5), then Route 2, then 3b, then Route 4 on the cases that proved too
costly. Route 5 only if the comparison B10 is wanted.

Decisions of the author (2026-12-12):

1. Routes 1 and 3 together first, then Route 2, Route 3b and Route 4; Route 5 once all of
   these are done.
2. Magnesium for the first case, as the best measured; the materials the other cases need for
   those cases.
3. The global-local pipeline is verified first on Part II (the Al 2219 plate), which is
   documented extensively.
4. Four papers were provided. Three are the ones asked for: (liu 2018 integrated),
   (kawamura 2021 single), (yaghoobi 2022 detwinning). The fourth file is a different paper
   (Hu, Li, Yue, Mannan, microcrack initiation in pure Sn under electro-vibration loading,
   Materialia 48 (2026) 102804), not (hu 2026 microcrack); case B7 stays "once read".
   (yaghoobi 2022 detwinning) is read in full and its tables are in
   `data/extracted/mg4al_yaghoobi2022_tables.csv`; the other two are held and not yet extracted.

Additions of 2026-12-13:

5. The author provided the right paper for case B7: Hu, Xu, Xiong, Yu, Kang, J. Mech. Phys.
   Solids 217 (2026) 106823, (hu 2026 microcrack), and the accepted manuscript of
   (yaghoobi 2022 detwinning). The first is read (model equations and Table 1); a small-strain
   model with a twin order parameter per variant, twin strain f(η) γ_tw S with
   f = 3η² − 2η³, and a fracture energy reduced at grain boundaries by a diffuse multiplier.
   Its authors state that the comparison with experiments is qualitative, so case B7 is a
   model-to-model case (tier 3 at most).
6. The author downloaded the data set of case A7 (extruded Mg-4Al, SEM-DIC experiment and
   PRISMS-Plasticity inputs). It is in the author's Google Drive (62 files, 16.7 GB) and on the
   author's desktop; the inventory is `data/reference/mg4al_yaghoobi2022_dataset_inventory.md`.
   The data files are not in this repository.
7. Order confirmed: Route 3 finished first, then Routes 2, 3b and 4 in sequence.
8. Built since: Route 3 complete (`docs/19`); of Route 2 the component T3 and the lamella
   initial condition of T6, and T5 (nucleation from the stress, Phase 54) (`docs/20`). Open
   in Route 2: T4 (slip and finite strain with the twin), the twin postprocessors. Then
   Routes 3b and 4.
9. Limit found with T5 (`docs/20` §4): a resolved twin nucleus is as thick as two numerical
   boundary widths, so a nucleation threshold has to be scaled to the mesh. Where the
   twinning stress itself matters (cases A5 to A8), the twin fraction of the constitutive
   law (Route 1) is the model; the resolved field serves the growth and the boundaries of
   twins that exist (cases A4, A9, B6, B7).

The questions as they were asked:

1. Which routes, and in which order.
2. Material focus of the first cases: Mg (best measured), CrMnFeCoNi and CrCoNi (FCC,
   cryogenic), or 316L (link to Part V).
3. Whether the global-local pipeline (Route 4) is developed on the twin and fracture cases or
   first on an existing case of Parts II and III, where a resolved reference already exists.
4. Whether papers not held in full text (first of all (hu 2026 microcrack), (liu 2018
   integrated), (yaghoobi 2022 detwinning), (kawamura 2021 single)) can be provided, since
   the values of §7 and §8 have to be extracted from them before any deck is written.

10. Route 3b built without slip (PINNACLE Phase 55; `docs/21`): damage is a row of the same
    solve as the displacement and the twin field, with a lower fracture energy on the twin
    boundary. Case B7a (the first step toward B7) breaks where the thickening lamella
    reaches a fixed face. Found with its control: on 1 µm elements a part of the damage on
    an inclined twin boundary is a mesh effect, so cases B6 and B7 need six or more
    elements per boundary half-width. Case B7 itself stays open until slip acts with the
    twin field (T4). Next: Route 4.

11. Route 4, item M1 built (PINNACLE Phase 56; `docs/22`): a one-way sub-model as two
    decks, the coarse run stores its displacement and a fine patch follows it on its
    faces. It was built from existing parts (the stored field series of the process chain,
    a Dirichlet condition with a value per node) and not as the executioner proposed in
    §5; that executioner comes with the two-way iteration M2, where there is a loop to
    own. Case C1a: the middle of the B7a plate at six elements per boundary half-width
    agrees with the fine whole plate to 4.7 % in damage (coarse run 36 %) at a sixth of
    the cost. Not yet done: the verification on the Al 2219 plate of Part II (decision 3
    of §9), which needs the compute host.

12. Route 4, item M2 built (PINNACLE Phase 57; `docs/22` §6): the two-way iteration as an
    alternating Schwarz method with displacement exchanged in an overlap, over whole
    histories. It departs from §5 in one point: no traction or stiffness is passed back,
    so the meshes need not match on an interface. Case C1b: on the lamella plate it
    converges in two passes and changes the patch by half a percent of damage, because
    the coarse run already has the stiffness of the patch region; on a plate whose hole
    the coarse mesh barely resolves (PINNACLE example) it takes the patch from 7.6 % to
    0.5 %. Open in Route 4: the verification on the Al 2219 plate, M3 (a patch that is
    switched on and grows), M4 (a neural patch).

13. Route 4, item M3 built (PINNACLE Phase 58; `docs/22` §7): the patch is cut out of a
    fine mesh of the whole body where a stored field of the coarse run passes a threshold,
    and grows by union from pass to pass (predictor: the first coarse run). It departs
    from §5 in two points: the patch is not switched on at a time within the history (a
    pass is a whole history), and several indicated zones give one box. On the lamella
    plate of C1a the box is the whole plate, so no case was run there; the framework's
    plate with a hole gives 0.6 % against the fine plate with 21 % of its nodes.
    Item M4, first half: a patch on the PINN+FEM route runs inside the iteration and
    gives the Newton patch (a PINNACLE test); a trained operator as the patch is open.
    The verification on the Al 2219 plate is prepared and not run (`docs/23`,
    `docs/workflow_global_local_plate.md`): it needs the compute host.

14. Slip with the twin field built at small strain (PINNACLE Phase 59, ADR 0077; `docs/24`):
    the block solve of displacement, twin order parameter and damage takes a plastic
    strain by slip on the systems of the parent and of the twin lattice (the parent's
    systems turned by the half turn about the twin plane), weighted by h(η). It is item T4
    of §6 in another form than proposed there: not `F = Fe Ftw Fp` in
    `stress_divergence_cp`, but a plastic strain in the small-strain row that already
    holds the twin field, because that row is where the order parameter is solved.
    Case B7b (the plate of B7a with the Mg-4Al slip set of (yaghoobi 2022 detwinning)):
    the corner where the lamella is blocked reaches a damage of 0.84 instead of breaking
    at 2.6 % strain. Case A1 was added on the way (boundary at rest: profile, width and
    energy against the closed form). Open in Route 2 after this: the finite-strain form,
    an orientation per element for the twin and slip materials (needed for case B7 as
    posed, a polycrystal), the network routes.

15. Route 4 verified on the Al 2219 plate (`docs/23`, the author's decision 3), on the
    compute host: the one-way patch is within 3 to 4 % of the fine plate until the coarse
    plate localizes and then breaks with it; the two-way iteration does not converge in
    six passes and recovers little. A patch that holds only part of the failing zone does
    not correct a fracture strain (`docs/23` §4; report of Study B, section 7). For
    Route 4 this means: a patch in a later case has to hold the whole zone that fails,
    or the feedback has to carry forces.

16. The two reports are written at the verification stage (tier 2 throughout):
    `docs/reports/twin_boundary_pinnacle_benchmark_report.md` (Part VI) and
    `docs/reports/twin_fracture_pinnacle_benchmark_report.md` (Part VII). Their sections
    "not obtained" list the cases of §7 and §8 that are open; each of the measured ones is
    a campaign and waits for the author's decision.

17. Case B2 run for a crack at rest (`docs/26`; report of Study B, section 3.5): the
    apparent fracture energy of a weak band against its width, against a closed form for
    a sharp band (0.003 %) and a finite-volume solution for the smooth one (0.10 %). The
    band of cases B1 and B7 (width l0, multiplier 0.25) acts as 0.48 of the bulk value.
    Tier 2; the tier 3 comparison with (hansendorr 2019 interface) is open; the
    propagating crack is item 25. (The value on the mesh of the plates was first written
    as 0.50; evaluated with the linear elements of the run it is 0.53, `docs/26` §3.)

18. Route 4, item M5 (added after item 15: a patch has to be placed, and the failure path
    is not known before the run): the resolution is switched on during the run where an
    indicator of the coarse run marks it (PINNACLE Phase 60, ADR 0078: conforming 1:3
    refinement of marked elements, transfer of the state, executioner
    `dynamic_refinement`). Verified on a J2 plate in PINNACLE (the refined run joins the
    mesh divided before the run within 1.2 %) and run on the Al 2219 plate (`docs/25`;
    report of Study B, section 8). On that plate every locally refined run fails earlier
    than the coarse plate (15.3 to 15.9 % against 16.17 %; all elements divided 17.27 %,
    h80 17.50 %), because the coarse polycrystal is stiffer than the fine one and the
    fine zone takes more of the elongation; a control on the final mesh from the first
    step shows that the change of the mesh during the run adds 0.15 % strain only. On
    the same plate with J2 plasticity (one material) the mesh of two resolutions is
    sound (control 15.31 % against 15.23 % with all elements divided, coarse 17.34 %),
    and the run refined on the way reaches 15.47 % when its zone is kept three rings
    ahead of the damage (16.09 % with one ring). For Route 4 this means: any local
    scheme needs a starting mesh whose response away from the failing zone is
    converged, and a zone that leads the feature it resolves. Open at that point: the
    scheme on the block solve of the twin field (`pf_fem_transient`; done, item 19), on
    the h40 plate (item 24), with an indicator of the bulk error (not done).

19. Route 4, item M5 on the twin field (PINNACLE Phase 61, ADR 0079: the state of the
    kernels at the quadrature points is part of the run state of `pf_fem_transient`, and
    `dynamic_refinement` owns that solve; `docs/27`; report of Study B, section 8.9).
    Cases C1c (the plate of B7a) and C1d (the plate of B7b, with slip): the run that
    divides its elements where the twin order parameter varies follows the plate with
    every element divided to 4 to 6 % in damage (the 1 µm mesh: 27 to 35 %) and 0.5 % in
    stress, with 47 % of its elements and a third of its time, without a region chosen
    before the run. Found with C1d: the damage of 0.84 at the blocked corner of case B7b
    is a mesh effect; on 1/3 µm the corner reaches 0.30 at the same strain.

20. An orientation per element for the twin field and the slip (PINNACLE Phase 62,
    ADR 0080: `transformation_strain orientation_field = true`, `crystal_slip` follows
    it, a nucleus on the twin plane of its grain; `docs/28`; report of Study B, section
    5.5). Case B7c, the third step toward case B7: three grains in layers, each with a
    seeded lamella on its own twin plane, slip and damage, twin and grain boundaries
    equally weak. Each grain twins on its plane (within 0.6°) and slips on its systems;
    the stress is set by basal slip of the tilted grains (154 MPa); the damage follows
    the twin boundaries and not the grain boundaries, which carry no mismatch in this
    geometry. Limits that decide what comes next: the order parameter is one field, so a
    twin passes a grain boundary without resistance; with the slip resistances of the
    alloy the grains yield far below the stress the nucleation rule of case A4 needs, so
    a polycrystal with slip does not nucleate twins with those values. Case B7 as posed
    (grains side by side, nucleated twins, the figures of (hu 2026 microcrack)) stays
    open.

21. Case A12 run on the crystal of case A4 instead of case A5 (`docs/29`; report of
    Study A, section 8): the twin fraction of the constitutive law against the twin
    phase field for magnesium pulled along c. Same kinematics (each within 2.1 % of the
    lever rule); stress levels not comparable (35 to 36 MPa against 2 to 6 MPa for a
    boundary that exists and 795 MPa before one nucleates), because the phase field as
    built has no resistance to the motion of a boundary. A measured single-crystal curve
    can be compared with class V now and with class P only after such a resistance or a
    calibration of mobility and nucleation.

22. A twin that nucleates during the run is refined on the way (PINNACLE Phase 63,
    ADR 0081: the event log of the nucleation service is part of the run state and is
    carried from mesh to mesh; a restart inside the hold time of a nucleus had lost the
    nucleus before, without a message). Shown on a PINNACLE example, no case of this
    study.

23. Network routes of the twin field, the part within reach (`docs/30`): the boundary at
    rest of case A1 as a stationary problem on the PINN route and the PINN+FEM route.
    Profile, width and energy are those of the closed form (energy +0.052 %); the place
    of the boundary is not fixed by a stationary problem and moves by one to three
    half-widths with the seed. The coupled solve of displacement and order parameter
    has no network route in PINNACLE; cases A2 and A4 on a network route are not built.

24. Route 4, item M5 on the Al 2219 plate from the starting mesh h40 (`docs/25` §9;
    report of Study B, section 8.8), the check item 18 asked for. With threshold 0.05
    and three rings the refined run ends on the stress-strain curve of the h80 plate
    (largest nominal stress 537.4 against 537.5 MPa; coarse h40 547.7 MPa) and takes
    its inclined crack path; the first d = 0.8 comes at 16.88 % against 17.11 % (coarse),
    17.50 % (h80) and 17.66 % (every h40 element divided), so the fracture strain is still moved the wrong way, by a third
    of the shift found from h20 (0.23 against 0.70 % strain), in step with the stress
    difference between the two resolutions (9.9 against 24.7 MPa at 10 % strain). The
    series effect of item 18 remains as long as the bulk stress of the starting mesh
    differs from that of the refined zone. An indicator of the bulk error was not built.

25. Case B2 for a crack that runs (`docs/31`; report of Study B, section 3.5): a
    pre-cracked strip pulled until the crack grows along its middle line, with and
    without the band of cases B1 and B7, in the coupled block solve, on elements of
    2.5, 1.25, 0.83 and 0.42 µm. The load at which the crack runs along the band is
    0.74, 0.65, 0.60 and 0.55 of that in the bulk; a straight line to zero element size
    gives 0.49 to 0.50, the value of the crack at rest (0.48). The mesh adds more to the
    band than to the bulk, so on the plates of this study (two elements per l0) the
    band is 0.74 of the bulk for a running crack. Tier 2. Open: an inclined band
    (deflection against penetration, case B1 as posed), other widths and multipliers,
    tier 3.

Instructions of the author (2026-12-14, after the review of the figures and animations of
items 19 to 25):

- the refinement during the run should also be taken back: once the lamella has passed
  a region and nothing asks for the fine mesh there, the elements are joined again
  (item 26);
- the held sources are to be used and the model-to-model and measured cases of §7 and §8
  run, to finish the planned items. Order: quadratic elements in PINNACLE first (piece Q
  of §6), then the validation runs, then cohesive elements (Route 5, piece C, case B10);
- the whole test suite of PINNACLE is run once the full report is agreed;
- the resistance to the motion of a twin boundary, missing in the phase field as built
  (item 21), is to be checked against the literature and, if a model exists, added with
  its validation (item 27).

26. Route 4, item M6: the fine mesh taken back during the run (PINNACLE Phase 64,
    ADR 0082: `dynamic_refinement coarsen_threshold`, `coarsen_after`,
    `coarsen_min_fraction`, `coarsen_hold_field`). A divided element in whose parts the
    measure of the indicator has stayed below a second, lower threshold, outside the
    rings of every element that still needs the mesh and not held by a second field
    (the damage), becomes one element again; the state returns by the rules of the
    refinement (shared nodes keep their values, a quadrature point takes the state of
    the nearest point of the former parts; no average). Verified in PINNACLE on a strip
    with a twin boundary driven by a held shear, which has a closed form: twin thickness
    0.45241 with and without coarsening (closed form 0.45263), 16 instead of 24 of the
    67 starting elements divided at the end. Case C1e (the plate of case C1c with the
    way back; `docs/32`, tier 2): the result of the plate is unchanged (peak stress
    219.320 against 219.315 MPa, d = 0.95 at 0.850 s in both runs, damage against the
    plate with every element divided 4.3 % in L2 in both), and 117 of the 886 divided
    starting elements are joined again in the last three steps (9,912 elements against
    10,252; 21,600 with every element divided). The saving is small on this plate because
    the lamella is there from the start and its boundaries stay: the fine zone of case
    C1c is already the zone of the two boundaries. The rule pays where a boundary
    travels (the strip above: 207 against 271 elements at the end). *Open:* a plate in
    which a twin nucleates and crosses a grain during the run (the deck of case B7c with
    refinement and coarsening), and the plate with slip (case C1d), where the state inside
    a joined element is not uniform.

27. The resistance to the motion of a twin boundary (question of the author; literature
    checked 2026-12-14 with the search index and, where a full text was available,
    through its reading sub-agent; reading level of each source in `bib/references.bib`).

    *Finding.* The missing resistance is a property of the model class, not a defect of
    the implementation. The twin phase fields in use evolve the order parameter by a
    time-dependent Ginzburg-Landau law with a mobility, in which the driving force of
    an existing boundary is the resolved shear stress times the twin shear and any
    stress moves the boundary: (liu 2019 precipitates) Eq. 3, the model of (liu 2018
    integrated); (amirian 2022 evolution) Eq. 11 and 14, with the mobility set from
    molecular dynamics; (hu 2026 microcrack), as read on 2026-12-13 (mobility and
    barrier in its Table 1, no threshold in the equations noted). PINNACLE has that
    law. In these models a stress level of twin growth comes from three sources, none
    of which is a threshold: the rate (a boundary that has to move at the speed the
    loading asks for needs a stress in proportion to that speed over the mobility; the
    2 to 6 MPa of case A12), obstacles ((liu 2019 precipitates): pinning at
    precipitates gives an increase of the critical resolved shear stress of about
    38 MPa for basal plates, against 31 to 46 MPa reported there from experiments on
    peak-aged Mg-Al, `reported_text` read by the sub-agent), and nucleation.

    *A model with a threshold exists.* For displacive transformations the dissipation
    potential of the order parameter has been given a rate-independent part beside the
    viscous one, D = f_c |η̇| + η̇²/(2L): the boundary moves only when the driving force
    exceeds the critical value f_c, forward or backward, which gives a hysteresis of
    2 f_c in the driving force (tuma 2018 rateindependent, title and metadata only;
    (rezaeehajidehi 2021 micromorphic), abstract: finite-strain multivariant phase field
    with rate-independent dissipation, the non-smooth incremental problem solved with
    an augmented Lagrangian). It was found for martensite; whether the twin model of
    the same group (rezaeehajidehi 2022 displacive) carries the term could not be read
    (no full text). No twin paper found states a measured twin-growth stress as the
    value of such a threshold; the number is available from the constitutive side:
    the twin growth resistance of 16 MPa of (yaghoobi 2022 detwinning) Table 3, which
    case A12 uses for class V.

    *Piece T7 (new in §6): a threshold of the driving force on the Allen-Cahn row.* A
    kernel that adds the rate-independent part of the dissipation, f_c s(η̇), with s
    the sign of the rate, regularized near zero rate so that the block solve keeps a
    tangent (the regularization rate is a declared numerical parameter, with a
    convergence check). For a planar boundary the threshold in terms of the resolved
    shear stress is τ_c = f_c / γ_tw. Reused by any order parameter with a transformation
    strain (martensite, precipitates). The augmented-Lagrangian form of the papers is
    the alternative if the regularized one proves too stiff.

    *Validation added to §7.*

    | id | case | target | tier |
    |---|---|---|---|
    | A2b | planar boundary under a held shear with the threshold: the boundary stops at τ = f_c/γ_tw instead of at zero stress; velocity 6 L δ (γ_tw τ − f_c) above it; no motion on reversal until τ = −f_c/γ_tw | closed form | 2 |
    | A12b | case A12 with the threshold set from the twin growth resistance of class V (16 MPa): plateau stress of class P against class V on the same crystal and load | own comparison | 2 |
    | A13 | a twin boundary pinned at non-shearable precipitates: increase of the stress of twin growth against volume fraction and size | (liu 2019 precipitates) | 3 |

    *State 2026-12-14.* Piece T7 is built: PINNACLE Phase 65 (ADR 0083), kernel
    `ac_dissipation_threshold` (smoothed sign with `rate_scale`). Cases A2b and A12b are
    run (`docs/33`). A2b: the boundary stops with the stress τ_c left (transformed
    thickness 0.37642 against the closed form 0.37631; way back 0.14731 against
    0.14739), does not move for a stress inside the band (0.30009 against 0.3, where the
    viscous law gives 0.33818), and in a load cycle the stress while it moves is
    ±(τ_c + viscous part) to 0.05 % (loop height 0.023314 against 0.023333). A12b: with
    f_c = 16 MPa × γ_tw the Mg lamella of case A4 thickens at 32.5 MPa (threshold stress
    32.1 MPa; class V 36.2 MPa; without the threshold 2.4 to 5.7 MPa), and its twin
    fraction at equal strain moves to that of class V (0.270 against 0.267). Open: the
    profile of the boundary changes shape between moving and standing (1.3 % of the
    distance of a half cycle in case A2b; a fall of the stress of 15 % in the hold of case
    A12b), which the augmented-Lagrangian form of the cited work may not show; case A13.

    *Set-up of case A13 as read (2026-12-14).* The full text of (liu 2019 precipitates)
    was read through the reading sub-agent of the literature tool; its values are in
    `data/extracted/mg_precipitates_liu2019_tables.csv` (not checked against the PDF by
    eye). The source runs a 2-D single crystal of 512 × 512 elements, periodic, in simple
    shear to 11 % at 0.001 1/s, with a twin band of 10 elements at the start and
    precipitates that deform only elastically; the threshold stress is the mean flow
    stress from the first peak to 11 % (29 MPa without precipitates), and the reported
    increments are 38 MPa at the peak for two basal plates, 28 to 43 MPa for 4 % of
    spheres of 20 to 6 elements, about linear in the volume fraction (118 MPa at 12 %),
    22 to 60 MPa with the angle of plates to the twin plane. What stands between these
    numbers and a PINNACLE run: (a) lengths are in elements with l0 = 1 (an interface of
    about three elements), so a part of the reported stress may be an effect of the grid,
    and no physical length is given; (b) the source uses a two-obstacle potential
    Δf φ(1 − φ), PINNACLE `ac_bulk` a fourth-order double well: the same energy and width
    of the boundary can be set, the profile differs; (c) the rule that keeps the order
    parameter out of a precipitate is not written in the source; in PINNACLE it can be a
    held value of the order parameter on the nodes of a precipitate (node sets from
    boxes), which holds for precipitates that follow the element edges; (d) the slip law
    of the source (dislocation density with a thermally activated velocity) is not in
    PINNACLE: `crystal_slip` with the resistances of case B7b is the nearest; (e) periodic
    simple shear. The case is therefore set up as a tier 3 comparison of the increments
    (two plates; spheres against volume fraction), not of the absolute stress, and is not
    run yet.

    Cases A5 and A7 for class P (twinning stress of pillars; the Mg-4Al polycrystal)
    and cases B6 and B7 (damage where a twin is blocked) are run with the threshold:
    the stress at a blocked twin, which drives the damage of Study B, is the stress
    the boundary needs to move.

28. Order of work from here (the author's order, with the pieces each step needs):
    1. item 26 (done) and its case;
    2. piece Q, quadratic elements, with a patch test, a convergence test and the
       mesh study of class P the plan asked for (§3.3: whether linear elements are the
       cause of the mesh effect on an inclined boundary found in item 10);
    3. piece T7 with cases A2b and A12b;
    4. the cases with held sources, one case first each: A7 (data set and paper held:
       Mg-4Al, class V, tier 4), A6 ((kawamura 2021 single) held: CrMnFeCoNi single
       crystals, class V, tier 4), A4 and A10 against (liu 2018 integrated) (held,
       tier 3), B7 against (hu 2026 microcrack) (held, tier 3), A13 (full text
       available);
    5. the cases whose sources are not held (A5, A8, A9, A11, B3 to B6, B8, B9): the
       sources are searched and read first; a case is set up only from values that can
       be tagged, and a case whose source cannot be obtained is reported as such;
    6. piece C, interface elements with a traction-separation law, and case B10;
    7. the reports of Parts VI and VII revised to the validation stage, then the whole
       test suite of PINNACLE.

29. State after the first validation stage (2026-12-14, PINNACLE efdf750, local):
    - *Item 26, case C1e* (`docs/32`): done; the way back does not change the plate and
      saves 3 % of its elements there.
    - *Piece Q* (`docs/35`): done. On cells of 1 µm the nine-node element gives the
      lamella plate to 4.3 % of the plate with every element divided (linear 35 %,
      refined during the run 4.2 %): the mesh effect of item 10 is an effect of the
      linear element. Not finished: the slip example on second-order cells.
    - *Piece T7* (`docs/33`): done for the strip and the lamella; case A13 not run.
    - *Case A7, first run and three diagnostic runs* (`docs/34`): the twin law runs the
      case since PINNACLE Phases 67 (a twin that shrinks to nothing in the local Newton)
      and 68 (`twin_nucleation_lagged`). With the parameters of the source carried over
      the model does not reproduce the measurement (−136 against −94 MPa at −1.86 %,
      twin fraction 0.18 against 0.22). Element size accounts for a part; the formation
      barrier and the level of the twin resistance do not. Not tested: the hardening law
      (the source hardens slip and twin systems with a latent-hardening matrix of ones;
      twin systems are not hardened by slip in PINNACLE) and the pyramidal family.
      *For the author:* the paper on the workstation; the source's hardening law as an
      option of `dislocation_density_cp`, or a calibration of the present law; a mesh
      series on the compute host.
    - *Cases A6, A4 and A10 against (liu 2018 integrated), B7 against (hu 2026
      microcrack):* not started. Their papers are not on the workstation and could not be
      obtained through the literature tool.
    - *Step 5 (cases without held sources), step 6 (piece C and case B10), step 7 (the
      reports):* not started. For piece C the framework was surveyed (2026-12-14): there
      is no interface element, no function that duplicates the nodes of an internal side
      set, no vector boundary term in `pf_fem_transient` and no extra term in
      `fem_quasi_static`; every variable has a value at every node, so a split for the
      displacement also splits the order parameter and the damage, which then have to be
      tied. The natural route is a mesh operation that splits along a two-sided side set
      and an interface term in the block solve next to the nonlinear boundary terms.

30. Piece C and the first part of case B10 (2026-12-15, PINNACLE 5f3bafa, Phase 69, ADR 0085):
    - *Piece C, built:* `[Mesh] split_boxes` (the nodes between the elements in a box and
      the rest doubled), BC `cohesive_interface` (bilinear traction-separation law on the
      displacement jump, contact in closing, pre-crack, relaxation time), BC
      `interface_tie` (a scalar kept continuous), assembled by `pf_fem_transient`. The
      split follows element faces; linear cells, small strain, one fracture energy for
      opening and shear, no friction.
    - *Case B10, first part* (`docs/36`): the strip of case B2 with the middle line as a
      cohesive interface of fracture energy 0.3 MPa µm (0.25 of the bulk). The crack
      leaves the pre-crack at G = 0.303 to 0.306 MPa µm and the element size changes the
      load by 1 %; the weak band on the same elements starts at 0.73 to 1.08. A run costs
      a fifth to a tenth of the band run.
    - *Open in case B10:* the plates of cases B1 and B4 (a boundary inclined to the mesh:
      needs a mesh with faces along it), mixed-mode loading, the interface beside the
      twin field, slip or bulk damage, a published simulation with an interface
      ((grilli 2021 boundaries)).

31. The cases that were held for their sources (2026-12-15 and 2026-12-16, PINNACLE
    5ee59a4, Phases 70 to 74). The papers are in `docs/literature` and the Mg-4Al
    data set is on the workstation since 2026-12-15.
    - *Case A7 with the hardening law of the source, and a mesh series* (`docs/37`;
      Phase 70: `hardening_law = saturation`, `pyramidal_ca2`): −117.4, −118.5, −111.7
      and −105.9 MPa at −1.86 % on 8³, 12³, 16³ and 24³ elements against −94.0 MPa
      measured and −97.6 MPa in the source's simulation on 72³. Tier 4, not in agreement;
      the series has not converged, and every mesh samples other voxels of the
      microstructure. The root mean square to the source's simulation falls from 21.8 to
      9.5 MPa. The 72³ mesh of the source was not run.
    - *Case A4c* (`docs/40`; Phase 71: `gradient_normal`): one twin from a nucleus in a
      compressed Mg crystal against (liu 2018 integrated). Tier 3: the stress while the
      twin thickens (3.2 MPa against 1.8 to 4.2 MPa) and the rate of the twin fraction
      (15.0 against 15.5 per unit strain) agree; the peak (64 to 71 MPa against 46 MPa)
      does not. The potential of the source is a double obstacle, which PINNACLE does
      not have.
    - *Case B7d* (`docs/38`; Phase 71: `damage_split`, `hardening_law = sech2`; Phase 72:
      `tangent_continuation`, `irreversible`): the notched Mg crystal of (hu 2026
      microcrack), cases 1 and 5. Tier 3 with two calibrated seeds: the source states
      neither what starts its twins and its damage nor what bounds its damage. In
      agreement on the 2 µm mesh: the stress up to the peak in both cases, the first
      twin of case 5, the sequence twin pair, stress drop, crack between the twins, and
      the first crack of case 1. Not in agreement: the stress of case 5 after the drop
      (15 against 4 MPa), its twin fraction (6.9 against 11.1 %), its first crack (0.42
      against 0.55 to 0.60 %, and it moves with the mesh), its twin bands (not twinned
      completely, not resolved at 2 µm, a change of variant along each band), and the
      crack of case 1, which runs suddenly and branches where the source's grows
      steadily. Next steps that follow: a mesh of 1 µm or a refinement during the run,
      and a gradient energy with its own twin plane per variant.
    - *Case A6* (`docs/39`; Phase 73: `q_forest`; Phase 74: `control_side_sets`,
      `control_displacement`): the CrMnFeCoNi single crystal of (kawamura 2021 single)
      in tension along [−1 2 3]. Tier 4 with three calibrated hardening numbers: the
      77 K curve within 8.7 %, the tensile axis at the onset of twinning 0.6° from the
      reported one, the reported twin system; the resolved shear stress on it is
      347 MPa against the reported 378 MPa, of which 5 to 6 % is the conversion to true
      stress in the source. At room temperature the twin resistance is not reached, and
      no twinning was observed. With held end faces on second-order elements the same
      numbers give a curve 7 to 12 % above the measurement and a load maximum with
      twinning at 465 MPa (measured plateau 467 MPa): which loading is nearer to the
      test is open.
    - *Two results on method.* A bar of a single crystal with held end faces on linear
      hexahedra carries 3 to 44 % more load than the crystal and depends on the mesh;
      second-order elements or tractions with a prescribed elongation remove this
      (`docs/39` §4). A reference model of a tensile test has to hold the rate of
      elongation, not the rate of the logarithmic strain: with a rate exponent of 20
      the difference is 3 % of the stress at a stretch of 1.8 (`docs/39` §3). A comparison of onsets with a phase-field model that states no
      seed is a calibration of the seed (`docs/38` §4).
    - *Not run:* case A10 (bicrystal of (liu 2018 integrated): a twin that starts from a
      nucleus in one grain and meets the boundary), case A13 (stress of twin growth in
      micropillars), and the cases whose sources are not on the workstation (A5, A8, A9,
      A11, B3 to B6, B8, B9). The second part of case B10, the plate with a nucleating
      twin with coarsening, case C1d with coarsening and slip on second-order elements
      are open as before.

32. A second literature search for further kinds of test (2026-12-15). One deep search of
    the literature tool, "quantitative tests for the resistance of a twin boundary to
    motion and for cracking at a twin boundary", read at the level of its report and of
    the full-text summaries of its reading agent; seven references were added to
    `bib/references.bib` with that reading level in their notes. Values below are
    `reported_text` or `digitized` **as relayed by the reading agent**
    (`data/extracted/mg_twin_growth_stress_micropillars.csv`); none is in a deck.

    | id | case | class | source | tier |
    |---|---|---|---|---|
    | A14 | Mg micropillars of one orientation, compressed normal to the c axis: the resolved shear stress at which a twin forms (load drop) and the lower one at which it then grows (plateau). Pure Mg 20.6 ± 0.2 and 13.5 ± 0.15 MPa; Mg-2Zn as quenched 37.5 and 38.5 MPa, peak aged 30 and 50 MPa. Against Al content (pillars of 7 µm, read from a figure): 68 and 30 MPa (Mg), 78 and 39 (Mg-4Al), 140 and 87 (Mg-9Al). A pillar with a twin that is already there: growth near 7 MPa in Mg, raised by about 30 MPa by precipitates in Mg-5Zn | V (`twin_nucleation_tau_c0` above `twin_tau_c0`); P with the threshold of piece T7 | (li 2021 solution), (wang 2020 content), (wang 2019 precipitate); single twinning events under an indenter (guo 2018 nanoindentation); one boundary moved back (maghsoudi 2020 detwinning) | 4 |
    | A15 | one twin boundary in a Mg pillar under cyclic load in the transmission electron microscope: boundary position and speed against stress | P with piece T7 | (liu 2019 cyclic) | 4 |
    | B11 | fracture energy of the Mg extension-twin boundary against general grain boundaries, from first principles: work of separation 1.268 J/m² for the twin boundary against 0.960 and 0.901 J/m² for two general boundaries; boundary energy 0.125 J/m² | input of F2 (the ratio that `Gc_interface_value` stands for), not a run | (mahjoub 2020 contrasting) | value of a calculation; no tier |

    What the search says about the plan:
    - **The resistance of a twin boundary to motion has measured values.** Case A14 is the
      direct test of what cases A2b and A12b built (a boundary that moves only above a
      stress): the growth stress of the pillars is the threshold, and the difference
      between formation and growth is the nucleation barrier of class V. The three
      sources differ by a factor of two for pure Mg (13.5 against 30 MPa at 5 to 7 µm:
      pillar size and the definition of the growth stress differ), so a case has to take
      one source with its pillar size.
    - **No direct measurement of the fracture toughness of a deformation-twin boundary
      was found.** Fracture tests of nanotwinned metals are specimen-scale values, and
      notched microcantilevers on single interfaces exist for lamellar TiAl
      (burtscher 2020 lamellar), whose interfaces are not deformation twins. For Study B
      the fracture energy of a twin boundary therefore stays an input from calculation
      (case B11: the twin boundary is the tougher boundary there, ratio 1.3 to 1.4 to a
      general boundary), and the tests stay those of §8 (crack path and site, not
      toughness).
    - Single twin boundaries of Ni-Mn-Ga with a measured twinning stress below 1 MPa and
      its dependence on the boundary speed came up as the cleanest measurement of a
      boundary mobility with a threshold; no reference with a verified identifier was
      obtained, so none is cited and no case is set.
    - The solver benchmarks for a crack that meets an interface (case B1) were confirmed
      as the ones the plan has.

## 10. Limits of this document

- Reading level as stated in §0; the equations of §3.2 are the common form of the class, not
  checked line by line against one paper.
- (cheng 2022 comparison) and (hu 2026 microcrack) are cited for their existence and scope
  only.
- The search for twin-boundary fracture experiments returned mostly HCP and Ni-alloy work;
  absence of a data set in §8 means it was not found, not that it does not exist.
- Effort classes are estimates; the mesh demand of class P with linear elements is unknown
  until A1 and A4 are run.
- The searches and their ranked lists are kept in the Undermind workspace of the author
  ("Aashique's workspace", four deep searches of 2026-12-12).
