"""Check the v6 SD-card G-code for the Creality CR-5 Pro H before it goes on the card.
Reads the G-code itself (not the slicer's summary): bed limits, start order, temperatures, fan, end, no supports, layers complete,
part count on the plate, no line laid in mid-air, zip identical.
Writes versions/v6-capital-i/gcode_check.txt and gcode-cr5proh/toolpaths.png, or gcode_check_pla.txt and toolpaths-pla.png with --pla.
Run: python3 scripts/gcode_check_v6.py [--pla]   (after slice_v6.py with the same option; about 20 s)"""
import os, sys, re, json, zipfile, hashlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from shapely import points
from shapely.geometry import LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
V6 = os.path.join(ROOT, 'versions', 'v6-capital-i'); G = os.path.join(V6, 'gcode-cr5proh'); PLA = '--pla' in sys.argv; SD = os.path.join(V6, 'sd-card-pla' if PLA else 'sd-card')
BED = (5, 295, 5, 220, 380)                                   # CR-5 Pro H usable XY and max Z
EXPECT = {'V6TEST': 3, 'V6ALL': 9, 'V6BODY': 1, 'V6REST': 8}   # separate parts on each plate
TOP = {'V6ALL': 21.15, 'V6BODY': 21.15, 'V6TEST': 11.0, 'V6REST': 9.15}     # tallest part, mm
NOZ, BEDT, FAN_MAX = {200, 220, 235}, 100, 64   # the nozzle climbs in steps, and prints at the highest
ZIP, REPORT, OUT, PIC, ALL = 'MMv6-sd-card.zip', 'slice_report.json', 'gcode_check.txt', 'toolpaths.png', 'V6ALL'
if PLA:
    EXPECT, TOP = ({k.replace('V6', 'PLA-'): v for k, v in d.items()} for d in (EXPECT, TOP)); NOZ, BEDT, FAN_MAX = {205, 210}, 60, 255
    ZIP, REPORT, OUT, PIC, ALL = 'MMv6-sd-card-PLA.zip', 'slice_report_pla.json', 'gcode_check_pla.txt', 'toolpaths-pla.png', 'PLA-ALL'

def parse(path):
    """every extruding XY move after the purge line: x0, y0, x1, y1, z, type index, width, E"""
    x = y = z = 0.0; w = 0.45; typ = ''; seg = []; types = []; first = None; heads = []; xy = [9e9, -9e9, 9e9, -9e9, 0]; brk = 0; neg_z = 0
    num = {k: re.compile(k + r'(-?[\d.]+)') for k in 'XYZEF'}
    for i, l in enumerate(open(path, errors='ignore')):
        if l[0] == ';':
            if l.startswith(';TYPE:'): typ = l[6:].strip()
            elif l.startswith(';WIDTH:'): w = float(l[7:])
            continue
        c = l.split(';')[0].strip()
        if c.startswith(('G28', 'G29', 'M190', 'M109', 'M140', 'G4')): heads.append((i, c))
        if not c.startswith(('G0 ', 'G1 ')): continue
        v = {k: (float(m.group(1)) if (m := num[k].search(c)) else None) for k in 'XYZE'}
        if v['Z'] is not None: z = v['Z']; xy[4] = max(xy[4], z)
        nx = x if v['X'] is None else v['X']; ny = y if v['Y'] is None else v['Y']
        if v['X'] is not None: xy[0] = min(xy[0], nx); xy[1] = max(xy[1], nx)
        if v['Y'] is not None: xy[2] = min(xy[2], ny); xy[3] = max(xy[3], ny)
        if v['E'] and v['E'] > 0 and (nx != x or ny != y):
            if first is None: first = i
            if typ and typ != 'Custom':
                if typ not in types: types.append(typ)
                seg.append((x, y, nx, ny, z, types.index(typ), w, v['E']))
        x, y = nx, ny
    return np.array(seg), types, first, heads, xy

