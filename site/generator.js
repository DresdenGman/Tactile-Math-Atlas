import { cellsFor } from "./js/braille.js";
import { nemethExpression } from "./js/nemeth.js";
import { compile, linspace } from "./js/expr.js";
import { tokenize } from "./js/text.js";
import { chooseTicks, usesNumericIndicator } from "./js/ticks.js";

const specFile = await fetch("spec.json").then((r) => r.json());
const glyphs = await fetch("glyphs.json").then((r) => r.json());
// The AP plates come from the catalog dump that tactile-math generate writes.
const AP_KINDS = ["area", "riemann", "polar", "parametric", "scatter", "histogram"];
const STATS_KINDS = ["scatter", "histogram"];
const catalog = await fetch("../config/models.json").then((r) => r.json());
const apPlates = new Map(catalog.filter((m) => AP_KINDS.includes(m.kind)).map((m) => [m.id, m]));

const form = document.querySelector("#form");
const message = document.querySelector("#message");
const summary = document.querySelector("#summary");
const canvas = document.querySelector("#preview");
const ctx = canvas.getContext("2d");
const downloadBtn = document.querySelector("#download");
const listenLink = document.querySelector("#listen-link");
const mathCells = document.querySelector("#mathcells");
const libraryStatus = document.querySelector("#library");
const plateSelect = document.querySelector("#plate");
const customFields = document.querySelector("#custom-fields");

for (const [label, kinds] of [["AP Calculus", AP_KINDS.filter((k) => !STATS_KINDS.includes(k))], ["AP Statistics", STATS_KINDS]]) {
  const group = document.createElement("optgroup");
  group.label = label;
  for (const plate of apPlates.values()) {
    if (!kinds.includes(plate.kind)) continue;
    const option = document.createElement("option");
    option.value = plate.id;
    const name = plate.title_print.charAt(0) + plate.title_print.slice(1).toLowerCase();
    option.textContent = `${name}: ${plate.formula}`;
    group.append(option);
  }
  plateSelect.append(group);
}

const worker = new Worker(new URL("./js/plate-worker.js", import.meta.url), { type: "module" });
let requestId = 0;
const pending = new Map();
// The last AP build, so Download does not join the solid a second time.
let lastBuild = null;

worker.addEventListener("message", (event) => {
  if (event.data.ready === true) {
    libraryStatus.textContent = "The geometry library is loaded in this browser. No network call is required to build a plate.";
    return;
  }
  if (event.data.ready === false) {
    libraryStatus.textContent = `The geometry library did not load. ${event.data.error}`;
    return;
  }
  const job = pending.get(event.data.id);
  if (!job) return;
  pending.delete(event.data.id);
  job(event.data);
});

const params = new URLSearchParams(location.search);
if (params.has("plate") && apPlates.has(params.get("plate"))) plateSelect.value = params.get("plate");
const field = (id, key, fallback) => {
  const node = document.querySelector(id);
  if (params.has(key)) node.value = params.get(key);
  else if (fallback !== undefined && !node.value) node.value = fallback;
};
field("#expr", "expr");
field("#title", "title");
field("#braille", "braille");
field("#xmin", "xmin");
field("#xmax", "xmax");
field("#ymin", "ymin");
field("#ymax", "ymax");
if (params.has("texture")) document.querySelector("#texture").value = params.get("texture");
if (params.get("code") === "nemeth") document.querySelector("#code").value = "nemeth";
if (params.get("stretch") === "1") document.querySelector("#isotropic").checked = false;

function numberValue(id) {
  const value = Number(document.querySelector(id).value);
  if (!Number.isFinite(value)) throw new Error("Each bound needs a finite number.");
  return value;
}

function selectedAp() {
  return plateSelect.value === "custom" ? null : apPlates.get(plateSelect.value);
}

function syncFields() {
  // A disabled fieldset takes its controls out of the tab order and tells a
  // screen reader they do not apply to the chosen plate.
  customFields.disabled = Boolean(selectedAp());
}

