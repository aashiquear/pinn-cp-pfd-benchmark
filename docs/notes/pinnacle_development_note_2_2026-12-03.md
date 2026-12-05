# PINNACLE development note 2: acceptance of the 2 December 2026 update

**Standalone note (3 December 2026).** It follows the first development note (2 December 2026) and is complete in
itself. It states the decks that were run, with which settings, what came out, and how each request (4.1–4.9 of the
first note) stands against its acceptance test. It ends with suggested revisions to the repositories and the data
that would calibrate the remaining open points.

**Authors:** Aashique Rezwan, Theron Rodgers (Sandia National Laboratories, 01864). Agentic workflow: Claude Code (Opus 5.5).

**Code.**
- PINNACLE, branch `feat/multi-gpu-and-am-feature-update`, CHANGELOG to 2 December 2026 (ADR 0061–0064). The
  checkout has no `.git`, so the commit is unknown.
- The benchmark `pinn-cp-pfd-benchmark`: the acceptance decks in `decks/lpbf/in718/window/` and their README.
- Neither repository was changed. The environment was rebuilt from the clones (torch 2.15.0+cu132, float64), on
  8 × NVIDIA H200 (143 GB), shared with other users' jobs. One deck ran per card.

---

## 1. Summary

| request | developer's status | our test | verdict |
|---|---|---|---|
| 4.8 powder kept under a free surface | done | metal / deposited 1.002–1.019 in 23 free-surface patches; unmelted share of the dense free-surface patch and the conduction patch at 200 W: 0 and 0 | **pass** |
| 4.9 stability of keyhole patches | done | the 3 keyhole decks finish, with 0, 1 and 1 recoveries; 56 of 56 decks ran to rc 0 | **pass** |
| 4.7 progress and restart | done | `progress.jsonl` every 1000 steps in every run; used to follow all 56 | **pass** (restart not exercised) |
| 4.6 grain statistics | done | report written in every grain deck; numbers reproduced from `grain_map.npz` | **works**, two convention issues (Section 5.4) |
| 4.5 keyhole pores | done | pocket porosity 0.0077 / 0.0034 / 0.0124 % against 7.1 / 5.2 / 2.3 % | **not testable as shipped**: the pool reaches the bottom of the mesh in all three decks (Section 5.3) |
| 4.1 keyhole absorptivity | experimental | cavity model on all 7 AM Bench tracks, at 0.30 (writer default), 0.45 and 0.55 | **not met**: best depth rms of ln 0.086 at 0.45, with width worse (0.162) |
| 4.2 amount of lack of fusion | first step (packing) | Watring BC1 / Liu S1 / Sharma #19: 0.083 / 0.19 / 0.21 % reported (0.056 / 0 / 0 % enclosed) against 6.62 / 3.46 / 3.0 % | **fail**: 30–100× low |
| 4.3 long dwells | stand-in: `layer_reset_temperature` (conduction) | 4 conduction patches with the reset at 353.15 K | **runs**; its effect is not isolated (Section 5.6) |
| 4.4 memory, 2 µm | float32 option | not run by us | – |

**Four defects found** (Section 6): the reducer's default surface, the cavity default absorptivity, the plate of the
free-surface patch writer, and the unmelted count of `defect_indicators` under a sinking free surface.

---

## 2. Model settings (common to all decks)

**Material** (IN718, SI): solidus 1528.15 K, liquidus 1610.15 K, ρL 1.6122 × 10⁹ J/m³; ρc_p tabulated (3.48 × 10⁶
J/(m³ K) at 298 K, 5.40 × 10⁶ at the solidus, 6.35 × 10⁶ at the liquidus); k_solid 9.94 → 25.32 W/(m K) (298 →
1400 K), k_liquid 26.8 → 33.1 (1610 → 2073 K), k_powder 0.3; liquid density 7578 kg/m³, viscosity 5.3 mPa s,
expansion 5 × 10⁻⁵ /K, dγ/dT −1.1 × 10⁻⁴ N/(m K), γ 1.8 N/m, recoil 0.54; boiling 3186 K, L_v 6.4 MJ/kg, molar mass
0.0588 kg/mol, recondensation 0.18; emissivity 0.4, convection 10 W/(m² K).

**Every deck was written by PINNACLE's own writer** (`pinnacle lpbf deck track|patch`) or copied from
`decks/lpbf/in718/window/` with only the output paths changed. Writer arguments:

