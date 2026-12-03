"""Raised large-print letters from DejaVu Sans Bold.

The outlines are a derivative of that font. Attribution is in NOTICE.md.
Vertical stem width is measured on the capital I and kept at or above 1.5 mm
by refusing a size that would print as a hairline.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
import manifold3d as m3d

from .geom import extrude

SYSTEM_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def _font_path() -> str:
    """DejaVu Sans Bold: $TACTILE_MATH_FONT, else the Debian package path CI
    uses, else the copy Matplotlib ships (for macOS and Windows checkouts)."""
    import os

    override = os.environ.get("TACTILE_MATH_FONT")
    if override:
        return override
    if os.path.exists(SYSTEM_FONT):
        return SYSTEM_FONT
    import matplotlib

    return os.path.join(
        os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf", "DejaVuSans-Bold.ttf"
    )


FONT = _font_path()


@lru_cache(maxsize=64)
def _contours(text: str, size: float):
    import matplotlib

    matplotlib.use("Agg", force=False)
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath

    prop = FontProperties(fname=FONT)
    path = TextPath((0, 0), text, size=size, prop=prop)
    polys = path.to_polygons(width=0, height=0, closed_only=True)
    contours = []
    for poly in polys:
        if len(poly) < 4:
            continue
        if np.linalg.norm(poly[0] - poly[-1]) < 1e-6:
            poly = poly[:-1]
        if len(poly) < 3:
            continue
        contours.append([(float(x), float(y)) for x, y in poly])
    if not contours:
        raise RuntimeError(f"no outlines for {text!r}")
    return tuple(tuple(c) for c in contours)


def _cross_section(text: str, cap_mm: float) -> tuple[m3d.CrossSection, float]:
    raw = _contours(text, 100.0)
    cs = m3d.CrossSection([list(c) for c in raw], m3d.FillRule.EvenOdd)
    bounds = cs.bounds()
    cap_units = bounds[3] - min(0.0, bounds[1])
    if cap_units <= 0:
        raise RuntimeError(f"no cap height for {text!r}")
    scale = cap_mm / cap_units
    cs = cs.scale((scale, scale))
    b = cs.bounds()
    # Sit the baseline at y = 0 and the left ink at x = 0.
    cs = cs.translate((-b[0], -min(0.0, b[1])))
    return cs, scale


def stem_mm(cap_mm: float) -> float:
    cs, _ = _cross_section("I", cap_mm)
    b = cs.bounds()
    return b[2] - b[0]


def measure(text: str, cap_mm: float) -> tuple[float, float]:
    cs, _ = _cross_section(text, cap_mm)
    b = cs.bounds()
    return b[2] - b[0], b[3] - b[1]


def fit_cap(text: str, target_cap: float, max_width: float, min_stem: float = 1.50) -> float:
    cap = target_cap
    width, _ = measure(text, cap)
    if width > max_width:
        cap *= max_width / width
    if stem_mm(cap) < min_stem:
        raise RuntimeError(
            f"{text!r} at {cap:.2f} mm cap has a stem under {min_stem:.2f} mm. "
            "Shorten the label instead of printing a hairline."
        )
    return cap


def raised_text(text: str, cap_mm: float, height: float) -> tuple[m3d.Manifold, tuple[float, float]]:
    cs, _ = _cross_section(text, cap_mm)
    b = cs.bounds()
    man = extrude(cs, height, 0.0)
    return man, (b[2] - b[0], b[3])
