# Reproduce: twin studies (A and B)

Commands that rebuild the results of `docs/18_twin_material_point_check.md`. Run from the
study root with PINNACLE branch `feat/twin-boundary-fracture` at b91fd9b or later, installed
with PyTorch (the decks use the consistent tangent). Units are mm, MPa, s. Solver output is
written under `results/twin/` and is not shipped; the figure under `figures/twin/` is. The
runs are the rows `twin-A3-mg` of `docs/run_ledger.md`.

## 1. Case A3, magnesium along the c axis (`docs/18`)

    python3 scripts/twin_a3_check.py

Runs `decks/twin/A3_mg_c_tension_cycle.i`, `A3_mg_c_compression.i` and
`A3_mg_c_tension_cycle_nucleation.i` with `pinnacle run` (about 40 s, 10 s and 40 s on one
CPU), writes `results/twin/A3_summary.csv` (PINNACLE against the closed form) and
`figures/twin/A3_mg_c_axis.png`. `--no-run` evaluates existing results.

The peak stress with small load steps (last row of the table in `docs/18` §3) is the same
deck with `n_steps = 32`, `t_end = 2.0` in `[Executioner]`.
