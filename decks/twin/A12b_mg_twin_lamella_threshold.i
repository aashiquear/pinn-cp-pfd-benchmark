# Case A12b (docs/17 item 27): the seeded twin lamella of case A4 with a threshold of
# boundary motion, for the comparison of class P with class V on one crystal and load.
#
# The deck is decks/twin/A4_mg_twin_lamella_thickening.i with one kernel more:
# ac_dissipation_threshold (PINNACLE Phase 65, ADR 0083) on the row of the twin order
# parameter. Its threshold is the resistance to twin growth of the class V law of case A12
# as a driving force:
#     f_c = tau_growth * gamma_tw = 16 MPa * 0.1289 = 2.063 MPa,
# with 16 MPa `reported_table` (yaghoobi 2022 detwinning) Table 3 (twin growth and
# detwinning, calibrated in the source for Mg-4Al) and the twin shear `derived` from
# c/a = 1.624. All other values and their provenance: see the A4 deck.
#
# Expected outcome (tier 2, own comparison): the stress along c while the twin thickens is
# about tau_growth / m = 16 / 0.499 = 32 MPa plus the viscous part of the boundary motion
# (2 to 6 MPa in case A4), against 35.0 to 36.2 MPa of class V in case A12 and 2.4 to
# 5.7 MPa of the same plate without the threshold.
#
# UNITS: um, MPa, s. Run: scripts/twin_a12b_check.py.

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A12b_mg_twin_lamella_threshold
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
[]

[Functions]
  [./elongation]
    # um: 0.90 at t = 0, + 0.50 linearly until t = 3 s, then constant.
    # 0.5 (a + 1 - |a - 1|) is min(a, 1) written without a comma.
    kind       = parsed
    expression = 0.90+0.25*(t/3.0+1.0-fabs(t/3.0-1.0))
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
[]

[Kernels]
  [./sd]
    type               = stress_divergence
    variable           = u
    young              = 48490.0      # MPa [derived]
    poisson            = 0.2897
    dim                = 2
    planar_formulation = plane_strain
    eigenstrain        = twin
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
    mobility             = 0.56       # 1/(MPa s)
    gradient_coefficient = 39.8
    spatial_dim          = 2
  []
  [./interface]
    type                 = ac_interface
    variable             = eta
    mobility             = 0.56
    gradient_coefficient = 39.8       # MPa um^2: half-width sqrt(39.8 / 17.7) = 1.5 um
    spatial_dim          = 2
  []
  [./drive]
    type        = ac_transformation_driving
    variable    = eta
    eigenstrain = twin
    mobility    = 0.56
  []
  [./resistance]
    type       = ac_dissipation_threshold
    variable   = eta
    threshold  = 2.063        # MPa: 16 MPa [reported_table] x twin shear 0.1289 [derived]
    rate_scale = 1.0e-3       # 1/s [assumed]: times the 4 s of the run 0.004
    mobility   = 0.56
  []
[]

[ICs]
  [./lamella]
    variable  = eta
    kind      = tanh_interface
    normal    = '0.683986 0.729495'   # twin-plane normal of variant 1 in the sample frame
    point     = '20 30'               # um, a point of the mid-plane
    thickness = 12.0                  # um
    width     = 6.0                   # um: 4 x the half-width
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
  n_steps                   = 80
  dt                        = 0.05    # s
  equilibrate_initial_state = true
  newton_tol                = 1.0e-7  # MPa um
  newton_rtol               = 1.0e-9
  line_search               = backtracking   # the smoothed sign is steep at rest
  max_newton_iter           = 40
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
  fields  = 'eta u'
[]
