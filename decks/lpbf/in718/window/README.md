# Decks of the acceptance runs (H200)

Written by `scripts/lpbf_window_decks.py` with PINNACLE's deck writer (`master` at
0fcf179; written on branch `feat/multi-gpu-and-am-feature-update`). Three layers of three tracks of 310 um, 10 um,
beam diameter 77 um, plate at 80 C. One card per deck.

All twelve were run as run set H200-B: eight NVIDIA H200 cards, one deck per card,
float64, PINNACLE update of 2026-12-02 (ADR 0061 to 0064, commit not recorded; source
`docs/notes/pinnacle_development_note_2_2026-12-03.md`). The results are in
`data/lpbf/in718/window/acceptance_*.csv` and in section 6.16 of the Part V report.

| deck | elements | case | outcome (run set H200-B) |
|---|---|---|---|
| `c_power200.i` | 115,200 | 4.8 reference: conduction patch at the 200 W point | unmelted 0 %; pool 171 x 127 um; 8 min |
| `f_power200_dense.i` | 133,200 | 4.8: powder laid as dense material, to compare with c_power200 | metal ratio 1.002; unmelted 0 %; 3.7 h |
| `f_power200.i` | 133,200 | 4.8: powder at a packing of 0.6 | metal ratio 1.014; unmelted 0 %; 3.0 h |
| `f_watring_bc1.i` | 122,400 | 4.2: Watring 2020 BC1, measured lack of fusion 6.62 % | metal ratio 1.012; unmelted 0.083 % (0.056 % enclosed); 2.5 h |
| `f_liu_s1.i` | 133,200 | 4.2: Liu 2023 S1, measured 3.46 % | metal ratio 1.012; unmelted 0.187 % (0 enclosed); 2.9 h |
| `f_sharma_19.i` | 133,200 | 4.2: Sharma 2024 #19, measured 3.0 % | metal ratio 1.011; unmelted 0.207 % (0 enclosed); 3.0 h |
| `f_hatch170.i` | 133,200 | patch of the note that lost its powder | metal ratio 1.019; unmelted 0.966 % (0.837 % enclosed); 3.2 h |
| `f_speed1400.i` | 133,200 | patch of the note that lost its powder | metal ratio 1.013; unmelted 0 %; 3.0 h |
| `f_c09.i` | 133,200 | patch of the note that lost its powder | metal ratio 1.012; unmelted 0.103 % (0 enclosed); 3.1 h |
| `f_c11_keyhole.i` | 205,200 | 4.9, 4.5: non-finite at 12.35 ms in the note; measured density 92.9 % | finished, 0 recoveries; pool at the mesh bottom; 12.1 h |
| `f_c14_keyhole.i` | 205,200 | 4.9, 4.5: non-finite at 14.95 ms; measured density 94.8 % | finished, 1 recovery; pool at the mesh bottom; 18.8 h |
| `f_c19_keyhole.i` | 205,200 | 4.9, 4.5: non-finite at 12.27 ms; measured density 97.7 % | finished, 1 recovery; pool at the mesh bottom; 16.2 h |

## Running

```bash
cd decks/lpbf/in718/window
pinnacle lpbf gpus --free 12            # cards with 12 GB free
pinnacle run f_power200.i --device cuda:3 > f_power200.log 2>&1 &
tail -f ../../../../results/lpbf/in718/window/f_power200/progress.jsonl
```

A free-surface deck holds the scan until the material is solid and ends when all is
solid; `end_time` is an upper limit. Measured on one H200 card: 2.5 to 3.7 h for the
nine ordinary free-surface decks, 12.1, 18.8 and 16.2 h for the keyhole decks, 8 min
for the conduction deck. A run that stops continues from its checkpoint (same deck):

```bash
pinnacle run f_power200.i --device cuda:3 \
    --set executioner.restart_file='"../../../../results/lpbf/in718/window/f_power200/checkpoint.pkl"'
```

The keyhole decks return to a kept state with half the step when a field is
non-finite or beyond 20,000 K or 1,000 m/s (`recoveries` in the progress lines).

## Reducing

```bash
pinnacle lpbf reduce ../../../../results/lpbf/in718/window/* --no-pool -o window_acceptance.csv
```

For a single track the depth is measured from the plate surface. PINNACLE records it
since ADR 0065 (2026-12-04); for a record written before, give it:
`pinnacle lpbf reduce <run> --surface <plate top in um>` (without it the 50 um of gas
of a free-surface track were counted as depth).

## What to read

| test of the note | columns | passed when | result |
|---|---|---|---|
| 4.8 metal kept | `metal_ratio` (`state.metal_volume` over `state.deposited_metal`) | within 2 % of 1 | 1.002 to 1.019: pass |
| 4.8 unmelted share | `defects.lack_of_fusion.unmelted_fraction` of `f_power200_dense` and `c_power200` | the two agree | 0 and 0: pass |
| 4.2 amount of lack of fusion | `defects.lack_of_fusion.enclosed_fraction` of `f_watring_bc1`, `f_liu_s1`, `f_sharma_19` | within a factor of 2 of 6.62 %, 3.46 %, 3.0 % | 0.056 %, 0, 0 enclosed (0.083, 0.187, 0.207 % as reported then): fail |
| 4.9 stability | `progress.recoveries`, the run ends | the three keyhole decks finish | 0, 1, 1 recoveries: pass |
| 4.5 keyhole porosity | `pores.pocket_porosity` with `defects.pool_reaches_mesh_bottom` false | within a factor of 2 of 7.1 %, 5.2 %, 2.3 % (100 - density) | not testable: the pools reached the bottom of the 400 um plate and all nine pockets lay there |

- The metal ratio reads above 1 when the liquid cannot follow the compaction of the
  powder; see PINNACLE ADR 0061.
- `enclosed_fraction`, `pool_reaches_mesh_bottom`, `pockets_at_boundary` and
  `metal_ratio` exist since PINNACLE ADR 0065. The runs of run set H200-B were made
  before it; its enclosed count was made by hand from `process_state.npz`.
- The keyhole test is repeated with the decks of `../window_next/` (plate sized to the
  pool).
