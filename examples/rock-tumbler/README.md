# rock-tumbler

A replacement barrel for a small rotary rock tumbler, in green PLA, sized for a handful of garnets: a 70 ml
chamber (Ø50 inside), so the stones fill it two thirds. The cap is the wheel end: a Ø85 tread on the rubber drive
wheel, which turns the barrel. The cup screws into it and reaches the left slot on a hollow foot. 5 mm axle pins
drop into the cradle's pivot slots, 122 mm tip to tip.

<img src="docs/images/iso.png" width="32%" alt="the barrel on its drive wheel"> <img src="docs/images/section.png" width="32%" alt="cut in half: thread, gasket gap, pin sockets"> <img src="docs/images/plate.png" width="32%" alt="the plate as printed">

```bash
uv sync
uv run pytest -n 6                     # print checks, fit in the cradle, the plate through Bambu (~15 s)
uv run python -m rock_tumbler.build    # out/plates/tumbler_1.3mf, out/step, out/render
```

## Print and put together

- One plate, ~124 g of green PLA (slot 1), printed solid (100% infill, 4 walls, set in the project) so water can't
  wick through; a brim holds the cup's foot down while it prints standing 96 mm tall.
- Push a pin into the socket on each end (flat side doesn't matter), with a drop of superglue. Two spares.
- Gasket: a ring cut from an inner tube or sheet rubber, 48 mm outside and 43.5 mm inside, laid in the cap.
  Without one, wrap the neck's thread in PTFE tape. Screw the cap on hand tight (the tread is the handle).
- Fill: stones to about two thirds, grit, water to just below the top of the stones.
- The cap (the wide end) goes on the right, over the drive wheel.

Decisions: `docs/specs/2026-12-01-barrel.md`. Measurements: `docs/measurements.md`.
