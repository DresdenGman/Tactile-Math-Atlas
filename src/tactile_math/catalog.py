"""Curriculum. Parameter source for every plate and tile.

``tactile-math generate`` writes the same values to ``config/models.json``.
"""

from __future__ import annotations

# Multi-quadrant graphs omit the numeric indicator (BANA 2022, 6.6.2).
# Single-quadrant graphs keep it (6.6.2.1). The binomial builder always
# uses an indicator. Zeta magnitudes are a one-quadrant plot, so the
# indicator stays on.


def _g(**kwargs):
    kwargs.setdefault("kind", "graph")
    kwargs.setdefault("origin", True)
    kwargs.setdefault("isotropic", True)
    kwargs.setdefault("numeric_indicator", False)
    kwargs.setdefault("chain", True)
    kwargs.setdefault("key", [])
    kwargs.setdefault("points", [])
    kwargs.setdefault("xticks", [])
    kwargs.setdefault("yticks", [])
    return kwargs


MODELS = [
    _g(
        id="legend",
        kind="legend",
        title_print="LEGEND",
        title_braille="legend",
        formula="texture key",
        isotropic=False,
        origin=False,
        summary="The key to every other plate: how the textures, the home dome, the notch, and the empty label window work.",
        math_note="No plotted function. Read this plate before the others.",
    ),
    _g(
        id="linear",
        title_print="LINEAR",
        title_braille="linear",
        formula="y = x",
        xmin=-2, xmax=2, ymin=-2, ymax=2,
        xticks=[-2, -1, 1, 2],
        yticks=[-2, -1, 1, 2],
        series=[{"expr": "x", "texture": "cord", "name": "line"}],
        summary="The identity line, the first graph in the chain. Equal scales, so the cord runs at 45 degrees.",
        math_note="Slope is 1. The origin dome is (0, 0). Quadrants II and IV are empty.",
    ),
    _g(
        id="quadratic",
        title_print="QUADRATIC",
        title_braille="quadratic",
        formula="y = x^2",
        xmin=-2, xmax=2, ymin=-0.4, ymax=4,
        xticks=[-2, -1, 1, 2],
        yticks=[1, 2, 4],
        series=[{"expr": "x^2", "texture": "cord", "name": "parabola"}],
        summary="A parabola sitting on the origin. The cord is flat at the bottom and steep at both ends.",
        math_note="Vertex and minimum at the origin. Two quadrants (x negative and positive, y non-negative).",
    ),
    _g(
        id="cubic",
        title_print="CUBIC",
        title_braille="cubic",
        formula="y = x^3",
        xmin=-1.5, xmax=1.5, ymin=-3.4, ymax=3.4,
        xticks=[-1, 1],
        yticks=[-2, 2],
        series=[{"expr": "x^3", "texture": "cord", "name": "cubic"}],
        summary="An odd function. The cord flattens as it passes the origin, which is the inflection, then steepens.",
        math_note="f''(0) = 0 and the concavity changes there. Rotational symmetry about the origin.",
    ),
    _g(
        id="frame",
        kind="frame",
        title_print="SWAP FRAME",
        title_braille="frame",
        formula="tile bay",
        isotropic=False,
        origin=False,
        summary="A bay that takes one function tile at a time. Three pins and a clipped corner set the orientation.",
        math_note="The tiles are linear, quadratic, cubic, and sine. Clearance is untested on a printer.",
    ),
    _g(
        id="trig",
        title_print="SINE COSINE",
        title_braille="sine cosine",
        formula="y = sin x and y = cos x",
        xmin=-3.1416, xmax=3.1416, ymin=-1.35, ymax=1.35,
        xticks=[
            {"value": -3.1416, "text": "-pi", "mode": "word"},
            {"value": 3.1416, "text": "pi", "mode": "word"},
        ],
        yticks=[-1, 1],
        key=[{"texture": "cord", "braille": "sine"}, {"texture": "beads", "braille": "cosine"}],
        series=[
            {"expr": "sin(x)", "texture": "cord", "name": "sine"},
            {"expr": "cos(x)", "texture": "beads", "name": "cosine"},
        ],
        summary="One period of sine as a smooth cord and cosine as beads. Cosine is sine shifted by a quarter turn.",
        math_note="Isotropic scale, so the period is several times longer than the amplitude, which is the true shape. They meet the axis at the usual places.",
    ),
    _g(
        id="exp_log",
        title_print="EXP AND LOG",
        title_braille="exp and log",
        formula="y = exp(x) and y = ln(x)",
        xmin=-1.2, xmax=1.6, ymin=-1.5, ymax=2.4,
        xticks=[-1, 1],
        yticks=[-1, 1, 2],
        key=[
            {"texture": "cord", "braille": "exp"},
            {"texture": "beads", "braille": "log"},
            {"texture": "hatch", "braille": "rule"},
        ],
        series=[
            {"expr": "exp(x)", "texture": "cord", "name": "exp"},
            {"expr": "log(x)", "texture": "beads", "name": "log"},
            {"expr": "x", "texture": "hatch", "name": "mirror"},
        ],
        summary="Exponential and natural log on equal scales, with y = x as a ladder. They are mirror images across that ladder.",
        math_note="log is ln, defined only for x > 0. The window clips the exponential once it leaves the top. Inverse relationship: exp(ln x) = x on the overlap.",
    ),
    _g(
        id="tangent",
        title_print="TANGENT",
        title_braille="tangent",
        formula="y = x^2 and the tangent line at x = 1",
        xmin=-0.5, xmax=2.2, ymin=-1.4, ymax=4.2,
        xticks=[2],
        yticks=[2, 4],
        key=[{"texture": "cord", "braille": "curve"}, {"texture": "hatch", "braille": "slope"}],
        points=[{"x": 1, "y": 1, "name": "touch"}],
        series=[
            {"expr": "x^2", "texture": "cord", "name": "curve"},
            {"expr": "2*x - 1", "texture": "hatch", "name": "tangent"},
        ],
        summary="The parabola y = x^2 and its tangent line at x = 1. The cone is the single point where they touch.",
        math_note="f'(x) = 2x, so at x = 1 the slope is 2 and the line is y = 2x - 1. The line crosses the curve only at the cone.",
    ),
    _g(
        id="normal",
        title_print="NORMAL",
        title_braille="normal",
        formula="normal densities, sigma 0.5, 1, and 1.5",
        xmin=-4, xmax=4, ymin=-0.02, ymax=0.9,
        isotropic=False,
        xticks=[-2, 2],
        yticks=[],
        key=[
            {"texture": "hatch", "braille": "half"},
            {"texture": "cord", "braille": "one"},
            {"texture": "beads", "braille": "wide"},
        ],
        series=[
            {"expr": "exp(-0.5*(x/0.5)^2)/(0.5*sqrt(2*pi))", "texture": "hatch", "name": "sigma-0.5"},
            {"expr": "exp(-0.5*(x/1)^2)/(1*sqrt(2*pi))", "texture": "cord", "name": "sigma-1"},
            {"expr": "exp(-0.5*(x/1.5)^2)/(1.5*sqrt(2*pi))", "texture": "beads", "name": "sigma-1.5"},
        ],
        summary="Three normal densities, same center, three spreads. The narrow one is tall; the wide one is low.",
        math_note="Height is the actual density, not a sketch. Means are 0. The area under each curve is 1, which a fingertip cannot total, so the plate shows the shape and the peak height. half = sigma 0.5 (hatch), one = sigma 1 (cord), wide = sigma 1.5 (beads). Vertical scale is fit to the window.",
    ),
    _g(
        id="binomial",
        kind="bars",
        title_print="BINOMIAL",
        title_braille="binomial",
        formula="Binomial(n = 10, p = 0.5)",
        xmin=0, xmax=10, ymin=0, ymax=1,
        isotropic=False,
        origin=False,
        n=10,
        p=0.5,
        summary="Eleven blocks for the ten-coin counts, and a smooth cord behind them for the matching normal curve.",
        math_note="P(K=k) = C(10,k)/1024. Bar height is proportional to that probability, with a 1.7 mm minimum so the rare counts are still present. The cord is the Normal(mean = 5, variance = 2.5) density, drawn in a lane behind the blocks, not as a floating wire.",
    ),
    _g(
        id="paraboloid",
        kind="surface",
        title_print="PARABOLOID",
        title_braille="paraboloid",
        formula="z = x^2 + y^2",
        expr="x^2 + y^2",
        xmin=-1, xmax=1, ymin=-1, ymax=1,
        isotropic=False,
        origin=False,
        relief_mm=12,
        summary="A bowl. The low point is the middle. The corners are the high point.",
        math_note="Elliptic paraboloid. The minimum is 0 at the origin. Height on the plate is scaled to 12 mm; the horizontal axes are not the same scale as z. The post at the near-left has rings at one third, two thirds, and the full relief.",
    ),
    _g(
        id="saddle",
        kind="surface",
        title_print="SADDLE",
        title_braille="saddle",
        formula="z = x^2 - y^2",
        expr="x^2 - y^2",
        xmin=-1, xmax=1, ymin=-1, ymax=1,
        isotropic=False,
        origin=False,
        relief_mm=12,
        mark_center=True,
        mark_z=6.0,
        summary="A saddle. Two opposite corners rise and the other two fall. The cone sits on the pass in the middle.",
        math_note="Hyperbolic paraboloid, the standard example of a critical point that is not a max or a min. Display height shifts the raw range so the lowest corner is the floor of the relief. The cone is a finder for that pass; it is not a mathematical spike in the function.",
    ),
    _g(
        id="wave",
        kind="surface",
        title_print="WAVE",
        title_braille="wave",
        formula="z = sin(x) cos(y)",
        expr="sin(x)*cos(y)",
        xmin=-3.1416, xmax=3.1416, ymin=-3.1416, ymax=3.1416,
        isotropic=False,
        origin=False,
        relief_mm=11,
        summary="A rolling surface. Peaks and pits alternate. Tracing a row feels like a sine wave; the next row has flipped.",
        math_note="Separable product. Along y = 0, z = sin x. Along x = pi/2, z = cos y. The tone file is the slice nearest y = 0.",
    ),
    _g(
        id="zeta_line",
        kind="zeta_line",
        title_print="ZETA LINE",
        title_braille="zeta line",
        formula="|zeta(1/2 + i t)| for t from 10 to 40",
        xmin=10, xmax=40, ymin=0, ymax=1,
        isotropic=False,
        origin=False,
        numeric_indicator=True,
        xticks=[10, 20, 30, 40],
        yticks=[],
        summary="How large the Riemann zeta function is along the critical line. Each cone is a zero, where the cord comes down to the axis.",
        math_note="Computed with mpmath at 12 decimal places. Zeros are detected as local minima below 0.2, not copied from a table. The first six in this window are the well-known ones near 14.13, 21.02, 25.01, 30.42, 32.94, and 37.59. Vertical scale is fit to the window. This is a picture of the modulus, not a proof of anything about the zeros.",
    ),
    _g(
        id="zeta_surface",
        kind="zeta_surface",
        title_print="ZETA SURFACE",
        title_braille="zeta surface",
        formula="log(1 + |zeta(sigma + i t)|) on part of the critical strip",
        xmin=0.12, xmax=0.92, ymin=0, ymax=1,
        tmin=12, tmax=30,
        isotropic=False,
        origin=False,
        summary="A patch of the critical strip. The trenches are the zeros on the critical line. Height is compressed with a logarithm so the trenches stay feelable.",
        math_note="sigma from 0.12 to 0.92, t from 12 to 30, grid 48 by 36, mpmath. The pole at s = 1 is outside the window. Height encodes log(1+|zeta|), then stretched to 12 mm. Without the logarithm the peaks swamp the zeros. A visualization, not a computation of new zeros.",
    ),
    _g(
        id="tile_linear",
        kind="tile",
        chain=False,
        title_print="LINEAR",
        title_braille="linear",
        formula="y = x",
        xmin=-2, xmax=2, ymin=-2, ymax=2,
        series=[{"expr": "x", "texture": "cord", "name": "line"}],
        summary="Drop-in tile of the identity, for the swap frame.",
        math_note="Same function as the linear plate, on a 74 by 52 mm tile. No large-print title; the full plate carries that.",
    ),
    _g(
        id="tile_quadratic",
        kind="tile",
        chain=False,
        title_print="QUADRATIC",
        title_braille="quadratic",
        formula="y = x^2",
        xmin=-2, xmax=2, ymin=-0.3, ymax=4,
        series=[{"expr": "x^2", "texture": "cord", "name": "parabola"}],
        summary="Drop-in tile of the parabola.",
        math_note="Pairs with the quadratic plate and with the swap frame.",
    ),
    _g(
        id="tile_cubic",
        kind="tile",
        chain=False,
        title_print="CUBIC",
        title_braille="cubic",
        formula="y = x^3",
        xmin=-1.5, xmax=1.5, ymin=-3.4, ymax=3.4,
        series=[{"expr": "x^3", "texture": "cord", "name": "cubic"}],
        summary="Drop-in tile of the cubic.",
        math_note="Pairs with the cubic plate and with the swap frame.",
    ),
    _g(
        id="tile_sine",
        kind="tile",
        chain=False,
        title_print="SINE",
        title_braille="sine",
        formula="y = sin x",
        xmin=-3.1416, xmax=3.1416, ymin=-1.3, ymax=1.3,
        series=[{"expr": "sin(x)", "texture": "cord", "name": "sine"}],
        summary="Drop-in tile of one period of sine.",
        math_note="Pairs with the swap frame. Cosine is not a separate tile in this set.",
    ),
]


def by_id(model_id: str) -> dict:
    for spec in MODELS:
        if spec["id"] == model_id:
            return spec
    raise KeyError(model_id)
