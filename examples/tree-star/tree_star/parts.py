"""Connectors in PRINT orientation (flat on Z = 0), and the fit coupon's rings.

Tips and valleys stand on their point (the round end sliced flat by the bed), their two sockets opening up and out in the XZ plane, tie holes
along Y. The hubs print upside down from how they hang, so every socket and the spindle bore open upward; their
sockets take a screw through the outer wall instead of a tie. Couplers stand on end. Sockets tilted past the
overhang limit (the valleys' and the center hub's, 54 degrees from vertical) get a teardrop bore (peak up), with
the outside peaked over it so the wall stays whole, and a teardrop keel under; tie and bolt holes are horizontal
teardrops with their bottoms on layers."""
import math

from build123d import Align, Box, Circle, Cone, Cylinder, Location, Part, Plane, Pos, Sphere, Vector, extrude

from cadkit.shapes import poly
from tree_star import layout
from tree_star.params import P, Params

MIN = (Align.CENTER, Align.CENTER, Align.MIN)


def _v(t) -> Vector:
    return Vector(*t)


def _perp(a: Vector) -> Vector:
    """Any unit vector square to a."""
    ref = Vector(1, 0, 0) if abs(a.X) < 0.9 else Vector(0, 1, 0)
    return a.cross(ref).normalized()


def _up(a: Vector) -> Vector | None:
    """The direction square to a that points most nearly up (None for a vertical a)."""
    u = Vector(0, 0, 1) - a * a.Z
    return u.normalized() if u.length > 1e-9 else None


def _tube(p: Params, origin, axis, length: float, r: float, peak: int = 0, both: bool = False) -> Part:
    """A cylinder from origin along axis. peak=+1 adds a teardrop toward the up side (a bore's ceiling), -1 toward
    the down side (a keel under the outside), where the axis tilts past the overhang limit (layout.teardrop_psi).
    both=True peaks both ways in one profile (an outside over a teardrop bore): fusing two tubes that share their
    round surface dropped the socket wall without an error."""
    a = _v(axis).normalized()
    up = _up(a)
    psi = layout.teardrop_psi(p, math.degrees(math.acos(max(-1.0, min(1.0, a.Z))))) if peak and up else None
    x = up * peak if psi else _perp(a)
    sk = Circle(r)
    if psi:
        c, s = r * math.cos(psi), r * math.sin(psi)
        sk = sk + poly((0, s), (c, s), (r / math.cos(psi), 0), (c, -s), (0, -s))
        if both:
            sk = sk + poly((0, -s), (-c, -s), (-r / math.cos(psi), 0), (-c, s), (0, s))
    return extrude(Plane(origin=_v(origin), x_dir=x, z_dir=a) * sk, length)


def _r_out(p: Params) -> float:
    return layout.bore_r(p) + p.wall


def print_sockets(p: Params, kind: str) -> tuple[tuple, list[tuple]]:
    """(vertex, socket directions) in print orientation."""
    if kind in ("tip", "valley"):
        h = math.radians(18 if kind == "tip" else 54)
        return (0, 0, 0), [(math.sin(h), 0, math.cos(h)), (-math.sin(h), 0, math.cos(h))]
    a = math.radians(layout.hub_tilt(p, kind))
    dirs = [(math.sin(a) * math.cos(math.radians(60 * j * 3 / p.stars)),
             math.sin(a) * math.sin(math.radians(60 * j * 3 / p.stars)), math.cos(a)) for j in range(2 * p.stars)]
    return ((0, 0, 0) if kind == "top" else (0, 0, p.collar)), dirs


def tie_hole(p: Params, kind: str, i: int) -> tuple[tuple, tuple]:
    """(center, direction) of socket i's cross hole: halfway down the socket, square to the socket's vertical
    plane, so horizontal as printed."""
    v, dirs = print_sockets(p, kind)
    a = _v(dirs[i])
    c = _v(v) + a * (layout.socket_d(p, kind) + p.socket_depth / 2)
    low = p.printer.snap(c.Z - p.tie_d / 2)  # the hole's bottom on a layer, so no layer splits
    c = _v(v) + a * ((low + p.tie_d / 2 - v[2]) / a.Z)
    t = Vector(0, 0, 1).cross(a).normalized()
    return tuple(c), tuple(t)


