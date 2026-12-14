"""One printable letter page: how the tree star goes together, with the pipe sizes.

Run from examples/tree-star:
    PYTHONPATH=. uv run --with matplotlib python docs/assembly_sheet.py docs/assembly.pdf docs/images/assembly.png
"""
import math
import sys
from collections import Counter
from fractions import Fraction

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch

from tree_star import layout, params

p = params.P
R, r = layout.R(p), layout.r_in(p)
out_pdf, out_png = sys.argv[1], sys.argv[2]


def inch(mm):
    """mm as inches to the nearest 1/16, e.g. 16-1/8"."""
    f = Fraction(round(mm / 25.4 * 16), 16)
    whole, rest = divmod(f, 1)
    return f'{whole}-{rest}"' if rest else f'{whole}"'


cuts = sorted(layout.cut_list(p).items(), reverse=True)  # (mm, count): A, C, D
(a_mm, a_n), (c_mm, c_n), (d_mm, d_n) = sorted(cuts, key=lambda c: -c[0])
spindle = layout.spindle_length(p)
kinds = Counter(c.kind for c in layout.connectors(p))
n_coupler = len(layout.couplers(p))
height = R * (1 + layout.C36)
across = 2 * R * math.cos(math.radians(18))


def star(k):
    """Star k's vertices in the front view (its plane turned 180k/stars degrees from the page)."""
    c = math.cos(math.radians(180 * k / p.stars))
    out = {}
    for i in range(5):
        for name, rad, deg in ((f"T{i}", R, 90 + 72 * i), (f"V{i}", r, 126 + 72 * i)):
            out[name] = (rad * math.cos(math.radians(deg)) * c, rad * math.sin(math.radians(deg)))
    return out


ring = ["T0", "V0", "T1", "V1", "T2", "V2", "T3", "V3", "T4", "V4", "T0"]
DARK, PIPE, CPL, STEEL = "#333333", "#a8a8a8", "#2c7a7b", "#7d8a99"

fig = plt.figure(figsize=(8.5, 11))
ax = fig.add_axes([0.03, 0.30, 0.94, 0.62])
ax.set_aspect("equal")
ax.axis("off")

post_top = -r - p.spindle_below - p.overlap  # where the spindle's swaged end sits inside the post
ax.add_patch(FancyBboxPatch((-22, -1230), 44, 1230 + post_top + p.overlap, boxstyle="square,pad=0",
                            color="#8a6d4b", alpha=0.35, zorder=0))
ax.plot([0, 0], [R - p.top_floor, R - p.top_floor - spindle], color=STEEL, lw=6, zorder=1,
        solid_capstyle="butt")

for k in (1, 2):  # the other two stars, seen edge-on at 60 degrees
    v = star(k)
    ax.plot([v[n][0] for n in ring], [v[n][1] for n in ring], color="#d6d6d6", lw=4, zorder=0.5)

v = star(0)
for n0, n1 in zip(ring, ring[1:]):
    (x0, y0), (x1, y1) = v[n0], v[n1]
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy, nx, ny = dx / L, dy / L, -dy / L, dx / L  # counter-clockwise: outward is to the right
    nx, ny = -nx, -ny
    if "V2" in (n0, n1):  # a leg to the center hub: two D pieces and a coupler
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        g = p.slip_gap / 2
        ax.plot([x0, mx - ux * g], [y0, my - uy * g], color=PIPE, lw=9, zorder=2, solid_capstyle="butt")
        ax.plot([mx + ux * g, x1], [my + uy * g, y1], color=PIPE, lw=9, zorder=2, solid_capstyle="butt")
        h = layout.coupler_length(p) / 2
        ax.plot([mx - ux * h, mx + ux * h], [my - uy * h, my + uy * h], color=CPL, lw=14, zorder=3,
                solid_capstyle="butt")
        for t in (0.25, 0.75):
            ax.text(x0 + dx * t + nx * 62, y0 + dy * t + ny * 62, "D", ha="center", va="center",
                    fontsize=10, weight="bold", zorder=5,
                    bbox=dict(boxstyle="circle,pad=0.25", fc="white", ec=DARK, lw=1))
    else:
        ax.plot([x0, x1], [y0, y1], color=PIPE, lw=9, zorder=2, solid_capstyle="butt")
        letter = "C" if "T0" in (n0, n1) else "A"
        ax.text((x0 + x1) / 2 + nx * 62, (y0 + y1) / 2 + ny * 62, letter, ha="center", va="center",
                fontsize=10, weight="bold", zorder=5,
                bbox=dict(boxstyle="circle,pad=0.25", fc="white", ec=DARK, lw=1))
for n, (x, y) in v.items():
    hub = n in ("T0", "V2")
    ax.add_patch(Circle((x, y), 34 if hub else 24, color=CPL if hub else DARK, zorder=4))


def call(text, at, to, **kw):
    ax.annotate(text, at, to, fontsize=9, ha=kw.pop("ha", "left"), va=kw.pop("va", "center"),
                arrowprops=dict(arrowstyle="->", lw=0.9, shrinkA=2, shrinkB=4), zorder=6, **kw)


