"""Matching divider end tenons and flat end-wall through mortises."""

from .. import config as S


def tenon_intervals():
    half = S.DIVIDER_END_TENON_HEIGHT/2
    result = tuple((center-half, center+half) for center in S.DIVIDER_END_TENON_CENTERS)
    if result[0][0] <= S.END_FOUNDATION_RADIUS:
        raise ValueError("Divider tenon intersects the base cove")
    return result


def tenon_depth():
    return S.END_PANEL_THICKNESS-S.DIVIDER_END_TENON_RECESS


def mortises(center):
    """Local end-wall (x, y, width, height, radius); per-side fit clearance."""
    gap = S.DIVIDER_END_TENON_CLEARANCE
    width = S.DIVIDER_PANEL_THICKNESS+2*gap
    radius = S.DIVIDER_END_TENON_RADIUS+gap
    return tuple((center-width/2, low-gap, width, high-low+2*gap, radius)
                 for low,high in tenon_intervals())
