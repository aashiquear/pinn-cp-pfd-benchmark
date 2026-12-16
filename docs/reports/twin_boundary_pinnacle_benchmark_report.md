# Deformation twins with PINNACLE: the twin fraction of the constitutive law and a twin phase field with slip (Part VI)

Status 2026-12-16, PINNACLE branch `feat/twin-boundary-fracture` at `5ee59a4`.
Validation stage. Sections 3 to 10 are verification cases, each against a closed form,
against a limit of its own model, against the other model class or against a finer mesh
(tier 2). Section 11 compares one twin that grows out of a nucleus with a published
phase-field simulation (tier 3, with stated differences): the stress while the twin
thickens and the rate of the twin fraction agree, the peak stress does not. Section 12
compares the volume-fraction law on a polycrystal of extruded Mg-4Al with a measurement
(tier 4): agreement is not reached. Section 13 compares the same law on a single crystal
of CrMnFeCoNi in tension with a measurement (tier 4, with three calibrated hardening
numbers): the stress-strain curve, the tensile axis and the twin system at the onset of
twinning agree, the resolved shear stress there is 8 % below the reported twinning
stress. No parameter was fitted in sections 3 to 12; what is open is listed in
section 15.
Plan: `docs/17_twin_boundary_fracture_research_plan.md`. Case documents: `docs/18`,
`docs/20`, `docs/24`, `docs/29`, `docs/30`, `docs/33`, `docs/34`, `docs/35`, `docs/37`,
`docs/39`, `docs/40`. Reproduction: `docs/reproduce_twin.md`. Set-up of a case:
`docs/workflow_twin.md`. Every deck named here is a complete input: `pinnacle run <deck>`.
The companion report on fracture at twin boundaries is
`twin_fracture_pinnacle_benchmark_report.md` (Part VII).

## Abstract

Deformation twinning carries a large part of the plastic strain of hexagonal metals and of
face-centered cubic alloys of low stacking-fault energy, and the twin boundary is a site
of stress concentration and damage. Two model classes are in use: a twin volume fraction
per twin system inside the crystal-plasticity law, which adds no field equation, and a
phase field for the twin, which resolves the boundary at the price of the mesh. Both were
added to the open framework PINNACLE as registered components, and this report gives their
verification on magnesium, a first comparison with a published simulation and a first
comparison with a measurement. The volume-fraction law reproduces the closed form of a
single crystal pulled along its c axis: plateau stress and twin fraction within 0.07 %,
detwinning on load reversal, no twinning in compression, and a flow stress 5.3 times
higher in compression than in tension. The twin phase field, solved together with the
displacement, reproduces the equilibrium profile of a boundary to $1.4\times10^{-4}$, its
energy to 0.05 %, and the velocity law of a boundary under shear to 0.3 % of the twin
thickness. A $\{10\bar12\}$ lamella on a plane computed from the crystal thickens to the
amount the applied elongation requires within 3 %, at a mean stress of 2 to 6 MPa, and
nucleates at a boundary band by a declared stochastic law. With slip on the systems of
the parent and of the reoriented twin lattice in the same solve, the lamella thickens
5 % less and the plate carries 7 % less stress at 3.2 % strain. Put side by side on one
crystal and one load, the two classes give the same twin fraction, each within 2.1 % of
the lever rule of the twin, and stresses that cannot be compared: 35 to 36 MPa in the
constitutive law, where the plateau is the critical resolved shear stress of the table,
against 2 to 6 MPa for a boundary of the phase field that exists and 795 MPa before one
nucleates, because the viscous Allen-Cahn law of the phase field has no resistance to
the motion of a boundary. With the rate-independent part of the dissipation added to that
law a boundary moves only above a stress: a strip follows the closed forms of the law
(the stress while the boundary moves forward within 0.05 %), a load cycle shows the
hysteresis of twinning and detwinning, and the magnesium lamella with the threshold set
from the growth resistance of the constitutive law thickens at 32.5 MPa against 36.2 MPa
of that law. The mesh effect on a twin boundary inclined to the mesh is an effect of the
linear element: nine-node elements of 1 µm give the damage field of the lamella plate
within 4.3 % of the plate with every element divided, linear elements of the same size
within 35 %. One twin that grows out of a nucleus in a magnesium crystal under
compression was compared with the phase-field simulation of (liu 2018 integrated)
(tier 3, with stated differences): the stress while the twin thickens, 3.2 MPa against
1.8 to 4.2 MPa, and the growth of the twin fraction with strain agree, the first with a
reading of the source's mobility that was selected by this stress; the peak stress
before the twin crosses the crystal does not agree (64 MPa against 46 MPa, at three
times the strain). The volume-fraction law was run on a polycrystal of extruded Mg-4Al in
compression and unloading against the measured curve and twin fractions of
(yaghoobi 2022 detwinning), with the hardening law and the parameters of that source and
nothing fitted (tier 4). Agreement is not reached: on the finest mesh, $24^3$ elements,
the stress at −1.86 % strain is −105.9 MPa against −94.0 MPa measured and −97.6 MPa in
the simulation of the source, the root mean square of nine stress differences is 15.0 MPa
to the measurement and 9.5 MPa to the simulation of the source, the twin fraction is
0.208 against a measured area fraction of 0.22, and the mesh series from $8^3$ to $24^3$
elements has not converged. The same law, with a storage term on the forest density
added for the case, was run on a single crystal of CrMnFeCoNi pulled along
$[\bar1\,2\,3]$ at 77 K against the measurement of (kawamura 2021 single), with three
hardening numbers calibrated on the curve and on the tensile axis (tier 4): the
engineering stress agrees within 8.7 % at eight points up to 80 % plastic strain, the
tensile axis and the twin system at the onset of twinning are the measured ones, and the
resolved shear stress on that system is 8 % below the reported twinning stress, of which
5 to 6 % is the conversion to true stress in the source. This case needed a tensile
loading between ends that are free to tilt: a bar with held end faces on linear elements
carries 3 to 44 % more load than the crystal, depending on the mesh. Two limits were
found that
decide how such cases can be set up: a resolved twin nucleus is at least two numerical
boundary widths thick, so a nucleation threshold has to be scaled to the mesh and cannot
be a twinning stress of the material; and a run in which the boundary profile itself
relaxes needs time steps below the relaxation time of the profile. Of the network routes
of PINNACLE only the stationary boundary was solved (profile and energy as on the
finite-element route, the place of the boundary not determined); they are not built for
the coupled twin field. The twinned volume of the constitutive law has no lattice of its
own, which is the largest known difference to the model behind the Mg-4Al measurement;
the threshold of the phase field was set from a table value of a calibrated model and
not from a measurement; and the single-crystal pillars have not been run.

## 1. Introduction

A deformation twin is a lamella of crystal that has been sheared by a fixed amount on a
fixed plane and whose lattice is the mirror image of the parent. In hexagonal metals the
$\{10\bar12\}\langle\bar1011\rangle$ extension twin is the easiest way to extend the
crystal along its c axis, where slip needs the hard pyramidal $\langle c+a\rangle$
systems; in face-centered cubic alloys of low stacking-fault energy twinning on
$\{111\}\langle11\bar2\rangle$ gives much of the hardening. Three properties matter for a
solver. The shear is unidirectional: a twin system operates in one sense only. The lattice
inside the twin is reoriented, which changes its slip systems, its stiffness in the sample
frame and its cleavage planes. And the boundary has an energy and a mobility, and is where
a blocked twin loads its surroundings.

The models in the literature fall into classes of very different cost
(`docs/17` section 3). In the first, each twin system carries a volume fraction in the
state of the material point and contributes its shear to the plastic velocity gradient
like a slip system (kalidindi 1998 twinning; wang 2013 detwinning). Nothing is added to
the field problem, and the stress-strain response, the twin fraction and their reversal
follow; the shape of a lamella and the stress at its boundary do not. In the second, an
order parameter per twin variant obeys an Allen-Cahn equation (allen 1979 antiphase) with
the twinning shear as a transformation strain, coupled to the displacement and, in the
recent models, to crystal plasticity (clayton 2011 twinning; liu 2018 integrated;
liu 2021 kinetics; sadowski 2024 computational; hu 2026 microcrack). The boundary is
resolved, with nucleation site, propagation and thickening as results, and the mesh has to
resolve the interface width. The Allen-Cahn law is viscous: the speed of a boundary is
proportional to the driving force, so any resolved shear stress moves a boundary that
exists. A threshold of the driving force follows from a rate-independent part of the
dissipation, a form introduced for displacive transformations
(tuma 2018 rateindependent; rezaeehajidehi 2021 micromorphic). No controlled comparison of
the two classes on one problem
with cost was found in the literature search of `docs/17`, which was made on abstracts and
index summaries, not on full texts.

PINNACLE had neither class at its revision `3aafe4f`. Both were added on the branch
`feat/twin-boundary-fracture` in order of increasing resolution of the twin: the volume
fraction first, the phase field second, the coupling of the phase field to slip third.
Six pieces followed for the validation stage: a threshold of boundary motion for the
phase field, second-order elements, the hardening law and the pyramidal slip family of
the source of the polycrystal case in the constitutive law, a gradient coefficient
of the phase field that differs along and across the twin plane, a storage of
dislocations on the forest density, and a tensile loading between ends that are free to
tilt.
This report documents the verification of each piece on the smallest case that has a
closed form, and three comparisons with external results: one twin in a magnesium crystal
against the phase-field simulation of (liu 2018 integrated), the volume-fraction law
on a polycrystal of extruded Mg-4Al against the measured stress-strain curve and twin
area fractions of (yaghoobi 2022 detwinning), and the same law on a single crystal of
CrMnFeCoNi in tension against the measurement of (kawamura 2021 single). Magnesium is
the material of all cases but the last, as the best measured one; the measured cases
that are not part of this report are listed in
section 15.

The report is organized by model. Section 2 gives the components, the references and the
revisions. Section 3 treats the volume-fraction law, sections 4 to 6 the twin phase field
(boundary at rest and under shear, a lamella in a magnesium plate, nucleation), section 7
slip next to the twin field. Section 8 puts the two classes side by side on one crystal
and one load. Section 9 adds a threshold of boundary motion to the phase field and
repeats the comparison of section 8 with it; section 10 treats second-order elements.
Section 11 compares a twin that grows out of a nucleus with a published phase-field
simulation, section 12 the volume-fraction law on a polycrystal with a measurement.
Section 13 compares the volume-fraction law on a single crystal of CrMnFeCoNi in
tension with a measurement. Section 14 gives the cost, section 15 the limits and what
was not obtained.

## 2. Methods

### 2.1 Framework components

**Table 1.** PINNACLE components used in this part. All were added on the branch
`feat/twin-boundary-fracture`; each is registered, documented in the syntax pages and
tested in the framework.

| Model (section) | Variables | Components | Executioner | Added in |
|---|---|---|---|---|
| Twin volume fraction (3) | $u$; state: twin fraction per system | `crystal hcp` or `fcc` with `twin_families`; material `dislocation_density_cp` with `twin_tau_c0`, `twin_detwin_tau_c0`, `twin_nucleation_tau_c0`, hexagonal elasticity (`C13`, `C33`), `family_tau_c0`; kernel `stress_divergence_cp` | `cp_quasi_static`, implicit state update | ADR 0068 (Phase 48) |
| Twin phase field (4, 5) | $u$, $\eta$ | material `transformation_strain`; kernels `stress_divergence` with `eigenstrain`, `ac_bulk`, `ac_interface`, `ac_transformation_driving`; initial condition `tanh_interface` (plane or lamella) | `pf_fem_transient`, one Newton iteration for both variables, `equilibrate_initial_state` | ADR 0071 (Phase 52) |
| Nucleation (6) | $u$, $\eta$ | `nucleation_inserter` with `rate_function` and `driving_kernel`, plate nuclei; `nucleation_penalty` | `pf_fem_transient` | ADR 0072 (Phase 54) |
| Slip next to the twin (7) | $u$, $\eta$ (and $d$); state: plastic strain, slip resistances | material `crystal_slip` with `twin`; `stress_divergence plasticity` | `pf_fem_transient` with `line_search = backtracking` | ADR 0077 (Phase 59) |
| Threshold of boundary motion (9) | $u$, $\eta$ | kernel `ac_dissipation_threshold` with `threshold`, `mobility` and `rate_scale` on the row of the order parameter | `pf_fem_transient`; with `line_search = backtracking` where the boundary has fewer than two elements per half-width | ADR 0083 (Phase 65) |
| Second-order elements (10) | any | `[Mesh] second_order = true`: three-node lines, nine-node quadrilaterals and 27-node hexahedra (`Line3`, `Quad9`, `Hex27`) | the executioners that were checked on such a mesh; the others refuse it | ADR 0084 (Phase 66) |
| A twin from a nucleus (11) | $u$, $\eta$ | kernel `ac_interface` with `gradient_normal` and `gradient_coefficient_normal`: a gradient coefficient across the twin plane that differs from the one along it | `dynamic_refinement` (Phases 61, 63 and 64; Part VII, section 8.9) around `pf_fem_transient` | ADR 0087 (Phase 71) |
| Twin volume fraction on a polycrystal with unloading (12) | $u$; state: twin fraction per system, slip resistances | material `dislocation_density_cp`: the derivative of the twin gates in the Jacobian of the local Newton iteration of the implicit update; `twin_nucleation_lagged`; `hardening_law = saturation` with `saturation_h0`, `saturation_stress`, `saturation_exponent`, `q_lat`, `saturation_twin_h0`; slip family `pyramidal_ca2` | `cp_quasi_static`, implicit state update with the consistent tangent | Phase 67; Phase 68; ADR 0086 (Phase 70) |
| Twin volume fraction on a single crystal to large strain (13) | $u$; state: twin fraction per system, dislocation densities | material `dislocation_density_cp` with `q_forest`: storage of a slip system on the density of the other systems; tractions on end faces with a common unknown magnitude | `cp_quasi_static` with `control_side_sets` and `control_displacement` (prescribed mean elongation), `line_search = backtracking` | ADR 0089 (Phase 73); ADR 0090 (Phase 74) |

The two classes share one description of the twin systems. The crystal library holds, per
lattice, the twin plane, the shear direction in the twinning sense and the shear, which
for the hexagonal modes follows from the axial ratio; the constitutive law reads its twin
systems there, and the material `transformation_strain` computes the transformation strain
and the plane normal of a variant from the same table, so that a deck states the crystal
and not the tensor.

The elements of every run of this report are linear, except those of section 10. Until
Phase 66 the framework had linear elements only; the key `order` of a variable in a deck
is a number of Gauss points and not the order of the element.

### 2.2 Solution routes

All cases of this part but one are solved on the finite-element route; the boundary at
rest was also solved on the two network routes. The routes of PINNACLE stand as
follows.

| Route | Twin volume fraction | Twin phase field |
|---|---|---|
| FE | yes (this report) | yes (this report) |
| PINN+FEM | available through the crystal-plasticity hybrid modes; not run | the stationary boundary profile with `pf_pinn_fem_hybrid` (section 4.4); the patch of a global-local run may start its load steps from a network (Part VII, section 6.4); not built for the block solve of $u$ and $\eta$ |
| PINN | the 0-D network route refuses a material with twin systems (it restates the hardening law from scalar parameters) | the stationary boundary profile with `pf_pinn_stationary` (section 4.4); a transient coupled solve of $u$ and $\eta$ is structurally absent (PINNACLE ADR 0017, ADR 0037) |
| Surrogate | available through `parametric_surrogate`; not run | not run |

The network routes of the coupled twin field are a planned phase of the framework
(Phase 53) and are reported here as open, not as measured. The cases of sections 9 to 13
were run on the finite-element route only.

### 2.3 Independent references

Each case has a closed form derived independently of the code and evaluated in the check
script: the rate-dependent plateau of single-system twinning (section 3), the tanh profile
and the energy of the double-well boundary (section 4.1), the exponential relaxation of a
strip under a held shear (section 4.2), the lever rule of a stress-free lamella (section 5)
and the time at which a nucleation threshold is reached in an elastic plate (section 6).
Section 7 has no closed form for the field problem; the constitutive update of that
section is verified in PINNACLE against the same point equations integrated with an
independent root finder. Section 8 compares the two classes with each other and each with
the lever rule of the twin, evaluated with the stress and the elastic constants of its
own run. Section 9 has the closed forms of the strip with a threshold (the limit of the
relaxation under a held load, the stress plateaus and the loop of a load cycle) and, for
the lamella plate, the stress of the volume-fraction law of section 8. Section 10
compares with the closed form of the strip of section 4 and with the lamella plate on a
mesh with every element divided, solved by the same code.

Two references are external. Section 11 compares with the single-crystal example of the
phase-field simulation of (liu 2018 integrated): the reported peak stress, the digitized
stress while the twin thickens, and the rate of the twin fraction that follows from the
twin shear; values in `data/extracted/mg_twin_liu2018_tables.csv`. Section 12 compares
with the measured stress-strain curve of the public data set of
(yaghoobi 2022 detwinning), with the twin area fractions that source reports from
SEM-DIC, and with the calibrated simulation of the same source, digitized from its
Fig. 4(a) (`data/extracted/mg4al_yaghoobi2022_fig4a_simulation.csv`). The data set is
not part of the repository.

### 2.4 Accuracy tiers and provenance

Accuracy tiers follow `PROJECT_GUIDELINES.md` section 5: tier 1 is a consistency check
within the code, tier 2 agreement with an independent numerical or closed-form solution,
tier 3 agreement with a published result, tier 4 agreement with experiment. The cases of
sections 3 to 10 are tier 2 or tier 1 as stated in each section. Section 11 is a tier 3
comparison in which two of three quantities agree. Section 12 is a tier 4 comparison and
a tier 3 comparison with the simulation of the same source; neither reaches agreement,
and both are stated as comparisons, not as validations. Every
parameter carries a provenance tag: `reported_table`, `reported_text`, `digitized`,
`derived`, `assumed`; a quantity the source does not give is `unavailable`. Values tagged
`reported_table` were read from the cited table in the full text or, where stated, from
an input file of the data set of the source; the literature survey behind section 1 was
not read in full text. Digitized values carry their reading uncertainty in the header of
the file they are stored in.

### 2.5 Hardware and revisions

Compute host rocm-server (AMD Ryzen AI Max+ 395, 16 cores), CPU only, float64; NumPy
backend for the phase-field cases, Torch (CPU) for the crystal-plasticity cases; one
process with four threads per run. PINNACLE branch `feat/twin-boundary-fracture`:
sections 3 to 6 were first run in a cloud container at `b91fd9b` to `4d9df0f` and rerun
on the host at `804574a` with the same numbers (ledger row `twin-verify-804574a`); the
phase-field cases of sections 4 to 6 were run once more at `44b5a40`, again with the same
numbers, to obtain the stress-strain curves; sections 4.1 and 7 are from `44b5a40`. Wall
times are those of the host. The four runs of section 8 were made one after the other on
a workstation (Intel Core i9-9980HK, one process with two threads) at `ab1213d`, so that
their wall times can be compared with each other; they are not comparable with the host
times of Table 36.

The cases of sections 9 to 13 were made at later revisions of the same branch, each named
with its result in the table below; a run keeps the revision it was made with. The
current revision of the branch is `5ee59a4`. All of these runs are on the CPU at
float64 in one process.

