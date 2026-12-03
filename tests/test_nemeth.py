"""Experimental Nemeth cell sequences.

Each test names the example it copies from The Nemeth Braille Code for
Mathematics and Science Notation 2022 (BANA), PDF Nemeth_2022_3.pdf,
fetched from https://www.brailleauthority.org/nemeth-code . Dot numbers
are Appendix D of that file. A sequence that is a composition of two
examples is labeled as a composition, not as a numbered example.

These tests do not certify the encoder. They check the cases below.
"""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from tactile_math.assemble import build
from tactile_math.braille import LETTERS, cells_for
from tactile_math.catalog import by_id
from tactile_math.nemeth import (
    BASELINE,
    DECIMAL,
    DIGITS,
    EQUALS,
    FRACTION_CLOSE,
    FRACTION_LINE,
    FRACTION_OPEN,
    MINUS,
    NUMERIC,
    PLUS,
    SUPERSCRIPT,
    nemeth_expression,
)
from tactile_math.spec import SPEC_PATH

ROOT = Path(__file__).resolve().parents[1]


def test_appendix_d_digit_and_sign_dots():
    # Appendix D items 41 through 50, 52, 53, 56, 58, 60, 61, 34, and 51.
    assert DIGITS["1"] == (2,)
    assert DIGITS["2"] == (2, 3)
    assert DIGITS["3"] == (2, 5)
    assert DIGITS["4"] == (2, 5, 6)
    assert DIGITS["5"] == (2, 6)
    assert DIGITS["6"] == (2, 3, 5)
    assert DIGITS["7"] == (2, 3, 5, 6)
    assert DIGITS["8"] == (2, 3, 6)
    assert DIGITS["9"] == (3, 5)
    assert DIGITS["0"] == (3, 5, 6)
    assert NUMERIC == (3, 4, 5, 6)
    assert MINUS == (3, 6)
    assert PLUS == (3, 4, 6)
    assert DECIMAL == (4, 6)
    assert SUPERSCRIPT == (4, 5)
    assert BASELINE == (5,)
    assert EQUALS == ((4, 6), (1, 3))
    assert FRACTION_OPEN == (1, 4, 5, 6)
    assert FRACTION_LINE == (3, 4)
    assert FRACTION_CLOSE == NUMERIC


def test_example_3_11_negative_one():
    # §3.3.1. A minus at the start takes the numeric indicator.
    assert nemeth_expression("-1") == [MINUS, NUMERIC, DIGITS["1"]]


def test_example_3_12_negative_decimal():
    assert nemeth_expression("-.3") == [MINUS, NUMERIC, DECIMAL, DIGITS["3"]]


def test_example_3_5_and_3_6_decimals():
    # Example 3-5 is .35. Example 3-6 is 3.14. One indicator for the whole numeral.
    assert nemeth_expression(".35") == [NUMERIC, DECIMAL, DIGITS["3"], DIGITS["5"]]
    assert nemeth_expression("3.14") == [NUMERIC, DIGITS["3"], DECIMAL, DIGITS["1"], DIGITS["4"]]


def test_example_3_13_plus_drops_the_indicator():
    # §3.4.1. A number unspaced after a plus sign has no numeric indicator.
    assert nemeth_expression("+3") == [PLUS, DIGITS["3"]]


def test_example_3_50_superscript_drops_the_indicator():
    assert nemeth_expression("x^2") == [LETTERS["x"], SUPERSCRIPT, DIGITS["2"]]


def test_example_3_53_operation_minus_drops_the_indicator():
    assert nemeth_expression("x-5") == [LETTERS["x"], MINUS, DIGITS["5"]]
    # Spaces in the print are not kept around a sign of operation.
    assert nemeth_expression("x - 5") == nemeth_expression("x-5")


def test_example_3_14_sum_and_equals():
    assert nemeth_expression("1+x+y=0") == [
        NUMERIC,
        DIGITS["1"],
        PLUS,
        LETTERS["x"],
        PLUS,
        LETTERS["y"],
        tuple(),
        *EQUALS,
        tuple(),
        NUMERIC,
        DIGITS["0"],
    ]


def test_example_3_25_zero_equals_x():
    assert nemeth_expression("0=x") == [NUMERIC, DIGITS["0"], tuple(), *EQUALS, tuple(), LETTERS["x"]]


def test_example_3_15_coefficient_and_function():
    # The space in "2 sin" is removed. The space before x is kept.
    assert nemeth_expression("y=2 sin x") == [
        LETTERS["y"],
        tuple(),
        *EQUALS,
        tuple(),
        NUMERIC,
        DIGITS["2"],
        LETTERS["s"],
        LETTERS["i"],
        LETTERS["n"],
        tuple(),
        LETTERS["x"],
    ]


