"""V14 modular base, wall-panel and swim-divider assembly."""

import math
import time
import adsk.core

from .. import config as S
from ..geometry import lattice
from ..geometry.modular import (
    finger_tenons,
    panel_segments,
    static_clearance_summary,
    side_sweep_height,
    voronoi_openings,
)
from ..geometry.dividers import transition_arc_points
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


def _global_finger_slots(segments, world_start=0, mapping=None):
    intervals = []
    for start, end in segments:
        for left, right in finger_tenons(end-start):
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

    _cut_rectangles(
        model, local_rectangles, -S.FLOOR_THICKNESS, [body],
        sketch_z=S.FLOOR_THICKNESS,
    )


def _corner_receiver_rectangles():
    rectangles = []
    side_width = S.PANEL_THICKNESS+S.PANEL_RECEIVER_CLEARANCE
    end_width = S.END_PANEL_THICKNESS+S.PANEL_RECEIVER_CLEARANCE
    depth = S.PANEL_THICKNESS+S.PANEL_RECEIVER_CLEARANCE
    seam_depth = S.CORNER_COLUMN_LENGTH
    end_depth = S.END_PANEL_THICKNESS+S.PANEL_RECEIVER_CLEARANCE
    half_length = S.HALF_LENGTH
    width = S.LAYER_WIDTH
    for x in (0, half_length-S.CORNER_COLUMN_LENGTH):
        for y in (0, width-S.CORNER_COLUMN_WIDTH):
            side_x = (S.CORNER_COLUMN_LENGTH-depth
                      if x == 0 else x)
            side_depth = depth if x == 0 else seam_depth
            side_center = (S.PANEL_THICKNESS/2
                           if y == 0 else width-S.PANEL_THICKNESS/2)
            side_y = max(0, side_center-side_width/2)
            if y != 0:
                side_y = width-side_width
            rectangles.append((side_x, side_y, side_depth, side_width))
            if x == 0:
                end_x = 0
                end_y = (S.CORNER_COLUMN_WIDTH-end_depth if y == 0
                         else width-S.CORNER_COLUMN_WIDTH)
                rectangles.append((end_x, end_y, end_width, end_depth))
    return rectangles


def _corner_column(model, x, y):
    if x != 0:
        return legacy.block(
            model, x, y, S.CORNER_COLUMN_LENGTH,
            S.CORNER_COLUMN_WIDTH, S.FLOOR_THICKNESS-0.05,
            S.CORNER_COLUMN_HEIGHT+0.05,
        )
    sketch = model.root.sketches.add(
        model.plane(model.root.xYConstructionPlane,
                    S.FLOOR_THICKNESS-0.05)
    )
    p = model.point
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    r = S.CORNER_RADIUS
    if y == 0:
        arcs.addByThreePoints(
            p(x, y+r), p(x+r-r/math.sqrt(2), y+r-r/math.sqrt(2)),
            p(x+r, y),
        )
        lines.addByTwoPoints(p(x+r, y), p(x+S.CORNER_COLUMN_LENGTH, y))
        lines.addByTwoPoints(
            p(x+S.CORNER_COLUMN_LENGTH, y),
            p(x+S.CORNER_COLUMN_LENGTH, y+S.CORNER_COLUMN_WIDTH),
        )
        lines.addByTwoPoints(
            p(x+S.CORNER_COLUMN_LENGTH, y+S.CORNER_COLUMN_WIDTH),
            p(x, y+S.CORNER_COLUMN_WIDTH),
        )
        lines.addByTwoPoints(p(x, y+S.CORNER_COLUMN_WIDTH), p(x, y+r))
    else:
        arcs.addByThreePoints(
            p(x, y+S.CORNER_COLUMN_WIDTH-r),
            p(x+r-r/math.sqrt(2), y+S.CORNER_COLUMN_WIDTH-r+r/math.sqrt(2)),
            p(x+r, y+S.CORNER_COLUMN_WIDTH),
        )
        lines.addByTwoPoints(
            p(x+r, y+S.CORNER_COLUMN_WIDTH),
            p(x+S.CORNER_COLUMN_LENGTH, y+S.CORNER_COLUMN_WIDTH),
        )
        lines.addByTwoPoints(
            p(x+S.CORNER_COLUMN_LENGTH, y+S.CORNER_COLUMN_WIDTH),
            p(x+S.CORNER_COLUMN_LENGTH, y),
        )
        lines.addByTwoPoints(
            p(x+S.CORNER_COLUMN_LENGTH, y), p(x, y)
        )
        lines.addByTwoPoints(
            p(x, y), p(x, y+S.CORNER_COLUMN_WIDTH-r)
        )
    return model.extrude(
        sketch, S.CORNER_COLUMN_HEIGHT+0.05,
        model.ops.JoinFeatureOperation,
    )


