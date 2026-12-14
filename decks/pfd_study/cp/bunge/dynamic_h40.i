# DYNAMIC MULTISCALE run of the Part II plate from the mesh h40 (docs/25, section 9): the
# deck dynamic_h20.i with the starting mesh of 2.5 um in place of 5 um. Question: docs/25
# found that a zone refined inside the h20 polycrystal fails early because the h20 plate is
# stiffer away from the zone (535 against 513 MPa at 10 % strain) and that the refined zone
# has to lead the damage. The h40 plate is closer to the fine one in the bulk (peak stress
# 547.7 MPa against 537.5 MPa on h80 and 559.9 MPa on h20; first node at d = 0.8 at 17.11 %
# against 17.50 % and 16.17 %, docs/10 and the mesh study of Part II), so the same scheme is
# run from it, with three rings of elements around a marked one (7.5 um, the zone of one
# and a half h20 rings).
#
# Runs made from this deck by scripts/pfd_dynamic_refinement.py (as in dynamic_h20.i):
#
#   coarse        the whole plate on mesh h40, no refinement;
#   dynamic       mesh h40 with refinement during the run (2.5 um -> 0.83 um), at `threshold`;
#   static_<t>    control: the last mesh of the run `dynamic`, used from the first step;
#   uniform       every element of mesh h40 divided 3 x 3 before the run (0.83 um everywhere);
#   reference     the whole plate on mesh h80 (1.25 um), the run of docs/23.
#
# The refined runs end once a node reaches d = 0.95, as in dynamic_h20.i.
[Plate]
  out_dir          = ../../../../results/pfd_study/cp/bunge/dynamic_h40/unused
  mechanics        = cp
  points           = ../../../../results/cp_study/bunge/cal/gn2/base/orientations_points.csv
  mesh             = ../../../../results/pfd_study/mesh/h40_hole5/mesh.e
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
  out_root       = ../../../../results/pfd_study/cp/bunge/dynamic_h40
  indicator      = damage
  measure        = excess                 # largest nodal value in the element less the mean of the plate
  threshold      = 0.05
  stop_damage    = 0.95                   # the refined runs end once a node reaches d = 0.95 (see header)
  static         = 'dynamic'              # control: the last mesh of the run `dynamic`, used from the first step
  layers         = 3                      # rings of h40 elements divided around a marked one
  check_every    = 1                      # load steps between two evaluations of the indicator
  uniform_box    = '-1 -1 -1 101 51 2'    # um: the box of `uniform` (the whole plate)
  coarse_label   = 'coarse plate (h40, 2.5 um)'
  uniform_label  = 'all elements divided (0.83 um)'
  reference_run  = ../../../../results/pfd_study/cp/bunge/global_local_h20_h80/reference
  compare_box    = '35 10 65 40'          # um, x_min y_min x_max y_max: the zone of docs/23
[]
