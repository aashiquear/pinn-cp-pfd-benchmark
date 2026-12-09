# Runs on several GPUs with PINNACLE: capabilities, verification, timing, memory and cost of decomposed runs and of the library `gpumpi`

Status 2026-12-08. This report belongs to Part V of the study (laser powder bed fusion
process chain, `docs/reports/lpbf_process_pinnacle_benchmark_report.md`), whose decks are
the test cases here. It covers the hardware side only: how a PINNACLE run uses several
GPUs, what is verified, what was measured on which machine, what it cost, and what is
not tested. Every run made for this report is a row of `docs/run_ledger.md` (rows
`lpbf-modal-multi-gpu`, `lpbf-hardware-*`, `lpbf-decomposed-chain-checks`,
`lpbf-column-wide-smoke`, `lpbf-dwell-*`, `lpbf-window-*`, `lpbf-followup-*`); the raw
results are in `results/lpbf/hardware/` (not tracked). Framework decisions: PINNACLE ADR
0050, 0051, 0053 (device pool), ADR 0057 with its addenda (decomposed runs, `gpumpi`),
ADR 0062 (progress, checkpoints, restart, recovery), ADR 0064 (deck writer, card
selection), ADR 0066 (the beam followed as rays, also on a cut mesh); library guide: PINNACLE `docs/gpumpi.md`. The capabilities are those of
PINNACLE `master` at 4dfa958 (merge commit 0fcf179 of pull request 29 and one fix after it: a decomposed free-surface deck over powder layers failed at the first melt of an element, because the ranks did not agree that the state had changed); the commits named with the run sets are its ancestors. Section 4.7 (float32) is of branch `bugfix/multi-gpu-resolution` at 39a265b and section 4.8 (idle step in the dwells) of the same branch at eae61e3; the branch is not merged yet.

**Run sets.** A measurement is named by the machine and the state of PINNACLE it was
made with:

| run set | machine | PINNACLE | precision, environment | decks | source |
|---|---|---|---|---|---|
| A10G | one cloud container, 4 x NVIDIA A10G (24 GB), 8 CPU cores | branch `feat/multi-gpu-and-am-process`, f4eefa4 and the working tree after it (ledger rows `lpbf-modal-multi-gpu`, `lpbf-hardware-process-per-card`) | float64, PyTorch 2.15 with CUDA | flow track `decks/lpbf/in718/k1/cases/flow_h10/case0.i` refined to 5 um and 3.5 um; tensile cube `decks/lpbf/in718/k3/k3_cube_n6_seed1.i` at 16^3 | `scripts/modal_multigpu.py` (`main`, `check`, `split`) |
| A100 | one cloud container, 4 x NVIDIA A100 (40 GB), 8 CPU cores | the same branch: working tree committed as e05b7c2 (flow track, ledger `lpbf-hardware-decomposed`); working tree after 49c5ad7 (column and cube, ledger `lpbf-hardware-chain-parts`) | float64 | the same flow track at 5 um; wide column `decks/lpbf/in718/k2/k2_column_flow_wide_h10.i`; tensile cube at 16^3 and 24^3 | `scripts/modal_multigpu.py` (`cut`, `chain`) |
| H200-A | 8 x NVIDIA H200 (143 GB per card), several cards shared with other jobs | checkout with changelog entries to 2026-11-29 (ADR 0060); commit not recorded in the source | float64, torch 2.15.0+cu132 | 12-layer reference box at 5 um and 2 um, written from templates of this repository; not stored here | `docs/notes/pinnacle_development_note_2026-12-02.md`, section 3; `data/lpbf/in718/window/full_build_cost.csv` (provenance `reported_table`) |
| H200-B | the same machine, one deck per card | branch `feat/multi-gpu-and-am-feature-update`, changelog to 2026-12-02 (ADR 0061 to 0064); commit not recorded in the source | float64, torch 2.15.0+cu132 | the twelve decks of `decks/lpbf/in718/window/` and 44 decks written by `pinnacle lpbf deck` | `docs/notes/pinnacle_development_note_2_2026-12-03.md`, sections 4 and 5.7; `data/lpbf/in718/window/acceptance_*.csv` (provenance `reported_table`) |
| Radeon host | one AMD Radeon 8060S (`rocm-server`, ROCm 7.2, 16 cores) | 2026-11-26 rows: e05b7c2 and the working tree after 49c5ad7; 2026-12-02 rows: 29558a4; 2026-12-04 and 2026-12-05: 2962e03; 2026-12-06 (rows `lpbf-rays-*`): the working tree committed as c311d7d | float64 | named per row of `docs/run_ledger.md` | this report |
| A10G (float32) | one cloud container, 4 x NVIDIA A10G (24 GB), 8 CPU cores | branch `bugfix/multi-gpu-resolution`, the working tree committed as 39a265b (ledger `lpbf-hardware-float32`) | float32 and float64, torch 2.15.0+cu132 | decks written in the container by PINNACLE's deck writer (`scripts/modal_float32_smoke.py`) | this report |
| H200-C | the H200 machine, four of its cards | checkout of 2026-12-06 with changelog to ADR 0066; commit not recorded in the source | float32 and float64, torch 2.15.0 with CUDA 13.2 | writer decks and a 12-layer box at 5 um; not stored here | development note of 2026-12-07 (not shipped); only its report of the float32 failure is used here |
| workstation | CPU, NumPy or PyTorch | working tree after 301a38c (ledger `lpbf-decomposed-chain-checks`); 29558a4 (ledger `lpbf-window-float32`) | float64 (float32 where stated) | PINNACLE example decks | this report |

The run sets H200-A and H200-B were not made or repeated for this report; their numbers
are those of the two source documents.

## Abstract

Two capabilities are wanted from a machine with several GPUs: a shorter run, and a mesh
larger than the memory of one card. PINNACLE gives both with a decomposed run: the mesh
of a deck is cut into parts, every part is an ordinary PINNACLE problem in its own
process on its own card, and the processes exchange the nodal sums at the cuts. The
exchange layer is a separate Python library, `gpumpi`, that depends on NumPy only and is
usable by other array codes: a launcher that gives each process one device, a
communicator close to that of `mpi4py`, mesh partitioning, the sum of nodal values
across cuts, and Krylov solvers for linear systems that live in parts. The whole process
chain runs on a cut mesh with the result of the single run: heat and melt-pool flow to
round-off, grains with nucleation to $2\times10^{-14}$, the crystal-plasticity stress
stage to the tolerance of its linear solve; the pore tracers, the grain statistics and
the process, defect and cracking reports are those of the single run. A cut run reports
its progress from rank 0, writes one checkpoint per part and returns from a non-finite
state with half the step. Measured: on four NVIDIA A100 cards a flow track of 588,000
elements advances 3.56 times faster than on one card, a build column with flow and 30
grain fields 3.77 times, and the stress stage 3.7 times; on eight NVIDIA H200 cards a
free-surface deck with grains of 2.04 million elements advances 4.1 times faster on four
cards and 9.0 times on eight (0.79 s per step). The device memory per card is that of
its part: 36 to 40 kB per element with flow and grains in float64. The other use of
several cards, one deck per card, costs nothing in efficiency: 56 decks of 0.08 to 0.2
million elements ran on the eight H200 cards in about 125 card-hours. One Python process
that drives several cards (the device pool) gives the same fields and a factor of at
most 1.15 on four cards; it is not the route for a large mesh. The cloud measurements
cost 22.98 US dollars of a limit of 30. Not tested: the MPI transport, the CuPy and JAX
array paths, a mesh that exceeds one card (a 2 um deck of 29.7 million elements did not
fit on eight H200 cards), restart of a cut run from its checkpoints, the three-direction
partition timed against slabs, a whole run in float32, and a coarse-space correction for
the linear solve of large stress runs. Float32 failed on every deck with grain order
parameters up to PINNACLE 4dfa958 (a division guard that is zero in float32); after the
fix in 39a265b a 5 um patch of 1.27 million elements with 30 order parameters takes the
steps of float64 on four A10G cards with half the memory and two thirds of the time
(150 steps; no whole run). An idle step for the dwells of a layer build (PINNACLE
eae61e3, off by default) takes a two-layer patch at 20 um on the CPU in 3,405 steps in
place of 5,206 and agrees with the standard run to 7 K after a dwell (section 4.8).

