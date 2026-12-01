"""Test first: the barrel's parts print with no supports, seal, hold the planned batch and fit the cradle; all
derived from params."""
import math

import pytest
from build123d import Align, Box, Pos

from cadkit.checks import downward_faces, off_layer_z, open_edges, printable_problems
from cadkit.clash import find_clashes
from cadkit.shapes import thread_gap
from rock_tumbler.assembly import cradle, placed_parts
from rock_tumbler.params import P, Params
from rock_tumbler.parts import (bolt_z0, boss_h, cap_centered, chamber, cup_centered, nut_z0, on_bed, pin,
                                socket_tip, socket_top, sunk)


@pytest.fixture(scope="module")
def cup():
    return cup_centered(P)


@pytest.fixture(scope="module")
def cap():
    return cap_centered(P)


def across(part, z, y=0.0):
    """A thin probe along X at (y, z): the solid pieces' X extents, left to right."""
    w = 2 * P.barrel_d
    probe = Pos(-w / 2, y - 0.05, z - 0.05) * Box(w, 0.1, 0.1, align=(Align.MIN,) * 3)
    return sorted((b.min.X, b.max.X) for b in (s.bounding_box() for s in (part & probe).solids()))


def up(part, x=0.0, y=0.0):
    """A thin probe up the line (x, y): the solid pieces' Z extents, bottom to top."""
    probe = Pos(x - 0.05, y - 0.05, -1) * Box(0.1, 0.1, 2 * P.length, align=(Align.MIN,) * 3)
    return sorted((b.min.Z, b.max.Z) for b in (s.bounding_box() for s in (part & probe).solids()))


@pytest.mark.parametrize("name", ["cup", "cap", "pin_short", "pin_long"])
def test_prints_flat_watertight_on_layers(name, cup, cap):
    part = {"cup": cup, "cap": cap, "pin_short": pin(P, min(P.pin_lens)), "pin_long": pin(P, max(P.pin_lens))}[name]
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
    assert P.tread_len > P.wheel_reach


def test_cap_has_the_tread_and_a_skirt_as_wide_as_the_cup(cap, cup):
    (t0, t1), (s0, _), *_, (_, s3), (u0, u1) = across(cap, P.thread_len / 2 + P.end_t)
    assert (t0, u1) == (pytest.approx(-P.radius, abs=0.02), pytest.approx(P.radius, abs=0.02))
    assert t1 - t0 == pytest.approx(P.tread_t, abs=0.02)
    assert (s0, s3) == (pytest.approx(-P.body_r, abs=0.02), pytest.approx(P.body_r, abs=0.02))
    assert cap.bounding_box().max.Z == pytest.approx(P.tread_len)
    (c0, c1), (d0, d1) = across(cup, (P.floor_z + P.shoulder_z) / 2)
    assert (c0, d1) == (pytest.approx(-P.body_r, abs=0.02), pytest.approx(P.body_r, abs=0.02))
    assert c1 - c0 == pytest.approx(P.wall, abs=0.02)


def test_chamber_holds_the_planned_batch():
    gap = math.pi * P.neck_in ** 2 * P.gasket_t  # between the neck's rim and the cap's face
    assert (chamber(P).volume + gap) / 1000 == pytest.approx(P.chamber_ml, abs=0.5)


def test_foot_is_hollow_and_wide(cup):
    """Across the middle, between the ribs (at 45 degrees): the wall, the pin socket's boss, the wall."""
    (a0, a1), (b0, b1), (c0, c1) = across(cup, P.foot_top / 2)
    assert (a0, c1) == (pytest.approx(-P.foot_d / 2, abs=0.02), pytest.approx(P.foot_d / 2, abs=0.02))
    assert a1 - a0 == pytest.approx(P.foot_wall, abs=0.02)
    assert (b0, b1) == (pytest.approx(-P.boss_d / 2, abs=0.02), pytest.approx(P.boss_d / 2, abs=0.02))