| Cases (section) | Machine, threads, backend | PINNACLE revision |
|---|---|---|
| A2b, A12b: threshold of boundary motion (9) | workstation, two threads, NumPy | working tree that became `f8bc34f` (Phase 65) |
| Lamella plate on second-order elements (10) | workstation, four threads, NumPy | `f8bc34f` (Phase 66); the strip values of Table 17 are those of the example decks of the framework and their mesh study |
| A4c: twin from a nucleus (11) | compute host, five threads, NumPy | `5332ae7` (Phase 71) |
| A7 with the Taylor law: the run on 512 elements and the diagnostic runs (12) | workstation, two threads, Torch | the run on 512 elements at the working tree that became `4e002ab` (Phase 67), the diagnostic runs at `4e002ab`, the one with the formation barrier at the working tree that became `efdf750` (Phase 68) |
| A7 with the law of the source: 64 and 512 elements (12) | workstation, two threads, Torch | `05f09c3` (Phase 70) |
| A7 with the law of the source: 1,728, 4,096 and 13,824 elements (12) | compute host, eight threads, Torch | a copy of the source tree that became `05f09c3` (Phase 70) |
| A6: single crystal with free end faces (13) | workstation, three threads, Torch | `5ee59a4` (Phases 73 and 74) |
| A6: bars with held end faces (13) | compute host, six threads, and workstation, Torch | working trees between `05f09c3` (Phase 70) and `5ee59a4`; the runs with the forest storage at a copy of the tree with Phases 72 and 73 |

The workstation ran other jobs beside the runs of sections 9 and 10 and the run of
section 12 with the Taylor law on 512 elements, and its wall times include that load;
the wall times of the two machines are not comparable with each other.

## 3. Twin volume fraction in the crystal-plasticity law

### 3.1 Purpose

The cheapest twin model: it must give the twin plateau of the stress-strain curve, the
twin fraction against strain, the reversal of twinning when the load reverses, and the
tension-compression asymmetry of a twinning crystal. Case A3 of `docs/17` tests these on a
single crystal in the one orientation that has a closed form.

### 3.2 Governing equations

The twin systems are appended to the slip systems of the finite-strain law
($F = F^e F^p$, $L^p = \sum_\alpha \dot\gamma_\alpha\, s_\alpha \otimes n_\alpha$). A twin
system $\beta$ with resolved shear stress $\tau_\beta$ in the twinning sense shears at

$$
\dot\gamma_\beta = \dot\gamma_0 \left(\frac{\tau_\beta}{g_\beta}\right)^{n}
\left\langle 1 - \frac{f}{f_{max}} \right\rangle \quad (\tau_\beta > 0), \qquad
\dot f_\beta = \frac{\dot\gamma_\beta}{\gamma_{tw}},
$$

where $f = \sum_\beta f_\beta$ is the twinned fraction and $\gamma_{tw}$ the twinning
shear. A stress in the opposite sense does not twin; with a detwinning resistance it
shrinks an existing twin. The resistance $g_\beta$ is a growth resistance, optionally
raised by a nucleation barrier that fades linearly while the fraction of the variant
grows to a small value $f_0$. The lattice of the twinned volume is not reoriented
(section 15).

For a crystal pulled along c the six $\{10\bar12\}$ variants have the same Schmid factor
$m$ and share the plastic strain rate, which gives the closed form

$$
\sigma = \frac{g}{m} \left(\frac{\dot\varepsilon}{6\, m\, \dot\gamma_0}\right)^{1/n}
(1 - f)^{-1/n}, \qquad
f = \frac{\ln(1+\varepsilon) - \sigma/E_c}{\gamma_{tw}\, m},
$$

with $E_c = C_{33} - 2C_{13}^2/(C_{11}+C_{12})$. In compression along c the twin systems
see a stress in the anti-twinning sense and stay inactive.

### 3.3 Parameters

**Table 2.** Parameters of case A3 (`data/extracted/mg4al_yaghoobi2022_tables.csv`).

| Quantity | Value | Provenance |
|---|---|---|
| $C_{11}$, $C_{12}$, $C_{13}$, $C_{33}$, $C_{44}$ | 59,400, 25,610, 21,440, 61,600, 16,400 MPa | `reported_table`, (yaghoobi 2022 detwinning) Table 1 (pure Mg) |
| initial slip resistance, basal / prismatic / pyramidal $\langle c+a\rangle$ | 5 / 45 / 70 MPa | `reported_table`, Table 3 (Mg-4Al, calibrated there) |
| twin growth and detwinning resistance | 16 MPa | `reported_table`, Table 3 |
| twin nucleation resistance, $f_0$ | 21 MPa, 0.005 | `reported_table`, `reported_text` |
| $c/a$ | 1.624 | `assumed` (pure Mg); gives $\gamma_{tw} = 0.1289$, the source states 0.129 |
| $\dot\gamma_0$, $n$ | $10^{-3}$ /s, 20 | `assumed`; the source model is rate independent |
| slip hardening | none | `assumed`; the saturation hardening of the source was not a hardening law of `dislocation_density_cp` when the case was run. It is an option since Phase 70 (`hardening_law = saturation`, section 12) and is not used in case A3 |

The nucleation pair has another meaning in the source (a resistance of a twin-free grain
and a parameter of its twinning rule); the values are taken over, the rule is PINNACLE's.
The twin operations of the source, as read from its material routine for case A7, are
given in section 12.2.
From these, $m = 0.4990$ and $E_c = 50{,}785$ MPa.

### 3.4 Cases and results

A bar of $2\times1\times1$ mm, two elements, displacement control at $10^{-3}$ /s in steps
of $5\times10^{-4}$ strain. Decks (`decks/twin/`): `A3_mg_c_tension_cycle.i` (tension to
1 %, return to zero strain), `A3_mg_c_compression.i` (compression to 0.5 %),
`A3_mg_c_tension_cycle_nucleation.i` (as the first, with the nucleation resistance).

**Table 3.** Case A3, PINNACLE against the closed form. Tier 2.

| Deck | Quantity | PINNACLE | Closed form | Deviation |
|---|---|---|---|---|
| tension cycle | stress at 0.5 % | 30.483 MPa | 30.463 MPa | +0.07 % |
| tension cycle | twin fraction at 0.5 % | 0.06824 | 0.06821 | +0.04 % |
| tension cycle | stress at 1 % | 30.607 MPa | 30.595 MPa | +0.04 % |
| tension cycle | twin fraction at 1 % | 0.14537 | 0.14532 | +0.03 % |
| tension cycle | stress at 0.5 % on the return | $-30.32$ MPa | $-30.36$ MPa | $-0.12$ % |
| tension cycle | twin fraction at the end of the return | 0.0099 | 0.0098 for the plastic strain left | |
| compression | largest twin fraction | 0 | 0 | exact |
| compression | stress at $-0.2$ % | $-101.16$ MPa | $-101.67$ MPa (elastic) | $-0.5$ % |
| compression | flow stress at $-0.5$ % | $-160.7$ MPa | not derived | |
| nucleation | peak stress, steps of $5\times10^{-4}$ | 37.38 MPa | below 39.84 MPa | $-6.2$ % |
| nucleation | peak stress, steps of $6.25\times10^{-5}$ | 39.04 MPa | below 39.84 MPa | $-2.0$ % |

![A3](../../figures/twin/A3_mg_c_axis.png)

**Figure 1.** Case A3. Stress and twin fraction against strain for a magnesium crystal
loaded along its c axis: tension with return, compression, and tension with the
nucleation resistance; lines of the closed form where one exists.

The plateau and the twin fraction follow the closed form to about one part in a thousand,
with three Newton iterations per step and no cutback. On the return the twins shrink at
the same stress in the opposite sense; at zero total strain the bar is at $-32$ MPa, a
plastic strain of 0.06 % and a twin fraction of 0.0099 remain, and the fraction never
becomes negative. In compression the crystal stays elastic to 0.25 % strain and then
yields by pyramidal $\langle c+a\rangle$ slip, the only family with a resolved stress, at
160.7 MPa: against 30.5 MPa in tension this is the asymmetry of a twinning crystal, a
factor of 5.3 in the flow stress.

### 3.5 What to expect when the parameters change

- **Growth resistance.** The plateau stress is proportional to it; the twin fraction at a
  given strain does not change (it is fixed by the kinematics, $\varepsilon^p = \gamma_{tw} m f$).
- **Rate exponent and reference rate.** They enter through
  $(\dot\varepsilon/(6 m \dot\gamma_0))^{1/n}$: with $n = 20$ a tenfold strain rate raises
  the plateau by 12 %. The source model is rate independent, so $n$ is a numerical
  parameter here.
- **Nucleation resistance.** It adds a peak before the plateau. The resistance falls
  within the step in which twinning starts, so the computed peak depends on the load step
  (37.4 MPa with steps of $5\times10^{-4}$, 39.0 MPa with $6.25\times10^{-5}$). It is a
  softening: in a field solve it localizes twinning into bands and makes the result mesh
  dependent without a length scale. It is off by default. With
  `twin_nucleation_lagged = true` (Phase 68, used in section 12) the barrier is taken at
  the twin fraction of the start of the load step and is released one load step after the
  twin has formed.
- **Detwinning resistance.** Without it twins do not shrink on reversal.
- **Twin fraction near one.** The factor $(1-f)^{-1/n}$ raises the stress as the crystal
  fills with twin. The hardening that the reoriented twin produces after exhaustion is not
  in the law.

### 3.6 Cost

The three decks take 13 s together on the host. The law costs one crystal-plasticity
update with six more systems (24 instead of 18); no field is added.

## 4. The twin phase field: a boundary at rest and under shear

### 4.1 Purpose

The phase-field class resolves the boundary, so the first questions are whether the
boundary has the profile, width and energy of its free energy on the mesh density the
study can afford, and whether it moves at the rate the model states when a stress acts on
it. Cases A1 and A2 of `docs/17`.

### 4.2 Governing equations

One order parameter $\eta$ (0 parent, 1 twin) and the displacement $u$ at small strain,
the common form of (liu 2018 integrated) and (hu 2026 microcrack), restated:

$$
\psi = \tfrac12 (\varepsilon - \varepsilon^*) : C : (\varepsilon - \varepsilon^*)
+ W \eta^2 (1-\eta)^2 + \tfrac{\kappa}{2} |\nabla\eta|^2, \qquad
\varepsilon^* = h(\eta)\, \gamma_{tw}\, \mathrm{sym}(m \otimes n), \quad h = 3\eta^2 - 2\eta^3,
$$

$$
\nabla\cdot\sigma = 0, \qquad
\frac{\partial\eta}{\partial t} = -L \left[ \frac{\partial\psi}{\partial\eta} - \kappa \nabla^2\eta \right].
$$

$n$ and $m$ are the twin-plane normal and the shear direction. The elastic part of the
driving force is $h'(\eta)\, \sigma : \varepsilon_0$ with
$\varepsilon_0 = \gamma_{tw}\,\mathrm{sym}(m\otimes n)$: the resolved shear stress on the
twin system times the twinning shear. The stiffness is isotropic and equal in parent and
twin. A flat boundary has

$$
\eta(y) = \tfrac12 \left[ 1 - \tanh\frac{y - y_0}{2\delta} \right], \quad
\delta = \sqrt{\frac{\kappa}{2W}}, \quad
\Gamma = \frac{\sqrt{2\kappa W}}{6}, \quad
v = 6 L \delta\, \gamma_{tw}\, \tau,
$$

half-width, energy per unit area, and velocity under a resolved shear stress $\tau$.
PINNACLE solves $u$ and $\eta$ in one Newton iteration per time step with the consistent
tangent of both rows.

### 4.3 Parameters

Both cases use one strip with dimensionless verification values (`assumed`; none is a
material value): height $H = 1$, twin plane normal to $y$, $\gamma_{tw} = 0.1$ along $x$,
shear modulus $\mu = 1$ ($E = 2.6$, $\nu = 0.3$), $W = 1$, $\kappa = 8\times10^{-4}$
($\delta = 0.02$, $\Gamma = 6.667\times10^{-3}$), $L = 10$. The lower 30 % is twin. Mesh
$1\times200$ linear elements, four per half-width; second-order backward differences.

### 4.4 Cases and results

**Case A1, boundary at rest** (`decks/twin/A1_twin_boundary_at_rest.i`). The top face is
held at $U = \gamma_{tw} T_0 = 0.03$, the shear of a stress-free twin of thickness
$T_0 = 0.3$, so nothing drives the boundary. The boundary is seeded with twice its
equilibrium width and relaxes over 120 steps of 0.025.

**Table 4.** Case A1 at $t = 3$. Tier 2.

| Quantity | PINNACLE | Closed form | Deviation |
|---|---|---|---|
| largest difference of the profile | $1.4\times10^{-4}$ | 0 | |
| width between $\eta = 0.9$ and $\eta = 0.1$ | 0.087993 | $2\delta\ln 9 = 0.087889$ | +0.12 % |
| energy per unit area | $6.6703\times10^{-3}$ | $6.6667\times10^{-3}$ | +0.054 % |
| largest increase of the energy in a step | 0 | $\le 0$ | |
| position of the boundary | 0.30000 | 0.3 | below $10^{-5}$ |
| largest mean shear stress over the run | $5\times10^{-10}$ | 0 | |

![A1](../../figures/twin/A1_twin_boundary_at_rest.png)

**Figure 2.** Case A1. Left: seeded profile (dotted), closed form (line), PINNACLE at
$t = 3$ (points). Middle: difference from the closed form. Right: energy per unit area of
the boundary against time. The strip is free of stress, so the case has no stress-strain
curve.

*The same boundary on the network routes.* A boundary at rest is free of stress, so the
transformation strain drops out and the order parameter is the stationary state of the
double-well energy on a line. This is the part of the twin field the network
executioners of PINNACLE take without a change: `pf_pinn_stationary` fits a network
(three layers of 32 neurons) to the seeded profile and trains it on the stationary
residual, and `pf_pinn_fem_hybrid` uses such a network as the starting state of a Newton
solve of the finite-element equations (decks
`decks/twin/A1_twin_boundary_at_rest_pinn.i` and `..._pinn_fem.i`, 200 elements, three
seeds of the network each; the settings are those of the framework's stationary
examples and were not tuned). The network alone gives the profile within
$1.1\times10^{-4}$ to $4.1\times10^{-4}$, depending on the seed, and the width 0.17 to
0.24 % high; followed by Newton the profile is within $1.8\times10^{-4}$ to
$1.9\times10^{-4}$ for every seed and the width 0.11 to 0.19 % high. The energy is
0.052 % high in all six runs, as on the finite-element route (Table 4): it is evaluated
on the same elements. The place of the boundary is not that of the seeded profile: it
ends at 0.319 to 0.352 instead of 0.3, in another place for each seed, and Newton keeps
the place the network left. A stationary problem does not fix the place of a boundary
far from both ends, and the path of an optimizer is not the relaxation in time, which
holds the boundary at 0.30000. A network thus gives the shape of a twin boundary and
not its place, which in the plates of sections 5 to 7 follows from the history of the
load. Tier 2; 7 to 10 s per run on the workstation.

**Case A2, boundary under a held shear** (`decks/twin/A2_twin_boundary_shear_strip.i`).
The top face is displaced by $U = 0.05$ and held. The shear stress is uniform,
$\tau = \mu (U - \gamma_{tw} T)/H$ with $T$ the twin thickness, and drives the boundary
into the parent until the twin shear takes the whole displacement:

$$
T(t) = \frac{U}{\gamma_{tw}} - \left(\frac{U}{\gamma_{tw}} - T_0\right) e^{-t/t_r}, \qquad
t_r = \frac{H}{6 L \delta \mu \gamma_{tw}^2} = 83.3 .
$$

The case of `docs/17` is stated for a constant stress; the held displacement tests the
same velocity law at every stress between the first and the last step. 60 steps of 2.

**Table 5.** Case A2. Tier 2.

| Quantity | PINNACLE | Closed form | Deviation |
|---|---|---|---|
| twin thickness after the first step ($t = 2$) | 0.305676 | 0.304743 | +0.31 % |
| twin thickness at the end ($t = 120$) | 0.452866 | 0.452614 | +0.06 % |
| largest difference over the run | 0.00093 | 0 | 0.31 % of the thickness |
| largest increase of the free energy in a step | $-1.1\times10^{-8}$ | $\le 0$ | |
| Newton iterations per step | 4 at most | | |

![A2](../../figures/twin/A2_twin_boundary_shear_strip.png)

**Figure 3.** Case A2. Twin thickness against time, PINNACLE and closed form, and their
difference.

The difference is largest in the first step and decays: the seeded profile is the
equilibrium profile sampled on the mesh and adjusts once.

### 4.5 What to expect when the parameters change

- **Interface width against the mesh.** With four linear elements per half-width the
  energy is 0.05 % high and the velocity law holds to 0.3 %. The magnesium plates of
  sections 5 to 7 use 1.5 to 2 elements per half-width; their results are compared with
  integral quantities (the lever rule), and where the field on the boundary is the result
  a finer mesh or a second-order element is required (Part VII, section 4.5): the mesh
  effect found there on a boundary inclined to the mesh is an effect of the linear
  element (section 10).
- **$W$ and $\kappa$ together.** $\delta = \sqrt{\kappa/2W}$ and
  $\Gamma = \sqrt{2\kappa W}/6$: widening the boundary at fixed barrier raises its energy
  in proportion. A deck that widens the boundary to fit the mesh carries a boundary energy
  far above the physical one unless the barrier is lowered with it (section 5.3).
- **Mobility.** The velocity is proportional to $L\delta$: at fixed mobility a wider
  boundary moves faster under the same stress.
- **Time step.** The profile relaxes in a time of order $1/(LW)$. With steps of 2.5 times
  that, the second-order scheme overshoots in case A1 and the energy rises by
  $1.6\times10^{-4}$ of its value in one step before the run settles on the same end
  state. A run in which the profile itself relaxes needs steps below $1/(LW)$; a run that
  starts from the equilibrium profile (case A2) does not meet this.

### 4.6 Cost

3 s each on the host (402 nodes, 120 and 60 steps).

## 5. A twin lamella in a magnesium plate

### 5.1 Purpose

The first case with a crystal: the twin plane and the transformation strain are computed
from the lattice, the plane is inclined to the mesh, and the lamella has to thicken by
the amount the applied elongation asks for. It is the first step of case A4 of `docs/17`
(a lamella from a seed with a tip); a through-thickness lamella has no tip. A twin that
grows out of a nucleus and crosses the crystal is the case of section 11.

### 5.2 Governing equations

Those of section 4.2. A stress-free lamella of volume fraction $f$ lengthens the plate by
$f\, \varepsilon_{0,yy} H$, so the fraction that removes the stress at an elongation $U$
is the lever rule

$$
f = \frac{U}{H\, \varepsilon_{0,yy}}, \qquad \varepsilon_{0,yy} = \gamma_{tw}\, m_y n_y .
$$

### 5.3 Parameters

A $40\times60$ µm plate in plane strain of one magnesium crystal with its c axis along
$y$; a $\{10\bar12\}$ lamella 12 µm thick through the center, with plane normal
$(0.684, 0.729)$ computed from the crystal, 43° from the $x$ axis; $\varepsilon_{0,yy} =
0.0643$. Bottom face fixed, top face moved along $y$ and free along $x$, sides free.

**Table 6.** Parameters of the magnesium lamella.

