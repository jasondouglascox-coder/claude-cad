"""One printable letter page: how to zip-tie the lights on the tree star.

Run from examples/tree-star:
    PYTHONPATH=. uv run --with matplotlib python docs/lights_sheet.py docs/lights.pdf docs/images/lights.png
"""
import math
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Circle

from tree_star import layout, params

p = params.P
R, r = layout.R(p), layout.r_in(p)
edge = layout.edge(p)
loop_ft = 10 * edge / 304.8
out_pdf, out_png = sys.argv[1], sys.argv[2]

# outline, counter-clockwise from the top point: T0 V0 T1 V1 ...; V2 is the center hub (the notch)
verts = []
for i in range(5):
    verts.append(("T", i, R * math.cos(math.radians(90 + 72 * i)), R * math.sin(math.radians(90 + 72 * i))))
    verts.append(("V", i, r * math.cos(math.radians(126 + 72 * i)), r * math.sin(math.radians(126 + 72 * i))))
# start at the center hub (V2, index 5) and go clockwise (to the right leg tip first)
start = 5
order = [verts[(start - k) % 10] for k in range(11)]

fig = plt.figure(figsize=(8.5, 11))
ax = fig.add_axes([0.04, 0.30, 0.92, 0.62])
ax.set_aspect("equal")
ax.axis("off")

GRAY, PIPE, BULB, TIE = "#555555", "#9a9a9a", "#f2b01e", "#111111"
# spindle
ax.plot([0, 0], [R - 20, -R * 1.25], color=GRAY, lw=7, alpha=0.45, solid_capstyle="butt", zorder=1)
# pipes
xs = [v[2] for v in order]
ys = [v[3] for v in order]
ax.plot(xs, ys, color=PIPE, lw=11, solid_joinstyle="round", zorder=2)
# connectors
for kind, i, x, y in verts:
    ax.add_patch(Circle((x, y), 26 if kind == "T" else 22, color=GRAY, zorder=3))

off = 34  # lights drawn just outside the pipe
tie_len = 30
for k in range(10):
    _, _, x0, y0 = order[k]
    kind1, _, x1, y1 = order[k + 1]
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux  # going clockwise round the star, outward is to the left
    # bulbs, 4" apart
    n = int(L / 101.6)
    for j in range(n + 1):
        t = (j + 0.5) / (n + 1)
        ax.add_patch(Circle((x0 + dx * t + nx * off, y0 + dy * t + ny * off), 12,
                            facecolor=BULB, edgecolor="#7a5300", lw=0.8, zorder=5))
    # the wire
    ax.plot([x0 + nx * off, x1 + nx * off], [y0 + ny * off, y1 + ny * off], color="#2e6b2e", lw=1.4, zorder=4)
    # ties: mid-edge and 2" from the valley end
    valley_at_end = kind1 == "V"
    for t in (0.5, 1 - 50.8 / L if valley_at_end else 50.8 / L):
        cx, cy = x0 + dx * t, y0 + dy * t
        ax.plot([cx - nx * tie_len, cx + nx * (off + 22)], [cy - ny * tie_len, cy + ny * (off + 22)],
                color=TIE, lw=4, solid_capstyle="butt", zorder=6)
    # direction arrows on a few edges
    if k in (0, 3, 6, 9):
        a = 0.30
        s = (x0 + dx * a + nx * (off + 55), y0 + dy * a + ny * (off + 55))
        e = (x0 + dx * (a + 0.25) + nx * (off + 55), y0 + dy * (a + 0.25) + ny * (off + 55))
        ax.add_patch(FancyArrowPatch(s, e, arrowstyle="-|>", mutation_scale=18, color="#c0392b", lw=2, zorder=7))

# callouts
def pt(name):
    return next((x, y) for k, i, x, y in verts if f"{k}{i}" == name)

hx, hy = pt("V2")
ax.annotate("START and END\nat the center hub", (hx + 15, hy - 30), (40, -660),
            fontsize=11, weight="bold", ha="left", arrowprops=dict(arrowstyle="->", lw=1.2))
ax.annotate("Plug cord runs down the post", (8, -R * 1.18), (80, -R * 1.22), fontsize=10, ha="left", va="center",
            arrowprops=dict(arrowstyle="->", lw=1.0))
tx, ty = pt("T1")
ax.annotate("TIPS: no tie. The string\nwraps round the outside.", (tx - 20, ty + 45), (-780, 560),
            fontsize=10, ha="left", arrowprops=dict(arrowstyle="->", lw=1.0))
vx, vy = pt("V4")
ax.annotate("VALLEYS: tie 2\" from the\nconnector on BOTH sides,\nor the string cuts across", (vx + 40, vy + 40),
            (300, 560), fontsize=10, ha="left", arrowprops=dict(arrowstyle="->", lw=1.0))
(ax0, ay0), (ax1, ay1) = pt("T4"), pt("V3")
ax.annotate("One tie\nmid-edge", ((ax0 + ax1) / 2 + 40, (ay0 + ay1) / 2 - 40), (470, -170), fontsize=10,
            ha="left", arrowprops=dict(arrowstyle="->", lw=1.0))
ax.set_xlim(-R * 1.22, R * 1.22)
ax.set_ylim(-R * 1.3, R * 1.1)

# top view inset
ix = fig.add_axes([0.04, 0.29, 0.20, 0.13])
ix.set_aspect("equal")
ix.axis("off")
for k in range(p.stars):
    a = math.radians(180 * k / p.stars)
    ix.plot([-math.cos(a), math.cos(a)], [-math.sin(a), math.sin(a)], color=PIPE, lw=5)
    ix.text(1.28 * math.cos(a), 1.28 * math.sin(a), str(k + 1), ha="center", va="center", fontsize=13, weight="bold")
ix.add_patch(Circle((0, 0), 0.1, color=GRAY))
ix.set_title("From above: stars 1, 2, 3", fontsize=9)
ix.set_xlim(-1.5, 1.5)
ix.set_ylim(-1.5, 1.5)

fig.text(0.06, 0.955, "Tree star: putting the lights on", fontsize=20, weight="bold")
fig.text(0.06, 0.93, f"One string per star: each loop is {loop_ft:.1f} ft "
         "(a 50-light mini string at 4\" spacing is about 16 ft lit).", fontsize=10.5)

steps = [
    "1.  Start at the center hub with the plug end. Run the plug cord down the post;",
    "      tie it to the post every foot.",
    "2.  Star 1: up one leg, round all five points, back down the other leg to the hub (red arrows).",
    "3.  At the hub, plug star 2's string into star 1's end, then star 3 into star 2's.",
    "      Every join is at the hub. The light box says how many strings may join end to end: you need 3.",
    "4.  Ties: 2 per edge, one mid-edge and one 2\" from the valley. 20 per star, 60 in all, plus spares.",
    "      Snug, not tight: don't pinch the wire. Turn the tie heads to the back and trim the tails.",
    "5.  Tips need no tie: a snug string pulls itself round the outside of the tip connector.",
    "6.  To take the lights off: snip each tie at its head, at the back, cutters pointed away from the wire.",
    "      The star's own ties (through the pipe at each connector) stay put.",
]
y = 0.255
for s in steps:
    fig.text(0.06, y, s, fontsize=10, family="DejaVu Sans")
    y -= 0.024

fig.savefig(out_pdf)
fig.savefig(out_png, dpi=110)
print("loop ft", loop_ft)
