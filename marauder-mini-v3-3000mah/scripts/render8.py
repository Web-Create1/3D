"""v5 previews: shaded 3D views (zr z-buffer) incl. the back panel seen from behind. Output: out7/preview_v5.png"""
import sys; sys.path.insert(0, "/home/claude/scripts")
exec(open('/home/claude/scripts/render7.py').read().split("B = 'out6/")[0])
import trimesh, numpy as np, cv2
B = trimesh.load('out7/MarauderMiniv3-Bottom-3000mAh-v5.stl'); T = trimesh.load('out7/MarauderMiniv3-Top-3000mAh-v5.stl'); T.apply_translation([-40.3, 12.55, 0])
S = trimesh.load('out7/MarauderMiniv3-Screw-P4.8x1.8x14-v5.stl')
body, lid = (0.47, 0.50, 0.55), (0.30, 0.32, 0.36)
card = trimesh.creation.box(extents=[15, 1.0, 11]); card.apply_translation([-20.4-7.5-4.0, 9.95, -1.92])
pcb = trimesh.creation.box(extents=[37.8, 1.55, 73]); pcb.apply_translation([0, 11.775, 0])
scr = trimesh.creation.box(extents=[30.6, 2.6, 36.6]); scr.apply_translation([0, 13.85, -13.75])
bat = trimesh.creation.box(extents=[51, 10, 51]); bat.apply_translation([0, -2.3, 3.3])
sma = [trimesh.creation.cylinder(radius=3.15, height=14, sections=32) for _ in range(2)]
for s, x in zip(sma, (14, -14)): s.apply_translation([x, 4.8, -38.0])
screws = []
for sx in (1, -1):
    for sz in (1, -1):
        q = S.copy(); q.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]))   # back to design: head up
        q.apply_translation([sx*22.9-q.bounds[:, 0].mean(), 15.95-q.bounds[1, 1], sz*33.3-q.bounds[:, 2].mean()]); screws.append(q)
views = []
views.append(('Left side: SD + switch bay, floor dropped to Y 3.8 (red = microSD)', render([part(mesh=B, color=body), part(mesh=T, color=lid), part(mesh=card, color=(0.85, 0.15, 0.15))], -125, 26)))
views.append(('Back panel from behind, antenna end up: LAPUTA', render([part(mesh=B, color=body), part(mesh=T, color=lid)], 180, -62, center=(0, 2, 0))))
views.append(('Antenna end: solid SMA bosses, teardrop ports', render([part(mesh=B, color=body), part(mesh=T, color=lid)]+[part(mesh=s, color=(0.85, 0.7, 0.25)) for s in sma], 200, 18)))
views.append(('Exploded: body, 3000 mAh pack, PCB + screen, lid, 4 printed screws', render([part(mesh=B, color=body), part(mesh=bat, color=(0.93, 0.75, 0.35)),
              part(mesh=pcb, color=(0.20, 0.55, 0.30), shift=(0, 16, 0)), part(mesh=scr, color=(0.12, 0.12, 0.14), shift=(0, 16, 0)),
              part(mesh=T, color=lid, shift=(0, 32, 0))]+[part(mesh=q, color=(0.85, 0.2, 0.2), shift=(0, 48, 0)) for q in screws], -140, 22, H=600, center=(0, 22, 0))))
tiles = []
for title, im in views:
    im = im.copy(); cv2.putText(im, title, (14, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (20, 20, 20), 1, cv2.LINE_AA); tiles.append(im)
grid = np.vstack([np.hstack(tiles[:2]), np.hstack(tiles[2:])])
cv2.imwrite('out7/preview_v5.png', grid); print('ok', grid.shape)