def one(name):
    out = []; ck = lambda ok, m, v='': out.append((bool(ok), m, v)); n_parts = EXPECT[name]
    p = os.path.join(SD, name + '.gcode'); t = open(p, errors='ignore').read()
    ck(len(name) <= 8 and name.isupper() and ' ' not in name, 'name is short, upper case, no spaces (old FAT / 8.3 menus)', name + '.gcode')
    S, types, first, heads, b = parse(p)
    ck(b[0] >= BED[0] - 0.01 and b[1] <= BED[1] and b[2] >= BED[2] - 0.01 and b[3] <= BED[3] and b[4] <= BED[4], 'every move is inside the CR-5 Pro H bed 5..295 x 5..220, Z <= 380',
       f'X {b[0]:.1f}..{b[1]:.1f}, Y {b[2]:.1f}..{b[3]:.1f}, Z max {b[4]:.1f}')
    o = [h for i, h in heads if i < first]
    ck(o == ([f'M140 S{BEDT}', f'M190 S{BEDT}'] + ['G28', 'G29'] + ([f'M109 S{max(NOZ)}'] if PLA else ['M140 S80'] + [f'M109 S{n}' for n in sorted(NOZ)]) + [f'M190 S{BEDT}']), 'start: bed heats, home, probe the hot bed, nozzle heats, then the first plastic', o)
    noz = {int(v) for v in re.findall(r'^M10[49] S(\d+)', t, re.M)} - {0, 150}; bed = {int(v) for v in re.findall(r'^M1[49]0 S(\d+)', t, re.M)} - {0}; fan = max([int(float(v)) for v in re.findall(r'^M106 S([\d.]+)', t, re.M)] or [0])
    if PLA:
        ck(noz == NOZ and bed == {60}, 'PLA: nozzle 210 then 205 C, bed 60 C', (sorted(noz), sorted(bed)))
        at, now, zf, typ = {}, 0.0, 0.0, 'Custom'           # fan setting at every line of plastic, by height
        for l in t.splitlines():
            if l.startswith(';TYPE:'): typ = l[6:].strip()
            elif l.startswith('M106'): now = float(re.search(r'S([\d.]+)', l).group(1))
            elif l.startswith('M107'): now = 0.0
            elif l.startswith('G1 '):
                if (m := re.search(r' Z([\d.]+)', l)): zf = float(m.group(1))
                if typ != 'Custom' and re.search(r' [XY]', l) and re.search(r' E\.?\d', l): at.setdefault(zf, set()).add(now)
        one_, rest = at.pop(0.2), set().union(*at.values())
        ck(one_ == {0.0} and rest == {255.0}, 'PLA: at every line of plastic the fan is off on the first layer and at 100 % (255) above it', f'first layer {sorted(one_)}, the other {len(at)} layers {sorted(rest)}')
        ck('; filament_type = PLA' in t and not re.search(r'\bABS\b', t), 'sliced as PLA, and the word ABS is nowhere in the file', 'yes')
    else:
        ck(noz == NOZ and bed == {80, BEDT} and fan <= FAN_MAX, 'ABS: nozzle 235 C, bed 100 C, resting at 80 C only while the nozzle climbs, fan never over 25 % (64 of 255)', (sorted(noz), sorted(bed), fan))
        ck('; filament_type = ABS' in t, 'sliced as ABS', 'yes')
    ck(t.rstrip().endswith('; prusaslicer_config = end') and re.search(r'^M104 S0', t, re.M) and re.search(r'^M140 S0', t, re.M) and 'M84' in t, 'file is complete: the end turns both heaters and the motors off', '')
    cf = lambda k: re.search(r'^; %s = (.+)' % k, t, re.M).group(1)
    ck((cf('first_layer_height'), cf('layer_height'), cf('perimeters'), cf('support_material')) == ('0.2', '0.2', '4', '0'), 'first layer / layer / walls / supports', (cf('first_layer_height'), cf('layer_height'), cf('perimeters'), 'off'))
    ck(not any(q.startswith('Support') for q in types), 'no support plastic anywhere in the file', types)
    zs = np.unique(np.round(S[:, 4], 2)); step = np.diff(zs)
    ck(abs(zs[0] - 0.2) < 0.01 and step.max() < 0.21 and abs(zs[-1] - TOP[name]) <= 0.21, 'layers run from 0.2 mm to the top with none missing', f'{len(zs)} layers, {zs[0]} to {zs[-1]} mm (part {TOP[name]})')
    solid = np.isin(S[:, 5], [i for i, q in enumerate(types) if not q.startswith('Skirt')])
    def blobs(z):
        s = S[(np.abs(S[:, 4] - z) < 0.01) & solid]; u = unary_union([LineString([q[:2], q[2:4]]).buffer(q[6]/2 + 0.02, quad_segs=2) for q in s])
        return sorted((q.area for q in (u.geoms if hasattr(u, 'geoms') else [u]) if q.area > 1), reverse=True)
    a1, a5 = blobs(0.2), blobs(1.0)
    ck(len(a5) == n_parts, 'separate parts on the plate, counted at 1 mm', f'{len(a5)}; plastic on the bed {sum(a1):.0f} mm2, smallest part {min(a5):.0f} mm2')
    br = S[S[:, 5] == types.index('Skirt/Brim')]; ck(np.abs(br[:, 4] - 0.2).max() < 0.01 and len(br) > 50, 'brim on the first layer', f'{br[:, 7].sum():.0f} mm of filament')
    # follow every continuous line of plastic: how far does it run with nothing under it?
    lay = {float(z): S[(np.abs(S[:, 4] - z) < 0.01) & solid] for z in zs}
    trees = {z: STRtree([LineString([q[:2], q[2:4]]) for q in s]) for z, s in lay.items()}
    lost, span, at = [], 0.0, None
    for k in range(1, len(zs)):
        z, s = float(zs[k]), lay[float(zs[k])]; below = [trees[float(zs[k-1])]]
        cut = np.r_[True, np.hypot(*(s[1:, :2] - s[:-1, 2:4]).T) > 0.01]; ln = np.hypot(*(s[:, 2:4] - s[:, :2]).T)
        m = np.maximum(1, np.ceil(ln / 0.4).astype(int)); idx = np.repeat(np.arange(len(s)), m); f = np.concatenate([(np.arange(q) + 0.5) / q for q in m])
        pts = points(s[idx, :2] + (s[idx, 2:4] - s[idx, :2]) * f[:, None]); ok = np.zeros(len(pts), bool)
        for tr in below: ok[np.unique(tr.query(pts, predicate='dwithin', distance=0.45)[0])] = True
        d = (ln / m)[idx]; path = np.cumsum(cut)[idx]; h = np.degrees(np.arctan2(*(s[:, 2:4] - s[:, :2]).T[::-1])); turn = np.r_[180, np.abs((np.diff(h) + 180) % 360 - 180)]; leg = np.cumsum(cut | (turn > 60))[idx]
        run = 0.0; last = None; free = {}
        for q in np.flatnonzero(~ok) if ok.any() else range(len(ok)):
            run = run + d[q] if last is not None and q == last + 1 and leg[q] == leg[last] else d[q]; last = q; free[path[q]] = free.get(path[q], 0) + d[q]
            if run > span: span, at = run, (z, round(float(pts[q].x), 1), round(float(pts[q].y), 1))
        tot = np.bincount(path, weights=d)
        lost += [(z, round(float(v), 1), *np.round(np.array([pts[int(np.argmax(path == p))].x, pts[int(np.argmax(path == p))].y]), 1).tolist()) for p, v in free.items() if v > tot[p] - 0.01 and v > 1.0]
    ck(not lost, 'no line of plastic is laid with nothing at all under it (z, length, bed X, bed Y)', lost[:6] or 'none')
    ck(span <= 10, 'longest straight stretch with nothing under it (mm), an easy bridge up to 10', f'{span:.1f} at z, bed X, bed Y = {at}')
    r = json.load(open(os.path.join(G, REPORT)))['plates'][name]
    info = f"   filament {r['grams']} g ({r['metres']} m), print time {r['time']}"
    pic = S[np.isin(np.round(S[:, 4], 1), [0.2, 6.0, 12.4, 20.0])] if name == ALL else None
    return name, out, info, pic, types

