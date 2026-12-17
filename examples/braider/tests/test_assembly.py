"""The backbone: every part placed at many moments of the cycle, nothing overlapping anything."""
import numpy as np
import pytest

from braider import assembly
from braider.params import P, Params
from build123d import Pos

from braider import parts
from cadkit.clash import find_clashes

# a third of a turn repeats the picture (carriers 2/n apart); sample it finely round the handover at P (tau = 0)
TAUS = [0.0, 0.004, 0.012, 0.03, 0.06, 0.1, 0.15, 0.2, 0.25, 0.29, 0.32]


@pytest.mark.parametrize("tau", TAUS)
def test_nothing_clashes(tau):
    assert find_clashes(assembly.placed_parts(P, tau)) == []


def test_too_tight_notches_clash():
    """The check can fail: notches smaller than the spindle must hit it."""
    tight = Params(notch_clear=-0.6)
    clashes = find_clashes(assembly.placed_parts(tight, 0.1))
    assert any(a.startswith("horn") or b.startswith("horn") for a, b, _ in clashes)


def test_carriers_ride_on_the_plate_with_nubs_in_the_groove():
    items = dict(assembly.placed_parts(P, 0.1))
    plate = items["track_plate"]
    for k in range(P.carriers):
        foot = items[f"foot_{k}"]
        assert foot.bounding_box().min.Z == pytest.approx(-P.nub_h)
        assert foot.distance_to(plate) == pytest.approx(0, abs=1e-3)  # resting on it
        assert (foot & plate).volume == pytest.approx(0, abs=1e-3)  # and its nubs clear of the groove's walls


@pytest.mark.parametrize("tau", [0.0, 0.03, 0.1, 0.17, 0.25, 0.32])
def test_carriers_cannot_lift_out_of_the_groove(tau):
    """Strands pull the carriers up: each one, lifted most of a nub's height, must hit a horn disc first (disc A
    over its foot on A's loop, disc B over the keeper flange on B's loop), so its nubs never leave the groove."""
    items = dict(assembly.placed_parts(P, tau))
    horns = [items["horn_a"], items["horn_b"]]
    lift = Pos(0, 0, P.nub_h * 0.6)
    for k in range(P.carriers):
        carrier = [lift * items[f"foot_{k}"], lift * items[f"post_{k}"]]
        assert any((c & h).volume > 1e-3 for c in carrier for h in horns), f"carrier {k} lifts free at tau {tau}"


@pytest.mark.parametrize("tau", [0.0, 0.01, 0.03, 0.06, 0.1, 0.17, 0.25, 0.32])
def test_skinny_plate_still_carries_every_foot(tau):
    """The plate is only a figure-8 band, but every foot lies wholly on it all the way round."""
    outline = parts.plate_outline(P)
    for k in range(P.carriers):
        loose = parts.foot_footprint(P, k, tau) - outline
        assert loose.area < 0.01, f"foot {k} hangs {loose.area:.2f} mm2 off the plate at tau {tau}"
