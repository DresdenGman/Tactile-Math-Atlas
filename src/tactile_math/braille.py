"""Grade 1 Unified English Braille, uncontracted, plus an experimental Nemeth path.

The dot patterns for the letters, the capital sign, the numeric indicator,
and the hyphen are the standard UEB patterns (ICEB, The Rules of Unified
English Braille). This is not a certified transcription. See docs/DESIGN.md
for the choices that still need a transcriber: no grade-1 passage indicator,
lowercase titles, and the graph-axis numeric rules from BANA 2022.

``code="nemeth"`` is opt-in. The default remains UEB. Nemeth rules and the
examples the tests copy are in ``nemeth.py``.
"""

from __future__ import annotations

from .spec import SPEC

# Dots numbered
# 1 4
# 2 5
# 3 6
LETTERS: dict[str, tuple[int, ...]] = {
    "a": (1,),
    "b": (1, 2),
    "c": (1, 4),
    "d": (1, 4, 5),
    "e": (1, 5),
    "f": (1, 2, 4),
    "g": (1, 2, 4, 5),
    "h": (1, 2, 5),
    "i": (2, 4),
    "j": (2, 4, 5),
    "k": (1, 3),
    "l": (1, 2, 3),
    "m": (1, 3, 4),
    "n": (1, 3, 4, 5),
    "o": (1, 3, 5),
    "p": (1, 2, 3, 4),
    "q": (1, 2, 3, 4, 5),
    "r": (1, 2, 3, 5),
    "s": (2, 3, 4),
    "t": (2, 3, 4, 5),
    "u": (1, 3, 6),
    "v": (1, 2, 3, 6),
    "w": (2, 4, 5, 6),
    "x": (1, 3, 4, 6),
    "y": (1, 3, 4, 5, 6),
    "z": (1, 3, 5, 6),
}

CAPITAL = (6,)
GRADE1 = (5, 6)
NUMERIC = (3, 4, 5, 6)
HYPHEN = (3, 6)  # UEB hyphen; used as the graph minus. See DESIGN.md.

# 0 is j, 1 is a, ... 9 is i.
_DIGIT = "jabcdefghi"


def digit_cell(d: str) -> tuple[int, ...]:
    if d not in "0123456789":
        raise ValueError(f"not a digit: {d!r}")
    return LETTERS[_DIGIT[int(d)]]


def cells_for(
    text: str,
    mode: str,
    numeric_indicator: bool = False,
    code: str = "ueb",
) -> list[tuple[int, ...]]:
    """Return one tuple of dot numbers per cell. An empty tuple is a space.

    ``code`` is ``ueb`` (the default, Grade 1) or ``nemeth``. Nemeth is
    experimental. On a Nemeth number, the UEB ``numeric_indicator`` flag is
    not used: Rule 3 of the Nemeth Code decides.
    """
    if code not in ("ueb", "nemeth"):
        raise ValueError(f"braille code must be ueb or nemeth, got {code!r}")
    if code == "nemeth" and mode in ("number", "expression"):
        from .nemeth import nemeth_expression

        return nemeth_expression(text)
    if code == "nemeth" and mode not in ("word", "letter"):
        raise ValueError(f"Nemeth mode {mode!r} is not implemented")
    if mode == "word":
        out: list[tuple[int, ...]] = []
        for ch in text:
            if ch == " ":
                out.append(tuple())
            elif ch == "-":
                out.append(HYPHEN)
            elif ch.lower() in LETTERS:
                out.append(LETTERS[ch.lower()])
            else:
                raise ValueError(f"cannot encode {ch!r} in a grade-1 word")
        return out
    if mode == "letter":
        if len(text) != 1 or text.lower() not in LETTERS:
            raise ValueError(f"axis letter must be one a-z character, got {text!r}")
        # Capitalized, so BANA's grade-1 indicator is not added.
        return [CAPITAL, LETTERS[text.lower()]]
    if mode == "number":
        raw = text.strip()
        out = []
        if raw.startswith("-"):
            out.append(HYPHEN)
            raw = raw[1:]
        if not raw.isdigit():
            raise ValueError(f"not an integer label: {text!r}")
        if numeric_indicator:
            out.append(NUMERIC)
        for d in raw:
            out.append(digit_cell(d))
        return out
    raise ValueError(f"unknown braille mode {mode!r}")


def layout_cells(
    cells: list[tuple[int, ...]],
    origin_x: float,
    dot1_y: float,
) -> list[dict]:
    """Place cells. ``dot1_y`` is the center of dot 1, the top of the cell.

    Returns a list of {x, y, cell, dot} in plate millimeters.
    """
    sp = SPEC["dot_spacing"]
    pitch = SPEC["cell_spacing"]
    # dot number -> (dx, dy) with +y up, dot 1 at the top.
    offset = {
        1: (0.0, 0.0),
        2: (0.0, -sp),
        3: (0.0, -2 * sp),
        4: (sp, 0.0),
        5: (sp, -sp),
        6: (sp, -2 * sp),
    }
    dots = []
    for i, cell in enumerate(cells):
        x0 = origin_x + i * pitch
        for n in cell:
            dx, dy = offset[n]
            dots.append({"x": x0 + dx, "y": dot1_y + dy, "cell": i, "dot": n})
    return dots


def ink_bounds(dots: list[dict]) -> tuple[float, float, float, float] | None:
    if not dots:
        return None
    r = SPEC["dot_diameter"] / 2
    xs = [d["x"] for d in dots]
    ys = [d["y"] for d in dots]
    return (min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r)


def cell_width(n_cells: int) -> float:
    if n_cells <= 0:
        return 0.0
    return (n_cells - 1) * SPEC["cell_spacing"] + SPEC["dot_spacing"] + SPEC["dot_diameter"]
