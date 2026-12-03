"""Whole-number ticks for a teacher plate.

The browser copies this rule in ``site/js/ticks.js``. Tick labels on these
plates are Grade 1 integers (an optional hyphen, then digit cells). A step
that is not a whole number is still used to walk the axis, and only the
whole numbers inside the open interval are kept, so a label cannot ask the
braille encoder for a decimal point it does not have.
"""

from __future__ import annotations

import math


def choose_ticks(lo: float, hi: float, target: int = 5) -> list[int]:
    """About ``target`` nice steps across ``(lo, hi)``, integers only."""
    span = float(hi) - float(lo)
    if span <= 0:
        raise ValueError("empty interval")
    raw = span / target
    mag = 10 ** math.floor(math.log10(raw))
    residual = raw / mag
    if residual <= 1:
        nice = 1
    elif residual <= 2:
        nice = 2
    elif residual <= 5:
        nice = 5
    else:
        nice = 10
    step = nice * mag
    ticks: list[int] = []
    value = math.ceil((float(lo) - 1e-9) / step) * step
    for _ in range(100):
        if value >= float(hi) - 1e-9:
            break
        if value > float(lo) + 1e-9:
            nearest = int(round(value))
            if abs(value - nearest) < 1e-6 and float(lo) < nearest < float(hi):
                if not ticks or ticks[-1] != nearest:
                    ticks.append(nearest)
        value += step
    return ticks


def uses_numeric_indicator(xmin: float, xmax: float, ymin: float, ymax: float) -> bool:
    """True when the window is a single quadrant, including the axes.

    More than one quadrant omits the number sign, which is the rule this
    project takes from BANA tactile graphics 2022, section 6.6.2. A certified
    transcriber has not reviewed it.
    """
    crosses = (xmin < 0 < xmax) or (ymin < 0 < ymax)
    return not crosses
