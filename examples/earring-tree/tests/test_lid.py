"""Test first: the lid slides down over the tab with room for studs, red with green bauble domes on top (one swap),
printed right side up: its roof is the one bridge, hidden inside."""
import pytest
from build123d import Align, Box, Pos

from cadkit import slicers
from cadkit.checks import downward_faces, off_layer_z, open_edges, printable_problems, unsupported
from cadkit.settings import settings
from earring_tree import build
from earring_tree.params import P
from earring_tree.parts import lid, lid_inner, lid_offset, tree


@pytest.fixture(scope="module")
def parts():
    return lid(P), tree(P)


def body(c):
    return next(b for b in c.children if b.label == "tree_lid")


def baubles(c):
    return next(b for b in c.children if b.label == "baubles")


def test_lid_prints_right_side_up_one_solid_on_layers(parts):
    c, _ = parts
    assert printable_problems(body(c), P.printer) == []
    for b in c.children:
        assert open_edges(b) == 0
        assert off_layer_z(b, P.printer) == []


def test_only_bridge_is_the_roof_inside(parts):
    """One face looks down: the roof's underside, at the inside height, spanning no more than max_bridge."""
    c, _ = parts
    down = downward_faces(body(c))
    assert len(down) == 1
    assert down[0][0] == pytest.approx(P.lid_inner_h, abs=1e-3)
    assert down[0][1] == pytest.approx(lid_inner(P).area, rel=1e-3)
    import shapely
    span = 2 * shapely.maximum_inscribed_circle(lid_inner(P)).length
    assert span <= P.max_bridge


def test_baubles_sit_on_the_roof_one_swap(parts):
    c, _ = parts
    b, lid_body = baubles(c), body(c)
    assert len(b.solids()) == len(P.baubles)
    assert unsupported(b, lid_body) == pytest.approx(0, abs=1e-6)
    assert b.bounding_box().min.Z == pytest.approx(P.lid_h, abs=1e-6)
    assert b.bounding_box().max.Z == pytest.approx(P.lid_h + P.bauble_h, abs=1e-3)
    assert P.bauble_h < P.bauble_r


def test_lid_goes_over_the_tab_with_room_for_studs(parts):
    """Put the lid over the tab: no clash, fit all round, and stud_room clear above the tab's top."""
    c, tab = parts
    on = Pos(-lid_offset(P), -lid_offset(P), 0) * body(c)
    assert (on & tab).volume == pytest.approx(0, abs=1e-6)
    assert P.lid_inner_h - P.t == pytest.approx(P.stud_room, abs=P.printer.layer)
    # across the bottom tier at the straight wall: gap of fit each side
    y = P.hole_y
    probe = Pos(-20, y - 0.05, 0.5) * Box(P.width + 40, 0.1, 0.1, align=(Align.MIN,) * 3)
    lid_pieces = sorted((s.bounding_box() for s in (on & probe).solids()), key=lambda b: b.min.X)
    tab_piece = (tab & probe).solids()
    tab_bb = sorted((s.bounding_box() for s in tab_piece), key=lambda b: b.min.X)
    assert tab_bb[0].min.X - lid_pieces[0].max.X == pytest.approx(P.fit, abs=0.05)
    assert lid_pieces[-1].min.X - tab_bb[-1].max.X == pytest.approx(P.fit, abs=0.05)


def test_lid_wall_and_roof(parts):
    c, _ = parts
    bb = body(c).bounding_box()
    assert bb.max.Z == pytest.approx(P.lid_h, abs=1e-6)
    assert bb.size.X == pytest.approx(P.width + 2 * (P.fit + P.lid_wall), abs=0.1)
    assert P.lid_h - P.lid_inner_h >= 5 * P.printer.layer  # a roof that closes over the bridge


def test_build_writes_a_two_color_lid_plate(tmp_path):
    assert build.main(["--out", str(tmp_path)]) == 0
    assert (tmp_path / "render" / "lid.png").exists()
    s = slicers.active()
    got = {n: parts for n, _, parts in s.read_filaments(tmp_path / "plates" / f"tree_lid_1{s.project_suffix}")}
    f = settings().filament
    assert got["tree_lid"] == {"tree_lid": f(P.filament_red), "baubles": f(P.filament_green)}


@pytest.mark.skipif(not slicers.active().available(), reason="no slicer installed (settings: slicer)")
def test_slicer_slices_the_lid_with_one_color_change(tmp_path):
    build.main(["--out", str(tmp_path)])
    s = slicers.active()
    plate = tmp_path / "plates" / f"tree_lid_1{s.project_suffix}"
    assert s.same_objects(s.roundtrip(plate), plate)
    report = s.slice_report(plate, tmp_path / "s.3mf")
    f = settings().filament
    bands = [(f(P.filament_red),), (f(P.filament_green),)] if settings().colors > 1 else [(1,)]
    assert [r[0] for r in report["layers"]] == bands
