"""2D profile helpers. Flat-printed parts are profiles extruded to a thickness, so most geometry starts here."""
import math

from build123d import (Align, Circle, Cone, Cylinder, Helix, Kind, Part, Plane, Polygon, Pos, Rectangle, Rot, Sketch,
                       extrude, offset, sweep)


def poly(*pts: tuple) -> Sketch:
    """Polygon traced counter-clockwise whatever order the points come in, so it extrudes toward +Z.
    (A clockwise Polygon extrudes toward -Z and the part silently splits into several solids.)"""
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return Polygon(*(pts if area > 0 else pts[::-1]), align=None)


def rect(u0: float, u1: float, v0: float, v1: float) -> Sketch:
    """Axis-aligned rectangle from corner (u0, v0) to (u1, v1)."""
    return Pos(u0, v0) * Rectangle(u1 - u0, v1 - v0, align=(Align.MIN, Align.MIN))


def grow(s: Sketch, clearance: float) -> Sketch:
    """Grow a profile by a fit clearance, keeping sharp corners."""
    return offset(s, clearance, kind=Kind.INTERSECTION) if clearance else s


def bowtie(length: float, head: float, waist: float, clearance: float = 0.0) -> Sketch:
    """Bow-tie (butterfly) key: waist on the joint line x = 0, heads at x = ±length/2. Locks two flat parts
    edge to edge; cut the socket with clearance > 0."""
    hl, hh, hw = length / 2, head / 2, waist / 2
    return grow(poly((-hl, -hh), (0, -hw), (hl, -hh), (hl, hh), (0, hw), (-hl, hh)), clearance)


def dovetail(x: float, y: float, neck: float, head: float, length: float, clearance: float = 0.0) -> Sketch:
    """Jigsaw tab with its neck on x, widening toward +x. Joins long flat parts end to end."""
    n, h = neck / 2, head / 2
    return grow(poly((x - 0.01, y - n), (x + length, y - h), (x + length, y + h), (x - 0.01, y + n)), clearance)


def pencil_hole(throat_d: float, throat_h: float, t: float, sink_deg: float = 30.0) -> Part:
    """Hole through a flat part t thick, to cut at each mark: a throat throat_d across at the bottom (the bed side,
    against the work) where a pencil point or a nail comes through on the mark, and a cone above it, sink_deg off
    vertical, guiding the point down to it. Centred on the origin, a hair past both faces."""
    top = throat_d / 2 + (t - throat_h + 0.01) * math.tan(math.radians(sink_deg))
    throat = Cylinder(throat_d / 2, throat_h + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    cone = Pos(0, 0, throat_h) * Cone(throat_d / 2, top, t - throat_h + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return Pos(0, 0, -0.005) * (throat + cone)


def thread(radius: float, depth: float, pitch: float, length: float, crest: float = 0.5, inward: bool = False,
           z0: float = 0.0, overlap: float = 0.3, flank: float = 40.0) -> Part:
    """Right-hand helical ridge with flanks `flank` degrees off the axis, to fuse onto a tube: it prints upright
    without support, inside or out (the sweep tilts the profile by the helix angle, so 45 lands just past 45°). It stands on the tube wall at `radius` and reaches `depth` out (or in, for a nut); its center line passes
    angle 0 (+X) at z0 and rises `pitch` per turn for `length`. `overlap` sinks the root into the wall so the union
    fuses. Mate a bolt half a pitch out of phase with its nut, its crest a radial clearance inside the nut's root."""
    run = 1 / math.tan(math.radians(flank))  # axial run per mm of depth
    half_base = crest / 2 + depth * run
    if 2 * half_base >= pitch:
        raise ValueError(f"thread: crest {crest} + 2 x depth {depth} with {flank}° flanks must fit in the pitch {pitch}")
    s = -1 if inward else 1
    sunk = half_base + overlap * run  # the flanks carry on into the wall: no flat underside anywhere
    pts = [(radius - s * overlap, -sunk), (radius + s * depth, -crest / 2), (radius + s * depth, crest / 2),
           (radius - s * overlap, sunk)]
    ridge = sweep(Plane.XZ * Polygon(*pts, align=None), Helix(pitch, length, radius), is_frenet=True)
    return Pos(0, 0, z0) * Part(ridge.solids())


def thread_gap(depth: float, pitch: float, crest: float, clearance: float, flank: float = 40.0) -> float:
    """Axial play on each flank between a bolt and nut from thread(), the bolt's crest `clearance` inside the nut's
    root. Check fits with this (and is_inside sampling), not by intersecting the two ridges: OCC booleans between
    swept helices come back empty at random, even for ridges fully in phase."""
    run = 1 / math.tan(math.radians(flank))
    return (pitch - 2 * crest - 2 * run * (depth - clearance)) / 2


def gear_profile(module: float, teeth: int, pressure_deg: float = 20.0, backlash: float = 0.15,
                 steps: int = 8) -> Sketch:
    """Involute spur gear outline, centred on the origin, tooth 0 pointing along +x. Each tooth is thinned by
    backlash (mm at the pitch circle) so two printed gears at the textbook centre distance m(z1+z2)/2 don't bind."""
    r = module * teeth / 2
    rb = r * math.cos(math.radians(pressure_deg))
    ra, rf = r + module, r - 1.25 * module

    def inv(rho):
        a = math.acos(min(1.0, rb / rho))
        return math.tan(a) - a

    half = (math.pi * module / 2 - backlash) / (2 * r) + inv(r)  # flank angle off the tooth centre is half - inv(rho)
    lo = max(rb, rf)
    flank = [lo + (ra - lo) * i / steps for i in range(steps + 1)]
    pts = []
    for i in range(teeth):
        c = 2 * math.pi * i / teeth
        side = [(rho, c - (half - inv(rho))) for rho in flank]
        if rf < rb:
            side = [(rf, side[0][1])] + side
        other = [(rho, 2 * c - a) for rho, a in reversed(side)]
        pts += [(rho * math.cos(a), rho * math.sin(a)) for rho, a in side + other]
    return poly(*pts)


def spur_gear(module: float, teeth: int, thickness: float, bore: float = 0.0, **kw) -> Part:
    """Spur gear flat on Z = 0, gear_profile extruded; bore is a round hole through the middle."""
    prof = gear_profile(module, teeth, **kw)
    if bore:
        prof = prof - Circle(bore / 2)
    return Part(extrude(prof, thickness).solids())


def spoked_windows(r_in: float, r_out: float, spokes: int, web: float, start_deg: float = 0.0) -> Sketch:
    """Lightening holes for a wheel: the ring r_in..r_out less `spokes` straight spokes web wide, the first along
    start_deg. Cut it from a disc to leave a hub, spokes and a rim."""
    if not 0 < r_in < r_out or spokes < 1 or web <= 0:
        raise ValueError(f"spoked_windows needs 0 < r_in < r_out, spokes >= 1, web > 0; got {r_in}, {r_out}, "
                         f"{spokes}, {web}")
    ring = Sketch() + Circle(r_out) - Circle(r_in)
    for k in range(spokes):
        ring -= Rot(0, 0, start_deg + 360 * k / spokes) * rect(0, r_out + 1, -web / 2, web / 2)
    return ring
