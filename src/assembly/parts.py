"""Printable structural groups: one build per master, true mirrors for handed parts."""

import math

from .. import config as S
from ..geometry.modular import divider_organic_profile, panel_segments
from . import layer, modular, names, reuse

def side_sections():
    return panel_segments(
        S.CORNER_COLUMN_LENGTH, S.ASSEMBLED_LENGTH-S.CORNER_COLUMN_LENGTH,
        fractions=S.SIDE_PANEL_SECTION_FRACTIONS)

def divider_sections():
    start = S.DIVIDER_PANEL_START
    return panel_segments(start, S.ASSEMBLED_LENGTH-start,
                          fractions=S.DIVIDER_PANEL_SECTION_FRACTIONS)

def _symmetric_sections(sections):
    if len(sections) != 3 or any(
            abs(a+b-S.ASSEMBLED_LENGTH) > 1e-7
            for first, last in zip(sections, reversed(sections))
            for a, b in zip(first, reversed(last))):
        raise ValueError("Component reuse requires three symmetric panel sections")
    return sections

def floor(model):
    primary = reuse.group(model, names.PRIMARY)
    base = reuse.in_component(model, primary, lambda: _name(
        modular._build_base(model), "Floor half (2 per layer)"))
    mirrored = reuse.group(model, names.MIRRORED)
    reuse.in_component(model, mirrored, lambda: reuse.instance(
        model, base, (S.ASSEMBLED_LENGTH, S.LAYER_WIDTH, 0),
        layer.transform(angle=math.pi)))

def _corner_body(model):
    feature = modular._corner_column(model, 0, 0, model.ops.NewBodyFeatureOperation)
    body = feature.bodies.item(0)
    modular._corner_cove(model, 0)
    rectangles = [rect for rect in modular._corner_receiver_rectangles()
                  if rect[1] < S.CORNER_COLUMN_WIDTH and rect[1]+rect[3] > 0]
    modular._cut_rectangles(model, rectangles, S.CORNER_COLUMN_HEIGHT,
                            [body], sketch_z=S.FLOOR_THICKNESS)
    modular.corner_receiver_reveal(model, body)
    x, y, width, height = modular.corner_key_rectangles()[0]
    key = model.rect(x, y, width, height, S.FLOOR_THICKNESS+0.05)
    model.extrude(key, -S.CORNER_KEY_DEPTH-0.05, model.ops.JoinFeatureOperation)

def columns(model):
    primary = reuse.group(model, names.PRIMARY)
    opposite = reuse.group(model, names.MIRRORED)
    def build_primary():
        master = modular._panel_occurrence(
            model, "Corner A (2 per layer)", 0, 0, 0, None,
            lambda: _corner_body(model))
        handed = reuse.mirror(model, master, ("Corner B (2 per layer)", "Y"),
                              ((0, S.LAYER_WIDTH, 0), None))
        return master, handed
    master, handed = reuse.in_component(model, primary, build_primary)
    def build_opposite():
        for part, y in ((master, S.LAYER_WIDTH), (handed, 0)):
            reuse.instance(model, part, (S.ASSEMBLED_LENGTH, y, 0),
                           layer.transform(angle=math.pi))
    reuse.in_component(model, opposite, build_opposite)

def _panel_z():
    return S.FLOOR_THICKNESS+(8 if S.SHOW_EXPLODED else 0)

def _side_y(side):
    near = S.PANEL_THICKNESS+(8 if S.SHOW_EXPLODED else 0)
    return near if side == "near" else S.LAYER_WIDTH-near

def _name(occurrence, name):
    occurrence.component.name = name
    return occurrence

def _side_master(model, section, name):
    return _name(modular._side_panel(model, *section, "near", S.SHOW_EXPLODED), name)

def sidewalls(model):
    left, _, right = _symmetric_sections(side_sections())
    primary = reuse.group(model, names.PRIMARY)
    opposite = reuse.group(model, names.MIRRORED)
    def build_primary():
        master = _side_master(model, left, "Outer sidewall A (2 per layer)")
        handed = reuse.mirror(
            model, master, ("Outer sidewall B (2 per layer)", "X"),
            ((left[0], _side_y("far"), _panel_z()), reuse.reverse_panel_rotation()))
        return master, handed
    master, handed = reuse.in_component(model, primary, build_primary)
    def build_opposite():
        reuse.instance(model, handed, (right[1], _side_y("near"), _panel_z()),
                       modular._rotation_x(math.pi/2))
        reuse.instance(model, master, (right[1], _side_y("far"), _panel_z()),
                       reuse.reverse_panel_rotation())
    reuse.in_component(model, opposite, build_opposite)

