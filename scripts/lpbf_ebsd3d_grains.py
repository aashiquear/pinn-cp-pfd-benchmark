#!/usr/bin/env python3
"""Part V: grain statistics of the NIST 3-D EBSD volume in the convention of the model.

usage: PYTHONPATH=<pinnacle>/src python3.11 scripts/lpbf_ebsd3d_grains.py [ambench-data] [--step N]

Reads the serial-section EBSD volume of NIST AM Bench 2022 (record mds2-2767, leg 9 of
build B8, step 9 of NIST's reconstruction at 2 x 2 x 2.12 um, build coordinates) and
reduces it the way PINNACLE's `grain_statistics` reduces a computed grain field:

1. a grain boundary is a pair of neighbouring voxels with a misorientation (cubic
   symmetry) of 15 degrees or more; a run along a test line is the stretch between two
   boundaries. This is what a run of one order parameter is in the model, where every
   grain has one orientation. (Connected sets of voxels below 15 degrees are also
   formed; in a measured map with orientation gradients they chain into one set that
   holds most of the volume, so they are used only to find the small grains.)
2. connected sets below 212 um3 are not grains: they end the runs of their neighbours and
   give none (`linear_intercept(complete=True, skip=...)` of PINNACLE);
3. mean linear intercepts along X, Y and the build direction over the complete runs (a
   run with a boundary at both ends), in the built material (z > 0);
4. the volume share with a cube axis within 15 degrees of the build direction and the
   volume-weighted full-constraint Taylor factor for tension along it.

`--step N` takes every N-th voxel in X and Y and every N-th in Z first: the same material
seen at a coarser resolution (N = 5: about 10 um, the element size of the patches).

Writes `data/lpbf/in718/k5_ebsd3d_grain_statistics.csv` (provenance: derived from the
NIST record; the volume itself is not in this repository). The texture numbers are taken
voxel by voxel; the Taylor factor is looked up in a table over the crystal direction of
the tensile axis (6,000 directions, checked on the random-texture mean of 3.07).
"""

from __future__ import annotations

import csv
import sys
import time
from pathlib import Path

import h5py
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from pinnacle.postprocess.grain_structure import linear_intercept, taylor_factor

REPO = Path(__file__).resolve().parent.parent
VOLUME = (
    "nist/DATA_AMB2022_01/CHAL-AMB2022-01_mds2-2767/mds2-2767/Reconstructed Data with Analysis/"
    "9 - EBSD_2um_OrientationAnalysis_2deg.dream3d"
)
SPACING = (2.12, 2.0, 2.0)  # z (build direction), y, x in um
Z_ORIGIN = -429.483  # um; z = 0 is nominally the top of the plate
TOLERANCE = 15.0
MIN_VOLUME = 212.0  # um3


def quaternions(euler: np.ndarray) -> np.ndarray:
    """Bunge angles (radians) to unit quaternions (w, x, y, z), float32."""
    p1, p, p2 = euler[..., 0], euler[..., 1], euler[..., 2]
    c, s = np.cos(0.5 * p), np.sin(0.5 * p)
    plus, minus = 0.5 * (p1 + p2), 0.5 * (p1 - p2)
    return np.stack(
        [c * np.cos(plus), s * np.cos(minus), s * np.sin(minus), c * np.sin(plus)],
        axis=-1,
    ).astype(np.float32)


def disorientation_cos_half(q1: np.ndarray, q2: np.ndarray) -> np.ndarray:
    """cos(theta / 2) of the cubic disorientation between two quaternion arrays."""
    w = (
        q1[..., 0] * q2[..., 0]
        + q1[..., 1] * q2[..., 1]
        + q1[..., 2] * q2[..., 2]
        + q1[..., 3] * q2[..., 3]
    )
    x = (
        q1[..., 0] * q2[..., 1]
        - q1[..., 1] * q2[..., 0]
        - q1[..., 2] * q2[..., 3]
        + q1[..., 3] * q2[..., 2]
    )
    y = (
        q1[..., 0] * q2[..., 2]
        + q1[..., 1] * q2[..., 3]
        - q1[..., 2] * q2[..., 0]
        - q1[..., 3] * q2[..., 1]
    )
    z = (
        q1[..., 0] * q2[..., 3]
        - q1[..., 1] * q2[..., 2]
        + q1[..., 2] * q2[..., 1]
        - q1[..., 3] * q2[..., 0]
    )
    a = np.sort(np.abs(np.stack([w, x, y, z], axis=-1)), axis=-1)  # ascending
    return np.maximum(
        a[..., 3],
        np.maximum((a[..., 3] + a[..., 2]) / np.sqrt(2.0), 0.5 * a.sum(axis=-1)),
    )


