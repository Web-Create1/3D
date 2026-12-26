"""Filament test print for ABS on the CR-5 Pro H: writes sd-card/V6TUNE.gcode (ABSTUNE on the card) straight from the sizes below, no slicer.
Two patches: the first layer at the normal height and one Z- press lower. They show if Z-axis compensation is right.
Three fins: each 3.2 mm of height is printed at another nozzle temperature, hottest at the bottom. The fin gets narrower towards the edge you push,
   in step with the lever, so every layer feels the same pull and it breaks at the temperature with the weakest joints. All walls, no infill: strongest
   pattern in Foppiano 2021, who also found ABS joints strongest near 231 C. Strings between the fins show the cleanest temperature.
Box: wall of two lines, 0.8 mm. Thinner means too little plastic comes out. It also gives the fins time to cool.
Temperature moves 5 C at a time: Marlin 1.1.6 starts its "Heating Failed" timer only when the nozzle is more than 6 C under its target.
Run: python scripts/tune_abs.py   (about 25 s, needs numpy, scipy, contourpy)"""
import math, os, re
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from grip_v6 import brim, brim_code, hop, moves, lays, seconds, raster, dry, num, W, H, HOP, STEP, FLOW, TMIN
from retune_v6 import V6, ini, replay
from scipy import ndimage as nd

S = 0.4; EMM = S * H / (math.pi * 1.75 ** 2 / 4)                      # distance between lines, filament per mm of line
FINS, BOX, BW = [(140.0, y) for y in (92.0, 112.0, 132.0)], (186.0, 112.0), 32.0
FOOT, SLOPE, NECK, TEMPS, PER, GRIP = 15, 12, 12, (245, 240, 235, 230, 225), 16, 22   # layers: foot, slope, stronger neck, each temperature, edge you push
LOW = FOOT + SLOPE + NECK; Z0 = LOW * H; Z1 = Z0 + len(TEMPS) * PER * H; PUSH = Z1 + 3.2; WIDE, THIN = 28.0, 2.4; N = LOW + len(TEMPS) * PER + GRIP
HEAT = {4: 240, 8: 245} | {LOW + 1 + i * PER: t for i, t in enumerate(TEMPS)}
PATCH = [('0', 95.0, 0.2), ('-1', 150.0, 0.1)]; PW, PD, PY = 30.0, 15.0, 42.0   # name, left edge, nozzle height; size

def fin(k):
    """width, thickness of a fin at layer k (1 = first)"""
    if k <= FOOT: return 40.0, 8.0
    if k <= FOOT + SLOPE: return 40.0, 8.0 - S * (k - FOOT)
    if k <= LOW: i = k - FOOT - SLOPE; return 40.0 - i, 3.0 - .05 * i   # thins by 0.025 mm a side each layer: the stress solver put the first crack on every bigger step
    z = min((k - .5) * H, Z1); return WIDE * (PUSH - z) / (PUSH - Z0), THIN

def loops(cx, cy, w, t, side, only=99, S=S):
    """loops from the inside out, each from the middle of a short end"""
    out = []; i = 0
    while i < only and t / 2 - S / 2 - i * S > -1e-6:
        a, b = (w / 2 - S / 2 - i * S) * side, max(0.0, t / 2 - S / 2 - i * S)
        out.append([(cx - a, cy), (cx - a, cy + b), (cx + a, cy + b), (cx + a, cy - b), (cx - a, cy - b), (cx - a, cy)] if b > 1e-6 else [(cx + a, cy), (cx - a, cy)]); i += 1
    return out[::-1]

def draw(L, e, feed):
    """lines of plastic; a step to the next loop is too short to pull back"""
    out = []; at = None
    for l in L:
        if at: out += [f'G1 X{num(l[0][0])} Y{num(l[0][1])} F9000']
        out.append(f'G1 F{feed}'); at = l[0]
        for q in l[1:]:
            d = math.dist(at, q)
            if d > 1e-6: out.append(f'G1 X{num(q[0])} Y{num(q[1])} E{d * e:.5f}'.replace(' E0.', ' E.')); at = q
    return out