## 1. What PINNACLE does with several GPUs

**Table 1.** Capabilities of `master` at 4dfa958 and the state of their evidence in this
report.

| capability | how it is asked for | verified (section 3) | measured (sections 4 to 6) |
|---|---|---|---|
| decomposed run: one process and one card per part of the mesh | `[Global] rank_devices = 'cuda:0 cuda:1 ...'` or `ranks = N`; `pinnacle run deck.i --rank-devices '...'`; `pinnacle.parallel.run_decomposed(config, devices=[...])` | cut run against single run for heat, flow, layers, grains with nucleation, pore tracers, grain statistics, service reports and files, stress stage, lattice rotation | 2 and 4 x A100; 4 and 8 x H200; one Radeon card named twice |
| partitions | `partition = slabs` (default of a deck) or `rcb` (boxes by recursive coordinate bisection; default of the patch deck writer) | 2 and 3 slabs, 4 boxes | slabs only; `rcb` not timed |
| the beam followed as rays over a free surface on a cut mesh (ADR 0066) | `beam_heat_source absorptivity_model = rays` in a decomposed deck; every part gathers the phase field of the whole mesh each step (8 bytes per element) and repeats the trace on its host processor | free-surface track on 3 ranks against the single run, fields equal to $10^{-9}$ (`test_the_beam_followed_as_rays_does_not_depend_on_the_cut`) | single card only: the trace adds 3 to 14 % to a track of 84,000 elements (Radeon host; process report section 6.18); not timed on several cards |
| a rank on the CPU | an entry `cpu` in `rank_devices` | unit test | workstation rows of Table 9 |
| card selection on a shared machine | `pinnacle lpbf gpus --free <GB> --most <N>` (reads `nvidia-smi` or `rocm-smi`), `scripts/gpu_free.py` | not covered by a named test | not measured |
| progress of a run | `progress_every`, `progress_file`: a JSON line per N steps from rank 0 with the numbers of the whole mesh | single run (`test_progress_lines`) | used to follow all 56 decks of run set H200-B (single card each) |
| checkpoints and restart | `checkpoint_every`, `checkpoint_file` (one file per part, `.rankN`), `restart_file` (same deck, mesh, number of ranks and partition) | single run (`test_restart_from_a_checkpoint_gives_the_uninterrupted_run`); no test restarts a cut run | not measured |
| recovery from a non-finite state | `recover_nonfinite`, `recover_every`, `recover_limits`, `max_recoveries` | single run (`test_an_unstable_step_is_halved_from_a_kept_state`) | 0, 1 and 1 recoveries in the three keyhole patches of run set H200-B (single card each) |
| frames reduced on the rank that made them | `snapshot_filter` | unit test | wide column on 4 x A100 |
| float32 for the explicit process decks (with grains since PINNACLE 39a265b, branch `bugfix/multi-gpu-resolution`) | `[Global] precision = float32` | pool depth and width equal to $10^{-5}$ against float64 on a 20 um track (workstation, ledger `lpbf-window-float32`); a cut patch with grains on two ranks against float64 (unit test); 150 steps of a 5 um patch with 30 order parameters on four cards (section 4.7) | 112 s against 188 s on the workstation CPU; on four A10G cards 1.26 against 1.89 s per step and 8.5 against 16.6 GB per card (section 4.7). No whole run on a GPU |
| an idle step in the dwells of a layer build (ADR 0067; PINNACLE eae61e3, branch `bugfix/multi-gpu-resolution`, pull request 30; off unless asked for) | `idle_step`, `idle_variables`, `idle_rest_variables`, `idle_service` of `pf_fem_explicit`; `pinnacle lpbf deck patch --idle-step` | one and two ranks take the same steps and give the same fields (`test_idle_steps_after_the_track_on_one_and_two_ranks`); refused with a device pool | CPU only (section 4.8); no card |
| device pool: one process, several cards | `[Global] devices = 'cuda:0 cuda:1 ...'` or `num_gpus = N` | pooled against single device for the explicit element loop, three network classes, crystal plasticity | 4 x A10G (Table 10): no gain |
| one deck per card | separate `pinnacle run --device cuda:N` processes | not applicable | 4 x A10G (Table 11), 8 x H200 (run set H200-B) |
| several nodes | transport `mpi` of `gpumpi` | not tested | not measured |

`cuda:N` addresses NVIDIA cards and, in a ROCm build of PyTorch, AMD cards (`rocm:N`,
`hip:N` are accepted). `devices` and `rank_devices` are not used together.

## 2. Design

### 2.1 The model

Every element belongs to exactly one part. A part holds its elements and all nodes they
touch, numbered locally; a node on a cut exists in every part that touches it. An
element loop on part $p$ gives, at such a node, the contribution of that part's elements
only, $R_i^{(p)}$ and $M_i^{(p)}$. The parts exchange these values and add them,

$$R_i = \sum_p R_i^{(p)}, \qquad M_i = \sum_p M_i^{(p)}, \qquad
u_i^{n+1} = u_i^n - \Delta t\,R_i/M_i ,$$

in the order of the part numbers on every part, so that every copy of a shared node
holds the same number bit for bit and receives the same update. Only the nodes on the
cuts travel: a surface against a volume.

This is the structure of the MPI codes: one rank per GPU, each rank owns a subdomain
with the nodes it shares with its neighbors, and the ranks exchange only those values.
PyTorch plays the role of the portability layer (the same kernels run on CUDA, ROCm and
the CPU); `gpumpi` is the exchange half. Web pages and preprints read for this
comparison on 2026-11-26 (they are not entries of `bib/references.bib`, and no result
depends on them): Kokkos "Multi-GPU Support"
<https://kokkos.org/kokkos-core-wiki/API/core/MultiGPUSupport.html>; LAMMPS forum, one
rank per GPU <https://matsci.org/t/cores-and-gpus-with-kokkos-and-cuda/26452>; MOOSE
framework requirements <https://mooseframework.inl.gov/sqa/framework_srs.html>; PyTorch
forum, one process per GPU
<https://discuss.pytorch.org/t/cuda-context-size-per-process/79976>.

