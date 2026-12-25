"""Shaded views of v5 (purple ABS body, black PLA lid) with the small C z-buffer in scripts/zr.
Output: versions/v5-finger-bays-abs/preview_v5.png and plate_v5.png.  Needs gcc, numpy, trimesh, Pillow."""
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
import numpy as np, trimesh
from PIL import Image, ImageDraw
V5 = os.path.join(ROOT, 'versions', 'v5-finger-bays-abs')
TMP = tempfile.mkdtemp(); ZR = os.path.join(TMP, 'zr')
subprocess.run(['gcc', '-O2', '-o', ZR, os.path.join(HERE, 'zr', 'zr.c'), '-lm'], check=True, stderr=subprocess.DEVNULL)

def part(path=None, mesh=None, color=(0.4, 0.4, 0.4), shift=(0, 0, 0)):
    m = mesh if mesh is not None else trimesh.load(path)
    m = m.copy(); m.apply_translation(shift); return (m, np.array(color, float))
def render(parts, az, el, W=760, H=600, center=(0, 4, 0)):
    a, e = np.radians(az), np.radians(el)
    c = np.array([np.cos(e)*np.sin(a), np.sin(e), np.cos(e)*np.cos(a)]); fwd = -c
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    V = np.concatenate([m.vertices[m.faces] for m, _ in parts]) - np.array(center)
    Nrm = np.concatenate([m.face_normals for m, _ in parts]); Ncol = np.concatenate([np.repeat(col[None], len(m.faces), 0) for m, col in parts])
    sx, sy, sz = V@right, V@up, V@c
    scale = 0.86*min(W/(sx.max()-sx.min()), H/(sy.max()-sy.min()))
    tri = np.stack([W/2+scale*sx, H/2-scale*sy, sz], -1).astype(np.float32).reshape(-1, 9)
    fi, fo = os.path.join(TMP, 'in.bin'), os.path.join(TMP, 'out.bin')
    with open(fi, 'wb') as f: f.write(np.array([W, H, len(tri)], np.int32).tobytes()); f.write(tri.tobytes())
    subprocess.run([ZR, fi, fo], check=True)
    raw = np.fromfile(fo, np.uint8)
    depth = raw[:W*H*4].view(np.float32).reshape(H, W); fid = raw[W*H*4:].view(np.int32).reshape(H, W)
    L1 = np.array([-0.45, 0.75, 0.5]); L1 /= np.linalg.norm(L1); L2 = np.array([0.6, 0.3, -0.4]); L2 /= np.linalg.norm(L2)
    n = Nrm.copy(); n[(n@c) < 0] *= -1
    k = 0.34+0.55*np.clip(n@L1, 0, 1)+0.22*np.clip(n@L2, 0, 1)
    fc = np.clip(Ncol*k[:, None], 0, 1)
    img = np.ones((H, W, 3)); mask = fid >= 0; img[mask] = fc[fid[mask]]
    nn = np.zeros((H, W, 3)); nn[mask] = n[fid[mask]]; d = np.where(mask, depth, -1e3); edge = np.zeros((H, W), bool)
    for dy, dx in ((0, 1), (1, 0)):
        crease = (nn[:H-dy, :W-dx]*nn[dy:, dx:]).sum(-1) < np.cos(np.radians(28))
        edge[:H-dy, :W-dx] |= crease | (np.abs(d[:H-dy, :W-dx]-d[dy:, dx:]) > 1.2) | (mask[:H-dy, :W-dx] != mask[dy:, dx:])
    img[edge] *= 0.25
    return Image.fromarray((img*255).astype(np.uint8))
def titled(im, t):
    ImageDraw.Draw(im).text((14, 12), t, fill=(20, 20, 20)); return im
