"""Pure geometry for clipping both diamond-rib families to the floor field."""

import math


def opening_centers(length, width, rib_width, opening):
    """Yield every diamond cell intersecting the rectangular half footprint."""
    if min(length, width, rib_width, opening) <= 0:
        raise ValueError("Floor dimensions must be positive")
    pitch = (rib_width+opening)*math.sqrt(2)
    half_diagonal = opening/math.sqrt(2)
    extent = math.ceil((length+width)/pitch)+1
    for i in range(-extent,extent+1):
        for j in range(-extent,extent+1):
            u, v = (i+0.5)*pitch, (j+0.5)*pitch
            x, y = length/2+(u+v)/2, width/2+(u-v)/2
            if (-half_diagonal < x < length+half_diagonal and
                    -half_diagonal < y < width+half_diagonal):
                yield x,y


def rounded_diamond_corners(x, y, opening, radius):
    """Return tangent and mid-arc points for a square opening with rounded corners."""
    if opening <= 0 or not 0 < radius < opening/2:
        raise ValueError("Invalid rounded diamond dimensions")
    half = opening/math.sqrt(2)
    vertices = [(x-half,y),(x,y-half),(x+half,y),(x,y+half)]
    corners = []
    for i, vertex in enumerate(vertices):
        previous, following = vertices[i-1],vertices[(i+1)%4]
        a = tuple(vertex[k]+radius*(previous[k]-vertex[k])/opening for k in (0,1))
        b = tuple(vertex[k]+radius*(following[k]-vertex[k])/opening for k in (0,1))
        mid = tuple(vertex[k]+(math.sqrt(2)-1)*radius*((x,y)[k]-vertex[k])/half
                    for k in (0,1))
        corners.append((a,mid,b))
    return corners


def clip_polygon(polygon, axis, boundary, keep_greater):
    """Clip a polygon to one side of an axis-aligned boundary."""
    result = []
    if not polygon:
        return result
    for start, end in zip(polygon, polygon[1:] + polygon[:1]):
        a = start[axis] - boundary
        b = end[axis] - boundary
        inside_a = a >= 0 if keep_greater else a <= 0
        inside_b = b >= 0 if keep_greater else b <= 0
        if inside_a != inside_b:
            fraction = a / (a - b)
            result.append(tuple(start[i] + fraction * (end[i] - start[i]) for i in (0, 1)))
        if inside_b:
            result.append(end)
    return result


def rib_polygons(x0, x1, y0, y1, width, opening, center=None):
    """Yield the clipped footprint of every intersecting +/-45 degree rib."""
    if x0 >= x1 or y0 >= y1 or width <= 0 or opening <= 0:
        raise ValueError("Floor field and rib dimensions must be positive")
    pitch = (width + opening) * math.sqrt(2)
    half_band = width / math.sqrt(2)
    if center is None:
        center = ((x0 + x1) / 2, (y0 + y1) / 2)
    corners = ((x0, y0), (x0, y1), (x1, y0), (x1, y1))
    for slope in (1, -1):
        # A rib consists of points with constant x - slope*y.
        values = [x - slope*y for x, y in corners]
        phase = center[0] - slope*center[1]
        first = math.ceil((min(values) - half_band - phase) / pitch)
        last = math.floor((max(values) + half_band - phase) / pitch)
        for index in range(first, last + 1):
            c = phase + index*pitch
            # Start with a rectangle whose long direction follows the rib.
            span = (x1 - x0) + (y1 - y0) + pitch
            p = (c / 2, -slope*c / 2)
            along = (span / math.sqrt(2), slope*span / math.sqrt(2))
            normal = (half_band / 2, -slope*half_band / 2)
            polygon = [
                (p[0] - along[0] - normal[0], p[1] - along[1] - normal[1]),
                (p[0] + along[0] - normal[0], p[1] + along[1] - normal[1]),
                (p[0] + along[0] + normal[0], p[1] + along[1] + normal[1]),
                (p[0] - along[0] + normal[0], p[1] - along[1] + normal[1]),
            ]
            for axis, boundary, greater in ((0, x0, True), (0, x1, False),
                                            (1, y0, True), (1, y1, False)):
                polygon = clip_polygon(polygon, axis, boundary, greater)
            if len(polygon) >= 3:
                area = abs(sum(a[0]*b[1] - b[0]*a[1]
                               for a, b in zip(polygon, polygon[1:] + polygon[:1]))) / 2
                if area > 1e-8:
                    yield slope, index, polygon


def estimate_open_area(length, width, corner_radius, wall, seam_width,
                       divider_centers, divider_base_width, side_base_width,
                       rib_width, opening, sample_step=0.25, end_base_width=0):
    """Estimate underside through-openings including protected solid regions."""
    if sample_step <= 0:
        raise ValueError("sample_step must be positive")
    pitch = (rib_width + opening)*math.sqrt(2)
    half_band = rib_width/math.sqrt(2)
    cx, cy = length/2, width/2
    footprint_samples = open_samples = 0
    for ix in range(math.ceil(length/sample_step)):
        x = (ix+0.5)*sample_step
        if x >= length:
            continue
        for iy in range(math.ceil(width/sample_step)):
            y = (iy+0.5)*sample_step
            if y >= width:
                continue
            in_corner = x < corner_radius and (y < corner_radius or y > width-corner_radius)
            center_y = corner_radius if y < corner_radius else width-corner_radius
            if in_corner and (x-corner_radius)**2 + (y-center_y)**2 > corner_radius**2:
                continue
            footprint_samples += 1
            cavity = x >= wall and wall <= y <= width-wall
            if cavity and in_corner:
                cavity = ((x-corner_radius)**2 + (y-center_y)**2 <=
                          (corner_radius-wall)**2)
            inset = wall+end_base_width
            inner_radius = corner_radius-inset
            corner_base = (end_base_width > 0 and in_corner and inner_radius >= 0 and
                           (x-corner_radius)**2 + (y-center_y)**2 > inner_radius**2)
            protected = (not cavity or x >= length-seam_width or x <= inset or corner_base or
                         (x >= corner_radius and
                          (y <= wall+side_base_width or y >= width-wall-side_base_width)) or
                         any(abs(y-c) <= divider_base_width/2 for c in divider_centers))
            if protected:
                continue
            covered = False
            for slope in (-1, 1):
                value = (x-cx)-slope*(y-cy)
                if abs(value-round(value/pitch)*pitch) <= half_band:
                    covered = True
                    break
            if not covered:
                open_samples += 1
    cell_area = sample_step*sample_step
    return {
        "footprint_mm2": footprint_samples*cell_area,
        "open_area_mm2": open_samples*cell_area,
        "open_percentage": 100*open_samples/footprint_samples,
        "sample_step_mm": sample_step,
    }
