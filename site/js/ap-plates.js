// The twelve AP Calculus and AP Statistics plates of tactile_math.ap_plates,
// in the same order of operations, so the union matches the Python mesh.
// tests/test_browser_parity.py compares each one with Python.

import { cellsFor, cellWidth } from "./braille.js";
import { compile } from "./expr.js";
import { box, ccw, cone, extrude, sphereAt, unite } from "./geom.js";
import { clipPolyline } from "./paths.js";
import { Plate, finishPlate } from "./plate.js";
import {
  SAMPLING_BIN_WIDTH,
  SAMPLING_SCALE,
  SCATTER_X,
  SCATTER_Y,
  binnedMean,
  leastSquares,
  npLinspace,
  populationBars,
  riemannHeights,
} from "./ap-math.js";

export const AP_KINDS = ["area", "riemann", "polar", "parametric", "scatter", "histogram"];

export function buildAp(wasm, specFile, glyphs, spec) {
  const plate = new Plate(wasm, specFile, glyphs, spec);
  const build = {
    area, riemann, polar, parametric, scatter, histogram,
  }[spec.kind];
  if (!build) throw new Error(`not an AP plate kind: ${spec.kind}`);
  return build(plate);
}

function norm(v) {
  return Math.sqrt(v[0] * v[0] + v[1] * v[1]);
}

function expandPlot(plate) {
  // Open the field between the title clearance and the scale bar.
  const y0 = Math.max(plate.data[1], plate.brailleFloor + 1.5);
  plate.data = [18, y0, 116, 100];
}

function curve(plate, expr, name) {
  const mapper = plate.mapper();
  const fn = compile(expr);
  const xs = npLinspace(plate.spec.xmin, plate.spec.xmax, 400);
  const ys = xs.map((x) => fn(x));
  let drew = false;
  for (const run of clipPolyline(xs.map((x, i) => mapper.xy(x, ys[i])), plate.data)) {
    plate.drawTexture(run, "cord");
    drew = true;
  }
  if (!drew) throw new Error(`${plate.spec.id} ${name} is outside the window`);
  return { mapper, xs, ys };
}

function axesOriginTicks(plate, mapper) {
  const [xAt, yAt] = plate.addAxes(mapper);
  if (plate.spec.origin !== false) plate.addOrigin(mapper);
  plate.addTicks(mapper, xAt, yAt);
}

function area(plate) {
  const { spec, Manifold } = plate;
  expandPlot(plate);
  const { mapper } = curve(plate, spec.expr, "curve");
  const a = Number(spec.area_a);
  const b = Number(spec.area_b);
  const fn = compile(spec.expr);
  // Step in plate millimeters so the thin part near x = 0 still gets a dot.
  const dx = 3.1 / mapper.sx;
  const dy = 3.1 / mapper.sy;
  const spheres = [];
  const mathX = [];
  let x = a + dx * 0.45;
  while (x < b - dx * 0.2) {
    const top = fn(x);
    if (top > 0.03) {
      let y = Math.min(dy * 0.45, top * 0.55);
      let placed = false;
      while (y < top - 0.03) {
        spheres.push(mapper.xy(x, y));
        mathX.push(x);
        placed = true;
        y += dy;
      }
      if (!placed) {
        spheres.push(mapper.xy(x, Math.max(top * 0.5, 0.04)));
        mathX.push(x);
      }
    }
    x += dx;
  }
  if (spheres.length < 8 || Math.min(...mathX) > 0.8 || Math.max(...mathX) < 3.6) {
    throw new Error(`${spec.id} area texture does not span the interval`);
  }
  const radius = 0.85;
  const z = plate.h + 0.15;
  const parts = [];
  for (const [px, py] of spheres) {
    parts.push(sphereAt(Manifold, radius, 12, [px, py, z]));
    plate.plan.push(["dot", px, py, radius]);
  }
  plate.add(unite(Manifold, parts), "stipple");
  plate.block(spheres.map((p) => [p[0], p[1]]), 2.2);
  // Name the dots in the empty upper left, in print and braille.
  const [labelX, labelY] = mapper.xy(1.15, 12.2);
  const areaBox = plate.print("AREA", labelX, labelY, 6.0, 32.0);
  plate.braille("area", "word", false, 34.0, areaBox[1] - 16.0, "area-key", false);
  axesOriginTicks(plate, mapper);
  for (const edge of [a, b]) {
    const [px, py] = mapper.xy(edge, 0);
    plate.add(cone(Manifold, px, py, plate.h - 0.15, 2.15, 4.2), "point");
    plate.block([[px, py]], 4.4);
  }
  plate.placeNemethLabel();
  return finishPlate(plate, mapper, { stipple_count: spheres.length });
}

