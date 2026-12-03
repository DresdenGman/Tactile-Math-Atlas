"""Watertight solids via manifold3d. Units are millimeters."""

from __future__ import annotations

import struct

import numpy as np
import manifold3d as m3d

m3d.set_circular_segments(16)
m3d.set_min_circular_edge_length(0.4)
m3d.set_min_circular_angle(14.0)


def _ok(man: m3d.Manifold, what: str) -> m3d.Manifold:
    status = str(man.status())
    if man.is_empty() or not status.endswith("NoError"):
        raise RuntimeError(f"{what} failed: status={status} empty={man.is_empty()}")
    return man


def unite(parts: list[m3d.Manifold]) -> m3d.Manifold:
    parts = [p for p in parts if p is not None and not p.is_empty()]
    if not parts:
        raise RuntimeError("union of nothing")
    acc = parts[0]
    buf: list[m3d.Manifold] = []
    for part in parts[1:]:
        buf.append(part)
        if len(buf) >= 48:
            acc = _ok(m3d.Manifold.batch_boolean([acc, *buf], m3d.OpType.Add), "union")
            buf = []
    if buf:
        acc = _ok(m3d.Manifold.batch_boolean([acc, *buf], m3d.OpType.Add), "union")
    return acc


def rect(x0: float, y0: float, x1: float, y1: float) -> m3d.CrossSection:
    return m3d.CrossSection.square((x1 - x0, y1 - y0), False).translate((x0, y0))


def extrude(cs: m3d.CrossSection, height: float, z0: float = 0.0) -> m3d.Manifold:
    man = m3d.Manifold.extrude(cs, height)
    if z0:
        man = man.translate((0.0, 0.0, z0))
    return _ok(man, "extrude")


def box(x: float, y: float, z: float, sx: float, sy: float, sz: float) -> m3d.Manifold:
    """Axis-aligned box with its minimum corner at (x, y, z)."""
    return _ok(m3d.Manifold.cube((sx, sy, sz), False).translate((x, y, z)), "box")


