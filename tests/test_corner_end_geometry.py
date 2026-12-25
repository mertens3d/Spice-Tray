import importlib
import math
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

from src import config as s
from src.geometry.modular import corner_column_geometry, corner_key_rectangles


class CornerEndGeometryTests(unittest.TestCase):
    def test_curved_inner_corner_and_key_clearance(self):
        inner_x, inner_y, radius, center = corner_column_geometry()
        self.assertAlmostEqual(inner_x, s.END_PANEL_THICKNESS
                               + s.PANEL_RECEIVER_CLEARANCE
                               + s.CORNER_COLUMN_RECEIVER_WEB)
        self.assertAlmostEqual(inner_y, s.PANEL_THICKNESS
                               + s.PANEL_RECEIVER_CLEARANCE
                               + s.CORNER_COLUMN_RECEIVER_WEB)
        self.assertLess(center[0]-radius/math.sqrt(2), 10)
        key = corner_key_rectangles()[0]
        slot = corner_key_rectangles(s.CORNER_KEY_CLEARANCE)[0]
        self.assertAlmostEqual(key[0]-slot[0], s.CORNER_KEY_CLEARANCE)
        self.assertAlmostEqual(slot[2]-key[2], 2*s.CORNER_KEY_CLEARANCE)
        self.assertGreater(s.FLOOR_THICKNESS-s.CORNER_KEY_DEPTH
                           -s.CORNER_KEY_CLEARANCE, 0)
        with patch.object(s, "CORNER_KEY_DEPTH", s.FLOOR_THICKNESS):
            with self.assertRaises(ValueError):
                corner_column_geometry()

    def test_end_wall_has_backed_full_height_receivers(self):
        adsk = types.ModuleType("adsk")
        core = types.ModuleType("adsk.core")
        fusion = types.ModuleType("adsk.fusion")
        adsk.core, adsk.fusion = core, fusion
        with patch.dict(sys.modules, {"adsk": adsk, "adsk.core": core,
                                      "adsk.fusion": fusion}):
            modular = importlib.import_module("src.assembly.modular")
            model = MagicMock()
            body = MagicMock()
            with patch.object(modular, "_new_panel_body", return_value=body), \
                 patch.object(modular, "_chamfer_finger_tips"), \
                 patch.object(modular, "_blend_end_receivers") as blend, \
                 patch.object(modular, "_round_end_receiver_corners"), \
                 patch.object(modular, "_cut_rectangles") as cut:
                modular._end_panel_body(model)
            self.assertEqual(model.rect.call_count, 3)
            for call in model.rect.call_args_list:
                self.assertEqual(call.args[1], 0)
                self.assertEqual(call.args[3], s.PANEL_HEIGHT)
            blend.assert_called_once()
            rectangles = cut.call_args.args[1]
            self.assertEqual(len(rectangles), 3)
            self.assertTrue(all(y == 0 and height == s.PANEL_HEIGHT
                                for _, y, _, height in rectangles))
            self.assertEqual(cut.call_args.args[2],
                             s.END_RECEIVER_LOCAL_THICKNESS-s.END_PANEL_THICKNESS)
            self.assertEqual(cut.call_args.kwargs["sketch_z"], s.END_PANEL_THICKNESS)

            outline = modular._outline_points(100, s.PANEL_HEIGHT, [(10, 18)],
                                               s.PANEL_HEIGHT, True, True)
            index = outline.index((100+s.PANEL_THICKNESS, s.PANEL_HEIGHT))
            self.assertEqual(outline[index+1], (100+s.PANEL_THICKNESS, 0))
            sys.modules.pop("src.assembly.modular", None)
            sys.modules.pop("src.assembly.layer", None)

    def test_only_outer_columns_are_built_with_keys(self):
        adsk = types.ModuleType("adsk")
        core = types.ModuleType("adsk.core")
        fusion = types.ModuleType("adsk.fusion")
        adsk.core, adsk.fusion = core, fusion
        with patch.dict(sys.modules, {"adsk": adsk, "adsk.core": core,
                                      "adsk.fusion": fusion}):
            builders = importlib.import_module("src.assembly.builders")
            model = MagicMock()
            groups = [MagicMock(), MagicMock()]
            with patch.object(builders, "_half_group", side_effect=groups), \
                 patch.object(builders, "_in_component",
                              side_effect=lambda model, group, callback: callback()), \
                 patch.object(builders.modular, "_corner_column",
                              return_value=MagicMock()) as column, \
                 patch.object(builders.modular, "_corner_cove") as cove, \
                 patch.object(builders.modular, "_cut_rectangles") as cut, \
                 patch.object(builders.layer, "transform"):
                builders.columns(model)
            self.assertEqual(column.call_count, 2)
            self.assertEqual(cove.call_count, 2)
            self.assertEqual([call.args[1] for call in column.call_args_list], [0, 0])
            self.assertEqual(cut.call_count, 2)
            self.assertEqual(model.rect.call_count, 2)
            self.assertEqual(model.extrude.call_count, 2)
            sys.modules.pop("src.assembly.builders", None)
            sys.modules.pop("src.assembly.modular", None)
            sys.modules.pop("src.assembly.layer", None)

    def test_corner_coves_revolve_matching_end_profile_above_floor(self):
        adsk = types.ModuleType("adsk")
        core = types.ModuleType("adsk.core")
        fusion = types.ModuleType("adsk.fusion")
        adsk.core, adsk.fusion = core, fusion
        core.Point3D = types.SimpleNamespace(create=lambda x, y, z: (10*x, 10*y, 10*z))
        core.ValueInput = types.SimpleNamespace(createByReal=lambda value: value)
        with patch.dict(sys.modules, {"adsk": adsk, "adsk.core": core,
                                      "adsk.fusion": fusion}):
            modular = importlib.import_module("src.assembly.modular")
            model = MagicMock()
            sketch = model.wall_sketch.return_value
            sketch.modelToSketchSpace.side_effect = lambda point: point
            sketch.profiles.count = 1
            lines = sketch.sketchCurves.sketchLines.addByTwoPoints
            arc = sketch.sketchCurves.sketchArcs.addByThreePoints
            modular._corner_cove(model, 0)
            inner = s.END_PANEL_THICKNESS+s.FINGER_SLOT_CLEARANCE
            shoulder = inner+s.END_FOUNDATION_SHOULDER_WIDTH
            outer = shoulder+s.END_FOUNDATION_RADIUS
            self.assertEqual(lines.call_args_list[0].args,
                             ((inner, 14, 4), (inner, 14, 9)))
            self.assertEqual(arc.call_args.args[0], (shoulder, 14, 9))
            self.assertEqual(arc.call_args.args[2], (outer, 14, 4))
            revolve = model.root.features.revolveFeatures.createInput.return_value
            revolve.setAngleExtent.assert_called_with(False, math.pi/2)
            modular._corner_cove(model, s.LAYER_WIDTH-s.CORNER_COLUMN_WIDTH)
            revolve.setAngleExtent.assert_called_with(False, -math.pi/2)
            with patch.object(s, "END_FOUNDATION_RADIUS", 4.0):
                with self.assertRaisesRegex(ValueError, "matching side and end"):
                    modular._corner_cove(model, 0)
            sys.modules.pop("src.assembly.modular", None)
            sys.modules.pop("src.assembly.layer", None)

    def test_hardware_builds_all_keys_and_hidden_coupons(self):
        adsk = types.ModuleType("adsk")
        core = types.ModuleType("adsk.core")
        fusion = types.ModuleType("adsk.fusion")
        adsk.core, adsk.fusion = core, fusion
        with patch.dict(sys.modules, {"adsk": adsk, "adsk.core": core,
                                      "adsk.fusion": fusion}):
            builders = importlib.import_module("src.assembly.builders")
            model = MagicMock()
            groups = [MagicMock(), MagicMock(), MagicMock(), MagicMock()]

            def build_in_group(model, group, callback):
                if group is groups[3]:
                    self.assertTrue(group.isLightBulbOn)
                return callback()

            with patch.object(builders, "_half_group", side_effect=groups), \
                 patch.object(builders, "_in_component",
                              side_effect=build_in_group), \
                 patch.object(builders.modular, "_butterfly_key") as key, \
                 patch.object(builders.modular, "_rotation_x"), \
                 patch.object(builders, "_coupon_pair") as pair, \
                 patch.object(builders, "_coupon_butterfly") as butterfly_coupon, \
                 patch.object(builders, "_coupon_wall_butterfly") as wall_coupon:
                builders.hardware(model)
            self.assertEqual(key.call_count, 14)
            divider_calls = key.call_args_list[8:]
            centers = builders.layer.interior_divider_centers()
            joints = [section[1] for section in builders._divider_sections()[:-1]]
            for call, (joint, center) in zip(
                    divider_calls, ((joint, center) for joint in joints for center in centers)):
                self.assertAlmostEqual(call.args[2], joint)
                self.assertAlmostEqual(
                    call.args[3], center+s.DIVIDER_BUTTERFLY_TOTAL_THICKNESS/2)
                self.assertAlmostEqual(
                    call.args[4], s.FLOOR_THICKNESS+s.DIVIDER_BUTTERFLY_CENTER_HEIGHT)
                self.assertEqual(call.args[5], s.DIVIDER_BUTTERFLY_TOTAL_THICKNESS)
            self.assertEqual(pair.call_count, 3)
            butterfly_coupon.assert_called_once()
            self.assertEqual(wall_coupon.call_count, 2)
            self.assertFalse(groups[3].isLightBulbOn)
            sys.modules.pop("src.assembly.builders", None)
            sys.modules.pop("src.assembly.modular", None)
            sys.modules.pop("src.assembly.layer", None)

    def test_divider_reinforcements_are_symmetric_and_use_divider_joints(self):
        adsk = types.ModuleType("adsk")
        core = types.ModuleType("adsk.core")
        fusion = types.ModuleType("adsk.fusion")
        adsk.core, adsk.fusion = core, fusion
        with patch.dict(sys.modules, {"adsk": adsk, "adsk.core": core,
                                      "adsk.fusion": fusion}):
            modular = importlib.import_module("src.assembly.modular")
            model, body = MagicMock(), MagicMock()
            start = s.HALF_END_WALL+s.END_RECEIVER_LOCAL_THICKNESS
            sections = modular.panel_segments(
                start, s.ASSEMBLED_LENGTH-start, fractions=s.DIVIDER_PANEL_SECTION_FRACTIONS)
            with patch.object(modular, "_panel_occurrence",
                              side_effect=lambda *args: args[-1]()), \
                 patch.object(modular, "_rotation_x"), \
                 patch.object(modular, "_new_longitudinal_panel_body", return_value=body), \
                 patch.object(modular, "_chamfer_finger_tips"), \
                 patch.object(modular, "_butterfly_pads") as pads:
                modular._divider_panel(model, *sections[0], 0, False)
            self.assertEqual(pads.call_args.args[4], sections)
            self.assertEqual(pads.call_args.args[6], (0.5, -0.5))
            self.assertEqual(pads.call_args.args[8], s.DIVIDER_BUTTERFLY_OUTLINE)
            sys.modules.pop("src.assembly.modular", None)
            sys.modules.pop("src.assembly.layer", None)

    def test_coupon_insert_is_cut_from_a_single_blank(self):
        adsk = types.ModuleType("adsk")
        core = types.ModuleType("adsk.core")
        fusion = types.ModuleType("adsk.fusion")
        adsk.core, adsk.fusion = core, fusion
        with patch.dict(sys.modules, {"adsk": adsk, "adsk.core": core,
                                      "adsk.fusion": fusion}):
            builders = importlib.import_module("src.assembly.builders")
            model = MagicMock()
            model.ops.NewBodyFeatureOperation = "new"
            model.ops.JoinFeatureOperation = "join"
            with patch.object(builders.modular, "_panel_occurrence",
                              side_effect=lambda *args: args[-1]()), \
                 patch.object(builders.modular, "_cut_rectangles") as cut:
                builders._coupon_pair(model, "Finger coupon", 0, 3, 8, 4, 0.15)
            self.assertEqual(model.rect.call_args_list[1].args, (0, 0, 10, 8, 0))
            self.assertEqual(model.extrude.call_args_list[1].args[1:], (6, "new"))
            self.assertEqual(cut.call_count, 5)
            cuts = [call.args[1][0] for call in cut.call_args_list[1:]]
            self.assertEqual(cuts, [(-1, -1, 2, 10), (9, -1, 2, 10),
                                    (1, -1, 8, 2), (1, 4, 8, 5)])
            for call in cut.call_args_list[1:]:
                self.assertEqual(call.args[2], -4)
                self.assertEqual(call.kwargs["sketch_z"], 6)
            sys.modules.pop("src.assembly.builders", None)
            sys.modules.pop("src.assembly.modular", None)
            sys.modules.pop("src.assembly.layer", None)

    def test_base_slots_match_longitudinal_finger_positions(self):
        adsk = types.ModuleType("adsk")
        core = types.ModuleType("adsk.core")
        fusion = types.ModuleType("adsk.fusion")
        adsk.core, adsk.fusion = core, fusion
        with patch.dict(sys.modules, {"adsk": adsk, "adsk.core": core,
                                      "adsk.fusion": fusion}):
            modular = importlib.import_module("src.assembly.modular")
            model, body = MagicMock(), MagicMock()
            with patch.object(modular, "_cut_rectangles") as cut:
                modular._base_slots(model, body)
            rectangles = cut.call_args.args[1]
            for start, end in modular.panel_segments(
                    s.CORNER_COLUMN_LENGTH, s.ASSEMBLED_LENGTH-s.CORNER_COLUMN_LENGTH,
                    fractions=s.SIDE_PANEL_SECTION_FRACTIONS):
                for left, right in modular.finger_tenons(
                        end-start, seam=s.HALF_LENGTH-start):
                    if start+right > s.HALF_LENGTH:
                        continue
                    expected = (round(start+left-s.FINGER_SLOT_CLEARANCE, 8),
                                -s.FINGER_SLOT_CLEARANCE,
                                round(right-left+2*s.FINGER_SLOT_CLEARANCE, 8),
                                s.PANEL_THICKNESS+2*s.FINGER_SLOT_CLEARANCE)
                    self.assertTrue(any(all(abs(a-b) < 1e-7 for a, b in zip(rect, expected))
                                        for rect in rectangles))
            self.assertTrue(all(x+width <= s.HALF_LENGTH+1e-8
                                for x, _, width, _ in rectangles))
            sys.modules.pop("src.assembly.modular", None)
            sys.modules.pop("src.assembly.layer", None)


if __name__ == "__main__":
    unittest.main()
