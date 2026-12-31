// The 3D stage: box, dishes, camera moves, picking.
import * as THREE from 'three';
import { GLTFLoader, OrbitControls, MeshoptDecoder } from 'three';
import { makeStudio, food, shared, loadLid } from './looks.js';
import { LAYOUT } from './layout.js';
import { DISHES, freeRect, progress, go, labelFor, turned, body } from './main.js';

const TIER_H = 5.6, LIFT = 46, calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const ease = x => x < .5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2, out = x => 1 - (1 - x) ** 3;
// best side of each dish: turn, height of the camera, zoom
const POSE = { tazukuri: [30, 42], datemaki: [152, 40], konbumaki: [28, 26], kazunoko: [24, 40], kuromame: [20, 42], kinton: [20, 38], kamaboko: [22, 28], ebi: [18, 48], buri: [200, 44], namasu: [20, 40], renkon: [24, 26], satoimo: [24, 30], kuwai: [16, 22], ninjin: [16, 52], shiitake: [16, 46] };

export async function start({ view }) {
  const canvas = document.getElementById('stage'), labels = document.getElementById('labels'), small = Math.min(innerWidth, innerHeight) < 700;
  const R = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.04; R.shadowMap.enabled = true; R.shadowMap.type = THREE.VSMShadowMap; R.shadowMap.autoUpdate = false;
  const scene = new THREE.Scene(); scene.environment = makeStudio(R); scene.environmentIntensity = .98;
  const cam = new THREE.PerspectiveCamera(28, 1, 1, 400), ctl = new OrbitControls(cam, canvas);
  ctl.enableDamping = true; ctl.dampingFactor = .07; ctl.enablePan = false; ctl.rotateSpeed = .85; ctl.autoRotateSpeed = 1.1;
  const sun = new THREE.DirectionalLight(0xfff1dc, 1.95); sun.castShadow = true; sun.shadow.mapSize.setScalar(768); sun.shadow.radius = 9; sun.shadow.blurSamples = 14; sun.shadow.normalBias = .06; sun.shadow.bias = -.0006; scene.add(sun, sun.target);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(400, 400).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: .26, color: 0x1a0500 })); floor.receiveShadow = true; floor.position.y = -.02; scene.add(floor);
  // soft pool of shade where things touch the ground
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false,
    vertexShader: 'varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'varying vec2 u;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}void main(){float r=clamp(1.-length(u),0.,1.);float a=.60*r*r*(3.-2.*r)+(h(gl_FragCoord.xy)-.5)/200.;gl_FragColor=vec4(.05,.012,0.,max(a,0.));}' })); blob.position.y = -.01; scene.add(blob);

  /* ----- models ----- */
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder);
  // pictures inside the models go through an <img>, since some hosts don't let a page fetch blob: addresses
  L.register(parser => { parser.textureLoader = { isImageBitmapLoader: true, load(url, done, _, fail) { const i = new Image(); i.onload = () => createImageBitmap(i, { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }).then(done, () => done(i)); i.onerror = fail; i.src = url; } }; return { name: 'img_textures' }; });
  const box = new THREE.Group(), tiers = [0, 1, 2].map(i => { const g = new THREE.Group(); g.position.y = (2 - i) * TIER_H; box.add(g); return g; }), lid = new THREE.Group(); lid.position.y = 3 * TIER_H; box.add(lid); scene.add(box);
  const load = async (n, tries = 2) => { try { const g = (await L.loadAsync(`models/${n}.glb`)).scene; g.traverse(o => { if (o.isMesh) { o.material = food(o.material, n); o.castShadow = o.receiveShadow = true; } }); return g; } catch (e) { if (tries) { await new Promise(r => setTimeout(r, 700)); return load(n, tries - 1); } throw e; } };
  const dishes = {}, inside = [];   // what sits in the boxes; only drawn for the open tier
  const reveal = (...on) => { for (const o of inside) if (o.userData.tier) o.visible = on.includes(o.userData.tier); };
  const place = (o, p) => { o.position.set(p.x, p.y, p.z); o.rotation.set(0, p.r * Math.PI / 180, 0); o.scale.setScalar(p.s); };
  const addDish = async d => {
    const g = await load(d.id), p = LAYOUT[d.id], h = new THREE.Group(); h.add(g); place(h, p); h.userData.id = d.id; h.userData.tier = d.tier; tiers[d.tier - 1].add(h); inside.push(h); h.visible = state ? state.mode === 'tier' && state.tier === d.tier : false;
    const b = new THREE.Box3().setFromObject(g), s = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3());
    dishes[d.id] = { d, h, g, home: p, size: s, mid: c, r: Math.hypot(s.x, s.y, s.z) / 2, tier: tiers[d.tier - 1] };
    for (const q of p.also || []) { const e = new THREE.Group(); e.add(g.clone()); place(e, q); e.userData.id = d.id; e.userData.tier = d.tier; tiers[d.tier - 1].add(e); inside.push(e); e.visible = h.visible; }
    const l = document.createElement('button'); l.type = 'button'; l.onclick = () => go(d.id); l.onpointerenter = () => l.classList.add('hot'); l.onpointerleave = () => l.classList.remove('hot'); dishes[d.id].label = l; labels.append(l); if (state) relabel(); wake(30);
  };
  let state = null, cur = null, tw = null, frames = 0, last = 0, busy = false;

  /* ----- camera ----- */
  const C = { az: .6, el: .5, d: 90, x: 0, y: 8, z: 0, ox: 0, oy: 0 };
  const put = () => { const e = C.el, r = C.d; cam.position.set(C.x + r * Math.cos(e) * Math.sin(C.az), C.y + r * Math.sin(e), C.z + r * Math.cos(e) * Math.cos(C.az)); ctl.target.set(C.x, C.y, C.z); cam.lookAt(ctl.target); };
  const read = () => { const v = cam.position.clone().sub(ctl.target); C.d = v.length(); C.el = Math.asin(v.y / C.d); C.az = Math.atan2(v.x, v.z); };
  const offset = () => { cam.setViewOffset(innerWidth, innerHeight, C.ox, C.oy, innerWidth, innerHeight); };
  /* distance at which a w×h (cm, as seen) subject fills the free part of the screen */
  const fit = (w, h, f, pad = 1) => { const px = Math.min(f.w / w, f.h / h) * pad; return innerHeight / px / (2 * Math.tan(cam.fov * Math.PI / 360)); };
  function goal(v) {
    const f = freeRect(), g = { ox: innerWidth / 2 - (f.x + f.w / 2), oy: innerHeight / 2 - (f.y + f.h / 2) }, tall = f.w < f.h;
    if (v.mode === 'home') { const e = tall ? .50 : .42; return { ...g, oy: g.oy - f.h * (tall ? .10 : .07), az: .62, el: e, d: fit(33, 34, f, tall ? 1.04 : .76), x: 0, y: 8.6, z: 0 }; }
    if (v.mode === 'tier') { const e = tall ? 1.12 : .96; return { ...g, oy: g.oy - f.h * (tall ? .07 : .06), az: 0, el: e, d: fit(tall ? 24.5 : 27, tall ? 27 : 27, f, tall ? .98 : 1 - .07 * (3 - v.tier)), x: 0, y: (3 - v.tier) * TIER_H + 3 - (tall ? 0 : 1.1 * (3 - v.tier)), z: 0 }; }
    const k = dishes[v.dish.id], p = POSE[v.dish.id], el = p[1] * Math.PI / 180, w = Math.hypot(k.size.x, k.size.z) * .93, h = k.size.y * Math.cos(el) + w * Math.sin(el) * .92;
    return { ...g, oy: g.oy - f.h * (tall ? .07 : .08), az: p[0] * Math.PI / 180, el, d: fit(w, h, f, tall ? .92 : .74), x: 0, y: k.size.y * .48, z: 0 };
  }
  const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

  /* ----- choreography ----- */
  const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion();
  function show(v) {
    if (v.mode === 'dish' && !dishes[v.dish.id]) { waiting = v; return; }
    waiting = null; if (state) read();
    reveal(v.mode === 'home' ? 0 : v.tier, state && state.mode !== 'home' ? state.tier : 0, v.mode === 'home' ? 1 : 0);
    const from = { ...C }, to = goal(v); to.az = from.az + wrap(to.az - from.az);
    const items = [], next = v.mode === 'dish' ? dishes[v.dish.id] : null;
    const move = (o, fn, a = 0, b = 1) => items.push({ fn, a, b });
    // stack of tiers
    const open = v.mode === 'home' ? 0 : v.tier, first = !state;
    [lid, ...tiers].forEach((o, i) => { const rest = i ? (3 - i) * TIER_H : 3 * TIER_H, up = i < open, y1 = up ? rest + LIFT : rest, y0 = o.position.y; if (!up) o.visible = true; if (first) { o.position.y = y1; o.visible = !up; return; } if (Math.abs(y1 - y0) > .01) { o.visible = true; const seq = up ? i * .10 : (open - i) * .06; move(o, k => { o.position.y = y0 + (y1 - y0) * ease(k); if (k === 1) o.visible = !up; }, Math.min(seq, .35), 1); } });
    // whole box steps aside while one dish is out
    const bx = box.position.x, bx1 = next ? -95 : 0; if (next || bx) box.visible = true;
    if (bx !== bx1) move(box, k => { box.position.x = bx + (bx1 - bx) * ease(k); if (k === 1) box.visible = !next; }, 0, next ? .9 : .8); else box.visible = !next;
    // previous dish goes home
    if (cur && cur !== next) { const p = cur, swap = !!next, a = p.h.position.clone(), s0 = p.h.scale.x; if (swap) { move(p, k => { p.h.position.set(a.x - 60 * ease(k), a.y, a.z); if (k === 1) back(p); }, 0, .62); } else { const q0 = p.h.quaternion.clone(); move(p, k => { const w = V(), wq = Q(); dummy(p); D.getWorldPosition(w); D.getWorldQuaternion(wq); const e = ease(k); p.h.position.lerpVectors(a, w, e); p.h.position.y += Math.sin(Math.PI * k) * 9; p.h.quaternion.slerpQuaternions(q0, wq, e); p.h.scale.setScalar(s0 + (p.home.s - s0) * e); if (k === 1) back(p); }, 0, 1); } }
    if (next && next !== cur) {
      const p = next, swap = !!cur && !!state && state.mode === 'dish'; scene.attach(p.h); p.h.visible = true; const e1 = new THREE.Vector3(-p.mid.x, -p.mid.y + p.size.y / 2, -p.mid.z), q1 = Q();
      if (swap || first) { p.h.scale.setScalar(1); p.h.quaternion.copy(q1); p.h.position.set(e1.x + (first ? 0 : 60), e1.y, e1.z); if (!first) move(p, k => { p.h.position.x = e1.x + 60 * (1 - out(k)); }, .22, 1); }
      else { const a = p.h.position.clone(), q0 = p.h.quaternion.clone(), s0 = p.h.scale.x; move(p, k => { const e = ease(k); p.h.position.lerpVectors(a, e1, e); p.h.position.y += Math.sin(Math.PI * k) * 8; p.h.quaternion.slerpQuaternions(q0, q1, e); p.h.scale.setScalar(s0 + (1 - s0) * e); }, 0, 1); }
    }
    cur = next; const u0 = shared.uBox.value, u1 = next ? 0 : 1; items.push({ a: .1, b: .9, fn: k => { shared.uBox.value = u0 + (u1 - u0) * k; } });
    const c0 = shared.uBounce.value.clone(), c1 = new THREE.Color(getComputedStyle(body).getPropertyValue('--bg').trim()); items.push({ a: 0, b: 1, fn: k => shared.uBounce.value.lerpColors(c0, c1, k) });
    // shadows follow the subject
    const b0 = blob.scale.x, b1 = next ? Math.max(next.size.x, next.size.z) * 1.75 : 36; items.push({ a: 0, b: 1, fn: k => { const s = b0 + (b1 - b0) * k; blob.scale.set(s, 1, next ? s * (next.size.z / next.size.x) ** .6 : s); } });
    const rr = next ? next.r * 1.25 : 19, cy = next ? next.size.y / 2 : 8; lightTo(rr, cy, v.mode !== 'dish' || (state && state.mode !== 'dish'));
    items.push({ a: 0, b: 1, fn: k => { const e = ease(k); for (const n in to) C[n] = from[n] + (to[n] - from[n]) * e; put(); offset(); } });
    ctl.enabled = false; ctl.autoRotate = false; labels.classList.remove('on');
    const done = () => { reveal(v.mode === 'home' ? 0 : v.tier); R.shadowMap.needsUpdate = true; lightTo(rr, cy, false); limits(v, to); ctl.enabled = true; ctl.update(); ctl.autoRotate = !calm && v.mode !== 'tier'; if (v.mode === 'tier') labels.classList.add('on'); busy = false; wake(3); };
    const dur = calm || first ? 1 : v.mode === 'dish' && state.mode === 'dish' ? 850 : 1350; state = v; relabel(); busy = true; tw = { items, t0: 0, dur, done }; wake();
  }
  let waiting = null; const D = new THREE.Object3D();
  const dummy = p => { p.tier.add(D); place(D, p.home); D.updateWorldMatrix(true, false); };
  const back = p => { p.tier.add(p.h); place(p.h, p.home); };
  const lightTo = (r, y, wide) => { const q = wide ? Math.max(r, 26) : r, s = sun.shadow.camera; sun.target.position.set(0, y, 0); sun.position.set(-q * 1.25, y + q * 2.5, -q * .95); Object.assign(s, { left: -q, right: q, top: q, bottom: -q, near: q * .4, far: q * 6 }); s.updateProjectionMatrix(); R.shadowMap.needsUpdate = true; };
  const limits = (v, g) => {
    ctl.minAzimuthAngle = -Infinity; ctl.maxAzimuthAngle = Infinity; ctl.minPolarAngle = .02; ctl.maxPolarAngle = 1.53;
    if (v.mode === 'tier') { ctl.minAzimuthAngle = -.8; ctl.maxAzimuthAngle = .8; ctl.minPolarAngle = .12; ctl.maxPolarAngle = 1.05; }
    ctl.minDistance = g.d * (v.mode === 'home' ? .8 : .38); ctl.maxDistance = g.d * 1.25;
  };
  function relabel() { for (const k in dishes) { const q = dishes[k]; q.label.replaceChildren(...labelFor(q.d).split('|').flatMap((w, i) => i ? [document.createElement('br'), w] : [w])); q.label.lang = document.documentElement.lang; q.label.hidden = !(state && state.mode === 'tier' && state.tier === q.d.tier); } }
  const P = new THREE.Vector3();
  function pins() { if (!state || state.mode !== 'tier') return; for (const k in dishes) { const q = dishes[k]; if (q.label.hidden) continue; P.set(0, Math.min(q.size.y * q.home.s, 4.5) * .9, 0).add(q.h.getWorldPosition(new THREE.Vector3())); P.z += Math.min(q.size.z, 6) * q.home.s * .30; P.project(cam); q.label.style.transform = `translate(${((P.x + 1) / 2 * innerWidth).toFixed(1)}px,${((1 - P.y) / 2 * innerHeight).toFixed(1)}px) translate(-50%,-50%)`; } }

  /* ----- picking ----- */
  const ray = new THREE.Raycaster(), m2 = new THREE.Vector2(); let down = null;
  const hit = e => { if (!state || state.mode !== 'tier' || busy) return null; m2.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); ray.setFromCamera(m2, cam); const g = tiers[state.tier - 1].children.filter(o => o.userData.id), h = ray.intersectObjects(g, true)[0]; let o = h?.object; while (o && !o.userData.id) o = o.parent; return o?.userData.id ?? null; };
  canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  canvas.addEventListener('pointerup', e => { if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 8) return; if (state?.mode === 'home' && !busy) { document.getElementById('open').click(); return; } const id = hit(e); if (id) go(id); });
  let hot = null, ht = 0; canvas.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse' || e.buttons || performance.now() - ht < 60) return; ht = performance.now(); const id = hit(e); if (id !== hot) { if (hot) dishes[hot].label.classList.remove('hot'); if (id) dishes[id].label.classList.add('hot'); hot = id; canvas.classList.toggle('pick', !!id || state?.mode === 'home'); } });
  ctl.addEventListener('start', () => { ctl.autoRotate = false; turned(); wake(60); }); ctl.addEventListener('change', () => wake(2));

  /* ----- loop: only draws when something moves ----- */
  function size() { const w = innerWidth, h = innerHeight; R.setPixelRatio(Math.min(devicePixelRatio || 1, small ? 2 : 1.75)); R.setSize(w, h, false); cam.aspect = w / h; if (state && !busy) { const g = goal(state); read(); C.ox = g.ox; C.oy = g.oy; C.d = g.d; put(); limits(state, g); ctl.update(); } offset(); wake(4); }
  let raf = 0; const wake = (n = 2) => { frames = Math.max(frames, n); if (!raf) raf = requestAnimationFrame(tick); };
  function tick(now) {
    raf = -1; const dt = Math.min((now - last) / 1000, .05); last = now;
    if (tw) { R.shadowMap.needsUpdate = true; const q = tw; if (!q.t0) q.t0 = now; const x = Math.min((now - q.t0) / q.dur, 1); for (const i of q.items) { const k = Math.min(Math.max((x - i.a) / (i.b - i.a), 0), 1); if (i.last !== k) { i.last = k; i.fn(k); } } if (x === 1) { tw = null; q.done(); } frames = 2; }
    else if (ctl.enabled) { ctl.update(dt); if (ctl.autoRotate && !document.hidden) frames = 2; }
    R.render(scene, cam); pins(); raf = 0; if (--frames > 0 || tw) raf = requestAnimationFrame(tick);
  }
  let rs = 0; addEventListener('resize', () => { clearTimeout(rs); rs = setTimeout(size, 60); }); document.addEventListener('visibilitychange', () => wake(4));

  /* ----- order of loading: closed box first, then the dishes of the tier in view ----- */
  const tm = [performance.now()], mark = n => { if (location.search.includes('time')) console.log(n, Math.round(performance.now() - tm[0])); };
  mark('start'); size(); await loadLid(); mark('lid');
  const parts = await Promise.all([load('lid'), load('tier1'), load('tier2'), load('tier3')]); lid.add(parts[0]); parts.slice(1).forEach((g, i) => tiers[i].add(g));
  shared.uBounce.value.set(getComputedStyle(body).getPropertyValue('--bg').trim());
  mark('parts'); await R.compileAsync(scene, cam).catch(() => {}); mark('compiled');
  const api = { show, get moving() { return !!tw || frames > 0; }, get ready() { return Object.keys(dishes).length === DISHES.length; }, dishes, C, R, scene, cam, ctl };
  const order = [...DISHES].sort((a, b) => (a.id !== view.dish?.id) - (b.id !== view.dish?.id) || (a.tier !== view.tier) - (b.tier !== view.tier) || a.tier - b.tier), gate = view.mode === 'home' ? 7 : 1; let n = 0;
  progress(.12);
  const lane = async () => { while (order.length) { const d = order.shift(); await addDish(d); n++; mark(d.id); progress(Math.min(1, .12 + .88 * n / gate)); if (waiting && waiting.dish.id === d.id) { const w = waiting; show(w); } } };
  Promise.all([lane(), lane(), lane()]).catch(e => { console.error(e); if (n < gate) document.getElementById('fail').hidden = false; });
  body.classList.add('ready'); window.osechi = api; return api;
}
