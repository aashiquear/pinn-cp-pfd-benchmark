# Case A3 (docs/17 section 7), magnesium, tension along the c axis and back, with the
# nucleation resistance of the source: operation A (a new twin) 21 MPa against 16 MPa for
# growth, lifted once a variant holds the fraction f0 = 0.005 (both reported_table / reported_text
# in (yaghoobi 2022 detwinning), Table 3 and section 3). Expected: a stress peak at
# 21/16 of the plateau, then the plateau of A3_mg_c_tension_cycle. Tier 2 (closed form).
# The load is the Dirichlet value on xmax times the function load_program.#
# Values and provenance (PROJECT_GUIDELINES section 4; data/extracted/mg4al_yaghoobi2022_tables.csv):
#   C11, C12, C13, C33, C44          reported_table  (yaghoobi 2022 detwinning) Table 1, pure Mg
#   family_tau_c0 = 5, 45, 70 MPa    reported_table  Table 3, initial resistances of basal,
#                                    prismatic and pyramidal <c+a> slip of Mg-4Al (calibrated
#                                    there against the polycrystal test)
#   twin_tau_c0 = 16 MPa             reported_table  Table 3, twinning operations B, C, D
#   twin_detwin_tau_c0 = 16 MPa      reported_table  Table 3 (operations C, D share the value)
#   c_over_a = 1.624                 assumed         pure Mg; gives the twin shear 0.1289
#                                    (the paper states 0.129, reported_text)
#   gamma0 = 1e-3 /s, n = 20         assumed         the source model is rate independent
#   alpha0 = k1 = k2 = 0             assumed         no slip hardening: the Voce hardening of
#                                    Table 3 is not the hardening law of this material model
# The lattice of the twinned volume is not reoriented (PINNACLE ADR 0068).
# UNITS: mm, MPa, s. Run: scripts/twin_a3_check.py. Record: docs/18_twin_material_point_check.md.

[Global]
  backend    = torch          # reverse-mode autograd for implicit_tangent = consistent
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A3_mg_c_tension_cycle_nucleation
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
    twin_nucleation_tau_c0   = '21.0'   # MPa, resistance of a variant below twin_nucleation_fraction
    twin_nucleation_fraction = 0.005    # fraction per variant at which the barrier is gone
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
    knots = '0.0 0.0  10.0 1.0  20.0 0.0'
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
    values     = [0.02]                  # mm on the 2 mm length at lambda = 1. THE load.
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
[]

[Executioner]
  type               = cp_quasi_static
  n_steps            = 40                # strain increment 5e-4 per step
  t_end              = 20.0              # s; constitutive dt = t_end / n_steps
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
