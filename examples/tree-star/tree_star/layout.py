"""The star's geometry as plain math (no CAD): vertices, connectors and their socket directions, socket depths,
pipe cut lengths, the stick plan and the spindle.

Assembly frame: Z up along the spindle, the leg tips on Z = 0. Star k lies in the vertical plane through the axis
at 180*k/stars degrees. In its plane a star's tips sit on radius R at 90 + 72i degrees and its valleys on radius
r_in at 126 + 72i, named T0 V0 T1 V1 ... T4 V4 counter-clockwise: T0 is the top point, V2 the notch between the
legs T2 and T3. T0 and V2 lie on the axis, shared by every star (the top and center hubs)."""
import math
from dataclasses import dataclass

import numpy as np

from tree_star.params import Params

C36, C72 = math.cos(math.radians(36)), math.cos(math.radians(72))
HUB = {"T0": "top", "V2": "center"}


@dataclass(frozen=True)
class Vertex:
    name: str  # T0..T4, V0..V4
    kind: str  # tip, valley, top, center
    xyz: tuple


@dataclass(frozen=True)
class Connector:
    name: str  # tip_<star>_<vertex>, valley_<star>_<vertex>, top, center
    kind: str
    xyz: tuple
    dirs: tuple  # unit vectors along each socket, away from the vertex


@dataclass(frozen=True)
class Coupler:
    name: str
    kind: str  # "coupler"
    xyz: tuple  # its middle
    dir: tuple  # along the pipe


@dataclass(frozen=True)
class Segment:
    """A piece of PVC as cut: a whole pipe, or one of the two pieces of a closing pipe."""
    name: str
    ends: tuple  # connector or coupler names
    start: tuple  # where it starts (its end in the first socket)
    dir: tuple
    length: float
    offset: float  # from the pipe's start (its first socket bottom + half the slack)


@dataclass(frozen=True)
class Pipe:
    name: str
    ends: tuple  # connector names, start first
    kinds: tuple
    start: tuple  # the vertex at ends[0]
    dir: tuple  # unit, toward ends[1]
    cut: float  # length to cut


def R(p: Params) -> float:
    """Tip radius: the top point to the leg tips is R (1 + cos 36)."""
    return p.height / (1 + C36)


def r_in(p: Params) -> float:
    """Valley radius of a regular five-point star."""
    return R(p) * C72 / C36


def edge(p: Params) -> float:
    """Tip to neighboring valley, vertex to vertex (pipe centerline)."""
    a, b = R(p), r_in(p)
    return math.sqrt(a * a + b * b - 2 * a * b * C36)


def plane_dir(p: Params, k: int) -> np.ndarray:
    t = math.radians(180 * k / p.stars)
    return np.array([math.cos(t), math.sin(t), 0.0])


def vertices(p: Params, k: int) -> list[Vertex]:
    e, zc = plane_dir(p, k), R(p) * C36
    out = []
    for i in range(5):
        for name, r, deg in ((f"T{i}", R(p), 90 + 72 * i), (f"V{i}", r_in(p), 126 + 72 * i)):
            u, w = r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))
            xyz = u * e + np.array([0, 0, w + zc])
            xyz[np.abs(xyz) < 1e-9] = 0.0
            out.append(Vertex(name, HUB.get(name, "tip" if name[0] == "T" else "valley"), tuple(xyz)))
    return out


def connector_name(k: int, v: Vertex) -> str:
    return v.kind if v.kind in ("top", "center") else f"{v.kind}_{k}_{v.name}"


def _unit(a, b) -> tuple:
    d = np.subtract(b, a)
    return tuple(d / np.linalg.norm(d))


def connectors(p: Params) -> list[Connector]:
    """One per corner; the top and center hubs once, with a socket per pipe from every star."""
    hubs: dict[str, list] = {"top": [], "center": []}
    out = []
    for k in range(p.stars):
        vs = vertices(p, k)
        for i, v in enumerate(vs):
            dirs = (_unit(v.xyz, vs[i - 1].xyz), _unit(v.xyz, vs[(i + 1) % 10].xyz))
            if v.kind in hubs:
                hubs[v.kind].extend(dirs)
            else:
                out.append(Connector(connector_name(k, v), v.kind, v.xyz, dirs))
    for kind, dirs in hubs.items():
        xyz = next(v.xyz for v in vertices(p, 0) if v.kind == kind)
        out.append(Connector(kind, kind, xyz, tuple(dirs)))
    return out


def hub_tilt(p: Params, kind: str) -> float:
    """Degrees between a hub's sockets and the axis, away from the star (top: down, center: down)."""
    d = next(c for c in connectors(p) if c.kind == kind).dirs[0]
    return math.degrees(math.acos(-d[2]))


def bore_r(p: Params) -> float:
    return (p.pvc_od + p.pvc_fit) / 2


def rail_bore_r(p: Params) -> float:
    return (p.rail_od + p.rail_fit) / 2


def print_tilt(p: Params, kind: str) -> float:
    """Degrees from vertical of a connector's sockets as printed (tips and valleys stand on their vertex; hubs
    print upside down, the same angle off the axis)."""
    return {"tip": 18.0, "valley": 54.0, "coupler": 0.0}.get(kind) or hub_tilt(p, kind)


