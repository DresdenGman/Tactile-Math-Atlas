const spec = await fetch("spec.json").then((r) => r.json());
const form = document.querySelector("#form");
const message = document.querySelector("#message");
const canvas = document.querySelector("#preview");
const ctx = canvas.getContext("2d");
let last = null;

const FUNCS = {
  sin: Math.sin,
  cos: Math.cos,
  tan: Math.tan,
  exp: Math.exp,
  log: Math.log,
  sqrt: Math.sqrt,
  abs: Math.abs,
};

function compile(source) {
  const tokens = source.replaceAll("^", "**").match(/\*\*|[A-Za-z_]\w*|\d*\.\d+|\d+|[+\-*/()]/g);
  if (!tokens) throw new Error("empty expression");
  let i = 0;
  const peek = () => tokens[i];
  const eat = (t) => {
    if (tokens[i] !== t) throw new Error(`expected ${t}`);
    i += 1;
  };
  function parseExpr() { return parseSum(); }
  function parseSum() {
    let node = parseProd();
    while (peek() === "+" || peek() === "-") {
      const op = tokens[i++];
      const right = parseProd();
      node = { op, left: node, right };
    }
    return node;
  }
  function parseProd() {
    let node = parsePow();
    while (peek() === "*" || peek() === "/") {
      const op = tokens[i++];
      const right = parsePow();
      node = { op, left: node, right };
    }
    return node;
  }
  function parsePow() {
    let node = parseUnary();
    if (peek() === "**") {
      i += 1;
      node = { op: "**", left: node, right: parsePow() };
    }
    return node;
  }
  function parseUnary() {
    if (peek() === "-") {
      i += 1;
      return { op: "neg", left: parseUnary() };
    }
    if (peek() === "+") {
      i += 1;
      return parseUnary();
    }
    return parsePrimary();
  }
  function parsePrimary() {
    const t = peek();
    if (t === "(") {
      eat("(");
      const node = parseExpr();
      eat(")");
      return node;
    }
    if (/^[A-Za-z_]/.test(t)) {
      i += 1;
      if (peek() === "(") {
        if (!FUNCS[t]) throw new Error(`unknown function ${t}`);
        eat("(");
        const arg = parseExpr();
        eat(")");
        return { op: "call", name: t, left: arg };
      }
      if (!["x", "pi", "e"].includes(t)) throw new Error(`unknown name ${t}`);
      return { op: "name", name: t };
    }
    if (!/^[\d.]/.test(t || "")) throw new Error(`unexpected ${t}`);
    i += 1;
    return { op: "num", value: Number(t) };
  }
  const tree = parseExpr();
  if (i !== tokens.length) throw new Error("could not read the whole expression");
  return (x) => evalNode(tree, x);
}

function evalNode(node, x) {
  if (node.op === "num") return node.value;
  if (node.op === "name") return node.name === "x" ? x : node.name === "pi" ? Math.PI : Math.E;
  if (node.op === "neg") return -evalNode(node.left, x);
  if (node.op === "call") return FUNCS[node.name](evalNode(node.left, x));
  const a = evalNode(node.left, x);
  const b = evalNode(node.right, x);
  if (node.op === "+") return a + b;
  if (node.op === "-") return a - b;
  if (node.op === "*") return a * b;
  if (node.op === "/") return a / b;
  if (node.op === "**") return a ** b;
  throw new Error("bad operator");
}

function sample(fn, xmin, xmax) {
  const pts = [];
  for (let i = 0; i <= 240; i++) {
    const x = xmin + (xmax - xmin) * (i / 240);
    let y;
    try { y = fn(x); } catch { y = NaN; }
    if (Number.isFinite(y)) pts.push([x, y]);
  }
  return pts;
}

const letters = spec.letters;
const DOT = { 1: [0, 0], 2: [0, -1], 3: [0, -2], 4: [1, 0], 5: [1, -1], 6: [1, -2] };

function brailleDots(word) {
  const dots = [];
  const text = word.toLowerCase();
  let cell = 0;
  for (const ch of text) {
    if (ch === " ") { cell += 1; continue; }
    const pattern = letters[ch];
    if (!pattern) throw new Error(`cannot braille ${ch}`);
    for (const n of pattern) {
      const [dx, dy] = DOT[n];
      dots.push([
        20 + cell * spec.cell_spacing + dx * spec.dot_spacing,
        10.6 + dy * spec.dot_spacing,
      ]);
    }
    cell += 1;
  }
  return dots;
}

function draw(mathPts, dots) {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#f7f4ee";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  const s = 5.2;
  const X = (x) => 30 + x * s;
  const Y = (y) => canvas.height - 30 - y * s;
  ctx.strokeStyle = "#1a1e26";
  ctx.strokeRect(X(0), Y(120), 120 * s, 120 * s);
  ctx.fillStyle = "#163f8c";
  ctx.beginPath();
  mathPts.forEach(([x, y], i) => {
    const px = X(x);
    const py = Y(y);
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  });
  ctx.stroke();
  ctx.fillStyle = "#1a1e26";
  for (const [x, y] of dots) {
    ctx.beginPath();
    ctx.arc(X(x), Y(y), 2.2, 0, Math.PI * 2);
    ctx.fill();
  }
}

