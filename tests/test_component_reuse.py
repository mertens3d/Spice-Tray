"""Mock the Fusion boundary, and verify component identities and placements."""

from collections import Counter
from contextlib import ExitStack
import importlib
import math
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

from src import config as S

MODULES = ("parts", "hardware", "coupons", "reuse", "modular", "layer")

def _load_modules(stack):
    adsk = types.ModuleType("adsk")
    adsk.core = types.ModuleType("adsk.core")
    adsk.fusion = types.ModuleType("adsk.fusion")
    stack.enter_context(patch.dict(sys.modules, {
        "adsk": adsk, "adsk.core": adsk.core, "adsk.fusion": adsk.fusion}))
    package = importlib.import_module("src.assembly")
    for name in MODULES:
        sys.modules.pop(f"src.assembly.{name}", None)
        if hasattr(package, name):
            delattr(package, name)
    modules = [importlib.import_module(f"src.assembly.{name}") for name in MODULES]
    return modules

class AssemblyRecorder:
    def __init__(self):
        self.model = types.SimpleNamespace(root="root")
        self.placements = []
        self.builds = []
        self.mirrors = []
        self.groups = []

    def group(self, model, name):
        group = types.SimpleNamespace(component=name, isLightBulbOn=True)
        self.groups.append(group)
        return group

    def scope(self, model, group, callback):
        previous = model.root
        model.root = group.component
        try:
            return callback()
        finally:
            model.root = previous

    def create(self, name, position, rotation):
        component = types.SimpleNamespace(name=name)
        occurrence = types.SimpleNamespace(component=component)
        self.builds.append(component)
        self.place(self.model, occurrence, position, rotation)
        return occurrence

    def place(self, model, master, position, rotation=None):
        self.placements.append((master.component, model.root, position, rotation))
        return master

    def mirror(self, model, master, specification, pose):
        name, axis = specification
        result = self.create(name, *pose)
        self.mirrors.append((master.component, result.component, axis))
        return result

    def quantities(self):
        return sorted(Counter(id(p[0]) for p in self.placements).values())

