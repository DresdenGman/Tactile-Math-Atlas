// Same rule as tactile_math.ticks. Whole numbers only: the braille number
// cells on these plates have no decimal point.

export function chooseTicks(lo, hi, target = 5) {
  const span = hi - lo;
  if (!(span > 0)) throw new Error("empty interval");
  const raw = span / target;
  const mag = 10 ** Math.floor(Math.log10(raw));
  const residual = raw / mag;
  let nice = 10;
  if (residual <= 1) nice = 1;
  else if (residual <= 2) nice = 2;
  else if (residual <= 5) nice = 5;
  const step = nice * mag;
  const ticks = [];
  let value = Math.ceil((lo - 1e-9) / step) * step;
  for (let n = 0; n < 100; n++) {
    if (value >= hi - 1e-9) break;
    if (value > lo + 1e-9) {
      const nearest = Math.round(value);
      if (Math.abs(value - nearest) < 1e-6 && lo < nearest && nearest < hi) {
        if (!ticks.length || ticks[ticks.length - 1] !== nearest) ticks.push(nearest);
      }
    }
    value += step;
  }
  return ticks;
}

export function usesNumericIndicator(xmin, xmax, ymin, ymax) {
  const crosses = (xmin < 0 && 0 < xmax) || (ymin < 0 && 0 < ymax);
  return !crosses;
}
