import sys; sys.path.insert(0, "/home/claude/scripts")
from lib import *
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Rectangle, Circle, Polygon as MPoly
B = load('out6/MarauderMiniv3-Bottom-3000mAh-v4.stl'); T = load('out6/MarauderMiniv3-Top-3000mAh-v4.stl'); T.apply_translation([-40.3, 12.55, 0])

# ---------------- section review sheet ----------------
def sect(ax, M, axis, val, u, v, color, alpha=1):
    r = secpoly(M, axis, val, u, v)
    if r is not None: draw(ax, r, color)
def rect(ax, x0, x1, y0, y1, **k): ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, **k))
fig = plt.figure(figsize=(18, 15))
for i, (y, ttl) in enumerate([(12.0, 'A  body Y=12.0: bays (Z -13..21.5), towers, pegs, M3 holes'), (8.0, 'B  body Y=8.0: bay floors over the battery (amber)')]):
    ax = fig.add_axes([0.02+i*0.205, 0.52, 0.195, 0.44]); sect(ax, B, 1, y, 0, 2, '#9ab')
    rect(ax, -18.9, 18.9, -36.5, 36.5, fill=False, ec='g', ls='--', lw=1)
    if y < 10: rect(ax, -25.5, 25.5, -22.2, 28.8, fill=False, ec='#d90', ls=':', lw=1.5)
    for sx in (1, -1):
        for sz in (1, -1): ax.add_patch(Circle((sx*22.9, sz*33.0), 1.5, fc='r', ec='r'))
    ax.set_xlim(-29, 29); ax.set_ylim(-40, 40); ax.set_aspect('equal'); ax.set_title(ttl, fontsize=8); ax.grid(alpha=.25)
def xysec(pos, z, ttl, extra=None, xlim=(-30, 30)):
    ax = fig.add_axes(pos); sect(ax, B, 2, z, 0, 1, '#9ab'); sect(ax, T, 2, z, 0, 1, '#c9b8a0')
    if -22.2 < z < 28.8: rect(ax, -25.5, 25.5, -3.5, 6.5, fc='#e8c27a', ec='k', alpha=.6, lw=.5)
    rect(ax, -18.9, 18.9, 11.0, 12.55, fc='#4caf50', ec='k', alpha=.8, lw=.5)
    if extra: extra(ax)
    ax.set_xlim(*xlim); ax.set_ylim(-6, 17); ax.set_aspect('equal'); ax.set_title(ttl, fontsize=8); ax.grid(alpha=.25); return ax
xysec([0.43, 0.70, 0.27, 0.26], -1.92, 'C  Z=-1.92: microSD seated (red), flush with JCMK wall; bay open above + beside',
      lambda ax: rect(ax, -20.4, -5.4, 9.45, 10.45, fc='#d33', ec='k', lw=.5), (-30, 4))
xysec([0.72, 0.70, 0.27, 0.26], 16.88, 'D  Z=16.88: power switch notch at the bay wall (as stock)',
      lambda ax: rect(ax, -21.0, -18.9, 9.6, 10.6, fc='#d33', ec='k', lw=.5), (-30, 4))
xysec([0.43, 0.42, 0.27, 0.26], 7.42, 'E  Z=7.42: right bay, JCMK hole (red pin) reachable from outside',
      lambda ax: rect(ax, 18.85, 28, 10.5-0.6, 10.5+0.6, fc='#d33', ec='k', lw=.5), (-4, 30))
def screw(ax):
    for sx in (1, -1):
        x = sx*22.9
        ax.add_patch(MPoly([(x-3.0, 16.15), (x+3.0, 16.15), (x+1.5, 14.65), (x+1.5, 4.15), (x-1.5, 4.15), (x-1.5, 14.65)], fc='#d33', ec='k', alpha=.75, lw=.5))
xysec([0.72, 0.42, 0.27, 0.26], 33.0, 'F  Z=33.0: M3x12 flat head (red) through lid into 3.0 mm hole, 8.4 mm thread', screw)
ax = fig.add_axes([0.43, 0.10, 0.27, 0.26]); sect(ax, B, 2, -33.0, 0, 1, '#9ab'); sect(ax, T, 2, -33.0, 0, 1, '#c9b8a0'); rect(ax, -18.9, 18.9, 11.0, 12.55, fc='#4caf50', ec='k', alpha=.8, lw=.5)
for sx in (1, -1): ax.add_patch(MPoly([(sx*14+4.58*np.cos(np.radians(a)), 4.8+4.58*np.sin(np.radians(a))) for a in range(0, 360, 60)], fc='#d33', ec='k', alpha=.8))
ax.set_xlim(-30, 30); ax.set_ylim(-6, 17); ax.set_aspect('equal'); ax.set_title('G  Z=-33.0: SMA nuts at X=+-14 (red), clear of PCB, columns, battery', fontsize=8); ax.grid(alpha=.25)
ax = fig.add_axes([0.72, 0.10, 0.27, 0.26]); sect(ax, B, 0, 14.0, 2, 1, '#9ab'); sect(ax, T, 0, 14.0, 2, 1, '#c9b8a0')
rect(ax, -22.2, 28.8, -3.5, 6.5, fc='#e8c27a', ec='k', alpha=.6, lw=.5); rect(ax, -36.5, 36.5, 11.0, 12.55, fc='#4caf50', ec='k', alpha=.8, lw=.5)
rect(ax, -38.5, -24.5, 4.8-2.5, 4.8+2.5, fc='#d33', ec='k', alpha=.7, lw=.5)
ax.set_xlim(-40, 40); ax.set_ylim(-6, 17); ax.set_aspect('equal'); ax.set_title('H  X=14 side cut: SMA + 7 mm rear body (red), 2.3 mm bend room before the pack', fontsize=8); ax.grid(alpha=.25)
Tl = load('out6/MarauderMiniv3-Top-3000mAh-v4.stl'); Tl.apply_translation([-40.3, 0, 0])
for i, (y, ttl) in enumerate([(0.5, 'I  lid underside Y=0.5: bites at the bays, M3 holes'), (3.3, 'J  lid face Y=3.3: screen + joystick (JCMK), countersinks')]):
    ax = fig.add_axes([0.02+i*0.205, 0.04, 0.195, 0.44]); sect(ax, Tl, 1, y, 0, 2, '#c9b8a0')
    rect(ax, -18.9, 18.9, -36.5, 36.5, fill=False, ec='g', ls='--', lw=1)
    ax.set_xlim(-29, 29); ax.set_ylim(-40, 40); ax.set_aspect('equal'); ax.set_title(ttl, fontsize=8); ax.grid(alpha=.25)
fig.text(0.44, 0.995-0.02, 'v4: PCB (green) centred, held by JCMK ledges in the bays, 4 corner towers, 4 pegs in its own holes, clamped by the lid. No screws through the PCB.\n'
         'Bays put the microSD slot, power switch and 3 side holes back at JCMK\'s original wall, so they work exactly like stock.', fontsize=9, va='top')
plt.savefig('out6/review_v4.png', dpi=80); print('ok')
