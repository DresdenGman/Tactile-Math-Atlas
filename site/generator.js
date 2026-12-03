import { cellsFor } from "./js/braille.js";
import { nemethExpression } from "./js/nemeth.js";
import { compile, linspace } from "./js/expr.js";
import { tokenize } from "./js/text.js";
import { chooseTicks, usesNumericIndicator } from "./js/ticks.js";

const specFile = await fetch("spec.json").then((r) => r.json());
const glyphs = await fetch("glyphs.json").then((r) => r.json());

const form = document.querySelector("#form");
const message = document.querySelector("#message");
const summary = document.querySelector("#summary");
const canvas = document.querySelector("#preview");
const ctx = canvas.getContext("2d");
const downloadBtn = document.querySelector("#download");
const listenLink = document.querySelector("#listen-link");
const mathCells = document.querySelector("#mathcells");
const libraryStatus = document.querySelector("#library");

const worker = new Worker(new URL("./js/plate-worker.js", import.meta.url), { type: "module" });
let requestId = 0;
const pending = new Map();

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

function readRequest() {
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
  const text = document.querySelector("#mathlabel").value.trim();
  const code = document.querySelector("#code").value;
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

function draw(request) {
  const fn = compile(request.series[0].expr);
  const samples = linspace(request.xmin, request.xmax, 240).map((x) => [x, fn(x)]);
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#f7f4ee";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  const s = 5.2;
  const X = (x) => 36 + x * s;
  const Y = (y) => canvas.height - 36 - y * s;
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

form.addEventListener("submit", (event) => {
  event.preventDefault();
  try {
    const request = readRequest();
    draw(request);
    summary.textContent = describe(request);
    showMathLabel();
    listenLink.href = listenHref(request);
    message.textContent = "The drawing is updated. Download builds the watertight STL. That can take a few seconds.";
    downloadBtn.disabled = false;
    downloadBtn.dataset.ready = "1";
  } catch (error) {
    message.textContent = error.message;
    downloadBtn.disabled = true;
  }
});

downloadBtn.addEventListener("click", () => {
  let request;
  try {
    request = readRequest();
  } catch (error) {
    message.textContent = error.message;
    return;
  }
  downloadBtn.disabled = true;
  message.textContent = "Building the plate. The page may pause while the solid is joined.";
  const id = ++requestId;
  pending.set(id, (data) => {
    downloadBtn.disabled = false;
    if (!data.ok) {
      message.textContent = data.error;
      return;
    }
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
      triangles: metrics.triangles,
      vertices: metrics.vertices,
      volume: metrics.volume,
      status: metrics.status,
      bytes: data.stl.byteLength,
    };
    const [x0, y0, z0, x1, y1, z1] = metrics.bbox.map((v) => v.toFixed(2));
    message.textContent = `Downloaded ${request.id}.stl. Status ${metrics.status}. Volume ${metrics.volume.toFixed(1)} cubic millimeters. Bounds x ${x0} to ${x1}, y ${y0} to ${y1}, z ${z0} to ${z1} millimeters. Labels placed: ${metrics.placed.join(", ") || "none"}. Dropped: ${metrics.dropped.join(", ") || "none"}.`;
  });
  worker.postMessage({ id, spec: request });
});

form.requestSubmit();
libraryStatus.textContent = "The geometry library is loading in this browser.";
