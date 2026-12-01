"""Parts in PRINT orientation. The cup and cap are built on the barrel's axis (Z), closed end down; on_bed moves any
part onto the middle of the bed. The pin lies along X on its flat."""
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


def cup_centered(p: Params = P) -> Part:
    """Closed end down at Z = 0: the barrel up to the shoulder, then the threaded neck. Inside, a 45-degree cone
    steps the bore in to the neck's, so nothing overhangs."""
    dr = p.inner_r - p.neck_in
    part = Cylinder(p.radius, p.shoulder_z, align=UP) + Cylinder(p.bolt_root, p.neck_top, align=UP)
    cavity = Pos(0, 0, p.end_t) * Cylinder(p.inner_r, p.shoulder_z - dr - p.end_t, align=UP)
    cavity += Pos(0, 0, p.shoulder_z - dr) * Cone(p.inner_r, p.neck_in, dr, align=UP)
    cavity += Pos(0, 0, p.end_t) * Cylinder(p.neck_in, p.neck_top, align=UP)
    part -= cavity
    part += Cylinder(p.boss_d / 2, boss_h(p), align=UP)
    part -= socket(p)
    part += thread(p.bolt_root, p.thread_depth, p.pitch, p.neck_top - sunk(p) - bolt_z0(p), p.thread_crest,
                   z0=bolt_z0(p), flank=p.thread_flank)
    part = Part(part.solids())
    part.label = "cup"
    return part


def cap_centered(p: Params = P) -> Part:
    """Outer face down at Z = 0: the face, the skirt with the nut ridge inside, the pin socket's boss."""
    part = Cylinder(p.radius, p.cap_len, align=UP) - Pos(0, 0, p.end_t) * Cylinder(p.nut_root, p.cap_len, align=UP)
    part += Cylinder(p.boss_d / 2, boss_h(p), align=UP)
    part -= socket(p)
    z0 = nut_z0(p)
    part += thread(p.nut_root, p.thread_depth, p.pitch, p.cap_len - sunk(p) - z0, p.thread_crest, inward=True, z0=z0,
                   flank=p.thread_flank)
    part = Part(part.solids())
    part.label = "cap"
    return part


def pin_axial(p: Params = P) -> Part:
    """The axle pin along Z from 0 to pin_len, ends chamfered, the flat on its -X side."""
    c = Cylinder(p.pin_d / 2, p.pin_len, align=UP)
    c = chamfer(c.edges().filter_by(GeomType.CIRCLE), p.pin_chamfer)
    c &= Pos(-p.pin_d / 2 + p.pin_flat, 0, 0) * Box(p.pin_d, p.pin_d, p.pin_len, align=(Align.MIN, Align.CENTER,
                                                                                         Align.MIN))
    part = Part(c.solids())
    part.label = "pin"
    return part


def pin(p: Params = P) -> Part:
    """Lying along X on its flat, at the origin."""
    part = Rot(0, 90, 0) * pin_axial(p)  # z -> x, the flat (-x) -> +z... turned over below
    part = Rot(180, 0, 0) * part
    bb = part.bounding_box()
    part = Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * part
    part.label = "pin"
    return part


def on_bed(part: Part, p: Params = P) -> Part:
    """Centered on the bed, standing on Z = 0."""
    bb = part.bounding_box()
    out = Pos(p.printer.bed / 2 - (bb.min.X + bb.max.X) / 2, (p.printer.bed_y or p.printer.bed) / 2 -
              (bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * part
    out.label = part.label
    return out
