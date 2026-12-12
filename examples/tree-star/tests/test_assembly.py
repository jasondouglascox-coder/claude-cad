"""The whole star assembled: 26 connectors, 6 couplers, 36 pieces of pipe and the spindle, placed from their print
orientation. Nothing shares volume; every piece sits in a socket at both ends; pipes keep the web apart where they
meet; every tie and screw hole can be drilled in the built star; a socket tighter than its pipe must clash (so the
test can fail)."""
import pytest

from cadkit.clash import boxes_overlap, find_clashes
from tree_star import assembly, layout, parts
from tree_star.params import P, Params


@pytest.fixture(scope="module")
def placed():
    return assembly.placed(P)


def test_counts(placed):
    names = [n for n, _ in placed]
    assert sum(n.startswith("pipe") for n in names) == 12 * P.stars
    assert sum(n.startswith(("tip", "valley", "top", "center")) for n in names) == 8 * P.stars + 2
    assert sum(n.startswith("coupler") for n in names) == 2 * P.stars
    assert names.count("spindle") == 1


def test_nothing_shares_volume(placed):
    assert find_clashes(placed) == []


def test_a_socket_tighter_than_its_pipe_clashes():
    tight = Params(pvc_fit=-1.0)
    near = [(n, s) for n, s in assembly.placed(tight) if n in ("tip_0_T1", "pipe_0_V0_T1")]
    assert len(near) == 2 and find_clashes(near)


def test_each_pipe_is_held_by_the_connectors_at_both_ends(placed):
    shapes = dict(placed)
    for q in layout.segments(P):
        pipe = shapes[q.name]
        for end in q.ends:
            assert pipe.distance_to(shapes[end]) < P.pvc_fit / 2 + 0.05


def test_pipes_meeting_at_a_connector_keep_the_web_apart(placed):
    shapes = dict(placed)
    for c in layout.connectors(P):
        mine = [shapes[q.name] for q in layout.segments(P) if c.name in q.ends]
        assert len(mine) == len(c.dirs)
        for i in range(len(mine)):
            for j in range(i + 1, len(mine)):
                assert mine[i].distance_to(mine[j]) >= P.web + P.pvc_fit - 0.1


def test_spindle_clears_every_pipe(placed):
    shapes = dict(placed)
    for q in layout.segments(P):
        assert shapes[q.name].distance_to(shapes["spindle"]) >= P.web - 0.1


def test_every_hole_can_be_drilled_in_the_built_star(placed):
    """A 1/4" bit (and the drill's nose) along each tie or screw hole, from just outside the pipe outward, meets
    nothing but its own connector."""
    others = [(n, s) for n, s in placed]
    for c in layout.connectors(P) + layout.couplers(P):
        loc = assembly.place(P, c)
        for h, t, through in parts.holes(P, c.kind):
            for sign in ((1, -1) if through else (1,)):
                bit = loc * assembly.bit_path(P, h, tuple(sign * x for x in t))
                for n, s in others:
                    if n != c.name and boxes_overlap(bit.bounding_box(), s.bounding_box()):
                        assert (bit & s).volume < 1e-3, (c.name, n)
                past_wall = 1.3 * (layout.bore_r(P) + P.wall) + 2.5  # out past its own wall and keel
                own = dict(others)[c.name]
                assert (loc * assembly.bit_path(P, h, tuple(sign * x for x in t), start=past_wall) & own).volume < 1e-3
