# 38. A notched Mg crystal: a pair of twins at the notch root and a crack between them (case B7d)

Made 2026-12-15 and 2026-12-16 with PINNACLE branch `feat/twin-boundary-fracture` at
5ee59a4 (Phase 71: the keys of the source's model, ADR 0087; Phase 72: the key
`tangent_continuation` of `pfd_degradation` and the key `irreversible` of
`pfd_driving_force`, ADR 0088, both made for this case). This document belongs to
`docs/17_twin_boundary_fracture_research_plan.md`, §8 (case B7) and item 31.

**State: run** on the compute host; ledger rows `twin-B7d-diagnosis`,
`twin-B7d-seeds` and `twin-B7d-final`; commands in `docs/reproduce_twin.md` §21.

**Tier (PROJECT_GUIDELINES §5):** tier 3, a comparison with the published phase-field
simulation of (hu 2026 microcrack), notched single crystals, cases 1 (no twin) and 5
(twin pair), with two seeds calibrated (§4) and the differences of §2. Numbers of the
2 µm mesh. What agrees: the stress up to the peak in both cases (peak 68.0 against
69.8 MPa in case 5, 71.7 against 71.4 MPa in case 1), the strain at which the twins
start in case 5 (0.26 % against 0.25 to 0.30 %), the first crack of case 1 (0.336 %
against 0.30 to 0.35 %), the sequence of case 5 (twin pair at the notch root, stress
drop, crack between the two twins) and the inclination of its bands (47° against 42°).
What does not: the stress of case 5 after the drop (15 MPa against 4 MPa at 0.5 %), its
twin fraction (6.9 % against 11.1 % at 1 %), its twin bands (not twinned completely,
not resolved by the mesh, a change of variant along each band), its first crack
(0.42 % against 0.55 to 0.60 %; 0.565 % on the 4 µm mesh), and the growth of the crack
of case 1 (a sudden run with branching and a collapse of the stress at 0.70 %, against
steady growth and a gradual fall to 0.85 %). The numbers are in §5.

## 1. Question

Case B7 of the plan asks for a crack that starts where twins meet, with a published
result to compare with. The source couples crystal plasticity, a phase field for two
twin variants and a phase field for fracture, and pulls notched single crystals of a Mg
alloy at five orientations. Case 5 (tension along the c axis) is the twin case: a
symmetric pair of {10−12} twins starts at the notch root, the stress drops, and a crack
starts later on the boundary between the two twins. Case 1 (tension normal to the c
axis, c along the notch) has no twin: a crack runs from the notch root. Case 1 sets the
fracture part without twins, case 5 tests the three fields together.

## 2. The model of the source and what was carried over

All values are in `data/extracted/mg_twin_fracture_hu2026_tables.csv`; the paper was
read in full once and the values were not checked by a second reading.

| part | source | this deck |
|---|---|---|
| kinematics | small strain, two-dimensional | small strain, plane strain |
| elastic constants | C11 63.5, C12 25.9 GPa, isotropic [reported_table] | the same |
| slip | power law, exponent 20; basal, prismatic, pyramidal; sech² hardening, latent ratio 0.5 [reported_table] | the same law (`hardening_law = sech2`, Phase 71); the three three-dimensional families, the pyramidal one taken as first-order ⟨c+a⟩ [assumed: the two-dimensional slip systems are not listed] |
| twin field | two order parameters, double well 8.85 MPa, gradient tensor with Λ33 = 5.6 MPa µm² and Λ11 = Λ22 = 15 Λ33, mobility 0.56 /(MPa s), twin shear 0.129 [reported_table] | the same well, mobility and shear; gradient coefficient 84 MPa µm² in the plane, half-width of a twin boundary 3.1 µm [assumed: with axes along the shear direction, the plane normal and their cross product, as printed, the tensor is isotropic in the model plane with the larger value] |
| damage | AT2 crack energy, length 5 µm, G_c 0.05 J/m², mobility 1.6 /(MPa s) [reported_table] | the same; Eq. (36) of the source is used for the crack energy, its Eq. (48) as printed corresponds to twice the length |
| degradation | cubic, `1 − (3φ² − 2φ³)` plus a small rest [reported_text; the rest is not given] | cubic form with initial slope s (§4), rest 10⁻⁶ [assumed], continued along its tangents outside 0 ≤ d ≤ 1 (§3) |
| driving force of the damage | volume growth and distortion of the elastic strain [reported_text] | the same (`damage_split = volumetric_deviatoric`, Phase 71) |
| history field | none stated | none (`irreversible = false`, §3) |
| start of twins and damage | no seed, no noise and no initial field stated | a constant source on both twin fields and a slope of the degradation at zero damage (§4) |
| geometry | crystal of 200 × 200 µm between two elastic strips of 50 µm, slot of 4 × 100 µm with a round end [reported_text] | the crystal without the strips; slot with a square end |
| elements | quadratic triangles of 1 to 3 µm [reported_text] | bilinear quadrilaterals of 2 µm (final) and 4 µm (seeds) |
| loading | 10⁻³ s⁻¹ to 1 % [reported_text] | the same, 200 steps of 0.05 s |

