import importlib
import sys
import types
import unittest
from unittest.mock import patch

from src import config as s
from src.geometry.modular import finger_tenons


class LongitudinalPanelSketchTests(unittest.TestCase):
    def test_curved_outer_and_flat_bridge_sketches_close_with_tongues(self):
        adsk = types.ModuleType("adsk")
        core = types.ModuleType("adsk.core")
        fusion = types.ModuleType("adsk.fusion")
        adsk.core, adsk.fusion = core, fusion
        modules = {"adsk": adsk, "adsk.core": core, "adsk.fusion": fusion}
        with patch.dict(sys.modules, modules):
            modular = importlib.import_module("src.assembly.modular")
            try:
                self._check_sketch(modular, 14, 111.95, True, False, 2)
                self._check_sketch(modular, 111.95, 228.7, False, False, 0)
                self._check_sketch(modular, 228.7, s.ASSEMBLED_LENGTH-14,
                                   False, True, 2)
            finally:
                sys.modules.pop("src.assembly.modular", None)
                sys.modules.pop("src.assembly.layer", None)

    def _check_sketch(self, modular, start, end, left_tongue, right_tongue,
                      expected_arcs):
        curves = []
        lines = types.SimpleNamespace(
            addByTwoPoints=lambda a, b: curves.append((a, b)))
        arcs = types.SimpleNamespace(
            addByThreePoints=lambda a, mid, b: curves.append((a, mid, b)))
        sketch = types.SimpleNamespace(
            sketchCurves=types.SimpleNamespace(sketchLines=lines, sketchArcs=arcs))
        body = types.SimpleNamespace(name="")
        model = types.SimpleNamespace(
            root=types.SimpleNamespace(
                sketches=types.SimpleNamespace(add=lambda plane: sketch),
                xYConstructionPlane=None),
            point=lambda x, y: (x, y),
            extrude=lambda *args: types.SimpleNamespace(
                bodies=types.SimpleNamespace(item=lambda index: body)),
            ops=types.SimpleNamespace(NewBodyFeatureOperation=1),
        )
        modular._new_longitudinal_panel_body(
            model, "panel", start, end, finger_tenons(end-start),
            s.PANEL_THICKNESS, left_tongue, right_tongue, s.PANEL_THICKNESS)
        self.assertEqual(sum(len(curve) == 3 for curve in curves), expected_arcs)
        for current, following in zip(curves, curves[1:]+curves[:1]):
            self.assertEqual(current[-1], following[0])
        if right_tongue:
            x = end-start+s.PANEL_THICKNESS
            self.assertIn(((x, s.PANEL_HEIGHT), (x, 0)), curves)


if __name__ == "__main__":
    unittest.main()
