# Twin studies, Part VI, case A4c: a Mg crystal compressed normal to its c axis; one twin
# grows out of a small nucleus, crosses the crystal and thickens.
#
# PHYSICAL PROBLEM
#   Source: (liu 2018 integrated), Int. J. Plast. 106 (2018) 203-227, single-crystal
#   example: a cube of 50 um of pure Mg (periodic, 50^3 elements, finite strain),
#   compressed along x at 1e-3 1/s with the c axis normal to the load; a nucleus of
#   2 x 2 x 2 elements is inserted when the resolved shear stress on the twin system
#   reaches 17 MPa. The applied stress rises to a peak, the twin runs across the
#   cube, the stress drops and stays low while the twin thickens, until the crystal
#   is twinned at about 6.5 % strain.
#   Here: a plate of 60 x 40 um in plane strain (small strain), c axis along y,
#   compression along x, one {10-12} variant with plane and shear in the model plane;
#   a nucleus of 2 x 2 um in the center is set to eta = 1 when the applied stress is
#   34 MPa (t = 0.72 s) and held. The plate is longer than high so that the band, which
#   crosses the height at 43 degrees, ends on the free edges and stays clear of the
#   loaded faces while it thickens (on a square plate it runs from corner to corner and
#   the loaded faces stop it: first run, docs/40).
#
# WHY THIS CASE
#   A comparison with a published phase-field simulation of one twin (accuracy tier 3,
#   with the differences below): the stress at which the twin leaves the nucleus,
#   the level of the stress while the twin thickens (it is set by the mobility of the
#   boundary and by the strain rate), and the twin fraction against strain (set by
#   the twin shear). Slip plays no part: the resolved stress on the basal plane is
#   zero in this orientation, and the applied stress stays below the other modes.
#
# VALUES AND PROVENANCE (MPa, um, s)
#   [reported_table] Tables 1 and 2 of the source: C11 59.3, C33 61.5, C44 16.4, C12
#     25.7, C13 21.4 GPa; twin shear 0.129; Delta_f 17.7 MPa; l0 1 um; gradient
#     coefficients 20, 20, 1 times Delta_f l0^2 (1 across the twin plane); "M/Delta_f"
#     5 1/s; strain rate 1e-3 1/s; nucleus of 2 um.
#   [derived] isotropic constants from the five above: E 43,000, nu 0.296.
#   [derived] boundary across the twin plane in the source's model (double-obstacle
#     potential, energy kappa |grad phi|^2 + Delta_f phi (1 - phi)): energy
#     (pi/4) sqrt(kappa Delta_f) = 13.9 J/m^2, width pi sqrt(kappa/Delta_f) = 3.14 um;
#     speed per unit of driving force 2 kappa M / energy = 0.718 um/(s MPa) with
#     M = 5/Delta_f = 0.282 1/(MPa s). The double well of this deck is given the same
#     three numbers: half-width 0.785 um (four half-widths = 3.14 um), W = 3 x 13.9 /
#     0.785 = 53.1 MPa (barrier_height = W/16), gradient coefficient across the plane
#     2 W 0.785^2 = 65.4 MPa um^2, along it 20 times that, mobility 0.718/(6 x 0.785) =
#     0.1525 1/(MPa s).
#   [derived] time of the nucleus: applied stress 34 MPa [reported_text] over the
#     plane-strain modulus E/(1 - nu^2) = 47,130 MPa is a strain of 0.0721 %, t = 0.72 s.
#   [assumed] the nucleus is held for the rest of the run (the source does not say what
#     value it sets, for how long, or what keeps its nucleus from shrinking).
#
# DIFFERENCES FROM THE SOURCE
#   - plane strain and small strain; the source is three-dimensional with finite strain;
#   - no periodicity: the band ends at the free edges of the plate; the nucleus is
#     0.17 % of the plate (0.0064 % of the cube in the source);
#   - a double well with the same energy, width and speed of the flat boundary; the
#     profile differs from that of the double-obstacle potential;
#   - isotropic elasticity; no slip (the source carries a dislocation-density slip law);
#   - the factor between Eq. (8) and Eq. (10) of the source and the unit of "M/Delta_f"
#     are not unique (docs/40); the mobility is known to a factor of about two.
#
# TARGETS (digitized or read from the text of the source,
#   data/extracted/mg_twin_liu2018_tables.csv)
#   applied stress 46 MPa at the peak and 1.8 to 4.2 MPa while the twin thickens;
#   twin fraction = strain / 0.0645 after the drop; resolved shear stress at 0.12 %:
#   30 MPa far ahead of the twin, 37 at its tip, 15 inside.
#   Closed form for this plate: two boundaries of length 40/cos(43.2 deg) = 54.9 um
#   move at v = (1e-3/0.0645) x 2400 / (2 x 54.9) = 0.339 um/s; driving force v/0.718 =
#   0.472 MPa = 0.129 tau, tau = 3.66 MPa, applied stress tau/0.499 = 7.3 MPa. The same
#   estimate for the cube of the source gives 6.1 MPa, twice the plateau the source
#   shows; with the other reading of its mobility (twice the value) it gives 3.1 MPa
#   (docs/40 section 2). The run with `mobility = 0.305` is the second reading.
#
# RESULT OF THIS DECK: docs/40 (see the run ledger).

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A4c_mg_seeded_twin_compression
[]

