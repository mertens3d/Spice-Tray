"""Pure geometry rules for the V14 modular panel system."""

import math

from .. import config as S
from .dividers import transition_arc_points


def panel_segments(start, end, count=S.PANEL_SECTION_COUNT, fractions=None):
    """Split a longitudinal wall evenly, keeping the middle section over the seam."""
    if start >= end or count < 1 or count % 2 == 0:
        raise ValueError("Panel range must be positive and section count must be odd")
    if fractions is None:
        fractions = tuple(i/count for i in range(1, count))
    if (len(fractions) != count-1
            or any(not 0 < value < 1 for value in fractions)
            or any(a >= b for a, b in zip(fractions, fractions[1:]))):
        raise ValueError("Panel break fractions must be ordered within (0, 1)")
    points = (start, *(start+value*(end-start) for value in fractions), end)
    return tuple(zip(points, points[1:]))


def finger_tenons(length, width=S.PANEL_FINGER_WIDTH,
                  pitch=S.PANEL_FINGER_PITCH,
                  edge_margin=S.PANEL_FINGER_EDGE_MARGIN):
    """Return bottom-tenon intervals, leaving solid panel material at both ends."""
    if length <= 0 or width <= 0 or pitch <= 0 or edge_margin < 0:
        raise ValueError("Finger-joint dimensions must be positive")
    if width > pitch or 2*edge_margin+width > length:
        raise ValueError("Finger joints do not fit within the panel")
    intervals = []
    start = edge_margin
    while start+width <= length-edge_margin+1e-9:
        intervals.append((start, start+width))
        start += pitch
    return tuple(intervals)


def receiver_width(tenon_thickness, clearance):
    """Calculate the matching slot width from a nominal tenon and clearance."""
    if tenon_thickness <= 0 or clearance < 0:
        raise ValueError("Tenon thickness must be positive and clearance nonnegative")
    return tenon_thickness+clearance


def corner_column_geometry():
    """Return a rounded corner receiver outline and validate its keyed foot."""
    length, width, outer_radius = (
        S.CORNER_COLUMN_LENGTH, S.CORNER_COLUMN_WIDTH, S.CORNER_RADIUS
    )
    side_channel = S.PANEL_THICKNESS+S.PANEL_RECEIVER_CLEARANCE
    end_channel = S.END_PANEL_THICKNESS+S.PANEL_RECEIVER_CLEARANCE
    inner_x = end_channel+S.CORNER_COLUMN_RECEIVER_WEB
    inner_y = side_channel+S.CORNER_COLUMN_RECEIVER_WEB
    radius = min(length-inner_x, width-inner_y)
    if (min(length, width) < outer_radius or outer_radius <= 0
            or S.CORNER_COLUMN_RECEIVER_WEB <= 0 or radius <= 0
            or side_channel <= 0 or end_channel <= 0):
        raise ValueError("Invalid corner column or receiver dimensions")
    center = (inner_x+radius, inner_y+radius)

    size = S.CORNER_KEY_SIZE
    clearance = S.CORNER_KEY_CLEARANCE
    depth = S.CORNER_KEY_DEPTH
    low = S.CORNER_KEY_CENTER-size/2-clearance
    high = S.CORNER_KEY_CENTER+size/2+clearance
    inset = S.LAYER_WALL+S.PERIMETER_BASE_EXTENSION
    outer_distance = math.hypot(max(0, outer_radius-low),
                                max(0, outer_radius-low))
    inner_distance = math.hypot(max(0, center[0]-high),
                                max(0, center[1]-high))
    if (size <= 0 or clearance < 0 or depth <= 0
            or depth+clearance >= S.FLOOR_THICKNESS
            or low <= max(side_channel, end_channel)
            or high >= min(length, width, inset, *center)
            or outer_distance >= outer_radius
            or inner_distance <= radius):
        raise ValueError("Corner key or clearance does not fit the column and floor")
    return inner_x, inner_y, radius, center


def corner_key_rectangles(clearance=0.0):
    corner_column_geometry()
    if clearance < 0 or clearance > S.CORNER_KEY_CLEARANCE:
        raise ValueError("Invalid corner key clearance")
    size = S.CORNER_KEY_SIZE+2*clearance
    low = S.CORNER_KEY_CENTER-size/2
    return ((low, low, size, size),
            (low, S.LAYER_WIDTH-low-size, size, size))


