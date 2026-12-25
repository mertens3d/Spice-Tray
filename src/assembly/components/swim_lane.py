"""Flat-printable divider panels with radiused through-tenons and Voronoi holes."""

import math
import adsk.core

from ... import config as S
from ...geometry.end_tenons import tenon_depth, tenon_intervals
from ...geometry.modular import divider_organic_profile, finger_tenons, panel_segments
from ...geometry.wall_profiles import height_at
from ...geometry.wall_voronoi import butterfly_keepouts, wall_cells
from .. import layer as legacy
from .common import _rotation_x, _panel_occurrence
from .panel_geometry import (_new_longitudinal_panel_body, _chamfer_finger_tips,
                             cut_rounded_openings)
from .reveals import _panel_seam_reveal
from .butterflies import _butterfly_pads


def _round_divider_top(model, body, start, end, center_y):
    profile = divider_organic_profile(start, end, center_y)
    edges = adsk.core.ObjectCollection.create()
    for edge in body.edges:
        box = edge.boundingBox
        point = edge.pointOnEdge
        x, y = point.x*10+start, point.y*10
        if (abs(box.minPoint.z*10-S.DIVIDER_PANEL_THICKNESS) > 0.002
                or abs(box.maxPoint.z*10-S.DIVIDER_PANEL_THICKNESS) > 0.002
                or not start+0.002 < x < end-0.002):
            continue
        if abs(y-height_at(profile,x)) < 0.002:
            edges.add(edge)
    if not edges.count:
        raise RuntimeError("No divider top edges found")
    fillets = model.root.features.filletFeatures
    inp = fillets.createInput()
    if not inp.edgeSetInputs.addConstantRadiusEdgeSet(
            edges, model.val(S.DIVIDER_UPPER_RADIUS), False) or not fillets.add(inp):
        raise RuntimeError("Could not round divider tops")


def _round_end_tenons(model, body, length, left, right):
    """Round the four longitudinal edges of each rectangular protrusion."""
    edges = adsk.core.ObjectCollection.create()
    eps = 0.005
    for edge in body.edges:
        box = edge.boundingBox
        x0,x1 = box.minPoint.x*10,box.maxPoint.x*10
        if (left and x0 < -eps and abs(x1)<eps
                or right and x1 > length+eps and abs(x0-length)<eps):
            if abs(box.maxPoint.y-box.minPoint.y)*10 < eps:
                edges.add(edge)
    expected = 4*len(tenon_intervals())*(int(left)+int(right))
    if edges.count != expected:
        raise RuntimeError(f"Expected {expected} tenon fillet edges; found {edges.count}")
    if expected:
        features = model.root.features.filletFeatures
        inp = features.createInput()
        if not inp.edgeSetInputs.addConstantRadiusEdgeSet(
                edges,model.val(S.DIVIDER_END_TENON_RADIUS),False) or not features.add(inp):
            raise RuntimeError("Could not round the divider through-tenons")


def _divider_panel(model, start, end, divider_index, exploded):
    length = end-start
    origin = S.DIVIDER_PANEL_START
    left = abs(start-origin)<1e-6
    right = abs(end-(S.ASSEMBLED_LENGTH-origin))<1e-6
    fingers = finger_tenons(length,seam=S.HALF_LENGTH-start)
    center = legacy.interior_divider_centers()[divider_index]
    profile = divider_organic_profile(start,end,center)
    sections = panel_segments(origin,S.ASSEMBLED_LENGTH-origin,
                              fractions=S.DIVIDER_PANEL_SECTION_FRACTIONS)
    extra = S.DIVIDER_BUTTERFLY_TOTAL_THICKNESS-S.DIVIDER_PANEL_THICKNESS
    y = center+S.DIVIDER_PANEL_THICKNESS/2
    if exploded:
        y += 6 if divider_index%2==0 else -6

    def build():
        body = _new_longitudinal_panel_body(
            model, "Swim lane panel",start,end,fingers,S.DIVIDER_PANEL_THICKNESS,
            left,right,tenon_depth(),profile,tenon_intervals())
        _chamfer_finger_tips(model,body,fingers,S.DIVIDER_PANEL_THICKNESS)
        _round_end_tenons(model,body,length,left,right)
        _butterfly_pads(model,body,start,end,sections,S.DIVIDER_PANEL_THICKNESS,
                        (extra,),S.DIVIDER_BUTTERFLY_CENTER_HEIGHT,
                        S.DIVIDER_BUTTERFLY_OUTLINE,S.DIVIDER_BUTTERFLY_CLEARANCE,
                        S.DIVIDER_BUTTERFLY_MIN_WEB,S.DIVIDER_BUTTERFLY_BLEND_RADIUS)
        if S.ENABLE_WALL_LIGHTENING:
            keepouts = butterfly_keepouts(
                length,not left,not right,S.DIVIDER_BUTTERFLY_OUTLINE,
                S.DIVIDER_BUTTERFLY_CLEARANCE,S.DIVIDER_BUTTERFLY_MIN_WEB,
                S.DIVIDER_BUTTERFLY_CENTER_HEIGHT,S.DIVIDER_PAD_TRANSITION)
            cut_rounded_openings(model,body,wall_cells(start,end,profile,keepouts),
                                 -0.1,S.DIVIDER_BUTTERFLY_TOTAL_THICKNESS+0.1)
        _round_divider_top(model,body,start,end,center)
        _panel_seam_reveal(model,body,length,S.DIVIDER_PANEL_THICKNESS,left,right,
                           lambda x: height_at(profile,start+x))

    return _panel_occurrence(
        model,f"Divider {divider_index+1} {start:.1f}-{end:.1f}",
        start,y,S.FLOOR_THICKNESS+(8 if exploded else 0),
        _rotation_x(math.pi/2),build)
