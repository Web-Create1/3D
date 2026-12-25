"""v5: Marauder Mini v3 case for the JCMK 3000 mAh pack -- v4 look, fixes from the v4 final check.
Built from JCMK's MarauderMiniv3-Top/Bottom.stl (justcallmekoko/ESP32Marauder, mechanical/Marauder Mini v3).
Coordinates: X width, Y thickness (up), Z length (+Z = USB-C end, -Z = antenna end = top of the device).
v5 changes vs v4:
  * battery sits 3.8 mm lower (case 3.8 mm deeper); side bays are longer (Z -20..27) and their floors drop from Y 9.0
    to Y 3.8 so a fingertip reaches the microSD card and the power switch (no tool)
  * bay floors span between the battery end walls (printed as a bridge, no supports)
  * solid SMA port bosses (the 0.2 mm slits under the bores made floating islands); teardrop bore/recess tops
  * lid switch tab squared off (the stock chamfer ended in a 0.23 mm sliver)
  * printed screws: P4.8 x 1.8 thread (90 deg), modelled internal threads in the 4 corner columns, countersunk heads
  * "LAPUTA" debossed across the top of the back panel (reads correctly from behind)
"""
import sys, os; sys.path.insert(0, "/home/claude/scripts"); os.chdir("/home/claude/work")
from mf import *
import trimesh, numpy as np
from shapely.geometry import Polygon, MultiPoint, LineString, Point, box as sb
from shapely.ops import unary_union
OUT = 'out7'; os.makedirs(OUT, exist_ok=True)

# ---------------- parameters (mm) ----------------
D, DEEP = 7.4, 6.8            # growth per side (outer 55.1 wide, same as v4) / extra depth (v4: 3.0)
XB, XT, EPS = 18.5, 17.5, 0.05
PCB_X = 19.35                 # JCMK PCB pocket half width
AX, AY = 14.0, 4.8            # SMA bulkheads (WiFi + GPS), same as v3/v4
BAT_Z0, BAT_Z1 = -22.2, 28.8  # 51 mm pack (same as v4)
FLOOR = -0.5-DEEP             # inner floor (battery bottom)  -7.3
BAT_Y0, BAT_Y1 = FLOOR, FLOOR+10.0
YF, FT = 3.8, 0.8             # bay floor top / thickness (underside 3.0, battery top 2.7)
ZB0, ZB1 = -20.0, 27.0        # open bay span (v4: -13..21.5)
ENDW = 1.6
ZA0, ZA1 = BAT_Z0-0.45-1.2, BAT_Z1+0.45+1.2   # bay-floor bridge anchors = battery end walls
CH = 1.0
CXT = 40.3                    # lid file X centre
PEG_R, PEG_TOP = 0.95, 12.2
PX, PZ = 16.51, 34.29
OW = 20.15
# printed screws: "P4.8x1.8" -- 90 deg thread, crest/root flats 0.2, depth 0.7
NSX, NSZ = 22.9, 33.3
PITCH, R_MAJ, R_MIN, NUT_OFF = 1.8, 2.4, 1.7, 0.25
COL_R = 3.9
L_SCREW = 14.0
Y_HT = 16.15-0.2              # seated head top (0.2 below the faceplate)
HEAD_R, HEAD_CYL = 3.2, 0.3   # head 6.4 dia, 0.3 cylinder + 90 deg cone down to the 4.8 major
LID_CB_R, LID_CLR_R, CONE_GAP = 3.3, 2.65, 0.05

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
def revolve_y(prof, x, z, seg=96):
    return mf.Manifold.revolve(mf.CrossSection([prof]), seg).rotate([-90, 0, 0]).translate([x, 0, z])
def csink_m2(x, z, over=0.0):   # JCMK original lid hole profile (for filling the old holes)
    return revolve_y([(0, -0.5), (1.2+over, -0.5), (1.2+over, 1.5), (1.75+over, 2.5), (1.75+over, 4.2), (0, 4.2)], x, z)
