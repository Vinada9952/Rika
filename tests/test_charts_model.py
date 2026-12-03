import math

import pytest

from rika.ui.charts import model
from rika.ui.theme import generate_shades, hex_color


def test_pie_angles_are_proportional_to_total():
    angles = model.pie_angles([1, 1, 2])
    assert angles == [90.0, 90.0, 180.0] and math.isclose(sum(angles), 360)
    assert model.pie_angles([50, 50]) == [180.0, 180.0]


def test_box_stats_known_values():
    w_low, q1, med, q3, w_high, outliers = model.box_stats([1, 2, 3, 4, 5, 6, 7, 8, 9, 100])
    assert (q1, med, q3) == (3, 5.5, 8)
    assert outliers == [100] and w_high == 15.5 and w_low == 1


def test_box_stats_single_value():
    assert model.box_stats([4]) == (4, 4, 4, 4, 4, [])


def test_scales():
    assert model.band_scale(3.2) == 3.5
    y_min, y_max = model.line_scale([-2, 3.5, 8])
    assert y_min == -2 and y_max > 8
    x_min, x_max = model.box_scale([1, 5])
    assert x_min <= 1 and x_max >= 5


def test_ease_toward_converges_and_stops():
    value, done = 0.0, False
    for _ in range(500):
        value, done = model.ease_toward(value, 10.0)
        if done:
            break
    assert done and value == 10.0


@pytest.mark.parametrize("kind, data", [
    ("bandChart", {"a": 1, "b": 2.5}),
    ("pieChart", {"a": 1, "b": 3}),
    ("lineChart", {"a": -1, "b": 4}),
    ("boxChart", {"a": [1, 2, 3], "b": [4]}),
])
def test_valid_data_is_accepted(kind, data):
    model.validate_chart_data(kind, data)


@pytest.mark.parametrize("kind, data", [
    ("bandChart", {}),
    ("bandChart", {"a": "1"}),
    ("bandChart", {"a": True}),
    ("bandChart", {"a": float("nan")}),
    ("bandChart", {"a": -3}),
    ("pieChart", {"a": 0, "b": 0}),
    ("pieChart", {"a": -1, "b": 5}),
    ("boxChart", {"a": []}),
    ("boxChart", {"a": [1, "x"]}),
    ("boxChart", {"a": 3}),
    ("lineChart", [1, 2]),
])
def test_invalid_data_is_rejected(kind, data):
    with pytest.raises(ValueError):
        model.validate_chart_data(kind, data)


def test_too_many_points_are_rejected():
    with pytest.raises(ValueError):
        model.validate_chart_data("bandChart", {str(i): 1 for i in range(model.MAX_POINTS + 1)})


def test_shades_and_hex():
    assert hex_color((3, 232, 252)) == "#03e8fc"
    assert hex_color((100, 100, 100), 0.5) == "#323232"
    shades = generate_shades((3, 232, 252), 4)
    assert len(shades) == 4 and len(set(shades)) == 4 and all(s.startswith("#") and len(s) == 7 for s in shades)