call(f"TOP HUB (1)\nshared by all {p.stars} stars;\nsits on the spindle's top end", v["T0"], (260, 650))
call("TIP (4 per star, 12)", v["T1"], (-1240, 330))
call("VALLEY (4 per star, 12)", v["V0"], (-1240, 500))
d0, d1 = v["T2"], v["V2"]
call(f"COUPLER (2 per star, {n_coupler})\njoins two D pieces;\nslide it over the gap", ((d0[0] + d1[0]) / 2,
     (d0[1] + d1[1]) / 2), (-1240, -620))
call("CENTER HUB (1)\nshared; the spindle runs\nthrough it, one bolt", v["V2"], (560, -120))
call(f'SPINDLE {inch(spindle)}: 1-3/8" fence\ntop rail, swaged end down', (-8, -760), (-1240, -800))
call(f'POST: top rail strapped\nup the trunk; the spindle\ndrops {inch(p.overlap)} in, one bolt',
     (-8, -1050), (-1240, -1060))

# overall size
xl = -800
ax.annotate("", (xl, R), (xl, R - height), arrowprops=dict(arrowstyle="<->", lw=0.9))
ax.text(xl - 30, R - height / 2, f'{inch(height)} tall', rotation=90, ha="right", va="center", fontsize=10)
ax.annotate("", (-across / 2, -610), (across / 2, -610), arrowprops=dict(arrowstyle="<->", lw=0.9))
ax.text(60, -630, f'{inch(across)} across the arms', ha="left", va="top", fontsize=10)
ax.set_xlim(-1250, 1250)
ax.set_ylim(-1240, 740)

# top view
ix = fig.add_axes([0.73, 0.33, 0.22, 0.14])
ix.set_aspect("equal")
ix.axis("off")
for k in range(p.stars):
    a = math.radians(180 * k / p.stars)
    ix.plot([-math.cos(a), math.cos(a)], [-math.sin(a), math.sin(a)], color=DARK if k == 0 else "#bbbbbb", lw=4)
ix.add_patch(Circle((0, 0), 0.12, color=CPL))
ix.set_title(f"From above: {p.stars} stars, {180 // p.stars}° apart\n(dark = the one drawn)", fontsize=8)
ix.set_xlim(-1.2, 1.2)
ix.set_ylim(-1.2, 1.2)

fig.text(0.05, 0.955, "Tree star: how it goes together", fontsize=20, weight="bold")
fig.text(0.05, 0.932, f"One of the {p.stars} stars drawn; the other two (light gray) are the same, turned "
         f"{180 // p.stars}° and {2 * 180 // p.stars}° on the spindle.", fontsize=10)

rows = [
    ("", '3/4" Schedule 40 PVC: 4 ten-foot sticks (+1 spare)', "per star", "total"),
    ("A", f"{inch(a_mm):>10}  ({a_mm:.0f} mm)   tip to valley", f"{a_n // p.stars}", f"{a_n}"),
    ("C", f"{inch(c_mm):>10}  ({c_mm:.1f} mm) top hub to the shoulder valleys", f"{c_n // p.stars}", f"{c_n}"),
    ("D", f"{inch(d_mm):>10}  ({d_mm:.1f} mm) leg tip to center hub, 2 per leg", f"{d_n // p.stars}", f"{d_n}"),
    ("", f"{inch(spindle):>10}  ({spindle:.0f} mm)  spindle, 1-3/8\" fence top rail", "", "1"),
]
y = 0.262
fig.text(0.06, y, "Cut list", fontsize=11, weight="bold")
y -= 0.024
for i, (a, b, c, d) in enumerate(rows):
    w = "bold" if i == 0 else "normal"
    fig.text(0.06, y, a, fontsize=10, weight="bold", family="DejaVu Sans Mono")
    fig.text(0.10, y, b, fontsize=10, weight=w, family="DejaVu Sans Mono")
    fig.text(0.78, y, c, fontsize=10, weight=w, family="DejaVu Sans Mono", ha="right")
    fig.text(0.90, y, d, fontsize=10, weight=w, family="DejaVu Sans Mono", ha="right")
    y -= 0.022
y -= 0.008
notes = [
    f"Printed: {kinds['tip']} tips, {kinds['valley']} valleys, {n_coupler} couplers, a top hub and a center hub.",
    "Every tip, valley and coupler socket: drill 1/4\" through the pipe at the hole and put a zip tie through.",
    "Hub sockets: a #8 x 3/4\" sheet-metal screw through the hole into the pipe (12).",
    "Order: center hub onto the spindle (bolt it), top hub on its end. Then each half-star from the top hub",
    "down: C, valley, A, tip, A, valley, A, leg tip, then D + coupler + D into the center hub.",
]
for s in notes:
    fig.text(0.06, y, s, fontsize=9.5)
    y -= 0.02

fig.savefig(out_pdf)
fig.savefig(out_png, dpi=110)
