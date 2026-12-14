# Case B1 (docs/17 section 7), first check of Route 3: a magnesium plate with one prescribed
# {10-12} twin lamella, weak twin boundaries and basal cleavage that follows the lattice.
#
# PHYSICAL PROBLEM. A 100 x 100 um elastic plate (plane stress, the default of the kernel
#   stress_divergence) of a magnesium crystal with the
#   c axis along y, pulled along x to 0.1 % strain. A {10-12} extension twin lamella 12 um thick
#   crosses the plate through its center; inside it the lattice is the twinned one (c axis
#   turned by 86.3 degrees). The two twin boundaries carry 0.25 of the bulk fracture energy and
#   the crystal cleaves on its basal plane. Damage is driven by the tensile elastic energy.
#
# WHY. One run that exercises the three PINNACLE parts of Phase 51 (ADR 0070) on magnesium
#   values: [OrientationField] [./twins], function interface_band, pfd_fracture
#   anisotropy = cleavage. It is a check against closed-form bounds (accuracy tier 2), not a
#   reproduction of a measurement: no slip, no twin growth, one load step.
#
# BLOCK STORY. Variables u (displacement) and d (damage), both linear FE (order = 2: 2 x 2 Gauss). Kernels:
#   stress_divergence (isotropic elasticity) and pfd_evolution (AT2). Executioner: staggered,
#   fem_quasi_static for u and pfd_steady for d, iterated. The load is the Dirichlet BC on
#   xmax and nothing else; no function scales it. Steady: there is no time in this deck.
#
# UNITS: um, MPa; a fracture energy in MPa um equals the same number in J/m^2.
#
# PROVENANCE of the values is tagged in place ([reported_table], [derived], [assumed]).
#   Elastic constants: (hu 2026 microcrack) Table 1, C11 = 63.5 GPa, C12 = 25.9 GPa, used as an
#   isotropic solid as in that paper: mu = (C11 - C12)/2, lambda = C12.
#
# EXPECTED RESULT (closed form, AT2, uniform tensile energy H of the spectral split, plane
#   stress: 2H = [lambda* (1 - nu)^2 + 2 mu] eps^2, lambda* = E nu / (1 - nu^2)): far from the lamella
#   d = 2H / (Gc/l0 + 2H); on the boundaries the damage lies between that value and
#   2H / (0.25 Gc/l0 + 2H), the limit of a band much wider than l0. Measured values are in
#   docs/19_twin_boundary_fracture_check.md.

[Global]
  backend    = numpy
  use_gpu    = false
  precision  = float64
  seed       = 0
  output_dir = ../../results/twin/B1_mg_twin_lamella_plate
[]

[Problem]
  type          = composed
  dimension     = 2
  finite_strain = false
[]

[Mesh]
  type      = quad_mesh
  domain    = '0.0 0.0 100.0 100.0'   # um
  divisions = '40 40'                 # h = 2.5 um: length_scale spans two elements
[]

[Variables]
  [./u]
    family     = fem
    components = 2
    order      = 2
  []
  [./d]
    family     = fem
    components = 1
    order      = 2
  []
[]

[OrientationField]
  # Parent lattice: Bunge angles that put the c axis along y and the normal of twin variant 1
  # in the plane of the model.
  euler_angles = '180.0 90.0 90.0'    # degrees
  [./twins]
    [./lamella]
      structure = hcp
      c_over_a  = 1.624               # Mg
      family    = tensile_1012        # {10-12}<-1011> extension twin
      variant   = 1                   # its plane normal is (0.684, 0.729, 0) in the sample
      point     = '50.0 50.0 0.0'     # um, a point of the mid-plane of the lamella
      thickness = 12.0                # um [assumed]
    []
  []
[]

[Functions]
  [./twin_boundaries]
    # 1 in the bulk, 0.25 on the two boundaries of the lamella declared above (same values).
    # 0.25 is the minimum toughness coefficient of (hu 2026 microcrack), Table 1 [reported_table],
    # given there for high-angle grain boundaries; its use on a twin boundary is [assumed].
    kind                     = interface_band
    value_bulk               = 1.0
    value_interface          = 0.25
    width                    = 5.0       # um [assumed]: two elements; the 2 um of the paper is below h
    profile                  = smooth
    twin_structure           = hcp
    twin_c_over_a            = 1.624
    twin_family              = tensile_1012
    twin_variant             = 1
    twin_parent_euler_angles = '180.0 90.0 90.0'
    twin_point               = '50.0 50.0 0.0'
    twin_thickness           = 12.0
  []
[]

[Materials]
  [./elastic]
    kind    = isotropic_linear_elastic
    young   = 48490.0                 # MPa, from C11 = 63.5, C12 = 25.9 GPa [derived]
    poisson = 0.2897
  []
  [./frac]
    kind              = pfd_fracture
    Gc                = 1.2           # MPa um = J/m^2, bulk [assumed]
    length_scale      = 5.0           # um, (hu 2026 microcrack) Table 1 [reported_table]
    damage_model      = at2
    Gc_scale_function = twin_boundaries   # Gc(x) = Gc * s(x)
    anisotropy        = cleavage
    cleavage_planes   = '0 0 1'       # basal plane, normal along c (crystal frame)
    anisotropy_weight = 0.5           # [assumed] a basal crack costs sqrt(1 - 0.5) of Gc
  []
  [./drive]
    kind    = pfd_driving_force
    initial = 0.0
  []
[]

[Kernels]
  [./sd]
    type     = stress_divergence
    variable = u
    young    = 48490.0
    poisson  = 0.2897
    dim      = 2
  []
  [./pfd]
    type            = pfd_evolution
    variable        = d
    dim             = 2
    fracture        = frac
    driving_force   = drive
    boundary_damage = 0.0
  []
[]

[AuxKernels]
  [./gc_scale]
    type     = function_field
    function = twin_boundaries        # the multiplier of Gc, as a nodal output field
  []
[]

[BCs]
  [./xmin_fix]
    variable   = u
    kind       = dirichlet
    node_set   = xmin
    components = [0]
    values     = [0.0]
  []
  [./xmax_pull]
    variable   = u
    kind       = dirichlet
    node_set   = xmax
    components = [0]
    values     = [0.1]                # um: 0.1 % strain. THE load.
  []
  [./ymin_fix]
    variable   = u
    kind       = dirichlet
    node_set   = ymin
    components = [1]
    values     = [0.0]
  []
  [./d_zero_flux]
    variable = d
    kind     = neumann                # no damage flux through the boundary
    node_set = all_boundary
    traction = [0.0]
  []
[]

[Executioner]
  type           = staggered
  n_steps        = 1
  max_iterations = 5
  tolerance      = 1.0e-8
  [./mechanics]
    variable = u
    type     = fem_quasi_static
    n_steps  = 1
    tol      = 1.0e-10
    rel_tol  = 1.0e-8
    max_iter = 20
  []
  [./damage]
    type              = pfd_steady
    variable          = d
    n_load_steps      = 3
    boundary_node_set = none          # the damage field is not pinned anywhere
    boundary_damage   = 0.0
  []
[]

[Output]
  formats         = 'vtk csv json'
  save_checkpoint = false
  fields          = 'displacement damage gc_scale'
[]
