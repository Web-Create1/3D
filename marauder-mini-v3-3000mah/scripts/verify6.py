"""Checks for v5 (out7). Assembly frame = body frame; lid translated by (-40.3, +12.55, 0)."""
import sys; sys.path.insert(0, "/home/claude/scripts")
from lib import *
from mf import *
import manifold3d as mf
from shapely.geometry import Point
from shapely.ops import unary_union
OUTD = 'out7'
B = load(f'{OUTD}/MarauderMiniv3-Bottom-3000mAh-v5.stl'); T = load(f'{OUTD}/MarauderMiniv3-Top-3000mAh-v5.stl')
OB = load('orig/MarauderMiniv3-Bottom.stl'); OT = load('orig/MarauderMiniv3-Top.stl')
Bm = to_mf(B); Tm = to_mf(T).translate([-40.3, 12.55, 0]); OBm = to_mf(OB); OTm = to_mf(OT).translate([-40.3, 12.55, 0])
inter = lambda A, X: (A ^ X).volume()
exec(open('/home/claude/scripts/build6.py').read().split('# ======================= TOP (lid)')[0])
BAT = (-25.5, 25.5, -7.3, 2.7, -22.2, 28.8)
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
for y, lo, hi, nm in ((0.5, 5.2, 5.4, 'clearance 5.3'), (3.55, 6.5, 6.7, 'counterbore 6.6')):
    h = holes(Tl, 1, y, 0, 2, 15, 50); h = [x for x in h if abs(abs(x[0])-NSX) < 0.2 and abs(abs(x[1])-NSZ) < 0.2]
    chk(f'lid screw holes at Y={y} ({nm}) (x,z,dia)', h, len(h) == 4 and all(lo < x[2] < hi for x in h))
for y in (2.0, 6.0, 11.5):
    h = [x for x in holes(B, 1, y, 0, 2, 8, 25) if abs(abs(x[0])-NSX) < 0.6 and abs(abs(x[1])-NSZ) < 0.6]
    chk(f'body threaded holes at Y={y} (equiv dia between minor 3.9 and major 5.3)', h, len(h) == 4 and all(3.85 < x[2] < 5.35 for x in h))
h = [x for x in holes(B, 1, 0.5, 0, 2, 1, 40) if abs(abs(x[0])-NSX) < 0.3]
chk('body holes are blind (none at Y=0.5)', h, len(h) == 0)
old = [x for x in holes(B, 1, 6.0, 0, 2, 1.0, 5) if abs(abs(x[0])-16.5) < 0.3]
chk('old M2 pilots gone', old, len(old) == 0)
for y, need in ((2.0, 1.2), (8.0, 1.2), (11.5, 0.85)):
    r = secpoly(B, 1, y, 0, 2); ws = []
    for sx in (1, -1):
        for sz in (1, -1):
            c = Point(sx*NSX, sz*NSZ); bd = r.boundary.difference(c.buffer(2.7)); ws.append(round(bd.distance(c)-2.65, 2))
    chk(f'min wall outside the thread major (5.3) at Y={y}', ws, min(ws) >= need)
for yy, need in ((3.55, 0.6), (3.3, 0.8)):
    r = secpoly(Tl, 1, yy, 0, 2)
    m = [round(r.exterior.distance(Point(sx*NSX, sz*NSZ))-LID_CB_R, 2) for sx in (1, -1) for sz in (1, -1)]
    chk(f'lid material outside the counterbore rim at lid Y={yy} (top edge is rounded) (mm)', m, min(m) >= need)
