# Twin studies, Part VI, case A6: a CrMnFeCoNi single crystal pulled along [-1 2 3] at 77 K
# until deformation twinning starts.
#
# PHYSICAL PROBLEM
#   Source: (kawamura 2021 single), Acta Mater. 203 (2021) 116454, Figs. 9 and 10.
#   An FCC single crystal of the equiatomic Cr-Mn-Fe-Co-Ni alloy, gage section
#   2 x 2 x 5 mm^3, tensile axis [-1 2 3], engineering strain rate 1e-4 1/s, in liquid
#   nitrogen. The crystal slips on (1 1 1)[-1 0 1]; the tensile axis turns toward the slip
#   direction, crosses the [0 0 1]-[-1 1 1] line (overshoot), conjugate slip joins. At
#   about 80 % plastic strain the hardening rate drops: twinning on the conjugate
#   plane (-1 -1 1) starts. The source gives the true stress at that point (890 MPa),
#   the tensile axis measured there by EBSD (near [-5 4 9]) and the resolved shear
#   stress on the twin system (-1 -1 1)[-1 2 1] (378 MPa).
#
# WHY THIS CASE
#   It is the measured twinning stress of an FCC single crystal after a large strain
#   and a large lattice rotation (twin class V: many thin twins, a volume fraction).
#   The twin resistance is the reported 378 MPa; the test of the model is whether the
#   kinematics of a pulled crystal (finite strain, lattice rotation) bring the
#   resolved stress on the right twin system to that value at the measured strain,
#   stress and axis. Accuracy tier 4 for the onset (strain, true stress, axis, system);
#   the hardening parameters are calibrated on the measured curve before the onset.
#
# VALUES AND PROVENANCE (N, mm, MPa, s)
#   [reported_table] C11 192.1, C12 117.6, C44 122.3 GPa (room temperature, Table 1;
#     no constants at 77 K in the source).
#   [reported_text] shear modulus 76.1 GPa (Hill average); critical resolved shear
#     stress of slip 112 MPa at 77 K (tension); twinning shear stress 378 MPa;
#     strain rate 1e-4 1/s; gage 2 x 2 x 5 mm^3.
#   [assumed] Burgers vector 2.54e-7 mm; Taylor prefactor 0.3; initial density 1e4 1/mm^2
#     (2 MPa of the initial resistance, so tau_c0 = 110 MPa); reference rate 1e-4 1/s and
#     exponent 20; orientation of the side faces
#     (rotation about the axis 0: Fig. 3(b) of the source gives face indices for the
#     compression specimens only).
#   [calibrated] k1 = 0.00561, q_lat = 4.12, q_forest = 21.4 (k2 = 0): three numbers
#     set on seven points of the measured engineering curve up to 80 % plastic strain
#     and on the measured tensile axis at 80 %, with a model of the tensile axis as a
#     material line of a rigid-plastic crystal (scripts/twin_a6_check.py, stage `fit`;
#     docs/39 section 3). q_forest puts the density that a system has to cut under the
#     square root of the storage term (PINNACLE Phase 73): slow hardening in single
#     slip, faster once the conjugate system is active, the two stages of the measured
#     curve. With the own density under the root (the law before) one number fits one
#     stage only (docs/39 section 3).
#
# LOADING
#   The gage section alone, pulled by a uniform traction along x on its two end faces
#   whose magnitude is an unknown of every step; the mean elongation is prescribed
#   (control_side_sets, PINNACLE Phase 74). The end faces are free to tilt and to move
#   sideways, so the line of the load stays a material line of the crystal, as between
#   two pins, and the crystal can deform by single slip. With the end faces held plane
#   (Dirichlet conditions) the bar has to bend to shear on one system; on a mesh of
#   linear elements further slip systems act and, with the forest term of the storage,
#   a bar of ten side lengths carries 3 to 44 % more load than the crystal up to 40 %
#   strain, depending on the mesh; on second-order elements 1 to 4 % more up to 20 %
#   (docs/39 section 4). Three node conditions remove the rigid-body motion.
#
# DIFFERENCES FROM THE TEST
#   - the shoulders and the grips are not modeled; the real grips hold the shoulders,
#     so the test lies between the free ends of this deck and held ends;
#   - the twin law is the volume-fraction form without reorientation of the twinned
#     volume: the run is evaluated up to the onset of twinning, not in the Lueders
#     band that follows;
#   - the strain axis of the source contains the compliance of the machine (apparent
#     slope about 5 GPa): the comparison uses the plastic strain, strain minus stress
#     over the apparent slope.
#
# TARGETS (data/extracted/crmnfeconi_kawamura2021_tables.csv)
#   engineering stress 247, 258, 293, 340, 390, 443, 467 MPa at 5, 20, 35, 50, 65, 80,
#   89 % engineering strain [digitized]; onset of twinning at 89 % (about 80 % plastic),
#   467 MPa engineering, 890 MPa true [reported_text], axis near [-5 4 9]
#   [reported_text, EBSD], twin system (-1 -1 1)[-1 2 1] [reported_text].
#
# RESULT OF THIS DECK: docs/39 (see the run ledger).

