"""Parts in PRINT orientation. The cup (foot down) and cap (face down) are built on the barrel's axis (Z); on_bed
moves any part onto the middle of the bed. The pin lies along X on its flat."""
import math

from build123d import Align, Box, Cone, Cylinder, GeomType, Part, Pos, Rot, chamfer

from cadkit.shapes import thread
from rock_tumbler.params import P, Params

UP = (Align.CENTER, Align.CENTER, Align.MIN)


def run(p: Params) -> float:
    """Axial run of a thread flank per mm of depth."""
    return 1 / math.tan(math.radians(p.thread_flank))


def sunk(p: Params) -> float:
    """Half the ridge's height where it sinks into the wall (cadkit.shapes.thread, overlap 0.3)."""
    return p.thread_crest / 2 + (p.thread_depth + 0.3) * run(p)


def bolt_z0(p: Params) -> float:
    """Where the neck's ridge starts (its center line at angle 0), just above the shoulder."""
    return p.shoulder_z + sunk(p)


def nut_z0(p: Params) -> float:
    """Where the cap's ridge starts, in the cap's print frame. Flipped onto the cup (z -> length - z, angle ->
    -angle) its center line sits half a pitch from the neck's at every angle: the cap screws on to the modelled
    clocking. First such phase clear of the cap's face."""
    z = (p.length - bolt_z0(p) - p.pitch / 2) % p.pitch
    lo = p.end_t + sunk(p)
    return z + p.pitch * math.ceil((lo - z) / p.pitch)


def boss_h(p: Params) -> float:
    return p.printer.snap(p.socket_depth + p.socket_d / 2 + p.socket_roof)


def socket_top(p: Params) -> float:
    """The socket's 45-degree roof stops on a layer, at a flat at least a line wide (a point meshes open)."""
    lay = p.printer.layer
    return lay * math.floor((p.socket_depth + p.socket_d / 2 - p.printer.nozzle / 2) / lay + 1e-9)


def socket_tip(p: Params) -> float:
    """Radius of that flat."""
    return p.socket_depth + p.socket_d / 2 - socket_top(p)


def socket(p: Params) -> Part:
    """Blind hole up from the outside face, its roof a 45-degree cone so it prints without a bridge."""
    r, t = p.socket_d / 2, socket_tip(p)
    return Cylinder(r, p.socket_depth, align=UP) + Pos(0, 0, p.socket_depth) * Cone(r, t, r - t, align=UP)


def radial_box(angle: float, r0: float, r1: float, w: float, h: float) -> Part:
    """A box from radius r0 to r1 along `angle` degrees, w wide, from Z = 0 up h."""
    return Rot(0, 0, angle) * Pos(r0, 0, 0) * Box(r1 - r0, w, h, align=(Align.MIN, Align.CENTER, Align.MIN))


def chamber(p: Params = P) -> Part:
    """The cup's inside, in its print frame: the cylinder up from the floor, a 45-degree step in to the neck (so
    nothing overhangs), and the neck's bore."""
    c = Pos(0, 0, p.floor_z) * Cylinder(p.inner_r, p.shoulder_z - p.step - p.floor_z, align=UP)
    c += Pos(0, 0, p.shoulder_z - p.step) * Cone(p.inner_r, p.neck_in, p.step, align=UP)
    c += Pos(0, 0, p.shoulder_z - 1) * Cylinder(p.neck_in, p.neck_top - p.shoulder_z + 1, align=UP)
    return Part(c.solids())


def foot_hollow(p: Params) -> Part:
    """Inside the foot, open to the bed: up the wall, then a 45-degree ceiling in to the pin socket's boss under the
    chamber's floor; less the boss and the ribs tying it to the wall."""
    r, b = p.foot_d / 2 - p.foot_wall, p.boss_d / 2
    top = p.floor_z - p.end_t
    h = Cylinder(r, top - (r - b), align=UP) + Pos(0, 0, top - (r - b)) * Cone(r, b, r - b, align=UP)
    h -= Cylinder(b, top, align=UP)
    for k in range(p.foot_ribs):
        h -= radial_box(45 + 360 * k / p.foot_ribs, b - 0.5, r + 0.5, p.rib_w, top)
    return h


