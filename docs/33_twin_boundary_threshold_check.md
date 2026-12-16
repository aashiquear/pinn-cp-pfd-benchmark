# 33. A twin boundary that moves only above a stress (cases A2b and A12b)

Made 2026-12-14 with PINNACLE branch `feat/twin-boundary-fracture` at f8bc34f on
the workstation. This document belongs to
`docs/17_twin_boundary_fracture_research_plan.md` §7 (cases A2b and A12b, item 27) and
follows `docs/20_twin_phase_field_check.md` (case A2, the viscous law) and
`docs/29_twin_class_v_against_class_p.md` (case A12).

**State: run** (ledger rows `twin-A2b-threshold`, `twin-A12b-threshold`). Steps:
`docs/reproduce_twin.md` §15.

**Tier (PROJECT_GUIDELINES §5): 2** for both cases. Case A2b: agreement with independent
closed forms of the strip; all values of its decks are `assumed` (a verification case in
dimensionless units). Case A12b: two model classes of one code against each other; the
threshold is a `reported_table` value of a calibrated model, not a measured datum.

## 1. Question

In the phase-field twin model of Parts VI and VII a twin boundary has no resistance to
motion: the order parameter follows the Allen-Cahn law, in which the boundary speed is
in proportion to the driving force, and any resolved shear stress moves it. Is that a
defect of the implementation or of the model, is there a model in the literature that
has the resistance, and does it work in PINNACLE?

## 2. Answer on the model

The absence of a threshold is a property of the model class. The Allen-Cahn (time-dependent
Ginzburg-Landau) law is the gradient flow of the free energy with the viscous dissipation
potential (dη/dt)² / (2L). The phase-field twin models this study follows use it in that
form: (liu 2018 integrated) and (liu 2019 precipitates) (the latter read in full text
through the literature tool: evolution law without a threshold, parameters in its Table
A.1), (amirian 2022 evolution) (mobility from molecular dynamics, no threshold), and
(hu 2026 microcrack). A resistance appears in those models only through what stands in
the way of the boundary: a precipitate, a grain boundary, slip that must accommodate the
twin shear.

A model with an intrinsic threshold exists for displacive transformations: the
dissipation potential gets a rate-independent part,

    D(dη/dt) = f_c |dη/dt| + (dη/dt)² / (2L),        dη/dt = L (F − f_c s),

with F = −δΨ/δη the driving force and s the sign of the rate (any value between −1 and 1
at rest), in (tuma 2018 rateindependent) and, with a micromorphic regularization of the
non-smooth term, in (rezaeehajidehi 2021 micromorphic). Of the first only the
bibliographic record was available here, of the second the abstract; the statement
above is their title and abstract content, not a reading of their equations.

For a planar boundary of a twin with shear γ under the resolved shear stress τ the
driving force per area of boundary is γτ and the resistance f_c, so that

    τ_c = f_c / γ,        v = 6 L δ (γ|τ| − f_c)   for |τ| > τ_c,   v = 0 otherwise

(δ the half-width of the boundary; the factor 6 L δ is that of the viscous law of case
A2). This is the piece T7 of the plan: PINNACLE Phase 65 (ADR 0083), kernel
`ac_dissipation_threshold` with `threshold` f_c, `mobility` L and `rate_scale`, the rate
over which the sign is smoothed so that the block Newton solve has a tangent.

## 3. Set-up

The strip of case A2: height H = 1, shear modulus μ = 1, twin shear γ = 0.1, twin
thickness at the start T0 = 0.3, L = 10, δ = 0.02, 200 elements across the height
(δ/4), time step 2, second-order backward differences. Threshold f_c = 0.001:
τ_c = 0.01. The stress in the strip is uniform, τ = μ (U − γT) / H, with U the
displacement of the top face and T the transformed thickness (integral of
h(η) = 3η² − 2η³ over the height).

Held load (`decks/twin/A2b_twin_boundary_threshold_strip.i` and variants written by the
script). With the threshold the closed form of case A2 keeps its relaxation time and
changes its limit:

    T(t) = T∞ − (T∞ − T0) exp(−t / t_r),   T∞ = (U ∓ τ_c H / μ) / γ,   t_r = H / (6 L δ μ γ²) = 83.3

(minus for growth, plus for the way back).

Load cycle (`decks/twin/A2b_twin_boundary_threshold_cycle.i`): U from 0.03 (no stress)
up to 0.06, down to 0, up to 0.06, at |dU/dt| = 2 × 10⁻⁵; time step 10, `rate_scale`
10⁻⁶. While the boundary moves, dT/dt = (dU/dt)/γ and the stress stays at ±(τ_c + τ_v),
τ_v = (dU/dt) / (6 L δ γ²) = 0.00167 (the viscous part at this rate).