### 2.2 The library `gpumpi`

A second package of the PINNACLE repository (`src/gpumpi/`) that depends on NumPy only
and imports nothing from PINNACLE.

| piece | what it does |
|---|---|
| `run(function, devices=...)` | starts the ranks, gives each a communicator and a device, returns their results; a rank that fails stops the run with its traceback |
| transports | `process`: one Python process per rank on one machine, joined by pipes (nothing to install); `thread`: ranks as threads, for tests; `mpi`: the ranks of an `mpiexec` run through `mpi4py`, for several nodes |
| device isolation | `CUDA_VISIBLE_DEVICES`, `HIP_VISIBLE_DEVICES` and `ROCR_VISIBLE_DEVICES` are set before the code of a rank loads: each process sees one card, as `cuda:0` |
| `Comm` | `send`, `recv`, `exchange`, `bcast`, `gather`, `scatter`, `allreduce`, `barrier`, close to the lower-case interface of `mpi4py`; sends never block (a sender thread on pipes, `isend` on MPI), so neighbors cannot deadlock; reductions add in rank order |
| `partition_slabs`, `partition_rcb` | element parts as slices along one axis or by recursive coordinate bisection, balanced by count or weight, cut between layers of elements |
| `decompose`, `Part` | parts with local numbering, the owner of every node, the shared nodes per neighbor in a common order |
| `HaloExchange` | `add` (the sum of section 2.1), `copy_from_owner`, sums and extremes over the whole mesh, for NumPy, PyTorch, CuPy and JAX arrays on any device; only the shared rows are moved to the host and sent |
| `cg`, `bicgstab`, `gmres` | Krylov solvers for a linear system that lives in parts: the caller gives the action of its part's operator and a right-hand side that is complete at the shared nodes; inner products count every node once |
| `Jacobi`, `InteriorSolve` | preconditioners: the assembled diagonal; an exact solve of the nodes only one part holds (SciPy sparse LU on the host) with the diagonal on the cuts |

### 2.3 How PINNACLE uses it

1. Rank 0 builds the mesh of the deck, cuts it and sends every rank its part as a mesh
   that keeps the node, side and element sets of the whole mesh.
2. Every rank builds the unchanged deck on its part as an ordinary problem on its own
   device. Kernels, materials, boundary conditions and the backend do not know about
   the decomposition.
3. **One hook.** Components that sum element contributions into nodal arrays carry an
   attribute `interface` and call `interface.add(array)` after the sum: the explicit
   executioner for the lumped mass, the nodal volume, the residual of every row and
   sub-step (in sorted order of the rows), the loads and the projected gradients; the
   process state for the lumped mass of the deposited material and for the powder it
   holds under a free surface. A measure of the whole mesh that a kernel needs is taken
   over all parts.
4. **Random draws are properties of the whole mesh.** The nucleation service draws the
   site, its critical undercooling and its order parameter for every node of the whole
   mesh in the order of the node numbers; a part takes the rows of its nodes. The
   packing of the powder and the release of the pore tracers are drawn by the element
   number in the whole mesh. A site fires in the part that owns its node; the parts
   share the fired sites every step and each applies the seeds that reach into it.
5. **Services gather at the end.** The process state sends its element records and
   series frames to the first rank, which writes the files of a single run; the defect,
   cracking and grain-statistics reports are made there, and the run-end reports of the
   services are returned (`services`, `decomposed_summary.json`). During the run the
   pool measures are reduced over the parts every step and written to the progress
   line.
6. **Stress stage.** The Newton solver completes the residual across the cuts, takes
   its norms over the whole mesh, and solves the linear system by GMRES over the parts
   with `InteriorSolve`; the line search probes the completed residual. A constitutive
   update that gives up at one quadrature point is raised on all parts: parts that had
   committed return to the accepted state, and all cut the load step back together.
   Reaction forces and the mean stress and strain of a step are reduced over the parts.
7. The fields of all ranks are merged on rank 0 in the node and element numbering of
   the whole mesh, in the array shapes of a single run (`decomposed_fields.npz`).

**The device pool** (`devices`, ADR 0050, 0051, 0053) is the other path: one process
splits the element loop of the explicit executioner `pf_fem_explicit`, the forward pass
of a network over its batch of points, and the batched evaluation of the
crystal-plasticity law over the devices of one node. The first entry of `devices` leads
and holds the whole mesh. Not on the pool: sparse linear solves, the host-side part of
the implicit slip update, the implicit block executioner `pf_fem_transient`, the J2 and
`kalidindi` materials, and any evaluation inside a differentiation graph of the
constitutive law.

## 3. Verification

Tier 1 (regression) and tier 2 (independent numerical agreement: the cut run against
the single run of the same deck; the solvers against a direct solution). The agreement
is implementation consistency, not physical validity: both runs are the same model.

**Table 2.** Unit tests of PINNACLE `master` at 4dfa958 (collected with
`pytest --collect-only`; 70 tests in the five files, and two in component test files).
Branch `bugfix/multi-gpu-resolution` at 39a265b adds two tests to `test_decomposed.py`
(a free-surface patch with grains in float32 against float64 on two ranks; the warning
for ranks on a GPU without named cards) and two to component test files (the division
guard in float32; grain statistics of a region without grains). At eae61e3 it adds one
more to `test_decomposed.py` (the idle step on one and two ranks) and one to the tests
of the deck writer (sizes fitted to a coarse element; the idle step written on
request, with its bound for grains). The whole suite at eae61e3: 4,526 passed, 69 skipped, 0 failed.

| file | tests | what is checked |
|---|---|---|
| `tests/unit/gpumpi/test_gpumpi.py` | 27 | the library imports nothing from PINNACLE; ranks get their number and device on threads and on processes; devices are dealt out and isolated; exchange of messages larger than a pipe buffer in rings of two and three ranks; tags and collectives; a failing rank stops the run with its traceback; balanced partitions cut between layers; local numbering, every node owned once, shared sets in a common order; the interface sum equals the assembly of the whole mesh (NumPy and PyTorch); `cg`, `bicgstab`, `gmres` with and without preconditioner against the direct solution |
| `tests/unit/parallel/test_decomposed.py` | 21 | a rank placed on the CPU computes there; a restricted mesh keeps the sets of the whole mesh; conduction track on 2 and 3 slabs and 4 boxes; track with flow on 4 ranks; heat of layers on 3 ranks; processes give the same as threads; refusals; grains and nucleation do not depend on the cut; service reports and files equal those of the single run; stress stage on two ranks; lattice rotation of two ranks; a failed state commit returns every rank to the accepted state; a failed iterated pass cuts every rank back; ranks raise one class of error; frame filter on every rank; grain deck on processes; pore tracers do not depend on the cut; the beam followed as rays does not depend on the cut; a free surface over powder on two ranks equals one rank (fields, melted state, melt count) |
| `tests/unit/framework/test_device_pool.py` | 10 | devices resolved from the `[Global]` block; the first pool device leads and the runner builds there; partition and map of the pool; moving beam, grains under a track and existing explicit decks on a pool equal one device |
| `tests/unit/framework/test_device_pool_mechanics.py` | 4 | pooled crystal plasticity equals the single device (two state updates); refusal inside a differentiation graph; replicas |
| `tests/unit/framework/test_device_pool_networks.py` | 8 | pooled forward pass equals the single-device pass for three network classes; small batches stay on the first device; Adam training identical with and without the pool |
| `tests/unit/components/test_additive_grain_statistics.py` | 1 of the file | `grain_statistics` reports the same on one part and on two |
| `tests/unit/components/test_additive_lpbf_decks.py` | 2 of the file | the patch deck writer writes `ranks` and `partition = rcb`; `pinnacle run --rank-devices` and `--set` change the deck that runs |

