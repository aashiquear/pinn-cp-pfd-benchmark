# 39. A CrMnFeCoNi single crystal pulled along [−1 2 3] until twinning starts (case A6)

Made 2026-12-15 and 2026-12-16 with PINNACLE branch `feat/twin-boundary-fracture` at
5ee59a4 (Phases 73 and 74: the key `q_forest` of `dislocation_density_cp`, ADR 0089,
and the keys `control_side_sets` and `control_displacement` of `cp_quasi_static`, ADR
0090, were made for this case). This document belongs to
`docs/17_twin_boundary_fracture_research_plan.md`, §7 (case A6) and item 31.

**State: run** on the workstation (final runs and mesh checks) and on the compute host
(runs with held end faces); ledger rows `twin-A6-held-ends` and `twin-A6-free-ends`;
commands in `docs/reproduce_twin.md` §22.

**Tier (PROJECT_GUIDELINES §5):** tier 4, a comparison with the tensile tests of
(kawamura 2021 single), with three hardening numbers calibrated on the 77 K curve and on
the tensile axis measured at the onset of twinning. What agrees at 77 K: the engineering
stress at the eight digitized points up to 80 % plastic strain within 8.7 % (root mean
square 4.5 %), the tensile axis at 80 % (0.6° from the reported [−5 4 9]; the axis was a
target of the calibration) and the twin system with the largest resolved shear stress
there, (1 1 −1)[1 −2 −1], the reported conjugate twin system with both signs reversed.
What does not: the resolved shear stress on that system at 80 % plastic strain, 347 MPa
against the reported 378 MPa (−8 %); the model reaches 362 MPa at 95 % strain and never
378 MPa. Most of the difference is the conversion to true stress in the source (§2):
against the 357 MPa that follows from the same measurement with the plastic stretch the
run is 2.7 % low. Room temperature with the same three numbers (not refitted): within
14.0 % at nine points up to 80 % (root mean square 8.6 %); the resolved shear stress on
the twin systems stays below the twin resistance to 120 % strain, and no twinning was
observed. Tier 2 beside it: the finite-element bar against a model of the tensile axis
as a material line, within 1.0 % to 80 % plastic strain.

## 1. Question

Case A6 of the plan asks whether crystal plasticity at finite strain brings the resolved
shear stress on the right twin system of an FCC single crystal to the measured twinning
stress at the measured strain, stress and lattice orientation. The source pulls a
crystal of the equiatomic Cr-Mn-Fe-Co-Ni alloy along [−1 2 3] at 77 K. The crystal slips
on (1 1 1)[−1 0 1]; the tensile axis turns toward the slip direction, crosses the
[0 0 1]–[−1 1 1] line, conjugate slip joins, and at about 80 % plastic strain a Lüders
band of twins on the conjugate plane starts.

## 2. Values of the source and how the strain is read

All values are in `data/extracted/crmnfeconi_kawamura2021_tables.csv`.

| quantity | value | provenance |
|---|---|---|
| gage section | 2 × 2 × 5 mm³ | reported_text |
| strain rate | 10⁻⁴ s⁻¹ | reported_text |
| elastic constants C11, C12, C44 (room temperature) | 192.1, 117.6, 122.3 GPa | reported_table |
| critical resolved shear stress of slip, 77 K / room temperature | 112 / 44 MPa | reported_text |
| engineering stress at 0.1, 3.1, 14.8, 29.1, 43.2, 57.2, 71.1, 79.7 % plastic strain, 77 K | 247, 244, 258, 293, 340, 390, 443, 467 MPa | digitized (Fig. 9(a)) |
| onset of twinning, 77 K | about 80 % plastic strain | reported_text (the abstract says 85 %) |
| true stress at the onset | 890 MPa | reported_text |
| tensile axis at the onset (EBSD after unloading) | near [−5 4 9] | reported_text |
| twin system | (−1 −1 1)[−1 2 1] | reported_text |
| twinning shear stress | 378 MPa = 890 MPa × 0.425 | reported_text |
| twinning at room temperature | not observed up to failure | reported_text |

