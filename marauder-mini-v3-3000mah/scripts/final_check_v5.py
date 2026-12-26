"""v5 final check: fit, ABS/PLA shrink, printability (in print orientation), ergonomics (fingertip, no tools).
Design frame: X width, Y up (lid on top), Z length (+Z = USB-C end). Lid file centred at X=40.3; assemble with (-40.3, +12.55, 0).
Print orientation: body floor-down (design Y -> print Z); lid outer face down; screws lying on their flat.
Run: python3 scripts/final_check_v5.py   (writes versions/v5-finger-bays-abs/final_check.txt)"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from lib import *
from mf import *
import manifold3d as mf
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union

V5 = os.path.join(ROOT, 'versions', 'v5-finger-bays-abs')
B = load(os.path.join(V5, 'MarauderMiniv3-Bottom-3000mAh-v5.stl')); T = load(os.path.join(V5, 'MarauderMiniv3-Top-3000mAh-v5.stl'))
S = load(os.path.join(V5, 'MarauderMiniv3-Screw-M3x12-printable-v5.stl'))
log = open(os.path.join(V5, 'final_check.txt'), 'w')
def P(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); log.write(s+'\n')
res = []
def chk(name, val, ok, note=''):
    res.append((name, ok)); P(('PASS ' if ok else ('WARN ' if ok is None else 'FAIL '))+name+': '+str(val)+(('  -- '+note) if note else ''))

Bm = to_mf(B); Tm = to_mf(T).translate([-40.3, 12.55, 0]); A = Bm + Tm
inter = lambda X, Y: (X ^ Y).volume()
NSX, NSZ, PX, PZ = 22.9, 33.0, 16.51, 34.29
BAT = (-25.5, 25.5, -7.2, 2.8, -22.2, 28.8)                  # JCMK 3000 mAh pack, 51 x 51 x 10, in its v5 position
def cylY(r, y0, y1, x, z, seg=64): return mf.Manifold.cylinder(y1-y0, r, r, seg).rotate([-90, 0, 0]).translate([x, y0, z])
def cylX(r, x0, x1, y, z, seg=48): return mf.Manifold.cylinder(x1-x0, r, r, seg).rotate([0, 90, 0]).translate([x0, y, z])
pcb = box(-18.9, 18.9, 11.0, 12.55, -36.5, 36.5) - mf.Manifold.batch_boolean([cylY(1.1, 10, 13, sx*PX, sz*PZ, 32) for sx in (1, -1) for sz in (1, -1)], mf.OpType.Add)
bat = box(*BAT)

P('== 1. meshes ==')
for n, m in (('body', B), ('lid', T), ('printed screw', S)):
    chk(f'{n}: watertight, one body', (m.is_watertight, len(m.split(only_watertight=False))), m.is_watertight and len(m.split(only_watertight=False)) == 1)
H = 16.15-B.bounds[0, 1]
chk('outer size W x L x H (mm)', (round(B.extents[0], 2), round(B.extents[2], 2), round(H, 2)), True, 'v4 was 55.1 x 75.86 x 21.15; +3.7 mm height buys fingertip room')

P('\n== 2. battery: JCMK 3000 mAh, 51 x 51 x 10 mm ==')
chk('battery vs body / lid (mm3)', (round(inter(bat, Bm), 3), round(inter(bat, Tm), 3)), inter(bat, Bm) < 0.01 and inter(bat, Tm) < 0.01)
for nm, bx in (('+Z end (rib)', box(-25.5, 25.5, -7.2, 2.8, 28.8, 29.2)), ('-Z end (rib)', box(-25.5, 25.5, -7.2, 2.8, -22.6, -22.2)),
               ('top, under the bay floors', box(-25.5, 25.5, 2.8, 3.2, -22.2, 28.8)),
               ('sides, to the walls', box(-25.9, 25.9, -7.2, 2.8, -22.2, 28.8)-box(-25.5, 25.5, -8, 3, -23, 30))):
    chk(f'0.4 mm clearance shell round the pack: {nm} (mm3)', round(inter(bx, Bm), 3), inter(bx, Bm) < 0.01)
# measured gaps
sec = secpoly(B, 1, -2.0, 0, 2); gx = []
for z in (-15, 0, 15, 25):
    l = LineString([(-27, z), (27, z)]).difference(sec); seg = [g for g in (l.geoms if hasattr(l, 'geoms') else [l]) if g.length > 40]
    gx.append(round(seg[0].length, 2) if seg else None)
chk('cavity width at Y=-2 (mm) for the 51.0 pack', gx, all(g and g > 51.6 for g in gx))
l = LineString([(0, -30), (0, 35)]).difference(secpoly(B, 1, -5.0, 0, 2)); seg = [g for g in (l.geoms if hasattr(l, 'geoms') else [l]) if g.length > 40]
chk('length between the end ribs at Y=-5 (mm) for the 51.0 pack', round(seg[0].length, 2), seg[0].length > 51.6)
floor_top = -7.2; ceil = min(secpoly(B, 2, z, 0, 1).intersection(sbox(-25.5, 2.8, -19.5, 9)).bounds[1] for z in (-5, 5, 20))
chk('height: floor top / underside of the bay floors / gap over the 10.0 pack (mm)', (floor_top, round(ceil, 2), round(ceil-floor_top-10, 2)), ceil-floor_top-10 > 0.3)

P('\n== 3. ABS / PLA shrink (XY of the print = design X, Z) ==')
P('   ABS parts are sliced at +0.7 % (typical ABS shrink in an enclosure), PLA parts at +0.3 %. Rows: real shrink -> fit.')
def fitrow(s_body, c_body, s_lid, c_lid):
    fb = (1+c_body)*(1-s_body); fl = (1+c_lid)*(1-s_lid)
    side = (52.5*fb-51.0)/2; end = (51.9*fb-51.0)/2
    peg = np.hypot(PX, PZ)*abs(fb-1)                    # PCB is FR4: it does not shrink. Peg 1.89 in a 2.2 hole: 0.155 radial
    scr = np.hypot(NSX, NSZ)*abs(fb-fl)                 # lid hole 3.3 vs screw 3.0: 0.15 radial
    return fb, fl, side, end, peg, scr
worst = []
for label, cb, cl, lidmat in (('ABS body + PLA lid, compensated', 0.007, 0.003, 'PLA'), ('all ABS, compensated', 0.007, 0.007, 'ABS'),
                              ('ABS body + PLA lid, NOT compensated', 0.0, 0.0, 'PLA')):
    P(f'   {label}:')
    for sa in (0.004, 0.007, 0.010, 0.015):
        sl = 0.003 if lidmat == 'PLA' else sa
        fb, fl, side, end, peg, scr = fitrow(sa, cb, sl, cl)
        ok = side > 0.3 and end > 0.15 and peg < 0.155 and scr < 0.15
        P(f'     ABS shrink {sa*100:.1f} %: battery side gap {side:.2f}, end gap {end:.2f}, PCB peg offset {peg:.3f} (limit 0.155), lid/body hole offset {scr:.3f} (limit 0.15)  {"ok" if ok else "TIGHT"}')
        if 'NOT' not in label: worst.append(ok)
chk('compensated prints fit for ABS shrink 0.4..1.0 % (battery, PCB pegs, screws line up)', worst, all(worst[:3]) and all(worst[4:7]),
    'at 1.5 % shrink the PCB pegs get tight: measure the body (55.10 wide) and rescale if it is under 54.85')

P('\n== 4. screw holes and screws ==')
def holes(M, axis, val, u, v, minA, maxA):
    r = secpoly(M, axis, val, u, v); out = []
    for g in (list(r.geoms) if hasattr(r, 'geoms') else [r]):
        for i in g.interiors:
            q = Polygon(i)
            if minA < q.area < maxA: c = q.centroid; out.append((round(c.x, 2), round(c.y, 2), round(2*np.sqrt(q.area/np.pi), 2)))
    return sorted(out)
for y in (0.0, 6.0, 11.5):
    h = [x for x in holes(B, 1, y, 0, 2, 5, 9) if abs(abs(x[0])-NSX) < 0.2]
    chk(f'body 3.0 mm thread-forming holes at Y={y}', h, len(h) == 4 and all(abs(x[2]-3.0) < 0.06 for x in h))
h = [x for x in holes(B, 1, -0.6, 0, 2, 5, 9) if abs(abs(x[0])-NSX) < 0.2]
chk('body holes are blind (none at Y=-0.6)', h, len(h) == 0)
for y in (2.0, 8.0, 11.5):
    r = secpoly(B, 1, y, 0, 2); ws = []
    for sx in (1, -1):
        for sz in (1, -1):
            c = Point(sx*NSX, sz*NSZ); bd = r.boundary.difference(c.buffer(1.6)); ws.append(round(bd.distance(c)-1.5, 2))
    chk(f'plastic round each M3 hole at Y={y} (mm)', ws, min(ws) >= 1.2)
for L in (12, 16):
    head = mf.Manifold.cylinder(1.5, 1.5, 3.0, 64).rotate([-90, 0, 0]).translate([0, 16.15-1.5, 0])
    shank = cylY(1.5, 16.15-L, 16.15-1.5+0.01, 0, 0); vb, vl = [], []
    for sx in (1, -1):
        for sz in (1, -1):
            s = (head+shank).translate([sx*NSX, 0, sz*NSZ]); vl.append(round(inter(s, Tm), 3)); vb.append(round(inter(s ^ box(-99, 99, -10, 12.55, -99, 99), Bm), 2))
    chk(f'steel M3x{L} flat head: seats in the lid / runs in the 3.0 hole, engagement {12.55-(16.15-L):.1f} mm', (vl, vb), max(vl) < 0.3 and max(vb) < 0.3 and 16.15-L > -0.3)
# printed screw: put it back on its axis and drop it into each hole
Sm = to_mf(S).transform(np.array([[0, 1, 0, 0], [0, 0, 1, -1.2], [1, 0, 0, 0]], float))   # print (X,Y,Z) -> screw axis along +Z again
Sm = Sm.rotate([90, 0, 0])                                                                 # screw axis +Z -> -Y (head up)
Sm = Sm.translate([0, 16.15 - (Sm.bounding_box()[4]), 0])
vl = [round(inter(Sm.translate([sx*NSX, 0, sz*NSZ]), Tm), 3) for sx in (1, -1) for sz in (1, -1)]
chk('printed M3x12: head seats in the countersink (overlap with lid, mm3)', vl, max(vl) < 0.3)

P('\n== 5. assembly ==')
chk('lid vs body (mm3)', round(inter(Tm, Bm), 3), inter(Tm, Bm) < 0.01)
chk('PCB (2.2 holes) vs body / lid (mm3)', (round(inter(pcb, Bm), 3), round(inter(pcb, Tm), 3)), inter(pcb, Bm) < 0.15 and inter(pcb, Tm) < 0.01)
pcbfp = sbox(-18.9, -36.5, 18.9, 36.5)
under = secpoly(B, 1, 10.98, 0, 2).intersection(pcbfp).area; above = secpoly(T.copy().apply_translation([-40.3, 12.55, 0]), 1, 12.6, 0, 2).intersection(pcbfp).area
chk('PCB support under it at Y=10.98 / lid face pressing on it (mm2)', (round(under, 1), round(above, 1)), under > 20 and above > 800)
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

# ---------- printability ----------
def to_print(M, kind):
    m = M.copy()
    if kind == 'body': m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]))
    elif kind == 'lid': m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]))
    m.apply_translation(-m.bounds[0]); return m
def back(kind, M, x, y, z):
    if kind == 'body': return (round(x+M.bounds[0, 0], 1), round(z+M.bounds[0, 1], 1), round(M.bounds[1, 2]-y, 1))
    if kind == 'lid': return (round(x+M.bounds[0, 0]-40.3, 1), round(16.15-z, 1), round(y+M.bounds[0, 2], 1))
    return (round(x, 1), round(y, 1), round(z, 1))
def layers(m, h=0.2, first=0.2):
    zs = np.concatenate([[first*0.5], np.arange(first+h*0.5, m.bounds[1, 2], h)]) + 0.013   # off the exact layer centres: a cut through a flat face is degenerate
    secs = m.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=zs); out = []
    for z, s in zip(zs, secs):
        if s is None: out.append((z, Polygon())); continue
        polys = [p for p in s.polygons_full if p.area > 1e-4]; out.append((z, unary_union(polys) if polys else Polygon()))
    return out
def parts(g): return [] if g.is_empty else (list(g.geoms) if hasattr(g, 'geoms') else [g])
OVER = {}
for kind, M in (('body', B), ('lid', T), ('screw', S)):
    m = to_print(M, kind) if kind != 'screw' else M.copy()
    P(f'\n== PRINT: {kind} ({ {"body": "floor down", "lid": "outer face down", "screw": "lying on its flat"}[kind] }) ==')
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
# the only large overhangs allowed on the body are the two bay floors (they get supports)
big = [r for r in OVER['body'] if r['area'] > 20]
ok = all(abs(abs(r['c'][0])-23) < 5 and (r['c'][1] in (3.3, 3.4, 7.0, 7.1)) for r in big)
chk('body: large overhangs are only the two bay floors (supported)', [(r['area'], r['c']) for r in big], ok)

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
ant = mf.Manifold.cylinder(30, 5.0, 5.0, 48).translate([14, 4.8, -68.05]) + mf.Manifold.cylinder(30, 5.0, 5.0, 48).translate([-14, 4.8, -68.05])
chk('SMA: two 10 mm antenna couplings vs case (mm3) / gap between them (mm)', (round(inter(ant, A), 3), 18.0), inter(ant, A) < 0.01)
for nm, dk in (('ISO 7046 Phillips (dk 5.5)', 5.5), ('DIN 7991 hex (dk 6.0)', 6.0), ('ISO 10642 hex (dk 6.72 max)', 6.72)):
    proud = max(0.0, (dk-6.3)/2); chk(f'M3 flat head {nm}: proud of the 6.3 countersink (mm)', round(proud, 2), True if proud < 0.15 else None)
P(f'\nSUMMARY {sum(1 for _, ok in res if ok is True)} pass, {sum(1 for _, ok in res if ok is None)} warn, {sum(1 for _, ok in res if ok is False)} fail of {len(res)}')
P('FAILS', [n for n, ok in res if ok is False]); P('WARNS', [n for n, ok in res if ok is None])
log.close()
