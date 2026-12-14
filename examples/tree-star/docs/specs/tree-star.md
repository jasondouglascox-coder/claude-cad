# Tree star

Asked for (2026-12-12): connectors to build a star from 3/4" PVC water pipe, wrapped in Christmas lights, but
really three stars "like a tripod" so it reads from every side. 5 ft at first, then 46" (amendment). It goes up in the apple tree, on a pipe
fastened to the trunk in many spots. Lights zip-tied on (easy to take off), the star comes apart for storage.
Every connector gets a hole for a zip tie through the pipe, so nothing slips out; the push fit does most of the work.
Gray PETG.

## Design

- **Layout (option A of the sketches):** three five-point star outlines on one vertical axis, 60 degrees apart
  (`stars` 3). They share the top point (the top hub) and the notch between the legs (the center hub); from any side
  one star faces you within 30 degrees. Option B (three stars as the sides of a triangle) read as three busy
  overlapping stars; a teepee needed compound angles.
- **Size:** 1168 mm (46") top point to leg tips: tip radius R = 646 mm, valley radius 247, 469 mm vertex to vertex,
  1229 mm (48") across the arms. The most that cuts from four 10 ft sticks with an offcut on each.
- **Pipe:** 3/4" Schedule 40 PVC, 1.050" (26.67 mm) outside, standard. Not 1/2" PVC: the outline has no bracing,
  so its shape rests on joint stiffness, and 1/2" is half as stiff.
- **Connectors, 26, plus 6 couplers:** 12 tips (pipes 36 degrees apart), 12 valleys (108 degrees), a top hub
  (6 sockets, 18 degrees off the axis) and a center hub (6 sockets, 54 degrees off the axis, through-bore, bolt).
  - Sockets slip over the pipe like store fittings: bore 26.67 + `pvc_fit` 0.5 (diametral, until the fit coupon
    says otherwise), 32 mm deep, 3 mm wall.
  - Each socket bottom sits as close to its vertex as the bores allow: a 2 mm `web` between two bores (measured to
    a teardrop's peak, where there is one), or between a bore and the spindle. That makes three pipe lengths.
  - **Tips, valleys, couplers:** a 6.6 mm cross hole per socket, halfway down, square to the socket's vertical
    plane: a guide for a 1/4" bit through the pipe, then a cable tie through both.
  - **Hubs:** a 4.4 mm hole through each socket's outer wall (the side away from the axis) for a #8 sheet-metal
    screw into the pipe. Neighboring sockets block a drill across and leave under 4 mm to loop a tie.
- **Print orientation, no supports:** tips and valleys stand on their point, sockets opening up: a sphere rounds
  the tube ends over the point and the bed slices it flat (a Ø34 mm footprint). Hubs print upside down from how they hang, so all sockets and the spindle bore
  open up. Couplers stand on end. Sockets tilted past 43 degrees (valleys, center hub: 54) get a teardrop bore
  (peak up) and an outside peaked both ways, a keel under and a crown over the bore's peak, in one profile so the
  3 mm wall holds all round. Tie and bolt holes are horizontal teardrops with their bottoms on layers.
  `overhangs(part, 45)` is empty for every part.
- **Slicer:** 3 walls, 15% infill (4 walls / 25% sliced 668 g for the 12 tips, 3 / 15% 531 g; hollow stems saved
  under 5%; now: coupon 37 g, rail gauge 23, tips 462, valleys 299, hubs 266, couplers 201, ~1.29 kg), 10 mm outer brim (tall parts on small feet: the top hub tips over at 16 degrees). Gray PETG, AMS slot 1.
- **Closing the loops:** a push-fit pipe can't go into two facing sockets at once. So the hubs go on the spindle
  first, and each star is two chains of five pipes from the top hub down to the center hub. The last pipe of each
  chain (center hub to a leg tip) is two equal pieces 40 mm apart (`slip_gap`), joined by a 104 mm slip coupler
  with no stop inside: park it on the first piece, put both pieces in their sockets, slide it over the gap, tie it.
- **Mounting (the apple tree):** a steel spindle of 1-3/8" chain-link fence top rail runs up the axis: through
  the center hub (bolted, 1/4"-20) and up into the top hub's blind bore, which sits on its end. It stays in the star.
  Below the star, its swaged end drops about 6" (`overlap` 150 mm: only the swage fits inside) into a post of the
  same rail, strapped up the trunk every 2-3 ft and standing on a rebar stake; one bolt through both. Every rail
  goes swaged end down. The star is built on the ground around its spindle and carried up whole.
  - Why top rail, not 1/2" galvanized pipe (the user's first thought, confirmed 2026-12-12): steel pipe sizes don't
    slide into each other, and with a 5 ft star ~3.5 ft over the top strap a 50 mph gust (~30 lb on ~4 sq ft) bends
    1/2" pipe close to yield; top rail has about three times the margin and costs less.
- **Lights:** the user's own, zip-tied along the outline: star 1, 2, then 3, each loop starting and ending at the
  center hub, plug cord down the post. About 46 ft of outline (amendment).

## Cut list (from `layout.segments`, `out/cut_list.csv`)

Pipes are cut `cut_slack` 2 mm under socket bottom to socket bottom so each loop closes, then rounded down to a
whole 1/4" (`cut_step`, amendment).

| Piece | Count | mm | Between |
| --- | --- | --- | --- |
| A | 18 | 406.4 (16") | tip and valley |
| C | 6 | 349.25 (13-3/4") | top hub and shoulder valleys |
| D | 12 | 171.45 (6-3/4") | center hub to leg tips, two per pipe under a coupler |
| Spindle | 1 | 1473 (58") | top hub floor, through the center hub, 450 mm gap, 150 mm into the post |

Four 10 ft sticks (3 mm kerf, at least 50 mm `offcut` left on each): 5 A + C + 3 D twice, 4 A + 2 C + 3 D twice;
about 5" and 7" left on them. Buy a fifth as a spare.

## Build order

1. Fit coupon: five PVC rings (0.2-0.8 mm clearance, 1-5 notches) and three top rail rings (0.3-0.7). Pick the
   snug ones and set `pvc_fit`, `rail_fit`.
2. Tips, valleys and couplers (a plate each).
3. Size the top rail: with calipers on the plain end, or (no calipers) print the rail gauge, a sleeve whose bore
   narrows from 36 mm at the rim by 0.1 mm per mm; push the plain end in until it stops, mark it at the rim, and
   measure end to mark: `parts.gauge_od` turns the depth into `rail_od`. Then print the hubs.
4. Cut the PVC and the spindle. Slide the center hub onto the spindle and drill and bolt it, then set the top
   hub on the spindle's end.
5. Each half-star from the top hub down: pipe C, valley, A, tip, A, valley, A, leg tip, then the two D pieces
   with a coupler; drill and tie (or screw, at the hubs) each socket.

## Amendments

### 2026-12-12: independent review before printing

- Hub tie holes couldn't be drilled (neighbors in the way) or tied (3.9 mm gap): hubs take screws instead.
- Valley and center-hub teardrop bores left a 0.47 mm wall at their peak: the outside peaks over them now.
- Valley bores broke into each other (the web was sized to the round bore): socket depth now measured to the
  teardrop's peak, valley d 11.1 -> 12.9, A and C pipes 1.9 mm shorter.
- Loops couldn't close with push fits: the six center-hub pipes are split under slip couplers.
- Spindle overlap 305 -> 150: only the swaged end fits inside the post.
- 10 mm brims (was 5).

### 2026-12-13: 46" instead of 5 ft

The user asked for 4 ft, easier to get up into the tree. At 4 ft the PVC needs five sticks with the fifth for one
6" piece, and three sticks cut to within 5/8"; at 46" it is four sticks with 4-6.5" left on each, so 46". The
connectors don't change (their angles and the pipe set them, not the size); the spindle is 58". `sticks` now
spreads the cuts so every stick keeps an offcut (first-fit left 13 mm on the last).

### 2026-12-13: fit coupon results

PVC: ring 1, 0.2 mm clearance, fit right, so `pvc_fit` 0.5 -> 0.2 (bores 26.87 mm). Top rail: all three rings far
too loose, so the user's rail is well under the nominal 1.375"; the hubs wait for its measured outside. The
tighter bores move the socket bottoms out a little: cuts 410.0, 349.5, 173.5.

### 2026-12-13: no calipers, a rail gauge; tips and valleys on their point

The user has no calipers, so the top rail is sized with a printed taper gauge (`parts.rail_gauge`, its own plate):
1.375" rail stops 0.42" deep, 1.315" 1.02", 1.25" 1.67". It reads the rail as this printer prints a bore, which is
what the hubs need. The user asked why the tips started so far up: the 17.6 mm post under each point is gone, the
point sits on the bed (tips 91 -> 73 cm3, valleys 47 -> 28; the star's points 17.6 mm less stubby). The solid stem
above the point stays: at 36 degrees the two bores only get a web apart 45 mm out.
The top hub the same (the user: "a long cylinder before it V's"): its spindle sleeve now starts where the spindle's
bore does (`top_floor`), on a 40-degree cone, and the six tubes come down to a rounded point on the bed under it.

### 2026-12-14: the rail is 33 mm, a 34 mm bore

The user measured the top rail at 33 mm with a ruler and asked for a 34 mm bore, loose enough to slip on (the
center hub is bolted anyway): `rail_od` 33.0, `rail_fit` 1.0. The thinner spindle lets the top hub's sockets
come 2.3 mm closer to the point, so the C pipes are 2 mm longer: 351.5 mm (13-13/16").

### 2026-12-14: center hub screw holes off the keel

Bambu Studio said center_1 needed support ("floating regions"): each screw hole went straight down through its
socket's keel ridge, so the ridge past the hole started in mid-air. The holes now turn round the side, past the
keel's flats (`holes`), and the slicer test fails on any Bambu warning (cadkit `slice_report` reads them from
its log); every plate slices with none.

Lights (2026-12-14): zip ties for now; a snap clip on the pipe was offered and can come later. One string per star
(each loop 15.4 ft, a 50-light mini string), strings joined at the center hub. Two ties an edge: mid-edge and 2"
from the valley end, since a taut string cuts across an inside corner but pulls itself round a tip; 60 in all.
Printable sheet: `docs/lights.pdf`.

Cuts to whole quarter inches (2026-12-14): the user asked for sizes easy to mark on a tape. Each cut rounds
down to a whole 1/4" (`cut_step`): A 16" (was 16-1/8", 3.6 mm shorter), C 13-3/4" (2.3 mm), D 6-3/4" (2.1 mm).
Down, never up: a short pipe just sits shy of its socket bottom (1-2 mm at each end, ~30 mm of the 32 still
engaged), a long one would stop the loop closing. The D pieces go home in their connectors and the gap under the
coupler grows from 40 to 44 mm; the coupler still covers 30 mm of each. Same four sticks, 5-7" left on each.
