"""Build one key of each physical type and place its remaining copies."""

import math

from .. import config as S
from . import coupons, layer, modular, names, parts, reuse

def _floor_positions():
    return tuple((S.HALF_LENGTH, y, 8 if S.SHOW_EXPLODED else 0)
                 for y in layer.swim_lane_centers())

def _side_positions():
    z = S.FLOOR_THICKNESS+S.SIDE_BUTTERFLY_CENTER_HEIGHT+(8 if S.SHOW_EXPLODED else 0)
    near = S.SIDE_BUTTERFLY_TOTAL_THICKNESS+(8 if S.SHOW_EXPLODED else 0)
    far = S.LAYER_WIDTH
    far -= 8 if S.SHOW_EXPLODED else 0
    return tuple((joint, y, z) for _, joint in parts.side_sections()[:-1]
                 for y in (near, far))

def _divider_positions():
    z = S.FLOOR_THICKNESS+S.DIVIDER_BUTTERFLY_CENTER_HEIGHT+(8 if S.SHOW_EXPLODED else 0)
    centers = layer.interior_divider_centers()
    ys = tuple(center+S.DIVIDER_PANEL_THICKNESS/2
               +((6 if index % 2 == 0 else -6) if S.SHOW_EXPLODED else 0)
               for index, center in enumerate(centers))
    return tuple((joint, y, z) for _, joint in parts.divider_sections()[:-1] for y in ys)

def _key_group(model, name, positions, specification):
    thickness, outline, upright = specification
    group = reuse.group(model, name)
    def rotation():
        return modular._rotation_x(math.pi/2) if upright else None
    def build():
        master = modular._butterfly_key(
            model, f"{name} ({len(positions)} per layer)", *positions[0],
            thickness, rotation(), outline)
        for position in positions[1:]:
            reuse.instance(model, master, position, rotation())
    reuse.in_component(model, group, build)

def hardware(model):
    _key_group(model, names.FLOOR_BUTTERFLY_KEYS, _floor_positions(),
               (S.FLOOR_THICKNESS, S.FLOOR_BUTTERFLY_OUTLINE, False))
    _key_group(model, names.SIDEWALL_BUTTERFLY_KEYS, _side_positions(),
               (S.SIDE_BUTTERFLY_TOTAL_THICKNESS, S.SIDE_BUTTERFLY_OUTLINE, True))
    _key_group(model, names.DIVIDER_BUTTERFLY_KEYS, _divider_positions(),
               (S.DIVIDER_BUTTERFLY_TOTAL_THICKNESS, S.DIVIDER_BUTTERFLY_OUTLINE, True))
    group = reuse.group(model, names.JOINT_TEST_COUPONS)
    group.isLightBulbOn = True
    reuse.in_component(model, group, lambda: coupons.build(model))
    group.isLightBulbOn = False
