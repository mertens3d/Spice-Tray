"""Independent joint-fit test pieces."""

from dataclasses import dataclass

from .. import config as S
from . import modular

@dataclass(frozen=True)
class RectCoupon:
    slot_width: float
    slot_length: float
    depth: float
    clearance: float
    socket_depth: float = None
    insert_depth: float = None

def _coupon_pair(model, name, x, sizing):
    slot_width, slot_length = sizing.slot_width, sizing.slot_length
    depth, clearance = sizing.depth, sizing.clearance
    socket_depth, insert_depth = sizing.socket_depth, sizing.insert_depth
    y = S.LAYER_WIDTH+20

    def receiver():
        sketch = model.rect(0, 0, 24, 20, 0)
        body = model.extrude(sketch, depth,
                             model.ops.NewBodyFeatureOperation).bodies.item(0)
        modular._cut_rectangles(
            model, [((24-slot_length-2*clearance)/2,
                     (20-slot_width-2*clearance)/2,
                     slot_length+2*clearance, slot_width+2*clearance)],
            -(socket_depth if socket_depth is not None else depth),
            [body], sketch_z=depth)

    def peg():
        plate_width = max(10, slot_length+2)
        plate_height = max(8, slot_width+2)
        height = insert_depth if insert_depth is not None else depth
        top = 2+height
        blank = model.rect(0, 0, plate_width, plate_height, 0)
        body = model.extrude(
            blank, top, model.ops.NewBodyFeatureOperation).bodies.item(0)
        cuts = (
            (-1, -1, 2, plate_height+2),
            (1+slot_length, -1, plate_width-slot_length, plate_height+2),
            (1, -1, slot_length, 2),
            (1, 1+slot_width, slot_length, plate_height-slot_width),
        )
        for rectangle in cuts:
            modular._cut_rectangles(model, [rectangle], -height, [body], sketch_z=top)

    modular._panel_occurrence(model, name+" receiver", x, y, 0, None, receiver)
    modular._panel_occurrence(model, name+" insert", x, y+25, 0, None, peg)

def _coupon_butterfly(model, x):
    y = S.LAYER_WIDTH+20

    def receiver():
        sketch = model.rect(0, 0, 24, 20, 0)
        body = model.extrude(sketch, S.FLOOR_THICKNESS,
                             model.ops.NewBodyFeatureOperation).bodies.item(0)
        modular._cut_butterflies(model, [(12, 10)], S.FLOOR_THICKNESS,
                                -S.FLOOR_THICKNESS, body)

    modular._panel_occurrence(model, "Butterfly coupon receiver",
                              x, y, 0, None, receiver)
    modular._butterfly_key(model, "Butterfly coupon insert",
                           x+12, y+35, 0, S.FLOOR_THICKNESS)

@dataclass(frozen=True)
class WallCoupon:
    thickness: float
    additions: tuple
    center_height: float
    outline: tuple
    clearance: float
    web: float
    blend_radius: float

def _coupon_wall_butterfly(model, name, x, sizing):
    thickness, additions = sizing.thickness, sizing.additions
    center_height, outline = sizing.center_height, sizing.outline
    clearance, web, blend_radius = sizing.clearance, sizing.web, sizing.blend_radius
    y = S.LAYER_WIDTH+20
    sections = ((0, 20), (20, 40))

    def panel(start, end):
        blank = model.rect(0, 0, end-start,
                           S.DIVIDER_PANEL_MAIN_TOP_Z-S.FLOOR_THICKNESS, 0)
        body = model.extrude(blank, thickness,
                             model.ops.NewBodyFeatureOperation).bodies.item(0)
        modular._butterfly_pads(model, body, start, end, sections, thickness,
                                additions, center_height, outline, clearance,
                                web, blend_radius)

    for index, (start, end) in enumerate(sections):
        modular._panel_occurrence(
            model, f"{name} coupon panel {index+1}", x+start, y, 0, None,
            lambda start=start, end=end: panel(start, end))
    lower = sum(extra for extra in additions if extra < 0)
    total = thickness+sum(abs(extra) for extra in additions)
    modular._butterfly_key(model, f"{name} coupon key", x+20, y+center_height,
                           lower, total, outline=outline)

def build(model):
    _coupon_pair(model, "Finger coupon", 0, RectCoupon(S.PANEL_THICKNESS,
                 S.PANEL_FINGER_WIDTH, S.PANEL_FINGER_DEPTH,
                 S.FINGER_SLOT_CLEARANCE))
    _coupon_pair(model, "End tenon coupon", 32, RectCoupon(S.DIVIDER_PANEL_THICKNESS,
                 S.DIVIDER_END_TENON_HEIGHT, S.END_PANEL_THICKNESS,
                 S.DIVIDER_END_TENON_CLEARANCE, insert_depth=S.END_PANEL_THICKNESS-S.DIVIDER_END_TENON_RECESS))
    _coupon_pair(model, "Corner coupon", 64, RectCoupon(S.CORNER_KEY_SIZE,
                 S.CORNER_KEY_SIZE, S.FLOOR_THICKNESS, S.CORNER_KEY_CLEARANCE,
                 S.CORNER_KEY_DEPTH+S.CORNER_KEY_CLEARANCE, S.CORNER_KEY_DEPTH))
    _coupon_butterfly(model, 96)
    _coupon_wall_butterfly(
        model, "Sidewall butterfly", 128, WallCoupon(S.PANEL_THICKNESS,
        (-(S.SIDE_BUTTERFLY_TOTAL_THICKNESS-S.PANEL_THICKNESS),),
        S.SIDE_BUTTERFLY_CENTER_HEIGHT, S.SIDE_BUTTERFLY_OUTLINE,
        S.SIDE_BUTTERFLY_CLEARANCE, S.SIDE_BUTTERFLY_MIN_WEB,
        S.SIDE_BUTTERFLY_BLEND_RADIUS))
    extra = S.DIVIDER_BUTTERFLY_TOTAL_THICKNESS-S.DIVIDER_PANEL_THICKNESS
    _coupon_wall_butterfly(
        model, "Swim lane butterfly", 180, WallCoupon(S.DIVIDER_PANEL_THICKNESS,
        (extra,), S.DIVIDER_BUTTERFLY_CENTER_HEIGHT,
        S.DIVIDER_BUTTERFLY_OUTLINE, S.DIVIDER_BUTTERFLY_CLEARANCE,
        S.DIVIDER_BUTTERFLY_MIN_WEB, S.DIVIDER_BUTTERFLY_BLEND_RADIUS))

