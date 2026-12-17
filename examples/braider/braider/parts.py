"""Parts in PRINT orientation (flat on Z = 0, no supports), plus where each goes in the assembly frame.

Assembly frame: z = 0 on the track plate's top face, A's centre at (-gap/2, 0), B's at (+gap/2, 0), P at the origin.
"""
from math import degrees

import numpy as np
from build123d import (Align, Axis, Box, Circle, Compound, Cylinder, Face, Kind, Location, Part, Pos, Rot, Side,
                       Sketch, SlotCenterToCenter, Spline, Vector, Wire, extrude)

from braider import layout
from braider.params import P, Params
from cadkit.shapes import gear_profile, rect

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
    return 0.0 if gear in ("A", "C") else 180.0


# ---- horn gears -------------------------------------------------------------------------------------------------

def horn_profile(p: Params, gear: str, flip: bool = False) -> Sketch:
    """The gear's own frame; flip mirrors y for printing face down (the flats at 0 and 180 don't change)."""
    notches = []
    for path in layout.notch_paths(p, gear):
        f = band(path * ([1, -1] if flip else [1, 1]), p.spindle_d / 2 + p.notch_clear)
        notches += [Rot(0, 0, 360 * k / p.carriers) * f for k in range(p.carriers)]
    return _cut(Sketch() + Circle(p.rim), notches) - d_hole(p, flat_angle(gear))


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


# ---- track plate and tray ---------------------------------------------------------------------------------------

def crank_xy(p: Params) -> np.ndarray:
    return np.array([-p.gap / 2 - p.crank_gap, 0.0])


def tip_r(p: Params, teeth: int) -> float:
    return p.module * (teeth + 2) / 2


def frame_box(p: Params) -> tuple[float, float, float, float]:
    """Outline shared by the track plate and the tray: round every gear with a wall to spare."""
    m = 1.0 + p.wall
    x0 = crank_xy(p)[0] - tip_r(p, p.crank_teeth) - m
    x1 = p.gap / 2 + max(tip_r(p, p.gear_teeth), p.lobe_r + p.bobbin_d / 2) + m
    y = max(tip_r(p, p.crank_teeth), tip_r(p, p.gear_teeth), p.lobe_r + p.bobbin_d / 2) + m
    return x0, x1, -y, y


def peg_xy(p: Params) -> list[tuple[float, float]]:
    x0, x1, y0, y1 = frame_box(p)
    h = p.wall / 2
    return [(x0 + h + 4, y0 + h), (x1 - h - 4, y0 + h), (x0 + h + 4, y1 - h), (x1 - h - 4, y1 - h)]


def shaft_centres(p: Params) -> dict:
    return {"A": layout.centre(p, "A"), "B": layout.centre(p, "B"), "C": crank_xy(p)}


def track_plate(p: Params = P) -> Part:
    """Groove up. The figure-8 groove is where both foot nubs sweep, so it crosses itself at P in a 60 degree X."""
    x0, x1, y0, y1 = frame_box(p)
    plate = extrude(rect(x0, x1, y0, y1), p.plate_t)
    holes = [Pos(*c) * Circle((p.shaft_d + p.fit) / 2) for c in shaft_centres(p).values()]
    holes += [Pos(*xy) * Circle((p.wall - 1.0 + p.fit) / 2) for xy in peg_xy(p)]
    plate -= extrude(Sketch() + holes, p.plate_t)
    groove = [band(path, (p.nub_d + p.groove_clear) / 2) for path in layout.groove_paths(p)]
    sk = Sketch() + groove
    plate -= Pos(0, 0, p.plate_t - p.groove_depth) * extrude(sk, p.groove_depth)
    part = Part(plate.solids())
    part.label = "track_plate"
    return part


def plate_place(p: Params) -> Location:
    return Pos(0, 0, -p.plate_t)


def floor_z(p: Params) -> float:
    """Tray floor's top, assembly frame: under the spur gears and the bosses they turn on."""
    return -(p.plate_t + p.under + p.spur_t + p.boss_h)


def tray(p: Params = P) -> Part:
    """Floor with a pivot pin and boss under each gear, walls up to the plate, pegs into the plate's holes."""
    x0, x1, y0, y1 = frame_box(p)
    h = -p.plate_t - floor_z(p)  # wall height above the floor
    body = extrude(rect(x0, x1, y0, y1), p.floor_t + h)
    body -= Pos(0, 0, p.floor_t) * extrude(rect(x0 + p.wall, x1 - p.wall, y0 + p.wall, y1 - p.wall), h)
    for c in shaft_centres(p).values():
        body += Pos(c[0], c[1], p.floor_t) * Cylinder(p.boss_d / 2, p.boss_h, align=CENTER)
        body += Pos(c[0], c[1], p.floor_t) * Cylinder(p.pivot_d / 2, p.boss_h + p.pivot_h, align=CENTER)
    for xy in peg_xy(p):
        body += Pos(xy[0], xy[1], p.floor_t + h) * Cylinder((p.wall - 1.0) / 2, p.plate_t - 1.0, align=CENTER)
    part = Part(body.solids())
    part.label = "tray"
    return part


def tray_place(p: Params) -> Location:
    return Pos(0, 0, floor_z(p) - p.floor_t)


