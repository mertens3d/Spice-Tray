import importlib
import math
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

from src import config as s
from src.geometry.modular import (corner_column_geometry, corner_key_rectangles,
                                  endwall_dishes, endwall_height)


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

    def test_end_wall_has_six_through_mortises_without_receiver_columns(self):
        adsk = types.ModuleType("adsk")
        adsk.core, adsk.fusion = types.ModuleType("adsk.core"), types.ModuleType("adsk.fusion")
        with patch.dict(sys.modules, {"adsk": adsk, "adsk.core": adsk.core,
                                      "adsk.fusion": adsk.fusion}):
            module = importlib.import_module("src.assembly.components.end_wall")
            model, body = MagicMock(), MagicMock()
            with patch.object(module, "_new_longitudinal_panel_body", return_value=body), \
                 patch.object(module, "_chamfer_finger_tips"), \
                 patch.object(module, "_round_end_top"), \
                 patch.object(module, "corner_tongue_reveal"), \
                 patch.object(module, "end_seat") as seats, \
                 patch.object(module, "cut_rounded_openings"):
                module._end_panel_body(model)
            self.assertEqual(seats.call_count, 2)
            self.assertEqual(model.rect.call_count, 6)
            self.assertEqual(model.extrude.call_count, 6)
            for call in model.extrude.call_args_list:
                self.assertEqual(call.args[1], s.END_PANEL_THICKNESS)
                self.assertEqual(call.args[2], model.ops.CutFeatureOperation)

    def test_swoop_heights_and_protected_dish_footprints(self):
        length = s.LAYER_WIDTH-2*s.CORNER_COLUMN_LENGTH
        centers = tuple((s.LAYER_WIDTH/2+(index-1)
                         *(s.SWIM_LANE_CLEAR_WIDTH+s.DIVIDER_PANEL_THICKNESS))
                        -s.CORNER_COLUMN_LENGTH for index in range(3))
        self.assertAlmostEqual(endwall_height(0, length), s.CORNER_COLUMN_HEIGHT)
        self.assertAlmostEqual(endwall_height(length/2, length)
                               +s.FLOOR_THICKNESS, s.END_PANEL_CENTER_TOP_Z)
        self.assertAlmostEqual(endwall_height(centers[0], length),
                               endwall_height(centers[2], length))
        self.assertAlmostEqual(endwall_height(s.END_PEAK_START, length), s.PANEL_HEIGHT)
        self.assertAlmostEqual(endwall_height(length-s.END_PEAK_START, length), s.PANEL_HEIGHT)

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
            revolve.setAngleExtent.assert_called_with(False, -math.pi/2)
            modular._corner_cove(model, s.LAYER_WIDTH-s.CORNER_COLUMN_WIDTH)
            revolve.setAngleExtent.assert_called_with(False, math.pi/2)
            with patch.object(s, "END_FOUNDATION_RADIUS", 4.0):
                with self.assertRaisesRegex(ValueError, "matching side and end"):
                    modular._corner_cove(model, 0)
            sys.modules.pop("src.assembly.modular", None)
            sys.modules.pop("src.assembly.layer", None)

    def test_divider_reinforcements_use_one_face_and_divider_joints(self):
        adsk = types.ModuleType("adsk")
        core = types.ModuleType("adsk.core")
        fusion = types.ModuleType("adsk.fusion")
        adsk.core, adsk.fusion = core, fusion
        with patch.dict(sys.modules, {"adsk": adsk, "adsk.core": core,
                                      "adsk.fusion": fusion}):
            modular = importlib.import_module("src.assembly.components.swim_lane")
            model, body = MagicMock(), MagicMock()
            start = s.DIVIDER_PANEL_START
            sections = modular.panel_segments(
                start, s.ASSEMBLED_LENGTH-start, fractions=s.DIVIDER_PANEL_SECTION_FRACTIONS)
            with patch.object(modular, "_panel_occurrence",
                              side_effect=lambda *args: args[-1]()), \
                 patch.object(modular, "_rotation_x"), \
                 patch.object(modular, "_new_longitudinal_panel_body", return_value=body), \
                 patch.object(modular, "_chamfer_finger_tips"), \
                 patch.object(modular, "_round_divider_top"), \
                 patch.object(modular, "_round_end_tenons"), \
                 patch.object(modular, "cut_rounded_openings"), \
                 patch.object(modular, "_panel_seam_reveal"), \
                 patch.object(modular, "_butterfly_pads") as pads:
                modular._divider_panel(model, *sections[0], 0, False)
            self.assertEqual(pads.call_args.args[4], sections)
            self.assertEqual(pads.call_args.args[6], (1.0,))
            self.assertEqual(pads.call_args.args[8], s.DIVIDER_BUTTERFLY_OUTLINE)
            sys.modules.pop("src.assembly.components.swim_lane", None)
            sys.modules.pop("src.assembly.layer", None)

    def test_coupon_insert_is_cut_from_a_single_blank(self):
        adsk = types.ModuleType("adsk")
        core = types.ModuleType("adsk.core")
        fusion = types.ModuleType("adsk.fusion")
        adsk.core, adsk.fusion = core, fusion
        with patch.dict(sys.modules, {"adsk": adsk, "adsk.core": core,
                                      "adsk.fusion": fusion}):
            coupons = importlib.import_module("src.assembly.coupons")
            model = MagicMock()
            model.ops.NewBodyFeatureOperation = "new"
            model.ops.JoinFeatureOperation = "join"
            with patch.object(coupons.modular, "_panel_occurrence",
                              side_effect=lambda *args: args[-1]()), \
                 patch.object(coupons.modular, "_cut_rectangles") as cut:
                coupons._coupon_pair(model, "Finger coupon", 0, coupons.RectCoupon(3, 8, 4, 0.15))
            self.assertEqual(model.rect.call_args_list[1].args, (0, 0, 10, 8, 0))
            self.assertEqual(model.extrude.call_args_list[1].args[1:], (6, "new"))
            self.assertEqual(cut.call_count, 5)
            cuts = [call.args[1][0] for call in cut.call_args_list[1:]]
            self.assertEqual(cuts, [(-1, -1, 2, 10), (9, -1, 2, 10),
                                    (1, -1, 8, 2), (1, 4, 8, 5)])
            for call in cut.call_args_list[1:]:
                self.assertEqual(call.args[2], -4)
                self.assertEqual(call.kwargs["sketch_z"], 6)
            sys.modules.pop("src.assembly.coupons", None)
            sys.modules.pop("src.assembly.modular", None)
            sys.modules.pop("src.assembly.layer", None)

    def test_base_slots_match_longitudinal_finger_positions(self):
        adsk = types.ModuleType("adsk")
        core = types.ModuleType("adsk.core")
        fusion = types.ModuleType("adsk.fusion")
        adsk.core, adsk.fusion = core, fusion
        with patch.dict(sys.modules, {"adsk": adsk, "adsk.core": core,
                                      "adsk.fusion": fusion}):
            modular = importlib.import_module("src.assembly.components.floor")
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
            sys.modules.pop("src.assembly.components.floor", None)
            sys.modules.pop("src.assembly.layer", None)


if __name__ == "__main__":
    unittest.main()