| set | writer call (all `--element 10`) | decks |
|---|---|---|
| W | the 12 acceptance decks of the benchmark, unchanged | 12 |
| T | `deck track --power P --speed v --spot d --model free_surface --absorptivity-model constant|cavity --plate-temperature 296.65` for the 7 AM Bench 2022 tracks | 14 |
| U | as T with `--absorptivity-model cavity --absorptivity 0.45` and `0.55` | 14 |
| K | `deck patch --model free_surface --grains 30 --pores --packing 0.6 --layers 3 --tracks 3 --track-length 310 --plate-temperature 353.15 --hatch 110 --layer 40 --rotation 90` at (P W, v mm/s, d µm) = (285, 960, 77), (370, 960, 77), (285, 960, 60), (320, 850, 77), (360, 960, 77), (400, 960, 77) | 6 |
| G | as K at 285 W, 960 mm/s, 77 µm with rotation 67° or 45°, hatch 150 µm, or speed 600 mm/s | 4 |
| P | as K at Watring BC1 (168 W, 1475 mm/s, hatch 100 µm, layer 30 µm, 67°), packing 0.5 and 0.7 | 2 |
| R | `deck patch --model conduction --grains 30 --layer-reset 353.15`, 3 × 3 tracks of 310 µm, 285 W / 960 mm/s at 90° and 67°, 200 W and 370 W at 90° | 4 |

The free-surface patches use the writer's defaults otherwise: plate 200 µm (400 µm in the developer's keyhole decks),
50 µm gas, absorptivity 0.7724 on the surface, phase width 7 µm, powder gas 1 % of the powder volume (10 µm median
pores, log-normal spread 0.3), dwells 1 ms between tracks and 3 ms between layers, scan held until solid. The
conduction patches: dwells 0.2 ms and 2.5 ms, keyhole-number source.

**Layer reset value.** 353.15 K is the plate temperature of the reference build (AM Bench 2022, 80 °C). The
grain-scale reference runs of the same build use a 10 s dwell between layers, after which the block is back at the
plate temperature. The writer has no default for the key, so no change to PINNACLE is asked.

**Cost.** Track decks 279–604 s each. Free-surface patches 2.2–7.4 h (K, G, P), keyhole patches 12.1, 18.8 and
16.2 h. Conduction patches 8–17 min.

---

## 3. Reductions

- **Track pool.** `pinnacle lpbf reduce <run> --surface <plate top>` with the plate top taken from the `center` z of
  the deck's scan path. Without `--surface` the depth is 50 µm too deep (Section 6.1).
- **Patch defects, pores, grains.** The run's own `defects.json`, `pores.json`, `grains.json`. The metal ratio is
  `state.metal_volume / state.deposited_metal` on the last progress line.
- **Enclosed lack of fusion** (our check, Section 5.2). Unmelted deposited elements (state code 1) of the void region
  that have a consolidated element (code 2) above them in the same column.
- **Solidification.** Medians over the frozen elements of the void region of `process_state.npz`: freeze gradient,
  cooling rate, R = cooling rate / G, and |cos| of the freezing direction to BD.
- **Grain intercepts, second convention** (Section 5.4). The `grain_map.npz` components inside the report's region,
  15° grains of at least 212 µm³ (6-connected, cubic symmetry). Only runs between two labelled grains count: a run
  that ends at the region edge or at an unlabelled node is left out. This is the convention of the 3D EBSD
  comparison the grain data feed.

---

## 4. Tables

### 4.1 AM Bench 2022 single tracks (bare plate, 23.5 °C, 10 µm; measured sections of NIST AMB2022-03)

Depth / width error, % of the measured value:

| track | P (W) | v (mm/s) | d (µm) | measured D / W (µm) | constant 0.65 | cavity 0.30 (default) | cavity 0.45 | cavity 0.55 |
|---|---|---|---|---|---|---|---|---|
| 0 | 285 | 960 | 67 | 139.7 / 136.3 | −10 / +8 | −23 / +3 | −2 / +12 | +8 / +15 |
| 1.1 | 285 | 960 | 49 | 227.2 / 106.2 | −26 / +19 | −34 / +20 | −16 / +22 | 0 / +22 |
| 1.2 | 285 | 960 | 82 | 102.4 / 141.7 | +8 / +11 | −21 / +1 | +11 / +16 | +25 / +23 |
| 2.1 | 285 | 1200 | 67 | 109.7 / 112.9 | −4 / +19 | −24 / +11 | +2 / +27 | +13 / +30 |
| 2.2 | 285 | 800 | 67 | 176.5 / 156.1 | −17 / −2 | −27 / −1 | −8 / +5 | +1 / +9 |
| 3.1 | 325 | 960 | 67 | 166.1 / 134.3 | −14 / +12 | −25 / +12 | −5 / +20 | +3 / +23 |
| 3.2 | 245 | 960 | 67 | 116.9 / 129.4 | −6 / +7 | −24 / 0 | 0 / +14 | +11 / +16 |
| **rms of ln, depth / width** | | | | | **0.154 / 0.116** | 0.300 / 0.092 | **0.086 / 0.162** | 0.107 / 0.188 |
| depth within 10 % | | | | | 4 / 7 | 0 / 7 | 5 / 7 | 4 / 7 |

