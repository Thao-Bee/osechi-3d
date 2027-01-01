import { UI, ABOUT, DISHES, SOURCES, DECO } from './text.js';
import { STORY } from './story.js';
import { Q, LEVEL, watch, again } from './level.js';

const $ = id => document.getElementById(id), body = document.body;
const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
const byId = Object.fromEntries(DISHES.map(d => [d.id, d]));
const store = { get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* private mode */ } } };

/* ---------- language ---------- */
const pickLang = () => {
  const q = new URLSearchParams(location.search).get('lang'); if (UI[q]) return q;
  const s = store.get('osechi-lang'); if (UI[s]) return s;
  for (const l of navigator.languages || [navigator.language || 'ja']) { const k = l.slice(0, 2); if (UI[k]) return k; }
  return 'en';
};
let lang = pickLang(), t = UI[lang];
const soft = s => s.replaceAll('|', '\u200b');
const name = d => lang === 'ja' ? d.jp : d[lang].n;

/* readable ink on any backdrop */
const lum = h => { const v = [1, 3, 5].map(i => parseInt(h.substr(i, 2), 16) / 255).map(c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
const ink = h => (1.05 / (lum(h) + .05) >= 3.6) ? '#ffffff' : '#16100e';

/* ---------- routing: every view has a plain hash ---------- */
const parse = () => { const h = location.hash.slice(1); if (byId[h]) return { mode: 'dish', dish: byId[h], tier: byId[h].tier }; const m = /^tier-([123])$/.exec(h); return m ? { mode: 'tier', tier: +m[1] } : { mode: 'home', tier: 1 }; };
const go = h => { if (location.hash.slice(1) === h) render(); else location.hash = h; };
let view = parse(), world = null, peek = 250;

/* part of the screen left for the box and the plate */
const isWide = () => innerWidth >= 900 && innerHeight > 520, isSide = () => isWide() || (innerHeight <= 520 && innerWidth >= 560);
export function freeRect(mode = view.mode) {
  const w = innerWidth, h = innerHeight, wide = isWide(), side = isSide();
  if (mode === 'dish') return side ? { x: 0, y: wide ? 62 : 40, w: w - (wide ? 404 : w * .41), h: h - (wide ? 62 + 84 : 40 + 54) } : { x: 0, y: 54, w, h: h - 54 - peek };
  if (mode === 'home') return side ? { x: w * (wide ? .30 : .40), y: wide ? 40 : 50, w: w * (wide ? .70 : .60), h: h - (wide ? 40 : 50) } : { x: 0, y: 56, w, h: h - 56 - $('hero').offsetHeight };
  const l = wide ? Math.min(w * .15, 190) + 46 : w * .18;
  return side ? { x: l, y: wide ? 24 : 0, w: w - l - (wide ? 320 : w * .37), h: h - (wide ? 24 + 104 : 0) } : { x: 0, y: 104, w, h: h - 104 - $('tierbar').offsetHeight };
}

/* ---------- what the dish has to say: a paper picture and a few words in a bubble beside it ---------- */
const say = $('say'), pic = say.querySelector('.pic'), txt = $('words'); let told = '';
const picture = id => { const { l } = STORY[id], n = l.length; pic.replaceChildren(...l.map(([a, x, foot, y], i) => { const o = el('i'), e = el('i', a ? 'm ' + a : ''); o.style.cssText = `--n:${i}`; e.style.cssText = `background-image:url(assets/story/${Q.story}${id}.webp);background-size:100% ${n * 100}%;background-position:0 ${n > 1 ? i / (n - 1) * 100 : 0}%;transform-origin:${x}% ${/nod|sway|grow|work|lift|hop|jump|wave/.test(a) ? foot : y}%`; o.append(e); return o; })); };
function speak() {
  const d = view.dish, L = d[lang]; say.style.setProperty('--c', STORY[d.id].c); body.classList.toggle('role', !!d.role);
  if (told !== d.id) { picture(d.id); told = d.id; open(false); }
  const r = el('p', 'read'); if (lang === 'ja') r.textContent = `${d.kana}　${d.ro}`; else { const s = el('span', '', d.jp); s.lang = 'ja'; r.append(s, ` ${d.ro}`); }
  const more = el('div', 'long'), part = (h, p) => { const x = el('div'); if (h) x.append(el('h3', '', h)); x.append(el('p', '', p)); more.append(x); }; part('', L.m); if (L.x) part(t.differ, L.x); part(t.what, L.d);
  const hd = el('div', 'who'); hd.append(el('h2', '', name(d)), r); txt.replaceChildren(hd, el('p', 'wish', soft(L.w)), el('p', 'line', soft(L.k)), more); if (body.classList.contains('flat')) { const i = el('img'); i.src = `assets/dishes/${d.id}.webp`; i.alt = name(d); hd.before(i); }
  $('count').textContent = `${DISHES.indexOf(d) + 1} / ${DISHES.length}`; open(say.classList.contains('full')); measure();
}
/* on upright phones the bubble stands under the plate: its height decides how much room the plate gets */
function measure() { if (say.hidden || isSide()) return false; const was = say.classList.contains('full'); say.classList.remove('full'); const p = Math.round(say.offsetHeight + innerHeight - $('bar').getBoundingClientRect().top + 24), d = p !== peek; say.classList.toggle('full', was); peek = p; body.style.setProperty('--peek', p + 'px'); return d; }
const open = on => { say.classList.toggle('full', on); $('more').setAttribute('aria-expanded', on); $('more').firstElementChild.textContent = on ? t.less : t.more; txt.scrollTop = 0; place(); };
/* beside the plate, with the tail towards the dish. s: where the plate and the dish are on the screen */
let spot = null;
export function place(s = spot) {
  spot = s; if (say.hidden || !s || body.classList.contains('flat')) return; const w = say.offsetWidth, h = say.offsetHeight, W = innerWidth, H = innerHeight, pad = isWide() ? 28 : 12, set = (k, v) => say.style.setProperty(k, Math.round(v) + 'px');
  if (isSide()) { const x = Math.max(pad, Math.min(s.right + 30, W - w - pad)), top = isWide() ? 92 : say.classList.contains('full') ? 10 : 46, y = Math.max(top, Math.min(s.y - h * .6, H - h - pad)); set('--x', x); set('--y', y); set('--ty', Math.max(36, Math.min(s.y - y, h - 36))); set('--tx', 0); }
  else { const x = (W - w) / 2, y = $('bar').getBoundingClientRect().top - h - 10; set('--x', x); set('--y', y); set('--tx', Math.max(40, Math.min(s.x - x, w - 40))); set('--ty', 0); }
  say.classList.toggle('left', isSide());
}
/* the bubble waits until the dish lies on the plate */
export const talk = on => { say.classList.toggle('on', on); if (on) { place(); const i = DISHES.indexOf(view.dish); if (!LEVEL) for (const k of [1, -1]) new Image().src = `assets/story/${DISHES[(i + k + DISHES.length) % DISHES.length].id}.webp`; } };
say.addEventListener('click', e => { if (getSelection()?.toString()) return; if (!say.classList.contains('full') || e.target.closest('#more,.pic')) open(!say.classList.contains('full')); });
/* names of the dishes, written beside the box like a menu card */
function menu() {
  $('tierName').textContent = t.tiers[view.tier - 1]; $('tierKind').textContent = t.tierSub[view.tier - 1]; $('menuHead').textContent = t.menu;
  $('names').replaceChildren(...DISHES.filter(d => d.tier === view.tier).map(d => { const b = el('button', '', lang === 'ja' ? d.jp : d[lang].s.replace('|', ' ')); b.type = 'button'; b.dataset.id = d.id; b.onclick = () => go(d.id); b.onpointerenter = e => { if (e.pointerType === 'mouse') { world?.lift(d.id); b.classList.add('hot'); } }; b.onpointerleave = () => { world?.lift(null); b.classList.remove('hot'); }; b.onfocus = () => world?.lift(d.id); b.onblur = () => world?.lift(null); return b; }));
}
/* name tag at the pointer, never over the food when nothing is pointed at */
export function hover(id, e) {
  const g = $('tag'), d = byId[id], k = /^tier-(\d)/.exec(id || ''), x = DECO[(id || '').slice(5)]; g.hidden = !(e && (d || k || x)); if (!g.hidden) { g.textContent = d ? name(d) : x ? x[lang] : t.tiers[k[1] - 1]; const w = g.offsetWidth; g.style.transform = `translate(${Math.min(e.clientX + 18, innerWidth - w - 12)}px,${Math.max(e.clientY - 46, 8)}px)`; }
  for (const b of $('names').children) b.classList.toggle('hot', b.dataset.id === id);
}
function words() {
  document.documentElement.lang = lang; document.title = t.title; $('h1').textContent = t.title; $('lead').textContent = body.classList.contains('flat') ? (LEVEL === 3 ? t.heavy : t.noGl) : t.lead; $('again').textContent = t.again; $('aboutBtn').textContent = t.about; $('tip').textContent = t.tapDish; $('turn').textContent = matchMedia('(pointer:fine)').matches ? t.turnM : t.turn;
  $('back').lastElementChild.textContent = t.back; $('prev').ariaLabel = t.prev; $('next').ariaLabel = t.next; $('allBtn').ariaLabel = t.all; $('home').ariaLabel = t.home; zoomed();
  document.querySelectorAll('.close').forEach(b => b.ariaLabel = t.close);
  $('langs').replaceChildren(...Object.keys(UI).map(k => { const b = el('button', '', innerWidth < 430 ? { ja: 'JP', vi: 'VN', en: 'EN' }[k] : UI[k].lang); b.type = 'button'; b.lang = k; b.ariaLabel = UI[k].lang; b.setAttribute('aria-pressed', k === lang); b.onclick = () => { lang = k; t = UI[k]; store.set('osechi-lang', k); words(); render(); }; return b; }));
  $('tabs').replaceChildren(...t.tiers.map((n, i) => { const b = el('button'); b.type = 'button'; b.role = 'tab'; b.setAttribute('aria-selected', i + 1 === view.tier); b.append(el('b', '', n)); b.onclick = () => go('tier-' + (i + 1)); return b; }));
  menu(); const g = $('gallery'); g.querySelector('h2').textContent = t.all;
  g.querySelector('.dbody').replaceChildren(...[1, 2, 3].flatMap(k => {
    const h = el('div', 'tierhead'); h.append(el('b', '', t.tiers[k - 1]), el('span', '', t.tierSub[k - 1])); const c = el('div', 'cards');
    for (const d of DISHES) if (d.tier === k) { const b = el('button', 'card'); b.type = 'button'; b.style.setProperty('--c', d.bg); b.style.setProperty('--ci', ink(d.bg)); const i = el('img'); i.src = `assets/dishes/${d.id}.webp`; i.alt = ''; i.loading = 'lazy'; i.width = 480; i.height = 413; b.append(i, el('b', '', name(d)), el('span', '', soft(d[lang].w))); b.onclick = () => { if (!body.classList.contains('flat')) g.close(); go(d.id); }; c.append(b); }
    return [h, c];
  }));
  const a = $('about'); a.querySelector('h2').textContent = t.about; const ab = a.querySelector('.dbody'); ab.replaceChildren(...ABOUT[lang].map(p => el('p', '', p)));
  const s = el('div'), ul = el('ul'); s.append(el('b', '', t.sources), ul); for (const [n, u] of SOURCES) { const li = el('li'), l = el('a', '', n); l.href = u; l.lang = 'ja'; l.target = '_blank'; l.rel = 'noopener'; li.append(l); ul.append(li); } ab.append(s);
  $('fail').firstElementChild.textContent = t.fail; $('fail').querySelector('span').textContent = t.retry; progress();
}

let loaded = 0;
export function progress(p = loaded) { loaded = p; const o = $('open'); o.classList.toggle('go', p >= 1); o.style.setProperty('--p', p); o.lastElementChild.textContent = p >= 1 ? t.open : `${t.loading} ${Math.round(p * 100)}%`; }

let shown = '';
function render() {
  view = parse(); body.dataset.mode = view.mode;
  const flat = body.classList.contains('flat');
  say.hidden = $('bar').hidden = view.mode !== 'dish'; if (say.hidden) talk(false); $('turn').hidden = view.mode !== 'dish' || shown === 'turned';
  [...$('tabs').children].forEach((b, i) => b.setAttribute('aria-selected', i + 1 === view.tier));
  $('zoom').hidden = view.mode !== 'dish'; if (view.mode === 'dish') speak(); if (view.mode === 'tier') menu(); $('tag').hidden = true;
  if (flat) { talk(view.mode === 'dish'); if (!$('gallery').open) $('gallery').setAttribute('open', ''); return; }
  world?.show(view);
}
export const zoomed = (on = body.classList.contains('near')) => { body.classList.toggle('near', on); $('zoom').ariaLabel = on ? t.away : t.near; };
export const turned = () => { if (shown !== 'turned' && view.mode === 'dish') { shown = 'turned'; $('turn').hidden = true; } };
export { go, DISHES, body };

/* ---------- controls ---------- */
const step = k => { const i = DISHES.indexOf(view.dish); go(DISHES[(i + k + DISHES.length) % DISHES.length].id); };
$('prev').onclick = () => step(-1); $('next').onclick = () => step(1);
$('back').onclick = () => go('tier-' + view.tier); $('home').onclick = () => go(''); $('zoom').onclick = () => world?.near();
$('open').onclick = () => { if (loaded >= 1) go('tier-1'); };
$('allBtn').onclick = () => $('gallery').showModal(); $('aboutBtn').onclick = () => $('about').showModal();
document.querySelectorAll('dialog .close').forEach(b => b.onclick = () => b.closest('dialog').close());
addEventListener('hashchange', render);
let narrow = innerWidth < 430;
addEventListener('resize', () => { measure(); place(); if (narrow !== innerWidth < 430) { narrow = !narrow; words(); } }); // phones fire resize whenever the address bar moves
addEventListener('keydown', e => { if (document.querySelector('dialog:modal')) return; if (view.mode === 'dish') { if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1); if (e.key === 'Escape') { if (say.classList.contains('full')) open(false); else if (body.classList.contains('near')) world?.near(false); else go('tier-' + view.tier); } } else if (view.mode === 'tier') { if (e.key === 'ArrowRight' && view.tier < 3) go('tier-' + (view.tier + 1)); if (e.key === 'ArrowLeft' && view.tier > 1) go('tier-' + (view.tier - 1)); if (e.key === 'Escape') go(''); } });
$('fail').querySelector('button').onclick = () => location.reload();

words(); render(); document.fonts?.ready.then(() => { if (measure()) dispatchEvent(new Event('resize')); });

/* ---------- 3D, or pictures when the device has no WebGL ---------- */
const hasGL = () => { try { if (new URLSearchParams(location.search).has('flat') || LEVEL === 3) return false; const g = document.createElement('canvas').getContext('webgl2'); g?.getExtension('WEBGL_lose_context')?.loseContext(); return !!g; } catch { return false; } };
if (!hasGL()) {
  body.classList.add('flat'); words(); $('again').hidden = LEVEL !== 3; $('again').onclick = again; const c = $('gallery').querySelector('.close'); c.hidden = true; render();
} else {
  watch(); import('./world.js').then(async m => { world = await m.start({ view, lang }); world.show(view); }).catch(e => { console.error(e); $('fail').hidden = false; });
}
