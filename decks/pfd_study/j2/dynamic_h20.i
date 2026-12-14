# DYNAMIC MULTISCALE run of the Part II plate with J2 plasticity (docs/25 §6): the J2 +
# phase-field damage base case of Part II (plastic-work threshold W_c = 200 MPa, l0 = 5 um)
# on the coarse mesh h20 (5 um), with the resolution switched on during the run where the
# damage runs ahead of its mean over the plate (PINNACLE executioner `dynamic_refinement`,
# ADR 0078). Counterpart of decks/pfd_study/cp/bunge/dynamic_h20.i.
#
# WHY THIS CASE. On the crystal-plasticity plate every locally refined run failed earlier
# than the coarse plate, because the coarse polycrystal is stiffer than the fine one over the
# whole plate (stress at 10 % strain: 535 against 511 MPa), so a fine zone in a coarse plate
# takes a larger share of the elongation (docs/25 §5). The J2 plate has one material: the
# stress of the plate hardly depends on the mesh (peak 569.9 MPa on h20, 564.2 MPa on h80,
# Part II, ledger row pfd-j2-wc200) while the strain at the first d = 0.8 does (17.34 % on
# h20, 16.02 % on h80). If the explanation holds, the refined run joins the uniformly
# divided one here.
#
# Runs made from this deck by scripts/pfd_dynamic_refinement.py:
#
#   coarse     the whole plate on mesh h20, no refinement;
#   dynamic    mesh h20 with refinement during the run, at `threshold`;
#   dynamic_<t>  the same at every further threshold of `series`;
#   static_<t>   control: the last mesh of the run dynamic_<t>, used from the first step;
#   uniform    every element of mesh h20 divided 3 x 3 before the run (1.67 um).
#
# THRESHOLD. With W_c = 200 MPa the damage stays small until the plastic work at the hole
# has passed the threshold (mean over the plate 0.05 at 10 % strain). In the coarse run the
# excess reaches 0.01 at 3.4 % strain, 0.02 at 10.3 %, 0.05 at 12.3 %; in the uniformly
# divided run it reaches 0.05 at 9.5 % already and the stress peaks at 12.1 %. The first
# run (0.05) therefore refines after the fine plate has peaked; the series adds 0.02 and
# 0.01. All runs end once a node reaches d = 0.95, as in Part II.
[Plate]
  out_dir          = ../../../results/pfd_study/j2/dynamic_h20_j2/unused
  mechanics        = j2
  mesh             = ../../../results/pfd_study/mesh/h20_hole5/mesh.e
  width            = 100
  height           = 50
  thickness        = 1
  strain           = 0.20
  t_end            = 200.0
  n_steps          = 256
  substeps         = 1
  max_iterations   = 3
  tolerance        = 1.0e-3
  snapshots_every  = 4
  stop_damage      = 0.95
  backend          = torch
  use_gpu          = false
  threads          = 2
  reaction_set     = x+
  damage_set       = grips
  newton_tol       = 1.0e-3
  newton_rel_tol   = 0
  max_iter         = 50
  max_cutbacks     = 6
  line_search      = backtracking
  sparse_threshold = 500
  damage_threshold = 0.8
  j2_fit           = ../../../results/pfd_study/j2_fit/j2_fit.json
  j2_law           = piecewise
  finite_strain    = true
  Gc               = 385.515        # MPa um, calibrated in Part II at l0 = 5 um, W_c = 200 MPa (ledger row pfd-j2-wc200)
  l0               = 5              # um
  eta              = 0.0
  zeta             = 1.0
  W_c              = 200.0          # MPa
  damage_model     = at2
[]
[DynamicRefinement]
  out_root       = ../../../results/pfd_study/j2/dynamic_h20_j2
  indicator      = damage
  measure        = excess                 # largest nodal value in the element less the mean of the plate
  threshold      = 0.05
  series         = '0.02 0.01 0.01L3'     # further thresholds, each a run of its own (dynamic_<t>); 0.01L3: threshold 0.01 with 3 rings
  stop_damage    = 0.95
  static         = 'dynamic_0.01'         # control: the last mesh of this run, used from the first step (static_0.01)
  layers         = 1                      # rings of h20 elements divided around a marked one
  animation_run  = dynamic_0.01L3         # the run shown in the animation
  check_every    = 1                      # load steps between two evaluations of the indicator
  uniform_box    = '-1 -1 -1 101 51 2'    # um: the box of `uniform` (the whole plate)
  compare_box    = '35 10 65 40'          # um, x_min y_min x_max y_max
[]
