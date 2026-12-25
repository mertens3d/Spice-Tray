"""Geometric acceptance checks for the organic floor and exact rounded corners."""

import itertools
import math
import unittest
from unittest.mock import patch

from src import config as S
from src.geometry.floor_voronoi import (
    centered_sites, floor_cells, protected_fields, rounded_floor_cells,
)
from src.geometry.rounded_cells import rounded_polygon

def _canonical(polygon):
    return frozenset((round(x, 6), round(y, 6)) for x, y in polygon)

def _point_segment_distance(point, start, end):
    delta = (end[0]-start[0], end[1]-start[1])
    length_squared = sum(a*a for a in delta)
    projection = sum((p-a)*d for p, a, d in zip(point, start, delta))/length_squared
    t = max(0.0, min(1.0, projection))
    return math.dist(point, tuple(a+t*d for a, d in zip(start, delta)))

def _edges(polygon):
    return tuple(zip(polygon, polygon[1:]+polygon[:1]))

def _distance(first, second):
    return min(_point_segment_distance(p, a, b)
               for poly, other in ((first, second), (second, first))
               for p in poly for a, b in _edges(other))

def _cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def _center(a, b, c):
    determinant = 2*_cross(a, b, c)
    if abs(determinant) < 1e-8:
        return None
    u, v, w = (x*x+y*y for x, y in (a, b, c))
    return ((u*(b[1]-c[1])+v*(c[1]-a[1])+w*(a[1]-b[1]))/determinant,
            (u*(c[0]-b[0])+v*(a[0]-c[0])+w*(b[0]-a[0]))/determinant)

def _inside(point, bounds, margin=0):
    x0, y0, x1, y1 = bounds
    x, y = point
    return (x0+margin-1e-7 <= x <= x1-margin+1e-7
            and y0+margin-1e-7 <= y <= y1-margin+1e-7)

class VoronoiFloorTests(unittest.TestCase):
    def test_repeatable_60_cell_pattern_and_both_mirrors(self):
        cells = floor_cells()
        self.assertEqual(len(cells), 60)
        self.assertEqual(cells, floor_cells())
        canonical = {_canonical(p) for p in cells}
        self.assertEqual(len(canonical), 60)
        for p in cells:
            self.assertIn(_canonical(tuple((S.HALF_LENGTH-x, y) for x, y in p)), canonical)
            self.assertIn(_canonical(tuple((x, S.LAYER_WIDTH-y) for x, y in p)), canonical)

    def test_openings_do_not_breach_protected_fields(self):
        fields = protected_fields()
        self.assertEqual(len(fields), S.SWIM_LANE_COUNT)
        for field in fields:
            self.assertGreaterEqual(field[0], S.CORNER_COLUMN_LENGTH)
            self.assertGreaterEqual(S.HALF_LENGTH-field[2], S.SEAM_BEAM_WIDTH)
            self.assertGreaterEqual(S.HALF_LENGTH-field[2],
                S.FLOOR_BUTTERFLY_OUTLINE[0]/2+S.FLOOR_BUTTERFLY_CLEARANCE
                +S.FLOOR_BUTTERFLY_MIN_WEB)
        for polygon in floor_cells():
            matching = [field for field in fields if all(
                _inside(p, field, S.RIB_WIDTH/2) for p in polygon)]
            self.assertEqual(len(matching), 1)
        for near, far in zip(fields, fields[1:]):
            self.assertAlmostEqual(far[1]-near[3],
                                   2*(S.FOUNDATION_DIVIDER_RECEIVER_WIDTH/2+
                                      S.FOUNDATION_SHOULDER_WIDTH+S.FOUNDATION_RADIUS))

    def test_minimum_three_mm_between_disjoint_cells(self):
        cells = floor_cells()
        for a, b in itertools.combinations(cells, 2):
            self.assertGreaterEqual(_distance(a, b), S.RIB_WIDTH-1e-7)

    def test_regularized_cells_remain_convex_and_comparable_in_size(self):
        for polygon in floor_cells():
            self.assertTrue(all(_cross(polygon[i-1], v, polygon[(i+1)%len(polygon)]) > 0
                                for i, v in enumerate(polygon)))
            diameter = max(math.dist(a, b) for a, b in itertools.combinations(polygon, 2))
            self.assertLessEqual(diameter, S.FLOOR_VORONOI_MAX_SPAN)
            self.assertGreater(diameter, S.FLOOR_CLEAR_OPENING)

    def test_interior_voronoi_junctions_have_three_sites(self):
        for index, field in enumerate(protected_fields()[:2]):
            sites = centered_sites(field, S.FLOOR_VORONOI_SEED+index)
            junctions = 0
            for a, b, c in itertools.combinations(sites, 3):
                center = _center(a, b, c)
                if center is None or not _inside(center, field, 1e-5):
                    continue
                radius = math.dist(center, a)
                distances = [math.dist(center, site) for site in sites]
                if min(distances) < radius-1e-6:
                    continue
                self.assertEqual(sum(abs(d-radius)<1e-6 for d in distances), 3)
                junctions += 1
            self.assertGreater(junctions, 8)

    def test_all_opening_corners_have_full_radius_and_tangent_lines(self):
        for polygon, corners in zip(floor_cells(), rounded_floor_cells()):
            self.assertEqual(len(polygon), len(corners))
            for i, (a, mid, b) in enumerate(corners):
                center = _center(a, mid, b)
                self.assertIsNotNone(center)
                for p in (a, mid, b):
                    self.assertAlmostEqual(math.dist(center, p),
                                           S.FLOOR_OPENING_CORNER_RADIUS, places=7)
                previous_b = corners[i-1][2]
                line = tuple(x-y for x, y in zip(a, previous_b))
                radial = tuple(x-y for x, y in zip(a, center))
                self.assertAlmostEqual(sum(x*y for x, y in zip(line, radial)), 0, places=7)
                self.assertGreater(math.dist(previous_b, a), 0.05)

    def test_rounded_outlines_preserve_both_mirror_symmetries(self):
        shapes = tuple(tuple(p for corner in outline for p in corner)
                       for outline in rounded_floor_cells())
        canonical = {_canonical(p) for p in shapes}
        for p in shapes:
            self.assertIn(_canonical(tuple((S.HALF_LENGTH-x, y) for x, y in p)), canonical)
            self.assertIn(_canonical(tuple((x, S.LAYER_WIDTH-y) for x, y in p)), canonical)

    def test_rejects_undersized_ribs_or_excessive_openings(self):
        with patch.object(S, "RIB_WIDTH", 2.9):
            with self.assertRaisesRegex(ValueError, "at least 3 mm"):
                floor_cells()
        with patch.object(S, "FLOOR_VORONOI_MAX_SPAN", 15):
            with self.assertRaisesRegex(ValueError, "maximum supported span"):
                rounded_floor_cells()

    def test_rejects_unroundable_sliver(self):
        with self.assertRaisesRegex(ValueError, "full radius"):
            rounded_polygon(((0, 0), (1, 0), (1, 1), (0, 1)), 1)

if __name__ == "__main__":
    unittest.main()
