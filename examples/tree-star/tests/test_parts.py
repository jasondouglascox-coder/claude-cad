"""Each connector prints in gray PETG with no supports: flat on the bed, one watertight solid, no underside steeper
than 45 degrees (tilted sockets get teardrop bores and keels), tops on layers. Sockets are as deep as asked, and a
tie hole crosses every socket. Expectations come from params and layout.

Print orientation: tips and valleys stand on their point, sockets opening up, the star's plane = XZ,
tie holes along Y. Hubs print upside down from how they hang: sockets and the spindle bore open up."""
import math

import pytest
from build123d import Align, Box, Cylinder, Plane, Pos, Vector

from cadkit.checks import open_edges, off_layer_z, overhangs, printable_problems
from tree_star import layout, parts
from tree_star.params import P

KINDS = ("tip", "valley", "top", "center", "coupler")
JOINTS = KINDS[:4]


@pytest.fixture(scope="module", params=KINDS)
def made(request):
    return request.param, parts.make(P, request.param)


def rod(origin, axis, length, r):
    """A probe cylinder from origin along axis."""
    return Plane(origin=Vector(*origin), z_dir=Vector(*axis)) * Cylinder(r, length, align=(Align.CENTER,) * 2 + (Align.MIN,))


def test_prints_flat_one_solid_watertight_on_layers(made):
    kind, part = made
    assert printable_problems(parts.on_bed(part), P.printer) == []
    assert open_edges(part) == 0
    assert off_layer_z(part, P.printer) == []


def test_no_underside_steeper_than_45(made):
    kind, part = made
    assert overhangs(part, 45) == []


def test_sockets_take_a_pipe_to_their_full_depth(made):
    kind, part = made
    if kind == "coupler":
        pipe = rod((0, 0, -1), (0, 0, 1), 500, P.pvc_od / 2)
        assert (part & pipe).volume == pytest.approx(0, abs=1e-3)  # no stop inside: it slides along the pipe
        assert part.bounding_box().size.Z == pytest.approx(layout.coupler_length(P))
        return
    v, dirs = parts.print_sockets(P, kind)
    d = layout.socket_d(P, kind)
    for a in dirs:
        bottom = Vector(*v) + Vector(*a) * d
        pipe = rod(bottom + Vector(*a) * 0.05, a, P.socket_depth + 20, P.pvc_od / 2)
        assert (part & pipe).volume == pytest.approx(0, abs=1e-3)
        past = rod(bottom - Vector(*a) * 0.5, a, 0.4, P.pvc_od / 2 - 1)
        assert (part & past).volume > 0  # the socket has a floor: the pipe stops at d


def test_bores_keep_the_web_apart(made):
    """The cut bores themselves (teardrops and all), not just round pipes, stay a web apart, and off the spindle."""
    kind, part = made
    bores = parts.bores(P, kind)
    for i in range(len(bores)):
        for j in range(i + 1, len(bores)):
            assert bores[i].distance_to(bores[j]) >= P.web - 0.05
    if kind in ("top", "center"):
        spindle = Cylinder(layout.rail_bore_r(P), 1000, align=(Align.CENTER,) * 3)
        for b in bores:
            assert b.distance_to(spindle) >= P.web - 0.05


def test_socket_wall_is_whole_round_a_teardrop_bore(made):
    """Where a bore peaks up, the outside peaks with it: the full wall over the peak."""
    kind, part = made
    if kind == "coupler":
        return
    v, dirs = parts.print_sockets(P, kind)
    d = layout.socket_d(P, kind)
    for a in dirs:
        a = Vector(*a)
        up = (Vector(0, 0, 1) - a * a.Z).normalized()
        q = Vector(*v) + a * (d + P.socket_depth * 0.8) + up * (layout.peak_r(P, kind) + P.wall - 0.3)
        assert part.is_inside(q)


def test_holes_pin_every_socket(made):
    """Tips, valleys and couplers: a tie hole through both walls of each socket (a 1/4" bit through the pipe, a
    cable tie through both). Hubs: neighbors crowd the sides, so a screw hole through the outer wall only."""
    kind, part = made
    holes = parts.holes(P, kind)
    span = 2 * (layout.bore_r(P) + P.wall) + 4
    assert len(holes) == (2 * P.stars if kind in ("top", "center") else 2)
    for c, t, through in holes:
        c, t = Vector(*c), Vector(*t)
        if through:
            assert (part & rod(c - t * span / 2, t, span, P.tie_d / 2 - 0.3)).volume == pytest.approx(0, abs=1e-3)
        else:
            assert (part & rod(c, t, span, P.screw_d / 2 - 0.3)).volume == pytest.approx(0, abs=1e-3)
            assert (part & rod(c - t * span, t, span, 0.5)).volume > 0  # the wall behind stays whole


