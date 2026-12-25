"""Shared flat panel sketches and machining operations."""

import math
import adsk.core
from ... import config as S
from ...geometry.modular import (
    longitudinal_profile,
)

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
                                 left_tongue, right_tongue, tongue_depth, profile=None, end_tenons=()):
    organic = profile is not None
    profile = longitudinal_profile(start, end) if profile is None else profile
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
    if not organic and ((left_tongue and abs(first[1]-S.PANEL_HEIGHT) > 1e-6)
            or (right_tongue and abs(last[1]-S.PANEL_HEIGHT) > 1e-6)):
        raise ValueError("Panel end tongues require a full-height profile")
    def end_edge(x, height, tongue, direction, ascending):
        points = [(x, 0)]
        if tongue:
            for lo, hi in end_tenons:
                if not 0 < lo < hi < height:
                    raise ValueError("End tenon exceeds panel outline")
                points.extend(((x,lo),(x+direction*tongue_depth,lo),
                               (x+direction*tongue_depth,hi),(x,hi)))
        points.append((x,height))
        if not ascending:
            points.reverse()
        for a,b in zip(points,points[1:]):
            line(a,b)

    if end_tenons:
        left, right = start, end
        end_edge(left, first[1], left_tongue, -1, True)
    else:
        line((left, 0), (left, first[1]))
        line((left, first[1]), first)
    for arc_start, middle, arc_end in profile:
        if middle is None:
            line(arc_start, arc_end)
        else:
            arcs.addByThreePoints(point(arc_start), point(middle), point(arc_end))
    if end_tenons:
        end_edge(right, last[1], right_tongue, 1, False)
    else:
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


def cut_rounded_openings(model, body, cells, lower_z, upper_z):
    """Cut all closed rounded contours in one sketch and one extrusion."""
    if not cells:
        return
    from ...geometry.floor_build import _draw_opening
    sketch = model.root.sketches.add(model.plane(model.root.xYConstructionPlane, lower_z))
    sketch.isComputeDeferred = True
    try:
        for index, corners in enumerate(cells, 1):
            if model.tracker and model.tracker.cancelled:
                raise RuntimeError("Wall opening generation cancelled")
            _draw_opening(model, sketch, corners)
    finally:
        sketch.isComputeDeferred = False
    if sketch.profiles.count != len(cells):
        raise RuntimeError(f"Expected {len(cells)} wall openings; found {sketch.profiles.count}")
    model.extrude(sketch, upper_z-lower_z, model.ops.CutFeatureOperation, [body])