**The strain axis of the source contains the machine.** The loading slope of the
plotted curve is about 5 GPa [derived], against a Young's modulus of 197.6 GPa along
[−1 2 3] [derived from the elastic constants]. The plateau of the 77 K curve starts at
89 % engineering strain and 467 MPa [digitized]; less the stress over the apparent slope
this is 80 % plastic strain, the number of the text. The comparison below uses the plastic
strain: strain minus stress over the slope, 5 GPa for the measured points and 197.6 GPa
for the runs.

**The true stress of the source uses the total strain.** 467 MPa × (1 + 0.89) = 883 MPa;
the source gives 890 MPa and 890 × 0.425 = 378 MPa. With the plastic strain the stretch
of the crystal at the onset is 1.80, the true stress 467 × 1.80 = 841 MPa and the
resolved shear stress on the twin system 357 MPa [derived]. The reported twinning stress
is therefore about 5 % higher than the one that follows from the same measurement when
the compliance of the machine is taken out of the stretch. The deck keeps the reported
378 MPa as the twin resistance.

**Check of the twin system.** PINNACLE's table of FCC twin systems gives at [−5 4 9] the
largest factor 0.4250 on (1 1 −1)[1 −2 −1], the reported system with plane normal and
direction both reversed, the same system.

## 3. The hardening law

**A model of the tensile axis as a material line.** A rigid-plastic crystal with the
twelve FCC slip systems, the power law of the deck (exponent 20) and the hardening law
of the deck, in which the tensile axis is a material line and the stress is uniaxial
along it (`scripts/twin_a6_check.py`, function `material_line`). The rate of elongation
is constant, as in the test and in the deck, so the rate of the logarithmic strain falls
with the stretch. It runs in seconds, it is the picture with which single-crystal
tensile tests are read, and it is independent of the finite-element code. The hardening
numbers were set with it.

**The Taylor law with the own density under the root has one hardening rate.**
`dislocation_density_cp` stored dislocations on a system by its own density, `dρ^a =
(k1/b) √ρ^a |dγ^a|`. A system that does not slip stores nothing, so the conjugate system
starts from the initial density when the axis reaches the symmetry line. The measured
curve has two rates: about 0.7 MPa per percent up to 15 % and 3.7 MPa per percent
between 43 and 71 %. The best `k1` (0.0117, with `q_lat` = 1.4) leaves a root mean square
difference of 15.0 % and a largest difference of 21.3 % to the seven points between 1 and
80 % plastic strain.

**Storage on the forest (PINNACLE Phase 73, ADR 0089).** With `q_forest` the storage of
a system is `(k1/b) √(ρ^a + q_forest Σ_{b≠a} ρ^b) |dγ^a|`: slow while only one system
has density, faster once the conjugate system is active. Three numbers were set on the
seven points between 1 and 80 % plastic strain and on the measured axis at 80 %:

| number | value | provenance |
|---|---|---|
| `k1` | 0.00561 | calibrated |
| `q_lat` (latent ratio of the resistance) | 4.12 | calibrated |
| `q_forest` (latent ratio of the storage) | 21.4 | calibrated |
| Burgers vector, Taylor prefactor, initial density | 2.54 × 10⁻⁷ mm, 0.3, 10⁴ mm⁻² | assumed |
| reference rate, exponent | 10⁻⁴ s⁻¹, 20 | assumed |
| slip resistance less the 2 MPa of the initial density | 110 MPa (77 K), 42 MPa (room temperature) | reported_text |
| twin resistance | 378 MPa | reported_text |

With the material-line model the root mean square difference to the seven points is
4.8 %, the largest 8.9 %, and the axis at 80 % is 0.4° from [−5 4 9]. `q_lat` = 4.12 is
far above the 1.0 to 1.4 that is usual for the resistance: it is the number that holds
the conjugate system back until the axis has passed the symmetry line by the measured
amount (overshoot), and it is identified by the axis, not by the curve. The three
numbers are a fit of one curve and one orientation. They are not material constants
taken from the literature.

