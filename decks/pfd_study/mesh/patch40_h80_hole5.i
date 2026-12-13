# OPTIONAL patch mesh for the global-local verification on the Part II plate (docs/23).
# The pipeline deck global_local_h20_h80.i cuts its patch out of mesh h80 (`patch_box`)
# and does not need this mesh; it is the alternative form (`patch_mesh`, `patch_origin`),
# for a patch whose mesh differs from the reference mesh. A
# 40 x 40 x 1 um square with the 5 um hole at its centre, at the cell size of level h80
# (1.25 um). The mesh is built at the origin; the patch deck moves it to its place in
# the plate with `[Mesh] translate = '30 5 0'`, which puts the hole at (50, 25) um, the
# hole of the plate, and the patch faces at x = 30 and 70 um, y = 5 and 45 um.
# Same generator and settings as h80_hole5.i (hexaform `plate`): one HEX8 through the
# thickness, conforming O-grid ring around the hole, node sets x-, x+, y-, y+, z-, z+.
# The grain figure is drawn in patch coordinates and is NOT the grain map of the run
# (the run assigns the grains after the translation); leave it out.
[Mesh]
  out_dir    = ../../../results/pfd_study/mesh/patch40_h80_hole5
  width      = 40
  height     = 40
  thickness  = 1
  h          = 1.25
  hole       = circle
  diameter   = 5
  ring_cells = 2
  n_r        = auto
  grading    = auto
[]
