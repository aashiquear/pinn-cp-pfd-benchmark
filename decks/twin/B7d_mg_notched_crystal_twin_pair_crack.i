# Twin studies, Part VII, case B7d: a notched Mg single crystal pulled along its c axis.
# A pair of {10-12} twin variants forms at the notch, the load drops, a crack
# starts where the two twins meet.
#
# PHYSICAL PROBLEM
#   Source: (hu 2026 microcrack), J. Mech. Phys. Solids 217 (2026) 106823, numerical
#   example 1, case 5 (theta = 90 degrees). A square of 200 x 200 um, plane strain,
#   with a slot of 100 x 4 um cut from the middle of the upper edge. The crystal has
#   its c axis along the load (x here), [01-10] along y and [2-1-10] out of the plane,
#   so two variants of the extension twin have plane and shear direction in the
#   model plane, at about 43 degrees to the load, with the same resolved shear stress.
#   Tension along x at 1e-3 1/s to 1 % in 10 s.
#
# WHY THIS CASE
#   It is the smallest example of the source in which the three parts act in a row:
#   twins nucleate at a stress concentration, they carry the strain (the load drops),
#   and a crack forms on the boundary between the two twins. No grain boundary and
#   no weaker fracture energy at an interface take part. It is a comparison with a
#   published simulation (accuracy tier 3); the source states that its own
#   comparison with experiments is qualitative.
#
# MODEL (same parts as the source, see DIFFERENCES)
#   u    displacement, small strain, isotropic elasticity
#   eta  two order parameters, one per variant; twin strain h(eta) 0.129 sym(m n),
#        h = 3 eta^2 - 2 eta^3; energy W eta^2 (1 - eta)^2 per variant, a penalty
#        W_a eta_1^2 eta_2^2 on both at one point, gradient energy Lambda |grad eta|^2
#   d    damage with the energy G_c (d^2/(2 l) + l/2 |grad d|^2), a rate (viscosity),
#        degradation 1 - 3 d^2 + 2 d^3; the stress is degraded whole, the damage is
#        driven by 0.5 K <tr eps_el>_+^2 + mu dev eps_el : dev eps_el only
#   slip power law, in the parent and, on the mirrored systems, in each twin
#
# VALUES AND PROVENANCE (MPa, um, s)
#   [reported_table] Table 1 of the source: C11 63.5, C12 25.9 GPa (isotropic: E 48,490,
#     nu 0.2897); twin shear 0.129; M_tw 0.56 1/(MPa s); W_t 8.85; W_a 90; Lambda_33 5.6
#     uJ/m with Lambda_11 = Lambda_22 = 15 Lambda_33 = 84 MPa um^2 (read as the in-plane
#     value: half-width sqrt(84/8.85) = 3.1 um; gradient_coefficient = 2 Lambda = 168);
#     slip: reference rate 1 1/s, exponent 20, latent ratio 0.5, basal 10/50/40,
#     prismatic 40/90/1500, pyramidal 80/180/2400 MPa (initial, saturation, modulus),
#     modulus h0 sech^2(h0 Gamma/(g_s - g_0)); M_cr 1.6 1/(MPa s) (viscosity 1/M_cr =
#     0.625 MPa s); l_c 5 um; G_c 0.05 J/m^2 = 0.05 MPa um.
#   [derived] gamma = 2 W_a / W_t = 20.34 of the multi-well energy (the source sums the
#     penalty over both orders of a pair).
#   [calibrated] nucleation: the source gives no seed although eta = 0 and d = 0 are
#     states of rest of its equations. Here a constant source of 1e-16 1/s on both order
#     parameters starts the twins (below a resolved stress of W_t/(3 x 0.129) = 22.9 MPa
#     a small eta does not grow), and the degradation has the initial slope s = 1e-4
#     (g'(0) = -s), which starts the damage. Both numbers are set on a mesh of 4 um:
#     the twin source so that the twins of this case start at 0.25 % (the source: 0.25 to
#     0.27 %), the slope as the largest of the three values tried, with which the crack
#     of case 1 of the source (the same crystal turned by 90 degrees, no twin) starts at
#     0.41 % (the source: 0.33 to 0.35 %) and the crack of this case at 0.57 % (the
#     source: 0.55 to 0.60 %). The onsets move with the logarithm of the seeds (docs/38
#     section 4).
#   [assumed] the damage follows the present energy (irreversible = false): the source
#     states no history field and no other condition that keeps the damage from
#     healing. With the history field the crack of case 1 widens to a wedge (docs/38
#     section 3).
#   [assumed] outside 0 <= d <= 1 the degradation follows its tangents
#     (tangent_continuation): beside the crack the damage of a Galerkin solve
#     undershoots zero, where the cubic formula pushes it further down and turns
#     negative for d < -0.5 (docs/38 section 2). The source does not state how it keeps
#     the damage in the interval.
#   [assumed] the pyramidal family is the first-order <c+a> family; the three slip
#     families are the 3-D ones (the two-dimensional slip systems of the source are
#     not listed in the paper).
#
# DIFFERENCES FROM THE SOURCE
#   - no elastic strips of 50 um between the crystal and the loaded edges;
#   - bilinear quadrilaterals of 2 um (this deck is the first check; the source has
#     quadratic triangles of 1 to 3 um), the slot has a square end;
#   - Eq. (36) of the source is used for the crack energy; its Eq. (48) as printed
#     corresponds to twice the length;
#   - seeds as above; 3-D slip families.
#
# TARGETS (digitized from Figs. 4 and 11 of the source,
#   data/extracted/mg_twin_fracture_hu2026_tables.csv)
#   stress peak 69.8 MPa at 0.25 % strain, about 4 MPa from 0.40 %; twin fraction 0
#   until 0.25 %, 3.8 % at 0.40 %, 11.1 % at 1 %; crack from about 0.60 %, crack
#   length 11 um at 1 %; twin bands at about 42 degrees to the slot, about 16 um wide.
#
# RESULT OF THIS DECK: docs/38 (see the run ledger).

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/B7d_mg_notched_crystal_twin_pair_crack
[]

