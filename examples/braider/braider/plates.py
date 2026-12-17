"""What to print: every part once, a foot and a post per carrier, all on one plate in one filament."""
from cadkit.plates import Plate, pack

from braider import assembly
from braider.params import P, Params


def items(p: Params = P) -> list:
    pr = assembly.prototypes(p)
    out = []
    for name, part in pr.items():
        out += [(name, part)] * (p.carriers if name in ("foot", "post") else 1)
    return out


def plates(p: Params = P) -> list[Plate]:
    return [Plate(f"braider_{n + 1}", 1, bed) for n, bed in enumerate(pack(items(p), p.printer))]
