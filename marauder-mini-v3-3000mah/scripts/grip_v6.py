"""Make the sliced v6 files hold on to the bed and stay in shape, by editing the G-code. Used by retune_v6.py, needs numpy, scipy and contourpy.
Why (V6TEST, 2026-12-26): the parts got knocked, then the threaded column snapped off where it printed alone at 10-15 s a layer.
1. brim: one 8 mm brim that touches the parts and joins them all, in place of a skirt and separate 4 mm brims with a 0.1 mm gap.
2. lift: the nozzle clears finished plastic by 0.4 mm on every hop (was 0.2), so a curled edge is not hit.
3. slow: no layer above the first takes less than 30 s (ABS), so it can set before the next one lands. Never under 10 mm/s.
4. test plate: the column was cut out of the case with a loose sliver of outer wall beside it, 0.4 mm thick. That is left out, and the column is
   printed twice, 20 mm apart, so each one rests while the other prints.
5. no cooling fan (ABS): the slicer turned it on for layers under 15 s, in V6TEST from layer 20 to the top, and the column snapped at about layer 20.
   With 30 s a layer it is not needed. It stays at 25 % on the bridge lines only.
Every other line of plastic stays as sliced. check() proves it."""
import math, re
from collections import Counter
import numpy as np
from contourpy import contour_generator
from scipy import ndimage as nd

W, H, BRIM, HOP, TMIN, DX, BRIDGE = 0.5, 0.2, 8.0, 0.4, 30.0, -20.0, 63.75   # brim line, layer, brim width, hop, shortest layer (s), second column, bridge fan (25 %)
STEP = W - H * (1 - math.pi / 4); FLOW = ((W - H) * H + math.pi * H * H / 4) / (math.pi * 1.75 ** 2 / 4)
BLADE, COLUMN = 124.9, 137.0                                          # test plate: all plastic left of this X is the sliver, or the column
XY = re.compile(r'G1 X(-?[\d.]+) Y(-?[\d.]+)(?: E(-?[\d.]+))?(?: F(\d+))?$')
num = lambda v: (f'{v:.3f}'.rstrip('0').rstrip('.') or '0').replace('0.', '.', 1) if abs(v) < 1 else f'{v:.3f}'.rstrip('0').rstrip('.')
hop = lambda x, y, z, up=0.2: [f'G1 Z{num(z + up)} F9000', f'G1 X{num(x)} Y{num(y)}', f'G1 Z{num(z)}', 'G1 E3 F2400']

def moves(L):
    """(layer, x0, y0, x1, y1, z, E, feed, is brim) for every G1 line from the first layer to the end code"""
    x = y = z = f = 0.0; lay = 0; brim = False; out = []
    for l in L:
        if l == ';LAYER_CHANGE': lay += 1
        elif l.startswith(';TYPE:'): brim = l == ';TYPE:Skirt/Brim'
        elif l == '; CR-5 Pro H end': break
        if not l.startswith('G1'): continue
        v = {a: float(q) for a, q in re.findall(r'([XYZEF])(-?[\d.]+)', l.split(';')[0])}
        f = v.get('F', f); nx, ny, z = v.get('X', x), v.get('Y', y), v.get('Z', z)
        if lay: out.append((lay, x, y, nx, ny, z, v.get('E', 0.0), f, brim))
        x, y = nx, ny
    return out

lays = lambda m: m[6] > 0 and m[1:3] != m[3:5]
def seconds(M, cap=9e9):
    """time of a run of moves, without acceleration (the real one is longer); plastic goes no faster than cap (mm/min)"""
    t, z = 0.0, M[0][5]
    for m in M:
        d = math.hypot(m[3] - m[1], m[4] - m[2]); t += (d / min(m[7], cap) if lays(m) else d / m[7] if d else abs(m[5] - z) / 600 if m[5] != z else abs(m[6]) / m[7]) * 60; z = m[5]
    return t

