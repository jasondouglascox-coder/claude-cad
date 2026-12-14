"""Every dimension in one place (mm). A design change is a one-line edit here; tests derive from these.

A 46" three-way star for an apple tree: three five-point star outlines of 3/4" Schedule 40 PVC on one vertical
axis, 60 degrees apart, sharing the top point (top hub) and the notch between the legs (center hub). A steel
spindle (1-3/8" chain-link fence top rail) runs up the axis through the center hub into the top hub, and drops
into a post of the same rail strapped up the trunk. Printed connectors in gray PETG; every socket has a cross hole
for a cable tie through the pipe. See docs/specs/tree-star.md."""
from dataclasses import dataclass

from cadkit import Printer


@dataclass(frozen=True)
class Params:
    height: float = 46 * 25.4  # top point to the leg tips: 46", the most that cuts from four 10 ft sticks
    stars: int = 3  # on one axis, 180/stars degrees apart
    pvc_od: float = 26.67  # 3/4" Schedule 40 PVC, 1.050" (ASTM D1785)
    pvc_fit: float = 0.2  # diametral clearance in a socket: the coupon's ring 1 fit right (2026-12-13)
    pvc_fits: tuple = (0.2, 0.35, 0.5, 0.65, 0.8)  # the coupon's rings, 1 to 5 notches
    socket_depth: float = 32.0  # about 1-1/4", like a store-bought fitting
    wall: float = 3.0  # socket wall
    web: float = 2.0  # least plastic between two bores, or a bore and the spindle
    max_overhang: float = 43.0  # teardrops keep every underside within this of vertical (45 with margin)
    rail_od: float = 33.0  # the user's "1-3/8" top rail, measured 33 mm (nominal 34.93: the coupon rings were all loose)
    rail_fit: float = 1.0  # diametral clearance round the spindle: a 34 mm bore, slips on (the user's call)
    rail_fits: tuple = (0.3, 0.5, 0.7)
    gauge_top: float = 36.0  # rail gauge (no calipers): bore at the rim, narrowing going down...
    gauge_taper: float = 0.1  # ...this much per mm of depth...
    gauge_h: float = 50.0  # ...to 31 mm at the bottom
    gauge_wall: float = 2.4
    rail_wall: float = 4.0  # hub sleeve round the spindle
    top_floor: float = 20.0  # top hub: from the point down to the spindle's end
    collar: float = 30.0  # center hub: sleeve past the vertex (into the star), carries the bolt
    bolt_d: float = 6.8  # 1/4"-20 bolt through the collar and spindle
    tie_d: float = 6.6  # tips, valleys, couplers: cross hole per socket, guides a 1/4" bit, passes a 4.8 mm cable tie
    screw_d: float = 4.4  # hubs (neighbors crowd a tie): hole through the outer wall for a #8 sheet-metal screw
    slip_gap: float = 40.0  # each half-star closes with its last pipe in two pieces this far apart under a coupler
    cut_slack: float = 2.0  # pipes cut this much under socket-bottom to socket-bottom, so loops close
    cut_step: float = 25.4 / 4  # then rounded down to a whole 1/4", easy to mark (a short pipe just sits shy)
    stick: float = 3048.0  # 10 ft PVC
    kerf: float = 3.0
    offcut: float = 50.0  # left on every stick, to square an end or re-cut a bad piece
    spindle_below: float = 450.0  # spindle showing between the center hub and the post's top
    overlap: float = 150.0  # spindle's swaged end down inside the post (only the swage fits): measure yours
    ring_h: float = 16.0  # fit coupon rings
    ring_wall: float = 2.4
    notch_w: float = 2.0
    notch_d: float = 1.0
    # the AMS lite (type, color) per slot: the connectors print in gray PETG, slot 1
    filaments: tuple = (("PETG", "#8A8A8A"), ("PETG", "#5A3A1E"), ("PLA", "#000000"), ("PLA", "#6F4A2A"))
    filament_gray: int = 1
    printer: Printer = Printer()

    def __post_init__(self):
        for name in ("ring_h", "collar", "gauge_h"):
            object.__setattr__(self, name, self.printer.snap(getattr(self, name)))
        if self.stars < 2:
            raise ValueError(f"stars {self.stars}: need at least 2 on the axis to see one from every side")
        if self.wall < 2 * self.printer.nozzle:
            raise ValueError(f"wall {self.wall} is under two nozzle widths")
        if self.slip_gap < self.socket_depth + 2:
            raise ValueError(f"slip_gap {self.slip_gap}: the second piece needs a socket_depth of room to go in")
        if self.tie_d >= self.socket_depth - 2 * self.wall:
            raise ValueError(f"tie_d {self.tie_d} doesn't fit in a {self.socket_depth} socket")


P = Params()
