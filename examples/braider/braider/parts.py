"""Parts in PRINT orientation (flat on Z = 0, no supports), plus where each goes in the assembly frame.

Assembly frame: z = 0 on the track plate's top face, A's centre at (-gap/2, 0), B's at (+gap/2, 0), P at the origin.
"""
from math import degrees

import numpy as np
from build123d import (Align, Box, Circle, Cone, Cylinder, Face, Kind, Location, Part, Pos, Rot, Side, Sketch,
                       SlotCenterToCenter, Spline, Vector, Wire, extrude)

from braider import layout
from braider.params import P, Params
from cadkit.shapes import gear_profile, rect, spoked_windows

CENTER = (Align.CENTER, Align.CENTER, Align.MIN)


def band(path: np.ndarray, half: float) -> Face:
    """A path grown by half on both sides, round-ended: where a pin of radius half sweeps."""
    wire = Wire([Spline(*[Vector(float(x), float(y), 0) for x, y in path])])
    return Face(wire.offset_2d(half, kind=Kind.ARC, side=Side.BOTH, closed=True))


def _cut(base: Sketch, faces: list[Face]) -> Sketch:
    for f in faces:
        base = base - f
    return base


def d_hole(p: Params, gear_angle: float = 0.0) -> Sketch:
    """D-shaped bore for the shaft, its flat facing gear_angle degrees (the gear's own frame)."""
    r = (p.shaft_d + p.fit) / 2
    flat = p.shaft_d / 2 - p.shaft_flat + p.fit / 2
    d = Circle(r) & rect(-r - 1, flat, -r - 1, r + 1)
    return Rot(0, 0, gear_angle) * d


def flat_angle(gear: str) -> float:
    """Where each shaft's flat faces, in its gear's frame: at P (A's +x, B's -x) when tau = 0. Turn A and B so the
    flats face each other and they mesh with every notch pair meeting at P."""
    return 0.0 if gear == "A" else 180.0


# ---- horn gears -------------------------------------------------------------------------------------------------

def horn_profile(p: Params, gear: str, flip: bool = False) -> Sketch:
    """The gear's own frame; flip mirrors y for printing face down (the flats at 0 and 180 don't change)."""
    notches = []
    for path in layout.notch_paths(p, gear):
        f = band(path * ([1, -1] if flip else [1, 1]), p.spindle_d / 2 + p.notch_clear)
        notches += [Rot(0, 0, 360 * k / p.carriers) * f for k in range(p.carriers)]
    windows = spoked_windows(p.hub_d / 2, p.lobe_r - p.spindle_d / 2 - p.notch_clear - p.web, p.spokes, p.web)
    return _cut(Sketch() + Circle(p.rim), notches) - windows - d_hole(p, flat_angle(gear))


def horn_disc(p: Params = P, gear: str = "A") -> Part:
    """Disc face down on the bed, hub up. Upside down in the machine: the hub rests on the track plate."""
    disc = extrude(horn_profile(p, gear, flip=True), p.disc_t)
    hub = Pos(0, 0, p.disc_t) * extrude(Circle(p.hub_d / 2) - d_hole(p, flat_angle(gear)), p.disc_z[gear])
    part = Part((disc + hub).solids())
    part.label = f"horn_{gear.lower()}"
    return part


def horn_place(p: Params, gear: str, tau: float) -> Location:
    c = layout.centre(p, gear)
    top = p.disc_z[gear] + p.disc_t
    # flipped over X: the print frame's y becomes -y, so mirror the turn too
    return Pos(c[0], c[1], top) * Rot(0, 0, degrees(layout.rotation(gear, tau))) * Rot(180, 0, 0)


# ---- track plate and bridge -------------------------------------------------------------------------------------

def tip_r(p: Params) -> float:
    return p.module * (p.gear_teeth + 2) / 2


def leg_xy(p: Params) -> list[tuple[float, float]]:
    """Bridge legs, just clear of both gears' tips: two out past the gears, two either side of where they mesh."""
    r = tip_r(p) + p.leg_clear + p.leg_d / 2
    y = (r * r - (p.gap / 2) ** 2) ** 0.5
    return [(-p.gap / 2 - r, 0.0), (p.gap / 2 + r, 0.0), (0.0, -y), (0.0, y)]


