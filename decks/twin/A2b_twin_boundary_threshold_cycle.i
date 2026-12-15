# Case A2b (docs/17 item 27): a twin boundary with a threshold of motion, load cycle.
#
# The strip of A2b_twin_boundary_threshold_strip.i with the top displacement taken through a
# cycle at the rate dU/dt = 2e-5: U = 0.03 (no stress with the starting twin, T0 = 0.3) up
# to 0.06, down to 0, up to 0.06 again. Values `assumed` (verification case).
#
# Expected outcome (closed form, tier 1). The stress in the strip is tau = mu (U - gamma T)/H,
#   T the transformed thickness (integral of h(eta)).
#   * |tau| < tau_c = 0.01: the boundary stands still, tau follows U with the slope mu / H = 1.
#   * beyond: the boundary moves at dT/dt = (dU/dt) / gamma and the stress stays at
#     +/- (tau_c + tau_v), tau_v = (dU/dt) / (6 L delta gamma^2) = 0.00167 (viscous part).
#   * the loop of tau against U has the height 2 (tau_c + tau_v) = 0.0233; the viscous law
#     alone gives 2 tau_v = 0.0033 at this rate and none at a slow one.
#   * thickness at the turning points: T = (U -/+ (tau_c + tau_v) H / mu) / gamma:
#     0.483 at U = 0.06, 0.117 at U = 0.
#
# Run from this folder: pinnacle run A2b_twin_boundary_threshold_cycle.i  (about 5 min)

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A2b_twin_boundary_threshold_cycle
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
  [./resistance]
    type       = ac_dissipation_threshold
    variable   = eta
    threshold  = 0.001          # f_c: tau_c = f_c / gamma = 0.01
    rate_scale = 1.0e-6         # 7500 time units: rate_scale * time = 0.0075
    mobility   = 10.0           # the same L
  []
[]

[ICs]
  [./boundary]
    variable  = eta
    kind      = tanh_interface
    axis      = 1               # eta = 1 (twin) below y = 0.3
    position  = 0.3
    width     = 0.08            # 4 delta: the equilibrium profile
    amplitude = 1.0
  []
[]

[Functions]
  [./top_displacement]
    kind  = piecewise_table
    knots = '0 0.03  1500 0.06  4500 0.0  7500 0.06'   # U(t): up, down through zero, up again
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
    values     = [1.0, 0.0]     # times top_displacement(t). THE load.
    function   = top_displacement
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
  n_steps                   = 750
  dt                        = 10.0
  snapshots_every           = 5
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
  formats = 'csv json vtk'
  fields  = 'eta'
[]
