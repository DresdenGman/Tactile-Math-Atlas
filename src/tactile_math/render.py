"""Product renders. A small software rasterizer, so no GPU is required.

Renders are pictures of the mesh. They are not photographs of prints.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .geom import mesh_arrays

COLORS = {
    "base": np.array([0.86, 0.82, 0.74]),
    "window": np.array([0.62, 0.46, 0.24]),
    "scale": np.array([0.22, 0.24, 0.27]),
    "text": np.array([0.10, 0.11, 0.13]),
    "braille": np.array([0.08, 0.08, 0.10]),
    "axis": np.array([0.18, 0.20, 0.24]),
    "arrow": np.array([0.18, 0.20, 0.24]),
    "tick": np.array([0.18, 0.20, 0.24]),
    "cord": np.array([0.13, 0.28, 0.62]),
    "beads": np.array([0.70, 0.32, 0.16]),
    "hatch": np.array([0.11, 0.40, 0.34]),
    "origin": np.array([0.55, 0.14, 0.16]),
    "point": np.array([0.62, 0.16, 0.16]),
    "home": np.array([0.55, 0.14, 0.16]),
    "bar": np.array([0.16, 0.30, 0.55]),
    "surface": np.array([0.20, 0.42, 0.62]),
    "post": np.array([0.28, 0.24, 0.20]),
    "pin": np.array([0.36, 0.30, 0.22]),
}

_FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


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
    lambert = 0.42 + 0.62 * max(0.0, float(np.dot(n, key))) + 0.22 * max(0.0, float(np.dot(n, fill)))
    rim_l = 0.18 * max(0.0, float(np.dot(n, rim)))
    # Specular from the key light, view roughly along +forward which we treat as +z in camera.
    half = key + np.array([0.0, 0.0, 1.0])
    half = half / np.linalg.norm(half)
    spec = 0.22 * max(0.0, float(np.dot(n, half))) ** 40
    color = albedo * lambert + rim_l * np.array([1.0, 0.96, 0.9]) + spec
    return np.clip(color, 0, 1)


def render_model(model, path: str, width: int = 1200, height: int = 900) -> None:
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
    eye_dir = np.array([0.95, -1.15, 0.78])
    eye_dir = eye_dir / np.linalg.norm(eye_dir)
    up = np.array([0.0, 0.0, 1.0])
    # Pull the camera back until the projected plate fits.
    dist = extent * 1.15
    fov = np.deg2rad(30)
    focal = (height / 2) / np.tan(fov / 2)
    for _ in range(8):
        eye = center + eye_dir * dist
        right, up_v, forward = _look(eye, center, up)
        cam = np.column_stack(
            [
                (cloud - eye) @ right,
                (cloud - eye) @ up_v,
                (cloud - eye) @ forward,
            ]
        )
        z = np.clip(cam[:, 2], 1e-3, None)
        px = cam[:, 0] / z * focal
        py = cam[:, 1] / z * focal
        margin = 0.08
        span = max(px.max() - px.min(), py.max() - py.min())
        if span < width * (1 - 2 * margin) and span < height * (1 - 2 * margin):
            break
        dist *= 1.12
    eye = center + eye_dir * dist
    right, up_v, forward = _look(eye, center, up)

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
        z = cam[:, 2]
        px = cam[:, 0] / z * focal + width / 2
        py = height / 2 - cam[:, 1] / z * focal
        return cam, np.column_stack([px, py, z])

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
            view = zbuf[miny : maxy + 1, minx : maxx + 1]
            update = mask & (depth < view)
            if not np.any(update):
                continue
            view[update] = depth[update]
            zbuf[miny : maxy + 1, minx : maxx + 1] = view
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
    try:
        font = ImageFont.truetype(_FONT, 28)
        small = ImageFont.truetype(_FONT, 18)
    except OSError:
        font = ImageFont.load_default()
        small = font
    label = model.meta["title_print"].title()
    draw.text((36, 28), label, fill=(28, 32, 38), font=font)
    draw.text((36, height - 46), "Render of the mesh, not a photograph.", fill=(70, 68, 62), font=small)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    picture.save(path, quality=92)


def hero(paths: list[tuple[str, str]], out: str) -> None:
    """A contact sheet of the beauty renders."""
    thumb = 520
    cols = 5
    rows = int(np.ceil(len(paths) / cols))
    margin = 36
    head = 120
    canvas = Image.new("RGB", (cols * thumb + margin * 2, rows * (thumb + 36) + head + margin), (244, 240, 230))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 42)
        small = ImageFont.truetype(_FONT, 16)
    except OSError:
        font = ImageFont.load_default()
        small = font
    draw.text((margin, 32), "Tactile Math Atlas", fill=(22, 26, 34), font=font)
    draw.text((margin, 84), "The full set. Renders of the meshes, not photographs of prints.", fill=(60, 58, 52), font=small)
    for i, (title, path) in enumerate(paths):
        im = Image.open(path).convert("RGB")
        im.thumbnail((thumb - 16, thumb - 16))
        r, c = divmod(i, cols)
        x = margin + c * thumb + (thumb - im.width) // 2
        y = head + r * (thumb + 36)
        canvas.paste(im, (x, y))
        draw.text((margin + c * thumb + 8, y + im.height + 4), title, fill=(30, 32, 36), font=small)
    canvas.save(out, quality=92)
