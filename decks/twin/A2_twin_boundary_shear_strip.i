# Case A2 (docs/17 section 7), first check of Route 2: a planar twin boundary driven by shear,
# stress relaxation with a closed form. Copy of the PINNACLE example
# examples/fem/phase_field/twinning/twin_boundary_shear_strip_2d.i (Phase 52, ADR 0071); only
# the output folder differs. Accuracy tier 2 (closed form). All values are dimensionless
# verification values [assumed]; none is a material value.
#
# PHYSICAL PROBLEM. A strip of crystal, 1 high (y), sheared along x. The lower 30 % is a twin
#   (order parameter eta = 1), the rest the parent (eta = 0); the twin plane is y = const and
#   the twin shear is along x, so the transformation strain is the simple shear
#   eps0 = gamma/2 (ex ey + ey ex) with gamma = 0.1. The top face is displaced by U = 0.05 and
#   held. The parent is then under the shear stress tau = mu (U - gamma T) / H, where T is the
#   twin thickness, and this stress drives the twin boundary into the parent until the twin
#   shear accommodates the whole displacement: T -> U / gamma = 0.5 (lever rule).
#
# WHY (what this deck exercises, Phase 52).
#   * material `transformation_strain`: the stress-free strain h(eta) eps0 of an order
#     parameter, h = 3 eta^2 - 2 eta^3;
#   * kernel `stress_divergence` with `eigenstrain`: sigma = C : (eps - h(eta) eps0), solved as
#     the displacement row of the block executioner;
#   * kernel `ac_transformation_driving`: the elastic driving force -L h'(eta) sigma : eps0 on
#     the Allen-Cahn row (the resolved shear stress times the twin shear);
#   * `equilibrate_initial_state`: the displacement is solved for the seeded twin before the
#     first step.
#   Displacement and order parameter are solved together, one Newton iteration per step.
#
# CLOSED FORM. With the double well W eta^2 (1 - eta)^2 and the gradient energy
#   kappa/2 |grad eta|^2 the boundary keeps its equilibrium profile of half-width
#   delta = sqrt(kappa / (2 W)) and moves at v = 6 L delta gamma tau. The shear stress is
#   uniform in the strip, so
#       T(t) = U/gamma - (U/gamma - T0) exp(-t / t_r),   t_r = H / (6 L delta mu gamma^2).
#   Here W = 1, kappa = 8e-4 (delta = 0.02), L = 10, mu = 1: t_r = 83.3, and
#   T(120) = 0.5 - 0.2 exp(-1.44) = 0.4526.
#
# BLOCK STORY.
#   [Variables]   u (2 components) and eta, both linear FE.
#   [Materials]   well: double well (f = 16 barrier_height eta^2 (1-eta)^2, so W = 1);
#                 twin: the transformation strain, typed in.
#   [Kernels]     stress_divergence(eigenstrain = twin) on u;
#                 time_derivative + ac_bulk + ac_interface + ac_transformation_driving on eta.
#   [ICs]         tanh_interface on eta: boundary at y = 0.3, the equilibrium width 4 delta.
#   [BCs]         bottom fixed; top u_x = U, u_y = 0; u_y = 0 on both sides. The mesh is one
#                 element wide, so the side condition holds u_y = 0 at every node and the
#                 strip is in simple shear (no bending).
#   [Executioner] pf_fem_transient, bdf2, 60 steps of 2.
#
# LOADING STORY (stated once: the Dirichlet BC on ymax). Displacement control, applied at
#   t = 0 and held; no [Functions] entry scales it. Time is physical (in units of 1/(L W)).
#
# UNITS: dimensionless (mu = 1, W = 1, H = 1).
#
# EXPECTED RESULT (measured, NumPy, about 2 s).
#   * mean of eta (the twin thickness): 0.3057 after the first step, 0.4529 at t = 120
#     (closed form 0.4526); the difference stays below 0.3 % of the thickness throughout.
#   * shear strain of the parent at t = 120: 0.00474 = (U - gamma T) / H.
#   * the total energy (elastic + double well + gradient) decreases at every step.
#   * 4 to 5 Newton iterations per step.

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A2_twin_boundary_shear_strip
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
  formats = 'csv json'
  fields  = 'eta'
[]