function riemann(plate) {
  const { spec, Manifold, dims } = plate;
  expandPlot(plate);
  const info = riemannHeights(spec.riemann);
  // Rectangles first, then the cord, so the curve is the taller texture.
  const mapper = plate.mapper();
  const gap = 2.2;
  let prevLength = 0;
  const rects = [];
  info.samples.forEach((sample, i) => {
    const height = info.heights[i];
    const left = info.a + i * info.dx;
    const right = left + info.dx;
    const [px0, axisY] = mapper.xy(left, 0);
    const [px1] = mapper.xy(right, 0);
    let [xa, xb] = px0 <= px1 ? [px0, px1] : [px1, px0];
    xa += gap / 2;
    xb -= gap / 2;
    if (xb - xa < 6.0) throw new Error(`${spec.id} rectangle is narrower than 6 mm`);
    let ya, yb, kind;
    if (height <= 1e-9) {
      // The top rail of an open frame clears the cord at the interval's right edge.
      const mathRight = right - (gap / 2) / mapper.sx;
      const curveY = axisY + (mathRight ** 2) * mapper.sy;
      const railBottom = curveY + dims.cord_radius + 2.0;
      [ya, yb] = [axisY, railBottom + 2.6];
      zeroFrame(plate, xa, xb, ya, yb);
      kind = "zero-marker";
    } else {
      const [, topY] = mapper.xy(left, height);
      [ya, yb] = [axisY, topY];
      if (yb < ya) [ya, yb] = [yb, ya];
      if (yb - ya < 6.0) yb = ya + 6.0;
      if (yb - ya < prevLength + 3.0) yb = ya + prevLength + 3.0;
      plate.add(box(Manifold, xa, ya, plate.h - 0.15, xb - xa, yb - ya, 1.2), "rect");
      kind = "bar";
    }
    plate.block([[xa, ya], [xb, ya], [xb, yb], [xa, yb], [xa, ya]], 1.6);
    plate.plan.push(["rect", [xa, ya, xb, yb], kind]);
    prevLength = yb - ya;
    rects.push({ sample, height, kind, width_mm: xb - xa, length_mm: yb - ya });
  });
  curve(plate, "x^2", "curve");
  axesOriginTicks(plate, mapper);
  plate.placeNemethLabel();
  return finishPlate(plate, mapper, { rectangles: rects });
}

function zeroFrame(plate, xa, xb, ya, yb) {
  const { Manifold } = plate;
  const stroke = 2.6;
  const z0 = plate.h - 0.15;
  const depth = 1.15;
  const railY = yb - stroke;
  plate.add(box(Manifold, xa, railY, z0, xb - xa, stroke, depth), "stipple");
  const postH = railY - (ya + 1.2);
  if (postH > 1.0) {
    plate.add(box(Manifold, xa, ya + 1.2, z0, stroke, postH, depth), "stipple");
    plate.add(box(Manifold, xb - stroke, ya + 1.2, z0, stroke, postH, depth), "stipple");
  }
  const parts = [];
  const radius = 1.3;
  const z = plate.h + 0.45;
  let x = xa + radius + 0.6;
  while (x <= xb - radius - 0.4) {
    parts.push(sphereAt(Manifold, radius, 12, [x, railY + stroke / 2, z]));
    x += 3.4;
  }
  if (parts.length < 3) throw new Error("zero-height frame has fewer than 3 rail domes");
  plate.add(unite(Manifold, parts), "stipple");
}

