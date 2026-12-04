"""AP Calculus and AP Statistics plates.

site/js/ap-plates.js ports these builders to the browser page, step for
step. tests/test_browser_parity.py compares the two meshes. Change both
together. See docs/DESIGN.md.
"""

from __future__ import annotations

import math

import manifold3d as m3d
import numpy as np

from .ap_math import (
    SAMPLING_BIN_WIDTH,
    SAMPLING_CUTOFF,
    SAMPLING_SCALE,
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
from .assemble import SPEC, Plate, _ccw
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


def _expand_plot(plate: Plate) -> None:
    """Open the field between the title clearance and the scale bar.

    The title, notch, home dome, label window, and scale bar stay where
    the other plates put them. The graph uses the rectangle that is left.
    """
    y0 = max(float(plate.data[1]), plate.braille_floor + 1.5)
    plate.data = [18.0, y0, 116.0, 100.0]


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
    _expand_plot(plate)
    mapper, xs, ys = _curve(plate, spec["expr"], "curve")
    a, b = float(spec["area_a"]), float(spec["area_b"])
    fn = compile_expr(spec["expr"], ("x",))
    # Step in plate millimeters so the thin part of the area, near x = 0,
    # still receives a dot. A uniform plate-millimeter grid missed that part
    # because one y unit was only a couple of millimeters.
    dx = 3.1 / mapper.sx
    dy = 3.1 / mapper.sy
    spheres = []
    math_x = []
    x = a + dx * 0.45
    while x < b - dx * 0.2:
        top = float(fn(x=float(x)))
        if top > 0.03:
            y = min(dy * 0.45, top * 0.55)
            placed = False
            while y < top - 0.03:
                px, py = mapper.xy(x, y)
                spheres.append((px, py))
                math_x.append(x)
                placed = True
                y += dy
            if not placed:
                px, py = mapper.xy(x, max(top * 0.5, 0.04))
                spheres.append((px, py))
                math_x.append(x)
        x += dx
    if len(spheres) < 8 or min(math_x) > 0.8 or max(math_x) < 3.6:
        raise RuntimeError(f"{spec['id']} area texture does not span the interval")
    radius = 0.85
    parts = []
    z = plate.h + 0.15
    for px, py in spheres:
        parts.append(m3d.Manifold.sphere(radius, 12).translate((px, py, z)))
        plate.plan.append(("dot", px, py, radius))
    plate.add(unite(parts), "stipple")
    plate.block(np.array([(px, py) for px, py in spheres]), 2.2)
    # The upper left of this window is empty. Name the dots there, in print and braille.
    label_x, label_y = mapper.xy(1.15, 12.2)
    area_box = plate._print("AREA", label_x, label_y, 6.0, 32.0)
    # Under the print and left of the cord, where y = x^2 is still low.
    plate._braille("area", "word", False, 34.0, area_box[1] - 16.0, "area-key", force=False)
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
    model.meta["stipple_x_math"] = [round(min(math_x), 3), round(max(math_x), 3)]
    return model


def _riemann(spec: dict):
    plate = Plate(spec)
    _expand_plot(plate)
    which = spec["riemann"]
    info = riemann_heights(which)
    # Rectangles first, then the cord, so the curve is the taller texture.
    mapper = plate.mapper()
    dx = info["dx"]
    a = info["a"]
    rects = []
    gap = 2.2
    prev_length = 0.0
    for i, (sample, height) in enumerate(zip(info["samples"], info["heights"])):
        left = a + i * dx
        right = left + dx
        px0, axis_y = mapper.xy(left, 0.0)
        px1, _ = mapper.xy(right, 0.0)
        xa, xb = sorted((px0, px1))
        xa += gap / 2
        xb -= gap / 2
        if xb - xa < 6.0:
            raise RuntimeError(f"{spec['id']} rectangle is narrower than 6 mm")
        if height <= 1e-9:
            # The cord leaves the axis inside this interval, so a short filled
            # bar is hidden under it. The frame's top rail clears the cord at
            # the right edge of the interval, with 2 mm to spare.
            math_right = right - (gap / 2) / mapper.sx
            curve_y = axis_y + (math_right ** 2) * mapper.sy
            rail_bottom = curve_y + SPEC["cord_radius"] + 2.0
            ya, yb = axis_y, rail_bottom + 2.6
            _zero_frame(plate, xa, xb, ya, yb)
            kind = "zero-marker"
        else:
            _, top_y = mapper.xy(left, height)
            ya, yb = axis_y, top_y
            if yb < ya:
                ya, yb = yb, ya
            # A filled rectangle is at least 6 mm, and at least 3 mm taller
            # than the previous one, so neighboring rectangles stay distinct.
            if yb - ya < 6.0:
                yb = ya + 6.0
            if yb - ya < prev_length + 3.0:
                yb = ya + prev_length + 3.0
            plate.add(box(xa, ya, plate.h - 0.15, xb - xa, yb - ya, 1.2), "rect")
            kind = "bar"
        plate.block([[xa, ya], [xb, ya], [xb, yb], [xa, yb], [xa, ya]], 1.6)
        plate.plan.append(("rect", (xa, ya, xb, yb), kind))
        prev_length = yb - ya
        rects.append(
            {
                "sample": sample,
                "height": height,
                "kind": kind,
                "width_mm": round(xb - xa, 3),
                "length_mm": round(yb - ya, 3),
                "gap_mm": gap,
            }
        )
    _curve(plate, "x^2", "curve")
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
    model.meta["rectangle_geometry"] = rects
    return model


def _zero_frame(plate: Plate, xa: float, xb: float, ya: float, yb: float) -> None:
    """Open rectangle for a zero Riemann height.

    The top rail clears the cord. Posts come down toward the axis. Domes on
    the rail keep this from feeling like the smooth slab of a positive height.
    """
    stroke = 2.6
    z0 = plate.h - 0.15
    depth = 1.15
    rail_y = yb - stroke
    plate.add(box(xa, rail_y, z0, xb - xa, stroke, depth), "stipple")
    post_h = rail_y - (ya + 1.2)
    if post_h > 1.0:
        plate.add(box(xa, ya + 1.2, z0, stroke, post_h, depth), "stipple")
        plate.add(box(xb - stroke, ya + 1.2, z0, stroke, post_h, depth), "stipple")
    parts = []
    radius = 1.3
    z = plate.h + 0.45
    x = xa + radius + 0.6
    while x <= xb - radius - 0.4:
        parts.append(m3d.Manifold.sphere(radius, 12).translate((x, rail_y + stroke / 2, z)))
        x += 3.4
    if len(parts) < 3:
        raise RuntimeError("zero-height frame has fewer than 3 rail domes")
    plate.add(unite(parts), "stipple")


def _ring(mapper, radius: float, steps: int = 96):
    theta = np.linspace(0, 2 * math.pi, steps, endpoint=True)
    return np.array([mapper.xy(radius * math.cos(t), radius * math.sin(t)) for t in theta])


def _polar(spec: dict):
    plate = Plate(spec)
    _expand_plot(plate)
    mapper = plate.mapper()
    r_max = float(spec["r_max"])
    rings = spec.get("rings") or [1.0]
    for radius in rings:
        if radius <= 0 or radius > r_max + 1e-9:
            continue
        plate.draw_texture(_ring(mapper, radius), "grid")
    # Eight low spokes. Theta 0 is to the right. The spoke is the angle mark.
    for deg in range(0, 360, 45):
        theta = math.radians(deg)
        end = mapper.xy(r_max * math.cos(theta), r_max * math.sin(theta))
        plate.draw_texture(np.array([mapper.xy(0.0, 0.0), end]), "grid")
        if deg % 90 == 0:
            # 90 and 270 are tried only straight beyond the end of their own
            # spoke. Sliding sideways put 270 under the 225 degree spoke, which
            # reads as the wrong angle, so a number that does not fit there is
            # recorded as dropped. The spoke is still there.
            if deg == 270:
                anchor = mapper.xy(0.0, -r_max)
                prefs = [(0, -1)]
            elif deg == 90:
                anchor = mapper.xy(0.0, r_max)
                prefs = [(0, 1)]
            elif deg == 0:
                anchor = mapper.xy(r_max + 0.28, 0.2)
                prefs = [(1, 0), (1, 1), (1, -1)]
            else:
                anchor = mapper.xy(-(r_max + 0.28), 0.2)
                prefs = [(-1, 0), (-1, 1), (-1, -1)]
            plate.try_braille(str(deg), "number", False, anchor, prefs, f"angle-{deg}")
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
    _expand_plot(plate)
    # Square plot on the left, so the word "start" has a margin on the right.
    y0 = plate.data[1]
    side = min(plate.data[3] - y0, 64.0)
    plate.data = [20.0, y0, 20.0 + side, y0 + side]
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
    x_at, y_at = plate.add_axes(mapper)
    if spec.get("origin", True):
        plate.add_origin(mapper)
    plate.add_ticks(mapper, x_at, y_at)
    # The bead sits where the x axis meets its arrowhead, so the word goes
    # after the axes and steps up (then down) off the arrowhead. It is placed
    # nearer the bead than the pi/4 arrow; before, "start" was tried first
    # and the axis was drawn through its first choice.
    plate.try_braille(
        "start",
        "word",
        False,
        (sx + START_SHIFT, sy),
        [(1, 1), (1, -1)],
        "start",
    )
    plate.place_nemeth_label()
    model = plate.finish()
    model.meta["mm_per_x"] = round(mapper.sx, 3)
    model.meta["mm_per_y"] = round(mapper.sy, 3)
    model.meta["parameter"] = "t from 0 to 2 pi, x = cos t, y = sin t"
    model.meta["arrows"] = arrows
    model.meta["sonify"] = "pitch follows y, time follows t, not left-to-right x"
    return model


SPEC_BEAD = 1.7
START_SHIFT = 11.0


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
    _expand_plot(plate)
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
    dome_r = 1.7
    centers = []
    for x, y in zip(xs, ys):
        px, py = mapper.xy(float(x), float(y))
        plate.add(m3d.Manifold.sphere(dome_r, 16).translate((px, py, plate.h + 0.55)), "point")
        plate.block([[px, py]], dome_r + 2.4)
        plate.plan.append(("dot", px, py, dome_r))
        centers.append(np.array([px, py]))
    line_x = np.linspace(max(plate.spec["xmin"], 0.2), min(plate.spec["xmax"], 9.0), 120)
    line_y = fit["slope"] * line_x + fit["intercept"]
    mapped = np.array([mapper.xy(x, y) for x, y in zip(line_x, line_y)])
    for run in clip_polyline(mapped, tuple(plate.data)):
        for piece in _split_around(run, centers, dome_r + 3.0):
            plate.draw_texture(piece, "hatch")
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


def _split_around(run: np.ndarray, centers: list, radius: float) -> list:
    """Drop the part of a polyline that comes within ``radius`` of a point."""
    pieces = []
    current = []
    for point in run:
        hit = any(float(np.linalg.norm(point - center)) < radius for center in centers)
        if hit:
            if len(current) >= 2:
                pieces.append(np.array(current))
            current = []
        else:
            current.append(point)
    if len(current) >= 2:
        pieces.append(np.array(current))
    return pieces


def _number_label(plate: Plate, text: str, cx: float, dot1: float, name: str):
    cells = cells_for(text, "number", True, code=plate._code())
    plate._braille(text, "number", True, cx - cell_width(len(cells)) / 2, dot1, name=name, force=False)


SPARSE_BAR_WIDTH = 6.2
HIST_BASELINE_RISE = 11.0
HIST_LABEL_DOT1 = 4.5
HIST_TICK_BELOW = 2.4
HIST_LEFT_INSET = 10.0
HIST_RIGHT_INSET = 6.0


def _histogram(spec: dict):
    plate = Plate(spec)
    _expand_plot(plate)
    x0, y0, x1, y1 = plate.data
    kind = spec["histogram"]
    sample_n = None if kind == "population" else int(spec["sample_n"])
    if kind == "population":
        rows = [{"center": float(row["x"]), "probability": row["probability"]} for row in population_bars()]
    else:
        rows = [
            {"center": row["center"], "probability": row["probability"]}
            for row in binned_mean(sample_n, width=SAMPLING_BIN_WIDTH, cutoff=SAMPLING_CUTOFF)
        ]
    if len(rows) < 4:
        raise RuntimeError(f"{spec['id']} histogram does not have enough bars to show the shape")
    # Length in the plate plane, upward from a baseline. Same millimeters per
    # probability on the population and on n = 1, 5, and 30.
    scale = float(SAMPLING_SCALE)
    # The bin numbers sit just above the braille floor, and the baseline
    # 2.5 mm above their dots, so the shared scale gets the height.
    baseline = y0 + HIST_BASELINE_RISE
    full = y1 - 6.0 - baseline
    if full < 36.0:
        raise RuntimeError(f"{spec['id']} bar scale is shorter than 36 mm")
    # 0 and 4 are bar centers. The right end stops where the braille 4 still
    # fits on the plate; the left end leaves the y ticks 2 mm clear of a
    # 6.2 mm bar at 0.
    left = x0 + HIST_LEFT_INSET
    right = x1 - HIST_RIGHT_INSET
    span = 4.0
    slot = (right - left) / (span / float(SAMPLING_BIN_WIDTH))
    gap = 2.05
    bar_w = slot - gap
    if bar_w < 2.0 or gap < 2.0:
        raise RuntimeError(f"{spec['id']} bars would be {bar_w:.2f} mm wide with a {gap:.2f} mm gap")
    # A bar with no neighbor in the next slot gets wider, up to the 6 mm
    # raised width the Riemann rectangles use, while keeping the 2 mm gap to
    # the nearest bar. Adjacent one-fifth bins (n = 5 and 30) stay at the slot
    # width: on the shared 0 to 4 axis there is no room for more.
    xs = [left + (float(row["center"]) / span) * (right - left) for row in rows]
    widths = []
    for i, cx in enumerate(xs):
        room = min(abs(cx - other) for j, other in enumerate(xs) if j != i) - gap
        edge = 2.0 * (SPEC["plate_w"] - 2.0 - cx)
        widths.append(round(max(bar_w, min(SPARSE_BAR_WIDTH, room, edge)), 3))
    gaps = [xs[i + 1] - xs[i] - (widths[i] + widths[i + 1]) / 2 for i in range(len(xs) - 1)]
    if min(gaps) < 2.0:
        raise RuntimeError(f"{spec['id']} bars would be {min(gaps):.2f} mm apart")
    heights = []
    centers = []
    probs = []
    for row, cx, bw in zip(rows, xs, widths):
        length = full * (float(row["probability"]) / scale)
        if length < 2.4:
            length = 2.4
        plate.add(box(cx - bw / 2, baseline, plate.h - 0.15, bw, length, 1.15), "bar")
        if length >= 7.0:
            bumps = []
            y = baseline + 2.4
            while y < baseline + length - 1.6:
                bumps.append(m3d.Manifold.sphere(0.7, 10).translate((cx, y, plate.h + 0.85)))
                y += 3.4
            if bumps:
                plate.add(unite(bumps), "stipple")
        plate.block([[cx, baseline], [cx, baseline + length]], bw / 2 + 1.2)
        plate.plan.append(("rect", (cx - bw / 2, baseline, cx + bw / 2, baseline + length), "bar"))
        heights.append(round(length, 3))
        centers.append(row["center"])
        probs.append(row["probability"])
    plate.draw_texture([(left - 6.0, baseline), (right + 2.0, baseline)], "axis")
    # A few y ticks on the shared scale. 50 is probability 1/2. 25 is 1/4.
    for prob, text in ((0.25, "25"), (0.50, "50")):
        ty = baseline + full * (prob / scale)
        plate.draw_texture([(left - 10.5, ty), (left - SPARSE_BAR_WIDTH / 2 - 2.0, ty)], "axis")
        plate._print(text, 6.5, ty - 1.5, 6.0, 14.0)
        plate._braille(text, "number", True, 6.2, ty - 12.5, f"y-{text}", force=False)
    for value in (0, 1, 2, 3, 4):
        cx = left + (value / span) * (right - left)
        plate.draw_texture([(cx, baseline - HIST_TICK_BELOW), (cx, baseline + 1.2)], "axis")
        _number_label(plate, str(value), cx, y0 + HIST_LABEL_DOT1, f"bin-{value}")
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
        "bar_lengths_mm": heights,
        "bar_heights_mm": heights,
        "mm_per_probability": round(full / scale, 3),
        "scale_probability": scale,
        "baseline_y_mm": round(baseline, 3),
        "bar_width_mm": round(min(widths), 3),
        "bar_widths_mm": widths,
        "bar_gap_mm": round(min(gaps), 3),
        "width_note": "Bar width is not data. Bars in adjacent one-fifth bins are the slot width less a 2.05 mm gap. A bar with no neighbor in the next slot is widened up to 6.2 mm, keeping at least 2 mm to the nearest bar.",
        "height_note": "Bar length, measured up the plate from the baseline, is probability on one shared scale: 50 percent is full length. The population plate and the n = 1, 5, and 30 plates use that scale. A bar shorter than 2.4 mm is drawn at 2.4 mm. Bins under probability 0.01 are omitted.",
        "method": "exact integer convolution of the weights (9, 5, 3, 2, 1); no random seed",
    }
    if kind != "population":
        model.meta["histogram"]["sample_mean_exact"] = str(moments["mean"])
        model.meta["histogram"]["sample_variance_exact"] = str(moments["variance"])
    return model