[Problem]
  type          = composed
  dimension     = 2
  finite_strain = false
[]

[Mesh]
  type           = notched_plate_mesh
  domain         = '0 0 200 200'    # um
  divisions      = '100 100'        # h = 2 um; the slot is two elements wide
  node_set_boxes = 'pin -0.1 -0.1 0.1 0.1'   # the lower left corner: no rigid motion along y
[]

[Geometry]
  type           = notched_plate
  origin         = '0 0'
  dimensions     = '200 200'
  notch_side     = top
  notch_depth    = 100.0            # um [reported_text]
  notch_width    = 4.0              # um [reported_text]
  notch_position = 100.0
[]

[Variables]
  [./u]
    family     = fem
    components = 2
    order      = 1
  []
  [./eta]                           # the two twin variants
    family     = fem
    components = 2
    order      = 1
  []
  [./d]                             # damage, 0 intact .. 1 broken
    family     = fem
    components = 1
    order      = 1
  []
[]

[Functions]
  [./elongation]
    kind       = parsed
    expression = 0.2*t              # um: 1e-3 1/s on 200 um; 2 um = 1 % at t = 10 s
  []
[]

[Materials]
  [./wells]
    kind           = multiphase_free_energy
    variables      = 'eta1 eta2'
    phase_energies = '0.0 0.0'      # no bulk energy difference: the stress alone drives the twin
    switching      = simple
    barrier_height = 8.85           # MPa [reported_table]: W_t eta^2 (1 - eta)^2 per variant
    gamma          = 20.339         # [derived]: 2 W_a / W_t, W_a = 90 MPa
  []
  [./twin]
    kind           = transformation_strain
    variable       = eta
    twin_structure = hcp
    twin_family    = tensile_1012
    twin_variants  = '1 4'          # the two variants with plane and shear in the x-y plane
    twin_c_over_a  = 1.624          # twin shear 0.1289
    euler_angles   = '90 90 90'     # degrees (Bunge): c along x, [2-1-10] out of the plane
  []
  [./frac]
    kind         = pfd_fracture
    Gc           = 0.05             # MPa um [reported_table]
    length_scale = 5.0              # um [reported_table]
  []
  [./hist]
    kind = pfd_driving_force
    irreversible = false            # [assumed] the present energy, no history field; see VALUES
  []
  [./cubic]
    kind = pfd_degradation
    form = cubic                    # s (w^3 - w^2) + 3 w^2 - 2 w^3, w = 1 - d
    s    = 1.0e-4                   # [calibrated] initial slope: the seed of the damage
    regularization = 1.0e-6         # [assumed] stiffness left at d = 1
    tangent_continuation = true     # [assumed] see VALUES
  []
  [./slip]
    kind              = crystal_slip
    twin              = twin
    slip_families     = 'basal prismatic pyramidal_ca'
    tau_c0            = '10 40 80'        # MPa [reported_table]
    hardening_law     = sech2
    hardening_modulus = '40 1500 2400'    # MPa [reported_table]
    tau_sat           = '50 90 180'       # MPa [reported_table]
    latent_ratio      = 0.5               #     [reported_table]
    gamma0            = 1.0               # 1/s [reported_table]
    rate_exponent     = 20                #     [reported_table]
  []
