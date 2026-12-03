// Experimental Nemeth for the same subset as tactile_math.nemeth.
// Not a certified transcription. Dot numbers come from site/spec.json,
// which the Python generator writes from Appendix D of the Nemeth Code 2022.
// See docs/DESIGN.md. Do not treat a cell sequence as correct unless a test
// names the BANA example it was copied from.

const INDICATOR = new Set(["start", "after_space", "after_minus"]);

function tokenize(letters, signs, text) {
  const raw = text.trim();
  const out = [];
  const funcs = new Set(signs.functions);
  let i = 0;
  while (i < raw.length) {
    const ch = raw[i];
    if (/\s/.test(ch)) {
      i += 1;
      continue;
    }
    if ("+-^=/()".includes(ch)) {
      const kind = { "+": "plus", "-": "minus", "^": "super", "=": "equals", "/": "slash", "(": "lparen", ")": "rparen" }[ch];
      out.push([kind, ch]);
      i += 1;
      continue;
    }
    if (/[0-9]/.test(ch) || (ch === "." && /[0-9]/.test(raw[i + 1] || ""))) {
      let j = i;
      if (raw[j] === ".") j += 1;
      while (/[0-9]/.test(raw[j] || "")) j += 1;
      if (raw[j] === "." && !/[0-9]/.test(raw[j + 1] || "")) {
        throw new Error(`trailing decimal in ${JSON.stringify(text)}`);
      }
      if (raw[j] === ".") {
        j += 1;
        while (/[0-9]/.test(raw[j] || "")) j += 1;
      }
      out.push(["number", raw.slice(i, j)]);
      i = j;
      continue;
    }
    if (/[A-Za-z]/.test(ch)) {
      let j = i + 1;
      while (/[A-Za-z]/.test(raw[j] || "")) j += 1;
      const word = raw.slice(i, j).toLowerCase();
      if (funcs.has(word)) out.push(["func", word]);
      else if (word.length === 1 && letters[word]) out.push(["letter", word]);
      else throw new Error(`no Nemeth rule is implemented for ${JSON.stringify(word)}`);
      i = j;
      continue;
    }
    throw new Error(`cannot encode ${JSON.stringify(ch)} in the experimental Nemeth subset`);
  }
  return out;
}

function cell(dots) {
  return dots.slice();
}

function emitNumber(signs, lexeme, context) {
  const cells = [];
  if (INDICATOR.has(context)) cells.push(cell(signs.numeric));
  if (lexeme.startsWith(".")) {
    cells.push(cell(signs.decimal));
    for (const digit of lexeme.slice(1)) cells.push(cell(signs.digits[digit]));
    return cells;
  }
  if (lexeme.includes(".")) {
    const [whole, frac] = lexeme.split(".");
    for (const digit of whole) cells.push(cell(signs.digits[digit]));
    cells.push(cell(signs.decimal));
    for (const digit of frac) cells.push(cell(signs.digits[digit]));
    return cells;
  }
  for (const digit of lexeme) cells.push(cell(signs.digits[digit]));
  return cells;
}

function letterCells(letters, name) {
  return [...name].map((ch) => letters[ch].slice());
}

function nextKind(tokens, index) {
  return index < tokens.length ? tokens[index][0] : "";
}

function parseCalled(letters, signs, tokens, index, cells) {
  if (index >= tokens.length || tokens[index][0] !== "func") throw new Error("expected a function name");
  cells = cells.concat(letterCells(letters, tokens[index][1]));
  index += 1;
  if (index >= tokens.length) throw new Error("a function name needs an argument in this subset");
  const [kind, lexeme] = tokens[index];
  if (kind === "letter") {
    cells.push([]);
    cells.push(...letterCells(letters, lexeme));
    return [cells, index + 1, "base"];
  }
  if (kind === "number") {
    cells.push([]);
    cells.push(...emitNumber(signs, lexeme, "after_space"));
    return [cells, index + 1, "base"];
  }
  if (kind === "lparen") throw new Error("parentheses after a function name are outside this subset; write 'sin x'");
  throw new Error("a function argument must be a letter or a number in this subset");
}

function fractionPart(letters, signs, token) {
  const [kind, lexeme] = token;
  if (kind === "number") {
    if (!/^[0-9]+$/.test(lexeme)) throw new Error("a decimal inside a fraction is outside this subset");
    return [...lexeme].map((digit) => cell(signs.digits[digit]));
  }
  if (kind === "letter") return letterCells(letters, lexeme);
  throw new Error("a simple fraction part must be a whole number or one letter");
}

