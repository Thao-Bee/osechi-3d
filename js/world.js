// The 3D stage: three boxes, dishes, camera moves, picking.
import * as THREE from 'three';
import { GLTFLoader, OrbitControls, MeshoptDecoder } from 'three';
import { makeStudio, food, shared, loadLid, table } from './looks.js';
import { LAYOUT } from './layout.js';
import { DISHES, freeRect, progress, go, turned, hover, body } from './main.js';

const H = 5.2, calm = matchMedia('(prefers-reduced-motion:reduce)').matches, RAD = Math.PI / 180;
const ease = x => x < .5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2, out = x => 1 - (1 - x) ** 3;
// best side of each dish: turn, height of the camera
const POSE = { tazukuri: [18, 46], datemaki: [30, 40], konbumaki: [14, 34], kazunoko: [12, 46], kuromame: [18, 46], kinton: [18, 44], kamaboko: [-16, 38], ebi: [100, 50], buri: [14, 42], namasu: [16, 42], renkon: [34, 34], satoimo: [14, 40], kuwai: [14, 26], ninjin: [12, 54], shiitake: [12, 48] };
// where the three boxes and the lid stand: [x, y, z, turn]
const SET = {
  closed: { lid: [0, 3 * H, 0, 0], tier: [[0, 2 * H, 0, 0], [0, H, 0, 0], [0, 0, 0, 0]] },
  wide: { lid: [20.5, 0, -15.5, -14], tier: [[-1.5, 0, -14, 9], [-12.6, 0, 9.4, 9], [11.4, 0, 7.4, 9]] },
  tall: { lid: [60, 0, -40, 0], tier: [[-5.4, 0, -21.5, 9], [5.0, 0, 1.2, 9], [-4.2, 0, 24, 9]] }
};

