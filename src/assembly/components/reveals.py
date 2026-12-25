"""Apply matched 45-degree V-reveals to the final reinforced wall surfaces."""

import adsk.core

from ... import config as S


def _reveal_chamfer(model, edges, distance):
    if not edges.count:
        raise RuntimeError("No edges found for joint reveal")
    features = model.root.features.chamferFeatures
    inp = features.createInput2()
    if not inp.chamferEdgeSets.addEqualDistanceChamferEdgeSet(
            edges, model.val(distance), False):
        raise RuntimeError("Could not define joint reveal")
    if not features.add(inp):
        raise RuntimeError("Could not create joint reveal")


def _seam_edges(body, seams, top_height):
    """Collect actual surface/plane edges, including lofts and rounded tops."""
    edges = adsk.core.ObjectCollection.create()
    epsilon = 0.005
    for edge in body.edges:
        box = edge.boundingBox
        x0,x1 = box.minPoint.x*10,box.maxPoint.x*10
        y0,y1 = box.minPoint.y*10,box.maxPoint.y*10
        for seam in seams:
            if max(abs(x0-seam),abs(x1-seam)) > epsilon:
                continue
            if y0 < -epsilon:
                continue
            # Agents: Exclude transverse edges around the key hole and base;
            # include the final top edge between the two face reveals.
            if y1-y0 > epsilon or abs(y1-top_height(seam)) < epsilon:
                edges.add(edge)
            break
    return edges


def _panel_seam_reveal(model, body, length, thickness, left_tongue, right_tongue,
                       top_height=None):
    """Use one nominal cross-section on all free butt seams, after pads/rounds."""
    seams = ([] if left_tongue else [0.0]) + ([] if right_tongue else [length])
    if not seams:
        return
    if top_height is None:
        raise ValueError("Reveal requires the final wall profile")
    edges = _seam_edges(body, seams, top_height)
    _reveal_chamfer(model, edges, S.JOINT_REVEAL_DEPTH)


def corner_tongue_reveal(model, body, length, left, right, outer_z, tongue_depth=S.PANEL_THICKNESS):
    """Bevel exposed tongue ends, leaving the hidden mating surface untouched."""
    ends = ([-tongue_depth] if left else [])
    ends += ([length+tongue_depth] if right else [])
    if not ends:
        return
    edges = adsk.core.ObjectCollection.create()
    eps = 0.005
    for edge in body.edges:
        box = edge.boundingBox
        x0,x1 = box.minPoint.x*10,box.maxPoint.x*10
        y0,y1 = box.minPoint.y*10,box.maxPoint.y*10
        z0,z1 = box.minPoint.z*10,box.maxPoint.z*10
        if (any(max(abs(x0-x),abs(x1-x))<eps for x in ends)
                and max(abs(z0-outer_z),abs(z1-outer_z))<eps
                and y1-y0>eps and y0>=-eps):
            edges.add(edge)
    _reveal_chamfer(model,edges,S.JOINT_REVEAL_DEPTH)


def corner_receiver_reveal(model, body):
    """Mate the exposed corner receiver edges to the panel tongue bevels."""
    edges = adsk.core.ObjectCollection.create()
    eps = 0.005
    side = S.CORNER_COLUMN_LENGTH-S.PANEL_THICKNESS-S.PANEL_RECEIVER_CLEARANCE
    end = S.CORNER_COLUMN_WIDTH-S.END_PANEL_THICKNESS-S.PANEL_RECEIVER_CLEARANCE
    for edge in body.edges:
        box = edge.boundingBox
        x0,x1 = box.minPoint.x*10,box.maxPoint.x*10
        y0,y1 = box.minPoint.y*10,box.maxPoint.y*10
        z0,z1 = box.minPoint.z*10,box.maxPoint.z*10
        if z1-z0 <= eps or z0 < S.FLOOR_THICKNESS-eps:
            continue
        side_edge = max(abs(x0-side),abs(x1-side),abs(y0),abs(y1))<eps
        end_edge = max(abs(y0-end),abs(y1-end),abs(x0),abs(x1))<eps
        if side_edge or end_edge:
            edges.add(edge)
    _reveal_chamfer(model,edges,S.JOINT_REVEAL_DEPTH)
