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

7. A polycrystal that is unloaded (twins shrink) needs PINNACLE at 4e002ab or later
   (Phase 67). With `twin_nucleation_tau_c0` above `twin_tau_c0` and load steps that form
   more than `twin_nucleation_fraction` at once, set `twin_nucleation_lagged = true`
   (Phase 68, efdf750); without it the steps that form twins take minutes.
   `pinnacle run --log-level debug` prints why a local stress update was refused.
8. A microstructure from a file of voxels (case A7, `scripts/twin_a7_check.py`):
   `[OrientationField] type = point_file` with one row per element center (Bunge angles,
   crystal to sample) and `interpolation = nearest`. Check the sense of the source's
   orientations on the texture (mean |c·x| of an extruded bar is small) and its slip and
   twin systems against the PINNACLE tables before the first run.
9. Hardening parameters from a source with ds/dγ = h0 (1 − s/ss): k1 = 2 h0 / (α0 μ),
   k2 = 2 h0 b / (ss − s0) give the same law for one active system only; with several
   active systems, another exponent or latent hardening onto the twin systems the laws
   differ (`docs/34`, the open point of case A7).

10. A parameter set of a code with saturation hardening (`ds^a = sum_b q h0^b
    (1 − s^b/s_s^b)^(a^b) |dγ^b|`, one modulus, saturation value and exponent per slip
    family) is carried over as it is: `hardening_law = saturation`, `saturation_h0`,
    `saturation_stress`, `saturation_exponent`, `q_lat`, and `saturation_twin_h0` for
    the hardening of slip by twin shear (PINNACLE Phase 70, 05f09c3). The mapping of
    item 9 is then not needed (`docs/37`: 18 to 24 MPa of the 42 MPa of excess stress of
    case A7 came from it).
11. Read the source's material routine, not only its tables, before the first run: which
    resistance a twin has while it grows, while it shrinks, and inside the twinned
    volume, and whether the twinned volume has a lattice of its own. Write what the
    deck does not have into its header (`decks/twin/A7_mg4al_source_law.i`).
12. A mesh series on a microstructure from voxels samples other voxels on every mesh.
    Report the series as a spread unless the meshes are nested (`docs/37` §3).
13. A series on the compute host: write the deck with the stage `deck` on the
    workstation, copy the deck and its orientation file to the host
    (`results/twin/A7/`), start it there with the wrapper of the PINNACLE copy the
    series belongs to (`run_twin70.sh <deck> [threads]`), copy the result folder back
    without `--delete`, and evaluate on the workstation (`docs/reproduce_twin.md` §20).
14. A single crystal in tension (case A6): load the bar by tractions on its two end
    faces whose magnitude is an unknown, with the elongation prescribed
    (`[Executioner] control_side_sets = 'xmin xmax'`, `control_displacement`; `[BCs]` two
    `neumann` conditions with `traction = '1 0 0'` and `'-1 0 0'`; PINNACLE Phase 74), and
    hold three single nodes against rigid-body motion (`[Mesh] node_set_boxes`). The
    engineering stress is the column `control_traction`. With Dirichlet conditions on the
    end faces the bar has to bend to shear on one system; on linear elements further slip
    systems act, the load is too high and depends on the mesh. A bar with held faces
    needs second-order elements and a length of about ten side lengths, and then carries
    the constraint of the grips (1 to 4 % up to 20 % strain in `docs/39` §4).
15. Two hardening rates of a single crystal (single slip, then conjugate slip):
    `q_forest` of `dislocation_density_cp` (PINNACLE Phase 73). Set `k1`, `q_lat` and
    `q_forest` with the material-line model of `scripts/twin_a6_check.py` (stage `fit`)
    before the first finite-element run; `q_lat` is identified by the overshoot of the
    axis, not by the curve (`docs/39` §3).
16. `order` on a `[Variables]` entry does not make second-order elements. `[Mesh]
    second_order = true` does (§6f).