def _ccw(pts):
    a = sum(pts[i][0]*pts[(i+1) % len(pts)][1]-pts[(i+1) % len(pts)][0]*pts[i][1] for i in range(len(pts)))
    return pts if a > 0 else pts[::-1]
def prism_xz(pts, y0, y1):
    q = _ccw([(x, -z) for x, z in pts])
    return mf.Manifold.extrude(mf.CrossSection([q]), y1-y0).rotate([-90, 0, 0]).translate([0, y0, 0])
def prism_xz_shapely(geom, y0, y1):   # shapely (X,Z) polygons with holes, extruded along Y
    out = []
    for g in (geom.geoms if hasattr(geom, 'geoms') else [geom]):
        rings = [_ccw([(x, -z) for x, z in list(g.exterior.coords)[:-1]])]
        rings += [_ccw([(x, -z) for x, z in list(i.coords)[:-1]])[::-1] for i in g.interiors]
        out.append(mf.Manifold.extrude(mf.CrossSection(rings), y1-y0).rotate([-90, 0, 0]).translate([0, y0, 0]))
    return mf.Manifold.batch_boolean(out, mf.OpType.Add)
def prism_xy(pts, z0, z1):
    return mf.Manifold.extrude(mf.CrossSection([_ccw(pts)]), z1-z0).translate([0, 0, z0])
def prism_xy_shapely(g, z0, z1):
    return mf.Manifold.extrude(mf.CrossSection([_ccw(list(g.exterior.coords)[:-1])]), z1-z0).translate([0, 0, z0])

RR = 2.5
def rr_prism(cx, y0, y1):
    p = sb(cx-27.55+RR, -37.93+RR, cx+27.55-RR, 37.93-RR).buffer(RR, resolution=24)
    return prism_xz(list(p.exterior.coords)[:-1], y0, y1)
def end_fill(M, cx, xprof, zcut, x_keep):
    tm = from_mf(M); s = tm.section(plane_origin=[cx+xprof, 0, 0], plane_normal=[1, 0, 0])
    polys = [Polygon(p[:, [2, 1]]) for p in s.discrete if len(p) > 3]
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
            cr = [_ccw(cr[0])]+[_ccw(h)[::-1] for h in cr[1:]]
            out.append(mf.Manifold.extrude(mf.CrossSection(cr), 60.0).rotate([0, 90, 0]).translate([cx-30.0, 0, 0]))
    fill = mf.Manifold.batch_boolean(out, mf.OpType.Add)
    keep = box(cx+x_keep, cx+40, -20, 30, -50, 50) + box(cx-40, cx-x_keep, -20, 30, -50, 50)
    return ((M + (fill ^ keep)) ^ rr_prism(cx, -20, 30))

# ---------------- printed thread (radial height field, right-handed, axis = design Y) ----------------
def tprof(u, off):
    s = u*PITCH; rM, rm = R_MAJ+off, R_MIN+off
    return np.select([s < 0.2, s < 0.9, s < 1.1], [rM, rM-(s-0.2), rm], rm+(s-1.1))
def thread_solid(cx, cz, y0, y1, off, dy=0.03, nphi=96):
    ny = int(np.ceil((y1-y0)/dy))+1; ys = np.linspace(y0, y1, ny)
    ph = 2*np.pi*np.arange(nphi)/nphi
    U = ((ys[None, :]-PITCH*ph[:, None]/(2*np.pi))/PITCH) % 1.0       # right-handed in (X, -Z, Y)
    R = tprof(U, off)
    V = np.zeros((nphi, ny, 3)); V[..., 0] = cx+R*np.cos(ph)[:, None]; V[..., 1] = ys[None, :]; V[..., 2] = cz-R*np.sin(ph)[:, None]
    V = V.reshape(-1, 3); bot = len(V); top = bot+1
    V = np.vstack([V, [[cx, y0, cz], [cx, y1, cz]]])
    idx = lambda i, j: (i % nphi)*ny+j
    F = []
    for i in range(nphi):
        for j in range(ny-1):
            a, b, c, d = idx(i, j), idx(i+1, j), idx(i+1, j+1), idx(i, j+1)
            F += [(a, b, c), (a, c, d)]
        F += [(bot, idx(i+1, 0), idx(i, 0)), (top, idx(i, ny-1), idx(i+1, ny-1))]
    m = trimesh.Trimesh(V, np.array(F), process=True)
    if m.volume < 0: m.invert()
    return to_mf(m)
