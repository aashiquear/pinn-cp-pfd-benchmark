# Case A4 (docs/17 section 7), reduced to its first step: a seeded {10-12} twin lamella in a
# magnesium crystal thickens under c-axis tension. Check against the lever rule (accuracy
# tier 2), not against a measurement: no slip, no nucleation, isotropic stiffness. Derived
# from the PINNACLE example examples/fem/phase_field/twinning/twin_lamella_thickening_2d.i
# (Phase 52, ADR 0071) with the elastic constants of (hu 2026 microcrack).
#
# PHYSICAL PROBLEM. A 40 x 60 um plate (plane strain) of an hcp crystal with the c axis along
#   y. A twin lamella of the extension twin {10-12}<-1011>, 12 um thick, crosses the plate
#   through its centre and ends on the two free side faces; its plane makes 43 degrees with
#   the x axis. The plate is pulled along y, the c axis: the direction in which this twin
#   lengthens the crystal. The twin order parameter eta (1 in the twin) evolves by
#   Allen-Cahn kinetics with the elastic driving force, the displacement is in equilibrium at
#   every instant, and the lamella thickens to accommodate the applied elongation.
#
# WHY (what this deck exercises, Phase 52).
#   * material `transformation_strain` with the twin_* keys: the transformation strain
#     gamma_tw sym(m n) is computed from the crystal (c/a, family, variant) and the parent
#     orientation; nothing is typed in by hand. gamma_tw = 0.1289 for c/a = 1.624.
#   * `stress_divergence` with `eigenstrain` and `ac_transformation_driving`, solved together
#     by `pf_fem_transient`.
#   * `tanh_interface` with `normal`, `point` and `thickness`: a lamella on an inclined plane.
#   * `equilibrate_initial_state`, and a Dirichlet value that follows a [Functions] entry.
#
# BLOCK STORY.
#   [Variables]   u (2 components) and eta, linear FE.
#   [Functions]   elongation: the displacement of the top face in time (see LOADING STORY).
#   [Materials]   well (double well), twin (transformation strain of variant 1).
#   [Kernels]     stress_divergence(eigenstrain = twin) on u; time_derivative, ac_bulk,
#                 ac_interface, ac_transformation_driving on eta.
#   [ICs]         the lamella; its normal (0.684, 0.729) is the twin-plane normal of variant 1
#                 for the parent orientation below (PINNACLE logs it for the same lamella in
#                 an [OrientationField], see twin_lamella_plate_2d.i).
#   [BCs]         bottom face fixed; top face: u_y prescribed, u_x free, so the upper part can
#                 slide sideways as the twin shears; side faces free.
#   [Executioner] pf_fem_transient, backward Euler, 80 steps of 0.05 s.
#
# LOADING STORY (stated once: the Dirichlet BC on ymax, scaled by the function
#   `elongation`). Displacement control in real time. A stress-free lamella of volume
#   fraction f lengthens the plate by 0.0643 f (0.0643 = gamma_tw m_y n_y, the y-y component
#   of the transformation strain), so the top starts at 0.90 um, the elongation that
#   accommodates the seeded lamella (f = 0.233), rises by 0.50 um in 3 s (0.83 % strain) and
#   is then held for 1 s. Starting at 0 instead would compress the seeded twin and make it
#   shrink: detwinning, which the model also describes.
#
# UNITS: um, MPa, s (energy density MPa, gradient coefficient MPa um^2, mobility 1/(MPa s)).
#
# PROVENANCE of the values (tags of PROJECT_GUIDELINES).
#   C11 = 63.5 GPa, C12 = 25.9 GPa [reported_table], (hu 2026 microcrack) Table 1, used as an
#     isotropic solid as in that paper: E = 48,490 MPa, nu = 0.2897 [derived].
#   Barrier W = 8.85 MJ/m^3 and mobility 0.56 /(MPa s) [reported_table], same table. The
#     double well of that paper may be normalized differently from 16 b eta^2 (1 - eta)^2;
#     the value is used as an order of magnitude [assumed].
#   Gradient coefficient 39.8 MPa um^2 [assumed]: half-width sqrt(kappa / (2 W)) = 1.5 um, so
#     that 1 um elements resolve the boundary. The boundary energy sqrt(2 kappa W) / 6 is then
#     4.4 J/m^2, far above a coherent twin boundary of Mg: a numerical boundary, as in any
#     phase-field run at this scale.
#   c/a = 1.624 [assumed] (pure Mg); plate, lamella and load [assumed].
#
# EXPECTED RESULT. The twin fraction (mean of eta) approaches the lever rule
#   elongation / (H 0.0643) = 0.363 from below; measured values in
#   docs/20_twin_phase_field_check.md.
#   The residual tolerance is set in MPa um: the default absolute tolerance of 1e-10 is below
#   round-off for a stiffness of 48,000 MPa.

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A4_mg_twin_lamella_thickening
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
