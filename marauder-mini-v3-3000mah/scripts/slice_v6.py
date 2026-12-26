"""Slice v6 for the Creality CR-5 Pro H with PrusaSlicer 2.7 (command line). Everything in ABS, or everything in PLA with --pla.
Plates (print orientation, X/Y x1.007 for ABS shrink or x1.003 for PLA, supports off: no part needs any):
  V6TEST   screw-fit test: 1 threaded corner, 1 piece of lid, 1 screw     (print this first)
  V6ALL    body + battery cover + lid + 6 screws, one print               (4 screws needed, 2 spares)
  V6BODY   body alone
  V6REST   battery cover + lid + 6 screws
Writes sd-card/*.gcode, MMv6-sd-card.zip, gcode-cr5proh/plates/*.3mf, gcode-cr5proh/slice_report.json.
With --pla: the same four plates as PLA-TEST, PLA-ALL, PLA-BODY and PLA-REST, in sd-card-pla/, MMv6-sd-card-PLA.zip, gcode-cr5proh/plates-pla/ and slice_report_pla.json. No ABS file is touched.
With --study it also slices the body in other orientations and with 3 / 5 walls (numbers only), and adds them to the report.
Run: python3 scripts/slice_v6.py [--study | --pla]   (after build8.py; needs prusa-slicer on PATH)"""
import os, sys, re, json, zipfile, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
import numpy as np, trimesh
V6 = os.path.join(ROOT, 'versions', 'v6-capital-i'); G = os.path.join(V6, 'gcode-cr5proh')
PLA = '--pla' in sys.argv; tail = '-pla' if PLA else ''; K = 'PLA-x1.003' if PLA else 'ABS-x1.007'; INI = 'pla.ini' if PLA else 'abs_purple.ini'
PL = os.path.join(G, 'plates' + tail); SD = os.path.join(V6, 'sd-card' + tail); PR = os.path.join(V6, 'print-ready-stl' + tail)
ZIP = 'MMv6-sd-card-PLA.zip' if PLA else 'MMv6-sd-card.zip'; REPORT = 'slice_report_pla.json' if PLA else 'slice_report.json'
for d in (PL, SD): os.makedirs(d, exist_ok=True)
rd = lambda n: trimesh.load(os.path.join(PR, n))
body, cover, lid, screw = (rd(f'V6-{n}-{K}.stl') for n in ('Body', 'BatteryCover', 'Lid', 'Screw'))
tcol, tlid = rd(f'V6-ScrewTest-Column-{K}.stl'), rd(f'V6-ScrewTest-Lid-{K}.stl')
def place(m, x, y):
    m = m.copy(); m.apply_translation([x - m.bounds[0, 0], y - m.bounds[0, 1], -m.bounds[0, 2]]); return m
