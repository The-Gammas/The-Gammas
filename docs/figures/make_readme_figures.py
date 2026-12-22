"""Write the README figures as SVG, in a light and a dark version.

Run from anywhere: ``python docs/figures/make_readme_figures.py``. Standard library only, no HCP data.

- ``banner-*.svg``: the 78 network features, coloured by ``network-delta-fc.csv`` (group-mean
  2-back minus 0-back FC in cohort B, n = 336; the same values as the matrix in pipeline/02 section 10).
- ``results-*.svg``: the comparison table read from the stored output of pipeline/02, so no result
  is typed by hand.
"""

from __future__ import annotations

import csv
import json
import re
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOTEBOOK = HERE.parents[1] / "pipeline" / "02_canonical_analysis_and_slides.ipynb"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
LIMIT = 0.05  # symmetric colour limit; the largest absolute value is 0.048

THEMES = {
    "light": {"panel": "#F6F7F9", "ink": "#16202E", "soft": "#526071", "rule": "#D5DAE1",
              "low": "#2166AC", "mid": "#E9ECF0", "high": "#B2182B", "fc": "#0072B2", "act": "#C24E00"},
    "dark": {"panel": "#151B23", "ink": "#F0F4F9", "soft": "#A3AFBE", "rule": "#343D49",
             "low": "#5AA9E6", "mid": "#29313C", "high": "#F47C6C", "fc": "#58AEEA", "act": "#F39A4D"},
}
SHORT = {"Cingulo-Opercular": "Cingulo-opercular", "Dorsal-attention": "Dorsal attention",
         "Orbito-Affective": "Orbito-affective", "Posterior-Multimodal": "Posterior multimodal",
         "Ventral-Multimodal": "Ventral multimodal", "Visual1": "Visual 1", "Visual2": "Visual 2"}
LABELS = {
    "0-back FC (78)": "0-back connectivity",
    "reconfig FC (78)": "Reconfiguration (2-back − 0-back)",
    "0bk + reconfig (156)": "0-back + reconfiguration",
    "activation contrast (360)": "Activation contrast (2-back − 0-back)",
    "activation 0-back alone (360)": "0-back activation alone",
    "activation 2-back alone (360)": "2-back activation alone",
}


def text(x: float, y: float, content: str, size: int, fill: str, weight: int = 400,
         anchor: str = "start") -> str:
    """One line of SVG text."""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{escape(content)}</text>')


