"""Product renders. A small software rasterizer, so no GPU is required.

Renders are pictures of the mesh. They are not photographs of prints.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .geom import mesh_arrays

COLORS = {
    "base": np.array([0.94, 0.91, 0.84]),
    "window": np.array([0.72, 0.38, 0.10]),
    "scale": np.array([0.08, 0.08, 0.10]),
    "text": np.array([0.05, 0.05, 0.07]),
    "braille": np.array([0.04, 0.04, 0.06]),
    "axis": np.array([0.08, 0.09, 0.11]),
    "grid": np.array([0.45, 0.42, 0.38]),
    "arrow": np.array([0.08, 0.09, 0.11]),
    "tick": np.array([0.08, 0.09, 0.11]),
    "cord": np.array([0.05, 0.22, 0.78]),
    "beads": np.array([0.86, 0.28, 0.06]),
    "hatch": np.array([0.00, 0.48, 0.32]),
    "origin": np.array([0.78, 0.08, 0.12]),
    "point": np.array([0.82, 0.08, 0.10]),
    "home": np.array([0.78, 0.08, 0.12]),
    "bar": np.array([0.08, 0.24, 0.70]),
    "rect": np.array([0.55, 0.36, 0.12]),
    "stipple": np.array([0.62, 0.28, 0.10]),
    "surface": np.array([0.10, 0.32, 0.62]),
    "post": np.array([0.16, 0.12, 0.10]),
    "pin": np.array([0.28, 0.16, 0.08]),
}

_FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
_FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
# Arial has the same advance widths as Liberation Sans, so a caption lands in
# the same place on a macOS checkout.
_FALLBACK = {
    _FONT: "/System/Library/Fonts/Supplemental/Arial.ttf",
    _FONT_BOLD: "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
}


def _font(path: str, size: int):
    for candidate in (path, _FALLBACK.get(path)):
        if candidate:
            try:
                return ImageFont.truetype(candidate, size)
            except OSError:
                pass
    return ImageFont.load_default()


def _look(eye, target, up):
    forward = target - eye
    forward = forward / np.linalg.norm(forward)
    right = np.cross(forward, up)
    right = right / np.linalg.norm(right)
    up_v = np.cross(right, forward)
    return right, up_v, forward


def _shade(normal: np.ndarray, albedo: np.ndarray) -> np.ndarray:
    n = normal / (np.linalg.norm(normal) + 1e-12)
    key = np.array([0.35, 0.45, 0.82])
    key = key / np.linalg.norm(key)
    fill = np.array([-0.7, -0.15, 0.45])
    fill = fill / np.linalg.norm(fill)
    rim = np.array([0.1, -0.8, 0.25])
    rim = rim / np.linalg.norm(rim)
    lambert = 0.55 + 0.50 * max(0.0, float(np.dot(n, key))) + 0.16 * max(0.0, float(np.dot(n, fill)))
    rim_l = 0.10 * max(0.0, float(np.dot(n, rim)))
    # Specular from the key light, view roughly along +forward which we treat as +z in camera.
    half = key + np.array([0.0, 0.0, 1.0])
    half = half / np.linalg.norm(half)
    spec = 0.22 * max(0.0, float(np.dot(n, half))) ** 40
    # Keep the albedo's color instead of washing every part toward gray.
    color = albedo * (0.45 + 0.55 * min(lambert, 1.35)) + rim_l * np.array([1.0, 0.96, 0.9]) + spec
    return np.clip(color, 0, 1)


def render_model(model, path: str, width: int = 1200, height: int = 900, view: str = "beauty") -> None:
    parts = []
    all_verts = []
    for role, man in model.parts:
        verts, faces = mesh_arrays(man)
        if len(faces) == 0:
            continue
        parts.append((role, verts, faces))
        all_verts.append(verts)
    cloud = np.vstack(all_verts)
    center = (cloud.min(0) + cloud.max(0)) / 2
    extent = float(np.linalg.norm(cloud.max(0) - cloud.min(0)))
    # Leave a band for the title and the caption. The plate should fill the rest.
    frame_w = width * 0.92
    frame_h = height * 0.78
    if view == "top":
        eye = center + np.array([0.0, 0.0, extent])
        right = np.array([1.0, 0.0, 0.0])
        up_v = np.array([0.0, 1.0, 0.0])
        forward = np.array([0.0, 0.0, -1.0])
        span_x = float(cloud[:, 0].max() - cloud[:, 0].min())
        span_y = float(cloud[:, 1].max() - cloud[:, 1].min())
        ortho_scale = min(frame_w / max(span_x, 1e-6), frame_h / max(span_y, 1e-6))
        focal = None
    else:
        eye_dir = np.array([0.72, -1.05, 0.95])
        eye_dir = eye_dir / np.linalg.norm(eye_dir)
        up = np.array([0.0, 0.0, 1.0])
        fov = np.deg2rad(28)
        focal = (height / 2) / np.tan(fov / 2)
        lo, hi = extent * 0.2, extent * 6.0

        def spans(distance):
            eye_try = center + eye_dir * distance
            r, u, f = _look(eye_try, center, up)
            cam = np.column_stack([(cloud - eye_try) @ r, (cloud - eye_try) @ u, (cloud - eye_try) @ f])
            z = np.clip(cam[:, 2], 1e-3, None)
            px = cam[:, 0] / z * focal
            py = cam[:, 1] / z * focal
            return float(px.max() - px.min()), float(py.max() - py.min())

        for _ in range(22):
            mid = (lo + hi) / 2
            sx, sy = spans(mid)
            if sx <= frame_w and sy <= frame_h:
                hi = mid
            else:
                lo = mid
        eye = center + eye_dir * hi
        right, up_v, forward = _look(eye, center, up)
        ortho_scale = None

    image = np.zeros((height, width, 3), np.float32)
    # Paper background, slightly warmer at the top.
    yy = np.linspace(0, 1, height)[:, None, None]
    image[:] = (1 - yy) * np.array([0.96, 0.94, 0.89]) + yy * np.array([0.90, 0.86, 0.78])
    zbuf = np.full((height, width), np.inf, np.float32)
    covered = np.zeros((height, width), np.bool_)

    def project(verts):
        cam = np.column_stack(
            [
                (verts - eye) @ right,
                (verts - eye) @ up_v,
                (verts - eye) @ forward,
            ]
        )
        if ortho_scale is not None:
            px = cam[:, 0] * ortho_scale + width / 2
            py = height / 2 - cam[:, 1] * ortho_scale + 16
            depth = cam[:, 2]
        else:
            z = np.clip(cam[:, 2], 1e-3, None)
            px = cam[:, 0] / z * focal + width / 2
            py = height / 2 - cam[:, 1] / z * focal + 10
            depth = z
        return cam, np.column_stack([px, py, depth])

    for role, verts, faces in parts:
        cam, screen = project(verts)
        albedo_base = COLORS.get(role, np.array([0.5, 0.5, 0.5]))
        z_span = None
        if role == "surface":
            z_span = (float(verts[:, 2].min()), float(verts[:, 2].max()) + 1e-6)
        for i0, i1, i2 in faces:
            p0, p1, p2 = screen[i0], screen[i1], screen[i2]
            # Backface in screen space (positive area faces the camera).
            area = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p2[0] - p0[0]) * (p1[1] - p0[1])
            if area >= 0:
                continue
            minx = max(int(np.floor(min(p0[0], p1[0], p2[0]))), 0)
            maxx = min(int(np.ceil(max(p0[0], p1[0], p2[0]))), width - 1)
            miny = max(int(np.floor(min(p0[1], p1[1], p2[1]))), 0)
            maxy = min(int(np.ceil(max(p0[1], p1[1], p2[1]))), height - 1)
            if minx >= maxx or miny >= maxy:
                continue
            n = np.cross(cam[i1] - cam[i0], cam[i2] - cam[i0])
            albedo = albedo_base
            if z_span is not None:
                t = (float(verts[[i0, i1, i2], 2].mean()) - z_span[0]) / (z_span[1] - z_span[0])
                low = np.array([0.16, 0.28, 0.42])
                high = np.array([0.86, 0.78, 0.55])
                albedo = (1 - t) * low + t * high
            color = _shade(n, albedo)
            xs = np.arange(minx, maxx + 1)
            ys = np.arange(miny, maxy + 1)
            X, Y = np.meshgrid(xs, ys)
            den = (p1[1] - p2[1]) * (p0[0] - p2[0]) + (p2[0] - p1[0]) * (p0[1] - p2[1])
            if abs(den) < 1e-8:
                continue
            w0 = ((p1[1] - p2[1]) * (X - p2[0]) + (p2[0] - p1[0]) * (Y - p2[1])) / den
            w1 = ((p2[1] - p0[1]) * (X - p2[0]) + (p0[0] - p2[0]) * (Y - p2[1])) / den
            w2 = 1 - w0 - w1
            mask = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not np.any(mask):
                continue
            depth = w0 * p0[2] + w1 * p1[2] + w2 * p2[2]
            depth_tile = zbuf[miny : maxy + 1, minx : maxx + 1]
            update = mask & (depth < depth_tile)
            if not np.any(update):
                continue
            depth_tile[update] = depth[update]
            zbuf[miny : maxy + 1, minx : maxx + 1] = depth_tile
            tile = image[miny : maxy + 1, minx : maxx + 1]
            tile[update] = color
            image[miny : maxy + 1, minx : maxx + 1] = tile
            cov = covered[miny : maxy + 1, minx : maxx + 1]
            cov[update] = True
            covered[miny : maxy + 1, minx : maxx + 1] = cov

    # Soft contact shadow from the silhouette.
    shadow = covered.astype(np.float32)
    shadow_img = Image.fromarray((shadow * 255).astype(np.uint8))
    shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(radius=18))
    shadow = np.asarray(shadow_img, dtype=np.float32) / 255.0
    shifted = np.zeros_like(shadow)
    ox, oy = 18, 28
    shifted[oy:, ox:] = shadow[:-oy, :-ox]
    shade = np.clip(1 - 0.35 * shifted, 0.55, 1)[:, :, None]
    # Only darken the paper, not the object.
    paper = ~covered
    image[paper] *= shade[paper]

    rgb = (np.clip(image, 0, 1) * 255).astype(np.uint8)
    picture = Image.fromarray(rgb, "RGB")
    draw = ImageDraw.Draw(picture)
    font = _font(_FONT, 42)
    small = _font(_FONT, 22)
    label = model.meta["title_print"].title()
    if view == "top":
        label = f"{label}  ·  top"
    draw.rectangle((0, 0, width, 64), fill=(244, 240, 230))
    draw.rectangle((0, height - 48, width, height), fill=(244, 240, 230))
    draw.text((28, 12), label, fill=(18, 20, 26), font=font)
    note = "Top view of the mesh, not a photograph." if view == "top" else "Render of the mesh, not a photograph."
    draw.text((28, height - 38), note, fill=(40, 38, 34), font=small)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    picture.save(path, quality=92)


def _trim(im: Image.Image, head: int = 64, foot: int = 48, pad: int = 24) -> Image.Image:
    """Keep a render's title band and caption, and crop the empty backdrop
    above and below the plate to a small margin. The backdrop is a
    vertical gradient, so each row is compared with its own left-edge color."""
    a = np.asarray(im, dtype=np.int16)
    body = a[head : a.shape[0] - foot]
    bg = body[:, :4].mean(axis=1, keepdims=True)
    mask = np.abs(body - bg).sum(axis=2) > 36
    rows = np.where(mask.any(axis=1))[0]
    if len(rows) == 0:
        return im
    # Full width, so the title band stays left-aligned with the plate.
    y0 = max(0, rows[0] - pad) + head
    y1 = min(body.shape[0], rows[-1] + pad) + head
    crop = im.crop((0, y0, a.shape[1], y1))
    out = Image.new("RGB", (a.shape[1], head + crop.height + foot))
    out.paste(im.crop((0, 0, a.shape[1], head)), (0, 0))
    out.paste(crop, (0, head))
    out.paste(im.crop((0, a.shape[0] - foot, a.shape[1], a.shape[0])), (0, head + crop.height))
    return out


def _sheet(paths: list[tuple[str, str]], out: str, title: str, subtitle: str, cols: int, thumb: int) -> None:
    margin = 28
    head = 110
    gap = 16
    thumbs = []
    for _name, path in paths:
        im = _trim(Image.open(path).convert("RGB"))
        im.thumbnail((thumb - 12, thumb - 12), Image.Resampling.LANCZOS)
        thumbs.append(im)
    row_heights = [
        max(im.height for im in thumbs[r : r + cols]) for r in range(0, len(thumbs), cols)
    ]
    canvas = Image.new(
        "RGB",
        (cols * thumb + margin * 2, head + sum(row_heights) + gap * (len(row_heights) - 1) + margin),
        (244, 240, 230),
    )
    draw = ImageDraw.Draw(canvas)
    font = _font(_FONT_BOLD, 40)
    small = _font(_FONT, 20)
    draw.text((margin, 24), title, fill=(18, 20, 26), font=font)
    draw.text((margin, 74), subtitle, fill=(50, 46, 40), font=small)
    y = head
    for r, height in enumerate(row_heights):
        for c, im in enumerate(thumbs[r * cols : (r + 1) * cols]):
            x = margin + c * thumb + (thumb - im.width) // 2
            canvas.paste(im, (x, y))
        y += height + gap
    canvas.save(out, quality=92)


def hero(paths: list[tuple[str, str]], out: str) -> None:
    """Six large plates. The full grid is a separate file.

    Match on the file stem. Titles collide: the linear plate and the linear
    tile are both titled Linear.
    """
    order = ["linear", "trig", "binomial", "paraboloid", "saddle", "zeta_line"]
    by_stem = {Path(path).stem: (name, path) for name, path in paths}
    chosen = [by_stem[stem] for stem in order if stem in by_stem]
    _sheet(
        chosen,
        out,
        "Tactile Math Atlas",
        "Six plates. Renders of the meshes, not photographs.",
        cols=3,
        thumb=640,
    )


def hero_grid(paths: list[tuple[str, str]], out: str) -> None:
    _sheet(
        paths,
        out,
        "The full set, top view",
        "Every plate from above. Renders of the meshes, not photographs.",
        cols=5,
        thumb=360,
    )
