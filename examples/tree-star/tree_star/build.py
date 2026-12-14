"""uv run python -m tree_star.build [--out out]: Bambu Studio plates in gray PETG (fit coupon, tips, valleys, hubs,
couplers),
STEP per connector and of the whole star, the PVC cut list (out/cut_list.csv), and renders in out/render/ (copy
them to docs/images/ after a visible change)."""
import argparse
import csv
import sys
from pathlib import Path

from build123d import Color, Compound, Pos, export_step

from cadkit import bambu3mf
from cadkit.export import write_plates
from cadkit.plates import Plate, pack
from cadkit.render import render
from tree_star import assembly, layout, parts
from tree_star.params import P, Params

KINDS = ("tip", "valley", "top", "center", "coupler")
SLICER = {"wall_loops": "3", "sparse_infill_density": "15%", "brim_type": "outer_only", "brim_width": "10"}  # tall, small feet
RINGS = {"wall_loops": "4", "brim_type": "no_brim"}
GRAY, WHITE, STEEL = Color(0.55, 0.56, 0.58), Color(0.95, 0.95, 0.93), Color(0.35, 0.36, 0.38)


def counts(p: Params = P) -> dict[str, int]:
    kinds = [c.kind for c in layout.connectors(p) + layout.couplers(p)]
    return {k: kinds.count(k) for k in KINDS}


def rings(p: Params = P) -> list[tuple[str, object]]:
    out = [(f"pvc_fit_{k + 1}", parts.fit_ring(p, p.pvc_od, f, k)) for k, f in enumerate(p.pvc_fits)]
    return out + [(f"rail_fit_{k + 1}", parts.fit_ring(p, p.rail_od, f, k)) for k, f in enumerate(p.rail_fits)]


def plates(p: Params = P) -> list[Plate]:
    out = [Plate("fit_coupon", 1, bed, settings=RINGS) for bed in pack(rings(p), p.printer)]
    out.append(Plate("rail_gauge", 1, pack([("rail_gauge_1", parts.rail_gauge(p))], p.printer)[0], settings=RINGS))
    n = counts(p)
    for group, kinds in (("tips", ("tip",)), ("valleys", ("valley",)), ("hubs", ("top", "center")),
                         ("couplers", ("coupler",))):
        items = [(f"{k}_{i + 1}", parts.make(p, k)) for k in kinds for i in range(n[k])]
        beds = pack(items, p.printer)
        out += [Plate(group if len(beds) == 1 else f"{group}_{b + 1}", 1, bed, settings=SLICER)
                for b, bed in enumerate(beds)]
    return out


def write_cut_list(p: Params, path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["what", "count", "mm", "inches"])
        for mm, n in layout.cut_list(p).items():
            w.writerow(["3/4in PVC", n, mm, f"{mm / 25.4:.2f}"])
        s = layout.spindle_length(p)
        w.writerow(["1-3/8in top rail spindle (swaged end down)", 1, round(s), f"{s / 25.4:.1f}"])
        w.writerow([])
        w.writerow(["stick", "cuts (mm)"])
        for i, stick in enumerate(layout.sticks(p)):
            w.writerow([i + 1, " + ".join(f"{c:.1f}" for c in stick)])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tree_star.build")
    ap.add_argument("--out", default="out")
    out = Path(ap.parse_args(argv).out)
    (out / "step").mkdir(parents=True, exist_ok=True)
    made = {k: parts.make(P, k) for k in KINDS}
    for k, m in made.items():
        export_step(m, out / "step" / f"{k}.step")
    placed = assembly.placed(P)
    export_step(Compound(children=[s for _, s in placed], label="tree_star"), out / "step" / "tree_star.step")
    ams = bambu3mf.write_settings(out / "bambu_project_settings.config", list(P.filaments))
    write_plates(plates(P), out / "plates", out / "plates.csv", lambda name: P.filament_gray, settings=ams)
    write_cut_list(P, out / "cut_list.csv")
    star = [(s, WHITE if n.startswith("pipe") else STEEL if n == "spindle" else GRAY) for n, s in placed]
    render(star, out / "render" / "star.png", view=(1, -0.35, 0.25), px=900, crop=True)
    x, row = 0.0, []
    for k in KINDS:
        m = parts.on_bed(made[k])
        row.append((Pos(x, 0, 0) * m, GRAY))
        x += m.bounding_box().size.X + 15
    render(row, out / "render" / "connectors.png", view=(0.25, -1, 0.45), px=900, crop=True)
    print(f"wrote {out}/ (plates.csv lists what to print, cut_list.csv the PVC)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
