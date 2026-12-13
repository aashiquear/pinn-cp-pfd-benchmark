"""Case C1b (docs/17 section 5, item M2), first check of the two-way global-local iteration
(PINNACLE Phase 57).

The plate and the patch of case C1a (``scripts/twin_submodel_check.py``), coupled both
ways: the patch faces follow the coarse run, and the coarse nodes inside the box
14 < x < 26, 22 < y < 38 um follow the patch. Both decks are derived by this script and
written to results/twin/:

* ``C1b_global.i``: the deck of B7a with 14 steps, a recorder, the node set of the inner
  box, the feedback condition, and the executioner ``schwarz_alternating`` around its own;
* ``C1b_patch.i``: ``decks/twin/C1a_mg_twin_lamella_patch.i`` with a recorder.

One command runs the iteration. The result is compared with the reference of C1a (the
whole plate at h = 1/3 um), which must exist: run ``scripts/twin_submodel_check.py`` first.

Usage: python scripts/twin_two_way_check.py [--no-run]
Writes results/twin/C1b_summary.csv and figures/twin/C1b_mg_twin_lamella_two_way.png.
"""

from __future__ import annotations

import argparse
import csv
import re
import subprocess
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from twin_submodel_check import PATCH as ONE_WAY
from twin_submodel_check import REFERENCE, ROOT, SOURCE, load, on_reference, zone_means

GLOBAL, PATCH = "C1b_global", "C1b_patch"
INNER = "14 22 26 38"  # um: the coarse nodes in this box follow the patch
TOLERANCE = 1.0e-3