17. A measured curve whose loading slope is far below the elastic modulus contains the
    machine: compare at the plastic strain, and check which strain the source used for
    its true stress (`docs/39` §2).

Limits to state in every report: the lattice of the twinned volume is not reoriented; the
0-D network route (`cp_constitutive`) refuses a material with twin systems.

## 2. A weak or tough interface in a phase-field fracture run

`pfd_fracture` with `Gc_scale_function = <name>`; the `[Functions]` entry `<name>` is the
multiplier of `Gc` in space (1 away from the interface). Put a sharp step on element
boundaries, or use a smooth step a few elements wide. The multiplier written in the deck is
the apparent fracture energy of the boundary only for a band several damage lengths `l0`
wide: a crack along a band of width `l0` with the multiplier 0.25 pays 0.39 (sharp) or 0.48
(smooth) of the bulk value for a crack at rest that is resolved, and a mesh of
`h = l0/2` adds 9 % to the smooth one. The table of `docs/26_weak_band_width_check.md`
§3 gives the multiplier to write for a wanted apparent ratio (case B2). A crack that
runs along the band pays more on a coarse mesh, and more in the band than in the bulk:
with two elements per `l0` it needs 0.74 of the load of a crack in the bulk, with twelve
0.55, at zero element size 0.49 to 0.50 (`docs/31_weak_band_crack_propagation_check.md`).
A crack that has to open needs the block solve (`pf_fem_transient` with
`stress_divergence damage_variable = d`) or a constitutive route; `staggered` with the
plain elastic kernel drives the damage and does not degrade the stiffness.

Elements are linear in every route. `[Variables] order` is the number of Gauss points
per direction (on quadrilaterals and hexahedra both values give the 2 × 2 (× 2) rule;
on a line `order = 1` is the one-point rule).

## 3. A prescribed twin lamella and its boundaries (PINNACLE Phase 51)

1. Lattice: `[OrientationField]` with the parent `euler_angles` and a `[./twins]` sub-block,
   one entry per lamella: `structure`, `c_over_a`, `family`, `variant`, `point` (any point of
   the mid-plane) and `thickness`. Elements whose centroid lies within half the thickness of
   the twin plane get the twinned orientation. The log line "twin '<name>': N elements
   reoriented" gives the plane normal in the sample frame: check it against the intended
   trace.
2. Boundaries: `[Functions]`, `kind = interface_band` with the same lamella (`twin_family`,
   `twin_variant`, `twin_c_over_a`, `twin_parent_euler_angles`, `twin_point`,
   `twin_thickness`), `value_bulk`, `value_interface`, `width`, `profile` (`smooth` or
   `sharp`). The same function takes `planes` or Voronoi `seeds` for other interfaces. The
   lamella is stated twice, in the orientation field and in the function: keep the two equal.
3. Cleavage: `pfd_fracture` with `anisotropy = cleavage`, `cleavage_planes` (crystal frame)
   and `anisotropy_weight`; the tensor follows the orientation field element by element.
   FE routes only: the network route refuses a tensor that varies in space.
4. Output: an `[AuxKernels]` entry `type = function_field` writes the multiplier next to the
   damage field. In a coupled run this reaches `fields.vtk` from PINNACLE 29e244e on.
5. `stress_divergence` is plane stress in 2-D unless `planar_formulation = plane_strain`;
   the closed form of the bulk damage has to use the same.

## 4. A twin that grows: order parameter with a transformation strain (PINNACLE Phase 52)

1. Variables: the displacement `u` (2 components) and the order parameter `eta`, both
   `family = fem`. Executioner `pf_fem_transient`: both are solved in one Newton iteration.
2. Twin strain: `[Materials]`, `kind = transformation_strain`, `variable = eta`, and either
   `strains` (typed) or `twin_structure`, `twin_family`, `twin_variants`, `twin_c_over_a`,
   `euler_angles`. In 2-D the parent orientation has to put the twin shear in the plane
   (Mg {10-12} variant 1: Bunge angles 180, 90, 90); an out-of-plane part is refused.
