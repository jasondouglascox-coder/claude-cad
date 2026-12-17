"""Kinematics: where every carrier is at every moment, and proof that the strands plait."""
from math import atan2, degrees, hypot, pi

import numpy as np
import pytest

from braider import layout
from braider.params import P, Params


def test_carriers_start_and_end_each_lobe_at_p():
    for u in (0.0, 1.0, 2.0 - 1e-9):
        x, y = layout.carrier_xy(P, u)
        assert hypot(x, y) == pytest.approx(0, abs=1e-6)


def test_away_from_p_carriers_ride_at_lobe_radius():
    x, y = layout.carrier_xy(P, 0.5)  # half way round A: the far side
    assert hypot(x + P.gap / 2, y) == pytest.approx(P.lobe_r)
    x, y = layout.carrier_xy(P, 1.5)
    assert hypot(x - P.gap / 2, y) == pytest.approx(P.lobe_r)


def test_path_is_smooth_through_p_and_crosses_at_the_set_angle():
    e = 1e-5
    before, after = np.array(layout.carrier_xy(P, 1 - e)), np.array(layout.carrier_xy(P, 1 + e))
    d_in, d_out = -before, after  # both should point along one straight line through P
    a_in, a_out = atan2(d_in[1], d_in[0]), atan2(d_out[1], d_out[0])
    assert degrees(a_in) == pytest.approx(degrees(a_out), abs=0.01)
    lean = 90 + degrees(a_out)  # off straight down (-y), the gears' common direction at P
    assert lean == pytest.approx(P.cross_deg, abs=0.05)
    # the other path (B -> A) is the mirror image: the X
    other = np.array(layout.carrier_xy(P, e))
    assert degrees(atan2(other[1], other[0])) == pytest.approx(-90 - P.cross_deg, abs=0.05)


def test_carriers_sit_in_three_notches_120_degrees_apart():
    for tau in np.linspace(0, 2, 37):
        for k in range(P.carriers):
            u = layout.phase(P, tau, k)
            gear, ang = layout.gear_frame_angle(P, tau, u)
            step = 360 / P.carriers
            assert (degrees(ang) / step) == pytest.approx(round(degrees(ang) / step), abs=1e-6)


def test_carriers_never_bump_each_other():
    taus = np.linspace(0, 2, 2001)
    assert layout.min_spacing(P, taus) > max(P.boat_len, P.keeper_d) + 2


def test_strands_plait_not_twist():
    word = layout.braid_word(P, turns=6)
    assert len(word) >= 6
    for a, b in zip(word, word[1:]):
        assert a[0] != b[0], "consecutive crossings must alternate left pair / right pair"
        assert a[1] != b[1], "and alternate over / under, or it's a rope twist"


def test_a_too_shallow_x_fails_validation():
    with pytest.raises(ValueError):
        layout.validate(Params(cross_deg=5))


def test_same_way_round_both_lobes_is_a_rope_and_the_check_sees_it(monkeypatch):
    real = layout.carrier_xy

    def rope(p, u):  # B's lobe flipped top to bottom: both lobes now turn the strands the same way
        x, y = real(p, u)
        return (x, -y) if u % 2 >= 1 else (x, y)

    monkeypatch.setattr(layout, "carrier_xy", rope)
    word = layout.braid_word(P, turns=4)
    assert len({s for _, s in word}) == 1


@pytest.fixture(scope="module")
def swept():
    return {g: layout.sweep(P, g, samples=2880) for g in (layout.A, layout.B)}


def test_some_gear_pushes_every_carrier_all_the_time(swept):
    taus = np.linspace(0, 2 / P.carriers, 240)  # every carrier passes the same way, 2/n turns apart
    lost = [round(t, 4) for t in taus if not layout.pushers(P, t, 0, swept, reach=P.push_slack)]
    assert lost == []


def test_the_check_sees_a_carrier_nothing_pushes(swept):
    short = Params(rim_over=-8)  # rim inside the carriers' circle: no wall reaches them
    assert layout.pushers(short, 0.25, 0, swept, reach=P.push_slack) == []
    assert layout.pushers(P, 0.003, 0, swept, reach=0.1) == []  # the handover does have a little slack


def test_notch_paths_are_open_curves_in_reach_of_the_rim():
    for g in (layout.A, layout.B):
        runs = layout.notch_paths(P, g)
        assert 2 <= len(runs) <= 4
        for r in runs:
            assert np.min(np.hypot(*r.T)) < P.rim
            steps = np.diff(r, axis=0)
            turns = np.einsum("ij,ij->i", steps[1:], steps[:-1])
            assert (turns >= 0).all(), "no run doubles back"
        # the notch reaches down to the lobe radius, where the carrier rides
        assert min(np.min(np.hypot(*r.T)) for r in runs) == pytest.approx(P.lobe_r, abs=0.01)


def test_nubs_follow_the_path_boat_l_apart():
    for u in (0.0, 0.3, 0.97, 1.0, 1.4):
        f, b = layout.nubs(P, u)
        assert np.hypot(*(f - b)) == pytest.approx(P.boat_l)


def curvature(p, u, e=1e-4):
    a, b, c = (np.array(layout.carrier_xy(p, v)) for v in (u - e, u, u + e))
    d1, d2 = (c - a) / (2 * e), (c - 2 * b + a) / e**2
    return (d1[0] * d2[1] - d1[1] * d2[0]) / np.hypot(*d1) ** 3


def test_path_curvature_is_continuous():
    """No kinks for the nubs: straight through P, and the bulge meets the lobe circle at the lobe's curvature."""
    assert curvature(P, 1.0) == pytest.approx(0, abs=1e-3)
    edge = P.bulge / (2 * pi)
    for u in (edge, 1 - edge):
        assert curvature(P, u - 1e-4) == pytest.approx(curvature(P, u + 1e-4), abs=1e-3)
    assert abs(curvature(P, 0.5)) == pytest.approx(1 / P.lobe_r, rel=1e-3)


def test_groove_paths_turn_gently():
    """Each nub's path bends no tighter than a few nub widths: the foot swings smoothly, no kinks to jam on."""
    us = np.linspace(0, 2, 20001)
    for which in (0, 1):
        pts = np.array([layout.nubs(P, u)[which] for u in us])
        d1 = np.gradient(pts, us, axis=0)
        d2 = np.gradient(d1, us, axis=0)
        k = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / np.hypot(*d1.T) ** 3
        assert 1 / k.max() > 4 * P.nub_d
