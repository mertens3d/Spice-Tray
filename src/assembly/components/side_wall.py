"""Long sidewall panels and strap slots."""

import math
import adsk.core
from ... import config as S
from ...geometry.modular import (
    finger_tenons,
    side_organic_profile,
)
from .common import _rotation_x, _panel_occurrence
from .panel_geometry import _new_longitudinal_panel_body, _chamfer_finger_tips, cut_rounded_openings
from ...geometry.wall_profiles import height_at
from ...geometry.wall_voronoi import wall_cells, butterfly_keepouts
from .reveals import _panel_seam_reveal, corner_tongue_reveal
from .butterflies import _side_butterfly_pads

def _strap_patch(model, panel_start, strap_center, side):
    # Expand the root footprint, retaining the original full-depth slot land.
    sign = -1 if side == "near" else 1
    base = S.PANEL_THICKNESS if sign > 0 else 0.0
    lofts = model.root.features.loftFeatures
    inp = lofts.createInput(model.ops.JoinFeatureOperation)
    sketches = []
    for expansion, elevation in ((S.SIDE_STRAP_TRANSITION, -0.05),
                                 (S.SIDE_STRAP_TRANSITION*0.5, S.STACK_SEAT_EXTRA*0.5),
                                 (0.0, S.STACK_SEAT_EXTRA)):
        # Do not spread into the corner receiver tongue beyond the existing land.
        left = max(0.0, strap_center-S.STRAP_REINFORCEMENT_WIDTH/2)
        right = strap_center+S.STRAP_REINFORCEMENT_WIDTH/2
        if panel_start < S.HALF_LENGTH:
            right += expansion
        else:
            left -= expansion
        bottom = S.STRAP_REINFORCEMENT_BOTTOM-S.FLOOR_THICKNESS-expansion
        radius = S.STRAP_REINFORCEMENT_RADIUS+expansion
        profile = side_organic_profile(panel_start+left, panel_start+right)
        if min(p[1] for seg in profile for p in (seg[0],seg[2])) <= bottom+radius:
            raise ValueError("Strap loft exceeds wall profile")
        sketch = model.root.sketches.add(model.plane(
            model.root.xYConstructionPlane, base+sign*elevation))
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
        if sketch.profiles.count != 1 or not inp.loftSections.add(sketch.profiles.item(0)):
            raise RuntimeError("Could not define strap loft section")
        sketches.append(sketch)
    if not lofts.add(inp):
        raise RuntimeError("Could not join strap loft")
    for sketch in sketches:
        sketch.isVisible = False

def _round_side_top(model, body, start, end, side, strap_center):
    from ...geometry.modular import _arc_height
    profile = side_organic_profile(start, end)
    edges = adsk.core.ObjectCollection.create()
    for edge in body.edges:
        bounds = edge.boundingBox
        p = edge.pointOnEdge
        x, y = p.x*10+start, p.y*10
        # Preserve tongue and seam faces; avoid the lofted strap boundary.
        if not start+0.002 < x < end-0.002:
            continue
        if abs(bounds.minPoint.z*10-(0 if side == "near" else S.PANEL_THICKNESS)) > 0.002 or abs(bounds.maxPoint.z*10-(0 if side == "near" else S.PANEL_THICKNESS)) > 0.002:
            continue
        if strap_center is not None:
            if (bounds.minPoint.x*10 < strap_center+S.STRAP_REINFORCEMENT_WIDTH/2+S.SIDE_STRAP_TRANSITION and
                    bounds.maxPoint.x*10 > strap_center-S.STRAP_REINFORCEMENT_WIDTH/2-S.SIDE_STRAP_TRANSITION):
                continue
        for a,b,c in profile:
            if a[0]-1e-7 <= x <= c[0]+1e-7:
                if abs(y-(a[1] if b is None else _arc_height(a,b,c,x))) < 0.002:
                    edges.add(edge)
                break
    if not edges.count:
        raise RuntimeError("No eligible sidewall top edges found")
    fillets = model.root.features.filletFeatures
    inp = fillets.createInput()
    if not inp.edgeSetInputs.addConstantRadiusEdgeSet(edges, model.val(S.SIDE_UPPER_RADIUS), False) or not fillets.add(inp):
        raise RuntimeError("Could not round sidewall tops")

def _lighten_side(model, body, start, end, profile, left_tongue, right_tongue, strap_center):
    length = end-start
    slot_here = strap_center is not None
    keepouts = list(butterfly_keepouts(
        length, not left_tongue, not right_tongue,
        S.SIDE_BUTTERFLY_OUTLINE, S.SIDE_BUTTERFLY_CLEARANCE,
        S.SIDE_BUTTERFLY_MIN_WEB, S.SIDE_BUTTERFLY_CENTER_HEIGHT,
        S.SIDE_PAD_TRANSITION))
    if slot_here:
        margin = S.SIDE_STRAP_TRANSITION+S.WALL_VORONOI_MIN_RIB
        keepouts.append((strap_center-S.STRAP_REINFORCEMENT_WIDTH/2-margin,
                         S.STRAP_REINFORCEMENT_BOTTOM-S.FLOOR_THICKNESS-margin,
                         strap_center+S.STRAP_REINFORCEMENT_WIDTH/2+margin,
                         S.PANEL_HEIGHT))
    if S.ENABLE_WALL_LIGHTENING:
        cut_rounded_openings(model, body, wall_cells(start,end,profile,keepouts),
                             -S.STACK_SEAT_EXTRA-0.1,
                             S.PANEL_THICKNESS+S.STACK_SEAT_EXTRA+0.1)

def _add_strap_slot(model, body, start, strap_center, side):
    _strap_patch(model, start, strap_center, side)
    slot_start_z = (S.PANEL_THICKNESS if side == "near"
                    else S.PANEL_THICKNESS+S.STACK_SEAT_EXTRA)
    slot = model.rect(
        strap_center-S.STRAP_PANEL_SLOT_WIDTH/2,
        S.PANEL_HEIGHT-12.0,
        S.STRAP_PANEL_SLOT_WIDTH, S.STRAP_PANEL_SLOT_HEIGHT,
        slot_start_z, S.STRAP_PANEL_SLOT_RADIUS,
    )
    model.extrude(
        slot, -(S.PANEL_THICKNESS+S.STACK_SEAT_EXTRA),
        model.ops.CutFeatureOperation, [body],
    )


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
            profile=side_organic_profile(start, end),
        )
        _chamfer_finger_tips(model, body, tenons, S.PANEL_THICKNESS)
        _side_butterfly_pads(model, body, start, end, side)
        profile = side_organic_profile(start, end)
        _lighten_side(model, body, start, end, profile, left_tongue, right_tongue,
                      strap_center if slot_here else None)
        if slot_here:
            _add_strap_slot(model, body, start, strap_center, side)
        _round_side_top(model, body, start, end, side, strap_center if slot_here else None)
        _panel_seam_reveal(model, body, length, S.PANEL_THICKNESS,
                           left_tongue, right_tongue,
                           lambda x: height_at(profile,start+x))
        corner_tongue_reveal(model,body,length,left_tongue,right_tongue,
                             S.PANEL_THICKNESS if side == "near" else 0.0)

    translation_y = world_y + (8 if exploded and side == "near" else
                               -8 if exploded else 0)
    return _panel_occurrence(
        model, f"Sidewall {side} {start:.1f}-{end:.1f}",
        start, translation_y, local_z, rotation, build,
    )
