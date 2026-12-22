"""Checks on the repository itself: links that would 404 and notebook outputs that should not ship.

Standard library only, no project data. The frozen record (``docs/archive/``, ``docs/meetings/``)
is excluded from the link check on purpose: it keeps the paths of its own date.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
FROZEN = ("docs/archive/2026-", "docs/meetings/")
SKIPPED_DIRS = {".git", ".venv", "venv", "env", "tmp", "node_modules", ".ipynb_checkpoints"}

LINK = re.compile(r"\]\(<?([^)>\s]+)>?(?:\s+\"[^\"]*\")?\)")
HTML_LINK = re.compile(r'(?:href|src|srcset)="([^"]+)"')
HOME_PATH = re.compile(r"/Users/[\w.-]+|/home/[\w.-]+|[A-Z]:\\Users\\[\w.-]+")
#: Six-digit tokens standing alone in a table cell or column, the form of a real HCP subject ID.
SUBJECT_ID = re.compile(r"(?:<td>|<th>|^|\s{2,}|')([1-9]\d{5})(?=</t[dh]>|\s|'|$)", re.MULTILINE)


def maintained(pattern: str) -> list[Path]:
    """Files of the repository matching ``pattern``, without local data or environments."""
    found = []
    for path in sorted(ROOT.rglob(pattern)):
        relative = path.relative_to(ROOT)
        if SKIPPED_DIRS.intersection(relative.parts):
            continue
        if relative.parts[0] == "data" and relative.as_posix() != "data/README.md":
            continue
        found.append(path)
    return found


def stored_text(notebook: Path) -> str:
    """Text a reader sees in a notebook's saved outputs."""
    chunks = []
    for cell in json.loads(notebook.read_text(encoding="utf-8"))["cells"]:
        for output in cell.get("outputs", []):
            data = output.get("data", {})
            for part in (output.get("text"), data.get("text/plain"), data.get("text/html")):
                chunks.append("".join(part or ""))
    return "\n".join(chunks)


class LinkTests(unittest.TestCase):

    def test_relative_links_resolve(self) -> None:
        broken = []
        for document in maintained("*.md"):
            name = document.relative_to(ROOT).as_posix()
            if name.startswith(FROZEN):
                continue
            content = document.read_text(encoding="utf-8")
            for target in LINK.findall(content) + HTML_LINK.findall(content):
                if re.match(r"[a-z]+:", target) or target.startswith("#"):
                    continue
                if not (document.parent / unquote(target.split("#")[0])).exists():
                    broken.append(f"{name} -> {target}")
        self.assertEqual(broken, [])


class PipelineOutputTests(unittest.TestCase):
    """``pipeline/`` is the reviewed evidence; ``sandbox/`` stays free for experiments."""

    def setUp(self) -> None:
        self.notebooks = sorted((ROOT / "pipeline").glob("*.ipynb"))
        self.assertTrue(self.notebooks)

    def test_no_stored_error(self) -> None:
        for notebook in self.notebooks:
            cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
            kinds = [o["output_type"] for c in cells for o in c.get("outputs", [])]
            with self.subTest(notebook=notebook.name):
                self.assertNotIn("error", kinds)

    def test_no_personal_path(self) -> None:
        for notebook in self.notebooks:
            with self.subTest(notebook=notebook.name):
                self.assertEqual(HOME_PATH.findall(stored_text(notebook)), [])

    def test_no_subject_identifier(self) -> None:
        for notebook in self.notebooks:
            with self.subTest(notebook=notebook.name):
                self.assertEqual(SUBJECT_ID.findall(stored_text(notebook)), [])

    def test_subject_identifier_pattern_catches_a_table(self) -> None:
        """Guard the guard: an invented ID must be caught, array shapes must not."""
        self.assertEqual(SUBJECT_ID.findall("0  999999   10.37"), ["999999"])
        self.assertEqual(SUBJECT_ID.findall("<td>999999</td>"), ["999999"])
        self.assertEqual(SUBJECT_ID.findall("edges: (336, 129240)"), [])


if __name__ == "__main__":
    unittest.main()
