# Workflow: twin studies (A and B)

How a twin case is set up with PINNACLE (`feat/twin-boundary-fracture`). Results are in the
numbered documents, commands in `docs/reproduce_twin.md`.

## 1. A crystal with twin systems

1. `[Materials]`, `kind = dislocation_density_cp`. In its `[./crystal]` sub-block give
   `structure` (`hcp` with `c_over_a`, or `fcc`), `slip_families` and `twin_families`
   (`tensile_1012`, `compression_1011`, `tensile_1121`, `compression_1122` for HCP; `111_112`
   for FCC). The twin shear follows from `c_over_a`; it is not an input.
2. HCP elasticity: `C11`, `C12`, `C13`, `C33`, `C44` (the presence of `C13` and `C33` selects
   the hexagonal stiffness).
3. Slip strengths per family, in the order of `slip_families`: `family_tau_c0`, and
   `family_k1`, `family_k2` if the families harden differently.
4. Twin law, one value per twin family: `twin_tau_c0` (growth), optionally
   `twin_detwin_tau_c0` (without it twins do not shrink), `twin_nucleation_tau_c0` with
   `twin_nucleation_fraction`, `twin_hardening`, `twin_slip_hardening`, `twin_fraction_max`.
5. `[Kernels]` `stress_divergence_cp` with `state_update = implicit`; `[Executioner]`
   `cp_quasi_static`. Ask for the field `twin_fraction` in `[Output] fields`; the column
   `mean_twin_fraction` of `solver_history.csv` is written without asking.
6. Every value in the deck header with its provenance (PROJECT_GUIDELINES §4) and a row in
   `data/extracted/`.

Limits to state in every report: the lattice of the twinned volume is not reoriented; the
0-D network route (`cp_constitutive`) refuses a material with twin systems.

## 2. A weak or tough interface in a phase-field fracture run

`pfd_fracture` with `Gc_scale_function = <name>`; the `[Functions]` entry `<name>` is the
multiplier of `Gc` in space (1 away from the interface). Put a sharp step on element
boundaries, or use a smooth step a few elements wide. The band should be of the order of the
damage length `l0` wide; the apparent toughness of a thinner band depends on the ratio (case
B2 of `docs/17`).

## 3. Checks before a campaign

One case first (CLAUDE.md, rule 5): run it, compare it with its closed form or reference,
add its ledger row, and ask the author before the campaign.
