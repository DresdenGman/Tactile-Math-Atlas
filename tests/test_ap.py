"""Math and mesh checks for the AP plates.

The convolution and the least-squares line are exact. The mesh checks are
the generator's manifold status, the bounding box, and where the title landed.
They are not a print and not a reading by a student.
"""

from fractions import Fraction

import numpy as np
import pytest

from tactile_math.ap_math import (
    POP_DENOM,
    POP_WEIGHTS,
    SCATTER_X,
    SCATTER_Y,
    binned_mean,
    integral_x2,
    least_squares,
    population_mean,
    population_variance,
    riemann_heights,
    sampling_moments,
    sum_counts,
)
from tactile_math.assemble import build
from tactile_math.catalog import MODELS, by_id
from tactile_math.spec import SPEC

AP_IDS = [
    "integral",
    "riemann_left",
    "riemann_right",
    "riemann_mid",
    "polar_cardioid",
    "polar_rose",
    "parametric",
    "scatter",
    "clt_pop",
    "clt_n1",
    "clt_n5",
    "clt_n30",
]


def test_integral_and_riemann_sums_are_exact():
    assert integral_x2(0, 4) == Fraction(64, 3)
    assert riemann_heights("left")["sum_exact"] == "14"
    assert riemann_heights("right")["sum_exact"] == "30"
    assert riemann_heights("mid")["sum_exact"] == "21"
    assert riemann_heights("left")["heights"] == [0, 1, 4, 9]
    assert riemann_heights("right")["heights"] == [1, 4, 9, 16]
    assert riemann_heights("mid")["heights"] == [0.25, 2.25, 6.25, 12.25]


def test_scatter_line_is_exactly_y_equals_x_plus_one():
    fit = least_squares()
    assert fit["synthetic"] is True
    assert list(zip(SCATTER_X, SCATTER_Y)) == [
        (1, 3),
        (2, 2),
        (3, 3),
        (4, 6),
        (5, 7),
        (6, 6),
        (7, 7),
        (8, 10),
    ]
    assert fit["slope_exact"] == "1"
    assert fit["intercept_exact"] == "1"


def test_sampling_distributions_match_the_population_moments():
    assert sum(POP_WEIGHTS) == POP_DENOM
    assert population_mean() == Fraction(21, 20)
    assert population_variance() == Fraction(579, 400)
    previous = None
    for n in (1, 5, 30):
        moments = sampling_moments(n)
        assert sum(sum_counts(n)) == POP_DENOM ** n
        assert moments["mean"] == population_mean()
        assert moments["variance"] == population_variance() / n
        if previous is not None:
            assert moments["variance"] < previous
        previous = moments["variance"]
    # n = 1 is the population. The binned plates drop only tiny tails.
    bins = binned_mean(30)
    assert bins
    assert sum(Fraction(row["probability_exact"]) for row in bins) > Fraction(99, 100)


@pytest.mark.parametrize("model_id", AP_IDS)
def test_ap_plate_is_a_solid_with_its_title(model_id):
    model = build(by_id(model_id))
    assert str(model.manifold.status()).endswith("NoError")
    assert model.manifold.volume() > 1000
    bb = model.manifold.bounding_box()
    assert bb[3] - bb[0] <= SPEC["bed_max"]
    assert bb[4] - bb[1] <= SPEC["bed_max"]
    assert bb[5] - bb[2] <= SPEC["height_max"]
    assert "title" in model.meta["placed_labels"]
    assert model.meta.get("ap_unit")
    for dot in model.dots:
        assert 2.0 < dot["x"] < SPEC["plate_w"] + 8
        assert 2.0 < dot["y"] < SPEC["plate_d"] - 1
        assert dot["h"] == SPEC["dot_height"]
        assert dot["d"] == SPEC["dot_diameter"]


def test_integral_stipple_and_riemann_rectangles():
    area = build(by_id("integral"))
    assert area.meta["area_exact"] == "64/3"
    assert area.meta["stipple_count"] >= 8
    assert "stipple" in area.meta["textures"]
    assert "cord" in area.meta["textures"]
    right = build(by_id("riemann_right"))
    assert right.meta["riemann"]["sum_exact"] == "30"
    assert right.meta["rectangles"] == 4
    assert "rect" in right.meta["textures"]
    assert "cord" in right.meta["textures"]


