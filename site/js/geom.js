// Watertight solids via the official manifold-3d WASM build. Millimeters.
// Operations follow tactile_math.geom. Callers set the circular defaults
// (16 segments, 0.4 mm edge, 14 degrees) before building.

export function check(man, what) {
  const status = String(man.status());
  if (man.isEmpty() || !status.endsWith("NoError")) {
    throw new Error(`${what} failed: status=${status} empty=${man.isEmpty()}`);
  }
  return man;
}

export function unite(Manifold, parts) {
  const live = [];
  for (const part of parts) {
    if (part && !part.isEmpty()) live.push(part);
    else if (part) part.delete();
  }
  if (!live.length) throw new Error("union of nothing");
  let acc = live[0];
  let buf = [];
  const flush = () => {
    const next = check(Manifold.union([acc, ...buf]), "union");
    acc.delete();
    for (const part of buf) part.delete();
    acc = next;
    buf = [];
  };
  for (let i = 1; i < live.length; i++) {
    buf.push(live[i]);
    if (buf.length >= 48) flush();
  }
  if (buf.length) flush();
  return acc;
}

export function subtract(Manifold, a, b) {
  const man = Manifold.difference([a, b]);
  a.delete();
  b.delete();
  return check(man, "subtract");
}

export function ccw(CrossSection, points) {
  let area = 0;
  for (let i = 0; i < points.length; i++) {
    const p = points[i];
    const q = points[(i + 1) % points.length];
    area += p[0] * q[1] - p[1] * q[0];
  }
  const seq = area > 0 ? points : points.slice().reverse();
  return new CrossSection([seq]);
}

export function extrude(wasm, cs, height, z0 = 0) {
  let man = wasm.Manifold.extrude(cs, height);
  if (z0) {
    const moved = man.translate([0, 0, z0]);
    man.delete();
    man = moved;
  }
  return check(man, "extrude");
}

export function box(Manifold, x, y, z, sx, sy, sz) {
  const cube = Manifold.cube([sx, sy, sz], false);
  const man = cube.translate([x, y, z]);
  if (man !== cube) cube.delete();
  return check(man, "box");
}

function basis(direction) {
  const n = Math.hypot(direction[0], direction[1], direction[2]);
  const z = [direction[0] / n, direction[1] / n, direction[2] / n];
  const tmp = Math.abs(z[2]) < 0.9 ? [0, 0, 1] : [0, 1, 0];
  let x = [
    tmp[1] * z[2] - tmp[2] * z[1],
    tmp[2] * z[0] - tmp[0] * z[2],
    tmp[0] * z[1] - tmp[1] * z[0],
  ];
  const xn = Math.hypot(x[0], x[1], x[2]);
  x = [x[0] / xn, x[1] / xn, x[2] / xn];
  const y = [
    z[1] * x[2] - z[2] * x[1],
    z[2] * x[0] - z[0] * x[2],
    z[0] * x[1] - z[1] * x[0],
  ];
  return [x, y, z];
}

export function cylinderBetween(Manifold, a, b, radius, segments = 14) {
  const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
  const length = Math.hypot(d[0], d[1], d[2]);
  if (length < 1e-4) {
    const sphere = Manifold.sphere(radius, segments);
    const moved = sphere.translate(a);
    if (moved !== sphere) sphere.delete();
    return check(moved, "sphere");
  }
  const cyl = Manifold.cylinder(length, radius, radius, segments, false);
  const [x, y, z] = basis(d);
  // Column-major 4x4. Columns are the new X, Y, Z axes and the translation.
  const m = [
    x[0], x[1], x[2], 0,
    y[0], y[1], y[2], 0,
    z[0], z[1], z[2], 0,
    a[0], a[1], a[2], 1,
  ];
  const moved = cyl.transform(m);
  cyl.delete();
  return check(moved, "cylinder");
}

export function tube(Manifold, points, radius, segments = 12) {
  if (points.length < 2) throw new Error("tube needs two points");
  const parts = [];
  for (const p of points) {
    const sphere = Manifold.sphere(radius, segments);
    const moved = sphere.translate(p);
    if (moved !== sphere) sphere.delete();
    parts.push(moved);
  }
  for (let i = 0; i < points.length - 1; i++) {
    const a = points[i];
    const b = points[i + 1];
    if (Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) < 1e-4) continue;
    parts.push(cylinderBetween(Manifold, a, b, radius, segments));
  }
  return unite(Manifold, parts);
}

export function ribbon(wasm, points, width, height, z0) {
  const { CrossSection } = wasm;
  const r = width / 2;
  const caps = [];
  for (let i = 0; i < points.length - 1; i++) {
    const a = points[i];
    const b = points[i + 1];
    if (Math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-4) continue;
    const c0 = CrossSection.circle(r, 12).translate([a[0], a[1]]);
    const c1 = CrossSection.circle(r, 12).translate([b[0], b[1]]);
    const hull = CrossSection.hull([c0, c1]);
    c0.delete();
    c1.delete();
    caps.push(hull);
  }
  if (!caps.length) throw new Error("ribbon collapsed");
  let cs = caps[0];
  for (let i = 1; i < caps.length; i++) {
    const next = cs.add(caps[i]);
    cs.delete();
    caps[i].delete();
    cs = next;
  }
  const man = extrude(wasm, cs, height, z0);
  cs.delete();
  return man;
}

export function cone(Manifold, x, y, z0, radius, height) {
  // Blunt cone, as tactile_math.geom.cone: the tip is 0.25 mm across.
  const cyl = Manifold.cylinder(height, radius, 0.25, 20, false);
  const man = cyl.translate([x, y, z0]);
  if (man !== cyl) cyl.delete();
  return check(man, "cone");
}

export function sphereAt(Manifold, radius, segments, p) {
  const sphere = Manifold.sphere(radius, segments);
  const man = sphere.translate(p);
  if (man !== sphere) sphere.delete();
  return man;
}
