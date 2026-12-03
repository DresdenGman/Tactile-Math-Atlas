import { compile, linspace } from "./js/expr.js";
import { analyzeCurve, createSonifier, crossings } from "./js/sonify.js";
import { chooseTicks } from "./js/ticks.js";

const form = document.querySelector("#form");
const message = document.querySelector("#message");
const summary = document.querySelector("#summary");
const trace = document.querySelector("#trace");
const plot = document.querySelector("#plot");
const readout = document.querySelector("#readout");
const live = document.querySelector("#live");
const plateLink = document.querySelector("#plate-link");
const playBtn = document.querySelector("#play");
const stopBtn = document.querySelector("#stop");

const params = new URLSearchParams(location.search);
for (const [id, key] of [["#expr", "expr"], ["#xmin", "xmin"], ["#xmax", "xmax"], ["#ymin", "ymin"], ["#ymax", "ymax"]]) {
  if (params.has(key)) document.querySelector(id).value = params.get(key);
}

let audio = null;
let model = null;
let x = 0;
let previous = null;
let sweepTimer = 0;
let lastLive = 0;

function numberValue(id) {
  const value = Number(document.querySelector(id).value);
  if (!Number.isFinite(value)) throw new Error("Each bound needs a finite number.");
  return value;
}

function yAt(xValue) {
  let best = 0;
  let bestDist = Infinity;
  for (let i = 0; i < model.xs.length; i++) {
    const dist = Math.abs(model.xs[i] - xValue);
    if (dist < bestDist) {
      bestDist = dist;
      best = model.ys[i];
    }
  }
  return best;
}

function buildModel() {
  const expr = document.querySelector("#expr").value.trim();
  const xmin = numberValue("#xmin");
  const xmax = numberValue("#xmax");
  const ymin = numberValue("#ymin");
  const ymax = numberValue("#ymax");
  if (!(xmin < xmax) || !(ymin < ymax)) throw new Error("The minimum must be less than the maximum.");
  const fn = compile(expr);
  const xs = linspace(xmin, xmax, 400);
  const ys = xs.map((xValue) => fn(xValue));
  const xticks = chooseTicks(xmin, xmax);
  const yticks = chooseTicks(ymin, ymax);
  const features = analyzeCurve(xs, ys, xticks, yticks);
  return { expr, xmin, xmax, ymin, ymax, xs, ys, xticks, yticks, features, fn };
}

function spoken(xValue, yValue) {
  const xText = Number.isFinite(xValue) ? xValue.toFixed(2) : "unavailable";
  if (!Number.isFinite(yValue)) return `x = ${xText}, no value`;
  let side = "on the x-axis";
  if (yValue < 0) side = "below the x-axis";
  else if (yValue > 0) side = "above the x-axis";
  let extra = "";
  if (yValue > model.ymax) extra = ", above the top of the axis";
  else if (yValue < model.ymin) extra = ", below the bottom of the axis";
  return `x = ${xText}, y = ${yValue.toFixed(2)}, ${side}${extra}`;
}

function paint() {
  const width = 640;
  const height = 420;
  plot.setAttribute("viewBox", `0 0 ${width} ${height}`);
  plot.replaceChildren();
  const ns = "http://www.w3.org/2000/svg";
  const el = (name, attrs) => {
    const node = document.createElementNS(ns, name);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    return node;
  };
  const pad = 36;
  const X = (v) => pad + ((v - model.xmin) / (model.xmax - model.xmin)) * (width - pad * 2);
  const Y = (v) => height - pad - ((v - model.ymin) / (model.ymax - model.ymin)) * (height - pad * 2);
  plot.append(el("rect", { x: 0, y: 0, width, height, fill: "#fffaf2" }));
  if (model.ymin < 0 && model.ymax > 0) {
    plot.append(el("rect", {
      x: pad, y: Y(0), width: width - pad * 2, height: Math.max(0, Y(model.ymin) - Y(0)),
      fill: "url(#hatch)",
    }));
  }
  const hatch = el("pattern", { id: "hatch", width: 8, height: 8, patternUnits: "userSpaceOnUse" });
  hatch.append(el("path", { d: "M0 8 L8 0", stroke: "#4e4a42", "stroke-width": 0.6 }));
  const defs = el("defs", {});
  defs.append(hatch);
  plot.prepend(defs);
  plot.append(el("line", { x1: pad, y1: Y(Math.min(Math.max(0, model.ymin), model.ymax)), x2: width - pad, y2: Y(Math.min(Math.max(0, model.ymin), model.ymax)), stroke: "#1a1e26", "stroke-width": 2 }));
  plot.append(el("line", { x1: X(Math.min(Math.max(0, model.xmin), model.xmax)), y1: pad, x2: X(Math.min(Math.max(0, model.xmin), model.xmax)), y2: height - pad, stroke: "#1a1e26", "stroke-width": 2 }));
  for (const tick of model.xticks) {
    if (tick === 0) continue;
    plot.append(el("line", { x1: X(tick), y1: Y(0) - 8, x2: X(tick), y2: Y(0) + 8, stroke: "#1a1e26", "stroke-width": 1.5 }));
  }
  let d = "";
  let open = false;
  model.xs.forEach((xValue, i) => {
    const yValue = model.ys[i];
    if (!Number.isFinite(yValue)) { open = false; return; }
    const cmd = open ? "L" : "M";
    d += `${cmd}${X(xValue).toFixed(2)} ${Y(yValue).toFixed(2)} `;
    open = true;
  });
  plot.append(el("path", { d, fill: "none", stroke: "#163f8c", "stroke-width": 3 }));
  const yValue = yAt(x);
  if (Number.isFinite(yValue)) {
    plot.append(el("line", { x1: X(x), y1: pad, x2: X(x), y2: height - pad, stroke: "#a84e28", "stroke-width": 2 }));
    const cy = Math.min(height - pad, Math.max(pad, Y(yValue)));
    plot.append(el("circle", { cx: X(x), cy, r: 8, fill: "#a84e28" }));
  }
}

