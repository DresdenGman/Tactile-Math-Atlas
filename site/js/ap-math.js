// Numbers behind the AP plates. Same values as tactile_math.ap_math.
// The sampling distributions are the exact n-fold convolution of a
// five-point population in BigInt, so n = 30 (a total of 20^30) stays exact
// and there is no random seed. Nothing here is a measurement.

export const POP_VALUES = [0, 1, 2, 3, 4];
export const POP_WEIGHTS = [9, 5, 3, 2, 1];
export const POP_DENOM = 20;

// Eight made-up points. y = (x + 1) + r, with r orthogonal to 1 and to x.
export const SCATTER_X = [1, 2, 3, 4, 5, 6, 7, 8];
const SCATTER_R = [1, -1, -1, 1, 1, -1, -1, 1];
export const SCATTER_Y = SCATTER_X.map((x, i) => x + 1 + SCATTER_R[i]);

export const RIEMANN_A = 0;
export const RIEMANN_B = 4;
export const RIEMANN_N = 4;

// Display bins 1/5 wide on [0, 4]. Full bar length is probability 1/2.
// Bins under probability 1/100 are omitted.
export const SAMPLING_BIN_DENOM = 5;
export const SAMPLING_BIN_WIDTH = 1 / 5;
export const SAMPLING_SCALE = 0.5;
const SAMPLING_CUTOFF_DENOM = 100n;

// numpy.linspace: start + i * step, with the last sample set to stop.
export function npLinspace(start, stop, num) {
  if (num === 1) return [start];
  const step = (stop - start) / (num - 1);
  const out = new Array(num);
  for (let i = 0; i < num; i++) out[i] = i * step + start;
  out[num - 1] = stop;
  return out;
}

export function riemannHeights(which, a = RIEMANN_A, b = RIEMANN_B, n = RIEMANN_N) {
  if (!["left", "right", "mid"].includes(which)) throw new Error(which);
  // With a = 0, b = 4, n = 4 every sample and height is exact in binary.
  const width = (b - a) / n;
  const samples = [];
  const heights = [];
  for (let i = 0; i < n; i++) {
    const left = a + i * width;
    const sample = which === "left" ? left : which === "right" ? left + width : left + width / 2;
    samples.push(sample);
    heights.push(sample * sample);
  }
  return { which, a, b, n, dx: width, samples, heights };
}

export function leastSquares(xs = SCATTER_X, ys = SCATTER_Y) {
  // Integer sums, then one division each, so y = x + 1 comes out exact.
  const n = xs.length;
  const sx = xs.reduce((t, v) => t + v, 0);
  const sy = ys.reduce((t, v) => t + v, 0);
  let sxx = 0;
  let sxy = 0;
  for (let i = 0; i < n; i++) {
    sxx += n * xs[i] * xs[i];
    sxy += n * xs[i] * ys[i];
  }
  sxx -= sx * sx;
  sxy -= sx * sy;
  const slope = sxy / sxx;
  const intercept = (sy - slope * sx) / n;
  return { n, slope, intercept };
}

export function sumCounts(n) {
  if (n < 1) throw new Error("n");
  let dist = POP_WEIGHTS.map(BigInt);
  const last = POP_VALUES[POP_VALUES.length - 1];
  for (let k = 0; k < n - 1; k++) {
    const next = new Array(dist.length + last).fill(0n);
    dist.forEach((count, i) => {
      if (!count) return;
      POP_WEIGHTS.forEach((w, step) => {
        next[i + step] += count * BigInt(w);
      });
    });
    dist = next;
  }
  const total = dist.reduce((t, v) => t + v, 0n);
  if (total !== BigInt(POP_DENOM) ** BigInt(n)) throw new Error(`convolution mass ${total} is not ${POP_DENOM}^${n}`);
  return { counts: dist, total };
}

// Correctly rounded num / den for non-negative BigInts, like Python's
// float(Fraction(num, den)).
export function ratio(num, den) {
  if (num === 0n) return 0;
  // Scale so the integer quotient has at least 64 significant bits, then
  // let the single Number conversion of an exact sticky quotient round once.
  const shift = BigInt(Math.max(0, den.toString(2).length - num.toString(2).length + 66));
  const scaled = num << shift;
  let q = scaled / den;
  if (scaled % den !== 0n) q |= 1n; // sticky bit
  return Number(q) / 2 ** Number(shift);
}

export function binnedMean(n) {
  const { counts, total } = sumCounts(n);
  const nbins = 4 * SAMPLING_BIN_DENOM + 1;
  const bins = new Array(nbins).fill(0n);
  counts.forEach((count, value) => {
    // mean = value / n is in [0, 4]. Bin i is centered on i / 5, so the
    // index is floor(mean * 5 + 1/2) = floor((2 * 5 * value + n) / (2 n)).
    const index = Math.floor((2 * value * SAMPLING_BIN_DENOM + n) / (2 * n));
    bins[index] += count;
  });
  const rows = [];
  bins.forEach((count, i) => {
    if (count * SAMPLING_CUTOFF_DENOM < total) return;
    rows.push({
      center: i / SAMPLING_BIN_DENOM,
      probability: ratio(count, total),
    });
  });
  return rows;
}

export function populationBars() {
  return POP_VALUES.map((value, i) => ({ center: value, probability: POP_WEIGHTS[i] / POP_DENOM }));
}
