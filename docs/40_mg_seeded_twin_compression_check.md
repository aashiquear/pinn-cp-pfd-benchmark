# 40. One twin that grows out of a nucleus in a Mg crystal under compression (case A4c)

Made 2026-12-15 and 2026-12-16 with PINNACLE branch `feat/twin-boundary-fracture` at
5332ae7 (Phase 71; the keys `gradient_normal` and `gradient_coefficient_normal` of
`ac_interface` were made for this case, ADR 0087). This document belongs to
`docs/17_twin_boundary_fracture_research_plan.md`, §7 (case A4) and item 31.

**State: run** on the compute host (three runs); ledger row `twin-A4c-seeded-twin`;
commands in `docs/reproduce_twin.md` §23.

**Tier (PROJECT_GUIDELINES §5):** tier 3, a comparison with the published phase-field
simulation of (liu 2018 integrated), single-crystal example, with the differences of §2.
What agrees: the stress while the twin thickens, 3.2 MPa against 1.8 to 4.2 MPa
[digitized] with the second of two readings of the source's mobility, and the growth of
the twin fraction with strain, 15.0 per unit strain against 15.5 [derived from the twin
shear]. What does not: the peak of the stress before the twin crosses the crystal, 64 to
71 MPa at 0.29 to 0.32 % strain against 46 MPa at 0.10 % [reported_text, digitized]. Tier
2 beside it: the stress while the twin thickens against a closed form of two flat
boundaries, 12 to 13 % below it.

## 1. Question

Case A4 of the plan asks for one twin that nucleates, crosses a crystal and thickens, with
a published simulation to compare with. The source compresses a periodic cube of 50 µm of
pure Mg normal to its c axis at 10⁻³ s⁻¹, inserts a nucleus of 2 × 2 × 2 elements when the
resolved shear stress on the twin system is 17 MPa (applied stress 34 MPa), and reports
the applied stress against strain: a peak of 46 MPa, a drop, and a low level without
hardening until the crystal is twinned at 6.5 % strain. Three numbers of that curve can be
checked: the peak, the level while the twin thickens, and the rate of the twin fraction.

## 2. The model of the source and what was carried over

The source's twin field has a double-obstacle potential; PINNACLE's `ac_bulk` has a double
well. The two are matched on the three numbers of a flat boundary that set its motion.

| quantity | source (double obstacle: energy κ\|∇φ\|² + Δf φ(1 − φ)) | this deck (double well of height W/16, half-width ℓ) |
|---|---|---|
| Δf, l₀, κ across the twin plane | 17.7 MPa, 1 µm, Δf l₀² = 17.7 MPa µm² [reported_table] | |
| boundary energy | (π/4) √(κ Δf) = 13.9 J/m² [derived] | W ℓ / 3 = 13.9 J/m² with W = 53.1 MPa |
| boundary width | π √(κ/Δf) = 3.14 µm [derived] | 4 ℓ = 3.14 µm, ℓ = 0.785 µm |
| speed per unit of driving force | 2 κ M / energy = 0.718 µm/(s MPa) with M = 5/Δf = 0.282 /(MPa s) [derived] | 6 ℓ L = 0.718 µm/(s MPa), L = 0.1525 /(MPa s) |
| gradient coefficient along the twin plane | 20 times the one across it [reported_table] | the same (`gradient_normal`, `gradient_coefficient_normal`) |

**Two readings of the mobility.** Table 1 of the source gives "M/Δf = 5 s⁻¹", which is not
consistent in units; the reading M Δf = 5 s⁻¹ gives M = 0.282 /(MPa s). Between Eq. (8)
(the energy) and Eq. (10) (the evolution equation) of the source a factor of two in the
gradient term can be read either way. The mobility of the flat boundary is therefore known
to a factor of about two. Both readings were run: `mobility = 0.1525` and `0.305`.

**Other differences from the source.** Plane strain and small strain on a plate of 60 ×
40 µm with free upper and lower edges, where the source is three-dimensional, periodic and
at finite strain; isotropic elastic constants derived from the five reported ones (E =
43,000 MPa, ν = 0.296); no slip (the resolved stress on the basal plane is zero in this
orientation). The nucleus is a square of 2 × 2 µm in the center, set to η = 1 at an
applied stress of 34 MPa and held for the rest of the run [assumed: the source does not
give the value it sets, for how long, or what keeps its nucleus from shrinking]. The
nucleus is 0.17 % of the plate, 0.0064 % of the cube in the source.

**Mesh.** 75 × 50 elements of 0.8 µm; every element through which the twin boundary passes
and two rings around it are divided 3 × 3 during the run (0.27 µm, three elements on the
half-width of the boundary) and become one element again once the boundary has left
(`dynamic_refinement`, `docs/32`).

**Closed form for the plate [derived].** After the band has crossed the plate, its two
boundaries of length 40/cos 43.2° = 54.9 µm move apart. A twinned plate has a strain of
0.129 × 0.499 = 0.0644, so at 10⁻³ s⁻¹ the twin area grows by 2,400 × 10⁻³/0.0644 µm²/s and
each boundary moves at 0.339 µm/s. The driving force is 0.339/0.718 = 0.472 MPa = 0.129 τ,
τ = 3.66 MPa, and the applied stress is τ/0.499 = 7.3 MPa for the first reading of the
mobility and 3.7 MPa for the second. The same estimate for the cube of the source gives
6.1 and 3.1 MPa.

## 3. Result

![Applied stress and twin fraction against strain, and the twin field at four strains](../figures/twin/A4c_mg_seeded_twin_compression.png)