def reduce(source: Path, step: int) -> dict[str, float]:
    start = time.time()
    with h5py.File(source, "r") as handle:
        cells = handle["DataContainers/EBSDDataContainer/CellData"]
        euler = cells["EulerAngles"][::step, ::step, ::step]
        sample = cells["SampleVoxels"][::step, ::step, ::step, 0] > 0
    spacing = tuple(s * step for s in SPACING)
    shape = sample.shape
    z = Z_ORIGIN + (np.arange(shape[0]) * step + 0.5) * SPACING[0]
    quats = quaternions(euler)
    del euler
    limit = np.cos(np.radians(0.5 * TOLERANCE))
    index = np.arange(sample.size, dtype=np.int64).reshape(shape)
    rows, cols = [], []
    crossing: dict[int, np.ndarray] = {}
    for axis in range(3):
        lead = [slice(None)] * 3
        lag = [slice(None)] * 3
        lead[axis], lag[axis] = slice(1, None), slice(None, -1)
        lead_t, lag_t = tuple(lead), tuple(lag)
        same = sample[lead_t] & sample[lag_t]
        same &= disorientation_cos_half(quats[lead_t], quats[lag_t]) >= limit
        # number the stretches between two boundaries along this axis: a boundary is a
        # pair of neighbours at 15 degrees or more (or the edge of the sample)
        step_up = np.zeros(shape, dtype=np.int32)
        step_up[lead_t] = ~same
        crossing[axis] = np.where(
            sample, np.cumsum(step_up, axis=axis, dtype=np.int32), -1
        )
        del step_up
        rows.append(index[lag_t][same])
        cols.append(index[lead_t][same])
    rows_all, cols_all = np.concatenate(rows), np.concatenate(cols)
    del rows, cols
    graph = coo_matrix(
        (np.ones(rows_all.size, dtype=np.int8), (rows_all, cols_all)),
        shape=(sample.size, sample.size),
    ).tocsr()
    del rows_all, cols_all
    _, label = connected_components(graph, directed=False)
    del graph
    grains = np.where(sample, label.reshape(shape), -1)
    _, compact = np.unique(grains[sample], return_inverse=True)
    grains[sample] = compact
    voxel = spacing[0] * spacing[1] * spacing[2]
    counts = np.bincount(grains[sample])
    volume = counts * voxel
    small = np.zeros(shape, dtype=bool)
    small[sample] = volume[grains[sample]] < MIN_VOLUME
    built = (z > 0.0)[:, None, None] & sample
    axes = [z, np.arange(shape[1]) * spacing[1], np.arange(shape[2]) * spacing[2]]
    out: dict[str, float] = {
        "step": step,
        "voxel_um": spacing[1],
        "voxel_z_um": spacing[0],
    }
    for name, axis in (("x", 2), ("y", 1), ("bd", 0)):
        # the measure of the model: a run ends where the orientation changes by 15 degrees
        # or more along the line; only runs between two such boundaries count
        complete = linear_intercept(
            crossing[axis], axes, axis, built, complete=True, skip=small
        )
        every = linear_intercept(np.where(small, -1, crossing[axis]), axes, axis, built)
        out[f"intercept_complete_{name}_um"] = complete["mean"]
        out[f"runs_complete_{name}"] = complete["intercepts"]
        out[f"intercept_all_{name}_um"] = every["mean"]
        # the same with the connected sets as grains (a set can chain through small steps)
        chained = linear_intercept(grains, axes, axis, built, complete=True, skip=small)
        out[f"intercept_connected_{name}_um"] = chained["mean"]
    # texture of the built material, voxel by voxel: the build direction in crystal
    # components is the third column of the Bunge matrix g
    kept = built & ~small
    q = quats[kept].astype(float)
    w, x, y, zq = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    axis_in_crystal = np.stack(
        [2 * (x * zq - w * y), 2 * (y * zq + w * x), w * w - x * x - y * y + zq * zq],
        axis=1,
    )
    reduced = np.sort(
        np.abs(axis_in_crystal), axis=1
    )  # the direction in the standard triangle
    out["fibre_100"] = float(np.mean(reduced[:, 2] >= np.cos(np.radians(15.0))))
    # The full-constraint Taylor factor for tension along an axis depends on the crystal
    # direction of the axis only: tabulate it over the triangle and look it up
    from scipy.spatial import cKDTree

    n = 6000
    k = np.arange(n) + 0.5
    polar, azimuth = (
        np.arccos(1.0 - k / n),
        np.pi * (1.0 + 5.0**0.5) * k,
    )  # upper half sphere
    table = np.sort(
        np.abs(
            np.stack(
                [
                    np.sin(polar) * np.cos(azimuth),
                    np.sin(polar) * np.sin(azimuth),
                    np.cos(polar),
                ],
                axis=1,
            )
        ),
        axis=1,
    )
    identity = np.eye(3)[None]
    factors = np.array([taylor_factor(identity, c)[0] for c in table])
    out["taylor_random_check"] = float(factors.mean())  # 3.07 for a random texture
    _, nearest = cKDTree(table).query(reduced)
    out["taylor_bd"] = float(factors[nearest].mean())
    ids = grains[kept]
    built_volume = np.bincount(ids, minlength=volume.size) * voxel
    chosen = np.nonzero(built_volume > 0.0)[0]
    out["grains"] = float(chosen.size)
    out["grain_equivalent_diameter_median_um"] = float(
        np.median((6.0 * volume[chosen] / np.pi) ** (1.0 / 3.0))
    )
    out["largest_grain_volume_share"] = float(built_volume.max() / built_volume.sum())
    out["built_volume_mm3"] = float(built.sum() * voxel * 1.0e-9)
    out["small_grain_volume_share"] = float((built & small).sum() / built.sum())
    out["seconds"] = time.time() - start
    return out


