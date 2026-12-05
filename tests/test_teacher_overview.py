"""docs/teachers/PLATE_OVERVIEW.md is current and keeps its honesty lines."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _module():
    spec = importlib.util.spec_from_file_location("make_overview", ROOT / "docs" / "teachers" / "make_overview.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_overview_is_current():
    assert _module().main(["--check"]) == 0


def test_overview_says_what_it_is_not():
    text = (ROOT / "docs" / "teachers" / "PLATE_OVERVIEW.md").read_text(encoding="utf-8")
    assert "Nothing here has been printed" in text
    assert "not a certified transcription" in text
    assert "renders, not photographs" in text
    assert "upper bound" in text


def test_every_linked_file_exists():
    import re

    page = ROOT / "docs" / "teachers" / "PLATE_OVERVIEW.md"
    for target in re.findall(r"\]\(([^)#]+)\)", page.read_text(encoding="utf-8")):
        assert (page.parent / target).resolve().exists(), target
