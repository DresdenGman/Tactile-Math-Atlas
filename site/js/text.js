// Large-print outlines from site/glyphs.json. The JSON is produced by
// site/tools/export_glyphs.py from the same DejaVu TextPath the Python
// generator extrudes, including the lowercase ff/fi/fl/ffi/ffl ligatures.

export function tokenize(text, ligatures) {
  const ligs = ligatures && ligatures.length ? ligatures : ["ffi", "ffl", "ff", "fi", "fl"];
  const tokens = [];
  let i = 0;
  while (i < text.length) {
    let found = null;
    for (const lig of ligs) {
      if (text.startsWith(lig, i)) { found = lig; break; }
    }
    if (found) {
      tokens.push(found);
      i += found.length;
    } else {
      tokens.push(text[i]);
      i += 1;
    }
  }
  return tokens;
}

export function layoutContours(glyphs, text) {
  const rings = [];
  const tokens = tokenize(text, glyphs.ligatures);
  let x = 0;
  for (let i = 0; i < tokens.length; i++) {
    const token = tokens[i];
    const glyph = glyphs.glyphs[token];
    if (!glyph) throw new Error(`no glyph for ${JSON.stringify(token)}`);
    if (i) x += glyphs.kerning[`${tokens[i - 1]}|${token}`] || 0;
    for (const ring of glyph) rings.push(ring.map(([px, py]) => [px + x, py]));
    x += glyphs.advances[token];
  }
  return rings;
}

export function crossSectionForText(CrossSection, glyphs, text, capMm) {
  const rings = layoutContours(glyphs, text);
  if (!rings.length) throw new Error(`no outlines for ${JSON.stringify(text)}`);
  let cs = new CrossSection(rings, "EvenOdd");
  const b = cs.bounds();
  const capUnits = b.max[1] - Math.min(0, b.min[1]);
  if (!(capUnits > 0)) {
    cs.delete();
    throw new Error(`no cap height for ${JSON.stringify(text)}`);
  }
  const scaled = cs.scale([capMm / capUnits, capMm / capUnits]);
  cs.delete();
  const b2 = scaled.bounds();
  const placed = scaled.translate([-b2.min[0], -Math.min(0, b2.min[1])]);
  scaled.delete();
  return placed;
}

export function measure(CrossSection, glyphs, text, capMm) {
  const cs = crossSectionForText(CrossSection, glyphs, text, capMm);
  const b = cs.bounds();
  const width = b.max[0] - b.min[0];
  const top = b.max[1];
  cs.delete();
  return { width, top };
}

export function fitCap(CrossSection, glyphs, text, target, maxWidth, minStem = 1.5) {
  let cap = target;
  const width = measure(CrossSection, glyphs, text, cap).width;
  if (width > maxWidth) cap *= maxWidth / width;
  const stem = measure(CrossSection, glyphs, "I", cap).width;
  if (stem < minStem) {
    throw new Error(
      `${JSON.stringify(text)} at ${cap.toFixed(2)} mm cap has a stem under ${minStem.toFixed(2)} mm. Shorten the label instead of printing a hairline.`,
    );
  }
  return cap;
}

function check(man, what) {
  const status = String(man.status());
  if (man.isEmpty() || !status.endsWith("NoError")) {
    throw new Error(`${what} failed: status=${status} empty=${man.isEmpty()}`);
  }
  return man;
}

export function raisedText(wasm, glyphs, text, capMm, height) {
  const cs = crossSectionForText(wasm.CrossSection, glyphs, text, capMm);
  const b = cs.bounds();
  const man = check(wasm.Manifold.extrude(cs, height), "text");
  cs.delete();
  return { man, width: b.max[0] - b.min[0], top: b.max[1] };
}