def spindle_span(p: Params, kind: str) -> tuple[float, float]:
    """Z range of the spindle's bore as printed: the top hub's is blind (floor at top_floor), the center hub's
    goes right through."""
    if kind == "top":
        return p.top_floor, _sleeve_top(p, kind)
    return 0.0, make(p, kind).bounding_box().max.Z


def _sleeve_top(p: Params, kind: str) -> float:
    v, dirs = print_sockets(p, kind)
    d = layout.socket_d(p, kind)
    if kind == "top":
        return p.printer.snap((d + p.socket_depth) * dirs[0][2])
    return p.printer.snap(p.collar + layout.rail_bore_r(p))


def bolt_hole(p: Params) -> tuple[float, tuple]:
    """Center hub: (height, direction) of the bolt across the collar, between two sockets."""
    t = math.radians(90 / p.stars)
    z = p.printer.snap(p.collar / 2 - p.bolt_d / 2) + p.bolt_d / 2  # bottom on a layer
    return z, (math.cos(t), math.sin(t), 0.0)


def _hole(p: Params, center, direction, length: float, r: float) -> Part:
    """A horizontal teardrop hole centered on center."""
    d = _v(direction).normalized()
    return _tube(p, _v(center) - d * (length / 2), d, length, r, peak=+1)


def holes(p: Params, kind: str) -> list[tuple[tuple, tuple, bool]]:
    """(center on the socket axis, direction, through?) per socket. Tips, valleys and couplers: a tie hole through
    both walls. Hubs: a screw hole through the outer wall only (on the side away from the axis), since the
    neighbors leave no room to drill across or to loop a tie; under a keel, turned round the side off it (a hole
    through the keel's ridge leaves the ridge past it starting in mid-air)."""
    if kind == "coupler":
        L = layout.coupler_length(p)
        zs = [p.printer.snap(z - p.tie_d / 2) + p.tie_d / 2 for z in (p.socket_depth / 2, L - p.socket_depth / 2)]
        return [((0, 0, z), (0, 1, 0), True) for z in zs]
    if kind in ("tip", "valley"):
        return [tie_hole(p, kind, i) + (True,) for i in range(2)]
    v, dirs = print_sockets(p, kind)
    psi = layout.teardrop_psi(p, layout.print_tilt(p, kind))
    turn = 0.0  # from straight down (as printed): round the side, clear of a keel's flats and ridge
    if psi:
        turn = psi + math.asin(p.screw_d / 2 / _r_out(p)) + math.radians(15)
    out = []
    for a in dirs:
        a = _v(a)
        c = _v(v) + a * (layout.socket_d(p, kind) + p.socket_depth / 2)
        down, side = -_up(a), a.cross(_up(a)).normalized()
        out.append((tuple(c), tuple(down * math.cos(turn) + side * math.sin(turn)), False))
    return out


def bores(p: Params, kind: str) -> list[Part]:
    """The socket bores as cut (teardrops included)."""
    if kind == "coupler":
        return [Pos(0, 0, -1) * Cylinder(layout.bore_r(p), layout.coupler_length(p) + 2, align=MIN)]
    v, dirs = print_sockets(p, kind)
    d = layout.socket_d(p, kind)
    return [_tube(p, _v(v) + _v(a) * d, a, p.socket_depth + 1, layout.bore_r(p), peak=+1) for a in dirs]


def _hole_cut(p: Params, c, t, through: bool) -> Part:
    ro = _r_out(p)
    if through:
        return _hole(p, c, t, 2 * ro + 2, p.tie_d / 2)  # this socket only
    return _tube(p, c, t, 1.3 * ro + 2, p.screw_d / 2, peak=+1)  # out through the wall (and any keel)


def coupler(p: Params = P) -> Part:
    """A slip coupler: a plain tube with no stop inside, slid over the gap between a closing pipe's two pieces.
    Prints standing up; a tie hole near each end."""
    L, rb, ro = layout.coupler_length(p), layout.bore_r(p), _r_out(p)
    body = Cylinder(ro, L, align=MIN).cut(*bores(p, "coupler"), *[_hole_cut(p, *h) for h in holes(p, "coupler")])
    out = Part(body.solids())
    out.label = "coupler"
    return out