The constant-absorptivity tracks of this update equal those of the first note within 1.7 % in depth and 1.3 % in
width: the update did not change the track physics.

### 4.2 Free-surface patches (3 layers × 3 tracks of 310 µm, 10 µm, packing 0.6 unless stated, 80 °C plate)

Ke is PINNACLE's (absorptivity 0.7, liquidus properties). Pool: mean over the 9 tracks of `defect_indicators`.
"floor": the lowest pool bottom above the bottom of the mesh.

| deck | P | v | d | H | t | rot | Ke | pool W / D (µm) | floor (µm) | unmelted reported / enclosed (%) | voids | gas pores (%) | pockets | metal ratio | recov. | wall (h) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W_f_power200 | 200 | 960 | 77 | 110 | 40 | 90 | 11.6 | 190 / 119 | 130 | 0 / 0 | 0 | 0.65 | 0 | 1.014 | 0 | 3.0 |
| W_f_power200_dense (packing 1) | 200 | 960 | 77 | 110 | 40 | 90 | 11.6 | 217 / 117 | 130 | 0 / 0 | 0 | 0.62 | 0 | 1.002 | 0 | 3.7 |
| W_f_speed1400 | 285 | 1400 | 77 | 110 | 40 | 90 | 13.7 | 184 / 118 | 130 | 0 / 0 | 0 | 0.60 | 0 | 1.013 | 0 | 3.0 |
| W_f_hatch170 | 285 | 960 | 77 | 170 | 40 | 90 | 16.5 | 200 / 159 | 90 | 0.966 / 0.837 | 15 | 0.86 | 0 | 1.019 | 0 | 3.2 |
| W_f_c09 | 240 | 1400 | 77 | 110 | 40 | 67 | 11.5 | 171 / 103 | 140 | 0.103 / 0 | 6 | 0.49 | 0 | 1.012 | 0 | 3.1 |
| W_f_watring_bc1 | 168 | 1475 | 77 | 100 | 30 | 67 | 7.9 | 140 / 72 | 160 | 0.083 / 0.056 | 3 | 0.78 | 0 | 1.012 | 0 | 2.5 |
| W_f_liu_s1 | 210 | 1200 | 77 | 100 | 40 | 67 | 10.9 | 175 / 107 | 140 | 0.187 / 0 | 9 | 0.54 | 0 | 1.012 | 0 | 2.9 |
| W_f_sharma_19 | 180 | 960 | 77 | 110 | 40 | 67 | 10.5 | 184 / 108 | 140 | 0.207 / 0 | 12 | 0.77 | 0 | 1.011 | 0 | 3.0 |
| W_f_c11_keyhole | 240 | 300 | 77 | 110 | 40 | 67 | 24.9 | 377 / 477 | **0** | 0 / 0 | 0 | 0.59 | 3 (0.0077 %) | 1.002 | 0 | 12.1 |
| W_f_c14_keyhole | 400 | 300 | 77 | 110 | 40 | 67 | 41.5 | 531 / 480 | **0** | 0 / 0 | 0 | 0.25 | 3 (0.0034 %) | 1.019 | 1 | 18.8 |
| W_f_c19_keyhole | 400 | 520 | 77 | 110 | 40 | 67 | 31.6 | 416 / 480 | **0** | 0 / 0 | 0 | 0.24 | 3 (0.0124 %) | 1.013 | 1 | 16.2 |
| K_amb | 285 | 960 | 77 | 110 | 40 | 90 | 16.5 | 224 / 168 | 80 | 0.069 / 0 | 2 | 0.63 | 0 | 1.011 | 0 | 3.7 |
| K_c12 | 320 | 850 | 77 | 110 | 40 | 90 | 19.7 | 244 / 222 | 40 | 0.034 / 0 | 2 | 0.39 | 0 | 1.010 | 0 | 4.3 |
| K_c20 | 360 | 960 | 77 | 110 | 40 | 90 | 20.9 | 244 / 228 | 30 | 0.017 / 0 | 1 | 0.27 | 0 | 1.010 | 0 | 3.8 |
| K_p370 | 370 | 960 | 77 | 110 | 40 | 90 | 21.5 | 244 / 238 | 20 | 0.017 / 0 | 1 | 0.38 | 0 | 1.011 | 0 | 3.8 |
| K_c16 | 400 | 960 | 77 | 110 | 40 | 90 | 23.2 | 284 / 261 | 10 | 0.121 / 0 | 2 | 0.41 | 0 | 1.014 | 1 | 5.8 |
| K_spot60 | 285 | 960 | 60 | 110 | 40 | 90 | 24.1 | 228 / 227 | 40 | 0.189 / 0 | 5 | 0.40 | 0 | 1.013 | 1 | 7.4 |
| G_rot67 | 285 | 960 | 77 | 110 | 40 | 67 | 16.5 | 230 / 167 | 80 | 0.138 / 0 | 6 | 0.56 | 0 | 1.009 | 0 | 3.7 |
| G_rot45 | 285 | 960 | 77 | 110 | 40 | 45 | 16.5 | 225 / 166 | 80 | 0.034 / 0 | 1 | 0.52 | 0 | 1.014 | 0 | 3.4 |
| G_hatch150 | 285 | 960 | 77 | 150 | 40 | 90 | 16.5 | 210 / 159 | 90 | 0.130 / 0.037 | 5 | 0.64 | 0 | 1.016 | 0 | 3.3 |
| G_speed600 | 285 | 600 | 77 | 110 | 40 | 90 | 20.9 | 271 / 271 | **0** | 0.017 / 0 | 1 | 0.42 | 0 | 1.009 | 0 | 4.5 |
| P_bc1_pack0.5 | 168 | 1475 | 77 | 100 | 30 | 67 | 7.9 | 134 / 74 | 160 | 0.333 / 0.278 | 11 | 0.79 | 0 | 1.015 | 0 | 2.2 |
| P_bc1_pack0.7 | 168 | 1475 | 77 | 100 | 30 | 67 | 7.9 | 143 / 72 | 160 | 0 / 0 | 0 | 0.78 | 0 | 1.011 | 0 | 2.2 |

