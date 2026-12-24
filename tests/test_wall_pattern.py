import unittest

from src.geometry.wall_pattern import side_circles, end_circles, divider_circles, validate_circles


class CircularPerforationTests(unittest.TestCase):
    def test_patterns_obey_protected_fields_and_are_reproducible(self):
        for pattern in (side_circles,end_circles,divider_circles):
            circles = pattern()
            self.assertEqual(len(circles),8)
            self.assertEqual(circles,pattern())
            self.assertTrue(all(4 <= radius <= 15 for _,_,radius in circles))

    def test_invalid_spacing_and_boundary_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_circles([(10,10,4),(20,10,4)],0,30,0,20,3)
        with self.assertRaises(ValueError):
            validate_circles([(3,10,4)],0,30,0,20,3)

    def test_side_and_divider_patterns_are_length_symmetric(self):
        for pattern in (side_circles,divider_circles):
            circles = pattern()
            midpoint = (circles[0][0]+circles[-1][0])/2
            for first,last in zip(circles,reversed(circles)):
                self.assertAlmostEqual(first[0]+last[0],2*midpoint)
                self.assertEqual(first[1:],last[1:])


if __name__ == "__main__":
    unittest.main()
