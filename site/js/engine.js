// Official manifold-3d 3.5.5 WASM build, vendored under site/vendor.
// Pyodide cannot import the CPython manifold3d extension, so the browser
// drives this build from the same site/spec.json the Python package reads.
// The circular defaults match src/tactile_math/geom.py.

import Module from "../vendor/manifold-3d/manifold.js";

let pending;

export function loadManifold() {
  if (!pending) {
    pending = Module().then((wasm) => {
      wasm.setup();
      wasm.setCircularSegments(16);
      wasm.setMinCircularEdgeLength(0.4);
      wasm.setMinCircularAngle(14);
      return wasm;
    });
  }
  return pending;
}