| Quantity | Value | Provenance |
|---|---|---|
| $C_{11}$, $C_{12}$ | 63.5, 25.9 GPa | `reported_table`, (hu 2026 microcrack) Table 1 |
| Young modulus, Poisson ratio | 48,490 MPa, 0.2897 | `derived`: isotropic solid with $\mu = (C_{11}-C_{12})/2$, $\lambda = C_{12}$, as in that paper |
| twin shear | 0.1289 | `derived` from $c/a = 1.624$ (`assumed`, pure Mg) |
| barrier $W$ | 8.85 MJ/m³ | `reported_table`, same table; the normalization of the double well of the paper was not compared, so the value is an order of magnitude (`assumed`) |
| mobility $L$ | 0.56 /(MPa s) | `reported_table`, same table |
| gradient coefficient $\kappa$ | 39.8 MPa µm² | `assumed`: $\delta = 1.5$ µm, resolved by 1 µm elements |
| plate, lamella, load | | `assumed` |

With these values the boundary energy is $\sqrt{2\kappa W}/6 = 4.4$ J/m², far above a
coherent twin boundary of magnesium. That is the price of resolving the boundary with
1 µm elements at the barrier of the source, and it is why the result is compared with the
lever rule and not with a measured twin thickness.

### 5.4 Cases and results

Deck `decks/twin/A4_mg_twin_lamella_thickening.i`. The top starts at 0.90 µm, the
elongation of the seeded lamella, rises by 0.50 µm in 3 s and is held for 1 s. Mesh
$40\times60$ linear elements, 80 steps of 0.05 s, backward Euler.

**Table 7.** Seeded lamella against the lever rule. Tier 2.

| Quantity | PINNACLE | Lever rule | Deviation |
|---|---|---|---|
| twin fraction after the first step | 0.2414 | 0.2354 | +2.6 % |
| twin fraction at the end of the ramp ($t = 3$ s) | 0.3537 | 0.3627 | $-2.5$ % |
| twin fraction at the end ($t = 4$ s) | 0.3546 | 0.3627 | $-2.2$ % |
| smallest $\eta$ within 3 µm of the mid-plane | 0.860 | 1 | |
| largest $\eta$ more than 20 µm from the mid-plane | 0.005 | 0 | |
| steps not converged | 0 of 80 | | |
| Newton iterations per step | 9 at most | | |

![A4](../../figures/twin/A4_mg_twin_lamella_thickening.png)

**Figure 4.** Seeded lamella. Left: $\eta$ at $t = 4$ s, with the seeded lamella dashed.
Middle: twin fraction against time, PINNACLE and lever rule. Right: mean axial stress of
the plate against its mean axial strain.

The lamella keeps its plane and thickens while the plate is stretched, and stops when the
top is held. The fraction stays 2 to 3 % below the lever rule: the boundaries need a
stress to move, and the ends of the lamella carry boundary energy. The stress-strain
curve shows what that stress is. After the first two steps, in which the seeded profile
relaxes (the plate is at $-33$ and $-5$ MPa), the plate elongates from 1.5 % to 2.3 %
strain at a mean axial stress of 2.4 to 5.7 MPa: a twin plateau, set by the mobility and
the elongation rate, below 1 % of the stress an elastic plate would carry at that strain
(about 1,000 MPa). The
thickening is not uniform: where the lamella meets the left face near the top it widens
toward the top, because the top face is kept flat.

### 5.5 What to expect when the parameters change

- **Mobility against the loading rate.** The stress on the plateau is the stress that
  moves the boundary at the rate the elongation asks for; by $v = 6L\delta\gamma_{tw}\tau$
  it is inversely proportional to $L\delta$. With the mobility lowered from 0.56 to
  0.03 /(MPa s) and a rate of 1 µm/s (the plate of section 7 and of Part VII) the twin
  no longer follows the load and the plate reaches 200 MPa.
- **A threshold of boundary motion.** The law of this section has none, so the plateau
  falls with the loading rate. With the threshold of section 9, set from the growth
  resistance of the constitutive law, the same plate thickens at 32.5 MPa.
- **Elongation.** The twin fraction follows the lever rule; the plane of the lamella does
  not change.
- **Boundary conditions.** A face that is fixed in both directions blocks the twin shear;
  the elastic energy concentrates where the lamella meets it (Part VII, section 4).

### 5.6 Cost

52 s on the host (2,501 nodes, 80 steps, three unknowns per node).

## 6. Nucleation of the twin at a boundary band

### 6.1 Purpose

A twin that is not seeded has to appear where and when a criterion says. The second step
of case A4 tests a stochastic nucleation law driven by the stress, and it found the limit
that decides what a resolved twin field can be used for.

### 6.2 Governing equations

Nuclei are Poisson events over the elements. Per element of volume $V$ and step
$\Delta t$ the probability is

$$
p = 1 - \exp(-I\, s\, \Delta t\, V), \qquad
s = r(x) \left( \frac{\max(G, 0)}{G_0} \right)^{m}, \qquad G = \sigma : \varepsilon_0 ,
$$

with $r = 1$ in a band 3 µm wide along $y = 30$ µm, which stands for a grain boundary,
and 0 elsewhere. $G$ is the resolved shear stress on the twin system times the twinning
shear, reported by the kernel that drives the order parameter. A nucleus is a plate on the
twin plane, held for a short time by a penalty and then left to the kinetics. Before the
event the plate is elastic and $G$ rises at $\varepsilon_{0,yy}\, E/(1-\nu^2)\, \dot U/H$.

### 6.3 Parameters

The plate, elasticity, barrier, mobility and $\kappa$ of section 5, without a twin,
pulled at 0.5 µm/s from zero ($G$ rises at 28.37 MPa/s). Rate density
$I = 0.005$ /(µm² s) and exponent $m = 20$; nucleus 12 µm thick, held 0.3 s by a penalty
of 40 MPa; threshold $G_0 = 40$ MPa. All `assumed`. The threshold is set by the mesh
(section 6.4): it is a resolved shear stress of 310 MPa and not a twinning stress of
magnesium.

### 6.4 Cases and results

Deck `decks/twin/A4_mg_twin_nucleation_at_boundary.i`, 60 steps of 0.05 s, cut around the
event, `[Global] seed = 0`.

**Table 8.** Nucleation at a boundary band. Tier 2 for the time of the threshold and the
lever rule; the event itself is one draw of a stochastic law.

| Quantity | PINNACLE | Reference |
|---|---|---|
| threshold reached | | $t = 1.410$ s (closed form) |
| step with the first event starts at | $t = 1.775$ s | after 1.410 s |
| driving force at the event over the threshold | 1.26 | above 1, of order 1 |
| largest $\eta$ before the event | 0 | 0 |
| events in the run | 1 | |
| mid-plane of the lamella meets the band at | $x = 29.1$ µm | on the band |
| twin fraction at the end ($t = 2.069$ s) | 0.2703 | lever rule 0.2680 (+0.9 %) |
| steps not converged | 0 of 60 | |

![A4N](../../figures/twin/A4_mg_twin_nucleation_at_boundary.png)

**Figure 5.** Nucleation. Left: $\eta$ at the end; the light band is where nuclei may
form. Middle: twin fraction against time with the lever rule, the time at which the
threshold is reached and the event. Right: mean axial stress against mean axial strain,
with the elastic plate dotted: the stress drops when the lamella forms.

The event falls after the threshold and not far above it: with $m = 20$ the rate rises by
a factor of 100 for a quarter more driving force. When the plate forms, the stress drops
and the fraction jumps to the lever rule, then follows it.

**The scale limit of a resolved nucleus.** The first version of this case used a nucleus
8 µm thick and a threshold of 12 MPa (a resolved shear stress of 93 MPa). The event then
came at an elongation of 0.18 µm, while a plate of that thickness needs 0.70 µm to be
free of stress. The held nucleus put the plate under strong compression, and after the
hold the twin did not stay a lamella: over 40 % of the nodes ended with $\eta$ between 0.3
and 0.7. A four times higher barrier did not change that. The cause is the scale: a
nucleus has to be at least two boundary widths thick (12 µm on 1 µm elements), so the
elongation it needs is a property of the mesh, and the threshold has to be placed where
the load is close to that elongation. A threshold equal to a twinning stress of magnesium
(some 10 MPa resolved) needs a boundary of physical width, hence elements of nanometers,
which is not a grain-scale run. For polycrystal cases the consequence is a division of
labor: the resolved twin field carries the growth and the boundaries of twins that exist,
with nucleation thresholds scaled to the mesh; where the twinning stress itself is the
result, the twin fraction of the constitutive law (section 3) is the model.

### 6.5 What to expect when the parameters change

- **Threshold and exponent.** The event comes after the threshold is reached; a higher
  exponent narrows the spread of event times above it.
- **Rate density, element size and time step.** They enter through $I\,\Delta t\,V$; the
  expected number of events per volume and time is mesh independent, the single draw is
  not.
- **Seed.** `[Global] seed` moves the event in time and place; it is stated with the
  result.
- **Nucleus thickness.** Below two boundary widths the nucleus does not survive as a
  lamella; above it the elongation at which it is stress-free grows in proportion.

### 6.6 Cost

72 s on the host; the steps around the event are cut down to 0.003 s.

## 7. Slip beside the twin

### 7.1 Purpose

A twin that is blocked builds a stress that a real crystal relaxes by slip, and inside the
twin the slip systems are those of the reoriented lattice. Until PINNACLE Phase 59 the
twin field was elastic. This section reports what slip changes in the twin and in the
stress-strain curve of a lamella plate; what it changes in the damage is in Part VII,
section 5.

### 7.2 Governing equations

The stress of section 4.2 loses a plastic strain,
$\sigma = C : (\varepsilon - \varepsilon^*(\eta) - \varepsilon^p)$, with

$$
\dot\varepsilon^p = \sum_{\mathcal L} w_{\mathcal L}(\eta) \sum_{a} \dot\gamma_a\,
\mathrm{sym}(s_a \otimes n_a), \qquad
\dot\gamma_a = \dot\gamma_0\, \mathrm{sign}(\tau_a) \left(\frac{|\tau_a|}{g_a}\right)^{n},
\qquad
\dot g_a = h_0 \left(1 - \frac{g_a}{g_s}\right)^{a} \sum_b q_{ab} |\dot\gamma_b| .
$$

$\mathcal L$ runs over two lattices: the parent with weight $1 - h(\eta)$ and the twin
with weight $h(\eta)$, whose slip systems are those of the parent turned by the half turn
about the twin plane, $Q = 2 n n^T - I$. In the diffuse boundary both lattices slip in
proportion to their weight. This mixture rule is a choice of the implementation; how the
published models weight the two lattices was not compared. The slip of a time step is
integrated by backward Euler at every quadrature point, where the stress is the minimum
of a convex potential, inside the Newton iteration that solves the fields, with the
consistent tangents to the strain and to the order parameter. The twin row reads the
stress that slip leaves.

### 7.3 Parameters

The lamella plate of Part VII (case B7a: the plate of section 5 with a lamella 8 µm
thick, $\delta = 2$ µm, mobility 0.03 /(MPa s), top face pulled at 1 µm/s from the
stress-free elongation of the seeded twin, 24 steps of 0.05 s, with a damage field) and
the slip set of Table 9.

**Table 9.** Slip parameters of case B7b.

| Quantity | Basal | Prismatic | Pyramidal $\langle c+a\rangle$ | Provenance |
|---|---|---|---|---|
| initial resistance, MPa | 5 | 45 | 70 | `reported_table`, (yaghoobi 2022 detwinning) Table 3 |
| hardening modulus $h_0$, MPa | 7,000 | 12,000 | 10,000 | `reported_table`, same table |
| saturation resistance $g_s$, MPa | 20 | 97 | 150 | `reported_table`, same table |
| exponent $a$ | 1 | 1 | 2 | `reported_table`, same table |
| latent ratio $q$ | 1 | | | `reported_text`, same source |
| $\dot\gamma_0$, $n$ | $10^{-3}$ /s, 20 | | | `assumed` |

The source calibrated these values in a finite-strain code on a polycrystal with a twin
fraction per grain; their use in a small-strain model with a resolved twin is `assumed`.

### 7.4 Cases and results

Deck `decks/twin/B7b_mg_twin_lamella_slip_damage.i` against
`decks/twin/B7a_mg_twin_lamella_damage.i`, the same plate without slip.

**Table 10.** The lamella plate with and without slip. Tier 2 (consistency with the limit
without slip; the constitutive update itself is verified in PINNACLE against an
independent integration of the point equations to $10^{-6}$).

| Quantity | With slip | Without slip |
|---|---|---|
| twin fraction, first step → end (3.175 % strain) | 0.182 → 0.384 | 0.182 → 0.403 |
| mean axial stress at the end | 193.0 MPa, rising | 206.8 MPa, past a peak of 208.7 MPa at 2.84 % |
| largest accumulated slip | 0.29, where the lamella meets the fixed face | |
| mean accumulated slip: plate / middle of the twin / at the boundaries / far from the twin | 0.0071 / 0.0061 / 0.0096 / 0.0044 | |
| plastic work at the end | 1,200 MPa µm² | |
| elastic energy at the end | 1,680 MPa µm² | 2,170 MPa µm² |
| steps converged | 24 of 24 | 24 of 24 |
| Newton iterations per step, at most | 8 | 6 |

![B7b](../../figures/twin/B7b_mg_twin_lamella_slip_damage.png)

**Figure 6.** The lamella plate with slip. From the left: $\eta$ at the end; accumulated
slip at the end (color scale cut at 0.1); damage with and without slip; mean axial stress
(lines) and largest damage (dashed) against the mean axial strain, with and without slip.

Slip is largest beside the twin boundaries (0.0096 against 0.0061 in the middle of the
twin and 0.0044 far from it) and reaches 0.29 where the lamella is blocked by the fixed
face. It takes a part of the strain the twin would take, so the lamella thickens 5 % less,
and the plate carries 7 % less stress at the end of the path (193.0 against 206.8 MPa). The two stress-strain
curves start alike: at 1.3 % strain the lamella is nearly stress-free and nothing has
slipped.

### 7.5 What to expect when the parameters change

- **Hardening.** It sets how much slip relaxes. With the source's hardening basal slip
  saturates at 20 MPa after a slip of about 0.01. The PINNACLE example of the same kind
  of plate uses slow demonstration hardening (moduli 50, 200, 200 MPa) and a 12 µm
  lamella; there the twin fraction at the end is 0.37 against 0.40 and the stress 172 MPa
  against a peak of 211 MPa.
- **Rate.** $\dot\gamma_0$ is a rate per unit time, so the result depends on the loading
  rate and on the time step; backward Euler resolves a large slip increment without
  failure but with first-order error.
- **Rate exponent.** A high exponent makes a full Newton step of the field solve
  overshoot; the deck uses the line search of the executioner.
- **Slip in the twin lattice.** With `twin_slip = false` the twin slips on the parent's
  systems; the difference was not measured on this plate.

### 7.6 Cost

72 s with slip against 39 s without on the host: the stress update at 9,600 quadrature
points in every assembly, and two more Newton iterations per step.

## 8. The two classes on one crystal

### 8.1 Purpose

The two model classes of this part were verified separately, each against its own closed
form. The literature survey found no comparison of the two on one crystal with the cost
of each (`docs/17` section 7, case A12). This section makes it on the magnesium crystal
of sections 5 and 6: do the classes give the same twin fraction and the same stress, and
what does each cost? The case was posed on the crystal of the micropillar tests (case
A5), which has not been run; the values of those tests are `unavailable`.

### 8.2 What is compared

The volume-fraction law of section 3.2 and the twin phase field of sections 4.2 and 6.2
describe the same twin system. Both read the twin plane, the shear direction and the
shear $\gamma_{tw} = 0.1289$ of the $\{10\bar12\}$ mode from the crystal library, and for a
load along c both lengthen the crystal by $\gamma_{tw} m = 0.0643$ per unit twin fraction
($m$ the Schmid factor). A twin fraction $f$ therefore follows the same lever rule in
both,

$$
f = \frac{\varepsilon - \varepsilon^{e}}{\gamma_{tw}\, m},
$$

with the elastic strain $\varepsilon^e$ from the stress of the run and its own elastic
constants. The classes differ in what resists the twin (Table 11).

**Table 11.** The two classes as compared.

| | Volume-fraction law (class V) | Twin phase field (class P) |
|---|---|---|
| twin systems | six $\{10\bar12\}$ variants | variant 1 of the same family |
| strain along c per unit twin fraction | 0.0643 | 0.0643 |
| elasticity | hexagonal constants of magnesium, `reported_table`, (yaghoobi 2022 detwinning) Table 1 | isotropic, $E = 48{,}490$ MPa, $\nu = 0.2897$, `derived` from (hu 2026 microcrack) Table 1 |
| resistance to twinning | critical resolved shear stress 16 MPa, `reported_table`, (yaghoobi 2022 detwinning) Table 3; rate law `assumed` | none for a boundary that exists under the viscous law of these runs (mobility `assumed`; with a threshold of boundary motion: section 9); a threshold of the driving force for a nucleus, `assumed` |
| kinematics | finite strain, three-dimensional elements | small strain, plane strain |
| the twin | a fraction at every point | a lamella with two boundaries |

### 8.3 Parameters

Magnesium pulled along c with no strain in the third direction, at
$8.33\times10^{-3}$ /s, the nominal rate of the plate of sections 5 and 6 (0.5 µm/s on
60 µm). Class V: the deck of section 3 with a monotonic load to 1.8 % strain in 36 steps
and both faces of the third direction held, once on two elements with uniform fields and
once on $60\times40\times1$ elements. Class P: the two decks of sections 5 and 6 without
a change. All other values are those of Tables 2 and 6 and of section 6.3.

### 8.4 Cases and results

Decks `decks/twin/A12_mg_c_tension_class_v.i`, `A12_mg_c_tension_class_v_plate.i`,
`A4_mg_twin_lamella_thickening.i` and `A4_mg_twin_nucleation_at_boundary.i`; script
`scripts/twin_a12_check.py`.

**Table 12.** The volume-fraction law against the twin phase field. Tier 2: each run
against the lever rule; the comparison between the classes is one of two models of the
same code, and no measurement enters.

| Quantity | Class V | Class P, seeded lamella | Class P, nucleation |
|---|---|---|---|
| stress while the twin grows | 35.0 to 36.2 MPa | 2.4 to 5.7 MPa | −50 to −38 MPa (nucleus held) |
| largest stress | 36.2 MPa | 5.7 MPa | 794.7 MPa, before the event |
| twin fraction at the end of the load | 0.2674 at 1.80 % | 0.3585 at 2.33 % | 0.2732 at 1.72 % |
| lever rule there | 0.2698 | 0.3611 | 0.2792 |
| deviation from the lever rule | −0.9 % | −0.7 % | −2.1 % |
| twin fraction at 1.72 % strain | 0.2557 | 0.2667 | 0.2732 |
| steps | 36 | 80 | 60 |
| wall time (workstation, two threads) | 7.7 s on two elements, 400 s on 2,400 | 141 s | 203 s |

![A12](../../figures/twin/A12_class_v_against_class_p.png)

**Figure 7.** Magnesium pulled along c: mean axial stress against strain over the whole
range (left) and below 60 MPa (middle), and twin volume fraction against strain (right),
for the volume-fraction law and the two phase-field runs. The dotted line is the
fraction of a twin that carries all the strain.

*Twin fraction.* Each run follows its lever rule within 2.1 %. At one strain (1.72 %)
the three fractions are 0.256, 0.267 and 0.273; the differences are the elastic strains
of three different stresses (36, 4 and −38 MPa). The classes agree in the kinematics of
the twin, as two models with the same twin shear and Schmid factor must.