def screw_seated(x, z):
    tip = Y_HT-L_SCREW
    th = thread_solid(x, z, tip, Y_HT-HEAD_CYL-0.9, 0.0)
    head = revolve_y([(0, Y_HT-HEAD_CYL-(HEAD_R-R_MAJ)-0.01), (R_MAJ-0.01, Y_HT-HEAD_CYL-(HEAD_R-R_MAJ)-0.01), (HEAD_R, Y_HT-HEAD_CYL),
                      (HEAD_R, Y_HT), (0, Y_HT)], x, z)
    core = cyl(R_MIN+0.02, tip, Y_HT-0.5, x, z, 48)
    s = th+head+core
    s = s ^ revolve_y([(0, tip), (1.5, tip), (R_MAJ+0.1, tip+R_MAJ+0.1-1.5), (R_MAJ+0.1, tip+2.0), (6.0, tip+2.0),
                       (6.0, Y_HT+1), (0, Y_HT+1)], x, z)   # 45 deg lead chamfer at the tip only
    slot = box(x-4, x+4, Y_HT-1.3, Y_HT+1, z-0.6, z+0.6) + box(x-0.6, x+0.6, Y_HT-1.3, Y_HT+1, z-4, z+4)              # cross slot 1.2 x 1.3
    return s-slot
def nut_cutter(x, z):
    tip = Y_HT-L_SCREW
    th = thread_solid(x, z, tip-0.6, 13.2, NUT_OFF)
    core = cyl(R_MIN+NUT_OFF, tip-1.0, 13.2, x, z, 64)
    lead = revolve_y([(0, 12.05), (R_MAJ+NUT_OFF, 12.05), (R_MAJ+NUT_OFF+0.5, 12.56), (R_MAJ+NUT_OFF+0.5, 13.2), (0, 13.2)], x, z)
    return th+core+lead
def lid_cutter(x, z):          # lid-local Y (face at 3.6): counterbore 6.6, 90 deg seat matching the head cone, 5.3 clearance
    yh = Y_HT-12.55; yc = yh-HEAD_CYL
    rc = HEAD_R+CONE_GAP
    return revolve_y([(0, -0.6), (LID_CLR_R, -0.6), (LID_CLR_R, yc-(rc-LID_CLR_R)), (rc, yc), (LID_CB_R, yc), (LID_CB_R, 4.2), (0, 4.2)], x, z)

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
T1 = T0 + xz_extrude(sd_poly(3.59).buffer(0.02, join_style=2), 0.0, 3.6)
SX, SZ = 16.61, 34.39
T1 = mf.Manifold.batch_boolean([T1]+[csink_m2(CXT+sx*SX, sz*SZ, over=0.15) ^ box(-100, 100, 0, 3.6, -100, 100)
                                      for sx in (1, -1) for sz in (1, -1)], mf.OpType.Add)
T2 = stretchX(T1, CXT, XT, D)
T3 = T2 - mf.Manifold.batch_boolean([lid_cutter(CXT+sx*NSX, sz*NSZ) for sx in (1, -1) for sz in (1, -1)], mf.OpType.Add)
T3 = T3 - xz_extrude(sd_poly(0.0), -0.1, 2.5)
for sgn in (1, -1):
    xa, xb = (CXT+XT, CXT+40) if sgn > 0 else (CXT-40, CXT-XT)
    T3 = (T3 - box(xa, xb, -3, 5, ZB0, ZB1)) + (T0 ^ box(xa, xb, -3, 5, ZB0, ZB1))