**A first fit, and what it showed.** The first version of the model held the rate of
the logarithmic strain constant and gave `k1` = 0.00535, `q_lat` = 4.22, `q_forest` =
20.6. The finite-element run with free end faces (§4) then lay below the model by
1.6 % at 40 % and 3.4 % at 80 % plastic strain, which is the factor (stretch)^(−1/20) of
a power law with exponent 20 at a rate lower by the stretch. With the rate of
elongation held constant in the model the same run is within 0.7 % of it to 80 %. The
three numbers above are the fit with the corrected model. The runs with held end faces
of §4 were made with the numbers of the first fit and are compared with the corrected
model at those numbers.

## 4. The loading: held end faces and free end faces

**Held end faces.** The first runs held both end faces plane (Dirichlet conditions, no
lateral motion). To shear on one system between such faces the bar has to bend. On the
meshes of linear elements that were run, further slip systems act instead, and the bar
carries more load than the crystal. Bar of 2 × 2 × 20 mm³ (four gage lengths),
engineering stress over that of the material-line model with the same hardening
numbers, at 77 K (forest storage: the numbers of the first fit, §3; no storage: `k1` =
0, `q_lat` = 1.4):

| run | elements | 2 % | 5 % | 10 % | 15 % | 20 % | 40 % |
|---|---|---|---|---|---|---|---|
| no storage | 20 × 2 × 2 linear | 1.057 | 1.098 | 1.160 | 1.204 | 1.230 | 1.223 |
| no storage | 40 × 4 × 4 linear | 1.023 | 1.034 | 1.049 | 1.056 | 1.048 | stopped at 26.5 % |
| forest storage | 20 × 2 × 2 linear | 1.068 | 1.135 | 1.247 | 1.357 | 1.468 | run to 25 % |
| forest storage | 40 × 4 × 4 linear | 1.030 | 1.054 | 1.097 | 1.144 | 1.192 | 1.436 |
| forest storage | 20 × 2 × 2 second order | 1.012 | 1.016 | 1.023 | 1.031 | 1.041 | 1.099 |

On linear elements the excess falls with the element size and grows with the strain,
and the forest storage multiplies it: the forced systems store on each other. On the
finer linear mesh the run with the forest storage needed 249 step cuts in its first 45
steps and was stopped at 43 % strain after 2,121 s; the room-temperature run was stopped
at 10 %. A bar on the gage section alone (2 × 2 × 5 mm³) with held faces hardens without
any hardening law. None of the runs on linear elements is a result for the crystal.

On second-order elements (`[Mesh] second_order = true`; the key `order` of a variable
does not make them) the excess is 1.2 % at 2 % and 4.1 % at 20 %: most of the excess on
linear elements is locking of the elements in bending. What remains grows with the
strain, to 10 % at 40 % and 16 % at 60 %: near held ends the lattice cannot turn with the
rest of the bar. That run went to 95 % strain in 198 steps with 5 to 7 Newton iterations
(1,499 s on six threads of the compute host). Its load has a maximum of 465 MPa at
75.5 % strain, and its mean twin fraction is 7.0 % at 80 % and 22 % at 95 % strain; the
measured plateau is 467 MPa from 80 % plastic strain. Before the maximum it lies above
the measured points (+11.4, +8.7, +7.3, +12.0, +4.6 % at 14.8, 29.1, 43.2, 57.2, 71.1 %).
It is one mesh, not a mesh series, and the hardening numbers were not fitted with held
faces.

**Free end faces (PINNACLE Phase 74, ADR 0090).** The deck loads the gage section by a
uniform traction along the axis on its two end faces. The magnitude of the traction is
an unknown of every step; the mean elongation is prescribed (`control_side_sets`,
`control_displacement`). The faces may tilt and move sideways, so the line of the load
stays a material line of the crystal, as between two pins. Three conditions on single
nodes remove the rigid-body motion. The magnitude is the engineering stress. The real
grips hold the shoulders of the specimen, so the test lies between this loading and
held faces; the source reads its test as single slip with a turning axis, which is this
loading.

**Mesh.** The deformation is homogeneous, so the result does not depend on the mesh.
Engineering stress at 77 K, MPa:

| plastic strain | 2 % | 10 % | 20 % | 40 % | 60 % | 80 % |
|---|---|---|---|---|---|---|
| material-line model | 259.4 | 273.2 | 288.4 | 324.6 | 391.3 | 463.4 |
| 4 × 2 × 2 linear (deck) | 260.0 | 273.4 | 288.4 | 324.7 | 393.1 | 458.9 |
| 8 × 4 × 4 linear | 260.0 | 273.4 | 288.4 | 324.7 | 393.1 | 458.9 |
| 4 × 2 × 2 second order | 260.0 | 273.4 | 288.4 | 324.7 | 393.1 | 458.9 |

The three meshes give the same stress to nine digits at every step: the solution is a homogeneous
deformation, which every mesh represents. The run is within 1.0 % of the material-line
model up to 80 % plastic strain (ratio 0.990 to 1.005) [tier 2]. The model is
rigid-plastic and has no twin systems; in the run the twin systems have sheared to a
mean fraction of 1.7 % at 80 %.

**Solver.** 190 steps of 0.5 % strain, 4 to 9 Newton iterations a step (mean 5.3), no
step cut; 414 s on 3 threads of the workstation, beside three other runs. Room
temperature: 240 steps to 120 %, 4 to 19 iterations, no step cut, 607 s. The mesh checks:
944 s (second order) and 1,441 s (8 × 4 × 4), the same iteration counts.

## 5. Result

![Case A6](../figures/twin/A6_crmnfeconi_123_tension.png)

*Left: engineering stress against plastic strain, runs of the deck (solid), the
material-line model (dotted), the measured points (squares) and the runs with held end
faces as far as they went (numbers of the first fit). Middle: the largest resolved shear stress on a twin
system against strain, with the reported twinning shear stress. Right: the angle between
the tensile axis and the slip direction [−1 0 1], with the closed form of single slip
and the axis reported at the onset of twinning.*

**77 K, engineering stress** (measured: digitized from Fig. 9(a)):

| plastic strain, % | 0.1 | 3.1 | 14.8 | 29.1 | 43.2 | 57.2 | 71.1 | 79.7 |
|---|---|---|---|---|---|---|---|---|
| measured, MPa | 247 | 244 | 258 | 293 | 340 | 390 | 443 | 467 |
| run, MPa | 251.8 | 262.3 | 280.5 | 303.4 | 332.2 | 379.4 | 444.7 | 458.5 |
| difference, % | +1.9 | +7.5 | +8.7 | +3.5 | −2.3 | −2.7 | +0.4 | −1.8 |

Root mean square 4.5 %, largest 8.7 %. The run lies 7 to 9 % above the measurement
between 3 and 15 % strain, where the measured curve is nearly flat, and within 3 % of it
from 43 % on: the two rates of the run differ by less than the two of the measurement.

**77 K, state at the measured onset of twinning (80 % plastic strain):**

| quantity | run | source | |
|---|---|---|---|
| engineering stress | 458.9 MPa | 467 MPa [digitized] | −1.7 % |
| tensile axis | [−4.93 4.09 9] | near [−5 4 9] [reported_text] | 0.6° apart; a target of the calibration |
| twin system with the largest resolved shear stress | (1 1 −1)[1 −2 −1] | (−1 −1 1)[−1 2 1] [reported_text] | the same system |
| its factor | 0.420 | 0.425 [reported_text] | |
| true stress, stress × stretch of the run | 827 MPa | 890 MPa [reported_text] | −7.1 % |
| resolved shear stress on the twin system | 347 MPa | 378 MPa [reported_text] | −8.1 % |
| the same against the value with the plastic stretch | 347 MPa | 357 MPa [derived, §2] | −2.7 % |
| the same with the measured engineering stress | 354 MPa | 357 MPa [derived, §2] | −1.0 % |

The orientation and the twin system are those of the measurement. The resolved shear
stress on the twin system is 8 % below the reported twinning stress: 5 to 6 % because
the source converts with the total strain of its plot (§2), 1.7 % because the run is
below the measured curve at this strain, and 1.2 % in the orientation factor. With the
measured engineering stress, the stretch of the run and the orientation of the run the
resolved stress is 354 MPa, against 357 MPa from the measurement with the plastic
stretch.