# ---- gears and crank --------------------------------------------------------------------------------------------

def shaft_top(p: Params, gear: str) -> float:
    if gear == "C":
        return p.crank_t
    return p.disc_z[gear] + p.disc_t


def gear_shaft(p: Params = P, gear: str = "A") -> Part:
    """Spur gear on the bed with its D-shaft standing up; a pivot hole underneath for the tray's pin."""
    teeth = p.crank_teeth if gear == "C" else p.gear_teeth
    # B faces A with a gap where A has a tooth; C faces A (at its 180) with a gap, A having a tooth there too
    turn = {"A": 0.0, "B": 180 / teeth, "C": 180 / teeth}[gear]
    spur = extrude(Rot(0, 0, turn) * gear_profile(p.module, teeth), p.spur_t)
    bottom = -(p.plate_t + p.under + p.spur_t)
    length = shaft_top(p, gear) - bottom - p.spur_t
    r = p.shaft_d / 2
    shaft_sk = Circle(r) & Rot(0, 0, flat_angle(gear)) * rect(-r - 1, r - p.shaft_flat, -r - 1, r + 1)
    shaft = Pos(0, 0, p.spur_t) * extrude(shaft_sk, length)
    body = spur + shaft
    body -= Cylinder((p.pivot_d + p.fit) / 2, p.pivot_h + 0.4, align=CENTER)
    part = Part(body.solids())
    part.label = f"gear_{gear.lower()}"
    return part


def gear_turn(p: Params, gear: str, tau: float) -> float:
    if gear == "C":
        return -degrees(layout.rotation("A", tau)) * p.gear_teeth / p.crank_teeth
    return degrees(layout.rotation(gear, tau))


def gear_place(p: Params, gear: str, tau: float) -> Location:
    c = shaft_centres(p)[gear]
    return Pos(c[0], c[1], -(p.plate_t + p.under + p.spur_t)) * Rot(0, 0, gear_turn(p, gear, tau))


def crank(p: Params = P) -> Part:
    """Arm flat on the plate, on C's shaft, with a knob standing up at its end."""
    r = p.hub_d / 2
    arm = extrude(Sketch() + [Circle(r), Pos(p.crank_r / 2, 0) * SlotCenterToCenter(p.crank_r, p.knob_d + 2)]
                  - d_hole(p, flat_angle("C")), p.crank_t)
    knob = Pos(p.crank_r, 0, p.crank_t) * Cylinder(p.knob_d / 2, p.knob_h, align=CENTER)
    part = Part((arm + knob).solids())
    part.label = "crank"
    return part


def crank_place(p: Params, tau: float) -> Location:
    c = crank_xy(p)
    return Pos(c[0], c[1], 0) * Rot(0, 0, gear_turn(p, "C", tau))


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
    z = {"spindle": p.boat_t, "collar": p.spindle_top, "bobbin": p.spindle_top + p.collar_t}
    z["eye"] = z["bobbin"] + p.bobbin_h + p.eye_over
    z["top"] = p.printer.snap(z["eye"] + p.eye_d / 2 + 2.0)
    return z


def post(p: Params = P) -> Part:
    """Upright: a peg into the foot, the spindle the horn notches push, a collar, the bobbin's spindle, an eyelet."""
    z = post_z(p)
    peg = Cylinder(p.peg_d / 2, p.boat_t, align=CENTER)
    spindle = Pos(0, 0, p.boat_t) * Cylinder(p.spindle_d / 2, z["collar"] - z["spindle"], align=CENTER)
    collar = Pos(0, 0, z["collar"]) * Cylinder(p.collar_d / 2, p.collar_t, align=CENTER)
    stem = Pos(0, 0, z["bobbin"]) * Cylinder(p.post_d / 2, z["top"] - z["bobbin"], align=CENTER)
    body = peg + spindle + collar + stem
    body -= Pos(0, 0, z["eye"]) * Rot(90, 0, 0) * Cylinder(p.eye_d / 2, p.post_d + 2)
    part = Part(body.solids())
    part.label = "post"
    return part


def bobbin(p: Params = P) -> Part:
    f = p.flange_t
    body = Cylinder(p.bobbin_d / 2, f, align=CENTER)
    body += Pos(0, 0, f) * Cylinder(p.bobbin_core / 2, p.bobbin_h - 2 * f, align=CENTER)
    body += Pos(0, 0, p.bobbin_h - f) * Cylinder(p.bobbin_d / 2, f, align=CENTER)
    body -= Cylinder((p.post_d + p.bobbin_drag) / 2, p.bobbin_h, align=CENTER)
    part = Part(body.solids())
    part.label = "bobbin"
    return part


def carrier_place(p: Params, k: int, tau: float) -> dict:
    u = layout.phase(p, tau, k)
    c = layout.carrier_xy(p, u)
    t = layout.heading(p, u)
    turn = degrees(np.arctan2(t[1], t[0]))
    z = post_z(p)
    return {
        "foot": Pos(c[0], c[1], p.boat_t) * Rot(0, 0, turn) * Rot(180, 0, 0),
        "post": Pos(c[0], c[1], 0),
        "bobbin": Pos(c[0], c[1], z["bobbin"] + 0.2),
    }
