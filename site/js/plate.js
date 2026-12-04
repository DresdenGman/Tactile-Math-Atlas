// One teacher plate: the graph path of tactile_math.assemble, driven by
// site/spec.json and the DejaVu glyph file. The AP plates of
// tactile_math.ap_plates are in ap-plates.js and reuse this Plate. Not the
// legend, tiles, or surfaces.

import { cellsFor, cellWidth, inkBounds, layoutCells } from "./braille.js";
import { compile, linspace } from "./expr.js";
import { box, ccw, cone, extrude, ribbon, sphereAt, subtract, tube, unite } from "./geom.js";
import { boxHitsPolylines, clipPolyline, resample, walk } from "./paths.js";
import { meshToStl } from "./stl.js";
import { fitCap, raisedText } from "./text.js";

function runs(xs, ys) {
  const out = [];
  let cx = [];
  let cy = [];
  for (let i = 0; i < xs.length; i++) {
    if (Number.isFinite(ys[i])) {
      cx.push(xs[i]);
      cy.push(ys[i]);
    } else if (cx.length) {
      out.push([cx, cy]);
      cx = [];
      cy = [];
    }
  }
  if (cx.length) out.push([cx, cy]);
  return out;
}

export class Mapper {
  constructor(xmin, xmax, ymin, ymax, rect, isotropic) {
    this.xmin = xmin;
    this.xmax = xmax;
    this.ymin = ymin;
    this.ymax = ymax;
    const [x0, y0, x1, y1] = rect;
    const w = x1 - x0;
    const h = y1 - y0;
    const dx = xmax - xmin;
    const dy = ymax - ymin;
    if (!(dx > 0) || !(dy > 0)) throw new Error("empty math window");
    if (isotropic) {
      const s = Math.min(w / dx, h / dy);
      this.sx = s;
      this.sy = s;
      this.ox = x0 + (w - s * dx) / 2;
      this.oy = y0 + (h - s * dy) / 2;
    } else {
      this.sx = w / dx;
      this.sy = h / dy;
      this.ox = x0;
      this.oy = y0;
    }
  }

  xy(x, y) {
    return [this.ox + (x - this.xmin) * this.sx, this.oy + (y - this.ymin) * this.sy];
  }

  inside(x, y) {
    return this.xmin < x && x < this.xmax && this.ymin < y && y < this.ymax;
  }

  axisXY() {
    const y = this.ymin <= 0 && 0 <= this.ymax ? 0 : this.ymin;
    return this.xy(this.xmin, y)[1];
  }

  axisYX() {
    const x = this.xmin <= 0 && 0 <= this.xmax ? 0 : this.xmin;
    return this.xy(x, this.ymin)[0];
  }
}

export class Plate {
  constructor(wasm, dims, glyphs, spec) {
    this.wasm = wasm;
    this.Manifold = wasm.Manifold;
    this.CrossSection = wasm.CrossSection;
    this.dims = dims;
    this.glyphs = glyphs;
    this.letters = dims.letters;
    if (!this.letters) throw new Error("spec.json is missing the braille table");
    this.spec = spec;
    this.h = dims.plate_h;
    this.buckets = {};
    this.dots = [];
    this.obstacles = [];
    this.pads = [];
    this.labelBoxes = [];
    this.printBoxes = [];
    this.placed = [];
    this.dropped = [];
    this.axisYRetry = null;
    // Flat outline of what is raised, for the page preview. Same entries as
    // the Python plan: ["rect", [x0, y0, x1, y1], role], ["dot", x, y, r],
    // ["line", points, role].
    this.plan = [];
    const r = dims.dot_diameter / 2;
    this.dot1Y = dims.edge_margin + r + 2 * dims.dot_spacing;
    this.chrome();
  }

  add(man, role) {
    if (!this.buckets[role]) this.buckets[role] = [];
    this.buckets[role].push(man);
  }

