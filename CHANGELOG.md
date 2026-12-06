# Changelog

## Unreleased

- Docs and comments only: book cites now name the PRINTED page of the book. Earlier released notes below used the codex's PDF page numbers (printed + 2 for 6E1/6E2, +1 for the Equipment Guide), so a page in an older entry may be two higher than the printed one.

## 0.5.0 — 2026-12-06

**Terrain says how big an obstacle is.**

### Added

`TargetSize`, a thing's size as the 6E2 p.51 Target Size rules read it: its
`modifier` to the attacker's OCV (`ocv_modifier`; `per_modifier` the same,
6E2 p.51) and the p.51 row it has reached (`name`). `TARGET_SIZE_NAMES` holds
the printed rows by modifier, Insectile (-12) to Colossal (+12); past them
the table says "and so on". `HUMAN_SIZE_M` is 2.0.

`target_size_from_extent(*dimensions_m)`, the one way measurements become a
size, and `largest_extent_m(segment=|footprint=, height_m, band)`, the one
reading of which dimension counts (a segment's length, a footprint's
bounding-box sides, the height and an elevation band).
`TerrainObject.largest_dimension_m` and `TerrainObject.target_size` use both.

Rulings:
- **The scale (RULING F13, controller 2026-12-06):** follows the book's worked
  examples: every row of 6E2 p.189's Vehicle Size Table (OCV+ derived from
  Target Size, 6E2 p.188: 2.5m +0, 3.2m +1, 5m +2, 6.4m +3, 10m +4, 20m +6,
  ...), 6E2 p.61's typical automobile (+2), p.51's prose at its exact
  multiples (2x +2, 4x +4, 1/2 -2), Growth on 6E1 p.162 and the log four
  times human size on 6E2 p.176 (+4). That is floor(2 log2(size/2m)).
  **It departs from p.51's printed RANGES** (the two tables conflict; p.189
  was chosen as the only one that prints in-between values and says where
  they come from): (1) 2m to 4m is 0 or +1, not the range's +2; (2) between
  the larger multiples a thing gets the step it reached, up to 2 less than
  the range's row (5m is +2, not +4); (3) 1m to 2m is 0 or -1, not the
  range's -2; (4) between the smaller multiples a thing gets up to 2 less
  penalty than the range's row (0.4x is -2, not -4). Human-sized spans
  about 1.42m to 2.82m. Names are keyed to the modifier (Large from +2,
  Enormous from +4, ...).
- **Below human size the scale is mirrored** (RULING, fix round 2): no book
  example sizes anything between human and half human, so -1 per factor of
  root two below 2m is an extrapolation. Cost if wrong: small objects are
  up to 2 points easier to hit than p.51's ranges make them. Peter's call.
- **The largest dimension decides** (6E2 p.51 measures a man by height; 6E2
  p.188 a Vehicle by length). p.188 also lets a Vehicle keep its volume
  while changing shape; a volume reading is the alternative, Peter's call.
- No default size: a thing with no extent raises.

Feeds kirby-combat's object Attack Roll (6E2 p.172: a human-sized object is
DCV 3; other sizes apply the Target Size modifiers).

## 0.4.0 — 2026-11-02

**Terrain can describe cover.**

### Added

Five rows in `OBJECT_DURABILITY`, from the 6E2 p.173 Objects Table: Automobile
(PD 3, ED 3, BODY 15), Armored car (8, 8, 18), Medium tree (5, 4, 8), Large
tree (5, 4, 11) and Furniture, heavy wood (4, 3, 5). All five are resistant.

These are the cover an arena places, so a generated map can stand a squad
behind a car or a tree. Each has a single BODY value in the book, so none is
omitted under the rule that leaves out ranged or open-ended rows.

## 0.3.0 — 2026-09-05

**Terrain can describe a pool.**

### Added

`TerrainObject.elevation_range_m` — the band of space a zone occupies, as
`(lowest, highest)` in metres relative to the ground plane. `None`, the
default, means ordinary terrain standing on the ground and described by
`height_m`.

