# Case A1 on the PINN+FEM route (docs/17 section 7 and section 9, Route 2: "PINN for A1"): the
# planar twin boundary at rest of decks/twin/A1_twin_boundary_at_rest.i, as a stationary
# problem. Accuracy tier 2 (closed form). All values are dimensionless verification values
# [assumed]; none is a material value.
#
# PHYSICAL PROBLEM. A line across a twin boundary, 1 long: twin (eta = 1) at x = 0, parent
#   (eta = 0) at x = 1. The strip of case A1 is free of stress when its boundary is at
#   rest, so the transformation strain and the displacement drop out and the profile of
#   the order parameter is the stationary state of the double-well energy alone.
#
# WHY. The plan names the network routes of the twin field as open; the stationary
#   boundary is the part of it within reach of the existing network executioners. The
#   case measures what a network gives for the three numbers every twin run of this study
#   rests on: profile, width and energy of the boundary.
#
# CLOSED FORM (as case A1). Free energy W eta^2 (1 - eta)^2 + kappa/2 |grad eta|^2:
#       eta(x) = 1/2 [1 - tanh((x - x0) / (2 delta))],   delta = sqrt(kappa / (2 W)),
#       energy per unit area of the boundary = sqrt(2 kappa W) / 6,
#       distance between eta = 0.9 and eta = 0.1: 2 delta ln 9.
#   Here W = 1, kappa = 8e-4: delta = 0.02, energy 0.0066667, 10-90 width 0.08789.
#   The position x0 is not fixed by the stationary problem (a boundary far from both ends
#   is in equilibrium anywhere); the script reports where the network leaves it.
#
# BLOCK STORY.
#   [Variables]   eta, linear FE.
#   [Materials]   well: double well (f = 16 barrier_height eta^2 (1-eta)^2, so W = 1).
#   [Kernels]     time_derivative + ac_bulk + ac_interface on eta (the stationary residual
#                 drops the time derivative).
#   [ICs]         tanh_interface: boundary at x = 0.3 with twice its equilibrium width, as
#                 case A1. It is the function the network is fitted to before the
#                 residual is minimized.
#   [BCs]         eta = 1 at x = 0, eta = 0 at x = 1.
#   [Executioner] pf_pinn_fem_hybrid: the network of the PINN deck with 30 instead of 200
#                 L-BFGS iterations as the starting state, then Newton on the FE equations.
#
# LOADING STORY. None: nothing drives the boundary.
#
# UNITS: dimensionless (W = 1, length of the line 1).
#
# EXPECTED RESULT: docs/30 (measured values are kept there, not here).

[Global]
  backend    = torch
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A1_twin_boundary_at_rest_pinn_fem
[]

[Problem]
  type          = composed
  dimension     = 1
  finite_strain = false
[]

[Mesh]
  type      = line_mesh
  domain    = '0.0 1.0'
  divisions = 200               # 0.005: four elements per half-width, as case A1
[]

[Variables]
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
[]

[Kernels]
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
    spatial_dim          = 1
  []
  [./interface]
    type                 = ac_interface
    variable             = eta
    mobility             = 10.0
    gradient_coefficient = 0.0008   # kappa: delta = sqrt(kappa / (2 W)) = 0.02
    spatial_dim          = 1
  []
[]

[ICs]
  [./boundary]
    variable  = eta
    kind      = tanh_interface
    axis      = 0
    position  = 0.3
    width     = 0.16            # 8 delta: twice the equilibrium width
    amplitude = 1.0
  []
[]

[BCs]
  [./twin]
    variable   = eta
    kind       = dirichlet
    node_set   = xmin
    components = [0]
    values     = [1.0]
  []
  [./parent]
    variable   = eta
    kind       = dirichlet
    node_set   = xmax
    components = [0]
    values     = [0.0]
  []
[]

[Executioner]
  type = pf_pinn_fem_hybrid
  [./pinn]                      # the network gives the starting state
    type                 = pf_pinn_stationary
    hidden_layers        = 3
    neurons              = 32
    collocation_interior = 400
    pretrain_epochs      = 2000
    lbfgs_iters          = 30
  []
  [./fem]                       # one implicit step far longer than any relaxation time:
    type            = pf_fem_transient   # Newton on the stationary FE equations
    scheme          = bdf1
    n_steps         = 1
    dt              = 1.0e12
    max_newton_iter = 50
    max_cutbacks    = 0
  []
[]

[Postprocessors]
  [./boundary_energy]
    type        = total_free_energy
    bulk_field  = field_eta
    free_energy = well
    [./gradient_fields]
      [./eta]
        field = field_eta
        kappa = 0.0008
      []
    []
  []
[]

[Output]
  formats = 'vtk csv json'
  fields  = 'eta'
[]
