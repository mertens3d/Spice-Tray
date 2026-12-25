"""Mock Fusion floor construction to verify pattern switching and protected-body join."""

import importlib
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

from src import config as S
from src.geometry.floor_pattern import opening_centers, rounded_diamond_corners
from src.geometry.floor_voronoi import rounded_floor_cells

class FloorBuildTests(unittest.TestCase):
    def setUp(self):
        adsk = types.ModuleType("adsk")
        adsk.core = types.ModuleType("adsk.core")
        adsk.core.ObjectCollection = MagicMock()
        self.adsk = adsk
        self.modules = patch.dict(sys.modules, {"adsk": adsk, "adsk.core": adsk.core})
        self.modules.start()
        self.addCleanup(self.modules.stop)
        self.builder = importlib.import_module("src.geometry.floor_build")
        self.stub = patch.object(self.builder, "adsk", adsk)
        self.stub.start()
        self.addCleanup(self.stub.stop)

    def test_legacy_diamond_openings_are_identical(self):
        expected = tuple(rounded_diamond_corners(
            x, y, S.FLOOR_CLEAR_OPENING, S.FLOOR_OPENING_CORNER_RADIUS)
            for x, y in opening_centers(S.HALF_LENGTH, S.LAYER_WIDTH,
                                        S.RIB_WIDTH, S.FLOOR_CLEAR_OPENING))
        self.assertEqual(self.builder.openings("diamond"), expected)

    def test_voronoi_dispatch_and_invalid_pattern(self):
        self.assertEqual(self.builder.openings("voronoi"), rounded_floor_cells())
        with self.assertRaisesRegex(ValueError, "Unknown FLOOR_PATTERN"):
            self.builder.openings("unknown")

    def test_one_sketch_cut_then_join_preserves_protected_body(self):
        model = MagicMock()
        model.tracker = None
        body = model.root.bRepBodies.item.return_value
        body.isSolid = True
        model.root.bRepBodies.count = 1
        sketch = model.root.sketches.add.return_value
        sketch.profiles.count = len(rounded_floor_cells())
        slab_feature, cut_feature = MagicMock(), MagicMock()
        slab = slab_feature.bodies.item.return_value
        cut_feature.bodies = [slab]
        model.extrude.side_effect = [slab_feature, cut_feature]
        tools = self.adsk.core.ObjectCollection.create.return_value
        tools.count = 1
        self.builder.create_floor(model, "voronoi")
        self.assertEqual(model.extrude.call_count, 2)
        self.assertEqual(model.extrude.call_args.args[1:],
                         (S.RIB_DEPTH, model.ops.CutFeatureOperation, [slab]))
        self.assertFalse(sketch.isComputeDeferred)
        count = sum(len(opening) for opening in rounded_floor_cells())
        self.assertEqual(sketch.sketchCurves.sketchArcs.addByThreePoints.call_count, count)
        self.assertEqual(sketch.sketchCurves.sketchLines.addByTwoPoints.call_count, count)
        combines = model.root.features.combineFeatures
        combines.createInput.assert_called_once_with(body, tools)
        self.assertFalse(combines.createInput.return_value.isKeepToolBodies)
        self.assertEqual(combines.createInput.return_value.operation, model.ops.JoinFeatureOperation)

    def test_existing_lattice_entry_respects_pattern_setting(self):
        lattice = importlib.import_module("src.geometry.lattice")
        for pattern in ("voronoi", "diamond"):
            with patch.object(S, "FLOOR_PATTERN", pattern), \
                 patch.object(lattice.floor_build, "create_floor") as create:
                lattice.create_floor("model")
                create.assert_called_once_with("model", pattern)

    def test_invalid_profiles_stop_before_cut_and_join(self):
        model = MagicMock()
        model.tracker = None
        model.root.sketches.add.return_value.profiles.count = 0
        with self.assertRaisesRegex(RuntimeError, "Expected 60"):
            self.builder.create_floor(model, "voronoi")
        self.assertEqual(model.extrude.call_count, 1)
        model.root.features.combineFeatures.add.assert_not_called()

if __name__ == "__main__":
    unittest.main()
