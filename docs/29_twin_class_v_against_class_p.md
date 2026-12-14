# 29. Twinning in the constitutive law against the twin phase field (case A12)

Made 2026-12-14 with PINNACLE branch `feat/twin-boundary-fracture` at ab1213d (Phase 62;
the case uses parts that have not changed since Phases 49, 52 and 54: the twin systems of
`dislocation_density_cp`, `transformation_strain`, `nucleation_inserter`). Case A12 of
`docs/17_twin_boundary_fracture_research_plan.md` §7. Row `twin-A12` of
`docs/run_ledger.md`; command in `docs/reproduce_twin.md` §12.

**Tier (PROJECT_GUIDELINES §5): 2**, own comparison of two model classes of one code on one
crystal and one load, each against the lever rule of the twin. No measurement enters.

The plan posed A12 on the crystal of case A5, the micropillar tests of (prasad 2014
micropillar) and (liu 2017 micropillars), which has not been run: neither paper has been
read in full, so their values are `unavailable`. The comparison is made on the crystal
and the load of case A4 instead, for which the phase-field runs exist.

## 1. Question

The plan names two classes of twin model (`docs/17` §3): class V carries the twin volume
fraction as a state of the crystal-plasticity law at a material point, class P resolves
the twin as an order parameter with a boundary. For the same crystal under the same load:
do the two give the same twin fraction, the same stress, and what does each cost?

## 2. Set-up

Magnesium, pulled along the c axis, no strain in the third direction, to 1.8 % strain at
8.33e-3 /s (the nominal rate of the plate of case A4: 0.5 µm/s on 60 µm).

| run | class | deck (`decks/twin/`) | mesh |
|---|---|---|---|
| V, material point | V | `A12_mg_c_tension_class_v.i` | 2 elements, uniform fields |
| V, plate mesh | V | `A12_mg_c_tension_class_v_plate.i` | 60 × 40 × 1 linear elements (2,400) |
| P, seeded lamella | P | `A4_mg_twin_lamella_thickening.i` (case A4, `docs/20` §3) | 40 × 60 linear elements (2,400) |
| P, nucleation | P | `A4_mg_twin_nucleation_at_boundary.i` (case A4, `docs/20` §4) | 40 × 60 linear elements (2,400) |

The class V decks are the deck of case A3 (`docs/18`) with a monotonic load, the rate
above and both z faces held. The two class P decks are those of case A4, unchanged.

What the classes share and where they differ:

| | class V | class P |
|---|---|---|
| twin system | six `{10-12}` variants of the crystal | variant 1 of the same family |
| strain along c per unit twin fraction | γ_tw m = 0.0643 | ε0_yy = 0.0643 (the same number) |
| elasticity | hexagonal constants of pure Mg, `reported_table` (yaghoobi 2022 detwinning) Table 1 | isotropic, E = 48,490 MPa, ν = 0.2897, `derived` from (hu 2026 microcrack) Table 1 |
| resistance to twinning | critical resolved shear stress 16 MPa, `reported_table` (yaghoobi 2022 detwinning) Table 3; rate law `assumed` | none for a boundary that exists (Allen-Cahn kinetics, mobility `assumed`); a threshold of the driving force for a nucleus, `assumed` |
| what the twin is | a fraction at every point | a lamella with two boundaries |

The shared kinematics gives a lever rule for both: a twin fraction f lengthens the crystal
by 0.0643 f, so f = (strain − elastic strain) / 0.0643. The elastic strain is taken from
the stress of each run with its own elastic constants.

All four runs were made on one machine (this workstation, two threads), one after the
other, by `scripts/twin_a12_check.py`.

## 3. Result

`results/twin/A12_summary.csv`:

| quantity | V, material point | P, seeded lamella | P, nucleation |
|---|---|---|---|
| stress while the twin grows | 35.0 to 36.2 MPa | 2.4 to 5.7 MPa | −50 to −38 MPa (nucleus held) |
| largest stress | 36.2 MPa | 5.7 MPa | 794.7 MPa (before the event) |
| twin fraction at the end of the load | 0.2674 at 1.80 % | 0.3585 at 2.33 % | 0.2732 at 1.72 % |
| lever rule there | 0.2698 | 0.3611 | 0.2792 |
| deviation from the lever rule | −0.9 % | −0.7 % | −2.1 % |
| twin fraction at 1.72 % strain | 0.2557 | 0.2667 | 0.2732 |
| steps | 36 | 80 | 60 |
| wall time | 7.7 s | 141 s | 203 s |

The class V law on the plate mesh gives the stress of the material-point run within
0.03 MPa and its twin fraction within 2e-6, in 400 s. The seeded run starts 33 MPa in
compression in its first step, while the seeded lamella takes its profile; the range of
the table is that of the steps after it.

![A12](../figures/twin/A12_class_v_against_class_p.png)

*Stress against strain along c (left: whole range; middle: below 60 MPa) and twin volume
fraction against strain (right) for the class V law and the two class P runs. The dotted
line is the fraction of a twin that carries all the strain.*

Reading:

1. **Twin fraction.** Each run follows its lever rule within 2.1 %. At one strain
   (1.72 %) the three fractions differ by up to 7 % (0.256, 0.267, 0.273), and the
   difference is the elastic strain: class V carries 36 MPa, the seeded lamella 4 MPa,
   the nucleated one −38 MPa. The classes agree in the kinematics of the twin, as they
   must with the same twin shear and Schmid factor.
2. **Stress.** The classes do not agree, and the reason is in the models, not in the
   numbers. In class V the plateau is the critical resolved shear stress over the Schmid
   factor (16 MPa / 0.499 = 32 MPa) times the rate factor of the flow rule and the effect
   of the held z faces: an input taken from a table. In class P a boundary that exists
   moves under any driving force; the stress during growth is what the mobility needs at
   the applied rate (2 to 6 MPa here) and falls with the rate. A nucleus needs the
   threshold of the nucleation rule, 40 MPa of driving force, which the plate reaches at
   622 MPa; the event comes at 795 MPa (1.26 times the threshold), and after it the
   stress falls below zero while the nucleus is held.
3. **What follows.** Class P as built reproduces where a twin is, on which plane and how
   thick; its stress-strain curve is not that of the crystal until a resistance of the
   boundary (a threshold of the driving force for growth) or a calibrated mobility and
   nucleation rule stand in for the critical resolved shear stress. Class V reproduces
   the stress level and the fraction and says nothing on where the twin is. A measured
   single-crystal curve (cases A5 to A7) can be compared with class V now and with class
   P only after that calibration.
4. **Cost.** As a material point class V takes 7.7 s. On the mesh of the plate it takes
   400 s for 36 steps (11 s per step) against 1.8 and 3.4 s per step of the two class P
   runs. The two are not the same amount of work per element: the class V run is three-
   dimensional (15,006 unknowns, 18 slip and twin systems per point, consistent tangent by
   automatic differentiation in PyTorch), the class P runs are two-dimensional (7,503
   unknowns, one variant, NumPy).

## 4. Limits

- One crystal orientation and one load. For a load along c all six variants of class V
  are driven, class P holds one; a load that favors one variant would be the stricter
  comparison of the stress.
- Class P has isotropic stiffness and small strains, class V hexagonal stiffness and
  finite strains; the elastic strain is below 0.1 % in every run while the twin grows, so
  neither changes the reading.
- The class P values (mobility, barrier, threshold, nucleus size) are demonstration
  values set by the resolution of the 1 µm mesh (`assumed`, `docs/20`); the stress levels
  of class P in the table follow from them and carry no information on magnesium.
- No slip in class P here; the class V law holds slip systems, which stay below their
  resistances for this load.
- Wall times are from one machine under no other load; no repetition.