function polarR(name, theta) {
  if (name === "cardioid") return 1.0 + Math.cos(theta);
  if (name === "rose") return Math.cos(2.0 * theta);
  throw new Error(name);
}

function polar(plate) {
  const { spec } = plate;
  expandPlot(plate);
  const mapper = plate.mapper();
  const rMax = Number(spec.r_max);
  const rings = spec.rings && spec.rings.length ? spec.rings : [1.0];
  for (const radius of rings) {
    if (radius <= 0 || radius > rMax + 1e-9) continue;
    const ring = npLinspace(0, 2 * Math.PI, 96).map((t) => mapper.xy(radius * Math.cos(t), radius * Math.sin(t)));
    plate.drawTexture(ring, "grid");
  }
  // Eight low spokes. Theta 0 is to the right.
  for (let deg = 0; deg < 360; deg += 45) {
    const theta = deg * (Math.PI / 180);
    const end = mapper.xy(rMax * Math.cos(theta), rMax * Math.sin(theta));
    plate.drawTexture([mapper.xy(0, 0), end], "grid");
    if (deg % 90 === 0) {
      let anchor, prefs;
      // 90 and 270 only straight beyond their own spoke; sideways read as the wrong angle.
      if (deg === 270) {
        anchor = mapper.xy(0.0, -rMax);
        prefs = [[0, -1]];
      } else if (deg === 90) {
        anchor = mapper.xy(0.0, rMax);
        prefs = [[0, 1]];
      } else if (deg === 0) {
        anchor = mapper.xy(rMax + 0.28, 0.2);
        prefs = [[1, 0], [1, 1], [1, -1]];
      } else {
        anchor = mapper.xy(-(rMax + 0.28), 0.2);
        prefs = [[-1, 0], [-1, 1], [-1, -1]];
      }
      plate.tryBraille(String(deg), "number", false, anchor, prefs, `angle-${deg}`);
    }
  }
  const pts = npLinspace(0, 2 * Math.PI, 480).map((theta) => {
    // A negative r points the opposite way, the usual polar convention.
    let used = polarR(spec.polar, theta);
    let ang = theta;
    if (used < 0) {
      used = -used;
      ang += Math.PI;
    }
    return mapper.xy(used * Math.cos(ang), used * Math.sin(ang));
  });
  plate.drawTexture(pts, "cord");
  if (spec.origin !== false) plate.addOrigin(mapper);
  plate.placeNemethLabel();
  return finishPlate(plate, mapper);
}

const BEAD = 1.7;
const START_SHIFT = 11.0;

function parametric(plate) {
  const { Manifold } = plate;
  expandPlot(plate);
  // Square plot on the left, so "start" has a margin on the right.
  const y0 = plate.data[1];
  const side = Math.min(plate.data[3] - y0, 64.0);
  plate.data = [20.0, y0, 20.0 + side, y0 + side];
  const mapper = plate.mapper();
  const pts = npLinspace(0, 2 * Math.PI, 400).map((t) => mapper.xy(Math.cos(t), Math.sin(t)));
  plate.drawTexture(pts, "cord");
  for (const t of [Math.PI / 4, (3 * Math.PI) / 4, (5 * Math.PI) / 4, (7 * Math.PI) / 4]) {
    // Just outside the circle, along the tangent (-sin t, cos t).
    const ox = 1.18 * Math.cos(t);
    const oy = 1.18 * Math.sin(t);
    const dx = -Math.sin(t);
    const dy = Math.cos(t);
    const base = mapper.xy(ox, oy);
    const ahead = mapper.xy(ox + 0.15 * dx, oy + 0.15 * dy);
    let direction = [ahead[0] - base[0], ahead[1] - base[1]];
    const n = norm(direction);
    direction = [direction[0] / n, direction[1] / n];
    smallArrow(plate, base, direction);
  }
  // A bead at t = 0, where the trip starts.
  const [sx, sy] = mapper.xy(1.0, 0.0);
  plate.add(sphereAt(Manifold, BEAD, 16, [sx, sy, plate.h + 0.35]), "beads");
  plate.block([[sx, sy]], BEAD + 2.2);
  plate.plan.push(["dot", sx, sy, BEAD]);
  // After the axes: the bead sits at the x arrowhead, so the word steps up (then down) off it.
  axesOriginTicks(plate, mapper);
  plate.tryBraille("start", "word", false, [sx + START_SHIFT, sy], [[1, 1], [1, -1]], "start");
  plate.placeNemethLabel();
  return finishPlate(plate, mapper);
}

