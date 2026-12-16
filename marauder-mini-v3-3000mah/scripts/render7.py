"""Shaded 3D views of v4 with the small C z-buffer (zr). Output: out6/preview_v4.png"""
import sys, os, subprocess; sys.path.insert(0, "/home/claude/scripts"); os.chdir("/home/claude/work")
import numpy as np, trimesh, cv2
ZR = "/home/claude/scripts/zr/zr"
def part(path=None, mesh=None, color=(0.4, 0.4, 0.4), shift=(0, 0, 0)):
    m = mesh if mesh is not None else trimesh.load(path)
    m = m.copy(); m.apply_translation(shift); return (m, np.array(color, float))
def render(parts, az, el, W=760, H=600, scale=None, center=(0, 6, 0)):
    a, e = np.radians(az), np.radians(el)
    c = np.array([np.cos(e)*np.sin(a), np.sin(e), np.cos(e)*np.cos(a)]); fwd = -c
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    V, Ncol, Nrm = [], [], []
    for m, col in parts:
        V.append(m.vertices[m.faces]); Nrm.append(m.face_normals); Ncol.append(np.repeat(col[None], len(m.faces), 0))
    V = np.concatenate(V) - np.array(center); Nrm = np.concatenate(Nrm); Ncol = np.concatenate(Ncol)
    sx, sy, sz = V@right, V@up, V@c
    if scale is None: scale = 0.86*min(W/(sx.max()-sx.min()), H/(sy.max()-sy.min()))
    px = W/2+scale*sx; py = H/2-scale*sy
    tri = np.stack([px, py, sz], -1).astype(np.float32).reshape(-1, 9)
    with open('/tmp/zr_in.bin', 'wb') as f:
        f.write(np.array([W, H, len(tri)], np.int32).tobytes()); f.write(tri.tobytes())
    subprocess.run([ZR, '/tmp/zr_in.bin', '/tmp/zr_out.bin'], check=True)
    raw = np.fromfile('/tmp/zr_out.bin', np.uint8)
    depth = raw[:W*H*4].view(np.float32).reshape(H, W); fid = raw[W*H*4:].view(np.int32).reshape(H, W)
    L1 = np.array([-0.45, 0.75, 0.5]); L1 /= np.linalg.norm(L1); L2 = np.array([0.6, 0.3, -0.4]); L2 /= np.linalg.norm(L2)
    n = Nrm.copy(); flip = (n@c) < 0; n[flip] *= -1                       # two-sided
    k = 0.30+0.55*np.clip(n@L1, 0, 1)+0.22*np.clip(n@L2, 0, 1)
    fc = np.clip(Ncol*k[:, None], 0, 1)
    img = np.ones((H, W, 3)); mask = fid >= 0; img[mask] = fc[fid[mask]]
    # edges: normal creases + depth steps
    nn = np.zeros((H, W, 3)); nn[mask] = n[fid[mask]]
    d = np.where(mask, depth, -1e3)
    e = np.zeros((H, W), bool)
    for dy, dx in ((0, 1), (1, 0)):
        a1 = nn[:H-dy, :W-dx]; b1 = nn[dy:, dx:]
        crease = (a1*b1).sum(-1) < np.cos(np.radians(28))
        step = np.abs(d[:H-dy, :W-dx]-d[dy:, dx:]) > 1.2
        bg = mask[:H-dy, :W-dx] != mask[dy:, dx:]
        e[:H-dy, :W-dx] |= crease | step | bg
    img[e] = img[e]*0.25
    return (img*255).astype(np.uint8)[:, :, ::-1]
B = 'out6/MarauderMiniv3-Bottom-3000mAh-v4.stl'; T = trimesh.load('out6/MarauderMiniv3-Top-3000mAh-v4.stl'); T.apply_translation([-40.3, 12.55, 0])
body, lid = (0.47, 0.50, 0.55), (0.30, 0.32, 0.36)
card = trimesh.creation.box(extents=[15, 1.0, 11]); card.apply_translation([-20.4-7.5-4.0, 9.95, -1.92])
pcb = trimesh.creation.box(extents=[37.8, 1.55, 73]); pcb.apply_translation([0, 11.775, 0])
scr = trimesh.creation.box(extents=[30.6, 2.6, 36.6]); scr.apply_translation([0, 13.85, -13.75])
bat = trimesh.creation.box(extents=[51, 10, 51]); bat.apply_translation([0, 1.5, 3.3])
sma = [trimesh.creation.cylinder(radius=3.15, height=14, sections=32) for _ in range(2)]
for s, x in zip(sma, (14, -14)): s.apply_transform(trimesh.transformations.rotation_matrix(0, [1, 0, 0])); s.apply_translation([x, 4.8, -38.0])
views = []
views.append(('Left side: SD + power-switch bay (red = microSD going in)', render([part(B, color=body), part(mesh=T, color=lid), part(mesh=card, color=(0.85, 0.15, 0.15))], -125, 26)))
views.append(('Right side: bay at JCMK\'s 3 side holes, SMA end at back', render([part(B, color=body), part(mesh=T, color=lid)], 125, 26)))
views.append(('Antenna end: WiFi + GPS SMA ports at X=+-14 (gold)', render([part(B, color=body), part(mesh=T, color=lid)]+[part(mesh=s, color=(0.85, 0.7, 0.25)) for s in sma], 200, 18)))
views.append(('Exploded: body, 3000 mAh pack, raw PCB + screen, lid', render([part(B, color=body), part(mesh=bat, color=(0.93, 0.75, 0.35), shift=(0, 0, 0)),
              part(mesh=pcb, color=(0.20, 0.55, 0.30), shift=(0, 14, 0)), part(mesh=scr, color=(0.12, 0.12, 0.14), shift=(0, 14, 0)),
              part(mesh=T, color=lid, shift=(0, 30, 0))], -140, 22, H=600, center=(0, 18, 0))))
tiles = []
for title, im in views:
    im = im.copy(); cv2.putText(im, title, (14, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (20, 20, 20), 1, cv2.LINE_AA); tiles.append(im)
grid = np.vstack([np.hstack(tiles[:2]), np.hstack(tiles[2:])])
cv2.imwrite('out6/preview_v4.png', grid); print('ok', grid.shape)
