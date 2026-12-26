{
// ---------- page data (all numbers from final_check.txt, gcode_check.txt, stress_test.txt and slice_report.json) ----------
const SHA = 'a9d3b580cd7c7237db202c164f52489677fbeacdf952ad6e0a36ab661b89e0a2';
const DIR = 'marauder-mini-v3-3000mah/versions/v6-capital-i/';
const RAW = p => `https://github.com/Web-Create1/3D/raw/${SHA}/${DIR}${p}`;
const TREE = p => `https://github.com/Web-Create1/3D/tree/${SHA}/${DIR}${p}`;
const BLOB = p => `https://github.com/Web-Create1/3D/blob/${SHA}/${DIR}${p}`;

const gaps = [['Each side', 'to the long walls', 0.75], ['Each end', 'to the low stops', 0.45], ['On top', 'under the battery cover', 0.6]];
const shrink = [[0.4, 0.83, 0.53, 'ok'], [0.7, 0.75, 0.45, 'ok'], [1.0, 0.67, 0.37, 'ok'], [1.5, 0.54, 0.24, 'tight']];
const gcode = [
  ['V6TEST', 'One corner, a piece of lid, one screw. Print this first', 1.6, '22 m'],
  ['V6ALL', 'Body, battery cover, lid and 6 screws (2 are spares)', 31.0, '5 h 08 m'],
  ['V6BODY', 'Body alone', 19.5, '3 h 19 m'],
  ['V6REST', 'Battery cover, lid and 6 screws', 11.7, '1 h 49 m']];
const settings = [
  ['Heat', 'Nozzle 245 °C, then 240 °C. Bed 100 °C'],
  ['Fan', 'Off, up to 25 % on bridges and very short layers'],
  ['Layers and walls', '0.4 mm nozzle, 0.2 mm layers, 4 walls'],
  ['Supports', 'Off. 4 mm brim']];
const stress = [['Down on one end', 2.15, 'bends 0.95 mm'], ['Sideways', 3.16, 'bends 0.30 mm'], ['Twist', 2.14, 'bends 0.48 mm']];
const orient = [["Floor down (used)", 19.5, "3 h 19 m"], ["Upside down", 23.5, "4 h 28 m"], ["Tilted 45° on its length", 23.6, "4 h 56 m"], ["Tilted 45° on its width", 23.7, "4 h 35 m"], ["Standing on a corner", 25.9, "5 h 27 m"]];
const strength = [
  ['Truss ribs', 'The sides are a 0.95 mm skin with 1.8 mm ribs, like a row of small I-beams.'],
  ['A narrow top', 'Only the battery needs 51 mm. The board above it needs 38 mm, so the case narrows there.'],
  ['45° shapes', 'Shoulders, brackets and port roofs lean at 45°, so they print without supports. The cover lies on its flat underside.'],
  ['The right corners', 'Hips and waist flare out in a curve toward the antenna end, where the case bends most, and the ends rise from the hips at 45°, not in a square step.'],
  ['Screws lying down', 'The layers run along each screw, not across it, and a smooth full-width neck crosses the lid.']];
const fixes = [
  ['A way in for the battery', 'The waist above the battery is now a separate cover that drops in after it. The check moves every part in, step by step.'],
  ['Shape', 'A capital I with truss ribs, LAPUTA on the back, and GPS and WIFI marked on the lid.'],
  ['Printed screws that hold', '5.4 mm screws with matching threads in the case. Steel M3 screws don\'t fit. v5\'s printed ones had no thread to grip.'],
  ['One finger bay', 'On the left, for the microSD card and power switch, with notches in the lid that show where they are.'],
  ['All purple ABS', 'One material and one plate.']];
const dl = [
  ['For the printer', [['MMv6-sd-card.zip', 'All 4 G-code files', '5.3 MB'], ['sd-card/V6TEST.gcode', 'Screw test, print first', '1.2 MB'],
    ['sd-card/V6ALL.gcode', 'Everything', '9.8 MB'], ['sd-card/V6BODY.gcode', 'Body alone', '6.4 MB'], ['sd-card/V6REST.gcode', 'Cover, lid and 6 screws', '3.5 MB']]],
  ['STL for any slicer, supports off', [['print-ready-stl/V6-Body-ABS-x1.007.stl', 'Body, scaled for ABS', '1.4 MB'], ['print-ready-stl/V6-BatteryCover-ABS-x1.007.stl', 'Battery cover, scaled for ABS', '0.1 MB'],
    ['print-ready-stl/V6-Lid-ABS-x1.007.stl', 'Lid, scaled for ABS', '0.2 MB'], ['print-ready-stl/V6-Screw-ABS-x1.007.stl', 'Screw, print 4 or more', '0.4 MB'],
    ['print-ready-stl/V6-ScrewTest-Column-ABS-x1.007.stl', 'Test corner', '0.3 MB'], ['print-ready-stl/V6-ScrewTest-Lid-ABS-x1.007.stl', 'Test piece of lid', '0.1 MB']]],
  ['Design files', [['README.md', 'Full print and assembly guide', 'page', 'blob'], ['cad', 'STEP and CAD source', 'folder', 'tree'],
    ['gcode-cr5proh', 'Slicer profiles and 3MF plates', 'folder', 'tree'], ['MarauderMiniv3-Bottom-3000mAh-v6.stl', 'Body, not scaled', '1.4 MB'],
    ['MarauderMiniv3-BatteryCover-3000mAh-v6.stl', 'Battery cover, not scaled', '0.1 MB'], ['MarauderMiniv3-Top-3000mAh-v6.stl', 'Lid, not scaled', '0.2 MB'], ['MarauderMiniv3-Screw-P5.4x1.8x12-v6.stl', 'Screw, not scaled', '0.4 MB']]]];
const src = [
  ['eFunda: ribs', 'https://www.efunda.com/designstandards/plastic_design/ribs.cfm'],
  ['Stratasys: FDM design guide', 'https://www.stratasys.com/siteassets/sdm/content---website-storage/design-guides/dg_sdm_fdm_0725a.pdf'],
  ['NSF: infill and stiffness', 'https://par.nsf.gov/servlets/purl/10087301'],
  ['Hackaday: print settings and strength', 'https://hackaday.com/2024/02/25/one-object-to-print-but-so-many-settings/'],
  ['ETASR: enclosure and ABS', 'https://etasr.com/index.php/ETASR/article/view/9762'],
  ['Prusa: modelling for printing', 'https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135'],
  ['Tom\'s Hardware: no supports', 'https://www.tomshardware.com/how-to/3d-print-without-supports'],
  ['Top3DShop: CR-5 Pro H', 'https://top3dshop.com/blog/creality-cr-5-pro-h-3d-printer-in-depth-review']];

const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const $ = s => document.querySelector(s);
const bar = (pct, cls = '') => `<div class="track"><div class="fill ${cls}" style="width:${Math.max(pct, 1.5).toFixed(1)}%"></div></div>`;

$('#gaps').innerHTML = gaps.map(([a, b, v]) => `<div class="row"><div class="lab">${a}<small>${b}</small></div>${bar(v * 100, 'acc')}<div class="val">${v.toFixed(2)} mm</div></div>`).join('');
$('#shrink').innerHTML = shrink.map(([s, a, b, f]) => `<tr><td>${s.toFixed(1)} %</td><td>${a.toFixed(2)} mm</td><td>${b.toFixed(2)} mm</td><td class="${f}">${f === 'ok' ? 'Fits' : 'PCB pegs tight'}</td></tr>`).join('');
$('#gcode').innerHTML = gcode.map(([f, w, g, t]) => `<div class="row"><div class="lab"><b>${f}.gcode</b><small>${w}</small></div>${bar(g / 30 * 100)}<div class="val">${g.toFixed(1)} g · ${t}</div></div>`).join('');
$('#stress').innerHTML = stress.map(([n, f, b]) => `<div class="row aim"><div class="lab">${n}<small>${b}</small></div>${bar(f / 4 * 100)}<div class="val">${f.toFixed(2)}</div></div>`).join('');
$('#settings').innerHTML = settings.map(([k, v]) => `<div><b>${k}</b><span>${v}</span></div>`).join('');
$('#orient').innerHTML = orient.map(([n, g, t], i) => `<div class="row"><div class="lab">${i === 0 ? '<b>' + n + '</b>' : n}</div>${bar(g / 30 * 100, i === 0 ? '' : 'k')}<div class="val">${g.toFixed(1)} g · ${t}</div></div>`).join('');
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
  const mat = {body: M(0x5b2a93), cover: M(0x8450c0), lid: M(0x6f3bb0), screw: M(0x9166cc), gold: M(0xd9b24a, {roughness: 0.35, metalness: 0.6}), ant: M(0x26222e, {roughness: 0.6}),
    bat: M(0x58a6e0, {transparent: true, opacity: 0.32, depthWrite: false}), pcb: M(0x2c7a55, {transparent: true, opacity: 0.5, depthWrite: false}),
    bed: M(0x2b2833, {roughness: 0.95})};

  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const Q = (x = 0, y = 0, z = 0) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z));
  const qLie = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(V(0, 0, -1), V(1, 0, 0), V(0, -1, 0)));   // screw on its flat
  const parts = [];   // {obj, pose:{a,e,p:[pos,quat,visible]}}
  const add = (obj, a, e, p) => { scene.add(obj); parts.push({obj, pose: {a, e, p}}); return obj; };

  // stand-ins: battery 51 x 10 x 51 at Y -7.2..2.8, Z -22.2..28.8; PCB 37.8 x 1.55 x 73 at Y 11..12.55
  const bat = add(new THREE.Mesh(new THREE.BoxGeometry(51, 10, 51), mat.bat), [V(0, -2.2, 3.3), Q(), 1], [V(0, 4, 3.3), Q(), 1], [V(0, -2.2, 3.3), Q(), 0]);
  const pcb = add(new THREE.Mesh(new THREE.BoxGeometry(37.8, 1.55, 73), mat.pcb), [V(0, 11.78, 0), Q(), 1], [V(0, 42, 0), Q(), 1], [V(0, 11.78, 0), Q(), 0]);
  const ants = [-14, 14].map(x => {   // SMA stub and a short antenna, lying along -Z
    const g = new THREE.Group(), cyl = (r, l, z, m) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, l, 40), m); c.rotation.x = Math.PI / 2; c.position.z = z; g.add(c); };
    cyl(3.1, 12, -38.5, mat.gold); cyl(5, 9, -44, mat.ant); cyl(3.9, 34, -65, mat.ant);
    return add(g, [V(x, 4.8, 0), Q(), 1], [V(x, -11.2, -16), Q(), 1], [V(x, 4.8, 0), Q(), 0]);
  });
  const bed = add(new THREE.Mesh(new THREE.BoxGeometry(222, 1, 100), mat.bed), [V(4, -0.5, 0), Q(), 0], [V(4, -0.5, 0), Q(), 0], [V(4, -0.5, 0), Q(), 1]);
  bat.renderOrder = pcb.renderOrder = 2;

  let body, cover, lid, screws = [];
  const total = 1365184 + 52084 + 221884 + 366584, got = {};
  const progress = () => { const n = Object.values(got).reduce((a, b) => a + b, 0); stat.textContent = `Loading the 3D model… ${(n / 1e6).toFixed(1)} of ${(total / 1e6).toFixed(1)} MB`; };
  const load = url => new Promise((res, rej) => new THREE.STLLoader().load(url, res, e => { got[url] = e.loaded; progress(); }, rej));
  Promise.all(['models/body.stl', 'models/cover.stl', 'models/lid.stl', 'models/screw.stl'].map(load)).then(([gb, gc, gl, gs]) => {
    body = add(new THREE.Mesh(gb, mat.body), [V(0, 0, 0), Q(), 1], [V(0, -16, 0), Q(), 1], [V(-66, 8.6, 0), Q(), 1]);
    cover = add(new THREE.Mesh(gc, mat.cover), [V(0, 0, 0), Q(), 1], [V(0, 17, 0), Q(), 1], [V(66, -3.4, 12), Q(), 1]);
    lid = add(new THREE.Mesh(gl, mat.lid), [V(0, 0, 0), Q(), 1], [V(0, 46, 0), Q(), 1], [V(1, 16.15, 0), Q(Math.PI), 1]);
    [[-26.2, -33.6], [26.2, -33.6], [-26.2, 33.6], [26.2, 33.6]].forEach(([x, z], i) => {
      screws.push(add(new THREE.Mesh(gs, mat.screw), [V(x, 16, z), Q(), 1], [V(x, 78, z), Q(), 1], [V(50 + 18 * i, 1.85, -30), qLie, 1]));
    });
    stat.textContent = '';
    setMode('a', true);
  }).catch(() => { box.classList.add('nogl'); stat.textContent = ''; });

  // modes, toggles
  let mode = 'a', anim = null, camAnim = null;
  const show = {bat: true, pcb: true, lid: true, ant: true, cov: true};
  const views = {a: [V(-118, 128, 118), V(0, 1, -12)], e: [V(-165, 120, 176), V(0, 22, -10)], p: [V(30, 205, 215), V(4, 0, 0)]};
  const fit = ([pos, tgt]) => [tgt.clone().add(pos.clone().sub(tgt).multiplyScalar(Math.max(1, 1.2 / cam.aspect))), tgt];   // back off on narrow screens
  const vis = (p, m) => !!p.pose[m][2] && !(p.obj === bat && !show.bat) && !(p.obj === pcb && !show.pcb) && !((p.obj === lid || screws.includes(p.obj)) && !show.lid && m !== 'p') && !(ants.includes(p.obj) && !show.ant) && !(p.obj === cover && !show.cov && m !== 'p');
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
  ['bat', 'pcb', 'lid', 'ant', 'cov'].forEach(k => $('#t-' + k).addEventListener('click', e => {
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
