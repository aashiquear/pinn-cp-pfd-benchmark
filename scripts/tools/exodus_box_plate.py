#!/usr/bin/env python3
"""Write a stand-in plate mesh (no hole) with the set names of the hexaform plate.

For dry runs of the plate pipelines on a machine without hexaform, and for the
smoke test of ``scripts/pfd_global_local.py``. NOT a study mesh: the plate has no
stress concentrator. One HEX8 through the thickness, a uniform grid in the plane,
origin at 0, node sets ``x-``, ``x+``, ``y-``, ``y+``, ``z-``, ``z+``, ``outer``
(the four in-plane faces) and ``grips`` (``x-`` and ``x+``), element block ``plate``.

Usage: exodus_box_plate.py OUT.e WIDTH HEIGHT THICKNESS NX NY
Needs netCDF4.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np


def write(
    path: Path, width: float, height: float, thickness: float, nx: int, ny: int
) -> None:
    import netCDF4

    xs, ys, zs = (
        np.linspace(0, width, nx + 1),
        np.linspace(0, height, ny + 1),
        (0.0, thickness),
    )
    grid = np.array([(x, y, z) for z in zs for y in ys for x in xs], dtype=float)
    node = lambda i, j, k: k * (ny + 1) * (nx + 1) + j * (nx + 1) + i
    cells = np.array(
        [
            [node(i, j, 0), node(i + 1, j, 0), node(i + 1, j + 1, 0), node(i, j + 1, 0)]
            + [
                node(i, j, 1),
                node(i + 1, j, 1),
                node(i + 1, j + 1, 1),
                node(i, j + 1, 1),
            ]
            for j in range(ny)
            for i in range(nx)
        ],
        dtype=np.int32,
    )
    tol = 1.0e-9 * max(width, height)
    on = lambda axis, value: np.where(np.abs(grid[:, axis] - value) < tol)[0]
    sets = {
        "x-": on(0, 0.0),
        "x+": on(0, width),
        "y-": on(1, 0.0),
        "y+": on(1, height),
        "z-": on(2, 0.0),
        "z+": on(2, thickness),
    }
    sets["outer"] = np.unique(
        np.concatenate([sets[k] for k in ("x-", "x+", "y-", "y+")])
    )
    sets["grips"] = np.unique(np.concatenate([sets["x-"], sets["x+"]]))

    path.parent.mkdir(parents=True, exist_ok=True)
    ds = netCDF4.Dataset(str(path), "w", format="NETCDF3_64BIT_OFFSET")
    try:
        ds.createDimension("len_string", 33)
        ds.createDimension("num_dim", 3)
        ds.createDimension("num_nodes", len(grid))
        ds.createDimension("num_elem", len(cells))
        ds.createDimension("num_el_blk", 1)
        ds.createDimension("num_el_in_blk1", len(cells))
        ds.createDimension("num_nod_per_el1", 8)
        ds.createDimension("num_node_sets", len(sets))
        for axis, name in enumerate(("coordx", "coordy", "coordz")):
            ds.createVariable(name, "f8", ("num_nodes",))[:] = grid[:, axis]
        connect = ds.createVariable(
            "connect1", "i4", ("num_el_in_blk1", "num_nod_per_el1")
        )
        connect.elem_type = "HEX8"
        connect[:] = cells + 1
        ds.createVariable("eb_prop1", "i4", ("num_el_blk",))[:] = [1]
        ds.createVariable("ns_prop1", "i4", ("num_node_sets",))[:] = np.arange(
            1, len(sets) + 1
        )

        def names(variable: str, dimension: str, values: list[str]) -> None:
            var = ds.createVariable(variable, "S1", (dimension, "len_string"))
            data = np.zeros((len(values), 33), dtype="S1")
            for row, value in enumerate(values):
                data[row, : len(value)] = list(value)
            var[:] = data

        names("eb_names", "num_el_blk", ["plate"])
        names("ns_names", "num_node_sets", list(sets))
        for index, nodes in enumerate(sets.values(), start=1):
            ds.createDimension(f"num_nod_ns{index}", len(nodes))
            ds.createVariable(f"node_ns{index}", "i4", (f"num_nod_ns{index}",))[:] = (
                nodes + 1
            )
    finally:
        ds.close()
    print(f"wrote {path}: {len(grid)} nodes, {len(cells)} hex8")


if __name__ == "__main__":
    if len(sys.argv) != 7:
        raise SystemExit(__doc__)
    write(
        Path(sys.argv[1]),
        float(sys.argv[2]),
        float(sys.argv[3]),
        float(sys.argv[4]),
        int(sys.argv[5]),
        int(sys.argv[6]),
    )
