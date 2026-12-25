"""V12: fit-test half, recessed sidewall joints and sidewall webbing slot."""
import math
import time
import adsk.core
from .. import config as S
from ..geometry import lattice
from ..geometry.dividers import transition_arc_points
from ..geometry.wall_pattern import divider_circles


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


def rounded_wall_profile(m,y,x,z,w,h,r):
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
    return s


def rounded_opening(m,y,x,z,w,h,r,depth,direction=1):
    m.wall_cut(rounded_wall_profile(m,y,x,z,w,h,r),'Y',direction,depth)


def strap_reinforcement(m,y,direction):
    sketch = rounded_wall_profile(
        m,y,S.STRAP_SLOT_CENTER_X,S.STRAP_REINFORCEMENT_BOTTOM,
        S.STRAP_REINFORCEMENT_WIDTH,S.DEPTH-S.STRAP_REINFORCEMENT_BOTTOM,
        S.STRAP_REINFORCEMENT_RADIUS)
    normal = adsk.core.Vector3D.create(0,0,1)
    normal.transformBy(sketch.transform)
    m.extrude(sketch,direction*(S.RAIL_EXTRA+0.05)/normal.y,m.ops.JoinFeatureOperation)


def blend_strap_reinforcements(m):
    """Round the reentrant boundary between each local patch and the side wall."""
    left = S.STRAP_SLOT_CENTER_X-S.STRAP_REINFORCEMENT_WIDTH/2
    right = S.STRAP_SLOT_CENTER_X+S.STRAP_REINFORCEMENT_WIDTH/2
    bottom = S.STRAP_REINFORCEMENT_BOTTOM
    radius = S.STRAP_REINFORCEMENT_RADIUS
    rail_bottom = S.DEPTH-S.TOP_RAIL
    tolerance = 0.001
    edges = adsk.core.ObjectCollection.create()
    for edge in m.root.bRepBodies.item(0).edges:
        box = edge.boundingBox
        if not any(abs(box.minPoint.y*10-y)<tolerance and abs(box.maxPoint.y*10-y)<tolerance
                   for y in (S.LAYER_WALL,S.LAYER_WIDTH-S.LAYER_WALL)):
            continue
        point = edge.pointOnEdge
        x,z = point.x*10,point.z*10
        if not (left-tolerance <= x <= right+tolerance and
                bottom-tolerance <= z <= rail_bottom+tolerance):
            continue
        straight = (abs(z-bottom)<tolerance or abs(x-left)<tolerance or abs(x-right)<tolerance)
        curved = z <= bottom+radius+tolerance and any(
            abs(math.hypot(x-cx,z-(bottom+radius))-radius)<tolerance
            for cx in (left+radius,right-radius))
        if straight or curved:
            edges.add(edge)
    if edges.count < 6:
        raise RuntimeError(f"Expected strap patch blend edges on both walls; found {edges.count}")
    if m.tracker:
        m.tracker.stage("Curved base fillets","Blending strap reinforcement")
        m.tracker.log.operation_start("Curved base fillets","Blend strap reinforcement into walls")
        adsk.doEvents()
    started = time.monotonic()
    features = m.root.features.filletFeatures
    feature_input = features.createInput()
    feature_input.edgeSetInputs.addConstantRadiusEdgeSet(
        edges,m.val(S.STRAP_REINFORCEMENT_BLEND_RADIUS),True)
    if not features.add(feature_input):
        raise RuntimeError("Fusion could not blend the strap reinforcements")
    if m.tracker:
        m.tracker.log.operation_complete("Curved base fillets","Blend strap reinforcement into walls",
                                         time.monotonic()-started)
        adsk.doEvents()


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


def fit_stage(m, stage):
    """Recenter after major features without changing the camera orientation."""
    if m.tracker:
        m.tracker.stage(stage, stage)
        if m.tracker.cancelled:
            raise RuntimeError("SpiceTray run cancelled by user")
    viewport = m.app.activeViewport
    viewport.fit()
    viewport.refresh()
    adsk.doEvents()