Animation of the twin field with the stress curve:
`figures/twin/A4c_mg_seeded_twin_compression.gif`.

| quantity | first reading (L = 0.1525) | second reading (L = 0.305) | source |
|---|---|---|---|
| applied stress when the nucleus is set, MPa | 34 (set) | 34 (set) | 34 [reported_text] |
| peak of the applied stress, MPa | 71.0 | 63.7 | 46 [reported_text] |
| strain at the peak, % | 0.315 | 0.293 | 0.10 [digitized] |
| lowest stress after the peak, MPa | 1.3 at 0.66 % | −2.0 at 0.65 % | first trough 2.0 at 0.42 % [digitized] |
| mean stress over the last 0.3 % of strain, MPa | 6.44 | 3.21 | 1.8 to 4.2, oscillating [digitized] |
| closed form of two flat boundaries, MPa | 7.36 | 3.68 | 6.1 / 3.1 (cube, the two readings) [derived] |
| twin area fraction at 1.5 % strain | 0.229 | 0.230 | |
| strain / 0.0644 at 1.5 % | 0.233 | 0.233 | |
| rate of the twin fraction after the drop, per unit strain | 15.0 | 15.0 | 15.5 = 1/0.0644 [derived] |
| wall time, s (compute host, 5 threads) | 3,250 | 3,021 | |

What the runs show:

1. **The level while the twin thickens is set by the mobility and the strain rate, and the
   second reading of the mobility gives the level of the source.** The two runs stand 12
   and 13 % below their closed form (6.44 against 7.36 MPa, 3.21 against 3.68 MPa): the
   boundaries are not straight to the free edges, and part of the strain rate is elastic.
   The source oscillates between 1.8 and 4.2 MPa; its cube would stand at 6.1 MPa by the
   first reading and at 3.1 MPa by the second. The second reading is the one consistent
   with the source's own curve. This selects one number with one observation; it is not an
   independent agreement.
2. **The twin fraction grows as the twin shear demands.** After the drop the area fraction
   rises by 15.0 per unit strain in both runs, 3.4 % below 1/0.0644: the rest of the
   strain rate is elastic while the stress still changes.
3. **The peak is not that of the source.** When the nucleus is set at 34 MPa, a band of
   small order parameter (η below 0.2) runs across the plate within 0.02 % strain and the
   stress falls to 1 to 5 MPa. This band does not thicken: its order parameter stays
   small, the stress rises again along the elastic line to 64 to 71 MPa, and only then does
   the order parameter in the band reach 1 and the stress fall to the thickening level.
   The source shows the same two stages (a thin plate with φ far below 0.5 up to 0.5 %
   strain, then thickening) but no drop at the nucleus and a peak of 46 MPa at 0.10 %. The
   stress at which a band of small order parameter turns into a twin depends on the
   potential between η = 0 and the barrier (double well here, double obstacle in the
   source), on the size of the nucleus relative to the body, and on how the source holds
   its nucleus, which it does not report. No parameter was varied to move the peak.
4. **The first run** (square plate of 40 µm on 50 × 50 elements, a round nucleus of radius 1.6 µm present from the start as the initial field, gray curve)
   shows why the plate is longer than high: on the square the band runs from corner to
   corner, the loaded faces stop its thickening, and the stress rises again (20.7 MPa over
   the last 0.3 % of strain against 4.9 MPa by the closed form). The nucleus from the
   start also loads the plate in tension at zero strain (−46 MPa at the first step). The
   configuration of this run is kept in the `summary.json` of its result folder.
5. **Solver:** both runs of the 60 × 40 µm plate ended with exit code 0 after 754 steps;
   the step of 0.02 s was cut only where the nucleus is set (down to 0.0003 s at
   t = 0.72 s).

## 4. What was not done

- **The resolved shear stress around the twin tip** (30 MPa far ahead, 37 MPa at the tip,
  15 MPa of back stress at 0.12 % strain in the source) was not compared: at that strain
  the band of this run has already crossed the plate, so there is no tip to evaluate.
- **A double-obstacle potential** is not in PINNACLE; with it the comparison of the peak
  would be like for like. Not implemented.
- **Three dimensions, periodicity, finite strain, the slip law of the source:** not run.
- **The oscillation of the source's plateau** (period 0.126 % strain, close to one element
  layer of its mesh) is not in these runs; the refined mesh moves with the boundary.
- **Cases A10 and A13** of the plan (`docs/17` §7) were not run.

Accuracy statement for the report: case A4c is a tier 3 comparison in which the stress
while the twin thickens (3.2 MPa against 1.8 to 4.2 MPa digitized, with the mobility
reading selected by this number) and the rate of the twin fraction (3.4 % below the
kinematic value) agree with the source, and the peak stress before the twin crosses the
crystal does not (64 MPa against 46 MPa, at three times the strain).

## 5. Files

| what | where |
|---|---|
| deck (first reading of the mobility) | `decks/twin/A4c_mg_seeded_twin_compression.i` |
| second reading | written to `results/twin/A4c/` by the commands of `docs/reproduce_twin.md` §23 |
| first run | earlier state of the deck; configuration in `summary.json` of its result folder (`docs/reproduce_twin.md` §23) |
| evaluation, figure, animation | `scripts/twin_a4c_check.py` |
| values read from the source | `data/extracted/mg_twin_liu2018_tables.csv` |
| figure, animation | `figures/twin/A4c_mg_seeded_twin_compression.png`, `.gif` |
| results (not in the repository) | `results/twin/A4c_mg_seeded_twin_compression`, `A4c_mobility_2`, `A4c_first_square_plate` |
