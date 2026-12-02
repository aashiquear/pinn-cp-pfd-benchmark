# Decks of the acceptance runs (H200)

Written by `scripts/lpbf_window_decks.py` with PINNACLE's deck writer (branch
`feat/multi-gpu-and-am-feature-update`). Three layers of three tracks of 310 um, 10 um,
beam diameter 77 um, plate at 80 C. One card per deck; none was run when written.

| deck | elements | case |
|---|---|---|
| `c_power200.i` | 115,200 | 4.8 reference: conduction patch at the 200 W point |
| `f_power200_dense.i` | 133,200 | 4.8: powder laid as dense material, to compare with c_power200 |
| `f_power200.i` | 133,200 | 4.8: powder at a packing of 0.6 |
| `f_watring_bc1.i` | 122,400 | 4.2: Watring 2020 BC1, measured lack of fusion 6.62 % |
| `f_liu_s1.i` | 133,200 | 4.2: Liu 2023 S1, measured 3.46 % |
| `f_sharma_19.i` | 133,200 | 4.2: Sharma 2024 #19, measured 3.0 % |
| `f_hatch170.i` | 133,200 | patch of the note that lost its powder |
| `f_speed1400.i` | 133,200 | patch of the note that lost its powder |
| `f_c09.i` | 133,200 | patch of the note that lost its powder |
| `f_c11_keyhole.i` | 205,200 | 4.9, 4.5: non-finite at 12.35 ms in the note; measured density 92.9 % |
| `f_c14_keyhole.i` | 205,200 | 4.9, 4.5: non-finite at 14.95 ms; measured density 94.8 % |
| `f_c19_keyhole.i` | 205,200 | 4.9, 4.5: non-finite at 12.27 ms; measured density 97.7 % |

## Running

```bash
cd decks/lpbf/in718/window
pinnacle lpbf gpus --free 12            # cards with 12 GB free
pinnacle run f_power200.i --device cuda:3 > f_power200.log 2>&1 &
tail -f ../../../../results/lpbf/in718/window/f_power200/progress.jsonl
```

A free-surface deck holds the scan until the material is solid and ends when all is
solid; `end_time` is an upper limit. The note's patches took 2.3 to 3.8 h on one
card; the conduction deck about 10 min. A run that stops continues from its
checkpoint (same deck):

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

## What to read

| test of the note | columns | passed when |
|---|---|---|
| 4.8 metal kept | `state.metal_volume`, `state.deposited_metal` of `f_power200*` | ratio within 2 % of 1 |
| 4.8 unmelted share | `defects.lack_of_fusion.unmelted_fraction` of `f_power200_dense` and `c_power200` | the two agree |
| 4.2 amount of lack of fusion | the same column of `f_watring_bc1`, `f_liu_s1`, `f_sharma_19` | within a factor of 2 of 6.62 %, 3.46 %, 3.0 % |
| 4.9 stability | `progress.recoveries`, the run ends | the three keyhole decks finish |
| 4.5 keyhole porosity | `pores.pocket_porosity`, `pores.pockets_per_length` | within a factor of 2 of 7.1 %, 5.2 %, 2.3 % (100 - density) |

The metal ratio reads above 1 when the liquid cannot follow the compaction of the
powder (1.016 after two layers at 20 um); see PINNACLE ADR 0061.
