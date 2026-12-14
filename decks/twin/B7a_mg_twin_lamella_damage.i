# Case B7a (docs/17 section 8, first step toward B7): a {10-12} twin lamella in a magnesium
# crystal thickens under c-axis tension while a damage field evolves. Displacement, twin
# order parameter and damage are solved in one Newton iteration per step (PINNACLE Phase 55,
# ADR 0073). Accuracy tier 2 (a consistency check), not a comparison with a measurement:
# no slip, isotropic stiffness, assumed fracture parameters. Derived from the PINNACLE
# example examples/fem/phase_field/twinning/twin_boundary_damage_2d.i with the elastic
# constants of (hu 2026 microcrack) and the boundary multiplier 0.25 of case B1.
#
# PHYSICAL PROBLEM. A 40 x 60 um plate (plane strain), c axis along y. A twin lamella 8 um
#   thick crosses the plate through its center at 43 degrees to x. The bottom face is
#   fixed, the top face is pulled along y and may slide along x, the sides are free. The
#   lamella thickens; when it reaches the fixed bottom face the twin shear cannot be
#   accommodated there and the damage field runs to 1: the model's version of a crack
#   opening where a twin is blocked by a boundary.
#
# WHY (what this deck exercises, Phase 55).
#   * `stress_divergence` with `damage_variable`: stress (1 - d)^2 C : (eps - eps*); the
#     kernel reports the undegraded elastic energy to the material `hist`.
#   * `pfd_evolution` as a row of `pf_fem_transient` (AT2, history field).
#   * `ac_transformation_driving` degraded by the same (1 - d)^2.
#   * `pfd_fracture` with `Gc_interface_variable`: lower fracture energy on the twin boundary.
#
# BLOCK STORY.
#   [Variables]   u (2 components), eta, d: linear FE.
#   [Functions]   elongation: displacement of the top face in time (LOADING STORY).
#   [Materials]   well, twin (as in case A4); frac (fracture energy, length, reduction on the
#                 twin boundary); hist (history field of the damage row).
#   [Kernels]     u: stress_divergence. eta: time_derivative, ac_bulk, ac_interface,
#                 ac_transformation_driving. d: time_derivative (viscosity), pfd_evolution.
#   [ICs]         the lamella; u and d start at 0.
#   [BCs]         bottom fixed; top: u_y prescribed, u_x free; no condition on eta or d.
#   [Executioner] pf_fem_transient, backward Euler, 24 steps of 0.05 s, initial state in
#                 mechanical balance with the seeded twin.
#
# LOADING STORY (stated once: the Dirichlet BC on ymax scaled by `elongation`).
#   u_y(top) = 0.705 um + 1.0 um/s * t. The 0.705 um is the length change the seeded twin
#   produces without stress, so the run starts nearly stress-free. The stress rises because
#   the top face moves faster than the twin can thicken.
#
# VALUES AND PROVENANCE (units um, MPa, s).
#   E = 48,490 MPa, nu = 0.2897 [derived from C11, C12 of (hu 2026 microcrack) Table 1].
#   Barrier W = 8.85 MPa [reported_table, same table]. Gradient coefficient 70.8 MPa um^2
#   [assumed]: boundary half-width 2 um, two elements. Mobility 0.03 /(MPa s) [assumed]:
#   the table value 0.56 lets the twin follow the load without stress; it is lowered so that
#   stress builds within the run. Gc = 67 J/m^2, l0 = 2 um, viscosity 0.5 MPa s [assumed]:
#   chosen for a strength of about 415 MPa in the crystal, not a property of magnesium.
#   Multiplier 0.25 on the boundary: (hu 2026 microcrack) Table 1 gives it for high-angle
#   grain boundaries [reported_table]; its use on a twin boundary is [assumed].
#
# LIMITS. Small strain, isotropic elasticity, no slip. The whole elastic energy drives the
#   damage (no tension-compression split). On this mesh the inclined boundary carries a
#   spurious elastic energy, so part of the damage on it is a mesh effect (docs/21 section 4).
#
[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/B7a_mg_twin_lamella_damage
[]

[Problem]
  type          = composed
  dimension     = 2
  finite_strain = false
[]

[Mesh]
  type      = quad_mesh
  domain    = '0 0 40 60'       # um
  divisions = '40 60'           # h = 1 um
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
  [./elongation]
    kind       = parsed
    expression = 0.705+1.0*t   # um; 0.705 um is the stress-free length change of the seeded twin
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
    components = [1]                  # u_y only: the top may slide along x
    values     = [1.0]                # um, times elongation(t). THE load.
    function   = elongation
  []
[]

[Executioner]
  type                      = pf_fem_transient
  scheme                    = bdf1
  n_steps                   = 24
  dt                        = 0.05    # s
  equilibrate_initial_state = true
  snapshots_every           = 2       # field series (fields_step*.vtk): images at initiation and end, animation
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
