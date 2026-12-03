// Binary STL. Degenerate triangles are dropped. The mesh from manifold is
// closed; dropping zero-area triangles does not open a hole.

export function meshToStl(mesh, name) {
  const prop = mesh.numProp;
  const vp = mesh.vertProperties;
  const tri = mesh.triVerts;
  const nTri = tri.length / 3;
  const records = [];
  for (let t = 0; t < nTri; t++) {
    const i0 = tri[t * 3];
    const i1 = tri[t * 3 + 1];
    const i2 = tri[t * 3 + 2];
    const p0 = [vp[i0 * prop], vp[i0 * prop + 1], vp[i0 * prop + 2]];
    const p1 = [vp[i1 * prop], vp[i1 * prop + 1], vp[i1 * prop + 2]];
    const p2 = [vp[i2 * prop], vp[i2 * prop + 1], vp[i2 * prop + 2]];
    const ux = p1[0] - p0[0], uy = p1[1] - p0[1], uz = p1[2] - p0[2];
    const vx = p2[0] - p0[0], vy = p2[1] - p0[1], vz = p2[2] - p0[2];
    let nx = uy * vz - uz * vy;
    let ny = uz * vx - ux * vz;
    let nz = ux * vy - uy * vx;
    const ln = Math.hypot(nx, ny, nz);
    if (ln < 1e-12) continue;
    nx /= ln; ny /= ln; nz /= ln;
    records.push([nx, ny, nz, ...p0, ...p1, ...p2]);
  }
  const buffer = new ArrayBuffer(84 + records.length * 50);
  const bytes = new Uint8Array(buffer);
  const header = new TextEncoder().encode(`tactile-math-atlas ${name}`).slice(0, 80);
  bytes.set(header);
  const view = new DataView(buffer);
  view.setUint32(80, records.length, true);
  let offset = 84;
  for (const rec of records) {
    for (const value of rec) {
      view.setFloat32(offset, value, true);
      offset += 4;
    }
    view.setUint16(offset, 0, true);
    offset += 2;
  }
  return buffer;
}
