"""Experimental Nemeth transcription for the labels these plates use.

This is not a certified transcription. It covers the cases the generator
actually needs: freestanding numbers (including a leading minus and a
decimal point), the four operations and the equals sign in a simple
expression, a superscript on one item, a simple horizontal fraction, and
the abbreviated function names sin, cos, tan, log, ln, and exp. It does
not emit the UEB opening or closing Nemeth indicators, because a plate
label is not a Nemeth passage inside a UEB sentence. A transcriber may
want those indicators. See docs/DESIGN.md.

The source is The Nemeth Braille Code for Mathematics and Science
Notation 2022, Braille Authority of North America, PDF file
Nemeth_2022_3.pdf (the edition the BANA Nemeth page described, when
fetched, as updated April 2025):

https://www.brailleauthority.org/nemeth-code
https://www.brailleauthority.org/sites/default/files/2025-01/Nemeth_2022_3.pdf

Dot numbers below are from Appendix D of that file. Example numbers are
from the rules cited on each constant and in tests/test_nemeth.py.
Correctness is claimed only for those tests.
"""

from __future__ import annotations

from .braille import LETTERS

# Appendix D. Nemeth digits occupy the lower part of the cell (Rule 3,
# §3.1.2). The index gives the dots: 1 is dot 2, 2 is dots 2-3, and so on.
DIGITS: dict[str, tuple[int, ...]] = {
    "1": (2,),
    "2": (2, 3),
    "3": (2, 5),
    "4": (2, 5, 6),
    "5": (2, 6),
    "6": (2, 3, 5),
    "7": (2, 3, 5, 6),
    "8": (2, 3, 6),
    "9": (3, 5),
    "0": (3, 5, 6),
}

# Appendix D item 53, dots 3-4-5-6. Also the closing simple-fraction indicator.
NUMERIC: tuple[int, ...] = (3, 4, 5, 6)
# Appendix D item 56, dots 3-6. Hyphen and regular minus are this cell.
MINUS: tuple[int, ...] = (3, 6)
# Appendix D item 52, dots 3-4-6.
PLUS: tuple[int, ...] = (3, 4, 6)
# Appendix D item 61, dots 4-6. American decimal point.
DECIMAL: tuple[int, ...] = (4, 6)
# Appendix D item 58, dots 4-5.
SUPERSCRIPT: tuple[int, ...] = (4, 5)
# Appendix D item 60, dot 5. The baseline indicator is written " in the code's ASCII.
BASELINE: tuple[int, ...] = (5,)
# Appendix D item 61, ".k": dots 4-6, then dots 1-3. Two cells.
EQUALS: tuple[tuple[int, ...], tuple[int, ...]] = ((4, 6), (1, 3))
# Appendix D item 34, dots 1-4-5-6.
FRACTION_OPEN: tuple[int, ...] = (1, 4, 5, 6)
# Appendix D item 51, dots 3-4. Horizontal simple fraction line.
FRACTION_LINE: tuple[int, ...] = (3, 4)
FRACTION_CLOSE: tuple[int, ...] = NUMERIC

# Appendix D lists these as abbreviated function names. Spacing follows the
# sin examples (3-15, 3-19, 10-14), not a separate example for each name.
FUNCTIONS = ("sin", "cos", "tan", "log", "ln", "exp")

# Contexts that take a numeric indicator. "after_minus" is §3.3.1: a minus
# at the start of a line or after a space still takes the indicator.
_INDICATOR = frozenset({"start", "after_space", "after_minus"})


def signs_for_spec() -> dict:
    """JSON-ready copy. ``tactile-math generate`` writes this into spec.json."""
    return {
        "digits": {digit: list(dots) for digit, dots in DIGITS.items()},
        "numeric": list(NUMERIC),
        "minus": list(MINUS),
        "plus": list(PLUS),
        "decimal": list(DECIMAL),
        "superscript": list(SUPERSCRIPT),
        "baseline": list(BASELINE),
        "equals": [list(cell) for cell in EQUALS],
        "fraction_open": list(FRACTION_OPEN),
        "fraction_line": list(FRACTION_LINE),
        "fraction_close": list(FRACTION_CLOSE),
        "functions": list(FUNCTIONS),
    }


