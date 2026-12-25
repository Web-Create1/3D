"""Check the v5 SD-card G-code for the Creality CR-5 Pro H before it goes on the card.
Writes versions/v5-finger-bays-abs/gcode_check.txt and gcode-cr5proh/support_map.png.
Run: python3 scripts/gcode_check_v5.py   (after slice_v5.py)"""
import os, re, json, zipfile, hashlib
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
V5 = os.path.join(ROOT, 'versions', 'v5-finger-bays-abs'); SD = os.path.join(V5, 'sd-card'); G = os.path.join(V5, 'gcode-cr5proh')
REP = json.load(open(os.path.join(G, 'slice_report.json')))
BED = (5, 295, 5, 220, 380)          # CR-5 Pro H usable XY and max Z
EXPECT = {'V5BODYA': ('ABS', True), 'V5LIDP': ('PLA', False), 'V5LIDA': ('ABS', False), 'V5ALLA': ('ABS', True)}   # material, has supports
TEMP = {'ABS': dict(noz={240, 245}, bed={100}, fan_max=64), 'PLA': dict(noz={205, 210}, bed={60}, fan_max=255)}
lines, npass, nfail = [], 0, 0
def check(ok, msg, val=''):
    global npass, nfail
    npass += bool(ok); nfail += (not ok); lines.append(f"{'PASS' if ok else 'FAIL'} {msg}: {val}")

def parse(path):
    typ = ''; x = y = z = 0.0; seg = []; first_ext = None; heads = []
    for i, l in enumerate(open(path, errors='ignore')):
        if l.startswith(';TYPE:'): typ = l[6:].strip(); continue
        if l.startswith(';Z:'): z = float(l[3:]); continue
        if l[:4] in ('G28 ', 'G28\n', 'G29 ', 'G29\n') or l.startswith(('M190', 'M109')): heads.append((i, l.split(';')[0].strip()))
        if l.startswith(('G0 ', 'G1 ')):
            mx = re.search(r'X([-\d.]+)', l); my = re.search(r'Y([-\d.]+)', l); me = re.search(r'E([-\d.]+)', l)
            nx = float(mx.group(1)) if mx else x; ny = float(my.group(1)) if my else y
            if me and float(me.group(1)) > 0 and (mx or my):
                if first_ext is None: first_ext = i
                seg.append((x, y, nx, ny, z, typ, float(me.group(1))))
            x, y = nx, ny
    return seg, first_ext, heads

