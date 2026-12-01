# rock-tumbler

A replacement barrel for a small rotary rock tumbler, in green PLA, sized for a handful of garnets: a 70 ml
chamber (Ø50 inside), so the stones fill it two thirds. The cap is the wheel end: a Ø85 tread on the rubber drive
wheel, which turns the barrel. The cup screws into it and reaches the left slot on a hollow foot. Axle pins
(4.6 mm, 20 and 25 mm long) drop into the cradle's 6 mm pivot slots.

<img src="docs/images/iso.png" width="32%" alt="the barrel on its drive wheel"> <img src="docs/images/section.png" width="32%" alt="cut in half: thread, gasket gap, pin sockets"> <img src="docs/images/plate.png" width="32%" alt="the plate as printed">

```bash
uv sync
uv run pytest -n 6                     # print checks, fit in the cradle, the plate through Bambu (~15 s)
uv run python -m rock_tumbler.build    # out/plates/tumbler_1.3mf (everything), pins.3mf (pins only), ring.3mf (tread rings), out/step, out/render
```

## Print and put together

- One plate, ~127 g of green PLA (slot 1), printed solid (100% infill, 4 walls, set in the project) so water can't
  wick through; a brim holds the cup's foot down while it prints standing 94 mm tall (the brim is on the cup only).
- Pins: 4.6 mm in 5.3 mm sockets, so they slide in. Glue each with gel superglue or epoxy (thin superglue won't
  fill the gap). The 20 mm pin goes in one end, the 25 mm pin in the other, wherever the barrel needs the extra
  reach. A spare of each. Already printed the barrel? Print `out/plates/pins.3mf` alone (~2 g).
- Barrel short of the wheel? `out/plates/ring.3mf` prints three sleeves for the tread, three lines (1.25 mm)
  thick, ~9 g each: bored 0.2, 0.4 and 0.6 mm over the Ø85 tread, notched 1, 2 and 3 times at one end. Push on
  the tightest that goes, flush with the cap's face, notched end toward the cup, and wick in a little superglue.
- Gasket: a disc 48 mm across with a 13 mm hole (it fits round the pin boss in the cap and centres itself), cut
  from an inner tube, sheet rubber, EVA foam or an old jar lid's seal. A cured bead of silicone on the neck's rim
  works too. PTFE tape alone won't hold water for days. Screw the cap on hand tight (the tread is the handle).
- Try it first: run it overnight with plain water, then add the stones and grit. Pencil a mark across the cap and
  cup first: the wheel turns the cup through the thread, so check the mark hasn't moved (the cap working loose).
- Rinse the hollow foot (open at the left end) when you clean up; grit collects in it.
- Fill: stones to about two thirds, grit, water to just below the top of the stones.
- The cap (the wide end) goes on the right, over the drive wheel. The barrel is 98 mm long between ends 100
  apart, so it has a millimetre of play at each end.

Decisions: `docs/specs/2026-12-01-barrel.md`. Measurements: `docs/measurements.md`.