def strip(a, b, width: float) -> Sketch:
    """A round-ended bar from point a to point b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    mid = (a + b) / 2
    return Pos(mid[0], mid[1]) * Rot(0, 0, degrees(np.arctan2(d[1], d[0]))) * SlotCenterToCenter(
        float(np.hypot(*d)), width)


def plate_outline(p: Params = P) -> Sketch:
    """Skinny: a band under the feet all the way round the figure-8, a ring round each shaft on spokes, and an ear
    on each leg. Everything else is open."""
    half = p.boat_w / 2 + p.track_margin
    sk = Sketch() + [band(path, half) for path in layout.groove_paths(p) + layout.centre_paths(p)]
    for g, sign in (("A", -1), ("B", 1)):
        c = layout.centre(p, g)
        sk += Pos(*c) * Circle(p.hub_d / 2 + p.web)
        for k in range(p.spokes):
            a = np.radians(90 - sign * 90 + 360 * k / p.spokes)  # first spoke points away from P
            sk += strip(c, c + p.lobe_r * np.array([np.cos(a), np.sin(a)]), p.web)
    for xy in leg_xy(p):
        xy = np.array(xy)
        to = np.zeros(2) if xy[0] == 0 else layout.centre(p, "A" if xy[0] < 0 else "B")
        to = to if xy[0] == 0 else to + (xy - to) / np.hypot(*(xy - to)) * p.lobe_r
        sk += strip(xy, to, p.leg_d + 2 * p.web)
    return sk


def track_plate(p: Params = P) -> Part:
    """Groove up. The figure-8 groove is where both foot nubs sweep, so it crosses itself at P in a 60 degree X."""
    plate = extrude(plate_outline(p), p.plate_t)
    holes = [Pos(*layout.centre(p, g)) * Circle((p.shaft_d + p.fit) / 2) for g in ("A", "B")]
    holes += [Pos(*xy) * Circle((p.peg_in + p.fit) / 2) for xy in leg_xy(p)]
    plate -= extrude(Sketch() + holes, p.plate_t)
    groove = Sketch() + [band(path, (p.nub_d + p.groove_clear) / 2) for path in layout.groove_paths(p)]
    plate -= Pos(0, 0, p.plate_t - p.groove_depth) * extrude(groove, p.groove_depth)
    part = Part(plate.solids())
    part.label = "track_plate"
    return part


def plate_place(p: Params) -> Location:
    return Pos(0, 0, -p.plate_t)


def floor_z(p: Params) -> float:
    """Bridge's top, assembly frame: under the spur gears and the bosses they turn on."""
    return -(p.plate_t + p.under + p.spur_t + p.boss_h)


def bridge(p: Params = P) -> Part:
    """A cross standing on the table: a pivot pin on a boss under each gear, a leg up to the plate at each end with a
    peg into it."""
    legs = leg_xy(p)
    x, y = legs[1][0], legs[3][1]
    bars = Sketch() + [strip((-x, 0), (x, 0), p.bar_w), strip((0, -y), (0, y), p.bar_w)]
    pads = [Pos(*xy) * Circle(p.leg_d / 2) for xy in legs]
    pads += [Pos(*layout.centre(p, g)) * Circle(p.boss_d / 2) for g in ("A", "B")]  # bosses stand on the bridge
    body = extrude(bars + pads, p.floor_t)
    h = -p.plate_t - floor_z(p)  # leg height above the bridge
    for g in ("A", "B"):
        c = layout.centre(p, g)
        body += Pos(c[0], c[1], p.floor_t) * Cylinder(p.boss_d / 2, p.boss_h, align=CENTER)
        body += Pos(c[0], c[1], p.floor_t) * Cylinder(p.pivot_d / 2, p.boss_h + p.pivot_h, align=CENTER)
    for xy in legs:
        body += Pos(xy[0], xy[1], p.floor_t) * Cylinder(p.leg_d / 2, h, align=CENTER)
        body += Pos(xy[0], xy[1], p.floor_t + h) * Cylinder(p.peg_in / 2, p.plate_t - 1.0, align=CENTER)
    part = Part(body.solids())
    part.label = "bridge"
    return part


def bridge_place(p: Params) -> Location:
    return Pos(0, 0, floor_z(p) - p.floor_t)


# ---- gears and knob ---------------------------------------------------------------------------------------------

def shaft_top(p: Params, gear: str) -> float:
    """A's shaft runs on up through the knob; B's stops at its disc's top."""
    if gear == "A":
        return knob_top(p)
    return p.disc_z[gear] + p.disc_t


def gear_shaft(p: Params = P, gear: str = "A") -> Part:
    """Spur gear on the bed, spoked, with its D-shaft standing up; a pivot hole underneath, coned at the top."""
    turn = {"A": 0.0, "B": 180 / p.gear_teeth}[gear]  # B faces A with a gap where A has a tooth
    root = p.module * (p.gear_teeth - 2.5) / 2
    prof = Rot(0, 0, turn) * gear_profile(p.module, p.gear_teeth)
    prof -= spoked_windows(p.shaft_d / 2 + p.web, root - p.web, p.spokes, p.web)
    spur = extrude(prof, p.spur_t)
    bottom = -(p.plate_t + p.under + p.spur_t)
    length = shaft_top(p, gear) - bottom - p.spur_t
    r = p.shaft_d / 2
    shaft_sk = Circle(r) & Rot(0, 0, flat_angle(gear)) * rect(-r - 1, r - p.shaft_flat, -r - 1, r + 1)
    shaft = Pos(0, 0, p.spur_t) * extrude(shaft_sk, length)
    body = spur + shaft
    hr, hh = (p.pivot_d + p.fit) / 2, p.pivot_h + 0.4
    cone = p.printer.snap(hr - 0.4)  # 45 degrees to a flat under 1 mm across (a sharp apex meshes badly), on a layer
    body -= Cylinder(hr, hh, align=CENTER) + Pos(0, 0, hh) * Cone(hr, hr - cone, cone, align=CENTER)
    part = Part(body.solids())
    part.label = f"gear_{gear.lower()}"
    return part


