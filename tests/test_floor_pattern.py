import math
import random
import unittest

from src.geometry.floor_pattern import rib_polygons


def inside(point, polygon):
    x, y = point
    result = False
    for (x1, y1), (x2, y2) in zip(polygon, polygon[1:] + polygon[:1]):
        if (y1 > y) != (y2 > y):
            crossing = x1 + (y-y1)*(x2-x1)/(y2-y1)
            if x < crossing:
                result = not result
    return result


class FloorPatternTests(unittest.TestCase):
    def test_both_families_cover_entire_field_without_missing_partial_ribs(self):
        x0, x1, y0, y1 = 2.95, 170.325, 2.95, 219.3
        cx, cy = 170.325/2, 222.25/2
        ribs = list(rib_polygons(x0, x1, y0, y1, 3.0, 16.5, (cx, cy)))
        pitch = 19.5*math.sqrt(2)
        half_band = 3.0/math.sqrt(2)
        randomizer = random.Random(134)
        points = [(randomizer.uniform(x0, x1), randomizer.uniform(y0, y1))
                  for _ in range(5000)]
        points.extend((x, y) for x in (3.0, 3.2, 169.9, 170.2)
                      for y in (3.0, 3.2, 219.0, 219.2))
        for slope in (1, -1):
            family = [polygon for direction, _, polygon in ribs if direction == slope]
            self.assertTrue(family)
            for x, y in points:
                v = (x-cx)-slope*(y-cy)
                expected = abs(v-round(v/pitch)*pitch) < half_band
                actual = any(inside((x, y), polygon) for polygon in family)
                self.assertEqual(expected, actual, (slope, x, y))

    def test_ribs_are_clipped_to_field_and_reach_seam(self):
        ribs = list(rib_polygons(2.95, 170.325, 2.95, 219.3, 3, 16.5))
        self.assertEqual({slope for slope, _, _ in ribs}, {-1, 1})
        for slope in (-1, 1):
            self.assertTrue(any(abs(x-170.325) < 1e-8
                                for direction, _, poly in ribs if direction == slope
                                for x, _ in poly))
        for _, _, polygon in ribs:
            for x, y in polygon:
                self.assertTrue(2.95-1e-8 <= x <= 170.325+1e-8)
                self.assertTrue(2.95-1e-8 <= y <= 219.3+1e-8)

    def test_rejects_invalid_dimensions(self):
        with self.assertRaises(ValueError):
            list(rib_polygons(0, 1, 0, 1, 0, 16.5))

    def test_unprotected_lattice_has_both_mirror_symmetries(self):
        length, width = 170.325, 222.25
        ribs = list(rib_polygons(0, length, 0, width, 3, 16.5))
        polygons = [polygon for _, _, polygon in ribs]
        randomizer = random.Random(135)
        for _ in range(1000):
            x, y = randomizer.uniform(0, length), randomizer.uniform(0, width)
            present = any(inside((x, y), poly) for poly in polygons)
            for mirror in ((length-x, y), (x, width-y), (length-x, width-y)):
                self.assertEqual(present, any(inside(mirror, poly) for poly in polygons))

    def test_rotated_half_has_matching_rib_intersections_at_seam(self):
        length, width = 170.325, 222.25
        polygons = [polygon for _, _, polygon in
                    rib_polygons(0, length, 0, width, 3, 16.5)]
        for i in range(1, 1000):
            y = width*i/1000
            left = any(inside((length-1e-6, y), poly) for poly in polygons)
            rotated = any(inside((length-1e-6, width-y), poly) for poly in polygons)
            self.assertEqual(left, rotated, y)


if __name__ == "__main__":
    unittest.main()
