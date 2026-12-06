"""An obstacle's Target Size (6E2 p.51), and the one way it is reached.

6E2 p.170: how easy an object is to hit depends on its size; a human-sized
object is DCV 3 and other sizes take the Target Size modifiers of 6E2 p.51
(+2 to the attacker's OCV per doubling past 2m human size, -2 per halving,
"and so on"). RULING F13 (controller, 2026-12-06): between p.51's rows the
scale must reproduce the book's own sized examples, the Vehicle Size Table
(6E2 p.187, its OCV+ derived from Target Size per 6E2 p.186) and the typical
automobile (6E2 p.59), and still give p.51's printed multiples.
"""
import math

import pytest

from kirby_terrain import (
    HUMAN_SIZE_M,
    TARGET_SIZE_NAMES,
    Point,
    Polygon,
    Segment,
    TargetSize,
    TerrainObject,
    largest_extent_m,
    target_size_from_extent,
)

# -- the book's own sized examples -------------------------------------------

@pytest.mark.parametrize("length_m, ocv_plus, example", [
    # 6E2 p.187, Vehicle Size Table (length, OCV+), every row up to 64m.
    (2.0, 0, "bicycle"), (2.5, 0, "motorcycle"), (3.2, 1, "chariot"),
    (4.0, 2, "sportscar"), (5.0, 2, "four-door automobile"),
    (6.4, 3, "limousine"), (8.0, 4, "tank"), (10.0, 4, "school bus"),
    (12.5, 5, "attack helicopter"), (16.0, 6, "locomotive"),
    (20.0, 6, "large cargo plane"), (25.0, 7, "ICBM"), (32.0, 8, "trawler"),
    (40.0, 8, "cutter"), (50.0, 9, "freighter"), (64.0, 10, "jetliner"),
])
def test_the_vehicle_size_table_6e2_p189(length_m, ocv_plus, example):
    assert target_size_from_extent(length_m).ocv_modifier == ocv_plus, example


def test_a_typical_automobile_is_plus_two_6e2_p61():
    """6E2 p.59: using a typical automobile, +2 OCV for others to hit it."""
    assert target_size_from_extent(4.6).ocv_modifier == 2


@pytest.mark.parametrize("multiple, modifier, name", [
    # 6E2 p.51's printed multiples: +2 per doubling, -2 per halving.
    (2, 2, "Large"), (4, 4, "Enormous"), (8, 6, "Huge"), (16, 8, "Gigantic"),
    (32, 10, "Gargantuan"), (64, 12, "Colossal"),
    (1 / 2, -2, "Small"), (1 / 4, -4, "Diminutive"), (1 / 8, -6, "Tiny"),
    (1 / 16, -8, "Minuscule"), (1 / 32, -10, "Minute"),
    (1 / 64, -12, "Insectile"),
])
def test_the_printed_multiples_of_6e2_p51(multiple, modifier, name):
    size = target_size_from_extent(HUMAN_SIZE_M * multiple)
    assert size.ocv_modifier == modifier
    assert size.name == name


def test_human_sized_has_width_not_a_knife_edge():
    """No knife-edge at exactly 2.000m: a 1.9m door and a 2.1m crate are
    both human-sized (no modifier), as a 2.5m motorcycle is +0 (p.187)."""
    for metres in (1.5, 1.9, 2.0, 2.1, 2.5, 2.8):
        size = target_size_from_extent(metres)
        assert size == TargetSize.HUMAN, metres
        assert size.name == "Human-sized"


def test_between_rows_the_scale_steps_by_one():
    assert target_size_from_extent(1.0).ocv_modifier == -2
    assert target_size_from_extent(1.4).ocv_modifier == -1   # under 2/sqrt2
    assert target_size_from_extent(0.6).ocv_modifier == -3


def test_a_name_never_promises_more_than_the_modifier():
    """Named for the printed row reached: a 6.4m limousine (+3) is Large."""
    assert target_size_from_extent(6.4).name == "Large"
    assert target_size_from_extent(3.2).name == "Human-sized"   # +1


def test_and_so_on_past_the_printed_rows():
    assert target_size_from_extent(HUMAN_SIZE_M * 128).ocv_modifier == 14
    assert target_size_from_extent(HUMAN_SIZE_M / 128).ocv_modifier == -14
    assert "Colossal" in target_size_from_extent(HUMAN_SIZE_M * 128).name
    assert "Insectile" in target_size_from_extent(HUMAN_SIZE_M / 128).name