print('== 3. printed screws P4.8x1.8 x 14 (head 6.4), seated (head top 0.2 below the face) ==')
SC = [screw_seated(sx*NSX, sz*NSZ) for sx in (1, -1) for sz in (1, -1)]
vl = [round(inter(q, Tm), 3) for q in SC]; vb = [round(inter(q, Bm), 3) for q in SC]
chk('seated screws vs lid (mm3)', vl, max(vl) < 0.05)
chk('seated screws vs threaded columns (mm3, threads in phase)', vb, max(vb) < 0.05)
tip = Y_HT-L_SCREW
chk('thread engagement in column (mm) / tip Y / modelled thread bottom', (round(12.55-tip, 2), round(tip, 2), round(tip-0.6, 2)), 12.55-tip > 8)
vdn = round(inter(SC[0].translate([0, -0.1, 0]), Tm), 3)
chk('head bears on the lid seat cone (screw pushed 0.1 deeper overlaps the lid, mm3)', vdn, vdn > 0.1)
q = SC[0].translate([0, PITCH/2, 0])
chk('half a pitch out of phase clashes with the column thread (mm3, proves the thread is modelled)', round(inter(q, Bm), 2), inter(q, Bm) > 5)
print('== 4. assembly interference (mm3) ==')
pcb = box(-18.9, 18.9, 11.0, 12.55, -36.5, 36.5) - mf.Manifold.batch_boolean([cylY(1.1, 10, 13, sx*PX, sz*PZ, 32) for sx in (1, -1) for sz in (1, -1)], mf.OpType.Add)
bat = box(*BAT)
chk('lid vs body', round(inter(Tm, Bm), 3), inter(Tm, Bm) < 0.01)
chk('PCB (with 2.2 holes) vs body / lid', (round(inter(pcb, Bm), 3), round(inter(pcb, Tm), 3)), inter(pcb, Bm) < 0.15 and inter(pcb, Tm) < 0.01)
chk('battery 51x51x10 vs body / lid', (round(inter(bat, Bm), 3), round(inter(bat, Tm), 3)), inter(bat, Bm) < 0.01 and inter(bat, Tm) < 0.01)
for nm, bx in (('battery +Z face to body', box(-25.5, 25.5, -7.3, 2.7, 28.8, 28.8+0.4)), ('battery -Z face to body', box(-25.5, 25.5, -7.3, 2.7, -22.6, -22.2)),
               ('battery top to bay floors (0.3)', box(-25.5, 25.5, 2.7, 2.99, -22.2, 28.8)), ('battery sides to walls', box(-25.9, 25.9, -7.3, 2.7, -22.2, 28.8)-box(-25.5, 25.5, -8, 3, -23, 30))):
    chk(f'0.4 mm clearance shell: {nm}', round(inter(bx, Bm), 3), inter(bx, Bm) < 0.01)
