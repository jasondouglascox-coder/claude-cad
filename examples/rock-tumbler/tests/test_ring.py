"""The tread ring: a sleeve over the cap's Ø85 tread, three lines thick, for a barrel that came out short of the
wheel (user). Three fits, notched 1, 2, 3 at the end away from the wheel; push on the tightest that goes."""
import pytest
from build123d import Box, Pos

from cadkit.checks import off_layer_z, open_edges, printable_problems
from cadkit.clash import find_clashes
from rock_tumbler.params import P
from rock_tumbler.parts import cap_centered, on_bed, ring
from test_parts import across


@pytest.mark.parametrize("k", range(len(P.ring_fits)))
def test_ring_prints_flat_watertight_on_layers(k):
    part = ring(P, k)
    assert printable_problems(on_bed(part, P), P.printer) == []
    assert open_edges(part) == 0
    assert off_layer_z(part, P.printer) == []


@pytest.mark.parametrize("k", range(len(P.ring_fits)))
def test_ring_is_three_lines_over_the_tread_and_as_long(k):
    part = ring(P, k)
    (a0, a1), (b0, b1) = across(part, P.tread_len / 2)
    assert b0 - a1 == pytest.approx(P.barrel_d + P.ring_fits[k], abs=0.02)  # the bore
    assert a1 - a0 == pytest.approx(P.ring_wall, abs=0.02) and P.ring_wall >= 3 * P.printer.nozzle
    assert part.bounding_box().max.Z == pytest.approx(P.tread_len)


@pytest.mark.parametrize("k", range(len(P.ring_fits)))
def test_ring_has_k_plus_1_notches_at_the_top(k):
    slab = Pos(0, 0, P.tread_len - P.ring_notch / 2) * Box(2 * P.barrel_d, 2 * P.barrel_d, 0.1)
    assert len((ring(P, k) & slab).solids()) == k + 1  # the notches split the top band into as many arcs


def test_rings_slide_over_the_cap():
    cap = cap_centered(P)
    for k in range(len(P.ring_fits)):
        assert find_clashes([("cap", cap), ("ring", ring(P, k))]) == []
        assert P.ring_fits[k] > 0
