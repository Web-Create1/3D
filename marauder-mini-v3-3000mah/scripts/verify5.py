"""Checks for v4 (out6). Assembly frame = body frame; lid translated by (-40.3, +12.55, 0)."""
import sys; sys.path.insert(0, "/home/claude/scripts")
from lib import *
from mf import *
import manifold3d as mf
from shapely.geometry import Point
from shapely.ops import unary_union
OUTD = 'out6'
B = load(f'{OUTD}/MarauderMiniv3-Bottom-3000mAh-v4.stl'); T = load(f'{OUTD}/MarauderMiniv3-Top-3000mAh-v4.stl')
OB = load('orig/MarauderMiniv3-Bottom.stl'); OT = load('orig/MarauderMiniv3-Top.stl')
Bm = to_mf(B); Tm = to_mf(T).translate([-40.3, 12.55, 0]); OBm = to_mf(OB); OTm = to_mf(OT).translate([-40.3, 12.55, 0])
inter = lambda A, X: (A ^ X).volume()
NSX, NSZ = 22.9, 33.0; PX, PZ = 16.51, 34.29; ZB0, ZB1 = -13.0, 21.5
def cylY(r, y0, y1, x, z, seg=64): return mf.Manifold.cylinder(y1-y0, r, r, seg).rotate([-90, 0, 0]).translate([x, y0, z])
def cylX(r, x0, x1, y, z, seg=48): return mf.Manifold.cylinder(x1-x0, r, r, seg).rotate([0, 90, 0]).translate([x0, y, z])
res = {}
def chk(name, val, ok):
    res[name] = (val, ok); print(('PASS ' if ok else 'FAIL ')+name+': '+str(val))
print('== 1. meshes ==')
for n, m in (('lid', T), ('body', B)):
    chk(f'{n} watertight + single body', (m.is_watertight, len(m.split(only_watertight=False))), m.is_watertight and len(m.split(only_watertight=False)) == 1)
chk('lid thickness (Y range, same as JCMK)', (T.bounds[:, 1].round(2).tolist(), OT.bounds[:, 1].round(2).tolist()), np.allclose(T.bounds[:, 1], OT.bounds[:, 1], atol=0.01))
chk('outer size W x L (mm)', (round(B.extents[0], 2), round(B.extents[2], 2), 'total H', round(16.15-B.bounds[0, 1], 2)), True)
print('== 2. screw holes ==')
def holes(M, axis, val, u, v, minA, maxA):
    r = secpoly(M, axis, val, u, v); out = []
    gs = list(r.geoms) if hasattr(r, 'geoms') else [r]
    for g in gs:
        for i in g.interiors:
            q = Polygon(i)
            if minA < q.area < maxA: c = q.centroid; out.append((round(c.x, 2), round(c.y, 2), round(2*np.sqrt(q.area/np.pi), 2)))
    return sorted(out)
Tl = T.copy(); Tl.apply_translation([-40.3, 0, 0])
for y in (0.5, 3.55):
    h = holes(Tl, 1, y, 0, 2, 3, 40); h = [x for x in h if abs(abs(x[0])-NSX) < 0.2 and abs(abs(x[1])-NSZ) < 0.2]
    chk(f'lid M3 holes at Y={y} (x,z,dia)', h, len(h) == 4)
for y in (0.0, 6.0, 11.5):
    h = [x for x in holes(B, 1, y, 0, 2, 5, 9) if abs(abs(x[0])-NSX) < 0.2]
    chk(f'body 3.0 mm holes at Y={y}', h, len(h) == 4 and all(abs(x[2]-3.0) < 0.06 for x in h))
h = [x for x in holes(B, 1, -0.6, 0, 2, 5, 9) if abs(abs(x[0])-NSX) < 0.2]
chk('body holes are blind (none at Y=-0.6)', h, len(h) == 0)
old = [x for x in holes(B, 1, 6.0, 0, 2, 1.0, 5) if abs(abs(x[0])-16.5) < 0.3]
chk('old M2 pilots gone', old, len(old) == 0)
# wall around the M3 holes
for y in (2.0, 8.0, 11.5):
    r = secpoly(B, 1, y, 0, 2); ws = []
    for sx in (1, -1):
        for sz in (1, -1):
            c = Point(sx*NSX, sz*NSZ); bd = r.boundary.difference(c.buffer(1.6)); ws.append(round(bd.distance(c)-1.5, 2))
    chk(f'min wall round M3 hole at Y={y}', ws, min(ws) >= 1.2)
