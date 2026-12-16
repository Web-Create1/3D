"""Final pre-print check for v4: printability (in print orientation) + ergonomics (fingernail reach, plug, wrench, screws).
Design frame: X width, Y up (lid on top), Z length (+Z = USB-C end). Lid file centred at X=40.3; assemble with (-40.3, +12.55, 0).
Print orientation: body floor-down (design Y -> print Z); lid face-down (outer face Y=3.6 on the bed)."""
import sys; sys.path.insert(0, "/home/claude/scripts")
from lib import *
from mf import *
import manifold3d as mf
from shapely.geometry import Polygon, MultiPolygon, Point, box as sbox
from shapely.ops import unary_union
OUTD = 'out6'
B = load(f'{OUTD}/MarauderMiniv3-Bottom-3000mAh-v4.stl'); T = load(f'{OUTD}/MarauderMiniv3-Top-3000mAh-v4.stl')
log = open(f'{OUTD}/final_check.txt', 'w')
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); log.write(s+'\n')
res = []
def chk(name, val, ok, note=''):
    res.append((name, ok)); P(('PASS ' if ok else ('WARN ' if ok is None else 'FAIL '))+name+': '+str(val)+(('  -- '+note) if note else ''))

# ---------- print orientation ----------
def to_print(M, kind):
    m = M.copy()
    if kind == 'body':   # Rx(+90): (x,y,z) -> (x,-z,y)  floor (Y=-5) to the bed
        m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]))
    else:                # Rx(-90): (x,y,z) -> (x,z,-y)  outer face (Y=3.6) to the bed
        m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]))
    m.apply_translation([-m.bounds[0, 0], -m.bounds[0, 1], -m.bounds[0, 2]])
    return m
def back(kind, M, x, y, z):  # print coords -> design coords (for reporting)
    if kind == 'body': return (round(x+M.bounds[0, 0], 1), round(z-5.0, 1), round(-(y+0) - (-M.bounds[1, 2]), 1))
    return (round(x+M.bounds[0, 0]-40.3, 1), round(3.6-z, 1), round(y+M.bounds[0, 2], 1))

def layers(m, h=0.2, first=0.2):
    zs = np.concatenate([[first*0.5], np.arange(first+h*0.5, m.bounds[1, 2], h)])
    secs = m.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=zs)
    out = []
    for z, s in zip(zs, secs):
        if s is None: out.append((z, Polygon())); continue
        polys = [p for p in s.polygons_full if p.area > 1e-4]
        out.append((z, unary_union(polys) if polys else Polygon()))
    return out

def parts(g):
    return [] if g.is_empty else (list(g.geoms) if hasattr(g, 'geoms') else [g])

for kind, M in (('body', B), ('lid', T)):
    m = to_print(M, kind)
    P(f'\n== PRINT: {kind}  ({"floor down" if kind == "body" else "outer face down"}) ==')
    chk(f'{kind}: fits CR-5 Pro bed 300 x 225 x 380', tuple(np.round(m.extents, 2)), bool(np.all(m.extents < [300, 225, 380])))
    L = layers(m)
    chk(f'{kind}: first-layer contact area (mm2)', round(L[0][1].area, 1), L[0][1].area > 500)
    # floating islands: a part of layer n that touches nothing in layer n-1
    islands = []
    for (z0, a), (z1, b) in zip(L[:-1], L[1:]):
        for p in parts(b):
            if p.area > 0.05 and p.intersection(a.buffer(0.05)).area < 0.01:
                c = p.centroid; islands.append((round(z1, 2), back(kind, M, c.x, c.y, z1), round(p.area, 2)))
    chk(f'{kind}: islands starting in mid-air (z, design xyz, area)', islands if islands else 'none', len(islands) == 0)
    # unsupported overhang per layer: area of layer n outside layer n-1 grown by 0.3 mm (~45 deg at 0.2 mm layers)
    regs = []
    for (z0, a), (z1, b) in zip(L[:-1], L[1:]):
        u = b.difference(a.buffer(0.3))
        for p in parts(u):
            if p.area > 0.4:
                c = p.centroid; bb = p.bounds
                regs.append(dict(z=round(z1, 2), area=round(p.area, 2), c=back(kind, M, c.x, c.y, z1), w=round(min(bb[2]-bb[0], bb[3]-bb[1]), 1), l=round(max(bb[2]-bb[0], bb[3]-bb[1]), 1), poly=p))
    tot = sum(r['area'] for r in regs)
    P(f'   overhang regions > 0.4 mm2 beyond a 0.3 mm/layer step: {len(regs)}, total {tot:.1f} mm2')
    for r in sorted(regs, key=lambda r: -r['area'])[:14]:
        P(f"     z={r['z']:6.2f}  area={r['area']:7.2f}  size {r['w']} x {r['l']} mm  at design (x,y,z)={r['c']}")
    globals()[f'REGS_{kind}'] = regs; globals()[f'L_{kind}'] = L; globals()[f'M_{kind}'] = m
    # thin walls inside a layer: morphological opening by 0.4 mm removes anything narrower than 0.8 mm (2 lines of 0.4)
    thin = []
    for z, g in L[1::3]:
        lost = g.difference(g.buffer(-0.2).buffer(0.2))       # < 0.4 mm: risk of being dropped
        for p in parts(lost):
            bb = p.bounds
            if p.area > 0.25 and max(bb[2]-bb[0], bb[3]-bb[1]) > 1.5:
                c = p.centroid; thin.append((round(z, 1), back(kind, M, c.x, c.y, z), round(p.area, 2)))
    chk(f'{kind}: walls thinner than 0.4 mm (would be dropped by the slicer)', thin[:8] if thin else 'none', len(thin) == 0)
    thin8 = []
    for z, g in L[1::3]:
        lost = g.difference(g.buffer(-0.4).buffer(0.4))
        for p in parts(lost):
            bb = p.bounds
            if p.area > 0.6 and max(bb[2]-bb[0], bb[3]-bb[1]) > 2.0:
                c = p.centroid; thin8.append((round(z, 1), back(kind, M, c.x, c.y, z), round(p.area, 2)))
    chk(f'{kind}: walls 0.4-0.8 mm (single extrusion line, weak)', f'{len(thin8)} spots ' + str(thin8[:6]), None if thin8 else True)

