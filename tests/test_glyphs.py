"""site/glyphs.json is the DejaVu outlines the browser extrudes."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _exporter():
    path = ROOT / "site" / "tools" / "export_glyphs.py"
    spec = importlib.util.spec_from_file_location("export_glyphs", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_committed_glyphs_match_dejavu():
    module = _exporter()
    fresh = module.build()
    committed = json.loads((ROOT / "site" / "glyphs.json").read_text(encoding="utf-8"))
    assert committed == fresh
