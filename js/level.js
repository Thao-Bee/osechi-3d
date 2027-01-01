// How much this device is asked to carry, and what happens after a page that died.
// 0: computers. 1: phones and tablets. 2: the lightest 3D, after a crash. 3: pictures only, after two crashes.
const KEY = 'osechi-run', DAY = 864e5, q = new URLSearchParams(location.search);
const get = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } }, put = o => { try { localStorage.setItem(KEY, JSON.stringify(o)); } catch { /* private mode */ } };
// fingers instead of a mouse (an iPad may call itself a Mac, so the name of the device is not asked), or a computer with little memory
const touch = navigator.maxTouchPoints > 0 && matchMedia('(pointer:coarse)').matches || (navigator.deviceMemory || 8) < 6;
const was = get(); let falls = Date.now() - (was.t || 0) < 7 * DAY ? was.falls || 0 : 0;
// "on" is taken off whenever the page is left or hidden; still there means that the page died while it was being looked at
if (was.on && Date.now() - (was.t || 0) < DAY) falls = Math.min(falls + 1, 2);
const asked = q.has('q') ? +q.get('q') : null;
export const LEVEL = asked ?? (falls >= 2 ? 3 : falls === 1 ? 2 : touch ? 1 : 0);
const mark = on => { if (asked === null) put({ on, falls, t: Date.now() }); };
export const watch = () => { mark(!document.hidden); addEventListener('pagehide', () => mark(false)); addEventListener('pageshow', () => mark(!document.hidden)); document.addEventListener('visibilitychange', () => mark(!document.hidden)); setInterval(() => { if (!document.hidden) mark(true); }, 60000); };
// a fresh try from the picture page; a step down when the graphics card gives up
export const again = () => { falls = 1; mark(false); location.reload(); };
export const stepDown = () => { falls = Math.min(Math.max(falls, LEVEL === 2 ? 1 : 0) + 1, 2); mark(false); location.reload(); };

// dir: models, base: maps inside them are small anyway; sharp: maps fetched for what is looked at; ratio and pixels: sharpness of the whole picture
export const Q = [
  { dir: 'models/', sharp: '', scope: 'tier', ratio: 1.75, pixels: 9e6, smooth: true, lanes: 3, story: '' },
  { dir: 'models/lite/', sharp: '-m', scope: 'dish', ratio: 1.6, pixels: 1.5e6, smooth: true, lanes: 2, story: 's/' },
  { dir: 'models/lite/', sharp: null, scope: '', ratio: 1.2, pixels: .8e6, smooth: false, lanes: 1, story: 's/' },
  { story: 's/' }
][LEVEL] || {};
export const small = LEVEL > 0;
