"""Terrain for the Kirby HERO System platform: what is here, and how hard
it is to break.

Zero dependencies and no rules. Geometry is metres throughout; durability
comes from the HERO System 6E2 p171 Objects Table, and size from the 6E2
p51 Target Size table. What a wall DOES in a
fight belongs to kirby-combat, not here.

`read_uvtt` reads Universal VTT exports; it and any reader that follows are
the only code here that will know a file format. Foundry Scene JSON is
later work.
"""
from kirby_terrain.durability import OBJECT_DURABILITY, ObjectDurability
from kirby_terrain.geometry import Point, Polygon, Segment
from kirby_terrain.objects import TerrainObject
from kirby_terrain.size import (
    HUMAN_SIZE_M,
    TARGET_SIZE_NAMES,
    TargetSize,
    largest_extent_m,
    target_size_from_extent,
)
from kirby_terrain.sources.uvtt import read_uvtt

__all__ = [
    "HUMAN_SIZE_M",
    "OBJECT_DURABILITY",
    "TARGET_SIZE_NAMES",
    "ObjectDurability",
    "Point",
    "Polygon",
    "Segment",
    "TargetSize",
    "TerrainObject",
    "largest_extent_m",
    "read_uvtt",
    "target_size_from_extent",
]