def make(p: Params = P, kind: str = "tip") -> Part:
    if kind == "coupler":
        return coupler(p)
    v, dirs = print_sockets(p, kind)
    d, ro = layout.socket_d(p, kind), _r_out(p)
    # a keel under a tilted socket, and a crown over its teardrop bore so the wall stays whole
    keep = [_tube(p, v, a, d + p.socket_depth, ro, peak=-1, both=True) for a in dirs]
    cut = bores(p, kind) + [_hole_cut(p, *h) for h in holes(p, kind)]
    if kind in ("tip", "valley"):
        keep.append(Pos(*v) * Sphere(ro + 0.3))  # rounds the tube ends over the point; the bed slices it flat
    else:
        rs = layout.rail_bore_r(p)
        top = _sleeve_top(p, kind)
        if kind == "top":  # the sleeve from where the spindle's bore starts, a 40-degree cone under it; the
            # tubes come down to a rounded point on the bed below that
            ro_s, h = rs + p.rail_wall, p.printer.snap(6.0)
            keep += [Pos(0, 0, p.top_floor) * Cylinder(ro_s, top - p.top_floor, align=MIN),
                     Pos(0, 0, p.top_floor - h) * Cone(ro_s - h * math.tan(math.radians(40)), ro_s, h, align=MIN),
                     Pos(*v) * Sphere(ro + 0.3)]
        else:
            keep.append(Cylinder(rs + p.rail_wall, top, align=MIN))
        if kind == "top":
            cut.append(Pos(0, 0, p.top_floor) * Cylinder(rs, 500, align=MIN))
        else:
            cut.append(Pos(0, 0, -1) * Cylinder(rs, 500, align=MIN))
            z, t = bolt_hole(p)
            cut.append(_hole(p, (0, 0, z), t, 2 * (rs + p.rail_wall) + 20, p.bolt_d / 2))
    body = keep[0].fuse(*keep[1:]).clean()
    body = body.cut(*cut).clean()
    body = body & Pos(0, 0, 0) * Box(1000, 1000, 1000, align=MIN)
    out = Part(body.solids())
    out.label = kind
    return out


def on_bed(part: Part) -> Part:
    """The part moved into the bed's positive corner, as a plate holds it."""
    bb = part.bounding_box()
    out = Pos(-bb.min.X, -bb.min.Y, 0) * part
    out.label = part.label
    return out


def fit_ring(p: Params, od: float, fit: float, k: int) -> Part:
    """A short socket of bore od + fit, k + 1 notches in its top rim to tell the rings apart."""
    r = (od + fit) / 2
    ring = Cylinder(r + p.ring_wall, p.ring_h, align=MIN) - Pos(0, 0, -1) * Cylinder(r, p.ring_h + 2, align=MIN)
    for i in range(k + 1):
        ang = 25 * i
        notch = Box(p.notch_w, 3 * p.ring_wall, 2 * p.notch_d, align=(Align.CENTER,) * 3)
        ring -= Location((0, 0, p.ring_h), (0, 0, ang)) * Pos(0, r + p.ring_wall / 2, 0) * notch
    out = Part(ring.solids())
    out.label = f"fit_{od:.2f}_{fit:.2f}"
    return out


def notches(ring: Part, p: Params) -> int:
    """Count a ring's rim notches: the pieces of a slab just under its top."""
    slab = Pos(0, 0, p.ring_h - p.notch_d / 2) * Box(500, 500, 0.2, align=(Align.CENTER,) * 3)
    return len((ring & slab).solids())


def gauge_depth(p: Params, od: float) -> float:
    """How far under the rail gauge's rim a rod of this diameter stops."""
    return (p.gauge_top - od) / p.gauge_taper


def gauge_od(p: Params, depth: float) -> float:
    """The rail gauge read back: a rod that went in this far (mm, rim to where it stopped) is this thick, as this
    printer prints a bore (so the hubs' bore made to it fits the same)."""
    return p.gauge_top - p.gauge_taper * depth


def rail_gauge(p: Params = P) -> Part:
    """A sleeve whose bore narrows going down, for sizing the top rail without calipers: push the rail's plain end
    in until it stops, mark it at the rim, measure end to mark. Wide end up, so the bore leans out (no overhang)."""
    h = p.gauge_h
    top, bottom = p.gauge_top / 2, gauge_od(p, h) / 2
    body = Cylinder(top + p.gauge_wall, h, align=MIN) - Pos(0, 0, -0.01) * Cone(bottom, top, h + 0.02, align=MIN)
    out = Part(body.solids())
    out.label = "rail_gauge"
    return out
