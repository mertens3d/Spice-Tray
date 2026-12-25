"""Rounded Voronoi holes constrained by wall silhouettes and protected interfaces."""

from .. import config as S
from .modular import voronoi_openings, voronoi_sites, _clip_half_plane, butterfly_pad_envelope
from .rounded_cells import rounded_polygon
from .wall_profiles import height_at


def butterfly_keepouts(length, left, right, outline, clearance, web, height, spread):
    reach, bottom, top = butterfly_pad_envelope(
        outline, clearance, web, S.BUTTERFLY_PAD_END_RADIUS, height)
    margin = S.WALL_VORONOI_MIN_RIB
    edge = reach+spread+margin
    return tuple(rect for enabled, rect in (
        (left, (0, bottom-spread-margin, edge, top+spread+margin)),
        (right, (length-edge, bottom-spread-margin, length, top+spread+margin)))
                 if enabled)


def _bounds(polygon):
    xs, ys = zip(*polygon)
    return min(xs), min(ys), max(xs), max(ys)


def _overlaps(first, second):
    a,b,c,d = first
    x,y,z,w = second
    return a < z and c > x and b < w and d > y


def _top_limit(profile, start, lo, hi):
    # Agents: Each arc is monotonic in Z; its extrema occur at segment ends.
    samples = [lo+start, hi+start]
    samples.extend(p[0] for seg in profile for p in (seg[0],seg[2])
                   if lo+start < p[0] < hi+start)
    return min(height_at(profile,x) for x in samples)-S.WALL_VORONOI_TOP_RAIL


def _area(polygon):
    return abs(sum(a[0]*b[1]-a[1]*b[0]
                   for a,b in zip(polygon,polygon[1:]+polygon[:1])))/2


def _exclude(polygon, rect):
    """Keep the largest convex fragment outside a protected rectangular zone."""
    if not polygon or not _overlaps(_bounds(polygon),rect):
        return polygon
    x,y,z,w = rect
    choices = [tuple(_clip_half_plane(polygon,nx,ny,limit))
               for nx,ny,limit in ((1,0,x),(-1,0,-z),(0,1,y),(0,-1,-w))]
    return max(choices,key=_area)


def wall_cells(start, end, profile, keepouts=()):
    """Return complete convex cut outlines; omit small or obstructed cells."""
    margin = S.WALL_VORONOI_EDGE_MARGIN
    rib = S.WALL_VORONOI_MIN_RIB
    top = max(p[1] for seg in profile for p in (seg[0],seg[2]))
    bounds = (margin, S.PANEL_BOTTOM_RAIL_HEIGHT,
              end-start-margin, top-S.WALL_VORONOI_TOP_RAIL)
    x0,y0,x1,y1 = bounds
    if x1-x0 <= rib or y1-y0 <= rib:
        return ()
    pitch = S.WALL_VORONOI_PITCH
    sites = voronoi_sites(bounds, max(1,round((x1-x0)/pitch)),
                         max(1,round((y1-y0)/pitch)), jitter=0.25)
    sites = tuple((x,y) for x,y in sites if y <= _top_limit(profile,start,x,x))
    if not sites:
        return ()
    cells = voronoi_openings(bounds, sites=sites, ligament=rib, inset_ratio=0.98)
    result = []
    for polygon in cells:
        left,_,right,_ = _bounds(polygon)
        polygon = tuple(_clip_half_plane(polygon,0,1,_top_limit(profile,start,left,right)))
        for rect in keepouts:
            polygon = _exclude(polygon,rect)
        if len(polygon)<3 or _area(polygon) < S.WALL_VORONOI_MIN_AREA:
            continue
        try:
            result.append(rounded_polygon(polygon,S.WALL_VORONOI_RADIUS))
        except ValueError:
            # Agents: Omit slivers that cannot fit the specified full-radius fillets.
            continue
    return tuple(result)
