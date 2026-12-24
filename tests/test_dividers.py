import unittest

from src.geometry.dividers import transition_arc_points


def circle_center(a, b, c):
    ax, ay = a
    bx, by = b
    cx, cy = c
    determinant = 2*(ax*(by-cy) + bx*(cy-ay) + cx*(ay-by))
    squared = (ax*ax+ay*ay, bx*bx+by*by, cx*cx+cy*cy)
    return (
        (squared[0]*(by-cy) + squared[1]*(cy-ay) + squared[2]*(ay-by))/determinant,
        (squared[0]*(cx-bx) + squared[1]*(ax-cx) + squared[2]*(bx-ax))/determinant,
    )


class DividerTransitionTests(unittest.TestCase):
    def test_transition_ends_and_tangents(self):
        start, mid1, join, mid2, end = transition_arc_points(8, 46, 27.5, 30)
        self.assertEqual(start, (8, 46))
        self.assertEqual(end, (38, 27.5))
        center1 = circle_center(start, mid1, join)
        center2 = circle_center(join, mid2, end)
        self.assertAlmostEqual(center1[0], start[0])
        self.assertAlmostEqual(center2[0], end[0])
        slope1 = -(join[0]-center1[0])/(join[1]-center1[1])
        slope2 = -(join[0]-center2[0])/(join[1]-center2[1])
        self.assertAlmostEqual(slope1, slope2)

    def test_invalid_transition(self):
        with self.assertRaises(ValueError):
            transition_arc_points(8, 27.5, 27.5, 30)


if __name__ == "__main__":
    unittest.main()