The conduction acceptance deck `c_power200` (200 W, 960 mm/s, 90°): pool W / D 171 / 127 µm, unmelted 0 %, 8 min.

### 4.3 Solidification and grains (free-surface and reset patches)

Medians over the frozen elements of the void region. Intercepts: PINNACLE's report (x / y / BD), and the
complete-run convention of Section 3 (x / y / BD and their geometric mean d).

| deck | G (K/m) | cooling (K/s) | R (m/s) | \|cos\| to BD | PINNACLE intercepts (µm) | complete-run intercepts (µm) | d (µm) | ⟨100⟩∥BD | Taylor M (BD) | unlabelled share |
|---|---|---|---|---|---|---|---|---|---|---|
| W_f_power200 | 2.21e6 | 1.84e5 | 0.089 | 0.87 | 42 / 29 / 33 | 43 / 30 / 25 | 32.0 | 0.014 | 2.86 | 0.30 |
| W_f_power200_dense | 2.31e6 | 1.33e5 | 0.069 | 0.92 | 51 / 37 / 37 | 51 / 32 / 38 | 39.6 | 0.051 | 2.83 | 0.08 |
| W_f_speed1400 | 2.22e6 | 1.82e5 | 0.089 | 0.87 | 42 / 30 / 33 | 41 / 31 / 28 | 33.0 | 0.021 | 2.88 | 0.29 |
| W_f_hatch170 | 1.73e6 | 1.52e5 | 0.094 | 0.74 | 40 / 32 / 37 | 49 / 35 / 27 | 36.0 | 0.009 | 3.14 | 0.27 |
| W_f_c09 | 2.80e6 | 2.54e5 | 0.103 | 0.88 | 30 / 34 / 32 | 32 / 38 / 25 | 31.3 | 0.001 | 2.82 | 0.27 |
| W_f_watring_bc1 | 3.85e6 | 4.96e5 | 0.139 | 0.86 | 30 / 33 / 28 | 29 / 37 / 21 | 28.0 | 0.089 | 2.75 | 0.20 |
| W_f_liu_s1 | 2.78e6 | 2.35e5 | 0.096 | 0.88 | 30 / 34 / 30 | 33 / 36 / 28 | 32.0 | 0.049 | 2.80 | 0.28 |
| W_f_sharma_19 | 2.61e6 | 2.24e5 | 0.097 | 0.87 | 32 / 35 / 32 | 37 / 39 / 29 | 34.8 | 0.009 | 2.84 | 0.28 |
| W_f_c11_keyhole | 3.61e5 | 2.84e4 | 0.079 | 0.52 | 50 / 50 / 42 | 55 / 63 / 28 | 46.0 | 0.000 | 3.10 | 0.39 |
| W_f_c14_keyhole | 1.33e5 | 1.45e4 | 0.111 | 0.35 | 52 / 51 / 45 | 59 / 52 / 31 | 45.5 | 0.016 | 2.98 | 0.15 |
| W_f_c19_keyhole | 1.49e5 | 1.59e4 | 0.107 | 0.30 | 50 / 49 / 40 | 53 / 49 / 31 | 43.0 | 0.000 | 3.00 | 0.24 |
| K_amb | 1.39e6 | 1.18e5 | 0.085 | 0.83 | 47 / 40 / 40 | 58 / 43 / 28 | 40.9 | 0.003 | 3.03 | 0.32 |
| K_c12 | 1.12e6 | 9.32e4 | 0.084 | 0.77 | 44 / 42 / 42 | 53 / 49 / 25 | 40.1 | 0.055 | 3.10 | 0.35 |
| K_c20 | 1.11e6 | 9.14e4 | 0.084 | 0.76 | 44 / 46 / 43 | 54 / 49 / 27 | 41.7 | 0.048 | 3.12 | 0.35 |
| K_p370 | 1.08e6 | 8.91e4 | 0.083 | 0.76 | 42 / 44 / 42 | 54 / 48 / 27 | 41.2 | 0.036 | 3.13 | 0.34 |
| K_c16 | 5.94e5 | 5.58e4 | 0.092 | 0.83 | 49 / 50 / 57 | 51 / 49 / 33 | 43.6 | 0.005 | 3.12 | 0.32 |
| K_spot60 | 8.91e5 | 7.03e4 | 0.084 | 0.78 | 46 / 53 / 51 | 50 / 48 / 39 | 45.2 | 0.022 | 3.17 | 0.31 |
| G_rot67 | 1.56e6 | 1.26e5 | 0.083 | 0.81 | 39 / 40 / 36 | 45 / 47 / 27 | 38.7 | 0.000 | 3.07 | 0.34 |
| G_rot45 | 1.39e6 | 1.19e5 | 0.087 | 0.82 | 35 / 42 / 38 | 37 / 55 / 25 | 37.0 | 0.045 | 3.03 | 0.30 |
| G_hatch150 | 1.74e6 | 1.42e5 | 0.087 | 0.77 | 40 / 30 / 36 | 50 / 34 / 28 | 36.1 | 0.037 | 3.08 | 0.31 |
| G_speed600 | 9.93e5 | 8.18e4 | 0.082 | 0.71 | 41 / 43 / 40 | 47 / 54 / 21 | 37.3 | 0.000 | 3.16 | 0.37 |
| P_bc1_pack0.5 | 3.74e6 | 5.45e5 | 0.155 | 0.85 | 28 / 31 / 25 | 28 / 34 / 19 | 26.4 | 0.108 | 2.77 | 0.25 |
| P_bc1_pack0.7 | 3.78e6 | 4.53e5 | 0.129 | 0.88 | 31 / 35 / 29 | 31 / 38 / 22 | 29.2 | 0.090 | 2.74 | 0.14 |
| R_rot90 (conduction, reset) | 1.90e6 | 1.15e5 | 0.068 | 0.87 | 56 / 52 / 53 | 55 / 53 / 38 | 48.1 | 0.039 | 2.93 | 0 |
| R_rot67 (conduction, reset) | 2.05e6 | 1.23e5 | 0.069 | 0.84 | 52 / 48 / 51 | 50 / 43 / 38 | 43.3 | 0.021 | 3.05 | 0 |
| R_power200 (conduction, reset) | 3.01e6 | 1.81e5 | 0.074 | 0.90 | 50 / 46 / 38 | 50 / 44 / 29 | 40.1 | 0.140 | 2.83 | 0 |
| R_power370 (conduction, reset) | 1.34e6 | 9.05e4 | 0.070 | 0.85 | 54 / 59 / 69 | 51 / 54 / 39 | 47.5 | 0.075 | 2.97 | 0 |