fig, axs = plt.subplots(1, 2, figsize=(12, 6.4))
for name, (mat, sup) in EXPECT.items():
    p = os.path.join(SD, f'{name}.gcode'); lines.append(f'\n== {name}.gcode ({mat}) ==')
    check(os.path.exists(p), 'file on the SD folder', os.path.relpath(p, ROOT))
    t = open(p, errors='ignore').read()
    check(len(name) <= 8 and name.isupper() and ' ' not in name, 'name is short, upper case, no spaces (old FAT/8.3 menus)', f'{name}.gcode')
    xs = [float(v) for v in re.findall(r'^G[01] [^;\n]*?X([-\d.]+)', t, re.M)]; ys = [float(v) for v in re.findall(r'^G[01] [^;\n]*?Y([-\d.]+)', t, re.M)]
    zs = [float(v) for v in re.findall(r'^G[01] [^;\n]*?Z([-\d.]+)', t, re.M)]
    check(min(xs) >= BED[0] - 0.01 and max(xs) <= BED[1] and min(ys) >= BED[2] - 0.01 and max(ys) <= BED[3] and max(zs) <= BED[4],
          'every move inside the CR-5 Pro H bed 5..295 x 5..220, Z<=380', f'X {min(xs):.1f}..{max(xs):.1f}, Y {min(ys):.1f}..{max(ys):.1f}, Zmax {max(zs):.1f}')
    seg, first_ext, heads = parse(p)
    order = [h for _, h in heads if _ < (first_ext or 0)]
    check(any(h.startswith('M190') for h in order) and 'G28' in order and 'G29' in order and order.index('G28') < order.index('G29')
          and any(h.startswith('M109') for h in order), 'start: bed heats, G28 home, G29 probes the hot bed, nozzle heats, before any extrusion', order[:7])
    noz = {int(v) for v in re.findall(r'^M10[49] S(\d+)', t, re.M)} - {0, 150}; bed = {int(v) for v in re.findall(r'^M1[49]0 S(\d+)', t, re.M)} - {0}
    fan = [int(v) for v in re.findall(r'^M106 S(\d+)', t, re.M)]
    check(noz == TEMP[mat]['noz'] and max(bed) in TEMP[mat]['bed'] and max(fan or [0]) <= TEMP[mat]['fan_max'],
          f'{mat} temperatures (nozzle, bed, max fan 0-255)', (sorted(noz), sorted(bed), max(fan or [0])))
    check(t.rstrip().endswith('; prusaslicer_config = end') and 'M84' in t and re.search(r'^M104 S0', t, re.M) is not None,
          'file complete: end G-code turns heaters off and motors off', '')
    fl = float(re.search(r'^; first_layer_height = ([\d.]+)', t, re.M).group(1)); lh = float(re.search(r'^; layer_height = ([\d.]+)', t, re.M).group(1))
    per = int(re.search(r'^; perimeters = (\d+)', t, re.M).group(1))
    check(fl == 0.2 and lh == 0.2 and per == 4, 'first layer / layer / perimeters', (fl, lh, per))
    r = REP['plates'][name]; supg = r['support_g']
    if sup:
        check(supg > 0 and r['support_share_under_bay_floors'] >= 0.9, 'supports: present, >= 90 % of them under the two bay floors (enforcers)',
              f"{supg} g, {r['support_share_under_bay_floors']*100:.0f} % under the bay floors, Z {r['support_z_range']}")
    else:
        check(supg == 0, 'no supports on this plate', supg)
    lines.append(f"   filament {r['grams']} g ({r['metres']} m), print time {r['time']}, plate {r['plate_bbox_mm']} mm")
    if name in ('V5BODYA', 'V5ALLA'):
        ax = axs[0 if name == 'V5BODYA' else 1]
        for (a, b, c, d, z, ty, e) in seg:
            if z <= 0.21: ax.plot([a, c], [b, d], color='#c9b8e3', lw=0.4)
            elif ty == 'External perimeter' and abs(z - 10.0) < 0.11: ax.plot([a, c], [b, d], color='#5a3f8a', lw=0.6)
            elif ty.startswith('Support'): ax.plot([a, c], [b, d], color=plt.cm.viridis((z - 2) / 14), lw=0.5)
        ax.set_aspect('equal'); ax.set_xlabel('bed X (mm)'); ax.set_ylabel('bed Y (mm)')
        ax.set_title(f'{name}: support (colour = height 2 -> 16 mm)\nlight = first layer + brim, dark = outer wall at z = 10 mm', fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(G, 'support_map.png'), dpi=110)

lines.append('\n== SD bundle ==')
with zipfile.ZipFile(os.path.join(V5, 'MMv5-sd-card.zip')) as z:
    same = all(hashlib.sha256(z.read(n)).hexdigest() == hashlib.sha256(open(os.path.join(SD, n), 'rb').read()).hexdigest() for n in z.namelist())
    check(sorted(z.namelist()) == sorted(f'{n}.gcode' for n in EXPECT) and same, 'MMv5-sd-card.zip holds exactly the 4 SD files, byte-identical', z.namelist())
lines.append('\n== orientation study (body alone, ABS, same settings, auto organic supports) ==')
for k, v in REP['orientation_study'].items():
    lines.append(f"   {k:28s} {v['grams']:6.2f} g  support {v['support_g']:4.2f} g  {v['time']:>12s}  height {v['height_mm']:5.1f} mm  bed contact {v['bed_contact_mm2']:6.0f} mm2")
lines.append(f'\nSUMMARY {npass} pass, {nfail} fail')
open(os.path.join(V5, 'gcode_check.txt'), 'w').write('\n'.join(lines).lstrip() + '\n'); print('\n'.join(lines))
