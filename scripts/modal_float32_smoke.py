#!/usr/bin/env python3
"""Part V: float32 against float64 on decomposed free-surface decks at 5 um, run on Modal.

usage: modal run scripts/modal_float32_smoke.py [--cases patch,build,track] [--steps 150]
           [--build-steps 40] [--track-steps 1500]

Run with the client of `.venv-modal/` (the author's token). Smoke checks only: every case
runs a fixed number of steps, none runs to its end. The script sends the PINNACLE source
to Modal, writes the decks there with PINNACLE's own deck writer and runs them with
`python -m pinnacle run`; nothing else leaves the machine.

Cases, on one container with four A10G cards (24 GB each):

  patch  one layer of two tracks of 200 um at 5 um with 30 grain order parameters and a
         powder bed of packing 0.6 (120 x 120 x 88 elements), cut into four parts, one
         card per part: float32 and float64, `--steps` steps each
  build  twelve layers of five tracks of 440 um at 5 um on a 600 um box with 30 order
         parameters (120 x 120 x 142 elements), four parts, float32, `--build-steps` steps
         (float64 does not fit on four cards of 24 GB)
  track  one track at 10 um without grains on one card, float32, `--track-steps` steps

For each run: return code, steps taken, the step size at the start and at the end (a
halved step is a recovery), seconds per step after the first progress line, the largest
memory in use per card, and the pool measures of the last progress line. It prints one
JSON document; copy it into results/lpbf/hardware/ and add a ledger row.
Cost: the container bills its four cards for the whole run (about 5 USD per hour).
"""

from __future__ import annotations

import json
from pathlib import Path

import modal

REPO = Path(__file__).resolve().parent.parent
PINNACLE = REPO.parent / "pinnacle"

image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "torch>=2.4", "numpy>=1.26", "scipy>=1.11", "jsonschema>=4.0", "pyyaml", "h5py"
    )
    .add_local_dir(str(PINNACLE / "src"), "/work/pinnacle/src", copy=True)
    .add_local_dir(str(PINNACLE / "schemas"), "/work/pinnacle/schemas", copy=True)
)
app = modal.App("pinnacle-float32-smoke", image=image)

KEYS = (
    "state.max_temperature",
    "state.liquid_elements",
    "state.pool_volume",
    "state.pool_depth",
    "state.metal_volume",
    "state.deposited_elements",
)


def _deck(case: str, precision: str, out: str) -> str:
    import sys

    sys.path.insert(0, "/work/pinnacle/src")
    from pinnacle.components.additive import lpbf_decks

    common = {
        "model": "free_surface",
        "element": 5.0e-6,
        "precision": precision,
        "output_dir": out,
        "progress_every": 10,
        "backend": "torch",
        "use_gpu": True,
    }
    if case == "patch":
        return lpbf_decks.patch_deck(
            285.0,
            0.96,
            77.0e-6,
            110.0e-6,
            40.0e-6,
            layers=1,
            tracks=2,
            track_length=200.0e-6,
            layer_rotation=90.0,
            grains=30,
            packing_fraction=0.6,
            ranks=4,
            **common,
        )
    if case == "build":
        return lpbf_decks.patch_deck(
            285.0,
            0.96,
            77.0e-6,
            110.0e-6,
            40.0e-6,
            layers=12,
            tracks=5,
            track_length=440.0e-6,
            layer_rotation=90.0,
            grains=30,
            domain_size=600.0e-6,
            plate_thickness=180.0e-6,
            gas_layer=50.0e-6,
            track_dwell=1.0e-3,
            layer_dwell=3.0e-3,
            ranks=4,
            **common,
        )
    common["element"] = 10.0e-6
    return lpbf_decks.track_deck(285.0, 0.96, 77.0e-6, **common)


