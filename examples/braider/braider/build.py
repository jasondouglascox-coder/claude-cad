"""uv run python -m braider.build [--out out] [--tau 0.1]: a STEP per part for CAD, the assembly as STEP, shaded
renders and the top-view animation in out/render/ (copy them to docs/images/ after a visible change)."""
import argparse
import sys
from pathlib import Path

from build123d import Compound, export_step

from braider import assembly, look, topview
from braider.params import P


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="braider.build")
    ap.add_argument("--out", default="out")
    ap.add_argument("--tau", type=float, default=0.1, help="crank position for the assembly, in gear turns")
    a = ap.parse_args(argv)
    out = Path(a.out)
    (out / "step").mkdir(parents=True, exist_ok=True)
    for name, part in assembly.prototypes(P).items():
        part.label = name
        export_step(part, out / "step" / f"{name}.step")
    placed = []
    for name, shape in assembly.placed_parts(P, a.tau):
        shape.color = assembly.color(name)
        placed.append(shape)
    export_step(Compound(children=placed, label="braider"), out / "step" / "assembly.step")
    for path in look.render_all(out / "render", P, a.tau):
        print(path)
    print(topview.write_gif(out / "render" / "topview.gif"))
    print(f"wrote {out}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