---

## 5. Findings per request

### 5.1 Request 4.8, powder kept under a free surface: pass

- **Metal is kept.** metal / deposited is 1.002–1.019 in all 23 free-surface patches. The first note had a mean φ of
  0.20–0.52 in five such patches.
- **Free surface and conduction agree.** At 200 W the unmelted share is 0 in the dense free-surface patch and 0 in the
  conduction patch.
- **The ratio is above 1 at packing 0.6** (1.009–1.019), as the README says. At packing 1 it is 1.002.

### 5.2 Request 4.2, amount of lack of fusion: fail, and a counting defect

- **Amount.** Against the measured 6.62 / 3.46 / 3.0 %, the reported unmelted share of Watring BC1, Liu S1 and Sharma #19
  is 0.083 / 0.187 / 0.207 %. That is 30–80 times low.
- **What is counted.** In the free-surface patches most of the "unmelted" elements are in the top element row of the
  void region (115 µm above the plate for 3 × 40 µm layers). They have a peak temperature of 2500–2700 K. With
  packing 0.6 the surface sinks below the nominal top of the last layer. The recoater marked these elements
  deposited, but φ < 0.5 there when they were hot, so `process_state` never marked them melted. They are gas over a
  sunken surface, not lack of fusion.
- **Enclosed recount.** Count only unmelted elements with consolidated metal above them:

