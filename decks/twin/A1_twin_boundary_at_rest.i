# Case A1 (docs/17 section 7): a planar twin boundary at rest. Profile, width and energy of
# the boundary against the closed form of the double-well model. The strip, the mesh and the
# components are those of case A2 (decks/twin/A2_twin_boundary_shear_strip.i); the top face
# is held at the displacement that leaves the strip free of stress, and the boundary starts
# with twice its equilibrium width. Accuracy tier 2 (closed form). All values are
# dimensionless verification values [assumed]; none is a material value.
#
# PHYSICAL PROBLEM. A strip of crystal, 1 high (y). The lower 30 % is a twin (order
#   parameter eta = 1), the rest the parent (eta = 0); the twin plane is y = const and the
#   twin shear gamma = 0.1 is along x. The top face is displaced by U = gamma T0 = 0.03, the
#   shear of a stress-free twin of thickness T0 = 0.3, and held. Nothing drives the boundary:
#   it keeps its position, and its profile relaxes from the seeded one to the equilibrium
#   profile of the free energy.
#
# WHY. The boundary of every twin run of this study (cases A2, A4, B7a, B7b, C1a) is this
#   profile; its width sets the mesh, and its energy is the quantity a deck fixes when it
#   widens the boundary numerically. The case checks them on the mesh density of case A2
#   (four elements per half-width) and, with the elastic row in the solve, that a
#   stress-free twin stays where it is.
#
# CLOSED FORM. Free energy W eta^2 (1 - eta)^2 + kappa/2 |grad eta|^2:
#       eta(y) = 1/2 [1 - tanh((y - y0) / (2 delta))],   delta = sqrt(kappa / (2 W)),
#       energy per unit area of the boundary = sqrt(2 kappa W) / 6,
#       distance between eta = 0.9 and eta = 0.1: 2 delta ln 9 = 4.394 delta.
#   Here W = 1, kappa = 8e-4: delta = 0.02, energy 0.0066667, 10-90 width 0.08789.
#   The strip is 0.02 wide, so its total energy is 1.3333e-4 once the elastic part is zero.
#
# BLOCK STORY.
#   [Variables]   u (2 components) and eta, both linear FE.
#   [Materials]   well: double well (f = 16 barrier_height eta^2 (1-eta)^2, so W = 1);
#                 twin: the transformation strain, typed in.
#   [Kernels]     stress_divergence(eigenstrain = twin) on u;
#                 time_derivative + ac_bulk + ac_interface + ac_transformation_driving on eta.
#   [ICs]         tanh_interface on eta: boundary at y = 0.3, width 8 delta (twice the
#                 equilibrium width).
#   [BCs]         bottom fixed; top u_x = U, u_y = 0; u_y = 0 on both sides (simple shear).
#   [Executioner] pf_fem_transient, bdf2, 120 steps of 0.025 (the profile relaxes in about
#                 1/(L W) = 0.1; with steps longer than that the second-order scheme
#                 overshoots and the energy is not monotone).
#
# LOADING STORY (stated once: the Dirichlet BC on ymax). Displacement control, applied at
#   t = 0 and held; no [Functions] entry scales it. Time is physical (in units of 1/(L W)).
#
# UNITS: dimensionless (mu = 1, W = 1, H = 1).
#
# EXPECTED RESULT: docs/24 section 2 (measured values are kept there, not here).

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A1_twin_boundary_at_rest
[]

[Problem]
  type          = composed
  dimension     = 2
  finite_strain = false
[]

[Mesh]
  type      = quad_mesh
  domain    = '0 0 0.02 1.0'
  divisions = '1 200'          # h = 0.005 = delta / 4 across the boundary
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
[]

[Materials]
  [./well]
    kind           = double_well
    barrier_height = 0.0625     # f = 16 * 0.0625 * eta^2 (1 - eta)^2: W = 1
  []
  [./twin]
    kind     = transformation_strain
    variable = eta
    strains  = '0 0.05 0.05 0'  # 2-D tensor, row by row: gamma/2 on the xy entries, gamma = 0.1
  []
[]

[Kernels]
  [./sd]
    type        = stress_divergence
    variable    = u
    young       = 2.6           # with nu = 0.3: mu = 1
    poisson     = 0.3
    dim         = 2
    eigenstrain = twin          # sigma = C : (eps - h(eta) eps0)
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
    mobility             = 10.0
    gradient_coefficient = 0.0008
    spatial_dim          = 2
  []
  [./interface]
    type                 = ac_interface
    variable             = eta
    mobility             = 10.0
    gradient_coefficient = 0.0008   # kappa: delta = sqrt(kappa / (2 W)) = 0.02
    spatial_dim          = 2
  []
  [./drive]
    type        = ac_transformation_driving
    variable    = eta
    eigenstrain = twin
    mobility    = 10.0          # the same L as ac_bulk and ac_interface
  []
[]

[ICs]
  [./boundary]
    variable  = eta
    kind      = tanh_interface
    axis      = 1               # eta = 1 (twin) below y = 0.3
    position  = 0.3
    width     = 0.16            # 8 delta: twice the equilibrium width, so the profile has to relax
    amplitude = 1.0
  []
[]

[BCs]
  [./bottom]
    variable   = u
    kind       = dirichlet
    node_set   = ymin
    components = [0, 1]
    values     = [0.0, 0.0]
  []
  [./top]
    variable   = u
    kind       = dirichlet
    node_set   = ymax
    components = [0, 1]
    values     = [0.03, 0.0]    # U = gamma T0 = 0.03 along x: the strip is free of stress
  []
  [./left]
    variable   = u
    kind       = dirichlet
    node_set   = xmin
    components = [1]
    values     = [0.0]
  []
  [./right]
    variable   = u
    kind       = dirichlet
    node_set   = xmax
    components = [1]
    values     = [0.0]
  []
[]

[Executioner]
  type                      = pf_fem_transient
  scheme                    = bdf2
  n_steps                   = 120
  dt                        = 0.025  # a quarter of the relaxation time of the profile, 1/(L W) = 0.1; end at 30 times it
  equilibrate_initial_state = true   # solve u for the seeded twin before the first step
[]

[Postprocessors]
  [./twin_fraction]
    type      = feature_volume_fraction
    field     = field_eta
    threshold = 0.5             # fraction of the strip with eta > 0.5
  []
[]

[Output]
  formats = 'vtk csv json'
  fields  = 'eta'
[]
