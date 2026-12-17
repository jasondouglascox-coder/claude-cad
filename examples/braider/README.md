# Braider

![The braider at a third of a turn: three carriers on two horn gears, strands rising to the braid point](docs/images/iso.png)
![Top view, carriers in motion](docs/images/topview.gif)
![Plate and bridge hidden: the spoked spur gears under the horn discs, the knob on A](docs/images/works.png)

A hand-turned 3-strand braider (a plait, the ordinary hair braid), worked out to see whether it can be done with
gears and no hooks. It can: it's a tiny maypole braiding machine. This
is the lean proof of concept, for yarn: **48 g of PLA** (Bambu's estimate), one plate, one color.

**How it braids.** Each strand is tied to a carrier. Two horn gears sit side by side, A turning
clockwise and B counter-clockwise, and the carriers ride a figure-8 groove: once round A, across the middle, once
round B, back across. Nothing pushes a strand sideways: the gears carry the *carriers* round each other. One loop
turns the strands one way and the other loop the other way, so above the machine the strands cross
left-over-middle, then right-over-middle: a plait. (A single spinning disc gives a rope twist, whatever its gears
do; `tests/test_layout.py` checks the crossings alternate and that a same-way design fails the check.)

**The handover.** At the middle point P both gears' notches meet round a carrier, and its foot (two nubs riding
the groove) carries it straight through an X where the two paths cross at 60 degrees, onto the other gear. The
notches are exactly what the carriers sweep through in each gear's turning frame, so they're snug where a carrier
rides with its gear and open out where it comes and goes; some gear wall is always within 1 mm behind every
carrier. The two horn discs sit at different heights so they can overlap at P.

**Held down.** The strands pull the carriers up. On A's loop disc A sits just over each foot; on B's loop a keeper
flange on the post, riding in the gap between the discs, sits just under disc B. Either way a carrier can lift less
than half a nub's height (`tests/test_assembly.py` lifts each one and checks it hits a disc).

**The yarn** runs from each post's eyelet up to where the braid forms above the middle, not through the plate.

## Parts

| part | qty | notes |
| --- | --- | --- |
| track plate | 1 | groove up; a skinny figure-8 band on spokes, 144 x 61 mm |
| bridge | 1 | a cross on the table: the gears turn on its pins, its four legs hold the plate |
| gear A, gear B | 1 each | 40 teeth, spoked, D-shaft standing up (A's runs up into the knob) |
| knob | 1 | slides onto A's shaft above the carriers: turn it by hand |
| horn disc A, B | 1 each | printed face down, hub up; B's hub is taller |
| foot, post | 3 each | foot printed nubs up, post pressed into it; the post's keeper flange rides between the discs |

Assembly: gears up through the plate from below, **A and B turned so their shaft flats face each other** as they
mesh (that sets every notch pair meeting at P), bridge under them with its pins in their pivot holes and its pegs in
the plate. Disc A onto its shaft; feet into the groove and posts pressed in, through disc A's notches on A's side;
then disc B down over the posts on B's side; knob on A. Tie a strand (about 50 cm of yarn) through each eyelet, tie
the three far ends together to something about 30 cm above the middle, and turn the knob. Lower the top tie as
the plait grows.

## Build and test

```bash
uv sync
uv run pytest -n 6                    # kinematics, every part printable, no clashes, carriers held, Bambu slice
uv run python -m braider.build        # STEP per part + assembly, the plate (out/plates/), renders, animation
```

Spec: `docs/specs/2026-12-17-braider.md`. Not yet done: an independent review before printing, and anything for
real hair (see the spec).