3. Kernels: `stress_divergence` with `eigenstrain = <material>` on `u`; `time_derivative`,
   `ac_bulk` (material `double_well`), `ac_interface`, `ac_transformation_driving` on `eta`,
   all with the same mobility.
4. Double well: `barrier_height` b means f = 16 b η²(1 − η)², so W = 16 b. Half-width
   δ = √(κ / 2W); choose κ so that δ is at least 1.5 elements. The boundary energy
   √(2κW)/6 follows; it cannot be chosen independently.
5. Seed: `[ICs]`, `kind = tanh_interface` with `normal`, `point`, `thickness` and
   `width = 4 δ`. The thickness has to be at least twice the width, or the lamella dissolves.
6. `equilibrate_initial_state = true`: solves `u` for the seeded twin before the first
   step. Without it the first step starts from a stress of the order of C ε0.
7. Load: Dirichlet conditions (a `function` scales them in time; the parsed expression may
   not contain a comma). No vector traction condition in this executioner. Start the
   displacement at the value that fits the seeded twin, or the twin shrinks at once.
8. Tolerances: the default `newton_tol` is absolute (1e-10); in MPa and µm set
   `newton_tol = 1e-7` and `newton_rtol = 1e-9`.
9. Output: `solver_history.csv` has `eta_mean` (the twin fraction) per step; `fields.vtk`
   has the last state (`field_eta`, `field_u`).

Check of the boundary itself (case A1, `docs/24` §2): hold the top face at the shear of
the stress-free twin, `U = gamma_tw T0`; the boundary then stays in place and its
profile, width and energy can be compared with the closed form. If the seeded profile is
not the equilibrium one, keep the time step below the relaxation time of the profile,
`1/(L W)`.

## 5. Nucleation of the twin field (PINNACLE Phase 54)

1. `[Utilities]`, `kind = nucleation_inserter`: `rate_density`, `radius` (half-thickness of
   the nucleus), `mask_width`, `hold_time`; `driving_kernel` (the name of the
   `ac_transformation_driving` kernel), `driving_threshold` G0, `driving_exponent` m;
   `rate_function` (a `[Functions]` entry, for example `interface_band` with
   `value_bulk = 0`, `value_interface = 1`); `nucleus_normal` (the twin-plane normal in the
   sample frame: a plate, not a ball).
2. `[Kernels]`, `type = nucleation_penalty` on the order parameter with `events_only = true`
   and the mobility of the other kernels.
3. Choose the threshold from the mesh, not from the material: the nucleus is at least two
   boundary widths thick, and it needs the elongation `thickness / n_y * eps0_yy`. Put the
   threshold where the load is close to that elongation and keep `hold_time` short. An event
   long before it ends in a half-transformed state (`docs/20` §4).
4. The events are in the result of the Python interface
   (`history[...]["services"][<utility>]`), not in `solver_history.csv`; from the files the
   event is the first step with `eta_max > 0`.
5. `[Global] seed` moves the event in time and place; state it with every result.

## 6. A twin field with damage (PINNACLE Phase 55)

1. Start from a twin-field deck (§4). Add a variable `d` (one component, linear).
2. `[Materials]`: `pfd_fracture` (`Gc`, `length_scale`; for a weaker twin boundary
   `Gc_interface_variable = eta` and `Gc_interface_value`), and `pfd_driving_force`.
3. `stress_divergence`: add `damage_variable = d` and `damage_driving_force = <the
   pfd_driving_force material>`.
4. `[Kernels]` on `d`: `pfd_evolution` (`fracture`, `driving_force`, `dim`) and a
   `time_derivative` whose coefficient is the viscosity. No boundary condition on `d`.
5. Start the top displacement at the stress-free elongation of the seeded twin; keep the
   lamella two boundary half-widths away from corners that are fixed in both directions.
6. Run the control with `Gc_interface_value = 1` and report the damage on the boundary
   relative to it (`docs/21` §4). Six or more elements per boundary half-width when the
   damage on the boundary is the result.
