"""Numbers behind the AP plates.

The integral and the Riemann sums are exact arithmetic on f(x) = x^2.
The scatter line is the least-squares line of a fixed synthetic sample.
The sampling distributions are the exact n-fold convolution of a five-point
population, in integers, so there is no random seed.

Nothing here is a measurement. The scatter points were chosen so the
residuals are orthogonal to 1 and to x, which forces the line y = x + 1.
"""

from __future__ import annotations

import math
from fractions import Fraction

# Right-skewed population on {0, 1, 2, 3, 4}. Weights sum to 20.
POP_VALUES = (0, 1, 2, 3, 4)
POP_WEIGHTS = (9, 5, 3, 2, 1)
POP_DENOM = 20

# Eight made-up points. y = (x + 1) + r, with r orthogonal to 1 and to x.
SCATTER_X = (1, 2, 3, 4, 5, 6, 7, 8)
SCATTER_R = (1, -1, -1, 1, 1, -1, -1, 1)
SCATTER_Y = tuple(x + 1 + r for x, r in zip(SCATTER_X, SCATTER_R))

RIEMANN_A = 0.0
RIEMANN_B = 4.0
RIEMANN_N = 4


def parabola(x: float) -> float:
    return float(x) * float(x)


def integral_x2(a: float = RIEMANN_A, b: float = RIEMANN_B) -> Fraction:
    """Exact integral of x^2 from a to b, for the integer endpoints this plate uses."""
    aa, bb = Fraction(a), Fraction(b)
    return (bb ** 3 - aa ** 3) / 3


def riemann_heights(which: str, a: float = RIEMANN_A, b: float = RIEMANN_B, n: int = RIEMANN_N) -> dict:
    if which not in ("left", "right", "mid"):
        raise ValueError(which)
    if n < 1:
        raise ValueError("n")
    width = Fraction(b - a) / n
    heights = []
    samples = []
    for i in range(n):
        left = Fraction(a) + i * width
        if which == "left":
            sample = left
        elif which == "right":
            sample = left + width
        else:
            sample = left + width / 2
        samples.append(sample)
        heights.append(sample * sample)
    total = sum(heights) * width
    return {
        "which": which,
        "a": float(a),
        "b": float(b),
        "n": n,
        "dx": float(width),
        "samples": [float(s) for s in samples],
        "heights": [float(h) for h in heights],
        "sum": float(total),
        "sum_exact": str(total),
    }


def least_squares(xs=SCATTER_X, ys=SCATTER_Y) -> dict:
    n = len(xs)
    if n != len(ys) or n < 2:
        raise ValueError("scatter needs two equal-length columns")
    mx = Fraction(sum(xs), n)
    my = Fraction(sum(ys), n)
    sxx = sum((Fraction(x) - mx) ** 2 for x in xs)
    sxy = sum((Fraction(x) - mx) * (Fraction(y) - my) for x, y in zip(xs, ys))
    slope = sxy / sxx
    intercept = my - slope * mx
    return {
        "n": n,
        "x": list(xs),
        "y": list(ys),
        "slope": float(slope),
        "intercept": float(intercept),
        "slope_exact": str(slope),
        "intercept_exact": str(intercept),
        "synthetic": True,
    }


def population_mean() -> Fraction:
    total = sum(w * v for w, v in zip(POP_WEIGHTS, POP_VALUES))
    return Fraction(total, POP_DENOM)


def population_variance() -> Fraction:
    mean = population_mean()
    second = sum(w * v * v for w, v in zip(POP_WEIGHTS, POP_VALUES))
    return Fraction(second, POP_DENOM) - mean * mean


def sum_counts(n: int) -> list[int]:
    """Unnormalized counts for the sum of n independent draws. Index is the sum."""
    if n < 1:
        raise ValueError("n")
    dist = list(POP_WEIGHTS)
    for _ in range(n - 1):
        nxt = [0] * (len(dist) + POP_VALUES[-1])
        for i, count in enumerate(dist):
            if not count:
                continue
            for step, weight in enumerate(POP_WEIGHTS):
                nxt[i + step] += count * weight
        dist = nxt
    return dist


def sampling_moments(n: int) -> dict:
    counts = sum_counts(n)
    total = sum(counts)
    if total != POP_DENOM ** n:
        raise RuntimeError(f"convolution mass {total} is not {POP_DENOM}^{n}")
    mean_sum = Fraction(sum(i * c for i, c in enumerate(counts)), total)
    second = Fraction(sum(i * i * c for i, c in enumerate(counts)), total)
    var_sum = second - mean_sum * mean_sum
    mean = mean_sum / n
    variance = var_sum / (n * n)
    return {
        "n": n,
        "mean": mean,
        "variance": variance,
        "total": total,
        "counts": counts,
    }


# Display bins for the sampling plates. Width 1/5 gives the n=30 mound
# about six bars, enough to feel a bell, and still leaves a 2 mm gap
# between bars on the enlarged plate. The shared vertical scale is
# probability 1/2 at full length, which is above every bar on n=1, 5, and 30.
SAMPLING_BIN_WIDTH = Fraction(1, 5)
SAMPLING_SCALE = Fraction(1, 2)
SAMPLING_CUTOFF = Fraction(1, 100)


def binned_mean(n: int, width: Fraction = Fraction(1, 2), xmax: int = 4, cutoff: Fraction = Fraction(1, 200)) -> list[dict]:
    """Bin the sample mean on [0, xmax] and drop bins under the cutoff.

    Bin i is centered on i * width and runs from half a width below to half
    a width above, so a mean of exactly 0, 1, 2, 3, or 4 sits on its tick.
    Bins with a left edge at i * width drew the n = 1 bars at 0.1, 1.1, and
    so on. The n = 5 means (multiples of 1/5) still land one per bin, and the
    n = 30 means (multiples of 1/30) still land six per bin.

    The cutoff is 0.005. A thinner bar would be a speck, and the binomial
    plate already documents that a minimum height exaggerates a tail. Bins
    under the cutoff are omitted instead of padded. The moments above are
    computed from the unbinned counts, not from these bars.
    """
    moments = sampling_moments(n)
    nbins = int(xmax / width) + 1
    bins = [0] * nbins
    for value, count in enumerate(moments["counts"]):
        mean = Fraction(value, n)
        if mean < 0 or mean > xmax:
            continue
        # floor(mean / width + 1/2): the bin whose center is nearest, ties up.
        index = math.floor(mean / width + Fraction(1, 2))
        bins[index] += count
    total = moments["total"]
    rows = []
    for i, count in enumerate(bins):
        prob = Fraction(count, total)
        if prob < cutoff:
            continue
        center = i * width
        rows.append(
            {
                "lo": float(center - width / 2),
                "hi": float(center + width / 2),
                "center": float(center),
                "probability": float(prob),
                "probability_exact": str(prob),
            }
        )
    return rows


def population_bars() -> list[dict]:
    rows = []
    for value, weight in zip(POP_VALUES, POP_WEIGHTS):
        prob = Fraction(weight, POP_DENOM)
        rows.append(
            {
                "x": value,
                "probability": float(prob),
                "probability_exact": str(prob),
                "weight": weight,
            }
        )
    return rows
