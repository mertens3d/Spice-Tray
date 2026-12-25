"""Build either perforated floor slab, then join the unchanged protected structure."""

import time
import adsk.core

from .. import config as S
from .floor_pattern import opening_centers, rounded_diamond_corners
from .floor_voronoi import rounded_floor_cells

def openings(pattern):
    """Evaluate complete closed outline geometry before creating Fusion features."""
    if S.RIB_WIDTH <= 0 or S.RIB_DEPTH <= 0:
        raise ValueError("RIB_WIDTH and RIB_DEPTH must be positive")
    if pattern == "voronoi":
        result = rounded_floor_cells()
    elif pattern == "diamond":
        if not 15 <= S.FLOOR_CLEAR_OPENING <= 20:
            raise ValueError("FLOOR_CLEAR_OPENING must be between 15 and 20 mm")
        centers = opening_centers(S.HALF_LENGTH, S.LAYER_WIDTH,
                                  S.RIB_WIDTH, S.FLOOR_CLEAR_OPENING)
        result = tuple(rounded_diamond_corners(x, y, S.FLOOR_CLEAR_OPENING,
                                               S.FLOOR_OPENING_CORNER_RADIUS)
                       for x, y in centers)
    else:
        raise ValueError(f"Unknown FLOOR_PATTERN: {pattern!r}; use 'diamond' or 'voronoi'")
    if not result:
        raise RuntimeError("Floor generator produced no openings")
    return result

def _draw_opening(model, sketch, corners):
    arcs = sketch.sketchCurves.sketchArcs
    lines = sketch.sketchCurves.sketchLines
    for i, (a, mid, b) in enumerate(corners):
        arcs.addByThreePoints(model.point(*a), model.point(*mid), model.point(*b))
        lines.addByTwoPoints(model.point(*b), model.point(*corners[(i+1)%len(corners)][0]))

def _check_cancelled(tracker):
    if tracker and tracker.cancelled:
        raise RuntimeError("SpiceTray run cancelled by user")

def _sketch_openings(model, cells, pattern):
    tracker = model.tracker
    stage = f"{pattern.title()} lattice sketch generation"
    if tracker:
        tracker.stage(stage, "Generating rounded floor openings", maximum=len(cells))
        _check_cancelled(tracker)
    sketch = model.root.sketches.add(model.root.xYConstructionPlane)
    sketch.isComputeDeferred = True
    try:
        for i, corners in enumerate(cells, 1):
            if tracker:
                tracker.item(i, f"Generating {pattern} opening {i} of {len(cells)}", stage)
                _check_cancelled(tracker)
            _draw_opening(model, sketch, corners)
        if tracker:
            tracker.log.operation_start(stage, "Compute rounded opening sketch and profiles")
            adsk.doEvents()
        started = time.monotonic()
    finally:
        sketch.isComputeDeferred = False
    if tracker:
        tracker.log.operation_complete(stage, "Compute rounded opening sketch and profiles",
                                       time.monotonic()-started)
    _check_cancelled(tracker)
    count = sketch.profiles.count
    if count != len(cells):
        raise RuntimeError(f"Expected {len(cells)} floor opening profiles, found {count}")
    return sketch

def _join_slab(model, protected, cut):
    tools = adsk.core.ObjectCollection.create()
    for body in cut.bodies:
        tools.add(body)
    if not tools.count:
        raise RuntimeError("Floor cut did not return any slab bodies")
    tracker = model.tracker
    if tracker:
        tracker.stage("Final body assembly", "Joining perforated floor to protected structure")
        _check_cancelled(tracker)
        tracker.log.operation_start("Boolean operations", "Join perforated floor to structure")
        adsk.doEvents()
    started = time.monotonic()
    combines = model.root.features.combineFeatures
    combine_input = combines.createInput(protected, tools)
    combine_input.operation = model.ops.JoinFeatureOperation
    combine_input.isKeepToolBodies = False
    if not combines.add(combine_input):
        raise RuntimeError("Could not join the perforated floor to the structure")
    bodies = model.root.bRepBodies
    if bodies.count != 1 or not bodies.item(0).isSolid:
        raise RuntimeError("Perforated floor and protected structure must form one solid")
    if tracker:
        tracker.log.operation_complete("Boolean operations", "Join perforated floor to structure",
                                       time.monotonic()-started)
        adsk.doEvents()

def create_floor(model, pattern):
    cells = openings(pattern)
    protected = model.root.bRepBodies.item(0)
    slab_sketch = model.rounded_left_end_rect(
        0, 0, S.HALF_LENGTH, S.LAYER_WIDTH, 0, S.CORNER_RADIUS)
    slab = model.extrude(slab_sketch, S.RIB_DEPTH,
                         model.ops.NewBodyFeatureOperation).bodies.item(0)
    sketch = _sketch_openings(model, cells, pattern)
    cut = model.extrude(sketch, S.RIB_DEPTH, model.ops.CutFeatureOperation, [slab])
    _join_slab(model, protected, cut)
