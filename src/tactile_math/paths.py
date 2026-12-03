"""2D clipping and resampling. Coordinates are millimeters on the plate."""

from __future__ import annotations

import numpy as np

_LEFT, _RIGHT, _BOTTOM, _TOP = 1, 2, 4, 8


def _code(x: float, y: float, rect) -> int:
    x0, y0, x1, y1 = rect
    c = 0
    if x < x0:
        c |= _LEFT
    elif x > x1:
        c |= _RIGHT
    if y < y0:
        c |= _BOTTOM
    elif y > y1:
        c |= _TOP
    return c


def clip_segment(a, b, rect):
    x0, y0 = float(a[0]), float(a[1])
    x1, y1 = float(b[0]), float(b[1])
    c0, c1 = _code(x0, y0, rect), _code(x1, y1, rect)
    for _ in range(12):
        if c0 == 0 and c1 == 0:
            return (x0, y0), (x1, y1)
        if c0 & c1:
            return None
        c = c0 or c1
        rx0, ry0, rx1, ry1 = rect
        if c & _TOP:
            x = x0 + (x1 - x0) * (ry1 - y0) / (y1 - y0)
            y = ry1
        elif c & _BOTTOM:
            x = x0 + (x1 - x0) * (ry0 - y0) / (y1 - y0)
            y = ry0
        elif c & _RIGHT:
            y = y0 + (y1 - y0) * (rx1 - x0) / (x1 - x0)
            x = rx1
        else:
            y = y0 + (y1 - y0) * (rx0 - x0) / (x1 - x0)
            x = rx0
        if c == c0:
            x0, y0, c0 = x, y, _code(x, y, rect)
        else:
            x1, y1, c1 = x, y, _code(x, y, rect)
    return None


def clip_polyline(points, rect) -> list[np.ndarray]:
    pts = [np.asarray(p, dtype=float) for p in points]
    runs: list[list] = []
    cur: list = []
    for a, b in zip(pts, pts[1:]):
        seg = clip_segment(a, b, rect)
        if seg is None:
            if len(cur) >= 2:
                runs.append(cur)
            cur = []
            continue
        c, d = seg
        if not cur:
            cur = [c, d]
            continue
        if abs(c[0] - cur[-1][0]) > 0.6 or abs(c[1] - cur[-1][1]) > 0.6:
            if len(cur) >= 2:
                runs.append(cur)
            cur = [c, d]
        else:
            cur.append(d)
    if len(cur) >= 2:
        runs.append(cur)
    return [np.asarray(r, dtype=float) for r in runs]


def resample(points: np.ndarray, step: float) -> np.ndarray:
    pts = np.asarray(points, dtype=float)
    if len(pts) < 2:
        return pts
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    total = float(seg.sum())
    if total < step:
        return pts
    n = max(1, int(round(total / step)))
    targets = np.linspace(0.0, total, n + 1)
    out = [pts[0]]
    acc = 0.0
    j = 0
    for target in targets[1:-1]:
        while j < len(seg) and acc + seg[j] < target:
            acc += seg[j]
            j += 1
        if j >= len(seg):
            break
        t = (target - acc) / seg[j] if seg[j] else 0.0
        out.append(pts[j] * (1 - t) + pts[j + 1] * t)
    out.append(pts[-1])
    return np.asarray(out, dtype=float)


def walk(points: np.ndarray, spacing: float, offset: float = 0.0):
    """Yield (point, tangent) at arc-length intervals."""
    pts = np.asarray(points, dtype=float)
    if len(pts) < 2:
        return
    dist = 0.0
    next_d = offset
    for a, b in zip(pts, pts[1:]):
        delta = b - a
        seg_len = float(np.linalg.norm(delta))
        if seg_len < 1e-8:
            continue
        direction = delta / seg_len
        while dist + seg_len >= next_d - 1e-8:
            t = (next_d - dist) / seg_len
            if 0.0 <= t <= 1.0:
                yield a + t * delta, direction
            next_d += spacing
        dist += seg_len


def segment_hits_rect(a, b, rect) -> bool:
    return clip_segment(a, b, rect) is not None


def box_hits_polylines(box, polylines, pad: float) -> bool:
    x0, y0, x1, y1 = box
    grown = (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    for poly in polylines:
        arr = np.asarray(poly, dtype=float)
        if len(arr) == 1:
            x, y = arr[0]
            if grown[0] <= x <= grown[2] and grown[1] <= y <= grown[3]:
                return True
            continue
        for a, b in zip(arr, arr[1:]):
            if segment_hits_rect(a, b, grown):
                return True
    return False