def _clip_half_plane(polygon, nx, ny, limit):
    """Clip a polygon to nx*x + ny*y <= limit."""
    if not polygon:
        return []
    result = []
    previous = polygon[-1]
    previous_value = nx*previous[0]+ny*previous[1]-limit
    for current in polygon:
        current_value = nx*current[0]+ny*current[1]-limit
        previous_inside = previous_value <= 1e-9
        current_inside = current_value <= 1e-9
        if previous_inside != current_inside:
            ratio = previous_value/(previous_value-current_value)
            result.append((
                previous[0]+ratio*(current[0]-previous[0]),
                previous[1]+ratio*(current[1]-previous[1]),
            ))
        if current_inside:
            result.append(current)
        previous, previous_value = current, current_value
    return result


def voronoi_sites(bounds, columns=S.VORONOI_COLUMNS, rows=S.VORONOI_ROWS,
                  jitter=S.VORONOI_JITTER):
    """Create reproducible, gently perturbed Voronoi sites inside a rectangle."""
    x0, y0, x1, y1 = bounds
    if x0 >= x1 or y0 >= y1 or columns < 1 or rows < 1 or not 0 <= jitter < 0.5:
        raise ValueError("Invalid Voronoi field or site parameters")
    dx, dy = (x1-x0)/columns, (y1-y0)/rows
    sites = []
    for row in range(rows):
        for column in range(columns):
            phase = (row+1)*1.61803398875+(column+1)*2.41421356237+S.VORONOI_SEED
            jx = math.sin(phase)*jitter*dx
            jy = math.cos(phase*1.37)*jitter*dy
            sites.append((x0+(column+0.5)*dx+jx,
                          y0+(row+0.5)*dy+jy))
    return tuple(sites)


def voronoi_openings(bounds, sites=None, inset_ratio=S.VORONOI_INSET_RATIO,
                     columns=S.VORONOI_COLUMNS, rows=S.VORONOI_ROWS,
                     ligament=S.VORONOI_LIGAMENT_MIN):
    """Return separated, inset polygon openings from bounded Voronoi cells."""
    x0, y0, x1, y1 = bounds
    if (x1-x0 <= ligament or y1-y0 <= ligament
            or not 0 < inset_ratio < 1
            or ligament < 0):
        raise ValueError("Invalid Voronoi bounds or inset ratio")
    sites = tuple(
        sites if sites is not None
        else voronoi_sites(bounds, columns, rows)
    )
    if (not sites or len(set(sites)) != len(sites)
            or any(not x0 <= x <= x1 or not y0 <= y <= y1
                   for x, y in sites)):
        raise ValueError("Voronoi sites must be unique and inside the field")
    inset = ligament/2
    rectangle = [
        (x0+inset, y0+inset), (x1-inset, y0+inset),
        (x1-inset, y1-inset), (x0+inset, y1-inset),
    ]
    openings = []
    for site in sites:
        cell = list(rectangle)
        for other in sites:
            if other == site:
                continue
            nx, ny = other[0]-site[0], other[1]-site[1]
            limit = (other[0]**2+other[1]**2-site[0]**2-site[1]**2)/2
            limit -= inset*math.hypot(nx, ny)
            cell = _clip_half_plane(cell, nx, ny, limit)
            if len(cell) < 3:
                break
        if len(cell) < 3:
            continue
        center = (sum(point[0] for point in cell)/len(cell),
                  sum(point[1] for point in cell)/len(cell))
        opening = tuple(
            (center[0]+inset_ratio*(point[0]-center[0]),
             center[1]+inset_ratio*(point[1]-center[1]))
            for point in cell
        )
        area = abs(sum(
            a[0]*b[1]-b[0]*a[1]
            for a, b in zip(opening, opening[1:]+opening[:1])
        ))/2
        if area > 1e-6:
            openings.append(opening)
    return tuple(openings)