| deck | reported (%) | enclosed (%) | measured (%) |
|---|---|---|---|
| Watring BC1 | 0.083 | 0.056 | 6.62 |
| Liu S1 | 0.187 | 0 | 3.46 |
| Sharma #19 | 0.207 | 0 | 3.0 |
| AM Bench point, hatch 170 µm | 0.966 | 0.837 | – |
| AM Bench point, hatch 150 µm | 0.130 | 0.037 | – |
| Watring BC1, packing 0.5 | 0.333 | 0.278 | 6.62 |
| Watring BC1, packing 0.7 | 0 | 0 | 6.62 |
| C09 (240 W, 1400 mm/s) | 0.103 | 0 | – |

  On the conduction patches of the first note, the enclosed count gives the same 18 of 19 right on lack of fusion
  yes/no (the miss moves from C03, a false positive, to C02 at 0.093 %, a false negative). The first note's
  conclusions stand.
- **The free surface fuses more than the conduction model.** Watring BC1: 0.056 % enclosed with the free surface
  against 0.37 % in the conduction patch (C01 of the first note; 0.74 % reported). The surface flow closes gaps that a
  fixed powder layer leaves open.
- **Packing is the most sensitive input found.** At BC1, packing 0.5 → 0.28 %, 0.6 → 0.056 %, 0.7 → 0 %. A measured
  packing of the powder bed is needed (Section 8).
- **Remaining gap.** Even at packing 0.5 the amount is 24 times low. The first note's suggestions for 4.2 (stochastic
  powder per element, sub-element unmelted fraction, powder-resolved option) remain the path.

### 5.3 Request 4.5, keyhole pores: not testable as shipped

- **The pool reaches the bottom of the mesh.** The three keyhole decks have a 400 µm plate. Their pools are 477–480 µm
  deep below the scan plane (520 µm from the last layer), so the melt touches z = 0 in all three. There the
  temperature is fixed at 353.15 K and the velocity at 0 (Dirichlet `zmin`).
- **The pockets are at the floor.** All nine pockets sit at z = 10–21 µm, the first two element rows: centres at 10,
  10 and 21 µm (C11), 10, 15 and 20 µm (C14), 15, 10 and 17 µm (C19). Their depth, 0.50–0.51 mm below the top, is the
  mesh depth. They are artefacts of the bottom boundary, not keyhole pores.
- **`pockets_per_length` is identical** (1075.27 /m) because each deck has 3 pockets over the same scanned length of
  2.79 mm.
- **The same limit cuts the K series.** With the writer's 200 µm plate, pools at Ke 19.7–24.1 come within 10–40 µm of
  the floor (K_c12 40, K_c20 30, K_p370 20, K_c16 10 µm), and G_speed600 reaches it. No pocket formed at Ke ≤ 24.
- **Needed.** A plate sized to the pool (Section 6.3). We did not rerun the keyhole decks with a deeper plate: at
  12–19 h per deck on a 400 µm plate, a plate about 1 mm deep would take about 2–3 days per deck. The decision is the
  developer's.

### 5.4 Request 4.6, grain statistics: works, two convention issues

- **Reproduced.** The report's intercepts follow from `grain_map.npz` with its stated rule. Every run inside the region
  counts, including runs cut by the region edge or by an unlabelled node.
- **Convention.** With only runs between two labelled grains (the convention of 3D EBSD reductions, which give
  complete intercepts), BD intercepts are 19–39 µm against PINNACLE's 25–69 µm. The in-plane intercepts differ less.
  Example, the AM Bench point: 47 / 40 / 40 µm (PINNACLE) against 58 / 43 / 28 µm (complete runs). A
  `complete_runs` option is asked for (Section 6.5).
- **Unlabelled nodes.** 8–39 % of the region is unlabelled in the free-surface patches against 0 % in the conduction
  patches. The region's top is the nominal top of the last layer, but the surface sank below it: the gas above the
  surface is inside the region. The region should be clipped to the consolidated metal.
- **What the data show.** Over the 17 free-surface patches whose pool stays clear of the mesh floor:
  - d (complete runs) = 653 µm · Ṫ^−0.242 (Ṫ in K/s), leave-one-out rms of ln 0.043;
  - the Taylor factor along BD rises with the keyhole number: M = 2.516 + 0.0217 Ke, r 0.95. Here Ke = ηP /
    [(T_l − T₀) π ρ c_p √(α v r₀³)] (Gan et al. 2021) with η = 0.70, r₀ = D4σ/2, T_l = 1336 °C, T₀ the plate
    temperature, α = k/(ρc_p), and the properties of the grain-scale model's analytic pool (ρ 7963 kg/m³, c_p
    564 J/(kg K), k 19.69 W/(m K)). It is 22.97 at the AM Bench point, against 16.55 from `pinnacle lpbf ke`,
    which uses the liquidus properties;
  - layer rotation (45 / 67 / 90°) changes d by less than 10 % and M by less than 0.04 in three layers.
