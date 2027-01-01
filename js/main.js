import { UI, ABOUT, DISHES, SOURCES, DECO } from './text.js';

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
const name = d => lang === 'ja' ? d.jp : d[lang].n;

/* readable ink on any backdrop */
const lum = h => { const v = [1, 3, 5].map(i => parseInt(h.substr(i, 2), 16) / 255).map(c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
const ink = h => (1.05 / (lum(h) + .05) >= 3.6) ? '#ffffff' : '#16100e';

/* ---------- routing: every view has a plain hash ---------- */
const parse = () => { const h = location.hash.slice(1); if (byId[h]) return { mode: 'dish', dish: byId[h], tier: byId[h].tier }; const m = /^tier-([123])$/.exec(h); return m ? { mode: 'tier', tier: +m[1] } : { mode: 'home', tier: 1 }; };
const go = h => { if (location.hash.slice(1) === h) render(); else location.hash = h; };
let view = parse(), world = null, peek = 190;

/* part of the screen not covered by the sheet */
export function freeRect(mode = view.mode) {
  const w = innerWidth, h = innerHeight, wide = w >= 900 && h > 520, side = wide || (h <= 520 && w >= 560);
  if (mode === 'dish') return side ? { x: 0, y: wide ? 66 : 44, w: w - (wide ? 424 : w * .40), h: h - (wide ? 66 + 62 : 44 + 46) } : { x: 0, y: 54, w, h: h - 54 - peek };
  if (mode === 'home') return side ? { x: w * (wide ? .30 : .40), y: wide ? 40 : 50, w: w * (wide ? .70 : .60), h: h - (wide ? 40 : 50) } : { x: 0, y: 56, w, h: h - 56 - $('hero').offsetHeight };
  const l = wide ? Math.min(w * .15, 190) + 46 : w * .18;
  return side ? { x: l, y: wide ? 24 : 0, w: w - l - (wide ? 320 : w * .37), h: h - (wide ? 24 + 104 : 0) } : { x: 0, y: 104, w, h: h - 104 - $('tierbar').offsetHeight };
}

function sheet() {
  const d = view.dish, b = $('sheetBody'), L = d[lang]; b.replaceChildren();
  b.style.setProperty('--c', d.bg); b.style.setProperty('--ci', ink(d.bg));
  if (body.classList.contains('flat')) { const i = el('img'); i.src = `assets/dishes/${d.id}.webp`; i.alt = name(d); b.append(i); }
  const hd = el('div'), h = el('h2', '', name(d)); hd.append(h);
  const r = el('p', 'read'); if (lang === 'ja') r.textContent = `${d.kana}　${d.ro}`; else { const s = el('span', '', `${d.jp}（${d.kana}）`); s.lang = 'ja'; r.append(s, ` ${d.ro}`); } hd.append(r);
  const w = el('p', 'wish'); w.append(el('small', '', d.role ? t.role : t.wish), L.w);
  b.append(hd, w, el('p', '', L.m));
  if (L.x) { const x = el('div'); x.append(el('h3', '', t.differ), el('p', '', L.x)); b.append(x); }
  const w2 = el('div'); w2.append(el('h3', '', t.what), el('p', '', L.d)); b.append(w2); b.scrollTop = 0;
  const i = DISHES.indexOf(d); $('count').textContent = `${i + 1} / ${DISHES.length}`; pull(false);
  low();
}
const low = () => { const s = $('sheet'), w = s.querySelector('.wish'); if (s.hidden || !w) return; const p = Math.round(w.getBoundingClientRect().bottom - s.getBoundingClientRect().top + 12), d = p !== peek; peek = p; body.style.setProperty('--peek', p + 'px'); return d; };
/* on upright phones the words wait in a sheet at the bottom edge: a few lines show, the rest is pulled up */
const pull = on => { const s = $('sheet'); s.classList.toggle('up', on); s.style.transform = ''; $('grip').setAttribute('aria-expanded', on); if (!on) $('sheetBody').scrollTop = 0; };
{ const s = $('sheet'); let quiet = 0, y0 = 0, base = 0, on = false, moved = 0; const down = () => s.offsetHeight - peek, tall = () => getComputedStyle($('grip')).display !== 'none';
  s.addEventListener('pointerdown', e => { if (!tall() || (s.classList.contains('up') && $('sheetBody').contains(e.target))) return; on = true; moved = 0; y0 = e.clientY; base = s.classList.contains('up') ? 0 : down(); });
  addEventListener('pointermove', e => { if (!on) return; moved = e.clientY - y0; if (Math.abs(moved) < 6) return; s.classList.add('drag'); const y = base + moved; s.style.transform = `translateY(${y < 0 ? y * .25 : Math.min(y, down() + 24)}px)`; });
  const end = e => { if (!on) return; on = false; s.classList.remove('drag'); if (Math.abs(moved) < 6) return; pull(moved < -40 || moved < 40 && base === 0); quiet = performance.now() + 250; };
  s.addEventListener('click', e => { if (performance.now() < quiet) { e.stopPropagation(); e.preventDefault(); } }, true);
  addEventListener('pointerup', end); addEventListener('pointercancel', e => { if (on) { on = false; s.classList.remove('drag'); pull(s.classList.contains('up')); } });
  $('grip').onclick = () => pull(!s.classList.contains('up')); $('sheetBody').addEventListener('click', () => { if (tall() && !s.classList.contains('up')) pull(true); }); $('sheetBody').addEventListener('focus', () => { if (tall()) pull(true); });
}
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
  document.documentElement.lang = lang; document.title = t.title; $('h1').textContent = t.title; $('lead').textContent = body.classList.contains('flat') ? t.noGl : t.lead; $('aboutBtn').textContent = t.about; $('tip').textContent = t.tapDish; $('turn').textContent = matchMedia('(pointer:fine)').matches ? t.turnM : t.turn;
  $('back').lastElementChild.textContent = t.back; $('prev').ariaLabel = t.prev; $('next').ariaLabel = t.next; $('allBtn').ariaLabel = t.all; $('home').ariaLabel = t.home; $('grip').ariaLabel = t.grip; zoomed();
  document.querySelectorAll('.close').forEach(b => b.ariaLabel = t.close);
  $('langs').replaceChildren(...Object.keys(UI).map(k => { const b = el('button', '', innerWidth < 430 ? { ja: 'JP', vi: 'VN', en: 'EN' }[k] : UI[k].lang); b.type = 'button'; b.lang = k; b.ariaLabel = UI[k].lang; b.setAttribute('aria-pressed', k === lang); b.onclick = () => { lang = k; t = UI[k]; store.set('osechi-lang', k); words(); render(); }; return b; }));
  $('tabs').replaceChildren(...t.tiers.map((n, i) => { const b = el('button'); b.type = 'button'; b.role = 'tab'; b.setAttribute('aria-selected', i + 1 === view.tier); b.append(el('b', '', n)); b.onclick = () => go('tier-' + (i + 1)); return b; }));
  menu(); const g = $('gallery'); g.querySelector('h2').textContent = t.all;
  g.querySelector('.dbody').replaceChildren(...[1, 2, 3].flatMap(k => {
    const h = el('div', 'tierhead'); h.append(el('b', '', t.tiers[k - 1]), el('span', '', t.tierSub[k - 1])); const c = el('div', 'cards');
    for (const d of DISHES) if (d.tier === k) { const b = el('button', 'card'); b.type = 'button'; b.style.setProperty('--c', d.bg); b.style.setProperty('--ci', ink(d.bg)); const i = el('img'); i.src = `assets/dishes/${d.id}.webp`; i.alt = ''; i.loading = 'lazy'; i.width = 480; i.height = 413; b.append(i, el('b', '', name(d)), el('span', '', d[lang].w)); b.onclick = () => { if (!body.classList.contains('flat')) g.close(); go(d.id); }; c.append(b); }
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
  $('sheet').hidden = view.mode !== 'dish'; $('turn').hidden = view.mode !== 'dish' || shown === 'turned';
  [...$('tabs').children].forEach((b, i) => b.setAttribute('aria-selected', i + 1 === view.tier));
  $('zoom').hidden = view.mode !== 'dish'; if (view.mode === 'dish') sheet(); if (view.mode === 'tier') menu(); $('tag').hidden = true;
  if (flat) { if (!$('gallery').open) $('gallery').setAttribute('open', ''); return; }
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
addEventListener('resize', () => { if (narrow !== innerWidth < 430) { narrow = !narrow; words(); } }); // phones fire resize whenever the address bar moves
addEventListener('keydown', e => { if (document.querySelector('dialog:modal')) return; if (view.mode === 'dish') { if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1); if (e.key === 'Escape') { if (body.classList.contains('near')) world?.near(false); else go('tier-' + view.tier); } } else if (view.mode === 'tier') { if (e.key === 'ArrowRight' && view.tier < 3) go('tier-' + (view.tier + 1)); if (e.key === 'ArrowLeft' && view.tier > 1) go('tier-' + (view.tier - 1)); if (e.key === 'Escape') go(''); } });
$('fail').querySelector('button').onclick = () => location.reload();

words(); render(); document.fonts?.ready.then(() => { if (low()) dispatchEvent(new Event('resize')); });

/* ---------- 3D, or pictures when the device has no WebGL ---------- */
const hasGL = () => { try { return !new URLSearchParams(location.search).has('flat') && !!document.createElement('canvas').getContext('webgl2'); } catch { return false; } };
if (!hasGL()) {
  body.classList.add('flat'); $('lead').textContent = t.noGl; const c = $('gallery').querySelector('.close'); c.hidden = true; render();
} else {
  import('./world.js').then(async m => { world = await m.start({ view, lang }); world.show(view); }).catch(e => { console.error(e); $('fail').hidden = false; });
}
