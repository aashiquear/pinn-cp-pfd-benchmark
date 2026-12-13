# Case C1a (docs/17 section 5, item M1; first check of Route 4): the middle of the plate of
# case B7a as a fine patch that follows the displacement of the coarse run (one-way
# sub-model, PINNACLE Phase 56, ADR 0074). Accuracy tier 2 (a consistency check against a
# fine run of the whole plate), not a comparison with a measurement.
#
# PHYSICAL PROBLEM. As B7a: a {10-12} twin lamella 8 um thick in a 40 x 60 um magnesium
#   plate under c-axis tension, displacement, twin order parameter and damage in one solve.
#   This deck solves only the region 8 < x < 32, 14 < y < 46 um, on a mesh three times
#   finer than B7a (h = 1/3 um). The lamella crosses the patch from its left to its right
#   face.
#
# WHY. Report 21 section 4 found that the damage on an inclined twin boundary needs about
#   six elements per boundary half-width; on the whole plate that is nine times the
#   elements. The patch has that resolution where the twin boundary is examined and leaves
#   the rest of the plate to the coarse run.
#
# RUN ORDER. The global run first: `scripts/twin_submodel_check.py` writes it as
#   results/twin/C1a_global.i (the deck of B7a with 14 steps and a
#   `field_series_recorder` on u) and runs it; it stores
#   results/twin/C1a_global/displacement_series.npz. Then this deck, from decks/twin/.
#
# BLOCK STORY.
#   [Variables]   u (2 components), eta, d: linear FE, as B7a.
#   [Functions]   ux, uy: the stored displacement of the global run (`field_series`).
#   [Materials]   as B7a.
#   [Kernels]     as B7a.
#   [ICs]         the same lamella as B7a (the initial condition is a formula, so the patch
#                 seeds it at its own resolution).
#   [BCs]         all four faces: u = (ux, uy) at every node, at the time of the step.
#                 No condition on eta or d (zero flux on the patch faces).
#   [Executioner] as B7a, 14 steps of 0.05 s.
#
# LOADING STORY (stated once: the four Dirichlet BCs with `value_functions`).
#   The patch has no load of its own. The time of this deck is the time of the global run.
#
# WHAT IS AND IS NOT TRANSFERRED. The displacement only. The twin field and the damage of
#   the patch evolve on their own from the same initial lamella; the patch does not act
#   back on the global run (one-way).
#
# VALUES AND PROVENANCE: those of B7a (see its header), unchanged.
#
# LIMITS: those of B7a, and those of a one-way sub-model: the boundary displacement
#   carries the error of the coarse run and does not know what the patch finds
#   (docs/22 section 4).
#
[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/C1a_mg_twin_lamella_patch
[]

[Problem]
  type          = composed
  dimension     = 2
  finite_strain = false
[]

[Mesh]
  type      = quad_mesh
  domain    = '8 14 32 46'      # um: the patch, 14 um away from the loaded and the fixed face
  divisions = '72 96'           # h = 1/3 um: six elements per boundary half-width
[]

[Variables]
  [./u]
    family     = fem
    components = 2
    order      = 1
  []
  [./eta]
    family     = fem
    components = 1
    order      = 1
  []
  [./d]                           # damage, 0 intact .. 1 broken
    family     = fem
    components = 1
    order      = 1
  []
[]

[Functions]
  [./ux]                          # x displacement of the global run B7a, in space and time
    kind      = field_series
    file      = ../../results/twin/C1a_global/displacement_series.npz
    component = 0                 # interpolated with the shape functions of the global mesh
  []
  [./uy]
    kind      = field_series
    file      = ../../results/twin/C1a_global/displacement_series.npz
    component = 1
  []
[]

[Materials]
  [./well]
    kind           = double_well
    barrier_height = 0.553125   # MPa; f = 16 * this * eta^2 (1 - eta)^2: W = 8.85 MPa
  []
  [./twin]
    kind           = transformation_strain
    variable       = eta
    twin_structure = hcp
    twin_family    = tensile_1012     # {10-12}<-1011> extension twin
    twin_variants  = '1'              # one order parameter: variant 1
    twin_c_over_a  = 1.624            # Mg; gives the twin shear 0.1289
    euler_angles   = '180 90 90'      # degrees (Bunge): c axis along y, the shear in the x-y plane
  []
  [./frac]
    kind                  = pfd_fracture
    Gc                    = 67.0      # MPa um (= J/m^2) [assumed]: AT2 strength about 415 MPa
    length_scale          = 2.0       # um [assumed]: l0 = 2 elements
    Gc_interface_variable = eta       # the fracture energy is lower where eta is between 0 and 1,
    Gc_interface_value    = 0.25      # down to 0.25 Gc in the middle of the boundary [reported_table for
                                      # grain boundaries; assumed for a twin boundary]
  []
  [./hist]
    kind = pfd_driving_force          # carries the history field H (largest energy reached)
  []
[]

[Kernels]
  [./dd_dt]
    type        = time_derivative
    variable    = d
    coefficient = 0.5                 # MPa s [assumed]: viscosity of the damage row
  []
  [./pfd]
    type          = pfd_evolution
    variable      = d
    dim           = 2
    fracture      = frac
    driving_force = hist              # in pf_fem_transient: one Newton solve with u and eta
  []
  [./sd]
    type               = stress_divergence
    variable           = u
    young              = 48490.0      # MPa [derived]
    poisson            = 0.2897
    dim                = 2
    planar_formulation = plane_strain
    eigenstrain        = twin
    damage_variable      = d          # stress = (1 - d)^2 C : (strain - twin strain)
    damage_driving_force = hist       # and this kernel reports the undegraded energy to `hist`
  []
  [./deta_dt]
    type        = time_derivative
    variable    = eta
    coefficient = 1.0
  []
  [./bulk]
    type                 = ac_bulk
    variable             = eta
    material             = well
    mobility             = 0.03       # 1/(MPa s) [assumed], see VALUES
    gradient_coefficient = 70.8
    spatial_dim          = 2
  []
  [./interface]
    type                 = ac_interface
    variable             = eta
    mobility             = 0.03
    gradient_coefficient = 70.8       # MPa um^2: half-width sqrt(70.8 / 17.7) = 2 um
    spatial_dim          = 2
  []
  [./drive]
    type        = ac_transformation_driving
    variable    = eta
    eigenstrain = twin
    mobility    = 0.03
  []
[]

[ICs]
  [./lamella]
    variable  = eta
    kind      = tanh_interface
    normal    = '0.683986 0.729495'   # twin-plane normal of variant 1 in the sample frame
    point     = '20 30'               # um, a point of the mid-plane
    thickness = 8.0                   # um
    width     = 8.0                   # um: 4 x the half-width
    amplitude = 1.0
  []
[]

[BCs]
  [./xmin]
    variable        = u
    kind            = dirichlet
    node_set        = xmin
    components      = [0, 1]
    value_functions = 'ux uy'       # u = displacement of the global run at this node. THE load.
  []
  [./xmax]
    variable        = u
    kind            = dirichlet
    node_set        = xmax
    components      = [0, 1]
    value_functions = 'ux uy'       # u = displacement of the global run at this node. THE load.
  []
  [./ymin]
    variable        = u
    kind            = dirichlet
    node_set        = ymin
    components      = [0, 1]
    value_functions = 'ux uy'       # u = displacement of the global run at this node. THE load.
  []
  [./ymax]
    variable        = u
    kind            = dirichlet
    node_set        = ymax
    components      = [0, 1]
    value_functions = 'ux uy'       # u = displacement of the global run at this node. THE load.
  []
[]

[Executioner]
  type                      = pf_fem_transient
  scheme                    = bdf1
  n_steps                   = 14      # to 0.7 s, before the plate of B7a breaks at its fixed face
  dt                        = 0.05    # s
  equilibrate_initial_state = true
  newton_tol                = 1.0e-7  # MPa um
  newton_rtol               = 1.0e-9
[]

[Postprocessors]
  [./twin_fraction]
    type      = feature_volume_fraction
    field     = field_eta
    threshold = 0.5
  []
[]

[Output]
  formats = 'vtk csv json'
  fields  = 'eta u d'
[]
