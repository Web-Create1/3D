import sys; sys.path.insert(0,"/home/claude/scripts")
from lib import *
from mf import *
import manifold3d as mf
from shapely.geometry import Point
B=load('out5/MarauderMiniv3-Bottom-3000mAh-v3.stl'); T=load('out5/MarauderMiniv3-Top-3000mAh-v3.stl'); L=load('out5/MarauderMiniv3-SwitchLever-v3.stl')
Bm=to_mf(B); Tm=to_mf(T).translate([-40.3,12.55,0]); Lm=to_mf(L)
vol=lambda M: M.volume()
def holes_at(M,axis_y,y,minA=1.0,maxA=30):
    r=secpoly(M,1,y,0,2); out=[]
    gs=list(r.geoms) if hasattr(r,'geoms') else [r]
    for g in gs:
        for i in g.interiors:
            q=Polygon(i)
            if minA<q.area<maxA:
                c=q.centroid; out.append((round(c.x,2),round(c.y,2),round(2*np.sqrt(q.area/np.pi),2)))
    return sorted(out)
print('== LID screw holes (lid frame X-40.3) ==')
for y in (0.5,3.0):
    h=[(round(x-40.3,2),z,d) for x,z,d in holes_at(T,1,y,minA=3)]
    print(' Y=%.1f'%y,h)
print('== BODY pilots ==')
for y in (4.0,6.0,9.0,12.0):
    print(' Y=%.1f'%y,[h for h in holes_at(B,1,y,minA=1.5,maxA=8)])
print('== assembly interference (mm^3) ==')
pcb=box(-18.9,18.9,11.0,12.55,-36.5,36.5); bat=box(-25.5,25.5,-3.5,6.5,-25.5,25.5)
inter=lambda A,Bx:(A^Bx).volume()
print(' lid vs body',round(inter(Tm,Bm),3))
print(' pcb vs body',round(inter(pcb,Bm),3),'  pcb vs lid',round(inter(pcb,Tm),3))
print(' battery vs body',round(inter(bat,Bm),3),'  battery vs lid',round(inter(bat,Tm),3))
# SMA nut model: hex AF 8.4 length 2.35 at the pocket, plus bulkhead body dia 6.35 through the wall
for sx in (1,-1):
    nut=mf.Manifold.cylinder(2.3,4.8,4.8,6).translate([sx*14.0,4.8,-33.8])
    shaft=mf.Manifold.cylinder(6.0,3.1,3.1,32).translate([sx*14.0,4.8,-38.5])
    print(' SMA',sx*14.0,'nut vs PCB %.3f  nut vs battery %.3f  nut vs body %.3f  shaft vs body %.3f'%(inter(nut,pcb),inter(nut,bat),inter(nut,Bm),inter(shaft,Bm)))
print('== lever ==')
for dz in (-1.1,-0.5,0,0.5,1.1):
    l=Lm.translate([0,0,dz+SDZ if False else dz+16.88])
    print(' lever dz %+.1f vs body %.3f  vs lid %.3f  vs pcb %.3f'%(dz,inter(l,Bm),inter(l,Tm),inter(l,pcb)))
print('== SD card sweep (11 x 15 x 1.0, Z centre -1.92, Y 9.45..10.45) ==')
bad=0
for tail in np.arange(-45,-20.3,0.6):
    card=box(tail,tail+15,9.45,10.45,-1.92-5.5,-1.92+5.5)
    v=inter(card,Bm)+inter(card,Tm)
    if v>0.001: bad+=1; print('   tail',round(tail,1),'interference',round(v,3))
print(' positions with interference:',bad)
print('== pin holes: 1.75 mm filament through wall + block ==')
for z in (0.81,7.42,14.03):
    pin=mf.Manifold.cylinder(30,0.875,0.875,32).rotate([0,90,0]).translate([-5,PIN_Y if False else 10.5,z])
    pin=mf.Manifold.cylinder(12,0.875,0.875,32).rotate([0,90,0]).translate([18.0,10.5,z])
    print(' Z',z,'filament vs body %.3f  vs lid %.3f'%(inter(pin,Bm),inter(pin,Tm)))
print('== PCB pocket clearance ==')
def minx_tower(sz):
    r=secpoly(B,1,12.0,0,2); ln=LineString([(0,sz*34.4),(30,sz*34.4)]).intersection(r)
    gs=list(ln.geoms) if hasattr(ln,'geoms') else [ln]
    return sorted([(round(g.bounds[0],2),round(g.bounds[2],2)) for g in gs if not g.is_empty])
print(' +Z corner X intervals at Y=12.0, Z=34.4:',minx_tower(1)); print(' -Z corner:',minx_tower(-1))
# wall around new pilots at Y=8
r=secpoly(B,1,8.0,0,2)
for sx in (1,-1):
    for sz in (1,-1):
        c=Point(sx*23.05,sz*34.4); pil=c.buffer(0.85)
        # distance from pilot edge to any boundary of the section that is not the pilot itself
        reg=r; bd=reg.boundary.difference(pil.buffer(0.1))
        print(' pilot (%+.2f,%+.2f) min wall %.2f mm'%(c.x,c.y,bd.distance(c)-0.85))
print('== top plate ==')
# lid thickness check: Y extents and joystick hole slices equal to original
O=load('orig/MarauderMiniv3-Top.stl')
def slice_area_at(M,y,box_):
    r=secpoly(M,1,y,0,2); return r.intersection(sbox(*box_)).area if r is not None else 0
for y in (0.5,2.0,3.0,3.55):
    a0=slice_area_at(O,y,(40.3-6,10.4,40.3+6,19.5)); a1=slice_area_at(T,y,(40.3-6,10.4,40.3+6,19.5))
    print(' joystick zone Y=%.2f  orig %.2f  v3 %.2f'%(y,a0,a1))
print(' lid Y range',T.bounds[:,1].round(2).tolist(),'  orig',O.bounds[:,1].round(2).tolist())
# screen window: area of lid inside the window box at Y=3.0, orig vs v3 (window must be unchanged)
for y in (1.0,3.0):
    a0=slice_area_at(O,y,(40.3-13.6,-30.0,40.3+13.6,-1.9)); a1=slice_area_at(T,y,(40.3-13.6,-30.0,40.3+13.6,-1.9))
    print(' screen window zone Y=%.1f orig %.2f  v3 %.2f'%(y,a0,a1))
