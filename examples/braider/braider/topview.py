"""Top-view animation (GIF) of the mechanism: the figure-8 track, both horn gears with their notches, the carriers.

A gear's notches are whatever the carriers sweep through in that gear's turning frame: snug where a carrier rides
with the gear, opening out where it leaves for the other gear. Drawn here by raster; the CAD cuts the same sweep.
"""
from math import cos, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from braider import layout
from braider.params import P, Params

STRAND = [(214, 64, 52), (232, 170, 30), (52, 110, 200)]
GEAR = {layout.A: (150, 160, 170, 255), layout.B: (120, 135, 150, 255)}


def frames(p: Params = P, n: int = 160, px: int = 520):
    rim, clear = p.rim, p.notch_clear
    s = px / (p.gap + 2 * (p.lobe_r + p.keeper_d))  # pixels per mm
    o = np.array([px / 2, px * 0.42])

    def to_px(xy):
        return (o[0] + xy[0] * s, o[1] - xy[1] * s)

    sweeps = {g: layout.sweep(p, g) for g in (layout.A, layout.B)}
    track = [layout.carrier_xy(p, u) for u in np.linspace(0, 2, 800)]
    out = []
    for tau in np.linspace(0, 2, n, endpoint=False):
        img = Image.new("RGBA", (px, int(px * 1.1)), (250, 250, 247, 255))
        d = ImageDraw.Draw(img)
        d.line([to_px(q) for q in track] + [to_px(track[0])], fill=(200, 196, 186), width=max(2, int(4 * s)))
        for g in (layout.A, layout.B):
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            c = layout.centre(p, g)
            cx, cy = to_px(c)
            ld.ellipse([cx - rim * s, cy - rim * s, cx + rim * s, cy + rim * s], fill=GEAR[g])
            a = layout.rotation(g, tau)
            ca, sa = cos(a), sin(a)
            rr = (p.spindle_d / 2 + clear) * s
            for q in sweeps[g]:
                x, y = to_px(c + np.array([q[0] * ca - q[1] * sa, q[0] * sa + q[1] * ca]))
                ld.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(0, 0, 0, 0))
            ld.ellipse([cx - 4 * s, cy - 4 * s, cx + 4 * s, cy + 4 * s], fill=(60, 60, 60, 255))
            img = Image.alpha_composite(img, layer)
        d = ImageDraw.Draw(img)
        xy = layout.positions(p, tau)
        for k, q in enumerate(xy):
            x, y = to_px(q)
            rb = p.keeper_d / 2 * s
            d.ellipse([x - rb, y - rb, x + rb, y + rb], outline=STRAND[k % 3], width=max(2, int(1.2 * s)))
            r = p.spindle_d / 2 * s
            d.ellipse([x - r, y - r, x + r, y + r], fill=STRAND[k % 3])
        # front view of the strands rising to the braid point
        base = px * 1.06
        top = px * 0.84
        bx = o[0]
        for k, q in enumerate(xy):
            d.line([(o[0] + q[0] * s, base), (bx, top)], fill=STRAND[k % 3], width=3)
        out.append(img.convert("RGB"))
    return out


def write_gif(path: Path, p: Params = P, **kw) -> Path:
    fr = frames(p, **kw)
    path.parent.mkdir(parents=True, exist_ok=True)
    fr[0].save(path, save_all=True, append_images=fr[1:], duration=50, loop=0)
    return path


if __name__ == "__main__":
    print(write_gif(Path("out/render/topview.gif")))