def _build_base(model):
    component = _component(model.root, "V14 base half")
    root = model.root
    model.root = component.component
    try:
        legacy.perimeter_base(model)
        body = model.root.bRepBodies.item(0)
        for x in (0, S.HALF_LENGTH-S.CORNER_COLUMN_LENGTH):
            for y in (0, S.LAYER_WIDTH-S.CORNER_COLUMN_WIDTH):
                _corner_column(model, x, y)
        for center_y in legacy.interior_divider_centers():
            base_width = (S.INTERIOR_DIVIDER_THICKNESS
                          + 2*S.DIVIDER_BASE_FILLET_RADIUS)
            legacy.block(
                model, S.HALF_END_WALL-0.05, center_y-base_width/2,
                S.HALF_LENGTH-S.HALF_END_WALL+0.05, base_width,
                S.FLOOR_THICKNESS, -S.FLOOR_THICKNESS,
            )
            legacy.concave_fillet(
                model, center_y, S.DIVIDER_BASE_FILLET_RADIUS
            )
        legacy.block(
            model, S.HALF_LENGTH-S.SEAM_BEAM_WIDTH, 0,
            S.SEAM_BEAM_WIDTH, S.LAYER_WIDTH, 0, S.FLOOR_THICKNESS,
        )
        lattice.create_floor(model)
        body = model.root.bRepBodies.item(0)
        _base_slots(model, body)
        body = model.root.bRepBodies.item(0)
        _cut_rectangles(model, _corner_receiver_rectangles(),
                        S.CORNER_COLUMN_HEIGHT, [body],
                        sketch_z=S.FLOOR_THICKNESS)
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
        if not S.PANEL_FINGER_DEPTH < y < S.PANEL_HEIGHT-tolerance:
            continue
        if not (
            abs(z-S.END_PANEL_THICKNESS) < tolerance
            or abs(z-S.END_RECEIVER_LOCAL_THICKNESS) < tolerance
        ):
            continue
        if any(abs(abs(x-center)-half_width) < tolerance for center in centers):
            edges.add(edge)
    if edges.count < 12:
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


def _side_panel(model, start, end, side, exploded):
    length = end-start
    height = S.PANEL_HEIGHT
    tenons = finger_tenons(length)
    left_tongue = abs(start-S.CORNER_COLUMN_LENGTH) < 1e-6
    right_tongue = abs(end-(S.ASSEMBLED_LENGTH-S.CORNER_COLUMN_LENGTH)) < 1e-6

    def top(x):
        return side_sweep_height(x, length, height)

    outline = _outline_points(length, height, tenons, top,
                              left_tongue, right_tongue)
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
        body = _new_panel_body(
            model, f"Side panel {start:.2f}-{end:.2f} {side}",
            outline, S.PANEL_THICKNESS,
        )
        field = (
            S.VORONOI_FIELD_MARGIN,
            S.PANEL_BOTTOM_RAIL_HEIGHT,
            length-S.VORONOI_FIELD_MARGIN,
            height-S.SIDE_PANEL_SWEEP_DEPTH
            -S.SIDE_PANEL_TOP_RAIL_HEIGHT+S.VORONOI_LIGAMENT_MIN/2,
        )
        openings = voronoi_openings(field)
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
            patch_x = strap_center-S.STRAP_REINFORCEMENT_WIDTH/2
            patch_y = S.STRAP_REINFORCEMENT_BOTTOM-S.FLOOR_THICKNESS
            patch_z = (S.PANEL_THICKNESS-0.05 if side == "near"
                       else 0.05)
            patch_depth = S.RAIL_EXTRA+0.05
            if side == "far":
                patch_depth = -patch_depth
            patch = model.rect(
                patch_x, patch_y, S.STRAP_REINFORCEMENT_WIDTH,
                16.0, patch_z,
                S.STRAP_REINFORCEMENT_RADIUS,
            )
            model.extrude(
                patch, patch_depth,
                model.ops.JoinFeatureOperation,
            )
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
    for center in centers:
        pad = model.rect(
            center-S.END_RECEIVER_LOCAL_THICKNESS/2,
            S.PANEL_FINGER_DEPTH,
            S.END_RECEIVER_LOCAL_THICKNESS,
            height-S.PANEL_FINGER_DEPTH,
            S.END_PANEL_THICKNESS-0.05,
        )
        model.extrude(
            pad, S.END_RECEIVER_LOCAL_THICKNESS-S.END_PANEL_THICKNESS+0.05,
            model.ops.JoinFeatureOperation,
        )
    receiver_cuts = [
        (center-S.END_RECEIVER_WIDTH/2, S.PANEL_FINGER_DEPTH,
         S.END_RECEIVER_WIDTH, height-S.PANEL_FINGER_DEPTH)
        for center in centers
    ]
    _cut_rectangles(
        model, receiver_cuts, S.END_RECEIVER_LOCAL_THICKNESS,
        [body],
    )
    _blend_end_receivers(model, body, centers)
    openings = []
    lane_width = S.SWIM_LANE_CLEAR_WIDTH
    divider_local = tuple(
        center-start for center in legacy.interior_divider_centers()
    )
    for lane in range(S.SWIM_LANE_COUNT):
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


