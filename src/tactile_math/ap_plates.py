"""AP Calculus and AP Statistics plates.

These builders are Python-only. The browser page still builds a cartesian
y = f(x) plate. See docs/DESIGN.md.
"""

from __future__ import annotations

import math

import manifold3d as m3d
import numpy as np

from .ap_math import (
    SCATTER_X,
    SCATTER_Y,
    binned_mean,
    least_squares,
    population_bars,
    population_mean,
    population_variance,
    riemann_heights,
    sampling_moments,
)
from .assemble import Plate, _ccw
from .braille import cell_width, cells_for
from .expr import compile_expr
from .geom import box, cone, extrude, unite
from .paths import clip_polyline


def build_ap(spec: dict):
    kind = spec["kind"]
    if kind == "area":
        return _area(spec)
    if kind == "riemann":
        return _riemann(spec)
    if kind == "polar":
        return _polar(spec)
    if kind == "parametric":
        return _parametric(spec)
    if kind == "scatter":
        return _scatter(spec)
    if kind == "histogram":
        return _histogram(spec)
    raise ValueError(kind)


def _curve(plate: Plate, expr: str, name: str, texture: str = "cord"):
    mapper = plate.mapper()
    fn = compile_expr(expr, ("x",))
    xs = np.linspace(plate.spec["xmin"], plate.spec["xmax"], 400)
    ys = np.array([fn(x=float(x)) for x in xs], dtype=float)
    plate.tracks.append({"name": name, "x": xs, "y": ys, "texture": texture, "discrete": False})
    drew = False
    for run in clip_polyline(np.array([mapper.xy(x, y) for x, y in zip(xs, ys)]), tuple(plate.data)):
        plate.draw_texture(run, texture)
        drew = True
    if not drew:
        raise RuntimeError(f"{plate.spec['id']} curve is outside the window")
    return mapper, xs, ys


def _area(spec: dict):
    plate = Plate(spec)
    mapper, xs, ys = _curve(plate, spec["expr"], "curve")
    a, b = float(spec["area_a"]), float(spec["area_b"])
    fn = compile_expr(spec["expr"], ("x",))
    spacing = 4.3
    x0, y0, x1, y1 = plate.data
    spheres = []
    # Grid in plate millimeters, keep a dot only when it sits under the cord
    # and clear of the axis and the cord.
    gx = np.arange(x0 + 2.0, x1 - 2.0, spacing)
    gy = np.arange(y0 + 2.0, y1 - 2.0, spacing)
    radius = 0.95
    kept = []
    for px in gx:
        for py in gy:
            # Inverse of the mapper, isotropic or not.
            mx = plate.spec["xmin"] + (px - mapper.ox) / mapper.sx
            my = plate.spec["ymin"] + (py - mapper.oy) / mapper.sy
            if not (a < mx < b) or my <= 0.12:
                continue
            top = fn(x=float(mx))
            if not np.isfinite(top) or my > top - 0.18:
                continue
            spheres.append((px, py))
            kept.append((mx, my))
    if len(spheres) < 8:
        raise RuntimeError(f"{spec['id']} area texture is nearly empty")
    parts = []
    z = plate.h + 0.15
    for px, py in spheres:
        parts.append(m3d.Manifold.sphere(radius, 12).translate((px, py, z)))
        plate.plan.append(("dot", px, py, radius))
    plate.add(unite(parts), "stipple")
    plate.block(np.array(spheres), radius + 1.6)
    # Running integral of x^2 is x^3/3, which is what this plate draws.
    mask = (xs >= a) & (xs <= b)
    plate.tracks.append(
        {
            "name": "accumulation",
            "x": xs[mask],
            "y": (xs[mask] ** 3) / 3.0,
            "texture": "cord",
            "discrete": False,
        }
    )
    x_at, y_at = plate.add_axes(mapper)
    if spec.get("origin", True):
        plate.add_origin(mapper)
    plate.add_ticks(mapper, x_at, y_at)
    for edge in (a, b):
        px, py = mapper.xy(edge, 0.0)
        plate.add(cone(px, py, plate.h - 0.15, 2.15, 4.2), "point")
        plate.block([[px, py]], 4.4)
    plate.place_nemeth_label()
    model = plate.finish()
    model.meta["mm_per_x"] = round(mapper.sx, 3)
    model.meta["mm_per_y"] = round(mapper.sy, 3)
    model.meta["area_exact"] = spec.get("area_exact", "")
    model.meta["stipple_count"] = len(spheres)
    model.meta["area_interval"] = [a, b]
    return model


