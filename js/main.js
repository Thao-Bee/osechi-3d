import { UI, ABOUT, DISHES, SOURCES } from './text.js';

const $ = id => document.getElementById(id), body = document.body;
const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
const byId = Object.fromEntries(DISHES.map(d => [d.id, d]));
const HOME_BG = '#df2c1b', TIER_BG = ['#ffc715', '#19b3c2', '#0f9a6c'];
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
let view = parse(), world = null;

function theme() {
  const bg = view.mode === 'dish' ? view.dish.bg : view.mode === 'tier' ? TIER_BG[view.tier - 1] : HOME_BG;
  body.style.setProperty('--bg', bg); body.style.setProperty('--ink', ink(bg)); document.querySelector('meta[name=theme-color]').content = bg; return bg;
}
let giantTimer = 0, giantNow = 'おせち';
function giant() {
  const s = view.mode === 'dish' ? view.dish.jp : view.mode === 'tier' ? UI.ja.tiers[view.tier - 1] : 'おせち', g = $('giant'), sp = g.firstElementChild;
  const fit = () => {
    const f = freeRect(), n = Math.max(s.length, 3), dish = view.mode === 'dish', wide = innerWidth >= 900;
    const side = wide && view.mode === 'tier'; g.classList.toggle('vert', side);
    if (side) { g.style.left = '0'; g.style.right = '0'; sp.style.setProperty('--gs', Math.min(innerHeight * .24, innerWidth * .16) + 'px'); sp.style.setProperty('--gt', '0px'); sp.textContent = s; return; }
    const size = Math.min(f.w * .94 / n * 1.02, f.h * (dish ? .42 : .30), dish ? 300 : wide ? 250 : 170);
    g.style.left = f.x + 'px'; g.style.right = (innerWidth - f.x - f.w) + 'px';
    sp.style.setProperty('--gs', size + 'px'); sp.style.setProperty('--gt', (wide ? 78 : 66) + 'px'); sp.textContent = s;
  };
  clearTimeout(giantTimer);
  if (s === giantNow) return fit();
  g.classList.add('out'); giantTimer = setTimeout(() => { giantNow = s; fit(); g.classList.remove('out'); }, 330);
}
/* part of the screen not covered by the sheet */
export function freeRect() {
  const w = innerWidth, h = innerHeight, side = w >= 900 || (h <= 520 && w >= 560);
  if (view.mode === 'dish') return side ? { x: 0, y: 0, w: w - (w >= 900 ? 448 : w * .46), h } : { x: 0, y: 0, w, h: h - Math.min(h * .47, 430) };
  if (view.mode === 'home') return side ? { x: w * (w >= 900 ? .34 : .44), y: 0, w: w * (w >= 900 ? .66 : .56), h } : { x: 0, y: 0, w, h: h - 235 };
  return { x: 0, y: 0, w, h: h - 100 };
}

