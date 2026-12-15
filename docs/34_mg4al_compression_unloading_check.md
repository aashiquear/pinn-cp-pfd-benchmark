# 34. Extruded Mg-4Al in compression and unloading against the measured curve (case A7, first run)

Made 2026-12-14 with PINNACLE branch `feat/twin-boundary-fracture` at 4e002ab and efdf750
(Phase 48: twinning and detwinning as pseudo-slip in `dislocation_density_cp`; Phases 67
and 68, made for this case: the twin fraction in the local Newton of the implicit slip
update, and the formation barrier of a twin taken at the start of the load step). This
document belongs to `docs/17_twin_boundary_fracture_research_plan.md`, §7 (case A7) and
item 28 (4): the first of the cases against measured data, and the first run of it.

**State: run on the workstation** (ledger rows `twin-A7-first` and `twin-A7-diagnostics`);
command in `docs/reproduce_twin.md` §18. The data set of the source is on the workstation
and is not in this repository.

**Tier (PROJECT_GUIDELINES §5): the comparison is of tier 4 (measured stress-strain curve
and measured twin area fractions). It does not reach agreement:** with the parameters of
the source carried over and nothing fitted, the stress at the end of the compression is
−136 MPa against −94 MPa measured. Three diagnostic runs (§5) do not find the cause. No
statement of validation follows from these runs.

## 1. Question

(yaghoobi 2022 detwinning) compress an extruded Mg-4Al bar along the extrusion direction
to −1.86 % strain and unload it, map the twins by SEM-DIC at three stops, and calibrate a
crystal-plasticity model with twinning and detwinning on a reconstructed microstructure of
the specimen. Their data set (measured curve, microstructure, input files of the model) is
public. Class V of the plan (twinning in the crystal-plasticity law) has so far been
checked against closed forms only (case A3). Does the twin law of PINNACLE, given the
microstructure and the parameters of the source, give the measured curve and the measured
twin fractions?

## 2. Set-up

`decks/twin/A7_mg4al_compression_unloading.i`, prepared and evaluated by
`scripts/twin_a7_check.py`.

**Body and mesh.** The unit cube of the source's calibration: a reconstruction of
144³ voxels with 1,167 grains (5,078 in the orientation list of the file). The run samples
it at the centers of 8 × 8 × 8 elements (512 linear hexahedra, 459 different lattices; one
lattice per element). The source solved it on 72³ = 373,248 elements.

**Texture check.** Orientations are Rodrigues vectors, crystal to sample. With that sense
the c axes lie across the loading direction, as an extruded bar has them: mean |c·x| =
0.147 over all voxels (0.50 with the inverse sense), 0.146 over the 512 sampled elements;
mean |c·y| = 0.548 and 0.534, mean |c·z| = 0.694 and 0.702.

**Loads.** As in the source's file `BCinfo-Strain186_3D_Reconstructed`: face x = 0 held in
x, y = 0 in y, z = 1 in z, face x = 1 displaced; the other faces free. 48 steps to
−1.86 %, 48 steps back to +0.06 % (the last strain of the measured curve), total
Lagrangian kinematics, implicit slip update with the consistent tangent.

**Table 1.** Values and provenance.