if __name__ == '__main__':
    lines, npass, nfail = [], 0, 0
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, EXPECT))
    for name, out, info, pic, types in R:
        lines.append(f'\n== {name}.gcode ({"PLA" if PLA else "purple ABS"}) ==')
        for ok, m, v in out: npass += ok; nfail += not ok; lines.append(f"{'PASS' if ok else 'FAIL'} {m}: {v}")
        lines.append(info)
        if pic is not None:
            fig, axs = plt.subplots(2, 2, figsize=(13, 9.2)); col = {'External perimeter': '#5b2c96', 'Perimeter': '#9a68d6', 'Bridge infill': '#d9482b', 'Skirt/Brim': '#c9c4d2', 'Overhang perimeter': '#d9482b'}
            for ax, (z, ttl) in zip(axs.flat, ((0.2, 'First layer with brim. LAPUTA reads mirrored here'), (6.0, '6 mm: ribs, thin skins, battery room; the cover on the right'), (12.4, '12.4 mm: above the battery only the two ends go on, so it can drop in'), (20.0, '20 mm: board seats and threaded screw holes'))):
                s = pic[np.abs(pic[:, 4] - z) < 0.06]; ax.add_collection(LineCollection([[q[:2], q[2:4]] for q in s], colors=[col.get(types[int(q[5])], '#e0a92f') for q in s], linewidths=1.1))
                ax.set_aspect('equal'); ax.autoscale(); ax.set_title(ttl, fontsize=11); ax.set_xlabel('bed X (mm)'); ax.set_ylabel('bed Y (mm)')
            fig.suptitle(ALL + '.gcode, four layers read back from the file', fontsize=13); fig.tight_layout(); fig.savefig(os.path.join(G, PIC), dpi=130)
    lines.append('\n== SD card bundle ==')
    with zipfile.ZipFile(os.path.join(V6, ZIP)) as z:
        h = lambda b: hashlib.sha256(b).hexdigest(); same = all(h(z.read(n)) == h(open(os.path.join(SD, n), 'rb').read()) for n in z.namelist())
        ok = sorted(z.namelist()) == sorted(n + '.gcode' for n in EXPECT) and same; npass += ok; nfail += not ok
        lines.append(f"{'PASS' if ok else 'FAIL'} {ZIP} holds exactly the 4 SD files, byte for byte: {z.namelist()}")
    st = json.load(open(os.path.join(G, REPORT))).get('body_study')
    if st:
        lines.append('\n== body sliced other ways (same ABS settings; tilted and upside-down rows with automatic supports) ==')
        for k, v in st.items(): lines.append(f"   {k:32s} {v['grams']:6.2f} g  support {v['support_g']:5.2f} g  {v['time']:>12s}  height {v['height_mm']:5.1f} mm  on the bed {v['bed_contact_mm2']:5.0f} mm2")
    lines.append(f'\nSUMMARY {npass} pass, {nfail} fail')
    open(os.path.join(V6, OUT), 'w').write('\n'.join(lines).lstrip() + '\n'); print('\n'.join(lines))