# ---------------------------------------------------------------- test plate
def test_plate(L):
    """leave out the sliver, print the column twice"""
    at = [i for i, l in enumerate(L) if l == ';LAYER_CHANGE']; end = L.index(';TYPE:Custom', at[-1]); at.append(end)
    head, out, prev, typ, wid = L[:at[0]], [], None, '', ''
    for a, b in zip(at, at[1:]):
        P = L[a:b]; z = float(P[1][3:]); s = [i for i in range(len(P) - 3) if re.fullmatch(rf'G1 Z{re.escape(num(z + .2))}( F9000)?', P[i]) and XY.match(P[i + 1]) and P[i + 2:i + 4] == [f'G1 Z{num(z)}', 'G1 E3 F2400']]
        top = P[:s[0]]
        if ';WIPE_START' in top:                                      # the last wipe of the layer below: hand it back
            i = top.index(';WIPE_START'); j = top.index(';WIPE_END') + 1; j += top[j].startswith('G1 E-'); prev['tail'], top = top[i:j], top[:i] + top[j:]
        elif prev: i = next(k for k, l in enumerate(top) if l.startswith('G1 E-')); prev['tail'], top = [top[i]], top[:i] + top[i + 1:]
        assert not any(m and m[3] for m in map(XY.match, top)); segs, post = [], []
        for i, j in zip(s, s[1:] + [len(P)]):
            body = P[i + 4:j]; k = len(body) - body[::-1].index(';WIPE_START') - 1 if ';WIPE_START' in body else next((q for q, l in enumerate(body) if l.startswith('G1 E-')), len(body))
            tail = [l for l in body[k:] if l[0] != 'M']; post += [l for l in body[k:] if l[0] == 'M']; body = body[:k]
            while body[-1][0] == 'M': post.insert(0, body.pop())
            assert not any(l[0] == 'M' for l in body)
            start = [t for t, p in ((typ, ';TYPE:'), (wid, ';WIDTH:')) if t and not any(l.startswith(p) for l in body[:2])]
            typ = next((l for l in reversed(body) if l.startswith(';TYPE:')), typ); wid = next((l for l in reversed(body) if l.startswith(';WIDTH:')), wid)
            prev = dict(xy=tuple(map(float, XY.match(P[i + 1]).groups()[:2])), body=start + body, tail=tail); segs.append(prev)
        out.append((top, z, segs, post))
    far = lambda s: max(float(m[1]) for m in map(XY.match, s['body']) if m and m[3])
    move = lambda B: [re.sub(r'(?<=X)-?[\d.]+', lambda m: num(float(m[0]) + DX), l) if l[0] == 'G' else l for l in B]
    new = list(head)
    for top, z, segs, post in out:
        segs = [s for s in segs if far(s) > BLADE]; col = [s for s in segs if far(s) < COLUMN]; k = next(i for i, s in enumerate(segs) if s is col[0])
        twin = [dict(xy=(s['xy'][0] + DX, s['xy'][1]), body=move(s['body']), tail=move(s['tail'])) for s in col]
        new += top
        for s in segs[:k] + twin + segs[k:]: new += hop(*s['xy'], z) + s['body'] + s['tail']
        new += post
    return new + L[end:]

