# kirby-terrain

Terrain objects, geometry and durability for the Kirby HERO System platform.

## Overview

This package provides geometric primitives — points, segments and polygons — all measured in metres. It has **zero dependencies** and holds **no game rules**. It describes only what is physically present.

### Key Properties

- **All units are metres.** Scale conversion belongs at a source boundary (e.g. a map-tool reader) and does not leak inward.
- **No rules.** A `Segment` does not know whether it blocks sight. A `Polygon` does not know how much damage breaks it. These types describe shape and space; rules live in other repositories.
- **Immutable.** All types are frozen dataclasses, safe to share and reason about.

## Geometry

### Point
A position in three dimensions, with `x`, `y`, and optional `z` (height above ground, defaulting to 0.0).

### Segment
A straight line between two points. Provides a `length_m` property (accounting for elevation) and an `is_degenerate` check.

### Polygon
A closed region defined by a list of points. Provides:
- `is_degenerate`: True if fewer than three points, or if points are collinear (no area).
- `centroid`: The average of the vertices, suitable for labels or spawns.

## Durability

Durability data (how hard materials are to break) comes from HERO System 6E2, p171. This package holds no durability logic; that belongs in other layers.

## Target Size

An obstacle's size is a `TargetSize`: its `modifier` to the attacker's OCV under the HERO System 6E2 p51 Target Size rules (`per_modifier` the same), and `name`, the p51 row it has reached. Between p51's rows the scale is the one the book's own sized examples use (6E2 p187's Vehicle Size Table, p61's automobile): +1 per factor of root two past 2m human size, rounded toward human size. `target_size_from_extent(*dimensions_m)` turns measurements into a size, and `largest_extent_m(...)` is the one reading of which dimension counts (the largest). `TerrainObject.target_size` is derived from the object's own shape and height, never stated. What the modifier does in a fight belongs to kirby-combat (6E2 p170: an object of human size is DCV 3).

## TerrainObject

`TerrainObject` is one primitive for everything physically present — a wall, a door, a window, a floor, a zone. It carries a `shape` (`Segment` or `Polygon`), a `height_m`, and an optional `kind` naming what it IS.

When `kind` is a row of `OBJECT_DURABILITY` (a wall, door or pane of glass from the 6E2 p171 Objects Table), `pd`, `ed` and `body` come from that table, overridable per object. When `kind` is `None` — "not identified": a floor, a tree, a vehicle, anything the table has no row for — the caller must supply `pd_override`, `ed_override` and `body_override` directly.

```python
from kirby_terrain import OBJECT_DURABILITY, Point, Segment, TerrainObject

wall = TerrainObject(
    id="w1", name="north wall", kind="brick wall",
    shape=Segment(Point(0.0, 0.0), Point(5.0, 0.0)),
    height_m=3.0,
)
wall.pd, wall.ed, wall.body  # (5, 10, 3), from the table
```

## Map Readers

### Universal VTT

`read_uvtt` reads a Universal VTT export (`.dd2vtt` / `.uvtt` / `.df2vtt` — the format created for Dungeondraft and also emitted by other map tools, including Dungeon Alchemist) into a list of `TerrainObject`. Walls come from `line_of_sight`, one object per polyline segment — a polyline of N points becomes N−1 walls, though degenerate (zero-length) segments are dropped, so the count can be lower. Portals come from `portals`, as doors and windows.

```python
from kirby_terrain import read_uvtt

objects = read_uvtt(
    "warehouse.dd2vtt",
    metres_per_square=1.524,
    wall_kind="brick wall",
    portal_kind="interior wood door",
    wall_height_m=4.0,
)
```

All four keyword arguments are required, and each names something the format does not state: it carries no real-world scale, no materials, and no heights, so `metres_per_square`, `wall_kind`, `portal_kind` and `wall_height_m` are assumptions the caller must make explicit rather than defaults this package could silently guess wrong.

Foundry Scene JSON is later work, and is not read by this package yet.

## License

PolyForm Noncommercial License 1.0.0. See `LICENSE` for details.
