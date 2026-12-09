"""Idle step of the explicit executioner (PINNACLE ADR 0067) against the standard run.

A free-surface patch at 20 um on the CPU (NumPy backend, float64), written by
PINNACLE's deck writer. Usage:

    python3.11 scripts/idle_step_check.py MODE LAYERS END_TIME [SAFETY] [OUT]

MODE      base (one step for the whole run) or idle (idle step in the dwells)
LAYERS    number of layers (two tracks each)
END_TIME  end of the run in s; 0 runs until the last layer is solid
SAFETY    idle step as a fraction of the stable conduction step h^2/(6a) (default 0.8)
OUT       output folder (default results/lpbf/hardware/idle_step)

Prints wall time, steps, idle steps and the last record of the process state, and
writes the end fields to <OUT>/<tag>/fields.npz. Compare two runs with --compare A B.
"""

import copy
import sys
import time
from pathlib import Path

import numpy as np

ELEMENT = 20e-6


def run(mode: str, layers: int, end_time: float, safety: float, out: Path) -> None:
    from pinnacle.components.additive import lpbf_decks
    from pinnacle.io import load_input
    from pinnacle.plugins import discover_components
    from pinnacle.runner.runner import Runner

    discover_components(force=True)
    tmp = out / f"{mode}_{layers}_{end_time:g}_{safety:g}"
    tmp.mkdir(parents=True, exist_ok=True)
    text = lpbf_decks.patch_deck(
        200.0, 0.96, 77e-6, 110e-6, 40e-6, model="free_surface", element=ELEMENT,
        layers=layers, tracks=2, track_length=120e-6, domain_size=240e-6,
        layer_rotation=90.0, plate_thickness=120e-6, gas_layer=40e-6,
        packing_fraction=0.6, grains=0, backend="numpy", use_gpu=False,
        output_dir=str(tmp / "out"), progress_every=0,
    )  # fmt: skip
    (tmp / "deck.i").write_text(text)
    cfg = load_input(str(tmp / "deck.i"))
    ex = cfg["executioner"]
    ex["snapshots_every"] = 0
    if end_time > 0:
        ex["end_time"] = end_time
        cfg["utilities"]["state"]["stop_when_solid"] = False
    if mode == "idle":
        ex["idle_step"] = (
            safety * ELEMENT**2 / (6 * lpbf_decks.IN718.largest_diffusivity)
        )
        ex["idle_service"] = "state"
        ex["idle_variables"] = ["velocity", "pressure", "phi"]
        ex["idle_rest_variables"] = ["velocity"]
    start = time.time()
    runner = Runner(copy.deepcopy(cfg))
    runner.build()
    one = runner.model.train()["composed"]
    wall = time.time() - start
    hist = one["history"]
    hist = hist if isinstance(hist, list) else next(iter(hist.values()))
    idle = getattr(runner.model.composed.executioner, "idle_steps", 0)
    print(
        "wall", round(wall, 1), "steps", len(hist), "idle", idle, "t_end", hist[-1]["t"]
    )
    state = hist[-1]["services"]["state"]
    keys = ("max_temperature", "metal_volume", "deposited_elements", "liquid_elements")
    print({k: state[k] for k in keys})
    fields = ("temperature", "phi", "velocity", "pressure")
    np.savez(tmp / "fields.npz", **{k: np.asarray(one[k]) for k in fields})


def compare(a: str, b: str) -> None:
    one, two = np.load(Path(a) / "fields.npz"), np.load(Path(b) / "fields.npz")
    for key in ("temperature", "phi"):
        diff = np.abs(one[key] - two[key])
        print(key, "largest difference", float(diff.max()), "nodes above 0.01:",
              int((diff > 0.01).sum()), "of", diff.size)  # fmt: skip


if __name__ == "__main__":
    if sys.argv[1] == "--compare":
        compare(sys.argv[2], sys.argv[3])
    else:
        run(
            sys.argv[1], int(sys.argv[2]), float(sys.argv[3]),
            float(sys.argv[4]) if len(sys.argv) > 4 else 0.8,
            Path(sys.argv[5] if len(sys.argv) > 5 else "results/lpbf/hardware/idle_step"),
        )  # fmt: skip
