"""Shaded renders of the machine: python -m braider.look [tau]."""
import sys
from math import atan2, degrees, hypot
from pathlib import Path

from build123d import Cylinder, Pos, Rot, Align

from braider import assembly, layout, parts
from braider.params import P, Params


def strands(p: Params, tau: float, height: float = 70.0):
    """Each strand from its eyelet up to the braid point above P, as a thin rod."""
    z = parts.post_z(p)["eye"]
    out = []
    for k in range(p.carriers):
        x, y = layout.carrier_xy(p, layout.phase(p, tau, k))
        dx, dy, dz = -x, -y, height - z
        L = (dx * dx + dy * dy + dz * dz) ** 0.5
        tilt = degrees(atan2(hypot(dx, dy), dz))
        rod = Cylinder(0.6, L, align=(Align.CENTER, Align.CENTER, Align.MIN))
        out.append((Pos(x, y, z) * Rot(0, 0, degrees(atan2(dy, dx))) * Rot(0, tilt, 0) * rod, assembly.STRANDS[k % 3]))
    return out


def render_all(out: Path, p: Params = P, tau: float = 0.1) -> list[Path]:
    from cadkit.render import render
    items = [(s, assembly.color(n)) for n, s in assembly.placed_parts(p, tau)] + strands(p, tau)
    paths = []
    for name, view in (("iso", (0.55, -1.0, 0.75)), ("top", (0, 0, 1))):
        path = out / f"{name}.png"
        render(items, path, view=view, px=1100, crop=True)
        paths.append(path)
    inside = [(s, assembly.color(n)) for n, s in assembly.placed_parts(p, tau) if n not in ("track_plate", "bridge")]
    path = out / "works.png"  # plate and bridge hidden: the gear train under the horn gears
    render(inside + strands(p, tau), path, view=(0.55, -1.0, 0.45), px=1100, crop=True)
    paths.append(path)
    return paths


if __name__ == "__main__":
    tau = float(sys.argv[1]) if len(sys.argv) > 1 else 0.1
    for path in render_all(Path("out/render"), P, tau):
        print(path)
