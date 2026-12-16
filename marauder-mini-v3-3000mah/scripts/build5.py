"""v4: Marauder Mini v3 case for the JCMK 3000 mAh pack.
Raw PCB held by the print (no screws through the PCB), v8-size M3 countersunk corner screws,
side 'service bays' so the microSD slot, power switch and the 3 side holes sit at JCMK's original
Mini wall (flush, like stock) while the PCB and screen stay centred.
Built from JCMK's MarauderMiniv3-Top/Bottom.stl (justcallmekoko/ESP32Marauder, mechanical/Marauder Mini v3).
Coordinates: X width, Y thickness (up), Z length (+Z = USB-C end, -Z = antenna end).
"""
import sys, os; sys.path.insert(0, "/home/claude/scripts"); os.chdir("/home/claude/work")
from mf import *
import trimesh, numpy as np
from shapely.geometry import Polygon, MultiPoint
OUT = 'out6'; os.makedirs(OUT, exist_ok=True)

# ---------------- parameters (mm) ----------------
D, DEEP = 7.4, 3.0            # growth per side / extra depth (same as v2, v3): outer 55.1 wide
XB, XT, EPS = 18.5, 17.5, 0.05
PCB_X = 19.35                 # JCMK PCB pocket half width
AX, AY = 14.0, 4.8            # SMA bulkheads (WiFi + GPS), same as v3
# v4: screws = Marauder v8 spec (M3 flat head). v8 faceplate: 3.3 clearance, 90 deg countersink to 6.2.
#     v8 body: 3.0 mm thread-forming hole.
NSX, NSZ = 22.9, 33.0           # >=0.8 mm of lid left outside the countersink rim (lid top edge is rounded)
M3_CLR, M3_CSK, M3_PILOT = 1.65, 3.15, 1.5        # radii
COL_R = 3.6                                         # screw column radius (2.1 mm wall round the 3.0 hole)
HOLE_BOT = -0.3                                     # hole depth 12.85 below lid seam -> M3x16 max
# v4: battery moved +3.5 toward USB-C so the SMA pigtails have room behind the nuts
BAT_Z0, BAT_Z1 = -22.2, 28.8                        # 51 mm pack (was -25.5..25.5)
# v4: service bays (both sides, same Z span)
ZB0, ZB1 = -13.0, 21.5        # covers SD notch (-12.5..4.4 inner), switch (14.5..19.3), 3 holes (0.8..14.0)
BAY_FLOOR = 9.0               # = JCMK SD-notch floor
BAY_UNDER = 7.0               # underside of bay floor (battery top 6.5)
ENDW = 1.6                    # bay end walls
CH = 1.0                      # chamfer on bay mouth edges
CXT = 40.3                    # lid file X centre
PEG_R, PEG_TOP = 0.95, 12.2   # PCB locating pegs into the PCB's own corner holes (PCB 11.0..12.55)
PX, PZ = 16.51, 34.29

def stretchX(M, cx, t, d):
    parts = [M ^ box(cx-t, cx+t, -100, 100, -100, 100),
             (M ^ box(cx+t, cx+500, -100, 100, -100, 100)).translate([d, 0, 0]),
             (M ^ box(cx-500, cx-t, -100, 100, -100, 100)).translate([-d, 0, 0])]
    s = d/EPS
    sR = M ^ box(cx+t, cx+t+EPS, -100, 100, -100, 100)
    parts.append(sR.transform(np.array([[s, 0, 0, (cx+t)*(1-s)], [0, 1, 0, 0], [0, 0, 1, 0]])))
    sL = M ^ box(cx-t-EPS, cx-t, -100, 100, -100, 100)
    parts.append(sL.transform(np.array([[s, 0, 0, (cx-t)*(1-s)], [0, 1, 0, 0], [0, 0, 1, 0]])))
    return mf.Manifold.batch_boolean(parts, mf.OpType.Add)
def stretchY(M, y0, d):
    lo = M ^ box(-200, 200, -100, y0, -200, 200); hi = M ^ box(-200, 200, y0, 100, -200, 200)
    sl = M ^ box(-200, 200, y0-EPS, y0, -200, 200); s = d/EPS
    slab = sl.transform(np.array([[1, 0, 0, 0], [0, s, 0, y0*(1-s)], [0, 0, 1, 0]]))
    return mf.Manifold.batch_boolean([lo.translate([0, -d, 0]), hi, slab], mf.OpType.Add)
def cyl(r, y0, y1, x, z, seg=64):
    return mf.Manifold.cylinder(y1-y0, r, r, seg).rotate([-90, 0, 0]).translate([x, y0, z])
def revolve_y(prof, x, z, seg=64):
    return mf.Manifold.revolve(mf.CrossSection([prof]), seg).rotate([-90, 0, 0]).translate([x, 0, z])