7. Outputs: `d_max`, `d_mean`, `d_min`, `eta_mean` per step in `solver_history.csv`;
   `field_d`, `field_eta` in `fields.vtk`.

## 6a. Slip beside the twin (PINNACLE Phase 59)

1. Start from a twin-field deck (§4), with or without damage (§6). Plane strain or 3-D;
   plane stress is refused with slip.
2. `[Materials]`: `kind = crystal_slip` with `twin = <the transformation_strain
   material>`. The crystal (`hcp`, `c_over_a`, orientation) is taken from the twin
   material when that one is built from a twin family; `slip_families` names the slip
   families, and `tau_c0`, `hardening_modulus`, `tau_sat`, `hardening_exponent` take one
   value per family in that order; `latent_ratio`, `gamma0`, `rate_exponent` are scalars.
   The twin slips on the parent's systems turned by the half turn about the twin plane,
   with weight h(eta); `twin_slip = false` keeps the parent's systems everywhere.
3. `stress_divergence`: add `plasticity = <the crystal_slip material>`. The twin row and
   the damage row need no change; they read the stress that slip leaves.
4. `[Executioner]`: `line_search = backtracking` (a rate exponent of 20 makes a full
   Newton step overshoot). `equilibrate_initial_state` is an elastic balance: nothing
   slips in it. Time is real: `gamma0` is a rate per second.
5. `[Output] fields`: add `accumulated_slip`, `plastic_work`,
   `equivalent_plastic_strain` (element fields of `fields.vtk`). The step history holds
   `mean_stress_ij` and `mean_strain_ij`, the stress-strain curve of the run, for every
   deck of §4 and §6 from this revision on.
6. For images at initiation and an animation: `snapshots_every = k` in `[Executioner]`
   writes the nodal fields every k-th step.
7. Provenance: slip parameters calibrated in a finite-strain polycrystal model are
   `assumed` in this small-strain model with a resolved twin; say so in the deck header.
   Judge a step in which the slip increment is a large part of the strain by halving
   `dt`.

## 6b. Grains with their own lattices (PINNACLE Phase 62)

1. `[OrientationField]`: the lattice of each element. For a few grains a `point_file`
   source with one point per grain and `interpolation = nearest`; set
   `fallback = nearest` when the points do not span the mesh (the default gives the
   elements outside their box a random lattice). File columns:
   `x,y,z,phi1,Phi,phi2,grain_id` (Bunge angles in degrees; z = 0 on a 2-D mesh).
2. `transformation_strain`: `orientation_field = true` in place of `euler_angles`. The
   twin plane and the twin strain are then those of the lattice of each element. In a
   2-D model every lattice must keep the twin shear in the plane; the run stops with the
   first element that does not.
3. `crystal_slip` with `twin = <that material>` follows it without a key of its own.
4. A seeded lamella per grain: one `[Functions] kind = parsed` entry that sums the
   lamellae (the profile of `tanh_interface`:
   `0.5*(tanh(2*(s+T/2)/w)-tanh(2*(s-T/2)/w))` with `s` the distance from the mid-plane
   along the twin-plane normal of the grain), read by `[ICs] kind = from_function`.
   Functions of `math` are written by their bare names in a parsed expression.
   The twin-plane normal of a lattice: build the material in Python and read
   `plane_normals` (`scripts/twin_polycrystal_check.py` holds the three of case B7c).
5. A lamella has to run from one free face to another inside its grain. One that ends
   inside a grain, or crosses into a neighbor on a plane that is no twin plane there,
   does not grow: Newton cuts the step again and again and the twin stays
   half-transformed. Choose lattices and grain shapes accordingly, and say so in the
   deck header.
6. Grain boundaries with their own fracture energy: `pfd_fracture Gc_scale_function =
   <an interface_band function>` beside `Gc_interface_variable` for the twin boundaries.
   The apparent value of a band depends on its width (`docs/26`).
