import math
import time
import adsk.core
from .. import config as S
from .floor_pattern import opening_centers, rounded_diamond_corners
from .wall_pattern import side_circles, end_circles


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
    """Cut deterministic circles in the protected side or end field."""
    sketch = m.wall_sketch(axis, coordinate)
    for u,z,radius in (side_circles() if axis == 'Y' else end_circles()):
        xyz = (u,coordinate,z) if axis == 'Y' else (coordinate,u,z)
        point = sketch.modelToSketchSpace(adsk.core.Point3D.create(*(n/10 for n in xyz)))
        sketch.sketchCurves.sketchCircles.addByCenterRadius(point,radius/10)
    m.wall_cut(sketch, axis, direction, S.LAYER_WALL + 0.2)


def create_floor(m):
    """Cut rounded diamonds from a separate slab, then join protected structure."""
    if S.RIB_WIDTH <= 0 or S.RIB_DEPTH <= 0:
        raise ValueError('RIB_WIDTH and RIB_DEPTH must be positive')
    if not 15 <= S.FLOOR_CLEAR_OPENING <= 20:
        raise ValueError('FLOOR_CLEAR_OPENING must be between 15 and 20 mm')

    protected = m.root.bRepBodies.item(0)
    slab_sketch = m.rounded_left_end_rect(0,0,S.HALF_LENGTH,S.LAYER_WIDTH,0,S.CORNER_RADIUS)
    slab = m.extrude(slab_sketch,S.RIB_DEPTH,m.ops.NewBodyFeatureOperation).bodies.item(0)
    centers = list(opening_centers(S.HALF_LENGTH,S.LAYER_WIDTH,S.RIB_WIDTH,S.FLOOR_CLEAR_OPENING))
    if m.tracker:
        m.tracker.stage("Diamond lattice sketch generation","Generating rounded floor openings",
                        maximum=len(centers))
        if m.tracker.cancelled:
            raise RuntimeError("SpiceTray run cancelled by user")
    sketch = m.root.sketches.add(m.root.xYConstructionPlane)
    sketch.isComputeDeferred = True
    for index, (x,y) in enumerate(centers,1):
        if m.tracker:
            m.tracker.item(index, f"Generating rounded floor opening {index} of {len(centers)}",
                           "Diamond lattice sketch generation")
            if m.tracker.cancelled:
                raise RuntimeError("SpiceTray run cancelled by user")
        corners = rounded_diamond_corners(x,y,S.FLOOR_CLEAR_OPENING,S.FLOOR_OPENING_CORNER_RADIUS)
        for i,(a,mid,b) in enumerate(corners):
            sketch.sketchCurves.sketchArcs.addByThreePoints(m.point(*a),m.point(*mid),m.point(*b))
            sketch.sketchCurves.sketchLines.addByTwoPoints(m.point(*b),m.point(*corners[(i+1)%4][0]))
    if m.tracker:
        m.tracker.log.operation_start("Diamond lattice sketch generation","Compute rounded opening sketch and profiles")
        adsk.doEvents()
    started = time.monotonic()
    sketch.isComputeDeferred = False
    profile_count = sketch.profiles.count
    if m.tracker:
        m.tracker.log.operation_complete("Diamond lattice sketch generation","Compute rounded opening sketch and profiles",
                                         time.monotonic()-started)
        if m.tracker.cancelled:
            raise RuntimeError("SpiceTray run cancelled by user")
    if profile_count != len(centers):
        raise RuntimeError(f"Expected {len(centers)} floor opening profiles, found {profile_count}")
    cut = m.extrude(sketch,S.RIB_DEPTH,m.ops.CutFeatureOperation,[slab])
    tools = adsk.core.ObjectCollection.create()
    for body in cut.bodies:
        tools.add(body)
    if tools.count == 0:
        raise RuntimeError("Floor cut did not return any slab bodies")
    if m.tracker:
        m.tracker.stage("Final body assembly","Joining perforated floor to protected structure")
        m.tracker.log.operation_start("Boolean operations","Join perforated floor to structure")
        adsk.doEvents()
    started = time.monotonic()
    combines = m.root.features.combineFeatures
    combine_input = combines.createInput(protected,tools)
    combine_input.operation = m.ops.JoinFeatureOperation
    combine_input.isKeepToolBodies = False
    if not combines.add(combine_input):
        raise RuntimeError("Could not join the perforated floor to the structure")
    if m.tracker:
        m.tracker.log.operation_complete("Boolean operations","Join perforated floor to structure",
                                         time.monotonic()-started)
        adsk.doEvents()
