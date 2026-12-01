"""uv run python -m rock_tumbler.build [--out out]: STEP for CAD, one green plate for your slicer (cup, cap, pins,
printed solid so the barrel holds water, a brim round the cup's tall foot), and shaded previews in out/render (iso.png: assembled on the drive wheel;
section.png: cut in half; plate.png: as printed) to copy to docs/images/ after a visible change."""
import argparse
import sys
from pathlib import Path

from build123d import Align, Box, Color, Compound, Pos, Rot, export_step

from cadkit import bambu3mf
from cadkit.export import write_plates
from cadkit.plates import Plate, pack
from cadkit.render import render
from rock_tumbler.assembly import cradle, placed_parts
from rock_tumbler.params import P
from rock_tumbler.parts import cap_centered, cup_centered, pin, ring

# solid all through: sparse infill wicks water out through the walls; four walls round every surface besides. A
# brim holds the cup's Ø40 foot down while it stands 96 mm tall on a bed that slings
SLICER = {"sparse_infill_density": "100%", "wall_loops": "4", "brim_type": "no_brim"}
RING = SLICER | {"wall_loops": "3", "wall_generator": "arachne"}  # the tread ring: three lines, all wall
CUP = {"brim_type": "outer_only", "brim_width": str(P.brim)}  # the cup alone: a brim on the pins or tread is flash
GREEN, LIGHT, PIN, CRADLE = Color(0.31, 0.54, 0.18), Color(0.45, 0.68, 0.3), Color(0.9, 0.9, 0.9), \
    Color(0.25, 0.25, 0.25)


def pin_items() -> list[tuple[str, object]]:
    """Each pin and a spare of it."""
    return [(f"pin_{n:g}{s}", pin(P, n)) for n in P.pin_lens for s in ("", "_spare")]


def plate_items() -> list[tuple[str, object]]:
    return [("cup", cup_centered(P)), ("cap", cap_centered(P))] + pin_items()


def plates() -> list[Plate]:
    """The whole barrel, and the pins alone (for a barrel already printed)."""
    beds = pack(plate_items(), P.printer)
    whole = [Plate(f"tumbler_{n + 1}", 1, items, settings=SLICER) for n, items in enumerate(beds)]
    pins = [Plate("pins", 1, items, settings=SLICER) for items in pack(pin_items(), P.printer)]
    rings = [(f"ring_{k + 1}", ring(P, k)) for k in range(len(P.ring_fits))]
    return whole + pins + [Plate("ring", 1, items, settings=RING) for items in pack(rings, P.printer)]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rock_tumbler.build")
    ap.add_argument("--out", default="out")
    out = Path(ap.parse_args(argv).out)
    (out / "step").mkdir(parents=True, exist_ok=True)
    for name, part in [("cup", cup_centered(P)), ("cap", cap_centered(P))] + [(f"pin_{n:g}", pin(P, n))
                                                                              for n in P.pin_lens]:
        export_step(part, out / "step" / f"{name}.step")
    settings = bambu3mf.write_settings(out / "bambu_project_settings.config", list(P.filaments))
    write_plates(plates(), out / "plates", out / "plates.csv", lambda name: P.filament, settings=settings,
                 object_settings=lambda name: CUP if name == "cup" else {})

    level = Rot(0, 90, 0)  # the barrel's axis along X, as it sits in the cradle; down is -Y -> turn to -Z
    turn = Rot(90, 0, 0) * level
    colors = {"cup": GREEN, "cap": LIGHT, "pin_right": PIN, "pin_left": PIN}
    barrel = [(turn * s, colors[n]) for n, s in placed_parts(P)]
    wheel = [(turn * s, CRADLE) for n, s in cradle(P) if n == "wheel"]
    render(barrel + wheel, out / "render" / "iso.png", view=(0.6, -1, 0.5), px=800, crop=True)
    half = Box(4 * P.length, 4 * P.length, 4 * P.length, align=(Align.CENTER, Align.MIN, Align.CENTER))
    render([(s & half, c) for s, c in barrel], out / "render" / "section.png", view=(0.35, -1, 0.45), px=800, crop=True)
    bed = plates()[0].items
    render([(s, GREEN) for _, s in bed], out / "render" / "plate.png", view=(0.5, -1, 0.9), px=800, crop=True)
    print(f"wrote {out}/ (plates.csv lists what to print)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
