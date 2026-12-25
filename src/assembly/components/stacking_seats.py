"""One-sided, blended stacking shelves with horizontal bearing lands."""

from ... import config as S


def end_seat(model, start, end):
    """Loft an inward land, retaining the exterior face for flat printing."""
    top = S.PANEL_HEIGHT
    base = S.END_PANEL_THICKNESS
    extra = S.STACK_SEAT_EXTRA
    sections = (
        (start, top-S.STACK_SEAT_BLEND_HEIGHT, end-start,
         S.STACK_SEAT_BLEND_HEIGHT, base-0.05),
        (start+1, top-5, end-start-2, 5, base+extra/2),
        (start+2, top-3, end-start-4, 3, base+extra),
    )
    if end-start <= 4:
        raise ValueError("Stacking seat width is too small")
    if not model.loft(sections, model.ops.JoinFeatureOperation):
        raise RuntimeError("Could not join the endwall stacking seat")
