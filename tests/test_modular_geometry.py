import unittest

from src import config as s
from src.geometry.modular import (
    butterfly_pad_envelope,
    butterfly_profile,
    finger_tenons,
    fits_bed,
    foundation_profile,
    longitudinal_profile,
    panel_segments,
    receiver_width,
    static_clearance_summary,
    voronoi_openings,
)


class ModularGeometryTests(unittest.TestCase):
    def test_center_section_bridges_base_seam(self):
        sections = panel_segments(14, s.ASSEMBLED_LENGTH-14)
        seam = s.HALF_LENGTH
        self.assertEqual(len(sections), 3)
        self.assertLess(sections[1][0], seam)
        self.assertGreater(sections[1][1], seam)
        self.assertAlmostEqual(sections[0][1], sections[1][0])

    def test_finger_intervals_fit_without_edge_overrun(self):
        intervals = finger_tenons(100)
        self.assertTrue(intervals)
        self.assertGreaterEqual(intervals[0][0], s.PANEL_FINGER_EDGE_MARGIN)
        self.assertLessEqual(intervals[-1][1], 100-s.PANEL_FINGER_EDGE_MARGIN)
        self.assertEqual(receiver_width(2.5, 0.2), 2.7)

    def test_centered_fingers_avoid_seam_with_receiver_clearance(self):
        sections = panel_segments(s.CORNER_COLUMN_LENGTH,
                                  s.ASSEMBLED_LENGTH-s.CORNER_COLUMN_LENGTH,
                                  fractions=s.SIDE_PANEL_SECTION_FRACTIONS)
        for start, end in sections:
            seam = s.HALF_LENGTH-start
            fingers = finger_tenons(end-start, seam=seam)
            self.assertAlmostEqual(fingers[0][0]+fingers[-1][1], end-start)
            for left, right in fingers:
                self.assertAlmostEqual(right-left, 8)
                self.assertFalse(left-s.FINGER_SLOT_CLEARANCE < seam
                                 < right+s.FINGER_SLOT_CLEARANCE)
            for first, second in zip(fingers, fingers[1:]):
                self.assertAlmostEqual(second[0]-first[0], s.PANEL_FINGER_PITCH)
        self.assertAlmostEqual(8+2*s.FINGER_SLOT_CLEARANCE, 8.3)

    def test_butterfly_key_and_mortise_are_rounded_and_offset(self):
        key = butterfly_profile()
        mortise = butterfly_profile(clearance=s.BUTTERFLY_CLEARANCE)
        self.assertEqual(len(key), 12)
        self.assertEqual(sum(middle is not None for _, middle, _ in key), 6)
        for outline in (key, mortise):
            for current, following in zip(outline, outline[1:]+outline[:1]):
                self.assertAlmostEqual(current[2][0], following[0][0])
                self.assertAlmostEqual(current[2][1], following[0][1])
        self.assertAlmostEqual(key[0][0][0]-mortise[0][0][0],
                               s.BUTTERFLY_CLEARANCE)
        self.assertAlmostEqual(mortise[3][1][1]-key[3][1][1],
                               -s.BUTTERFLY_CLEARANCE)
        with self.assertRaises(ValueError):
            butterfly_profile(radius=0.1, clearance=0.15)

    def test_foundation_has_specified_shoulder_and_width(self):
        inner, shoulder, outer = foundation_profile(
            s.FOUNDATION_DIVIDER_RECEIVER_WIDTH)
        self.assertAlmostEqual(inner, 1.4)
        self.assertAlmostEqual(shoulder-inner, 1.2)
        self.assertAlmostEqual(outer-shoulder, 5)
        self.assertAlmostEqual(2*outer, 15.2)

    def test_butterfly_pads_clear_foundations_and_retain_nominal_web(self):
        for kind in ("SIDE", "DIVIDER"):
            outline = getattr(s, kind+"_BUTTERFLY_OUTLINE")
            clearance = getattr(s, kind+"_BUTTERFLY_CLEARANCE")
            web = getattr(s, kind+"_BUTTERFLY_MIN_WEB")
            center = getattr(s, kind+"_BUTTERFLY_CENTER_HEIGHT")
            length, bottom, top = butterfly_pad_envelope(
                outline, clearance, web, s.BUTTERFLY_PAD_END_RADIUS, center)
            self.assertGreaterEqual(length-s.BUTTERFLY_PAD_END_RADIUS,
                                    outline[0]/2+clearance+web)
            self.assertGreaterEqual(center-bottom, outline[1]/2+clearance+web)
            self.assertGreater(s.FLOOR_THICKNESS+bottom,
                               s.FLOOR_THICKNESS+s.FOUNDATION_RADIUS)
            if kind == "DIVIDER":
                self.assertGreater(
                    s.FLOOR_THICKNESS+bottom-s.DIVIDER_BUTTERFLY_BLEND_RADIUS,
                    s.FLOOR_THICKNESS+s.FOUNDATION_RADIUS)
            self.assertLess(s.FLOOR_THICKNESS+top, s.DIVIDER_PANEL_MAIN_TOP_Z)

    def test_voronoi_openings_are_bounded_and_reproducible(self):
        bounds = (12.0, 8.0, 100.0, 30.0)
        first = voronoi_openings(bounds)
        self.assertEqual(first, voronoi_openings(bounds))
        self.assertGreater(len(first), 1)
        for polygon in first:
            for x, y in polygon:
                self.assertGreaterEqual(x, bounds[0]-1e-8)
                self.assertLessEqual(x, bounds[2]+1e-8)
                self.assertGreaterEqual(y, bounds[1]-1e-8)
                self.assertLessEqual(y, bounds[3]+1e-8)

    def test_voronoi_ligament_is_at_least_configured_minimum(self):
        openings = voronoi_openings(
            (0, 0, 20, 10),
            sites=((5, 5), (15, 5)),
            inset_ratio=0.999,
        )
        left_max = max(x for x, _ in openings[0])
        right_min = min(x for x, _ in openings[1])
        self.assertGreaterEqual(
            right_min-left_max, s.VORONOI_LIGAMENT_MIN-1e-8
        )

    def test_longitudinal_profile_preserves_straps_and_flat_bridges(self):
        profile = longitudinal_profile(0, s.ASSEMBLED_LENGTH)
        shoulder = s.STRAP_PANEL_SLOT_X+s.STRAP_PANEL_SLOT_WIDTH/2
        self.assertGreaterEqual(s.LONGITUDINAL_SWOOP_START_X, shoulder)
        self.assertEqual(profile[0], ((0, s.PANEL_HEIGHT), None,
                                      (s.LONGITUDINAL_SWOOP_START_X, s.PANEL_HEIGHT)))
        self.assertEqual(sum(middle is not None for _, middle, _ in profile), 4)
        low = s.DIVIDER_PANEL_MAIN_TOP_Z-s.FLOOR_THICKNESS
        for fractions, start in (
                (s.SIDE_PANEL_SECTION_FRACTIONS, s.CORNER_COLUMN_LENGTH),
                (s.DIVIDER_PANEL_SECTION_FRACTIONS,
                 s.HALF_END_WALL+s.END_RECEIVER_LOCAL_THICKNESS)):
            bridge = panel_segments(start, s.ASSEMBLED_LENGTH-start,
                                    fractions=fractions)[1]
            self.assertEqual(longitudinal_profile(*bridge),
                             (((bridge[0], low), None, (bridge[1], low)),))

    def test_profile_clips_inside_arcs_without_changing_their_shape(self):
        split = s.LONGITUDINAL_SWOOP_START_X+5
        whole = longitudinal_profile(0, s.ASSEMBLED_LENGTH)
        left = longitudinal_profile(0, split)
        right = longitudinal_profile(split, s.ASSEMBLED_LENGTH)
        self.assertEqual(left[-1][2], right[0][0])
        self.assertAlmostEqual(left[-1][2][0], split)
        for index in (1, 2, 4, 5):
            start, mid, end = whole[index]
            mirror_start, mirror_mid, mirror_end = whole[6-index]
            self.assertAlmostEqual(start[0], s.ASSEMBLED_LENGTH-mirror_end[0])
            self.assertAlmostEqual(start[1], mirror_end[1])
            self.assertAlmostEqual(mid[0], s.ASSEMBLED_LENGTH-mirror_mid[0])
            self.assertAlmostEqual(mid[1], mirror_mid[1])
            self.assertAlmostEqual(end[1], mirror_start[1])
        with self.assertRaises(ValueError):
            longitudinal_profile(0, 100, length=100, high=42, low=10,
                                 shoulder=10, transition=20)

    def test_static_height_and_printer_bed_constraints(self):
        self.assertEqual(s.FLOOR_THICKNESS+s.PANEL_HEIGHT, 46)
        self.assertEqual(s.PANEL_HEIGHT, 42)
        self.assertAlmostEqual(
            s.PANEL_HEIGHT-s.ASSUMED_MAX_BOTTLE_DIAMETER, 0.725
        )
        self.assertFalse(fits_bed(s.HALF_LENGTH, s.LAYER_WIDTH))
        self.assertTrue(fits_bed(
            s.LAYER_WIDTH-2*s.CORNER_COLUMN_LENGTH, s.PANEL_HEIGHT
        ))
        summary = static_clearance_summary()
        self.assertAlmostEqual(summary["tote_width_interference"], 6.35)
        self.assertAlmostEqual(summary["tote_width_interference_with_side_pads"], 8.35)
        self.assertAlmostEqual(
            summary["square_bottle_divider_foundation_plan_overlap"], 0.89375)
        self.assertAlmostEqual(summary["tote_lid_clearance"], 6.9166, places=3)

    def test_longitudinal_joint_locations_are_staggered(self):
        side = panel_segments(
            s.CORNER_COLUMN_LENGTH,
            s.ASSEMBLED_LENGTH-s.CORNER_COLUMN_LENGTH,
            fractions=s.SIDE_PANEL_SECTION_FRACTIONS,
        )
        divider_start = s.HALF_END_WALL+s.END_RECEIVER_LOCAL_THICKNESS
        dividers = panel_segments(
            divider_start, s.ASSEMBLED_LENGTH-divider_start,
            fractions=s.DIVIDER_PANEL_SECTION_FRACTIONS,
        )
        for sections in (side, dividers):
            self.assertLess(sections[1][0], s.HALF_LENGTH)
            self.assertGreater(sections[1][1], s.HALF_LENGTH)
        self.assertGreater(abs(side[0][1]-dividers[0][1]), 10)


if __name__ == "__main__":
    unittest.main()
