import json
import zipfile

import pytest

from cadkit import bambu, gcode, slicers
from cadkit.settings import settings
from rock_tumbler import build
from rock_tumbler.params import P

PLA_DENSITY = 1.24  # g/cm^3
NAMES = {"cup", "cap"} | {f"pin_{k + 1}" for k in range(2 + P.spare_pins)}


def test_build_writes_one_plate_steps_and_renders(tmp_path):
    assert build.main(["--out", str(tmp_path)]) == 0
    for f in ("render/iso.png", "render/section.png", "render/plate.png", "step/cup.step", "step/cap.step",
              "step/pin.step", "plates.csv"):
        assert (tmp_path / f).exists(), f
    s = slicers.active()
    got = {n: parts for n, _, parts in s.read_filaments(tmp_path / "plates" / f"tumbler_1{s.project_suffix}")}
    assert set(got) == NAMES
    assert all(set(parts.values()) == {settings().filament(P.filament)} for parts in got.values())


@pytest.mark.skipif(slicers.active().project_suffix != ".3mf", reason="Bambu project files only")
def test_every_object_prints_solid(tmp_path):
    build.main(["--out", str(tmp_path)])
    model = zipfile.ZipFile(tmp_path / "plates" / "tumbler_1.3mf").read("Metadata/model_settings.config").decode()
    for k, v in build.SLICER.items():
        if k not in build.CUP:
            assert model.count(f'key="{k}" value="{v}"') >= len(NAMES), k
    assert model.count('key="brim_type" value="outer_only"') == 1  # the cup's alone
    conf = json.loads(zipfile.ZipFile(tmp_path / "plates" / "tumbler_1.3mf").read("Metadata/project_settings.config"))
    assert conf["filament_colour"][P.filament - 1].upper() == P.filaments[P.filament - 1][1]  # green


@pytest.mark.slow
@pytest.mark.skipif(not slicers.active().available(), reason="no slicer installed (settings: slicer)")
def test_slicer_prints_it_all_solid_in_one_color(tmp_path):
    build.main(["--out", str(tmp_path)])
    s = slicers.active()
    report = s.slice_report(tmp_path / "plates" / f"tumbler_1{s.project_suffix}", tmp_path / "s.3mf")
    assert [r[0] for r in report["layers"]] == [(P.filament,)]
    print(f"slicer: {sum(report['grams'].values()):.1f} g")
    solid = sum(part.volume for _, part in build.plate_items()) / 1000 * PLA_DENSITY
    assert sum(report["grams"].values()) >= 0.95 * solid  # solid all through: water can't wick through
    brim = [m for m in gcode.extrusions(bambu.plate_gcode(tmp_path / "s.3mf")) if m[5] == "Brim"]
    cup = next(s for n, s in build.plates()[0].items if n == "cup").bounding_box()
    assert brim and all(cup.min.X - P.brim - 1 < (m[0] + m[2]) / 2 < cup.max.X + P.brim + 1 and
                        cup.min.Y - P.brim - 1 < (m[1] + m[3]) / 2 < cup.max.Y + P.brim + 1 for m in brim)
