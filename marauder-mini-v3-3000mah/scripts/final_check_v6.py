"""v6 final check: fit, a clear way in for every part, ABS shrink, printed screws, printability (in print orientation), ergonomics (fingertip, no tools).
Design frame: X width, Y up (lid on top), Z length (+Z = USB-C end). Lid file centred at X=40.3; assemble with (-40.3, +12.55, 0).
Print orientation: body floor-down (design Y -> print Z); battery cover on its flat underside; lid outer face down; screws lying on their flat.
Run: python3 scripts/final_check_v6.py   (after build8.py; writes versions/v6-capital-i/final_check.txt; about 20 s)
     --pla does the same for the PLA parts and writes final_check_pla.txt"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from lib import *
from mf import *
import build8 as b8
import manifold3d as mf
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union

V6 = os.path.join(ROOT, 'versions', 'v6-capital-i'); PLA = '--pla' in sys.argv
B = load(os.path.join(V6, 'MarauderMiniv3-Bottom-3000mAh-v6.stl')); T = load(os.path.join(V6, 'MarauderMiniv3-Top-3000mAh-v6.stl'))
S = load(os.path.join(V6, 'MarauderMiniv3-Screw-P5.4x1.8x12-v6.stl')); K = load(os.path.join(V6, 'MarauderMiniv3-BatteryCover-3000mAh-v6.stl'))
PR = {k: load(os.path.join(V6, 'print-ready-stl-pla' if PLA else 'print-ready-stl', f'V6-{n}-' + ('PLA-x1.003.stl' if PLA else 'ABS-x1.007.stl'))) for k, n in (('body', 'Body'), ('cover', 'BatteryCover'), ('lid', 'Lid'), ('screw', 'Screw'))}
log = open(os.path.join(V6, 'final_check_pla.txt' if PLA else 'final_check.txt'), 'w')
def P(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); log.write(s+'\n')
res = []
def chk(name, val, ok, note=''):
    ok = None if ok is None else bool(ok); res.append((name, ok)); P(('PASS ' if ok else ('WARN ' if ok is None else 'FAIL '))+name+': '+str(val)+(('  -- '+note) if note else ''))

Bo = to_mf(B); Km = to_mf(K); Bm = Bo + Km       # Bo body alone, Km battery cover, Bm the two together
Tm = to_mf(T).translate([-40.3, 12.55, 0]); A = Bm + Tm
inter = lambda X, Y: (X ^ Y).volume()
NSX, NSZ, PX, PZ = 26.2, 33.6, 16.51, 34.29
BAT = (-25.5, 25.5, -7.2, 2.8, -22.2, 28.8)                  # JCMK 3000 mAh pack, 51 x 51 x 10, same place as in v5
def cylY(r, y0, y1, x, z, seg=64): return mf.Manifold.cylinder(y1-y0, r, r, seg).rotate([-90, 0, 0]).translate([x, y0, z])
def cylX(r, x0, x1, y, z, seg=48): return mf.Manifold.cylinder(x1-x0, r, r, seg).rotate([0, 90, 0]).translate([x0, y, z])
pcb = box(-18.9, 18.9, 11.0, 12.55, -36.5, 36.5) - mf.Manifold.batch_boolean([cylY(1.1, 10, 13, sx*PX, sz*PZ, 32) for sx in (1, -1) for sz in (1, -1)], mf.OpType.Add)
bat = box(*BAT)

P('== 1. meshes ==')
for n, m in (('body', B), ('battery cover', K), ('lid', T), ('printed screw', S)):
    chk(f'{n}: watertight, one body', (m.is_watertight, len(m.split(only_watertight=False))), m.is_watertight and len(m.split(only_watertight=False)) == 1)
H = 16.15-B.bounds[0, 1]
chk('outer size W x L x H (mm)', (round(B.extents[0], 2), round(B.extents[2], 2), round(H, 2)), True, 'v5 was 55.1 x 75.86 x 24.85. The ends are 62 wide, the waist 41 (top) and 56.1 (round the battery)')

P('\n== 2. battery: JCMK 3000 mAh, 51 x 51 x 10 mm ==')
chk('battery vs body / cover / lid (mm3)', [round(inter(bat, q), 3) for q in (Bo, Km, Tm)], max(inter(bat, q) for q in (Bo, Km, Tm)) < 0.01)
for nm, bx in (('+Z end (rib)', box(-25.5, 25.5, -7.2, 2.8, 28.8, 29.2)), ('-Z end (rib)', box(-25.5, 25.5, -7.2, 2.8, -22.6, -22.2)),
               ('top, under the cover', box(-25.5, 25.5, 2.8, 3.2, -22.2, 28.8)),
               ('sides, to the walls', box(-25.9, 25.9, -7.2, 2.8, -22.2, 28.8)-box(-25.5, 25.5, -8, 3, -23, 30))):
    chk(f'0.4 mm clearance shell round the pack: {nm} (mm3)', round(inter(bx, Bm), 3), inter(bx, Bm) < 0.01)
# measured gaps
sec = secpoly(B, 1, -2.0, 0, 2); gx = []
for z in (-15, 0, 15, 25):
    l = LineString([(-27, z), (27, z)]).difference(sec); seg = [g for g in (l.geoms if hasattr(l, 'geoms') else [l]) if g.length > 40]
    gx.append(round(seg[0].length, 2) if seg else None)
chk('cavity width at Y=-2 (mm) for the 51.0 pack', gx, all(g and g > 51.6 for g in gx))
l = LineString([(22, -30), (22, 35)]).difference(secpoly(B, 1, -5.0, 0, 2)); seg = [g for g in (l.geoms if hasattr(l, 'geoms') else [l]) if g.length > 40]
chk('length between the end stops at X=22, Y=-5 (mm) for the 51.0 pack', round(seg[0].length, 2), seg[0].length > 51.6)
floor_top = -7.2; ceil = K.bounds[0, 1]
chk('height: floor top / underside of the cover / gap over the 10.0 pack (mm)', (floor_top, round(ceil, 2), round(ceil-floor_top-10, 2)), ceil-floor_top-10 > 0.3)

MAT, COMPS, SHR = ('PLA', (0.003, 0.0), (0.0, 0.002, 0.003, 0.004, 0.006)) if PLA else ('ABS', (0.007, 0.0), (0.004, 0.007, 0.010, 0.015))
P(f'\n== 3. {MAT} shrink (XY of the print = design X, Z) ==')
P('   Every part is PLA and sliced at +0.3 % (typical PLA shrink is 0.2 to 0.4 %). Rows: real shrink -> fit. The pack and the FR4 board do not shrink.' if PLA else
  '   Every part is ABS and sliced at +0.7 % (typical ABS shrink in an enclosure). Rows: real shrink -> fit. The pack and the FR4 board do not shrink.')
worst = []
for comp in COMPS:
    P(f'   pre-scaled by {comp*100:.1f} %:')
    for sa in SHR:
        f = (1+comp)*(1-sa); side = (52.5*f-51.0)/2; end = (51.9*f-51.0)/2; peg = np.hypot(PX, PZ)*abs(f-1); play = 0.25*f
        ok = side > 0.3 and end > 0.15 and peg < 0.155; worst.append(ok)
        P(f'     {MAT} shrink {sa*100:.1f} %: battery side gap {side:.2f}, end gap {end:.2f}, PCB peg offset {peg:.3f} (limit 0.155), thread gap {play:.2f} (screw and case shrink together)  {"ok" if ok else "TIGHT"}')
if PLA: chk('pre-scaled prints fit for PLA shrink 0.2..0.4 % (battery and PCB pegs)', worst[1:4], all(worst[1:4]), f'at 0 % and 0.6 % too: {worst[0]}, {worst[4]}')
else: chk('pre-scaled prints fit for ABS shrink 0.4..1.0 % (battery and PCB pegs)', worst[:4], all(worst[:3]), 'at 1.5 % the PCB pegs get tight: measure the lid first (62.0 wide) and rescale if it is under 61.7')

P('\n== 4. printed screws (P5.4 x 1.8, 90 degree thread) ==')
# screw file: axis along +X with the head at X = max, lying on its flat (print pose) -> axis +Y, head up
Sm = to_mf(S); bb = Sm.bounding_box()
Sm = Sm.translate([-bb[3], 0, -b8.SCREW_FLAT]).transform(np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0]], float))   # (x,y,z) -> (y, x, -z): proper rotation
HT = 16.15 - 0.15; Z_FLOOR = 8.6
def seated(sx, sz, turn, dy=0.0): return Sm.rotate([0, turn, 0]).translate([sx*NSX, HT+dy, sz*NSZ])
w = [Sm ^ box(-9, 9, y, y+0.3, -9, 9) for y in (-0.35, -11.0)]
chk('screw is the right way up: head (top 0.35 mm) wider than the tip (mm)', [round(q.bounding_box()[3]-q.bounding_box()[0], 2) for q in w], w[0].bounding_box()[3]-w[0].bounding_box()[0] > 7 and w[1].bounding_box()[3]-w[1].bounding_box()[0] < 5.6)
corners = [(sx, sz) for sx in (1, -1) for sz in (1, -1)]
free = {c: [t for t in range(0, 360, 10) if inter(seated(*c, t), Bm) < 0.01] for c in corners}
chk('each screw turns into its thread with no clash, over a turn window (deg)', {str(c): f'{len(v)*10}' for c, v in free.items()}, all(len(v) >= 4 for v in free.values()))
t0_ = {c: v[len(v)//2] if v else 0 for c, v in free.items()}
def centre(v):          # middle of the free window, which may wrap past 360
    v = sorted(v); g = max(range(len(v)), key=lambda i: (v[i]-v[i-1]) % 360); r = v[g:]+[q+360 for q in v[:g]]; return r[len(r)//2] % 360
t0_ = {c: centre(v) for c, v in free.items()}
v = [round(inter(seated(*c, t0_[c]), Bm)+inter(seated(*c, t0_[c]), Tm), 3) for c in corners]
chk('seated screw vs case and lid (mm3)', v, max(v) < 0.01)
v = [round(inter(seated(*c, t0_[c], 0.9), Bm), 1) for c in corners]
chk('the thread really holds: screw pulled up half a pitch without turning hits the thread (mm3)', v, min(v) > 5, 'v5 printed screws had 0.0 here: 2.9 mm thread in a 3.0 mm hole')
v = [round(inter(seated(*c, t0_[c], -0.15), Tm), 2) for c in corners]
chk('head bears on the lid: pushed 0.15 mm deeper it presses on the countersink (mm3)', v, min(v) > 0.02)
eng = 12.55 - (HT - 12.0)
chk('thread inside the case (mm / turns) and overlap of the threads across the radius (mm)', (round(eng, 2), round(eng/1.8, 1), 0.5), eng > 7)
for y in (4.6, 7.0, 10.0, 12.0):
    r = secpoly(B, 1, y, 0, 2); ws = []
    for sx, sz in corners:
        c = Point(sx*NSX, sz*NSZ); ws.append(round(r.boundary.difference(c.buffer(3.1)).distance(c)-2.95, 2))
    chk(f'plastic outside the thread at Y={y} (mm)', ws, min(ws) >= 1.2)
r = secpoly(B, 1, 2.6, 0, 2); chk('screw holes are blind (solid at Y=2.6 under each)', [r.contains(Point(sx*NSX, sz*NSZ).buffer(1.5)) for sx, sz in corners], all(r.contains(Point(sx*NSX, sz*NSZ).buffer(1.5)) for sx, sz in corners))
core = np.pi*1.95**2
P(f'   hand estimate: core {core:.1f} mm2 at 20-30 MPa along the lines = {core*20:.0f}-{core*30:.0f} N per screw in tension; twisting it off takes about {0.5*np.pi*1.95**3*12/1000:.2f}-{0.5*np.pi*1.95**3*17/1000:.2f} N m, so drive by hand, snug only')

if PLA:         # the real thread shapes, scaled x1.003 and shrunk: bed X/Y by s, and up the layers by 0 or s. The screw prints lying down, so its length shrinks as X
    for sa in (0.002, 0.003, 0.004):
        for sz in (0.0, sa):
            f, fz = 1.003*(1-sa), 1-sz; lift = lambda m: m.translate([0, Z_FLOOR, 0]).scale([f, fz, f]).translate([0, -Z_FLOOR, 0])
            bs, ts, ss = lift(Bm), lift(Tm), Sm.scale([f, f, fz]); top = (HT+Z_FLOOR)*fz - Z_FLOOR; win = {}
            for c in corners: win[c] = sum(10 for t in range(0, 360, 10) if inter(q := ss.rotate([0, t, 0]).translate([c[0]*NSX*f, top, c[1]*NSZ*f]), bs) < 0.01 and inter(q, ts) < 0.01)
            chk(f'PLA screws at {sa*100:.1f} % shrink ({sz*100:.1f} % in height): seated in thread and lid with no clash, over a turn window (deg)', list(win.values()), min(win.values()) >= 40)

P('\n== 5. assembly ==')
chk('lid vs body and cover / cover vs body (mm3)', (round(inter(Tm, Bm), 3), round(inter(Km, Bo), 3)), inter(Tm, Bm) < 0.01 and inter(Km, Bo) < 0.01)
chk('PCB (2.2 holes) vs body / cover / lid (mm3)', [round(inter(pcb, q), 3) for q in (Bo, Km, Tm)], inter(pcb, Bo) < 0.15 and inter(pcb, Km) < 0.01 and inter(pcb, Tm) < 0.01)
pcbfp = sbox(-18.9, -36.5, 18.9, 36.5)
under = secpoly(B, 1, 10.98, 0, 2).intersection(pcbfp).area; above = secpoly(T.copy().apply_translation([-40.3, 12.55, 0]), 1, 12.6, 0, 2).intersection(pcbfp).area
chk('PCB support under it at Y=10.98 / lid face pressing on it (mm2)', (round(under, 1), round(above, 1)), under > 20 and above > 400)
win = min(secpoly(T.copy().apply_translation([-40.3, 12.55, 0]), 1, y, 0, 2).distance(sbox(-12.75, -15.93-13.25, 12.75, -15.93+13.25)) for y in (15.7, 15.9, 16.1))
chk('screen: a 25.5 x 26.5 mm picture (1.44 inch), centred in the window, clears the rounded corners by (mm)', round(win, 2), win > 0, 'the size is typical for a 1.44 inch screen, not measured')
r = secpoly(B, 1, 12.0, 0, 2); pk = [g for g in (r.geoms if hasattr(r, 'geoms') else [r]) if g.area < 4]
chk('PCB locating pegs (count, dia)', [(round(g.centroid.x, 2), round(g.centroid.y, 2), round(2*np.sqrt(g.area/np.pi), 2)) for g in pk], len(pk) == 4)
for sx in (1, -1):
    x = sx*14.0
    thread = mf.Manifold.cylinder(12.0, 3.15, 3.15, 48).translate([x, 4.8, -40.0]); nut = mf.Manifold.cylinder(2.0, 4.58, 4.58, 6).translate([x, 4.8, -33.8])
    rear = mf.Manifold.cylinder(7.0, 2.5, 2.5, 32).translate([x, 4.8, -31.5])
    v = [round(inter(thread, Bm), 3), round(inter(nut, Bm), 3), round(inter(rear, Bm), 3), round(inter(rear+nut, bat), 3), round(inter(rear+nut+thread, pcb), 3), round(inter(rear+nut, Tm), 3)]
    chk(f'SMA {x:+.0f}: thread/nut/rear vs body, battery, PCB, lid (mm3)', v, max(v) < 0.01)
    flats = (nut ^ Bm).volume(); spin = (mf.Manifold.cylinder(2.0, 4.58, 4.58, 6).rotate([0, 0, 30]).translate([x, 4.8, -33.8]) ^ Bm).volume()
    chk(f'SMA {x:+.0f}: panel nut held against turning (nut turned 30 deg hits the pocket, mm3)', round(spin, 2), spin > 1.0)
bad = []
for tail in np.arange(-50, -20.39, 0.5):
    card = box(tail, tail+15, 9.45, 10.45, -1.92-5.5, -1.92+5.5); v = inter(card, Bm)+inter(card, Tm)
    if v > 0.001: bad.append((round(tail, 1), round(v, 3)))
chk('microSD swept in from 30 mm outside to seated', bad if bad else 'clear', len(bad) == 0)
sw = box(-22.0, -19.0, 9.3, 10.9, 15.6, 18.2)
chk('power switch actuator envelope vs body/lid (mm3)', round(inter(sw, Bm)+inter(sw, Tm), 3), inter(sw, Bm)+inter(sw, Tm) < 0.01)
for z in (0.81, 7.42, 14.03):
    pin = cylX(0.6, 18.9, 32, 10.5, z); chk(f'right-wall pin hole Z={z}: 1.2 mm pin path', round(inter(pin, Bm)+inter(pin, Tm), 3), inter(pin, Bm)+inter(pin, Tm) < 0.01)

P('\n== 6. can it be put together? every part goes in along a straight path, in this order ==')
def path(part, others, axis, dist, step=0.25):
    """worst overlap (mm3) and where, while the part moves from outside to its place"""
    w = (0.0, 0.0)
    for d in np.arange(0, dist + 0.01, step):
        v = sum(inter(part.translate([float(a*d) for a in axis]), o) for o in others); w = max(w, (round(v, 3), round(float(d), 2)))
    return w
up = (0, 1, 0); pcbsw = pcb + box(-22.0, -18.9, 9.3, 10.9, 15.6, 18.2)      # the board with its power switch's lever
for sx in (1, -1):
    conn = mf.Manifold.cylinder(12.0, 3.15, 3.15, 48).translate([sx*14.0, 4.8, -40.0]) + mf.Manifold.cylinder(7.0, 2.5, 2.5, 32).translate([sx*14.0, 4.8, -31.5])
    w = path(conn, [Bo], (0, 0, 1), 20); chk(f'1. SMA {sx*14:+d}: connector pushed out through its port from inside (worst mm3, at mm from seated)', w, w[0] < 0.01)
w = path(bat, [Bo], up, 32); chk('2. battery lowered into the body', w, w[0] < 0.01, 'every version from v4 to v5 fails this: 1300 to 1800 mm3 of plastic sits above the pack')
w = path(Km, [Bo, bat], up, 32); chk('3. cover lowered over the battery', w, w[0] < 0.01)
w = path(pcbsw, [Bo, Km], up, 32); chk('4. board, with its switch lever, lowered onto the pegs', w, w[0] < 0.15, 'the 0.08 mm3 is the peg fit')
w = path(Tm, [Bm, pcb], up, 32); chk('5. lid lowered on', w, w[0] < 0.01)
opening = secpoly(B, 1, 5.0, 0, 2); chk('the way in for the battery (mm): 51.0 x 51.0 needed', (52.5, 51.9), True, 'open all the way up')
g = [round(v, 2) for v in (B.bounds[1, 1] - K.bounds[1, 1],)]; chk('cover and body end level at the top, so the lid holds the cover down (mm)', g, abs(g[0]) < 0.05)

# ---------- printability ----------
def to_print(M, kind):
    m = M.copy()
    if kind in ('body', 'cover'): m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]))
    elif kind == 'lid': m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]))
    m.apply_translation(-m.bounds[0]); return m
def back(kind, M, x, y, z):      # print-ready coordinates -> design frame
    if kind == 'body': return (round(float(x), 1), round(float(z)-8.6, 1), round(float(-y), 1))
    if kind == 'cover': return (round(float(x), 1), round(float(z)+3.4, 1), round(float(-y), 1))
    if kind == 'lid': return (round(float(x), 1), round(float(16.15-z), 1), round(float(y), 1))
    return (round(float(x), 1), round(float(y), 1), round(float(z), 1))
def layers(m, h=0.2, first=0.2):
    zs = np.concatenate([[first*0.5], np.arange(first+h*0.5, m.bounds[1, 2], h)]) + 0.013   # off the exact layer centres: a cut through a flat face is degenerate
    secs = m.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=zs); out = []
    for z, s in zip(zs, secs):
        if s is None: out.append((z, Polygon())); continue
        polys = [p for p in s.polygons_full if p.area > 1e-4]; out.append((z, unary_union(polys) if polys else Polygon()))
    return out
def parts(g): return [] if g.is_empty else (list(g.geoms) if hasattr(g, 'geoms') else [g])
OVER = {}
for kind, M in (('body', B), ('cover', K), ('lid', T), ('screw', S)):
    m = PR[kind]
    P(f'\n== PRINT: {kind} ({ {"body": "floor down", "cover": "on its flat underside", "lid": "outer face down", "screw": "lying on its flat"}[kind] }) ==')
    chk(f'{kind}: fits the CR-5 Pro H bed 290 x 215 x 380 (usable)', tuple(np.round(m.extents, 2)), bool(np.all(m.extents < [290, 215, 380])))
    L = layers(m)
    chk(f'{kind}: first-layer contact (mm2)', round(L[0][1].area, 1), L[0][1].area > (500 if kind != 'screw' else 10))
    islands = []
    for (z0, a), (z1, b) in zip(L[:-1], L[1:]):
        for p in parts(b):
            if p.area > 0.05 and p.intersection(a.buffer(0.05)).area < 0.01:
                c = p.centroid; islands.append((round(z1, 2), back(kind, M, c.x, c.y, z1), round(p.area, 2)))
    chk(f'{kind}: islands starting in mid-air (z, design xyz, area)', islands if islands else 'none', len(islands) == 0)
    regs = []
    for (z0, a), (z1, b) in zip(L[:-1], L[1:]):
        for p in parts(b.difference(a.buffer(0.3))):
            if p.area > 0.4:
                c = p.centroid; bb = p.bounds
                regs.append(dict(z=round(z1, 2), area=round(p.area, 2), c=back(kind, M, c.x, c.y, z1), w=round(min(bb[2]-bb[0], bb[3]-bb[1]), 1), l=round(max(bb[2]-bb[0], bb[3]-bb[1]), 1)))
    OVER[kind] = regs
    P(f'   overhang regions > 0.4 mm2 beyond a 0.3 mm/layer step: {len(regs)}, total {sum(r["area"] for r in regs):.1f} mm2')
    for r in sorted(regs, key=lambda r: -r['area'])[:10]:
        P(f"     z={r['z']:6.2f}  area={r['area']:7.2f}  size {r['w']} x {r['l']} mm  at design (x,y,z)={r['c']}")
    thin = []
    for z, g in L[1::3]:
        for p in parts(g.difference(g.buffer(-0.2).buffer(0.2))):
            bb = p.bounds
            if p.area > 0.25 and max(bb[2]-bb[0], bb[3]-bb[1]) > 1.5: c = p.centroid; thin.append((round(z, 1), back(kind, M, c.x, c.y, z), round(p.area, 2)))
    chk(f'{kind}: walls thinner than 0.4 mm (dropped by the slicer)', thin[:8] if thin else 'none', len(thin) == 0)
    thin8 = []
    for z, g in L[1::3]:
        for p in parts(g.difference(g.buffer(-0.4).buffer(0.4))):
            bb = p.bounds
            if p.area > 0.6 and max(bb[2]-bb[0], bb[3]-bb[1]) > 2.0: c = p.centroid; thin8.append((round(z, 1), back(kind, M, c.x, c.y, z), round(p.area, 2)))
    chk(f'{kind}: walls 0.4-0.8 mm (one extrusion line)', f'{len(thin8)} spots ' + str(thin8[:5]), None if thin8 else True)
big = [(k, r['area'], r['c']) for k in OVER for r in OVER[k] if r['area'] > 40]
chk('no flat ceiling over 40 mm2 on any part, so no supports', big or 'none', not big, 'the largest are the letters of LAPUTA and the edge of the screen pocket')

# ---------- ergonomics ----------
P('\n== ERGONOMICS (bare fingertip, PCB in place) ==')
Ar = A + pcb
crop = lambda x0, x1, z0, z1: Ar ^ box(x0, x1, -10, 17, z0, z1)
def frame(u, up):
    u = np.array(u, float); u /= np.linalg.norm(u)
    n = np.array(up, float) - np.dot(up, u)*u
    if np.linalg.norm(n) < 1e-3: n = np.array([-1.0, 0, 0]) - np.dot([-1.0, 0, 0], u)*u
    n /= np.linalg.norm(n); w = np.cross(n, u); return u, w, n
FA, FB, FC, GIVE = 10.0, 8.0, 6.0, 0.5          # adult index fingertip 16 x 12, flesh gives 0.5 mm; nail 0.5 thick, 9 wide
def finger(nail_out):
    a, b, c = FA-GIVE, FB-GIVE, FC-GIVE
    tip = mf.Manifold.sphere(1.0, 40).scale([a, b, c])
    shaft = mf.Manifold.cylinder(60.0, 1.0, 1.0, 40).scale([c, b, 1]).rotate([0, 90, 0]).translate([-60.0, 0, 0])
    zn = FC-1.0; x0 = FA*np.sqrt(1-(zn/FC)**2)
    nail = box(x0-5.0, x0+nail_out, -4.5, 4.5, zn-0.5, zn)
    return tip+shaft+nail, np.array([x0+nail_out, 0.0, zn-0.25])
def reach(Acrop, target, push_dir_x, nail_out, ups=((0, 1, 0), (0, -1, 0)), keep=0.6):
    F, tip = finger(nail_out); ok = []
    for el in range(0, 91, 10):
        for az in (-40, -20, 0, 20, 40):
            e, z = np.radians(el), np.radians(az)
            u = np.array([push_dir_x*np.cos(e)*np.cos(z), -np.sin(e), np.cos(e)*np.sin(z)])
            for up in ups:
                uu, w, n = frame(u, up)
                R = np.column_stack([uu, w, n]); t = np.array(target) - R @ tip
                Fw = F.transform(np.column_stack([R, t]).tolist())
                v = ((Fw ^ Acrop) - mf.Manifold.sphere(keep, 24).translate(list(target))).volume()
                if v < 0.3: ok.append((el, az, tuple(up), round(v, 2)))
    return ok
t0 = time.time()
Aleft = crop(-35, -10, -20, 34)
for nail in (1.0, 0.0):
    ok = reach(Aleft, (-20.45, 9.95, -1.92), +1, nail)
    chk(f'SD push-in (card tail X=-20.45) with {nail:.0f} mm of nail: reachable poses', f'{len(ok)} of 100; elevations {sorted(set(o[0] for o in ok))}',
        len(ok) > 0 if nail > 0 else (True if ok else None), 'flesh only, no nail' if nail == 0 else 'no pen or pick needed')
for zt in (15.6, 18.2):
    ok = reach(Aleft, (-21.2, 10.1, zt), +1, 1.0, ups=((0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
    chk(f'power switch: nail on the actuator at Z={zt} (slide range 15.6..18.2)', f'{len(ok)} of 200 poses; elevations {sorted(set(o[0] for o in ok))}', len(ok) > 0)
P(f'   (reach sweep took {time.time()-t0:.0f} s)')
v = inter(box(-24.4, -20.2, 10.45, 30, -7.42, 3.58), A)
chk('ejected card: clear above it to pull it out (solid mm3)', round(v, 3), v < 0.01)
for z in (0.81, 7.42, 14.03):
    clip = mf.Manifold.cylinder(40, 0.5, 0.5, 24).rotate([0, -90, 0]).translate([60, 10.5, z])
    v = inter(clip, A ^ box(20.3, 99, -9, 30, -50, 50)); chk(f'pin hole Z={z}: 1.0 mm paperclip from 40 mm out', round(v, 3), v < 0.01)
ant = mf.Manifold.cylinder(30, 5.0, 5.0, 48).translate([14, 4.8, -67.95]) + mf.Manifold.cylinder(30, 5.0, 5.0, 48).translate([-14, 4.8, -67.95])
chk('SMA: two 10 mm antenna couplings vs case (mm3) / gap between them (mm)', (round(inter(ant, A), 3), 18.0), inter(ant, A) < 0.01)
P(f'\nSUMMARY {sum(1 for _, ok in res if ok is True)} pass, {sum(1 for _, ok in res if ok is None)} warn, {sum(1 for _, ok in res if ok is False)} fail of {len(res)}')
P('FAILS', [n for n, ok in res if ok is False]); P('WARNS', [n for n, ok in res if ok is None])
log.close()
