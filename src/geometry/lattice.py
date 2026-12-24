import math
import adsk.core
from .. import config as S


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

    x0 = S.LAYER_WALL
    x1 = S.HALF_LENGTH - S.LAYER_WALL
    y0 = S.LAYER_WALL
    y1 = S.LAYER_WIDTH - S.LAYER_WALL

    pitch_perpendicular = S.FLOOR_CLEAR_OPENING + S.RIB_WIDTH
    line_delta = pitch_perpendicular*math.sqrt(2)
    normal = (1/math.sqrt(2), 1/math.sqrt(2))

    def add_family(sum_family):
        c_min = y0-x1 if not sum_family else y0+y0
        c_max = y1-x0 if not sum_family else y1+y1
        c_values = []
        c = c_min
        while c <= c_max:
            c_values.append(c)
            c += line_delta
        if not c_values or abs(c_values[0]-c_min)>1e-6:
            c_values.insert(0,c_min)

        rib_index = [0]
        for c in c_values:
            rib_index[0]+=1
            if m.tracker:
                m.tracker.item(
                    rib_index[0],
                    f"Generating diamond lattice — rib {rib_index[0]} of {len(c_values)*2}",
                    "Diamond lattice sketch generation",
                )
                if m.tracker.cancelled:
                    raise RuntimeError("SpiceTray run cancelled by user")
            candidates=[]
            if sum_family:
                intersections=((x0,c-x0),(x1,c-x1),(c-y0,y0),(c-y1,y1))
            else:
                intersections=((x0,x0-c),(x1,x1-c),(c+y0,y0),(c+y1,y1))
            for x,y in intersections:
                if x0-1e-6 <= x <= x1+1e-6 and y0-1e-6 <= y <= y1+1e-6:
                    candidates.append((x,y))
            unique=[]
            for point in candidates:
                if not any(abs(point[0]-q[0])<1e-6 and abs(point[1]-q[1])<1e-6 for q in unique):
                    unique.append(point)
            if len(unique)<2:
                continue
            p0,p1=unique[0],unique[1]
            dx=p1[0]-p0[0]; dy=p1[1]-p0[1]
            length=math.sqrt(dx*dx+dy*dy)
            nx=-dy/length*S.RIB_WIDTH/2
            ny=dx/length*S.RIB_WIDTH/2
            sk=m.root.sketches.add(m.root.xYConstructionPlane)
            points=[
                m.point(p0[0]+nx,p0[1]+ny),
                m.point(p1[0]+nx,p1[1]+ny),
                m.point(p1[0]-nx,p1[1]-ny),
                m.point(p0[0]-nx,p0[1]-ny),
            ]
            m.polygon(sk,points)
            m.extrude(sk,S.RIB_DEPTH,m.ops.JoinFeatureOperation)

    add_family(False)
    add_family(True)


def floor_open_area_metrics():
    x_span = S.HALF_LENGTH - 2*S.LAYER_WALL
    y_span = S.LAYER_WIDTH - 2*S.LAYER_WALL
    field_area = x_span*y_span
    pitch = S.FLOOR_CLEAR_OPENING + S.RIB_WIDTH
    line_delta = pitch*math.sqrt(2)
    sample = 1.0
    open_area = 0.0
    y = S.LAYER_WALL + sample/2
    while y < S.LAYER_WIDTH-S.LAYER_WALL:
        x = S.LAYER_WALL + sample/2
        while x < S.HALF_LENGTH-S.LAYER_WALL:
            diff_nearest = abs((x-y)/line_delta-round((x-y)/line_delta))*line_delta/math.sqrt(2)
            sum_nearest = abs((x+y)/line_delta-round((x+y)/line_delta))*line_delta/math.sqrt(2)
            if diff_nearest > S.RIB_WIDTH/2 and sum_nearest > S.RIB_WIDTH/2:
                open_area += sample*sample
            x += sample
        y += sample
    return {
        'field_area_mm2': field_area,
        'open_area_mm2': open_area,
        'open_percentage': 100*open_area/field_area if field_area else 0,
        'rib_pitch_perpendicular_mm': pitch,
        'rib_delta_mm': line_delta,
    }
