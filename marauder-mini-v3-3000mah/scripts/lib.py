import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
if os.path.isdir("/home/claude/work"): os.chdir("/home/claude/work")   # v1-v4 build machine; v5 scripts use repo paths
import trimesh, numpy as np
from shapely.geometry import Polygon, LineString, box as sbox
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path
def load(f): return trimesh.load(f)
def secpoly(M,axis,val,u,v):
    o=[0,0,0]; o[axis]=val; n=[0,0,0]; n[axis]=1
    s=M.section(plane_origin=o,plane_normal=n)
    if s is None: return None
    ps=[Polygon(p[:,[u,v]]) for p in s.discrete if len(p)>3]
    ps=[p for p in ps if p.area>1e-3]; ps.sort(key=lambda p:-p.area)
    reg=None
    for p in ps: reg=p if reg is None else reg.symmetric_difference(p)
    return reg
def draw(ax,reg,color='#9ab'):
    if reg is None: return
    gs=list(reg.geoms) if hasattr(reg,'geoms') else [reg]
    for g in gs:
        verts=[];codes=[]
        for ring in [g.exterior]+list(g.interiors):
            c=list(ring.coords); verts+=c; codes+=[Path.MOVETO]+[Path.LINETO]*(len(c)-2)+[Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts,codes),fc=color,ec='k',lw=0.4))
def plan(M,out,z0,z1,ys,x0=-29,x1=29,dpi=75,w=12):
    fig,axs=plt.subplots(len(ys),1,figsize=(w,(w*(z1-z0)/(x1-x0))*1.15*len(ys)+0.3))
    axs=np.atleast_1d(axs)
    for ax,y in zip(axs,ys):
        draw(ax,secpoly(M,1,y,0,2)); ax.set_xlim(x0,x1); ax.set_ylim(z0,z1); ax.set_aspect('equal'); ax.set_title('Y=%.1f'%y,fontsize=8); ax.grid(alpha=.3)
    plt.tight_layout(); plt.savefig(out,dpi=dpi); plt.close()
