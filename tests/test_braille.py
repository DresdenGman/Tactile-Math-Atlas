"""Grade 1 letters and the spacing constants."""

import math

import pytest

from tactile_math.braille import LETTERS, cells_for, layout_cells
from tactile_math.spec import SPEC


def test_alphabet_spots():
    assert LETTERS["a"] == (1,)
    assert LETTERS["b"] == (1, 2)
    assert LETTERS["c"] == (1, 4)
    assert LETTERS["d"] == (1, 4, 5)
    assert LETTERS["e"] == (1, 5)
    assert LETTERS["k"] == (1, 3)
    assert LETTERS["l"] == (1, 2, 3)
    assert LETTERS["w"] == (2, 4, 5, 6)
    assert LETTERS["x"] == (1, 3, 4, 6)
    assert LETTERS["z"] == (1, 3, 5, 6)
    assert set(LETTERS) == set("abcdefghijklmnopqrstuvwxyz")


def test_digits_and_signs():
    # 1 is a, 0 is j, and the number sign is dots 3-4-5-6.
    cells = cells_for("10", "number", numeric_indicator=True)
    assert cells[0] == (3, 4, 5, 6)
    assert cells[1] == LETTERS["a"]
    assert cells[2] == LETTERS["j"]
    negative = cells_for("-2", "number", numeric_indicator=False)
    assert negative[0] == (3, 6)
    assert negative[1] == LETTERS["b"]
    axis = cells_for("x", "letter", False)
    assert axis[0] == (6,)
    assert axis[1] == LETTERS["x"]


def test_spacing_is_inside_the_signage_ranges():
    # ADA 2010 section 703.3.1 / BANA signage guideline 5.2.
    assert 1.5 <= SPEC["dot_diameter"] <= 1.6
    assert 0.6 <= SPEC["dot_height"] <= 0.9
    assert 2.3 <= SPEC["dot_spacing"] <= 2.5
    assert 6.1 <= SPEC["cell_spacing"] <= 7.6
    assert 10.0 <= SPEC["line_spacing"] <= 10.2


def test_layout_distances():
    dots = layout_cells(cells_for("ab", "word"), 0.0, 10.0)
    by_cell = {}
    for dot in dots:
        by_cell.setdefault(dot["cell"], {})[dot["dot"]] = dot
    b1, b2 = by_cell[1][1], by_cell[1][2]
    assert math.dist((b1["x"], b1["y"]), (b2["x"], b2["y"])) == pytest.approx(SPEC["dot_spacing"])
    a1 = by_cell[0][1]
    assert math.dist((a1["x"], a1["y"]), (b1["x"], b1["y"])) == pytest.approx(SPEC["cell_spacing"])