# v5: switch tab squared off (lid-local X 20.15..21.08 = design X -20.15..-19.22), 1.2 deep, 0.93 wide
T3 = (T3 - box(20.0, 21.2, -1.8, 0.0, 14.7, 19.1)) + box(20.15, 21.08, -1.2, 0.05, 14.81, 19.01)
def mouth_chamfer(xo, sgn, z_edge, zdir, y0, y1):
    P1 = (xo+sgn*(-CH-0.5), z_edge+zdir*(-0.5)); P2 = (xo+sgn*0.5, z_edge+zdir*(CH+0.5)); P3 = (xo+sgn*0.5, z_edge-zdir*0.5)
    return prism_xz([P1, P2, P3], y0, y1)
lid_ch = []
for sgn in (1, -1):
    xo = CXT+sgn*27.55
    lid_ch += [mouth_chamfer(xo, sgn, ZB0, -1, -3, 5), mouth_chamfer(xo, sgn, ZB1, 1, -3, 5)]
T4 = T3 - mf.Manifold.batch_boolean(lid_ch, mf.OpType.Add)
T4 = end_fill(T4, CXT, 12.0, 37.0, 16.5)
topn = from_mf(T4); topn.export(f'{OUT}/MarauderMiniv3-Top-3000mAh-v5.stl')

# ======================= BOTTOM (body) =======================
bm = trimesh.load('orig/MarauderMiniv3-Bottom.stl'); B0 = to_mf(bm)
x0 = 13.1; zr = (-38, -31.5)
slab = B0 ^ box(x0, x0+EPS, -5, 20, *zr); sc = (12.9-2.0)/EPS
blankR = slab.transform(np.array([[sc, 0, 0, 2.0-x0*sc], [0, 1, 0, 0], [0, 0, 1, 0]]))
VR = blankR-(B0 ^ box(2.0, 12.9, -5, 20, *zr))
slabL = B0 ^ box(-x0-EPS, -x0, -5, 20, *zr)
blankL = slabL.transform(np.array([[sc, 0, 0, -2.0+x0*sc], [0, 1, 0, 0], [0, 0, 1, 0]]))
VL = blankL-(B0 ^ box(-12.9, -2.0, -5, 20, *zr))
B1 = B0+VR+VL
B2 = stretchX(B1, 0.0, XB, D)
oldp = [cyl(0.95, 1.4, 11.0, sx*PX, sz*PZ) for sx in (1, -1) for sz in (1, -1)]
B3 = mf.Manifold.batch_boolean([B2]+oldp, mf.OpType.Add)
B4 = stretchY(B3, -0.25, DEEP)
INNER = 18.9+D
ribs = []
for z0, z1 in ((ZA0, BAT_Z0-0.45), (BAT_Z1+0.45, ZA1)):
    for sx in (1, -1):
        xa, xb = (14.0, INNER+0.3) if sx > 0 else (-INNER-0.3, -14.0)
        ribs.append(box(xa, xb, FLOOR-0.2, FLOOR+5.0, z0, z1))
        xa, xb = (18.9, INNER+0.3) if sx > 0 else (-INNER-0.3, -18.9)
        ribs.append(box(xa, xb, FLOOR-0.2, YF-FT+0.01, z0, z1))          # v5: posts that carry the bay-floor bridge
B5 = mf.Manifold.batch_boolean([B4]+ribs, mf.OpType.Add)
sec = from_mf(B5).section(plane_origin=[0, 11.5, 0], plane_normal=[0, 1, 0])
pts = np.vstack([p[:, [0, 2]] for p in sec.discrete])
hull = MultiPoint(pts).convex_hull
def env(buf, y0, y1):
    e = trimesh.creation.extrude_polygon(hull.buffer(buf), height=y1-y0)
    e = trimesh.Trimesh(vertices=e.vertices[:, [0, 2, 1]], faces=e.faces[:, ::-1], process=True); e.apply_translation([0, y0, 0])
    return to_mf(e)
