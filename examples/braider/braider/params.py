"""Every dimension in one place (mm). A design change is a one-line edit here; tests derive from these.

The machine: two horn gears side by side, A on the left turning clockwise, B on the right counter-clockwise (seen
from above). Three carriers each hold a strand and ride a figure-8 track: once round A, cross at the middle point P,
once round B, cross back. One lobe turns them one way and the other lobe the other way, so the strands cross
left-over-middle, right-over-middle: a plait, not a twist. Angles in degrees.
"""
from dataclasses import dataclass
from math import radians, tan

import numpy as np

from cadkit import Printer


@dataclass(frozen=True)
class Params:
    gap: float = 60.0  # gear centre to gear centre; P, where carriers change gears, is halfway
    lobe_r: float = 24.0  # carrier radius round each gear, away from P
    cross_deg: float = 30.0  # each path leans this far off the gears' common tangent at P: an X of 60 degrees
    bulge_deg: float = 70.0  # how far round from P a carrier moves out from lobe_r to cross_r
    carriers: int = 3  # strands; also the notches per horn gear
    spindle_d: float = 6.0  # carrier post where the horn gear notches push it
    boat_l: float = 14.0  # carrier foot, nub to nub along the track, long enough to go straight through the X
    nub_d: float = 3.0  # foot nubs that ride in the groove
    bobbin_d: float = 16.0  # strand spool on each carrier
    rim_over: float = 2.5  # horn gear rim beyond cross_r, so its notch walls still push a carrier at P
    notch_clear: float = 0.3  # radial gap round the spindle in a notch
    push_slack: float = 1.0  # most a carrier may fall behind its notch wall, at the handover at P
    # the stack, z = 0 on the track plate's top face
    plate_t: float = 6.0  # track plate
    groove_depth: float = 3.0
    groove_clear: float = 0.4  # groove width over the nub
    nub_h: float = 2.4
    boat_t: float = 1.6  # carrier foot plate, sliding on the track plate
    boat_w: float = 7.0
    disc_t: float = 4.0  # horn gear disc
    disc_gap: float = 0.6  # foot to disc A, disc A to disc B
    hub_d: float = 14.0  # under each disc, down to the plate: sets its height
    shaft_d: float = 8.0  # D-shaft, gear + shaft printed as one
    shaft_flat: float = 1.0  # depth of the D's flat
    fit: float = 0.3  # diametral clearance, turning fits
    press: float = 0.0  # diametral clearance, press fits (post peg in foot)
    peg_d: float = 3.0  # carrier post into its foot
    collar_d: float = 10.0  # on the post above disc B; the bobbin sits on it
    collar_t: float = 1.0
    post_d: float = 5.0  # bobbin spindle
    bobbin_h: float = 12.0
    bobbin_core: float = 8.0
    flange_t: float = 1.2
    bobbin_drag: float = 0.15  # diametral clearance on the post: a little friction so strands pay out under tension
    eye_d: float = 2.5  # strand eyelet through the post top
    eye_over: float = 5.0  # post above the bobbin to the eyelet's centre
    module: float = 1.5  # spur gears under the plate, A and B 1:1
    crank_teeth: int = 46  # crank gear, meshing A from the left
    spur_t: float = 6.0
    under: float = 1.5  # spur gear to the plate's underside
    floor_t: float = 3.0  # tray
    wall: float = 3.0
    pivot_d: float = 6.0  # pin up from the tray floor into each gear's bottom
    pivot_h: float = 4.0
    boss_d: float = 12.0  # each gear turns on a low boss, not the whole floor
    boss_h: float = 0.6
    crank_t: float = 4.0  # crank arm, lying on the plate
    crank_r: float = 22.0
    knob_d: float = 10.0
    knob_h: float = 22.0
    printer: Printer = Printer()

    def __post_init__(self):
        for name in ("plate_t", "groove_depth", "nub_h", "boat_t", "disc_t", "disc_gap", "collar_t", "spur_t",
                     "under", "floor_t", "flange_t", "boss_h", "crank_t"):
            object.__setattr__(self, name, self.printer.snap(getattr(self, name)))

    @property
    def gear_teeth(self) -> int:
        return round(self.gap / self.module)

    @property
    def boat_len(self) -> float:
        return self.boat_l + self.nub_d + 3.0

    @property
    def disc_z(self) -> dict:
        """Bottom of each horn disc above the plate."""
        a = self.boat_t + self.disc_gap
        return {"A": a, "B": a + self.disc_t + self.disc_gap}

    @property
    def spindle_top(self) -> float:
        return self.disc_z["B"] + self.disc_t + self.disc_gap

    @property
    def crank_gap(self) -> float:
        """Crank gear centre to A's centre."""
        return self.module * (self.gear_teeth + self.crank_teeth) / 2

    @property
    def cross_r(self) -> float:
        """Carrier radius at P: on both gears' circles at once."""
        return self.gap / 2

    @property
    def rim(self) -> float:
        return self.cross_r + self.rim_over

    @property
    def bulge(self) -> float:
        return radians(self.bulge_deg)

    @property
    def bulge_poly(self) -> tuple:
        """Coefficients of h(x), x = angle from P / bulge, radius = lobe_r + (cross_r - lobe_r) h: a quintic with
        h(0) = 1 leaning cross_deg, curvature zero at P (the X runs straight through), and h, h', h'' = 0 at x = 1
        (curvature meets the lobe circle's): no kinks anywhere for the foot nubs to jam on."""
        R, d, w = self.cross_r, self.cross_r - self.lobe_r, self.bulge
        a = -tan(radians(self.cross_deg)) * w * R / d
        rp = d * a / w
        b = (R * R + 2 * rp * rp) / R * w * w / d
        c3, c4, c5 = np.linalg.solve([[1, 1, 1], [3, 4, 5], [6, 12, 20]], [-(1 + a + b / 2), -(a + b), -b])
        return (1.0, a, b / 2, float(c3), float(c4), float(c5))


P = Params()