def grid(tiles, cols, out):
    w, h = tiles[0].size; rows = (len(tiles)+cols-1)//cols; G = Image.new('RGB', (w*cols, h*rows), 'white')
    for i, t in enumerate(tiles): G.paste(t, ((i % cols)*w, (i//cols)*h))
    G.save(out); print('wrote', os.path.relpath(out, ROOT))

PURPLE, BLACK, GOLD, RED = (0.50, 0.30, 0.72), (0.17, 0.17, 0.19), (0.85, 0.70, 0.25), (0.85, 0.15, 0.15)
B = os.path.join(V5, 'MarauderMiniv3-Bottom-3000mAh-v5.stl')
T = trimesh.load(os.path.join(V5, 'MarauderMiniv3-Top-3000mAh-v5.stl')); T.apply_translation([-40.3, 12.55, 0])
S = trimesh.load(os.path.join(V5, 'MarauderMiniv3-Screw-M3x12-printable-v5.stl'))
card = trimesh.creation.box(extents=[15, 1.0, 11]); card.apply_translation([-20.45+7.5, 9.95, -1.92])
pcb = trimesh.creation.box(extents=[37.8, 1.55, 73]); pcb.apply_translation([0, 11.775, 0])
bat = trimesh.creation.box(extents=[51, 10, 51]); bat.apply_translation([0, -2.2, 3.3])
tip = trimesh.creation.icosphere(subdivisions=3, radius=1.0); tip.apply_scale([6, 8, 10])
tip.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-70), [0, 0, 1])); tip.apply_translation([-25.6, 15.6, -1.92])
sma = []
for x in (14, -14):
    s = trimesh.creation.cylinder(radius=3.15, height=14, sections=32); s.apply_translation([x, 4.8, -38.0]); sma.append(s)
views = [
    titled(render([part(B, color=PURPLE), part(mesh=T, color=BLACK), part(mesh=card, color=RED)], -125, 26), 'Left bay: floor 4.5 mm lower and 4.5 mm longer; microSD (red) and switch reachable by fingertip'),
    titled(render([part(B, color=PURPLE), part(mesh=T, color=BLACK)], 125, 26), 'Right bay: paperclip holes, 1.25 mm rail'),
    titled(render([part(B, color=PURPLE), part(mesh=T, color=BLACK)]+[part(mesh=s, color=GOLD) for s in sma], 200, 18), 'Antenna end: SMA ports with 45-degree roofs (no mid-air starts)'),
    titled(render([part(B, color=PURPLE), part(mesh=bat, color=(0.93, 0.75, 0.35)), part(mesh=pcb, color=(0.2, 0.55, 0.3), shift=(0, 16, 0)),
                   part(mesh=T, color=BLACK, shift=(0, 32, 0))], -140, 22, center=(0, 16, 0)), 'Exploded: purple ABS body, 51x51x10 pack (gold), PCB, black lid'),
]
grid(views, 2, os.path.join(V5, 'preview_v5.png'))
# print plates as sliced (body floor down, lid face down, 6 screws on their flats)
def to_print(m, kind):
    m = m.copy()
    m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]) if kind == 'body' else np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]))
    m.apply_translation(-m.bounds[0]); return m
def zup(m):  # print frame (Z up) -> renderer frame (Y up)
    m = m.copy(); m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])); return m
bp = zup(to_print(trimesh.load(B), 'body')); lp = zup(to_print(T, 'lid')); lp.apply_translation([62, 0, 0])
scr = []
for i in range(6):
    s = zup(S); s.apply_translation([130, 0, -10*i]); scr.append(part(mesh=s, color=BLACK))
plates = [titled(render([part(mesh=bp, color=PURPLE)], -30, 35, center=bp.centroid), 'Body as printed: floor down (purple ABS)'),
          titled(render([part(mesh=lp, color=BLACK)]+scr, -30, 35, center=(lp.centroid+scr[0][0].centroid)/2), 'Lid face down + 6 printed screws lying on their flats')]
grid(plates, 2, os.path.join(V5, 'plate_v5.png'))
