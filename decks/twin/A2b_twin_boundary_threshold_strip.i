# Case A2b (docs/17 item 27): a twin boundary with a threshold of motion, held load.
#
# The strip of case A2 (decks/twin/A2_twin_boundary_shear_strip.i) with the kernel
# ac_dissipation_threshold of PINNACLE Phase 65 (ADR 0083) on the row of the twin order
# parameter: rate-independent dissipation f_c |d eta/dt| beside the viscous one.
#
# Values (dimensionless, provenance `assumed`: a verification case, not a material):
#   strip height H = 1, shear modulus mu = 1, twin shear gamma = 0.1, twin thickness at the
#   start T0 = 0.3, top displacement U = 0.05 (held), mobility L = 10, half-width of the
#   boundary delta = 0.02, threshold f_c = 0.001, so tau_c = f_c / gamma = 0.01
#   (half the starting stress tau = mu (U - gamma T0) / H = 0.02).
#
# Expected outcome (closed form, tier 1):
#   T(t) = T_inf - (T_inf - T0) exp(-t / t_r),  T_inf = (U - tau_c H / mu) / gamma = 0.4,
#   t_r = H / (6 L delta mu gamma^2) = 83.3;  T(120) = 0.3763.  Without threshold: T -> 0.5.
#
# Variants of this deck are written and run by scripts/twin_threshold_check.py (rate_scale
# 1e-4 and 1e-6; U = 0 for the way back; U = 0.035 inside the band with and without the
# kernel). Run from this folder: pinnacle run A2b_twin_boundary_threshold_strip.i

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A2b_twin_boundary_threshold_strip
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
    rate_scale = 1.0e-5         # smoothing of the sign; creep below threshold ~ rate_scale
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
    values     = [0.05, 0.0]    # U = 0.05 along x. THE load.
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
  n_steps                   = 60
  dt                        = 2.0
  snapshots_every           = 2      # field series: place of the boundary in time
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
