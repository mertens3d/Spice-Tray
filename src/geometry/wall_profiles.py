"""Shared, tangent wall silhouettes and stacking-seat locations (mm)."""

from .. import config as S
from .dividers import transition_arc_points


def transition(x, initial, final, span):
    """Two tangent circular arcs between horizontal elevations."""
    if abs(initial-final) < 1e-8:
        return [((x, initial), None, (x+span, final))]
    if span < abs(initial-final):
        raise ValueError("Wall transition is too short for its height change")
    points = transition_arc_points(x, max(initial, final), min(initial, final), span)
    if initial < final:
        points = tuple((px, initial+final-py) for px, py in points)
    return [(points[0], points[1], points[2]), (points[2], points[3], points[4])]


def flat(start, end, height):
    return [((start, height), None, (end, height))] if end > start else []


def mirrored_profile(left, length):
    def mirror(point):
        return None if point is None else (length-point[0], point[1])
    return left + [(mirror(c), mirror(b), mirror(a)) for a,b,c in reversed(left)]


def center_profile(start, center, low, rise):
    if start > center-2*S.CENTER_SWEEP_LENGTH:
        raise ValueError("Insufficient room for the center crest")
    foot = center-S.CENTER_SWEEP_LENGTH
    return flat(start, foot, low) + transition(foot, low, low+rise, S.CENTER_SWEEP_LENGTH)


def height_at(profile, x):
    from .modular import _arc_height
    for a, b, c in profile:
        if a[0]-1e-7 <= x <= c[0]+1e-7:
            return a[1] if b is None else _arc_height(a,b,c,x)
    raise ValueError(f"Wall profile does not cover x={x:g}")


def clip_profile(profile, start, end):
    if start >= end:
        raise ValueError("Invalid clipped profile range")
    result = []
    for a,b,c in profile:
        x0, x1 = max(start,a[0]), min(end,c[0])
        if x1-x0 <= 1e-8:
            continue
        def at(x):
            return (x, height_at(((a,b,c),), x))
        result.append((at(x0), None if b is None else at((x0+x1)/2), at(x1)))
    if not result or abs(result[0][0][0]-start) > 1e-6 or abs(result[-1][2][0]-end)>1e-6:
        raise ValueError("Clipped wall profile is incomplete")
    return tuple(result)


def side_profile(start, end):
    length = S.ASSEMBLED_LENGTH
    corner = S.CORNER_COLUMN_HEIGHT
    high = S.PANEL_HEIGHT
    low = S.DIVIDER_PANEL_MAIN_TOP_Z-S.FLOOR_THICKNESS
    left = flat(0, S.CORNER_COLUMN_LENGTH, corner)
    left += transition(S.CORNER_COLUMN_LENGTH, corner, high,
                       S.SIDE_PEAK_START-S.CORNER_COLUMN_LENGTH)
    left += flat(S.SIDE_PEAK_START, S.SIDE_PEAK_END, high)
    left += transition(S.SIDE_PEAK_END, high, low, S.SIDE_SWOOP_TRANSITION)
    left += center_profile(S.SIDE_PEAK_END+S.SIDE_SWOOP_TRANSITION,
                           length/2, low, S.SIDE_CENTER_RISE)
    return clip_profile(mirrored_profile(left,length),start,end)


def end_profile(length):
    high = S.PANEL_HEIGHT
    low = S.END_PANEL_CENTER_TOP_Z-S.FLOOR_THICKNESS
    left = transition(0, S.CORNER_COLUMN_HEIGHT, high, S.END_PEAK_START)
    left += flat(S.END_PEAK_START, S.END_PEAK_END, high)
    left += transition(S.END_PEAK_END, high, low, S.END_DESCENT_LENGTH)
    left += flat(S.END_PEAK_END+S.END_DESCENT_LENGTH, length/2, low)
    return tuple(mirrored_profile(left,length))


def divider_profile(start, end, divider_y):
    length = S.ASSEMBLED_LENGTH
    origin = S.DIVIDER_PANEL_START
    low = S.DIVIDER_PANEL_MAIN_TOP_Z-S.FLOOR_THICKNESS
    terminal = height_at(end_profile(S.LAYER_WIDTH-2*S.CORNER_COLUMN_LENGTH),
                         divider_y-S.CORNER_COLUMN_LENGTH)
    crest = min(S.DIVIDER_CREST_TOP_Z-S.FLOOR_THICKNESS, terminal+S.DIVIDER_CREST_RISE)
    if terminal > crest:
        raise ValueError("Divider end exceeds its allowable crest")
    rise, fall = S.DIVIDER_CREST_DISTANCE, S.DIVIDER_DESCENT_LENGTH
    left = transition(origin, terminal, crest, rise)
    left += transition(origin+rise, crest, low, fall)
    left += center_profile(origin+rise+fall, length/2, low, S.DIVIDER_CENTER_RISE)
    return clip_profile(mirrored_profile(left,length),start,end)