def document(width: int, height: int, title: str, body: list[str]) -> str:
    """Wrap the parts in an accessible SVG document."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
            f'height="{height}" role="img" font-family="{FONT}"><title>{escape(title)}</title>\n'
            + "\n".join(body) + "\n</svg>\n")


def blend(value: float, theme: dict[str, str]) -> str:
    """Diverging colour for one ΔFC value, centred on zero."""
    share = min(abs(value) / LIMIT, 1.0)
    ends = theme["mid"], theme["high"] if value > 0 else theme["low"]
    start, end = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in ends)
    return "#" + "".join(f"{round(a + (b - a) * share):02X}" for a, b in zip(start, end))


def banner(theme: dict[str, str]) -> str:
    """Project title beside the 78-cell connectivity fingerprint."""
    with (HERE / "network-delta-fc.csv").open(encoding="utf-8") as handle:
        rows = [(r["network_a"], r["network_b"], float(r["delta_fc"])) for r in csv.DictReader(handle)]
    if len(rows) != 78:
        raise ValueError(f"expected 78 network features, got {len(rows)}")
    networks = list(dict.fromkeys(a for a, _, _ in rows))
    body = [f'<rect width="1280" height="460" rx="20" fill="{theme["panel"]}"/>',
            text(56, 118, "The Gammas", 68, theme["ink"], 700),
            text(56, 186, "Does the change in brain connectivity", 31, theme["ink"]),
            text(56, 228, "under memory load predict how well", 31, theme["ink"]),
            text(56, 270, "a person will perform?", 31, theme["ink"]),
            text(56, 340, "HCP N-back fMRI · 401 people in two cohorts", 21, theme["soft"]),
            text(56, 370, "Neuromatch Academy, Computational Neuroscience 2026", 21, theme["soft"])]
    size, gap, left, top = 27, 3, 720, 42
    for a, b, value in rows:
        row, column = networks.index(b), networks.index(a)
        body.append(f'<rect x="{left + column * (size + gap)}" y="{top + row * (size + gap)}" '
                    f'width="{size}" height="{size}" rx="5" fill="{blend(value, theme)}"/>')
    for i, name in enumerate(networks):
        body.append(text(left + (i + 1) * (size + gap) + 7, top + i * (size + gap) + 20,
                         SHORT.get(name, name), 17, theme["soft"]))
    steps = 9
    for i in range(steps):
        value = LIMIT * (2 * i / (steps - 1) - 1)
        body.append(f'<rect x="{1080 + i * 17}" y="54" width="17" height="12" fill="{blend(value, theme)}"/>')
    body += [text(1080, 44, "weaker", 16, theme["soft"]), text(1233, 44, "stronger", 16, theme["soft"], anchor="end"),
             text(1080, 88, "at 2-back", 16, theme["soft"]),
             text(720, 432, "78 connectivity features: mean change from 0-back to 2-back", 18, theme["soft"])]
    return document(1280, 460, "The Gammas. Does the change in brain connectivity under memory load predict how "
                    "well a person will perform? Triangle of 78 network connectivity changes.", body)


def comparison_table() -> list[tuple[str, int, float, float]]:
    """Rows ``(features, n_features, r, sd)`` from the executed table in pipeline/02."""
    row = re.compile(r"^\d+\s+(.+?\(\d+\))\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s*$")
    for cell in json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]:
        for output in cell.get("outputs", []):
            stored = "".join(output.get("data", {}).get("text/plain", ""))
            if "CV r mean" in stored:
                found = [m for m in map(row.match, stored.splitlines()) if m]
                table = [(m[1].strip(), int(m[2]), float(m[3]), float(m[4])) for m in found]
                if [name for name, *_ in table] != list(LABELS):
                    raise ValueError("pipeline/02 rows and figure labels drifted apart")
                return table
    raise ValueError("comparison table not found in pipeline/02 outputs")


def results(theme: dict[str, str]) -> str:
    """Predictive correlation of the six feature sets, grouped by signal."""
    x0, scale = 470, 1000  # pixels at r = 0 and per unit of r

    def at(r: float) -> float:
        return x0 + r * scale

    body = [f'<rect width="1280" height="500" rx="20" fill="{theme["panel"]}"/>',
            text(48, 54, "Connectivity change predicts performance in unseen people; activation predicts it better.", 25,
                 theme["ink"], 600)]
    for tick in range(0, 8, 2):
        body.append(f'<line x1="{at(tick / 10):.1f}" x2="{at(tick / 10):.1f}" y1="84" y2="418" '
                    f'stroke="{theme["rule"]}" stroke-width="1.5"/>')
        body.append(text(at(tick / 10), 444, f"{tick / 10:g}", 18, theme["soft"], anchor="middle"))
    y = 112
    for i, (name, n_features, r, sd) in enumerate(comparison_table()):
        activation = name.startswith("activation")
        color = theme["act"] if activation else theme["fc"]
        if i in (0, 3):
            group = "Regional activation · 360 features" if activation else "Functional connectivity · 78 to 156 features"
            body.append(text(48, y, group, 18, color, 600))
            y += 34
        focal = name == "reconfig FC (78)"
        body.append(text(48, y + 7, LABELS[name], 21, theme["ink"], 700 if focal else 400))
        body.append(f'<line x1="{at(r - sd):.1f}" x2="{at(r + sd):.1f}" y1="{y}" y2="{y}" stroke="{color}" '
                    f'stroke-width="4" stroke-linecap="round"/>')
        body.append(f'<rect x="{at(r) - 9:.1f}" y="{y - 9}" width="18" height="18" rx="2" fill="{color}"/>'
                    if activation else f'<circle cx="{at(r):.1f}" cy="{y}" r="{11 if focal else 9}" fill="{color}"/>')
        body.append(f'<rect x="{at(r + sd) + 11:.1f}" y="{y - 14}" width="56" height="28" fill="{theme["panel"]}"/>')
        body.append(text(at(r + sd) + 16, y + 7, f"{r:.2f}", 21, theme["ink"], 700 if focal else 400))
        y += 40 if i != 2 else 50
    body.append(text(x0, 476, "Cross-validated correlation with 2-back accuracy (r) · bars: ± SD across 20 partitions",
                     18, theme["soft"]))
    return document(1280, 500, "Cross-validated correlation with 2-back accuracy for six feature sets", body)


def main() -> None:
    for name, theme in THEMES.items():
        (HERE / f"banner-{name}.svg").write_text(banner(theme), encoding="utf-8")
        (HERE / f"results-{name}.svg").write_text(results(theme), encoding="utf-8")


if __name__ == "__main__":
    main()
