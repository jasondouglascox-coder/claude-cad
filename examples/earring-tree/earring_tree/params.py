"""Every dimension in one place (mm). A design change is a one-line edit here; tests derive from these.

A flat Christmas-tree tab that holds one pair of earrings through two holes. Print orientation: flat on its back
on the bed, X across, Y up the tree (trunk at Y = 0), the chamfered face up (+Z)."""
from dataclasses import dataclass

from cadkit import Printer


@dataclass(frozen=True)
class Params:
    # the tree: tier i is a triangle from base y to its point, half as wide as tier_half[i] at the base
    width: float = 30.0  # across the bottom tier's tips (~1.2")
    height: float = 50.0  # trunk bottom to the top point (~2")
    trunk_w: float = 8.0
    trunk_h: float = 6.0
    tiers: tuple = (  # (base y, base half-width, point y), as fractions of height and width / 2
        (0.12, 1.00, 0.62),
        (0.40, 0.80, 0.84),
        (0.64, 0.58, 1.00),
    )
    tip_r: float = 1.2  # rounds every tier tip (>= chamfer, so the chamfer runs round it evenly)
    inner_r: float = 0.8  # rounds the inside corners where a tier meets the one above
    t: float = 3.0  # thickness: 15 layers
    chamfer: float = 0.8  # 45 degrees round the top edge and into each hole: 4 layers
    # the earring holes: through, side by side in the bottom tier
    hole_d: float = 1.6  # earring wire is ~0.8; small holes print ~0.3 under
    hole_dx: float = 6.0  # each hole this far either side of the center line (12 apart)
    hole_y: float = 14.0  # above the trunk bottom
    filaments: tuple = (("PLA", "#C8102E"), ("PLA", "#FFFFFF"), ("PLA", "#000000"), ("PLA", "#6F4A2A"))
    filament_red: int = 1  # AMS slot
    printer: Printer = Printer()

    def __post_init__(self):
        """Heights land on the printer's layers (yours, from cadkit.settings), so the top and chamfer print whole."""
        for name in ("t", "chamfer"):
            object.__setattr__(self, name, self.printer.snap(getattr(self, name)))
        if self.tip_r < self.chamfer:
            raise ValueError(f"tip_r {self.tip_r} under chamfer {self.chamfer}: the chamfer would pinch the tips")
        if self.chamfer >= self.t:
            raise ValueError(f"chamfer {self.chamfer} must be under the thickness {self.t}")


P = Params()