## 4. Results

![Case A2b](../figures/twin/A2b_twin_boundary_threshold.png)

*Figure 1. (a) Transformed thickness under held loads, with and without the threshold,
against the closed forms. (b) Growth under U = 0.05: difference to the closed form for
three values of `rate_scale`. (c) Load cycle: shear stress against top displacement,
with ±τ_c and ±(τ_c + τ_v).*

Table 1. Held load, state at t = 120 (transformed thickness; `rate_scale` 10⁻⁵ unless
stated).

| case | closed form | PINNACLE | difference | Newton iterations, largest |
| --- | --- | --- | --- | --- |
| growth, U = 0.05, viscous law (case A2) | 0.45261 | 0.45263 | 0.00002 | 4 |
| growth, U = 0.05, threshold | 0.37631 | 0.37642 | 0.00011 (0.15 % of the distance moved) | 12 |
| the same, `rate_scale` 10⁻⁴ | 0.37631 | 0.37700 | 0.00070 | 7 |
| the same, `rate_scale` 10⁻⁶ | 0.37631 | 0.37581 | −0.00050 | 17 |
| way back, U = 0, threshold | 0.14739 | 0.14731 | −0.00007 (0.05 %) | 12 |
| inside the band, U = 0.035 (τ = 0.005), threshold | 0.30000 | 0.30009 | 0.00009 | 5 |
| U = 0.035, viscous law | 0.33815 | 0.33818 | 0.00002 | 4 |

Table 2. Load cycle.

| quantity | closed form | PINNACLE |
| --- | --- | --- |
| stress while the boundary moves forward, first loading | 0.011667 | 0.011661 |
| stress while the boundary moves back | −0.011667 | −0.011652 |
| stress while the boundary moves forward, second loading | 0.011667 | 0.011662 |
| height of the loop of stress against displacement | 0.023333 | 0.023314 |
| slope of stress against displacement inside the band | 1 (= μ/H) | 1.0001 |
| change of the thickness while the stress crosses the band | 0 | 0.00002 |
| transformed thickness at the first turn, U = 0.06 | 0.48333 | 0.48338 |
| transformed thickness at the second turn, U = 0 | 0.11667 | 0.11524 |
| way back after the second turn, while the viscous stress relaxes | 0.00511 | 0.00836 |

750 steps, none without convergence, at most 11 Newton iterations; 142 s on 2 threads.
The held-load runs take 7 s (viscous) to 18 s (`rate_scale` 10⁻⁶).

## 5. Case A12b: the threshold of class V on the lamella plate

Case A12 (`docs/29`) compared the twin phase field (class P: the seeded lamella of case
A4, pulled along the c axis) with twinning in the constitutive law (class V) and found
the same twin fraction and a different stress: 35.0 to 36.2 MPa in class V, which carries
the critical resolved shear stress of twin growth, against 2.4 to 5.7 MPa in class P.
Here the plate of case A4 is run with the threshold of class V as a driving force,

    f_c = τ_growth γ_tw = 16 MPa × 0.1289 = 2.063 MPa,

with 16 MPa `reported_table` (yaghoobi 2022 detwinning) Table 3 (twin growth and
detwinning, calibrated there for Mg-4Al) and the twin shear `derived` from c/a = 1.624
(`decks/twin/A12b_mg_twin_lamella_threshold.i`; `rate_scale` 10⁻³ 1/s `assumed`;
backtracking line search in the Newton solve, without which the first step does not
converge). All else is the deck of case A4: 2,400 elements of 1 µm, half-width of the
boundary 1.5 µm, 80 steps of 0.05 s, the elongation rising for 3 s and held for 1 s.

![Case A12b](../figures/twin/A12b_class_p_threshold.png)

*Figure 2. Stress along c and twin fraction against strain: class V (case A12), class P
with the viscous law (case A4) and class P with the threshold.*

Table 3. Case A12b.

| quantity | class V | class P, viscous law | class P, threshold |
| --- | --- | --- | --- |
| stress along c at the threshold, τ_growth / m (m = 0.499) | 32.1 MPa | none | 32.1 MPa |
| stress over the last 0.3 % of strain of the ramp | 36.2 MPa (end of its run) | 2.4 to 5.7 MPa | 32.5 MPa |
| stress at the end of the ramp | 36.2 MPa | 5.7 MPa | 33.9 MPa |
| stress at the strain of comparison, 1.8 % | 36.2 MPa | 3.3 MPa | 29.6 MPa (still rising) |
| twin fraction at that strain | 0.267 | 0.278 | 0.270 |
| twin fraction at the end of the ramp (lever rule of the run) | - | 0.358 (0.361) | 0.342 (0.353) |
| stress after the hold of 1 s | - | 3.3 MPa | 27.4 MPa |
| Newton iterations, largest; wall time | - | - | 27; 424 s on 2 threads |

