// The 3D stage: three boxes, dishes, camera moves, picking.
import * as THREE from 'three';
import { GLTFLoader, OrbitControls, MeshoptDecoder } from 'three';
import { makeStudio, food, shared, softness, bakedLight, loadLid, table } from './looks.js';
import { LAYOUT } from './layout.js';
import { DISHES, freeRect, progress, go, turned, hover, body } from './main.js';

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

export async function start({ view }) {
  const canvas = document.getElementById('stage'), small = Math.min(innerWidth, innerHeight) < 700;
  const R = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  R.toneMapping = THREE.CustomToneMapping; R.toneMappingExposure = 1.40;
  const scene = new THREE.Scene(); scene.environment = makeStudio(R);
  const cam = new THREE.PerspectiveCamera(26, 1, 2, 600), ctl = new OrbitControls(cam, canvas);
  ctl.enableDamping = true; ctl.dampingFactor = .07; ctl.enablePan = false; ctl.rotateSpeed = .85; ctl.autoRotateSpeed = 1.0;

  /* ----- models ----- */
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder);
  // pictures inside the models go through an <img>, since some hosts don't let a page fetch blob: addresses
  L.register(parser => { parser.textureLoader = { isImageBitmapLoader: true, load(url, done, _, fail) { const i = new Image(); i.onload = () => createImageBitmap(i, { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }).then(done, () => done(i)); i.onerror = fail; i.src = url; } }; return { name: 'img_textures' }; });
  const tiers = [0, 1, 2].map(() => new THREE.Group()), lid = new THREE.Group(), units = [lid, ...tiers]; scene.add(...units);
  const load = async (n, tries = 2) => { try { const g = (await L.loadAsync(`models/${n}.glb`)).scene; g.traverse(o => { if (o.isMesh) { o.material = food(o.material, n); if (o.material.uniforms?.k) { g.userData.shade = o; o.renderOrder = -1; o.raycast = () => {}; } } }); return g; } catch (e) { if (tries) { await new Promise(r => setTimeout(r, 700)); return load(n, tries - 1); } throw e; } };
  const dishes = {}, place = (o, p) => { o.position.set(p.x, p.y, p.z); o.rotation.set(0, p.r * RAD, 0); o.scale.setScalar(p.s); };
  const copySkin = (m, from) => { m.onBeforeCompile = sh => { from.onBeforeCompile(sh); Object.assign(sh.uniforms, m.userData.soft); }; m.customProgramCacheKey = from.customProgramCacheKey; };
  const addDish = async d => {
    const g = await load(d.id), p = LAYOUT[d.id], h = new THREE.Group(), sh = g.userData.shade; sh.visible = false; sh.userData.y = sh.position.y; h.add(g); place(h, p); h.userData.id = d.id; tiers[d.tier - 1].add(h);
    const b = new THREE.Box3(); g.children.forEach(c => { if (c !== sh) b.expandByObject(c); }); const s = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3());
    const [give, hz, damp, hop] = BODY[d.id] || [.3, 5, .35, .1], skins = [];
    g.traverse(o => { const U = o.material?.userData.soft; if (U) { o.updateMatrix(); let m = o.matrix.clone(), q = o.parent; while (q && q !== g) { q.updateMatrix(); m.premultiply(q.matrix); q = q.parent; } const e = m.elements; U.uG.value.set(e[12], e[13], e[14], e[0]); U.uD.value.set(c.x, c.z, Math.max(s.x, s.z) / 2, s.y); skins.push(U); } });
    const k = dishes[d.id] = { d, h, g, sh, home: p, size: s, mid: c, tier: tiers[d.tier - 1], more: [], glow: 0, to: 0, give, w: hz * 6.2832, damp, hop, skins, x: [0, 0, 0, 0, 0], v: [0, 0, 0, 0, 0], pos: null, vel: new THREE.Vector3(), air: 0, lie: 0 };
    for (const q of p.also || []) { const e = new THREE.Group(), x = g.clone(); x.traverse(o => { if (o.material?.uniforms?.k) o.visible = false; else if (o.material?.userData.soft) { const U = o.material.userData.soft, m = o.material.clone(); m.userData.soft = { ...softness(), uGlow: U.uGlow, uG: U.uG, uD: U.uD }; m.defines = { ...o.material.defines }; copySkin(m, o.material); o.material = m; } }); e.add(x); place(e, q); e.userData.id = d.id; e.userData.y = q.y; tiers[d.tier - 1].add(e); k.more.push(e); }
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
    const k = dishes[v.dish.id], p = POSE[v.dish.id], el = p[1] * RAD, a = p[0] * RAD, w = Math.abs(k.size.x * Math.cos(a)) + Math.abs(k.size.z * Math.sin(a)), dp = Math.abs(k.size.x * Math.sin(a)) + Math.abs(k.size.z * Math.cos(a)), h = k.size.y * Math.cos(el) + dp * Math.sin(el);
    return { ...g, az: a, el, d: fit(w * 1.04, h * 1.04, f, tall ? .86 : .72), x: 0, y: k.size.y * .46, z: 0 };
  }
  const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

  /* ----- choreography ----- */
  const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion();
  function seat(v) {   // target of the lid and each box
    if (v.mode === 'home') { const s = SET[spread ? (tallScreen() ? 'tall' : 'wide') : 'closed']; return [s.lid, ...s.tier].map((p, i) => ({ p, on: i > 0 || !spread || !tallScreen() })); }
    return [0, 1, 2, 3].map(i => i === v.tier && v.mode === 'tier' ? { p: [0, 0, 0, 0], on: true } : { p: [i === v.tier ? -70 : i === 0 ? 70 : (i - v.tier) * 62, 0, i === 0 ? -50 : 0, 0], on: false });
  }
  function show(v, first = !state) {
    if (v.mode === 'dish' && !dishes[v.dish.id]) { waiting = v; return; }
    waiting = null; if (!first) read(); lift(null);
    const from = { ...C }, to = goal(v); to.az = from.az + wrap(to.az - from.az);
    const items = [], next = v.mode === 'dish' ? dishes[v.dish.id] : null, move = (fn, a = 0, b = 1) => items.push({ fn, a, b });
    const taking = next && !cur && state?.mode === 'tier', putting = cur && !next && v.mode === 'tier';
    const opening = v.mode === 'home' && state?.mode === 'home' && units[1].position.y > 1;
    seat(v).forEach(({ p, on }, i) => {
      const o = units[i], a = [o.position.x, o.position.y, o.position.z, o.rotation.y], b = [p[0], p[1], p[2], p[3] * RAD], s_ = o.children[0]?.userData.shade; if (s_) { s_.userData.y ??= s_.position.y; s_.visible = false; }
      const under = y => { if (s_) { s_.visible = o.visible && y < 9; s_.position.y = s_.userData.y - y; s_.material.uniforms.k.value = Math.exp(-Math.max(y, 0) / 3.2); } };
      const land = () => { o.visible = on; under(0); if (s_) s_.visible = b[1] < .1 && on; };
      if (first) { o.position.set(...b.slice(0, 3)); o.rotation.y = b[3]; land(); return; }
      if (Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < .01) { o.visible = on; land(); return; }
      if (!on && !o.visible) { o.position.set(...b.slice(0, 3)); o.rotation.y = b[3]; return; }
      if (!o.visible) { o.visible = true; if (state.mode === 'dish' && v.mode === 'tier') { a[0] = -70; a[2] = 0; } }
      const s = opening ? [0, .12, .24, .34][i] : taking ? .30 : 0, f = opening ? s + .62 : putting ? .66 : 1;
      move(k => { const e = ease(k); o.position.set(a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * (opening ? ease(Math.max(0, (k - .35) / .65)) : e) + (opening ? Math.sin(Math.PI * k) * (i ? 3 : 9) : 0), a[2] + (b[2] - a[2]) * e); o.rotation.y = a[3] + (b[3] - a[3]) * e; under(o.position.y); if (k === 1) land(); }, s, f);
    });
    // the dish that was out goes home
    if (cur && cur !== next) {
      const p = cur, a = p.h.position.clone(), q0 = p.h.quaternion.clone(), w = V(), wq = Q();
      if (next) move(k => { p.h.position.set(a.x - 64 * k * k * (1.6 - .6 * k), a.y + 5 * rise(k, .5), a.z); shadeAt(p, p.h.position.y - a.y); if (k === 1) back(p); }, 0, .56);
      else { p.v[0] -= 1.2 * p.give; move(k => {
        p.tier.updateWorldMatrix(true, false); place(D, p.home); w.copy(D.position).applyMatrix4(p.tier.matrixWorld); p.tier.getWorldQuaternion(wq).multiply(D.quaternion);
        const e = ease(span(k, .16, .72)), up = LIFT * (rise(k, .30) - fall(k, .74)); p.h.position.lerpVectors(a, w, e); p.h.position.y += up; p.h.quaternion.slerpQuaternions(q0, wq, e); p.air = up; hole(p, k === 1 ? 0 : Math.min(1, Math.max(up / 6, 1 - span(k, 0, .7)))); shadeAt(p, up, 1 - span(k, .1, .3));
        if (k === 1) { land(p); back(p); } }, 0, 1); }
    }
    if (next && next !== cur) {
      const p = next, swap = !!cur; if (first) { units.forEach(u => u.updateWorldMatrix(true, false)); } scene.attach(p.h); p.h.visible = true; p.pos = null; const e1 = new THREE.Vector3(-p.mid.x, -p.mid.y + p.size.y / 2, -p.mid.z), q1 = Q();
      if (first || calm) { p.h.scale.setScalar(1); p.h.quaternion.copy(q1); p.h.position.copy(e1); shadeAt(p, 0); }
      else if (swap) { p.h.scale.setScalar(1); p.h.quaternion.copy(q1); p.h.position.set(e1.x + 64, e1.y + 6, e1.z); move(k => { const up = 6 * (1 - fall(k, .66)); p.h.position.set(e1.x + 64 * (1 - out(span(k, 0, .8))), e1.y + up, e1.z); p.air = up; shadeAt(p, up); if (k === 1) land(p); }, .26, 1); }
      else { const a = p.h.position.clone(), q0 = p.h.quaternion.clone(), s0 = p.h.scale.x; p.v[0] -= 1.2 * p.give;
        move(k => { const e = ease(span(k, .24, .80)), up = LIFT * (rise(k, .36) - fall(k, .76)); p.h.position.lerpVectors(a, e1, e); p.h.position.y += up; p.h.quaternion.slerpQuaternions(q0, q1, e); p.h.scale.setScalar(s0 + (1 - s0) * e); p.air = up; hole(p, Math.min(1, Math.max(up / 6, span(k, .3, .5)))); shadeAt(p, up + a.y * (1 - e), span(k, .62, .84)); if (k === 1) land(p); }); }
    }
    // the sprig laid over the food steps aside while a dish of its box is out
    for (const [i, m] of sprigs.entries()) if (m) { const o0 = m.opacity, o1 = next && next.d.tier === i + 1 ? 0 : 1; if (o0 !== o1) { const set = o => { m.opacity = o; m.transparent = o < 1; m.visible = o > .01; }; if (first || calm) set(o1); else move(k => set(o0 + (o1 - o0) * k), o1 ? .86 : 0, o1 ? 1 : .12); } }
    cur = next; const u0 = shared.uBox.value, u1 = next ? 0 : 1; items.push({ a: .1, b: .9, fn: k => { shared.uBox.value = u0 + (u1 - u0) * k; } });
    items.push({ a: 0, b: 1, fn: k => { const e = ease(k); for (const n in to) C[n] = from[n] + (to[n] - from[n]) * e; put(); offset(); } });
    ctl.enabled = false; ctl.autoRotate = false;
    const done = () => { limits(v, to); ctl.enabled = true; ctl.update(); ctl.autoRotate = !calm && v.mode === 'dish'; busy = false; if (v.mode === 'tier' && !waved && !calm) wave(v.tier); wake(3); };
    const dur = calm || first ? 1 : opening ? 2200 : v.mode === 'dish' && state.mode === 'dish' ? 1250 : taking || putting ? 1750 : 1250; state = v; busy = true; tw = { items, t0: 0, dur, done }; wake();
  }
  let waiting = null, waved = false; const D = new THREE.Object3D();
  const back = p => { p.tier.add(p.h); place(p.h, p.home); p.to = 0; p.air = 0; p.sh.visible = false; p.pos = null; };
  /* ----- weight: lifted, carried with a little lag, set down, gives way and settles ----- */
  const LIFT = 8.5, sprigs = [null, null, null], span = (k, a, b) => Math.min(Math.max((k - a) / (b - a), 0), 1), rise = (k, b) => { const x = span(k, .04, b); return x * x * (3 - 2 * x); }, fall = (k, a) => { const x = span(k, a, 1); return x * x; };
  const hole = (p, o) => { shared.uHole.value.set(p.tier.position.x + p.home.x, p.tier.position.z + p.home.z, p.size.x / 2, p.size.z / 2); shared.uOut.value = o; };
  const shadeAt = (p, y, on = 1) => { if (y < .001 && on === 1) y = 0; p.sh.visible = on > 0 && y < 9; p.sh.position.y = p.sh.userData.y - y; p.sh.material.uniforms.k.value = on * Math.exp(-Math.max(y, 0) / 3.2); };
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
    ctl.minDistance = g.d * (v.mode === 'home' ? .55 : .36); ctl.maxDistance = g.d * 1.2;
  };

  /* ----- picking ----- */
  const ray = new THREE.Raycaster(), m2 = new THREE.Vector2(); let down = null, hot = null, ht = 0;
  const cast = (e, objs) => { m2.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); ray.setFromCamera(m2, cam); return ray.intersectObjects(objs, true).find(h => h.object.visible)?.object; };
  const hit = e => { if (busy || !state) return null; if (state.mode === 'home') { let o = cast(e, spread ? tiers : units); while (o && !units.includes(o)) o = o.parent; return o ? 'tier-' + Math.max(1, units.indexOf(o)) : null; } if (state.mode !== 'tier') return null; let o = cast(e, tiers[state.tier - 1].children); if (o?.material.name === 'garnish') return /nanten/.test(o.name) ? 'deco-nanten' : 'deco-leaf'; while (o && !o.userData.id) o = o.parent; return o?.userData.id ?? null; };
  canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; if (e.pointerType !== 'mouse') { const id = hit(e); if (id && !/^deco/.test(id)) point(id); } });
  canvas.addEventListener('pointerup', e => { if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 8) return; const id = hit(e); if (/^deco/.test(id)) { hover(id, e); clearTimeout(tagT); if (e.pointerType !== 'mouse') tagT = setTimeout(() => hover(null), 1800); return; } if (id && spread) { point(null); go(id); } else if (e.pointerType !== 'mouse') point(null); });
  canvas.addEventListener('pointercancel', () => point(null)); let tagT = 0;
  const point = (id, e) => { if (id !== hot) { hot = id; canvas.classList.toggle('pick', !!id && !/^deco/.test(id)); if (state?.mode === 'tier') lift(id); } hover(id, e); };
  canvas.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse' || e.buttons || performance.now() - ht < 40) return; ht = performance.now(); point(hit(e), e); });
  canvas.addEventListener('pointerleave', () => point(null));
  ctl.addEventListener('start', () => { ctl.autoRotate = false; turned(); if (state?.mode === 'tier' && hot) point(null); wake(60); }); ctl.addEventListener('change', () => wake(2));

  /* ----- loop: only draws when something moves ----- */
  function size() { const w = innerWidth, h = innerHeight; R.setPixelRatio(Math.min(devicePixelRatio || 1, small ? 2 : 1.75)); R.setSize(w, h, false); cam.aspect = w / h; if (state && !busy) { if (state.mode === 'home') { offset(); show(state, true); return; } const g = goal(state); read(); C.ox = g.ox; C.oy = g.oy; C.d = g.d; C.y = g.y; put(); limits(state, g); ctl.update(); } offset(); wake(4); }
  let raf = 0; const wake = (n = 2) => { frames = Math.max(frames, n); if (!raf) raf = requestAnimationFrame(tick); };
  function tick(now) {
    raf = -1; const dt = Math.min((now - last) / 1000, .05); last = now;
    if (tw) { const q = tw; if (!q.t0) q.t0 = now; const x = Math.min((now - q.t0) / q.dur, 1); for (const i of q.items) { const k = Math.min(Math.max((x - i.a) / (i.b - i.a), 0), 1); if (i.last !== k) { i.last = k; i.fn(k); } } if (x === 1) { tw = null; q.done(); } frames = 2; }
    else if (ctl.enabled) { ctl.update(dt); if (ctl.autoRotate && !document.hidden) frames = 2; }
    for (const k in dishes) { const q = dishes[k]; if (q.glow !== q.to) { q.glow += (q.to - q.glow) * Math.min(1, dt * 11); if (Math.abs(q.glow - q.to) < .01) q.glow = q.to; for (const U of q.skins) U.uGlow.value = q.glow; frames = Math.max(frames, 2); } if (!calm && dt > 0) { if (tw && q.h.parent === scene || q.stir) { q.stir = settle(q, dt); frames = Math.max(frames, 2); } hopping(q, dt); } if (!calm && (q.stir || q.lie || q.hy)) frames = Math.max(frames, 2); }
    R.render(scene, cam); raf = 0; if (--frames > 0 || tw) raf = requestAnimationFrame(tick);
  }
  let rs = 0; addEventListener('resize', () => { clearTimeout(rs); rs = setTimeout(size, 60); }); document.addEventListener('visibilitychange', () => wake(4));

  /* ----- order of loading: the closed box first, then the dishes, then the box opens ----- */
  const tm = performance.now(), mark = n => { if (location.search.includes('time')) console.log(n, Math.round(performance.now() - tm)); };
  size(); await Promise.all([loadLid(), table().then(t => scene.add(t))]);
  const parts = await Promise.all([load('lid'), load('tier1'), load('tier2'), load('tier3')]); parts.forEach((g, i) => { units[i].add(g); if (i) g.traverse(o => { if (o.isMesh && o.material.name === 'garnish' && /nanten/.test(o.name)) { sprigs[i - 1] = o.material; } }); }); mark('boxes');
  await R.compileAsync(scene, cam).catch(() => {}); mark('compiled');
  const api = { show, lift, hit, get busyNow() { return busy || !!tw; }, get moving() { return !!tw || frames > 0; }, get ready() { return spread; }, dishes, C, R, scene, cam, ctl, units };
  const order = [...DISHES].sort((a, b) => (a.id !== view.dish?.id) - (b.id !== view.dish?.id) || (a.tier !== view.tier) - (b.tier !== view.tier) || a.tier - b.tier); let n = 0;
  progress(.1);
  const lane = async () => { while (order.length) { const d = order.shift(); await addDish(d); n++; mark(d.id); progress(n === DISHES.length ? 1 : .1 + .9 * n / DISHES.length); if (waiting?.dish.id === d.id) show(waiting); } };
  Promise.all([lane(), lane(), lane()]).then(() => { const o = () => { if (busy) return setTimeout(o, 60); spread = true; body.classList.add('open'); if (state?.mode === 'home') show(state, false); }; o(); }).catch(e => { console.error(e); document.getElementById('fail').hidden = false; });
  body.classList.add('ready'); window.osechi = api; return api;
}
