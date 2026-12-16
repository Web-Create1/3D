import sys; sys.path.insert(0,"/home/claude/scripts"); import os; os.chdir("/home/claude/work")
import trimesh, numpy as np
from shapely.geometry import Polygon, Point
exec(open('/home/claude/scripts/verify3.py').read().split("print('watertight'")[0])
# joystick hole slices new vs orig (rel centre X)
for y in (0.0,0.5,1.5,2.0,2.5,3.0,3.5):
    def j(m):
        out=[]
        for p in secpolys(m,y):
            b=p.bounds; cx=(b[0]+b[2])/2-40.3; cz=(b[1]+b[3])/2
            if abs(cx)<3.5 and 12<cz<18: out.append((round(p.area,1),round(b[0]-40.3,2),round(b[2]-40.3,2),round(b[1],2),round(b[3],2)))
        return out
    print('Y',y,'orig',j(OT),'new',j(T))
# pilot boss walls
from shapely.geometry import MultiPolygon
reg=solid(B,6.0)
geoms=list(reg.geoms) if isinstance(reg,MultiPolygon) else [reg]
big=[];filled=None
for g in geoms:
    big+=[Polygon(i) for i in g.interiors if Polygon(i).area>4]
    f=Polygon(g.exterior)
    for h in g.interiors:
        if Polygon(h).area>4: f=f.difference(Polygon(h))
    filled=f if filled is None else filled.union(f)
for sx in (1,-1):
    for sz in (1,-1):
        c=Point(sx*16.51,sz*34.29)
        print('pilot',round(sx*16.51,2),round(sz*34.29,2),'wall to nearest void/outside: %.2f mm'%(c.distance(filled.boundary)-0.85))
print('big voids near corners (area,bounds):',[ (round(g.area,1),np.round(g.bounds,1).tolist()) for g in big])