def raised_divider_end(m, center_y, height):
    """Join an S-shaped pair of tangent arcs to the end wall and divider."""
    bottom = S.RIB_DEPTH + S.INTERIOR_DIVIDER_HEIGHT
    x0 = S.HALF_END_WALL
    x1 = x0 + S.RAISED_END_FLAT_LENGTH
    span = S.RAISED_END_TRANSITION_LENGTH
    start, middle1, join, middle2, end = transition_arc_points(x1, height, bottom, span)
    y = center_y - S.INTERIOR_DIVIDER_THICKNESS/2
    sk = m.wall_sketch('Y', y)

    def p(x, z):
        return sk.modelToSketchSpace(adsk.core.Point3D.create(x/10, y/10, z/10))

    lines = sk.sketchCurves.sketchLines
    arcs = sk.sketchCurves.sketchArcs
    lines.addByTwoPoints(p(x0-0.05, bottom), p(x0-0.05, height))
    lines.addByTwoPoints(p(x0-0.05, height), p(x1, height))
    arcs.addByThreePoints(p(*start), p(*middle1), p(*join))
    arcs.addByThreePoints(p(*join), p(*middle2), p(*end))
    lines.addByTwoPoints(p(x1+span, bottom), p(x0-0.05, bottom))
    normal = adsk.core.Vector3D.create(0, 0, 1)
    normal.transformBy(sk.transform)
    m.extrude(sk, S.INTERIOR_DIVIDER_THICKNESS/normal.y, m.ops.JoinFeatureOperation)


def concave_fillet(m,y,radius,at_exterior=False):
    """Extrude 5 mm quarter-radius transitions along one half length."""
    if m.tracker:
        m.tracker.stage("Curved base fillets","Generating curved base fillet")
    start_x = S.CORNER_RADIUS if at_exterior else S.HALF_END_WALL
    s=m.wall_sketch('X',start_x)
    z0=S.RIB_DEPTH
    z1=z0+radius
    def p(v,z):
        xyz=(start_x,v,z)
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
        s.sketchCurves.sketchLines.addByTwoPoints(p(side_y,z0-0.05),a)
        s.sketchCurves.sketchArcs.addByThreePoints(a,b,c)
        s.sketchCurves.sketchLines.addByTwoPoints(c,p(outer,z0-0.05))
        s.sketchCurves.sketchLines.addByTwoPoints(p(outer,z0-0.05),p(side_y,z0-0.05))
    n=adsk.core.Vector3D.create(0,0,1); n.transformBy(s.transform)
    m.extrude(s,(S.HALF_LENGTH-start_x)/n.x,m.ops.JoinFeatureOperation)


def perimeter_base(m):
    """Make the U base and fillet its inner wall, including the rounded corners."""
    length, width, wall = S.HALF_LENGTH, S.LAYER_WIDTH, S.LAYER_WALL
    inset = wall + S.PERIMETER_BASE_EXTENSION
    outer = m.rounded_left_end_rect(0,0,length,width,0,S.CORNER_RADIUS)
    m.extrude(outer,S.RIB_DEPTH,m.ops.JoinFeatureOperation)
    inner = m.rounded_left_end_rect(inset,inset,length-inset+0.1,
                                    width-2*inset,S.RIB_DEPTH,S.CORNER_RADIUS-inset)
    m.extrude(inner,-S.RIB_DEPTH,m.ops.CutFeatureOperation)
    edges = adsk.core.ObjectCollection.create()
    corner = S.CORNER_RADIUS
    tolerance = 0.001
    for edge in m.root.bRepBodies.item(0).edges:
        box = edge.boundingBox
        if abs(box.minPoint.z*10-S.RIB_DEPTH)>tolerance or abs(box.maxPoint.z*10-S.RIB_DEPTH)>tolerance:
            continue
        point = edge.pointOnEdge
        x, y = point.x*10, point.y*10
        straight = ((abs(x-inset)<tolerance and corner-tolerance <= y <= width-corner+tolerance) or
                    (x >= corner-tolerance and
                     (abs(y-inset)<tolerance or abs(y-(width-inset))<tolerance)))
        curved = any(abs(math.hypot(x-corner,y-cy)-(corner-inset))<tolerance
                     and x <= corner+tolerance
                     for cy in (corner,width-corner))
        if straight or curved:
            edges.add(edge)
    if edges.count < 5:
        raise RuntimeError(f"Expected continuous perimeter base edges; found {edges.count}")
    if m.tracker:
        m.tracker.stage("Curved base fillets","Filleting continuous perimeter base")
        m.tracker.log.operation_start("Curved base fillets","Fillet perimeter including both corners")
        adsk.doEvents()
    started = time.monotonic()
    features = m.root.features.filletFeatures
    feature_input = features.createInput()
    feature_input.edgeSetInputs.addConstantRadiusEdgeSet(
        edges, m.val(S.DIVIDER_BASE_FILLET_RADIUS), True)
    if not features.add(feature_input):
        raise RuntimeError("Fusion could not create the continuous R5 perimeter fillet")
    if m.tracker:
        m.tracker.log.operation_complete("Curved base fillets","Fillet perimeter including both corners",
                                         time.monotonic()-started)
        adsk.doEvents()


