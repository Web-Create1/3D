"""Slice v5 for the Creality CR-5 Pro (300x225x380): case plate (body + lid) and a 6-screw plate, PLA and PETG."""
import sys, os, re, subprocess, numpy as np, trimesh; os.chdir('/home/claude/work')
B = trimesh.load('out7/MarauderMiniv3-Bottom-3000mAh-v5.stl'); T = trimesh.load('out7/MarauderMiniv3-Top-3000mAh-v5.stl')
S6 = trimesh.load('out7/MarauderMiniv3-Screws-x6-v5.stl')
def place(m, R, cx, cy):
    m = m.copy(); m.apply_transform(R); m.apply_translation([cx-m.bounds[:, 0].mean(), cy-m.bounds[:, 1].mean(), -m.bounds[0, 2]]); return m
RB = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])   # body: floor (back panel) on the bed
RT = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])   # lid: outer face on the bed
plate = trimesh.util.concatenate([place(B, RB, 150-32, 112.5), place(T, RT, 150+32, 112.5)])
plate.export('gcode/plate_v5_case.stl'); s6 = place(S6, np.eye(4), 150, 112.5); s6.export('gcode/plate_v5_screws.stl')
jobs = [('MMv5_case_PLA', 'plate_v5_case.stl', 'pla.ini', []), ('MMv5_case_PETG', 'plate_v5_case.stl', 'petg.ini', []),
        ('MMv5_screws_PLA', 'plate_v5_screws.stl', 'pla.ini', ['--layer-height', '0.12', '--first-layer-height', '0.2', '--fill-density', '100%', '--fill-pattern', 'rectilinear', '--brim-width', '3', '--perimeters', '3']),
        ('MMv5_screws_PETG', 'plate_v5_screws.stl', 'petg.ini', ['--layer-height', '0.12', '--first-layer-height', '0.2', '--fill-density', '100%', '--fill-pattern', 'rectilinear', '--brim-width', '3', '--perimeters', '3'])]
for name, stl, fil, extra in jobs:
    out = f'gcode/{name}.gcode'
    r = subprocess.run(['xvfb-run', '-a', 'prusa-slicer', '--export-gcode', '--load', 'gcode/cr5pro_v5.ini', '--load', f'gcode/{fil}', *extra,
                        '--dont-arrange', '-o', out, f'gcode/{stl}'], capture_output=True, text=True)
    if r.returncode: print(name, 'FAILED', (r.stdout+r.stderr)[-400:]); continue
    g = open(out).read()
    xs, ys = [], []; started = False
    for L in g.split('\n'):
        if L.startswith(';LAYER_CHANGE'): started = True
        if started and L.startswith('G1') and ' E' in L:
            mx = re.search(r'X([-\d.]+)', L); my = re.search(r'Y([-\d.]+)', L)
            if mx: xs.append(float(mx.group(1)))
            if my: ys.append(float(my.group(1)))
    zs = [float(z) for z in re.findall(r'^;Z:([\d.]+)', g, re.M)]
    tm = re.search(r'estimated printing time \(normal mode\) = (.*)', g); fil_g = re.search(r'filament used \[g\] = ([\d.]+)', g)
    types = re.findall(r'^;TYPE:(.*)$', g, re.M)
    print(f'{name}: X {min(xs):.1f}..{max(xs):.1f}  Y {min(ys):.1f}..{max(ys):.1f}  Zmax {max(zs):.2f}  layers {len(zs)}  time {tm.group(1) if tm else "?"}  '
          f'filament {fil_g.group(1) if fil_g else "?"} g  support blocks {sum(1 for t in types if t.startswith("Support"))}  bridge blocks {sum(1 for t in types if "ridge" in t)}  '
          f'size {os.path.getsize(out)/1e6:.1f} MB  flavor {re.search(r"gcode_flavor = (.*)", g).group(1)}')
