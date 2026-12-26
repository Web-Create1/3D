"""Change heat and first-layer speed in the sliced v6 files without slicing again, and prove that nothing else changed.
ABS: nozzle 235 C (was 245/240), bed 100 C under every line of plastic, first layer at 10 mm/s (was 20 mm/s). The printer stops as the nozzle climbs from
150 with the bed held hot (2026-12-26), so the start code in abs_purple.ini rests the bed heater while the nozzle climbs, then waits for bed 100 again.
The nozzle climbs in steps with a 1 mm lift after each, because the printer saves its place in BIN on the card at every lift: BIN then shows how hot it got.
No G4 pauses: a 5 min heat soak looked like a frozen printer at bed 110 / nozzle 150 and was taken out (2026-12-26).
PLA: the warm-up waits at the full 60 C (was 57), with the part fan turned off first. The same values are in abs_purple.ini and cr5proh_base.ini for the next slice.
Always starts from the files as sliced (commit BASE), so it can be run again. After a new slice it is not needed: the .ini files have the values (but not the second test column).
Then, ABS only, grip_v6.py adds a wide brim that touches the parts, higher lifts, 30 s for each small layer, no cooling fan and a second test column (why: see there).
Writes sd-card/, sd-card-pla/, both zips and gcode_retune_check.txt.   Run: python scripts/retune_v6.py   (about 1 min, needs numpy, scipy, contourpy)"""
import os, re, subprocess, zipfile
from concurrent.futures import ProcessPoolExecutor
from grip_v6 import grip, check, BRIDGE
HERE = os.path.dirname(os.path.abspath(__file__)); V6 = os.path.join(os.path.dirname(HERE), 'versions', 'v6-capital-i')
BASE = '96d0c2a'
WAIT = ' ; wait for the bed (3 C under target so a 100 C bed never stalls)'
OK = {'G1', 'G21', 'G28', 'G29', 'G90', 'G91', 'G92', 'M83', 'M84', 'M104', 'M106', 'M107', 'M109', 'M140', 'M190'}
JOBS = [('sd-card', f'V6{p}.gcode') for p in ('TEST', 'ALL', 'BODY', 'REST')] + [('sd-card-pla', f'PLA-{p}.gcode') for p in ('TEST', 'ALL', 'BODY', 'REST')]

def ini(name, key):
    return re.search(rf'^{key} = (.+)$', open(os.path.join(V6, 'gcode-cr5proh', name), encoding='utf-8').read(), re.M).group(1)

def retune(L, abs_):
    out, layer = [], 0
    if abs_:  # start code straight from the slicer profile, with its numbers filled in
        i, j = L.index('; CR-5 Pro H start'), L.index('G1 Z2.0 F3000')
        L = L[:i] + re.sub(r'\[(\w+)\]', lambda m: ini('abs_purple.ini', m[1]), ini('abs_purple.ini', 'start_gcode')).split('\\n') + L[j + 1:]
    for l in L:
        if l == ';LAYER_CHANGE': layer += 1
        if l.startswith('; start_gcode = '): l = '; start_gcode = ' + ini('abs_purple.ini' if abs_ else 'cr5proh_base.ini', 'start_gcode')
        elif not abs_:
            if l == '; CR-5 Pro H start': out.append(l); l = 'M107 ; part fan off'
            elif l == 'M190 S57' + WAIT: l = 'M190 S60 ; wait for the bed at its full temperature'
        elif l == 'M104 S240 ; set temperature': l = 'M104 S235 ; set temperature'
        elif l == '; first_layer_temperature = 245': l = '; first_layer_temperature = 235'
        elif l == '; temperature = 240': l = '; temperature = 235'
        elif l == '; first_layer_speed = 20': l = '; first_layer_speed = 10'
        elif l == 'G1 F1200' and layer == 1: l = 'G1 F600'
        out.append(l)
    return out

def replay(L):
    """state at every G1 line: (layer, X, Y, Z, E, feed, lays plastic, distance) and, for moves that lay plastic, nozzle, bed and fan"""
    x = y = z = f = noz = bed = fan = 0.0; ab = True; layer = 0; mv = []; heat = []; order = []
    for l in L:
        if l == ';LAYER_CHANGE': layer += 1
        s = l.split(';')[0].strip()
        if not s: continue
        c = s.split()[0]; assert c in OK and s.isascii() and len(s) < 96, s
        v = {a: float(q) for a, q in re.findall(r'([XYZEFS])(-?[\d.]+)', s)}
        if c in ('M104', 'M109'): noz = v['S']
        elif c in ('M140', 'M190'): bed = v['S']
        elif c == 'M106': fan = v['S']
        elif c == 'M107': fan = 0.0
        elif c == 'G90': ab = True
        elif c == 'G91': ab = False
        if layer == 0 and c in ('M104', 'M109', 'M140', 'M190', 'G28', 'G29'): order.append(s)
        if c == 'G1':
            f = v.get('F', f); d = 0 if ab else 1
            nx, ny, nz = (v[a] + d * o if a in v else o for a, o in (('X', x), ('Y', y), ('Z', z)))
            lay = v.get('E', 0) > 0 and (nx, ny) != (x, y)
            mv.append((layer, nx, ny, nz, v.get('E', 0), f, lay, ((nx - x)**2 + (ny - y)**2)**.5 + abs(nz - z))); x, y, z = nx, ny, nz
            if lay: heat.append((layer, noz, bed, fan))
    return mv, heat, order, noz, bed