# ---------------------------------------------------------------- brim
def thin(p, tol=0.015):
    """Douglas-Peucker"""
    keep = np.zeros(len(p), bool); keep[[0, -1]] = True; todo = [(0, len(p) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2: continue
        d = p[b] - p[a]; q = p[a + 1:b] - p[a]; n = math.hypot(*d); e = np.abs(d[0] * q[:, 1] - d[1] * q[:, 0]) / n if n > 1e-9 else np.hypot(*q.T); i = int(e.argmax())
        if e[i] > tol: keep[a + 1 + i] = True; todo += [(a, a + 1 + i), (a + 1 + i, b)]
    return p[keep]

def raster(S, R, pad):
    """centre lines S (x0, y0, x1, y1) on a grid of R mm"""
    S = np.asarray(S); o = np.minimum(S[:, :2], S[:, 2:]).min(0) - pad; w, h = np.ceil((np.maximum(S[:, :2], S[:, 2:]).max(0) + pad - o) / R).astype(int) + 1
    n = np.maximum(2, np.ceil(np.hypot(*(S[:, 2:] - S[:, :2]).T) / R * 2).astype(int)); i = np.repeat(np.arange(len(S)), n); t = np.concatenate([np.linspace(0, 1, k) for k in n])[:, None]
    p = np.rint((S[i, :2] + (S[i, 2:] - S[i, :2]) * t - o) / R).astype(int); g = np.zeros((h, w), bool); g[p[:, 1], p[:, 0]] = True
    return g, o

def brim(S, R=0.1):
    """loops around the first layer S, touching it; where two loops would share a place the second is cut"""
    g, o = raster(S, R, BRIM + 3); solid = nd.binary_fill_holes(nd.distance_transform_edt(~g) * R <= 0.2)
    D = nd.gaussian_filter((nd.distance_transform_edt(~solid) - 0.5) * R, 0.8); h, w = D.shape; con = contour_generator(o[0] + np.arange(w) * R, o[1] + np.arange(h) * R, D)
    used = np.zeros((h, w), bool); r = int(round(0.3 / R)); a, b = np.mgrid[-r:r + 1, -r:r + 1]; disc = np.argwhere(a * a + b * b <= r * r) - r
    def stamp(c): q = c + disc; used[q[:, 0], q[:, 1]] = True
    lines = []
    for lev in np.arange(W / 2 - (W - STEP), BRIM - W / 2, STEP):
        for p in con.lines(lev):
            d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
            if d[-1] < 3: continue
            s = np.linspace(0, d[-1], int(d[-1] / 0.1) + 2); p = np.c_[np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])]; c = np.rint((p - o) / R).astype(int)[:, ::-1]; run = []
            for i in range(len(p)):
                if i >= 12: stamp(c[i - 12])
                if used[tuple(c[i])]:
                    if len(run) > 20: lines.append(p[run])
                    run = []
                else: run.append(i)
            if len(run) > 20: lines.append(p[run])
            for q in c[-12:]: stamp(q)
    lines = [thin(l) for l in lines]; at = np.array([5.4, 20.0]); order = []; first = max(range(len(lines)), key=lambda i: np.ptp(lines[i], axis=0).sum())
    order.append(lines.pop(first)); at = order[0][-1]                 # the longest way round first, then always the nearest line
    while lines:
        d = [(math.dist(at, l[e]), i, e) for i, l in enumerate(lines) for e in (0, -1)]; _, i, e = min(d); l = lines.pop(i); order.append(l if e == 0 else l[::-1]); at = order[-1][-1]
    return order

def brim_code(lines, feed):
    out, at = [], None
    for l in lines:
        near = at is not None and math.dist(at, l[0]) < 1.0
        out += [f'G1 X{num(l[0][0])} Y{num(l[0][1])} F9000'] if near else ([] if at is None else ['G1 E-3 F2700']) + hop(*l[0], H)
        out += ([';TYPE:Skirt/Brim', f';WIDTH:{W}'] if at is None else []) + [feed]; p = l[0]
        for q in l[1:]: out.append(f'G1 X{num(q[0])} Y{num(q[1])} E{math.dist(p, q) * FLOW:.5f}'.replace(' E0.', ' E.')); p = q
        at = l[-1]
    return out + ['G1 E-3 F2700']