The source states neither what starts its twins and its damage (both equations are at
rest at zero) nor what keeps its damage between zero and one. Those two gaps are the
subject of §3 and §4.

## 3. Two findings on the damage row

**The cubic degradation outside 0 ≤ d ≤ 1.** The first runs stopped converging when the
crack of case 1 started to run (4 µm mesh, step 85 of 200). One step before the failure
the damage was 1.29 at the node of the notch root, 1.16 at its two neighbors and −0.46
at the next two: the damage of a Galerkin solve with a viscosity overshoots at the
crack and undershoots beside it. The cubic formula pushes a negative damage further down
and is a negative stiffness for d < −0.5. Four restarts from a checkpoint before the
failing step did not pass it: unchanged, a quarter of the time step, the whole elastic
energy as driving force, and a rest stiffness of 10⁻³ (all stopped after 103 s in the
same Newton stall). A fifth restart with the degradation continued along its tangents at
d = 0 and d = 1 (`tangent_continuation = true`, PINNACLE Phase 72, ADR 0088) took the
step in six Newton iterations at the step of the deck and ran on. All later runs use
it. The source does not state how it treats this.

**The history field.** PINNACLE's damage row is driven by the largest driving energy a
point has seen. With it the crack of case 1 on the 4 µm mesh widens to a wedge behind
the tip: damaged area 4,544 µm² at 0.80 % strain and 11,898 µm² at 0.88 %. Driven by the
present energy (`irreversible = false`, added to `pfd_driving_force` for this case) the
same run gives a narrow crack along the notch line with a diffuse background: 3,287 and
6,282 µm² at the same strains. The source's crack length (its Eq. (69), the crack
energy over the region with damage above 0.9) is 1,456 µm at the end of the run with
the history field and 145 µm without, on a crystal of 200 µm; the source reports 93 µm
at 0.85 %. The stress curve is the same in both runs up to the collapse (peak 76.0 MPa at
0.38 %). Case 5 hardly differs between the two (crack length 18.9 and 16.7 µm, first
crack at 0.68 and 0.73 %). The source states no history field, and the runs without it
are the ones closer to its crack: the deck has `irreversible = false`.

## 4. The two seeds

At zero twin field and zero damage both evolution equations of the source are at rest:
the derivative of its twin interpolation and of its degradation vanish there. Something
has to start them. The deck uses a constant source on both twin fields (1/s) and an
initial slope s of the degradation (g′(0) = −s). Both were set on the 4 µm mesh.

**Twin source** (case 5; strain at which the summed twin field passes 400 µm², from the
progress records of the runs, and strain of the stress peak):

| source, 1/s | twin field passes 400 µm² | peak stress | strain at the peak |
|---|---|---|---|
| 10⁻⁴ | 0.159 % | – | – |
| 10⁻⁸ | 0.203 % | 56.9 MPa | 0.205 % |
| 10⁻¹² | 0.227 % | 63.2 MPa | 0.225 % |
| 10⁻¹⁶ | 0.249 % | 67.4 MPa | 0.245 % |
| source of the comparison | first twin 0.25 to 0.30 % [digitized] | 69.8 MPa | 0.25 % [digitized] |

The onset moves by about 0.011 % strain per decade of the source. 10⁻¹⁶ s⁻¹ is the
value of the deck [calibrated]. Below a resolved shear stress of 22.9 MPa a small twin
field does not grow [derived from the double well and the twin shear], so the source
only matters above that stress.

**Slope of the degradation** (case 1; strain at which the summed damage passes 10 µm²,
runs with the history field and a twin source of 10⁻⁴ or 10⁻⁸ s⁻¹, which does not act in
case 1):

| s | damage passes 10 µm² |
|---|---|
| 10⁻⁴ | 0.327 % |
| 10⁻⁶ | 0.377 % |
| 10⁻⁸ | 0.417 % |
| source of the comparison | first crack between 0.30 and 0.35 % [digitized] |

