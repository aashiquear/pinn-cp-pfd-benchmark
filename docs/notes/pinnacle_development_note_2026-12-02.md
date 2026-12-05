# PINNACLE development needs for AM defect and microstructure prediction

**Standalone development note (2 December 2026).** This note is meant for the PINNACLE development pipeline. It states
everything that was run, with which settings, what came out, and what PINNACLE needs, without reference to any other
code base.

**Authors:** Aashique Rezwan, Theron Rodgers (Sandia National Laboratories, 01864). Agentic workflow: Claude Code (Opus 5.5).

**PINNACLE:** a checkout with CHANGELOG entries to 29 November 2026 (lattice rotation of a CP run, ADR 0060). The
commit is unknown because the checkout was copied without `.git`. It ran with torch 2.15.0+cu132, float64, on 8 ×
NVIDIA H200 (143 GB), several of them shared with other users' jobs.

**Status (updated 3 December 2026).** This note records the PINNACLE version of late November 2026. The three keyhole
free-surface patches of Table 6.5 were not completed on that version. After the 2 December 2026 update
(ADR 0061–0064) all requests were tested again on 56 new decks, including the keyhole patches. The results, the
verdict per request and the suggested repository revisions are in the second note, `REPORT_pinnacle_development_v2.md`.
That note supersedes Sections 4.5, 4.8 and 4.9 and Table 6.5 here.

---

## 1. Purpose

PINNACLE is used as a high-fidelity generator of process data: melt pool, lack of fusion, pores, solidification
conditions and grain structure across a process window of IN718. Simple analytic laws are fitted to that data and
used by faster grain-scale models. A full build is not the target.

The material is IN718. The window comes from published laser powder-bed fusion studies:
- power 120–400 W, speed 300–1770 mm/s;
- hatch 100–170 µm, layer 20–60 µm;
- spot (D4σ) 49–110 µm.

The reference process is the NIST AM Bench 2022 build of IN718: 285 W, 960 mm/s, hatch 110 µm, 40 µm layers, D4σ
77 µm, 80 °C plate.

---

## 2. Model settings used (common to all decks)

**Material** (IN718, SI):
- solidus 1528.15 K, liquidus 1610.15 K, latent heat ρL = 1.6122 × 10⁹ J/m³;
- ρc_p(T) tabulated: 3.48 × 10⁶ J/(m³ K) at 298 K, rising to 5.40 × 10⁶ at the solidus and 6.35 × 10⁶ at the liquidus;
- k_solid(T) from 9.94 W/(m K) at 298 K to 25.32 at 1400 K; k_liquid(T) from 26.8 at 1610 K to 33.1 at 2073 K;
- k_powder 0.3 W/(m K);
- liquid density 7578 kg/m³, viscosity 5.3 mPa s, thermal expansion 5 × 10⁻⁵ /K, dγ/dT −1.1 × 10⁻⁴ N/(m K),
  surface tension 1.8 N/m at the liquidus, recoil coefficient 0.54;
- boiling temperature 3186 K, latent heat of vaporization 6.4 MJ/kg, molar mass 0.0588 kg/mol, recondensation 0.18;
- emissivity 0.4, convection 10 W/(m² K).

**Deck families.**

| family | physics | source / absorptivity | mesh | domain | time step | ends |
|---|---|---|---|---|---|---|
| track | conduction with latent heat, melt-pool flow (artificial sound speed 25 m/s, pressure diffusivity 0.05 c h), free surface (phase field φ, 50 µm gas layer, interface width 0.7 h, mobility 3 m/s, gas damping 10⁶ /s) | flux where a vertical ray meets the surface; absorptivity 0.65 | 10 µm (5 µm check) | 700 µm long × 300–440 µm wide; plate 350–1010 µm thick + 50 µm gas, sized to the pool | 0.529 µs at 10 µm | L/v + 0.7 ms |
| conduction patch | conduction with latent heat, powder layers (k 0.3 W/(m K)), no flow | Gaussian, absorptivity 0.7724, decay length from the keyhole number: δ = 0.5 · r₀ · 0.4 (Ke − 1.4), at least one element, Ke with absorptivity 0.50 | 10 µm (5 µm check) | 600 × 600 µm, plate 200 µm, 3 layers | 2.5 µs at 10 µm | scan + 3 ms |
| free-surface patch with grains | as the track, over 3 powder layers, plus 30 order parameters (boundary energy 0.9 J/m², width 40 µm, mobility prefactor 0.111, activation 1.5 MJ/mol, melting rate 2 × 10⁵ /s, solidification rate 10⁵ /s, selection exponent 4), undercooling nucleation (site density 3.7 × 10¹³ /m³, mean undercooling 5 K, spread 2 K) | absorptivity 0.7724, decay length 45 µm | 10 µm | 600 × 600 µm, plate 200 µm (400 µm at keyhole points), 3 layers of 3 tracks of 310 µm | 0.5 µs | scan held until solid; ends when all is solid |