def main() -> None:
    args = sys.argv[1:]
    steps = [1, 5]
    if "--step" in args:
        at = args.index("--step")
        steps = [int(args[at + 1])]
        del args[at : at + 2]
    root = Path(args[0]) if args else Path("/mnt/extended/projects/ambench-data")
    rows = []
    for step in steps:
        row = reduce(root / VOLUME, step)
        d = (
            row["intercept_complete_x_um"]
            * row["intercept_complete_y_um"]
            * row["intercept_complete_bd_um"]
        ) ** (1.0 / 3.0)
        row["d_complete_um"] = d
        rows.append(row)
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()})
    if len(steps) > 1:
        path = REPO / "data/lpbf/in718/k5_ebsd3d_grain_statistics.csv"
        with open(path, "w", newline="", encoding="utf-8") as fh:
            fh.write(
                "# k5_ebsd3d_grain_statistics.csv: 15 degree grains of the NIST AM Bench 2022 3-D EBSD volume\n"
                "# (mds2-2767, leg 9, step 9 at 2 x 2 x 2.12 um), built material (z > 0), reduced with the functions of\n"
                "# PINNACLE grain_statistics (complete runs, grains of at least 212 um3); step: every N-th voxel taken.\n"
                "# provenance: derived by scripts/lpbf_ebsd3d_grains.py from the NIST record (not in this repository)\n"
            )
            writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
            writer.writeheader()
            for row in rows:
                writer.writerow(
                    {
                        k: (f"{v:.5g}" if isinstance(v, float) else v)
                        for k, v in row.items()
                    }
                )
        print("wrote", path.relative_to(REPO))


if __name__ == "__main__":
    main()
