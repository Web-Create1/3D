"""v5-finger-bays-abs build: edits the v4 STLs (the JCMK originals are not needed).
Design frame: X width, Y up (lid on top), Z length (+Z = USB-C end). Lid file is centred at X=40.3; design = file + (-40.3, +12.55, 0).

What v5 changes, and why
 1. Fingertip access (no pen): the battery drops D5 = 3.7 mm (the body is stretched at Y=-2.0, where its section is constant),
    so the left bay floor can sit at Y 4.5 instead of 9.0. The bay also runs to Z 26 (was 21.5) so a 15 mm wide fingertip
    fits beside the power switch, and its outer edges get 1 mm chamfers.
 2. SMA ports: the 0.28 mm slit between the two v4 fill blocks is filled, and the counterbore, bore and nut pocket get
    45 deg roofs (capped at Y 10.4), so nothing starts in mid-air.
 3. Lid: the SD and switch tabs are removed (the switch tab was the < 0.4 mm wall) and the lid stops at JCMK's edge over the bay.
 4. Strength: the PCB-edge rails in both bays are 1.25 mm (3 perimeters, were 0.8), the side-wall top rims are 1.3 mm (were 0.8), screw columns get 1.2 mm base fillets,
    and the floor meets the walls with chamfers (0.35 mm beside the pack, 0.75 mm beyond it, 1.5 mm on the end walls).
Run from anywhere:  python3 scripts/build7.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import numpy as np, trimesh, manifold3d as mf
from mf import to_mf, from_mf, box
from lib import secpoly
from shapely.geometry import box as sbox

V4 = os.path.join(ROOT, 'versions', 'v4-sd-bays-m3')
OUT = os.path.join(ROOT, 'versions', 'v5-finger-bays-abs'); os.makedirs(OUT, exist_ok=True)
B4 = trimesh.load(os.path.join(V4, 'MarauderMiniv3-Bottom-3000mAh-v4.stl'))
T4 = trimesh.load(os.path.join(V4, 'MarauderMiniv3-Top-3000mAh-v4.stl'))
CXT = 40.3; SEAM = 12.55

# ---------------- parameters ----------------
D5, Y0S = 3.7, -2.0                 # battery drop, stretch plane (body section is constant for Y -3.4..-0.5)
BAT_TOP = 6.5 - D5                  # 2.8   battery now Y -7.2..2.8
YP0 = BAT_TOP + 0.5                 # 3.3   bay floor underside (0.5 mm over the pack)
YF = YP0 + 1.2                      # 4.5   bay floor top (1.2 mm = 6 layers)
ZB0, ZB1O, ZB1N, ENDW = -13.0, 21.5, 26.0, 1.6
XIN = -19.3                         # bay inner edge (PCB edge 19.35 - 0.05)
RAIL_X0, RAIL_X1 = -20.55, -19.40   # 1.15..1.25 mm rail = 3 perimeters, 0.05 clear of the PCB edge
FLOOR_TOP = -3.5 - D5               # -7.2
AX, AY = 14.0, 4.8                  # SMA ports
NSX, NSZ, COL_R = 22.9, 33.0, 3.6
BAT_Z0, BAT_Z1 = -22.2, 28.8
IN_X, IN_Z = 26.25, 36.63           # cavity inner faces (1.3 mm walls)

def stretchY(M, y0, d, eps=0.05):
    lo = M ^ box(-200, 200, -100, y0, -200, 200); hi = M ^ box(-200, 200, y0, 100, -200, 200)
    sl = M ^ box(-200, 200, y0-eps, y0, -200, 200); s = d/eps
    slab = sl.transform(np.array([[1, 0, 0, 0], [0, s, 0, y0*(1-s)], [0, 0, 1, 0]]))
    return mf.Manifold.batch_boolean([lo.translate([0, -d, 0]), hi, slab.translate([0, 0, 0])], mf.OpType.Add)

def _cs(pts):
    """CrossSection from one polygon, made counter-clockwise (manifold uses the Positive fill rule)"""
    p = np.asarray(pts, float); a = 0.5*np.sum(p[:, 0]*np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1)*p[:, 1])
    return mf.CrossSection(p if a > 0 else p[::-1])

def prism_xy(pts, z0, z1):
    """polygon in the XY plane, extruded along Z from z0 to z1"""
    return mf.Manifold.extrude(_cs(pts), z1-z0).translate([0, 0, z0])

def prism_zy(pts_zy, x0, x1):
    """polygon given as (z, y) points, extruded along X from x0 to x1"""
    m = mf.Manifold.extrude(_cs([(-z, y) for z, y in pts_zy]), x1-x0).rotate([0, 90, 0])   # drawn at x=-z, Ry(90): x'=z, z'=-x
    return m.translate([x0, 0, 0])

def prism_xz(pts_xz, y0, y1):
    """polygon given as (x, z) points, extruded along Y from y0 to y1"""
    m = mf.Manifold.extrude(_cs(pts_xz), y1-y0).rotate([90, 0, 0])                         # Rx(90): y'=-z, z'=y
    return m.translate([0, y1, 0])

def cone_y(r0, r1, y0, h, x, z, seg=64):
    return mf.Manifold.cylinder(h, r0, r1, seg).rotate([-90, 0, 0]).translate([x, y0, z])

# ---------------- body ----------------
B = to_mf(B4)
B = stretchY(B, Y0S, D5)

# (1) left bay, rebuilt lower and longer
rail_z = []
sec = secpoly(B4, 1, 10.5, 0, 2).intersection(sbox(-20.3, ZB0+0.05, -19.2, ZB1O-0.05))
for g in (list(sec.geoms) if hasattr(sec, 'geoms') else [sec]):
    if g.area > 0.3 and g.bounds[1] < ZB1O - 3.0:     # the stub at the old +Z end wall (Z 19.1..21.5) is dropped: it sat by the switch
        rail_z.append((round(g.bounds[1], 2), round(g.bounds[3], 2)))
rail_z.sort()
rail_z[0] = (ZB0-0.01, rail_z[0][1])                         # first rail piece joins the -Z end wall
ledge_z = []                                                  # v4's 0.47 mm ledges under the PCB edge (top at Y 11.0)
sec = secpoly(B4, 1, 10.5, 0, 2).intersection(sbox(-19.32, ZB0-ENDW, -18.85, ZB1O+ENDW))
for g in (list(sec.geoms) if hasattr(sec, 'geoms') else [sec]):
    if g.area > 0.1 and g.bounds[1] < ZB1O - 3.0:
        ledge_z.append((round(g.bounds[1], 2), round(g.bounds[3], 2)))
B = B - box(-40, XIN, YP0, 40, ZB0-ENDW, ZB1N+ENDW)          # old floor, lip, end walls, rail, side wall above YP0
B = B - box(-40, -18.8, YP0, 11.0, ZB0-ENDW, ZB1N+ENDW)      # and v4's floor/lip strip just inboard of the PCB edge
B = B + box(-27.55, XIN, YP0, YF, ZB0-ENDW, ZB1N+ENDW)       # new floor plate
B = B + box(-27.55, XIN, YP0, SEAM, ZB0-ENDW, ZB0+0.01)      # end walls
B = B + box(-27.55, XIN, YP0, SEAM, ZB1N-0.01, ZB1N+ENDW)
for z0, z1 in rail_z:
    B = B + box(RAIL_X0, RAIL_X1, YP0, SEAM, z0, z1)
for z0, z1 in ledge_z:                                        # ledges rebuilt from the new floor up to the PCB underside
    B = B + box(RAIL_X1-0.05, -18.85, YP0, 11.0, max(z0, ZB0-ENDW), z1)
# 1 mm chamfers on the bay's outer edges (finger contact): the floor's outer edge and the two end walls' outer edges
B = B - prism_xy([(-27.6, YF+0.01), (-27.6, YF-1.0), (-26.55, YF+0.01)], ZB0-0.01, ZB1N+0.01)
for zc, sgn in ((ZB0, -1), (ZB1N, +1)):     # vertical edge at (X=-27.55, Z=zc); the end wall lies on the side sgn
    B = B - prism_xz([(-27.6, zc - sgn*0.01), (-26.55, zc - sgn*0.01), (-27.6, zc + sgn*1.0)], YF-0.5, SEAM+0.5)

# (2) SMA ports: fill the v4 slit, then re-cut each port with 45 deg roofs capped at Y 10.4
def port_with_roofs(x):
    ytop = 10.4
    holes = []
    for r, z0, z1, seg in ((4.4, -38.2, -36.53, 64), (3.3, -36.6, -33.6, 64), (4.85, -33.85, -31.5, 6)):
        holes.append(mf.Manifold.cylinder(z1-z0, r, r, seg).translate([x, AY, z0]))
        if seg == 6:   # hex, flat top at AY + 0.866 r, corners at x +- r/2
            yb, hw = AY + 0.866*r - 0.05, r/2 + 0.05
            apex = yb + hw
        else:          # circle: 45 deg tangent lines meet at AY + r*sqrt(2)
            yb = AY + r/np.sqrt(2) - 0.05; hw = r/np.sqrt(2) + 0.05; apex = yb + hw
        yc = min(apex, ytop); half = hw - (yc - yb)
        pts = [(x-hw, yb), (x+hw, yb), (x+half, yc), (x-half, yc)]
        holes.append(prism_xy(pts, z0, z1))
    return mf.Manifold.batch_boolean(holes, mf.OpType.Add)
for sx in (1, -1):
    B = B + box(min(sx*13.5, sx*13.95), max(sx*13.5, sx*13.95), 1.5, 10.0, -37.1, -31.63)
    B = B - port_with_roofs(sx*AX)

# (3) screw columns: 1.2 mm base fillets (cone 4.8 -> 3.6), kept inside the cavity and clear of the battery
keep_in = box(-IN_X, IN_X, FLOOR_TOP-0.01, SEAM, -IN_Z, IN_Z) - box(-26.0, 26.0, FLOOR_TOP-1, BAT_TOP+0.5, BAT_Z0-0.45, BAT_Z1+0.45)
fil = [cone_y(COL_R+1.2, COL_R, FLOOR_TOP-0.01, 1.21, sx*NSX, sz*NSZ) for sx in (1, -1) for sz in (1, -1)]
B = B + (mf.Manifold.batch_boolean(fil, mf.OpType.Add) ^ keep_in)

# (4) floor-to-wall chamfers inside the cavity (stress relief at the wall roots)
f = FLOOR_TOP - 0.05
for sx in (1, -1):        # long walls: 0.35 mm along the pack (keeps 0.4 mm clear of its bottom edges), 0.75 mm beyond it
    for leg, z0, z1 in ((0.35, BAT_Z0-0.5, BAT_Z1+0.5), (0.75, -IN_Z, BAT_Z0-0.5), (0.75, BAT_Z1+0.5, IN_Z)):
        pts = [(sx*(IN_X+0.05), f), (sx*(IN_X-leg), f), (sx*(IN_X+0.05), FLOOR_TOP+leg)]
        B = B + prism_xy(pts, z0, z1)
for sz in (1, -1):
    pts = [(sz*(IN_Z+0.05), f), (sz*(IN_Z-1.5), f), (sz*(IN_Z+0.05), FLOOR_TOP+1.5)]
    B = B + (prism_zy(pts, -IN_X, IN_X) ^ box(-IN_X, IN_X, f, 0, -40, 40))

# (5) thicken the 0.8 mm top rims to full wall thickness (the lid no longer drops below the seam, so the inner step is free)
for sx in (1, -1):
    rim = B ^ box(min(sx*26.7, sx*27.6), max(sx*26.7, sx*27.6), 10.9, SEAM, -40, 40)
    B = B + rim.translate([-sx*0.55, 0, 0])
# right bay PCB-edge rail 0.8 -> 1.25 mm: an offset copy 0.45 mm toward the bay keeps the three pin slots in line
rr = B ^ box(19.3, 20.2, 9.4, SEAM, ZB0, ZB1O)
B = B + rr.translate([0.45, 0, 0])

# ---------------- lid ----------------
T = to_mf(T4).translate([-CXT, SEAM, 0])
T = T - box(-40, -20.15, 0, 30, ZB0, ZB1N)          # lid ends at JCMK's edge along the whole (longer) bay
T = T - box(-40, -18.85, 0, SEAM, ZB0, ZB1N)        # SD and switch tabs removed down to the PCB edge (thin-wall fix)

# ---------------- export ----------------
Bt = from_mf(B); Tt = from_mf(T.translate([CXT, -SEAM, 0]))
for nm, m in (('Bottom', Bt), ('Top', Tt)):
    p = os.path.join(OUT, f'MarauderMiniv3-{nm}-3000mAh-v5.stl'); m.export(p)
    bodies = len(m.split(only_watertight=False))
    print(f'{nm}: watertight={m.is_watertight} bodies={bodies} volume={m.volume:.1f} mm3 bounds={np.round(m.bounds, 2).tolist()} -> {os.path.relpath(p, ROOT)}')
print('rail pieces (Z):', rail_z, ' ledges (Z):', ledge_z, ' bay floor top YF =', YF, ' battery Y', FLOOR_TOP, '..', BAT_TOP)
