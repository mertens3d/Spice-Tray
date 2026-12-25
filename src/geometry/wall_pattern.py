"""Deterministic circular wall patterns and their clearance checks."""
import math
from .. import config as S


def validate_circles(circles, xmin, xmax, zmin, zmax, ligament):
    """Reject circles outside the protected field or too close to each other."""
    for i, (x,z,r) in enumerate(circles):
        if r <= 0 or x-r < xmin-1e-8 or x+r > xmax+1e-8 or z-r < zmin-1e-8 or z+r > zmax+1e-8:
            raise ValueError(f"Perforation {i+1} breaches its protected field")
        for ox,oz,other_radius in circles[:i]:
            if math.hypot(x-ox,z-oz) < r+other_radius+ligament-1e-8:
                raise ValueError(f"Perforation {i+1} has insufficient ligament")
    return circles


def side_circles():
    circles = list(S.SIDE_CIRCLES)
    validate_circles(circles, S.CORNER_POST_LENGTH,
                            S.HALF_LENGTH-S.CORNER_POST_LENGTH,
                            S.RIB_DEPTH+S.DIVIDER_BASE_FILLET_RADIUS+S.STRUCTURAL_OPENING_MARGIN,
                            S.DEPTH-S.TOP_RAIL-S.STRUCTURAL_OPENING_MARGIN,
                            S.WALL_OPENING_LIGAMENT)
    left = S.STRAP_SLOT_CENTER_X-S.STRAP_REINFORCEMENT_WIDTH/2
    right = S.STRAP_SLOT_CENTER_X+S.STRAP_REINFORCEMENT_WIDTH/2
    for x,z,r in circles:
        dx = max(left-x,0,x-right)
        dz = max(S.STRAP_REINFORCEMENT_BOTTOM-z,0,z-S.DEPTH)
        if math.hypot(dx,dz) < r+S.WALL_OPENING_LIGAMENT-1e-8:
            raise ValueError("Side perforation intersects the protected strap reinforcement")
    return circles


def end_circles():
    circles = []
    for i, pattern in enumerate(S.END_CIRCLES):
        left = S.LAYER_WALL+i*(S.SWIM_LANE_CLEAR_WIDTH+S.INTERIOR_DIVIDER_THICKNESS)
        center = left+S.SWIM_LANE_CLEAR_WIDTH/2
        lane = [(center+offset,z,r) for offset,z,r in pattern]
        low = max(left+S.WALL_OPENING_LIGAMENT,S.CORNER_POST_LENGTH)
        high = min(left+S.SWIM_LANE_CLEAR_WIDTH-S.WALL_OPENING_LIGAMENT,
                   S.LAYER_WIDTH-S.CORNER_POST_LENGTH)
        circles.extend(validate_circles(lane,low,high,
                       S.RIB_DEPTH+S.DIVIDER_BASE_FILLET_RADIUS+S.STRUCTURAL_OPENING_MARGIN,
                       S.DEPTH-S.TOP_RAIL-S.STRUCTURAL_OPENING_MARGIN,
                       S.WALL_OPENING_LIGAMENT))
    return circles


def divider_circles():
    start = S.HALF_END_WALL+S.RAISED_END_FLAT_LENGTH+S.RAISED_END_TRANSITION_LENGTH
    end = S.HALF_LENGTH-S.SEAM_BEAM_WIDTH
    circles = list(S.DIVIDER_CIRCLES)
    return validate_circles(circles,start+S.STRUCTURAL_OPENING_MARGIN,
                            end-S.STRUCTURAL_OPENING_MARGIN,
                            S.RIB_DEPTH+S.DIVIDER_BASE_FILLET_RADIUS+S.STRUCTURAL_OPENING_MARGIN,
                            S.RIB_DEPTH+S.INTERIOR_DIVIDER_HEIGHT-S.DIVIDER_TOP_RAIL_HEIGHT,
                            S.WALL_OPENING_LIGAMENT)
