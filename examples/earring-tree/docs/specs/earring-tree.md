# Earring tree

Asked for (2026-12-02): a small tab to hold two earrings, about 1" × 2", nicely chamfered edges, maybe a Christmas
tree, red PLA, not tall, two holes.

## Design

- Outline: three overlapping triangle tiers on a trunk (`Params.tiers`, fractions of height and half-width), tips
  rounded `tip_r` 1.2, inside corners `inner_r` 0.8, stretched back to exactly 30 × 50 mm.
- 3.0 mm thick (15 layers): straight wall to 2.2, then a 45-degree tapered extrude for the 0.8 mm chamfer. The same
  taper countersinks the holes (3.2 mm across at the top). Top edge only: the bottom sits on the bed.
- Holes: 1.6 mm through (earring wire is ~0.8; small holes print ~0.3 under), 6 mm either side of the center line,
  14 mm up from the trunk bottom, in the widest tier. A test keeps 3 lines of plastic plus the chamfer to the edge.
- Red PLA in AMS slot 1 (`filament_red`); the other slots are placeholders for the project settings.

## Amendments

(none yet)
