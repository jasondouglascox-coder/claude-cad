"""The build writes everything the user prints and cuts: plates in gray PETG holding every connector once, the fit
coupon, STEP, the cut list; and the slicer reads every plate back the same and slices it in gray only."""
import csv

import pytest

from cadkit import slicers
from cadkit.settings import settings
from tree_star import build, layout
from tree_star.params import P


@pytest.fixture(scope="module")
def out(tmp_path_factory):
    d = tmp_path_factory.mktemp("out")
    assert build.main(["--out", str(d)]) == 0
    return d


def plate_rows(out):
    with (out / "plates.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_every_connector_is_on_a_plate_once(out):
    s = slicers.active()
    got: dict[str, int] = {}
    for plate in (out / "plates").glob(f"*{s.project_suffix}"):
        for name, filament, _ in s.read_filaments(plate):
            assert filament == settings().filament(P.filament_gray)
            kind = name.rsplit("_", 1)[0]
            got[kind] = got.get(kind, 0) + 1
    want = build.counts(P) | {"pvc_fit": len(P.pvc_fits), "rail_fit": len(P.rail_fits), "rail_gauge": 1}
    assert got == want


def test_step_and_renders(out):
    for k in build.KINDS + ("tree_star",):
        assert (out / "step" / f"{k}.step").exists()
    assert (out / "render" / "star.png").exists() and (out / "render" / "connectors.png").exists()


def test_cut_list_matches_the_layout(out):
    with (out / "cut_list.csv").open(encoding="utf-8") as f:
        rows = list(csv.reader(f))
    pvc = {float(r[2]): int(r[1]) for r in rows if r and r[0] == "3/4in PVC"}
    assert pvc == layout.cut_list(P)
    sticks = [r for r in rows[rows.index(["stick", "cuts (mm)"]) + 1:] if r]
    assert len(sticks) == len(layout.sticks(P))


@pytest.mark.slow
@pytest.mark.skipif(not slicers.active().available(), reason="no slicer installed (settings: slicer)")
def test_slicer_reads_and_slices_every_plate_in_gray(out, tmp_path):
    s = slicers.active()
    for plate in sorted((out / "plates").glob(f"*{s.project_suffix}")):
        back = s.roundtrip(plate)
        assert s.same_objects(back, plate), plate.name
        report = s.slice_report(plate, tmp_path / plate.name)
        used = [r[0] for r in report["layers"] if r[0]]  # a tilted rim can leave the last layer empty
        assert used == [(settings().filament(P.filament_gray),)], plate.name
        assert report["warnings"] == [], (plate.name, report["warnings"])  # e.g. "has floating regions"
        print(plate.name, report["grams"])
