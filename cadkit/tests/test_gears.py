"""cadkit.shapes.spur_gear: involute teeth that mesh at the textbook centre distance and not closer."""
from math import pi

import pytest
from build123d import Pos, Rot

from cadkit.shapes import gear_profile, spur_gear

M, Z = 1.5, 20


def test_tip_and_root_diameters():
    g = spur_gear(M, Z, 5)
    bb = g.bounding_box()
    assert bb.size.X == pytest.approx(M * (Z + 2), abs=0.05)
    assert bb.size.Z == pytest.approx(5)
    assert len(g.solids()) == 1


def test_profile_has_one_tooth_per_pitch():
    prof = gear_profile(M, Z)
    assert len(prof.faces()) == 1
    # area between the root and tip circles is about half teeth, half gaps
    ra, rf = M * (Z + 2) / 2, M * Z / 2 - 1.25 * M
    teeth = prof.area - pi * rf**2
    assert 0.35 < teeth / (pi * (ra**2 - rf**2)) < 0.6


def mates(z1, z2, gap):
    a = spur_gear(M, z1, 5)
    b = Pos(gap, 0, 0) * Rot(0, 0, 180 + 180 / z2) * spur_gear(M, z2, 5)  # a gap faces a tooth
    return (a & b).volume


def test_meshes_at_the_textbook_centre_distance():
    assert mates(Z, Z, M * Z) == pytest.approx(0, abs=1e-3)
    assert mates(Z, 30, M * (Z + 30) / 2) == pytest.approx(0, abs=1e-3)


def test_too_close_clashes():
    assert mates(Z, Z, M * Z - 0.6) > 0.5


def test_bore():
    g = spur_gear(M, Z, 5, bore=8)
    assert g.volume < spur_gear(M, Z, 5).volume - pi * 16 * 5 + 1
