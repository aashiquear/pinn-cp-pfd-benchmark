# Case A7 (docs/17 section 7), second set-up: extruded Mg-4Al, compression along the
# extrusion direction to -1.86 % and back to +0.06 %, class V (twinning and detwinning in
# the crystal-plasticity law), against the measured curve of (yaghoobi 2022 detwinning),
# with the hardening law, the slip family and the twin resistances of the source's model.
# The first set-up (Taylor hardening fitted to one system) is
# A7_mg4al_compression_unloading.i; this deck needs PINNACLE Phase 70 (ADR 0086).
#
# PHYSICAL PROBLEM. A cube of the reconstructed microstructure of the source's
#   calibration (144^3 voxels, 1,167 grains) sampled at the centers of 8 x 8 x 8 elements
#   (one lattice per element; file written by scripts/twin_a7_check.py from the data set,
#   which is not in this repository). Faces x = 0, y = 0 and z = 1 are held in their
#   normal direction, face x = 1 is displaced along x, the other faces are free: the
#   boundary conditions of the source's calibration (BCinfo-Strain186_3D_Reconstructed).
#   The mesh series (docs/37) changes `divisions` and the orientation file only.
#
# WHY THIS SET-UP. The first set-up gave -136 MPa at -1.86 % against -94 MPa measured
#   (docs/34). The source's material routine (calculatePlasticity.cc of the data set) and
#   its paper, read 2026-12-15, show three differences that the first set-up had:
#   (a) hardening: ds^a = sum_b q h0^b (1 - s^b/ss^b)^(a^b) |dgamma^b| with q = 1 between
#       all systems and every resistance held at its saturation value; under the Taylor
#       law of the first set-up several active systems add under the square root and a
#       resistance passes the saturation value of the source;
#   (b) a twin grows in the untwinned volume at the resistance 21 MPa at every twin
#       fraction (the source's operation A), not at 16 MPa once it has formed; 16 MPa is
#       the resistance of the twin shrinking (operation C) and of the two operations inside
#       the twinned volume (B and D), which this law does not have;
#   (c) the <c+a> family is the second-order pyramidal {11-22}<11-23>.
#
# VALUES AND PROVENANCE (MPa):
#   elastic constants                    reported_table (yaghoobi 2022 detwinning) Table 1
#   slip resistances 5 / 45 / 70         reported_table, Table 3; the same in the input file
#   saturation_h0 7000 / 12000 / 10000   reported_table, Table 3; input file
#   saturation_stress 20 / 97 / 150      input file (Saturation Stress)
#   saturation_exponent 1 / 1 / 2        input file (Power Law Exponent)
#   saturation_twin_h0 10                input file (Initial Hardening Modulus Twin); the
#                                        twin resistances of the source are held at their
#                                        initial values by their saturation values
#   q_lat 1                              reported_text; input file (a matrix of ones)
#   twin_tau_c0 21                       reported_table, Table 3 (operation A)
#   twin_detwin_tau_c0 16                reported_table, Table 3 (operation C)
#   twin_nucleation_fraction 0.005       reported_text (f0); here the fraction below which
#                                        detwinning slows down
#   twin_fraction_max 0.99               input file (Twin Saturation Factor)
#   gamma0 = 1e-3 1/s, n = 20            assumed: the source model is rate independent
#   strain rate 1e-3 1/s                 assumed (equal to gamma0)
#
# DIFFERENCES TO THE MODEL OF THE SOURCE THAT REMAIN. (1) The twinned volume has no
#   lattice of its own here: the source carries a reoriented child with its own slip and
#   the operations B and D, and averages parent and children by volume. (2) Rate dependent
#   with exponent 20. (3) The moduli of the hardening law are taken at the start of a load
#   step (the source takes them at the start of an increment of 1e-5 strain; a load step
#   here is 3.9e-4). (4) Elements: 512 here, 373,248 in the source; the series is docs/37.
#
# MEASURED (what the model should give). A sharp yield near -75 MPa, about -94 MPa at
#   -1.86 % (curve of the data set), about 107 MPa in tension near zero strain after the
#   reversal (reported_text), twin area fraction 0.14 at -1.17 %, 0.22 at -1.86 %, 0.18
#   after unloading to -1.24 % (reported_text, SEM-DIC).
#
# RESULT OF THIS DECK: docs/37.
#
# UNITS: mm, MPa, s. Run: scripts/twin_a7_check.py --law source.