**Scan of the patches.** 3 tracks per layer, serpentine. The first layer is along y (conduction patches) or x
(free-surface patches); each layer rotates by the stated angle. Dwells are 0.2 ms (conduction) or 1 ms (free surface)
between tracks, and 2.5 ms or 3 ms between layers.

**Reports used.**
- `process_state`: peak temperature, melt count, and the freezing gradient G, cooling rate and freezing direction per
  element.
- `defect_indicators`: unmelted deposited elements in a void region between the outer track axes, as connected voids;
  per track the pool width and depth, the overlap index (H/W)² + (t/D)², the keyhole number and the regime.
- `pore_tracers`: 1 % of the powder volume released as gas when powder first melts, 10 µm median diameter,
  log-normal spread 0.3, advected and Stokes rise, trapped on freezing; gas pockets counted at the end with φ.

**Reduction of a track.** Depth and width of the peak-temperature isotherm on the cross sections of the middle 40 %
of the track, below the initial plate surface, the mean of the liquidus and solidus isotherms. Grain statistics of a
free-surface patch:
1. Each solid metal node (φ > 0.5, max η > 0.5) takes its largest order parameter.
2. 15° grains are segmented with cubic symmetry.
3. Mean linear intercepts are taken along x, y and BD over the built layers between the outer tracks.
4. The ⟨100⟩ ∥ BD share and the full-constraint Taylor factor are computed along BD.

---

## 3. Cost of a full build (not run)

The reference box (600 × 600 µm, 180 µm plate, 12 layers of 40 µm, 5 tracks of 440 µm per layer, dwells of 1 ms and
3 ms). Timing probes of 200–1000 steps, extrapolated to the end time:

| deck | elements | dt (µs) | steps | s/step on 8 GPUs | memory | days |
|---|---|---|---|---|---|---|
| pin5 | 2,044,800 | 0.125 | 1,052,000 | 0.79 | 10.0 GB/GPU | 9.7 |
| pin5_flow | 1,900,800 | 0.125 | 1,052,000 | 0.91 | 9.5 GB/GPU | 11.1 |
| pin5_thermal | 1,900,800 | 0.625 | 210,400 | 0.76 | 8.8 GB/GPU | 1.9 |
| pin2 | 31,950,000 | 0.02 | 6,575,000 | 12.41 (est.) | 1.25 TB total | 944.7 |
| pin2_thermal | 29,700,000 | 0.1 | 1,315,000 | 11.92 (est.) | 1.10 TB total | 181.4 |

- **Scaling of the 5 µm free-surface deck:** 1 GPU 7.09 s/step, 4 GPUs 1.73, 8 GPUs 0.79 (9.0×).
- **Memory:** about 37–40 kB per element in float64.
- **The 2 µm thermal deck ran out of memory** at 142 GB per GPU on 8 GPUs.
- **Decomposition** is in one-dimensional slabs (each rank has two neighbours); one rank sent 12 GB in 1000 steps.

---

## 4. Development needs

### 4.1 Absorption in a deep vapour depression (keyhole)

- **Evidence.** The free-surface tracks reproduce the measured AM Bench sections to rms of ln 0.151 in depth and 0.122
  in width (Table 6.1). The error grows with the keyhole: −26 % in depth at D4σ 49 µm. The source deposits the flux
  where a vertical ray meets the surface and has no reflections inside the depression.
- **Suggested.** An absorptivity that rises with the aspect ratio of the depression (multiple Fresnel reflections in a
  cone or cylinder), or a ray trace on φ.
- **Acceptance.** The seven AM Bench tracks within 10 % in depth without refitting the flat-surface absorptivity.

### 4.2 Powder-scale effects behind the amount of lack of fusion

- **Evidence.**
  - The conduction patches get lack of fusion yes/no right in 18 of 19 published points with a measured density
    (Table 6.3).
  - The amount is about ten times low: 0.1–0.7 % unmelted against 1.8–6.9 % measured.
  - At 5 µm the amount deep in the regime is converged (0.74 → 0.66 %; Table 6.4), so the gap is not resolution.
- **Suggested.**
  - (a) A stochastic powder layer: packing fraction and its spread per element, and the effective layer thickness
    after densification.
  - (b) A sub-element unmelted fraction from the peak-temperature field.
  - (c) A powder-resolved option for small boxes.
- **Acceptance.** Three published lack-of-fusion builds within a factor of 2:

| build | P | v | hatch | layer | measured lack of fusion |
|---|---|---|---|---|---|
| Watring et al. 2020 BC1 | 168 W | 1475 mm/s | 100 µm | 30 µm | 6.62 % (CT, 1 µm) |
| Liu et al. 2023 S1 | 210 W | 1200 mm/s | 100 µm | 40 µm | 3.46 % (optical) |
| Sharma et al. 2024 #19 | 180 W | 960 mm/s | 110 µm | 40 µm | 3.0 % (Archimedes) |

### 4.3 Long dwells and cooling between layers

