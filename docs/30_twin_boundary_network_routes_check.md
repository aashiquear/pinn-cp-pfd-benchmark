# 30. The twin boundary at rest on the network routes (case A1, PINN and PINN+FEM)

Made 2026-12-14 with PINNACLE branch `feat/twin-boundary-fracture` at ab1213d (the case
uses executioners that the branch did not change: `pf_pinn_stationary`,
`pf_pinn_fem_hybrid`, PINNACLE ADR 0037 and 0045). Route 2 of
`docs/17_twin_boundary_fracture_research_plan.md` §9 names "PINN for A1" among its
solution routes. Row `twin-A1-network` of `docs/run_ledger.md`; command in
`docs/reproduce_twin.md` §13.

**Tier (PROJECT_GUIDELINES §5): 2**, the closed form of the boundary of the double-well
energy, as for the FE run of case A1 (`docs/24` §2).

## 1. Question

The twin field of this study is solved on the FE route only. Which part of it can the
network routes of PINNACLE take as they are, and what do they give for the three numbers
every twin run rests on: profile, width and energy of the boundary?

## 2. Set-up

A twin boundary at rest in the strip of case A1 is free of stress, so the transformation
strain and the displacement drop out and the order parameter is the stationary state of
the double-well energy on a line (W = 1, κ = 8e-4, δ = 0.02; dimensionless, `assumed`,
as case A1). Line of length 1, twin value at x = 0 and parent value at x = 1, 200 linear
elements (four per half-width δ), the profile seeded at x = 0.3 with twice its
equilibrium width.

| route | deck (`decks/twin/`) | what is solved |
|---|---|---|
| PINN | `A1_twin_boundary_at_rest_pinn.i` | a network (3 layers of 32 neurons, tanh) fitted to the seeded profile (2,000 Adam epochs), then trained on the stationary residual at 400 points (200 L-BFGS iterations) |
| PINN+FEM | `A1_twin_boundary_at_rest_pinn_fem.i` | the same network with 30 L-BFGS iterations as the starting state of Newton on the FE equations (one implicit step far longer than any relaxation time) |
| FE (for comparison) | `A1_twin_boundary_at_rest.i`, `docs/24` §2 | the transient of the strip with the displacement, 120 steps |

Each network deck was run for three seeds of the network (seed 0 is the deck). The
network settings are those of PINNACLE's stationary examples; none was tuned.

## 3. Result

`results/twin/A1_network_summary.csv`, written by
`scripts/twin_boundary_rest_network_check.py`. Workstation, two threads, PyTorch on the
CPU, float64.

| quantity | closed form | FE (`docs/24`) | PINN, seeds 0 / 1 / 2 | PINN+FEM, seeds 0 / 1 / 2 |
|---|---|---|---|---|
| largest difference of the profile | 0 | 1.4e-4 | 1.1e-4 / 2.9e-4 / 4.1e-4 | 1.8e-4 / 1.9e-4 / 1.8e-4 |
| width between η = 0.9 and η = 0.1 | 0.087889 | +0.12 % | +0.24 % / +0.17 % / +0.23 % | +0.19 % / +0.11 % / +0.14 % |
| energy per unit area | 6.6667e-3 | +0.054 % | +0.052 % / +0.052 % / +0.052 % | +0.052 % / +0.052 % / +0.052 % |
| position of the boundary (seeded at 0.3) | any | 0.30000 | 0.352 / 0.319 / 0.330 | 0.352 / 0.319 / 0.330 |
| wall time | | 3 s (host, 4 threads) | 9.9 / 9.0 / 8.0 s | 8.6 / 7.5 / 6.7 s |

![A1 on the network routes](../figures/twin/A1_twin_boundary_at_rest_network.png)

*Left: seeded profile (dotted), closed form (line), the network (circles) and the network
followed by Newton (squares), seed 0. Middle: difference from the closed form around the
boundary, three seeds per route. Right: width and energy against the closed form, three
seeds per route. The case has no stress-strain curve: the boundary is free of stress.*

Reading:

1. **Profile, width and energy are those of the closed form on both routes.** The
   network alone gives the profile within 1.1e-4 to 4.1e-4 of the step of η, depending on
   the seed; followed by Newton it gives 1.8e-4 to 1.9e-4 for every seed, which is the
   error of four linear elements per half-width (the FE transient: 1.4e-4). The energy
   is 0.052 % high in all six runs, as in the FE run (0.054 %): it is evaluated on the
   same 200 elements.
2. **The position is not that of the seeded profile.** The boundary ends 0.019 to 0.052
   (1 to 2.6 half-widths) beyond the seeded place, toward the parent, in a different
   place for each seed. The stationary problem does not fix it: a boundary far from both
   ends is in equilibrium anywhere, and the path of an optimizer from the seeded profile
   to a stationary one is not the relaxation in time, which keeps the boundary at
   0.30000 (the FE run). Newton after the network keeps the place the network left
   (the same to 3e-6). Why the shift has the same sign for the three seeds was not
   examined.
3. **Cost.** 7 to 10 s per run against 3 s of the FE transient with the displacement.

What this means for the study: a network gives the shape of a twin boundary, not its
place. Where a twin is depends on the history of the load (the elongation the plate has
taken), which a stationary residual does not hold. The network routes are therefore a
check of the boundary model and a starting state for Newton, not a route for the twin
runs of cases A2, A4 and B7.

## 4. Limits

- The Allen-Cahn part alone. The coupled solve of the displacement and the order
  parameter (`stress_divergence` with `eigenstrain`, `ac_transformation_driving`) has
  no network route in PINNACLE: `pf_pinn_stationary` and the transient `pf_pinn` train
  one order-parameter field, and a transient network route of a block of two variables
  is structurally absent (PINNACLE ADR 0017, ADR 0037). Cases A2 (boundary under
  shear) and A4 (lamella in a plate) on a network route are not built.
- One network size, one set of training values, three seeds.
- Wall times of the workstation, one run each; the FE time is from the compute host.