def teardrop_psi(p: Params, tilt: float) -> float | None:
    """For a bore or tube tilted this many degrees from vertical: the half-angle (radians) of the teardrop that
    keeps its underside within max_overhang, or None when round is fine."""
    s, limit = math.sin(math.radians(tilt)), math.sin(math.radians(p.max_overhang))
    return math.acos(limit / s) if s > limit else None


def peak_r(p: Params, kind: str) -> float:
    """How far a socket's bore reaches on its up side as printed: the teardrop's peak, or the plain radius. On
    valleys the peaks face each other; on the center hub they face the spindle."""
    psi = teardrop_psi(p, print_tilt(p, kind))
    return bore_r(p) / math.cos(psi) if psi else bore_r(p)


def socket_d(p: Params, kind: str) -> float:
    """Vertex to socket bottom along a socket's axis: as close as the bores allow, the web between them (two
    sockets at an angle, measured to a teardrop's peak), or round the spindle and the neighbors (hubs)."""
    rb, rp = bore_r(p), peak_r(p, kind)
    if kind in ("tip", "valley"):
        h = math.radians(18 if kind == "tip" else 54)
        return (rp * math.cos(h) + p.web / 2) / math.sin(h)
    a = math.radians(hub_tilt(p, kind))
    spindle = (rail_bore_r(p) + p.web + rp * math.cos(a)) / math.sin(a)
    neighbors = (2 * rb + p.web) / (2 * math.sin(a) * math.sin(math.pi / (2 * p.stars)))
    return max(spindle, neighbors)


def pipes(p: Params) -> list[Pipe]:
    out = []
    for k in range(p.stars):
        vs = vertices(p, k)
        for i, a in enumerate(vs):
            b = vs[(i + 1) % 10]
            cut = edge(p) - socket_d(p, a.kind) - socket_d(p, b.kind) - p.cut_slack
            out.append(Pipe(f"pipe_{k}_{a.name}_{b.name}", (connector_name(k, a), connector_name(k, b)),
                            (a.kind, b.kind), a.xyz, _unit(a.xyz, b.xyz), cut))
    return out


def closing(q: Pipe) -> bool:
    """The last pipe of each half-star, built from the top hub down: the one into the center hub."""
    return "center" in q.kinds


def coupler_length(p: Params) -> float:
    return p.slip_gap + 2 * p.socket_depth


def couplers(p: Params) -> list[Coupler]:
    out = []
    for q in pipes(p):
        if closing(q):
            half = (q.cut - p.slip_gap) / 2
            mid = np.add(q.start, np.multiply(q.dir, socket_d(p, q.kinds[0]) + p.cut_slack / 2 + half + p.slip_gap / 2))
            out.append(Coupler(q.name.replace("pipe", "coupler"), "coupler", tuple(mid), q.dir))
    return out


def segments(p: Params) -> list[Segment]:
    """Every piece of PVC as cut and where it sits; a closing pipe is two pieces, slip_gap apart."""
    out = []
    for q in pipes(p):
        base = tuple(np.add(q.start, np.multiply(q.dir, socket_d(p, q.kinds[0]) + p.cut_slack / 2)))
        if not closing(q):
            cut = _round_down(p, q.cut)
            out.append(Segment(q.name, q.ends, base, q.dir, cut, (q.cut - cut) / 2))  # shy at both ends
            continue
        raw = (q.cut - p.slip_gap) / 2
        half, cp = _round_down(p, raw), q.name.replace("pipe", "coupler")
        # each piece home in its connector: the gap under the coupler takes what rounding left
        out.append(Segment(q.name + "_a", (q.ends[0], cp), base, q.dir, half, 0.0))
        out.append(Segment(q.name + "_b", (cp, q.ends[1]), base, q.dir, half, q.cut - half))
    return out


def _round_down(p: Params, mm: float) -> float:
    """A cut rounded down to a whole cut_step (1/4"), so it marks easily on a tape."""
    return math.floor(mm / p.cut_step + 1e-9) * p.cut_step


def cut_list(p: Params) -> dict[float, int]:
    """Cut length (mm, to 0.01) -> how many."""
    out: dict[float, int] = {}
    for q in segments(p):
        c = round(q.length, 2)
        out[c] = out.get(c, 0) + 1
    return dict(sorted(out.items(), reverse=True))


def sticks(p: Params) -> list[list[float]]:
    """Which cuts come from which 10 ft stick (each cut costs a kerf, each stick keeps an offcut): the fewest sticks
    that take the cuts dealt longest first to the stick with the most room, so the spare length is spread over
    every stick rather than left on the last."""
    cuts = sorted((q.length for q in segments(p)), reverse=True)
    room = p.stick - p.offcut
    if cuts[0] + p.kerf > room:
        raise ValueError(f"a {cuts[0]:.0f} mm cut doesn't fit a {p.stick:.0f} mm stick")
    n = math.ceil((sum(cuts) + p.kerf * len(cuts)) / room)
    while True:
        plan: list[list[float]] = [[] for _ in range(n)]
        for c in cuts:
            s = min(plan, key=lambda s: sum(s) + p.kerf * len(s))
            if sum(s) + p.kerf * (len(s) + 1) + c > room:
                break
            s.append(c)
        else:
            return plan
        n += 1


def spindle_length(p: Params) -> float:
    """Top hub floor down the axis, through the center hub, past the gap and into the post."""
    return R(p) + r_in(p) - p.top_floor + p.spindle_below + p.overlap
