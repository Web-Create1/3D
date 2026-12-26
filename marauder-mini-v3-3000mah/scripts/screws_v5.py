"""Printable M3 x 12 flat-head (90 deg countersunk) screws for the v5 lid.
Printed LYING DOWN on a 0.25 mm flat: the layers then run along the shank, so tension and bending act along the
extruded lines (an upright printed screw breaks between layers at 30-50 % lower load).
Thread: 60 deg profile, 0.5 mm pitch, major 2.90 mm, minor 2.36 mm, so it follows the thread a steel M3 screw has
formed in the body's 3.0 mm hole. Head 6.0 mm (DIN 7991 M3: dk 6.0, k 1.7) with a 0.8 mm slot.
These are light-duty / spare fasteners; steel DIN 7991 / ISO 10642 M3 x 12 remain the recommended screws.
Output: versions/v5-finger-bays-abs/MarauderMiniv3-Screw-M3x12-printable-v5.stl (one screw, in print orientation)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import numpy as np, trimesh, manifold3d as mf
from mf import to_mf, from_mf, box

P, R, r = 0.5, 1.45, 1.18          # pitch, major and minor radius
L, K, DK = 12.0, 1.7, 6.0          # overall length (flat head: includes head), head height, head diameter
LS = L - K + 0.05                  # threaded length to just inside the head
FLAT = 1.20                        # flat at 1.20 mm from the axis (0.25 off the thread crest)

def prof(t):
    t = np.mod(t, 1.0)
    return np.where(t < 0.125, R, np.where(t < 0.4375, R-(R-r)*(t-0.125)/0.3125,
                    np.where(t < 0.6875, r, r+(R-r)*(t-0.6875)/0.3125)))

def thread_mesh(nth=72, dz=P/16):
    th = np.linspace(0, 2*np.pi, nth, endpoint=False); zs = np.arange(0, LS+1e-9, dz)
    T, Z = np.meshgrid(th, zs)
    rad = prof(Z/P - T/(2*np.pi))
    rad = np.minimum(rad, 1.0 + Z)                       # 45 deg lead-in chamfer from 2.0 mm at the tip
    V = np.column_stack([(rad*np.cos(T)).ravel(), (rad*np.sin(T)).ravel(), Z.ravel()])
    nz = len(zs); F = []
    for j in range(nz-1):
        for i in range(nth):
            a = j*nth+i; b = j*nth+(i+1) % nth; c = (j+1)*nth+i; d = (j+1)*nth+(i+1) % nth
            F += [[a, b, d], [a, d, c]]
    c0 = len(V); c1 = c0+1
    V = np.vstack([V, [0, 0, 0], [0, 0, zs[-1]]])
    for i in range(nth):
        F.append([c0, (i+1) % nth, i]); top = (nz-1)*nth; F.append([c1, top+i, top+(i+1) % nth])
    m = trimesh.Trimesh(V, np.array(F), process=True)
    if m.volume < 0: m.invert()
    return m

thr = to_mf(thread_mesh())
head = mf.Manifold.cylinder(K-0.2, R, DK/2, 96).translate([0, 0, L-K]) + mf.Manifold.cylinder(0.2, DK/2, DK/2, 96).translate([0, 0, L-0.2])
neck = mf.Manifold.cylinder(0.3, r, R, 72).translate([0, 0, L-K-0.25])
S = thr + head + neck
S = S - box(-0.4, 0.4, -4, 4, L-1.0, L+1)                  # 0.8 mm slot, 1.0 deep (vertical when printed)
S = S - box(-5, 5, -5, -FLAT, -1, L+1)                     # flat to lie on
# print orientation: axis -> X, flat -> bed (Z=0); (x,y,z) -> (z, x, y)
S = S.transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, FLAT]], float))
m = from_mf(S)
out = os.path.join(ROOT, 'versions', 'v5-finger-bays-abs', 'MarauderMiniv3-Screw-M3x12-printable-v5.stl')
os.makedirs(os.path.dirname(out), exist_ok=True); m.export(out)
print(f'screw: watertight={m.is_watertight} bodies={len(m.split(only_watertight=False))} volume={m.volume:.1f} mm3 '
      f'extents={np.round(m.extents, 2).tolist()} bed-contact z0={m.bounds[0, 2]:.3f} -> {os.path.relpath(out, ROOT)}')