ENV = env(-0.7, 10.0, 13.0); ENVF = env(-0.05, FLOOR-3, 13.0)
add = []
for sx in (1, -1):
    for sz in (1, -1):
        xa, xb = (PCB_X, 27.0) if sx > 0 else (-27.0, -PCB_X)
        za, zb = (29.8, 37.4) if sz > 0 else (-37.4, -29.8)
        add.append(box(xa, xb, 10.9, 12.55, za, zb) ^ ENV)
        add.append(box(xa, xb, FLOOR, 10.95, za, zb) ^ ENVF)          # v5: corner blocks full height (no overhang under the towers)
        col = (cyl(COL_R, FLOOR-0.5, 12.55, sx*NSX, sz*NSZ) ^ ENVF) - box(-PCB_X, PCB_X, 10.6, 13, -50, 50)
        add.append(col)
pegs = [cyl(PEG_R, 10.9, PEG_TOP, sx*PX, sz*PZ, 32) for sx in (1, -1) for sz in (1, -1)]
B6 = mf.Manifold.batch_boolean([B5]+add+pegs, mf.OpType.Add)
# ---- service bays (both sides), v4 style, longer and with the floor at Y 4.0
for sgn in (1, -1):
    def bx(a, b, y0, y1, z0, z1):
        return box(a, b, y0, y1, z0, z1) if sgn > 0 else box(-b, -a, y0, y1, z0, z1)
    B6 = B6 - bx(OW, 30, YF, 20, ZB0, ZB1)
    floor_plate = bx(18.9, 27.55, YF-FT, YF, ZA0, ZA1)
    end_walls = [bx(PCB_X-0.05, 27.55, YF-FT, 12.55, ZB0-ENDW, ZB0), bx(PCB_X-0.05, 27.55, YF-FT, 12.55, ZB1, ZB1+ENDW)]
    jcmk_wall = (B0 ^ bx(17.0, OW+0.01, 7.0, 12.56, ZB0, ZB1)) + bx(18.9, OW, YF-0.01, 7.01, ZB0, ZB1)
    B6 = mf.Manifold.batch_boolean([B6, floor_plate ^ ENVF]+[w ^ ENVF for w in end_walls]+[jcmk_wall], mf.OpType.Add)
    xo = sgn*27.55
    chs = [mouth_chamfer(xo, sgn, ZB0, -1, YF-0.01, 13.0), mouth_chamfer(xo, sgn, ZB1, 1, YF-0.01, 13.0)]
    lip = prism_xy([(sgn*(27.55+0.5), YF+0.5), (sgn*(27.55-1.0-0.5), YF+0.5), (sgn*(27.55+0.5), YF-1.0-0.5)], ZB0, ZB1)
    B6 = B6 - mf.Manifold.batch_boolean(chs+[lip], mf.OpType.Add)
B6 = end_fill(B6, 0.0, 12.0, 36.0, 16.5)
# ---- v5: solid SMA bosses (no slits), then self-supporting ports
H3 = to_mf(from_mf(B6).convex_hull)
boss = [(box(sx*AX-5.6, sx*AX+5.6, FLOOR-1, 10.6, -39, -31.5) ^ H3) for sx in (1, -1)]
B6 = mf.Manifold.batch_boolean([B6]+boss, mf.OpType.Add)
def tear(r, cap):              # teardrop (45 deg roof) about (0,0), flat cap at height cap
    g = Point(0, 0).buffer(r, resolution=32).union(Polygon([(-r/np.sqrt(2), r/np.sqrt(2)), (0, r*np.sqrt(2)), (r/np.sqrt(2), r/np.sqrt(2)), (0, 0)]))
    return g.intersection(sb(-r-1, -r-1, r+1, cap))