s = 10⁻⁴ is the value of the deck [calibrated], the largest of the three. With it and
without the history field the first node with damage above 0.9 appears at 0.41 % in
case 1 (0.45 % with s = 10⁻⁶) and at 0.57 % in case 5 (0.69 % with s = 10⁻⁶), against
0.35 % and 0.60 % in the source. A larger slope was not tried: the slope is also a loss
of stiffness at small damage, and at 10⁻⁴ the peak of case 1 has already moved from 76.0
to 73.5 MPa.

The seed runs with s = 10⁻⁴ and 10⁻⁸ of 2026-12-15 were stopped before the degradation
was continued (§3) and left only their progress records; the numbers of the second
table come from those.

## 5. Result

Runs with the settings of the deck (`irreversible = false`, s = 10⁻⁴, twin source
10⁻¹⁶ s⁻¹).

### 5.1 Case 5: tension along the c axis, twin pair

![Case B7d, case 5, 2 µm](../figures/twin/B7d_c5_h2_s4_e16_nh.png)

*Case 5 on the 2 µm mesh. Top: mean stress along the load, twin fraction and crack
length against strain, with the digitized values of the source. Middle: the difference
of the two twin order parameters at the strains of the source's points A to D (0.27,
0.59, 0.80, 1.00 %). Bottom: the damage. Animation:
`figures/twin/B7d_c5_h2_s4_e16_nh.gif`; the 4 µm run: `B7d_c5_h4_s4_e16_nh.png`, `.gif`.*

| quantity | source | 4 µm | 2 µm |
|---|---|---|---|
| stress at 0.10 % | 31.4 MPa | 29.5 | 29.1 |
| stress at 0.20 % | 59.7 MPa | 56.9 | 56.2 |
| peak stress | 69.8 MPa at 0.25 % | 67.4 at 0.245 % | 68.0 at 0.250 % |
| first twin (fraction above 0.03 %) | 0.25 to 0.30 % | 0.255 % | 0.260 % |
| stress at 0.50 % | 3.7 MPa | 17.2 | 15.3 |
| twin fraction at 0.50 % | 5.1 % | 3.5 | 3.4 |
| twin fraction at 1.00 % | 11.1 % | 6.9 | 6.9 |
| first crack (damage above 0.9) | 0.55 to 0.60 % | 0.565 % | 0.420 % |
| crack length at 1.00 % | 11.0 µm | 18.9 | 15.1 |
| stress at 1.00 % | 3.1 MPa | 11.8 | 9.0 |
| inclination of a twin band to the notch line at 1.00 % | 42° | 46° | 47° |
| width of a twin band at 1.00 % | 16 µm | 10.6 µm | 10.5 µm |
| largest twin order parameter at 1.00 % | 1 (color of the bands in Fig. 11(c) of the source) | 0.53 | 0.82 |
| mean twin fraction inside a band at 1.00 % | – | 0.33 | 0.44 |

All source values [digitized]; the band of the runs is one arm of the pair, both
variants together, its width the twinned area over its length (the width of a band that
is twinned completely). The sequence is that of the source: two twin bands grow from
the notch root toward the lower corners, the stress drops when they form, and the crack
starts later at the notch root between the two, with the shield shape of the source's
Fig. 11(b).

Three differences in the twin bands. (1) They are not twinned completely: the order
parameter reaches 0.82 on the 2 µm mesh and 0.53 on the 4 µm mesh at 1 % strain, where
the bands of the source are at 1. The twinned area is the same on both meshes (twin
fraction 6.9 %); on the finer mesh it sits in a narrower, fuller band. With the
gradient coefficient of the deck the half-width of a twin boundary is 3.1 µm [derived],
1.5 elements on the 2 µm mesh, so the bands are not resolved (`docs/21` found that a
result on a twin boundary needs about six linear elements per half-width). (2) Each arm
changes its variant along its length: the variant of the source's band near the notch
root, the other variant in the outer part. In the model plane the transformation
strains of the two variants are nearly the same tensor (their normalized product is
0.992 [derived]: the twin plane of one variant is 3.7° from the conjugate plane of the
other), so with a gradient energy that is isotropic in the plane nothing selects the
variant of a band. The bands of the source keep one variant each. (3) The crack starts
earlier on the finer mesh, at 0.42 % against 0.565 %; the agreement of the 4 µm run with
the 0.55 to 0.60 % of the source does not hold on the finer mesh.

