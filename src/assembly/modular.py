"""V14 modular base, wall-panel and swim-divider assembly."""

import math
import time
import adsk.core

from .. import config as S
from ..geometry import lattice
from ..geometry.modular import (
    butterfly_pad_envelope,
    butterfly_profile,
    corner_column_geometry,
    corner_key_rectangles,
    endwall_dishes,
    endwall_height,
    endwall_profile,
    finger_tenons,
    foundation_profile,
    longitudinal_profile,
    panel_segments,
    static_clearance_summary,
    voronoi_openings,
)
from . import layer as legacy


def _placement(x=0, y=0, z=0, rotation=None):
    matrix = rotation if rotation is not None else adsk.core.Matrix3D.create()
    matrix.translation = adsk.core.Vector3D.create(x/10, y/10, z/10)
    return matrix


def _rotation_x(angle):
    matrix = adsk.core.Matrix3D.create()
    axis = adsk.core.Vector3D.create(1, 0, 0)
    matrix.setToRotation(angle, axis,
                         adsk.core.Point3D.create(0, 0, 0))
    return matrix


def _rotation_cyclic():
    matrix = adsk.core.Matrix3D.create()
    axis = adsk.core.Vector3D.create(1, 1, 1)
    axis.normalize()
    matrix.setToRotation(2*math.pi/3, axis,
                         adsk.core.Point3D.create(0, 0, 0))
    return matrix


def _component(parent, name, x=0, y=0, z=0, rotation=None):
    occurrence = parent.occurrences.addNewComponent(
        _placement(x, y, z, rotation)
    )
    occurrence.component.name = name
    return occurrence


def _cut_rectangles(model, rectangles, depth, participant, sketch_z=0):
    if not rectangles:
        return
    sketch = model.root.sketches.add(
        model.plane(model.root.xYConstructionPlane, sketch_z)
    )
    for x, y, width, height in rectangles:
        model.polygon(sketch, [
            model.point(x, y), model.point(x+width, y),
            model.point(x+width, y+height), model.point(x, y+height),
        ])
    model.extrude(sketch, depth, model.ops.CutFeatureOperation, participant)


def _draw_butterfly(model, sketch, center_x, center_y, clearance=0.0,
                    outline=S.FLOOR_BUTTERFLY_OUTLINE):
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs

    def point(pair):
        return model.point(center_x+pair[0], center_y+pair[1])

    for start, middle, end in butterfly_profile(*outline, clearance=clearance):
        if middle is None:
            lines.addByTwoPoints(point(start), point(end))
        else:
            arcs.addByThreePoints(point(start), point(middle), point(end))


def _cut_butterflies(model, centers, sketch_z, depth, body,
                     outline=S.FLOOR_BUTTERFLY_OUTLINE,
                     clearance=S.FLOOR_BUTTERFLY_CLEARANCE):
    if not centers:
        return
    sketch = model.root.sketches.add(
        model.plane(model.root.xYConstructionPlane, sketch_z))
    for x, y in centers:
        _draw_butterfly(model, sketch, x, y, clearance, outline)
    model.extrude(sketch, depth, model.ops.CutFeatureOperation, [body])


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
        S.HALF_END_WALL+S.END_RECEIVER_LOCAL_THICKNESS,
        S.ASSEMBLED_LENGTH-S.HALF_END_WALL-S.END_RECEIVER_LOCAL_THICKNESS,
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


def _outline_points(length, height, tenons, top_height, left_tongue=False,
                    right_tongue=False, tongue_depth=S.PANEL_THICKNESS):
    left = -tongue_depth if left_tongue else 0
    right = length+tongue_depth if right_tongue else length
    points = [
        (left, 0),
        (left, height if left_tongue else
         (top_height(0) if callable(top_height) else top_height)),
    ]
    if left_tongue:
        points.append(
            (0, top_height(0) if callable(top_height) else top_height)
        )
    steps = max(2, S.SIDE_PANEL_SWEEP_CURVE_STEPS)
    for index in range(1, steps+1):
        x = length*index/steps
        points.append(
            (x, top_height(x) if callable(top_height) else top_height)
        )
    points.append((right, height if right_tongue else 0))
    if right_tongue:
        points.append((right, 0))
    for start, end in reversed(tenons):
        points.extend(((end, 0), (end, -S.PANEL_FINGER_DEPTH),
                       (start, -S.PANEL_FINGER_DEPTH), (start, 0)))
    points.append((left, 0))
    return points


def _new_panel_body(model, name, points, thickness):
    sketch = model.root.sketches.add(model.root.xYConstructionPlane)
    model.polygon(sketch, [model.point(x, y) for x, y in points])
    feature = model.extrude(sketch, thickness, model.ops.NewBodyFeatureOperation)
    body = feature.bodies.item(0)
    body.name = name
    return body


