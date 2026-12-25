"""Exact tangent fillets for convex, inset polygon openings."""

import math

def _unit(vector):
    length = math.hypot(*vector)
    if length <= 1e-9:
        raise ValueError("Degenerate Voronoi cell edge")
    return (vector[0]/length, vector[1]/length)

def _offset(point, direction, distance):
    return tuple(a+b*distance for a, b in zip(point, direction))

def _corner(previous, vertex, following, radius):
    before = _unit(tuple(a-b for a, b in zip(previous, vertex)))
    after = _unit(tuple(a-b for a, b in zip(following, vertex)))
    dot = max(-1.0, min(1.0, sum(a*b for a, b in zip(before, after))))
    angle = math.acos(dot)
    if not 1e-5 < angle < math.pi-1e-5:
        raise ValueError("Degenerate Voronoi vertex angle")
    setback = radius/math.tan(angle/2)
    bisector = _unit(tuple(a+b for a, b in zip(before, after)))
    midpoint = _offset(vertex, bisector, radius/math.sin(angle/2)-radius)
    return (_offset(vertex, before, setback), midpoint,
            _offset(vertex, after, setback)), setback

def rounded_polygon(polygon, radius):
    """Return triples (tangent start, circular midpoint, tangent end)."""
    if len(polygon) < 3 or radius <= 0:
        raise ValueError("Invalid Voronoi opening or fillet radius")
    points = tuple(polygon)
    corners = tuple(_corner(points[i-1], vertex, points[(i+1)%len(points)], radius)
                    for i, vertex in enumerate(points))
    for index, vertex in enumerate(points):
        following = (index+1)%len(points)
        remaining = (math.dist(vertex, points[following])
                     - corners[index][1]-corners[following][1])
        if remaining < 0.05:
            raise ValueError("Voronoi cell cannot fit the full radius without overlapping fillets")
    return tuple(corner[0] for corner in corners)
