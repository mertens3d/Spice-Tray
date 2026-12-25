"""Selective replacement of explicitly owned top-level component groups."""

from . import names


DEPENDENCIES = {
    names.FLOOR: (names.COLUMNS, names.SIDEWALLS, names.END_WALLS,
                  names.DIVIDERS, names.BRIDGES),
    names.COLUMNS: (names.FLOOR, names.SIDEWALLS, names.END_WALLS),
    names.SIDEWALLS: (names.FLOOR, names.COLUMNS, names.BRIDGES),
    names.END_WALLS: (names.FLOOR, names.COLUMNS, names.DIVIDERS),
    names.DIVIDERS: (names.FLOOR, names.END_WALLS, names.BRIDGES),
    names.BRIDGES: (names.FLOOR, names.SIDEWALLS, names.DIVIDERS),
}


def selection(requested, include_dependencies=False):
    chosen = set(requested)
    if not chosen.issubset(names.GROUPS):
        raise ValueError("Unknown SpiceTray component group")
    if include_dependencies:
        for group in tuple(chosen):
            chosen.update(DEPENDENCIES.get(group, ()))
    return tuple(group for group in names.GROUPS if group in chosen)


def find_group(root, name):
    matches = [occ for occ in root.occurrences if occ.component.name == name]
    if len(matches) > 1:
        raise RuntimeError(f"Multiple top-level components named {name}; resolve manually.")
    if matches:
        marker = matches[0].component.attributes.itemByName(
            names.OWNER, names.OWNER_ATTRIBUTE)
        if not marker or marker.value != name:
            raise RuntimeError(f"'{name}' is not a SpiceTray-owned group; it was not changed.")
        if root.allOccurrencesByComponent(matches[0].component).count != 1:
            raise RuntimeError(f"'{name}' has additional occurrences; it was not changed.")
        return matches[0]
    return None


def _belongs_to(occurrence, group):
    if not occurrence:
        return False
    path = occurrence.fullPathName
    root_path = group.fullPathName
    return path == root_path or path.startswith(root_path + "+")


def remove_affected_joints(root, occurrence):
    removed = []
    for collection in (root.joints, root.asBuiltJoints):
        for joint in list(collection):
            if (_belongs_to(joint.occurrenceOne, occurrence)
                    or _belongs_to(joint.occurrenceTwo, occurrence)):
                label = joint.name
                if not joint.deleteMe():
                    raise RuntimeError(f"Could not remove affected joint '{label}'.")
                removed.append(label)
    return removed


def run(model, requested, builders, include_dependencies=False,
        validate_interfaces=False, appearance_applier=None):
    selected = selection(requested, include_dependencies)
    completed, failed, unresolved = [], {}, []
    tracker = model.tracker
    root = model.root
    tracker.select_groups(selected)
    for name in selected:
        if tracker.cancelled:
            break
        tracker.stage(name, "Replacing component group")
        if tracker.cancelled:
            break
        occurrence = None
        try:
            existing = find_group(root, name)
            if existing:
                unresolved.extend(remove_affected_joints(root, existing))
                if not existing.deleteMe():
                    raise RuntimeError(f"Could not delete '{name}'.")
            occurrence = root.occurrences.addNewComponent(model.identity_transform())
            occurrence.component.name = name
            occurrence.component.attributes.add(names.OWNER, names.OWNER_ATTRIBUTE, name)
            model.root = occurrence.component
            builders[name](model)
            if tracker.cancelled:
                raise RuntimeError("Rebuild cancelled by user.")
            if appearance_applier:
                try:
                    appearance_applier(model, name)
                except Exception as exc:
                    tracker.log.exception(name, "Apply appearance", exc)
                    unresolved.append(f"{name} appearance: {exc}")
            model.root = root
            model.app.activeViewport.fit()
            model.app.activeViewport.refresh()
            completed.append(name)
        except Exception as exc:
            model.root = root
            tracker.log.exception(name, "Rebuild component group", exc)
            failed[name] = f"{type(exc).__name__}: {exc}"
            if occurrence and occurrence.isValid and not occurrence.deleteMe():
                failed[name] += "; partial group could not be removed"
        finally:
            tracker.group_complete()
    if not model.design.activateRootComponent():
        unresolved.append("Could not activate the root component; activate it manually.")
    if validate_interfaces:
        unresolved.append("Mating-interface validation is not yet implemented.")
    if unresolved:
        tracker.log.operation_complete("Assembly review", "; ".join(unresolved), 0.0)
    return completed, failed, unresolved, selected
