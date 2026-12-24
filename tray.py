from . import settings as S

def create(m):
    base=m.rect(0,0,m.ol,m.ow,0,S.CORNER_RADIUS)
    body=m.extrude(base,m.h,m.ops.NewBodyFeatureOperation).bodies.item(0)
    body.name='Spice Tray V3'
    cavity=m.rect(S.END_WALL,S.SIDE_WALL,S.LENGTH,S.WIDTH,m.h,m.ir)
    m.extrude(cavity,-S.DEPTH,m.ops.CutFeatureOperation)
