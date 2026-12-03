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

### 2026-12-02: 80% size, and a lid with green baubles

- The user scaled the first tab to 80% in Bambu Studio (24 × 40 × 2.4 mm). That is now the design: every size
  × 0.8 (chamfer 0.6, tip_r 1.0, inner_r 0.6, holes 9.6 apart at y 11.2), except the holes stay 1.6 mm so the
  wire still goes through.
- A lid to go over it, with green baubles. Asked: room for studs (~5 mm), raised domes over flush dots.
  - Inside = the tab outline grown by `fit` 0.15 per side (snug, not fit-tested yet); wall 1.2 (3 lines); inside
    height = tab + `stud_room` 5.0 = 7.4; roof 1.2 (6 layers); 8.6 tall; 0.6 chamfer round the top.
  - Prints right side up, open end on the bed. The roof's underside is the one bridge (15.3 mm widest span, under
    `max_bridge` 22), hidden inside. Flush dots would have printed upside down with no bridge but ~3 swaps.
  - Nine green domes: spheres r 1.6 centred on the roof top, cut flat at 1.4 (7 layers; a full half-sphere's pole
    left the mesh open). Green PLA in slot 2, one swap at the roof top.
  - The lid's top chamfer is a plain `chamfer`: a 45-degree tapered extrude left 12 open edges on this outline.