The whole PINNACLE suite of `master` at 0fcf179 collects 4,587 tests; on the
workstation (CPU, eight shards) 4,519 passed, 68 were skipped and none failed (run
ledger `pinnacle-suite-0fcf179`). At 4dfa958 the suite has one test more (a free-surface
patch over powder on two ranks against one); `test_decomposed.py` was run there (21
passed, ledger `pinnacle-decomposed-4dfa958`), the whole suite was not repeated.

**Table 3.** The cut run against the single run of the same deck (run ledger rows
`lpbf-hardware-decomposed-host`, `lpbf-hardware-decomposed`, `lpbf-decomposed-chain-checks`,
`lpbf-column-wide-smoke`, `lpbf-hardware-chain-parts`; run set H200-A for the last row).

| case | run set | parts | largest difference |
|---|---|---|---|
| conduction track, track with flow, heat of a layered build | workstation CPU | 2 to 4 | relative $3\times10^{-16}$ to $10^{-14}$ |
| two layers with grains and nucleation | workstation CPU | 3 | $2\times10^{-14}$; 35 nucleation events in both |
| stress after the track (240 elements, line search, 4 cut-backs, 12 increments) | workstation CPU | 2 | displacement $2\times10^{-10}$, stress $6\times10^{-9}$ (relative); the same Newton iterations and cut-backs |
| polycrystal tensile cube (216 elements, implicit slip update, 19 cut-backs, 55 increments) | workstation CPU | 3 | $2\times10^{-13}$ / $10^{-12}$; the same increments |
| the same cube at 4,096 elements, 2 load steps | workstation CPU | 4 processes | $10^{-11}$ / $2\times10^{-11}$ |
| track with flow, 73,500 elements | Radeon host, the card named twice | 2 | run completes, 3.1 GB of host memory against 1.6 GB |
| build column with flow and 30 grain fields, 129,600 elements, 60 steps | Radeon host, the card named twice | 2 | temperature and grain fields identical (as stored, float32) |
| track with flow, 588,000 elements, 60 steps | A100 | 2 and 4 | temperature identical, velocity $1.5\times10^{-16}$ m/s of 0.65 m/s, pressure $10^{-19}$ Pa (as stored, float32) |
| wide build column with flow and 30 grain fields, 518,400 elements, 60 steps | A100 | 4 | temperature $8\times10^{-12}$ K, grain fields $2\times10^{-15}$, velocity $2\times10^{-14}$ m/s, pressure $2\times10^{-9}$ Pa (float64) |
| tensile cube, 4,096 elements, 2 load steps | A100 | 4 | stress 0.04 Pa of 1.1 GPa |
| free-surface deck, two ranks against one | H200-A | 2 | "the single-rank result exactly" (statement of the source, no number given) |

The differences of the stress stage are at the tolerance of the linear solve ($10^{-8}$
on the residual).

**The device pool** on the Radeon host, with the one GPU named twice and with the CPU:

| path | check | time, single / pooled |
|---|---|---|
| explicit element loop | field equal to $4\times10^{-15}$ | 13.1 s / 14.7 s and 18.6 s |
| network forward pass (three network classes; 200,000 points, second derivatives) | outputs, input derivatives, parameter gradients and ten optimizer steps equal; loss equal to 16 digits | 23.8 s / 24.1 s and 34.8 s for 20 steps |
| crystal-plasticity points (implicit and explicit state update) | stress, displacement and plastic strain equal to $2\times10^{-13}$ | 16.3 s / 17.9 s and 26.1 s |

On four A10G cards one, two and four pooled cards give the same final temperature
(difference 0.0 K). On six example decks trained with and without a two-slot pool, three
agree to $10^{-11}$ or better; the other three differ by as much as the same decks
differ between one and eight threads on one device (round-off amplified by the
optimizer).

## 4. Timing

The time per step of the cloud runs is the difference of two runs with different step
counts, which removes the start of the processes and the set-up. The H200 times per step
are timing probes of 200 to 1,000 steps (source of run set H200-A).

### 4.1 Decomposed runs on four A100 cards

**Table 4.** The track with flow at 5 um (588,000 elements), slabs along the scan
direction, runs of 20 and 60 steps (`scripts/modal_multigpu.py::cut`).

| run | elements per process | per step (s) | factor | device memory per process (GB) | whole process, 60 steps (s) | host memory, all processes (GB) |
|---|---|---|---|---|---|---|
| one process, one card | 588,000 | 0.730 | 1 | not recorded | 97 | 7 |
| 2 ranks, 2 cards | 294,000 | 0.380 | 1.92 | 2.9 | 56 | 11 |
| 4 ranks, 4 cards | 147,000 | 0.205 | 3.56 | 1.45 | 36 | 17 |

**Table 5.** The grain field and the stress stage (`scripts/modal_multigpu.py::chain`).
Grains: the wide build column of Part V (section 8.3 there) at 10 um, with flow and 30
grain fields, 518,400 elements, runs of 20 and 60 steps. Stress: the polycrystal tensile
cube, two load steps.

| case | one process, one card | four parts, four cards | factor |
|---|---|---|---|
| column with flow and grains, per step (s) | 1.561 | 0.414 | 3.77 |
| the same, set-up and 20 steps (s) | 310 | 82 | 3.8 |
| tensile cube, 4,096 elements, two load steps (s) | 83.6 | 22.4 | 3.7 |
| tensile cube, 13,824 elements, two load steps (s) | not run | 105 | |

- **The exchange is small.** In the flow track a part with two neighbors shares 8,662
  of its 155,916 nodes and sends 130 kB per exchange, nine exchanges per step. Of the
  factor 4.1 without any exchange (Table 11), 3.56 remain.
- **The fixed cost shrinks less.** Building the operators takes 46 s for the whole flow
  track on one card and 13 s per rank on four, but starting the processes and loading
  PyTorch costs about 10 s whatever the number of ranks, so a run of 60 steps gains a
  factor 2.7. A production run of thousands of steps sees the per-step factor.

### 4.2 Decomposed runs on eight H200 cards (run set H200-A)

**Table 6.** The 12-layer reference box (600 x 600 um, 180 um plate, 12 layers of 40 um,
five tracks of 440 um per layer) at 5 um with a free surface and grains, 2,044,800
elements, slabs. Factor and rate are derived here from the reported times.

| cards | per step (s) | factor | time per element, step and card (us) |
|---|---|---|---|
| 1 | 7.09 | 1 | 3.47 |
| 4 | 1.73 | 4.10 | 3.38 |
| 8 | 0.79 | 8.97 | 3.09 |