def _new_longitudinal_panel_body(model, name, start, end, tenons, thickness,
                                 left_tongue, right_tongue, tongue_depth):
    profile = longitudinal_profile(start, end)
    sketch = model.root.sketches.add(model.root.xYConstructionPlane)
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs

    def point(pair):
        return model.point(pair[0]-start, pair[1])

    def line(a, b):
        if math.hypot(a[0]-b[0], a[1]-b[1]) > 1e-9:
            lines.addByTwoPoints(point(a), point(b))

    first, last = profile[0][0], profile[-1][2]
    left = start-tongue_depth if left_tongue else start
    right = end+tongue_depth if right_tongue else end
    if ((left_tongue and abs(first[1]-S.PANEL_HEIGHT) > 1e-6)
            or (right_tongue and abs(last[1]-S.PANEL_HEIGHT) > 1e-6)):
        raise ValueError("Panel end tongues require a full-height profile")
    line((left, 0), (left, first[1]))
    line((left, first[1]), first)
    for arc_start, middle, arc_end in profile:
        if middle is None:
            line(arc_start, arc_end)
        else:
            arcs.addByThreePoints(point(arc_start), point(middle), point(arc_end))
    line(last, (right, last[1]))
    line((right, last[1]), (right, 0))
    previous = (right, 0)
    for left_finger, right_finger in reversed(tenons):
        for current in ((start+right_finger, 0),
                        (start+right_finger, -S.PANEL_FINGER_DEPTH),
                        (start+left_finger, -S.PANEL_FINGER_DEPTH),
                        (start+left_finger, 0)):
            line(previous, current)
            previous = current
    line(previous, (left, 0))
    feature = model.extrude(sketch, thickness, model.ops.NewBodyFeatureOperation)
    body = feature.bodies.item(0)
    body.name = name
    return body


def _chamfer_finger_tips(model, body, tenons, thickness):
    chamfer = S.FINGER_INSERTION_CHAMFER
    if not 0 < 2*chamfer < min(S.PANEL_FINGER_WIDTH, thickness,
                                2*S.PANEL_FINGER_DEPTH):
        raise ValueError("Invalid finger insertion chamfer")
    edges = adsk.core.ObjectCollection.create()
    for edge in body.edges:
        bounds = edge.boundingBox
        if (abs(bounds.minPoint.y*10+S.PANEL_FINGER_DEPTH) < 0.002
                and abs(bounds.maxPoint.y*10+S.PANEL_FINGER_DEPTH) < 0.002):
            edges.add(edge)
    if edges.count != 4*len(tenons):
        raise RuntimeError(f"Expected {4*len(tenons)} finger-tip edges; found {edges.count}")
    chamfers = model.root.features.chamferFeatures
    feature_input = chamfers.createInput2()
    if not feature_input.chamferEdgeSets.addEqualDistanceChamferEdgeSet(
            edges, model.val(chamfer), False):
        raise RuntimeError("Could not define the finger-tip chamfers")
    if not chamfers.add(feature_input):
        raise RuntimeError("Could not create the finger-tip chamfers")


def _cut_panel_polygons(model, body, polygons, thickness):
    if not polygons:
        return
    sketch = model.root.sketches.add(model.root.xYConstructionPlane)
    for polygon in polygons:
        model.polygon(sketch, [model.point(x, y) for x, y in polygon])
    model.extrude(
        sketch, thickness+0.1, model.ops.CutFeatureOperation, [body]
    )


def _blend_end_receivers(model, body, centers):
    edges = adsk.core.ObjectCollection.create()
    tolerance = 0.002
    half_width = S.END_RECEIVER_LOCAL_THICKNESS/2
    for edge in body.edges:
        point = edge.pointOnEdge
        x, y, z = point.x*10, point.y*10, point.z*10
        if not tolerance < y < S.PANEL_HEIGHT-tolerance:
            continue
        if abs(z-S.END_PANEL_THICKNESS) >= tolerance:
            continue
        if any(abs(abs(x-center)-half_width) < tolerance for center in centers):
            edges.add(edge)
    if edges.count < 2*len(centers):
        raise RuntimeError(
            f"Expected end receiver transition edges; found {edges.count}"
        )
    if model.tracker:
        model.tracker.stage("End receiver blends", "Blending local endwall receivers")
        model.tracker.log.operation_start(
            "End receiver blends", "Fillet endwall receiver transitions"
        )
    started = time.monotonic()
    features = model.root.features.filletFeatures
    feature_input = features.createInput()
    feature_input.edgeSetInputs.addConstantRadiusEdgeSet(
        edges, model.val(S.END_RECEIVER_BLEND_RADIUS), True
    )
    if not features.add(feature_input):
        raise RuntimeError("Fusion could not blend the endwall receivers")
    if model.tracker:
        model.tracker.log.operation_complete(
            "End receiver blends", "Fillet endwall receiver transitions",
            time.monotonic()-started,
        )