def shape(L, z, feed, e=EMM, kind=';TYPE:External perimeter'):
    """go there, draw, wipe back over the last loop while pulling back 3 mm"""
    l = L[-1]; p, q = l[-1], l[-2]; d = min(3.0, math.dist(p, q)); w = (p[0] + (q[0] - p[0]) * d / math.dist(p, q), p[1] + (q[1] - p[1]) * d / math.dist(p, q))
    return [*hop(*L[0][0], z, HOP), kind, *draw(L, e, feed), ';WIPE_START', 'G1 F7200', f'G1 X{num(w[0])} Y{num(w[1])} E-1.5', ';WIPE_END', 'G1 E-1.5 F2700']

def patches():
    out = []
    for name, x, z in PATCH:
        n = round((PD - W) / STEP); snake = [(x + (PW if (i + s) % 2 else 0), PY + i * STEP) for i in range(n + 1) for s in (0, 1)]
        out += shape([snake], z, 600, FLOW, ';TYPE:Custom patch'); a = x + 13; y = PY - 11; g = {'0': [[(a, y), (a + 4, y), (a + 4, y + 7), (a, y + 7), (a, y)]], '-1': [[(a - 2, y + 3.5), (a + 1.5, y + 3.5)], [(a + 4, y + 7), (a + 4, y)]]}[name]
        for s in g: out += shape([s], H, 600, FLOW, ';TYPE:Custom label')
    return out

def layer(k):
    z = k * H; side = 1 if k % 2 else -1; fast = 600 if k == 1 else 1200 if k > LOW else 2400
    s = fin(k)[1] / 6 if LOW - NECK < k <= LOW else S   # neck: three loops, a little wider
    f = [shape(loops(*c, *fin(k), side, S=s), z, fast, EMM * s / S) for c in FINS]; box = lambda v: shape(loops(*BOX, BW, BW, side, 2), z, v)
    head = [';LAYER_CHANGE', f';Z:{num(z)}', f';HEIGHT:{H}'] + ([f'M104 S{HEAT[k]} ; nozzle for the next layers'] if k in HEAT else [])
    if k == 1: return head, f + [box(600)]
    lo, hi = 600, 2400                                                # the box takes up the rest of the 30 s, the fins always run at one speed
    while hi - lo > 10: mid = (lo + hi) // 2; lo, hi = (mid, hi) if seconds(moves([f'G1 X{num(BOX[0] + side * BW / 2)} Y{num(BOX[1])}', ';LAYER_CHANGE'] + sum(f, []) + box(mid))) >= TMIN else (lo, mid)
    return head, f + [box(lo)]

def build():
    start = re.sub(r'\[(\w+)\]', lambda m: ini('abs_purple.ini', m[1]), ini('abs_purple.ini', 'start_gcode')).split('\\n')
    old = open(os.path.join(V6, 'sd-card', 'V6TEST.gcode'), encoding='ascii').read().split('\n'); i = old.index('; CR-5 Pro H end'); end = old[i:next(j for j in range(i, len(old)) if old[j].startswith('M84')) + 1]
    out = ['; ABSTUNE: ABS filament test for the CR-5 Pro H, made by scripts/tune_abs.py', f'; fins from the bed up: foot, then {PER * H:.1f} mm each at ' + ', '.join(map(str, TEMPS)) + ' C', ';TYPE:Custom', *start, 'G21 ; set units to millimeters', 'G90 ; use absolute coordinates', 'M83 ; use relative distances for extrusion', 'M107']
    for k in range(1, N + 1):
        head, parts = layer(k); body = sum(parts, [])
        if k == 1: b = brim([m[1:5] for m in moves([';LAYER_CHANGE'] + body) if lays(m)]); code = brim_code(b, 'G1 F600'); code = [l.replace(f'G1 Z{num(H + .2)} F9000', f'G1 Z{num(H + HOP)} F9000') for l in code]; body = patches() + code + body
        out += head + (['G1 E-3 F2700'] if k == 1 else []) + body
    return out + end + ['']

