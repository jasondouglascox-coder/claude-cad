"""Every dimension in one place (mm). A design change is a one-line edit here; tests derive from these.

A replacement barrel for a small rotary rock tumbler: its axle pins drop into the slots at the tops of the
cradle's two ends, and it rests on the rubber drive wheel near the right end, which turns it by friction. Sized
for a small batch (a handful of garnets): a ~70 ml chamber, so the stones fill it two thirds.

Two printed bodies and two pins. The cap is the wheel end: a Ø85 tread ring on ribs round a threaded skirt, and
its face closes the chamber. The cup is the chamber, its neck screwing into the cap, closed at the far end and
carried on a hollow foot out to the left slot. Each end has a socket for an axle pin, printed lying down.

Assembly frame: the axis is Z, the cap's face (the right end) at Z = 0, the cup's foot at Z = length. Print frame:
the cap on its face, the cup on its foot, the pins on a flat. The cup's print frame is the assembly flipped: its
z_cup = length - Z."""
import math
from dataclasses import dataclass

from cadkit import Printer


@dataclass(frozen=True)
class Params:
    # the cradle (docs/measurements.md)
    slot_w: float = 6.0  # the pivot slots at the tops of the two ends
    wheel_drop: float = 39.0  # top of the rubber drive wheel, below the bottom of a slot
    tip_to_tip: float = 122.0  # outside of one pivot to the outside of the other
    inside: float = 100.0  # between the cradle's two ends (user: make the inside 100)
    wheel_reach: float = 13.0  # the drive wheel sticks out this far from the right end's inside face
    wheel_d: float = 12.0  # the rubber wheel (estimated off the photo; only the clash model uses it)
    # barrel
    end_float: float = 1.0  # each end, between the barrel and the cradle (review: none bound it)
    pin_d: float = 5.0  # axle pins as designed (user: make it 5 in the 6 mm slot): sets the sockets and the tread
    lift: float = 1.0  # the pins ride this far above the slot bottoms, so the barrel's weight sits on the wheel
    tread_len: float = 22.0  # the Ø85 ring the wheel runs on, from the right end
    tread_t: float = 3.0
    ribs: int = 6  # carry the tread off the cap's skirt
    rib_w: float = 2.4
    # chamber (user 2026-12-01: only a handful of garnets, so a small chamber, not filler)
    chamber_ml: float = 70.0  # inside the cup and cap when screwed together; fill it two thirds
    chamber_d: float = 50.0  # inside
    wall: float = 3.0  # round the chamber: thick enough to stay watertight in PLA
    end_t: float = 3.0  # the cap's face and the chamber's floor
    foot_d: float = 40.0  # the cup's hollow foot, its print base: wide enough to stand 96 mm tall on the bed
    foot_wall: float = 3.0
    foot_ribs: int = 4  # tie the pin socket's boss to the foot's wall
    # thread: the cup's neck is the bolt, the cap's skirt the nut
    cap_wall: float = 2.4  # the skirt's outside, over the nut ridge
    neck_wall: float = 2.4
    pitch: float = 4.0
    thread_depth: float = 1.2
    thread_crest: float = 0.5
    thread_clear: float = 0.3  # radial
    thread_flank: float = 40.0  # degrees off the axis: prints upright inside and out
    thread_len: float = 18.0  # the skirt, past the cap's face
    min_turns: float = 2.5  # engaged, screwed home
    gasket_t: float = 1.0  # neck top to the cap's face: room for the gasket (inner tube, sheet rubber)
    shoulder_gap: float = 0.6  # the skirt stops short of the cup's shoulder, so the gasket takes the squeeze
    # axle pin sockets
    socket_depth: float = 8.0
    socket_clear: float = 0.3  # diametral: holes print small (0.2 was tight on this printer); glue fills it
    boss_d: float = 12.0  # round each socket
    socket_roof: float = 2.0  # boss above the socket's cone tip
    pin_flat: float = 0.2  # the pin prints lying down on a flat this deep (the far pin bears on it)
    pin_chamfer: float = 0.5
    pin_undersize: float = 0.4  # the pins print this much under pin_d: at pin_d they were too tight in the printed
    #                             sockets (user); the barrel keeps its sockets, so only the pins reprint
    pin_lens: tuple = (20.0, 25.0)  # each pin end to end, the right (wheel) end's then the left's (user: the barrel
    #                                 came out short in the cradle, so one pin longer); a spare of each
    # tread ring (user: the barrel came out ~2 mm short of the wheel): a sleeve over the tread, three lines thick
    ring_wall: float = 1.25  # three of Bambu's ~0.42 mm walls
    ring_fits: tuple = (0.2, 0.4, 0.6)  # diametral, over the Ø85 tread: holes print small; keep the tightest that goes
    ring_notch: float = 0.6  # 1, 2, 3 notches this deep at the top tell the fits apart
    ring_chamfer: float = 0.4  # a lead-in inside each end (and room for the tread's elephant foot)
    brim: float = 5.0  # round the cup's foot: it stands tall on a bed that slings
    # AMS: green PLA (user 2026-12-01)
    filaments: tuple = (("PLA", "#4E8A2E"), ("PLA", "#F5C518"), ("PLA", "#1A1A1A"), ("PLA", "#6B4226"))
    filament: int = 1
    printer: Printer = Printer()

    def __post_init__(self):
        """Heights land on the printer's layers (yours, from cadkit.settings), so every top prints whole."""
        for name in ("inside", "end_float", "end_t", "thread_len", "gasket_t", "shoulder_gap", "socket_depth", "tread_len"):
            object.__setattr__(self, name, self.printer.snap(getattr(self, name)))
        if self.pin_d >= self.slot_w:
            raise ValueError(f"pin_d {self.pin_d} must be under slot_w {self.slot_w}")
        if self.reach <= 0:
            raise ValueError(f"length {self.length} leaves no pin outside the barrel (tip_to_tip {self.tip_to_tip})")
        if min(self.pin_outs) < self.reach:
            raise ValueError(f"pin_lens {self.pin_lens} with {self.socket_depth} in the sockets don't reach the "
                             f"pivot tips {self.reach} past each end")
        if self.tread_len <= self.wheel_reach + self.end_float:
            raise ValueError(f"tread_len {self.tread_len} must cover the wheel's {self.wheel_reach} with the barrel "
                             f"shoved {self.end_float} either way")
        if self.floor_z < self.foot_top + self.end_t:
            raise ValueError(f"chamber_ml {self.chamber_ml} too big for length {self.length}: the floor at "
                             f"{self.floor_z:.1f} runs into the foot")

    @property
    def barrel_d(self) -> float:
        """The tread, resting on the wheel with the pins lift above the slot bottoms."""
        return 2 * (self.wheel_drop + self.pin_d / 2 + self.lift)

    @property
    def radius(self) -> float:
        return self.barrel_d / 2

    @property
    def inner_r(self) -> float:
        return self.chamber_d / 2

    @property
    def body_r(self) -> float:
        """Outside of the chamber, and of the cap's skirt."""
        return self.inner_r + self.wall

    @property
    def nut_root(self) -> float:
        return self.body_r - self.cap_wall

    @property
    def bolt_root(self) -> float:
        """The neck's outside: its crest sits thread_clear inside the nut's root."""
        return self.nut_root - self.thread_clear - self.thread_depth

    @property
    def neck_in(self) -> float:
        return self.bolt_root - self.neck_wall

    @property
    def cap_len(self) -> float:
        return self.end_t + self.thread_len

    # the cup, in its print frame (foot on the bed, neck up)
    @property
    def neck_top(self) -> float:
        return self.length - self.end_t - self.gasket_t

    @property
    def shoulder_z(self) -> float:
        """The cup's outside steps in to the neck here."""
        return self.length - self.cap_len - self.shoulder_gap

    @property
    def step(self) -> float:
        """The chamber's inside steps in to the neck over a 45-degree cone this tall, ending at the shoulder."""
        return self.inner_r - self.neck_in

    @property
    def floor_z(self) -> float:
        """The chamber's floor, set by chamber_ml: the chamber is the cylinder from here, the 45-degree step, the
        neck's bore and the gasket's gap under the cap's face."""
        r, n = self.inner_r, self.neck_in
        step = math.pi * self.step * (r * r + r * n + n * n) / 3
        top = math.pi * n * n * (self.length - self.end_t - self.shoulder_z)
        cyl = self.chamber_ml * 1000 - step - top
        return self.printer.snap(self.shoulder_z - self.step - cyl / (math.pi * r * r))

    @property
    def foot_top(self) -> float:
        """The foot's straight wall ends here; a 45-degree cone takes the outside out to the chamber's."""
        return self.floor_z - self.end_t - (self.body_r - self.foot_d / 2)

    @property
    def length(self) -> float:
        """End to end: the inside less the float at each end."""
        return self.inside - 2 * self.end_float

    @property
    def end_wall(self) -> float:
        """Each cradle end, inside face to the pivot's tip."""
        return (self.tip_to_tip - self.inside) / 2

    @property
    def reach(self) -> float:
        """Each barrel end, centered, to its pivot's tip: how far a pin must stand out at least."""
        return (self.tip_to_tip - self.length) / 2

    @property
    def pin_outs(self) -> tuple[float, float]:
        """The right and left pins past the barrel's ends."""
        return tuple(n - self.socket_depth for n in self.pin_lens)

    @property
    def pin_print_d(self) -> float:
        return self.pin_d - self.pin_undersize

    @property
    def socket_d(self) -> float:
        return self.pin_d + self.socket_clear

    @property
    def gasket(self) -> tuple[float, float]:
        """A disc for the cap's face, this hole (round the pin socket's boss) and outside (inside the nut ridge's
        crest): it centres itself and covers the neck's rim."""
        return self.boss_d + 1, 2 * (self.nut_root - self.thread_depth) - 0.5


P = Params()
