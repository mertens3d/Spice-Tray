"""Corner columns and curved base transition."""

import math
import adsk.core
from ... import config as S
from ...geometry.modular import (
    corner_column_geometry,
)

def _corner_receiver_rectangles():
    rectangles = []
    side_width = S.PANEL_THICKNESS+S.PANEL_RECEIVER_CLEARANCE
    end_width = S.END_PANEL_THICKNESS+S.PANEL_RECEIVER_CLEARANCE
    depth = S.PANEL_THICKNESS+S.PANEL_RECEIVER_CLEARANCE
    end_depth = S.END_PANEL_THICKNESS+S.PANEL_RECEIVER_CLEARANCE
    width = S.LAYER_WIDTH
    for y in (0, width-S.CORNER_COLUMN_WIDTH):
        side_y = 0 if y == 0 else width-side_width
        end_y = (S.CORNER_COLUMN_WIDTH-end_depth if y == 0
                 else width-S.CORNER_COLUMN_WIDTH)
        rectangles.append((S.CORNER_COLUMN_LENGTH-depth, side_y, depth, side_width))
        rectangles.append((0, end_y, end_width, end_depth))
    return rectangles

def _corner_column(model, x, y, operation=None):
    operation = operation or model.ops.JoinFeatureOperation
    inner_x, inner_y, inner_radius, center = corner_column_geometry()
    sketch = model.root.sketches.add(
        model.plane(model.root.xYConstructionPlane, S.FLOOR_THICKNESS)
    )
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    r = S.CORNER_RADIUS
    cx, cy = center

    def p(px, py):
        return model.point(x+px, y+py if y == 0 else y+S.CORNER_COLUMN_WIDTH-py)

    def line(a, b):
        if math.hypot(a[0]-b[0], a[1]-b[1]) > 1e-9:
            lines.addByTwoPoints(p(*a), p(*b))

    arcs.addByThreePoints(
        p(0, r), p(r-r/math.sqrt(2), r-r/math.sqrt(2)), p(r, 0))
    line((r, 0), (S.CORNER_COLUMN_LENGTH, 0))
    line((S.CORNER_COLUMN_LENGTH, 0), (S.CORNER_COLUMN_LENGTH, inner_y))
    line((S.CORNER_COLUMN_LENGTH, inner_y), (cx, inner_y))
    arcs.addByThreePoints(
        p(cx, inner_y),
        p(cx-inner_radius/math.sqrt(2), cy-inner_radius/math.sqrt(2)),
        p(inner_x, cy))
    line((inner_x, cy), (inner_x, S.CORNER_COLUMN_WIDTH))
    line((inner_x, S.CORNER_COLUMN_WIDTH), (0, S.CORNER_COLUMN_WIDTH))
    line((0, S.CORNER_COLUMN_WIDTH), (0, r))
    return model.extrude(sketch, S.CORNER_COLUMN_HEIGHT, operation)

def _corner_cove(model, y):
    _, _, _, center = corner_column_geometry()
    side_inner = S.PANEL_THICKNESS+S.FINGER_SLOT_CLEARANCE
    end_inner = S.END_PANEL_THICKNESS+S.FINGER_SLOT_CLEARANCE
    if (abs(center[0]-S.CORNER_COLUMN_LENGTH) > 1e-8
            or abs(center[1]-S.CORNER_COLUMN_WIDTH) > 1e-8
            or abs(side_inner-end_inner) > 1e-8
            or abs(S.FOUNDATION_RADIUS-S.END_FOUNDATION_RADIUS) > 1e-8
            or abs(S.FOUNDATION_SHOULDER_WIDTH-S.END_FOUNDATION_SHOULDER_WIDTH) > 1e-8):
        raise ValueError("Corner cove requires matching side and end foundation profiles")
    radius = S.END_FOUNDATION_RADIUS
    shoulder = end_inner+S.END_FOUNDATION_SHOULDER_WIDTH
    outer = shoulder+radius
    if outer >= center[0]:
        raise ValueError("Corner cove extends beyond its revolution axis")
    cy = center[1] if y == 0 else S.LAYER_WIDTH-center[1]
    sketch = model.wall_sketch("Y", cy)

    def p(x, z):
        return sketch.modelToSketchSpace(
            adsk.core.Point3D.create(x/10, cy/10, z/10))

    lines, arcs = sketch.sketchCurves.sketchLines, sketch.sketchCurves.sketchArcs
    z0, z1 = S.FLOOR_THICKNESS, S.FLOOR_THICKNESS+radius
    lines.addByTwoPoints(p(end_inner, z0), p(end_inner, z1))
    lines.addByTwoPoints(p(end_inner, z1), p(shoulder, z1))
    arcs.addByThreePoints(p(shoulder, z1),
                          p(outer-radius/math.sqrt(2), z1-radius/math.sqrt(2)),
                          p(outer, z0))
    lines.addByTwoPoints(p(outer, z0), p(end_inner, z0))
    axis = lines.addByTwoPoints(p(center[0], z0), p(center[0], z1))
    axis.isConstruction = True
    if sketch.profiles.count != 1:
        raise RuntimeError(f"Expected one corner cove profile; found {sketch.profiles.count}")
    revolutions = model.root.features.revolveFeatures
    feature_input = revolutions.createInput(
        sketch.profiles.item(0), axis, model.ops.JoinFeatureOperation)
    if not feature_input:
        raise RuntimeError("Could not define corner cove revolution")
    angle = -math.pi/2 if y == 0 else math.pi/2
    if not feature_input.setAngleExtent(False, adsk.core.ValueInput.createByReal(angle)):
        raise RuntimeError("Could not set corner cove angle")
    if not revolutions.add(feature_input):
        raise RuntimeError("Could not create corner cove")
    sketch.isVisible = False
