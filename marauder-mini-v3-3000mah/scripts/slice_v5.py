"""Slice v5 for the Creality CR-5 Pro H with PrusaSlicer 2.7 (CLI), and copy SD-card files.
Plates (all in print orientation, shrink-compensated in X/Y only):
  V5BODYA  body                      purple ABS  x1.007
  V5LIDP   lid + 6 printed screws     black PLA   lid x1.003
  V5LIDA   lid + 6 printed screws     purple ABS  lid x1.007
  V5ALLA   body + lid + 6 screws      purple ABS  x1.007 (one print, everything purple)
Writes: sd-card/*.gcode (copy these to the card), MMv5-sd-card.zip, print-ready-stl/*.stl (oriented + shrink-scaled, for any slicer),
gcode-cr5proh/plates/*.3mf (PrusaSlicer plates with the bay-floor support enforcers), gcode-cr5proh/slice_report.json.
Also slices the body alone in four other orientations, to compare material and time (orientation study; G-code not kept).
Run: python3 scripts/slice_v5.py   (needs prusa-slicer on PATH)"""
import os, sys, re, shutil, subprocess, zipfile, json, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
import numpy as np, trimesh
V5 = os.path.join(ROOT, 'versions', 'v5-finger-bays-abs'); G = os.path.join(V5, 'gcode-cr5proh'); PL = os.path.join(G, 'plates'); SD = os.path.join(V5, 'sd-card'); PR = os.path.join(V5, 'print-ready-stl')
for d in (PL, SD, PR): os.makedirs(d, exist_ok=True)
ABS_K, PLA_K = 1.007, 1.003

def to_print(m, kind):
    m = m.copy()
    if kind == 'body': m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]))   # floor down
    elif kind == 'lid': m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]))  # outer face down
    m.apply_translation(-m.bounds[0]); return m
def kxy(m, k):
    m = m.copy(); c = m.bounds.mean(0); m.apply_translation(-c); m.apply_scale([k, k, 1.0]); m.apply_translation(c); m.apply_translation(-m.bounds[0]); return m
def place(m, x, y):
    m = m.copy(); m.apply_translation([x - m.bounds[0, 0], y - m.bounds[0, 1], -m.bounds[0, 2]]); return m

_b = trimesh.load(os.path.join(V5, 'MarauderMiniv3-Bottom-3000mAh-v5.stl')); _r = _b.copy()
_r.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])); BODY_MIN = _r.bounds[0].copy()
body = to_print(_b, 'body')
lid = to_print(trimesh.load(os.path.join(V5, 'MarauderMiniv3-Top-3000mAh-v5.stl')), 'lid')
screw = trimesh.load(os.path.join(V5, 'MarauderMiniv3-Screw-M3x12-printable-v5.stl'))
def screws(x0, y0): return [place(screw, x0, y0 + 9.0*i) for i in range(6)]

def write_3mf(path, objects, centre=(150.0, 112.5)):
    """PrusaSlicer 3MF: objects = [(name, [(mesh, volume_type), ...])]; volume_type ModelPart or SupportEnforcer.
    All objects keep their relative XY; the plate is centred on the bed."""
    allp = trimesh.util.concatenate([m for _, vols in objects for m, t in vols if t == 'ModelPart'])
    off = np.array([centre[0] - allp.bounds[:, 0].mean(), centre[1] - allp.bounds[:, 1].mean(), -allp.bounds[0, 2]])
    res, items, cfg = [], [], []
    for i, (name, vols) in enumerate(objects, 1):
        V, F, ranges, n = [], [], [], 0
        for m, t in vols:
            V.append(m.vertices); F.append(m.faces + sum(len(v) for v in V[:-1])); ranges.append((n, n + len(m.faces) - 1, t)); n += len(m.faces)
        V = np.vstack(V); F = np.vstack(F)
        vx = ''.join(f'<vertex x="{a:.5f}" y="{b:.5f}" z="{c:.5f}"/>' for a, b, c in V)
        tx = ''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in F)
        res.append(f'<object id="{i}" type="model"><mesh><vertices>{vx}</vertices><triangles>{tx}</triangles></mesh></object>')
        items.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {off[0]:.4f} {off[1]:.4f} {off[2]:.4f}" printable="1"/>')
        vv = ''.join(f'<volume firstid="{a}" lastid="{b}"><metadata type="volume" key="name" value="{name}_{t}"/>'
                     f'<metadata type="volume" key="volume_type" value="{t}"/></volume>' for a, b, t in ranges)
        cfg.append(f'<object id="{i}" instances_count="1"><metadata type="object" key="name" value="{name}"/>{vv}</object>')
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06">'
             '<metadata name="slic3rpe:Version3mf">1</metadata><resources>' + ''.join(res) + '</resources><build>' + ''.join(items) + '</build></model>')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', model)
        z.writestr('Metadata/Slic3r_PE_model.config', '<?xml version="1.0" encoding="UTF-8"?>\n<config>' + ''.join(cfg) + '</config>')
    return off

