"""v6-capital-i build: turns the CAD exports into the design STLs and the ready-to-print parts.

The shape itself is drawn in versions/v6-capital-i/cad/*.part (Partdown, the text format of Claude's 3D Builds designer);
cad/body.stl, lid.stl and screw.stl are exports of those files. This script
  1. checks them and writes them in the project's design frame (X width, Y up, Z length, +Z = USB-C end; lid file centred at X=40.3),
  2. adds 7 snap-off fins under the finger bay's floor (they replace slicer supports) to the PRINT version of the body only,
  3. writes print-ready STLs: oriented for the bed, X/Y pre-scaled x1.007 for ABS shrink,
  4. writes a small screw-fit test (one threaded corner + a piece of lid).
Frames: CAD = print frame of the body: X width, Y length (+Y = antennas), Z up, floor at Z=0.
        design (x, y, z) = CAD (X, Z - 8.6, -Y);  design = lid file + (-40.3, +12.55, 0).
Run from anywhere:  python3 scripts/build8.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import numpy as np, trimesh, manifold3d as mf
from mf import to_mf, from_mf, box

V6 = os.path.join(ROOT, 'versions', 'v6-capital-i'); CAD = os.path.join(V6, 'cad'); PR = os.path.join(V6, 'print-ready-stl')
ABS_K = 1.007
# numbers the print helpers need, as in cad/body.part
FLOOR_T, HIP_IN, UNDER_BAY, BAY_IN, SEAM, Z0 = 1.4, 26.25, 12.0, 18.85, 21.15, 8.6
BAY_Y = (-27.4, 14.35)
SCREW = (26.2, 33.6); HEAD_TOP = SEAM + 3.6 - 0.15
SCREW_FLAT = 1.85                                          # flat_at in cad/screw.part
FIN_T, FIN_GAP, FIN_Z = 0.8, 0.5, 4.2                      # fin thickness, slot to the wall, height where it leaves the wall
FIN_Y = [-26.9, -20.2, -13.5, -6.8, -0.1, 6.6, 13.65]      # bridges between fins are at most 6.7 mm long
Mx = lambda rows: np.array(rows + [[0, 0, 0, 1.]], float)
DESIGN = Mx([[1, 0, 0, 0], [0, 0, 1, -Z0], [0, -1, 0, 0]])

def _cs(pts):         # counter-clockwise polygon (manifold fills positive areas)
    p = np.asarray(pts, float); a = np.sum(p[:, 0]*np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1)*p[:, 1])
    return mf.CrossSection(p if a > 0 else p[::-1])
def fins():
    """Seven 45 degree brackets on the inside of the left wall, under the bay floor. They never touch the battery's floor.
    Each hangs on the wall by its foot and two 0.8 mm tabs, and touches the bay floor at two small tips (0.2 mm gap elsewhere)."""
    out = []
    xw, xi, zt = -HIP_IN, -BAY_IN - 0.1, UNDER_BAY - 0.2
    for y in FIN_Y:
        x0 = xw + FIN_GAP; z45 = FIN_Z + (xi - xw)
        prof = [(x0, FIN_Z + FIN_GAP), (xi, z45), (xi, zt), (x0, zt)]
        cs = _cs(prof)
        m = mf.Manifold.extrude(cs, FIN_T).rotate([90, 0, 0]).translate([0, y + FIN_T/2, 0])
        foot = mf.Manifold.extrude(_cs([(xw - 0.2, FIN_Z - 0.2), (x0 + 1.0, FIN_Z + FIN_GAP + 1.0), (x0 + 1.0, FIN_Z + 1.7), (xw - 0.2, FIN_Z + 1.7)]), FIN_T).rotate([90, 0, 0]).translate([0, y + FIN_T/2, 0])
        tabs = [box(xw - 0.2, x0 + 0.1, y - FIN_T/2, y + FIN_T/2, z, z + 0.8) for z in (8.0, 11.0)]
        tips = [box(x, x + 0.8, y - FIN_T/2, y + FIN_T/2, zt - 0.01, UNDER_BAY + 0.05) for x in (x0 + 0.4, xi - 0.8)]
        out += [m, foot] + tabs + tips
    return mf.Manifold.batch_boolean(out, mf.OpType.Add)

def load(n):
    m = trimesh.load(os.path.join(CAD, n)); assert m.is_watertight, n; return to_mf(m)
def kxy(m, k):
    m = m.copy(); c = m.bounds.mean(0); m.apply_translation(-c); m.apply_scale([k, k, 1.0]); m.apply_translation(c)
    m.apply_translation([0, 0, -m.bounds[0, 2]]); return m
def lid_down(m):      # face on the bed: (x, y, z) -> (x, -y, -z)
    m = m.copy(); m.apply_transform(np.diag([1., -1., -1., 1.])); m.apply_translation([0, 0, -m.bounds[0, 2]]); return m
def screw_down(m):    # on its flat: axis along X, flat (y = -SCREW_FLAT) on the bed
    m = m.copy(); m.apply_transform(Mx([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, SCREW_FLAT]])); return m
def fit_test(B, L):
    """one screw corner: the threaded column (top 11 mm, cut flat) and the piece of lid above it"""
    cut = box(17.5, 40, 25.0, 45, SEAM - 11.0, SEAM + 1)
    b = (B ^ cut).translate([0, 0, -(SEAM - 11.0)])
    keep = mf.Manifold.extrude(mf.CrossSection.circle(6.4, 96), 40).translate([SCREW[0], SCREW[1], -5])
    b = b ^ keep; l = L ^ keep
    return from_mf(b), from_mf(l)

if __name__ == '__main__':
    os.makedirs(PR, exist_ok=True)
    B, L, S = load('body.stl'), load('lid.stl'), load('screw.stl')
    F = fins(); BP = B + F
    say = lambda n, m: print(f'{n:34s} watertight={m.is_watertight} bodies={len(m.split(only_watertight=False))} volume={m.volume:8.1f} mm3 size={np.round(m.extents, 2).tolist()}')
    bd = from_mf(B); bd.apply_transform(DESIGN)
    ld = from_mf(L); ld.apply_transform(Mx([[1, 0, 0, 40.3], [0, 0, 1, 0], [0, -1, 0, 0]]))
    sd = from_mf(S)
    for n, m in (('MarauderMiniv3-Bottom-3000mAh-v6.stl', bd), ('MarauderMiniv3-Top-3000mAh-v6.stl', ld), ('MarauderMiniv3-Screw-P5.4x1.8x12-v6.stl', screw_down(sd))):
        m.export(os.path.join(V6, n)); say(n, m)
    body, lid, screw = from_mf(BP), lid_down(from_mf(L)), screw_down(sd)
    tb, tl = fit_test(B, L)
    for n, m in (('V6-Body-with-fins-ABS-x1.007.stl', kxy(body, ABS_K)), ('V6-Lid-ABS-x1.007.stl', kxy(lid, ABS_K)), ('V6-Screw-ABS-x1.007.stl', kxy(screw, ABS_K)),
                 ('V6-ScrewTest-Column-ABS-x1.007.stl', kxy(tb, ABS_K)), ('V6-ScrewTest-Lid-ABS-x1.007.stl', kxy(lid_down(tl), ABS_K))):
        m.export(os.path.join(PR, n)); say(n, m)
    print(f'snap-off fins: {F.volume():.0f} mm3 = {F.volume()*1.04/1000:.2f} g; fins cut away from the case: {(F - B).volume():.0f} mm3')