def test_hubs_take_the_spindle(made):
    kind, part = made
    if kind not in ("top", "center"):
        pytest.skip("only the hubs carry the spindle")
    lo, hi = parts.spindle_span(P, kind)
    spindle = Pos(0, 0, lo + 0.05) * Cylinder(P.rail_od / 2, hi - lo - 0.1, align=(Align.CENTER,) * 2 + (Align.MIN,))
    assert (part & spindle).volume == pytest.approx(0, abs=1e-3)
    if kind == "top":  # blind: the spindle's end sits on the floor
        assert lo == pytest.approx(P.top_floor)
    else:  # through, with a bolt hole across between two sockets
        assert lo == pytest.approx(0) and hi == pytest.approx(part.bounding_box().max.Z)
        z, t = parts.bolt_hole(P)
        bolt = rod(Vector(0, 0, z) - Vector(*t) * 50, t, 100, P.bolt_d / 2 - 0.3)
        assert (part & bolt).volume == pytest.approx(0, abs=1e-3)


def test_fits_the_bed(made):
    kind, part = made
    bb = part.bounding_box()
    assert bb.size.X <= P.printer.usable_x and bb.size.Y <= P.printer.usable_y and bb.size.Z <= 250


@pytest.mark.parametrize("which", ["pvc", "rail"])
def test_fit_rings_step_through_the_clearances(which):
    od, fits = (P.pvc_od, P.pvc_fits) if which == "pvc" else (P.rail_od, P.rail_fits)
    for k, fit in enumerate(fits):
        ring = parts.fit_ring(P, od, fit, k)
        assert printable_problems(parts.on_bed(ring), P.printer) == []
        assert off_layer_z(ring, P.printer) == []
        bore = Cylinder((od + fit) / 2 - 0.02, 100, align=(Align.CENTER,) * 3)
        assert (ring & bore).volume == pytest.approx(0, abs=1e-3)
        assert (ring & Cylinder((od + fit) / 2 + 0.05, 100, align=(Align.CENTER,) * 3)).volume > 0
        assert parts.notches(ring, P) == k + 1  # which ring is which, counted on its rim


def test_rail_gauge_reads_the_rail_by_depth():
    """No calipers: a sleeve whose bore narrows by gauge_taper mm per mm going down. A rod of diameter od stops
    at the depth parts.gauge_depth(od) under the rim, and parts.gauge_od reads it back."""
    g = parts.rail_gauge(P)
    assert printable_problems(parts.on_bed(g), P.printer) == []
    assert open_edges(g) == 0 and off_layer_z(g, P.printer) == [] and overhangs(g, 45) == []
    top = g.bounding_box().max.Z
    for od in (32.0, 33.4, 34.9):
        d = parts.gauge_depth(P, od)
        assert parts.gauge_od(P, d) == pytest.approx(od)
        assert (g & rod((0, 0, top - d + 0.3), (0, 0, 1), 50, od / 2)).volume == pytest.approx(0, abs=1e-3)
        assert (g & rod((0, 0, top - d - 0.6), (0, 0, 1), 0.3, od / 2)).volume > 0  # and stops there


def test_tips_and_valleys_stand_on_their_point():
    """No post under the point: the vertex is on the bed, the round end sliced flat there, so nothing of the
    connector sticks out past the star's point."""
    for kind in ("tip", "valley"):
        v, _ = parts.print_sockets(P, kind)
        assert v[2] == 0
        part = parts.make(P, kind)
        assert part.bounding_box().min.Z == pytest.approx(0, abs=1e-6)


def test_top_hub_rises_from_its_point():
    """The spindle sleeve starts where the spindle's bore does; under it the socket tubes come down to a rounded
    point on the bed, no cylinder."""
    part = parts.make(P, "top")
    slab = Pos(0, 0, 1) * Box(300, 300, 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    near_bed = (part & slab).bounding_box().size.X
    assert near_bed < 2 * (layout.rail_bore_r(P) + P.rail_wall) - 4


def test_hub_screw_holes_miss_the_keel():
    """A hole through the keel's ridge leaves the ridge past it starting in mid-air (Bambu: "floating regions").
    Under a teardropped socket, the screw goes in round the side, clear of the keel's flats."""
    for kind in ("top", "center"):
        v, dirs = parts.print_sockets(P, kind)
        psi = layout.teardrop_psi(P, layout.print_tilt(P, kind))
        for a, (c, t, through) in zip(dirs, parts.holes(P, kind)):
            a, t = Vector(*a), Vector(*t)
            down = -((Vector(0, 0, 1) - a * a.Z).normalized())
            assert abs(t.dot(a)) < 1e-9  # square to the socket
            if psi:
                half = math.asin(P.screw_d / 2 / (layout.bore_r(P) + P.wall))
                assert math.acos(t.dot(down)) >= psi + half + math.radians(5)