  chrome() {
    const { dims, h, Manifold, CrossSection } = this;
    const w = dims.plate_w;
    const d = dims.plate_d;
    let body = extrude(this.wasm, ccw(CrossSection, [[0, 0], [w, 0], [w, d], [0, d]]), h, 0);
    const clip = dims.clip;
    const clipCs = ccw(CrossSection, [[w - clip, d + 1], [w + 1, d + 1], [w + 1, d - clip]]);
    const clipSolid = extrude(this.wasm, clipCs, h + 0.6, -0.3);
    clipCs.delete();
    body = subtract(Manifold, body, clipSolid);
    const [nx, ny, nw, nd] = dims.notch;
    body = subtract(Manifold, body, box(Manifold, nx, ny - 0.4, -0.3, nw, nd + 0.4, h + 0.6));
    for (const y of dims.dovetail_ys) {
      const cs = ccw(CrossSection, this.dovetail("slot", y));
      const solid = extrude(this.wasm, cs, h + 0.6, -0.3);
      cs.delete();
      body = subtract(Manifold, body, solid);
    }
    const tongues = [];
    for (const y of dims.dovetail_ys) {
      const cs = ccw(CrossSection, this.dovetail("tongue", y));
      const solid = extrude(this.wasm, cs, h, 0);
      cs.delete();
      tongues.push(solid);
    }
    body = unite(Manifold, [body, ...tongues]);
    this.add(body, "base");
    const [hx, hy] = dims.home_xy;
    const hr = dims.home_radius;
    const sphere = Manifold.sphere(hr, 24);
    const home = sphere.translate([hx, hy, h + 1.65 - hr]);
    if (home !== sphere) sphere.delete();
    this.add(home, "home");
    this.ring();
    this.scaleBar();
    this.title();
    this.brailleFloor = this.printTop + dims.print_braille_gap;
    const key = this.spec.key || [];
    this.data = [28, Math.max(34, this.brailleFloor + 1), 110, 93];
    if (key.length) throw new Error("the browser builder does not draw a legend key");
  }

  dovetail(kind, y) {
    const { dims } = this;
    const depth = dims.dovetail_depth;
    const base = dims.dovetail_base / 2;
    const tip = dims.dovetail_tip / 2;
    const c = kind === "slot" ? dims.dovetail_clearance : 0;
    if (kind === "tongue") {
      const x0 = dims.plate_w - 0.25;
      const x1 = dims.plate_w + depth;
      return [[x0, y - base], [x1, y - tip], [x1, y + tip], [x0, y + base]];
    }
    return [
      [-0.6, y - (base + c)],
      [depth, y - (tip + c)],
      [depth, y + (tip + c)],
      [-0.6, y + (base + c)],
    ];
  }

  ring() {
    const { dims, h, CrossSection } = this;
    const [x, y, s] = dims.window;
    this.plan.push(["rect", [x, y, x + s, y + s], "window"]);
    const wall = dims.window_wall;
    const outer = ccw(CrossSection, [[x, y], [x + s, y], [x + s, y + s], [x, y + s]]);
    const inner = ccw(CrossSection, [
      [x + wall, y + wall],
      [x + s - wall, y + wall],
      [x + s - wall, y + s - wall],
      [x + wall, y + s - wall],
    ]);
    const ring2d = outer.subtract(inner);
    outer.delete();
    inner.delete();
    const ring = extrude(this.wasm, ring2d, 1.25, h - 0.12);
    ring2d.delete();
    this.add(ring, "window");
  }

  scaleBar() {
    const { dims, h, Manifold } = this;
    const [x, y, length, thick] = dims.scale_bar;
    const z = h - 0.1;
    this.add(box(Manifold, x, y - thick / 2, z, length, thick, 1.35), "scale");
    this.add(box(Manifold, x, y - 3.2, z, 1.7, 6.4, 1.35), "scale");
    this.add(box(Manifold, x + length - 1.7, y - 3.2, z, 1.7, 6.4, 1.35), "scale");
    this.print("20", dims.scale_caption_xy[0], dims.scale_caption_xy[1], 7, 16);
  }