**Table 7.** Decks of the same box on eight cards (`full_build_cost.csv`). None was run
to its end; the days are the time per step times the number of steps.

| deck | elements | step (us) | steps | per step on 8 cards (s) | device memory | days |
|---|---|---|---|---|---|---|
| 5 um, free surface with grains | 2,044,800 | 0.125 | 1,052,000 | 0.79 | 10.0 GB per card | 9.7 |
| 5 um, flow under a flat surface | 1,900,800 | 0.125 | 1,052,000 | 0.91 | 9.5 GB per card | 11.1 |
| 5 um, conduction | 1,900,800 | 0.625 | 210,400 | 0.76 | 8.8 GB per card | 1.9 |
| 2 um, free surface with grains | 31,950,000 | 0.02 | 6,575,000 | 12.41 (estimate of the source) | 1.25 TB in all (estimate) | 945 |
| 2 um, conduction | 29,700,000 | 0.1 | 1,315,000 | 11.92 (estimate of the source) | 1.10 TB in all (estimate) | 181 |

![Figure 1](../../figures/lpbf/window_cost.png)

**Figure 1.** Left: speed-up of the 5 um free-surface deck on one, four and eight H200
cards (Table 6). Right: days for the 12-layer box (Table 7). Drawn by
`scripts/lpbf_window_study.py figures`.

- **Eight cards give 9.0 times one card, four give 4.1.** A factor above the number of
  cards says the single-card run of two million elements is slowed by its own memory
  traffic, not that eight cards are better than ideal.
- **The four-card factor is higher than on the A100 node** (4.1 against 3.56 to 3.77).
  The decks, the cards and the state of PINNACLE differ; the two are not a comparison
  of the cards.
- **Exchange.** One-dimensional slabs, two neighbors per rank; one rank sent 12 GB in
  1,000 steps.
- **The 2 um conduction deck ran out of memory** at 142 GB per card on eight cards.
- The runs of this set wrote nothing until they ended. Progress lines and checkpoints
  per part exist since ADR 0062 (Table 1); a cut run on the H200 machine with them was
  not measured.

### 4.3 One deck per card

**Table 8.** Single-card runs of the patch decks, float64.

| deck | elements | run set | wall time | per step |
|---|---|---|---|---|
| 28 free-surface tracks (seven NIST tracks, four absorptivity settings) | 84,000 to 123,480 | H200-B | 279 to 604 s each | |
| 20 free-surface patches with grains and pores, plate 200 um | 122,400 to 133,200 | H200-B | 2.2 to 7.4 h each, 72.5 card-hours | |
| 3 keyhole patches, plate 400 um | 205,200 | H200-B | 12.1, 18.8, 16.2 h | |
| 5 conduction patches | 115,200 | H200-B | 8 to 17 min each | |
| free-surface patch at the Watring point, even bed (`f_watring_bc1.i`) | 122,400 | H200-B | 2.5 h | |
| the same deck, even bed (ledger `lpbf-followup-bc1-even-master`) | 122,400 | Radeon host, 0fcf179 | 30,015 s (8.3 h) | 1.1 s |
| the same deck with `packing_spread = 0.1` (ledger `lpbf-followup-bc1-spread`, `lpbf-followup-bc1-spread-master`) | 122,400 | Radeon host, 2962e03 and 0fcf179 | 29,899 s and 29,896 s (8.3 h) | 1.1 s (first 1,000 steps: 1,095 s) |
| free-surface patch at the reference point on a 470 um plate (`f_amb_deep.i`, ledger `lpbf-followup-amb-deep`) | 230,400 | Radeon host, 2962e03 | 74,639 s (20.7 h), 35,000 steps | 2.1 s |

- **56 decks on eight cards in about 125 card-hours** (run set H200-B; the sum of the
  wall times of its tables, Part V report, Table 44), one deck per card, all to return
  code 0. The progress lines were used to follow all of them;
  restart from a checkpoint and decomposed runs were not used.
- **One H200 card against the Radeon card:** 2.5 h against 8.3 h for the Watring patch.
  The deck is the same (even bed); the state of PINNACLE differs and the H200
  cards were shared, so the factor of 3.3 is an indication, not a measurement of the
  cards.
- For a study of many decks of 0.1 to 0.4 million elements, one deck per card is the
  use of several cards that costs nothing in efficiency (Table 11).

### 4.4 Other decomposed timings

**Table 9.** Small cases.

| case | run set | single | parts |
|---|---|---|---|
| track with flow, 73,500 elements, 40 steps | Radeon host, the card named twice | 16 s | 14 s (2 ranks) |
| column with flow and grains, 129,600 elements, 60 steps | Radeon host, the card named twice | 69 s | 62 s (2 ranks) |
| stress after the track, 240 elements | workstation CPU | 214 s | 158 s (2 ranks, threads) |
| tensile cube, 216 elements, 55 increments | workstation CPU | 134 s | 126 s (3 ranks, threads) |
| tensile cube, 4,096 elements, 2 load steps | workstation CPU | 72 s (4 threads, direct solve) | 32 s (4 processes of 4 threads) |

The workstation rows are not scaling measurements: the single run of the cube used 4
threads and the four processes 4 threads each. They show that the iterative solve of
the stress stage is not slower than the direct one at these sizes.

### 4.5 The device pool and separate processes on four A10G cards

The case is the single track with melt-pool flow of Part V (section 6.5 there) on finer
meshes, run for a fixed number of steps.

**Table 10.** Explicit executioner with the device pool on one, two and four cards
(`scripts/modal_multigpu.py::main`).

| case | 1 GPU | 2 GPUs | 4 GPUs |
|---|---|---|---|
| 5 um, 588,000 elements: wall time of 200 steps (s) | 306 | 358 | 279 |
| the same, 100 steps (s), two series | 169, 169 | 192, 191 | 149, 146 |
| per step, from the difference of 200 and 100 steps (s) | 1.37 | 1.66 | 1.30 |
| element loop on the devices, per step (profile of 30 steps) (s) | 0.71 | | 0.49 |
| services and bookkeeping on the host, per step (s) | about 0.7 | | about 0.8 |
| 3.5 um, 1,720,000 elements: per step in the solver, split part (s) | 2.1 | | 1.7 |

**Table 11.** Separate processes without exchange, 5 um mesh, runs of 40 and 120 steps
(`scripts/modal_multigpu.py::split`): the whole mesh on one card, a quarter of the
elements on one card alone, and four such quarters at the same time.

| run | elements per process | wall time of 40 / 120 steps (s) | per step (s) |
|---|---|---|---|
| whole mesh, one process, one card | 588,000 | 107.3 / 207.7 | 1.255 |
| a quarter, one process, one card, alone | 147,000 | 27.2 / 51.7 | 0.306 |
| four quarters at the same time, one process per card (slowest) | 147,000 | 27.8 / 52.0 | 0.303 |

- **The pool does not shorten this solver.** Four cards change the wall time by $-9$ to
  $-14$ %, two cards by $+13$ to $+17$ %. The part of a step that is split gains a
  factor 1.4 on four cards at 588,000 elements and 1.2 at 1.7 million.
- **About half of a step is serial work on the host**, which no number of cards
  shortens. A larger share of CPU for the container changes nothing; assembling the
  nodal residual on each card changes nothing.