def _basis(direction: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    z = direction / np.linalg.norm(direction)
    tmp = np.array([0.0, 0.0, 1.0]) if abs(z[2]) < 0.9 else np.array([0.0, 1.0, 0.0])
    x = np.cross(tmp, z)
    x = x / np.linalg.norm(x)
    y = np.cross(z, x)
    return x, y, z


def cylinder_between(a, b, radius: float, segments: int = 14) -> m3d.Manifold:
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    d = b - a
    length = float(np.linalg.norm(d))
    if length < 1e-4:
        return _ok(m3d.Manifold.sphere(radius, segments).translate(a.tolist()), "sphere")
    cyl = m3d.Manifold.cylinder(length, radius, radius, segments, False)
    x, y, z = _basis(d)
    m = [
        [float(x[0]), float(y[0]), float(z[0]), float(a[0])],
        [float(x[1]), float(y[1]), float(z[1]), float(a[1])],
        [float(x[2]), float(y[2]), float(z[2]), float(a[2])],
    ]
    return _ok(cyl.transform(m), "cylinder")


def tube(points, radius: float, segments: int = 12) -> m3d.Manifold:
    """Round cord through 3D points. A sphere sits on every joint."""
    pts = [np.asarray(p, dtype=float) for p in points]
    if len(pts) < 2:
        raise RuntimeError("tube needs two points")
    parts: list[m3d.Manifold] = []
    for p in pts:
        parts.append(m3d.Manifold.sphere(radius, segments).translate(p.tolist()))
    for a, b in zip(pts, pts[1:]):
        if np.linalg.norm(b - a) < 1e-4:
            continue
        parts.append(cylinder_between(a, b, radius, segments))
    return unite(parts)


def ribbon(points2d, width: float, height: float, z0: float) -> m3d.Manifold:
    """Flat-topped bar with round ends, following a polyline on the plate."""
    pts = [np.asarray(p, dtype=float) for p in points2d]
    if len(pts) < 2:
        raise RuntimeError("ribbon needs two points")
    r = width / 2
    caps = []
    for a, b in zip(pts, pts[1:]):
        if np.linalg.norm(b - a) < 1e-4:
            continue
        c0 = m3d.CrossSection.circle(r, 12).translate((float(a[0]), float(a[1])))
        c1 = m3d.CrossSection.circle(r, 12).translate((float(b[0]), float(b[1])))
        caps.append(m3d.CrossSection.batch_hull([c0, c1]))
    if not caps:
        raise RuntimeError("ribbon collapsed")
    cs = caps[0]
    for extra in caps[1:]:
        cs = cs + extra
    return extrude(cs, height, z0)


def cone(x: float, y: float, z0: float, radius: float, height: float) -> m3d.Manifold:
    """Blunt cone. The tip is 0.25 mm across so a 0.4 mm nozzle can print it."""
    man = m3d.Manifold.cylinder(height, radius, 0.25, 20, False)
    return _ok(man.translate((x, y, z0)), "cone")


def heightfield(xs, ys, z_grid, z_bottom: float) -> m3d.Manifold:
    """Solid under a grid. ``z_grid[i, j]`` matches ``xs[i]``, ``ys[j]``."""
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    z_grid = np.asarray(z_grid, dtype=float)
    nx, ny = len(xs) - 1, len(ys) - 1

    def vid(i: int, j: int) -> int:
        return i * (ny + 1) + j

    ntop = (nx + 1) * (ny + 1)
    verts = np.zeros((ntop * 2, 3), np.float32)
    for i in range(nx + 1):
        for j in range(ny + 1):
            verts[vid(i, j)] = (xs[i], ys[j], z_grid[i, j])
            verts[ntop + vid(i, j)] = (xs[i], ys[j], z_bottom)
    faces: list[tuple[int, int, int]] = []

    def quad(p, q, r, s):
        faces.append((p, q, r))
        faces.append((p, r, s))

    for i in range(nx):
        for j in range(ny):
            a, b = vid(i, j), vid(i + 1, j)
            c, d = vid(i + 1, j + 1), vid(i, j + 1)
            faces.append((a, b, c))
            faces.append((a, c, d))
            a2, b2, c2, d2 = a + ntop, b + ntop, c + ntop, d + ntop
            faces.append((a2, d2, c2))
            faces.append((a2, c2, b2))
    for j in range(ny):
        t0, t1 = vid(0, j), vid(0, j + 1)
        quad(t0, t1, t1 + ntop, t0 + ntop)
        t0, t1 = vid(nx, j), vid(nx, j + 1)
        quad(t0, t0 + ntop, t1 + ntop, t1)
    for i in range(nx):
        t0, t1 = vid(i, 0), vid(i + 1, 0)
        quad(t0, t0 + ntop, t1 + ntop, t1)
        t0, t1 = vid(i, ny), vid(i + 1, ny)
        quad(t0, t1, t1 + ntop, t0 + ntop)
    mesh = m3d.Mesh(
        vert_properties=np.ascontiguousarray(verts, dtype=np.float32),
        tri_verts=np.ascontiguousarray(np.array(faces, np.uint32), dtype=np.uint32),
    )
    man = _ok(m3d.Manifold(mesh), "heightfield")
    if man.volume() <= 0:
        raise RuntimeError("heightfield has no volume")
    return man


def mesh_arrays(man: m3d.Manifold) -> tuple[np.ndarray, np.ndarray]:
    mesh = man.to_mesh()
    verts = np.array(mesh.vert_properties[:, :3], dtype=np.float64, copy=True)
    faces = np.array(mesh.tri_verts, dtype=np.int64, copy=True)
    return verts, faces


def write_stl(path: str, man: m3d.Manifold, name: str) -> int:
    """Binary STL. Triangles are sorted so two runs produce the same bytes."""
    verts, faces = mesh_arrays(man)
    tris = []
    for i0, i1, i2 in faces:
        p0, p1, p2 = verts[i0], verts[i1], verts[i2]
        n = np.cross(p1 - p0, p2 - p0)
        ln = np.linalg.norm(n)
        if ln < 1e-12:
            continue
        n = n / ln
        rec = (tuple(np.round(p0, 5)), tuple(np.round(p1, 5)), tuple(np.round(p2, 5)))
        key = tuple(sorted(rec)) + rec
        tris.append((key, n, p0, p1, p2))
    tris.sort(key=lambda item: item[0])
    header = f"tactile-math-atlas {name}".encode("ascii", "replace")[:80]
    header = header + b" " * (80 - len(header))
    with open(path, "wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(tris)))
        for _, n, p0, p1, p2 in tris:
            f.write(struct.pack("<12fH", *n, *p0, *p1, *p2, 0))
    return len(tris)