def _one(case: str, precision: str, steps: int) -> dict:
    import os
    import subprocess
    import threading
    import time

    out = f"/tmp/{case}_{precision}"
    Path(out).mkdir(parents=True, exist_ok=True)
    deck = Path(out) / "deck.i"
    deck.write_text(_deck(case, precision, out))
    peak: dict[int, int] = {}
    stop = threading.Event()

    def sample() -> None:
        while not stop.wait(3.0):
            rows = subprocess.run(
                [
                    "nvidia-smi",
                    "--query-gpu=index,memory.used",
                    "--format=csv,noheader,nounits",
                ],
                capture_output=True,
                text=True,
                check=False,
            ).stdout.split("\n")
            for row in rows:
                if "," in row:
                    index, used = (int(v) for v in row.split(","))
                    peak[index] = max(peak.get(index, 0), used)

    watcher = threading.Thread(target=sample, daemon=True)
    watcher.start()
    tic = time.time()
    proc = subprocess.run(
        [
            "python",
            "-m",
            "pinnacle",
            "run",
            str(deck),
            "--set",
            f"executioner.n_steps={steps}",
            "--set",
            "executioner.snapshots_every=0",
            "--num-threads",
            "2",
            *(
                ["--rank-devices", "cuda:0 cuda:1 cuda:2 cuda:3"]
                if case != "track"
                else []
            ),
        ],
        cwd=out,
        env=dict(os.environ, PYTHONPATH="/work/pinnacle/src"),
        capture_output=True,
        text=True,
        check=False,
    )
    wall = time.time() - tic
    stop.set()
    report: dict = {
        "case": case,
        "precision": precision,
        "steps_asked": steps,
        "returncode": proc.returncode,
        "wall_with_setup_s": round(wall, 1),
        "peak_memory_MiB_per_card": [peak[k] for k in sorted(peak)],
    }
    progress = Path(out) / "progress.jsonl"
    rows = (
        [json.loads(line) for line in progress.read_text().splitlines()]
        if progress.exists()
        else []
    )
    if rows:
        first, last = rows[0], rows[-1]
        report.update(
            steps=last["step"],
            time=last["time"],
            dt_first=first["dt"],
            dt_last=last["dt"],
            recoveries=last.get("recoveries", 0),
            seconds_per_step=round(
                (last["wall_s"] - first["wall_s"])
                / max(last["step"] - first["step"], 1),
                4,
            ),
            last={k: last.get(k) for k in KEYS},
        )
    grains = Path(out) / "grains.json"
    if grains.exists():
        found = json.loads(grains.read_text())
        report["grains"] = {
            k: v for k, v in found.items() if not isinstance(v, (dict, list))
        }
    if proc.returncode != 0 or not rows:
        report["stderr_tail"] = proc.stderr[-3000:]
        report["stdout_tail"] = proc.stdout[-1500:]
    import re

    mesh = re.search(r"divisions\s*=\s*'?([\d ]+)", deck.read_text())
    report["divisions"] = mesh.group(1).strip() if mesh else None
    return report


@app.function(gpu="A10G:4", cpu=8.0, memory=65536, timeout=3300, retries=0)
def smoke(cases: list[str], steps: int, build_steps: int, track_steps: int) -> dict:
    import torch

    report: dict = {
        "gpus": [
            torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())
        ],
        "torch": str(torch.__version__),
        "runs": [],
    }
    if "track" in cases:
        report["runs"].append(_one("track", "float32", track_steps))
    if "patch" in cases:
        report["runs"].append(_one("patch", "float32", steps))
        report["runs"].append(_one("patch", "float64", steps))
    if "build" in cases:
        report["runs"].append(_one("build", "float32", build_steps))
    return report


@app.local_entrypoint()
def main(
    cases: str = "patch,build,track",
    steps: int = 150,
    build_steps: int = 40,
    track_steps: int = 1500,
) -> None:
    print(
        json.dumps(
            smoke.remote(cases.split(","), steps, build_steps, track_steps), indent=1
        )
    )