def csink_m2(x, z, over=0.0):   # JCMK original lid hole profile (for filling the old holes)
    return revolve_y([(0, -0.5), (1.2+over, -0.5), (1.2+over, 1.5), (1.75+over, 2.5), (1.75+over, 4.2), (0, 4.2)], x, z)
def csink_m3(x, z):             # v8 style: 3.3 clearance, 90 deg countersink to 6.3 at the top face (Y=3.6)
    top = 3.6; h = M3_CSK-M3_CLR
    return revolve_y([(0, -0.6), (M3_CLR, -0.6), (M3_CLR, top-h), (M3_CSK, top), (M3_CSK, top+0.6), (0, top+0.6)], x, z)
def _ccw(pts):
    a = sum(pts[i][0]*pts[(i+1) % len(pts)][1]-pts[(i+1) % len(pts)][0]*pts[i][1] for i in range(len(pts)))
    return pts if a > 0 else pts[::-1]
def prism_xz(pts, y0, y1):     # polygon in (X,Z) extruded along Y (via rotate, no mirroring)
    q = _ccw([(x, -z) for x, z in pts])
    return mf.Manifold.extrude(mf.CrossSection([q]), y1-y0).rotate([-90, 0, 0]).translate([0, y0, 0])
def prism_xy(pts, z0, z1):     # polygon in (X,Y) extruded along Z
    return mf.Manifold.extrude(mf.CrossSection([_ccw(pts)]), z1-z0).translate([0, 0, z0])
def mirrorX(M): return M.mirror([1, 0, 0])

# ---- v4 tidy: the X-stretch left a flat band 0.6 mm (body) / 0.13 mm (lid) behind the end faces at |X| 18.5..26.5
#      (it came from the start of JCMK's corner round-over). Sweep the true end profile out to the corners, then
#      re-round the plan corners at R=2.5 and re-cut the SMA ports.
from shapely.geometry import box as sb
RR = 2.5
def rr_prism(cx, y0, y1):
    p = sb(cx-27.55+RR, -37.93+RR, cx+27.55-RR, 37.93-RR).buffer(RR, resolution=24)
    return prism_xz(list(p.exterior.coords)[:-1], y0, y1)
