"""How big a thing is, as the Target Size rules measure it — 6E2 p.51.

6E2 p.172 makes an object's size the thing that decides how easy it is to
hit: a human-sized object is DCV 3, and a larger or smaller one applies the
Target Size modifiers (6E2 p.51) to the attacker's OCV. This module is those
modifiers and the one way to measure a thing for them; what the modifier
DOES in a fight belongs to kirby-combat.

THE TABLE (6E2 p.51, summarised again on 6E2 p.43), paraphrased: human size
is 2m tall. Each doubling past it is +2 to the attacker's OCV, each halving
below it is -2: Large up to 2x human size, Enormous 3-4x, Huge 5-8x,
Gigantic 9-16x, Gargantuan 17-32x, Colossal 33-64x; Small down to 1/2,
Diminutive down to 1/4, Tiny 1/8, Minuscule 1/16, Minute 1/32, Insectile
1/64; and both halves continue "and so on". The same modifiers apply to PER
Rolls to perceive the thing (6E2 p.51). 6E1 p.162 states the same step for
Growth and Shrinking.

THE SCALE BETWEEN THE ROWS (RULING F13, controller 2026-12-06). The book
gives two answers for a size between its printed multiples, and they
conflict. F13 chose the one that follows the book's worked examples:
- 6E2 p.189's Vehicle Size Table, whose OCV+ column is derived from the
  Target Size rules (6E2 p.188): 2.5m motorcycle +0, 3.2m chariot +1, 5m
  four-door automobile +2, 6.4m limousine +3, 10m school bus +4, 12.5m
  helicopter +5, 20m cargo plane +6, 25m ICBM +7, every row to 64m;
- 6E2 p.61's typical automobile, +2 for others to hit it;
- p.51's own prose at its exact multiples (twice human size +2, four times
  +4, half -2), which 6E1 p.162 repeats for Growth (+2 per doubling of
  height) and 6E2 p.176 shows with a log four times human size (+4).
One scale gives all of those: +1 for each factor of the square root of two
past human size, rounded toward human size, floor(2 log2(size / 2m)).

IT DEPARTS FROM p.51's PRINTED RANGES (the table, repeated for PER on 6E1
p.14), which give the next row's whole modifier to everything inside a
range. In plain words, against those ranges:
1. Something a little bigger than a man (2m to 4m): the ranges say +2
   ("Large, up to 2x"); F13 says 0 under about 2.8m and +1 from there to
   4m. p.189's 2.5m motorcycle at +0 cannot stand with the range.
2. Something between the larger multiples (2.5x, 3x, 5-7x, 9-15x, ...):
   the ranges give the bigger row's modifier (+4, +4, +6, +8); F13 gives
   the step it has reached (+2, +3, +4 or +5, +6 or +7), up to 2 less.
3. Something a little smaller than a man (1m to 2m): the ranges say -2
   ("Small, down to 1/2"); F13 says 0 down to about 1.42m and -1 below.
4. Something between the smaller multiples (0.4x, 0.15x, 0.1x, ...): the
   ranges give the smaller row's penalty (-4, -6, -8); F13 gives the step
   it has reached (-2, -5, -6), up to 2 less.
So under F13 a thing between rows is up to 2 points harder to hit when it
is big, and up to 2 points easier to hit when it is small, than p.51's
ranges allow. p.189 was chosen because it is the only table that prints
values between the rows and says where they come from.

BELOW HUMAN SIZE (RULING, fix round 2, review N2): no book example sizes
anything between human-sized and the next halving (p.189 starts at 2m;
Shrinking and the templates give whole halvings only), so F13's scale is
MIRRORED toward zero there: -1 per factor of root two under 2m, rounded
toward human size. An extrapolation, not a reading. Cost if wrong: a
small object (a crate, a box, a gun) is up to 2 points easier to hit than
p.51's ranges make it, the opposite of their direction. Peter's call,
beside the length-or-volume question in `largest_extent_m`.

The row NAMES come from p.51 and are keyed to the modifier: a thing is
named for the printed row whose modifier it has reached (Large from +2,
Enormous from +4, ...; Small from -2, ...), so a name never promises more
than the modifier gives. Under p.51's ranges a 6.4m limousine is
Enormous (+4); here it is +3, named Large.
"""
from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import ClassVar

#: 6E2 p.51: normal human size is 2m tall. 6E1 p.26's glossary gives the
#: same height for a standard person.
HUMAN_SIZE_M = 2.0

#: The printed rows of the Target Size table (6E2 p.51), keyed by the
#: modifier each row prints. The human-sized row is the zero of the table;
#: 6E2 p.205's size-category table names it "Human-sized".
TARGET_SIZE_NAMES: dict[int, str] = {
    12: "Colossal",
    10: "Gargantuan",
    8: "Gigantic",
    6: "Huge",
    4: "Enormous",
    2: "Large",
    0: "Human-sized",
    -2: "Small",
    -4: "Diminutive",
    -6: "Tiny",
    -8: "Minuscule",
    -10: "Minute",
    -12: "Insectile",
}