function parseFraction(letters, signs, tokens, index) {
  const cells = [cell(signs.fraction_open)];
  cells.push(...fractionPart(letters, signs, tokens[index]));
  if (tokens[index + 1][0] !== "slash") throw new Error("expected a fraction line");
  cells.push(cell(signs.fraction_line));
  cells.push(...fractionPart(letters, signs, tokens[index + 2]));
  cells.push(cell(signs.fraction_close));
  return [cells, index + 3, "base"];
}

function parsePrimary(letters, signs, tokens, index, context) {
  if (index >= tokens.length) throw new Error("expression ended early");
  const [kind, lexeme] = tokens[index];
  if ((kind === "number" || kind === "letter") && nextKind(tokens, index + 1) === "slash") {
    if (context === "after_minus") throw new Error("a minus directly before a fraction is outside this subset");
    return parseFraction(letters, signs, tokens, index);
  }
  if (kind === "number") return [emitNumber(signs, lexeme, context), index + 1, "base"];
  if (kind === "letter") return [letterCells(letters, lexeme), index + 1, "base"];
  if (kind === "func") return parseCalled(letters, signs, tokens, index, []);
  throw new Error(`cannot start an expression item with ${kind}`);
}

function parseFactor(letters, signs, tokens, index, context) {
  let [cells, next, level] = parsePrimary(letters, signs, tokens, index, context);
  if (nextKind(tokens, next) === "super") {
    cells = cells.concat([cell(signs.superscript)]);
    const exp = parsePrimary(letters, signs, tokens, next + 1, "unspaced");
    cells = cells.concat(exp[0]);
    next = exp[1];
    level = "super";
  }
  return [cells, next, level];
}

function parseTerm(letters, signs, tokens, index, context) {
  if (index >= tokens.length) throw new Error("expression ended early");
  if (tokens[index][0] === "number" && nextKind(tokens, index + 1) === "func") {
    const cells = emitNumber(signs, tokens[index][1], context);
    return parseCalled(letters, signs, tokens, index + 1, cells);
  }
  return parseFactor(letters, signs, tokens, index, context);
}

function parseSum(letters, signs, tokens, index, context) {
  let cells = [];
  let level = "base";
  if (index < tokens.length && (tokens[index][0] === "plus" || tokens[index][0] === "minus")) {
    const kind = tokens[index][0];
    index += 1;
    if (kind === "minus" && (context === "start" || context === "after_space")) {
      cells.push(cell(signs.minus));
      const term = parseTerm(letters, signs, tokens, index, "after_minus");
      cells = cells.concat(term[0]);
      index = term[1];
      level = term[2];
    } else if (kind === "plus" && (context === "start" || context === "after_space")) {
      cells.push(cell(signs.plus));
      const term = parseTerm(letters, signs, tokens, index, "unspaced");
      cells = cells.concat(term[0]);
      index = term[1];
      level = term[2];
    } else {
      throw new Error("a sign in the middle of an expression was read as a leading sign");
    }
  } else {
    const term = parseTerm(letters, signs, tokens, index, context);
    cells = cells.concat(term[0]);
    index = term[1];
    level = term[2];
  }
  while (index < tokens.length && (tokens[index][0] === "plus" || tokens[index][0] === "minus")) {
    if (level === "super") {
      cells.push(cell(signs.baseline));
      level = "base";
    }
    cells.push(cell(tokens[index][0] === "plus" ? signs.plus : signs.minus));
    index += 1;
    const term = parseTerm(letters, signs, tokens, index, "unspaced");
    cells = cells.concat(term[0]);
    index = term[1];
    level = term[2];
  }
  return [cells, index, level];
}

export function nemethExpression(letters, signs, text) {
  const tokens = tokenize(letters, signs, text);
  if (!tokens.length) throw new Error("empty Nemeth expression");
  let [cells, index] = parseSum(letters, signs, tokens, 0, "start");
  if (index < tokens.length && tokens[index][0] === "equals") {
    cells = cells.concat([[], cell(signs.equals[0]), cell(signs.equals[1]), []]);
    const more = parseSum(letters, signs, tokens, index + 1, "after_space");
    cells = cells.concat(more[0]);
    index = more[1];
  }
  if (index !== tokens.length) throw new Error(`could not encode the rest of ${JSON.stringify(text)} as Nemeth`);
  return cells;
}
