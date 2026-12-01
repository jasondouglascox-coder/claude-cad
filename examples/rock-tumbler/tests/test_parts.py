"""Test first: the barrel's parts print upright with no supports, seal, and fit the cradle; all derived from params."""
import math

import pytest
from build123d import Align, Box, Pos

from cadkit.checks import downward_faces, off_layer_z, open_edges, printable_problems
from cadkit.clash import find_clashes
from cadkit.shapes import thread_gap
from rock_tumbler.assembly import cradle, placed_parts
from rock_tumbler.params import P, Params
from rock_tumbler.parts import bolt_z0, cap_centered, cup_centered, nut_z0, on_bed, pin, socket_tip, socket_top


@pytest.fixture(scope="module")
def cup():
    return cup_centered(P)


@pytest.fixture(scope="module")
def cap():
    return cap_centered(P)


def across(part, z, y=0.0, w=None):
    """A thin probe along X through the axis at height z: the solid pieces' X extents, left to right."""
    w = w or 2 * P.barrel_d
    probe = Pos(-w / 2, y - 0.05, z - 0.05) * Box(w, 0.1, 0.1, align=(Align.MIN,) * 3)
    return sorted((b.min.X, b.max.X) for b in (s.bounding_box() for s in (part & probe).solids()))


def down_axis(part, x=0.0, y=0.0):
    """A thin probe up the line (x, y): the solid pieces' Z extents, bottom to top."""
    probe = Pos(x - 0.05, y - 0.05, -1) * Box(0.1, 0.1, 2 * P.length, align=(Align.MIN,) * 3)
    return sorted((b.min.Z, b.max.Z) for b in (s.bounding_box() for s in (part & probe).solids()))


@pytest.mark.parametrize("name", ["cup", "cap", "pin"])
def test_prints_flat_watertight_on_layers(name, cup, cap):
    part = {"cup": cup, "cap": cap, "pin": pin(P)}[name]
    assert printable_problems(on_bed(part, P), P.printer) == []
    assert open_edges(part) == 0
    assert off_layer_z(part, P.printer) == []


@pytest.mark.parametrize("name", ["cup", "cap"])
def test_nothing_faces_down_above_the_bed_but_the_socket_tip(name, cup, cap):
    """The socket's 45-degree roof ends in a flat one line across: a bridge too small to matter."""
    assert downward_faces({"cup": cup, "cap": cap}[name]) == [
        (pytest.approx(socket_top(P), abs=1e-3), pytest.approx(math.pi * socket_tip(P) ** 2, rel=0.01))]


def test_barrel_sits_on_the_wheel_with_the_pins_lifted_in_their_slots():
    assert P.barrel_d / 2 == pytest.approx(P.wheel_drop + P.pin_d / 2 + P.lift)


def test_cup_is_round_at_the_wheel_with_a_thick_wall(cup):
    for z in (P.end_t + 1, P.wheel_reach, P.shoulder_z / 2):
        (a0, a1), *_, (b0, b1) = across(cup, z, y=P.boss_d)  # beside the socket boss
        assert b1 - a0 == pytest.approx(2 * (P.barrel_d ** 2 / 4 - P.boss_d ** 2) ** 0.5, abs=0.05)
    (a0, a1), (b0, b1) = across(cup, P.shoulder_z / 2)
    assert b1 - a0 == pytest.approx(P.barrel_d, abs=0.02)
    assert a1 - a0 == pytest.approx(P.wall, abs=0.02)


def test_cap_is_flush_with_the_cup(cap):
    (a0, _), *_, (_, b1) = across(cap, P.end_t / 2)
    assert b1 - a0 == pytest.approx(P.barrel_d, abs=0.02)


def test_ends_are_closed_and_sockets_blind(cup, cap):
    """Up the axis: the socket is open from outside, then solid floor and boss; nothing leaks through."""
    for part in (cup, cap):
        (z0, z1), *rest = down_axis(part)
        assert z0 == pytest.approx(socket_top(P), abs=1e-3)  # the socket's roof
        assert z1 - z0 >= P.socket_roof - 0.05
    (z0, z1), = down_axis(cup, x=P.boss_d)  # beside the boss: the closed end
    assert (z0, z1) == (pytest.approx(0), pytest.approx(P.end_t))


def test_thread_has_play_and_engages_enough_turns():
    assert thread_gap(P.thread_depth, P.pitch, P.thread_crest, P.thread_clear, P.thread_flank) > 0.2
    bolt = (bolt_z0(P), P.neck_top)
    nut = (P.length - P.cap_len, P.length - nut_z0(P))
    assert min(bolt[1], nut[1]) - max(bolt[0], nut[0]) >= P.min_turns * P.pitch


def test_pins_reach_the_pivot_tips():
    parts = dict(placed_parts(P))
    lo = parts["pin_right"].bounding_box().min.Z
    hi = parts["pin_left"].bounding_box().max.Z
    assert hi - lo == pytest.approx(P.tip_to_tip, abs=0.02)


def test_pin_is_round_less_a_flat():
    bb = pin(P).bounding_box()
    assert bb.max.X - bb.min.X == pytest.approx(P.pin_len, abs=0.01)
    assert bb.max.Y - bb.min.Y == pytest.approx(P.pin_d, abs=0.01)
    assert bb.max.Z - bb.min.Z == pytest.approx(P.pin_d - P.pin_flat, abs=0.01)


def test_nothing_clashes_in_the_cradle():
    assert find_clashes(placed_parts(P) + cradle(P)) == []


def test_a_barrel_too_long_for_the_cradle_clashes():
    long = Params(length=P.length + 2)
    assert find_clashes(placed_parts(long) + cradle(P))