def gear_place(p: Params, gear: str, tau: float) -> Location:
    c = layout.centre(p, gear)
    return Pos(c[0], c[1], -(p.plate_t + p.under + p.spur_t)) * Rot(0, 0, degrees(layout.rotation(gear, tau)))


def knob_top(p: Params) -> float:
    return p.printer.snap(post_z(p)["top"] + p.knob_over)


def knob(p: Params = P) -> Part:
    """Slides down A's shaft onto disc A; stands above the carriers so fingers turn it clear of them."""
    h = knob_top(p) - (p.disc_z["A"] + p.disc_t)
    body = extrude(Circle(p.knob_d / 2) - d_hole(p, flat_angle("A")), h)
    part = Part(body.solids())
    part.label = "knob"
    return part


def knob_place(p: Params, tau: float) -> Location:
    c = layout.centre(p, "A")
    return Pos(c[0], c[1], p.disc_z["A"] + p.disc_t) * Rot(0, 0, degrees(layout.rotation("A", tau)))


# ---- carriers ---------------------------------------------------------------------------------------------------

def foot(p: Params = P) -> Part:
    """Printed nubs up; in the machine it lies nubs down in the groove, the post pressed into its middle."""
    sk = SlotCenterToCenter(p.boat_len - p.boat_w, p.boat_w) - Circle((p.peg_d + p.press) / 2)
    body = extrude(sk, p.boat_t)
    for x in (-p.boat_l / 2, p.boat_l / 2):
        body += Pos(x, 0, p.boat_t) * Cylinder(p.nub_d / 2, p.nub_h, align=CENTER)
    part = Part(body.solids())
    part.label = "foot"
    return part


def post_z(p: Params) -> dict:
    """Heights up the carrier post, assembly frame."""
    z = {"spindle": p.boat_t, "keeper": p.disc_z["A"] + p.disc_t + p.keeper_clear}
    z["keeper_top"] = z["keeper"] + p.keeper_cone + p.keeper_t
    z["eye"] = p.disc_z["B"] + p.disc_t + p.eye_over
    z["top"] = p.printer.snap(z["eye"] + p.eye_d / 2 + 2.0)
    return z


def post(p: Params = P) -> Part:
    """Upright: a peg into the foot, the spindle the horn notches push, the keeper flange between the discs (on a
    45-degree cone, so it prints), a diamond eyelet for the strand at the top."""
    z = post_z(p)
    rs, rp = p.spindle_d / 2, p.peg_d / 2
    body = Cylinder(rp, z["spindle"], align=CENTER)
    body += Pos(0, 0, z["spindle"]) * Cone(rp, rs, rs - rp, align=CENTER)
    body += Pos(0, 0, z["spindle"] + rs - rp) * Cylinder(rs, z["top"] - z["spindle"] - (rs - rp), align=CENTER)
    body += Pos(0, 0, z["keeper"]) * Cone(rs, p.keeper_d / 2, p.keeper_cone, align=CENTER)
    body += Pos(0, 0, z["keeper"] + p.keeper_cone) * Cylinder(p.keeper_d / 2, p.keeper_t, align=CENTER)
    side = p.eye_d / 2 ** 0.5
    body -= Pos(0, 0, z["eye"]) * Rot(0, 45, 0) * Box(side, p.spindle_d + 2, side)
    part = Part(body.solids())
    part.label = "post"
    return part


def carrier_pose(p: Params, k: int, tau: float) -> tuple[np.ndarray, float]:
    u = layout.phase(p, tau, k)
    t = layout.heading(p, u)
    return np.array(layout.carrier_xy(p, u)), degrees(np.arctan2(t[1], t[0]))


def foot_footprint(p: Params, k: int, tau: float) -> Sketch:
    c, turn = carrier_pose(p, k, tau)
    return Pos(c[0], c[1]) * Rot(0, 0, turn) * SlotCenterToCenter(p.boat_len - p.boat_w, p.boat_w)


def carrier_place(p: Params, k: int, tau: float) -> dict:
    c, turn = carrier_pose(p, k, tau)
    return {
        "foot": Pos(c[0], c[1], p.boat_t) * Rot(0, 0, turn) * Rot(180, 0, 0),
        "post": Pos(c[0], c[1], 0),
    }
