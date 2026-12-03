"""uv run python -m earring_tree.build [--out out]: STEP for CAD, Bambu Studio plates (the tab in red PLA; the lid red
with green baubles, one swap), and shaded previews in out/render/ (front.png, iso.png, lid.png, both.png; copy them
to docs/images/ after a visible change)."""
import argparse
import sys
from pathlib import Path

from build123d import Color, Pos, export_step

from cadkit import paint

from cadkit import bambu3mf
from cadkit.export import write_plates
from cadkit.plates import Plate, pack
from cadkit.render import render
from earring_tree.params import P
from earring_tree.parts import lid, tree

RED = Color(0.78, 0.06, 0.18)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="earring_tree.build")
    ap.add_argument("--out", default="out")
    out = Path(ap.parse_args(argv).out)
    t = tree(P)
    step = out / "step" / "earring_tree.step"
    step.parent.mkdir(parents=True, exist_ok=True)
    export_step(t, step)
    ams = bambu3mf.write_settings(out / "bambu_project_settings.config", list(P.filaments))
    plates = [Plate(f"earring_tree_{n + 1}", 1, items) for n, items in enumerate(pack([("earring_tree", t)], P.printer))]
    lid_c = lid(P)
    body, balls = lid_c.children
    paint.export_step(paint.painted(body, body.color, balls, balls.color), out / "step" / "tree_lid.step")
    plates += [Plate(f"tree_lid_{n + 1}", 1, items, color_changes=1)
               for n, items in enumerate(pack([("tree_lid", lid_c)], P.printer))]
    filament = {"baubles": P.filament_green}
    write_plates(plates, out / "plates", out / "plates.csv", lambda name: filament.get(name, P.filament_red),
                 settings=ams)
    render([(t, RED)], out / "render" / "front.png", view=(0, 0, 1), px=600, crop=True)
    render([(t, RED)], out / "render" / "iso.png", view=(0.4, -0.7, 0.8), px=600, crop=True)
    lid_parts = [(b, b.color) for b in lid_c.children]
    render(lid_parts, out / "render" / "lid.png", view=(0.4, -0.7, 0.8), px=600, crop=True)
    beside = [(Pos(P.width + 12, 0, 0) * b, col) for b, col in lid_parts]
    render([(t, RED)] + beside, out / "render" / "both.png", view=(0.3, -0.8, 0.9), px=800, crop=True)
    print(f"wrote {out}/ (plates.csv lists what to print)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