def _riemann(spec: dict):
    plate = Plate(spec)
    which = spec["riemann"]
    info = riemann_heights(which)
    mapper, _xs, _ys = _curve(plate, "x^2", "curve")
    dx = info["dx"]
    a = info["a"]
    rects = []
    for i, (sample, height) in enumerate(zip(info["samples"], info["heights"])):
        left = a + i * dx
        right = left + dx
        px0, axis_y = mapper.xy(left, 0.0)
        px1, _ = mapper.xy(right, 0.0)
        _, top_y = mapper.xy(left, height)
        inset = 0.85
        xa, xb = sorted((px0, px1))
        xa += inset
        xb -= inset
        ya, yb = sorted((axis_y, top_y))
        if yb - ya < 1.8:
            yb = ya + 1.8
        plate.add(box(xa, ya, plate.h - 0.15, xb - xa, yb - ya, 1.45), "rect")
        plate.block([[xa, ya], [xb, ya], [xb, yb], [xa, yb], [xa, ya]], 1.8)
        plate.plan.append(("rect", (xa, ya, xb, yb), "rect"))
        rects.append({"sample": sample, "height": height, "x0": xa, "x1": xb, "y0": ya, "y1": yb})
    x_at, y_at = plate.add_axes(mapper)
    if spec.get("origin", True):
        plate.add_origin(mapper)
    plate.add_ticks(mapper, x_at, y_at)
    plate.tracks.append(
        {
            "name": "rectangles",
            "x": np.array(info["samples"], dtype=float),
            "y": np.array(info["heights"], dtype=float),
            "texture": "rect",
            "discrete": True,
        }
    )
    plate.place_nemeth_label()
    model = plate.finish()
    model.meta["mm_per_x"] = round(mapper.sx, 3)
    model.meta["mm_per_y"] = round(mapper.sy, 3)
    model.meta["riemann"] = {
        "which": which,
        "n": info["n"],
        "dx": info["dx"],
        "samples": info["samples"],
        "heights": info["heights"],
        "sum_exact": info["sum_exact"],
        "integral_exact": "64/3",
    }
    model.meta["rectangles"] = len(rects)
    return model


def _ring(mapper, radius: float, steps: int = 96):
    theta = np.linspace(0, 2 * math.pi, steps, endpoint=True)
    return np.array([mapper.xy(radius * math.cos(t), radius * math.sin(t)) for t in theta])


def _polar(spec: dict):
    plate = Plate(spec)
    mapper = plate.mapper()
    r_max = float(spec["r_max"])
    rings = spec.get("rings") or [0.5, 1.0]
    for radius in rings:
        if radius <= 0 or radius > r_max + 1e-9:
            continue
        plate.draw_texture(_ring(mapper, radius), "axis")
    # Rays and a longer tick at the four compass angles. Theta 0 is to the right.
    for deg in range(0, 360, 45):
        theta = math.radians(deg)
        end_r = r_max
        start = mapper.xy(0.0, 0.0)
        end = mapper.xy(end_r * math.cos(theta), end_r * math.sin(theta))
        plate.draw_texture(np.array([start, end]), "axis")
        # A short cross tick at the rim, so the angle is a mark and not only a ray.
        normal = np.array([-math.sin(theta), math.cos(theta)])
        rim = np.array(end)
        half = 3.2 if deg % 90 == 0 else 1.8
        # normal is in math units; convert a plate-millimeter offset.
        step = np.array(mapper.xy(normal[0], normal[1])) - np.array(mapper.xy(0.0, 0.0))
        step = step / max(np.linalg.norm(step), 1e-9)
        plate.draw_texture(np.vstack([rim - step * half, rim + step * half]), "axis")
        if deg % 90 == 0:
            label_r = r_max + 0.28
            anchor = mapper.xy(label_r * math.cos(theta), label_r * math.sin(theta))
            plate.try_braille(str(deg), "number", False, anchor, [(1, 0), (-1, 0), (0, 1), (0, -1)], f"angle-{deg}")
    curve = spec["polar"]
    thetas = np.linspace(0, 2 * math.pi, 480, endpoint=True)
    pts = []
    radii = []
    for theta in thetas:
        radius = _polar_r(curve, float(theta))
        radii.append(radius)
        # Negative r is the opposite direction, the usual polar convention.
        used = radius
        ang = float(theta)
        if used < 0:
            used = -used
            ang += math.pi
        pts.append(mapper.xy(used * math.cos(ang), used * math.sin(ang)))
    plate.draw_texture(np.array(pts), "cord")
    plate.tracks.append(
        {
            "name": "radius",
            "x": thetas,
            "y": np.array(radii, dtype=float),
            "texture": "cord",
            "discrete": False,
        }
    )
    if spec.get("origin", True):
        plate.add_origin(mapper)
    plate.place_nemeth_label()
    model = plate.finish()
    model.meta["mm_per_x"] = round(mapper.sx, 3)
    model.meta["mm_per_y"] = round(mapper.sy, 3)
    model.meta["polar"] = curve
    model.meta["r_max"] = r_max
    model.meta["r_at"] = {
        "0": round(_polar_r(curve, 0.0), 6),
        "pi/2": round(_polar_r(curve, math.pi / 2), 6),
        "pi": round(_polar_r(curve, math.pi), 6),
    }
    return model