function setX(next, { fromKey = false } = {}) {
  const clamped = Math.min(model.xmax, Math.max(model.xmin, next));
  const yValue = yAt(clamped);
  const text = spoken(clamped, yValue);
  readout.textContent = text;
  trace.setAttribute("aria-valuenow", clamped.toFixed(4));
  trace.setAttribute("aria-valuetext", text);
  const force = fromKey;
  if (force || performance.now() - lastLive > 400) {
    live.textContent = text;
    lastLive = performance.now();
  }
  if (audio) {
    if (previous !== null) {
      const { features } = model;
      if (crossings(features.ticks, previous, clamped)) audio.earcon("tick");
      if (crossings(features.zeros, previous, clamped)) audio.earcon("zero");
      if (crossings(features.maxima, previous, clamped)) audio.earcon("max");
      if (crossings(features.minima, previous, clamped)) audio.earcon("min");
    }
    audio.setPosition({ x: clamped, y: yValue, xmin: model.xmin, xmax: model.xmax, ymin: model.ymin, ymax: model.ymax });
  }
  previous = clamped;
  x = clamped;
  paint();
}

function apply(announce = true) {
  try {
    model = buildModel();
  } catch (error) {
    message.textContent = error.message;
    return;
  }
  message.textContent = "";
  summary.textContent = `The curve is y = ${model.expr}, from x = ${model.xmin} to ${model.xmax} and y = ${model.ymin} to ${model.ymax}. Dragging chooses x. The tone is the curve's y, not the height of your finger.`;
  trace.setAttribute("aria-valuemin", String(model.xmin));
  trace.setAttribute("aria-valuemax", String(model.xmax));
  const q = new URLSearchParams({
    expr: model.expr,
    xmin: String(model.xmin),
    xmax: String(model.xmax),
    ymin: String(model.ymin),
    ymax: String(model.ymax),
    title: "CURVE",
    braille: "curve",
  });
  plateLink.href = `generate.html?${q}`;
  previous = null;
  x = model.xmin;
  setX(model.xmin, { fromKey: announce });
  previous = model.xmin;
}

function ensureAudio() {
  if (!audio) audio = createSonifier();
  audio.unmute();
  audio.resume();
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  window.clearInterval(sweepTimer);
  apply(true);
});

trace.addEventListener("keydown", (event) => {
  if (!model) return;
  const span = model.xmax - model.xmin;
  const step = event.shiftKey ? span / 200 : span / 40;
  const page = span / 10;
  let next = null;
  if (event.key === "ArrowRight") next = x + step;
  else if (event.key === "ArrowLeft") next = x - step;
  else if (event.key === "ArrowUp" || event.key === "PageUp") next = x + page;
  else if (event.key === "ArrowDown" || event.key === "PageDown") next = x - page;
  else if (event.key === "Home") next = model.xmin;
  else if (event.key === "End") next = model.xmax;
  else return;
  event.preventDefault();
  ensureAudio();
  setX(next, { fromKey: true });
});

trace.addEventListener("pointerdown", (event) => {
  if (!model) return;
  trace.setPointerCapture(event.pointerId);
  ensureAudio();
  movePointer(event);
});
trace.addEventListener("pointermove", (event) => {
  if (!model || !trace.hasPointerCapture(event.pointerId)) return;
  movePointer(event);
});
trace.addEventListener("pointerup", () => {
  if (!model) return;
  setX(x, { fromKey: true });
});

function movePointer(event) {
  const rect = trace.getBoundingClientRect();
  const t = Math.min(1, Math.max(0, (event.clientX - rect.left) / rect.width));
  setX(model.xmin + t * (model.xmax - model.xmin));
}

playBtn.addEventListener("click", () => {
  if (!model) return;
  ensureAudio();
  window.clearInterval(sweepTimer);
  const steps = 80;
  let i = 0;
  setX(model.xmin, { fromKey: true });
  sweepTimer = window.setInterval(() => {
    i += 1;
    if (i > steps) {
      window.clearInterval(sweepTimer);
      return;
    }
    setX(model.xmin + (i / steps) * (model.xmax - model.xmin), { fromKey: true });
  }, 70);
});

stopBtn.addEventListener("click", () => {
  window.clearInterval(sweepTimer);
  if (audio) audio.stop();
  message.textContent = "Sound is stopped. Move the trace or press Play across to start it again.";
});

apply(false);
