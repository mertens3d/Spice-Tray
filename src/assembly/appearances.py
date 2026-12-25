"""Muted per-group Fusion appearances."""

import adsk.core
import adsk.fusion

from . import names


COLORS = {
    names.FLOOR: (150, 151, 148),
    names.COLUMNS: (77, 80, 82),
    names.SIDEWALLS: (119, 139, 151),
    names.END_WALLS: (143, 157, 145),
    names.DIVIDERS: (161, 153, 143),
    names.BRIDGES: (108, 126, 145),
    names.HARDWARE: (155, 125, 91),
    names.BOTTLES: (168, 183, 185),
    names.TOTE: (174, 180, 184),
}


def apply(model, group):
    design = adsk.fusion.Design.cast(model.app.activeProduct)
    if not design:
        raise RuntimeError("Cannot assign appearances without an active Fusion design")
    rgb = COLORS[group]
    label = f"SpiceTray {group} {rgb[0]}-{rgb[1]}-{rgb[2]}"
    appearance = design.appearances.itemByName(label)
    if not appearance:
        appearance = design.appearances.add(label)
        if not appearance:
            raise RuntimeError(f"Could not create appearance for {group}")
        appearance.color = adsk.core.Color.create(*rgb, 255)
        appearance.roughness = 0.75

    visited = []

    def apply_component(component):
        if component in visited:
            return
        visited.append(component)
        for body in component.bRepBodies:
            body.appearance = appearance
        for occurrence in component.occurrences:
            apply_component(occurrence.component)

    apply_component(model.root)