function readRequest() {
  const ap = selectedAp();
  if (ap) return { ...ap, braille_code: document.querySelector("#code").value };
  const expr = document.querySelector("#expr").value.trim();
  const title = document.querySelector("#title").value;
  const braille = document.querySelector("#braille").value;
  const xmin = numberValue("#xmin");
  const xmax = numberValue("#xmax");
  const ymin = numberValue("#ymin");
  const ymax = numberValue("#ymax");
  const texture = document.querySelector("#texture").value;
  const isotropic = document.querySelector("#isotropic").checked;
  const brailleCode = document.querySelector("#code").value;
  if (!(xmin < xmax) || !(ymin < ymax)) throw new Error("The minimum must be less than the maximum.");
  compile(expr);
  if (!title.trim()) throw new Error("The large-print title is empty.");
  for (const token of tokenize(title, glyphs.ligatures)) {
    if (!glyphs.glyphs[token]) throw new Error(`The large-print title cannot include ${JSON.stringify(token)}. Use letters, digits, spaces, and hyphens.`);
  }
  cellsFor(specFile.letters, braille, "word", false);
  const xticks = chooseTicks(xmin, xmax);
  const yticks = chooseTicks(ymin, ymax);
  return {
    id: slug(braille || title),
    kind: "graph",
    title_print: title,
    title_braille: braille,
    xmin, xmax, ymin, ymax,
    isotropic,
    numeric_indicator: usesNumericIndicator(xmin, xmax, ymin, ymax),
    braille_code: brailleCode,
    origin: true,
    xticks, yticks,
    key: [],
    points: [],
    series: [{ expr, texture, name: "custom" }],
  };
}

function slug(text) {
  const clean = text.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  return clean || "plate";
}

function describe(request) {
  if (request.kind !== "graph") {
    const code = request.braille_code === "nemeth"
      ? "Nemeth is chosen, so the tick numbers and the math label use the experimental encoder. This is not a certified transcription, and the gallery file is UEB."
      : "Braille is UEB Grade 1, the same as the gallery file.";
    return `${request.summary} ${code} The parameters are the catalog entry the Python generator builds.`;
  }
  const sign = request.braille_code === "nemeth"
    ? "Tick numbers use experimental Nemeth: a numeric indicator, and a minus sign before that indicator. This is not a certified transcription."
    : request.numeric_indicator
    ? "The braille numbers include the number sign, because the window stays in one quadrant."
    : "The braille numbers omit the number sign, because the window uses more than one quadrant.";
  const xt = request.xticks.filter((v) => v !== 0).join(", ") || "none";
  const yt = request.yticks.filter((v) => v !== 0).join(", ") || "none";
  return `Whole-number x ticks that will be labeled, besides the origin: ${xt}. Y ticks: ${yt}. A tick at 0 is the origin dome, not a number. ${sign}`;
}

function showMathLabel() {
  const code = document.querySelector("#code").value;
  const ap = selectedAp();
  if (ap) {
    if (!ap.nemeth_label) {
      mathCells.textContent = "This plate has no math label in either braille code.";
    } else if (code !== "nemeth") {
      mathCells.textContent = `In UEB this plate has no math label. With Nemeth chosen, it also embosses the experimental label ${ap.nemeth_label}.`;
    } else {
      const cells = nemethExpression(specFile.letters, specFile.nemeth, ap.nemeth_label);
      const dots = cells.map((cell) => (cell.length ? cell.join("") : "space")).join(" ");
      mathCells.textContent = `Experimental Nemeth cells for ${ap.nemeth_label}, embossed on this plate if they fit: ${dots}. A certified transcriber has not reviewed this.`;
    }
    return;
  }
  const text = document.querySelector("#mathlabel").value.trim();
  if (!text) {
    mathCells.textContent = "";
    return;
  }
  if (code !== "nemeth") {
    mathCells.textContent = "UEB on this page encodes words and whole-number ticks. It does not encode y = x^2. Switch the braille code to Nemeth to see that experimental cell sequence. The sequence is a readout, not braille on the downloaded plate.";
    return;
  }
  try {
    const cells = nemethExpression(specFile.letters, specFile.nemeth, text);
    const dots = cells.map((cell) => (cell.length ? cell.join("") : "space")).join(" ");
    mathCells.textContent = `Experimental Nemeth cells for ${text}: ${dots}. A certified transcriber has not reviewed this. The downloaded plate uses Nemeth for its tick numbers only.`;
  } catch (error) {
    mathCells.textContent = `That math label is outside the experimental Nemeth subset. ${error.message}`;
  }
}

function listenHref(request) {
  // Only y = f(x) curves have a left-to-right tone. The integral and the
  // Riemann plates draw y = x^2 in their own window.
  if (request.kind === "area" || request.kind === "riemann") {
    const q = new URLSearchParams({
      expr: request.expr || "x^2",
      xmin: String(request.xmin),
      xmax: String(request.xmax),
      ymin: String(request.ymin),
      ymax: String(request.ymax),
    });
    return `listen.html?${q}`;
  }
  if (request.kind !== "graph") return null;
  const q = new URLSearchParams({
    expr: request.series[0].expr,
    xmin: String(request.xmin),
    xmax: String(request.xmax),
    ymin: String(request.ymin),
    ymax: String(request.ymax),
  });
  return `listen.html?${q}`;
}

