"""Test first: the tree tab prints flat, one solid, chamfered, with two earring holes, all from params."""
import pytest
from build123d import Align, Box, Pos

from cadkit import slicers
from cadkit.checks import downward_faces, off_layer_z, open_edges, printable_problems
from cadkit.settings import settings
from earring_tree import build
from earring_tree.params import P, Params
from earring_tree.parts import holes, tree


@pytest.fixture(scope="module")
def part():
    return tree(P)


def slab(part, z0, z1):
    return part & (Pos(-500, -500, z0) * Box(1000, 1000, z1 - z0, align=(Align.MIN,) * 3))


def test_prints_flat_one_solid_watertight_on_layers(part):
    assert printable_problems(part, P.printer) == []
    assert open_edges(part) == 0
    assert off_layer_z(part, P.printer) == []
    assert downward_faces(part) == []


def test_size_and_thickness(part):
    bb = part.bounding_box()
    assert bb.size.X == pytest.approx(P.width, abs=0.05)
    assert bb.size.Y == pytest.approx(P.height, abs=0.05)
    assert bb.min.Z == pytest.approx(0, abs=1e-6)
    assert bb.max.Z == pytest.approx(P.t, abs=1e-6)


def test_chamfer_takes_45_degrees_off_the_top(part):
    """The top layer is chamfer smaller all round than the straight wall below it (the tips are round, tip_r >=
    chamfer, so the widest point moves in by exactly chamfer)."""
    wall = slab(part, 0.1, P.t - P.chamfer - 0.1).bounding_box()
    top = slab(part, P.t - 0.01, P.t).bounding_box()
    assert wall.size.X == pytest.approx(P.width, abs=0.05)
    assert top.size.X == pytest.approx(P.width - 2 * P.chamfer, abs=0.05)
    assert top.min.Y == pytest.approx(P.chamfer, abs=0.05)  # the trunk's flat bottom edge too


@pytest.mark.parametrize("k", range(2))
def test_holes_go_through_at_hole_d_and_open_out_at_the_top(part, k):
    x, y = holes(P)[k]

    def gap(z):
        probe = Pos(x - 4, y - 0.05, z) * Box(8, 0.1, 0.02, align=(Align.MIN,) * 3)
        pieces = sorted((s.bounding_box() for s in (part & probe).solids()), key=lambda b: b.min.X)
        assert len(pieces) == 2, z
        return pieces[1].min.X - pieces[0].max.X

    assert gap(0.05) == pytest.approx(P.hole_d, abs=0.03)
    assert gap(P.t - P.chamfer - 0.1) == pytest.approx(P.hole_d, abs=0.03)
    assert gap(P.t - 0.03) == pytest.approx(P.hole_d + 2 * (P.chamfer - 0.03), abs=0.05)


def test_holes_are_hole_dx_apart_either_side_of_center():
    (x0, y0), (x1, y1) = holes(P)
    assert x1 - x0 == pytest.approx(2 * P.hole_dx)
    assert (x0 + x1) / 2 == pytest.approx(P.width / 2)
    assert y0 == y1 == P.hole_y


def test_holes_keep_a_wall_to_the_edge(part):
    """At least 3 lines of plastic (above the chamfer) between each hole and the outline."""
    from earring_tree.parts import outline
    from shapely.geometry import Point
    g = outline(P)
    for x, y in holes(P):
        assert g.exterior.distance(Point(x, y)) - P.hole_d / 2 >= 3 * P.printer.nozzle + P.chamfer


def test_pinched_tips_refused():
    with pytest.raises(ValueError, match="tip_r"):
        Params(tip_r=0.4)


def test_build_writes_a_red_plate(tmp_path):
    assert build.main(["--out", str(tmp_path)]) == 0
    assert (tmp_path / "step" / "earring_tree.step").exists()
    assert (tmp_path / "render" / "front.png").exists()
    s = slicers.active()
    got = {n: f for n, f, _ in s.read_filaments(tmp_path / "plates" / f"earring_tree_1{s.project_suffix}")}
    assert got == {"earring_tree": settings().filament(P.filament_red)}


@pytest.mark.skipif(not slicers.active().available(), reason="no slicer installed (settings: slicer)")
def test_slicer_slices_it_in_one_filament(tmp_path):
    build.main(["--out", str(tmp_path)])
    s = slicers.active()
    plate = tmp_path / "plates" / f"earring_tree_1{s.project_suffix}"
    assert s.same_objects(s.roundtrip(plate), plate)
    report = s.slice_report(plate, tmp_path / "s.3mf")
    assert [r[0] for r in report["layers"]] == [(settings().filament(P.filament_red),)]
