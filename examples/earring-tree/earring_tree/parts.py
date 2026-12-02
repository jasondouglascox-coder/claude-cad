"""The tree tab in PRINT orientation: flat on the bed, trunk at Y = 0, centered on X = width / 2. The outline is
drawn in 2D with shapely (tiers unioned, tips and inside corners rounded), extruded straight up to t - chamfer,
then a 45-degree tapered extrude for the chamfer, which also countersinks the holes."""
from build123d import Face, Part, Pos, Vector, Wire, extrude
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from earring_tree.params import P, Params


def holes(p: Params = P) -> list[tuple[float, float]]:
    c = p.width / 2
    return [(c - p.hole_dx, p.hole_y), (c + p.hole_dx, p.hole_y)]


def outline(p: Params = P) -> Polygon:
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
    for x, y in holes(p):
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