def _arc_samples(start, middle, end, count=8):
    def circle_center(a, b, c):
        determinant = 2*(a[0]*(b[1]-c[1])+b[0]*(c[1]-a[1])
                         +c[0]*(a[1]-b[1]))
        if abs(determinant) < 1e-9:
            raise ValueError("Divider transition arc points are collinear")
        aa, bb, cc = (a[0]**2+a[1]**2, b[0]**2+b[1]**2,
                      c[0]**2+c[1]**2)
        return (
            (aa*(b[1]-c[1])+bb*(c[1]-a[1])+cc*(a[1]-b[1]))/determinant,
            (aa*(c[0]-b[0])+bb*(a[0]-c[0])+cc*(b[0]-a[0]))/determinant,
        )

    cx, cy = circle_center(start, middle, end)
    a0 = math.atan2(start[1]-cy, start[0]-cx)
    am = math.atan2(middle[1]-cy, middle[0]-cx)
    a1 = math.atan2(end[1]-cy, end[0]-cx)
    ccw = (am-a0) % (2*math.pi) <= (a1-a0) % (2*math.pi)
    delta = (a1-a0) % (2*math.pi) if ccw else -((a0-a1) % (2*math.pi))
    radius = math.hypot(start[0]-cx, start[1]-cy)
    return tuple(
        (cx+radius*math.cos(a0+delta*i/count),
         cy+radius*math.sin(a0+delta*i/count))
        for i in range(count+1)
    )


def _divider_height(global_x):
    local_end = global_x if global_x <= S.HALF_LENGTH else S.ASSEMBLED_LENGTH-global_x
    if local_end <= S.HALF_END_WALL+S.RAISED_END_FLAT_LENGTH:
        return S.PANEL_HEIGHT
    arc_start = S.HALF_END_WALL+S.RAISED_END_FLAT_LENGTH
    arc_end = arc_start+S.RAISED_END_TRANSITION_LENGTH
    bottom = S.DIVIDER_PANEL_MAIN_TOP_Z-S.FLOOR_THICKNESS
    if local_end >= arc_end:
        return bottom
    points = transition_arc_points(
        arc_start, S.PANEL_HEIGHT, bottom,
        S.RAISED_END_TRANSITION_LENGTH,
    )
    arc1 = _arc_samples(points[0], points[1], points[2])
    arc2 = _arc_samples(points[2], points[3], points[4])
    sequence = arc1+arc2[1:]
    for (x0, z0), (x1, z1) in zip(sequence, sequence[1:]):
        if x0-1e-9 <= local_end <= x1+1e-9:
            ratio = (local_end-x0)/(x1-x0)
            return z0+ratio*(z1-z0)
    return bottom


def _divider_panel(model, start, end, divider_index, exploded):
    length = end-start
    height = S.PANEL_HEIGHT
    tenons = finger_tenons(length)
    panel_start = S.HALF_END_WALL+S.END_RECEIVER_LOCAL_THICKNESS
    panel_end = S.ASSEMBLED_LENGTH-panel_start
    left_tongue = abs(start-panel_start) < 1e-6
    right_tongue = abs(end-panel_end) < 1e-6

    def top(local_x):
        return _divider_height(start+local_x)

    outline = _outline_points(
        length, height, tenons, top, left_tongue, right_tongue,
        S.END_RECEIVER_LOCAL_THICKNESS,
    )
    center_y = legacy.interior_divider_centers()[divider_index]
    rotation = _rotation_x(math.pi/2)
    y = center_y+S.DIVIDER_PANEL_THICKNESS/2
    if exploded:
        y += 6 if divider_index % 2 == 0 else -6

    def build():
        body = _new_panel_body(
            model, f"Swim divider {divider_index+1} {start:.1f}-{end:.1f}",
            outline, S.DIVIDER_PANEL_THICKNESS,
        )
        circles = list(S.DIVIDER_CIRCLES)
        circles.extend(
            (S.ASSEMBLED_LENGTH-x, z, radius)
            for x, z, radius in S.DIVIDER_CIRCLES
        )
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
