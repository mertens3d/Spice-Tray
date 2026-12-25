"""Independent V14.2 component-group builders."""

import math
import adsk.core

from .. import config as S
from ..geometry.modular import panel_segments
from . import layer, modular, names


def _half_group(model, name):
    return modular._component(model.root, name)


def _in_component(model, occurrence, callback):
    previous = model.root
    model.root = occurrence.component
    try:
        return callback()
    finally:
        model.root = previous


def _side_sections():
    return panel_segments(
        S.CORNER_COLUMN_LENGTH, S.ASSEMBLED_LENGTH-S.CORNER_COLUMN_LENGTH,
        fractions=S.SIDE_PANEL_SECTION_FRACTIONS,
    )


def _divider_sections():
    start = S.HALF_END_WALL+S.END_RECEIVER_LOCAL_THICKNESS
    return panel_segments(start, S.ASSEMBLED_LENGTH-start,
                          fractions=S.DIVIDER_PANEL_SECTION_FRACTIONS)


def floor(model):
    primary = _half_group(model, names.PRIMARY)
    base = _in_component(model, primary, lambda: modular._build_base(model))
    mirrored = _half_group(model, names.MIRRORED)
    mirrored.component.occurrences.addExistingComponent(
        base.component, layer.transform(S.ASSEMBLED_LENGTH, S.LAYER_WIDTH, 0,
                                        math.pi))


def columns(model):
    primary = _half_group(model, names.PRIMARY)

    def build_primary():
        keys = modular.corner_key_rectangles()
        for index, y in enumerate((0, S.LAYER_WIDTH-S.CORNER_COLUMN_WIDTH)):
            feature = modular._corner_column(
                model, 0, y, model.ops.NewBodyFeatureOperation)
            body = feature.bodies.item(0)
            modular._corner_cove(model, y)
            rectangles = [
                rect for rect in modular._corner_receiver_rectangles()
                if rect[1] < y+S.CORNER_COLUMN_WIDTH and rect[1]+rect[3] > y
            ]
            modular._cut_rectangles(model, rectangles, S.CORNER_COLUMN_HEIGHT,
                                    [body], sketch_z=S.FLOOR_THICKNESS)
            key_x, key_y, key_width, key_height = keys[index]
            key = model.rect(key_x, key_y, key_width, key_height,
                             S.FLOOR_THICKNESS+0.05)
            model.extrude(key, -S.CORNER_KEY_DEPTH-0.05,
                          model.ops.JoinFeatureOperation)

    _in_component(model, primary, build_primary)
    mirrored = _half_group(model, names.MIRRORED)
    mirrored.component.occurrences.addExistingComponent(
        primary.component,
        layer.transform(S.ASSEMBLED_LENGTH, S.LAYER_WIDTH, 0, math.pi))


def sidewalls(model):
    sections = _side_sections()
    for label, section in ((names.PRIMARY, sections[0]),
                           (names.MIRRORED, sections[-1])):
        group = _half_group(model, label)
        _in_component(model, group, lambda: [
            modular._side_panel(model, *section, side, S.SHOW_EXPLODED)
            for side in ("near", "far")
        ])


def end_walls(model):
    primary = _half_group(model, names.PRIMARY)
    _in_component(model, primary, lambda: modular._end_panel(model, S.SHOW_EXPLODED))
    mirrored = _half_group(model, names.MIRRORED)

    def build_mirrored():
        rotation = adsk.core.Matrix3D.create()
        axis = adsk.core.Vector3D.create(1, -1, -1)
        axis.normalize()
        rotation.setToRotation(2*math.pi/3, axis, adsk.core.Point3D.create(0, 0, 0))
        modular._panel_occurrence(
            model, "Opposite end wall panel",
            S.ASSEMBLED_LENGTH+(8 if S.SHOW_EXPLODED else 0),
            S.LAYER_WIDTH-S.CORNER_COLUMN_LENGTH,
            S.FLOOR_THICKNESS+(8 if S.SHOW_EXPLODED else 0), rotation,
            lambda: modular._end_panel_body(model),
        )

    _in_component(model, mirrored, build_mirrored)


def dividers(model):
    sections = _divider_sections()
    for label, section in ((names.PRIMARY, sections[0]),
                           (names.MIRRORED, sections[-1])):
        group = _half_group(model, label)
        _in_component(model, group, lambda: [
            modular._divider_panel(model, *section, index, S.SHOW_EXPLODED)
            for index in range(S.SWIM_LANE_COUNT-1)
        ])


def bridges(model):
    side = _side_sections()[1]
    divider = _divider_sections()[1]
    for side_name in ("near", "far"):
        modular._side_panel(model, *side, side_name, S.SHOW_EXPLODED)
    for index in range(S.SWIM_LANE_COUNT-1):
        modular._divider_panel(model, *divider, index, S.SHOW_EXPLODED)


def _coupon_pair(model, name, x, slot_width, slot_length, depth, clearance,
                 socket_depth=None, insert_depth=None):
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


def _coupon_wall_butterfly(model, name, x, thickness, additions, center_height,
                           outline, clearance, web, blend_radius):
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


