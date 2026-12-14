"""Check a 3MF the way the slicer reads it: drive Bambu Studio's command line.

Unit tests can't tell you what Bambu Studio will do with a file. These can:

- `roundtrip(src)`: Bambu loads the file and saves it back. Compare with `bambu3mf.read_filaments` and
  `bambu3mf.same_objects`: a filament or a mesh it didn't understand comes back different.
- `slice_report(src)`: Bambu slices plate 1 and reports grams per filament and which filaments print on which
  layers, e.g. a two-color ladder: brown layers 0-11, gray 12-18, one change.

Set CADKIT_SLICER_PATH (or BAMBU_STUDIO) to the executable if it isn't in the default place. The CLI writes result.json into its working
directory, so it runs in a temp dir.
"""
import os
import platform
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

DEFAULT = {"Darwin": "/Applications/BambuStudio.app/Contents/MacOS/BambuStudio",
           "Windows": r"C:\Program Files\Bambu Studio\bambu-studio.exe"}


def find() -> Path | None:
    from cadkit.settings import settings
    s = settings()
    p = (s.slicer_path if s.slicer == "bambu" else None) or os.environ.get("BAMBU_STUDIO") \
        or DEFAULT.get(platform.system())
    return Path(p) if p and Path(p).exists() else None


def _run(args: list[str], timeout: int = 600) -> str:
    exe = find()
    if exe is None:
        raise FileNotFoundError("Bambu Studio not found; set CADKIT_SLICER_PATH (or BAMBU_STUDIO) to its executable")
    with tempfile.TemporaryDirectory() as cwd:
        r = subprocess.run([str(exe), *args], cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError(f"Bambu Studio exited {r.returncode}: {' '.join(args)}\n{r.stdout[-2000:]}")
    return r.stdout + r.stderr


def parse_slice_warnings(log: str) -> list[str]:
    """Bambu's slicing warnings (a part that needs support, floating regions, ...) from its log at --debug 2: it
    writes them nowhere else."""
    return [m.group(1).strip() for m in re.finditer(r"found \w+ slicing warnings: (.*)", log)]


def roundtrip(src: Path, dst: Path | None = None) -> Path:
    """Load src in Bambu Studio and save it back as dst (default: next to src, '.roundtrip.3mf')."""
    src = Path(src).resolve()
    dst = Path(dst or src.with_suffix(".roundtrip.3mf")).resolve()
    _run(["--export-3mf", str(dst), str(src)])
    return dst


def slice_report(src: Path, dst: Path | None = None) -> dict:
    """Slice plate 1. Returns {"grams": {filament: g}, "layers": [(filaments, first layer, last layer)],
    "warnings": [the slicer's warnings, e.g. a part it thinks needs support]}, filaments numbered from 1 as in the
    slicer's list."""
    src = Path(src).resolve()
    dst = Path(dst or src.with_suffix(".sliced.3mf")).resolve()
    log = _run(["--debug", "2", "--slice", "1", "--export-3mf", str(dst), str(src)])
    return parse_slice_info(zipfile.ZipFile(dst).read("Metadata/slice_info.config")) | {
        "warnings": parse_slice_warnings(log)}


def plate_gcode(sliced: Path, plate: int = 1) -> str:
    """The G-code of one plate of a sliced project (what slice_report / slice_all saved): for cadkit.gcode."""
    return zipfile.ZipFile(sliced).read(f"Metadata/plate_{plate}.gcode").decode()


def slice_all(src: Path, dst: Path | None = None) -> list[dict]:
    """Slice every plate and save the project with each plate's G-code and thumbnails (what MakerWorld shows).
    Returns one slice_report-style dict per plate, in plate order."""
    src = Path(src).resolve()
    dst = Path(dst or src.with_suffix(".sliced.3mf")).resolve()
    _run(["--slice", "0", "--export-3mf", str(dst), str(src)])
    return parse_slice_info_plates(zipfile.ZipFile(dst).read("Metadata/slice_info.config"))


def parse_slice_info_plates(xml: bytes | str) -> list[dict]:
    """Metadata/slice_info.config -> [{"grams", "layers"}] per plate, in plate order."""
    info = ET.fromstring(xml)
    out = []
    for pl in info.iter("plate"):
        idx = next((int(m.get("value")) for m in pl.findall("metadata") if m.get("key") == "index"), len(out) + 1)
        out.append((idx, parse_slice_info(ET.tostring(pl))))
    return [rep for _, rep in sorted(out, key=lambda t: t[0])]


def parse_slice_info(xml: bytes | str) -> dict:
    """Metadata/slice_info.config -> {"grams", "layers"}. A filament set that prints in several bands lists
    them all in one element, comma separated: layer_ranges="0 2,14 15"."""
    info = ET.fromstring(xml)
    grams = {int(f.get("id")): float(f.get("used_g")) for f in info.iter("filament")}
    layers = []
    for el in info.iter("layer_filament_list"):
        fils = tuple(int(i) + 1 for i in el.get("filament_list").split())  # file is 0-based
        for rng in el.get("layer_ranges").split(","):
            lo, hi = (int(v) for v in rng.split())
            layers.append((fils, lo, hi))
    return {"grams": grams, "layers": sorted(layers, key=lambda r: r[1])}