function mapWindow(request, data) {
  const dx = request.xmax - request.xmin;
  const dy = request.ymax - request.ymin;
  const w = data.x1 - data.x0;
  const h = data.y1 - data.y0;
  if (request.isotropic) {
    const scale = Math.min(w / dx, h / dy);
    return {
      sx: scale,
      sy: scale,
      ox: data.x0 + (w - scale * dx) / 2,
      oy: data.y0 + (h - scale * dy) / 2,
    };
  }
  return { sx: w / dx, sy: h / dy, ox: data.x0, oy: data.y0 };
}

const S = 5.2;
const X = (x) => 36 + x * S;
const Y = (y) => canvas.height - 36 - y * S;

function drawPlan(request, plan) {
  drawOutline();
  for (const item of plan || []) {
    const [kind] = item;
    if (kind === "rect") {
      const [, [x0, y0, x1, y1], role] = item;
      if (role === "window") continue;
      ctx.lineWidth = 1;
      ctx.strokeStyle = role === "text" ? "#9aa0a8" : "#1a1e26";
      ctx.fillStyle = role === "bar" || role === "rect" ? "#c9cdd3" : "transparent";
      if (role === "bar" || role === "rect") ctx.fillRect(X(x0), Y(y1), (x1 - x0) * S, (y1 - y0) * S);
      ctx.strokeRect(X(x0), Y(y1), (x1 - x0) * S, (y1 - y0) * S);
    } else if (kind === "dot") {
      const [, x, y, r] = item;
      ctx.fillStyle = "#1a1e26";
      ctx.beginPath();
      ctx.arc(X(x), Y(y), Math.max(r * S, 1.5), 0, Math.PI * 2);
      ctx.fill();
    } else if (kind === "line") {
      const [, points, role] = item;
      ctx.strokeStyle = role === "cord" ? "#163f8c" : role === "grid" ? "#9aa0a8" : "#1a1e26";
      ctx.lineWidth = role === "cord" ? 2.4 : role === "grid" ? 1 : 1.5;
      ctx.beginPath();
      points.forEach(([x, y], i) => (i ? ctx.lineTo(X(x), Y(y)) : ctx.moveTo(X(x), Y(y))));
      ctx.stroke();
    }
  }
  canvas.setAttribute("aria-label", `Flat drawing of the ${request.title_print} plate, traced from the solid the page built. This is not a render of the STL.`);
}

function drawOutline() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#f7f4ee";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  const s = S;
  ctx.strokeStyle = "#1a1e26";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(X(0), Y(0));
  ctx.lineTo(X(120), Y(0));
  ctx.lineTo(X(120), Y(120 - specFile.clip));
  ctx.lineTo(X(120 - specFile.clip), Y(120));
  ctx.lineTo(X(0), Y(120));
  ctx.closePath();
  ctx.stroke();
  const [nx, , nw, nd] = specFile.notch;
  ctx.strokeRect(X(nx), Y(nd), nw * s, nd * s);
  ctx.fillStyle = "#1a1e26";
  ctx.beginPath();
  ctx.arc(X(specFile.home_xy[0]), Y(specFile.home_xy[1]), specFile.home_radius * s * 0.7, 0, Math.PI * 2);
  ctx.fill();
}

function draw(request) {
  const fn = compile(request.series[0].expr);
  const samples = linspace(request.xmin, request.xmax, 240).map((x) => [x, fn(x)]);
  drawOutline();
  const data = estimateData();
  const map = mapWindow(request, data);
  const xy = (x, y) => [map.ox + (x - request.xmin) * map.sx, map.oy + (y - request.ymin) * map.sy];
  ctx.strokeStyle = "#1a1e26";
  ctx.lineWidth = 1.5;
  const xOfYAxis = request.xmin <= 0 && 0 <= request.xmax ? 0 : request.xmin;
  const yOfXAxis = request.ymin <= 0 && 0 <= request.ymax ? 0 : request.ymin;
  const [verticalX] = xy(xOfYAxis, request.ymin);
  const [, horizontalY] = xy(request.xmin, yOfXAxis);
  ctx.beginPath();
  ctx.moveTo(X(data.x0), Y(horizontalY));
  ctx.lineTo(X(data.x1), Y(horizontalY));
  ctx.moveTo(X(verticalX), Y(data.y0));
  ctx.lineTo(X(verticalX), Y(data.y1));
  ctx.stroke();
  ctx.strokeStyle = "#163f8c";
  ctx.lineWidth = 2.4;
  ctx.beginPath();
  let moved = false;
  for (const [x, y] of samples) {
    if (!Number.isFinite(y)) { moved = false; continue; }
    const [px, py] = xy(x, y);
    if (px < data.x0 || px > data.x1 || py < data.y0 || py > data.y1) { moved = false; continue; }
    if (!moved) { ctx.moveTo(X(px), Y(py)); moved = true; }
    else ctx.lineTo(X(px), Y(py));
  }
  ctx.stroke();
  canvas.setAttribute("aria-label", `Flat drawing of a plate for y = ${request.series[0].expr}. This is not a render of the STL.`);
}