# lid edge margin round the countersinks
r = secpoly(Tl, 1, 3.55, 0, 2)
m = [round(r.exterior.distance(Point(sx*NSX, sz*NSZ))-3.15, 2) for sx in (1, -1) for sz in (1, -1)]
chk('lid material outside countersink rim (mm)', m, min(m) >= 0.8)
print('== 3. screw model: M3x12 flat head (90 deg, head dia 6.0), flush ==')
for L in (12, 16):
    head = mf.Manifold.cylinder(1.5, 1.5, 3.0, 64).translate([0, 0, 0])  # cone r1.5->3.0 over 1.5
    head = head.rotate([-90, 0, 0]).translate([0, 16.15-1.5, 0])        # r 3.0 at the top face Y=16.15
    shank = cylY(1.5, 16.15-L, 16.15-1.5+0.01, 0, 0)
    vb, vl, ok = [], [], True
    for sx in (1, -1):
        for sz in (1, -1):
            s = (head+shank).translate([sx*NSX, 0, sz*NSZ])
            vl.append(round(inter(s, Tm), 3)); vb.append(round(inter(s ^ box(-99, 99, -10, 12.55, -99, 99), Bm), 2))
    eng = 12.55-(16.15-L)
    chk(f'M3x{L}: head+shank vs lid (should be ~0, head seats)', vl, max(vl) < 0.3)
    chk(f'M3x{L}: 3.0 shank inside the 3.0 hole (mm3 ~0) / thread engagement {eng:.2f} mm / tip Y {16.15-L:.2f} above hole bottom -0.3', vb, max(vb) < 0.3 and 16.15-L > -0.3)
print('== 4. assembly interference (mm3) ==')
pcb = box(-18.9, 18.9, 11.0, 12.55, -36.5, 36.5) - mf.Manifold.batch_boolean([cylY(1.1, 10, 13, sx*PX, sz*PZ, 32) for sx in (1, -1) for sz in (1, -1)], mf.OpType.Add)
bat = box(-25.5, 25.5, -3.5, 6.5, -22.2, 28.8)
chk('lid vs body', round(inter(Tm, Bm), 3), inter(Tm, Bm) < 0.01)
chk('PCB (with 2.2 holes) vs body / lid', (round(inter(pcb, Bm), 3), round(inter(pcb, Tm), 3)), inter(pcb, Bm) < 0.15 and inter(pcb, Tm) < 0.01)
chk('battery 51x51x10 vs body / lid', (round(inter(bat, Bm), 3), round(inter(bat, Tm), 3)), inter(bat, Bm) < 0.01 and inter(bat, Tm) < 0.01)
gaps = {'bay floors (Y)': 7.0-6.5}
for nm, bx in (('battery +Z face to body', box(-25.5, 25.5, -3.5, 6.5, 28.8, 28.8+0.4)), ('battery -Z face to body', box(-25.5, 25.5, -3.5, 6.5, -22.6, -22.2)),
               ('battery top to bay floors', box(-25.5, 25.5, 6.5, 6.9, -22.2, 28.8)), ('battery sides to walls', box(-25.9, 25.9, -3.5, 6.5, -22.2, 28.8)-box(-25.5, 25.5, -4, 7, -23, 30))):
    chk(f'0.4 mm clearance shell: {nm}', round(inter(bx, Bm), 3), inter(bx, Bm) < 0.01)
print('== 5. SMA bulkheads (WiFi + GPS) at X=+-14 ==')
for sx in (1, -1):
    x = sx*14.0
    thread = mf.Manifold.cylinder(12.0, 3.15, 3.15, 48).translate([x, 4.8, -40.0])        # 1/4-36 thread through the wall
    nut = mf.Manifold.cylinder(2.0, 4.58, 4.58, 6).translate([x, 4.8, -33.8])          # 5/16 AF panel nut in the pocket
    rear = mf.Manifold.cylinder(7.0, 2.5, 2.5, 32).translate([x, 4.8, -31.5])          # rear body + crimp, 7 mm
    v = [round(inter(thread, Bm), 3), round(inter(nut, Bm), 3), round(inter(rear, Bm), 3), round(inter(rear+nut, bat), 3), round(inter(rear+nut+thread, pcb), 3), round(inter(rear+nut, Tm), 3)]
    chk(f'SMA {x:+.0f}: thread/nut/rear vs body, vs battery, vs PCB, vs lid', v, max(v) < 0.01)
    room = box(x-2.5, x+2.5, 2.3, 10.5, -24.5, -22.2)
    chk(f'SMA {x:+.0f}: free pigtail bend zone behind rear body (Z -24.5..-22.2)', round(inter(room, Bm)+inter(room, bat), 3), inter(room, Bm)+inter(room, bat) < 0.01)
