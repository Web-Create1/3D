import sys; sys.path.insert(0,"/home/claude/scripts"); import os; os.chdir("/home/claude/work")
from mf import *
import trimesh, numpy as np
from shapely.geometry import Polygon
# ---- parameters (mm) ----
D     = 7.4     # growth per side: inner cavity 52.6 wide for the 51 mm battery, outer 55.1
DEEP  = 3.0     # extra body depth below the PCB (battery is 10 mm thick)
ANT_S = 13.4    # antenna hole shift outward (7.6 -> 21.0)
XB    = 18.5    # Bottom stretch plane (|X|)
XT    = 17.5    # Top stretch plane (|X| rel. to centre)
EPS   = 0.05

def stretchX(M,cx,t,d):
    parts=[M^box(cx-t,cx+t,-100,100,-100,100),
           (M^box(cx+t,cx+500,-100,100,-100,100)).translate([d,0,0]),
           (M^box(cx-500,cx-t,-100,100,-100,100)).translate([-d,0,0])]
    s=d/EPS
    sR=M^box(cx+t,cx+t+EPS,-100,100,-100,100)
    parts.append(sR.transform(np.array([[s,0,0,(cx+t)*(1-s)],[0,1,0,0],[0,0,1,0]])))
    sL=M^box(cx-t-EPS,cx-t,-100,100,-100,100)
    parts.append(sL.transform(np.array([[s,0,0,(cx-t)*(1-s)],[0,1,0,0],[0,0,1,0]])))
    return mf.Manifold.batch_boolean(parts,mf.OpType.Add)

def stretchY(M,y0,d):
    lo=M^box(-200,200,-100,y0,-200,200)
    hi=M^box(-200,200,y0,100,-200,200)
    sl=M^box(-200,200,y0-EPS,y0,-200,200)
    s=d/EPS
    # scale slab so it spans [y0-d, y0]
    slab=sl.transform(np.array([[1,0,0,0],[0,s,0,y0*(1-s)],[0,0,1,0]]))
    return mf.Manifold.batch_boolean([lo.translate([0,-d,0]),hi,slab],mf.OpType.Add)

def cyl(r,y0,y1,x,z,seg=48):
    c=mf.Manifold.cylinder(y1-y0,r,r,seg).rotate([-90,0,0])   # +Z -> +Y
    return c.translate([x,y0,z])

def csink(x,z,over=0.0):
    # lid screw hole (measured): dia 2.4 through, cone 1.5->2.5, dia 3.5 head recess up to the top face
    cs=mf.CrossSection([[(0,-0.5),(1.2+over,-0.5),(1.2+over,1.5),(1.75+over,2.5),(1.75+over,4.2),(0,4.2)]])
    return mf.Manifold.revolve(cs,48).rotate([-90,0,0]).translate([x,0,z])

# ---------------- TOP ----------------
topm=trimesh.load('orig/MarauderMiniv3-Top.stl'); T=to_mf(topm); CXT=40.3
s=topm.section(plane_origin=[0,3.59,0],plane_normal=[0,1,0])
sd=None
for pts in s.discrete:
    p=Polygon(pts[:,[0,2]]); b=p.bounds
    if 5.0<b[1]<6.5 and b[3]<15.5 and 80<p.area<200: sd=p
sdp=sd.buffer(0.02,join_style=2)
ex=trimesh.creation.extrude_polygon(sdp,height=3.6)
ex2=trimesh.Trimesh(vertices=ex.vertices[:,[0,2,1]],faces=ex.faces[:,::-1],process=True)
T1=T+to_mf(ex2)
SX,SZ=16.61,34.39
# fill the four original screw holes so the stretch plane never crosses them (slightly oversized, harmless)
fills=[csink(CXT+sx*SX,sz*SZ,over=0.15) for sx in (1,-1) for sz in (1,-1)]
T1=mf.Manifold.batch_boolean([T1]+[f^box(-100,100,0,3.6,-100,100) for f in fills],mf.OpType.Add)
T2=stretchX(T1,CXT,XT,D)
# re-cut original 4 holes + 2 extra holes at the USB end (+Z) on the widened corners
cuts=[csink(CXT+sx*SX,sz*SZ) for sx in (1,-1) for sz in (1,-1)]
T3=T2-mf.Manifold.batch_boolean(cuts,mf.OpType.Add)
s0=topm.section(plane_origin=[0,0.0,0],plane_normal=[0,1,0])
sd0=None
for pts in s0.discrete:
    p=Polygon(pts[:,[0,2]]); b=p.bounds
    if 5.0<b[1]<6.5 and b[3]<15.5 and 80<p.area<200: sd0=p