7. Nucleation instead of seeds: `nucleation_inserter nucleus_normal_from_kernel = true`
   puts each nucleus on the twin plane of the grain it forms in (PINNACLE example
   `twin_nucleation_bicrystal_2d.i`). With slip resistances of a real alloy the grains
   yield far below the stress the demonstration values of the nucleation rule need
   (`docs/28` §4, `docs/29` §3): check the stress the plate reaches without events first.

## 6c. Resolution switched on during a twin-field run (PINNACLE Phases 61 and 63)

1. Wrap the executioner block of a twin-field deck (§4, §6, §6a):
   `[Executioner] type = dynamic_refinement`, `indicator = eta`, `measure = variation`,
   `threshold`, `layers`, `check_every = 1`, and the old block as `[./run]`.
   `scripts/twin_dynamic_refinement_check.py` writes such a deck from a source deck.
2. `threshold`: the change of the order parameter over one element of the starting mesh
   in the middle of a boundary is about (element size) / (boundary width) times 1.4 for
   a boundary at 45°; take a value below it. `layers`: the number of rings of starting
   elements the boundary may cross before the next check.
3. The run writes `dynamic_refinement.csv` (one row per mesh) and
   `dynamic_refinement/marks.npz` (the divided elements); the field series is on the
   last mesh. Compare a locally refined mesh by integrals (`mass` over the area), not by
   nodal means (`eta_mean`): the nodes are not uniform.
4. A run cuts its step when the damage localizes; `n_steps` counts steps, so a run with
   cut steps ends earlier in time than one without. Compare runs at a time all of them
   reached.
5. With `nucleation_inserter` (PINNACLE Phase 63): the event log is carried from mesh to
   mesh, so the mesh stays coarse until a twin forms and is refined on its boundaries
   from the step of the event on. The events after the first refinement are not those of
   the unrefined run (the random draw is keyed on the element).

## 6d. The fine mesh taken back (PINNACLE Phase 64)

1. Add to the `dynamic_refinement` block of §6c: `coarsen_threshold` (a fifth of
   `threshold` in case C1e), `coarsen_after` (checks in a row below it),
   `coarsen_min_fraction` (smallest share of the starting mesh worth a new mesh) and, in a
   run with damage, `coarsen_hold_field = d` with `coarsen_hold_value` (an element with
   damage above it is never joined). `scripts/twin_dynamic_refinement_check.py
   --coarsen-threshold ...` writes such a deck.
2. `dynamic_refinement.csv` gains the column `released_elements`.
3. Expect a saving only where a boundary travels. A lamella that is there from the start
   keeps its fine zone (`docs/32`).

## 6e. A twin boundary with a threshold of motion (PINNACLE Phase 65)

1. Add `[Kernels] [./resistance] type = ac_dissipation_threshold`, `variable = eta`,
   `threshold = f_c`, `rate_scale`, `mobility` (the mobility of the Allen-Cahn row) to a
   twin-field deck. A resolved shear stress threshold `tau_c` is `f_c = tau_c × twin
   shear`.
2. `rate_scale` times the length of the run between 0.001 and 0.01.
3. Measure the twin thickness by the integral of h(η) or the place of η = 1/2, not by the
   mean of η: the profile changes shape between a moving and a standing boundary.
4. On a boundary of fewer than two elements per half-width add `line_search =
   backtracking` and `max_newton_iter = 40` to the executioner.

## 6f. Second-order cells (PINNACLE Phase 66)

1. `[Mesh] second_order = true` turns the lines, quadrilaterals or hexahedra of a
   generated or read mesh into `Line3`, `Quad9`, `Hex27`. Nothing else in the deck
   changes; executioners that were not checked on such a mesh refuse it.
2. With the same cells expect about ten times the time of the block solve, with the same
   nodes about five times. On the lamella plate nine-node cells of 1 µm are as close to
   the fine plate as linear cells refined to 1/3 µm at the boundaries (`docs/35`).
