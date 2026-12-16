# PINNACLE benchmark studies: crystal plasticity, ductile fracture, crystallization and laser powder bed fusion

This repository is the study that accompanies the development branches of
PINNACLE. It holds the input decks, scripts, reference data, figures and
reports that test what the framework computes against experiments, published
simulations and exact solutions:

- **Parts I and II.** Crystal plasticity and phase-field ductile fracture of the
  Al2219 polycrystal plate of (Rezwan 2025 intragranular) with the tensile
  curve of (Vaughan 2024 mechanistic), on the finite-element, PINN+FEM, PINN
  and surrogate routes.
- **Part III.** The single-crystal Ni dog-bone specimens of (Rezwan 2026 nickel)
  on the same four routes.
- **Part IV.** Phase-field crystallization: nucleation, growth forms and
  polycrystalline solidification.
- **Part V.** The laser powder bed fusion process chain (heat, melt-pool flow,
  free surface, grains, stress, defects) on NIST AM Bench alloy 718 and a
  published 316L case, and runs on several GPUs.
- **Parts VI and VII (validation stage, 2026-12-16).** Twin boundaries in
  hexagonal metals (Part VI) and fracture at twin boundaries (Part VII), on
  magnesium, with a global-local pipeline and a refinement of the mesh during
  the run that are also checked on the Al 2219 plate of Part II. The
  verification cases are compared with a closed form, a control or a fine run
  of the whole body (tier 2). Four cases are compared with external results:
  one twin from a nucleus (A4c) and a notched crystal with a twin pair and a
  crack (B7d) with published phase-field simulations (tier 3), extruded Mg-4Al
  (A7) and a CrMnFeCoNi single crystal (A6) with measurements (tier 4). Each
  agrees in part; what does not agree is stated with each case below. No
  campaign has been run. Plan, literature and the author's decisions:
  [`docs/17_twin_boundary_fracture_research_plan.md`](docs/17_twin_boundary_fracture_research_plan.md).
  Framework branch: PINNACLE `feat/twin-boundary-fracture` at 5ee59a4
  (Phases 48, 49, 51, 52, 54 to 74; ADRs 0068 to 0090), not merged.

**Study files live here. The framework lives in
`/mnt/extended/projects/pinnacle`. Everything Parts I to V needed of it is merged:
the reference state is PINNACLE `master` at 4dfa958 (merge commit 0fcf179 of pull
request 29 and one fix of decomposed runs after it), which contains the branches the parts were developed on
(`feat/pinn_benchmark` for Parts I to IV, `feat/multi-gpu-and-am-process` and
`feat/multi-gpu-and-am-feature-update` for Part V). Every run names the commit
it was made with; for Parts I to V all of them are ancestors of 4dfa958. Parts VI
and VII run on the branch `feat/twin-boundary-fracture` (5ee59a4), which is not
merged. Meshing tooling lives in `/mnt/extended/projects/hexaform`.**

Read `PROJECT_GUIDELINES.md` first: it binds every conversation in this
project. Its section 9 is the rule this file follows: every revision of the
repository brings the README, the reports and the reproduction documents to
the latest state of the PINNACLE branch it accompanies.

## Where the results are: the seven reports

The full account of every part is a report in `docs/reports/`. Each report
states its method, every result with the run it comes from, and what was not
done.