[]

[Kernels]
  [./dd_dt]
    type        = time_derivative
    variable    = d
    coefficient = 0.625             # MPa s: 1 / M_cr
  []
  [./pfd]
    type          = pfd_evolution
    variable      = d
    dim           = 2
    fracture      = frac
    driving_force = hist
    degradation   = cubic
  []
  [./sd]
    type               = stress_divergence
    variable           = u
    young              = 48490.0    # MPa [derived]
    poisson            = 0.2897
    dim                = 2
    planar_formulation = plane_strain
    eigenstrain        = twin
    plasticity         = slip
    damage_variable      = d
    degradation          = cubic
    damage_driving_force = hist
    damage_split         = volumetric_deviatoric
  []
  [./deta_dt]
    type        = time_derivative
    variable    = eta
    coefficient = 1.0
  []
  [./bulk]
    type                 = ac_bulk
    variable             = eta
    material             = wells
    mobility             = 0.56     # 1/(MPa s) [reported_table]
    gradient_coefficient = 168.0
    spatial_dim          = 2
  []
  [./interface]
    type                 = ac_interface
    variable             = eta
    mobility             = 0.56
    gradient_coefficient = 168.0    # MPa um^2: 2 Lambda
    spatial_dim          = 2
  []
  [./drive]
    type        = ac_transformation_driving
    variable    = eta
    eigenstrain = twin
    mobility    = 0.56
  []
  [./seed]
    type     = body_source
    variable = eta
    dim      = 2
    value    = 1.0e-16              # 1/s [calibrated], see VALUES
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
    values     = [1.0]              # um, times elongation(t). THE load.
    function   = elongation
  []
[]

[Executioner]
  type            = pf_fem_transient
  scheme          = bdf1
  n_steps         = 4000
  end_time        = 10.0            # s: 1 % strain
  dt              = 0.05            # s; halved when the Newton iteration fails
  line_search     = backtracking
  max_newton_iter = 25
  snapshots_every = 2               # field series: images at initiation and end, animation;
                                    # twin fraction and crack length are taken from it
  progress_every  = 5
  newton_tol      = 1.0e-6          # MPa um
  newton_rtol     = 1.0e-8
[]

[Output]
  formats = 'vtk csv json'
  fields  = 'eta u d accumulated_slip equivalent_plastic_strain'
[]
