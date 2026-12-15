# Deformation twins with PINNACLE: the twin fraction of the constitutive law and a twin phase field with slip (Part VI)

Status 2026-12-14. Verification stage: seven single cases, each against a closed form or
against a limit of its own model, and one comparison of the two model classes (tier 2). No case of this part is compared with a
measurement yet, and no campaign was run; what is open is listed in section 10.
Plan: `docs/17_twin_boundary_fracture_research_plan.md`. Case documents: `docs/18`,
`docs/20`, `docs/24`, `docs/29`, `docs/30`. Reproduction: `docs/reproduce_twin.md`. Set-up of a case:
`docs/workflow_twin.md`. Every deck named here is a complete input: `pinnacle run <deck>`.
The companion report on fracture at twin boundaries is
`twin_fracture_pinnacle_benchmark_report.md` (Part VII).

**Results after this text (PINNACLE `feat/twin-boundary-fracture` at efdf750), not yet
worked into the sections below.** The sections describe the state of c67dc80. Three
results obtained since then change statements of this report and are documented in the
case documents until the report is revised. (i) The twin phase field of sections 4 to 8 has
no resistance to the motion of a boundary because its evolution law is viscous; with the
rate-independent part of the dissipation added (kernel `ac_dissipation_threshold`) a
boundary moves only above a stress, the strip of section 4 follows the closed forms of
that law, and the lamella of section 8 thickens at 32.5 MPa against 36.2 MPa of the
constitutive law (`docs/33`, tier 2). (ii) The elements of every run reported here are
linear; with second-order elements the mesh demand of an inclined boundary falls
(`docs/35`, tier 2). (iii) The twin law of sections 2 and 3 has been run on a polycrystal
of extruded Mg-4Al in compression and unloading and compared with the measured curve of
(yaghoobi 2022 detwinning): with the parameters of that source and no fit the stress is
−136 MPa at −1.86 % strain against −94 MPa measured and the twin fraction 0.18 against
0.22, so agreement with a measurement is not reached; element size explains a part of
the difference and the hardening law, which differs from the source's, is the open point
(`docs/34`, comparison of tier 4).

## Abstract

Deformation twinning carries a large part of the plastic strain of hexagonal metals and of
face-centered cubic alloys of low stacking-fault energy, and the twin boundary is a site
of stress concentration and damage. Two model classes are in use: a twin volume fraction
per twin system inside the crystal-plasticity law, which adds no field equation, and a
phase field for the twin, which resolves the boundary at the price of the mesh. Both were
added to the open framework PINNACLE as registered components, and this report gives their
first verification on magnesium. The volume-fraction law reproduces the closed form of a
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
nucleates, because the phase field as built has no resistance to the motion of a
boundary. Two limits were found that
decide how such cases can be set up: a resolved twin nucleus is at least two numerical
boundary widths thick, so a nucleation threshold has to be scaled to the mesh and cannot
be a twinning stress of the material; and a run in which the boundary profile itself
relaxes needs time steps below the relaxation time of the profile. Of the network routes
of PINNACLE only the stationary boundary was solved (profile and energy as on the
finite-element route, the place of the boundary not determined); they are not built for
the coupled twin field. The twinned volume of the constitutive law is
not reoriented, the phase field has no growth resistance that would stand for a twinning
stress, and the measured cases (single-crystal pillars, the Mg-4Al polycrystal) have not
been run.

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
resolve the interface width. No controlled comparison of the two classes on one problem
with cost was found in the literature search of `docs/17`, which was made on abstracts and
index summaries, not on full texts.

PINNACLE had neither class at its revision `3aafe4f`. Both were added on the branch
`feat/twin-boundary-fracture` in order of increasing resolution of the twin: the volume
fraction first, the phase field second, the coupling of the phase field to slip third.
This report documents the verification of each piece on the smallest case that has a
closed form. Magnesium is the material, as the best measured one; the measured cases
themselves (section 10) need a calibration campaign or data that are not in the
repository.

The report is organized by model. Section 2 gives the components, the references and the
revisions. Section 3 treats the volume-fraction law, sections 4 to 6 the twin phase field
(boundary at rest and under shear, a lamella in a magnesium plate, nucleation), section 7
slip next to the twin field. Section 8 puts the two classes side by side on one crystal
and one load. Section 9 gives the cost, section 10 the limits and what was not obtained.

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