def nemeth_expression(text: str) -> list[tuple[int, ...]]:
    """Encode one simple expression. Raises ValueError if it is outside the subset."""
    tokens = _tokenize(text)
    if not tokens:
        raise ValueError("empty Nemeth expression")
    cells, index, _level = _parse_sum(tokens, 0, "start")
    if index < len(tokens) and tokens[index][0] == "equals":
        cells.append(tuple())
        cells.extend(EQUALS)
        cells.append(tuple())
        more, index, _level = _parse_sum(tokens, index + 1, "after_space")
        cells.extend(more)
    if index != len(tokens):
        raise ValueError(f"could not encode the rest of {text!r} as Nemeth")
    return cells


def _tokenize(text: str) -> list[tuple[str, str]]:
    raw = text.strip()
    if not raw:
        return []
    out: list[tuple[str, str]] = []
    i = 0
    while i < len(raw):
        ch = raw[i]
        if ch.isspace():
            i += 1
            continue
        if ch in "+-^=/()":
            kind = {
                "+": "plus",
                "-": "minus",
                "^": "super",
                "=": "equals",
                "/": "slash",
                "(": "lparen",
                ")": "rparen",
            }[ch]
            out.append((kind, ch))
            i += 1
            continue
        if ch.isdigit() or (ch == "." and i + 1 < len(raw) and raw[i + 1].isdigit()):
            j = i
            if raw[j] == ".":
                j += 1
            while j < len(raw) and raw[j].isdigit():
                j += 1
            if j < len(raw) and raw[j] == "." and (j + 1 >= len(raw) or not raw[j + 1].isdigit()):
                raise ValueError(f"trailing decimal in {text!r}")
            if j < len(raw) and raw[j] == ".":
                j += 1
                while j < len(raw) and raw[j].isdigit():
                    j += 1
            out.append(("number", raw[i:j]))
            i = j
            continue
        if ch.isalpha():
            j = i + 1
            while j < len(raw) and raw[j].isalpha():
                j += 1
            word = raw[i:j].lower()
            if word in FUNCTIONS:
                out.append(("func", word))
            elif len(word) == 1:
                out.append(("letter", word))
            else:
                raise ValueError(f"no Nemeth rule is implemented for {word!r}")
            i = j
            continue
        raise ValueError(f"cannot encode {ch!r} in the experimental Nemeth subset")
    return out


def _emit_number(lexeme: str, context: str) -> list[tuple[int, ...]]:
    cells: list[tuple[int, ...]] = []
    if context in _INDICATOR:
        cells.append(NUMERIC)
    body = lexeme
    if body.startswith("."):
        cells.append(DECIMAL)
        body = body[1:]
        for digit in body:
            cells.append(DIGITS[digit])
        return cells
    if "." in body:
        whole, frac = body.split(".", 1)
        for digit in whole:
            cells.append(DIGITS[digit])
        cells.append(DECIMAL)
        for digit in frac:
            cells.append(DIGITS[digit])
        return cells
    for digit in body:
        cells.append(DIGITS[digit])
    return cells


def _letter_cells(name: str) -> list[tuple[int, ...]]:
    return [LETTERS[ch] for ch in name]


def _parse_sum(tokens, index, context):
    cells: list[tuple[int, ...]] = []
    if index < len(tokens) and tokens[index][0] in ("plus", "minus"):
        kind = tokens[index][0]
        index += 1
        if kind == "minus" and context in ("start", "after_space"):
            cells.append(MINUS)
            term, index, level = _parse_term(tokens, index, "after_minus")
        elif kind == "plus" and context in ("start", "after_space"):
            # §3.4.1 example 3-13: a plus sign cancels the numeric indicator.
            cells.append(PLUS)
            term, index, level = _parse_term(tokens, index, "unspaced")
        else:
            raise ValueError("a sign in the middle of an expression was read as a leading sign")
        cells.extend(term)
    else:
        term, index, level = _parse_term(tokens, index, context)
        cells.extend(term)
    while index < len(tokens) and tokens[index][0] in ("plus", "minus"):
        if level == "super":
            # Example 14-64: the baseline indicator ends the superscript before +.
            cells.append(BASELINE)
            level = "base"
        cells.append(PLUS if tokens[index][0] == "plus" else MINUS)
        index += 1
        term, index, level = _parse_term(tokens, index, "unspaced")
        cells.extend(term)
    return cells, index, level


