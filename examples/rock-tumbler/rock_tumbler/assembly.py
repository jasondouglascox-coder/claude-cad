"""The barrel assembled in its frame (axis Z, the cap's face at Z = 0 over the wheel, the cup's foot at Z = length),
and the cradle modelled round it: the two ends with their pivot slots and the rubber drive wheel, down being -Y. The barrel
rests on the wheel; the slots only keep it in place."""
from build123d import Align, Box, Cylinder, Part, Pos, Rot

from rock_tumbler.params import P, Params
from rock_tumbler.parts import cap_centered, cup_centered, pin_axial

UP = (Align.CENTER, Align.CENTER, Align.MIN)


def placed_parts(p: Params = P) -> list[tuple[str, Part]]:
    flip = Rot(180, 0, 0)  # (x, y, z) -> (x, -y, -z)
    return [("cap", cap_centered(p)),
            ("cup", Pos(0, 0, p.length) * flip * cup_centered(p)),
            ("pin_right", Pos(0, 0, -p.pin_out) * pin_axial(p)),
            ("pin_left", Pos(0, 0, p.length + p.pin_out) * flip * pin_axial(p))]


def cradle(p: Params = P) -> list[tuple[str, Part]]:
    """The ends (from the barrel's ends out to the pivot tips) with a slot_w slot down to wheel_drop above the
    wheel's top, and the wheel reaching wheel_reach in from the right end, its top touching the barrel."""
    wheel_top = -p.radius
    slot_bottom = wheel_top + p.wheel_drop
    out = []
    for name, z0 in (("end_right", -p.pin_out), ("end_left", p.length)):
        w = 2 * p.barrel_d
        end = Pos(0, wheel_top - 20, z0) * Box(w, p.barrel_d + 40, p.pin_out, align=(Align.CENTER, Align.MIN,
                                                                                     Align.MIN))
        end -= Pos(0, slot_bottom, z0) * Box(p.slot_w, p.barrel_d, p.pin_out, align=(Align.CENTER, Align.MIN,
                                                                                    Align.MIN))
        out.append((name, Part(end.solids())))
    out.append(("wheel", Pos(0, wheel_top - p.wheel_d / 2, 0) * Cylinder(p.wheel_d / 2, p.wheel_reach, align=UP)))
    return out
