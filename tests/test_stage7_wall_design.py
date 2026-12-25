"""Pure-Python checks for the Stage 7 geometry; Fusion kernel checks remain manual."""

import unittest

from src import config as S
from src.geometry.end_tenons import mortises, tenon_depth, tenon_intervals
from src.geometry.floor_voronoi import protected_fields
from src.geometry.modular import panel_segments, finger_tenons
from src.geometry.wall_profiles import (side_profile, end_profile, divider_profile,
                                        height_at)
from src.geometry.wall_voronoi import wall_cells, butterfly_keepouts


class Stage7WallTests(unittest.TestCase):
    def test_eight_stack_bearings_are_above_corners_and_middle(self):
        length = S.ASSEMBLED_LENGTH
        side = side_profile(0,length)
        width = S.LAYER_WIDTH-2*S.CORNER_COLUMN_LENGTH
        end = end_profile(width)
        for profile, span, lo, hi in ((side,length,S.SIDE_PEAK_START,S.SIDE_PEAK_END),
                                      (end,width,S.END_PEAK_START,S.END_PEAK_END)):
            self.assertAlmostEqual(height_at(profile,0),S.CORNER_COLUMN_HEIGHT)
            self.assertAlmostEqual(height_at(profile,span),S.CORNER_COLUMN_HEIGHT)
            for x in (lo,(lo+hi)/2,hi,span-lo,span-hi):
                self.assertAlmostEqual(height_at(profile,x)+S.FLOOR_THICKNESS,S.LAYER_PITCH)
            self.assertLess(height_at(profile,span/2),S.PANEL_HEIGHT)
        self.assertGreater(height_at(side,length/2),height_at(side,length/3))
        self.assertLess(S.PANEL_THICKNESS+S.STACK_SEAT_EXTRA,
                        min(field[1] for field in protected_fields()))
        self.assertAlmostEqual(S.TOTE_HEIGHT-3*S.LAYER_PITCH,6.5)

    def test_two_rounded_tenons_per_divider_end(self):
        end_width = S.LAYER_WIDTH-2*S.CORNER_COLUMN_LENGTH
        profile = end_profile(end_width)
        for world_y in (56.4375,111.125,165.8125):
            center = world_y-S.CORNER_COLUMN_LENGTH
            rectangles = mortises(center)
            self.assertEqual(len(rectangles),2)
            for (lo,hi),(x,y,w,h,radius) in zip(tenon_intervals(),rectangles):
                self.assertAlmostEqual(x+w/2,center)
                self.assertAlmostEqual(w-S.DIVIDER_PANEL_THICKNESS,2*S.DIVIDER_END_TENON_CLEARANCE)
                self.assertAlmostEqual(h-(hi-lo),2*S.DIVIDER_END_TENON_CLEARANCE)
                self.assertAlmostEqual(lo-y,S.DIVIDER_END_TENON_CLEARANCE)
                self.assertAlmostEqual(radius-S.DIVIDER_END_TENON_RADIUS,S.DIVIDER_END_TENON_CLEARANCE)
                self.assertGreater(height_at(profile,center)-(y+h),S.WALL_VORONOI_TOP_RAIL)
                self.assertGreater(y,S.END_FOUNDATION_RADIUS)
        self.assertAlmostEqual(tenon_depth()+S.DIVIDER_END_TENON_RECESS,S.END_PANEL_THICKNESS)
        self.assertEqual(S.DIVIDER_PANEL_START,S.END_PANEL_THICKNESS)

    def test_all_panel_fingers_fit_shared_segmentation(self):
        start = S.DIVIDER_PANEL_START
        sections = panel_segments(start,S.ASSEMBLED_LENGTH-start,
                                  fractions=S.DIVIDER_PANEL_SECTION_FRACTIONS)
        for a,b in sections:
            fingers = finger_tenons(b-a,seam=S.HALF_LENGTH-a)
            for lo,hi in fingers:
                self.assertFalse(a+lo-S.FINGER_SLOT_CLEARANCE < S.HALF_LENGTH
                                 < a+hi+S.FINGER_SLOT_CLEARANCE)

    def test_rounded_cells_are_repeatable_and_avoid_protected_area(self):
        length = S.ASSEMBLED_LENGTH
        a,b = panel_segments(S.CORNER_COLUMN_LENGTH,length-S.CORNER_COLUMN_LENGTH,
                             fractions=S.SIDE_PANEL_SECTION_FRACTIONS)[1]
        profile = side_profile(a,b)
        keepouts = butterfly_keepouts(b-a,True,True,S.SIDE_BUTTERFLY_OUTLINE,
                                     S.SIDE_BUTTERFLY_CLEARANCE,S.SIDE_BUTTERFLY_MIN_WEB,
                                     S.SIDE_BUTTERFLY_CENTER_HEIGHT,S.SIDE_PAD_TRANSITION)
        cells = wall_cells(a,b,profile,keepouts)
        self.assertGreater(len(cells),3)
        self.assertEqual(cells,wall_cells(a,b,profile,keepouts))
        for cell in cells:
            self.assertGreaterEqual(len(cell),3)
            for row in cell:
                for x,y in row:
                    self.assertGreaterEqual(y,S.PANEL_BOTTOM_RAIL_HEIGHT)
                    self.assertLessEqual(y,height_at(profile,a+x)-S.WALL_VORONOI_TOP_RAIL+1e-6)
                    for x0,y0,x1,y1 in keepouts:
                        self.assertFalse(x0+1e-7<x<x1-1e-7 and y0+1e-7<y<y1-1e-7)

    def test_every_wall_family_has_openings(self):
        length = S.ASSEMBLED_LENGTH
        for a,b in panel_segments(S.CORNER_COLUMN_LENGTH,length-S.CORNER_COLUMN_LENGTH,
                                  fractions=S.SIDE_PANEL_SECTION_FRACTIONS):
            self.assertTrue(wall_cells(a,b,side_profile(a,b)))
        width = S.LAYER_WIDTH-2*S.CORNER_COLUMN_LENGTH
        self.assertTrue(wall_cells(0,width,end_profile(width)))
        start = S.DIVIDER_PANEL_START
        for a,b in panel_segments(start,length-start,fractions=S.DIVIDER_PANEL_SECTION_FRACTIONS):
            for y in (56.4375,111.125,165.8125):
                self.assertTrue(wall_cells(a,b,divider_profile(a,b,y)))
