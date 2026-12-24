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
    circles = [(S.HALF_LENGTH/2+x,z,r) for x,z,r in S.SIDE_CIRCLES]
    return validate_circles(circles, S.CORNER_POST_LENGTH,
                            S.HALF_LENGTH-S.CORNER_POST_LENGTH,
                            S.RIB_DEPTH+S.DIVIDER_BASE_FILLET_RADIUS+S.WALL_OPENING_LIGAMENT,
                            S.DEPTH-S.TOP_RAIL-S.WALL_OPENING_LIGAMENT,
                            S.WALL_OPENING_LIGAMENT)


def end_circles():
    circles = []
    center_z = (S.RIB_DEPTH+S.DIVIDER_BASE_FILLET_RADIUS+S.DEPTH-S.TOP_RAIL)/2
    for i, radii in enumerate(S.END_CIRCLE_RADII):
        left = S.LAYER_WALL+i*(S.SWIM_LANE_CLEAR_WIDTH+S.INTERIOR_DIVIDER_THICKNESS)
        center = left+S.SWIM_LANE_CLEAR_WIDTH/2
        lane = [(center+offset,center_z,r) for offset,r in zip(S.END_CIRCLE_OFFSETS,radii)]
        low = max(left+S.WALL_OPENING_LIGAMENT,S.CORNER_POST_LENGTH)
        high = min(left+S.SWIM_LANE_CLEAR_WIDTH-S.WALL_OPENING_LIGAMENT,
                   S.LAYER_WIDTH-S.CORNER_POST_LENGTH)
        circles.extend(validate_circles(lane,low,high,
                       S.RIB_DEPTH+S.DIVIDER_BASE_FILLET_RADIUS+S.WALL_OPENING_LIGAMENT,
                       S.DEPTH-S.TOP_RAIL-S.WALL_OPENING_LIGAMENT,
                       S.WALL_OPENING_LIGAMENT))
    return circles


def divider_circles():
    start = S.HALF_END_WALL+S.RAISED_END_FLAT_LENGTH+S.RAISED_END_TRANSITION_LENGTH
    end = S.HALF_LENGTH-S.SEAM_BEAM_WIDTH
    center = (start+end)/2
    circles = [(center+x,z,r) for x,z,r in S.DIVIDER_CIRCLES]
    return validate_circles(circles,start+S.WALL_OPENING_LIGAMENT,
                            end-S.WALL_OPENING_LIGAMENT,
                            S.RIB_DEPTH+S.DIVIDER_BASE_FILLET_RADIUS+S.WALL_OPENING_LIGAMENT,
                            S.RIB_DEPTH+S.INTERIOR_DIVIDER_HEIGHT-S.DIVIDER_TOP_RAIL_HEIGHT,
                            S.WALL_OPENING_LIGAMENT)