def _round_end_receiver_corners(model, body, centers):
    support = (S.END_RECEIVER_LOCAL_THICKNESS-S.END_RECEIVER_WIDTH)/2
    if not 0 < S.END_RECEIVER_OUTER_RADIUS < support:
        raise ValueError("End receiver corner radius would reach the groove")
    edges = adsk.core.ObjectCollection.create()
    for edge in body.edges:
        point = edge.pointOnEdge
        x, y, z = point.x*10, point.y*10, point.z*10
        if (0.002 < y < S.PANEL_HEIGHT-0.002
                and abs(z-S.END_RECEIVER_LOCAL_THICKNESS) < 0.002
                and any(abs(abs(x-center)-S.END_RECEIVER_LOCAL_THICKNESS/2) < 0.002
                        for center in centers)):
            edges.add(edge)
    if edges.count < 2*len(centers):
        raise RuntimeError(f"Expected exposed receiver edges; found {edges.count}")
    features = model.root.features.filletFeatures
    feature_input = features.createInput()
    feature_input.edgeSetInputs.addConstantRadiusEdgeSet(
        edges, model.val(S.END_RECEIVER_OUTER_RADIUS), True)
    if not features.add(feature_input):
        raise RuntimeError("Could not round the exposed endwall receiver corners")


def _cut_endwall_top(model, body, length):
    profile = endwall_profile(length)
    curved = [piece for piece in profile if piece[1] is not None]
    sketch = model.root.sketches.add(
        model.plane(model.root.xYConstructionPlane, -0.05))
    lines, arcs = sketch.sketchCurves.sketchLines, sketch.sketchCurves.sketchArcs
    for first, middle, last in curved:
        arcs.addByThreePoints(model.point(*first), model.point(*middle),
                              model.point(*last))
    lines.addByTwoPoints(model.point(*curved[-1][2]),
                         model.point(*curved[0][0]))
    model.extrude(sketch, S.END_RECEIVER_LOCAL_THICKNESS+0.1,
                  model.ops.CutFeatureOperation, [body])


def _round_endwall_top(model, body, length, centers):
    radius = S.END_PANEL_UPPER_RADIUS
    if not 0 < radius < S.END_PANEL_THICKNESS/2:
        raise ValueError("Invalid endwall upper-edge radius")
    edges = adsk.core.ObjectCollection.create()
    protected = S.END_RECEIVER_LOCAL_THICKNESS/2+radius
    for edge in body.edges:
        bounds = edge.boundingBox
        point = edge.pointOnEdge
        x, y = point.x*10, point.y*10
        if (abs(bounds.minPoint.z*10-S.END_PANEL_THICKNESS) > 0.002
                or abs(bounds.maxPoint.z*10-S.END_PANEL_THICKNESS) > 0.002
                or not 0 < x < length
                or abs(y-endwall_height(x, length)) > 0.002
                or any(bounds.minPoint.x*10 < center+protected
                       and bounds.maxPoint.x*10 > center-protected
                       for center in centers)):
            continue
        edges.add(edge)
    if not edges.count:
        raise RuntimeError("No safe exposed endwall top edges found for rounding")
    fillets = model.root.features.filletFeatures
    feature_input = fillets.createInput()
    if not feature_input.edgeSetInputs.addConstantRadiusEdgeSet(
            edges, model.val(radius), True):
        raise RuntimeError("Could not define endwall upper-edge fillets")
    if not fillets.add(feature_input):
        raise RuntimeError("Could not round the endwall upper edges")


def _dish_endwall(model, body, length, centers):
    for x0, y0, x1, y1 in endwall_dishes(length, centers):
        cx, cy = (x0+x1)/2, (y0+y1)/2
        rx, ry = (x1-x0)/2, (y1-y0)/2
        lofts = model.root.features.loftFeatures
        loft_input = lofts.createInput(model.ops.NewBodyFeatureOperation)
        sketches = []
        for scale, fraction in ((1.0, 0.0), (0.75, 0.25), (0.45, 0.70)):
            sketch = model.root.sketches.add(
                model.plane(model.root.xYConstructionPlane,
                            S.END_DISH_DEPTH*fraction))
            ellipse = sketch.sketchCurves.sketchEllipses.add(
                model.point(cx, cy), model.point(cx+rx*scale, cy),
                model.point(cx, cy+ry*scale))
            if not ellipse or sketch.profiles.count != 1:
                raise RuntimeError("Could not define endwall dish profile")
            if not loft_input.loftSections.add(sketch.profiles.item(0)):
                raise RuntimeError("Could not add endwall dish loft section")
            sketches.append(sketch)
        tip_sketch = model.root.sketches.add(
            model.plane(model.root.xYConstructionPlane, S.END_DISH_DEPTH))
        tip = tip_sketch.sketchPoints.add(model.point(cx, cy))
        tip_section = loft_input.loftSections.add(tip)
        if not tip_section or not tip_section.setPointTangentEndCondition(
                adsk.core.ValueInput.createByReal(1.0)):
            raise RuntimeError("Could not define smooth endwall dish tip")
        sketches.append(tip_sketch)
        tool_feature = lofts.add(loft_input)
        if not tool_feature or tool_feature.bodies.count != 1:
            raise RuntimeError("Could not create a single endwall dish cutter")
        tool = tool_feature.bodies.item(0)
        bounds = tool.boundingBox
        tolerance = 0.002
        if (not tool.isSolid
                or bounds.maxPoint.z*10 > S.END_DISH_DEPTH+1e-7
                or S.END_PANEL_THICKNESS-bounds.maxPoint.z*10
                < S.END_DISH_MIN_WALL-1e-7
                or bounds.minPoint.z*10 < -tolerance
                or bounds.minPoint.x*10 < x0-tolerance
                or bounds.maxPoint.x*10 > x1+tolerance
                or bounds.minPoint.y*10 < y0-tolerance
                or bounds.maxPoint.y*10 > y1+tolerance):
            raise RuntimeError("Endwall dish exceeds its protected bounds or depth")
        tools = adsk.core.ObjectCollection.create()
        tools.add(tool)
        combines = model.root.features.combineFeatures
        cut = combines.createInput(body, tools)
        cut.operation = model.ops.CutFeatureOperation
        cut.isKeepToolBodies = False
        if not combines.add(cut):
            raise RuntimeError("Could not cut endwall dish")
        for sketch in sketches:
            sketch.isVisible = False


