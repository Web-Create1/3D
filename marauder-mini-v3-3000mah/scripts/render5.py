import sys; sys.path.insert(0,"/home/claude/scripts")
from lib import *
from matplotlib.patches import Rectangle, Polygon as MPoly, Circle
B=load('out5/MarauderMiniv3-Bottom-3000mAh-v3.stl'); T=load('out5/MarauderMiniv3-Top-3000mAh-v3.stl'); Lv=load('out5/MarauderMiniv3-SwitchLever-v3.stl')
T.apply_translation([-40.3,12.55,0])
fig=plt.figure(figsize=(17,15))
def sect(ax,M,axis,val,u,v,color,alpha=1):
    r=secpoly(M,axis,val,u,v)
    if r is not None:
        gs=list(r.geoms) if hasattr(r,'geoms') else [r]
        for g in gs:
            verts=[];codes=[]
            for ring in [g.exterior]+list(g.interiors):
                c=list(ring.coords); verts+=c; codes+=[Path.MOVETO]+[Path.LINETO]*(len(c)-2)+[Path.CLOSEPOLY]
            ax.add_patch(PathPatch(Path(verts,codes),fc=color,ec='k',lw=0.4,alpha=alpha))
def rect(ax,x0,x1,y0,y1,**k): ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,**k))
# A and B: plans
for i,(y,ttl) in enumerate([(12.0,'A  Y=12.0 : towers + rim (PCB dashed, screws red)'),(9.6,'B  Y=9.6 : card shelf, switch shelf, pin block')]):
    ax=fig.add_subplot(2,4,[1,2][i] if False else (1+i*1)) if False else fig.add_axes([0.02+i*0.2,0.52,0.19,0.44])
    sect(ax,B,1,y,0,2,'#9ab'); ax.add_patch(Rectangle((-18.9,-36.5),37.8,73,fill=False,ec='g',ls='--',lw=1))
    for sx in (1,-1):
        for sz in (1,-1): ax.add_patch(Circle((sx*23.05,sz*34.4),1.1,fc='r',ec='r'))
    ax.set_xlim(-29,29); ax.set_ylim(-40,40); ax.set_aspect('equal'); ax.set_title(ttl,fontsize=8); ax.grid(alpha=.25)
# C: SD section
def xysec(pos,z,ttl,extra=None,xlim=(-30,30)):
    ax=fig.add_axes(pos)
    sect(ax,B,2,z,0,1,'#9ab'); sect(ax,T,2,z,0,1,'#c9b8a0')
    rect(ax,-25.5,25.5,-3.5,6.5,fc='#e8c27a',ec='k',alpha=.6,lw=.5)   # battery
    rect(ax,-18.9,18.9,11.0,12.55,fc='#4caf50',ec='k',alpha=.8,lw=.5)  # PCB
    if extra: extra(ax)
    ax.set_xlim(*xlim); ax.set_ylim(-6,17); ax.set_aspect('equal'); ax.set_title(ttl,fontsize=8); ax.grid(alpha=.25); return ax
def sdx(ax): rect(ax,-20.4,-5.4,9.5,10.5,fc='#d33',ec='k',lw=.5)
xysec([0.42,0.64,0.27,0.30],-1.92,'C  Z=-1.92 : microSD slot, card seated (red), shelf under it',sdx,(-30,6))
def swx(ax):
    sect(ax,Lv.copy().apply_translation([0,0,16.88]),2,16.88,0,1,'#d33')
xysec([0.71,0.64,0.27,0.30],16.88,'D  Z=16.88 : power slide switch, lever (red) on shelf',swx,(-30,6))
def pnx(ax): rect(ax,18.0,30,10.5-0.875,10.5+0.875,fc='#d33',ec='k',lw=.5)
xysec([0.42,0.30,0.27,0.30],7.42,'E  Z=7.42 : 1.75 mm filament pin (red) through wall + block',pnx,(6,30))
def smax(ax):
    nut=MPoly([(14+4.85*np.cos(np.radians(a)),4.8+4.85*np.sin(np.radians(a))) for a in range(0,360,60)],fc='#d33',ec='k',alpha=.8); ax.add_patch(nut)
ax=fig.add_axes([0.71,0.30,0.27,0.30]); 
sect(ax,B,2,-33.0,0,1,'#9ab'); sect(ax,T,2,-33.0,0,1,'#c9b8a0'); rect(ax,-18.9,18.9,11.0,12.55,fc='#4caf50',ec='k',alpha=.8,lw=.5)
for sx in (1,-1): smax(ax) if sx>0 else ax.add_patch(MPoly([(-14+4.85*np.cos(np.radians(a)),4.8+4.85*np.sin(np.radians(a))) for a in range(0,360,60)],fc='#d33',ec='k',alpha=.8))
ax.set_xlim(-30,30); ax.set_ylim(-6,17); ax.set_aspect('equal'); ax.set_title('F  Z=-33.0 : SMA nut pockets at X=+-14 (red), clear of PCB + towers',fontsize=8); ax.grid(alpha=.25)
# G lid underside plan
ax=fig.add_axes([0.02,0.04,0.19,0.44]); T2=load('out5/MarauderMiniv3-Top-3000mAh-v3.stl'); T2.apply_translation([-40.3,0,0])
sect(ax,T2,1,0.5,0,2,'#c9b8a0'); ax.add_patch(Rectangle((-18.9,-36.5),37.8,73,fill=False,ec='g',ls='--',lw=1))
ax.set_xlim(-29,29); ax.set_ylim(-40,40); ax.set_aspect('equal'); ax.set_title('G  Lid Y=0.5 : 4 screw holes outside the PCB',fontsize=8); ax.grid(alpha=.25)
ax=fig.add_axes([0.22,0.04,0.19,0.44]); sect(ax,T2,1,3.0,0,2,'#c9b8a0'); ax.set_xlim(-29,29); ax.set_ylim(-40,40); ax.set_aspect('equal'); ax.set_title('H  Lid Y=3.0 (top face): screen, joystick, screw heads',fontsize=8); ax.grid(alpha=.25)
fig.text(0.44,0.2,'v3: PCB (green) is not screwed. It sits on four corner pads, is located by the tower faces at X=+-19.35 and the end walls,\nand is clamped by the lid. Battery (amber) 51x51x10. Card path, switch lever and pin path are swept clear of body and lid.',fontsize=9)
plt.savefig('out5/review_v3.png',dpi=80); print('ok')