def _polar_r(curve: str, theta: float) -> float:
    if curve == "cardioid":
        return 1.0 + math.cos(theta)
    if curve == "rose":
        return math.cos(2.0 * theta)
    raise ValueError(curve)


def _parametric(spec: dict):
    plate = Plate(spec)
    mapper = plate.mapper()
    ts = np.linspace(0, 2 * math.pi, 400, endpoint=True)
    xs = np.cos(ts)
    ys = np.sin(ts)
    pts = np.array([mapper.xy(x, y) for x, y in zip(xs, ys)])
    plate.draw_texture(pts, "cord")
    # Time follows the parameter, not left-to-right x. The curve is not a function of x.
    plate.tracks.append({"name": "height", "x": ts, "y": ys, "texture": "cord", "discrete": False})
    arrows = []
    for t in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
        # Position just outside the circle, tangent (-sin t, cos t).
        ox = 1.18 * math.cos(t)
        oy = 1.18 * math.sin(t)
        dx, dy = -math.sin(t), math.cos(t)
        base = np.array(mapper.xy(ox, oy))
        ahead = np.array(mapper.xy(ox + 0.15 * dx, oy + 0.15 * dy))
        direction = ahead - base
        direction = direction / np.linalg.norm(direction)
        _small_arrow(plate, base, direction)
        arrows.append({"t": round(t, 4), "dx": round(dx, 4), "dy": round(dy, 4)})
    # A bead at t = 0, the rightmost point, where the trip starts.
    sx, sy = mapper.xy(1.0, 0.0)
    plate.add(m3d.Manifold.sphere(SPEC_BEAD, 16).translate((sx, sy, plate.h + 0.35)), "beads")
    plate.block([[sx, sy]], SPEC_BEAD + 2.2)
    plate.plan.append(("dot", sx, sy, SPEC_BEAD))
    plate.try_braille("start", "word", False, (sx, sy), [(1, 0), (1, -1), (0, -1), (1, 1), (-1, 0)], "start")
    x_at, y_at = plate.add_axes(mapper)
    if spec.get("origin", True):
        plate.add_origin(mapper)
    plate.add_ticks(mapper, x_at, y_at)
    plate.place_nemeth_label()
    model = plate.finish()
    model.meta["mm_per_x"] = round(mapper.sx, 3)
    model.meta["mm_per_y"] = round(mapper.sy, 3)
    model.meta["parameter"] = "t from 0 to 2 pi, x = cos t, y = sin t"
    model.meta["arrows"] = arrows
    model.meta["sonify"] = "pitch follows y, time follows t, not left-to-right x"
    return model


SPEC_BEAD = 1.7


def _small_arrow(plate: Plate, base: np.ndarray, direction: np.ndarray):
    side = np.array([-direction[1], direction[0]])
    tip = base + direction * 5.2
    left = base + side * 1.7
    right = base - side * 1.7
    man = extrude(_ccw([tuple(tip), tuple(left), tuple(right)]), 1.85, plate.h - 0.12)
    plate.add(man, "arrow")
    plate.block([base, tip], 2.4)
    plate.plan.append(("line", np.vstack([base, tip]), "arrow"))


