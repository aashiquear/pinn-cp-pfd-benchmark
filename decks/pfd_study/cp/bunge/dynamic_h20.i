# DYNAMIC MULTISCALE run of the Part II plate (docs/25): the CP + phase-field damage base
# case of Part II on the coarse mesh h20 (5 um), with the resolution switched on during the
# run where the damage runs ahead of its mean over the plate (PINNACLE executioner
# `dynamic_refinement`, ADR 0078). No region is chosen before the run and there is no second
# deck: an element whose largest nodal damage exceeds the mean nodal damage of the plate by
# `threshold` is divided into 3 x 3 in the plane (5 um -> 1.67 um), with `layers` rings of
# elements around it; the state of the run (displacement, damage, the crystal-plasticity
# state of every quadrature point with its orientation, the crack driving force) is carried
# to the new mesh and the run continues at the step it had reached.
#
# Runs made from this deck by scripts/pfd_dynamic_refinement.py:
#
#   coarse        the whole plate on mesh h20, no refinement;
#   dynamic       mesh h20 with refinement during the run, at `threshold`;
#   dynamic_<t>   the same at every further threshold of `series`;
#   static_<t>    control: the last mesh of the run dynamic_<t>, used from the first step
#                 (`[Mesh] refine_marks_file`), so that no state is carried between meshes;
#   uniform       every element of mesh h20 divided 3 x 3 before the run (`[Mesh]
#                 refine_boxes` over the plate): the cell size of the refined zone everywhere;
#   reference     the whole plate on mesh h80 (1.25 um), the run of docs/23 (reference_run).
#
# Measured before (docs/10, docs/23): a node first reaches d = 0.8 at 16.17 % (h20) and
# 17.50 % (h80); the coarse plate breaks straight below the hole, the fine one toward
# x = 55 um at the lower edge. A patch placed before the run and driven by the coarse plate
# did not correct either (docs/23).
#
# THRESHOLD. The damage of this AT2 model grows over the whole plate (mean 0.41 at the peak
# stress of the coarse run), so its value does not single out a zone; its excess over the
# mean does. In the coarse run the largest excess is 0.07 at 5 % strain, 0.12 at 10 % and
# 0.17 at the peak stress (14.4 %); 0.10 is first reached near 8.5 %, in the ligament below
# the hole. Path and tolerances as in global_local_h20_h80.i.
#
# END OF THE REFINED RUNS. The coarse, the uniformly divided and the h80 run follow the
# whole path to the failure of the mechanics solve (stop_damage = 0 in [Plate]). On a
# refined mesh that last stage took more than half an hour per failed attempt (first runs
# of 2026-12-13, stopped by hand after the plate had separated), so the refined runs end
# once a node reaches d = 0.95. Everything compared (stress-strain curve, first d = 0.8,
# fields up to the last shared snapshot) lies before that point.
[Plate]
  out_dir          = ../../../../results/pfd_study/cp/bunge/dynamic_h20/unused
  mechanics        = cp
  points           = ../../../../results/cp_study/bunge/cal/gn2/base/orientations_points.csv
  mesh             = ../../../../results/pfd_study/mesh/h20_hole5/mesh.e
  width            = 100
  height           = 50
  thickness        = 1
  strain           = 0.18125        # 232 x 0.2/256
  t_end            = 181.25         # s, 1e-3 /s
  n_steps          = 232
  substeps         = 1
  max_iterations   = 3
  tolerance        = 1.0e-3
  snapshots_every  = 4              # field series as in Part II: comparison at equal strain, images, animation
  stop_damage      = 0              # full path in every run
  backend          = torch
  use_gpu          = false
  threads          = 2
  kinematics       = total_lagrangian
  state_update     = implicit
  reaction_set     = x+
  damage_set       = grips
  newton_tol       = 1.0e-3
  newton_rel_tol   = 0
  max_iter         = 50
  max_cutbacks     = 10
  line_search      = backtracking
  sparse_threshold = 500
  damage_threshold = 0.8
  C11              = 108.0e3        # MPa
  C12              = 61.3e3
  C44              = 28.5e3
  mu               = 25.7e3
  gamma0           = 1.0e-5         # 1/s
  nexp             = 8.333333333333334
  tau_c0           = 5.38956        # MPa
  q_lat            = 1.4
  alpha0           = 0.4
  burgers          = 0.000286       # um
  rho0             = 53.9306        # 1/um^2
  k1               = 0.176771
  y_c              = 0.00271423     # um
  Gc               = 1122.66
  l0               = 5              # um
  eta              = 0.0
  zeta             = 1.0
  W_c              = 0.0
  damage_model     = at2
[]
[DynamicRefinement]
  out_root       = ../../../../results/pfd_study/cp/bunge/dynamic_h20
  indicator      = damage
  measure        = excess                 # largest nodal value in the element less the mean of the plate
  threshold      = 0.10
  series         = '0.05 0.03'            # further thresholds, each a run of its own (dynamic_<t>)
  stop_damage    = 0.95                   # the refined runs end once a node reaches d = 0.95 (see header)
  static         = 'dynamic_0.05'         # control: the last mesh of this run, used from the first step (static_0.05)
  layers         = 1                      # rings of h20 elements divided around a marked one
  check_every    = 1                      # load steps between two evaluations of the indicator
  uniform_box    = '-1 -1 -1 101 51 2'    # um: the box of `uniform` (the whole plate)
  reference_run  = ../../../../results/pfd_study/cp/bunge/global_local_h20_h80/reference
  compare_box    = '35 10 65 40'          # um, x_min y_min x_max y_max: the zone of docs/23
[]