def compare(rows, r=.05):
    """draw each layer from the G-code and lay it over the drawing of the part (mm2 outside, mm2 empty, mm2 in the air), with first layer and reach of the last"""
    ox, oy = 115.0, 80.0; h, w = int(64 / r), int(96 / r); yy, xx = np.mgrid[0:h, 0:w]; px, py = ox + xx * r, oy + yy * r; reach = first = None; bad = short = air = 0.0
    far = lambda g: nd.distance_transform_edt(~g) * r; Q = np.maximum(abs(px - BOX[0]), abs(py - BOX[1])); wall = (Q <= BW / 2) & (Q >= BW / 2 - 2 * S)
    for k, P in rows:
        P = np.array(P); g = np.zeros((h, w), bool); n = np.ceil(np.hypot(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]) / r * 2).astype(int) + 1; i = np.repeat(np.arange(len(P)), n); q = np.concatenate([np.linspace(0, 1, c) for c in n])[:, None]; p = P[i, :2] + (P[i, 2:] - P[i, :2]) * q
        g[np.rint((p[:, 1] - oy) / r).astype(int), np.rint((p[:, 0] - ox) / r).astype(int)] = True; g = far(g) <= S / 2 + 1e-6; a, b = fin(k); cad = wall.copy()
        for cx, cy in FINS: cad |= (abs(px - cx) <= a / 2) & (abs(py - cy) <= b / 2)
        d = far(g); bad = max(bad, (g & (far(cad) > .06)).sum() * r * r); short = max(short, (cad & (d > .15)).sum() * r * r)
        if reach is None: first = g
        else: air = max(air, (g & ~reach).sum() * r * r)
        reach = d <= .21
    return bad, short, air, first, reach