| Report | Read it for |
|---|---|
| [`cp_pfd_pinnacle_benchmark_report.md`](docs/reports/cp_pfd_pinnacle_benchmark_report.md) (Parts I and II, complete) | Al2219 plate. Part I (§2 to §11): the crystal-plasticity model and its calibration against the tensile curve, mesh and parameter sensitivity, grain instances, the PINN+FEM and PINN routes, hardware and time benchmark, the parametric surrogate. Part II (§12 to §20): phase-field ductile fracture on J2 plasticity and on crystal plasticity for the plate with a hole, failure fields, stress-concentrator shape study, the neural routes inside the staggered loop, benchmark and surrogate of the coupled plate, what the part required of PINNACLE |
| [`ni_single_crystal_pinnacle_benchmark_report.md`](docs/reports/ni_single_crystal_pinnacle_benchmark_report.md) (Part III, complete) | Single-crystal Ni: the total-Lagrangian method, crystal plasticity on specimen L.1, mesh check, one fracture energy for all specimens, the fifteen specimens against the experiment (§7), and the PINN+FEM, PINN and surrogate routes (§8) |
| [`phase_field_crystallization_pinnacle_benchmark_report.md`](docs/reports/phase_field_crystallization_pinnacle_benchmark_report.md) (Part IV, all planned cases run except the shell and coral forms) | Eleven model families, each a section with standalone decks: single-field interface, front and critical nucleus; heterogeneous nucleation on a wall; thermal noise and transformation kinetics; binary-alloy growth forms; orientation-field polycrystalline growth in two dimensions and with quaternions in three; density-coupled nucleation of hard spheres; regular-solution and ternary eutectics; the phase-field crystal model. Limits (§13) and cost at larger sizes (§14) |
| [`lpbf_process_pinnacle_benchmark_report.md`](docs/reports/lpbf_process_pinnacle_benchmark_report.md) (Part V, status 2026-12-07) | The process chain on alloy 718 and 316L. Verification of the components (§6.1); single tracks in conduction, with flow and with a free surface (§6.2, §6.5, §6.13); build column and grains (§6.4, §6.11); tensile calibration (§6.6); process stress (§6.9, §7); defect and cracking indicators and their validation (§6.8, §6.10, §6.12); gas pores (§6.14); the process-window study and the acceptance runs on eight H200 cards (§6.15, §6.16); reference values derived from the NIST records (§6.17); the beam followed as rays (§6.18); cost (§8); limits and what remains (§9) |
| [`multi_gpu_decomposed_runs_report.md`](docs/reports/multi_gpu_decomposed_runs_report.md) (Part V, hardware side, status 2026-12-09) | What PINNACLE does with several GPUs at its current commit: capability table with the evidence for each item (§1), design of decomposed runs and of the library `gpumpi` (§2), verification of a cut run against the single run (§3), timing, memory and the linear solve on A10G, A100, H200 and Radeon cards (§4 to §6), cost of the cloud measurements (§7), practice for runs at size (§8), what is not tested (§9) |
| [`twin_boundary_pinnacle_benchmark_report.md`](docs/reports/twin_boundary_pinnacle_benchmark_report.md) (Part VI, validation stage, status 2026-12-16) | Twin models: the twin volume fraction in the crystal-plasticity law against a closed form (§3); the twin phase field with a transformation strain, boundary at rest and under shear (§4); a lamella in a plate against the lever rule (§5); nucleation at a boundary band and the scale limit of a resolved nucleus (§6); slip in the parent and in the twin lattice beside the twin (§7); the two model classes on one crystal and one load (§8); a threshold of boundary motion (§9); second-order elements (§10); one twin from a nucleus against a published phase-field simulation (§11); the constitutive law on an extruded Mg-4Al polycrystal against a measurement (§12) and on a CrMnFeCoNi single crystal in tension against a measurement (§13); cost (§14); limits and what was not obtained (§15). The boundary at rest is also solved on the PINN and PINN+FEM routes (§4.4) |
| [`twin_fracture_pinnacle_benchmark_report.md`](docs/reports/twin_fracture_pinnacle_benchmark_report.md) (Part VII, validation stage, status 2026-12-16) | Fracture at twin boundaries: a prescribed lamella with weak boundaries against the closed form of the damage model, and the apparent fracture energy of such a band against its width, for a crack at rest and for a crack that runs along it (§3); twin, displacement and damage in one solve, with a control and the mesh limit on an inclined boundary (§4); the same with slip, and three grains with their own lattices (§5); the global-local pipeline on the lamella plate, one-way and two-way (§6), and on the Al 2219 plate of Part II (§7); the resolution switched on during the run where an indicator of the coarse run marks it, on a J2 plate, on the Al 2219 plate from two starting meshes and on the lamella plate with the twin field, slip and damage, with the fine mesh taken back and against second-order elements (§8); a cohesive interface on a split mesh (§9); a notched Mg crystal with a twin pair and a crack against a published phase-field simulation (§10); limits and what was not obtained (§11); cost (§12) |

Beside each report: the plan (`docs/14_*`, `docs/15_*`, `docs/17_*`), the reproduction
commands (`docs/reproduce_*.md`), how the pipeline works
(`docs/workflow_*.md`), and one row per run in `docs/run_ledger.md`.

## What is shipped

The repository ships what is needed to reproduce the results, figures and
analysis: input decks, scripts, digitized and derived data, figures and
documents. It does not ship PINNACLE output (`results/`, `archive/results/`),
any published paper (`data/literature/`, `*.pdf`) or the NIST records
themselves (the scripts name the record and where it is expected). The
reproduction documents give the commands that regenerate the output.

## Layout

