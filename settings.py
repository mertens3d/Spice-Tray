# All dimensions in mm.
LENGTH = 116.8
WIDTH = 46.0
DEPTH = 46.0
END_WALL = 1.5
SIDE_WALL = 2.4
FLOOR = 2.0
CORNER_RADIUS = 2.0
CHAMFER = 0.7
MIN_SEAT_WIDTH = 0.8
KEY_BOTTOM_CLEARANCE = 0.2
CLEARANCE = 0.3
KEY_WIDTH = 6.0
KEY_DEPTH = 0.45
GRIP_WIDTH = 28.0
GRIP_DEPTH = 12.0
DIAMOND_SIZE = 14.0
DIAMOND_RADIUS = 1.5  # True circular corner fillet; 0 for sharp diamonds
RIB_WIDTH = 3.0
CORNER_MARGIN = 6.0
TOP_RAIL = 5.0
BOTTOM_RAIL = 5.0
ENABLE_STACKING = True
ENABLE_KEYS = True
ENABLE_HANDLES = True
ENABLE_LATTICE = True

# V7: assembled, first, middle, last, or single.
PART = 'assembled'
LAYER_WIDTH = 209.55
SECTION_LENGTHS = (113.0, 113.0, 121.0) # 347 mm total
LAYER_WALL = 2.4
DIVIDER_HEIGHT = 12.0
DIVIDER_THICKNESS = 1.5
BOTTLE_DIVIDER = 2.0
JOINT_LENGTH = 5.0
JOINT_BOSS = 10.0
JOINT_CLEARANCE = 0.25
SHOW_BOTTLES = True
MOCK_DIAMETER = 41.275
MOCK_LENGTHS = (107.95,107.95,114.3)

# V8: stacked shows the tote and all layers; assembled shows one layer.
SPINE_WIDTH = 26.0
GRIP_POST = 3.0
GRIP_BAR_THICKNESS = 8.0
TOTE_LENGTH = 349.25
TOTE_WIDTH = 215.9
TOTE_HEIGHT = 155.0  # assumed internal height
TOTE_WALL = 2.0      # visual assumption
LAYER_COUNT = 3
LAYER_GAP = 0.0

# V9: two identical printable halves, rotated 180 degrees.
HALF_LENGTH = sum(SECTION_LENGTHS)/2
HALF_END_WALL = 1.5
NARROW_DIVIDER = 1.0
CROSS_SPINE = 5.0
GRIP_OPEN_LENGTH = 36.0
GRIP_OPEN_HEIGHT = 25.0
GRIP_RADIUS = 6.0

# V10: preserve V8 bottle positions; one layer in tote.
SHOW_TOTE = True

# V11: symmetric transverse halves, reinforced chamfered rails.
LAYER_WALL = 4.0
HALF_END_WALL = 1.5
SPINE_WIDTH = 18.0
RAIL_EXTRA = 2.0
RAIL_FLAT = 3.0
TOP_RAIL = 6.0
BOTTOM_RAIL = 7.0
BOTTLE_OPACITY = 0.30
SQUARE_BOTTLES = True
ENABLE_HANDLES = False # use webbing slots instead
SHOW_TOTE = True

# V12 physical fit prototype. Use assembled to inspect both halves.
PART = 'half'
LAYER_WALL = 11.0
SPINE_WIDTH = 4.0
RAIL_EXTRA = 1.0
TOP_RAIL = 12.0
BOTTOM_RAIL = 7.0
ENABLE_STACKING = False
