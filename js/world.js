// The 3D stage: three boxes, dishes, camera moves, picking.
import * as THREE from 'three';
import { GLTFLoader, OrbitControls, MeshoptDecoder } from 'three';
import { makeStudio, food, shared, softness, bakedLight, loadLid, table, PLATE, bitmap, picture, upload, useCard } from './looks.js';
import { Q as fitQ, LEVEL, stepDown } from './level.js';
import { LAYOUT } from './layout.js';
import { DISHES, freeRect, progress, go, turned, hover, zoomed, place as beside, talk, body } from './main.js';

const H = 5.2, calm = matchMedia('(prefers-reduced-motion:reduce)').matches, RAD = Math.PI / 180;
const ease = x => x < .5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2, out = x => 1 - (1 - x) ** 3;
// best side of each dish: turn, height of the camera
const POSE = { tazukuri: [18, 46], datemaki: [30, 40], konbumaki: [14, 34], kazunoko: [12, 46], kuromame: [18, 46], kinton: [18, 44], kamaboko: [-16, 38], ebi: [100, 50], buri: [14, 42], namasu: [16, 42], renkon: [34, 34], satoimo: [14, 40], kuwai: [14, 26], ninjin: [12, 54], shiitake: [12, 48], kinkan: [16, 36], gobo: [22, 40], kinusaya: [62, 38] };
// how each dish moves: [give 0..1, swings per second, damping, hop when set down]
const BODY = { tazukuri: [.14, 7, .4, .22], datemaki: [.85, 4.4, .30, .05], konbumaki: [.42, 5.2, .36, .08], kazunoko: [.75, 5, .28, .06], kuromame: [0, 6, .4, .16], kinton: [0, 6, .5, .14], kamaboko: [1, 5, .24, .06], ebi: [.9, 4.2, .24, .05], buri: [.5, 4.8, .36, .05], namasu: [.30, 5, .32, .10], renkon: [.10, 8, .4, .24], satoimo: [.42, 5, .38, .08], kuwai: [.12, 7, .4, .20], ninjin: [.26, 6, .38, .12], shiitake: [.72, 4.4, .30, .05], kinkan: [.38, 5.4, .34, .14], gobo: [.08, 8, .4, .24], kinusaya: [.55, 5.4, .30, .06] };
// where the three boxes and the lid stand: [x, y, z, turn]
const SET = {
  closed: { lid: [0, 3 * H, 0, 0], tier: [[0, 2 * H, 0, 0], [0, H, 0, 0], [0, 0, 0, 0]] },
  wide: { lid: [20.5, 0, -15.5, -14], tier: [[-1.5, 0, -14, 9], [-12.6, 0, 9.4, 9], [11.4, 0, 7.4, 9]] },
  tall: { lid: [60, 0, -40, 0], tier: [[-5.4, 0, -21.5, 9], [5.0, 0, 1.2, 9], [-4.2, 0, 24, 9]] }
};

// how the box and the plate stand together: [x, z, turn of the box], [x, z] of the plate
const PAIR = { side: { box: [-10.3, -2.6, 4], plate: [9.7, 3.2] }, step: { box: [-7.4, -6.9, 3], plate: [9.3, 9.5] }, stack: { box: [0, -11, 0], plate: [0, 9] } };
// some dishes look better on the plate turned a little
const TURN = { kinusaya: -38, renkon: -16, datemaki: -12, konbumaki: -12, buri: -10, kamaboko: 12, gobo: -12, tazukuri: -14, kinkan: -12 };