# ---------- ergonomics ----------
P('\n== ERGONOMICS ==')
Bm = to_mf(B); Tm = to_mf(T).translate([-40.3, 12.55, 0]); A = Bm + Tm
crop = lambda x0, x1, z0, z1: A ^ box(x0, x1, -6, 17, z0, z1)
def frame(u, up):
    u = np.array(u, float); u /= np.linalg.norm(u)
    n = np.array(up, float) - np.dot(up, u)*u
    if np.linalg.norm(n) < 1e-3: n = np.array([-1.0, 0, 0]) - np.dot([-1.0, 0, 0], u)*u
    n /= np.linalg.norm(n); w = np.cross(n, u)
    return u, w, n
# adult index fingertip: 16 wide x 12 thick, rounded tip (ellipsoid 10/8/6), flesh given 0.5 mm of give; nail 0.5 thick, 9 wide
FA, FB, FC, GIVE = 10.0, 8.0, 6.0, 0.5
def finger(nail_out):
    a, b, c = FA-GIVE, FB-GIVE, FC-GIVE
    tip = mf.Manifold.sphere(1.0, 40).scale([a, b, c])
    shaft = mf.Manifold.cylinder(60.0, 1.0, 1.0, 40).scale([c, b, 1]).rotate([0, 90, 0]).translate([-60.0, 0, 0])
    zn = FC-1.0; x0 = FA*np.sqrt(1-(zn/FC)**2)
    nail = box(x0-5.0, x0+nail_out, -4.5, 4.5, zn-0.5, zn)
    return tip+shaft+nail, np.array([x0+nail_out, 0.0, zn-0.25])
def reach(Acrop, target, push_dir_x, nail_out, keep=0.6):
    """Can the nail tip reach `target` from outside the -X / +X side?  Sweep approach elevation/yaw and nail up/down."""
    F, tip = finger(nail_out); ok = []
    for el in range(0, 91, 10):
        for az in (-40, -20, 0, 20, 40):
            e, z = np.radians(el), np.radians(az)
            u = np.array([push_dir_x*np.cos(e)*np.cos(z), -np.sin(e), np.cos(e)*np.sin(z)])
            for side, up in (('nail up', (0, 1, 0)), ('nail down', (0, -1, 0))):
                uu, w, n = frame(u, up)
                R = np.column_stack([uu, w, n]); t = np.array(target) - R @ tip
                Fw = F.transform(np.column_stack([R, t]).tolist())
                hit = (Fw ^ Acrop) - mf.Manifold.sphere(keep, 24).translate(list(target))
                v = hit.volume()
                if v < 0.3: ok.append((el, az, side, round(v, 2)))
    return ok
Aleft = crop(-35, -10, -20, 30)
for nail in (1.0, 0.0):
    ok = reach(Aleft, (-20.45, 9.95, -1.92), +1, nail)
    els = sorted(set(o[0] for o in ok))
    chk(f'SD push-in (card tail X=-20.4, Y 9.45..10.45) with {nail:.0f} mm of nail: reachable poses', f'{len(ok)} of 110; elevations {els}', len(ok) > 0 if nail > 0 else (True if ok else None),
        'flesh only, no nail' if nail == 0 else '')
