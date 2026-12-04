"""Build one printable plate or tile from a catalog entry."""

from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np
import manifold3d as m3d

from .braille import cell_width, cells_for, ink_bounds, layout_cells
from .expr import compile_expr
from .geom import box, cone, cylinder_between, extrude, heightfield, ribbon, tube, unite
from .paths import box_hits_polylines, clip_polyline, resample, walk
from .spec import SPEC
from .text3d import fit_cap, raised_text

TILE = {
    "w": 74.0,
    "d": 52.0,
    "h": 3.2,
    "gap": 0.8,
    "floor_cut": 1.8,
    "clip_tile": 9.5,
    "clip_recess": 6.0,
    "pin_r": 1.85,
    "hole_r": 2.35,
    "pin_h": 2.3,
    "origin": (23.0, 40.0),
}


def tile_pin_locals():
    d = TILE["d"]
    return [(6.8, 6.8), (6.8, d - 6.8), (TILE["w"] - 16.5, 6.8)]


def _outline(w, d, clip):
    return [(0.0, 0.0), (w, 0.0), (w, d - clip), (w - clip, d), (0.0, d)]


def _ccw(points):
    p = np.asarray(points, float)
    area = 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1))
    seq = points if area > 0 else list(reversed(points))
    return m3d.CrossSection([seq])


def _sub(a, b):
    man = m3d.Manifold.batch_boolean([a, b], m3d.OpType.Subtract)
    if man.is_empty() or not str(man.status()).endswith("NoError"):
        raise RuntimeError(f"subtract failed: {man.status()}")
    return man


@dataclass
class Model:
    id: str
    manifold: object
    parts: list
    dots: list
    tracks: list
    meta: dict
    plan: list = field(default_factory=list)