The two classes share one description of the twin systems. The crystal library holds, per
lattice, the twin plane, the shear direction in the twinning sense and the shear, which
for the hexagonal modes follows from the axial ratio; the constitutive law reads its twin
systems there, and the material `transformation_strain` computes the transformation strain
and the plane normal of a variant from the same table, so that a deck states the crystal
and not the tensor.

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
(Phase 53) and are reported here as open, not as measured.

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
own run.

### 2.4 Accuracy tiers and provenance

Accuracy tiers follow `PROJECT_GUIDELINES.md` section 5: tier 1 is a consistency check
within the code, tier 2 agreement with an independent numerical or closed-form solution,
tier 3 agreement with a published result, tier 4 agreement with experiment. Every case of
this report is tier 2 or tier 1 as stated in its section; none is tier 3 or 4. Every
parameter carries a provenance tag: `reported_table`, `reported_text`, `derived`,
`assumed`. Values tagged `reported_table` were read from the cited table in the full
text; the literature survey behind section 1 was not.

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
times of Table 13.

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
(section 10).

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
| slip hardening | none | `assumed`; the Voce hardening of the source is not the hardening law of `dislocation_density_cp` |

The nucleation pair has another meaning in the source (a resistance of a twin-free grain
and a parameter of its twinning rule); the values are taken over, the rule is PINNACLE's.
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
  dependent without a length scale. It is off by default.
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
  a finer mesh is required (Part VII, section 4.5).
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
(a lamella from a seed with a tip); a through-thickness lamella has no tip.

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
| resistance to twinning | critical resolved shear stress 16 MPa, `reported_table`, (yaghoobi 2022 detwinning) Table 3; rate law `assumed` | none for a boundary that exists (mobility `assumed`); a threshold of the driving force for a nucleus, `assumed` |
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
third direction: an input read from a table. In class P a boundary that exists moves
under any driving force, so the stress during growth is what the mobility needs at the
applied rate, 2 to 6 MPa here, and it falls with the rate. A nucleus needs the threshold
of the nucleation rule, a driving force of 40 MPa, which the elastic plate reaches at
622 MPa; the event comes at 795 MPa, and after it the stress is negative while the
nucleus is held (section 6.4). The volume-fraction law on the mesh of the plate gives the
stress of the two-element run within 0.03 MPa and its twin fraction within
$2\times10^{-6}$.

*Use.* The phase field as built answers where a twin is, on which plane and how thick;
its stress-strain curve is not that of the crystal. The volume-fraction law answers at
which stress the crystal twins and how much, and says nothing on where. A measured
single-crystal curve can be compared with the volume-fraction law at once, and with the
phase field only after a resistance to the motion of the boundary, or a mobility and a
nucleation rule calibrated on that curve, takes the place of the critical resolved shear
stress.

### 8.5 What to expect when the parameters change

- **Loading rate.** The class P stress during growth scales with the rate over the
  mobility (section 5.5); the class V plateau changes by the rate factor of the flow
  rule only (section 3.5).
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

## 9. Computational cost

**Table 13.** Wall times on the compute host (one process, four threads, float64).

| Case | Section | Unknowns | Steps | Wall time |
|---|---|---|---|---|
| A3, three decks | 3 | 2 elements, 18 slip and 6 twin systems per point | 40 / 10 / 40 | 13 s together |
| A1, boundary at rest | 4 | 1,206 | 120 | 3 s |
| A2, boundary under shear | 4 | 1,206 | 60 | 3 s |
| A4, seeded lamella | 5 | 7,503 | 80 | 52 s |
| A4, nucleation | 6 | 7,503 | 60 and cuts | 72 s |
| B7a, lamella with damage | 7 | 10,004 | 24 | 39 s |
| B7b, the same with slip | 7 | 10,004 and 9,600 points with 36 slip systems on two lattices | 24 | 72 s |

All cases are desktop runs. The cost that decides the use of the phase-field class is not
in this table: a twin boundary resolved with six elements per half-width, as a result on
the boundary requires, multiplies the elements of the plate by nine in two dimensions
(Part VII, section 4.5); the global-local pipeline of Part VII, section 6, is the answer
developed for that, and the refinement of the mesh during a run where the order
parameter varies (Part VII, section 8.9) the one that needs no region chosen before the
run: on the lamella plate with damage it reproduces the plate with every element divided
at 47 % of its elements and a third of its time.

## 10. Limits and what was not obtained

**Limits of the models as built.**

- Volume-fraction law: the lattice of the twinned volume is not reoriented, so the law
  gives the onset, the plateau, the twin fraction and its reversal, and not the hardening
  after exhaustion. The 0-D network route refuses a material with twin systems.
