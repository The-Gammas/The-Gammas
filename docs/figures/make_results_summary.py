"""Draw the README figure from the stored output of pipeline/02, so no number is typed by hand.

Run from the repo root: ``python docs/figures/make_results_summary.py``. Needs no HCP data.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK = ROOT / "pipeline" / "02_canonical_analysis_and_slides.ipynb"
OUTPUT = Path(__file__).with_name("results-summary.png")

FC_BLUE, ACTIVATION_ORANGE, GREY = "#0072B2", "#D55E00", "#555555"
LABELS = {
    "0-back FC (78)": "0-back FC",
    "reconfig FC (78)": "FC reconfiguration\n(2-back − 0-back)",
    "0bk + reconfig (156)": "0-back FC + reconfiguration",
    "activation contrast (360)": "Activation contrast\n(2-back − 0-back)",
    "activation 0-back alone (360)": "Activation, 0-back alone",
    "activation 2-back alone (360)": "Activation, 2-back alone",
}


def representation_table() -> list[tuple[str, int, float, float]]:
    """Rows ``(features, n_features, r, sd)`` parsed from the executed comparison table."""
    row = re.compile(r"^\d+\s+(.+?\(\d+\))\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s*$")
    for cell in json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]:
        for output in cell.get("outputs", []):
            text = "".join(output.get("data", {}).get("text/plain", ""))
            if "CV r mean" in text:
                matches = [row.match(line) for line in text.splitlines()]
                return [(m[1].strip(), int(m[2]), float(m[3]), float(m[4])) for m in matches if m]
    raise ValueError("comparison table not found in pipeline/02 outputs")


def main() -> None:
    rows = representation_table()
    if [name for name, *_ in rows] != list(LABELS):
        raise ValueError("pipeline/02 rows and figure labels drifted apart")

    fig, ax = plt.subplots(figsize=(8.6, 4.1), dpi=160)
    for y, (name, n_features, r, sd) in enumerate(rows):
        color = ACTIVATION_ORANGE if name.startswith("activation") else FC_BLUE
        ax.errorbar(r, y, xerr=sd, fmt="o", ms=8, capsize=3, color=color, elinewidth=1.6)
        ax.text(r + sd + 0.015, y, f"{r:.2f}", va="center", fontsize=10, color="black")
        ax.text(0.012, y, f"{n_features} features", va="center", fontsize=8.5, color=GREY)
    ax.set_yticks(range(len(rows)), [LABELS[name] for name, *_ in rows], fontsize=9.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 0.70)
    ax.set_xlabel("Cross-validated Pearson r with 2-back accuracy\n"
                  "(cohort B, n = 336; mean ± SD across 20 partitions, not a confidence interval)",
                  fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUTPUT)


if __name__ == "__main__":
    main()
