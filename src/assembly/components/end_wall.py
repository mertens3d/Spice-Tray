"""Flat-printing end panel with through mortises and inboard stacking lands."""

import adsk.core

from ... import config as S
from ...geometry.end_tenons import mortises
from ...geometry.modular import endwall_profile, finger_tenons
from ...geometry.wall_profiles import height_at
from ...geometry.wall_voronoi import wall_cells
from .. import layer as legacy
from .common import _panel_occurrence, _rotation_cyclic
from .panel_geometry import (_new_longitudinal_panel_body, _chamfer_finger_tips,
                             cut_rounded_openings)
from .stacking_seats import end_seat
from .reveals import corner_tongue_reveal


def _round_end_top(model, body, profile, seats, length):
    edges = adsk.core.ObjectCollection.create()
    eps = 0.005
    for edge in body.edges:
        box = edge.boundingBox
        x0,x1 = box.minPoint.x*10,box.maxPoint.x*10
        p = edge.pointOnEdge
        if not eps < p.x*10 < length-eps:
            continue
        if max(abs(box.minPoint.z*10-S.END_PANEL_THICKNESS),
               abs(box.maxPoint.z*10-S.END_PANEL_THICKNESS))>eps:
            continue
        if any(x0 < b+eps and x1 > a-eps for a,b in seats):
            continue
        if abs(p.y*10-height_at(profile,p.x*10))<eps:
            edges.add(edge)
    if edges.count:
        features = model.root.features.filletFeatures
        inp = features.createInput()
        if not inp.edgeSetInputs.addConstantRadiusEdgeSet(
                edges,model.val(S.END_PANEL_UPPER_RADIUS),False) or not features.add(inp):
            raise RuntimeError("Could not round the endwall tops")


def _end_panel_body(model):
    start = S.CORNER_COLUMN_LENGTH
    length = S.LAYER_WIDTH-2*start
    profile = endwall_profile(length)
    fingers = finger_tenons(length)
    body = _new_longitudinal_panel_body(
        model, "End wall with through mortises", 0, length, fingers,
        S.END_PANEL_THICKNESS, True, True, S.END_PANEL_THICKNESS, profile)
    _chamfer_finger_tips(model, body, fingers, S.END_PANEL_THICKNESS)
    seats = ((S.END_PEAK_START, S.END_PEAK_END),
             (length-S.END_PEAK_END, length-S.END_PEAK_START))
    keepouts = []
    for a,b in seats:
        end_seat(model,a,b)
        keepouts.append((a-S.WALL_VORONOI_MIN_RIB,
                         S.PANEL_HEIGHT-S.STACK_SEAT_BLEND_HEIGHT-S.WALL_VORONOI_MIN_RIB,
                         b+S.WALL_VORONOI_MIN_RIB,S.PANEL_HEIGHT))
    for world_center in legacy.interior_divider_centers():
        center = world_center-start
        for x,y,w,h,radius in mortises(center):
            if y+h+S.WALL_VORONOI_TOP_RAIL > height_at(profile,center):
                raise ValueError("Divider mortise intersects the endwall top rail")
            sketch = model.rect(x,y,w,h,0,radius)
            model.extrude(sketch,S.END_PANEL_THICKNESS,model.ops.CutFeatureOperation,[body])
        half = S.DIVIDER_PANEL_THICKNESS/2+S.DIVIDER_END_TENON_CLEARANCE
        half += S.WALL_VORONOI_MIN_RIB
        keepouts.append((center-half,0,center+half,S.PANEL_HEIGHT))
    if S.ENABLE_WALL_LIGHTENING:
        cut_rounded_openings(model,body,wall_cells(0,length,profile,keepouts),
                             -0.1,S.END_PANEL_THICKNESS+S.STACK_SEAT_EXTRA+0.1)
    _round_end_top(model,body,profile,seats,length)
    corner_tongue_reveal(model,body,length,True,True,0.0,S.END_PANEL_THICKNESS)
    return body


def _end_panel(model, exploded=False):
    return _panel_occurrence(
        model, "End wall panel",
        8 if exploded else 0, S.CORNER_COLUMN_LENGTH,
        S.FLOOR_THICKNESS+(8 if exploded else 0), _rotation_cyclic(),
        lambda: _end_panel_body(model),
    )