def enforcers(k):
    """support-enforcer boxes under the two bay floors, in body print coordinates (before placing), scaled like the body"""
    out = []
    for x0, x1, ytop, z0, z1 in ((-27.0, -18.9, 3.6, -14.4, 27.4), (18.9, 27.0, 7.3, -14.4, 22.9)):   # design X, Y(top), Z
        bx = trimesh.creation.box(bounds=[[x0, -6.9, z0], [x1, ytop, z1]])
        bx.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]))   # same Rx(+90) as the body
        bx.apply_translation(-BODY_MIN); out.append(bx)
    return out

def slice_plate(name, ini, outdir, objects=None, meshes=None):
    """objects -> PrusaSlicer 3MF plate (kept in plates/, supports only in enforcers); meshes -> temporary STL, auto supports.
    Returns the G-code path and the enforcer footprints in bed XY."""
    out = os.path.join(outdir, f'{name}.gcode'); rects = []
    if objects is not None:
        src = os.path.join(PL, f'{name}.3mf'); off = write_3mf(src, objects)
        args = ['--load', os.path.join(G, 'supports_bay_floors_only.ini'), '--dont-arrange', src]
        rects = [(m.bounds[0, 0] + off[0], m.bounds[1, 0] + off[0], m.bounds[0, 1] + off[1], m.bounds[1, 1] + off[1])
                 for _, v in objects for m, t in v if t == 'SupportEnforcer']
    else:
        src = os.path.join(tempfile.mkdtemp(), f'{name}.stl'); trimesh.util.concatenate(meshes).export(src)
        args = ['--dont-arrange', '--center', '150,112.5', src]
    cmd = ['prusa-slicer', '--export-gcode', '--load', os.path.join(G, 'cr5proh_base.ini'), '--load', os.path.join(G, ini), *args, '--output', out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0: print(r.stdout[-2000:], r.stderr[-2000:]); raise SystemExit(f'slice failed: {name}')
    return out, rects
def stats(path):
    txt = open(path, errors='ignore').read()
    g = float(re.search(r'; filament used \[g\] = ([\d.]+)', txt).group(1)); mm = float(re.search(r'; filament used \[mm\] = ([\d.]+)', txt).group(1))
    t = re.search(r'; estimated printing time \(normal mode\) = (.+)', txt).group(1).strip()
    # support share and where it is: sum E and collect XY inside ;TYPE:Support ... blocks
    e_sup = e_all = 0.0; typ = ''; xs = []; ys = []; x = y = 0.0; z = 0.0; zs = []; es = []
    for line in txt.splitlines():
        if line.startswith(';TYPE:'): typ = line[6:]; continue
        if line.startswith(';Z:'): z = float(line[3:]); continue
        if line.startswith('G1'):
            mx = re.search(r'X([-\d.]+)', line); my = re.search(r'Y([-\d.]+)', line); me = re.search(r'E([-\d.]+)', line)
            if mx: x = float(mx.group(1))
            if my: y = float(my.group(1))
            if me:
                e = float(me.group(1))
                if e > 0:
                    e_all += e
                    if typ.startswith('Support'): e_sup += e; xs.append(x); ys.append(y); zs.append(z); es.append(e)
    return dict(grams=g, metres=round(mm/1000, 2), time=t, support_g=round(g*e_sup/max(e_all, 1e-9), 2), sup_xy=(xs, ys, zs, es))
def sup_regions(xs, ys, cell=4.0):
    """cluster support extrusion points into boxes (print XY)"""
    if not xs: return []
    import collections
    occ = collections.defaultdict(int)
    for a, b in zip(xs, ys): occ[(int(a//cell), int(b//cell))] += 1
    seen, boxes = set(), []
    for k in occ:
        if k in seen: continue
        st = [k]; seen.add(k); cl = []
        while st:
            c = st.pop(); cl.append(c)
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c[0]+d[0], c[1]+d[1])
                if n in occ and n not in seen: seen.add(n); st.append(n)
        a = np.array(cl)*cell; boxes.append((round(a[:, 0].min(), 0), round(a[:, 0].max()+cell, 0), round(a[:, 1].min(), 0), round(a[:, 1].max()+cell, 0)))
    return sorted(boxes)

def body_obj(x, y):
    """body + its support enforcers, scaled together about the body centre, then placed"""
    vols = [body.copy()] + enforcers(ABS_K); c = body.bounds.mean(0)
    for v in vols: v.apply_translation(-c); v.apply_scale([ABS_K, ABS_K, 1.0]); v.apply_translation(c)
    sh = np.array([x, y, 0]) - vols[0].bounds[0] * [1, 1, 1]
    for v in vols: v.apply_translation(sh)
    return ('body', [(vols[0], 'ModelPart')] + [(v, 'SupportEnforcer') for v in vols[1:]])
lidp = lambda k, x: [place(kxy(lid, k), x, 0)]
parts = lambda ms, nm: [(f'{nm}{i}', [(m, 'ModelPart')]) for i, m in enumerate(ms)]
plates = {   # name: (filament ini, PrusaSlicer objects)
    'V5BODYA': ('abs_purple.ini', [body_obj(0, 0)]),
    'V5LIDP':  ('pla_black.ini',  parts(lidp(PLA_K, 0), 'lid') + parts(screws(64, 10), 'screw')),
    'V5LIDA':  ('abs_purple.ini', parts(lidp(ABS_K, 0), 'lid') + parts(screws(64, 10), 'screw')),
    'V5ALLA':  ('abs_purple.ini', [body_obj(0, 0)] + parts(lidp(ABS_K, 64), 'lid') + parts(screws(128, 10), 'screw')),
}
report = {}
for name, (ini, objs) in plates.items():
    out, rects = slice_plate(name, ini, SD, objects=objs)
    s = stats(out); xs, ys, zs, es = s.pop('sup_xy')
    s['support_regions_xy'] = sup_regions(xs, ys); s['support_z_range'] = (round(min(zs), 2), round(max(zs), 2)) if zs else None
    if es:   # share of support filament whose path lies under a bay floor (enforcer footprint + 3 mm for the branch roots)
        X, Y, E = np.array(xs), np.array(ys), np.array(es); inside = np.zeros(len(X), bool)
        for x0, x1, y0, y1 in rects: inside |= (X > x0 - 3) & (X < x1 + 3) & (Y > y0 - 3) & (Y < y1 + 3)
        s['support_share_under_bay_floors'] = round(float(E[inside].sum() / E.sum()), 3)
    b = trimesh.util.concatenate([m for _, v in objs for m, t in v if t == 'ModelPart']).bounds; s['plate_bbox_mm'] = np.round(b[1]-b[0], 1).tolist()
    report[name] = s; print(name, json.dumps(s))
# ---- print-ready single parts (oriented for the bed, X/Y pre-scaled for shrink) for Creality Print / Cura / Orca ----
for fn, m in (('V5-Body-ABS-x1.007-printready.stl', kxy(body, ABS_K)), ('V5-Lid-ABS-x1.007-printready.stl', kxy(lid, ABS_K)),
              ('V5-Lid-PLA-x1.003-printready.stl', kxy(lid, PLA_K)), ('V5-Screw-M3x12-printready.stl', place(screw, 0, 0))):
    m.export(os.path.join(PR, fn))

# ---- orientation study: body alone, purple ABS, same settings, auto organic supports ----
P = tempfile.mkdtemp()
def rot(m, ax, deg):
    m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg), ax, m.centroid)); m.apply_translation(-m.bounds[0]); return m
