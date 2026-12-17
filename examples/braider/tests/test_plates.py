"""What to print: every part once, three feet and three posts, packed on plates in one filament, through the slicer."""
from collections import Counter

import pytest

from braider import build, plates
from braider.params import P
from cadkit import slicers
from cadkit.settings import settings


def test_plates_hold_every_part():
    got = Counter(name for plate in plates.plates(P) for name, _ in plate.items)
    want = {"track_plate": 1, "bridge": 1, "knob": 1, "gear_a": 1, "gear_b": 1, "horn_a": 1, "horn_b": 1,
            "foot": P.carriers, "post": P.carriers}
    assert dict(got) == want


def test_one_plate_is_enough():
    assert len(plates.plates(P)) == 1


def test_build_writes_the_plate_in_one_filament(tmp_path):
    assert build.main(["--out", str(tmp_path), "--no-render"]) == 0
    s = slicers.active()
    got = {f for _, f, _ in s.read_filaments(tmp_path / "plates" / f"braider_1{s.project_suffix}")}
    assert got == {settings().filament(P.filament)}


@pytest.mark.skipif(not slicers.active().available(), reason="no slicer installed (settings: slicer)")
def test_slicer_slices_it(tmp_path):
    build.main(["--out", str(tmp_path), "--no-render"])
    s = slicers.active()
    plate = tmp_path / "plates" / f"braider_1{s.project_suffix}"
    assert s.same_objects(s.roundtrip(plate), plate)
    report = s.slice_report(plate, tmp_path / "s.3mf")
    assert [r[0] for r in report["layers"]] == [(settings().filament(P.filament),)]