def end_fill(M, cx, xprof, zcut, x_keep):
    tm = from_mf(M); s = tm.section(plane_origin=[cx+xprof, 0, 0], plane_normal=[1, 0, 0])
    polys = [Polygon(p[:, [2, 1]]) for p in s.discrete if len(p) > 3]          # (Z, Y)
    reg = None
    for p in sorted(polys, key=lambda q: -q.area): reg = p if reg is None else reg.symmetric_difference(p)
    reg = reg.intersection(sb(zcut, -20, 60, 30))
    gs = list(reg.geoms) if hasattr(reg, 'geoms') else [reg]
    out = []
    for zs in (1, -1):
        for g in gs:
            if g.area < 0.05: continue
            rings = [np.array(g.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in g.interiors]
            cr = [[(float(-zs*a), float(b)) for a, b in r] for r in rings]
            cr = [_ccw(cr[0])]+[_ccw(h)[::-1] for h in cr[1:]]          # Positive fill: outer CCW, holes CW
            cs = mf.CrossSection(cr)
            slab = mf.Manifold.extrude(cs, 60.0).rotate([0, 90, 0]).translate([cx-30.0, 0, 0])   # (u=-Z,v=Y,h) -> X=h
            out.append(slab)
    fill = mf.Manifold.batch_boolean(out, mf.OpType.Add)
    keep = box(cx+x_keep, cx+40, -20, 30, -50, 50) + box(cx-40, cx-x_keep, -20, 30, -50, 50)
    return ((M + (fill ^ keep)) ^ rr_prism(cx, -20, 30))

# ======================= TOP (lid) =======================
topm = trimesh.load('orig/MarauderMiniv3-Top.stl'); T0 = to_mf(topm)
def sd_poly(y):
    s = topm.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    for pts in s.discrete:
        p = Polygon(pts[:, [0, 2]]); b = p.bounds
        if 5.0 < b[1] < 6.5 and b[3] < 15.5 and 80 < p.area < 200: return p
def xz_extrude(poly, y0, h):
    ex = trimesh.creation.extrude_polygon(poly, height=h)
    ex = trimesh.Trimesh(vertices=ex.vertices[:, [0, 2, 1]], faces=ex.faces[:, ::-1], process=True)
    ex.apply_translation([0, y0, 0]); return to_mf(ex)
T1 = T0 + xz_extrude(sd_poly(3.59).buffer(0.02, join_style=2), 0.0, 3.6)       # SD triangle infilled (v1..v3)
SX, SZ = 16.61, 34.39                                                            # old PCB-hole screw spots: filled
T1 = mf.Manifold.batch_boolean([T1]+[csink_m2(CXT+sx*SX, sz*SZ, over=0.15) ^ box(-100, 100, 0, 3.6, -100, 100)
                                      for sx in (1, -1) for sz in (1, -1)], mf.OpType.Add)
T2 = stretchX(T1, CXT, XT, D)
T3 = T2 - mf.Manifold.batch_boolean([csink_m3(CXT+sx*NSX, sz*NSZ) for sx in (1, -1) for sz in (1, -1)], mf.OpType.Add)
T3 = T3 - xz_extrude(sd_poly(0.0), -0.1, 2.5)                                    # relief over the SD-triangle area (v2)
# v4 bays: inside ZB0..ZB1 the lid edge returns to JCMK's original edge (incl. its SD + switch tabs)
for sgn in (1, -1):
    xa, xb = (CXT+XT, CXT+40) if sgn > 0 else (CXT-40, CXT-XT)
    T3 = (T3 - box(xa, xb, -3, 5, ZB0, ZB1)) + (T0 ^ box(xa, xb, -3, 5, ZB0, ZB1))
# chamfer the 4 vertical edges of the lid bite
def mouth_chamfer(xo, sgn, z_edge, zdir, y0, y1):
    # 45 deg chamfer of size CH on the vertical edge at (xo, z_edge); zdir = direction (+1/-1 in Z) of the material
    P1 = (xo+sgn*(-CH-0.5), z_edge+zdir*(-0.5)); P2 = (xo+sgn*0.5, z_edge+zdir*(CH+0.5)); P3 = (xo+sgn*0.5, z_edge-zdir*0.5)
    return prism_xz([P1, P2, P3], y0, y1)
# lid outer half-width after stretch = 20.15+7.4 = 27.55
lid_ch = []
for sgn in (1, -1):
    xo = CXT+sgn*27.55
    lid_ch += [mouth_chamfer(xo, sgn, ZB0, -1, -3, 5), mouth_chamfer(xo, sgn, ZB1, 1, -3, 5)]
T4 = T3 - mf.Manifold.batch_boolean(lid_ch, mf.OpType.Add)
T4 = end_fill(T4, CXT, 12.0, 37.0, 16.5)
topn = from_mf(T4); topn.export(f'{OUT}/MarauderMiniv3-Top-3000mAh-v4.stl')

# ======================= BOTTOM (body) =======================
bm = trimesh.load('orig/MarauderMiniv3-Bottom.stl'); B0 = to_mf(bm)
x0 = 13.1; zr = (-38, -31.5)                       # fill the two ORIGINAL antenna pockets (X=+-7.6)
slab = B0 ^ box(x0, x0+EPS, -5, 20, *zr); sc = (12.9-2.0)/EPS
blankR = slab.transform(np.array([[sc, 0, 0, 2.0-x0*sc], [0, 1, 0, 0], [0, 0, 1, 0]]))
VR = blankR-(B0 ^ box(2.0, 12.9, -5, 20, *zr))
slabL = B0 ^ box(-x0-EPS, -x0, -5, 20, *zr)
blankL = slabL.transform(np.array([[sc, 0, 0, -2.0+x0*sc], [0, 1, 0, 0], [0, 0, 1, 0]]))
VL = blankL-(B0 ^ box(-12.9, -2.0, -5, 20, *zr))
B1 = B0+VR+VL
B2 = stretchX(B1, 0.0, XB, D)
def port(x):                                       # JCMK bore / recess / hex nut pocket
    rec = mf.Manifold.cylinder(1.5, 4.4, 4.4, 64).translate([x, AY, -38.03])
    bore = mf.Manifold.cylinder(3.0, 3.3, 3.3, 64).translate([x, AY, -36.6])
    hexp = mf.Manifold.cylinder(2.35, 4.85, 4.85, 6).translate([x, AY, -33.85])
    return rec+bore+hexp
oldp = [cyl(0.95, 1.4, 11.0, sx*PX, sz*PZ) for sx in (1, -1) for sz in (1, -1)]   # fill old M2 pilots to pad top
B3 = mf.Manifold.batch_boolean([B2]+oldp, mf.OpType.Add) - port(AX) - port(-AX)
B4 = stretchY(B3, -0.25, DEEP)
floor = -0.5-DEEP; INNER = 18.9+D
ribs = []                                          # battery end stops (floor ribs), moved with the pack
for z0, z1 in ((BAT_Z0-0.45-1.2, BAT_Z0-0.45), (BAT_Z1+0.45, BAT_Z1+0.45+1.2)):
    for sx in (1, -1):
        xa, xb = (14.0, INNER+0.3) if sx > 0 else (-INNER-0.3, -14.0)
        ribs.append(box(xa, xb, floor-0.2, floor+5.0, z0, z1))
B5 = mf.Manifold.batch_boolean([B4]+ribs, mf.OpType.Add)
# outline envelope (to keep added solids inside the outer skin)
sec = from_mf(B5).section(plane_origin=[0, 11.5, 0], plane_normal=[0, 1, 0])
pts = np.vstack([p[:, [0, 2]] for p in sec.discrete])
hull = MultiPoint(pts).convex_hull
def env(buf, y0, y1):
    e = trimesh.creation.extrude_polygon(hull.buffer(buf), height=y1-y0)
    e = trimesh.Trimesh(vertices=e.vertices[:, [0, 2, 1]], faces=e.faces[:, ::-1], process=True); e.apply_translation([0, y0, 0])
    return to_mf(e)
ENV = env(-0.7, 10.0, 13.0); ENVF = env(-0.05, floor-2, 13.0)
# PCB locating towers at the corners (faces at X=+-19.35) + v8-size screw columns, floor to seam
add = []
for sx in (1, -1):
    for sz in (1, -1):
        xa, xb = (PCB_X, 27.0) if sx > 0 else (-27.0, -PCB_X)
        za, zb = (29.8, 37.4) if sz > 0 else (-37.4, -29.8)
        add.append(box(xa, xb, 10.9, 12.55, za, zb) ^ ENV)
        add.append(cyl(COL_R, floor-0.5, 12.55, sx*NSX, sz*NSZ) ^ ENVF)
pegs = [cyl(PEG_R, 10.9, PEG_TOP, sx*PX, sz*PZ, 32) for sx in (1, -1) for sz in (1, -1)]
B6 = mf.Manifold.batch_boolean([B5]+add+pegs, mf.OpType.Add)
B6 = B6 - mf.Manifold.batch_boolean([cyl(M3_PILOT, HOLE_BOT, 12.8, sx*NSX, sz*NSZ) for sx in (1, -1) for sz in (1, -1)], mf.OpType.Add)
B6 = B6 - mf.Manifold.batch_boolean([revolve_y([(0, 12.0), (M3_PILOT, 12.0), (M3_PILOT+0.4, 12.6), (0, 12.6)], sx*NSX, sz*NSZ)
                                     for sx in (1, -1) for sz in (1, -1)], mf.OpType.Add)        # 0.4 mm lead-in
# ---- v4 service bays (both sides). Inside ZB0..ZB1 the wall above the bay floor IS JCMK's original wall.
OW = 20.15                                          # JCMK outer half width
for sgn in (1, -1):
    def bx(a, b, y0, y1, z0, z1):                 # box given |X| range a..b on side sgn
        return box(a, b, y0, y1, z0, z1) if sgn > 0 else box(-b, -a, y0, y1, z0, z1)
    B6 = B6 - bx(OW, 30, BAY_FLOOR, 20, ZB0, ZB1)                                  # open the bay
    floor_plate = bx(PCB_X-0.05, 27.55, BAY_UNDER, BAY_FLOOR, ZB0-ENDW, ZB1+ENDW)
    end_walls = [bx(PCB_X-0.05, 27.55, BAY_UNDER, 12.55, ZB0-ENDW, ZB0), bx(PCB_X-0.05, 27.55, BAY_UNDER, 12.55, ZB1, ZB1+ENDW)]
    jcmk_wall = B0 ^ bx(17.0, OW+0.01, BAY_UNDER, 12.56, ZB0, ZB1)                   # original wall, notches, holes
    B6 = mf.Manifold.batch_boolean([B6, floor_plate ^ ENVF]+[w ^ ENVF for w in end_walls]+[jcmk_wall], mf.OpType.Add)
    # chamfer the bay mouth (vertical edges) and give the card a 0.8 mm lead-in on the floor lip
    xo = sgn*27.55
    chs = [mouth_chamfer(xo, sgn, ZB0, -1, BAY_FLOOR-0.01, 13.0), mouth_chamfer(xo, sgn, ZB1, 1, BAY_FLOOR-0.01, 13.0)]
    lip = prism_xy([(sgn*(27.55+0.5), BAY_FLOOR+0.5), (sgn*(27.55-0.8-0.5), BAY_FLOOR+0.5), (sgn*(27.55+0.5), BAY_FLOOR-0.8-0.5)], ZB0, ZB1)
    B6 = B6 - mf.Manifold.batch_boolean(chs+[lip], mf.OpType.Add)

B6 = end_fill(B6, 0.0, 12.0, 36.0, 16.5) - port(AX) - port(-AX)
botn = from_mf(B6); botn.export(f'{OUT}/MarauderMiniv3-Bottom-3000mAh-v4.stl')
for n, m in [('Top', topn), ('Bottom', botn)]:
    print(n, 'watertight', m.is_watertight, 'winding', m.is_winding_consistent, 'vol', round(m.volume, 1),
          'bounds', np.round(m.bounds, 2).tolist(), 'bodies', len(m.split(only_watertight=False)))