function buildStl(platePts, dots) {
  const tris = [];
  const push = (a, b, c) => tris.push([a, b, c]);
  function box(x, y, z, sx, sy, sz) {
    const p = [
      [x, y, z], [x + sx, y, z], [x + sx, y + sy, z], [x, y + sy, z],
      [x, y, z + sz], [x + sx, y, z + sz], [x + sx, y + sy, z + sz], [x, y + sy, z + sz],
    ];
    const faces = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]];
    for (const f of faces) push(p[f[0]], p[f[1]], p[f[2]]);
  }
  box(0, 0, 0, 120, 120, spec.plate_h);
  const z0 = spec.plate_h - 0.2;
  const z1 = spec.plate_h + 2.2;
  for (let i = 0; i < platePts.length - 1; i++) {
    const [x0p, y0p] = platePts[i];
    const [x1p, y1p] = platePts[i + 1];
    let tx = x1p - x0p;
    let ty = y1p - y0p;
    const len = Math.hypot(tx, ty) || 1;
    tx /= len; ty /= len;
    const nx = -ty * 1.2;
    const ny = tx * 1.2;
    const a = [x0p + nx, y0p + ny, z0];
    const b = [x0p - nx, y0p - ny, z0];
    const c = [x1p - nx, y1p - ny, z0];
    const d = [x1p + nx, y1p + ny, z0];
    const a2 = [a[0], a[1], z1];
    const b2 = [b[0], b[1], z1];
    const c2 = [c[0], c[1], z1];
    const d2 = [d[0], d[1], z1];
    push(a, b, c); push(a, c, d);
    push(a2, d2, c2); push(a2, c2, b2);
    push(a, d, d2); push(a, d2, a2);
    push(b, b2, c2); push(b, c2, c);
  }
  for (const [x, y] of dots) {
    const r = spec.dot_diameter / 2;
    const z = spec.plate_h;
    const h = spec.dot_height;
    const top = [x, y, z + h];
    const b0 = [x - r, y - r, z];
    const b1 = [x + r, y - r, z];
    const b2 = [x + r, y + r, z];
    const b3 = [x - r, y + r, z];
    push(b0, b1, top); push(b1, b2, top); push(b2, b3, top); push(b3, b0, top);
    push(b0, b2, b1); push(b0, b3, b2);
  }
  const buffer = new ArrayBuffer(84 + tris.length * 50);
  const view = new DataView(buffer);
  const header = "tactile-math-atlas browser preview";
  for (let i = 0; i < 80; i++) view.setUint8(i, i < header.length ? header.charCodeAt(i) : 32);
  view.setUint32(80, tris.length, true);
  let offset = 84;
  for (const tri of tris) {
    const [a, b, c] = tri;
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
    const vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    let nx = uy * vz - uz * vy;
    let ny = uz * vx - ux * vz;
    let nz = ux * vy - uy * vx;
    const nlen = Math.hypot(nx, ny, nz) || 1;
    nx /= nlen; ny /= nlen; nz /= nlen;
    for (const n of [nx, ny, nz, ...a, ...b, ...c]) {
      view.setFloat32(offset, n, true);
      offset += 4;
    }
    view.setUint16(offset, 0, true);
    offset += 2;
  }
  return new Blob([buffer], { type: "model/stl" });
}

function current() {
  const expr = document.querySelector("#expr").value;
  const xmin = Number(document.querySelector("#xmin").value);
  const xmax = Number(document.querySelector("#xmax").value);
  const ymin = Number(document.querySelector("#ymin").value);
  const ymax = Number(document.querySelector("#ymax").value);
  const word = document.querySelector("#braille").value.trim();
  if (!(xmax > xmin) || !(ymax > ymin)) throw new Error("max must be greater than min");
  const fn = compile(expr);
  const samples = sample(fn, xmin, xmax).filter(([, y]) => y >= ymin - 1 && y <= ymax + 1);
  if (samples.length < 2) throw new Error("the function produced no points in this window");
  const x0 = 30, y0 = 42, x1 = 108, y1 = 100;
  const platePts = samples.map(([x, y]) => {
    const px = x0 + (x - xmin) / (xmax - xmin) * (x1 - x0);
    const py = y0 + (Math.min(ymax, Math.max(ymin, y)) - ymin) / (ymax - ymin) * (y1 - y0);
    return [px, py];
  });
  const dots = brailleDots(word || "plate");
  return { platePts, dots, expr };
}

function update() {
  try {
    last = current();
    draw(last.platePts, last.dots);
    message.textContent = "Preview updated. The download is a simplified plate, not the tested Python mesh.";
  } catch (error) {
    last = null;
    message.textContent = error.message;
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  update();
});
document.querySelector("#download").addEventListener("click", () => {
  if (!last) update();
  if (!last) return;
  const blob = buildStl(last.platePts, last.dots);
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "custom-plate.stl";
  a.click();
  URL.revokeObjectURL(url);
});

update();