function estimateData() {
  // Same clearance the solid uses when the title keeps the default cap.
  const r = specFile.dot_diameter / 2;
  const dot1 = specFile.edge_margin + r + 2 * specFile.dot_spacing;
  const baseline = dot1 + r + specFile.print_braille_gap;
  const printTop = baseline + specFile.title_cap;
  const y0 = Math.max(34, printTop + specFile.print_braille_gap + 1);
  return { x0: 28, y0, x1: 110, y1: 93, ox: 28, oy: y0 };
}

function buildInWorker(request) {
  return new Promise((resolve) => {
    const id = ++requestId;
    pending.set(id, resolve);
    worker.postMessage({ id, spec: request });
  });
}

function sameRequest(a, b) {
  return a && b && JSON.stringify(a) === JSON.stringify(b);
}

function setListen(request) {
  const href = listenHref(request);
  listenLink.hidden = !href;
  if (href) listenLink.href = href;
}

async function buildAp(request) {
  message.textContent = "Building the plate so the drawing can be traced from the solid. That can take a few seconds.";
  downloadBtn.disabled = true;
  const data = await buildInWorker(request);
  if (!sameRequest(request, readRequest())) return;
  downloadBtn.disabled = false;
  if (!data.ok) {
    message.textContent = data.error;
    return;
  }
  lastBuild = { request, data };
  drawPlan(request, data.metrics.plan);
  message.textContent = "The drawing is traced from the built solid. Download saves that STL.";
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  syncFields();
  try {
    const request = readRequest();
    summary.textContent = describe(request);
    showMathLabel();
    setListen(request);
    if (request.kind !== "graph") {
      buildAp(request);
      return;
    }
    draw(request);
    message.textContent = "The drawing is updated. Download builds the watertight STL. That can take a few seconds.";
    downloadBtn.disabled = false;
    downloadBtn.dataset.ready = "1";
  } catch (error) {
    message.textContent = error.message;
    downloadBtn.disabled = true;
  }
});

plateSelect.addEventListener("change", () => form.requestSubmit());
document.querySelector("#code").addEventListener("change", () => {
  if (selectedAp()) form.requestSubmit();
});

function save(request, data) {
  const metrics = data.metrics;
  const blob = new Blob([data.stl], { type: "model/stl" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `${request.id}.stl`;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
  window.__lastPlate = {
    id: request.id,
    triangles: metrics.triangles,
    vertices: metrics.vertices,
    volume: metrics.volume,
    status: metrics.status,
    bytes: data.stl.byteLength,
    placed: metrics.placed,
    dropped: metrics.dropped,
  };
  const [x0, y0, z0, x1, y1, z1] = metrics.bbox.map((v) => v.toFixed(2));
  message.textContent = `Downloaded ${request.id}.stl. Status ${metrics.status}. Volume ${metrics.volume.toFixed(1)} cubic millimeters. Bounds x ${x0} to ${x1}, y ${y0} to ${y1}, z ${z0} to ${z1} millimeters. Labels placed: ${metrics.placed.join(", ") || "none"}. Dropped: ${metrics.dropped.join(", ") || "none"}.`;
}

downloadBtn.addEventListener("click", async () => {
  let request;
  try {
    request = readRequest();
  } catch (error) {
    message.textContent = error.message;
    return;
  }
  if (lastBuild && sameRequest(lastBuild.request, request)) {
    save(request, lastBuild.data);
    return;
  }
  downloadBtn.disabled = true;
  message.textContent = "Building the plate. The page may pause while the solid is joined.";
  const data = await buildInWorker(request);
  downloadBtn.disabled = false;
  if (!data.ok) {
    message.textContent = data.error;
    return;
  }
  save(request, data);
});

form.requestSubmit();
libraryStatus.textContent = "The geometry library is loading in this browser.";