def test_polar_samples_and_parametric_direction():
    card = build(by_id("polar_cardioid"))
    assert card.meta["r_at"]["0"] == pytest.approx(2.0)
    assert card.meta["r_at"]["pi/2"] == pytest.approx(1.0)
    assert card.meta["r_at"]["pi"] == pytest.approx(0.0)
    rose = build(by_id("polar_rose"))
    assert rose.meta["r_at"]["0"] == pytest.approx(1.0)
    assert rose.meta["r_at"]["pi/2"] == pytest.approx(-1.0)
    assert rose.meta["r_at"]["pi"] == pytest.approx(1.0)
    para = build(by_id("parametric"))
    assert para.meta["arrows"][0]["dx"] == pytest.approx(-0.7071, abs=1e-3)
    assert para.meta["arrows"][0]["dy"] == pytest.approx(0.7071, abs=1e-3)
    assert "start" in para.meta["placed_labels"]
    assert "bead" in "".join(para.meta["textures"]) or "beads" in para.meta["textures"]


def test_scatter_plate_says_the_points_are_made_up():
    model = build(by_id("scatter"))
    assert model.meta["scatter"]["synthetic"] is True
    assert model.meta["scatter"]["line"] == "y = x + 1"
    assert model.meta["scatter"]["slope_exact"] == "1"
    assert "made-up" in model.meta["placed_labels"]
    assert "point" in model.meta["textures"]
    assert "hatch" in model.meta["textures"]


def test_clt_plates_share_the_mean():
    pop = build(by_id("clt_pop"))
    n1 = build(by_id("clt_n1"))
    n30 = build(by_id("clt_n30"))
    assert pop.meta["histogram"]["mean_exact"] == "21/20"
    assert n1.meta["histogram"]["probabilities"] == pop.meta["histogram"]["probabilities"]
    assert n30.meta["histogram"]["sample_mean_exact"] == "21/20"
    assert n30.meta["histogram"]["method"].startswith("exact integer convolution")
    # The n=30 mound is narrower than the population: fewer occupied positions
    # would be wrong to require, because binning differs. The variance is.
    assert Fraction(n30.meta["histogram"]["sample_variance_exact"]) < Fraction(pop.meta["histogram"]["variance_exact"])


def test_area_reaches_the_thin_end_and_rectangles_stay_apart():
    area = build(by_id("integral"))
    lo, hi = area.meta["stipple_x_math"]
    assert lo < 0.5
    assert hi > 3.5
    assert "area-key" in area.meta["placed_labels"]
    for model_id in ("riemann_left", "riemann_right", "riemann_mid"):
        geoms = build(by_id(model_id)).meta["rectangle_geometry"]
        assert len(geoms) == 4
        assert all(row["width_mm"] >= 6 for row in geoms)
        assert all(row["gap_mm"] >= 2 for row in geoms)
        lengths = [row["length_mm"] for row in geoms]
        assert all(b - a >= 2.5 for a, b in zip(lengths, lengths[1:]))
    left_geoms = build(by_id("riemann_left")).meta["rectangle_geometry"]
    assert left_geoms[0]["kind"] == "zero-marker"
    assert left_geoms[0]["length_mm"] >= 7


def test_sampling_bars_share_one_scale_and_change_shape():
    scales = []
    counts = []
    for model_id in ("clt_pop", "clt_n1", "clt_n5", "clt_n30"):
        hist = build(by_id(model_id)).meta["histogram"]
        scales.append(hist["mm_per_probability"])
        counts.append(len(hist["probabilities"]))
        assert hist["bar_gap_mm"] >= 2
        assert hist["bar_width_mm"] >= 2
        assert len(set(hist["bar_lengths_mm"])) > 1
        order = sorted(range(len(hist["probabilities"])), key=lambda i: hist["probabilities"][i])
        lengths = [hist["bar_lengths_mm"][i] for i in order]
        assert lengths == sorted(lengths)
    assert scales[0] == scales[1] == scales[2] == scales[3]
    assert counts[3] >= 5
    for model_id in ("clt_pop", "clt_n1"):
        hist = build(by_id(model_id)).meta["histogram"]
        assert min(hist["bar_widths_mm"]) >= 6
    for model_id in ("clt_n5", "clt_n30"):
        hist = build(by_id(model_id)).meta["histogram"]
        assert len(hist["bar_widths_mm"]) == len(hist["probabilities"])
    for model_id in ("clt_pop", "clt_n1", "clt_n5", "clt_n30"):
        meta = build(by_id(model_id)).meta
        # Bins are centered on multiples of 1/5, so a value of 1 is on the 1 tick.
        assert all(abs(c * 5 - round(c * 5)) < 1e-9 for c in meta["histogram"]["centers"])
        assert "bin-4" in meta["placed_labels"]
    assert build(by_id("clt_n1")).meta["histogram"]["centers"] == [0.0, 1.0, 2.0, 3.0, 4.0]
    card = build(by_id("polar_cardioid"))
    assert "grid" in card.meta["textures"]
    assert "cord" in card.meta["textures"]