- **Mechanics on the pool.** The polycrystal tensile cube at 4,096 elements (32,768
  points, three load steps) takes 141, 143 and 142 s on one, two and four cards.
- **Four processes on four cards do not disturb each other.** All elements advance one
  step in 0.30 s in place of 1.26 s, a factor 4.1: the floor of a decomposed run before
  the cost of its exchange, and the efficiency of one deck per card.
- A plain loop of large tensor operations on four cards from four threads of one
  container reaches a factor 2.6 over the same work done one card after another
  (`scripts/modal_multigpu.py::check`): the limit of the pool is the single Python
  process, not the cards.

### 4.6 Rate for planning

| quantity | value | from |
|---|---|---|
| column with flow and 30 grain fields, per element, step and card | 3.2 us | A100, 129,600 elements per card (Table 5) |
| free-surface deck with grains, per element, step and card | 3.1 to 3.5 us | H200-A, 255,600 to 2,044,800 elements per card (Table 6) |
| free-surface patch with grains and pores, one card | 9.0 us at 122,400 elements; 9.2 us at 230,400 | Radeon host (Table 8) |

The H200 rate holds from 0.26 to 2.0 million elements per card. The rates of different
rows are of different decks.

### 4.7 Float32 on cut free-surface decks (four A10G cards)

Up to PINNACLE 4dfa958 a deck with grain order parameters failed in float32 within its
first two steps, on one card and on several, at every element size (reported for run
set H200-C below: the 5 um patch with 30 order parameters non-finite after four
recoveries at 41 ns, the 12-layer box at its first step). The cause was not the
precision of the arithmetic: divisions by a norm were guarded by adding $10^{-300}$,
which is zero in float32, so the selection factor of the grains was 0/0 wherever the
temperature gradient is exactly zero, which is everywhere at the start of a run. Fixed
in PINNACLE 39a265b (branch `bugfix/multi-gpu-resolution`); float64 results do not
change. The decks below were then run for a fixed number of steps on four A10G cards,
one part of the mesh per card (`scripts/modal_float32_smoke.py`; ledger
`lpbf-hardware-float32`; `data/lpbf/hardware/float32_a10g.csv`). No case was run to
its end.

**Table 12.** Float32 against float64 after the fix, decks of PINNACLE's deck writer at
285 W and 960 mm/s. Memory: the largest value of `nvidia-smi` per card.

| deck | elements | cards | precision | steps | recoveries | s per step | memory per card (GB) | peak temperature (K) | liquid elements |
|---|---|---|---|---|---|---|---|---|---|
| free-surface patch at 5 um, 30 order parameters, powder of packing 0.6 (one layer, two tracks of 200 um) | 1,267,200 | 4 | float32 | 150 | 0 | 1.26 | 8.5 | 3931.01 | 2,686 |
| the same | 1,267,200 | 4 | float64 | 150 | 0 | 1.89 | 16.6 | 3930.82 | 2,686 |
| 12-layer box at 5 um, 30 order parameters (600 x 600 um, plate 180 um, five tracks of 440 um per layer) | 2,044,800 | 4 | float32 | 40 | 0 | 2.05 | 13.5 | 3866.43 | 808 |
| free-surface track at 10 um, no grains | 84,000 | 1 | float32 | 1,500 | 0 | 0.18 | 0.8 | 2200.29 | 2,782 |

- **Float32 takes the steps of float64.** No step was halved in any run; pool volume
  and pool depth of the patch are equal in the two precisions and the peak temperature
  differs by 0.19 K. The grain count of the end report is 22 against 23 and the Taylor
  factor 2.973 against 2.979 after 150 steps (33 us; almost nothing has frozen).
- **Float32 halves the device memory and takes two thirds of the time** on these cards:
  27 against 52 kB per element and 4.0 against 6.0 us per element, step and card.
- **The 12-layer box starts in float32** on four cards of 24 GB (26 kB per element).
  In float64 it would need about 26 GB per card and was not tried. Only its first 40
  steps were run: this is a check that the deck starts, not a result of the build.
- **The track without grains** took 1,500 steps (0.79 ms) without a recovery. For the
  same writer deck run set H200-C reports two halvings before the fix. The run before
  the fix was not repeated here, so the fix is the likely, not the shown, reason.
- **What float32 still does differently.** In material the pool never heats, a rise of
  the temperature of $10^{-6}$ K on 353 K is below the resolution of float32. The
  selection factor of the grains then sees no direction of the gradient where float64
  sees one, and the order parameters of the cold plate differ (up to 0.07 after 35
  steps of a 20 um patch, against 0.002 in heated material; PINNACLE unit test). The
  effect on a grain structure after a whole build was not measured.
- **Not done:** a run to the end in float32, pool sizes and grain statistics of a
  finished patch against float64, the H200 cards, and the 2 um box. Its memory in
  float32 is half of the 1.08 TB the source gives for float64 (derived, not run), and
  its number of steps does not change with the precision.
- **A trap found on the way.** `ranks = 4` in a deck without `rank_devices` puts every
  part on the one card the deck names; the first attempt here ran out of memory on
  card 0 for that reason. PINNACLE 39a265b warns in this case.

### 4.8 An idle step in the dwells (CPU check, no card)

A layer build spends most of its simulated time between tracks and layers, where the
beam is off and nothing is liquid. Up to PINNACLE efd987a the explicit executioner had
one step for the whole run, which the free surface sets (0.219 us at 5 um), so a deck
could not take the dwell faster. PINNACLE eae61e3 (ADR 0067, branch
`bugfix/multi-gpu-resolution`, pull request 30) adds an idle step that a deck asks for.
While the beam is off and no element of the whole mesh is at or above the solidus, the
run takes `idle_step`, does not advance the variables named in `idle_variables` and
holds those of `idle_rest_variables` at zero. The writer names velocity, pressure and
the phase field of the surface, puts the velocity at rest, and sets the conduction
step (0.639 us at 5 um; with grains at most 5 us, the limit of the order parameters,
which binds above 14 um). The step returns to the deck's `dt` so that the next track
starts at its time. It is off by default; `pinnacle lpbf deck patch --idle-step` writes
it. It runs on a cut mesh (the count is the sum over the parts) and is refused with a
device pool.

Measured on the workstation CPU with the NumPy backend in float64, a free-surface patch
at 20 um (IN718, 200 W, 960 mm/s, powder of packing 0.6, two tracks of 120 um per
layer, no grains; `scripts/idle_step_check.py`; ledger `lpbf-idle-step-check`):

- **Two layers to the end (until the last layer is solid):** 5,206 steps without the
  idle step, 3,405 (234 of them idle) with it: 1.5 times fewer. The wall times, 1,620
  and 978 s, were taken with other runs on the machine and are a rough guide only. The
  run ends at 6.131 against 6.140 ms; 1,445 against 1,446 elements were deposited and
  the metal volume differs by 0.2 %.
- **The result agrees to the error of the longer step.** At the end of the first dwell
  (one layer, 1.12 ms) the temperature differs from the standard run by up to 7.0, 1.7
  and 1.0 K at 0.8, 0.4 and 0.2 of the stable conduction step, and the phase field of
  the surface by up to 0.02 at 7 to 9 of 1,859 nodes. The rest in the phase field is
  the surface of solid material, which still moves a little in the standard run and
  rests in an idle step.