let lost = false;
export async function start({ view }) {
  const canvas = document.getElementById('stage'), maps = ['map', 'roughnessMap', 'normalMap'];
  const R = new THREE.WebGLRenderer({ canvas, antialias: fitQ.smooth, alpha: true, stencil: false, powerPreference: LEVEL ? 'default' : 'high-performance' }); useCard(R);
  // the graphics card gave up (too little memory, or the phone took it back): start again, one step lighter if it happened in full view
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); const seen = !document.hidden; lost = true; setTimeout(() => { if (seen) stepDown(); else location.reload(); }, seen ? 250 : 0); });
  R.toneMapping = THREE.CustomToneMapping; R.toneMappingExposure = 1.40;
  const scene = new THREE.Scene(); scene.environment = makeStudio(R);
  const cam = new THREE.PerspectiveCamera(26, 1, 2, 600), ctl = new OrbitControls(cam, canvas);
  ctl.enableDamping = true; ctl.dampingFactor = .07; ctl.enablePan = false; ctl.rotateSpeed = .85; ctl.autoRotateSpeed = 1.0;

  /* ----- models ----- */
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder);
  // one picture is decoded at a time: twenty at once is what a phone cannot hold
  let line = Promise.resolve(); const one = url => { const p = line.then(() => bitmap(url)); line = p.catch(() => {}); return p; };
  L.register(parser => { parser.textureLoader = { isImageBitmapLoader: true, load(url, done, _, fail) { one(url).then(done, fail); } }; return { name: 'img_textures' }; });
  const tiers = [0, 1, 2].map(() => new THREE.Group()), lid = new THREE.Group(), units = [lid, ...tiers]; scene.add(...units);
  const load = async (n, tries = 2) => { try { const g = (await L.loadAsync(`${fitQ.dir}${n}.glb`)).scene; g.traverse(o => { if (o.isMesh) { o.material = food(o.material, n); if (o.material.uniforms?.k) { g.userData.shade = o; o.renderOrder = -1; o.raycast = () => {}; } for (const k of maps) if (o.material.name !== 'lid') upload(o.material[k]); } }); return g; } catch (e) { if (tries) { await new Promise(r => setTimeout(r, 700)); return load(n, tries - 1); } throw e; } };
  const dishes = {}, place = (o, p) => { o.position.set(p.x, p.y, p.z); o.rotation.set(0, p.r * RAD, 0); o.scale.setScalar(p.s); };
  const copySkin = (m, from) => { m.onBeforeCompile = sh => { from.onBeforeCompile(sh); Object.assign(sh.uniforms, m.userData.soft); }; m.customProgramCacheKey = from.customProgramCacheKey; };
  const addDish = async d => {
    const g = await load(d.id), p = LAYOUT[d.id], h = new THREE.Group(), sh = g.userData.shade; sh.visible = false; sh.userData.y = sh.position.y; h.add(g); place(h, p); h.userData.id = d.id; tiers[d.tier - 1].add(h);
    const b = new THREE.Box3(); g.children.forEach(c => { if (c !== sh) b.expandByObject(c); }); const s = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3());
    const [give, hz, damp, hop] = BODY[d.id] || [.3, 5, .35, .1], skins = [];
    g.traverse(o => { const U = o.material?.userData.soft; if (U) { o.updateMatrix(); let m = o.matrix.clone(), q = o.parent; while (q && q !== g) { q.updateMatrix(); m.premultiply(q.matrix); q = q.parent; } const e = m.elements; U.uG.value.set(e[12], e[13], e[14], e[0]); U.uD.value.set(c.x, c.z, Math.max(s.x, s.z) / 2, s.y); skins.push(U); } }); sh.material.uniforms.uG.value.set(sh.position.x, 0, sh.position.z, sh.scale.x); for (const u of [...skins, sh.material.uniforms]) u.uP.value.set(c.x, c.z, 0);
    const k = dishes[d.id] = { d, h, g, sh, home: p, size: s, mid: c, tier: tiers[d.tier - 1], more: [], glow: 0, to: 0, give, w: hz * 6.2832, damp, hop, skins, x: [0, 0, 0, 0, 0], v: [0, 0, 0, 0, 0], slot: 0, turn: (TURN[d.id] || 0) * RAD, pos: null, vel: new THREE.Vector3(), air: 0, lie: 0 };
    for (const q of p.also || []) { const e = new THREE.Group(), x = g.clone(); x.traverse(o => { if (o.material?.uniforms?.k) o.visible = false; else if (o.material?.userData.soft) { const U = o.material.userData.soft, m = o.material.clone(); m.userData.soft = { ...softness(), uGlow: U.uGlow, uG: U.uG, uD: U.uD }; m.defines = { ...o.material.defines }; copySkin(m, o.material); o.material = m; } }); e.add(x); place(e, q); e.userData.id = d.id; e.userData.y = q.y; tiers[d.tier - 1].add(e); k.more.push(e); }
    const t = twigs[d.tier - 1]; if (t) { const b2 = new THREE.Box3(new THREE.Vector3(p.x + b.min.x, 0, p.z + b.min.z), new THREE.Vector3(p.x + b.max.x, 30, p.z + b.max.z)).expandByScalar(-.15); k.twig = b2.intersectsBox(t); }
    wake(4);
  };
  let state = null, cur = null, tw = null, frames = 0, last = 0, busy = false, spread = false;
  const tallScreen = () => { const f = freeRect(); return f.w < f.h * .95; };

  /* ----- camera ----- */
  const C = { az: .6, el: .5, d: 90, x: 0, y: 8, z: 0, ox: 0, oy: 0 };
  const put = () => { const e = C.el, r = C.d; cam.position.set(C.x + r * Math.cos(e) * Math.sin(C.az), C.y + r * Math.sin(e), C.z + r * Math.cos(e) * Math.cos(C.az)); ctl.target.set(C.x, C.y, C.z); cam.lookAt(ctl.target); };
  const read = () => { const v = cam.position.clone().sub(ctl.target); C.d = v.length(); C.el = Math.asin(v.y / C.d); C.az = Math.atan2(v.x, v.z); };
  const offset = () => { cam.setViewOffset(innerWidth, innerHeight, C.ox, C.oy, innerWidth, innerHeight); };
  /* distance at which a w×h (cm, as seen) subject fills the free part of the screen */
  const fit = (w, h, f, pad = 1) => { const px = Math.min(f.w / w, f.h / h) * pad; return innerHeight / px / (2 * Math.tan(cam.fov * Math.PI / 360)); };
  function goal(v) {
    const f = freeRect(), tall = tallScreen(), g = { ox: innerWidth / 2 - (f.x + f.w / 2), oy: innerHeight / 2 - (f.y + f.h / 2) };
    if (v.mode === 'home' && !spread) return { ...g, az: .55, el: .46, d: fit(33, 31, f, .9), x: 0, y: 8, z: 0 };
    if (v.mode === 'home') return tall ? { ...g, az: 0, el: 57 * RAD, d: fit(37, 66, f, 1), x: 0, y: 1, z: 2 } : { ...g, az: 0, el: 50 * RAD, d: fit(55, 45, f, .98), x: .6, y: 1, z: -1.5 };
    if (v.mode === 'tier') return { ...g, az: 0, el: (tall ? 66 : 57) * RAD, d: fit(tall ? 23.4 : 25, tall ? 23.6 : 24, f, tall ? .98 : .97), x: 0, y: 3.2, z: .5 };
    const P = pair(), k = dishes[v.dish.id], p = POSE[v.dish.id], top = PLATE.well + k.size.y * .42;
    if (!v.near) return { ...P.view, x: P.plate[0], y: top, z: P.plate[1] };
    const el = (tall ? Math.max(p[1], 50) : p[1]) * RAD, a = Math.max(-34, Math.min(34, p[0])) * RAD, r = Math.hypot(k.size.x, k.size.z), w = Math.max(r * .92, 7), h = Math.max(k.size.y * Math.cos(el) + r * .9 * Math.sin(el), 6);
    return { ...g, az: a + k.turn, el, d: fit(w, h, f, tall ? .80 : .70), x: P.plate[0], y: top, z: P.plate[1] };
  }
  /* the box and the plate together: of the ways they can stand and the heights to look from, the one that shows them largest */
  const outline = P => { const q = [], c = Math.cos(P.box[2] * RAD), n = Math.sin(P.box[2] * RAD); for (const x of [-10, 10]) for (const z of [-10, 10]) for (const y of [0, 5.4]) q.push([P.box[0] + x * c + z * n, y, P.box[1] - x * n + z * c]); for (let i = 0; i < 24; i++) { const a = i * Math.PI / 12; for (const y of [0, 2, 5]) { const r = y > 2 ? 4.5 : PLATE.edge; q.push([P.plate[0] + r * Math.cos(a), y, P.plate[1] + r * Math.sin(a)]); } } return q; };
  function frame(P, el, f, pad) {
    const K = innerHeight / 2 / Math.tan(cam.fov * Math.PI / 360), se = Math.sin(el), ce = Math.cos(el), pts = outline(P).map(([x, y, z]) => { x -= P.plate[0]; y -= 1.8; z -= P.plate[1]; return [x, y * ce - z * se, y * se + z * ce]; });
    const box = d => { let a = 1e9, b = -1e9, c = 1e9, e = -1e9; for (const [x, y, z] of pts) { const m = K / (d - z); a = Math.min(a, x * m); b = Math.max(b, x * m); c = Math.min(c, y * m); e = Math.max(e, y * m); } return [a, b, c, e]; };
    let lo = 40, hi = 420; for (let i = 0; i < 26; i++) { const d = (lo + hi) / 2, [a, b, c, e] = box(d); if (b - a > f.w * pad || e - c > f.h * pad) lo = d; else hi = d; }
    const [a, b, c, e] = box(hi); return { az: 0, el, d: hi, ox: innerWidth / 2 + (a + b) / 2 - f.x - f.w / 2, oy: innerHeight / 2 - (c + e) / 2 - f.y - f.h / 2 };
  }
  let pairKey = '', pairNow = null;
  function pair() {
    const f = freeRect('dish'), key = [f.x, f.y, f.w, f.h].map(Math.round).join(); if (key === pairKey) return pairNow; let best = null;
    for (const n of f.w < f.h * 1.12 ? ['stack'] : ['side', 'step']) for (const e of n === 'stack' ? [58, 54, 50, 46, 42] : [52, 47, 42]) { const view = frame(PAIR[n], e * RAD, f, .94), cost = view.d * (1 + Math.abs(e - 52) * .006 + (n === 'step' ? .05 : 0)); if (!best || cost < best.cost) best = { ...PAIR[n], name: n, view, cost }; }
    pairKey = key; return pairNow = best;
  }
  const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

  /* ----- choreography ----- */
  const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion();
  function seat(v) {   // target of the lid and each box
    if (v.mode === 'home') { const s = SET[spread ? (tallScreen() ? 'tall' : 'wide') : 'closed']; return [s.lid, ...s.tier].map((p, i) => ({ p, on: i > 0 || !spread || !tallScreen() })); }
    if (v.mode === 'dish') { const b = pair().box; return [0, 1, 2, 3].map(i => i === v.tier ? { p: [b[0], 0, b[1], b[2]], on: true } : { p: [i === 0 ? 70 : -72, 0, i === 0 ? -50 : b[1], 0], on: false }); }
    return [0, 1, 2, 3].map(i => i === v.tier ? { p: [0, 0, 0, 0], on: true } : { p: [i === 0 ? 70 : (i - v.tier) * 62, 0, i === 0 ? -50 : 0, 0], on: false });
  }
  function show(v, first = !state) {
    if (v.mode === 'dish' && !dishes[v.dish.id]) { waiting = v; return; }
    if (tw?.trip && !first && !calm) { queued = v; talk(false); return; }
    waiting = queued = null; if (!first) read(); lift(null); zoomed(!!v.near); if (!(cur && v.mode === 'dish' && dishes[v.dish.id] === cur) || tw?.trip) talk(false);
    const from = { ...C }, to = goal(v); to.az = from.az + wrap(to.az - from.az);
    const items = [], next = v.mode === 'dish' ? dishes[v.dish.id] : null, move = (fn, a = 0, b = 1) => items.push({ fn, a, b });
    const instant = first || calm, opening = v.mode === 'home' && state?.mode === 'home' && units[1].position.y > 1, old = cur && cur !== next ? cur : null, same = next && next === cur, swap = old && next, far = swap && old.d.tier !== next.d.tier;
    // when things happen, 0..1 of the whole move: box away, box in, plate, [up, across, down] of the dish that leaves the plate and of the one that comes
    const W = same || (!old && !next) ? { ms: opening ? 2200 : same ? 1100 : 1250, in: [0, 1], off: [0, 1], view: [0, 1] }
      : far ? { ms: 3700, old: [0, .13, .09, .35, .33, .44], off: [.42, .68], in: [.44, .72], neu: [.66, .78, .76, .935, .91, 1], view: [0, .7] }
      : swap ? { ms: 2800, old: [0, .17, .12, .46, .43, .58], off: [0, .5], in: [0, .5], neu: [.36, .53, .52, .87, .84, 1], view: [0, .8] }
      : next ? { ms: 2450, off: [0, .42], in: [0, .40], plate: [.05, .47], neu: [.19, .44, .42, .83, .79, 1], view: [0, .74] }
      : { ms: 2100, old: [0, .24, .18, .62, .57, .75], plate: [.48, .92], in: [.60, 1], off: [.30, .9], view: [.22, 1] };
    const P = pair(), stay = new THREE.Vector3(P.plate[0], 0, P.plate[1]);
    seat(v).forEach(({ p, on }, i) => {
      const o = units[i], a = [o.position.x, o.position.y, o.position.z, o.rotation.y], b = [p[0], p[1], p[2], p[3] * RAD], s_ = o.children[0]?.userData.shade; if (s_) { s_.userData.y ??= s_.position.y; s_.visible = false; }
      const under = y => { if (s_) { s_.visible = o.visible && y < 9; s_.position.y = s_.userData.y - y; s_.material.uniforms.k.value = Math.exp(-Math.max(y, 0) / 3.2); } };
      const land = () => { o.visible = on; under(0); if (s_) s_.visible = b[1] < .1 && on; };
      if (first) { o.position.set(...b.slice(0, 3)); o.rotation.y = b[3]; land(); return; }
      if (Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < .01) { o.visible = on; land(); return; }
      if (!on && !o.visible) { o.position.set(...b.slice(0, 3)); o.rotation.y = b[3]; return; }
      if (!o.visible) { o.visible = true; if (v.mode === 'dish') { a[0] = b[0]; a[1] = 0; a[2] = -84; a[3] = 0; } }
      const [s, f] = opening ? [[0, .62], [.12, .74], [.24, .86], [.34, .96]][i] : on ? W.in : W.off;
      move(k => { const e = ease(k); o.position.set(a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * (opening ? ease(Math.max(0, (k - .35) / .65)) : e) + (opening ? Math.sin(Math.PI * k) * (i ? 3 : 9) : 0), a[2] + (b[2] - a[2]) * e); o.rotation.y = a[3] + (b[3] - a[3]) * e; under(o.position.y); if (k === 1) land(); }, s, f);
    });
    // the plate glides in, touches down and rocks; or goes away again
    const want = !!next; if (instant || same) { const a = plate.position.clone(); plate.visible = want; if (want) { plate.rotation.set(0, 0, 0); if (same && !instant) move(k => { plate.position.lerpVectors(a, stay, ease(k)); under(plate, 0); }); else { plate.position.copy(stay); under(plate, 0); } } }
    else if (W.plate) { const a = plate.visible && want ? plate.position.clone() : null, p0 = want ? a || V().set(stay.x + 40, 10, stay.z + 7) : plate.position.clone(), p1 = want ? stay : V().set(p0.x + 42, 9, p0.z + 7); plate.visible = true; wob.on = 0;
      move(k => { if (want) { const e = out(k), y = p0.y * (1 - ease(span(k, .25, 1))) ; plate.position.set(p0.x + (p1.x - p0.x) * e, y, p0.z + (p1.z - p0.z) * e); plate.rotation.set(0, -1.5 * (1 - e), -.20 * (1 - e)); if (y < 3) plate.rotation.z *= y / 3; if (k === 1) { plate.rotation.set(0, 0, 0); wob.on = 1; wob.t = 0; } }
        else { const e = k * k * (1.5 - .5 * k); plate.position.set(p0.x + (p1.x - p0.x) * e, p1.y * ease(span(k, 0, .8)), p0.z + (p1.z - p0.z) * e); plate.rotation.set(0, 1.2 * e, -.18 * span(k, .1, .8)); if (k === 1) plate.visible = false; } under(plate, plate.position.y); }, ...W.plate); }
    // one dish on its way between its place in the box and the plate; lifted straight up, carried over everything, let down
    const trip = (p, t, home) => {
      const w = V(), wq = Q(), e1 = V(), q1 = Q(), a = p.h.position.clone(), q0 = p.h.quaternion.clone(), s0 = p.h.scale.x, free = p.h.parent === scene, onPlate = p === cur; let done = false; scene.attach(p.h); p.h.visible = true; p.pos = null; p.kick = false; p.slot = home ? p.slot : slot = 1 - slot; if (free && home) q0.copy(p.h.quaternion);
      items.push({ a: 0, b: 1, fn: k => {
        if (done) return; p.tier.updateWorldMatrix(true, false); place(D, p.home); w.copy(D.position).applyMatrix4(p.tier.matrixWorld); p.tier.getWorldQuaternion(wq).multiply(D.quaternion); seatOn(p, e1, q1);
        if (k > t[0] && !p.kick) { p.kick = true; p.v[0] -= 1.2 * p.give; }
        const e = ease(span(k, t[2], t[3])), r = rise(k, t[0], t[1]) - fall(k, t[4], t[5]), up = Math.max(0, LIFT * r), from = home ? (free ? a : e1) : w, qf = home ? (free ? q0 : q1) : wq, x = home ? 1 - e : e, s = home ? p.home.s : 1;
        p.h.position.lerpVectors(from, home ? w : e1, e); p.h.position.y += up; p.h.quaternion.slerpQuaternions(qf, home ? wq : q1, e); p.h.scale.setScalar((home ? s0 : p.home.s) + (s - (home ? s0 : p.home.s)) * e);
        p.air = up; p.skins.forEach(U => { U.uBox.value = (1 - x) * (1 - span(up, 0, 5.5)); }); const b = p.h.position.y - PLATE.well; drape(p, b, span(x, .80, .97)); hole(p, k >= t[5] && home ? 0 : Math.min(1, Math.max(up / 6, x)));
        if (k >= t[5]) { done = true; p.air = 0; if (home) { land(p); back(p); } else { seatOn(p, p.h.position, p.h.quaternion); p.h.scale.setScalar(1); drape(p, 0, 1); land(p); } }
      } });
    };
    if (old) { if (instant) back(old), hole(old, 0); else trip(old, W.old, true); }
    if (next && !same && !instant) trip(next, W.neu, false);
    else if (next) { const p = next, set = () => { seatOn(p, p.h.position, p.h.quaternion); p.h.scale.setScalar(1); hole(p, 1); }; if (!same) slot = p.slot = 1 - slot; scene.attach(p.h); p.h.visible = true; p.pos = null; p.skins.forEach(U => { U.uBox.value = 0; }); set(); drape(p, 0, 1); if (!first) items.push({ a: 0, b: 1, fn: set }); }
    // the sprig laid over the food steps aside while a dish of its box is out
    for (const [i, m] of sprigs.entries()) if (m) { const o0 = m.opacity, o1 = next && next.d.tier === i + 1 && next.twig ? 0 : 1; if (o0 !== o1) { const set = o => { m.opacity = o; m.transparent = o < 1; m.visible = o > .01; }; if (first || calm) set(o1); else move(k => set(o0 + (o1 - o0) * k), ...(o1 ? (W.old ? [W.old[5], Math.min(1, W.old[5] + .09)] : [.5, .6]) : far ? [.56, .64] : W.neu ? [W.neu[0] - .03, W.neu[0] + .05] : [0, .1])); } }
    cur = next;
    items.push({ a: W.view[0], b: W.view[1], fn: k => { const e = ease(k); for (const n in to) C[n] = from[n] + (to[n] - from[n]) * e; put(); offset(); } });
    ctl.enabled = false; ctl.autoRotate = false;
    const done = () => { limits(v, to); ctl.enabled = true; ctl.update(); ctl.autoRotate = !calm && !!v.near; busy = false; if (queued) { const q = queued; queued = null; show(q); return; } if (v.mode === 'dish') { beside(spot()); talk(true); } if (spread) sharpen(v); if (slow()) size(); if (v.mode === 'tier' && !waved && !calm) wave(v.tier); wake(3); };
    const dur = instant ? 1 : W.ms, trip_ = !instant && !!(old || next && !same); state = v; busy = true; tw = { items, x: 0, dur, done, trip: trip_ }; wake();
  }
  // where the plate and the dish on it are on the screen
  const spot = () => { cam.updateMatrixWorld(); let l = 1e9, r = -1e9, b = -1e9; for (let i = 0; i < 24; i++) { const a = i * Math.PI / 12; X.set(plate.position.x + PLATE.edge * Math.cos(a), 1.2, plate.position.z + PLATE.edge * Math.sin(a)).project(cam); const x = (X.x + 1) / 2 * innerWidth, y = (1 - X.y) / 2 * innerHeight; l = Math.min(l, x); r = Math.max(r, x); b = Math.max(b, y); } X.set(plate.position.x, PLATE.well + (cur ? cur.size.y * .5 : 1), plate.position.z).project(cam); return { left: l, right: r, bottom: b, x: (X.x + 1) / 2 * innerWidth, y: (1 - X.y) / 2 * innerHeight }; };
  /* ----- sharp pictures only for what is being looked at: on computers the dishes of the open box, on phones the dish on the plate ----- */
  const crisp = {}; let wish = '', busyMaps = null;
  const skinsOf = id => { const a = []; const k = dishes[id], pl = id === 'sara'; for (const o of pl ? [plate] : k ? [k.h, ...k.more] : [units[+id.slice(4)]]) o.traverse(m => { if (m.material?.name === (k || pl ? 'food' : 'garnish') && m.material.map) a.push(m.material); }); return a; };
  const blunt = id => { const c = crisp[id]; if (!c) return; delete crisp[id]; for (const m of skinsOf(id)) for (const k of maps) m[k] = c.base[k]; for (const k of maps) c[k]?.dispose(); wake(2); };
  const wanted = v => !v || fitQ.sharp == null || v.mode === 'home' ? [] : fitQ.scope === 'dish' ? (v.mode === 'dish' ? [v.dish.id, 'sara'] : []) : [...(v.mode === 'dish' ? [v.dish.id] : []), ...DISHES.filter(d => d.tier === v.tier && d !== v.dish).map(d => d.id), 'tier' + v.tier, 'sara'];
  function sharpen(v) {
    const list = wanted(v), key = list.join(); if (key === wish) return; wish = key; for (const id of Object.keys(crisp)) if (!list.includes(id)) blunt(id);
    const mine = busyMaps = (async () => { for (const id of list) { if (crisp[id]) continue; if (!dishes[id] && !/^(tier|sara)/.test(id)) continue; const ms = skinsOf(id); if (!ms.length) continue; const base = {}, c = { base };
      for (const [k, n] of [['map', 'c'], ['normalMap', 'n'], ['roughnessMap', 'r']]) { base[k] = ms[0][k]; try { while (tw) await new Promise(r => setTimeout(r, 60)); const t = await line.then(() => picture(`models/maps/${id}-${n}${fitQ.sharp}.webp`, base[k])); if (wish !== key) { t.image.close?.(); for (const q of maps) c[q]?.dispose(); return; } upload(t); c[k] = t; } catch { for (const q of maps) c[q]?.dispose(); return; } }
      crisp[id] = c; for (const m of ms) for (const k of maps) m[k] = c[k]; wake(2); } })().finally(() => { if (busyMaps === mine) busyMaps = null; });
  }
  let waiting = null, queued = null, waved = false; const D = new THREE.Object3D();
  const back = p => { p.tier.add(p.h); place(p.h, p.home); p.to = 0; p.air = 0; p.sh.visible = false; p.pos = null; p.skins.forEach(U => { U.uBox.value = 1; U.uP.value.z = 0; }); };
  /* ----- weight: lifted, carried with a little lag, set down, gives way and settles ----- */
  const LIFT = 8.5, sprigs = [null, null, null], twigs = [null, null, null], span = (k, a, b) => Math.min(Math.max((k - a) / (b - a), 0), 1), rise = (k, a, b) => { const x = span(k, a, b); return x * x * (3 - 2 * x); }, fall = (k, a, b) => { const x = span(k, a, b); return x * x; };
  let slot = 0; const hole = (p, o) => { const U = p.slot ? shared.uHole2 : shared.uHole, c = Math.cos(p.tier.rotation.y), n = Math.sin(p.tier.rotation.y), x = p.home.x, z = p.home.z; U.value.set(p.tier.position.x + x * c + z * n, p.tier.position.z - x * n + z * c, p.size.x / 2, p.size.z / 2); shared.uOut.value.setComponent(p.slot, o); };
  // where a dish lies on the plate, and its shade on it
  const Y = new THREE.Vector3(0, 1, 0), seatOn = (p, at, q) => { q.setFromAxisAngle(Y, p.turn); const c = Math.cos(p.turn), n = Math.sin(p.turn); at.set(plate.position.x - (p.mid.x * c + p.mid.z * n), PLATE.well - p.mid.y + p.size.y / 2, plate.position.z - (-p.mid.x * n + p.mid.z * c)); };
  const shadeAt = (p, y, on = 1) => { if (y < .001 && on === 1) y = 0; p.sh.visible = on > 0 && y < 9; p.sh.position.y = p.sh.userData.y - y; p.sh.material.uniforms.k.value = on * Math.exp(-Math.max(y, 0) / 3.2); };
  const drape = (p, y, on) => { shadeAt(p, y, on); p.sh.material.uniforms.uP.value.z = 1; const z = on * (1 - span(y, 0, 1.6)); for (const U of p.skins) U.uP.value.z = z; };
  const under = (o, y) => { const s = o.children[0]?.userData.shade; if (!s) return; s.userData.y ??= s.position.y; s.visible = o.visible && y < 9; s.position.y = s.userData.y - y; s.material.uniforms.k.value = Math.exp(-Math.max(y, 0) / 3.2); };
  // a plate set down rocks on its foot for a moment
  const plate = new THREE.Group(), wob = { on: 0, t: 0 }; plate.visible = false; scene.add(plate);
  const rock = dt => { wob.t += dt; const a = .034 * Math.exp(-wob.t * 6.5), f = 13 * wob.t + 26 * wob.t * wob.t; if (a < .0008) { wob.on = 0; plate.rotation.x = plate.rotation.z = 0; plate.position.y = 0; return; } plate.rotation.x = a * Math.cos(f); plate.rotation.z = a * Math.sin(f); plate.position.y = 5.1 * Math.sin(a); };
  const land = p => { if (calm) return; const hit = 30; p.v[0] += hit * (.095 * p.give + .004); p.v[1] += 7 * p.give; p.v[2] -= 4 * p.give; p.lie = p.hop * hit; p.hy = 0; p.air = 0; p.stir = true; if (p.d.id === 'kuromame') p.v[4] += 2.2; };
  const X = new THREE.Vector3(), A = new THREE.Vector3();
  function settle(p, dt) {   // springs; true while something still moves
    const x = p.x, v = p.v, w = p.w; p.h.getWorldPosition(X); if (!p.pos) { p.pos = X.clone(); p.vel.set(0, 0, 0); }
    A.copy(X).sub(p.pos).divideScalar(dt); const nv = A.clone(); A.sub(p.vel).divideScalar(dt).clampScalar(-260, 260); p.vel.copy(nv); p.pos.copy(X); if (!tw) A.set(0, 0, 0);
    const g = p.give, T = [A.y * .00026 * g, -A.x * .0105 * g, -A.z * .0105 * g, Math.min(p.air * .4, .34 * g), -A.x * (p.d.id === 'kuromame' ? .0010 : 0)], n = Math.ceil(dt / .004), h = dt / n; let e = 0;
    for (let i = 0; i < 5; i++) { const c = i === 3 ? .8 : p.damp; for (let j = 0; j < n; j++) { v[i] += (w * w * (T[i] - x[i]) - 2 * c * w * v[i]) * h; x[i] += v[i] * h; } e = Math.max(e, Math.abs(x[i] - T[i]) + Math.abs(v[i]) / w); }
    x[0] = Math.min(Math.max(x[0], -.10), .13); for (const i of [1, 2]) x[i] = Math.min(Math.max(x[i], -1.1 * g), 1.1 * g);
    if (e < .0012 && !tw) x.fill(0), v.fill(0); for (const U of p.skins) { U.uS.value.set(x[0], x[1], x[2], Math.max(0, Math.min(x[3], p.air * .5))); U.uW.value = x[4]; }
    return e >= .0012;
  }
  function hopping(p, dt) { if (!p.lie && !p.hy) return false; for (let n = Math.ceil(dt * 240), h = dt / n; n--;) { p.lie -= 420 * h; p.hy = (p.hy || 0) + p.lie * h; if (p.hy <= 0) { p.hy = 0; p.lie = -p.lie > 13.5 && p.hop > .1 ? -p.lie * p.hop : 0; if (!p.lie) break; } } p.g.position.y = p.hy; if (p === cur) shadeAt(p, p.hy); return true; }
  // a soft warm light on the dish under the pointer or the finger; once in a row to show that they can be taken out
  const lift = id => { for (const k in dishes) dishes[k].to = k === id ? 1 : 0; wake(2); };
  const wave = n => { waved = true; DISHES.filter(d => d.tier === n).forEach((d, i) => { setTimeout(() => { if (state?.mode === 'tier' && !busy && dishes[d.id]) { dishes[d.id].to = .8; wake(2); } }, 200 + i * 150); setTimeout(() => { if (dishes[d.id] && hot !== d.id) { dishes[d.id].to = 0; wake(2); } }, 620 + i * 150); }); };
  const limits = (v, g) => {
    ctl.minAzimuthAngle = -Infinity; ctl.maxAzimuthAngle = Infinity; ctl.minPolarAngle = .02; ctl.maxPolarAngle = 1.5;
    if (v.mode !== 'dish') { ctl.minAzimuthAngle = g.az - .7; ctl.maxAzimuthAngle = g.az + .7; ctl.minPolarAngle = .1; ctl.maxPolarAngle = v.mode === 'tier' ? 1.0 : 1.15; }
    if (v.mode === 'dish') ctl.maxPolarAngle = 1.36;
    ctl.minDistance = g.d * (v.mode === 'home' ? .55 : v.mode === 'dish' && !v.near ? .22 : .36); ctl.maxDistance = v.near ? pair().view.d * 1.15 : g.d * 1.2;
  };

  /* ----- picking ----- */
  const ray = new THREE.Raycaster(), m2 = new THREE.Vector2(); let down = null, hot = null, ht = 0;
  const cast = (e, objs) => { m2.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); ray.setFromCamera(m2, cam); return ray.intersectObjects(objs, true).find(h => h.object.visible)?.object; };
  const hit = e => { if (busy || !state) return null; if (state.mode === 'home') { let o = cast(e, spread ? tiers : units); while (o && !units.includes(o)) o = o.parent; return o ? 'tier-' + Math.max(1, units.indexOf(o)) : null; } let o; if (state.mode === 'dish') { o = cast(e, [...tiers[state.tier - 1].children, plate, ...(cur ? [cur.h] : [])]); for (let q = o; q; q = q.parent) if (q === plate || q === cur?.h) return 'near'; } else o = cast(e, tiers[state.tier - 1].children); if (o?.material.name === 'garnish') return /nanten/.test(o.name) ? 'deco-nanten' : 'deco-leaf'; while (o && !o.userData.id) o = o.parent; return o?.userData.id ?? null; };
  canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; if (e.pointerType !== 'mouse') { const id = hit(e); if (id && id !== 'near' && !/^deco/.test(id)) point(id); } });
  canvas.addEventListener('pointerup', e => { if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 8) return; const id = hit(e); if (/^deco/.test(id)) { hover(id, e); clearTimeout(tagT); if (e.pointerType !== 'mouse') tagT = setTimeout(() => hover(null), 1800); return; } if (id === 'near') { near(); return; } if (id && spread) { point(null); go(id); } else if (e.pointerType !== 'mouse') point(null); });
  canvas.addEventListener('pointercancel', () => point(null)); let tagT = 0;
  const point = (id, e) => { if (id !== hot) { hot = id; canvas.classList.toggle('pick', !!id && !/^deco/.test(id)); if (state?.mode !== 'home') lift(id); } hover(id, e); };
  const near = (on = !state?.near) => { if (state?.mode !== 'dish' || busy || !!state.near === on) return; turned(); show({ ...state, near: on }); };
  canvas.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse' || e.buttons || performance.now() - ht < 40) return; ht = performance.now(); point(hit(e), e); });
  canvas.addEventListener('pointerleave', () => point(null));
  ctl.addEventListener('start', () => { ctl.autoRotate = false; turned(); if (state?.mode !== 'home' && hot) point(null); wake(60); }); ctl.addEventListener('change', () => wake(2));

  /* ----- loop: only draws when something moves ----- */
  function size() { const w = innerWidth, h = innerHeight; R.setPixelRatio(Math.max(.9, Math.min(devicePixelRatio || 1, fitQ.ratio, Math.sqrt(fitQ.pixels / (w * h))) * ease_)); R.setSize(w, h, false); cam.aspect = w / h; if (state && !busy) { if (state.mode === 'home' || state.mode === 'dish' && pairNow?.name !== pair().name) { offset(); show(state, true); return; } const g = goal(state); read(); C.ox = g.ox; C.oy = g.oy; C.d = g.d; C.y = g.y; put(); limits(state, g); ctl.update(); } offset(); if (state?.mode === 'dish' && !busy) beside(spot()); wake(4); }
  // a phone that can't keep up gets a slightly coarser picture, changed only while nothing moves
  let ease_ = 1, gaps = []; const slow = () => { const g = gaps.sort((a, b) => a - b)[gaps.length >> 1]; gaps = []; if (LEVEL && g > .034 && ease_ > .6) { ease_ *= .84; return true; } return false; };
  let raf = 0; const wake = (n = 2) => { frames = Math.max(frames, n); if (!raf) raf = requestAnimationFrame(tick); };
  function tick(now) {
    raf = -1; const gap = Math.max(0, now - last) / 1000, dt = Math.min(gap, .05); last = now; if (tw && tw.x && gap < .5) gaps.push(gap); if (tw) tw.dt = tw.x ? Math.min(gap, .1) : Math.min(dt, .02);
    if (tw) { const q = tw; q.v = (q.v || 1) + ((queued ? 2.2 : 1) - (q.v || 1)) * Math.min(1, dt * 8); q.x = Math.min(1, q.x + q.dt * 1000 * q.v / q.dur); const x = q.x; for (const i of q.items) { const k = Math.min(Math.max((x - i.a) / (i.b - i.a), 0), 1); if (i.last !== k) { i.last = k; i.fn(k); } } if (x === 1) { tw = null; q.done(); } frames = 2; }
    else if (ctl.enabled) { ctl.update(dt); if (ctl.autoRotate && !document.hidden) frames = 2; }
    for (const k in dishes) { const q = dishes[k]; if (q.glow !== q.to) { q.glow += (q.to - q.glow) * Math.min(1, dt * 11); if (Math.abs(q.glow - q.to) < .01) q.glow = q.to; for (const U of q.skins) U.uGlow.value = q.glow; frames = Math.max(frames, 2); } if (!calm && dt > 0) { if (tw && q.h.parent === scene || q.stir) { q.stir = settle(q, dt); frames = Math.max(frames, 2); } hopping(q, dt); } if (!calm && (q.stir || q.lie || q.hy)) frames = Math.max(frames, 2); }
    if (wob.on) { rock(dt); under(plate, 0); frames = Math.max(frames, 2); }
    R.render(scene, cam); raf = 0; if (--frames > 0 || tw) raf = requestAnimationFrame(tick);
  }
  let rs = 0; addEventListener('resize', () => { clearTimeout(rs); rs = setTimeout(size, 60); }); document.addEventListener('visibilitychange', () => wake(4));

  /* ----- order of loading: the closed box first, then the dishes, then the box opens ----- */
  const tm = performance.now(), mark = n => { if (location.search.includes('time')) console.log(n, Math.round(performance.now() - tm)); };
  size(); await Promise.all([loadLid(), table().then(t => scene.add(t))]);
  const parts = []; if (LEVEL) for (const n of ['lid', 'tier1', 'tier2', 'tier3', 'sara']) parts.push(await load(n)); else parts.push(...await Promise.all(['lid', 'tier1', 'tier2', 'tier3', 'sara'].map(n => load(n)))); parts.forEach((g, i) => { if (i === 4) { plate.add(g); return; } units[i].add(g); if (i) g.traverse(o => { if (o.isMesh && o.material.name === 'garnish' && /nanten/.test(o.name)) { sprigs[i - 1] = o.material; o.updateWorldMatrix(true, false); twigs[i - 1] = new THREE.Box3().setFromObject(o).translate(units[i].position.clone().negate()); } }); }); mark('boxes');
  await R.compileAsync(scene, cam).catch(() => {}); mark('compiled');
  const api = { show, lift, hit, near, pair, spot, plate, get busyNow() { return busy || !!tw; }, get moving() { return !!tw || frames > 0; }, get ready() { return spread; }, get loading() { return !!busyMaps; }, crisp, level: LEVEL, dishes, C, R, scene, cam, ctl, units };
  const order = [...DISHES].sort((a, b) => (a.id !== view.dish?.id) - (b.id !== view.dish?.id) || (a.tier !== view.tier) - (b.tier !== view.tier) || a.tier - b.tier); let n = 0;
  progress(.1);
  const lane = async () => { while (order.length && !lost) { const d = order.shift(); await addDish(d); n++; mark(d.id); progress(n === DISHES.length ? 1 : .1 + .9 * n / DISHES.length); if (waiting?.dish.id === d.id) show(waiting); } };
  Promise.all(Array.from({ length: fitQ.lanes }, lane)).then(() => { const o = () => { if (busy) return setTimeout(o, 60); spread = true; body.classList.add('open'); if (state?.mode === 'home') show(state, false); else sharpen(state); }; o(); }).catch(e => { console.error(e); document.getElementById('fail').hidden = false; });
  body.classList.add('ready'); window.osechi = api; return api;
}