function smallArrow(plate, base, d) {
  const side = [-d[1], d[0]];
  const tip = [base[0] + d[0] * 5.2, base[1] + d[1] * 5.2];
  const left = [base[0] + side[0] * 1.7, base[1] + side[1] * 1.7];
  const right = [base[0] - side[0] * 1.7, base[1] - side[1] * 1.7];
  const cs = ccw(plate.CrossSection, [tip, left, right]);
  const man = extrude(plate.wasm, cs, 1.85, plate.h - 0.12);
  cs.delete();
  plate.add(man, "arrow");
  plate.block([base, tip], 2.4);
  plate.plan.push(["line", [base, tip], "arrow"]);
}

function scatter(plate) {
  const { spec, Manifold } = plate;
  expandPlot(plate);
  // The title names the plot. This second label says the points are not measurements.
  const titleBox = plate.printBoxes[plate.printBoxes.length - 1];
  plate.print("MADE UP", 74.0, titleBox[1] + 0.4, 6.2, 44.0);
  plate.braille("made up", "word", false, 74.0, plate.dot1Y, "made-up", true);
  const mapper = plate.mapper();
  const fit = leastSquares();
  const domeR = 1.7;
  const centers = [];
  SCATTER_X.forEach((x, i) => {
    const [px, py] = mapper.xy(x, SCATTER_Y[i]);
    plate.add(sphereAt(Manifold, domeR, 16, [px, py, plate.h + 0.55]), "point");
    plate.block([[px, py]], domeR + 2.4);
    plate.plan.push(["dot", px, py, domeR]);
    centers.push([px, py]);
  });
  const lineX = npLinspace(Math.max(spec.xmin, 0.2), Math.min(spec.xmax, 9.0), 120);
  const mapped = lineX.map((x) => mapper.xy(x, fit.slope * x + fit.intercept));
  for (const run of clipPolyline(mapped, plate.data)) {
    for (const piece of splitAround(run, centers, domeR + 3.0)) plate.drawTexture(piece, "hatch");
  }
  axesOriginTicks(plate, mapper);
  plate.placeNemethLabel();
  return finishPlate(plate, mapper);
}

function splitAround(run, centers, radius) {
  // Drop the part of a polyline that comes within radius of a point.
  const pieces = [];
  let current = [];
  for (const p of run) {
    const hit = centers.some((c) => norm([p[0] - c[0], p[1] - c[1]]) < radius);
    if (hit) {
      if (current.length >= 2) pieces.push(current);
      current = [];
    } else {
      current.push(p);
    }
  }
  if (current.length >= 2) pieces.push(current);
  return pieces;
}

const SPARSE_BAR_WIDTH = 6.2;
const HIST_BASELINE_RISE = 11.0;
const HIST_LABEL_DOT1 = 4.5;
const HIST_TICK_BELOW = 2.4;
const HIST_LEFT_INSET = 10.0;
const HIST_RIGHT_INSET = 6.0;

// Python round(x, 3) rounds the exact binary value; so does toFixed.
const round3 = (v) => Number(v.toFixed(3));

function numberLabel(plate, text, cx, dot1, name) {
  const cells = cellsFor(plate.letters, text, "number", true, plate.code(), plate.dims.nemeth || null);
  plate.braille(text, "number", true, cx - cellWidth(plate.dims, cells.length) / 2, dot1, name, false);
}

