"""How big a thing is, as the Target Size table measures it — 6E2 p.51.

6E2 p.172 makes an object's size the thing that decides how easy it is to
hit: a human-sized object is DCV 3, and a larger or smaller one applies the
Target Size modifiers (6E2 p.51) to the attacker's OCV. This module is that
table and nothing else; what the modifier DOES in a fight belongs to
kirby-combat.

THE TABLE (6E2 p.51, summarised again on 6E2 p.43), paraphrased: human size
is 2m tall. Each doubling past it is +2 to the attacker's OCV, each halving
below it is -2: Large up to 2x human size, Enormous 3-4x, Huge 5-8x,
Gigantic 9-16x, Gargantuan 17-32x, Colossal 33-64x; Small down to 1/2,
Diminutive down to 1/4, Tiny 1/8, Minuscule 1/16, Minute 1/32, Insectile
1/64; and both halves continue "and so on". The same modifiers apply to PER
Rolls to perceive the thing (6E2 p.51). 6E1 p.162 states the same step for
Growth and Shrinking (+2 OCV to hit per x2 height, +2 DCV per x1/2).

So a size is a whole number of doublings from human size, `steps`, and the
modifier is 2 per step. Keyed to the table the way `OBJECT_DURABILITY` is
keyed to p.173: the band names are the table's rows.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import ClassVar

#: 6E2 p.51: normal human size is 2m tall. 6E1 p.26's glossary gives the
#: same height for a standard person.
HUMAN_SIZE_M = 2.0

#: 6E2 p.51 (summary 6E2 p.43): +2 to the attacker's OCV per doubling past
#: human size, -2 per halving below it.
OCV_PER_STEP = 2

#: The printed rows of the Target Size table (6E2 p.51), by `steps`. The
#: human-sized row is the zero of the table; 6E2 p.205's size-category
#: table names it "Human-sized".
TARGET_SIZE_NAMES: dict[int, str] = {
    6: "Colossal",
    5: "Gargantuan",
    4: "Gigantic",
    3: "Huge",
    2: "Enormous",
    1: "Large",
    0: "Human-sized",
    -1: "Small",
    -2: "Diminutive",
    -3: "Tiny",
    -4: "Minuscule",
    -5: "Minute",
    -6: "Insectile",
}

#: Dimensions are compared in whole micrometres, so that floating-point
#: noise (0.1 + 1.9) cannot push a two-metre crate across a band edge,
#: while every printed edge down to Insectile (1/64 of 2m, 31,250 um) is
#: still exact. Far below anything a map states.
_UM_PER_M = 1_000_000
_HUMAN_UM = round(HUMAN_SIZE_M * _UM_PER_M)


@dataclass(frozen=True, order=True)
class TargetSize:
    """A band of the Target Size table (6E2 p.51): `steps` doublings past
    human size (negative: halvings below it)."""

    steps: int

    #: The human-sized band: no modifier (6E2 p.172: DCV 3 as it stands).
    HUMAN: ClassVar[TargetSize]

    def __post_init__(self) -> None:
        if isinstance(self.steps, bool) or not isinstance(self.steps, int):
            raise TypeError(
                f"TargetSize.steps is a whole number of doublings; got "
                f"{self.steps!r}"
            )

    @property
    def ocv_modifier(self) -> int:
        """To the ATTACKER's OCV (6E2 p.51; p.172 for objects)."""
        return OCV_PER_STEP * self.steps

    @property
    def per_modifier(self) -> int:
        """To a PER Roll to perceive it (6E2 p.51: the same modifiers)."""
        return OCV_PER_STEP * self.steps

    @property
    def name(self) -> str:
        """The table's row name. Past the printed rows the table says only
        "and so on", so the label names the last row and how far past it."""
        if self.steps in TARGET_SIZE_NAMES:
            return TARGET_SIZE_NAMES[self.steps]
        edge = 6 if self.steps > 0 else -6
        past = abs(self.steps - edge)
        word = "doubling" if self.steps > 0 else "halving"
        return (f"beyond {TARGET_SIZE_NAMES[edge]} by {past} "
                f"{word}{'s' if past != 1 else ''}")


TargetSize.HUMAN = TargetSize(0)


def target_size_from_extent(*dimensions_m: float) -> TargetSize:
    """THE ONE WAY a size is reached from geometry: the band of the
    LARGEST dimension given (6E2 p.51).

    RULING (2026-12-06, object-size task): the largest dimension decides.
    6E2 p.51 measures a character by height, which is a man's largest
    dimension, and 6E2 p.188 says a Vehicle's size runs along its longest
    dimension (length, not height) and that its to-hit bonus is derived
    from these same Target Size rules. No page says which dimension counts
    for an inanimate object. Cost if wrong: a long low thing (a 10m wall a
    metre high) is easier to hit than a GM who measured by area would
    allow.

    RULING: the bands are read as whole doublings, each row reaching up to
    (or down to) its printed edge inclusive: past 2m and up to 4m is Large,
    past 4m and up to 8m is Enormous (3-4x), and so on; under 2m and down
    to 1m is Small, under 1m and down to 50cm Diminutive. That fits every
    printed row's numbers; it leaves Human-sized as exactly 2m, because the
    table's first rows on either side start at human size. Cost if wrong:
    a thing a little over or under 2m takes +/-2 that a GM might wave off.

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
    largest = max(dimensions_m)
    um = round(largest * _UM_PER_M)
    if um <= 0:
        raise ValueError(
            f"no dimension above zero ({dimensions_m!r}): a thing with no "
            "extent has no Target Size. Pass its length, width or height."
        )
    if um == _HUMAN_UM:
        return TargetSize.HUMAN
    steps = 0
    if um > _HUMAN_UM:
        while um > _HUMAN_UM * 2 ** steps:
            steps += 1
        return TargetSize(steps)
    while um * 2 ** steps < _HUMAN_UM:
        steps += 1
    return TargetSize(-steps)
