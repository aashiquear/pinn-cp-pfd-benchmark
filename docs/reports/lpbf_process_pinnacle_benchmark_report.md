# Laser powder bed fusion process modeling with PINNACLE: heat transfer, grain structure and process stress, benchmarked on NIST AM Bench alloy 718 and on a published 316L case (Part V)

Status 2026-12-07. This report covers the laser powder bed fusion process chain at the
resolution a single workstation GPU can run: heat transfer, melt-pool flow under a flat
surface (reported separately from the conduction results) and under a free surface,
grain structure, tensile response with a calibrated crystal-plasticity set, process
stress, and process defects (indicators, their validation against published data, and
gas pores as tracers). Decks of the full-resolution cases and of a wide build column with flow
for a multi-GPU machine are shipped and not run (decision of the author). What is not
done is listed in section 9. Plan: `docs/15_lpbf_process_modeling_plan.md`; notebook with
provenance tables: `docs/16_lpbf_notebook.md`; reproduction: `docs/reproduce_lpbf.md`;
every run: `docs/run_ledger.md`. The development, verification and cost of the runs on
several GPUs are a report of their own:
`docs/reports/multi_gpu_decomposed_runs_report.md`; section 8.2 here keeps the
cost-benefit assessment. Section 6.15 reports a process-window study run with these
components on eight H200 cards (run set H200-A, reported from note A, not rerun here),
checks it against the NIST data, and lists what it changed in PINNACLE. Section 6.16
reports the acceptance runs of those changes on the same machine (run set H200-B,
reported from note B) and what they changed in turn. The run sets and the notes are
defined in section 6.15. Section 6.17 derives the reference values of that comparison from the NIST
records (grain statistics of the 3-D EBSD volume, porosity from the tomography), checks
the published builds against their articles, and reports follow-up runs. PINNACLE revision: `master` at 4dfa958 (merge commit 0fcf179 of pull request 29 and one fix of decomposed runs after it) holds everything this report uses.
The runs were made on its ancestors: branch `feat/multi-gpu-and-am-process` for sections
6.1 to 6.14, 7 and 8; branch `feat/multi-gpu-and-am-feature-update` for the changes of
sections 6.15.6 and 6.16.8 and for sections 6.17 and 6.18 (commit per run set, section 6.15).

## Abstract

Laser powder bed fusion sets the grain structure, the strength and the residual stress of
a part through a chain of heat transfer, melt-pool flow, solidification and thermally
driven plasticity. This report adds that chain to the PINNACLE framework as registered
components that are composed in input decks, and checks it at the resolution of one
workstation GPU against the NIST AM Bench measurements on alloy 718 and against a
published crystal-plasticity simulation of a 316L track. The model is an enthalpy heat
equation with latent heat, a moving volumetric beam and surface losses; a weakly
compressible flow of the liquid under a flat surface with thermocapillary shear, recoil
pressure, buoyancy and mushy-zone drag; a multi-order-parameter grain model with melting,
epitaxial regrowth and nucleation, advanced together with the temperature; and
finite-strain crystal plasticity, loaded by the stored temperature history or by a tensile
test. The components reproduce reference solutions (Stefan front within 0.9 %, a
constrained heated crystal within 0.02 %, natural convection within 0.4 %, a lid-driven
cavity within 3.5 %). For seven bare-plate tracks, with two heat-source parameters fitted
on two of them, conduction alone gives the melt-pool width within 8 % for six tracks and
a depth 15 to 44 % too small for the four deepest (keyhole) tracks; adding the flow
changes the errors over the seven tracks from 23.4 to 21.0 % rms in depth and from 8.6 to
6.3 % rms in width, and a flat surface does not carry the measured dependence of depth
on spot size. A parametric network surrogate trained on 30 finite-element tracks
reproduces the finite-element depth and width within 1 % and inherits its error against
the measurements. Three crystal-plasticity parameters, started from a published-data fit
of the author's toolkit and calibrated by Gauss-Newton on a 216-grain polycrystal,
reproduce the measured tensile curve within 2.7 MPa rms; three grain realizations give a
yield stress of 695 $\pm$ 4 MPa against 691 $\pm$ 3 MPa measured. A four-layer build
column of 129,600 elements runs in 80 min; at its 10 um mesh the median grain diameter
(37.7 $\pm$ 0.9 um over three seeds) is three times the measured one, the texture
fractions change with the seed by as much as they differ from the measurement, and a
cube cut from the first column is 15 % too soft at yield: grain size,
texture and the property predicted from them are not results of the coarse check. For
the 316L track, after the relaxation stage of the published procedure, the stress pattern
agrees with the published simulation, the compression below the track is 10 to 30 %
larger and the tension in the track 2 to 5 times larger under substitute thermal and grain
inputs. A crystal-plasticity body of the four-layer column, loaded by its temperature and
consolidation history on a mesh of one element per layer, ends with tension of 110 to
180 MPa in the built layers and compression of up to 660 MPa in the plate. Defect
indicators are reported for lack of fusion (unmelted material and the overlap rule agree
on where it starts), keyhole mode (all seven tracks; a heat-source depth taken from the
keyhole number gives 21.1 % rms depth error without a fitted depth) and solidification
cracking (three published indices; the casting threshold of the pressure-drop criterion
is exceeded everywhere, so the result is a relative map). Against published data the
keyhole number is supported (it separates deep from shallow measured depressions with an
area under the ROC curve of 0.99, and its threshold of 6 transfers to mode labels of
alloy 718 when the properties are taken at the liquidus), the overlap rule finds 96 % of
the rows labelled lack of fusion and over-calls the rest, and the other indicators
remain unvalidated. With the surface of the pool free to move under the vapor recoil,
and no penetration depth of the beam, the depth error over the seven tracks falls from
21 to 23 % rms to 13.8 %, the deepest track is 15 % too deep where conduction left it
44 % too shallow, the width becomes 13 to 17 % too large, and gas enclosed below the
surface appears only in the tracks of highest keyhole number. Gas pores followed as
tracers in a three-track layer are lost at the surface in seven cases of eight. With the mesh cut into parts, one process and one GPU per part, the
column with flow and grains advances 3.8 times faster on four cards and the stress stage
3.7 times, with the fields of the single run (assessment in section 8.2, full account in
a separate report). Decks of the full-resolution cases (up to 23.8 million elements) and
of a wide build column with flow for a multi-GPU machine are shipped and have not been
run.

The chain was run over a process window of alloy 718 on eight H200 cards (run set
H200-A: 92 runs at 10 um in 45 card-hours; section 6.15, reported from note A and not
rerun here). Six of the seven NIST tracks come out the same to 0.1 um on that machine and
on the host of this report. Conduction patches find whether lack of fusion occurs at 19
of 20 published points with a measured density, and give 8 to 26 times too little of it
at four of the five lack-of-fusion points. Free-surface patches over powder layers lost
the powder a track did not melt, which was outside the model then. PINNACLE was changed
(powder laid as material at a packing fraction, progress lines, restart and recovery,
grain statistics, deck writers and reductions), and the change was tested on the same machine on
56 more decks in about 125 card-hours (run set H200-B; section 6.16, from note B, not
rerun here).
All 23 free-surface patches now keep their metal within 2 %, and the keyhole patches run
to the end. The amount of lack of fusion at three published builds is still 14 to 80
times too small, and smaller when only enclosed voids are counted; the assumed packing
fraction is the most sensitive input. A depth-dependent absorptivity brings five of the
seven NIST tracks within 10 % in depth and widens all of them, so the test of that need
is not met. The beam followed as rays with Fresnel absorption and mirror reflections
(section 6.18) is verified on grooves of known absorbed share (within 2 % at 20 elements
across a 90 degree groove) and does not reproduce the tracks: at the absorptivity of a
flat liquid surface (0.32) the computed depression stays too shallow to return light,
and the absorbed share is 0.32 at all seven conditions for which NIST measured a
coupling of 0.55 to 0.73 (0.44 against 0.73 for the one condition repeated at 5 um). The keyhole-porosity test could not be made: the pools reached the bottom of
the plate. Five defects found by these runs are fixed in PINNACLE (plate sized to the
pool, pool depth measured from the plate surface, enclosed voids, pockets at the mesh
boundary, grain intercepts of complete runs). The reference values of these comparisons
were then derived here from the NIST records (section 6.17). The 3-D EBSD volume has mean
intercepts of 11.8, 13.8 and 13.0 um between boundaries of 15 degrees, a random texture
and a Taylor factor of 3.05; the computed grains at 10 um elements are 2.0 times too
coarse when the map is sampled at the same 10 um, and elongated in the layer plane where
the measured grains are equiaxed. The tomography of the same leg gives a porosity of
0.003 to 0.007 %, about a hundredth of what the pore tracers give with the assumed gas
content of the powder. Of the published builds used as references, two are confirmed
from their articles and the others are not verified. Eight cards run the 5 um deck 9.0 times as
fast as one; twelve layers at 5 um with a free surface are 9.7 days, and 2 um is out of
reach.

## 1. Introduction

Laser powder bed fusion (LPBF) builds a metal part by melting thin powder layers with a
scanning laser. The properties of the part are set by a chain of events at very different
scales: the laser melts a pool some hundred micrometers wide that moves at about a meter
per second (khairallah 2016 meltflow); the pool freezes within a millisecond into grains
whose size, shape and orientation depend on the temperature gradient and the front speed;
and the steep thermal cycles leave stresses of the order of the yield stress between and
inside those grains (chen 2019 microscale). Process models follow the same chain: a
thermal or thermal-fluid simulation, a grain-structure simulation driven by its
temperature field, and a mechanics simulation on the resulting grains.

Three families of published chains exist. The first resolves the pool with a
powder-scale thermal-fluid model and grows the grains with a phase field
(yang 2021 grain; chadwick 2021 grain) or from a finite-element temperature field
(liu 2018 sitespecific), then runs crystal plasticity for the stress left by the process
(grilli 2022 elimination; hu 2022 residual) or for the properties of the built material
(liu 2020 integration). The second uses a heat-conduction or thermal-fluid model with a
cellular automaton for the grains (gandin 1994 cellular; rolchigo 2022 exaca) and crystal
plasticity for properties, at exascale in (rolchigo 2025 credibility) and across process
maps in (briffod 2025 mapping). The third replaces a stage by a network: physics-informed
networks for the temperature and flow of a pool (zhu 2021 meltpool; liao 2023 hybrid;
hosseini 2023 singletrack) and a graph network for the phase-field grain model
(xue 2022 graph). A recent model couples phase field and crystal plasticity in both
directions (sun 2026 coupled). Kinetic Monte Carlo (rodgers 2017 montecarlo) and the
comparison of phase-field and cellular-automaton grain competition
(elahi 2023 competition) complete the picture, and GPU finite elements have reached the
thermal problem at part scale (dugast 2021 partscale; xue 2023 jaxfem).

Two difficulties are common to these chains. The stages are separate codes that exchange
files, so a change of mesh or of physics in one stage is a change of interface in the
next. And the validation data are rarely public in full: the chain of (hu 2022 residual)
is anchored by melt-pool sizes, grain statistics and in-situ lattice strains, but its
thermal-fluid field and its measured orientations are not available to a reader. The NIST
AM Bench series closes the second gap for alloy 718: commanded scan paths, single-track
melt pools (weaver 2024 meltpool), in-situ thermography, large-area and
three-dimensional EBSD (levine 2024 microstructure), residual strains
(phan 2025 residual) and tensile tests of the same builds are open
(levine 2024 outcomes).

This part of the study adds the process chain to PINNACLE, a framework in which a
simulation is composed from registered kernels, materials, services and executioners in
one input deck, with finite-element and network solution routes and NumPy or PyTorch
(CPU, NVIDIA CUDA, AMD ROCm) back ends. The questions are: can the chain be composed from
general components with no process-specific solver; what does each stage reproduce of
the open NIST measurements when it is run at the resolution of one workstation GPU; and
what must a user run on larger hardware to reach the measured grain scale. Section 2
gives the governing equations, section 3 the data, section 4 the method and section 5 the
workflow. Section 6 reports the verification against exact solutions and the results on
alloy 718 (conduction, the network surrogate, the build column without and with flow,
the tracks with melt-pool flow, the tensile case with its calibration, the process stress
of the column, and the defect indicators), section 7 the 316L case of
(grilli 2022 elimination), section 8 the cost, the assessment of the runs on several
GPUs and the standalone decks, and section 9 the limits and the work that remains.

## 2. Physics

### 2.1 Heat transfer with melting

The temperature $T(\mathbf x, t)$ obeys the enthalpy form of the heat equation,

$$\frac{\partial H}{\partial t} = \nabla\cdot\bigl(k\,\nabla T\bigr) + Q_b - Q_l,
\qquad H(T) = \int_{T_0}^{T} \rho c_p(\theta)\,d\theta + \rho L\,f_l(T), \tag{1}$$

with the volumetric enthalpy $H$, the volumetric heat capacity $\rho c_p$, the latent heat
of fusion per volume $\rho L$ and the liquid fraction

$$f_l(T) = s^2(3 - 2s), \qquad s = \min\!\Bigl(\max\!\Bigl(\frac{T - T_s}{T_l - T_s}, 0\Bigr), 1\Bigr), \tag{2}$$

between the solidus $T_s$ and the liquidus $T_l$. The latent heat is part of the enthalpy.
The apparent capacity is $C(T) = dH/dT = \rho c_p + \rho L\,df_l/dT$. The conductivity
depends on the temperature and on the state $\chi$ of the material point:

$$k = \begin{cases} k_g & \chi = 0 \text{ (no material)}\\
(1 - f_l)\,k_p + f_l\,k_L(T) & \chi = 1 \text{ (powder, never molten)}\\
(1 - f_l)\,k_S(T) + f_l\,k_L(T) & \chi = 2 \text{ (consolidated)} \end{cases} \tag{3}$$

A point becomes material when the build surface $z_s(t)$ passes it, and consolidated once
it has been molten; both are irreversible.

The laser is a Gaussian beam of power $P$ and $1/e^2$ radius $r_b$ whose absorbed
fraction $\eta$ is deposited below the surface with a decay length $\delta$:

$$Q_b = \frac{2\,\eta P}{\pi r_b^2\,\delta}\,
\exp\!\Bigl(-\frac{2 d^2}{r_b^2}\Bigr)\exp\!\Bigl(-\frac{z_s - z}{\delta}\Bigr),
\qquad z \le z_s, \tag{4}$$

with $d$ the distance from the beam axis in the layer plane. Its volume integral is
$\eta P$. Convection, radiation and evaporation at the surface are applied over a band of
thickness $b$ below it, because the surface moves through the mesh as layers are added:

$$Q_l = \frac{1}{b}\Bigl[h_c (T - T_\infty) + \epsilon\sigma_{SB}(T^4 - T_\infty^4)
+ (1 - \beta_r)\,L_v\,p_s(T)\sqrt{\frac{M}{2\pi R T}}\Bigr],\qquad
p_s = p_0 \exp\!\Bigl[\frac{L_v M}{R}\Bigl(\frac{1}{T_b} - \frac{1}{T}\Bigr)\Bigr]. \tag{5}$$

The last term is the Hertz-Knudsen evaporative loss with the Clausius-Clapeyron vapor
pressure (khairallah 2016 meltflow). On faces where the modeled block is cut out of a
larger part, heat leaves through a film condition $q = h_f (T - T_\infty)$ with
$h_f \approx k/L$.

No melt-pool flow is solved in this report: the liquid conducts with $k_L$, and the pool
surface stays flat.

### 2.2 Grain structure

The grains are $n$ non-conserved order parameters $\eta_i(\mathbf x, t)$, each standing
for one crystal orientation; $\eta_i = 1$ inside a grain of orientation $i$, and all are
zero in liquid, loose powder and empty space. They are advanced with the temperature:

$$\frac{\partial\eta_i}{\partial t} =
-L(T)\Bigl[m\Bigl(\eta_i^3 - \eta_i + 2\gamma\,\eta_i\sum_{j\ne i}\eta_j^2\Bigr)
- \kappa\nabla^2\eta_i\Bigr] - P\,g(T)\,\eta_i
+ D\,[1 - g(T)]\,c\,s_i\,\Bigl(1 - \sum_j\eta_j^2\Bigr)_{\!+}\eta_i . \tag{6}$$

The bracket is the multi-order-parameter grain-growth model with $m = 6\sigma/w$,
$\kappa = \tfrac34\sigma w$, $\gamma = 3/2$ for a boundary of energy $\sigma$ and width
$w$, and the Arrhenius mobility $L(T) = L_0\exp[-Q/(R\min(T, T_l))]$. The melt switch
$g(T)$ rises smoothly from 0 at $T_l - \Delta$ to 1 at $T_l$: the term $-P g\,\eta_i$
erases the grains in the liquid. The last term is epitaxial regrowth: grains at the pool
boundary grow into material that has cooled below the liquidus and holds no grain;
$c = 1$ in consolidated material and 0 elsewhere, so that empty space and powder stay
grain free. The selection factor of a cubic crystal,

$$s_i = \max\Bigl(s_{min},\ \max_k \bigl|\mathbf a^{(i)}_k\cdot\hat{\mathbf g}\bigr|^{\,p}\Bigr),
\qquad \hat{\mathbf g} = \frac{\nabla T}{|\nabla T|}, \tag{7}$$

with $\mathbf a^{(i)}_k$ the cube axes of orientation $i$, lets a grain with a cube axis
along the temperature gradient advance fastest (competitive growth); $p = 0$ removes the
selection. The regrowth front is a pulled front of speed $2\sqrt{D L\kappa}$: where that
exceeds the speed of the liquidus isotherm, the front follows the isotherm; where it does
not, undercooled grain-free liquid is left behind and can nucleate.

Nucleation follows the continuous law used in cellular-automaton models
(gandin 1994 cellular): sites of density $n_s$ carry critical undercoolings drawn from a
normal distribution $N(\Delta T_n, \Delta T_\sigma)$. A site that has been molten fires
when $T < T_l - \Delta T_c$ and it is still grain free; the new grain takes an
orientation drawn at random. Orientations of substrate grains and nuclei are uniform
random rotations; a grain keeps its orientation after solidification (plan, section 1).

### 2.3 Mechanics under a temperature history

The deformation gradient is split multiplicatively,

$$\mathbf F = \mathbf F^e\,\mathbf F^p\,\mathbf F^\theta\,\mathbf F^a, \qquad
\mathbf F^\theta = \lambda\,\mathbf I, \quad
\lambda = 1 + \bigl(\alpha + \tfrac12\alpha'\Delta T\bigr)\Delta T, \quad \Delta T = T - T_{ref}, \tag{8}$$

into elastic, plastic, thermal and activation parts. The crystal law is evaluated at
$\mathbf F\,\mathbf G$ with $\mathbf G = (\mathbf F^a)^{-1}/\lambda$; the second
Piola-Kirchhoff stress is $\mathbf S = e(T)\,\mathbb C : \mathbf E^e$ with
$\mathbf E^e = \tfrac12(\mathbf F^{eT}\mathbf F^e - \mathbf I)$, the Cauchy stress
$\boldsymbol\sigma = \mathbf F^e\mathbf S\mathbf F^{eT}/\det\mathbf F^e$, and the
equilibrium $\nabla_0\cdot\mathbf P = \mathbf 0$ is solved for the first
Piola-Kirchhoff stress $\mathbf P = J\boldsymbol\sigma\mathbf F^{-T}$ of the total
deformation. Plastic flow is crystallographic slip,

$$\mathbf L^p = \sum_\alpha \dot\gamma^\alpha\,\mathbf s^\alpha\otimes\mathbf m^\alpha, \qquad
\dot\gamma^\alpha = \dot\gamma_0\,\Bigl|\frac{\tau^\alpha}{f(T)\,\tau_c^\alpha}\Bigr|^{1/m}
\operatorname{sign}\tau^\alpha, \tag{9}$$

on the twelve $\{111\}\langle110\rangle$ systems, with the resolved shear stress
$\tau^\alpha$ and the dislocation-density resistance and evolution of PINNACLE,

$$\tau_c^\alpha = \tau_{c0} + \alpha_0\mu b\sqrt{\sum_\beta q_{\alpha\beta}\rho^\beta},\qquad
\dot\rho^\alpha = \frac{1}{b}\bigl(k_1\sqrt{\rho^\alpha} - k_2\rho^\alpha\bigr)|\dot\gamma^\alpha|. \tag{10}$$

Temperature enters through the thermal stretch $\lambda$, the factor on the slip
resistance (grilli 2022 elimination)

$$f(T) = k_A + k_B\exp[-k_C(T - T_{ref})], \tag{11}$$

and the stiffness factor $e(T) = \max(1 + c_E(T - T_{ref}), e_{min})$. For the power-law
flow rule the resistance factor is equivalent to the slip-rate multiplier $f^{-1/m}$.

A point at or above the melting temperature is molten: its stress is multiplied by a
residual factor $q_r$; at the end of every load step its plastic state is reset and its
activation deformation is set to the current one, $\mathbf F^a = \mathbf F/\lambda$, so
that it carries no strain. When it cools below the melting temperature the last
$\mathbf F^a$ stays, and the point solidifies free of stress in the shape it has. This is
the material-point form of the element elimination and reactivation of
(grilli 2022 elimination); no element leaves the mesh.

### 2.4 Flow of the liquid

The liquid of the pool is driven by the gradient of the surface tension along the free
surface (thermocapillary or Marangoni shear), by the vapor recoil and by buoyancy, and it
carries heat. The surface is kept flat (decision D2). The flow is modeled as weakly
compressible with a constant density $\rho$ (artificial compressibility,
chorin 1967 compressibility):

$$\frac{\partial\mathbf u}{\partial t} + (\mathbf u\cdot\nabla)\mathbf u
= -\frac{1}{\rho}\nabla p + \nabla\cdot(\nu_e\nabla\mathbf u)
- \beta\,(T - T_l)\,\mathbf g - D(f_l)\,\mathbf u + \mathbf s, \tag{13}$$

$$\frac{\partial p}{\partial t} + \rho c^2\,\nabla\cdot\mathbf u
= \nabla\cdot(\kappa_p\nabla p), \tag{14}$$

with the Boussinesq buoyancy (expansion coefficient $\beta$, gravity $\mathbf g$), the
drag of the mushy zone (voller 1987 mushy)

$$D(f_l) = A\,\frac{(1 - f_l)^2}{f_l^3 + \epsilon}, \tag{15}$$

which brings the solid to rest, the artificial sound speed $c$ and a pressure diffusivity
$\kappa_p$. For $c$ large against the flow speed the divergence of the velocity is small
and a steady flow is the incompressible one. The surface forces act in a band of
thickness $b$ (one element) below the surface,

$$\mathbf s_\parallel = \frac{f_l}{\rho\,b}\,\frac{d\gamma}{dT}\,\nabla_\parallel T, \qquad
s_n = -\frac{f_l\,c_r\,p_s(T)}{\rho\,b}, \tag{16}$$

the thermocapillary shear and the recoil pressure ($c_r = 0.54$ of the saturation
pressure $p_s$ of equation 5), directed into the body. Advection is stabilized by an
upwind viscosity, $\nu_e = \mu/\rho + \tfrac12 a_u |\mathbf u| h$. The heat equation 1
receives the advected enthalpy in conservative form,

$$\frac{\partial H}{\partial t} + \nabla\cdot\bigl[\mathbf u\,(H - H(T_l))\bigr]
= \nabla\cdot\bigl[(k + \tfrac12 a_u |\mathbf u| h\,C)\nabla T\bigr] + Q_b - Q_l. \tag{17}$$

## 3. Data

### 3.1 NIST AM Bench alloy 718 (primary benchmark)

All measurements are NIST's, read from the public records (local copy
`/mnt/extended/projects/ambench-data`; the records are cited, not redistributed).

**Table 1.** Records used. "Checked" means read from the NIST file for this report.

