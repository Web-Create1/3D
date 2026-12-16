import sys,os
sys.path.insert(0,"/home/claude/scripts"); os.chdir("/home/claude/work")
import trimesh, numpy as np
from mf import *
oT=to_mf(trimesh.load("orig/MarauderMiniv3-Top.stl")); oB=to_mf(trimesh.load("orig/MarauderMiniv3-Bottom.stl"))
nTm=trimesh.load("out/MarauderMiniv3-Top-3000mAh.stl"); nBm=trimesh.load("out/MarauderMiniv3-Bottom-3000mAh.stl")
nT=to_mf(nTm); nB=to_mf(nBm)
for n,m in [("Top",nTm),("Bottom",nBm)]:
    print(n,"watertight",m.is_watertight,"bodies",len(m.split(only_watertight=False)),"size",(m.bounds[1]-m.bounds[0]).round(2).tolist())
def symdiff(a,b,bx): 
    A=a^bx; Bq=b^bx; return round((A-Bq).volume()+(Bq-A).volume(),4)
print("== TOP unchanged central features (|X rel|<15.8 covers window+pocket) ==")
cx=40.3
# compare Y>=0.0 region in central box, excluding SD fill box and nothing else
reg=box(cx-15.8,cx+15.8,0.0,3.6,-37.9,37.9)
sd=box(cx-17,cx+1,0,3.6,5.0,15.0)
print("sym diff outside SD window zone:",symdiff(oT,nT.translate([0,0,0]),reg-sd) if False else None)
A=(oT^reg)-sd; Bq=(nT^reg)-sd
print("central Top sym diff (excl. SD zone):",round((A-Bq).volume()+(Bq-A).volume(),4))
# new top shifted: central region identical => compare directly (centre did not move)
print("window box empty check: screen window",(nT^box(cx-13.5,cx+13.5,3.0,3.6,-29.9,-1.95)).volume(),"(0 = fully open)")
print("pocket empty check:",(nT^box(cx-15.4,cx+15.4,0.1,2.9,-32.2,4.7)).volume(),"(0 = clear)")
print("SD window zone solid? vol in box X[-16,0] Z[6,14] Y[0.2,3.5] =",round((nT^box(cx-16,cx,0.2,3.5,6,14)).volume(),1),"of",round(16*8*3.3,1))
print("== BOTTOM ==")
reg=box(-17.8,17.8,-0.25,12.6,-31.5,37.9)
A=oB^reg; Bq=nB^reg
print("central Bottom sym diff (|X|<17.8, Z>-31.5, Y>-0.25):",round((A-Bq).volume()+(Bq-A).volume(),4))
# ports: solid between X +-1.8 .. 17.8 at antenna end? new ports location
for sx in (1,-1):
    for z in (-37.4,-35.0,-32.5):
        sl=(nB^box(sx*22.3-6,sx*22.3+6,-6,13,z,z+0.02)); sl0=box(sx*22.3-6,sx*22.3+6,-6,13,z,z+0.02)
        print("port X",sx*22.3,"Z",z,"open area",round(((sl0-sl).volume())/0.02,1))
# screw pilots
for x,z in [(16.51,34.29),(-16.51,-34.29),(23.91,34.29),(-23.91,34.29)]:
    pts=np.array([[x,y,z] for y in np.arange(-3,12.5,0.1)]); ins=nBm.contains(pts); ys=pts[:,1][~ins]
    print("Bottom pilot",x,z,"empty Y",ys.min().round(2),ys.max().round(2))
for x,z in [(23.91,-34.29),(-23.91,-34.29)]:
    pts=np.array([[x,y,z] for y in np.arange(-3,11,0.1)]); print("Bottom no pilot at",x,z,"solid pts",nBm.contains(pts).sum(),"of",len(pts))
for x,z in [(16.61,34.39),(-16.61,-34.39),(24.01,34.39),(-24.01,34.39)]:
    pts=np.array([[40.3+x,y,z] for y in np.arange(0.1,3.55,0.05)]); ins=nTm.contains(pts)
    print("Top hole",x,z,"open pts",(~ins).sum(),"of",len(pts))
for x,z in [(24.01,-34.39),(-24.01,-34.39)]:
    pts=np.array([[40.3+x,y,z] for y in np.arange(0.1,3.55,0.05)]); print("Top solid (no hole)",x,z,nTm.contains(pts).all())
# battery fit
floor=-0.5-3.0
batt=box(-25.5,25.5,floor,floor+10,-25.5,25.5)
print("battery 51x10x51 centred: interference with Bottom",round((batt^nB).volume(),3),"; clearance to PCB underside (Y=11):",round(11-(floor+10),2))
batt2=box(-26.0,26.0,floor,floor+10.5,-26.0,26.0)   # with 0.5 mm of margin
print("battery +0.5mm margin all round interference:",round((batt2^nB).volume(),3))
# lid mating
for name,(T,B) in {"orig":(oT,oB),"new":(nT,nB)}.items():
    Tp=T.translate([-40.3,12.55,0]) if True else None
    print(name,"lid/body interference at d=12.55:",round((Tp^B).volume(),3))
