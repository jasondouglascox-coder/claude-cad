"""cadkit.shapes.spoked_windows: lightening holes in a wheel, an annulus less its spokes."""
from math import pi

import pytest
from build123d import Circle, Pos, extrude

from cadkit.shapes import spoked_windows

R_IN, R_OUT, N, WEB = 6.0, 20.0, 3, 3.0


def test_area_is_the_ring_less_the_spokes():
    w = spoked_windows(R_IN, R_OUT, N, WEB)
    ring = pi * (R_OUT ** 2 - R_IN ** 2)
    assert w.area == pytest.approx(ring - N * WEB * (R_OUT - R_IN), rel=0.02)
    assert len(w.faces()) == N


def test_a_wheel_cut_by_them_stays_one_piece():
    wheel = extrude(Circle(R_OUT + 4) - Circle(2) - spoked_windows(R_IN, R_OUT, N, WEB), 2)
    assert len(wheel.solids()) == 1


def test_spokes_where_asked():
    w = spoked_windows(R_IN, R_OUT, N, WEB, start_deg=0)
    mid = (R_IN + R_OUT) / 2
    assert w.intersect(Pos(mid, 0) * Circle(0.5)) is None or w.intersect(Pos(mid, 0) * Circle(0.5)).area < 1e-6


def test_bad_sizes_refused():
    with pytest.raises(ValueError):
        spoked_windows(10, 9, 3, 2)
