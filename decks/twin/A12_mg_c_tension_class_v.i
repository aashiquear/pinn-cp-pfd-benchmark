# Case A12 (docs/17 section 7): twinning in the constitutive law (class V) for the crystal
# and the load of the twin phase-field runs of case A4 (class P).
# A 2 x 1 x 1 mm single-crystal bar of magnesium, c axis along x, pulled along x to 1.8 %
# strain at 8.33e-3 /s (the nominal rate of decks/twin/A4_mg_twin_nucleation_at_boundary.i:
# 0.5 um/s on 60 um), with no strain along z (plane strain, as in the plate of case A4) and
# the y faces free. The fields are uniform: this is a material-point run.
# Expected: elastic to the twin plateau, then twin fraction f = eps_p / (gamma_tw m).
# Compared in docs/29_twin_class_v_against_class_p.md with the phase-field runs of case A4:
# stress against strain, twin fraction against strain, wall time. Tier 2 (own comparison).
# The load is the Dirichlet value on xmax times the function load_program.
#
# Values and provenance: as decks/twin/A3_mg_c_tension_cycle.i (this deck differs from it in
# the load path, the strain rate and the z faces).
#   C11, C12, C13, C33, C44          reported_table  (yaghoobi 2022 detwinning) Table 1, pure Mg
#   family_tau_c0 = 5, 45, 70 MPa    reported_table  Table 3 (Mg-4Al, calibrated there)
#   twin_tau_c0 = 16 MPa             reported_table  Table 3, twinning operations B, C, D
#   c_over_a = 1.624                 assumed         pure Mg; twin shear 0.1289
#   gamma0 = 1e-3 /s, n = 20         assumed         the source model is rate independent
#   alpha0 = k1 = k2 = 0             assumed         no slip hardening
# The lattice of the twinned volume is not reoriented (PINNACLE ADR 0068).
# UNITS: mm, MPa, s. Run: scripts/twin_a12_check.py.

[Global]
  backend    = torch          # reverse-mode autograd for implicit_tangent = consistent
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A12_mg_c_tension_class_v
[]

[Mesh]
  type      = box_mesh
  domain    = '0 0 0 2 1 1'   # mm: x in [0, 2], y and z in [0, 1]
  divisions = '2 1 1'         # the fields are uniform; two elements along the bar
[]

[Variables]
  [./u]
    family     = fem
    components = 3
    order      = 2
  []
[]

[Materials]
  # Magnesium: dislocation-density crystal plasticity with twin systems. Stresses in MPa.
  [./cp]
    kind                = dislocation_density_cp
    C11                 = 59.4e3       # MPa, hexagonal elastic constants of pure Mg
    C12                 = 25.61e3      # MPa
    C13                 = 21.44e3      # MPa; C13 and C33 switch the stiffness to hexagonal
    C33                 = 61.6e3       # MPa
    C44                 = 16.4e3       # MPa
    mu                  = 16.4e3       # MPa, shear modulus of the Taylor term (unused: alpha0 = 0)
    gamma0              = 1.0e-3       # 1/s, reference shear rate of slip and twinning
    rate_exponent_n     = 20.0         # power-law exponent
    alpha0              = 0.0          # no Taylor hardening: constant slip resistances
    k1                  = 0.0          # no dislocation storage
    k2                  = 0.0          # no dynamic recovery
    # one initial resistance per slip family, in the order of slip_families below (MPa)
    family_tau_c0       = '5.0 45.0 70.0'
    # one value per twin family, in the order of twin_families below (MPa)
    twin_tau_c0         = '16.0'       # resistance to twin growth
    twin_detwin_tau_c0  = '16.0'       # resistance to twin shrinkage; remove to forbid detwinning
    twin_fraction_max   = 1.0          # twinning stops when the whole point has twinned
    [./crystal]
      structure         = hcp
      c_over_a          = 1.624        # Mg
      slip_families     = 'basal prismatic pyramidal_ca'
      twin_families     = 'tensile_1012'   # {10-12}<-1011>, six variants
      loading_direction = '0 0 1'      # crystal direction along the load: the c axis
      loading_axis      = '1 0 0'      # the sample axis it is aligned with (x)
      free_rotation_deg = 0.0          # rotation about the load axis
    []
  []
[]

[Kernels]
  [./sd_cp]
    type                = stress_divergence_cp
    variable            = u
    material            = cp
    dim                 = 3
    finite_strain       = true           # required in 3-D: F = I + grad u
    state_update        = implicit       # explicit (default) | iterated | implicit
    implicit_integrator = backward_euler # local Newton on the slip increments (default)
    implicit_tangent    = consistent     # consistent (default; autograd) | finite_difference
  []
[]

[Functions]
  [./load_program]
    # lambda(t) in real time; knots are (time, value) pairs.
    kind  = piecewise_table
    knots = '0.0 0.0  2.16 1.0'   # monotonic: 1.8 % strain in 2.16 s
  []
[]

[BCs]
  [./xmin]
    variable   = u
    kind       = dirichlet
    node_set   = xmin
    components = [0]
    values     = [0.0]
  []
  [./xmax]
    variable   = u
    kind       = dirichlet
    node_set   = xmax
    components = [0]
    values     = [0.036]              # mm: 1.8 % of the 2 mm bar, times load_program(t). THE load.
  []
  [./ymin]
    variable   = u
    kind       = dirichlet
    node_set   = ymin
    components = [1]
    values     = [0.0]
  []
  [./zmin]
    variable   = u
    kind       = dirichlet
    node_set   = zmin
    components = [2]
    values     = [0.0]
  []
  [./zmax]
    # Plane strain: with zmin, no strain along z, as in the plate of the phase-field runs.
    variable   = u
    kind       = dirichlet
    node_set   = zmax
    components = [2]
    values     = [0.0]
  []
[]

[Executioner]
  type               = cp_quasi_static
  n_steps            = 36        # steps of 5e-4 strain
  t_end              = 2.16      # s: strain rate 8.33e-3 /s, that of the plate runs
  load_function      = load_program
  newton_tol         = 1.0e-6            # N, absolute residual norm
  max_iter           = 50
  linear_method      = direct
  reaction_node_set  = xmax              # reaction_x/y/z per step: the force on the pulled face
  gauge_node_sets    = 'xmin xmax'       # gauge_strain per step: change of separation / separation
  live_history       = true              # solver_history.csv is rewritten after every step (default)
  strict_convergence = true              # raise if a step is abandoned instead of returning a partial path
[]

[Output]
  formats         = 'vtk csv json'
  save_checkpoint = false
  fields          = 'displacement stress strain equivalent_plastic_strain slip_activity twin_fraction'
[]