With the threshold the phase-field plate carries the stress of twin growth: 32.5 MPa
while the lamella thickens, 1.3 % above τ_growth / m, where the viscous law carries a
tenth of it. The remaining difference to class V (36.2 MPa) is the rate factor of the
flow rule of class V (`docs/29` §3), which the phase field has as its own viscous part
(1.8 MPa at the end of the ramp). The twin fraction at equal strain moves from 0.278 to
0.270, toward the 0.267 of class V, because the elastic strain is now the same. In the
hold the stress falls to 27.4 MPa, 15 % below the threshold stress: the rearrangement
of the boundary profile of finding 3 below and the creep of the smoothed sign are both
in that number and have not been separated; the boundary of this plate is resolved by
1.5 elements per half-width against 4 in the strip.

## 6. Findings

1. **The threshold works as the closed forms say.** With f_c = γτ_c the boundary stops
   with the stress τ_c left in the strip, moves back only below −τ_c, and does not move
   at all for a stress inside the band, where the viscous law moves it by 0.038 of
   the strip height in the same time. In the cycle the stress while the boundary moves is
   τ_c + τ_v to 0.05 % in growth and to 0.13 % on the way back, and the loop has the
   height 2(τ_c + τ_v). The viscous law alone
   gives a loop of 2τ_v at this rate and none in the limit of slow loading: the
   hysteresis of twinning and detwinning needs the rate-independent term.
2. **`rate_scale` has a best range.** A large value lets the boundary creep below the
   threshold (the difference to the closed form grows in time, Figure 1b; in a held run of
   600 time units the thickness passes the limit 0.4 and reaches 0.4135 with 10⁻⁴,
   0.4032 with 10⁻⁵, 0.4005 with 10⁻⁶: trial runs of the PINNACLE phase, not repeated
   here). A small value costs Newton iterations (17 instead of 7) and makes the result
   sensitive to the mesh: on 100 elements (δ/2) the boundary of the way back lies at
   0.14696 with 10⁻⁵ and at 0.14931 with 10⁻⁶, because a sharp sign lets the grid pin
   the boundary. The rule used here: `rate_scale` times the length of the run about
   0.001 to 0.01, and the mesh of the viscous run (δ/4) or finer.
3. **The profile changes shape between moving and standing.** The threshold acts at
   every point of the boundary profile, not on the boundary as a whole. Behind a moving
   boundary a tail stays where the local driving force is below f_c, and after a reversal
   the profile first rearranges. The transformed thickness at the second turn of the
   cycle is 0.0014 below the sharp-interface value and the boundary then moves 0.0033
   further back than the relaxation of the viscous stress accounts for (Table 2, last two
   rows); together 1.3 % of the distance moved in a half cycle, the size of a stress of
   0.05 τ_c. The stress plateaus are not affected. The mean of η is not a measure of the
   twin thickness under this law (way back: 0.14743 against 0.14731 for the integral of
   h and 0.14730 for the place of η = 1/2).
4. **What is not covered.** The treatment is a smoothing of the sign, not the augmented
   Lagrangian of the cited work. The threshold is one constant: no dependence on place
   (precipitates, grain boundaries), on the direction of motion (growth against
   detwinning) or on history. No measured value has entered: the calibration of f_c to
   a measured stress-strain curve is the work of case A7; the stress plateau of a twin
   that crosses a row of precipitates is case A13 (`docs/17` item 27).

## 7. Files

- Decks: `decks/twin/A2b_twin_boundary_threshold_strip.i`,
  `decks/twin/A2b_twin_boundary_threshold_cycle.i`,
  `decks/twin/A12b_mg_twin_lamella_threshold.i`; variants `results/twin/A2b_*.i`
  (written by the script; not in the repository).
- Scripts: `scripts/twin_threshold_check.py`, `scripts/twin_a12b_check.py` (needs the
  runs of `scripts/twin_a12_check.py`).
- Results: `results/twin/A2b_summary.csv`, `results/twin/A2b_cycle.csv`,
  `results/twin/A2b_wall.json`, `results/twin/A12b_summary.csv` (not in the repository);
  figures `figures/twin/A2b_twin_boundary_threshold.png`,
  `figures/twin/A12b_class_p_threshold.png`.
