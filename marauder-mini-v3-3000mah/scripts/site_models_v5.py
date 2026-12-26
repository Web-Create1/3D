"""Write the 3D-viewer meshes for site/ from the v5-finger-bays-abs STLs, all in the assembly frame
(X width, Y up, Z length; lid in place on the body; one screw with its axis on +Y and its head top at Y=0).
Run: python3 scripts/site_models_v5.py"""
import os, numpy as np, trimesh
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(ROOT, 'versions', 'v5-finger-bays-abs'); OUT = os.path.join(ROOT, 'site', 'models'); os.makedirs(OUT, exist_ok=True)
trimesh.load(os.path.join(V, 'MarauderMiniv3-Bottom-3000mAh-v5.stl')).export(os.path.join(OUT, 'body.stl'))
t = trimesh.load(os.path.join(V, 'MarauderMiniv3-Top-3000mAh-v5.stl')); t.apply_translation([-40.3, 12.55, 0]); t.export(os.path.join(OUT, 'lid.stl'))
s = trimesh.load(os.path.join(V, 'MarauderMiniv3-Screw-M3x12-printable-v5.stl'))
s.apply_transform(np.array([[0, 1, 0, 0], [1, 0, 0, -12], [0, 0, 1, -1.2], [0, 0, 0, 1.]]))   # print pose -> axis +Y, head top Y=0
s.export(os.path.join(OUT, 'screw.stl'))
print('wrote', sorted(os.listdir(OUT)))
