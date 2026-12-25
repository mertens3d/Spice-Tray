"""Group-local component reuse and one-solid handed manufacturing variants."""

import math
import adsk.core
import adsk.fusion

from . import modular

def group(model, name):
    return modular._component(model.root, name)

def in_component(model, occurrence, callback):
    previous = model.root
    model.root = occurrence.component
    try:
        return callback()
    finally:
        model.root = previous

def one_solid(component):
    bodies = component.bRepBodies
    if bodies.count != 1 or not bodies.item(0).isSolid:
        raise RuntimeError(f"{component.name} must contain exactly one solid")
    return bodies.item(0)

def instance(model, master, position, rotation=None):
    occurrence = model.root.occurrences.addExistingComponent(
        master.component, modular._placement(*position, rotation))
    if not occurrence:
        raise RuntimeError(f"Could not instance {master.component.name}")
    if model.tracker:
        model.tracker.stage(master.component.name, "Placing reused component")
        adsk.doEvents()
    return occurrence

def reverse_panel_rotation():
    matrix = adsk.core.Matrix3D.create()
    axis = adsk.core.Vector3D.create(0, 1, 1)
    axis.normalize()
    matrix.setToRotation(math.pi, axis, adsk.core.Point3D.create(0, 0, 0))
    return matrix

def end_rotation():
    matrix = adsk.core.Matrix3D.create()
    axis = adsk.core.Vector3D.create(1, -1, -1)
    axis.normalize()
    matrix.setToRotation(2*math.pi/3, axis, adsk.core.Point3D.create(0, 0, 0))
    return matrix

def _seed_copy(model, master_body):
    component = model.root
    temporary = adsk.fusion.TemporaryBRepManager.get().copy(master_body)
    if not temporary or not temporary.isSolid:
        raise RuntimeError("Could not copy the master solid")
    if model.design.designType == adsk.fusion.DesignTypes.ParametricDesignType:
        base = component.features.baseFeatures.add()
        if not base or not base.startEdit():
            raise RuntimeError("Could not open handed-part base feature")
        try:
            if not component.bRepBodies.add(temporary, base):
                raise RuntimeError("Could not persist handed-part seed")
        finally:
            if not base.finishEdit():
                raise RuntimeError("Could not finish handed-part base feature")
    elif not component.bRepBodies.add(temporary):
        raise RuntimeError("Could not persist handed-part seed")
    return one_solid(component)

def _reflect_seed(model, seed, axis):
    component = model.root
    planes = {"X": component.yZConstructionPlane, "Y": component.xZConstructionPlane}
    entities = adsk.core.ObjectCollection.create()
    entities.add(seed)
    mirrors = component.features.mirrorFeatures
    mirror_input = mirrors.createInput(entities, planes[axis])
    if not mirror_input:
        raise RuntimeError("Could not define handed-part mirror")
    mirror_input.isCombine = False
    if not mirrors.add(mirror_input) or component.bRepBodies.count != 2:
        raise RuntimeError("Mirror did not create an independent solid")
    if model.design.designType == adsk.fusion.DesignTypes.ParametricDesignType:
        if not component.features.removeFeatures.add(seed):
            raise RuntimeError("Could not remove handed-part seed")
    elif not seed.deleteMe():
        raise RuntimeError("Could not remove handed-part seed")
    return one_solid(component)

def _bounds(body):
    box = body.boundingBox
    return tuple((getattr(box.minPoint, axis), getattr(box.maxPoint, axis))
                 for axis in ("x", "y", "z"))

def _verify_mirror(source, result, axis):
    expected = tuple((-hi, -lo) if i == "XY".index(axis) else (lo, hi)
                     for i, (lo, hi) in enumerate(_bounds(source)))
    if not math.isclose(source.volume, result.volume, rel_tol=1e-6, abs_tol=1e-8):
        raise RuntimeError("Handed solid volume differs from master")
    if any(abs(a-b) > 0.001 for pair, actual in zip(expected, _bounds(result))
           for a, b in zip(pair, actual)):
        raise RuntimeError("Handed solid bounds do not match reflected master")

def mirror(model, master, specification, pose):
    """Reflect the native part about its local origin, then place a proper occurrence."""
    name, axis = specification
    source = one_solid(master.component)
    position, rotation = pose

    def build():
        seed = _seed_copy(model, source)
        result = _reflect_seed(model, seed, axis)
        _verify_mirror(source, result, axis)
        result.name = name

    return modular._panel_occurrence(model, name, *position, rotation, build)