print('== 5. SMA bulkheads (WiFi + GPS) at X=+-14 ==')
for sx in (1, -1):
    x = sx*14.0
    thread = mf.Manifold.cylinder(12.0, 3.15, 3.15, 48).translate([x, 4.8, -40.0])        # 1/4-36 thread through the wall
    nut = mf.Manifold.cylinder(2.0, 4.58, 4.58, 6).translate([x, 4.8, -33.8])          # 5/16 AF panel nut in the pocket
    rear = mf.Manifold.cylinder(7.0, 2.5, 2.5, 32).translate([x, 4.8, -31.5])          # rear body + crimp, 7 mm
    v = [round(inter(thread, Bm), 3), round(inter(nut, Bm), 3), round(inter(rear, Bm), 3), round(inter(rear+nut, bat), 3), round(inter(rear+nut+thread, pcb), 3), round(inter(rear+nut, Tm), 3)]
    chk(f'SMA {x:+.0f}: thread/nut/rear vs body, vs battery, vs PCB, vs lid', v, max(v) < 0.01)
    room = box(x-2.5, x+2.5, 2.9, 10.5, -24.5, -22.2)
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
    open_ = box(-27.5, -20.2, YF+0.05, 30, ZB0+0.1, ZB1-0.1) if sx < 0 else box(20.2, 27.5, YF+0.05, 30, ZB0+0.1, ZB1-0.1)
    chk(f'{nm}: open to the side and from above (solid in bay space, mm3)', round(inter(open_, Bm)+inter(open_, Tm), 3), inter(open_, Bm)+inter(open_, Tm) < 0.01)
    # the wall + lid inside the bay equals JCMK's original
    diffs = []
    for z in np.arange(ZB0+0.3, ZB1-0.2, 0.75):
        win = sbox(-20.149, 9.01, -17.0, 16.2) if sx < 0 else sbox(17.0, 9.01, 20.149, 16.2)
        a = unary_union([p for p in [secpoly(B, 2, z, 0, 1), secpoly(T.copy().apply_translation([-40.3, 12.55, 0]), 2, z, 0, 1)] if p is not None]).intersection(win)
        o = unary_union([p for p in [secpoly(OB, 2, z, 0, 1), secpoly(OT.copy().apply_translation([-40.3, 12.55, 0]), 2, z, 0, 1)] if p is not None]).intersection(win)
        diffs.append((z, a.symmetric_difference(o).area))
    tab = [d for z, d in diffs if 14.7 < z < 19.1]; rest = [d for z, d in diffs if not 14.7 < z < 19.1]
    chk(f'{nm}: wall + lid section = JCMK original outside the switch tab (max XOR mm2 over {len(rest)} cuts)', round(max(rest), 4), max(rest) < 0.05)
    if sx < 0: chk('left bay: switch tab squared off (the only change vs JCMK, max XOR mm2 per cut)', round(max(tab), 3), max(tab) < 0.6)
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
for y in (-7.0, -3.0, 2.0, 8.0, 12.3):
    for sgn in (1, -1):
        e = endprof(B, y, sgn, np.concatenate([xs, -xs]))
        chk(f'body end {"+Z" if sgn > 0 else "-Z"} Y={y}: |Z| of face for |X| 19..24.5 (min,max)', (round(np.nanmin(e), 2), round(np.nanmax(e), 2)), np.nanmin(e) > 37.85)
Tl2 = T.copy(); Tl2.apply_translation([-40.3, 0, 0])
for y in (0.3, 2.0):
    e = endprof(Tl2, y, 1, np.concatenate([xs, -xs]))
    chk(f'lid end Y={y}: |Z| for |X| 19..24.5 (min,max)', (round(np.nanmin(e), 2), round(np.nanmax(e), 2)), np.nanmin(e) > 37.85)
print('== 12. back panel text ==')
bot = B.bounds[0, 1]
t1 = secpoly(B, 1, bot+0.3, 0, 2); t2 = secpoly(B, 1, bot+0.7, 0, 2)
hol = [Polygon(i) for g in (t1.geoms if hasattr(t1, 'geoms') else [t1]) for i in g.interiors]
txt = unary_union([h for h in hol if -36 < h.centroid.y < -26])
chk('LAPUTA debossed: letter area at 0.3 above the back face (mm2) / text box X,Z', (round(txt.area, 1), np.round(txt.bounds, 1).tolist()), txt.area > 40)
hol2 = [Polygon(i) for g in (t2.geoms if hasattr(t2, 'geoms') else [t2]) for i in g.interiors if -36 < Polygon(i).centroid.y < -26]
chk('text depth 0.6: nothing of it at 0.7 / back panel left under it (mm)', (len(hol2), round(-7.3-(bot+0.6), 2)), len(hol2) == 0 and -7.3-(bot+0.6) >= 0.8)
print('== 13. bay floors ==')
for sx in (1, -1):
    r = secpoly(B, 2, 5.0, 0, 1); ln = LineString([(sx*24, -10), (sx*24, 20)]).intersection(r)
    gs = [g for g in (ln.geoms if hasattr(ln, 'geoms') else [ln]) if not g.is_empty]
    chk(f'{"right" if sx > 0 else "left"} bay floor at X={sx*24}, Z=5: solid Y ranges', [tuple(np.round(g.bounds[1::2], 2)) for g in gs], any(abs(g.bounds[3]-YF) < 0.02 for g in gs))
print('\nSUMMARY', sum(1 for v in res.values() if v[1]), 'pass /', len(res))
print('FAILS', [k for k, v in res.items() if not v[1]])