export async function start({ view }) {
  const canvas = document.getElementById('stage'), small = Math.min(innerWidth, innerHeight) < 700;
  const R = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  R.toneMapping = THREE.CustomToneMapping; R.toneMappingExposure = 1.22;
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
  const addDish = async d => {
    const g = await load(d.id), p = LAYOUT[d.id], h = new THREE.Group(), sh = g.userData.shade; sh.visible = false; h.add(g); place(h, p); h.userData.id = d.id; tiers[d.tier - 1].add(h);
    const b = new THREE.Box3(); g.children.forEach(c => { if (c !== sh) b.expandByObject(c); }); const s = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3());
    const k = dishes[d.id] = { d, h, g, sh, home: p, size: s, mid: c, tier: tiers[d.tier - 1], more: [], up: 0, to: 0 };
    for (const q of p.also || []) { const e = new THREE.Group(), x = g.clone(); x.traverse(o => { if (o.material?.uniforms?.k) o.visible = false; }); e.add(x); place(e, q); e.userData.id = d.id; e.userData.y = q.y; tiers[d.tier - 1].add(e); k.more.push(e); }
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
    const opening = v.mode === 'home' && state?.mode === 'home' && units[1].position.y > 1;
    seat(v).forEach(({ p, on }, i) => {
      const o = units[i], a = [o.position.x, o.position.y, o.position.z, o.rotation.y], b = [p[0], p[1], p[2], p[3] * RAD]; if (o.children[0]?.userData.shade) o.children[0].userData.shade.visible = false;
      const land = () => { o.visible = on; const s = o.children[0]?.userData.shade; if (s) { s.visible = b[1] < .1 && on; } };
      if (first) { o.position.set(...b.slice(0, 3)); o.rotation.y = b[3]; land(); return; }
      if (Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < .01) { o.visible = on; land(); return; }
      if (!on && !o.visible) { o.position.set(...b.slice(0, 3)); o.rotation.y = b[3]; return; }
      if (!o.visible) { o.visible = true; if (state.mode === 'dish' && v.mode === 'tier') { a[0] = -70; a[2] = 0; } }
      const s = opening ? [0, .12, .24, .34][i] : 0;
      move(k => { const e = ease(k); o.position.set(a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * (opening ? ease(Math.max(0, (k - .35) / .65)) : e) + (opening ? Math.sin(Math.PI * k) * (i ? 3 : 9) : 0), a[2] + (b[2] - a[2]) * e); o.rotation.y = a[3] + (b[3] - a[3]) * e; if (k === 1) land(); }, s, opening ? s + .62 : 1);
    });
    // the dish that was out goes home
    if (cur && cur !== next) { const p = cur, a = p.h.position.clone(); p.sh.visible = false; if (next) move(k => { p.h.position.set(a.x - 60 * ease(k), a.y, a.z); if (k === 1) back(p); }, 0, .62); else { const q0 = p.h.quaternion.clone(), s0 = p.h.scale.x; move(k => { const w = V(), wq = Q(); p.tier.updateWorldMatrix(true, false); place(D, p.home); w.copy(D.position).applyMatrix4(p.tier.matrixWorld); p.tier.getWorldQuaternion(wq).multiply(D.quaternion); const e = ease(k); p.h.position.lerpVectors(a, w, e); p.h.position.y += Math.sin(Math.PI * k) * 9; p.h.quaternion.slerpQuaternions(q0, wq, e); p.h.scale.setScalar(s0 + (p.home.s - s0) * e); if (k === 1) back(p); }); } }
    if (next && next !== cur) {
      const p = next, swap = !!cur; if (first) { units.forEach(u => u.updateWorldMatrix(true, false)); } scene.attach(p.h); p.h.visible = true; const e1 = new THREE.Vector3(-p.mid.x, -p.mid.y + p.size.y / 2, -p.mid.z), q1 = Q(), sh = () => { p.sh.visible = true; };
      if (swap || first) { p.h.scale.setScalar(1); p.h.quaternion.copy(q1); p.h.position.set(e1.x + (first ? 0 : 60), e1.y, e1.z); if (first) sh(); else move(k => { p.h.position.x = e1.x + 60 * (1 - out(k)); if (k === 1) sh(); }, .22, 1); }
      else { const a = p.h.position.clone(), q0 = p.h.quaternion.clone(), s0 = p.h.scale.x; move(k => { const e = ease(k); p.h.position.lerpVectors(a, e1, e); p.h.position.y += Math.sin(Math.PI * k) * 8; p.h.quaternion.slerpQuaternions(q0, q1, e); p.h.scale.setScalar(s0 + (1 - s0) * e); if (k === 1) sh(); }); }
    }
    cur = next; const u0 = shared.uBox.value, u1 = next ? 0 : 1; items.push({ a: .1, b: .9, fn: k => { shared.uBox.value = u0 + (u1 - u0) * k; } });
    items.push({ a: 0, b: 1, fn: k => { const e = ease(k); for (const n in to) C[n] = from[n] + (to[n] - from[n]) * e; put(); offset(); } });
    ctl.enabled = false; ctl.autoRotate = false;
    const done = () => { limits(v, to); ctl.enabled = true; ctl.update(); ctl.autoRotate = !calm && v.mode === 'dish'; busy = false; if (v.mode === 'tier' && !waved && !calm) wave(v.tier); wake(3); };
    const dur = calm || first ? 1 : opening ? 2200 : v.mode === 'dish' && state.mode === 'dish' ? 850 : 1250; state = v; busy = true; tw = { items, t0: 0, dur, done }; wake();
  }
  let waiting = null, waved = false; const D = new THREE.Object3D();
  const back = p => { p.tier.add(p.h); place(p.h, p.home); p.up = p.to = 0; };
  // dishes rise a little under the pointer, and once in a row to show that they can be taken out
  const lift = id => { for (const k in dishes) dishes[k].to = k === id ? 1 : 0; wake(2); };
  const wave = n => { waved = true; DISHES.filter(d => d.tier === n).forEach((d, i) => { setTimeout(() => { if (state?.mode === 'tier' && !busy && dishes[d.id]) { dishes[d.id].to = .8; wake(2); } }, 150 + i * 130); setTimeout(() => { if (dishes[d.id] && hot !== d.id) { dishes[d.id].to = 0; wake(2); } }, 420 + i * 130); }); };
  const limits = (v, g) => {
    ctl.minAzimuthAngle = -Infinity; ctl.maxAzimuthAngle = Infinity; ctl.minPolarAngle = .02; ctl.maxPolarAngle = 1.5;
    if (v.mode !== 'dish') { ctl.minAzimuthAngle = g.az - .7; ctl.maxAzimuthAngle = g.az + .7; ctl.minPolarAngle = .1; ctl.maxPolarAngle = v.mode === 'tier' ? 1.0 : 1.15; }
    ctl.minDistance = g.d * (v.mode === 'home' ? .55 : .36); ctl.maxDistance = g.d * 1.2;
  };

  /* ----- picking ----- */
  const ray = new THREE.Raycaster(), m2 = new THREE.Vector2(); let down = null, hot = null, ht = 0;
  const cast = (e, objs) => { m2.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); ray.setFromCamera(m2, cam); return ray.intersectObjects(objs, true).find(h => h.object.visible)?.object; };
  const hit = e => { if (busy || !state) return null; if (state.mode === 'home') { let o = cast(e, spread ? tiers : units); while (o && !units.includes(o)) o = o.parent; return o ? 'tier-' + Math.max(1, units.indexOf(o)) : null; } if (state.mode !== 'tier') return null; let o = cast(e, tiers[state.tier - 1].children.filter(c => c.userData.id)); while (o && !o.userData.id) o = o.parent; return o?.userData.id ?? null; };
  canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  canvas.addEventListener('pointerup', e => { if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 8) return; const id = hit(e); if (id && spread) { point(null); go(id); } });
  const point = (id, e) => { if (id !== hot) { hot = id; canvas.classList.toggle('pick', !!id); if (state?.mode === 'tier') lift(id); } hover(id, e); };
  canvas.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse' || e.buttons || performance.now() - ht < 40) return; ht = performance.now(); point(hit(e), e); });
  canvas.addEventListener('pointerleave', () => point(null));
  ctl.addEventListener('start', () => { ctl.autoRotate = false; turned(); wake(60); }); ctl.addEventListener('change', () => wake(2));

  /* ----- loop: only draws when something moves ----- */
  function size() { const w = innerWidth, h = innerHeight; R.setPixelRatio(Math.min(devicePixelRatio || 1, small ? 2 : 1.75)); R.setSize(w, h, false); cam.aspect = w / h; if (state && !busy) { if (state.mode === 'home') { offset(); show(state, true); return; } const g = goal(state); read(); C.ox = g.ox; C.oy = g.oy; C.d = g.d; C.y = g.y; put(); limits(state, g); ctl.update(); } offset(); wake(4); }
  let raf = 0; const wake = (n = 2) => { frames = Math.max(frames, n); if (!raf) raf = requestAnimationFrame(tick); };
  function tick(now) {
    raf = -1; const dt = Math.min((now - last) / 1000, .05); last = now;
    if (tw) { const q = tw; if (!q.t0) q.t0 = now; const x = Math.min((now - q.t0) / q.dur, 1); for (const i of q.items) { const k = Math.min(Math.max((x - i.a) / (i.b - i.a), 0), 1); if (i.last !== k) { i.last = k; i.fn(k); } } if (x === 1) { tw = null; q.done(); } frames = 2; }
    else if (ctl.enabled) { ctl.update(dt); if (ctl.autoRotate && !document.hidden) frames = 2; }
    if (!tw) for (const k in dishes) { const q = dishes[k]; if (q.up !== q.to && q !== cur) { q.up += (q.to - q.up) * Math.min(1, dt * 14); if (Math.abs(q.up - q.to) < .004) q.up = q.to; q.h.position.y = q.home.y + q.up * 1.1; for (const e of q.more) e.position.y = e.userData.y + q.up * 1.1; frames = Math.max(frames, 2); } }
    R.render(scene, cam); raf = 0; if (--frames > 0 || tw) raf = requestAnimationFrame(tick);
  }
  let rs = 0; addEventListener('resize', () => { clearTimeout(rs); rs = setTimeout(size, 60); }); document.addEventListener('visibilitychange', () => wake(4));

  /* ----- order of loading: the closed box first, then the dishes, then the box opens ----- */
  const tm = performance.now(), mark = n => { if (location.search.includes('time')) console.log(n, Math.round(performance.now() - tm)); };
  size(); await Promise.all([loadLid(), table().then(t => scene.add(t))]);
  const parts = await Promise.all([load('lid'), load('tier1'), load('tier2'), load('tier3')]); parts.forEach((g, i) => units[i].add(g)); mark('boxes');
  await R.compileAsync(scene, cam).catch(() => {}); mark('compiled');
  const api = { show, lift, get busyNow() { return busy || !!tw; }, get moving() { return !!tw || frames > 0; }, get ready() { return spread; }, dishes, C, R, scene, cam, ctl, units };
  const order = [...DISHES].sort((a, b) => (a.id !== view.dish?.id) - (b.id !== view.dish?.id) || (a.tier !== view.tier) - (b.tier !== view.tier) || a.tier - b.tier); let n = 0;
  progress(.1);
  const lane = async () => { while (order.length) { const d = order.shift(); await addDish(d); n++; mark(d.id); progress(.1 + .9 * n / DISHES.length); if (waiting?.dish.id === d.id) show(waiting); } };
  Promise.all([lane(), lane(), lane()]).then(() => { const o = () => { if (busy) return setTimeout(o, 60); spread = true; body.classList.add('open'); if (state?.mode === 'home') show(state, false); }; o(); }).catch(e => { console.error(e); document.getElementById('fail').hidden = false; });
  body.classList.add('ready'); window.osechi = api; return api;
}