variants = {'flat_floor_down': body, 'tilt45_about_X': rot(body, [1, 0, 0], 45), 'tilt45_about_Y': rot(body, [0, 1, 0], 45),
            'tilt45_corner_down': rot(rot(body, [1, 0, 0], 45), [0, 1, 0], 35.26), 'upside_down_open_side_down': rot(body, [1, 0, 0], 180)}
study = {}
for nm, m in variants.items():
    out, _ = slice_plate(f'study_{nm}', 'abs_purple.ini', P, meshes=[place(kxy(m, ABS_K), 0, 0)])
    s = stats(out); s.pop('sup_xy'); s['height_mm'] = round(m.extents[2], 1)
    sec = m.section(plane_origin=[0, 0, 0.1], plane_normal=[0, 0, 1]); s['bed_contact_mm2'] = round(float(sec.to_2D()[0].area), 0) if sec is not None else 0.0
    study[nm] = s; print('study', nm, json.dumps(s))
json.dump(dict(plates=report, orientation_study=study), open(os.path.join(G, 'slice_report.json'), 'w'), indent=1)
# ---- SD card bundle ----
z = os.path.join(V5, 'MMv5-sd-card.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
    for n in sorted(os.listdir(SD)):
        if n.endswith('.gcode'): f.write(os.path.join(SD, n), n)
print('wrote', os.path.relpath(z, ROOT))
