"""Printable floor half, coves, fingers and key sockets."""

import math
import adsk.core
from ... import config as S
from ...geometry import lattice
from ...geometry.modular import (
    corner_key_rectangles,
    finger_tenons,
    foundation_profile,
    panel_segments,
)
from .. import layer as legacy
from .common import _component, _cut_rectangles
from .butterflies import _cut_butterflies

def _global_finger_slots(segments, world_start=0, mapping=None):
    intervals = []
    for start, end in segments:
        for left, right in finger_tenons(end-start, seam=S.HALF_LENGTH-start):
            intervals.append((world_start+start+left, world_start+start+right))
    if mapping is not None:
        intervals = [(mapping-right, mapping-left) for left, right in intervals]
    return intervals

def _base_slots(model, body):
    width = S.LAYER_WIDTH
    length = S.HALF_LENGTH
    side_start = S.CORNER_COLUMN_LENGTH
    side_end = S.ASSEMBLED_LENGTH-S.CORNER_COLUMN_LENGTH
    side_sections = panel_segments(
        side_start, side_end, fractions=S.SIDE_PANEL_SECTION_FRACTIONS
    )
    divider_sections = panel_segments(
        S.DIVIDER_PANEL_START,
        S.ASSEMBLED_LENGTH-S.DIVIDER_PANEL_START,
        fractions=S.DIVIDER_PANEL_SECTION_FRACTIONS,
    )
    local_rectangles = []
    panel_depth = S.PANEL_THICKNESS+2*S.FINGER_SLOT_CLEARANCE
    side_intervals = _global_finger_slots(side_sections)

    def add_longitudinal_slots(intervals, center_y, slot_depth):
        for left, right in intervals:
            clipped_left, clipped_right = max(0, left), min(length, right)
            if clipped_right <= clipped_left:
                continue
            local_rectangles.append((
                clipped_left-S.FINGER_SLOT_CLEARANCE,
                center_y-slot_depth/2,
                clipped_right-clipped_left+2*S.FINGER_SLOT_CLEARANCE,
                slot_depth,
            ))

    side_centerlines = (S.PANEL_THICKNESS/2,
                        width-S.PANEL_THICKNESS/2)
    for center_y in side_centerlines:
        add_longitudinal_slots(side_intervals, center_y, panel_depth)
        add_longitudinal_slots(
            _global_finger_slots(side_sections, mapping=S.ASSEMBLED_LENGTH),
            center_y, panel_depth)

    divider_centers = legacy.interior_divider_centers()
    divider_slot_depth = S.DIVIDER_PANEL_THICKNESS+2*S.FINGER_SLOT_CLEARANCE
    for center_y in divider_centers:
        add_longitudinal_slots(_global_finger_slots(divider_sections),
                               center_y, divider_slot_depth)
        add_longitudinal_slots(
            _global_finger_slots(divider_sections, mapping=S.ASSEMBLED_LENGTH),
            center_y, divider_slot_depth)

    end_panel_start = S.CORNER_COLUMN_LENGTH
    end_panel_end = width-S.CORNER_COLUMN_LENGTH
    end_intervals = finger_tenons(end_panel_end-end_panel_start)
    end_slot_width = S.END_PANEL_THICKNESS+2*S.FINGER_SLOT_CLEARANCE
    for left, right in end_intervals:
        y = end_panel_start+left
        local_rectangles.append((
            S.END_PANEL_THICKNESS/2-end_slot_width/2,
            y-S.FINGER_SLOT_CLEARANCE,
            end_slot_width,
            right-left+2*S.FINGER_SLOT_CLEARANCE,
        ))

    unique_rectangles = list(dict.fromkeys(
        tuple(round(value, 8) for value in rect) for rect in local_rectangles
    ))
    _cut_rectangles(
        model, unique_rectangles, -S.FLOOR_THICKNESS, [body],
        sketch_z=S.FLOOR_THICKNESS,
    )

def _foundation(model, axis, start, end, center, receiver_width, sides,
                radius=S.FOUNDATION_RADIUS, shoulder_width=S.FOUNDATION_SHOULDER_WIDTH):
    inner, shoulder, outer = foundation_profile(receiver_width, shoulder_width, radius)
    if start >= end or not sides or any(side not in (-1, 1) for side in sides):
        raise ValueError("Invalid foundation span or side")
    sketch = model.wall_sketch(axis, start)
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    z0 = S.FLOOR_THICKNESS
    z1 = z0+radius

    def point(offset, z):
        xyz = ((start, center+offset, z) if axis == "X"
               else (center+offset, start, z))
        return sketch.modelToSketchSpace(adsk.core.Point3D.create(*(n/10 for n in xyz)))

    for side in sides:
        a = point(side*inner, z0-0.05)
        b = point(side*inner, z1)
        c = point(side*shoulder, z1)
        mid = point(side*(outer-radius/math.sqrt(2)),
                    z1-radius/math.sqrt(2))
        d = point(side*outer, z0)
        e = point(side*outer, z0-0.05)
        lines.addByTwoPoints(a, b)
        lines.addByTwoPoints(b, c)
        arcs.addByThreePoints(c, mid, d)
        lines.addByTwoPoints(d, e)
        lines.addByTwoPoints(e, a)
    normal = adsk.core.Vector3D.create(0, 0, 1)
    normal.transformBy(sketch.transform)
    direction = normal.x if axis == "X" else normal.y
    if abs(direction) < 1e-9:
        raise RuntimeError("Foundation sketch plane has an invalid normal")
    model.extrude(sketch, (end-start)/direction, model.ops.JoinFeatureOperation)