- **Evidence.** The explicit step (0.125 µs at 5 µm with flow, 0.625 µs thermal) makes every millisecond of dwell cost
  1600–8000 steps. Industrial dwells (seconds) are out of reach, so the decks use 0.2–1 ms and 2.5–3 ms.
- **Evidence on cooling.** A three-layer patch solidifies 2–3 times slower than a single track: median cooling rate
  1.2–3.8 × 10⁵ K/s against 2.2 × 10⁵ – 1.2 × 10⁶ K/s (Tables 6.2, 6.5). The thermal history between tracks and
  layers matters to the microstructure.
- **Suggested.** Switch to an implicit thermal step when no element is liquid and back to the explicit flow step when
  the beam turns on; or sub-cycle the flow only inside the liquid.
- **Acceptance.** A 12-layer column with 1 s dwells at 5 µm within 2× the cost of the present 3 ms dwells.

### 4.4 Memory and the 2 µm scale

- **Evidence.** Section 3.
- **Suggested.**
  - (a) float32 storage for explicit process decks;
  - (b) adaptive mesh refinement around the pool and the mushy zone;
  - (c) 2-D or 3-D domain decomposition.
- **Acceptance.** The reference box at 2.5 µm, thermal, under 200 GB per GPU on 8 GPUs.

### 4.5 Keyhole and closure pores

- **Evidence.**
  - In the valid free-surface patches (Table 6.5), gas pockets appear only with deeper pools: 0.0098–0.0195 % at
    Ke 16.5–21.5.
  - With 3–4 pockets per patch, the statistics are too small for a porosity law.
  - The keyhole patches at Ke 28–46 were superseded by the second note (Section 5.3 there).
- **Suggested.** A pocket statistic over many tracks (count and size per mm of track against Ke and depression depth),
  and collapse criteria checked against published keyhole porosity (e.g. Gan et al. 2021, Nat. Commun. 12, 2379).
- **Acceptance.** Keyhole porosity of the published points within a factor of 2:

| build | P | v | measured density |
|---|---|---|---|
| 1 | 240 W | 300 mm/s | 92.9 % |
| 2 | 400 W | 300 mm/s | 94.8 % |
| 3 | 400 W | 520 mm/s | 97.7 % |

All three: hatch 110 µm, layer 40 µm (Reddy et al. 2024; Sharma et al. 2024).

### 4.6 Grain-structure reduction

- **Evidence.** The grain field is stored as 30 order parameters on the nodes, and orientations are reused across
  them. The grain statistics of Table 6.5 needed a separate segmentation.
- **Suggested.** A `grain_statistics` report:
  - the grain table (connected components per order parameter, with their orientation);
  - mean linear intercepts along x, y and BD of the 15° grains (at least 212 µm³);
  - aspect ratio, ⟨100⟩ ∥ BD share and Taylor factor of the top layers.

### 4.7 Run progress and restart

- **Evidence.** A decomposed run writes nothing until it ends: a 3–5 h patch cannot be followed, and a failure at
  12–15 ms (Section 4.9) is seen only at the end.
- **Suggested.** A progress line every N steps (time, steps, liquid elements, ∫φ dV), and checkpoints of the explicit
  state.

### 4.8 Unmelted powder under a free surface (high priority)

- **Evidence.**
  - In the free-surface patches with three powder layers, a patch that fuses completely keeps its metal: the mean φ
    over the built region is 0.97–0.99.
  - A patch that leaves powder unmelted loses it as gas: the mean φ is 0.20–0.52 in five patches (Table 6.5).
  - In those patches φ falls monotonically with height to 0 in layer 3, although the peak temperature there reaches
    1700–3000 K.
  - `defect_indicators` then reports the gas as 42–80 % unmelted.

  The defect that matters most in a process window, lack of fusion, therefore cannot be studied with the free surface.
- **Suggested.**
  - Keep φ = 1 in powder that has never melted, so that `phase_advection` and the profile-keeping term act only in
    molten or once-molten material.
  - Densify the powder on melting by a mass balance (packing to solid), not by erosion.
  - Add ∫φ dV against the deposited metal to the run history.
- **Acceptance.** The 200 W / 960 mm/s three-layer patch (Table 6.5) keeps ∫φ within 2 % of the deposited metal after
  densification, and its unmelted share agrees with the conduction patch at the same point.

### 4.9 Stability of the explicit free-surface step in keyhole patches

- **Evidence.** The three keyhole patches went non-finite with dt = 0.5 µs, the 10 µm step used for the free-surface
  patches:

| patch | P | v | non-finite at |
|---|---|---|---|
| 1 | 240 W | 300 mm/s | 12.35 ms |
| 2 | 400 W | 300 mm/s | 14.95 ms |
| 3 | 400 W | 520 mm/s | 12.27 ms |

  The 10 µm single tracks at the same points (step 0.529 µs, with the flow speed bound of the track decks) ran stably.
  The instability therefore comes from the deeper multi-layer pool and not from the step alone.