def cut_divider_openings(m, center_y):
    y = center_y-S.INTERIOR_DIVIDER_THICKNESS/2
    sketch = m.wall_sketch('Y',y)
    for x,z,radius in divider_circles():
        point = sketch.modelToSketchSpace(adsk.core.Point3D.create(x/10,y/10,z/10))
        sketch.sketchCurves.sketchCircles.addByCenterRadius(point,radius/10)
    m.wall_cut(sketch,'Y',1,S.INTERIOR_DIVIDER_THICKNESS)


def half(m,right=False):
    L=S.HALF_LENGTH; W=S.LAYER_WIDTH; t=S.LAYER_WALL; f=S.FLOOR; H=f+S.DEPTH; a=S.HALF_END_WALL
    m.ol,m.ow,m.h=L,W,H
    if m.tracker:
        m.tracker.stage("Exterior walls and perimeter rails","Generating exterior walls and perimeter rails")
        m.tracker.log.operation_start("Exterior walls and perimeter rails","Round exterior vertical corners")
    exterior=m.rounded_left_end_rect(0,0,L,W,0,S.CORNER_RADIUS)
    body=m.extrude(exterior,H,m.ops.NewBodyFeatureOperation).bodies.item(0)
    body.name='Spice Tray V13.6 half'
    cavity=m.rounded_left_end_rect(a,t,L-a,W-2*t,H,S.CORNER_RADIUS-t)
    m.extrude(cavity,-H,m.ops.CutFeatureOperation)
    perimeter_base(m)
    fit_stage(m,"Exterior walls")
    # Openings are cut before the protected beams and rails are joined.
    if S.ENABLE_LATTICE:
        lattice.cut_perimeter_lattice(m,'Y',0,L,1)
        lattice.cut_perimeter_lattice(m,'Y',W,L,-1)
        lattice.cut_perimeter_lattice(m,'X',0,W,1)
    fit_stage(m,"Perimeter wall lattice")
    # Form a continuous rounded top rail by reopening its inner profile.
    z_top=H-S.TOP_RAIL
    top_outer=m.rounded_left_end_rect(0,0,L,W,z_top,S.CORNER_RADIUS)
    m.extrude(top_outer,S.TOP_RAIL,m.ops.JoinFeatureOperation)
    rail_wall=t+S.RAIL_EXTRA
    top_inner=m.rounded_left_end_rect(rail_wall,rail_wall,L-rail_wall,
                                      W-2*rail_wall,H,S.CORNER_RADIUS-rail_wall)
    m.extrude(top_inner,-S.TOP_RAIL,m.ops.CutFeatureOperation)
    strap_reinforcement(m,t-0.05,1)
    strap_reinforcement(m,W-t+0.05,-1)
    blend_strap_reinforcements(m)
    # Continuous full-width, flush-ended seam beam; no mechanical attachment.
    block(m,L-S.SEAM_BEAM_WIDTH,0,S.SEAM_BEAM_WIDTH,W,0,S.RIB_DEPTH)
    fit_stage(m,"Perimeter rails and seam beam")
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
        base_width=S.INTERIOR_DIVIDER_THICKNESS+2*S.DIVIDER_BASE_FILLET_RADIUS
        block(m,a-0.05,y-base_width/2,L-a+0.05,base_width,S.RIB_DEPTH,
              -S.RIB_DEPTH)
        block(
            m,
            a-0.05,
            y-S.INTERIOR_DIVIDER_THICKNESS/2,
            L-a+0.05,
            S.INTERIOR_DIVIDER_THICKNESS,
            S.RIB_DEPTH-0.05,
            S.INTERIOR_DIVIDER_HEIGHT+0.05,
        )
        concave_fillet(m,y,S.DIVIDER_BASE_FILLET_RADIUS)
        raised_divider_end(m,y,H)
        cut_divider_openings(m,y)

    fit_stage(m,"Longitudinal divider beams and fillets")
    for y,direction in ((0,1),(W,-1)):
        rounded_opening(m,y,S.STRAP_SLOT_CENTER_X,H-11,S.STRAP_SLOT_WIDTH,
                        S.STRAP_SLOT_HEIGHT,S.STRAP_SLOT_RADIUS,t+S.RAIL_EXTRA+0.3,direction)
    lattice.create_floor(m)
    fit_stage(m,"Floor lattice and strap slot")
    bodies = m.root.bRepBodies
    if bodies.count != 1 or not bodies.item(0).isSolid:
        raise RuntimeError(
            f"Printable half must be one solid body; found {bodies.count} bodies. "
            "Inspect disconnected features in Fusion."
        )
    if m.tracker:
        m.tracker.log.operation_complete("Final body assembly", "Verified one solid body", 0.0)
        m.tracker.stage("Final body assembly","Completing final body assembly")