class ComponentReuseTests(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        (self.parts, self.hardware, self.coupons, self.reuse,
         self.modular, self.layer) = _load_modules(self.stack)
        self.addCleanup(self._clear_modules)
        self.r = AssemblyRecorder()
        self.model = self.r.model
        for name, method in (("group", self.r.group), ("in_component", self.r.scope),
                             ("instance", self.r.place), ("mirror", self.r.mirror),
                             ("reverse_panel_rotation", lambda: "reverse"),
                             ("end_rotation", lambda: "opposite end")):
            self.stack.enter_context(patch.object(self.reuse, name, side_effect=method))
        self.stack.enter_context(patch.object(self.modular, "_rotation_x",
                                              return_value="upright"))
        self.stack.enter_context(patch.object(self.layer, "transform",
                                              return_value="half turn"))

    def _clear_modules(self):
        package = importlib.import_module("src.assembly")
        for name in MODULES:
            sys.modules.pop(f"src.assembly.{name}", None)
            if hasattr(package, name):
                delattr(package, name)

    def _patch(self, name, callback):
        return self.stack.enter_context(patch.object(self.modular, name, side_effect=callback))

    def _panel(self, model, name, x, y, z, rotation, build):
        return self.r.create(name, (x, y, z), rotation)

    def _side(self, model, start, end, side, exploded):
        return self.r.create("Side", (start, self.parts._side_y(side),
                                      self.parts._panel_z()), "upright")

    def _divider(self, model, start, end, index, exploded):
        return self.r.create("Divider", (start, self.parts._divider_y(index),
                                         self.parts._panel_z()), "upright")

    def test_floor_uses_one_master_and_rotated_instance(self):
        master = self._patch("_build_base", lambda m: self.r.create(
            "Floor", (0, 0, 0), None))
        self.parts.floor(self.model)
        master.assert_called_once()
        self.assertEqual(self.r.quantities(), [2])
        self.assertEqual(self.r.placements[1][2:],
                         ((S.ASSEMBLED_LENGTH, S.LAYER_WIDTH, 0), "half turn"))

    def test_columns_are_one_master_and_one_physical_mirror(self):
        master_builder = self._patch("_panel_occurrence", self._panel)
        self.parts.columns(self.model)
        self.assertEqual(master_builder.call_count, 1)
        self.assertEqual(self.r.quantities(), [2, 2])
        self.assertEqual(self.r.mirrors[0][2], "Y")
        self.assertEqual({entry[2] for entry in self.r.placements},
                         {(0, 0, 0), (0, S.LAYER_WIDTH, 0),
                          (S.ASSEMBLED_LENGTH, 0, 0),
                          (S.ASSEMBLED_LENGTH, S.LAYER_WIDTH, 0)})

    def test_corner_master_retains_cove_receiver_and_floor_key(self):
        model = MagicMock()
        with patch.object(self.modular, "_corner_column") as column, \
             patch.object(self.modular, "_corner_cove") as cove, \
             patch.object(self.modular, "_cut_rectangles") as cut, \
             patch.object(self.modular, "corner_receiver_reveal"):
            self.parts._corner_body(model)
        column.assert_called_once_with(model, 0, 0, model.ops.NewBodyFeatureOperation)
        cove.assert_called_once_with(model, 0)
        self.assertEqual(len(cut.call_args.args[1]), 2)
        self.assertEqual(model.rect.call_args.args[:4], self.modular.corner_key_rectangles()[0])
        self.assertEqual(model.extrude.call_args.args[1], -S.CORNER_KEY_DEPTH-0.05)

    def test_outer_sidewalls_use_two_opposite_hands(self):
        side = self._patch("_side_panel", self._side)
        self.parts.sidewalls(self.model)
        self.assertEqual(side.call_count, 1)
        self.assertEqual(self.r.quantities(), [2, 2])
        self.assertEqual(self.r.mirrors[0][2], "X")
        left, _, right = self.parts.side_sections()
        self.assertEqual([entry[2][0] for entry in self.r.placements],
                         [left[0], left[0], right[1], right[1]])
        self.assertEqual([entry[3] for entry in self.r.placements],
                         ["upright", "reverse", "upright", "reverse"])

    def test_end_walls_share_one_master(self):
        end = self._patch("_end_panel", lambda *args: self.r.create(
            "End", (0, S.CORNER_COLUMN_LENGTH, self.parts._panel_z()), "end"))
        self.parts.end_walls(self.model)
        self.assertEqual(end.call_count, 1)
        self.assertEqual(self.r.quantities(), [2])
        self.assertEqual(self.r.placements[1][2],
                         (S.ASSEMBLED_LENGTH, S.LAYER_WIDTH-S.CORNER_COLUMN_LENGTH,
                          S.FLOOR_THICKNESS))

    def test_outer_divider_crest_families_are_not_conflated(self):
        divider = self._patch("_divider_panel", self._divider)
        self.parts.dividers(self.model)
        self.assertEqual(divider.call_count, 2)
        self.assertEqual(self.r.quantities(), [1, 1, 2, 2])
        self.assertEqual([mirror[2] for mirror in self.r.mirrors], ["X", "X"])
        self.assertEqual({p[2][1] for p in self.r.placements},
                         {self.parts._divider_y(i) for i in range(3)})

    def test_bridges_reuse_one_side_and_one_divider_master(self):
        side = self._patch("_side_panel", self._side)
        divider = self._patch("_divider_panel", self._divider)
        self.parts.bridges(self.model)
        self.assertEqual(side.call_count, 1)
        self.assertEqual(divider.call_count, 1)
        self.assertEqual(self.r.quantities(), [2, 3])
        self.assertFalse(self.r.mirrors)

    def test_hardware_reuses_three_distinct_key_profiles(self):
        def key(model, name, x, y, z, thickness, rotation, outline):
            return self.r.create(name, (x, y, z), rotation)
        builder = self._patch("_butterfly_key", key)
        with patch.object(self.coupons, "build") as coupons:
            self.hardware.hardware(self.model)
        self.assertEqual(builder.call_count, 3)
        self.assertEqual(self.r.quantities(), [4, 4, 6])
        self.assertEqual([p[2] for p in self.r.placements],
                         list(self.hardware._floor_positions()
                              +self.hardware._side_positions()+self.hardware._divider_positions()))
        coupons.assert_called_once_with(self.model)
        self.assertEqual(self.model.root, "root")
        self.assertFalse(self.r.groups[-1].isLightBulbOn)

    def test_key_centers_remain_on_current_seams(self):
        self.assertEqual({p[0] for p in self.hardware._floor_positions()}, {S.HALF_LENGTH})
        self.assertEqual({p[0] for p in self.hardware._side_positions()},
                         {s[1] for s in self.parts.side_sections()[:-1]})
        self.assertEqual({p[0] for p in self.hardware._divider_positions()},
                         {s[1] for s in self.parts.divider_sections()[:-1]})

    def test_bottles_reuse_equal_lengths(self):
        with patch.object(self.parts, "_bottle_master",
                          side_effect=lambda m, length, pos: self.r.create(
                              f"Bottle {length}", pos, None)):
            self.parts.bottles(self.model)
        self.assertEqual(len(self.r.placements), 8)
        self.assertEqual(self.r.quantities(), [1, 1, 1, 1, 1, 1, 2])

    def test_asymmetric_sections_rejected_instead_of_misplaced(self):
        with self.assertRaisesRegex(ValueError, "symmetric"):
            self.parts._symmetric_sections(((0, 100), (100, 200), (200, 300)))

    def test_native_reflection_removes_seed_not_mirrored_result(self):
        model = MagicMock()
        seed, reflected = MagicMock(), MagicMock()
        component = model.root
        component.bRepBodies.count = 2
        component.bRepBodies.item.return_value = reflected
        reflected.isSolid = True
        adsk = self.reuse.adsk
        adsk.core.ObjectCollection = MagicMock()
        adsk.fusion.DesignTypes = types.SimpleNamespace(ParametricDesignType=1)
        model.design.designType = 1
        def remove(body):
            self.assertIs(body, seed)
            component.bRepBodies.count = 1
            return True
        component.features.removeFeatures.add.side_effect = remove
        result = self.reuse._reflect_seed(model, seed, "X")
        inputs = component.features.mirrorFeatures.createInput
        self.assertIs(inputs.call_args.args[1], component.yZConstructionPlane)
        self.assertFalse(inputs.return_value.isCombine)
        self.assertIs(result, reflected)

    def test_mirror_verification_rejects_wrong_bounds(self):
        def body(lo, hi):
            return types.SimpleNamespace(volume=5, boundingBox=types.SimpleNamespace(
                minPoint=types.SimpleNamespace(x=lo, y=0, z=0),
                maxPoint=types.SimpleNamespace(x=hi, y=1, z=2)))
        self.reuse._verify_mirror(body(0, 3), body(-3, 0), "X")
        with self.assertRaisesRegex(RuntimeError, "bounds"):
            self.reuse._verify_mirror(body(0, 3), body(0, 3), "X")

if __name__ == "__main__":
    unittest.main()