- **Suggested.** A step limit that includes the liquid speed and the recoil pressure, or an adaptive step that halves
  on a non-finite field and resumes from the last good state.
- **Outcome.** Tested on the updated version: the three keyhole decks finish (second note, Section 5.7).

---

## 5. What worked (for the record)

1. **Pool data across the window.** An analytic pool law fitted only on the 39 single tracks of the window (Table 6.2)
   predicts the seven measured AM Bench sections (Table 6.1) to rms of ln 0.097 in depth
   and 0.124 in width. That is three to five times better than a Gaussian conduction
   pool, and it was learned without the measurements. The law is D = D_c[1 + a(Ke − Ke₀)], W = W_c b (d/67 µm)^m, with
   a 0.0313, Ke₀ 14.08, b 0.757, m 0.412.
2. **Lack-of-fusion onset** from the conduction patches: 18 of 19 published points right, unchanged at 5 µm.
3. **Solidification conditions** (G, R, cooling rate, freezing direction) across the window. The freezing direction
   turns sideways in keyhole pools: the median |cos| to BD is 0.13–0.36 at Ke 44–58, against 0.65–0.73 in conduction
   and transition tracks.
4. **Decomposed runs.** The two-rank self-test gives the single-rank result exactly. The 5 µm free-surface reference deck
   speeds up 9.0× on 8 GPUs.

---

## 6. Tables

### 6.1 Validation: the seven AM Bench 2022 single tracks (NIST AMB2022-03, bare plate, 23.5 °C; free-surface tracks, 10 µm)