def square_bottle(m,length):
    sk=m.wall_sketch('X',0); d=S.MOCK_DIAMETER/2
    m.wall_polygon(sk,'X',0,[(-d,-d),(d,-d),(d,d),(-d,d)])
    n=adsk.core.Vector3D.create(0,0,1); n.transformBy(sk.transform)
    m.extrude(sk,length/n.x,m.ops.NewBodyFeatureOperation)


def octagonal_bottle(m,length):
    sk=m.wall_sketch('X',0)
    radius=S.MOCK_DIAMETER/2
    points=[(radius*math.cos(math.pi/8+i*math.pi/4),
             radius*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)]
    m.wall_polygon(sk,'X',0,points)
    normal=adsk.core.Vector3D.create(0,0,1)
    normal.transformBy(sk.transform)
    m.extrude(sk,length/normal.x,m.ops.NewBodyFeatureOperation)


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
                x=S.HALF_END_WALL+S.RAIL_EXTRA+1.0
                for bl in lengths:
                    shape=('square' if S.SQUARE_BOTTLES and i == 1 else
                           'octagonal' if S.SQUARE_BOTTLES and i == 2 else 'round')
                    args=(x,y,S.RIB_DEPTH+S.MOCK_DIAMETER/2)
                    key=(bl,shape)
                    if key not in masters:
                        o=new(group,shape.title()+' bottle %.2f mm'%bl,*args)
                        masters[key]=o.component; m.root=o.component
                        {'square': square_bottle, 'octagonal': octagonal_bottle,
                         'round': bottle}[shape](m,bl)
                    else: o=instance(group,masters[key],*args)
                    o.opacity=S.BOTTLE_OPACITY
                    x+=bl+5.0
    finally: m.root=root


def create(m):
    if getattr(S, "DESIGN_VERSION", "") == "V14.0":
        from .modular import create as create_modular
        return create_modular(m)
    if S.PART in ('assembled','stacked'): assembled(m)
    elif S.PART in ('half','left','right'): half(m)
    else: raise ValueError('Use assembled, half or single')
