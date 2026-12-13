# Case A4 (docs/17 section 7), second step: a {10-12} twin nucleates at a boundary band of a
# magnesium-like plate when the driving force passes a threshold, then thickens. Check of the
# event against the declared threshold and of the fraction against the lever rule (accuracy
# tier 2); NOT a comparison with a measured twinning stress: the threshold is set by the
# mesh (see VALUES). Derived from the PINNACLE example
# examples/fem/phase_field/twinning/twin_nucleation_at_boundary_2d.i (Phase 54, ADR 0072) with
# the elastic constants of (hu 2026 microcrack).
#
# PHYSICAL PROBLEM. A 40 x 60 um plate (plane strain) of an hcp crystal with the c axis along
#   y, without a twin, pulled along y at a constant rate. The resolved shear stress on the
#   extension twin system {10-12}<-1011> rises with the load. Along the line y = 30 um (a
#   band that stands for a grain boundary) twin nuclei form at random with a rate that rises
#   steeply with the driving force G = sigma : eps0. A nucleus is a plate on the twin plane;
#   it is held briefly and then left to the kinetics. The stress drops when it forms, and
#   the twin thickens with the applied elongation.
#
# WHY (what this deck exercises, Phase 54).
#   * `nucleation_inserter` with `driving_kernel`, `driving_threshold`, `driving_exponent`:
#     the event rate follows a field of the solve, here the driving force that
#     `ac_transformation_driving` reports;
#   * `rate_function`: nucleation restricted in space by a [Functions] entry (an
#     `interface_band`);
#   * `nucleus_normal`: a plate-shaped nucleus. A round nucleus of a phase with a 13 % shear
#     is blocked elastically by the crystal around it and does not transform;
#   * `nucleation_penalty` with `events_only`: no nucleus before the first event.
#
# BLOCK STORY.
#   [Variables]   u (2 components) and eta, linear FE.
#   [Functions]   boundary (where nuclei may form), elongation (the load in time).
#   [Materials]   well (double well), twin (transformation strain of variant 1).
#   [Kernels]     stress_divergence(eigenstrain = twin) on u; time_derivative, ac_bulk,
#                 ac_interface, ac_transformation_driving, nucleation_penalty on eta.
#   [ICs]         none: eta = 0, the plate is all parent.
#   [BCs]         bottom fixed; top: u_y prescribed, u_x free; sides free.
#   [Utilities]   inserter: the stochastic nucleation events.
#   [Executioner] pf_fem_transient, backward Euler, 60 steps of 0.05 s. The steps around the
#                 event are cut (Newton does not take a whole nucleus in one long step), so
#                 the run ends at t = 2.2 s.
#
# LOADING STORY (stated once: the Dirichlet BC on ymax, scaled by `elongation`).
#   Displacement control in real time, 0.5 um/s from zero. Before nucleation the plate is
#   elastic: sigma_yy = E/(1 - nu^2) U/H, G = 0.0643 sigma_yy = 28.4 MPa per second.
#
# UNITS: um, MPa, s.
#
# VALUES AND PROVENANCE (tags of PROJECT_GUIDELINES).
#   Elastic constants, barrier, mobility, gradient coefficient, c/a: as in
#     A4_mg_twin_lamella_thickening.i ([reported_table] / [derived] / [assumed] there).
#   Nucleation: rate density 0.005 /(um^2 s), threshold G0 = 40 MPa, exponent 20, plate
#     nucleus 12 um thick, hold time 0.3 s: all [assumed]. The threshold is NOT a twinning
#     stress of magnesium (G0 = 40 MPa is a resolved shear stress of 310 MPa). A nucleus has
#     to be two boundary widths thick (12 um) and then lengthens the plate by 1.06 um; the
#     threshold is set where the load is close to that elongation (reached at 0.70 um),
#     because an event long before it ends in a half-transformed state (docs/20, section 4).
#
# EXPECTED RESULT. No event below the threshold; one event on the band at a driving force
#   a little above it; a lamella on the twin plane whose fraction is on the lever rule.
#   Measured values in docs/20_twin_phase_field_check.md.

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A4_mg_twin_nucleation_at_boundary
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
  [./boundary]
    # Where nuclei may form: 1 in a band 3 um wide along the line y = 30 um (it stands for a
    # grain boundary), 0 elsewhere. Used as the multiplier of the nucleation rate.
    kind            = interface_band
    planes          = '20 30 0 0 1 0'   # point (x y z) and normal (x y z) of the plane
    value_bulk      = 0.0
    value_interface = 1.0
    width           = 3.0               # um
    profile         = sharp
  []
  [./elongation]
    # um: the top face moves at 0.5 um/s from zero (0.83 % strain per second).
    kind       = parsed
    expression = 0.5*t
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
  [./nucleus]
    # Drives eta to 1 inside the nuclei the inserter has placed and that are still held;
    # zero everywhere until the first event (events_only: the deck has no nucleus of its own).
    type        = nucleation_penalty
    variable    = eta
    penalty     = 40.0          # MPa
    target      = 1.0
    mobility    = 0.56          # 1/(MPa s), the mobility of the other eta kernels
    events_only = true
  []
  [./drive]
    type        = ac_transformation_driving
    variable    = eta
    eigenstrain = twin
    mobility    = 0.56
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

[Utilities]
  [./inserter]
    # Poisson events per element and step with the rate
    #   rate_density * boundary(x) * (max(G, 0) / driving_threshold)^driving_exponent,
    # G = sigma : eps0 from the kernel `drive` (resolved shear stress times twin shear, MPa).
    kind              = nucleation_inserter
    rate_density      = 0.005                 # 1/(um^2 s) at G = driving_threshold
    radius            = 6.0                   # um: half-thickness of the plate nucleus
    mask_width        = 1.5                   # um: the boundary half-width
    nucleus_normal    = '0.683986 0.729495'   # twin-plane normal: the nucleus is a plate
    hold_time         = 0.3                   # s the penalty holds a nucleus
    rate_function     = boundary
    driving_kernel    = drive
    driving_threshold = 40.0                  # MPa = twin shear x 310 MPa resolved shear
    driving_exponent  = 20.0                  # sharp: almost no events below the threshold
  []
[]

[Executioner]
  type                      = pf_fem_transient
  scheme                    = bdf1
  n_steps                   = 60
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