*Stress.* The classes do not agree, and the cause is in the models. In class V the
plateau is the critical resolved shear stress over the Schmid factor
(16 MPa / 0.499 = 32 MPa), raised by the rate factor of the flow rule and by the held
third direction: an input read from a table. In class P with the viscous Allen-Cahn law
of these runs a boundary that exists moves
under any driving force, so the stress during growth is what the mobility needs at the
applied rate, 2 to 6 MPa here, and it falls with the rate. A nucleus needs the threshold
of the nucleation rule, a driving force of 40 MPa, which the elastic plate reaches at
622 MPa; the event comes at 795 MPa, and after it the stress is negative while the
nucleus is held (section 6.4). The volume-fraction law on the mesh of the plate gives the
stress of the two-element run within 0.03 MPa and its twin fraction within
$2\times10^{-6}$.

*Use.* The phase field with the viscous law answers where a twin is, on which plane and
how thick; its stress-strain curve is not that of the crystal. The volume-fraction law
answers at which stress the crystal twins and how much, and says nothing on where. A
measured single-crystal curve can be compared with the volume-fraction law at once, and
with the phase field only after a resistance to the motion of the boundary, or a mobility
and a nucleation rule calibrated on that curve, takes the place of the critical resolved
shear stress. Section 9 adds such a resistance: with the threshold of boundary motion set
from the 16 MPa of class V, the seeded lamella of this section thickens at 32.5 MPa
against 36.2 MPa of class V (tier 2). That threshold is a table value of a calibrated
model; no measured single-crystal curve has entered.

### 8.5 What to expect when the parameters change

- **Loading rate.** The class P stress during growth scales with the rate over the
  mobility (section 5.5); the class V plateau changes by the rate factor of the flow
  rule only (section 3.5). With the threshold of section 9 only the viscous part of the
  class P stress scales with the rate.
- **Load direction.** Along c all six variants of class V are driven and class P holds
  one. A load that favors one variant is the stricter comparison of the stress.
- **Nucleation threshold.** It is set by the mesh (sections 6.3 and 6.4), so the stress before the
  event in class P is a property of the resolution and not of magnesium.
- **Mobility, barrier, boundary width of class P.** They are demonstration values
  (`assumed`); every class P stress of Table 12 follows from them.

### 8.6 Cost

As a material point the volume-fraction law takes 7.7 s for the curve. On the mesh of
the plate it takes 11 s per step, against 1.8 and 3.4 s per step of the two phase-field
runs. The work per element differs: the class V run is three-dimensional (15,006
unknowns, 18 slip and twin systems per point, a consistent tangent by automatic
differentiation in PyTorch), the class P runs are two-dimensional (7,503 unknowns, one
variant, NumPy). Where the twin fraction and the stress of a crystal or a polycrystal
are asked for, the volume-fraction law needs no mesh finer than the grains; the phase
field is paid for where the boundary itself is the result.

## 9. A threshold of twin-boundary motion

### 9.1 Purpose

Section 8 left the question of what resists the motion of a twin boundary. In the phase
field of sections 4 to 8 nothing does: a boundary that exists moves under any resolved
shear stress, and the stress while a twin grows is set by the mobility and the loading
rate. This section states whether that is a defect of the implementation or a property
of the model class, adds a law that has a threshold, and tests it twice: on the strip of
section 4 against closed forms (case A2b of `docs/17`), and on the lamella plate of
section 5 with the growth resistance of the volume-fraction law as the threshold (case
A12b), which repeats the comparison of section 8.

### 9.2 Governing equations

The absence of a threshold is a property of the model class. The Allen-Cahn law of
section 4.2 is the gradient flow of the free energy with the viscous dissipation
potential $\dot\eta^2/(2L)$. The twin phase-field models this study follows use it in
that form: (liu 2018 integrated), (liu 2019 precipitates), (amirian 2022 evolution), where
the mobility is set from molecular dynamics, and (hu 2026 microcrack). A resistance
appears in those models only through what stands in the way of the boundary: a
precipitate, a grain boundary, slip that has to accommodate the twin shear.

A threshold follows when the dissipation potential has a rate-independent part,

$$
D(\dot\eta) = f_c\, |\dot\eta| + \frac{\dot\eta^2}{2L}, \qquad
\dot\eta = L \left( F - f_c\, s \right),
$$

with $F = -\delta\Psi/\delta\eta$ the driving force and $s$ the sign of the rate, which
takes any value between $-1$ and $1$ at rest. This form is attributed to
(tuma 2018 rateindependent) and, with a micromorphic regularization of the non-smooth
term, to (rezaeehajidehi 2021 micromorphic), both for displacive transformations. Of the
first only the bibliographic record was available and of the second the abstract, so the
attribution rests on their titles and that abstract and not on a reading of their
equations. For a planar boundary of a twin with shear $\gamma_{tw}$ under the resolved
shear stress $\tau$ the driving force per unit area of boundary is $\gamma_{tw}\tau$ and
the resistance is $f_c$, so that

$$
\tau_c = \frac{f_c}{\gamma_{tw}}, \qquad
v = 6 L \delta \left( \gamma_{tw} |\tau| - f_c \right) \ \ (|\tau| > \tau_c), \qquad
v = 0 \ \ \text{otherwise},
$$

with $\delta$ the half-width of the boundary and the factor $6L\delta$ of the viscous law
of section 4.2. In PINNACLE the kernel `ac_dissipation_threshold` adds the term
$f_c\, s(\dot\eta)$ to the row of the order parameter, with the keys `threshold` ($f_c$),
`mobility` ($L$) and `rate_scale`, the rate over which the sign is smoothed so that the
Newton iteration of the block solve has a tangent. The treatment is a smoothing of the
sign and not the augmented Lagrangian of the cited work. The threshold acts at every
point of the boundary profile and not on the boundary as a whole.

*Closed forms of the strip.* In the strip of section 4 the shear stress is uniform,
$\tau = \mu (U - \gamma_{tw} T)/H$, with $T$ the transformed thickness, the integral of
$h(\eta)$ over the height. Under a held displacement $U$ the closed form of case A2
keeps its relaxation time and changes its limit: the boundary stops with the stress
$\tau_c$ left in the strip,

$$
T(t) = T_\infty - (T_\infty - T_0)\, e^{-t/t_r}, \qquad
T_\infty = \frac{U \mp \tau_c H/\mu}{\gamma_{tw}}, \qquad
t_r = \frac{H}{6 L \delta \mu \gamma_{tw}^2} = 83.3,
$$

with the minus sign for growth and the plus sign for the way back. In a load cycle at a
constant rate $|\dot U|$ the thickness changes at $\dot T = \dot U/\gamma_{tw}$ while the
boundary moves, and the stress stays at

$$
\tau = \pm (\tau_c + \tau_v), \qquad \tau_v = \frac{|\dot U|}{6 L \delta \gamma_{tw}^2},
$$

the threshold plus the viscous part at that rate. Between the two plateaus the strip is
elastic with the slope $\mu/H$ and the thickness does not change, so the loop of stress
against displacement has the height $2(\tau_c + \tau_v)$.

*The lamella plate.* For the magnesium crystal pulled along c (section 8) a threshold of
the resolved shear stress $\tau_{growth}$ corresponds to the driving force
$f_c = \tau_{growth}\gamma_{tw}$ and to the axial stress $\tau_{growth}/m$, with
$m = 0.499$ the Schmid factor.

### 9.3 Parameters

**Table 13.** Parameters of cases A2b and A12b.

| Quantity | Value | Provenance |
|---|---|---|
| strip: $H$, $\mu$, $\gamma_{tw}$, $T_0$, $L$, $\delta$ | 1, 1, 0.1, 0.3, 10, 0.02 | `assumed`: the dimensionless verification values of section 4.3 |
| strip: threshold $f_c$ | 0.001, so $\tau_c = 0.01$ | `assumed` |
| strip: `rate_scale` | $10^{-5}$ under held loads ($10^{-4}$ and $10^{-6}$ as variants), $10^{-6}$ in the load cycle | `assumed` |
| strip: rate of the load cycle | $\lvert\dot U\rvert = 2\times10^{-5}$, so $\tau_v = 0.00167$ | `assumed` |
| lamella plate: geometry, elasticity, barrier, mobility, $\kappa$, load | those of section 5 | as in Table 6 |
| lamella plate: twin growth resistance $\tau_{growth}$ | 16 MPa | `reported_table`, (yaghoobi 2022 detwinning) Table 3 (twin growth and detwinning, calibrated there for Mg-4Al) |
| lamella plate: threshold $f_c = \tau_{growth}\gamma_{tw}$ | 2.063 MPa | `derived`: 16 MPa × 0.1289, the twin shear `derived` from $c/a = 1.624$ |
| lamella plate: `rate_scale` | $10^{-3}$ /s | `assumed` |

No measured value enters: the strip is a verification case in dimensionless units, and
the threshold of the plate is a value of a calibrated model.

### 9.4 Cases and results

**Case A2b, held load** (`decks/twin/A2b_twin_boundary_threshold_strip.i` and variants of
it written by `scripts/twin_threshold_check.py`). The strip, mesh and time integration of
case A2: 200 linear elements across the height (four per half-width), time step 2,
second-order backward differences. The top face is displaced and held: at $U = 0.05$
(growth), at $U = 0$ (the way back) and at $U = 0.035$, where the stress
$\tau = 0.005$ lies inside the band between $-\tau_c$ and $\tau_c$.

**Table 14.** Case A2b under a held load: transformed thickness at $t = 120$
(`rate_scale` $10^{-5}$ unless stated). Tier 2.

| Case | Closed form | PINNACLE | Difference | Newton iterations per step, at most |
|---|---|---|---|---|
| growth, $U = 0.05$, viscous law (case A2) | 0.45261 | 0.45263 | 0.00002 | 4 |
| growth, $U = 0.05$, threshold | 0.37631 | 0.37642 | 0.00011 (0.15 % of the distance moved) | 12 |
| the same, `rate_scale` $10^{-4}$ | 0.37631 | 0.37700 | 0.00070 | 7 |
| the same, `rate_scale` $10^{-6}$ | 0.37631 | 0.37581 | −0.00050 | 17 |
| way back, $U = 0$, threshold | 0.14739 | 0.14731 | −0.00007 (0.05 %) | 12 |
| inside the band, $U = 0.035$, threshold | 0.30000 | 0.30009 | 0.00009 | 5 |
| $U = 0.035$, viscous law | 0.33815 | 0.33818 | 0.00002 | 4 |

**Case A2b, load cycle** (`decks/twin/A2b_twin_boundary_threshold_cycle.i`). The top
displacement goes from 0.03, where the strip is free of stress, up to 0.06, down to 0 and
up to 0.06 again at $|\dot U| = 2\times10^{-5}$; time step 10, 750 steps.

**Table 15.** Case A2b, load cycle. Tier 2.

| Quantity | Closed form | PINNACLE |
|---|---|---|
| stress while the boundary moves forward, first loading | 0.011667 | 0.011661 |
| stress while the boundary moves back | −0.011667 | −0.011652 |
| stress while the boundary moves forward, second loading | 0.011667 | 0.011662 |
| height of the loop of stress against displacement | 0.023333 | 0.023314 |
| slope of stress against displacement inside the band | 1 ($= \mu/H$) | 1.0001 |
| change of the thickness while the stress crosses the band | 0 | 0.00002 |
| transformed thickness at the first turn, $U = 0.06$ | 0.48333 | 0.48338 |
| transformed thickness at the second turn, $U = 0$ | 0.11667 | 0.11524 |
| way back after the second turn, while the viscous stress relaxes | 0.00511 | 0.00836 |
| steps not converged | | 0 of 750 |
| Newton iterations per step, at most | | 11 |

![A2b](../../figures/twin/A2b_twin_boundary_threshold.png)

**Figure 8.** Case A2b. (a) Transformed thickness under held loads, with and without the
threshold, against the closed forms. (b) Growth under $U = 0.05$: difference from the
closed form for three values of `rate_scale`. (c) Load cycle: shear stress against the
displacement of the top face, with $\pm\tau_c$ (dotted) and $\pm(\tau_c + \tau_v)$
(dashed).

The threshold works as the closed forms state. The boundary stops with the stress
$\tau_c$ left in the strip, moves back only below $-\tau_c$, and does not move for a
stress inside the band, where the viscous law moves it by 0.038 of the strip height in
the same time. In the cycle the stress while the boundary moves forward is
$\tau_c + \tau_v$ within 0.05 %, and the loop has the height $2(\tau_c + \tau_v)$
(0.023314 against 0.023333). The viscous law alone gives a loop of height $2\tau_v$ at
this rate and none in
the limit of slow loading: the hysteresis of twinning and detwinning needs the
rate-independent term.

The two rows of the second turn in Table 15 show the one systematic difference.
Behind a moving boundary a tail of the profile stays where the local driving force is
below $f_c$, and after a reversal the profile first rearranges. The transformed
thickness at the second turn is 0.0014 below the sharp-interface value, and the boundary
then moves 0.0033 further back than the relaxation of the viscous stress accounts for;
together this is 1.3 % of the distance moved in a half cycle, the size of a stress of
$0.05\,\tau_c$. The stress plateaus are not affected.

**Case A12b, the lamella plate with the threshold of class V**
(`decks/twin/A12b_mg_twin_lamella_threshold.i`). The deck of section 5.4 with one kernel
added, `ac_dissipation_threshold` with $f_c = 2.063$ MPa, and a backtracking line search
in the Newton iteration, without which the first step does not converge. All else is
unchanged: 2,400 linear elements of 1 µm, half-width of the boundary 1.5 µm, 80 steps of
0.05 s, the elongation rising for 3 s and held for 1 s. The run is compared with the two
runs of section 8: the volume-fraction law (class V) and the same plate under the viscous
law (class P).

**Table 16.** Case A12b: the lamella plate with a threshold of boundary motion against
the volume-fraction law and against the viscous law. Tier 2: two model classes of one
code against each other; the threshold is a `reported_table` value of a calibrated
model, not a measured datum.

| Quantity | Class V | Class P, viscous law | Class P, threshold |
|---|---|---|---|
| stress along c at the threshold, $\tau_{growth}/m$ | 32.1 MPa | none | 32.1 MPa |
| stress over the last 0.3 % of strain of the ramp | 36.2 MPa (end of its run) | 2.4 to 5.7 MPa | 32.5 MPa |
| stress at the end of the ramp | 36.2 MPa | 5.7 MPa | 33.9 MPa |
| stress at the strain of comparison, 1.8 % | 36.2 MPa | 3.3 MPa | 29.6 MPa (still rising) |
| twin fraction at that strain | 0.267 | 0.278 | 0.270 |
| twin fraction at the end of the ramp (lever rule of the run) | | 0.358 (0.361) | 0.342 (0.353) |
| stress after the hold of 1 s | | 3.3 MPa | 27.4 MPa |
| steps not converged | | 0 of 80 | 0 of 80 |
| Newton iterations per step, at most | | 9 | 27 |

![A12b](../../figures/twin/A12b_class_p_threshold.png)

**Figure 9.** Case A12b. Stress along c (left) and twin fraction (right) against strain
for the volume-fraction law (class V), the phase field with the viscous law and the phase
field with the threshold of boundary motion. The dotted line is the threshold stress
$\tau_{growth}/m$.

With the threshold the phase-field plate carries the stress of twin growth: 32.5 MPa
while the lamella thickens, 1.3 % above $\tau_{growth}/m$, where the viscous law carries
a tenth of it. The remaining difference to class V (36.2 MPa) is the rate factor of the
flow rule of class V (section 8.4), which the phase field has as its own viscous part
(1.8 MPa at the end of the ramp). The twin fraction at equal strain moves from 0.278 to
0.270, toward the 0.267 of class V, because the elastic strain is now the same. In the
hold the stress falls to 27.4 MPa, 15 % below the threshold stress. The rearrangement of
the boundary profile described above and the creep of the smoothed sign are both in that
number and were not separated; the boundary of this plate is resolved by 1.5 elements
per half-width against 4 in the strip.

Reproduction: `docs/reproduce_twin.md` section 15.

### 9.5 What to expect when the parameters change

- **Threshold.** The stress left in a strip under a held load, the stress plateaus of a
  cycle and the plateau of the lamella plate all follow $\tau_c = f_c/\gamma_{tw}$; the
  relaxation time under a held load does not change.
- **Loading rate.** The viscous part $\tau_v$ adds to the threshold and scales with the
  rate over the mobility; in the limit of slow loading the plateau is the threshold.
- **`rate_scale`.** It has a best range. A large value lets the boundary creep below the
  threshold: the difference from the closed form grows in time (Figure 8b), and in held
  runs of 600 time units made during the development of the kernel the thickness passed
  the limit 0.4 and reached 0.4135 with $10^{-4}$, 0.4032 with $10^{-5}$ and 0.4005 with
  $10^{-6}$; those runs were not repeated for this report. A small value costs Newton
  iterations (17 instead of 7) and makes the result sensitive to the mesh. The rule used
  here is `rate_scale` times the length of the run between 0.001 and 0.01.
- **Mesh.** With a sharp sign the grid pins the boundary: on 100 elements (two per
  half-width) the boundary of the way back lies at 0.14696 with `rate_scale` $10^{-5}$
  and at 0.14931 with $10^{-6}$ (closed form 0.14739). The mesh of the viscous run, four
  elements per half-width, or a finer one is required.
- **Measure of the twin thickness.** The profile changes shape between a moving and a
  standing boundary, so the mean of $\eta$ is not a measure of the thickness under this
  law (way back: 0.14743 against 0.14731 for the integral of $h$ and 0.14730 for the
  place of $\eta = 1/2$).
- **What the threshold does not depend on.** It is one constant: it does not depend on
  the place (precipitates, grain boundaries), on the direction of motion (growth against
  detwinning) or on the history.

### 9.6 Cost

On two threads of the workstation the held-load runs take 7 s with the viscous law and
up to 18 s with the threshold at `rate_scale` $10^{-6}$; the load cycle of 750 steps
takes 142 s. The lamella plate with the threshold takes 424 s against 141 s under the
viscous law (Table 12), with at most 27 Newton iterations in a step against 9: the
smoothed sign is steep where the boundary stands.

## 10. Second-order elements on the twin field

### 10.1 Purpose

On linear elements of 1 µm a part of the damage on a twin boundary inclined to the mesh
is an effect of the mesh (Part VII, section 4.5), and `docs/17` section 3.3 asked whether
the linear element is its cause. PINNACLE had linear elements only until Phase 66. With
second-order elements in the framework this section answers two questions: do nine-node
elements of 1 µm give the fields of the plate with every element divided, and what do
they cost against linear elements refined where the boundary is?

### 10.2 Governing equations

The equations do not change: those of section 4.2 for the strip, and those of the lamella
plate with damage of Part VII, section 4, for the plate. What changes is the
interpolation. `[Mesh] second_order = true` turns the lines, quadrilaterals or hexahedra
of a generated or read mesh into three-node lines, nine-node quadrilaterals or 27-node
hexahedra; nothing else in a deck changes. The reference of the strip is the closed form
of case A2 (section 4.4), a twin thickness of 0.45261 at $t = 120$. The reference of the
plate is the same plate on linear elements of 1/3 µm, every element of the starting mesh
divided $3\times3$.

### 10.3 Parameters