- **The gain is bounded by the time material is above the solidus.** The first dwell of
  1 ms of this patch has only 4 idle steps at 0.8: the pool needs most of it to freeze
  through. Nearly all of the gain comes from the dwell of 3 ms after the layer.
- **A correction.** The first version of the idle step (30a2805, reported in this
  section until 2026-12-09) called the run idle below the liquidus. It then held the
  surface over the mushy zone: 2,537 steps, but up to 83 K and 0.22 in the phase field
  apart after the first dwell, not falling with the idle step. The review of pull
  request 30 found the criterion; the numbers above are with the solidus.
- **What it can give at size (estimate, not run).** In a dwell the step grows by 0.639
  / 0.219 = 2.9 at 5 um and the five flow sub-steps are not taken; while a track is
  scanned or metal is above the solidus nothing changes. It was not measured on a GPU,
  in float32, with grains, or on a build of more than two layers. An implicit thermal
  step for the dwells, which would lift the conduction limit as well, was not built.

The same commit fits the default sizes of the single-track deck writer to whole
elements, so `pinnacle lpbf deck track --element 20e-6` writes a deck (35 x 16 x 21
elements) where it refused before; the decks at 5 and 10 um are unchanged (140 x 60 x
80 and 70 x 30 x 40).

## 5. Memory

**Table 13.** Device and host memory, float64.

| quantity | value | run set |
|---|---|---|
| device memory with flow and 30 grain fields | 36 kB per element: 4.67 GB per part of 129,600 elements; 9.37 GB per part of 259,200 elements | A100 |
| the same | 4.70 GB for 129,600 elements on one part and 2.37 GB each on two parts | Radeon host |
| device memory of the flow track without grains | 2.9 GB per part of 294,000 elements, 1.45 GB per part of 147,000 (about 10 kB per element) | A100 |
| device memory of the free-surface decks | 37 to 40 kB per element; 10.0 GB per card for 2,044,800 elements on eight cards | H200-A |
| a deck that does not fit | 2 um conduction, 29.7 million elements: out of memory at 142 GB per card on eight cards; 1.10 TB needed (estimate of the source) | H200-A |
| host memory of all processes, flow track at 588,000 elements | 7 GB (one process), 11 GB (two ranks), 17 GB (four ranks) | A100 |
| host memory, wide column at 518,400 elements | 22 GB at the peak of a single run followed by four ranks | A100 |
| the same, two ranks | 5.8 GB | Radeon host |
| host memory of the mesh cut | rank 0 holds the whole mesh on the host while it cuts it | by construction |
| frames and series | gathered on rank 0 at the end of a run; with the frame filter of the column script about 3 GB at 518,400 elements, 25 GB at 4.1 million, 50 GB at 8.1 million | estimates of this report |

- The device memory of a part scales with the part: the mesh a machine can hold grows
  with the number of cards. A mesh that exceeds one card was not run.
- The largest deck that ran on several cards has 2,044,800 elements (10.0 GB of 143 GB
  per card). At 37 to 40 kB per element a card of 143 GB holds 3.6 to 3.9 million
  elements of such a deck (derived; not run); the 2 um conduction deck, 3.7 million
  elements per card on eight cards, did not fit.
- `precision = float32` halves the device memory: 27 against 52 kB per element on a
  5 um free-surface patch with 30 order parameters and powder (four A10G cards,
  Table 12).

## 6. The linear solve of the stress stage

Each Newton step of a cut stress run is a GMRES solve over the parts (restart 80,
relative tolerance $10^{-8}$) preconditioned by `InteriorSolve`.

**Table 14.** Iterations.

| system | unknowns | parts | iterations |
|---|---|---|---|
| clamped elastic block, conjugate gradients to $10^{-10}$, `InteriorSolve` | 4,131 | 2 / 4 / 8 | 58 / 90 / 103 |
| the same, `Jacobi` | 4,131 | 2 / 4 / 8 | 161 |
| clamped elastic block, `InteriorSolve` | 28,611 | 2 / 4 / 8 | 85 / 131 / 153 |
| the same, `Jacobi` | 28,611 | 2 / 4 / 8 | 323 |
| tensile cube, crystal plasticity, GMRES per Newton step | 14,739 (4,096 elements) | 4 | 97 (workstation), 130 (A100 run) |
| the same | 46,875 (13,824 elements) | 4 | 164 |

- The count grows with the mesh and with the number of parts. It is slow enough for
  meshes of this size.
- **No coarse space.** For stress runs of millions of unknowns a coarse-space (two-level)
  correction is needed; it is not built.
- The preconditioner factorizes the interior of each part on the host with SciPy; the
  factorization and the triangular solves are host work.
- The stress stage on the H200 machine and on more than four parts of a GPU run was not
  measured.

## 7. Cost of the cloud measurements

Account limit set by the author: 30 US dollars, for checking the capability and its
usefulness. All amounts are metered cost covered by account credits; nothing was billed.
Prices at the time: A10G 1.10, L4 0.80, A100 (40 GB) 2.10 US dollars per card and hour,
CPU about 0.047 per core and hour.

**Table 15.** Cloud runs and their cost (account summary before and after).

| measurement | node | account summary (USD) | cost (USD) | of which lost |
|---|---|---|---|---|
| device pool (Table 10; seven runs, among them the repeats with a larger CPU share, with assembly per card and with the profiler) | 4 x A10G | to 4.28 | 4.28 | none |
| one process per card (Table 11) | 4 x A10G | 4.28 to 5.41 | 1.13 | none |
| decomposed flow track (Table 4) | 4 x A100 | 5.41 to 15.63 | 10.2 | about 6.8: one run killed for memory in the comparison step of the test script and restarted by the platform; one run stopped at the same step after five of its six runs; the third run is the result |
| grain field and stress stage (Table 5) | 4 x A100 | 15.63 to 19.66 | 4.0 | about 2: one attempt with a memory-hungry grain set-up was stopped |
| float32 on cut free-surface decks (Table 12; two runs) | 4 x A10G | 19.66 to 22.98 | 3.32 | about 1.2: in the first run the three cut decks ran out of memory on one card, because the cards of the ranks were not named |
| **total** | | | **22.98** | **about 10** |

- A complete measurement of six runs on four A100 cards takes 7 to 19 minutes and costs
  1.5 to 2 US dollars.
- Waiting cost nothing: a container with four A10G cards waited 35 minutes and one with
  four L4 cards 20 minutes without being scheduled.
- The cost of the H200 runs is card time of a shared machine: 45 card-hours for the 92
  runs at 10 um of run set H200-A (sum of the wall times of its tables; Part V report,
  Table 35) and about 125
  card-hours for run set H200-B. No price is attached to it.

## 8. Practice for runs at size

Three faults did not show in the unit tests and showed in the first runs at size. Each
has a test or a guard in PINNACLE and in the scripts of this repository.