function sheet() {
  const d = view.dish, b = $('sheetBody'), L = d[lang]; b.replaceChildren();
  b.style.setProperty('--c', d.bg); b.style.setProperty('--ci', ink(d.bg));
  if (body.classList.contains('flat')) { const i = el('img'); i.src = `assets/dishes/${d.id}.webp`; i.alt = name(d); b.append(i); }
  const hd = el('div'), h = el('h2', '', name(d)); hd.append(h);
  const r = el('p', 'read'); if (lang === 'ja') r.textContent = `${d.kana}　${d.ro}`; else { const s = el('span', '', `${d.jp}（${d.kana}）`); s.lang = 'ja'; r.append(s, ` ${d.ro}`); } hd.append(r);
  const w = el('p', 'wish'); w.append(el('small', '', t.wish), L.w);
  b.append(hd, w, el('p', '', L.m));
  if (L.x) { const x = el('div'); x.append(el('h3', '', t.differ), el('p', '', L.x)); b.append(x); }
  const w2 = el('div'); w2.append(el('h3', '', t.what), el('p', '', L.d)); b.append(w2); b.scrollTop = 0;
  const i = DISHES.indexOf(d); $('count').textContent = `${i + 1} / ${DISHES.length}`;
}
function words() {
  document.documentElement.lang = lang; document.title = t.title; $('h1').textContent = t.title; $('lead').textContent = body.classList.contains('flat') ? t.noGl : t.lead; $('aboutBtn').textContent = t.about; $('tip').textContent = t.tapDish; $('turn').textContent = matchMedia('(pointer:fine)').matches ? t.turnM : t.turn;
  $('back').lastElementChild.textContent = t.back; $('prev').ariaLabel = t.prev; $('next').ariaLabel = t.next; $('allBtn').ariaLabel = t.all; $('home').ariaLabel = t.home;
  document.querySelectorAll('.close').forEach(b => b.ariaLabel = t.close);
  $('langs').replaceChildren(...Object.keys(UI).map(k => { const b = el('button', '', innerWidth < 430 ? { ja: 'JP', vi: 'VN', en: 'EN' }[k] : UI[k].lang); b.type = 'button'; b.lang = k; b.ariaLabel = UI[k].lang; b.setAttribute('aria-pressed', k === lang); b.onclick = () => { lang = k; t = UI[k]; store.set('osechi-lang', k); words(); render(); }; return b; }));
  $('tabs').replaceChildren(...t.tiers.map((n, i) => { const b = el('button'); b.type = 'button'; b.role = 'tab'; b.setAttribute('aria-selected', i + 1 === view.tier); b.append(el('b', '', n), el('small', '', t.tierSub[i])); b.onclick = () => go('tier-' + (i + 1)); return b; }));
  const g = $('gallery'); g.querySelector('h2').textContent = t.all;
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
  view = parse(); body.dataset.mode = view.mode; theme();
  const flat = body.classList.contains('flat');
  $('tierbar').hidden = view.mode !== 'tier'; $('sheet').hidden = view.mode !== 'dish'; $('turn').hidden = view.mode !== 'dish' || shown === 'turned';
  [...$('tabs').children].forEach((b, i) => b.setAttribute('aria-selected', i + 1 === view.tier));
  if (view.mode === 'dish') sheet();
  if (flat) { if (!$('gallery').open) $('gallery').setAttribute('open', ''); return; }
  giant(); world?.show(view, lang);
}
export const turned = () => { if (shown !== 'turned' && view.mode === 'dish') { shown = 'turned'; $('turn').hidden = true; } };
export const labelFor = d => lang === 'ja' ? d.ja.s : d[lang].s;
export { go, DISHES, body };

/* ---------- controls ---------- */
const step = k => { const i = DISHES.indexOf(view.dish); go(DISHES[(i + k + DISHES.length) % DISHES.length].id); };
$('prev').onclick = () => step(-1); $('next').onclick = () => step(1);
$('back').onclick = () => go('tier-' + view.tier); $('home').onclick = () => go('');
$('open').onclick = () => { if (loaded >= 1) go('tier-1'); };
$('allBtn').onclick = () => $('gallery').showModal(); $('aboutBtn').onclick = () => $('about').showModal();
document.querySelectorAll('dialog .close').forEach(b => b.onclick = () => b.closest('dialog').close());
addEventListener('hashchange', render);
let narrow = innerWidth < 430;
addEventListener('resize', () => { giant(); if (narrow !== innerWidth < 430) { narrow = !narrow; words(); } }); // phones fire resize whenever the address bar moves
addEventListener('keydown', e => { if (document.querySelector('dialog:modal')) return; if (view.mode === 'dish') { if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1); if (e.key === 'Escape') go('tier-' + view.tier); } else if (view.mode === 'tier') { if (e.key === 'ArrowRight' && view.tier < 3) go('tier-' + (view.tier + 1)); if (e.key === 'ArrowLeft' && view.tier > 1) go('tier-' + (view.tier - 1)); if (e.key === 'Escape') go(''); } });
$('fail').querySelector('button').onclick = () => location.reload();

words(); render();

/* ---------- 3D, or pictures when the device has no WebGL ---------- */
const hasGL = () => { try { return !new URLSearchParams(location.search).has('flat') && !!document.createElement('canvas').getContext('webgl2'); } catch { return false; } };
if (!hasGL()) {
  body.classList.add('flat'); $('lead').textContent = t.noGl; const c = $('gallery').querySelector('.close'); c.hidden = true; render();
} else {
  import('./world.js').then(async m => { world = await m.start({ view, lang }); world.show(view, lang); }).catch(e => { console.error(e); $('fail').hidden = false; });
}