| Path | Contents |
|---|---|
| `bib/references.bib`, `bib/citation_keys.md` | The single bibliography, keys `author-year-significantword`, with the verification state of every entry |
| `data/extracted/`, `data/digitized/`, `data/reference/` | Provenance-tagged dataset, per-figure digitized data, the MOOSE reference curve |
| `data/lpbf/` | Part V: measured and derived references of alloy 718 (`in718/`), defect data sets (`defects/`), verification tables (`verification/`), tables of the H200 run sets (`in718/window/`) |
| `moose/` | The MOOSE reference decks |
| `decks/graingrowth/`, `decks/polycrystal_plate/` | Grain growth and the plate templates |
| `decks/cp_study/bunge/` | Al2219 Part I: calibration, mesh, sensitivity, grain instances, neural routes (`hybrid/`), surrogate (`surrogate/`) |
| `decks/pfd_study/` | Al2219 Part II: meshes (`mesh/`), templates, the J2 fit and J2+PFD studies (`j2/`), the CP+PFD studies and surrogate (`cp/bunge/`), the field decks (`report/bunge/`) |
| `decks/benchmark/bunge/`, `decks/report/bunge/` | Hardware benchmarks; report figure and comparison decks |
| `decks/ni/` | Ni specimens: meshes, templates, crystal plasticity, fracture and the final four-route decks (`*/bunge/`) |
| `decks/crystallization/` | Part IV: one standalone deck per case |
| `decks/lpbf/in718/` | Part V, alloy 718: single tracks (`k1/`), absorptivity models and the rays (`k1_absorptivity/`), build column (`k2/`), tensile cube (`k3/`), process stress (`k4/`), defects (`defects/`), the process-window and acceptance decks (`window/`), decks not yet run (`window_next/`) |
| `decks/lpbf/ss316l/` | Part V, 316L track with crystal plasticity |
| `scripts/` | Deck-driven drivers and figure scripts (`lpbf_*.py` for Part V, `twin_*.py`, `pfd_global_local.py` and `pfd_dynamic_refinement.py` for Parts VI and VII); `scripts/tools/` holds the host chains |
| `decks/twin/` | Parts VI and VII: one standalone deck per magnesium case (A1 to A4 and A12, A1 on the two network routes, B1, B2 at rest and with a running crack, B7a, B7b, B7c with its grain file, C1a; A2b and A12b with the threshold of boundary motion; B10 with the cohesive interface on the strip of B2; A7, the Mg-4Al polycrystal, with the Taylor law and with the hardening law of its source, whose lattice files are written from the source's data set by `scripts/twin_a7_check.py`; A4c, one twin from a nucleus; A6, the CrMnFeCoNi single crystal in tension between free ends; B7d, the notched crystal with a twin pair and a crack; the decks of cases C1c, C1d, C1e and of the second-order plate are written by `scripts/twin_dynamic_refinement_check.py` and `scripts/twin_second_order_check.py` from the B7a and B7b decks); the decks of the Al 2219 plate are `decks/pfd_study/cp/bunge/global_local_h20_h80.i` (global-local) and `decks/pfd_study/cp/bunge/dynamic_h20.i`, `decks/pfd_study/cp/bunge/dynamic_h40.i`, `decks/pfd_study/j2/dynamic_h20.i` (refinement during the run) |
| `figures/report/`, `figures/pfd/`, `figures/ni/`, `figures/crystallization/`, `figures/lpbf/`, `figures/twin/` | Figures of the reports |
| `docs/notes/` | Source notes of the H200 run sets (reported in Part V, not rerun here) |
| `archive/` | Superseded campaigns, decks, notebooks and report versions; see `archive/README.md` |

## Documents

| Document | Contents |
|---|---|
| `PROJECT_GUIDELINES.md` | Project-wide rules; section 9: the repository follows the state of its PINNACLE branch |
| `docs/run_ledger.md` | One row per run: deck, scripts, revision, host, cores, outcome |
| `docs/reproduce_al2219_plate.md`, `docs/reproduce_ni_specimen.md`, `docs/reproduce_crystallization.md`, `docs/reproduce_lpbf.md`, `docs/reproduce_twin.md` | The commands that rebuild each report |
| `docs/workflow_polycrystal_plate.md`, `docs/workflow_pfd_plate.md`, `docs/workflow_lpbf.md`, `docs/workflow_twin.md` | How the pipelines work and why |
| `docs/14_phase_field_crystallization_plan.md`, `docs/15_lpbf_process_modeling_plan.md`, `docs/16_lpbf_notebook.md` | Plans of Parts IV and V; notebook of Part V with provenance tables |
| `docs/17_twin_boundary_fracture_research_plan.md` | Research plan of the two planned studies, twin boundaries and twin-boundary fracture: literature, what PINNACLE lacks, components to add, benchmark cases, routes, the author's decisions of 2026-12-12 |
| `docs/18_twin_material_point_check.md` | Twin law at a material point: magnesium crystal along the c axis, tension and return, compression, nucleation resistance, against the closed form (case A3) |
| `docs/19_twin_boundary_fracture_check.md` | Fracture at a prescribed twin lamella: weak boundaries, twinned lattice, basal cleavage, against the closed form of the damage model (case B1) |
| `docs/20_twin_phase_field_check.md` | Twin phase field: planar boundary under shear against the closed-form relaxation, seeded magnesium lamella against the lever rule, nucleation at a boundary band (cases A2, A4) |
| `docs/21_twin_damage_check.md` | Twin field with damage: a magnesium lamella thickens against a fixed face and the plate breaks there; control with a uniform fracture energy; limit of the mesh resolution on the boundary (case B7a) |
| `docs/22_twin_submodel_check.md` | Global-local pipeline on the lamella plate: a fine patch driven by the coarse run (one-way), with the coarse run following the patch (two-way), a patch placed by an indicator, against a fine run of the whole plate (cases C1a, C1b) |
| `docs/23_global_local_plate_check.md` | Global-local pipeline on the Al 2219 perforated plate of Part II: set-up, dry run, and the result of the runs on the compute host |
| `docs/24_twin_slip_check.md` | Twin boundary at rest against the closed form (case A1); the lamella plate with damage and with slip in the parent and in the twin lattice (case B7b); reruns of the earlier cases at PINNACLE 44b5a40 |
| `docs/workflow_global_local_plate.md` | How the runs of `docs/23` are made: files, steps, what to check, known limits |
| `docs/25_dynamic_refinement_plate_check.md` | Resolution switched on during the run on the Al 2219 plate: three thresholds, a control on the final mesh, the uniformly divided plate, the strip-strain diagnostic, the same plate with J2 plasticity |
| `docs/26_weak_band_width_check.md` | Apparent fracture energy of a weak band against its width, for a crack at rest, against a closed form and a finite-volume solution (case B2) |
| `docs/27_twin_plate_refined_during_the_run.md` | The lamella plate with the twin field refined during the run where the order parameter varies, without and with slip, against the plate with every element divided (cases C1c, C1d); the corner damage of case B7b as a mesh effect |
| `docs/28_twin_three_grains_check.md` | Three grains, each with its own twin plane and slip systems, twin and grain boundaries equally weak (case B7c) |
| `docs/29_twin_class_v_against_class_p.md` | The twin fraction of the constitutive law against the twin phase field on one crystal and one load, with wall times (case A12) |
| `docs/30_twin_boundary_network_routes_check.md` | The twin boundary at rest on the PINN and PINN+FEM routes against the closed form (case A1) |
| `docs/31_weak_band_crack_propagation_check.md` | A crack that runs along the weak band on a pre-cracked strip, with and without the band, on four element sizes (case B2, second part) |
| `docs/32_dynamic_coarsening_plate_check.md` | The lamella plate refined during the run with the fine mesh taken back where the order parameter has become uniform (case C1e) |
| `docs/33_twin_boundary_threshold_check.md` | A twin boundary that moves only above a stress: the strip against its closed forms and the magnesium lamella against the constitutive law (cases A2b, A12b) |
| `docs/34_mg4al_compression_unloading_check.md` | Extruded Mg-4Al in compression and unloading against the measured curve: first run and three diagnostic runs; agreement not reached (case A7) |
| `docs/35_second_order_elements_check.md` | Second-order elements on the twin field: the strip against its closed form and the lamella plate on nine-node cells (piece Q) |
| `docs/36_cohesive_interface_crack_propagation_check.md` | The crack of case B2 on a cohesive interface against the closed form and against the weak band (case B10, first part) |
| `docs/37_mg4al_source_law_mesh_series_check.md` | Extruded Mg-4Al with the hardening law and the parameters of its source, on four meshes from 8³ to 24³ elements, against the measurement and the source's simulation; agreement not reached (case A7) |
| `docs/38_mg_notched_crystal_twin_pair_crack_check.md` | A notched Mg crystal with a twin pair at the notch root and a crack between the twins against a published phase-field simulation: what the model needs to run as a deck (degradation outside the unit interval, history field, seeds) and what agrees (case B7d) |
| `docs/39_crmnfeconi_single_crystal_tension_check.md` | A CrMnFeCoNi single crystal pulled along [−1 2 3] until twinning starts, against the measured curve, axis and twinning stress; held and free end faces (case A6) |
| `docs/40_mg_seeded_twin_compression_check.md` | One twin that grows out of a nucleus in a compressed Mg crystal against a published phase-field simulation (case A4c) |
| `docs/workflow_dynamic_refinement_plate.md` | How the runs of `docs/25` are made: the scheme, files, steps, the control, what to look at |
| `data/reference/mg4al_yaghoobi2022_dataset_inventory.md` | Inventory of the Mg-4Al data set of case A7 (held by the author, not in the repository) |
| `docs/02_backend_envelope.md`, `docs/03_material_point_verification.md` | Backend timing envelope and the material-point verification of the crystal-plasticity law |
| `docs/05_orientation_notation.md` | Orientation notation of the source paper |
| `docs/13_history_aware_pinn_review.md` | Review of history-aware network routes and what PINNACLE implements of it |
| `docs/reconciliation.md`, `docs/digitization_uncertainty.md` | Source extraction and its error |
| `docs/literature/` | Literature research kept as evidence (no published paper is shipped) |

## Status (2026-12-16)

### Parts VI and VII: twin boundaries and fracture at twin boundaries (PINNACLE `feat/twin-boundary-fracture` at 5ee59a4)

Validation stage. Every number below is tier 2 (closed form, control, or a fine
run of the whole body with the same code) unless it says otherwise; the
fracture parameters of the magnesium verification cases are assumed. The two
reports (`docs/reports/`) hold the results of `docs/18` to `docs/40`.

- **A CrMnFeCoNi single crystal in tension until twinning starts** (case A6,
  tier 4 with three calibrated hardening numbers; `docs/39`). The crystal is
  pulled between end faces that are free to tilt (PINNACLE Phase 74), with a
  storage of dislocations on the forest density (Phase 73). At 77 K the
  engineering stress is within 8.7 % of eight measured points up to 80 %
  plastic strain; at the measured onset of twinning the tensile axis is 0.6°
  from the reported one (a target of the calibration), the twin system with the
  largest resolved shear stress is the reported one, and that stress is 347 MPa
  against the reported 378 MPa. Of the 8 %, 5 to 6 % is the conversion to true
  stress in the source, which uses a strain that contains the machine. At room
  temperature, with the same numbers, the twin resistance is not reached, and
  no twinning was observed. A bar with held end faces on linear elements
  carries 3 to 44 % more load than the crystal, depending on the mesh; on
  second-order elements 1 to 4 % up to 20 % strain and 16 % at 60 %.
- **One twin from a nucleus in a compressed Mg crystal** (case A4c, tier 3;
  `docs/40`) against a published phase-field simulation: the stress while the
  twin thickens (3.2 MPa against 1.8 to 4.2 MPa) and the rate of the twin
  fraction agree; the peak stress before the twin crosses the crystal does not
  (64 against 46 MPa).
- **A notched Mg crystal with a twin pair and a crack** (case B7d, tier 3 with
  two calibrated seeds; `docs/38`) against a published phase-field simulation
  with two twin variants, slip and damage. The published model is at rest at
  zero twin field and zero damage and does not bound its damage: as a deck it
  needed a continuation of the cubic degradation outside the unit interval
  (PINNACLE Phase 72), without which the solve fails when the crack starts to
  run, and two seeds, with whose logarithm the onsets move. On the 2 µm mesh
  the stress up to the peak agrees (68.0 against 69.8 MPa with the twin pair,
  71.7 against 71.4 MPa without twins), as do the onset of the twin pair, the
  sequence twin pair, stress drop, crack between the twins, and the first
  crack of the case without twins. **Not in agreement:** the stress after the
  twins have formed (15 against 4 MPa), the twin fraction (6.9 against 11.1 %),
  the first crack of the twin case (0.42 against 0.55 to 0.60 % strain; it
  moves with the mesh), and the crack of the case without twins, which runs
  suddenly and branches where the source's grows steadily. The twin boundaries
  are not resolved at 2 µm, and each band changes its variant along its length.

- **Twin law at a material point** (case A3): plateau stress, twin fraction,
  return and compression of a magnesium crystal along the c axis agree with the
  closed form of the law.
- **Twin phase field.** A boundary at rest has the closed-form profile, width
  (+0.12 %) and energy (+0.054 %); under shear it moves at the closed-form
  velocity; a seeded lamella in a magnesium plate follows the lever rule; a
  nucleus appears at a boundary band when the declared rate law says so. A
  resolved nucleus needs a driving stress far above a twinning stress at
  micrometer elements (the scale limit of report VI, section 6). The boundary
  at rest is reproduced on the PINN and PINN+FEM routes as well (energy
  +0.052 %); a stationary network gives the shape of the boundary and not its
  place.
- **The two model classes side by side** (case A12): the twin fraction of the
  constitutive law and the twin phase field give the same kinematics (each
  within 2.1 % of the lever rule) and stresses that cannot be compared (35 to
  36 MPa against 2 to 6 MPa for a boundary that exists and 795 MPa before one
  nucleates): the viscous phase field has no resistance to the motion of a
  boundary.
- **A twin boundary that moves only above a stress** (cases A2b, A12b;
  PINNACLE kernel `ac_dissipation_threshold`). The absence of a resistance is
  a property of the viscous Allen-Cahn law, not of its implementation; the
  model with a threshold is the rate-independent part of the dissipation. On a
  strip the boundary stops, returns and stands inside the band as the closed
  form says (place 0.37642 against 0.37631; cycle stress ±0.01166 against
  ±0.011667). The magnesium lamella with the threshold of the constitutive
  law thickens at 32.5 MPa (threshold 32.1 MPa; constitutive law 36.2 MPa;
  viscous field 2 to 6 MPa).
- **Second-order elements** (piece Q; `[Mesh] second_order = true`). Nine-node
  cells of 1 µm give the lamella plate to 4.3 % of the plate with every element
  divided in damage (linear cells of 1 µm 35 %, refined during the run 4.2 %):
  the mesh effect on an inclined boundary is an effect of the linear element.
  With the same nodes they cost about five times the linear cells.
- **Extruded Mg-4Al in compression and unloading against the measured curve**
  (case A7, tier 4, **agreement not reached**; `docs/34`, `docs/37`). With the
  hardening law and the parameters of the source and nothing fitted, on four
  meshes from 8³ to 24³ elements: −117.4, −118.5, −111.7 and −105.9 MPa at
  −1.86 % strain against −94.0 MPa measured and −97.6 MPa in the source's
  simulation on 72³ elements; twin fraction 0.208 against a measured 0.22. The
  mesh series has not converged, and every mesh samples other voxels of the
  microstructure. With the Taylor law mapped from the source's numbers the
  512-element run gave −136 MPa. The case needed two corrections of the twin
  law's local solver (PINNACLE Phases 67 and 68) and the source's law
  (Phase 70).
- **Twin with damage.** A lamella that thickens against a fixed face breaks the
  plate there, at 2.6 % strain with a boundary at a quarter of the fracture
  energy and at 3.2 % without. At two elements per boundary half-width part of
  the damage on an inclined boundary is a mesh effect.
- **With slip** in the parent and in the twin lattice the plate has not broken
  at 3.2 % strain. The corner damage of 0.84 on the 1 µm mesh is a mesh
  effect: 0.30 on 1/3 µm (case C1d).
- **Three grains with their own lattices** (case B7c): each grain twins on its
  own plane (within 0.6°) and slips on its own systems; the stress is set by
  basal slip of the tilted grains (154 MPa); the damage follows the twin
  boundaries, not equally weak grain boundaries that carry no mismatch.
- **Width of a weak band** (case B2). For a crack at rest in a band one damage
  length wide with a quarter of the bulk fracture energy, the apparent fracture
  energy is 0.48 of the bulk value (closed form for a sharp band reproduced to
  0.003 %); the written multiplier is reached only for bands several damage
  lengths wide. A crack that runs along the band on a pre-cracked strip finds
  that value as the elements go to zero size (0.49 to 0.50), but the mesh adds
  more to the band than to the bulk: with the two elements per damage length
  of the plates the crack runs along the band at 0.74 of the load of a crack
  in the bulk (0.55 with twelve elements).
- **Global-local pipeline.** On the lamella plate a fine patch driven by the
  coarse run gives the damage of the fine plate to 4.7 % (coarse run: 36 %) at
  a sixth of the cost; the two-way iteration converges in two passes.
  On the Al 2219 plate of Part II the patch is within 3 to 4 % of the fine
  plate (coarse plate: 5 to 8 %) until the coarse plate localizes, then breaks
  with it (16.25 % against 17.50 % strain); six two-way passes do not converge,
  recover 0.16 % of that strain and cost 3.4 times the fine plate.
- **Resolution switched on during the run** (PINNACLE `dynamic_refinement`):
  no patch; the coarse run marks its elements by the damage excess, they are
  divided without hanging nodes, the state is carried over and the run goes
  on. With one material it works when the refined zone leads the damage: on
  the J2 version of the Al 2219 plate the fine plate fails at 15.23 %, the
  coarse one at 17.34 %, the refined run at 15.47 % with three rings of
  elements around a marked one (16.09 % with one ring). On the polycrystal
  plate every locally refined run fails earlier than the coarse plate (15.3 to
  15.9 % against 16.17 %; all elements divided 17.27 %, h80 17.50 %), also on
  the final mesh from the first step: the coarse polycrystal is stiffer than
  the fine one, so a fine zone takes more of the elongation. From mesh h40
  (2.5 µm, stress 1.9 % above h80 instead of 4.8 %) the refined run ends on
  the stress-strain curve of h80 and takes its inclined crack path, and the
  early failure falls from 0.70 to 0.23 % strain (16.88 % against 17.11 %
  coarse, 17.50 % on h80 and 17.66 % with every h40 element divided). A local scheme
  needs a starting mesh whose response away from the failing zone is
  converged.
- **The same scheme on the twin field** (cases C1c, C1d): the lamella plate
  refined where the twin order parameter varies follows the plate with every
  element divided to 4 to 6 % in damage (1 µm mesh: 27 to 35 %) and 0.5 % in
  stress, with 47 % of its elements and a third of its time; no region is
  chosen before the run. A twin that nucleates during the run is refined when
  it forms (PINNACLE Phase 63, shown on a framework example).
- **A crack on a cohesive interface** (case B10, first part; PINNACLE
  `[Mesh] split_boxes` and BC `cohesive_interface`, Phase 69). The strip of case
  B2 with its middle line as an interface with a traction-separation law of
  fracture energy 0.3 MPa µm (0.25 of the bulk value, the multiplier written for
  the weak band). The crack leaves the pre-crack at 0.303 to 0.306 MPa µm and
  is 2 µm past it at 0.307 to 0.317; the element size on the path (2.5 to
  0.83 µm) changes that load by 1 %. The weak band on the same elements starts
  at 1.08 to 0.73. A run takes 46 to 259 s against 505 to 1,626 s. The crack of
  this strip needs a rate (a relaxation time of the interface damage), whose
  effect is 1 to 2 %. Not run: a boundary inclined to the mesh, mixed mode, the
  interface beside the twin field or bulk damage.
- **The fine mesh taken back** (case C1e; `dynamic_refinement`
  `coarsen_threshold`). Divided elements whose order parameter has become
  uniform and that carry no damage are joined again. The result of the lamella
  plate does not change (peak stress 219.320 against 219.315 MPa); 117 of 886
  divided elements are joined, late in the run, because the lamella is there
  from the start. On a strip where the boundary travels, the fine zone follows
  it (207 against 271 elements at the end, same twin thickness).
- **Tests.** The whole PINNACLE suite on the workstation at the tree of
  3674a15: 4,879 passed, 46 skipped, none failed (ledger row
  `pinnacle-tests-3674a15`). After Phases 61 to 63 the whole suite was not
  rerun; the framework, phase-field, damage, refinement and nucleation test
  files pass at ab1213d (1,733 passed) and at 76984c2 (1,668 passed; ledger
  row `pinnacle-tests-phases-61-63`).
- **After Phases 64 to 74** the whole suite was not rerun either (it follows an
  agreed report, by the author's order); the framework, phase-field, finite
  element and mesh test files pass at f8bc34f (1,711 passed), the
  crystal-plasticity and material files at efdf750 (409 passed), and the
  folders of solid mechanics, materials, framework, phase field, damage,
  solvers and finite elements with their integration tests at the tree of
  5ee59a4 (2,616 passed, 16 skipped, none failed). At 5f3bafa three tests
  around the block transient failed in a joint run (one fails at efdf750 too,
  two pass alone); they have not been examined.
- **Open** (each a campaign or a framework step that waits for the author): the
  disagreement of case A7 (the 72³ mesh of the source; the twinned volume has
  no lattice of its own); for case A6 the bound with held end faces as a mesh
  series and a fit with it; for case B7d a mesh of 1 µm, the anisotropic
  gradient energy per twin variant and the elastic strips of the source; the
  other cases of `docs/17` §7 and §8 against measurements or published
  simulations (A5, A8 to A11, A13, B3 to B6, B8, B9), most of which wait for
  papers that are not on the workstation; a polycrystal with nucleated twins
  and grains side by side (case B7 as posed); finite strain for the twin
  field; network routes of the coupled twin solve; a trained operator as the
  patch; the second part of the cohesive-interface case (B10); an indicator of
  the bulk error for the refinement during the run; a crack that can choose
  between a weak band and the bulk (an inclined band).
- **Corrected at abcecb2:** every run up to that revision used linear elements
  (`[Variables] order` is the number of Gauss points; its text said
  "quadratic" until c67dc80; second-order elements exist since Phase 66). `docs/26` and Part VII, section 3.5, called the
  plate mesh quadratic and gave 0.50 for the band on it; evaluated with the
  linear elements of the runs it is 0.53. The resolved value 0.48 stands.

## Status of Parts I to V (2026-12-09)

### Part V: laser powder bed fusion (PINNACLE `master` at 4dfa958)

Results are named by run set, the machine and PINNACLE state they were made
with (tables at the start of report section 6.15 and of the multi-GPU report).

- **Single tracks (seven NIST AM Bench 2022 tracks on alloy 718).** Conduction
  gives the width within 8 % for six tracks and a depth 15 to 44 % too small for
  the keyhole tracks. With a free surface and a constant absorptivity of 0.65
  four of seven depths are within 10 %.
- **The beam followed as rays** (ADR 0066, section 6.18) is verified on grooves
  of known absorbed share and does not reproduce the tracks: at the flat
  absorptivity of the liquid (0.32) the absorbed share stays 0.32 at 10 um and
  reaches 0.44 at 5 um, against a measured laser coupling of 0.55 to 0.73. The
  constant absorptivity stays the model of the report.
- **Lack of fusion** in free-surface patches over powder is 14 to 80 times
  below three published builds. The one build with an enclosed void was run
  again with the corrected count of PINNACLE 1d1b385 and gives the same enclosed
  share (0.056 %); an uneven bed without correlation does not raise it (0.028 %).
- **Grains** at 10 um elements are 2.0 times coarser than the NIST 3-D EBSD
  volume at equal sampling; the plate thickness is not the cause.
- **Several GPUs.** A decomposed run gives the fields of the single run, since
  4dfa958 also for a free surface over powder layers (it failed there before); a
  free-surface deck of 2.04 million elements advances 4.1 times faster on four
  H200 cards and 9.0 times on eight.
- **Float32.** Up to PINNACLE 4dfa958 every deck with grain order parameters
  failed in float32 at its first steps (a division guard that is zero in
  float32). Fixed on branch `bugfix/multi-gpu-resolution` at 39a265b, not merged
  yet: a 5 um patch of 1.27 million elements with 30 order parameters then takes
  the steps of float64 on four A10G cards with half the memory and two thirds of
  the time (150 steps; no whole run in float32; multi-GPU report section 4.7).
- **Dwells of a layer build.** The explicit executioner had one step for the whole
  run. The same branch at eae61e3 (pull request 30) adds an idle step a deck can ask
  for (ADR 0067; `pinnacle lpbf deck patch --idle-step`): while the beam is off and
  nothing is above the solidus the run takes the conduction step. A two-layer
  patch at 20 um on the CPU takes 3,405 steps in place of 5,206 and is within 7 K
  of the standard run after a dwell; off by default, not measured on a card
  (multi-GPU report section 4.8).
- **Open.** Keyhole porosity (decks in `decks/lpbf/in718/window_next/`, not
  run), a correlated powder bed, the grain inputs, the rays below 5 um or
  started from a deep depression, the full-resolution decks.

### Part IV: phase-field crystallization

All planned cases are run except the shell and coral growth forms, left out by
the author's decision (report status 2026-11-18; limits in its §13).

### Parts I to III (runs at PINNACLE 9548123, contained in `master` at 4dfa958)

Both reports are complete with Euler angles in Bunge's convention (ADR 0036),
the total-Lagrangian balance (ADR 0035) and the implicit constitutive update
(ADR 0033). Earlier versions read two Euler angles in exchanged order; they
are kept under `archive/docs/` with their decks and figures.

Al2219 plate (100 x 50 x 1 um, 30 grains, mesh h40): calibrated set
rho0 53.93 um^-2, k1 0.1768, y_c 0.00271 um, tau_c0 5.39 MPa, within 1% of
the experiment from 0.6% to 17% strain. CP+PFD on the plate with a 5 um
hole: G_c 1,123 MPa um at l0 5 um, fracture at 17.1%. J2+PFD as in the first
study (W_c 200 MPa, G_c 385.5 MPa um).

Carried limits: h40 is 5.3% above the finest mesh at 17% strain and is kept
by the author's decision (report §5.3); the perforated CP+PFD plate lies 2 to
7% below the plain-specimen markers (report §14.1); the J2 initiation strain
with the threshold is not mesh-converged at h40 (report §13.5).
