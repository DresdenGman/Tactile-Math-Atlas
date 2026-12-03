// Grade 1 Unified English Braille, uncontracted, plus an experimental Nemeth
// path. Dot numbers match tactile_math.braille. This is not a certified
// transcription. Letters and the Nemeth sign table are read from
// site/spec.json. The default code is UEB.

import { nemethExpression } from "./nemeth.js";

export const SIGNS = {
  capital: [6],
  grade1: [5, 6],
  numeric: [3, 4, 5, 6],
  hyphen: [3, 6],
};

const DIGIT = "jabcdefghi";

export function digitCell(letters, d) {
  if (!/^[0-9]$/.test(d)) throw new Error(`not a digit: ${d}`);
  return letters[DIGIT[Number(d)]];
}

export function cellsFor(letters, text, mode, numericIndicator = false, code = "ueb", nemeth = null) {
  if (code !== "ueb" && code !== "nemeth") throw new Error(`braille code must be ueb or nemeth, got ${code}`);
  if (code === "nemeth" && (mode === "number" || mode === "expression")) {
    if (!nemeth) throw new Error("spec.json is missing the nemeth table");
    return nemethExpression(letters, nemeth, text);
  }
  if (mode === "word") {
    const out = [];
    for (const ch of text) {
      if (ch === " ") out.push([]);
      else if (ch === "-") out.push(SIGNS.hyphen);
      else if (letters[ch.toLowerCase()]) out.push(letters[ch.toLowerCase()]);
      else throw new Error(`cannot encode ${JSON.stringify(ch)} in a grade-1 word`);
    }
    return out;
  }
  if (mode === "letter") {
    if (text.length !== 1 || !letters[text.toLowerCase()]) {
      throw new Error(`axis letter must be one a-z character, got ${JSON.stringify(text)}`);
    }
    return [SIGNS.capital, letters[text.toLowerCase()]];
  }
  if (mode === "number") {
    let raw = text.trim();
    const out = [];
    if (raw.startsWith("-")) {
      out.push(SIGNS.hyphen);
      raw = raw.slice(1);
    }
    if (!/^[0-9]+$/.test(raw)) throw new Error(`not an integer label: ${JSON.stringify(text)}`);
    if (numericIndicator) out.push(SIGNS.numeric);
    for (const d of raw) out.push(digitCell(letters, d));
    return out;
  }
  throw new Error(`unknown braille mode ${mode}`);
}

export function layoutCells(dims, cells, originX, dot1Y) {
  const sp = dims.dot_spacing;
  const pitch = dims.cell_spacing;
  const offset = {
    1: [0, 0],
    2: [0, -sp],
    3: [0, -2 * sp],
    4: [sp, 0],
    5: [sp, -sp],
    6: [sp, -2 * sp],
  };
  const dots = [];
  cells.forEach((cell, i) => {
    const x0 = originX + i * pitch;
    for (const n of cell) {
      const [dx, dy] = offset[n];
      dots.push({ x: x0 + dx, y: dot1Y + dy, cell: i, dot: n });
    }
  });
  return dots;
}

export function inkBounds(dims, dots) {
  if (!dots.length) return null;
  const r = dims.dot_diameter / 2;
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const d of dots) {
    x0 = Math.min(x0, d.x);
    y0 = Math.min(y0, d.y);
    x1 = Math.max(x1, d.x);
    y1 = Math.max(y1, d.y);
  }
  return [x0 - r, y0 - r, x1 + r, y1 + r];
}

export function cellWidth(dims, nCells) {
  if (nCells <= 0) return 0;
  return (nCells - 1) * dims.cell_spacing + dims.dot_spacing + dims.dot_diameter;
}