def cup_centered(p: Params = P) -> Part:
    """Foot on the bed: the hollow foot, a 45-degree cone out to the chamber, the chamber with its floor, then the
    threaded neck at the top."""
    fr = p.foot_d / 2
    part = Cylinder(fr, p.foot_top, align=UP)
    part += Pos(0, 0, p.foot_top) * Cone(fr, p.body_r, p.body_r - fr, align=UP)
    base = p.floor_z - p.end_t
    part += Pos(0, 0, base) * Cylinder(p.body_r, p.shoulder_z - base, align=UP)
    part += Pos(0, 0, p.shoulder_z - 1) * Cylinder(p.bolt_root, p.neck_top - p.shoulder_z + 1, align=UP)
    part -= chamber(p)
    part -= foot_hollow(p)
    part -= socket(p)
    part += thread(p.bolt_root, p.thread_depth, p.pitch, p.neck_top - sunk(p) - bolt_z0(p), p.thread_crest,
                   z0=bolt_z0(p), flank=p.thread_flank)
    part = Part(part.solids())
    part.label = "cup"
    return part


def cap_centered(p: Params = P) -> Part:
    """Face down: the face closing the chamber, the skirt with the nut ridge inside, the pin socket's boss, and the
    tread the wheel runs on, carried on ribs."""
    part = Cylinder(p.body_r, p.cap_len, align=UP) - Pos(0, 0, p.end_t) * Cylinder(p.nut_root, p.cap_len, align=UP)
    part += Cylinder(p.boss_d / 2, boss_h(p), align=UP)
    part -= socket(p)
    z0 = nut_z0(p)
    part += thread(p.nut_root, p.thread_depth, p.pitch, p.cap_len - sunk(p) - z0, p.thread_crest, inward=True, z0=z0,
                   flank=p.thread_flank)
    part += Cylinder(p.radius, p.tread_len, align=UP) - Cylinder(p.radius - p.tread_t, p.tread_len, align=UP)
    for k in range(p.ribs):
        part += radial_box(30 + 360 * k / p.ribs, p.body_r - 0.3, p.radius - p.tread_t + 0.3, p.rib_w, p.cap_len)
    part = Part(part.solids())
    part.label = "cap"
    return part


def pin_axial(p: Params = P, length: float | None = None) -> Part:
    """The axle pin (pin_print_d, under the sockets) along Z from 0 to length, ends chamfered, the flat on -X."""
    length, d = length or p.pin_lens[0], p.pin_print_d
    c = Cylinder(d / 2, length, align=UP)
    c = chamfer(c.edges().filter_by(GeomType.CIRCLE), p.pin_chamfer)
    c &= Pos(-d / 2 + p.pin_flat, 0, 0) * Box(d, d, length, align=(Align.MIN, Align.CENTER, Align.MIN))
    part = Part(c.solids())
    part.label = "pin"
    return part


def pin(p: Params = P, length: float | None = None) -> Part:
    """Lying along X on its flat, at the origin."""
    part = Rot(0, 90, 0) * pin_axial(p, length)  # z -> x, the flat (-x) -> +z... turned over below
    part = Rot(180, 0, 0) * part
    bb = part.bounding_box()
    part = Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * part
    part.label = "pin"
    return part


def ring(p: Params = P, k: int = 0) -> Part:
    """The tread ring, standing on an end: bored ring_fits[k] over the tread, as long, k + 1 notches at the top."""
    r = p.radius + p.ring_fits[k] / 2
    c = Cylinder(r + p.ring_wall, p.tread_len, align=UP) - Cylinder(r, p.tread_len, align=UP)
    c = chamfer(c.edges().filter_by(GeomType.CIRCLE).filter_by(lambda e: e.radius < r + 0.01), p.ring_chamfer)
    for j in range(k + 1):
        c -= Pos(0, 0, p.tread_len - p.ring_notch) * radial_box(360 * j / (k + 1), r - 1, r + p.ring_wall + 1, 2.0,
                                                                  p.ring_notch + 1)
    part = Part(c.solids())
    part.label = f"ring_{k + 1}"
    return part


def on_bed(part: Part, p: Params = P) -> Part:
    """Centered on the bed, standing on Z = 0."""
    bb = part.bounding_box()
    out = Pos(p.printer.bed / 2 - (bb.min.X + bb.max.X) / 2, (p.printer.bed_y or p.printer.bed) / 2 -
              (bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * part
    out.label = part.label
    return out