No material value is new. The strip has the dimensionless values of section 4.3
(`assumed`). The plate is that of case B7a (section 7.3: the plate of section 5 with a
lamella 8 µm thick, $\delta = 2$ µm, mobility 0.03 /(MPa s), with a damage field and
without slip) on its starting mesh of $40\times60$ cells of 1 µm; its values and their
provenance are those of Table 6 and of Part VII, section 4.3.

### 10.4 Cases and results

**The strip.** The values are those of the example decks of the framework
(`examples/fem/phase_field/twinning/twin_boundary_shear_strip_2d.i` and its
second-order counterpart) and their mesh study.

**Table 17.** Twin thickness at $t = 120$ in the strip of case A2 against the number of
cells across the strip; closed form 0.45261. Tier 2.

| Cells | Nodes across (linear / second-order) | Linear | Second-order |
|---|---|---|---|
| 13 | 27 | | 0.31399 |
| 25 | 26 / 51 | 0.30756 | 0.44352 |
| 50 | 51 / 101 | 0.45399 | 0.45260 |
| 100 | 101 / 201 | 0.45296 | 0.45252 |
| 200 | 201 | 0.45263 | |

A boundary that is not resolved does not move (25 linear cells, 13 second-order cells).
With 101 nodes across, the second-order cells are closer to the closed form (0.00001
against 0.00035); with 201 nodes both are within 0.0001 of it (0.00009 and 0.00002),
where the error of the time steps is of the same size.

**The lamella plate.** The deck of case B7a on $40\times60$ cells of 1 µm with
`second_order = true` (2,400 nine-node cells, 9,801 nodes; deck
`results/twin/C1c_second_order.i`, written by `scripts/twin_second_order_check.py` from
the coarse deck of case C1c with one key added), against the three runs of case C1c of
Part VII, section 8.9: linear cells of 1 µm (2,501 nodes), linear cells refined during
the run (10,396 nodes at the end) and linear cells of 1/3 µm everywhere (21,901 nodes,
the reference). The fields are compared at 0.7 s at the nodes all four meshes share, the
corners of the starting mesh.

**Table 18.** The lamella plate at 0.7 s and its failure on four meshes. Tier 2: the
same code on the mesh with every element divided is the reference. The differences of
the first four rows are taken at the 2,501 shared nodes.

| Quantity | Linear, 1 µm | Second-order, 1 µm | Linear, refined during the run | Linear, 1/3 µm |
|---|---|---|---|---|
| nodes | 2,501 | 9,801 | 10,396 | 21,901 |
| damage, relative L2 difference from the reference | 0.354 | 0.0426 | 0.0423 | |
| damage, largest difference | 0.141 | 0.0211 | 0.0170 | |
| order parameter, relative L2 difference | 0.0168 | 0.0025 | 0.0036 | |
| order parameter, largest difference | 0.0320 | 0.0038 | 0.0130 | |
| damage on the twin boundary ($0.3 < \eta < 0.7$) | 0.0935 | 0.0616 | 0.0672 | 0.0652 |
| damage in the matrix, more than 10 µm away | 0.0356 | 0.0323 | 0.0334 | 0.0327 |
| largest damage at 0.7 s | 0.533 | 0.389 | 0.414 | 0.410 |
| peak mean axial stress, MPa | 208.66 | 219.96 | 219.32 | 218.67 |
| time at which the largest damage reaches 0.95, s | 0.850 | 0.850 | 0.850 | 0.825 |
| steps converged | 24 of 24 | 24 of 24 | 24 of 24 | 24 of 24 |
| Newton iterations per step, at most | 6 | 10 | 8 | 7 |
| wall time, s | 39 (host) | 708 (workstation, shared) | 509 (host) | 1,558 (host) |

![C1c second order](../../figures/twin/C1c_second_order.png)

**Figure 10.** The lamella plate on linear cells of 1 µm, on second-order cells of 1 µm
and on linear cells of 1/3 µm: damage at 0.7 s (top, before the failure) and after the
failure (bottom, each run at its stored time nearest to 1 s); the lines are the twin
boundaries. Right: mean axial stress against mean axial strain (top) and the largest
damage against time (bottom), with the run refined during the run. Animation of the run
on second-order cells: `figures/twin/C1c_second_order.gif`.

*The mesh effect on the inclined boundary is an effect of the linear element.* On the
same cells of 1 µm the damage on the inclined boundary falls from 0.0935 to 0.0616 with
nine-node cells (reference 0.0652), the difference of the damage field from the
reference falls from 35 % to 4.3 % in L2, and the peak stress rises from 208.7 to
220.0 MPa (reference 218.7 MPa). Which part of the linear element causes the effect
(the order parameter, the strain, or the damage on a boundary that crosses the cell at
47°) was not separated.

*Second-order cells of 1 µm and linear cells refined to 1/3 µm at the boundary are
equally close to the reference* in the damage (4.3 % and 4.2 %). The second-order cells
are closer in the order parameter (largest difference 0.004 against 0.013), the refined
run in the peak stress (0.3 % against 0.6 %). The two meshes have about the same number
of nodes (9,801 and 10,396).

*Two observations are open.* The largest damage of the second-order run stays at 0.99
after the failure, where the linear runs reach 1.004; the cause was not examined. The
example of the framework with slip (`twin_boundary_slip_2d.i`) on second-order cells did
not end within the 3,000 s given to it, so the behavior of slip beside the twin on such
cells is not known, and the plate with slip (case C1d of Part VII) was not run on them.

Reproduction: `docs/reproduce_twin.md` section 17.

### 10.5 What to expect when the parameters change

- **Nodes across the boundary.** The element order does not remove the need to resolve
  the boundary: with too few nodes across it the boundary does not move on either
  element (Table 17).
- **Second-order cells against refinement.** At about equal nodes the two give the same
  accuracy on this plate. Refinement during the run is the cheaper route for a boundary
  that fills a small part of the body; second-order cells need no indicator, no
  transition elements and no transfer of state.
- **Executioners.** An executioner that was not checked on a second-order mesh refuses
  it.

### 10.6 Cost

The wall times of Table 18 come from two machines, one of them shared, and do not rank
the meshes. On one machine and with the same nodes the block solve on second-order cells
takes about five times as long as on linear cells; with the same cells the example of
the framework with damage (`twin_boundary_damage_2d.i`) takes 1,027 s against 96 s. A
nine-node cell couples 9 nodes with 9 Gauss points where four linear cells couple 4 with
4 each. On this plate that puts the second-order run above the refined run in time at
equal accuracy.

## 11. One twin that grows out of a nucleus, against a published phase-field simulation

### 11.1 Purpose

Case A4 of `docs/17` asks for one twin that nucleates, crosses a crystal and thickens,
with a published simulation to compare with. Sections 5 and 6 covered two parts of it: a
lamella that is there from the start, and a nucleation rule whose threshold is bound to
the mesh. This section runs the single-crystal example of (liu 2018 integrated) as case
A4c. The source compresses a periodic cube of 50 µm of pure magnesium normal to its c
axis at $10^{-3}$ /s, inserts a nucleus of $2\times2\times2$ elements when the resolved
shear stress on the twin system is 17 MPa (an applied stress of 34 MPa), and reports the
applied stress against strain: a peak of 46 MPa, a drop, and a low level without
hardening until the crystal is twinned at 6.5 % strain. Three numbers of that curve can
be checked: the peak, the level while the twin thickens, and the rate of the twin
fraction. It is the first comparison of this part with a published simulation (tier 3).

### 11.2 Governing equations

The equations are those of section 4.2 with the viscous law, as in the source, and with
one extension: the gradient coefficient differs along and across the twin plane,

$$
\tfrac12\, \nabla\eta \cdot K\, \nabla\eta, \qquad
K = \kappa_\parallel \left( I - n \otimes n \right) + \kappa_\perp\, n \otimes n ,
$$

with $n$ the twin-plane normal, $\kappa_\perp$ for the coherent boundary across the plane
and $\kappa_\parallel$ for the tip (keys `gradient_normal` and
`gradient_coefficient_normal` of the kernel `ac_interface`).

*The potential of the source.* The twin field of the source has a double-obstacle
potential, with the energy $\kappa |\nabla\varphi|^2 + \Delta f\, \varphi (1 - \varphi)$
and $\varphi$ kept between 0 and 1. PINNACLE has the double well of section 4.2 and no
double-obstacle potential. The two are matched on the three numbers of a flat boundary
across the twin plane that set its motion: energy, width, and speed per unit of driving
force (Table 19). The profile between the two phases is not matched.

**Table 19.** The flat twin boundary of the source and of the deck of case A4c.

| Quantity | Source (double obstacle) | Deck (double well of height $W/16$, half-width $\delta$) |
|---|---|---|
| $\Delta f$, $l_0$, $\kappa$ across the twin plane | 17.7 MPa, 1 µm, $\Delta f\, l_0^2 = 17.7$ MPa µm² (`reported_table`) | |
| boundary energy | $(\pi/4)\sqrt{\kappa\, \Delta f} = 13.9$ J/m² (`derived`) | $W\delta/3 = 13.9$ J/m² with $W = 53.1$ MPa |
| boundary width | $\pi\sqrt{\kappa/\Delta f} = 3.14$ µm (`derived`) | $4\delta = 3.14$ µm, $\delta = 0.785$ µm |
| speed per unit of driving force | $2\kappa M/\text{energy} = 0.718$ µm/(s MPa) with $M = 5/\Delta f = 0.282$ /(MPa s) (`derived`) | $6\delta L = 0.718$ µm/(s MPa), $L = 0.1525$ /(MPa s) |
| gradient coefficient along the twin plane | 20 times the one across it (`reported_table`) | the same |

*Two readings of the mobility.* Table 1 of the source gives "$M/\Delta f = 5$ s⁻¹", which
is not consistent in units; the reading $M \Delta f = 5$ s⁻¹ gives $M = 0.282$ /(MPa s).
Between Eq. (8) of the source (the energy) and its Eq. (10) (the evolution equation) a
factor of two in the gradient term can be read either way. The mobility of the flat
boundary is therefore known to a factor of about two, and both readings were run:
$L = 0.1525$ /(MPa s) (first reading) and $L = 0.305$ /(MPa s) (second reading).

*Closed form for the plate* (`derived`). After the band has crossed the plate of
$60\times40$ µm, its two boundaries of length $40/\cos 43.2° = 54.9$ µm move apart. A
twinned plate has a strain of $0.129\times0.499 = 0.0644$, so at $10^{-3}$ /s the twin
area grows by $2{,}400\times10^{-3}/0.0644$ µm²/s and each boundary moves at 0.339 µm/s.
The driving force is $0.339/0.718 = 0.472$ MPa $= 0.129\,\tau$, so $\tau = 3.66$ MPa, and
the applied stress is $\tau/0.499 = 7.3$ MPa for the first reading of the mobility and
3.7 MPa for the second. The same estimate for the cube of the source gives 6.1 and
3.1 MPa. The twin fraction grows by $1/0.0644 = 15.5$ per unit strain.

### 11.3 Parameters

**Table 20.** Parameters of case A4c. The values of the source are those of
`data/extracted/mg_twin_liu2018_tables.csv`; they were read from the full text once and
have not been checked by a second reading.

| Quantity | Value | Provenance |
|---|---|---|
| $C_{11}$, $C_{33}$, $C_{44}$, $C_{12}$, $C_{13}$ of the source | 59.3, 61.5, 16.4, 25.7, 21.4 GPa | `reported_table`, (liu 2018 integrated) Table 1 |
| Young modulus, Poisson ratio of the deck | 43,000 MPa, 0.296 | `derived`: isotropic constants from the five reported ones |
| $c/a$; twin shear | 1.623; 0.129 | `reported_text` |
| strain of a twinned crystal along the load | 0.0644 | `derived`: $0.129\times0.499$ |
| $\Delta f$, $l_0$; gradient coefficients | Table 19 | `reported_table`, Table 1 of the source |
| mobility of the source | printed as "$M/\Delta f = 5$ s⁻¹" | `reported_table` as printed; $M = 0.282$ /(MPa s) `derived` under the reading $M\Delta f = 5$ s⁻¹ |
| strain rate | $10^{-3}$ /s | `reported_text` |
| applied stress at which the nucleus is set | 34 MPa (resolved shear stress 17 MPa) | `reported_text` |
| deck: $W$, $\delta$, $\kappa_\perp$, $\kappa_\parallel$ | 53.1 MPa, 0.785 µm, 65.4 MPa µm², 1,308 MPa µm² | `derived` (Table 19) |
| deck: mobility $L$ | 0.1525 /(MPa s) (first reading), 0.305 /(MPa s) (second reading) | `derived` |
| deck: nucleus | a square of $2\times2$ µm in the center, set to $\eta = 1$ at an applied stress of 34 MPa and held for the rest of the run | `assumed`: the source does not give the value it sets, for how long, or what keeps its nucleus from shrinking |
| deck: body and load | plate of $60\times40$ µm, plane strain, small strain, c axis along $y$, compression along $x$, upper and lower edges free | `assumed` |
| target: peak of the applied stress; strain at the peak | 46 MPa; 0.10 % | `reported_text`; `digitized` |
| target: stress while the twin thickens | 1.8 to 4.2 MPa, oscillating | `digitized` |
| target: rate of the twin fraction | 15.5 per unit strain | `derived` from the twin shear |

*Differences from the source.* The plate is in plane strain and at small strain with free
upper and lower edges, where the source is three-dimensional, periodic and at finite
strain. The elastic constants are isotropic. There is no slip; the resolved stress on
the basal plane is zero in this orientation. The nucleus is 0.17 % of the plate and
0.0064 % of the cube of the source. The boundary energy of 13.9 J/m² is that of the
parameters of the source, whose length parameter is 1 µm; it is a numerical value, as in
section 5.3.

### 11.4 Cases and results

Deck `decks/twin/A4c_mg_seeded_twin_compression.i` (first reading of the mobility); the
run with the second reading is a copy with `mobility = 0.305`. Mesh: $75\times50$ linear
elements of 0.8 µm; every element through which the twin boundary passes and two rings
around it are divided $3\times3$ during the run (0.27 µm, three elements on the
half-width of the boundary) and become one element again once the boundary has left
(`dynamic_refinement`, Part VII, section 8.9). Backward Euler, steps of 0.02 s to 1.5 %
strain. Both runs ended after 754 steps; the step was cut only where the nucleus is set
(down to 0.0003 s at $t = 0.72$ s).

**Table 21.** Case A4c against the single-crystal example of (liu 2018 integrated).
Tier 3 with the differences of section 11.3 for the rows with a value of the source;
tier 2 for the stress while the twin thickens against the closed form of two flat
boundaries.

| Quantity | First reading ($L = 0.1525$) | Second reading ($L = 0.305$) | Source |
|---|---|---|---|
| applied stress when the nucleus is set, MPa | 34 (set) | 34 (set) | 34 (`reported_text`) |
| peak of the applied stress, MPa | 71.0 | 63.7 | 46 (`reported_text`) |
| strain at the peak, % | 0.315 | 0.293 | 0.10 (`digitized`) |
| lowest stress after the peak, MPa | 1.3 at 0.66 % | −2.0 at 0.65 % | first trough 2.0 at 0.42 % (`digitized`) |
| mean stress over the last 0.3 % of strain, MPa | 6.44 | 3.21 | 1.8 to 4.2, oscillating (`digitized`) |
| closed form of two flat boundaries, MPa | 7.36 | 3.68 | 6.1 / 3.1 (cube, the two readings) (`derived`) |
| twin area fraction at 1.5 % strain | 0.229 | 0.230 | |
| strain / 0.0644 at 1.5 % | 0.233 | 0.233 | |
| rate of the twin fraction after the drop, per unit strain | 15.0 | 15.0 | 15.5 = 1/0.0644 (`derived`) |
| wall time, s (compute host, five threads) | 3,250 | 3,021 | |

![A4c](../../figures/twin/A4c_mg_seeded_twin_compression.png)

**Figure 11.** Case A4c. Upper left: applied compressive stress against compressive
strain for the two readings of the mobility and for a first run on a square plate, with
the stress at which the nucleus is set and the peak reported by the source (symbols),
the digitized range of the source's stress while its twin thickens (gray band) and the
closed form of each run (dotted). Upper right: twin area fraction against strain; the
dashed line is the strain over 0.0644. Bottom: the twin order parameter of the run with
the first reading at the peak of the stress (0.31 %), at 0.39 %, at 0.91 % and at the
end of the run (1.50 %). Animation of the twin field with the stress curve:
`figures/twin/A4c_mg_seeded_twin_compression.gif`.

*The level while the twin thickens* is set by the mobility and the strain rate, and the
second reading of the mobility gives the level of the source. The two runs stand 12 and
13 % below their closed form (6.44 against 7.36 MPa, 3.21 against 3.68 MPa): the
boundaries are not straight to the free edges, and a part of the strain rate is elastic.
The source oscillates between 1.8 and 4.2 MPa; its cube would stand at 6.1 MPa by the
first reading and at 3.1 MPa by the second. The second reading is the one consistent with
the curve of the source. This selects one number with one observation; it is not an
independent agreement.

*The twin fraction grows as the twin shear demands.* After the drop the area fraction
rises by 15.0 per unit strain in both runs, 3.4 % below 1/0.0644: the rest of the strain
rate is elastic while the stress still changes.

*The peak is not that of the source.* When the nucleus is set at 34 MPa, a band of small
order parameter ($\eta$ below 0.2) runs across the plate within 0.02 % strain and the
stress falls to 1 to 5 MPa. This band does not thicken: its order parameter stays small,
the stress rises again along the elastic line to 64 to 71 MPa, and only then does the
order parameter in the band reach 1 and the stress fall to the level of thickening. The
source shows the same two stages (a thin plate with $\varphi$ far below 0.5 up to 0.5 %
strain, then thickening) but no drop at the nucleus and a peak of 46 MPa at 0.10 %. The
stress at which a band of small order parameter turns into a twin depends on the
potential between $\eta = 0$ and the barrier (a double well here, a double obstacle in
the source), on the size of the nucleus relative to the body, and on how the source holds
its nucleus, which it does not report. No parameter was varied to move the peak.

*Accuracy.* Case A4c is a tier 3 comparison in which the stress while the twin thickens
(3.2 MPa against 1.8 to 4.2 MPa digitized, with the mobility reading selected by this
number) and the rate of the twin fraction (3.4 % below the kinematic value) agree with
the source, and the peak stress before the twin crosses the crystal does not (64 MPa
against 46 MPa, at three times the strain).

*Not compared.* The resolved shear stress around the twin tip (30 MPa far ahead, 37 MPa
at the tip, 15 MPa of back stress at 0.12 % strain in the source) was not compared: at
that strain the band of this run has already crossed the plate, so there is no tip to
evaluate. The oscillation of the plateau of the source (period 0.126 % strain, close to
one element layer of its mesh) is not in these runs; the refined mesh moves with the
boundary. Three dimensions, periodicity, finite strain and the slip law of the source
were not run.

Reproduction: `docs/reproduce_twin.md` section 23.

### 11.5 What to expect when the parameters change

- **Mobility and strain rate.** The stress while the twin thickens is proportional to
  the strain rate over the mobility: twice the mobility halves it (7.36 and 3.68 MPa by
  the closed form, 6.44 and 3.21 MPa in the runs). The rate of the twin fraction does
  not change; it is fixed by the twin shear and the Schmid factor.
