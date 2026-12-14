# Case B7c (docs/17 section 8, case B7): three grains, each with a twin lamella on its own
# {10-12} plane, slip in the lattice of each grain and of its twin, and damage with weak
# twin and grain boundaries. The plate of case B7b (B7b_mg_twin_lamella_slip_damage.i)
# three times on top of each other, each third with another lattice (PINNACLE Phase 62,
# ADR 0080: transformation_strain orientation_field = true; crystal_slip follows it).
# Check of consistency (accuracy tier 2), no comparison with a measurement and none with
# the figures of (hu 2026 microcrack): the grains are layers through the plate, the
# lamellae are seeded, and the values below are those of B7b.
#
# PHYSICAL PROBLEM. A 40 x 180 um plate (plane strain) of magnesium in three grains of
#   40 x 60 um. Bunge angles and the twin plane of variant 1 (data file B7c_grains.csv):
#     grain 0, y <  60 um: 180 90  90, c axis along y;          twin-plane normal at  46.8 deg
#     grain 1, 60 to 120:  172 90 270, c axis 8 deg from y;     twin-plane normal at 125.2 deg
#     grain 2, y > 120 um: 188 90  90, c axis 8 deg from y;     twin-plane normal at  54.8 deg
#   (angles to the x axis; grain 1 is grain 2 turned by a half turn about y, so its
#   lamella is inclined the other way). Each grain holds a lamella of its twin, 8 um
#   thick, through its middle, from one free side face to the other. The plate is pulled
#   along y. The twin order parameter eta evolves by Allen-Cahn kinetics, the displacement
#   is in equilibrium, slip acts on the basal, prismatic and pyramidal <c+a> systems of
#   the parent lattice of each element and of its twin, and the damage d grows from the
#   elastic energy with a fracture energy reduced on the twin boundaries (where eta
#   passes 1/2) and on the two grain boundaries.
#
# WHAT DIFFERS FROM B7b. The lattice of an element comes from [OrientationField]; the
#   initial condition is the function `lamellae` (three lamellae); the fracture energy is
#   also reduced on the grain boundaries (function `grain_boundaries`); the load starts
#   at 1.893 um (0.705 um for the lamella of grain 0 as in B7b, 0.594 um for each of the
#   others: transformation strain along y times the area fraction of the lamella times
#   60 um) and grows by 3 um/s, the strain rate of B7b.
#
# Values and provenance (PROJECT_GUIDELINES section 4): elasticity, twin and fracture as
# case B7a, slip as case B7b (see those decks for every value).
#   young, poisson                     derived         from C11, C12 of (hu 2026 microcrack) Table 1
#   slip resistances, hardening        reported_table  (yaghoobi 2022 detwinning) Table 3 (Mg-4Al);
#                                                      their use here and the rate law are assumed
#   c/a = 1.624                        assumed         pure Mg
#   barrier, gradient, mobility        assumed         boundary width 8 um for the 1 um mesh
#   Gc = 67 MPa um, l0 = 2 um          assumed         as B7a
#   Gc on twin boundaries: 0.25        assumed         the grain-boundary value, as case B7a
#   Gc on grain boundaries: 0.25       reported_table  (hu 2026 microcrack) Table 1, high-angle
#                                                      grain boundaries; the band of width l0
#                                                      is assumed (after docs/26 it acts as
#                                                      0.48 of the bulk value)
#   lattices of the grains             assumed         chosen so that each lamella ends on
#                                                      the free side faces of its grain
# UNITS: um, MPa, s. Run: scripts/twin_polycrystal_check.py. Record: docs/28.

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/B7c_mg_three_grains_twin_slip_damage
[]

[Problem]
  type          = composed
  dimension     = 2
  finite_strain = false
[]

[Mesh]
  type      = quad_mesh
  domain    = '0 0 40 180'      # um: three grains of 40 x 60 um on top of each other
  divisions = '40 180'          # h = 1 um, 7,200 elements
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
  [./lamellae]
    # One lamella per grain, 8 um thick (boundary width 8 um), through the middle of the
    # grain, on the twin plane of that grain (normals: see the header). The profile is
    # that of the initial condition tanh_interface with thickness.
    kind       = parsed
    expression = "0.5*(tanh(0.25*((x-20)*0.683986+(y-30)*0.729495+4))-tanh(0.25*((x-20)*0.683986+(y-30)*0.729495-4)))+0.5*(tanh(0.25*(-(x-20)*0.575804+(y-90)*0.817588+4))-tanh(0.25*(-(x-20)*0.575804+(y-90)*0.817588-4)))+0.5*(tanh(0.25*((x-20)*0.575804+(y-150)*0.817588+4))-tanh(0.25*((x-20)*0.575804+(y-150)*0.817588-4)))"
  []
  [./grain_boundaries]
    # Fracture energy of the two grain boundaries: 0.25 of the bulk value [reported_table,
    # (hu 2026 microcrack) Table 1] in a smooth band of the width of the damage length
    # [assumed].
    kind            = interface_band
    planes          = '20 60 0 0 1 0  20 120 0 0 1 0'
    value_bulk      = 1.0
    value_interface = 0.25
    width           = 2.0
    profile         = smooth
  []
  [./elongation]
    kind       = parsed
    expression = 1.893+3.0*t     # um: the elongation the three stress-free lamellae give, then 3 um/s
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
    orientation_field = true      # the lattice of each element: [OrientationField]
  []
  [./frac]
    kind                  = pfd_fracture
    Gc                    = 67.0      # MPa um (= J/m^2) [assumed]: AT2 strength about 415 MPa
    length_scale          = 2.0       # um [assumed]: l0 = 2 elements
    Gc_interface_variable = eta       # the fracture energy is lower where eta is between 0 and 1,
    Gc_interface_value    = 0.25      # down to 0.25 Gc in the middle of the boundary [reported_table for
    Gc_scale_function     = grain_boundaries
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
  [./lamellae]
    variable = eta
    kind     = from_function
    function = lamellae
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

[OrientationField]
  # One point in the middle of each grain; an element takes the lattice of the nearest.
  [./source]
    type          = point_file
    path          = B7c_grains.csv
    interpolation = nearest
    fallback      = nearest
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