- **Scale.** At 10 µm and three layers d is 26–45 µm. The measured AM Bench 2022 intercepts are 16.9 / 19.6 / 18.4 µm.
  These are trends, not absolute sizes.

### 5.5 Request 4.1, keyhole absorptivity: not met

- **Writer default.** The cavity model at the writer's default flat absorptivity of 0.30 underpredicts every depth by
  21–34 % (rms of ln 0.300). This default is not usable.
- **Calibrated.** At 0.45 the depth is within 10 % on 5 of 7 tracks (rms 0.086), but the widths grow by 5–27 % (rms
  0.162, against 0.116 for the constant 0.65).
- **The deepest track.** D4σ 49 µm improves from −26 % (constant) to −16 % (0.45) and 0 % (0.55). At 0.55 the
  shallow tracks overshoot by 8–25 %.
- **Reading.** The cavity term improves the depth ordering across spots. The width excess at every cavity setting
  means too much energy is spread over the beam radius at the surface. The acceptance test (7 tracks within 10 % in
  depth without refitting) is not met. The best found is cavity 0.45 for depth and constant 0.65 for width.

### 5.6 Request 4.3, layer reset: runs; its effect is not isolated by these decks

Cooling at freezing in the reset decks (conduction, block to 353.15 K at each new layer) and in the nearest
conduction decks without it:

| point | deck without reset | median cooling, no reset (K/s) | with reset (K/s) | layer 1 / 2 / 3, no reset | layer 1 / 2 / 3, with reset |
|---|---|---|---|---|---|
| 200 W, 960 mm/s, 90° | `c_power200` (acceptance deck) | 0.87 × 10⁵ | 1.81 × 10⁵ | 1.34 / 0.87 / 0.55 × 10⁵ | 3.11 / 1.94 / 1.06 × 10⁵ |
| 285 W, 960 mm/s, 90° | first note E_rot90 (440 µm tracks) | 1.08 × 10⁵ | 1.15 × 10⁵ | – | 1.96 / 1.17 / 0.71 × 10⁵ |
| 285 W, 960 mm/s, 67° | first note E_rot67 (440 µm tracks) | 1.10 × 10⁵ | 1.23 × 10⁵ | – | – |

- **Not a controlled comparison.** At 200 W the reset deck cools 2.3 times faster already in layer 1, which the reset
  cannot affect. Apart from the reset and the grain field, the two decks differ only in the direction of the first
  layer (`first_layer_angle` 90 in `c_power200`, 0 from `--layer-reset` with the writer default). The difference is
  therefore not the reset, and the cause is not known: a grain field that changes the thermal solution, or the scan
  direction against the void region. The 285 W comparisons use decks of a different track length.
- **Within a reset deck** the cooling still falls by 2.8 times from layer 1 to layer 3. The three tracks of a layer
  heat each other, and the first layer sits on the cold plate.
- **Grains.** The reset decks give coarser grains than the free-surface patches at the same point (d 48 against
  41 µm) at the same cooling rate. The model (no flow, fixed powder) shifts the absolute size. The two models should
  not be mixed in one grain law.
- **Test asked for.** The same writer call with and without `--layer-reset` (and with and without `--grains`), to
  isolate the reset. We did not run it (two conduction decks of about 15 min).

### 5.7 Requests 4.7, 4.9: pass

- All 56 decks finished. The progress lines give the step, time, liquid elements, pool volume and metal ratio.
- The three keyhole decks and two K decks used the recovery once each, or not at all.
- Restart from a checkpoint was not exercised.

---

## 6. Suggested revisions to the repositories

Each item states the defect, the evidence above, and a change. None was applied: the repositories are untouched.

### 6.1 `pinnacle lpbf reduce`: default surface of a free-surface run

- **Defect.** `track_pool(surface=None)` takes the top of the mesh (`height[-1] + spacing/2`), so the 50 µm gas
  layer of a free-surface track is counted as depth. The CLI passes no surface by default.
- **Evidence.** AM Bench track 0 (constant 0.65): 176.1 µm without `--surface`, 126.1 µm with `--surface` at the
  plate top. Our own reduction gives 126.3 µm.
- **Change.** In `reduce_run`, default the surface to the deck's `scan_path.initial_surface` (or the `center` z of a
  track deck). When neither exists and the deck has `phase_advection`, stop with an error rather than use the mesh top.

### 6.2 `lpbf_decks.track_deck`: cavity default absorptivity

- **Defect.** `absorptivity_model = cavity` without `--absorptivity` writes 0.30, and depths are 21–34 % low on all 7
  AM Bench tracks.