def test_per_modifier_is_the_same_as_the_ocv_modifier():
    """6E2 p.51: the same modifiers apply to PER Rolls to perceive it."""
    for metres in (0.2, 1.0, 2.0, 3.0, 40.0):
        size = target_size_from_extent(metres)
        assert size.per_modifier == size.ocv_modifier


def test_the_table_names_every_printed_row():
    assert TARGET_SIZE_NAMES[0] == "Human-sized"
    assert sorted(TARGET_SIZE_NAMES) == list(range(-12, 13, 2))


def test_the_largest_dimension_decides():
    assert target_size_from_extent(0.5, 6.0, 1.0) == target_size_from_extent(6.0)


def test_floating_point_noise_does_not_cross_an_edge():
    assert target_size_from_extent(0.1 + 3.9).ocv_modifier == 2
    assert target_size_from_extent(3.9999999999).ocv_modifier == 2


@pytest.mark.parametrize("bad", [(), (0.0,), (-1.0,), (math.nan,), (math.inf,)])
def test_no_extent_is_an_error_not_a_size(bad):
    """No default size: nothing to measure raises, naming what to pass."""
    with pytest.raises(ValueError, match="dimension"):
        target_size_from_extent(*bad)


def test_a_size_is_an_object_not_a_string():
    size = target_size_from_extent(5.0)
    assert isinstance(size, TargetSize)
    assert size > TargetSize.HUMAN > target_size_from_extent(0.5)


def test_the_modifier_must_be_whole():
    with pytest.raises(TypeError):
        TargetSize(modifier=1.5)  # type: ignore[arg-type]


# -- the one dimension reader --------------------------------------------------

def test_a_segment_counts_by_its_own_length_not_its_box():
    diagonal = largest_extent_m(segment=((0, 0, 0), (6, 8, 0)), height_m=1.0,
                                band=None)
    assert diagonal == 10.0


def test_a_footprint_counts_by_its_box_sides():
    assert largest_extent_m(footprint=[(0, 0), (3, 0), (3, 4), (0, 4)],
                            height_m=1.0, band=None) == 4.0


def test_a_band_is_a_height():
    assert largest_extent_m(footprint=[(0, 0), (2, 0), (2, 2)], height_m=0.0,
                            band=(-6.0, 0.0)) == 6.0


def test_the_reader_needs_exactly_one_shape():
    with pytest.raises(ValueError, match="exactly one"):
        largest_extent_m(height_m=1.0, band=None)
    with pytest.raises(ValueError, match="exactly one"):
        largest_extent_m(segment=((0, 0), (1, 0)), footprint=[(0, 0)],
                         height_m=1.0, band=None)


# -- a TerrainObject's own size, from its own geometry -----------------------

def _obj(shape, height_m, **kw) -> TerrainObject:
    return TerrainObject(id="o", name="thing", kind="brick wall",
                         shape=shape, height_m=height_m, **kw)


def test_a_wall_segment_is_sized_by_its_length_or_height():
    """A 10m wall 3m high: as long as a school bus, +4 (6E2 p.187)."""
    wall = _obj(Segment(Point(0, 0), Point(10, 0)), 3.0)
    assert wall.largest_dimension_m == 10.0
    assert wall.target_size.ocv_modifier == 4


def test_a_tall_narrow_thing_is_sized_by_its_height():
    pole = _obj(Segment(Point(0, 0), Point(0.3, 0)), 9.0)
    assert pole.largest_dimension_m == 9.0


def test_a_footprint_is_sized_by_its_longer_side():
    """A crate 1m by 0.6m, 1m high: 1/2 human size, Small, -2."""
    crate = _obj(Polygon([Point(0, 0), Point(1, 0), Point(1, 0.6),
                          Point(0, 0.6)]), 1.0)
    assert crate.largest_dimension_m == 1.0
    assert crate.target_size.name == "Small"


def test_a_zone_band_counts_as_its_height():
    pool = TerrainObject(
        id="p", name="pool", shape=Polygon([Point(0, 0), Point(2, 0),
                                            Point(2, 2), Point(0, 2)]),
        height_m=0.0, elevation_range_m=(-6.0, 0.0))
    assert pool.largest_dimension_m == 6.0


def test_an_object_with_no_extent_has_no_size():
    flat = _obj(Segment(Point(1, 1), Point(1, 1)), 0.0)
    with pytest.raises(ValueError, match="dimension"):
        _ = flat.target_size