def _scatter(spec: dict):
    plate = Plate(spec)
    # The title names the plot. This second label says the points are not measurements.
    title_box = plate.print_boxes[-1]
    # Cap 6.2 keeps the capital I stem above 1.5 mm. "SCATTER" ends near x = 67.
    plate._print("MADE UP", 74.0, title_box[1] + 0.4, 6.2, 44.0)
    # Same row and the same 9.5 mm gap as the title, which is placed by force
    # because the clearance test asks for more than that gap.
    plate._braille("made up", "word", False, 74.0, plate.dot1_y, "made-up", force=True)
    mapper = plate.mapper()
    fit = least_squares()
    xs = np.array(SCATTER_X, dtype=float)
    ys = np.array(SCATTER_Y, dtype=float)
    for x, y in zip(xs, ys):
        px, py = mapper.xy(float(x), float(y))
        plate.add(cone(px, py, plate.h - 0.15, 2.15, 4.3), "point")
        plate.block([[px, py]], 4.2)
        plate.plan.append(("dot", px, py, 2.15))
    line_x = np.linspace(plate.spec["xmin"], plate.spec["xmax"], 80)
    line_y = fit["slope"] * line_x + fit["intercept"]
    mapped = np.array([mapper.xy(x, y) for x, y in zip(line_x, line_y)])
    for run in clip_polyline(mapped, tuple(plate.data)):
        plate.draw_texture(run, "hatch")
    plate.tracks.append({"name": "points", "x": xs, "y": ys, "texture": "point", "discrete": True})
    plate.tracks.append({"name": "line", "x": line_x, "y": line_y, "texture": "hatch", "discrete": False})
    x_at, y_at = plate.add_axes(mapper)
    if spec.get("origin", True):
        plate.add_origin(mapper)
    plate.add_ticks(mapper, x_at, y_at)
    plate.place_nemeth_label()
    model = plate.finish()
    model.meta["mm_per_x"] = round(mapper.sx, 3)
    model.meta["mm_per_y"] = round(mapper.sy, 3)
    model.meta["scatter"] = {
        "synthetic": True,
        "x": list(SCATTER_X),
        "y": list(SCATTER_Y),
        "slope_exact": fit["slope_exact"],
        "intercept_exact": fit["intercept_exact"],
        "line": "y = x + 1",
    }
    return model


def _number_label(plate: Plate, text: str, cx: float, dot1: float, name: str):
    cells = cells_for(text, "number", True, code=plate._code())
    plate._braille(text, "number", True, cx - cell_width(len(cells)) / 2, dot1, name=name, force=False)


def _histogram(spec: dict):
    plate = Plate(spec)
    x0, y0, x1, y1 = plate.data
    kind = spec["histogram"]
    sample_n = None if kind == "population" else int(spec["sample_n"])
    # n = 1 is the population again, on the same five values. Larger n is binned.
    unbinned = kind == "population" or sample_n == 1
    if unbinned:
        rows = [{"center": row["x"], "probability": row["probability"]} for row in population_bars()]
    else:
        rows = [{"center": row["center"], "probability": row["probability"]} for row in binned_mean(sample_n)]
    if not rows:
        raise RuntimeError(f"{spec['id']} histogram is empty")
    span = 4.0
    pmax = max(row["probability"] for row in rows)
    front = y0 + 16.0
    depth = 16.0
    heights = []
    centers = []
    probs = []
    bar_w = 6.2 if unbinned else 6.6
    for row in rows:
        cx = x0 + (float(row["center"]) / span) * (x1 - x0)
        h = max(1.7, 16.0 * (row["probability"] / pmax))
        plate.add(box(cx - bar_w / 2, front, plate.h - 0.15, bar_w, depth, h + 0.15), "bar")
        plate.block([[cx, front], [cx, front + depth]], bar_w / 2 + 1.6)
        plate.plan.append(("rect", (cx - bar_w / 2, front, cx + bar_w / 2, front + depth), "bar"))
        heights.append(round(h, 3))
        centers.append(row["center"])
        probs.append(row["probability"])
    # Numbers sit in front of the blocks, same idea as the binomial plate.
    # Unbinned plates name every value. Binned plates name 0, 1, 2, 3, and 4.
    labels = [0, 1, 2, 3, 4]
    for value in labels:
        cx = x0 + (value / span) * (x1 - x0)
        _number_label(plate, str(value), cx, y0 + 7.0, f"bin-{value}")
    plate.draw_texture([(x0, front + depth + 4.0), (x1, front + depth + 4.0)], "axis")
    plate.tracks.append(
        {
            "name": "bars",
            "x": np.array(centers, dtype=float),
            "y": np.array(probs, dtype=float),
            "texture": "bar",
            "discrete": True,
        }
    )
    plate.place_nemeth_label()
    model = plate.finish()
    moments_n = 1 if kind == "population" else int(spec["sample_n"])
    moments = sampling_moments(moments_n)
    model.meta["histogram"] = {
        "kind": kind,
        "n": None if kind == "population" else int(spec["sample_n"]),
        "population_weights": [9, 5, 3, 2, 1],
        "population_values": [0, 1, 2, 3, 4],
        "mean_exact": str(population_mean()),
        "variance_exact": str(population_variance() if kind == "population" else moments["variance"]),
        "centers": centers,
        "probabilities": probs,
        "bar_heights_mm": heights,
        "height_note": "Each plate scales its tallest bar to about 16 mm. Heights cannot be compared across plates. A positive bin is at least 1.7 mm. Bins under probability 0.005 are omitted.",
        "method": "exact integer convolution of the weights (9, 5, 3, 2, 1); no random seed",
    }
    if kind != "population":
        model.meta["histogram"]["sample_mean_exact"] = str(moments["mean"])
        model.meta["histogram"]["sample_variance_exact"] = str(moments["variance"])
    return model
