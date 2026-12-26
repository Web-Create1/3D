"""What we know about the failed ABS print, as numbers. Needs numpy.   Run: python scripts/abs_model.py   (about 20 s, writes nothing)
bead(): how much of a line of plastic touches what is under it, by nozzle height. Shape only: a line keeps its volume and has round sides.
press(): what +Z presses during a print do to the joints between layers.
grow(): heat in a thin part as it grows, one layer after another. One dimension (up), heat goes into the bed and out of the sides.
These are estimates: the room in the enclosure, the air film H and this spool's own numbers were not measured."""
import math
import numpy as np

A = 0.0814                             # mm2, one 0.45 x 0.2 mm line, as the slicer lays it
FREE = math.sqrt(4 * A / math.pi)      # a line that is not pressed is a round string this thick (mm)
K, RHO, C, TG = 0.17, 1040.0, 2000.0, 94.0   # ABS: W/mK, kg/m3, J/kgK, softens at C. K, C inside Li 2002 (0.15-0.19, 1400-2400), TG from there
H, ROOM, BED = 20.0, 50.0, 100.0       # W/m2K, C, C: assumed for a closed enclosure with the fan off

def bead(gap):
    """width that touches (mm) for a gap between nozzle and what is under it (mm); 0 = only a round string lies there"""
    return max(0.0, (A - math.pi * gap * gap / 4) / gap) if gap < FREE else 0.0

def press(up, layers=46, h=0.2):
    """contact width of each joint when the nozzle is raised by up[k] mm before layer k"""
    top = nozzle = 0.0; out = []
    for k in range(layers):
        nozzle += h + up.get(k, 0.0); gap = nozzle - top; out.append(bead(gap)); top += min(gap, FREE)
    return out, nozzle

def grow(per_area, layer_s, noz, layers, h=0.2, sub=4, air=H, room=ROOM):
    """per_area = outline / area of the cross-section (1/m), one number or one a layer. Returns, for each joint, seconds above TG; the mean heat of the top 1 mm
    as the next layer lands; and the heat of every layer at that moment"""
    dz = h / sub * 1e-3; a = K / (RHO * C); dt = min(0.2 * dz * dz / a, 0.01); n = layers * sub; T = np.full(n + 1, room); T[0] = BED; loss = np.r_[0, np.repeat(np.broadcast_to(per_area, layers), sub)] * air / (RHO * C); snap = np.full((layers, layers), np.nan)
    over = np.zeros(layers); land = np.zeros(layers); steps = max(1, round(layer_s / dt)); dt = layer_s / steps
    for k in range(layers):
        T[1 + k * sub:1 + (k + 1) * sub] = noz(k) if callable(noz) else noz; m = 1 + (k + 1) * sub; j = np.arange(1, k + 1) * sub
        for _ in range(steps):
            t = T[:m]; d = np.empty(m); d[1:-1] = t[2:] - 2 * t[1:-1] + t[:-2]; d[-1] = t[-2] - t[-1]; d[0] = 0
            t += dt * (a / dz**2 * d - loss[:m] * (t - room)); t[-1] -= dt * air / (RHO * C * dz) * (t[-1] - room); t[0] = BED
            over[1:k + 1] += dt * (t[j] > TG)
        land[k] = T[max(1, m - 20):m].mean(); snap[k, :k + 1] = T[1:m].reshape(-1, sub).mean(1)
    return over, land, snap

if __name__ == '__main__':
    print(f'loose line is {FREE:.2f} mm thick')
    for g in (0.1, 0.15, 0.2, 0.25, 0.3, 0.32, 0.4): print(f'  nozzle {g:.2f} mm up: {bead(g):.2f} mm touches ({bead(g) / bead(0.2):.0%} of right)')
    for n, up in (('no presses', {}), ('one press', {20: .1}), ('10 presses at once', {20: 1.0}), ('35 presses, one per layer', {k: .1 for k in range(5, 40)})):
        c, z = press(up); print(f'  {n}: {sum(x < .125 for x in c)} of 46 joints have under half the contact, part ends {z - 9.2:.1f} mm too tall')
    col, fin = 2 / 3.5e-3, 2 / 2.4e-3     # round column 7 mm across, long fin 2.4 mm thick
    for n, p, s, t, air in (   # enough layers on top for the joint to cool all the way
            ('old file, column, 12 s', col, 12, 235, H), ('old file, column, 12 s, fan 24 %', col, 12, 235, 2 * H), ('new file, column, 30 s', col, 30, 235, H), ('new file, 30 s, fan 24 %', col, 30, 235, 2 * H), ('test fin, 32 s, 225', fin, 32, 225, H), ('test fin, 32 s, 235', fin, 32, 235, H), ('test fin, 32 s, 245', fin, 32, 245, H)):
        o, l, _ = grow(p, s, t, max(45, int(900 / s)), air=air); print(f'  {n}: top 1 mm at {l[25:].mean():.0f} C as the next layer lands, joint stays above {TG:.0f} C for {o[22:30].mean():.0f} s')
    c, z = press({k: .1 for k in range(5, 40)}); assert abs(z - 9.2 - 3.5) < 1e-9 and bead(.2) > .24 and bead(.33) == 0 and all(x > .24 for x in press({})[0])
