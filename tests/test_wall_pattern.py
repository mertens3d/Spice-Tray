import math
import unittest

from src import config as s
from src.geometry.wall_pattern import side_circles, end_circles, divider_circles, validate_circles


class CircularPerforationTests(unittest.TestCase):
    def test_patterns_are_valid_and_deterministic(self):
        for pattern,count in ((side_circles,7),(end_circles,8),(divider_circles,8)):
            circles = pattern()
            self.assertEqual(len(circles),count)
            self.assertEqual(circles,pattern())
            for i,(x,z,r) in enumerate(circles):
                for ox,oz,other in circles[:i]:
                    self.assertGreaterEqual(math.hypot(x-ox,z-oz)+1e-8,r+other+4)

    def test_adjacent_bottoms_are_not_aligned(self):
        for pattern in (side_circles,end_circles,divider_circles):
            circles = pattern()
            for (_,z,r),(_,next_z,next_r) in zip(circles,circles[1:]):
                self.assertNotAlmostEqual(z-r,next_z-next_r)

    def test_strap_patch_has_four_mm_clearance(self):
        left = s.STRAP_SLOT_CENTER_X-s.STRAP_REINFORCEMENT_WIDTH/2
        right = s.STRAP_SLOT_CENTER_X+s.STRAP_REINFORCEMENT_WIDTH/2
        for x,z,r in side_circles():
            distance = math.hypot(max(left-x,0,x-right),
                                  max(s.STRAP_REINFORCEMENT_BOTTOM-z,0,z-s.DEPTH))
            self.assertGreaterEqual(distance+1e-8,r+4)

    def test_invalid_spacing_and_boundary_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_circles([(10,10,4),(21,10,4)],0,30,0,20,4)
        with self.assertRaises(ValueError):
            validate_circles([(3,10,4)],0,30,0,20,4)


if __name__ == "__main__":
    unittest.main()
