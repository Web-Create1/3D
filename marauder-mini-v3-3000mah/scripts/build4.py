import sys; sys.path.insert(0,"/home/claude/scripts"); import os; os.chdir("/home/claude/work")
from mf import *
import trimesh, numpy as np
from shapely.geometry import Polygon, MultiPoint
os.makedirs('out5',exist_ok=True)
# ---------------- parameters (mm) ----------------
D     = 7.4      # growth per side (same as v2): inner cavity 52.5 wide, outer 55.1
DEEP  = 3.0      # extra depth under the PCB for the 3000 mAh pack (same as v2)
XB,XT = 18.5,17.5
EPS   = 0.05
# NEW in v3
NSX,NSZ = 23.05,34.4     # lid screws now sit OUTSIDE the PCB footprint, in the corner towers
PCB_X   = 19.35          # tower inner face = original JCMK PCB pocket half width
AX,AY   = 14.0,4.8       # SMA bulkheads: X 22.3 -> 14.0 (original Y, original nut orientation)
SD_Z0,SD_Z1 = -8.27,4.43      # SD notch in the -X wall (measured from the JCMK body)
SW_Z0,SW_Z1 = 14.48,19.28     # slide-switch notch in the -X wall
LEDGE_TOP = 9.0               # notch floor == guide floor
PIN_Z = (0.81,7.42,14.03); PIN_Y = 10.5   # three 2 mm holes in the +X wall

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
    lo=M^box(-200,200,-100,y0,-200,200); hi=M^box(-200,200,y0,100,-200,200)
    sl=M^box(-200,200,y0-EPS,y0,-200,200); s=d/EPS
    slab=sl.transform(np.array([[1,0,0,0],[0,s,0,y0*(1-s)],[0,0,1,0]]))
    return mf.Manifold.batch_boolean([lo.translate([0,-d,0]),hi,slab],mf.OpType.Add)
def cyl(r,y0,y1,x,z,seg=48):
    return mf.Manifold.cylinder(y1-y0,r,r,seg).rotate([-90,0,0]).translate([x,y0,z])
def csink(x,z,over=0.0):
    cs=mf.CrossSection([[(0,-0.5),(1.2+over,-0.5),(1.2+over,1.5),(1.75+over,2.5),(1.75+over,4.2),(0,4.2)]])
    return mf.Manifold.revolve(cs,48).rotate([-90,0,0]).translate([x,0,z])
def prism_xy(pts,z0,z1):      # polygon in (X,Y) extruded along Z (winding normalised to CCW)
    a=sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))
    if a<0: pts=pts[::-1]
    return mf.Manifold.extrude(mf.CrossSection([pts]),z1-z0).translate([0,0,z0])
def xcyl(r,x0,x1,y,z,seg=32):  # cylinder along X
    return mf.Manifold.cylinder(x1-x0,r,r,seg).rotate([0,90,0]).translate([x0,y,z])

# ======================= TOP (lid) =======================
topm=trimesh.load('orig/MarauderMiniv3-Top.stl'); T=to_mf(topm); CXT=40.3
s=topm.section(plane_origin=[0,3.59,0],plane_normal=[0,1,0]); sd=None
for pts in s.discrete:
    p=Polygon(pts[:,[0,2]]); b=p.bounds
    if 5.0<b[1]<6.5 and b[3]<15.5 and 80<p.area<200: sd=p
sdp=sd.buffer(0.02,join_style=2)
ex=trimesh.creation.extrude_polygon(sdp,height=3.6)
ex2=trimesh.Trimesh(vertices=ex.vertices[:,[0,2,1]],faces=ex.faces[:,::-1],process=True)
T1=T+to_mf(ex2)                                    # SD triangle infilled (as v1/v2)
SX,SZ=16.61,34.39                                  # original PCB-hole screw positions: FILLED, not re-cut
fills=[csink(CXT+sx*SX,sz*SZ,over=0.15) for sx in (1,-1) for sz in (1,-1)]
T1=mf.Manifold.batch_boolean([T1]+[f^box(-100,100,0,3.6,-100,100) for f in fills],mf.OpType.Add)
T2=stretchX(T1,CXT,XT,D)
cuts=[csink(CXT+sx*NSX,sz*NSZ) for sx in (1,-1) for sz in (1,-1)]
T3=T2-mf.Manifold.batch_boolean(cuts,mf.OpType.Add)
s0=topm.section(plane_origin=[0,0.0,0],plane_normal=[0,1,0]); sd0=None
for pts in s0.discrete:
    p=Polygon(pts[:,[0,2]]); b=p.bounds
    if 5.0<b[1]<6.5 and b[3]<15.5 and 80<p.area<200: sd0=p
pk=trimesh.creation.extrude_polygon(sd0,height=2.5)
pk=trimesh.Trimesh(vertices=pk.vertices[:,[0,2,1]],faces=pk.faces[:,::-1],process=True); pk.apply_translation([0,-0.1,0])
T3=T3-to_mf(pk)                                    # underside relief over the old SD triangle (as v2)
topn=from_mf(T3); topn.export('out5/MarauderMiniv3-Top-3000mAh-v3.stl')

