"""V12: fit-test half, recessed sidewall joints and sidewall webbing slot."""
import math
import adsk.core
from .. import config as S
from ..geometry import lattice


def transform(x=0,y=0,z=0,angle=0):
    t=adsk.core.Matrix3D.create()
    if angle:
        t.setToRotation(angle,adsk.core.Vector3D.create(0,0,1),adsk.core.Point3D.create(0,0,0))
    t.translation=adsk.core.Vector3D.create(x/10,y/10,z/10)
    return t


def new(parent,name,*args):
    o=parent.occurrences.addNewComponent(transform(*args)); o.component.name=name
    return o


def instance(parent,master,*args):
    return parent.occurrences.addExistingComponent(master,transform(*args))


def block(m,x,y,w,d,z,h,op=None,radius=0):
    return m.extrude(m.rect(x,y,w,d,z,radius),h,op if op is not None else m.ops.JoinFeatureOperation)


def rounded_opening(m,y,x,z,w,h,r,depth):
    s=m.wall_sketch('Y',y)
    def p(a,b):
        return s.modelToSketchSpace(adsk.core.Point3D.create(a/10,y/10,b/10))
    x0=x-w/2; x1=x+w/2; z0=z; z1=z+h
    lines=s.sketchCurves.sketchLines; arcs=s.sketchCurves.sketchArcs
    for a,b in [((x0+r,z0),(x1-r,z0)),((x1,z0+r),(x1,z1-r)),((x1-r,z1),(x0+r,z1)),((x0,z1-r),(x0,z0+r))]:
        lines.addByTwoPoints(p(*a),p(*b))
    k=r/math.sqrt(2)
    for a,b,c in [((x1-r,z0),(x1-r+k,z0+r-k),(x1,z0+r)),((x1,z1-r),(x1-r+k,z1-r+k),(x1-r,z1)),((x0+r,z1),(x0+r-k,z1-r+k),(x0,z1-r)),((x0,z0+r),(x0+r-k,z0+r-k),(x0+r,z0))]:
        arcs.addByThreePoints(p(*a),p(*b),p(*c))
    m.wall_cut(s,'Y',1,depth)


def bottle(m,length):
    sk=m.wall_sketch('X',0)
    p=sk.modelToSketchSpace(adsk.core.Point3D.create(0,0,0))
    sk.sketchCurves.sketchCircles.addByCenterRadius(p,S.MOCK_DIAMETER/20)
    n=adsk.core.Vector3D.create(0,0,1); n.transformBy(sk.transform)
    m.extrude(sk,length/n.x,m.ops.NewBodyFeatureOperation)


def swim_lane_centers():
    return tuple(
        S.LAYER_WALL
        + i*(S.SWIM_LANE_CLEAR_WIDTH+S.INTERIOR_DIVIDER_THICKNESS)
        + S.SWIM_LANE_CLEAR_WIDTH/2
        for i in range(S.SWIM_LANE_COUNT)
    )


def interior_divider_centers():
    return tuple(
        S.LAYER_WALL
        + i*S.SWIM_LANE_CLEAR_WIDTH
        + (i-1)*S.INTERIOR_DIVIDER_THICKNESS
        + S.INTERIOR_DIVIDER_THICKNESS/2
        for i in range(1,S.SWIM_LANE_COUNT)
    )


def joint(m,x,y,female):
    g=S.JOINT_CLEARANCE if female else 0
    pts=[(x-0.3-g,y-2-g),(x+S.JOINT_LENGTH+g,y-3.5-g),
         (x+S.JOINT_LENGTH+g,y+3.5+g),(x-0.3-g,y+2+g)]
    sk=m.root.sketches.add(m.root.xYConstructionPlane)
    m.polygon(sk,[m.point(*v) for v in pts])
    m.extrude(sk,S.FLOOR+S.DIVIDER_HEIGHT+(0.2 if female else 0),
              m.ops.CutFeatureOperation if female else m.ops.JoinFeatureOperation)