| link of the chain | record | content | used here |
|---|---|---|---|
| melt pool | (weaver 2022 trackdata), (weaver 2024 meltpool) | cross-section depth and width of bare-plate tracks, seven cases, three tracks and two sections each | targets of case K1; checked |
| process input | (lane 2022 builddata) | commanded scan path, plate thermocouples, powder | build parameters of case K2 (from the challenge description, see below) |
| thermal history | (lane 2023 thermographydata) | time above melting, solid cooling rate per layer | compared in case K2 (summary of the author's toolkit, not re-derived) |
| grain structure | (schwalbach 2024 sectioningdata), (levine 2022 microstructuredata), (levine 2024 microstructure) | 3-D EBSD of a 2.5 mm leg, 1 x 1 x 2.12 um voxels; large-area maps | reference numbers of case K2 (from an earlier analysis of the record, not re-derived) |
| tensile property | (benzing 2025 tensiledata) | eight specimens of the 2.5 mm legs | target of case K3; checked |
| residual strain | (levine 2022 residualdata), (phan 2025 residual) | part-scale diffraction strains, contour stress, deflection | not a target of a 0.6 mm block |

**Table 2.** Single-track targets of case K1, derived from the NIST workbook by
`scripts/lpbf_k1.py targets` (mean and sample standard deviation of six sections).

| case | power (W) | speed (mm/s) | beam D4$\sigma$ (um) | depth (um) | width (um) |
|---|---|---|---|---|---|
| 0 | 285 | 960 | 67 | 139.7 $\pm$ 1.9 | 136.3 $\pm$ 2.9 |
| 1.1 | 285 | 960 | 49 | 227.2 $\pm$ 3.2 | 106.2 $\pm$ 3.6 |
| 1.2 | 285 | 960 | 82 | 102.4 $\pm$ 1.1 | 141.7 $\pm$ 1.8 |
| 2.1 | 285 | 1200 | 67 | 109.7 $\pm$ 1.7 | 112.9 $\pm$ 1.7 |
| 2.2 | 285 | 800 | 67 | 176.5 $\pm$ 2.6 | 156.1 $\pm$ 4.9 |
| 3.1 | 325 | 960 | 67 | 166.1 $\pm$ 2.0 | 134.3 $\pm$ 2.5 |
| 3.2 | 245 | 960 | 67 | 116.9 $\pm$ 1.2 | 129.4 $\pm$ 1.6 |

Build parameters of the AMB2022-01 parts (285 W, 960 mm/s, hatch 110 um, layer 40 um,
beam D4$\sigma$ 77 um, 90 degrees between layers) are taken from the NIST challenge
description as recorded in the author's toolkit; they have not been read again from the
NIST page for this report. The 3-D EBSD reference values (median equivalent grain diameter
11.5 um; fractions of the build direction within 15 degrees of $\langle100\rangle$,
$\langle110\rangle$, $\langle111\rangle$: 0.10, 0.21, 0.10, against 0.10, 0.20, 0.14 for
random orientations) come from an earlier analysis of the record
(`ambench-data/agent`). The tensile answers are E = 123.6 $\pm$ 5.9 GPa, 0.2 % yield
690.7 $\pm$ 3.1 MPa, ultimate 951.6 $\pm$ 9.2 MPa, strain at ultimate 0.247 $\pm$ 0.020
(eight specimens, $10^{-3}$ /s).

**Table 3.** Thermal properties of alloy 718 used in every deck.

| quantity | value | provenance |
|---|---|---|
| solidus, liquidus | 1528.15 K, 1610.15 K | `reported_text` (hosaeus 2001 liquid) |
| density (reference volume) | 8190 kg/m$^3$ | `reported_table` (hosaeus 2001 liquid) |
| specific heat, solid | 425 to 634 J/(kg K), 298 to 1400 K (ten values); 659 at the solidus | `reported_table` (agazhanov 2019 thermophysical), (hosaeus 2001 liquid) |
| specific heat, liquid | 775 J/(kg K) | `reported_text` (hosaeus 2001 liquid) |
| conductivity, solid | 9.94 to 25.32 W/(m K), 298 to 1400 K, held to the solidus | `reported_table` (agazhanov 2019 thermophysical) |
| conductivity, liquid | 26.80 to 33.13 W/(m K), 1610 to 2073 K | `derived` (Wiedemann-Franz from the resistivity of (hosaeus 2001 liquid)) |
| heat of fusion | 196.85 kJ/kg | `reported_table` (agazhanov 2019 thermophysical) |
| boiling point, heat of vaporization, molar mass, recondensed fraction | 3186 K, 6.4 MJ/kg, 0.0588 kg/mol, 0.18 | `assumed` (values of the author's toolkit) |
| emissivity, film coefficient | 0.4, 10 W/(m$^2$ K) | `assumed` |
| plate temperature | 296.65 K (bare-plate tracks), 353.15 K (builds) | `assumed` |
| powder conductivity | 0.3 W/(m K) | `assumed` |

The volumetric capacity is $\rho_0 c_p(T)$ with the room-temperature density, because the
mesh is fixed. The heat of fusion of the pulse-heating study (290 kJ/kg between solidus
and liquidus, sensible heat included) is the alternative value; it was not run.

### 3.2 316L single track (secondary benchmark)

The single track of (grilli 2022 elimination): a representative volume of
200 x 160 x 108 um of 316L, 150 W, 700 mm/s, crystal plasticity with temperature-dependent
properties in MOOSE, loaded by the temperature field of a powder-scale thermal-fluid
simulation. The values taken from the paper, those derived and those assumed are listed
in the notebook, section 7. Two inputs of the paper are not public and are replaced: the
thermal-fluid temperature field (here: conduction, equations 1 to 5, with an assumed beam)
and the grain structure with EBSD orientations (here: 844 Voronoi grains of the mean size
the paper states, 16 um, with uniform random orientations). The comparison is therefore
with a published simulation under substitute inputs (tier 3, qualitative).

## 4. Method

### 4.1 Components

Every term of section 2 is a registered PINNACLE component, added for this part (ADR 0047
to 0057); a process deck names them like any other physics.

**Table 4.** Components and the equations they carry.

| component | kind | carries |
|---|---|---|
| `phase_change_thermal` | material | $H(T)$, $C(T)$, $f_l$, $k(T, \chi)$ of equations 1 to 3, from constants or tables |
| `enthalpy_time_derivative` | kernel | $\partial H/\partial t$ |
| `phase_change_conduction` | kernel | $\nabla\cdot(k\nabla T)$ |
| `beam_heat_source` | kernel | $Q_b$ of equation 4 along a scan path |
| `surface_heat_loss`, `far_field_heat_loss` | kernels | $Q_l$ of equation 5; film exchange on cut faces |
| `scan_path` | utility | way-points from a file or a raster; beam state; build-surface height $z_s(t)$ |
| `process_state` | utility (service) | state $\chi$ per element, freezing records ($G$, cooling rate, direction, time), melt-pool measures per step, the temperature of the block after the dwell between layers, the stored temperature series |
| `thermal_grain_growth` | kernel | equation 6 with equation 7 |
| `undercooling_nucleation` | utility (service) | nucleation sites and seeds |
| `thermal_load` with `stress_divergence_cp thermal_load` | utility, kernel option | equations 8 and 11, stiffness factor, molten points |
| `release_time` on a `dirichlet` condition | boundary-condition option | a fixed wall removed at a given time of a `cp_quasi_static` run (relaxation stage) |
| `flow_momentum`, `flow_continuity` | kernels | equations 13 to 15 (weakly compressible flow, drag taken implicitly at the nodes) |
| `thermocapillary_shear` | kernel | equation 16 |
| `flow_heat_advection` | kernel | the advection term of equation 17 |
| `field_series` | function | a stored field in time, interpolated in space and time (the hand-off of the temperature to the mechanics deck) |
| `beam_heat_source penetration_model = keyhole_number` | kernel option | the decay length of the source from the keyhole number of the scan segment (section 6.7) |
| `defect_indicators` | utility (service) | lack-of-fusion, keyhole and balling indicators of a run (section 6.8) |
| `cracking_indicators` | utility (service) | solidification-cracking indicators from the freezing record and a solid-fraction curve (section 6.10) |
| `phase_advection`, and the key `phase` on the thermal and flow kernels | kernel | a free surface of the melt: phase field moved by the liquid, surface stress, recoil, beam and losses on the moving surface (section 6.13) |
| `pore_tracers` | utility (service) | gas pores as tracers in the pool; gas pockets enclosed below a free surface (sections 6.13, 6.14) |
| `scan_path recoat`, `process_state hold_scan_until_solid`, `stop_when_solid` | options | the next layer spread at the end of the layer dwell; the scan held until the material is solid; the run ended when the path is over and all is solid (section 8.3) |

### 4.2 Discretization and solution

The thermal and grain kernels are point terms of PINNACLE's block system on trilinear
hexahedra with eight Gauss points. Two executioners serve them without change of the deck
beyond the `[Executioner]` block. `pf_fem_transient` takes backward-Euler steps and solves
each by Newton's method with the exact tangent; the storage term is split into a constant
mass matrix and the remainder $[H(T) - H(T^n) - C_{ref}(T - T^n)]/\Delta t$, so that a
step conserves the enthalpy, latent heat included. `pf_fem_explicit` takes forward-Euler
steps with a lumped mass,

$$T^{n+1} = T^n - \Delta t\,\frac{R(T^n)}{M_L\,C(T^n)/C_{ref}}, \tag{12}$$

on NumPy arrays or on device tensors; it is the route of every three-dimensional case
here. Its stability limit on a mesh of size $h$ is $\Delta t \le h^2/(6a)$ with the
diffusivity $a = k/C$; the decks use 0.8 of the limit of the liquid. The latent heat
enters equation 12 through $C(T^n)$, which is accurate while the temperature changes by
much less than the melting range per step.

With flow, velocity and pressure are two more variables of the same deck. They exchange
a wave of speed $c$; advanced together from the old state the pair is unstable for every
step, so the executioner advances the temperature first, then the velocity, then the
pressure from the new velocity (`staged_variables`), several times per thermal step
(`staged_substeps`), with $c\,\Delta t_{flow} \le 0.6\,h/\sqrt3$. The drag of equation
15 is a backward-Euler step at the nodes. The advected enthalpy of equation 17 is tested
with the gradient of the shape functions, the adjoint of the divergence of equation 14:
the enthalpy of the body is then conserved whatever the divergence of the discrete
velocity is.

The temperature and the order parameters are two variables of one deck and are advanced
together; no file is exchanged between the thermal and the grain stage. The numerical
parameters of equation 6 are tied to the mesh and the step: boundary width $w = 4h$,
$L(T_l)\kappa$ at 45 % of $h^2/(6\Delta t)$, $P\Delta t \le 0.5$, $D\Delta t \le 0.4$.

The mechanics deck is a finite-strain crystal-plasticity solve
(`cp_quasi_static`, total-Lagrangian balance, backward-Euler slip update with the
consistent tangent, sparse direct solver). The thermal map of equation 8 is applied
around the constitutive evaluation: the law is called at $\mathbf F\mathbf G$, its Cauchy
stress is passed on, and its tangent is contracted with $\mathbf G$. Before every attempt
of a load step the temperature of the quadrature points is set from the stored series
(element mean of the nodal values).

### 4.3 Calibration and what is fitted

The heat source has two free parameters, $\eta$ and $\delta$ (decision D5). They are
fitted on cases 0 and 1.2 by Gauss-Newton steps on the relative errors of depth and width,
and the other five cases are held out. The grain stage has numerical parameters (section
4.2) and three physical ones that are assumed here and are to be calibrated on the fine
mesh: site density, critical undercooling, and the selection exponent $p$. The 316L case
has no fitted parameter.

### 4.4 Accuracy tiers

Verification against exact solutions is tier 2, as is the agreement of a run cut into
parts with the single run of the same deck (section 8.2). Comparisons with the NIST
measurements are tier 4; for the two fitted single-track cases the agreement is a calibration, for the five
held-out cases a prediction. The comparison of the 316L case is tier 3 and qualitative
(substitute inputs).

## 5. Workflow

Each case is a PINNACLE deck; the scripts only generate decks from a study deck, run them
and reduce their output. Steps and commands are in `docs/reproduce_lpbf.md`.

**Table 5.** Cases, decks and scripts.

| case | decks | script | output reduced |
|---|---|---|---|
| verification | PINNACLE `examples/fem/additive_process/*.i` | PINNACLE tests | fronts, fields, stresses against closed forms |
| K1 single tracks | `decks/lpbf/in718/k1/k1_study_h10.i` (and `_start`, `_h5`), generated `cases/<tag>/case*.i` | `scripts/lpbf_k1.py targets, decks, run, collect, figure, fit` | depth and width from the peak temperature of every element (isotherms of solidus and liquidus, interpolated) |
| K2 build column | `decks/lpbf/in718/k2/k2_column_h10.i`, `k2_column_full_h5.i`, `k2_column_full_h2p5.i` | `scripts/lpbf_column.py run, grains, figure` | grains as connected regions of one order parameter; size, extent, texture fractions |
| 316L track | `decks/lpbf/ss316l/track_thermal_h8.i`, `track_mechanics_h8.i` (and `_h4`, `_seed2`, `_seed3`) | `pinnacle run`; `scripts/lpbf_orientations.py`; `scripts/lpbf_mechanics.py run, summary`; `scripts/lpbf_figures.py stress` | element means of stress and plastic strain; history |
| K1 tracks with flow | `decks/lpbf/in718/k1/k1_flow_study_h10.i`, generated `cases/flow_h10/case*.i` | `scripts/lpbf_k1.py`; `scripts/lpbf_run.py`; `scripts/lpbf_animate.py track` | depth and width; velocity; animations |
| K2 column with flow | `decks/lpbf/in718/k2/k2_column_flow_h10.i`; wide block: `k2_column_flow_wide_h<size>.i` | `scripts/lpbf_column.py run, grains, thermal, figure, dwell`; `scripts/lpbf_animate.py column`; `scripts/lpbf_column_wide.py` | as K2; liquid elements at the start of every track |
| K3 tensile case | `decks/lpbf/in718/k3/k3_cube_n6_seed*.i`, `cal_<i>_*.i`, `k3_cube_ebsd_cube1.i` | `scripts/lpbf_k3_targets.py`; `scripts/lpbf_k3.py run, calibrate, cube, ebsd` | engineering stress-strain curve |
| K4 column stress | `decks/lpbf/in718/k4/k4_column_stress_h30.i` (and `_h20`) | `scripts/lpbf_mechanics.py cooldown, run`; `scripts/lpbf_figures.py column_stress` | layer means of stress; history |
| keyhole-number source, defect and cracking indicators | `decks/lpbf/in718/k1/k1_keyhole_study_h10_*.i`; `decks/lpbf/in718/defects/lof_hatch*_h10.i`, `cracking_hatch110_h10.i` | `scripts/lpbf_k1.py`; `scripts/lpbf_run.py`; `scripts/lpbf_defects.py law, tracks, figure, compare, column, cracking` | reports of the two services; tables and figures |
| K1 with a free surface | `decks/lpbf/in718/k1/k1_free_surface_study_h10.i`, `_b.i` (template `k1_free_surface_template.i`) | `scripts/lpbf_k1.py`; `scripts/lpbf_defects.py compare`, `pockets`; `scripts/lpbf_animate.py track` | depth and width of the melted section, depression depth, enclosed gas per frame |
| gas pores as tracers | `decks/lpbf/in718/defects/pores_flow_h10.i` | `scripts/lpbf_run.py`; `scripts/lpbf_defects.py pores` | fate, depth and size of the pores, gas porosity |
| validation of the defect indicators | published data sets (`data/lpbf/defects/raw/*/SOURCE.md`) | `scripts/lpbf_defects_validate.py all` | ROC areas, confusion counts, thresholds |

The order within the chain is: thermal deck (alone for K1; with the grains for K2), then
the mechanics deck, which reads the temperature series the thermal deck wrote and an
orientation point file. Runs on the GPU host use a copy of the PINNACLE working tree and
`backend = torch`, `use_gpu = true`, `precision = float64`.

## 6. Results on alloy 718

### 6.1 Verification of the components

**Table 6.** Verification cases (PINNACLE examples; tier 2).

| case | quantity | computed | exact |
|---|---|---|---|
| melting front driven by a hot wall (two-phase Stefan problem), implicit | front position at $t = 0.1$ | 0.2993 | 0.2972 (+0.7 %) |
| the same, explicit | front position | 0.2997 | 0.2972 (+0.9 %) |
| the same | temperature profile | within 0.004 (implicit) of the exact profile on a range of 1.5 | |
| one track of a moving beam on a block, mesh size equal to the beam radius | temperature between 0.3 and 0.8 from the beam, behind and beside it | 5.6 % rms, 17 % at most | Rosenthal moving point source (rosenthal 1946 moving) |
| the same | stored energy at the end of the track | 5.0009 (NumPy), 4.9989 (Torch, 64,000 elements) | 5.0 supplied |
| Torch against NumPy, same mesh | nodal temperatures | equal to $10^{-9}$ | |
| constrained cubic crystal heated by 20 K | stress | $-167.08$ MPa, hydrostatic | $-(C_{11} + 2C_{12})\alpha\Delta T = -167.1$ MPa (small strain) |
| free crystal heated by 20 K | stress; displacement | zero; $\alpha\Delta T\,\mathbf x$ | the same |
| constrained crystal heated through melting and cooled | stress while molten; at the end | below 2 % of the stress before melting; $+10.76$ GPa | tension of the cooling range after freezing |
| assembled tangent behind the thermal map (non-uniform temperature, plastic flow, both property factors, a re-referenced element) | $\lVert K\,\delta u - \delta R\rVert / \lVert\delta R\rVert$ | below $10^{-5}$ | zero |
| grain kernel | tangent; melting, regrowth and rest in the three temperature regimes; selection factor of a crystal turned by 45 degrees | central differences reproduced; signs as expected; 1/4 | $\cos^4 45^\circ = 1/4$ |

The finite melting range (the latent heat is released over 2.7 % of the temperature span
in the Stefan case) and the first-order time integration account for the front error. The
Rosenthal comparison is limited by the mesh (one element per beam radius) and by the
finite beam and block.

### 6.2 Case K1: single tracks (conduction only)

Mesh 10 um (73,500 elements), 480 explicit steps to 1.2 ms, 23 s per case on the GPU host.
Figure 1 shows the baseline track; Figure 2 and Table 7 compare the seven cases.

![Figure 1](../../figures/lpbf/k1_case0_section_h10.png)

**Figure 1.** Case 0 (285 W, 960 mm/s, beam D4$\sigma$ 67 um), 10 um mesh, calibrated
source: peak temperature reached by every element in the plane across the track at
mid-length, with the solidus and liquidus isotherms and the measured width and depth
(dashed).

![Figure 2](../../figures/lpbf/k1_cross_sections_h10.png)

**Figure 2.** Computed against measured melt-pool depth and width of the seven cases
(calibrated source). The bar spans the solidus and liquidus isotherms; dashed lines:
$\pm$10 %.

**Table 7.** Depth and width (um): measured, with the starting source
($\eta = 0.70$, $\delta = 52$ um), and with the fitted source ($\eta = 0.7724$,
$\delta = 45.01$ um; one Gauss-Newton step on cases 0 and 1.2). Computed values are the
mean of the two isotherms.

| case | depth measured | start | fitted | error fitted | width measured | start | fitted | error fitted |
|---|---|---|---|---|---|---|---|---|
| 0 (fit) | 139.7 | 122.1 | 118.2 | $-15.4$ % | 136.3 | 125.4 | 133.7 | $-1.9$ % |
| 1.1 | 227.2 | 133.0 | 126.6 | $-44.3$ % | 106.2 | 120.4 | 125.9 | $+18.6$ % |
| 1.2 (fit) | 102.4 | 114.9 | 111.8 | $+9.2$ % | 141.7 | 131.1 | 140.0 | $-1.2$ % |
| 2.1 | 109.7 | 113.0 | 109.9 | $+0.2$ % | 112.9 | 113.8 | 121.5 | $+7.6$ % |
| 2.2 | 176.5 | 129.8 | 124.3 | $-29.6$ % | 156.1 | 137.3 | 143.7 | $-7.9$ % |
| 3.1 | 166.1 | 129.4 | 123.7 | $-25.5$ % | 134.3 | 133.6 | 141.4 | $+5.3$ % |
| 3.2 | 116.9 | 114.4 | 111.2 | $-4.9$ % | 129.4 | 118.6 | 124.7 | $-3.7$ % |
| rms over 7 | | 21.5 % | 23.4 % | | | 8.6 % | 8.6 % | |

- **Width** is reproduced within 8 % for six of the seven cases with either source; the
  fit brings the two fitted cases within 2 %. The exception is the small-spot case 1.1
  ($+19$ %), whose measured pool is the narrowest and the deepest.
- **Depth** is reproduced within 5 % for the two shallowest cases (2.1 and 3.2) and is too
  small by 15 to 44 % for the four deepest. The measured depth changes by 125 um between
  the 49 um and the 82 um spot; the computed depth changes by 15 um. A heat source with
  one absorptivity and one decay length, in a body with a flat surface, does not carry
  that dependence. The measured depth-to-width ratios of cases 1.1, 2.2 and 3.1 are 2.1,
  1.1 and 1.2: keyhole pools.
- The fit was stopped after one step: its predicted gain on the four fitted numbers was
  10.3 % to 9.2 % rms, and over all seven cases the fitted source is not better than the
  starting one (depth 23.4 % against 21.5 %).
- **Peak temperatures** of 5,000 to 7,600 K are far above the boiling point. The
  evaporative sink of equation 5, spread over one 10 um element, does not limit the
  surface temperature; in the experiment the vapor recoil opens the keyhole. Temperatures
  inside the pool are therefore not a result of this model; the fusion boundary is.

For the two fitted cases the comparison is a calibration; for the other five it is a
prediction (tier 4). The same pattern, widths within about 10 to 30 % and keyhole tracks
22 to 41 % too shallow, is reported by the author's toolkit for its own conduction code on
these tracks, which is a consistency check between two independent implementations.

### 6.3 Network route: parametric surrogate of the single-track response

The transient thermal solve with melting is not a problem a network of the coordinates can
be trained on through its pointwise residual alone in PINNACLE: the framework's surrogate
route refuses a physics source for evolution kernels and trains on finite-element data
(PINNACLE ADR 0030). The network route of this part is therefore a parametric surrogate of
the outcome of a track: for laser power $P$, scan speed $v$ and beam diameter $D$ it
returns the peak temperature along the depth below the track axis (24 points to 230 um)
and the melt-pool depth and width.

Training data are 30 finite-element tracks of the K1 template at 10 um with the fitted
source, drawn by Latin hypercube sampling over 230 to 340 W, 750 to 1,250 mm/s and 45 to
86 um, a box that contains the seven NIST cases with a margin
(`decks/lpbf/in718/k1/surrogate/design_h10.i`). Twenty-four are used for training and six
are held out. The network (`parametric_surrogate`, a shared trunk of two layers with one
head for the profile and one per scalar, 32 neurons, 3,427 parameters, an ensemble of
five) is trained for 3,000 Adam and 50 L-BFGS epochs in 47 s on the workstation CPU. The
seven NIST cases are never training data; the trained surrogate is asked for them.

**Table 8.** Surrogate against finite elements, three seeds (seed of the hold-out split
and of the initialization): mean $\pm$ standard deviation, and the worst seed.

| quantity | mean $\pm$ sd | worst seed |
|---|---|---|
| held-out tracks: peak-temperature profile, mean relative $L_2$ error | 0.82 $\pm$ 0.19 % | 0.94 % |
| held-out tracks: worst profile | 1.55 $\pm$ 0.50 % | 1.89 % |
| held-out tracks: depth, mean relative error | 0.26 $\pm$ 0.00 % | 0.26 % |
| held-out tracks: width, mean relative error | 0.38 $\pm$ 0.10 % | 0.49 % |
| seven NIST cases: depth, rms relative error | 0.33 $\pm$ 0.05 % | 0.39 % |
| seven NIST cases: depth, worst case | 0.59 $\pm$ 0.05 % | 0.65 % |
| seven NIST cases: width, rms relative error | 0.52 $\pm$ 0.01 % | 0.52 % |
| seven NIST cases: width, worst case | 0.85 $\pm$ 0.09 % | 0.90 % |

The surrogate reproduces the finite-element model within 1 % everywhere it was asked
(tier 1: agreement of a network with the solver that produced its data). It inherits the
error of that model against the measurements unchanged: its depth for case 1.1 is 126.7 um
against 126.6 um by finite elements and 227.2 um measured. Agreement with the solver does
not validate the surrogate against the experiment.

Cost. The 30 training tracks took 23 s each on the GPU when it was free (69 s each while
it was shared with another run), about 12 min in all; training takes 47 s; a query takes
milliseconds. With one finite-element track at 23 s, the surrogate pays for itself after
about 32 tracks, so for the seven cases of this benchmark it is slower than running them.
Its use is a process map (hundreds of combinations of power, speed and spot) or a fit of
the heat source, where every evaluation would otherwise be a run.

### 6.4 Case K2: build column (temperature and grains together, coarse check)

A block of 600 x 600 um: 200 um of plate and four powder layers of 40 um, scanned with the
build parameters over a patch of 440 x 440 um (five tracks per layer, 90 degrees between
layers). Mesh 10 um (129,600 elements), 30 order parameters, 9,040 explicit steps of
2.5 us to 22.6 ms; 4,821 s on the GPU host (0.53 s per step). A run of one layer
(1,226 s) is reported beside the four layers. Animation of the four layers (grains and
temperature): `figures/lpbf/animations/k2_column_h10.gif`.

![Figure 3](../../figures/lpbf/k2_grains_column_h10.png)

**Figure 3.** Case K2 after four layers, 10 um mesh: grains colored by the crystal
direction along the build direction (inverse pole figure colors), in two vertical sections
and one layer plane. Dashed line: top of the plate. White: powder or empty.

**Table 9.** Grain statistics of the built material (above the plate), seed 1 of the
nucleation sites and plate grains (three seeds: Table 10).
A grain is a connected region of one order parameter of at least 8 elements.

| quantity | one layer | four layers | measured (3-D EBSD) |
|---|---|---|---|
| grains (fragments below 8 elements, not counted) | 42 (36) | 378 (340) | |
| grains that do not touch the plate | 14 | 258 | |
| nucleation events | 621 | 3,704 | |
| equivalent diameter, median (um) | 71 | 36.8 | 11.5 |
| height along the build direction, median (um) | 85 | 40 | |
| consolidated fraction of the volume above the plate | 0.21 | 0.91 | |
| build direction within 15 degrees of $\langle100\rangle$, $\langle110\rangle$, $\langle111\rangle$ (volume fractions) | 0.08, 0.30, 0.33 | 0.19, 0.16, 0.20 | 0.10, 0.21, 0.10 (random: 0.10, 0.20, 0.14) |

**Table 10.** Four layers on three seeds (seed of the plate grains and of the nucleation
sites; same deck otherwise). Standard deviation of three values (n - 1). The thermal
history of Table 11 is the same in the three runs, because the grains do not act on the
temperature.

| quantity | seed 1 | seed 2 | seed 3 | mean $\pm$ sd |
|---|---|---|---|---|
| grains (fragments below 8 elements) | 378 (340) | 375 (344) | 361 (383) | 371 $\pm$ 9 |
| grains that do not touch the plate | 258 | 249 | 244 | 250 $\pm$ 7 |
| nucleation events | 3,704 | 3,516 | 3,640 | 3,620 $\pm$ 96 |
| equivalent diameter, median (um) | 36.8 | 37.7 | 38.6 | 37.7 $\pm$ 0.9 |
| equivalent diameter, mean (um) | 47.2 | 47.8 | 47.9 | 47.6 $\pm$ 0.4 |
| consolidated fraction above the plate | 0.912 | 0.913 | 0.912 | 0.912 $\pm$ 0.000 |
| within 15 degrees of $\langle100\rangle$ | 0.19 | 0.13 | 0.29 | 0.20 $\pm$ 0.08 |
| within 15 degrees of $\langle110\rangle$ | 0.16 | 0.11 | 0.27 | 0.18 $\pm$ 0.08 |
| within 15 degrees of $\langle111\rangle$ | 0.20 | 0.08 | 0.11 | 0.13 $\pm$ 0.06 |
| wall time on the GPU host (s) | 4,821 | 4,855 | 4,831 | |

**Table 11.** Thermal history at the build surface against the NIST staring-camera
thermography of leg L9 (lane 2023 thermographydata; medians over 17 layers of three
builds, as reduced by the author's toolkit and not re-derived here).

| quantity | computed, median (quartiles) | measured, median of layer medians (range) |
|---|---|---|
| time above melting (ms) | 2.39 (1.70 to 3.02) | 1.28 (1.04 to 1.82) |
| cooling rate (K/s) | $6.3\times10^4$ at freezing ($5.3$ to $8.0\times10^4$) | $1.9\times10^5$ solid cooling rate ($1.2$ to $3.9\times10^5$) |
| temperature gradient at freezing, all melted elements (K/m) | $3.6\times10^6$ | not measured |

- **What the run shows.** The chain runs as one deck: deposition, melting, epitaxial
  regrowth from the plate grains and from the layer below, nucleation in the undercooled
  liquid, and remelting by the next layer. Grains of the plate continue across the plate
  surface (Figure 3, dashed line), and two thirds of the grains of the build are nucleated
  ones that do not reach the plate.
- **Grain size is not a result at this mesh.** The median diameter is 3.2 times the
  measured one. A boundary of the model is 40 um wide and a grain needs 8 elements to be
  counted, so nothing below about 25 um can exist here; the measured median is 11.5 um.
  The fine decks of section 8.3 (5 and 2.5 um) are the ones to compare.
- **Texture is not a result either.** The fractions change from layer one to layer four
  by more than they differ from the measurement, and the nucleation parameters are
  assumed. Across three seeds (Table 10) each fraction varies by 0.06 to 0.08, as much as
  its distance from the measured value: with about 370 grains, a few large grains decide
  the volume fraction (in seed 3 one $\langle100\rangle$ grain fills a third of the
  section planes).
- **What three seeds show.** Grain count, size and consolidated fraction repeat within
  2.5 %; they are set by the mesh, the boundary width and the thermal history, not by
  the seed.
- **Thermal history.** The computed time above melting is 1.9 times the measured median,
  and the computed cooling rate at freezing is a third of the measured solid cooling
  rate. The two cooling rates are not the same quantity (NIST evaluates the solid over a
  temperature window below the solidus; the model records the rate when the element
  freezes), and the block is put back to the plate temperature before every layer. Both
  differences have the sign of a block that holds its heat too long (cut sides 1 mm
  from an assumed sink, conduction pool); none of the inputs was adjusted.

**Free build surface under unbuilt layers.** All later runs of the column (sections 6.9
and 6.11) treat the surface of a layer that has unbuilt mesh above it as a free surface
(PINNACLE ADR 0054; deck `k2_column_h10_r2.i`). With it, seed 1 gives 391 grains, a
median diameter of 37.7 um, texture fractions of 0.20, 0.17 and 0.17, a time above
melting of 2.38 ms and a cooling rate at freezing of $6.4\times10^4$ K/s in 5,331 s: the
changes are of the size of the seed scatter of Table 10, and the reading of this section
is the same.

![Figure 4](../../figures/lpbf/k2_grains_layer1.png)

**Figure 4.** Case K2 after one layer: grains colored by the crystal direction along
the build direction, in two vertical sections and one layer plane.

![Figure 5](../../figures/lpbf/k2_grains_column_h10_seed2.png)

![Figure 6](../../figures/lpbf/k2_grains_column_h10_seed3.png)

**Figure 5, Figure 6.** Case K2 after four layers on seeds 2 and 3 (sections as
in Figure 3).

![Figure 7](../../figures/lpbf/animations/k2_column_h10_r2_3d_frames/frame_070.png)

**Figure 7.** The column with the free build surface at 7.0 ms, during the second
layer: grains and temperature on the block cut at the edges of the scanned patch and at
the build surface (white: liquid; gray: powder or empty). Frame 70 of
`figures/lpbf/animations/k2_column_h10_r2_3d.gif`; the two-dimensional sections of the
same run are `k2_column_h10_r2_2d.gif` (227 frames each; every tenth frame as PNG in the
`_frames` folders).

### 6.5 Case K1 with melt-pool flow (reported separately from the conduction results)

The seven tracks of section 6.2 with the flow of section 2.4 added to the same decks
(`k1_flow_template.i`, `k1_flow_study_h10.i`): the same 10 um mesh, the same heat source
($\eta = 0.7724$, $\delta = 45.01$ um, the values fitted WITHOUT flow and not refitted),
so that the difference to Table 7 is the effect of the flow alone. 2,270 thermal steps of
0.53 us with four flow sub-steps each; 510 s per track on the GPU host (23 s without
flow).

**Flow inputs** (notebook, section 12): liquid density 7,578 kg/m$^3$ and viscosity
5.3 mPa s (table of (amin 2024 heatsource), a thermal-fluid study of the same NIST tracks,
read through a literature tool and not from the PDF); $d\gamma/dT = -1.1\times10^{-4}$
N/(m K), $\beta = 5\times10^{-5}$ /K, $A = 10^8$ /s, $c_r = 0.54$: assumed. Numerical:
$c = 25$ m/s, first-order upwind.

**Verification of the flow components** (PINNACLE examples; tier 2 against a closed form,
tier 3 against published numerical references whose values are quoted from memory and
were not checked against the papers):

| case | quantity | computed | reference |
|---|---|---|---|
| lid-driven cavity, Re = 100, 40 x 40 | extremes of the velocity on the center lines | $-0.2148$, $+0.1802$, $-0.2540$ | $-0.2109$, $+0.1753$, $-0.2453$ (ghia 1982 cavity): within 3.5 % |
| side-heated cavity, Ra = $10^4$, 40 x 40 (buoyancy and equation 17) | Nusselt number; largest velocities | 2.2433; 16.21, 19.68 | 2.243; 16.178, 19.617 (devahldavis 1983 natural): within 0.4 % |
| liquid layer under a surface shear, 16 elements over the depth | velocity profile; surface speed | interior within 0.007 (peak 0.083); $-0.212$ | $u = \tau(3z^2 - 2Hz)/(4\mu H)$; $-0.25$ |
| energy of a track with the surface losses off | stored over supplied energy at 151 us | 1.009 with flow, 1.008 without | 1 |

The band of equation 16 lowers the speed of the surface itself by about $\tau b/(2\mu)$
(third row); the flow below the band is not affected.

![Figure 8](../../figures/lpbf/animations/k1_flow_h10_case0_frames/frame_014.png)

**Figure 8.** Case 0 with flow at 422 us: temperature and velocity in the section along
the track axis and on the surface (white: liquidus, cyan: solidus; color range capped at
3,200 K). Frame 14 of the animation `figures/lpbf/animations/k1_flow_h10_case0.gif`
(frames as PNG in `k1_flow_h10_case0_frames/`); the animations of the other six tracks
are `k1_flow_h10_case1.1.gif`, `case1.2`, `case2.1`, `case2.2`, `case3.1` and
`case3.2` in the same folder.

![Figure 9](../../figures/lpbf/k1_cross_sections_flow_h10.png)

**Figure 9.** Computed against measured melt-pool depth and width of the seven cases with
flow (source parameters of the conduction fit; "fitted" marks the two cases that fit
used). The bar spans the solidus and liquidus isotherms; dashed lines: $\pm$10 %.

**Table 12.** Depth and width (um) with flow against the conduction model of Table 7 (the
same source) and the measurement; largest speed and peak temperature of the run.

| case | depth measured | conduction | flow | error flow | width measured | conduction | flow | error flow | peak T (K), conduction / flow |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 139.7 | 118.2 | 124.4 | $-11.0$ % | 136.3 | 133.7 | 134.3 | $-1.4$ % | about 6,500 / 4,696 |
| 1.1 | 227.2 | 126.6 | 131.1 | $-42.3$ % | 106.2 | 125.9 | 116.0 | $+9.2$ % | / 5,293 |
| 1.2 | 102.4 | 111.8 | 119.2 | $+16.3$ % | 141.7 | 140.0 | 147.1 | $+3.8$ % | / 4,312 |
| 2.1 | 109.7 | 109.9 | 111.5 | $+1.6$ % | 112.9 | 121.5 | 122.7 | $+8.7$ % | / 4,451 |
| 2.2 | 176.5 | 124.3 | 135.9 | $-23.0$ % | 156.1 | 143.7 | 142.9 | $-8.5$ % | / 4,843 |
| 3.1 | 166.1 | 123.7 | 134.0 | $-19.3$ % | 134.3 | 141.4 | 140.6 | $+4.7$ % | / 4,963 |
| 3.2 | 116.9 | 111.2 | 114.2 | $-2.3$ % | 129.4 | 124.7 | 126.4 | $-2.3$ % | / 4,378 |
| rms over 7 | | 23.4 % | 21.0 % | | | 8.6 % | 6.3 % | | |

- **Effect of the flow.** The pool becomes 2 to 12 um deeper and the width changes by
  $-10$ to $+7$ um. The largest liquid speed is about 3.1 m/s (case 0), a jet from the
  hot spot under the beam backward and downward along the pool (Figure 8); the peak
  temperature falls from about 6,500 K to 4,300 to 5,300 K. The depth error over the
  seven cases falls from 23.4 to 21.0 % rms and the width error from 8.6 to 6.3 % rms;
  the small-spot case 1.1 improves most in width ($+18.6$ to $+9.2$ %).
- **What the flow does not repair.** The three keyhole tracks (1.1, 2.2, 3.1) stay 19 to
  42 % too shallow, and case 1.2 becomes too deep by 16 %: a flat surface cannot open a
  keyhole, as decision D2 anticipated. The measured depth changes by 125 um between the
  two spot sizes, the computed one by 12 um.
- **Recoil and shear separately (case 0, one run each).** Without the recoil pressure the
  thermocapillary shear alone spreads the liquid outward: width 162.7 um ($+19$ %),
  depth 116.1 um, largest speed 1.35 m/s, peak temperature unchanged (about 6,100 to
  6,500 K). The recoil pressure turns the flow downward under the beam and brings the
  width back to 134.3 um. The balance of the two depends on $d\gamma/dT$ and $c_r$, which
  are assumed here and were not varied.
- **Peak temperatures** remain above the boiling point (3,186 K); the remarks of section
  6.2 on temperatures inside the pool hold.
- **No refit of the source with flow.** The two fitted cases move in opposite directions
  (case 0 stays 11 % too shallow, case 1.2 becomes 16 % too deep), so a refit of
  $\eta$ and $\delta$ cannot improve both; it was not done.

### 6.6 Case K3: tensile test and calibration of the crystal-plasticity parameters

**Target.** The mean engineering stress-strain curve of the eight miniature specimens of
(benzing 2025 tensiledata), cut along the build direction and pulled at $10^{-3}$ /s,
derived here from the raw records (`scripts/lpbf_k3_targets.py`: extensometer displacement
over the 3 mm gauge, force over the cross-section in the file header, mean on a common
strain grid up to the smallest uniform elongation, 21.9 %). The properties recomputed
from the records agree with the answers NIST published: ultimate stress 951.6 MPa (NIST
951.6), 0.2 % yield stress 687.3 MPa (690.7), strain at the ultimate stress 0.246 (0.247).
The modulus from a fit between 100 and 400 MPa is 128.1 GPa (NIST 123.6), far below the
polycrystal modulus of the alloy; it is a specimen compliance and is not a target.

**Forward model.** A cube of 120 um with 216 Voronoi grains of 20 um and uniform random
orientations, 6 x 6 x 6 elements, pulled along $z$ to 20 % in 100 load steps; faces
$x = 0$ and $y = 0$ are symmetry planes, the opposite faces are free. Finite-strain
crystal plasticity with the dislocation-density law of equations 9 and 10
(`cp_quasi_static`, backward-Euler slip update, as in Parts I to III). The engineering
stress is the mean Cauchy stress along the load divided by $1 + \varepsilon$ (the
cross-section shrinks at constant volume; the elastic volume change, about 0.2 %, is
neglected). About 5 min per curve on four CPU threads.

**Starting set.** The author's toolkit holds a crystal-plasticity set calibrated on the
same NIST curve with a Taylor model of 400 grains and a Voce-type law (initial resistance
227.2 MPa, saturation 666.3 MPa, $h_0 = 1{,}407$ MPa, exponent 3.10, latent ratio 1.4,
$\dot\gamma_0 = 10^{-3}$ /s, $m = 0.05$, $C_{11}, C_{12}, C_{44} = 250, 160, 120$ GPa).
The law here is a different one, so the starting values are derived to give the same
initial resistance, the same saturation resistance and the same initial hardening rate
$h_0(1 - g_0/g_s)^a = 386$ MPa:

$$\tau_{c0} = g_0 - \alpha_0\mu b\sqrt{S\rho_0}, \qquad
k_1 = \frac{2\sqrt S\,(386\ \text{MPa})}{\alpha_0\,\mu}, \qquad
y_c = \frac{k_1}{2\sqrt{\rho_{sat}}}, \qquad S = 1 + 11\,q, \tag{18}$$

with $k_2 = 2y_c$ in equation 10. Elastic constants, rate constants and $q$ are the
toolkit's and are held; $\alpha_0 = 0.3$, $\mu = 81$ GPa, $b = 0.254$ nm and
$\rho_0 = 10^{10}$ /m$^2$ are assumed.

**Calibration.** Gauss-Newton in the logarithm of $\tau_{c0}$, $k_1$ and $y_c$ on the
88 points of the target between 1 % strain and the end of the run; the Jacobian by
finite differences (each parameter raised by 5 %, four finite-element runs per
iteration), a Levenberg-Marquardt damping of $10^{-3}$ and a step limit of a factor 2
(`scripts/lpbf_k3.py calibrate`; one deck per run, `decks/lpbf/in718/k3/cal_<i>_*.i`).

**Table 13.** Iterations of the calibration (grain seed 1).

| iteration | $\tau_{c0}$ (MPa) | $k_1$ | $y_c$ (nm) | rms error (MPa) | largest error (MPa) |
|---|---|---|---|---|---|
| 0 (start) | 224.72 | 0.12866 | 3.641 | 66.58 | 84.8 |
| 1 | 262.02 | 0.07459 | 2.677 | 31.26 | 39.5 |
| 2 | 262.34 | 0.05676 | 1.859 | 3.59 | 16.0 |
| 3 | 263.07 | 0.05334 | 1.554 | 2.75 | 17.2 |
| 4 | 263.31 | 0.05279 | 1.497 | 2.662 | 17.7 |
| 5 (calibrated) | 263.37 | 0.05269 | 1.489 | 2.661 | 17.8 |

The condition number of the Jacobian is 39 at the start and 95 at the end: the three
parameters are identifiable from one tensile curve, $k_1$ and $y_c$ less sharply than
$\tau_{c0}$. The largest remaining error is at the first target point (1 % strain),
where the measured curve is still bending over and the model has already yielded.

**Table 14.** Calibrated set of alloy 718 (as built, build direction, room temperature,
$10^{-3}$ /s) for the law of equations 9 and 10.

| parameter | value | status |
|---|---|---|
| $\tau_{c0}$ | 263.37 MPa | fitted |
| $k_1$ | 0.052690 | fitted |
| $y_c$ ($k_2 = 2y_c$) | 1.4891 nm | fitted |
| $\rho_0$ | $10^{10}$ /m$^2$ | assumed |
| $\alpha_0$, $\mu$, $b$ | 0.3, 81 GPa, 0.254 nm | assumed |
| $q$ (latent ratio) | 1.4 | held (toolkit) |
| $\dot\gamma_0$, $n = 1/m$ | $10^{-3}$ /s, 20 | held (toolkit) |
| $C_{11}$, $C_{12}$, $C_{44}$ | 250, 160, 120 GPa | held (toolkit) |

![Figure 10](../../figures/lpbf/k3_tensile_calibration.png)

**Figure 10.** Engineering stress-strain curve of the polycrystal cube with the starting
set and with the calibrated set on three grain realizations, against the mean of the
eight NIST specimens (band: standard deviation between the specimens).

**Table 15.** Calibrated set on three grain realizations (216 grains each; seed 1 is the
one the calibration used) against the measurement.

| quantity | seed 1 | seed 2 | seed 3 | mean $\pm$ sd | measured |
|---|---|---|---|---|---|
| rms error of the curve, 1 to 20 % (MPa) | 2.66 | 7.16 | 8.46 | 6.1 $\pm$ 3.0 | |
| 0.2 % yield stress (MPa) | 696.5 | 690.3 | 698.5 | 695.1 $\pm$ 4.3 | 690.7 $\pm$ 3.1 (NIST), 687.3 (here) |
| stress at 5 % (MPa) | 832.4 | 824.9 | 837.4 | 831.6 $\pm$ 6.3 | 833.8 |
| stress at 10 % (MPa) | 891.1 | 883.9 | 898.4 | 891.2 $\pm$ 7.3 | 890.3 |
| stress at 20 % (MPa) | 941.4 | 936.4 | 953.3 | 943.7 $\pm$ 8.7 | 941.6 |
| initial slope (GPa) | 219.6 | 217.9 | 219.7 | 219.1 $\pm$ 1.0 | 123.6 (NIST), not a target |

- The calibration reduces the error of the curve from 66.6 to 2.7 MPa rms (0.3 % of the
  flow stress) in five steps. For seed 1 this is a calibration (tier 4 agreement by
  construction); seeds 2 and 3 show what the grain realization alone changes: 5 to
  6 MPa, less than the scatter between the measured specimens (9 MPa at the ultimate
  stress).
- The starting set, which reproduces the toolkit's Voce parameters in three numbers,
  yields 12 % too early and hardens too much (605 MPa yield, 1,025 MPa at 20 %). The
  toolkit fitted a Taylor model, here a finite-element polycrystal carries the same law
  constants: parameters of crystal plasticity do not transfer between homogenization
  schemes, which is why the set is calibrated again.
- **Limits.** One mesh (one element per grain on average), 216 grains, one strain rate,
  one temperature, one loading direction; random texture (the measured texture is close
  to random, section 3.1). The curve ends at 20 % strain, before the ultimate stress
  (24.6 %); necking and failure are outside this model. The initial slope of the model is
  the polycrystal modulus of the held elastic constants (219 GPa) and is not compared.
  Parameters that were assumed ($\rho_0$, $\alpha_0$, $\mu$) trade off with the fitted
  ones: the set is one consistent set, not a measurement of each parameter.

**From the simulated structure to the tensile curve (the chain, one run).** A cube of
120 um was cut out of the built material of the four-layer column of section 6.4 (above
the plate, in the middle of the block) and pulled with the calibrated set; grains and
orientations are those of the process simulation, the mesh is the column's (12 x 12 x 12
elements). Nothing is fitted in this run.

![Figure 11](../../figures/lpbf/k3_tensile_k2_structure.png)

**Figure 11.** Engineering stress-strain curve of the cube cut from the simulated column
against the random-texture polycrystal of Figure 10 and the measurement.

**Table 16.** Tensile response of the cube cut from the simulated column (calibrated
set, nothing fitted) against the random-texture polycrystal and the measurement.

| quantity | cube of the simulated column | random texture, 216 grains (seed 1) | measured |
|---|---|---|---|
| 0.2 % yield stress (MPa) | 589.9 | 696.5 | 690.7 |
| stress at 5 %, 10 %, 20 % (MPa) | 658.4, 694.8, 721.9 | 832.4, 891.1, 941.4 | 833.8, 890.3, 941.6 |
| rms difference to the measured curve (MPa) | 193.8 | 2.7 | |
| initial slope (GPa) | 152.7 | 219.6 | |

- The cube of the simulated structure is 15 % too soft at yield and 23 % at 20 % strain.
  The cause is its grain structure, not the plasticity set: the cube holds 20
  orientations, three of which fill 73 % of it, and the build direction of the five
  largest lies 4, 21, 21, 16 and 4 degrees from a cube axis $\langle100\rangle$ (largest
  Schmid factors 0.43 to 0.49; the low initial slope shows the same, the modulus along
  $\langle100\rangle$ being 125 GPa for these constants).
- This is the coarse column again (section 6.4): at 10 um the model grows few, large
  grains selected along $\langle100\rangle$, where the measured structure has a median
  grain of 11.5 um and a texture close to random. The chain from process to property
  runs end to end; its property prediction is only as good as the grain structure, and
  that needs the fine column. One cube of one column realization.

**The same test on the measured grain structure.** A cube of 120 um of the build
itself: the orientation of every material point is taken from the serial-section 3-D
EBSD of NIST (schwalbach 2024 sectioningdata; volume in build coordinates at 2 um,
every second voxel, 24,300 voxels; 200 to 320 um above the plate; deck
`k3_cube_ebsd_cube1.i`). Mesh 20 x 20 x 20 elements of 6 um, each quadrature point with
the orientation of the nearest voxel; calibrated set, nothing fitted; 12,411 s on 8 CPU
threads (407 Newton iterations, 4 cutbacks near yield).

![Figure 12](../../figures/lpbf/k3_tensile_ebsd_cube.png)

**Figure 12.** Engineering stress-strain curve of the cube of the measured structure,
with the two cubes of Figure 11 and the measurement.

**Table 17.** Tensile response of the cube of the measured 3-D EBSD structure.

| quantity | measured structure (3-D EBSD), 8,000 elements | simulated column, 1,728 elements | random texture, 216 grains in 216 elements | measured |
|---|---|---|---|---|
| 0.2 % yield stress (MPa) | 638.9 | 589.9 | 696.5 | 690.7 |
| stress at 5 %, 10 %, 20 % (MPa) | 740.5, 785.8, 819.6 | 658.4, 694.8, 721.9 | 832.4, 891.1, 941.4 | 833.8, 890.3, 941.6 |
| rms difference to the measured curve (MPa) | 104.8 | 193.8 | 2.7 | |
| initial slope (GPa) | 190.0 | 152.7 | 219.6 | |
| build direction within 15 degrees of $\langle100\rangle$, $\langle110\rangle$, $\langle111\rangle$ | 0.14, 0.10, 0.10 | | random: 0.10, 0.20, 0.14 | whole EBSD volume: 0.10, 0.21, 0.10 |

- **With the measured grains the calibrated set is 7.5 % too soft at yield and 13 %
  at 20 % strain.** It is closer to the measurement than the cube of the simulated
  column (15 % and 23 %), as the grain structure is the real one.
- **The remaining difference points at the calibration, not at the structure.** The
  set was calibrated on 216 grains in 216 elements, one element per grain. A grain that
  is one trilinear element cannot deform unevenly, which makes the aggregate stiffer;
  the calibration absorbed that stiffness into the parameters. On a mesh that gives the
  grains several elements the same parameters give a softer response. Two more causes
  are not separated from it: this cube has fewer orientations near $\langle110\rangle$
  and $\langle111\rangle$ than the whole measured volume (Table 17, last row), and it
  is one cube of 120 um.
- **Consequence.** The parameter set of Table 14 belongs to its mesh. A calibration on
  the measured structure at this resolution (one run of 3.4 h per function evaluation
  here) is the consistent next step and was not done.

### 6.7 Heat-source depth from the keyhole number (reported beside the fitted depth)

The conduction model of section 6.2 has one fitted penetration depth (45 um) for all
tracks, and its computed depth changes by 15 um over tracks whose measured depth changes
by 125 um. The keyhole number (gan 2021 keyhole)

$$Ke = \frac{\eta P}{(T_l - T_0)\,\pi\,\rho c_p\,\sqrt{\alpha V r_0^3}}$$

compares the absorbed power with what conduction carries away from the spot, and the
depth of the vapor depression follows $e/r_0 = 0.4\,(Ke - 1.4)$ in that paper. PINNACLE
takes the decay length of the source from it, $\delta = e/2$ per track, never below one
element (`beam_heat_source penetration_model = keyhole_number`, PINNACLE ADR 0055). No
depth is fitted. Material values are those of the decks at the liquidus
($\rho c_p = 6.35$ MJ/(m$^3$ K), $k = 26.8$ W/(m K)), $T_0 = 296.65$ K.

**Check of the criterion.** Recomputed with PINNACLE's function on the 87 measurements
of that paper (Ti-6Al-4V at two spot sizes, Al6061, 316L; its Supplementary Data 1), the
law reproduces the measured keyhole depths with $R^2 = 0.977$ (rms 0.39 in $e/r_0$; a
free line through the same data gives a slope of 0.397 and an onset of 1.02). The
absorptivity in those rows is the measured one, between 0.12 and 0.67.

![Figure 13](../../figures/lpbf/defects_keyhole_number.png)

**Figure 13.** Depth over beam radius against the keyhole number. Gray: keyhole depths
of (gan 2021 keyhole) with their measured absorptivity; line: the depth law; stars: the
measured MELT depths of the seven NIST tracks, placed at the keyhole number three
assumed absorptivities give.

**Table 18.** Keyhole number of the seven NIST tracks for three absorptivities (0.7724:
the value of the conduction fit of section 6.2; 0.50 and 0.35: assumed, the range
measured on 316L in that paper is 0.36 to 0.66). Regimes of the paper: conduction below
1.4, keyhole above 6.

| line | spot radius (um) | measured depth, width (um) | width / depth | Ke at 0.35 | Ke at 0.50 | Ke at 0.7724 | depth law at 0.50 (um) |
|---|---|---|---|---|---|---|---|
| 0 | 33.5 | 139.7, 136.3 | 0.98 | 9.8 | 13.9 | 21.5 | 168 |
| 1.1 | 24.5 | 227.2, 106.2 | 0.47 | 15.6 | 22.3 | 34.4 | 205 |
| 1.2 | 41.0 | 102.4, 141.7 | 1.38 | 7.2 | 10.3 | 15.9 | 146 |
| 2.1 | 33.5 | 109.7, 112.9 | 1.03 | 8.7 | 12.5 | 19.3 | 148 |
| 2.2 | 33.5 | 176.5, 156.1 | 0.88 | 10.7 | 15.3 | 23.6 | 186 |
| 3.1 | 33.5 | 166.1, 134.3 | 0.81 | 11.1 | 15.9 | 24.6 | 194 |
| 3.2 | 33.5 | 116.9, 129.4 | 1.11 | 8.4 | 12.0 | 18.5 | 142 |

![Figure 14](../../figures/lpbf/k1_keyhole_source.png)

**Figure 14.** Depth and width of the seven tracks, computed against measured, for the
fitted depth of section 6.2 and for the keyhole-number depth with two absorptivities in
$Ke$. Dashed: 10 %.

**Table 19.** Conduction model with three source depths, 10 um mesh (error in %; the
source absorptivity is 0.7724 in all three).

| line | fitted depth 45 um: depth, width | keyhole law, 0.7724 in $Ke$: depth, width | keyhole law, 0.50 in $Ke$: depth, width |
|---|---|---|---|
| 0 | $-15.4$, $-1.9$ | $+39.2$, $-26.3$ | $+16.1$, $-11.7$ |
| 1.1 | $-44.3$, $+18.6$ | $+4.5$, $-18.5$ | $-12.8$, $+0.6$ |
| 1.2 | $+9.2$, $-1.2$ | $+65.8$, $-24.1$ | $+37.7$, $-9.6$ |
| 2.1 | $+0.2$, $+7.6$ | $+52.3$, $-19.3$ | $+27.7$, $-2.8$ |
| 2.2 | $-29.6$, $-7.9$ | $+24.6$, $-32.3$ | $+3.0$, $-18.5$ |
| 3.1 | $-25.5$, $+5.3$ | $+34.0$, $-24.2$ | $+11.8$, $-8.4$ |
| 3.2 | $-4.9$, $-3.7$ | $+43.3$, $-23.9$ | $+18.5$, $-10.0$ |
| rms | 23.4, 8.6 | 41.8, 24.5 | 21.1, 10.4 |
| range of the computed depth (um) | 110 to 127 | 167 to 238 | 139 to 198 |

- **All seven tracks are in keyhole mode**, for any absorptivity from 0.35 up (Table
  18). This is the reason a conduction pool with one source depth cannot follow them.
- **The measured melt depths follow the published law** when the absorptivity in $Ke$
  is between 0.35 and 0.50 (Figure 13): the alloy 718 tracks then lie in the band of the
  keyhole depths of the other alloys. With the absorptivity of the conduction fit
  (0.7724) they lie far below the law: that value is a fitted parameter of a flat-surface
  source and not the absorptivity of the keyhole number.
- **As a source depth, the law carries the dependence on the spot size and on the
  energy input that the fitted constant misses.** With 0.50 in $Ke$ the computed depth
  spans 139 to 198 um (measured 102 to 227; fitted constant: 110 to 127), the deepest
  track is 13 % too shallow (fitted constant: 44 %), and the rms error of the depth is
  21.1 % without a fitted depth against 23.4 % with one. The shallow tracks are now
  too deep (up to 38 %) and the widths are 10 % too small.
- **It is not a parameter-free prediction.** The result depends on the absorptivity
  put into $Ke$ (41.8 % against 21.1 % rms for 0.7724 and 0.50) and on the share of
  the keyhole depth taken as the decay length (0.5, not varied). The paper measures the
  absorptivity; for alloy 718 at these conditions no measurement is used here. The
  fitted-depth result of section 6.2 stays the reference of this report.

### 6.8 Defect indicators

The models resolve no pore: the surface of the pool is flat, powder particles are not
modeled and the element (10 um) is larger than most pores. What the runs hold are the
quantities the published criteria are written in. The service `defect_indicators`
(PINNACLE ADR 0055) reports them at the end of a run. Every entry is an indicator with a
literature threshold, not a porosity prediction.

**Table 20.** Indicators, their inputs and what was found.

| defect | indicator (threshold) | input | finding in this report |
|---|---|---|---|
| lack of fusion | deposited material that never melted, as connected voids | process state of the run | none at the build condition; grows with the hatch (Table 21) |
| lack of fusion | overlap index $(H/W)^2+(L/D)^2$ (above 1) (tang 2017 lackoffusion) | pool width $W$, depth $D$ of the run; hatch $H$, layer $L$ | 0.3 to 0.6 at the build hatch; crosses 1 where unmelted material appears |
| keyhole mode | keyhole number (above 6) (gan 2021 keyhole) | beam, material at the liquidus, absorptivity | all seven tracks and the build condition (Table 18) |
| keyhole mode | normalized enthalpy $\eta P/(\pi\rho c_pT_m\sqrt{\alpha Vr_0^3})$ (above $\pi T_b/T_m = 6.2$) (king 2014 keyhole) | the same | 5.9 to 12.7 at an absorptivity of 0.35: above the threshold for six of seven tracks |
| keyhole mode | pool width over depth (at or below 1.5) | pool of the run | measured: 0.47 to 1.38, all below 1.5 |
| balling | pool length over width (at or above 2.3) (yadroitsev 2010 singletrack) | pool of the run | 2.1 to 5.4 in every run: not informative here (below) |

**Lack of fusion against the hatch spacing.** Two powder layers of 40 um on the plate,
three tracks per layer at the build parameters, the same track positions in both layers
(no rotation, the unfavorable case), conduction model at 10 um. The hatch is the only
change (decks `decks/lpbf/in718/defects/lof_hatch*_h10.i`; about 9 min each on the GPU
host). The build used 110 um.

**Table 21.** Unmelted material between the outer track axes and the overlap index of
the same run (pool width and depth of each track as the run gives them).

| hatch (um) | unmelted share of the deposited material | voids (largest equivalent diameter) | pool width, depth (um) | overlap index, range over the six tracks |
|---|---|---|---|---|
| 110 | 0 | 0 | 160 to 250, 110 to 130 | 0.29 to 0.60 |
| 150 | 0.0001 | 1 (12 um, one element) | 160 to 210, 110 to 120 | 0.62 to 1.01 |
| 190 | 0.106 | 2 (101 um) | 160, 110 to 120 | 1.52 to 1.54 |
| 230 | 0.294 | 2 (147 um) | 150 to 160, 110 | 2.20 to 2.48 |

- **The two lack-of-fusion indicators agree.** Unmelted material appears between a
  hatch of 150 and 190 um, where the overlap index of the same runs crosses 1 (1.01 at
  150 um with one unmelted element, 1.5 at 190 um with 10.6 %). They are not
  independent in their inputs (both come from the same temperature field), but they are
  different statements: one counts elements, the other is a geometric rule on two pool
  dimensions.
- **At the build condition nothing stays unmelted**: none of the 30,976 deposited
  elements of the scanned patch in the three column runs of section 6.4, and none in
  the hatch series at 110 um. This is the expected result for a dense build; it is not
  a test of the indicator, which the hatch series is.
- **The voids are unmelted powder, resolved to the element.** A void of 100 um here
  is a strip of powder between two tracks over both layers. The model has no powder
  packing and no flow into the gap, so the numbers are an upper bound of what a real
  pool would leave, and nothing below 10 um exists.
- **Keyhole mode is indicated for every track** by the keyhole number and by the
  measured aspect ratio; the conduction pool of section 6.2 has a width over depth of
  1.0 to 1.25 and the same flag. Whether a keyhole leaves pores is a question of its
  stability (the cited paper reports almost no porosity below $Ke$ of about 16 and a
  chaotic keyhole above 30); with an absorptivity of 0.35 to 0.50 the tracks lie at 7
  to 22. No pore count exists for these tracks to compare with.
- **The balling ratio is not informative with this model.** The computed pool is 430 to
  510 um long on a 500 um track (it does not reach a steady length) and three widths
  long in the hatch series, so the rule flags every run, the build condition included. A length from a conduction pool that holds
  its heat too long (section 6.4) cannot carry this criterion.
- **Not covered:** gas pores, the pinch-off of pores at a keyhole tip, humping and
  spatter. Solidification-cracking indicators are in section 6.10, a free surface in
  section 6.13 and gas pores as tracers in section 6.14.

**Validation against published data** is in section 6.12; the free surface and the pores are in sections 6.13 and 6.14. Sources and licences of the data sets: `data/lpbf/defects/raw/*/SOURCE.md`.

### 6.9 Case K4: stress left by the process in the build column

The block of case K2 as a crystal-plasticity body, loaded by the temperature history of
the column run with the free build surface (`k2_column_h10_r2.i`, section 6.4: 391
grains, median diameter 37.7 um, time above melting 2.38 ms). The grains are those of
that run. Layers that are not built yet and loose powder carry no stress: the
consolidated share of the column run tells the stress stage which points are metal at
which time (`thermal_load consolidated_function`). The crystal-plasticity set is the one
calibrated in case K3. Stages as in the 316L case: the build with the four sides held,
cool-down to the plate temperature, relaxation with two sides released.

Mesh 20 x 20 x 9 elements (30 x 30 x 40 um, one element per layer), 262 load steps of
100 us, 1,344 Newton iterations, 6 cutbacks, 12,538 s on 16 CPU threads.

**Assumed, with no measurement of this report behind it:** thermal expansion
$13\times10^{-6}$ /K with a slope of $5\times10^{-9}$ /K$^2$; a slip-resistance factor of
1.0 to 800 K, 0.85 at 923 K and 0.60 from 1,073 K up; no stress above a cut-off of
1,273 K (the material is treated as molten there); one stiffness factor with a slope
of $-3.5\times10^{-4}$ /K.

![Figure 15](../../figures/lpbf/k4_column_stress_h30.png)

**Figure 15.** Case K4 after the relaxation. Top: $\sigma_{xx}$ of the elements in a
vertical section and in one element layer of the build (gray: not consolidated). Bottom
left: mean stress of each element layer of the consolidated material against the
height. Bottom right: mean stress of the block over the run (four layers; the jump at
the end of a layer is the reset of the block to the plate temperature).

**Table 22.** Residual stress of the column after the relaxation (consolidated
elements, 3,447 of 3,600).

| quantity | value |
|---|---|
| layer mean $\sigma_{xx}$ / $\sigma_{yy}$ at the bottom of the plate, z = 20 um (MPa) | $-636$ / $-662$ |
| height where the layer mean changes sign (um) | about 100 |
| layer means in the upper plate and the four build layers, z = 140 to 340 um (MPa) | $+132$ to $+178$ / $+110$ to $+168$ |
| layer mean $\sigma_{zz}$ (MPa) | $-7$ to $+1$ |
| mean stress of the block before the release, at the plate temperature (MPa) | $+804$ / $+837$ (largest value of the run) |
| mean stress of the block after the release (MPa) | $+2$ / $+2$ |
| von Mises stress, mean, 95th percentile, maximum (MPa) | 436, 786, 1,227 |
| equivalent plastic strain, mean and maximum | 0.014, 0.075 |
| von Mises stress of the elements that are not consolidated, mean (MPa) | 92 |

- **The pattern is that of the 316L case and of the published process-stress results:**
  tension of 110 to 180 MPa in the built layers and the plate just below them,
  compression in the plate further down (up to $-660$ MPa in the lowest element layer),
  no stress along the build direction. The tension is nearly the same in all four
  layers.
- **While the walls are held the block carries about 0.8 GPa.** As in the 316L case
  this is the reaction of the walls on a block that was heated and cooled as a whole,
  not a residual stress; it vanishes when two walls are released.
- **The jumps of the mean stress at the start of each layer are made by the model of
  the dwell**, not by the process: the block is put back to the plate temperature in
  one step when a layer ends (section 6.4), and with the walls held this cooling
  appears as tension at once (620, 700 and 765 MPa after layers one to three), which
  then relaxes by slip during the dwell to about 455, 535 and 605 MPa.
- **What limits the result.** (1) One element per layer and 30 um in the plane: the
  stress inside a layer and across a track is not resolved; the deck on 20 um
  (16,200 elements) is shipped and has not been run to the end (57 min for a quarter of
  a step on this host). (2) The temperature dependence of the strength is assumed, and
  the cut-off at 1,273 K is a numerical choice: with the exponent 20 of the slip law a
  resistance factor $f$ multiplies the slip rate by $f^{-20}$, and a factor of 0.05 at
  the solidus does not converge. (3) The
  parameter set belongs to the mesh it was calibrated on (section 6.6). (4) The block is
  cut out of the part; the measured residual strains of the build (levine 2022 residualdata) are
  at the scale of the bridge and are not compared. (5) One grain realization.
- **What the case shows** is that the chain runs to the end on a layered build: the
  temperature and the consolidation history of the column load a crystal-plasticity body
  whose layers come into being as they are built.

### 6.10 Solidification-cracking indicators

A solidification crack starts in the last liquid films between grains: the solid network
already carries strain, and liquid can no longer flow in to fill the opening. The
thermal model resolves no film. It holds the gradient $G$ and the cooling rate
$\dot T$ at which every element froze and the temperature of every element at every
step. The service `cracking_indicators` (PINNACLE ADR 0056) turns these, with a curve of
the solid fraction $f_s(T)$, into three published indicators:

- the **time ratio** $t_V/t_R$ (clyne 1981 cracking): time between $f_s$ 0.90 and 0.99
  over time between 0.40 and 0.90, per element;
- the **steepness index**, the largest $|dT/d\sqrt{f_s}|$ up to the end of the mushy zone
  (kou 2015 cracking), a property of the curve;
- the **pressure drop over the mushy zone** by shrinkage and by deformation
  (rappaz 1999 hottearing, their Eq. 12), per element, with the strain rate taken as the
  thermal contraction rate, expansion times cooling rate.

**Verification.** The pressure-drop integrals reproduce Figure 5 of
(rappaz 1999 hottearing) for Al-Cu with the parameters of its Table I: peaks of 750 Pa
(deformation) and 700 Pa (shrinkage) at 1.5 wt % Cu, against about 810 and 730 Pa at
1.4 wt % read from the figure. The Al-Cu phase-diagram constants are textbook values
chosen for this check (partition coefficient 0.17, liquidus slope 3.0 K per wt %); the paper does
not list them, so the agreement is to about 10 %.

**Case.** Three tracks at the build parameters (285 W, 960 mm/s, hatch 110 um) on one
powder layer of 40 um, conduction model at 10 um, followed by a cool-down until all
material is solid (deck `decks/lpbf/in718/defects/cracking_hatch110_h10.i`; 3,200 steps,
18 min on the GPU host). Two curves are evaluated on the same run:

- *linear*: $f_s$ linear between the solidus and liquidus of the thermal model
  (1528 to 1610 K);
- *Scheil*: the Ni-Nb stand-in of alloy 718 (partition coefficient 0.48, liquidus slope
  $-10.5$ K per wt %, 5 wt % Nb; ghosh 2018 cellular), with the remaining liquid frozen
  at the gamma-Laves eutectic near 1185 C (cieslak 1990 comparison). It ends at 1458 K
  with 7 % of eutectic.

Assumed, with no measurement for this alloy at these rates: arm spacing 1 um, shrinkage
factor 0.03, expansion $1.6\times10^{-5}$ /K, cavitation depression 2 kPa (the value of
the paper, from castings). Viscosity 5.3 mPa s as in the flow decks.

![Figure 16](../../figures/lpbf/defects_cracking_hatch110.png)

**Figure 16.** Cracking indicators in the section across the three tracks (region
between the outer track axes). Left: pressure drop over the mushy zone (logarithmic).
Middle: time ratio. Right: the two solid-fraction curves, and the distribution of the
time ratio with the value for a uniform cooling rate (dashed).

**Table 23.** Cracking indicators of the 7,381 elements of the region (all of them froze
by themselves). Median, with the 5th to 95th percentile in brackets.

| quantity | linear curve | Scheil curve with eutectic |
|---|---|---|
| end of the mushy zone | 1530 K, $f_s$ 0.98 | 1458 K, $f_s$ 0.93 |
| steepness index (K) | 162 | 2,798 |
| time between $f_s$ 0.40 and 0.90 (us) | 195 | 501 |
| time between $f_s$ 0.90 and 0.99 (us) | 26 | 117 |
| time ratio $t_V/t_R$ | 0.138 (0.077 to 0.204) | 0.245 (0.118 to 0.335) |
| the same for a uniform cooling rate | 0.160 | 0.291 |
| pressure drop by shrinkage (MPa) | 2.5 | 4.4 |
| pressure drop by deformation (MPa) | 0.05 | 0.55 |
| total pressure drop (MPa) | 2.5 (0.31 to 59) | 5.0 (0.61 to 116) |
| total, by depth below the surface: 0 to 40 / 40 to 80 / 80 to 140 um (MPa) | 13.7 / 2.5 / 0.6 | 26.8 / 4.8 / 1.2 |
| share of elements above the cavitation depression of 2 kPa | 1.00 | 1.00 |

Gradient and cooling rate at freezing: $2.6\times10^{6}$ K/m ($0.4$ to $11\times10^{6}$)
and $1.6\times10^{5}$ K/s ($0.9$ to $4.7\times10^{5}$); strain rate 2.5 /s.

- **The curve decides the level, the thermal field the pattern.** The Scheil curve
  gives a steepness index 17 times that of the linear curve, a time ratio 1.8 times and
  a pressure drop twice as large. Both curves give the same map: every indicator comes
  from the same $G$ and $\dot T$.
- **The pressure drop is largest in the material that freezes last.** It rises from
  0.6 MPa at the bottom of the pool to 14 MPa in the top 40 um (linear curve), because
  the gradient falls from $6.7\times10^{6}$ to $0.9\times10^{6}$ K/m and the drop goes
  with $1/G^2$ for the deformation part and $\dot T/G^2$ for the shrinkage part.
  Shrinkage is 50 times (linear) and 8 times (Scheil) the deformation part.
- **The time ratio points the other way**: it is smallest at the top (0.11 against 0.17
  at the bottom, linear curve), where the cooling slows down late in the passage. The
  two indicators do not rank the locations alike; they measure different things (time
  available against feeding resistance).
- **The cavitation threshold of castings carries no information here.** Every element
  exceeds 2 kPa by two to four orders of magnitude, by shrinkage alone, so the largest
  sustainable strain rate of the criterion is negative everywhere. With an arm spacing
  near 1 um the permeability of the mushy zone is $10^{4}$ times smaller than in the
  casting of the paper (100 um). The absolute value depends on the square of an assumed
  spacing; the report is a relative map, not a statement that the material cracks.
- **The thermal field behind it is the conduction pool of section 6.4**, which holds its
  heat too long: the three pools merge and the last material freezes 1.7 ms after the
  laser has left. Gradients and cooling rates of a pool with flow will differ.
- **Material that did not freeze by itself has no indicator.** A change of layer that
  sets the block to the plate temperature while a pool is liquid, or the end of a run
  with liquid left, leaves no freezing record; the service skips such a step and drops
  the passages it cuts short. The case therefore has one layer and a cool-down, and all
  7,381 elements of the region carry both indicators.
- **No measurement to compare with.** No open table of cracking against process
  parameters for alloy 718 was found (section 6.8). The indicators are verified against
  their definitions and one published curve, not validated on this alloy.
- **Not covered:** the strain rate from the stress stage, crack propagation, liquation
  and solid-state cracking.

### 6.11 Case K2 with melt-pool flow (reported separately from the conduction column)

The column of section 6.4 (600 x 600 um, 200 um of plate, four layers of 40 um, five
tracks per layer, 10 um elements, 30 order parameters) with the flow kernels of section
2.4 added (deck `decks/lpbf/in718/k2/k2_column_flow_h10.i`). The step is five times
smaller than without flow, with four flow sub-steps. The cut sides and the bottom are
walls for the velocity. Nothing was refitted.

**Table 24.** Four layers with and without flow, seed 1.

| quantity | conduction (free build surface, section 6.4) | with flow | measured |
|---|---|---|---|
| grains in the build | 391 | 450 | |
| median equivalent diameter (um) | 37.7 | 34.8 | 11.5 |
| share of the build within 15 deg of <100> / <110> / <111> along the build direction | 0.20 / 0.17 / 0.17 | 0.44 / 0.05 / 0.06 | 0.10 / 0.21 / 0.10 |
| nucleation events | 3,721 | 5,834 | |
| deepest melting below the last surface (um) | 250 | 260 | |
| largest number of liquid elements at one time | 17,006 | 29,865 | |
| largest pool extent in the layer plane (um) | 540 | 600 (the block) | |
| time above melting, last surface, median (ms) | 2.38 | 2.37 | 1.28 |
| cooling rate at freezing, last surface, median (K/s) | 64,000 | 41,000 | 189,000 |
| gradient at freezing, all molten elements, median (K/m) | $3.5\times10^{6}$ | $1.9\times10^{6}$ | |
| largest liquid speed in the stored frames (m/s) | | 2.95 | |
| unmelted deposited elements of the scanned patch | 0 of 30,976 | 0 of 30,976 | |
| wall time on the GPU host (s) | 5,331 | 47,322 | |

![Figure 17](../../figures/lpbf/k2_grains_column_flow_h10.png)

**Figure 17.** Grains of the column with flow, colored by the crystal direction along
the build direction. The dashed line is the top of the plate.

- **The flow column is not a better column; the block is too small for it.** With flow
  the pool spreads until it touches the walls of the block (600 um), holds nearly twice
  as many liquid elements as the conduction pool, and remelts the plate to 100 um
  below its top in the middle of the section (Figure 17). The whole block becomes one pool
  in every layer. Sides that should be surrounded by cold material are closed walls
  with a weak far-field exchange.
- **A few large grains with <100> along the build direction take the block** (share
  0.44 against 0.20 without flow and 0.10 measured). In a pool this large the front
  moves upward everywhere and the favored direction wins over many layers. This is a
  consequence of the block-sized pool and does not support a statement about the
  texture of the build.
- **Thermal history of the surface: no gain.** The time above melting is unchanged
  (2.37 ms against 1.28 ms measured), and the cooling rate at freezing is lower than
  without flow and further from the thermography value.
- **What the run does show:** the flow kernels, the free build surface under unbuilt
  layers (PINNACLE ADR 0054), the grain field and the nucleation work together over
  four layers and 45,200 steps; nothing stays unmelted; the largest liquid speed of a
  stored frame is 1.1 m/s in the median and 2.95 m/s at most.
- **The dwell of this deck adds to it.** The block is set to the plate temperature as
  soon as the last track of a layer ends, with about 27,000 elements still liquid, and
  0.2 ms between tracks let the liquid accumulate from 5,800 elements at the start of
  the second track to 22,900 at the start of the fifth. The decks of the wide column
  (section 8.3) spread the next layer at the end of the dwell and hold the scan until
  the material is solid.
- **Cost**: 13.1 h, nine times the conduction column. A block wide enough to keep the
  pool away from its sides (1.2 mm) has four times the elements; its decks, sized for
  several GPUs, are in section 8.3.

![Figure 18](../../figures/lpbf/animations/k2_column_flow_h10_2d_frames/frame_070.png)

**Figure 18.** The column with flow at 7.0 ms, during the second layer. Top: grains in
a vertical section and on the build surface (white: liquid; gray: powder or empty; line:
liquidus). Bottom: temperature with the velocity of the liquid (color range capped at
3,200 K). Frame 70 of `figures/lpbf/animations/k2_column_flow_h10_2d.gif`; the isometric
view of the same run is `k2_column_flow_h10_3d.gif`, and the conduction column is
`k2_column_h10_r2_2d.gif` and `_3d.gif` (227 frames each; every tenth frame as PNG in
the `_frames` folders).

### 6.12 Validation of the defect indicators against published data

The indicators of section 6.8 were evaluated, as coded in PINNACLE, on four published
data sets (`scripts/lpbf_defects_validate.py all`; results in
`data/lpbf/defects/validation_*.json`). None of the sets was made for this purpose, and
each tests less than its size suggests; what each can and cannot say is stated with it.

**Keyhole number against measured depressions** (gan 2021 keyhole, Supplementary Data 1:
87 X-ray measurements of the vapor depression on four alloys, absorptivity measured).
The table has no porosity label, so the porosity boundary of the paper cannot be tested.
Taking "depression at least one spot diameter deep" as the event:

- the keyhole number separates the two classes with an area under the ROC curve of
  0.993; the best threshold is 6.27, against the 6 of the paper, with 96.6 % of the rows
  classified correctly (53 deep, 34 shallow);
- all 52 rows above $Ke = 6$ are deeper than one spot radius, against 16 of 35 below.

**Keyhole number against melt-pool mode labels** (akbari 2022 meltpoolnet: 840 laser
rows of five alloys with complete inputs). The labels are assigned by the compilers
from the shape of the pool; they are not measured porosity. The absorptivity is not in
the table; within one alloy the ranking does not depend on it.

**Table 25.** Keyhole number as a classifier of the label "keyhole" against
"desirable", with the properties listed in the compilation (room temperature).

| alloy | rows | keyhole / desirable | area under the ROC curve | accuracy at the best threshold |
|---|---|---|---|---|
| alloy 718 | 148 | 81 / 36 | 0.853 | 0.80 |
| 17-4 PH | 200 | 30 / 77 | 0.971 | 0.93 |
| 316L | 277 | 69 / 107 | 0.614 | 0.68 |
| Ti-6Al-4V | 209 | 135 / 43 | 0.418 | 0.71 |
| five alloys pooled | 584 | | 0.683 | |

![Figure 19](../../figures/lpbf/defects_validation_modes.png)

**Figure 19.** Left: keyhole number of the rows of the compilation at an absorptivity
of 0.35, by alloy and mode label (dashed: 6, dotted: 1.4). Right: ROC curves of the
keyhole number for the label "keyhole" against "desirable".

- **For alloy 718 the threshold of the paper transfers, if the properties are taken at
  the liquidus.** With the properties of this study (section 3) the keyhole number is
  0.51 times the value from room-temperature properties, and the best threshold falls at
  6.08 for an absorptivity of 0.35. At $Ke = 6$: 63 keyhole rows flagged and 18 missed,
  31 desirable rows passed and 5 flagged (accuracy 0.80). With room-temperature
  properties the same threshold flags nearly every row.
- **It does not transfer to every alloy.** The ranking is good for 17-4 PH and alloy
  718, weak for 316L and absent for Ti-6Al-4V in this compilation. A single threshold
  over the five alloys is right for 58 % of the rows.
- The normalized-enthalpy threshold could not be tested: the table has no boiling
  temperature.

**Overlap rule against measured pool sizes** (the same compilation: 331 rows with hatch,
layer thickness, pool width and depth; 109 of them with a mode label).

![Figure 20](../../figures/lpbf/defects_validation_overlap.png)

**Figure 20.** Overlap index $(H/W)^2 + (L/D)^2$ from measured pool width and depth,
by mode label, and its ROC curve for the label "lack of fusion".

- **The rule finds lack of fusion and over-calls it.** An index above 1 flags 25 of the
  26 rows labelled lack of fusion (sensitivity 96 %) and also 56 of the 83 others
  (specificity 33 %). As a ranking it is good: area under the ROC curve 0.863, best
  threshold 1.67 (79 % correct); the median index is 12.9 for the lack-of-fusion rows
  and 1.44 for the others.
- **The test is partly circular.** The compilers label lack of fusion where the depth is
  below 1.5 layers, which is the $(L/D)$ term of the index: 19 of the 26 rows meet that
  rule. The hatch term alone, $(H/W)^2 > 1$, also flags 19 of the 26.
- **Density.** Only 53 rows carry a relative density, all with an index of at most 1
  (0.02 to 0.96). The rule calls all of them fully melted; their density is 89.8 to
  99.94 % (median 97.5 %), lowest where the index is smallest. Those are deep, heavily
  overlapped pools: porosity of over-melting, which the overlap rule does not address.

**Relative density against keyhole number** (dovgyy 2021 compilation: 257 rows for 316L
from 21 papers, 144 for alloy 718 from 6; no pool sizes, so the overlap rule cannot be
formed; absorptivity 0.35 assumed; mixed density methods). For 316L the share of rows
below 99 % density falls from 0.68 below $Ke = 3$ to 0.10 between 16 and 30: the
low-energy side shows, and no rise toward high keyhole numbers is visible. Alloy 718
shows no trend. This neither supports nor refutes a porosity threshold
(`figures/lpbf/defects_validation_density.png`).

**Pores from X-ray tomography** (watring 2023 pspdata: per-pore lists of three build
conditions of alloy 718; the columns are undocumented, and the sizes are inferred from
their internal consistency). The condition with by far the most lack-of-fusion pore
volume (168 W, 1,475 mm/s) has the lowest keyhole number of the three (7.2 at an
absorptivity of 0.35, against 10.5 and 12.9), but all three are above the keyhole
threshold: the keyhole number does not flag lack of fusion. The overlap index could
not be formed, because the record gives no pool size
(`figures/lpbf/defects_validation_pores.png`).

**Cracking.** No table with a cracking label or measure was found. The cracking
indicators of section 6.10 are verified against one published curve and remain
unvalidated.

**Table 26.** What the validation supports.

| indicator | evidence | verdict |
|---|---|---|
| keyhole number, threshold 6 | measured depressions (87 rows); mode labels of alloy 718 and 17-4 PH | supported, with properties at the liquidus; not for 316L and Ti-6Al-4V labels |
| overlap index, threshold 1 | 109 labelled rows with measured pool sizes | finds lack of fusion (96 %), over-calls it (33 % specificity); labels partly circular |
| unmelted material of a run | none (needs pool sizes or porosity for the simulated conditions) | not validated |
| normalized enthalpy | none (no boiling temperature in the tables) | not validated |
| balling ratio | none | not validated; not informative with this model (section 6.8) |
| cracking indicators | none | not validated |

### 6.13 Case K1 with a free surface (keyhole depression)

The conduction model and the flow under a flat surface leave the deep tracks 15 to 44 %
too shallow (sections 6.2 and 6.5), and a penetration depth of the beam fitted to two
tracks stands in for what is missing: the vapor recoil pushes the surface down and the
beam goes with it. Here the surface is free to move (PINNACLE ADR 0058). A phase field
marks the metal against 50 um of gas above the plate and moves with the liquid; the
beam deposits its flux where a vertical ray meets the surface, the losses and the
surface stress (capillary pressure and thermocapillary shear) act on the surface, and
the recoil acts along its normal. The beam has no penetration depth. Not in the model:
reflections of the beam inside the depression, the dependence of the absorption on the
angle, the loss of mass by evaporation, the gas flow.

**Verification** (PINNACLE test suite): the beam deposits its power within 2 % on a
surface tilted by 37 degrees; the surface stress and the recoil integrate to their
surface values on plane and tilted surfaces; a plane surface carried 200 um by a
uniform flow arrives within 0.3 elements with its width kept; a liquid disc holds the
Laplace pressure, 29 % high with 6 elements per radius and 12 % with 12 (first order
in the width of the surface).

**Cases.** The seven NIST tracks at 10 um, with the flow constants of section 6.5 and a
surface tension of 1.8 N/m at the liquidus (ASSUMED). Two sets: the absorptivity of the
conduction fit, 0.7724, unchanged (`k1_free_surface_study_h10.i`); and the absorptivity
refitted for this model on the two fit tracks, 0.65, at which their mean depth error is
$-1$ % (`k1_free_surface_study_h10_b.i`). 18 to 56 min per track on the GPU host with
three or four runs side by side.

**Table 27.** Depth and width of the seven tracks against the measurement, by model
(error in %; rms over the seven tracks; fit tracks: 0 and 1.2).

| model | fitted on the two fit tracks | depth: rms, mean, range | width: rms, mean, range |
|---|---|---|---|
| conduction (section 6.2) | absorptivity, penetration depth | 23.4, $-15.8$, $-44$ to $+9$ | 8.6, $+2.4$, $-8$ to $+19$ |
| flow, flat surface (6.5) | none (the two above kept) | 21.0, $-11.4$, $-42$ to $+16$ | 6.3, $+2.0$, $-9$ to $+9$ |
| source depth from the keyhole number (6.7) | none (absorptivity in $Ke$ 0.50 stated) | 21.1, $+14.6$, $-13$ to $+38$ | 10.4, $-8.6$, $-19$ to $+1$ |
| free surface, absorptivity 0.7724 | none; no penetration depth | 13.8, $+12.1$, $+4$ to $+26$ | 17.1, $+15.6$, $+3$ to $+27$ |
| free surface, absorptivity 0.65 | absorptivity | 13.8, $-9.6$, $-26$ to $+8$ | 13.2, $+11.2$, $-2$ to $+20$ |

![Figure 21](../../figures/lpbf/k1_free_surface_compare.png)

**Figure 21.** Computed against measured depth and width of the seven tracks for the
models of Table 27.

**Table 28.** The depression in the free-surface runs (absorptivity 0.7724): depth and
width of the melted section, the deepest point the surface reached, and gas enclosed
below the surface in the 41 stored frames.

| track | power (W), speed (mm/s), spot radius (um) | keyhole number at this absorptivity | depth, computed / measured (um) | width, computed / measured (um) | deepest depression (um) | frames with enclosed gas (largest pocket) |
|---|---|---|---|---|---|---|
| 0 | 285, 960, 33.5 | 21.5 | 151 / 140 | 152 / 136 | 100 | 0 |
| 1.1 | 285, 960, 24.5 | 34.4 | 262 / 227 | 122 / 106 | 220 | 26 (47 um) |
| 1.2 | 285, 960, 41.0 | 15.9 | 129 / 102 | 172 / 142 | 90 | 0 |
| 2.1 | 285, 1,200, 33.5 | 19.3 | 123 / 110 | 144 / 113 | 80 | 0 |
| 2.2 | 285, 800, 33.5 | 23.6 | 183 / 177 | 162 / 156 | 120 | 1 (16 um) |
| 3.1 | 325, 960, 33.5 | 24.6 | 181 / 166 | 157 / 134 | 130 | 1 (16 um) |
| 3.2 | 245, 960, 33.5 | 18.5 | 129 / 117 | 149 / 129 | 80 | 0 |

![Figure 22](../../figures/lpbf/animations/k1_free_surface_h10_case1.1_frames/frame_012.png)

**Figure 22.** Track 1.1 (the smallest spot) at 0.36 ms. Top: section along the track
axis; green: the surface; gray: gas; arrows: velocity of the liquid. The depression
under the beam is 200 um deep, and a gas pocket has been closed off behind it. Bottom:
the plane just below the plate surface. Animations of the seven tracks:
`figures/lpbf/animations/k1_free_surface_h10_case*.gif`.

- **The deep tracks are no longer too shallow.** With nothing refitted and no
  penetration depth, every track is 4 to 26 % too deep, the deepest one (1.1, the
  smallest spot) by 15 % where conduction left it 44 % short. The spread of the depth
  errors over the seven tracks falls from 17 points (conduction, flat flow) to 7: the
  model now carries the dependence of the depth on the spot size, which a flat surface
  could not (section 6.5). In Figure 21 the flat models level off near 130 um whatever
  the measured depth, and the free-surface depths rise with it.
- **One refitted parameter does not improve the set.** At 0.65 the two fit tracks are
  right in the mean, but the depth of the keyhole tracks falls faster than measured
  (track 1.1 from 262 to 169 um for 16 % less absorbed power), and the rms error stays
  at 13.8 %. Interpolating linearly between the two sets, an absorptivity near 0.70
  would give about 8 % rms over the seven tracks; that is an estimate from two points,
  fitted on all tracks, and was not run.
- **The width is 11 to 16 % too large in the mean** in both sets, where the flat models
  were within 2 %. All of the absorbed power now arrives at the surface, and the
  outward surface flow spreads it; the missing reflections inside the depression would
  move part of it down.
- **The depression grows with the keyhole number**: 80 to 100 um for the four tracks
  below $Ke$ of 22, 120 to 130 um for the two near 24, 220 um at 34. It stays below the
  depth of the depression law of section 6.7 at this absorptivity (230 to 320 um); the
  law was established with measured absorptivities, which this record does not give.
- **Enclosed gas appears with the keyhole number.** Pockets below the surface are found
  in 26 of 41 frames for track 1.1, once each for the two tracks next in keyhole
  number, and never for the other four. This is the order the keyhole-porosity
  criterion predicts. None of the pockets is left in the frozen track.
- **That none survives is not evidence of a pore-free track.** The term that keeps the
  profile of the phase field removes gas regions of a few elements, and the model has
  no gas pressure inside a pocket. Whether a pinched-off bubble is trapped or lost is
  beyond this model at 10 um.
- **Conservation and the surface left behind.** The amount of metal changes by less
  than 0.05 %. Every track ends with a dent of 20 um at the end of the track and a
  rise of 10 to 20 um, at the resolution of the element.
- **Numerical notes.** The surface terms carry the weight $3\phi^2$, which keeps them on
  the metal side, and the evaporative loss is taken implicitly at the nodes; both are
  needed for the tracks of highest intensity at this step size.
- **Not validated:** the shape of the depression in time (no X-ray record for these
  tracks) and the pore count.

### 6.14 Gas pores as tracers in the melt pool

Powder carries gas between and inside its particles. The service `pore_tracers`
(PINNACLE ADR 0059) follows it as points: when a powder element first melts it releases
pores, which move with the liquid and rise by buoyancy, are trapped where the liquid
freezes and are lost when they reach the surface.

**Case.** One powder layer of 40 um on the plate, three tracks of 440 um at the build
parameters, flow under a flat surface, 10 um elements; the scan is held between tracks
until the material is solid (deck `decks/lpbf/in718/defects/pores_flow_h10.i`; 8,748
steps, 92 min on the GPU host beside other runs). The gas released is 1 % of the powder
volume in pores of 10 um median diameter with a log-normal spread of 0.3. Both numbers
are ASSUMED: no measurement of the powder lot is available. The result is therefore the
share that survives, not a porosity.

**Table 29.** Fate of the pores.

| quantity | value |
|---|---|
| pores released | 190 |
| lost at the surface | 166 (87 %) |
| trapped in the solid | 24 (13 %) |
| time from release to loss, median | 66 us |
| depth of the trapped pores below the surface, median / largest | 30 / 102 um |
| diameter of the trapped pores, median | 10.4 um (released: 10.4 um) |
| gas porosity of the melted material between the outer track axes | 0.04 % (9 pores) |

![Figure 23](../../figures/lpbf/defects_pores_flow_h10.png)

**Figure 23.** Trapped pores (red, size by diameter) in the melted material (gray), in
two sections, and the time the lost pores lived.

- **The pool loses most of its gas quickly.** Seven of eight pores reach the surface,
  half of them within 66 us of their release: the liquid at the surface moves at 1 to
  3 m/s (section 6.11), and a pore is released within 40 um of it.
- **Trapping is a matter of the flow, not of buoyancy.** The Stokes rise speed of a
  10 um pore in this liquid is 0.08 mm/s; in the 1 to 2 ms a pool lives it rises by a
  fraction of a micrometre. The trapped pores are those the flow carried down, to as
  deep as 100 um, into material that froze before they came back.
- **No size effect at these sizes**: the trapped pores are as large as the released
  ones, as expected when buoyancy does not act.
- **Limits.** The pores do not act on the flow, do not merge, grow or dissolve. A pore
  moves with the velocity of the element around it (first order). With the flat surface
  a pore is lost when it comes within half an element of the surface. In the 600 um
  block the pool reaches the walls (section 6.11), so the flow is not that of a free
  track. No pore measurement of a single layer exists to compare with; the tomography
  record of section 6.12 gives pores of a build, with undocumented columns.

### 6.15 Process-window study on eight H200 cards (run set H200-A, reported from note A)

Sections 6.15 to 6.17 use runs made on two machines with three states of PINNACLE. A run
is named by its run set:

| run set | machine | PINNACLE | precision, environment | decks | source |
|---|---|---|---|---|---|
| H200-A | 8 x NVIDIA H200 (143 GB per card), several cards shared with other jobs | checkout with changelog entries to 2026-11-29 (ADR 0060); commit not recorded in the source | float64, torch 2.15.0+cu132 | written from templates of this repository; settings in sections 2 and 6 of the source; not stored here | note A: `docs/notes/pinnacle_development_note_2026-12-02.md` |
| H200-B | the same machine, one deck per card | branch `feat/multi-gpu-and-am-feature-update`, changelog to 2026-12-02 (ADR 0061 to 0064); commit not recorded in the source | float64, torch 2.15.0+cu132 | the twelve decks of `decks/lpbf/in718/window/` and 44 decks written by `pinnacle lpbf deck` (settings in the source) | note B: `docs/notes/pinnacle_development_note_2_2026-12-03.md` |
| Radeon host | one AMD Radeon card (`rocm-server`) | commit 2962e03 of the same branch (ADR 0065) for section 6.17.4, and `master` at 0fcf179 for its two Watring patches; the working tree committed as c311d7d (ADR 0066) for section 6.18 | float64 | named per run in `docs/run_ledger.md` (rows `lpbf-window-*`, `lpbf-followup-*`) | this report |

Run set H200-A is the process chain of this report used as a generator of process data
over a window of alloy 718: 39 single tracks with a free surface, 42 conduction patches
of three powder layers, 14 free-surface patches with grains and pore tracers,
element-size checks at 5 um, and timing probes of a 12-layer box. **None of these runs
was made or repeated for this report.** The free-surface patches of that version are replaced by the runs of section
6.16, made after PINNACLE was changed. The tables of note A are stored as `data/lpbf/in718/window/*.csv` (provenance
`reported_table` of note A) by `scripts/lpbf_window_study.py tables`; its command
`check` compares them with the NIST values of this repository and with the text of
note A. The published process points of the patches are named in note A (Watring 2020,
Liu 2023, Sharma 2024, Reddy 2024); those works are not in the bibliography of this
study and their values were not checked against the publications here.

**Window.** Power 120 to 400 W, speed 300 to 1,770 mm/s, hatch 100 to 170 um, layer 20 to
60 um, beam diameter (D4sigma) 49 to 110 um; reference point 285 W, 960 mm/s, 110 um,
40 um, 77 um, plate at 80 C (the NIST AM Bench 2022 build). Material data as in
section 3.1. The decks are those of sections 6.13 (track with a free surface,
absorptivity 0.65), 6.8 (conduction patch with the source depth from the keyhole number,
section 6.7) and 6.11 with 6.13 and 6.14 combined (free surface over powder layers with
30 order parameters and pore tracers).

#### 6.15.1 The seven NIST tracks (accuracy tier 4)

**Table 30.** Single tracks of AMB2022-03 at 10 um with a free surface, run set
H200-A, against the NIST sections (weaver 2022 trackdata). Measured values: mean
and sample SD of six sections (section 3.1); the values quoted in note A agree with
them to 0.04 um.

| line | P (W) | v (mm/s) | D4sigma (um) | depth measured (um) | depth computed | error (%) | width measured (um) | width computed | error (%) | wall (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 285 | 960 | 67 | 139.7 ± 1.9 | 126.3 | -9.6 | 136.3 ± 2.9 | 148.0 | +8.6 | 208 |
| 1.1 | 285 | 960 | 49 | 227.2 ± 3.2 | 168.5 | -25.8 | 106.2 ± 3.6 | 126.4 | +19.0 | 329 |
| 1.2 | 285 | 960 | 82 | 102.4 ± 1.1 | 110.5 | +7.9 | 141.7 ± 1.8 | 157.8 | +11.4 | 229 |
| 2.1 | 285 | 1200 | 67 | 109.7 ± 1.7 | 105.6 | -3.8 | 112.9 ± 1.7 | 135.9 | +20.4 | 185 |
| 2.2 | 285 | 800 | 67 | 176.5 ± 2.6 | 149.0 | -15.5 | 156.1 ± 4.9 | 153.6 | -1.6 | 264 |
| 3.1 | 325 | 960 | 67 | 166.1 ± 2.0 | 143.7 | -13.4 | 134.3 ± 2.5 | 150.6 | +12.2 | 231 |
| 3.2 | 245 | 960 | 67 | 116.9 ± 1.2 | 110.1 | -5.8 | 129.4 ± 1.6 | 140.7 | +8.7 | 191 |

![Figure 24](../../figures/lpbf/window_tracks_ambench.png)

**Figure 24.** Computed against measured pool depth and width of the seven tracks
(Table 30); horizontal bars: SD of the NIST sections.

- **Run set H200-A reproduces section 6.13.** The rms error is 13.6 % in depth and
  13.1 % in width (rms of the logarithm 0.151 and 0.122, as note A states), against
  13.8 % and 13.2 % for the same model and absorptivity on the GPU host of this report
  (Table 27). Six of the seven tracks have the same depth and width to 0.1 um on the two
  machines (NVIDIA cards there, an AMD card here); track 2.2 is 149.0 um deep there and
  146.7 um here (width 153.6 against 153.4 um). The cause of that one difference is not
  known (note A sizes the plate to the pool; the deck of this report has a plate of
  350 um for every track).
- **The error grows with the depth of the depression.** The shallow track (1.2) is 8 %
  too deep, the deepest (1.1) 26 % too shallow, and the width is 9 to 20 % too large on
  six of seven tracks: the signature of a beam that is absorbed once where it first
  meets the surface (section 6.13). The measurement scatter (1 to 3 %) is far below the
  model error.
- **A pool law fitted on computed tracks only** (the 39 tracks of Table 31, none of
  the measurements) is reported by note A to predict the seven measured sections to an
  rms of the logarithm of 0.097 in depth and 0.124 in width:
  $D = D_c\,[1 + a\,(Ke - Ke_0)]$, $W = W_c\, b\,(d/67\ \mathrm{um})^m$ with $a$ 0.0313,
  $Ke_0$ 14.08, $b$ 0.757, $m$ 0.412, where $D_c$ and $W_c$ are the depth and width of
  a Gaussian conduction pool. The fit was not repeated here (note A does not give the
  conduction pool it starts from).

#### 6.15.2 Single tracks across the window

**Table 31.** The 39 tracks (free surface, 10 um, plate at 80 C): ranges, and the two
ends of the window. Full table: `data/lpbf/in718/window/tracks_window.csv`. The keyhole
number is that of note A (absorptivity 0.70, beam radius D4sigma / 2); it is 1.39 times
the number of section 6.8 for the same point, which takes the properties at the
liquidus, so the two scales must not be mixed.

| quantity | range over the window | lowest keyhole number (168 W, 1,475 mm/s) | reference (285 W, 960 mm/s, 77 um) | highest (400 W, 300 mm/s) |
|---|---|---|---|---|
| keyhole number (note) | 10.9 to 57.7 | 10.9 | 23.0 | 57.7 |
| pool depth (um) | 55 to 647 | 55.3 | 117.5 | 647.4 |
| pool width (um) | 104 to 249 | 104.1 | 159.5 | 200.3 |
| depth over width | 0.52 to 3.23 | 0.53 | 0.74 | 3.23 |
| freezing gradient G (K/m), median | 2.9e6 to 8.1e6 | 8.1e6 | 6.1e6 | 2.9e6 |
| front speed R (m/s), median | 0.069 to 0.161 | 0.161 | 0.111 | 0.090 |
| cooling rate at freezing (K/s), median | 2.2e5 to 1.2e6 | 1.2e6 | 5.4e5 | 2.2e5 |
| \|cos\| of the freezing direction to the build direction, median | 0.13 to 0.73 | 0.72 | 0.68 | 0.13 |
| wall time on one H200 (s) | 158 to 2,523 | 162 | 222 | 2,523 |

![Figure 25](../../figures/lpbf/window_tracks_keyhole_number.png)

**Figure 25.** Pool depth and width, cooling rate at freezing and direction of freezing
of the 39 tracks against the keyhole number of note A; color: beam diameter.

- **Depth follows the keyhole number over a factor of twelve**, the width does not: at
  one keyhole number a smaller beam gives a narrower pool (the two dark points).
- **The freezing direction turns sideways in keyhole pools.** The median \|cos\| to the
  build direction is 0.65 to 0.73 for keyhole numbers below 30 and falls to 0.36 and
  0.13 at 44 and 58: a deep, narrow pool freezes from its walls. This is the input a
  grain-scale model needs and a conduction pool cannot give.
- **Cooling rates** fall from 1.2e6 K/s at the fastest, coldest track to 2.2e5 K/s in
  the deepest keyhole pool.

**Against the NIST thermography of the build** (lane 2023 thermographydata;
`data/lpbf/in718/k2_thermography_leg9_summary.csv`): the solid cooling rate of leg 9 has
a median over 51 layers of 1.9e5 K/s (layer medians 1.2e5 to 3.9e5 K/s). The three-layer
patches of note A freeze at 1.2e5 to 3.8e5 K/s (median cooling rate at the freezing
front; note A gives the range, not the patch values), the single tracks at 2.2e5 to
1.2e6 K/s. The patches lie in the measured band and the single tracks above it, which
supports note A's reading that the heat left by neighbouring tracks and layers
matters. The two quantities are not the same: NIST's is the mean rate of the solid
between two temperatures seen by a camera at the surface, the computed one the rate at
the freezing front in the volume. Tier 4 in kind only; no number is claimed.

#### 6.15.3 Lack of fusion from conduction patches

Three layers of three tracks at 10 um, conduction with powder layers, 600 x 600 um;
unmelted powder between the outer track axes is counted as voids (section 6.8).
28 published process points and 14 variations about the reference
(`patches_conduction.csv`).

**Table 32.** The 20 published points with a measured relative density.

| regime reported | points | computed unmelted share (%) | measured porosity, 100 - density (%) |
|---|---|---|---|
| lack of fusion | 5 | 0.11 to 0.74 | 0.23 to 6.9 |
| dense | 10 | 0 to 0.17 | 0.07 to 1.3 |
| keyhole | 4 | 0 | 1.3 to 7.1 |
| cracks | 1 | 0.03 | 1.5 |

![Figure 26](../../figures/lpbf/window_patches_lack_of_fusion.png)

**Figure 26.** Left: computed unmelted share against the overlap index of the computed
pool, marked by the regime the article reports. Right: computed unmelted share against
the measured porosity; a zero is drawn at 0.002 %.

- **Whether lack of fusion occurs is found.** With a threshold of 0.1 % on the unmelted
  share, 19 of the 20 points with a measured density are on the side the article
  reports (note A states 18 of 19 without giving its threshold; the miss is a dense
  point with 0.17 %). All five lack-of-fusion points are found. Tier 4, with the caveat
  that the published values were not checked here.
- **How much is not.** At four of the five lack-of-fusion points the measured porosity
  is 8 to 26 times the computed unmelted share (at the fifth, 99.77 % dense, they are
  equal). At 5 um the share deep in the regime is 0.66 % against 0.74 % at 10 um, so
  resolution is not the cause (Table 33). The model lays a powder layer as dense
  material of the layer thickness; a real layer is thicker by the inverse of its packing
  and uneven (section 6.15.6).
- **The overlap index does not separate these points**: every point but one is below 1,
  the lack-of-fusion points lie at 0.57 to 0.77 among dense ones at 0.41 to 0.66. The
  rule of section 6.8, applied to the pool of the patch itself, is not a criterion here;
  section 6.12 found the same with published pool sizes.
- **Keyhole porosity is not in a conduction patch**: the four keyhole points, 1.3 to
  7.1 % porous, have no unmelted material and need the free surface.

**Table 33.** Element-size check of note A, 5 um against 10 um.

| deck | 10 um | 5 um | cost at 5 um |
|---|---|---|---|
| AM Bench track 0 | depth 126.3 um, width 148.0 um | 124.3 um, 155.5 um | 6,594 s on one card (208 s at 10 um) |
| lack-of-fusion point (168 W, 1,475 mm/s) | unmelted 0.74 %, 5 voids, largest 31 um | 0.66 %, 6 voids, 27 um | 17,455 s on one card (505 s) |
| hatch 150 um | 0 % | 0.05 %, 2 voids, 18 um | 10,303 s on two cards (614 s) |
| hatch 170 um | 1.50 %, 10 voids, 50 um | 2.99 %, 4 voids, 68 um | 10,239 s on two cards (616 s) |

The track is converged to 2 % in depth and 5 % in width. The onset of lack of fusion with
the hatch is not: at 150 um the 10 um mesh shows none and the 5 um mesh a first void,
and at 170 um the share doubles.

#### 6.15.4 Free-surface patches with grains and pores

Three layers of three tracks of 310 um with a free surface over powder layers, 30 order
parameters, nucleation and pore tracers, 10 um, 133,200 to 205,200 elements
(`patches_free_surface.csv`).

**Table 34.** The 14 patches of run set H200-A.

| outcome | patches | state now |
|---|---|---|
| fused completely, metal kept (mean phase field 0.97 to 0.99) | 6 | rerun at the same points after the change (section 6.16.5) |
| left powder unmelted and lost it as gas (mean phase field 0.20 to 0.52) | 5 | invalid on that version; the powder is kept now (section 6.16.1) |
| non-finite at 12 to 15 ms with a step of 0.5 us (keyhole points, 240 to 400 W at 300 to 520 mm/s) | 3 | finish now (section 6.16.4) |

The combination of powder layers and a free surface was outside the model of that
version (section 6.13, PINNACLE ADR 0058): the layers above the surface of the scan path
were switched off and never became material, so powder a track did not melt stayed gas.
The results of the patches are those of section 6.16.

#### 6.15.5 Cost on eight GPUs

**Table 35.** Wall times of run set H200-A (float64; several cards shared with other
jobs).

| runs | number | elements | wall time each | sum |
|---|---|---|---|---|
| single tracks, free surface, 10 um | 39 (and the seven NIST tracks) | about 2e5 | 158 to 2,523 s on one card | 3.4 h |
| conduction patches, 10 um | 42 | about 1.2e5 | 476 to 1,113 s on one card | 7.3 h |
| free-surface patches with grains, 10 um | 11 finished | 122,400 to 205,200 | 8,330 to 13,832 s on one card | 34.3 h |
| element-size checks, 5 um | 4 | eight times the 10 um decks | 6,594 to 17,455 s on one or two cards | 12.4 h |

**Table 36.** The 12-layer reference box (600 x 600 um, five tracks of 440 um per layer,
dwells of 1 ms and 3 ms), from timing probes of 200 to 1,000 steps. Not run.

| deck | elements | step (us) | steps | s per step on 8 cards | memory | days |
|---|---|---|---|---|---|---|
| 5 um, free surface with grains | 2,044,800 | 0.125 | 1,052,000 | 0.79 | 10.0 GB per card | 9.7 |
| 5 um, flow under a flat surface | 1,900,800 | 0.125 | 1,052,000 | 0.91 | 9.5 GB per card | 11.1 |
| 5 um, conduction | 1,900,800 | 0.625 | 210,400 | 0.76 | 8.8 GB per card | 1.9 |
| 2 um, free surface with grains | 31,950,000 | 0.02 | 6,575,000 | 12.41 (estimate) | 1.25 TB in all | 945 |
| 2 um, conduction | 29,700,000 | 0.1 | 1,315,000 | 11.92 (estimate) | 1.10 TB in all | 181 |

![Figure 27](../../figures/lpbf/window_cost.png)

**Figure 27.** Left: speed-up of the 5 um free-surface deck on one, four and eight cards.
Right: days for the 12-layer box.

- **Eight cards give 9.0 times one card** (7.09, 1.73, 0.79 s per step): above ideal,
  because the single-card run is slowed by its own memory traffic. Four cards give 4.1,
  against 3.6 to 3.8 on four A100 cards in section 8.2. Two ranks reproduce the single
  rank exactly.
- **Memory is 37 to 40 kB per element** in float64, against 36 kB measured in
  section 8.2. The 2 um conduction deck ran out of memory at 142 GB per card on eight
  cards.
- **A window study at 10 um is cheap, a build at 5 um is a week, 2 um is out of reach.**
  The whole window (92 runs at 10 um) is 45 card-hours. Twelve layers at 5 um with a
  free surface are 9.7 days on eight cards; a dwell costs 1,600 to 8,000 steps per
  millisecond, so the dwells are milliseconds where a machine takes seconds.

#### 6.15.6 What the study changed in PINNACLE

Note A lists nine needs. PINNACLE (`master` at 4dfa958; developed on branch
`feat/multi-gpu-and-am-feature-update`) answers them as follows (decision records 0061 to 0064 there). The column "verified
here" is the PINNACLE test suite and small runs made for this report on the workstation
and the GPU host (run ledger, rows `lpbf-window-*`). The acceptance tests of note A
are run set H200-B, in section 6.16 (Table 38).

**Table 37.** Needs of note A and the change in PINNACLE.

| need (section of note A) | change | verified here |
|---|---|---|
| unmelted powder under a free surface is lost (4.8, high priority) | powder is laid as material when the surface rises; nothing is switched off under a phase field; the phase field is held in powder that never melted; packing fraction with a sink of the liquid when powder melts; metal balance in the step report (ADR 0061) | two powder layers at 20 um, packing 0.6, 200 W: the powder beside the tracks keeps the laid profile to 1e-12; the metal ends at 1.016 times the laid metal; the track sinks below the bed |
| nothing written until a run ends; no restart (4.7) | progress lines every N steps (log and file), checkpoints and restart, also per part of a decomposed run (ADR 0062) | a run of two powder layers with grains, stopped and restarted, ends as the uninterrupted run (fields to 1e-12) |
| keyhole patches become non-finite (4.9) | return to a state kept in memory with half the step when a field is non-finite or beyond a stated limit (ADR 0062). A step limit from the liquid speed and the recoil pressure is not implemented | an explicit step eight times its bound is halved three times and ends within 2 % of the stable run |
| grain statistics need a separate segmentation (4.6) | utility `grain_statistics`: grains by misorientation with cubic symmetry, intercepts, <100> share, Taylor factor; the same on a decomposed mesh (ADR 0063) | slabs and columns of known size; Taylor factors 2.449, 3.674, 3.07 (random); one part and two parts agree |
| pocket statistic per length of track (4.5) | `pore_tracers` reports pockets and pocket volume per scanned length, and the depth of each pocket | unit tests |
| absorption in a deep depression (4.1) | `beam_heat_source absorptivity_model = cavity` (experimental): effective absorptivity of a cone of the present depth (Gouffe's formula in the form commonly quoted, checked on its limits only), the reflected share spread over the walls | two NIST tracks on the GPU host (section 6.16.3). With all of the extra power where a vertical ray first lands the depression went through the 350 um plate |
| amount of lack of fusion (4.2) | the packing fraction of ADR 0061 makes the powder over a track thicker than the layer (to $t/f$ in a steady build); a spread of the packing per element. A stochastic bed and a powder-resolved option are not implemented | the example above |
| long dwells (4.3) | none in the solver. `process_state layer_reset_temperature` puts the block to a temperature at a new layer, which is the state after a dwell of seconds in a box of 0.6 mm; the patch decks take it as an option (conduction model) | a pair of patches with and without it (section 6.16.6) |
| memory and the 2 um scale (4.4) | none in the solver. `precision = float32` works on the process decks; `partition = rcb` cuts in three directions. No adaptive mesh | a free-surface track at 20 um: pool depth and width equal to 1e-5 between float32 and float64 |

The decks of run set H200-A were written from templates of this repository. PINNACLE now
writes them itself (ADR 0064): `pinnacle lpbf deck track`, `pinnacle lpbf deck patch`,
`pinnacle lpbf reduce` (pool depth and width, freezing conditions, the report scalars as
one table), `pinnacle lpbf gpus`, and `pinnacle run --set key=value --rank-devices ...`,
with the alloy 718 data of section 3.1 built in and an example folder
`examples/applications/lpbf_process_window`. The decks of section 6.16 were all written
that way. A study no longer needs this repository; this repository keeps the comparison
with measurements.

### 6.16 Acceptance runs of the PINNACLE update on eight H200 cards (run set H200-B, reported from note B)

Run set H200-B (table of section 6.15) tests the PINNACLE update of 2026-12-02 (decision
records 0061 to 0064) against the acceptance tests of note A: 56 decks on eight H200
cards, one deck per card.

- **Decks.** The twelve patches of `decks/lpbf/in718/window/` unchanged; the seven NIST
  tracks with a constant absorptivity and with the cavity model at three flat
  absorptivities (28 decks); twelve more free-surface patches; four conduction patches
  with the layer reset. All were written by `pinnacle lpbf deck`.
- **Not run here.** None of the 56 runs was made or repeated for this report. One pair of
  conduction patches was run here to answer a question note B leaves open
  (section 6.16.6).
- **Data.** The tables of note B are `data/lpbf/in718/window/acceptance_*.csv`
  (provenance `reported_table`), written by `scripts/lpbf_window_acceptance.py tables`.
  Its command `check` recomputes the numbers note B states in its text from those
  tables. Two of them differ and are marked below.
- **Published values.** The measured lack of fusion and density of the published builds
  and the NIST grain intercepts and porosity are quoted from note B in this section.
  Section 6.17 checks them: the NIST values are derived there from the records, and two
  of the four publications are confirmed.

**Table 38.** The nine needs of note A after the acceptance runs.

| need (section of note A) | test | result | verdict |
|---|---|---|---|
| powder kept under a free surface (4.8) | metal within 2 % of what was laid; unmelted share of the dense free-surface patch equal to the conduction patch | 1.002 to 1.019 in 23 patches; 0 and 0 at 200 W | pass |
| stability of keyhole patches (4.9) | the three keyhole patches finish | finished with 0, 1 and 1 recoveries; 56 of 56 decks ended normally | pass |
| progress and restart (4.7) | a run can be followed | a progress line every 1,000 steps in every run | pass; restart from a checkpoint was not used |
| grain statistics (4.6) | the report reproduces from the grain map | reproduced | works; the convention of the intercepts and the region were revised (section 6.16.5) |
| keyhole pores (4.5) | pocket porosity within a factor of 2 of 7.1, 5.2, 2.3 % | 0.0077, 0.0034, 0.0124 % | not testable: the pools reached the bottom of the mesh (section 6.16.4) |
| absorption in the depression (4.1) | seven NIST tracks within 10 % in depth without refitting | five of seven at the best setting, with the widths worse | not met (section 6.16.3) |
| amount of lack of fusion (4.2) | three published builds within a factor of 2 | 14 to 80 times too little as reported, less when only enclosed voids count | fail (section 6.16.2) |
| long dwells (4.3) | twelve layers with dwells of 1 s within twice the present cost | not attempted; the layer reset of the conduction model was run | open (section 6.16.6) |
| memory and the 2 um scale (4.4) | the reference box at 2.5 um under 200 GB per card | not run | open |

#### 6.16.1 Powder under a free surface: the metal is kept

**Figure 28.** Left: share of the metal kept in the eleven free-surface patches that were
run on both versions of PINNACLE (gray: mean phase field of the built region, run set
H200-A; blue: metal held over metal laid, run set H200-B). Right: lack of fusion at the three
published builds and at two other packings of the first, measured (as quoted by the
note), computed as reported, and computed counting only voids under consolidated metal.

![Metal kept and lack of fusion](../../figures/lpbf/acceptance_metal_and_lack_of_fusion.png)

- **All 23 free-surface patches keep their metal.** The ratio of the metal held to the
  metal laid is 1.002 with the powder laid dense and 1.009 to 1.019 at a packing of 0.6.
  The five patches that had lost their unmelted powder (mean phase field 0.20 to 0.52)
  are among them.
- **The ratio is above 1 at a packing below 1.** The liquid does not follow the sink of
  the compacting powder completely (weakly compressible flow), as on the small case of
  the PINNACLE verification (1.016 after two layers at 20 um).
- **Free surface and conduction agree at 200 W, 960 mm/s.** The unmelted share is 0 in
  the dense free-surface patch and 0 in the conduction patch. Both are zero, so this
  test does not compare an amount.

#### 6.16.2 Amount of lack of fusion: 14 to 80 times too little

**Table 39.** Unmelted share of the built region between the outer track axes, in
percent. Reported: the count of `defect_indicators` at the time of the runs. Enclosed:
unmelted elements with consolidated material above them in their column (counted in
note B from the process record). Factor: measured over computed.

| build | measured | conduction patch (run set H200-A) | free surface, packing 0.6: reported | enclosed | factor, reported | factor, enclosed |
|---|---|---|---|---|---|---|
| Watring 2020 BC1 (168 W, 1,475 mm/s, hatch 100 um, layer 30 um) | 6.62 | 0.741 | 0.083 | 0.056 | 80 | 118 |
| Liu 2023 S1 (210 W, 1,200 mm/s, 100 um, 40 um) | 3.46 | 0.319 | 0.187 | 0 | 19 | no void |
| Sharma 2024 #19 (180 W, 960 mm/s, 110 um, 40 um) | 3.0 | 0.114 | 0.207 | 0 | 14 | no void |
| Watring BC1, packing 0.5 | 6.62 | | 0.333 | 0.278 | 20 | 24 |
| Watring BC1, packing 0.7 | 6.62 | | 0 | 0 | no void | no void |
| reference point with hatch 170 um | none | 1.503 | 0.966 | 0.837 | | |
| reference point with hatch 150 um | none | 0.000 | 0.130 | 0.037 | | |

- **The acceptance test fails.** No build is within a factor of 2. Note B states
  "30 to 80 times" in its text and "30 to 100 times" in its summary; its table gives 80,
  19 and 14 for the reported count.
- **Most of what was reported is not lack of fusion.** At a packing of 0.6 the surface of
  a track sinks below the nominal top of the last layer. The elements between the two
  were laid by the recoater, were gas when the pool was under them, and so were never
  marked melted. They lie in the top row of the region, with peak temperatures of 2,500
  to 2,700 K. Counting only enclosed voids leaves 0.056 % at one build and nothing at
  the other two.
- **The free surface fuses more than the conduction model.** At Watring BC1 the enclosed
  share is 0.056 % with the free surface against 0.37 % in the conduction patch (0.74 %
  reported there): the flow closes gaps that a fixed powder layer leaves open.
- **The packing fraction is the most sensitive input found.** From 0.5 to 0.6 to 0.7 the
  enclosed share at Watring BC1 goes from 0.28 to 0.056 to 0 %. The value used, 0.6, is
  assumed; no packing was measured for these builds.
- **The gap is in the model, not in the count.** At a packing of 0.5 the amount is still
  24 times low. A powder bed of uniform packing per element has no large gaps between
  particles and no particles that are too large to melt; the model has no spatter and
  no denudation. These are the powder-scale effects note A asks for.
- **PINNACLE now reports the three counts** (`unmelted_fraction` of elements that hold
  material at the end, `enclosed_fraction`, `emptied_fraction`; section 6.16.8).

- **The enclosed counts were checked with the corrected count.** Up to PINNACLE 2962e03
  the column of an element in the enclosed count came from rounding the element
  centers, which paired some neighboring columns: cover above one column could mark
  unmelted powder of the next as enclosed (fixed in 1d1b385). The Watring deck, the only
  one of the three with an enclosed void, was run again with the corrected count
  (Radeon host, PINNACLE `master` at 0fcf179, section 6.17.4): the enclosed share is
  0.056 % again (2 elements of 3,600). The other two builds have no enclosed void, which
  the defect could not produce. The enclosed column of the table stands. The repeat
  leaves 2 elements unmelted where run set H200-B left 3 (0.056 against 0.083 %), a
  difference of one element between the two machines.

#### 6.16.3 Absorption in the depression: the cavity model on the seven NIST tracks (accuracy tier 4)

**Table 40.** Error of the pool depth / width in percent of the measurement (NIST
AMB2022-03, bare plate at 23.5 C), free surface, 10 um. Constant: absorptivity 0.65
everywhere on the surface (section 6.15.1). Cavity: the absorptivity rises with the
depth of the depression from the stated value of a flat surface (PINNACLE
`absorptivity_model = cavity`, experimental).

| track | P (W) | v (mm/s) | D4sigma (um) | measured depth / width (um) | constant 0.65 | cavity, flat 0.30 | cavity, flat 0.45 | cavity, flat 0.55 |
|---|---|---|---|---|---|---|---|---|
| 0 | 285 | 960 | 67 | 139.7 / 136.3 | $-10$ / $+8$ | $-23$ / $+3$ | $-2$ / $+12$ | $+8$ / $+15$ |
| 1.1 | 285 | 960 | 49 | 227.2 / 106.2 | $-26$ / $+19$ | $-34$ / $+20$ | $-16$ / $+22$ | 0 / $+22$ |
| 1.2 | 285 | 960 | 82 | 102.4 / 141.7 | $+8$ / $+11$ | $-21$ / $+1$ | $+11$ / $+16$ | $+25$ / $+23$ |
| 2.1 | 285 | 1200 | 67 | 109.7 / 112.9 | $-4$ / $+19$ | $-24$ / $+11$ | $+2$ / $+27$ | $+13$ / $+30$ |
| 2.2 | 285 | 800 | 67 | 176.5 / 156.1 | $-17$ / $-2$ | $-27$ / $-1$ | $-8$ / $+5$ | $+1$ / $+9$ |
| 3.1 | 325 | 960 | 67 | 166.1 / 134.3 | $-14$ / $+12$ | $-25$ / $+12$ | $-5$ / $+20$ | $+3$ / $+23$ |
| 3.2 | 245 | 960 | 67 | 116.9 / 129.4 | $-6$ / $+7$ | $-24$ / 0 | 0 / $+14$ | $+11$ / $+16$ |
| rms of ln, depth / width | | | | | 0.154 / 0.116 | 0.300 / 0.092 | 0.086 / 0.162 | 0.107 / 0.188 |
| depth within 10 % | | | | | 4 of 7 | 0 of 7 | 5 of 7 | 4 of 7 |

**Figure 29.** The errors of Table 40, tracks in the order of the measured depth.

![Seven tracks, four absorptivity settings](../../figures/lpbf/acceptance_tracks_absorptivity.png)

- **The acceptance test is not met.** The best depth is at a flat absorptivity of 0.45:
  five of seven tracks within 10 %, rms of ln 0.086 against 0.154 for the constant
  value. The widths are then 5 to 27 % too large (rms 0.162 against 0.116).
- **One number cannot serve all spots.** The deepest track (49 um spot) goes from $-26$ %
  to $-16$ % at 0.45 and to 0 at 0.55, where the shallow tracks are 8 to 25 % too deep.
- **Too much of the reflected power lands near the surface.** Every cavity setting widens
  every track. The model spreads the extra power over the beam radius; where the
  reflected light really lands needs the rays to be followed (section 6.18).
- **The two machines agree.** The two tracks run for this report on the GPU host at a
  flat 0.30 (track 1.1: $-33.6$ / $+20.1$ %; track 1.2: $-21.0$ / $+0.8$ %; run ledger
  `lpbf-window-cavity`) are the values of run set H200-B. The constant-absorptivity
  tracks of run set H200-B equal those of run set H200-A within 1.7 % in depth and 1.3 % in
  width, so the update did not change the track.
- **Defect found: the reduction.** `pinnacle lpbf reduce` measured the depth of a
  free-surface track from the top of the mesh unless the plate surface was given:
  176.1 um instead of 126.1 um on track 0 (50 um of gas). The values of Table 40 were
  reduced with the surface given. Fixed (section 6.16.8).
- **Default changed.** The deck writer's default for the cavity model was 0.30 (no track
  within 10 %); it is 0.45 now, with the width error stated beside it.

#### 6.16.4 Keyhole patches: the plate was too thin

**Table 41.** The patches whose pool reached or came near the bottom of the mesh. Ke: the
keyhole number of PINNACLE (absorptivity 0.7, liquidus properties). Clearance: height of
the deepest liquid above the bottom of the mesh. New plate: the plate the writer gives
the same point now.

| patch | P (W) | v (mm/s) | Ke | plate (um) | clearance (um) | gas pockets | measured porosity (%) | new plate (um) |
|---|---|---|---|---|---|---|---|---|
| keyhole C11 | 240 | 300 | 24.9 | 400 | 0 | 3, at 10 to 21 um above the bottom | 7.1 | 670 |
| keyhole C14 | 400 | 300 | 41.5 | 400 | 0 | 3, at 10 to 20 um | 5.2 | 1,050 |
| keyhole C19 | 400 | 520 | 31.6 | 400 | 0 | 3, at 10 to 17 um | 2.3 | 820 |
| 285 W at 600 mm/s | 285 | 600 | 20.9 | 200 | 0 | 0 | | 580 |
| 400 W at 960 mm/s | 400 | 960 | 23.2 | 200 | 10 | 0 | | 630 |
| 370 W at 960 mm/s | 370 | 960 | 21.5 | 200 | 20 | 0 | | 590 |
| 360 W at 960 mm/s | 360 | 960 | 20.9 | 200 | 30 | 0 | | 580 |
| 320 W at 850 mm/s | 320 | 850 | 19.7 | 200 | 40 | 0 | | 550 |
| 285 W at 960 mm/s, 60 um spot | 285 | 960 | 24.1 | 200 | 40 | 0 | | 530 |

**Figure 30.** Deepest liquid below the plate surface of the 23 patches against the
keyhole number, the plate of the decks that were run, and the plate the writer gives now
(for layers of 40 um and a 77 um beam).

![Pool and plate](../../figures/lpbf/acceptance_pool_and_plate.png)

- **The keyhole-porosity test could not be made.** In the three keyhole patches the melt
  reaches the bottom of the 400 um plate, where the temperature is fixed at 80 C and the
  velocity at zero. All nine gas pockets lie in the first two element rows above that
  boundary. They are made by the boundary, not by a collapsing depression. The pocket
  porosity (0.003 to 0.012 %) is therefore not compared with the measured 2.3 to 7.1 %.
- **Six of the 20 other patches come within 40 um of the bottom** of the 200 um plate,
  at keyhole numbers from 19.7. Their pool depths and solidification data near the
  bottom are affected to an unknown degree.
- **A patch pool is deeper than a track pool.** The single track at 240 W and 300 mm/s
  is 251 um deep (note A); the patch at the same point melts more than 400 um below
  the plate surface. Tracks side by side on warm layers heat each other. By how much
  the patch pool is deeper is not known, because the mesh cut it.
- **Stability.** With the recovery of PINNACLE ADR 0062 the three keyhole decks finish
  (0, 1 and 1 returns to a kept state). The cause of the non-finite fields of the first
  note is not known.
- **PINNACLE now sizes the plate of a patch** to 1.5 times the pool depth expected from
  the keyhole number plus the layers below the last, reports the clearance of the pool
  from the bottom, warns below three elements, and marks pockets next to the mesh
  boundary (section 6.16.8). The rule is about three times the reach of the pools that
  stayed clear (Figure 30); for the keyhole points it is an estimate that the next run
  has to confirm.
- **Decks of the repeat.** `decks/lpbf/in718/window_next/` holds the three keyhole
  patches and the 600 mm/s patch with the sized plate (302,400 to 439,200 elements; not
  run; about 18, 40, 28 and 8 h on one H200 card when scaled from the runs above).

#### 6.16.5 Solidification conditions and grains of the patches

**Table 42.** Ranges over the 19 free-surface patches whose pool stayed above the bottom
of the mesh, the four that did not, and the four conduction patches with the layer
reset. Medians over the frozen elements between the outer track axes. Intercepts of
15 degree grains of at least 212 um3; d is the geometric mean of the three directions.

| quantity | free surface, pool clear (19) | free surface, pool cut (4) | conduction with reset (4) |
|---|---|---|---|
| gradient at freezing G (K/m) | 5.9e5 to 3.9e6 | 1.3e5 to 9.9e5 | 1.3e6 to 3.0e6 |
| cooling rate at freezing (K/s) | 5.6e4 to 5.5e5 | 1.5e4 to 8.2e4 | 9.1e4 to 1.8e5 |
| \|cos\| of the freezing direction to the build direction | 0.74 to 0.92 | 0.30 to 0.71 | 0.84 to 0.90 |
| grain size d, complete runs (um) | 26 to 45 | 37 to 46 | 40 to 48 |
| intercept along the build direction, all runs / complete runs (um) | 25 to 57 / 19 to 39 | 40 to 45 / 21 to 31 | 38 to 69 / 29 to 39 |
| share of <100> along the build direction | 0 to 0.11 | 0 to 0.02 | 0.02 to 0.14 |
| Taylor factor along the build direction | 2.74 to 3.17 | 2.98 to 3.16 | 2.83 to 3.05 |
| share of the region without a grain | 0.08 to 0.35 | 0.15 to 0.39 | 0 |

**Figure 31.** Left: grain size (complete runs) against the cooling rate at freezing,
with the power law fitted to the 19 clear patches; dashed: geometric mean of the NIST
intercepts as quoted by note B. Middle: Taylor factor along the build direction against
the keyhole number. Right: intercept along the build direction with the two conventions.

![Grains of the patches](../../figures/lpbf/acceptance_grains.png)

- **Grain size follows the cooling rate.** A fit to the 19 clear patches gives
  d = 582 um (cooling rate in K/s)$^{-0.233}$ with a leave-one-out rms of ln of 0.043
  (`check`). Note B states 653 um and $-0.242$ over 17 patches and does not name the
  two it left out; the two fits differ by less than 3 % over the range of the data.
- **The sizes are those of the mesh, not of the alloy.** d is 26 to 45 um; the NIST
  3-D EBSD intercepts quoted by note B are 16.9, 19.6 and 18.4 um. A grain boundary is
  four elements (40 um) wide in these decks. The NIST answer sheet of the microstructure
  challenge (mds2-2692) has bins of 100 um, and a grain table derived from the leg-8 map
  (5 degree rule; `ambench-data/agent/derived`) has a median extent of 12 um. The
  intercepts were not recomputed from the NIST map with the 15 degree rule here, so the
  quoted values are those of note B. Section 6.17.1 derives them from the NIST map:
  12.8 um with the boundary criterion of the model, and the quoted values are those of
  connected sets. The trend with the cooling rate is the result; the size is not.
- **Taylor factor.** Along the build direction it rises with the keyhole number over the
  clear patches, M = 2.54 + 0.028 Ke with the Ke of PINNACLE (r = 0.95; note B writes
  the same line with its own Ke, which is 1.39 times larger). The four cut patches lie
  below the line. Values under 3.07 (random texture) at low Ke mean more grains with a
  cube axis near the build direction, but the <100> share within 15 degrees stays below
  0.11: three layers do not build a fiber texture.
- **Layer rotation** of 45, 67 or 90 degrees changes d by less than 10 % and M by less
  than 0.04 in three layers.
- **Two conventions of the intercept.** PINNACLE counted every run of a grain along a
  test line, also runs cut by the edge of the region or by gas. Counting only runs that
  end at another grain at both ends (the convention of an EBSD reduction) shortens the
  intercept along the build direction to between 0.53 and 1.03 times the first value. The
  region also held gas: the surface sinks below the nominal top of the last layer, and 8
  to 39 % of the region had no grain, against 0 in the conduction patches. PINNACLE
  reports both intercepts now and clips the region to the material (section 6.16.8).
- **The two models are not to be mixed in one grain law.** At equal cooling rate the
  conduction patches with reset give coarser grains than the free-surface patches (48
  against 41 um at the reference point).
- **Gas pores.** The tracers give 0.24 to 0.86 % gas porosity at a packing of 0.6 with
  1 % of the powder volume released as gas (assumed). Note B quotes 0.013 % from the
  NIST tomography at the reference point, where the patch gives 0.63 %: the assumed gas
  content is about 50 times too high if the porosity scales with it. The tomography
  reduced here gives 0.003 to 0.007 % (section 6.17.2).

#### 6.16.6 Layer reset: a pair run for this report

Note B compares conduction patches with the layer reset (the block is put to
the plate temperature, 353.15 K, when a new layer starts: the state after a dwell of
seconds) with other decks without it. It finds the cooling at freezing 2.3 times faster
with the reset already in layer 1, concludes that the reset is not the cause, and asks
for the same deck with and without the reset. That pair was run here: 200 W, 960 mm/s,
hatch 110 um, three layers of 40 um, rotation 90 degrees, conduction, no grains
(`decks/lpbf/in718/window_next/r_power200_noreset.i`, `r_power200_reset.i`; 172,800
elements, plate 360 um, 11 min each on the GPU host; run ledger
`lpbf-window-reset-pair`).

**Table 43.** Median cooling rate at the last freezing of the elements between the outer
track axes, per layer, and the share of those elements whose last freezing fell in the
scan of each layer (`data/lpbf/in718/window/reset_pair_layers.csv`, provenance
`computed`).

| elements of | without reset: cooling (K/s) | last frozen in the scan of layer 1 / 2 / 3 | with reset: cooling (K/s) | last frozen in the scan of layer 1 / 2 / 3 |
|---|---|---|---|---|
| layer 1 | 1.05e5 | 0 / 0.00 / 1.00 | 3.10e5 | 0.02 / 0.61 / 0.37 |
| layer 2 | 0.68e5 | 0 / 0 / 1.00 | 1.94e5 | 0 / 0.02 / 0.98 |
| layer 3 | 0.45e5 | 0 / 0 / 1.00 | 1.06e5 | 0 / 0 / 1.00 |
| layers 1 to 3 | 0.68e5 | | 1.81e5 | |
| plate, top 80 um | 2.57e5 | 0.31 / 0.36 / 0.33 | 4.17e5 | 0.73 / 0.27 / 0 |

- **The difference is the reset.** The two decks differ in that key only, and the reset
  raises the median cooling rate at freezing 2.7 times (1.81e5 against 0.68e5 K/s).
- **Why layer 1 is affected.** The record of an element is that of its last freezing. The
  pool is 100 to 150 um deep and a layer is 40 um, so the tracks of layers 2 and 3 melt
  layer 1 again: without the reset every element of layer 1 last froze during the scan
  of layer 3. "Cooling of layer 1" is the cooling under the tracks of the later layers,
  in a block that the reset has made cold or the scan has left warm. With the reset the
  pools are shallower, and 61 % of layer 1 last froze under layer 2.
- **The scan direction is not the cause.** A pair with the 200 um plate of the runs of
  note B and the first layer along x (run ledger, same row) gives 1.34, 0.87 and
  0.55e5 K/s per layer without the reset, the values note B reports for its deck with
  the first layer along y, and 3.11, 1.94 and 1.06e5 K/s with it, the values of its
  reset deck.
- **Without the reset the plate thickness enters.** The cooling rates without reset are
  22 to 28 % higher on the 200 um plate than on the 360 um plate (1.34 against 1.05e5 K/s
  in layer 1); with the reset they are equal to 0.3 %. The bottom of the plate is held at
  80 C and takes up the heat the scan leaves in the block: with dwells of 0.2 and 2.5 ms
  a patch on a thin plate cools faster than on a thick one. The cooling rates of the
  free-surface patches of Table 42 (200 um plate, dwells of 1 and 3 ms, no reset) carry
  this dependence to an unknown degree, and so does the grain-size law fitted to them.
- **What the pair does not answer.** Which state is that of a real build: a dwell of
  seconds between layers puts the block near the plate temperature, as the reset does,
  but the reset exists for the conduction model only. With a free surface a long dwell
  cannot be modeled yet.
- **New report quantities** (PINNACLE ADR 0065) on these two runs: the deepest liquid
  stays 290 um above the bottom of the mesh, so the pool goes 70 um into the 360 um
  plate; no unmelted and no enclosed element.

#### 6.16.7 Cost of the acceptance runs

**Table 44.** Wall times on one H200 card per deck (float64, cards shared with other
jobs), run set H200-B.

| decks | elements | wall time each | total |
|---|---|---|---|
| 28 free-surface tracks (seven NIST tracks, four absorptivity settings) | 84,000 to 123,480 | 279 to 604 s | 2.2 to 4.7 card-hours |
| 20 free-surface patches with grains and pores, plate 200 um | 122,400 to 133,200 | 2.2 to 7.4 h | 72.5 card-hours |
| 3 keyhole patches, plate 400 um | 205,200 | 12.1, 18.8, 16.2 h | 47.1 card-hours |
| 5 conduction patches | 115,200 | 8 to 17 min | about 1 card-hour |

- A patch that used the recovery runs with half the step from there on. The two patches
  with one recovery at the 200 um plate took 5.8 and 7.4 h against 2.2 to 4.5 h for the
  others.
- With the sized plate (section 6.16.4) a patch at the reference point has 230,400
  elements instead of 133,200; the time rises with the number of elements.

#### 6.16.8 What the acceptance runs changed in PINNACLE

Note B lists five defects and the change it asks for each. They are fixed in
PINNACLE (`master` at 4dfa958; decision record 0065), with unit
tests of each change. Run set H200-B was not repeated with the fixes.

**Table 45.** Defects found by the acceptance runs and the state of PINNACLE.

| defect (section of note B) | change | verified here |
|---|---|---|
| `pinnacle lpbf reduce` measured a free-surface track from the top of the mesh (6.1) | the process record holds the height of the plate surface and the reduction measures from it; a record without it that holds gas is refused with the request for `--surface`; columns `pool_surface`, `metal_ratio` | a field with a pool of known depth under 20 um of gas: 22 um with the recorded surface, an error without it; a track written, run and reduced from the command line |
| cavity default 0.30 (6.2) | default 0.45, stated with its width error; the model stays experimental | deck test |
| fixed 200 um plate of a patch (6.3) | plate sized to the pool; `defect_indicators` reports the clearance of the deepest liquid from the bottom of the mesh and warns below three elements; `pore_tracers` marks pockets within three elements of the bottom or a side and leaves them out of the pocket statistics | plates of 470 um at the reference point and 670 to 1,050 um at the keyhole points; a pool with liquid in the bottom row is flagged; pockets at the bottom, at a side and inside a block are told apart |
| unmelted count under a sinking surface (6.4) | `unmelted_fraction` counts elements that hold material at the end; `enclosed_fraction` counts unmelted elements under consolidated material; `emptied_fraction` those that were laid and are gas at the end | a layer with three unmelted elements, one covered, one turned to gas: 2/65, 1/65, 1/65 |
| intercepts and region of `grain_statistics` (6.5) | both intercepts in the report, `complete_runs` selects the one of the summary; grains below the smallest volume end their neighbors' runs; the region is clipped to the material; `unlabelled_fraction` | slabs of known thickness: only the slab between two others is a complete run; a speck ends a run without counting; gas above a surface is outside the region |

- **Not verified on the patches.** The test values note B gives for its own
  recounts (enclosed 0.056 / 0 / 0 %; intercepts 57.6 / 42.7 / 27.9 um at the reference
  point) need the outputs of its runs, which are not in this repository.
- **Two conduction patches run here after the change** report the new quantities
  (section 6.16.6): deepest liquid 290 um above the bottom of a 360 um plate, no
  enclosed void. The sized plate is about five times the reach of that pool: the rule
  is made for keyhole pools and is generous for conduction pools.

### 6.17 Reference values from the NIST data in the convention of the model, and the follow-up runs

Section 6.16 compares computed grain sizes, porosity and lack of fusion with measured
values that note B quotes. This section replaces the quoted values by values
derived here from the NIST records (grain statistics, porosity), checks the published
builds against their articles, and reports the follow-up runs made for this report on
the GPU host.

#### 6.17.1 Grain statistics of the NIST 3-D EBSD volume (accuracy tier 4 for the comparison)

The serial-section EBSD volume of leg 9 of build B8 (NIST record mds2-2767, step 9 of
the NIST reconstruction, voxels of 2 x 2 x 2.12 um in build coordinates) was reduced
with the functions PINNACLE uses for a computed grain field
(`scripts/lpbf_ebsd3d_grains.py`; `data/lpbf/in718/k5_ebsd3d_grain_statistics.csv`,
provenance `derived`). The built material above the plate is 0.25 mm3.

- **Boundary.** A pair of neighboring voxels with a misorientation of 15 degrees or more
  (cubic symmetry). A run along a test line is the stretch between two boundaries. In
  the model every grain has one orientation, so a run of one grain there is the same
  thing.
- **Complete runs** only (a boundary at both ends), and connected sets below 212 um3 end
  runs without giving one, as in `grain_statistics complete_runs`.
- **Texture** voxel by voxel: share within 15 degrees of <100> along the build direction,
  and the full-constraint Taylor factor for tension along it.
- **Sampling.** The same reduction on every fifth voxel (10 x 10 x 10.6 um) shows what
  the measured structure looks like at the element size of the patches.

**Table 46.** 15 degree grains of the NIST volume against the patch of the reference
point (285 W, 960 mm/s, 10 um elements; run set H200-B, complete runs) and the values the
note B quotes for the measurement.

| quantity | NIST volume at 2 um | NIST volume, every fifth voxel (10 um) | model, reference point | all 19 clear patches | quoted by note B |
|---|---|---|---|---|---|
| intercept along X (um) | 11.8 | 18.6 | 58 | 28 to 58 | 16.9 |
| intercept along Y (um) | 13.8 | 20.4 | 43 | 30 to 55 | 19.6 |
| intercept along the build direction (um) | 13.0 | 22.1 | 28 | 19 to 39 | 18.4 |
| geometric mean d (um) | 12.8 | 20.3 | 40.9 | 26 to 45 | 18.3 |
| share of <100> along the build direction | 0.095 | 0.096 | 0.003 | 0 to 0.11 | |
| Taylor factor along the build direction | 3.05 | 3.05 | 3.03 | 2.74 to 3.17 | 3.034 |
| intercepts with connected sets as grains, X / Y / build direction (um) | 17.4 / 20.2 / 18.6 | 20.3 / 22.1 / 24.2 | | | |

- **The quoted intercepts are those of connected sets.** Sets of voxels linked by steps
  below 15 degrees give 17.4, 20.2 and 18.6 um, within 3 % of the quoted 16.9, 19.6 and
  18.4 um. In a measured map such sets chain through orientation gradients: one set
  holds 65 % of the built volume. Its inner boundaries of 15 degrees and more do not end
  a run, so these intercepts are too long. With boundaries counted where they are
  crossed the intercepts are 11.8, 13.8 and 13.0 um.
- **The model at 10 um is two to three times too coarse.** d is 40.9 um at the reference
  point against 12.8 um in the map, a factor of 3.2. Half of that is resolution: the
  measured structure sampled at 10 um gives 20.3 um, so the comparison at equal sampling
  is a factor of 2.0 (1.3 to 2.2 over the 19 patches).
- **The shape differs.** The measured grains are equiaxed in these three directions
  (11.8, 13.8, 13.0 um). The computed grains at the reference point are twice as long in
  the layer plane as along the build direction (58 and 43 against 28 um).
- **The cooling rate does not explain the size.** The power law of section 6.16.5 would
  need a cooling rate of about 2e6 K/s to give 20 um, 15 times that of the reference
  patch. The size of the computed grains is set by inputs that are assumed: the density
  of nucleation sites (one per (30 um)3), the size of the plate grains (30 um) and the
  boundary width of four elements. None was varied.
- **Texture agrees and does not discriminate.** The map is close to random (share 0.095
  against 0.10 for random orientations, Taylor factor 3.05 against 3.07), and so is the
  reference patch in its Taylor factor (3.03). The <100> share of the patch (0.003) is
  below random.
- **Limits of this reduction.** The map was cleaned by NIST (bad points filled, sets below
  seven voxels removed); a boundary criterion on single voxel pairs is sensitive to what
  is left of the indexing noise, which would shorten the intercepts. The volume is one
  leg of one build. Runs are not corrected for the edge of the volume beyond leaving out
  the cut ones.

#### 6.17.2 Porosity of the NIST leg from its tomography

The X-ray tomography of the same leg (mds2-2767, step 2 of the NIST reconstruction, cubic
voxels of 2.0025 um) was reduced by `scripts/lpbf_xrct_porosity.py`
(`data/lpbf/in718/k5_xrct_porosity.csv`, `k5_xrct_pores.csv`, provenance `derived`).
Metal is every voxel brighter than a threshold between the mount (gray value about
15,000) and the metal (35,000 to 54,000); the sample is the metal with its holes filled;
a pore is a connected set of sample voxels that are not metal.

**Table 47.** Enclosed voids of the built material (0.76 mm3 above the plate) and of the
plate below (0.85 mm3). Pores of at least eight voxels (equivalent diameter 5 um).

| threshold (gray value) | built: pores | built: porosity (%) | built: largest pore (um) | plate: pores | plate: porosity (%) |
|---|---|---|---|---|---|
| 25,000 | 268 | 0.0048 | 13 | 9 | 0.0002 |
| 30,000 (valley of the histogram) | 31 | 0.0027 | 20 | 7 | 0.0004 |
| 35,000 | 67 | 0.0074 | 24 | 2,307 | 0.037 |

**Figure 32.** Left: mean linear intercepts of Table 46. Right: porosity of the built
material from the tomography at the three thresholds, and gas porosity of the patch of
the reference point with 1 % of the powder volume released as gas (assumed input).

![NIST reference values against the model](../../figures/lpbf/reference_grains_porosity.png)

- **Porosity of the built material: 0.003 to 0.007 %**, in pores of 5 to 24 um. The
  note B quotes 0.013 %; the value here is two to five times lower and depends on
  the threshold by a factor of 3. At 35,000 the count in the plate is noise of the
  darker plate (2,307 sets), so the two lower thresholds are the usable ones.
- **The built material has 7 to 30 times the porosity of the wrought plate** at the
  two usable thresholds, in pores of the size of powder gas pores. There is no void of
  the size of a lack-of-fusion gap (the largest is 24 um) in this leg.
- **The assumed gas content of the powder is 85 to 230 times too high.** The
  tracers do not interact and their number is proportional to `powder_gas_fraction`, so
  the gas porosity is proportional to it. The patch gives 0.63 % at 1 %; 0.003 to 0.007 %
  corresponds to a released gas volume of 0.004 to 0.012 % of the powder volume. This is
  a calibration of the input on one number, not a prediction; no patch was rerun with
  it.
- **Limits.** Pores below about 5 um are not resolved. One leg, one threshold method;
  NIST's own porosity analysis of this record was not found in the files held here.

#### 6.17.3 The published builds and the powder inputs against their sources

The measured values of section 6.16 were taken from note B. They were checked
against the publications by a literature search made for this report (full texts where
they are open; the reading level of every entry is in `bib/citation_keys.md`).

**Table 48.** Published builds of alloy 718 used as lack-of-fusion and keyhole references.

| point of note B | source | what the source gives | state |
|---|---|---|---|
| Watring BC1: 168 W, 1,475 mm/s, hatch 100 um, layer 30 um, lack of fusion 6.62 % | (watring 2020 energy), Tables 1 and 2 | build condition 1 with these parameters; lack-of-fusion porosity 6.62 %, gas porosity 0.29 %, relative density 93.09 %, from X-ray tomography at 1 um voxels of a gauge-section volume. Lack-of-fusion pores are those with an aspect ratio of at most 0.5 | confirmed |
| Liu S1: 210 W, 1,200 mm/s, hatch 100 um, layer 40 um, 3.46 % | (liu 2023 parameters), Table 2 and section 3.1 | sample S1 with these parameters; porosity 3.46 % as an area fraction of optical micrographs. The article gives no density; 96.54 % is 100 minus the porosity | confirmed |
| Sharma #19: 180 W, 960 mm/s, hatch 110 um, layer 40 um, 3.0 % | (sharma 2024 smallscale) is the likely work; closed access | not read. A search summary gives its power range as 300 to 400 W, which would exclude 180 W | not verified, attribution doubtful |
| keyhole builds: 240 W / 300 mm/s 92.9 %, 400 W / 300 mm/s 94.8 %, 400 W / 520 mm/s 97.7 % | (reddy 2024 parameters) is the likely work; closed access | not read | not verified |

- **Two of the three lack-of-fusion references stand; the third and the keyhole
  references do not until the two closed articles are read.** The comparisons of sections
  6.16.2 and 6.16.4 with the Sharma and Reddy values are comparisons with unverified
  numbers.
- **The three measures are not the same quantity.** Watring: volume fraction of flat
  pores in a tomogram at 1 um. Liu: area fraction on a section. The computed number is
  the volume of unmelted 10 um elements. A tomogram at 1 um counts gaps between
  particles that the model cannot hold.
- **Packing fraction.** Measured values for alloy 718 powder are 61.2 to 62.4 % for a bed
  trapped in printed capsules (habiba 2023 spreading) and 52 % (apparent) to 59 % (tap)
  from powder densities of 4.28 and 4.83 g/cm3 (gruber 2021 powder). The value used,
  0.6, lies in this range; a single spread layer is expected at its lower end. Section
  6.16.2 has 0.5, 0.6 and 0.7 at the Watring point: within the measured range the
  enclosed lack of fusion is 0.06 to 0.28 % against 6.62 %. The packing fraction alone
  does not close the gap.
- **Gas in the powder.** A tomography study of powder particles gives an internal
  porosity of about 0.11 % by volume for an alloy 718 powder (wang 2021 powderct;
  abstract only, the powder is not characterized there). The 1 % used in the patches is
  nine times that. With 0.11 % the patch of the reference point would give about 0.07 %
  gas porosity, still 10 to 25 times the tomography of the NIST leg (section 6.17.2).
  Either the tracers are trapped too often (87 % were lost at the surface in the run of
  section 6.14, the rest stayed), or part of the gas ends in pores below the 5 um the
  tomography resolves. The two cannot be told apart with the data held here.

#### 6.17.4 Follow-up runs on the GPU host

Three free-surface patches were made for this report on the GPU host (one Radeon card,
float64, about 1.1 s per step at 122,400 elements; run ledger `lpbf-followup-*`).

**Uneven powder bed at the Watring point.** The deck of condition 1 of
(watring 2020 energy) (`decks/lpbf/in718/window/f_watring_bc1.i`: 168 W, 1,475 mm/s,
hatch 100 um, layer 30 um, packing 0.6) was run with `packing_spread = 0.1`: the packing
of every powder element is drawn around 0.6 with a standard deviation of 0.1, without
correlation between neighboring 10 um elements (ASSUMED; no measured value of the spread
was found). The same deck was run with the even bed on the same machine. Both are of
PINNACLE `master` at 0fcf179, with the corrected count of enclosed voids (section
6.16.2), and each ended by itself when all was solid, after 8.3 h (run ledger
`lpbf-followup-bc1-even-master`, `lpbf-followup-bc1-spread-master`).

| quantity | even bed (Radeon host, 0fcf179) | spread 0.1 (Radeon host, 0fcf179) | measured |
|---|---|---|---|
| unmelted share of the built volume (%) | 0.056 | 0.028 | |
| of it enclosed (%) | 0.056 | 0.028 | 6.62 |
| unmelted elements of 3,600 | 2 (both enclosed) | 1 (enclosed) | |
| metal ratio | 1.012 | 1.012 | |
| clearance of the deepest pool from the mesh bottom (um) | 160 | 160 | |
| gas porosity with 1 % gas in the powder (%) | 0.78 | 0.72 | 0.29 |

- **An uneven bed of this kind does not raise the lack of fusion.** One enclosed element
  against two: the two runs cannot be told apart at counts of one and two elements, and
  both are more than 100 times below the measured 6.62 %.
- **The reason is the scale of the unevenness.** A spread without correlation over 10 um
  averages out over the pool (140 um wide, 72 um deep). The measured gaps come from
  missing powder over several particle diameters and from spatter, which this input
  does not describe. A correlated spread or a bed from a spreading simulation was not
  tried.
- **The two columns differ only in the spread.** Same machine, same source, same deck.
  The spread run repeats the one made at 2962e03 with the earlier count, which gave the
  same numbers in every row of the table. The even bed of run set H200-B gave 3 unmelted
  elements (2 enclosed) and a gas porosity of 0.78 %.

**Reference point on the plate sized to the pool** (`decks/lpbf/in718/window_next/f_amb_deep.i`,
285 W, 960 mm/s, hatch 110 um, layer 40 um, plate 470 um, 230,400 elements). The
conduction pair of section 6.16.6 cools 1.3 times faster on a 200 um plate than on a
360 um plate when the layers are not reset. This run asks whether the free-surface patch
of the reference point, run on a 200 um plate in run set H200-B, has the same
dependence. It ended by itself when all was solid, after 35,000 steps and 20.7 h.

| quantity | plate 200 um (run set H200-B) | plate 470 um (Radeon host, 2962e03) |
|---|---|---|
| cooling rate at freezing, median (K/s) | 1.18e5 | 1.07e5 |
| temperature gradient at freezing, median (K/m) | 1.39e6 | 2.15e6 |
| front speed, median (m/s) | 0.085 | 0.068 |
| complete intercepts X / Y / build direction (um) | 58 / 43 / 28 | 52 / 44 / 26 |
| geometric mean d (um) | 40.9 | 39.2 |
| Taylor factor along the build direction | 3.03 | 3.00 |
| unmelted share (%) | 0 | 0 |
| metal ratio | 1.011 | 1.006 |
| gas porosity with 1 % gas in the powder (%) | 0.63 | 1.08 |
| clearance of the deepest pool from the mesh bottom (um) | not reported | 350 |

- **Cooling rate and grain size of the free-surface patch do not depend on the plate
  thickness beyond 200 um.** The median cooling rate is 9 % lower and d is 4 % smaller
  on the thick plate. The comparison of the computed grains with the NIST volume
  (section 6.17.1, a factor of 2.0 at equal sampling) is therefore not an effect of the
  thin plate.
- **The gradient and the front speed do change** (+55 % and -20 %), with their product
  nearly unchanged. The medians are over the last freezing of every element; which
  elements freeze last differs between the two plates. This was not examined further.
- **By layer** the median cooling rate of this run is 1.22e5, 0.76e5 and 0.68e5 K/s for
  the first, second and third 40 um above the plate.
- **Gas porosity differs by a factor of 1.7** between the two runs at the same input.
  It rests on a few tens of trapped tracers in the measured region; the scatter of this
  number between seeds was not measured.
- The deepest pool reaches 120 um below the plate surface, so the 200 um plate left it a
  clearance of about 80 um (eight elements).
- The thin-plate run is of run set H200-B (another machine and PINNACLE state); see the remark
  above.

### 6.18 The beam followed as rays over the free surface (PINNACLE ADR 0066)

Sections 6.15 and 6.16 give the beam to the place where a vertical ray first meets the
surface, with one absorptivity (0.65, fitted), or raise that number with the depth of
the depression by a formula (`absorptivity_model = cavity`). This section tests the
third model of PINNACLE, `absorptivity_model = rays`: the beam is cut into 2,000 rays of
equal power, each ray is marched to the surface (phase field 0.5), loses there the share
Fresnel's formulas give for its angle of incidence (one-parameter form for a strongly
absorbing medium, set by the absorptivity of the flat surface at normal incidence; the
form is the one in common use in keyhole models, (cho 2006 fresnel), METADATA ONLY: not
checked against that article), is reflected like a mirror and followed for up to eight
reflections. The absorbed share of the beam is then an outcome of the run. All runs of
this section: Radeon host, float64, PINNACLE working tree committed as c311d7d (run
ledger `lpbf-rays-*`).

#### 6.18.1 Verification of the trace on fixed surfaces (accuracy tier 2)

`scripts/lpbf_rays_verification.py` calls the trace of PINNACLE on surfaces drawn as a
phase field, without a solve.

**Table 50.** A sheet of light into a V groove 100 um wide, absorbed share 0.4 at every
hit. A groove with the full angle 180/n degrees returns every ray after n hits, so the
exact absorbed share is $1-0.6^{n}$. Entries: computed share (error in percent).

| full angle | hits | exact | 10 elements across | 20 | 40 | 80 |
|---|---|---|---|---|---|---|
| 90 | 2 | 0.6400 | 0.6112 ($-4.5$) | 0.6268 ($-2.1$) | 0.6334 ($-1.0$) | 0.6370 ($-0.5$) |
| 60 | 3 | 0.7840 | 0.6966 ($-11.1$) | 0.7375 ($-5.9$) | 0.7579 ($-3.3$) | 0.7653 ($-2.4$) |
| 45 | 4 | 0.8704 | 0.7585 ($-12.9$) | 0.7894 ($-9.3$) | 0.8138 ($-6.5$) | 0.8235 ($-5.4$) |

**Table 51.** A Gaussian beam (1/e^2 radius 35 um) over a conical depression of the same
radius, flat absorptivity 0.3, 5 um elements. No exact value; the last column is the
formula of the cavity model (a cone with diffusely reflecting walls).

| depth / radius | rays, 0.3 at every hit | rays, Fresnel | hits per ray | cavity formula |
|---|---|---|---|---|
| 0 | 0.300 | 0.300 | 1.00 | 0.300 |
| 0.25 | 0.300 | 0.300 | 1.00 | 0.319 |
| 0.5 | 0.300 | 0.301 | 1.00 | 0.367 |
| 0.75 | 0.363 | 0.381 | 1.30 | 0.424 |
| 1 | 0.465 | 0.477 | 1.79 | 0.478 |
| 1.5 | 0.477 | 0.490 | 1.84 | 0.565 |
| 2 | 0.592 | 0.619 | 2.62 | 0.625 |
| 3 | 0.678 | 0.711 | 3.42 | 0.704 |
| 4 | 0.739 | 0.773 | 4.21 | 0.753 |

**Figure 33.** Left: error of Table 50 against the number of elements across the groove.
Right: Table 51.

![Verification of the ray trace](../../figures/lpbf/rays_verification.png)

- **The trace converges to the exact share from below**, with first order in the element
  size for the 90 degree groove. A groove drawn with a phase field has a rounded bottom
  and rounded edges, where rays leave after fewer hits. The narrower the groove, the
  slower: 5.4 % remain at 80 elements across a 45 degree groove.
- **Power is conserved to round-off**: absorbed + escaped + cut off = sent within
  $6\times10^{-16}$ in every case of both tables.
- **A flat surface and a single vertical hit give the constant model**: the tests of
  PINNACLE compare the temperature field of a track (within 4 % of the temperature
  range; the rays give an element one density, the constant model evaluates the beam at
  the quadrature points).
- **A mirror cone gains nothing until it is about as deep as half its radius.** Light
  reflected from a shallow wall leaves the depression. The cavity formula (diffuse walls)
  gains from the first micrometer. Above a depth of two radii the two agree within 4 %.
- **At the resolution of the process runs** (10 um, six to eight elements across the
  beam) the error of the trace itself is of the size of the first column of Table 50: 5
  to 13 % of the absorbed share, too low.

#### 6.18.2 Two NIST tracks at three flat absorptivities (accuracy tier 4)

One case first: tracks 0 and 1.2 of the seven AM Bench 2022 tracks of Table 40 (285 W,
960 mm/s, D4sigma 67 and 82 um; bare plate at 23.5 C, free surface, 10 um, 84,000
elements, 500 um track; `scripts/lpbf_k1_absorptivity.py`). The constant model at 0.65
was rerun as the control of the machine.

**Table 52.** Computed pool against the cross sections of NIST. Absorbed share, hits per
ray and depression: mean while the beam is over the middle 60 % of the track.

| setting | track | depth (um), error | width (um), error | absorbed share | hits per ray | depression (um) | wall (s) |
|---|---|---|---|---|---|---|---|
| measured | 0 | 139.7 | 136.3 | | | | |
| constant 0.65 | 0 | 126.1, $-10$ % | 147.3, $+8$ % | 0.65 (input) | | 74 | 817 |
| rays, flat 0.30 | 0 | 58.4, $-58$ % | 128.6, $-6$ % | 0.35 | 1.16 | 20 | 868 |
| rays, flat 0.45 | 0 | 87.2, $-38$ % | 167.2, $+23$ % | 0.64 | 1.76 | 50 | 905 |
| rays, flat 0.55 | 0 | 101.8, $-27$ % | 184.3, $+35$ % | 0.78 | 2.18 | 65 | 929 |
| measured | 1.2 | 102.4 | 141.7 | | | | |
| constant 0.65 | 1.2 | 110.3, $+8$ % | 156.8, $+11$ % | 0.65 (input) | | 69 | 816 |
| rays, flat 0.30 | 1.2 | 53.8, $-48$ % | 120.3, $-15$ % | 0.30 | 1.00 | 20 | 838 |
| rays, flat 0.45 | 1.2 | 75.5, $-26$ % | 165.3, $+17$ % | 0.56 | 1.44 | 38 | 899 |
| rays, flat 0.55 | 1.2 | 89.6, $-13$ % | 181.5, $+28$ % | 0.70 | 1.65 | 50 | 904 |

- **The model does not reproduce the tracks at any flat absorptivity.** No setting brings
  a depth within 10 %. Rms of ln over the two tracks, depth / width: constant 0.090 /
  0.091; rays 0.767 / 0.123 (flat 0.30), 0.397 / 0.181 (0.45), 0.243 / 0.276 (0.55). The
  cavity formula of section 6.16.3 at a flat 0.45 gave $-2$ / $+12$ % and $+11$ / $+16$ %
  on the same two tracks (run set H200-B).
- **With the absorptivity of a flat liquid surface the run stays in conduction.** At a
  flat 0.30 the depression is 20 um deep under a beam of 33 to 41 um radius, a ratio at
  which a mirror surface returns nothing to itself (Table 51). The beam is absorbed
  once, the pool is half as deep as measured.
- **With a raised flat value the absorbed share is that of the constant model, in the
  wrong place.** At a flat 0.45 track 0 absorbs 0.64 of the beam (constant model: 0.65)
  and is 31 % shallower and 14 % wider than the constant run. The second and later hits
  land on the upper walls and the rim of a depression that is 50 um deep, not at its
  bottom.
- **The reading:** the absorbed share and its place are as good as the depression the
  flow model computes, and a depression of two to seven elements under a beam six to
  eight elements wide is not resolved. Which part is resolution and which is the model
  (recoil pressure, no vapor, mirror walls without roughness) is not separated by these
  runs.
- **The seven tracks were not run.** Two tracks at three settings answer the question the
  seven would; the acceptance criterion of section 6.16.3 (depth within 10 % on the seven
  tracks) is not met by the rays model.
- **The two machines agree.** Track 0 with the constant model: 126.1 um deep and 147.3 um
  wide here, $-10$ % / $+8$ % in run set H200-B (Table 40). Track 1.2: $+8$ / $+11$ % in
  both.
- **Cost of the trace.** 838 to 929 s against 817 s: 3 to 14 % of the run, growing with
  the number of reflections. The trace runs on the host processor once per step.

#### 6.18.3 The absorbed share against the measured laser coupling (accuracy tier 4)

NIST measured the share of the beam that is not reflected, with an integrating
hemisphere at 100 kHz, on single tracks on bare alloy 718 at seven conditions (deisenroth
2025 coupling). `scripts/lpbf_k1_coupling_targets.py` reduces the record to one number
per condition: the mean from 2 ms after the start to 1 ms before the end, over three
tracks (`data/lpbf/in718/k1_laser_coupling.csv`, provenance `derived`; the three tracks
of a condition differ by at most 0.0044). The record gives beam diameters of 76, 110 and
131 um for the conditions whose cross-section record gives 49, 67 and 82 um; the ratio
is 1.55 to 1.64 throughout. Whether the two records describe the same beams with two
definitions of the diameter was not resolved. The runs of this section use the diameters
of the coupling record as D4sigma. Flat absorptivity 0.32: the value of the source for
liquid alloy 718 below the keyhole threshold (deisenroth 2026 reflections) (AUTHOR
MANUSCRIPT), close to 0.31 for liquid nickel at 1,064 nm (krishnan 1990 liquid).

**Table 53.** Rays with a flat absorptivity of 0.32 at the seven conditions of the
coupling record (10 um, 84,000 elements).

| condition | P (W) | v (mm/s) | diameter (um) | measured coupling | computed absorbed share | hits per ray | deepest depression (um) | pool depth / width (um) |
|---|---|---|---|---|---|---|---|---|
| 0 | 285 | 960 | 110 | 0.635 | 0.320 | 1.00 | 20 | 51.8 / 129.9 |
| 1.1 | 285 | 960 | 76 | 0.730 | 0.326 | 1.01 | 20 | 57.8 / 122.7 |
| 1.2 | 285 | 960 | 131 | 0.549 | 0.320 | 1.00 | 20 | 48.8 / 140.9 |
| 2.1 | 285 | 1,200 | 110 | 0.617 | 0.320 | 1.00 | 20 | 45.0 / 121.2 |
| 2.2 | 285 | 800 | 110 | 0.646 | 0.320 | 1.00 | 20 | 56.2 / 144.8 |
| 3.1 | 325 | 960 | 110 | 0.666 | 0.320 | 1.00 | 20 | 55.5 / 141.7 |
| 3.2 | 245 | 960 | 110 | 0.598 | 0.320 | 1.00 | 10 | 46.4 / 124.3 |

**Figure 34.** Left and middle: errors of Table 52. Right: Table 53 and the 5 um run of
section 6.18.4.

![Rays on the NIST tracks and the coupling record](../../figures/lpbf/k1_absorptivity.png)

- **The measured coupling is not reproduced.** The computed share is the flat value at
  all seven conditions: every ray is absorbed once. The measurement is 1.7 to 2.3 times
  higher and orders the conditions (smaller beam, lower speed and higher power couple
  better); the model has no such order.
- **The measured values lie in the range the trace gives for a depression of one to
  three beam radii** (Table 51: 0.48 to 0.71). The computed depression is 10 to 20 um
  under beams of 38 to 66 um radius.
- **The model has two states and starts in the shallow one.** A depression too shallow
  to return light absorbs the flat share, which keeps it shallow. Whether a run that
  starts from a deep depression stays deep at a flat 0.32 was not tried.

#### 6.18.4 One condition at 5 um (accuracy tier 4)

Condition 1.1 of Table 53 (285 W, 960 mm/s, 76 um, the highest measured coupling) was
repeated at 5 um elements (672,000 elements, 16,749 s on the Radeon host).

| quantity | 10 um | 5 um | measured |
|---|---|---|---|
| absorbed share of the beam | 0.326 | 0.439 | 0.730 |
| of it at the first hit | 0.322 | 0.325 | |
| hits per ray | 1.01 | 1.46 | |
| depression while the beam is on (um) | 20 | 33 (deepest 35) | |
| pool depth / width (um) | 57.8 / 122.7 | 63.0 / 151.1 | |
| wall (s) | 850 | 16,749 | |

- **The result depends on the mesh.** At 5 um the depression is 1.7 times deeper, almost
  half of the rays hit twice, and the absorbed share rises from 0.33 to 0.44. The share
  is steady from 0.4 ms on (0.433 to 0.442).
- **It is still 0.29 below the measurement**, and the result at 10 um is not a converged
  one; whether 2.5 um closes the gap was not run (about 16 times the cost of this run).
- **The extra power widens the pool more than it deepens it** (+23 % in width, +9 % in
  depth), as with the raised flat values of Table 52.
- No cross section was measured at this beam diameter under the name of the coupling
  record (section 6.18.3), so the pool size has no reference here.

## 7. 316L single track: process stress with crystal plasticity

The case of (grilli 2022 elimination) with the substitute inputs of section 3.2, on the
paper's coarse mesh (8 um, 25 x 20 x 14 elements, 56,000 quadrature points). The paper's
fine mesh (4 um) is shipped as a deck and was not run (section 8.3); the full run that
decision D8 prefers is therefore still owed.

**Thermal deck** (conduction, 5,334 explicit steps to 8 ms, 138 s): the melted zone is
112 um wide and 70 um deep over the whole length; the peak temperature is 6,389 K (not a
result, section 6.2); every point of the volume reaches at least 800 K; at 8 ms the volume
is back at 300 to 304 K. 178 temperature frames at 45 us are handed to the mechanics deck.

**Mechanics deck**, two stages as in the paper: (1) scan and cooling to 8.01 ms with no
normal displacement on the four sides and the bottom; (2) relaxation with the walls
$x = 200$ um and $y = 160$ um removed. 200 load steps of 45 us, 460 Newton iterations, no
cutback, no unconverged step, 5,540 s (the host was shared).

![Figure 35](../../figures/lpbf/ss316l_stress_h8.png)

**Figure 35.** 316L track, 8 um mesh, after the relaxation stage. Left: $\sigma_{xx}$ and
von Mises stress in the section across the track at mid-length (line: boundary of the
melted zone). Top middle: $\sigma_{xx}$ in the top layer of elements. Bottom middle: mean
of $\sigma_{xx}$ and $\sigma_{yy}$ over every layer of elements against the height (the
quantity of the paper's Figure 15d). Right: mean stress of the volume and temperature
range in time; the walls are removed at 8.01 ms.

**Table 49.** Residual stress after relaxation against the published simulation. The
paper's values are read from its Figure 15 (color scales and curve) by eye.

| quantity | this work | (grilli 2022 elimination) |
|---|---|---|
| layer mean at the bottom, $\sigma_{xx}$ / $\sigma_{yy}$ (MPa) | $-461$ / $-516$ | about $-420$ / $-400$ |
| height where the layer mean changes sign (um) | 45 / 44 | about 30 / 22 |
| largest tensile layer mean (MPa), at height (um) | $+296$ at 73 / $+479$ at 66 | about $+130$ at 65 / $+95$ at 40 to 60 |
| layer mean at the top surface (MPa) | $+221$ / $-23$ | about 0 / 0 |
| mean over the top 50 um (MPa) | $+263$ / $+296$ | not printed (compared with experiments in its Figure 17) |
| range of the local $\sigma_{xx}$ (MPa) | $-1{,}338$ to $+2{,}570$ (element means) | about $-900$ to $+1{,}300$ (color scale) |
| $\sigma_{zz}$ at the top surface | mean of the volume 0.7 MPa | close to zero |
| equivalent plastic strain | mean 0.016, maximum 0.050 | components of $\mathbf F_p - \mathbf I$ up to about 0.02 to 0.03 (its Figures 12, 13) |

- **Pattern.** Tension in and around the melted zone, compression in the substrate
  below it, a stress-free top surface in $z$, grain-to-grain variation of several hundred
  MPa: the same pattern as the published result; the compression at the bottom is 10 to
  30 % larger.
- **Magnitude.** The tensile layer means are 2 to 5 times the published ones, the change
  of sign lies 15 to 22 um higher, and the top layers stay in tension along the scan
  direction where the paper returns to zero. The melted zone here (70 um deep, the whole
  length, from an assumed beam on a conduction model) is not the paper's pool, the whole
  volume was heated to 800 K or more, and the grains and orientations are substitutes;
  the comparison cannot separate these from the hardening substitute. It is a tier 3,
  qualitative comparison, as planned.
- **The relaxation stage is elastic here.** The 22 steps after the release converge in one
  iteration each and change neither the stress nor the plastic strain; its assumed length
  (0.99 ms) therefore has no influence. The top layer of Figure 35 is more tensile towards
  $x = 0$, the wall that stays fixed: only one wall of each pair is removed, as in the
  paper.
- **With all walls held the volume carries about 2 GPa.** At 8.01 ms, before the
  release, the mean stress is 1,845 MPa ($xx$) and 2,052 MPa ($yy$) (Figure 35, top
  right). This is the reaction of the walls on a volume that was heated and cooled as a
  whole, not a residual stress; the relaxation stage of the paper removes it
  (`release_time` on the boundary condition, section 4.1). The level, against a
  saturation slip resistance of 302 MPa, also shows the rate dependence of the paper's
  flow rule (reference rate $10^{-7}$ /s, exponent 0.1) at the strain rates of the
  process; this contribution was not quantified separately.
- **Hardening parameters.** The dislocation-density parameters of the deck are derived
  from the paper's law with the relations of equation 18 (section 3.2; $k_1 = 0.0652$).

**Table 54.** The same run on three grain realizations (844 Voronoi grains of 16 um,
uniform random orientations; seed 1 is Table 49). Standard deviation of three values.

| quantity (MPa) | seed 1 | seed 2 | seed 3 | mean $\pm$ sd |
|---|---|---|---|---|
| layer mean at the bottom, $\sigma_{xx}$ | $-461$ | $-481$ | $-468$ | $-470 \pm 10$ |
| layer mean at the bottom, $\sigma_{yy}$ | $-516$ | $-498$ | $-549$ | $-521 \pm 26$ |
| largest tensile layer mean, $\sigma_{xx}$ | $+296$ | $+321$ | $+318$ | $+311 \pm 14$ |
| largest tensile layer mean, $\sigma_{yy}$ | $+479$ | $+488$ | $+481$ | $+483 \pm 5$ |
| layer mean at the top surface, $\sigma_{xx}$ | $+221$ | $+193$ | $+197$ | $+203 \pm 15$ |
| layer mean at the top surface, $\sigma_{yy}$ | $-23$ | $-37$ | $-26$ | $-29 \pm 7$ |
| von Mises stress, mean of the volume | 756 | 764 | 763 | $761 \pm 4$ |
| largest element mean of $\sigma_{xx}$ | 2,570 | 2,450 | 2,628 | |
| wall time on 8 CPU threads (s) | 5,540 (16 threads, shared) | 6,869 | 6,891 | |

- **The layer means do not depend on the grain realization** beyond 5 % (26 MPa at
  most); the differences from the published values in Table 49 are 100 to 400 MPa. The
  grain realization is therefore not what separates this result from the paper's. The
  local extremes move by 100 to 200 MPa with the seed.

![Figure 36](../../figures/lpbf/ss316l_stress_h8_seed2.png)

![Figure 37](../../figures/lpbf/ss316l_stress_h8_seed3.png)

**Figure 36, Figure 37.** The 316L track on grain realizations 2 and 3 (panels as in
Figure 35).

## 8. Cost, runs on several GPUs and the standalone decks

### 8.1 Cost of the runs of this report

**Table 55.** Wall times. GPU host: one AMD Radeon 8060S (ROCm 7.2), 16 cores, float64.
Every number is one run.

| run | size | steps | wall time |
|---|---|---|---|
| K1 single track, 10 um | 73,500 elements | 480 | 23 s on the GPU; 141 s on the workstation CPU |
| K1 surrogate: 30 training tracks; training | 3,427 parameters, ensemble of five | 3,000 + 50 epochs | about 12 min; 47 s (CPU) |
| K1 single track with flow, 10 um | 73,500 elements, 5 fields | 2,270 with 4 flow sub-steps | 510 s on the GPU |
| K1 single track, 5 um (case 0 only) | 588,000 elements | 1,920 | 706 s on the GPU: depth and width within 0.5 % of the 10 um run |
| K3 tensile cube, 6 x 6 x 6 | 216 elements, 1,728 quadrature points | 100 load steps | about 310 s on 4 CPU threads; the calibration (6 iterations of 4 runs) about 50 min |
| K3 cube of the simulated column, 12 x 12 x 12 | 1,728 elements | 100 load steps | 2,737 s on 6 CPU threads |
| K2 column, one layer, 10 um | 129,600 elements, 31 fields | 2,240 | 1,226 s on the GPU |
| K2 column, four layers, 10 um | the same | 9,040 | 4,821 s on the GPU (0.53 s per step); 5,331 s with the free build surface |
| K2 column with flow, four layers, 10 um | 129,600 elements, 35 fields | 45,200 with 4 flow sub-steps | 47,322 s on the GPU (1.05 s per step) |
| K1 tracks with the keyhole-number source depth | 73,500 elements | 480 | 79 to 90 s per track on the GPU while it was shared |
| lack-of-fusion hatch series, two layers of three tracks | 100,800 elements | 2,600 | 534 to 578 s each on the GPU while it was shared |
| cracking indicators, one layer of three tracks with cool-down | 86,400 elements | 3,200 | 1,097 s on the GPU while it was shared |
| K1 with a free surface, seven tracks, two absorptivities | 84,000 elements | 2,270 | 1,066 to 3,342 s each, three or four runs side by side on the GPU |
| gas pores as tracers, one layer of three tracks with flow | 86,400 elements | 8,748 | 5,542 s on the GPU while it was shared |
| K3 cube of the measured 3-D EBSD structure, 20 x 20 x 20 | 8,000 elements | 100 load steps | 12,411 s on 8 CPU threads |
| K4 column stress, 20 x 20 x 9 | 3,600 elements | 262 load steps | 12,538 s on 16 CPU threads |
| 316L thermal, 8 um | 7,000 elements | 5,334 | 138 s on the workstation CPU |
| 316L mechanics, 8 um, two stages | 7,000 elements, 56,000 quadrature points | 200 load steps | 5,540 s on the CPU of the host while it was shared with other runs (27.7 s per step); 2,957 s (14.8 s per step) when alone; seeds 2 and 3: 6,869 and 6,891 s on 8 threads |

For the 316L mechanics the paper reports 9.5 h on 12 CPUs at the same mesh with steps of
1 us (8,010 steps); the run here takes 45 us steps with an implicit slip update, so the
two times are not a comparison of codes.

### 8.2 Runs on several GPUs: cost-benefit assessment

The development, the verification, every timing table and the cost of every cloud run
are in `docs/reports/multi_gpu_decomposed_runs_report.md`. What matters for the process
chain:

- **What works.** The mesh of a deck is cut into parts; every part runs as an ordinary
  problem in its own process on its own GPU, and the processes exchange the nodal sums
  at the cuts (`global.rank_devices="cuda:0 cuda:1 ..."`, PINNACLE ADR 0057). The
  exchange layer is `gpumpi`, a separate library in the PINNACLE repository that other
  Python codes can use. All stages of the chain run this way: heat, melt-pool flow,
  grains with nucleation, the process-state, defect and cracking reports, and the
  crystal-plasticity stress stage (its linear system by GMRES over the parts).
- **The result is that of the single run**: heat and flow to round-off, grains with
  nucleation to $2\times10^{-14}$, the stress stage to the tolerance of its linear solve
  (tier 2: the cut run against the single run of the same deck).

**Table 56.** Measured on one node with four NVIDIA A100 cards (float64), against one
process on one card.

| case | one card | four cards | factor |
|---|---|---|---|
| single track with flow, 588,000 elements, per step (s) | 0.730 | 0.205 | 3.56 |
| wide build column with flow and 30 grain fields, 518,400 elements, per step (s) | 1.561 | 0.414 | 3.77 |
| polycrystal tensile cube, 4,096 elements, two load steps (s) | 83.6 | 22.4 | 3.7 |

- **Memory.** Each card holds its part only: 36 kB per element with flow and 30 grain
  fields in float64 (4.67 GB per part of 129,600 elements; the same on the AMD host).
  The mesh a machine can hold grows with the number of cards.
- **What does not work.** Several GPUs driven by one process (`devices`, PINNACLE ADR
  0050) give the same fields but a factor of about 1.15 at most on four cards, and the
  first card holds the whole mesh. It is not the route for the fine runs.
- **Cost.** The cloud measurements took 19.66 US dollars of the 30 the author allowed,
  covered by account credits; about 8.8 of them were lost to runs that failed or were
  stopped for faults of the test scripts and of one set-up routine. One complete
  measurement on four cards costs 1.5 to 2 dollars.
- **Benefit for this study.** The 600 um column with flow took 13.1 h on the one GPU of
  the host and is too small for its pool (section 6.11). The column that is wide enough
  has four times the elements; at 10 um it is about 9 h on four cards at the measured
  rate, and the finer decks of section 8.3 fit the memory of two to four large cards.
- **Eight H200 cards** (run set H200-A, section 6.15.5): 4.1 times one card on four
  cards and 9.0 times on eight for a free-surface deck with grains of 2.04 million
  elements, at 37 to 40 kB per element.
- **Limits.** Not tested: several nodes (the MPI transport), CuPy and JAX arrays, a mesh
  that exceeds one card, and restart of a cut run from its checkpoints.
  The iteration count of the linear solve of the stress stage grows with the mesh (130
  per solve at 4,096 elements, 164 at 13,824); a coarse-space correction for large
  stress runs is not built.

### 8.3 Standalone decks

The decks below carry their mesh (generated by `box_mesh` from the deck), their material
tables, their scan path and their numerical parameters; they need PINNACLE at the
revision of the ledger and, for the 316L mechanics, the shipped orientation file. Their
headers state size, memory and step count. **None of them has been run for this report**;
each has a checked coarse configuration of the same blocks.

**Table 57.** Standalone decks.

| deck | mesh | elements | steps | memory (estimate) | checked configuration |
|---|---|---|---|---|---|
| `decks/lpbf/in718/k1/k1_study_h5.i` (seven tracks) | 5 um | 588,000 | 1,920 per track | about 1 GB (scaled, not measured) | `k1_study_h10.i` |
| `decks/lpbf/in718/k2/k2_column_full_h5.i` (17 layers, 650 x 650 um) | 5 um | 2.97 million | about 162,000 | 80 GB, float64 | `k2_column_h10.i` |
| `decks/lpbf/in718/k2/k2_column_full_h2p5.i` (the same column) | 2.5 um | 23.8 million | about 648,000 | 321 GB, float32 | `k2_column_h10.i` |
| `decks/lpbf/ss316l/track_thermal_h4.i`, `track_mechanics_h4.i` | 4 um (the paper's fine mesh) | 54,000 | 200 load steps (8,010 at the paper's 1 us) | CPU | the `_h8` decks |

- The memory figures follow from 27 kB per element in float64 at 30 order parameters and
  eight Gauss points (conduction and grains, no flow), measured on the 10 um run; the
  step counts follow from the stability limit. At the 0.53 s per step of the host,
  scaled by the element count, the 5 um column is about 23 days on one such GPU; it is a
  deck for a multi-GPU node.
- The 2.5 um column does not fit one 64 GB device in either precision and needs several
  cards (`rank_devices`, section 8.2). Float32 has not been checked on this case.
- These column decks contain no flow; the decks of the column with flow are those of the
  wide column below (decision D3: the conduction case and the flow case as separate
  standalone decks).
- A deck of the full leg cross-section (2.5 mm) is not shipped: at 5 um it is 44 million
  elements for the same height.

**The wide build column with flow, for a machine with several large GPUs.** The column
of section 6.11 in a block of 1.2 x 1.2 mm, where the scanned patch keeps 380 um to
every side, with 4,000 plate grains (the grain size of the small block). Decks
`decks/lpbf/in718/k2/k2_column_flow_wide_h<size>.i`, written by
`scripts/lpbf_column_wide.py`. Only the 10 um deck has been run, for 60 steps on four
cards (Table 56) and for 30 steps on the host; the full columns are not run.

- **Dwell.** The scan path has a dwell between two tracks and between two layers, and
  both are stepped through. In these decks the next layer is spread when the layer
  dwell ends (`recoat = dwell_end`), so that the pool of a layer freezes under its own
  surface before the block is set to the plate temperature; and the scan is held at the
  start of every track and layer until no element is liquid (`hold_scan_until_solid`),
  so that the stated dwells (1 ms and 3 ms) are minimum times. The run ends when the
  path is over and all is solid.
- **Check of the dwell** (conduction, two layers of three tracks on the 600 um block,
  10 um). With a fixed 1 ms between tracks the first layer is solid when the second is
  spread (1.35 ms after its last track), but the third track of each layer starts on
  867 and 1,412 liquid elements. With the hold all six tracks start with no liquid
  element, the scan waits 0.49 ms in all, and the run ends by itself at 11.7 ms. The
  wide column with flow has not been run with it;
  `scripts/lpbf_column.py <deck> dwell` lists the liquid elements at the start of every
  track after a run.
- **Devices at run time.** The cards are named when the run starts
  (`global.rank_devices="cuda:1 cuda:4 cuda:6"`; `scripts/gpu_free.py` lists the cards
  with enough free memory); the result does not depend on the choice.
- **Frames.** Every stored frame is reduced on its part to the grain map, the solid
  share, the temperature and the velocity.

**Table 58.** Decks of the wide column. Memory from 36 kB per element (section 8.2);
time from 3.2 us per element, step and card measured on A100 cards at 129,600 elements
per card, without holds, assuming the same rate at larger parts (an estimate, not a
measurement).

| deck | elements | steps | device memory in all (GB) | per card on 2 / 3 / 4 cards (GB) | time on 4 cards at the A100 rate |
|---|---|---|---|---|---|
| `..._wide_h10.i` | 518,400 | 74,333 | 18 | 9 / 6 / 5 | 9 h |
| `..._wide_h8.i` | 1,012,500 | 116,146 | 34 | 17 / 11 / 9 | 26 h |
| `..._wide_h5.i` | 4,147,200 | 297,333 | 140 | 70 / 47 / 35 | 11 days |
| `..._wide_h4.i` | 8,100,000 | 464,583 | 274 | 137 / 91 / 69 | 35 days |

- On cards of 141 GB, memory allows 4 um on three or four cards (65 % and 49 % of a
  card) and 5 um on two. **Time, not memory, sets the mesh**: the step count grows with
  $1/h^2$ and the work per step with $1/h^3$.
- Host memory: the frames and the two series are gathered on the first process at the
  end (about 3 GB at 10 um, 25 GB at 5 um, 50 GB at 4 um).

## 9. Limits and what remains

**Limits of the model.**

- *Flat surface.* Without flow the pool is a conduction pool; with the flow of section 2.4
  the surface is still flat. Widths are within about 10 %; the depth of the keyhole
  tracks is 19 to 44 % too small with or without flow, and it does not follow the spot
  size. Temperatures inside the pool are above boiling and are not results. The flow is
  first-order accurate in the advection (upwind), its surface forces are spread over one
  element, and it is weakly compressible (Mach number 0.13 at the largest speed).
- *Explicit latent heat through the apparent capacity* (equation 12); the implicit path
  conserves the enthalpy exactly and is the reference for small cases.
- *Grain model without solute and without tip kinetics.* The front follows the isotherm
  or lags it by the pulled-front speed; the balance between epitaxial and nucleated
  grains is set by the regrowth rate, the site density and the undercooling
  distribution, which are assumed here. Several grains share one order parameter and
  merge when they touch.
- *Nuclei at the surface.* In the 10 um column runs of this report a nucleus that fires at
  the build surface also marks grain-free nodes within its radius (15 um) above the
  surface, in powder or empty space; such fragments are remelted when the next layer
  covers them and remain at the last surface. The standalone column decks restrict a
  seed to consolidated material (the nucleation block names the process state).
- *Realization of the nuclei.* The order parameter of a nucleus is drawn with its site
  (PINNACLE ADR 0057, addendum), which makes a run independent of how its mesh is cut.
  The column runs of sections 6.4 and 6.11 drew it at firing time: a rerun with the same
  seed gives another realization with the same statistics.
- *Mesh.* At 10 um a grain boundary is 40 um wide; the measured median grain is 11.5 um.
  The column result is a statement about mechanisms and cost, not about grain size.
- *Dwell.* The seconds between two layers are replaced by a reset of the block to the
  plate temperature. In the 10 um column runs the reset acts when the last track of a
  layer ends, with liquid left (section 6.11), and the dwell between tracks is a fixed
  0.2 ms; the decks of the wide column reset at the end of the layer dwell and hold the
  scan until the material is solid (section 8.3).
- *Mechanics.* One stiffness factor for the three elastic constants; isotropic expansion;
  element-mean temperature; the hardening law of the 316L paper is replaced by the
  dislocation-density law with derived parameters, because PINNACLE's material of the
  paper's form has no batched field evaluation; load steps of 45 us against the paper's
  1 us.
- *Orientations* never change after solidification (plan, section 1); measured grains
  carry orientation gradients (polonsky 2020 gradients).

**Assumed inputs** (Table 3 and notebook, sections 7 and 12): evaporation constants,
emissivity, film coefficients, plate temperatures, powder conductivity; the temperature
coefficient of the surface tension, the expansion coefficient of the liquid, the drag
constant and the recoil coefficient; for 316L the beam and every thermal property. None
of them has been varied: by decision of the author the study of the process inputs is a
separate, later study.

**Not done in this part.**

| item | state |
|---|---|
| free surface (keyhole depression) | built and run on the seven single tracks (section 6.13) and, on eight H200 cards, on 39 tracks of the window (run set H200-A, section 6.15) and on 23 patches over powder layers (run set H200-B, section 6.16). No evaporated mass. Beam reflections: an experimental absorptivity that rises with the depth of the depression; five of seven NIST tracks within 10 % in depth, all too wide (section 6.16.3). The beam followed as rays (section 6.18) is verified on fixed surfaces and fails on the tracks: the depression computed at 10 um stays too shallow to return light at the flat absorptivity of the liquid (absorbed share 0.33; 0.44 at 5 um; measured 0.73: not converged in the mesh), and at a raised flat value the pool is too shallow and too wide. No vapor plume, no diffuse reflection, no beam divergence |
| amount of lack of fusion | 8 to 26 times too low at four of five published points in conduction patches (section 6.15.3); 14 to 80 times too low with a free surface at a packing of 0.6, and less when only enclosed voids count (section 6.16.2). The packing fraction is assumed. No powder-scale model (particles, gaps, spatter) |
| keyhole porosity | not tested: the pools of the three keyhole patches reached the bottom of the plate (section 6.16.4). Decks with a plate sized to the pool are shipped and not run (`decks/lpbf/in718/window_next/`) |
| grain size against the NIST 3-D EBSD map | computed grains are 26 to 45 um at 10 um elements against 12.8 um in the map (20.3 um when the map is sampled at 10 um), and elongated in the layer plane where the measured ones are equiaxed (section 6.17.1). Nucleation density, plate grain size and boundary width are assumed and were not varied; no patch at 5 um |
| dwells of seconds, meshes of 2 um | out of reach of the explicit step (section 6.15.5); no implicit thermal step, no adaptive mesh. The layer reset stands in for a long dwell in the conduction model only (section 6.16.6) |
| gas pores | tracers released by melting powder (section 6.14); the gas content of the powder is an assumed input, 85 to 230 times too high against the porosity of the NIST leg derived from its tomography (0.003 to 0.007 %, section 6.17.2) |
| published references | Watring 2020 and Liu 2023 confirmed from the articles; the Sharma and Reddy values (one lack-of-fusion point, three keyhole densities) are not verified (section 6.17.3) |
| powder particles, spatter | not planned in this part |
| validation of the defect indicators | keyhole number supported, overlap rule partly, the others not (section 6.12, Table 26) |
| build column with flow | run on the 600 um block (section 6.11): the pool fills the block, so the result is not representative; the decks of the 1.2 mm block are shipped and not run (section 8.3) |
| cracking indicators with the strain rate of the stress stage, and a validation set | not done (section 6.10) |
| refit of the heat source with flow | not done (section 6.5: the two fit cases move in opposite directions) |
| network routes (plan stage F) beyond the single-track surrogate of section 6.3: a network for the thermal field itself (PINN, PINN with FE correction), network routes on the grain and mechanics stages | not implemented |
| case K3 on a cube of the measured 3-D EBSD structure | one cube run (Table 17): 7.5 % too soft at yield; the calibration itself was not repeated on the measured structure |
| case K4, process stress of the alloy 718 column | run on a mesh of one element per layer (section 6.9); the 20 um deck is shipped and not run to the end |
| thermography comparison (time above melting, cooling rate) | compared with a summary reduced by the author's toolkit (Table 11); the NIST maps were not re-reduced, and the solid cooling rate is not evaluated with NIST's definition |
| fine-mesh runs (K1 at 5 um beyond one case, the full column, 316L at 4 um) | decks shipped, not run (section 8.3; decision of the author) |
| runs on several GPUs | measured on four A100 cards (section 8.2) and on eight H200 cards (run set H200-A, section 6.15.5), full account in the separate report; several nodes, a mesh beyond one card and a coarse space for large stress runs are open |
| process-parameter study, sensitivity of the assumed inputs | later study (decision of the author) |
| end-to-end example decks of the chain shipped with PINNACLE | shipped: `examples/applications/lpbf_process_chain/` (six small decks and a README) and `examples/applications/lpbf_process_window/` (a study written, run and reduced with `pinnacle lpbf`); not benchmark cases |
| in PINNACLE: graded `box_mesh`, parity-harness cases for the new decks, batched path of the `kalidindi` material, the 0-D inverse calibration route on a polycrystal (it gave 1.8 GPa at 0.1 % strain for the setup of section 6.6 and was not used) | open |

## References

Process physics and reviews: khairallah-2016-meltflow; rosenthal-1946-moving;
voller-1987-mushy. Flow: chorin-1967-compressibility; ghia-1982-cavity;
devahldavis-1983-natural; amin-2024-heatsource. Process chains with phase field:
yang-2021-grain; chadwick-2021-grain; liu-2018-sitespecific; liu-2020-integration;
grilli-2022-elimination; hu-2022-residual; sun-2026-coupled; chen-2019-microscale. Chains
with cellular automata and Monte Carlo: gandin-1994-cellular; rolchigo-2022-exaca;
rolchigo-2025-credibility; briffod-2025-mapping; rodgers-2017-montecarlo;
elahi-2023-competition. Network and GPU methods: zhu-2021-meltpool; liao-2023-hybrid;
hosseini-2023-singletrack; xue-2022-graph; xue-2023-jaxfem; dugast-2021-partscale.
Process defects: gan-2021-keyhole; king-2014-keyhole; tang-2017-lackoffusion;
yadroitsev-2010-singletrack; rappaz-1999-hottearing; clyne-1981-cracking;
kou-2015-cracking; cieslak-1990-comparison; ghosh-2018-cellular. NIST AM Bench papers:
weaver-2024-meltpool; levine-2024-microstructure; levine-2024-outcomes;
phan-2025-residual. NIST data records: weaver-2022-trackdata; lane-2022-builddata;
lane-2023-thermographydata; levine-2022-microstructuredata; levine-2022-residualdata;
schwalbach-2024-sectioningdata; benzing-2025-tensiledata. Other data records:
watring-2023-pspdata; dovgyy-2021-compilation; akbari-2022-meltpoolnet. Alloy 718
properties and structure: agazhanov-2019-thermophysical; hosaeus-2001-liquid;
polonsky-2020-gradients. All keys are in `bib/references.bib`; `bib/citation_keys.md`
states for each whether the full text, the abstract or only the metadata was read.
