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


def hardware(model):
    # Hardware remains deferred; the group is present for the assembly hierarchy.
    return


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
