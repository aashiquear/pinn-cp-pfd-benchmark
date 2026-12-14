# Case B2 (docs/17 section 8): apparent fracture energy of a weak band against its width.
#
# PHYSICAL PROBLEM. A fully formed crack that lies in the middle of a band of reduced
#   fracture energy, Gc(x) = Gc s(x) with s = 0.25 in the band and 1 outside. The deck is the
#   half of it normal to the crack, a line 0 <= x <= 80 um: the crack sits at x = 0, where the
#   damage is held at 1, and nothing drives the damage elsewhere (driving energy 0), so the
#   field is the optimal crack profile of the AT2 functional in a material whose fracture
#   energy varies across the crack. Its surface energy per unit crack area,
#
#       G_app = 2 * integral_0^inf Gc s(x) [ d^2 / (2 l0) + (l0 / 2) d'^2 ] dx,
#
#   is the energy a crack running along the band has to pay: the apparent fracture energy of
#   the band. For a uniform material it is Gc.
#
# WHY. The plates of cases B1 and B7 give the twin boundaries 0.25 of the bulk fracture
#   energy in a band as wide as the damage length. A band that narrow does not have the
#   fracture energy written in the deck: the crack profile reaches into the tougher bulk.
#   This case measures by how much, as a function of width / l0 and of the band profile, and
#   so gives the value to write in a deck for a wanted apparent fracture energy.
#
# BLOCK STORY. One variable d (damage), linear FE on a line mesh. Kernel pfd_evolution (AT2)
#   with the fracture energy multiplied by the function interface_band (one plane at x = 0).
#   Executioner pfd_steady, one solve, damage 1 on the node set xmin; the other end is free
#   (zero flux). There is no load and no time in this deck.
#
# UNITS: um, MPa; a fracture energy in MPa um equals the same number in J/m^2.
#
# PROVENANCE. Gc, l0 and the multiplier 0.25 are those of decks/twin/B1_mg_twin_lamella_plate.i
#   (there tagged [assumed], [reported_table] and [reported_table]/[assumed]); the width is
#   the variable of the series. scripts/twin_b2_check.py writes one copy of this deck per
#   width, profile and mesh (keys marked SERIES) and evaluates G_app from the nodal field.
#
# EXPECTED RESULT (closed form, sharp band of width w, a = w / (2 l0), r = 0.25):
#       G_app / Gc = r (1 + r tanh a) / (r + tanh a),
#   that is 1 for w -> 0 and r for w >> l0; at w = l0 (this deck): 0.3916. The damage profile
#   is cosh(x/l0) + B sinh(x/l0) inside the band and exponential outside, with
#   B = -(cosh a + r sinh a) / (sinh a + r cosh a). Measured values: docs/25.

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/B2_weak_band_width/sharp_w1_fine   # SERIES
[]

[Problem]
  type          = composed
  dimension     = 1
  finite_strain = false
[]

[Mesh]
  type      = line_mesh
  domain    = '0.0 80.0'              # um: 16 l0, the profile has decayed to exp(-16)
  divisions = 640                     # SERIES: h = 0.125 um = l0 / 40
[]

[Variables]
  [./d]
    family     = fem
    components = 1
    order      = 1                    # SERIES
  []
[]

[Functions]
  [./band]
    kind            = interface_band
    value_bulk      = 1.0
    value_interface = 0.25            # SERIES: the multiplier r in the band
    width           = 5.0             # SERIES: um, the whole width of the band
    profile         = sharp           # SERIES: sharp (box) or smooth (exp(-pi (x/width)^2))
    planes          = '0 0 0 1 0 0'   # the crack plane x = 0, normal along x
  []
[]

[Materials]
  [./frac]
    kind              = pfd_fracture
    Gc                = 1.2           # MPa um, bulk; as in case B1
    length_scale      = 5.0           # um; as in case B1
    damage_model      = at2
    anisotropy        = isotropic
    Gc_scale_function = band
  []
  [./drive]
    kind    = pfd_driving_force
    initial = 0.0                     # nothing drives the damage: the profile of a crack at rest
  []
[]

[Kernels]
  [./pfd]
    type            = pfd_evolution
    variable        = d
    dim             = 1
    fracture        = frac
    driving_force   = drive
    boundary_damage = 1.0
  []
[]

[Executioner]
  type              = pfd_steady
  n_load_steps      = 1
  boundary_node_set = xmin            # the crack
  boundary_damage   = 1.0
[]

[Output]
  formats         = 'json csv vtk'
  fields          = 'damage'
[]