3. A reader of the VTK output has to take nine nodes per cell (type 28); the corner
   nodes come first.

## 6g. A boundary as a cohesive interface (PINNACLE Phase 69)

1. The boundary has to lie along element faces. `[Mesh] split_boxes = 'name x_min y_min
   x_max y_max'`: the elements whose centroid is in the box get their own copies of the
   nodes they share with the rest. Dirichlet conditions on outer faces hold both copies.
2. `[BCs]` `kind = cohesive_interface`, `variable` (the displacement), `interface =
   name`, `strength`, `fracture_energy`; `precrack_box` for a part that starts separated.
   Executioner `pf_fem_transient`; a deck with a displacement and the interface alone
   runs in load steps.
3. Strength: above the stress the interface carries far from the crack when the crack
   runs, or the whole interface fails at once. Elements: several node pairs in the
   process zone E′ × fracture energy / strength².
4. If the run stops with step cutbacks at the peak load, set `relaxation_time` (a small
   part of the time over which the load changes) and repeat with half the value: the
   result depends on it (1 to 2 % in `docs/36`).
5. A second variable (order parameter, damage) has two values on the interface: add
   `kind = interface_tie` with a `penalty` to keep it continuous, or leave it as a wall.
6. Read `<bc>_broken_area`, `<bc>_dissipated_energy` and `<bc>_max_opening` from
   `solver_history.csv` and the state of every node pair from `interface_<bc>.csv`. The
   opening along the interface in the field series is the difference of the
   displacement of the two nodes at one place.

## 7. A fine patch in a coarse run: one-way sub-model (PINNACLE Phase 56)

1. Global deck: the whole body on the coarse mesh. Add
   `[Utilities] kind = field_series_recorder`, `variable = u`, `file = <series>.npz`.
   Works with `cp_quasi_static`, `staggered` and `pf_fem_transient`.
2. Local deck: the same blocks on a mesh of the patch region. Replace the boundary
   conditions on u by one `dirichlet` per patch face with `components = [0, 1]` and
   `value_functions = 'ux uy'`, where `ux`, `uy` are `[Functions] kind = field_series`
   with `file = <series>.npz` and `component = 0`, `1`. Faces of the patch that are real
   surfaces of the body keep their real conditions.
3. Same time axis in both decks. Initial conditions of the other fields by formula, so
   that the patch seeds them on its own mesh. Nothing but the displacement is passed.
4. Keep the patch faces several coarse elements away from the feature and from the loaded
   faces. Leave the strip next to the patch faces out of any result.
5. Run the global deck, then the local deck (paths in a deck are relative to the working
   directory).
6. Valid while the patch does not soften the body (`docs/22` §4). Check one case against
   a fine run of the whole body before relying on it.

### Two-way (PINNACLE Phase 57)

Use it when the patch holds something the coarse mesh cannot represent in its stiffness
(a void, a crack, heavy damage). Where the coarse run only lacks resolution of a field
inside the patch, the one-way sub-model gives the same result (`docs/22` §6).

1. Local deck: add a `field_series_recorder` on u.
2. Global deck: `[Mesh] node_set_boxes = 'inner x_min y_min x_max y_max'`, a box inside
   the patch that contains the feature and leaves an overlap of two or more coarse
   elements to the patch faces; two `field_series` functions reading the local archive; a
   `dirichlet` on `inner` with `value_functions`.
3. Global deck: `[Executioner] type = schwarz_alternating`, `local_deck`,
   `feedback_bcs = 'inner'`, `tolerance`, `acceleration = aitken`, and the former
   executioner block as the sub-block `[./global]`.
4. One command (`pinnacle run <global deck>`) runs both decks until the exchange stops
   changing. The passes and their changes are in the log of the global run. A pass costs
   one global and one local run.
5. The result of interest is the output of the local deck. In the inner box the coarse
   displacement is the patch's; other coarse fields there are not results.

### A patch placed by an indicator (PINNACLE Phase 58)

