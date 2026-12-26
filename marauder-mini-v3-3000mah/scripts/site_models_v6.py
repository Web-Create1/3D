"""Write the 3D-viewer meshes for site/ from the v6 STLs, all in the assembly frame
(X width, Y up, Z length; lid in place on the body; one screw with its axis on +Y and its head top at Y=0), and copy the pictures.
Run: python3 scripts/site_models_v6.py"""
import os, shutil, numpy as np, trimesh
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(ROOT, 'versions', 'v6-capital-i'); S = os.path.join(ROOT, 'site'); OUT = os.path.join(S, 'models')
trimesh.load(os.path.join(V, 'MarauderMiniv3-Bottom-3000mAh-v6.stl')).export(os.path.join(OUT, 'body.stl'))
trimesh.load(os.path.join(V, 'MarauderMiniv3-BatteryCover-3000mAh-v6.stl')).export(os.path.join(OUT, 'cover.stl'))
t = trimesh.load(os.path.join(V, 'MarauderMiniv3-Top-3000mAh-v6.stl')); t.apply_translation([-40.3, 12.55, 0]); t.export(os.path.join(OUT, 'lid.stl'))
s = trimesh.load(os.path.join(V, 'MarauderMiniv3-Screw-P5.4x1.8x12-v6.stl')); s.apply_translation([-s.bounds[1, 0], 0, -1.85])
s.apply_transform(np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1.]])); s.export(os.path.join(OUT, 'screw.stl'))   # print pose -> axis +Y, flat on +Z
for a in ('preview_v6.png', 'gcode-cr5proh/toolpaths.png'): shutil.copy(os.path.join(V, a), os.path.join(S, 'img', os.path.basename(a)))
print({n: os.path.getsize(os.path.join(OUT, n)) for n in sorted(os.listdir(OUT))})