def test_ends_are_closed_and_sockets_blind(cup, cap):
    """Up the axis: the socket is open from outside, then solid; nothing leaks through."""
    (z0, z1), = up(cup)
    assert z0 == pytest.approx(socket_top(P), abs=1e-3) and z1 == pytest.approx(P.floor_z, abs=1e-3)
    (z0, z1), = up(cap)
    assert z0 == pytest.approx(socket_top(P), abs=1e-3) and z1 == pytest.approx(boss_h(P), abs=1e-3)
    (z0, z1), = up(cap, x=P.boss_d)
    assert (z0, z1) == (pytest.approx(0), pytest.approx(P.end_t))
    (z0, z1), = up(cup, x=P.boss_d)  # over the hollow foot: the ceiling up to the floor
    assert z1 == pytest.approx(P.floor_z, abs=1e-3) and z1 - z0 >= P.end_t


def test_thread_has_play_and_engages_enough_turns():
    """Where both ridges' center lines run, screwed home (the cup's frame): the turns that carry the load."""
    assert thread_gap(P.thread_depth, P.pitch, P.thread_crest, P.thread_clear, P.thread_flank) > 0.2
    bolt = (bolt_z0(P), P.neck_top - sunk(P))
    nut = (P.length - (P.cap_len - sunk(P)), P.length - nut_z0(P))
    assert min(bolt[1], nut[1]) - max(bolt[0], nut[0]) >= P.min_turns * P.pitch


def test_barrel_leaves_end_float_inside_the_cradle():
    assert P.length == pytest.approx(P.inside - 2 * P.end_float)


def test_pins_reach_the_pivot_tips_and_the_long_one_past():
    """The barrel came out short in the real cradle (user): the long pin makes up for it on its end."""
    parts = dict(placed_parts(P))
    lo = parts["pin_right"].bounding_box().min.Z
    hi = parts["pin_left"].bounding_box().max.Z
    assert -lo == pytest.approx(P.pin_lens[0] - P.socket_depth) and -lo >= P.reach
    assert hi - P.length == pytest.approx(P.pin_lens[1] - P.socket_depth) and hi - P.length >= P.reach
    assert hi - lo == pytest.approx(P.length + sum(P.pin_lens) - 2 * P.socket_depth, abs=0.02)


@pytest.mark.parametrize("length", P.pin_lens)
def test_pin_is_round_less_a_flat_and_thinner_than_the_socket(length):
    bb = pin(P, length).bounding_box()
    assert bb.max.X - bb.min.X == pytest.approx(length, abs=0.01)
    assert bb.max.Y - bb.min.Y == pytest.approx(P.pin_print_d, abs=0.01)
    assert bb.max.Z - bb.min.Z == pytest.approx(P.pin_print_d - P.pin_flat, abs=0.01)


def test_pins_slide_into_the_printed_sockets_with_room_for_glue(cup, cap):
    """The first pins (pin_d, 0.3 under the socket) were too tight in the printed ends (user): the pins now print
    pin_undersize thinner, the barrel's sockets and size unchanged, so only the pins reprint."""
    for part in (cup, cap):
        pieces = across(part, P.socket_depth / 2)
        b0, b1 = max(b for a, b in pieces if b < 0), min(a for a, b in pieces if a > 0)  # the hole round the axis
        assert b1 - b0 == pytest.approx(P.pin_d + P.socket_clear, abs=0.02)  # the printed barrel's socket
        assert (b1 - b0) - P.pin_print_d >= 0.6
    assert P.slot_w - P.pin_print_d > 1


def test_nothing_clashes_in_the_cradle():
    assert find_clashes(placed_parts(P) + cradle(P)) == []


@pytest.mark.parametrize("shove", [-P.end_float, P.end_float])
def test_barrel_shoved_to_either_end_still_clears_and_keeps_its_pins_in_the_slots(shove):
    parts = [(n, Pos(0, 0, shove) * s) for n, s in placed_parts(P)]
    assert find_clashes(parts + cradle(P)) == []
    d = dict(parts)
    lo, hi = -P.end_float - P.end_wall, -P.end_float + P.inside + P.end_wall  # the pivots' tips
    assert d["pin_right"].bounding_box().min.Z <= lo + P.end_float + 1e-6  # through the right end, within a float
    assert d["pin_left"].bounding_box().max.Z >= hi - P.end_float - 1e-6


def test_wheel_stays_under_the_tread_shoved_either_way():
    assert P.tread_len >= P.wheel_reach + P.end_float


def test_a_barrel_too_long_for_the_cradle_clashes():
    long = Params(end_float=-P.end_float)  # 2 mm longer than the inside
    assert find_clashes(placed_parts(long) + cradle(P))
