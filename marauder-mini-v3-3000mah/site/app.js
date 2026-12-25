{
// ---------- page data (all numbers from final_check.txt, gcode_check.txt and slice_report.json) ----------
const SHA = '3310d5b8f9db88fc5ab0a71097d62b9cec6c5dfe647edc1d5394bea295559c1a';
const DIR = 'marauder-mini-v3-3000mah/versions/v5-finger-bays-abs/';
const RAW = p => `https://github.com/Web-Create1/3D/raw/${SHA}/${DIR}${p}`;
const TREE = p => `https://github.com/Web-Create1/3D/tree/${SHA}/${DIR}${p}`;
const BLOB = p => `https://github.com/Web-Create1/3D/blob/${SHA}/${DIR}${p}`;
const PURPLE = '#7b3fb5', BLACK = '#1d1c20';

const gaps = [['Each side', 'to the long walls', 0.75], ['Each end', 'to the floor ribs', 0.45], ['On top', 'under the bay floors', 0.5]];
const shrink = [[0.4, 0.83, 0.53, 'ok'], [0.7, 0.75, 0.45, 'ok'], [1.0, 0.67, 0.37, 'ok'], [1.5, 0.54, 0.24, 'tight']];
const gcode = [
  ['V5BODYA', 'Body', PURPLE, 'purple ABS', 23.95, '4 h 07 m', 'supports 4.1 g'],
  ['V5LIDP', 'Lid + 6 screws', BLACK, 'black PLA', 9.72, '1 h 08 m', 'no supports'],
  ['V5LIDA', 'Lid + 6 screws', PURPLE, 'purple ABS', 8.31, '1 h 10 m', 'no supports'],
  ['V5ALLA', 'Body, lid and 6 screws', PURPLE, 'purple ABS', 32.17, '5 h 17 m', 'supports 4.4 g']];
const settings = [
  ['Layers and walls', '0.4 mm nozzle, 0.2 mm layers, 4 walls, 15 % gyroid infill'],
  ['ABS', '245 °C first layer, then 240 °C. Bed 100 °C, fan 0–25 %, 4 mm brim'],
  ['PLA', '210 °C first layer, then 205 °C. Bed 60 °C, fan 100 %, 3 mm brim'],
  ['Supports', 'Organic, only under the two bay floors']];
const orient = [['Floor down (used)', 24.11, 4029], ['45° on the long axis', 23.32, 0], ['45° on the short axis', 24.81, 44],
  ['Corner down', 24.84, 0], ['Upside down', 23.79, 451]];
const strength = [
  ['Walls, not infill', 'Four walls make every 1.2–1.8 mm wall solid, so the body slices to about 91 % solid. More infill would add weight, not strength.'],
  ['Rounded inside corners', 'Fillets at the screw-column bases, and chamfers where the floor meets the walls and on the bay floors. These are the spots a drop loads.'],
  ['Thicker edges', 'Side-wall top rims 0.8 → 1.35 mm, right rail 0.8 → 1.25 mm. One-line wall spots down from 27 to 6.'],
  ['Steel screws', 'M3 into 3.0 mm thread-forming holes, with 2.1 mm of plastic around each hole.']];
const fixes = [
  ['SD card and power switch', 'A fingertip reaches both, no pen. The bay floor is lower and longer, and the case is 3.7 mm taller.'],
  ['Antenna ports', '45° roofs over the SMA holes and hex-nut pockets, so nothing starts printing in mid-air.'],
  ['Lid wall', 'The switch tab is cut back to the PCB edge. No wall is under 0.4 mm.'],
  ['Supports', 'Only under the two bay floors, 4.1 g, held there by support enforcers in the slicer.'],
  ['Screws', 'A printable M3 × 12 flat-head screw, and the holes also take steel M3 × 12.'],
  ['Print files', 'G-code for purple ABS and black PLA on the CR-5 Pro H, compensated for shrink.']];
const dl = [
  ['For the printer', [['MMv5-sd-card.zip', 'All 4 G-code files', '5.4 MB'], ['sd-card/V5BODYA.gcode', 'Body, purple ABS', '7.7 MB'],
    ['sd-card/V5LIDP.gcode', 'Lid + screws, black PLA', '2.1 MB'], ['sd-card/V5LIDA.gcode', 'Lid + screws, purple ABS', '2.1 MB'],
    ['sd-card/V5ALLA.gcode', 'Everything, purple ABS', '9.6 MB']]],
  ['STL for any slicer', [['print-ready-stl/V5-Body-ABS-x1.007-printready.stl', 'Body, ABS, oriented and scaled', '0.3 MB'],
    ['print-ready-stl/V5-Lid-PLA-x1.003-printready.stl', 'Lid, PLA, oriented and scaled', '0.1 MB'],
    ['print-ready-stl/V5-Lid-ABS-x1.007-printready.stl', 'Lid, ABS, oriented and scaled', '0.1 MB'],
    ['print-ready-stl/V5-Screw-M3x12-printready.stl', 'M3 × 12 screw, lying flat', '2.0 MB']]],
  ['Design files', [['MarauderMiniv3-Bottom-3000mAh-v5.stl', 'Body, as designed', '0.3 MB'], ['MarauderMiniv3-Top-3000mAh-v5.stl', 'Lid, as designed', '0.1 MB'],
    ['MarauderMiniv3-Screw-M3x12-printable-v5.stl', 'Printable screw', '2.0 MB'], ['README.md', 'Full notes, assembly, research', 'page', 'blob'],
    ['gcode-cr5proh', 'Slicer profiles and 3MF plates', 'folder', 'tree']]]];
const src = [
  ['Griffith University: layer strength', 'https://research-repository.griffith.edu.au/server/api/core/bitstreams/4f73da36-309c-53fa-b1e2-481af2093345/content'],
  ['ITEGAM-JETIA: layer strength', 'https://itegam-jetia.org/journal/index.php/jetia/article/view/3038'],
  ['Snapmaker: wall thickness', 'https://www.snapmaker.com/blog/3d-printer-wall-thickness/'],
  ['DigiKey: stronger prints', 'https://www.digikey.com/en/maker/blogs/2025/how-to-make-3d-prints-stronger'],
  ['Hackaday: 45° enclosures', 'https://hackaday.com/2024/02/02/an-alternative-orientation-for-3d-printed-enclosures/'],
  ['Prusa: printing ABS', 'https://help.prusa3d.com/article/abs_2058'],
  ['3DSourced: shrinkage', 'https://www.3dsourced.com/guides/3d-print-shrinkage-pla-abs-petg/'],
  ['Prusa: organic supports', 'https://help.prusa3d.com/article/organic-supports_480131'],
  ['All3DP: printed threads', 'https://all3dp.com/2/3d-printing-threads-and-screws-all-you-need-to-know/'],
  ['Creality CR-5 Pro H', 'https://www.creality.com/products/creality-cr-5-pro-h-3d-printer']];

const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const $ = s => document.querySelector(s);
const bar = (pct, cls = '') => `<div class="track"><div class="fill ${cls}" style="width:${Math.max(pct, 1.5).toFixed(1)}%"></div></div>`;

$('#gaps').innerHTML = gaps.map(([a, b, v]) => `<div class="row"><div class="lab">${a}<small>${b}</small></div>${bar(v * 100, 'acc')}<div class="val">${v.toFixed(2)} mm</div></div>`).join('');
$('#shrink').innerHTML = shrink.map(([s, a, b, f]) => `<tr><td>${s.toFixed(1)} %</td><td>${a.toFixed(2)} mm</td><td>${b.toFixed(2)} mm</td><td class="${f}">${f === 'ok' ? 'Fits' : 'PCB pegs tight'}</td></tr>`).join('');
$('#gcode').innerHTML = gcode.map(([f, w, c, m, g, t, s]) => `<div class="row"><div class="lab"><b>${f}.gcode</b><small><span class="sw" style="background:${c}"></span>${w}, ${m}, ${s}</small></div>${bar(g / 33 * 100, c === BLACK ? 'k' : '')}<div class="val">${g.toFixed(1)} g · ${t}</div></div>`).join('');
$('#settings').innerHTML = settings.map(([k, v]) => `<div><b>${k}</b><span>${v}</span></div>`).join('');
$('#orient').innerHTML = orient.map(([n, g, a], i) => `<div class="row"><div class="lab">${i === 0 ? '<b>' + n + '</b>' : n}</div>${bar(g / 25 * 100, i === 0 ? '' : 'k')}<div class="val">${g.toFixed(1)} g · ${a.toLocaleString('en-US')} mm²</div></div>`).join('');
$('#strength').innerHTML = strength.map(([h, t]) => `<li><b>${h}</b>${t}</li>`).join('');
$('#fixes').innerHTML = fixes.map(([h, t]) => `<li><b>${h}</b>${t}</li>`).join('');
$('#dl').innerHTML = dl.map(([h, items]) => `<div><h3>${h}</h3><ul>${items.map(([p, d, sz, kind]) => {
  const url = kind === 'tree' ? TREE(p) : kind === 'blob' ? BLOB(p) : RAW(p);
  return `<li><a href="${esc(url)}" rel="noopener"><span>${esc(d)}<br><small>${esc(p.split('/').pop())}</small></span><small>${esc(sz)}</small></a></li>`;
}).join('')}</ul></div>`).join('');
$('#src').innerHTML = src.map(([t, u]) => `<li><a href="${esc(u)}" rel="noopener">${esc(t)}</a></li>`).join('');

// ---------- 3D viewer ----------
const box = $('#viewer'), cv = $('#cv'), stat = $('#vstat');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
let renderer = null;
try { if (window.THREE && THREE.STLLoader && THREE.OrbitControls) renderer = new THREE.WebGLRenderer({canvas: cv, antialias: true, alpha: true}); } catch (e) { renderer = null; }
if (!renderer) { box.classList.add('nogl'); stat.textContent = ''; }
else {
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(30, 1.6, 1, 3000);
  const ctl = new THREE.OrbitControls(cam, cv);
  ctl.enableDamping = true; ctl.minDistance = 50; ctl.maxDistance = 700;
  ctl.autoRotate = !reduce; ctl.autoRotateSpeed = 0.7;
  ctl.addEventListener('start', () => { ctl.autoRotate = false; camAnim = null; });

  scene.add(new THREE.HemisphereLight(0xffffff, 0x3b2a58, 0.8));
  const sun = new THREE.DirectionalLight(0xffffff, 0.85); sun.position.set(90, 170, 120); scene.add(sun);
  const rim = new THREE.DirectionalLight(0xd6c6ff, 0.45); rim.position.set(-140, 60, -110); scene.add(rim);

  const M = (c, o = {}) => new THREE.MeshStandardMaterial(Object.assign({color: c, roughness: 0.55, metalness: 0.0}, o));
  const mat = {body: M(0x7b3fb5), lidK: M(0x232128, {roughness: 0.5}), lidP: M(0x7b3fb5), screw: M(0xb8bcc6, {roughness: 0.3, metalness: 0.65}),
    bat: M(0x58a6e0, {transparent: true, opacity: 0.32, depthWrite: false}), pcb: M(0x2c7a55, {transparent: true, opacity: 0.5, depthWrite: false}),
    bed: M(0x2b2833, {roughness: 0.95})};

  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const Q = (x = 0, y = 0, z = 0) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z));
  const qLie = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(V(0, 0, 1), V(1, 0, 0), V(0, 1, 0)));
  const parts = [];   // {obj, pose:{a,e,p:[pos,quat,visible]}}
  const add = (obj, a, e, p) => { scene.add(obj); parts.push({obj, pose: {a, e, p}}); return obj; };

  // stand-ins: battery 51 x 10 x 51 at Y -7.2..2.8, Z -22.2..28.8; PCB 37.8 x 1.55 x 73 at Y 11..12.55
  const bat = add(new THREE.Mesh(new THREE.BoxGeometry(51, 10, 51), mat.bat), [V(0, -2.2, 3.3), Q(), 1], [V(0, -2.2, 3.3), Q(), 1], [V(0, -2.2, 3.3), Q(), 0]);
  const pcb = add(new THREE.Mesh(new THREE.BoxGeometry(37.8, 1.55, 73), mat.pcb), [V(0, 11.78, 0), Q(), 1], [V(0, 30, 0), Q(), 1], [V(0, 11.78, 0), Q(), 0]);
  const bed = add(new THREE.Mesh(new THREE.BoxGeometry(170, 1, 100), mat.bed), [V(9, -0.5, 0), Q(), 0], [V(9, -0.5, 0), Q(), 0], [V(9, -0.5, 0), Q(), 1]);
  bat.renderOrder = pcb.renderOrder = 2;

  let body, lid, screws = [], lidBlack = true;
  const total = 335084 + 142384 + 1955384, got = {};
  const progress = () => { const n = Object.values(got).reduce((a, b) => a + b, 0); stat.textContent = `Loading the 3D model… ${(n / 1e6).toFixed(1)} of ${(total / 1e6).toFixed(1)} MB`; };
  const load = url => new Promise((res, rej) => new THREE.STLLoader().load(url, res, e => { got[url] = e.loaded; progress(); }, rej));
  Promise.all(['models/body.stl', 'models/lid.stl', 'models/screw.stl'].map(load)).then(([gb, gl, gs]) => {
    body = add(new THREE.Mesh(gb, mat.body), [V(0, 0, 0), Q(), 1], [V(0, 0, 0), Q(), 1], [V(-36, 8.7, 0), Q(), 1]);
    lid = add(new THREE.Mesh(gl, lidBlack ? mat.lidK : mat.lidP), [V(0, 0, 0), Q(), 1], [V(0, 34, 0), Q(), 1], [V(30, 16.15, 0), Q(Math.PI), 1]);
    [[-22.9, -33], [22.9, -33], [-22.9, 33], [22.9, 33]].forEach(([x, z], i) => {
      screws.push(add(new THREE.Mesh(gs, mat.screw), [V(x, 16.15, z), Q(), 1], [V(x, 62, z), Q(), 1], [V(82, 1.2, -15 + 10 * i), qLie, 1]));
    });
    stat.textContent = '';
    setMode('a', true);
  }).catch(() => { box.classList.add('nogl'); stat.textContent = ''; });

  // modes, toggles
  let mode = 'a', anim = null, camAnim = null;
  const show = {bat: true, pcb: true, lid: true};
  const views = {a: [V(108, 78, 128), V(0, 3, 0)], e: [V(130, 110, 160), V(0, 18, 0)], p: [V(36, 175, 185), V(9, 0, 0)]};
  const fit = ([pos, tgt]) => [tgt.clone().add(pos.clone().sub(tgt).multiplyScalar(Math.max(1, 1.5 / cam.aspect))), tgt];   // back off on narrow screens
  const vis = (p, m) => !!p.pose[m][2] && !(p.obj === bat && !show.bat) && !(p.obj === pcb && !show.pcb) && !(p.obj === lid && !show.lid);
  function setMode(m, now) {
    mode = m;
    ['a', 'e', 'p'].forEach(k => $('#m-' + k).setAttribute('aria-pressed', String(k === m)));
    const from = parts.map(p => [p.obj.position.clone(), p.obj.quaternion.clone()]);
    parts.forEach(p => { if (!vis(p, m)) p.obj.visible = false; });
    anim = {t0: performance.now(), dur: now || reduce ? 0 : 750, from};
    camAnim = {t0: performance.now(), dur: now || reduce ? 0 : 900, p0: cam.position.clone(), t: ctl.target.clone(), to: fit(views[m])};
  }
  const ease = t => t < 0.5 ? 4 * t * t * t : 1 - ((-2 * t + 2) ** 3) / 2;
  $('#m-a').addEventListener('click', () => setMode('a'));
  $('#m-e').addEventListener('click', () => setMode('e'));
  $('#m-p').addEventListener('click', () => setMode('p'));
  const lidColour = k => { lidBlack = k; if (lid) lid.material = k ? mat.lidK : mat.lidP; $('#c-k').setAttribute('aria-pressed', String(k)); $('#c-p').setAttribute('aria-pressed', String(!k)); };
  $('#c-k').addEventListener('click', () => lidColour(true));
  $('#c-p').addEventListener('click', () => lidColour(false));
  ['bat', 'pcb', 'lid'].forEach(k => $('#t-' + k).addEventListener('click', e => {
    show[k] = !show[k]; e.currentTarget.setAttribute('aria-pressed', String(show[k]));
    parts.forEach(p => { if (!anim) p.obj.visible = vis(p, mode); });
  }));

  cam.position.copy(views.a[0]); ctl.target.copy(views.a[1]);
  const resize = () => { const w = cv.clientWidth, h = cv.clientHeight; if (!w || !h) return; renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); };
  const ro = new ResizeObserver(resize); ro.observe(cv); resize();

  const tick = now => {
    if (anim) {
      const k = anim.dur ? Math.min(1, (now - anim.t0) / anim.dur) : 1, e = ease(k);
      parts.forEach((p, i) => {
        const [pos, q] = p.pose[mode], f = anim.from[i] || [pos, q];
        p.obj.position.lerpVectors(f[0], pos, e); p.obj.quaternion.slerpQuaternions(f[1], q, e);
      });
      if (k >= 1) { parts.forEach(p => { p.obj.visible = vis(p, mode); }); anim = null; }
    }
    if (camAnim) {
      const k = camAnim.dur ? Math.min(1, (now - camAnim.t0) / camAnim.dur) : 1, e = ease(k);
      cam.position.lerpVectors(camAnim.p0, camAnim.to[0], e); ctl.target.lerpVectors(camAnim.t, camAnim.to[1], e);
      if (k >= 1) camAnim = null;
    }
    ctl.update(); renderer.render(scene, cam); requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
}
