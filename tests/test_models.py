"""The committed meshes are closed, in range, and match the braille spec."""

import json
from pathlib import Path

import numpy as np
import pytest

from tactile_math.assemble import build
from tactile_math.catalog import MODELS, by_id
from tactile_math.geom import write_stl
from tactile_math.spec import SPEC

ROOT = Path(__file__).resolve().parents[1]
KNOWN_ZEROS = [14.134725, 21.022040, 25.010858, 30.424876, 32.935062, 37.586178]


def _manifold(path: Path):
    import trimesh
    import manifold3d as m3d

    mesh = trimesh.load(path, force="mesh")
    verts = np.ascontiguousarray(mesh.vertices, np.float32)
    faces = np.ascontiguousarray(mesh.faces, np.uint32)
    solid = m3d.Manifold(m3d.Mesh(vert_properties=verts, tri_verts=faces))
    return mesh, solid


@pytest.mark.parametrize("spec", MODELS, ids=[m["id"] for m in MODELS])
def test_stl_is_a_printable_solid(spec):
    path = ROOT / "models" / "stl" / f"{spec['id']}.stl"
    assert path.exists(), path
    mesh, solid = _manifold(path)
    assert str(solid.status()).endswith("NoError")
    assert solid.volume() > 1000
    bb = solid.bounding_box()
    dx, dy, dz = bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2]
    assert dx <= SPEC["bed_max"]
    assert dy <= SPEC["bed_max"]
    assert dz <= SPEC["height_max"]
    assert mesh.volume > 0


def test_linear_dots_match_the_spec_and_the_mesh():
    import trimesh

    meta = json.loads((ROOT / "models" / "meta" / "linear.json").read_text())
    assert meta["braille_spec"]["dot_spacing_mm"] == SPEC["dot_spacing"]
    mesh = trimesh.load(ROOT / "models" / "stl" / "linear.stl", force="mesh")
    verts = mesh.vertices
    for dot in meta["dots"]:
        near = np.linalg.norm(verts[:, :2] - np.array([dot["x"], dot["y"]]), axis=1) < 0.2
        assert np.any(near)
        peak = float(verts[near, 2].max())
        assert peak == pytest.approx(dot["z"] + dot["h"], abs=0.08)
        assert dot["d"] == SPEC["dot_diameter"]
        assert dot["h"] == SPEC["dot_height"]


def test_chain_order_and_config_dump():
    dumped = json.loads((ROOT / "config" / "models.json").read_text())
    assert [row["id"] for row in dumped] == [spec["id"] for spec in MODELS]
    assert sum(1 for spec in MODELS if spec.get("chain", True)) == 27
    assert sum(1 for spec in MODELS if spec["kind"] == "tile") == 4


def test_scripts_say_this_is_a_prototype():
    for spec in MODELS:
        text = (ROOT / "audio" / "scripts" / f"{spec['id']}.txt").read_text()
        assert "prototype" in text.lower()
        assert "not been tested" in text.lower()


def test_generator_is_deterministic(tmp_path):
    spec = by_id("linear")
    first = build(spec)
    second = build(spec)
    a = tmp_path / "a.stl"
    b = tmp_path / "b.stl"
    write_stl(str(a), first.manifold, "linear")
    write_stl(str(b), second.manifold, "linear")
    assert a.read_bytes() == b.read_bytes()


def test_custom_expression_builds(tmp_path):
    spec = {
        "id": "custom",
        "kind": "graph",
        "title_print": "SINE",
        "title_braille": "sine",
        "formula": "y = sin(x)",
        "summary": "custom",
        "math_note": "custom",
        "xmin": -3.14,
        "xmax": 3.14,
        "ymin": -1.3,
        "ymax": 1.3,
        "isotropic": True,
        "numeric_indicator": False,
        "origin": True,
        "chain": False,
        "xticks": [],
        "yticks": [],
        "key": [],
        "points": [],
        "series": [{"expr": "sin(x)", "texture": "cord", "name": "sine"}],
    }
    model = build(spec)
    assert model.manifold.volume() > 1000
    assert str(model.manifold.status()).endswith("NoError")


def test_zeta_zeros_land_on_the_known_ordinates():
    model = build(by_id("zeta_line"))
    found = model.meta["zeros_t"]
    assert len(found) >= 6
    for known in KNOWN_ZEROS:
        assert min(abs(known - guess) for guess in found) < 0.15


def test_narration_owns_up_to_missing_tick_numbers():
    """A plate whose tick number did not fit says so in its spoken tour.

    The meta lists what was dropped. The script is what a student hears, so
    it must not promise a braille number that is not on the plate.
    """
    from tactile_math.narration import SCRIPTS

    root = Path(__file__).resolve().parents[1]
    for path in sorted((root / "models" / "meta").glob("*.json")):
        meta = json.loads(path.read_text(encoding="utf-8"))
        ticks = [name for name in meta["dropped_labels"] if name[:2] in ("x:", "y:")]
        if not ticks:
            continue
        script = SCRIPTS[meta["id"]]
        assert "no clear room" in script or "no room" in script, meta["id"]
    assert "None of these numbers is written in braille" in SCRIPTS["zeta_line"]