#: Dimensions are compared in whole micrometres, squared, as integers, so
#: every printed edge is exact and floating-point noise (0.1 + 1.9) cannot
#: push a thing across one.
_UM_PER_M = 1_000_000
_HUMAN_UM = round(HUMAN_SIZE_M * _UM_PER_M)


@dataclass(frozen=True, order=True)
class TargetSize:
    """A thing's size as the Target Size rules read it (6E2 p.51): its
    `modifier` to the attacker's OCV (RULING F13's scale, above)."""

    modifier: int

    #: Human-sized: no modifier (6E2 p.172: DCV 3 as it stands).
    HUMAN: ClassVar[TargetSize]

    def __post_init__(self) -> None:
        if isinstance(self.modifier, bool) or not isinstance(self.modifier, int):
            raise TypeError(
                f"TargetSize.modifier is a whole number; got {self.modifier!r}"
            )

    @property
    def ocv_modifier(self) -> int:
        """To the ATTACKER's OCV (6E2 p.51; p.172 for objects)."""
        return self.modifier

    @property
    def per_modifier(self) -> int:
        """To a PER Roll to perceive it (6E2 p.51: the same modifiers)."""
        return self.modifier

    @property
    def name(self) -> str:
        """The p.51 row this size has reached (keyed to the modifier). Past
        the printed rows the table says only "and so on", so the label names
        the last row and how far past it the modifier is."""
        row = int(math.copysign(2 * (abs(self.modifier) // 2), self.modifier))
        if row in TARGET_SIZE_NAMES:
            return TARGET_SIZE_NAMES[row]
        edge = 12 if self.modifier > 0 else -12
        return f"beyond {TARGET_SIZE_NAMES[edge]} ({self.modifier:+d})"


TargetSize.HUMAN = TargetSize(0)


def largest_extent_m(
    *,
    segment: Sequence[Sequence[float]] | None = None,
    footprint: Iterable[Sequence[float]] | None = None,
    height_m: float,
    band: tuple[float, float] | None,
) -> float:
    """THE ONE READING of which dimension of a thing counts: its largest.

    Exactly one of ``segment`` (two points, (x, y) or (x, y, z)) or
    ``footprint`` (three or more points) says where it stands:
    - a segment counts by its own length (a diagonal wall is as long as it
      is, not as its bounding box);
    - a footprint counts by its bounding-box sides on each axis it gives,
      not the diagonal (the reading kirby-world's Furnishing makes of its
      own `length_m`).
    ``height_m`` is how tall it stands; ``band`` is a zone's (lowest,
    highest) elevation, or None, and its span is a height too (a pool six
    metres deep is six metres of water).

    RULING (2026-12-06): the largest dimension decides. 6E2 p.51 measures a
    man by his height, his largest dimension; 6E2 p.188 gives a Vehicle's
    longest dimension as its length. p.188 also lets a Vehicle's
    dimensions change as long as its VOLUME stays the table's, so a
    volume reading is the alternative (a 10m x 3m x 0.3m wall is +4 by
    length and about a 4m Vehicle, +2, by volume). Cost if wrong: long,
    thin things are easier to hit than a volume reading allows. Peter's
    call.
    """
    if (segment is None) == (footprint is None):
        raise ValueError(
            "largest_extent_m needs exactly one of segment= (two points) or "
            "footprint= (three or more points)"
        )
    dims = [height_m]
    if band is not None:
        lo, hi = band
        dims.append(hi - lo)
    if segment is not None:
        a, b = list(segment)
        dims.append(math.dist(tuple(a), tuple(b)))
    else:
        pts = [tuple(p) for p in footprint]
        if not pts:
            raise ValueError("a footprint needs at least one point")
        for axis in range(min(len(p) for p in pts)):
            values = [p[axis] for p in pts]
            dims.append(max(values) - min(values))
    return max(dims)


def target_size_from_extent(*dimensions_m: float) -> TargetSize:
    """THE ONE WAY a size is reached from measurements: the LARGEST
    dimension given, on RULING F13's scale (module docstring): +1 per
    factor of root two past 2m, rounded toward human size, mirrored below.

    Raises ValueError when there is nothing to measure: no dimension, or
    none above zero, or one that is not a finite number. There is no
    default size.
    """
    if not dimensions_m:
        raise ValueError(
            "target_size_from_extent needs at least one dimension in metres "
            "(the object's length, width or height)"
        )
    for d in dimensions_m:
        if not math.isfinite(d):
            raise ValueError(
                f"a dimension must be a finite number of metres; got {d!r}"
            )
    um = round(max(dimensions_m) * _UM_PER_M)
    if um <= 0:
        raise ValueError(
            f"no dimension above zero ({dimensions_m!r}): a thing with no "
            "extent has no Target Size. Pass its length, width or height."
        )
    big, small = (um, _HUMAN_UM) if um >= _HUMAN_UM else (_HUMAN_UM, um)
    # The largest k with (big/small)^2 >= 2^k, in exact integers.
    k = 0
    while big * big >= small * small * 2 ** (k + 1):
        k += 1
    return TargetSize(k if um >= _HUMAN_UM else -k)