RELIEF_TOP=2.4
pk=trimesh.creation.extrude_polygon(sd0,height=RELIEF_TOP+0.1)
pk=trimesh.Trimesh(vertices=pk.vertices[:,[0,2,1]],faces=pk.faces[:,::-1],process=True)
pk.apply_translation([0,-0.1,0])
T3=T3-to_mf(pk)
topn=from_mf(T3); topn.export('out4/MarauderMiniv3-Top-3000mAh-v2.stl')

# ---------------- BOTTOM ----------------
bm=trimesh.load('orig/MarauderMiniv3-Bottom.stl'); B=to_mf(bm)
x0=13.1; zr=(-38,-31.5)
slab=B^box(x0,x0+EPS,-5,20,*zr); sc=(12.9-2.0)/EPS
blankR=slab.transform(np.array([[sc,0,0,2.0-x0*sc],[0,1,0,0],[0,0,1,0]]))
VR=blankR-(B^box(2.0,12.9,-5,20,*zr))
slabL=B^box(-x0-EPS,-x0,-5,20,*zr)
blankL=slabL.transform(np.array([[sc,0,0,-2.0+x0*sc],[0,1,0,0],[0,0,1,0]]))
VL=blankL-(B^box(-12.9,-2.0,-5,20,*zr))
B1=B+VR+VL
B2=stretchX(B1,0.0,XB,D)
# new antenna ports (same bore/nut-pocket shape, moved outward)
AX,AY=22.3,4.8   # antenna port centre (X,Y); original was X=7.6, Y=4.8
def port(x):
    rec =mf.Manifold.cylinder(1.5,4.4,4.4,64).translate([x,AY,-38.03])          # recess in end wall, dia 8.8
    bore=mf.Manifold.cylinder(3.0,3.3,3.3,64).translate([x,AY,-36.6])           # bore dia 6.6
    hexp=mf.Manifold.cylinder(2.35,4.85,4.85,6).rotate([0,0,30]).translate([x,AY,-33.85])  # nut pocket, AF 8.4, flats on +-X
    return rec+bore+hexp
B3=B2-port(AX)-port(-AX)
# two extra PCB-independent lid screw pilots at the USB-end corners of the widened body
PX,PZ=16.51,34.29
# deeper floor
B4=stretchY(B3,-0.25,DEEP)
# battery stops: two low cross ribs on the floor, leaving the centre open for the JST lead
floor=-0.5-DEEP; INNER=18.9+D
rib=lambda z0,z1,xa,xb: box(xa,xb,floor-0.2,floor+5.0,z0,z1)
BZ=25.5+0.45
ribs=[rib(sz*BZ,sz*BZ+1.2*sz if sz>0 else sz*BZ-1.2, 0,0) for sz in ()]
parts=[B4]
for sz in (1,-1):
    z0,z1=(BZ,BZ+1.2) if sz>0 else (-BZ-1.2,-BZ)
    for sx in (1,-1):
        xa,xb=(14.0,INNER+0.3) if sx>0 else (-INNER-0.3,-14.0)
        parts.append(box(xa,xb,floor-0.2,floor+5.0,z0,z1))
B5=mf.Manifold.batch_boolean(parts,mf.OpType.Add)
botn=from_mf(B5); botn.export('out4/MarauderMiniv3-Bottom-3000mAh-v2.stl')
for n,m in [('Top',topn),('Bottom',botn)]:
    print(n,'watertight',m.is_watertight,'winding',m.is_winding_consistent,'vol',round(m.volume,1),'bounds',np.round(m.bounds,2).tolist(),'bodies',len(m.split(only_watertight=False)))
print('antenna hole V bounds',VR.bounding_box())