def _label_boxes(monkeypatch, model_id):
    """Build a plate and return each placed braille label's ink box by name."""
    from tactile_math import assemble

    boxes = {}
    original = assemble.Plate._commit_dots

    def record(self, dots, bounds, name):
        boxes[name] = tuple(bounds)
        return original(self, dots, bounds, name)

    monkeypatch.setattr(assemble.Plate, "_commit_dots", record)
    return build(by_id(model_id)), boxes


@pytest.mark.parametrize("model_id", ["polar_cardioid", "polar_rose"])
def test_polar_angle_numbers_sit_past_their_own_spoke(monkeypatch, model_id):
    model, boxes = _label_boxes(monkeypatch, model_id)
    assert {"angle-0", "angle-180"} <= set(model.meta["placed_labels"])
    pole = [p for p in model.plan if p[0] == "dot" and abs(p[3] - 2.55) < 1e-9]
    assert len(pole) == 1
    pole_x = pole[0][1]
    for name in ("angle-90", "angle-270"):
        if name in boxes:
            # Straddles its own (vertical) spoke, not a diagonal neighbor.
            assert boxes[name][0] < pole_x < boxes[name][2]
        else:
            assert name in model.meta["dropped_labels"]


def test_start_label_is_nearer_the_bead_than_any_arrow(monkeypatch):
    model, boxes = _label_boxes(monkeypatch, "parametric")
    box = boxes["start"]
    beads = [p for p in model.plan if p[0] == "dot" and abs(p[3] - 1.7) < 1e-9]
    assert len(beads) == 1
    bead = np.array(beads[0][1:3])

    def gap(point):
        dx = max(box[0] - point[0], 0.0, point[0] - box[2])
        dy = max(box[1] - point[1], 0.0, point[1] - box[3])
        return float(np.hypot(dx, dy))

    # The four direction arrows are 5.2 mm long; the axis arrowheads are 7.2 mm.
    arrows = [np.asarray(p[1]) for p in model.plan if p[0] == "line" and p[2] == "arrow"]
    direction = [a for a in arrows if np.linalg.norm(a[1] - a[0]) < 6.0]
    assert len(direction) == 4
    assert gap(bead) < min(min(gap(a[0]), gap(a[1])) for a in direction)


def test_course_strings_name_the_ced_units():
    units = {spec["id"]: spec["ap_unit"] for spec in MODELS if spec.get("ap_unit")}
    assert "Unit 6" in units["integral"]
    assert "6.2" in units["riemann_left"]
    assert "Unit 9" in units["polar_cardioid"]
    assert "9.1" in units["parametric"]
    assert "5.5" in units["scatter"]
    assert "2.12" in units["clt_n30"]


@pytest.mark.parametrize("model_id", ["riemann_left", "riemann_mid", "riemann_right"])
def test_y_axis_letter_retry_keeps_the_tick_numbers(model_id):
    # The first spot beside the arrowhead runs past the top edge on these
    # plates; the retry after the ticks places the letter without taking a
    # tick number's place.
    meta = build(by_id(model_id)).meta
    assert "axis-y" in meta["placed_labels"]
    assert {"y:4", "y:8", "y:16"} <= set(meta["placed_labels"])
    assert len(meta["placed_labels"]) == len(set(meta["placed_labels"]))
    assert not set(meta["placed_labels"]) & set(meta["dropped_labels"])