What is not reproduced: after the drop the stress falls from 21 MPa at 0.30 % to 9 MPa
at 1.00 % (2 µm) where the source is at 4 MPa from 0.40 % on, and the twin fraction
grows at about two thirds of the source's rate.
The two belong together. In the source the twins carry most of the strain after the
drop (accumulated twin shear 1.47 % against basal slip 0.66 % [digitized, at the end of
loading]); in these runs slip carries about half. Candidates that were not separated:
the in-plane slip systems of the source (not listed in the paper; the deck uses the
three-dimensional families), the reading of its gradient tensor (which sets the
boundary energy and the boundary width; a coefficient of 5.6 MPa µm² across the twin
plane instead of 84 would give a half-width of 0.8 µm and a preference for the habit
plane of each variant, and would fit the three differences above; PINNACLE's
`gradient_normal` holds one tensor for all components of a variable, so two variants
with different planes need two variables), the mesh (bands not resolved), the elastic
strips (which store
energy that is released into the crystal at the drop), and the slip resistances inside
a twin (the source defines them and does not give their initial values).

### 5.2 Case 1: tension normal to the c axis, no twin

![Case B7d, case 1, 2 µm](../figures/twin/B7d_c1_h2_s4_e16_nh.png)

*Case 1 on the 2 µm mesh. Top: mean stress along the load, twin fraction and crack
length against strain, with the digitized values of the source. Middle: the twin order
parameters (zero). Bottom: the damage at 0.20, 0.33, 0.50 and 0.85 % strain. Animation:
`figures/twin/B7d_c1_h2_s4_e16_nh.gif`; the 4 µm run: `B7d_c1_h4_s4_e16_nh.png`, `.gif`.*

| quantity | source | 4 µm | 2 µm |
|---|---|---|---|
| stress at 0.20 % | 58.3 MPa | 54.0 | 53.4 |
| peak stress | 71.4 MPa at 0.35 % | 73.5 at 0.385 % | 71.7 at 0.415 % |
| stress at 0.50 % | 62.6 MPa | 71.0 | 70.7 |
| twin fraction | 0 | 0 | 0 |
| first crack (damage above 0.9) | 0.30 to 0.35 % | 0.405 % | 0.336 % |
| crack length at 0.50 % | 16.6 µm | 7.5 | 4.1 |
| crack length at 0.70 % | 52.0 µm | 75.7 | 54.1 |
| crack length at 0.85 % | 93.0 µm | 210 | 136 |
| stress at 0.70 % | 39.9 MPa | 7.6 | 7.3 |

All source values [digitized]. No twin forms, as in the source. Up to the peak the run
follows the source: 53.4 against 58.3 MPa at 0.20 % (−8 %), peak 71.7 against 71.4 MPa,
first crack at 0.336 % against 0.30 to 0.35 %. The peak of the run is a plateau: the
stress stays between 69 and 72 MPa from 0.35 to 0.55 %, where the source has fallen to
62.6 MPa at 0.50 %.

After that the run and the source differ in kind. In the source the crack grows
steadily to 93 µm at 0.85 % and the stress falls gradually to 5 MPa. In the run the
crack grows slowly to 19 µm at 0.68 % (source 40 µm at 0.65 %), then runs: 54 µm at
0.70 %, 85 µm at 0.72 %, and the stress falls from 64 MPa at 0.60 % to below 5 MPa at
0.705 %. That the crack length agrees at 0.70 % (54.1 against 52.0 µm) is the crossing
of two different curves. The crack of the run branches into two arms toward the lower
corners about 30 µm below the notch root, with a wide zone of partial damage between
and below them and a band of damage along the lower edge; the source shows one crack
along the notch line.

The run of the crack depends on the seed: on the 2 µm mesh with a slope of 10⁻⁶ instead
of 10⁻⁴ (run `c1_h2_s6_e8_nh`) the first crack is at 0.370 % instead of 0.336 %, the
stress is still 67.8 MPa at 0.70 % and falls to 10.9 MPa at 0.85 %, and the crack is
10.8 and 36.9 µm long at 0.70 and 0.85 %. Neither value of the slope gives the gradual
fall of the source.

### 5.3 Mesh