def rail(m,y,sign):
    # Side rail cross-section in YZ, swept along the half.
    t=S.LAYER_WALL; e=S.RAIL_EXTRA; f=S.FLOOR; H=f+S.DEPTH
    for pts in [[(0,f),(e,f),(e,f+S.RAIL_FLAT),(0,f+S.RAIL_FLAT+e)],
                [(0,H-S.RAIL_FLAT-e),(e,H-S.RAIL_FLAT),(e,H),(0,H)]]:
        sk=m.wall_sketch('X',0)
        m.wall_polygon(sk,'X',0,[(y+sign*u,z) for u,z in pts])
        n=adsk.core.Vector3D.create(0,0,1); n.transformBy(sk.transform)
        m.extrude(sk,S.HALF_LENGTH/n.x,m.ops.JoinFeatureOperation)


def seam_joint(m,y,male,height):
    L=S.HALF_LENGTH; g=S.JOINT_CLEARANCE if not male else 0
    if getattr(m,"tracker",None):
        m.tracker.stage("Dovetails","Generating temporary dovetail joint")
    # Male and female are paired by 180 degree rotation of the same half.
    if male:
        pts=[(L-.4,y-2),(L+5,y-3.5),(L+5,y+3.5),(L-.4,y+2)]
    else:
        pts=[(L+.4,y-2-g),(L-5-g,y-3.5-g),(L-5-g,y+3.5+g),(L+.4,y+2+g)]
    sk=m.root.sketches.add(m.root.xYConstructionPlane)
    m.polygon(sk,[m.point(*v) for v in pts])
    m.extrude(sk,height,m.ops.JoinFeatureOperation if male else m.ops.CutFeatureOperation)


def concave_fillet(m,y,radius,at_exterior=False):
    """Extrude 5 mm quarter-radius transitions along one half length."""
    if m.tracker:
        m.tracker.stage("Curved base fillets","Generating curved base fillet")
    s=m.wall_sketch('X',0)
    z0=S.RIB_DEPTH
    z1=z0+radius
    def p(v,z):
        xyz=(0,v,z)
        return s.modelToSketchSpace(adsk.core.Point3D.create(*(n/10 for n in xyz)))
    edges=(-1,1) if not at_exterior else (
        (1,) if y<S.LAYER_WIDTH/2 else (-1,)
    )
    for side in edges:
        side_y=y + (side*S.INTERIOR_DIVIDER_THICKNESS/2 if not at_exterior else 0)
        outer=side_y+side*radius
        cx=outer
        cy=z1
        a=p(side_y,z1)
        b=p(cx-radius/math.sqrt(2) if side>0 else cx+radius/math.sqrt(2),
             z0+radius-radius/math.sqrt(2))
        c=p(outer,z0)
        s.sketchCurves.sketchLines.addByTwoPoints(p(side_y,z0),a)
        s.sketchCurves.sketchArcs.addByThreePoints(a,b,c)
        s.sketchCurves.sketchLines.addByTwoPoints(c,p(side_y,z0))
    n=adsk.core.Vector3D.create(0,0,1); n.transformBy(s.transform)
    m.extrude(s,S.HALF_LENGTH/n.x,m.ops.JoinFeatureOperation)


def half(m,right=False):
    L=S.HALF_LENGTH; W=S.LAYER_WIDTH; t=S.LAYER_WALL; f=S.FLOOR; H=f+S.DEPTH; a=S.HALF_END_WALL
    m.ol,m.ow,m.h=L,W,H
    if m.tracker:
        m.tracker.stage("Exterior walls and perimeter rails","Generating exterior walls and perimeter rails")
        m.tracker.log.operation_start("Exterior walls and perimeter rails","Round exterior vertical corners")
    exterior=m.rounded_left_end_rect(0,0,L,W,0,S.CORNER_RADIUS)
    body=m.extrude(exterior,H,m.ops.NewBodyFeatureOperation).bodies.item(0)
    body.name='Spice Tray V13.3 half'
    block(m,a,t,L-a,W-2*t,H,-H,m.ops.CutFeatureOperation,0)
    rail(m,t,1); rail(m,W-t,-1)
    # Four continuous swim lanes; three structural longitudinal dividers.
    divider_centers=interior_divider_centers()
    for index,y in enumerate(divider_centers,start=1):
        if m.tracker:
            m.tracker.stage(
                "Longitudinal dividers",
                f"Generating longitudinal divider {index} of {len(divider_centers)}",
            )
            if m.tracker.cancelled:
                raise RuntimeError("SpiceTray run cancelled by user")
        block(
            m,
            a,
            y-S.INTERIOR_DIVIDER_THICKNESS/2,
            L-a,
            S.INTERIOR_DIVIDER_THICKNESS,
            S.RIB_DEPTH,
            S.INTERIOR_DIVIDER_HEIGHT,
        )
        concave_fillet(m,y,S.DIVIDER_BASE_FILLET_RADIUS)

    # Exterior-wall fillets face the adjacent lane.
    concave_fillet(m,t,S.DIVIDER_BASE_FILLET_RADIUS,True)
    concave_fillet(m,W-t,S.DIVIDER_BASE_FILLET_RADIUS,True)
    # Dovetails entirely inside the sidewall envelope; no inward bosses.
    seam_joint(m,t/2,True,H)
    seam_joint(m,W-t/2,False,H)
    # One strap slot per side, staggered by rotation in the assembly.
    # Cut through the full rail thickness, above the lattice field.
    rounded_opening(m,0,30,H-11,24,6,2.5,t+S.RAIL_EXTRA+0.3)
    if S.ENABLE_LATTICE:
        old=S.CORNER_MARGIN
        try:
            S.CORNER_MARGIN=16
            lattice.cut_wall(m,'Y',0,L,t+S.RAIL_EXTRA,1,False)
            lattice.cut_wall(m,'Y',W,L,t+S.RAIL_EXTRA,-1,False)
            lattice.cut_wall(m,'X',0,W,a,1,False)
        finally: S.CORNER_MARGIN=old
    lattice.create_floor(m)
    if m.tracker:
        m.tracker.stage("Final body assembly","Completing final body assembly")


