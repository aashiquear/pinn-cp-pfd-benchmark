# GLOBAL-LOCAL verification on the Part II plate (docs/23; research plan docs/17 section 5,
# items M1 and M2): the CP + phase-field damage base case of Part II (base_h40.i in this
# folder: recalibrated Part I set, Bunge angles, total-Lagrangian balance, implicit state
# update, Gc = 1122.66 at l0 = 5 um), run three ways by scripts/pfd_global_local.py:
#
#   global     the whole plate on mesh h20 (5 um), recorded at every accepted step;
#   patch      the elements of mesh h80 (1.25 um) with their centroid in the box
#              30..70 x 5..45 um around the hole (PINNACLE `[Mesh] keep_box`): the cut
#              faces follow the global run (one-way), and the global nodes inside
#              `inner_box` follow the patch (two-way, alternating Schwarz);
#   reference  the whole plate on mesh h80. The patch is a part of this mesh, so the two
#              are compared node by node and have the same grains.
#
# Measured in Part II (docs/10, sweep_h_l5): a node first reaches d = 0.8 at 16.17 % (h20),
# 17.11 % (h40), 17.50 % (h80). The question of this case: does the patch, driven by the
# h20 plate, give the h80 answer near the hole (damage field, strain at d = 0.8), and what
# does the two-way iteration add once the coarse plate has localized too early.
#
# PATH. Same strain increment as Part II (0.2 / 256 per step at 1e-3 /s), 232 steps to
# 18.125 %, past the h80 fracture strain. stop_damage = 0: every run goes to the end of
# the path, so that the three end states are states at the same strain. The global run
# therefore continues after its own d = 0.8 at 16.17 %; if its mechanics fails there, shorten
# the path (n_steps, strain and t_end together) and say so in the report.
# The patch has no damage condition on its faces (patch_damage_set = none): the comparison
# holds while the damage zone stays inside the patch, away from the faces by `margin`.
[Plate]
  out_dir          = ../../../../results/pfd_study/cp/bunge/global_local_h20_h80/unused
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
[GlobalLocal]
  out_root         = ../../../../results/pfd_study/cp/bunge/global_local_h20_h80
  patch_box        = '30 5 -1 70 45 2'    # um, x_min y_min z_min x_max y_max z_max of the patch
  # Alternative patch, a mesh of its own (decks/pfd_study/mesh/patch40_h80_hole5.i), in
  # place of patch_box:
  #   patch_mesh   = ../../../../results/pfd_study/mesh/patch40_h80_hole5/mesh.e
  #   patch_origin = '30 5 0'             # um: moves the patch mesh to 30..70 x 5..45 um
  inner_box        = '40 15 -1 60 35 2'   # um: global nodes in 40..60 x 15..35 um follow the patch
  reference_mesh   = ../../../../results/pfd_study/mesh/h80_hole5/mesh.e
  tolerance        = 1.0e-3               # relative change of the patch displacement series
  max_iterations   = 6
  acceleration     = aitken
  margin           = 5.0                  # um, band at the patch faces left out of the comparison
  patch_damage_set = none
[]
