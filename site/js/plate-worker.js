import { loadManifold } from "./engine.js";
import { buildPlate } from "./build.js";

const specUrl = new URL("../spec.json", import.meta.url);
const glyphUrl = new URL("../glyphs.json", import.meta.url);

const ready = Promise.all([
  loadManifold(),
  fetch(specUrl).then((response) => response.json()),
  fetch(glyphUrl).then((response) => response.json()),
]).then(([wasm, specFile, glyphs]) => ({ wasm, specFile, glyphs }));

ready.then(
  () => self.postMessage({ ready: true }),
  (error) => self.postMessage({ ready: false, error: error && error.message ? error.message : String(error) }),
);

self.onmessage = async (event) => {
  const id = event.data && event.data.id;
  try {
    const { wasm, specFile, glyphs } = await ready;
    const { stl, metrics } = buildPlate(wasm, specFile, glyphs, event.data.spec);
    self.postMessage({ id, ok: true, stl, metrics }, [stl]);
  } catch (error) {
    self.postMessage({ id, ok: false, error: error && error.message ? error.message : String(error) });
  }
};