Use it when the place of the feature is not known beforehand, or to let the patch grow
with it. Not for a feature that crosses the body (`docs/22` §7).

1. Local deck: the fine mesh of the WHOLE body with the conditions of the body, plus a
   `dirichlet` with `value_functions` on the node set `cut`. No `keep_box` in the deck:
   the executioner sets it. A set of the body with no node in the patch is empty; an
   executioner key that needs a non-empty set (`reaction_node_set`) must name another.
2. Global deck: a second `field_series_recorder` on the indicator variable (damage, order
   parameter); in `schwarz_alternating`: `indicator_file`, `indicator_threshold`,
   `patch_margin`, `patch_overlap` (smaller than the margin; two or more coarse
   elements), `feedback_node_set` (the node set of the feedback condition; not declared
   in `[Mesh]`).
3. Optional: the same recorder in the local deck and `local_indicator_file`, so that the
   patch grows when the fine zone nears the cut.
4. The passes, with `patch_active` and `patch_changed`, are in
   `<output_dir>/schwarz_alternating.csv` of the global deck; the box in the log.
5. Without the executioner, `[Mesh] keep_box` alone gives a hand-placed patch from the
   fine mesh of the body: the one-way sub-model of §7 without a patch mesh. The Al 2219
   verification uses it this way (`docs/workflow_global_local_plate.md`).

## 8. A published phase-field model as a deck (cases B7d and A4c, PINNACLE Phase 71)

1. Read the full text and write down, before any deck, what the model does not state:
   the start value or noise of every order parameter (a twin order parameter with
   `f'(0) = 0` and a damage with the cubic degradation both rest at zero for any load),
   the size, value and duration of an inserted nucleus, the residual stiffness, which of
   two printed forms of an equation was programmed. Every such item becomes a value of
   provenance `assumed` or `calibrated` in the deck header and a limit of the comparison.
2. Potentials. A double-obstacle potential is not in PINNACLE; a double well with the
   same boundary energy, boundary width and boundary speed per driving force is
   (`docs/40` §2 for the three equations). Two twin variants that exclude each other:
   `multiphase_free_energy` with the variants as phases and `gamma` for their cross term.
3. Boundary energy that differs along and across the twin plane: `ac_interface` with
   `gradient_normal` (the twin-plane normal in the sample frame) and
   `gradient_coefficient_normal`.
4. Damage. Name the degradation of the source on the mechanics kernel
   (`degradation = <pfd_degradation material>`); since Phase 71 the damage row uses its
   slope. A split of the driving energy: `damage_split = volumetric_deviatoric`. With the
   cubic form give the damage a start, `s` of the material; it is the amplitude the
   source does not state. Scan it on a coarse mesh before the fine run.
   With the cubic form also set `tangent_continuation = true` on the `pfd_degradation`
   material (PINNACLE Phase 72): beside a crack the damage of the block solve leaves
   0 ≤ d ≤ 1, and the cubic formula turns into a negative stiffness there; the Newton
   iteration then stalls at the step at which the crack starts to run (`docs/38` §3).
   A model that states no history field: `irreversible = false` on the
   `pfd_driving_force` material. With the history field the crack widens to a wedge
   behind its tip; compare the damaged area and the crack length of both (`docs/38` §3).
5. Slip with `h0 sech²` hardening: `crystal_slip`, `hardening_law = sech2`.
6. A twin order parameter that rests at zero: a constant source on it (`[Kernels] type =
   body_source`, `value` a small rate). The onset moves with the logarithm of the rate (0.011 % strain per
   decade in case B7d): set it on the strain of the first twin of the source, on the
   coarse mesh (`docs/38` §4).
7. Compare what does not depend on the unstated amplitudes first (elastic slope with
   the notch, order of the events, band angle and width, stress after the twin has
   crossed, rate of the twin fraction), then the onsets, with the amplitudes named.

## 9. Checks before a campaign

One case first (CLAUDE.md, rule 5): run it, compare it with its closed form or reference,
add its ledger row, and ask the author before the campaign.
