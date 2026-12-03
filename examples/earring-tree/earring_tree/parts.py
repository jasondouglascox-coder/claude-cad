"""The tree tab in PRINT orientation: flat on the bed, trunk at Y = 0, centered on X = width / 2. The outline is
drawn in 2D with shapely (tiers unioned, tips and inside corners rounded), extruded straight up to t - chamfer,
then a 45-degree tapered extrude for the chamfer, which also countersinks the holes."""
from build123d import Align, Axis, Box, Color, Compound, Face, Part, Pos, Sphere, Vector, Wire, chamfer, extrude
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from earring_tree.params import P, Params


def holes(p: Params = P) -> list[tuple[float, float]]:
    c = p.width / 2
    return [(c - p.hole_dx, p.hole_y), (c + p.hole_dx, p.hole_y)]


def outline(p: Params = P, with_holes: bool = True) -> Polygon:
    c, hw = p.width / 2, p.width / 2
    parts = [box(c - p.trunk_w / 2, 0, c + p.trunk_w / 2, p.trunk_h + 1)]
    for y0, half, y1 in p.tiers:
        parts.append(Polygon([(c - half * hw, y0 * p.height), (c + half * hw, y0 * p.height), (c, y1 * p.height)]))
    g = unary_union(parts)
    g = g.buffer(-p.tip_r, quad_segs=16).buffer(p.tip_r, quad_segs=16)  # round the tips
    g = g.buffer(p.inner_r, quad_segs=16).buffer(-p.inner_r, quad_segs=16)  # round the inside corners
    # rounding shrinks the tips: stretch back to width x height exactly
    from shapely import affinity
    b = g.bounds
    g = affinity.scale(g, p.width / (b[2] - b[0]), p.height / (b[3] - b[1]), origin=(b[0], b[1]))
    g = affinity.translate(g, -g.bounds[0], -g.bounds[1])
    for x, y in holes(p) if with_holes else []:
        g = g.difference(Point(x, y).buffer(p.hole_d / 2, quad_segs=32))
    return g.simplify(0.005)


def face(g: Polygon) -> Face:
    """Counter-clockwise outside, so the face points up and extrudes up from the bed."""
    g = orient(g, 1)
    ring = lambda r: Wire.make_polygon([Vector(x, y, 0) for x, y in list(r.coords)[:-1]], close=True)
    return Face(ring(g.exterior), [ring(i) for i in g.interiors])


def tree(p: Params = P) -> Part:
    f = face(outline(p))
    body = extrude(f, p.t - p.chamfer)
    top = extrude(Pos(0, 0, p.t - p.chamfer) * f, p.chamfer, taper=45)
    out = Part((body + top).solids())
    out.label = "earring_tree"
    return out


def lid_offset(p: Params = P) -> float:
    """The lid is drawn round the tab, then moved this far +X and +Y so it starts at 0 like the tab."""
    return p.fit + p.lid_wall


def lid_inner(p: Params = P) -> Polygon:
    """The lid's inside, in the tab's frame: the tab's outline grown by the fit."""
    return outline(p, with_holes=False).buffer(p.fit, quad_segs=16).simplify(0.005)


def lid(p: Params = P) -> Compound:
    """The lid in PRINT orientation, right side up: a shell lid_h tall, open at the bottom, chamfered round the
    top, and green bauble domes on the roof. Children: tree_lid (red), baubles (green)."""
    inner = lid_inner(p)
    outer = inner.buffer(p.lid_wall, quad_segs=16).simplify(0.005)
    shell = extrude(face(outer), p.lid_h)
    shell = chamfer(shell.edges().group_by(Axis.Z)[-1], p.lid_chamfer)  # a tapered extrude left open edges here
    shell -= extrude(face(inner), p.lid_inner_h)
    c = p.width / 2
    above = Pos(-50, -50, p.lid_h) * Box(p.width + 100, p.height + 100, p.bauble_h, align=(Align.MIN,) * 3)
    domes = [Pos(c + fx * p.width / 2, fy * p.height, p.lid_h) * Sphere(p.bauble_r) for fx, fy in p.baubles]
    balls = None
    for d in domes:
        balls = d if balls is None else balls + d
    balls = balls & above
    o = lid_offset(p)
    body, balls = Part((Pos(o, o, 0) * shell).solids()), Part((Pos(o, o, 0) * balls).solids())
    body.label, body.color = "tree_lid", Color(0.78, 0.06, 0.18)
    balls.label, balls.color = "baubles", Color(0.18, 0.55, 0.23)
    return Compound(children=[body, balls], label="tree_lid")
