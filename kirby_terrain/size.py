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

THE SCALE BETWEEN THE ROWS (RULING F13, controller 2026-12-06). p.51 prints
its rows as ranges ("Enormous 3-4x") but the book's own sized examples
place a thing between them: 6E2 p.189's Vehicle Size Table, whose OCV+
column is derived from the Target Size rules (6E2 p.188), gives a 3.2m
chariot +1, a 5m four-door automobile +2, a 6.4m limousine +3, a 10m school
bus +4, a 12.5m helicopter +5, a 20m cargo plane +6, a 25m ICBM +7; and 6E2
p.61 makes a typical automobile +2 to hit. One scale reproduces every one
of those and every printed multiple of p.51 (2x +2, 4x +4, 8x +6, ...): +1
for each factor of the square root of two past human size, rounded toward
human size, i.e. floor(2 log2(size / 2m)). Below human size it is mirrored
toward zero (1/2 is -2, 1/4 is -4, ...). Human-sized therefore has a real
width, about 1.42m to 2.82m, rather than a knife-edge at 2.000m.

The row NAMES come from p.51 and are keyed to the modifier: a thing is
named for the printed row whose modifier it has reached (Large from +2,
Enormous from +4, ...; Small from -2, ...), so a name never promises more
than the modifier gives. Between rows p.51's ranges name some things one
row larger (a 6.4m limousine is "3-4x", Enormous, by p.51 but +3 by p.189);
the modifier is what the rules read, and it follows p.189.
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
