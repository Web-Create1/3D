import sys; sys.path.insert(0,"/home/claude/scripts")
from lib import *
from mf import *
import manifold3d as mf
B=load('out5/MarauderMiniv3-Bottom-3000mAh-v3.stl'); Bm=to_mf(B)
T3=load('out5/MarauderMiniv3-Top-3000mAh-v3.stl'); T2=load('out4/MarauderMiniv3-Top-3000mAh-v2.stl'); B2=load('out4/MarauderMiniv3-Bottom-3000mAh-v2.stl')
pcb=box(-18.9,18.9,11.02,12.55,-36.5,36.5)
print('PCB (raised 0.02) vs body',round((pcb^Bm).volume(),4))
# lid central region identical to v2 (screen window, joystick, SD relief, USB pocket)
reg=box(40.3-14,40.3+14,-2,4,-36,36)
print('lid v3 vs v2 central region symmetric diff mm3:',round(((to_mf(T3)^reg)-(to_mf(T2)^reg)).volume()+((to_mf(T2)^reg)-(to_mf(T3)^reg)).volume(),4))
# body: v3 minus v2 added / removed volumes by zone
b3=Bm; b2=to_mf(B2)
print('body added vs v2 %.1f mm3, removed vs v2 %.1f mm3'%((b3-b2).volume(),(b2-b3).volume()))
# overhang clusters: faces pointing down (ny < -0.7071) that are not on the bed plane (min Y)
m=B; ny=m.face_normals[:,1]; cy=m.triangles_center[:,1]
sel=np.where((ny<-0.7071)&(cy>m.bounds[0][1]+0.05))[0]
import trimesh.graph as g
adj=m.face_adjacency; mask=np.isin(adj[:,0],sel)&np.isin(adj[:,1],sel)
comps=g.connected_components(adj[mask],nodes=sel,min_len=1)
rows=[]
for c in comps:
    a=m.area_faces[c].sum()
    if a<1.5: continue
    sub=m.triangles[c].reshape(-1,3); lo,hi=sub.min(0),sub.max(0)
    rows.append((a,lo,hi))
rows.sort(key=lambda r:-r[0])
print('downward-facing (>45deg overhang) clusters, area>1.5 mm2:',len(rows))
for a,lo,hi in rows[:25]:
    print('  area %7.1f  X[%6.1f,%6.1f] Y[%5.1f,%5.1f] Z[%6.1f,%6.1f]'%(a,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]))
