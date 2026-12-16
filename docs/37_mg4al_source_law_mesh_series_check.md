# 37. Extruded Mg-4Al in compression and unloading: the hardening law of the source and a mesh series (case A7, second stage)

Made 2026-12-15 with PINNACLE branch `feat/twin-boundary-fracture` at 05f09c3 (Phase 70,
ADR 0086: `hardening_law = saturation` of `dislocation_density_cp`, slip family
`pyramidal_ca2`; made for this case). This document belongs to
`docs/17_twin_boundary_fracture_research_plan.md`, §7 (case A7) and items 28 (4) and 31; it
continues `docs/34` (first run, Taylor hardening fitted to one system: −136 MPa at −1.86 %
against −94 MPa measured, cause open).

**State: run** on the workstation (64, 512 elements) and on the compute host (1,728, 4,096
and 13,824 elements); ledger rows `twin-A7-source-law` and `twin-A7-mesh-series`; commands in
`docs/reproduce_twin.md` §20. The data set of the source is on the workstation and is not in
this repository.

**Tier (PROJECT_GUIDELINES §5):** two comparisons, both stated without a claim of
agreement. Tier 4: the measured stress-strain curve and the measured twin area fractions of
(yaghoobi 2022 detwinning). Tier 3: the calibrated simulation of the same source, digitized
from its Fig. 4(a) (`data/extracted/mg4al_yaghoobi2022_fig4a_simulation.csv`, reading
uncertainty 2 MPa). With the law of the source the stress at −1.86 % is −117 MPa on 8³
elements and −106 MPa on 24³ (measured −94, simulation of the source −98, on 72³). On 24³
the root mean square of nine stress differences is 15.0 MPa to the measurement and 9.5 MPa
to the simulation of the source, where the simulation of the source itself stands 11.6 MPa
from the measurement. The two finest meshes move toward the simulation of the source; the
series does not reach its mesh, so the rest (8 MPa at −1.86 %) is not assigned to a cause.

## 1. Question

`docs/34` left three candidates for the 45 % of excess stress: the hardening law, the
pyramidal family, and the element size. The paper of the source and its material routine
(`calculatePlasticity.cc` of the data set) were read on 2026-12-15. Two questions follow.
Does the run reproduce the curve once the law is that of the source? Does a series of
meshes on the whole microstructure close what remains?

## 2. What the source's model is, and what was carried over

Read from the paper (Table 1, Table 3, §3) and from the input files of the data set:

| part of the source's model | here |
|---|---|
| slip: basal, prismatic, second-order pyramidal `{11-22}<11-23>` with resistances 5, 45, 70 MPa [reported_table] | the same (`pyramidal_ca2`, Phase 70) |
| hardening `ds^a = sum_b q h0^b (1 − s^b/s_s^b)^(a^b) |dγ^b|`, `q = 1` between all systems, `h0` 7,000 / 12,000 / 10,000 MPa [reported_table], saturation 20 / 97 / 150 MPa and exponent 1 / 1 / 2 [input file] | the same (`hardening_law = saturation`, `q_lat = 1`) |
| twin systems harden slip with modulus 10 MPa [input file]; their own resistances stay at the initial values | the same (`saturation_twin_h0 = 10`) |
| a twin forms and grows in the untwinned volume at 21 MPa (operation A) [reported_table] | `twin_tau_c0 = 21` |
| the twinned volume is a child with its own lattice; it grows by slip-like propagation inside the child at 16 MPa (operation B) and shrinks at 16 MPa (operations C and D) | no child lattice: the twin is a shear of the parent with a volume fraction; it shrinks at 16 MPa (`twin_detwin_tau_c0`) |
| rate independent | rate dependent, exponent 20, reference rate equal to the strain rate [assumed] |
| 72³ = 373,248 elements on 144³ voxels, 1,167 grains | 4³ to 24³ elements, each with the lattice of the voxel at its center |
| boundary conditions of the calibration: three faces held in their normal direction, one displaced, two free | the same |

Nothing was fitted. Every number of the deck carries its provenance in the header of
`decks/twin/A7_mg4al_source_law.i`.

## 3. Result with the law of the source

Stress in MPa at five strains of the compression and four after the reversal; the last
columns are the twin volume fraction at the three strains of the reported area fractions
and the wall time (64 and 512 elements: workstation, two threads; the others: compute
host, eight threads).