function histogram(plate) {
  const { spec, Manifold, dims } = plate;
  expandPlot(plate);
  const [x0, y0, x1, y1] = plate.data;
  const rows = spec.histogram === "population" ? populationBars() : binnedMean(Number(spec.sample_n));
  if (rows.length < 4) throw new Error(`${spec.id} histogram does not have enough bars to show the shape`);
  // Bar length, upward from a baseline, is probability on one shared scale.
  const scale = SAMPLING_SCALE;
  // Bin numbers sit just above the braille floor; the baseline is 2.5 mm above their dots.
  const baseline = y0 + HIST_BASELINE_RISE;
  const full = y1 - 6.0 - baseline;
  if (full < 36.0) throw new Error(`${spec.id} bar scale is shorter than 36 mm`);
  // The braille 4 fits at the right end; the y ticks stay 2 mm clear of a 6.2 mm bar at 0.
  const left = x0 + HIST_LEFT_INSET;
  const right = x1 - HIST_RIGHT_INSET;
  const span = 4.0;
  const slot = (right - left) / (span / SAMPLING_BIN_WIDTH);
  const gap = 2.05;
  const barW = slot - gap;
  if (barW < 2.0 || gap < 2.0) throw new Error(`${spec.id} bars would be ${barW.toFixed(2)} mm wide`);
  // A bar with no neighbor in the next slot widens up to 6.2 mm, keeping a 2 mm gap.
  const xs = rows.map((row) => left + (row.center / span) * (right - left));
  const widths = xs.map((cx, i) => {
    let room = Infinity;
    xs.forEach((other, j) => {
      if (j !== i) room = Math.min(room, Math.abs(cx - other));
    });
    room -= gap;
    const edge = 2.0 * (dims.plate_w - 2.0 - cx);
    return round3(Math.max(barW, Math.min(SPARSE_BAR_WIDTH, room, edge)));
  });
  for (let i = 0; i < xs.length - 1; i++) {
    const g = xs[i + 1] - xs[i] - (widths[i] + widths[i + 1]) / 2;
    if (g < 2.0) throw new Error(`${spec.id} bars would be ${g.toFixed(2)} mm apart`);
  }
  const lengths = [];
  rows.forEach((row, i) => {
    const cx = xs[i];
    const bw = widths[i];
    let length = full * (row.probability / scale);
    if (length < 2.4) length = 2.4;
    plate.add(box(Manifold, cx - bw / 2, baseline, plate.h - 0.15, bw, length, 1.15), "bar");
    if (length >= 7.0) {
      const bumps = [];
      let y = baseline + 2.4;
      while (y < baseline + length - 1.6) {
        bumps.push(sphereAt(Manifold, 0.7, 10, [cx, y, plate.h + 0.85]));
        y += 3.4;
      }
      if (bumps.length) plate.add(unite(Manifold, bumps), "stipple");
    }
    plate.block([[cx, baseline], [cx, baseline + length]], bw / 2 + 1.2);
    plate.plan.push(["rect", [cx - bw / 2, baseline, cx + bw / 2, baseline + length], "bar"]);
    lengths.push(length);
  });
  plate.drawTexture([[left - 6.0, baseline], [right + 2.0, baseline]], "axis");
  // Two y ticks on the shared scale: 50 is probability 1/2, 25 is 1/4.
  for (const [prob, text] of [[0.25, "25"], [0.5, "50"]]) {
    const ty = baseline + full * (prob / scale);
    plate.drawTexture([[left - 10.5, ty], [left - SPARSE_BAR_WIDTH / 2 - 2.0, ty]], "axis");
    plate.print(text, 6.5, ty - 1.5, 6.0, 14.0);
    plate.braille(text, "number", true, 6.2, ty - 12.5, `y-${text}`, false);
  }
  for (const value of [0, 1, 2, 3, 4]) {
    const cx = left + (value / span) * (right - left);
    plate.drawTexture([[cx, baseline - HIST_TICK_BELOW], [cx, baseline + 1.2]], "axis");
    numberLabel(plate, String(value), cx, y0 + HIST_LABEL_DOT1, `bin-${value}`);
  }
  plate.placeNemethLabel();
  return finishPlate(plate, null, {
    histogram: {
      centers: rows.map((r) => r.center),
      probabilities: rows.map((r) => r.probability),
      bar_lengths_mm: lengths,
      bar_widths_mm: widths,
      mm_per_probability: full / scale,
    },
  });
}
