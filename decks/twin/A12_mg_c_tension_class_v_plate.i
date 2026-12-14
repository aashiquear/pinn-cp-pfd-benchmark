# Case A12 (docs/17 section 7), cost run: the class V law of
# decks/twin/A12_mg_c_tension_class_v.i on the mesh of the phase-field plate of case A4:
# 60 x 40 x 1 linear elements of 1 um (2,400 elements), c axis and load along x, no strain
# along z. The fields are uniform, so the stress and the twin fraction are those of the
# two-element bar; the run measures what the constitutive law costs on the number of
# elements the twin phase field was solved on.
# Values and provenance: as decks/twin/A12_mg_c_tension_class_v.i.
# UNITS: mm, MPa, s. Run: scripts/twin_a12_check.py.

[Global]
  backend    = torch          # reverse-mode autograd for implicit_tangent = consistent
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A12_mg_c_tension_class_v_plate
[]

[Mesh]
  type      = box_mesh
  domain    = '0 0 0 0.06 0.04 0.001'   # mm: the 60 x 40 um plate of case A4, load along x
  divisions = '60 40 1'               # 2,400 elements of 1 um, as the plate of case A4
[]

[Variables]
  [./u]
    family     = fem
    components = 3
    order      = 1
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
    values     = [0.00108]            # mm: 1.8 % of the 0.06 mm plate, times load_program(t). THE load.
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