[Problem]
  type          = composed
  dimension     = 2
  finite_strain = false
[]

[Mesh]
  type           = quad_mesh
  domain         = '0 0 60 40'      # um
  divisions      = '75 50'          # h = 0.8 um; divided 3 x 3 at the twin boundary during the run
  node_set_boxes = 'nucleus 28.9 18.9 31.1 21.1  pin -0.1 -0.1 0.1 0.1'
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
  [./shortening]
    kind       = parsed
    expression = 0.06*t             # um: 1e-3 1/s on 60 um
  []
  [./nucleus_value]                 # 0 until the applied stress is 34 MPa, then 1 within 0.04 s
    kind  = piecewise_table
    knots = '0.0 0.0  0.72 0.0  0.76 1.0  100.0 1.0'
  []
[]

[Materials]
  [./well]
    kind           = double_well
    barrier_height = 3.31875        # MPa: W/16, W = 53.1 MPa
  []
  [./twin]
    kind           = transformation_strain
    variable       = eta
    twin_structure = hcp
    twin_family    = tensile_1012
    twin_variants  = '1'
    twin_c_over_a  = 1.623          # [reported_text]
    euler_angles   = '180 90 90'    # degrees (Bunge): c along y, the shear in the x-y plane
  []
[]

[Kernels]
  [./sd]
    type               = stress_divergence
    variable           = u
    young              = 43000.0    # MPa [derived]
    poisson            = 0.296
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
    mobility             = 0.1525   # 1/(MPa s) [derived]
    gradient_coefficient = 1308.0
    spatial_dim          = 2
  []
  [./interface]
    type                        = ac_interface
    variable                    = eta
    mobility                    = 0.1525
    gradient_coefficient        = 1308.0                # MPa um^2 along the twin plane: 20 x 65.4
    gradient_normal             = '0.683986 0.729495'   # twin-plane normal of variant 1
    gradient_coefficient_normal = 65.4                  # MPa um^2 across the plane
    spatial_dim                 = 2
  []
  [./drive]
    type        = ac_transformation_driving
    variable    = eta
    eigenstrain = twin
    mobility    = 0.1525
  []
[]

[BCs]
  [./left]
    variable   = u
    kind       = dirichlet
    node_set   = xmin
    components = [0]
    values     = [0.0]
  []
  [./pin]
    variable   = u
    kind       = dirichlet
    node_set   = pin
    components = [1]
    values     = [0.0]
  []
  [./right]
    variable   = u
    kind       = dirichlet
    node_set   = xmax
    components = [0]
    values     = [-1.0]             # um, times shortening(t). THE load.
    function   = shortening
  []
  [./nucleus]
    variable   = eta
    kind       = dirichlet
    node_set   = nucleus
    components = [0]
    values     = [1.0]              # the nucleus of 2 x 2 um: times nucleus_value(t)
    function   = nucleus_value
  []
[]

[Executioner]
  # an element over which eta varies by `threshold` or more (a twin boundary passes
  # through it), and two rings around it, are divided 3 x 3 (h = 0.27 um: three
  # elements on the half-width of the boundary); an element the boundary has left
  # becomes one element again
  type              = dynamic_refinement
  indicator         = eta
  measure           = variation
  threshold         = 0.05
  layers            = 2
  check_every       = 1
  coarsen_threshold = 0.01
  coarsen_after     = 5
  [./run]
    type            = pf_fem_transient
    scheme          = bdf1
    n_steps         = 20000
    end_time        = 15.0          # s: 1.5 % strain
    dt              = 0.02          # s; halved when the Newton iteration fails
    line_search     = backtracking
    max_newton_iter = 25
    snapshots_every = 10
    progress_every  = 10
    newton_tol      = 1.0e-6
    newton_rtol     = 1.0e-8
  []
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