class Plate:
    def __init__(self, spec: dict):
        self.spec = spec
        self.h = SPEC["plate_h"]
        self.buckets: dict[str, list] = defaultdict(list)
        self.dots: list[dict] = []
        self.obstacles: list[np.ndarray] = []
        self.pads: list[float] = []
        self.label_boxes: list[tuple] = []
        self.print_boxes: list[tuple] = []
        self.placed: list[str] = []
        self.dropped: list[str] = []
        self.tracks: list[dict] = []
        self.plan: list = []
        self.warnings: list[str] = []
        self.axis_y_retry = None
        r = SPEC["dot_diameter"] / 2
        self.dot1_y = SPEC["edge_margin"] + r + 2 * SPEC["dot_spacing"]
        self._chrome()

    def add(self, man, role: str):
        self.buckets[role].append(man)

    def _chrome(self):
        w, d, h = SPEC["plate_w"], SPEC["plate_d"], self.h
        body = extrude(_ccw([(0, 0), (w, 0), (w, d), (0, d)]), h, 0.0)
        clip = SPEC["clip"]
        body = _sub(body, extrude(_ccw([(w - clip, d + 1), (w + 1, d + 1), (w + 1, d - clip)]), h + 0.6, -0.3))
        nx, ny, nw, nd = SPEC["notch"]
        body = _sub(body, box(nx, ny - 0.4, -0.3, nw, nd + 0.4, h + 0.6))
        for y in SPEC["dovetail_ys"]:
            body = _sub(body, extrude(_ccw(self._dovetail("slot", y)), h + 0.6, -0.3))
        tongues = [extrude(_ccw(self._dovetail("tongue", y)), h, 0.0) for y in SPEC["dovetail_ys"]]
        body = unite([body, *tongues])
        self.add(body, "base")
        hx, hy = SPEC["home_xy"]
        hr = SPEC["home_radius"]
        home = m3d.Manifold.sphere(hr, 24).translate((hx, hy, h + 1.65 - hr))
        self.add(home, "home")
        self._ring()
        self._scale_bar()
        self._title()
        self.braille_floor = self.print_top + SPEC["print_braille_gap"]
        key = self.spec.get("key") or []
        self.data = [28.0, max(34.0, self.braille_floor + 1.0), 110.0, 93.0]
        self.key_band = None
        if key:
            self.data[3] = 74.0
            self.key_band = (self.data[0], 78.0, self.data[2], 93.0)
            self._key(key)

    def _dovetail(self, kind: str, y: float):
        depth = SPEC["dovetail_depth"]
        base = SPEC["dovetail_base"] / 2
        tip = SPEC["dovetail_tip"] / 2
        c = SPEC["dovetail_clearance"] if kind == "slot" else 0.0
        if kind == "tongue":
            x0, x1 = SPEC["plate_w"] - 0.25, SPEC["plate_w"] + depth
            return [(x0, y - base), (x1, y - tip), (x1, y + tip), (x0, y + base)]
        x0, x1 = -0.6, depth
        return [
            (x0, y - (base + c)),
            (x1, y - (tip + c)),
            (x1, y + (tip + c)),
            (x0, y + (base + c)),
        ]

    def _ring(self):
        x, y, s = SPEC["window"]
        wall = SPEC["window_wall"]
        outer = _ccw([(x, y), (x + s, y), (x + s, y + s), (x, y + s)])
        inner = _ccw(
            [
                (x + wall, y + wall),
                (x + s - wall, y + wall),
                (x + s - wall, y + s - wall),
                (x + wall, y + s - wall),
            ]
        )
        ring = extrude(outer - inner, 1.25, self.h - 0.12)
        self.add(ring, "window")
        self.plan.append(("rect", (x, y, x + s, y + s), "window"))

    def _scale_bar(self):
        x, y, length, thick = SPEC["scale_bar"]
        z = self.h - 0.1
        self.add(box(x, y - thick / 2, z, length, thick, 1.35), "scale")
        self.add(box(x, y - 3.2, z, 1.7, 6.4, 1.35), "scale")
        self.add(box(x + length - 1.7, y - 3.2, z, 1.7, 6.4, 1.35), "scale")
        self._print("20", SPEC["scale_caption_xy"][0], SPEC["scale_caption_xy"][1], 7.0, 16.0)

    def _title(self):
        text = self.spec["title_print"]
        cap = fit_cap(text, SPEC["title_cap"], SPEC["title_max_width"])
        man, (width, top) = raised_text(text, cap, 1.15)
        x = SPEC["title_print_x"]
        # Braille sits below the print with the signage gap.
        r = SPEC["dot_diameter"] / 2
        braille_top = self.dot1_y + r
        baseline = braille_top + SPEC["print_braille_gap"]
        self.add(man.translate((x, baseline, self.h - 0.12)), "text")
        self.print_top = baseline + top
        self.print_boxes.append((x - 0.4, baseline - 0.4, x + width + 0.4, baseline + top + 0.4))
        self.plan.append(("rect", self.print_boxes[-1], "text"))
        self._braille(
            self.spec["title_braille"],
            "word",
            False,
            SPEC["title_braille_x"],
            self.dot1_y,
            name="title",
            force=True,
        )
        self.meta_cap = cap

    def _print(self, text, x, baseline, cap, max_width):
        cap = fit_cap(text, cap, max_width)
        man, (width, top) = raised_text(text, cap, 1.05)
        self.add(man.translate((x, baseline, self.h - 0.1)), "text")
        box_ = (x - 0.3, baseline - 0.3, x + width + 0.3, baseline + top + 0.3)
        self.print_boxes.append(box_)
        self.plan.append(("rect", box_, "text"))
        return box_

    def _code(self) -> str:
        return self.spec.get("braille_code", "ueb")

    def place_nemeth_label(self):
        """Place ``nemeth_label`` only when this build opted into Nemeth.

        The committed plates stay UEB, so this runs only for an explicit
        ``--braille-code nemeth`` build. The cells are the experimental
        encoder. If the label does not fit, it is recorded as dropped.
        """
        label = self.spec.get("nemeth_label")
        if self._code() != "nemeth" or not label:
            return
        x0, y0, x1, y1 = self.data
        self.try_braille(
            label,
            "expression",
            False,
            ((x0 + x1) / 2, min(y1 - 1.0, 90.0)),
            [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, 1)],
            "nemeth-label",
        )

    def _braille(self, text, mode, numeric, x, dot1_y, name, force=False):
        cells = cells_for(text, mode, numeric, code=self._code())
        dots = layout_cells(cells, x, dot1_y)
        bounds = ink_bounds(dots)
        if bounds is None:
            return False
        if not force:
            if bounds[1] < self.braille_floor or not self._label_ok(bounds):
                self.dropped.append(name)
                return False
        self._commit_dots(dots, bounds, name)
        return True

    def _commit_dots(self, dots, bounds, name):
        r_base = SPEC["dot_diameter"] / 2
        h = SPEC["dot_height"]
        radius = (r_base ** 2 + h ** 2) / (2 * h)
        zc = self.h + h - radius
        for dot in dots:
            sphere = m3d.Manifold.sphere(radius, 16).translate((dot["x"], dot["y"], zc))
            self.add(sphere, "braille")
            self.dots.append({**dot, "z": self.h, "h": h, "d": SPEC["dot_diameter"]})
            self.plan.append(("dot", dot["x"], dot["y"], r_base))
        self.label_boxes.append(bounds)
        self.placed.append(name)

    def block(self, points, pad: float):
        arr = np.asarray(points, dtype=float)
        # Store a thickened polyline by testing the raw line against a padded label box.
        # pad is applied by expanding the copy of the line into a rectangle-per-segment
        # via the hit test: we expand the LABEL, so store pad by inflating points' test
        # in _label_ok. Easiest: expand obstacles into a dense sample plus pad stored
        # as extra radius by resampling and using a fat test. Implemented below.
        self.obstacles.append(arr)
        self.pads.append(pad)

    def _label_ok(self, bounds) -> bool:
        x0, y0, x1, y1 = bounds
        if x0 < 3 or y0 < 3 or x1 > 117 or y1 > 97.5:
            return False
        for px0, py0, px1, py1 in self.print_boxes:
            if not (x1 < px0 - 9.5 or x0 > px1 + 9.5 or y1 < py0 - 9.5 or y0 > py1 + 9.5):
                return False
        for other in self.label_boxes:
            if not (x1 < other[0] - 2.2 or x0 > other[2] + 2.2 or y1 < other[1] - 2.2 or y0 > other[3] + 2.2):
                return False
        for poly, pad in zip(self.obstacles, self.pads):
            if box_hits_polylines(bounds, [poly], pad):
                return False
        return True

    def try_braille(self, text, mode, numeric, anchor, prefs, name) -> bool:
        cells = cells_for(text, mode, numeric, code=self._code())
        if not cells:
            return False
        width = cell_width(len(cells))
        height = 2 * SPEC["dot_spacing"] + SPEC["dot_diameter"]
        r = SPEC["dot_diameter"] / 2
        for dist in (9.0, 12.0, 15.0, 18.0):
            for ux, uy in prefs:
                cx = anchor[0] + ux * dist
                cy = anchor[1] + uy * dist
                origin_x = cx - width / 2
                dot1 = cy + height / 2 - r
                dots = layout_cells(cells, origin_x, dot1)
                bounds = ink_bounds(dots)
                if bounds and bounds[1] >= self.braille_floor and self._label_ok(bounds):
                    self._commit_dots(dots, bounds, name)
                    return True
        self.dropped.append(name)
        return False

    def _key(self, entries):
        x0, y0, x1, y1 = self.key_band
        n = len(entries)
        slot = (x1 - x0) / n
        for i, entry in enumerate(entries):
            cx = x0 + (i + 0.5) * slot
            sample = np.array([[cx - 8.0, 88.5], [cx + 8.0, 88.5]])
            self.draw_texture(sample, entry["texture"], register=True)
            word = entry["braille"]
            cells = cells_for(word, "word", False, code=self._code())
            width = cell_width(len(cells))
            self._braille(word, "word", False, cx - width / 2, 80.6, name=f"key-{word}", force=False)

    def mapper(self):
        x0, y0, x1, y1 = self.data
        s = self.spec
        return Mapper(s["xmin"], s["xmax"], s["ymin"], s["ymax"], (x0, y0, x1, y1), s.get("isotropic", False))

    def draw_texture(self, points, texture: str, register=True):
        pts = np.asarray(points, dtype=float)
        if len(pts) < 2:
            return
        z_embed = self.h - 0.2
        if texture == "cord":
            radius = SPEC["cord_radius"]
            path = resample(pts, 1.35)
            z = self.h + radius - 0.45
            solid = tube([(p[0], p[1], z) for p in path], radius, 10)
            self.add(solid, "cord")
            pad = radius + 2.4
        elif texture == "beads":
            radius = SPEC["bead_radius"]
            z = self.h + radius - 0.3
            parts = []
            for p, _ in walk(pts, SPEC["bead_spacing"], SPEC["bead_spacing"] / 2):
                parts.append(m3d.Manifold.sphere(radius, 14).translate((float(p[0]), float(p[1]), z)))
                self.plan.append(("dot", float(p[0]), float(p[1]), radius))
            if parts:
                self.add(unite(parts), "beads")
            pad = radius + 2.4
        elif texture == "hatch":
            parts = []
            for p, direction in walk(pts, SPEC["hatch_spacing"], SPEC["hatch_spacing"] / 2):
                normal = np.array([-direction[1], direction[0]])
                half = SPEC["hatch_length"] / 2
                a = p - normal * half
                b = p + normal * half
                parts.append(ribbon([a, b], SPEC["hatch_width"], 2.05, z_embed))
            if not parts:
                return
            self.add(unite(parts), "hatch")
            pad = SPEC["hatch_length"] / 2 + 1.6
        elif texture == "axis":
            self.add(ribbon(pts, SPEC["axis_width"], SPEC["axis_height"], z_embed), "axis")
            pad = SPEC["axis_width"] / 2 + 2.2
        elif texture == "grid":
            # Lower and thinner than an axis, so a polar grid is not the curve.
            self.add(ribbon(pts, 1.15, 0.65, z_embed), "grid")
            pad = 1.6
        elif texture == "point":
            mid = pts[len(pts) // 2]
            self.add(cone(float(mid[0]), float(mid[1]), self.h - 0.15, 2.1, 4.0), "point")
            self.plan.append(("dot", float(mid[0]), float(mid[1]), 2.1))
            pad = 4.4
        elif texture == "stipple":
            parts = []
            radius = 0.95
            z = self.h + 0.15
            for p, _direction in walk(pts, 4.2, 2.1):
                parts.append(m3d.Manifold.sphere(radius, 12).translate((float(p[0]), float(p[1]), z)))
                self.plan.append(("dot", float(p[0]), float(p[1]), radius))
            if not parts:
                return
            self.add(unite(parts), "stipple")
            pad = radius + 2.2
        else:
            raise ValueError(texture)
        if register:
            self.block(pts, pad)
            self.plan.append(("line", pts, texture))

    def add_axes(self, mapper: Mapper):
        x_at = mapper.axis_x_y()
        y_at = mapper.axis_y_x()
        x0, y0, x1, y1 = self.data
        # Leave the positive ends for arrowheads.
        self.draw_texture([(x0, x_at), (x1 - 8.0, x_at)], "axis")
        self.draw_texture([(y_at, y0), (y_at, y1 - 8.0)], "axis")
        self._arrow((x1 - 8.0, x_at), (1, 0))
        self._arrow((y_at, y1 - 8.0), (0, 1))
        self.try_braille("x", "letter", False, (x1 - 4.0, x_at), [(0, -1), (0, 1), (1, 0)], "axis-x")
        self.try_braille("y", "letter", False, (y_at, y1 - 4.0), [(-1, 0), (1, 0), (0, 1)], "axis-y")
        # Beside the arrowhead the y can run past the top edge (the AP plates
        # open the field to y = 100) or into a key label. add_ticks tries it
        # once more, lower, after the tick numbers have their places.
        self.axis_y_retry = (y_at, min(y1 - 5.5, 94.0))
        return x_at, y_at

    def _arrow(self, base, direction):
        d = np.array(direction, dtype=float)
        n = np.array([-d[1], d[0]])
        tip = np.array(base) + d * 7.2
        left = np.array(base) + n * 2.6
        right = np.array(base) - n * 2.6
        man = extrude(_ccw([tuple(tip), tuple(left), tuple(right)]), 1.7, self.h - 0.15)
        self.add(man, "arrow")
        self.block([base, tip], 3.0)
        self.plan.append(("line", np.vstack([base, tip]), "arrow"))

    def add_ticks(self, mapper: Mapper, x_at, y_at):
        numeric = bool(self.spec.get("numeric_indicator"))
        origin = mapper.inside(0, 0)
        for tick in self.spec.get("xticks") or []:
            self._one_tick(mapper, tick, "x", x_at, y_at, numeric, origin)
        for tick in self.spec.get("yticks") or []:
            self._one_tick(mapper, tick, "y", x_at, y_at, numeric, origin)
        self._retry_axis_y()

    def _retry_axis_y(self):
        """Second try for the y axis letter, after the ticks.

        It never takes a tick number's place. If it still does not fit, it
        stays in the dropped list where it was.
        """
        anchor = self.axis_y_retry
        if anchor is None or "axis-y" not in self.dropped:
            return
        index = self.dropped.index("axis-y")
        del self.dropped[index]
        if not self.try_braille("y", "letter", False, anchor, [(-1, 0), (1, 0)], "axis-y"):
            self.dropped.pop()
            self.dropped.insert(index, "axis-y")

    def _one_tick(self, mapper, tick, axis, x_at, y_at, numeric, origin):
        if isinstance(tick, dict):
            value, text, mode = float(tick["value"]), str(tick["text"]), tick.get("mode", "number")
        else:
            value = float(tick)
            text = str(int(value)) if float(value).is_integer() else str(value)
            mode = "number"
        if origin and abs(value) < 1e-8:
            return
        if axis == "x":
            px, py = mapper.xy(value, 0 if mapper.ymin <= 0 <= mapper.ymax else mapper.ymin)
            py = x_at
            lo, hi, at = self.data[0], self.data[2], px
            a = (px, py - SPEC["tick_each_side"])
            b = (px, py + SPEC["tick_each_side"])
            prefs = [(0, -1), (0, 1)]
        else:
            px, py = mapper.xy(0 if mapper.xmin <= 0 <= mapper.xmax else mapper.xmin, value)
            px = y_at
            lo, hi, at = self.data[1], self.data[3], py
            a = (px - SPEC["tick_each_side"], py)
            b = (px + SPEC["tick_each_side"], py)
            prefs = [(-1, 0), (1, 0)]
        if not (lo - 1 <= at <= hi + 1):
            return
        name = f"{axis}:{text}"
        if not (lo + 1 < at < hi - 1):
            # The value is on the edge of the window, where the axis and the
            # cord end and an arrowhead may sit. No tick bar goes there. A
            # tick written out as an end label (trig's -pi and pi) is tried
            # at that end, stepping inward if needed. A plain number there
            # would float beside the arrowhead, so it is listed as dropped
            # instead of being skipped without a word.
            if not isinstance(tick, dict):
                prefs = []
            inward = 1 if at < (lo + hi) / 2 else -1
            if prefs and axis == "x":
                prefs = prefs + [(inward, -1), (inward, 1)]
            elif prefs:
                prefs = prefs + [(-1, inward), (1, inward)]
        else:
            self.draw_texture([a, b], "axis", register=True)
        use_numeric = numeric and mode == "number"
        self.try_braille(text, mode, use_numeric, (px, py), prefs, name)

    def add_origin(self, mapper: Mapper):
        if not mapper.inside(0, 0):
            return
        px, py = mapper.xy(0, 0)
        radius = 2.55
        zc = self.h + 0.55
        self.add(m3d.Manifold.sphere(radius, 24).translate((px, py, zc)), "origin")
        self.block([[px, py]], radius + 2.6)
        self.plan.append(("dot", px, py, radius))

    def add_point(self, mapper: Mapper, x, y, name):
        px, py = mapper.xy(x, y)
        self.add(cone(px, py, self.h - 0.15, 2.3, 4.4), "point")
        self.block([[px, py]], 4.6)
        self.plan.append(("dot", px, py, 2.3))
        self.try_braille(
            name,
            "word",
            False,
            (px, py),
            [(1, 1), (-1, 1), (1, -1), (-1, -1), (0, 1), (0, -1), (1, 0), (-1, 0)],
            f"point-{name}",
        )

    def finish(self) -> Model:
        order = ["base", "home", "window", "scale", "text", "braille", "grid", "axis", "arrow", "stipple", "rect", "hatch", "beads", "bar", "cord", "origin", "point", "surface", "post", "pin"]
        parts = []
        for role in order:
            if self.buckets.get(role):
                parts.append((role, unite(self.buckets[role])))
        # Any unexpected role still counts.
        for role, mans in self.buckets.items():
            if role not in order and mans:
                parts.append((role, unite(mans)))
        solid = unite([man for _, man in parts])
        bb = solid.bounding_box()
        meta = {
            "id": self.spec["id"],
            "kind": self.spec["kind"],
            "title_print": self.spec["title_print"],
            "title_braille": self.spec["title_braille"],
            "formula": self.spec.get("formula", ""),
            "summary": self.spec.get("summary", ""),
            "math_note": self.spec.get("math_note", ""),
            "numeric_indicator": bool(self.spec.get("numeric_indicator")),
            "isotropic": bool(self.spec.get("isotropic")),
            "cap_mm": round(self.meta_cap, 3),
            "color_change_z_mm": self.h,
            "dropped_labels": self.dropped,
            "placed_labels": self.placed,
            "warnings": self.warnings,
            "bbox_mm": [round(float(v), 3) for v in bb],
            "volume_mm3": round(float(solid.volume()), 2),
            "chain": bool(self.spec.get("chain", True)),
            "textures": sorted({role for role, _ in parts}),
            "braille_spec": {
                "dot_diameter_mm": SPEC["dot_diameter"],
                "dot_height_mm": SPEC["dot_height"],
                "dot_spacing_mm": SPEC["dot_spacing"],
                "cell_spacing_mm": SPEC["cell_spacing"],
                "line_spacing_mm": SPEC["line_spacing"],
            },
        }
        if self._code() != "ueb":
            meta["braille_code"] = self._code()
        if self.spec.get("ap_unit"):
            meta["ap_unit"] = self.spec["ap_unit"]
        if "xmin" in self.spec:
            meta["window"] = {
                "xmin": self.spec["xmin"],
                "xmax": self.spec["xmax"],
                "ymin": self.spec["ymin"],
                "ymax": self.spec["ymax"],
            }
        return Model(self.spec["id"], solid, parts, self.dots, self.tracks, meta, self.plan)


class Mapper:
    def __init__(self, xmin, xmax, ymin, ymax, rect, isotropic: bool):
        self.xmin, self.xmax = float(xmin), float(xmax)
        self.ymin, self.ymax = float(ymin), float(ymax)
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        dx, dy = self.xmax - self.xmin, self.ymax - self.ymin
        if dx <= 0 or dy <= 0:
            raise ValueError("empty math window")
        if isotropic:
            s = min(w / dx, h / dy)
            self.sx = self.sy = s
            self.ox = x0 + (w - s * dx) / 2
            self.oy = y0 + (h - s * dy) / 2
        else:
            self.sx, self.sy = w / dx, h / dy
            self.ox, self.oy = x0, y0

    def xy(self, x, y):
        return (self.ox + (float(x) - self.xmin) * self.sx, self.oy + (float(y) - self.ymin) * self.sy)

    def inside(self, x, y) -> bool:
        return self.xmin < x < self.xmax and self.ymin < y < self.ymax

    def axis_x_y(self) -> float:
        y = 0.0 if self.ymin <= 0 <= self.ymax else self.ymin
        return self.xy(self.xmin, y)[1]

    def axis_y_x(self) -> float:
        x = 0.0 if self.xmin <= 0 <= self.xmax else self.xmin
        return self.xy(x, self.ymin)[0]


def _runs(xs, ys):
    curx, cury = [], []
    out = []
    for x, y in zip(xs, ys):
        if np.isfinite(y):
            curx.append(float(x))
            cury.append(float(y))
        elif curx:
            out.append((np.array(curx), np.array(cury)))
            curx, cury = [], []
    if curx:
        out.append((np.array(curx), np.array(cury)))
    return out


def build_graph(spec: dict) -> Model:
    plate = Plate(spec)
    mapper = plate.mapper()
    rect = tuple(plate.data)
    for series in spec["series"]:
        fn = compile_expr(series["expr"], ("x",))
        xs = np.linspace(spec["xmin"], spec["xmax"], 400)
        ys = np.array([fn(x=float(x)) for x in xs])
        plate.tracks.append(
            {"name": series["name"], "x": xs, "y": ys, "texture": series["texture"], "discrete": False}
        )
        drew = False
        for rx, ry in _runs(xs, ys):
            mapped = np.array([mapper.xy(x, y) for x, y in zip(rx, ry)])
            for run in clip_polyline(mapped, rect):
                plate.draw_texture(run, series["texture"])
                drew = True
        if not drew:
            raise RuntimeError(f"{spec['id']} series {series['name']} is outside the window")
    # Labels go on after the cord, so a number cannot sit on the line.
    x_at, y_at = plate.add_axes(mapper)
    if spec.get("origin", True):
        plate.add_origin(mapper)
    for pt in spec.get("points") or []:
        plate.add_point(mapper, pt["x"], pt["y"], pt.get("name", "mark"))
    plate.add_ticks(mapper, x_at, y_at)
    plate.place_nemeth_label()
    model = plate.finish()
    model.meta["mm_per_x"] = round(mapper.sx, 3)
    model.meta["mm_per_y"] = round(mapper.sy, 3)
    return model


def build_legend(spec: dict) -> Model:
    plate = Plate(spec)
    rows = [
        (44.5, "axis", "axis"),
        (54.8, "cord", "curve"),
        (65.1, "beads", "beads"),
        (75.4, "hatch", "hatch"),
    ]
    for y, texture, word in rows:
        plate.draw_texture([(26, y), (50, y)], texture)
        plate._braille(word, "word", False, 56, y + 1.2, name=word, force=False)
    # Origin dome and point cone share the last band, above the title clearance.
    y = 86.2
    plate.add(m3d.Manifold.sphere(2.5, 20).translate((30, y, plate.h + 0.5)), "origin")
    plate.block([[30, y]], 5.0)
    plate.plan.append(("dot", 30, y, 2.5))
    plate._braille("round", "word", False, 38, y + 1.0, name="round", force=False)
    plate.add(cone(78, y, plate.h - 0.1, 2.2, 4.2), "point")
    plate.block([[78, y]], 4.8)
    plate.plan.append(("dot", 78, y, 2.2))
    plate._braille("sharp", "word", False, 86, y + 1.0, name="sharp", force=False)
    return plate.finish()


def build_bars(spec: dict) -> Model:
    plate = Plate(spec)
    n, p = int(spec["n"]), float(spec["p"])
    probs = [math.comb(n, k) * (p ** k) * ((1 - p) ** (n - k)) for k in range(n + 1)]
    pmax = max(probs)
    x0, y0, x1, y1 = plate.data
    slot = (x1 - x0) / (n + 1)
    bar_w = min(6.2, slot * 0.62)
    front = y0 + 16.0
    depth = 16.0
    heights = []
    for k, prob in enumerate(probs):
        cx = x0 + (k + 0.5) * slot
        h = max(1.7, 13.5 * (prob / pmax))
        heights.append(h)
        plate.add(box(cx - bar_w / 2, front, plate.h - 0.15, bar_w, depth, h + 0.15), "bar")
        plate.block([[cx, front], [cx, front + depth]], bar_w / 2 + 2.0)
        plate.plan.append(("rect", (cx - bar_w / 2, front, cx + bar_w / 2, front + depth), "bar"))
    # Bell trace in a lane behind the bars, y mapped to probability.
    lane0, lane1 = front + depth + 6.0, y1 - 6.0
    xs, ys = [], []
    mean, sd = n * p, math.sqrt(n * p * (1 - p))
    for k in np.linspace(-0.2, n + 0.2, 160):
        dens = math.exp(-0.5 * ((k - mean) / sd) ** 2) / (sd * math.sqrt(2 * math.pi))
        px = x0 + (k + 0.5) * slot
        py = lane0 + (lane1 - lane0) * (dens / (1 / (sd * math.sqrt(2 * math.pi))))
        xs.append(px)
        ys.append(py)
    plate.draw_texture(np.column_stack([xs, ys]), "cord")
    # A lane in front of the blocks is reserved for the three index labels.
    for k in (0, n // 2, n):
        cx = x0 + (k + 0.5) * slot
        text = str(k)
        cells = cells_for(text, "number", True, code=plate._code())
        width = cell_width(len(cells))
        plate._braille(text, "number", True, cx - width / 2, y0 + 7.2, name=f"bin-{k}", force=False)
    plate.tracks.append(
        {
            "name": "counts",
            "x": np.arange(n + 1, dtype=float),
            "y": np.array(probs, dtype=float),
            "texture": "bar",
            "discrete": True,
        }
    )
    model = plate.finish()
    model.meta["formula"] = spec["formula"]
    model.meta["bar_heights_mm"] = [round(h, 2) for h in heights]
    return model


def _surface_grid(spec, plate: Plate):
    x0, y0, x1, y1 = plate.data
    # Keep a post lane on the near-left.
    gx0, gy0, gx1, gy1 = x0 + 10, y0 + 2, x1 - 2, y1 - 2
    nx, ny = spec.get("nu", 52), spec.get("nv", 40)
    xs = np.linspace(spec["xmin"], spec["xmax"], nx)
    ys = np.linspace(spec["ymin"], spec["ymax"], ny)
    fn = compile_expr(spec["expr"], ("x", "y"))
    z = np.zeros((nx, ny))
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            z[i, j] = fn(x=float(x), y=float(y))
    if not np.isfinite(z).all():
        raise RuntimeError(f"{spec['id']} surface has non-finite values")
    zmin, zmax = float(z.min()), float(z.max())
    span = max(zmax - zmin, 1e-9)
    relief = spec.get("relief_mm", 12.0)
    grid = plate.h + 0.4 + (z - zmin) / span * relief
    px = np.linspace(gx0, gx1, nx)
    py = np.linspace(gy0, gy1, ny)
    solid = heightfield(px, py, grid, plate.h - 0.25)
    plate.add(solid, "surface")
    plate.plan.append(("rect", (gx0, gy0, gx1, gy1), "surface"))
    # Height post with three raised rings, matched to the relief.
    post = box(x0, y0, plate.h - 0.2, 5.2, 5.2, relief + 0.8)
    rings = []
    for frac in (0.33, 0.66, 1.0):
        z0 = plate.h + frac * relief
        rings.append(m3d.Manifold.cylinder(1.5, 3.5, 3.5, 16, False).translate((x0 + 2.6, y0 + 2.6, z0 - 0.4)))
    plate.add(unite([post, *rings]), "post")
    # A slice for the tone file: y = 0 if it is in range, else the middle.
    y_slice = 0.0 if spec["ymin"] < 0 < spec["ymax"] else 0.5 * (spec["ymin"] + spec["ymax"])
    j = int(np.argmin(np.abs(ys - y_slice)))
    plate.tracks.append(
        {
            "name": "slice",
            "x": xs,
            "y": z[:, j],
            "texture": "surface",
            "discrete": False,
        }
    )
    model_meta = {"zmin": round(zmin, 4), "zmax": round(zmax, 4), "relief_mm": relief, "slice_y": round(float(ys[j]), 4)}
    return model_meta


def build_surface(spec: dict) -> Model:
    plate = Plate(spec)
    extra = _surface_grid(spec, plate)
    # Mark the saddle or the bowl center when it is meaningful.
    if spec.get("mark_center"):
        # Center of the data rect, cone sitting on the caller-supplied fraction of relief.
        x0, y0, x1, y1 = plate.data
        cx, cy = (x0 + x1) / 2 + 4, (y0 + y1) / 2
        plate.add(cone(cx, cy, plate.h + spec.get("mark_z", 4.0), 2.1, 3.6), "point")
    model = plate.finish()
    model.meta.update(extra)
    return model


def build_zeta_line(spec: dict) -> Model:
    import mpmath as mp

    mp.mp.dps = 12
    ts = np.linspace(spec["xmin"], spec["xmax"], 501)
    vals = np.array([abs(complex(mp.zeta(mp.mpc("0.5", float(t))))) for t in ts])
    zeros = []
    for i in range(1, len(vals) - 1):
        if vals[i] <= vals[i - 1] and vals[i] <= vals[i + 1] and vals[i] < 0.2:
            if not zeros or ts[i] - zeros[-1][0] > 2.0:
                zeros.append((float(ts[i]), float(vals[i])))
    spec = dict(spec)
    spec["ymin"] = -0.15
    spec["ymax"] = float(np.nanmax(vals) * 1.12)
    spec["series"] = [{"expr": "x", "texture": "cord", "name": "zeta"}]
    # Build with a stand-in series, then replace the cord with the real samples.
    plate = Plate(spec)
    mapper = plate.mapper()
    mapped = np.array([mapper.xy(t, v) for t, v in zip(ts, vals)])
    for run in clip_polyline(mapped, tuple(plate.data)):
        plate.draw_texture(run, "cord")
    x_at, y_at = plate.add_axes(mapper)
    plate.add_ticks(mapper, x_at, y_at)
    for t, _v in zeros:
        px, py = mapper.xy(t, 0.0)
        plate.add(cone(px, py, plate.h - 0.1, 2.15, 4.3), "point")
        plate.block([[px, py]], 4.5)
        plate.plan.append(("dot", px, py, 2.15))
    plate.tracks.append({"name": "zeta", "x": ts, "y": vals, "texture": "cord", "discrete": False})
    plate.place_nemeth_label()
    model = plate.finish()
    model.meta["zeros_t"] = [round(t, 3) for t, _ in zeros]
    model.meta["mm_per_x"] = round(mapper.sx, 3)
    model.meta["mm_per_y"] = round(mapper.sy, 3)
    model.meta["formula"] = spec["formula"]
    return model


def build_zeta_surface(spec: dict) -> Model:
    import mpmath as mp

    mp.mp.dps = 12
    plate = Plate(spec)
    x0, y0, x1, y1 = plate.data
    gx0, gy0, gx1, gy1 = x0 + 10, y0 + 2, x1 - 2, y1 - 2
    sig = np.linspace(spec["xmin"], spec["xmax"], 48)
    tv = np.linspace(spec["tmin"], spec["tmax"], 36)
    raw = np.zeros((len(sig), len(tv)))
    for i, s in enumerate(sig):
        for j, t in enumerate(tv):
            raw[i, j] = abs(complex(mp.zeta(mp.mpc(float(s), float(t)))))
    comp = np.log1p(raw)
    relief = 12.0
    grid = plate.h + 0.5 + (comp - comp.min()) / (comp.max() - comp.min()) * relief
    solid = heightfield(np.linspace(gx0, gx1, len(sig)), np.linspace(gy0, gy1, len(tv)), grid, plate.h - 0.25)
    plate.add(solid, "surface")
    post = box(x0, y0, plate.h - 0.2, 5.2, 5.2, relief + 0.9)
    plate.add(post, "post")
    # Tone file is the critical line, already its own plate; store a mid-strip slice.
    mid = len(sig) // 2
    plate.tracks.append(
        {"name": "slice", "x": tv, "y": raw[mid], "texture": "surface", "discrete": False}
    )
    model = plate.finish()
    model.meta.update(
        {
            "height_encoding": "log(1+|zeta|), scaled to the relief",
            "sigma": [spec["xmin"], spec["xmax"]],
            "t": [spec["tmin"], spec["tmax"]],
            "relief_mm": relief,
        }
    )
    return model


def build_frame(spec: dict) -> Model:
    plate = Plate(spec)
    ox, oy = TILE["origin"]
    gap = TILE["gap"]
    cw, cd = TILE["w"] + 2 * gap, TILE["d"] + 2 * gap
    cavity = [(ox + x, oy + y) for x, y in _outline(cw, cd, TILE["clip_recess"])]
    void = extrude(_ccw(cavity), TILE["floor_cut"] + 0.05, plate.h - TILE["floor_cut"])
    # The base is already in the bucket. Subtract from a fresh union of the base role.
    base = unite(plate.buckets["base"])
    plate.buckets["base"] = [_sub(base, void)]
    floor_z = plate.h - TILE["floor_cut"]
    tx, ty = ox + gap, oy + gap
    pins = []
    for lx, ly in tile_pin_locals():
        pins.append(m3d.Manifold.cylinder(TILE["pin_h"] + 0.35, TILE["pin_r"], TILE["pin_r"], 20, False).translate((tx + lx, ty + ly, floor_z - 0.3)))
    plate.add(unite(pins), "pin")
    plate.plan.append(("rect", (ox, oy, ox + cw, oy + cd), "window"))
    return plate.finish()


def build_tile(spec: dict) -> Model:
    """A drop-in function tile. Same braille dot geometry, no dovetails."""
    w, d, h = TILE["w"], TILE["d"], TILE["h"]
    body = extrude(_ccw(_outline(w, d, TILE["clip_tile"])), h, 0.0)
    scoop = m3d.Manifold.cylinder(h + 0.6, 3.4, 3.4, 20, False).translate((42.0, 0.0, -0.3))
    body = _sub(body, scoop)
    for lx, ly in tile_pin_locals():
        hole = m3d.Manifold.cylinder(h + 0.8, TILE["hole_r"], TILE["hole_r"], 18, False).translate((lx, ly, -0.4))
        body = _sub(body, hole)
    buckets = defaultdict(list)
    buckets["base"].append(body)
    # Braille title along the near edge.
    r = SPEC["dot_diameter"] / 2
    dot1 = 11.5
    cells = cells_for(spec["title_braille"], "word", False)
    dots = layout_cells(cells, 8.0, dot1)
    radius = (r ** 2 + SPEC["dot_height"] ** 2) / (2 * SPEC["dot_height"])
    zc = h + SPEC["dot_height"] - radius
    dot_recs = []
    spheres = []
    for dot in dots:
        spheres.append(m3d.Manifold.sphere(radius, 14).translate((dot["x"], dot["y"], zc)))
        dot_recs.append({**dot, "z": h, "h": SPEC["dot_height"], "d": SPEC["dot_diameter"]})
    buckets["braille"].append(unite(spheres))
    # Curve above the braille, isotropic in a small window.
    g = (6.0, 24.0, w - 8.0, d - 6.0)
    mapper = Mapper(spec["xmin"], spec["xmax"], spec["ymin"], spec["ymax"], g, True)
    fn = compile_expr(spec["series"][0]["expr"], ("x",))
    xs = np.linspace(spec["xmin"], spec["xmax"], 240)
    ys = np.array([fn(x=float(x)) for x in xs])
    x_at = mapper.axis_x_y()
    y_at = mapper.axis_y_x()
    axis_z = h - 0.15
    buckets["axis"].append(ribbon([(g[0], x_at), (g[2], x_at)], 1.7, 1.15, axis_z))
    buckets["axis"].append(ribbon([(y_at, g[1]), (y_at, g[3])], 1.7, 1.15, axis_z))
    texture = spec["series"][0]["texture"]
    mapped = np.array([mapper.xy(x, y) for x, y in zip(xs, ys) if np.isfinite(y)])
    runs = clip_polyline(mapped, g)
    if texture != "cord":
        raise RuntimeError("tiles use the cord texture")
    radius_c = 1.15
    for run in runs:
        path = resample(run, 1.3)
        z = h + radius_c - 0.35
        buckets["cord"].append(tube([(p[0], p[1], z) for p in path], radius_c, 10))
    parts = [(role, unite(mans)) for role, mans in buckets.items()]
    solid = unite([man for _, man in parts])
    bb = solid.bounding_box()
    meta = {
        "id": spec["id"],
        "kind": "tile",
        "title_print": spec["title_print"],
        "title_braille": spec["title_braille"],
        "formula": spec.get("formula", ""),
        "summary": spec.get("summary", ""),
        "math_note": spec.get("math_note", ""),
        "numeric_indicator": False,
        "isotropic": True,
        "cap_mm": None,
        "color_change_z_mm": 1.7,
        "dropped_labels": [],
        "placed_labels": ["title"],
        "warnings": [],
        "bbox_mm": [round(float(v), 3) for v in bb],
        "volume_mm3": round(float(solid.volume()), 2),
        "chain": False,
        "fits": "frame",
        "textures": sorted(buckets),
        "mm_per_x": round(mapper.sx, 3),
        "mm_per_y": round(mapper.sy, 3),
        "braille_spec": {
            "dot_diameter_mm": SPEC["dot_diameter"],
            "dot_height_mm": SPEC["dot_height"],
            "dot_spacing_mm": SPEC["dot_spacing"],
            "cell_spacing_mm": SPEC["cell_spacing"],
            "line_spacing_mm": SPEC["line_spacing"],
        },
    }
    track = [{"name": spec["series"][0]["name"], "x": xs, "y": ys, "texture": "cord", "discrete": False}]
    plan = [("line", mapped, "cord")]
    return Model(spec["id"], solid, parts, dot_recs, track, meta, plan)


def build(spec: dict) -> Model:
    kind = spec["kind"]
    if kind == "graph":
        return build_graph(spec)
    if kind == "legend":
        return build_legend(spec)
    if kind == "bars":
        return build_bars(spec)
    if kind == "surface":
        return build_surface(spec)
    if kind == "zeta_line":
        return build_zeta_line(spec)
    if kind == "zeta_surface":
        return build_zeta_surface(spec)
    if kind == "frame":
        return build_frame(spec)
    if kind == "tile":
        return build_tile(spec)
    if kind in ("area", "riemann", "polar", "parametric", "scatter", "histogram"):
        from .ap_plates import build_ap

        return build_ap(spec)
    raise ValueError(kind)
