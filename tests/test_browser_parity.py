"""The browser plate builder against the Python generator.

The page does not run Python. It drives the official manifold-3d 3.5.5
WebAssembly build from site/spec.json, which src/tactile_math/spec.py also
reads. Pyodide cannot import the native manifold3d module.

These numbers come from the two builders on this machine. The assertions
are the comparison. They are not a user test.
"""

import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from tactile_math.assemble import build
from tactile_math.braille import CAPITAL, GRADE1, HYPHEN, LETTERS, NUMERIC
from tactile_math.geom import mesh_arrays
from tactile_math.spec import SPEC_PATH
from tactile_math.ticks import choose_ticks, uses_numeric_indicator

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")


def _node(*args, timeout=120):
    if NODE is None:
        pytest.skip("node is not installed")
    return subprocess.run(
        [NODE, str(ROOT / "site" / "parity.mjs"), *args],
        check=True,
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def _plate_spec(expr, texture, title, braille, window, isotropic=True):
    xmin, xmax, ymin, ymax = window
    return {
        "id": "case",
        "kind": "graph",
        "title_print": title,
        "title_braille": braille,
        "formula": f"y = {expr}",
        "summary": "parity",
        "math_note": "parity",
        "xmin": xmin,
        "xmax": xmax,
        "ymin": ymin,
        "ymax": ymax,
        "isotropic": isotropic,
        "numeric_indicator": uses_numeric_indicator(xmin, xmax, ymin, ymax),
        "origin": True,
        "chain": False,
        "xticks": choose_ticks(xmin, xmax),
        "yticks": choose_ticks(ymin, ymax),
        "key": [],
        "points": [],
        "series": [{"expr": expr, "texture": texture, "name": "f"}],
    }


def _run_plate(spec, tmp_path):
    spec_path = tmp_path / "spec.json"
    stl_path = tmp_path / "plate.stl"
    metrics_path = tmp_path / "metrics.json"
    spec_path.write_text(json.dumps(spec), encoding="utf-8")
    _node("plate", str(spec_path), str(stl_path), str(metrics_path))
    return json.loads(metrics_path.read_text(encoding="utf-8")), stl_path


def _compare(spec, tmp_path, vertex_tolerance):
    model = build(spec)
    metrics, stl_path = _run_plate(spec, tmp_path)
    py_volume = float(model.manifold.volume())
    py_bbox = [float(v) for v in model.manifold.bounding_box()]
    verts, faces = mesh_arrays(model.manifold)
    assert metrics["status"].endswith("NoError")
    assert metrics["volume"] == pytest.approx(py_volume, abs=1e-4)
    assert metrics["bbox"] == pytest.approx(py_bbox, abs=1e-6)
    assert abs(metrics["vertices"] - len(verts)) <= vertex_tolerance
    assert abs(metrics["triangles"] - len(faces)) <= vertex_tolerance * 2
    assert metrics["placed"] == model.meta["placed_labels"]
    assert metrics["dropped"] == model.meta["dropped_labels"]
    assert len(metrics["dots"]) == len(model.dots)
    for got, expect in zip(metrics["dots"], model.dots):
        assert got["x"] == pytest.approx(expect["x"], abs=1e-6)
        assert got["y"] == pytest.approx(expect["y"], abs=1e-6)
        assert got["dot"] == expect["dot"]
        assert got["cell"] == expect["cell"]

    import trimesh
    import manifold3d as m3d

    mesh = trimesh.load(stl_path, force="mesh")
    solid = m3d.Manifold(
        m3d.Mesh(
            vert_properties=np.ascontiguousarray(mesh.vertices, np.float32),
            tri_verts=np.ascontiguousarray(mesh.faces, np.uint32),
        )
    )
    assert str(solid.status()).endswith("NoError")
    assert mesh.is_watertight
    assert float(solid.volume()) == pytest.approx(py_volume, rel=1e-4)
    return {
        "python_volume": py_volume,
        "browser_volume": metrics["volume"],
        "python_vertices": len(verts),
        "browser_vertices": metrics["vertices"],
        "python_triangles": len(faces),
        "browser_triangles": metrics["triangles"],
        "bbox": py_bbox,
        "stl_volume": float(solid.volume()),
        "watertight": bool(mesh.is_watertight),
    }


def test_sine_cord_matches_python_exactly(tmp_path):
    spec = _plate_spec("sin(x)", "cord", "SINE", "sine", (-3.14, 3.14, -1.4, 1.4))
    report = _compare(spec, tmp_path, vertex_tolerance=0)
    # Printed so a failure log shows the measured pair, not a remembered one.
    print("sine parity", json.dumps(report))


def test_quadratic_cord_matches_within_a_few_vertices(tmp_path):
    spec = _plate_spec("x^2", "cord", "QUAD", "quad", (-2, 2, -0.5, 4))
    report = _compare(spec, tmp_path, vertex_tolerance=20)
    print("quadratic parity", json.dumps(report))


def test_tick_lists_match_python():
    cases = [[-3.14, 3.14], [-1.4, 1.4], [0, 4], [-2, 2], [-0.4, 0.4], [1, 10]]
    completed = _node("ticks", json.dumps(cases))
    got = json.loads(completed.stdout)
    expect = [choose_ticks(lo, hi) for lo, hi in cases]
    assert got == expect


def test_braille_signs_match_python():
    got = json.loads(_node("signs").stdout)
    assert got["capital"] == list(CAPITAL)
    assert got["grade1"] == list(GRADE1)
    assert got["numeric"] == list(NUMERIC)
    assert got["hyphen"] == list(HYPHEN)
    raw = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    assert raw["letters"] == {ch: list(dots) for ch, dots in LETTERS.items()}