print('== 6. microSD card (11 x 15 x 1.0), slot centre Z=-1.92, Y 9.45..10.45 ==')
bad = []
for tail in np.arange(-50, -20.39, 0.5):
    card = box(tail, tail+15, 9.45, 10.45, -1.92-5.5, -1.92+5.5); v = inter(card, Bm)+inter(card, Tm)
    if v > 0.001: bad.append((round(tail, 1), round(v, 3)))
chk('card swept from 30 mm outside to seated (tail X=-20.4): interference', bad, len(bad) == 0)
card = box(-20.4, -5.4, 9.45, 10.45, -7.42, 3.58)
chk('seated card vs PCB (must sit under it)', round(inter(card, pcb), 3), inter(card, pcb) < 0.001)
for sx, nm in ((-1, 'left bay (SD + switch)'), (1, 'right bay (3 holes)')):
    open_ = box(-27.5, -20.2, 9.05, 30, ZB0+0.1, ZB1-0.1) if sx < 0 else box(20.2, 27.5, 9.05, 30, ZB0+0.1, ZB1-0.1)
    chk(f'{nm}: open to the side and from above (solid in bay space, mm3)', round(inter(open_, Bm)+inter(open_, Tm), 3), inter(open_, Bm)+inter(open_, Tm) < 0.01)
    # the wall + lid inside the bay equals JCMK's original
    diffs = []
    for z in np.arange(ZB0+0.3, ZB1-0.2, 0.75):
        win = sbox(-20.149, 9.01, -17.0, 16.2) if sx < 0 else sbox(17.0, 9.01, 20.149, 16.2)
        a = unary_union([p for p in [secpoly(B, 2, z, 0, 1), secpoly(T.copy().apply_translation([-40.3, 12.55, 0]), 2, z, 0, 1)] if p is not None]).intersection(win)
        o = unary_union([p for p in [secpoly(OB, 2, z, 0, 1), secpoly(OT.copy().apply_translation([-40.3, 12.55, 0]), 2, z, 0, 1)] if p is not None]).intersection(win)
        diffs.append(a.symmetric_difference(o).area)
    chk(f'{nm}: wall + lid section = JCMK original (max XOR mm2 over {len(diffs)} cuts)', round(max(diffs), 4), max(diffs) < 0.05)
print('== 7. right-wall holes: 1.5 mm pin from outside to the inner face ==')
for z in (0.81, 7.42, 14.03):
    pin = cylX(0.6, 18.9, 32, 10.5, z)
    chk(f'pin path Z={z}', round(inter(pin, Bm)+inter(pin, Tm), 3), inter(pin, Bm)+inter(pin, Tm) < 0.01)
print('== 8. power switch opening (JCMK notch, Z 14.5..19.3) ==')
sw = box(-22.0, -19.0, 9.3, 10.9, 15.6, 18.2)   # actuator envelope sticking out of the PCB edge
chk('switch actuator envelope vs body/lid', round(inter(sw, Bm)+inter(sw, Tm), 3), inter(sw, Bm)+inter(sw, Tm) < 0.01)
print('== 9. USB-C end and lid features unchanged vs JCMK ==')
def xor_win(A, O, axis, val, u, v, win):
    a = secpoly(A, axis, val, u, v); o = secpoly(O, axis, val, u, v)
    return a.intersection(win).symmetric_difference(o.intersection(win)).area
