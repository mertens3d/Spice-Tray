import unittest
from src import config as S
from src.geometry.modular import divider_organic_profile, endwall_height, panel_segments

class OrganicDividerTests(unittest.TestCase):
    def test_profiles_match_endwall_and_section_boundaries(self):
        origin = S.DIVIDER_PANEL_START
        end = S.ASSEMBLED_LENGTH-origin
        sections = panel_segments(origin,end,fractions=S.DIVIDER_PANEL_SECTION_FRACTIONS)
        for y in (56.4375,111.125,165.8125):
            profiles = [divider_organic_profile(a,b,y) for a,b in sections]
            self.assertAlmostEqual(profiles[0][0][0][1],endwall_height(y-S.CORNER_COLUMN_LENGTH))
            self.assertAlmostEqual(profiles[-1][-1][2][1],profiles[0][0][0][1])
            for a,b in zip(profiles,profiles[1:]):
                self.assertAlmostEqual(a[-1][2][1],b[0][0][1])
            self.assertAlmostEqual(max(p[1] for profile in profiles for segment in profile for p in segment if p),min(S.DIVIDER_CREST_TOP_Z-S.FLOOR_THICKNESS,endwall_height(y-S.CORNER_COLUMN_LENGTH)+S.DIVIDER_CREST_RISE))

    def test_side_profile_preserves_strap_and_bridge(self):
        from src.geometry.modular import side_organic_profile
        p=side_organic_profile(0,S.ASSEMBLED_LENGTH)
        from src.geometry.wall_profiles import height_at
        self.assertAlmostEqual(height_at(p, S.CORNER_COLUMN_LENGTH), S.CORNER_COLUMN_HEIGHT)
        self.assertAlmostEqual(height_at(p, S.SIDE_PEAK_START), S.PANEL_HEIGHT)
        self.assertAlmostEqual(height_at(p, S.SIDE_PEAK_END), S.PANEL_HEIGHT)
        self.assertAlmostEqual(height_at(p, S.SIDE_PEAK_END+S.SIDE_SWOOP_TRANSITION),
                               S.DIVIDER_PANEL_MAIN_TOP_Z-S.FLOOR_THICKNESS)
        self.assertAlmostEqual(height_at(p, S.HALF_LENGTH),
                               S.DIVIDER_PANEL_MAIN_TOP_Z-S.FLOOR_THICKNESS+S.SIDE_CENTER_RISE)
