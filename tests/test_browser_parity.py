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
from tactile_math.geom import mesh_arrays, write_stl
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


def _compare(spec, tmp_path, vertex_tolerance, python_stl_pinched=False):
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
    if python_stl_pinched:
        # Python's own STL of this plate does not reload as watertight: the
        # mesh has two distinct vertices at one float32 position. That is a
        # generator defect, not a browser one. The browser must reproduce
        # it exactly; when Python is fixed this assertion fails on purpose.
        py_stl = tmp_path / "python.stl"
        write_stl(str(py_stl), model.manifold, spec["id"])
        assert not trimesh.load(py_stl, force="mesh").is_watertight
        assert not mesh.is_watertight
    else:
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


AP_IDS = [
    "integral",
    "riemann_left",
    "riemann_right",
    "riemann_mid",
    "polar_cardioid",
    "polar_rose",
    "parametric",
    "scatter",
    "clt_pop",
    "clt_n1",
    "clt_n5",
    "clt_n30",
]


def test_page_reads_the_ap_specs_from_the_catalog():
    # generate.html builds the AP plates from config/models.json.
    from tactile_math.catalog import by_id

    dump = json.loads((ROOT / "config" / "models.json").read_text(encoding="utf-8"))
    by_dump = {entry["id"]: entry for entry in dump}
    for model_id in AP_IDS:
        assert by_dump[model_id] == json.loads(json.dumps(by_id(model_id)))


# The polar and parametric curves are sampled through cos and sin. V8's
# Math.cos and Math.sin differ from the platform libm by one unit in the
# last place on a few percent of the samples (27 of the 480 cardioid angles
# on the machine this was written on), which moves a handful of vertex
# merges. Those plates get the same allowance as the quadratic case above.
# Volume, bounding box, labels, and every braille dot are still compared
# exactly. The other AP plates use only + - * / and sqrt and must match to
# the vertex.
TRIG_PLATES = {"polar_cardioid", "polar_rose", "parametric"}


# See _compare. Found while writing this test; it is already true of
# models/stl/clt_n30.stl on main.
PINCHED_IN_PYTHON = {"clt_n30"}


def _ap_tolerance(model_id):
    return 20 if model_id in TRIG_PLATES else 0


@pytest.mark.parametrize("model_id", AP_IDS)
def test_ap_plate_matches_python(model_id, tmp_path):
    from tactile_math.catalog import by_id

    spec = by_id(model_id)
    report = _compare(
        spec,
        tmp_path,
        vertex_tolerance=_ap_tolerance(model_id),
        python_stl_pinched=model_id in PINCHED_IN_PYTHON,
    )
    print(f"{model_id} parity", json.dumps(report))


@pytest.mark.parametrize("model_id", ["integral", "parametric", "scatter", "clt_n5"])
def test_ap_plate_nemeth_matches_python(model_id, tmp_path):
    # The experimental Nemeth build adds the nemeth_label and switches the
    # tick numbers. The committed plates stay UEB.
    from tactile_math.catalog import by_id

    spec = {**by_id(model_id), "braille_code": "nemeth"}
    report = _compare(spec, tmp_path, vertex_tolerance=_ap_tolerance(model_id))
    print(f"{model_id} nemeth parity", json.dumps(report))