- Twin phase field: small strain, although the twinning shear is 0.13 and
  (liu 2018 integrated) uses finite strain; one isotropic stiffness for parent and twin;
  one order parameter, so variants do not compete. The lattice may differ from element to
  element (PINNACLE Phase 62; three grains in Part VII, section 5.5), but the order
  parameter is one field over the mesh: a twin that reaches a grain boundary continues
  into the neighbor as the twin of that lattice, without the resistance a boundary has.
- Twin phase field: no resistance to the motion of a boundary that exists. The stress
  while a twin grows is set by the mobility and the loading rate, not by a critical
  resolved shear stress (section 8); a stress-strain curve of this class is not that of
  a crystal until such a resistance, or a calibrated mobility, is part of the model.
- Slip beside the twin: small strain, with a slip of 0.29 at the blocked end; the mixture
  rule in the diffuse boundary is the implementation's; plane strain only in two
  dimensions.
- The boundary energy of the magnesium plates is numerical (4.4 J/m²), and the mobility
  and the barrier are those a model paper used for a qualitative comparison.

**Not obtained.**

- Any tier 3 or tier 4 agreement. The measured cases of `docs/17` section 7 are open:
  single-crystal pillars (A5), CrMnFeCoNi and CrCoNi single crystals (A6), the extruded
  Mg-4Al polycrystal with twin area fraction against strain (A7), cyclic AZ31B (A8),
  stress around a twin (A9), transmission across a grain boundary (A10), additively
  manufactured 316L (A11). Case A7 has its tables extracted and its data set located; it
  needs the texture, a calibration of the slip hardening (a multi-run campaign) and the
  reorientation of the twinned volume.
- A twin with a tip (case A4 as posed) and the anisotropic boundary energy (second half
  of case A1).
- The comparison of the two classes on the crystal of the micropillar tests (case A12 as
  posed, on case A5). Section 8 makes it on the crystal and the load of case A4.
- The network routes of the coupled solve of displacement and order parameter (PINNACLE
  Phase 53; the boundary under shear and the lamella plate on a network route) and the
  finite-strain form $F = F^e F^{tw}(\eta) F^p$.

## 11. References

- (allen 1979 antiphase) S. Allen, J. Cahn, "A microscopic theory for antiphase boundary motion and its application to antiphase domain coarsening", Acta Metallurgica 27 (1979) 1085-1095. doi:10.1016/0001-6160(79)90196-2
- (clayton 2011 twinning) J. D. Clayton et al., "A phase field model of deformation twinning: Nonlinear theory and numerical simulations", Physica D: Nonlinear Phenomena (2011). doi:10.1016/j.physd.2010.12.012
- (hu 2026 microcrack) J. Hu, B. Xu, J. Xiong, C. Yu, G. Kang, "Crystal plasticity-twinning-fracture coupled phase field modeling of plastic deformation and microcrack initiation and propagation in Mg alloys", Journal of the Mechanics and Physics of Solids 217 (2026) 106823. doi:10.1016/j.jmps.2026.106823
- (kalidindi 1998 twinning) S. R. Kalidindi, "Incorporation of deformation twinning in crystal plasticity models", Journal of the Mechanics and Physics of Solids (1998). doi:10.1016/S0022-5096(97)00051-3
- (liu 2018 integrated) C.-L. Liu et al., "An integrated crystal plasticity-phase field model for spatially resolved twin nucleation, propagation, and growth in hexagonal materials", International Journal of Plasticity (2018). doi:10.1016/j.ijplas.2018.03.009
- (liu 2021 kinetics) G. Liu et al., "Coupled crystal plasticity finite element-phase field model with kinetics-controlled twinning mechanism for hexagonal metals", Acta Materialia (2021). doi:10.1016/j.actamat.2020.11.002
- (sadowski 2024 computational) P. Sadowski et al., "Deformation twinning as a displacive transformation: computational aspects of the phase-field model coupled with crystal plasticity", Computational Mechanics (2024). doi:10.1007/s00466-024-02533-w
- (wang 2013 detwinning) H. Wang et al., "A crystal plasticity model for hexagonal close packed (HCP) crystals including twinning and de-twinning mechanisms", International Journal of Plasticity (2013). doi:10.1016/j.ijplas.2013.02.016
- (yaghoobi 2022 detwinning) M. Yaghoobi et al., "Deformation twinning and detwinning in extruded Mg-4Al: in-situ experiment and crystal plasticity simulation", International Journal of Plasticity (2022). doi:10.1016/j.ijplas.2022.103345