for zt in (15.6, 18.2):
    ok = reach(Aleft, (-21.2, 10.1, zt), +1, 1.0)
    chk(f'power switch: nail on actuator side at Z={zt} (slide range 15.6..18.2)', f'{len(ok)} of 110 poses; elevations {sorted(set(o[0] for o in ok))}', len(ok) > 0)
# ejected card: push-push sockets throw the card out ~3-4 mm
card_out = box(-24.4, -9.4, 9.45, 10.45, -7.42, 3.58)
expo = 24.4-20.15
chk('ejected card (tail ~X=-24.4): exposed length past the wall, clear above to drag it out', (round(expo, 2), 'mm; solid above it (mm3)', round(((box(-24.4, -20.2, 10.45, 30, -7.42, 3.58)) ^ A).volume(), 3)),
    ((box(-24.4, -20.2, 10.45, 30, -7.42, 3.58)) ^ A).volume() < 0.01)
# right-bay pin holes: paperclip (1.0 mm) straight in, with a hand coming from the side
for z in (0.81, 7.42, 14.03):
    clip = mf.Manifold.cylinder(40, 0.5, 0.5, 24).rotate([0, -90, 0]).translate([60, 10.5, z])
    v = (clip ^ (A ^ box(20.3, 99, -9, 30, -50, 50))).volume()
    chk(f'pin hole Z={z}: 1.0 mm paperclip path from 40 mm out', round(v, 3), v < 0.01)
# USB-C: overmold room in the end wall (USB-IF max overmold 12.35 x 6.5; plug shell 8.25 x 2.4)
P('   USB-C opening (holes in the +Z end wall, body+lid):')
fits = []
for z in (37.8, 37.4, 37.0, 36.6):
    s = unary_union([q for q in (secpoly(B, 2, z, 0, 1), secpoly(T.copy().apply_translation([-40.3, 12.55, 0]), 2, z, 0, 1)) if q is not None])
    hole = sbox(-14, -2, 14, 17.0).difference(s)
    hs = [h for h in parts(hole) if h.area > 5 and h.bounds[1] > -2.5 and h.bounds[3] < 16.6]
    for h in hs:
        bb = h.bounds; P(f'     Z={z}: opening X {bb[0]:.2f}..{bb[2]:.2f} ({bb[2]-bb[0]:.2f} wide)  Y {bb[1]:.2f}..{bb[3]:.2f} ({bb[3]-bb[1]:.2f} tall)')
    if hs:
        h = max(hs, key=lambda q: q.area); c = h.centroid
        fits.append((z, sbox(c.x-6.175, c.y-3.25, c.x+6.175, c.y+3.25).difference(h).area))
chk('USB-C: a 12.35 x 6.5 mm max-size overmold fits the opening at each depth (area outside, mm2)', [(z, round(a, 2)) for z, a in fits],
    None if any(a > 0.5 for _, a in fits) else True, 'JCMK original end wall, unchanged; bulky cables may need a slimmer plug' if any(a > 0.5 for _, a in fits) else '')
# SMA: tool and finger room on the -Z face
for sx in (1, -1):
    x = sx*14.0
    P(f'   SMA {x:+.0f}: centre to side edge {27.55-abs(x):.2f} mm, to bottom {4.8+5.0:.2f}, to top {16.15-4.8:.2f}, to other SMA {28.0:.1f}')
ant = mf.Manifold.cylinder(30, 5.0, 5.0, 48).translate([14, 4.8, -38.0-30.05]) + mf.Manifold.cylinder(30, 5.0, 5.0, 48).translate([-14, 4.8, -38.0-30.05])
chk('SMA: two Ø10 knurled antenna/cable couplings vs case and each other (gap between them mm)', (round((ant ^ A).volume(), 3), 28.0-10.0), (ant ^ A).volume() < 0.01 and 28-10 > 15)
# M3 countersunk heads: how far a head sits proud of the 6.3 countersink
for nm, dk in (('ISO 7046 Phillips (dk 5.5)', 5.5), ('DIN 7991 hex (dk 6.0)', 6.0), ('ISO 10642 hex (dk 6.72 max)', 6.72)):
    proud = max(0.0, (dk-6.3)/2)
    chk(f'M3 flat head {nm}: sits proud of the faceplate by (mm)', round(proud, 2), True if proud < 0.15 else None)
# grip
P(f'   outer size {B.extents[0]:.1f} W x {B.extents[2]:.1f} L x {16.15-B.bounds[0, 1]:.1f} H mm; plan corners R2.5; bay mouths chamfered 1 mm')
P('\nSUMMARY', sum(1 for _, ok in res if ok is True), 'pass,', sum(1 for _, ok in res if ok is None), 'warn,', sum(1 for _, ok in res if ok is False), 'fail of', len(res))
log.close()