def _panel_occurrence(model, name, x, y, z, rotation, build):
    occurrence = _component(model.root, name, x, y, z, rotation)
    previous = model.root
    model.root = occurrence.component
    try:
        build()
        bodies = model.root.bRepBodies
        if bodies.count != 1 or not bodies.item(0).isSolid:
            raise RuntimeError(
                f"{name} must be one connected solid; found {bodies.count} bodies"
            )
    finally:
        model.root = previous
    if model.tracker:
        model.tracker.stage(name, f"Built {name}")
    model.app.activeViewport.fit()
    model.app.activeViewport.refresh()
    adsk.doEvents()
    return occurrence


def _butterfly_key(model, name, x, y, z, thickness, rotation=None,
                   outline=S.FLOOR_BUTTERFLY_OUTLINE):
    def build():
        sketch = model.root.sketches.add(model.root.xYConstructionPlane)
        _draw_butterfly(model, sketch, 0, 0, outline=outline)
        feature = model.extrude(sketch, thickness, model.ops.NewBodyFeatureOperation)
        feature.bodies.item(0).name = name

    return _panel_occurrence(model, name, x, y, z, rotation, build)


def _butterfly_pads(model, body, start, end, sections, thickness, additions,
                    center_height, outline, clearance, web, blend_radius):
    joints = tuple(section[1] for section in sections[:-1])
    radius = S.BUTTERFLY_PAD_END_RADIUS
    half_length, bottom, top = butterfly_pad_envelope(
        outline, clearance, web, radius, center_height)
    if bottom <= 0 or top >= S.DIVIDER_PANEL_MAIN_TOP_Z-S.FLOOR_THICKNESS:
        raise ValueError("Butterfly reinforcement does not fit the sidewall height")
    if blend_radius <= 0 or not additions or any(abs(extra) <= blend_radius for extra in additions):
        raise ValueError("Invalid butterfly reinforcement radius or thickness")
    centers = []
    for joint in joints:
        if abs(joint-start) < 1e-6:
            seam, direction = 0.0, 1
        elif abs(joint-end) < 1e-6:
            seam, direction = end-start, -1
        else:
            continue
        far = seam+direction*half_length
        if min(seam, far) < -1e-6 or max(seam, far) > end-start+1e-6:
            raise ValueError("Butterfly reinforcement exceeds its panel")
        for extra in additions:
            base_z = thickness if extra > 0 else 0.0
            pad_z = base_z-math.copysign(0.05, extra)
            sketch = model.root.sketches.add(model.plane(model.root.xYConstructionPlane, pad_z))
            lines, arcs = sketch.sketchCurves.sketchLines, sketch.sketchCurves.sketchArcs
            def p(t, y):
                return model.point(seam+direction*t, y)
            mid = radius/math.sqrt(2)
            lines.addByTwoPoints(p(0, bottom), p(half_length-radius, bottom))
            arcs.addByThreePoints(p(half_length-radius, bottom),
                                  p(half_length-radius+mid, bottom+radius-mid),
                                  p(half_length, bottom+radius))
            lines.addByTwoPoints(p(half_length, bottom+radius),
                                 p(half_length, top-radius))
            arcs.addByThreePoints(p(half_length, top-radius),
                                  p(half_length-radius+mid, top-radius+mid),
                                  p(half_length-radius, top))
            lines.addByTwoPoints(p(half_length-radius, top), p(0, top))
            lines.addByTwoPoints(p(0, top), p(0, bottom))
            model.extrude(sketch, extra+math.copysign(0.05, extra),
                          model.ops.JoinFeatureOperation)
            edges = adsk.core.ObjectCollection.create()
            for edge in body.edges:
                point = edge.pointOnEdge
                x, y, z = point.x*10, point.y*10, point.z*10
                if (abs(z-base_z) < 0.002 and abs(x-seam) > 0.002
                        and min(seam, far)-0.002 <= x <= max(seam, far)+0.002
                        and bottom-0.002 <= y <= top+0.002):
                    edges.add(edge)
            if edges.count < 3:
                raise RuntimeError(f"Expected butterfly pad blend edges; found {edges.count}")
            features = model.root.features.filletFeatures
            feature_input = features.createInput()
            feature_input.edgeSetInputs.addConstantRadiusEdgeSet(
                edges, model.val(blend_radius), True)
            if not features.add(feature_input):
                raise RuntimeError("Could not blend the butterfly reinforcement")
        centers.append((seam, center_height))
    if centers:
        upper = thickness+sum(extra for extra in additions if extra > 0)
        lower = sum(extra for extra in additions if extra < 0)
        _cut_butterflies(model, centers, upper, lower-upper, body, outline, clearance)


