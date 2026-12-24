"""Pure geometry for the raised longitudinal-divider transition."""

import math


def transition_arc_points(start_x, top_z, bottom_z, length):
    """Return two tangent circular arcs joining horizontal end elevations."""
    rise = top_z - bottom_z
    if rise <= 0 or length <= 0:
        raise ValueError("Raised divider requires positive rise and transition length")
    a = length / 2
    b = -rise / 2
    radius = (a*a + b*b) / (2*b)
    angle = 2*math.atan2(b, a)
    mid_x = radius*math.sin(angle/2)
    mid_z = radius*(1-math.cos(angle/2))
    return (
        (start_x, top_z),
        (start_x+mid_x, top_z+mid_z),
        (start_x+a, top_z+b),
        (start_x+length-mid_x, bottom_z-mid_z),
        (start_x+length, bottom_z),
    )