[Global]
  backend    = torch          # reverse-mode autograd for implicit_tangent = consistent
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A7_mg4al_source_law
[]

[Mesh]
  type      = box_mesh
  domain    = '0 0 0 1 1 1'   # the unit cube of the source's calibration
  divisions = '8 8 8'
[]

[Variables]
  [./u]
    family     = fem
    components = 3
    order      = 2
  []
[]

[OrientationField]
  [./source]
    type          = point_file
    path          = ../../results/twin/A7/orientations_n8.csv
    interpolation = nearest
  []
[]

[Materials]
  [./cp]
    kind                     = dislocation_density_cp
    C11                      = 59.4e3
    C12                      = 25.61e3
    C13                      = 21.44e3
    C33                      = 61.6e3
    C44                      = 16.4e3
    mu                       = 16.4e3
    gamma0                   = 1.0e-3
    rate_exponent_n          = 20.0
    hardening_law            = saturation
    q_lat                    = 1.0
    family_tau_c0            = '5.0 45.0 70.0'
    saturation_h0            = '7000.0 12000.0 10000.0'
    saturation_stress        = '20.0 97.0 150.0'
    saturation_exponent      = '1.0 1.0 2.0'
    saturation_twin_h0       = 10.0
    twin_tau_c0              = '21.0'
    twin_nucleation_fraction = 0.005
    twin_detwin_tau_c0       = '16.0'
    twin_fraction_max        = 0.99
    [./crystal]
      structure     = hcp
      c_over_a      = 1.624
      slip_families = 'basal prismatic pyramidal_ca2'
      twin_families = 'tensile_1012'
      euler_angles  = '0 0 0'    # replaced per element by [OrientationField]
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
    kinematics          = total_lagrangian   # force over the deformed area (ADR 0035)
    state_update        = implicit
    implicit_integrator = backward_euler
    implicit_tangent    = consistent
  []
[]

[Functions]
  [./load_program]
    kind  = piecewise_table
    knots = '0.0 0.0  18.6 1.0  37.2 -0.032258'   # -1.86 %, then +0.06 % (the last DIC strain)
  []
[]

[BCs]
  [./xmin]
    variable   = u
    kind       = dirichlet
    node_set   = xmin
    components = [0]
    values     = [0.0]
  []
  [./xmax]
    variable   = u
    kind       = dirichlet
    node_set   = xmax
    components = [0]
    values     = [-0.0186]     # mm on the unit length at load factor 1
  []
  [./ymin]
    variable   = u
    kind       = dirichlet
    node_set   = ymin
    components = [1]
    values     = [0.0]
  []
  [./zmax]
    variable   = u
    kind       = dirichlet
    node_set   = zmax
    components = [2]
    values     = [0.0]
  []
[]

[Executioner]
  type               = cp_quasi_static
  n_steps            = 96                # strain increment 3.9e-4 per step
  t_end              = 37.2
  load_function      = load_program
  newton_tol         = 1.0e-6
  max_iter           = 50
  linear_method      = direct
  reaction_node_set  = xmax
  gauge_node_sets    = 'xmin xmax'
  live_history       = true
  strict_convergence = true
[]

[Output]
  formats         = 'vtk csv json'
  save_checkpoint = false
  fields          = 'displacement stress strain equivalent_plastic_strain slip_activity twin_fraction'
[]