- **Shape of the plate.** The plate is longer than high so that the band, which crosses
  the height at 43°, ends on the free edges. In a first run on a square plate of 50 µm
  the band runs from corner to corner, the loaded faces stop its thickening, and the
  stress rises again (20.7 MPa over the last 0.3 % of strain against 4.9 MPa by the
  closed form; gray curve of Figure 11).
- **A nucleus from the start.** In that first run the nucleus was present from the
  start; it loads the plate in tension at zero strain (−46 MPa of compressive stress at
  the first step).
- **The peak.** It depends on the potential, on the size of the nucleus relative to the
  body and on how the nucleus is held (section 11.4); with a double-obstacle potential,
  which PINNACLE does not have, the comparison of the peak would be like for like.

### 11.6 Cost

3,250 s and 3,021 s on five threads of the compute host for the two readings (754 steps
each). The mesh refined at the boundary holds three elements on the half-width of the
boundary where the boundary is and elements of 0.8 µm elsewhere.

## 12. The volume-fraction law on a polycrystal against a measurement: extruded Mg-4Al in compression and unloading

### 12.1 Purpose

(yaghoobi 2022 detwinning) compress an extruded Mg-4Al bar along the extrusion direction
to −1.86 % strain and unload it, map the twins by SEM-DIC at three stops, and calibrate
a crystal-plasticity model with twinning and detwinning on a reconstructed
microstructure of the specimen. Their data set (measured curve, microstructure, input
files of the model) is public. The volume-fraction law of section 3 had been checked
against closed forms only. Case A7 of `docs/17` asks whether that law, given the
microstructure and the parameters of the source and nothing fitted, gives the measured
curve and the measured twin fractions. It is the first comparison of this part with a
measurement (tier 4), and it does not reach agreement. The result is given first, with
the hardening law of the source and a mesh series from $8^3$ to $24^3$ elements; then
the one cause of the difference that was found and removed, the causes that were ruled
out, and what remains.

### 12.2 Governing equations and the model of the source

The twin law is that of section 3.2, with a detwinning resistance, on a polycrystal with
one lattice per element. Two hardening laws of the slip systems were used. The law of
the source, which PINNACLE has as `hardening_law = saturation` since Phase 70, is

$$
\mathrm{d}s^{\alpha} = \sum_{\beta} q\, h_0^{\beta}
\left( 1 - \frac{s^{\beta}}{s_s^{\beta}} \right)^{a^{\beta}} |\mathrm{d}\gamma^{\beta}| ,
$$

with a modulus $h_0$, a saturation resistance $s_s$ and an exponent $a$ per slip family
and $q = 1$ between all systems. The Taylor law of `dislocation_density_cp`, used in the
first runs of the case, is

$$
\tau_c = \tau_{c0} + \alpha_0\, \mu\, b \sqrt{\textstyle\sum_\beta w_\beta\, \rho_\beta}, \qquad
\frac{\mathrm{d}\rho}{\mathrm{d}\gamma} = \frac{k_1 \sqrt{\rho} - k_2\, \rho}{b} ,
$$

a weighted sum of the dislocation densities of the systems under a square root. For one
active system the two are the same law with exponent 1 when
$k_1 = 2h_0/(\alpha_0\mu)$ and $k_2 = 2h_0 b/(s_s - s_0)$. With several active systems
they differ: under the Taylor law the densities add under the square root, and a
resistance passes the saturation value of the source.

The model of the source was read from its paper (Table 1, Table 3, section 3), from the
input files of the data set and from its material routine. Table 22 gives its parts and
what the deck carries over.

**Table 22.** The model of the source and the deck of case A7 with the law of the
source.

| Part of the model of the source | Deck |
|---|---|
| slip: basal, prismatic, second-order pyramidal $\{11\bar22\}\langle11\bar23\rangle$ with resistances 5, 45, 70 MPa | the same (slip family `pyramidal_ca2`) |
| hardening by the saturation law above, $q = 1$ between all systems, $h_0$ 7,000 / 12,000 / 10,000 MPa, saturation 20 / 97 / 150 MPa, exponent 1 / 1 / 2 | the same (`hardening_law = saturation`, `q_lat = 1`) |
| twin systems harden slip with a modulus of 10 MPa; their own resistances stay at the initial values | the same (`saturation_twin_h0 = 10`) |
| a twin forms and grows in the untwinned volume at 21 MPa (operation A) | `twin_tau_c0 = 21` |
| the twinned volume is a child with its own lattice; it grows by slip-like propagation inside the child at 16 MPa (operation B) and shrinks at 16 MPa (operations C and D) | no child lattice: the twin is a shear of the parent with a volume fraction; it shrinks at 16 MPa (`twin_detwin_tau_c0`) |
| rate independent | rate dependent, exponent 20, reference rate equal to the strain rate (`assumed`) |
| $72^3 = 373{,}248$ elements on $144^3$ voxels, 1,167 grains | $4^3$ to $24^3$ elements, each with the lattice of the voxel at its center |
| boundary conditions of the calibration: three faces held in their normal direction, one displaced, two free | the same |

Two changes of the implicit update of `dislocation_density_cp` were needed before a
polycrystal with twins that shrink could be run. The rate of a shrinking twin carries
the factor $\min(f/0.005, 1)$; the Jacobian of the local Newton iteration had no term of
the twin fraction, and the iteration stopped converging at the first points whose twin
fell below 0.005 under a reversed stress. Since Phase 67 the Jacobian holds the
derivative of the twin gates and the iterates are held at a non-negative twin fraction.
The residual of the update was not changed, so results that converged before are the
same (section 3). With a formation resistance above the growth resistance, the
resistance of a twin system falls while its fraction grows to 0.005, which is less than
one load step of this case gives; the key `twin_nucleation_lagged` (Phase 68) takes the
barrier at the twin fraction of the start of the load step.

### 12.3 Parameters

**Table 23.** Parameters of case A7 (`data/extracted/mg4al_yaghoobi2022_tables.csv` and
the input files of the data set of the source). Nothing was fitted.

| Quantity | Value | Provenance |
|---|---|---|
| $C_{11}$, $C_{12}$, $C_{13}$, $C_{33}$, $C_{44}$ | 59.4, 25.61, 21.44, 61.6, 16.4 GPa | `reported_table`, (yaghoobi 2022 detwinning) Table 1; the same in the input file of the data set |
| slip resistance, basal / prismatic / pyramidal $\langle c+a\rangle$ | 5 / 45 / 70 MPa | `reported_table`, Table 3; input file |
| hardening modulus $h_0$ | 7,000 / 12,000 / 10,000 MPa | `reported_table`, Table 3; input file |
| saturation resistance $s_s$ | 20 / 97 / 150 MPa | `reported_table`, Table 3; input file |
| hardening exponent | 1 / 1 / 2 | `reported_table`, Table 3; input file |
| latent hardening $q$ | 1 between all systems | `reported_text` (calibration section); in the input file a matrix of ones |
| hardening of slip by twin shear, modulus | 10 MPa | `reported_table`: input file of the data set |
| twin resistance, formation and growth in the untwinned volume | 21 MPa | `reported_table`, Table 3 (operation A) |
| twin resistance, shrinking | 16 MPa | `reported_table`, Table 3 (operations B, C and D) |
| twin fraction below which detwinning slows down | 0.005 | `reported_text` ($f_0$ of the source) |
| largest twin fraction | 0.99 | `reported_table`: input file of the data set |
| $c/a$ | 1.624 | `assumed` (pure Mg); gives a twin shear of 0.1289, the source states 0.129 |
| reference rate, rate exponent | $10^{-3}$ /s, 20 | `assumed`: the model of the source is rate independent |
| strain rate | $10^{-3}$ /s | `assumed` (equal to the reference rate) |
| microstructure | $144^3$ voxels, 1,167 grains, orientations as Rodrigues vectors | `reported_table`: file of the data set of the source |
| measured stress-strain curve | file `Mg4Al_S1_compression_curve_data.mat`; strain is the elongation scaled to the DIC strains at the stops | `reported_table`: measured data of the data set of the source, not digitized |
| twin area fractions at −1.17 %, −1.86 % and −1.24 % (unloading) | 0.14, 0.22, 0.18 | `reported_text` (SEM-DIC) |
| tensile stress near zero strain after the reversal | 107 MPa; 105 MPa in the curve of the data set | `reported_text` |
| simulation of the source on $72^3$ elements | curve of its Fig. 4(a), reading uncertainty 2 MPa | `digitized` (`data/extracted/mg4al_yaghoobi2022_fig4a_simulation.csv`) |
| runs with the Taylor law only: `family_k1`; `family_k2` | 0.854, 1.463, 1.220; $3.00\times10^{-7}$, $1.48\times10^{-7}$, $8.03\times10^{-8}$ | `derived`: $k_1 = 2h_0/(\alpha_0\mu)$, $k_2 = 2h_0 b/(s_s - s_0)$ |
| runs with the Taylor law only: $\alpha_0$, $\rho_0$, $b$ | 1, $10^{6}$ m⁻², $3.21\times10^{-10}$ m | `assumed` ($\rho_0$ gives 0.02 MPa of initial hardening) |

The data set is not part of the repository. The two strain measures of the data set
differ: the strain gage reads −2.50 % at the reversal where the elongation scaled to the
DIC strains gives −1.86 %. The comparison uses the scaled strain, as the simulation of
the source does (its load file ends at −1.86 %).

### 12.4 Cases and results

**Set-up.** The unit cube of the calibration of the source, a reconstruction of $144^3$
voxels with 1,167 grains. A run samples it at the centers of its elements: one lattice
per linear hexahedron, 459 different lattices on $8^3$ elements. The orientations are
Rodrigues vectors, crystal to sample; with that sense the c axes lie across the loading
direction, as an extruded bar has them (mean $|c\cdot x| = 0.147$ over all voxels and
0.146 over the 512 sampled elements, against 0.50 with the inverse sense). The loads are
those of the calibration of the source: face $x = 0$ held in $x$, $y = 0$ in $y$,
$z = 1$ in $z$, face $x = 1$ displaced, the other faces free; 48 steps to −1.86 % and 48
steps back to +0.06 %, the last strain of the measured curve. Total Lagrangian
kinematics, implicit update with the consistent tangent. Decks:
`decks/twin/A7_mg4al_source_law.i` (the law of the source, $8^3$ elements; the mesh
series changes the divisions and the orientation file only) and
`decks/twin/A7_mg4al_compression_unloading.i` (the Taylor law); both are prepared and
evaluated by `scripts/twin_a7_check.py`.

**Result with the law of the source, and the mesh series.**

**Table 24.** Case A7 with the law of the source: stress in MPa at five strains of the
compression and at four strains after the reversal ("back"). Tier 4 against the measured
curve, tier 3 against the simulation of the source; neither comparison reaches
agreement.

| Run | Elements | −0.20 % | −0.50 % | −1.00 % | −1.50 % | −1.86 % | back −1.50 % | back −1.00 % | back −0.50 % | back 0 % |
|---|---|---|---|---|---|---|---|---|---|---|
| measured (data set) | | −77.1 | −80.2 | −84.1 | −92.5 | −94.0 | 19.3 | 58.7 | 81.5 | 105.2 |
| simulation of the source (`digitized`) | 373,248 | −54.1 | −71.7 | −85.8 | −93.8 | −97.6 | 6.5 | 45.7 | 65.8 | 108.9 |
| one eighth of the microstructure, $4^3$ | 64 | −55.8 | −78.3 | −95.6 | −105.4 | −110.1 | −3.1 | 49.6 | 76.8 | 143.9 |
| whole microstructure, $8^3$ | 512 | −57.3 | −82.6 | −101.5 | −112.2 | −117.4 | −6.7 | 52.2 | 83.9 | 160.3 |
| $12^3$ | 1,728 | −56.1 | −84.0 | −102.8 | −113.3 | −118.5 | −5.7 | 50.6 | 79.7 | 140.2 |
| $16^3$ | 4,096 | −56.3 | −79.6 | −97.0 | −106.8 | −111.7 | −2.5 | 49.8 | 77.1 | 145.0 |
| $24^3$ | 13,824 | −55.5 | −76.6 | −92.5 | −101.4 | −105.9 | 1.8 | 48.8 | 71.7 | 132.5 |

**Table 25.** The runs of Table 24: root mean square of the nine stress differences, twin
volume fraction at the three strains of the reported area fractions, and wall time (64
and 512 elements: workstation, two threads; the others: compute host, eight threads).

| Run | Elements | RMS to the measurement, MPa | RMS to the simulation of the source, MPa | Twin fraction at −1.17 % | at −1.86 % | at −1.24 % (unloading) | Wall time, s |
|---|---|---|---|---|---|---|---|
| measured (twin: reported area fraction) | | | | 0.14 | 0.22 | 0.18 | |
| simulation of the source (`digitized`) | 373,248 | 11.6 | | | | | |
| one eighth of the microstructure, $4^3$ | 64 | 18.6 | 14.5 | 0.121 | 0.196 | 0.144 | 94 |
| whole microstructure, $8^3$ | 512 | 24.5 | 21.8 | 0.113 | 0.182 | 0.133 | 801 |
| $12^3$ | 1,728 | 20.4 | 17.0 | 0.097 | 0.157 | 0.115 | 1,230 |
| $16^3$ | 4,096 | 19.1 | 15.2 | 0.121 | 0.196 | 0.144 | 3,141 |
| $24^3$ | 13,824 | 15.0 | 9.5 | 0.127 | 0.208 | 0.154 | 19,423 |

![A7 series](../../figures/twin/A7_mg4al_source_law_series.png)

**Figure 12.** Case A7 with the law of the source. Left: stress against strain along the
extrusion direction: measured (data set of the source), the simulation of the source on
$72^3$ elements (digitized), PINNACLE on one eighth of the microstructure with $4^3$
elements and on the whole microstructure with $8^3$, $12^3$, $16^3$ and $24^3$ elements,
and two runs of the variant of Table 28 (dashed). Right: twin volume fraction of the
runs against the twin area fractions reported from SEM-DIC (squares).

*The measurement is not reproduced on any mesh.* On the finest mesh, $24^3$ elements, the
stress at −1.86 % is −105.9 MPa against −94.0 MPa measured, and the root mean square of
the nine stress differences is 15.0 MPa, on a curve whose plateau is at 80 to 94 MPa. The
simulation of the source itself stands 11.6 MPa from the measurement.

*The shape of the curve.* At small strain the model differs from the measurement in the
same way as the simulation of the source does: −54 to −57 MPa at −0.20 % in every run and
in the simulation of the source against −77 MPa measured; neither model has the sharp
yield. Afterwards it departs from both. Between −0.20 % and −1.86 % the stress goes from
−55.5 to −105.9 MPa on $24^3$ elements and from −57.3 to −117.4 MPa on $8^3$, from −54.1
to −97.6 MPa in the simulation of the source, and from −77.1 to −94.0 MPa in the
measurement.

*Twin fraction and the way back.* The twin fraction is 0.16 to 0.21 at −1.86 % against
the reported area fraction 0.22 ($24^3$: 0.208), and 0.12 to 0.15 after unloading to
−1.24 % against 0.18 ($24^3$: 0.154). The twins shrink too early on the way back, and
the tensile stress at zero strain is 133 to 160 MPa against 105 MPa measured ($24^3$:
132.5 MPa; the simulation of the source: 109 MPa): once the twins are used up the
crystal has to slip.

*The mesh series has not converged.* The stress at −1.86 % is −117.4, −118.5, −111.7 and
−105.9 MPa on $8^3$, $12^3$, $16^3$ and $24^3$ elements: no change between the two coarse
meshes, then 6 to 7 MPa at each step. Each mesh takes the lattice of the voxel at the
center of every element, so each is another sample of the 1,167 grains, and the twin
fraction at −1.86 % follows the sample (0.18, 0.16, 0.20, 0.21); a part of the
differences between the meshes is this sampling effect. The finest mesh is the closest to
the simulation of the source: the root mean square to it falls from 21.8 MPa ($8^3$) to
9.5 MPa ($24^3$), below the 11.6 MPa between the simulation of the source and the
measurement. The series does not reach the $72^3$ elements of the source, so the rest,
8 MPa at −1.86 %, is not assigned to a cause. A straight line in the element size through
the two finest meshes gives −98 MPa at the $72^3$ elements of the source (`derived`; two
points, with the sampling effect in both): this is an indication of what the mesh of the
source could give, not a result.

*Solver.* Every run of Table 24 converged in at most four Newton iterations per step,
without a step cut.

*Accuracy.* Case A7 is a tier 4 comparison that does not reach agreement (15.0 MPa root
mean square on the finest mesh, on a curve whose plateau is at 80 to 94 MPa; the
simulation of the source itself: 11.6 MPa), and a tier 3 comparison with the simulation
of the source to 9.5 MPa root mean square on the finest mesh (−105.9 against −97.6 MPa at
−1.86 %, 8.5 %), with a mesh series that has not converged and a known difference of the
two models, the child lattice. No statement of validation follows from these runs.

**A cause that was found and removed: the hardening law, with the pyramidal family.**
The first runs of the
case used the Taylor law with the mapping of section 12.2, the first-order pyramidal
family $\{10\bar11\}\langle11\bar23\rangle$ (12 systems, where the source has the six
second-order systems) and a twin resistance of 16 MPa for growth and detwinning, without
a formation barrier.

**Table 26.** Case A7 with the Taylor law on $8^3$ elements against the measurement.
Tier 4 comparison; agreement is not reached.

| Quantity | PINNACLE | Measured |
|---|---|---|
| stress at −0.20 % in compression, MPa | −49.3 | −77.1 |
| stress at −0.50 %, MPa | −74.7 | −80.2 |
| stress at −1.00 %, MPa | −103.2 | −84.1 |
| stress at −1.50 %, MPa | −124.8 | −92.5 |
| stress at −1.86 %, MPa | −136.2 | −94.0 |
| stress at −1.50 % after the reversal, MPa | −30.9 | 19.3 |
| stress at −1.00 % after the reversal, MPa | 42.9 | 58.7 |
| stress at −0.50 % after the reversal, MPa | 82.7 | 81.5 |
| stress at 0.00 % after the reversal, MPa | 189.9 | 105.2 |
| root mean square of the nine differences, MPa | 39.4 | |
| largest of the nine differences, MPa | 84.7 | |
| slope of the first steps, GPa | 40.8 | 38.5 (strain gage) |
| twin fraction at −1.17 % (loading) | 0.116 | 0.14 (area fraction) |
| twin fraction at −1.86 % | 0.183 | 0.22 |
| twin fraction at −1.24 % (unloading) | 0.129 | 0.18 |
| twin fraction at the end (+0.06 %) | 0.036 | not reported |
| steps converged; Newton iterations per step, at most | 96 of 96; 6 | |

![A7 first](../../figures/twin/A7_mg4al_compression_unloading.png)

**Figure 13.** Case A7 with the Taylor law. Left: stress against strain along the
extrusion direction, measured (data set of the source) and PINNACLE on $8^3$ elements.
Right: twin volume fraction of the model against the twin area fractions reported from
SEM-DIC.

With the Taylor law the model has no yield plateau: the measured curve yields sharply at
−75 MPa and hardens by 18 MPa over the following 1.7 % of strain, the model leaves the
elastic line near −30 MPa and hardens steadily to −136 MPa. It has 83 % of the measured
twin fraction at both stops in compression while its stress is 45 % too high at the end;
the strain that twinning does not carry is carried by slip on the prismatic and pyramidal
systems. On the way back the model takes back 0.054 of twin fraction between −1.86 % and
−1.24 % (the measurement 0.04), its stress crosses zero at −1.31 % (measured −1.62 %),
and near zero strain its twins are almost used up (0.04) and its stress rises to
190 MPa, where the measured curve is at 105 MPa and still nearly flat.

