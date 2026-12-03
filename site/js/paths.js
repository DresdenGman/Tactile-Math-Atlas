// 2D clipping and resampling. Same rules as tactile_math.paths.

const LEFT = 1, RIGHT = 2, BOTTOM = 4, TOP = 8;

function code(x, y, rect) {
  const [x0, y0, x1, y1] = rect;
  let c = 0;
  if (x < x0) c |= LEFT;
  else if (x > x1) c |= RIGHT;
  if (y < y0) c |= BOTTOM;
  else if (y > y1) c |= TOP;
  return c;
}

export function clipSegment(a, b, rect) {
  let x0 = a[0], y0 = a[1], x1 = b[0], y1 = b[1];
  let c0 = code(x0, y0, rect);
  let c1 = code(x1, y1, rect);
  for (let n = 0; n < 12; n++) {
    if (c0 === 0 && c1 === 0) return [[x0, y0], [x1, y1]];
    if (c0 & c1) return null;
    const c = c0 || c1;
    const [rx0, ry0, rx1, ry1] = rect;
    let x, y;
    if (c & TOP) {
      x = x0 + ((x1 - x0) * (ry1 - y0)) / (y1 - y0);
      y = ry1;
    } else if (c & BOTTOM) {
      x = x0 + ((x1 - x0) * (ry0 - y0)) / (y1 - y0);
      y = ry0;
    } else if (c & RIGHT) {
      y = y0 + ((y1 - y0) * (rx1 - x0)) / (x1 - x0);
      x = rx1;
    } else {
      y = y0 + ((y1 - y0) * (rx0 - x0)) / (x1 - x0);
      x = rx0;
    }
    if (c === c0) {
      x0 = x; y0 = y; c0 = code(x, y, rect);
    } else {
      x1 = x; y1 = y; c1 = code(x, y, rect);
    }
  }
  return null;
}

export function clipPolyline(points, rect) {
  const runs = [];
  let cur = [];
  for (let i = 0; i < points.length - 1; i++) {
    const seg = clipSegment(points[i], points[i + 1], rect);
    if (!seg) {
      if (cur.length >= 2) runs.push(cur);
      cur = [];
      continue;
    }
    const [c, d] = seg;
    if (!cur.length) {
      cur = [c, d];
      continue;
    }
    const last = cur[cur.length - 1];
    if (Math.abs(c[0] - last[0]) > 0.6 || Math.abs(c[1] - last[1]) > 0.6) {
      if (cur.length >= 2) runs.push(cur);
      cur = [c, d];
    } else {
      cur.push(d);
    }
  }
  if (cur.length >= 2) runs.push(cur);
  return runs;
}

export function resample(points, step) {
  if (points.length < 2) return points.map((p) => p.slice());
  const seg = [];
  let total = 0;
  for (let i = 0; i < points.length - 1; i++) {
    const d = Math.hypot(points[i + 1][0] - points[i][0], points[i + 1][1] - points[i][1]);
    seg.push(d);
    total += d;
  }
  if (total < step) return points.map((p) => p.slice());
  const n = Math.max(1, Math.round(total / step));
  const out = [points[0].slice()];
  let acc = 0;
  let j = 0;
  for (let k = 1; k < n; k++) {
    const target = (total * k) / n;
    while (j < seg.length && acc + seg[j] < target) {
      acc += seg[j];
      j += 1;
    }
    if (j >= seg.length) break;
    const t = seg[j] ? (target - acc) / seg[j] : 0;
    const a = points[j];
    const b = points[j + 1];
    out.push([a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t]);
  }
  out.push(points[points.length - 1].slice());
  return out;
}

export function* walk(points, spacing, offset = 0) {
  if (points.length < 2) return;
  let dist = 0;
  let next = offset;
  for (let i = 0; i < points.length - 1; i++) {
    const a = points[i];
    const b = points[i + 1];
    const dx = b[0] - a[0];
    const dy = b[1] - a[1];
    const segLen = Math.hypot(dx, dy);
    if (segLen < 1e-8) continue;
    const direction = [dx / segLen, dy / segLen];
    while (dist + segLen >= next - 1e-8) {
      const t = (next - dist) / segLen;
      if (t >= 0 && t <= 1) yield [[a[0] + t * dx, a[1] + t * dy], direction];
      next += spacing;
    }
    dist += segLen;
  }
}

export function boxHitsPolylines(box, polylines, pad) {
  const grown = [box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad];
  for (const poly of polylines) {
    if (poly.length === 1) {
      const [x, y] = poly[0];
      if (grown[0] <= x && x <= grown[2] && grown[1] <= y && y <= grown[3]) return true;
      continue;
    }
    for (let i = 0; i < poly.length - 1; i++) {
      if (clipSegment(poly[i], poly[i + 1], grown)) return true;
    }
  }
  return false;
}
