# 18. Twin law, first check: magnesium single crystal along the c axis (case A3)

Made 2026-12-12 with PINNACLE branch `feat/twin-boundary-fracture` at b91fd9b (Phases 48 and
49). This is the one case checked before any campaign of Study A
(`docs/17_twin_boundary_fracture_research_plan.md`, §7, case A3, material: Mg as decided by
the author). Three runs, rows `twin-A3-mg` of `docs/run_ledger.md`; commands in
`docs/reproduce_twin.md`; how the case is set up in `docs/workflow_twin.md`.

**Tier (PROJECT_GUIDELINES §5): 2**, agreement with an independent closed form. Nothing here
is compared with a measurement; the material values come from a measured and calibrated
polycrystal model, the load case does not.

## 1. Case

A 2 x 1 x 1 mm bar of one Mg crystal, c axis along the bar, two elements, displacement
control at a strain rate of 1e-3 /s in steps of 5e-4 strain; backward-Euler state update,
consistent tangent, PyTorch on the CPU, float64.

| deck (`decks/twin/`) | load |
|---|---|
| `A3_mg_c_tension_cycle.i` | tension to 1 %, return to zero strain |
| `A3_mg_c_compression.i` | compression to 0.5 % |
| `A3_mg_c_tension_cycle_nucleation.i` | as the first, with the nucleation resistance of the source |

Material values (`data/extracted/mg4al_yaghoobi2022_tables.csv`):

| quantity | value | provenance |
|---|---|---|
| C11, C12, C13, C33, C44 | 59,400, 25,610, 21,440, 61,600, 16,400 MPa | `reported_table`, (yaghoobi 2022 detwinning) Table 1 (pure Mg) |
| initial slip resistance, basal / prismatic / pyramidal <c+a> | 5 / 45 / 70 MPa | `reported_table`, Table 3 (Mg-4Al, calibrated there) |
| twin growth and detwinning resistance | 16 MPa | `reported_table`, Table 3 (operations B, C, D) |
| twin nucleation resistance, fraction at which it is gone | 21 MPa, 0.005 | `reported_table` (operation A), `reported_text` (f0) |
| c/a | 1.624 | `assumed` (pure Mg); gives the twin shear 0.1289, the source states 0.129 |
| reference rate, rate exponent | 1e-3 /s, 20 | `assumed`; the source model is rate independent |
| slip hardening | none | `assumed`; the Voce hardening of Table 3 is not the hardening law of `dislocation_density_cp` |

The meaning of the nucleation pair differs from the source. There, operation A is the
resistance of a twin-free grain and f0 a parameter of its twinning rule; here the resistance
of each variant falls linearly from 21 to 16 MPa while its fraction grows to 0.005. The
values are taken over, the rule is PINNACLE's (ADR 0068).

## 2. Closed form

With the Schmid factor `m = 0.4990` of the six `{10-12}` variants for a load along c, the twin
shear `gamma_tw = 0.1289`, the modulus along c `E_c = C33 - 2 C13^2 / (C11 + C12) = 50,785 MPa`
and the plastic strain rate shared equally by the six variants:

- plateau stress `sigma = (tau_tw / m) (eps_dot / (6 m gamma0))^(1/n) (1 - f)^(-1/n)`,
  30.37 MPa at `f = 0`;
- twin fraction `f = (ln(1 + eps) - sigma / E_c) / (gamma_tw m)`;
- with the nucleation resistance, a peak below `(21 / 16)` of the plateau at `f = 0`, 39.84 MPa
  (an upper bound: the resistance falls as soon as the fraction grows);
- compression along c: no twinning.

## 3. Result

`results/twin/A3_summary.csv`, written by `scripts/twin_a3_check.py`:

| deck | quantity | PINNACLE | closed form | deviation |
|---|---|---|---|---|
| tension cycle | stress at 0.5 % | 30.483 MPa | 30.463 MPa | +0.07 % |
| tension cycle | twin fraction at 0.5 % | 0.06824 | 0.06821 | +0.04 % |
| tension cycle | stress at 1 % | 30.607 MPa | 30.595 MPa | +0.04 % |
| tension cycle | twin fraction at 1 % | 0.14537 | 0.14532 | +0.03 % |
| tension cycle | stress at 0.5 % on the return | -30.32 MPa | -30.36 MPa | -0.12 % |
| tension cycle | twin fraction at the end of the return | 0.0099 | 0 at zero plastic strain | see below |
| compression | largest twin fraction | 0 | 0 | exact |
| compression | stress at -0.2 % | -101.16 MPa | -101.67 MPa (elastic) | -0.5 % |
| compression | flow stress at -0.5 % | -160.7 MPa | not derived | |
| nucleation | stress and twin fraction at 0.5 % and 1 % | as the tension cycle to four digits | | |
| nucleation | peak stress, steps of 5e-4 | 37.38 MPa | below 39.84 MPa | -6.2 % |
| nucleation | peak stress, steps of 6.25e-5 (first 0.2 % only) | 39.04 MPa | below 39.84 MPa | -2.0 % |

![Stress and twin fraction against strain](../figures/twin/A3_mg_c_axis.png)

Reading:

- The plateau and the twin fraction follow the closed form to about one part in a thousand.
  Three Newton iterations per step; no cutback.
- On the return the twins shrink at the same stress in the opposite sense. At zero total
  strain the bar is at -32 MPa, so the plastic strain is +0.06 % and a fraction of 0.0099
  remains; the closed form for that plastic strain is 0.0098. The fraction never becomes
  negative.
- Compression along c stays elastic to 0.25 % (126 MPa) and then yields by pyramidal <c+a>
  slip, the only family with a resolved stress: 160.7 MPa at 0.5 %, constant to 0.1 % over the
  last two steps. Against 30.5 MPa in tension this is the tension-compression asymmetry of a
  twinning crystal, a factor of 5.3 in the flow stress.
- The nucleation peak depends on the load step, because the resistance falls within the step
  in which twinning starts: 37.4 MPa with steps of 5e-4, 39.0 MPa with steps of 6.25e-5. After
  the peak the curve joins the plateau of the first deck within 0.15 % strain. In a field
  solve this softening localizes twinning into bands; with two elements it does not show.

## 4. What this does and does not establish

Established: the implementation of twin systems, the twin fraction, detwinning, hexagonal
elasticity and per-family slip strengths reproduces the closed form of its own law in a
finite-strain field solve.

Not established: agreement with any measurement. The measured case of the same source, an
extruded Mg-4Al polycrystal compressed to a strain of -0.0186 and reloaded (case A7), needs

1. the texture and grain map of the source (its data set is at Materials Commons,
   doi:10.13011/m3-9qka-t722, not retrieved; the stress-strain curve, Fig. 4, and the twin
   fraction curve, Fig. 5, are not digitized);
2. slip hardening: the source uses a Voce law per family; `dislocation_density_cp` has
   Kocks-Mecking storage and recovery, so `family_k1` and `family_k2` have to be calibrated,
   which is a multi-run campaign;
3. the statement of the limit that the lattice of the twinned volume is not reoriented, which
   matters after the reload, when the source reports detwinning from about 22 % to about 18 %
   twin area fraction and a tensile stress of 107 MPa at about zero strain.

These are decisions of the author (FINDINGS, section of 2026-12-12).
