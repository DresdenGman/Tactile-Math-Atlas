// One entry for the page worker and the parity runner: a custom y = f(x)
// plate, or one of the twelve AP plates.

import { AP_KINDS, buildAp } from "./ap-plates.js";
import { buildGraph } from "./plate.js";

export function buildPlate(wasm, specFile, glyphs, spec) {
  if (spec.kind === "graph") return buildGraph(wasm, specFile, glyphs, spec);
  if (AP_KINDS.includes(spec.kind)) return buildAp(wasm, specFile, glyphs, spec);
  throw new Error(`the browser builder does not make ${spec.kind} plates`);
}