| line | P (W) | v (mm/s) | D4σ (µm) | depth measured | width measured | depth PINNACLE | width PINNACLE | depth error (%) | width error (%) | wall (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 285 | 960 | 67 | 139.7 | 136.3 | 126.3 | 148.0 | -9.6 | +8.6 | 208 |
| 1.1 | 285 | 960 | 49 | 227.2 | 106.2 | 168.5 | 126.4 | -25.8 | +19.0 | 329 |
| 1.2 | 285 | 960 | 82 | 102.4 | 141.7 | 110.5 | 157.8 | +7.9 | +11.4 | 229 |
| 2.1 | 285 | 1200 | 67 | 109.7 | 112.9 | 105.6 | 135.9 | -3.8 | +20.4 | 185 |
| 2.2 | 285 | 800 | 67 | 176.5 | 156.1 | 149.0 | 153.6 | -15.5 | -1.6 | 264 |
| 3.1 | 325 | 960 | 67 | 166.1 | 134.3 | 143.7 | 150.6 | -13.4 | +12.2 | 231 |
| 3.2 | 245 | 960 | 67 | 116.9 | 129.4 | 110.1 | 140.7 | -5.8 | +8.7 | 191 |

### 6.2 Single tracks across the window (free surface, 10 µm, 80 °C plate; B: published process points, C: variations about the reference)

The keyhole number Ke is Gan et al. (2021) with absorptivity 0.70 and r₀ = D4σ/2. G, R, cooling rate and |cos| of the
freezing direction to BD are medians over the melted elements.

| deck | P (W) | v (mm/s) | D4σ (µm) | plate (°C) | Ke | depth (µm) | width (µm) | D/W | G (K/m) | R (m/s) | cooling (K/s) | |cos| to BD | wall (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C01 | 168 | 1475 | 77 | 80 | 10.9 | 55.3 | 104.1 | 0.53 | 8.10e+06 | 0.161 | 1.24e+06 | 0.72 | 162 |
| C02 | 330 | 1770 | 77 | 80 | 19.6 | 81.6 | 130.2 | 0.63 | 7.59e+06 | 0.129 | 8.29e+05 | 0.70 | 158 |
| C03 | 220 | 1180 | 77 | 80 | 16.0 | 80.1 | 130.6 | 0.61 | 7.42e+06 | 0.127 | 7.92e+05 | 0.71 | 177 |
| C04 | 210 | 1200 | 77 | 80 | 15.1 | 75.7 | 124.4 | 0.61 | 7.70e+06 | 0.128 | 8.34e+05 | 0.70 | 174 |
| C05 | 228 | 950 | 77 | 80 | 18.5 | 96.4 | 147.6 | 0.65 | 6.47e+06 | 0.114 | 6.21e+05 | 0.70 | 204 |
| C06 | 270 | 800 | 77 | 80 | 23.8 | 129.1 | 164.0 | 0.79 | 6.05e+06 | 0.102 | 4.89e+05 | 0.66 | 253 |
| C07 | 200 | 900 | 80 | 80 | 15.7 | 88.6 | 145.5 | 0.61 | 6.66e+06 | 0.116 | 6.50e+05 | 0.70 | 202 |
| C08-C27 | 300 | 1300 | 80 | 80 | 19.6 | 93.1 | 144.6 | 0.64 | 6.60e+06 | 0.123 | 6.70e+05 | 0.70 | 181 |
| C09 | 240 | 1400 | 77 | 80 | 16.0 | 75.4 | 122.3 | 0.62 | 7.72e+06 | 0.133 | 8.50e+05 | 0.70 | 166 |
| C10 | 240 | 850 | 77 | 80 | 20.6 | 109.8 | 152.9 | 0.72 | 6.30e+06 | 0.109 | 5.51e+05 | 0.68 | 229 |
| C11 | 240 | 300 | 77 | 80 | 34.6 | 251.3 | 248.6 | 1.01 | 4.79e+06 | 0.069 | 2.67e+05 | 0.58 | 1027 |
| C12 | 320 | 850 | 77 | 80 | 27.4 | 143.0 | 169.8 | 0.84 | 6.00e+06 | 0.097 | 4.65e+05 | 0.64 | 259 |
| C13 | 320 | 1400 | 77 | 80 | 21.4 | 96.4 | 144.2 | 0.67 | 7.13e+06 | 0.120 | 6.86e+05 | 0.69 | 173 |
| C14 | 400 | 300 | 77 | 80 | 57.7 | 647.4 | 200.3 | 3.23 | 2.93e+06 | 0.090 | 2.16e+05 | 0.13 | 2523 |
| C15 | 400 | 1400 | 77 | 80 | 26.7 | 116.1 | 154.5 | 0.75 | 6.34e+06 | 0.114 | 5.78e+05 | 0.67 | 188 |
| C16 | 400 | 960 | 77 | 80 | 32.2 | 161.4 | 176.9 | 0.91 | 5.69e+06 | 0.096 | 4.54e+05 | 0.63 | 293 |
| C17 | 120 | 520 | 77 | 80 | 13.1 | 82.0 | 149.3 | 0.55 | 6.20e+06 | 0.112 | 6.01e+05 | 0.73 | 266 |
| C18 | 180 | 960 | 77 | 80 | 14.5 | 78.8 | 132.1 | 0.60 | 7.18e+06 | 0.125 | 7.55e+05 | 0.71 | 191 |
| C19 | 400 | 520 | 77 | 80 | 43.8 | 373.4 | 223.1 | 1.67 | 4.36e+06 | 0.095 | 3.27e+05 | 0.36 | 842 |
| C20 | 360 | 960 | 77 | 80 | 29.0 | 144.3 | 169.1 | 0.85 | 6.02e+06 | 0.098 | 4.78e+05 | 0.64 | 258 |
| C21 | 250 | 1300 | 80 | 80 | 16.4 | 80.8 | 136.0 | 0.59 | 7.38e+06 | 0.127 | 7.80e+05 | 0.71 | 172 |
| C22-C26 | 250 | 900 | 80 | 80 | 19.7 | 106.9 | 159.0 | 0.67 | 6.21e+06 | 0.110 | 5.57e+05 | 0.70 | 228 |
| C23-C28 | 350 | 900 | 80 | 80 | 27.5 | 144.4 | 176.8 | 0.82 | 6.13e+06 | 0.093 | 4.69e+05 | 0.65 | 283 |
| C24 | 250 | 1100 | 80 | 80 | 17.8 | 91.8 | 146.7 | 0.63 | 6.88e+06 | 0.116 | 6.63e+05 | 0.70 | 187 |
| C25 | 350 | 1300 | 80 | 80 | 22.9 | 107.2 | 154.0 | 0.70 | 6.58e+06 | 0.115 | 5.92e+05 | 0.69 | 191 |
| spot49 | 285 | 960 | 49 | 80 | 45.2 | 171.1 | 127.6 | 1.34 | 4.77e+06 | 0.145 | 5.18e+05 | 0.49 | 244 |
| spot60 | 285 | 960 | 60 | 80 | 33.4 | 139.7 | 136.9 | 1.02 | 5.74e+06 | 0.124 | 5.50e+05 | 0.60 | 200 |
| spot70 | 285 | 960 | 70 | 80 | 26.5 | 124.5 | 152.5 | 0.82 | 6.11e+06 | 0.114 | 5.40e+05 | 0.65 | 234 |
| spot90 | 285 | 960 | 90 | 80 | 18.2 | 104.9 | 168.0 | 0.62 | 6.22e+06 | 0.103 | 5.41e+05 | 0.71 | 243 |
| spot110 | 285 | 960 | 110 | 80 | 13.5 | 92.5 | 178.6 | 0.52 | 6.31e+06 | 0.098 | 5.46e+05 | 0.73 | 267 |
| power200 | 200 | 960 | 77 | 80 | 16.1 | 85.2 | 140.1 | 0.61 | 6.95e+06 | 0.121 | 6.87e+05 | 0.70 | 192 |
| power245 | 245 | 960 | 77 | 80 | 19.7 | 101.6 | 149.2 | 0.68 | 6.40e+06 | 0.114 | 5.97e+05 | 0.69 | 204 |
| power325 | 325 | 960 | 77 | 80 | 26.2 | 131.7 | 163.3 | 0.81 | 6.04e+06 | 0.103 | 4.99e+05 | 0.65 | 238 |
| power370 | 370 | 960 | 77 | 80 | 29.8 | 147.8 | 176.1 | 0.84 | 5.88e+06 | 0.098 | 4.69e+05 | 0.64 | 269 |
| speed600 | 285 | 600 | 77 | 80 | 29.1 | 167.8 | 195.6 | 0.86 | 5.40e+06 | 0.089 | 3.96e+05 | 0.64 | 381 |
| speed800 | 285 | 800 | 77 | 80 | 25.2 | 133.8 | 173.1 | 0.77 | 5.93e+06 | 0.100 | 4.72e+05 | 0.66 | 259 |
| speed1200 | 285 | 1200 | 77 | 80 | 20.5 | 98.9 | 147.5 | 0.67 | 6.87e+06 | 0.120 | 6.58e+05 | 0.69 | 180 |
| speed1400 | 285 | 1400 | 77 | 80 | 19.0 | 87.1 | 136.2 | 0.64 | 7.27e+06 | 0.124 | 7.42e+05 | 0.70 | 166 |
| amb_ref | 285 | 960 | 77 | 80 | 23.0 | 117.5 | 159.5 | 0.74 | 6.05e+06 | 0.111 | 5.40e+05 | 0.68 | 222 |

### 6.3 Conduction patches (3 layers × 3 tracks, 10 µm; D: published process points, E: variations about the reference)

The overlap index is the per-track mean from the patch's own pool. The unmelted share and the voids are in the
region between the outer track axes. "Reported" is the regime the article reports; "RD" is the measured relative
density.

| deck | P | v | D4σ | hatch | layer | rotation | Ke | pool W | pool D | overlap | unmelted (%) | voids | largest void (µm) | reported | RD (%) | wall (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D_C01 | 168 | 1475 | 77 | 100 | 30 | 67 | 8.7 | 131 | 70 | 0.77 | 0.741 | 5 | 31 | LOF | 93.09 | 505 |
| D_C02 | 330 | 1770 | 77 | 100 | 30 | 67 | 15.6 | 141 | 126 | 0.59 | 0.241 | 2 | 26 | LOF | 99.77 | 500 |
| D_C03 | 220 | 1180 | 77 | 100 | 30 | 67 | 12.7 | 158 | 107 | 0.50 | 0.167 | 2 | 21 | dense | 99.93 | 577 |
| D_C04 | 210 | 1200 | 77 | 100 | 40 | 67 | 12.0 | 156 | 106 | 0.57 | 0.319 | 4 | 28 | LOF | 96.54 | 576 |
| D_C05 | 228 | 950 | 77 | 100 | 40 | 67 | 14.7 | 207 | 130 | 0.41 | 0.069 | 2 | 20 | dense | 99.85 | 613 |
| D_C06 | 270 | 800 | 77 | 100 | 40 | 67 | 19.0 | 221 | 172 | 0.32 | 0.000 | 0 | 0 | keyhole | 98.74 | 659 |
| D_C07 | 200 | 900 | 80 | 120 | 30 | 67 | 12.5 | 161 | 117 | 0.63 | 0.015 | 1 | 12 | dense | 99.76 | 578 |
| D_C08 | 300 | 1300 | 80 | 120 | 30 | 67 | 15.6 | 155 | 136 | 0.66 | 0.015 | 1 | 12 | dense | 99.88 | 525 |
| D_C09 | 240 | 1400 | 77 | 110 | 40 | 67 | 12.7 | 153 | 107 | 0.71 | 0.240 | 4 | 26 | LOF | 98.17 | 558 |
| D_C10 | 240 | 850 | 77 | 110 | 40 | 67 | 16.3 | 213 | 147 | 0.43 | 0.013 | 1 | 12 | dense | 99.33 | 641 |
| D_C11 | 240 | 300 | 77 | 110 | 40 | 67 | 27.5 | 332 | 246 | 0.16 | 0.000 | 0 | 0 | keyhole | 92.90 | 1093 |
| D_C12 | 320 | 850 | 77 | 110 | 40 | 67 | 21.8 | 223 | 191 | 0.37 | 0.000 | 0 | 0 | dense | 99.71 | 652 |
| D_C13 | 320 | 1400 | 77 | 110 | 40 | 67 | 17.0 | 185 | 137 | 0.54 | 0.063 | 2 | 20 | dense | 98.73 | 559 |
| D_C14 | 400 | 300 | 77 | 110 | 40 | 67 | 45.8 | 367 | 269 | 0.14 | 0.000 | 0 | 0 | keyhole | 94.78 | 1113 |
| D_C15 | 400 | 1400 | 77 | 110 | 40 | 67 | 21.2 | 197 | 176 | 0.47 | 0.025 | 2 | 12 | cracks | 98.54 | 554 |
| D_C16 | 400 | 960 | 77 | 110 | 40 | 67 | 25.6 | 233 | 217 | 0.35 | 0.000 | 0 | 0 | dense | 99.57 | 634 |
| D_C17 | 120 | 520 | 77 | 110 | 40 | 67 | 10.4 | 195 | 106 | 0.50 | 0.013 | 1 | 12 | dense | 99.00 | 783 |
| D_C18 | 180 | 960 | 77 | 110 | 40 | 67 | 11.5 | 170 | 101 | 0.64 | 0.114 | 3 | 20 | LOF | 97.00 | 610 |
| D_C19 | 400 | 520 | 77 | 110 | 40 | 67 | 34.8 | 312 | 261 | 0.19 | 0.000 | 0 | 0 | keyhole | 97.70 | 805 |
| D_C20 | 360 | 960 | 77 | 110 | 40 | 67 | 23.1 | 230 | 200 | 0.35 | 0.000 | 0 | 0 | dense | 99.30 | 621 |
| D_C21 | 250 | 1300 | 80 | 110 | 40 | 67 | 13.0 | 168 | 112 | 0.62 | 0.139 | 3 | 21 | dense | – | 567 |
| D_C22 | 250 | 900 | 80 | 110 | 40 | 67 | 15.6 | 219 | 143 | 0.42 | 0.013 | 1 | 12 | dense | – | 629 |
| D_C23 | 350 | 900 | 80 | 110 | 40 | 67 | 21.9 | 232 | 198 | 0.34 | 0.000 | 0 | 0 | dense | – | 642 |
| D_C24 | 250 | 1100 | 80 | 110 | 30 | 67 | 14.1 | 164 | 127 | 0.53 | 0.034 | 2 | 12 | dense | – | 540 |
| D_C25 | 350 | 1300 | 80 | 110 | 30 | 67 | 18.2 | 196 | 157 | 0.46 | 0.017 | 1 | 12 | dense | – | 521 |
| D_C26 | 250 | 900 | 80 | 110 | 20 | 67 | 15.6 | 190 | 143 | 0.42 | 0.000 | 0 | 0 | dense | – | 528 |
| D_C27 | 300 | 1300 | 80 | 110 | 20 | 67 | 15.6 | 151 | 136 | 0.56 | 0.000 | 0 | 0 | dense | – | 476 |
| D_C28 | 350 | 900 | 80 | 110 | 20 | 67 | 21.9 | 196 | 197 | 0.37 | 0.000 | 0 | 0 | dense | – | 532 |
| E_rot0 | 285 | 960 | 77 | 110 | 40 | 0 | 18.3 | 158 | 159 | 0.57 | 0.000 | 0 | 0 | – | – | 616 |
| E_rot45 | 285 | 960 | 77 | 110 | 40 | 45 | 18.3 | 173 | 159 | 0.51 | 0.000 | 0 | 0 | – | – | 622 |
| E_rot60 | 285 | 960 | 77 | 110 | 40 | 60 | 18.3 | 187 | 159 | 0.48 | 0.013 | 1 | 12 | – | – | 619 |
| E_rot67 | 285 | 960 | 77 | 110 | 40 | 67 | 18.3 | 202 | 159 | 0.45 | 0.013 | 1 | 12 | – | – | 610 |
| E_rot90 | 285 | 960 | 77 | 110 | 40 | 90 | 18.3 | 201 | 159 | 0.46 | 0.000 | 0 | 0 | – | – | 616 |
| E_hatch90 | 285 | 960 | 77 | 90 | 40 | 90 | 18.3 | 209 | 163 | 0.31 | 0.000 | 0 | 0 | – | – | 615 |
| E_hatch130 | 285 | 960 | 77 | 130 | 40 | 90 | 18.3 | 188 | 157 | 0.64 | 0.000 | 0 | 0 | – | – | 608 |
| E_hatch150 | 285 | 960 | 77 | 150 | 40 | 90 | 18.3 | 198 | 157 | 0.79 | 0.000 | 0 | 0 | – | – | 614 |
| E_hatch170 | 285 | 960 | 77 | 170 | 40 | 90 | 18.3 | 173 | 150 | 1.12 | 1.503 | 10 | 50 | – | – | 616 |
| E_layer30 | 285 | 960 | 77 | 110 | 30 | 90 | 18.3 | 200 | 159 | 0.43 | 0.000 | 0 | 0 | – | – | 563 |
| E_layer50 | 285 | 960 | 77 | 110 | 50 | 90 | 18.3 | 210 | 159 | 0.48 | 0.000 | 0 | 0 | – | – | 675 |
| E_layer60 | 285 | 960 | 77 | 110 | 60 | 90 | 18.3 | 223 | 159 | 0.48 | 0.000 | 0 | 0 | – | – | 718 |
| E_spot60 | 285 | 960 | 60 | 110 | 40 | 90 | 26.5 | 184 | 187 | 0.50 | 0.000 | 0 | 0 | – | – | 601 |
| E_spot100 | 285 | 960 | 100 | 110 | 40 | 90 | 12.3 | 209 | 133 | 0.43 | 0.000 | 0 | 0 | – | – | 609 |

### 6.4 Element-size check (5 µm against 10 µm)

| deck | element (µm) | result | largest void (µm) | cost |
|---|---|---|---|---|
| A_amb_0 | 10 | pool D 126.3 µm, W 148.0 µm | – | 208 s on one GPU |
| A_amb_0_h5 | 5 | pool D 124.3 µm, W 155.5 µm | – | 6594 s on cuda:5 |
| D_C01 | 10 | unmelted 0.741 %, 5 voids | 31 | 505 s on one GPU |
| D_C01_h5 | 5 | unmelted 0.655 %, 6 voids | 27 | 17455 s on cuda:5 |
| E_hatch150 | 10 | unmelted 0.000 %, 0 voids | 0 | 614 s on one GPU |
| E_hatch150_h5 | 5 | unmelted 0.051 %, 2 voids | 18 | 10303 s on cuda:6 cuda:7 |
| E_hatch170 | 10 | unmelted 1.503 %, 10 voids | 50 | 616 s on one GPU |
| E_hatch170_h5 | 5 | unmelted 2.993 %, 4 voids | 68 | 10239 s on cuda:6 cuda:7 |

### 6.5 Free-surface patches with grains and pore tracers (3 layers × 3 tracks of 310 µm, 10 µm)

The mean φ is over the built region (±100 µm about the centre). The gas porosity is that of the trapped tracers
(an input-dependent quantity: 1 % powder gas). Pockets are enclosed gas at the end. Intercepts are for 15° grains,
along x / y / BD. Patches with mean φ < 0.9 have lost their unmelted powder (Section 4.8); their lack-of-fusion
value is the lost metal and their grain statistics are not given.

| patch | P | v | D4σ | hatch | layer | rotation | elements | mean φ | gas pores (%) | pockets (%) | unmelted (%) | intercept x/y/BD (µm) | ⟨100⟩∥BD | M_BD | wall / note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F_rot90 | 285 | 960 | 77 | 110 | 40 | 90 | 133,200 | 0.985 | 0.039 | 0.0098 | 0.0 | 65/51/28 | 0.14 | 3.10 | 11650 s |
| F_rot67 | 285 | 960 | 77 | 110 | 40 | 67 | 133,200 | 0.976 | 0.057 | 0.0000 | 0.0 | 47/47/31 | 0.01 | 3.27 | 11413 s |
| F_rot45 | 285 | 960 | 77 | 110 | 40 | 45 | 133,200 | 0.986 | 0.013 | 0.0000 | 0.0 | 57/81/27 | 0.02 | 3.23 | 11477 s |
| F_hatch150 | 285 | 960 | 77 | 150 | 40 | 90 | 133,200 | 0.982 | 0.061 | 0.0000 | 0.0 | 74/52/32 | 0.05 | 3.04 | 11593 s |
| F_hatch170 | 285 | 960 | 77 | 170 | 40 | 90 | 133,200 | 0.200 | 0.065 | 0.0000 | 80.3 | – | – | – | 8330 s; INVALID (metal lost) |
| F_power200 | 200 | 960 | 77 | 110 | 40 | 90 | 133,200 | 0.523 | 0.085 | 0.0000 | 42.0 | – | – | – | 11306 s; INVALID (metal lost) |
| F_power370 | 370 | 960 | 77 | 110 | 40 | 90 | 133,200 | 0.989 | 0.020 | 0.0195 | 0.0 | 92/71/28 | 0.00 | 3.36 | 12589 s |
| F_speed600 | 285 | 600 | 77 | 110 | 40 | 90 | 133,200 | 0.967 | 0.047 | 0.0098 | 0.0 | 68/75/40 | 0.00 | 3.28 | 13832 s |
| F_speed1400 | 285 | 1400 | 77 | 110 | 40 | 90 | 133,200 | 0.276 | 0.082 | 0.0000 | 63.2 | – | – | – | 10510 s; INVALID (metal lost) |
| F_C01 | 168 | 1475 | 77 | 100 | 30 | 67 | 122,400 | 0.407 | 0.063 | 0.0000 | 56.0 | – | – | – | 10326 s; INVALID (metal lost) |
| F_C09 | 240 | 1400 | 77 | 110 | 40 | 67 | 133,200 | 0.286 | 0.066 | 0.0000 | 66.2 | – | – | – | 10288 s; INVALID (metal lost) |
| F_C11 | 240 | 300 | 77 | 110 | 40 | 67 | 205,200 | – | – | – | – | – | – | – | unstable at dt 0.5 µs; superseded: see the second note |
| F_C14 | 400 | 300 | 77 | 110 | 40 | 67 | 205,200 | – | – | – | – | – | – | – | unstable at dt 0.5 µs; superseded: see the second note |
| F_C19 | 400 | 520 | 77 | 110 | 40 | 67 | 205,200 | – | – | – | – | – | – | – | unstable at dt 0.5 µs; superseded: see the second note |