def replace_once(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, old
    return text.replace(old, new)


def global_deck() -> Path:
    text = (ROOT / "decks" / "twin" / f"{SOURCE}.i").read_text()
    text = replace_once(text, f"../../results/twin/{SOURCE}\n", f"../twin/{GLOBAL}\n")
    text = replace_once(
        text,
        "  divisions = '40 60'           # h = 1 um\n",
        f"  divisions = '40 60'           # h = 1 um\n  node_set_boxes = 'inner {INNER}'\n",
    )
    text = replace_once(
        text,
        "[Functions]\n",
        "[Functions]\n"
        + "".join(
            f"  [./local_u{axis}]\n    kind      = field_series\n"
            f"    file      = ../twin/{PATCH}/displacement_series.npz\n"
            f"    component = {index}\n  []\n"
            for index, axis in enumerate("xy")
        ),
    )
    text = replace_once(
        text,
        "[BCs]\n",
        "[BCs]\n  [./inner]\n    variable        = u\n    kind            = dirichlet\n"
        "    node_set        = inner\n    components      = [0, 1]\n"
        "    value_functions = 'local_ux local_uy'\n  []\n",
    )
    start = text.index("[Executioner]\n")
    end = text.index("\n[]", start) + 3
    own = text[start:end].replace(
        "n_steps                   = 24", "n_steps                   = 14"
    )
    assert "= 14" in own
    body = own[len("[Executioner]\n") : -len("[]")]
    block = (
        "[Executioner]\n"
        "  type           = schwarz_alternating\n"
        f"  local_deck     = {PATCH}.i\n"
        "  feedback_bcs   = 'inner'\n"
        f"  tolerance      = {TOLERANCE}\n"
        "  max_iterations = 10\n"
        "  acceleration   = aitken\n"
        "  [./global]\n"
        + "".join(f"  {line}\n" for line in body.splitlines())
        + "  []\n[]"
    )
    text = text[:start] + block + text[end:]
    text += (
        "\n[Utilities]\n  [./send]\n    kind     = field_series_recorder\n"
        f"    variable = u\n    file     = ../twin/{GLOBAL}/displacement_series.npz\n  []\n[]\n"
    )
    path = ROOT / "results" / "twin" / f"{GLOBAL}.i"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def patch_deck() -> Path:
    text = (ROOT / "decks" / "twin" / f"{ONE_WAY}.i").read_text()
    text = replace_once(text, f"../../results/twin/{ONE_WAY}\n", f"../twin/{PATCH}\n")
    old = "../../results/twin/C1a_global/displacement_series.npz"
    assert text.count(old) == 2
    text = text.replace(old, f"../twin/{GLOBAL}/displacement_series.npz")
    text += (
        "\n[Utilities]\n  [./send]\n    kind     = field_series_recorder\n"
        f"    variable = u\n    file     = ../twin/{PATCH}/displacement_series.npz\n  []\n[]\n"
    )
    path = ROOT / "results" / "twin" / f"{PATCH}.i"
    path.write_text(text)
    return path


def passes() -> list[float]:
    """Change of the fed-back displacement per pass, from the log of the global run."""
    log = (ROOT / "results" / "twin" / GLOBAL / "pinnacle.log").read_text()
    found = re.findall(
        r"schwarz_alternating: pass (\d+), change of the local displacement (\S+)", log
    )
    last_start = max(i for i, (index, _) in enumerate(found) if index == "0")
    return [float(value) for _, value in found[last_start:]]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--no-run", action="store_true", help="only evaluate existing results"
    )
    args = parser.parse_args()
    deck = global_deck()
    patch_deck()
    wall = float("nan")
    if not args.no_run:
        start = time.time()
        subprocess.run(["pinnacle", "run", deck.name], check=True, cwd=deck.parent)
        wall = time.time() - start

    reference = ROOT / "results" / "twin" / REFERENCE / "fields.vtk"
    if not reference.is_file():
        raise SystemExit(
            f"{reference} is missing: run scripts/twin_submodel_check.py first"
        )
    data = {case: load(case) for case in (ONE_WAY, PATCH, REFERENCE)}
    ref = data[REFERENCE]
    changes = passes()
    rows: list[tuple[str, str, float]] = [
        (PATCH, "passes", float(len(changes))),
        (PATCH, "change of the fed-back displacement, second pass", changes[1]),
        (PATCH, "change of the fed-back displacement, last pass", changes[-1]),
        (PATCH, "wall time of the iteration, s", wall),
    ]
    for case in (ONE_WAY, PATCH):
        for name, label in (("eta", "twin order parameter"), ("d", "damage")):
            _, mine, theirs = on_reference(data[case], ref, name)
            rows.append(
                (
                    case,
                    f"{label}: relative L2 difference from the reference",
                    float(np.linalg.norm(mine - theirs) / np.linalg.norm(theirs)),
                )
            )
            rows.append(
                (
                    case,
                    f"{label}: largest difference",
                    float(np.abs(mine - theirs).max()),
                )
            )
    for case in data:
        zones = zone_means(data[case])
        rows += [
            (case, "mean of eta in the patch interior", zones["eta_mean"]),
            (case, "damage on the twin boundary (0.3 < eta < 0.7)", zones["boundary"]),
            (case, "damage in the middle of the twin", zones["twin"]),
            (case, "damage in the matrix (more than 10 um away)", zones["matrix"]),
            (case, "boundary over matrix", zones["boundary"] / zones["matrix"]),
        ]

    figures = ROOT / "figures" / "twin"
    figures.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(12.0, 3.8))
    top = None
    for ax, case, title in (
        (axes[0], ONE_WAY, "one-way patch minus reference"),
        (axes[1], PATCH, "two-way patch minus reference"),
    ):
        xy, mine, theirs = on_reference(data[case], ref, "d")
        top = float(np.abs(mine - theirs).max()) if top is None else top
        nx = np.unique(np.rint(xy[:, 0] * 3.0)).size
        extent = (xy[:, 0].min(), xy[:, 0].max(), xy[:, 1].min(), xy[:, 1].max())
        image = ax.imshow(
            (mine - theirs).reshape(-1, nx),
            origin="lower",
            extent=extent,
            cmap="RdBu_r",
            vmin=-top,
            vmax=top,
        )
        ax.set_title(f"damage, {title}", fontsize=9)
        ax.set_xlabel("x (um)")
        fig.colorbar(image, ax=ax, fraction=0.046)
    axes[0].set_ylabel("y (um)")
    axes[2].semilogy(range(1, len(changes)), changes[1:], "o-", color="tab:red")
    axes[2].axhline(TOLERANCE, color="gray", ls=":")
    axes[2].set_xlabel("pass")
    axes[2].set_ylabel("change of the fed-back displacement")
    fig.tight_layout()
    fig.savefig(figures / "C1b_mg_twin_lamella_two_way.png", dpi=200)
    plt.close(fig)

    out = ROOT / "results" / "twin" / "C1b_summary.csv"
    with out.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", "quantity", "value"])
        writer.writerows(rows)
    for case, name, value in rows:
        print(f"{case:28s} {name:62s} {value:14.6g}")


if __name__ == "__main__":
    main()