def one(job):
    d, n = job; abs_ = d == 'sd-card'
    raw = subprocess.run(['git', 'show', f'{BASE}:marauder-mini-v3-3000mah/versions/v6-capital-i/{d}/{n}'], cwd=HERE, capture_output=True, check=True).stdout.decode('ascii')
    old = raw.split('\n'); new = retune(old, abs_); a, b = replay(old), replay(new); res = []
    ck = lambda ok, m: res.append((bool(ok), m))
    lift = [m for m in b[0] if m[0] == 0 and m[3] in (11, 12, 13)]; b = ([m for m in b[0] if m not in lift], *b[1:])
    ck([m[1:5] for m in lift] == ([(5, 20, z, 0) for z in (11, 12, 13)] if abs_ else []), 'added moves: three 1 mm lifts in the corner while the nozzle heats, no plastic' if abs_ else 'no moves added')
    same = len(a[0]) == len(b[0]) and all(p[:5] == q[:5] for p, q in zip(a[0], b[0]))
    ck(same, f'all {len(b[0])} moves go to the same place with the same plastic as the sliced file')
    slow = [(p, q) for p, q in zip(a[0], b[0]) if p[5] != q[5]]
    ck(bool(slow) == abs_ and all(q[0] == 1 and (q[6] or q[7] == q[4] == 0) and p[5] == 1200 and q[5] == 600 for p, q in slow), f'speed changed only on {sum(q[6] for _, q in slow)} first-layer lines of plastic, 20 to 10 mm/s, on no travel, lift or retraction' if abs_ else 'no speed changed')
    ck({q[5] for q in b[0] if q[0] == 1 and q[6]} == ({600.0} if abs_ else {1200.0}), 'every first-layer line of plastic runs at %d mm/s' % (10 if abs_ else 20))
    ck([h[3] for h in a[1]] == [h[3] for h in b[1]], 'fan is the same at every line of plastic')
    t = lambda k: {h[1:3] for h in b[1] if k(h[0])}
    if abs_:
        ck(b[2] == ['M140 S100', 'M104 S150', 'M190 S100', 'G28', 'G29', 'M140 S80', 'M109 S200', 'M109 S220', 'M109 S235', 'M190 S100'], 'start: bed 100, home, probe, bed heater rests, nozzle 200, 220, 235, bed back to 100, purge. No pauses')
        ck(t(lambda k: True) == {(235.0, 100.0)}, 'every line of plastic at nozzle 235 / bed 100')
    else:
        ck(b[2] == ['M140 S60', 'M104 S150', 'M190 S60', 'G28', 'G29', 'M109 S210', 'M190 S60'], 'start: bed 60, home, probe, nozzle 210, purge')
        ck(t(lambda k: k < 2) == {(210.0, 60.0)} and t(lambda k: k > 1) == {(205.0, 60.0)}, 'purge line and first layer at nozzle 210 / bed 60, everything above at 205 / 60')
    ck(b[3] == b[4] == 0 and new[-2:] == old[-2:] and new[-2] == '; prusaslicer_config = end', 'both heaters end at 0 and the file is complete')
    more = sum(q[7] / 10 - q[7] / 20 for p, q in slow) / 60
    if abs_:
        was, new = new, grip(new, n == 'V6TEST.gcode', True); r, dt, _ = check(was, new, n == 'V6TEST.gcode', True); res += r; more += dt; c = replay(new)
        ck({h[1:3] for h in c[1]} == {(235.0, 100.0)} and c[2] == b[2] and c[3] == c[4] == 0 and new[-2:] == old[-2:], 'after the brim and speed changes: same start, still nozzle 235 / bed 100 at every line, heaters end at 0')
        on = lambda r: {h[0] for h in r[1] if h[3] == BRIDGE}; ck({h[3] for h in c[1]} <= {0.0, BRIDGE} and on(c) == on(b), f'fan is off, except 25 % on the bridges of {len(on(c))} layers (sliced file: also on {len({h[0] for h in b[1] if h[3]} - on(b))} layers for cooling)')
    data = '\n'.join(new).encode('ascii'); open(os.path.join(V6, d, n), 'wb').write(data)
    return n, res, more, len(data)

if __name__ == '__main__':
    with ProcessPoolExecutor(8) as ex: R = list(ex.map(one, JOBS))
    lines = [f'scripts/retune_v6.py: each file compared move by move with the file as sliced (commit {BASE})']
    for n, res, more, size in R: lines += [f'\n== {n} ({size} bytes, about {more:.0f} min longer) ==' if more else f'\n== {n} ({size} bytes, same print time) =='] + [f"{'PASS' if ok else 'FAIL'} {m}" for ok, m in res]
    for d, zn in (('sd-card', 'MMv6-sd-card.zip'), ('sd-card-pla', 'MMv6-sd-card-PLA.zip')):
        with zipfile.ZipFile(os.path.join(V6, zn), 'w', zipfile.ZIP_DEFLATED) as z:
            for n in sorted(os.listdir(os.path.join(V6, d))): z.write(os.path.join(V6, d, n), n)
    bad = sum(not ok for r in R for ok, _ in r[1]); lines.append(f'\nSUMMARY {sum(len(r[1]) for r in R) - bad} pass, {bad} fail')
    open(os.path.join(V6, 'gcode_retune_check.txt'), 'w', newline='\n').write('\n'.join(lines) + '\n'); print('\n'.join(lines)); raise SystemExit(bool(bad))