A band rather than a signed height, matching the combat engine's own
`Construct.elevation_range_m`. It describes a pool two metres deep as
`(-2.0, 0.0)`, a submerged pipe as `(-5.0, -3.0)`, or a gas cloud at head
height as `(1.5, 3.0)`. **A pool is not a hole in the floor**, and a band
says things a signed height cannot.

A band given backwards is rejected rather than accepted silently — `(0.0,
-2.0)` is not a range, it is a mistake, and every consumer's "is this
inside?" test would simply never be true.

`TerrainObject.destructible`, mirroring the engine's predicate.

### Changed

**Terrain may now have no durability at all.** `pd`, `ed` and `body` return
`int | None`, and an object with `kind=None` that states no overrides is not
destructible — water has no BODY, and hitting it does nothing.

Previously an object with `kind=None` had to state all three, so a pool
could not be expressed at all. Stating SOME but not all is still an error:
nothing means "pd 3 and deliberately no ED", so that case is a
half-finished thought rather than a statement about water.

This closes a gap the module design named and the first implementation
dropped: the spec said extent was "`height_m`, and an elevation range for
zones", and only `height_m` was built.

### Note

No map format carries this. Neither Foundry Scene JSON nor Universal VTT
has any notion of water, terrain type, or a region of space — they describe
walls, portals and lights. A pool must be authored, or inferred from the
rendered image. The object model can now hold one either way.

All notable changes to `kirby-terrain` are documented in this file.

## 0.2.0

- **`read_uvtt`.** Reads a Universal VTT export (`.dd2vtt` / `.uvtt` /
  `.df2vtt`) into `TerrainObject`s: walls from `line_of_sight` (one object
  per polyline segment, so a polyline of N points becomes N−1 walls, though
  degenerate segments are dropped so the count can be lower), and
  doors/windows from `portals`. Exported from the package root as
  `kirby_terrain.read_uvtt`.
- **Four required keyword arguments, no defaults.** The format carries no
  real-world scale, no materials and no heights, so `metres_per_square`,
  `wall_kind`, `portal_kind` and `wall_height_m` must be supplied by the
  caller — a guessed default would be silently wrong on any map built to
  another convention.
- **Malformed geometry and a non-boolean `closed` now raise `ValueError`**
  naming the file and the location, instead of a bare `KeyError`/`TypeError`
  from somewhere inside the reader. A portal's `closed` value that is not an
  actual `bool` (e.g. the string `"false"`, which is truthy) is rejected
  rather than coerced. `line_of_sight` must be a list of lists; an empty
  list or a one-point polyline is still legal. The document is now read as
  bytes so JSON's UTF-8 is honoured regardless of the machine's locale.

## 0.1.0

Initial release.

- **Geometry in metres.** `Point`, `Segment` and `Polygon` — immutable
  primitives for describing walls, doors, floors and zones in real-world
  units, independent of any map tool's grid or pixel scale.
- **`TerrainObject`.** One type for everything physically present on a map
  — a wall, a door, a window, a floor, a zone — carrying what it blocks
  (sight, movement, sound) and its durability, following the combat
  engine's `Construct` precedent rather than a class per shape.
- **The HERO System 6E2 p173 Objects Table**, transcribed as
  `OBJECT_DURABILITY`/`ObjectDurability`. This package is the platform's
  single home for these PD/ED/BODY values; kirby-combat's own copy
  (`breakables/object_table.py`) is removed in a later change once
  kirby-combat can depend on this package.
- **Zero runtime dependencies.** Nothing here reads a database, calls a
  network, or depends on another Kirby package — it can be unit-tested in
  memory and cannot drift from anything else.

Not included in this release: file-format readers. Universal VTT and
Foundry Scene JSON import, and the kirby-combat adapter that turns a
`TerrainObject` into an engine `Wall`, are later work.