Case 5 on 4 µm and 2 µm elements: the peak stress (67.4 and 68.0 MPa), the strain of the
first twin (0.255 and 0.260 %) and the twin fraction (6.9 % at 1 % on both) agree within
1 %. The stress after the drop is lower on the finer mesh (17.2 and 15.3 MPa at 0.5 %,
11.8 and 9.0 MPa at 1 %), the first crack is earlier (0.565 and 0.420 %) and the twin
bands are fuller (largest order parameter 0.53 and 0.82). The quantities that depend on
the twin boundary and on the crack are not converged at 2 µm; a 1 µm mesh, the lower end
of the source's range, was not run (about ten hours by the scaling of the two runs).

Case 1 on 4 µm and 2 µm elements: the peak stress is 73.5 and 71.7 MPa, the first crack
at 0.405 and 0.336 %, and the collapse at the same strain (below 5 MPa at 0.707 and
0.705 %). The crack length after the collapse is longer on the coarse mesh (210 and
136 µm at 0.85 %); in both runs it includes the two arms.

### 5.4 Solver

All runs: 200 load steps of 0.05 s, one Newton iteration for displacement, the two twin
fields and damage together, backtracking line search, step cuts on failure. The meshes
have 2,450 (4 µm) and 9,900 (2 µm) elements.

| run | accepted steps | smallest step | Newton iterations (least, most, mean) | wall time, 8 threads |
|---|---|---|---|---|
| case 5, 4 µm | 201 | 0.025 s | 3, 14, 5.9 | 655 s |
| case 5, 2 µm | 204 | 0.025 s | 3, 23, 6.6 | 5,013 s |
| case 1, 4 µm | 202 | 0.025 s | 3, 22, 6.9 | 834 s |
| case 1, 2 µm | 252 | 0.00625 s | 3, 25, 8.4 | 17,218 s (4.8 h) |
| case 1, 2 µm, slope 10⁻⁶, twin source 10⁻⁸ | 241 | 0.0031 s | 3, 23, 8.3 | 15,845 s |

No step failed to converge after its cuts. The cost of case 1 on the 2 µm mesh is in
the steps in which the crack runs. From 4 µm to 2 µm the wall time grows by a factor of
7.7 (case 5) and 21 (case 1) for four times the elements: the sparse direct solve of
the coupled system and, in case 1, the cut steps.

## 6. What was not done

- The stress after the drop and the twin fraction of case 5 are not reproduced, and the
  four candidates of §5.1 were not separated.
- The elastic strips of the source and its rounded slot end are not in the deck.
- Quadratic triangles (the source's elements). PINNACLE has second-order
  quadrilaterals; they were not used here.
- Cases 2 to 4 of the source (inclined c axis) and its polycrystals, in which the
  cracks start where twins meet grain boundaries.
- A mesh finer than 2 µm. The twin boundaries are not resolved at 2 µm, and the first
  crack of case 5 moves with the mesh.
- The seeds on the 2 µm mesh: they were set on 4 µm, and one other pair was run on 2 µm
  for case 1 only (§5.2).
- A gradient energy with its own twin plane per variant (two variables instead of one
  with two components), the reading of the source's tensor that would give thin bands
  of one variant.
- The cause of the sudden run and the branching of the crack of case 1: rate of the
  damage (viscosity), driving energy, boundary conditions at the lower edge and the
  elastic strips were not varied.
- The damage is not bounded. The continued degradation keeps the stiffness positive;
  the nodal damage still leaves the interval beside the crack.
- Without the history field a damage can decrease where the energy falls. How much of
  the damage behind the crack tip heals in these runs was not measured.

## 7. Files

- Deck: `decks/twin/B7d_mg_notched_crystal_twin_pair_crack.i` (case 5, 2 µm; the script
  writes the other case, the other mesh and the seed variants).
- Script: `scripts/twin_b7d_check.py` (stages `deck`, `evaluate`, `compare`).
- Source values: `data/extracted/mg_twin_fracture_hu2026_tables.csv`.
- Figures and animations (`.png` and `.gif` each), named `B7d_c<case>_h<element size>_s<−log
  s>_e<−log twin source>`, `_nh` = no history field: the final runs
  `figures/twin/B7d_c5_h2_s4_e16_nh`, `B7d_c1_h2_s4_e16_nh`, `B7d_c5_h4_s4_e16_nh`,
  `B7d_c1_h4_s4_e16_nh`; the pair of §3 with and without the history field,
  `B7d_c1_h4_s6_e8` and `B7d_c1_h4_s6_e8_nh`; the other slope of §5.2,
  `B7d_c1_h2_s6_e8_nh`. The figures of the other seed runs are written by the script
  and are not in the repository.
- Results (not in the repository): `results/twin/B7d_*`.
