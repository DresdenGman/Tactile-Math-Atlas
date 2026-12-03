// Arithmetic only. This does not call eval, Function, or the DOM.
// Same surface as tactile_math.expr: x, pi, e, sin, cos, tan, exp, log, sqrt, abs.
// log is the natural log. ^ is power.

const FUNCS = {
  sin: Math.sin,
  cos: Math.cos,
  tan: Math.tan,
  exp: Math.exp,
  log: Math.log,
  sqrt: Math.sqrt,
  abs: Math.abs,
};

const TOKEN = /\*\*|[A-Za-z_]\w*|(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?|[+\-*/()]/g;

export function compile(source) {
  if (typeof source !== "string" || !source.trim()) throw new Error("empty expression");
  if (source.length > 240) throw new Error("expression is too long");
  const tokens = source.replaceAll("^", "**").match(TOKEN);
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
      node = { op, left: node, right: parseProd() };
    }
    return node;
  }
  function parseProd() {
    let node = parsePow();
    while (peek() === "*" || peek() === "/") {
      const op = tokens[i++];
      node = { op, left: node, right: parsePow() };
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
    if (t && /^[A-Za-z_]/.test(t)) {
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
    if (!t || !/^[\d.]/.test(t)) throw new Error(`unexpected ${t}`);
    i += 1;
    return { op: "num", value: Number(t) };
  }
  const tree = parseExpr();
  if (i !== tokens.length) throw new Error("could not read the whole expression");
  return (x) => {
    try {
      const value = evalNode(tree, x);
      return typeof value === "number" && Number.isFinite(value) ? value : NaN;
    } catch {
      return NaN;
    }
  };
}

function evalNode(node, x) {
  if (node.op === "num") return node.value;
  if (node.op === "name") {
    if (node.name === "x") return x;
    if (node.name === "pi") return Math.PI;
    return Math.E;
  }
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

export function linspace(a, b, n) {
  if (n <= 1) return [a];
  const out = new Array(n);
  for (let i = 0; i < n; i++) out[i] = a + ((b - a) * i) / (n - 1);
  return out;
}