PLATES = {
    'V6TEST': [('column', place(tcol, 0, 0)), ('lidpiece', place(tlid, 20, 0)), ('screw1', place(screw, 40, 2))],
    'V6ALL': [('body', place(body, 0, 0)), ('lid', place(lid, 72, 0)), ('cover', place(cover, 144, 0))] + [(f'screw{i+1}', place(screw, 146 + 20.0*(i % 3), 60 + 12.0*(i//3))) for i in range(6)],
    'V6BODY': [('body', place(body, 0, 0))],
    'V6REST': [('lid', place(lid, 0, 0)), ('cover', place(cover, 72, 0))] + [(f'screw{i+1}', place(screw, 74 + 20.0*(i % 3), 60 + 12.0*(i//3))) for i in range(6)],
}
if PLA: PLATES = {n.replace('V6', 'PLA-'): p for n, p in PLATES.items()}
def write_3mf(path, objects, centre=(150.0, 112.5)):
    """PrusaSlicer 3MF, one object per part; parts keep their relative places and the plate is centred on the bed"""
    b = trimesh.util.concatenate([m for _, m in objects]).bounds; off = (centre[0] - b[:, 0].mean(), centre[1] - b[:, 1].mean(), -b[0, 2])
    res, items, cfg = [], [], []
    for i, (n, m) in enumerate(objects, 1):
        vx = ''.join(f'<vertex x="{a:.5f}" y="{b_:.5f}" z="{c:.5f}"/>' for a, b_, c in m.vertices); tx = ''.join(f'<triangle v1="{a}" v2="{b_}" v3="{c}"/>' for a, b_, c in m.faces)
        res.append(f'<object id="{i}" type="model"><mesh><vertices>{vx}</vertices><triangles>{tx}</triangles></mesh></object>')
        items.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {off[0]:.4f} {off[1]:.4f} {off[2]:.4f}" printable="1"/>')
        cfg.append(f'<object id="{i}" instances_count="1"><metadata type="object" key="name" value="{n}"/><volume firstid="0" lastid="{len(m.faces)-1}"><metadata type="volume" key="name" value="{n}"/><metadata type="volume" key="volume_type" value="ModelPart"/></volume></object>')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', '<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06"><metadata name="slic3rpe:Version3mf">1</metadata><resources>' + ''.join(res) + '</resources><build>' + ''.join(items) + '</build></model>')
        z.writestr('Metadata/Slic3r_PE_model.config', '<?xml version="1.0" encoding="UTF-8"?>\n<config>' + ''.join(cfg) + '</config>')
def run(src, out, extra=()):
    r = subprocess.run(['prusa-slicer', '--export-gcode', '--load', os.path.join(G, 'cr5proh_base.ini'), '--load', os.path.join(G, INI), *extra, '--dont-arrange', src, '--output', out], capture_output=True, text=True)
    if r.returncode: raise SystemExit(f'slice failed: {src}\n{r.stdout[-1500:]}{r.stderr[-1500:]}')
    return [l for l in (r.stdout + r.stderr).splitlines() if 'warn' in l.lower() or 'stab' in l.lower() or 'support' in l.lower()]
def stats(path):
    t = open(path, errors='ignore').read(); f = lambda k: float(re.search(r'; filament used \[%s\] = ([\d.]+)' % k, t).group(1))
    by, typ = {}, ''
    for l in t.splitlines():
        if l.startswith(';TYPE:'): typ = l[6:]
        elif l.startswith('G1') and ' E' in l and (' X' in l or ' Y' in l):
            e = float(re.search(r'E([-\d.]+)', l).group(1))
            if e > 0: by[typ] = by.get(typ, 0) + e
    tot = sum(by.values()); g = f('g')
    return dict(grams=g, metres=round(f('mm')/1000, 2), time=re.search(r'; estimated printing time \(normal mode\) = (.+)', t).group(1).strip(),
                grams_by_type={k: round(g*v/tot, 2) for k, v in sorted(by.items(), key=lambda q: -q[1])})
def plate(n):
    src, out = os.path.join(PL, n + '.3mf'), os.path.join(SD, n + '.gcode'); write_3mf(src, PLATES[n]); w = run(src, out); s = stats(out)
    s['parts'] = [p for p, _ in PLATES[n]]; s['slicer_notes'] = w; return n, s
def study(a):
    n, m, extra = a; d = tempfile.mkdtemp(); src, out = os.path.join(d, 'a.3mf'), os.path.join(d, 'a.gcode'); write_3mf(src, [('body', place(m, 0, 0))]); run(src, out, extra); s = stats(out)
    sec = m.copy(); sec.apply_translation([0, 0, -sec.bounds[0, 2]]); q = sec.section(plane_origin=[0, 0, 0.1], plane_normal=[0, 0, 1])
    s.update(height_mm=round(float(m.extents[2]), 1), bed_contact_mm2=round(float(q.to_2D()[0].area)) if q is not None else 0, support_g=round(sum(v for k, v in s['grams_by_type'].items() if k.startswith('Support')), 2)); s.pop('grams_by_type'); return n, s
if __name__ == '__main__':
    rp = os.path.join(G, REPORT); rep = json.load(open(rp)) if os.path.exists(rp) else {}
    with ThreadPoolExecutor(4) as ex: rep['plates'] = dict(ex.map(plate, PLATES))
    for n, s in rep['plates'].items(): print(n, json.dumps(s))
    if '--study' in sys.argv and not PLA:
        def rot(ax, deg): m = body.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg), ax, m.centroid)); return m
        sup = ('--support-material', '--support-material-auto', '--support-material-style', 'organic', '--support-material-threshold', '40', '--support-material-contact-distance', '0.2', '--support-material-interface-layers', '2')
        c = rot([1, 0, 0], 45); c.apply_transform(trimesh.transformations.rotation_matrix(np.radians(35.26), [0, 1, 0], c.centroid))
        jobs = [('floor_down (used)', body, ()), ('tilt45_about_width', rot([1, 0, 0], 45), sup), ('tilt45_about_length', rot([0, 1, 0], 45), sup), ('corner_down', c, sup), ('upside_down', rot([1, 0, 0], 180), sup),
                ('floor_down_3_walls', body, ('--perimeters', '3')), ('floor_down_5_walls', body, ('--perimeters', '5')), ('floor_down_4_walls_30pct_infill', body, ('--fill-density', '30%'))]
        with ThreadPoolExecutor(4) as ex: rep['body_study'] = dict(ex.map(study, jobs))
        for n, s in rep['body_study'].items(): print(n, json.dumps(s))
    json.dump(rep, open(rp, 'w'), indent=1)
    with zipfile.ZipFile(os.path.join(V6, ZIP), 'w', zipfile.ZIP_DEFLATED) as z:
        for n in PLATES: z.write(os.path.join(SD, n + '.gcode'), n + '.gcode')
