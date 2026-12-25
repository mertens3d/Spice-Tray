"""Butterfly keys, mortises and blended reinforcement."""

import math
import adsk.core
from ... import config as S
from ...geometry.modular import (
    butterfly_pad_envelope,
    butterfly_profile,
    panel_segments,
)
from .common import _panel_occurrence
from .reveals import _reveal_chamfer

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

def _butterfly_key(model, name, x, y, z, thickness, rotation=None,
                   outline=S.FLOOR_BUTTERFLY_OUTLINE):
    def build():
        sketch = model.root.sketches.add(model.root.xYConstructionPlane)
        _draw_butterfly(model, sketch, 0, 0, outline=outline)
        feature = model.extrude(sketch, thickness, model.ops.NewBodyFeatureOperation)
        body = feature.bodies.item(0)
        body.name = name
        # Bevel the key, not the mortise: retain the surrounding wall web.
        if rotation is not None:
            edges = adsk.core.ObjectCollection.create()
            for edge in body.edges:
                bounds = edge.boundingBox
                lo, hi = bounds.minPoint.z*10, bounds.maxPoint.z*10
                if abs(hi-lo)<0.002 and (abs(lo)<0.002 or abs(lo-thickness)<0.002):
                    edges.add(edge)
            _reveal_chamfer(model, edges, S.BUTTERFLY_KEY_REVEAL)

    return _panel_occurrence(model, name, x, y, z, rotation, build)

def _loft_divider_pad(model, seam, direction, reach, bottom, top, radius,
                      thickness, extra, panel_length, spread=None):
    """Broad tapered pad with unchanged full-thickness mortise land."""
    spread = S.DIVIDER_PAD_TRANSITION if spread is None else spread
    if (spread <= 0 or reach+spread > panel_length or bottom-spread <= 0
            or top+spread >= S.DIVIDER_PANEL_MAIN_TOP_Z-S.FLOOR_THICKNESS):
        raise ValueError("Divider pad transition exceeds available panel field")
    base = thickness if extra > 0 else 0.0
    sign = math.copysign(1, extra)
    lofts = model.root.features.loftFeatures
    inp = lofts.createInput(model.ops.JoinFeatureOperation)
    sketches = []
    for expansion, elevation in ((spread, -0.05),
                                 (spread*0.5, abs(extra)*0.5),
                                 (0.0, abs(extra))):
        sketch = model.root.sketches.add(model.plane(
            model.root.xYConstructionPlane, base+sign*elevation))
        lines, arcs = sketch.sketchCurves.sketchLines, sketch.sketchCurves.sketchArcs
        far, lo, hi, rad = reach+expansion, bottom-expansion, top+expansion, radius+expansion
        def p(x,y):
            return model.point(seam+direction*x,y)
        mid = rad/math.sqrt(2)
        lines.addByTwoPoints(p(0,lo),p(far-rad,lo))
        arcs.addByThreePoints(p(far-rad,lo),p(far-rad+mid,lo+rad-mid),p(far,lo+rad))
        lines.addByTwoPoints(p(far,lo+rad),p(far,hi-rad))
        arcs.addByThreePoints(p(far,hi-rad),p(far-rad+mid,hi-rad+mid),p(far-rad,hi))
        lines.addByTwoPoints(p(far-rad,hi),p(0,hi))
        lines.addByTwoPoints(p(0,hi),p(0,lo))
        if sketch.profiles.count != 1 or not inp.loftSections.add(sketch.profiles.item(0)):
            raise RuntimeError("Could not define divider pad loft section")
        sketches.append(sketch)
    if not lofts.add(inp):
        raise RuntimeError("Could not join divider pad loft")
    for sketch in sketches:
        sketch.isVisible = False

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
            _loft_divider_pad(model, seam, direction, half_length, bottom,
                              top, radius, thickness, extra, end-start,
                              S.SIDE_PAD_TRANSITION if thickness == S.PANEL_THICKNESS else None)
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
                    (-extra if side == "near" else extra,),
                    S.SIDE_BUTTERFLY_CENTER_HEIGHT, S.SIDE_BUTTERFLY_OUTLINE,
                    S.SIDE_BUTTERFLY_CLEARANCE, S.SIDE_BUTTERFLY_MIN_WEB,
                    S.SIDE_BUTTERFLY_BLEND_RADIUS)
