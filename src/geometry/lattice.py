import math
import adsk.core
from .. import config as S
from .floor_pattern import estimate_open_area, rib_polygons


def centers(span,height,has_grip):
    half=S.DIAMOND_SIZE/2
    step=(S.DIAMOND_SIZE+math.sqrt(2)*S.RIB_WIDTH)/2
    if half<=0 or S.RIB_WIDTH<=0:
        raise ValueError('Diamond and rib sizes must be positive')
    # Center on the usable rectangle, not on its lower-left corner.
    uc=span/2
    zc=(S.BOTTOM_RAIL+height-S.TOP_RAIL)/2
    nx=math.floor((span/2-S.CORNER_MARGIN-half)/step+1e-9)
    nz=math.floor(((height-S.TOP_RAIL-S.BOTTOM_RAIL)/2-half)/step+1e-9)
    patterns=[]
    for parity in (0,1):
        points=[]
        for j in range(-nz,nz+1):
            for i in range(-nx,nx+1):
                if (i+j)%2!=parity:
                    continue
                u,z=uc+i*step,zc+j*step
                if (has_grip and S.ENABLE_HANDLES and
                    abs(u-uc)<S.GRIP_WIDTH/2+3+half and
                    z+half>height-S.GRIP_DEPTH-3):
                    continue
                points.append((u,z))
        patterns.append(points)
    return max(patterns,key=len)


def rounded_diamond(m,s,axis,coordinate,u,z):
    half=S.DIAMOND_SIZE/2
    r=S.DIAMOND_RADIUS
    if not 0 <= r < half/math.sqrt(2):
        raise ValueError('DIAMOND_RADIUS must be nonnegative and smaller than DIAMOND_SIZE / (2*sqrt(2))')
    vertices=[(u-half,z),(u,z-half),(u+half,z),(u,z+half)]
    if r==0:
        m.wall_polygon(s,axis,coordinate,vertices)
        return
    def point(a):
        xyz=(a[0],coordinate,a[1]) if axis=='Y' else (coordinate,a[0],a[1])
        return s.modelToSketchSpace(adsk.core.Point3D.create(*(v/10 for v in xyz)))
    corners=[]
    for i,(x,y) in enumerate(vertices):
        prev=vertices[(i-1)%4]; nxt=vertices[(i+1)%4]
        d=half*math.sqrt(2)
        a=(x+r*(prev[0]-x)/d,y+r*(prev[1]-y)/d)
        b=(x+r*(nxt[0]-x)/d,y+r*(nxt[1]-y)/d)
        # Midpoint on the circular arc, along the outward bisector.
        k=(math.sqrt(2)-1)*r/half
        mid=(x+(u-x)*k,y+(z-y)*k)
        corners.append((point(a),point(mid),point(b)))
    lines=s.sketchCurves.sketchLines
    arcs=s.sketchCurves.sketchArcs
    for i,(a,mid,b) in enumerate(corners):
        arcs.addByThreePoints(a,mid,b)
        lines.addByTwoPoints(b,corners[(i+1)%4][0])


def cut_wall(m,axis,coordinate,span,thickness,direction,has_grip):
    s=m.wall_sketch(axis,coordinate)
    half=S.DIAMOND_SIZE/2
    for u,z in centers(span,m.h,has_grip):
        rounded_diamond(m,s,axis,coordinate,u,z)
    m.wall_cut(s,axis,direction,thickness+0.2)


def create(m):
    for args in [('Y',0,m.ol,S.SIDE_WALL,1,True),('Y',m.ow,m.ol,S.SIDE_WALL,-1,True),('X',0,m.ow,S.END_WALL,1,False),('X',m.ol,m.ow,S.END_WALL,-1,False)]:
        cut_wall(m,*args)


def cut_perimeter_lattice(m, axis, coordinate, span, direction):
    """Cut full 45-degree openings while protecting rails and corner posts."""
    diagonal = S.WALL_LATTICE_CLEAR_OPENING * math.sqrt(2)
    spacing = (S.WALL_LATTICE_CLEAR_OPENING + S.WALL_LATTICE_RIB_WIDTH) * math.sqrt(2)
    bottom = S.RIB_DEPTH
    top = m.h - S.TOP_RAIL
    if top - bottom < diagonal:
        raise ValueError("Wall lattice opening does not fit between perimeter rails")
    center_z = (bottom + top) / 2
    margin = S.CORNER_POST_LENGTH + diagonal / 2
    count = int((span - 2*margin) // spacing) + 1
    if count < 1:
        raise ValueError("Wall lattice has no room between protected corners")
    start = (span - (count - 1)*spacing) / 2
    sketch = m.wall_sketch(axis, coordinate)
    for index in range(count):
        u = start + index*spacing
        half = diagonal / 2
        m.wall_polygon(sketch, axis, coordinate,
                       [(u-half, center_z), (u, center_z-half),
                        (u+half, center_z), (u, center_z+half)])
    m.wall_cut(sketch, axis, direction, S.LAYER_WALL + 0.2)


def create_floor(m):
    """Create a 45-degree diamond lattice with no continuous floor skin."""
    if S.RIB_WIDTH <= 0 or S.RIB_DEPTH <= 0:
        raise ValueError('RIB_WIDTH and RIB_DEPTH must be positive')
    if not 15 <= S.FLOOR_CLEAR_OPENING <= 20:
        raise ValueError('FLOOR_CLEAR_OPENING must be between 15 and 20 mm')

    if m.tracker:
        m.tracker.stage(
            "Diamond lattice sketch generation",
            "Generating diamond lattice sketches",
        )

    x0 = S.LAYER_WALL - 0.05
    x1 = S.HALF_LENGTH
    y0 = S.LAYER_WALL - 0.05
    y1 = S.LAYER_WIDTH - S.LAYER_WALL + 0.05

    ribs = list(rib_polygons(x0, x1, y0, y1, S.RIB_WIDTH, S.FLOOR_CLEAR_OPENING,
                             (S.HALF_LENGTH/2, S.LAYER_WIDTH/2)))
    for index, (_, _, points) in enumerate(ribs, 1):
        if m.tracker:
            m.tracker.item(index, f"Generating diamond lattice - rib {index} of {len(ribs)}",
                           "Diamond lattice sketch generation")
            if m.tracker.cancelled:
                raise RuntimeError("SpiceTray run cancelled by user")
        sk = m.root.sketches.add(m.root.xYConstructionPlane)
        m.polygon(sk, [m.point(x, y) for x, y in points])
        m.extrude(sk, S.RIB_DEPTH, m.ops.JoinFeatureOperation)


def floor_open_area_metrics():
    centers = [S.LAYER_WALL + i*S.SWIM_LANE_CLEAR_WIDTH +
               (i-0.5)*S.INTERIOR_DIVIDER_THICKNESS
               for i in range(1, S.SWIM_LANE_COUNT)]
    return estimate_open_area(
        S.HALF_LENGTH, S.LAYER_WIDTH, S.CORNER_RADIUS, S.LAYER_WALL,
        S.SEAM_BEAM_WIDTH, centers,
        S.INTERIOR_DIVIDER_THICKNESS+2*S.DIVIDER_BASE_FILLET_RADIUS,
        S.DIVIDER_BASE_FILLET_RADIUS+0.05,
        S.RIB_WIDTH, S.FLOOR_CLEAR_OPENING,
    )
