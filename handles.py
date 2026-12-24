import math
from . import settings as S

def create(m):
    left=(m.ol-S.GRIP_WIDTH)/2
    right=left+S.GRIP_WIDTH
    bottom=m.h-S.GRIP_DEPTH
    r=min(4.0,S.GRIP_DEPTH/2,S.GRIP_WIDTH/2)
    points=[(left,m.h+1)]
    for cx,start in [(left+r,math.pi),(right-r,1.5*math.pi)]:
        for i in range(9):
            a=start+i*math.pi/16
            points.append((cx+r*math.cos(a),bottom+r+r*math.sin(a)))
    points.append((right,m.h+1))
    for coordinate,direction in [(0,1),(m.ow,-1)]:
        s=m.wall_sketch('Y',coordinate)
        m.wall_polygon(s,'Y',coordinate,points)
        m.wall_cut(s,'Y',direction,S.SIDE_WALL+1)
