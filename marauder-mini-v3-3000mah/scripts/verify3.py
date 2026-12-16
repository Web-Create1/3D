import sys; sys.path.insert(0,"/home/claude/scripts"); import os; os.chdir("/home/claude/work")
from mf import *
import trimesh, numpy as np
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
T=trimesh.load('out4/MarauderMiniv3-Top-3000mAh-v2.stl'); B=trimesh.load('out4/MarauderMiniv3-Bottom-3000mAh-v2.stl')
OT=trimesh.load('orig/MarauderMiniv3-Top.stl'); OB=trimesh.load('orig/MarauderMiniv3-Bottom.stl')
def secpolys(m,y,dx=0):
    s=m.section(plane_origin=[0,y,0],plane_normal=[0,1,0])
    out=[]
    if s is None: return out
    for p in s.discrete:
        if len(p)>3: out.append(Polygon(p[:,[0,2]]))
    return out
def solid(m,y,dx=0):
    # region of material at slice y (even-odd union of rings)
    ps=sorted(secpolys(m,y),key=lambda p:-p.area); reg=None
    for p in ps:
        reg=p if reg is None else (reg.difference(p) if reg.contains(p.representative_point()) else reg.union(p))
    return reg
def holes_small(m,y,cx=0,amax=12,amin=1):
    r=[]
    for p in secpolys(m,y):
        if amin<p.area<amax: b=p.bounds; r.append((round((b[0]+b[2])/2-cx,2),round((b[1]+b[3])/2,2),round(p.area,2)))
    return sorted(r)
print('watertight',T.is_watertight,B.is_watertight,'bodies',len(T.split(only_watertight=False)),len(B.split(only_watertight=False)))
print('size T',np.round(T.extents,2),'B',np.round(B.extents,2))
# 1 lid screw holes at Y=3.0 (head recess) and Y=0.5 (through hole)
for y in (0.5,3.0):
    h=[x for x in holes_small(T,y,cx=40.3,amax=12) if abs(abs(x[0])-16.61)<9 and abs(x[1])>30]
    print('lid holes at Y=%.1f:'%y,len(h),h)
# 2 body pilots at Y=6
h=holes_small(B,6.0,amax=4)
print('body pilots @Y6:',len(h),h)
for y in (1.4,1.6,12.0,12.5):
    print(' pilot count Y=%.1f:'%y,len(holes_small(B,y,amax=4)))
# pilot blind: material below pilot bottom
reg=solid(B,1.0)
print('solid at pilot centres Y=1.0 (blind bottom):',[reg.contains(Point(sx*16.51,sz*34.29)) for sx in (1,-1) for sz in (1,-1)])
reg=solid(B,-2.0)
print('solid under pilots Y=-2.0:',[reg.contains(Point(sx*16.51,sz*34.29)) for sx in (1,-1) for sz in (1,-1)])
# wall around each pilot at Y=6: min distance pilot centre to void
reg=solid(B,6.0)
for sx in (1,-1):
    for sz in (1,-1):
        c=Point(sx*16.51,sz*34.29); 
        print(' pilot (%+.1f,%+.1f) boss wall:'%(sx*16.51,sz*34.29), round(c.distance(reg.exterior)- 0.0,2) if reg.contains(c) else 'void(pilot)', end=' ')
        # distance from pilot edge to nearest material boundary excluding the pilot ring itself
        ring=Point(sx*16.51,sz*34.29).buffer(0.85)
        outer=reg.union(ring)  # fill pilot
        print('min wall',round(Point(sx*16.51,sz*34.29).distance(outer.boundary)-0.85,2) if outer.contains(Point(sx*16.51,sz*34.29)) else '-')
# 3 assembly interference
BM=to_mf(B); TM=to_mf(T).translate([-40.3,12.55,0])
print('assembly interference mm3:',round((BM^TM).volume(),3))
# 4 lid vs original: central region outside SD zone
def diff(orig,new,xr,zr,yr):
    O=to_mf(orig); N=to_mf(new)
    b=box(xr[0],xr[1],yr[0],yr[1],zr[0],zr[1])
    return round(((O^b)-(N^b)).volume(),2), round(((N^b)-(O^b)).volume(),2)
TN=T.copy(); TN.apply_translation([-40.3,0,0])
OT2=OT.copy(); OT2.apply_translation([-40.3,0,0])
print('lid joystick zone (X-5..5,Z9..21,Y-2..4) removed/added mm3 vs original:',diff(OT2,TN,(-5,5),(9,21),(-2,4)))
print('lid screen zone (X-16..16,Z-33..5) removed/added:',diff(OT2,TN,(-16,16),(-33,5),(-2,4)))
print('lid thickness at joystick plate Y range', np.round(TN.bounds[:,1],2))
# SD zone pocket
sdz=diff(OT2,TN,(-16.5,0),(5,14.5),(-2,4)); print('SD zone removed/added:',sdz)
# skin thickness above relief
for y in (2.3,2.5):
    r=solid(TN,y); print(' SD point solid at Y=%.1f:'%y, r.contains(Point(-8.0,9.5)))
r0=solid(TN,0.5); print(' SD relief open at Y=0.5:',not r0.contains(Point(-8.0,9.5)))
# 5 PCB clamp model: 37.8 x 73 x 1.55 at Y 11..12.55
pcb=sbox(-18.9,-36.5,18.9,36.5)
bt=solid(B,10.95); print('post top contact area under PCB (Y=10.95): %.1f mm2'%bt.intersection(pcb).area)
lt=solid(TN,0.05); print('lid underside contact on PCB (Y local 0.05): %.1f mm2'%lt.intersection(pcb).area)
for sx in (1,-1):
    for sz in (1,-1):
        c=Point(sx*16.61,sz*34.39).buffer(3.0)
        print(' lid solid within 3mm of screw (%+.1f,%+.1f): %.0f%%'%(sx*16.61,sz*34.39,100*lt.intersection(c).area/c.area), end=';')
print()
# 6 battery fit
BAT=box(-25.5,25.5,-3.5+0.0,6.5,-25.5,25.5)
print('battery 51x10x51 interference with body:',round((BM^BAT).volume(),3))
print('lid pockets (Y local 0.05) open polygons inside PCB footprint:')