def _build_base(model):
    component = _component(model.root, "V14 base half")
    root = model.root
    model.root = component.component
    try:
        legacy.perimeter_base(model)
        body = model.root.bRepBodies.item(0)
        for center_y in legacy.interior_divider_centers():
            base_width = 2*foundation_profile(S.FOUNDATION_DIVIDER_RECEIVER_WIDTH)[2]
            legacy.block(
                model, S.HALF_END_WALL-0.05, center_y-base_width/2,
                S.HALF_LENGTH-S.HALF_END_WALL+0.05, base_width,
                S.FLOOR_THICKNESS, -S.FLOOR_THICKNESS,
            )
            _foundation(
                model, "X", S.HALF_END_WALL, S.HALF_LENGTH, center_y,
                S.FOUNDATION_DIVIDER_RECEIVER_WIDTH, (-1, 1),
            )
        legacy.block(
            model, S.HALF_LENGTH-S.SEAM_BEAM_WIDTH, 0,
            S.SEAM_BEAM_WIDTH, S.LAYER_WIDTH, 0, S.FLOOR_THICKNESS,
        )
        key_half_length = (S.FLOOR_BUTTERFLY_OUTLINE[0]/2+S.FLOOR_BUTTERFLY_CLEARANCE
                           +S.FLOOR_BUTTERFLY_MIN_WEB)
        key_half_width = (S.FLOOR_BUTTERFLY_OUTLINE[1]/2+S.FLOOR_BUTTERFLY_CLEARANCE
                          +S.FLOOR_BUTTERFLY_MIN_WEB)
        for center_y in legacy.swim_lane_centers():
            legacy.block(model, S.HALF_LENGTH-key_half_length,
                         center_y-key_half_width, key_half_length,
                         2*key_half_width, 0, S.FLOOR_THICKNESS)
        lattice.create_floor(model)
        body = model.root.bRepBodies.item(0)
        side_receiver = S.PANEL_THICKNESS+2*S.FINGER_SLOT_CLEARANCE
        _foundation(model, "X", S.CORNER_COLUMN_LENGTH, S.HALF_LENGTH,
                    S.PANEL_THICKNESS/2, side_receiver, (1,))
        _foundation(model, "X", S.CORNER_COLUMN_LENGTH, S.HALF_LENGTH,
                    S.LAYER_WIDTH-S.PANEL_THICKNESS/2, side_receiver, (-1,))
        _foundation(model, "Y", S.CORNER_COLUMN_WIDTH,
                    S.LAYER_WIDTH-S.CORNER_COLUMN_WIDTH,
                    S.END_PANEL_THICKNESS/2,
                    S.END_PANEL_THICKNESS+2*S.FINGER_SLOT_CLEARANCE, (1,),
                    S.END_FOUNDATION_RADIUS, S.END_FOUNDATION_SHOULDER_WIDTH)
        end_inner = S.END_PANEL_THICKNESS+S.FINGER_SLOT_CLEARANCE
        end_outer = end_inner+S.END_FOUNDATION_SHOULDER_WIDTH+S.END_FOUNDATION_RADIUS
        _cut_rectangles(
            model,
            [(end_inner, center-S.FOUNDATION_DIVIDER_RECEIVER_WIDTH/2,
              end_outer-end_inner, S.FOUNDATION_DIVIDER_RECEIVER_WIDTH)
             for center in legacy.interior_divider_centers()],
            -S.END_FOUNDATION_RADIUS, [body],
            sketch_z=S.FLOOR_THICKNESS+S.END_FOUNDATION_RADIUS,
        )
        _base_slots(model, body)
        _cut_butterflies(
            model, [(S.HALF_LENGTH, y) for y in legacy.swim_lane_centers()],
            S.FLOOR_THICKNESS, -S.FLOOR_THICKNESS, body,
        )
        _cut_rectangles(
            model, corner_key_rectangles(S.CORNER_KEY_CLEARANCE),
            -S.CORNER_KEY_DEPTH-S.CORNER_KEY_CLEARANCE,
            [body], sketch_z=S.FLOOR_THICKNESS,
        )
        body = model.root.bRepBodies.item(0)
        if model.root.bRepBodies.count != 1 or not body.isSolid:
            raise RuntimeError(
                "V14 base half must remain one connected solid after receivers"
            )
        body.name = "V14 modular base half"
        if model.tracker:
            model.tracker.stage("Modular base", "Base lattice and receivers complete")
        model.app.activeViewport.fit()
        model.app.activeViewport.refresh()
        adsk.doEvents()
    finally:
        model.root = root
    return component