- **Change.** Default 0.45 (depth rms of ln 0.086, 5 of 7 within 10 %), with the comment that width is then 5–27 %
  wide. Or keep the option experimental with no default, so the user must give the value.

### 6.3 `lpbf_decks.patch_deck`: plate thickness of free-surface patches

- **Defect.** The patch writer's plate is a fixed 200 µm (`plate_thickness: float = 200.0e-6`). The track writer
  sizes it to the pool: `max(350 µm, 1.5 × expected)` with `expected = max(0.4 (Ke − 1.4), 1) · r₀`.
- **Evidence.** Section 5.3: 6 of 23 free-surface patches reach or nearly reach the mesh floor, and every keyhole
  pocket formed there.
- **Change.** Use the track rule for patches, with the pool depth of the deepest track over the patch
  (expected + (layers − 1) · layer). Add a run-end warning in `defect_indicators` when a pool depth reaches the bottom
  element row.
- **Pocket filter.** In `pore_tracers`, leave out pockets with a node on a Dirichlet face, or flag them
  (`at_boundary: true`).

### 6.4 `defect_indicators`: unmelted under a sinking free surface

- **Defect.** `unmelted = built & ~state.melted` counts deposited elements that became gas when the surface sank
  (φ < 0.5 when hot, so never "melted").
- **Change.** Under a phase field, count as unmelted only elements that still hold material at the end
  (element-mean φ ≥ 0.5), or only those with consolidated material above them in their column. Report both counts:
  `unmelted_fraction` and `enclosed_fraction`.
- **Test.** Watring BC1, Liu S1, Sharma #19 at packing 0.6 give enclosed 0.056 / 0 / 0 % (Section 5.2).

### 6.5 `grain_statistics`: complete runs and the region top

- **Change 1.** An option `complete_runs = true`: a run counts only when it ends at a boundary to another labelled
  grain at both ends. Grains below `min_volume` give no run of their own but do end their neighbours' runs. This is
  the convention of 3D EBSD intercepts.
- **Change 2.** Clip the region to the consolidated metal (state code 2, or φ ≥ 0.5) so that the gas over a sunken
  surface is not inside it.
- **Test.** AM Bench point (K_amb): 57.6 / 42.7 / 27.9 µm along x / y / BD with change 1, against 46.8 / 40.3 / 39.9
  µm now.

### 6.6 Benchmark README of `decks/lpbf/in718/window/`

- Add `--surface` to the reduce line, and the plate-depth check before a keyhole deck is accepted.
- The 4.5 acceptance test should require pockets away from the mesh boundary.

---

## 7. What stands open, in order

1. **Keyhole pores (4.5):** deeper plates (6.3), then the same three decks. Without them the keyhole porosity law
   has no data.
2. **Lack-of-fusion amount (4.2):** the counting fix (6.4) first, then powder-scale physics. Packing must be measured,
   not assumed (Section 8).
3. **Keyhole absorptivity (4.1):** a model that deepens the narrow pools without widening the others, such as a ray
   trace on φ.
4. **Grain statistics (4.6):** the two options of 6.5.
5. **Long dwells (4.3) with a free surface:** the reset is conduction-only. A free-surface reset, or the implicit
   thermal step of the first note, is needed to study the layer dwell with powder kept.

---

## 8. Data that would calibrate the open points (AM Bench 2022 IN718)

| datum | used for | status in these decks |
|---|---|---|
| packing fraction of the spread powder layer (or apparent and tap density of the AMB2022 IN718 lot, and the as-spread layer thickness) | `packing_fraction`; the lack-of-fusion amount changes from 0.28 to 0 % between 0.5 and 0.7 | **assumed 0.6** |
| gas content of the powder (internal porosity of the particles by CT, or a gas analysis) | `powder_gas_fraction` | **assumed 1 %**. It gives 0.63 % gas porosity at the AM Bench point against 0.013 % measured by CT, so a value about 50 times lower is indicated if the gas porosity scales with the input. |
| thermography or thermocouple cooling between layers of the AM Bench build | the layer reset value and the cooling rates of Section 5.6 | the reset uses the 80 °C plate |
| single-track sections at the AM Bench point with spot 49 µm, plus deeper keyhole tracks | the cavity model (4.1) | 7 tracks of AMB2022-03 used |
| CT pore size and position in a keyhole-regime build of the same powder | the keyhole pocket law (4.5) | not available in AM Bench 2022 |

Validated or calibrated parameters already in use: absorptivity 0.65 on the free surface (refitted by the developer
on two AM Bench tracks); 0.7724 for the conduction source (fitted on AM Bench tracks); the 7 AM Bench track sections
(AMB2022-03) as the pool validation. The AM Bench 3D EBSD (16.9 / 19.6 / 18.4 µm, Taylor factor 3.034) and CT
porosity (0.013 %) are the absolute references; the patches here do not reach them at 10 µm.