| run | elements | −0.20 % | −0.50 % | −1.00 % | −1.50 % | −1.86 % | back −1.50 % | back −1.00 % | back −0.50 % | back 0 % | rms to measured | rms to source's simulation | twin −1.17 % | twin −1.86 % | twin back −1.24 % | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| measured (data set; twin: reported area fraction) | | −77.1 | −80.2 | −84.1 | −92.5 | −94.0 | 19.3 | 58.7 | 81.5 | 105.2 | | | 0.14 | 0.22 | 0.18 | |
| simulation of the source [digitized] | 373,248 | −54.1 | −71.7 | −85.8 | −93.8 | −97.6 | 6.5 | 45.7 | 65.8 | 108.9 | 11.6 | | | | | |
| Taylor law of `docs/34` | 512 | | | | | −136 | | | | | | | | 0.18 | | 1,241 |
| one eighth of the microstructure | 64 | −55.8 | −78.3 | −95.6 | −105.4 | −110.1 | −3.1 | 49.6 | 76.8 | 143.9 | 18.6 | 14.5 | 0.121 | 0.196 | 0.144 | 94 |
| whole microstructure, 8³ | 512 | −57.3 | −82.6 | −101.5 | −112.2 | −117.4 | −6.7 | 52.2 | 83.9 | 160.3 | 24.5 | 21.8 | 0.113 | 0.182 | 0.133 | 801 |
| 12³ | 1,728 | −56.1 | −84.0 | −102.8 | −113.3 | −118.5 | −5.7 | 50.6 | 79.7 | 140.2 | 20.4 | 17.0 | 0.097 | 0.157 | 0.115 | 1,230 |
| 16³ | 4,096 | −56.3 | −79.6 | −97.0 | −106.8 | −111.7 | −2.5 | 49.8 | 77.1 | 145.0 | 19.1 | 15.2 | 0.121 | 0.196 | 0.144 | 3,141 |
| 24³ | 13,824 | −55.5 | −76.6 | −92.5 | −101.4 | −105.9 | 1.8 | 48.8 | 71.7 | 132.5 | 15.0 | 9.5 | 0.127 | 0.208 | 0.154 | 19,423 |
| 8³, formation 21 MPa, growth 16 MPa (§4) | 512 | −52.0 | −75.9 | −95.2 | −105.9 | −111.1 | −7.4 | 50.9 | 81.2 | 156.9 | 22.8 | 18.9 | 0.118 | 0.188 | 0.136 | 2,346 (workstation under load) |
| 12³, formation 21 MPa, growth 16 MPa (§4) | 1,728 | −51.8 | −78.7 | −97.9 | −108.6 | −113.9 | −6.5 | 49.3 | 76.5 | 135.7 | 18.8 | 13.7 | 0.099 | 0.157 | 0.115 | 1,185 |

![Stress and twin fraction against strain: measurement, simulation of the source, mesh series](../figures/twin/A7_mg4al_source_law_series.png)

What the table shows:

1. **The parameter set of the source with its law accounts for 19 MPa of the 42 MPa of
   excess stress.** On the same 512 elements the stress at −1.86 % goes from −136 MPa
   (Taylor law fitted to one system) to −117 MPa; the hardening law, the pyramidal family
   and the twin resistance (21 MPa instead of 16 MPa) changed in the same step. Under the
   Taylor law the densities of several active systems add under the
   square root, and a resistance passes the saturation value of the source's set.
2. **The mesh accounts for a further 12 MPa, and the series has not converged.** The
   stress at −1.86 % is −117.4, −118.5, −111.7 and −105.9 MPa on 8³, 12³, 16³ and 24³
   elements: no change between the two coarse meshes, then 6 to 7 MPa at each step. Each
   mesh takes the lattice of the voxel at the center of every element, so each is another
   sample of the 1,167 grains (459 lattices on 8³), and the twin fraction at −1.86 %
   follows the sample (0.18, 0.16, 0.20, 0.21); part of the differences is this sampling
   effect. The root mean square to the source's simulation falls from 21.8 MPa (8³) to
   9.5 MPa (24³), below the 11.6 MPa between the source's simulation and the measurement.
   A straight line in the element size through the two finest meshes gives −98 MPa at the
   72³ elements of the source [derived; two points, with the sampling effect in both: an
   indication of what the mesh of the source could give, not a result].