def test_example_3_19_and_10_14_sin():
    assert nemeth_expression("sin 1") == [
        LETTERS["s"],
        LETTERS["i"],
        LETTERS["n"],
        tuple(),
        NUMERIC,
        DIGITS["1"],
    ]
    # Example 10-14.
    assert nemeth_expression("sin x") == [
        LETTERS["s"],
        LETTERS["i"],
        LETTERS["n"],
        tuple(),
        LETTERS["x"],
    ]


def test_example_13_1_and_3_51_fractions():
    # Example 13-1, one third, horizontal fraction. No numeric indicator inside.
    assert nemeth_expression("1/3") == [
        FRACTION_OPEN,
        DIGITS["1"],
        FRACTION_LINE,
        DIGITS["3"],
        FRACTION_CLOSE,
    ]
    # Example 3-51.
    assert nemeth_expression("3/x") == [
        FRACTION_OPEN,
        DIGITS["3"],
        FRACTION_LINE,
        LETTERS["x"],
        FRACTION_CLOSE,
    ]


def test_example_14_64_superscript_then_baseline():
    assert nemeth_expression("x^2+1") == [
        LETTERS["x"],
        SUPERSCRIPT,
        DIGITS["2"],
        BASELINE,
        PLUS,
        DIGITS["1"],
    ]


def test_example_3_84_minus_after_equals():
    # The published example is (a = 1, b = 2, c = -4). This checks the c = -4
    # portion: minus after a space, so the indicator returns (§3.3.1).
    assert nemeth_expression("c=-4") == [
        LETTERS["c"],
        tuple(),
        *EQUALS,
        tuple(),
        MINUS,
        NUMERIC,
        DIGITS["4"],
    ]


def test_y_equals_x_squared_is_a_composition():
    # Not one numbered example. Spacing of equals is example 3-15. x^2 is example 3-50.
    assert nemeth_expression("y = x^2") == [
        LETTERS["y"],
        tuple(),
        *EQUALS,
        tuple(),
        LETTERS["x"],
        SUPERSCRIPT,
        DIGITS["2"],
    ]
    assert cells_for("y = x^2", "expression", code="nemeth") == nemeth_expression("y = x^2")


def test_fraction_64_over_3_uses_the_13_1_pattern():
    # 64/3 is not a numbered example. It is example 13-1's indicators with the
    # Appendix D digits, and no numeric indicator (§3.4.1).
    assert nemeth_expression("64/3") == [
        FRACTION_OPEN,
        DIGITS["6"],
        DIGITS["4"],
        FRACTION_LINE,
        DIGITS["3"],
        FRACTION_CLOSE,
    ]


def test_default_code_stays_ueb():
    ueb = cells_for("-2", "number", numeric_indicator=False)
    assert ueb == [MINUS, LETTERS["b"]]
    nemeth = cells_for("-2", "number", numeric_indicator=False, code="nemeth")
    assert nemeth == [MINUS, NUMERIC, DIGITS["2"]]
    assert ueb != nemeth


def test_refuses_what_it_does_not_implement():
    with pytest.raises(ValueError):
        nemeth_expression("sin(x)")
    with pytest.raises(ValueError):
        nemeth_expression("-1/3")
    with pytest.raises(ValueError):
        cells_for("1", "number", code="morse")


def test_nemeth_changes_linear_tick_cells_and_keeps_the_word_title():
    ueb = build(by_id("linear"))
    nem = build({**by_id("linear"), "braille_code": "nemeth"})
    assert ueb.meta["placed_labels"][0] == "title"
    assert nem.meta["placed_labels"][0] == "title"
    assert [(d["dot"], d["cell"]) for d in ueb.dots[:4]] == [(d["dot"], d["cell"]) for d in nem.dots[:4]]
    assert [d["dot"] for d in ueb.dots] != [d["dot"] for d in nem.dots]
    assert nem.meta["braille_code"] == "nemeth"
    assert "braille_code" not in ueb.meta


def test_browser_encoder_matches_these_examples():
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    raw = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    assert raw["braille_code"] == "ueb"
    assert raw["nemeth"]["digits"]["1"] == list(DIGITS["1"])
    assert raw["nemeth"]["equals"] == [list(EQUALS[0]), list(EQUALS[1])]
    cases = [
        "-1",
        "-.3",
        "3.14",
        "+3",
        "x^2",
        "x-5",
        "1+x+y=0",
        "y=2 sin x",
        "sin x",
        "sin 1",
        "1/3",
        "3/x",
        "x^2+1",
        "0=x",
        "y = x^2",
        "64/3",
        "c=-4",
    ]
    completed = subprocess.run(
        [node, str(ROOT / "site" / "parity.mjs"), "nemeth", json.dumps(cases)],
        check=True,
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    got = json.loads(completed.stdout)
    expect = [[list(cell) for cell in nemeth_expression(text)] for text in cases]
    assert got == expect