  title() {
    const { dims, h } = this;
    const text = this.spec.title_print;
    const cap = fitCap(this.CrossSection, this.glyphs, text, dims.title_cap, dims.title_max_width);
    const raised = raisedText(this.wasm, this.glyphs, text, cap, 1.15);
    const x = dims.title_print_x;
    const r = dims.dot_diameter / 2;
    const brailleTop = this.dot1Y + r;
    const baseline = brailleTop + dims.print_braille_gap;
    const moved = raised.man.translate([x, baseline, h - 0.12]);
    raised.man.delete();
    this.add(moved, "text");
    this.printTop = baseline + raised.top;
    this.printBoxes.push([x - 0.4, baseline - 0.4, x + raised.width + 0.4, baseline + raised.top + 0.4]);
    this.plan.push(["rect", this.printBoxes[this.printBoxes.length - 1], "text"]);
    this.metaCap = cap;
    this.braille(this.spec.title_braille, "word", false, dims.title_braille_x, this.dot1Y, "title", true);
  }

  print(text, x, baseline, capTarget, maxWidth) {
    const cap = fitCap(this.CrossSection, this.glyphs, text, capTarget, maxWidth);
    const raised = raisedText(this.wasm, this.glyphs, text, cap, 1.05);
    const moved = raised.man.translate([x, baseline, this.h - 0.1]);
    raised.man.delete();
    this.add(moved, "text");
    const bounds = [x - 0.3, baseline - 0.3, x + raised.width + 0.3, baseline + raised.top + 0.3];
    this.printBoxes.push(bounds);
    this.plan.push(["rect", bounds, "text"]);
    return bounds;
  }

  code() {
    return this.spec.braille_code || "ueb";
  }

  mapper() {
    const s = this.spec;
    return new Mapper(s.xmin, s.xmax, s.ymin, s.ymax, this.data, Boolean(s.isotropic));
  }

  placeNemethLabel() {
    // Same rule as Plate.place_nemeth_label: only on an explicit Nemeth build.
    const label = this.spec.nemeth_label;
    if (this.code() !== "nemeth" || !label) return;
    const [x0, , x1, y1] = this.data;
    this.tryBraille(
      label, "expression", false,
      [(x0 + x1) / 2, Math.min(y1 - 1, 90)],
      [[0, 1], [0, -1], [1, 0], [-1, 0], [1, 1], [-1, 1]],
      "nemeth-label",
    );
  }

  cells(text, mode, numeric) {
    return cellsFor(this.letters, text, mode, numeric, this.code(), this.dims.nemeth || null);
  }

  braille(text, mode, numeric, x, dot1Y, name, force = false) {
    const cells = this.cells(text, mode, numeric);
    const dots = layoutCells(this.dims, cells, x, dot1Y);
    const bounds = inkBounds(this.dims, dots);
    if (!bounds) return false;
    if (!force) {
      if (bounds[1] < this.brailleFloor || !this.labelOk(bounds)) {
        this.dropped.push(name);
        return false;
      }
    }
    this.commitDots(dots, bounds, name);
    return true;
  }

  commitDots(dots, bounds, name) {
    const { dims, h, Manifold } = this;
    const rBase = dims.dot_diameter / 2;
    const height = dims.dot_height;
    const radius = (rBase * rBase + height * height) / (2 * height);
    const zc = h + height - radius;
    for (const dot of dots) {
      const sphere = Manifold.sphere(radius, 16);
      const moved = sphere.translate([dot.x, dot.y, zc]);
      if (moved !== sphere) sphere.delete();
      this.add(moved, "braille");
      this.plan.push(["dot", dot.x, dot.y, rBase]);
      this.dots.push({
        x: dot.x, y: dot.y, cell: dot.cell, dot: dot.dot,
        z: h, h: height, d: dims.dot_diameter,
      });
    }
    this.labelBoxes.push(bounds);
    this.placed.push(name);
  }

  block(points, pad) {
    this.obstacles.push(points);
    this.pads.push(pad);
  }

  labelOk(bounds) {
    const [x0, y0, x1, y1] = bounds;
    if (x0 < 3 || y0 < 3 || x1 > 117 || y1 > 97.5) return false;
    for (const [px0, py0, px1, py1] of this.printBoxes) {
      if (!(x1 < px0 - 9.5 || x0 > px1 + 9.5 || y1 < py0 - 9.5 || y0 > py1 + 9.5)) return false;
    }
    for (const other of this.labelBoxes) {
      if (!(x1 < other[0] - 2.2 || x0 > other[2] + 2.2 || y1 < other[1] - 2.2 || y0 > other[3] + 2.2)) return false;
    }
    for (let i = 0; i < this.obstacles.length; i++) {
      if (boxHitsPolylines(bounds, [this.obstacles[i]], this.pads[i])) return false;
    }
    return true;
  }