def _parse_term(tokens, index, context):
    if index >= len(tokens):
        raise ValueError("expression ended early")
    kind = tokens[index][0]
    # Example 3-15 writes "#2sin x": the space in "2 sin" is not kept.
    if kind == "number" and _next_kind(tokens, index + 1) == "func":
        cells = _emit_number(tokens[index][1], context)
        index += 1
        return _parse_called(tokens, index, cells)
    return _parse_factor(tokens, index, context)


def _next_kind(tokens, index):
    if index < len(tokens):
        return tokens[index][0]
    return ""


def _parse_called(tokens, index, cells):
    """A function name, then its argument. ``cells`` already holds any coefficient."""
    if index >= len(tokens) or tokens[index][0] != "func":
        raise ValueError("expected a function name")
    cells = list(cells)
    cells.extend(_letter_cells(tokens[index][1]))
    index += 1
    if index >= len(tokens):
        raise ValueError("a function name needs an argument in this subset")
    kind, lexeme = tokens[index]
    if kind == "letter":
        cells.append(tuple())
        cells.extend(_letter_cells(lexeme))
        return cells, index + 1, "base"
    if kind == "number":
        # Example 3-19: "sin 1" is "sin #1". The space puts the indicator back.
        cells.append(tuple())
        cells.extend(_emit_number(lexeme, "after_space"))
        return cells, index + 1, "base"
    if kind == "lparen":
        raise ValueError("parentheses after a function name are outside this subset; write 'sin x'")
    raise ValueError("a function argument must be a letter or a number in this subset")


def _parse_factor(tokens, index, context):
    cells, index, level = _parse_primary(tokens, index, context)
    if index < len(tokens) and tokens[index][0] == "super":
        cells.append(SUPERSCRIPT)
        exp, index, _exp_level = _parse_primary(tokens, index + 1, "unspaced")
        cells.extend(exp)
        level = "super"
    return cells, index, level


def _parse_primary(tokens, index, context):
    if index >= len(tokens):
        raise ValueError("expression ended early")
    kind, lexeme = tokens[index]
    if kind in ("number", "letter") and _next_kind(tokens, index + 1) == "slash":
        # No published example in the tested set puts a sign directly against a
        # fraction, and §3.3.1 and §3.4.1 would have to be combined. Refuse it.
        if context == "after_minus":
            raise ValueError("a minus directly before a fraction is outside this subset")
        return _parse_fraction(tokens, index, context)
    if kind == "number":
        return _emit_number(lexeme, context), index + 1, "base"
    if kind == "letter":
        return _letter_cells(lexeme), index + 1, "base"
    if kind == "func":
        return _parse_called(tokens, index, [])
    raise ValueError(f"cannot start an expression item with {kind}")


def _parse_fraction(tokens, index, context):
    """Simple horizontal fraction. Examples 13-1 and 3-51.

    A fraction indicator is a symbol, so §3.4.1 drops the numeric indicator
    on a numeral inside the fraction. ``context`` is accepted so a fraction
    that itself follows a space does not gain a second indicator: the
    opening indicator is the signal.
    """
    del context
    cells = [FRACTION_OPEN]
    cells.extend(_fraction_part(tokens[index]))
    if tokens[index + 1][0] != "slash":
        raise ValueError("expected a fraction line")
    cells.append(FRACTION_LINE)
    cells.extend(_fraction_part(tokens[index + 2]))
    cells.append(FRACTION_CLOSE)
    return cells, index + 3, "base"


def _fraction_part(token) -> list[tuple[int, ...]]:
    kind, lexeme = token
    if kind == "number":
        if not lexeme.isdigit():
            raise ValueError("a decimal inside a fraction is outside this subset")
        return [DIGITS[digit] for digit in lexeme]
    if kind == "letter":
        return _letter_cells(lexeme)
    raise ValueError("a simple fraction part must be a whole number or one letter")
