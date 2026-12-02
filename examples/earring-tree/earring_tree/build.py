"""uv run python -m earring_tree.build [--out out]: STEP for CAD, a Bambu Studio plate that opens in red PLA, and
shaded previews in out/render/ (front.png, iso.png; copy them to docs/images/ after a visible change)."""
import argparse
import sys
from pathlib import Path

from build123d import Color, export_step

from cadkit import bambu3mf
from cadkit.export import write_plates
from cadkit.plates import Plate, pack
from cadkit.render import render
from earring_tree.params import P
from earring_tree.parts import tree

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
    write_plates(plates, out / "plates", out / "plates.csv", lambda name: P.filament_red, settings=ams)
    render([(t, RED)], out / "render" / "front.png", view=(0, 0, 1), px=600, crop=True)
    render([(t, RED)], out / "render" / "iso.png", view=(0.4, -0.7, 0.8), px=600, crop=True)
    print(f"wrote {out}/ (plates.csv lists what to print)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