  tryBraille(text, mode, numeric, anchor, prefs, name) {
    const cells = this.cells(text, mode, numeric);
    if (!cells.length) return false;
    const width = cellWidth(this.dims, cells.length);
    const height = 2 * this.dims.dot_spacing + this.dims.dot_diameter;
    const r = this.dims.dot_diameter / 2;
    for (const dist of [9, 12, 15, 18]) {
      for (const [ux, uy] of prefs) {
        const cx = anchor[0] + ux * dist;
        const cy = anchor[1] + uy * dist;
        const originX = cx - width / 2;
        const dot1 = cy + height / 2 - r;
        const dots = layoutCells(this.dims, cells, originX, dot1);
        const bounds = inkBounds(this.dims, dots);
        if (bounds && bounds[1] >= this.brailleFloor && this.labelOk(bounds)) {
          this.commitDots(dots, bounds, name);
          return true;
        }
      }
    }
    this.dropped.push(name);
    return false;
  }

  drawTexture(points, texture, register = true) {
    const { dims, h, Manifold } = this;
    if (points.length < 2) return;
    const zEmbed = h - 0.2;
    let pad;
    if (texture === "cord") {
      const radius = dims.cord_radius;
      const path = resample(points, 1.35);
      const z = h + radius - 0.45;
      const solid = tube(Manifold, path.map((p) => [p[0], p[1], z]), radius, 10);
      this.add(solid, "cord");
      pad = radius + 2.4;
    } else if (texture === "beads") {
      const radius = dims.bead_radius;
      const z = h + radius - 0.3;
      const parts = [];
      for (const [p] of walk(points, dims.bead_spacing, dims.bead_spacing / 2)) {
        const sphere = Manifold.sphere(radius, 14);
        const moved = sphere.translate([p[0], p[1], z]);
        if (moved !== sphere) sphere.delete();
        parts.push(moved);
        this.plan.push(["dot", p[0], p[1], radius]);
      }
      if (parts.length) this.add(unite(Manifold, parts), "beads");
      pad = radius + 2.4;
    } else if (texture === "hatch") {
      const parts = [];
      for (const [p, direction] of walk(points, dims.hatch_spacing, dims.hatch_spacing / 2)) {
        const normal = [-direction[1], direction[0]];
        const half = dims.hatch_length / 2;
        const a = [p[0] - normal[0] * half, p[1] - normal[1] * half];
        const b = [p[0] + normal[0] * half, p[1] + normal[1] * half];
        parts.push(ribbon(this.wasm, [a, b], dims.hatch_width, 2.05, zEmbed));
      }
      if (!parts.length) return;
      this.add(unite(Manifold, parts), "hatch");
      pad = dims.hatch_length / 2 + 1.6;
    } else if (texture === "axis") {
      this.add(ribbon(this.wasm, points, dims.axis_width, dims.axis_height, zEmbed), "axis");
      pad = dims.axis_width / 2 + 2.2;
    } else if (texture === "grid") {
      // Lower and thinner than an axis, so a polar grid is not the curve.
      this.add(ribbon(this.wasm, points, 1.15, 0.65, zEmbed), "grid");
      pad = 1.6;
    } else if (texture === "point") {
      const mid = points[Math.floor(points.length / 2)];
      this.add(cone(Manifold, mid[0], mid[1], h - 0.15, 2.1, 4.0), "point");
      this.plan.push(["dot", mid[0], mid[1], 2.1]);
      pad = 4.4;
    } else if (texture === "stipple") {
      const parts = [];
      const radius = 0.95;
      const z = h + 0.15;
      for (const [p] of walk(points, 4.2, 2.1)) {
        parts.push(sphereAt(Manifold, radius, 12, [p[0], p[1], z]));
        this.plan.push(["dot", p[0], p[1], radius]);
      }
      if (!parts.length) return;
      this.add(unite(Manifold, parts), "stipple");
      pad = radius + 2.2;
    } else {
      throw new Error(texture);
    }
    if (register) {
      this.block(points, pad);
      this.plan.push(["line", points.map((p) => [p[0], p[1]]), texture]);
    }
  }