def port(x):
    out = []
    for g, z0, ln in ((tear(4.4, 5.3), -38.03-1.0, 1.5+1.0), (tear(3.3, 9.0), -36.6, 3.0)):
        pts2 = [(px+x, py+AY) for px, py in list(g.exterior.coords)[:-1]]
        out.append(prism_xy(pts2, z0, z0+ln))
    out.append(mf.Manifold.cylinder(2.35, 4.85, 4.85, 6).translate([x, AY, -33.85]))
    return mf.Manifold.batch_boolean(out, mf.OpType.Add)
B6 = B6 - port(AX) - port(-AX)
# ---- printed-screw threads in the columns
NUTS = mf.Manifold.batch_boolean([nut_cutter(sx*NSX, sz*NSZ) for sx in (1, -1) for sz in (1, -1)], mf.OpType.Add)
B6 = B6 - NUTS
# ---- LAPUTA, fine monoline letters debossed 0.6 into the back panel near the antenna (top) end
def letters():
    W, H, G = 5.6, 7.0, 3.0
    def arc(cx, cy, r, a0, a1, n=24): return [(cx+r*np.cos(a), cy+r*np.sin(a)) for a in np.linspace(a0, a1, n)]
    A = [[(0, 0), (W/2, H), (W, 0)], [(W/2*2.4/H, 2.4), (W-W/2*2.4/H, 2.4)]]
    L = [[(0, H), (0, 0), (W, 0)]]
    bw = 1.9
    Pp = [[(0, 0), (0, H), (W-bw, H)]+arc(W-bw, H-bw, bw, np.pi/2, -np.pi/2)+[(0, H-2*bw)]]
    U = [[(0, H), (0, W/2)]+arc(W/2, W/2, W/2, np.pi, 2*np.pi)+[(W, H)]]
    Tt = [[(0, H), (W, H)], [(W/2, H), (W/2, 0)]]
    geo = []
    for k, strokes in enumerate([L, A, Pp, U, Tt, A]):
        ox = k*(W+G)
        for s in strokes: geo.append(LineString([(x+ox, y) for x, y in s]).buffer(0.4, resolution=12))
    g = unary_union(geo); b = g.bounds
    return g, b
g, b = letters()
TW, TH = b[2]-b[0], b[3]-b[1]
ZC = -31.0
def tomodel(x, y):             # reading-right -> -X, reading-up -> -Z (seen from behind, device antenna end up)
    return (-(x-(b[0]+b[2])/2), ZC-(y-(b[1]+b[3])/2))
from shapely.affinity import affine_transform
gm = affine_transform(g, [-1, 0, 0, -1, (b[0]+b[2])/2, ZC+(b[1]+b[3])/2])
BOT = from_mf(B6).bounds[0, 1]
B6 = B6 - prism_xz_shapely(gm, BOT-1.0, BOT+0.6)
botn = from_mf(B6); botn.export(f'{OUT}/MarauderMiniv3-Bottom-3000mAh-v5.stl')
print('LAPUTA text', round(TW, 2), 'x', round(TH, 2), 'mm, bounds (X,Z)', np.round(gm.bounds, 2).tolist())

# ======================= SCREWS =======================
S = screw_seated(NSX, NSZ)
sm = from_mf(S)
sm.apply_translation([-NSX, 0, -NSZ])
sm.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]))   # Rx(-90): head down, no mirroring
sm.apply_translation([0, 0, -sm.bounds[0, 2]])
sm.export(f'{OUT}/MarauderMiniv3-Screw-P4.8x1.8x14-v5.stl')
plate = []
for i in range(6):
    c = sm.copy(); c.apply_translation([(i % 3)*14.0, (i//3)*14.0, 0]); plate.append(c)
trimesh.util.concatenate(plate).export(f'{OUT}/MarauderMiniv3-Screws-x6-v5.stl')
for n, m in [('Top', topn), ('Bottom', botn), ('Screw', sm)]:
    print(n, 'watertight', m.is_watertight, 'winding', m.is_winding_consistent, 'vol', round(m.volume, 1),
          'bounds', np.round(m.bounds, 2).tolist(), 'bodies', len(m.split(only_watertight=False)))
