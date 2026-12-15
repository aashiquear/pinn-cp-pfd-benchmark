# 35. Second-order elements on the twin field (piece Q)

Made 2026-12-14 with PINNACLE branch `feat/twin-boundary-fracture` at f8bc34f (Phase 66,
ADR 0084: elements `Line3`, `Quad9`, `Hex27` through `[Mesh] second_order = true`). This
document belongs to `docs/17_twin_boundary_fracture_research_plan.md`, §3.3, piece Q of §6
and item 28 (2), and follows `docs/21_twin_damage_check.md` (the mesh effect on an inclined
twin boundary, item 10) and `docs/27_twin_plate_refined_during_the_run.md` (case C1c).

**State: run on the workstation** (ledger row `twin-Q-plate`); command in
`docs/reproduce_twin.md` §17.

**Tier (PROJECT_GUIDELINES §5): 2.** A closed form (the strip) and the plate with every
element divided, same code.

## 1. Question

Item 10 of the plan found that on elements of 1 µm a part of the damage on a twin boundary
inclined to the mesh is an effect of the mesh, and the plan asked (§3.3) whether the
linear elements are its cause. PINNACLE had linear elements only (the `order` key of a
variable is a number of Gauss points; corrected in the documents at c67dc80). With
second-order elements in the framework: do nine-node cells of 1 µm give the fields of the
plate with every element divided, and what do they cost against linear cells refined
where the boundary is?

## 2. The strip with a closed form (framework verification, repeated here for the record)

The strip of case A2 (a twin boundary driven by a held shear; twin thickness at t = 120
by the closed form 0.45261). Values of the PINNACLE example decks and their mesh study
(`examples/fem/phase_field/twinning/twin_boundary_shear_strip_2d.i` and
`..._second_order.i`):

**Table 1.** Twin thickness at t = 120 against the number of cells across the strip.

| cells | nodes across | linear | second-order |
|---|---|---|---|
| 13 | 27 | | 0.31399 |
| 25 | 26 / 51 | 0.30756 | 0.44352 |
| 50 | 51 / 101 | 0.45399 | 0.45260 |
| 100 | 101 / 201 | 0.45296 | 0.45252 |
| 200 | 201 | 0.45263 | |

A boundary that is not resolved does not move (25 linear cells, 13 second-order cells).
With 101 nodes across, the second-order cells are closer to the closed form (0.00001
against 0.00035); with 201 nodes both are within 0.0001 of it (0.00009 and 0.00002), where
the error of the time steps is of the same size. With the same nodes the block solve on
second-order cells takes about five times as long.

## 3. The lamella plate (case C1c) on nine-node cells

The deck of case B7a on its starting mesh of 40 × 60 cells of 1 µm with
`second_order = true` (2,400 cells, 9,801 nodes), against the three runs of case C1c:
linear cells of 1 µm (2,501 nodes), linear cells refined during the run (10,396 nodes at
the end) and linear cells of 1/3 µm everywhere (21,901 nodes, the reference).
`scripts/twin_second_order_check.py` compares at the nodes all four meshes share (the
corners of the starting mesh) at 0.7 s.

**Table 2.** The plate at 0.7 s and its failure.

| quantity | linear, 1 µm | second-order, 1 µm | linear, refined during the run | linear, 1/3 µm |
|---|---|---|---|---|
| nodes | 2,501 | 9,801 | 10,396 | 21,901 |
| damage, relative L2 difference to the reference | 0.354 | 0.0426 | 0.0423 | |
| damage, largest difference | 0.141 | 0.0211 | 0.0170 | |
| order parameter, relative L2 difference | 0.0168 | 0.0025 | 0.0036 | |
| order parameter, largest difference | 0.0320 | 0.0038 | 0.0130 | |
| damage on the twin boundary (0.3 < η < 0.7) | 0.0935 | 0.0616 | 0.0672 | 0.0652 |
| damage in the matrix, more than 10 µm away | 0.0356 | 0.0323 | 0.0334 | 0.0327 |
| largest damage at 0.7 s | 0.533 | 0.389 | 0.414 | 0.410 |
| peak mean axial stress (MPa) | 208.66 | 219.96 | 219.32 | 218.67 |
| time at which the largest damage reaches 0.95 (s) | 0.850 | 0.850 | 0.850 | 0.825 |
| steps converged | 24 of 24 | 24 of 24 | 24 of 24 | 24 of 24 |
| largest number of Newton iterations in a step | 6 | 10 | 8 | 7 |
| wall time (s) | 39 (host) | 708 (workstation, shared) | 509 (host) | 1,558 (host) |

The differences of the first four rows are taken at the 2,501 shared nodes, so the row of
the refined run differs a little from `docs/27`, Table 2, which compares at all its nodes.

![Figure 1](../figures/twin/C1c_second_order.png)

**Figure 1.** The lamella plate on linear cells of 1 µm, on second-order cells of 1 µm and
on linear cells of 1/3 µm: damage at 0.7 s (top, before the failure) and after the failure
(bottom, each run at its stored time nearest to 1 s); the lines are the twin boundaries.
Right: mean axial stress against mean axial strain and the largest damage against time,
with the run refined during the run. Animation of the run on second-order cells:
`figures/twin/C1c_second_order.gif`.

## 4. Findings

1. **The mesh effect of item 10 is an effect of the linear element.** On the same cells of
   1 µm the damage on the inclined boundary falls from 0.0935 to 0.0616 with nine-node
   cells (reference 0.0652), the difference of the damage field to the reference from
   35 % to 4.3 % in L2, and the peak stress rises from 208.7 to 220.0 MPa (reference
   218.7). Which part of the linear element causes it (the order parameter, the strain,
   or the damage on a boundary that crosses the cell at 47°) was not separated.
2. **Second-order cells of 1 µm and linear cells refined to 1/3 µm at the boundary are
   equally close** to the reference in damage (4.3 % and 4.2 %); the second-order cells
   are closer in the order parameter (largest difference 0.004 against 0.013), the refined
   run in the peak stress (0.3 % against 0.6 %). They have about the same number of nodes
   (9,801 and 10,396).
3. **Cost.** The wall times of Table 2 come from two machines and a shared workstation and
   do not rank the two. On one machine and with the same nodes the block solve on
   second-order cells takes about five times as long as on linear cells (§2; framework
   example `twin_boundary_damage_2d.i` with the same cells: 1,027 s against 96 s), because
   a nine-node cell couples 9 nodes with 9 Gauss points where four linear cells couple 4
   with 4 each. On this plate that puts the second-order run above the refined run in
   time at equal accuracy. The refinement during the run stays the cheaper route for a
   boundary that fills a small part of the body; second-order cells need no indicator, no
   transition elements and no transfer of state.
4. **The largest damage of the second-order run stays at 0.99** after the failure, where
   the linear runs reach 1.004. The cause was not examined.
5. **Not finished:** the framework example with slip (`twin_boundary_slip_2d.i`) on
   second-order cells did not end within the 3,000 s given to it; its result on such
   cells is not known. The plate with slip (case C1d) was not run on second-order cells.

## 5. Files

| what | where |
|---|---|
| deck | `results/twin/C1c_second_order.i` (written by the script from `results/twin/C1c_coarse.i`, one key added) |
| script | `scripts/twin_second_order_check.py` |
| summary | `results/twin/C1c_second_order_summary.csv` |
| figure, animation | `figures/twin/C1c_second_order.png`, `.gif` |