  addAxes(mapper) {
    const xAt = mapper.axisXY();
    const yAt = mapper.axisYX();
    const [x0, y0, x1, y1] = this.data;
    this.drawTexture([[x0, xAt], [x1 - 8, xAt]], "axis");
    this.drawTexture([[yAt, y0], [yAt, y1 - 8]], "axis");
    this.arrow([x1 - 8, xAt], [1, 0]);
    this.arrow([yAt, y1 - 8], [0, 1]);
    this.tryBraille("x", "letter", false, [x1 - 4, xAt], [[0, -1], [0, 1], [1, 0]], "axis-x");
    this.tryBraille("y", "letter", false, [yAt, y1 - 4], [[-1, 0], [1, 0], [0, 1]], "axis-y");
    // Same as Plate.add_axes: addTicks tries the y once more, lower, after the ticks.
    this.axisYRetry = [yAt, Math.min(y1 - 5.5, 94.0)];
    return [xAt, yAt];
  }

  arrow(base, direction) {
    const d = direction;
    const n = [-d[1], d[0]];
    const tip = [base[0] + d[0] * 7.2, base[1] + d[1] * 7.2];
    const left = [base[0] + n[0] * 2.6, base[1] + n[1] * 2.6];
    const right = [base[0] - n[0] * 2.6, base[1] - n[1] * 2.6];
    const cs = ccw(this.CrossSection, [tip, left, right]);
    const man = extrude(this.wasm, cs, 1.7, this.h - 0.15);
    cs.delete();
    this.add(man, "arrow");
    this.block([base, tip], 3);
    this.plan.push(["line", [base, tip], "arrow"]);
  }

  addTicks(mapper, xAt, yAt) {
    const numeric = Boolean(this.spec.numeric_indicator);
    const origin = mapper.inside(0, 0);
    for (const tick of this.spec.xticks || []) this.oneTick(mapper, tick, "x", xAt, yAt, numeric, origin);
    for (const tick of this.spec.yticks || []) this.oneTick(mapper, tick, "y", xAt, yAt, numeric, origin);
    this.retryAxisY();
  }

  retryAxisY() {
    // Never takes a tick number's place; if it still does not fit it stays where it was in dropped.
    const anchor = this.axisYRetry;
    const index = this.dropped.indexOf("axis-y");
    if (!anchor || index < 0) return;
    this.dropped.splice(index, 1);
    if (!this.tryBraille("y", "letter", false, anchor, [[-1, 0], [1, 0]], "axis-y")) {
      this.dropped.pop();
      this.dropped.splice(index, 0, "axis-y");
    }
  }

  oneTick(mapper, tick, axis, xAt, yAt, numeric, origin) {
    // Same rules as Plate._one_tick, including the edge-of-window handling.
    const labelled = tick !== null && typeof tick === "object";
    let value, text, mode;
    if (labelled) {
      value = Number(tick.value);
      text = String(tick.text);
      mode = tick.mode || "number";
    } else {
      value = Number(tick);
      text = String(value);
      mode = "number";
    }
    if (origin && Math.abs(value) < 1e-8) return;
    let px, py, a, b, prefs, lo, hi, at;
    if (axis === "x") {
      px = mapper.xy(value, mapper.ymin <= 0 && 0 <= mapper.ymax ? 0 : mapper.ymin)[0];
      py = xAt;
      [lo, hi, at] = [this.data[0], this.data[2], px];
      a = [px, py - this.dims.tick_each_side];
      b = [px, py + this.dims.tick_each_side];
      prefs = [[0, -1], [0, 1]];
    } else {
      py = mapper.xy(mapper.xmin <= 0 && 0 <= mapper.xmax ? 0 : mapper.xmin, value)[1];
      px = yAt;
      [lo, hi, at] = [this.data[1], this.data[3], py];
      a = [px - this.dims.tick_each_side, py];
      b = [px + this.dims.tick_each_side, py];
      prefs = [[-1, 0], [1, 0]];
    }
    if (!(lo - 1 <= at && at <= hi + 1)) return;
    if (!(lo + 1 < at && at < hi - 1)) {
      // On the edge of the window: no tick bar. A written-out end label is
      // tried at that end, stepping inward. A plain number is listed as dropped.
      if (!labelled) prefs = [];
      const inward = at < (lo + hi) / 2 ? 1 : -1;
      if (prefs.length && axis === "x") prefs = prefs.concat([[inward, -1], [inward, 1]]);
      else if (prefs.length) prefs = prefs.concat([[-1, inward], [1, inward]]);
    } else {
      this.drawTexture([a, b], "axis", true);
    }
    const useNumeric = numeric && mode === "number";
    this.tryBraille(text, mode, useNumeric, [px, py], prefs, `${axis}:${text}`);
  }