def _arc_height(start, middle, end, x):
    determinant = 2*(start[0]*(middle[1]-end[1])
                     + middle[0]*(end[1]-start[1])
                     + end[0]*(start[1]-middle[1]))
    if abs(determinant) < 1e-9:
        raise ValueError("Longitudinal profile arc points are collinear")
    a, b, c = (px*px+py*py for px, py in (start, middle, end))
    cx = (a*(middle[1]-end[1])+b*(end[1]-start[1])
          +c*(start[1]-middle[1]))/determinant
    cy = (a*(end[0]-middle[0])+b*(start[0]-end[0])
          +c*(middle[0]-start[0]))/determinant
    radius_squared = (start[0]-cx)**2+(start[1]-cy)**2
    offset = math.sqrt(max(0.0, radius_squared-(x-cx)**2))
    return cy+math.copysign(offset, middle[1]-cy)


def longitudinal_profile(start, end, length=S.ASSEMBLED_LENGTH,
                         high=S.PANEL_HEIGHT,
                         low=S.DIVIDER_PANEL_MAIN_TOP_Z-S.FLOOR_THICKNESS,
                         shoulder=S.LONGITUDINAL_SWOOP_START_X,
                         transition=S.RAISED_END_TRANSITION_LENGTH):
    """Return clipped, tangent line/arc segments in assembled X coordinates."""
    if not (0 <= start < end <= length and 0 < low < high
            and shoulder >= 0 and transition >= high-low
            and 2*(shoulder+transition) <= length):
        raise ValueError("Invalid longitudinal wall profile dimensions")
    p0, p1, p2, p3, p4 = transition_arc_points(shoulder, high, low, transition)
    mirror = lambda point: (length-point[0], point[1])
    pieces = (
        ((0, high), None, p0),
        (p0, p1, p2),
        (p2, p3, p4),
        (p4, None, mirror(p4)),
        (mirror(p4), mirror(p3), mirror(p2)),
        (mirror(p2), mirror(p1), mirror(p0)),
        (mirror(p0), None, (length, high)),
    )
    clipped = []
    for first, middle, last in pieces:
        left, right = max(start, first[0]), min(end, last[0])
        if right-left <= 1e-9:
            continue
        if middle is None:
            clipped.append(((left, first[1]), None, (right, last[1])))
        else:
            def at(x):
                if abs(x-first[0]) < 1e-9:
                    return first
                if abs(x-last[0]) < 1e-9:
                    return last
                return (x, _arc_height(first, middle, last, x))
            clipped.append((at(left), at((left+right)/2), at(right)))
    return tuple(clipped)


def fits_bed(width, length, bed_x=S.PRINTER_BED_X,
             bed_y=S.PRINTER_BED_Y, margin=0.0):
    """Check a rectangular part against a bed, allowing a 90-degree rotation."""
    if min(width, length, bed_x, bed_y) <= 0 or margin < 0:
        raise ValueError("Part, bed, and margin dimensions must be valid")
    usable_x, usable_y = bed_x-2*margin, bed_y-2*margin
    return (
        width <= usable_x and length <= usable_y
        or length <= usable_x and width <= usable_y
    )


def static_clearance_summary():
    """Return reviewable calculated dimensions without claiming CAD validation."""
    layer_top = 2*S.LAYER_PITCH+S.DEPTH
    return {
        "overall_height": S.DEPTH,
        "usable_panel_height": S.PANEL_HEIGHT,
        "bottle_vertical_clearance": (
            S.PANEL_HEIGHT-S.ASSUMED_MAX_BOTTLE_DIAMETER
        ),
        "tote_width_interference": S.LAYER_WIDTH-S.TOTE_WIDTH,
        "base_fits_printer_bed": fits_bed(S.HALF_LENGTH, S.LAYER_WIDTH),
        "end_panel_fits_printer_bed": fits_bed(
            S.LAYER_WIDTH-2*S.CORNER_COLUMN_LENGTH, S.PANEL_HEIGHT
        ),
        "three_layer_top_z": layer_top,
        "tote_lid_clearance": S.TOTE_HEIGHT-layer_top,
        "required_lid_reserve": S.RESERVED_LID_CLEARANCE,
        "lid_reserve_met": (
            S.TOTE_HEIGHT-layer_top >= S.RESERVED_LID_CLEARANCE
        ),
    }