**Twinning in the run.** The twin resistance of the deck is the reported 378 MPa. The
largest resolved shear stress on a twin system grows to 362 MPa at 95 % strain and does
not reach 378 MPa. The twin systems follow a power law with exponent 20, so they shear
below their resistance: the mean twin fraction is 1.7 % at 80 % and 8.1 % at 95 %, and
the engineering stress has a flat maximum of 464.9 MPa at 91.5 % strain (measured
plateau: 467 MPa from 80 %). The run has no Lüders band; the twin law is the
volume-fraction form without reorientation of the twinned volume, and the run is not
evaluated beyond the onset.

**Room temperature, same three numbers, slip resistance 42 MPa:**

| plastic strain, % | 1.9 | 7.8 | 17.4 | 27.0 | 36.5 | 46.0 | 55.4 | 64.8 | 74.4 |
|---|---|---|---|---|---|---|---|---|---|
| measured, MPa | 107 | 112 | 128 | 148 | 176 | 202 | 232 | 258 | 282 |
| run, MPa | 110.1 | 125.5 | 146.0 | 164.6 | 182.4 | 200.1 | 217.8 | 236.7 | 258.3 |
| difference, % | +2.9 | +12.1 | +14.0 | +11.2 | +3.6 | −1.0 | −6.1 | −8.3 | −8.4 |

Root mean square 8.6 %, largest 14.0 % up to 80 %. Beyond 100 % the measured stress
falls to the end of the curve at 116 %; the run has no necking and no failure. The
largest resolved shear stress on a twin system is 334 MPa at 120 % strain, below
378 MPa; the mean twin fraction is 0.1 % at 100 % and 1.3 % at 120 % strain. The source
observed no twinning at room temperature.
In the material-line model the axis at 80 % is 4.8° from [−5 4 9]; the source gives no
axis at room temperature.

## 6. What was not done

- The hardening numbers are a fit to one curve and one axis. No value of `q_forest` or
  `q_lat` from dislocation dynamics or from latent-hardening tests was used; the papers
  on such laws that were found by a metadata search were not read.
- The twinning stress is an input. The case tests the kinematics and the stress at the
  onset, not a prediction of the twinning stress.
- The Lüders band, the plateau and the twin volume fraction of 0.58 [reported_text]
  after the band has passed: not modeled (no reorientation of the twinned volume in
  the volume-fraction law).
- The shoulders and the grips of the specimen. The loading with free end faces is one
  bound. The bar with held faces on second-order elements (§4) is the other; it was run
  on one mesh with the numbers of the first fit, without a mesh series, and the
  hardening numbers were not fitted with it. With held faces the same numbers give a
  curve 7 to 12 % above the measurement between 15 and 57 % strain and a load maximum
  with twinning near the measured plateau: a fit with held faces would give other
  numbers, and which loading is nearer to the test was not examined.
- The elastic constants are those of room temperature at both temperatures [the source
  gives none at 77 K]; the orientation of the side faces is assumed.
- The other tension orientations of the source ([−1 2 6], [−3 9 11]) and its
  compression tests were not run.

## 7. Files

- Deck: `decks/twin/A6_crmnfeconi_123_tension_77K.i` (77 K; the room-temperature variant
  differs in the slip resistance and the elongation, `docs/reproduce_twin.md` §22).
- Script: `scripts/twin_a6_check.py` (stages `fit`, `evaluate`, `mesh`).
- Source values: `data/extracted/crmnfeconi_kawamura2021_tables.csv`.
- Figure: `figures/twin/A6_crmnfeconi_123_tension.png`.
- Results (not in the repository): `results/twin/A6_free_77K`, `A6_free_RT`,
  `A6_free_77K_fine`, `A6_free_77K_q2` (the same four with the numbers of the first
  fit: `…_fit1`); held end faces: `A6_long_k0`, `A6_fine_k0`, `A6_forest_77K`,
  `A6_forest_RT`, `A6_q2_check` (20 × 2 × 2 linear, in spite of its name), `A6_held_q2`,
  `A6_held_q2_full`; fit: `results/twin/A6/fit.json`.