| guard | what it prevents |
|---|---|
| a decomposed run returns the array shapes of the single run; the tests and `scripts/lpbf_parts_check.py` compare shapes before values | the difference of a field of shape `(n,)` and one of `(n, 1)` broadcasts to n x n: a cloud container was killed for memory and the Radeon host was unresponsive for 45 minutes |
| rows of fields that are advanced together are completed in sorted order; a test runs the grain deck on separate processes | the order of a Python set of names differs from process to process (thread ranks share one hash seed and do not show it) |
| the distance of every node to every grain seed is evaluated in pieces of about 250 MB | 38 GB of host memory within 17 s for 518,400 elements and 4,000 grains |
| `scripts/memory_guard.py` around every run on a shared or small machine; cloud functions with restarts switched off | a run that exhausts the memory of the host; a failed cloud run repeated at cost |
| `pinnacle lpbf gpus --free <GB>` before a run on a shared machine | a rank placed on a card another job has filled |

## 9. Limits and what is not tested

| item | state |
|---|---|
| `mpi` transport of `gpumpi` (several nodes) | written against `mpi4py`; not tested (no MPI on the machines of this study) |
| CuPy and JAX array paths | written against the documented interfaces; not tested (not installed) |
| a mesh that exceeds one card | not run; the largest cut deck used 10 GB of 143 GB per card, and the 2 um deck did not fit on eight cards |
| more than eight cards | not measured |
| `partition = rcb` | gives the single-run fields (4 boxes, unit test); not timed against slabs on a large deck |
| restart of a cut run from its checkpoints | documented (ADR 0062); no test and no run here |
| progress lines and recovery on a cut run | written from rank 0; exercised here only on single-card runs (run set H200-B) |
| `precision = float32` | results equal to $10^{-5}$ on one track on the CPU; with grains it runs since PINNACLE 39a265b and was checked over 150 steps at 5 um on four cards (section 4.7). No whole run on a GPU; the grains of the cold plate differ from float64 (section 4.7); the H200 cards and the 2 um box not run |
| idle step in the dwells (`idle_step`) | agrees with the standard run to 7 K after a dwell at 20 um on the CPU (section 4.8); not measured on a card, in float32, with grains, or on more than two layers; not with a device pool |
| `pinnacle lpbf gpus` | no named test; not measured |
| coarse space for the linear solve of large stress runs | not built |
| periodic boundaries, `pinned_fraction`, noise terms of the explicit executioner | refused or drawn per process on a cut mesh |
| boundary terms that find the boundary from the mesh topology | a cut would count as a boundary; side sets are inherited and work |
| stress stage: predictor and corrector services, gauge strains, element-ordered orientation files, the phase-field fracture coupling, snapshots | not on a cut mesh (orientations given by point file, as in the benchmark decks, work) |
| implicit block executioner `pf_fem_transient`, network executioners | not on a cut mesh; the device pool serves the network forward pass |
| Exodus and VTK output of a cut run | not built; `decomposed_fields.npz`, `decomposed_summary.json` and the files of the gathering services are written |
| services other than the scan path, the process state, the nucleation, the pore tracers, the grain statistics, and the defect and cracking reports | report per part; their files get `.rankN` |
| the mesh cut | on one rank, which holds the whole mesh on the host |
| messages | pickled and passed through the host; no direct GPU-to-GPU path |
| collectives | one message per rank (no tree): meant for the ranks of one to a few nodes |

## 10. Reproduction

```bash
# pick the cards with enough free memory, then run a deck on them
pinnacle lpbf gpus --free 20 --most 4
pinnacle run <deck.i> --rank-devices 'cuda:0 cuda:2 cuda:5 cuda:6' [--set global.partition=rcb]
tail -f <output_dir>/progress.jsonl                       # needs executioner.progress_every
# a patch deck written for four ranks
pinnacle lpbf deck patch --power 285 --speed 960 --spot 77 --hatch 110 --layer 40 \
    --model free_surface --packing 0.6 --grains 30 --pores --ranks 4 -o patch.i
# one deck per card
pinnacle run <deck.i> --device cuda:3 > deck.log 2>&1 &
# a single run against its cut run on any machine: times, differences per field, per-rank statistics
python3 scripts/lpbf_parts_check.py <deck.i> "cuda:0 cuda:1 cuda:2 cuda:3" [key=value ...]
python3 scripts/lpbf_parts_check.py <deck.i> 4 global.use_gpu=false          # four CPU ranks
# under a memory guard
python3 scripts/memory_guard.py <min available GB> <max seconds> <command ...>
# cloud measurements: device pool (Table 10), threads on four cards, processes without exchange (Table 11)
.venv-modal/bin/modal run scripts/modal_multigpu.py --gpu A10G --counts 1,2,4 --steps 200 --mesh 5
.venv-modal/bin/modal run scripts/modal_multigpu.py::check
.venv-modal/bin/modal run scripts/modal_multigpu.py::split
# float32 against float64 on cut free-surface decks (Table 12)
.venv-modal/bin/modal run scripts/modal_float32_smoke.py
# idle step in the dwells (section 4.8; workstation CPU; see docs/reproduce_lpbf.md)
python3.11 scripts/idle_step_check.py base 2 0
python3.11 scripts/idle_step_check.py idle 2 0
# decomposed flow track (Table 4); grain field and stress stage (Table 5)
.venv-modal/bin/modal run scripts/modal_multigpu.py::cut --gpu A100 --steps 20,60
.venv-modal/bin/modal run scripts/modal_multigpu.py::chain
# tables and figure of run set H200-A (Tables 6, 7, Figure 1)
python3 scripts/lpbf_window_study.py tables
python3 scripts/lpbf_window_study.py figures
# tests (PINNACLE checkout)
python3 -m pytest tests/unit/gpumpi tests/unit/parallel tests/unit/framework/test_device_pool*.py
```

The cloud scripts send the PINNACLE source and the decks of this repository to the
provider and run them there; nothing else leaves the machine. The workstation checks of
Table 3 are kept in reduced form as PINNACLE `tests/unit/parallel/test_decomposed.py`.
The H200 run sets are reproduced with the commands of `docs/reproduce_lpbf.md`, sections
14 and 15, on a machine of that kind.

## 11. Conclusions

- One process per card with its own part of the mesh shortens a run and raises the mesh
  a machine can hold; one process that drives several cards does neither.
- With the mesh cut into parts the whole process chain of Part V gives the result of
  the single run, and gains 3.6 to 3.8 times on four A100 cards and 4.1 and 9.0 times
  on four and eight H200 cards, at the device memory of a part per card (36 to 40 kB
  per element in float64).
- For a study of many small decks, one deck per card uses a machine fully: 56 decks in
  about 125 card-hours on eight H200 cards.
- The 5 um box of 12 layers is 10 days on eight H200 cards; the 2 um box does not fit
  and would take years. Memory per element and time per element, not the exchange,
  set that limit.
- Open on the hardware side: a cut run with checkpoints and restart on the target
  machine, `rcb` against slabs, a whole run in float32, the MPI transport, and a coarse
  space for large stress runs.
- The dwells of a layer build can be taken with a larger step since PINNACLE eae61e3
  (3,405 steps in place of 5,206 on a two-layer patch at 20 um on the CPU, 7 K apart
  after a dwell). The gain is bounded by the time the metal needs to freeze through;
  the step is off by default and was not measured on a card.