def _side_butterfly_pads(model, body, start, end, side):
    sections = panel_segments(S.CORNER_COLUMN_LENGTH,
                              S.ASSEMBLED_LENGTH-S.CORNER_COLUMN_LENGTH,
                              fractions=S.SIDE_PANEL_SECTION_FRACTIONS)
    extra = S.SIDE_BUTTERFLY_TOTAL_THICKNESS-S.PANEL_THICKNESS
    _butterfly_pads(model, body, start, end, sections, S.PANEL_THICKNESS,
                    (extra if side == "near" else -extra,),
                    S.SIDE_BUTTERFLY_CENTER_HEIGHT, S.SIDE_BUTTERFLY_OUTLINE,
                    S.SIDE_BUTTERFLY_CLEARANCE, S.SIDE_BUTTERFLY_MIN_WEB,
                    S.SIDE_BUTTERFLY_BLEND_RADIUS)


def _strap_patch(model, panel_start, strap_center, side):
    left = strap_center-S.STRAP_REINFORCEMENT_WIDTH/2
    right = left+S.STRAP_REINFORCEMENT_WIDTH
    bottom = S.STRAP_REINFORCEMENT_BOTTOM-S.FLOOR_THICKNESS
    radius = S.STRAP_REINFORCEMENT_RADIUS
    if radius <= 0 or 2*radius >= S.STRAP_REINFORCEMENT_WIDTH:
        raise ValueError("Invalid strap reinforcement radius")
    profile = longitudinal_profile(panel_start+left, panel_start+right)
    if min(point[1] for segment in profile for point in (segment[0], segment[2])) <= bottom+radius:
        raise ValueError("The strap reinforcement does not fit under the wall profile")
    z = S.PANEL_THICKNESS-0.05 if side == "near" else 0.05
    sketch = model.root.sketches.add(model.plane(model.root.xYConstructionPlane, z))
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    p = model.point
    lines.addByTwoPoints(p(left+radius, bottom), p(right-radius, bottom))
    arcs.addByThreePoints(
        p(right-radius, bottom),
        p(right-radius+radius/math.sqrt(2), bottom+radius-radius/math.sqrt(2)),
        p(right, bottom+radius))
    lines.addByTwoPoints(p(right, bottom+radius), p(right, profile[-1][2][1]))
    for first, middle, last in reversed(profile):
        a = p(last[0]-panel_start, last[1])
        b = p(first[0]-panel_start, first[1])
        if middle is None:
            lines.addByTwoPoints(a, b)
        else:
            arcs.addByThreePoints(a, p(middle[0]-panel_start, middle[1]), b)
    lines.addByTwoPoints(p(left, profile[0][0][1]), p(left, bottom+radius))
    arcs.addByThreePoints(
        p(left, bottom+radius),
        p(left+radius-radius/math.sqrt(2), bottom+radius-radius/math.sqrt(2)),
        p(left+radius, bottom))
    depth = S.RAIL_EXTRA+0.05
    model.extrude(sketch, depth if side == "near" else -depth,
                  model.ops.JoinFeatureOperation)


