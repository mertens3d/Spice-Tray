"""Centered, deterministic Voronoi openings bounded by protected floor lanes."""

import math
import random

from .. import config as S
from .modular import foundation_profile, voronoi_openings
from .rounded_cells import rounded_polygon

def _outer_foundation(thickness, radius, shoulder):
    receiver = thickness+2*S.FINGER_SLOT_CLEARANCE
    return thickness/2+foundation_profile(receiver, shoulder, radius)[2]

def _longitudinal_margin():
    end = _outer_foundation(S.END_PANEL_THICKNESS, S.END_FOUNDATION_RADIUS,
                            S.END_FOUNDATION_SHOULDER_WIDTH)
    key = S.FLOOR_BUTTERFLY_OUTLINE[0]/2+S.FLOOR_BUTTERFLY_CLEARANCE+S.FLOOR_BUTTERFLY_MIN_WEB
    return max(end, key, S.SEAM_BEAM_WIDTH, S.CORNER_COLUMN_LENGTH, S.CORNER_RADIUS,
               S.LAYER_WALL+S.PERIMETER_BASE_EXTENSION)

def protected_fields():
    """Rectangular opening fields contain no receiver, foundation or seam footprint."""
    margin = _longitudinal_margin()
    outside = max(_outer_foundation(S.PANEL_THICKNESS, S.FOUNDATION_RADIUS,
                                    S.FOUNDATION_SHOULDER_WIDTH),
                  S.LAYER_WALL+S.PERIMETER_BASE_EXTENSION)
    half_divider = foundation_profile(S.FOUNDATION_DIVIDER_RECEIVER_WIDTH)[2]
    pitch = S.SWIM_LANE_CLEAR_WIDTH+S.INTERIOR_DIVIDER_THICKNESS
    centers = tuple(S.LAYER_WALL+i*pitch-S.INTERIOR_DIVIDER_THICKNESS/2
                    for i in range(1, S.SWIM_LANE_COUNT))
    lower = (outside, *(c+half_divider for c in centers))
    upper = (*(c-half_divider for c in centers), S.LAYER_WIDTH-outside)
    fields = tuple((margin, lo, S.HALF_LENGTH-margin, hi)
                   for lo, hi in zip(lower, upper))
    if not fields or any(x1-x0 <= 2*S.RIB_WIDTH or y1-y0 <= 2*S.RIB_WIDTH
                         for x0, y0, x1, y1 in fields):
        raise ValueError("Protected floor foundations leave no usable Voronoi field")
    for first, last in zip(fields, reversed(fields)):
        if abs(first[1]+last[3]-S.LAYER_WIDTH) > 1e-7:
            raise ValueError("Floor fields must be symmetric about the width centerline")
    return fields

def _row_sites(bounds, row, counts, generator):
    x0, y0, x1, y1 = bounds
    columns, rows = counts
    common_columns = columns+(columns%2)
    dx, dy = (x1-x0)/common_columns, (y1-y0)/rows
    center = (x0+x1)/2
    sites = []
    for column in range((columns+1)//2):
        y = y0+(row+0.5+generator.uniform(-S.FLOOR_VORONOI_JITTER,
                                          S.FLOOR_VORONOI_JITTER))*dy
        if columns%2 and column == columns//2:
            sites.append((center, y))
        else:
            offset = column-(columns-1)/2
            x = center+(offset+generator.uniform(-S.FLOOR_VORONOI_JITTER,
                                                 S.FLOOR_VORONOI_JITTER))*dx
            sites.extend(((x, y), (2*center-x, y)))
    return sites

def centered_sites(bounds, seed):
    """Stagger odd/even site rows; preserve longitudinal mirror symmetry."""
    x0, y0, x1, y1 = bounds
    pitch = S.FLOOR_VORONOI_SITE_PITCH
    if pitch <= 0 or not 0 <= S.FLOOR_VORONOI_JITTER <= 0.25:
        raise ValueError("Invalid floor Voronoi pitch or jitter")
    columns = max(3, round((x1-x0)/pitch))
    columns += (columns+1)%2
    rows = max(2, round((y1-y0)/pitch))
    generator = random.Random(seed)
    return tuple(site for row in range(rows)
                 for site in _row_sites(bounds, row, (columns+row%2, rows), generator))

def _lane_cells(bounds, seed):
    sites = centered_sites(bounds, seed)
    cells = voronoi_openings(bounds, sites=sites, ligament=S.RIB_WIDTH,
                             inset_ratio=S.FLOOR_VORONOI_INSET_RATIO)
    if len(cells) != len(sites):
        raise ValueError("Voronoi generator lost a floor opening")
    return cells

def _reflect_y(polygon):
    return tuple((x, S.LAYER_WIDTH-y) for x, y in reversed(polygon))

def floor_cells():
    """Create full convex cells and mirror the two near lanes to the far side."""
    if S.RIB_WIDTH < S.FLOOR_VORONOI_MIN_RIB:
        raise ValueError(f"Voronoi floor ribs must be at least {S.FLOOR_VORONOI_MIN_RIB:g} mm")
    fields = protected_fields()
    if len(fields)%2:
        raise ValueError("Centered Voronoi floor requires an even number of swim lanes")
    near = []
    for index, field in enumerate(fields[:len(fields)//2]):
        near.extend(_lane_cells(field, S.FLOOR_VORONOI_SEED+index))
    return tuple(near)+tuple(_reflect_y(cell) for cell in reversed(near))

def rounded_floor_cells():
    """Each cell has the configured circular fillet; never cut a sharp/sliver opening."""
    cells = floor_cells()
    for polygon in cells:
        if max(math.dist(a, b) for a in polygon for b in polygon) > S.FLOOR_VORONOI_MAX_SPAN:
            raise ValueError("Voronoi floor opening exceeds the maximum supported span")
    return tuple(rounded_polygon(polygon, S.FLOOR_OPENING_CORNER_RADIUS)
                 for polygon in cells)
