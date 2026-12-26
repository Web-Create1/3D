"""Shaded views of v6 (all purple ABS) with the small C z-buffer in scripts/zr.
Output: versions/v6-capital-i/preview_v6.png and plate_v6.png.  Needs gcc, numpy, trimesh, Pillow, matplotlib (for its font). About 15 s."""
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
import numpy as np, trimesh, matplotlib
from PIL import Image, ImageDraw, ImageFont
V6 = os.path.join(ROOT, 'versions', 'v6-capital-i')
FONT = ImageFont.truetype(os.path.join(matplotlib.get_data_path(), 'fonts', 'ttf', 'DejaVuSans.ttf'), 17)
TMP = tempfile.mkdtemp(); ZR = os.path.join(TMP, 'zr')
subprocess.run(['gcc', '-O2', '-o', ZR, os.path.join(HERE, 'zr', 'zr.c'), '-lm'], check=True, stderr=subprocess.DEVNULL)

def part(path=None, mesh=None, color=(0.4, 0.4, 0.4), shift=(0, 0, 0)):
    m = mesh if mesh is not None else trimesh.load(path)
    m = m.copy(); m.apply_translation(shift); return (m, np.array(color, float))
def render(parts, az, el, W=1800, H=1420, center=(0, 4, 0), below=False):      # drawn at 2x, then shrunk so edges are smooth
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
    L1 = np.array([-0.45, -0.8 if below else 0.75, -0.5 if below else 0.5]); L1 /= np.linalg.norm(L1); L2 = np.array([0.6, 0.3, -0.4]); L2 /= np.linalg.norm(L2)
    n = Nrm.copy(); n[(n@c) < 0] *= -1
    k = 0.34+0.55*np.clip(n@L1, 0, 1)+0.22*np.clip(n@L2, 0, 1)
    fc = np.clip(Ncol*k[:, None], 0, 1)
    img = np.ones((H, W, 3)); mask = fid >= 0; img[mask] = fc[fid[mask]]
    nn = np.zeros((H, W, 3)); nn[mask] = n[fid[mask]]; d = np.where(mask, depth, -1e3); edge = np.zeros((H, W), bool)
    for dy, dx in ((0, 1), (1, 0)):
        crease = (nn[:H-dy, :W-dx]*nn[dy:, dx:]).sum(-1) < np.cos(np.radians(28))
        edge[:H-dy, :W-dx] |= (crease & mask[:H-dy, :W-dx] & mask[dy:, dx:]) | (np.abs(d[:H-dy, :W-dx]-d[dy:, dx:]) > 1.2) | (mask[:H-dy, :W-dx] != mask[dy:, dx:])
    img[edge] *= 0.25
    return Image.fromarray((img*255).astype(np.uint8)).resize((W//2, H//2), Image.LANCZOS)
def titled(im, t):
    ImageDraw.Draw(im).text((16, 12), t, fill=(20, 20, 20), font=FONT); return im
def grid(tiles, cols, out):
    w, h = tiles[0].size; rows = (len(tiles)+cols-1)//cols; G = Image.new('RGB', (w*cols, h*rows), 'white')
    for i, t in enumerate(tiles): G.paste(t, ((i % cols)*w, (i//cols)*h))
    G.save(out); print('wrote', os.path.relpath(out, ROOT))

PURPLE, LILAC, GOLD, RED, GREEN, CELL = (0.44, 0.25, 0.68), (0.62, 0.46, 0.86), (0.85, 0.70, 0.25), (0.85, 0.15, 0.15), (0.2, 0.55, 0.3), (0.93, 0.75, 0.35)
L = lambda n: trimesh.load(os.path.join(V6, n))
B = L('MarauderMiniv3-Bottom-3000mAh-v6.stl'); K = L('MarauderMiniv3-BatteryCover-3000mAh-v6.stl'); T = L('MarauderMiniv3-Top-3000mAh-v6.stl'); T.apply_translation([-40.3, 12.55, 0]); S = L('MarauderMiniv3-Screw-P5.4x1.8x12-v6.stl')
hx = S.bounds[1, 0]; S1 = S.copy(); S1.apply_translation([-hx, 0, -1.85]); S1.apply_transform(np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1.]]))   # axis +Y, head top at Y=0
def screws(up): return [part(mesh=S1, color=LILAC, shift=(x, 16.0 + up, z)) for x in (26.2, -26.2) for z in (33.6, -33.6)]
card = trimesh.creation.box(extents=[15, 1.0, 11]); card.apply_translation([-20.45+7.5, 9.95, -1.92])
sw = trimesh.creation.box(extents=[3.6, 1.7, 2.6]); sw.apply_translation([-20.2, 10.1, 16.9])
pcb = trimesh.creation.box(extents=[37.8, 1.55, 73]); pcb.apply_translation([0, 11.775, 0])
bat = trimesh.creation.box(extents=[51, 10, 51]); bat.apply_translation([0, -2.2, 3.3])
sma = []
for x in (14, -14):
    s = trimesh.creation.cylinder(radius=3.15, height=14, sections=48); s.apply_translation([x, 4.8, -38.0]); sma.append(part(mesh=s, color=GOLD))
CLIP = (0.53, 0.35, 0.78)
case = [part(mesh=B, color=PURPLE), part(mesh=K, color=CLIP), part(mesh=T, color=LILAC)] + screws(0)
if __name__ == '__main__':
    views = [
        titled(render(case + sma + [part(mesh=pcb, color=GREEN)], 32, 46), 'Capital I: wide ends, narrow waist, GPS and WIFI antennas on top'),
        titled(render(case + sma + [part(mesh=card, color=RED), part(mesh=sw, color=(0.95, 0.95, 0.95)), part(mesh=pcb, color=GREEN)], -112, 30), 'Finger bay: microSD card (red) and power switch (white)'),
        titled(render([part(mesh=B, color=(0.66, 0.50, 0.90)), part(mesh=K, color=PURPLE), part(mesh=T, color=PURPLE)] + sma, 165, -48, below=True), 'Back: LAPUTA, and the truss between the antennas'),
        titled(render([part(mesh=B, color=PURPLE), part(mesh=bat, color=CELL, shift=(0, 24, 0)), part(mesh=K, color=CLIP, shift=(0, 36, 0)), part(mesh=pcb, color=GREEN, shift=(0, 50, 0)), part(mesh=T, color=LILAC, shift=(0, 62, 0))] + screws(80), 150, 18, center=(0, 34, 0)), 'In from the top: battery, cover, board, lid'),
    ]
    grid(views, 2, os.path.join(V6, 'preview_v6.png'))
    P = os.path.join(V6, 'print-ready-stl'); zup = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])
    def bed(n, x=0, y=0):
        m = trimesh.load(os.path.join(P, n)); m.apply_translation(-m.bounds[0]); m.apply_translation([x, y, 0]); m.apply_transform(zup); return m
    plate = [part(mesh=bed('V6-Body-ABS-x1.007.stl'), color=PURPLE), part(mesh=bed('V6-Lid-ABS-x1.007.stl', 72), color=LILAC), part(mesh=bed('V6-BatteryCover-ABS-x1.007.stl', 144), color=CLIP)] + [part(mesh=bed('V6-Screw-ABS-x1.007.stl', 146 + 20*(i % 3), 60 + 12*(i//3)), color=LILAC) for i in range(6)]
    test = [part(mesh=bed('V6-ScrewTest-Column-ABS-x1.007.stl'), color=PURPLE), part(mesh=bed('V6-ScrewTest-Lid-ABS-x1.007.stl', 20), color=LILAC), part(mesh=bed('V6-Screw-ABS-x1.007.stl', 40, 2), color=LILAC)]
    grid([titled(render(plate, -20, 42, center=(102, 0, -38)), 'V6ALL: body, lid, battery cover and 6 screws in one print'), titled(render(test, -20, 42, center=(26, 0, -5)), 'V6TEST: one threaded corner, a piece of lid, one screw')], 2, os.path.join(V6, 'plate_v6.png'))
