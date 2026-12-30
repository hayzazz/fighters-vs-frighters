/* FIGHTERS VS FRIGHTERS - the save file: settings, what has been beaten and what has been unlocked.
   window.NBSave. One small text (JSON) holds everything. Where it lives:
     - in the desktop version (desktop/, for Steam): a real file, saves/save.json, with save.bak.json next to it
     - in a browser: localStorage, 'fof_save' and 'fof_save_bak'
   Progress is kept as "who has been beaten as the Mysterious Challenger" (joined) and "who has won the campaign, on which difficulty" (won), plus which perks of their own the Fighters have earned (perks, "fighter:last stage"). Everything else follows from that and the rules in js/balance.js (unlocks), so two saves can always be merged without losing anything. */
(function () {
'use strict';
const GAME = 'fight-or-fright', VERSION = 4, KEY = 'fof_save', BAK = 'fof_save_bak', BROKEN = 'fof_save_broken', U = window.BALANCE.unlocks, HEROES = Object.keys(window.BALANCE.players), DIFFS = Object.keys(window.BALANCE.difficulty);
const UPGRADE = {      // before 4 (v73) stages were counted, by rules that no longer exist: everybody starts anew with John and Jane. The Compendium and the settings stay
  1: d => d, 2: d => d, 3: d => { const p = isObj(d && d.progress) ? d.progress : {}; return Object.assign({}, d, { progress: { epoch: p.epoch, book: p.book } }); }
};      // when the format changes: raise VERSION and add UPGRADE[old version] = data => data in the next version. Old saves then walk through all of them

// ---- where it is written. read() = [save, backup] as texts (or null), write(text) = did it work, broken(text) = put an unreadable save aside
const disk = window.FOF_DESKTOP;
const place = disk ? { read: () => disk.read(), write: t => disk.write(t), broken: t => disk.broken(t) } : {
  read: () => [localStorage.getItem(KEY), localStorage.getItem(BAK)],
  write(t) { const old = localStorage.getItem(KEY); if (old && parse(old)) localStorage.setItem(BAK, old); localStorage.setItem(KEY, t); return localStorage.getItem(KEY) === t; },
  broken: t => localStorage.setItem(BROKEN, t)
};
const safe = (f, d) => { try { return f(); } catch (e) { return d; } };

// ---- text <-> data
const sum = t => { let h = 0x811c9dc5; for (let i = 0; i < t.length; i++) h = Math.imul(h ^ t.charCodeAt(i), 0x01000193) >>> 0; return h.toString(16); };      // finds a save that was cut short or damaged
const isObj = o => !!o && typeof o === 'object' && !Array.isArray(o);
function clean(d) {      // whatever comes in, the right shape comes out. Things it does not know (from a newer version) are left alone
  d = isObj(d) ? d : {}; const p = isObj(d.progress) ? d.progress : {}, list = v => Array.isArray(v) ? [...new Set(v.filter(q => typeof q === 'string'))] : [], out = Object.assign({}, d, { settings: isObj(d.settings) ? d.settings : {}, progress: Object.assign({}, p, { epoch: p.epoch > 0 ? Math.floor(p.epoch) : 0, joined: list(p.joined), shown: list(p.shown), perks: list(p.perks), won: {} }) });
  if (isObj(p.won)) for (const id in p.won) if (isObj(p.won[id])) { const o = {}; for (const q in p.won[id]) if (p.won[id][q] > 0) o[q] = 1; out.progress.won[id] = o; }
  return out;
}
function parse(t) {
  const f = safe(() => JSON.parse(t), null); if (!isObj(f) || f.game !== GAME || !isObj(f.data) || f.sum !== sum(JSON.stringify(f.data))) return null;
  let d = f.data; for (let v = f.version; v < VERSION; v++) if (UPGRADE[v]) d = UPGRADE[v](d); return clean(d);
}
const pack = d => JSON.stringify({ game: GAME, version: VERSION, sum: sum(JSON.stringify(d)), data: d }, null, 1);
function merge(a, b) {      // two progresses: the better of both. After a reset (a higher epoch) the older one no longer counts
  if (a.epoch !== b.epoch) return a.epoch > b.epoch ? a : b; const both = k => [...new Set([...a[k], ...b[k]])], o = Object.assign({}, b, a, { joined: both('joined'), shown: both('shown'), perks: both('perks'), won: {} });
  for (const s of [a, b]) for (const id in s.won) o.won[id] = Object.assign(o.won[id] || {}, s.won[id]);
  if (isObj(a.book) || isObj(b.book)) { const x = isObj(a.book) ? a.book : {}, y = isObj(b.book) ? b.book : {}, K = Object.assign({}, x.kills); for (const t in y.kills) K[t] = Math.max(K[t] || 0, y.kills[t]); o.book = { met: Object.assign({}, x.met, y.met), kills: K }; }
  if (isObj(a.runs) || isObj(b.runs)) { o.runs = {}; for (const s of [a, b]) for (const id in s.runs || {}) { const q = s.runs[id], t = o.runs[id] || (o.runs[id] = { played: 0, won: 0, perks: {} }); if (!isObj(q)) continue; t.played = Math.max(t.played, q.played || 0); t.won = Math.max(t.won, q.won || 0); for (const k in q.perks || {}) t.perks[k] = Math.max(t.perks[k] || 0, q.perks[k]); } }
  return o;
}

// ---- loading
let data = null, last = null, timer = 0, ok = true, how = 'new';
{
  const [main, bak] = safe(() => place.read(), null) || (ok = false, [null, null]); data = main && parse(main); if (data) { how = 'save'; last = main; }
  else { if (main) safe(() => place.broken(main)); data = bak && parse(bak); if (data) how = 'backup'; else data = clean({}); }
  if (how === 'new' && !disk) for (const k of ['diff', 'mute', 'vol_sfx', 'vol_music', 'duo', 'duoswap', 'keys', 'pad', 'k1', 'k2']) { const v = safe(() => localStorage.getItem('fof_' + k), null); if (v != null) data.settings[k] = v; }      // settings from before there was a save file
}

// ---- saving. Settings are written a moment later (a volume slider changes a hundred times), progress at once
function write() {
  clearTimeout(timer); timer = 0; const [now] = safe(() => place.read(), [null]); if (now && now !== last) { const o = parse(now); if (o) data.progress = merge(data.progress, o.progress); }      // the game is also open in another tab
  const t = pack(data); if (t === now) return ok; ok = !!safe(() => place.write(t), false); if (ok) last = t; return ok;
}
const later = () => { if (!timer) timer = setTimeout(write, 300); }, slow = () => { if (!timer) timer = setTimeout(write, 4000); }, flush = () => { if (timer) write(); };
if (window.addEventListener) { addEventListener('pagehide', flush); addEventListener('beforeunload', flush); document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') flush(); }); }

// ---- unlocking
const P = () => data.progress, SK = id => id + ':variant', shown = k => P().shown.includes(k), won = (id, diffs) => diffs.some(q => (P().won[id] || {})[q] > 0), OTHERS = HEROES.filter(id => id !== U.last);
const earned = id => id === U.last ? OTHERS.every(q => won(q, U.lastOn)) : U.start.includes(id) || P().joined.includes(id);
const S = window.NBSave = {
  get ok() { return ok; }, get from() { return how; }, get data() { return data; }, parse, pack, merge, clean, flush, write,
  // settings: short texts by name
  get: (k, d) => typeof data.settings[k] === 'string' ? data.settings[k] : d, set(k, v) { v = String(v); if (data.settings[k] !== v) { data.settings[k] = v; later(); } },
  // progress
  join(id) { if (!P().joined.includes(id)) { P().joined.push(id); write(); } },                        // beaten as the Mysterious Challenger
  win(ids, diff) { if (!DIFFS.includes(diff)) return; for (const id of ids) { const o = P().won; o[id] = o[id] || {}; o[id][diff] = 1; } write(); },      // the campaign, by one fighter or by two together
  has: (id, diffs) => won(id, diffs),
  // the perks of his own: which of the three may be chosen
  perks: id => [1, 2, 3].map(n => !U.on || shown('perks') || !Object.keys(U.perks[id]).some(s => U.perks[id][s] === n && !P().perks.includes(id + ':' + s))),
  perkWin(ids, diff, stage) {      // a campaign was won and ended in this stage. Returns what is new: [{ id, n }]
    const got = []; if (!U.perkOn.includes(diff)) return got;
    for (const id of ids) { const n = (U.perks[id] || {})[stage]; if (n && !S.perks(id)[n - 1]) { P().perks.push(id + ':' + stage); got.push({ id, n }); } }
    if (got.length) write(); return got;
  },
  open: id => !U.on || U.start.includes(id) || shown(id) || earned(id),      // may he be chosen?
  skin: id => !U.on || shown(SK(id)) || won(id, [U.skinOn]) && S.open(id),   // may he wear his second look?
  locked: () => OTHERS.filter(id => !S.open(id)),                            // who can still turn up on the road
  // what has been earned but not shown yet, everything in its order. any = for trying out: the next one, earned or not
  next(any) {
    if (!U.on) return []; const f = HEROES.filter(id => !U.start.includes(id) && !shown(id) && (any || earned(id))), k = HEROES.filter(id => S.open(id) && !shown(SK(id)) && (any || won(id, [U.skinOn])));
    return any ? [...f, null].slice(0, 1).map(id => id ? { id, skin: 0 } : k[0] && { id: k[0], skin: 1 }).filter(Boolean) : [...f.map(id => ({ id, skin: 0 })), ...k.map(id => ({ id, skin: 1 }))].sort((a, b) => (a.id === U.last) - (b.id === U.last));
  },
  // the Compendium: who has been met, and how many of each have been beaten. Written a few seconds later, not with every blow
  get book() { const p = P(); if (!isObj(p.book)) p.book = {}; if (!isObj(p.book.met)) p.book.met = {}; if (!isObj(p.book.kills)) p.book.kills = {}; return p.book; },
  met(t) { const b = S.book; if (!b.met[t]) { b.met[t] = 1; slow(); } }, kill(t) { const b = S.book; b.kills[t] = (b.kills[t] || 0) + 1; slow(); },
  // campaigns: how often each fighter has been played and has won, and in how many of them he has taken which perk
  _r(id) { const p = P(); if (!isObj(p.runs)) p.runs = {}; const r = isObj(p.runs[id]) ? p.runs[id] : p.runs[id] = {}; r.played = r.played || 0; r.won = r.won || 0; if (!isObj(r.perks)) r.perks = {}; return r; },
  runs(id) { const r = S._r(id), w = Math.max(r.won, Object.keys(P().won[id] || {}).length); return { played: Math.max(r.played, w), won: w, perks: r.perks }; },      // (wins from before anybody counted)
  played(id) { S._r(id).played++; later(); }, finished(id) { const r = S._r(id), w = S.runs(id).won; r.won = w + 1; r.played = Math.max(r.played, r.won); later(); }, fav(id, perk) { const q = S._r(id).perks; q[perk] = (q[perk] || 0) + 1; slow(); },
  reveal(id, skin) { const k = skin ? SK(id) : id; if (!shown(k)) P().shown.push(k); write(); },
  openAll() { for (const k of HEROES.flatMap(id => [id, SK(id)]).concat('perks')) if (!shown(k)) P().shown.push(k); write(); },
  wipe() { const t = pack(clean({ progress: { epoch: P().epoch + 1 } })); clearTimeout(timer); timer = 0; data = parse(t); last = t; for (let k = 0; k < 2; k++) ok = !!safe(() => place.write(t), false); if (!disk) safe(() => localStorage.removeItem(BROKEN)); return ok; },      // everything: progress, Compendium, settings. Written twice, so that the backup is empty as well
  reset() { data.progress = clean({ progress: { epoch: P().epoch + 1 } }).progress; write(); }
};
if (how !== 'save') write();
})();
