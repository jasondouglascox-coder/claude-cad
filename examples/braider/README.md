# Braider

![The braider at a third of a turn: three carriers on two horn gears, strands rising to the braid point](docs/images/iso.png)
![Top view, carriers in motion](docs/images/topview.gif)
![Plate and tray hidden: the spur gears under the horn gears and the crank](docs/images/works.png)

A hand-crank 3-strand braider (a plait, the ordinary hair braid), worked out to see whether it can be done with
gears and no hooks. It can: it's a tiny maypole braiding machine.

**How it braids.** Each strand comes off a spool on a carrier. Two horn gears sit side by side, A turning
clockwise and B counter-clockwise, and the carriers ride a figure-8 groove: once round A, across the middle, once
round B, back across. Nothing pushes a strand sideways: the gears carry the *spools* round each other. One loop
turns the strands one way and the other loop the other way, so above the machine the strands cross
left-over-middle, then right-over-middle: a plait. (A single spinning disc gives a rope twist, whatever its gears
do; `tests/test_layout.py` checks the crossings alternate and that a same-way design fails the check.)

**The handover.** At the middle point P both gears' notches meet round a carrier, and its foot (two nubs riding
the groove) carries it straight through an X where the two paths cross at 60 degrees, onto the other gear. The
notches are exactly what the carriers sweep through in each gear's turning frame, so they're snug where a carrier
rides with its gear and open out where it comes and goes; some gear wall is always within 1 mm behind every
carrier. The two horn discs sit at different heights so they can overlap at P.

## Parts

| part | qty | notes |
| --- | --- | --- |
| track plate | 1 | groove up; 201 x 80 mm |
| tray | 1 | gears turn on pins in its floor; the plate sits on its walls |
| gear A, gear B | 1 each | 40 teeth, D-shaft standing up |
| gear C + crank | 1 each | 46-tooth crank gear meshing A |
| horn disc A, B | 1 each | printed face down, hub up; B's hub is taller |
| foot, post, bobbin | 3 each | foot printed nubs up, post pressed into it |

Assembly: gears onto the tray's pins, **A and B turned so their shaft flats face each other**, then mesh them (that
sets every notch pair meeting at P); C anywhere. Plate on, discs onto the shafts, carriers into the notches with
their nubs in the groove, bobbins on. Tie the three strands together above P and crank.

## Build and test

```bash
uv sync
uv run pytest -n 6                    # kinematics, every part printable, no clashes through the cycle
uv run python -m braider.build        # STEP per part + assembly, renders and the animation in out/render/
```

Spec: `docs/specs/2026-12-17-braider.md`. Not yet done: build plates through Bambu, a fit test of the handover, and
anything for real hair (see the spec).