# ---------------------------------------------------------------- all of it
def grip(L, test, slow):
    a = L.index(';LAYER_CHANGE') + 3; b = next(i for i in range(a, len(L)) if L[i].startswith(';TYPE:') and L[i] != ';TYPE:Skirt/Brim')
    assert L[a] == 'G1 E-3 F2700' and L[a + 5] == ';TYPE:Skirt/Brim' and L[b - 4] == 'G1 Z.4 F9000' and L[b - 2:b] == ['G1 Z.2', 'G1 E3 F2400']; feed = L[a + 7]; assert re.fullmatch(r'G1 F\d+', feed)
    L = L[:a + 1] + L[b - 4:]                                         # skirt and old brim out
    for i in range(len(L) - 4, 1, -1):                                # some layers start with a slide and no lift: lift there too
        if L[i - 2] == ';AFTER_LAYER_CHANGE' and XY.match(L[i]): assert L[i + 1:i + 3] == [f'G1 Z{L[i - 1][1:]}'.replace('Z0.', 'Z.'), 'G1 E3 F2400']; L.insert(i, f'G1 Z{num(float(L[i - 1][1:]) + .2)}')
    if test: L = test_plate(L)
    if slow: L = [l for l in L if not (m := re.fullmatch(r'M106 S([\d.]+)', l)) or float(m[1]) in (0, BRIDGE)]
    L = L[:a + 1] + brim_code(brim([m[1:5] for m in moves(L) if m[0] == 1 and lays(m)]), feed) + L[a + 1:]
    at = [i for i, l in enumerate(L) if l == ';LAYER_CHANGE'] + [L.index('; CR-5 Pro H end')]; M = moves(L); by = {}
    for m in M: by.setdefault(m[0], []).append(m)
    for k, (i, j) in enumerate(zip(at, at[1:]), 1):
        z = float(L[i + 1][3:]); up = f'G1 Z{num(z + .2)}'; cap = None
        if slow and k > 1 and seconds(by[k]) < TMIN:
            lo, hi = 600.0, 3600.0
            while hi - lo > 1: mid = (lo + hi) / 2; lo, hi = (mid, hi) if seconds(by[k], mid) >= TMIN else (lo, mid)
            cap = int(lo)
        for q in range(i, j):
            if L[q].split(' F')[0] == up: L[q] = L[q].replace(up, f'G1 Z{num(z + HOP)}')
            elif cap and (m := re.fullmatch(r'G1 F(\d+)', L[q])) and L[q - 1] != ';WIPE_START': L[q] = f'G1 F{min(int(m[1]), cap)}'
    note = {'brim_width': '8', 'brim_separation': '0', 'skirts': '0', 'retract_lift': '0.4'} | ({'slowdown_below_layer_time': '30', 'max_fan_speed': '0'} if slow else {})
    return [f'; {m[1]} = {note[m[1]]}' if (m := re.match(r'; (\w+) = ', l)) and m[1] in note else l for l in L]

