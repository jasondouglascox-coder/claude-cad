"""Every dimension in one place (mm). A design change is a one-line edit here; tests derive from these.

A flat Christmas-tree tab that holds one pair of earrings through two holes. Print orientation: flat on its back
on the bed, X across, Y up the tree (trunk at Y = 0), the chamfered face up (+Z)."""
from dataclasses import dataclass

from cadkit import Printer


@dataclass(frozen=True)
class Params:
    # the tree: tier i is a triangle from base y to its point, half as wide as tier_half[i] at the base
    width: float = 24.0  # across the bottom tier's tips: the user scaled the first one to 80% (2026-12-02)
    height: float = 40.0  # trunk bottom to the top point (~1.6")
    trunk_w: float = 6.4
    trunk_h: float = 4.8
    tiers: tuple = (  # (base y, base half-width, point y), as fractions of height and width / 2
        (0.12, 1.00, 0.62),
        (0.40, 0.80, 0.84),
        (0.64, 0.58, 1.00),
    )
    tip_r: float = 1.0  # rounds every tier tip (>= chamfer, so the chamfer runs round it evenly)
    inner_r: float = 0.6  # rounds the inside corners where a tier meets the one above
    t: float = 2.4  # thickness: 12 layers
    chamfer: float = 0.6  # 45 degrees round the top edge and into each hole: 3 layers
    # the earring holes: through, side by side in the bottom tier
    hole_d: float = 1.6  # earring wire is ~0.8; small holes print ~0.3 under (kept full size at 80%)
    hole_dx: float = 4.8  # each hole this far either side of the center line (9.6 apart)
    hole_y: float = 11.2  # above the trunk bottom
    # the lid: a tree-shaped shell that slides down over the tab and sits on the table round it, green bauble domes
    # on its roof. Printed right side up, open end on the bed: the roof bridges the inside (hidden)
    fit: float = 0.15  # gap each side between the tab's edge and the lid's wall: snug
    lid_wall: float = 1.2  # 3 lines
    stud_room: float = 5.0  # clear above the tab for stud fronts
    roof: float = 1.2  # 6 layers over the bridge
    lid_chamfer: float = 0.6  # round the lid's top edge
    max_bridge: float = 22.0  # widest span the roof may bridge
    bauble_r: float = 1.6  # each bauble a dome on the roof: a sphere this size, centred on the roof top,
    bauble_h: float = 1.4  # cut flat this high (7 layers; a whole half-sphere's pole leaves the mesh open)
    baubles: tuple = (  # (x as a fraction of half-width from the center line, y as a fraction of height)
        (-0.62, 0.19), (0.05, 0.25), (0.62, 0.18), (0.32, 0.38),
        (-0.42, 0.48), (0.45, 0.49), (-0.05, 0.62),
        (-0.22, 0.73), (0.22, 0.80),
    )
    filaments: tuple = (("PLA", "#C8102E"), ("PLA", "#2E8B3A"), ("PLA", "#000000"), ("PLA", "#6F4A2A"))
    filament_red: int = 1  # AMS slot
    filament_green: int = 2
    printer: Printer = Printer()

    def __post_init__(self):
        """Heights land on the printer's layers (yours, from cadkit.settings), so the top and chamfer print whole."""
        for name in ("t", "chamfer", "stud_room", "roof", "lid_chamfer", "bauble_h"):
            object.__setattr__(self, name, self.printer.snap(getattr(self, name)))
        if self.tip_r < self.chamfer:
            raise ValueError(f"tip_r {self.tip_r} under chamfer {self.chamfer}: the chamfer would pinch the tips")
        if self.chamfer >= self.t:
            raise ValueError(f"chamfer {self.chamfer} must be under the thickness {self.t}")

    @property
    def lid_inner_h(self) -> float:
        """Inside height of the lid: the tab plus room for the studs."""
        return self.t + self.stud_room

    @property
    def lid_h(self) -> float:
        """The lid's roof top, where the baubles sit."""
        return self.lid_inner_h + self.roof


P = Params()