def check(L):
    R = []; ck = lambda ok, m: R.append((bool(ok), m)); M = moves(L); mv, heat, order, noz, bed = replay(L); by = {}
    for m in M: by.setdefault(m[0], []).append(m)
    ck(L[3] == '; CR-5 Pro H start' and L[4].startswith('M107') and order == ['M140 S100', 'M104 S150', 'M190 S100', 'G28', 'G29', 'M140 S80', 'M109 S200', 'M109 S220', 'M109 S235', 'M190 S100'], 'same start as the other ABS files: fan off first, bed 100, probe, nozzle up in steps, bed back to 100, no pauses')
    want = {}; t = 235
    for k in range(1, N + 1): t = HEAT.get(k, t); want[k] = t
    ck({h[1] for h in heat if h[0] == 0} == {235.0} and all(h[1] == want[h[0]] for h in heat if h[0]) and {h[2] for h in heat} == {100.0} and {h[3] for h in heat} == {0.0}, 'nozzle at every line: 235 for the first layers, then ' + ', '.join(f'{t} from Z {(k - 1) * H:.1f}' for k, t in sorted(HEAT.items())) + '; bed 100, fan off')
    st = [want[1]] + [want[k] for k in sorted(HEAT)]; ck(max(abs(a - b) for a, b in zip(st, st[1:])) <= 5 and max(st) <= 245, 'nozzle target moves 5 C at a time and never goes above 245')
    ck(noz == bed == 0, 'both heaters end at 0')
    low = [m for m in M if lays(m) and abs(m[5] - m[0] * H) > 1e-6]; x0 = PATCH[1][1]
    ck(low and all(m[0] == 1 and m[5] == .1 and x0 - 1e-3 <= min(m[1], m[3]) and max(m[1], m[3]) <= x0 + PW + 1e-3 for m in low) and min(m[5] for m in M) == .1, 'only the patch marked -1 runs at 0.1 mm, everything else at its layer height; the nozzle never goes under 0.1')
    ck(all(not (r and lays(m)) for m, r in dry(M)) and max(math.hypot(m[3] - m[1], m[4] - m[2]) for m, r in dry(M) if not lays(m) and m[6] == 0 and not r) <= 1.0, 'filament is pushed back in full before every line, and pulled back for every move over 1 mm')
    far = [m for m in M if m[6] == 0 and math.hypot(m[3] - m[1], m[4] - m[2]) > 1]; ck(min(round(m[5] - m[0] * H, 3) for m in far) >= .3, f'all {len(far)} moves over 1 mm clear the layer by 0.4 mm')
    T = {k: seconds(v) for k, v in by.items()}; ck(min(T[k] for k in T if k > 1) >= TMIN - .1, f'no layer takes less than {min(T[k] for k in T if k > 1):.0f} s; the tested layers take {min(T[k] for k in range(LOW + 1, N - GRIP + 1)):.0f} to {max(T[k] for k in range(LOW + 1, N - GRIP + 1)):.0f} s')
    v = [m[7] for m in M if lays(m)]; ck(min(v) >= 600 and max(v) <= 2400 and {m[7] for m in by[1] if lays(m)} == {600.0}, 'lines run at 10 to 40 mm/s, the first layer at 10')
    X = [q for m in M if lays(m) for q in (m[1], m[3])]; Y = [q for m in M if lays(m) for q in (m[2], m[4])]; ck(min(X) > 7 and max(X) < 295 and min(Y) > 5 and max(Y) < 220, f'all plastic is on the bed: X {min(X):.0f} to {max(X):.0f}, Y {min(Y):.0f} to {max(Y):.0f}')
    with ProcessPoolExecutor(8) as ex: J = list(ex.map(compare, [[(k, [m[1:5] for m in by[k] if lays(m) and not m[8] and min(m[2], m[4]) > 80]) for k in c] for c in np.array_split(np.arange(1, N + 1), 8)]))
    bad, short = (max(j[i] for j in J) for i in (0, 1)); air = max([j[2] for j in J] + [float((b[3] & ~a[4]).sum()) for a, b in zip(J, J[1:])])
    ck(bad == 0 and short < .5, f'every layer matches the drawing: {bad:.2f} mm2 outside it, at most {short:.2f} mm2 of it empty'); ck(air == 0, 'every line rests on the layer below')
    vol = sum(m[6] for m in M if lays(m) and not m[8] and m[2] > 80) * math.pi * 1.75 ** 2 / 4; cadv = sum(3 * a * b + BW ** 2 - (BW - 4 * S) ** 2 for a, b in map(fin, range(1, N + 1))) * H; ck(abs(vol / cadv - 1) < .02, f'plastic in the parts is {vol / cadv:.1%} of the drawing')
    pull = [6 * (PUSH - (k - .5) * H) / (a * b * b) for k in range(LOW + 1, N - GRIP + 1) for a, b in [fin(k)]]; ck(max(pull) / min(pull) < 1.001, f'every tested layer feels the same pull: {pull[0]:.2f} MPa for each newton at the edge (1 kg on a kitchen scale = {pull[0] * 9.81:.1f} MPa)')
    g, o = raster([m[1:5] for m in by[1] if lays(m) and min(m[2], m[4]) > 60], .05, 1); ck(nd.label(nd.binary_fill_holes(nd.distance_transform_edt(~g) * .05 <= .23))[1] == 1, 'the brim joins the three fins and the box')
    ck(all(l.isascii() and len(l) < 96 for l in L) and not any(l.startswith(('M851', 'M500', 'M92', 'G4')) for l in L), 'plain G-code, no pauses, nothing that changes printer settings')
    return R, sum(T.values()) / 60, sum(m[6] for m in M if lays(m)) / 1000

if __name__ == '__main__':
    L = build(); R, mins, metres = check(L); open(os.path.join(V6, 'sd-card', 'V6TUNE.gcode'), 'wb').write('\n'.join(L).encode('ascii'))
    out = [f'scripts/tune_abs.py: V6TUNE.gcode, {N} layers, {N * H:.1f} mm tall, about {mins:.0f} min plus warm-up, {metres:.1f} m of filament', *(f"{'PASS' if ok else 'FAIL'} {m}" for ok, m in R), f'\nSUMMARY {sum(ok for ok, _ in R)} pass, {sum(not ok for ok, _ in R)} fail']
    open(os.path.join(V6, 'gcode_tune_check.txt'), 'w', newline='\n').write('\n'.join(out) + '\n'); print('\n'.join(out)); raise SystemExit(any(not ok for ok, _ in R))