[Global]
  backend    = torch       # the consistent tangent of the implicit update needs it
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A6_crmnfeconi_123_tension_77K
[]

[Mesh]
  type      = box_mesh
  domain    = '0 0 0 5 2 2'     # mm: the gage section [reported_text]; tensile axis along x
  divisions = '4 2 2'
  # single nodes that remove the rigid-body motion (the center, a second node on the
  # axis, a third node beside the center)
  node_set_boxes = 'center 2.4 0.9 0.9 2.6 1.1 1.1  axis 3.7 0.9 0.9 3.8 1.1 1.1  side 2.4 1.9 0.9 2.6 2.1 1.1'
[]

[Variables]
  [./u]
    family     = fem
    components = 3
    order      = 1
  []
[]

[Materials]
  [./cp]
    kind            = dislocation_density_cp
    C11             = 192.1e3     # MPa [reported_table]
    C12             = 117.6e3
    C44             = 122.3e3
    mu              = 76.1e3      # MPa [reported_text]
    gamma0          = 1.0e-4      # 1/s [assumed]
    rate_exponent_n = 20.0        #     [assumed]
    tau_c0          = 110.0       # MPa: 112 [reported_text] less the 2 MPa of rho0
    alpha0          = 0.3         #     [assumed]
    burgers         = 2.54e-7     # mm  [assumed]
    rho0            = 1.0e4       # 1/mm^2 [assumed]
    k1              = 0.00561     #     [calibrated]
    k2              = 0.0         # mm
    q_lat           = 4.12        #     [calibrated]
    q_forest        = 21.4        #     [calibrated]
    twin_tau_c0     = '378.0'     # MPa [reported_text]
    [./crystal]
      structure         = fcc
      loading_direction = '-1 2 3'
      twin_families     = '111_112'
    []
  []
[]

[Kernels]
  [./sd_cp]
    type                = stress_divergence_cp
    variable            = u
    material            = cp
    dim                 = 3
    finite_strain       = true
    kinematics          = total_lagrangian
    state_update        = implicit
    implicit_integrator = backward_euler
    implicit_tangent    = consistent
  []
[]

[Functions]
  [./load_program]
    kind    = ramp
    t_end   = 9500.0              # s: 95 % at 1e-4 1/s
    initial = 0.0
  []
[]

[BCs]
  [./pull]
    variable = u
    kind     = neumann
    side_set = xmax
    traction = '1 0 0'            # times the unknown magnitude: the engineering stress, MPa
  []
  [./hold]
    variable = u
    kind     = neumann
    side_set = xmin
    traction = '-1 0 0'
  []
  [./center]
    variable   = u
    kind       = dirichlet
    node_set   = center
    components = [0, 1, 2]
    values     = [0.0, 0.0, 0.0]
  []
  [./axis]
    variable   = u
    kind       = dirichlet
    node_set   = axis
    components = [1, 2]
    values     = [0.0, 0.0]       # the bar does not turn about y or z
  []
  [./side]
    variable   = u
    kind       = dirichlet
    node_set   = side
    components = [2]
    values     = [0.0]            # the bar does not turn about x
  []
[]

[Executioner]
  type               = cp_quasi_static
  n_steps            = 190        # 0.5 % per step
  t_end              = 9500.0
  load_function      = load_program
  newton_tol         = 1.0e-6
  max_iter           = 50
  linear_method      = direct
  line_search        = backtracking
  control_side_sets    = 'xmin xmax'
  control_displacement = 4.75     # mm: 95 % of 5 mm at load factor 1. THE load.
  gauge_node_sets    = 'xmin xmax'
  live_history       = true
  snapshots_every    = 5          # field and lattice frames (axis of the crystal against strain)
[]

[Output]
  formats          = 'vtk csv json'
  save_checkpoint  = false
  lattice_rotation = true
  fields           = 'displacement stress strain equivalent_plastic_strain slip_activity twin_fraction'
[]
