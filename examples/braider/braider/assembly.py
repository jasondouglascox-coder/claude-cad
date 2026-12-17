"""The whole machine at time tau (gear turns): every part placed in the assembly frame, for clash tests and renders."""
from functools import lru_cache

from build123d import Color

from braider import parts
from braider.params import P, Params

COLORS = {
    "track_plate": Color(0.93, 0.93, 0.90), "tray": Color(0.93, 0.93, 0.90),
    "horn_a": Color(0.55, 0.60, 0.66), "horn_b": Color(0.42, 0.48, 0.56),
    "gear_a": Color(0.95, 0.55, 0.15), "gear_b": Color(0.95, 0.55, 0.15), "gear_c": Color(0.95, 0.55, 0.15),
    "crank": Color(0.25, 0.25, 0.25), "foot": Color(0.25, 0.25, 0.25), "post": Color(0.25, 0.25, 0.25),
}
STRANDS = [Color(0.84, 0.25, 0.20), Color(0.91, 0.67, 0.12), Color(0.20, 0.43, 0.78)]


@lru_cache(maxsize=4)
def prototypes(p: Params = P) -> dict:
    return {
        "track_plate": parts.track_plate(p), "tray": parts.tray(p),
        "horn_a": parts.horn_disc(p, "A"), "horn_b": parts.horn_disc(p, "B"),
        "gear_a": parts.gear_shaft(p, "A"), "gear_b": parts.gear_shaft(p, "B"), "gear_c": parts.gear_shaft(p, "C"),
        "crank": parts.crank(p), "foot": parts.foot(p), "post": parts.post(p), "bobbin": parts.bobbin(p),
    }


def placed_parts(p: Params = P, tau: float = 0.0) -> list[tuple[str, object]]:
    pr = prototypes(p)
    out = [
        ("track_plate", parts.plate_place(p) * pr["track_plate"]),
        ("tray", parts.tray_place(p) * pr["tray"]),
        ("crank", parts.crank_place(p, tau) * pr["crank"]),
    ]
    for g in ("A", "B", "C"):
        out.append((f"gear_{g.lower()}", parts.gear_place(p, g, tau) * pr[f"gear_{g.lower()}"]))
    for g in ("A", "B"):
        out.append((f"horn_{g.lower()}", parts.horn_place(p, g, tau) * pr[f"horn_{g.lower()}"]))
    for k in range(p.carriers):
        loc = parts.carrier_place(p, k, tau)
        for name in ("foot", "post", "bobbin"):
            out.append((f"{name}_{k}", loc[name] * pr[name]))
    return out


def color(name: str) -> Color:
    base = name.rsplit("_", 1)
    if base[0] == "bobbin":
        return STRANDS[int(base[1]) % 3]
    return COLORS.get(name, COLORS.get(base[0], Color(0.5, 0.5, 0.5)))


# parts that touch or nest by design: shafts in their holes and bores, feet under posts, gears on their bosses
TOUCHING = {("track_plate", "tray")}