d = max(xor_win(B, OB, 2, z, 0, 1, sbox(-12, 0.0, 12, 12.55)) for z in (36.9, 37.3, 37.7))
chk('USB-C end wall |X|<12, Y 0..12.55 (XOR mm2)', round(d, 4), d < 0.05)
def sdtri(y):
    s = OT.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    for p in s.discrete:
        q = Polygon(p[:, [0, 2]]); b = q.bounds
        if 5.0 < b[1] < 6.5 and b[3] < 15.5 and 50 < q.area < 250: return q
for y in (0.5, 2.0, 3.0, 3.55):
    d1 = xor_win(T, OT, 1, y, 0, 2, sbox(40.3-6, 10.4, 40.3+6, 19.5).difference(sdtri(y).buffer(0.15))); d2 = xor_win(T, OT, 1, y, 0, 2, sbox(40.3-13.6, -30.0, 40.3+13.6, -1.9))
    chk(f'joystick zone / screen window zone at lid Y={y} (XOR mm2)', (round(d1, 4), round(d2, 4)), d1 < 0.05 and d2 < 0.05)
print('== 10. how the PCB is held ==')
pcbfp = sbox(-18.9, -36.5, 18.9, 36.5)
under = secpoly(B, 1, 10.98, 0, 2).intersection(pcbfp).area
above = secpoly(T.copy().apply_translation([-40.3, 12.55, 0]), 1, 12.6, 0, 2).intersection(pcbfp).area
chk('support area under PCB at Y=10.98 (pads + JCMK ledges, mm2)', round(under, 1), under > 20)
chk('lid face pressing on PCB at Y=12.6 (mm2)', round(above, 1), above > 800)
pegs = [h for h in holes(B, 1, 12.0, 0, 2, 0, 0) ]
r = secpoly(B, 1, 12.0, 0, 2); pk = [g for g in (r.geoms if hasattr(r, 'geoms') else [r]) if g.area < 4]
chk('locating pegs at Y=12.0 (count, dia)', [(round(g.centroid.x, 2), round(g.centroid.y, 2), round(2*np.sqrt(g.area/np.pi), 2)) for g in pk], len(pk) == 4)
# X location: gap from PCB edge to the nearest X stop (towers + bay walls) at Y=12.0
for sx in (1, -1):
    xs = []
    for z in np.arange(-36, 36.1, 0.5):
        ln = LineString([(sx*17.6, z), (sx*30, z)]).intersection(r)
        gs = [g for g in (ln.geoms if hasattr(ln, 'geoms') else [ln]) if not g.is_empty and g.length > 0.2]
        if gs: xs.append(min(abs(g.bounds[0]) if sx > 0 else abs(g.bounds[2]) for g in gs))
    chk(f'{"+X" if sx > 0 else "-X"} PCB edge stop: nearest wall |X| (PCB edge 18.9)', round(min(xs), 2), 18.9 <= min(xs) <= 19.5)
print('== 11. end faces flat (no stretch band) ==')
def endprof(M, y, sgn, xs, frame=0.0):
    r = secpoly(M, 1, y, 0, 2); out = []
    for x in xs:
        ln = LineString([(frame+x, 0), (frame+x, sgn*40)]).intersection(r); gs = [q for q in (ln.geoms if hasattr(ln, 'geoms') else [ln]) if not q.is_empty]
        out.append(max(max(abs(q.bounds[1]), abs(q.bounds[3])) for q in gs) if gs else np.nan)
    return np.array(out)
xs = np.arange(19.0, 24.6, 0.5)
for y in (-3.0, 2.0, 8.0, 12.3):
    for sgn in (1, -1):
        e = endprof(B, y, sgn, np.concatenate([xs, -xs]))
        chk(f'body end {"+Z" if sgn > 0 else "-Z"} Y={y}: |Z| of face for |X| 19..24.5 (min,max)', (round(np.nanmin(e), 2), round(np.nanmax(e), 2)), np.nanmin(e) > 37.85)
Tl2 = T.copy(); Tl2.apply_translation([-40.3, 0, 0])
for y in (0.3, 2.0):
    e = endprof(Tl2, y, 1, np.concatenate([xs, -xs]))
    chk(f'lid end Y={y}: |Z| for |X| 19..24.5 (min,max)', (round(np.nanmin(e), 2), round(np.nanmax(e), 2)), np.nanmin(e) > 37.85)
print('\nSUMMARY', sum(1 for v in res.values() if v[1]), 'pass /', len(res))
print('FAILS', [k for k, v in res.items() if not v[1]])
