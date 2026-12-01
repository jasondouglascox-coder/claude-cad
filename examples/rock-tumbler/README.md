# rock-tumbler

A replacement barrel for a small rotary rock tumbler, in PLA: a Ø85 × 100 mm cup with a screw cap flush on one end,
and 5 mm axle pins that drop into the cradle's pivot slots. The barrel rests on the rubber drive wheel, which turns it.

<img src="docs/images/iso.png" width="32%" alt="the barrel on its drive wheel"> <img src="docs/images/section.png" width="32%" alt="cut in half: thread, gasket gap, pin sockets"> <img src="docs/images/plate.png" width="32%" alt="the plate as printed">

```bash
uv sync
uv run pytest -n 6                     # print checks, fit in the cradle, the plate through Bambu (~15 s)
uv run python -m rock_tumbler.build    # out/plates/tumbler_1.3mf, out/step, out/render
```

## Print and put together

- One plate, ~146 g of PLA, printed solid (100% infill, 4 walls, set in the project) so water can't wick through.
- Push a pin into the socket on each end (flat side doesn't matter), with a drop of superglue. Two spares.
- Gasket: a ring cut from an inner tube or sheet rubber, 77 mm outside and 72 mm inside, laid in the cap. Without
  one, wrap the neck's thread in PTFE tape. Screw the cap on hand tight.
- The cap goes on the left end, away from the drive wheel.

Decisions: `docs/specs/2026-12-01-barrel.md`. Measurements: `docs/measurements.md`.