def _side_panel(model, start, end, side, exploded):
    length = end-start
    tenons = finger_tenons(length, seam=S.HALF_LENGTH-start)
    left_tongue = abs(start-S.CORNER_COLUMN_LENGTH) < 1e-6
    right_tongue = abs(end-(S.ASSEMBLED_LENGTH-S.CORNER_COLUMN_LENGTH)) < 1e-6

    is_outer_segment = start < 50 or end > S.ASSEMBLED_LENGTH-50
    strap_global_x = (S.STRAP_PANEL_SLOT_X if start < S.HALF_LENGTH else
                      S.ASSEMBLED_LENGTH-S.STRAP_PANEL_SLOT_X)
    strap_center = strap_global_x-start
    slot_here = is_outer_segment and 0 <= strap_center <= length
    local_z = S.FLOOR_THICKNESS + (8 if exploded else 0)
    world_y = (S.PANEL_THICKNESS if side == "near"
               else S.LAYER_WIDTH)
    rotation = _rotation_x(math.pi/2)

    def build():
        if slot_here and S.LONGITUDINAL_SWOOP_START_X < (
                S.STRAP_PANEL_SLOT_X+S.STRAP_PANEL_SLOT_WIDTH/2):
            raise ValueError("The sidewall swoop intersects the strap opening")
        body = _new_longitudinal_panel_body(
            model, f"Side panel {start:.2f}-{end:.2f} {side}",
            start, end, tenons, S.PANEL_THICKNESS,
            left_tongue, right_tongue, S.PANEL_THICKNESS,
        )
        _chamfer_finger_tips(model, body, tenons, S.PANEL_THICKNESS)
        _side_butterfly_pads(model, body, start, end, side)
        field = (
            S.VORONOI_FIELD_MARGIN,
            S.PANEL_BOTTOM_RAIL_HEIGHT,
            length-S.VORONOI_FIELD_MARGIN,
            S.DIVIDER_PANEL_MAIN_TOP_Z-S.FLOOR_THICKNESS
            -S.SIDE_PANEL_TOP_RAIL_HEIGHT+S.VORONOI_LIGAMENT_MIN/2,
        )
        openings = voronoi_openings(field) if S.ENABLE_WALL_LIGHTENING else ()
        if slot_here:
            patch_x = strap_center-S.STRAP_REINFORCEMENT_WIDTH/2
            patch_y = S.STRAP_REINFORCEMENT_BOTTOM-S.FLOOR_THICKNESS
            openings = tuple(
                polygon for polygon in openings
                if not (
                    max(point[0] for point in polygon) > patch_x-4
                    and min(point[0] for point in polygon)
                    < patch_x+S.STRAP_REINFORCEMENT_WIDTH+4
                    and max(point[1] for point in polygon) > patch_y-4
                )
            )
        _cut_panel_polygons(model, body, openings, S.PANEL_THICKNESS)
        if slot_here:
            _strap_patch(model, start, strap_center, side)
            slot_start_z = (S.PANEL_THICKNESS+S.RAIL_EXTRA
                            if side == "near" else S.PANEL_THICKNESS)
            slot = model.rect(
                strap_center-S.STRAP_PANEL_SLOT_WIDTH/2,
                S.DEPTH-11-S.FLOOR_THICKNESS,
                S.STRAP_PANEL_SLOT_WIDTH, S.STRAP_PANEL_SLOT_HEIGHT,
                slot_start_z, S.STRAP_PANEL_SLOT_RADIUS,
            )
            model.extrude(
                slot, -(S.PANEL_THICKNESS+S.RAIL_EXTRA),
                model.ops.CutFeatureOperation, [body],
            )

    translation_y = world_y + (8 if exploded and side == "near" else
                               -8 if exploded else 0)
    return _panel_occurrence(
        model, f"Sidewall {side} {start:.1f}-{end:.1f}",
        start, translation_y, local_z, rotation, build,
    )


def _end_panel_body(model):
    start = S.CORNER_COLUMN_LENGTH
    end = S.LAYER_WIDTH-S.CORNER_COLUMN_LENGTH
    length = end-start
    height = S.PANEL_HEIGHT
    tenons = finger_tenons(length)
    outline = _outline_points(
        length, height, tenons, height,
        left_tongue=True, right_tongue=True,
    )
    centers = tuple(center-start for center in legacy.interior_divider_centers())
    body = _new_panel_body(
        model, "End wall panel with divider receivers", outline,
        S.END_PANEL_THICKNESS,
    )
    _chamfer_finger_tips(model, body, tenons, S.END_PANEL_THICKNESS)
    for center in centers:
        pad = model.rect(
            center-S.END_RECEIVER_LOCAL_THICKNESS/2,
            0,
            S.END_RECEIVER_LOCAL_THICKNESS,
            height,
            S.END_PANEL_THICKNESS-0.05,
        )
        model.extrude(
            pad, S.END_RECEIVER_LOCAL_THICKNESS-S.END_PANEL_THICKNESS+0.05,
            model.ops.JoinFeatureOperation,
        )
    _blend_end_receivers(model, body, centers)
    _round_end_receiver_corners(model, body, centers)
    receiver_cuts = [
        (center-S.END_RECEIVER_WIDTH/2, 0,
         S.END_RECEIVER_WIDTH, height)
        for center in centers
    ]
    _cut_rectangles(
        model, receiver_cuts, S.END_RECEIVER_LOCAL_THICKNESS-S.END_PANEL_THICKNESS,
        [body], sketch_z=S.END_PANEL_THICKNESS,
    )
    _cut_endwall_top(model, body, length)
    _round_endwall_top(model, body, length, centers)
    if S.END_DISH_ENABLED:
        _dish_endwall(model, body, length, centers)
    openings = []
    lane_width = S.SWIM_LANE_CLEAR_WIDTH
    divider_local = tuple(
        center-start for center in legacy.interior_divider_centers()
    )
    for lane in range(S.SWIM_LANE_COUNT if S.ENABLE_WALL_LIGHTENING else 0):
        lane_left = max(
            0.0,
            S.LAYER_WALL
            + lane*(lane_width+S.INTERIOR_DIVIDER_THICKNESS)-start,
        )
        lane_right = min(
            length,
            S.LAYER_WALL
            + lane*(lane_width+S.INTERIOR_DIVIDER_THICKNESS)
            + lane_width-start,
        )
        field_left = lane_left+S.VORONOI_FIELD_MARGIN
        field_right = lane_right-S.VORONOI_FIELD_MARGIN
        if lane > 0:
            field_left = max(
                field_left,
                divider_local[lane-1]
                + S.END_RECEIVER_LOCAL_THICKNESS/2
                + S.VORONOI_LIGAMENT_MIN/2,
            )
        if lane < S.SWIM_LANE_COUNT-1:
            field_right = min(
                field_right,
                divider_local[lane]
                - S.END_RECEIVER_LOCAL_THICKNESS/2
                - S.VORONOI_LIGAMENT_MIN/2,
            )
        openings.extend(voronoi_openings((
            field_left, S.PANEL_BOTTOM_RAIL_HEIGHT,
            field_right,
            height-S.END_PANEL_TOP_RAIL_HEIGHT
            -S.VORONOI_LIGAMENT_MIN/2,
        ), columns=2, rows=2))
    if S.ENABLE_WALL_LIGHTENING:
        _cut_panel_polygons(model, body, openings, S.END_RECEIVER_LOCAL_THICKNESS)
    return body


