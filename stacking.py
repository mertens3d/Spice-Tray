from . import settings as S


def create(m):
    # Full-height 45-degree male taper, flat bottom, no hollow underside.
    x, y = S.END_WALL, S.SIDE_WALL
    l, w = S.LENGTH, S.WIDTH
    c = min(S.CHAMFER, x-S.MIN_SEAT_WIDTH, y-S.MIN_SEAT_WIDTH)
    g = S.CLEARANCE
    if c <= 0 or g < 0:
        raise ValueError('Invalid stacking chamfer or clearance')
    # Female taper stops at the normal cavity; horizontal top rail
    # supports the upper tray. Male taper has clearance throughout.
    m.loft([(x,y,l,w,m.h-c,m.ir),
            (x-c,y-c,l+2*c,w+2*c,m.h,m.ir+c)],
           m.ops.CutFeatureOperation)
    mx,my=x+g,y+g
    mw,mh=l-2*g,w-2*g
    mr=max(0.1,m.ir-g)
    m.loft([(mx,my,mw,mh,-c,mr),
            (mx-c,my-c,mw+2*c,mh+2*c,0,mr+c)],
           m.ops.JoinFeatureOperation)
    if not S.ENABLE_KEYS:
        return
    # Local vertical faces replace part of the taper, not downward pins.
    # Keep the key inside the upper taper outline for printable geometry.
    kd=min(S.KEY_DEPTH,c)
    if kd<=0:
        return
    k=S.KEY_WIDTH
    overlap=1.0
    def key(a,b,u,v):
        m.extrude(m.rect(a,b,u,v,-c),c,m.ops.JoinFeatureOperation)
        # Clearance pocket extends below the key so the top rail seats first.
        m.extrude(m.rect(a-g,b-g,u+2*g,v+2*g,m.h),
                  -(c+S.KEY_BOTTOM_CLEARANCE),m.ops.CutFeatureOperation)
    for f in (0.25,0.75):
        a=m.ol*f-k/2
        key(a,my-kd,k,kd+overlap)
        key(a,m.ow-my-overlap,k,kd+overlap)
    b=m.ow/2-k/2
    key(mx-kd,b,kd+overlap,k)
    key(m.ol-mx-overlap,b,kd+overlap,k)