def end_walls(model):
    primary = reuse.group(model, names.PRIMARY)
    master = reuse.in_component(model, primary, lambda: _name(
        modular._end_panel(model, S.SHOW_EXPLODED), "End wall (2 per layer)"))
    opposite = reuse.group(model, names.MIRRORED)
    reuse.in_component(model, opposite, lambda: reuse.instance(
        model, master, (S.ASSEMBLED_LENGTH+(8 if S.SHOW_EXPLODED else 0),
                        S.LAYER_WIDTH-S.CORNER_COLUMN_LENGTH, _panel_z()),
        reuse.end_rotation()))

def _divider_y(index):
    center = layer.interior_divider_centers()[index]
    offset = (6 if index % 2 == 0 else -6) if S.SHOW_EXPLODED else 0
    return center+S.DIVIDER_PANEL_THICKNESS/2+offset

def _profile_key(section, index):
    center = layer.interior_divider_centers()[index]
    profile = divider_organic_profile(*section, center)
    return tuple(tuple(None if p is None else
                       (round(p[0]-section[0], 7), round(p[1], 7))
                       for p in segment) for segment in profile)

def _divider_families(section):
    families = {}
    for index in range(S.SWIM_LANE_COUNT-1):
        families.setdefault(_profile_key(section, index), []).append(index)
    return tuple(families.values())

def _divider_master(model, section, index, name):
    return _name(modular._divider_panel(model, *section, index, S.SHOW_EXPLODED), name)

def _divider_instances(model, master, indices, x):
    for index in indices:
        reuse.instance(model, master, (x, _divider_y(index), _panel_z()),
                       modular._rotation_x(math.pi/2))

def _divider_family(model, groups, sections, family):
    indices, label = family
    primary, opposite = groups
    left, right = sections
    index = indices[0]
    quantity = len(indices)
    def build_primary():
        master = _divider_master(
            model, left, index, f"Divider {label} A ({quantity} per layer)")
        _divider_instances(model, master, indices[1:], left[0])
        return master
    master = reuse.in_component(model, primary, build_primary)
    def build_opposite():
        handed = reuse.mirror(
            model, master, (f"Divider {label} B ({quantity} per layer)", "X"),
            ((right[1], _divider_y(index), _panel_z()), modular._rotation_x(math.pi/2)))
        _divider_instances(model, handed, indices[1:], right[1])
    reuse.in_component(model, opposite, build_opposite)

def dividers(model):
    left, _, right = _symmetric_sections(divider_sections())
    groups = (reuse.group(model, names.PRIMARY), reuse.group(model, names.MIRRORED))
    for number, indices in enumerate(_divider_families(left), 1):
        _divider_family(model, groups, (left, right), (indices, f"family {number}"))

def bridges(model):
    _, side, _ = _symmetric_sections(side_sections())
    _, divider, _ = _symmetric_sections(divider_sections())
    side_master = _side_master(model, side, "Side bridge (2 per layer)")
    reuse.instance(model, side_master, (side[1], _side_y("far"), _panel_z()),
                   reuse.reverse_panel_rotation())
    for number, indices in enumerate(_divider_families(divider), 1):
        master = _divider_master(
            model, divider, indices[0],
            f"Divider bridge {number} ({len(indices)} per layer)")
        _divider_instances(model, master, indices[1:], divider[0])

def bottles(model):
    mixes = ((133.350, 114.300), (117.475, 107.950),
             (104.775, 82.550), (82.550, 53.975))
    masters = {}
    for center, lengths in zip(layer.swim_lane_centers(), mixes):
        x = S.HALF_END_WALL+S.PANEL_THICKNESS+1
        for length in lengths:
            position = (x, center, S.FLOOR_THICKNESS+S.MOCK_DIAMETER/2)
            if length in masters:
                reuse.instance(model, masters[length], position)
            else:
                masters[length] = _bottle_master(model, length, position)
            x += length+5

def _bottle_master(model, length, position):
    def build():
        layer.bottle(model, length)
        reuse.one_solid(model.root).opacity = S.BOTTLE_OPACITY
    return modular._panel_occurrence(
        model, f"Ghost bottle {length:.2f} mm", *position, None, build)