def _end_panel(model, exploded=False):
    start = S.CORNER_COLUMN_LENGTH
    return _panel_occurrence(
        model, "End wall panel",
        8 if exploded else 0, start,
        S.FLOOR_THICKNESS+(8 if exploded else 0), _rotation_cyclic(),
        lambda: _end_panel_body(model),
    )


def _divider_panel(model, start, end, divider_index, exploded):
    length = end-start
    tenons = finger_tenons(length, seam=S.HALF_LENGTH-start)
    panel_start = S.HALF_END_WALL+S.END_RECEIVER_LOCAL_THICKNESS
    panel_end = S.ASSEMBLED_LENGTH-panel_start
    left_tongue = abs(start-panel_start) < 1e-6
    right_tongue = abs(end-panel_end) < 1e-6

    center_y = legacy.interior_divider_centers()[divider_index]
    rotation = _rotation_x(math.pi/2)
    y = center_y+S.DIVIDER_PANEL_THICKNESS/2
    if exploded:
        y += 6 if divider_index % 2 == 0 else -6

    def build():
        body = _new_longitudinal_panel_body(
            model, f"Swim divider {divider_index+1} {start:.1f}-{end:.1f}",
            start, end, tenons, S.DIVIDER_PANEL_THICKNESS,
            left_tongue, right_tongue, S.END_RECEIVER_LOCAL_THICKNESS,
        )
        _chamfer_finger_tips(model, body, tenons, S.DIVIDER_PANEL_THICKNESS)
        sections = panel_segments(
            panel_start, panel_end, fractions=S.DIVIDER_PANEL_SECTION_FRACTIONS)
        extra = (S.DIVIDER_BUTTERFLY_TOTAL_THICKNESS-S.DIVIDER_PANEL_THICKNESS)/2
        _butterfly_pads(
            model, body, start, end, sections, S.DIVIDER_PANEL_THICKNESS,
            (extra, -extra), S.DIVIDER_BUTTERFLY_CENTER_HEIGHT,
            S.DIVIDER_BUTTERFLY_OUTLINE, S.DIVIDER_BUTTERFLY_CLEARANCE,
            S.DIVIDER_BUTTERFLY_MIN_WEB, S.DIVIDER_BUTTERFLY_BLEND_RADIUS)
        circles = list(S.DIVIDER_CIRCLES)
        circles.extend(
            (S.ASSEMBLED_LENGTH-x, z, radius)
            for x, z, radius in S.DIVIDER_CIRCLES
        )
        if S.ENABLE_WALL_LIGHTENING:
            sketch = model.root.sketches.add(model.root.xYConstructionPlane)
            for x, z, radius in circles:
                if start+radius < x < end-radius:
                    point = model.point(x-start, z-S.FLOOR_THICKNESS)
                    sketch.sketchCurves.sketchCircles.addByCenterRadius(
                        point, radius/10,
                    )
            if sketch.profiles.count:
                model.extrude(
                    sketch, S.DIVIDER_PANEL_THICKNESS+0.1,
                    model.ops.CutFeatureOperation, [body],
                )

    return _panel_occurrence(
        model, f"Divider {divider_index+1} {start:.1f}-{end:.1f}",
        start, y, S.FLOOR_THICKNESS+(8 if exploded else 0),
        rotation, build,
    )


def _tote(model):
    occurrence = _component(
        model.root, "Ghost tote",
        (S.ASSEMBLED_LENGTH-S.TOTE_LENGTH)/2-S.TOTE_WALL,
        (S.LAYER_WIDTH-S.TOTE_WIDTH)/2-S.TOTE_WALL,
        -S.TOTE_WALL,
    )
    previous = model.root
    model.root = occurrence.component
    try:
        outer = model.rect(
            0, 0, S.TOTE_LENGTH+2*S.TOTE_WALL,
            S.TOTE_WIDTH+2*S.TOTE_WALL, 0,
        )
        model.extrude(
            outer, S.TOTE_HEIGHT+S.TOTE_WALL,
            model.ops.NewBodyFeatureOperation,
        )
        inner = model.rect(
            S.TOTE_WALL, S.TOTE_WALL, S.TOTE_LENGTH,
            S.TOTE_WIDTH, S.TOTE_HEIGHT+S.TOTE_WALL,
        )
        model.extrude(
            inner, -S.TOTE_HEIGHT,
            model.ops.CutFeatureOperation,
        )
        for body in model.root.bRepBodies:
            body.opacity = 0.12
    finally:
        model.root = previous


