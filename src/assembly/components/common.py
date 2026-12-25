"""Fusion occurrence placement and shared sketch operations."""

import math
import adsk.core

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
