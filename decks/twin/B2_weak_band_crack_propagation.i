# CASE B2, SECOND PART (docs/17 section 8): a crack that runs along a weak band.
#
# docs/26 measured the apparent fracture energy of a weak band for a crack at rest, in one
# dimension: the band of the plates B1 and B7 (smooth profile, width l0 = 5 um, multiplier
# 0.25 at its center) gives 0.48 of the bulk value. Here the crack runs. The upper half of
# a strip of 300 x 100 um with a pre-crack of 75 um on its middle line is pulled at its
# upper edge (plane strain, no lateral displacement of that edge) until the crack grows
# along the line. The elastic energy released per unit of crack advance is that of the
# strip far ahead of the tip, G = sigma_far * Delta (Delta: displacement of the upper
# edge), so the load at which the crack runs measures the fracture energy that the crack
# finds on its path.
#
# The damage and the displacement are solved in one block (pf_fem_transient): the
# stiffness is degraded by the damage (stress_divergence damage_variable), which the
# staggered route with this elastic kernel does not do. Elastic constants: isotropic,
# E = 48,490 MPa, nu = 0.2897 as in case B7a [derived there from C11, C12 of
# (hu 2026 microcrack) Table 1]; Gc = 1.2 MPa um and l0 = 5 um as in case B1 [assumed
# there]; viscosity of the damage 0.001 MPa s [assumed; a run with 0.00025 MPa s gives
# the rate dependence].
#
# scripts/twin_b2_propagation_check.py runs copies of this deck with and without the band
# (value_interface = 1.0) on four element sizes at the crack (2.5, 1.25, 0.83, 0.42 um)
# and with a quarter of the viscosity, and evaluates them (docs/31). This file is the
# case "band_0.83".

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/B2_weak_band_crack_propagation
[]
[Problem]
  type          = composed
  dimension     = 2
  finite_strain = false
[]
[Mesh]
  type           = quad_mesh
  domain         = '0.0 0.0 300.0 50.0'     # um: the upper half of a strip of 300 x 100 um
  divisions      = '120 20'                  # 2.5 um
  node_set_boxes = 'precrack -1.0 -0.1 75.0 0.1'   # the pre-crack: the middle line up to x = 75 um
  refine_boxes   = '-1 -1 301 10.1'          # 1:3 along the crack path: 0.83 um for y < 10 um
[]
[Variables]
  [./u]
    family     = fem
    components = 2
    order      = 1
  []
  [./d]
    family     = fem
    components = 1
    order      = 1
  []
[]

[Functions]
  [./band]
    kind            = interface_band
    value_bulk      = 1.0
    value_interface = 0.25                    # multiplier of Gc at the center of the band (1.0: no band)
    width           = 5.0                     # um, = l0: the band of the plates B1 and B7
    profile         = smooth
    planes          = '0 0 0 0 1 0'           # the middle line y = 0
  []
  [./elongation]
    kind       = parsed
    expression = 0.023+0.012121212121212121*t   # um: displacement of the upper edge
  []
[]

[Materials]
  [./frac]
    kind              = pfd_fracture
    Gc                = 1.2                   # MPa um
    length_scale      = 5.0                   # um
    Gc_scale_function = band
  []
  [./hist]
    kind = pfd_driving_force
  []
[]
[Kernels]
  [./dd_dt]
    type        = time_derivative
    variable    = d
    coefficient = 0.001                       # MPa s: viscosity of the damage
  []
  [./pfd]
    type          = pfd_evolution
    variable      = d
    dim           = 2
    fracture      = frac
    driving_force = hist
  []
  [./sd]
    type                 = stress_divergence
    variable             = u
    young                = 48490.0
    poisson              = 0.2897
    dim                  = 2
    planar_formulation   = plane_strain
    damage_variable      = d
    damage_driving_force = hist
  []
[]
[BCs]
  [./symmetry]
    variable   = u
    kind       = dirichlet
    node_set   = ymin
    components = [1]
    values     = [0.0]
  []
  [./grip_x]
    variable   = u
    kind       = dirichlet
    node_set   = ymax
    components = [0]
    values     = [0.0]
  []
  [./grip_y]
    variable   = u
    kind       = dirichlet
    node_set   = ymax
    components = [1]
    values     = [1.0]
    function   = elongation
  []
  [./far_end]
    variable   = u
    kind       = dirichlet
    node_set   = xmax
    components = [0]
    values     = [0.0]
  []
  [./crack]
    variable   = d
    kind       = dirichlet
    node_set   = precrack
    components = [0]
    values     = [1.0]
  []
[]
[Executioner]
  type                      = pf_fem_transient
  scheme                    = bdf1
  n_steps                   = 33
  dt                        = 0.02
  equilibrate_initial_state = true
  snapshots_every           = 1
  newton_tol                = 1.0e-7
  newton_rtol               = 1.0e-9
[]
[Output]
  formats = 'vtk csv json'
  fields  = 'u d'
[]