On the same 512 elements the law, the pyramidal family and the twin resistances of the
source bring the stress at −1.86 % from −136.2 MPa to −117.4 MPa (Table 24), and the
root mean square of the nine differences from 39.4 to 24.5 MPa. The hardening law and
the pyramidal family are thereby those of the source and are no longer candidates for
what remains.

**What was ruled out: the formation barrier and the level of the twin resistance.** Three
diagnostic runs with the Taylor law change one thing each. They use one eighth of the
microstructure (the corner of $72^3$ voxels, 193 grains; mean $|c\cdot x| = 0.136$) in
the same cube under the same loads; its run on $4^3$ elements has the element size of
the run on $8^3$ elements of the whole microstructure.

**Table 27.** Diagnostic runs with the Taylor law against the measurement. Stresses in
MPa. Tier 4 comparison; agreement is not reached.

| Run | Lattices | Stress at −0.20 % | Stress at −1.86 % | Stress at 0 % after the reversal | Twin fraction at −1.86 % | RMS of the nine differences | Wall time |
|---|---|---|---|---|---|---|---|
| measured | | −77.1 | −94.0 | 105.2 | 0.22 | | |
| whole microstructure, $8^3$ elements (Table 26) | 459 | −49.3 | −136.2 | 189.9 | 0.183 | 39.4 | 1,241 s |
| one eighth, $4^3$ elements | 53 | −47.5 | −124.3 | 168.5 | 0.197 | 31.2 | 129 s |
| one eighth, $8^3$ elements | 135 | −47.1 | −118.8 | 152.5 | 0.216 | 25.7 | 1,135 s |
| one eighth, $4^3$ elements, formation barrier 21 MPa (`twin_nucleation_lagged`) | 53 | −49.4 | −124.5 | 168.1 | 0.197 | 30.9 | 126 s |

![A7 variants](../../figures/twin/A7_mg4al_variants.png)

**Figure 14.** The run of Figure 13 and the diagnostic runs of Table 27 against the
measured curve (left) and the reported twin area fractions (right).

The formation barrier changes the first 0.3 % of strain (−49.4 against −47.5 MPa at
−0.20 %) and nothing after it; it does not give the sharp yield at −75 MPa. A higher
twin resistance moves the yield to about the measured place and makes the stress at the
end worse: in a trial on the one eighth with $4^3$ elements, not kept as a case, a twin
resistance of 31 MPa instead of 16 MPa gave −73 MPa at −0.23 % and −146 MPa at −1.86 %.
The measured curve needs a high stress to start twinning and little more to continue; a
constant resistance of the twin systems cannot give both. Halving the element on the
same part (from $4^3$ to $8^3$) lowers the stress at −1.86 % by 4.4 % and at zero strain
after the reversal by 9.5 %, and raises the twin fraction from 0.197 to 0.216; the finer
mesh also sees more grains (135 against 53 lattices), so the two effects are not
separated.

**What was ruled out: the resistance of twin growth.** The twin of the source grows by
two operations, A in the parent at 21 MPa and B inside the child at 16 MPa; the runs of
Table 24 have A only. A variant with the law of the source gives the twin the lower
resistance once it has formed (`twin_nucleation_tau_c0 = 21`,
`twin_nucleation_lagged = true`, `twin_tau_c0 = 16`). This is a reading of the two
operations of the source in a model without a child lattice, not its model.

**Table 28.** Case A7 with the law of the source: growth of a formed twin at 21 MPa
(Table 24) against growth at 16 MPa.

| Mesh | Stress at −1.86 %, MPa: growth at 21 MPa | growth at 16 MPa | Twin fraction at −1.86 %: growth at 21 MPa | growth at 16 MPa |
|---|---|---|---|---|
| one eighth, $4^3$ | −110.1 | −103.4 | 0.196 | 0.203 |
| whole, $8^3$ | −117.4 | −111.1 | 0.182 | 0.188 |
| whole, $12^3$ | −118.5 | −113.9 | 0.157 | 0.157 |

On $8^3$ and $12^3$ elements the variant has a root mean square of 22.8 and 18.8 MPa to
the measurement and of 18.9 and 13.7 MPa to the simulation of the source. The lower
growth resistance takes 5 to 7 MPa off the
stress at −1.86 % and leaves the twin fraction where it was. It does not change the
hardening between −0.5 % and −1.86 % (the curves run parallel, Figure 12), and it lowers
the stress at −0.20 % to −52 MPa, further from the measured −77 MPa. The resistance of
twin growth is not what separates the model from the simulation of the source.

**What remains.**

- *The child lattice.* In the source a twinned volume slips on its own, reoriented
  systems and takes a part of the strain; by volume averaging the stress of a grain is
  lowered as the twin grows. Here the twinned volume is a shear of the parent. This is
  the largest difference of the two models left, and the candidate for the excess
  hardening between −0.5 % and −1.86 % and for the early end of detwinning. PINNACLE has
  no parent-and-child model in `dislocation_density_cp`; the reorientation at twin
  saturation it has (`twin_reorientation`) acts at a fraction of 1 only.
- *Rate dependence* (exponent 20 against a rate-independent model) was not varied.
- *The mesh of the source*, $72^3$ elements, was not run, and neither was a mesh between
  $24^3$ and $72^3$ ($32^3$ or $36^3$), which would say whether the stress goes on
  falling at the rate of the last two steps.
- *No parameter was fitted.* A calibration of the saturation values to the measured
  curve would make the case a fit with a check on the twin fractions; the question here
  was whether the parameter set of the source carries over.

Reproduction: `docs/reproduce_twin.md` sections 18 (Taylor law) and 20 (law of the
source and mesh series).

### 12.5 What to expect when the parameters change

- **Hardening law.** A parameter set of a code with saturation hardening is carried over
  as it is with `hardening_law = saturation`. Mapped to the Taylor law it is the same
  law for one active system only; on this polycrystal the stress at −1.86 % is
  −136.2 MPa with the mapped Taylor law against −117.4 MPa with the law of the source on
  the same elements (with the pyramidal family and the twin resistance changed in the
  same step).
- **Mesh.** A mesh series on a microstructure from voxels samples other voxels on every
  mesh; the series is a spread and not a convergence sequence unless the meshes are
  nested.
- **Formation barrier.** It changes the first 0.3 % of strain only.
- **Twin resistance.** A higher constant resistance raises the yield and the stress at
  the end together; a lower growth resistance after formation takes 5 to 7 MPa off the
  whole curve and leaves the twin fraction.
- **Orientation sense.** The sense of the orientations of a source has to be checked on
  the texture before the first run: with the inverse sense the mean $|c\cdot x|$ is 0.50
  instead of 0.147.

### 12.6 Cost

With the law of the source: 94 s (64 elements) and 801 s (512 elements) on two threads
of the workstation; 1,230 s ($12^3$), 3,141 s ($16^3$) and 19,423 s ($24^3$, 5.4 h) on
eight threads of the compute host. The mesh of the source has 27 times as many elements
as the finest mesh run here. With the Taylor law the run on 512 elements took 1,241 s on
two threads of the workstation (5.6 to 27 s per step).

## 13. The volume-fraction law on a single crystal against a measurement: CrMnFeCoNi in tension along [−1 2 3]

### 13.1 Purpose

Section 3 verified the twin law of `dislocation_density_cp` against closed forms and
section 12 compared it with a measurement on a polycrystal. This section, case A6 of
`docs/17`, takes a single crystal to large strain: does crystal plasticity at finite
strain bring the resolved shear stress on the right twin system to the measured
twinning stress at the measured strain, stress and lattice orientation? The source,
(kawamura 2021 single), pulls a crystal of the equiatomic Cr-Mn-Fe-Co-Ni alloy along
$[\bar1\,2\,3]$ at 77 K. The crystal slips on $(1\,1\,1)[\bar1\,0\,1]$; the tensile axis
turns toward the slip direction, crosses the $[0\,0\,1]$–$[\bar1\,1\,1]$ line, conjugate
slip joins, and at about 80 % plastic strain twinning starts on the conjugate plane.
The case required two additions to the framework: a storage law with two hardening
rates (section 13.2) and a tensile loading in which the end faces of the bar are free
to tilt (section 13.2). It is a comparison with a measurement (tier 4) with three
calibrated hardening numbers.

### 13.2 Governing equations

*Storage on the forest density (PINNACLE Phase 73, ADR 0089).* In the Taylor law of
section 3.2 a slip system stores dislocations by its own density. The key `q_forest`
puts the density that the dislocations of the system have to cut under the root,

$$
\mathrm d\rho^\alpha = \frac{1}{b}\Big(k_1\sqrt{\rho^\alpha + q_f\sum_{\beta\neq\alpha}\rho^\beta} - k_2\,\rho^\alpha\Big)\,|\mathrm d\gamma^\alpha| ,
\qquad
\tau_c^\alpha = \tau_{c0} + \alpha_0\,\mu\,b\,\sqrt{\sum_\beta q^{\alpha\beta}\rho^\beta} ,
$$

with $q^{\alpha\alpha}=1$ and $q^{\alpha\beta}=q_{lat}$ otherwise. A crystal in single
slip stores slowly; once a second system is active each stores on the density of the
other and the hardening rate rises. With $q_f$ unset the law is that of section 3.2. In
single slip with $k_2 = 0$ the law has the closed form
$\sqrt{\rho+c}=\sqrt{\rho_0+c}+k_1\gamma/(2b)$, $c=(n_{slip}-1)\,q_f\,\rho_0$.

*A tensile load between ends that are free to tilt (PINNACLE Phase 74, ADR 0090).*
Dirichlet conditions on the end faces of a bar keep them plane: the crystal between
rigid grips. To shear on one system between such faces the bar has to bend. The keys
`control_side_sets` and `control_displacement` of `cp_quasi_static` load the bar by
tractions on its end faces whose common magnitude $\mu$ is an unknown of every load
step,

$$
\mathbf R(\mathbf u) - \mu\,\mathbf f = \mathbf 0 , \qquad \mathbf c\cdot\mathbf u = D\,\lambda ,
$$

with $\mathbf f$ the nodal load of unit tractions along the axis on the two faces,
$\mathbf c\cdot\mathbf u$ the difference of the mean axial displacements of the faces
(the elongation), $D$ the elongation at the end of the run and $\lambda$ the load
factor. Each Newton iteration is taken by block elimination, two solves with the
tangent $\mathbf K$ of the ordinary problem:
$\mathbf K\mathbf a = -(\mathbf R-\mu\mathbf f)$, $\mathbf K\mathbf b=\mathbf f$,
$\mathrm d\mu = (D\lambda-\mathbf c\cdot\mathbf u-\mathbf c\cdot\mathbf a)/(\mathbf c\cdot\mathbf b)$,
$\mathrm d\mathbf u=\mathbf a+\mathrm d\mu\,\mathbf b$. The tractions are dead loads, so
$\mu$ is the engineering stress and the line of the load stays a material line of the
crystal, as between two pins. Three conditions on single nodes remove the rigid-body
motion.

*The tensile axis as a material line (independent reference).* For a crystal in single
slip pulled along a material line, with $\varphi_0$ and $\lambda_0$ the angles of the
axis to the slip-plane normal and to the slip direction at the start, $d$ the stretch
and $s$ the engineering stress,

$$
\gamma = \frac{\sqrt{d^2-\sin^2\lambda_0}-\cos\lambda_0}{\cos\varphi_0} ,
\qquad
\tau = s\,\cos\varphi_0\,\sqrt{1-\frac{\sin^2\lambda_0}{d^2}} .
$$

Beyond single slip the same picture is integrated numerically: a rigid-plastic crystal
with the twelve FCC slip systems, the power law and the storage law above, the tensile
axis a material line, the stress uniaxial along it and the rate of elongation constant
(`scripts/twin_a6_check.py`, function `material_line`). It does not use the
finite-element code.

### 13.3 Parameters

**Table 29.** Values of the source, `data/extracted/crmnfeconi_kawamura2021_tables.csv`.

| Quantity | Value | Provenance |
|---|---|---|
| gage section | $2\times2\times5$ mm³ | `reported_text` |
| strain rate | $10^{-4}$ /s | `reported_text` |
| $C_{11}$, $C_{12}$, $C_{44}$ (room temperature) | 192.1, 117.6, 122.3 GPa | `reported_table`, Table 1 of the source |
| critical resolved shear stress of slip, 77 K / room temperature | 112 / 44 MPa | `reported_text` |
| engineering stress at 0.1, 3.1, 14.8, 29.1, 43.2, 57.2, 71.1, 79.7 % plastic strain, 77 K | 247, 244, 258, 293, 340, 390, 443, 467 MPa | `digitized`, Fig. 9(a) of the source |
| onset of twinning at 77 K | about 80 % plastic strain | `reported_text` (85 % in the abstract of the source) |
| true stress at the onset | 890 MPa | `reported_text` |
| tensile axis at the onset | near $[\bar5\,4\,9]$ | `reported_text`, EBSD after unloading |
| twin system | $(\bar1\,\bar1\,1)[\bar1\,2\,1]$ | `reported_text` |
| twinning shear stress | 378 MPa $= 890 \times 0.425$ | `reported_text` |
| twinning at room temperature | not observed up to failure | `reported_text` |

*The strain axis of the source.* The loading slope of the plotted curves is about 5 GPa
[`derived`] against a Young modulus of 197.6 GPa along $[\bar1\,2\,3]$ [`derived` from
the elastic constants]: the plotted strain contains the compliance of the machine. The
plateau of the 77 K curve starts at 89 % plotted strain and 467 MPa [`digitized`]; less
the stress over the apparent slope this is 80 % plastic strain. All comparisons below
are made at the plastic strain. The true stress of the source uses the plotted strain,
$467\times1.89 = 883$ MPa against the 890 MPa of the text. With the plastic stretch of
1.80 the true stress is 841 MPa and the resolved shear stress on the twin system
357 MPa [`derived`], 5 % below the reported 378 MPa.

**Table 30.** Parameters of the deck `decks/twin/A6_crmnfeconi_123_tension_77K.i`.

| Quantity | Value | Provenance |
|---|---|---|
| elastic constants | Table 29, at both temperatures | `reported_table`; the source gives none at 77 K |
| slip resistance $\tau_{c0}$ | 110 MPa (77 K), 42 MPa (room temperature) | `reported_text` less the 2 MPa of the initial density |
| Burgers vector, $\alpha_0$, $\rho_0$ | $2.54\times10^{-7}$ mm, 0.3, $10^4$ mm⁻² | `assumed` |
| reference rate, exponent | $10^{-4}$ /s, 20 | `assumed` |
| $k_1$, $q_{lat}$, $q_f$ ($k_2 = 0$) | 0.00561, 4.12, 21.4 | `calibrated` on the seven points of the 77 K curve between 1 and 80 % plastic strain and on the axis at the onset, with the material-line model |
| twin resistance | 378 MPa | `reported_text` |
| body and load | the gage section, $4\times2\times2$ linear elements, elongation to 95 % (77 K) and 120 % (room temperature) in steps of 0.5 % | – |

With the own density under the root, the law of section 3.2, one value of $k_1$ fits one
of the two hardening rates of the measured curve: the best value leaves a root mean
square difference of 15.0 % and a largest difference of 21.3 % in the material-line
model. With the three numbers of Table 30 these are 4.8 % and 8.9 %, and the axis at
80 % is 0.4° from $[\bar5\,4\,9]$. The value $q_{lat} = 4.12$ is far above the 1.0 to 1.4
that is usual for the resistance; it is the number that holds the conjugate system back
until the axis has passed the symmetry line by the measured amount, and it is
identified by the axis, not by the curve. The three numbers are a fit to one curve and
one orientation.

### 13.4 Cases and results

*Held end faces.* The first runs held both end faces plane on a bar of
$2\times2\times20$ mm³, four gage lengths. On meshes of linear elements further slip
systems act where the bar cannot bend, and the bar carries more load than the crystal
(Table 31). These runs were made with the numbers of a first fit ($k_1$ 0.00535,
$q_{lat}$ 4.22, $q_f$ 20.6; `docs/39` section 3) and are compared with the
material-line model at those numbers.

**Table 31.** Bar with held end faces at 77 K: engineering stress over that of the
material-line model with the same hardening numbers.

| Hardening | Elements | 2 % | 5 % | 10 % | 15 % | 20 % | 40 % |
|---|---|---|---|---|---|---|---|
| no storage ($k_1 = 0$, $q_{lat} = 1.4$) | $20\times2\times2$ linear | 1.057 | 1.098 | 1.160 | 1.204 | 1.230 | 1.223 |
| no storage ($k_1 = 0$, $q_{lat} = 1.4$) | $40\times4\times4$ linear | 1.023 | 1.034 | 1.049 | 1.056 | 1.048 | – |
| forest storage | $20\times2\times2$ linear | 1.068 | 1.135 | 1.247 | 1.357 | 1.468 | – |
| forest storage | $40\times4\times4$ linear | 1.030 | 1.054 | 1.097 | 1.144 | 1.192 | 1.436 |
| forest storage | $20\times2\times2$ second order | 1.012 | 1.016 | 1.023 | 1.031 | 1.041 | 1.099 |

On linear elements the excess falls with the element size, grows with the strain, and
is multiplied by the forest storage, in which the forced systems store on each other.
On second-order elements it is 1 to 4 % up to 20 % strain: most of the excess on linear
elements is locking of the elements in bending. What remains grows to 10 % at 40 % and
16 % at 60 % strain, because near held ends the lattice cannot turn with the rest of
the bar. The run on second-order elements has a load maximum of 465 MPa at 75.5 %
strain with a mean twin fraction of 7.0 % at 80 % and 22 % at 95 % strain, against a
measured plateau of 467 MPa from 80 %; before the maximum it lies 7 to 12 % above the
measured points between 15 and 57 % strain. It is one mesh, and the hardening numbers
were not fitted with held faces.

*Free end faces.* With the loading of section 13.2 the deformation is homogeneous and
the mesh does not enter (Table 32).

**Table 32.** Free end faces at 77 K: engineering stress in MPa against plastic strain.

| | 2 % | 10 % | 20 % | 40 % | 60 % | 80 % |
|---|---|---|---|---|---|---|
| material-line model | 259.4 | 273.2 | 288.4 | 324.6 | 391.3 | 463.4 |
| $4\times2\times2$ linear (deck) | 260.0 | 273.4 | 288.4 | 324.7 | 393.1 | 458.9 |
| $8\times4\times4$ linear | 260.0 | 273.4 | 288.4 | 324.7 | 393.1 | 458.9 |
| $4\times2\times2$ second order | 260.0 | 273.4 | 288.4 | 324.7 | 393.1 | 458.9 |

The three meshes give the same stress to nine digits at every step. The run is within 1.0 % of
the material-line model up to 80 % plastic strain (tier 2); the model is rigid-plastic
and has no twin systems, which in the run have sheared to a mean fraction of 1.7 % at
80 %. With the rate of the logarithmic strain held constant in the model instead of the
rate of elongation, the two differ by about 3 % at 80 %, the factor $d^{-1/20}$ of the
power law: the rate condition of the test has to be that of the model.

![Case A6](../../figures/twin/A6_crmnfeconi_123_tension.png)

