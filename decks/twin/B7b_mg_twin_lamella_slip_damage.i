# Case B7b (docs/17 section 8, case B7): the plate of case B7a with crystallographic slip.
# A {10-12} twin lamella in a magnesium crystal thickens under c-axis tension; the crystal
# slips on the basal, prismatic and pyramidal <c+a> systems of the parent and of the twin
# lattice; a damage field evolves. Displacement, twin order parameter and damage are solved
# in one Newton iteration per step, the plastic strain at the quadrature points inside it
# (PINNACLE Phase 59, ADR 0077). Accuracy tier 2 (a consistency check against case B7a and
# against the limits of the model), not a comparison with a measurement.
#
# PHYSICAL PROBLEM. As case B7a: a 40 x 60 um plate (plane strain), c axis along y, a twin
#   lamella 8 um thick through the center at 43 degrees to x; bottom face fixed, top face
#   pulled along y and free to slide along x, sides free. In case B7a the plate breaks where
#   the thickening lamella reaches the fixed bottom face. Here the crystal can slip, so a
#   part of the misfit at the blocked twin is taken by plastic strain.
#
# WHY (what this deck exercises, Phase 59).
#   * material `crystal_slip`: slip systems of the parent with weight 1 - h(eta) and of the
#     twin lattice with weight h(eta); power-law rate; saturation hardening.
#   * `stress_divergence plasticity`: stress (1 - d)^2 C : (eps - eps* - eps_p).
#   * `ac_transformation_driving` and `pfd_evolution` read the stress that slip leaves.
#   * `pf_fem_transient line_search = backtracking`.
#
# BLOCK STORY. As case B7a, plus the material `slip` and the key `plasticity` of the
#   mechanics kernel. [Executioner]: 24 steps of 0.05 s; the initial balance is elastic
#   (no time passes, so nothing slips in it).
#
# LOADING STORY (stated once: the Dirichlet BC on ymax scaled by `elongation`).
#   u_y(top) = 0.705 um + 1.0 um/s * t, a nominal strain rate of 0.0167 /s after the
#   stress-free elongation of the seeded twin. Time is real: the slip rate and the twin
#   mobility are rates per second.
#
# VALUES AND PROVENANCE (units um, MPa, s).
#   Elasticity, twin, fracture: as case B7a (see that deck).
#   Slip resistances, hardening moduli, saturation values and hardening exponents of basal,
#   prismatic and pyramidal <c+a> slip: (yaghoobi 2022 detwinning) Table 3, calibrated there
#   for extruded Mg-4Al with a finite-strain crystal-plasticity code [reported_table];
#   latent ratio 1 [reported_text]. Their use in this small-strain model with a resolved
#   twin is [assumed]. Reference slip rate 1e-3 /s and rate exponent 20 [assumed].
#
# LIMITS. Small strain; isotropic elasticity; one orientation. Plane strain holds the
#   out-of-plane strain at zero. The whole elastic energy drives the damage. The slip
#   resistances are advanced after each accepted step. The diffuse boundary slips on both
#   lattices in proportion to h(eta) (a mixture rule of the implementation).
#
[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/B7b_mg_twin_lamella_slip_damage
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
  [./slip]
    kind               = crystal_slip
    twin               = twin         # crystal, c/a and orientation of `twin`; the twin slips on the
                                      # parent's systems turned by the half turn about the twin plane
    slip_families      = 'basal prismatic pyramidal_ca'
    tau_c0             = '5 45 70'           # MPa   [reported_table] (yaghoobi 2022 detwinning) Table 3
    hardening_modulus  = '7000 12000 10000'  # MPa   [reported_table] same table
    tau_sat            = '20 97 150'         # MPa   [reported_table] same table
    hardening_exponent = '1 1 2'             #       [reported_table] same table
    latent_ratio       = 1.0                 #       [reported_text] same source, all modes
    gamma0             = 1.0e-3              # 1/s   [assumed]
    rate_exponent      = 20                  #       [assumed]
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
    plasticity         = slip         # plastic strain by slip in parent and twin
    damage_variable      = d          # stress = (1 - d)^2 C : (strain - twin strain - plastic strain)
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
  equilibrate_initial_state = true    # an elastic balance: no time passes, no slip
  line_search               = backtracking   # slip with exponent 20 is strongly nonlinear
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
  fields  = 'eta u d accumulated_slip plastic_work equivalent_plastic_strain'
[]
