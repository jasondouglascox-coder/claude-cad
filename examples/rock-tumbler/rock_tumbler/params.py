"""Every dimension in one place (mm). A design change is a one-line edit here; tests derive from these.

A replacement barrel for a small rotary rock tumbler: a closed cylinder whose axle pins drop into the slots at the
tops of the cradle's two ends, resting on the rubber drive wheel near the right end, which turns it by friction.
Three kinds of part: the cup (closed right end, threaded neck at the left), the cap that screws over the neck onto a
gasket, flush with the cup's outside, and two axle pins pushed into sockets on the ends.

Assembly frame: the barrel's axis is Z, the cup's closed end at Z = 0, the cap's outer face at Z = length. Print
frame: the cup and cap stand on their closed ends, the pins lie flat."""
from dataclasses import dataclass

from cadkit import Printer


@dataclass(frozen=True)
class Params:
    # the cradle (docs/measurements.md)
    slot_w: float = 6.0  # the pivot slots at the tops of the two ends
    wheel_drop: float = 39.0  # top of the rubber drive wheel, below the bottom of a slot
    tip_to_tip: float = 122.0  # outside of one pivot to the outside of the other
    wheel_reach: float = 13.0  # the drive wheel sticks out this far from the right end's inside face
    wheel_d: float = 12.0  # the rubber wheel (estimated off the photo; only the clash model uses it)
    # barrel
    length: float = 100.0  # end to end, cap on (user: make the inside 100)
    pin_d: float = 5.0  # axle pins (user: make it 5 in the 6 mm slot)
    lift: float = 1.0  # the pins ride this far above the slot bottoms, so the barrel's weight sits on the wheel
    wall: float = 3.0  # round the barrel: thick enough to stay watertight in PLA
    end_t: float = 3.0  # the closed end and the cap's face
    # thread: the cup's neck is the bolt, the cap the nut
    cap_wall: float = 2.4  # the cap's outside, over the nut ridge
    neck_wall: float = 2.4
    pitch: float = 4.0
    thread_depth: float = 1.2
    thread_crest: float = 0.5
    thread_clear: float = 0.3  # radial
    thread_flank: float = 40.0  # degrees off the axis: prints upright inside and out
    thread_len: float = 14.0  # the cap's skirt, inside its face
    gasket_t: float = 1.0  # neck top to the cap's inside face: room for the gasket (inner tube, sheet rubber)
    min_turns: float = 2.5  # engaged, screwed home
    shoulder_gap: float = 0.6  # the cap's rim stops short of the cup's shoulder, so the gasket takes the squeeze
    # axle pin sockets
    socket_depth: float = 8.0
    socket_clear: float = 0.1  # diametral: a push fit, a drop of superglue
    boss_d: float = 12.0  # round each socket, inside the barrel
    socket_roof: float = 2.0  # boss above the socket's cone tip
    pin_flat: float = 0.4  # the pin prints lying down on a flat this deep
    pin_chamfer: float = 0.5
    spare_pins: int = 2
    filament: int = 3  # AMS slot: whatever PLA is spare (black)
    printer: Printer = Printer()

    def __post_init__(self):
        """Heights land on the printer's layers (yours, from cadkit.settings), so every top prints whole."""
        for name in ("length", "end_t", "thread_len", "gasket_t", "shoulder_gap", "socket_depth"):
            object.__setattr__(self, name, self.printer.snap(getattr(self, name)))
        if self.pin_d >= self.slot_w:
            raise ValueError(f"pin_d {self.pin_d} must be under slot_w {self.slot_w}")
        if self.pin_out <= 0:
            raise ValueError(f"length {self.length} leaves no pin outside the barrel (tip_to_tip {self.tip_to_tip})")

    @property
    def barrel_d(self) -> float:
        """Resting on the wheel with the pins lift above the slot bottoms."""
        return 2 * (self.wheel_drop + self.pin_d / 2 + self.lift)

    @property
    def radius(self) -> float:
        return self.barrel_d / 2

    @property
    def inner_r(self) -> float:
        return self.radius - self.wall

    @property
    def nut_root(self) -> float:
        """The cap's inside, where its ridge stands."""
        return self.radius - self.cap_wall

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

    @property
    def shoulder_z(self) -> float:
        """The cup's outside steps in to the neck here (assembly frame)."""
        return self.length - self.cap_len - self.shoulder_gap

    @property
    def neck_top(self) -> float:
        return self.length - self.end_t - self.gasket_t

    @property
    def pin_out(self) -> float:
        """Each pin past the barrel's end, to the pivot's tip."""
        return (self.tip_to_tip - self.length) / 2

    @property
    def pin_len(self) -> float:
        return self.pin_out + self.socket_depth

    @property
    def socket_d(self) -> float:
        return self.pin_d + self.socket_clear

    @property
    def gasket_od(self) -> float:
        """Cut the gasket to this outside and neck_in * 2 inside: it covers the neck's rim."""
        return 2 * self.bolt_root


P = Params()
