#!/usr/bin/env python3
"""Part V: porosity of the NIST AM Bench 2022 leg from its X-ray tomography.

usage: python3.11 scripts/lpbf_xrct_porosity.py [ambench-data]

Reads the tomography stack of record mds2-2767 in build coordinates (leg 9 of build B8,
cubic voxels of 2.0025 um; step 2 of NIST's reconstruction) and counts the enclosed
voids:

1. metal is every voxel brighter than a threshold between the mount (gray value about
   15,000) and the metal (35,000 to 54,000);
2. the sample is the metal with its holes filled (a void connected to the outside
   through the rough surface is not a hole);
3. a pore is a connected set of sample voxels that are not metal; porosity is the pore
   volume over the sample volume, in the built material (z > 0) and in the plate below.

The count is given for three thresholds and three smallest pore sizes, because a pore of
a few voxels is at the limit of the resolution. Writes
`data/lpbf/in718/k5_xrct_porosity.csv` and the pore list `k5_xrct_pores.csv` (provenance:
derived from the NIST record, which is not in this repository).
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import h5py
import numpy as np
from scipy import ndimage

REPO = Path(__file__).resolve().parent.parent
STACK = (
    "nist/DATA_AMB2022_01/CHAL-AMB2022-01_mds2-2767/mds2-2767/Reconstructed Data/"
    "2 - XRCT_stack_BuildCoordSystem.dream3d"
)
VOXEL = 2.0025  # um
Z_ORIGIN = -759.591  # um; z = 0 is nominally the top of the plate


def main() -> None:
    root = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path("/mnt/extended/projects/ambench-data")
    )
    with h5py.File(root / STACK, "r") as handle:
        image = handle["DataContainers/ImageDataContainer/CellData/ImageData"][..., 0]
    z = Z_ORIGIN + (np.arange(image.shape[0]) + 0.5) * VOXEL
    built = z > 0.0
    volume = VOXEL**3
    rows, pores_out = [], []
    for threshold in (25000, 30000, 35000):
        metal = image > threshold
        sample = ndimage.binary_fill_holes(metal)
        void = sample & ~metal
        label, count = ndimage.label(void)
        sizes = np.bincount(label.ravel())[1:]
        heights = (
            ndimage.center_of_mass(void, label, np.arange(1, count + 1))
            if count
            else []
        )
        centre = np.array(heights).reshape(-1, 3)
        height = Z_ORIGIN + (centre[:, 0] + 0.5) * VOXEL
        for region, mask, chosen in (
            ("built (z > 0)", built, height > 0.0),
            ("plate (z < 0)", ~built, height <= 0.0),
        ):
            sample_volume = float(sample[mask].sum()) * volume
            for smallest in (1, 8, 27):
                keep = chosen & (sizes >= smallest)
                pore_volume = float(sizes[keep].sum()) * volume
                diameters = (6.0 * sizes[keep] * volume / np.pi) ** (1.0 / 3.0)
                rows.append(
                    {
                        "threshold": threshold,
                        "region": region,
                        "smallest_pore_voxels": smallest,
                        "sample_volume_mm3": f"{sample_volume * 1e-9:.4f}",
                        "pores": int(keep.sum()),
                        "porosity_pct": f"{100.0 * pore_volume / sample_volume:.5f}",
                        "largest_diameter_um": f"{diameters.max():.1f}"
                        if keep.any()
                        else "",
                        "median_diameter_um": f"{np.median(diameters):.1f}"
                        if keep.any()
                        else "",
                    }
                )
                print(rows[-1])
        if threshold == 30000:
            for k in np.nonzero(sizes >= 8)[0]:
                pores_out.append(
                    {
                        "z_um": f"{height[k]:.1f}",
                        "y_voxel": f"{centre[k, 1]:.1f}",
                        "x_voxel": f"{centre[k, 2]:.1f}",
                        "voxels": int(sizes[k]),
                        "equivalent_diameter_um": f"{(6.0 * sizes[k] * volume / np.pi) ** (1 / 3):.1f}",
                    }
                )
    head = (
        "# {name}: enclosed voids of the X-ray tomography of NIST AM Bench 2022 (mds2-2767, leg 9 of build B8,\n"
        "# voxels of 2.0025 um); provenance: derived by scripts/lpbf_xrct_porosity.py from the NIST record\n"
    )
    for name, table in (
        ("k5_xrct_porosity.csv", rows),
        ("k5_xrct_pores.csv", pores_out),
    ):
        path = REPO / "data/lpbf/in718" / name
        with open(path, "w", newline="", encoding="utf-8") as fh:
            fh.write(head.format(name=name))
            writer = csv.DictWriter(fh, fieldnames=list(table[0]))
            writer.writeheader()
            writer.writerows(table)
        print("wrote", path.relative_to(REPO), len(table))


if __name__ == "__main__":
    main()
