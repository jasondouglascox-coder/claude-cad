"""The star put together: every connector moved from its print orientation onto its corner, the pipes seated in
their sockets (centered, the cut slack split between the ends), the closing pipes' pieces under their couplers,
and the spindle up the axis."""
import functools

import numpy as np
from build123d import Align, Cylinder, Location, Plane, Pos, Shape, Vector

from tree_star import layout, parts
from tree_star.params import P, Params

MIN = (Align.CENTER, Align.CENTER, Align.MIN)


def place(p: Params, c) -> Location:
    """Print orientation -> the connector's corner. Tips and valleys: the print's +Z goes along the bisector of
    their sockets, +X toward the first socket's side. Hubs hang upside down: +Z goes down, azimuths mirror (the
    sockets sit every 180/stars degrees, so they land on the pipes either way)."""
    if c.kind == "coupler":
        mid = Vector(0, 0, layout.coupler_length(p) / 2)
        return Location(Plane(origin=Vector(*c.xyz), z_dir=Vector(*c.dir))) * Pos(*-mid)
    v, _ = parts.print_sockets(p, c.kind)
    if c.kind in ("tip", "valley"):
        a, b = np.array(c.dirs[0]), np.array(c.dirs[1])
        z = (a + b) / np.linalg.norm(a + b)
        x = (a - b) / np.linalg.norm(a - b)
    else:
        z, x = np.array([0.0, 0, -1]), np.array([1.0, 0, 0])
    return Location(Plane(origin=Vector(*c.xyz), x_dir=Vector(*x), z_dir=Vector(*z))) * Pos(*[-q for q in v])


@functools.cache
def _proto(p: Params, kind: str) -> Shape:
    return parts.make(p, kind)


def pipe(p: Params, q: layout.Segment) -> Shape:
    start = Vector(*q.start) + Vector(*q.dir) * q.offset
    out = Plane(origin=start, z_dir=Vector(*q.dir)) * Cylinder(p.pvc_od / 2, q.length, align=MIN)
    out.label = "pipe"
    return out


def bit_path(p: Params, center, direction, length: float = 60.0, start: float | None = None) -> Shape:
    """In print orientation: a 1/4" bit and the drill's nose (twice as wide past 25 mm) outward along a hole, from
    start (default: just outside the pipe in the socket) away from the socket's axis."""
    d = Vector(*direction).normalized()
    start = Vector(*center) + d * (p.pvc_od / 2 + 0.5 if start is None else start)
    bit = Plane(origin=start, z_dir=d) * Cylinder(6.35 / 2, 25, align=MIN)
    nose = Plane(origin=start + d * 25, z_dir=d) * Cylinder(6.35, length - 25, align=MIN)
    return bit + nose


def spindle(p: Params) -> Shape:
    top = p.height - p.top_floor
    out = Pos(0, 0, top - layout.spindle_length(p)) * Cylinder(p.rail_od / 2, layout.spindle_length(p), align=MIN)
    out.label = "spindle"
    return out


def placed(p: Params = P) -> list[tuple[str, Shape]]:
    out = [(c.name, place(p, c) * _proto(p, c.kind)) for c in layout.connectors(p) + layout.couplers(p)]
    out += [(q.name, pipe(p, q)) for q in layout.segments(p)]
    return out + [("spindle", spindle(p))]
