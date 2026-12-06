# Decks of the tests the second note leaves open

Written by `scripts/lpbf_window_decks.py` with PINNACLE's deck writer after ADR 0065:
the plate is sized to the pool (1.5 times the depth expected from the keyhole number
plus the layers below the last). Three layers of three tracks of 310 um, 10 um, beam
diameter 77 um, plate at 80 C, one card per deck.

| deck | elements | plate (um) | case |
|---|---|---|---|
| `f_c11_keyhole_deep.i` | 302,400 | 670 | 4.5: keyhole patch, measured density 92.9 %; plate sized to the pool |
| `f_c14_keyhole_deep.i` | 439,200 | 1050 | 4.5: keyhole patch, measured density 94.8 %; plate sized to the pool |
| `f_c19_keyhole_deep.i` | 356,400 | 820 | 4.5: keyhole patch, measured density 97.7 %; plate sized to the pool |
| `f_speed600_deep.i` | 270,000 | 580 | pool reached the bottom of the 200 um plate; plate sized to the pool |
| `f_amb_deep.i` | 230,400 | 470 | reference point on the sized plate, to compare the cooling rates and grains with the run on the 200 um plate |
| `r_power200_noreset.i` | 172,800 | 360 | 4.3: the layer reset isolated, without it |
| `r_power200_reset.i` | 172,800 | 360 | 4.3: the layer reset isolated, block at 353.15 K at each new layer |

## State

- `r_power200_noreset.i` and `r_power200_reset.i` were run (ledger row
  `lpbf-window-reset-pair`, report section 6.16.6).
- `f_amb_deep.i` was run (ledger row `lpbf-followup-amb-deep`, report section 6.17.4;
  20.7 h on the Radeon host).
- The four other free-surface decks were not run. Expected time on one H200 card, from the
  runs of the same points on the thinner plate scaled by the number of elements:
  about 18 h (`f_c11_keyhole_deep`), 40 h (`f_c14_keyhole_deep`), 28 h
  (`f_c19_keyhole_deep`), 8 h (`f_speed600_deep`).

## Running and reducing

```bash
cd decks/lpbf/in718/window_next
pinnacle lpbf gpus --free 24
pinnacle run f_c11_keyhole_deep.i --device cuda:3 > f_c11_keyhole_deep.log 2>&1 &
pinnacle lpbf reduce ../../../../results/lpbf/in718/window_next/* --no-pool -o window_next.csv
```

## Before a keyhole deck is accepted

| column of the table | must be |
|---|---|
| `defects.pool_reaches_mesh_bottom` | false |
| `defects.pool_floor_clearance_min` | at least three elements (30 um) |
| `pores.pockets_at_boundary` | stated beside the result; these pockets are not in `pores.pocket_porosity` |
| `metal_ratio` | within 2 % of 1 |

The test of request 4.5: `pores.pocket_porosity` (pockets away from the mesh boundary)
within a factor of 2 of the measured 7.1 %, 5.2 %, 2.3 % (100 - density, as quoted by
the note from Reddy 2024 and Sharma 2024; not verified against the articles here).