| quantity | value | provenance |
|---|---|---|
| C11, C12, C13, C33, C44 (GPa) | 59.4, 25.61, 21.44, 61.6, 16.4 | reported_table (yaghoobi 2022 detwinning), Table 1; the same in the input file of the data set |
| slip resistance: basal, prismatic, pyramidal <c+a> (MPa) | 5, 45, 70 | reported_table, Table 3; input file |
| hardening modulus h0 (MPa) | 7,000, 12,000, 10,000 | reported_table, Table 3; input file |
| saturation resistance ss (MPa) | 20, 97, 150 | input file |
| hardening exponent | 1, 1, 2 | input file |
| twin resistance, growth and detwinning (MPa) | 16 | reported_table, Table 3; input file |
| twin resistance, formation (MPa) | 21 | reported_table; **not used** (difference 5) |
| twin fraction of a formed twin | 0.005 | input file (Twin Threshold Fraction) |
| largest twin fraction | 0.99 | input file (Twin Saturation Factor) |
| twin shear | 0.129 | input file; PINNACLE computes 0.1289 from c/a = 1.624 |
| latent hardening | 1 between all modes | reported_text (calibration section); input file: a 24 × 24 matrix of ones over 12 slip and 12 twin entries |
| `family_k1` | 0.854, 1.463, 1.220 | derived: k1 = 2 h0 / (α0 μ) |
| `family_k2` | 3.00e-7, 1.48e-7, 8.03e-8 | derived: k2 = 2 h0 b / (ss − s0) |
| α0, ρ0, b | 1, 10⁶ m⁻², 3.21e-10 m | assumed (ρ0 gives 0.02 MPa of initial hardening) |
| reference rate, exponent | 10⁻³ s⁻¹, 20 | assumed (the source's model is rate independent) |
| strain rate | 10⁻³ s⁻¹ | assumed (equal to the reference rate) |
| measured curve | `Mg4Al_S1_compression_curve_data.mat` | data set; strain = elongation scaled to the DIC strains at the stops |
| values of the paper as extracted earlier | `data/extracted/mg4al_yaghoobi2022_tables.csv` | read 2026-12-12 |
| twin area fractions 0.14, 0.22, 0.18 at −1.17 %, −1.86 %, −1.24 % (unloading) | | reported_text |
| tensile stress near zero strain after the reversal, 107 MPa | | reported_text; 105 MPa in the curve of the data set |

**Hardening.** The source hardens a system by ds/dγ = h0 (1 − s/ss)^a. The law of PINNACLE
is τ_c = τ_c0 + α0 μ b sqrt(Σ a ρ) with dρ/dγ = (k1 sqrt(ρ) − k2 ρ)/b. For one active
system the two are the same law with a = 1 when k1 and k2 are taken as in Table 1.

**Differences to the model of the source.**

1. The <c+a> family of PINNACLE is the first-order pyramidal {10-11}<11-23> (12 systems);
   the source uses the second-order {11-22}<11-23> (6 systems). The basal and prismatic
   systems and the six twin systems of the two codes agree one by one (checked by the
   script against the direction and normal files of the data set).
2. Hardening as above: the pyramidal exponent 2 cannot be taken, and with several active
   systems the two laws differ (a sum of densities under a square root against a sum of
   rates).
3. 512 elements instead of 373,248: one element per grain.
4. Rate dependent with exponent 20.
5. No barrier to the formation of a twin in the first run (§3; one diagnostic run has
   it, §5).
6. The lattice of the twinned volume is not reoriented in PINNACLE (the small-fraction
   form of the law). The input file of the source has `One twin system Reorientation
   enabled = false`; what its advanced twinning model does with the lattice of the twinned
   volume was not checked (the paper is not on the workstation).

## 3. What the case asked of the framework

The first runs of the deck did not finish, for two reasons that are properties of the
local stress update of PINNACLE, not of the case.

**A twin that shrinks to nothing (corrected, PINNACLE Phase 67, commit 4e002ab).** The
rate of a shrinking twin carries the factor min(f / 0.005, 1). The Jacobian of the local
Newton had no term of the twin fraction (left out when the twin law was built), and the
iteration stopped converging at the first points whose twin fell below 0.005 under a
reversed stress; the update went to sub-increments and a numerical tangent. On 512
elements the run stood at step 18 of 96 for 65 minutes and was stopped; a cube of eight
elements and eight lattices stood at step 54 (just after the reversal). With the
derivative of the twin gates in the Jacobian and the iterates held at a non-negative twin
fraction, the eight-element cube runs its 96 steps at 0.2 to 0.4 s each and the 512
elements in 1,241 s (5.6 to 27 s a step). The residual of the update was not changed, so
results that converged before are the same.

**The barrier to the formation of a twin (PINNACLE Phase 68, commit efdf750).** With
`twin_nucleation_tau_c0 = 21` above the growth resistance 16, the resistance of a twin
system falls by 5 MPa while its fraction grows to 0.005, which is less than one load step
of this run gives. The residual of the step is then not monotone, the local Newton is
refused at most points that form a twin, and a step of the eight-element cube takes 40 to
75 s instead of 0.3 s (after Phase 67 as before it). The first run therefore has no
barrier (difference 5). The key `twin_nucleation_lagged = true`, added after the first
run, takes the barrier at the twin fraction of the start of the load step: every step is
then a direct solve (0.3 to 0.6 s on the eight-element cube), and the barrier of a twin
is released one load step after the twin has formed.

## 4. Result of the first run

**Table 2.** PINNACLE (512 elements, no parameter fitted) against the measurement.

| quantity | PINNACLE | measured |
|---|---|---|
| stress at −0.20 % in compression (MPa) | −49.3 | −77.2 |
| stress at −0.50 % (MPa) | −74.7 | −80.2 |
| stress at −1.00 % (MPa) | −103.2 | −84.1 |
| stress at −1.50 % (MPa) | −124.8 | −92.5 |
| stress at −1.86 % (MPa) | −136.2 | −94.0 |
| stress at −1.50 % after the reversal (MPa) | −30.9 | 19.3 |
| stress at −1.00 % after the reversal (MPa) | 42.9 | 58.7 |
| stress at −0.50 % after the reversal (MPa) | 82.7 | 81.5 |
| stress at 0.00 % after the reversal (MPa) | 189.9 | 105.2 |
| root mean square of the nine differences (MPa) | 39.4 | |
| largest of the nine differences (MPa) | 84.7 | |
| slope of the first steps (GPa) | 40.8 | 38.5 (strain gage) |
| twin fraction at −1.17 % (loading) | 0.116 | 0.14 (area fraction) |
| twin fraction at −1.86 % | 0.183 | 0.22 |
| twin fraction at −1.24 % (unloading) | 0.129 | 0.18 |
| twin fraction at the end (+0.06 %) | 0.036 | not reported |

96 of 96 steps converged with at most 6 Newton iterations; 1,241 s on two threads of the
workstation.

![Figure 1](../figures/twin/A7_mg4al_compression_unloading.png)

**Figure 1.** Case A7, first run. Left: stress against strain along the extrusion
direction, measured (data set of the source) and PINNACLE on 512 elements. Right: twin
volume fraction of the model against the twin area fractions reported from SEM-DIC.

What the run shows:

- **No plateau.** The measured curve yields sharply at −75 MPa and hardens by 18 MPa over
  the following 1.7 % of strain. The model leaves the elastic line near −30 MPa (its
  first step has the slope 45 GPa) and hardens steadily to −136 MPa.
- **Fewer twins at a higher stress.** The model has 83 % of the measured twin fraction at
  both stops in compression while its stress is 45 % too high at the end. The strain that
  twinning does not carry is carried by slip on the prismatic and pyramidal systems,
  whose hardening moduli are 12 and 10 GPa.
- **The way back.** The model takes back 0.054 of twin fraction between −1.86 % and
  −1.24 %, the measurement 0.04; the stress crosses zero at −1.31 % (measured −1.62 %).
  Near zero strain the twins of the model are almost used up (0.04) and its stress rises
  to 190 MPa, where the measured curve is at 105 MPa and still nearly flat.
- **The two strain measures of the data set differ.** The strain gage reads −2.50 % at
  the reversal where the elongation scaled to the DIC strains gives −1.86 %, and the
  scaled elongation gives an elastic slope of about 100 GPa. The comparison uses the scaled
  strain, as the source's simulation does (its load file ends at −1.86 %); the slope is
  compared with the strain gage.

## 5. Three diagnostic runs

Each changes one thing. To keep them short they use one eighth of the microstructure (the
corner of 72³ voxels, 193 grains; mean |c·x| = 0.136) in the same cube under the same
loads. Its run on 4 × 4 × 4 elements has the element size of the first run (18 voxels).

**Table 3.** The diagnostic runs against the measurement.

| run | lattices | stress at −0.20 % | stress at −1.86 % | stress at 0 % after the reversal | twin fraction at −1.86 % | RMS of the nine differences | wall time |
|---|---|---|---|---|---|---|---|
| measured | | −77.2 | −94.0 | 105.2 | 0.22 | | |
| whole microstructure, 8³ elements (first run) | 459 | −49.3 | −136.2 | 189.9 | 0.183 | 39.4 | 1,241 s |
| one eighth, 4³ elements | 53 | −47.5 | −124.3 | 168.5 | 0.197 | 31.2 | 129 s |
| one eighth, 8³ elements | 135 | −47.1 | −118.8 | 152.5 | 0.216 | 25.7 | 1,135 s |
| one eighth, 4³ elements, formation barrier 21 MPa (lagged) | 53 | −49.4 | −124.5 | 168.1 | 0.197 | 30.9 | 126 s |

Stresses in MPa. A fifth trial, not kept as a case (scratch output): the one eighth on 4³
elements with the twin resistance raised from 16 to 31 MPa gives −73 MPa at −0.23 % and
−146 MPa at −1.86 %.

![Figure 2](../figures/twin/A7_mg4al_variants.png)

**Figure 2.** The first run and the diagnostic runs against the measured curve (left) and
the reported twin area fractions (right).

1. **Element size.** Halving the element (4³ to 8³ on the same part) lowers the stress at
   −1.86 % by 4.4 % and at zero strain after the reversal by 9.5 %, and raises the twin
   fraction from 0.197 to 0.216 (measured 0.22). The direction is right and the series is
   not converged; two levels do not allow an extrapolation. The finer mesh also sees more
   grains (135 against 53 lattices), so the two effects are not separated. One halving
   removes 5.5 of the 30 MPa by which this part exceeds the measurement at −1.86 %.
2. **The formation barrier** changes the first 0.3 % of strain (−49.4 against −47.5 MPa
   at −0.20 %) and nothing after it. It does not give the sharp yield at −75 MPa.
3. **A higher twin resistance** moves the yield to about the measured place and makes the
   stress at the end worse. The measured curve needs a high stress to start twinning and
   little more to continue; a constant resistance of the twin systems cannot give both.

## 6. Findings and open points

1. **The twin law of PINNACLE runs this case since Phases 67 and 68**: 96 steps of a
   512-element polycrystal with three slip families, twinning and detwinning in 21
   minutes on two threads, every step converged. Before, the run stood still at the
   first twins that shrank.
2. **With the parameters of the source carried over, the model does not reproduce the
   measurement**: no yield plateau, too much hardening (stress 45 % too high at −1.86 %),
   17 % too few twins, and twins used up on the way back where the measured curve is
   still flat.
3. **The cause is not identified.** Element size accounts for a part. The formation
   barrier and the level of the twin resistance do not. What remains of the differences
   of §2 and was not tested: the hardening law (difference 2: a sum of dislocation
   densities under a square root instead of the source's sum of saturating rates, the
   pyramidal exponent, and twin systems that are not hardened by slip in PINNACLE, while
   the input file of the source has a latent-hardening matrix over slip and twin systems
   with every entry 1), and the pyramidal family (difference 1). How the source hardens
   its twin systems cannot be read from the input files alone; the paper is needed.
4. **The parameters of the source were calibrated with its model on its mesh.** A model
   that differs in the hardening law and by a factor of 729 in elements is not expected
   to reproduce the curve with them unchanged; the first run shows by how much it does
   not.

Open, each for the author to decide:

- the paper of (yaghoobi 2022 detwinning) on the workstation (the hardening of the twin
  systems, the advanced twinning model, the strain measure of its Figure of the curve);
- the hardening law of the source as an option of `dislocation_density_cp` (a saturation
  law per family with a latent-hardening matrix that includes the twin systems), which
  removes difference 2, or a calibration of k1, k2 and the twin resistance of the present
  law to the measured curve, which makes the case a calibration with a check on the twin
  fractions;
- a mesh series on the whole microstructure (12³ and 16³ elements; 16³ is estimated at
  several hours on the workstation and belongs on the compute host);
- the second-order pyramidal family in the `hcp` table of PINNACLE.

## 7. Files

| what | where |
|---|---|
| deck | `decks/twin/A7_mg4al_compression_unloading.i` |
| script | `scripts/twin_a7_check.py` (stages `prepare`, `run`, `evaluate`; `--cells N`, `--voxels V`) |
| lattices, texture, measured curve as used | `results/twin/A7/` (written by the stage `prepare` from the data set) |
| summary | `results/twin/A7_summary.csv` (variants: `A7_summary_<tag>.csv`) |
| figure | `figures/twin/A7_mg4al_compression_unloading.png` |
| data set | `~/projects/deformation-twinning-and-detwinning-in-extruded-mg-4al` on the workstation (not in the repository) |
