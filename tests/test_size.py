"""An obstacle's Target Size (6E2 p.51), and the one way it is reached.

6E2 p.172: how easy an object is to hit depends on its size; a human-sized
object is DCV 3 and other sizes take the Target Size modifiers of 6E2 p.51.
Those modifiers are +2 to the attacker's OCV for each doubling past human
size (Large up to 2x, Enormous 3-4x, Huge 5-8x, ... Colossal 33-64x, "and so
on") and -2 for each halving below it (Small down to 1/2, Diminutive down
to 1/4, ... Insectile down to 1/64). Human size is 2m tall (6E2 p.51).
The same modifiers apply to PER Rolls to perceive the object (6E2 p.51).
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
    target_size_from_extent,
)

# -- the table, row by row ---------------------------------------------------

@pytest.mark.parametrize("multiple, name, modifier", [
    # Larger rows: the upper edge of each band, and a value just inside it.
    (2, "Large", +2), (1.5, "Large", +2),
    (3, "Enormous", +4), (4, "Enormous", +4),
    (5, "Huge", +6), (8, "Huge", +6),
    (9, "Gigantic", +8), (16, "Gigantic", +8),
    (17, "Gargantuan", +10), (32, "Gargantuan", +10),
    (33, "Colossal", +12), (64, "Colossal", +12),
])
def test_the_larger_rows(multiple, name, modifier):
    size = target_size_from_extent(HUMAN_SIZE_M * multiple)
    assert size.name == name
    assert size.ocv_modifier == modifier


@pytest.mark.parametrize("fraction, name, modifier", [
    # "down to 1/2" includes the half; a hair under it is the next row.
    (1 / 2, "Small", -2), (0.75, "Small", -2),
    (1 / 4, "Diminutive", -4), (0.49, "Diminutive", -4),
    (1 / 8, "Tiny", -6),
    (1 / 16, "Minuscule", -8),
    (1 / 32, "Minute", -10),
    (1 / 64, "Insectile", -12),
])
def test_the_smaller_rows(fraction, name, modifier):
    size = target_size_from_extent(HUMAN_SIZE_M * fraction)
    assert size.name == name
    assert size.ocv_modifier == modifier


def test_human_size_is_two_metres_and_takes_no_modifier():
    size = target_size_from_extent(2.0)
    assert size == TargetSize.HUMAN
    assert size.name == "Human-sized"
    assert size.ocv_modifier == 0
    assert size.steps == 0


def test_and_so_on_past_the_printed_rows():
    """6E2 p.51 ends both halves with "and so on": +2 per doubling keeps
    going past Colossal, -2 per halving past Insectile."""
    assert target_size_from_extent(HUMAN_SIZE_M * 65).ocv_modifier == +14
    assert target_size_from_extent(HUMAN_SIZE_M / 65).ocv_modifier == -14
    # No printed name out there, and the label says so rather than guessing.
    assert "Colossal" in target_size_from_extent(HUMAN_SIZE_M * 65).name
    assert "Insectile" in target_size_from_extent(HUMAN_SIZE_M / 65).name


def test_per_modifier_is_the_same_as_the_ocv_modifier():
    """6E2 p.51: the same modifiers apply to PER Rolls to perceive it."""
    for metres in (0.2, 1.0, 2.0, 3.0, 40.0):
        size = target_size_from_extent(metres)
        assert size.per_modifier == size.ocv_modifier


def test_the_table_has_a_name_for_every_printed_row():
    assert TARGET_SIZE_NAMES[0] == "Human-sized"
    assert sorted(TARGET_SIZE_NAMES) == list(range(-6, 7))


def test_the_largest_dimension_decides():
    """RULING (see `target_size_from_extent`): the largest dimension."""
    assert target_size_from_extent(0.5, 6.0, 1.0) == target_size_from_extent(6.0)


def test_floating_point_noise_does_not_cross_a_band():
    """Micrometre rounding: a 2 m crate built from 0.1 + 1.9 is human-sized."""
    assert target_size_from_extent(0.1 + 1.9) == TargetSize.HUMAN
    assert target_size_from_extent(4.0000000001).name == "Large"


@pytest.mark.parametrize("bad", [(), (0.0,), (-1.0,), (math.nan,), (math.inf,)])
def test_no_extent_is_an_error_not_a_size(bad):
    """No default size: nothing to measure raises, naming what to pass."""
    with pytest.raises(ValueError, match="dimension"):
        target_size_from_extent(*bad)


def test_a_size_is_an_object_not_a_string():
    size = target_size_from_extent(5.0)
    assert isinstance(size, TargetSize)
    assert size > TargetSize.HUMAN > target_size_from_extent(0.5)


def test_steps_must_be_whole():
    with pytest.raises(TypeError):
        TargetSize(steps=1.5)  # type: ignore[arg-type]


# -- a TerrainObject's own size, from its own geometry -----------------------

def _obj(shape, height_m, **kw) -> TerrainObject:
    return TerrainObject(id="o", name="thing", kind="brick wall",
                         shape=shape, height_m=height_m, **kw)


def test_a_wall_segment_is_sized_by_its_length_or_height():
    """A 10 m wall 3 m high: 10 m is 5x human size, Huge."""
    wall = _obj(Segment(Point(0, 0), Point(10, 0)), 3.0)
    assert wall.largest_dimension_m == 10.0
    assert wall.target_size.name == "Huge"


def test_a_tall_narrow_thing_is_sized_by_its_height():
    pole = _obj(Segment(Point(0, 0), Point(0.3, 0)), 9.0)
    assert pole.largest_dimension_m == 9.0
    assert pole.target_size.name == "Huge"


def test_a_footprint_is_sized_by_its_longer_side():
    """A crate 1 m by 0.6 m, 1 m high: 1/2 human size, Small."""
    crate = _obj(Polygon([Point(0, 0), Point(1, 0), Point(1, 0.6),
                          Point(0, 0.6)]), 1.0)
    assert crate.largest_dimension_m == 1.0
    assert crate.target_size.name == "Small"


def test_a_zone_band_counts_as_its_height():
    """A pool 6 m deep but 2 m across: the band is a dimension too."""
    pool = TerrainObject(
        id="p", name="pool", shape=Polygon([Point(0, 0), Point(2, 0),
                                            Point(2, 2), Point(0, 2)]),
        height_m=0.0, elevation_range_m=(-6.0, 0.0))
    assert pool.largest_dimension_m == 6.0


def test_an_object_with_no_extent_has_no_size():
    flat = _obj(Segment(Point(1, 1), Point(1, 1)), 0.0)
    with pytest.raises(ValueError, match="dimension"):
        _ = flat.target_size
