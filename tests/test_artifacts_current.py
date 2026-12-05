"""The committed plate files match what the generator builds now.

CLAUDE.md says to regenerate STL, notes and scripts after a generator change
rather than edit them by hand. These tests catch a commit that changed the
generator or the catalog and forgot to regenerate. Floats are compared with a
small tolerance because the last digit of some values differs between
operating systems' math libraries.
"""

import json
from functools import cache
from pathlib import Path

import pytest

from tactile_math.assemble import build
from tactile_math.catalog import MODELS
from tactile_math.narration import SCRIPTS
from tactile_math.notes import render_note

ROOT = Path(__file__).resolve().parents[1]
IDS = [m["id"] for m in MODELS]
PATH_KEYS = {"stl", "script", "narration_wav", "sonify_wav", "note"}


@cache
def _built(plate_id: str):
    return build(next(m for m in MODELS if m["id"] == plate_id))


def _same(fresh, committed, where: str) -> None:
    if isinstance(fresh, dict):
        assert isinstance(committed, dict), where
        assert set(fresh) == set(committed), f"{where}: keys {sorted(set(fresh) ^ set(committed))}"
        for key in fresh:
            _same(fresh[key], committed[key], f"{where}.{key}")
    elif isinstance(fresh, list):
        assert isinstance(committed, list) and len(fresh) == len(committed), where
        for i, (a, b) in enumerate(zip(fresh, committed)):
            _same(a, b, f"{where}[{i}]")
    elif isinstance(fresh, float) or isinstance(committed, float):
        assert fresh == pytest.approx(committed, rel=1e-9, abs=1e-9), where
    else:
        assert fresh == committed, where


@pytest.mark.parametrize("plate_id", IDS)
def test_meta_matches_a_fresh_build(plate_id):
    model = _built(plate_id)
    committed = json.loads((ROOT / "models" / "meta" / f"{plate_id}.json").read_text())
    fresh = dict(model.meta)
    fresh["dots"] = model.dots
    fresh = json.loads(json.dumps(fresh))
    assert committed["stl"] == f"models/stl/{plate_id}.stl"
    assert committed["script"] == f"audio/scripts/{plate_id}.txt"
    assert committed["note"] == f"models/notes/{plate_id}.md"
    assert (committed["sonify_wav"] is not None) == bool(model.tracks)
    _same(fresh, {k: v for k, v in committed.items() if k not in PATH_KEYS}, plate_id)


@pytest.mark.parametrize("plate_id", IDS)
def test_note_and_script_match_a_fresh_build(plate_id):
    model = _built(plate_id)
    note = (ROOT / "models" / "notes" / f"{plate_id}.md").read_text(encoding="utf-8")
    script = (ROOT / "audio" / "scripts" / f"{plate_id}.txt").read_text(encoding="utf-8")
    assert note == render_note(model.meta)
    assert script == SCRIPTS[plate_id]


@pytest.mark.parametrize("plate_id", IDS)
def test_stl_matches_a_fresh_build(plate_id):
    import trimesh

    model = _built(plate_id)
    mesh = trimesh.load(ROOT / "models" / "stl" / f"{plate_id}.stl", force="mesh")
    # STL stores float32 vertices, so allow a little more than the meta check.
    assert mesh.volume == pytest.approx(model.manifold.volume(), rel=1e-4)
    box = model.manifold.bounding_box()
    assert list(mesh.bounds[0]) == pytest.approx(list(box[:3]), abs=1e-3)
    assert list(mesh.bounds[1]) == pytest.approx(list(box[3:]), abs=1e-3)