**Figure 15.** Case A6. Left: engineering stress against plastic strain; runs of the
deck (solid), material-line model (dotted), measured points of (kawamura 2021 single)
(squares) and the runs with held end faces as far as they went (numbers of the
first fit). Middle: the
largest resolved shear stress on a twin system against strain, with the reported
twinning shear stress. Right: angle between the tensile axis and the slip direction
$[\bar1\,0\,1]$, with the closed form of single slip and the axis reported at the onset
of twinning.

**Table 33.** 77 K: engineering stress of the run and of the measurement
[`digitized`].

| Plastic strain, % | 0.1 | 3.1 | 14.8 | 29.1 | 43.2 | 57.2 | 71.1 | 79.7 |
|---|---|---|---|---|---|---|---|---|
| measured, MPa | 247 | 244 | 258 | 293 | 340 | 390 | 443 | 467 |
| run, MPa | 251.8 | 262.3 | 280.5 | 303.4 | 332.2 | 379.4 | 444.7 | 458.5 |
| difference, % | +1.9 | +7.5 | +8.7 | +3.5 | −2.3 | −2.7 | +0.4 | −1.8 |

The root mean square difference is 4.5 % and the largest 8.7 %. The run lies 7 to 9 %
above the measurement between 3 and 15 % strain, where the measured curve is nearly
flat, and within 3 % of it from 43 % on.

**Table 34.** 77 K: state at the measured onset of twinning, 80 % plastic strain.

| Quantity | Run | Source | Difference |
|---|---|---|---|
| engineering stress | 458.9 MPa | 467 MPa [`digitized`] | −1.7 % |
| tensile axis | $[\bar{4.93}\;4.09\;9]$ | near $[\bar5\,4\,9]$ [`reported_text`] | 0.6°; a target of the calibration |
| twin system with the largest resolved shear stress | $(1\,1\,\bar1)[1\,\bar2\,\bar1]$ | $(\bar1\,\bar1\,1)[\bar1\,2\,1]$ [`reported_text`] | the same system |
| its orientation factor | 0.420 | 0.425 [`reported_text`] | −1.2 % |
| true stress | 827 MPa | 890 MPa [`reported_text`] | −7.1 % |
| resolved shear stress on the twin system | 347 MPa | 378 MPa [`reported_text`] | −8.1 % |
| the same against the value with the plastic stretch | 347 MPa | 357 MPa [`derived`, section 13.3] | −2.7 % |
| the same from the measured engineering stress with the stretch and the axis of the run | 354 MPa | 357 MPa [`derived`, section 13.3] | −1.0 % |

The orientation and the twin system are those of the measurement. The resolved shear
stress on the twin system is 8 % below the reported twinning stress: 5 to 6 % because
the source converts to true stress with the plotted strain, 1.7 % because the run lies
below the measured curve at this strain, and 1.2 % in the orientation factor. The
largest resolved shear stress on a twin system grows to 362 MPa at 95 % strain and does
not reach the twin resistance of 378 MPa. The twin systems follow a power law with
exponent 20, so they shear below their resistance: the mean twin fraction is 1.7 % at
80 % and 8.1 % at 95 % strain, and the engineering stress has a flat maximum of
464.9 MPa at 91.5 % strain, against the measured plateau of 467 MPa from 80 %. The run
has no Lüders band.

**Table 35.** Room temperature with the three hardening numbers of 77 K (not refitted).

| Plastic strain, % | 1.9 | 7.8 | 17.4 | 27.0 | 36.5 | 46.0 | 55.4 | 64.8 | 74.4 |
|---|---|---|---|---|---|---|---|---|---|
| measured, MPa | 107 | 112 | 128 | 148 | 176 | 202 | 232 | 258 | 282 |
| run, MPa | 110.1 | 125.5 | 146.0 | 164.6 | 182.4 | 200.1 | 217.8 | 236.7 | 258.3 |
| difference, % | +2.9 | +12.1 | +14.0 | +11.2 | +3.6 | −1.0 | −6.1 | −8.3 | −8.4 |

The root mean square difference is 8.6 % and the largest 14.0 %. The largest resolved
shear stress on a twin system is 334 MPa at 120 % strain, below the twin resistance,
and the mean twin fraction is 0.1 % at 100 % and 1.3 % at 120 % strain; the source
observes no twinning at room temperature. Beyond 100 % the measured stress falls to the
end of the curve; the run has no necking and no failure.

*Accuracy statement.* Tier 4 with three calibrated numbers. In agreement at 77 K: the
engineering stress within 8.7 % at eight points, the tensile axis (a target of the
calibration) and the twin system at the onset. Not in agreement: the resolved shear
stress on the twin system at the measured onset, 8 % below the reported value, of which
5 to 6 % is the conversion to true stress in the source. At room temperature, with the
77 K numbers, the resolved shear stress stays below the twin resistance. Tier 2: the
run against the material-line model within 1.0 % to 80 % plastic strain.

### 13.5 What to expect when the parameters change

- **Loading.** With Dirichlet conditions on the end faces and linear elements the load
  is too high and depends on the mesh (Table 31). Free end faces and held end faces on
  second-order elements bound the real test, in which the grips hold the shoulders of
  the specimen. The numbers of Table 30 belong to the free loading: with held faces the
  same numbers give a curve 7 to 12 % higher between 15 and 57 % strain.
- **$q_f$ and $k_1$.** $q_f$ sets the ratio of the two hardening rates and $k_1$ their
  level. With $q_f$ unset the curve has one rate.
- **$q_{lat}$.** It sets how far the axis passes the symmetry line before the conjugate
  system takes over, and with it the axis at the onset; the curve alone does not
  identify it.
- **Initial density.** With `q_forest` the initial density of the inactive systems
  enters the storage of the active one ($c$ of section 13.2); it is no longer a number
  without effect.
- **Twin resistance.** The onset of twinning moves with it. With the 357 MPa that
  follows from the plastic stretch instead of the reported 378 MPa, the resolved stress
  of the run (347 MPa at 80 %) is 2.7 % below the resistance at the measured onset.
- **Rate exponent.** With exponent 20 the twin systems shear at 94 % of their
  resistance at about 0.3 times the reference rate; a sharp onset needs a larger
  exponent.

### 13.6 Cost

414 s (77 K, 190 steps) and 607 s (room temperature, 240 steps) on three threads of the
workstation beside three other runs, 4 to 9 and 4 to 19 Newton iterations a step, no
step cut. The bar with held end faces on $20\times2\times2$ second-order elements took
1,499 s on six threads of the compute host (198 steps, 5 to 7 iterations). The run with
held end faces and the forest storage on $40\times4\times4$ linear elements needed 249
step cuts in its first 45 steps and was stopped at 43 % strain after 2,121 s.

## 14. Computational cost

**Table 36.** Wall times on the compute host (one process, four threads, float64).

| Case | Section | Unknowns | Steps | Wall time |
|---|---|---|---|---|
| A3, three decks | 3 | 2 elements, 18 slip and 6 twin systems per point | 40 / 10 / 40 | 13 s together |
| A1, boundary at rest | 4 | 1,206 | 120 | 3 s |
| A2, boundary under shear | 4 | 1,206 | 60 | 3 s |
| A4, seeded lamella | 5 | 7,503 | 80 | 52 s |
| A4, nucleation | 6 | 7,503 | 60 and cuts | 72 s |
| B7a, lamella with damage | 7 | 10,004 | 24 | 39 s |
| B7b, the same with slip | 7 | 10,004 and 9,600 points with 36 slip systems on two lattices | 24 | 72 s |

**Table 37.** Wall times of the cases of sections 9 to 13 (one process, float64), each on
the machine it was run on; the times of the two machines are not comparable with each
other or with Table 36, and the workstation was shared during the runs of sections 9
and 10 and the run with the Taylor law on 512 elements.

| Case | Section | Mesh | Steps | Machine, threads | Wall time |
|---|---|---|---|---|---|
| A2b, held loads | 9 | 200 elements | 60 | workstation, 2 | 7 to 18 s each |
| A2b, load cycle | 9 | 200 elements | 750 | workstation, 2 | 142 s |
| A12b, lamella plate with the threshold | 9 | 2,400 elements | 80 | workstation, 2 | 424 s |
| lamella plate on second-order elements | 10 | 2,400 nine-node elements, 9,801 nodes | 24 | workstation, 4 | 708 s |
| A4c, twin from a nucleus, two readings of the mobility | 11 | $75\times50$ elements, divided $3\times3$ at the boundary during the run | 754 | compute host, 5 | 3,250 s and 3,021 s |
| A7, law of the source, one eighth of the microstructure | 12 | 64 elements | 96 | workstation, 2 | 94 s |
| A7, law of the source, $8^3$ | 12 | 512 elements | 96 | workstation, 2 | 801 s |
| A7, law of the source, $12^3$ | 12 | 1,728 elements | 96 | compute host, 8 | 1,230 s |
| A7, law of the source, $16^3$ | 12 | 4,096 elements | 96 | compute host, 8 | 3,141 s |
| A7, law of the source, $24^3$ | 12 | 13,824 elements | 96 | compute host, 8 | 19,423 s |
| A7, Taylor law, $8^3$ | 12 | 512 elements | 96 | workstation, 2 | 1,241 s |
| A7, Taylor law, diagnostic runs on one eighth | 12 | 64, 512 and 64 elements | 96 | workstation, 2 | 129 s, 1,135 s, 126 s |
| A6, free end faces, 77 K and room temperature | 13 | 16 elements | 190 and 240 | workstation, 3 | 414 s and 607 s |
| A6, held end faces, forest storage, second order | 13 | $20\times2\times2$ 27-node elements | 198 | compute host, 6 | 1,499 s |

The cases of Table 36 are desktop runs. The longest run of Table 37 is the $24^3$ mesh
of case A7 with 5.4 h on eight threads of the compute host; the $72^3$ mesh of its
source, 27 times as many elements, was not run. The cost that decides the use of the phase-field
class is not in these tables: a twin boundary resolved with six linear elements per
half-width, as a result on the boundary requires with that element, multiplies the
elements of the plate by nine in two dimensions (Part VII, section 4.5). Three answers
were developed for that. The global-local pipeline of Part VII, section 6, places a fine
patch in a coarse run. The refinement of the mesh during a run where the order
parameter varies (Part VII, section 8.9) needs no region chosen before the
run: on the lamella plate with damage it reproduces the plate with every element divided
at 47 % of its elements and a third of its time. Second-order elements (section 10)
reach the same accuracy on the starting mesh with about the same number of nodes as the
refined run, at about five times the time of the block solve of linear elements with
the same nodes.

## 15. Limits and what was not obtained

**Limits of the models as built.**

- Volume-fraction law: the lattice of the twinned volume is not reoriented, so the law
  gives the onset, the plateau, the twin fraction and its reversal, and not the hardening
  after exhaustion. There is no parent-and-child model in `dislocation_density_cp`: the
  twinned volume does not slip on its own, reoriented systems, and the reorientation at
  twin saturation (`twin_reorientation`) acts at a twin fraction of 1 only. On the
  Mg-4Al polycrystal this is the largest known difference to the model of the source and
  the candidate for the excess hardening and the early end of detwinning (section 12).
  The law is rate dependent; the effect of the rate exponent on that case was not
  varied. The 0-D network route refuses a material with twin systems.
- Twin phase field: small strain, although the twinning shear is 0.13 and
  (liu 2018 integrated) uses finite strain; one isotropic stiffness for parent and twin;
  one order parameter, so variants do not compete. The lattice may differ from element to
  element (PINNACLE Phase 62; three grains in Part VII, section 5.5), but the order
  parameter is one field over the mesh: a twin that reaches a grain boundary continues
  into the neighbor as the twin of that lattice, without the resistance a boundary has.
- Twin phase field: the viscous Allen-Cahn law has no resistance to the motion of a
  boundary that exists. Under it the stress while a twin grows is set by the mobility
  and the loading rate, not by a critical resolved shear stress (section 8). The
  threshold of section 9 is such a resistance, with these limits: it is a smoothing of
  the sign of the rate and not the augmented Lagrangian of the cited work, and
  `rate_scale` is a numerical parameter with a best range; it is one constant, without
  a dependence on the place (precipitates, grain boundaries), on the direction of motion
  (growth against detwinning) or on the history; the boundary profile changes shape
  between moving and standing (1.3 % of the distance of a half cycle on the strip; a
  fall of the stress of 15 % in the hold of the lamella plate, not separated from the
  creep of the smoothed sign); and no measured value has entered it. The cases of
  sections 4 to 8, 10 and 11 were run without the threshold.
- Second-order elements: which part of the linear element causes the mesh effect on an
  inclined boundary was not separated; the largest damage of the second-order run stays
  at 0.99 after the failure, and the cause was not examined; slip beside the twin on
  second-order elements has no result (the example of the framework did not end in the
  time given to it).
- Slip beside the twin: small strain, with a slip of 0.29 at the blocked end; the mixture
  rule in the diffuse boundary is the implementation's; plane strain only in two
  dimensions.
- The boundary energy of the magnesium plates is numerical (4.4 J/m² in sections 5 to 8,
  13.9 J/m² with the parameters of the source in section 11), and the mobility and the
  barrier of sections 5 to 8 are those a model paper used for a qualitative comparison.
- The twin from a nucleus of section 11: the potential is a double well matched to the
  double-obstacle potential of the source on three numbers of the flat boundary, not that
  potential; the mobility of the source is known to a factor of about two, and the
  reading used for the agreement of the stress was selected by that stress; plane strain,
  small strain, free edges, isotropic elasticity and no slip, where the source is
  three-dimensional, periodic, at finite strain and with slip; the nucleus is held by a
  condition the source does not report.

**Not obtained.**

- Agreement with a measurement (tier 4). The one case that was compared with a
  measurement, the extruded Mg-4Al polycrystal (case A7, section 12), does not agree:
  15.0 MPa root mean square on the finest mesh against the measured curve, with a mesh
  series that has not converged, the mesh of the source not run, and no parameter
  fitted. The twin fractions of that case are below the reported area fractions at all
  three stops on every mesh.
- Agreement with a published simulation (tier 3) beyond two quantities of case A4c
  (section 11): the peak stress before the twin crosses the crystal does not agree, and
  the resolved shear stress around the twin tip was not compared. Against the simulation
  of the source of case A7 the stress differs by 9.5 MPa root mean square on the finest
  mesh.
- The other cases of `docs/17` section 7 against measurements or published simulations
  were not run: single-crystal pillars (A5), cyclic AZ31B (A8), stress around a twin
  (A9), nucleation at a grain boundary and transmission across it (A10), additively
  manufactured 316L (A11), a twin boundary pinned at precipitates against
  (liu 2019 precipitates) (A13).
- Case A6 (section 13): the three hardening numbers are a fit to one curve and one
  tensile axis, and the twinning stress is an input. The Lüders band of twins, the
  plateau and the twin volume fraction after the band were not modeled; the other
  orientations and the compression tests of (kawamura 2021 single) were not run. The
  shoulders and the grips of the specimen are not in the model: the run with free end
  faces and the run with held end faces on second-order elements bound the test, the
  latter on one mesh only, and the hardening numbers were fitted with the free loading
  alone.
- A twin with a tip that can be evaluated (case A4 as posed: in case A4c the band has
  crossed the plate at the strain at which the source reports the stress at the tip) and
  a check of the anisotropic boundary energy against a closed form (second half of case
  A1; the gradient coefficient that differs along and across the twin plane is used in
  section 11 and was not verified there on its own).
- The comparison of the two classes on the crystal of the micropillar tests (case A12 as
  posed, on case A5). Sections 8 and 9 make it on the crystal and the load of case A4.
- The network routes of the coupled solve of displacement and order parameter (PINNACLE
  Phase 53; the boundary under shear and the lamella plate on a network route) and the
  finite-strain form $F = F^e F^{tw}(\eta) F^p$.

## 16. References

- (allen 1979 antiphase) S. Allen, J. Cahn, "A microscopic theory for antiphase boundary motion and its application to antiphase domain coarsening", Acta Metallurgica 27 (1979) 1085-1095. doi:10.1016/0001-6160(79)90196-2
- (amirian 2022 evolution) B. Amirian, H. Jafarzadeh, B. E. Abali, A. Reali, J. Hogan, "Phase-field approach to evolution and interaction of twins in single crystal magnesium", Computational Mechanics (2022) 803-818. doi:10.1007/s00466-022-02209-3
- (clayton 2011 twinning) J. D. Clayton et al., "A phase field model of deformation twinning: Nonlinear theory and numerical simulations", Physica D: Nonlinear Phenomena (2011). doi:10.1016/j.physd.2010.12.012
- (hu 2026 microcrack) J. Hu, B. Xu, J. Xiong, C. Yu, G. Kang, "Crystal plasticity-twinning-fracture coupled phase field modeling of plastic deformation and microcrack initiation and propagation in Mg alloys", Journal of the Mechanics and Physics of Solids 217 (2026) 106823. doi:10.1016/j.jmps.2026.106823
- (kalidindi 1998 twinning) S. R. Kalidindi, "Incorporation of deformation twinning in crystal plasticity models", Journal of the Mechanics and Physics of Solids (1998). doi:10.1016/S0022-5096(97)00051-3
- (kawamura 2021 single) M. Kawamura et al., "Plastic deformation of single crystals of the equiatomic Cr-Mn-Fe-Co-Ni high-entropy alloy in tension and compression from 10 K to 1273 K", Acta Materialia 203 (2021) 116454. doi:10.1016/j.actamat.2020.10.073
- (liu 2018 integrated) C.-L. Liu et al., "An integrated crystal plasticity-phase field model for spatially resolved twin nucleation, propagation, and growth in hexagonal materials", International Journal of Plasticity 106 (2018) 203-227. doi:10.1016/j.ijplas.2018.03.009
- (liu 2019 precipitates) C.-L. Liu et al., "On the interaction of precipitates and tensile twins in magnesium alloys", Acta Materialia (2019). doi:10.1016/j.actamat.2019.07.046
- (liu 2021 kinetics) G. Liu et al., "Coupled crystal plasticity finite element-phase field model with kinetics-controlled twinning mechanism for hexagonal metals", Acta Materialia (2021). doi:10.1016/j.actamat.2020.11.002
- (rezaeehajidehi 2021 micromorphic) M. Rezaee-Hajidehi, S. Stupkiewicz, "Micromorphic approach to phase-field modeling of multivariant martensitic transformation with rate-independent dissipation effects", International Journal of Solids and Structures (2021). doi:10.1016/j.ijsolstr.2021.03.014
- (sadowski 2024 computational) P. Sadowski et al., "Deformation twinning as a displacive transformation: computational aspects of the phase-field model coupled with crystal plasticity", Computational Mechanics (2024). doi:10.1007/s00466-024-02533-w
- (tuma 2018 rateindependent) K. Tůma, S. Stupkiewicz, H. Petryk, "Rate-independent dissipation in phase-field modelling of displacive transformations", Journal of the Mechanics and Physics of Solids (2018) 117-142. doi:10.1016/j.jmps.2018.02.007
- (wang 2013 detwinning) H. Wang et al., "A crystal plasticity model for hexagonal close packed (HCP) crystals including twinning and de-twinning mechanisms", International Journal of Plasticity (2013). doi:10.1016/j.ijplas.2013.02.016
- (yaghoobi 2022 detwinning) M. Yaghoobi et al., "Deformation twinning and detwinning in extruded Mg-4Al: in-situ experiment and crystal plasticity simulation", International Journal of Plasticity 155 (2022) 103345. doi:10.1016/j.ijplas.2022.103345