# ======================= BOTTOM (body) =======================
bm=trimesh.load('orig/MarauderMiniv3-Bottom.stl'); B=to_mf(bm)
x0=13.1; zr=(-38,-31.5)                            # fill the two ORIGINAL antenna pockets (X=+-7.6)
slab=B^box(x0,x0+EPS,-5,20,*zr); sc=(12.9-2.0)/EPS
blankR=slab.transform(np.array([[sc,0,0,2.0-x0*sc],[0,1,0,0],[0,0,1,0]]))
VR=blankR-(B^box(2.0,12.9,-5,20,*zr))
slabL=B^box(-x0-EPS,-x0,-5,20,*zr)
blankL=slabL.transform(np.array([[sc,0,0,-2.0+x0*sc],[0,1,0,0],[0,0,1,0]]))
VL=blankL-(B^box(-12.9,-2.0,-5,20,*zr))
B1=B+VR+VL
B2=stretchX(B1,0.0,XB,D)
def port(x):                                       # same bore / nut pocket as original JCMK (flats top/bottom)
    rec =mf.Manifold.cylinder(1.5,4.4,4.4,64).translate([x,AY,-38.03])
    bore=mf.Manifold.cylinder(3.0,3.3,3.3,64).translate([x,AY,-36.6])
    hexp=mf.Manifold.cylinder(2.35,4.85,4.85,6).translate([x,AY,-33.85])
    return rec+bore+hexp
PX,PZ=16.51,34.29
oldp=[cyl(0.95,1.4,11.0,sx*PX,sz*PZ) for sx in (1,-1) for sz in (1,-1)]   # fill old PCB-screw pilots (flush with pad top Y=11)
B2b=mf.Manifold.batch_boolean([B2]+oldp,mf.OpType.Add)
B3=B2b-port(AX)-port(-AX)
B4=stretchY(B3,-0.25,DEEP)
floor=-0.5-DEEP; INNER=18.9+D; BZ=25.5+0.45
parts=[B4]
for sz in (1,-1):
    z0,z1=(BZ,BZ+1.2) if sz>0 else (-BZ-1.2,-BZ)
    for sx in (1,-1):
        xa,xb=(14.0,INNER+0.3) if sx>0 else (-INNER-0.3,-14.0)
        parts.append(box(xa,xb,floor-0.2,floor+5.0,z0,z1))
B5=mf.Manifold.batch_boolean(parts,mf.OpType.Add)

# --- v3 : PCB is no longer screwed; it is located by four corner towers and clamped by the lid
B6=B5
mid=from_mf(B6); sec=mid.section(plane_origin=[0,11.5,0],plane_normal=[0,1,0])
pts=np.vstack([p[:,[0,2]] for p in sec.discrete]); env=MultiPoint(pts).convex_hull.buffer(-0.7)
envx=trimesh.creation.extrude_polygon(env,height=3.0)
envx=trimesh.Trimesh(vertices=envx.vertices[:,[0,2,1]],faces=envx.faces[:,::-1],process=True); envx.apply_translation([0,10.0,0])
ENV=to_mf(envx)                                                          # outline prism Y 10..13
towers=[]
for sx in (1,-1):
    for sz in (1,-1):
        xa,xb=(PCB_X,27.0) if sx>0 else (-27.0,-PCB_X)
        za,zb=(31.6,37.4) if sz>0 else (-37.4,-31.6)
        towers.append(box(xa,xb,10.9,12.55,za,zb)^ENV)
B7=mf.Manifold.batch_boolean([B6]+towers,mf.OpType.Add)
B7=B7-mf.Manifold.batch_boolean([cyl(0.85,3.5,12.7,sx*NSX,sz*NSZ) for sx in (1,-1) for sz in (1,-1)],mf.OpType.Add)

# --- v3 : side service ledges (card guide + switch lever shelf on the -X wall, pin block on the +X wall)
def ledge(sign,x_in,top,under,z0,z1):       # shelf from the wall (x~26.5) to x_in, with a 45 deg gusset at the wall
    w=26.5
    pts=[(sign*w,under-1.2),(sign*(w-1.2),under),(sign*x_in,under),(sign*x_in,top),(sign*w,top)]
    return prism_xy(pts,z0,z1)
sdL=ledge(-1,PCB_X,LEDGE_TOP,8.0,SD_Z0,SD_Z1)
swL=ledge(-1,PCB_X,LEDGE_TOP,8.0,SW_Z0,SW_Z1)
lip=lambda z0,z1: box(-26.4,-PCB_X,LEDGE_TOP-0.01,10.4,z0,z1)
lips=[lip(SD_Z0,SD_Z0+0.6),lip(SD_Z1-0.6,SD_Z1)]
pin_blk=prism_xy([(26.5,6.8),(25.1,8.2),(PCB_X,8.2),(PCB_X,12.4),(26.5,12.4)],-1.2,15.4)
pin_holes=[xcyl(1.1,PCB_X-0.2,26.9,PIN_Y,z) for z in PIN_Z]
B8=mf.Manifold.batch_boolean([B7,sdL,swL,pin_blk]+lips,mf.OpType.Add)-mf.Manifold.batch_boolean(pin_holes,mf.OpType.Add)
botn=from_mf(B8); botn.export('out5/MarauderMiniv3-Bottom-3000mAh-v3.stl')

# ======================= SWITCH LEVER (separate print) =======================
LV_Y0,LV_Y1=9.3,10.8
LV_W=2.6
bar=box(-27.0,-18.6,LV_Y0,LV_Y1,-LV_W/2,LV_W/2)
knob=box(-27.45,-26.0,LV_Y0,LV_Y1,-LV_W/2,LV_W/2)
fork=box(-19.7,-18.5,LV_Y0-0.1,LV_Y1+0.1,-0.7,0.7)        # 1.4 mm slot that straddles the slide actuator
lever=(bar+knob)-fork
lvm=from_mf(lever); lvm.export('out5/MarauderMiniv3-SwitchLever-v3.stl')
for n,m in [('Top',topn),('Bottom',botn),('Lever',lvm)]:
    print(n,'watertight',m.is_watertight,'winding',m.is_winding_consistent,'vol',round(m.volume,1),'bounds',np.round(m.bounds,2).tolist(),'bodies',len(m.split(only_watertight=False)))
