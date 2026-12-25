import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from src.assembly import names, rebuild


class Attributes:
    def __init__(self):
        self.values = {}

    def itemByName(self, group, key):
        return self.values.get((group, key))

    def add(self, group, key, value):
        self.values[(group, key)] = SimpleNamespace(value=value)


class Occurrence:
    def __init__(self, owner):
        self.owner = owner
        self.component = SimpleNamespace(name="", attributes=Attributes())
        self.isValid = True
        self.isLightBulbOn = True

    @property
    def fullPathName(self):
        return self.component.name + ":1"

    def deleteMe(self):
        self.owner.remove(self)
        self.isValid = False
        return True


class Occurrences(list):
    def addNewComponent(self, transform):
        occurrence = Occurrence(self)
        self.append(occurrence)
        return occurrence


class Root:
    def __init__(self):
        self.occurrences = Occurrences()
        self.joints = []
        self.asBuiltJoints = []

    def allOccurrencesByComponent(self, component):
        return SimpleNamespace(count=sum(o.component is component for o in self.occurrences))


class Tracker:
    def __init__(self):
        self.cancelled = False
        self.log = SimpleNamespace(exception=lambda *args: None,
                                   operation_complete=lambda *args: None)

    def select_groups(self, groups):
        self.groups = groups

    def stage(self, *args):
        pass

    def group_complete(self):
        pass


class SelectiveRebuildTests(unittest.TestCase):
    def setUp(self):
        self.root = Root()
        self.tracker = Tracker()
        viewport = SimpleNamespace(fit=lambda: None, refresh=lambda: None)
        self.model = SimpleNamespace(root=self.root, tracker=self.tracker,
                                     design=SimpleNamespace(
                                         activateRootComponent=Mock(return_value=True)),
                                     identity_transform=lambda: None,
                                     app=SimpleNamespace(activeViewport=viewport))
        self.calls = []
        self.builders = {
            group: (lambda model, name=group: self.calls.append((name, model.root)))
            for group in names.GROUPS
        }

    def test_strict_selection_and_optional_dependencies(self):
        self.assertEqual(rebuild.selection((names.SIDEWALLS,)), (names.SIDEWALLS,))
        self.assertIn(names.FLOOR, rebuild.selection((names.SIDEWALLS,), True))
        with self.assertRaises(ValueError):
            rebuild.selection(("unexpected",))

    def test_repeated_selective_rebuild_preserves_unselected_group(self):
        rebuild.run(self.model, (names.FLOOR, names.SIDEWALLS), self.builders)
        floor = rebuild.find_group(self.root, names.FLOOR)
        floor.isLightBulbOn = False
        old_side = rebuild.find_group(self.root, names.SIDEWALLS)
        self.calls.clear()
        for _ in range(2):
            completed, failed, _, _ = rebuild.run(
                self.model, (names.SIDEWALLS,), self.builders)
            self.assertEqual(completed, [names.SIDEWALLS])
            self.assertFalse(failed)
        self.assertIs(rebuild.find_group(self.root, names.FLOOR), floor)
        self.assertFalse(floor.isLightBulbOn)
        self.assertFalse(old_side.isValid)
        self.assertEqual([name for name, _ in self.calls], [names.SIDEWALLS]*2)
        self.assertEqual(len(self.root.occurrences), 2)
        self.assertEqual(self.model.design.activateRootComponent.call_count, 3)

    def test_root_activation_failure_is_reported(self):
        self.model.design.activateRootComponent.return_value = False
        completed, failed, unresolved, _ = rebuild.run(
            self.model, (names.COLUMNS,), self.builders)
        self.assertEqual(completed, [names.COLUMNS])
        self.assertFalse(failed)
        self.assertIn("activate the root component", unresolved[0])

    def test_unowned_named_component_is_not_deleted(self):
        existing = self.root.occurrences.addNewComponent(None)
        existing.component.name = names.BOTTLES
        completed, failed, _, _ = rebuild.run(self.model, (names.BOTTLES,), self.builders)
        self.assertFalse(completed)
        self.assertIn(names.BOTTLES, failed)
        self.assertTrue(existing.isValid)
        self.assertEqual(self.calls, [])

    def test_appearance_failure_does_not_remove_built_geometry(self):
        def fail_appearance(model, group):
            raise AttributeError("Appearance API unavailable")
        completed, failed, unresolved, _ = rebuild.run(
            self.model, (names.SIDEWALLS,), self.builders,
            appearance_applier=fail_appearance)
        self.assertEqual(completed, [names.SIDEWALLS])
        self.assertFalse(failed)
        self.assertIsNotNone(rebuild.find_group(self.root, names.SIDEWALLS))
        self.assertIn("Appearance API unavailable", unresolved[0])

    def test_only_joints_touching_replaced_group_are_removed(self):
        rebuild.run(self.model, (names.FLOOR, names.SIDEWALLS, names.BOTTLES),
                    self.builders)
        floor = rebuild.find_group(self.root, names.FLOOR)
        wall = rebuild.find_group(self.root, names.SIDEWALLS)
        bottles = rebuild.find_group(self.root, names.BOTTLES)

        class Joint:
            def __init__(self, label, one, two):
                self.name = label
                self.occurrenceOne = one
                self.occurrenceTwo = two

            def deleteMe(self):
                self_root.joints.remove(self)
                return True

        self_root = self.root
        affected = Joint("wall joint", wall, floor)
        unrelated = Joint("other joint", floor, bottles)
        self.root.joints.extend((affected, unrelated))
        completed, failed, unresolved, _ = rebuild.run(
            self.model, (names.SIDEWALLS,), self.builders)
        self.assertEqual(completed, [names.SIDEWALLS])
        self.assertFalse(failed)
        self.assertEqual(unresolved, ["wall joint"])
        self.assertEqual(self.root.joints, [unrelated])


if __name__ == "__main__":
    unittest.main()
