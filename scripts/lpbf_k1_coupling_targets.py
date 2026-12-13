#!/usr/bin/env python3
"""Part V, case K1: measured laser coupling of the AM Bench 2022 single tracks on alloy 718.

usage: python3 scripts/lpbf_k1_coupling_targets.py [folder of NIST record mds2-3842]

NIST record mds2-3842 (Deisenroth, Mekhontsev, Weaver; doi:10.18434/mds2-3842; challenge
AMB2022-03): tracks of 10 mm on bare plates of alloy 718, the reflected laser power
measured with an integrating hemisphere at 100 kHz. "Laser coupling" is the share of the
applied power that is not reflected. Seven conditions, three tracks each. The spot sizes
(D4sigma 76, 110, 131 um) are NOT those of the tracks with cross sections (49, 67, 82 um).

Each file holds the time from the start of the track (ms) and the coupling. Written:
`data/lpbf/in718/k1_laser_coupling.csv` with, per condition, the mean of the coupling
from 2 ms after the start to 1 ms before the end (the steady part), averaged over the
three tracks; the sample standard deviation of the three track means; the mean temporal
standard deviation within a track; and the mean over the first 0.5 ms (the part a
computed track of 0.5 mm covers). provenance: derived. The record is not shipped.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
DEFAULT = Path("/mnt/extended/projects/ambench-data/nist/DATA_AMB2022_03/mds2-3842")
#: line, power (W), speed (mm/s), D4sigma (um): summary.csv of the record
CASES = (
    ("0", 285.0, 960.0, 110.0),
    ("1.1", 285.0, 960.0, 76.0),
    ("1.2", 285.0, 960.0, 131.0),
    ("2.1", 285.0, 1200.0, 110.0),
    ("2.2", 285.0, 800.0, 110.0),
    ("3.1", 325.0, 960.0, 110.0),
    ("3.2", 245.0, 960.0, 110.0),
)


def main() -> None:
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    out = REPO / "data/lpbf/in718/k1_laser_coupling.csv"
    with out.open("w", newline="", encoding="utf-8") as handle:
        handle.write(
            "# k1_laser_coupling.csv: measured laser coupling (share of the applied power not reflected) of single\n"
            "# tracks on bare alloy 718, NIST AM Bench 2022 record mds2-3842 (integrating hemisphere, 100 kHz);\n"
            "# coupling: mean from 2 ms after the start to 1 ms before the end, over three tracks; sd_tracks: sample SD\n"
            "# of the three track means; sd_time: mean SD within a track; coupling_first_half_ms: mean of 0 to 0.5 ms.\n"
            "# provenance: derived by scripts/lpbf_k1_coupling_targets.py from the NIST record (not in this repository)\n"
        )
        writer = csv.writer(handle)
        writer.writerow(
            [
                "line",
                "power_W",
                "speed_mm_s",
                "d4sigma_um",
                "tracks",
                "duration_ms",
                "coupling",
                "sd_tracks",
                "sd_time",
                "coupling_first_half_ms",
            ]
        )
        for line, power, speed, spot in CASES:
            means, spreads, early, duration = [], [], [], 0.0
            for repeat in (1, 2, 3):
                data = np.loadtxt(folder / f"{line.replace('.', '_')}_{repeat}sv.txt")
                time, value = data[:, 0], data[:, 1]
                steady = (time >= 2.0) & (time <= time[-1] - 1.0)
                means.append(value[steady].mean())
                spreads.append(value[steady].std())
                early.append(value[time <= 0.5].mean())
                duration = float(time[-1])
            writer.writerow(
                [
                    line,
                    f"{power:g}",
                    f"{speed:g}",
                    f"{spot:g}",
                    3,
                    f"{duration:.2f}",
                    f"{np.mean(means):.4f}",
                    f"{np.std(means, ddof=1):.4f}",
                    f"{np.mean(spreads):.4f}",
                    f"{np.mean(early):.4f}",
                ]
            )
    print(out.read_text())


if __name__ == "__main__":
    main()