def _bottles(model):
    mixes = ((133.350, 114.300), (117.475, 107.950),
             (104.775, 82.550), (82.550, 53.975))
    centers = legacy.swim_lane_centers()
    for lane, lengths in enumerate(mixes):
        x = S.HALF_END_WALL+S.PANEL_THICKNESS+1
        for index, length in enumerate(lengths):
            occurrence = _component(
                model.root, f"Ghost bottle L{lane+1}-{index+1}",
                x, centers[lane], S.FLOOR_THICKNESS+S.MOCK_DIAMETER/2,
            )
            previous = model.root
            model.root = occurrence.component
            try:
                legacy.bottle(model, length)
                for body in model.root.bRepBodies:
                    body.opacity = S.BOTTLE_OPACITY
            finally:
                model.root = previous
            x += length+5


def _build_layer(model):
    if model.tracker:
        model.tracker.stage("V14 modular assembly", "Generating modular base halves")
    base = _build_base(model)
    second = model.root.occurrences.addExistingComponent(
        base.component,
        legacy.transform(S.ASSEMBLED_LENGTH, S.LAYER_WIDTH, 0, math.pi),
    )
    second.component.name = "Rotated identical base half"

    side_sections = panel_segments(
        S.CORNER_COLUMN_LENGTH,
        S.ASSEMBLED_LENGTH-S.CORNER_COLUMN_LENGTH,
        fractions=S.SIDE_PANEL_SECTION_FRACTIONS,
    )
    divider_sections = panel_segments(
        S.HALF_END_WALL+S.END_RECEIVER_LOCAL_THICKNESS,
        S.ASSEMBLED_LENGTH-S.HALF_END_WALL-S.END_RECEIVER_LOCAL_THICKNESS,
        fractions=S.DIVIDER_PANEL_SECTION_FRACTIONS,
    )
    for side in ("near", "far"):
        for start, end in side_sections:
            _side_panel(model, start, end, side, S.SHOW_EXPLODED)

    _end_panel(model, S.SHOW_EXPLODED)
    far_end_rotation = adsk.core.Matrix3D.create()
    far_axis = adsk.core.Vector3D.create(1, -1, -1)
    far_axis.normalize()
    far_end_rotation.setToRotation(
        2*math.pi/3, far_axis,
        adsk.core.Point3D.create(0, 0, 0),
    )
    _panel_occurrence(
        model, "Opposite end wall panel",
        S.ASSEMBLED_LENGTH+(8 if S.SHOW_EXPLODED else 0),
        S.LAYER_WIDTH-S.CORNER_COLUMN_LENGTH,
        S.FLOOR_THICKNESS+(8 if S.SHOW_EXPLODED else 0),
        far_end_rotation,
        lambda: _end_panel_body(model),
    )

    for index in range(S.SWIM_LANE_COUNT-1):
        for start, end in divider_sections:
            _divider_panel(
                model, start, end, index, S.SHOW_EXPLODED
            )

    if S.SHOW_BOTTLES:
        _bottles(model)
    if model.tracker:
        model.tracker.stage("V14 modular assembly", "Assembly geometry complete")
    model.app.activeViewport.fit()
    model.app.activeViewport.refresh()
    adsk.doEvents()


def create(model):
    root = model.root
    if S.PART not in ("assembled", "stacked"):
        raise ValueError("V14 PART must be 'assembled' or 'stacked'")
    summary = static_clearance_summary()
    if model.tracker:
        model.tracker.stage(
            "Static dimension review",
            "Static dimensions only; Fusion fit and printing remain unverified",
        )
        model.tracker.log.operation_complete(
            "Static dimension review",
            (
                f"Base fits bed={summary['base_fits_printer_bed']}; "
                f"tote width interference={summary['tote_width_interference']:.2f} mm; "
                f"bottle vertical clearance={summary['bottle_vertical_clearance']:.3f} mm; "
                f"three-layer tote lid clearance={summary['tote_lid_clearance']:.3f} mm"
            ),
            0.0,
        )
    layer_offsets = (
        (0, S.LAYER_PITCH, 2*S.LAYER_PITCH)
        if S.PART == "stacked" else (0,)
    )
    try:
        for index, z in enumerate(layer_offsets, start=1):
            layer = _component(root, f"Modular layer {index}", z=z)
            previous = model.root
            model.root = layer.component
            try:
                _build_layer(model)
            finally:
                model.root = previous
        if S.SHOW_TOTE:
            _tote(model)
    finally:
        model.root = root