def hardware(model):
    floor_keys = _half_group(model, names.FLOOR_BUTTERFLY_KEYS)

    def build_floor_keys():
        for index, y in enumerate(layer.swim_lane_centers(), 1):
            modular._butterfly_key(
                model, f"Floor butterfly key {index}", S.HALF_LENGTH, y,
                8 if S.SHOW_EXPLODED else 0, S.FLOOR_THICKNESS)

    _in_component(model, floor_keys, build_floor_keys)
    side_keys = _half_group(model, names.SIDEWALL_BUTTERFLY_KEYS)

    def build_side_keys():
        for joint_index, (_, joint) in enumerate(_side_sections()[:-1], 1):
            for side in ("near", "far"):
                y = (S.PANEL_THICKNESS if side == "near" else
                     S.LAYER_WIDTH+S.SIDE_BUTTERFLY_TOTAL_THICKNESS-S.PANEL_THICKNESS)
                if S.SHOW_EXPLODED:
                    y += -8 if side == "near" else 8
                modular._butterfly_key(
                    model, f"Side butterfly key {joint_index} {side}",
                    joint, y,
                    S.FLOOR_THICKNESS+S.SIDE_BUTTERFLY_CENTER_HEIGHT
                    +(8 if S.SHOW_EXPLODED else 0),
                    S.SIDE_BUTTERFLY_TOTAL_THICKNESS, modular._rotation_x(math.pi/2),
                    S.SIDE_BUTTERFLY_OUTLINE)

    _in_component(model, side_keys, build_side_keys)
    divider_keys = _half_group(model, names.DIVIDER_BUTTERFLY_KEYS)

    def build_divider_keys():
        for joint_index, (_, joint) in enumerate(_divider_sections()[:-1], 1):
            for index, center in enumerate(layer.interior_divider_centers(), 1):
                y = center+S.DIVIDER_BUTTERFLY_TOTAL_THICKNESS/2
                if S.SHOW_EXPLODED:
                    y += 6 if (index-1) % 2 == 0 else -6
                modular._butterfly_key(
                    model, f"Swim lane butterfly key {joint_index}-{index}",
                    joint, y, S.FLOOR_THICKNESS+S.DIVIDER_BUTTERFLY_CENTER_HEIGHT
                    +(8 if S.SHOW_EXPLODED else 0),
                    S.DIVIDER_BUTTERFLY_TOTAL_THICKNESS,
                    modular._rotation_x(math.pi/2), S.DIVIDER_BUTTERFLY_OUTLINE)

    _in_component(model, divider_keys, build_divider_keys)
    coupons = _half_group(model, names.JOINT_TEST_COUPONS)
    coupons.isLightBulbOn = True

    def build_coupons():
        _coupon_pair(model, "Finger coupon", 0, S.PANEL_THICKNESS,
                     S.PANEL_FINGER_WIDTH, S.PANEL_FINGER_DEPTH,
                     S.FINGER_SLOT_CLEARANCE)
        _coupon_pair(model, "Sliding coupon", 32, S.DIVIDER_PANEL_THICKNESS,
                     12, 4, S.DIVIDER_RECEIVER_CLEARANCE_PER_SIDE)
        _coupon_pair(model, "Corner coupon", 64, S.CORNER_KEY_SIZE,
                     S.CORNER_KEY_SIZE, S.FLOOR_THICKNESS, S.CORNER_KEY_CLEARANCE,
                     S.CORNER_KEY_DEPTH+S.CORNER_KEY_CLEARANCE, S.CORNER_KEY_DEPTH)
        _coupon_butterfly(model, 96)
        _coupon_wall_butterfly(
            model, "Sidewall butterfly", 128, S.PANEL_THICKNESS,
            (S.SIDE_BUTTERFLY_TOTAL_THICKNESS-S.PANEL_THICKNESS,),
            S.SIDE_BUTTERFLY_CENTER_HEIGHT, S.SIDE_BUTTERFLY_OUTLINE,
            S.SIDE_BUTTERFLY_CLEARANCE, S.SIDE_BUTTERFLY_MIN_WEB,
            S.SIDE_BUTTERFLY_BLEND_RADIUS)
        extra = (S.DIVIDER_BUTTERFLY_TOTAL_THICKNESS-S.DIVIDER_PANEL_THICKNESS)/2
        _coupon_wall_butterfly(
            model, "Swim lane butterfly", 180, S.DIVIDER_PANEL_THICKNESS,
            (extra, -extra), S.DIVIDER_BUTTERFLY_CENTER_HEIGHT,
            S.DIVIDER_BUTTERFLY_OUTLINE, S.DIVIDER_BUTTERFLY_CLEARANCE,
            S.DIVIDER_BUTTERFLY_MIN_WEB, S.DIVIDER_BUTTERFLY_BLEND_RADIUS)

    _in_component(model, coupons, build_coupons)
    coupons.isLightBulbOn = False


BUILDERS = {
    names.FLOOR: floor,
    names.COLUMNS: columns,
    names.SIDEWALLS: sidewalls,
    names.END_WALLS: end_walls,
    names.DIVIDERS: dividers,
    names.BRIDGES: bridges,
    names.HARDWARE: hardware,
    names.BOTTLES: modular._bottles,
    names.TOTE: modular._tote,
}