3. **The shape of the curve differs from the measurement in the same way as the source's
   own simulation does at small strain** (−54 to −57 MPa at −0.20 % in every run and in the
   source's simulation, −77 MPa measured: neither model has the sharp yield), **and
   departs from both afterwards**: the model hardens by 50 to 62 MPa between −0.2 % and
   −1.86 % (60, 62, 55 and 50 MPa on 8³, 12³, 16³ and 24³), the source's simulation by
   44 MPa, the measurement by 17 MPa.
4. **Twin fraction:** 0.16 to 0.21 at −1.86 % against the reported area fraction 0.22
   (24³: 0.208), and 0.12 to 0.15 after unloading to −1.24 % against 0.18 (24³: 0.154).
   The twins shrink too early on the way back, and the tensile stress at zero strain is
   133 to 160 MPa against 105 MPa measured (24³: 132.5 MPa; the source's simulation:
   109 MPa): once the twins are used up the crystal has to slip.
5. **Solver:** every run converged in at most four Newton iterations a step, without a
   step cut.

## 4. One variant: formation at 21 MPa, growth at 16 MPa

The source's twin grows by two operations: A in the parent at 21 MPa, B inside the child at
16 MPa. The run of §3 has A only. The variant gives the twin the lower resistance once it
has formed: `twin_nucleation_tau_c0 = 21`, `twin_nucleation_lagged = true` (the barrier of
a system that has no twin yet, PINNACLE Phase 68), `twin_tau_c0 = 16`. This is a reading
of the source's two operations in a model without a child lattice, not its model.

| mesh | stress at −1.86 %, MPa: growth at 21 MPa | growth at 16 MPa | twin fraction at −1.86 %: 21 MPa | 16 MPa |
|---|---|---|---|---|
| one eighth, 4³ | −110.1 | −103.4 | 0.196 | 0.203 |
| whole, 8³ | −117.4 | −111.1 | 0.182 | 0.188 |
| whole, 12³ | −118.5 | −113.9 | 0.157 | 0.157 |

The lower growth resistance takes 5 to 7 MPa off the stress at −1.86 % and leaves the
twin fraction where it was. It does not change the hardening between −0.5 % and −1.86 %
(the curves run parallel), and it lowers the stress at −0.2 % to −52 MPa, further from
the measured −77 MPa. The resistance of twin growth is not what separates the model from
the source's simulation.

## 5. What remains, and what was not done

- **The child lattice.** In the source a twinned volume slips on its own, reoriented
  systems and takes part of the strain; by volume averaging the stress of a grain is
  lowered as the twin grows. Here the twinned volume is a shear of the parent. This is
  the largest difference of the two models left, and the candidate for the excess
  hardening between −0.5 % and −1.86 % and for the early end of detwinning. PINNACLE has
  no parent-and-child model in `dislocation_density_cp`; the reorientation at twin
  saturation it has (`twin_reorientation`) acts at a fraction of 1 only.
- **Rate dependence** (exponent 20 against a rate-independent model): not varied.
- **72³ elements** (the mesh of the source) was not run: 24³ took 19,423 s (5.4 h) on
  eight threads of the compute host; 72³ is 27 times as many elements. A mesh between the
  two (32³ or 36³) would say whether the stress goes on falling at the rate of the last
  two steps; it was not run either.
- **No parameter was fitted.** A calibration of the saturation values to the measured
  curve would make the case a fit with a check on the twin fractions; it was not done,
  because the question here was whether the source's set carries over.

Accuracy statement for the report: case A7 is a tier 4 comparison that does not reach
agreement (15.0 MPa root mean square on the finest mesh, on a curve whose plateau is at
80 to 94 MPa; the source's own simulation: 11.6 MPa), and a tier 3 comparison with the
source's simulation to 9.5 MPa root mean square on the finest mesh (−105.9 against
−97.6 MPa at −1.86 %, 8.5 %), with a mesh series that has not converged and a known
difference of the two models (the child lattice).

## 6. Files

| what | where |
|---|---|
| deck | `decks/twin/A7_mg4al_source_law.i` |
| script | `scripts/twin_a7_check.py --law source` (stages `prepare`, `deck`, `run`, `evaluate`, `series`; `--cells N`, `--voxels V`, `--formation-barrier`) |
| digitized simulation of the source | `data/extracted/mg4al_yaghoobi2022_fig4a_simulation.csv` |
| table of §3 | `results/twin/A7/series_source_law.csv` (written by the stage `series`) |
| figure | `figures/twin/A7_mg4al_source_law_series.png` |
| data set | `~/projects/deformation-twinning-and-detwinning-in-extruded-mg-4al` on the workstation (not in the repository) |
