// Node entry for the parity test. Uses the same modules as the browser.
//   node site/parity.mjs ticks '[[-3.14,3.14],[-1.4,1.4]]'
//   node site/parity.mjs signs
//   node site/parity.mjs plate spec.json out.stl metrics.json

import { readFile, writeFile } from "node:fs/promises";
import { SIGNS } from "./js/braille.js";
import { nemethExpression } from "./js/nemeth.js";
import { loadManifold } from "./js/engine.js";
import { buildPlate } from "./js/build.js";
import { chooseTicks } from "./js/ticks.js";

const [mode, ...rest] = process.argv.slice(2);

if (mode === "signs") {
  process.stdout.write(JSON.stringify(SIGNS));
  process.exit(0);
}

if (mode === "nemeth") {
  const specFile = JSON.parse(await readFile(new URL("./spec.json", import.meta.url), "utf8"));
  const cases = JSON.parse(rest[0]);
  const out = cases.map((text) => nemethExpression(specFile.letters, specFile.nemeth, text));
  process.stdout.write(JSON.stringify(out));
  process.exit(0);
}

if (mode === "ticks") {
  const cases = JSON.parse(rest[0]);
  const out = cases.map(([lo, hi]) => chooseTicks(lo, hi));
  process.stdout.write(JSON.stringify(out));
  process.exit(0);
}

if (mode === "plate") {
  const [specPath, stlPath, metricsPath] = rest;
  const spec = JSON.parse(await readFile(specPath, "utf8"));
  const specFile = JSON.parse(await readFile(new URL("./spec.json", import.meta.url), "utf8"));
  const glyphs = JSON.parse(await readFile(new URL("./glyphs.json", import.meta.url), "utf8"));
  const wasm = await loadManifold();
  const { stl, metrics } = buildPlate(wasm, specFile, glyphs, spec);
  await writeFile(stlPath, Buffer.from(stl));
  await writeFile(metricsPath, JSON.stringify(metrics));
  process.stdout.write(JSON.stringify({
    volume: metrics.volume,
    vertices: metrics.vertices,
    triangles: metrics.triangles,
    status: metrics.status,
    placed: metrics.placed,
    dropped: metrics.dropped,
  }));
  process.exit(0);
}

process.stderr.write("usage: parity.mjs ticks|signs|nemeth|plate ...\n");
process.exit(2);