def check(A, B, test, slow):
    """A before, B after: list of (ok, what)"""
    a, b = moves(A), moves(B); res = []; ck = lambda ok, m: res.append((bool(ok), m)); key = lambda m, dx=0: (m[0], round(m[1] + dx, 3), round(m[2], 3), round(m[3] + dx, 3), round(m[4], 3), round(m[5], 3), m[6])
    pa, pb = Counter(key(m) for m in a if lays(m) and not m[8]), Counter(key(m) for m in b if lays(m) and not m[8])
    if test:
        cut = {k: n for k, n in (pa - pb).items() if max(k[1], k[3]) < BLADE}; pa = pa - Counter(cut); col = Counter({(k[0], round(k[1] + DX, 3), k[2], round(k[3] + DX, 3), *k[4:]): n for k, n in pa.items() if max(k[1], k[3]) < COLUMN})
        ck(pb == pa + col, f'every line of the parts is as sliced, the column is there twice ({sum(col.values())} lines each), and only the loose sliver is left out ({sum(cut.values())} lines, up to layer {max(k[0] for k in cut)})')
    else: ck(pb == pa, f'all {sum(pb.values())} lines of the parts are as sliced: same place, height and plastic')
    out = 0.0; bad = 0; long_ = 0; lift = set(); z = 0; old = max((math.hypot(m[3] - m[1], m[4] - m[2]) for m, r in dry(a) if not r), default=0)
    for m, r in dry(b):
        if r and lays(m): bad += 1
        if not lays(m) and m[6] == 0 and not r: long_ = max(long_, math.hypot(m[3] - m[1], m[4] - m[2]))
    ck(bad == 0 and long_ <= max(old, 1.0) + 1e-6, f'filament is pushed back in full before every line; longest move with plastic ready is {long_:.1f} mm (sliced file {old:.1f})')
    zs = {}
    for m in b:
        if lays(m): zs.setdefault(m[0], set()).add(round(m[5], 3))
    n = max(zs); ck(all(zs[k] == {round(k * .2, 3)} for k in range(1, n + 1)), f'each of the {n} layers is laid at one height, 0.2 mm above the last, up to {n * .2:.1f} mm')
    far = [m for m in b if m[6] == 0 and math.hypot(m[3] - m[1], m[4] - m[2]) > 2]; ck({round(m[5] - m[0] * .2, 3) for m in far} == {HOP}, f'all {len(far)} moves longer than 2 mm clear the layer by {HOP} mm')
    S = [m for m in b if m[0] == 1 and lays(m)]; g, o = raster([m[1:5] for m in S], .05, 1); part, po = raster([m[1:5] for m in S if not m[8]], .05, 1); fat = lambda g: nd.distance_transform_edt(~g) * .05 <= .23
    g = fat(g); q = np.argwhere(nd.binary_fill_holes(fat(part))) + np.rint((po - o) / .05).astype(int)[::-1]; g[q[:, 0], q[:, 1]] = True; k = nd.label(g)[1]; ck(k == 1, f'first layer is one piece: the brim touches every part and joins them ({k})')
    X = [q for m in b if lays(m) for q in (m[1], m[3])]; Y = [q for m in b if lays(m) for q in (m[2], m[4])]; ck(min(X) > 7 and max(X) < 295 and min(Y) > 5 and max(Y) < 220, f'all plastic is on the bed and off the purge line: X {min(X):.0f} to {max(X):.0f}, Y {min(Y):.0f} to {max(Y):.0f}')
    br = [m for m in b if m[8] and lays(m)]; ln = sum(math.hypot(m[3] - m[1], m[4] - m[2]) for m in br); ck(ln > 0 and abs(sum(m[6] for m in br) / ln - FLOW) < 1e-4 and {m[7] for m in br} == {m[7] for m in b if m[0] == 1 and lays(m)}, f'brim: {ln / 1000:.1f} m of line at first-layer speed, right amount of plastic for a {W} x {H} mm line')
    by = {}
    for m in b: by.setdefault(m[0], []).append(m)
    T = {k: seconds(v) for k, v in by.items()}; f0 = min(m[7] for k in by if k > 1 for m in by[k] if lays(m))
    if slow: ck(min(T[k] for k in T if k > 1) >= TMIN - .1 and f0 >= 600, f'no layer takes less than {min(T[k] for k in T if k > 1):.0f} s, slowest line {f0 / 60:.0f} mm/s')
    fast = {}
    for m in a:
        if lays(m) and not m[8]: fast[key(m)] = max(fast.get(key(m), 0), m[7])
    ck(all(m[7] <= fast.get(key(m), fast.get(key(m, -DX), 0)) for m in b if lays(m) and not m[8]), 'no line of the parts is faster than sliced')
    return res, sum(T.values()) / 60 - seconds(a) / 60, sum(m[6] for m in b if lays(m))

def dry(M):
    """each move with the filament pulled back at that moment (mm)"""
    r = 0.0
    for m in M:
        if m[6] < 0: r -= m[6]
        elif m[6] > 0 and not lays(m): r = r - m[6]
        yield m, (r if abs(r) > 2e-3 else 0)
