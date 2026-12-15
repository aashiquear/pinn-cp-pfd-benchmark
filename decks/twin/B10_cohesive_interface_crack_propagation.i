# CASE B10, FIRST PART (docs/17 section 8): the crack of case B2 on a cohesive interface.
#
# PHYSICAL PROBLEM. The strip of case B2 (docs/31): 300 x 100 um, plane strain, with a
#   pre-crack of 75 um on its middle line, pulled at its two edges by +Delta and -Delta
#   normal to the line (no displacement of the edges along the line; the end far from the
#   pre-crack is held along the line). Here the whole strip is meshed and the middle line
#   is an interface with a traction-separation law. The bulk is elastic: no damage field.
#
# WHY. Case B2 found that a weak band of the phase-field damage (multiplier 0.25, width
#   l0) is run by a crack at 0.55 to 0.74 of the load of the bulk, depending on the
#   elements, instead of the 0.25 written into the deck. The interface element is the
#   alternative of the literature (docs/17 section 6, route F4): its fracture energy is a
#   parameter. This deck asks whether the crack runs at that energy, on which elements,
#   and at which cost.
#
# CLOSED FORM. Far ahead of the tip the strip is in uniaxial strain and carries
#   sigma_far = K (2 Delta), 1/K = 2H/M + 1/k0 (M = E (1 - nu) / ((1 + nu)(1 - 2 nu)),
#   2H = 100 um, k0 the stiffness of the rising branch); far behind it is unloaded. The
#   energy released per unit of advance is G = sigma_far Delta, whatever the length of
#   the crack and of the process zone. The crack runs at G = fracture_energy:
#   Delta = 0.01541 um, sigma_far = 19.47 MPa.
#
# BLOCK STORY. Variable u, linear elements (order = 1 gives the 2 x 2 Gauss rule).
#   [Mesh] split_boxes doubles the nodes of the middle line (the lower half is the
#   secondary side). Kernel stress_divergence (isotropic elasticity). BC
#   cohesive_interface on the interface (PINNACLE Phase 69, ADR 0085), with the part
#   x <= 75 um separated from the start. Executioner pf_fem_transient in load steps; the
#   elongation is the function `elongation` times the Dirichlet values +1 and -1.
#
# UNITS: um, MPa, s; an energy per area in MPa um equals the same number in J/m^2.
#
# PROVENANCE. E = 48,490 MPa, nu = 0.2897: as in case B2 [derived in case B7a from C11,
#   C12 of (hu 2026 microcrack) Table 1]. fracture_energy = 0.3 MPa um: 0.25 of the bulk
#   value 1.2 of case B2, the multiplier written for the band there [assumed].
#   strength = 40 MPa [assumed: about twice the stress of the strip when the crack runs,
#   so that the interface far ahead stays intact; a run with 60 MPa gives the dependence].
#   stiffness: default (peak at 1/50 of the final opening 0.015 um) [assumed].
#   relaxation_time = 0.0005 s [assumed, numerical: the energy release rate of this strip
#   does not fall with the crack length, so without a rate the crack crosses the strip in
#   one load step; a run with half the value gives the rate dependence].
#
# EXPECTED OUTCOME. The crack starts to run when G passes 0.3 MPa um (t = 0.3 s) and
#   advances faster as the load rises; the stress far ahead stays below the strength.
#   Measured values: docs/36_cohesive_interface_crack_propagation_check.md.
#
# scripts/twin_b10_cohesive_check.py runs copies of this deck on three element sizes at
# the interface (2.5, 1.25, 0.83 um), with half the relaxation time and with a strength
# of 60 MPa, and evaluates them. This file is the case "cohesive_0.83".

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/B10_cohesive_interface_crack_propagation
[]

[Problem]
  type          = composed
  dimension     = 2
  finite_strain = false
[]

[Mesh]
  type         = quad_mesh
  domain       = '0.0 -50.0 300.0 50.0'      # um: the whole strip
  divisions    = '120 40'                    # 2.5 um
  refine_boxes = '-1 -10.1 301 10.1'         # 1:3 along the interface: 0.83 um for |y| < 10 um
  split_boxes  = 'gb -1.0 -51.0 301.0 0.0'   # the lower half gets its own nodes on y = 0
[]

[Variables]
  [./u]
    family     = fem
    components = 2
    order      = 1
  []
[]

[Functions]
  [./elongation]
    kind       = parsed
    expression = 0.0145+0.003*t               # um: displacement of each edge
  []
[]

[Kernels]
  [./sd]
    type               = stress_divergence
    variable           = u
    young              = 48490.0
    poisson            = 0.2897
    dim                = 2
    planar_formulation = plane_strain
  []
[]

[BCs]
  [./top_x]
    variable   = u
    kind       = dirichlet
    node_set   = ymax
    components = [0]
    values     = [0.0]
  []
  [./top_y]
    variable   = u
    kind       = dirichlet
    node_set   = ymax
    components = [1]
    values     = [1.0]
    function   = elongation
  []
  [./bottom_x]
    variable   = u
    kind       = dirichlet
    node_set   = ymin
    components = [0]
    values     = [0.0]
  []
  [./bottom_y]
    variable   = u
    kind       = dirichlet
    node_set   = ymin
    components = [1]
    values     = [-1.0]
    function   = elongation
  []
  [./far_end]
    variable   = u
    kind       = dirichlet
    node_set   = xmax
    components = [0]
    values     = [0.0]
  []
  [./gb]
    variable        = u
    kind            = cohesive_interface
    interface       = gb
    strength        = 40.0                    # MPa
    fracture_energy = 0.3                     # MPa um
    relaxation_time = 0.0005                  # s
    precrack_box    = '-1.0 -0.1 75.0 0.1'    # the pre-crack: the line up to x = 75 um
  []
[]

[Executioner]
  type            = pf_fem_transient
  scheme          = bdf1
  n_steps         = 50
  dt              = 0.02
  snapshots_every = 1
  newton_tol      = 1.0e-7
  newton_rtol     = 1.0e-9
[]

[Output]
  formats = 'vtk csv json'
  fields  = 'u'
[]