  addOrigin(mapper) {
    if (!mapper.inside(0, 0)) return;
    const [px, py] = mapper.xy(0, 0);
    const radius = 2.55;
    const sphere = this.Manifold.sphere(radius, 24);
    const moved = sphere.translate([px, py, this.h + 0.55]);
    if (moved !== sphere) sphere.delete();
    this.add(moved, "origin");
    this.block([[px, py]], radius + 2.6);
    this.plan.push(["dot", px, py, radius]);
  }

  finish() {
    // Same union order as Plate.finish in Python.
    const order = ["base", "home", "window", "scale", "text", "braille", "grid", "axis", "arrow", "stipple", "rect", "hatch", "beads", "bar", "cord", "origin", "point", "surface", "post", "pin"];
    const parts = [];
    for (const role of order) {
      const mans = this.buckets[role];
      if (mans && mans.length) {
        parts.push(unite(this.Manifold, mans));
        this.buckets[role] = [];
      }
    }
    for (const [role, mans] of Object.entries(this.buckets)) {
      if (order.includes(role)) continue;
      if (mans && mans.length) parts.push(unite(this.Manifold, mans));
    }
    return unite(this.Manifold, parts);
  }
}

export function finishPlate(plate, mapper, extra = {}) {
  const spec = plate.spec;
  const solid = plate.finish();
  const status = String(solid.status());
  if (solid.isEmpty() || !status.endsWith("NoError")) {
    throw new Error(`plate failed: status=${status}`);
  }
  const bb = solid.boundingBox();
  const bbox = [bb.min[0], bb.min[1], bb.min[2], bb.max[0], bb.max[1], bb.max[2]];
  const volume = solid.volume();
  const mesh = solid.getMesh();
  const stl = meshToStl(mesh, spec.id || "plate");
  const metrics = {
    volume,
    bbox,
    vertices: mesh.numVert,
    triangles: mesh.numTri,
    status,
    placed: plate.placed,
    dropped: plate.dropped,
    cap: plate.metaCap,
    data: plate.data,
    mm_per_x: mapper ? mapper.sx : null,
    mm_per_y: mapper ? mapper.sy : null,
    dots: plate.dots,
    plan: plate.plan,
    ...extra,
  };
  solid.delete();
  return { stl, metrics };
}

export function buildGraph(wasm, specFile, glyphs, spec) {
  const plate = new Plate(wasm, specFile, glyphs, spec);
  const mapper = plate.mapper();
  const rect = plate.data.slice();
  const seriesList = spec.series || [];
  if (!seriesList.length) throw new Error("the plate needs a series");
  for (const series of seriesList) {
    const fn = compile(series.expr);
    const xs = linspace(spec.xmin, spec.xmax, 400);
    const ys = xs.map((x) => fn(x));
    let drew = false;
    for (const [rx, ry] of runs(xs, ys)) {
      const mapped = rx.map((x, i) => mapper.xy(x, ry[i]));
      for (const run of clipPolyline(mapped, rect)) {
        plate.drawTexture(run, series.texture);
        drew = true;
      }
    }
    if (!drew) throw new Error(`${spec.id || "plate"} series ${series.name || ""} is outside the window`);
  }
  const [xAt, yAt] = plate.addAxes(mapper);
  if (spec.origin !== false) plate.addOrigin(mapper);
  plate.addTicks(mapper, xAt, yAt);
  plate.placeNemethLabel();
  return finishPlate(plate, mapper);
}
