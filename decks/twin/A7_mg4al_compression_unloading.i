# Case A7 (docs/17 section 7), first run: extruded Mg-4Al, compression along the extrusion
# direction to -1.86 % and back to +0.06 %, class V (twinning and detwinning in the
# crystal-plasticity law), against the measured curve of (yaghoobi 2022 detwinning).
#
# PHYSICAL PROBLEM. A cube of the reconstructed microstructure of the source's
#   calibration (144^3 voxels, 5,078 grains) sampled at the centers of 8 x 8 x 8 elements
#   (512 elements, one lattice per element; file written by scripts/twin_a7_check.py from
#   the data set, which is not in this repository). Faces x = 0, y = 0 and z = 1 are held
#   in their normal direction, face x = 1 is displaced along x, the other faces are free:
#   the boundary conditions of the source's calibration (BCinfo-Strain186_3D_Reconstructed).
#
# VALUES AND PROVENANCE (MPa; b, rho, k2 in SI, which the hardening law takes consistently):
#   elastic constants                    reported_table (yaghoobi 2022 detwinning) Table 1
#   slip resistances 5 / 45 / 70         reported_table, Table 3 (basal, prismatic,
#                                        pyramidal <c+a>)
#   twin resistance 16 (growth and       reported_table, Table 3. The source's resistance
#     detwinning)                        to the formation of a twin (21) is NOT used: see
#                                        difference (5)
#   twin fraction 0.005 of a formed twin reported_text (parameter f0 of the source); here
#                                        the fraction below which detwinning slows down
#   twin_fraction_max 0.99               data set (prm file: Twin Saturation Factor)
#   family_k1, family_k2                 derived: the source hardens by
#                                        ds/dgamma = h0 (1 - s/ss)^a; for one active system
#                                        the Kocks-Mecking law here gives the same form with
#                                        a = 1 when k1 = 2 h0 / (alpha0 mu) and
#                                        k2 = 2 h0 b / (ss - s0); h0, s0, ss reported_table
#                                        (Table 3). The pyramidal family has a = 2 in the
#                                        source, which this law cannot take.
#   alpha0 = 1, rho0 = 1e6 1/m^2         assumed (rho0: 0.02 MPa of initial hardening)
#   burgers 3.21e-10 m                   assumed (a of Mg; enters only with k2 and rho)
#   gamma0 = 1e-3 1/s, n = 20            assumed: the source model is rate independent
#   strain rate 1e-3 1/s                 assumed (equal to gamma0; the rate of the test is
#                                        not given in the source as read)
#
# DIFFERENCES TO THE MODEL OF THE SOURCE. (1) The <c+a> family here is the first-order
#   pyramidal {10-11}<11-23> (12 systems); the source uses the second-order {11-22}<11-23>
#   (6 systems). (2) Hardening as above: with several active systems the two laws differ.
#   (3) 512 elements instead of 373,248. (4) Rate dependent. (5) No barrier to the
#   formation of a twin: with `twin_nucleation_tau_c0 = '21.0'` the resistance of a twin
#   system falls from 21 to 16 MPa within one load step, the local stress update leaves its
#   direct solve at most points and a step takes about 100 times as long (measured on eight
#   grains: docs/34). With `twin_nucleation_lagged = true` (PINNACLE Phase 68) the barrier
#   costs nothing; `scripts/twin_a7_check.py --formation-barrier` writes that variant, and
#   it changes only the first 0.3 % of strain (docs/34, section 5). The comparison is with
#   the measured curve (tier 4), not with the source's simulation.
#
# MEASURED (what the model should give). A sharp yield near -75 MPa, about -94 MPa at
#   -1.86 % (curve of the data set), about 107 MPa in tension near zero strain after the
#   reversal (reported_text), twin area fraction 0.14 at -1.17 %, 0.22 at -1.86 %, 0.18
#   after unloading to -1.24 % (reported_text, SEM-DIC).
#
# RESULT OF THIS DECK (PINNACLE 4e002ab, 1,241 s on two threads; needs Phase 67). It does
#   NOT reproduce the measurement: -49 MPa at -0.2 %, -136 MPa at -1.86 %, 190 MPa at zero
#   strain after the reversal, twin fraction 0.116, 0.183, 0.129 at the three stops, 0.036
#   at the end. Diagnostic runs and open points: docs/34.
#
# UNITS: mm, MPa, s. Run: scripts/twin_a7_check.py.

[Global]
  backend    = torch          # reverse-mode autograd for implicit_tangent = consistent
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/A7_mg4al_compression_unloading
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
    alpha0                   = 1.0
    burgers                  = 3.21e-10
    rho0                     = 1.0e6
    q_lat                    = 1.0
    family_tau_c0            = '5.0 45.0 70.0'
    family_k1                = '0.85366 1.46341 1.21951'       # 2 h0 / (alpha0 mu)
    family_k2                = '2.996e-7 1.4815e-7 8.025e-8'   # m: 2 h0 b / (ss - s0)
    twin_tau_c0              = '16.0'
    twin_nucleation_fraction = 0.005
    twin_detwin_tau_c0       = '16.0'
    twin_fraction_max        = 0.99
    [./crystal]
      structure     = hcp
      c_over_a      = 1.624
      slip_families = 'basal prismatic pyramidal_ca'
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
