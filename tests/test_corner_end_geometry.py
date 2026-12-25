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
                 patch.object(modular, "_blend_end_receivers") as blend, \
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
                 patch.object(builders.modular, "_cut_rectangles") as cut, \
                 patch.object(builders.layer, "transform"):
                builders.columns(model)
            self.assertEqual(column.call_count, 2)
            self.assertEqual([call.args[1] for call in column.call_args_list], [0, 0])
            self.assertEqual(cut.call_count, 2)
            self.assertEqual(model.rect.call_count, 2)
            self.assertEqual(model.extrude.call_count, 2)
            sys.modules.pop("src.assembly.builders", None)
            sys.modules.pop("src.assembly.modular", None)
            sys.modules.pop("src.assembly.layer", None)


if __name__ == "__main__":
    unittest.main()
