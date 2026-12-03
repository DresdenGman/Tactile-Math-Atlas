"""Top-down layout drawings for sighted checking. Not the print file."""

from __future__ import annotations

from PIL import Image, ImageDraw

_COLOR = {
    "cord": (30, 70, 160),
    "beads": (176, 78, 36),
    "hatch": (24, 110, 90),
    "axis": (40, 44, 48),
    "arrow": (40, 44, 48),
    "bar": (36, 64, 140),
    "text": (20, 22, 26),
    "window": (150, 110, 50),
    "surface": (70, 120, 170),
    "dot": (20, 20, 22),
}


def draw_plan(model, path: str, scale: float = 8.0) -> None:
    w = int(130 * scale)
    h = int(130 * scale)
    img = Image.new("RGB", (w, h), (244, 240, 230))
    draw = ImageDraw.Draw(img)

    def xy(x, y):
        return (x * scale, h - y * scale)

    # Plate body.
    draw.polygon([xy(0, 0), xy(120, 0), xy(120, 120), xy(0, 120)], outline=(180, 170, 155))
    for item in model.plan:
        kind = item[0]
        if kind == "line":
            _, pts, role = item
            col = _COLOR.get(role, (0, 0, 0))
            seq = [xy(p[0], p[1]) for p in pts]
            if len(seq) >= 2:
                draw.line(seq, fill=col, width=3)
        elif kind == "dot":
            _, x, y, r = item
            a, b = xy(x - r, y - r), xy(x + r, y + r)
            draw.ellipse([a[0], b[1], b[0], a[1]], outline=(20, 20, 22))
        elif kind == "rect":
            _, (x0, y0, x1, y1), role = item
            draw.rectangle([xy(x0, y1), xy(x1, y0)], outline=_COLOR.get(role, (80, 80, 80)))
    for dot in model.dots:
        x, y, r = dot["x"], dot["y"], 0.7
        a, b = xy(x - r, y - r), xy(x + r, y + r)
        draw.ellipse([a[0], b[1], b[0], a[1]], fill=(10, 10, 12))
    img.save(path)