def square_bottle(m,length):
    sk=m.wall_sketch('X',0); d=S.MOCK_DIAMETER/2
    m.wall_polygon(sk,'X',0,[(-d,-d),(d,-d),(d,d),(-d,d)])
    n=adsk.core.Vector3D.create(0,0,1); n.transformBy(sk.transform)
    m.extrude(sk,length/n.x,m.ops.NewBodyFeatureOperation)


def assembled(m):
    root=m.root; L=S.HALF_LENGTH; W=S.LAYER_WIDTH; f=S.FLOOR
    try:
        if S.SHOW_TOTE:
            t=S.TOTE_WALL; dx=(S.TOTE_LENGTH-2*L)/2; dy=(S.TOTE_WIDTH-W)/2
            o=new(root,'Tote',-dx-t,-dy-t,-t); m.root=o.component
            block(m,0,0,S.TOTE_LENGTH+2*t,S.TOTE_WIDTH+2*t,0,S.TOTE_HEIGHT+t,m.ops.NewBodyFeatureOperation)
            block(m,t,t,S.TOTE_LENGTH,S.TOTE_WIDTH,S.TOTE_HEIGHT+t,-S.TOTE_HEIGHT,m.ops.CutFeatureOperation)
            o.opacity=.12
        parent=new(root,'Single layer').component
        o=new(parent,'Printable half'); m.root=o.component; half(m)
        instance(parent,o.component,2*L,W,0,math.pi)
        if S.PART=='stacked':
            for z in (S.LAYER_PITCH,2*S.LAYER_PITCH):
                instance(parent,o.component,0,0,z,0)
                instance(parent,o.component,2*L,W,z,math.pi)
        if S.SHOW_BOTTLES:
            if getattr(m,"tracker",None):
                m.tracker.stage("Optional bottle visualization","Generating optional ghost bottle models")
            group=new(parent,'Mock bottles - toggle visibility here').component
            masters={}
            lane_mixes=((133.350,114.300),(117.475,107.950),(104.775,82.550),(82.550,53.975))
            for i,lengths in enumerate(lane_mixes):
                y=swim_lane_centers()[i]
                x=3.0
                for bl in lengths:
                    square=S.SQUARE_BOTTLES and i in (1,2)
                    args=(x,y,f+S.MOCK_DIAMETER/2)
                    key=(bl,square)
                    if key not in masters:
                        o=new(group,('Square' if square else 'Round')+' bottle %.2f mm'%bl,*args)
                        masters[key]=o.component; m.root=o.component
                        (square_bottle if square else bottle)(m,bl)
                    else: o=instance(group,masters[key],*args)
                    o.opacity=S.BOTTLE_OPACITY
                    x+=bl+5.0
    finally: m.root=root


def create(m):
    if S.PART in ('assembled','stacked'): assembled(m)
    elif S.PART in ('half','left','right'): half(m)
    else: raise ValueError('Use assembled, half or single')
