"""The star's math, no CAD: three five-point stars on one vertical axis, 180/stars degrees apart, sharing the top
point (the top hub) and the notch between the legs (the center hub). Expectations come from params."""
import math

import numpy as np
import pytest

from tree_star import layout
from tree_star.params import P, Params


def test_star_is_as_tall_as_asked_and_stands_on_its_leg_tips():
    zs = [v.xyz[2] for k in range(P.stars) for v in layout.vertices(P, k)]
    assert min(zs) == pytest.approx(0, abs=1e-9)
    assert max(zs) == pytest.approx(P.height)


def test_every_star_shares_the_top_point_and_the_notch_on_the_axis():
    for name in ("T0", "V2"):
        pts = [next(v.xyz for v in layout.vertices(P, k) if v.name == name) for k in range(P.stars)]
        for q in pts:
            assert q[:2] == pytest.approx((0, 0), abs=1e-9)
            assert q == pytest.approx(pts[0])


def test_stars_are_evenly_turned_about_the_axis():
    arms = [next(v.xyz for v in layout.vertices(P, k) if v.name == "T1") for k in range(P.stars)]
    turns = sorted(math.degrees(math.atan2(y, x)) % 180 for x, y, _ in arms)
    assert np.diff(turns) == pytest.approx([180 / P.stars] * (P.stars - 1))


def test_edges_are_all_the_same_length():
    for k in range(P.stars):
        vs = layout.vertices(P, k)
        for a, b in zip(vs, vs[1:] + vs[:1]):
            assert np.linalg.norm(np.subtract(b.xyz, a.xyz)) == pytest.approx(layout.edge(P))


def test_connectors_are_one_per_corner_with_the_hubs_shared():
    kinds = [c.kind for c in layout.connectors(P)]
    assert kinds.count("tip") == 4 * P.stars
    assert kinds.count("valley") == 4 * P.stars
    assert kinds.count("top") == 1 and kinds.count("center") == 1
    hubs = [c for c in layout.connectors(P) if c.kind in ("top", "center")]
    assert all(len(c.dirs) == 2 * P.stars for c in hubs)


def test_angles_between_the_pipes():
    def angle(c):
        a, b = c.dirs[:2]
        return math.degrees(math.acos(np.dot(a, b)))
    by = {c.kind: c for c in layout.connectors(P)}
    assert angle(by["tip"]) == pytest.approx(36)
    assert angle(by["valley"]) == pytest.approx(108)
    assert layout.hub_tilt(P, "top") == pytest.approx(18)  # from the axis
    assert layout.hub_tilt(P, "center") == pytest.approx(54)


def test_socket_bottoms_leave_a_web_between_bores():
    """Valleys print with teardrop bores whose peaks point at each other: the web is measured to the peak."""
    for kind, half in (("tip", 18), ("valley", 54)):
        d, h = layout.socket_d(P, kind), math.radians(half)
        assert d * math.sin(h) - layout.peak_r(P, kind) * math.cos(h) == pytest.approx(P.web / 2)
    assert layout.peak_r(P, "tip") == layout.bore_r(P)
    assert layout.peak_r(P, "valley") > layout.bore_r(P)


def test_hub_sockets_clear_the_spindle_and_each_other():
    rb, rs = layout.bore_r(P), layout.rail_bore_r(P)
    for kind in ("top", "center"):
        d, a = layout.socket_d(P, kind), math.radians(layout.hub_tilt(P, kind))
        assert d * math.sin(a) - layout.peak_r(P, kind) * math.cos(a) >= rs + P.web - 1e-9  # peaks face the axis
        chord = 2 * d * math.sin(a) * math.sin(math.pi / (2 * P.stars))
        assert chord >= 2 * rb + P.web - 1e-9


def test_each_half_star_closes_through_a_slip_coupler():
    """With the hubs on the spindle, each star is two chains of five pipes from the top hub to the center hub; the
    last pipe of each (into the center hub) is two pieces and a coupler that slides over the gap."""
    segs = layout.segments(P)
    couplers = layout.couplers(P)
    assert len(couplers) == 2 * P.stars
    for c in couplers:
        a, b = [s for s in segs if c.name in s.ends]
        gap = b.offset - (a.offset + a.length)
        assert P.slip_gap - 1e-6 <= gap < P.slip_gap + 2 * P.cut_step  # rounding the pieces down widens it
        assert (layout.coupler_length(P) - gap) / 2 >= P.socket_depth - P.cut_step  # the coupler still grips both
        assert P.slip_gap >= P.socket_depth + 2  # room to slide the second piece into its socket
        assert layout.coupler_length(P) == pytest.approx(P.slip_gap + 2 * P.socket_depth)
        assert a.length - P.socket_depth >= layout.coupler_length(P)  # the coupler parks on the first piece
        assert "center" in a.ends + b.ends  # the pieces are equal: either takes the coupler first


def test_pipes_join_the_socket_bottoms_less_the_slack():
    pipes = layout.pipes(P)
    assert len(pipes) == 10 * P.stars
    for q in pipes:
        assert q.cut == pytest.approx(layout.edge(P) - layout.socket_d(P, q.kinds[0]) - layout.socket_d(P, q.kinds[1])
                                      - P.cut_slack)


def test_cuts_round_down_to_the_cut_step():
    """Every piece is a whole number of cut_step (1/4"), easy on a tape, and never longer than the joint allows."""
    raw = {}
    for q in layout.pipes(P):
        raw[q.name] = (q.cut - P.slip_gap) / 2 if layout.closing(q) else q.cut
    for s in layout.segments(P):
        want = raw[s.name.removesuffix("_a").removesuffix("_b")]
        steps = s.length / P.cut_step
        assert steps == pytest.approx(round(steps))
        assert want - P.cut_step < s.length <= want + 1e-6


def test_cut_list_has_three_lengths():
    cuts = layout.cut_list(P)
    assert sum(cuts.values()) == 12 * P.stars  # the six closing pipes come in two pieces
    assert sorted(cuts.values()) == [2 * P.stars, 4 * P.stars, 6 * P.stars]


def test_sticks_hold_every_cut_with_kerf():
    plan = layout.sticks(P)
    assert sorted(c for s in plan for c in s) == sorted(q.length for q in layout.segments(P))
    for s in plan:
        assert sum(s) + P.kerf * len(s) <= P.stick - P.offcut  # room on every stick to square an end or re-cut
    assert len(plan) == 4  # the shopping list says four 10 ft sticks (and a spare)


def test_spindle_runs_from_the_top_hub_floor_through_the_center_hub_into_the_post():
    want = layout.R(P) + layout.r_in(P) - P.top_floor + P.spindle_below + P.overlap
    assert layout.spindle_length(P) == pytest.approx(want)
    assert layout.spindle_length(P) < 10.5 * 304.8  # cut from one top rail


def test_bad_params_are_refused():
    with pytest.raises(ValueError, match="stars"):
        Params(stars=1)
    with pytest.raises(ValueError, match="wall"):
        Params(wall=0.6)
