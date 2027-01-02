/* FIGHTERS VS FRIGHTERS - game engine. All numbers come from balance.js, all art from sprites/. */
(function () {
'use strict';
const B = window.BALANCE, SP = window.SPRITES, AU = window.NBAudio, G0 = B.global;
const W = 960, H = 540, ZMIN = 352, ZMAX = 508, PX = 1.5, LOCK = 820;
const $ = id => document.getElementById(id);
const cv = $('game'), ctx = cv.getContext('2d', { alpha: false }); cv.width = W; cv.height = H; ctx.imageSmoothingEnabled = false; NBPixel(ctx);      // (lines, circles and glows in square pixels: js/pixel.js)
      // everything is pixel art on whole pixels, 960 x 540 of them; fitCanvas gives each of them as many dots as the screen has, so that edges and letters stay sharp
const rnd = (a, b) => a + Math.random() * (b - a), rr = a => Array.isArray(a) ? rnd(a[0], a[1]) : a;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, pick = a => a[Math.floor(Math.random() * a.length)], shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }, sgn = v => v < 0 ? -1 : 1;

// ------------------------------------------------------------ assets
const GUIDE = window.GUIDE, ART = window.NBArt, HEROES = ['john', 'jane', 'jones', 'jaggy', 'jracula', 'jasper', 'jackson', 'juno', 'jacques', 'jragon', 'jerome', 'jupiter'];      // in the order in which they join (BALANCE.unlocks)
function stageArt(i) {      // every sprite file stage i can need: its scenery and everything that can turn up in it
  const st = B.stages[i], out = new Set(['effects', 'stage' + (i + 1)]), add = t => { const d = B.enemies[t]; if (!d || out.has('+' + t)) return; out.add('+' + t); const s = SP[d.sprite]; if (s) out.add(s.a); const p = d.phase2 || {}; [].concat(p.spawn || [], p.alt && p.alt.spawn || [], p.howlSpawn ? p.howlSpawn.type : []).forEach(add); (d.abilities || []).forEach(q => [].concat(q.spawn || []).forEach(add)); if (p.kind === 'swarm') out.add('bat_boss'); if (d.big) out.add(SP[d.big.sprite].a); };
  [...st.minions, ...st.uncommon, ...st.rares, st.boss].forEach(add); return [...out].filter(k => k[0] !== '+');
}
const artOf = (id, skin) => { const L = id === 'jracula' ? LOOKS : id === 'john' || id === 'jane' ? [id, id + '_gold'] : [id]; return skin ? L.concat(L.map(n => n + '_v'), id === 'jerome' ? 'angel_bow_v' : []) : L; };      // Jracula has three sets of pictures, John and Jane a second one with sword or rifle turned to gold, and everybody has a second look (the first one still holds what both throw)
const useArt = () => ART.use(stageArt(stageIdx).concat(players.some(q => q.perks && q.perks.has('decoy')) ? ['road'] : [], G.test && !G.test.les ? foeArt(TM.foe) : [], ...players.map(q => artOf(q.id, q.skin))));
// ---- SKINS: a second look for every fighter. Only the picture changes: sizes, reach and numbers are the normal ones. Some of them also change the colour of their effects: green fire for Jragon, red instead of gold for Jerome, purple instead of red for Juno, and John's Ultimate is magic blue instead of gold
const palOf = q => q && q.skin ? q.id === 'john' ? q.buff > 0 ? 'b' : null : { jragon: 'g', jerome: 'r', juno: 'p' }[q.id] || null : null, firePal = q => { const p = palOf(q); return p === 'g' || p === 'r' ? p : null; };      // firePal: for what his perks and his fire look like
const ultPal = q => palOf(q) || (q && q.skin && q.id === 'jane' && q.buff > 0 ? 'b' : null);      // the light of an Ultimate: Jane's other look has a blue rifle
let SH = null, DH = null;      // the colours that new effects are born with, and the colours everything is being drawn in right now
const withHue = (h, f) => { const o = DH; DH = h; try { return f(); } finally { DH = o; } }, spawnHue = (h, f) => { const o = SH; SH = h; try { return f(); } finally { SH = o; } }, tinted = f => spawnHue(palOf(P), f);
const HUED = new Map();
function hueOf(c, k) {      // one colour ('#rrggbb', 'rgb(..)', 'rgba(..)' or 'r,g,b') in another palette. The sprites are repainted by the same rule: tools/r3d/skins.py, hue()
  const m = c[0] === '#' ? null : /(\d+), ?(\d+), ?(\d+)/.exec(c); if (c[0] !== '#' && !m) return c; const key = k + (m ? m[0] : c); let v = HUED.get(key);
  if (!v) {
    const [r, g, b] = m ? [+m[1], +m[2], +m[3]] : c.length === 4 ? [1, 2, 3].map(i => parseInt(c[i] + c[i], 16)) : [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), mx = Math.max(r, g, b), d = mx - Math.min(r, g, b), s = mx ? d / mx : 0; let h = d ? (mx === r ? (g - b) / d : mx === g ? 2 + (b - r) / d : 4 + (r - g) / d) * 60 : 999; if (h > 180 && h < 999) h -= 360;
    v = [r, g, b]; const on = s > .1 && (k === 'g' ? h > -24 && h < 72 : k === 'p' ? h > -42 && h < 30 : h > 12 && h < 72);
    if (on) { const h2 = (((k === 'g' ? 128 - .85 * h : k === 'b' ? 206 + (h - 45) * .35 : k === 'p' ? 272 + h * .4 : (h - 45) * .2) + 360) % 360) / 60, s2 = k === 'g' ? s : k === 'b' ? Math.min(1, s * 1.08) : k === 'p' ? s * .92 : Math.min(1, s * 1.12 + .1), v2 = Math.min(255, mx * (k === 'g' ? h < 12 ? .86 : .97 : k === 'b' ? 1 : k === 'p' ? 1.04 : .94)), i = Math.floor(h2), f = h2 - i, p = v2 * (1 - s2), q = v2 * (1 - s2 * f), t = v2 * (1 - s2 * (1 - f)); v = [[v2, t, p], [q, v2, p], [p, v2, t], [p, q, v2], [t, p, v2], [v2, p, q]][i % 6].map(Math.round); }
    HUED.set(key, v);
  }
  return m ? c.replace(m[0], v.join(',')) : `rgb(${v.join(',')})`;
}
if (typeof CanvasRenderingContext2D !== 'undefined') for (const n of ['fillStyle', 'strokeStyle']) { const d = Object.getOwnPropertyDescriptor(CanvasRenderingContext2D.prototype, n); Object.defineProperty(ctx, n, { get() { return d.get.call(this); }, set(v) { d.set.call(this, DH && typeof v === 'string' ? hueOf(v, DH) : v); } }); }      // while DH is set, whatever the game paints itself comes out in those colours
// TINTS: single pictures in one flat colour (somebody who has just been hit, glowing outlines, shades). The last 28 are kept: an outline is the same picture eight times, and the next frame needs it again
const TINTS = Array.from({ length: 28 }, () => ({ c: document.createElement('canvas'), k: '', at: 0 })); let tintAt = 0;
function inOne(key, sa, sf, f, w, h, m, o) {      // (m = an empty margin all round: without it a graphics card can pick up a line from the edge of the picture that was in here before)
  let q = null; for (const t of TINTS) { if (t.k === key) { t.at = ++tintAt; return t.c; } if (!q || t.at < q.at) q = t; }
  const c = q.c, g = q.g || (q.g = c.getContext('2d')); q.k = ART.src(sa) ? key : ''; q.at = ++tintAt; if (c.width < w || c.height < h) { c.width = Math.max(c.width, w); c.height = Math.max(c.height, h); }
  g.clearRect(0, 0, w, h); ART.blit(g, sa, sf, f, m - sf[f * 6 + 4], m - sf[f * 6 + 5], 1, 1); g.globalCompositeOperation = 'source-atop'; g.fillStyle = o.flash ? 'rgba(255,255,255,.8)' : DH ? hueOf(o.tint, DH) : o.tint; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'source-over'; return c;
}
ART.screen = ctx;
function frameAt(name, anim, t) { const a = SP[name].anims[anim], q = Math.floor(t * a.fps); return a.loop ? q % a.frames : Math.min(a.frames - 1, q); }
function drawSpr(name, anim, f, x, y, flip, o) {      // o: scale, rot, flipY, alpha, flash, tint
  const s = DH && SP[name + '_' + DH] || SP[name], a = s.anims[anim] || s.anims.stand || s.anims.fly, k = (o && o.scale || PX) / s.res, dx = -s.ax * k, dy = -s.ay * k; x = Math.round(x); y = Math.round(y); const sa = s.a, sf = a.f; f = Math.floor(f);
  if (!flip && !o) { ART.blit(ctx, sa, sf, f, x + dx, y + dy, k, k); return; }
  const al = ctx.globalAlpha, rot = o && o.rot, sx = flip ? -1 : 1, sy = o && o.flipY ? -1 : 1; if (rot) ctx.save();      // put everything back by hand where that is exact: much cheaper than save / restore
  ctx.translate(x, y); if (rot) ctx.rotate(rot); if (sx + sy < 2) ctx.scale(sx, sy); if (o && o.alpha != null) ctx.globalAlpha = o.alpha;
  if (o && (o.flash || o.tint)) {
    const i = f * 6, w = sf[i + 2], h = sf[i + 3], m = 3, q = inOne(name + (DH || '') + '/' + anim + '/' + f + (o.flash ? '' : o.tint), sa, sf, f, w + m * 2, h + m * 2, m, o);
    ctx.drawImage(q, m - 1, m - 1, w + 2, h + 2, dx + (sf[i + 4] - 1) * k, dy + (sf[i + 5] - 1) * k, (w + 2) * k, (h + 2) * k);
  } else ART.blit(ctx, sa, sf, f, dx, dy, k, k);
  if (rot) ctx.restore(); else { if (sx + sy < 2) ctx.scale(sx, sy); ctx.translate(-x, -y); ctx.globalAlpha = al; }
}
function paintFrame(c, name, anim, f) { const x = c.getContext('2d'); x.imageSmoothingEnabled = false; x.clearRect(0, 0, c.width, c.height); ART.blit(x, SP[name].a, SP[name].anims[anim].f, Math.floor(f), 0, 0, 1, 1); }      // one frame on a small canvas in the menus

// ------------------------------------------------------------ input
const IN = window.NBInput; let device = 'ontouchstart' in window || navigator.maxTouchPoints > 0 ? 'touch' : 'key';      // what the player used last: the prompts show its buttons
const keys = {}, tch = { ax: 0, az: 0, melee: false, range: false, block: false, special: false }; let jumpQ = false, specQ = false, tapMQ = false, tapRQ = false;      // presses waiting to be used (each player has his own, see hold)
const GAMEKEYS = ['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'];
addEventListener('keydown', e => {
  if (e.target && e.target.tagName === 'INPUT' && e.target.type !== 'range') { if (e.code === 'Escape') escKey(); return; }   // typing a code
  const K = keyAct(e.code), act = K.a, menu = menuRoot(); setDevice('key');
  if (GAMEKEYS.includes(e.code) || act && !e.ctrlKey && !e.metaKey && !menu) e.preventDefault();
  AU.resume(); if (CT.wait) { if (!e.repeat) captureKey(e); return; }
  if (CP.on && menu && TURNS.includes(menu.id) && e.code !== 'Escape') { if (turnKey(e, menu)) return; }
  const way = menu && (ARROWS[e.code] || !e.ctrlKey && !e.metaKey && !e.altKey && WAYS[act]); if (way) { e.preventDefault(); keys[e.code] = true; document.body.classList.add('nav'); navMove(menu, ...way); return; }      // the arrows, and whatever keys he walks with
  if (menu && e.code === 'Enter' && document.activeElement && document.activeElement.classList.contains('card')) { document.activeElement.click(); return; }
  if (e.repeat) return; keys[e.code] = true;
  if (act && !menu) press(act, K.i);
  if (act === 'mute') toggleMute(); if (act && act !== 'pause') { if (!menu) return; }      // a key you have assigned never doubles as a developer key
  if (e.code === 'KeyB' && G.dev && !e.repeat) devBoss();   // dev mode: bring in this stage's boss at half health, to see its second phase
  if (e.code === 'KeyN' && G.dev && !e.repeat) devMeet();   // dev mode: which chance encounter comes next
  if (e.code === 'KeyU' && G.dev) G.oneHit = !G.oneHit;   // dev mode: any hit kills
  if (e.code === 'KeyH' && G.dev) G.boxes = !G.boxes;   // dev mode: show hit boxes
  if (e.code === 'Escape') escKey();
  if (e.code === 'KeyT' && G.test && !G.paused && G.state === 'fight') setTestMenu(!G.tmenu);   // practice: T opens / closes its menu
  if (e.code === 'KeyP' && G.tmenu) return;
  if (e.code === 'KeyP' && (G.dev || G.vs && G.vs.meet && G.vs.dev) && !G.paused) devSkip(); else if (act === 'pause') togglePause();   // dev mode: P skips the wave, Esc pauses
  if (G.state === 'reward' && /^Digit[1-9]$/.test(e.code)) pickReward(+e.code[5] - 1); if (G.state === 'map' && /^Digit[12]$/.test(e.code)) choosePlace(+e.code[5] - 1);
  if (G.state === 'title' && G.screen === 'select') { const id = HEROES[/^Digit\d$/.test(e.code) ? (+e.code[5] + 9) % 10 : e.code === 'Minus' ? 10 : e.code === 'Equal' ? 11 : -1]; if (id) chooseCard(id); }      // 1 to 9, 0, and the two keys next to it
});
addEventListener('keyup', e => { keys[e.code] = false; });
document.addEventListener('visibilitychange', () => { AU.sleep(document.hidden); if (document.hidden && ['intro', 'fight', 'advance', 'entrance'].includes(G.state)) setPaused(true); });      // another tab or app: pause and go quiet
addEventListener('blur', () => { for (const k in keys) keys[k] = false; });
// one press of an action, from a key or a controller button. Held actions are read separately, in readInput
function press(a, i) {
  if (NET.play && !NET.step) { netPress(a); return; }      // online: it goes into the next step, on both computers
  const q = players[i > 0 ? 1 : 0]; if (q && q !== P) { as(q, () => press(a, i)); return; }
  if (a === 'melee') { if (G.stop > 0) tapMQ = true; } else if (a === 'range') { if (G.stop > 0) tapRQ = true; }
  else if (a === 'jump') jumpQ = true; else if (a === 'special') specQ = true; else if (a === 'dash' && P && ['intro', 'fight', 'advance'].includes(G.state)) { P.dashQ = dashKeep(); P.dashDir = 0; }      // (0 = wherever he is heading, see dashTap. Block is only ever held, see readInput)
}
function setDevice(d) { if (device === d) return; device = d; document.body.classList.toggle('padon', d === 'pad'); if (d !== 'key') document.body.classList.toggle('nav', d === 'pad'); if (d !== 'touch') { tch.ax = tch.az = 0; } if (G && (G.screen === 'select' || G.tmenu)) showMoves(INFO.id); }
// ---- menus with the arrow keys or a controller: the highlight jumps to the nearest button in that direction
const ARROWS = { ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0] }, WAYS = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
const menuRoot = () => ['unlock', 'controls', 'movesPage', 'tmenu', 'pause', 'reward', 'meet', 'map', 'finish', 'vsend', 'book', 'wipe', 'offer', 'options', 'coop', 'versus', 'select', 'mode', 'online', 'multi', 'quit', 'title'].map(i => $(i)).find(e => e && !e.classList.contains('hidden')) || null;
const menuItems = root => [...root.querySelectorAll('button, .card, input')].filter(e => e.offsetParent && !e.disabled && !e.closest('.locked'));
// up and down never go to something that stands next to the highlight (a card and its own Normal / Variant are not next to each other), and up from a card goes straight to the card above
const beside = (cur, e, a, b) => { const c = cur.closest('.card'), k = e.closest('.card'); if (c && c === k) return false; if (cur === c && k && e !== k && b.bottom <= a.top + 2) return true; return Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > Math.min(a.bottom - a.top, b.bottom - b.top) * .5; };
function navMove(root, dx, dy) {
  if (root.id === 'book') { bookNav(dx, dy); return; }
  const all = menuItems(root), cur = document.activeElement; if (!all.length) return; if (!all.includes(cur)) { all[0].focus(); return; }
  if (dx && cur.type === 'range') { cur.value = +cur.value + dx * 5; cur.dispatchEvent(new Event('input')); return; }
  const box = e => (e.closest('.opt') && e.type === 'range' ? e.closest('.opt') : e).getBoundingClientRect(), a = box(cur), ax = (a.left + a.right) / 2, ay = (a.top + a.bottom) / 2; let best = null, bd = 1e9;
  const sk = e => !!e.closest('.sk'); for (const e of all) { if (e === cur || dx && sk(e) !== sk(cur)) continue; const b = box(e), bx = (b.left + b.right) / 2, by = (b.top + b.bottom) / 2, along = dx ? (bx - ax) * dx : (by - ay) * dy, gap = dx ? Math.max(0, b.top - a.bottom, a.top - b.bottom) : Math.max(0, b.left - a.right, a.left - b.right), side = dx ? Math.abs(by - ay) : Math.abs(bx - ax); if (along < 4 || dx && gap > 0 || dy && beside(cur, e, a, b)) continue; const d = along + gap * 3 + side * (gap ? .4 : .08) + all.indexOf(e) * .05; if (d < bd) { bd = d; best = e; } }
  if (best) { best.focus({ preventScroll: true }); best.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
}
const NAV = { root: null, since: 0, dir: '', rep: 0 };
function updPad(dt) {
  const r = IN.poll(), root = menuRoot(), tc = CP.on && root && TURNS.includes(root.id) ? ctlOf(turnOf()) : null, s = tc && tc.dev === 'pad' ? IN.slots[tc.slot] : IN.state, hit = i => s.hit.has(i);
  if (CP.on) { const gone = [0, 1].find(i => { const c = ctlOf(i); return c.dev === 'pad' && IN.slots[c.slot].lost; }); if (gone != null && ['intro', 'fight', 'advance', 'entrance'].includes(G.state)) { setPaused(true); $('pmTitle').textContent = 'Player ' + (gone + 1) + '\u2019s controller is gone'; } if (root && root.id === 'coop' && coopPads()) return; }
  if (r === 'lost' && device === 'pad') { if (['intro', 'fight', 'advance'].includes(G.state)) setPaused(true); setDevice('key'); }      // the controller ran flat or was unplugged: pause
  if (r === 'used' && device !== 'pad') { setDevice('pad'); NAV.root = null; AU.resume(); }      // (and the menu that is open gets its highlight)
  if (!$('loading').classList.contains('hidden')) { NAV.root = null; return; }
  if (root !== NAV.root) { NAV.root = root; NAV.since = 0; if (root && device === 'pad' && root.id !== 'controls') { const m = menuItems(root); if (!m.includes(document.activeElement) && m.length) (root.id === 'finish' || root.id === 'vsend' || root.id === 'versus' || root.id === 'unlock' || root.id === 'title' || root.id === 'mode' || root.id === 'multi' || root.id === 'quit' || root.id === 'online' || root.id === 'coop' ? m[0] : m.find(e => e.classList.contains('card')) || m[0]).focus(); } } NAV.since += dt;
  if (CP.on && !root) { for (let i = 0; i < 2; i++) { const c = ctlOf(i), q = c.dev === 'pad' && IN.slots[c.slot]; if (q && q.on) for (const [a] of IN.ACTIONS) if (IN.padHit(a, q)) { if (a === 'pause') togglePause(); else if (a === 'mute') toggleMute(); else press(a, i); } } return; }
  if (tc && tc.dev !== 'pad') return;      // it is the keyboard player's turn to choose
  if (!s.on) return; if (CT.wait) { capturePad(s); return; }
  if (!root) { for (const [a] of IN.ACTIONS) if (IN.padHit(a)) { if (a === 'pause') togglePause(); else if (a === 'mute') toggleMute(); else press(a); } return; }
  const x = Math.abs(s.ax) > .5 ? Math.sign(s.ax) : s.down.has(15) - s.down.has(14), y = Math.abs(s.az) > .5 ? Math.sign(s.az) : s.down.has(13) - s.down.has(12), d = y ? '0,' + y : x ? x + ',0' : '';
  if (d !== NAV.dir) { NAV.dir = d; NAV.rep = .38; if (d) navMove(root, ...d.split(',').map(Number)); } else if (d && (NAV.rep -= dt) <= 0) { NAV.rep = .11; navMove(root, ...d.split(',').map(Number)); }
  const after = ['reward', 'finish', 'vsend', 'unlock'].includes(root.id), wait = after ? .6 : tc ? .35 : .15;
  const ok = s.kind === 'nin' ? 1 : 0, back = 1 - ok, f = document.activeElement;
  if (NAV.since < wait) { if (after && hit(ok)) NAV.since = Math.min(NAV.since, wait - .35); return; }      // melee and OK are the same button: whoever is still hitting as the wave ends picks nothing until he stops for a moment
  if (hit(ok) && root.contains(f)) { if (f.type === 'range') return; f.click(); } else if (hit(back)) { if (root.id === 'controls') closeControls(); else escKey(); } else if (IN.padHit('pause') && root.id === 'pause') setPaused(false);
}
const NOPAD = { ax: 0, az: 0 };
function readInput() {      // what P is holding down
  if (P.ctl && P.ctl.dev === 'bot') return botInput(); if (P.ctl && P.ctl.dev === 'net') return netInput();
  const c = P.ctl, pad = c && c.dev === 'pad' ? IN.slots[c.slot] : null, on = !c ? a => IN.held(keys, a) || IN.padHeld(a) : pad ? a => IN.padHeld(a, pad) : a => IN.held(keys, a, c.set), p = c ? pad || NOPAD : IN.state;
  const ax = on('right') - on('left') + tch.ax + p.ax, az = on('down') - on('up') + tch.az + p.az;
  const tm = tapMQ, tr = tapRQ; tapMQ = tapRQ = false;
  return { ax: clamp(ax, -1, 1), az: clamp(az, -1, 1), melee: !!(on('melee') || tch.melee || tm), range: !!(on('range') || tch.range || tr), block: !!(on('block') || tch.block), special: !!(on('special') || tch.special) };
}
// ---- LOCAL MULTIPLAYER: who holds what. CP.mode 'kp' = keyboard and controller, 'pp' = two controllers, 'kk' = both on one keyboard. swap: the players change places
const CP = { on: false, mode: 'kp', swap: false, picks: [] }, TURNS = ['reward', 'select'];      // on TURNS screens only the player whose turn it is moves the highlight (the mouse always works)
function ctlOf(i) { const k = CP.swap ? 1 - i : i; return CP.mode === 'kk' ? { dev: 'key', set: k ? 'k2' : 'k1' } : CP.mode === 'pp' ? { dev: 'pad', slot: k } : k ? { dev: 'pad', slot: 0 } : { dev: 'key', set: 'solo' }; }
const turnOf = () => G.state === 'reward' ? G.picker ? G.picker.i : 0 : Math.min(1, CP.picks.length);
// which action a key is, and whose: { a: action, i: player }
function keyAct(code) {
  if (!CP.on) return { a: IN.actionOf(code), i: 0 };
  for (let i = 0; i < 2; i++) { const c = ctlOf(i), a = c.dev === 'key' && IN.actionOf(code, c.set); if (a) return { a, i }; }
  const a = IN.actionOf(code); return { a: a === 'pause' || a === 'mute' ? a : null, i: 0 };
}
function turnKey(e, menu) {      // choosing a fighter or a perk with the keys of the player whose turn it is; true = nothing else may use this key
  const c = ctlOf(turnOf()), sys = keyAct(e.code).a; if (sys === 'mute' || e.ctrlKey || e.metaKey) return false; if (sys || ARROWS[e.code] || /Enter$|^Space$/.test(e.code)) e.preventDefault(); if (c.dev !== 'key') return true;
  const a = IN.actionOf(e.code, c.set), d = WAYS[a], f = document.activeElement;
  if (d) { document.body.classList.add('nav'); navMove(menu, ...d); return true; }
  if (e.repeat || NAV.since < (menu.id === 'reward' ? .5 : .2)) return true;
  if (/^Digit\d$/.test(e.code)) return false;
  if ((a === 'melee' || a === 'jump' || e.code === 'Enter' || e.code === 'NumpadEnter') && f && menu.contains(f)) f.click(); return true;
}
function bindBtn(id, down, up) {
  const el = $(id);
  el.addEventListener('pointerdown', e => { e.preventDefault(); try { el.setPointerCapture(e.pointerId); } catch (x) {} el.classList.add('on'); AU.resume(); down(); });
  const end = () => { el.classList.remove('on'); if (up) up(); };
  ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(n => el.addEventListener(n, end));
}
function bindTouch() {
  bindBtn('btnJump', () => press('jump')); 
  const hold = (k) => { let tm = 0; return { down: () => { clearTimeout(tm); tch[k] = true; }, up: () => { clearTimeout(tm); tm = setTimeout(() => { tch[k] = false; }, 70); } }; };   // a very quick tap still lasts a few frames
  const hM = hold('melee'), hR = hold('range'), hB = hold('block'), hS = hold('special'); bindBtn('btnSpec', () => { press('special'); hS.down(); }, hS.up); bindBtn('btnBlock', hB.down, hB.up);
  bindBtn('btnMelee', () => { press('melee'); hM.down(); }, hM.up); bindBtn('btnRange', () => { press('range'); hR.down(); }, hR.up); bindBtn('btnGrab', () => { press('melee'); press('range'); hM.down(); hR.down(); }, () => { hM.up(); hR.up(); });      // (the gap between the two is both of them)
  const z = $('joyZone'), base = $('joyBase'), knob = $('joyKnob'); let pid = null, cx = 0, cy = 0;
  z.addEventListener('pointerdown', e => {
    e.preventDefault(); AU.resume(); pid = e.pointerId; try { z.setPointerCapture(pid); } catch (x) {}
    const r = z.getBoundingClientRect(); cx = e.clientX; cy = e.clientY; base.style.display = 'block'; base.style.left = (cx - r.left) + 'px'; base.style.top = (cy - r.top) + 'px'; knob.style.transform = '';
  });
  z.addEventListener('pointermove', e => {
    if (e.pointerId !== pid) return; const R = base.offsetWidth / 2; let dx = e.clientX - cx, dy = e.clientY - cy; const l = Math.hypot(dx, dy) || 1, k = Math.min(1, l / R);
    knob.style.transform = `translate(${dx / l * k * R}px,${dy / l * k * R}px)`; const m = k < 0.18 ? 0 : k; tch.ax = dx / l * m; tch.az = dy / l * m;
  });
  const end = e => { if (e.pointerId !== pid) return; pid = null; tch.ax = tch.az = 0; base.style.display = 'none'; };
  ['pointerup', 'pointercancel'].forEach(n => z.addEventListener(n, end));
}
addEventListener('pointerdown', e => { document.body.classList.remove('nav'); if (e.pointerType === 'touch') { setDevice('touch'); document.body.classList.add('touch'); updateLayout(); } }, { passive: true });
// Block browser zoom (iOS Safari ignores user-scalable=no): pinch gestures, multi-finger moves and double-tap zoom.
['gesturestart', 'gesturechange', 'gestureend'].forEach(n => document.addEventListener(n, e => e.preventDefault()));
document.addEventListener('touchmove', e => { if (!e.target || e.target.tagName !== 'INPUT' && !(PT && e.target.closest && e.target.closest('.ov'))) e.preventDefault(); }, { passive: false });
let lastTouchEnd = 0;
document.addEventListener('touchend', e => { const n = Date.now(); if (n - lastTouchEnd < 350 && !(e.target && e.target.closest && e.target.closest('button, input, .card'))) e.preventDefault(); lastTouchEnd = n; }, { passive: false });
document.addEventListener('dblclick', e => e.preventDefault());
document.addEventListener('contextmenu', e => e.preventDefault());
if ('ontouchstart' in window || navigator.maxTouchPoints > 0) document.body.classList.add('touch');
// Portrait phones: the 16:9 game sits at the top, the controls go in a panel below it (CSS: body.pt). Needs a touch device.
let PT = false;
function updateLayout() { const pt = document.body.classList.contains('touch') && window.innerHeight > window.innerWidth; PT = pt; document.body.classList.toggle('pt', pt); }
addEventListener('resize', updateLayout); addEventListener('orientationchange', () => setTimeout(updateLayout, 120)); updateLayout();

// ------------------------------------------------------------ state
let G = { state: 'title', screen: 'title', t: 0, clock: 0, paused: false, banner: null, flash: 0, rewardKind: null, offers: [], dev: false, oneHit: false, test: null, tmenu: false };      // dev = developer mode (Options > Cheat code: DEV). It lasts until the code is entered again or the game is closed
let players = [], me = null;      // everybody who is playing: one, or two in local multiplayer. P is the one the code is working on right now
let P = null, embers = [], enemies = [], shots = [], eshots = [], fx = [], zones = [], dogs = [], drops = [], aoes = [], allies = [], angels = [], vbats = [], phantoms = [];
let hazards = [];   // the bosses' marked ground attacks: sunbeams and fire pillars
let cam = { x: 0, shake: 0 }, stageIdx = 0, round = 0, R = null, stats = { kills: 0, stages: 0, time: 0 };
const SAVE = window.NBSave, store = { get: (k, d) => SAVE.get(k, '') || d, set: SAVE.set };   // small settings that survive a reload (js/save.js)
// TWO PLAYERS. Whatever belongs to one fighter (his shots, dogs, spells, embers, waiting button presses ...) sits in the variables above while he is `P`, and is put away in his own box while the other one is.
// So all the code about a fighter reads as if there were only one. as(q, fn) = run fn with q as P. each(fn) = once for every player
const newBox = () => ({ embers: [], shots: [], zones: [], dogs: [], aoes: [], allies: [], angels: [], vbats: [], phantoms: [], motes: [], jumpQ: false, specQ: false, tapMQ: false, tapRQ: false });
function hold(q) {
  if (me === q) return;
  if (G.vs) enemies = q ? q.rivals : [];      // (Versus: the only enemy anybody has is the other one)
  if (me) { const o = me.box; o.embers = embers; o.shots = shots; o.zones = zones; o.dogs = dogs; o.aoes = aoes; o.allies = allies; o.angels = angels; o.vbats = vbats; o.phantoms = phantoms; o.motes = motes; o.jumpQ = jumpQ; o.specQ = specQ; o.tapMQ = tapMQ; o.tapRQ = tapRQ; }
  me = q; if (q) ({ embers, shots, zones, dogs, aoes, allies, angels, vbats, phantoms, motes, jumpQ, specQ, tapMQ, tapRQ } = q.box);
}
function as(q, fn) { if (q === P && q === me) return fn(); const p = P, m = me; hold(q); P = q; try { return fn(); } finally { hold(m); P = p; } }
const duo = () => players.length > 1, each = fn => { if (!duo()) return fn(); for (const q of players) as(q, fn); }, standing = () => players.filter(q => !q.out && q.hp > 0), eachUp = fn => { if (!duo()) return fn(); for (const q of standing()) as(q, fn); };
const mateOf = q => G.vs && G.vs.meet ? vsFoe(q) : players.find(o => o !== q) || null, someUp = () => duo() && standing().length ? pick(standing()) : P;
// an enemy's blow lands on everybody it reaches: fn tries it on P and returns true if it hit. Ordinary enemies cannot see Juno while she is hidden
function strike(e, fn) { let n = fn() ? 1 : 0; if (duo() && !P.fake) { const p = P; for (const q of players) if (q !== p && !q.out && q.hp > 0 && !(gone(q) && !(e && e.boss)) && as(q, fn)) n++; } return n > 0; }
// whom an enemy goes for: the nearer one, but it does not change its mind all the time, and a crowd shares itself out. Bosses take turns between the two
function seek(e, dt) {
  const up = standing(); if (!up.length) return e.tgt || P; const see = e.boss ? up : up.filter(q => !gone(q)), pool = see.length ? see : up, free = e.flyer ? e.fs === 'hover' : e.state === 'move'; e.tgT = (e.tgT || 0) - dt;
  if (!e.tgt || free && (e.tgT <= 0 || !pool.includes(e.tgt))) {
    let b = null, bd = 1e9; for (const q of pool) { const d = Math.abs(q.x - e.x) + Math.abs(q.z - e.z) * 1.4 - (q === e.tgt ? 60 : 0) + (q.state === 'down' ? 170 : 0) + (e.boss ? rnd(0, 260) : 26 * enemies.filter(o => o !== e && !o.dead && o.tgt === q).length); if (d < bd) { bd = d; b = q; } }
    e.tgt = b; e.tgT = e.boss ? rnd(2.4, 4) : rnd(.8, 1.7);
  } return e.tgt;
}
const DF = () => G.test ? B.difficulty.normal : B.difficulty[G.diff] || B.difficulty.normal;
const ALONE = { enemyHp: 1, bossHp: 1, enemyDmg: 1, enemies: 1, spawnInterval: 1 }; let sKey = '', sVal = null;
const S = () => { const k = stageIdx + '/' + G.depth + (G.test ? 'normal' : G.diff) + players.length + (G.vs ? 'v' : ''); if (k !== sKey) { const st = B.stages[stageIdx], L = B.campaign.levels[G.test || G.vs ? 0 : G.depth || 0], u = st.tune, d = DF(), c = duo() ? G0.coop : ALONE, tough = G.test || G.vs && !G.vs.meet ? 1 : B.campaign.hp; sKey = k; sVal = Object.assign({}, st, { minionHp: L.minionHp * u.hp * d.enemyHp * c.enemyHp * tough, bossHp: L.bossHp * u.boss * d.bossHp * c.bossHp * tough, dmgMult: L.dmgMult * u.dmg * d.enemyDmg * c.enemyDmg, spawnInterval: st.spawnInterval * d.spawnInterval * c.spawnInterval, enemiesPerRound: L.crowd.map(n => Math.round(n * u.crowd * c.enemies)) }); } return sVal; };
function setBanner(a, b, dur) { G.banner = { a, b: b || '', t: 0, dur: dur || 2 }; }
const OWNCOL = new Set(['gore', 'gash', 'dropped', 'dropscythe', 'rag', 'shard', 'debris', 'flit', 'text']);      // what comes out of the enemy keeps its own colours
function addFx(kind, x, z, y, o) { fx.push(Object.assign({ kind, x, z, y, t: 0, delay: 0, dur: .3, hue: OWNCOL.has(kind) ? null : SH }, o || {})); }
const OLDFONT = '"Fight Old English","Palatino Linotype",Georgia,serif', SIZES = [12, 14, 17, 21, 28, 42, 64], FNT = {}, LETTERS = document.fonts && document.fonts.load ? Promise.all([document.fonts.load('20px "Fight Old English"'), ...[12, 14, 17, 21, 28, 42, 64].map(n => document.fonts.load(`20px "Night ${n}"`))]).catch(() => {}) : Promise.resolve();
// the letters of the game (tools/font/make.py) come in these heights only, so that everything matches: a size that lies between two of them takes the nearer one
const fnt = size => FNT[size] || (FNT[size] = (n => `${n}px "Night ${n}","Palatino Linotype",Georgia,serif`)(SIZES.reduce((a, b) => Math.abs(b / size - 1) + (b > size ? .03 : 0) < Math.abs(a / size - 1) + (a > size ? .03 : 0) ? b : a)));
function addText(x, z, y, txt, col, size, old) { if (!G0.showDamageNumbers && col !== '#6f6') return; fx.push({ kind: 'text', x: x + rnd(-8, 8), z, y, txt, col: SH && ['#ff9a3a', '#ffa040', '#ffb060', '#ffe27a', '#ff3b30'].includes(col) ? hueOf(col, SH) : col || '#fff', size: size || 17, t: 0, delay: 0, dur: old ? 1.3 : size ? 1 : .8, old }); }

// ------------------------------------------------------------ player
const SKINS = {}; try { Object.assign(SKINS, JSON.parse(store.get('skins', '{}'))); } catch (e) { /* nothing saved yet */ }      // which look the player has chosen for each fighter: 0 = normal, 1 = the variant
const canPick = id => isOpen(id) || VSM.on && VB.allOpen, isOpen = SAVE.open, skinOpen = SAVE.skin;      // unlocked?
const wears = id => SKINS[id] && skinOpen(id) ? 1 : 0;      // ... and which one he gets: the variant has to be unlocked
function makePlayer(id, i, cfg) {      // cfg = his numbers, if they are not the campaign's (Versus)
  const c = cfg || B.players[id];
  return { id, skin: wears(id), sk: new Set(), i: i || 0, box: newBox(), ctl: null, out: false, outT: 0, kills: 0, c, x: 140, z: 430, y: 0, vy: 0, face: 1, hp: c.maxHp, maxHp: c.maxHp, power: 0, powerMax: 100, ready: false, buff: 0, buffMax: 1, inv: 0, flash: 0, state: 'idle', t: 0, act: null, log: [],
    latch: null, up: { dmg: 0, hp: 0, regen: 0, taken: 1, energy: 0, gain: 0, specDur: 0, dogs: c.startDogs || 0, ammo: 0, cmd: 0 }, perks: new Set(), seen: new Set(), offer: null, passT: 0, shove: 0, leafT: 0, leafN: 0, leafMax: 1, bRaw: false, hitN: 0, skinUsed: 0, skinT: 0, decWait: 0, dec: null, pet: null, empT: -9, mirT: -9, sgT: -9, dreamT: -9, hamA: 0, riseT: 0, minors: {}, dashCd: 0, dashT: 0, spCd: 0, flNext: null, demN: 0, mageT: 0, magBy: null, pactT: 0, disT: 0, pools: [], lastSp: null, spK: 1, swK: 1, leafK: 1, moonX: 0, veilT: 0, dance: 0, danceAt: 0, danceBy: null, duel: null, gotBy: null, foes: 0, lackT: 0, dk: null, necroN: 0, ankhN: 0, relic: {}, tapDir: 0, tapT: 9, lastDir: 0, tapZ: 0, tapZT: 9, lastZ: 0, dashQ: 0, dashDir: 1, dashV: false, healAcc: 0, healT: 0, ammo: c.ammo, ammoMax: c.ammo, chainT: 0, nextHit: 0, mBuf: 0, mPrev: false, emptyT: 0, pull: null, auraT: 0, at: 0, moving: false, orbit: 0, spell: null, chillT: 0, webT: 0, chillMax: 1, sBuf: 0, sKind: 'smelee', rPrev: false, bPrev: false, upB: 0, spells: 0, shotN: 0, chillTicks: 0, chillAcc: 0, cmdCd: 0, hj: null, stoneT: 0, stoneCd: 0, dv: null, diveCd: 0, wetT: 0, blkT: -9, dtN: 0, kx: 0, kn: null, hidden: false, rBuf: 0, rode: false, rowN: 0, rowT: -9, flipT: 0, stunT: 0, hurtT: 0, held: false, w: SP[c.sprite || id].body[0], h: SP[c.sprite || id].body[1], ...skFresh() };
}
// SKILLS (js/skills.js): P.sk holds the ids of those he has chosen. sk(id) = the numbers of a skill if he has it, otherwise null. skN(id, k) = one of its numbers, 0 without it
const sk = id => P && P.sk && P.sk.has(id) ? B.skillOf[id] : null, skN = (id, k) => { const s = sk(id); return s ? s[k] : 0; };
function skFresh() {      // what his skills remember during a stage
  return { ripUp: false, ripCd: 0, skyJ: false, skyBy: null, star: false, tripN: 0, boltT: 0, stormT: 0, stormL: 9, trBy: null, chgN: 0, chgBy: null, freeSp: false, cheapSp: false, echo: null, wildT: 0, shield: 0, graceW: null, graceA: 0, graceT: 0, nightCd: 0, nightOn: false, nightX: 0, feastFree: false, feastT: 0, undT: 0, undUsed: false, lbT: 0, fanc: null, gogT: 0, stepT: 0, wrN: 0, sfBy: null };
}
const might = () => 1 + P.up.dmg + skN('lonewolf', 'dmg') + (P.wildT > 0 ? skN('callwild', 'dmg') : 0) + (P.boon === 'dmg' ? B.campaign.meets.boons.dmg.amount : 0);      // one damage bonus for everything he does: melee, ranged, Ultimate, perks and dogs
const BK = () => G.vs ? VB.block : G0.block, RC = () => G.vs ? VB.recover : G0.recover;      // the rules for blocking and for the recovery attack
const regenOf = q => q.c.energyRegen != null ? q.c.energyRegen : G0.energyRegen;
const goldSword = () => P.id === 'john' && P.buff > 0;      // John's sword is gold during his Ultimate
const swordOut = () => P.id === 'john' && G.state !== 'map' && shots.some(s => s.type === 'sword' && !s.vent && s.life > 0), bare = () => P.id === 'john' && !(P.act && P.act.mv === 'swordthrow') && (!!(P.act && P.act.fist) || swordOut());      // his sword is on its way: until it is back he has his fists and his crossbow (a punch that has begun stays one)
const goldGun = () => P.id === 'jane' && P.buff > 0;      // ... and Jane's rifle during hers (bright blue in her other look)
// what his skills make of a blow with his own weapon, of his speed with it, and of his speed in shooting
const bladeK = () => (1 + skN('blade', 'dmg') + skN('sharphoe', 'dmg') + skN('sharpclaws', 'dmg')) * (isWW() && sk('lonewolf') ? 1 + skN('alpha', 'lone') : 1) * (P.act && P.act.rip || 1) * (bare() ? P.c.fists.mult : 1), healK = () => 1 + skN('restore', 'heal');
const swiftK = air => 1 + skN('blade', 'speed') + skN('footwork', 'speed') + (air ? 0 : skN('quickhands', 'speed')) + (P.feastT > 0 ? skN('bloodfeast', 'speed') : 0), shotK = () => 1 + skN('quickload', 'speed') + skN('extmag', 'speed') + skN('rushed', 'speed') + (sk('bulletstorm') ? skN('bulletstorm', 'max') * P.stormT / skN('bulletstorm', 'ramp') : 0);
const NTH = n => n + (n === 2 ? 'nd' : n === 3 ? 'rd' : 'th');
const hasPerk = id => !!P && !!P.perks && P.perks.has(id), PN = () => B.perkNums;
const isWW = () => !!P && P.id === 'jaggy' && P.buff > 0;   // Jaggy's werewolf form
// JRACULA: thirst runs from 0 (full health) to 1 (his last point of health). craze(k) = what that makes of his claws, his speed and his step; 1 for everybody else
const thirst = () => P && P.id === 'jracula' ? P.undT > 0 ? 1 : clamp((P.maxHp - P.hp + skN('taste', 'hp') * P.foes) / (P.maxHp - 1), 0, 1) : 0, craze = k => { const q = P.c.thirst && P.c.thirst[k]; return q ? q[0] + (q[1] - q[0]) * Math.min(1, thirst() / P.c.thirst.full) : 1; };      // (Taste for Blood: every enemy on the screen counts as health he has lost)
const LOOKS = ['jracula', 'jracula_mad', 'jracula_wild'], mood = () => (q => q > 66 ? 2 : q > 33 ? 1 : 0)(Math.round(thirst() * 100)), sfx = q => q.skin ? '_v' : '', riding = () => !!P && P.id === 'jackson' && P.buff > 0 && P.state !== 'down' && !P.out && !(P.act && /getup|win|special/.test(P.act.type)), lookOf = () => (riding() ? 'jackson_ride' : P.id === 'jracula' ? LOOKS[mood()] : bare() ? 'john_free' : goldSword() ? 'john_gold' : goldGun() ? 'jane_gold' : P.anc ? 'jacques_free' : P.id) + sfx(P), faceOf = () => isWW() ? 'jaggy_ww' + sfx(P) : P.id === 'john' || P.id === 'jane' || P.id === 'jackson' || P.id === 'jacques' ? P.id + sfx(P) : lookOf();      // which set of pictures he is drawn from: calm up to 33% thirst, grinning up to 66%, a beast above that
const freeBlood = () => G.dev || !!(G.test && G.test.hp), bleed = v => { if (freeBlood() || v <= 0 || P.hp <= 1) return; P.hp = Math.max(1, P.hp - v); if (P.hp < 1.4) P.hp = 1; }, bleedShare = q => bleed(q * (P.hp - 1)), lowLife = () => { const Q = sk('nothinglose'); return !!Q && P.hp < P.maxHp * Q.below; }, clawCost = () => { if (!lowLife()) bleedShare(P.c.melee.hpCost || 0); };      // he pays with his own health, but never with the last point of it
const chainOf = () => P.c.chain || G0.chain, lastHit = h => h === chainOf().hits.length - 1, lastBlow = a => a.type === 'range' ? a.hit === P.c.range.hits.length - 1 : lastHit(a.hit);      // the melee combo: three hits, Juno has six of her own
const gone = q => q.hidden || q.veilT > 0;      // out of sight: Vanish, or Shadow Dance for a moment
const unseen = () => !!P && P.id === 'juno' && P.hidden;      // Juno's Ultimate: ordinary enemies have lost sight of her
// Runs fn with somebody else standing in as `P`. The enemy code only ever looks at P, so whoever stands in is who the enemy goes for: a decoy while Juno is hidden, another enemy for one that has been raised by the Necronomicon
function standIn(who, fn) { const real = P; P = who; try { fn(real); } finally { P = real; } }
// ENERGY: the Energy bar, counted in points. Everybody starts with room for 100; Energy Boost makes room for more. An Ultimate takes 100, a spell of Jones' 50, and Jones, Jerome, Jragon and Jracula pay for other attacks with it too
const ULT = 100, costOf = e => hasPerk('effic') ? e * (1 - PN().effic.reduce) : e, canPay = e => !e || G.dev || P.power >= costOf(e) - .001;      // (Energy efficiency makes everything cheaper, the Ultimate too)
const ultMode = () => P.buff > 0 && ['john', 'jane', 'jaggy', 'juno', 'jackson'].includes(P.id), spCost = k => ultMode() || P.freeSp || k === 'srange' && P.feastFree || k === 'smelee' && sk('onenight') ? 0 : (P.c[k].energy - skN('stormgaunt', 'less') - (k === 'srange' ? skN('heavynades', 'less') + skN('radiance', 'less') + skN('reelin', 'less') : skN('goggles', 'less'))) * (k === 'srange' ? 1 - skN('dragonbreath', 'cost') : 1), spAmmo = k => k === 'srange' && sk('pockets') ? 0 : P.c[k].ammo, rangeCost = d => d.energy ? Math.max(0, d.energy - skN('greatfire', 'less') - skN('conductor', 'less')) : 0;      // while an Ultimate that lasts is running, the Special attacks are free: it took all the energy there was
function pay(e) {
  if (canPay(e)) { if (!G.dev && e) { P.power = Math.max(0, P.power - costOf(e)); P.ready = P.power >= costOf(ULT) - .001; } return true; }
  if (P.emptyT <= 0) { P.emptyT = .5; P.lackT = .5; AU.sfx('empty'); addText(P.x, P.z, 84, 'Not enough energy', '#ffd24a'); } return false;
}
const gain = (v, flat) => { P.power = Math.min(P.powerMax, P.power + v * (flat ? 1 : 1 + P.up.gain)); };      // Lasting Power (and Energy Boost) make it come in faster; an energy crystal is always worth the same
function heal(v) {
  const q = v * healK(), a = Math.min(P.maxHp - P.hp, q); if (a > 0.4) { P.hp += a; addText(P.x, P.z, 70, '+' + Math.round(a), '#6f6'); }
  const Q = sk('grace'), m = Q ? Math.min(Q.max - P.shield, q - Math.max(0, a)) : 0; if (m > .4) { P.shield += m; P.graceA += m; addText(P.x, P.z, 84, '+' + Math.round(m), '#8fd0ff'); }      // Overflowing Grace: what is too much becomes a shield
}
function recalc() {
  const old = P.maxHp; P.maxHp = P.c.maxHp * (1 + P.up.hp + skN('lonewolf', 'hp') + skN('sharpclaws', 'hp')) * (1 - (P.up.lost || 0)) * (isWW() ? 1 + P.c.special.hpBonus : 1);
  if (P.maxHp > old) P.hp += P.maxHp - old; else P.hp = Math.min(P.hp, P.maxHp);   // werewolf bonus HP is added on transforming and simply capped when it wears off
  const oa = P.ammoMax; P.ammoMax = Math.round(P.c.ammo * (1 + P.up.ammo)) + skN('quickload', 'ammo') + skN('extmag', 'ammo') + skN('pockets', 'ammo'); P.ammo += P.ammoMax - oa;   // Jones: ammo is 0 and unused
  P.powerMax = 100 + P.up.energy; P.power = Math.min(P.power, P.powerMax);
}
function fixDogs() {      // how many run with him: Jaggy's wolves (none any more with Lone Wolf) and the dog from the road
  dogs = dogs.filter(d => !d.gh); const lone = sk('lonewolf'); P.up.dogs = (P.id === 'jaggy' && !lone ? P.c.startDogs + skN('wolf', 'n') + skN('endlesspack', 'n') : 0) + (P.perks.has('dog') ? 1 : 0); if (P.id === 'jaggy') { if (lone) dogs = dogs.filter(d => { if (!d.pet) addFx('poof', d.x, d.z, 6, { dur: .5, scale: PX * .4 }); return d.pet; }); else dogs.sort((a, b) => !!b.pet - !!a.pet); } dogs.length = Math.min(dogs.length, P.up.dogs);
}
function syncDogs() { while (dogs.filter(d => !d.gh).length < P.up.dogs) { const pet = P.id === 'jaggy' && P.perks.has('dog') && !dogs.some(d => d.pet), h = HEEL[dogs.length % HEEL.length]; dogs.push({ x: P.x + h[0], z: clamp(P.z + h[1], ZMIN, ZMAX), face: P.face, t: Math.random(), hold: 0, look: 0, wt: 0, wx: 0, wz: 0, v: 0, pet }); } }      // (pet: Jaggy's one real dog, from the Alpha Wolf)

// Track actual displacement without adding audio state to network snapshots.
const strides = new WeakMap();
let nextCrowdStep = 0, nextCrackle = 0;
function movementSound(actor, fighter) {
  const last = strides.get(actor);
  const stride = last || { distance: 0 };
  const distance = last ? Math.hypot(actor.x - last.x, actor.z - last.z) : 0;
  stride.x = actor.x; stride.z = actor.z;
  strides.set(actor, stride);
  if (!actor.moving || actor.dead || actor.hidden || actor.held || distance > 28 ||
      (actor.y > 0 && !actor.flyer) || (!fighter && !actor.inView)) {
    stride.distance = 0;
    return;
  }
  stride.distance += distance;
  if (stride.distance < (fighter ? 48 : 58)) return;
  stride.distance = 0;
  if (fighter) {
    if (actor.id !== 'jackson' || actor.buff <= 0) AU.sfx('step', actor.id === 'juno' ? 1.22 : 1, .33);
    return;
  }
  if (G.clock < nextCrowdStep && nextCrowdStep - G.clock < 1) return;
  nextCrowdStep = G.clock + .17;
  const cue = actor.flyer ? 'wingbeat' : /^slime/.test(actor.type) ? 'squelch' :
    /spider|scarabs/.test(actor.type) ? 'skitter' : actor.type === 'ghost' ? 'swoop' : 'step';
  AU.sfx(cue, actor.boss ? .68 : .88, actor.boss ? .35 : .17);
}
function updPlayer(dt, canAct) {
  if (P.out) { P.outT += dt; P.flash -= dt; P.ouch -= dt; if (P.y > 0 || P.vy) { P.vy -= G0.gravity * dt; P.y += P.vy * dt; if (P.y <= 0) { P.y = 0; P.vy = 0; } } P.x = Math.max(P.x, cam.x - 60); return; }      // fallen: lies there until his partner has won the wave
  const c = P.c; P.at += dt; P.calmT = (P.calmT || 0) + dt; P.inv -= dt; P.flash -= dt; P.ouch -= dt; P.emptyT -= dt; P.lackT -= dt; if (P.sk.size) skTick(dt); if (sk('taste')) P.foes = enemies.reduce((n, e) => n + (!e.dead && !(e.spawnT > 0) && !e.isBat && e.x > cam.x - 10 && e.x < cam.x + W + 10 ? 1 : 0), 0);
  if (P.cmdCd > 0) P.cmdCd -= dt; if (P.chainT > 0) P.chainT -= dt; if (P.mBuf > 0) P.mBuf -= dt; if (P.rBuf > 0) P.rBuf -= dt; if (P.id === 'jackson') updHorse(dt);
  if (P.buff > 0) { P.buff -= dt; if (P.buff <= 0) { P.spell = null; P.moonX = 0; if (P.id === 'juno') reappear(); else if (P.id === 'jacques') ; else if (P.id !== 'jackson') addFx('poof', P.x, P.z, 0, { dur: .5 }); if (P.id === 'jaggy') recalc(); } }
  if (P.veilT > 0) { P.veilT -= dt; if (P.veilT <= 0) { if (P.nightOn) { P.nightOn = false; P.nightCd = skN('onenight', 'wait'); } if (!P.hidden) for (const e of enemies) e.dcy = null; } } if (P.mageT > 0) { P.mageT -= dt; if (Math.random() < dt * 12) addFx('glint', P.x + P.face * rnd(8, 26), P.z - 1, P.y + rnd(6, 40), { dur: rnd(.2, .4), vx: 0, vy: rnd(20, 70), cold: true }); } if (P.pactT > 0) { P.pactT -= dt; if (Math.random() < dt * 14) addFx('gore', P.x + rnd(-18, 18), P.z - 1, P.y + rnd(4, 30), { dur: rnd(.3, .5), vx: 0, vy: rnd(60, 130), s: 3 }); } if (P.pools.length) updPools(dt); if (sk('discharge') && G.state === 'fight' && P.state !== 'down' && P.hp > 0 && (P.disT += dt) >= skN('discharge', 'every')) { P.disT = 0; discharge(); } if (P.dance > 0 && Math.random() < dt * 14) addFx('glint', P.x + rnd(-18, 18), P.z - 1, P.y + rnd(8, 44), { dur: rnd(.2, .4), vx: 0, vy: rnd(20, 70) });
  if (P.chillT > 0) P.chillT -= dt; if (P.leafT > 0) { P.leafT -= dt; if ((P.leafN -= dt) <= 0) { P.leafN = P.c.spells.nature.tick; if (G.state === 'fight' || G.state === 'advance' || G.state === 'intro') leafCut(); } } if (P.passT > 0) P.passT -= dt; if (P.webT > 0) P.webT -= dt;
  if (isWW() && P.hp > 0 && G.state !== 'dying') P.hp = Math.min(P.maxHp, P.hp + P.maxHp * P.c.special.regenPct * dt);   // werewolf: passive regeneration
  if (P.chillTicks > 0) { P.chillAcc += dt; if (P.chillAcc >= 1) { P.chillAcc -= 1; P.chillTicks--; if (G.state === 'fight' || G.state === 'advance' || G.state === 'intro') chillTick(); } }
  if (P.dashCd > 0) P.dashCd -= dt; if (P.spCd > 0) P.spCd -= dt; if (P.id === 'jasper' && !P.flNext) P.flNext = pick(Object.keys(P.c.flasks)); if (P.y === 0) { P.jumps = 0; P.skyJ = false; }
  const rdy = G.dev || P.power >= costOf(ULT) - 0.001; if (rdy && !P.ready && P.id !== 'jones') AU.sfx('ready'); P.ready = rdy; if (P.id === 'jones') { const n = spellsLeft(); if (n > P.spells) AU.sfx('ready', n > 1 ? 1.12 : 1); P.spells = n; }
  if (P.y > 0 || P.vy !== 0) { P.vy -= G0.gravity * dt; P.y += P.vy * dt; if (P.y <= 0) { P.y = 0; P.vy = 0; if (P.star) starCrash(); } }
  if (P.leap && (P.y === 0 && P.vy <= 0 || P.state === 'down' || P.pull || P.latch)) endLeap();
  if (P.state === 'down') {
    P.t += dt; if (P.fly) vsFly(dt); else if (Math.abs(P.kx) > 200) { P.x = clamp(P.x + P.kx * dt, cam.x + 26, cam.x + W - 26); P.kx *= Math.pow(.0008, dt); }      // (blown off his feet: he slides on)
    if (G.state === 'dying' || G.vs && P.hp <= 0) { P.t = Math.min(P.t, 0.5); return; }
    if (P.riseT > 0) { stoneRise(dt); return; } if (riseUp(dt, canAct)) return;
    if (P.t >= (G.vs ? VB.down.time : G0.knockdownTime)) { P.state = 'idle'; P.t = 0; P.inv = G.vs ? VB.down.wake : 0.3; if (G.vs) P.wakeT = P.inv; } return;
  }
  if (G.vs && (P.held || P.stunT > 0)) { vsHeld(dt); return; }
  if (updAfflicted(dt)) return;
  const I = readInput(), tapR = I.range && !P.rPrev, tapB = I.block && !P.bRaw, guard = I.block && P.y === 0 && canAct; P.rPrev = I.range; P.bRaw = I.block; P.drink = I.range ? .09 : Math.max(0, (P.drink || 0) - dt);      // (Jracula drinks for as long as the button is held)
  const minX = cam.x + 26, maxX = cam.x + W - 26, mg = P.id === 'jane' && P.buff > 0, again = canAct && !P.act && P.y === 0 && (guard || I.melee && !P.kn || P.mBuf > 0 || I.range && !(P.id === 'jaggy' ? !G.dev && P.cmdCd > 0 || !cmdTarget() : c.range.hp ? !canBleed(c.range.hp) : c.range.energy ? !canPay(rangeCost(c.range)) : !G.dev && c.ammo > 0 && !mg && P.ammo < 1)),   // the next blow starts this very frame
    rooted = P.y === 0 && P.state !== 'down' && (again || P.act && P.act.type !== 'dash'), sp = c.moveSpeed * (rooted ? mg && (!P.act || P.act.type === 'range') && !I.melee ? c.special.moveFactor : 0 : P.act ? c.airMove || G0.airAttackMove : 1) * (isWW() || unseen() || riding() ? c.special.moveMult : 1) * craze('move') * (hasPerk('boots') ? 1 + PN().boots.speedBonus : 1) * frenzyK() * rainF() * (P.webT > 0 ? .5 : 1) * (P.slT > 0 ? P.slK : 1) * (G.vs ? vsSlow() : 1);
  if (P.kx) { P.x = clamp(P.x + P.kx * dt, minX, maxX); P.kx *= Math.pow(.0008, dt); if (Math.abs(P.kx) < 10) P.kx = 0; }   // the small shove from being hit
  if (updDive(dt)) { jumpQ = false; return; } if (jumpQ && I.block && canAct && P.y === 0 && hasPerk('lurkfeet') && !(P.stoneT > 0) && (!P.act || P.act.type === 'block')) { jumpQ = false; if (!(P.diveCd > 0)) { lurkDive(); return; } AU.sfx('squelch', 1.6, .4); }
  updStone(dt, tapB, canAct); dashTap(I.ax, I.az, dt, canAct && !(P.stoneT > 0), guard, minX, maxX);
  movementSound(P, true);
  P.moving = !!(I.ax || I.az) && sp > 0;   // on the ground an attack plants his feet: no sliding
  if (I.melee && !P.mPrev && !guard && P.act && (P.act.type === 'melee' || c.range.hits && P.act.type === 'range') && !P.act.air) P.mBuf = P.act.dur - P.act.t + chainOf().buffer;   // a tap during a swing is remembered, so the next hit of the chain follows on without a gap
  if (c.range.hits && tapR && !guard && P.act && !P.act.air && /melee|range/.test(P.act.type)) { P.rBuf = P.act.dur - P.act.t + chainOf().buffer; P.mBuf = 0; }      // (Jackson's lasso is a combo too)
  if (!I.range) P.kHold = false; const tapM = I.melee && !P.mPrev; P.mPrev = I.melee; const both = bothTap(tapM, tapR); if (P.dashT > 0) P.dashT -= dt;
  if (P.kn) updKunai(dt, minX, maxX); if (P.flipT > 0) P.flipT -= dt; if (P.flapT > 0) P.flapT -= dt;
  if (P.kn && tapM && canAct && (!P.act || P.act.type === 'block' || P.act.type === 'dash' || P.act.type === 'range' || P.act.type === 'combo' && P.act.fired)) blinkTo(minX, maxX);      // her kunai is out there: melee takes her to it
  else if (tapM && canAct && P.act && P.act.type === 'dash' && !P.kn) P.act.strike = true;      // melee during a dash (or just after it): the dash ends in an attack
  if (P.id === 'jracula' && P.moving) P.at += dt * (craze('move') - 1) * .7; afterImages(dt); shades(dt);
  P.gunWalk = P.moving && rooted; P.aimT = mg && I.range && !I.melee && P.state !== 'down' ? .14 : Math.max(0, (P.aimT || 0) - dt);   // machine gun: she keeps it at her shoulder for as long as the button is held
  const [wx, wz] = P.leap ? leapStep(I, dt) : walk(I.ax * sp * dt, I.az * sp * .75 * dt, dt); P.x = clamp(P.x + wx, minX, maxX); P.z = clamp(P.z + wz, ZMIN, ZMAX);
  if (P.pull) {
    const pl = P.pull, o = pl.e; pl.t += dt;
    if (!o || o.dead || pl.t > pl.dur || Math.abs(o.x - P.x) < (pl.stop || 46) && !pl.keep) P.pull = null; else if (Math.abs(o.x - P.x) < (pl.stop || 46)) P.moving = false;
    else { P.x = clamp(P.x + sgn(o.x - P.x) * pl.speed * dt, minX, maxX); P.z = clamp(P.z + clamp(o.z - P.z, -1, 1) * 160 * dt, ZMIN, ZMAX); if (!P.act) P.face = sgn(o.x - P.x); }
  }
  if ((!P.act || P.act.type === 'block' && !(P.act.lock > 0)) && Math.abs(I.ax) > 0.15 && !P.leap) P.face = sgn(I.ax);      // (behind his guard he can still turn round)
  if (guard && P.act && P.act.type === 'block' && !(P.act.lock > 0)) blockGrab(I);
  const doJump = () => { P.vy = c.jumpVelocity * (isWW() ? c.special.jumpMult : 1); AU.sfx('jump', 1, .6); };
  if (jumpQ && canAct && canLeap()) { jumpQ = false; startLeap(I, sp / (P.act ? c.airMove || G0.airAttackMove : 1)); }
  if (jumpQ) {
    if (G.vs && canAct) vsAfter(); jumpQ = false;
    if (canAct && P.skyJ && P.y > 0 && P.act && P.act.air && P.act.fired && P.act.type === 'melee') P.act = null;      // (Skyward: he jumps straight out of the blow that hit)
    if (canAct && !P.act) {
      if (P.y === 0) doJump();
      else if (P.skyJ || (P.jumps || 0) < (hasPerk('boots') || wingOf() ? 1 : 0) + (P.c.doubleJump ? 1 : 0)) airJump();
    }
  }
  if (P.id === 'jones') aimSpell(I, canAct, tapM, tapR, tapB); else if (specQ && canAct && (!P.act || P.act.type === 'block') && P.ready && P.buff <= 0 && !(P.stoneT > 0)) startSpecial(); specQ = false;
  if (!canAct) return;
  // SPECIAL ATTACKS: melee or ranged while the Block button is held. Pressed during a blow they wait for the blow to land and cut the rest of it short
  const A0 = P.act; if (guard && !P.bPrev && A0 && !A0.fired && !A0.air && !A0.hit && A0.t < .07 && (A0.type === 'melee' && !P.kn || A0.type === 'range')) { if (!G.dev) { P.ammo += A0.spent || 0; P.power = Math.min(P.powerMax, P.power + (A0.paid || 0)); } P.sBuf = .4; P.sKind = A0.type === 'melee' ? 'smelee' : 'srange'; P.act = null; }      // both buttons at once, but the other one was a moment faster
  P.bPrev = guard;
  if (guard && !(P.stoneT > 0) && (!P.act || /block|melee|range|getup/.test(P.act.type))) { if (tapM && !P.kn) { P.sBuf = .4; P.sKind = 'smelee'; } else if (tapR) { P.sBuf = .4; P.sKind = 'srange'; } }
  if (P.id === 'jacques') updAnchorAct();
  const done = P.act && P.act.fired && !P.act.air && !P.act.anchor && (P.act.type === 'melee' || P.act.type === 'range');
  if (P.sBuf > 0) { P.sBuf -= dt; if (P.y === 0 && !(P.spCd > 0) && (!P.act || P.act.type === 'block' || done)) { P.sBuf = 0; if (!(P.kn && P.sKind === 'smelee')) trySpecial(P.sKind); } }
  if (both && !guard && !I.special) wantGrab(); if (P.gBuf > 0) { P.gBuf -= dt; if (P.y === 0 && (!P.act || done)) startGrab(); }
  if (guard && (!P.act || done && P.act.t >= P.act.dur * .75)) startBlock();
  if (P.act) {
    const a = P.act; a.t += dt;
    if (a.mv === 'flame') { const q = P.c.srange.steer * dt, w = Math.sign(I.az || 0); a.tilt = a.tilt || 0; a.tilt += clamp(w - a.tilt, -q, q); }      // up and down turn the jet a little, -1 to 1
    if (a.mv === 'flame') a.out = I.ax ? (a.out || 0) + dt : 0;
    if (a.mv === 'flame' && a.out >= P.c.srange.leaveHold || a.mv === 'bang' && a.t > P.c.smelee.free && (I.ax || I.az || I.melee || I.range)) { P.act = null; return; }   // left or right, held long enough, stops the flamethrower early
    if (a.type === 'block') { a.hitT -= dt; a.lock -= dt; if (!guard && !(a.lock > 0)) P.act = null; }
    else if (a.type === 'getup') updGetup(a);
    else if (a.type === 'grab') updGrab(a, I, dt, tapM && !both, minX, maxX);
    else if (a.type === 'combo') updCombo(a, dt);
    else if (a.type === 'dash') updDash(a, minX, maxX);
    else if (a.type === 'dashatk') updDashAttack(a);
    else {
      if ((a.type === 'melee' || c.range.hits && a.type === 'range') && !a.air) {
        const q = a.t / a.dur, hq = a.at;      // he steps into every blow by himself, landing the step as the weapon connects
        if (!a.fired && q < hq * .5 && Math.abs(I.ax) > .15) P.face = sgn(I.ax);      // each blow of the chain can go either way: the direction held as it starts decides, right up to the middle of the wind-up
        if (a.al) P.z = clamp(P.z + a.al * Math.max(0, Math.min(dt, hq * a.dur - a.t + dt)) / (hq * a.dur), ZMIN, ZMAX);
        if (q > hq * .4 && q < hq * 1.05) { const st = Math.min(dt, (hq * 1.05 - q) * a.dur); P.x = clamp(P.x + P.face * a.lunge / (hq * .65 * a.dur) * st, minX, maxX); }
      }
      if (!a.fired && a.t >= a.dur * a.at) { a.fired = true; if (a.type === 'melee') doMelee(); else if (a.type === 'range') doRange(); else if (a.type === 'cast' || a.type === 'slam') doSpell(a.spell); else if (a.type === 'special') { if (P.id === 'juno') vanish(); else if (P.id === 'jracula') swarm(); else if (P.id === 'jacques') unmoor(); else if (P.id === 'jupiter') wrath(); else if (P.id === 'jackson') mountUp(); else jragonSlam(); } else if (a.type === 'blink') blinkSlash(); }
      if (a.box) updBox(a); if (c.range.hits && a.fired && !a.air && a.t > a.dur * .76 && (a.type === 'melee' ? P.rBuf > 0 : a.type === 'range' && P.mBuf > 0)) a.t = a.dur;      // (the other weapon is already on its way)
      if (a.leap) leapLand(a);
      if (a.t >= a.dur) { if (a.type === 'melee' && !a.air) P.chainT = lastHit(a.hit) ? 0 : chainOf().window; else if (a.type === 'range' && !a.air && c.range.hits) { P.nextHit = a.hit + 1; P.chainT = lastBlow(a) ? 0 : chainOf().window; } else if (a.type === 'blink') { P.nextHit = 1; P.chainT = chainOf().window; } P.act = null; }
    }
  } else if (guard || G.vs && P.vy > 0 && P.y === 0) return;      // (Versus: he is just jumping off, so this is no blow from the ground any more)
  else if (P.kn) { P.mBuf = 0; if (I.range && !P.kHold) startAct('range'); }      // empty-handed: she can still throw stars
  else if (tapM && P.dashT > 0 && P.y === 0) startDashAttack(minX, maxX);
  else if (P.rBuf > 0) { P.rBuf = 0; startAct('range'); }
  else if (I.melee || P.mBuf > 0) { P.mBuf = 0; startAct('melee'); } else if (I.range) startAct('range');
}
// ---- BLOCK. Everything that comes from the front loses most of its force, nothing from behind does
function startBlock() { P.act = { type: 'block', t: 0, dur: 1e9, at: 2, fired: true, hitT: 0, lock: 0 }; P.mBuf = 0; P.kx = 0; }
const guarding = x => !!P && !P.fake && P.state !== 'down' && !!P.act && P.act.type === 'block' && (x == null || (x - P.x) * P.face > -8);
// SPIRIT GUARD: every 5th blow that would have reached him meets one of the shields instead
function spiritBlock() {
  P.hitN = 0; P.sgT = G.clock; AU.sfx('spiritGuard'); addFx('ring', P.x, P.z, 40, { dur: .36, col: '110,190,255', r: 96 }); for (let k = 0; k < 14; k++) { const q = rnd(0, 6.28); addFx('glint', P.x + Math.cos(q) * 44, P.z + 2, P.y + 48 + Math.sin(q) * 30, { dur: rnd(.2, .45), vx: Math.cos(q) * rnd(40, 170), vy: Math.sin(q) * rnd(40, 170), cold: true }); } dreamStare();
}
// EYES OF THE DREAMER: whoever stands in front of him when a blow is blocked is stared down. Not bosses
function dreamStare() {
  if (!hasPerk('dream')) return; const N = PN().dream, f = P.face; if (G.clock - P.dreamT > .5) { P.dreamT = G.clock; AU.sfx('dreamer'); }
  for (const e of enemies) { if (e.dead || e.boss || e.isBat || e.spawnT > 0 || e.air || e.cut || e.held) continue; const dx = (e.x - P.x) * f; if (dx < -10 || dx > N.range || Math.abs(e.z - P.z) > N.depth) continue; if (e.state === 'latch') for (const q of players) if (q.latch === e) as(q, () => detach(e)); daze(e, N.stun); }
}
// PHILOSOPHER'S STONE: he falls, the stone bursts, and he gets up again with half his health. Once
function stoneSave() {
  P.perks.delete('stone'); const N = PN().stone; if (P.latch) detach(P.latch); if (P.act && P.act.prey) letGo(P.act.prey);
  Object.assign(P, { hp: P.maxHp * N.hp, state: 'down', t: 0, act: null, pull: null, log: [], kx: 0, mBuf: 0, sBuf: 0, upB: 0, riseT: N.time, inv: N.time + N.guard, vy: Math.max(P.vy, 160) }); AU.sfx('fall'); AU.sfx('stoneHum'); cam.shake = Math.max(cam.shake, 8);
}
function stoneRise(dt) {
  const N = PN().stone, o = P.riseT; P.riseT -= dt; P.t = Math.min(P.t, P.riseT > N.burst - .16 ? .5 : .74); P.inv = Math.max(P.inv, P.riseT + N.guard); if (P.riseT > N.burst && Math.random() < dt * 40) { const q = rnd(0, 6.28), d = rnd(50, 110); addFx('redmote', P.x + Math.cos(q) * d, P.z + 1, 60 + Math.sin(q) * d * .6, { dur: .35, vx: -Math.cos(q) * d * 2.8, vy: -Math.sin(q) * d * 1.7 }); }
  if (o > N.burst && P.riseT <= N.burst) {
    P.redT = G.clock; AU.sfx('stoneBurst'); hitStop('finisher'); cam.shake = Math.max(cam.shake, 16); setBanner('The stone breaks', P.c.name + ' lives again', 1.8); for (let k = 0; k < 3; k++) addFx('ring', P.x, P.z, 40, { dur: .5 + k * .16, col: k === 1 ? '255,190,190' : '255,40,60', r: 150 + k * 90, delay: k * .06 }); addFx('stoneburst', P.x, P.z + 3, 60, { dur: .8 });
    for (let k = 0; k < 18; k++) { const q = k / 18 * 6.28 + rnd(-.15, .15), v = rnd(120, 380); addFx('redshard', P.x, P.z + 3, 66, { dur: rnd(.6, 1.1), vx: Math.cos(q) * v, vy: Math.sin(q) * v * .8 + 110, k: k % 6, s: rnd(.8, 1.5) }); } for (let k = 0; k < 26; k++) addFx('redmote', P.x + rnd(-10, 10), P.z + 2, 60 + rnd(-10, 10), { dur: rnd(.4, 1), vx: rnd(-260, 260), vy: rnd(-90, 300) });
  }
  if (P.riseT <= 0) { P.riseT = 0; P.state = 'idle'; P.t = 0; P.nextHit = 0; P.chainT = 0; }
}
// ---- GETTING IN EACH OTHER'S WAY. Nobody walks straight through anybody else. Whoever keeps pushing for a moment slips past; a dash, a jump, Juno's Ultimate and the Phantom shroud ignore everybody
const BODY = () => G0.body, solid = e => !e.dead && !(e.spawnT > 0) && !e.air && !e.cut && !e.held && !e.flyer && !e.isBat && !e.lau && !(e.fell > 0) && !e.d.loose && !e.d.noBody && e.y < 14 && !/leap|latch|slam|p2/.test(e.state);
const slips = q => q.out || q.state === 'down' || q.y > 14 || q.passT > 0 || !!q.act && /dash|blink|combo|getup|grab/.test(q.act.type) || (q.id === 'juno' || q.id === 'jackson') && q.buff > 0 || q.perks.has('shroud');      // nothing holds this fighter up at the moment, and he pushes nobody
function walk(mx, mz, dt) {
  if (!mx && !mz || slips(P)) { if (P.passT > 0 && P.passT < .1 && inBody()) P.passT = .1; P.shove = Math.max(0, P.shove - 2 * dt); return [mx, mz]; }
  const C = BODY(); let hit = false; const test = b => {
    const rx = (P.w + b.w) * C.x, rz = C.z, dx = (b.x - P.x) / rx, dz = (b.z - P.z) / rz, ax = (b.x - P.x - mx) / rx, az = (b.z - P.z - mz) / rz; if (mx * dx > 0 && ax * ax + dz * dz < 1) { mx = 0; hit = true; } if (mz * dz > 0 && dx * dx + az * az < 1) { mz = 0; hit = true; }
  };
  if (!G.vs) for (const e of enemies) if (Math.abs(e.x - P.x) < 120 && solid(e)) test(e); if (players.length > 1) { const o = mateOf(P); if (!slips(o)) test(o); }
  if (hit) { P.shove += dt; if (P.shove >= C.hold) { P.shove = 0; P.passT = C.pass; } } else P.shove = Math.max(0, P.shove - 2 * dt); return [mx, mz];
}
const inBody = () => { const C = BODY(), on = b => { const dx = (b.x - P.x) / ((P.w + b.w) * C.x), dz = (b.z - P.z) / C.z; return dx * dx + dz * dz < 1; }; return !G.vs && enemies.some(e => solid(e) && on(e)) || players.length > 1 && !mateOf(P).out && on(mateOf(P)); };
function updBodies(dt) {      // enemies that stand inside each other, or inside a fighter, drift apart. A boss gives way to nobody
  const C = BODY(), L = enemies.filter(solid), F = players.filter(q => !slips(q)), part = (a, b, ka, kb) => {
    const rx = (a.w + b.w) * C.x, dx = (a.x - b.x) / rx, dz = (a.z - b.z) / C.z, u = dx * dx + dz * dz; if (u >= 1) return; const n = Math.sqrt(u), p = (1 - n) * C.push * dt, ux = n > .02 ? dx / n : ka ? 1 : -1, uz = n > .02 ? dz / n : .6, mv = (e, k) => { if (!k) return; e.x += ux * p * k; e.z = clamp(e.z + uz * p * .6 * k, ZMIN, ZMAX); }; mv(a, ka); mv(b, -kb);
  }, give = e => e.boss ? 0 : e.state === 'swing' || e.state === 'wind' ? .35 : 1;
  const N_ = enemies.filter(e => e.d.noBody && !e.flyer && !e.dead && !(e.spawnT > 0) && !e.held && !(e.fell > 0)); for (let i = 0; i < N_.length; i++) for (let j = i + 1; j < N_.length; j++) part(N_[i], N_[j], give(N_[i]), give(N_[j]));      // (the spectral soldiers: nobody bumps into them, but they do not all stand in one place)
  for (let i = 0; i < L.length; i++) { const a = L[i]; for (let j = i + 1; j < L.length; j++) part(a, L[j], give(a), give(L[j])); for (const q of F) part(a, q, give(a), 0); }
}
function blockGrab(I) {      // behind his guard left or right is a grab that way. Only a press that comes after the guard went up counts, or at the same moment
  const a = P.act, X = Math.abs(I.ax), Z = Math.abs(I.az), d = Math.max(X, Z) < .55 ? '' : X >= Z ? I.ax < 0 ? 'l' : 'r' : I.az < 0 ? 'u' : 'd', side = d === 'l' || d === 'r'; if (a.d == null) { a.d = d; if (!side || P.tapT > G0.grab.together) return; } else if (d === a.d) return; a.d = d; if (!side || P.pull) return;
  P.gBuf = 0; wantGrab(); if (P.gBuf > 0) { P.act = null; P.face = d === 'l' ? -1 : 1; }
}
function guardHit(x, strong, src) {      // something has just hit his guard
  const a = P.act, f = P.face, y = P.y + 50, gx = P.x + f * 32; a.hitT = .2; dreamStare(); if (sk('riposte') && !P.ripUp && !(P.ripCd > 0)) { P.ripUp = true; AU.sfx('ready', 1.2, .8); addText(P.x, P.z, P.h + 26, 'RIPOSTE', '#ffd24a', 17); addFx('ring', P.x, P.z, 40, { dur: .35, col: '255,210,74', r: 80 }); } if (G.vs) a.lock = BK().hold; AU.sfx(GUARDS[P.id] || 'guard', strong ? .8 : 1); if (strong) cam.shake = Math.max(cam.shake, 4);
  addFx('guard', gx, P.z + 1, y, { dur: strong ? .3 : .22, face: f, s: strong ? 1.3 : 1 }); for (let k = 0; k < (strong ? 9 : 5); k++) addFx('glint', gx, P.z + 2, y + rnd(-14, 14), { dur: rnd(.14, .32), vx: f * rnd(20, 200), vy: rnd(-60, 190), cold: true });
}
function arm(a) {      // Riposte and Thunder Step: the blow he starts now is the strong one. a = his new act
  if (bare()) return 1;
  const k = P.ripUp && sk('riposte') ? skN('riposte', 'mult') : P.stepT > 0 && sk('thunderstep') ? skN('thunderstep', 'mult') : 1; if (k === 1) return 1; P.ripUp = false; P.stepT = 0; a.rip = k; AU.sfx('crit', 1.1, .7); return k;
}
const GUARDS = { jasper: 'guardSoft', jaggy: 'guardSoft', jracula: 'guardSoft', jerome: 'guardSoft' };      // the ones who stop a blow with something that does not ring
// ---- GRAB: melee and ranged together, or left or right behind the guard (blockGrab). A short reach with the free hand. Whoever he gets hold of can be struck with the knee (melee) and is thrown wherever a direction points; left alone he tears himself loose. Everybody can do it and it costs nothing.
// a.ph: 'reach' (the hand goes out, and comes back empty), 'hold', 'hit' (the knee), 'throw', 'off' (torn loose). The numbers are global.grab in js/balance.js and `grab` in js/versus.js
const GRB = () => G.vs ? VB.grab : G0.grab, CARRY = [[16, 8], [-6, 46], [-2, 62], [32, 46]];      // where whoever is thrown is while it is happening: drawn in, up over his head, away
function bothTap(tapM, tapR) { if (tapM) P.tM = G.clock; if (tapR) P.tR = G.clock; return (tapM || tapR) && Math.abs((P.tM == null ? -9 : P.tM) - (P.tR == null ? -99 : P.tR)) <= G0.grab.together; }
function wantGrab() {      // the first of the two buttons has already begun a blow or a shot: it is taken back, and what it cost with it
  if (P.kn || P.latch || P.anc || P.stoneT > 0 || P.y > 0 || riding()) return; const a = P.act; if (a && !a.fired && !a.air && (a.type === 'melee' || a.type === 'range') && a.t < G0.grab.together + .06) { if (!G.dev) { P.ammo += a.spent || 0; P.power = Math.min(P.powerMax, P.power + (a.paid || 0)); } P.act = null; }
  P.gBuf = .25; P.mBuf = 0; P.rBuf = 0;
}
function startGrab() { P.gBuf = 0; P.mBuf = 0; P.rBuf = 0; P.nextHit = 0; P.chainT = 0; P.kx = 0; P.act = { type: 'grab', ph: 'reach', t: 0, pt: 0, dur: 1e9, at: 2, fired: true, n: 0, prey: null, age: 0 }; AU.sfx('grabReach'); }
const inGrab = (e, C) => { const dx = (e.x - P.x) * P.face; return !e.dead && !(e.rival && e.q.state === 'down') && !(e.spawnT > 0) && !e.air && !e.cut && !e.held && e.y < 14 && dx > -8 && dx < C.reach + e.w / 2 && Math.abs(e.z - P.z) < C.depth; };
const grabOk = e => e.rival || !e.boss && !e.limb && !e.flyer && !e.isBat && !e.d.loose && !e.d.noGrab && !e.lau && !(e.fell > 0) && !/leap|latch|slam/.test(e.state) && !!SP[e.d.sprite].anims.drained;
function grabTarget(C) { let b = null, bd = 1e9; for (const e of enemies) { if (!grabOk(e) || !inGrab(e, C)) continue; const d = Math.abs(e.x - P.x) + Math.abs(e.z - P.z) * 1.5; if (d < bd) { bd = d; b = e; } } return b; }
function catchIt(a, e, I, C) {
  if (e.rival && e.q.act && e.q.act.type === 'grab' && e.q.act.ph === 'reach' && e.q.act.pt > C.at - .06) { const q = e.q, x = (P.x + q.x) / 2; for (const o of [P, q]) as(o, () => { P.act = null; P.gBuf = 0; grabOff(o.x < x ? -1 : 1, C); }); AU.sfx('guardSoft', .8); looseFx(x); return; }      // both at the same moment: neither gets the other
  for (const q of players) if (q.latch === e) as(q, () => detach(e)); a.prey = e; e.held = true; e.hooked = true; e.sip = 0; e.kx = 0; e.vy = 0; if (!e.rival) { e.state = 'move'; e.cur = null; e.ds = null; e.aim = null; e.stun = 0; e.moving = false; } if (P.pull && P.pull.e === e) P.pull = null;
  e.lift = false; if (e.rival) e.q.lift = false; a.ph = 'hold'; a.pt = 0; a.age = 0; a.left = C.hold; a.d = aimed(I); a.dT = 0; AU.sfx('grabHold'); hitStop('heavy'); addFx('puff', e.x, e.z + 1, 40, { dur: .3, scale: .7 });
}
const aimed = I => (Math.abs(I.ax) > .5 ? sgn(I.ax) : 0) + ',' + (Math.abs(I.az) > .5 ? sgn(I.az) : 0);
const neckY = e => Math.max(0, 59 - e.h * .66);      // his neck is where the hand is
function holdAt(e, hx, ty, k) {
  const f = P.face, tx = clamp(P.x + f * (hx + (hx > 24 ? 8 + Math.max(0, e.w - 34) * .32 : 0)), cam.x + 14, cam.x + W - 14); e.x += (tx - e.x) * k; e.y += (ty - e.y) * k; e.z = P.z - 1; e.face = -f; e.kx = 0; e.vy = 0; if (!e.rival) e.stun = 0;
}
function looseFx(x) { addFx('spark', x, P.z + 1, 44, { dur: .22 }); for (let k = 0; k < 6; k++) addFx('glint', x, P.z + 2, 44 + rnd(-10, 10), { dur: rnd(.14, .3), vx: rnd(-170, 170), vy: rnd(-40, 160), cold: true }); }
function grabOff(dir, C) { P.act = { type: 'grab', ph: 'off', t: 0, pt: 0, dur: 1e9, at: 2, fired: true, n: 0, prey: null, age: 9 }; P.kx = dir * C.off; P.nextHit = 0; P.chainT = 0; }
function breakGrab(a, e, C) {      // the hold has run out: both are pushed apart
  const f = P.face; a.prey = null; e.held = false; e.hooked = false; if (e.rival) as(e.q, () => { grabOff(f, C); P.inv = Math.max(P.inv, .3); }); else if (!e.dead) { e.kx = f * 190; e.stun = .3; e.sink = e.y > 0; e.swCd = Math.max(e.swCd || 0, .5); } grabOff(-f, C); AU.sfx('guardSoft', .8); looseFx(P.x + f * 20);
}
function updGrab(a, I, dt, tap, minX, maxX) {
  const C = GRB(); a.pt += dt; a.age += dt; if (a.ph === 'off') { if (a.pt >= .3) P.act = null; return; }
  if (a.ph === 'reach') {
    if (a.pt < C.at * .7 && Math.abs(I.ax) > .15) P.face = sgn(I.ax); if (a.pt > C.at * .3 && a.pt <= C.at + dt) P.x = clamp(P.x + P.face * C.step / (C.at * .7) * dt, minX, maxX); if (a.pt < C.at) return;
    if (a.pt < C.at + C.open) { const e = grabTarget(C); if (e) { catchIt(a, e, I, C); return; } if (!a.told && enemies.some(q => !q.rival && (q.d.noGrab || q.boss) && !q.isBat && inGrab(q, C))) { a.told = true; addText(P.x, P.z, 84, 'Too heavy', '#ffd24a'); } } if (a.pt >= C.at + C.open + C.miss) P.act = null; return;
  }
  const e = a.prey; if (a.ph === 'throw') {
    const go = C.throwTime * .5; if (e) { if (e.dead || !e.held) { a.prey = null; } else { const u = Math.min(1, a.pt / go) * 3, i = Math.min(2, Math.floor(u)), k = u - i, A = i ? CARRY[i - 1] : [31, neckY(e)], B_ = CARRY[i]; e.lift = i > 0; if (e.rival) e.q.lift = i > 0; holdAt(e, A[0] + (B_[0] - A[0]) * k, A[1] + (B_[1] - A[1]) * k, Math.min(1, dt * 26)); if (a.pt >= go) hurl(a, e, C); } } if (a.pt >= C.throwTime) P.act = null; return;
  }
  if (!e || e.dead || !e.held) { a.prey = null; P.act = null; return; } holdAt(e, 31, neckY(e), Math.min(1, dt * 24));
  if (a.ph === 'hit') {      // the knee
    if (tap) a.more = true; if (!a.done && a.pt >= C.hitAt) { a.done = true; hurtEnemy(e, P.c.melee.damage * C.knee * might(), { mel: true, charge: true, noKb: true, snd: 'thump' }); if (a.n >= C.hits) hitStop('heavy'); cam.shake = Math.max(cam.shake, a.n >= C.hits ? 5 : 2); if (P.act !== a) return; if (e.dead) { a.prey = null; e.held = false; e.hooked = false; e.kx = P.face * 260; } }
    if (a.pt < C.hitTime) return; a.ph = 'hold'; a.pt = 0; a.left = Math.max(a.left, C.after); return;
  }
  const d = aimed(I), [ax, az] = d.split(',').map(Number); if (d !== a.d) { a.d = d; a.dT = 0; if ((ax || az) && a.age > .06) { startThrow(a, ax || P.face, az); return; } } else if (ax || az) { a.dT += dt; if (a.dT > C.lean) { startThrow(a, ax || P.face, az); return; } }
  if ((tap || a.more) && a.n < C.hits) { a.more = false; a.n++; a.ph = 'hit'; a.pt = 0; a.done = false; AU.sfx('leap', 1.2, .5); return; } a.left -= dt; if (a.left <= 0) breakGrab(a, e, C);
}
function startThrow(a, dir, az) { P.face = dir; a.ph = 'throw'; a.pt = 0; a.az = az; AU.sfx('grabHold', .8, .6); }
function hurl(a, e, C) {
  const f = P.face; a.prey = null; e.held = false; e.hooked = false; e.lift = false; if (e.rival) e.q.lift = false; AU.sfx('throwBody'); cam.shake = Math.max(cam.shake, 4); addFx('puff', P.x - f * 14, P.z + 1, 0, { dur: .35 });
  if (e.rival) { hurtRival(e, P.c.melee.damage * C.hurl * might(), { kb: 520, mel: true, charge: true, srcX: P.x - f * 30, snd: 'thump' }); if (e.q.state === 'down') { e.q.fly = e.q.jug = false; e.q.kx = f * C.speed; e.q.vy = C.up; } return; }
  Object.assign(e, { lau: true, thr: { by: me, dir: f, hit: new Set([e]), dmg: P.c.melee.damage * C.hurl * might(), crash: P.c.melee.damage * C.crash * might() }, kx: f * C.speed, vz: (a.az || 0) * C.side, vy: C.up, y: Math.max(e.y, 26), state: 'recover', rt: .3, cur: null, stun: 0, fell: 0, moving: false, face: -f });
}
function thrownAt(e, dt) {      // somebody is flying through the air: whoever stands in the way goes down with him
  const t = e.thr, C = G0.grab; e.z = clamp(e.z + (e.vz || 0) * dt, ZMIN, ZMAX); if (e.x <= cam.x + 26 || e.x >= cam.x + W - 26) e.kx *= -.2;
  for (const o of enemies) {
    if (o === e || o.dead || o.spawnT > 0 || o.air || o.cut || o.held || o.isBat || o.limb || o.y > 60 || t.hit.has(o) || Math.abs(o.x - e.x) > (o.w + e.w) * .45 + 8 || Math.abs(o.z - e.z) > C.wide) continue; t.hit.add(o);
    as(t.by, () => { hurtEnemy(o, t.crash, { direct: true, kb: 220, srcX: e.x - t.dir * 30, snd: 'thump' }); if (!o.boss && !o.flyer && !o.dead && !o.d.noGrab) { launch(o, 250); o.kx = t.dir * 150; } }); if (o.boss) { e.kx *= -.25; e.vz = 0; } hitStop('heavy'); cam.shake = Math.max(cam.shake, 5);
  }
}
function grabFrame(a, A) {      // which picture
  const C = GRB(), t = a.pt; if (a.ph === 'hit') return [A('ghit'), t < C.hitAt * .5 ? 0 : t < C.hitAt * .92 ? 1 : t < C.hitAt + .08 ? 2 : 3]; if (a.ph === 'throw') { const go = C.throwTime * .5; return [A('throw'), t < go ? Math.min(2, Math.floor(t / go * 3)) : Math.min(5, 3 + Math.floor((t - go) / (C.throwTime - go) * 3))]; }
  return [A('grab'), a.ph === 'off' ? 0 : a.ph === 'reach' ? t < C.at * .75 ? 0 : t < C.at + C.open + C.miss * .4 ? 1 : 0 : t < .07 && !a.n ? 2 : 3];
}
// ---- RECOVERY ATTACK: melee while he lies there. Up into a crouch, one blow to the front, one behind him
function riseUp(dt, canAct) {
  if (P.out || P.hp <= 0) return false; const I = readInput(), R_ = RC(); if (I.melee && !P.mPrev) P.upB = .3; else if (P.upB > 0) P.upB -= dt; P.mPrev = I.melee; P.rPrev = I.range; if (G.vs) dashRead(I.ax, I.az, dt);
  if (!(P.upB > 0) || !canAct || P.t < R_.after || P.y > 0 || P.jug) return false; P.upB = 0; P.state = 'idle'; P.t = 0; P.kx = 0; P.mBuf = 0; P.stunT = 0;
  P.act = { type: 'getup', t: 0, dur: R_.duration, at: 2, fired: true, n: 0 }; P.inv = Math.max(P.inv, R_.duration * R_.guard); addFx('puff', P.x, P.z + 1, 0, { dur: .35 }); return true;
}
function updGetup(a) {
  const R_ = RC(); while (a.n < R_.hits.length && a.t >= a.dur * R_.hits[a.n]) {
    const d = a.n++ ? -P.face : P.face, x1 = Math.max(66, hitBoxOf('melee')[1]) * (jonesSword() ? swordR() * .8 : 1); let dmg = P.c.melee.damage * bladeK() * might() * R_.damageMult * (P.id === 'juno' ? 1.6 : 1) * craze('claw'); if (isWW()) dmg *= P.c.special.damageMult;
    zones.push({ x: P.x + d * (x1 - 12) / 2, z: P.z, y0: 0, y1: 72, hw: (x1 + 12) / 2, hd: R_.depth, t: .1, delay: 0, dmg, hit: new Set(), charge: true, mel: true, kb: R_.knockback, stun: R_.stun, stop: 'heavy', snd: meleeHit() }); swingSound(0); cam.shake = Math.max(cam.shake, 3); addFx('puff', P.x + d * x1 * .7, P.z, 0, { dur: .3 });
  }
  if (a.t >= a.dur) { P.act = null; P.nextHit = 0; P.chainT = 0; }
}
function vsLine() {      // Versus: how far up or down the street he moves by himself while he winds up, to be level with the other one
  const o = mateOf(P), A = VB.align, dx = o ? (o.x - P.x) * P.face : -1, dz = o ? o.z - P.z : 0; return !o || o.hidden || o.state === 'down' || dx < 0 || dx > A.reach || Math.abs(dz) > A.depth ? 0 : clamp(dz, -A.step, A.step);
}
function startAct(type) {
  const c = P.c, air = P.y > 0, lp = air && type === 'melee' && P.leap, d = lp ? c.leapAttack : (air && c[type === 'melee' ? 'jumpMelee' : 'jumpRange']) || c[type]; let dur = d.duration, spent = 0;   // pressed in mid-air = jump attack
  if (type === 'range') {
    if (P.id === 'jaggy') {   // his ranged button is COMMAND: short cooldown, needs an enemy to send the dogs at
      if (!G.dev && P.cmdCd > 0) { if (P.emptyT <= 0) { P.emptyT = .5; AU.sfx('empty'); addText(P.x, P.z, 84, 'Command ' + P.cmdCd.toFixed(1) + 's', '#ffd24a'); } return; }
      if (!cmdTarget()) { if (P.emptyT <= 0) { P.emptyT = .5; AU.sfx('empty'); addText(P.x, P.z, 84, 'No target', '#ffd24a'); } return; }
      if (sk('lonewolf')) { ownLeap(); return; }
    }
    if (d.energy && !pay(rangeCost(d))) return; if (c.range.hp && !canBleed(c.range.hp)) { if (P.emptyT <= 0) { P.emptyT = .5; AU.sfx('empty'); addText(P.x, P.z, 84, 'Not enough blood', '#ff6a5a'); } return; }
    const inf = G.dev || P.c.ammo === 0 || (P.id === 'jane' && P.buff > 0);   // Machine gun (or dev mode) = unlimited ammo; fighters with no ammo never run out
    const cost = air && d.ammoCost ? d.ammoCost : 1;   // (a jump shot can have its own ammoCost)
    if (!inf && P.ammo < cost) { if (P.emptyT <= 0) { P.emptyT = .5; AU.sfx('empty'); addText(P.x, P.z, 84, cost > 1 ? 'Need ' + cost + ' ammo' : 'No ammo', '#ffd24a'); } return; }
    if (!inf) { P.ammo -= cost; spent = cost; }
  }
  if (type === 'range' && P.id === 'jane' && P.buff > 0) dur /= (1 + c.special.attackSpeedBonus);
  if (type === 'melee' && jonesSword()) dur /= P.c.spells.spellSword.attackSpeedMult;
  if (type === 'melee' && isWW()) dur /= P.c.special.attackSpeedMult; if (type === 'melee' || c.range.hits) dur /= craze('attack') * (type === 'melee' ? swiftK(air) : 1) * (hasPerk('agility') ? 1 + PN().agility.speed : 1); dur /= frenzyK() * (1 + (P.up.speed || 0)); if (type === 'range') dur /= shotK();
  if (type === 'melee' && air && d.rise && P.vy > 0 && !swordOut()) {   // John on the way up: a rising slash that catches flyers
    P.act = { type: 'melee', up: true, t: 0, dur: d.rise.duration, at: d.rise.hitAt, fired: false, air: true, spent: 0, hit: 0, lunge: 0 }; arm(P.act); AU.sfx('bladeAir', 1.2); return;
  }
  if (type === 'range' && P.id === 'jacques') { if (anchorOut() || P.anc) return; P.act = { type, t: 0, dur: 99, at: d.fireAt / 99, fired: false, air, spent: 0, paid: 0, hit: 0, lunge: 0, anchor: true }; AU.sfx('anchorGrab', 1, .6); return; }      // (his throw is over when the anchor is back on his shoulder: see updAnchors)
  let hit = 0, at = type === 'melee' ? d.hitAt : d.fireAt, lunge = 0;
  if (type === 'melee' && !air) {   // 3-hit chain: tap melee again soon after a swing to follow it up; hit 3 is the heavy finisher
    const h = chainOf().hits; hit = P.chainT > 0 ? P.nextHit : 0; P.nextHit = (hit + 1) % h.length; P.chainT = 0;
    dur *= h[hit].dur; if (h[hit].hitAt) at = h[hit].hitAt; lunge = h[hit].step || 0; if (isWW() && lastHit(hit)) { let d = 999; for (const e of enemies) { const q = (e.x - P.x) * P.face; if (!e.dead && !(e.spawnT > 0) && q > -10 && q < d && Math.abs(e.z - P.z) < 34) d = q; } lunge = clamp(d - 52, 14, c.special.lunge || lunge); }      // (the werewolf throws himself into the last one)
  }
  if (type === 'range' && c.range.hits && !air) { const H = c.range.hits; hit = P.chainT > 0 ? Math.min(P.nextHit, H.length - 1) : 0; P.chainT = 0; dur *= H[hit].dur; at = H[hit].fireAt || at; }      // (after the first blow of the hoe comes the second one of the lasso, and so on)
  P.act = { type, t: 0, dur, at, fired: false, air, spent, paid: type === 'range' && d.energy ? costOf(rangeCost(d)) : 0, hit, lunge, fist: type === 'melee' && swordOut() }; if (type === 'melee') arm(P.act); if (type === 'range' && c.range.items) P.act.item = pick(Object.keys(c.range.items)); if (lp) { startLeapAttack(P.act, d); return; }
  if (G.vs && !air && (type === 'melee' || c.range.hits)) P.act.al = vsLine();
  if (type === 'melee') swingSound(hit);
}
// which sound each fighter's three melee hits make: [sound, pitch]
const SWINGS = { john: [['bladeAir'], ['bladeAir', 1.14], ['bladeWide']], jane: [['rifleAir'], ['rifleAir', 1.12], ['rifleAir', .8]], jones: [['staff'], ['staff', 1.15], ['staffBig']], jaggy: [['jaggyAir'], ['jaggyAir'], ['jaggyAir', .91]], jragon: [['axe'], ['axe', 1.12], ['axeBig']], jerome: [['bookAir'], ['bookAir', 1.14], ['bookBig']], juno: [['kunai'], ['kunai', 1.12], ['kunai', 1.24], ['kunai', .94], ['kunai', 1.16], ['kunaiBig']], jracula: [['jraculaAir'], ['jraculaAir'], ['jraculaAir', .92]], jacques: [['rapier'], ['rapier', 1.12], ['rapier', .86], ['rapierBig']], jasper: [['clip'], ['clip', 1.14], ['clip', .8]], jackson: [['hoe'], ['hoe', 1.12], ['hoe', .92], ['hoeBig']], jupiter: [['volt'], ['volt', 1.14], ['voltBig']] };
const cry = () => { if (!P.fake) AU.say(P.id, (P.skin ? .88 : 1) * (isWW() ? .8 : 1)); };      // the shout of an Ultimate, the only thing a Fighter ever says (cryJohn, cryJane ... in js/audio.js)
const NOBIG = new Set(['jane', 'jasper']);      // the last blow of these is the same sound, lower: it gets some weight
function swingSound(hit) { const end = lastHit(hit); if (bare()) { AU.sfx('airPunch', [1.25, 1.4, 1][hit]); return; } if (end && NOBIG.has(P.id)) AU.sfx('heft'); if (jonesSword()) AU.sfx('energySword', [1, 1.16, .82][hit]); else if (isWW()) AU.sfx('jaggyAir', [.9, .94, .84][hit]); else AU.sfx(...SWINGS[P.id][hit]); }
const meleeHit = () => jonesSword() ? 'cut' : bare() ? 'blunt' : { john: 'cut', jane: 'crack', jones: 'staffHit', jaggy: isWW() ? 'wolfStab' : 'maul', jragon: 'chop', jerome: 'bookThud', juno: 'nick', jracula: 'rake', jacques: 'pierce', jasper: 'smack', jackson: 'till', jupiter: 'voltHit' }[P.id];
function startSpecial() {
  const c = P.c; if (swordOut()) { if (P.emptyT <= 0 && !P.brain) { P.emptyT = .5; AU.sfx('empty'); addText(P.x, P.z, 84, 'No sword', '#ffd24a'); } return; } pay(ULT); empWave(ULT); cry();
  if (P.id === 'jragon') { P.act = { type: 'special', t: 0, dur: 1.05, at: .52, fired: false }; P.inv = Math.max(P.inv, 1.05); AU.sfx('special', 1, .7); AU.sfx('axeBig', .8); return; }   // instant Ultimate: the slam itself is in jragonSlam()
  if (P.id === 'juno') { P.act = { type: 'special', t: 0, dur: .95, at: c.special.vanishAt, fired: false }; P.inv = Math.max(P.inv, .95); AU.sfx('jutsu'); return; }      // the hand sign first, then she is gone: see vanish()
  if (P.id === 'jracula') { P.act = { type: 'special', t: 0, dur: .82, at: .5, fired: false, calm: true }; P.inv = Math.max(P.inv, .82); AU.sfx('cloak', .8); return; }      // the bats leave when his arms fly open: see swarm()
  if (P.id === 'jacques') { const k = c.special.shake; P.act = { type: 'special', t: 0, dur: k + .4, at: k / (k + .4), fired: false, calm: true, shake: k }; P.inv = Math.max(P.inv, k + .3); AU.sfx('growl', .6, .8); return; }      // he shakes, then it tears itself loose: see unmoor()
  if (P.id === 'jupiter') { P.act = { type: 'special', t: 0, dur: 1.05, at: .52, fired: false, calm: true }; P.inv = Math.max(P.inv, 1.05); AU.sfx('boltcharge', 1.4, .7); return; }      // both fists up, both fists down: see wrath()
  if (P.id === 'jasper') { const d = c.special.up + c.special.time + c.special.down; P.act = { type: 'special', t: 0, dur: d, at: 2, fired: true, calm: true, box: true, n: 0 }; P.inv = Math.max(P.inv, d); AU.sfx('cloak', 1.3, .6); return; }      // the old box: see updBox()
  if (P.id === 'jackson') { P.act = { type: 'special', t: 0, dur: .95, at: .62, fired: false, calm: true }; P.inv = Math.max(P.inv, 1.05); AU.sfx('whistle'); return; }      // two fingers in his mouth, and his horse comes: see mountUp()
  P.buff = P.buffMax = c.special.duration + P.up.specDur + skN('bulletstorm', 'time') + skN('heavenhost', 'time'); if (P.id === 'jaggy') recalc();   // werewolf: bonus max HP
  const lift = P.id !== 'jaggy', sd = lift ? c.special.raise || 1.1 : .6; P.act = { type: 'special', t: 0, dur: sd, at: 2, fired: true, shine: lift }; P.inv = Math.max(P.inv, sd); if (lift) P.buff = P.buffMax += sd;      // (their time only starts to count once the weapon comes down. Jerome's angels leave the sky while he is still calling)
  if (P.id === 'jaggy') { AU.sfx('packHowl', 1, .78); } else if (P.id === 'jerome') AU.sfx('heaven'); else { AU.sfx('special'); AU.sfx(P.id === 'jane' ? 'lever' : 'unsheathe'); }
  addFx('ring', P.x, P.z, 20, { dur: .7, col: P.id === 'john' || P.id === 'jerome' ? '255,207,58' : P.id === 'jaggy' ? '255,50,40' : '255,106,42', r: 150, hue: ultPal(P) }); if (P.id === 'jerome') callArmy(sd * .42); cam.shake = Math.max(cam.shake, 5);
}
// ------------------------------------------------------------------ Juno
// VANISH: a puff of red smoke and nobody can see her but the bosses. Whatever is hanging on to her or about to strike lets go
function vanish() {
  P.buff = P.buffMax = P.c.special.duration + P.up.specDur; P.hidden = true; if (P.latch) detach(P.latch); P.pull = null; redSmoke(P.x, P.z, P.y, 1); AU.sfx('vanishAir');
  loseSight();
}
function loseSight() {
  for (const e of enemies) {
    if (e.dead || e.boss || duo() && e.tgt !== P) continue; if (e.flyer) { if (e.fs === 'wind') { e.fs = 'hover'; e.ft = 0; } } else if (e.state === 'wind' || e.state === 'swing') { e.state = 'recover'; e.rt = rnd(.3, .7); e.cur = null; }
    if (e.inView && !(e.spawnT > 0)) addText(e.x, e.z, e.y + e.h + 6, '?', '#ffd24a');
  }
}
function reappear() { P.hidden = false; redSmoke(P.x, P.z, P.y, 1); AU.sfx('vanishAir', 1.12); for (const e of enemies) e.dcy = null; }
function redSmoke(x, z, y, k) { addFx('redpoof', x, z, y, { dur: .62, scale: PX * k }); }
// an enemy that has lost her: it wanders to one spot after another and never finds anybody to hit
function updBlind(e, dt) {
  let q = e.dcy; if (!q) q = e.dcy = { t: 0, x: e.x, z: e.z, y: 0, w: P.w, h: P.h, face: 1, state: 'down', inv: 9, hp: 1, latch: null, pull: null, fake: () => {} };
  q.t -= dt; if (q.t <= 0) { q.t = rnd(1.2, 2.6); const lo = cam.x + 60, hi = cam.x + W - 60; q.x = clamp(e.x + rnd(-190, 190), lo, hi); q.z = clamp(e.z + rnd(-50, 50), ZMIN, ZMAX); }
  standIn(q, () => updEnemy(e, dt * (e.dead || e.stun > 0 || e.spawnT > 0 ? 1 : .7)));
}
const dropG = (y, d, v) => 2 * y * v * v / (d * d);      // the gravity that brings something thrown level from height y down after d px
// THE KUNAI in flight and on the ground. It never leaves the visible part of the stage, not even when the picture moves on
function throwKunai() {
  const c = P.c.smelee; P.kHold = true; P.kn = { x: clamp(P.x + P.face * 46, cam.x + 40, cam.x + W - 40), z: P.z, y: 58, y0: 58, vy: 0, dir: P.face, dist: 0, state: 'fly', t: 0, hit: new Set(), dmg: c.damage * might(), bn: 0 }; AU.sfx('kunaiThrow');
}
function updKunai(dt, minX, maxX) {
  const k = P.kn, c = P.c.smelee, lo = minX + 14, hi = maxX - 14; k.t += dt;
  if (k.state === 'fly') {
    const x0 = k.x, step = c.speed * dt; k.dist += step; if (k.to && !k.to.dead) { const q = k.to, dx = q.x - k.x, dz = q.z - k.z, d = Math.hypot(dx, dz) || 1, m = Math.min(1, step / d); k.x += dx * m; k.z += dz * m; k.y += (q.y + q.h * .5 - k.y) * m; k.vy = 0; } else { k.to = null; k.x += k.dir * step; } if (k.x <= lo || k.x >= hi) { k.x = clamp(k.x, lo, hi); k.wall = true; }
    if (!k.to) { k.vy -= dropG(k.y0, c.distance, c.speed) * dt; k.y += k.vy * dt; }      // it starts to fall the moment it leaves her hand
    for (const e of enemies) if (!e.dead && !(e.spawnT > 0) && !e.air && !e.cut && !k.hit.has(e) && e.x + e.w / 2 > Math.min(x0, k.x) - 12 && e.x - e.w / 2 < Math.max(x0, k.x) + 12 && Math.abs(e.z - k.z) < c.depth && e.y < k.y + 12 && e.y + e.h > k.y - 12) { k.hit.add(e); hurtEnemy(e, k.dmg, { direct: true, kb: 120, srcX: x0 - k.dir * 40, snd: 'nick' }); if (e === k.to) k.to = null; if (k.bn > 0 && !k.to) { const b = nextFoe(k.x, k.z, k.y, k.hit); if (b) { k.bn--; k.to = b; k.dir = sgn(b.x - k.x) || k.dir; ding(k.x, k.z, k.y); break; } } }
    if (k.y <= 0) { k.y = 0; k.state = 'ground'; k.t = 0; AU.sfx('kunaiLand'); addFx('puff', k.x, k.z + 1, 0, { dur: .3, scale: PX * .6 }); }
  } else {
    k.x = clamp(k.x, lo, hi); if (k.t > .2 && P.state !== 'down' && P.y < 24 && Math.abs(P.x - k.x) < 28 && Math.abs(P.z - k.z) < 20) { P.kn = null; AU.sfx('kunaiGrab'); addFx('spark', k.x, k.z, 16, { dur: .2, scale: .7 }); }
  }
}
// melee while the kunai is out: she is there, it is in her hand, and everyone around her is cut
function blinkTo(minX, maxX) {
  const k = P.kn, x0 = P.x; if (P.latch) detach(P.latch); P.pull = null; redSmoke(P.x, P.z, P.y, .62); for (let q = 0; q < 5; q++) addFx('shade', x0 + (k.x - x0) * q / 5, P.z + (k.z - P.z) * q / 5, P.y * (1 - q / 5), { dur: .16 + q * .05, face: sgn(k.x - x0), look: lookOf() });
  P.face = k.state === 'fly' ? k.dir : sgn(k.x - x0); P.x = clamp(k.x, minX, maxX); P.z = clamp(k.z, ZMIN, ZMAX); P.y = 0; P.vy = 0; P.kx = 0; P.kn = null; P.mBuf = 0; P.dashT = 0; P.sBuf = 0; const c = P.c.blink;
  if (!(P.veilT > 0) && !(P.nightCd > 0)) {      // Shadow Dance, One with the Night. (A jump while she is unseen does not start the time anew)
    const N = sk('onenight'), D = sk('shadowdance'); if (N) { P.veilT = P.veilM = N.time; P.nightOn = true; P.nightX = N.time; loseSight(); } else if (D) { P.veilT = P.veilM = D.time; loseSight(); }
  }
  P.act = { type: 'blink', t: 0, dur: c.duration, at: c.hitAt, fired: false }; P.inv = Math.max(P.inv, c.invulnerable); AU.sfx('blink');
}
function blinkSlash() {
  const c = P.c.blink; AU.sfx('kunaiBig', 1.1); addFx('ring', P.x, P.z, 4, { dur: .34, col: '255,80,90', r: c.radius * 1.15 }); cam.shake = Math.max(cam.shake, 4);
  if (aoeHit(P.x, P.z, c.radius, c.depth, P.c.melee.damage * c.damageMult * might(), { charge: true, mel: true, kb: c.knockback, stun: c.stun, snd: 'nick' })) hitStop('finisher'); if (sk('shadowdance')) { P.dance = 1; P.danceBy = null; } if (sk('steelring')) steelRing();      // (Shadow Dance: the cut out of the jump is part of the jump, the attack after it is the strong one)
}
// ------------------------------------------------------------------ Jracula
const canBleed = v => freeBlood() || P.hp > v;
function spill(x, z, y, n) { for (let k = 0; k < n; k++) addFx('gore', x + rnd(-6, 6), z + 2, y + rnd(-8, 8), { dur: rnd(.3, .55), vx: rnd(-120, 120), vy: rnd(20, 190), s: rnd(0, 1) < .4 ? 4 : 3 }); }
// his coat flies open and a bat shoots out of it
function sendBat(y, v, dmg) {
  const Q = sk('twinbats'); bleed(P.c.range.hp); dmg *= 1 + skN('hungrybats', 'dmg'); AU.sfx('cloak'); AU.sfx('squeak');
  for (const o of Q ? [-.5, .5] : [0]) shots.push({ x: P.x + P.face * 26, z: clamp(P.z + o * (Q ? Q.gap : 0), ZMIN, ZMAX), y: y + o * 10, vx: P.face * v, vy: 0, g: 0, dmg, type: 'vbat', mine: true, life: 3, t: 0 });
}
// BLOOD DRAIN. ph 'reach': his hand is out, looking for somebody. 'pull': he has them, they come. 'drain': he drinks. It lasts for as long as the ranged button is down
const preyOk = e => !e.dead && !e.boss && !(e.spawnT > 0) && !e.air && !e.cut && e.state !== 'latch' && (e.rival ? e.y < 40 && e.q.state !== 'down' : SP[e.d.sprite].anims.drained);
function findPrey() {
  const c = P.c.srange; let b = null, bd = 1e9; for (const e of enemies) { const dx = (e.x - P.x) * P.face, dz = Math.abs(e.z - P.z); if (!preyOk(e) || dx < -6 || dx > c.range || dz > c.depth || e.x < cam.x - 10 || e.x > cam.x + W + 10) continue; const d = dx + dz * 1.3; if (d < bd) { bd = d; b = e; } } return b;
}
function letGo(e) { e.held = false; e.hooked = false; e.lift = false; e.sip = 0; if (e.dead) return; if (e.rival) { vsDown(e.q, e.q.x > P.x ? 1 : -1, 200); return; } e.kx = 0; e.stun = B.players.jracula.srange.stun || .5; if (e.flyer) { e.fs = 'hover'; e.ft = 0; } else e.sink = e.y > 0; }
function endDrain(a) {
  const e = a.prey; a.prey = null; for (const q of a.preys || []) if (!q.dead) letGo(q); a.preys = null; if (e) { letGo(e); if (!e.dead) e.kx = P.face * 190; } P.act = null; P.nextHit = 0; P.chainT = 0; P.mBuf = 0;
}
function updDrain(a, dt) {
  const c = P.c.srange; if (!(P.drink > 0)) return endDrain(a);
  if (a.ph === 'reach') {
    if (a.t < c.reachAfter) return; const e = findPrey(); if (!e) { if (!a.told && a.t > .45) { a.told = true; if (P.emptyT <= 0 && !(P.ctl && P.ctl.dev === 'bot')) { P.emptyT = 1.5; addText(P.x, P.z, 84, enemies.some(q => q.boss && !q.dead) ? 'No Frighter minion in reach' : 'Nobody in reach', '#ff8a8a'); } } return; }
    a.prey = e; a.ph = 'pull'; a.pt = 0; e.held = true; e.sip = 0; e.state = 'move'; e.cur = null; e.vy = 0; e.stun = 0; e.moving = false; if (P.pull && P.pull.e === e) P.pull = null; const free = P.feastFree; pay(spCost('srange')); P.feastFree = false; if (!free) { empWave(c.energy); bleedShare(c.hpCost); } if (sk('bloodfeast')) P.feastT = skN('bloodfeast', 'time'); AU.sfx('snatch'); if (sk('bloodlord')) lordGrab(a);
  }
  let e = a.prey; if (e && e.dead && a.preys && a.preys.some(q => !q.dead)) { a.preys = a.preys.filter(q => !q.dead); e = a.prey = a.preys.shift(); a.ph = 'pull'; a.pt = 1; } if (!e || e.dead) return endDrain(a); if (a.preys) lordPull(a, dt);
  const f = P.face, tx = clamp(P.x + f * c.gap, cam.x + 12, cam.x + W - 12), ty = Math.max(0, 52 - .6 * e.h) + P.y; e.face = -f; e.kx = 0; e.stun = 0; e.at += 0;
  if (a.ph === 'pull') {
    a.pt += dt; const v = c.pullSpeed * Math.min(1, .25 + a.pt * 3), dx = tx - e.x, dz = P.z - 1 - e.z, far = Math.abs(dx), k = far > 1 ? Math.min(1, v * dt / far) : 1; e.x += dx * k; e.z += dz * (far > 1 ? k : Math.min(1, 9 * dt)); e.y += ((far > 40 ? Math.max(ty, 16) + 4 * Math.sin(a.pt * 16) : ty) - e.y) * Math.min(1, 12 * dt);
    if (Math.random() < dt * 34) addFx('gore', e.x + rnd(-14, 14), e.z + 1, e.y + rnd(10, e.h), { dur: .4, vx: -f * rnd(40, 160), vy: rnd(0, 60), s: 3 });
    if (Math.abs(tx - e.x) < 3 && Math.abs(e.z - P.z) < 6 && Math.abs(e.y - ty) < 6) { a.ph = 'drain'; a.sip = 0; a.tk = 0; a.got = 0; AU.sfx('nip', .8); spill(e.x - f * 8, e.z, 58, 8); cam.shake = Math.max(cam.shake, 3); }
    return;
  }
  e.x = tx; e.z = P.z - 1; e.y = ty; a.sip += dt; e.sip = a.sip; a.tk += dt; if (c.hold && a.sip > c.hold) return endDrain(a);
  if (Math.random() < dt * 22) addFx('gore', e.x - f * rnd(4, 12), e.z + 3, 56 + rnd(-6, 6), { dur: .5, vx: rnd(-50, 50), vy: rnd(10, 80), s: rnd(0, 1) < .3 ? 4 : 3 });
  while (a.tk >= c.tick && !e.dead) {
    a.tk -= c.tick; a.n++; const dmg = c.dps * c.tick * might(), was = e.hp; hurtEnemy(e, dmg, { quiet: true, noKb: true, col: '#ff7a86', direct: a.n === 1 }); e.flash = 0; if (a.n % 2) AU.sfx('gulp');
    a.got += Math.min(P.maxHp - P.hp, Math.min(dmg, Math.max(0, was)) * c.heal); P.hp = Math.min(P.maxHp, P.hp + Math.min(dmg, Math.max(0, was)) * c.heal); if (a.got >= 1 && (a.n % 3 === 0 || e.dead)) { addText(P.x - f * 14, P.z, 76, '+' + Math.round(a.got), '#6f6'); a.got = 0; }
    if (a.preys) for (const q of a.preys) { if (q.dead) continue; const w = q.hp; hurtEnemy(q, dmg, { quiet: true, noKb: true, col: '#ff7a86' }); q.flash = 0; P.hp = Math.min(P.maxHp, P.hp + Math.min(dmg, Math.max(0, w)) * c.heal); if (q.dead) pactOn(); }
  }
  if (e.dead) pactOn();
}
function pactOn() {
  if (sk('bloodpact')) { P.pactT = skN('bloodpact', 'time'); AU.sfx('crit', .8, .7); addText(P.x, P.z, P.h + 20, 'BLOOD PACT', '#ff5a5a', 15); addFx('ring', P.x, P.z, 30, { dur: .5, col: '220,20,50', r: 110 }); }
}
// what is seen of his grip: a rope of dark light while they are pulled, a stream of blood while he drinks
function tetherDraw() {
  const a = P.act, e = a.prey, f = P.face; if (!e) return; const t = G.clock; ctx.save();
  if (a.ph === 'pull') {
    const x0 = P.x - cam.x + f * 38, y0 = P.z - P.y - 57, x1 = e.x - cam.x, y1 = e.z - e.y - e.h * .55, L = Math.max(1, Math.abs(x1 - x0)); ctx.globalCompositeOperation = 'lighter';
    for (let r = 0; r < 3; r++) { ctx.strokeStyle = ['rgba(255,60,90,.55)', 'rgba(200,30,110,.42)', 'rgba(255,170,180,.5)'][r]; ctx.lineWidth = [4, 7, 2][r]; ctx.beginPath(); for (let k = 0; k <= 14; k++) { const u = k / 14, w = Math.sin(u * Math.PI) * Math.min(14, L * .1), X = x0 + (x1 - x0) * u, Y = y0 + (y1 - y0) * u + Math.sin(u * 9 + t * 22 + r * 2.1) * w; if (k) ctx.lineTo(X, Y); else ctx.moveTo(X, Y); } ctx.stroke(); }
    ctx.globalCompositeOperation = 'source-over'; pxRing(x1, y1 + e.h * .1, 26 + 3 * Math.sin(t * 18), 9, 3, '255,90,120', .7); pxRing(x1, y1 - e.h * .12, 22 + 3 * Math.sin(t * 18 + 2), 8, 2, '255,150,170', .55);
  } else {
    const mx = P.x - cam.x + f * 24, my = P.z - P.y - 52; glow(mx + f * 9, my, 13 + 2 * Math.sin(t * 14), '230,20,50', .26);
    for (let k = 0; k < 9; k++) { const u = (t * 1.5 + k / 9) % 1, X = mx + f * (13 - 11 * u), Y = my - 4 + 4 * u + Math.sin(k * 2.3 + t * 11) * 1.6, n = k % 3 ? 2 : 3; ctx.fillStyle = k % 2 ? '#d8162f' : '#ff5a68'; ctx.fillRect(Math.round(X), Math.round(Y), n, n); }      // from its neck to his mouth
    ctx.globalCompositeOperation = 'lighter'; for (let k = 0; k < 7; k++) { const u = (t * .9 + k / 7) % 1; ctx.fillStyle = `rgba(255,60,80,${.5 * (1 - u)})`; ctx.fillRect(Math.round(P.x - cam.x - f * 6 + Math.sin(k * 2.4 + t * 2) * 20), Math.round(P.z - P.y - 8 - u * 92), 3, 3); }
  }
  ctx.restore();
}
// THE SWARM: a bat for everybody on the screen. It flies there by itself, bites, and does not let go
function swarm() {
  const c = P.c.special, life = c.duration + P.up.specDur; let i = 0; AU.sfx('batswarm'); cam.shake = Math.max(cam.shake, 5); addFx('ring', P.x, P.z, 20, { dur: .6, col: '230,30,60', r: 170 });
  for (const e of enemies) { if (e.dead || e.spawnT > 0 && !e.rival || e.x < cam.x - 20 || e.x > cam.x + W + 20) continue; const s = e.x >= P.x ? 1 : -1; vbats.push({ e, x: P.x + P.face * rnd(4, 26), z: P.z, y: rnd(44, 74), vx: s * rnd(60, 200), vy: rnd(120, 320), t: 0, wait: i++ * .035, st: 'fly', face: s, life, tk: rnd(0, .3), ox: rnd(-.24, .24), oy: rnd(.52, .84), side: Math.random() < .5 ? 1 : -1, seed: rnd(0, 6) }); }
  if (!i) for (let k = 0; k < 4; k++) vbats.push({ e: null, x: P.x, z: P.z, y: rnd(50, 80), vx: rnd(-260, 260), vy: rnd(160, 320), t: 0, wait: k * .05, st: 'leave', out: 0, face: k % 2 ? 1 : -1, seed: k });
}
function updVBats(dt) {
  const c = P.c.special;
  for (const b of vbats) {
    if (b.wait > 0) { b.wait -= dt; continue; } b.t += dt;
    if (b.st === 'mote') continue; if (b.st !== 'leave' && (!b.e || b.e.dead || P.hp <= 0 || b.life <= 0)) { b.st = 'leave'; b.out = 0; b.vx = rnd(-160, 160); b.vy = rnd(140, 260); }
    if (b.st === 'leave') { b.out += dt; b.x += b.vx * dt; b.y += b.vy * dt; b.face = b.vx < 0 ? -1 : 1; continue; }
    const e = b.e, tx = e.x + b.ox * e.w, ty = e.y + e.h * b.oy;
    if (b.st === 'fly') {      // out and up first, then harder and harder towards its victim
      const pull = Math.min(1, b.t * 2.6), dx = tx - b.x, dy = ty - b.y, dz = e.z - b.z, L = Math.hypot(dx, dy, dz) || 1, v = c.speed * (.7 + b.t * .8), k = Math.min(1, 9 * pull * dt); b.vx += (dx / L * v - b.vx) * k; b.vy += (dy / L * v - b.vy) * k; b.x += b.vx * dt; b.y += b.vy * dt + Math.sin(b.t * 15 + b.seed) * 60 * dt; b.z += dz * Math.min(1, 5 * pull * dt); b.face = b.vx < 0 ? -1 : 1;
      if (L < 20 + v * dt || b.t > 2.2) { b.st = 'latch'; b.face = b.side; AU.sfx('nip', 1.15, .7); spill(tx, e.z, ty, 5); }
      continue;
    }
    b.x = tx - b.side * 9; b.y = ty; b.z = e.z; b.life -= dt; b.tk += dt;
    if (b.tk >= c.tick) {
      b.tk -= c.tick; const dmg = c.dps * c.tick * might(), was = e.hp; if (e.air || !hurtEnemy(e, dmg, { quiet: true, noKb: true, col: '#ff7a86' })) continue; e.flash = 0; const h = Math.min(dmg, Math.max(0, was)) * c.heal;
      for (let k = 0; k < 2; k++) motes.push({ x: tx + rnd(-6, 6), z: e.z, y: ty + rnd(-6, 6), vx: rnd(-90, 90), vy: rnd(40, 170), t: -k * .08, h: h / 2 });
    }
  }
  vbats = vbats.filter(b => b.st !== 'leave' || b.out < .5);
}
let motes = [];      // drops of stolen blood on their way back to him. Each heals him as it arrives
function updMotes(dt) {
  for (const m of motes) { m.t += dt; if (m.t < 0) continue; const dx = P.x - m.x, dy = P.y + 48 - m.y, dz = P.z - m.z, L = Math.hypot(dx, dy, dz) || 1, v = 240 + 620 * m.t, k = Math.min(1, (2 + 11 * m.t) * dt); m.vx += (dx / L * v - m.vx) * k; m.vy += (dy / L * v - m.vy) * k; m.x += m.vx * dt; m.y += m.vy * dt; m.z += dz * Math.min(1, 6 * dt); if (L < 18 || m.t > 2) { m.gone = true; if (P.hp > 0) { const a = Math.min(P.maxHp - P.hp, m.h); P.hp += a; P.sipped = (P.sipped || 0) + a; } } }
  motes = motes.filter(m => !m.gone); P.sipT = (P.sipT || 0) + dt; if (P.sipped >= 1 && P.sipT > .8) { addText(P.x, P.z, 70, '+' + Math.round(P.sipped), '#6f6'); P.sipped = 0; P.sipT = 0; }
}
function motesDraw() {
  if (!motes.length) return; ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (const m of motes) { if (m.t < 0) continue; const x = m.x - cam.x, y = m.z - m.y, L = Math.hypot(m.vx, m.vy) || 1; for (let k = 4; k > 0; k--) { ctx.fillStyle = `rgba(255,40,60,${.2 - k * .035})`; ctx.fillRect(Math.round(x - m.vx / L * k * 6) - 2, Math.round(y + m.vy / L * k * 6) - 2, 5, 5); } ctx.fillStyle = 'rgba(255,40,64,.4)'; ctx.fillRect(Math.round(x) - 4, Math.round(y) - 4, 9, 9); }
  ctx.globalCompositeOperation = 'source-over'; for (const m of motes) { if (m.t < 0) continue; const x = Math.round(m.x - cam.x), y = Math.round(m.z - m.y); ctx.fillStyle = '#e01c38'; ctx.fillRect(x - 2, y - 2, 5, 5); ctx.fillStyle = '#ff9aa4'; ctx.fillRect(x - 1, y - 2, 2, 2); } ctx.restore();
}
const BATS = () => P.skin ? 'vbat_v' : 'vbat', BATC = () => P.skin ? '226,234,255' : '200,20,50';      // black and red, or white with his other look
function vbatDraw(b) {
  if (b.wait > 0 || b.e && b.e.air) return; const x = b.x - cam.x, y = b.z - b.y, on = b.st === 'latch', al = b.st === 'leave' ? clamp(1 - b.out / .5, 0, 1) : 1; if (!on) glow(x, y, 24, BATC(), .2 * al); else glow(x, y, 18 + 4 * Math.sin(b.t * 12), P.skin ? BATC() : '230,20,50', .22);
  drawSpr(BATS(), on ? 'latch' : 'fly', frameAt('vbat', on ? 'latch' : 'fly', b.t + b.seed), x, y, b.face < 0, { alpha: al });
}
// the thirstier he is, the darker the red mist about him
function thirstDraw() {
  const q = thirst(), t = G.clock; if (q < .3 || P.state === 'down') return; const k = (q - .3) / .7, x = P.x - cam.x, y = P.z - P.y; ctx.save(); lightPool(x, P.z, 60 + 20 * k, 15 + 5 * k, '150,8,30', .5 * k); lightPool(x, y - 46, 50 + 16 * k, 66 + 10 * k, '190,12,40', .4 * k + .05 * Math.sin(t * 6));
  for (let i = 0; i < 9; i++) { const u = (t * (.5 + k * .5) + i / 9) % 1; ctx.fillStyle = `rgba(${i % 2 ? '224,30,56' : '120,8,30'},${.7 * k * Math.sin(u * Math.PI)})`; ctx.fillRect(Math.round(x + Math.sin(i * 2.4 + t * 1.6) * (26 + 8 * u)), Math.round(y - 4 - u * 100), i % 3 ? 3 : 4, i % 3 ? 3 : 4); }
  ctx.restore();
}
// after-images: Juno's whole combo leaves them, and Jracula once he is really thirsty
function afterImages(dt) {
  const L = P.ghosts || (P.ghosts = []); for (const g of L) g.t += dt; while (L.length && L[0].t > .2) L.shift();
  const a = P.act, on = P.id === 'juno' && (a && a.type === 'melee' && !a.air) || !a && P.flipT > 0 && P.y > 0 || P.id === 'jracula' && thirst() > .335 && (P.moving || a && a.type === 'melee') || !!P.leap; if (!on || !P.shown) return; P.ghT = (P.ghT || 0) - dt; if (P.ghT > 0) return; P.ghT = P.id === 'juno' ? .034 : .05; L.push({ id: lookOf(), x: P.x, z: P.z, y: P.y, an: P.shown[0], fi: P.shown[1], f: P.face, t: 0 });
}
// NINJA TACTICS: whatever he does, dark grey shadows of himself trail behind him. v = how fast one drifts away (standing blows need it, or he would hide them), dur = how long it lasts
const SHADE = 'rgba(88,88,104,.95)', shadeOf = (v, dur) => ({ id: P.shown[3], an: P.shown[0], fi: P.shown[1], flip: P.shown[2], x: P.x, z: P.z, y: P.y, v, t: 0, dur });
function shades(dt) {
  const L = P.shades || (P.shades = []); for (const g of L) g.t += dt; for (let i = L.length; i--;) if (L[i].t >= L[i].dur) L.splice(i, 1);
  if (!hasPerk('evade') || !P.shown || P.hidden || P.out || P.dv || P.frogT > 0 || P.state === 'down' || !(P.moving || P.act && P.act.type !== 'win' || P.y > 0)) return;
  P.shT = (P.shT || 0) - dt; if (P.shT > 0) return; P.shT = .06; L.push(shadeOf(P.moving || P.act && P.act.type === 'dash' ? -P.face * 20 : -P.face * 95, .4));
}
function shadesDraw() { for (const g of P.shades || []) if (g.t > .02) drawSpr(g.id, g.an, g.fi, g.x + g.v * g.t - cam.x, g.z - g.y, g.flip, { tint: SHADE, alpha: .8 * (1 - g.t / g.dur) }); }
function ghostsDraw() { const c = P.id === 'juno' ? 'rgba(214,34,58,.8)' : P.id === 'jracula' ? 'rgba(120,10,34,.85)' : 'rgba(214,228,255,.8)'; for (const g of P.ghosts || []) if (g.t > .02) drawSpr(g.id, g.an, g.fi, g.x - cam.x, g.z - g.y, g.f < 0, { tint: c, alpha: .4 * (1 - g.t / .2) }); }
// ------------------------------------------------------------------ Jerome
// HOLY ARMY: angels come down in shafts of light around him and fight until his Ultimate runs out, each on a target of its own
const POSTS = [[86, -26], [-78, 16], [150, 18], [-146, -20], [28, 34], [-24, -44], [214, -10], [-206, 10]], DROP = .55, RISE = .75;      // where they land and where they wait when there is nobody to fight: [ahead of him, depth]
function callArmy(wait) {
  angels = angels.filter(a => a.own); for (let i = 0; i < P.c.special.angels + skN('heavenhost', 'n'); i++) { const q = POSTS[i % POSTS.length]; angels.push({ i, spr: i % 2 ? 'angel_spear' : 'angel', x: clamp(P.x + P.face * q[0], cam.x + 40, cam.x + W - 40), z: clamp(P.z + q[1], ZMIN + 4, ZMAX - 4), y: 470, face: i % 2 ? -P.face : P.face, t: -wait - i * .11, at: rnd(0, 2), cd: rnd(0, .25), atk: null, tg: null, moving: false, leave: null }); }
}
function updAngels(dt) {
  const c = P.c.special;
  for (const a of angels) {
    const o = a.t; a.t += dt; a.at += dt; a.cd -= dt; a.moving = false; if (a.t < 0) continue;
    if (a.leave != null) { a.leave += dt; a.y += (40 + 1100 * a.leave) * dt; continue; }
    if (o < 0) AU.sfx('swoop', .8, .7);
    if (a.t < DROP) { const q = a.t / DROP; a.y = 470 * (1 - q) * (1 - q * .4); continue; }
    if (o < DROP) { a.y = 0; AU.sfx('holyhit', .8, .8); addFx('ring', a.x, a.z, 4, { dur: .45, col: '255,220,100', r: 74 }); for (let k = 0; k < 8; k++) addFx('glint', a.x + rnd(-14, 14), a.z + 1, rnd(4, 40), { dur: rnd(.3, .6), vx: rnd(-90, 90), vy: rnd(40, 150) }); }
    if (P.buff <= 0 && !a.own || P.hp <= 0) { a.leave = 0; a.atk = null; addFx('ring', a.x, a.z, 4, { dur: .4, col: '255,220,100', r: 54 }); continue; }
    const ok = e => e && !e.dead && !(e.spawnT > 0) && !e.air && !e.cut;
    if (!a.atk && (!ok(a.tg) || (a.look = (a.look || 0) - dt) <= 0)) {      // the nearest enemy, but rather one that nobody else is fighting
      a.look = .5; let bd = 1e9; const old = a.tg; a.tg = null;
      for (const e of enemies) { if (!ok(e) || e.x < cam.x - 20 || e.x > cam.x + W + 20) continue; const d = Math.abs(e.x - a.x) + Math.abs(e.z - a.z) * 1.4 - (e === old ? 60 : 0) + (e.boss ? 40 : 170) * angels.filter(q => q !== a && q.tg === e).length; if (d < bd) { bd = d; a.tg = e; } }
    }
    const go = (tx, tz, ty) => { const dx = tx - a.x, dz = tz - a.z; if (Math.abs(dx) > 4) { a.x += sgn(dx) * Math.min(Math.abs(dx), c.speed * dt); a.moving = Math.abs(dx) > 10; } a.z += clamp(dz, -c.speed * .7 * dt, c.speed * .7 * dt); a.y += clamp(ty - a.y, -220 * dt, 220 * dt); }, e = a.tg;
    if (a.atk) {
      a.atk.t += dt;
      if (!a.atk.hit && a.atk.t >= .26) { a.atk.hit = true; let n = 0; for (const q of enemies) { const dx = (q.x - a.x) * a.face; if (ok(q) && dx > -14 && dx < c.reach + q.w / 2 && Math.abs(q.z - a.z) < c.depth && Math.abs(q.y - a.y) < 70) { hurtEnemy(q, c.damage * might(), { srcX: a.x, kb: 130, col: '#ffe27a', snd: 'holyhit', quiet: n++ > 1, pet: true }); if (a.own && n === 1 && P.hp > 0) heal(skN('guardangel', 'heal')); if (sk('heavenhost') && !a.own) anoint(q); } } }
      if (a.atk.t >= .5) { a.atk = null; a.cd = Math.max(.05, c.attackEvery - .5) * rnd(.85, 1.15); }
    } else if (e) {
      const s = sgn(a.x - e.x) || -a.face, near = e.w / 2 + 34; go(e.x + s * near, e.z + (a.i % 3 - 1) * 5, e.y > 30 ? e.y : 0); a.face = e.x > a.x ? 1 : -1;
      if (a.cd <= 0 && Math.abs(e.x - a.x) < near + 14 && Math.abs(e.z - a.z) < 18 && Math.abs(e.y - a.y) < 50) { a.atk = { t: 0, hit: false }; AU.sfx(a.i % 2 ? 'thrust' : 'slash', 1.2, .5); }
    } else { const q = POSTS[a.i % POSTS.length]; go(P.x + P.face * q[0], clamp(P.z + q[1], ZMIN + 4, ZMAX - 4), 0); a.face = a.moving ? (P.x + P.face * q[0] > a.x ? 1 : -1) : P.face; }
  }
  angels = angels.filter(a => a.leave == null || a.leave < RISE);
}
function angelDraw(a) {
  if (a.t < 0) return; const drop = a.t < DROP, x = a.x - cam.x, up = a.leave != null, an = drop || up ? 'descend' : a.atk ? 'swing' : a.moving ? 'walk' : 'stand', sn = a.spr + sfx(P), fr = SP[sn].anims[an].frames, f = a.atk && an === 'swing' ? Math.min(fr - 1, Math.floor(a.atk.t / .5 * fr)) : frameAt(sn, an, a.at);
  const k = drop ? 1 : up ? 1 - a.leave / RISE : clamp(1 - (a.t - DROP) / .35, 0, 1);      // the shaft of light they come and go in
  if (k > 0) { for (const [w, c, al] of [[50, '255,206,80', .16], [30, '255,226,130', .22], [12, '255,250,215', .5]]) { ctx.fillStyle = `rgba(${c},${al * k})`; ctx.fillRect(Math.round(x - w / 2), 0, w, Math.round(a.z)); ctx.beginPath(); ctx.ellipse(x, a.z, w * .9, w * .28, 0, 0, 7); ctx.fill(); } }
  if (!up) { ctx.fillStyle = 'rgba(0,0,0,.28)'; ctx.beginPath(); ctx.ellipse(x, a.z, 17, 5, 0, 0, 7); ctx.fill(); ctx.fillStyle = 'rgba(255,214,90,.2)'; ctx.beginPath(); ctx.ellipse(x, a.z, 30, 9, 0, 0, 7); ctx.fill(); }
  glow(x, a.z - a.y - 50, 50, '255,214,90', .16); drawSpr(sn, an, f, x, a.z - a.y - 4 - 2 * Math.sin(a.at * 3.4), a.face < 0, { alpha: up ? clamp(k * 1.6, 0, 1) : 1 });
}
function sendBolt(y, v, dmg) { const r = P.c.range, f = P.face; shots.push({ x: P.x + f * 46, z: P.z, y, vx: f * v, vy: 0, g: 0, dmg: dmg * (1 + skN('guidinglight', 'dmg')), thru: skN('guidinglight', 'pierce'), type: 'holybolt', life: 3, maxD: r.maxDistance, dist: 0, t: 0 }); addFx('holyburst', P.x + f * 42, P.z + 1, y, { dur: .18, scale: .16 }); AU.sfx('holybolt'); }      // Jerome's ordinary shot: a bolt of light
// CHANT: waves of holy light around him, each healing him a little
function updChant(a) {
  const c = P.c.smelee, gap = (c.duration - c.startAt) / c.pulses;
  if (!a.fired) { a.fired = true; AU.sfx('chant'); aoes.push({ kind: 'chant', follow: true, t: 0, dur: c.duration, ticks: 0, n: 0, step: 1, tt: 0, r: c.radius }); }
  while (a.n < c.pulses && a.t >= c.startAt + a.n * gap) {
    a.n++; heal(P.maxHp * c.heal / c.pulses); addFx('ring', P.x, P.z, 4, { dur: .42, col: '255,220,100', r: c.radius * 1.05 }); for (let k = 0; k < 5; k++) addFx('cross', P.x + rnd(-c.radius, c.radius) * .8, P.z + rnd(-c.depth, c.depth) * .7, rnd(4, 24), { dur: rnd(.6, .9), s: rnd(0, 1) < .4 ? 3 : 2 });
    if (aoeHit(P.x, P.z, c.radius, c.depth, c.damage * might(), { kb: 70, snd: 'holyhit', direct: a.n === 1 })) cam.shake = Math.max(cam.shake, 3);
  }
}
function chantFloor(a) { const g = 1 - Math.pow(1 - Math.min(1, a.t / .22), 2), k = clamp((a.dur - a.t) / .2, 0, 1), x = P.x - cam.x; glow(x, P.z - P.y - 44, 84 * g, '255,214,90', .26 * k); drawSpr('sanctum', 'fx', loopFx('sanctum', a.t), x, P.z, false, { scale: PX * g * a.r / 150, alpha: k }); }
// Jragon's Ultimate: the axe splits the ground, and a wave of lava rolls in from behind him and over the whole stage. Everybody it reaches is hit once and set on fire (a boss loses at most bossMaxPct of his health)
function jragonSlam() {
  const c = P.c.special, f = P.face, x = P.x + f * 62; hitStop('finisher'); AU.sfx('slam'); AU.sfx('rootChop', .7); AU.sfx('tide', .8); breakGround(x, P.z + 2, .95); cam.shake = Math.max(cam.shake, 20);
  addFx('ring', x, P.z, 4, { dur: .6, col: '255,110,40', r: 230 }); addFx('ring', x, P.z, 4, { dur: .9, col: '255,190,90', r: 380, delay: .1 });
  aoes.push({ kind: 'lava', t: 0, wait: c.wait, dir: f, x: f > 0 ? cam.x - 30 : cam.x + W + 30, dur: c.wait + (W + 560) / c.speed, hit: new Set(), dmg: c.damage * might(), more: P.up.specDur });
}
function updLava(a, dt) {
  const c = P.c.special; a.t += dt; if (a.t < a.wait) return; const old = a.x, d = a.dir; a.x += d * c.speed * dt; cam.shake = Math.max(cam.shake, 3); if (!a.sfx) { a.sfx = true; AU.sfx('flames', .7); AU.sfx('tide', .65); }
  for (let k = 0; k < 2; k++) if (Math.random() < dt * 50) addFx('cinder', a.x - d * rnd(0, 170), rnd(ZMIN, ZMAX), rnd(20, 96), { dur: rnd(.5, 1.1), vx: d * rnd(60, 320), vy: rnd(60, 300) });
  const front = a.x + d * 20;
  for (const e of enemies) {
    if (e.dead || e.spawnT > 0 || e.air || e.cut || a.hit.has(e) || e.y > c.height || (e.x - front) * d > e.w * .4 || (e.x - old) * d < -(c.band || 260)) continue; a.hit.add(e);
    hurtEnemy(e, e.boss ? Math.min(a.dmg, e.maxHp * c.bossMaxPct) : a.dmg, { srcX: a.x - d * 60, kb: 420, col: '#ffa040', snd: 'burn' }); ignite(e, 1, a.more); if (!e.dead && !e.boss && !e.isBat) e.stun = Math.max(e.stun, c.stun);
    for (let k = 0; k < 9; k++) addFx('cinder', e.x + rnd(-16, 16), e.z + 1, rnd(10, 80), { dur: rnd(.4, .9), vx: d * rnd(20, 240), vy: rnd(80, 320) });
  }
}
// Jaggy's Command: the wolf nearest to the closest enemy in front of him (or behind him, if there is nobody in front) leaps at it. It bites once, then goes on fighting as it likes. Werewolf mode halves the cooldown. With his Special ranged attack the whole pack goes (all)
function cmdTarget() {
  let b = null, bd = 1e9; for (const e of enemies) { if (e.dead || e.spawnT > 0 || e.air || e.cut || e.x < cam.x - 10 || e.x > cam.x + W + 10) continue; const d = Math.abs(e.x - P.x) + Math.abs(e.z - P.z) * 1.5 + ((e.x - P.x) * P.face >= 0 ? 0 : 1e5); if (d < bd) { bd = d; b = e; } } return b;
}
function doCommand(all, at) {
  const tg = at || cmdTarget(), c = P.c.command; if (!tg) return;
  const own = !all; if (sk('packleader')) all = true; if (own && !G.dev) P.cmdCd = c.cooldown * Math.max(B.dogs.cmdCooldownFloor, 1 - P.up.cmd) * (isWW() ? c.wwCooldownMult : 1);
  let pack = dogs; if (!all) { const far = d => Math.hypot(tg.x - d.x, tg.z - d.z) + (d.cmd ? 1e4 : 0); pack = dogs.length ? [dogs.reduce((a, b) => far(b) < far(a) ? b : a)] : []; }
  pack.forEach(d => { d.cmd = { e: tg, t: 0, d0: Math.hypot(tg.x - d.x, tg.z - d.z) || 1 }; d.y = 0; d.back = false; });
  AU.sfx('wolfCommand', isWW() ? .93 : 1); if (all) addText(P.x, P.z, 100, 'ATTACK', '#ffd24a');
}
const jonesSword = () => P && P.id === 'jones' && P.spell === 'sword' && P.buff > 0;
const OLDNAMES = { fireball: 'Fireball', sword: 'Spell Sword', earthquake: 'Earthquake', blizzard: 'Blizzard', beam: 'Arcane Laser', nature: 'Nature Shield' }, SPELL_NAMES = { fireball: 'FIREBALL', sword: 'SPELL SWORD', earthquake: 'EARTHQUAKE', blizzard: 'BLIZZARD', beam: 'ARCANE LASER', nature: 'NATURE SHIELD' }, SPELL_COLS = { fireball: '#ff9a3a', sword: '#8fd0ff', earthquake: '#d8a868', blizzard: '#a8e0ff', beam: '#ee8cff', nature: '#8fdc5a' };
// CASTING: while the Ultimate button is held he stands with his staff raised and glowing. Left or right throws a fireball that way, up is the blizzard, down the earthquake, melee draws the spell sword, ranged is the arcane laser, block the nature shield; letting go casts nothing. Each spell costs half the bar
const AIM = { l: 'fireball', r: 'fireball', u: 'blizzard', d: 'earthquake' }, swordR = () => P.c.spells.spellSword.reachMult * (sk('runeblade') ? skN('runeblade', 'reach') : 1), spellCost = () => P.c.spells.cost - (P.cheapSp ? skN('overflow', 'less') : 0), spellsLeft = () => Math.floor((G.dev ? P.powerMax : P.power) / costOf(spellCost()) + .001);
function aimSpell(I, canAct, tapM, tapR, tapB) {
  const a = P.act, X = Math.abs(I.ax), Z = Math.abs(I.az), d = Math.max(X, Z) < .55 ? '' : X >= Z ? I.ax < 0 ? 'l' : 'r' : I.az < 0 ? 'u' : 'd';
  if (a && a.type === 'aim') { P.dashQ = 0; if (!I.special) { P.act = null; return; } P.mBuf = 0; if (tapM || tapR || tapB) { castSpell(tapM ? 'sword' : tapR ? 'beam' : 'nature'); P.kHold = tapR; return; } if (d !== a.d) { a.d = d; if (d) { if (canPay(spellCost()) && (d === 'l' || d === 'r')) P.face = d === 'l' ? -1 : 1; castSpell(AIM[d]); } } return; }      // (a direction he was already walking in does not count until it is pressed again)
  if (I.special && canAct && P.y === 0 && P.state !== 'down' && !P.latch && (!a || a.type === 'block' || a.fired && !a.air && (a.type === 'melee' || a.type === 'range'))) { P.act = { type: 'aim', t: 0, dur: 1e9, at: 2, fired: true, d }; P.mBuf = 0; AU.sfx('cast', 1.5, .5); }
}
function castSpell(sp) {
  const cost = spellCost(); if (!pay(cost)) return; empWave(cost); cry(); P.cheapSp = false; if (sk('overflow')) P.freeSp = true; P.spK = sk('weaver') && P.lastSp && P.lastSp !== sp ? 1 + skN('weaver', 'more') : 1; P.lastSp = sp; if (sk('battlemage')) P.mageT = skN('battlemage', 'time');      // (Battle Mage: from now on the staff hits harder) Weaver of Elements: another spell than the last one is stronger. What does no damage lasts longer or protects better
  if (sp === 'beam') { const L_ = P.c.spells.beam; P.mBuf = 0; P.act = { type: 'cast', spell: sp, t: 0, dur: L_.duration, at: L_.hitAt, fired: false }; P.inv = Math.max(P.inv, L_.duration); AU.sfx('cast', 1.25); return; }
  const slam = sp === 'earthquake' || sp === 'blizzard', dur = slam ? .8 : .62;
  P.mBuf = 0; P.act = { type: slam ? 'slam' : 'cast', spell: sp, t: dur * .3, dur, at: slam ? .72 : .55, fired: false }; P.inv = Math.max(P.inv, dur); AU.sfx('cast', slam ? .75 : 1);
  addFx('ring', P.x, P.z, 20, { dur: .6, col: slam ? (sp === 'blizzard' ? '150,215,255' : '210,150,80') : (sp === 'fireball' ? '255,140,40' : sp === 'nature' ? '130,220,80' : '120,190,255'), r: 110 });
}
function doSpell(sp, half) {      // half = the second time, by the Archmage
  const S_ = P.c.spells, K = P.spK * (half || 1); if (!half && sk('archmage')) P.echo = { sp, t: skN('archmage', 'wait') }; if (half) { AU.sfx('cast', 1.3, .7); if (echoSpell(sp, half)) return; } else if (K > 1) { addText(P.x, P.z, 124, '+' + Math.round((K - 1) * 100) + '%', '#ffd24a', 15); AU.sfx('ready', 1.3, .6); } if (P.skin) addText(P.x, P.z, 104, OLDNAMES[sp], SPELL_COLS[sp], 27, true); else addText(P.x, P.z, 100, SPELL_NAMES[sp], SPELL_COLS[sp]);
  if (sp === 'fireball') {
    const f = S_.fireball; AU.sfx('fireball'); cam.shake = Math.max(cam.shake, 6);
    shots.push({ x: P.x + P.face * 34, z: P.z, y: 40, vx: P.face * f.speed, vy: 0, g: 0, dmg: f.damage * K * might(), type: 'fireball_big', pierce: true, burn: 1, hit: new Set(), hw: f.hitWidth, hd: f.hitDepth, life: 4, t: 0 });
  } else if (sp === 'sword') {
    P.buff = P.buffMax = S_.spellSword.duration * (skN('runeblade', 'time') || 1) + P.up.specDur; P.spell = 'sword'; P.swK = K; AU.sfx('energySword', .6); AU.sfx('unsheathe', 1.2); addFx('ring', P.x, P.z, 20, { dur: .8, col: '140,200,255', r: 180 }); addFx('poof', P.x, P.z, 0, { dur: .5 });
  } else if (sp === 'earthquake') quake(K !== 1 ? Object.assign({}, S_.earthquake, { damagePct: S_.earthquake.damagePct * K, bossDamagePct: S_.earthquake.bossDamagePct * K }) : null); else if (sp === 'beam') straightBeam(K !== 1 ? Object.assign({}, S_.beam, { damage: S_.beam.damage * K }) : S_.beam, 66);
  else if (sp === 'nature') { P.leafK = K; P.leafN = .3; P.leafT = P.leafMax = S_.nature.duration + P.up.specDur; AU.sfx('nature'); addFx('ring', P.x, P.z, 10, { dur: .7, col: '130,220,80', r: 150 }); addFx('ring', P.x, P.z, 40, { dur: .5, col: '200,250,140', r: 90, delay: .08 }); for (let k = 0; k < 22; k++) { const q = rnd(0, 6.28); addFx('leaf', P.x + Math.cos(q) * 16, P.z + 2, rnd(10, 80), { dur: rnd(.6, 1.2), vx: Math.cos(q) * rnd(60, 190), vy: rnd(20, 150), k: k % 3 }); } }
  else if (sp === 'blizzard') { P.chillT = P.chillMax = (S_.blizzard.duration + P.up.specDur) * K; P.chillTicks = Math.round(P.chillT); P.chillAcc = 0; AU.sfx('blizzard'); addFx('ring', P.x, P.z, 10, { dur: 1.0, col: '170,225,255', r: 520 }); addFx('ring', P.x, P.z, 10, { dur: 1.4, col: '210,240,255', r: 760, delay: .15 }); cam.shake = Math.max(cam.shake, 5); }
}
function leafCut() {      // Nature shield: the leaves cut whoever stands inside their circle
  const S_ = P.c.spells.nature, d = S_.damage * P.leafK * might(); let n = 0;
  for (const e of enemies) { if (e.dead || e.spawnT > 0 || e.air || Math.abs(e.x - P.x) > S_.radius + e.w * .3 || Math.abs(e.z - P.z) > S_.depth || Math.abs(e.y - P.y) > 90) continue; if (!hurtEnemy(e, d, { quiet: true, noKb: true, col: '#a6e84e' })) continue; n++; for (let k = 0; k < 3; k++) addFx('leaf', e.x + rnd(-10, 10), e.z + 2, e.y + e.h * rnd(.3, .8), { dur: rnd(.3, .55), vx: rnd(-90, 90), vy: rnd(20, 110), k }); }
  if (n) AU.sfx('gustHit', 1.3, .4);
}
function chillTick() {   // Blizzard: every second each enemy loses a % of its max health
  const b = P.c.spells.blizzard; AU.sfx('frost');
  for (const e of enemies) { if (e.dead || e.spawnT > 0 || e.air) continue; hurtEnemy(e, e.maxHp * (e.boss ? b.bossTickPct : b.tickPct), { quiet: true, noKb: true, col: '#8fd8ff' }); addFx('frostpop', e.x, e.z + 1, e.y + e.h * .45, { dur: .5, r: rnd(0, 6), s: e.sf || 1 }); }
}
function quake(q) {
  q = q || P.c.spells.earthquake; AU.sfx('earthRoll'); cam.shake = 22;
  addFx('ring', P.x, P.z, 6, { dur: .6, col: '210,160,90', r: 460 }); addFx('ring', P.x, P.z, 6, { dur: .95, col: '150,105,64', r: 780, delay: .08 });
  addFx('cracks', P.x, P.z, 0, { dur: 2.4 });
  for (let k = 0; k < 18; k++) { const a = k / 18 * Math.PI * 2 + rnd(-.16, .16), d = rnd(50, 330); addFx('shaft', P.x + Math.cos(a) * d, clamp(P.z + Math.sin(a) * d * .36, ZMIN - 6, ZMAX + 14), 0, { dur: rnd(.9, 1.6), delay: d / 900 + rnd(0, .1), w: rnd(16, 42) * (1.2 - d / 500), h: rnd(90, 190) * (1.15 - d / 560) }); }      // light from far below
  for (let k = 0; k < 15; k++) {      // slabs of floor thrown up in a wave that runs outwards from him, each in a burst of dust
    const a = k / 15 * Math.PI * 2 + rnd(-.2, .2), d = [90, 190, 300, 420][k % 4] * rnd(.85, 1.15), x = P.x + Math.cos(a) * d, z = clamp(P.z + Math.sin(a) * d * .36, ZMIN - 4, ZMAX + 14), w = d / 900;
    fx.push({ kind: 'shard', v: 'abc'[k % 3], x, z, y: 0, t: 0, delay: w, dur: rnd(.75, 1.1), scale: (1.15 - d / 900) * rnd(.85, 1.15), face: Math.cos(a) < 0 ? -1 : 1 }); addFx('dust', x, z + 2, 0, { dur: rnd(.7, 1), delay: w, scale: rnd(.8, 1.2), alpha: .42 });
  }
  for (let k = 0; k < 7; k++) addFx('dust', P.x + rnd(-90, 90), P.z + rnd(-22, 14), 0, { dur: rnd(.8, 1.1), delay: rnd(0, .12), scale: rnd(1, 1.4), alpha: .30 });
  for (let k = 0; k < 22; k++) fx.push({ kind: 'debris', x: P.x + rnd(-320, 320), z: P.z + rnd(-50, 50), y: 0, vx: rnd(-70, 70), vy: rnd(240, 540), t: 0, delay: rnd(0, .3), dur: 1.0, rot: rnd(0, 6), sc: rnd(.6, 1.9) });
  for (const e of enemies) {
    if (e.dead || e.spawnT > 0 || e.air || e.rival && e.y > 8 || e.x < cam.x - 10 || e.x > cam.x + W + 10) continue;      // (in Versus a jump gets you over it)
    const dir = sgn(e.x - P.x) || P.face; hurtEnemy(e, e.maxHp * (e.boss ? q.bossDamagePct : q.damagePct), { srcX: P.x - dir, kb: q.knockback, snd: 'rockHit' });
    if (!e.dead && !e.isBat) { if (e.boss) e.kx = dir * q.knockback * q.bossKnockbackFactor; else e.stun = Math.max(e.stun, .5); }
  }
}

// ------------------------------------------------------------------ v9: jump attacks, explosions and combination attacks
// hit every enemy inside an ellipse (rx wide, rz deep, plus half the enemy's width); o.hit = Set so one enemy is only hit once, o.stun, o.bossKb
function aoeHit(cx, cz, rx, rz, dmg, o) {
  o = o || {}; let n = 0;
  for (const e of enemies) {
    if (e.dead || e.spawnT > 0 || e.air) continue;
    const dx = (e.x - cx) / (rx + e.w / 2), dz = (e.z - cz) / rz; if (dx * dx + dz * dz > 1) continue;
    if (o.hit) { if (o.hit.has(e)) continue; o.hit.add(e); }
    const ch = o.once ? !o.once.has(e) : !!o.charge; if (o.once) o.once.add(e);
    FLASKN = !!o.flask; hurtEnemy(e, dmg, { mel: o.mel, near: o.near, srcX: cx, kb: o.kb == null ? 200 : o.kb, charge: ch && !o.paid, direct: ch || o.direct, snd: o.snd, soft: o.soft }); FLASKN = false; n++; if (o.burn) ignite(e, o.burn);
    if (!e.dead && o.stun && !e.boss && !e.isBat) e.stun = Math.max(e.stun, o.stun);
    if (!e.dead && o.bossKb && e.boss) e.kx = (sgn(e.x - cx) || 1) * o.bossKb;
  }
  return n;
}
function explode(x, z, r, dmg, kind, paid) {
  AU.sfx(kind === 'grenade' ? 'blast' : 'boom'); cam.shake = Math.max(cam.shake, 7);
  const col = kind === 'fire' ? '255,120,40' : '255,200,90';
  if (kind === 'fire' && FLY && sk('moltencore')) addPool(x, z, sk('moltencore')); if (kind === 'grenade' && FLY && FLY.type === 'grenade' && sk('carpetbomb')) addPool(x, z, sk('carpetbomb')); addFx('blast', x, z, 14, { dur: .66, r, fire: kind === 'fire' }); addFx('ring', x, z, 6, { dur: .38, col, r: r * 1.5 });
  for (let k = 0; k < 16; k++) addFx('cinder', x + rnd(-r * .4, r * .4), z + rnd(-6, 6), rnd(10, 50), { dur: rnd(.4, .9), vx: rnd(-160, 160), vy: rnd(30, 200), delay: rnd(.02, .12) }); for (const d of [-1, 1]) addFx('dust', x + d * r * .7, z + 2, 0, { dur: .6, scale: r / 90, face: d });
  if (aoeHit(x, z, r, r * .75, dmg, { charge: !paid, direct: true, soft: paid, kb: 280, snd: kind === 'fire' ? 'emberHit' : 'burn', burn: kind === 'fire' ? 1 : 0 })) hitStop('blast');
}
function hitBoxOf(an) {   // the area the weapon really sweeps in this animation (measured on the 3D model, see sprites/layouts.js `hit`), x melee.reachMult to the front
  const H = SP[lookOf()].hit, suf = jonesSword() ? '_sw' : isWW() ? '_ww' : '', b = H[an + suf] || H[an], k = P.c.melee.reachMult || 1; return k === 1 ? b : [b[0], b[1] * k, b[2], b[3]];
}
function jumpMelee() {
  const c = P.c, m = c.jumpMelee, up = !!P.act.up, sw = jonesSword(), b = hitBoxOf(up ? 'jup' : 'jmelee'); let dmg = c.melee.damage * bladeK() * (up ? m.rise.damageMult : m.damageMult) * (1 + skN('skyward', 'dmg')) * might(), x1 = b[1], depth = up ? m.rise.depth : m.depth;
  if (sw) { const c3 = c.spells.spellSword; dmg *= c3.damageMult * P.swK; x1 *= swordR(); depth *= c3.areaMult; }
  if (isWW()) dmg *= c.special.damageMult; dmg *= craze('claw'); clawCost(); if (m.x1) x1 = Math.max(x1, m.x1);
  zones.push({ air: true, bx: [b[0], x1, up ? -m.rise.below : Math.max(-10, b[2] - 10), b[3]], x: P.x, z: P.z, hw: (x1 - b[0]) / 2, hd: depth, t: .16, delay: 0, dmg, hit: new Set(), charge: true, mel: true, stop: 'heavy', snd: meleeHit(), lift: up ? m.rise.launch : 0, spike: P.id === 'john' && !up && !bare() }); if (!up) downSlash();
  if (sw) { addFx('arc', P.x, P.z, P.y + 40, { face: P.face, dur: .28, R: x1, Ry: 86 }); }
  flurry(P.x + P.face * 30, P.z, P.y + (up ? 52 : 44), P.face, 0, up ? 1 : -.55, dmg);      // up the slope he is climbing, or down in front of him
}
function jumpRange(dmg) {   // every jump shot flies flat, to deal with flyers
  const r = P.c.jumpRange, f = P.face; let y = P.y + P.h * .6, best = 460;
  for (const e of enemies) { const dx = (e.x - P.x) * f; if (e.flyer && !e.dead && e.spawnT <= 0 && dx > 0 && dx < best && Math.abs(e.z - P.z) < 20) { best = dx; y = clamp(e.y + e.h * .5, P.y + 14, P.y + P.h); } }   // released level with the nearest flyer ahead (anywhere between his knees and the top of his head)
  if (P.id === 'jacques') return throwAnchor(P.c.range, false, dmg); if (P.id === 'jupiter') return sendJolt(y, r.speed, dmg); if (P.id === 'jasper') return throwItem(y, best < 460 ? best : 0); if (P.id === 'jackson') return crack(y);
  if (P.id === 'jerome') return sendBolt(y, r.speed, dmg);
  if (P.id === 'juno') return throwStar(y, r.speed, dmg, best < 460 ? best : 0); if (P.id === 'jracula') return sendBat(y, r.speed, dmg);
  if (P.id === 'john') { fireBolts({ x: P.x + f * 50, z: P.z, y, vx: f * r.speed, vy: 0, g: 0, dmg: dmg * (1 + skN('skyward', 'dmg')), type: 'quarrel', life: 2, sky: !!sk('skyward') }); AU.sfx('crossbow'); return; }
  if (P.id === 'jones') { r.spread.forEach(o => shots.push({ x: P.x + f * 48, z: P.z, y: y + o, vx: f * r.speed, vy: 0, g: 0, dmg, type: 'bolt', life: 2, maxD: r.maxDistance, dist: 0, t: 0 })); addFx('boltburst', P.x + f * 48, P.z + 1, y, { dur: .24, scale: .8 }); AU.sfx('bolt'); return; }
  if (P.id === 'jragon') { fireBalls({ x: P.x + f * 40, z: P.z, y, vx: f * r.speed, vy: 0, g: 0, dmg: r.damage * might(), type: 'fireball_big', sc: .7, splash: r.splash, life: 4, t: 0 }, true); AU.sfx('fireball', 1.2, .8); return; }
  if (P.id === 'jane') { shots.push(loaded({ x: P.x + f * 58, z: P.z, y, vx: f * r.speed, vy: 0, g: 0, dmg, type: 'bullet', life: 2 })); AU.sfx(P.buff > 0 ? 'machinegun' : 'rifle', 1.05); return; }
}
// RICOCHET BULLET: every 4th bullet is a glowing one. It glances off the first enemy it hits and finds a second one nearby
function loaded(s) { if (P.id === 'jane' && P.buff > 0) s.lit = true; if (sk('mastery') && s.type === 'quarrel') { s.thru = skN('mastery', 'pierce'); s.dmg *= 1 + skN('mastery', 'dmg'); } if (sk('ricochet') && s.type === 'bullet' && ++P.shotN >= skN('ricochet', 'every')) { P.shotN = 0; s.silver = true; } return s; }
function glanceOff(s, e) {
  const Q = B.skillOf.ricochet; let b = null, bd = 1e9; for (const o of enemies) { if (o === e || o.dead || o.spawnT > 0 || o.air || o.cut) continue; const dx = Math.abs(o.x - e.x), dz = Math.abs(o.z - e.z), d = Math.hypot(dx, dz * 1.4, (o.y - e.y) * .8); if (dx < Q.range && dz < Q.depth && o.x > cam.x - 10 && o.x < cam.x + W + 10 && d < bd) { bd = d; b = o; } }
  AU.sfx('ricochet'); for (let k = 0; k < 7; k++) addFx('glint', s.x, s.z + 2, s.y, { dur: rnd(.16, .34), vx: rnd(-190, 190), vy: rnd(-40, 210) }); if (!b) return;
  const dx = b.x - s.x, dz = b.z - s.z, dy = b.y + b.h * .55 - s.y, v = Math.hypot(s.vx, 0) * .85, t = Math.max(.05, Math.hypot(dx, dz) / v);      // it flies to where he stands now, and stays on him if he moves
  shots.push({ x: s.x, z: s.z, y: s.y, vx: dx / t, vz: dz / t, vy: dy / t, g: 0, dmg: s.dmg, type: 'bullet', life: t + .25, silver: true, lit: s.lit, off: e, to: b });
}
function nextFoe(x, z, y, hit) {      // the closest one nearby that has not been hit yet
  const Q = B.skillOf.bounceknife; let b = null, bd = 1e9; for (const o of enemies) { if (hit.has(o) || o.dead || o.spawnT > 0 || o.air || o.cut) continue; const dx = Math.abs(o.x - x), dz = Math.abs(o.z - z), d = Math.hypot(dx, dz * 1.4, (o.y + o.h * .5 - y) * .8); if (dx < Q.range && dz < Q.depth && o.x > cam.x - 10 && o.x < cam.x + W + 10 && d < bd) { bd = d; b = o; } } return b;
}
const ding = (x, z, y) => { AU.sfx('ricochet', 1.25, .7); for (let k = 0; k < 6; k++) addFx('glint', x, z + 2, y, { dur: rnd(.16, .32), vx: rnd(-170, 170), vy: rnd(-40, 190) }); };
function skip(s, e) {      // Bouncing Blades: a shuriken or a dart goes on to the next one, for full damage and with its poison
  const hit = s.past || new Set(); hit.add(e); const b = nextFoe(s.x, s.z, s.y, hit); if (!b) return; ding(s.x, s.z, s.y); const dx = b.x - s.x, dz = b.z - s.z, dy = b.y + b.h * .55 - s.y, t = Math.max(.06, Math.hypot(dx, dz) / (Math.abs(s.vx) * .85));
  shots.push({ x: s.x, z: s.z, y: s.y, vx: dx / t, vz: dz / t, vy: dy / t, g: 0, dmg: s.dmg, type: s.type, life: t + .25, t: s.t, to: b, past: hit, bn: s.bn - 1, pois: s.pois, root: s.root || s, vent: s.vent, vq: true });
}
function throwStar(y, sp, dmg, far) {      // it falls in an arc; far = how far off the flyer is that it is aimed at: thrown a little upwards, it comes down right on him
  const r = P.c.range, g = dropG(P.act && P.act.air ? 90 : y, r.maxDistance, sp), Q = sk('bladerain'); AU.sfx('starThrow');
  for (let i = 0; i < (Q ? Q.n : 1); i++) shots.push({ x: P.x + P.face * (44 - i * 8), z: clamp(P.z + (i ? i % 2 ? -Q.gap : Q.gap : 0), ZMIN, ZMAX), y, vx: P.face * sp, vy: far ? Math.min(150, g * far / sp / 2) : 0, g, dmg, type: 'shuriken', life: 3, t: 0, bn: skN('bounceknife', 'bounces'), pois: Q ? { time: Q.time, dps: Q.dps, slow: 0, weak: 0 } : null });
}
function comboFree() { return G.dev; }   // dev mode never pays
/* THE SPECIAL ATTACKS. P.c.smelee and P.c.srange say which `move` each fighter has and what it costs (js/balance.js); while it runs, P.act.mv is its name and P.act.k which of the two it is.
   whirl, swordthrow (John) | polekick, grenade (Jane) | zap, beam (Jones) | howl, ravage (Jaggy) | chant, holybeam (Jerome) | kunai, dart (Juno) | firespin, flame (Jragon) | burst, drain (Jracula) | anchorswing, anchorhook (Jacques) | bang, flask (Jasper) | lashes, lasso (Jackson) | strike, joltbeam (Jupiter) */
function trySpecial(k) {      // can he, and can he pay for it?
  const c = P.c[k], no = t => { if (P.emptyT <= 0) { P.emptyT = .5; AU.sfx('empty'); addText(P.x, P.z, 84, t, '#ffd24a'); } return false; };
  if (P.id === 'jacques' && (anchorOut() || P.anc)) return false; if (swordOut()) return no('No sword'); if (spAmmo(k) && !comboFree() && P.ammo < spAmmo(k)) return no('No shuriken'); if (c.move === 'ravage' && !leapTarget()) return no('No target'); if (!canPay(spCost(k))) return pay(spCost(k)); startCombo(k); return true;
}
function leapAt(a, c) {
  const e = leapTarget() || { x: P.x + P.face * 160, z: P.z, w: 30 }, d = sgn(e.x - P.x) || P.face; P.face = d; a.tg = e; a.x0 = P.x; a.z0 = P.z; a.x1 = clamp(e.x - d * (e.w * .5 + 22), cam.x + 26, cam.x + W - 26); a.z1 = clamp(e.z + 2, ZMIN, ZMAX); if ((a.x1 - a.x0) * d < 0) a.x1 = a.x0; a.fly = clamp(Math.hypot(a.x1 - a.x0, a.z1 - a.z0) / c.speed, .2, .6); a.dur = c.crouch + a.fly + c.land; a.high = c.high * clamp(Math.abs(a.x1 - a.x0) / 170, .35, 1) * (1 + .35 * clamp((Math.abs(a.x1 - a.x0) - 400) / 400, 0, 1)); AU.sfx(isWW() ? 'roar' : 'snarl', isWW() ? 1.5 : 1.3, .6); if (!sk('lonewolf')) doCommand(true, e);
}
function ownLeap() {      // Lone Wolf: there is nobody left to command, so he goes himself. A lighter Ravage that costs nothing
  if (P.y > 0) return; const Q = sk('lonewolf'), c = P.c.srange; P.mBuf = 0; P.chainT = 0; const a = P.act = { type: 'combo', k: 'srange', mv: 'ravage', t: 0, dur: 1, fired: false, n: 0, at: 2, light: Q.leap }; leapAt(a, c); if (!G.dev) P.cmdCd = Q.wait * (isWW() ? P.c.command.wwCooldownMult : 1); if (hasPerk('drake')) drakeShot();
}
function leapTarget() { const e = cmdTarget(); return e && ((e.x - P.x) * P.face >= 0 || Math.abs(e.x - P.x) < P.c.srange.range) ? e : null; }      // in front of him however far away, behind him only up to `range`
function startCombo(k) {
  k = k || 'smelee'; const c = P.c[k], mv = c.move; if (spAmmo(k) && !comboFree()) P.ammo -= spAmmo(k); if (mv !== 'drain') { const cost = spCost(k); pay(cost); empWave(cost); } if (P.id === 'jones') { P.freeSp = false; if (sk('overflow')) P.cheapSp = true; if (sk('battlemage')) P.mageT = skN('battlemage', 'time'); if (sk('chargedstaff')) P.chgN = skN('chargedstaff', 'hits'); }      // (Jracula pays for his grip when he has caught somebody)
  const a = P.act = { type: 'combo', k, mv, t: 0, dur: c.duration / (mv === 'flask' ? shotK() : 1), fired: false, n: 0, at: 2 }; P.mBuf = 0; P.chainT = 0; if (P.c.specialWait) P.spCd = c.duration + P.c.specialWait;      // John and Jane catch their breath after every Special attack
  if (mv === 'anchorhook') { a.dur = 99; a.anchor = true; a.preys = []; AU.sfx('anchorGrab', 1, .6); } else if (mv === 'anchorswing') AU.sfx('anchorGrab', 1, .6); else if (mv === 'strike') AU.sfx('boltcharge', 1.6, .6); else if (mv === 'joltbeam') AU.sfx('boltcharge', 1.9, .5); else if (mv === 'bang') AU.sfx('fuse'); else if (mv === 'flask') { a.item = P.flNext || pick(Object.keys(P.c.flasks)); AU.sfx('clink', 1.2, .5); } else if (mv === 'lashes' || mv === 'lasso') AU.sfx('ropeWhirl');
  if (mv === 'drain') { a.ph = 'reach'; a.prey = null; AU.sfx('grasp'); } else if (mv === 'howl') { AU.sfx('gale', isWW() ? .84 : 1); AU.sfx('alphaHowl', isWW() ? .94 : 1, .85); } else if (mv === 'swordthrow') AU.sfx('unsheathe', 1.15, .7); else if (mv === 'polekick') AU.sfx('rifleAir', .8);
  else if (mv === 'tornado') AU.sfx('cast', .9); else if (mv === 'holybeam') { AU.sfx('chant', 1.25, .7); a.sig = 1; } else if (mv === 'firespin') { AU.sfx('fireball', 1.2, .7); AU.sfx('axe', .9); } else if (mv === 'burst') { AU.sfx('cloak', .9); P.inv = Math.max(P.inv, c.out[0]); }
  else if (mv === 'ravage') leapAt(a, c);
}
function updCombo(a, dt) {
  const c = P.c[a.k], f = P.face, K = might() * (1 + skN('stormgaunt', 'dmg')), hitAt = c.windup || a.dur * (c.fireAt || c.hitAt || c.startAt || 0), go = !a.fired && a.t >= hitAt;
  switch (a.mv) {
    case 'whirl': {   // every full turn of the sword hits everything around him once
      const turn = c.duration / c.spins, Q = c.blades, m = Math.floor(a.t / turn * Q.directions);
      if (!a.nb) { a.nb = 0; a.cut = []; addFx('puff', P.x, P.z + 2, 2, { dur: .4, scale: 1.2 }); }
      for (; inFlurry() && a.nb <= m && a.nb < Q.directions * c.spins; a.nb++) {      // blades leave wherever the sword points: ahead of him, away from us, behind him, towards us. Each turn aims between the rows of the one before
        const n = Math.floor(a.nb / Q.directions), th = (a.nb % Q.directions + n / c.spins) / Q.directions * 2 * Math.PI, dx = Math.cos(th) * f, dz = -Math.sin(th) * .55; blades(P.x + dx * 60, P.z + dz * 60, 46, dx, dz, 0, P.c.melee.damage * c.damageMult * K, { n: Q.count, small: true, quiet: a.nb % 2 === 1, hit: a.cut[n] = a.cut[n] || new Set() });
      }
      while (a.n < c.spins && a.t >= (a.n + .5) * turn) { a.n++; if (aoeHit(P.x, P.z, c.radius, c.depth, P.c.melee.damage * c.damageMult * K, { direct: true, near: true, kb: a.n < c.spins ? 40 : c.knockback, snd: 'cut' }) && a.n === c.spins) hitStop('heavy'); AU.sfx('bladeWide', 1 + a.n * .12); cam.shake = Math.max(cam.shake, 3); }
      if (P.buff > 0) goldMotes(a, dt); break;
    }
    case 'swordthrow': {      // the sword leaves his hand: see updSword
      if (!go) break; a.fired = true; shots.push({ type: 'sword', ph: 'out', x: P.x + f * 44, y: P.y + 50, z: P.z, f, vx: f * c.speed, dist: 0, dmg: P.c.melee.damage * c.damageMult * K, hit: new Set(), t: 0, pt: 0, bt: 0, nb: 0, cut: null, life: 9 });
      AU.sfx('swordThrow', P.buff > 0 ? 1.3 : 1); cam.shake = Math.max(cam.shake, 3); addFx('dust', P.x - f * 20, P.z + 1, 0, { dur: .4, scale: .5, face: -f }); break;
    }
    case 'polekick': {      // round and round the rifle
      const turn = (c.duration - c.plant - .12) / c.turns; if (!a.fired && a.t >= c.plant * .55) { a.fired = true; AU.sfx('deepKick', .9); cam.shake = Math.max(cam.shake, 3); addFx('dust', P.x + f * 21, P.z + 1, 0, { dur: .45, scale: .5, face: f }); for (let k = 0; k < 4; k++) fx.push({ kind: 'debris', x: P.x + f * 21 + rnd(-8, 8), z: P.z + rnd(-4, 4), y: 0, vy: rnd(110, 220), t: 0, delay: 0, dur: .45, rot: rnd(0, 6), sc: rnd(.4, .8) }); }
      while (a.n < c.turns && a.t >= c.plant + (a.n + .35) * turn) { a.n++; const last = a.n === c.turns; if (aoeHit(P.x + f * 21, P.z, c.radius, c.depth, P.c.melee.damage * c.damageMult * K, { direct: true, near: true, kb: last ? c.knockback : 60, stun: c.stun + skN('steelboots', 'stun'), snd: 'deepKick' }) && last) hitStop('heavy'); AU.sfx('kickwhirl', 1 + a.n * .1); cam.shake = Math.max(cam.shake, 3); } break;
    }
    case 'anchorswing': updSwing(a, c, K); break;
    case 'anchorhook': updHook(a, c, K); return;
    case 'bang': updBang(a, c, K, dt); break;
    case 'lashes': updLashes(a, c, K); break;
    case 'lasso': updLasso(a, c, K, dt); return;
    case 'strike': case 'joltbeam': if (!a.fired) { a.mote = (a.mote || 0) - dt; if (a.mote <= 0) { a.mote = .045; const q = rnd(0, 6.28), d = rnd(24, 60); addFx('voltbit', P.x + (a.mv === 'strike' ? 0 : f * 34) + Math.cos(q) * d, P.z + 1, a.mv === 'strike' ? 108 + Math.abs(Math.sin(q)) * d * .7 : 44 + Math.sin(q) * d * .3, { dur: rnd(.1, .22), r: rnd(0, 6), s: rnd(8, 18), red: !!P.skin }); } } if (go) { a.fired = true; if (a.mv === 'strike') thunderstroke(c, K); else fireJolt(c, K); } break;
    case 'chant': updChant(a); break;
    case 'drain': updDrain(a, dt); return;
    case 'ravage': updRavage(a, c); return;
    case 'burst': updBurst(a, c); break;
    case 'tornado': if (!a.fired) { a.mote = (a.mote || 0) - dt; if (a.mote <= 0) { a.mote = .03; const q = rnd(0, 6.28), d = rnd(40, 80); addFx('windbit', P.x + f * 12 + Math.cos(q) * d, P.z + 1, 116 + Math.sin(q) * d * .5, { dur: .3, vx: -Math.cos(q) * d * 3, vy: -Math.sin(q) * d * 1.5 }); } }
      if (go) { a.fired = true; AU.sfx('palm'); AU.sfx('tornado'); addFx('ring', P.x + f * 46, P.z, P.y + 60, { dur: .26, col: '190,226,255', r: 54 }); cam.shake = Math.max(cam.shake, 7); aoes.push({ kind: 'gale', t: 0, dur: c.travel + .28, travel: c.travel, x: P.x + f * 30, z: P.z, face: f, len: c.range, d: c.depth, c, K, hit: new Set() }); if (hasPerk('ventdoll')) { dollSpeaks(); aoes.push({ kind: 'gale', t: -.1, dur: c.travel + .28, travel: c.travel, x: P.x - f * 36, z: P.z - 2, face: f, len: c.range, d: c.depth, c, K: K * PN().ventdoll.dmg, hit: new Set(), small: true }); } if (sk('stormeye')) { const Q = sk('stormeye'); aoes.push({ kind: 'eye', t: -c.travel * .7, dur: Q.time, n: 0, x: clamp(P.x + f * (30 + c.range * .62), cam.x + 40, cam.x + W - 40), z: P.z, face: f, K }); } addFx('dust', P.x + f * 84, P.z - 1, 0, { dur: .5, scale: .55, face: f }); } break;
    case 'holybeam': { if (!a.fired) { a.mote = (a.mote || 0) - dt; if (a.mote <= 0) { a.mote = .035; const q = rnd(0, 6.28), d = rnd(40, 90); addFx('cross', P.x + f * 36 + Math.cos(q) * d, P.z + 1, rnd(6, 40), { dur: rnd(.4, .8), s: rnd(0, 1) < .3 ? 3 : 2 }); } } if (go) { a.fired = true; straightBeam(c, 52, true); AU.sfx('heaven', 1.5, .5); cam.shake = Math.max(cam.shake, 6); addFx('ring', P.x + f * 50, P.z, 4, { dur: .5, col: '255,220,100', r: 150 }); addFx('holyburst', P.x + f * 58, P.z + 2, 50, { dur: .34, scale: .6 }); for (let k = 0; k < 14; k++) addFx('glint', P.x + f * 50, P.z + 2, 50, { dur: rnd(.25, .6), vx: f * rnd(-40, 300), vy: rnd(-120, 220) }); } break; }
    case 'firespin': {      // the burning axe leaves a ring of flames where it goes
      const u0 = .16, u1 = .72, N_ = 18; for (; a.n < N_ && a.t >= a.dur * (u0 + (u1 - u0) * a.n / N_); a.n++) { const q = -a.n / N_ * 6.283; addFx('flame', P.x + Math.cos(q) * f * c.radius * .86, P.z + Math.sin(q) * c.radius * .3, 0, { dur: rnd(.34, .5), scale: rnd(.72, .92) }); }
      if (Math.random() < dt * 40) { const q = -a.t / a.dur * 7 + rnd(-.4, .4); addFx('cinder', P.x + Math.cos(q) * f * 62, P.z + Math.sin(q) * 14, rnd(30, 56), { dur: rnd(.3, .6), vx: rnd(-60, 60), vy: rnd(40, 160) }); } if (!go) break;
      a.fired = true; AU.sfx('axeBig'); AU.sfx('flames', 1.2, .8); cam.shake = Math.max(cam.shake, 6); addFx('ring', P.x, P.z, 6, { dur: .4, col: '255,130,50', r: c.radius * 1.2 }); for (let k = 0; k < 22; k++) { const q = k / 22 * 6.28; addFx('cinder', P.x + Math.cos(q) * c.radius * .8, P.z + Math.sin(q) * 20, rnd(20, 60), { dur: rnd(.35, .8), vx: Math.cos(q) * rnd(60, 220), vy: rnd(30, 200) }); }
      if (aoeHit(P.x, P.z, c.radius, c.depth, P.c.melee.damage * c.damageMult * K, { direct: true, kb: c.knockback, stun: c.stun, snd: 'chop', burn: c.burn })) hitStop('finisher'); break;
    }
    default: if (go) { a.fired = true; fireSpecial(a, c, K); }
  }
  if (a.t >= a.dur) P.act = null;
}
function fireSpecial(a, c, K) {      // the ones that happen all at once
  const f = P.face;
  if (a.mv === 'kunai') throwKunai();
  else if (a.mv === 'flask') {
    P.flNext = null; shots.push({ type: 'flask', kind: a.item, power: 1, x: P.x + f * 40, z: P.z, y: P.y + 58, vx: f * c.vx, vz: 0, vy: c.vy, g: c.gravity, spin: f * 9, t: 0, life: 4 }); AU.sfx('labThrow', .9);
    for (const q of moreThrows()) shots.push({ type: 'flask', kind: pick(Object.keys(P.c.flasks)), power: q.k, x: P.x + f * 36, z: clamp(P.z + q.dz, ZMIN, ZMAX), y: P.y + 62, vx: f * c.vx * q.v, vz: 0, vy: c.vy, g: c.gravity, spin: f * 9, t: 0, life: 4, wait: q.w, hx: f * 36, hy: P.y, vq: true });
  }
  else if (a.mv === 'grenade') { const Q = sk('carpetbomb'); for (let i = 0; i < (Q ? 3 : 1); i++) shots.push({ x: P.x + f * 24, z: P.z + [0, -7, 7][i], y: P.y + 44, vx: f * c.vx + [0, -1, 1][i] * (Q ? Q.gap / .75 : 0) * f, vy: c.vy, g: c.gravity, dmg: c.damage * K, type: 'grenade', splash: c.radius * (1 + skN('heavynades', 'wide')), life: 3, t: 0 }); AU.sfx('grenade'); }
  else if (a.mv === 'dart') { shots.push({ x: P.x + f * 50, z: P.z, y: P.y + 62, vx: f * c.speed, vy: 0, g: 0, dmg: c.damage * K, type: 'dart', life: 2, t: 0, pois: c.poison, bn: skN('bounceknife', 'bounces') }); AU.sfx('blowdart'); addFx('puff', P.x + f * 48, P.z + 1, P.y + 60, { dur: .22, scale: .35 }); }
  else if (a.mv === 'zap') {
    AU.sfx('slam', 1.1, .9); AU.sfx('palm', .8); AU.sfx('skyStrike', 1.3, .6); cam.shake = Math.max(cam.shake, 10); addFx('crackhit', P.x + f * 30, P.z + 3, 0, { dur: .7, k: .5 }); for (let k = 0; k < 6; k++) fx.push({ kind: 'debris', x: P.x + f * 34 + rnd(-14, 14), z: P.z + rnd(-4, 8), y: 0, vx: rnd(-90, 90), vy: rnd(160, 340), t: 0, delay: 0, dur: .6, rot: rnd(0, 6), sc: rnd(.4, .9) }); addFx('ring', P.x + f * 30, P.z, 6, { dur: .45, col: '120,190,255', r: c.radius * 1.2 });
    aoes.push({ kind: 'zap', t: 0, dur: c.zapTime, step: c.zapTime / c.ticks, tt: 0, n: 0, ticks: c.ticks, dmg: c.damage * K, rx: c.radius, rz: c.depth, once: new Set(), ox: P.x + f * 30, oz: P.z, face: f });
  } else if (a.mv === 'flame') {   // flamethrower: lasts until its time runs out or he moves
    AU.sfx('fireball', .8, .8); const left = a.dur - a.t; aoes.push({ kind: 'flame', follow: true, t: 0, dur: left, step: c.tick, tt: 0, n: 0, ticks: Math.round(left / c.tick), dmg: c.dps * c.tick * K, len: c.length, d: c.depth, face: f, once: new Set(), off: c.mouth[0], hy: c.mouth[1] });
  } else if (a.mv === 'howl') {
    AU.sfx('gustHit', .76, .65); cam.shake = Math.max(cam.shake, 6); if (sk('callwild')) { P.wildT = skN('callwild', 'time'); addText(P.x, P.z, P.h + 22, 'CALL OF THE WILD', '#ff8a6a', 15); }
    for (let k = 0; k < 3; k++) addFx('ring', P.x, P.z, 24, { dur: .5, col: k === 1 ? '255,224,208' : '255,90,70', r: c.radius * (1 + k * .08), delay: k * .1 }); addFx('ring', P.x, P.z, 10, { dur: .9, col: '255,120,100', r: 620, delay: .12 });
    for (const e of enemies) {      // it reaches everybody, but the further off they are the less it does to them
      if (e.dead || e.spawnT > 0 || e.air || e.cut) continue; const k = Math.pow(1 - Math.min(1, Math.hypot(e.x - P.x, (e.z - P.z) * 1.4) / c.range), c.curve), v = q => c.far[q] + (c.near[q] - c.far[q]) * k, st = v('stun');
      hurtEnemy(e, v('damage') * K * (isWW() ? P.c.special.damageMult : 1), { direct: true, kb: v('knockback'), srcX: P.x, quiet: k < .12 }); if (e.dead) continue; if (e.boss) e.kx = (sgn(e.x - P.x) || 1) * v('knockback') * c.bossKnockbackFactor; else if (!e.isBat && st > .22) e.stun = Math.max(e.stun, st);
    }
  }
}
function goldMotes(a, dt) { a.mote = (a.mote || 0) - dt; if (a.mote > 0) return; a.mote = .03; const f = P.face; addFx('glint', P.x + f * rnd(10, 74), P.z + 1, rnd(24, 100), { dur: rnd(.25, .5), vx: rnd(-40, 40), vy: rnd(10, 90) }); }      // light coming off the golden blade
// JONES, Special ranged: a tornado runs out in front of him. The closer somebody stood, the harder he is hit and the further he is thrown
function updGale(a, dt) {
  a.t += dt; if (a.t < 0) return; const c = a.c, u = Math.min(1, a.t / a.travel), front = a.len * (1 - (1 - u) * (1 - u)); a.at = a.x + a.face * front;
  for (const e of enemies) {
    if (e.dead || e.spawnT > 0 || e.air || e.cut || a.hit.has(e) || a.t > a.travel + .05) continue; const dx = (e.x - a.x) * a.face; if (dx < -34 || dx > front + e.w * .4 || dx > a.len + 20 || Math.abs(e.z - a.z) > a.d + 6 || e.y > 130) continue; a.hit.add(e);
    const k = 1 - clamp(dx / a.len, 0, 1), v = q => c.far[q] + (c.near[q] - c.far[q]) * k; hurtEnemy(e, v('damage') * a.K, { direct: true, kb: v('knockback'), srcX: e.x - a.face * 40, snd: 'gustHit' }); if (e.boss && !e.dead) e.kx = a.face * v('knockback') * c.bossKnockbackFactor;
  }
  if (Math.random() < dt * 50 && u < 1) addFx('windbit', a.x + a.face * rnd(0, front), a.z + rnd(-14, 14), rnd(4, 100), { dur: rnd(.2, .4), vx: a.face * rnd(200, 420), vy: rnd(-20, 60) }); if (Math.random() < dt * 26 && u < 1) addFx('dust', a.at, a.z + 2, 0, { dur: .45, scale: .5, face: a.face, alpha: .7 });
}
// A straight beam to the edge of the screen: everybody in its line is hit at once. holy = Jerome's Holy Beam (dazes, bosses too, and marks), otherwise Jones' Arcane Laser (nothing but damage)
function straightBeam(c, ahead, holy) {
  const f = P.face, x0 = P.x + f * ahead; AU.sfx(holy ? 'lightbeam' : 'ray', holy ? 1 : 1.3); if (!holy) AU.sfx('lightbeam', .7, .5); cam.shake = Math.max(cam.shake, 6); aoes.push({ kind: 'light', arcane: !holy, pal: palOf(P), t: 0, dur: c.time, ticks: 0, n: 0, step: 1, tt: 0, x: x0, y: 50, z: P.z, face: f, follow: true }); addFx('ring', x0, P.z, 6, { dur: .4, col: holy ? '255,244,200' : '226,110,255', r: 90 }); let n = 0;
  for (const e of enemies) {
    if (e.dead || e.spawnT > 0 || e.air || e.cut) continue; const dx = (e.x - P.x) * f; if (dx < 10 || e.x < cam.x - 30 || e.x > cam.x + W + 30 || Math.abs(e.z - P.z) > c.depth + 6 || e.y > 50 + c.height) continue;
    n++; const hit = hurtEnemy(e, c.damage * (holy && skN('radiance', 'mult') || 1) * might(), { direct: true, kb: c.knockback || 40, srcX: P.x, snd: holy ? 'holyhit' : 'fizz', col: holy ? undefined : '#f0a0ff' }); if (holy) { daze(e, c.stun); if (hit) anoint(e); } for (let k = 0; k < 6; k++) addFx('glint', e.x + rnd(-14, 14), e.z + 2, e.y + rnd(10, e.h), { dur: rnd(.25, .6), vx: f * rnd(20, 160), vy: rnd(-20, 130), cold: !holy });
  } if (n && !holy) hitStop('heavy');
}
function daze(e, t) {      // he stands there and sees nothing but light. A boss in the middle of one of his great attacks finishes it first
  if (e.dead || e.isBat) return; if (!e.rival && (/^p2/.test(e.state) || e.state === 'slam' || e.state === 'leap')) return; if (e.flyer) { e.fs = 'hover'; e.ft = 0; e.nextDive = Math.max(e.nextDive || 0, t); e.dazeT = t; return; }
  if (e.rival) { if (e.q.stunT > 0) { e.stun = t; e.q.dazeT = t; } return; } if (e.state === 'swing' || e.state === 'wind') { e.state = 'move'; e.cur = null; e.aim = null; e.swCd = Math.max(e.swCd || 0, .4); } e.stun = Math.max(e.stun || 0, t); e.kx = 0; e.dazeT = t;
}
// JAGGY: a leap at the closest enemy, and down on it with both hands
function updRavage(a, c) {
  const u = clamp((a.t - c.crouch) / a.fly, 0, 1), f = P.face; if (a.tg && !a.tg.dead && u < .7 && a.t > 0) { const x1 = clamp(a.tg.x - f * (a.tg.w * .5 + 22), cam.x + 26, cam.x + W - 26); if ((x1 - a.x0) * f > 0) a.x1 += (x1 - a.x1) * .2; a.z1 += (clamp(a.tg.z + 2, ZMIN, ZMAX) - a.z1) * .2; }
  P.vy = 0; if (a.t < c.crouch) { P.y = 0; return; }
  if (u < 1) { if (!a.gone) { a.gone = true; AU.sfx('pounce', isWW() ? .7 : .95); addFx('dust', a.x0 - f * 10, P.z + 1, 0, { dur: .45, scale: .5, face: -f }); } const q = 1 - (1 - u) * (1 - u) * .5 - (1 - u) * .5; P.x = a.x0 + (a.x1 - a.x0) * q; P.z = a.z0 + (a.z1 - a.z0) * q; P.y = Math.max(.01, Math.sin(Math.PI * Math.pow(u, .85)) * a.high); P.inv = Math.max(P.inv, .08); return; }
  P.y = 0; if (!a.fired) {
    a.fired = true; P.x = a.x1; P.z = a.z1; const gx = P.x + f * 34; AU.sfx(isWW() ? 'clawBig' : 'claw', .8); AU.sfx('thump', .8); cam.shake = Math.max(cam.shake, 6); addFx('ring', gx, P.z, 4, { dur: .36, col: '255,90,70', r: c.radius * 1.6 }); for (const d of [-1, 1]) addFx('dust', gx + d * 20, P.z + 3, 0, { dur: .5, scale: .5, face: d }); for (let k = 0; k < 5; k++) fx.push({ kind: 'debris', x: gx + rnd(-18, 18), z: P.z + rnd(-8, 8), y: 0, vy: rnd(120, 260), t: 0, delay: 0, dur: .5, rot: rnd(0, 6), sc: rnd(.5, .9) });
    if (aoeHit(gx, P.z, c.radius, c.depth, P.c.melee.damage * c.damageMult * (a.light || 1) * bladeK() * (1 + skN('savageleap', 'dmg')) * might() * (isWW() ? P.c.special.damageMult : 1), { direct: true, kb: c.knockback, stun: c.stun, snd: 'rake' })) hitStop('finisher');
  }
  if (a.t >= a.dur) P.act = null;
}
// JRACULA: gone in a burst of bats, and back in the same place. Nothing can hit a swarm
const burstU = (a, c) => (a.t - c.out[0]) / (c.out[1] - c.out[0]);
function updBurst(a, c) {
  const u = burstU(a, c); if (u >= 0 && u <= 1) P.inv = Math.max(P.inv, .06); if (u >= 0 && !a.fired) { a.fired = true; AU.sfx('batswarm', 1.2, .8); AU.sfx('cloak'); cam.shake = Math.max(cam.shake, 5); addFx('ring', P.x, P.z, 20, { dur: .45, col: '230,30,60', r: c.radius * 1.3 }); addFx('poof', P.x, P.z, 8, { dur: .4 }); spill(P.x, P.z, 50, 10); }
  while (a.n < c.hits.length && a.t >= c.hits[a.n]) { a.n++; if (aoeHit(P.x, P.z, c.radius, c.depth, c.damage * might(), { direct: a.n === 1, kb: a.n === 1 ? 60 : c.knockback, snd: 'nip', stun: .2 }) && a.n === 2) hitStop('heavy'); }
  if (u > 1 && !a.back) { a.back = true; addFx('poof', P.x, P.z, 0, { dur: .4 }); AU.sfx('cloak', 1.2, .7); }
}
function burstDraw(a, c) {      // the bats: out in a spiral, and back in again
  const u = burstU(a, c), R_ = c.radius * Math.sin(Math.PI * clamp(u, 0, 1)); for (let k = 0; k < c.bats; k++) { const q = k / c.bats * Math.PI * 2 + u * 3.4 * (k % 2 ? 1 : .75), r = R_ * (.62 + .38 * ((k * 7) % 5) / 4), x = P.x + Math.cos(q) * r, z = Math.sin(q) * r * .32, y = 26 + (k * 37) % 62 + 6 * Math.sin(a.t * 26 + k); drawSpr(BATS(), 'fly', (Math.floor(a.t * 20) + k) % SP.vbat.anims.fly.frames, x - cam.x, P.z + z - y, (u < .5 ? 1 : -1) * Math.cos(q) < 0, { scale: PX * (.8 + .25 * Math.sin(q)) }); }
}
// ------------------------------------------------------------------ JOHN: the sword boomerang. As far as a bolt of his crossbow, through everybody, and back to wherever he is by then. It strikes everybody once on the way out and once on the way back
function updSword(s, dt) {
  const c = P.c.srange, x0 = s.x; s.t += dt; if (P.out) { s.life = 0; return; }
  if (s.ph === 'out') {
    const u = s.dist / c.distance, d = Math.min(c.distance - s.dist, c.speed * (1 - .72 * u * u * u) * dt); s.x += s.f * d; s.dist += d; if (s.dist >= c.distance - .5) { s.ph = 'back'; s.pt = 0; s.hit = new Set(); }
  } else {
    s.pt += dt; const dx = P.x - s.x, dz = P.z - s.z, dy = P.y + 50 - s.y, d = Math.hypot(dx, dz, dy), q = Math.min(1, .28 + s.pt * 2.6) * c.back * dt;
    if (d <= q + 20) { s.life = 0; if (!s.vent) { AU.sfx('swordCatch', P.buff > 0 ? 1.3 : 1, .8); for (let k = 0; k < 6; k++) addFx('glint', P.x + P.face * 20, P.z + 2, P.y + 50, { dur: rnd(.15, .35), vx: rnd(-90, 90), vy: rnd(0, 150) }); } return; }
    s.x += dx / d * q; s.z += dz / d * q; s.y += dy / d * q;
  }
  const way = sgn(s.x - x0) || s.f, lo = Math.min(x0, s.x) - c.width, hi = Math.max(x0, s.x) + c.width; if (!s.vent && Math.floor(s.t / .18) !== Math.floor((s.t - dt) / .18)) AU.sfx('swordSpin', P.buff > 0 ? 1.3 : 1, .55);
  for (const e of enemies) {
    if (e.dead || e.spawnT > 0 || e.air || e.cut || e.held || s.hit.has(e) || e.x + e.w / 2 < lo || e.x - e.w / 2 > hi || Math.abs(e.z - s.z) > c.depth || s.y + 30 < e.y || s.y - 34 > e.y + e.h) continue; s.hit.add(e);
    hurtEnemy(e, s.dmg, { direct: true, kb: s.ph === 'out' ? c.knockback : c.knockback * .5, srcX: s.x - way * 40, snd: 'cut' }); if (!s.vent) cam.shake = Math.max(cam.shake, 2);
  }
  if (!inFlurry() || s.vent) return; s.bt += dt; while (s.bt >= c.blades.every) {      // his Ultimate: blades fly off it all round, a quarter of a turn further every time
    s.bt -= c.blades.every; const n = s.nb++, th = (n % 4 + (n >> 2) % 2 * .5) * Math.PI / 2, dx = Math.cos(th) * s.f, dz = Math.sin(th) * .55; if (n % 4 === 0) s.cut = new Set(); blades(s.x + dx * 26, s.z + dz * 26, s.y, dx, dz, 0, s.dmg, { n: c.blades.count, small: true, quiet: n % 2 === 1, hit: s.cut, far: true });
  }
}
function swordDraw(s) { const n = (P.buff > 0 ? 'swordgold' : 'swordfly') + sfx(P), x = s.x - cam.x, y = s.z - s.y; shadow(s.x, s.z, 30); if (P.buff > 0) glow(x, y, 58, P.skin ? '90,170,255' : '255,207,58', .3); drawSpr(n, 'spin', frameAt(n, 'spin', s.t), x, y, s.f < 0); }
// ------------------------------------------------------------------ JACQUES: an anchor on a rope, and what he brought up from the deep
// While an anchor is out he is busy until it is back. Whatever ends that (a blow, a fall) sends it home the shortest way: see updAnchor
const anchorOut = () => shots.some(s => s.type === 'anchor'), anchorN = () => 1 + skN('anchor2', 'n'), laneOff = i => i ? (i % 2 ? 1 : -1) * Math.ceil(i / 2) * B.skillOf.anchor2.gap : 0;      // (the second anchor flies nearer to us, the third further away, and so on)
const HAND = [30, 52];      // his throwing hand: ahead of him, above the ground
function throwAnchor(c, hook, dmg) {
  const f = P.face, v = c.projectileSpeed || c.speed, y = P.y + 62, T = c.distance / v, up = hook ? 110 : 80; AU.sfx('anchorThrow', hook ? .9 : 1); cam.shake = Math.max(cam.shake, 2);
  for (let i = 0; i < anchorN(); i++) shots.push({ type: 'anchor', ph: 'out', hook, i, c, x: P.x + f * (HAND[0] - i * 6), y, z: P.z, z0: P.z, z1: clamp(P.z + laneOff(i), ZMIN, ZMAX), vx: f * v, vy: up, g: 2 * (y + up * T) / (T * T), dmg: dmg * (i ? B.skillOf.anchor2.dmg : 1), hit: new Set(), hd: c.depth, t: 0, pt: 0, life: 9 });
}
function updAnchor(s, dt) {
  const c = s.c, f = P.face, hx = P.x + f * HAND[0], hy = P.y + HAND[1], a = P.act, x0 = s.x; s.t += dt; s.pt += dt; if (s.ph !== 'home' && !(a && a.anchor)) { s.ph = 'home'; s.prey = null; AU.sfx('ropePull', 1.4, .6); }
  if (s.ph === 'home') {      // straight back to him, through everything
    const dx = P.x - s.x, dz = P.z - s.z, dy = P.y + 56 - s.y, d = Math.hypot(dx, dz, dy), q = (P.c.range.home || 1500) * dt; if (d <= q + 14) { s.life = 0; if (!anchorSkip(s)) AU.sfx('anchorGrab', 1.1, .5); return; } s.x += dx / d * q; s.z += dz / d * q; s.y += dy / d * q; return;
  }
  if (s.ph === 'reel') {      // somebody hangs on it
    const e = s.prey, tx = clamp(P.x + f * (c.gap + e.w * .2 + s.i * 12), cam.x + 14, cam.x + W - 14); if (e.dead || e.rival && !e.held) { s.ph = 'back'; s.pt = 0; s.prey = null; return; }
    const q = Math.min(1, .3 + s.pt * 4) * c.pullSpeed * dt, dx = tx - e.x, tz = clamp(P.z + (s.i ? sgn(laneOff(s.i)) * 8 : 1), ZMIN, ZMAX), ty = e.flyer ? 26 : Math.abs(dx) > 50 ? 9 : 0; e.face = -f; e.kx = 0; e.stun = 0; e.x += clamp(dx, -q, q); e.z += (tz - e.z) * Math.min(1, 11 * dt); e.y += (ty - e.y) * Math.min(1, 12 * dt); s.x = e.x - f * 6; s.z = e.z; s.y = e.y + e.h * .5; if (Math.random() < dt * 24) addFx('dust', e.x + f * 12, e.z + 1, 0, { dur: .35, scale: .36, face: f });
    if (Math.abs(tx - e.x) < 3) { s.life = 0; } return;
  }
  if (s.ph === 'lie') { if (s.pt > c.hang) { s.ph = 'back'; s.pt = 0; s.hit = new Set(); AU.sfx('ropePull'); } return; }
  if (s.ph === 'out') {
    s.vy -= s.g * dt; s.y += s.vy * dt; s.x += s.vx * dt; const lo = cam.x + 12, hi = cam.x + W - 12; if (s.x < lo || s.x > hi) { s.x = clamp(s.x, lo, hi); s.vx = 0; s.g = Math.max(s.g, 1500); } s.z = s.z0 + (s.z1 - s.z0) * Math.min(1, s.t / .2);
    if (s.y <= 9) { s.y = 9; s.ph = 'lie'; s.pt = 0; AU.sfx('anchorLand', s.hook ? .92 : 1); cam.shake = Math.max(cam.shake, 4); addFx('dust', s.x, s.z + 2, 0, { dur: .5, scale: .5, face: f }); addFx('dust', s.x, s.z + 2, 0, { dur: .5, scale: .4, face: -f }); }
  } else {      // back over the ground, and up into his hand
    const dx = hx - s.x, d = Math.abs(dx), q = Math.min(1, .25 + s.pt * 3.2) * c.back * dt; if (d <= q + 16) { s.life = 0; AU.sfx('anchorGrab', 1, .7); return; } s.x += sgn(dx) * q; s.z += (P.z - s.z) * Math.min(1, dt * c.back / Math.max(60, d)); s.y += ((d < 130 ? 9 + (hy - 9) * (1 - d / 130) : 9 + 5 * Math.abs(Math.sin(s.pt * 17))) - s.y) * Math.min(1, 16 * dt);
    if (Math.random() < dt * 22) addFx('dust', s.x, s.z + 1, 0, { dur: .35, scale: .3, face: -f });
  }
  if (s.drag) for (const e of s.drag) if (!e.dead && !e.held) { e.x = clamp(s.x - sgn(hx - s.x) * 8, cam.x + 20, cam.x + W - 20); e.z += (s.z - e.z) * Math.min(1, 10 * dt); e.kx = 0; e.stun = Math.max(e.stun, skN('undertow', 'stun')); }      // Undertow
  if (s.hook && s.ph !== 'out') return;
  const lo = Math.min(x0, s.x) - c.width, hi = Math.max(x0, s.x) + c.width;
  for (const e of enemies) {
    if (e.dead || e.spawnT > 0 || e.air || e.cut || e.held || s.hit.has(e) || e.x + e.w / 2 < lo || e.x - e.w / 2 > hi || Math.abs(e.z - s.z) > s.hd || s.y < e.y - 14 || s.y > e.y + e.h + 14) continue; s.hit.add(e);
    const kept = e.rival && as(e.q, () => guarding(P.x)) , out = s.ph === 'out'; hurtEnemy(e, s.dmg, { direct: true, charge: !s.hook && !s.i && out, kb: s.hook ? 30 : out ? 150 : 120, soft: true, srcX: G.vs || out ? P.x : e.x + sgn(e.x - P.x) * 40, snd: 'anchorHit' }); if (!out && sk('undertow') && !s.hook && !e.dead && !e.boss && !e.isBat && !e.flyer && !e.rival) { stopShort(e); e.kx = 0; (s.drag = s.drag || []).push(e); }
    if (!s.hook) continue; if (e.boss || kept || e.rival && (e.q.state === 'down' || e.q.hp <= 0)) { s.ph = 'back'; s.pt = 0; AU.sfx('ropePull', 1.2); return; }
    if (e.dead || e.isBat || a.preys.includes(e)) continue; for (const q of players) if (q.latch === e) as(q, () => detach(e)); s.ph = 'reel'; s.pt = 0; s.prey = e; a.preys.push(e); e.held = true; e.sip = 0; e.hooked = true; e.state = 'move'; e.cur = null; e.ds = null; e.aim = null; e.lau = false; e.vy = 0; e.moving = false; AU.sfx('ropePull', .9); if (!e.rival) moreHooked(a, e, c); return;
  }
}
const anchorSkip = s => shots.some(o => o !== s && o.type === 'anchor' && o.life > 0 && o.i < s.i);      // (three anchors coming home make one sound)
function updAnchorAct() { const a = P.act; if (a && a.anchor && a.type === 'range' && a.fired && !a.stow && !anchorOut()) { a.stow = true; a.dur = a.t + .16; } }
function updHook(a, c, K) {      // ANCHOR HOOK: out, somebody on it, back again, and the rapier
  const f = P.face; if (!a.fired) { if (a.t >= c.fireAt) { a.fired = true; throwAnchor(c, true, c.damage * K); } return; }
  a.preys = a.preys.filter(e => !e.dead && e.held); if (a.ph !== 'stab') {
    if (hookMore(a, c) || anchorOut()) return; if (a.preys.length) { a.ph = 'stab'; a.st = a.t; AU.sfx('rapierBig'); return; } if (a.stow == null) a.stow = a.t; else if (a.t > a.stow + .16) P.act = null; return;
  }
  const u = a.t - a.st; if (!a.done && u >= .17) {
    a.done = true; hitStop('finisher'); cam.shake = Math.max(cam.shake, 6); a.preys.slice().forEach((e, i) => {
      e.held = false; e.hooked = false; if (e.flyer) { e.fs = 'hover'; e.ft = 0; } else e.sink = e.y > 0; hurtEnemy(e, c.stab.damage * K * (i && !(a.extra && a.extra.includes(e)) ? B.skillOf.anchor2.dmg : 1), { direct: true, kb: c.stab.knockback, srcX: P.x, snd: 'hookPierce' }); if (!e.dead && !e.rival && !e.boss && !e.isBat) e.stun = Math.max(e.stun, c.stab.stun);
      addFx('gash', e.x + f * 12, e.z + 2, e.y + e.h * .55, { dur: .2, face: f, rot: 0, n: 1, s: 1, hue: null }); for (let k = 0; k < 9; k++) addFx('glint', e.x, e.z + 2, e.y + e.h * .55, { dur: rnd(.2, .45), vx: f * rnd(20, 260), vy: rnd(-60, 170), cold: true });
    }); a.preys = [];
  }
  if (u >= .5) { P.act = null; P.nextHit = 0; P.chainT = 0; }
}
// ANCHOR SWING: from the near side round in front of him to the far side. th = where it is: 0 = straight ahead, + = towards us
const swingU = (a, c, i) => (a.t / a.dur - c.from) / (c.to - c.from) - i * .16, swingTh = u => (112 - 224 * clamp(u, 0, 1) * (1.35 - .35 * clamp(u, 0, 1))) * Math.PI / 180;
function updSwing(a, c, K) {
  if (!a.hits) a.hits = Array.from({ length: anchorN() }, () => new Set()); if (!a.fired && swingU(a, c, 0) >= 0) { a.fired = true; AU.sfx('anchorSwing'); } const f = P.face;
  a.hits.forEach((hit, i) => {
    const u = swingU(a, c, i); if (u < 0 || u > 1.04) return; const th = swingTh(u), zc = P.z + laneOff(i);
    for (const e of enemies) {
      if (e.dead || e.spawnT > 0 || e.air || e.cut || hit.has(e) || e.y > G0.groundReach) continue; const dx = (e.x - P.x) * f, dz = (e.z - zc) * c.radius / c.depth, an = Math.atan2(dz, dx); if (Math.hypot(dx, dz) > c.radius + e.w * .5 || an < th || an > 2) continue; hit.add(e);
      hurtEnemy(e, c.damage * K * (i ? B.skillOf.anchor2.dmg : 1), { direct: true, kb: c.knockback, srcX: P.x - f * 20, snd: 'anchorHit' }); if (e.boss && !e.dead) e.kx = f * c.knockback * .25; hitStop('heavy'); cam.shake = Math.max(cam.shake, 5);
    }
  });
}
// CURSED ANCHOR (his Ultimate): it comes loose from his back, floats behind him on its rope and flies at whoever comes near in front of him. While it does he cannot throw or swing it himself
const ANC = { out: .15, stay: .06, back: .3 };      // seconds: there, in him, home again
const ancC = () => P.skin ? '255,84,64' : '84,236,206', ancHome = i => [P.x - P.face * (50 + (i % 3) * 7), 66 + 7 * Math.sin(P.ancT * 2.6 + i * 2) + (i ? (i % 2 ? -16 : 16) : 0), clamp(P.z + laneOff(i) * .7, ZMIN - 6, ZMAX + 6)], ancBack = () => [P.x - P.face * 21, P.y + 58, P.z];
function unmoor() {
  const c = P.c.special, [x, y, z] = ancBack(); P.buff = P.buffMax = c.duration + P.up.specDur; P.ancT = 0; P.anc = Array.from({ length: anchorN() }, (_, i) => ({ i, ph: 'idle', t: 0, cd: .35 + i * .14, x, y, z, e: null })); AU.sfx('anchorWake'); AU.sfx('anchorGrab', .7); cam.shake = Math.max(cam.shake, 8); addFx('ring', P.x, P.z, 40, { dur: .6, col: ancC(), r: 170 }); addFx('ring', P.x, P.z, 40, { dur: .5, col: '255,255,255', r: 90 });
  for (let k = 0; k < 18; k++) addFx('glint', x + rnd(-14, 14), P.z - 1, y + rnd(-20, 20), { dur: rnd(.4, .8), vx: rnd(-160, 160), vy: rnd(10, 200) }); aoeHit(P.x, P.z, 92, 40, c.damage * .5 * might(), { kb: 300, snd: 'anchorHit' });
}
const ancSees = e => { const c = P.c.special, dx = Math.abs(e.x - P.x); return !e.dead && !(e.spawnT > 0) && !e.air && !e.cut && !e.held && dx < c.range + e.w / 2 && Math.abs(e.z - P.z) < c.depth; };
function updAnc(dt, mine) {      // mine = the one that always floats beside him (Unmoored)
  const c = P.c.special, LA = mine ? P.fanc : P.anc, on = (mine || P.buff > 0) && !P.out && P.hp > 0; P.ancT = (P.ancT || 0) + (mine && P.anc ? 0 : dt);
  for (const a of LA) {
    a.t += dt; a.cd -= dt; const [hx, hy, hz] = on ? (q => [q[0], q[1] + P.y, q[2]])(ancHome(a.i)) : ancBack();
    if (a.ph === 'idle') {
      const k = 1 - Math.exp(-dt * (on ? 9 : 16)); a.x += (hx - a.x) * k; a.y += (hy - a.y) * k; a.z += (hz - a.z) * k; if (!on) { a.off = (a.off || 0) + dt; continue; } if (a.cd > 0 || !mine && P.buff < .2 || mine && G.state !== 'fight') continue; let b = null, bd = 1e9;      // everybody goes for somebody else, best in another line; if there is only one of them, they all go for him
      for (const e of enemies) if (ancSees(e)) { const O = LA.filter(o => o !== a && o.tg && o.cd > 0 && !o.tg.dead), d = Math.abs(e.x - P.x) + Math.abs(e.z - P.z) * 1.2 + (O.some(o => o.tg === e) ? 900 : O.some(o => Math.abs(o.tg.z - e.z) < 14) ? 120 : 0); if (d < bd) { bd = d; b = e; } }
      if (!b) { a.cd = .05; continue; } Object.assign(a, { ph: 'out', t: 0, cd: c.every, e: b, tg: b, x0: a.x, y0: a.y, z0: a.z, tx: b.x, ty: b.y + b.h * .5, tz: b.z, sd: sgn(b.x - P.x) || P.face }); AU.sfx('anchorThrow', rnd(1.05, 1.2), .6);
    } else if (a.ph === 'out') {
      if (a.e && !a.e.dead) { a.tx = a.e.x - a.sd * Math.min(14, a.e.w * .2); a.ty = a.e.y + Math.min(a.e.h * .5, 96); a.tz = a.e.z; } const u = clamp(a.t / ANC.out, 0, 1), k = Math.pow(u, 1.7); a.x = a.x0 + (a.tx - a.x0) * k; a.y = a.y0 + (a.ty - a.y0) * k + 26 * Math.sin(u * Math.PI); a.z = a.z0 + (a.tz - a.z0) * k;
      if (u >= 1) {
        a.ph = 'stay'; a.t = 0; let n = 0; for (const e of enemies) if (!e.dead && !(e.spawnT > 0) && !e.air && !e.cut && !e.held && Math.abs(e.x - a.tx) < c.radius + e.w / 2 && Math.abs(e.z - a.tz) < c.hitDepth) { n++; hurtEnemy(e, c.damage * might() * (a.own ? skN('unmoored', 'dmg') : a.i ? B.skillOf.anchor2.dmg : 1), { kb: c.knockback, srcX: P.x, snd: 'anchorHit', pet: !!G.vs }); if (!e.dead && !e.rival && !e.boss && !e.isBat && !e.flyer) e.stun = Math.max(e.stun, c.stun); }
        if (n) { cam.shake = Math.max(cam.shake, 4); addFx('ring', a.tx, a.tz + 1, a.ty, { dur: .28, col: ancC(), r: c.radius * 1.5 }); for (let k = 0; k < 7; k++) addFx('glint', a.tx, a.tz + 2, a.ty, { dur: rnd(.2, .45), vx: a.sd * rnd(-40, 220), vy: rnd(-60, 200) }); }
      }
    } else if (a.ph === 'stay') { if (a.t >= ANC.stay) Object.assign(a, { ph: 'back', t: 0, x0: a.x, y0: a.y, z0: a.z, e: null }); }
    else { const k = ease(clamp(a.t / ANC.back, 0, 1)); a.x = a.x0 + (hx - a.x0) * k; a.y = a.y0 + (hy - a.y0) * k + 18 * Math.sin(k * Math.PI); a.z = a.z0 + (hz - a.z0) * k; if (a.t >= ANC.back) { a.ph = 'idle'; a.t = 0; } }
  }
  if (!mine && !on && (P.out || P.anc.every(a => a.off > .24))) { P.anc = null; AU.sfx('anchorGrab', .9, .8); }
}
function ancItems(push, LA) {      // glowing, each at its own depth, the rope leading to his back
  const f = P.face, t = G.clock, C = ancC(), n = P.skin ? 'anchorfly_v' : 'anchorfly', bx = P.x - cam.x - f * 11, by = P.z - P.y - (P.state === 'down' ? 16 : 52);
  for (const a of LA || P.anc) push(a.ph === 'idle' || a.ph !== 'stay' && Math.abs(a.x - P.x) < 58 ? Math.min(a.z, P.z) - 2 + (a.i ? laneOff(a.i) * .05 : 0) : a.z + 1.5, () => {      // (it always passes behind him, never in front of his face)
    const x = a.x - cam.x, y = a.z - a.y, out = a.ph === 'out' || a.ph === 'stay', sd = a.sd || f, an = out ? (sd > 0 ? 0 : Math.PI) : -Math.PI / 2 + .22 * Math.sin(t * 2.1 + a.i) + (a.ph === 'back' ? f * .8 * (1 - clamp(a.t / ANC.back, 0, 1)) : 0), rx = x - Math.cos(an) * 22, ry = y + Math.sin(an) * 22, b = .5 + .5 * Math.sin(t * 6 + a.i), fr = (Math.round(an / Math.PI * 8) + 32) % 16;
    ctx.fillStyle = 'rgba(0,0,0,.26)'; ctx.beginPath(); ctx.ellipse(Math.round(x), Math.round(a.z), 18, 5, 0, 0, 7); ctx.fill(); if (!a.own) ropeDraw(bx, by, rx, ry, out ? 2 : 12, out ? 2 : 1); ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, y, 46 + 6 * b, 46 + 6 * b, C, .5); if (out) for (let k = 1; k < 5; k++) lightPool(x - sd * k * 15, y, 30 - k * 4, 16 - k * 2, C, .42 - k * .08); ctx.restore();
    for (const [dx, dy] of [[-2, 0], [2, 0], [0, -2], [0, 2]]) drawSpr(n, 'rot', fr, x + dx, y + dy, false, { tint: `rgba(${C},1)`, alpha: .5 + .3 * b }); drawSpr(n, 'rot', fr, x, y, false); ctx.save(); ctx.globalCompositeOperation = 'lighter'; drawSpr(n, 'rot', fr, x, y, false, { tint: `rgba(${C},.9)`, alpha: .22 + .16 * b }); ctx.restore();
    for (let k = 0; k < 5; k++) { const u = (t * .9 + k / 5 + a.i * .3) % 1, q = k * 2.4 + a.i; ctx.fillStyle = `rgba(${k % 2 ? '236,255,250' : C},${.8 * (1 - u)})`; ctx.fillRect(Math.round(x + Math.cos(q) * 20) - 1, Math.round(y + 14 - u * 44) - 1, 2, 2); }
  });
}
// KRAKEN'S TENTACLES (a perk for everybody): six arms out of his back that strike by themselves now and then
const LASH = .44, LASHAT = .17;      // seconds: a whole lash, and the moment it lands
function kraken() {      // the arms come out: when he takes the perk, and whenever he gets up again after a defeat
  const c = PN().kraken; P.krkT = 0; P.krk = Array.from({ length: c.arms }, (_, i) => ({ cd: .5 + i * .45, t: 9, e: null, hit: true, x: 0, z: 0, y: 0 })); if (P.id !== 'jacques' && G.state !== 'title' && G.state !== 'menu') { AU.sfx('kraken', 1, .8); AU.sfx('tear', .8, .5); }
  for (let k = 0; k < 14; k++) { const s = k % 2 ? 1 : -1; addFx('drop', P.x + s * rnd(20, 40), P.z - 1, rnd(40, 80), { dur: rnd(.4, .8), vx: s * rnd(60, 220), vy: rnd(20, 200) }); }
}
function updKraken(dt) {
  const c = PN().kraken; if (!hasPerk('kraken') || P.out || P.hp <= 0) { P.krk = null; return; } if (!P.krk) kraken(); P.krkT += dt;
  for (const a of P.krk) {
    a.t += dt; a.cd -= dt; if (a.e && !a.hit) { if (a.e.dead || a.e.spawnT > 0) a.e = null; else { a.x = a.e.x; a.z = a.e.z; a.y = a.e.y + a.e.h * .55; } }
    if (!a.hit && a.t >= LASHAT) { a.hit = true; const e = a.e; if (e && Math.abs(e.x - P.x) < c.range + 40 && Math.abs(e.z - P.z) < c.depth + 20 && !e.air && !e.held) { hurtEnemy(e, c.damage * might(), { kb: c.knockback, srcX: P.x, snd: 'lash', muteImpact: P.id === 'jacques' }); if (!e.dead && !e.rival && !e.boss && !e.isBat && !e.flyer) e.stun = Math.max(e.stun, c.stun); addFx('drop', a.x, a.z + 1, a.y, { dur: .35, vx: rnd(-90, 90), vy: rnd(20, 120) }); } }
    if (a.cd > 0 || a.t < LASH) continue; let b = null, bd = 1e9;
    for (const e of enemies) { if (e.dead || e.spawnT > 0 || e.air || e.cut || e.held) continue; const dx = Math.abs(e.x - P.x), dz = Math.abs(e.z - P.z); if (dx > c.range + e.w / 2 || dz > c.depth) continue; const d = dx + dz * 1.4 + 90 * P.krk.filter(o => o !== a && o.e === e && o.t < LASH).length; if (d < bd) { bd = d; b = e; } }
    if (b) { a.e = b; a.t = 0; a.hit = false; a.cd = rr(c.every); a.x = b.x; a.z = b.z; a.y = b.y + b.h * .55; } else { a.e = null; a.cd = .12; }
  }
}
// ---- how all that looks. Ropes and arms are drawn dot by dot on whole pixels, like the sprites
const DISCS = new Map();
function disc(x, y, r, col) {      // a round dot with hard edges
  const R_ = Math.max(1, Math.round(r)), k = R_ + col; let c = DISCS.get(k); if (!c) { c = document.createElement('canvas'); c.width = c.height = R_ * 2 + 1; const g = c.getContext('2d'); g.fillStyle = col; for (let q = -R_; q <= R_; q++) { const w = Math.floor(Math.sqrt((R_ + .35) * (R_ + .35) - q * q)); g.fillRect(R_ - w, R_ + q, w * 2 + 1, 1); } DISCS.set(k, c); } ctx.drawImage(c, Math.round(x) - R_, Math.round(y) - R_);
}
const curve = (A, B_, C, D) => t => { const u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t; return [a * A[0] + b * B_[0] + c * C[0] + d * D[0], a * A[1] + b * B_[1] + c * C[1] + d * D[1]]; };
function ropeDraw(x0, y0, x1, y1, sag, wob) {
  const L = Math.hypot(x1 - x0, y1 - y0), n = Math.max(2, Math.ceil(L / 3)), at = u => [x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + sag * 4 * u * (1 - u) + (wob || 0) * Math.sin(u * 14 - G.clock * 30) * Math.sin(u * Math.PI)];
  ctx.fillStyle = '#2a1c14'; for (let k = 0; k <= n; k++) { const q = at(k / n); ctx.fillRect(Math.round(q[0]) - 2, Math.round(q[1]) - 2, 5, 5); } for (let k = 0; k <= n; k++) { const q = at(k / n); ctx.fillStyle = k % 3 ? '#cdb07a' : '#93764a'; ctx.fillRect(Math.round(q[0]) - 1, Math.round(q[1]) - 1, 3, 3); }
}
const THROW = { range: [0, 0, 0, 0, [38, 54], [36, 50], [18, 46], [-15, 47], [-30, 43], 0], smelee: [0, [-32, 47], [2, 46], [18, 45], [30, 47], [36, 48], 0, 0] };      // his hand in the pictures in which it holds the rope
function handPos() { const [an, fi] = P.shown || ['', 0], q = (THROW[an === 'jrange' || an === 'srange' ? 'range' : an] || [])[Math.floor(fi)] || [10, 54]; return [P.x - cam.x + P.face * q[0], P.z - P.y - q[1]]; }
function anchorAt(x, y, hx, hy, sag, wob) {      // the anchor hangs on the rope by its ring, so it always points away from his hand
  const an = Math.atan2(hy - y, x - hx), rx = x - Math.cos(an) * 22, ry = y + Math.sin(an) * 22; if (Math.hypot(rx - hx, ry - hy) > 6) ropeDraw(hx, hy, rx, ry, sag, wob); drawSpr(P.skin ? 'anchorfly_v' : 'anchorfly', 'rot', (Math.round(an / Math.PI * 8) + 16) % 16, x, y, false);
}
function anchorDraw(s) {
  const x = s.x - cam.x, y = s.z - s.y, [hx, hy] = handPos(); ctx.fillStyle = 'rgba(0,0,0,.28)'; ctx.beginPath(); ctx.ellipse(x, s.z, 20, 6, 0, 0, 7); ctx.fill(); if (s.ph === 'reel') { const a = Math.atan2(hy - y, x - hx); ropeDraw(hx, hy, x - Math.cos(a) * 22, y + Math.sin(a) * 22, 0, 2); }
  if (s.ph === 'reel') drawSpr(P.skin ? 'anchorfly_v' : 'anchorfly', 'rot', (Math.round(Math.atan2(hy - y, x - hx) / Math.PI * 8) + 16) % 16, x, y, false); else anchorAt(x, y, hx, hy, s.ph === 'lie' ? 16 : s.ph === 'out' ? 10 * Math.min(1, s.t * 4) : 3, s.ph === 'out' ? 3 : 0);
}
function swingItems(push) {      // each anchor at its own depth, with a grey arc of air behind it
  const a = P.act, c = P.c.smelee; for (let i = anchorN() - 1; i >= 0; i--) {
    const u = swingU(a, c, i), v = clamp(u, 0, 1), th = swingTh(v), R_ = c.radius * .86 * (u < 0 ? clamp(1 + u * 4, .3, 1) : u > 1 ? Math.max(.2, 1 - (u - 1) * 3) : 1), zc = P.z + laneOff(i), at = q => [P.x + P.face * Math.cos(q) * R_, zc + Math.sin(q) * R_ * c.depth / c.radius], [X, Z] = at(th); if (a.t / a.dur < .1 || u > 1.24) continue;
    push(Z, () => { const [hx, hy] = handPos(); if (u > 0 && u < 1.1) for (const [w, al, n] of [[17, .10, 14], [9, .16, 10], [3, .34, 6]]) for (let k = 0; k < n; k++) { const p = at(Math.min(1.95, th + k * .075)), q = at(Math.min(1.95, th + (k + 1) * .075)); ctx.strokeStyle = `rgba(222,232,244,${al * (1 - k / n)})`; ctx.lineWidth = w * (1 - k / n * .6); ctx.beginPath(); ctx.moveTo(p[0] - cam.x, p[1] - 34); ctx.lineTo(q[0] - cam.x, q[1] - 34); ctx.stroke(); } ctx.fillStyle = 'rgba(0,0,0,.28)'; ctx.beginPath(); ctx.ellipse(X - cam.x, Z, 18, 6, 0, 0, 7); ctx.fill(); anchorAt(X - cam.x, Z - 34, hx, hy, 0, 0); });
  }
}
const ARMC = [['#0b1f22', '#1f6b66', '#46a894', '#d9b3a2'], ['#22070f', '#7c1f38', '#c14a5c', '#e2c08a']];
function armDraw(at, u0, u1, k) {      // one tentacle, from u0 to u1 of its length: a dark edge, the body, a light along its back and suckers underneath
  const C = ARMC[P.skin ? 1 : 0], n = 26, r = u => (9 - 6.6 * u) * k, Q = []; for (let i = 0; i <= n; i++) { const u = u0 + (u1 - u0) * i / n; Q.push([...at(u), r(u), u]); }
  for (const [x, y, q] of Q) disc(x, y, q + 1.6, C[0]); for (const [x, y, q] of Q) disc(x, y, q, C[1]); for (const [x, y, q] of Q) disc(x - q * .34, y - q * .42, q * .36, C[2]); Q.forEach(([x, y, q, u], i) => { if (i % 3 === 1 && u > .25) disc(x + q * .3, y + q * .5, Math.max(1, q * .3), C[3]); });
}
function krakenItems(push) {
  const t = G.clock, f = P.face, x = P.x - cam.x - f * 7, y = P.z - P.y - (P.state === 'down' ? 14 : 56), g = clamp(P.krkT / .3, 0, 1), pop = 1 + .35 * Math.sin(clamp(P.krkT / .5, 0, 1) * Math.PI); if (g <= 0 || P.out || unseen()) return;
  P.krk.forEach((a, i) => {
    const sd = i % 2 ? 1 : -1, j = i >> 1, w = Math.sin(t * (2.1 + j * .4) + i * 1.9), v = Math.cos(t * (1.7 + j * .3) + i * 2.3), ex = x + sd * (58 + j * 15 + 9 * w) * g * pop, ey = y - (74 - j * 34 + 12 * v) * g * pop, idle = curve([x, y], [x + sd * 34 * g, y + (8 - j * 6) * g], [x + sd * (76 + 6 * v) * g, y - (26 - j * 22) * g], [ex, ey]);
    const u = a.t / LASH, k = a.t < LASH ? a.t < LASHAT ? ease(a.t / LASHAT) : 1 - ease((a.t - LASHAT) / (LASH - LASHAT)) : 0; if (k <= .02) { push(P.z - 2, () => armDraw(idle, 0, 1, .55 + .45 * g)); return; }
    const tx = ex + (a.x - cam.x - ex) * k, ty = ey + (a.z - a.y - ey) * k, s_ = sgn(a.x - P.x), up = 78 + Math.min(60, Math.abs(a.x - P.x) * .3), at = curve([x, y], [x + s_ * 8 - f * 14 * (1 - k), y - up * g], [tx - s_ * 34 * (1 - u), ty - (52 + 40 * (1 - k)) * g], [tx, ty]); push(P.z - 2, () => armDraw(at, 0, .5, 1)); push(Math.max(P.z - 1, a.z) + 2, () => armDraw(at, .46, 1, 1));
  });
}
function anchorFrame(a) {      // which picture of the throw
  const at = P.c[a.k || 'range'].fireAt, t = a.t; if (a.ph === 'stab') { const u = t - a.st; return u < .17 ? 10 : u < .34 ? 11 : 12; } if (!a.fired) return Math.min(3, Math.floor(t / at * 4)); if (a.stow != null) return 9; const s = shots.find(q => q.type === 'anchor'), p = s ? s.ph : 'back'; return p === 'out' ? t - at < .07 ? 4 : 5 : p === 'lie' ? 6 : 7 + Math.floor(t * 7) % 2;
}
// ------------------------------------------------------------------ JASPER: whatever his hand finds first
// A piece of his laboratory: straight at first, then down in an arc. It breaks on whoever it hits or on the floor
function throwItem(y, far) {
  const k = P.act.item, q = P.c.range.items[k], g = dropG(P.act.air ? 90 : y, q.distance, q.speed), hard = k === 'scope' || k === 'magnet'; AU.sfx('labThrow', q.speed > 700 ? 1.2 : hard ? .8 : 1);
  shots.push({ type: 'lab', item: k, x: P.x + P.face * 44, z: P.z, y, vx: P.face * q.speed, vy: far ? Math.min(170, g * far / q.speed / 2) : 0, g, dmg: q.damage * might(), kb: hard ? 190 : 110, life: 3, t: 0 });
  for (const o of moreThrows()) {      // Clear the Shelves, Lab Stocktake
    const K = pick(Object.keys(P.c.range.items)), Q = P.c.range.items[K], G_ = dropG(P.act.air ? 90 : y, Q.distance, Q.speed), H_ = K === 'scope' || K === 'magnet'; shots.push({ type: 'lab', item: K, x: P.x + P.face * 40, z: clamp(P.z + o.dz, ZMIN, ZMAX), y: y + 8, vx: P.face * Q.speed * o.v, vy: far ? Math.min(170, G_ * far / Q.speed / 2) : 0, g: G_, dmg: Q.damage * o.k * might(), kb: H_ ? 190 : 110, life: 3, t: 0, wait: o.w, hx: P.face * 40, hy: P.y, vq: true });
  }
}
const GLASS = { tube: ['#d8f4ff', '#8fd8ff', '#7ae06a'], round: ['#d8f4ff', '#8fd8ff', '#ff8ad0'], beaker: ['#d8f4ff', '#8fd8ff', '#ffb04a'], lens: ['#d8f4ff', '#ffffff', '#7a4a24'], boom: ['#ffe27a', '#ff8a2a', '#d8f4ff'], flame: ['#ffb04a', '#ff5a2a', '#d8f4ff'], poison: ['#b6f05a', '#5ea82a', '#d8f4ff'], freeze: ['#e8fbff', '#8fd8ff', '#5aa8f0'], shock: ['#fff6cc', '#ffe04a', '#d8f4ff'] }, METAL = ['#c8d0da', '#7a8492', '#3a4250'];
function shards(x, z, y, C, n, v) { for (let k = 0; k < n; k++) addFx('rind', x + rnd(-5, 5), z + rnd(-3, 4), y + rnd(-4, 8), { dur: rnd(.35, .7), vx: rnd(-v, v), vy: rnd(30, v * 1.5), s: rnd(1.6, 3.4), col: C[k % C.length] }); }
function labBreak(s) { const C = GLASS[s.item], y = Math.max(5, s.y); AU.sfx(C ? 'clink' : 'clank', rnd(.92, 1.1)); shards(s.x, s.z, y, P.skin && s.type === 'flask' ? METAL : C || METAL, C ? 9 : 6, 130); addFx('spark', s.x, s.z + 1, y, { dur: .16, scale: .6 }); }
// A flask in the air: it breaks on the first enemy it touches, or on the ground. The ones out of the box go up over his head first (arc) and let nobody stop them on the way up
function updFlask(s, dt) {
  s.t += dt; s.life -= dt; s.x += s.vx * dt; s.z = clamp(s.z + s.vz * dt, ZMIN - 4, ZMAX + 4); s.vy -= s.g * dt; s.y += s.vy * dt; let on = s.y <= 5;
  if (!on && !(s.arc && s.vy > -60)) for (const e of enemies) if (!e.dead && !(e.spawnT > 0) && !e.air && !e.cut && Math.abs(e.x - s.x) < e.w / 2 + 9 && Math.abs(e.z - s.z) < 18 && s.y > e.y - 4 && s.y < e.y + e.h + 6) { on = true; break; }
  if (on) { s.life = 0; flaskBurst(s.kind, s.x, s.z, Math.max(0, s.y), s.power); } else if (s.x < cam.x - 60 || s.x > cam.x + W + 60) s.life = 0;
}
const frost = (e, t, slow) => { if (e.dead) return; e.frzT = Math.max(e.frzT || 0, t); e.frzK = slow; for (let k = 0; k < 7; k++) addFx('frostbit', e.x + rnd(-e.w * .5, e.w * .5), e.z + 1, e.y + rnd(4, e.h), { dur: rnd(.35, .7), vx: rnd(-60, 60), vy: rnd(-10, 90), s: rnd(0, 1) < .4 ? 4 : 3 }); };
function flaskBurst(kind, x, z, y, power) {      // what was in it. The effect stays on everybody it reached, unless a guard was in the way
  const V = kind === 'boom' && sk('volatile'), q = V ? Object.assign({}, P.c.flasks[kind], { radius: P.c.flasks[kind].radius * (1 + V.wide), damage: P.c.flasks[kind].damage * (1 + V.dmg) }) : P.c.flasks[kind], K = might() * power, two = sk('formula') ? pick(['flame', 'poison', 'freeze', 'shock'].filter(o => o !== kind)) : null, big = q.radius / 96, hit = new Set(); AU.sfx('shatter', rnd(.94, 1.08), .8); shards(x, z, Math.max(8, y), P.skin ? METAL : GLASS[kind], 11, 190);
  if (kind === 'boom') { AU.sfx('blast', 1.1); cam.shake = Math.max(cam.shake, 7); addFx('blast', x, z, 14, { dur: .62, r: q.radius, fire: true }); addFx('ring', x, z, 6, { dur: .38, col: '255,190,90', r: q.radius * 1.5 }); for (let k = 0; k < 12; k++) addFx('cinder', x + rnd(-40, 40), z + rnd(-6, 6), rnd(10, 50), { dur: rnd(.4, .9), vx: rnd(-160, 160), vy: rnd(30, 200) }); for (const d of [-1, 1]) addFx('dust', x + d * q.radius * .6, z + 2, 0, { dur: .6, scale: .8, face: d }); }
  else { cam.shake = Math.max(cam.shake, 3); addFx('flaskfx', x, z + 1, 0, { an: kind, dur: { flame: .72, poison: .95, freeze: .8, shock: .5 }[kind], scale: big, face: P.face }); addFx('ring', x, z, 4, { dur: .36, col: { flame: '255,130,50', poison: '150,230,70', freeze: '150,220,255', shock: '255,236,120' }[kind], r: q.radius * 1.3 }); AU.sfx({ flame: 'flames', poison: 'gas', freeze: 'iceburst', shock: 'voltHit' }[kind]); }
  if (two) addFx('flaskfx', x, z + 2, 8, { an: two, dur: { flame: .72, poison: .95, freeze: .8, shock: .5 }[two], scale: big * .8, face: -P.face });      // Perfect Formula: and something else
  for (const e of enemies) if (e.rival && as(e.q, () => guarding(x))) hit.add(e); const kept = new Set(hit); hit.clear();
  if (aoeHit(x, z, q.radius, q.depth, q.damage * K, { direct: true, kb: q.knockback, bossKb: kind === 'boom' ? q.knockback * .25 : 0, flask: true, snd: { boom: 'burn', flame: 'burn', poison: 'dartHit', freeze: 'fizz', shock: 'voltHit' }[kind], hit }) && kind === 'boom') hitStop('blast');
  for (const e of hit) {
    if (e.dead || kept.has(e)) continue;
    flaskDoes(e, kind); if (two) flaskDoes(e, two);
  }
}
// SPECIAL MELEE: the beaker goes off in his face. He is the only one who does not mind, once he has shaken it off
function updBang(a, c, K, dt) {
  const f = P.face, V = sk('volatile'); if (V) c = Object.assign({}, c, { radius: c.radius * (1 + V.wide), damage: c.damage * (1 + V.dmg) }); if (a.t < c.safe) P.inv = Math.max(P.inv, .06);
  if (!a.fired) {
    if (Math.random() < dt * 60) addFx('cinder', P.x + f * 22 + rnd(-5, 5), P.z + 2, P.y + rnd(46, 60), { dur: rnd(.15, .35), vx: rnd(-60, 60), vy: rnd(40, 160) }); if (a.t < c.hitAt) return; a.fired = true;
    const x = P.x + f * 24; AU.sfx('blast', .92); AU.sfx('shatter', .9); cam.shake = Math.max(cam.shake, 12); addFx('blast', x, P.z + 3, 40, { dur: .32, r: c.radius * .72, fire: true }); for (let k = 0; k < 2; k++) addFx('ring', P.x, P.z, 6, { dur: .4 + k * .14, col: k ? '255,120,40' : '255,220,120', r: c.radius * (1.15 + k * .4), delay: k * .05 });
    shards(x, P.z + 2, 54, GLASS.flame, 14, 260); for (let k = 0; k < 22; k++) addFx('cinder', P.x + rnd(-70, 70), P.z + rnd(-8, 8), rnd(10, 90), { dur: rnd(.4, 1), vx: rnd(-230, 230), vy: rnd(30, 260) }); for (const d of [-1, 1]) for (let k = 0; k < 2; k++) addFx('dust', P.x + d * (40 + 44 * k), P.z + 2, 0, { dur: .6, scale: .9 - k * .2, face: d });
    if (aoeHit(P.x, P.z, c.radius, c.depth, c.damage * K, { direct: true, kb: c.knockback, bossKb: c.knockback * .25, stun: c.stun, flask: true, snd: 'burn' })) hitStop('finisher'); if (sk('goggles')) P.gogT = skN('goggles', 'time'); const Q = sk('critmass'); for (let n = 1; Q && n < Q.n; n++) aoes.push({ kind: 'rebang', t: -Q.gap * n, dur: .1, x: P.x, z: P.z, r: c.radius * (1 + Q.grow * n), d: c.depth * (1 + Q.grow * n * .6), dmg: c.damage * (1 + Q.grow * n) * K, kb: c.knockback, stun: c.stun }); return;
  }
  if (a.t < 1 && Math.random() < dt * 26) addFx('smokebit', P.x + f * 4 + rnd(-14, 14), P.z + 1, P.y + rnd(88, 104), { dur: rnd(.5, .9), vx: rnd(-14, 14), vy: rnd(24, 60), s: rnd(4, 9) }); if (!a.puff && a.t > c.hitAt + .24) { a.puff = true; AU.sfx('cough'); }
}
// THE OLD BOX: out from behind his back, down on the floor, and then everything that is in it goes over his head
function updBox(a) {
  const c = P.c.special, f = P.face, u = a.t - c.up; if (!a.k && a.t > c.up * .5) { a.k = 1; AU.sfx('thump', .9); AU.sfx('creak', 1.5, .6); addFx('dust', P.x + f * 30, P.z + 2, 0, { dur: .45, scale: .5, face: f }); } if (a.k === 1 && u > c.time) { a.k = 2; AU.sfx('thump', 1.2, .8); }
  while (u >= .12 + a.n * c.gap && a.n < Math.round(c.time / c.gap)) {
    const x = P.x + f * (a.n % 2 ? -14 : 24), y = P.y + 92, n = a.n++, L = enemies.filter(e => !e.dead && !(e.spawnT > 0) && !e.air && !e.cut && e.x > cam.x - 10 && e.x < cam.x + W + 10); a.aim = a.aim || new Map(); let tx = rnd(cam.x + 60, cam.x + W - 60), tz = rnd(ZMIN, ZMAX);
    if (L.length) { const least = Math.min(...L.map(e => a.aim.get(e) || 0)), e = pick(L.filter(q => (a.aim.get(q) || 0) === least)); a.aim.set(e, least + 1); tx = clamp(e.x + rnd(-c.spread, c.spread), cam.x + 20, cam.x + W - 20); tz = clamp(e.z + rnd(-c.spread, c.spread) * .4, ZMIN, ZMAX); }      // (each time at whoever has had the fewest)
    const T = c.flight * rnd(.92, 1.08); shots.push({ type: 'flask', arc: true, kind: pick(Object.keys(P.c.flasks)), power: c.power, x, z: P.z, y, vx: (tx - x) / T, vz: (tz - P.z) / T, vy: (.5 * c.gravity * T * T - y + 6) / T, g: c.gravity, t: n * .11, life: 4 }); AU.sfx('labThrow', rnd(1, 1.3), .7); if (n % 3 === 0) AU.sfx('clink', rnd(.9, 1.2), .5);
  }
}
function inHand(me_, an, fi) {      // the thing he is about to throw, in the hand that throws it
  const a = P.act, H = handsOf(me_, an, fi); if (!H) return; const [x, y] = H[1], fk = a.mv === 'flask'; drawSpr(fk ? P.skin ? 'flasks_v' : 'flasks' : 'labgear', a.item, 0, x + P.face * 3, y - 7, P.face < 0);
}
// ------------------------------------------------------------------ JACKSON: the hoe, the rope and the horse
const ropeK = () => (riding() ? P.c.special.reach : 1) * (1 + skN('longrope', 'reach'));      // on horseback the lasso reaches further
function mountUp() {      // he whistles, a cloud of dust, and there he sits
  const c = P.c.special; P.buff = P.buffMax = c.duration + P.up.specDur + skN('borntoride', 'time'); P.act = null; P.mBuf = P.rBuf = 0; AU.sfx('neigh', P.skin ? .74 : 1); addFx('ring', P.x, P.z, 10, { dur: .5, col: P.skin ? '255,90,40' : '226,200,150', r: 150 }); cam.shake = Math.max(cam.shake, 6);
}
const me_ride = () => P.skin ? 'jackson_ride_v' : 'jackson_ride';
function updHorse(dt) {      // the cloud whenever the horse comes or goes, and what its hoofs do
  const on = riding(); if (on !== !!P.rode) {
    P.rode = on; AU.sfx('poof'); for (const y of [0, 34]) addFx('poof', P.x, P.z + 2, y, { dur: .5, scale: PX * 1.25 }); for (let k = 0; k < 9; k++) { const s = k % 2 ? 1 : -1; addFx('dust', P.x + s * rnd(4, 46), P.z + rnd(-4, 8), rnd(0, 60), { dur: rnd(.4, .75), scale: rnd(.5, .95), face: s }); } if (P.skin) for (let k = 0; k < 16; k++) addFx('cinder', P.x + rnd(-50, 50), P.z + 2, rnd(0, 70), { dur: rnd(.4, .9), vx: rnd(-120, 120), vy: rnd(40, 220) });
  }
  if (!on) return; if (sk('borntoride') && P.y < 20 && P.moving) trample(); if (P.skin && Math.random() < dt * 22) addFx('cinder', P.x + rnd(-44, 40), P.z + 1, rnd(2, 12), { dur: rnd(.3, .6), vx: rnd(-24, 24), vy: rnd(30, 90) });
  if (P.moving && !P.act && P.y === 0) { const w = SP[me_ride()].anims.walk, n = Math.floor(P.at * w.fps / w.frames * 2); if (n !== P.hoof) { P.hoof = n; AU.sfx('hoof', rnd(.9, 1.12), .7); addFx('puff', P.x - P.face * 40, P.z + 2, 0, { dur: .35 }); } }
}
function trample() {      // Born to Ride: whoever is in the way of the horse
  const Q = sk('borntoride'); for (const e of enemies) if (!e.dead && !(e.spawnT > 0) && !e.air && !e.cut && !(e.trod > G.clock) && Math.abs(e.x - P.x) < Q.reach + e.w * .3 && Math.abs(e.z - P.z) < Q.depth && e.y < 50) { e.trod = G.clock + Q.again; hurtEnemy(e, P.c.melee.damage * Q.dmg * might(), { srcX: P.x - P.face * 20, kb: 230, snd: 'thump' }); addFx('dust', e.x, e.z + 2, 0, { dur: .45, scale: .5, face: P.face }); cam.shake = Math.max(cam.shake, 3); }
}
// HITS IN A ROW, counted blow by blow: however many a blow catches, it counts once. = what that makes of the damage (Harvest Rhythm). Reap and Endless Harvest set something off when the count is right, Crack the Whip looks at it
const ROWS = ['chain', 'reap', 'crackwhip', 'endlessharv'], rows = () => P.id === 'jackson' && ROWS.some(k => sk(k)), rowGap = () => 1.5 * (skN('endlessharv', 'gap') || 1);      // seconds between two hits after which the count starts again
function inARow() {
  const gap = G.clock - P.rowT, Q = sk('chain'), R1 = sk('reap'), E = sk('endlessharv'); if (gap > rowGap()) P.rowN = 0;
  if (gap > .12) { P.rowN++; if (R1 && P.rowN % R1.every === 0) aoes.push({ kind: 'reap', t: -.05, dur: .1, Q: R1 }); if (E && P.rowN % E.every === 0) aoes.push({ kind: 'freewhirl', t: -.1, dur: .5, n: 0 }); }
  P.rowT = G.clock; return Q ? 1 + Q.step * Math.max(0, P.rowN - Q.from + 1) : 1;
}
function rowCount() { const left = rowGap() - (G.clock - P.rowT); if (P.rowN < 3 || left <= 0) return; ctx.globalAlpha = clamp(left / .3, 0, 1); text(P.rowN + ' hits', P.x - cam.x, P.z - P.y - P.h - (riding() ? 46 : 34), 13, '#ffd24a', 'center'); ctx.globalAlpha = 1; }
// THE LASSO AS A WHIP. y = how high, if he is in the air
const whipR = a => P.c.range.reach * ropeK() * (a.air ? 1 : P.c.range.hits[a.hit].reach || 1);
function crack(y) {
  const a = P.act, r = P.c.range, f = P.face, H = a.air ? null : r.hits[a.hit], last = !a.air && lastBlow(a), R_ = whipR(a), ty = a.air ? y : [52, 40, 46][a.hit]; AU.sfx(last ? 'snapBig' : 'snap', [1, 1.12, .94][a.hit]); a.wy = y;
  zones.push({ x: P.x + f * (R_ - 10) / 2, z: P.z, y0: a.air ? y - 24 : 0, y1: a.air ? y + 24 : G0.groundReach, hw: (R_ + 10) / 2, hd: r.depth, t: .1, delay: 0, dmg: r.damage * might() * (H ? H.dmg : P.c.jumpRange.damageMult), hit: new Set(), charge: true, mel: true, kb: 170 * (H ? H.kb : 1), stop: last ? 'heavy' : '', snd: 'lashHit' });
  const tx = P.x + f * R_; for (let k = 0; k < (last ? 9 : 5); k++) addFx('glint', tx, P.z + 2, ty, { dur: rnd(.14, .3), vx: f * rnd(-60, 170), vy: rnd(-90, 130), cold: !P.skin }); if (last) { cam.shake = Math.max(cam.shake, 4); addFx('ring', tx - f * 10, P.z, 4, { dur: .28, col: P.skin ? '255,150,60' : '236,220,180', r: 56 }); }
}
function updLashes(a, c, K) {      // SPECIAL MELEE: the rope goes round him twice
  while (a.n < c.hits && a.t >= a.dur * (c.from + (c.to - c.from) * (a.n + .6) / c.hits)) { a.n++; a.fired = true; const last = a.n === c.hits, k = ropeK(); AU.sfx(last ? 'snapBig' : 'snap', .9 + a.n * .06); if (aoeHit(P.x, P.z, c.radius * k, c.depth * Math.min(k, 1.4), c.damage * K, { direct: true, kb: last ? c.knockback : 40, stun: last ? 0 : .3, snd: 'lashHit' }) && last) hitStop('heavy'); cam.shake = Math.max(cam.shake, 3); }
}
function updLasso(a, c, K, dt) {      // SPECIAL RANGED: twirl, out, and somebody comes back with it
  const f = P.face, R_ = c.distance * ropeK(), go = p => { a.ph = p; a.pt = 0; }; a.pt = (a.pt || 0) + dt;
  if (!a.ph) { a.lx = 40; if (a.t >= c.twirl) { go('out'); a.fired = true; AU.sfx('snapBig', .8); AU.sfx('swoop', 1.2, .6); } return; }
  if (a.ph === 'out') {
    const x0 = a.lx; a.lx = Math.min(R_, a.lx + c.speed * Math.min(1.6, ropeK()) * dt); const X = P.x + f * a.lx; let b = null;
    for (const e of enemies) { if (e.dead || e.spawnT > 0 || e.air || e.cut || e.held || e.y > 120 || Math.abs(e.z - P.z) > c.depth + 4) continue; const dx = (e.x - P.x) * f; if (dx < -6 || dx - e.w * .5 > a.lx || dx + e.w * .5 < x0 - 44) continue; if (!b || dx < (b.x - P.x) * f) b = e; }
    if (b) {
      const e = b, kept = e.rival && as(e.q, () => guarding(P.x)); hurtEnemy(e, c.damage * K, { direct: true, kb: 20, soft: true, srcX: P.x, snd: 'lashHit' }); a.lx = Math.abs(e.x - P.x);
      if (e.dead || e.boss || e.isBat || kept || e.rival && (e.q.state === 'down' || e.q.hp <= 0)) { go('back'); return; }
      for (const q of players) if (q.latch === e) as(q, () => detach(e)); a.prey = e; e.held = true; e.sip = 0; e.hooked = true; e.state = 'move'; e.cur = null; e.ds = null; e.aim = null; e.lau = false; e.vy = 0; e.stun = 0; e.moving = false; AU.sfx('ropePull', 1.1); go('reel'); return;
    }
    if (a.lx >= R_ || X < cam.x + 8 || X > cam.x + W - 8) go('back'); return;
  }
  if (a.ph === 'reel') {
    const e = a.prey; if (!e || e.dead || !e.held) { a.prey = null; go('back'); return; } const tx = clamp(P.x + f * (c.gap + e.w * .2), cam.x + 14, cam.x + W - 14), q = Math.min(1, .3 + a.pt * 5) * c.back * dt, dx = tx - e.x;
    e.face = -f; e.kx = 0; e.stun = 0; e.x += clamp(dx, -q, q); e.z += (clamp(P.z + 1, ZMIN, ZMAX) - e.z) * Math.min(1, 12 * dt); e.y += ((e.flyer ? 22 : Math.abs(dx) > 40 ? 9 : 0) - e.y) * Math.min(1, 12 * dt); a.lx = Math.abs(e.x - P.x); if (Math.random() < dt * 26) addFx('dust', e.x + f * 12, e.z + 1, 0, { dur: .35, scale: .36, face: f });
    if (Math.abs(tx - e.x) < 4 || a.pt > 1.4) {      // there he stands, and the hoe is already on its way
      a.prey = null; e.held = false; e.hooked = false; if (e.rival) { vsStun(e.q, c.stun); e.q.dazeT = c.stun; } else { if (e.flyer) daze(e, c.stun); else { e.sink = e.y > 0; e.stun = c.stun; e.dazeT = c.stun; } } P.act = null; P.nextHit = 0; P.chainT = 0;
    } return;
  }
  a.lx -= c.back * 1.5 * dt; if (a.lx <= 46) P.act = null;
}
// ---- how the rope looks: one square dot after the other, or a chain with a hook for his other look
function cord(L) {      // L = points on the screen, close together
  const D = [], G3 = P.skin ? 4 : 3; let left = 0; for (let k = 1; k < L.length; k++) { const [x0, y0] = L[k - 1], dx = L[k][0] - x0, dy = L[k][1] - y0, d = Math.hypot(dx, dy) || .01; for (; left <= d; left += G3) D.push([Math.round(x0 + dx * left / d), Math.round(y0 + dy * left / d)]); left -= d; }
  if (P.skin) { ctx.fillStyle = '#14141c'; for (const [x, y] of D) ctx.fillRect(x - 3, y - 3, 6, 6); D.forEach(([x, y], k) => { ctx.fillStyle = k % 2 ? '#6e7686' : '#c2cad6'; if (k % 2) ctx.fillRect(x - 1, y - 1, 3, 3); else { ctx.fillRect(x - 2, y - 2, 4, 4); ctx.fillStyle = '#3a4250'; ctx.fillRect(x, y, 1, 1); } }); return; }
  ctx.fillStyle = '#2a1c14'; for (const [x, y] of D) ctx.fillRect(x - 2, y - 2, 5, 5); D.forEach(([x, y], k) => { ctx.fillStyle = k % 3 ? '#cdb07a' : '#93764a'; ctx.fillRect(x - 1, y - 1, 3, 3); });
}
function loopAt(x, y, rx, ry, rot, from, to) { const L = [], c = Math.cos(rot || 0), s = Math.sin(rot || 0); for (let k = 0; k <= 18; k++) { const a = (from || 0) + ((to == null ? 6.283 : to) - (from || 0)) * k / 18, u = Math.cos(a) * rx, v = Math.sin(a) * ry; L.push([x + u * c - v * s, y + u * s + v * c]); } cord(L); }
const ropeHand = () => { const a = P.act, sp = SP[lookOf()], r = a.air ? 'jrange' : 'range' + (a.hit ? a.hit + 1 : ''), [an, fi] = a.mv ? comboFrame(a, sp, q => q) : [r, Math.min(sp.anims[r].frames - 1, Math.floor(a.t / a.dur * sp.anims[r].frames))], H = handsOf(lookOf(), an, fi); return H ? H[1] : [P.x - cam.x + P.face * 20, P.z - P.y - 56]; };
// The lash itself: the hand turns, and every piece of the rope does what the hand did a moment earlier. a, b = from which direction to which (degrees, 0 = ahead, 90 = up), flat = how much of it is seen from the side
const WHIPS = [{ a: 200, b: -3, flat: 1 }, { a: -205, b: 4, flat: .4 }, { a: 268, b: -5, flat: 1 }];
function whipLine(a, hx, hy) {
  const f = P.face, w = WHIPS[a.air ? 0 : a.hit], hit = a.dur * a.at, u = a.t / hit, v = clamp((a.t - hit) / (a.dur - hit), 0, 1), lag = .4, R_ = whipR(a) - Math.abs(hx - P.x + cam.x) - 8, L = R_ * (u < 1 ? .4 + .6 * ease(u) : 1 - .8 * ease(v)), n = 30, D = Math.PI / 180, up = a.air ? Math.atan2((a.wy == null ? P.y + 52 : a.wy) - (P.z - hy), R_) : 0, pts = [[hx, hy]]; let x = hx, y = hy;
  const dir = q => { q = clamp(q / (1 - lag), 0, 1); return (w.a + (w.b - w.a) * q * q * (3 - 2 * q)) * D; };
  for (let k = 1; k <= n; k++) { const s = k / n, an = (u < 1 ? dir(u - lag * s) : w.b * D - v * 1.5 * s + .7 * v * Math.sin(s * 8 - v * 12)) + up * Math.min(1, u); x += f * Math.cos(an) * L / n; y = Math.min(P.z + 4, y - Math.sin(an) * L / n * (u < 1 ? w.flat : 1)); pts.push([x, y]); }
  return pts;
}
function ropeItems(push) {      // (while his hand is behind his head the rope runs behind it too, never across his face)
  const a = P.act, f = P.face, z = P.z;
  if (a.type === 'range') { const back = a.t < a.dur * a.at * .97 && (ropeHand()[0] - P.x + cam.x) * f < 10; push(back ? z - .5 : z + 1.2, () => { const [hx, hy] = ropeHand(), L = whipLine(a, hx, hy), [x1, y1] = L[L.length - 1], [x2, y2] = L[L.length - 4], q = Math.atan2(y1 - y2, x1 - x2), hit = a.dur * a.at, g = a.t - hit; if (g > -.05 && g < .09) { ctx.save(); ctx.lineCap = 'round'; for (const [w, al] of [[13, .12], [6, .2]]) { ctx.strokeStyle = `rgba(${P.skin ? '255,170,90' : '255,250,232'},${al * (1 - Math.abs(g - .02) / .08)})`; ctx.lineWidth = w; ctx.beginPath(); L.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); ctx.stroke(); } ctx.restore(); } cord(L); tipDraw(x1, y1, q); }); return; }
  if (a.mv === 'lashes') {
    const c = P.c.smelee, u = (a.t / a.dur - c.from) / (c.to - c.from), k = ropeK(), R_ = c.radius * k * .94 * ease(clamp(u * 7 + .25, 0, 1)) * (1 - .8 * ease(clamp((u - .92) / .2, 0, 1))), Zr = c.depth * Math.min(k, 1.4) / (c.radius * k), th = u * 4 * Math.PI, at = (s, q) => { const an = th - 1.25 * s - q, r = R_ * s; return [P.x + f * Math.cos(an) * r, z + Math.sin(an) * r * Zr, 78 * (1 - s) + 30 * s]; }; if (u < -.1 || u > 1.12) return;
    const part = front => () => {
      const [hx, hy] = ropeHand(), n = 34; if (u > 0 && u < 1) for (const [w, al, m] of [[15, .09, 14], [8, .15, 10], [3, .32, 7]]) for (let j = 0; j < m; j++) { const p = at(1, j * .11), q = at(1, (j + 1) * .11); if (p[1] >= z !== front) continue; ctx.strokeStyle = `rgba(${P.skin ? '255,176,110' : '250,240,214'},${al * (1 - j / m)})`; ctx.lineWidth = w * (1 - j / m * .6); ctx.beginPath(); ctx.moveTo(p[0] - cam.x, p[1] - P.y - p[2]); ctx.lineTo(q[0] - cam.x, q[1] - P.y - q[2]); ctx.stroke(); }
      let L = []; const flush = () => { if (L.length > 1) cord(L); L = []; }; for (let j = 0; j <= n; j++) { const s = j / n, p = at(s, 0), m = Math.min(1, s * 5), q = [hx + (p[0] - cam.x - hx) * m, hy + (p[1] - P.y - p[2] - hy) * m]; if (p[1] >= z - .01 === front) L.push(q); else { if (L.length) L.push(q); flush(); } } flush(); const e = at(1, 0), g = at(.92, 0); if (e[1] >= z === front) tipDraw(e[0] - cam.x, e[1] - P.y - e[2], Math.atan2(e[1] - e[2] - g[1] + g[2], e[0] - g[0]));
    }; push(z - 1, part(false)); push(Math.cos(th) > .35 || u > .9 ? z - .9 : z + 1.2, part(true)); return;
  }
  if (a.mv !== 'lasso') return;
  if (!a.ph) { const q = a.t * 17, rx = 40 * ease(clamp(a.t / .16, 0, 1)); push(z + 1.2, () => { const [hx, hy] = ropeHand(), cy = hy - 34; cord([[hx, hy], [hx + 5 * Math.cos(q), hy - 14], [hx + rx * .8 * Math.cos(q), cy + 8 * Math.sin(q)]]); loopAt(hx, cy, rx, 9, .06 * Math.sin(q)); }); return; }      // round and round over his hat
  const e = a.prey, X = () => e ? e.x - cam.x : P.x - cam.x + f * a.lx, Y = () => e ? e.z - e.y - e.h * .55 : z - P.y - 50 - (a.ph === 'out' ? 10 * Math.sin(Math.min(1, a.pt * 3) * 3) : 0), rx = e ? Math.max(15, e.w * .5) : 22;
  push((ropeHand()[0] - P.x + cam.x) * f < 12 ? z - .5 : z + 1.2, () => { const [hx, hy] = ropeHand(), x = X(), y = Y(), sag = e ? 0 : a.ph === 'back' ? 26 : 8, x1 = x - f * rx, L = []; for (let k = 0; k <= 24; k++) { const s = k / 24; L.push([hx + (x1 - hx) * s, hy + (y - hy) * s + sag * 4 * s * (1 - s) + (e ? 2 : 3) * Math.sin(s * 13 - G.clock * 32) * Math.sin(s * Math.PI)]); } cord(L); if (e) return; if (a.ph === 'back') loopAt(x, y, 13, 5); else loopAt(x, y, rx, 9, f * -.12); }); if (e) push(Math.max(z, e.z) + 1.2, () => loopAt(X(), Y(), rx, 6, 0, 0, Math.PI));
}
function tipDraw(x, y, q) {      // the noose at the end of the rope, or the hook at the end of the chain
  if (!P.skin) { loopAt(x + Math.cos(q) * 7, y + Math.sin(q) * 7, 8, 4, q); return; } ctx.save(); ctx.translate(Math.round(x), Math.round(y)); ctx.rotate(q); const s = P.face; for (const [c, r] of [['#14141c', 0], ['#d8dee8', 1]]) { ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(-3 + r, -3 + r); ctx.lineTo(8, (-6 + r) * s); ctx.lineTo(17 - r * 2, (1 - r * .2) * s); ctx.lineTo(13 - r, (8 - r * 2) * s); ctx.lineTo(8, 1 * s); ctx.lineTo(-3 + r, 4 - r); ctx.fill(); } ctx.restore();
}
// ------------------------------------------------------------------ JUPITER: everything he does is lightning
const voltC = () => P.skin ? '255,70,48' : '120,190,255', voltFx = (n, x, z, y, o) => addFx(P.skin ? n + '_v' : n, x, z, y, o);      // blue, and red for his other look
function shock(e, t, spread) {      // paralysed: he stands there twitching, and whatever he was about to do is forgotten. Not bosses
  if (!(t > 0) || e.dead || e.isBat || e.boss) return; if (e.rival) { if (e.q.stunT > 0) { e.stun = t; e.q.shockT = t; e.q.shockV = !!P.skin; } return; } t += skN('shock', 'time'); e.shockV = !!P.skin; if (sk('stormheart')) stormSpread(e, t, spread);
  if (e.flyer) { daze(e, t); e.stun = Math.max(e.stun || 0, t); e.dazeT = 0; e.shockT = Math.max(e.shockT || 0, t); return; } if (e.state === 'latch') for (const q of players) if (q.latch === e) as(q, () => detach(e)); if (e.state === 'leap' || e.held) return;
  if (e.state === 'swing' || e.state === 'wind' || e.state === 'dash') { e.state = 'move'; e.cur = null; e.aim = null; e.ds = null; e.swCd = Math.max(e.swCd || 0, .4); } e.stun = Math.max(e.stun || 0, t); e.shockT = Math.max(e.shockT || 0, t);
}
// ---- THE NEUTRAL PERKS of version 89: Jupiter's Blessing, EMP Apparatus, Substitution Decoy
function blessHit(e, t) {      // paralysed, but never a boss
  if (e.boss && !e.rival) return; shock(e, t);
  voltFx('joltburst', e.x, e.z + 2, e.y + e.h * .5, { dur: .3, scale: .8 }); AU.sfx('joltHit', 1.1, .7);
}
const cubeY = () => P.h + 30 + (hasPerk('dream') ? 25 : 0);      // how far over his feet the cube hovers
function empWave(cost) {
  if (!cost || !hasPerk('emp')) return; const t = costOf(cost) / PN().emp.per; P.empT = G.clock; AU.sfx('electricDash', .7, .9); addFx('empwave', P.x, P.z, P.y + cubeY(), { dur: .65, hue: null });
  for (const e of enemies) if (!e.dead && !(e.spawnT > 0)) daze(e, t);
}
function dropDecoy() {      // the little straw man grows to full size where the dash began: a stand-in the Frighters go for
  if (!hasPerk('decoy') || P.dec || P.decWait > 0) return; P.dec = Object.assign({}, P, { y: 0, vy: 0, kx: 0, state: 'idle', act: null, inv: 0, hp: P.maxHp, latch: null, pull: null, perks: new Set(), dec: null, fake: () => {}, age: 0 }); addFx('puff', P.x, P.z + 1, 0, { dur: .4 }); AU.sfx('cloak', 1.5, .6);
}
function endDecoy() {
  const q = P.dec; P.dec = null; P.decWait = PN().decoy.wait; addFx('poof', q.x, q.z, 0, { dur: .5 });
  for (const e of enemies) { if (q.latch === e) standIn(q, () => detach(e)); if (e.tgt === q) e.tgt = null; }
}
const lured = (e, dt) => { if (P.dec) standIn(P.dec, () => updEnemy(e, dt)); else updEnemy(e, dt); };
function decoyDraw() {
  const q = P.dec; if (!q || !ART.ready(['road'])) return; const u = Math.min(1, q.age / .18), k = .42 + .58 * u * (2 - u);
  shadow(q.x, q.z, 20); drawSpr('strawman', 'stand', frameAt('strawman', 'stand', G.clock), q.x - cam.x, q.z, P.x < q.x, { scale: PX * k });
}
function strawPet() {      // it walks at his heels until it is needed
  if (P.out || P.dec || P.decWait > 0 || !ART.ready(['road'])) { if (P.dec || P.decWait > 0) P.pet = null; return; }
  const tx = P.x - P.face * 58, tz = clamp(P.z + 4, ZMIN, ZMAX), q = P.pet && Math.abs(P.pet.x - tx) < 420 ? P.pet : (P.pet = { x: tx, z: tz, t: G.clock }), dt = clamp(G.clock - q.t, 0, .1), k = 1 - Math.exp(-dt * 7), far = Math.hypot(tx - q.x, tz - q.z); q.t = G.clock; q.x += (tx - q.x) * k; q.z += (tz - q.z) * k;
  shadow(q.x, q.z, 9); drawSpr('strawman', 'stand', frameAt('strawman', 'stand', G.clock), q.x - cam.x, q.z - (far > 6 ? Math.abs(Math.sin(G.clock * 11)) * 7 : 0), P.face < 0, { scale: PX * .42 });
}
function sendJolt(y, v, dmg) { const f = P.face; if (sk('wrathless') && ++P.wrN >= skN('wrathless', 'every')) { P.wrN = 0; P.power = Math.min(P.powerMax, P.power + costOf(rangeCost(P.c.range))); fireJolt(P.c.srange, might()); const b = aoes[aoes.length - 1]; b.follow = false; b.y = y; return; } dmg *= 1 + skN('conductor', 'dmg'); shots.push({ type: 'jolt', x: P.x + f * 12, px: P.x, z: P.z, y, vx: f * v, vy: 0, g: 0, dmg, life: 3, t: 0 }); AU.sfx('joltcast'); voltFx('joltburst', P.x + f * 46, P.z + 1, y, { dur: .2, scale: .5 }); cam.shake = Math.max(cam.shake, 2); }
function updJolt(s) {
  const r = P.c.range, d = sgn(s.vx), lo = Math.min(s.px, s.x) - 6, hi = Math.max(s.px, s.x) + 6; s.px = s.x; let b = null; for (const e of enemies) if (!e.dead && !(e.spawnT > 0) && !e.air && !e.cut && e.x + e.w / 2 > lo && e.x - e.w / 2 < hi && Math.abs(e.z - s.z) < 18 && s.y > e.y - 6 && s.y < e.y + e.h + 8 && (!b || (e.x - b.x) * d < 0)) b = e;
  if (!b) { if (s.x < cam.x - 120 || s.x > cam.x + W + 120) s.life = 0; else if (Math.random() < .3) addFx('voltbit', s.x - d * rnd(10, 80), s.z + 1, s.y + rnd(-12, 12), { dur: rnd(.1, .2), r: rnd(0, 6), s: rnd(6, 14), red: !!P.skin }); return; }
  s.life = 0; const y = b.y + b.h * .5; hurtEnemy(b, s.dmg, { direct: true, kb: 120, srcX: s.x - d * 40, snd: 'joltHit', noSpark: true }); shock(b, r.stun); hitStop('heavy'); cam.shake = Math.max(cam.shake, 4); voltFx('joltburst', b.x, b.z + 2, y, { dur: .32 }); addFx('ring', b.x, b.z, 4, { dur: .3, col: voltC(), r: r.radius });
  for (const e of enemies) if (e !== b && !e.dead && !(e.spawnT > 0) && !e.air && !e.cut && Math.abs(e.x - b.x) < r.radius + e.w * .3 && Math.abs(e.z - b.z) < r.depth) { shock(e, r.stun); addFx('voltarc', b.x, b.z + 2, y, { dur: .24, x2: e.x, z2: e.z, y2: e.y + e.h * .5, red: !!P.skin }); }      // it jumps over to whoever stands next to him
  if (sk('chainbolt')) chainBolt(b, s.dmg);
}
function chainBolt(b, dmg) {      // Chain Lightning: from one to the next, never to the same one twice
  const Q = sk('chainbolt'), r = P.c.range, hit = new Set([b]); let a = b;
  for (let n = Q.jumps; n > 0; n--) {
    let c = null, bd = 1e9; for (const e of enemies) if (!hit.has(e) && !e.dead && !(e.spawnT > 0) && !e.air && !e.cut) { const dx = Math.abs(e.x - a.x), dz = Math.abs(e.z - a.z), d = Math.hypot(dx, dz * 1.4); if (dx < Q.range && dz < Q.depth && d < bd && e.x > cam.x - 10 && e.x < cam.x + W + 10) { bd = d; c = e; } } if (!c) return;
    hit.add(c); const y = c.y + c.h * .5; addFx('voltarc', a.x, a.z + 2, a.y + a.h * .5, { dur: .3, x2: c.x, z2: c.z, y2: y, red: !!P.skin }); voltFx('joltburst', c.x, c.z + 2, y, { dur: .3, scale: .8 }); hurtEnemy(c, dmg * Q.dmg, { kb: 90, srcX: a.x, snd: 'joltHit', noSpark: true }); shock(c, r.stun); a = c;
  }
}
function thunderstroke(c, K) {      // the sky answers: straight down on himself
  AU.sfx('joltstrike', .85, 1.1); cam.shake = Math.max(cam.shake, 13); G.white = Math.max(G.white || 0, .1); voltFx('joltstrike', P.x, P.z - 3, 0, { dur: .42 }); addFx('crackhit', P.x, P.z, 0, { dur: .8, k: .7, cold: true }); for (let k = 0; k < 2; k++) addFx('ring', P.x, P.z, 4, { dur: .42 + k * .14, col: voltC(), r: c.radius * (1.25 + k * .5), delay: k * .05 });
  for (let k = 0; k < 14; k++) { const q = k / 14 * 6.283; addFx('voltbit', P.x + Math.cos(q) * c.radius * rnd(.4, .9), P.z + Math.sin(q) * 26, rnd(4, 60), { dur: rnd(.15, .4), r: rnd(0, 6), s: rnd(10, 24), red: !!P.skin }); } const hit = new Set(); if (aoeHit(P.x, P.z, c.radius, c.depth, c.damage * K, { direct: true, kb: c.knockback, bossKb: c.knockback * .3, snd: 'joltHit', hit })) hitStop('finisher'); hit.forEach(e => shock(e, c.stun));
}
function fireJolt(c, K) {      // the beam: everybody in its line, bosses too
  const f = P.face; AU.sfx('joltbeam'); cam.shake = Math.max(cam.shake, 9); aoes.push({ kind: 'joltbeam', t: 0, dur: c.time, ticks: 0, n: 0, step: 1, tt: 0, x: P.x + f * 48, y: 46, z: P.z, face: f, follow: true }); addFx('ring', P.x + f * 48, P.z, 6, { dur: .35, col: voltC(), r: 90 }); let n = 0;
  for (const e of enemies) {
    if (e.dead || e.spawnT > 0 || e.air || e.cut) continue; const dx = (e.x - P.x) * f; if (dx < 8 || e.x < cam.x - 30 || e.x > cam.x + W + 30 || Math.abs(e.z - P.z) > c.depth + 6 || e.y > 46 + c.height) continue;
    n++; hurtEnemy(e, c.damage * K, { direct: true, kb: 40, soft: true, srcX: P.x, snd: 'joltHit', noSpark: true }); if (e.boss) { daze(e, c.stun); if (e.stun > 0) { e.dazeT = 0; e.shockT = c.stun; e.shockV = !!P.skin; } } else shock(e, c.stun); voltFx('joltburst', e.x, e.z + 2, e.y + e.h * .5, { dur: .3, scale: .8 });
  } if (n) hitStop('heavy');
}
// WRATH OF HEAVEN: both fists on the ground, and then the sky comes down all over the place
function wrath() { const c = P.c.special, x = P.x + P.face * 34; hitStop('finisher'); AU.sfx('slam'); AU.sfx('thunder', 1, .9); cam.shake = Math.max(cam.shake, 16); addFx('crackhit', x, P.z + 2, 0, { dur: 1.4, cold: true }); voltFx('joltburst', x, P.z - 4, 12, { dur: .36, scale: 1.4 }); for (let k = 0; k < 3; k++) addFx('ring', x, P.z, 4, { dur: .6 + k * .15, col: voltC(), r: 190 + k * 130, delay: k * .08 }); aoes.push({ kind: 'wrath', t: 0, dur: c.time, next: .12, id: P.wrId = (P.wrId || P.i * 1000) + 1 }); }
function updWrath(a, dt) {      // every bolt comes down on somebody: on each of them in turn, always on the same one if there is only one. An empty street is lit up at random
  const c = P.c.special; a.t += dt; a.next -= dt; if (P.out) { a.t = a.dur; return; } if (a.next > 0) return; a.next += c.gap; const L = enemies.filter(e => !e.dead && !(e.spawnT > 0) && !e.air && !e.cut && e.x > cam.x - 10 && e.x < cam.x + W + 10); let e = null;
  if (L.length) { const m = Math.min(...L.map(q => q.wr === a.id ? q.wrN : 0)), T = L.filter(q => (q.wr === a.id ? q.wrN : 0) === m); e = pick(T); if (e.wr !== a.id) { e.wr = a.id; e.wrN = 0; } e.wrN++; }
  aoes.push({ kind: 'jstrike', t: 0, dur: c.warn + .1, x: e ? e.x : rnd(cam.x + 40, cam.x + W - 40), z: e ? clamp(e.z, ZMIN, ZMAX) : rnd(ZMIN, ZMAX), e });
}
function updStrike(a, dt) {
  const c = P.c.special; a.t += dt; if (a.on) return; if (a.e && !G.vs && !a.e.dead && !a.e.air && !a.e.cut) { a.x = a.e.x; a.z = clamp(a.e.z, ZMIN, ZMAX); } if (a.t < c.warn) return; a.on = true;      /* it follows him until it strikes; in Versus the ring stays where he stood, so that he can jump out of it */ AU.sfx('joltstrike', rnd(.95, 1.2), .7); cam.shake = Math.max(cam.shake, 4); voltFx('joltstrike', a.x, a.z, 0, { dur: .34, face: Math.random() < .5 ? 1 : -1 }); addFx('ring', a.x, a.z, 3, { dur: .3, col: voltC(), r: c.radius * 1.3 });
  for (const e of enemies) { if (e.dead || e.spawnT > 0 || e.air || e.cut) continue; const dx = (e.x - a.x) / (c.radius + e.w / 2), dz = (e.z - a.z) / c.depth; if (dx * dx + dz * dz < 1) hurtEnemy(e, c.damage * might() * (e.boss ? c.bossMult || 1 : 1), { kb: c.knockback, srcX: Math.abs(e.x - a.x) < 4 ? P.x : a.x, snd: 'joltHit' }); }
}
function strikeMark(a) { const c = P.c.special, p = clamp(a.t / c.warn, 0, 1), x = a.x - cam.x; if (a.on) return; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, a.z, c.radius * .9, c.depth * .9, voltC(), .2 + .4 * p); ctx.restore(); pxRing(x, a.z, c.radius * (.4 + .5 * p), c.depth * (.4 + .5 * p), 2, voltC(), .7); }
function boltLine(x0, y0, x1, y1, seed, w, red, al) {      // a crooked line of light in steps
  const L = Math.hypot(x1 - x0, y1 - y0) || 1, n = Math.max(2, Math.round(L / 9)), nx = -(y1 - y0) / L, ny = (x1 - x0) / L, R1 = v => { const q = Math.abs(Math.sin(v * 12.9898) * 43758.5453) % 1; return q - .5; }, pts = []; for (let k = 0; k <= n; k++) { const u = k / n, o = k && k < n ? R1(seed + k * 3.7) * Math.min(18, L * .4) : 0; pts.push([x0 + (x1 - x0) * u + nx * o, y0 + (y1 - y0) * u + ny * o]); }
  for (const [lw, c] of [[w + 4, red ? `rgba(255,40,30,${.35 * al})` : `rgba(74,104,255,${.35 * al})`], [w + 1, red ? `rgba(255,96,70,${.8 * al})` : `rgba(120,190,255,${.8 * al})`], [w * .5, `rgba(255,255,255,${al})`]]) { ctx.strokeStyle = c; ctx.lineWidth = Math.max(1, lw); ctx.beginPath(); pts.forEach((q, i) => i ? ctx.lineTo(Math.round(q[0]), Math.round(q[1])) : ctx.moveTo(Math.round(q[0]), Math.round(q[1]))); ctx.stroke(); }
}
function shockDraw(x, y, h, w, red) { const n = Math.floor(G.clock * 15), R1 = v => Math.abs(Math.sin(v * 78.233) * 43758.5453) % 1; for (let k = 0; k < 4; k++) { const s = n * 7 + k * 13, a = R1(s) * 6.283, X = x + (R1(s + 1) - .5) * w * 1.1, Y = y - h * (.12 + .76 * R1(s + 2)), L = 10 + 12 * R1(s + 3); boltLine(X - Math.cos(a) * L, Y - Math.sin(a) * L, X + Math.cos(a) * L, Y + Math.sin(a) * L, s, 1.6, red, .9); } }      // small sparks running over whoever is paralysed
function joltBeamDraw(a) {
  const n = P.skin ? 'joltbeam_v' : 'joltbeam', f = a.face, x = a.x - cam.x, y = a.z - a.y, k = Math.min(1, a.t / .05) * clamp((a.dur - a.t) / .12, 0, 1), X = f > 0 ? W + 20 : -20; if (k <= 0) return; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool((x + X) / 2, a.z, Math.abs(X - x) * .6, 28, voltC(), .5 * k); ctx.restore(); const fr = Math.floor(a.t * 22) % 6;
  for (let q = 0, L = SP[n].w - 4; q * L < Math.abs(X - x); q++) drawSpr(n, 'fx', (fr + q * 2) % 6, x + f * q * L, y, f < 0, { alpha: k }); glow(x, y, 24, voltC(), .5 * k);
}
// ---- thrown into the air by John's rising slash (minions only): up, down, flat on his back for a moment
function launch(e, v) {
  if (e.rival) { const q = e.q; if (q.hp > 0 && !(q.act && q.act.type === 'block') && (q.state !== 'down' || q.jug)) vsDown(q, P.face, 90, { vy: VB.juggle.launch, kx: 40, jug: true }); return; }
  if (e.dead) { e.vy = Math.max(e.vy || 0, 330); return; } if (e.boss || e.isBat || e.flyer || e.d.rooted) return; if (e.state === 'latch') for (const q of players) if (q.latch === e) as(q, () => detach(e)); if (e.state === 'slam' || e.held) return;
  e.lau = true; e.vy = v; e.y = Math.max(e.y, 2); e.kx = P.face * 26; e.state = 'recover'; e.rt = .3; e.cur = null; e.ds = null; e.aim = null; e.stun = 0; e.fell = 0; e.moving = false; for (let k = 0; k < 6; k++) addFx('glint', e.x, e.z + 2, e.y + 20, { dur: rnd(.2, .4), vx: rnd(-90, 90), vy: rnd(80, 260) });
}
function spike(e) {      // hit from above while he is up there
  const J = G.vs ? VB.juggle : G0.juggle; if (e.rival) { const q = e.q; if (q.state !== 'down' || q.y <= 0) return; q.jug = false; q.vy = -J.spike; q.slam = true; } else if (e.lau || e.dead && e.y > 6) { e.vy = -J.spike; e.kx = P.face * 60; e.slam = true; } else return; hitStop('finisher'); AU.sfx('slashBig', 1.2, .7);
}
function landed(e) { addFx('dust', e.x, e.z + 2, 0, { dur: .45, scale: e.slam ? .8 : .5, face: e.face }); AU.sfx('fall', e.slam ? .9 : 1.15, e.slam ? 1 : .6); if (e.slam) { cam.shake = Math.max(cam.shake, 6); addFx('ring', e.x, e.z, 2, { dur: .34, col: '214,200,170', r: 80 }); for (let k = 0; k < 5; k++) fx.push({ kind: 'debris', x: e.x + rnd(-18, 18), z: e.z + rnd(-6, 6), y: 0, vy: rnd(130, 270), t: 0, delay: 0, dur: .5, rot: rnd(0, 6), sc: rnd(.5, 1) }); } e.slam = false; }
function updLaunched(e, dt) {      // true = he can do nothing else
  if (e.lau) { e.vy -= G0.juggle.gravity * dt; e.y += e.vy * dt; e.x = clamp(e.x + (e.kx || 0) * dt, cam.x + 24, cam.x + W - 24); e.moving = false; e.stun = 0; if (e.thr) thrownAt(e, dt); if (e.y <= 0 && e.vy <= 0) { e.y = 0; e.vy = 0; e.kx = 0; e.lau = false; e.fell = G0.juggle.lie * (e.slam ? 1.5 : 1); landed(e); if (e.thr) { const t = e.thr; e.thr = null; e.vz = 0; as(t.by, () => hurtEnemy(e, t.dmg, { noKb: true, direct: true, srcX: e.x - t.dir * 30, snd: 'thump' })); } } return true; }
  if (e.fell > 0) { e.fell -= dt; e.moving = false; e.stun = 0; e.kx = 0; if (e.fell <= 0) { e.state = 'recover'; e.rt = .15; e.cur = null; } return true; } return false;
}
// ---- POISON (Juno's needle): damage every second, slower on his feet, and Juno's own attacks hurt him more. One dose at a time
function poison(e, q) { if (!e || e.dead && !e.rival || e.rival && e.q.hp <= 0) return; e.pois = { t: q.time, tk: 0, q, by: me, d: q.dps * might() }; for (let k = 0; k < 8; k++) addFx('toxin', e.x + rnd(-10, 10), e.z + 1, e.y + e.h * .6 + rnd(-10, 14), { dur: rnd(.4, .8), vx: rnd(-40, 40), vy: rnd(20, 90) }); }
function updPoison(e, dt) {
  const p = e.pois; if (!p) return; if (e.dead) { e.pois = null; return; } p.t -= dt; p.tk += dt; if (Math.random() < dt * 7) addFx('toxin', e.x + rnd(-e.w * .4, e.w * .4), e.z + 1, e.y + rnd(e.h * .2, e.h * .95), { dur: rnd(.5, .9), vx: rnd(-12, 12), vy: rnd(18, 46) });
  if (p.tk >= 1) { p.tk -= 1; const fl = e.flash; as(p.by || me, () => hurtEnemy(e, p.d, { quiet: true, noKb: true, col: '#9be04a' })); e.flash = fl; } if (p.t <= 0) e.pois = null;
}
function updIce(e, dt) {      // ICY TOUCH: the cold does a little damage every second for as long as it lasts
  if (e.dead) { e.iceT = 0; return; } e.iceK = (e.iceK || 0) + dt; if (e.iceK < 1) return; e.iceK -= 1; const fl = e.flash; as(e.iceBy, () => hurtEnemy(e, PN().icy.dps * might(), { quiet: true, noKb: true, col: '#8fd8ff' })); e.flash = fl; addFx('frostpop', e.x, e.z + 1, e.y + e.h * .45, { dur: .4, r: rnd(0, 6), s: (e.sf || 1) * .6 });
}
const hammerAt = () => { const N = PN().hammer; return { x: P.x + Math.cos(P.hamA) * N.radius, z: P.z + Math.sin(P.hamA) * N.radius * .34, y: P.y + 46 }; };
function updHammer(dt) {      // ENCHANTED HAMMER: goes round him all the time and knocks ordinary enemies silly
  const N = PN().hammer; P.hamA = (P.hamA + N.speed * dt) % (Math.PI * 2); const h = hammerAt(), k = P.i ? 'ham2' : 'ham1';
  for (const e of enemies) { if (e.dead || e.boss || e.spawnT > 0 || e.air || e.cut || e.held || (e[k] || 0) > G.clock || Math.abs(e.x - h.x) > e.w * .4 + 15 || Math.abs(e.z - h.z) > N.depth || h.y < e.y - 14 || h.y > e.y + e.h + 14) continue; e[k] = G.clock + N.again; hurtEnemy(e, N.damage * might(), { noKb: true, snd: 'hammerHit', srcX: P.x }); if (e.dead) continue; if (e.flyer) daze(e, N.stun); else if (!e.isBat) { if (e.state === 'latch') for (const q of players) if (q.latch === e) as(q, () => detach(e)); e.stun = Math.max(e.stun || 0, N.stun); } for (let j = 0; j < 6; j++) addFx('glint', h.x, h.z + 2, h.y, { dur: rnd(.2, .4), vx: rnd(-140, 140), vy: rnd(-40, 180) }); }
}
const venom = e => e.pois && e.pois.by && e.pois.by.id === P.id ? 1 + e.pois.q.weak : 1;      // (only for whoever's poison it is)
const jetSlope = () => Math.tan((P.act && P.act.tilt || 0) * (P.c.srange.angle || 0) * Math.PI / 180);      // Jragon's fire: how far it moves up or down the street for every pixel along it
function updAoes(dt) {
  for (const a of aoes) {
    if (a.kind === 'lava') { updLava(a, dt); continue; } if (a.kind === 'gale') { updGale(a, dt); continue; } if (a.kind === 'wrath') { updWrath(a, dt); continue; } if (a.kind === 'jstrike') { updStrike(a, dt); continue; } if (SKAOE[a.kind]) { a.t += dt; if (a.t >= 0) SKAOE[a.kind](a, dt); continue; }
    a.t += dt; if (a.follow) { if (!(P && P.act && (P.act.type === 'combo' || a.kind === 'light' && P.act.type === 'cast') && P.state !== 'down')) a.t = a.dur; else a.face = P.face; } if (a.follow && a.t >= a.dur) a.n = a.ticks;
    a.tt += dt;
    while (a.n < a.ticks && a.tt >= a.step * a.n) {
      a.n++;
      if (a.kind === 'zap') { aoeHit(a.ox, a.oz, a.rx, a.rz, a.dmg, { once: a.once, paid: true, kb: 90, snd: 'fizz' }); if (a.n % 2) AU.sfx('zap'); }
      else {
        if (a.n % 5 === 1) AU.sfx('flames');
        const x0 = P.x + a.face * (a.off || 26);
        for (const e of enemies) {
          if (e.dead || e.spawnT > 0 || e.air || e.y > P.y + a.hy + 40) continue;
          const dx = (e.x - x0) * a.face; if (dx < -e.w / 2 || dx > a.len + e.w / 2 || Math.abs(e.z - P.z - clamp(dx, 0, a.len) * jetSlope()) > a.d + 6) continue;
          const ch = !a.once.has(e); a.once.add(e); hurtEnemy(e, a.dmg, { srcX: x0 - a.face * 40, kb: 60, direct: ch, quiet: a.n % 2 === 0, snd: 'burn' }); ignite(e, 1);
        }
      }
    }
  } aoes = aoes.filter(a => a.t < a.dur);
}
function doMelee() {
  if (P.act && P.act.leap) { leapMelee(P.act); return; }
  if (P.act && P.act.air) { jumpMelee(); return; }
  const m = P.c.melee, hit = P.act ? P.act.hit || 0 : 0, hc = chainOf().hits[hit], last = lastHit(hit), b = hitBoxOf('melee' + (hit ? hit + 1 : '')); let dmg = m.damage * bladeK() * might() * hc.dmg, x1 = b[1], depth = m.depth * (hc.depth || 1); const sw = jonesSword();
  if (sw) { const c3 = P.c.spells.spellSword; dmg *= c3.damageMult * P.swK; x1 *= swordR(); depth *= c3.areaMult; }
  if (isWW()) dmg *= P.c.special.damageMult; dmg *= craze('claw'); clawCost(); if (hc.x1) x1 = Math.max(x1, hc.x1);
  const F = last && !bare() && P.c.finisher; if (F) depth = m.depth * F.depthMult; const W_ = 1 + skN('sharphoe', 'wide'), MT_ = last && sk('masterthrust'); x1 *= W_; depth *= W_; if (MT_) { dmg *= MT_.mult; x1 = Math.max(x1, MT_.reach); } if (last && sk('quickhands')) dmg *= skN('quickhands', 'mult');
  zones.push({ x: P.x + P.face * (b[0] + x1) / 2, z: P.z, y0: F && F.flat ? b[2] - 6 : 0, y1: F && F.flat ? b[3] + 8 : G0.groundReach, hw: (x1 - b[0]) / 2, hd: depth, t: 0.12, delay: 0, dmg, hit: new Set(), charge: true, mel: true, kb: 170 * hc.kb, stop: last ? 'finisher' : P.id === 'jragon' ? 'heavy' : '', snd: meleeHit(), burn: last && P.id === 'jragon' ? 1 : 0, shock: Math.max(hc.stun || 0, skN('heavenfists', 'stun')) }); if (last && P.sk.size && !bare()) lastBlowSkills(dmg, x1);      // Jragon's last blow comes down with the axe on fire
  if (last && hasPerk('blessing')) { const z = zones[zones.length - 1]; z.dmg *= 1 + PN().blessing.dmg; z.bless = PN().blessing.stun; }
  if (last) { cam.shake = Math.max(cam.shake, 5); if (hasPerk('spirit')) callSpirit(dmg, x1, b, depth, F, hc); }
  if (sw) { addFx('arc', P.x, P.z, hit === 1 ? 24 : 40, { face: P.face, dur: .26, R: x1, Ry: 92, up: hit === 1 }); }      // (every other swing trail is part of the sprite)
  if (last && P.id === 'jragon') { AU.sfx('slam', 1.2, .7); const gx = P.x + P.face * x1 * .8; addFx('ring', gx, P.z, 4, { dur: .4, col: '255,150,60', r: 90 }); for (let k = 0; k < 6; k++) fx.push({ kind: 'debris', x: gx + rnd(-24, 24), z: P.z + rnd(-10, 10), y: 0, vy: rnd(160, 320), t: 0, delay: 0, dur: .6, rot: rnd(0, 6), sc: rnd(.9, 1.5) }); }
  else if (last && P.id === 'jerome') { const gx = P.x + P.face * x1 * .7; addFx('holyburst', gx, P.z + 2, 26, { dur: .34, scale: .62 }); addFx('ring', gx, P.z, 4, { dur: .4, col: '255,220,100', r: 84 }); }
  else if (last && P.id === 'juno') { const gx = P.x + P.face * x1 * .7; addFx('ring', gx, P.z, 4, { dur: .34, col: '255,90,100', r: 88 }); addFx('dust', gx, P.z + 2, 0, { dur: .5, scale: .6, face: P.face }); for (let k = 0; k < 6; k++) fx.push({ kind: 'debris', x: gx + rnd(-20, 20), z: P.z + rnd(-8, 8), y: 0, vy: rnd(140, 300), t: 0, delay: 0, dur: .55, rot: rnd(0, 6), sc: rnd(.5, 1) }); }
  else if (last && P.id === 'jupiter') { const gx = P.x + P.face * x1 * .75; voltFx('joltburst', gx, P.z + 2, 30, { dur: .3 }); addFx('ring', gx, P.z, 4, { dur: .34, col: voltC(), r: 96 }); for (let k = 0; k < 6; k++) fx.push({ kind: 'debris', x: gx + rnd(-20, 20), z: P.z + rnd(-8, 8), y: 0, vy: rnd(150, 300), t: 0, delay: 0, dur: .55, rot: rnd(0, 6), sc: rnd(.5, 1) }); }
  else if (last && !F && P.id !== 'jacques') addFx('puff', P.x + P.face * x1 * .7, P.z, 2, { dur: .35 });
  comboFx(hit, last, x1); if (last && isWW()) lungeFx(x1);
  flurry(P.x + P.face * x1 * .6, P.z, 48, P.face, 0, 0, dmg, { up: hit === 1 });
}
// the werewolf's lunge: the dust of his long step, and what his claw tears out of the ground
function lungeFx(x1) {
  const f = P.face, gx = P.x + f * x1 * .72; AU.sfx('pounce', .74); AU.sfx('claw', .7, .8);
  addFx('ring', gx, P.z, 6, { dur: .34, col: '255,90,70', r: 86 }); addFx('dust', P.x - f * 34, P.z + 1, 0, { dur: .5, scale: .62, face: -f }); addFx('dust', gx, P.z + 3, 0, { dur: .5, scale: .5, face: f }); for (let k = 0; k < 5; k++) fx.push({ kind: 'debris', x: gx + rnd(-22, 22), z: P.z + rnd(-8, 8), y: 0, vy: rnd(130, 280), t: 0, delay: 0, dur: .55, rot: rnd(0, 6), sc: rnd(.5, 1) });
}
// what each blow of the 3-hit combo throws up for Jane, Jones, Jragon and Jerome (hit 1 comes down, hit 2 goes up, the last one crashes into the ground)
function comboFx(hit, last, x1) {
  const f = P.face, tx = P.x + f * x1 * .86, ty = last ? 8 : hit === 1 ? 86 : 40, id = P.id; if (!['jane', 'jones', 'jragon', 'jerome'].includes(id)) return; cam.shake = Math.max(cam.shake, last ? 7 : 2.4); addFx('dust', P.x - f * 20, P.z + 1, 0, { dur: .4, scale: last ? .7 : .42, face: -f });
  if (last) { const gx = P.x + f * x1 * .8; if (id === 'jragon') addFx('crackhit', gx, P.z + 1, 0, { dur: .8, k: .8 }); for (const d of [-1, 1]) addFx('dust', gx + d * 26, P.z + 3, 0, { dur: .55, scale: .6, face: d }); }
  if (id === 'jane') { for (let k = 0; k < (last ? 12 : 5); k++) addFx('glint', tx, P.z + 2, ty, { dur: rnd(.18, .4), vx: f * rnd(20, 230), vy: rnd(-40, 190) }); if (last) { const gx = P.x + f * x1 * .8; addFx('ring', gx, P.z, 4, { dur: .34, col: '214,226,240', r: 84 }); for (let k = 0; k < 6; k++) fx.push({ kind: 'debris', x: gx + rnd(-20, 20), z: P.z + rnd(-8, 8), y: 0, vy: rnd(150, 300), t: 0, delay: 0, dur: .55, rot: rnd(0, 6), sc: rnd(.5, 1) }); } }
  else if (id === 'jones') { addFx('boltburst', tx, P.z + 2, ty, { dur: .26, scale: last ? .95 : .5 }); if (last) { addFx('ring', tx, P.z, 4, { dur: .4, col: '120,170,255', r: 104 }); for (let k = 0; k < 5; k++) fx.push({ kind: 'debris', x: tx + rnd(-22, 22), z: P.z + rnd(-8, 8), y: 0, vy: rnd(150, 320), t: 0, delay: 0, dur: .6, rot: rnd(0, 6), sc: rnd(.5, 1) }); } }
  else if (id === 'jragon' && !last) { for (let k = 0; k < 6; k++) addFx('glint', tx, P.z + 2, ty, { dur: rnd(.18, .4), vx: f * rnd(20, 230), vy: rnd(-40, 190) }); }
  else if (id === 'jragon') { for (let k = 0; k < 16; k++) addFx('cinder', tx + rnd(-14, 14), P.z + 2, ty + rnd(-10, 14), { dur: rnd(.3, .7), vx: f * rnd(-30, 210), vy: rnd(20, 260) }); addFx('blast', P.x + f * x1 * .8, P.z + 1, 6, { dur: .42, r: 44, fire: true }); }
  else { for (let k = 0; k < (last ? 7 : 3); k++) addFx('cross', tx + rnd(-26, 26), P.z + 2, ty + rnd(-8, 26), { dur: rnd(.45, .8), s: rnd(0, 1) < .4 ? 3 : 2 }); for (let k = 0; k < (last ? 12 : 4); k++) addFx('glint', tx, P.z + 2, ty, { dur: rnd(.2, .5), vx: f * rnd(-20, 180), vy: rnd(0, 200) }); }
}
const inFlurry = () => P.id === 'john' && P.buff > 0;
// John's sword flurry: a row of flying blades leaving (x, z, y) in the direction (dx, dz, dy). o: up (rising cut), n (how many), hit (enemies already struck, shared between rows), wait, quiet, small
function blades(x, z, y, dx, dz, dy, dmg, o) {
  o = o || {}; const f = P.c.special, L = Math.hypot(dx, dz, dy), face = dx < 0 ? -1 : 1, rot = Math.atan2(dz - dy, Math.abs(dx)) * face, sc = o.small ? .6 : .8; dx /= L; dz /= L; dy /= L;
  for (let k = 1; k <= (o.n || f.flurryCount); k++) {
    const q = f.flurrySpacing * k, bx = x + dx * q, bz = z + dz * q, by = y + dy * q, delay = (o.wait || 0) + f.flurryDelay * k * (o.small ? .6 : 1), s = 55 * sc; if (bz < ZMIN - 30 || bz > ZMAX + 40) break;
    zones.push({ x: bx, z: bz, y0: dy ? by - 40 : 0, y1: dy ? by + 40 : G0.groundReach, hw: o.small ? 32 : 38, hd: P.c.melee.depth, t: .14, delay, dmg: dmg * (f.bladeDmg || 1), hit: o.hit || new Set(), near: !o.far, charge: false, snd: o.snd || 'cut', go: o.quiet ? 0 : k });
    addFx('slash', bx - dx * s, bz - dz * s, by - dy * s, { face, rot, dur: .22, delay, up: o.up, scale: sc });
  }
}
function doRange() {
  if (hasPerk('drake') && !(P.c.range.hits && P.act && !P.act.air && !lastBlow(P.act))) drakeShot();      // (Jackson: with the last lash of the three)
  const r = P.c.range; let dmg = r.damage * might();
  if (P.id === 'jane' && P.buff > 0) dmg *= 1 + P.c.special.damageBonus;
  if (P.id === 'jaggy') { doCommand(); return; }
  if (P.act && P.act.air) { jumpRange(dmg); return; }
  if (P.id === 'jacques') return throwAnchor(r, false, dmg); if (P.id === 'jupiter') return sendJolt(48, r.projectileSpeed, dmg); if (P.id === 'jasper') return throwItem(62, 0); if (P.id === 'jackson') return crack(0);
  if (P.id === 'jerome') return sendBolt(52, r.projectileSpeed, dmg);
  if (P.id === 'juno') return throwStar(54, r.projectileSpeed, dmg); if (P.id === 'jracula') return sendBat(56, r.projectileSpeed, dmg);
  if (P.id === 'jragon') { fireBalls({ x: P.x + P.face * 42, z: P.z, y: 55, vx: P.face * r.projectileSpeed, vy: 0, g: 0, dmg, type: 'fireball_big', sc: .8, splash: r.splash, life: 8, t: 0 }); AU.sfx('fireball', .95, .9); return; }   // slow, hard-hitting fireball (explodes on the first enemy)
  if (P.id === 'jones') { shots.push({ x: P.x + P.face * 56, z: P.z, y: 52, vx: P.face * r.projectileSpeed, vy: 0, g: 0, dmg, type: 'bolt', life: 3, maxD: r.maxDistance, dist: 0, t: 0 }); addFx('boltburst', P.x + P.face * 54, P.z + 1, 52, { dur: .2, scale: .6 }); AU.sfx('bolt'); return; }
  const s0 = { x: P.x + P.face * (P.id === 'john' ? 50 : 58), z: P.z, y: 56, vx: P.face * r.projectileSpeed, vy: 0, g: r.gravity, dmg, type: P.id === 'john' ? 'quarrel' : 'bullet', life: 2.5 }; if (P.id === 'john') fireBolts(s0); else shots.push(loaded(s0));
  AU.sfx(P.id === 'john' ? 'crossbow' : P.buff > 0 ? 'machinegun' : 'rifle');
}
let FAR = false;      // true while shots and hazards move: what they do is no melee attack
function scorch(e, x) {      // Dragon Scales: whoever lands a melee attack on him catches fire. Every copy has a stack of its own, and the next blow winds it up again
  if (FAR || !e || e.dead || x == null || Math.abs(x - e.x) > 40) return; const Q = sk('scales'); ignite(e, Q.stacks, Q.burn - B.fire.time, 'scales');
}
// what his blow sounds like when it lands on a Fighter: from the sound of his swing (BLOWS). Shots and hazards: a dull hit
const LAND = { fist: 'blunt', woodSwing: 'blunt', wrap: 'slap', tentacle: 'slap', giant: 'bluntBig', axeBig: 'chop', claw: 'rake', clawBig: 'maul', wetClaw: 'maul', coldClaw: 'rake', slash: 'cut', slashBig: 'cut', katana: 'cut', ghostBlade: 'cut', rusty: 'cut', scythe: 'cut', thrust: 'pierce', bite: 'fang' };
const CONTACT = { werewolf: 'wolfStab', werewolfBoss: 'wolfStab', vampire: 'clawHit', monkey: 'clawHit',
  lantern: 'clawHit', clown: 'ripHit', lurker: 'ripHit', lurkling: 'ripHit', jorogumo: 'hookPierce' };
function struckBy(src, bladeShot) {
  const b = src && !FAR ? (BLOWS[src.type] || ['fist'])[0] : '';
  AU.sfx(bladeShot ? 'cut' : b && CONTACT[src.type] || LAND[b] || 'hit', src && src.boss ? .85 : 1, .85);
  AU.sfx('hurt', 1, .4);
}
function hurtPlayer(d, srcX, src, bladeShot = false) {
  if (P.fake) { P.fake(d, srcX, src); return; }      // somebody is standing in for the player (see standIn)
  if (P.stoneT > 0) { if (!((P.tink || 0) > G.clock)) { P.tink = G.clock + .15; AU.sfx('clink', .8); addFx('spark', P.x + sgn(srcX - P.x) * 14, P.z + 2, P.h * .55, { dur: .2 }); } return; }
  if (P.inv > 0 || P.state === 'down' || P.hp <= 0 || P.act && P.act.type === 'grab' && P.act.ph === 'throw' && !G.vs || evades()) return;      // (nobody interrupts a throw in the campaign)
  const grd = guarding(srcX), B_ = BK(), strong = d >= P.maxHp * .1, spg = !grd && hasPerk('guard') && ++P.hitN >= PN().guard.every; if (grd || spg) d *= 1 - B_.reduce; if (P.leafT > 0) d *= 1 - Math.min(.8, P.c.spells.nature.reduce * P.leafK);
  if (src && !src.boss) d *= G0.minionDmg; d *= P.up.taken * takenK();   // Angel Wings
  if (hasPerk('thorns') && src && !src.dead) hurtEnemy(src, d * PN().thorns.reflect, { quiet: true, noKb: true, col: '#d97fb0' });   // Thorns aura
  if (hasPerk('magicskin')) {      // Magic Skin takes it first
    const soak = Math.min(d, PN().magicskin.shield - P.skinUsed); P.skinT = 0; if (soak > 0) { P.skinUsed += soak; d -= soak; addText(P.x, P.z, 92, Math.max(1, Math.round(soak)), '#8fd0ff'); AU.sfx('clink', 1.2, .8); }
    if (d < .5) { P.inv = G0.hurtIframes; return; }
  }
  if (P.shield > 0) { const soak = Math.min(d, P.shield); P.shield -= soak; d -= soak; addText(P.x, P.z, 92, Math.max(1, Math.round(soak)), '#8fd0ff'); AU.sfx('clink', 1.2, .8); if (d < .5) { P.inv = G0.hurtIframes; return; } }      // Overflowing Grace
  const sh = G.dev ? 0 : Math.max(1, Math.round(d)); if (!G.dev) P.hp -= d; if (G.test && G.test.hp) P.hp = P.maxHp; P.inv = G0.hurtIframes;      /* dev mode: struck, pushed, grabbed and floored like anybody else, but no blow costs any health */
  if (grd) { guardHit(srcX, strong, src); addText(P.x, P.z, 78, sh, '#a9c4e0'); } else if (spg) { spiritBlock(); addText(P.x, P.z, 78, sh, '#7ab8ff'); } else { P.calmT = 0; P.flash = .15; P.ouch = OUCH; struckBy(src, bladeShot); addText(P.x, P.z, 78, sh, '#ff5a5a'); cam.shake = Math.max(cam.shake, 3); }
  if (!grd && !spg && sk('scales')) scorch(src, srcX);
  if (!P.latch && !P.pull) { const K = G0.hurtKnockback; P.kx = (sgn(P.x - (srcX == null ? P.x - P.face : srcX)) || -P.face) * K.px * 7.1 * (P.c.knockbackMult || 1) * (grd || spg ? B_.push : 1); }   // pushed a little way off the attacker, so nobody can stand inside you and keep hitting
  if (!grd && !spg && P.act && P.act.anchor && P.act.type === 'range' && P.act.fired) P.act = null;      // Jacques is hit while his anchor is out: it comes straight home
  P.log.push({ t: G.clock, a: d }); P.log = P.log.filter(l => G.clock - l.t <= G0.knockdownWindow);
  const sum = P.log.reduce((s, l) => s + l.a, 0);
  if (P.hp <= 0) { P.hp = 0; die(); return; }
  if (d >= P.maxHp * .1) hitStop('hurt'); if (spg) return;
  if (sum > G0.knockdownThreshold * (P.act && P.act.type === 'block' ? B_.knockdown : 1) * P.maxHp) knockDown();
}
const inSpecial = () => !!P && P.buff > 0;   // a timed Ultimate (John flurry, Jane machine gun, Jaggy werewolf, Jones spell sword, Jerome's holy army, Juno out of sight): cannot be knocked down
function knockDown(x) {      // x = where a blow comes from that floors everybody, whatever its damage: a guard turned that way stops it
  if (P.state === 'down' || inSpecial() || P.sgT === G.clock) return; if (x != null && guarding(x)) { guardHit(x, true); P.kx = (sgn(P.x - x) || -P.face) * 260; return; } P.state = 'down'; P.t = 0; P.upB = 0; P.act = null; P.pull = null; P.log = []; P.vy = Math.max(P.vy, 180); AU.sfx('fall');
  if (P.latch) detach(P.latch); cam.shake = Math.max(cam.shake, 6);
}
function die() {
  if (sk('undying') && !P.undUsed && !G.vs) { undying(); return; } if (hasPerk('stone') && !G.vs) { stoneSave(); return; }
  if (G.test) { P.hp = P.maxHp; P.inv = 1.5; P.state = 'idle'; P.act = null; addText(P.x, P.z, 90, 'Respawned', '#6f6'); return; }   // practice: no game over
  if (G.state === 'dying' || P.out) return; if (duo() && players.some(q => q !== P && q.hp > 0)) { fall(); return; }      // the other one fights on
  G.state = 'dying'; G.t = 0; P.state = 'down'; P.t = 0.5; P.act = null; P.vy = Math.max(P.vy, 180); if (P.latch) detach(P.latch);
  AU.stopMusic(); AU.sfx('over');
}

// LOCAL MULTIPLAYER: one of the two has no health left. He is out until the wave is won (see `revive`) or the boss is beaten
function fall() {
  if (P.latch) detach(P.latch); if (P.act && P.act.prey) letGo(P.act.prey); if (P.act && P.act.preys) P.act.preys.forEach(letGo); P.krk = null; P.anc = null; dogs.forEach(d => addFx('poof', d.x, d.z, 6, { dur: .5, scale: PX * .4 })); dogs = []; embers = []; zones = [];
  Object.assign(P, { out: true, outT: 0, state: 'down', t: .5, act: null, pull: null, kn: null, latch: null, hidden: false, buff: 0, spell: null, chillT: 0, webT: 0, numbT: 0, frogT: 0, slT: 0, dots: null, fh: null, chillTicks: 0, kx: 0, moving: false, ghosts: [], vy: Math.max(P.vy, 180) }); recalc(); P.hp = 0;
  AU.sfx('fall'); AU.sfx('over', 1.3, .55); cam.shake = Math.max(cam.shake, 9); setBanner('Player ' + (P.i + 1) + ' is down', (R && R.boss ? 'Beat the boss' : 'Finish the wave') + ' to bring ' + P.c.name + ' back', 2.6);
}
function revive(q) {      // back on his feet next to his partner, with part of his health
  const o = P; as(q, () => {
    Object.assign(P, { out: false, outT: 0, state: 'idle', t: 0, inv: 2, x: clamp(o.x - 54 * o.face, cam.x + 40, cam.x + W - 40), z: clamp(o.z + (o.z > 430 ? -26 : 26), ZMIN, ZMAX), y: 0, vy: 0, face: o.face, log: [], emptyT: 0, mBuf: 0, chainT: 0, drink: 0 }); P.hp = P.maxHp * G0.coop.reviveHp;
    syncDogs(); addFx('ring', P.x, P.z, 4, { dur: .7, col: '255,226,140', r: 130 }); for (let k = 0; k < 16; k++) addFx('glint', P.x + rnd(-20, 20), P.z + 1, rnd(4, 80), { dur: rnd(.5, .9), vx: rnd(-50, 50), vy: rnd(60, 170) });
  });
}

// ------------------------------------------------------------ enemies
function spawnEnemy(type, x, z, o) {
  o = o || {}; const d = B.enemies[type], sp = SP[d.sprite], sf = d.sizeSf || sp.sf || 1, st = S();
  const hp = d.boss ? st.bossHp * (d.hpMult || 1) * (G.meet ? B.campaign.meets.monster.hp : 1) : st.minionHp * (d.hpMult || 1);
  const e = { type, d, x, z, y: 0, vy: 0, hp, maxHp: hp, face: x < P.x ? 1 : -1, state: 'move', at: rnd(0, 2), wt: 0, boss: !!d.boss, w: sp.body ? sp.body[0] : 34 * sf, h: sp.body ? sp.body[1] : 60 * sf, hb: sp.hit && sp.hit.swing, sf, flash: 0, stun: 0, kx: 0, contactCd: .6,
    offx: rnd(-14, 14), dead: false, deadT: 0, summoned: !!o.summoned, dmg: d.dmg * st.dmgMult, moving: false, inView: false, spawnT: o.poof ? 0.45 : 0, rt: 0,
    ab: (d.abilities || []).map(a => ({ a, cd: rr(a.interval) * (d.boss ? .55 : .7) + rnd(.5, 2) })) };
  if (d.swing) e.sw = Object.assign({}, d.swing, { windup: d.swing.windup * DF().windup });
  e.swCd = 0; e.swT = 0; e.zT = 0; e.zDelay = d.boss ? 0 : rr(G0.zChaseDelay); e.zSpd = rnd(.6, 1);   // each enemy waits a random time before it starts lining up with the player's depth, so a crowd spreads out instead of forming one line
  if (d.flyer) { const F = G0.flyers; e.flyer = true; e.hy = rr(d.height || F.height); e.y = e.hy; e.fs = 'hover'; e.ft = 0; e.nextDive = rr(F.firstDive); e.seed = rnd(0, 6); e.orb = rnd(110, 210); e.bobS = rnd(3.4, 5.6); }
  e.seedA = rnd(0, 6); enemies.push(e); if (o.poof) addFx('poof', x, z, 0, { dur: .5 }); return e;
}
function spawnBats(a) {   // the Count's bats: ordinary flyers with 1 health that leave after a while
  for (let i = 0; i < a.count; i++) {
    if (enemies.filter(e => e.isBat && !e.dead).length >= G0.maxBats) break;
    const L = Math.random() < .5, e = spawnEnemy('bat', L ? cam.x - 40 : cam.x + W + 40, rnd(ZMIN, ZMAX), { summoned: true });
    Object.assign(e, { isBat: true, hp: 1, maxHp: 1, dmg: a.dmg * S().dmgMult, spawnT: i * .28 + .01, leaveT: G0.flyers.batStay + i * .6 });
  }
}
function canUse(e, a) {
  const dx = Math.abs(P.x - e.x); if (!(e.x > cam.x + 24 && e.x < cam.x + W - 24) || P.state === 'down' || G.state === 'dying') return false;
  switch (a.type) {
    case 'shoot': return dx < 560 && dx > (a.min || 0);
    case 'charge': return dx > 130 && !enemies.some(m => m.got);
    case 'pounce': return dx >= a.range[0] && dx <= a.range[1];
    case 'suck': return dx >= a.range[0] && dx <= a.range[1] && !P.latch;
    case 'summon': return enemies.filter(x => x.summoned && !x.dead).length + a.count <= a.max;
    case 'howl': case 'smite': return true;
    case 'scythe': return dx > 110 && dx < 520;
    case 'reach': return dx > 84 && dx < a.length - 6 && !P.pull && Math.abs(P.z - e.z) < 110;
    case 'hurl': return dx > 150;      // not at arm's length: there he uses his fists
    case 'dash': return dx >= a.range[0] && dx <= a.range[1] && Math.abs(P.z - e.z) < 120;
    case 'lob': return dx < 560 && dx > 60;
    case 'grab': return dx >= a.range[0] && dx <= a.range[1] && !P.pull && Math.abs(P.z - e.z) < 90;
    case 'slam': return true;
    case 'bats': return enemies.filter(x => x.isBat && !x.dead).length === 0;
  } return false;
}
const hitsPlayer = (x0, x1, y0, y1, z, dz) => P.state !== 'down' && P.inv <= 0 && x1 > P.x - P.w * .4 && x0 < P.x + P.w * .4 && Math.abs(P.z - z) < dz && P.y < y1 && P.y + P.h > y0;   // does this box (screen px, y = height above the floor) touch the player's body?
function detach(e) { if (P.latch === e) P.latch = null; if (e.state === 'latch') { e.state = 'recover'; e.rt = .8; e.y = 0; e.x = P.x + P.face * 46; } }
// the sound of each enemy's own blow: [sound, pitch, volume]
const BLOWS = { grey: ['greyClaw'], skitter: ['crawlBite'], cosmicCommander: ['rifleButt'], bloat: ['fist', .7], stump: ['wrap', .7], lantern: ['coldClaw', .95], brute: ['giant', 1.2], magma: ['bite', .7], monkey: ['claw', 1.4], zombie: ['fist'], zombieRunner: ['fist', 1.25], zombieBoss: ['giant', 1.25], mummy: ['wrap'], mummyGrabber: ['wrap', .9], skeleton: ['rusty'], werewolf: ['clawBig', 1.1], werewolfBoss: ['clawBig', .78], thrall: ['fist', .85], vampire: ['claw', 1.05], vampireBoss: ['claw', .8],
  mutant: ['tentacle', 1.1], stalker: ['slash', .85], abyssBoss: ['tentacle', .65], dragonBoss: ['clawBig', .68], corruptedGod: ['giant'], reaperBoss: ['scythe', .9], pirate: ['rusty', .85], farmer: ['wrap', .8], jackBoss: ['slashBig', .84], fallenAngel: ['slash', 1.1], fallenAngelSpear: ['thrust', 1.05], frankBoss: ['giant', 1.05], yureiChild: ['coldClaw', 1.2], onryo: ['coldClaw', .8], jorogumo: ['thrust', .8], shinigami: ['katana', .9], lurker: ['wetClaw', .7], lurkling: ['wetClaw', 1.25], toad: ['bite', .8], spectre: ['ghostBlade'], armour: ['axeBig', .8], baron: ['slashBig', .9], clown: ['clawBig', 1.2], doll: ['woodSwing', .75] };
const blow = e => AU.sfx(...(BLOWS[e.type] || ['fist']));
function fireAbility(e) {
  const a = e.cur.a, st = S();
  switch (a.type) {
    case 'shoot': {
      const M = a.muzzle, mx = M ? e.x + e.face * clamp(Math.abs(P.x - e.x) - 14, 24, M[0]) : 0, ang = M && Math.abs(P.x - mx) > 50 ? Math.atan2(P.z - e.z, P.x - mx) : Math.atan2(P.z - e.z, P.x - e.x);      // muzzle = [ahead of him, height]: where his mouth is
      if (M) { addFx('blast', e.x + e.face * M[0], e.z + 3, M[1] - 10, { dur: .34, r: 46, fire: true }); cam.shake = Math.max(cam.shake, 6); AU.sfx('fireball', .8, .8); for (let k = 0; k < 16; k++) addFx('cinder', e.x + e.face * M[0], e.z + 3, M[1] + rnd(-8, 8), { dur: rnd(.25, .6), vx: e.face * rnd(60, 340), vy: rnd(-60, 120) }); }
      for (let i = 0; i < a.count; i++) { const q = ang + (i - (a.count - 1) / 2) * a.spread; eshots.push({ x: M ? mx : e.x + e.face * (a.home ? 46 : 22), z: e.z + (a.home ? (i - 1) * 16 : 0), y: M ? M[1] : a.home ? e.h * .62 : 34, vx: Math.cos(q) * a.speed, vz: Math.sin(q) * a.speed, dmg: a.dmg * st.dmgMult, owner: e, life: a.home ? a.home + .35 : 6, t: 0, kind: a.kind || 'orb', vy: 0, g: 0, home: a.home, tg: P.fake ? null : P, turn: a.turn, sp: a.speed * (a.home ? [.82, 1, 1.16][i % 3] : 1), wob: i * 2 }); }
      AU.sfx({ fire: 'fireSmall', abyss: 'spit', lead: 'pistol', webball: 'spit', jknife: 'starThrow' }[a.kind] || 'soul', e.boss ? .8 : 1); e.state = 'recover'; e.rt = a.rest || .4; if (a.kind === 'jknife') { const s = eshots[eshots.length - 1]; s.x = e.x + e.face * 40; s.y = 52; AU.sfx('jingle', rnd(.95, 1.1), .6); } if (a.kind === 'webball') { const s = eshots[eshots.length - 1]; s.x = e.x + e.face * 46; s.y = Math.min(58, e.h * .62); s.vy = e.h > 80 ? -14 : 0; } if (a.kind === 'lead') { const s = eshots[eshots.length - 1]; s.x = e.x + e.face * 44; s.y = 58; addFx('puff', e.x + e.face * 58, e.z + 2, 58, { dur: .45, scale: .8 }); if (a.reload) e.gun = a.reload * (e.risen ? .15 : 1); } break;
    }
    case 'summon': {
      const list = Array.isArray(a.spawn) ? a.spawn : [a.spawn];
      for (let i = 0; i < a.count; i++) spawnEnemy(pick(list), clamp(e.x + rnd(-170, 170), cam.x + 40, cam.x + W - 40), rnd(ZMIN, ZMAX), { summoned: true, poof: true });
      AU.sfx('summon'); cam.shake = Math.max(cam.shake, 4); e.state = 'recover'; e.rt = .6; break;
    }
    case 'lob': {
      const rk = a.shot === 'rock', sx = e.x + e.face * (rk ? 30 : 18), sy = rk ? 62 : 46, g = a.gravity, T = clamp(Math.abs(P.x - sx) / a.speed, .35, 1.7), vy = (30 + (P.up_ || 0) - sy + .5 * g * T * T) / T;
      eshots.push({ x: sx, z: e.z, y: sy, vx: (P.x - sx) / T, vz: (P.z - e.z) / T, vy, g, dmg: a.dmg * st.dmgMult, owner: e, life: T + 1.5, t: 0, kind: a.shot });
      AU.sfx(a.shot === 'arrow' ? 'bow' : 'lob'); e.state = 'recover'; e.rt = .5; break;
    }
    case 'grab': {
      const sx = e.x + e.face * 16, ddx = P.x - sx, ddz = P.z - e.z, L = Math.hypot(ddx, ddz) || 1;
      eshots.push({ x: sx, z: e.z, y: a.tongue ? 26 : 14, vx: ddx / L * a.speed, vz: ddz / L * a.speed, vy: 0, g: 0, dmg: a.dmg * st.dmgMult, life: 1.4, t: 0, kind: a.tongue ? 'tongue' : 'bandage', owner: e, a });
      AU.sfx(a.tongue ? 'squelch' : 'whip', a.tongue ? 1.4 : 1); e.state = 'recover'; e.rt = .7; break;
    }
    case 'dash': e.state = 'dash'; e.ds = { t: 0, a, run: clamp((Math.abs(P.x - e.x) - a.reach * .55) / a.speed, .12, a.maxTime), hit: false }; e.face = P.x > e.x ? 1 : -1; AU.sfx('swoop', 1.3); break;
    case 'slam': e.state = 'slam'; e.sl = { t: 0, a, tx: clamp(P.x, cam.x + 60, cam.x + W - 60), tz: P.z, locked: false }; AU.sfx('leap', .6); AU.sfx('drake', 1.08, .7); break;
    case 'smite': cam.shake = Math.max(cam.shake, 6); AU.sfx('giant', 1.15); e.state = 'recover'; e.rt = .6; break;      // the lightning itself is a hazard, timed to land with the arm
    case 'hurl': { const q = e.aim || aimHurl(e), hx = e.x + e.face * 70, y0 = e.h * .55; eshots.push({ x: hx, z: q.z, y: y0, y0, x1: BOLT.x - 70, y1: BOLT.y, vx: q.c * a.speed, vz: q.s * a.speed, vy: 0, g: 0, dmg: a.dmg * st.dmgMult, owner: e, life: 3, t: 0, kind: 'godbolt' }); e.aim = null; addFx('hurl', e.x, e.z + 2, 0, { dur: .2, face: e.face }); AU.sfx('hurl'); cam.shake = Math.max(cam.shake, 8); e.state = 'recover'; e.rt = .7; break; }
    case 'scythe': { const q = e.aim || aimScythe(e); e.aim = null; eshots.push({ kind: 'scythe', ph: 'out', x: q.x, z: q.z, y: 46, c: q.c, s: q.s, d: 0, a, owner: e, vx: q.c, vy: 0, g: 0, t: 0, pt: 0, life: 9, hits: new Set() }); AU.sfx('scythe'); cam.shake = Math.max(cam.shake, 4); e.state = 'away'; e.awT = 0; break; }
    case 'charge': e.state = 'charge'; e.cg = { t: 0, hum: 0, hits: new Set() }; AU.sfx('roar', .9); AU.sfx('giant', 1.2, .5); break;
    case 'reach': e.state = 'reach'; e.rc = { ph: 'out', pt: 0, x: 0, hit: false, got: null }; AU.sfx('lash', .8); AU.sfx('creak', 1.5, .7); break;
    case 'bats': spawnBats(a); AU.sfx('bat'); e.state = 'recover'; e.rt = .6; break;
    case 'howl':
      if (e.p2 && e.d.phase2.howlSpawn) { const hs = e.d.phase2.howlSpawn; for (let i = 0; i < hs.perSide * 2; i++) { const L = i % 2; spawnEnemy(hs.type, L ? cam.x - 50 - 45 * (i >> 1) : cam.x + W + 50 + 45 * (i >> 1), ZMIN + 30 + (i >> 1) * 80 + rnd(-10, 10), { summoned: true }).zDelay = 0; } }   // the pack: two from either side
      AU.sfx('packHowl', .94); G.flash = .6; cam.shake = 14; addFx('ring', e.x, e.z, 20, { dur: .9, col: '255,40,40', r: 520 });
      strike(e, () => { if (P.state !== 'down') knockDown(e.x); }); e.state = 'recover'; e.rt = .7; break;
    case 'pounce': case 'suck': {
      const dx = clamp(P.x - e.x, -a.range[1] - 80, a.range[1] + 80), dz = P.z - e.z;
      e.state = 'leap'; e.lt = 0; e.leapT = a.leapTime; e.lvx = dx / a.leapTime; e.lvz = dz / a.leapTime; e.vy = .5 * G0.gravity * a.leapTime; e.leapHit = false; e.face = dx >= 0 ? 1 : -1; if (a.type === 'suck') AU.sfx('swoop', .8); else AU.sfx('pounce', e.boss ? .7 : e.h < 60 ? 1.5 : 1); break;
    }
  }
}
// ---- the Corrupted God. His warnings are never shorter than written in balance.js, whatever the difficulty
function godWind(e, a) {
  e.windup = a.windup * Math.max(1, DF().windup); AU.sfx(a.type === 'hurl' ? 'boltcharge' : 'summon');
  if (a.type === 'smite') hazards.push({ kind: 'smite', t: 0, x: P.x, z: P.z, follow: a.follow, tg: P, warn: e.windup + .08, dur: e.windup + .5, r: a.radius, dmg: a.dmg * S().dmgMult, e }); else aimHurl(e);
}
const BOLT = { x: 212, y: 110, hx: 96, hy: 124, x0: -109, y0: 264 };      // where the God Emperor's open hand is in the moment he lets go (frame 5 of 'bolt'), and where his fist was one picture earlier
function aimHurl(e) { e.face = P.x > e.x ? 1 : -1; const x = e.x + e.face * 70, an = Math.atan2(P.z - e.z, Math.max(60, Math.abs(P.x - x))); return e.aim = { x, z: e.z, c: Math.cos(an) * e.face, s: Math.sin(an) }; }
function fistHit(e) {      // every smash leaves a dent and throws up stones
  const near = e.arm === 'swing', x = e.x + e.face * (near ? 78 : 164), z = Math.min(H - 14, e.z + (near ? 24 : 12)); AU.sfx('slam'); cam.shake = Math.max(cam.shake, 10); addFx('crackhit', x, z, 0, { dur: 1.5 }); addFx('ring', x, z, 2, { dur: .3, col: '210,206,224', r: 90 });
  for (let k = 0; k < 7; k++) fx.push({ kind: 'debris', x: x + rnd(-30, 30), z: z + rnd(-4, 6), y: 0, vy: rnd(140, 320), t: 0, delay: rnd(0, .06), dur: .6, rot: rnd(0, 6), sc: rnd(.6, 1.2) });
}
function skyStrike(x, z, big) { AU.sfx('strike', big ? .8 : 1); cam.shake = Math.max(cam.shake, big ? 22 : 9); addFx('skybolt', x, z, 0, { dur: big ? .5 : .36, flip: Math.random() < .5 }); addFx('crackhit', x, z, 0, { dur: 1.2 }); addFx('ring', x, z, 3, { dur: .35, col: '255,70,50', r: big ? 260 : 110 }); }
// ------------------------------------------------------------------ boss phase 2 (numbers: balance.js, `phase2` of each boss)
function enterPhase2(e) {
  const q = e.d.phase2; e.p2 = true; e.p2t = q.first; e.alt = false; e.q2 = q; G.stopReady = 0; hitStop('bossDeath'); AU.sfx('boss'); cam.shake = Math.max(cam.shake, 12);
  for (let k = 0; k < 3; k++) addFx('ring', e.x, e.z, 30, { dur: .7, col: q.aura, r: 240 + k * 120, delay: k * .12 });
  setBanner(e.d.title, 'Enraged', 1.8); if (e.d.big) startMon(e, 'dollturn', { windup: 0, time: e.d.big.dollturn }); if (q.breakout) startMon(e, 'breakout', { windup: 0, time: q.breakout }); if (q.howlSpawn) for (const ab of e.ab) if (ab.a.type === 'howl') ab.cd = Math.min(ab.cd, 3);   // the pack arrives soon after
}
const busyP2 = () => P.state === 'down' || G.state === 'dying';
function startP2(e) {
  if (e.empC) { e.p2t = .15; return; } const N = e.d.phase2, A = N.alt; if (e.alt && A.kind === 'host' && enemies.filter(m => m.d.heavenly && !m.dead).length >= A.max) e.alt = false;      // enough of them are still about
  if (N.kind === 'brood' && broodLeft() > N.most) { e.p2t = 1; return; } if (e.type === 'witch' && !e.alt && hazards.some(h => h.kind === 'acid')) e.alt = true; if (e.type === 'baron' && e.alt && e.bare) e.alt = false;      // (never two strips of acid, never two shields)
  const q = e.q2 = e.alt ? A : N; e.alt = !!A && !e.alt; e.p2t = N.every; e.moving = false; e.face = P.x > e.x ? 1 : -1;
  if (q.kind === 'leap') { e.state = 'p2leap'; e.pl = { t: 0, x0: e.x, z0: e.z, tx: e.x, tz: e.z, hit: false }; aimLeap(e); AU.sfx('suck'); }
  else if (q.kind === 'swarm') { e.state = 'p2bat'; e.vb = { st: 'up', t: 0, left: q.bats, next: .9, x0: e.x }; e.air = true; addFx('poof', e.x, e.z, 30, { dur: .5, scale: 1.8 }); AU.sfx('bat'); AU.sfx('summon'); }
  else if (q.kind === 'laser') { e.state = 'p2laser'; e.lz = { st: 'crouch', t: 0, x0: e.x, z0: e.z, log: [], tg: P, x: 0, z: 0, k: 0, hit: new Map(), hum: 0 }; AU.sfx('roar', .8); }
  else if (MONK[e.type] && MONS[q.kind]) startMon(e, q.kind, q, true);
  else { e.state = 'p2cast'; e.pc = { t: 0, fired: false, wind: q.windup, tail: q.kind === 'reap' || q.kind === 'harvest' ? 99 : q.kind === 'whirl' ? q.time : q.kind === 'ray' ? q.time + .18 : q.kind === 'gust' ? .55 : q.kind === 'host' ? 1 : q.kind === 'rain' ? .7 : q.kind === 'dark' ? .45 : q.kind === 'sunbeam' ? q.warn + q.beam : q.kind === 'wave' ? .9 : q.kind === 'fury' ? q.time : .5 }; if (q.kind === 'sunbeam' || q.kind === 'rain' || q.kind === 'host') AU.sfx('summon'); if (q.kind === 'bone') AU.sfx('creak', 1.3, .8); if (q.kind === 'ray') AU.sfx('sunCharge', .8); if (q.kind === 'gust') AU.sfx('growl', 1.1); if (q.kind === 'reap') AU.sfx('reaperCall', .8); if (q.kind === 'whirl') AU.sfx('rasp', .85); if (q.kind === 'pumpkin') AU.sfx('creak', 1.2, .8); if (q.kind === 'harvest') { AU.sfx('unsheathe', .8); AU.sfx('unsheathe', 1.15, .8); AU.sfx('rasp', 1.35); } if (q.kind === 'dark') { e.pc.dark = true; AU.sfx('laugh'); } }
}
function aimLeap(e) { const q = e.q2, l = e.pl; l.tx = clamp(e.x + clamp(P.x - e.x, -q.maxDist, q.maxDist), cam.x + 40, cam.x + W - 40); l.tz = P.z; e.face = l.tx >= e.x ? 1 : -1; }
const inSpot = (x, z, rx, rz) => { const a = (P.x - x) / (rx + P.w * .25), c = (P.z - z) / rz; return P.state !== 'down' && a * a + c * c < 1; };
function castP2(e) {
  const q = e.q2; if (ALT[q.kind]) { ALT[q.kind](e, q); return; }
  if (q.kind === 'graves') {
    const fx0 = e.x + e.face * 46; addFx('crackhit', fx0, e.z + 2, 0, { dur: 1.6 }); for (let k = 0; k < 8; k++) { addFx('dust', fx0 + rnd(-50, 50), e.z + 4, 0, { dur: rnd(.5, .8), scale: rnd(.6, 1), face: k % 2 ? 1 : -1 }); fx.push({ kind: 'debris', x: fx0 + rnd(-30, 30), z: e.z + rnd(-8, 10), y: 0, vy: rnd(180, 420), t: 0, delay: 0, dur: .8, rot: rnd(0, 6), sc: rnd(.7, 1.5) }); }
    AU.sfx('slam'); AU.sfx('summon'); cam.shake = Math.max(cam.shake, 14); addFx('ring', fx0, e.z, 4, { dur: .5, col: q.aura, r: 200 });
    q.spawn.forEach((t, i) => {
      const x = clamp(e.x + (i - 1) * 130 + e.face * 60 + rnd(-24, 24), cam.x + 50, cam.x + W - 50), z = clamp(e.z + [26, -34, 34][i] + rnd(-14, 14), ZMIN + 6, ZMAX), m = spawnEnemy(t, x, z, { summoned: true });
      m.spawnT = m.climb = q.climb + i * .18; m.inView = true;
      for (let k = 0; k < 9; k++) fx.push({ kind: 'debris', x: x + rnd(-20, 20), z: z + rnd(-3, 5), y: 0, vy: rnd(120, 300), t: 0, delay: i * .18 + rnd(0, 1), dur: .6, rot: rnd(0, 6), sc: rnd(.5, 1) });
    });
  } else if (q.kind === 'sunbeam') { hazards.push({ kind: 'beam', t: 0, x: P.x, z: P.z, warn: q.warn, dur: q.warn + q.beam, r: q.radius, dmg: q.dmg * S().dmgMult, e }); AU.sfx('sunCharge'); }
  else if (q.kind === 'wave') {      // the wave starts behind his back and rolls the way he is facing
    const dir = e.face; AU.sfx('slam'); AU.sfx('tide'); cam.shake = Math.max(cam.shake, 18); addFx('ring', e.x + e.face * 50, e.z, 4, { dur: .6, col: '90,220,200', r: 300 });
    for (let k = 0; k < 8; k++) fx.push({ kind: 'debris', x: e.x + e.face * 50 + rnd(-40, 40), z: e.z + rnd(-12, 12), y: 0, vy: rnd(180, 380), t: 0, delay: rnd(0, .1), dur: .8, rot: rnd(0, 6), sc: rnd(.8, 1.5) });
    hazards.push({ kind: 'wave', t: 0, dir, x: dir > 0 ? cam.x - 150 : cam.x + W + 150, z: 430, warn: q.warn, dur: q.warn + (W + 520) / q.speed, sp: q.speed, h: q.height, dmg: q.dmg * S().dmgMult, e });
  } else if (q.kind === 'fury') { AU.sfx('boss'); AU.sfx('roar', .7, 1.2); cam.shake = Math.max(cam.shake, 18); G.flash = Math.max(G.flash, .35); for (let k = 0; k < 3; k++) addFx('ring', e.x, e.z, 60, { dur: .7, col: q.aura, r: 260 + k * 130, delay: k * .12 }); e.fury = { t: 0, next: 0 };
  } else if (q.kind === 'pillars') {
    AU.sfx('slam'); AU.sfx('drake', .95); breakGround(e.x + e.face * 56, e.z + 3, .85); addFx('ring', e.x + e.face * 40, e.z, 4, { dur: .6, col: '255,120,40', r: 300 });
    for (let k = 0; k < 8; k++) fx.push({ kind: 'debris', x: e.x + e.face * 40 + rnd(-50, 50), z: e.z + rnd(-12, 12), y: 0, vy: rnd(200, 420), t: 0, delay: rnd(0, .1), dur: .8, rot: rnd(0, 6), sc: rnd(1, 1.8) });
    e.erupt = { t: 0, next: 0 };
  }
}
function updPhase2(e, dt) {   // timers that keep running whatever the boss is doing; returns true when it starts its special move
  const q = e.d.phase2; if (!q) return false;
  if (!e.p2) { if (e.hp <= e.maxHp * q.at) enterPhase2(e); return false; }
  if (e.fury) {   // Stage 8: red lightning all over the road while he screams
    const u = e.fury; u.t += dt; u.next -= dt; cam.shake = Math.max(cam.shake, 3);
    if (u.next <= 0 && u.t < q.time) {
      u.next += q.gap; let x = 0, z = 0; const aimed = Math.random() < q.aimed;
      for (let k = 0; k < 8; k++) { x = aimed ? P.x + rnd(-14, 14) : rnd(cam.x + 40, cam.x + W - 40); z = clamp(aimed ? P.z + rnd(-4, 4) : rnd(ZMIN, ZMAX), ZMIN, ZMAX); if (aimed || !hazards.some(h => Math.abs(h.x - x) < 96 && Math.abs(h.z - z) < 40)) break; }
      hazards.push({ kind: 'smite', t: 0, x, z, warn: q.warn, dur: q.warn + .42, r: q.radius, dmg: q.dmg * S().dmgMult, e });
    }
    if (u.t >= q.time) e.fury = null;
  }
  if (e.erupt) {   // Stage 7: pillars keep bursting out all over the arena
    const u = e.erupt; u.t += dt; u.next -= dt;
    if (u.next <= 0 && u.t < q.time) {
      u.next += q.gap; let x = 0, z = 0; const aimed = Math.random() < q.aimed;
      for (let k = 0; k < 8; k++) { x = aimed ? P.x + rnd(-14, 14) : rnd(cam.x + 40, cam.x + W - 40); z = clamp(aimed ? P.z + rnd(-4, 4) : rnd(ZMIN, ZMAX), ZMIN, ZMAX); if (aimed || !hazards.some(h => Math.abs(h.x - x) < 74 && Math.abs(h.z - z) < 26)) break; }
      hazards.push({ kind: 'fire', t: 0, x, z, warn: q.warn, dur: q.warn + .7, r: q.radius, d: q.depth, dmg: q.dmg * S().dmgMult, e });
    }
    if (u.t >= q.time) e.erupt = null;
  }
  if (e.dark && (e.dark.t += dt) >= q.alt.fadeIn + q.alt.time + q.alt.fadeOut) e.dark = null;
  if (e.rain) { e.rain.t += dt; if (e.rain.t >= q.alt.time) e.rain = null; }
  if (!runs2(e)) e.p2t -= dt;
  if (e.p2t <= 0 && e.state === 'move' && e.inView && !busyP2() && P.latch !== e) { startP2(e); return e.state !== 'move'; }
  return false;
}
// is one of his special moves still going on? Only when it is completely over does the pause before the next one start to run
const runs2 = e => /^p2/.test(e.state) || e.state === 'mon' && e.mo.p2 || !!(e.fury || e.erupt || e.dark || e.rain) || hazards.some(h => h.e === e && (h.kind === 'sword' || h.kind === 'wave' || h.kind === 'beam' || h.kind === 'fire' || h.kind === 'gust' || h.kind === 'ray')) || eshots.some(s => s.kind === 'bigbone' || s.kind === 'jackbomb');
// ------------------------------------------------------------------ THE REAPER: his scythe leaves his hands and always comes back to them
// ph: out, hang, back = the short throw. away, gone, home = the long one (phase 2). It cuts everybody once on the way out and once on the way back
const SCY = { x: 48, y: 70 };      // where his hand catches it
function aimScythe(e) { e.face = P.x > e.x ? 1 : -1; const x = e.x + e.face * SCY.x, an = Math.atan2(P.z - e.z, Math.max(70, Math.abs(P.x - x))); return e.aim = { x, z: e.z, c: Math.cos(an) * e.face, s: Math.sin(an) }; }
function updScythe(s, dt) {
  const e = s.owner, a = s.a, k = S().dmgMult; if (!e || e.dead) { s.life = 0; return; } const hx = e.x + e.face * SCY.x, hz = e.z, x0 = s.x, next = p => { s.ph = p; s.pt = 0; s.hits = new Set(); }; s.t += dt; s.pt += dt; if ((s.hum = (s.hum || 0) - dt) <= 0 && s.ph !== 'gone') { s.hum = .32; AU.sfx('scytheWhirl', 1, .8); }
  if (s.ph === 'out') { const v = a.speed * (1 - .7 * s.d / a.reach) * dt; s.d += v; s.x += s.c * v; s.z = clamp(s.z + s.s * v, ZMIN - 6, ZMAX + 6); if (s.d >= a.reach * .985) next('hang'); }
  else if (s.ph === 'hang') { if (s.pt >= a.hang) { next('back'); AU.sfx('reaperCall', 1.2, .7); } }
  else if (s.ph === 'back') { const dx = hx - s.x, dz = hz - s.z, L = Math.hypot(dx, dz), v = a.back * Math.min(1, .3 + s.pt * 3) * dt; if (L <= v + 8) return caught(s, e); s.x += dx / L * v; s.z += dz / L * v; }
  else if (s.ph === 'away') { s.x += s.dir * a.speed * Math.min(1, .5 + s.pt * 3) * dt; if (s.x < cam.x - 120 || s.x > cam.x + W + 120) { next('gone'); AU.sfx('reaperCall', .9); } }
  else if (s.ph === 'gone') {      // out of the picture. Then a lane shows which way it comes back: the line the player is standing on
    const q = s.tg && !s.tg.out ? s.tg : P; s.x = s.dir > 0 ? cam.x + W + 118 : cam.x - 118; if (s.pt < a.wait - .3) s.z = q.z; if (s.pt >= a.wait) { next('home'); s.x1 = s.x; s.z1 = s.z; AU.sfx('scythe', 1.1); } return;
  } else { const D = Math.max(120, Math.abs(hx - s.x1)), u = Math.min(1, s.pt * a.back / D); s.x = s.x1 + (hx - s.x1) * u; s.z = s.z1 + (hz - s.z1) * ease((u - .4) / .6); if (u >= 1) return caught(s, e); }
  s.vx = (s.x - x0) / Math.max(dt, .001); const lo = Math.min(x0, s.x) - 50, hi = Math.max(x0, s.x) + 50; eachUp(() => { if (s.hits.has(P) || P.state === 'down' || P.inv > 0 || P.x + P.w * .3 < lo || P.x - P.w * .3 > hi || Math.abs(P.z - s.z) > a.depth || P.y > 84) return; s.hits.add(P); hurtPlayer(a.dmg * k, s.x + (s.x > P.x ? 20 : -20), e, true); });
}
function caught(s, e) { s.life = 0; AU.sfx('anchorGrab', 1.5, .5); e.state = 'recover'; e.cur = null; e.rt = .4; e.swCd = Math.max(e.swCd, .5); addFx('glint', e.x + e.face * SCY.x, e.z + 2, SCY.y, { dur: .3, vx: 0, vy: 60, cold: true }); }
const hisScythe = e => eshots.find(s => s.kind === 'scythe' && s.owner === e && s.life > 0);
function scytheDraw(s) {
  if (s.ph === 'gone') return; const x = s.x - cam.x, y = s.z - s.y; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, s.z, 84, 20, '255,44,60', .3); lightPool(x, y, 84, 70, '255,44,60', .16); ctx.restore(); drawSpr('scythefly', 'spin', Math.floor(s.t * 22) % 8, x, y, (s.dir || s.c || 1) < 0);
}
function reapLane(x0, x1, z, d, p, dir) {      // a strip of floor with arrows: here it comes. p = how far it has filled up
  const lo = Math.min(x0, x1), w = Math.abs(x1 - x0), on = Math.floor(G.clock * (p > .6 ? 16 : 8)) % 2; if (w < 2) return; ctx.save(); ctx.beginPath(); ctx.rect(0, 312, W, H - 312); ctx.clip(); ctx.fillStyle = 'rgba(255,44,60,.17)'; ctx.fillRect(lo, z - d, w, d * 2); const L = w * p; ctx.fillStyle = 'rgba(255,44,60,.28)'; ctx.fillRect(dir > 0 ? x0 : x0 - L, z - d, L, d * 2);
  ctx.fillStyle = on ? '#fff' : 'rgb(255,84,92)'; for (const s of [-1, 1]) ctx.fillRect(lo, Math.round(z + s * d) - 1, w, 3); for (let k = 0; k * 80 < w; k++) { const X = x0 + dir * ((k * 80 + G.clock * 420) % w), f = dir * 12; ctx.beginPath(); ctx.moveTo(X + f, z); ctx.lineTo(X - f * .4, z - 7); ctx.lineTo(X, z); ctx.lineTo(X - f * .4, z + 7); ctx.fill(); } ctx.restore();
}
function drawReaperFloor() {
  for (const e of enemies) if (isReaper(e) && !e.dead && e.state === 'p2cast') { const c = e.pc, q = e.q2; if (q.kind === 'reap' && c.lane && !c.fired) reapLane(e.x + e.face * 40 - cam.x, e.face > 0 ? W + 20 : -20, e.z, q.depth, clamp((c.t - .3) / (c.wind - .3), 0, 1), e.face); if (q.kind === 'whirl') warnRing(e.x - cam.x, e.z, q.radius, q.depth, clamp(c.t / c.wind, 0, 1), '255,44,60'); }
  for (const s of eshots) if (s.kind === 'scythe' && s.ph === 'gone' && s.pt > s.a.wait - s.a.show) reapLane(s.dir > 0 ? W + 20 : -20, s.owner.x + s.owner.face * SCY.x - cam.x, s.z, s.a.depth, clamp((s.pt - s.a.wait + s.a.show) / s.a.show, 0, 1), -s.dir);
}
function reaperFrame(e) {
  const s = e.d.sprite, A = (a, f) => [a, clamp(Math.floor(f), 0, SP[s].anims[a].frames - 1)], c = e.pc, call = () => ['call', frameAt(s, 'call', e.at)];
  if (e.state === 'wind') return A('throw', Math.min(5.5, e.wt / e.windup * 6)); if (e.state === 'away') return e.awT < .36 ? A('throw', 6 + e.awT / .072) : call();
  if (e.state === 'p2cast' && e.q2.kind === 'reap') return c.t < c.wind ? A('throw', Math.min(5.5, c.t / c.wind * 6)) : c.t < c.wind + .36 ? A('throw', 6 + (c.t - c.wind) / .072) : call();
  if (e.state === 'p2cast' && e.q2.kind === 'whirl') return c.t < c.wind ? A('raise', c.t / c.wind * 6) : ['whirl', frameAt(s, 'whirl', c.t)]; return null;
}
// ------------------------------------------------------------------ JACK THE REAPER. reach = his far arm grows out in front of him; whoever it catches is dragged back to him
const JACK = { x: 58, y: 50 };      // his wrist while the arm is out (frames 2 and 3 of 'reach')
function updReach(e, dt) {
  const r = e.rc, a = e.cur.a, f = e.face, L = a.length - JACK.x - 34; r.pt += dt; e.moving = false;
  if (r.ph === 'out') {
    r.x = Math.min(L, r.x + a.speed * dt); const x0 = e.x + f * 16, x1 = e.x + f * (JACK.x + r.x + 34);
    eachUp(() => {
      if (r.hit || !hitsPlayer(Math.min(x0, x1), Math.max(x0, x1), 26, 70, e.z, a.depth)) return; r.hit = true; const kept = guarding(e.x); hurtPlayer(a.dmg * S().dmgMult, e.x, e);
      if (!kept && !P.fake && P.hp > 0 && P.state !== 'down' && G.state !== 'dying') { P.kx = 0; P.pull = { e, t: 0, dur: 1.1, speed: a.pull, stop: 98, claw: true }; r.got = P; AU.sfx('grab'); AU.sfx('bladeStab', 1.2, .6); }
    });
    if (r.hit || r.x >= L) { r.ph = 'hold'; r.pt = 0; }
  } else if (r.ph === 'hold') { if (r.pt >= (r.got ? .02 : .14)) { r.ph = 'back'; r.pt = 0; AU.sfx('ropePull', .8, .8); } }
  else {
    if (r.got && (!r.got.pull || r.got.pull.e !== e)) r.got = null;
    if (r.got) r.x = clamp(Math.abs(r.got.x - e.x) - JACK.x - 14, 0, L); else r.x -= a.back * dt;
    if (r.x <= 0 && !r.got || r.pt > 1.6) { if (r.got) r.got.pull = null; e.rc = null; e.state = 'recover'; e.rt = .45; e.swCd = Math.max(e.swCd, .55); }
  }
}
function reachDraw(e) {      // wood, length after length, and the hand at the end of it
  const r = e.rc, f = e.face, x0 = e.x - cam.x + f * JACK.x, y = Math.round(e.z - JACK.y), X = x0 + f * r.x, n = r.ph === 'back' && r.hit ? 'shut' : 'open';
  if (r.x > 18) { ctx.save(); ctx.beginPath(); ctx.rect(Math.min(x0 - f * 4, X - f * 14), y - 20, Math.abs(X - f * 14 - x0 + f * 4), 40); ctx.clip(); for (let d = Math.ceil(r.x / 32) * 32; d > -32; d -= 32) drawSpr('twigseg', 'fx', 0, X - f * d, y, f < 0); ctx.restore(); }
  ctx.fillStyle = 'rgba(0,0,0,.22)'; ctx.beginPath(); ctx.ellipse(x0 + f * r.x * .5, e.z, r.x * .5 + 26, 5, 0, 0, 7); ctx.fill(); drawSpr('twigarm', n, 0, X, y, f < 0);
}
// the pumpkin bomb: it goes off as soon as it touches somebody or the ground
function updBomb(s, dt) {
  s.x += s.vx * dt; s.z += s.vz * dt; s.y += s.vy * dt; s.vy -= s.g * dt; s.t += dt; s.life -= dt; if (Math.random() < 34 * dt) addFx('cinder', s.x - sgn(s.vx) * 8, s.z, s.y + 18, { dur: rnd(.25, .5), vx: rnd(-40, 40), vy: rnd(20, 110) });
  let on = s.y <= 0 || s.life <= 0; eachUp(() => { if (P.state !== 'down' && P.inv <= 0 && Math.abs(P.x - s.x) < P.w * .45 + 14 && Math.abs(P.z - s.z) < 18 && s.y > P.y - 14 && s.y < P.y + P.h + 6) on = true; }); if (!on) return;
  s.life = 0; const y = Math.max(0, s.y); AU.sfx('boom', .9); cam.shake = Math.max(cam.shake, 12); addFx('blast', s.x, s.z + 2, y + 16, { dur: .7, r: s.r * 1.15, fire: true }); addFx('ring', s.x, s.z, 4, { dur: .42, col: '255,140,40', r: s.r * 1.6 }); addFx('crackhit', s.x, s.z, 0, { dur: 1.3 });
  for (let k = 0; k < 22; k++) addFx('cinder', s.x + rnd(-24, 24), s.z + rnd(-6, 8), y + rnd(4, 50), { dur: rnd(.4, 1), vx: rnd(-230, 230), vy: rnd(40, 280) }); for (let k = 0; k < 12; k++) addFx('rind', s.x + rnd(-14, 14), s.z + 2, y + rnd(8, 34), { dur: rnd(.6, 1), vx: rnd(-240, 240), vy: rnd(90, 300), s: rnd(2, 4) }); for (const d of [-1, 1]) addFx('dust', s.x + d * s.r * .6, s.z + 2, 0, { dur: .6, scale: .9, face: d });
  eachUp(() => { if (P.inv <= 0 && P.y < 110 && inSpot(s.x, s.z, s.r, s.r * .42)) hurtPlayer(s.dmg, s.x, s.owner); });
}
// the harvest: every claw out, right across the field, out of the picture, and back again on the line somebody is standing on
function updHarvest(e, q, c, dt) {
  c.pt += dt; const x0 = e.x, cut = () => { const lo = Math.min(x0, e.x) - (c.dir < 0 ? 100 : 6), hi = Math.max(x0, e.x) + (c.dir > 0 ? 100 : 6); eachUp(() => { if (c.hits.has(P) || !hitsPlayer(lo, hi, 0, 84, e.z, q.depth)) return; c.hits.add(P); hurtPlayer(q.dmg * S().dmgMult, e.x - c.dir * 30, e); }); };
  if (c.ph !== 'gone') { c.hum = (c.hum || 0) - dt; if (c.hum <= 0) { c.hum = .24; AU.sfx('scytheWhirl', 1.15, .8); } if (Math.random() < dt * 50) addFx(Math.random() < .5 ? 'dust' : 'puff', e.x - c.dir * rnd(10, 60), e.z + rnd(-8, 12), 0, { dur: .4, scale: .6, face: -c.dir }); }
  if (c.ph === 'go') { e.x += c.dir * q.speed * Math.min(1, .3 + c.pt * 3) * dt; cut(); if (e.x < cam.x - 150 || e.x > cam.x + W + 150) { c.ph = 'gone'; c.pt = 0; e.air = true; AU.sfx('cackle', .62); } }
  else if (c.ph === 'gone') { if (c.pt < q.wait - .3) c.z = P.z; if (c.pt >= q.wait) { Object.assign(c, { ph: 'home', pt: 0, dir: -c.dir, hits: new Set() }); e.air = false; e.z = clamp(c.z, ZMIN, ZMAX); e.face = c.dir; AU.sfx('slashBig', .8); } }
  else { const left = (c.x0 - e.x) * c.dir; e.x += c.dir * q.speed * clamp(left / 170, .24, 1) * dt; if (left > 60) cut(); if ((c.x0 - e.x) * c.dir <= 0) { e.x = c.x0; e.state = 'recover'; e.cur = null; e.rt = .8; e.swCd = 1; } }
}
function jackFrame(e) {
  const A = (a, f) => [a, Math.min(SP.jack.anims[a].frames - 1, Math.floor(f))], c = e.pc, k = e.state === 'p2cast' && e.q2.kind;
  if (e.state === 'wind') return A('reach', e.wt < e.windup * .4 ? 0 : 1); if (e.state === 'reach') return A('reach', 2 + Math.floor(e.at * 9) % 2); if (e.state === 'recover' && e.cur) return A('reach', 4);
  if (k === 'pumpkin') { const p = c.t / c.wind, u = c.t - c.wind; return A('bomb', p < .22 ? 0 : p < .46 ? 1 : p < .74 ? 2 : u < 0 ? 3 : u < .16 ? 4 : 5); }
  if (k === 'harvest') { const p = c.t / c.wind; return !c.fired ? A('claws', p < .2 ? 0 : p < .42 ? 1 : 2 + Math.floor(c.t * 8) % 2) : ['sweep', frameAt('jack', 'sweep', c.t)]; } return null;
}
function drawJackFloor() {
  for (const e of enemies) if (!e.dead && e.state === 'wind' && e.cur && e.cur.a.type === 'charge') reapLane(e.x + e.face * 20 - cam.x, e.face > 0 ? W + 20 : -20, e.z, e.cur.a.depth, clamp(e.wt / e.windup, 0, 1), e.face);
  for (const e of enemies) if (e.d.hop && !e.dead && e.state === 'leap' && e.cur.a.dmg > 0) { const T = e.leapT - e.lt; if (T > 0) { ctx.fillStyle = 'rgba(150,236,106,.22)'; ctx.beginPath(); ctx.ellipse(e.x + e.lvx * T - cam.x, clamp(e.z + e.lvz * T, ZMIN, ZMAX), e.w * .55, e.w * .18, 0, 0, 7); ctx.fill(); } }
  for (const e of enemies) if (e.type === 'jackBoss' && !e.dead) {
    const c = e.pc, q = e.q2, a = e.cur && e.cur.a; if (e.state === 'wind' && a && a.type === 'reach') reapLane(e.x + e.face * 16 - cam.x, e.x + e.face * a.length - cam.x, e.z, a.depth, clamp(e.wt / e.windup, 0, 1), e.face); if (e.state !== 'p2cast') continue;
    if (q.kind === 'pumpkin' && !c.fired && c.tx != null && c.t > c.wind * .4) warnRing(c.tx - cam.x, c.tz, q.radius, q.radius * .42, .25 * c.t / c.wind, '255,130,30');
    if (q.kind === 'harvest' && !c.fired && c.t > .3) reapLane(e.x + e.face * 20 - cam.x, e.face > 0 ? W + 20 : -20, e.z, q.depth, clamp((c.t - .3) / (c.wind - .3), 0, 1), e.face);
    if (q.kind === 'harvest' && c.ph === 'gone' && c.pt > q.wait - q.show) reapLane(c.dir > 0 ? W + 20 : -20, c.x0 - cam.x, c.z, q.depth, clamp((c.pt - q.wait + q.show) / q.show, 0, 1), -c.dir);
  }
  for (const s of eshots) if (s.kind === 'jackbomb') warnRing(s.tx - cam.x, s.tz, s.r, s.r * .42, clamp(.25 + .75 * s.t / s.T, 0, 1), '255,130,30');
}
// ---- the second special moves (numbers: `alt` in balance.js)
const RAY = { x: 34, y: 105 }, MAW = { x: 62, y: 74 };      // where the ankh points from and where the Alpha's muzzle is, in px from his feet
const ALT = {
  hand(e) {      // off it comes, and away it goes
    e.noHand = true; e.p2t = 1e9; const m = spawnEnemy('frankHand', e.x + e.face * 84, e.z, { summoned: true }), T = clamp(Math.abs(P.x - m.x) / 620, .3, .6); Object.assign(m, { inView: true, face: e.face, hs: 'thrown', ht: 0, gCd: rr(m.d.loose.first), y: 96, th: { x0: m.x, z0: e.z, y0: 96, x1: clamp(P.x, cam.x + 40, cam.x + W - 40), z1: P.z, T } });
    AU.sfx('tear'); AU.sfx('swoop', .9); cam.shake = Math.max(cam.shake, 7); for (let k = 0; k < 8; k++) addFx('rind', e.x + e.face * 30, e.z + 2, rnd(56, 84), { dur: rnd(.4, .7), vx: rnd(-90, 90), vy: rnd(40, 180), s: 2, col: k % 2 ? '#140f12' : '#96283a' });
  },
  pumpkin(e, q) {
    const c = e.pc, sx = e.x + e.face * 72, sy = 92, T = clamp(Math.abs(c.tx - sx) / q.speed, .6, 1.05), vy = (-sy + .5 * q.gravity * T * T) / T;
    eshots.push({ kind: 'jackbomb', x: sx, z: e.z, y: sy, vx: (c.tx - sx) / T, vz: (c.tz - e.z) / T, vy, g: q.gravity, r: q.radius, dmg: q.dmg * S().dmgMult, owner: e, tx: c.tx, tz: c.tz, T, life: T + 1, t: 0 }); AU.sfx('lob', .8); AU.sfx('cackle', .7, .7);
  },
  harvest(e) { Object.assign(e.pc, { ph: 'go', pt: 0, dir: e.face, x0: clamp(e.x, cam.x + 130, cam.x + W - 130), hits: new Set() }); AU.sfx('slashBig', .75); AU.sfx('giant', 1.3, .5); cam.shake = Math.max(cam.shake, 7); },
  bone(e, q) {      // overarm, at where the player stands now
    const sx = e.x + e.face * 66, sy = 104, T = clamp(Math.abs(P.x - sx) / q.speed, .42, 1.25), vy = (34 + (P.up_ || 0) - sy + .5 * q.gravity * T * T) / T;
    eshots.push({ x: sx, z: e.z, y: sy, vx: (P.x - sx) / T, vz: (P.z - e.z) / T, vy, g: q.gravity, dmg: q.dmg * S().dmgMult, owner: e, life: T + 2, t: 0, kind: 'bigbone', wide: 16 }); AU.sfx('axeBig', .9); AU.sfx('giant', 1.3, .6);
  },
  ray(e) { const h = hazards.find(o => o.kind === 'ray' && o.e === e); if (h) h.t = h.warn; AU.sfx('ray'); cam.shake = Math.max(cam.shake, 12); addFx('ring', e.x + e.face * RAY.x, e.z, RAY.y, { dur: .4, col: '255,122,230', r: 110 }); },
  gust(e, q) {
    AU.sfx('alphaHowl', 1); AU.sfx('gale'); cam.shake = Math.max(cam.shake, 12); hazards.push({ kind: 'gust', t: 0, warn: 0, dur: (W + 260) / q.speed, dir: e.face, x: e.x + e.face * MAW.x, z: e.z, sp: q.speed, d: q.depth, h: q.height, push: q.push, dmg: q.dmg * S().dmgMult, e });
    for (let k = 0; k < 8; k++) addFx('dust', e.x + e.face * rnd(30, 120), e.z + rnd(-14, 14), 0, { dur: rnd(.4, .7), scale: rnd(.6, 1), face: e.face });
  },
  reap(e, q) { AU.sfx('scythe', .8, 1.2); AU.sfx('giant', 1.3, .6); cam.shake = Math.max(cam.shake, 6); eshots.push({ kind: 'scythe', ph: 'away', dir: e.face, x: e.x + e.face * 60, z: e.z, y: 46, a: q, owner: e, tg: P, vx: e.face, vy: 0, g: 0, t: 0, pt: 0, life: 9, hits: new Set() }); },
  whirl(e) { AU.sfx('scythe', .7); AU.sfx('rasp', 1, 1.2); cam.shake = Math.max(cam.shake, 8); e.pc.hit = new Map(); e.pc.hum = 0; addFx('ring', e.x, e.z, 40, { dur: .5, col: '255,44,60', r: 220 }); },
  dark(e) { e.dark = { t: 0 }; AU.sfx('cloak', .5); },
  rain(e) { e.rain = { t: 0 }; AU.sfx('rain'); AU.sfx('tide', 1.2, .5); cam.shake = Math.max(cam.shake, 10); addFx('ring', e.x, e.z, 120, { dur: .7, col: '90,200,220', r: 360 }); },
  host(e, q) {
    AU.sfx('heaven', .6); AU.sfx('thunder', .8, .7); cam.shake = Math.max(cam.shake, 14); G.flash = Math.max(G.flash, .25); for (let k = 0; k < 2; k++) addFx('ring', e.x, e.z, 200, { dur: .7, col: '255,60,50', r: 280 + k * 140, delay: k * .12 });
    for (let i = 0; i < q.count; i++) {      // one lane each, spread over the screen but never right on top of anybody
      let x = cam.x + W * (i + .5) / q.count + rnd(-40, 40); const z = clamp(ZMIN + 14 + (i * 2 % 5) * (ZMAX - ZMIN - 28) / 4 + rnd(-8, 8), ZMIN, ZMAX); for (const p of players) if (Math.abs(p.x - x) < 70 && Math.abs(p.z - z) < 40) x += x < p.x ? -90 : 90;
      const m = spawnEnemy(q.spawn[i % q.spawn.length], clamp(x, cam.x + 40, cam.x + W - 40), z, { summoned: true }); m.fall = q.fall; m.spawnT = q.fall + i * .14; m.inView = true; m.zDelay = rnd(0, .4);
    }
  }
};
const darkness = () => { for (const e of enemies) if (e.dark && !e.dead) { const q = e.d.phase2.alt, t = e.dark.t; return clamp(t < q.fadeIn ? t / q.fadeIn : 1 - (t - q.fadeIn - q.time) / q.fadeOut, 0, 1); } return 0; };
const raining = () => enemies.find(e => e.rain && !e.dead), rainF = () => { const e = raining(); return e ? e.d.phase2.alt.slow : 1; };
// Stage 7, the stream of fire. The spot on the ground runs after the place where the player was half a second ago, and never faster than `speed`
function mouthOf(e) {      // where his open mouth is right now, on the screen (x without the camera, y down): deep inside it, and between the lips
  const s = SP[e.d.sprite], [an, fi] = enemyFrame(e), E = s.mouth && s.mouth[an], i = Math.floor(fi) * 4, k = PX * (e.d.spriteScale || 1) / s.res, q = E && E.length >= i + 4 ? E.slice(i, i + 4) : [108, 198, 133, 187]; return [[e.x + e.face * q[0] * k, e.z - e.y - q[1] * k], [e.x + e.face * q[2] * k, e.z - e.y - q[3] * k]];
}
function updLaser(e, dt) {
  const q = e.q2, l = e.lz; l.t += dt; if (l.tg.out || l.tg.hp <= 0) l.tg = P; const T = l.tg, home = clamp(T.x + 340, cam.x + W - 230, cam.x + W - (T.x > cam.x + W - 150 ? 62 : 96)), hz = clamp(T.z - 26, ZMIN, ZMIN + 60);
  l.log.push({ t: l.t0 = (l.t0 || 0) + dt, x: T.x, z: T.z }); while (l.log.length > 1 && l.log[1].t <= l.t0 - q.delay) l.log.shift(); const seen = l.log[0];
  if (l.st === 'crouch') { e.face = cam.x + W - 150 > e.x ? 1 : -1; if (l.t >= q.windup) { l.st = 'up'; l.t = 0; l.x0 = e.x; l.z0 = e.z; e.hov = true; AU.sfx('cloak', .55, 1.2); cam.shake = Math.max(cam.shake, 8); for (let k = 0; k < 10; k++) addFx('dust', e.x + (k % 2 ? 1 : -1) * rnd(15, 180), e.z + rnd(-10, 14), 0, { dur: rnd(.6, .9), scale: rnd(.9, 1.7), face: k % 2 ? 1 : -1, alpha: .8 }); } return; }
  const bob = Math.sin(G.clock * 3.2) * 7;
  if (l.st === 'up') {
    const u = Math.min(1, l.t / q.rise), k = u * u * (3 - 2 * u); e.x = l.x0 + (home - l.x0) * k; e.z = l.z0 + (hz - l.z0) * k; e.y = (q.height + bob) * k; if (u > .55) e.face = -1;
    if (u >= 1) { l.st = 'charge'; l.t = 0; e.face = -1; l.x = clamp(T.x + 150, cam.x + 40, e.x - 120); l.z = T.z; AU.sfx('sunCharge', .7); } return;
  }
  if (l.st === 'down') { const u = Math.min(1, l.t / q.fall); e.y = l.y0 * (1 - u * u); e.z = l.z0; if (u >= 1) { e.y = 0; e.hov = false; e.lz = null; e.state = 'recover'; e.cur = null; e.landT = 0; e.rt = .6; AU.sfx('slam'); cam.shake = Math.max(cam.shake, 12); addFx('crackhit', e.x, e.z, 0, { dur: 1.4 }); addFx('ring', e.x, e.z, 4, { dur: .45, col: '255,120,40', r: 250 }); for (let k = 0; k < 10; k++) addFx('dust', e.x + (k % 2 ? 1 : -1) * rnd(15, 165), e.z + rnd(-10, 14), 0, { dur: rnd(.5, .9), scale: rnd(.9, 1.6), face: k % 2 ? 1 : -1 }); } return; }
  e.y = q.height + bob; e.x += clamp(home - e.x, -90 * dt, 90 * dt); e.z += clamp(hz - e.z, -30 * dt, 30 * dt); e.face = -1;
  const [ex, ey] = mouthOf(e)[1], dx = seen.x - l.x, dz = seen.z - l.z, L = Math.hypot(dx, dz * 1.6) || 1, st = Math.min(1, q.speed * dt / L); l.x = clamp(l.x + dx * st, cam.x + 16, Math.min(ex + 100, cam.x + W - 16)); l.z = clamp(l.z + dz * st, ZMIN, ZMAX);
  const an = Math.atan2(l.z - ey, ex - l.x) * 180 / Math.PI, w = clamp((an - 8) / 8, 0, 8); if (Math.abs(w - l.k) > .6) l.k = clamp(l.k + sgn(w - l.k), 0, 8) | 0; l.k = Math.round(l.k); l.lean = clamp((an - 72) * Math.PI / 180, 0, .62);      // the head follows the beam step by step; what the neck cannot do the whole body leans
  if (l.st === 'charge') { if (Math.random() < 50 * dt) { const a = rnd(0, 6.28), r = rnd(30, 60); addFx('cinder', ex + Math.cos(a) * r, e.z + 2, e.z - ey + Math.sin(a) * r, { dur: .3, vx: -Math.cos(a) * r * 3, vy: -Math.sin(a) * r * 3 }); } if (l.t >= q.charge) { l.st = 'burn'; l.t = 0; AU.sfx('firebeam'); cam.shake = Math.max(cam.shake, 10); } return; }
  l.hum -= dt; if (l.hum <= 0) { l.hum = .42; AU.sfx('firehum'); } cam.shake = Math.max(cam.shake, 2);
  if (Math.random() < 46 * dt) addFx('cinder', l.x + rnd(-12, 12), l.z + 2, rnd(0, 8), { dur: rnd(.3, .7), vx: rnd(-130, 130), vy: rnd(80, 300) }); l.sc = (l.sc || 0) - dt; if (l.sc <= 0) { l.sc = .09; addFx('scorch', l.x + rnd(-4, 4), l.z + rnd(-2, 2), 0, { dur: 1.3 }); }
  eachUp(() => {      // the spot on the ground, and everything the beam goes through on its way there
    const c = l.hit.get(P) || 0; if (c > l.t || P.state === 'down' || P.inv > 0) return; const t = clamp((ex - P.x) / ((ex - l.x) || 1), 0, 1), bz = e.z + (l.z - e.z) * t, by = (e.z - ey) * (1 - t);      // (height above the ground at the player's place)
    const spot = P.y < 34 && inSpot(l.x, l.z, q.radius, q.radius * .5), thru = P.x > Math.min(l.x, ex) && P.x < Math.max(l.x, ex) && Math.abs(bz - P.z) < 13 && by > P.y - 4 && by < P.y + P.h * .85;
    if (spot || thru) { l.hit.set(P, l.t + q.tick); hurtPlayer(q.dmg * S().dmgMult, l.x + (P.x >= l.x ? -20 : 20), e); }
  });
  if (l.t >= q.time) { l.st = 'down'; l.t = 0; l.y0 = e.y; l.z0 = e.z; l.lean = 0; AU.sfx('swoop', .6); }
}
function updP2State(e, dt) {
  const q = e.q2;
  if (e.state === 'p2laser') { updLaser(e, dt); return; }
  if (e.state === 'p2cast') { const c = e.pc; c.t += dt;
    if (q.kind === 'ray') {      // he slides into line with the player, then the lane appears and he does not move any more
      if (c.t < q.line) { e.z = clamp(e.z + clamp(P.z - e.z, -260 * dt, 260 * dt), ZMIN, ZMAX); e.face = P.x > e.x ? 1 : -1; } else if (!c.lane) { c.lane = true; hazards.push({ kind: 'ray', t: 0, warn: q.windup - q.line, dur: q.windup - q.line + q.time, dir: e.face, x: e.x + e.face * RAY.x, z: e.z, y: RAY.y, d: q.depth, dmg: q.dmg * S().dmgMult, e }); }
    }
    if (q.kind === 'gust' && c.t < c.wind * .7) { e.face = P.x > e.x ? 1 : -1; e.z = clamp(e.z + clamp(P.z - e.z, -60 * dt, 60 * dt), ZMIN, ZMAX); }
    if (q.kind === 'bone' && !c.fired) e.face = P.x > e.x ? 1 : -1;
    if (q.kind === 'pumpkin' && !c.fired) { e.face = P.x > e.x ? 1 : -1; if (c.tx == null || c.t < c.wind - q.lock) { c.tx = clamp(P.x, cam.x + 30, cam.x + W - 30); c.tz = P.z; } }
    if (q.kind === 'harvest') { if (c.fired) { updHarvest(e, q, c, dt); return; } if (c.t < .3) { e.face = P.x > e.x ? 1 : -1; e.z = clamp(e.z + clamp(P.z - e.z, -190 * dt, 190 * dt), ZMIN, ZMAX); } }
    if (q.kind === 'reap') { if (c.t < .3) { e.face = P.x > e.x ? 1 : -1; e.z = clamp(e.z + clamp(P.z - e.z, -150 * dt, 150 * dt), ZMIN, ZMAX); } else c.lane = true; if (c.fired && !hisScythe(e)) { if (e.state === 'p2cast') { e.state = 'recover'; e.cur = null; e.rt = .4; } return; } }      // he waits for it with his hand out
    if (q.kind === 'whirl' && c.fired) {      // round and round, after the player
      const v = q.speed * slowF(e) * Math.min(1, (c.t - c.wind) * 3), dx = P.x - e.x, dz = P.z - e.z; if (Math.abs(dx) > 8) e.x += sgn(dx) * v * dt; if (Math.abs(dz) > 3) e.z = clamp(e.z + sgn(dz) * v * .5 * dt, ZMIN, ZMAX); e.face = dx > 0 ? 1 : -1; c.hum -= dt; if (c.hum <= 0) { c.hum = .28; AU.sfx('scytheWhirl', .85); } if (Math.random() < dt * 20) addFx('dust', e.x + rnd(-90, 90), e.z + rnd(-10, 16), 0, { dur: .45, scale: .45, face: Math.random() < .5 ? 1 : -1 });
      eachUp(() => { if ((c.hit.get(P) || 0) > c.t || P.state === 'down' || P.inv > 0 || P.y > 104) return; const a = (P.x - e.x) / (q.radius + P.w * .25), b = (P.z - e.z) / q.depth; if (a * a + b * b < 1) { c.hit.set(P, c.t + q.tick); hurtPlayer(q.dmg * S().dmgMult, e.x, e); } }); if (c.t >= c.wind + c.tail) { e.state = 'recover'; e.cur = null; e.rt = .75; e.swCd = 1; return; }
    }
    if (!c.fired && c.t >= c.wind) { c.fired = true; castP2(e); } if (c.t >= c.wind + c.tail) e.state = 'move'; return; }
  if (e.state === 'p2leap') {
    const l = e.pl; l.t += dt; if (l.t < q.lockAt) aimLeap(e);
    if (l.t < q.warn) return;
    if (!l.go) { l.go = true; l.x0 = e.x; l.z0 = e.z; AU.sfx('pounce', .6); }
    const u = Math.min(1, (l.t - q.warn) / q.flight); e.x = l.x0 + (l.tx - e.face * 26 - l.x0) * u; e.z = l.z0 + (l.tz - l.z0) * u; e.y = 4 * q.height * u * (1 - u);
    if (u > .55 && !l.sfx) { l.sfx = true; AU.sfx('clawBig', .75); }
    if (u > .72 && !l.hit && strike(e, () => { if (!(P.y < e.y + e.h && inSpot(l.tx, l.tz, q.radius, q.radius * .42))) return false; hurtPlayer(q.dmg * S().dmgMult, e.x, e); return true; })) l.hit = true;
    if (u >= 1) { e.y = 0; AU.sfx('slam'); cam.shake = Math.max(cam.shake, 10); addFx('ring', l.tx, l.tz, 4, { dur: .4, col: q.aura, r: q.radius * 1.4 }); e.pl = null; e.state = 'recover'; e.cur = null; e.landT = .5; e.rt = .5; }
    return;
  }
  const v = e.vb, home = cam.x + W / 2 + Math.sin(e.at * .8) * 230; v.t += dt; e.air = true; e.face = P.x > e.x ? 1 : -1;
  if (v.st === 'up') { const u = Math.min(1, v.t / .9); e.y = 40 + (q.height - 40) * u * (2 - u); if (u >= 1) { v.st = 'swarm'; v.t = 0; } }
  else if (v.st === 'swarm') {
    e.y = q.height + Math.sin(e.at * 3) * 8; e.x += clamp(home - e.x, -170 * dt, 170 * dt); v.next -= dt;
    if (v.left > 0 && v.next <= 0) {
      v.next = q.gap; const n = q.bats - v.left; v.left--; const m = spawnEnemy('bat', e.x + rnd(-20, 20), e.z, { summoned: true }), sd = n % 2 ? 1 : -1;
      Object.assign(m, { isBat: true, swarm: true, hp: 1, maxHp: 1, dmg: q.dmg * S().dmgMult, y: e.y - 20, inView: true, kx: sd * rnd(200, 620), orb: rnd(80, 420), nextDive: rnd(1.2, 4) }); if (n % 4 === 0) AU.sfx('bat');
    }
    if (v.left <= 0 && !enemies.some(m => m.swarm && !m.dead)) { v.st = 'down'; v.t = 0; v.y0 = e.y; v.z0 = e.z; AU.sfx('bat'); }
  } else { const u = Math.min(1, v.t / .8); e.y = v.y0 * (1 - u * u); if (u >= 1) { e.y = 0; e.air = false; e.vb = null; e.state = 'recover'; e.cur = null; e.rt = .7; e.p2t = q.every; addFx('poof', e.x, e.z, 20, { dur: .5, scale: 1.8 }); AU.sfx('suck'); } }
  e.x = clamp(e.x, cam.x + 60, cam.x + W - 60);
}
const swarmLeft = e => e.vb ? e.vb.left + enemies.filter(m => m.swarm && !m.dead).length : 0;
const been = h => h.hits && h.hits.has(P), mark = h => (h.hits || (h.hits = new Set())).add(P);      // every hazard hurts each player at most once
function updHazards(dt) {
  for (const h of hazards) {
    h.t += dt; if (h.kind === 'acid') { updAcid(h, dt); continue; } if (h.kind === 'wine' || h.kind === 'embers') { updPatch(h, dt); continue; } if (h.follow && h.t < h.follow) { const q = h.tg && !h.tg.out ? h.tg : P; h.x = clamp(q.x, cam.x + 20, cam.x + W - 20); h.z = q.z; } if (h.kind === 'wave' && h.t < h.warn) cam.shake = Math.max(cam.shake, 2.5); if (h.kind === 'ray' && h.e && h.e.dead) h.t = h.dur; if (h.t < h.warn) continue; const e = h.e && !h.e.dead ? h.e : null;
    if (h.kind === 'wave') {      // only the wall of water at the front hurts, once; anyone high enough passes over it
      const old = h.x; h.x += h.dir * h.sp * dt; cam.shake = Math.max(cam.shake, 2); if (!h.sfx) { h.sfx = true; AU.sfx('tide'); }
      const front = h.x + h.dir * 14; eachUp(() => { const lo = Math.min(old, front) - P.w * .3, hi = Math.max(old, front) + P.w * .3;
      if (!been(h) && P.x > lo && P.x < hi) { if (P.y < h.h && P.state !== 'down' && P.inv <= 0) { mark(h); hurtPlayer(h.dmg, h.x - h.dir * 30, e); for (let k = 0; k < 6; k++) addFx('drop', P.x + rnd(-14, 14), P.z, rnd(10, 60), { dur: .5, vx: h.dir * rnd(40, 160), vy: rnd(80, 220) }); } } });
      continue;
    }
    if (h.kind === 'ray') { cam.shake = Math.max(cam.shake, 4); if (h.t < h.dur - .1) eachUp(() => { if (!been(h) && P.inv <= 0 && P.state !== 'down' && (P.x - h.x) * h.dir > -12 && Math.abs(P.z - h.z) < h.d && P.y < h.y + 14 && P.y + P.h > h.y - 14) { mark(h); hurtPlayer(h.dmg, P.x - h.dir * 40, e); } }); continue; }
    if (h.kind === 'gust') {
      const old = h.x; h.x += h.dir * h.sp * dt; if (Math.random() < 26 * dt) addFx('dust', h.x - h.dir * rnd(0, 40), h.z + rnd(-10, 14), 0, { dur: rnd(.4, .7), scale: rnd(.5, .9), face: h.dir, alpha: .7 });
      eachUp(() => { if (!been(h) && P.state !== 'down' && P.inv <= 0 && P.x > Math.min(old, h.x) - 34 && P.x < Math.max(old, h.x) + 34 && Math.abs(P.z - h.z) < h.d && P.y < h.h) { mark(h); const hp = P.hp; hurtPlayer(h.dmg, h.x - h.dir * 60, e); if (P.hp < hp || P.hp > 0 && !P.fake) P.kx = h.dir * h.push * (guarding(h.x - h.dir * 60) ? BK().push : 1); } }); continue;
    }
    if (h.kind === 'sword') { if (!h.on) { h.on = true; AU.sfx('impale', 1.2, .7); AU.sfx('clink', .8, .6); cam.shake = Math.max(cam.shake, 4); addFx('dust', h.x, h.z + 2, 0, { dur: .4, scale: .6 }); for (let k = 0; k < 5; k++) addFx('rind', h.x + rnd(-6, 6), h.z + 2, 3, { dur: rnd(.3, .6), vx: rnd(-110, 110), vy: rnd(60, 180), s: rnd(2, 4), col: '#6b4a2e' }); } if (h.t < h.warn + .12) eachUp(() => { if (!been(h) && P.inv <= 0 && inSpot(h.x, h.z, h.r, h.r * .42)) { mark(h); hurtPlayer(h.dmg, h.x, e); } }); continue; }
    if (h.kind === 'smite') { if (!h.on) { h.on = true; skyStrike(h.x, h.z); } if (h.t < h.warn + .16) eachUp(() => { if (!been(h) && P.inv <= 0 && inSpot(h.x, h.z, h.r, h.r * .42)) { mark(h); hurtPlayer(h.dmg, h.x, e); } }); continue; }      // jumping does not help: it comes from above
    if (!h.on) { h.on = true; if (h.kind === 'beam') { AU.sfx('sunbeam'); cam.shake = Math.max(cam.shake, 14); addFx('ring', h.x, h.z, 4, { dur: .5, col: '255,226,120', r: h.r * 2 }); } else { AU.sfx('pillar', 1.1, .7); for (let k = 0; k < 3; k++) addFx('spark', h.x + rnd(-16, 16), h.z, rnd(4, 60), { dur: .3, scale: rnd(.8, 1.5), delay: rnd(0, .1) }); } }
    const live = h.kind === 'beam' ? h.t < h.warn + .35 : h.t < h.warn + .45;
    if (live) eachUp(() => { if (!been(h) && P.inv <= 0 && (h.kind === 'beam' || P.y < 130) && inSpot(h.x, h.z, h.r, h.kind === 'beam' ? h.r * .42 : h.d)) { mark(h); hurtPlayer(h.dmg, h.x, e); } });
  }
  hazards = hazards.filter(h => h.t < h.dur);
}
function warnRing(x, z, rx, ry, p, col) {   // the marker every phase 2 attack uses: a filling disc inside a blinking ring
  ctx.save(); ctx.fillStyle = `rgba(${col},${.16 + .1 * p})`; ctx.beginPath(); ctx.ellipse(x, z, rx, ry, 0, 0, 7); ctx.fill(); ctx.fillStyle = `rgba(${col},${.3 + .25 * p})`; ctx.beginPath(); ctx.ellipse(x, z, rx * p, ry * p, 0, 0, 7); ctx.fill();
  ctx.lineWidth = 3; ctx.strokeStyle = Math.floor(G.clock * (p > .5 ? 14 : 7)) % 2 ? '#fff' : `rgb(${col})`; ctx.beginPath(); ctx.ellipse(x, z, rx, ry, 0, 0, 7); ctx.stroke(); ctx.restore();
}
function drawHazardFloor() {
  for (const e of enemies) if (e.state === 'p2leap' && e.pl && !e.dead) { const q = e.d.phase2; warnRing(e.pl.tx - cam.x, e.pl.tz, q.radius, q.radius * .42, clamp(e.pl.t / (q.warn + q.flight), 0, 1), '255,50,40'); }
  for (const e of enemies) if (e.lz && !e.dead) drawGazeSpot(e); for (const h of hazards) { if (h.kind === 'acid') { acidFloor(h); continue; } if (h.kind === 'wine' || h.kind === 'embers') { patchDraw(h); continue; } if (h.kind === 'gust') continue; if (h.kind === 'ray') { drawRayLane(h); continue; } if (h.kind === 'wave') { if (h.t < h.warn) drawWaveWarn(h); continue; } if (h.t >= h.warn + .1) continue; const p = clamp(h.t / h.warn, 0, 1); warnRing(h.x - cam.x, h.z, h.r, h.kind === 'fire' ? h.d : h.r * .42, p, h.kind === 'beam' ? '255,206,70' : h.kind === 'smite' ? '255,40,34' : '255,90,30'); }
  drawReaperFloor(); drawJackFloor(); drawMonFloor(); drawSwampFloor(); each(() => { if (P.dv || P.wetT > 0) diveFloor(); }); for (const e of enemies) if (e.aim && !e.dead) drawLane(e);
}
// ---- the tidal wave and Jragon's lava wave: sprites (tools/r3d/waves.py), cut into bands across the street that are drawn between the fighters, so everybody stands in the water properly
const WV = { lanes: 14, z0: 340, z1: 616 }, waveZ = i => WV.z0 + (i + .5) * (WV.z1 - WV.z0) / WV.lanes;
const drawWaveSlice = (h, i) => { if (h.t >= h.warn) drawSpr('tidewave', 'b' + i, frameAt('tidewave', 'b' + i, h.t), h.x - cam.x, 0, h.dir < 0); };
function lavaSlice(a, i) {
  if (i === 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(a.x - cam.x + a.dir * 60, 430, 190, 96, '255,96,20', .38); ctx.restore(); }
  drawSpr('lavawave', 'b' + i, frameAt('lavawave', 'b' + i, a.t), a.x - cam.x, 0, a.dir < 0);
}
function drawWaveText(h) { if (h.t >= h.warn) return; const on = Math.floor(G.clock * 8) % 2, x = (h.dir > 0 ? 0 : W) + h.dir * 120; words('JUMP!', x, ZMIN - 30, fnt(28), on ? '#fff' : '#46ffc8', 6, '#0a1414', 'center'); }
function drawWaveWarn(h) {      // the side it will come from: rising foam and arrows across the street
  const p = h.t / h.warn, sx = h.dir > 0 ? 0 : W, on = Math.floor(G.clock * 8) % 2; ctx.save();
  for (const [off, c, k] of [[0, '#17383a', 1], [-7, '#2d5552', 1], [-15, '#4b8078', .9], [-4, '#8fb8a4', 0], [0, '#e2f0e2', 0]]) for (let z = ZMIN - 12; z < H; z += 3) { const T = G.clock, L = Math.round(12 + 38 * p + off + 7 * Math.sin(z * .083 + T * 6) + 5 * Math.sin(z * .21 - T * 9) + 3 * Math.sin(z * .47 + T * 13)); if (L <= 0) continue; ctx.fillStyle = c; const t = k ? L : off ? 7 : 3; ctx.fillRect(h.dir > 0 ? L - t : W - L, z, t, 3); }
  ctx.fillStyle = on ? '#ffffff' : 'rgb(70,255,200)'; for (let k = 0; k < 3; k++) for (const z of [ZMIN + 24, 430, ZMAX - 22]) { const x = sx + h.dir * (84 + k * 40 + p * 26); ctx.globalAlpha = .9 - k * .22; ctx.beginPath(); ctx.moveTo(x, z - 13); ctx.lineTo(x + h.dir * 20, z); ctx.lineTo(x, z + 13); ctx.lineTo(x + h.dir * 7, z); ctx.fill(); }
  ctx.restore();
}
function drawLane(e) {      // where the thunderbolt will fly: a red lane on the floor, solid and blinking once it no longer turns
  const q = e.aim, locked = e.wt >= e.windup - e.cur.a.lock, x = q.x - cam.x, L = e.cur.a.reach ? e.cur.a.reach + 50 : 1100, w = e.cur.a.depth || 13, X = x + q.c * L, Z = q.z + q.s * L, on = Math.floor(G.clock * 14) % 2; ctx.save(); ctx.beginPath(); ctx.rect(0, 312, W, H - 312); ctx.clip();
  ctx.fillStyle = `rgba(255,40,34,${locked ? on ? .5 : .3 : .2})`; ctx.beginPath(); ctx.moveTo(x, q.z - w); ctx.lineTo(X, Z - w); ctx.lineTo(X, Z + w); ctx.lineTo(x, q.z + w); ctx.fill();
  ctx.strokeStyle = locked && on ? '#fff' : 'rgb(255,60,48)'; ctx.lineWidth = 2; for (const s of [-w, w]) { ctx.beginPath(); ctx.moveTo(x, q.z + s); ctx.lineTo(X, Z + s); ctx.stroke(); }
  ctx.fillStyle = locked && on ? '#fff' : 'rgb(255,120,100)'; for (let k = 0; k < 14; k++) { const d = (k * 80 + G.clock * 420) % L, a = x + q.c * d, b = q.z + q.s * d, f = Math.sign(q.c) * 12; ctx.beginPath(); ctx.moveTo(a + f, b); ctx.lineTo(a - f * .4, b - 7); ctx.lineTo(a, b); ctx.lineTo(a - f * .4, b + 7); ctx.fill(); }
  ctx.restore();
}
function drawRayLane(h) {      // the strip of floor the beam is going to cross: it fills up from him outwards, then blinks
  const p = clamp(h.t / h.warn, 0, 1), x0 = h.x - cam.x, x1 = h.dir > 0 ? W + 20 : -20, on = Math.floor(G.clock * (p > .6 ? 16 : 8)) % 2; if (h.t >= h.dur) return; const live = h.t >= h.warn, a = live ? .5 * clamp((h.dur - h.t) / .2, 0, 1) : 1;
  ctx.save(); ctx.fillStyle = `rgba(255,80,210,${.2 * a})`; ctx.fillRect(Math.min(x0, x1), h.z - h.d, Math.abs(x1 - x0), h.d * 2); if (live) { ctx.restore(); return; }
  const L = Math.abs(x1 - x0) * p; ctx.fillStyle = 'rgba(255,80,210,.3)'; ctx.fillRect(h.dir > 0 ? x0 : x0 - L, h.z - h.d, L, h.d * 2); ctx.fillStyle = on ? '#fff' : 'rgb(255,122,230)'; for (const s of [-1, 1]) ctx.fillRect(Math.min(x0, x1), h.z + s * h.d - 1, Math.abs(x1 - x0), 3);
  for (let k = 0; k < 14; k++) { const X = x0 + h.dir * ((k * 80 + G.clock * 420) % 1100), f = h.dir * 12; ctx.beginPath(); ctx.moveTo(X + f, h.z); ctx.lineTo(X - f * .4, h.z - 7); ctx.lineTo(X, h.z); ctx.lineTo(X - f * .4, h.z + 7); ctx.fill(); } ctx.restore();
}
// a beam of light between two points of the screen, in steps of 3 px like everything else: bands from dark to white, the edges running and boiling. C = colours from outside to inside
function pxBeam(xa, ya, xb, yb, w, C, k) {
  const L = Math.hypot(xb - xa, yb - ya), an = Math.atan2(yb - ya, xb - xa), T = G.clock; ctx.save(); ctx.translate(xa, ya); ctx.rotate(an); const st = 6;
  C.forEach((c, i) => { const q = 1 - i / C.length; ctx.fillStyle = c; ctx.beginPath(); const e = [], top = d => w * q * k * Math.min(1, (d + 5) / 26) * (1 + .16 * Math.sin(d * .09 - T * 46 + i) + .1 * Math.sin(d * .031 - T * 29 + i * 2)); for (let d = 0; d <= L; d += st) e.push([d, Math.round(top(d))]); ctx.moveTo(0, 0); for (const [d, y] of e) { ctx.lineTo(d, -y); ctx.lineTo(d + st, -y); } for (const [d, y] of e.reverse()) { ctx.lineTo(d + st, y); ctx.lineTo(d, y); } ctx.fill(); });
  ctx.restore();
}
const PINK = ['rgba(150,30,170,.35)', 'rgba(226,60,206,.8)', '#ff8aec', '#ffd6fa', '#ffffff'];
function drawRay(h) {
  if (h.t < h.warn) return; const u = h.t - h.warn, k = Math.min(1, u / .07) * clamp((h.dur - h.t) / .16, 0, 1), x = h.x - cam.x, y = h.z - h.y, X = h.dir > 0 ? W + 40 : -40; if (k <= 0) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool((x + X) / 2, h.z, Math.abs(X - x) * .6, 26, '255,80,210', .4 * k); ctx.restore(); pxBeam(x, y, X, y, 19, PINK, k); glow(x, y, 46, '255,140,240', .7 * k); for (let q = 0; q < 12; q++) { ctx.fillStyle = q % 3 ? '#ffb4f2' : '#fff'; ctx.fillRect(Math.round(x + (X - x) * ((q * .618 + G.clock * 1.7) % 1)), Math.round(y + Math.sin(q * 9 + G.clock * 11) * 26), 4, 4); }
}
function drawGust(h) { ctx.fillStyle = 'rgba(0,0,0,.18)'; ctx.beginPath(); ctx.ellipse(h.x - cam.x, h.z, 50, 13, 0, 0, 7); ctx.fill(); drawSpr('gust', 'fly', frameAt('gust', 'fly', h.t), h.x - cam.x, h.z - 62, h.dir < 0, { alpha: clamp(h.t / .08, 0, 1) }); }
function drawGazeSpot(e) {      // where the fire meets the ground: a ring while he aims, a pool of light under the flames while he burns
  const l = e.lz, q = e.q2, x = l.x - cam.x; if (l.st === 'charge') { warnRing(x, l.z, q.radius, q.radius * .5, clamp(l.t / q.charge, 0, 1), '255,140,30'); return; } if (l.st !== 'burn') return;
  const r = 1 + .1 * Math.sin(G.clock * 34); ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, l.z, 170 * r, 58 * r, '255,96,20', .5); lightPool(x, l.z, 80 * r, 28 * r, '255,190,80', .45); ctx.restore();
}
// see-through fire from one point of the screen to another. The sprite 'firebeam' is an endless strip; it is laid out along the stream, narrow at the lips and wide at the far end, and then turned into place in one piece
const strip = document.createElement('canvas'), sctx = strip.getContext('2d'), tile = document.createElement('canvas'), tlx = tile.getContext('2d'); strip.width = 1280; strip.height = 150;
function fireBeam(xa, ya, xb, yb, w, k) {
  const s = SP.firebeam, a = s.anims.fx, f = loopFx('firebeam', G.clock), L = Math.min(1270, Math.hypot(xb - xa, yb - ya)), an = Math.atan2(yb - ya, xb - xa), T = G.clock; if (L < 8 || k <= 0) return; tile.width = s.w; tile.height = s.h; ART.blit(tlx, s.a, a.f, f, 0, 0, 1, 1); sctx.clearRect(0, 0, strip.width, strip.height); sctx.imageSmoothingEnabled = false;
  for (let d = 0; d < L; d += 4) { const u = d / L, g = (.30 + .70 * Math.min(1, u * 1.7) ** .7) * w * k * (1 + .07 * Math.sin(d * .045 - T * 38)), h = Math.max(2, Math.round(s.h * g / 2) * 2), y = Math.round(3 * u * Math.sin(d * .021 - T * 23)); sctx.drawImage(tile, d % s.w, 0, 4, s.h, d, 75 - h / 2 + y, Math.min(4, L - d), h); }
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.translate(xa, ya); ctx.rotate(an); lightPool(L * .5, 0, L * .62, 62 * w, '255,96,24', .34 * k); ctx.globalCompositeOperation = 'source-over'; ctx.drawImage(strip, 0, 0, Math.ceil(L), 150, 0, -75, Math.ceil(L), 150); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = .12; ctx.drawImage(strip, 0, 0, Math.ceil(L), 150, 0, -75, Math.ceil(L), 150); ctx.restore();
}
const lightSpr = (n, f, x, y, sc, al) => { drawSpr(n, 'fx', f, x, y, false, { scale: PX * sc }); ctx.save(); ctx.globalCompositeOperation = 'lighter'; drawSpr(n, 'fx', f, x, y, false, { scale: PX * sc, alpha: al }); ctx.restore(); };
function drawGaze(e) {      // out of the throat, between the teeth, down to the spot, where it is thrown out to all sides
  const l = e.lz, k = Math.min(1, l.t / .14) * clamp((e.q2.time - l.t) / .18, 0, 1), [x, y] = leanPt(e, mouthOf(e)[1]), X = l.x - cam.x; fireBeam(x - cam.x, y, X, l.z - 4, 1.35, k); if (k > .3) lightSpr('firesplash', loopFx('firesplash', G.clock), X, l.z + 3, (e.q2.radius / 40) * (.6 + .4 * k), .25); drawMaw(e);
}
function drawMaw(e) {      // the fire that gathers between his jaws, and the glow in his throat
  const l = e.lz; if (l.st !== 'charge' && l.st !== 'burn') return; const p = l.st === 'charge' ? clamp(l.t / e.q2.charge, 0, 1) : 1, [T, M] = mouthOf(e).map(q => leanPt(e, q)); ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(T[0] - cam.x, T[1], 30 + 26 * p, 26 + 20 * p, '255,150,40', .7 * p); lightPool(M[0] - cam.x, M[1], 70 + 60 * p, 60 + 50 * p, '255,96,24', .4 * p); ctx.restore();
  lightSpr('fireorb', loopFx('fireorb', G.clock), M[0] - cam.x, M[1], l.st === 'charge' ? .2 + .62 * p : .5 + .05 * Math.sin(G.clock * 40), .3);
}
const leanPt = (e, [x, y]) => { const a = e.lz && e.lz.lean ? -e.lz.lean : 0; if (!a) return [x, y]; const cx = e.x, cy = e.z - e.y - e.h * .55, dx = x - cx, dy = y - cy; return [cx + dx * Math.cos(a) - dy * Math.sin(a), cy + dx * Math.sin(a) + dy * Math.cos(a)]; };
function drawRain() {      // slanting drops at three distances, splashes on the street, everything a shade darker and bluer
  const e = raining(); if (!e) return; const q = e.d.phase2.alt, k = Math.min(1, e.rain.t / .5) * clamp((q.time - e.rain.t) / .6, 0, 1), T = G.clock; ctx.save(); ctx.fillStyle = `rgba(8,26,44,${.36 * k})`; ctx.fillRect(-30, -30, W + 60, H + 60);
  for (let i = 0; i < 270; i++) { const far = i % 3, sp = [1150, 900, 700][far], L = [22, 16, 11][far], w = [3, 3, 2][far], r = Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1, r2 = Math.abs(Math.sin(i * 78.233) * 12543.123) % 1, y = (r * 800 + T * sp) % (H + 80) - 50, x = ((r2 * (W + 260) - y * .22 - cam.x * [1, .9, .8][far]) % (W + 60) + W + 60) % (W + 60) - 30; ctx.fillStyle = `rgba(${['214,238,250', '160,200,224', '110,156,190'][far]},${[.75, .55, .4][far] * k})`; for (let s = 0; s < 3; s++) ctx.fillRect(Math.round(x - s * L * .075), Math.round(y + s * L / 3), w, Math.ceil(L / 3) + 1); }
  for (let i = 0; i < 34; i++) { const c = (T * 2.6 + i * .371) % 1, n = Math.floor(T * 2.6 + i * .371), a = Math.abs(Math.sin(n * 91.7 + i * 37.3) * 15731.7) % 1, b = Math.abs(Math.sin(n * 17.1 + i * 71.9) * 9341.1) % 1, x = Math.round(a * W), z = Math.round(ZMIN - 8 + b * (H - ZMIN)); ctx.fillStyle = `rgba(200,230,244,${.8 * (1 - c) * k})`; const d = Math.round(3 + c * 8); ctx.fillRect(x - d, z - Math.round(6 * Math.sin(c * 3.1)), 3, 3); ctx.fillRect(x + d, z - Math.round(6 * Math.sin(c * 3.1)), 3, 3); ctx.fillRect(x - 2, z, 5, 2); }
  ctx.restore();
}
function drawDark() { const k = darkness(); if (k <= 0) return; ctx.fillStyle = `rgba(3,0,8,${k})`; ctx.fillRect(-40, -40, W + 80, H + 80); for (const e of enemies) if (e.boss && !e.dead) { ctx.save(); ctx.globalAlpha = 1; enemyDraw(e); ctx.restore(); } }      // everything disappears but him: he is drawn once more on top of the dark
function drawFall(e) {      // coming down from the sky in a shaft of red light
  const t = clamp(1 - e.spawnT / e.fall, 0, 1); if (e.spawnT > e.fall) return; const x = e.x - cam.x, y = 500 * (1 - t) * (1 - t * .4), n = e.d.sprite; for (const [w, c, al] of [[50, '190,30,40', .18], [30, '255,70,60', .24], [12, '255,214,200', .5]]) { ctx.fillStyle = `rgba(${c},${al})`; ctx.fillRect(Math.round(x - w / 2), 0, w, Math.round(e.z)); ctx.beginPath(); ctx.ellipse(x, e.z, w * .9, w * .28, 0, 0, 7); ctx.fill(); }
  glow(x, e.z - y - 50, 50, '255,50,40', .2); drawSpr(n, 'descend', frameAt(n, 'descend', G.clock + e.seedA), x, e.z - y - 4, e.face < 0);
}
function drawHazard(h) {
  if (h.kind === 'ray') { drawRay(h); return; } if (h.kind === 'gust') { drawGust(h); return; }
  const x = Math.round(h.x - cam.x), z = Math.round(h.z); if (h.kind === 'sword') { drawSwordHaz(h, x, z); return; }
  if (h.kind === 'smite') {      // threads of see-through lightning feel their way down the line it is going to take, more and brighter until it hits
    if (h.t >= h.warn) return; const p = h.t / h.warn, w = Math.round(6 + 16 * p), R1 = v => Math.abs(Math.sin(v * 12.9898) * 43758.5453) % 1, sd = Math.floor(G.clock * 16) + h.warn * 90; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, z / 2, 16 + 34 * p, z * .62, '255,50,36', .10 + .22 * p); ctx.fillStyle = `rgba(255,60,44,${.05 + .10 * p})`; ctx.fillRect(x - w / 2, 0, w, z);
    for (let k = 0; k < 1 + p * 3; k++) { const pts = []; for (let y = -6, q = 0; y < z; y += 26, q++) pts.push([x + (R1(sd * 7 + k * 31 + q * 3.7) - .5) * (14 + 30 * p), y]); pts.push([x, z]); for (const [lw, c] of [[7, `rgba(255,44,30,${.10 + .10 * p})`], [3, `rgba(255,92,66,${.20 + .26 * p})`], [1, `rgba(255,236,226,${.35 + .5 * p})`]]) { ctx.strokeStyle = c; ctx.lineWidth = lw; ctx.beginPath(); pts.forEach((q, i) => i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1])); ctx.stroke(); } }
    ctx.restore(); return;
  }
  if (h.kind === 'fire') {
    if (h.t < h.warn) return; const u = (h.t - h.warn) / (h.dur - h.warn), fr = fxAt('pillar', u), k = Math.min(1, u * 6) * Math.min(1, (1 - u) * 3); ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, z, 150, 40, '255,96,24', .5 * k); lightPool(x, z - 90, 80, 150, '255,96,24', .24 * k); ctx.restore(); drawSpr('pillar', 'fx', fr, x, z, false); ctx.save(); ctx.globalCompositeOperation = 'lighter'; drawSpr('pillar', 'fx', fr, x, z, false, { alpha: .2 }); ctx.restore(); return;
  }
}
// the Pharaoh's sunbeam: first a thin shaft that shows where it will be, then the light itself, half of it behind whoever stands in it and half in front
function drawBeam(h, front) {
  const x = h.x - cam.x, p = h.t / h.warn; if (h.t < h.warn) { if (!front) sunDraw(x, h.z, 12 + 34 * p, .3 + .35 * p, G.clock); return; }
  const u = (h.t - h.warn) / (h.dur - h.warn), k = u < .1 ? u / .1 : u > .55 ? 1 - (u - .55) / .45 : 1; sunDraw(x, h.z, h.r * 3 * (.55 + .45 * k) + Math.sin(G.clock * 44) * 5 * k, (front ? .45 : .85) * k, G.clock);
}
function drawAura(e, spr, an, fi, x, y, o) {   // phase 2: a glowing rim right around the boss, light behind it and embers rising off it
  const col = e.d.phase2.aura, pu = .5 + .5 * Math.sin(G.clock * 6), h = e.h, cy = spr === 'bat_boss' ? y : y - h * .5; glow(x, cy, h * (e.big ? .46 : .72 + .05 * pu), col, (e.big ? .16 : .34) + .1 * pu);
  if (!e.air && !e.hov) pxRing(x, e.z, e.w * .95 + 5 * pu, (e.w * .95 + 5 * pu) * .3, 4, col, .85);
  for (const [dx, dy] of [[-4, 0], [4, 0], [0, -4], [0, 4], [-3, -3], [3, -3], [3, 3], [-3, 3]]) drawSpr(spr, an, fi, x + dx, y + dy, e.face < 0, Object.assign({}, o, { flash: false, tint: `rgba(${col},1)`, alpha: .55 + .25 * pu }));
  for (let k = 0; k < 9; k++) { const t = (G.clock * (.7 + k % 3 * .2) + k * .37) % 1, a = k * 2.4; ctx.fillStyle = `rgba(${col},${.9 * (1 - t)})`; const s = k % 2 ? 4 : 6; ctx.fillRect(Math.round(x + Math.cos(a) * e.w * .75), Math.round(cy + h * .5 - t * h * 1.25), s, s); }
}
function drawClimb(e) {   // a zombie pulling itself out of the soil: the sprite rises from below the floor line, behind a mound of earth
  const p = clamp(1 - e.spawnT / e.climb, 0, 1), x = e.x - cam.x, up = p < .25 ? p / .25 * .22 : p < .5 ? .22 + (p - .25) / .25 * .23 : .45 + (p - .5) / .5 * .55, fi = Math.min(5, Math.floor(p * 6)), wob = Math.round(Math.sin(G.clock * 26) * 1.5 * (1 - p));
  const mound = (dy, r, c) => { ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(x, e.z + dy, r, r * .3, 0, 0, 7); ctx.fill(); }, m = Math.min(1, p * 6) * (p > .85 ? 1 - (p - .85) / .15 : 1);
  mound(0, 32 * m, '#1c130d'); ctx.save(); ctx.beginPath(); ctx.rect(x - 120, e.z - 260, 240, 262); ctx.clip(); drawSpr(e.d.sprite, 'climb', fi, x + wob, e.z + (1 - up) * e.h * 1.28, e.face < 0); ctx.restore();
  mound(6, 34 * m, '#2a1b11'); mound(5, 28 * m, '#4a3220'); ctx.fillStyle = '#6b4a2e'; for (let k = 0; k < 7; k++) ctx.fillRect(Math.round(x - 26 * m + k * 8 * m), Math.round(e.z + 2 + (k * 7) % 5), 5, 4);
}
const slowF = e => (P && !P.fake && players.some(q => q.chillT > 0) ? B.players.jones.spells.blizzard.speedFactor : 1) * (e && e.quick > G.clock ? B.enemies.lantern.light.speed : 1) * (e && e.slowT > 0 ? PN().shroud.slow : 1) * (e && e.wgtT > 0 ? e.wgtK : 1) * (e ? Math.min(e.iceT > 0 ? PN().icy.slow : 1, e.frzT > 0 ? e.frzK : 1) : 1) * (e && e.pois ? 1 - e.pois.q.slow : 1) * toxK(e);   // Jones' Blizzard halves enemy movement
// Bats and imps: circle at their own height (out of reach from the ground), screech, swoop down through the player and climb away again
function updFlyer(e, dt) {
  const d = e.d, F = G0.flyers, sp = d.speed * slowF(e); e.ft += dt; e.moving = true;
  if (e.kx) { e.x += e.kx * dt; e.kx *= Math.pow(.004, dt); if (Math.abs(e.kx) < 8) e.kx = 0; }
  if (!e.inView && e.x > cam.x + 30 && e.x < cam.x + W - 30) e.inView = true;
  if (e.leaveT != null) { e.leaveT -= dt; if (e.leaveT < 0 && e.fs === 'hover') { e.y += 260 * dt; e.x += e.face * sp * .6 * dt; if (e.y > 620) { e.dead = true; e.deadT = 9; } return; } }
  if (e.stun > 0) { e.stun -= dt; return; }
  if (d.arrow) { updArcher(e, dt, sp); return; } if (d.slap && e.fs !== 'hover') { updSlap(e, dt, sp); return; }
  if (e.fs === 'hover') {
    e.face = P.x > e.x ? 1 : -1;
    const tx = !e.inView ? clamp(e.x, cam.x + 90, cam.x + W - 90) : clamp(P.x + Math.sin(e.at * .9 + e.seed) * e.orb, cam.x + 50, cam.x + W - 50), tz = clamp(P.z + Math.cos(e.at * .7 + e.seed * 2) * 46, ZMIN, ZMAX), mx = tx - e.x, mz = tz - e.z, l = Math.hypot(mx, mz) || 1, k = Math.min(1, l / 40);
    e.x += mx / l * sp * .6 * k * dt; e.z = clamp(e.z + mz / l * sp * .5 * k * dt, ZMIN, ZMAX);
    e.y += (e.hy + Math.sin(e.at * e.bobS + e.seed) * 6 - e.y) * Math.min(1, 3.4 * dt);
    if (e.ft > e.nextDive && e.inView && P.state !== 'down' && d.slap && Math.abs(P.x - e.x) < 360) { e.fs = 'close'; e.ft = 0; e.sd = sgn(e.x - P.x); }
    else if (!d.slap && e.ft > e.nextDive && e.inView && P.state !== 'down' && Math.abs(P.x - e.x) < 330 && !(e.swarm && enemies.filter(m => m.swarm && !m.dead && m.fs !== 'hover').length >= B.enemies.vampireBoss.phase2.divers)) { e.fs = 'wind'; e.ft = 0; AU.sfx(e.type === 'crow' ? 'caw' : 'bat', e.type === 'crow' ? 1.38 : 1); }
  } else if (e.fs === 'wind') {   // the tell: it hangs still, wings up
    e.face = P.x > e.x ? 1 : -1; e.y += (e.hy + 10 - e.y) * Math.min(1, 6 * dt);
    if (e.ft >= F.windup * DF().windup) {
      const dir = sgn(P.x - e.x) || e.face, far = Math.abs(P.x - e.x); e.fs = 'dive'; e.ft = 0; e.x0 = e.x; e.z0 = e.z; e.y0 = e.y; e.tz = P.z; e.x1 = clamp(P.x + dir * F.overshoot, cam.x + 30, cam.x + W - 30); e.dT = F.diveTime + (far + F.overshoot) / 900;
      e.pb = clamp(Math.abs(P.x - e.x0) / (Math.abs(e.x1 - e.x0) || 1), .35, .72); e.face = dir; e.dHit = false; e.hy = rr(F.height); AU.sfx(...({ ghost: ['ghost'], crow: ['swoop', .9], imp: ['swoop', 1.2], batMinion: ['bat'], bat: ['bat'] }[e.type] || ['swoop']));
    }
  } else {
    const p = Math.min(1, e.ft / e.dT), ease = q => q * q * (3 - 2 * q); e.x = e.x0 + (e.x1 - e.x0) * p; e.z = clamp(e.z0 + (e.tz - e.z0) * Math.min(1, p / e.pb), ZMIN, ZMAX);
    e.y = p < e.pb ? e.y0 + (F.diveTo - e.y0) * ease(p / e.pb) : F.diveTo + (e.hy - F.diveTo) * ease((p - e.pb) / (1 - e.pb)); e.dP = p;
    if (!e.dHit && strike(e, () => { if (!hitsPlayer(e.x - e.w * .42, e.x + e.w * .42, e.y, e.y + e.h * .85, e.z, 17)) return false; if (!e.dHit) { e.dHit = true; AU.sfx(...({ ghost: ['ghost', 1.5, .7], crow: ['talon'], imp: ['claw', 1.25] }[e.type] || ['bite', 1.4])); } hurtPlayer(e.dmg, e.x - e.face * 10, e); return true; })) e.dHit = true;
    if (p >= 1) { e.fs = 'hover'; e.ft = 0; e.nextDive = rr(F.nextDive); }
  }
  if (e.inView) e.x = clamp(e.x, cam.x + 24, cam.x + W - 24);
}
// the angel archers never come down: they keep their distance in the air, draw, and shoot at wherever somebody stands in that moment. Only an attack in the air (or a shot fired in the air) reaches them
function updArcher(e, dt, sp) {
  const q = e.d.arrow, dx = P.x - e.x, bob = Math.sin(e.at * 2.6 + e.seed) * 5; if (Math.abs(dx) > 6 && e.fs !== 'loose') e.face = dx > 0 ? 1 : -1;
  if (e.fs === 'hover') {
    const sd = -sgn(dx) || 1, k = q.keep + 34 * Math.sin(e.seed * 5); let tx = clamp(P.x + sd * k, cam.x + 46, cam.x + W - 46); if (Math.abs(tx - P.x) < 150) tx = clamp(P.x - sd * k, cam.x + 46, cam.x + W - 46); if (!e.inView) tx = clamp(e.x, cam.x + 90, cam.x + W - 90);
    const tz = clamp(P.z + Math.cos(e.at * .6 + e.seed * 2) * 34, ZMIN, ZMAX), mx = tx - e.x, mz = tz - e.z, l = Math.hypot(mx, mz) || 1, v = sp * Math.min(1, l / 50); e.x += mx / l * v * dt; e.z = clamp(e.z + mz / l * v * .7 * dt, ZMIN, ZMAX); e.fast = l > 40; e.y += (e.hy + bob - e.y) * Math.min(1, 3.4 * dt);
    if (e.ft > e.nextDive && e.inView && P.state !== 'down' && Math.abs(dx) < q.range && Math.abs(dx) > 60) { e.fs = 'wind'; e.ft = 0; noiseOf(e, .3, .6); }
  } else if (e.fs === 'wind') { e.y += (e.hy - e.y) * Math.min(1, 6 * dt); if (q.dust && e.ft < q.windup * .6) e.z = clamp(e.z + clamp(P.z - e.z, -80 * dt, 80 * dt), ZMIN, ZMAX); if (e.ft >= q.windup * DF().windup) { const x = e.x + e.face * 40, y = e.y + 52, T = Math.hypot(P.x - x, P.z - e.z) / q.speed || .1; e.fs = 'loose'; e.ft = 0; if (!q.ink && !q.dust) AU.sfx('bow'); if (q.dust) { AU.sfx('wingbeat'); const X = e.x + e.face * 34, Y = e.y + 40, H = P.y + P.h * .5 - Y, D = Math.hypot(P.x - X, P.z - e.z, H) || 1; eshots.push({ kind: 'dust', x: X, z: e.z, y: Y, vx: (P.x - X) / D * q.speed, vz: (P.z - e.z) / D * q.speed, vy: H / D * q.speed, g: 0, dmg: q.dmg * S().dmgMult, numb: q.numb, owner: e, hit: new Set(), life: q.life, t: 0 }); return; } if (q.ink) AU.sfx('spit', 1.2, .8); eshots.push({ kind: q.ink ? 'ink' : 'angelarrow', x, z: e.z, y: q.ink ? e.y + 40 : y, vx: (P.x - x) / T, vz: (P.z - e.z) / T, vy: (P.y + 36 + (P.up_ || 0) - (q.ink ? e.y + 40 : y)) / T, g: 0, dmg: q.dmg * S().dmgMult, owner: e, life: T + 1, t: 0 }); } }
  else if (e.ft >= .42) { e.fs = 'hover'; e.ft = 0; e.nextDive = rr(q.every); }
  if (e.inView) e.x = clamp(e.x, cam.x + 24, cam.x + W - 24);
}
// the harbour's flying horrors do not dive: they come close, hang still, and slap downwards with everything they have
function updSlap(e, dt, sp) {
  const q = e.d.slap, F = G0.flyers, away = () => { e.fs = 'hover'; e.ft = 0; e.nextDive = rr(F.nextDive); e.hy = rr(F.height); }, side = e.sd || 1; if (P.state === 'down' && e.fs !== 'slap') return away();
  if (e.fs === 'close') {
    e.face = P.x > e.x ? 1 : -1; const tx = clamp(P.x + side * q.near, cam.x + 30, cam.x + W - 30), dx = tx - e.x, dz = P.z - e.z, v = sp * dt; e.x += clamp(dx, -v, v); e.z = clamp(e.z + clamp(dz, -v * .7, v * .7), ZMIN, ZMAX); e.y += (q.low + 18 - e.y) * Math.min(1, 4 * dt); if (Math.abs(dx) < 16 && Math.abs(dz) < 12) { e.fs = 'wind'; e.ft = 0; AU.sfx('shriek'); } else if (e.ft > 2.6) away();
  } else if (e.fs === 'wind') { e.face = P.x > e.x ? 1 : -1; e.y += (q.low + 22 - e.y) * Math.min(1, 6 * dt); e.z = clamp(e.z + clamp(P.z - e.z, -30 * dt, 30 * dt), ZMIN, ZMAX); if (e.ft >= q.windup * DF().windup) { e.fs = 'slap'; e.ft = 0; e.dHit = false; AU.sfx('lash', 1.2); } }
  else {
    e.y += (q.low - e.y) * Math.min(1, 14 * dt); const u = e.ft / q.time, x0 = e.x - e.face * 12, x1 = e.x + e.face * q.reach; if (u > .16 && u < .62 && !e.dHit && strike(e, () => { if (!hitsPlayer(Math.min(x0, x1), Math.max(x0, x1), e.y - q.down, e.y + e.h * .7, e.z, q.depth)) return false; hurtPlayer(e.dmg, e.x, e); return true; })) e.dHit = true; if (u >= 1) away();
  }
  if (e.inView) e.x = clamp(e.x, cam.x + 24, cam.x + W - 24);
}
function updEnemy(e, dt) {
  movementSound(e, false);
  e.at += dt; e.flash -= dt; e.contactCd -= dt; if (e.lit > 0) e.lit -= dt; if (e.inView && !e.booked) bookMet(e);
  if (e.dead && e.bst) { e.deadT += dt; corpseBurst(e, dt); return; }
  if (e.dead) {      // knocked off its feet: slides backwards, lands on its back, bounces once and lies still (frames in enemyFrame)
    const q = e.type === 'dragonBoss' ? 2.8 : e.d.smash ? 1.9 : e.boss ? 1.5 : 1; e.deadT += dt; e.dc = (e.dc || 0) + dt / q; e.x += (e.kx || 0) * dt; if (e.boss && !e.limb) e.x = clamp(e.x, cam.x + 80, cam.x + W - 80); if (e.vy || e.y > 0) { e.vy = (e.vy || 0) - 900 * dt; e.y += e.vy * dt; if (e.y <= 0) { if (e.slam) landed(e); e.y = 0; e.vy = 0; } else e.dc = Math.min(e.dc, .27); }
    if (!e.down && e.dc >= .28 && e.y <= 0) { e.down = true; const s = e.sf || 1; const fw = e.type === 'dragonBoss' ? -1.6 : 1; for (let k = 0; k < (e.boss ? 5 : 1); k++) addFx('dust', e.x - e.face * 34 * s * fw + (e.boss ? rnd(-60, 60) : 0), e.z + 3, 0, { dur: .5, scale: (e.isBat ? .4 : .62) * s, face: k % 2 ? 1 : -1 }); if (e.boss) { cam.shake = Math.max(cam.shake, 14); AU.sfx('slam'); addFx('ring', e.x - e.face * 40 * fw, e.z, 2, { dur: .4, col: '200,180,150', r: 130 }); } }
    e.kx = (e.kx || 0) * Math.pow(e.down ? .0006 : .25, dt); return;
  }
  if (e.spawnT > 0) { e.spawnT -= dt; if (e.fall && e.spawnT <= 0) { AU.sfx('holyhit', .55, .7); cam.shake = Math.max(cam.shake, 4); addFx('ring', e.x, e.z, 4, { dur: .45, col: '255,70,60', r: 74 }); for (let k = 0; k < 6; k++) addFx('cinder', e.x + rnd(-14, 14), e.z + 1, rnd(4, 40), { dur: rnd(.3, .6), vx: rnd(-90, 90), vy: rnd(40, 150) }); } return; }
  if (e.held) { if (players.some(q => q.act && (q.act.prey === e || q.act.preys && q.act.preys.includes(e)))) return; letGo(e); } if (e.d.climb && e.y > 0 && e.stun > 0 && !e.sink && !e.lau && !(e.fell > 0)) crawlFall(e); if (e.sink) { if (e.sinkV) { e.sinkV += 1300 * dt; e.stun = Math.max(e.stun || 0, .12); } e.y = Math.max(0, e.y - (e.sinkV || 320) * dt); if (e.y <= 0) { e.sink = false; if (e.sinkV) { e.sinkV = 0; AU.sfx('crawlLand', 1.1, .7); addFx('dust', e.x, e.z + 2, 0, { dur: .35, scale: .5, face: e.face }); } } }      // in Jracula's grip: updDrain moves it
  if (e.frogT > 0) { updFrogE(e, dt); return; } if ((e.lau || e.fell > 0) && updLaunched(e, dt)) return; if (e.dazeT > 0) e.dazeT -= dt; if (e.wgtT > 0) e.wgtT -= dt; if (e.shockT > 0 && (e.shockT -= dt) <= 0 && e.shBy) stormEnd(e); if (e.bound) { e.stun = Math.max(e.stun || 0, .3); if (!e.held) e.x = clamp(e.x, cam.x + 24, cam.x + W - 24); if (e.y > 0 && !e.lau) e.y = Math.max(0, e.y - 300 * dt); }
  if (e.limb) { updArm(e, dt); return; } if (e.type === 'dragonBoss') drakeFx(e, dt);
  if (e.d.emp) updCube(e, dt); if (e.boss && updPhase2(e, dt)) return;
  if (e.flyer) return updFlyer(e, dt); if (e.d.loose) return updHand(e, dt);
  if (e.d.dummy) { updDummy(e, dt); return; }
  const d = e.d; if (d.rooted) e.kx = 0; if (e.kx) { e.x += e.kx * dt; e.kx *= Math.pow(0.002, dt); if (Math.abs(e.kx) < 8) e.kx = 0; }
  for (const ab of e.ab) ab.cd -= dt; e.swCd -= dt;
  if (e.stun > 0) { e.stun -= dt; e.moving = false; return; }
  if (d.mind && !e.risen && updMind(e, dt)) return;
  const dx = P.x - e.x;
  switch (e.state) {
    case 'p2cast': case 'p2leap': case 'p2bat': case 'p2laser': updP2State(e, dt); return;
    case 'mon': { const m = e.mo; m.t += dt; MONS[m.k].upd(e, m, m.a, dt); if (e.inView) e.x = clamp(e.x, cam.x + 24, cam.x + W - 24); return; }
    case 'move': {
      if (MONK[e.type] && monThink(e)) return; if (d.brain) { (d.brain === 'witch' ? witchMove : gargoyleMove)(e, dt); break; }
      if (d.hop && !d.swing) { updHop(e, dt); break; }
      if (d.veil) { const ad = Math.abs(dx); if (!e.rage && ad < d.veil.near && Math.abs(P.z - e.z) < 80 && e.inView && P.state !== 'down') { e.state = 'unveil'; e.ut = 0; e.moving = false; e.face = dx > 0 ? 1 : -1; AU.sfx('shriek', .8); for (let k = 0; k < 6; k++) addFx('smokebit', e.x + rnd(-16, 16), e.z + 2, rnd(50, 96), { dur: rnd(.4, .7), vx: rnd(-60, 60), vy: rnd(20, 90), s: rnd(4, 8) }); break; } if (e.rage && ad > d.veil.far) e.rage = false; }
      if (d.mad && !e.rage && e.inView && P.state !== 'down' && Math.abs(dx) < d.mad.near) { e.state = 'unveil'; e.ut = 0; e.moving = false; e.face = dx > 0 ? 1 : -1; AU.sfx('clownmad', rnd(.92, 1.1)); addFx('ring', e.x, e.z, 50, { dur: .4, col: '255,50,40', r: 90 }); break; }
      if (d.box) { updJack(e, dt); break; }
      if (d.smash) e.hb = SP[d.sprite].hit.swing2;      // his long arm decides how close he has to come
      for (const ab of e.ab) if (ab.cd <= 0 && !MONS[ab.a.type] && canUse(e, ab.a)) { ab.cd = rr(ab.a.interval) * (e.p2 && d.phase2.haste || 1); e.cur = ab; e.state = 'wind'; e.wt = 0; e.windup = ab.a.windup * DF().windup; e.moving = false; if (ab.a.type === 'smite' || ab.a.type === 'hurl') godWind(e, ab.a); if (ab.a.type === 'scythe') { e.windup = ab.a.windup * Math.max(1, DF().windup); aimScythe(e); AU.sfx('reaperCall'); } if (ab.a.type === 'reach') { e.windup = ab.a.windup * Math.max(1, DF().windup); AU.sfx('creak', 1.2); } if (ab.a.type === 'charge') { e.windup = ab.a.windup * Math.max(1, DF().windup); AU.sfx('growl', .8); } return; }
      if (Math.abs(dx) > 6) e.face = dx > 0 ? 1 : -1;
      if (d.swing && !(e.p2 && d.phase2.claws) && (!d.veil && !d.mad || e.rage) && e.swCd <= 0 && P.state !== 'down' && Math.abs(dx) < e.hb[1] * .82 + P.w * .3 && Math.abs(P.z - e.z) < 20) { e.state = 'swing'; noiseOf(e, e.boss ? .6 : .3, .7); if (d.smash) { const ad = Math.abs(dx); e.arm = ad < 92 ? 'swing' : ad > 132 ? 'swing2' : e.arm === 'swing' ? 'swing2' : 'swing'; e.hb = SP[d.sprite].hit[e.arm]; } e.swT = 0; e.swDone = false; e.swSfx = false; e.moving = false; break; }
      if (d.hop) { updHop(e, dt); break; }      // (the toad: first its tongue and its teeth, and if neither reaches anybody it hops)
      let tx = P.x + e.offx; const tz = P.z; if (d.swing) { const stop = e.hb[1] * (d.hold || .55); tx = Math.abs(dx) > stop ? P.x - sgn(dx) * (stop - 4) + e.offx * .4 : e.x; } else if (d.stop) tx = Math.abs(dx) > d.stop ? P.x - sgn(dx) * (d.stop - 4) + e.offx : e.x;   // swingers stop at arm's length instead of walking into the player
      if (!e.inView) { e.offT = (e.offT || 0) + dt; tx = clamp(e.x, cam.x + 70, cam.x + W - 70); if (e.offT > 5) e.x = clamp(e.x, cam.x + 40, cam.x + W - 40); }   // walk into view first, never retreat off-screen
      else if (d.ai === 'ranged') {
        const ad = Math.abs(dx), fleeX = e.x - sgn(dx) * 220;
        if (d.brave) { if (ad > 150) tx = ad > d.keepDist ? P.x : e.x; } else if (ad < d.keepDist - 50) tx = (fleeX > cam.x + 60 && fleeX < cam.x + W - 60) ? fleeX : e.x + sgn(dx) * 40;   // cornered at the edge: stand and fight instead of fleeing
        else if (ad < d.keepDist + 50) tx = e.x;
      }
      e.zT += dt; const mx = tx - e.x, mz = e.zT < e.zDelay ? 0 : tz - e.z; e.moving = false;
      if (Math.abs(mx) > 5 || Math.abs(mz) > 5) {
        const spd = d.speed * (e.p2 && d.phase2.walk || 1) * (e.rage ? (d.veil || d.mad).speed : 1) * slowF(e); e.x += sgn(mx) * Math.min(1, Math.abs(mx) / 12) * spd * dt; e.z = clamp(e.z + sgn(mz) * Math.min(1, Math.abs(mz) / 12) * spd * .7 * (e.zT < e.zDelay + 2 ? e.zSpd : 1) * dt, ZMIN, ZMAX); e.moving = true;
      }
      break;
    }
    case 'wind': e.wt += dt; if (e.aim) { if (e.wt < e.windup - e.cur.a.lock) (e.cur.a.type === 'scythe' ? aimScythe : aimHurl)(e); } else if (e.cur.a.type === 'reach' || e.cur.a.type === 'charge') { if (e.wt < e.windup - e.cur.a.lock) { if (Math.abs(dx) > 6) e.face = dx > 0 ? 1 : -1; e.z = clamp(e.z + clamp(P.z - e.z, -170 * dt, 170 * dt), ZMIN, ZMAX); } } else if (Math.abs(dx) > 6) e.face = dx > 0 ? 1 : -1; if (e.wt >= e.windup) fireAbility(e); break;
    case 'leap': {
      const a = e.cur.a; e.lt += dt; e.x += e.lvx * dt; e.z = clamp(e.z + e.lvz * dt, ZMIN, ZMAX); e.vy -= G0.gravity * dt; e.y += e.vy * dt;
      if (!e.leapHit && P.state !== 'down' && P.inv <= 0 && Math.abs(P.x - e.x) < (e.w + 30) / 2 && Math.abs(P.z - e.z) < 20 && P.y < e.y + e.h * .7 && e.y < P.y + P.h * .8) {
        e.leapHit = true; if (a.type !== 'suck') AU.sfx(...(e.type === 'hellhound' ? ['bite', .8] : e.d.hop ? ['squelch', .8] : ['clawBig', e.boss ? .75 : 1]));
        if (a.type === 'pounce') strike(e, () => { if (!(P.state !== 'down' && P.inv <= 0 && Math.abs(P.x - e.x) < (e.w + 30) / 2 && Math.abs(P.z - e.z) < 20 && P.y < e.y + e.h * .7)) return false; hurtPlayer(a.dmg * S().dmgMult, e.x, e); return true; });
        else if (guarding(e.x)) { guardHit(e.x, false, e); e.y = Math.max(e.y, 1); e.lvx = -e.lvx * .5; e.kx = -e.face * 160; e.state = 'recover'; e.rt = .9; e.y = 0; e.vy = 0; break; }
        else if (!P.latch) { e.state = 'latch'; P.latch = e; e.latchT = a.latchTime; e.tick = .25; e.hitsL = 0; e.y = 24; AU.sfx('suck'); break; }
      }
      if ((e.y <= 0 && e.lt > .1) || e.lt >= e.leapT + .2) { e.y = 0; e.vy = 0; e.state = 'recover'; e.rt = a.type === 'pounce' ? .55 : .7; if (e.d.hop) { e.rt = .34; AU.sfx('squelch', clamp(40 / e.h, .8, 1.7), .5); for (const s of [-1, 1]) addFx('rind', e.x + s * e.w * .4, e.z + 2, 4, { dur: .45, vx: s * rnd(50, 120), vy: rnd(60, 130), s: 2, col: '#5ccc4c' }); } }
      break;
    }
    case 'dash': {      // the scarecrow: a straight rush, then one huge cut that only reaches as far as the claw
      const q = e.ds, a = q.a; q.t += dt; e.moving = false;
      if (q.t < q.run) { e.x += e.face * a.speed * slowF(e) * dt; e.z = clamp(e.z + clamp(P.z - e.z, -130 * dt, 130 * dt), ZMIN, ZMAX); if (Math.random() < 13 * dt) addFx('puff', e.x - e.face * 24, e.z + rnd(-6, 8), 0, { dur: .3 }); }
      else if (q.t < q.run + .2) {
        if (!q.sfx) { q.sfx = true; AU.sfx('slashBig', .9); } e.x += e.face * a.speed * .25 * dt; const x0 = e.x - e.face * 8, x1 = e.x + e.face * a.reach;
        if (!q.hit && strike(e, () => { if (!hitsPlayer(Math.min(x0, x1), Math.max(x0, x1), 0, 92, e.z, 26)) return false; hurtPlayer(a.dmg * S().dmgMult, e.x, e); return true; })) q.hit = true;
      } else { e.ds = null; e.state = 'recover'; e.rt = .55; e.swCd = Math.max(e.swCd, 1); }
      break;
    }
    case 'latch': {
      const a = e.cur.a; e.x = P.x + P.face * 10; e.z = P.z + 1; e.y = 24; e.face = -P.face;
      if (P.state === 'down' || P.latch !== e || P.hp <= 0) { detach(e); break; }
      e.tick -= dt; if (e.tick <= 0) { e.tick = a.tick; hurtPlayer(a.tickDmg * S().dmgMult, e.x, e); e.hp = Math.min(e.maxHp, e.hp + a.heal); if (!e.risen) addText(e.x, e.z, e.h + 10, '+' + a.heal, '#6f6'); AU.sfx('suck'); }
      e.latchT -= dt; if (e.latchT <= 0 || e.hitsL >= a.breakHits) detach(e); break;
    }
    case 'swing': {
      const sw = e.sw; e.swT += dt; e.moving = false;
      // (he does not turn round any more once he has started: whoever gets behind him in time is safe)
      if (e.swT >= sw.windup && e.swT < sw.windup + .13) {   // the blow: only the area the arm (or blade) sweeps can hurt
        if (!e.swSfx) { e.swSfx = true; blow(e); if (d.smash) fistHit(e); if (d.thump) { const x = e.x + e.face * d.thump; AU.sfx('slam', .9); cam.shake = Math.max(cam.shake, 9); addFx('crackhit', x, e.z + 3, 0, { dur: 1.4 }); addFx('ring', x, e.z + 3, 2, { dur: .32, col: '214,210,196', r: 96 }); for (let k = 0; k < 6; k++) fx.push({ kind: 'debris', x: x + rnd(-26, 26), z: e.z + rnd(-3, 7), y: 0, vy: rnd(140, 320), t: 0, delay: rnd(0, .05), dur: .6, rot: rnd(0, 6), sc: rnd(.5, 1.1) }); } }
        const b = e.hb, f = e.face, a0 = e.x + f * b[0], a1 = e.x + f * b[1];
        if (!e.swDone && strike(e, () => { if (!hitsPlayer(Math.min(a0, a1), Math.max(a0, a1), b[2], Math.min(b[3], e.h), e.z, 24)) return false; hurtPlayer(sw.dmg * G0.enemySwingDamage * S().dmgMult, e.x, e); return true; })) e.swDone = true;
      }
      if (e.swT >= sw.windup + sw.recover) { e.state = 'move'; e.swCd = sw.cooldown; }
      break;
    }
    case 'slam': {
      const s = e.sl, a = s.a; s.t += dt; const up = a.riseTime, air = a.airTime, fall = a.fallTime;
      if (s.t < up) { const q = s.t / up; e.y = 640 * q * q; e.face = sgn(P.x - e.x); }
      else if (s.t < up + air) {
        e.air = true; e.y = 700; const at = s.t - up;
        if (at < a.lockAt * air) { s.tx = clamp(s.tx + clamp(P.x - s.tx, -150 * dt, 150 * dt), cam.x + 60, cam.x + W - 60); s.tz = clamp(s.tz + clamp(P.z - s.tz, -100 * dt, 100 * dt), ZMIN, ZMAX); } else s.locked = true;
        e.x = s.tx; e.z = s.tz;
      } else if (s.t < up + air + fall) { const q = (s.t - up - air) / fall; e.y = 700 * (1 - q * q); e.x = s.tx; e.z = s.tz; e.air = true; }
      else {
        e.y = 0; e.air = false; e.x = s.tx; e.z = s.tz; AU.sfx('slam'); breakGround(e.x, e.z, 1); for (let k = 0; k < 2; k++) addFx('ring', e.x, e.z, 6, { dur: .5 + k * .2, col: '255,120,40', r: a.radius * (1.4 + k * .9), delay: k * .06 });
        strike(e, () => { if (P.state !== 'down' && P.y < 30 && Math.abs(P.x - e.x) < a.radius + 8 && Math.abs(P.z - e.z) < a.radius * .42) { hurtPlayer(a.dmg * S().dmgMult, e.x, e); if (P.hp > 0 && P.state !== 'down') knockDown(e.x); } });
        e.state = 'recover'; e.rt = 1.1; e.sl = null;
      }
      break;
    }
    case 'reach': updReach(e, dt); break;
    case 'charge': updCharge(e, dt); break;
    case 'unveil': e.ut += dt; e.moving = false; if (e.ut >= (d.veil || d.mad).time) { e.state = 'move'; e.rage = true; e.swCd = Math.min(e.swCd, .1); } break;
    case 'away': { e.awT += dt; e.moving = false; const s = hisScythe(e); if (!s) e.state = 'move'; break; }      // the Reaper without his scythe
    case 'reload': e.rt -= dt; e.moving = false; if (e.rt <= .45 && !e.clk) { e.clk = true; AU.sfx('flintlock', 1, .6); } if (e.rt <= 0) { e.state = 'move'; e.clk = false; } break;
    case 'recover': e.rt -= dt; e.moving = false; if (e.rt <= 0) { e.state = 'move'; if (e.gun) { e.state = 'reload'; e.rt = e.gun; e.gun = 0; } } break;
  }
  if (!e.inView && e.x > cam.x + 30 && e.x < cam.x + W - 30) e.inView = true;
  if (e.inView && e.state !== 'latch' && e.state !== 'leap' && e.state !== 'slam') e.x = clamp(e.x, cam.x + 24, cam.x + W - 24);
}
// ---- slimes get about in big jumps, and land on whoever they can reach
function updHop(e, dt) {
  const q = e.d.hop; e.moving = false; if (e.hopT == null) e.hopT = rnd(.1, q.every[1]); e.hopT -= dt * slowF(e); const dx = P.x - e.x; if (Math.abs(dx) > 6) e.face = dx > 0 ? 1 : -1; if (e.hopT > 0 || P.state === 'down' && e.inView) return;
  const out = !e.inView, T = q.time, tx = out ? clamp(e.x, cam.x + 90, cam.x + W - 90) - e.x : dx + rnd(-16, 16), tz = P.z - e.z + rnd(-10, 10), L = Math.min(1, q.range / (Math.hypot(tx, tz * 1.4) || 1), q.stop && !out ? Math.max(.12, 1 - q.stop / (Math.hypot(tx, tz) || 1)) : 1); e.hopT = rr(q.every);
  e.state = 'leap'; e.cur = { a: { type: 'pounce', dmg: q.dmg } }; e.lt = 0; e.leapT = T; e.lvx = tx * L / T; e.lvz = tz * L / T; e.vy = .5 * G0.gravity * T; e.leapHit = !q.dmg; e.face = tx >= 0 ? 1 : -1; AU.sfx('squelch', clamp(46 / e.h, .9, 1.9), .6);
}
function splitSlime(e) {      // it falls apart into two smaller ones, which jump clear of each other
  e.deadT = 9; AU.sfx('squelch', .7); for (let k = 0; k < 16; k++) addFx('rind', e.x + rnd(-e.w * .4, e.w * .4), e.z + rnd(-3, 5), e.y + rnd(4, e.h), { dur: rnd(.4, .8), vx: rnd(-170, 170), vy: rnd(60, 260), s: rnd(2, 4), col: k % 3 ? '#5ccc4c' : '#96ec6a' });
  for (const s of [-1, 1]) { const m = spawnEnemy(e.d.split, clamp(e.x + s * 10, cam.x + 26, cam.x + W - 26), clamp(e.z + s * 5, ZMIN, ZMAX), { summoned: true }), T = .5; Object.assign(m, { inView: e.inView, y: e.y + 4, spawnT: .04, state: 'leap', cur: { a: { type: 'pounce', dmg: 0 } }, lt: 0, leapT: T, lvx: s * 150, lvz: s * 26, vy: .5 * G0.gravity * T, leapHit: true, hopT: rnd(.5, 1.1), face: -s }); }
}
// ---- the patchwork giant: head down and straight ahead until something stops him
function updCharge(e, dt) {
  const q = e.cg, a = e.cur.a, f = e.face, x0 = e.x; q.t += dt; e.moving = false; e.x += f * a.speed * Math.min(1, .3 + q.t * 4) * dt; if ((q.hum -= dt) <= 0) { q.hum = .2; AU.sfx('giant', 1.5, .5); cam.shake = Math.max(cam.shake, 4); } if (Math.random() < dt * 30) addFx('dust', e.x - f * 30, e.z + rnd(-8, 10), 0, { dur: .5, scale: .7, face: -f });
  const lo = Math.min(x0, e.x) - (f < 0 ? 66 : 10), hi = Math.max(x0, e.x) + (f > 0 ? 66 : 10); eachUp(() => { if (q.hits.has(P) || !hitsPlayer(lo, hi, 0, 104, e.z, a.depth)) return; q.hits.add(P); hurtPlayer(a.dmg * S().dmgMult, e.x - f * 30, e); });
  const wall = f > 0 ? e.x > cam.x + W - 74 : e.x < cam.x + 74; if (wall || q.t > 2.2) { e.x = clamp(e.x, cam.x + 74, cam.x + W - 74); e.cg = null; e.state = 'recover'; e.rt = 1.05; e.swCd = Math.max(e.swCd, .6); AU.sfx('slam', 1.1); cam.shake = Math.max(cam.shake, 10); for (const s of [-1, 1]) addFx('dust', e.x + f * 40 + s * 16, e.z + 3, 0, { dur: .6, scale: .9, face: s }); }
}
// ---- his hand, on its own: scurries about very fast, jumps at people, and now and then takes somebody by the collar and drags him to its owner
function updHand(e, dt) {
  const q = e.d.loose, M = enemies.find(m => m.type === 'frankBoss' && !m.dead), go = s => { e.hs = s; e.ht = 0; }; if (e.kx) { e.x += e.kx * dt; e.kx *= Math.pow(.002, dt); if (Math.abs(e.kx) < 8) e.kx = 0; }
  if (e.hs === 'hold' && e.got && (e.stun > 0 || e.held)) { e.got.pull = null; e.got = null; go('land'); } if (e.stun > 0) { e.stun -= dt; e.y = Math.max(0, e.y - 300 * dt); if (e.hs !== 'run') go('run'); return; }
  e.ht += dt; e.gCd -= dt; const newWay = () => { e.wx = clamp(P.x + rnd(-250, 250), cam.x + 40, cam.x + W - 40); e.wz = rnd(ZMIN, ZMAX); };
  if (e.hs === 'thrown') { const h = e.th, u = Math.min(1, e.ht / h.T); e.x = h.x0 + (h.x1 - h.x0) * u; e.z = h.z0 + (h.z1 - h.z0) * u; e.y = h.y0 * (1 - u) + 4 * 46 * u * (1 - u); if (u >= 1) { e.y = 0; go('land'); AU.sfx('fist', .8); addFx('dust', e.x, e.z + 2, 0, { dur: .5, scale: .6, face: 1 }); } }
  else if (e.hs === 'land') { if (e.ht > .32) { e.runs = 1 + Math.floor(rnd(1, 3.99)); newWay(); go('run'); } }
  else if (e.hs === 'run') {
    const dx = e.wx - e.x, dz = e.wz - e.z, L = Math.hypot(dx, dz) || 1, v = e.d.speed * slowF(e) * dt; e.face = dx > 0 ? 1 : -1; if ((e.tick_ = (e.tick_ || 0) - dt) <= 0) { e.tick_ = .17; AU.sfx('skitter', 1, .6); }
    if (L <= v || e.ht > 1.6) { e.runs--; e.ht = 0; newWay(); if (e.runs <= 0 && Math.abs(P.x - e.x) < q.range && P.state !== 'down' && G.state !== 'dying') { e.grab = !!M && e.gCd <= 0 && Math.abs(M.x - P.x) > 170 && M.state !== 'wind' && M.state !== 'charge' && !P.pull && !P.latch; if (e.grab) AU.sfx('creak', 1.6, .7); go('crouch'); } } else { e.x += dx / L * v; e.z = clamp(e.z + dz / L * v, ZMIN, ZMAX); }
  } else if (e.hs === 'crouch') { e.face = P.x > e.x ? 1 : -1; if (e.ht >= (e.grab ? q.tell : q.windup) * DF().windup) { const D = Math.hypot(P.x - e.x, P.z - e.z) || 1, k = Math.min(1, 260 / D); e.th = { x0: e.x, z0: e.z, x1: clamp(e.x + (P.x - e.x) * k + e.face * 24, cam.x + 30, cam.x + W - 30), z1: clamp(e.z + (P.z - e.z) * k, ZMIN, ZMAX) }; e.hit = false; go('leap'); AU.sfx('swoop', 1.4, .8); } }
  else if (e.hs === 'leap') {
    const h = e.th, u = Math.min(1, e.ht / q.leap); e.x = h.x0 + (h.x1 - h.x0) * u; e.z = h.z0 + (h.z1 - h.z0) * u; e.y = 4 * 62 * u * (1 - u);
    if (u > .2 && !e.hit) eachUp(() => {
      if (e.hit || !hitsPlayer(e.x - 24, e.x + 24, e.y, e.y + 42, e.z, 19)) return; e.hit = true; const kept = guarding(e.x - e.face * 20); hurtPlayer((e.grab ? q.grabDmg : q.dmg) * S().dmgMult, e.x - e.face * 20, e);
      if (e.grab && M && !kept && P.hp > 0 && P.state !== 'down' && G.state !== 'dying') { P.kx = 0; P.pull = { e: M, t: 0, dur: q.hold, speed: q.pull, stop: 92, claw: true, keep: true }; e.got = P; e.gCd = rr(q.again); AU.sfx('grab'); go('hold'); }
    });
    if (e.hs === 'leap' && u >= 1) { e.y = 0; if (e.grab) e.gCd = Math.max(e.gCd, 2.5); go('land'); AU.sfx('fist', 1.3, .5); }
  } else if (e.hs === 'hold') { const o = e.got; if (!o || !o.pull || !M) { if (o && o.pull) o.pull = null; e.got = null; e.kx = -e.face * 320; go('land'); return; } e.x = o.x - o.face * 2; e.z = clamp(o.z + 1, ZMIN, ZMAX + 1); e.y = o.y + 2; e.face = sgn(M.x - o.x) || 1; }
  if (e.hs !== 'hold' && e.hs !== 'leap' && e.hs !== 'thrown' && e.y > 0) e.y = Math.max(0, e.y - 420 * dt); e.inView = true; e.x = clamp(e.x, cam.x + 20, cam.x + W - 20);
}
function handFrame(e) {
  const s = 'frankhand', A = (a, f) => [a, clamp(Math.floor(f), 0, SP[s].anims[a].frames - 1)]; if (e.hs === 'crouch') return A('jump', e.ht < .1 ? 0 : 1); if (e.hs === 'leap') { const u = e.ht / e.d.loose.leap; return A('jump', u < .2 ? 2 : u < .5 ? 3 : u < .82 ? 4 : 5); }
  if (e.hs === 'thrown') return A('jump', 3 + Math.floor(e.ht * 10) % 2); if (e.hs === 'land') return A('jump', e.ht < .16 ? 1 : 0); const a = e.hs === 'hold' ? 'hold' : e.hs === 'run' ? 'walk' : 'stand'; return [a, frameAt(s, a, e.at)];
}
function frankFrame(e) {      // rows of twelve: seven pictures of drawing back, the blow, four of coming to rest. `rip`: the hand is off at the eighth, held up for a moment, and gone at the twelfth
  const h = e.noHand ? '_h' : '', n = a => SP.frank.anims[a].frames, A = (a, f) => [a, clamp(Math.floor(f), 0, n(a) - 1)], c = e.pc;
  if (e.state === 'swing') { const w = e.sw, u = e.swT - w.windup; return A('swing' + h, u < 0 ? Math.min(6.5, e.swT / w.windup * 7) : 7 + u / Math.min(.11, w.recover / 5)); }
  if (e.state === 'wind') return A('brace' + h, e.wt / e.windup * 6.4); if (e.state === 'charge') return ['charge' + h, frameAt('frank', 'charge' + h, e.at)];
  if (e.state === 'p2cast') { const p = c.t / c.wind, u = c.t - c.wind; return A('rip', p < .56 ? p / .56 * 7 : u < 0 ? 7 + Math.min(3, (p - .56) / .11) : 11 + u / .1); }
  const a = (e.moving ? 'walk' : 'stand') + h; return [a, frameAt('frank', a, e.at)];
}
// a blow struck by his own hand (o.mel): the combo, attacks in the air, the dash attack, Juno's cut beside the kunai
function meleePerks(e, d) {
  if (hasPerk('vamp') && P.hp > 0) { const a = Math.min(P.maxHp - P.hp, d * PN().vamp.steal * healK()); if (a > 0) { P.hp += a; P.sipped = (P.sipped || 0) + a; motes.push({ x: e.x, z: e.z, y: e.y + e.h * .55, vx: rnd(-80, 80), vy: rnd(60, 170), t: 0, h: 0 }); } }
  if (hasPerk('icy')) { if (!(e.iceT > 0)) for (let k = 0; k < 7; k++) addFx('frostbit', e.x + rnd(-e.w * .5, e.w * .5), e.z + 1, e.y + rnd(4, e.h), { dur: rnd(.35, .7), vx: rnd(-60, 60), vy: rnd(-10, 90), s: rnd(0, 1) < .4 ? 4 : 3 }); e.iceT = PN().icy.time; e.iceBy = P; }
}
function critFx(e) {      // Deadly Precision: everything red, bigger and louder than an ordinary cut
  const y = e.y + e.h * .55, z = e.sf || 1; AU.sfx('crit'); hitStop('heavy'); cam.shake = Math.max(cam.shake, 5); addFx('crit', e.x, e.z + 2, y, { dur: .3, s: z, rot: rnd(-.5, .5) }); addFx('ring', e.x, e.z + 1, y, { dur: .3, col: '255,46,40', r: 74 }); addFx('ring', e.x, e.z + 1, y, { dur: .42, col: '255,46,40', r: 112, delay: .05 });
  for (let k = 0; k < 16; k++) addFx('gore', e.x + rnd(-6, 6), e.z + 2, y + rnd(-8, 8), { dur: rnd(.3, .6), vx: rnd(-230, 230), vy: rnd(-20, 260), s: rnd(0, 1) < .4 ? 4 : 3 });
}
// what the Frighters are made of, for the sound under every blow (on... in js/audio.js). Whoever is not here is flesh
const MADE = {}; for (const [m, l] of Object.entries({ Bone: 'skeleton skeletonArcher reaperBoss', Metal: 'armour baron tesla cosmicCommander', Stone: 'gargoyle magma brute', Wood: 'doll jackbox stump', Slime: 'infested sandworm slimeL slimeM slimeS mutant horror octopus abyssBoss toad lurker lurkling', Cloth: 'mummy mummyGrabber pharaoh pharaohBoss stalker farmer jackBoss', Ghost: 'lantern choir ghost spectre onryo yureiChild', Scale: 'dragonBoss gspider jorogumo skitter' })) for (const k of l.split(' ')) MADE[k] = m;
// A blade makes one contact sound on armour. Its swing already played on attack.
const bladeHits = new Set(['cut', 'skillCut', 'nick', 'pierce', 'hookPierce', 'bladeStab', 'till', 'chop', 'starHit']);
function impactSound(material, o, big) {
  if (material === 'Metal' && bladeHits.has(o.snd)) {
    if (!o.muteImpact) AU.sfx('onMetal', big ? .87 : 1);
    return;
  }
  if (!o.muteImpact) AU.sfx(o.snd || 'hit', big ? .82 : 1);
  landOn(material, o, big);
}
function landOn(m, o, big) { if (!(o.mel || o.charge || o.direct)) return; AU.sfx('on' + (m && m !== 'flesh' ? m : 'Flesh'), big ? .8 : 1, o.mel ? 1 : .7); if (o.mel && o.fin) AU.sfx('heavyHit', big ? .85 : 1, o.fin); }
function hurtEnemy(e, dmg, o) {
  if (e.rival) { o = o || {}; const hit = hurtRival(e, dmg * skillK(e, o) * (rows() && (o.charge || o.direct || o.mel) ? inARow() : 1), o); if (hit) skillHit(e, o, dmg); if (hit && P.id === 'jerome') bookHit(e, o); return hit; } if (e.limb) return limbHit(e, dmg, o || {});
  if (e.dead || e.spawnT > 0 || e.air || e.cut) return false; o = o || {}; if (e.hard) { if (!o.quiet && !((e.tink || 0) > G.clock)) { e.tink = G.clock + .12; AU.sfx(bladeHits.has(o.snd) ? 'onMetal' : 'clink', .7); addFx('spark', e.x - sgn(e.x - P.x) * 20, e.z + 2, e.h * .5, { dur: .2 }); } return false; } if (e.d.mind && mindGuard(e, o)) return false; const firm = glowing(e) && o.mel && !o.pet || e.d.rooted; if (firm) o = Object.assign({}, o, { noKb: true });
  const low = e.big && lowHit(e, o), T = o.limb || e, ty = low ? 62 : T.y + T.h * .8, sy = low ? 46 : T.y + T.h * .55; if (e.big) { if (o.limb || low) { dmg *= e.big.limb; if (!o.col) o = Object.assign({}, o, { col: '#b9b4c4' }); } if (!o.limb && !o.quiet) e.bodyT = G.clock; }      // (an arm or a leg of the Doll counts for half)
  dmg *= dealtK() * farK(e);   // Demon Wings, Berserker's Blindness, the Mechanical Eye
  if (unseen()) dmg *= P.c.special.damageMult;   // Juno out of sight
  if (G.dev && G.oneHit) dmg = e.hp + 1;   // developer mode, U: any hit kills
  if (!(o.quiet && o.noKb)) dmg *= venom(e); if (rows() && (o.charge || o.direct || o.mel)) dmg *= inARow();
  const crit = sk('crit') && (o.charge || o.direct || o.mel) && Math.random() < skN('crit', 'chance'); dmg *= skillK(e, o); if (crit) { dmg *= skN('crit', 'mult'); critFx(e); } if (sk('grimharvest')) dmg = reapLow(e, dmg, o);
  if (o.mel) meleePerks(e, Math.min(dmg, e.hp));
  if (hasPerk('deathtouch')) dmg = deathTouch(e, dmg, o);
  if (e.ward || e.d.mind === 'scarabs') dmg = mindTakes(e, dmg, o);
  e.hp -= dmg; e.flash = .1; addText(T.x, T.z, ty + (crit ? 10 : 0), Math.round(dmg), crit ? '#ff3b30' : o.col || '#fff', crit ? 22 : 0); if (!o.quiet) { if (!o.noSpark && !crit) addFx('spark', T.x + T.face * 4, T.z, sy, { dur: .24 }); impactSound(MADE[e.type], o, e.boss); }
  if (e.state === 'latch') e.hitsL++; if (!o.quiet) { if (!(e.d.mind && mindBlow(e, o))) flinch(e); if (hasPerk('poison') && e.hp > 0) touch(e); }
  if (e.flyer && !o.noKb) { if (e.fs !== 'hover') { e.fs = 'hover'; e.ft = 0; e.nextDive = rr(G0.flyers.nextDive); } e.kx = (sgn(e.x - (o.srcX == null ? P.x : o.srcX)) || 1) * 190; }   // a hit knocks a flyer out of its dive
  if (!o.noKb && !e.boss && !e.isBat && !e.flyer && e.state !== 'latch' && e.state !== 'leap') { e.stun = Math.max(e.stun, .22); e.kx = sgn(e.x - (o.srcX == null ? P.x : o.srcX)) * (o.kb || 150); }
  if (o.charge && (P.buff <= 0 || P.id === 'jerome')) gain(P.c.powerPerHit || G0.powerPerHit);
  if (!o.quiet && (o.snd === 'nick' || P.id === 'jracula' && o.snd === 'rake')) addFx('gash', T.x - P.face * 4, T.z + 2, sy, { dur: .17, face: P.face, rot: GASH[P.act && P.act.hit || 0], n: P.id === 'jracula' ? 3 : 1, s: e.sf || 1, hue: P.id === 'juno' ? SH : null });
  skillHit(e, o, dmg); if (P.id === 'jerome') bookHit(e, o); if (!o.quiet) e.ouch = 0; if (e.d.dummy) lessonHit(e, o); if (e.hp <= 0 && !e.dead) { e.byPet = !!o.pet; killEnemy(e); } if ((o.charge || o.direct) && hasPerk('ankh')) ankhHit(e); return true;
}
// WHAT THE SKILLS DO WITH A HIT. skillK = what it is worth more because of them, skillHit = what it sets off, slain = what a kill does, lastBlowSkills = the last blow of the combo, skTick = every step
let FLASKN = false;      // one of Jasper's explosions or flasks is going off at this moment
const blowNow = () => ZON || FLY && (FLY.root || FLY) || G.clock, open_ = e => !e.dead && !(e.spawnT > 0) && !e.air && !e.cut, inView_ = e => e.x > cam.x - 10 && e.x < cam.x + W + 10;
function skillK(e, o) {
  if (!P.sk || !P.sk.size) return 1; const by = blowNow(), real = o.charge || o.direct || o.mel; let k = 1, Q;
  switch (P.id) {
    case 'john': if ((Q = sk('fallingstar')) && (e.lau || e.flyer || e.y > 14)) k *= 1 + Q.air; break;
    case 'jane': if ((Q = sk('pointblank')) && FLY && FLY.type === 'bullet') k *= 1 + Q.max * clamp(1 - (Math.abs(e.x - P.x) - Q.near) / (Q.far - Q.near), 0, 1); if ((Q = sk('steelboots')) && (o.mel || o.near)) k *= 1 + Q.dmg; break;
    case 'jones': if ((Q = sk('battlemage')) && P.mageT > 0 && o.mel) k *= 1 + Q.dmg; break;
    case 'jerome': if ((Q = sk('heavyscript')) && o.mel && e.jdg > G.clock) k *= 1 + Q.dmg; break;
    case 'juno':
      if ((Q = sk('shadowdance')) && P.dance > 0 && real) {      // one attack, however many it catches
        if (!P.danceBy) { P.danceBy = by; P.danceAt = G.clock; AU.sfx('crit', 1.15, .8); } else if (P.danceBy !== by && P.danceAt !== G.clock) { P.dance = 0; P.danceBy = null; }
        if (P.dance > 0) { addFx('crit', e.x, e.z + 2, e.y + e.h * .55, { dur: .26, s: .8 * (e.sf || 1), rot: rnd(-.5, .5) }); k *= 1 + Q.dmg; }
      }
      if ((Q = sk('backstab')) && real && (unseen() || P.veilT > 0 || e.face * ((FLY || o.srcX == null ? P.x : o.srcX) - e.x) < 0)) { k *= 1 + Q.dmg; for (let j = 0; j < 5; j++) addFx('gore', e.x, e.z + 2, e.y + e.h * .6, { dur: rnd(.25, .5), vx: rnd(-160, 160), vy: rnd(0, 200), s: 3 }); } break;
    case 'jragon': if ((Q = sk('stoke')) && o.mel && e.fires) k *= 1 + Math.min(Q.max, Q.step * e.fires.length); break;
    case 'jracula': if ((Q = sk('bloodpact')) && P.pactT > 0) k *= 1 + Q.dmg; break;
    case 'jacques':
      if ((Q = sk('opening')) && o.mel && e.opnT > G.clock) k *= 1 + Q.dmg;
      if ((Q = sk('duellist')) && o.mel) {      // a thrust that goes through two of them counts for the one he is already fighting; only one that misses him altogether ends the row
        let d = P.duel; if (!d || d.e.dead || d.e.rival && d.e.q.hp <= 0) d = P.duel = { e, n: 0, by: null, hit: false, other: null, t: 0 }; if (d.by !== by) { if (d.by !== null && !d.hit) { d.e = d.other || e; d.n = 1; } d.by = by; d.hit = false; d.other = null; }
        if (e !== d.e) d.other = d.other || e; else { k *= 1 + Math.min(Q.max, Q.step * d.n); if (!d.hit) { d.hit = true; d.n++; d.t = G.clock; } }
      } break;
    case 'jasper': if ((Q = sk('chainreact')) && FLASKN && (e.fires && e.fires.length || e.pois || e.frzT > 0 || e.shockT > 0)) { addFx('ring', e.x, e.z + 1, e.h * .5, { dur: .3, col: '214,140,255', r: 70 }); k *= 1 + Q.dmg; } break;
    case 'jackson': if ((Q = sk('longrope')) && o.snd === 'lashHit') k *= 1 + Q.dmg; break;
    case 'jupiter': if ((Q = sk('overload')) && (e.shockT > 0 || e.rival && e.q.shockT > 0)) k *= 1 + Q.dmg; break;
  } return k;
}
function reapLow(e, dmg, o) {      // Grim Harvest: with the hoe only, not with the rope
  const Q = sk('grimharvest'); if (!o.mel && !o.near || o.snd === 'lashHit' || e.hp >= e.maxHp * Q.below || e.d.dummy) return dmg; if (e.boss || e.limb) return dmg * (1 + Q.boss);
  addText(e.x, e.z, e.y + e.h + 14, 'REAPED', '#ffb04a', 14); addFx('crit', e.x, e.z + 2, e.y + e.h * .55, { dur: .28, s: e.sf || 1, rot: -.5 }); return Math.max(dmg, e.hp + 1);
}
function skillHit(e, o, dmg) {
  if (!P.sk || !P.sk.size) return; const by = blowNow(), near = o.mel || o.near, dies = !e.rival && e.hp <= 0 && !e.dead; let Q;
  switch (P.id) {
    case 'john':
      if ((Q = sk('mastery')) && near && dies) ammoBack(Q.back);
      if (sk('skyward') && P.y > 0 && P.skyBy !== by && (o.mel && P.act && P.act.air || FLY && FLY.sky)) { P.skyBy = by; P.skyJ = true; } break;
    case 'jane':
      if ((Q = sk('pointblank')) && near && P.gotBy !== by) { P.gotBy = by; ammoBack(Q.back); }
      if ((Q = sk('shocktrooper')) && near && P.trBy !== by) { P.trBy = by; const f = sgn(e.x - P.x) || P.face; shots.push({ x: P.x + f * 30, z: e.z, y: e.y + Math.min(60, e.h * .55), vx: f * (P.c.range.projectileSpeed || 1000), vy: 0, g: 0, dmg: P.c.range.damage * Q.dmg * might(), type: 'bullet', life: 1, t: 0, thru: Q.pierce, lit: true, vq: true }); AU.sfx('rifle', 1.2, .6); } break;
    case 'jones':
      if ((Q = sk('battlemage')) && P.mageT > 0 && o.mel && P.magBy !== by) { P.magBy = by; gain(Q.energy); addFx('boltburst', e.x, e.z + 2, e.y + e.h * .5, { dur: .2, scale: .4 }); }
      if ((Q = sk('chargedstaff')) && P.chgN > 0 && o.mel && P.chgBy !== by) { P.chgBy = by; P.chgN--; aoes.push({ kind: 'charged', t: 0, dur: .05, x: e.x, z: e.z, y: e.y + e.h * .5, e, Q }); } break;
    case 'jaggy':
      if ((Q = sk('savageleap')) && dies && !o.pet && !(o.quiet && o.noKb) && P.act && (P.act.type === 'dashatk' || P.act.mv === 'ravage')) gain(Q.energy);
      if ((Q = sk('ripntear')) && (o.mel || P.act && P.act.mv === 'ravage' && o.direct) && !e.rival && !dies) ripClaw(e, Q); break;
    case 'jragon': if (sk('moltenedge') && o.mel && !(ZON && ZON.burn)) ignite(e, 1); break;
    case 'jracula':
      if ((Q = sk('hungrybats')) && FLY && FLY.type === 'vbat' && FLY.mine) heal(Q.heal);
      if (sk('bloodfeast') && o.mel && dies && !P.feastFree) { P.feastFree = true; addText(P.x, P.z, P.h + 20, 'DRAIN IS FREE', '#ff8a8a', 14); } break;
    case 'jacques':
      if ((Q = sk('deadweight')) && o.snd === 'anchorHit' && !e.rival) { e.wgtT = Q.time; e.wgtK = 1 - (e.boss ? Q.boss : Q.slow); }
      if ((Q = sk('opening')) && (o.snd === 'anchorHit' || o.push || o.pop)) e.opnT = G.clock + Q.time; break;
    case 'jackson':
      if ((Q = sk('hogtie')) && o.snd === 'lashHit' && e.hp > 0 && Math.random() < Q.chance) bind(e);
      if ((Q = sk('crackwhip')) && o.snd === 'lashHit' && P.rowN >= Q.from && e.hp > 0 && !e.rival && !e.boss && !e.isBat) { if (e.flyer) daze(e, Q.stun); else { stopShort(e); e.stun = Math.max(e.stun || 0, Q.stun); e.dazeT = Math.max(e.dazeT || 0, Q.stun); } } break;
    case 'jupiter': if ((Q = sk('stormfists')) && o.mel && P.sfBy !== by) { P.sfBy = by; const c = nearest(e.x, e.z, q => q !== e, Q.range, Q.depth); if (c) aoes.push({ kind: 'spark', t: 0, dur: .05, x: e.x, z: e.z, y: e.y + e.h * .5, e: c, dmg: dmg * Q.dmg }); } break;
  }
}
function nearest(x, z, ok, rx, rz) { let b = null, bd = 1e9; for (const e of enemies) { if (!open_(e) || !inView_(e) || !ok(e)) continue; const dx = Math.abs(e.x - x), dz = Math.abs(e.z - z), d = Math.hypot(dx, dz * 1.4); if (dx < rx && dz < rz && d < bd) { bd = d; b = e; } } return b; }
// what Jasper's flasks leave on somebody. Lasting Reactions makes it stay longer
function flaskDoes(e, kind) {
  const q = P.c.flasks[kind], long = 1 + skN('lasting', 'more'); if (e.dead) return;
  if (kind === 'flame') ignite(e, 1, q.time * long - (G.vs ? VB.fire : B.fire).time); else if (kind === 'poison') poison(e, Object.assign({}, q.poison, { time: q.poison.time * long })); else if (kind === 'freeze') frost(e, q.time * long, q.slow); else if (kind === 'shock') { shock(e, q.time * long); e.shockV = false; }
}
function moreThrows() {      // what flies along with his throw: k = share of the damage, dz = up or down the street, v = speed, w = seconds later
  const L = [], C = sk('clearshelf'), T = sk('stocktake'); if (C) for (let i = 1; i < C.n; i++) L.push({ k: 1, dz: i % 2 ? -C.gap : C.gap, v: i % 2 ? 1.08 : .92, w: .03 * i }); if (T) L.push({ k: T.dmg, dz: -10, v: 1.14, w: .12 }); return L;
}
// JOHN
function flurry(x, z, y, dx, dz, dy, dmg, o) { if (bare()) return; const Q = sk('goldensword'); if (inFlurry()) blades(x, z, y, dx, dz, dy, dmg, Object.assign({ n: P.c.special.flurryCount + (Q ? Q.more : 0) }, o)); else if (Q) blades(x, z, y, dx, dz, dy, dmg * Q.dmg, Object.assign({ n: 3, snd: 'skillCut' }, o)); }      // Golden Sword: blades all the time
function fireBolts(s) {      // Triple Shot
  const Q = sk('tripleshot'), air = P.y > 0; let n = 1; if (Q && (air || ++P.tripN >= Q.every)) { if (!air) P.tripN = 0; n = 3; }
  for (let i = 0; i < n; i++) shots.push(loaded(Object.assign({}, s, { z: clamp(s.z + [0, -1, 1][i] * (Q ? Q.gap : 0), ZMIN, ZMAX), y: s.y + [0, 8, -8][i] }))); if (n > 1) { AU.sfx('crossbow', 1.25, .7); cam.shake = Math.max(cam.shake, 3); }
}
function downSlash() { if (P.id !== 'john' || bare()) return; if (sk('fallingstar')) { P.star = true; P.vy = Math.min(P.vy, -640); } else if (sk('shockwave')) wave(P.x + P.face * 30, P.c.melee.damage * bladeK() * might()); }
function wave(x, dmg) { const Q = sk('shockwave'); aoes.push({ kind: 'wave', t: 0, dur: Q.dist / Q.speed, x, x0: x, z: P.z, face: P.face, dmg: dmg * Q.dmg, hit: new Set(), fxT: 0, Q }); AU.sfx('slashBig', .8, .7); }
function starCrash() {      // Falling Star: down he comes
  P.star = false; const Q = sk('fallingstar'), x = P.x + P.face * 26; if (!Q) return; AU.sfx('slam'); cam.shake = Math.max(cam.shake, 11); breakGround(x, P.z + 2, .7); addFx('ring', x, P.z, 4, { dur: .45, col: '255,214,110', r: Q.radius * 1.3 }); for (const d of [-1, 1]) for (let k = 0; k < 2; k++) addFx('dust', x + d * (34 + 40 * k), P.z + 3, 0, { dur: .55, scale: .8 - k * .2, face: d });
  for (let k = 0; k < 14; k++) addFx('glint', x + rnd(-50, 50), P.z + 2, rnd(4, 30), { dur: rnd(.3, .6), vx: rnd(-160, 160), vy: rnd(80, 300) }); if (aoeHit(x, P.z, Q.radius, Q.depth, Q.damage * might(), { near: true, kb: 160, stun: Q.stun, snd: 'skillCut' })) hitStop('finisher'); if (sk('shockwave')) wave(x, P.c.melee.damage * bladeK() * might());
}
// JRAGON
function fireBalls(s) { const Q = sk('dragonbreath'); s.splash *= 1 + skN('greatfire', 'wide'); for (let i = 0; i < (Q ? Q.n : 1); i++) shots.push(Object.assign({}, s, { x: s.x - (i ? P.face * 14 : 0), z: clamp(s.z + [0, -1, 1][i] * (Q ? Q.gap : 0), ZMIN, ZMAX) })); }
// JUNO
function steelRing() { const Q = sk('steelring'); AU.sfx('starThrow'); AU.sfx('starThrow', 1.2, .7); for (let i = 0; i < Q.n; i++) { const a = (i + .5) / Q.n * Math.PI * 2, R1 = sk('bladerain'); shots.push({ x: P.x + Math.cos(a) * 14, z: P.z, y: 52, vx: Math.cos(a) * 620, vz: Math.sin(a) * 260, vy: 0, g: 0, dmg: P.c.range.damage * might(), type: 'shuriken', life: .55, t: 0, vq: true, vent: 1, pois: R1 ? { time: R1.time, dps: R1.dps, slow: 0, weak: 0 } : null }); } }
// JAGGY: bleeding wounds, and the last blow that tears them open
function ripClaw(e, Q) {
  const b = e.bld = e.bld || { n: 0, t: 0, tk: 0, by: me }; b.n = Math.min(Q.max, b.n + 1); b.t = Q.time; b.by = me; spill(e.x, e.z, e.y + e.h * .55, 3); const a = P.act; if (!(a && a.type === 'melee' && !a.air && lastBlow(a))) return;
  const n = b.n; e.bld = null; AU.sfx('ripHit', .8); hitStop('heavy'); spill(e.x, e.z, e.y + e.h * .55, 10 + n * 2); addFx('gash', e.x - P.face * 4, e.z + 2, e.y + e.h * .55, { dur: .24, face: P.face, rot: -.5, n: 3, s: 1.3 * (e.sf || 1) }); aoes.push({ kind: 'rip', t: 0, dur: .05, e, dmg: n * Q.burst * might() * (isWW() ? P.c.special.damageMult : 1) });
}
function updBleed(e, dt) {
  const b = e.bld; if (e.dead || (b.t -= dt) <= 0) { e.bld = null; return; } b.tk += dt; if (Math.random() < dt * (3 + b.n * 2)) addFx('gore', e.x + rnd(-e.w * .3, e.w * .3), e.z + 2, e.y + rnd(e.h * .2, e.h * .7), { dur: rnd(.3, .5), vx: rnd(-20, 20), vy: rnd(-20, 30), s: 3 });
  if (b.tk >= 1) { b.tk -= 1; const fl = e.flash; as(b.by, () => hurtEnemy(e, b.n * B.skillOf.ripntear.dps * might(), { quiet: true, noKb: true, col: '#ff6a5a' })); e.flash = fl; }
}
function ghostWolf(e) { const Q = sk('endlesspack'); if (Math.random() > Q.chance || dogs.filter(d => d.gh).length >= Q.max) return; dogs.push({ x: e.x, z: e.z, face: P.face, t: Math.random(), hold: .3, look: 0, wt: 0, wx: 0, wz: 0, v: 0, gh: Q.life }); AU.sfx('wolfhowl', 1.5, .5); addFx('ring', e.x, e.z, 4, { dur: .5, col: '150,210,255', r: 74 }); }
// JEROME
function absolve(e) { const Q = sk('absolution'), got = new Set([e]); for (let i = 0; i < Q.n; i++) { const q = nearest(e.x, e.z, o => !got.has(o) && !(o.jdg > G.clock), Q.range, 200); if (!q) return; got.add(q); anoint(q); addFx('holyburst', q.x, q.z + 2, q.y + q.h * .5, { dur: .3, scale: .4 }); } }
// JRACULA
function undying() { const Q = sk('undying'); P.undUsed = true; P.undT = Q.time; P.hp = 1; P.inv = Q.time; P.state = P.state === 'down' ? 'idle' : P.state; P.log = []; AU.sfx('crit', .6); AU.sfx('batswarm', .8); cam.shake = Math.max(cam.shake, 10); addText(P.x, P.z, P.h + 24, 'UNDYING THIRST', '#ff3b4a', 20); for (let k = 0; k < 2; k++) addFx('ring', P.x, P.z, 30, { dur: .6, col: '220,20,50', r: 130 + k * 80, delay: k * .1 }); spill(P.x, P.z, 50, 18); }
function lordGrab(a) { const Q = sk('bloodlord'); a.preys = []; for (let i = 0; i < Q.n; i++) { const e = nearest(a.prey.x, a.prey.z, o => o !== a.prey && !a.preys.includes(o) && preyOk(o) && !o.held && !o.rival, Q.range, Q.depth); if (!e) break; for (const q of players) if (q.latch === e) as(q, () => detach(e)); a.preys.push(e); Object.assign(e, { held: true, sip: 0, state: 'move', cur: null, vy: 0, stun: 0, moving: false }); } }
function lordPull(a, dt) { const c = P.c.srange, f = P.face; a.preys.forEach((e, i) => { if (e.dead) return; const tx = clamp(P.x + f * (c.gap + 30 + i * 26), cam.x + 12, cam.x + W - 12), tz = clamp(P.z + (i % 2 ? 16 : -16), ZMIN, ZMAX), k = Math.min(1, 7 * dt); e.face = -f; e.kx = 0; e.stun = 0; e.x += (tx - e.x) * k; e.z += (tz - e.z) * k; e.y += (10 - e.y) * k; if (Math.random() < dt * 20) addFx('gore', e.x - f * rnd(0, 20), e.z + 2, e.y + rnd(20, 60), { dur: .4, vx: -f * rnd(60, 180), vy: rnd(0, 60), s: 3 }); }); }
const lordAt = i => { const Q = B.skillOf.lordbats, a = G.clock * 2.1 + i / Q.n * 6.283; return { x: P.x + Math.cos(a) * 52, z: P.z + Math.sin(a) * 15, y: P.y + P.h + 4 + 6 * Math.sin(G.clock * 5 + i * 2), f: -Math.sin(a) < 0 ? -1 : 1, back: Math.sin(a) < 0 }; };
function lordBats(dt) {      // three of them round his head; one after the other flies at the nearest Frighter
  const Q = sk('lordbats'); if (G.state !== 'fight' || P.state === 'down' || (P.lbT += dt) < Q.every / Q.n) return; const e = nearest(P.x, P.z, () => true, 380, 140); if (!e) return; P.lbT = 0; P.lbI = ((P.lbI || 0) + 1) % Q.n;
  const b = lordAt(P.lbI), dx = e.x - b.x, dz = e.z - b.z, t = Math.max(.12, Math.hypot(dx, dz) / 560); P.lbO = G.clock + t + .3; shots.push({ x: b.x, z: b.z, y: b.y, vx: dx / t, vz: dz / t, vy: (e.y + e.h * .55 - b.y) / t, g: 0, dmg: P.c.range.damage * Q.dmg * might(), type: 'vbat', life: t + .25, t: 0, to: e, vq: true, vent: 1 }); AU.sfx('squeak', 1.2, .5);
}
function lordBatsDraw() { for (let i = 0; i < B.skillOf.lordbats.n; i++) { if (i === P.lbI && P.lbO > G.clock) continue; const b = lordAt(i); drawSpr(BATS(), 'fly', frameAt('vbat', 'fly', G.clock + i * .3), b.x - cam.x, b.z - b.y, b.f < 0, { scale: PX * .8 }); } }
// JACQUES: whoever else is caught when the hook has found somebody. Keelhaul takes everybody in its line
function moreHooked(a, e, c) {
  const K = sk('keelhaul'), R1 = sk('reelin'); if (!K && !R1) return; a.extra = a.extra || []; const take = q => { for (const o of players) if (o.latch === q) as(o, () => detach(q)); Object.assign(q, { held: true, sip: 0, hooked: true, state: 'move', cur: null, ds: null, aim: null, lau: false, vy: 0, moving: false }); a.extra.push(q); a.preys.push(q); }, ok = q => q !== e && !q.boss && !q.isBat && !q.held && !q.limb && !a.preys.includes(q);
  if (K) for (const q of enemies) { const dx = (q.x - P.x) * P.face; if (open_(q) && inView_(q) && ok(q) && dx > 0 && dx < c.distance && Math.abs(q.z - P.z) < c.depth + 12) take(q); } if (R1) for (let i = 0; i < R1.n; i++) { const q = nearest(e.x, e.z, ok, 170, 70); if (q) take(q); }
}
function hookMore(a, c) {      // they are hauled in beside the first one. = is anybody still on his way?
  let far = false; (a.extra || []).forEach((e, i) => { if (e.dead || !e.held) return; const tx = clamp(P.x + P.face * (c.gap + e.w * .2 + 14 + (i % 4) * 14), cam.x + 14, cam.x + W - 14), tz = clamp(P.z + (i % 2 ? 1 : -1) * (7 + 5 * (i >> 1)), ZMIN, ZMAX), q = c.pullSpeed / 60; e.face = -P.face; e.kx = 0; e.stun = 0; e.x += clamp(tx - e.x, -q, q); e.z += (tz - e.z) * .2; e.y += ((e.flyer ? 26 : 0) - e.y) * .2; if (Math.abs(tx - e.x) > 4) far = true; }); return far;
}
// JUPITER
function stormSpread(e, t, spread) {      // Heart of the Storm: from him to everybody close by, and no further
  e.shBy = me; if (spread || e.shockT > 0) return; const Q = sk('stormheart'); for (const q of enemies) if (q !== e && open_(q) && !q.boss && !q.isBat && !q.rival && !(q.shockT > 0) && Math.abs(q.x - e.x) < Q.radius + q.w * .3 && Math.abs(q.z - e.z) < Q.depth) { shock(q, t - skN('shock', 'time'), true); addFx('voltarc', e.x, e.z + 2, e.y + e.h * .5, { dur: .24, x2: q.x, z2: q.z, y2: q.y + q.h * .5, red: !!P.skin }); }
}
function stormEnd(e) { const o = e.shBy; e.shBy = null; if (!e.dead) as(o, () => { if (!sk('stormheart')) return; voltFx('joltburst', e.x, e.z + 2, e.y + e.h * .5, { dur: .28, scale: .7 }); hurtEnemy(e, skN('stormheart', 'damage') * might(), { noKb: true, noSpark: true, snd: 'joltHit' }); }); }
// the last blow of the combo. dmg and x1 = how hard it is and how far it reaches
function lastBlowSkills(dmg, x1) {
  const f = P.face, gx = P.x + f * x1 * .75; let Q;
  if (sk('shockwave')) wave(P.x + f * 40, dmg);
  if (Q = sk('boomstick')) explode(gx, P.z, Q.radius, Q.damage * might(), 'grenade', true);
  if (Q = sk('runedstaff')) { for (let i = 0; i < Q.n; i++) shots.push({ x: P.x + f * 50, z: clamp(P.z + (i - 1) * Q.gap, ZMIN, ZMAX), y: 50, vx: f * P.c.range.projectileSpeed, vy: 0, g: 0, dmg: P.c.range.damage * might(), type: 'bolt', life: 3, maxD: P.c.range.maxDistance, dist: 0, t: 0, vq: true }); AU.sfx('bolt', .9); }
  if (Q = sk('lastjudge')) { let n = 0; for (const e of enemies.slice()) if (open_(e) && inView_(e) && e.jdg > G.clock) { n++; addFx('holyburst', e.x, e.z + 2, e.y + e.h * .5, { dur: .4, scale: .7 }); addFx('shaft', e.x, e.z, 0, { dur: .6, w: 34, h: 220 }); hurtEnemy(e, Q.damage * might(), { judged: true, noKb: true, col: '#ffe27a', snd: 'holyhit' }); } if (n) { AU.sfx('holy'); cam.shake = Math.max(cam.shake, 6); } }
  if (Q = sk('thousandcuts')) for (let i = 0; i < Q.hits; i++) { zones.push({ x: P.x, z: P.z, y0: 0, y1: G0.groundReach, hw: Q.radius, hd: Q.depth, t: .08, delay: i * Q.gap, dmg, hit: new Set(), mel: true, charge: !i, kb: i === Q.hits - 1 ? 260 : 40, stop: 'heavy', snd: 'nick' }); addFx('ring', P.x, P.z, 20 + i * 16, { dur: .3, col: '255,80,90', r: Q.radius * 1.2, delay: i * Q.gap }); for (const d of [-1, 1]) addFx('slash', P.x + d * 46, P.z, 44, { face: d, rot: (i - 1) * .5, dur: .22, delay: i * Q.gap, scale: .7 }); }
  if (Q = sk('earthsplit')) { breakGround(gx, P.z + 2, .5); for (let i = 0; i < Q.n; i++) addPool(P.x + f * (80 + i * Q.gap), P.z, Q, i * .09); AU.sfx('tide', 1.2, .6); }
  if (Q = sk('masterthrust')) { for (let i = 0; i < 4; i++) addFx('slash', P.x + f * (50 + i * 54), P.z, 50, { face: f, rot: 0, dur: .2, delay: i * .025, scale: .55 }); for (let k = 0; k < 10; k++) addFx('glint', P.x + f * rnd(60, x1), P.z + 2, 50, { dur: rnd(.2, .4), vx: f * rnd(80, 320), vy: rnd(-40, 60), cold: true }); }
  if (Q = sk('groundbreak')) { breakGround(gx, P.z + 2, .6); AU.sfx('slam', 1.1, .8); cam.shake = Math.max(cam.shake, 8); addFx('ring', P.x, P.z, 4, { dur: .4, col: '214,180,120', r: Q.radius * 1.2 }); for (const e of enemies) if (open_(e) && !e.rival && !e.boss && !e.flyer && !e.isBat && e.y < 8 && Math.abs(e.x - P.x) < Q.radius + e.w * .3 && Math.abs(e.z - P.z) < Q.depth) { launch(e, Q.lift); e.slam = true; } }
  if (Q = sk('heavenfists')) aoes.push({ kind: 'heaven', t: -.04, dur: .05, x: gx, z: P.z, Q });
}
// things of theirs that happen a moment later, or last for a while. a.t counts from the moment it begins
const once = (a, fn) => { if (!a.on) { a.on = true; fn(); } };
const SKAOE = {
  wave(a, dt) {
    const Q = a.Q, o = a.x; a.x += a.face * Q.speed * dt; if ((a.fxT -= dt) <= 0) { a.fxT = .035; addFx('slash', a.x, a.z, 16, { face: a.face, rot: 0, dur: .2, scale: .62 }); addFx('dust', a.x - a.face * 10, a.z + 2, 0, { dur: .35, scale: .36, face: a.face }); addFx('glint', a.x, a.z + 2, rnd(4, 20), { dur: .3, vx: a.face * 90, vy: rnd(60, 200) }); }
    for (const e of enemies) if (open_(e) && !a.hit.has(e) && e.y < 30 && Math.abs(e.z - a.z) < Q.depth && (e.x - o) * a.face > -30 - e.w * .4 && (e.x - a.x) * a.face < 20 + e.w * .4) { a.hit.add(e); hurtEnemy(e, a.dmg, { near: true, kb: 180, srcX: a.x - a.face * 30, snd: 'skillCut' }); }
  },
  eye(a, dt) {      // Eye of the Storm
    const Q = sk('stormeye') || B.skillOf.stormeye; if (Math.random() < dt * 40) { const q = rnd(0, 6.28), d = rnd(30, 90); addFx('windbit', a.x + Math.cos(q) * d, a.z + Math.sin(q) * 10, rnd(4, 110), { dur: .3, vx: -Math.sin(q) * 260, vy: rnd(0, 60) }); }
    for (const e of enemies) if (open_(e) && !e.boss && !e.isBat && !e.rival && !e.held && e.state !== 'latch' && Math.abs(e.x - a.x) < Q.radius + e.w * .3 && Math.abs(e.z - a.z) < Q.depth) { const dx = a.x - e.x, q = Q.pull * dt; e.x += clamp(dx, -q, q); e.z = clamp(e.z + clamp(a.z - e.z, -q * .4, q * .4), ZMIN, ZMAX); }
    while (a.n < Q.time / Q.every - .01 && a.t >= (a.n + .5) * Q.every) { a.n++; let n = 0; for (const e of enemies) if (open_(e) && Math.abs(e.x - a.x) < Q.radius * .8 + e.w * .3 && Math.abs(e.z - a.z) < Q.depth) { n++; addFx('voltarc', a.x, a.z + 2, 90, { dur: .2, x2: e.x, z2: e.z, y2: e.y + e.h * .5, red: !!P.skin }); hurtEnemy(e, Q.damage * a.K, { noKb: true, noSpark: true, snd: 'fizz' }); } if (n) AU.sfx('zap', 1, .7); }
  },
  rebang(a) { once(a, () => { AU.sfx('boom', .95 - a.r / 1600); cam.shake = Math.max(cam.shake, 12); addFx('blast', a.x, a.z + 3, 30, { dur: .5, r: a.r * .8, fire: true }); addFx('ring', a.x, a.z, 6, { dur: .5, col: '255,170,70', r: a.r * 1.3 }); for (let k = 0; k < 16; k++) addFx('cinder', a.x + rnd(-a.r * .5, a.r * .5), a.z + rnd(-8, 8), rnd(10, 90), { dur: rnd(.4, 1), vx: rnd(-240, 240), vy: rnd(30, 260) }); if (aoeHit(a.x, a.z, a.r, a.d, a.dmg, { kb: a.kb, stun: a.stun, flask: true, snd: 'burn' })) hitStop('blast'); }); },
  wildfire(a) { once(a, () => { const Q = a.Q; AU.sfx('boom', 1.25, .7); AU.sfx('flames', 1.2, .6); addFx('blast', a.x, a.z, 20, { dur: .55, r: Q.radius * .8, fire: true }); for (let k = 0; k < 12; k++) addFx('cinder', a.x + rnd(-20, 20), a.z + 1, rnd(10, 60), { dur: rnd(.4, .9), vx: rnd(-200, 200), vy: rnd(40, 220) }); aoeHit(a.x, a.z, Q.radius, Q.depth, Q.damage * might(), { kb: 120, snd: 'burn', burn: 1 }); }); },
  heaven(a) { once(a, () => { AU.sfx('joltstrike', 1.05, .8); cam.shake = Math.max(cam.shake, 7); voltFx('joltstrike', a.x, a.z, 0, { dur: .36 }); addFx('ring', a.x, a.z, 3, { dur: .3, col: voltC(), r: 100 }); const hit = new Set(); aoeHit(a.x, a.z, 62, 36, a.Q.damage * might(), { kb: 120, snd: 'joltHit', hit }); hit.forEach(e => shock(e, a.Q.stun)); }); },
  charged(a) { once(a, () => { voltFx('joltburst', a.x, a.z + 2, a.y, { dur: .28, scale: .7 }); AU.sfx('zap', 1.2, .8); for (const e of enemies) if (e !== a.e && open_(e) && Math.abs(e.x - a.x) < a.Q.radius + e.w * .3 && Math.abs(e.z - a.z) < a.Q.depth) { addFx('voltarc', a.x, a.z + 2, a.y, { dur: .24, x2: e.x, z2: e.z, y2: e.y + e.h * .5, red: !!P.skin }); hurtEnemy(e, a.Q.damage * might(), { kb: 60, noSpark: true, snd: 'fizz' }); shock(e, a.Q.stun); } shock(a.e, a.Q.stun); }); },
  spark(a) { once(a, () => { if (a.e.dead) return; addFx('voltarc', a.x, a.z + 2, a.y, { dur: .24, x2: a.e.x, z2: a.e.z, y2: a.e.y + a.e.h * .5, red: !!P.skin }); hurtEnemy(a.e, a.dmg, { kb: 60, noSpark: true, srcX: a.x, snd: 'joltHit' }); }); },
  rip(a) { once(a, () => { hurtEnemy(a.e, a.dmg, { noKb: true, col: '#ff3b30', snd: 'ripHit' }); }); },
  reap(a) { once(a, () => { const Q = a.Q; AU.sfx('hoeBig', .9); AU.sfx('slashBig', .8, .6); cam.shake = Math.max(cam.shake, 6); addFx('ring', P.x, P.z, 20, { dur: .36, col: '255,214,130', r: Q.radius * 1.3 }); for (const d of [-1, 1]) for (const z of [-14, 14]) addFx('slash', P.x + d * Q.radius * .55, P.z + z, 40, { face: d, rot: 0, dur: .24, scale: .75 }); if (aoeHit(P.x, P.z, Q.radius, Q.depth, P.c.melee.damage * bladeK() * Q.mult * might(), { near: true, kb: 200, snd: 'till' })) hitStop('heavy'); }); },
  freewhirl(a) {
    const c = P.c.smelee, k = ropeK(); while (a.n < 2 && a.t >= a.n * .22) { a.n++; AU.sfx('snapBig', .9 + a.n * .08); cam.shake = Math.max(cam.shake, 4); for (let j = 0; j < 2; j++) addFx('ring', P.x, P.z, 34 + j * 12, { dur: .34, col: P.skin ? '255,170,90' : '236,214,164', r: c.radius * k * (1 + j * .12) }); for (let j = 0; j < 14; j++) { const q = j / 14 * 6.283; addFx('glint', P.x + Math.cos(q) * c.radius * k, P.z + Math.sin(q) * 30, 30, { dur: .3, vx: -Math.sin(q) * 200, vy: 30 }); } aoeHit(P.x, P.z, c.radius * k, c.depth * Math.min(k, 1.4), c.damage * 2 * might(), { kb: a.n > 1 ? c.knockback : 40, stun: a.n > 1 ? 0 : .3, snd: 'lashHit' }); }
  }
};
function echoSpell(sp, half) {      // Archmage: what lasts for a while is made longer instead of being started anew. true = that was all
  const S_ = P.c.spells; addText(P.x, P.z, 100, SPELL_NAMES[sp], SPELL_COLS[sp], 14);
  if (sp === 'sword') { if (P.spell === 'sword' && P.buff > 0) { P.buff += S_.spellSword.duration * half; P.buffMax = Math.max(P.buffMax, P.buff); } return true; }
  if (sp === 'nature') { if (P.leafT > 0) { P.leafT += S_.nature.duration * half; P.leafMax = Math.max(P.leafMax, P.leafT); } return true; }
  if (sp === 'blizzard') { const t = S_.blizzard.duration * half; P.chillT += t; P.chillMax = Math.max(P.chillMax, P.chillT); P.chillTicks += Math.round(t); AU.sfx('blizzard', 1.1, .7); return true; } return false;
}
function skTick(dt) {
  const A = P.act, live = G.state === 'fight' || G.state === 'advance' || G.state === 'intro'; let Q;
  for (const k of ['wildT', 'feastT', 'gogT', 'stepT']) if (P[k] > 0) P[k] -= dt; if (P.undT > 0) { P.undT -= dt; P.inv = Math.max(P.inv, Math.min(.1, P.undT)); }
  if (P.ripUp && Math.random() < dt * 20) addFx('glint', P.x + P.face * rnd(10, 46), P.z + 1, P.y + rnd(30, 80), { dur: rnd(.2, .4), vx: 0, vy: rnd(20, 90) }); if (sk('riposte')) { if (A && A.rip) P.ripCd = skN('riposte', 'wait'); else if (P.ripCd > 0) P.ripCd -= dt; }
  if (P.star && P.y === 0) P.star = false;
  if ((Q = sk('explobolts')) && live && P.ammo < P.ammoMax && (P.boltT += dt) >= Q.every) { P.boltT = 0; ammoBack(1, true); }
  if (Q = sk('bulletstorm')) { if (A && A.type === 'range') { P.stormT = Math.min(Q.ramp, P.stormT + dt); P.stormL = 0; } else if ((P.stormL += dt) > .35) P.stormT = 0; }
  if (P.echo && (P.echo.t -= dt) <= 0) { const sp = P.echo.sp; P.echo = null; if (live && P.state !== 'down') doSpell(sp, skN('archmage', 'dmg')); }
  if (P.chgN > 0 && Math.random() < dt * 16) addFx('voltbit', P.x + P.face * rnd(6, 34), P.z + 1, P.y + rnd(20, 90), { dur: rnd(.1, .2), r: rnd(0, 6), s: rnd(6, 14), red: !!P.skin });
  if (P.wildT > 0 && Math.random() < dt * 14) addFx('cinder', P.x + rnd(-18, 18), P.z - 1, P.y + rnd(4, 40), { dur: rnd(.3, .6), vx: 0, vy: rnd(40, 120) });
  if (P.nightCd > 0 && !(P.veilT > 0)) P.nightCd -= dt;
  if (sk('guardangel') && live && P.hp > 0 && !angels.some(a => a.own && a.leave == null)) angels.push({ own: true, i: 5, spr: 'angel', x: clamp(P.x - P.face * 50, cam.x + 40, cam.x + W - 40), z: clamp(P.z - 20, ZMIN + 4, ZMAX - 4), y: 470, face: P.face, t: -.2, at: 0, cd: .2, atk: null, tg: null, moving: false, leave: null });
  if (Q = sk('grace')) {      // whatever heals him hurts those around him
    if (P.graceW != null && P.hp > P.graceW && P.hp - P.graceW < P.maxHp * .5) P.graceA += P.hp - P.graceW; P.graceW = P.hp; if ((P.graceT += dt) >= Q.every) { P.graceT = 0; if (P.graceA >= 1 && live) { addFx('ring', P.x, P.z, 4, { dur: .36, col: '255,226,130', r: Q.radius * 1.1 }); aoeHit(P.x, P.z, Q.radius, Q.depth, P.graceA * Q.hurt * might(), { kb: 40, snd: 'holyhit' }); P.graceA = 0; } }
  }
  if (sk('lordbats')) lordBats(dt);
}
function demolish(s) {      // Demolition Expert: the bullet that goes off in whoever it hits
  const Q = sk('demolition'); if (!Q || s.vent) return; if (++P.demN < Q.every) return; P.demN = 0; explode(s.x, s.z, Q.radius, Q.damage * might(), 'grenade', true);
}
function stopShort(e) { for (const q of players) { if (q.latch === e) as(q, () => detach(e)); if (q.pull && q.pull.e === e) q.pull = null; } if (e.state === 'swing' || e.state === 'wind' || e.state === 'dash') { e.state = 'move'; e.cur = null; e.aim = null; e.ds = null; e.swCd = Math.max(e.swCd || 0, .4); } }
function bind(e) {      // Hogtie: tied up for good. He can still be hit and has to be finished off
  if (e.bound || e.x < cam.x + 20 || e.x > cam.x + W - 20 || e.boss || e.isBat || e.rival || e.limb || e.d.loose || e.dead) return; e.bound = true; e.boundAt = G.clock; e.boundV = !!P.skin; stopShort(e); AU.sfx('ropePull', 1.3); addText(e.x, e.z, e.y + e.h + 14, 'TIED UP', '#ffd24a', 14); addFx('ring', e.x, e.z, e.h * .4, { dur: .3, col: '236,200,140', r: 60 });
}
function boundDraw(e) {      // the rope round him (the chain of the other look): three turns and a knot, pulled tight when it goes on
  const n = e.boundV ? 'hogtie_v' : 'hogtie', t = G.clock - (e.boundAt || 0), A = SP[n].anims.tie, on = t * A.fps < A.frames ? 'tie' : 'bound'; drawSpr(n, on, frameAt(n, on, on === 'tie' ? t : t + Math.abs(e.offx || 0)), e.x - cam.x, e.z - e.y - e.h * .37, false, { scale: PX * clamp(e.w * .44 / 17, .7, 2.2) });
}
function discharge() {      // the field breaks out of him by itself: a little damage to everybody close by, and minions stand there stunned (a plain stun: Lingering Shock does not add to it)
  const Q = sk('discharge'); voltFx('staticfield', P.x, P.z + 1, P.y, { dur: .42 }); AU.sfx('voltHit', .9, .8); cam.shake = Math.max(cam.shake, 2);
  for (const q of enemies) { if (q.dead || q.spawnT > 0 || q.air || q.cut || Math.abs(q.x - P.x) > Q.radius + q.w * .3 || Math.abs(q.z - P.z) > Q.depth || q.y > 120) continue; addFx('voltarc', P.x, P.z + 2, P.y + P.h * .5, { dur: .2, x2: q.x, z2: q.z, y2: q.y + q.h * .5, red: !!P.skin }); hurtEnemy(q, Q.damage * might(), { noKb: true, noSpark: true, snd: 'joltHit' });
    if (q.dead || q.boss || q.isBat || q.rival || q.held) continue; if (q.flyer) daze(q, Q.stun); else if (q.state !== 'leap') stopShort(q); q.stun = Math.max(q.stun || 0, Q.stun); q.dazeT = 0; q.shockT = Math.max(q.shockT || 0, Q.stun); q.shockV = !!P.skin; }
}
function addPool(x, z, Q, wait) { P.pools.push({ x, z: clamp(z, ZMIN, ZMAX), t: -(wait || 0), k: .3, life: Q.life, dps: Q.dps, r: Q.radius, d: Q.depth }); if (P.pools.length > 16) P.pools.shift(); }
function updPools(dt) {      // burning ground: Molten Core, Carpet Bombing, Earthsplitter
  for (const q of P.pools) { q.t += dt; if (q.t < 0) continue; q.k += dt; if (Math.random() < dt * 14) addFx('cinder', q.x + rnd(-q.r * .7, q.r * .7), q.z + rnd(-8, 8), 2, { dur: rnd(.3, .7), vx: rnd(-20, 20), vy: rnd(40, 130) }); if (q.k < .5) continue; q.k -= .5;
    for (const e of enemies) { if (e.dead || e.spawnT > 0 || e.air || e.cut || e.y > 24 || Math.abs(e.x - q.x) > q.r + e.w * .3 || Math.abs(e.z - q.z) > q.d) continue; hurtEnemy(e, q.dps * .5 * might(), { quiet: true, noKb: true, col: '#ff9a3a' }); ignite(e, 1, 0, 'pool'); } }
  P.pools = P.pools.filter(q => q.t < q.life);
}
function moltenDraw() {      // it wells up, boils and cools down again
  const S = SP.lavapool.anims; for (const q of P.pools) { if (q.t < 0) continue; const x = q.x - cam.x, left = q.life - q.t, out = S.out.frames / S.out.fps, on = q.t < S.in.frames / S.in.fps ? 'in' : left < out ? 'out' : 'fx'; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, q.z, q.r * 1.35, q.d * 1.5, '255,90,20', .3 * clamp(left / .5, 0, 1)); ctx.restore(); drawSpr('lavapool', on, frameAt('lavapool', on, on === 'in' ? q.t : on === 'out' ? out - left : q.t + q.x * .01), x, q.z, false, { scale: PX * q.r / 70 }); }
}
function ammoBack(n, quiet) { if (G.dev || P.ammo >= P.ammoMax) return; P.ammo = Math.min(P.ammoMax, P.ammo + n); if (!quiet) addText(P.x, P.z, P.h + 10, '+' + n, '#ffd24a', 13); }
function anoint(e) {      // Jerome's mark, a golden cross over its head: from the holy bolt and the Holy Beam
  if (P.id !== 'jerome' || e.dead || e.rival && !sk('judgement')) return; if (!(e.jdg > G.clock)) AU.sfx('holy', 1.5, .4); e.jdg = G.clock + P.c.mark.time; e.jdgX = false;
}
function bookHit(e, o) {      // the book comes down on a marked one. If that kills it, he is healed; with Mark of Judgement the first blow also sets off an explosion, and whoever that kills counts as well
  if (!(e.jdg > G.clock) || !o.mel && !o.judged) return; if (e.hp <= 0 && !e.dead && !e.rival) { e.jdg = 0; AU.sfx('heart', 1.1, .7); heal(P.maxHp * P.c.mark.heal); if (o.mel && sk('absolution')) absolve(e); for (let k = 0; k < 7; k++) addFx('cross', P.x + rnd(-22, 22), P.z + 1, rnd(10, 60), { dur: rnd(.5, .9), s: k % 3 ? 2 : 3 }); addFx('ring', e.x, e.z, 4, { dur: .35, col: '255,214,84', r: 60 }); }
  if (o.mel && sk('judgement') && !e.jdgX) { e.jdgX = true; judge(e); }
}
function judge(e) {      // The burst is no blow of his own, so it never sets off another mark
  const Q = sk('judgement'), x = e.x, z = e.z, y = e.y + e.h * .5, d = Q.damage * might(); if (e.rival) e.jdg = 0; AU.sfx('holy'); cam.shake = Math.max(cam.shake, 5); addFx('holyburst', x, z + 2, y, { dur: .42, scale: Q.radius / 90 * .86 }); addFx('ring', x, z, 4, { dur: .45, col: '255,214,84', r: Q.radius * 1.25 });
  for (const q of enemies) if (!q.dead && !(q.spawnT > 0) && !q.air && !q.cut && (q === e || Math.abs(q.x - x) < Q.radius + q.w * .3 && Math.abs(q.z - z) < Q.depth && Math.abs(q.y - e.y) < 90)) hurtEnemy(q, d, { srcX: x, kb: Q.knockback, col: '#ffe27a', noSpark: true, snd: 'burn', noKb: q === e, judged: true });
}
const CROSSM = ['..o..', '..o..', 'ooooo', '..o..', '..o..', '..o..', '..o..'];
function markDraw(e) {
  const u = clamp((e.jdg - G.clock) / .4, 0, 1), x = Math.round(e.x - cam.x) - 5, y = Math.round(e.z - e.y - e.h - 38 + 2 * Math.sin(G.clock * 4)); glow(x + 5, y + 7, 20, '255,214,84', .4 * u); ctx.globalAlpha = u;
  for (const [c, g] of [['#3a2408', 1], ['#ffe27a', 0]]) { ctx.fillStyle = c; CROSSM.forEach((l, j) => { for (let i = 0; i < 5; i++) if (l[i] === 'o') ctx.fillRect(x + i * 2 - g, y + j * 2 - g, 2 + 2 * g, 2 + 2 * g); }); } ctx.globalAlpha = 1;
}
function slain(e) {      // Frighter minions only
  let Q; if ((Q = sk('fullmoon')) && isWW()) { const a = Math.min(Q.time, Q.max - P.moonX); if (a > 0) { P.moonX += a; P.buff += a; P.buffMax = Math.max(P.buffMax, P.buff); addText(P.x, P.z, P.h + 14, '+' + Math.round(a * 10) / 10 + ' s', '#ff8a6a', 14); } }
  if ((Q = sk('vthrall')) && !e.byPet && !e.d.loose) { const a = P.act, drunk = a && a.mv === 'drain' && a.ph === 'drain' && (a.prey === e || a.preys && a.preys.includes(e)); if (drunk || Math.random() < Q.chance) raiseGhost(e, true); }
  if ((Q = sk('onenight')) && P.veilT > 0 && P.nightOn) { const a = Math.min(Q.kill, Q.max - P.nightX); if (a > 0) { P.nightX += a; P.veilT += a; P.veilM = Math.max(P.veilM, P.veilT); addText(P.x, P.z, P.h + 14, '+' + a + ' s', '#ff8a9a', 14); } }
  if ((Q = sk('wildfire')) && e.fires && e.fires.length) aoes.push({ kind: 'wildfire', t: -.08, dur: .1, x: e.x, z: e.z, Q });
}
function duelCount() { const d = P.duel; if (!d || d.n < 3 || d.e.dead) return; const left = 2.2 - (G.clock - d.t); if (left <= 0) return; ctx.globalAlpha = clamp(left / .3, 0, 1); text(d.n + ' hits', P.x - cam.x, P.z - P.y - P.h - 34, 13, '#ffd24a', 'center'); ctx.globalAlpha = 1; }
const GASH = [.9, -.55, .06, -.12, -1.15, .7];      // the slant of the cut each blow of the combo leaves on whoever it hits
// ON FIRE: Jragon's fire and Jones' fireball. Every hit adds a stack; each stack burns for its own few seconds, so what an enemy takes per second is the sum of all that are still alight. It hurts once a second and never stops him from doing anything
// The more it already burns, the longer every new stack lasts: fire.stack seconds for each stack that is alight
// src = 'aura' (Flamewalker and Demon's Fury together) or 'drake' (Baby Drake): that fire never stacks with itself, touching it again only winds its clock back up
function ignite(e, n, more, src) {
  if (e && e.limb) e = e.limb; if (!e || e.dead || e.spawnT > 0 && !e.rival || e.air) return; const F = G.vs ? VB.fire : B.fire; if (!e.fires || !e.fires.length) { e.fires = []; e.fireT = 0; e.fireA = 0; AU.sfx('fireSmall', 1.1, .46); }
  const ever = sk('eternal') && !e.rival, T = ever && !e.boss ? 1e6 : (F.time + (more || 0) + skN('hellfire', 'time')) * (ever ? skN('eternal', 'boss') : 1), d = (F.dps + skN('hellfire', 'dps')) * might(); e.fireBy = me; if (src) { const f = e.fires.find(q => q.src === src); if (f) { f.t = Math.max(f.t, T); f.d = Math.max(f.d, d); return; } } if (ever && !e.boss && e.fires.length >= 8) return;      // (Eternal Flame: until they die)
  for (let k = 0; k < (n || 1); k++) e.fires.push({ t: T + (F.stack || 0) * e.fires.length, d, src }); if (F.max && e.fires.length > F.max) e.fires.splice(0, e.fires.length - F.max); for (let k = 0; k < 6; k++) addFx('cinder', e.x + rnd(-e.w * .5, e.w * .5), e.z + 1, e.y + rnd(4, e.h * .8), { dur: rnd(.3, .6), vx: rnd(-50, 50), vy: rnd(40, 150) });
}
function updFire(e, dt) {
  if (!e.fires || !e.fires.length) return; if (e.dead) { e.fires = null; return; } for (const f of e.fires) { e.fireA += f.d * Math.min(dt, f.t); f.t -= dt; } e.fires = e.fires.filter(f => f.t > 1e-6); e.fireT += dt;
  if (e.inView && (G.clock >= nextCrackle || nextCrackle - G.clock > 1)) {
    nextCrackle = G.clock + .41;
    AU.sfx('burn', .9, .29);
  }
  if (Math.random() < dt * 9) addFx('cinder', e.x + rnd(-e.w * .4, e.w * .4), e.z + 1, e.y + rnd(e.h * .3, e.h), { dur: rnd(.4, .8), vx: rnd(-24, 24), vy: rnd(40, 110) });
  if (e.fireT >= 1 || !e.fires.length) { const d = e.fireA, fl = e.flash; e.fireT = Math.max(0, e.fireT - 1); e.fireA = 0; if (d > .2) as(e.fireBy || me, () => hurtEnemy(e, d, { quiet: true, noKb: true, col: '#ff9a3a' })); e.flash = fl; }
}
function burnDraw(e, front) {      // see-through flames behind and in front of him, taller and thicker the more stacks he carries
  const n = e.fires.length, q = clamp(.84 + n * .09, .9, 1.55), out = clamp(e.fires.reduce((m, f) => Math.max(m, f.t), 0) / .4, 0, 1), sc = PX * q * clamp(e.h / 88, .5, 1.8) * (.6 + .4 * out), x = e.x - cam.x, y = e.z - e.y + 3 - (e.flyer ? e.h * .35 : 0), row = front ? 'front' : 'back', t = G.clock + (e.offx || 0);
  if (!front) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, e.z, 60 * q * out, 17 * q * out, '255,96,20', .34); lightPool(x, y - e.h * .5, e.h * .62 * q, e.h * .7 * q, '255,80,16', .22 * out); ctx.restore(); }
  drawSpr('burning', row, frameAt('burning', row, t), x, y, false, { scale: sc, alpha: (front ? .62 : .82) * out });
}
// the noises the monsters make: [sound, pitch]. Now and then when they attack (never two at once), and mostly when they fall
const NOISE = { grey: ['greyCall', 1], skitter: ['crawlCall', 1], infested: ['soldierCall', 1], sandworm: ['wormCall', 1], cosmicCommander: ['commanderCall', 1], bloat: ['gurgle', .8], stump: ['creak', .8], priestess: ['wail', 1.3], tesla: ['groan', .85], beast: ['growl', 1.2], lantern: ['wail', 1.2], brute: ['gurgle', .65], magma: ['hiss', .6], choir: ['wail', 1.5], leech: ['gurgle', 1.4], butler: ['cackle', .75], monkey: ['giggle', 1.5], scarabs: ['skitter', 1.2], clown: ['clownlaugh', 1], jester: ['giggle', .9], jackbox: ['clownmad', 1.35], doll: ['dolllaugh', 1], zombie: ['groan', 1], zombieThrower: ['groan', 1.12], zombieRunner: ['groan', 1.3], zombieBoss: ['giantCall', 1], mummy: ['mummyCall', 1], mummyGrabber: ['moan', .86], pharaoh: ['moan', 1.16], pharaohBoss: ['tombCall', 1], skeleton: ['rattle', 1], skeletonArcher: ['rattle', 1.15], werewolf: ['snarl', 1], werewolfBoss: ['wolfSnarl', 1], thrall: ['choke', 1], vampire: ['hiss', 1], vampireBoss: ['fangCall', 1],
  mutant: ['gurgle', 1], ghost: ['wail', 1], stalker: ['choke', .8], abyssBoss: ['deepCall', 1], hellhound: ['bark', .64], imp: ['cackle', 1.15], tridentDemon: ['cackle', .72], dragonBoss: ['drakeCall', 1], corruptedGod: ['drakeCall', 1], fallenAngel: ['wail', .8], fallenAngelSpear: ['wail', .7], pirate: ['avast', 1], pirateGunner: ['avast', 1.14], horror: ['shriek', .9], reaperBoss: ['shadeCall', 1], gargoyle: ['gargoyleCall', 1], lurker: ['lurkerCall', 1], lurkling: ['gurgle', 1.5], octopus: ['gurgle', 1.7], toad: ['ribbit', .7], gspider: ['hiss', 1.3], moth: ['shriek', 1.5], witch: ['witchlaugh', .9], spectre: ['wail', 1.1], armour: ['clank', .6], baron: ['giantCall', 1], murderer: ['giantCall', 1], jackBoss: ['harvestCall', 1], farmer: ['choke', .62], crow: ['caw', 1.38], fallenAngelArcher: ['wail', .9], frankBoss: ['giantCall', 1], slimeL: ['gurgle', 1.3], slimeM: ['gurgle', 1.6], slimeS: ['gurgle', 2], yureiChild: ['choke', 1.89], onryo: ['wail', .7], jorogumo: ['hiss', 1.15], shinigami: ['shadeCall', 1] };
let noiseT = 0;
function noiseOf(e, chance, v) { const q = NOISE[e.type]; if (!q || G.clock < noiseT && G.clock > noiseT - 5 || Math.random() > chance) return; noiseT = G.clock + 1.1; AU.sfx(q[0], q[1], v); }
function killEnemy(e) {
  bookKill(e);
  e.dead = true; e.deadT = 0; e.dc = 0; for (const q of players) if (q.latch === e) as(q, () => detach(e)); e.face = sgn(P.x - e.x) || -P.face; e.kx = -e.face * (e.d.smash || e.type === 'dragonBoss' ? 60 : e.type === 'jackBoss' || e.type === 'frankBoss' ? 46 : e.type === 'abyssBoss' ? 110 : e.boss ? 170 : e.isBat || e.flyer ? 210 : 260); e.vy = e.flyer || e.y > 2 ? 90 : 0; e.down = false;   // always face to face with the player, thrown away from him
  if (!e.isBat) { stats.kills++; if (me) me.kills++; if (!e.boss && P.sk && P.sk.size) slain(e); if (!e.boss && hasPerk('necro') && ++P.necroN >= PN().necro.every) { P.necroN = 0; raiseGhost(e); } } if (!e.boss && !e.isBat && !e.summoned) rollDrops(e); if (e.boss) { AU.sfx('bossdie'); noiseT = 0; noiseOf(e, 1, 1.6); } else noiseOf(e, .55, .8); if (!e.boss) AU.sfx('die', clamp(74 / e.h, .7, 1.5), e.isBat ? .5 : 1);
  if ((e.d.mind || e.d.burst) && !e.risen) mindDead(e); if (e.got) { e.got.pull = null; e.got = null; } if (e.d.split) splitSlime(e); if (e.type === 'frankBoss') { e.cg = null; for (const m of enemies) if (m.d.loose && !m.dead) killEnemy(m); }
  if (e.arms) for (const m of e.arms) Object.assign(m, { dead: true, deadT: 0, dc: 0, down: false, vy: 120, kx: (m.k ? 1 : -1) * 90, fly: null }); if (e.type === 'jackBoss') { e.rc = null; e.air = false; e.x = clamp(e.x, cam.x + 90, cam.x + W - 90); }
  if (isReaper(e)) { e.aim = null; addFx('dropscythe', e.x - e.face * 10, e.z - 3, 0, { delay: .1, dur: 2.6, face: e.face, vx: e.face * 110 }); }
  if (e.type === 'zombieBoss') addFx('dropped', e.x - e.face * 24, e.z - 3, 0, { dur: 2.6, spr: 'oldcoffin', face: e.face, vx: -e.face * 70 });
  if (e.boss && !e.d.minor) { G.stopReady = 0; hitStop('bossDeath'); cam.shake = 16; eshots.length = 0; hazards.length = 0; e.dark = e.rain = e.lz = null; e.hov = false; enemies.forEach(b => { if (b.isBat && !b.dead) { b.dead = true; b.deadT = 0; } else if ((b.d.heavenly || b.type === 'lurkling') && !b.dead) { b.spawnT = 0; killEnemy(b); } }); }
}

const devNow = () => P && P.ctl ? P.ctl.dev === 'net' ? P.ctl.me ? device : 'far' : P.ctl.dev : device, showKey = a => P && P.ctl && P.ctl.dev !== 'net' ? IN.show(a, P.ctl.dev, P.ctl) : IN.show(a, device);      // with two players everybody sees the names of his own buttons. 'far' = he sits at the other computer
const keyTag = a => devNow() === 'touch' || devNow() === 'far' ? '' : '  (' + showKey(a) + ')';
// ------------------------------------------------------------ stage flow
function devBoss() {
  if (G.state !== 'fight' || !R || G.test || G.paused) return; let b = enemies.find(e => e.boss && !e.dead);
  if (!b) { enemies = []; startBossFight(); b = enemies.find(e => e.boss); AU.music(stageIdx, true); }
  b.hp = Math.min(b.hp, b.maxHp * .5);
}
function devMeet() { const L = ['', ...Object.keys(B.campaign.meets.odds).flatMap(k => k === 'monster' ? Object.keys(B.campaign.meets.monster.who).map(q => 'monster ' + q) : [k])]; G.devMeet = L[(L.indexOf(G.devMeet || '') + 1) % L.length]; if (G.route && !G.route.met[G.depth]) { G.route.meet = rollMeet(); chooseMon(); } setBanner('Next encounter', G.devMeet || 'random', 1.4); if ($('pmMeet')) $('pmMeet').textContent = 'Next encounter: ' + (G.devMeet || 'random'); }
function devSkip() {
  if (G.vs && G.vs.meet && G.vs.ph === 'fight') { players[players.length - 1].hp = 0; return; }
  if (G.state !== 'fight' || !R) return;
  stats.kills += Math.max(0, R.quota - R.spawned); R.spawned = R.quota; R.bossSpawned = true;
  enemies.forEach(e => { if (!e.dead) killEnemy(e); }); eshots.length = 0; R.clearT = 1.2;
}
function startRun(id) {
  if (NET.on) { netPick(id); return; } if (VSM.on) { vsPick(id); return; } if (CP.on) { chooseFighter(id); return; } beginRun([id]);
}
function seat(ids) { hold(null); players = ids.map((id, i) => makePlayer(id, i)); if (NET.play) players.forEach(q => { q.ctl = netCtl(q.i); q.skin = NET.skins[q.i]; }); else if (CP.on) players.forEach(q => { q.ctl = ctlOf(q.i); }); P = players[0]; hold(P); document.body.classList.toggle('coop', duo() && !NET.play); document.body.classList.toggle('net', NET.play); document.body.classList.remove('vs'); }      // who is playing this run
function beginRun(ids) {
  meetOff(); lessonOff();
  G.test = null; $('btnTest').classList.add('hidden'); AU.resume(); AU.stopMusic(); seat(ids); stats = { kills: 0, stages: 0, time: 0, ids }; stageIdx = FIRST; G.depth = 0; G.route = { path: [], seen: FIRSTS.slice(), next: FIRSTS.slice(), duel: 1 + Math.floor(Math.random() * (LEVELS - 1)), met: {}, meet: null, last: null, fought: false }; G.meet = null; G.clock = 0;
  G.stop = 0; G.stopReady = 0; if (tally()) for (const q of mineOnly()) SAVE.played(q.id);
  hideScreens(); openMap();
  rangeLabel();
}
function rangeLabel() { const q = NET.play ? players[NET.me] : players[0]; $('btnRange').textContent = q && q.id === 'jaggy' ? 'COMMAND' : 'RANGED'; }      // (Jaggy's ranged button on a phone)
// fade to black, show the stage name card, then fade into the stage
function beginCard(i) { G.state = 'stagecard'; G.t = 1; G.nextStage = i; G.cardSet = false; G.banner = null; AU.stopMusic(); }      // (from the map: it is dark already)
function resetStage() {
  useArt();
  enemies = []; eshots = []; fx = []; drops = []; hazards = []; SC = null; round = 0; cam.x = 0; cam.shake = 0; G.flash = 0; each(resetFighter);
}
const laneOf = q => 430 + (duo() ? q.i ? 22 : -18 : 0);      // where each of the two stands when they line up
const OUCH = .45, hurtFace = () => P.ouch > 0 ? 'hurt' : 'face';      // how long the face beside the health bar shows the blow
function resetFighter() {
  shots = []; zones = []; aoes = []; embers = []; allies = []; angels = []; vbats = []; motes = []; phantoms = [];
  Object.assign(P, { out: false, outT: 0, x: 140 - P.i * 44, z: laneOf(P), y: 0, vy: 0, hp: P.maxHp, power: 0, buff: 0, anc: null, act: null, state: 'idle', latch: null, root: null, log: [], inv: .6, ready: false, ammo: P.ammoMax, pull: null, emptyT: 0, spell: null, chillT: 0, webT: 0, numbT: 0, frogT: 0, slT: 0, dots: null, acT: 0, fh: null, bellT: null, hexT: null, leafT: 0, passT: 0, shove: 0, riseT: 0, sBuf: 0, upB: 0, rPrev: false, spells: 0, chillTicks: 0, chillAcc: 0, cmdCd: 0, hj: null, stoneT: 0, stoneCd: 0, dv: null, diveCd: 0, wetT: 0, blkT: -9, dtN: 0, kx: 0, kn: null, hidden: false, spCd: 0, flNext: null, demN: 0, mageT: 0, magBy: null, pactT: 0, disT: 0, pools: [], lastSp: null, spK: 1, swK: 1, leafK: 1, moonX: 0, veilT: 0, dance: 0, danceAt: 0, danceBy: null, duel: null, gotBy: null, ghosts: [], shades: [], drink: 0, krk: null, rBuf: 0, rode: false, rowN: 0, rowT: -9 }, skFresh());
  recalc(); P.hp = P.maxHp;   // (also drops the werewolf bonus HP if Jaggy was transformed)
  dogs = []; syncDogs();
}
const CUT = { stop: 250, bossX: 690 };      // where the fighter waits for the boss, and where the boss comes in
// ------------------------------------------------------------------ speech bubbles: what a boss says on his way in
// at = where his mouth is from the point he stands on (forwards, up), shape: say (round), yell (torn), alien; dur = seconds, cps = letters per second, voice = the sound in audio.js that goes with it
const SAY = {
  zombieBoss: { t: ['BRAINS!!!!'], at: [30, 104], shape: 'yell', size: 44, dur: 2.0, cps: 60, voice: 'sayHulk', ink: '#2c5a10' },
  pharaohBoss: { t: ['YOU WILL BE A', 'WORTHY SACRIFICE!'], at: [34, 92], shape: 'say', size: 25, dur: 3.0, cps: 20, voice: 'sayPharaoh', ink: '#4a1d6e' },
  werewolfBoss: { t: ["YOU SHOULDN'T", 'HAVE COME HERE!'], at: [22, 66], shape: 'say', size: 24, dur: 2.6, cps: 21, voice: 'sayOldman', ink: '#2a2430' },
  vampireBoss: { t: ['YOUR BLOOD', 'SMELLS SWEET.'], at: [30, 92], shape: 'say', size: 27, dur: 2.7, cps: 15, voice: 'sayCount', ink: '#8e0f2c' },
  abyssBoss: { t: ['0123 456789', 'abcd2 67e0', '9f3 b51c8a'], at: [40, 118], shape: 'alien', size: 27, dur: 2.9, cps: 17, voice: 'sayDreamer', ink: '#7dffd6' },
  frankBoss: { t: ['WHY AM I', 'ALIVE?'], at: [34, 122], shape: 'say', size: 28, dur: 3.2, cps: 7, voice: 'sayFrank', ink: '#1e4a2c' },
  shinigami: { t: ['OMAE WA MOU', 'SHINDEIRU!'], at: [34, 128], shape: 'yell', size: 29, dur: 3.0, cps: 11, voice: 'sayShin', ink: '#8a0e16' },
  jackBoss: { t: ["IT'S TIME FOR", 'THE HARVEST!'], at: [30, 134], shape: 'say', size: 28, dur: 3.0, cps: 13, voice: 'sayJack', ink: '#8a3206' },
  murderer: { t: ['YOU WILL BE', 'A FINE ADDITION', 'TO MY COLLECTION!'], at: [40, 136], shape: 'say', size: 25, dur: 3.6, cps: 17, voice: 'sayMurderer', ink: '#7a0c14' },
  woman: { t: ['Help!'], at: [16, 96], shape: 'yell', size: 28, dur: 1.4, cps: 40, voice: 'sayWoman', ink: '#5a2440' },
  reaperBoss: { t: ['I HAVE BEEN', 'LOOKING FOR YOU\u2026'], at: [30, 110], shape: 'say', size: 27, dur: 3.0, cps: 11, voice: 'sayReaper', ink: '#5a0a14' },
  dragonBoss: { t: ['YOU HAVE MET', 'YOUR DOOM!'], at: [119, 220], shape: 'yell', size: 29, dur: 2.7, cps: 15, voice: 'sayDrake', ink: '#a01c08' },
  stranger: { t: ['I cannot offer much,', 'but I hope this helps', 'your next fight.'], at: [14, 104], shape: 'say', size: 22, dur: 4.2, cps: 22, voice: 'sayPilgrim', ink: '#4a2e1c' },
  dealer: { t: ['This potion will give you', 'extraordinary health,', 'care to try it?'], at: [16, 118], shape: 'say', size: 22, dur: 4.4, cps: 22, voice: 'sayDealer', ink: '#3a1460' },
  witch: { t: ['DOUBLE, DOUBLE', 'TOIL AND TROUBLE.', 'I CAN\u2019T WAIT TO', 'WATCH YOU STRUGGLE.'], at: [40, 104], shape: 'say', size: 23, dur: 5.9, cps: 11, voice: 'sayWitch', ink: '#4a1670' },
  cosmicCommander: { gen: gibber, at: [34, 128], shape: 'cosmic', size: 27, dur: 3.6, cps: 11, voice: 'sayCommander', ink: '#f0c8ff' },
  baron: { t: ['ARE YOU HERE TO', 'END MY TORTURE?'], at: [32, 134], shape: 'say', size: 27, dur: 3.6, cps: 11, voice: 'sayBaron', ink: '#1c3a6a' },
  tux: { t: ['It\u2019s not me', 'I swear!'], at: [18, 84], shape: 'yell', size: 26, dur: 2.1, cps: 22, voice: 'sayTux', ink: '#3a1420' },
  fallen: { t: ['Please\u2026 take this\u2026', 'it is the only way\u2026'], at: [16, 82], shape: 'say', size: 22, dur: 4.4, cps: 11, voice: 'sayPilgrim', ink: '#2a4a7a' },
  corruptedGod: { t: ["I'VE HAD ENOUGH", 'OF YOU, HEATHEN!'], at: [44, 176], shape: 'yell', size: 29, dur: 3.0, cps: 20, voice: 'sayGod', ink: '#8c0f16' }
};
// the Dreamer's letters: eyes, hooks, feelers and drowned stars, 7 x 9 dots each
const RUNES = ['001110001000101001001101110110010010100010001110000010000110000', '100000110000010100010001110000010000101010100100110010010110110', '000100000101000001000111111100010000111110100100110010000110000', '011111010000011011101101010110100101010000100111101000000011110', '000100000111000101010100100100010001001001010101000111000001000', '111000000010000000100011110010001011000110011100000001000000011', '100010010001000111000000100000111000101010100100100010010110001', '011011010010011000001010001000101000001000001010001000101000001', '000011000010010101000100101010111101001000010100100010010000110', '101010110101011010101011111000010000010000010011001000010011110', '000000001111001000010101100110101011000101011100100000100111100', '000100010010010101010001110011111110011100010101010010010001000', '001000000100100010001111110100100010010010001010000110001110000', '010001010101010100010001010000010000001000011111010000010100010', '111100000010000001011011110110010001001010010100100010010001110', '001010001000101001001011111010010010001000001010001000101001001'];
const RUNE_W = 24;
// the Commander's letters: plates, angles and star charts, nothing round. And what he says: three lines, drawn anew every time
const GLYPHS = ['111110010001001000111100000111111110000001111000100100010011111', '000100000101000100010111111100010000001000011111000010000001000', '100000111000111010101100100110000011111111000000000111000011100', '001110000101000011100000100000010001111111100000111101111010101', '111111100000010000010000010000010000010000010000010000001111111', '111011110101011110111000100000010000001000111011110101011110111', '000100000010000011100011011011000110110110001110000010000001000', '100000010000001011110101001010100101011110100000010000001111111', '101010100000001111111100000110111011010101101110110000011111111', '000000100000100000100111111100100000100000111111100000100000001', '010001011101110100010010001001111100100010010001011101110100010', '111110010000001011100101010010101111010001101111110000001111100', '000100000111000101010100100100010001001001010101000111000001000', '111111110000001001000101110010010010011101000100100000011111111', '110001111000110010100000100000101001100011110001100000001111111', '001000000100001110111101010110111011000001111011100001000000100'];
function gibber() { const L = []; for (let i = 0; i < 3; i++) { let s = '', n = rnd(9, 13) | 0, w = 0; while (s.length < n) { const gap = w > 1 && s.length < n - 2 && Math.random() < .3; w = gap ? 0 : w + 1; s += gap ? ' ' : (Math.random() * 16 | 0).toString(16); } L.push(s); } return L; }
function say(key, e) {      // draws the bubble once, on a canvas of its own in dots of 3 pixels; e = who is speaking
  const q = SAY[key].gen ? Object.assign({}, SAY[key], { t: SAY[key].gen() }) : SAY[key], C = fnt(q.size), cos = q.shape === 'cosmic', al = q.shape === 'alien' || cos, D = 3; ctx.save(); ctx.font = C; const tw = Math.max(...q.t.map(l => al ? l.length * RUNE_W : ctx.measureText(l).width)); ctx.restore();
  const lh = al ? 38 : Math.round(q.size * 1.22), yell = q.shape === 'yell', padX = yell ? 40 : 24, padY = yell ? 30 : 17, w = tw + padX * 2, h = lh * q.t.length + padY * 2 - (al ? 8 : 0), mx = e.x - cam.x + e.face * q.at[0], my = e.z - (e.y || 0) - q.at[1], x = clamp(mx + e.face * 34 - (e.face < 0 ? w : 0), 14, W - 14 - w), y = clamp(my - h - 6, 62, 400), M = 12, x0 = Math.min(x, mx) - M, y0 = y - M, cw = Math.ceil((Math.max(x + w, mx) + M - x0) / D), ch = Math.ceil((Math.max(y + h, my) + M - y0) / D);
  const c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }); c.width = cw; c.height = ch; g.fillStyle = '#fff'; g.save(); g.scale(1 / D, 1 / D); g.translate(-x0, -y0); const cx = x + w / 2, cy = y + h / 2; g.beginPath();
  if (yell) { const n = 26; for (let i = 0; i <= n * 2; i++) { const a = i / n * Math.PI, o = i % 2 ? 1 : .84 + .05 * Math.sin(i * 7.3), k = i % 2 ? 1 + .10 * Math.sin(i * 3.1) : 1, sq = v => Math.sign(v) * Math.pow(Math.abs(v), .56), X = cx + sq(Math.cos(a)) * w / 2 * Math.min(1.02, o * k), Y = cy + sq(Math.sin(a)) * h / 2 * Math.min(1.06, o * k); if (i) g.lineTo(X, Y); else g.moveTo(X, Y); } }
  else if (cos) { const k = 22; for (const [i, [X, Y]] of [[x + k, y], [x + w * .36, y], [x + w * .36 + 8, y - 8], [x + w * .64 - 8, y - 8], [x + w * .64, y], [x + w - k, y], [x + w, y + k], [x + w, y + h - k], [x + w - k, y + h], [x + k, y + h], [x, y + h - k], [x, y + k]].entries()) if (i) g.lineTo(X, Y); else g.moveTo(X, Y); }
  else if (al) { for (let i = 0; i <= 90; i++) { const a = i / 90 * Math.PI * 2, k = 1 + .035 * Math.sin(a * 9) + .025 * Math.sin(a * 5 + 1), sq = v => Math.sign(v) * Math.pow(Math.abs(v), .62), X = cx + sq(Math.cos(a)) * w / 2 * k, Y = cy + sq(Math.sin(a)) * h / 2 * k; if (i) g.lineTo(X, Y); else g.moveTo(X, Y); } }
  else { const r = Math.min(26, h / 2); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); }
  g.fill(); const bx = clamp(mx + e.face * 74, x + 46, x + w - 46), by = y + h - (yell ? 22 : 8), tx = mx + e.face * 12, ty = Math.max(my - 3, y + h + 14); g.beginPath(); g.moveTo(bx - 17, by); if (al && !cos) g.quadraticCurveTo(bx - 4, ty - 6, tx, ty); else g.lineTo(tx, ty); if (al && !cos) g.quadraticCurveTo(bx + 20, ty - 14, bx + 17, by); else g.lineTo(bx + 17, by); g.fill(); g.restore();
  const I = g.getImageData(0, 0, cw, ch), on = new Uint8Array(cw * ch), A = I.data; for (let i = 0; i < on.length; i++) on[i] = A[i * 4 + 3] > 120 ? 1 : 0; const at = (X, Y) => X < 0 || Y < 0 || X >= cw || Y >= ch ? 0 : on[Y * cw + X], pal = cos ? [[38, 14, 62], [22, 8, 40], [196, 100, 255]] : al ? [[8, 40, 44], [4, 18, 24], [70, 220, 180]] : [[255, 250, 236], [226, 212, 190], [28, 16, 24]];
  for (let Y = 0; Y < ch; Y++) for (let X = 0; X < cw; X++) { const i = (Y * cw + X) * 4, o = at(X, Y), ed = !o && (at(X - 1, Y) || at(X + 1, Y) || at(X, Y - 1) || at(X, Y + 1)), p = o ? at(X, Y + 1) && at(X + 1, Y) && at(X, Y + 2) ? pal[0] : pal[1] : pal[2]; A[i] = p[0]; A[i + 1] = p[1]; A[i + 2] = p[2]; A[i + 3] = o ? al ? 236 : 255 : ed ? 255 : 0; }
  g.putImageData(I, 0, 0); G.say = { q, c, x0: Math.round(x0), y0: Math.round(y0), cw: cw * D, ch: ch * D, tx, ty, cx, top: y + padY, lh, t: 0, font: C, key }; AU.sfx(q.voice);
}
function drawSay() {
  const s = G.say; if (!s) return; const q = s.q, yell = q.shape === 'yell', a = clamp((q.dur - s.t) / .18, 0, 1), u = Math.min(1, s.t / (yell ? .13 : .2)), k = u < 1 ? .3 + .8 * u : 1 + .1 * Math.max(0, 1 - (s.t - .2) / .08) * (s.t < .28 ? 1 : 0); ctx.save(); ctx.globalAlpha = a; ctx.translate(s.tx, s.ty); ctx.scale(k, k); ctx.translate(-s.tx, -s.ty);
  if (yell && s.t < .7) ctx.translate(Math.round(rnd(-3, 3) * (1 - s.t / .7)), Math.round(rnd(-3, 3) * (1 - s.t / .7))); ctx.imageSmoothingEnabled = false; ctx.globalAlpha = a * .3; ctx.filter = 'none'; ctx.globalAlpha = a; ctx.drawImage(s.c, s.x0, s.y0, s.cw, s.ch); let n = Math.floor(s.t * q.cps) + 1;      // the letters come one after the other, as he says them
  q.t.forEach((l, i) => { const y = s.top + s.lh * i; if (n <= 0) return; if (q.shape === 'alien' || q.shape === 'cosmic') { let x = s.cx - l.length * RUNE_W / 2; for (let j = 0; j < l.length && n > 0; j++, n--, x += RUNE_W) if (l[j] !== ' ') rune(x, y, (parseInt(l[j], 16) + (Math.sin(i * 5 + j * 3 + Math.floor(s.t * 5) * 1.7) > .82 ? 5 : 0)) % 16, i * 3 + j, q.ink, q.shape === 'cosmic'); return; }
    ctx.font = s.font; ctx.textAlign = 'left'; const w = ctx.measureText(l).width; ctx.fillStyle = q.ink; ctx.fillText(l.slice(0, n), s.cx - w / 2, y + s.lh * .8); n -= l.length; }); ctx.restore();
}
function rune(x, y, k, i, col, cos) { const D = 3, r = (cos ? GLYPHS : RUNES)[k], w = cos ? 0 : Math.round(2 * Math.sin(G.clock * 5 + i)); for (const [o, c] of [[2, cos ? 'rgba(200,90,255,.2)' : 'rgba(70,255,200,.16)'], [0, col]]) { ctx.fillStyle = c; for (let q = 0; q < 63; q++) if (r[q] === '1') ctx.fillRect(Math.round(x) + q % 7 * D - o, Math.round(y) + w + Math.floor(q / 7) * D - o, D + o * 2, D + o * 2); } }
const updSay = dt => { if (G.say && (G.say.t += dt) >= G.say.q.dur) G.say = null; }, speaks = (t, a, key) => t >= a && t < a + SAY[key].dur;
// ------------------------------------------------------------------ the bosses' entrances
// After the third wave the fighter walks to his mark, everything goes quiet, and the boss arrives in his own way. SC = the scene that is playing: t runs from the moment the fighter stands still (negative = still walking)
let SC = null;
const ENTER = { cosmicCommander: { end: 8.7, f: enterCommander }, zombieBoss: { end: 7.4, f: enterHulk }, pharaohBoss: { end: 8.3, f: enterPharaoh }, werewolfBoss: { end: 12.2, f: enterWolf }, vampireBoss: { end: 8.7, f: enterCount }, reaperBoss: { end: 8.3, f: enterReaper }, abyssBoss: { end: 9.2, f: enterDreamer }, dragonBoss: { end: 9.2, f: enterDrake }, jackBoss: { end: 9.1, f: enterJack }, shinigami: { end: 9.2, f: enterPortal }, gargoyle: { end: 5.6, f: enterGargoyle }, murderer: { end: 10.6, f: enterMurderer }, lurker: { end: 7.9, f: enterLurker }, witch: { end: 12.9, f: enterWitch }, baron: { end: 9.2, f: enterBaron }, doll: { end: 9.7, f: enterDoll }, frankBoss: { end: 10.2, f: enterFrank }, corruptedGod: { end: 8.9, f: enterGod } };
const lastStage = () => G.depth === LEVELS - 1;
function beginEntrance() {
  const type = bossKind(), E = ENTER[type]; if (!E) return startBossFight();
  G.state = 'entrance'; G.t = 0; G.banner = null; AU.stopMusic(); eshots = []; hazards = []; enemies = [];
  each(() => { shots = []; zones = []; aoes = []; allies = []; phantoms = []; vbats = []; motes = []; jumpQ = specQ = false; }); eachUp(() => { P.latch = null; Object.assign(P, { act: null, pull: null, kn: null, state: 'idle', mBuf: 0, kx: 0, combo: [], castBuf: 0, both: 0, lockBoth: false, dashT: 0, chillT: 0, webT: 0, numbT: 0, frogT: 0, slT: 0, dots: null, chillTicks: 0 }); });
  G.say = null; SC = { type, E, t: -1, x: cam.x + CUT.bossX, z: 430, b: null };
}
function startBossFight() {
  const old = SC && SC.b; SC = null; G.say = null; const b = old || spawnEnemy(bossKind(), cam.x + CUT.bossX, 430, {}); Object.assign(b, { cut: null, veil: null, fade: null, y: 0, face: -1, inView: true, state: 'move' }, b.type === 'gargoyle' ? { y: 60, gb: { high: true, t: 0, T: 2.4 } } : b.type === 'witch' ? { y: WITCHY, hov: true } : {}); round = 2;
  R = { quota: 0, spawned: 0, spawnT: 1e9, boss: true, bossSpawned: true, clearT: 0, supT: (S().supplies || G0.bossSupplies).every }; G.state = 'fight'; G.t = 0; each(() => { jumpQ = specQ = false; });
}
function announce(col) { const b = SC.b; AU.sfx('boss'); AU.music(stageIdx, true); setBanner(b.d.title, G.meet ? 'A Frighter approaches' : lastStage() ? 'Final boss' : 'Boss', 2.3); for (let k = 0; k < 3; k++) addFx('ring', b.x, b.z, 40, { dur: .8, col, r: 260 + k * 140, delay: k * .13 }); cam.shake = Math.max(cam.shake, 10); }
function sceneBoss(y, cut) { const b = SC.b = spawnEnemy(SC.type, SC.x, SC.z, {}); Object.assign(b, { face: -1, inView: true, y: y || 0, cut: cut || ['stand', 0] }); return b; }
function crash(x, z, k, o) {      // something very heavy hits the ground: stones, a wall of dust, broken earth
  o = o || {}; cam.shake = Math.max(cam.shake, 24 * k); AU.sfx(o.slam || 'slam', o.slam ? 1 : .7); AU.sfx('quake', .9); eachUp(() => { if (P.y === 0) P.vy = 150 * k; });
  addFx('crackhit', x, z, 0, { dur: 3.4 }); addFx('cracks', x, z, 0, { dur: 4.2, cold: !o.hot }); for (let q = 0; q < 3; q++) addFx('ring', x, z, 4, { dur: .5 + q * .16, col: o.col || '214,190,150', r: 200 * k + q * 130, delay: q * .07 });
  for (let q = 0; q < 26 * k; q++) fx.push({ kind: 'debris', x: x + rnd(-90, 90), z: z + rnd(-20, 20), y: 0, vx: rnd(-160, 160), vy: rnd(240, 620), t: 0, delay: rnd(0, .08), dur: 1.1, rot: rnd(0, 6), sc: rnd(.7, 2.1) });
  if (!o.wet) for (let q = 0; q < 14; q++) { const s = q % 2 ? 1 : -1; addFx('dust', x + s * rnd(20, 190), z + rnd(-14, 20), 0, { dur: rnd(.7, 1.2), scale: rnd(.9, 1.7) * k, face: s, delay: rnd(0, .16), alpha: .85 }); }
}
function updEntrance(dt) {
  const s = SC, spot = cam.x + CUT.stop; eachUp(() => { readInput(); jumpQ = specQ = false; });
  G.t += dt; eachUp(() => { P.at += dt; P.inv = 0; P.flash = 0; P.ouch = 0; P.state = 'idle'; if (P.y > 0 || P.vy) { P.vy -= G0.gravity * dt; P.y += P.vy * dt; if (P.y <= 0) { P.y = 0; P.vy = 0; } } });
  if (s.t < 0) {      // to his mark, on the left
    let there = true; eachUp(() => { const dx = spot + (duo() ? P.i ? -34 : 26 : 0) - P.x, dz = laneOf(P) - P.z, v = Math.max(210, Math.abs(dx) / 2.2) * dt; P.moving = Math.abs(dx) > 3 || Math.abs(dz) > 3; if (Math.abs(dx) > 3) P.face = sgn(dx); P.x += clamp(dx, -v, v); P.z += clamp(dz, -v * .6, v * .6); if (P.moving) there = false; else P.face = 1; }); if (there) s.t = 0;
  } else { const o = s.t; s.t += dt; eachUp(() => { P.moving = false; P.face = 1; }); s.E.f(s, dt, q => o < q && s.t >= q); }
  if (s.b) { s.b.at += dt; s.b.flash = 0; } drops.forEach(d => { d.life = Math.max(d.life, d.t + 5); }); each(() => { if (angels.length) updAngels(dt); updDogs(dt); if (P.out) P.outT += dt; }); updFx(dt);
  updSay(dt); if (s.t >= s.E.end) startBossFight();
}
const loopCut = (b, an, fps) => [an, frameAt(b.d.sprite, an, b.at * (fps || 1))], ease = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
// STAGE 1: he drops out of the sky with his coffin and the graveyard floor breaks under him
function enterHulk(s, dt, at) {
  const t = s.t, L = 1.55; if (at(.5)) AU.sfx('falling'); if (at(L - .42)) sceneBoss(700, ['drop', 0]); const b = s.b;
  if (t < L) s.sh = ease((t - .4) / (L - .4));
  if (b && t < L) b.y = Math.max(0, 760 * (1 - Math.pow((t - (L - .42)) / .42, 1.6)));
  if (at(L)) { b.y = 0; s.sh = 0; b.cut = ['drop', 1]; crash(b.x, b.z, 1.15, { slam: 'graveSlam' }); AU.sfx('giant', .7); }
  if (t > L + .75) b.cut = ['drop', 2]; if (t > L + 1.05) b.cut = loopCut(b, 'stand');
  if (at(2.8)) { say('zombieBoss', b); cam.shake = Math.max(cam.shake, 9); } if (speaks(t, 2.8, 'zombieBoss')) b.cut = loopCut(b, 'talk');
  if (t > 5.0 && t < 6.6) { const u = t - 5.0; b.cut = ['slam', u < .16 ? 0 : u < .32 ? 1 : u < .52 ? 2 : u < 1.0 ? 3 + Math.floor(u * 9) % 2 : 5]; } if (at(4.95)) AU.sfx('roar', .6);
  if (at(5.52)) { AU.sfx('slam', .8); announce('170,255,60'); for (let k = 0; k < 8; k++) addFx('dust', b.x - 44 + rnd(-50, 50), b.z + 4, 0, { dur: .7, scale: rnd(.6, 1), face: k % 2 ? 1 : -1 }); }
  if (t >= 6.6) b.cut = loopCut(b, 'stand');
}
// STAGE 2: a thread of light, then the sun itself. He is standing in it
function enterPharaoh(s, dt, at) {
  const t = s.t, H = 1.5, b = s.b; if (at(.4)) AU.sfx('sunCharge', .8); s.beam = t < .4 ? 0 : t < H ? .06 + .06 * ease((t - .4) / (H - .4)) : t < 3.1 ? .92 + .08 * Math.sin(t * 40) : Math.max(0, 1 - (t - 3.1) / .45);
  if (at(H)) { G.white = .55; AU.sfx('sunbeam', .7); AU.sfx('boom', .7); AU.sfx('quake', 1.1); cam.shake = 26; const q = sceneBoss(74, ['raise', 3]); q.fade = 0; q.veil = 'rgba(255,240,170,1)'; addFx('crackhit', s.x, s.z, 0, { dur: 3.2 }); for (let k = 0; k < 4; k++) addFx('ring', s.x, s.z, 4, { dur: .6 + k * .14, col: '255,214,100', r: 240 + k * 120, delay: k * .1 }); }
  if (t > H && t < 3.1) { cam.shake = Math.max(cam.shake, 9); for (let k = 0; k < 2; k++) addFx('glint', s.x + rnd(-80, 80), s.z + rnd(-10, 14), rnd(0, 60), { dur: rnd(.4, .8), vx: rnd(-260, 260), vy: rnd(60, 360) }); if (Math.random() < dt * 22) addFx('dust', s.x + rnd(-60, 60), s.z + 6, 0, { dur: rnd(.7, 1.1), scale: rnd(.8, 1.5), face: Math.random() < .5 ? 1 : -1, alpha: .7 }); }
  if (b) { b.fade = ease((t - H - .3) / .6); const w = 1 - ease((t - H - .7) / 1.2); b.veil = w > .03 ? `rgba(255,226,130,${w})` : null; b.y = 74 * (1 - ease((t - 2.5) / .8)); b.cut = t < 3.2 ? ['raise', 2 + Math.floor(t * 9) % 3] : speaks(t, 3.45, 'pharaohBoss') ? loopCut(b, 'talk') : t > 6.5 && t < 7.6 ? ['summon', t < 6.62 ? 1 : t < 6.74 ? 2 : t < 6.92 ? 3 : 4] : loopCut(b, 'stand'); if (t > H + .9) b.fade = null; }
  if (at(3.45)) say('pharaohBoss', b); if (at(6.92)) { AU.sfx('slam', 1.1); announce('255,196,50'); }
}
// STAGE 3: a frail old man shuffles in ... and something inside him wants to get out
function enterWolf(s, dt, at) {
  const t = s.t, A = 3.2, C = 6.2, D = 8.3, E = 9.8; const m = s.man || (s.man = { x: cam.x + W + 40, an: 'walk', at: 0, spr: 'oldman' }); m.at += dt; const jolt = () => { cam.shake = Math.max(cam.shake, 7); s.red = .5; AU.sfx('bones', rnd(.85, 1.15)); };
  if (t < A) { m.x = cam.x + W + 40 + (s.x - cam.x - W - 40) * Math.min(1, t / A); m.an = 'walk'; m.fi = frameAt('oldman', 'walk', m.at); } else if (t < C) { m.an = speaks(t, A + .15, 'werewolfBoss') ? 'talk' : 'stand'; m.fi = frameAt('oldman', m.an, m.at); } if (at(A + .15)) say('werewolfBoss', { x: m.x, z: s.z, y: 0, face: -1 });
  if (at(C - .5) || at(C - .1) || at(C + .3) || at(C + .62) || at(C + .9) || at(C + 1.14) || at(C + 1.36) || at(C + 1.55) || at(C + 1.72) || at(C + 1.87)) { AU.sfx('heart'); s.red = Math.max(s.red || 0, .22); }
  if (t >= C && t < D) {      // it takes hold of him, lets go, takes hold again
    const u = t - C, SEQ = [[0, 0], [.3, 1], [.62, 0], [.82, 1], [1.05, 2], [1.24, 3], [1.5, 4], [1.72, 5], [1.9, 5]]; m.an = 'agony'; for (const q of SEQ) if (u >= q[0]) m.fi = q[1]; m.jx = u > 1 ? rnd(-3, 3) : rnd(-1.2, 1.2); s.dark = ease(u / 1.4) * .55;
    if (at(C + .3) || at(C + 1.05) || at(C + 1.5)) jolt(); if (at(C + 1.05)) AU.sfx('scream'); if (at(C + 1.72)) jolt();
  }
  if (at(D)) { m.spr = 'halfwolf'; m.an = 'burst'; G.white = .4; s.red = 1; AU.sfx('tear'); AU.sfx('thunder'); cam.shake = 20; spill(s.x, s.z, 60, 40); for (let k = 0; k < 14; k++) addFx('rag', s.x + rnd(-16, 16), s.z + rnd(-4, 8), rnd(20, 90), { dur: rnd(.8, 1.4), vx: rnd(-220, 220), vy: rnd(80, 330), s: rnd(5, 11), r: rnd(0, 6) }); }
  if (t >= D && t < E) { const u = t - D; m.fi = Math.min(5, Math.floor(u / .25)); if (u > 1.0) m.fi = 3 + Math.floor(u * 14) % 2; m.jx = rnd(-3, 3); m.sc = 1 + .16 * ease(u / 1.5) + .025 * Math.sin(u * 40); s.dark = .55; cam.shake = Math.max(cam.shake, 5 + 6 * u); if (at(D + .5) || at(D + 1.0)) { jolt(); spill(s.x, s.z, 70, 16); } if (at(D + .75)) AU.sfx('growl'); if (Math.random() < dt * 24) spill(s.x + rnd(-20, 20), s.z, rnd(30, 100), 2); }
  if (at(E)) { s.man.gone = true; const b = sceneBoss(0, ['howl', 0]); G.white = .75; s.red = 1; crash(b.x, b.z, .85, { col: '255,50,40' }); spill(b.x, b.z, 70, 60); AU.sfx('tear', .8); AU.sfx('thunder', .8); addFx('skybolt', b.x + 120, b.z - 40, 0, { dur: .45 }); addFx('skybolt', b.x - 150, b.z - 50, 0, { dur: .4, delay: .12, flip: true }); }
  if (s.b) { const u = t - E; s.dark = Math.max(0, .55 - u * .5); s.b.cut = u < 1.75 ? ['howl', u < .18 ? 0 : u < .34 ? 1 : 2 + Math.floor(u * 8) % 4] : loopCut(s.b, 'stand'); if (u < 1.6) cam.shake = Math.max(cam.shake, 6); if (at(E + .34)) { AU.sfx('alphaHowl', .92, 1.15); announce('255,50,40'); } }
  s.red = Math.max(0, (s.red || 0) - dt * 1.6);
}
// STAGE 4: a black coffin, a long silence, and then the lid
function enterCount(s, dt, at) {
  const t = s.t, L = 1.35, O = 2.5; const c = s.box || (s.box = { y: 800, f: 0, a: 1, rot: 0 }); if (at(.35)) AU.sfx('falling', .8);
  if (t < L) { s.sh = ease((t - .3) / (L - .3)); c.y = Math.max(0, 800 * (1 - Math.pow(Math.max(0, (t - (L - .45)) / .45), 1.7))); }
  if (at(L)) { c.y = 0; s.sh = 0; crash(s.x, s.z, 1.1, { col: '190,180,215' }); AU.sfx('boom', .6); } if (t > L && t < L + .8) c.rot = Math.sin((t - L) * 26) * .06 * (1 - (t - L) / .8); else c.rot = 0;
  if (at(O)) { AU.sfx('creak'); const b = sceneBoss(0, ['stand', 0]); b.fade = 0; } c.f = clamp(Math.floor((t - O) / .95 * 8), 0, 7);
  if (at(O + .35)) for (let k = 0; k < 16; k++) addFx('flit', s.x + rnd(-12, 12), s.z + 2, rnd(30, 110), { dur: rnd(.9, 1.5), vx: rnd(-420, 420), vy: rnd(60, 360), delay: k * .03, r: rnd(0, 6) }); if (at(O + .35)) AU.sfx('batswarm', .8);
  const b = s.b, F = O + 1.25; if (b) { const u = clamp((t - O - .25) / .7, 0, 1), w = ease((t - F) / .75); b.fade = Math.min(1, u * 1.6); b.veil = t < F + .4 ? `rgba(20,4,14,${.9 * (1 - ease((t - O - .7) / 1.0))})` : null; b.x = s.x - 58 * w; b.z = s.z + 8 * w; b.cut = t < F ? ['stand', 0] : w < 1 ? loopCut(b, 'walk') 
    : speaks(t, F + .85, 'vampireBoss') ? loopCut(b, 'talk') : t > F + 3.6 && t < F + 4.5 ? ['summon', Math.min(3, Math.floor((t - F - 3.6) / .13))] : loopCut(b, 'stand'); s.out = w; if (t > O + .9) b.fade = null; }
  if (at(F + .85)) say('vampireBoss', b); if (at(F + 3.9)) { AU.sfx('roar', 1.3, .7); announce('255,40,140'); } if (t > F + 1.5) c.a = Math.max(0, 1 - (t - F - 1.5) / .5); if (at(F + 1.5)) { AU.sfx('smoke'); for (let k = 0; k < 6; k++) addFx('dust', s.x + rnd(-30, 30), s.z, 0, { dur: rnd(.7, 1), scale: rnd(.9, 1.5), alpha: .6, face: k % 2 ? 1 : -1 }); }
}
// THE LABORATORY: a body on the floor. Then the coils let go
function enterFrank(s, dt, at) {
  const t = s.t, Z = [1.0, 1.75, 2.35], U = 3.0, D = 4.5, b = s.b; s.dark = .7 * ease(t / .8) * (1 - ease((t - D) / 1)); if (at(.02)) { const q = sceneBoss(0, ['death', 11]); q.fade = 0; } if (!b) return; b.fade = t < 1 ? ease(t / .8) : null;
  s.zap = 0; Z.forEach((z, i) => { if (at(z)) { AU.sfx('strike', 1.1 - i * .12); AU.sfx('zap', .8); G.white = Math.max(G.white, .16 + .1 * i); cam.shake = Math.max(cam.shake, 8 + 4 * i); addFx('ring', b.x + 70, b.z, 6, { dur: .5, col: '120,190,255', r: 150 + 60 * i }); for (let k = 0; k < 14; k++) addFx('rind', b.x + 70 + rnd(-60, 60), b.z + rnd(-4, 6), rnd(4, 30), { dur: rnd(.3, .7), vx: rnd(-200, 200), vy: rnd(60, 260), s: rnd(1.5, 2.6), col: k % 2 ? '#d8f4ff' : '#6ab0ff' }); } if (t > z && t < z + .34) s.zap = 1 - (t - z) / .34; });
  const tw = Z.some(z => t > z && t < z + .4), u = (t - U) / (D - U); b.cut = t < U ? ['death', tw ? 7 + Math.floor(t * 20) % 3 : 11] : t < D ? ['death', [11, 9, 7, 5, 5, 4, 4, 4, 3, 3, 2, 2, 1, 1, 0][Math.min(14, Math.floor(u * 15))]] : t < D + .8 ? loopCut(b, 'stand') : speaks(t, D + .8, 'frankBoss') ? loopCut(b, 'talk') : t > D + 4.3 && t < D + 5.2 ? ['brace', Math.min(5, Math.floor((t - D - 4.3) / .1))] : loopCut(b, 'stand');
  if (at(U)) AU.sfx('groan', .55); if (at(D - .1)) { AU.sfx('slam', .8); cam.shake = Math.max(cam.shake, 10); for (const d of [-1, 1]) addFx('dust', b.x + d * 34, b.z + 3, 0, { dur: .7, scale: .9, face: d }); } if (at(D + .8)) say('frankBoss', b); if (at(D + 4.35)) { AU.sfx('roar', .7); AU.sfx('groan', .6); announce('120,230,120'); }
}
function zapDraw(x, z, k) {      // lightning out of the ceiling, blue-white, in dots like everything else
  const R1 = v => Math.abs(Math.sin(v * 12.9898) * 43758.5453) % 1, sd = Math.floor(G.clock * 22); ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, z, 260 * k, 70 * k, '110,180,255', .5 * k); lightPool(x, z / 2, 80 * k, z * .6, '110,180,255', .3 * k); ctx.restore();
  for (let j = 0; j < 3; j++) { let X = x + (R1(sd + j * 9) - .5) * 260, y = -6; const n = 13; for (let i = 0; i < n; i++) { const nx = X + (x + (j - 1) * 26 - X) / (n - i) + (R1(sd * 3 + i * 7.1 + j * 31) - .5) * 58 * (i < n - 1 ? 1 : 0), ny = y + (z + 4 - y) / (n - i), q = Math.max(3, Math.ceil(Math.hypot(nx - X, ny - y) / 3)); for (const [w, c] of [[9, `rgba(70,120,255,${.28 * k})`], [5, `rgba(130,196,255,${.8 * k})`], [2, `rgba(244,252,255,${k})`]]) { ctx.fillStyle = c; for (let p = 0; p <= q; p++) ctx.fillRect(Math.round(X + (nx - X) * p / q - w / 2), Math.round(y + (ny - y) * p / q - 1), w, 3); } X = nx; y = ny; } }
}
// THE HARVEST: a pumpkin on a heap of dead branches. Then a light goes on in it
function enterJack(s, dt, at) {
  const t = s.t, E = 1.5, U = 2.9, D = 4.05, b = s.b; s.dark = .6 * ease(t / 1.2) * (1 - ease((t - D) / 1.1)); if (at(.02)) { const q = sceneBoss(0, ['death', 7]); q.fade = 0; } if (at(.5)) AU.sfx('caw', .85); if (at(1.0)) AU.sfx('caw', .7, .6);
  if (!b) return; b.fade = t < 1 ? ease(t / .9) : null; if (at(E)) { AU.sfx('fireSmall', .7); addFx('ring', b.x - 8, b.z, 14, { dur: .5, col: '255,150,40', r: 60 }); } if (at(U - .5)) AU.sfx('creak', 1.1); if (at(U + .2)) { AU.sfx('creak', .8); AU.sfx('bones', .7, .7); }
  const u = t - U; b.cut = t < E ? ['death', 7] : t < U ? ['death', Math.floor(t * 9) % 5 === 0 && t < E + .7 ? 7 : 6] : t < D ? ['death', [6, 5, 5, 4, 4, 3, 3, 2, 1, 0][Math.min(9, Math.floor(u / (D - U) * 10))]] : speaks(t, D + .75, 'jackBoss') ? loopCut(b, 'talk') : t > D + 3.7 && t < D + 4.7 ? ['claws', t < D + 3.8 ? 0 : t < D + 3.92 ? 1 : 2 + Math.floor(t * 8) % 2] : loopCut(b, 'stand');
  if (t > U && t < D) { cam.shake = Math.max(cam.shake, 3); for (let k = 0; k < 2; k++) if (Math.random() < dt * 22) addFx('rind', b.x + rnd(-70, 70), b.z + rnd(-6, 8), rnd(0, 130) * u, { dur: rnd(.6, 1.1), vx: rnd(-90, 90), vy: rnd(60, 220), s: rnd(1.5, 3.5), leaf: true }); if (Math.random() < dt * 9) addFx('dust', b.x + rnd(-60, 60), b.z + 4, 0, { dur: .6, scale: .7, face: Math.random() < .5 ? 1 : -1 }); }
  if (at(D)) { AU.sfx('slam', 1.1); cam.shake = Math.max(cam.shake, 10); addFx('ring', b.x, b.z, 4, { dur: .5, col: '255,150,50', r: 210 }); for (const d of [-1, 1]) addFx('dust', b.x + d * 40, b.z + 3, 0, { dur: .7, scale: 1, face: d }); }
  if (at(D + .75)) say('jackBoss', b); if (at(D + 3.8)) { AU.sfx('unsheathe', .8); AU.sfx('cackle', .6); announce('255,130,30'); }
}
// STAGE 8: there is nobody there. Then the sky opens
function enterGod(s, dt, at) {
  const t = s.t, L = 1.5; if (at(.2)) AU.sfx('thunder', .7, .6);
  if (at(L)) { const b = sceneBoss(0, ['land', 0]); G.white = .5; skyStrike(b.x, b.z + 2, true); for (let k = 0; k < 4; k++) addFx('skybolt', b.x + [-150, 130, -70, 210][k], b.z + [-50, -30, 40, 30][k], 0, { dur: .4, delay: .1 + k * .1, flip: k % 2 }); for (let k = 0; k < 14; k++) fx.push({ kind: 'debris', x: b.x + rnd(-90, 90), z: b.z + rnd(-12, 12), y: 0, vy: rnd(200, 460), t: 0, delay: rnd(0, .1), dur: .9, rot: rnd(0, 6), sc: rnd(.8, 1.7) }); }
  const b = s.b, u = t - L; if (!b) return; b.cut = u < .12 ? ['land', 0] : u < .95 ? ['land', 1] : u < 1.35 ? ['land', 2] : u < 1.52 ? ['land', 3] : speaks(u, 1.7, 'corruptedGod') ? loopCut(b, 'talk') : u > 4.8 && u < 5.3 ? ['fury', u < 5.1 ? 0 : 1] : u >= 5.3 && u < 6.8 ? ['fury', 2 + Math.floor(b.at * 9) % 4] : loopCut(b, 'stand');
  if (u >= 5.3 && u < 6.8) cam.shake = Math.max(cam.shake, 4); if (at(L + 1.7)) { say('corruptedGod', b); cam.shake = Math.max(cam.shake, 8); } if (at(L + 5.3)) { AU.sfx('howl'); announce('255,60,40'); }
}
// (kept for a later stage) the Reaper: the scythe comes first, right across the field. Then the dark behind it takes shape
function enterReaper(s, dt, at) {
  const t = s.t, b = s.b, IN = 1.5, L = 3.35; if (at(.1)) AU.sfx('reaperCall', .7); s.dark = .85 * ease(t / 1.1) * (1 - ease((t - L - .2) / 1)); if (at(IN)) { AU.sfx('scythe', .8); s.scy = { x: cam.x + W + 130, z: s.z, y: 96 }; }
  if (s.scy) { const u = t - IN, q = s.scy; q.hum = (q.hum || 0) - dt; if (q.hum <= 0) { q.hum = .3; AU.sfx('scytheWhirl', .9); } if (u < .95) { q.x = cam.x + W + 130 - (W + 60) * ease(u / .95); q.y = 96 + 70 * Math.sin(u / .95 * Math.PI); } else { const v = ease((u - .95) / (L - IN - .95)); q.x = cam.x + 70 + (s.x - SCY.x - cam.x - 70) * v; q.y = 96 + 84 * Math.sin(v * Math.PI) - 44 * v; } }      // out over the fighter's head and back again
  if (t > .7 && t < L + .3) for (let k = 0; k < 3; k++) if (Math.random() < dt * 46) addFx('smokebit', s.x + rnd(-52, 52), s.z + 2, rnd(0, 150) * clamp((t - .7) / 2, .1, 1), { dur: rnd(.6, 1.2), vx: rnd(-26, 26), vy: rnd(24, 90), s: rnd(8, 20) });
  if (at(2.0)) { const q = sceneBoss(0, ['call', 0]); q.fade = 0; } if (b) { b.fade = ease((t - 2.0) / 1.2); const w = 1 - ease((t - L + .5) / 1); b.veil = w > .03 ? `rgba(8,4,14,${.96 * w})` : null; b.cut = t < L ? loopCut(b, 'call') : speaks(t, L + .75, s.type) ? loopCut(b, 'talk') : t > L + 3.4 && t < L + 4.6 ? t < L + 3.75 ? ['raise', Math.min(5, Math.floor((t - L - 3.4) / .06))] : loopCut(b, 'whirl') : loopCut(b, 'stand'); if (t > L + .8) b.fade = null; }
  if (at(L)) { s.scy = null; AU.sfx('anchorGrab', 1.4); AU.sfx('bladeStab', .7, .6); cam.shake = Math.max(cam.shake, 8); addFx('ring', s.x - SCY.x, s.z, 40, { dur: .5, col: '255,44,60', r: 170 }); }
  if (at(L + .75)) say(s.type, b); if (at(L + 3.6)) { AU.sfx('scythe', .7); AU.sfx('rasp', .9, 1.3); announce('255,44,60'); } if (t > L + 3.75 && t < L + 4.6 && at(L + 4.1)) AU.sfx('scytheWhirl');
}
// STAGE 6: the quay floods, and the sea stands up
function enterDreamer(s, dt, at) {
  const t = s.t, U = 1.5, D = 3.75, b = s.b; if (at(.3)) AU.sfx('tide', .7); s.pool = ease((t - .25) / 1.2) * (1 - ease((t - 7.9) / 1.0)); if (t > .4 && t < U && Math.random() < dt * 40) addFx('drop', s.x + rnd(-140, 140), s.z + rnd(-16, 16), 2, { dur: .5, vx: rnd(-40, 40), vy: rnd(60, 220) }); if (t > .6 && t < U) cam.shake = Math.max(cam.shake, 2 + (t - .6) * 9);
  const wet = (n, w, k0, k1, dl) => { for (let k = 0; k < n; k++) { const q = (k + .5) / n * 2 - 1 + rnd(-.1, .1); addFx('splash', s.x + q * w, s.z + rnd(-14, 26), 0, { dur: rnd(.6, .95), scale: rnd(k0, k1), face: q < 0 ? -1 : 1, delay: rnd(0, dl) }); } };
  s.jet = t < U ? 0 : t < D ? ease((t - U) / .42) : Math.max(0, 1 - Math.pow((t - D) / .5, 1.6)); s.jw = t < U ? 1 : t < D ? .74 + .30 * Math.min(1, (t - U) / .5) + .03 * Math.sin(t * 31) : 1.04 + (t - D) * 1.1; s.ja = t < D ? 1 : clamp(1.15 - (t - D) / .5, 0, 1);
  if (at(U)) { crash(s.x, s.z, 1.2, { col: '120,220,200', wet: true }); AU.sfx('tide', 1.1); AU.sfx('boom', .6); G.white = .22; wet(9, 210, 1.3, 2.4, .1); }
  if (t >= U && t < D + .2) {      // it roars up into the sky and rains down again, splashes on every side
    cam.shake = Math.max(cam.shake, 14); s.wet = (s.wet || 0) - dt; if (s.wet <= 0) { s.wet = .06; wet(1, 190, .9, 1.9, 0); if (Math.random() < .5) addFx('splash', s.x + (Math.random() < .5 ? -1 : 1) * rnd(210, 430), s.z + rnd(-60, 60), 0, { dur: rnd(.4, .6), scale: rnd(.3, .6) }); }
    for (let k = 0; k < 5; k++) { const d = Math.random() < .5 ? -1 : 1; addFx('drop', s.x + d * rnd(80, 150), s.z + rnd(-10, 22), rnd(0, 460) * s.jet, { dur: rnd(.6, 1.2), vx: d * rnd(60, 430), vy: rnd(-20, 330) }); }
  }
  if (at(3.0)) { const q = sceneBoss(0, ['stand', 0]); q.fade = 0; } if (b) { b.fade = ease((t - 3.0) / .6); const w = 1 - ease((t - D) / .8); b.veil = w > .03 ? `rgba(10,46,54,${.92 * w})` : null; b.cut = t < D + .35 ? ['slam', 2] : speaks(t, D + .9, 'abyssBoss') ? loopCut(b, 'talk') : t > D + 3.85 && t < D + 5.0 ? ['range', t < D + 4.0 ? 1 : t < D + 4.12 ? 2 : 3] : loopCut(b, 'stand'); if (t > D + .4) b.fade = null; }
  if (at(D)) { AU.sfx('tide', .85); AU.sfx('boom', .8); cam.shake = 24; for (let k = 0; k < 4; k++) addFx('ring', s.x, s.z, 2, { dur: .9, col: '150,240,220', r: 280 + k * 150, delay: k * .1 }); wet(14, 330, 1.4, 2.9, .3); for (let k = 0; k < 110; k++) addFx('drop', s.x + rnd(-120, 120), s.z + rnd(-10, 20), rnd(40, 430), { dur: rnd(.6, 1.3), vx: rnd(-520, 520), vy: rnd(-40, 300) }); }      // and collapses
  if (at(D + .9)) say('abyssBoss', b); if (at(D + 4.12)) { AU.sfx('roar', .55); announce('70,255,200'); }
}
// STAGE 7: a star falls on Hell, and it was not a star
function enterDrake(s, dt, at) {
  const t = s.t, L = 2.0; if (at(.4)) { AU.sfx('falling', .6); AU.sfx('flames'); }
  if (t > .4 && t < L) { const u = Math.pow((t - .4) / (L - .4), 1.9); s.met = { x: s.x + 520 * (1 - u), y: 700 * (1 - u), k: .55 + .75 * u, a: t }; s.glow = u; cam.shake = Math.max(cam.shake, 9 * u); for (let k = 0; k < 2; k++) addFx('cinder', s.met.x + rnd(-24, 24) + 20, s.z + 2, s.met.y + rnd(0, 60), { dur: rnd(.4, .8), vx: rnd(30, 130), vy: rnd(40, 160) }); } else s.met = null;
  if (at(L)) {
    G.white = .85; s.glow = 1; crash(s.x, s.z, 1.35, { col: '255,130,50', hot: true }); AU.sfx('boom', .55); AU.sfx('thunder', .7); AU.sfx('flames', .7); for (const [dx, r, dl] of [[0, 210, 0], [-90, 120, .08], [95, 130, .12], [10, 150, .2]]) addFx('blast', s.x + dx, s.z + 3, 20, { dur: .9, r, fire: true, delay: dl });
    for (let k = 0; k < 90; k++) addFx('cinder', s.x + rnd(-60, 60), s.z + rnd(-14, 20), rnd(0, 90), { dur: rnd(.7, 1.9), vx: rnd(-420, 420), vy: rnd(40, 420), delay: rnd(0, .15) }); const b = sceneBoss(0, ['jump', 5]); b.fade = 0; b.veil = 'rgba(12,4,6,1)';
  }
  const b = s.b, u = t - L; if (b) {      // first only a black shape and two eyes in the fire
    s.glow = Math.max(0, 1 - u / 3.2); if (u < 2.2) { cam.shake = Math.max(cam.shake, 7 * (1 - u / 2.2)); if (Math.random() < dt * 40) addFx('cinder', b.x + rnd(-165, 165), b.z + rnd(-12, 18), rnd(0, 20), { dur: rnd(.7, 1.4), vx: rnd(-40, 40), vy: rnd(90, 260) }); s.fire = Math.max(0, 1 - ease((u - .9) / 1.4)) * ease(u / .25); }
    b.fade = u < .8 ? ease((u - .2) / .5) : null; const w = 1 - ease((u - .9) / 1.0); b.veil = w > .03 ? `rgba(20,4,4,${w * .94})` : null; b.cut = u < 1.25 ? ['jump', 5] : u < 1.7 ? ['jump', 6] : u < 3.3 ? ['roar', u < 1.95 ? 0 : u < 2.1 ? 1 : 2 + Math.floor(u * 11) % 2] : speaks(u, 3.4, 'dragonBoss') ? loopCut(b, 'talk') : u > 6.1 && u < 6.9 ? ['roar', u < 6.2 ? 1 : 2 + Math.floor(u * 11) % 2] : loopCut(b, 'stand');
    if (u > 2.1 && u < 3.3 || u > 6.2 && u < 6.9) cam.shake = Math.max(cam.shake, 6); if (at(L + 2.0)) { AU.sfx('drake'); AU.sfx('giant', .6); for (let k = 0; k < 2; k++) addFx('ring', b.x, b.z, 60, { dur: .7, col: '255,110,40', r: 260 + k * 150, delay: k * .14 }); } if (at(L + 3.4)) { say('dragonBoss', b); cam.shake = Math.max(cam.shake, 7); } if (at(L + 6.2)) announce('255,110,40');
  }
}
// what stands on the stage besides the two of them; everything takes part in the depth order
function sceneItems(items) {
  const s = SC, x = s.x - cam.x, z = s.z; if (s.sh > 0) items.push({ z: -1, f: () => { ctx.fillStyle = `rgba(0,0,0,${.15 + .45 * s.sh})`; ctx.beginPath(); ctx.ellipse(x, z, 20 + 64 * s.sh, 6 + 18 * s.sh, 0, 0, 7); ctx.fill(); } });
  monSceneItems(items, s, x, z); if (s.zap > 0) items.push({ z: z + 2, f: () => zapDraw(x + 70, z, s.zap) }); if (s.pool > 0) items.push({ z: -1, f: () => poolDraw(x, z, s.pool) }); if (s.scy) items.push({ z: 1e7, f: () => scytheDraw({ x: s.scy.x, z: s.scy.z, y: s.scy.y, t: s.t, c: -1 }) });
  if (s.glow > 0) items.push({ z: -1, f: () => { ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, z, 90 + 330 * s.glow, 30 + 90 * s.glow, '255,96,24', .55 * s.glow); ctx.restore(); } });
  if (s.beam > 0) { items.push({ z: -1, f: () => { ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, z, 60 + 300 * s.beam, 16 + 80 * s.beam, '255,206,90', .6); ctx.restore(); } }); items.push({ z: z - 2, f: () => beamDraw(x, z, s.beam, .9) }); items.push({ z: z + 3, f: () => beamDraw(x, z, s.beam, .42) }); }
  if (s.man && !s.man.gone) items.push({ z, f: () => { const m = s.man, X = m.x - cam.x + (m.jx || 0); shadow(m.x, z, 20 * (m.sc || 1)); drawSpr(m.spr, m.an, m.fi || 0, X, z, true, m.sc ? { scale: PX * m.sc } : undefined); } });
  if (s.box && s.box.a > 0) { const c = s.box; items.push({ z: z - 3, f: () => { if (c.y < 60) shadow(s.x, z, 40); if (s.t > 2.6) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, z - 100, 150, 150, '255,20,60', .34 * c.a * clamp(s.t - 2.6, 0, 1)); ctx.restore(); } drawSpr('blackcoffin', 'fx', c.f, x, z - c.y, false, { rot: c.rot, alpha: c.a }); } }); if (c.f > 1 && (s.out || 0) < .5) items.push({ z: z + 2, f: () => drawSpr('blackcoffin', 'front', c.f, x, z - c.y, false, { alpha: c.a }) }); }
  if (s.jet > 0) { const a = s.ja; items.push({ z: z - 3, f: () => { torrentDraw(x - 8, z - 6, s.jet * .97, s.jw * 1.22, .62 * a, 620, 2); torrentDraw(x, z, s.jet, s.jw, a, 1150, 0); } }); items.push({ z: z + 4, f: () => torrentDraw(x + 10, z + 6, s.jet * .94, s.jw * .74, .52 * a, 1500, 4) }); items.push({ z: 1e8, f: () => sprayDraw(x, z, Math.min(1, s.jet) * a) }); }
  if (s.met) items.push({ z: z + 4, f: () => { const m = s.met, X = m.x - cam.x, Y = z - m.y - 30; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(X, Y, 190 * m.k, 190 * m.k, '255,110,30', .5); ctx.restore(); drawSpr('fireball_big', 'fly', frameAt('fireball_big', 'fly', m.a), X + 6, Y - 10, true, { scale: PX * 2.5 * m.k, rot: -.93 }); drawSpr('meteor', 'fx', frameAt('meteor', 'fx', m.a), X, Y, false, { scale: PX * m.k }); } });
  if (s.fire > 0) for (let k = 0; k < 13; k++) { const dx = (k - 6) * 27, dz = (k * 7) % 5 - 2; items.push({ z: z + (k % 2 ? 6 : -4), f: () => drawSpr('flame', 'fx', loopFx('flame', G.clock, k), x + dx, z + (k % 2 ? 8 : -4) + dz, k % 3 === 0, { scale: PX * s.fire * (2.7 - Math.abs(k - 6) * .22), alpha: .95 }) }); }
}
// a shaft of sunlight: nothing but light, so whatever stands in it or behind it shows through. w = width, al = strength
function sunDraw(x, z, w, al, t) {
  if (w < 1 || al <= 0) return; ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (const [q, c, a] of [[1.9, '255,140,36', .10], [1.15, '255,170,56', .15], [.74, '255,204,96', .17], [.4, '255,232,160', .16], [.13, '255,252,232', .10]]) {      // soft at the edges, warmer towards the outside
    const h = w * q / 2, g = ctx.createLinearGradient(x - h, 0, x + h, 0); for (const [o, k] of [[0, 0], [.22, .34], [.5, 1], [.78, .34], [1, 0]]) g.addColorStop(o, `rgba(${c},${a * al * k * 1.5})`); ctx.fillStyle = g; ctx.fillRect(Math.round(x - h), 0, Math.ceil(h * 2), Math.round(z)); ctx.beginPath(); ctx.ellipse(x, z, h, h * .27, 0, 0, Math.PI); ctx.fill();
  }
  for (let k = 0; k < 11; k++) {      // rays sliding through it
    const u = Math.sin(k * 2.4 + t * (.7 + k % 3 * .35)), X = Math.round(x + u * w * .44), W_ = 2 + k * 5 % 7, a = al * (.05 + .13 * (.5 + .5 * Math.sin(t * 5 + k * 1.9))) * (1 - u * u * .6), g = ctx.createLinearGradient(0, 0, 0, z); g.addColorStop(0, `rgba(255,240,190,${a * .4})`); g.addColorStop(.55, `rgba(255,240,190,${a})`); g.addColorStop(1, 'rgba(255,240,190,0)'); ctx.fillStyle = g; ctx.fillRect(X, 0, W_, z);
  }
  for (let k = 0; k < Math.round(w / 5); k++) {      // glittering dust on its way up
    const q = (t * (.22 + k % 4 * .09) + k * .377) % 1, X = x + Math.sin(k * 5.1 + t * .8) * w * .46, y = z - q * z * .9, a = al * .8 * Math.sin(q * Math.PI) * (.5 + .5 * Math.sin(t * 9 + k * 3)); ctx.fillStyle = `rgba(255,246,206,${Math.max(0, a)})`; ctx.fillRect(Math.round(X), Math.round(y), k % 3 ? 2 : 3, k % 3 ? 2 : 3);
  }
  lightPool(x, z, w * .95, w * .25, '255,214,110', .5 * al); lightPool(x, z, w * .45, w * .12, '255,250,220', .5 * al); ctx.restore();
}
const beamDraw = (x, z, k, al) => sunDraw(x, z, 230 * k, al * 1.15, SC.t);
function poolDraw(x, z, k) {      // black water spreading over the asphalt, with rings running out of the middle
  const rx = 250 * k, ry = 62 * k; ctx.save(); ctx.fillStyle = 'rgba(8,30,38,.82)'; ctx.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * Math.PI * 2, r = 1 + .06 * Math.sin(a * 5 + SC.t * 2) + .05 * Math.sin(a * 9 - SC.t * 3); ctx.lineTo(x + Math.cos(a) * rx * r, z + Math.sin(a) * ry * r); } ctx.fill(); ctx.strokeStyle = 'rgba(104,184,170,.55)'; ctx.lineWidth = 2; ctx.stroke();
  for (let i = 0; i < 4; i++) { const u = (SC.t * .8 + i / 4) % 1; ctx.strokeStyle = `rgba(160,236,220,${.5 * (1 - u)})`; ctx.beginPath(); ctx.ellipse(x, z, rx * .9 * u, ry * .9 * u, 0, 0, 7); ctx.stroke(); } ctx.restore();
}
// the sea stands up: one repeating length of water (sprite `torrent`) raced upwards slice by slice, all the way out of the picture. h = how far up it has got (0..1), w = width, sp = speed
let seaTile = null;
function torrentDraw(x, z, h, w, al, sp, ph) {
  const q = SP.torrent; if (!seaTile) { if (!ART.src(q.a)) return; seaTile = document.createElement('canvas'); seaTile.width = q.w; seaTile.height = q.h; paintFrame(seaTile, 'torrent', 'fx', 0); }
  const t = SC.t, S_ = 12, foot = Math.round(z + 8), top = foot - h * (foot + 70); ctx.save(); ctx.globalAlpha = al;
  for (let y = foot; y > top; y -= S_) {
    const up = foot - y, cap = h < 1 ? Math.sqrt(clamp((y - top) / 90, 0, 1)) : 1, W_ = Math.round(300 * w * cap * (1 + .5 * Math.exp(-up / 40)) * (1 + .05 * Math.sin(up * .026 - t * 13 + ph))), X = Math.round(x + (Math.sin(up * .014 - t * 8 + ph) * 9 + Math.sin(up * .037 - t * 14) * 4) * Math.min(1, up / 60) - W_ / 2);
    const sy = Math.min(q.h - S_, Math.floor((((y + t * sp + ph * 40) % q.h) + q.h) % q.h)); ctx.drawImage(seaTile, 0, sy, q.w, S_, X, y - S_, W_, S_);
  } ctx.restore();
}
function sprayDraw(x, z, k) {      // mist round its foot and the rain that comes down again all over the street
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, z - 30, 330 * k, 120 * k, '120,214,200', .30 * k); lightPool(x, z - 210, 250 * k, 300 * k, '90,190,180', .16 * k); ctx.restore();
  for (let i = 0; i < 90 * k; i++) { const sp = 620 + i % 5 * 110, y = (i * 97.3 + SC.t * sp) % (H + 60) - 40, X = (i * 211.7 + i * i % 173) % (W + 80) - 40 + (y - 200) * .06; ctx.fillStyle = i % 3 ? 'rgba(150,214,204,.42)' : 'rgba(226,248,240,.62)'; ctx.fillRect(Math.round(X), Math.round(y), i % 4 ? 2 : 3, 9 + i % 5 * 4); }
}
function updSupplies(dt) {      // nobody but the boss, so ammo and hearts fall from the sky instead
  const s = S().supplies || G0.bossSupplies; if (!s || !R || R.clearT > 0) return; R.supT -= dt; if (R.supT > 0) return; R.supT = s.every * (duo() ? G0.coop.supplies : 1); const x = rnd(cam.x + 120, cam.x + W - 120), z = rnd(ZMIN + 10, ZMAX - 10); addFx('poof', x, z, 10, { dur: .4 }); drops.push({ kind: Math.random() < s.heart * DF().hearts ? 'heart' : someUp().c.ammoDrop || 'ammo', x, z, t: 0, life: G0.drops.lifetime });
}
function enterIntro() { G.state = 'intro'; G.t = 0; G.fadeA = 1; AU.music(stageIdx, false); AU.sfx('stage'); }
// Who comes in this wave, and in which order. `waves` of the stage says how many of every hundred are of which kind: the numbers are always the same, only the order is drawn, and the first few are the simplest ones
function dealWave(n) {
  const w = (S().waves || [])[round]; if (!w) return null; const K = Object.keys(w), sum = K.reduce((a, k) => a + w[k], 0), L = [], easy = []; let left = n; for (const k of K.slice(1)) { const c = Math.min(left, Math.max(1, Math.round(n * w[k] / sum))); left -= c; for (let i = 0; i < c; i++) L.push(k); }
  for (let i = 0; i < left; i++) (easy.length < 3 ? easy : L).push(K[0]); return easy.concat(shuffle(L));
}
function nextUp() {      // the next one out of the bag. Of those who help the others there is never more than one at a time: he waits until the last one is gone
  const L = R.bag, busy = k => B.enemies[k].solo && enemies.some(e => e.type === k && !e.dead); let i = L.findIndex(k => !busy(k)); if (i < 0) return pick(S().minions); return L.splice(i, 1)[0];
}
function startRound() {
  R = { quota: S().enemiesPerRound[round], bag: dealWave(S().enemiesPerRound[round]), spawned: 0, spawnT: .8, boss: false, bossSpawned: false, clearT: 0 };
  G.state = 'fight'; G.t = 0; setBanner('Wave ' + (round + 1), '', 1.6); AU.sfx('wave');
}
function updSpawner(dt) {
  if (R.boss) return updSupplies(dt);
  const st = S();
  R.spawnT -= dt;
  if (R.spawnT <= 0 && R.spawned < R.quota) {
    const r = Math.random(), L = Math.random() < .5;
    const type = R.bag && R.bag.length ? nextUp() : r < st.rareChance ? pick(st.rares) : r < st.rareChance + st.uncommonChance ? pick(st.uncommon) : pick(st.minions);
    spawnEnemy(type, L ? cam.x - 50 : cam.x + W + 50, rnd(ZMIN, ZMAX), {}); R.spawned++; let n = 1;
    for (const g = B.enemies[type].group || 1; n < g && R.spawned < R.quota && R.bag; n++) { const i = R.bag.indexOf(type); if (i < 0) break; R.bag.splice(i, 1); const l = n % 2 ? !L : L; spawnEnemy(type, l ? cam.x - 50 - 46 * n : cam.x + W + 50 + 46 * n, rnd(ZMIN, ZMAX), {}); R.spawned++; }      // (some come in a small group, from both sides)
    R.spawnT = st.spawnInterval * n * rnd(.85, 1.15);
  }
}
// ------------------------------------------------------------------ v11: perks (see balance.js `perks` / `perkNums`)
const grounded = e => !e.dead && e.spawnT <= 0 && !e.air && !e.isBat && !e.flyer;
// the world-side of every major perk; runs every frame the fight is live
function updPerks(dt) {
  if (!P || P.hp <= 0 || G.state === 'dying') return;
  const N = PN(), bk = P.i ? 'emberCd2' : 'emberCd';
  if (hasPerk('shroud') && P.state !== 'down' && P.y < 20 && (P.moving || P.act && P.act.type === 'dash')) for (const e of enemies) {      // Shinigami's Shroud: whoever he walks through
    if (e.dead || e.spawnT > 0 || e.air || e.cut || e.flyer || e.isBat || e.y > 30 || (e.shr || 0) > G.clock || Math.abs(e.x - P.x) > (P.w + e.w) * .36 || Math.abs(e.z - P.z) > 16) continue; e.shr = G.clock + N.shroud.again; e.slowT = Math.max(e.slowT || 0, N.shroud.time); hurtEnemy(e, N.shroud.damage * might(), { quiet: true, noKb: true, col: '#b9a2ff' }); AU.sfx('shroud'); for (let k = 0; k < 8; k++) addFx('smokebit', e.x + rnd(-14, 14), e.z + 2, e.y + rnd(6, e.h * .9), { dur: rnd(.4, .8), vx: rnd(-40, 40), vy: rnd(10, 70), s: rnd(4, 9) });
  }
  if (hasPerk('gravebell') && !G.vs) updBell(dt); if (hasPerk('hex') && !G.vs) updHex(dt); if (hasPerk('monhand') && !G.vs) updFriendHand(dt); else P.fh = null;
  if (hasPerk('hammer')) updHammer(dt); if (P.krk || hasPerk('kraken')) updKraken(dt); if (hasPerk('helper') && !P.out) updHelper(dt); else P.hj = null; if (P.dec) { if ((P.dec.age += dt) >= PN().decoy.time) endDecoy(); } else if (P.decWait > 0) P.decWait -= dt; if (P.skinUsed > 0 && (P.skinT += dt) >= PN().magicskin.wait) { P.skinUsed = 0; AU.sfx('ready', 1.5, .4); addFx('ring', P.x, P.z, 40, { dur: .4, col: '130,200,255', r: 60 }); } if (P.anc) updAnc(dt); if (sk('unmoored')) { if (!P.fanc) P.fanc = [{ own: true, i: 2, ph: 'idle', t: 0, cd: 1, x: P.x, y: P.y + 60, z: P.z, e: null }]; updAnc(dt, true); }
  if (hasPerk('drake')) updDrake(dt); else P.dk = null;
  const rg = ((hasPerk('heal') ? P.maxHp * N.heal.pct * cureK() : 0) + P.up.regen + (P.boon === 'hp' ? MT.boons.hp.amount : 0)) * healK();      // Coat of Cure and Vitality
  if (rg > 0) { P.hp = Math.min(P.maxHp, P.hp + rg * dt); P.healT += dt; const gap = Math.max(1, 2 / rg); if (P.healT >= gap) { P.healT = 0; if (P.hp < P.maxHp - .5) addText(P.x, P.z, 70, '+' + Math.round(rg * gap), '#6f6'); } }
  gain((regenOf(P) + skN('clear', 'regen')) * dt);      // some energy comes back by itself, always
  if (P.boon === 'energy') gain(MT.boons.energy.amount * dt);
  if (hasPerk('celestial') && (P.buff <= 0 || P.id === 'jerome')) gain(N.celestial.regen * dt);
  if (hasPerk('flameA')) {
    P.faT = (P.faT || 0) - dt;
    if (P.faT <= 0) { P.faT = N.flameA.tick; const d = N.flameA.dps * N.flameA.tick * might(); for (const e of enemies) if (!e.dead && e.spawnT <= 0 && !e.air && Math.abs(e.x - P.x) < N.flameA.radius + e.w * .3 && Math.abs(e.z - P.z) < N.flameA.depth) { hurtEnemy(e, d, { quiet: true, noKb: true, col: '#ff9a3a' }); ignite(e, 1, 0, 'aura'); } }
  }
  if (hasPerk('flame')) {
    const F = N.flame;
    if (P.y === 0 && P.state !== 'down') { if (P.lastEx == null) { P.lastEx = P.x; P.lastEz = P.z; } if (Math.hypot(P.x - P.lastEx, (P.z - P.lastEz) * 1.4) >= F.dropEvery) { P.lastEx = P.x; P.lastEz = P.z; embers.push({ x: P.x - P.face * 4, z: P.z + 2, t: 0, life: F.life, s: Math.random() * 9 }); if (embers.length > F.maxEmbers) embers.shift(); } }
    for (const e of enemies) { if (e.dead || e.spawnT > 0 || e.air || e.flyer || (e[bk] || 0) > G.clock) continue; if (embers.some(m => Math.abs(e.x - m.x) < F.radius + e.w * .3 && Math.abs(e.z - m.z) < F.depth + 4)) { e[bk] = G.clock + F.tick; ignite(e, 1, 0, 'aura'); } }
  }
  for (const m of embers) m.t += dt; embers = embers.filter(m => m.t < m.life);
}
// ---- the three relics that hover behind the fighter's head. relicFlash lights one up when it does its work
const RELICS = [['necro', '176,84,255'], ['ankh', '255,214,84'], ['spirit', '96,176,255']];
function relicFlash(id) { P.relic[id] = G.clock; }
// Necronomicon: the enemy itself gets up again, on your side this time, and does exactly what it did when it was alive: it runs the very same enemy code, with another enemy standing in as the player
function raiseGhost(e, thr) {      // thr = Jracula's Vampire Thrall: red instead of purple, and counted by itself
  const as_ = e.d.risenAs || e.type, N = PN().necro, Q = thr ? B.skillOf.vthrall : N, d = B.enemies[as_],      // (somebody without a blow of his own comes back as one of his neighbours)
    a = spawnEnemy(as_, e.x, e.z, {}), mine = allies.filter(q => q.thr === !!thr); enemies.pop(); if (mine.length >= Q.max) allies.splice(allies.indexOf(mine[0]), 1); if (!thr) relicFlash('necro'); else for (let k = 0; k < 12; k++) addFx('gore', e.x + rnd(-14, 14), e.z + 2, rnd(4, 60), { dur: rnd(.35, .7), vx: rnd(-60, 60), vy: rnd(40, 190), s: 3 }); AU.sfx('raise'); Object.assign(a, { thr: !!thr, life: Q.life, blow: Q.damage, rgb: thr ? '232,40,62' : '150,80,255', hurtCol: thr ? '#ff7a86' : '#c99bff' });
  a.d = Object.assign({}, d, { speed: Math.max(N.minSpeed, d.speed * N.speedMult) }); if (a.sw) a.sw = Object.assign({}, a.sw, { windup: a.sw.windup * N.windupMult, cooldown: a.sw.cooldown * N.cooldownMult }); if (a.sw) a.d.swing = a.sw;
  a.ab.forEach((q, i) => { q.a = Object.assign({}, q.a, { interval: [].concat(q.a.interval).map(v => v * (q.a.type === 'lob' || q.a.type === 'shoot' ? N.shotCooldownMult : N.cooldownMult)), windup: q.a.windup * N.windupMult }); if (q.a.type === 'dash') q.a.range = [120, q.a.range[1]]; q.cd = .1 + i * .3; });      // (a dash from arm's length would carry it straight past)
  Object.assign(a, { risen: true, age: -.45, zDelay: 0, zSpd: 1, offx: 0, inView: true, face: P.face, y: 0, foe: null, look: 0 }); if (a.flyer) { a.y = 40; a.nextDive = .3; a.orb = 90; }
  allies.push(a); addFx('ring', e.x, e.z, 4, { dur: .6, col: thr ? '232,40,62' : '176,84,255', r: 90 });
}
function risenHit(a, o) {      // one of its blows has landed: it hurts whoever it was meant for, and anyone standing right next to them
  const foe = a.foe, at = foe && !foe.dead ? foe : a; if (o && o.soft) { if (foe && !foe.dead) hurtEnemy(foe, a.blow * .5 * might(), { srcX: a.x, noKb: true, col: a.hurtCol, snd: 'fizz', pet: true }); return; }
  for (const e of enemies) if (!e.dead && !(e.spawnT > 0) && !e.air && !e.cut && (e === foe || Math.abs(e.x - at.x) < 44 && Math.abs(e.z - at.z) < 22 && Math.abs(e.y - at.y) < 60)) hurtEnemy(e, a.blow * might(), { srcX: a.x, kb: 120, col: a.hurtCol, snd: 'fizz', pet: true });
}
function risenShot(s) {      // its arrows, rocks, spells and bandages fly at your enemies
  for (const e of enemies) {
    if (e.dead || e.spawnT > 0 || e.air || e.cut || Math.abs(e.x - s.x) > e.w / 2 + 8 || Math.abs(e.z - s.z) > 18 || s.y < e.y - 6 || s.y > e.y + e.h + 6) continue;
    s.life = 0; const w = s.owner && s.owner.blow ? s.owner : { blow: PN().necro.damage, hurtCol: '#c99bff' }; hurtEnemy(e, w.blow * might(), { srcX: s.x - sgn(s.vx) * 30, kb: 120, col: w.hurtCol, snd: { rock: 'rockHit', arrow: 'thunk', fire: 'burn' }[s.kind] || 'fizz', pet: true });
    if (s.kind === 'bandage' && !e.dead && !e.boss && !e.flyer) { AU.sfx('grab'); const dx = s.owner.x - e.x; e.kx = sgn(dx) * Math.max(0, Math.abs(dx) - 46) / .16; e.stun = Math.max(e.stun, .7); } return;
  }
}
function updAllies(dt) {
  for (const a of allies) {
    a.age += dt; if (!a.thr && Math.random() < 9 * dt) addFx('wisp', a.x + rnd(-16, 16), a.z + 1, a.y + rnd(6, a.h * .8), { dur: .6 }); if (a.age < 0) { a.at += dt; continue; }
    const ok = e => e && !e.dead && !(e.spawnT > 0) && !e.air && !e.cut, free = a.flyer ? a.fs === 'hover' : a.state === 'move';
    if (!ok(a.foe) && a.state === 'latch') { a.state = 'move'; a.y = 0; }
    if (free && ((a.look -= dt) <= 0 || !ok(a.foe))) { let bd = 1e9; const near = a.d.swing || a.flyer; a.look = .4; a.foe = null; for (const e of enemies) { if (!ok(e)) continue; const q = Math.abs(e.x - a.x) + Math.abs(e.z - a.z) * 1.4 + (e.flyer && near ? 160 : 0); if (q < bd) { bd = q; a.foe = e; } } }
    const f = a.foe, T = a.mark || (a.mark = { face: 1, inv: 0, hp: 1, latch: null, pull: null }), reach = f && f.y > 20 && !a.flyer && !!a.d.swing;      // a melee fighter floats up to a flying enemy: it is a spirit now
    if (f) Object.assign(T, { x: f.x, z: f.z, w: f.w, h: f.h, face: f.face, state: 'idle', y: reach && Math.abs(a.y - f.y) < 36 ? 0 : f.y, up_: reach ? 0 : f.y }); else Object.assign(T, { x: P.x - P.face * 66, z: clamp(P.z + 8, ZMIN, ZMAX), y: 0, w: P.w, h: P.h, face: P.face, state: 'down' });      // nobody left: it keeps close to the fighter
    if (!a.flyer && a.state !== 'leap' && a.state !== 'latch') a.y += clamp((reach ? f.y : 0) - a.y, -200 * dt, 200 * dt);
    const n = eshots.length, wt = a.state; standIn(T, real => { T.fake = () => standIn(real, () => risenHit(a, { soft: wt === 'latch' })); updEnemy(a, dt); });
    for (let k = n; k < eshots.length; k++) { eshots[k].risen = true; eshots[k].by = me; } if (a.flyer) a.nextDive = Math.min(a.nextDive, .45); if (a.rt > .3) a.rt = .3; a.kx = 0; a.x = clamp(a.x, cam.x + 24, cam.x + W - 24);
  }
  allies = allies.filter(a => a.age < a.life);
  for (const p of phantoms) p.t += dt; phantoms = phantoms.filter(p => p.t < p.dur);
}
function allyDraw(a) {
  const u = clamp((a.age + .45) / .45, 0, 1), fade = Math.min(u, clamp((a.life - a.age) / .6, 0, 1)), [an, f] = enemyFrame(a), sp = a.d.sprite;
  const x = a.x - cam.x, y = a.z - a.y - (a.flyer ? 0 : 5 + 2 * Math.sin(a.at * 4)) + (1 - u) * 34 - (sp === 'bat' ? a.h / 2 : 0), o = { tint: a.thr ? 'rgba(214,30,52,.42)' : 'rgba(158,96,255,.5)', alpha: (a.thr ? .92 : .8) * fade };
  ctx.fillStyle = `rgba(${a.rgb},${.22 * fade})`; ctx.beginPath(); ctx.ellipse(x, a.z, 26, 8, 0, 0, 7); ctx.fill(); drawSpr(sp, an, f, x - a.face * 7, y + 1, a.face < 0, { tint: a.thr ? 'rgba(190,16,40,.9)' : 'rgba(110,50,230,.9)', alpha: .26 * fade }); drawSpr(sp, an, f, x, y, a.face < 0, o);
}
// Holy Ankh: every 4th enemy struck by the fighter's own hand bursts with light. The burst is not a direct hit, so it can never start another one
function ankhHit(e) {
  const N = PN().ankh; if (++P.ankhN < N.every) return; P.ankhN = 0; relicFlash('ankh'); AU.sfx('holy');
  const x = e.x, z = e.z, y = e.y + e.h * .5; addFx('holyburst', x, z + 2, y, { dur: .42, scale: N.radius / 90 * .86 }); addFx('ring', x, z, 4, { dur: .45, col: '255,214,84', r: N.radius * 1.25 });
  for (const o of enemies) if (!o.dead && Math.abs(o.x - x) < N.radius + o.w * .3 && Math.abs(o.z - z) < N.depth && Math.abs(o.y - e.y) < 90) hurtEnemy(o, N.damage * might(), { srcX: x, kb: N.knockback, col: '#ffe27a', noSpark: true, snd: 'burn', noKb: o === e });
}
// Spirit Guardian: a ghost of the fighter steps out in front and strikes the last blow of the combo again
function callSpirit(dmg, x1, b, depth, F, hc) {
  const N = PN().spirit, dur = .5, u0 = .26, at = (hc.hitAt - u0) / (1 - u0) * dur, x = clamp(P.x + P.face * N.ahead, cam.x + 20, cam.x + W - 20), sw = jonesSword(); relicFlash('spirit'); AU.sfx('spirit');
  phantoms.push({ id: lookOf(), an: 'melee' + chainOf().hits.length + (sw ? '_sw' : isWW() ? '_ww' : ''), x, z: P.z, face: P.face, t: 0, dur, u0 });
  const x0 = Math.min(b[0], -30);      // it also catches whoever stands between the two of you
  zones.push({ x: x + P.face * (x0 + x1) / 2, z: P.z, y0: F && F.flat ? b[2] - 6 : 0, y1: F && F.flat ? b[3] + 8 : G0.groundReach, hw: (x1 - x0) / 2, hd: depth, t: .12, delay: at, dmg: dmg * N.damageMult, hit: new Set(), charge: false, kb: 170 * hc.kb, stun: N.stun, snd: 'fizz', col: '#8fd0ff' });
}
function phantomDraw(p) {
  const n = SP[p.id].anims[p.an].frames, q = p.t / p.dur, f = Math.min(n - 1, Math.floor((p.u0 + (1 - p.u0) * q) * n)), al = Math.min(1, q / .12) * clamp((1 - q) / .3, 0, 1), x = p.x - cam.x;
  ctx.fillStyle = `rgba(80,150,255,${.2 * al})`; ctx.beginPath(); ctx.ellipse(x, p.z, 28, 8, 0, 0, 7); ctx.fill(); drawSpr(p.id, p.an, f, x - p.face * 8, p.z, p.face < 0, { tint: 'rgba(60,120,255,.9)', alpha: .3 * al }); drawSpr(p.id, p.an, f, x, p.z, p.face < 0, { tint: 'rgba(110,190,255,.6)', alpha: .8 * al });
}
function relicDraw() {      // they trail a little behind his movements and swing round when he turns
  const own = RELICS.filter(q => hasPerk(q[0])); if (!own.length) return; const S_ = [[[38, .98]], [[48, .76], [38, 1.22]], [[48, .64], [50, 1.08], [22, 1.44]]][own.length - 1], dt = clamp(G.clock - (P.relT || 0), 0, .1); P.relT = G.clock;
  own.forEach(([id, col], i) => {
    const R_ = P.relic, key = id + 'P', tx = P.x - P.face * S_[i][0], ty = P.y + (P.state === 'down' ? 60 : P.h * S_[i][1]); let p = R_[key]; if (!p || Math.abs(p.x - tx) > 420) p = R_[key] = { x: tx, y: ty }; const k = 1 - Math.exp(-dt * 11); p.x += (tx - p.x) * k; p.y += (ty - p.y) * k;
    const x = p.x - cam.x, y = P.z - p.y + 3 * Math.sin(G.clock * 2.6 + i * 2), u = (G.clock - (R_[id] == null ? -9 : R_[id])) / .7, lit = u < 1;
    glow(x, y, lit ? 26 + 26 * (1 - u) : 19, col, lit ? .3 + .6 * (1 - u) : .16 + .04 * Math.sin(G.clock * 3 + i)); if (lit) pxRing(x, y, 14 + 34 * u, 14 + 34 * u, 3, col, .9 * (1 - u));
    drawSpr('relics', lit ? id + '_lit' : id, lit ? Math.min(4, Math.floor(u * 5)) : frameAt('relics', id, G.clock + i * .4), x, y, P.face < 0);
  });
}
const wingOf = () => hasPerk('demon') ? 'demon' : hasPerk('angel') ? 'angel' : hasPerk('celestial') ? 'celestial' : null, WINGC = { demon: '255,70,40', angel: '255,236,170', celestial: '150,205,255' };
function airJump() {   // the jump in mid-air: a somersault, or one great beat of the wings for whoever has a pair. Juno has one of her own, Feather Boots give everybody one more. Theirs comes with a puff of air that blows away whoever is underneath. Skyward: one more for John after every blow that hits up there
  const N = PN().boots, sky = P.skyJ, cloud = !sky && hasPerk('boots') && !P.jumps, wing = wingOf(), up = P.c.jumpVelocity * (isWW() ? P.c.special.jumpMult : 1); P.skyJ = P.star = false; P.jumps = (P.jumps || 0) + (sky ? 0 : 1); P.vy = up * (sky ? .9 : cloud ? N.jumpMult : wing && !P.c.doubleJump ? PN().wings.jumpMult : P.c.doubleJump); AU.sfx('jump', 1 + .15 * P.jumps, .6); if (!wing) P.flipT = FLIP; else { P.flipT = 0; P.flapT = PN().wings.flap; AU.sfx('wingbeat'); AU.sfx('cloak', .7, .7); addFx('ring', P.x, P.z, P.y, { dur: .34, col: WINGC[wing], r: 64 }); for (let k = 0; k < 12; k++) addFx('boonmote', P.x - P.face * rnd(-6, 40) + rnd(-26, 26), P.z - 1, P.y + rnd(20, 80), { dur: rnd(.3, .7), vx: rnd(-90, 90), vy: rnd(-190, -40), col: WINGC[wing] }); }
  if (P.jumps > 1) P.vy = Math.min(P.vy, Math.sqrt(2 * G0.gravity * Math.max(26, P.z - P.h + 12 - P.y)));      // a third jump never carries her out of the picture
  if (!cloud) { addFx('puff', P.x, P.z + 1, P.y, { dur: .3 }); return; }
  addFx('cloud', P.x, P.z, P.y, { dur: .55 }); addFx('ring', P.x, P.z, 2, { dur: .4, col: '226,238,255', r: N.pushRadius * 1.5 });
  for (const e of enemies) if (grounded(e) && !e.boss && Math.abs(e.x - P.x) < N.pushRadius + e.w * .3 && Math.abs(e.z - P.z) < N.pushDepth && e.state !== 'latch') { e.stun = Math.max(e.stun || 0, N.stun); e.kx = (sgn(e.x - P.x) || P.face) * N.push; for (const d of [-1, 1]) addFx('puff', e.x + d * 12, e.z + 1, 4, { dur: .3 }); }
}
// ------------------------------------------------------------------ BABY DRAKE: a tiny red dragon that flaps along behind his head and spits a fireball whenever he uses his ranged attack
const HOVER = 55;      // how high it flies: low enough that a straight shot also meets a hellhound. It goes up with him when he jumps
function updDrake(dt) {
  const tx = P.x - P.face * 40; let d = P.dk; if (!d || Math.abs(d.x - tx) > 420) d = P.dk = { x: tx, y: 0, z: P.z, face: P.face, t: Math.random(), spit: 9, cd: 0 };
  d.t += dt; d.spit += dt; d.cd -= dt; d.x += (tx - d.x) * Math.min(1, 7 * dt); d.y = P.y + HOVER; d.z = P.z; if (d.spit > .3) d.face = P.face;
}
function drakeShot() {
  const N = PN().drake, d = P.dk; if (!d || d.cd > 0) return; d.cd = N.gap; d.spit = 0; d.face = P.face;
  const x = d.x + d.face * 20, y = d.y; shots.push({ x, z: P.z - 1, y, vx: P.face * N.speed, vy: 0, g: 0, dmg: N.damage * might(), type: 'drakefire', life: 3, t: 0 }); AU.sfx('fireball', 1.7, .5); for (let k = 0; k < 4; k++) addFx('cinder', x, P.z - 1, y, { dur: rnd(.2, .4), vx: P.face * rnd(20, 160), vy: rnd(-30, 70) });      // (just behind him, so it never passes over his face)
}
function drakeDraw() {
  const d = P.dk; if (!d || P.out) return; const x = d.x - cam.x, y = d.z - d.y, sp = SP.babydrake.anims.spit; glow(x, y, 24, '255,90,40', .14);
  if (d.spit < sp.frames / sp.fps) drawSpr('babydrake', 'spit', Math.min(sp.frames - 1, Math.floor(d.spit * sp.fps)), x, y, d.face < 0); else drawSpr('babydrake', 'fly', frameAt('babydrake', 'fly', d.t), x, y, d.face < 0);
}
const FLIP = .52;      // how long the somersault takes
// DASH: two quick taps left or right, up or down (keys or stick), once every global.dash.cooldown seconds. Nothing can hit him while he dashes. Thunder Dashers make it three times as long and turn it into lightning
const dashKeep = () => G.vs ? VB.buffer : .16;      // how long a dash that was asked for waits until he can do it
function dashRead(ax, az, dt) {      // the dash button (dashDir 0) or a direction twice
  const btn = P.dashQ > 0 && !P.dashDir; if (btn) { const X = Math.abs(ax), Z = Math.abs(az); P.dashV = Z > X && Z > .55; P.dashDir = P.dashV ? sgn(az) : X > .3 ? sgn(ax) : P.face; P.dashB = true; }
  const D = G0.dash, dir = Math.abs(ax) > .55 ? sgn(ax) : 0; P.tapT += dt; P.dashQ -= dt;
  if (dir && dir !== P.lastDir) { if (dir === P.tapDir && P.tapT < D.doubleTap) { P.dashQ = dashKeep(); P.dashDir = dir; P.dashV = P.dashB = false; P.tapDir = 0; } else { P.tapDir = dir; P.tapT = 0; } }      // a fresh press; the second one in the same direction counts
  if (dir || Math.abs(ax) < .3) P.lastDir = dir;
  const dz = Math.abs(az) > .55 && Math.abs(az) >= Math.abs(ax) - .01 ? sgn(az) : 0; P.tapZT += dt;
  if (dz && dz !== P.lastZ) { if (dz === P.tapZ && P.tapZT < D.doubleTap) { P.dashQ = dashKeep(); P.dashDir = dz; P.dashV = true; P.dashB = false; P.tapZ = 0; } else { P.tapZ = dz; P.tapZT = 0; } }
  if (dz || Math.abs(az) < .3) P.lastZ = dz;
}
function dashTap(ax, az, dt, canAct, guard, minX, maxX) {      // The button also works out of the guard
  dashRead(ax, az, dt);
  if (P.dashQ > 0 && canAct && (!guard || P.dashB) && P.y === 0 && P.state !== 'down' && !P.latch && !P.pull && (G.dev || P.dashCd <= 0) && (!P.act || P.act.fired && !P.act.anchor && (P.act.type === 'melee' || P.act.type === 'range') || P.dashB && P.act.type === 'block' && !(P.act.lock > 0))) (P.dashV ? startDodge : startDash)(P.dashDir, minX, maxX);
}
function startDash(dir, minX, maxX) {
  const D = G0.dash, N = PN().thunder, th = hasPerk('thunder'), dur = th ? N.time : D.time; let x1 = clamp(P.x + dir * D.dist * (th ? N.distMult : 1), minX, maxX);
  if (G.vs) x1 = vsReach(dir, x1, dur); P.dashQ = 0; if (sk('thunderstep')) P.stepT = skN('thunderstep', 'time'); P.face = dir; P.kx = 0; P.mBuf = 0; if (!G.dev) P.dashCd = P.c.dashCd || D.cooldown;
  P.act = { type: 'dash', t: 0, dur, fired: true, x0: P.x, x1, th, hit: new Set() }; P.inv = Math.max(P.inv, dur + .05); addFx('puff', P.x - dir * 8, P.z + 1, 2, { dur: .4 }); addFx('puff', P.x - dir * 22, P.z - 1, 6, { dur: .45, scale: .8 });
  dropDecoy(); if (th) { addFx('zapline', P.x, P.z, 40, { x1, dur: .4 }); AU.sfx('electricDash'); cam.shake = Math.max(cam.shake, 3); } else AU.sfx(P.c.dash ? 'volt' : 'leap');
}
// up or down: a short hop across the street, with the same rules. He keeps facing the way he was
function startDodge(dir) {
  dropDecoy(); const D = G0.dash, N = PN().thunder, th = hasPerk('thunder'); if (sk('thunderstep')) P.stepT = skN('thunderstep', 'time'); P.dashQ = 0; P.kx = 0; P.mBuf = 0; if (!G.dev) P.dashCd = P.c.dashCd || D.cooldown;
  P.act = { type: 'dash', v: dir, t: 0, dur: th ? N.time : D.time, fired: true, x0: P.x, x1: P.x, z0: P.z, z1: clamp(P.z + dir * D.up * (th ? N.distMult : 1), ZMIN, ZMAX), th, hit: new Set() }; P.inv = Math.max(P.inv, P.act.dur + .05); for (const s of [-1, 1]) addFx('puff', P.x + s * 12, P.z - dir * 4, 2, { dur: .4, scale: .8 });
  if (th) { AU.sfx('electricDash'); cam.shake = Math.max(cam.shake, 3); } else AU.sfx(P.c.dash ? 'volt' : 'leap');
}
function updDodge(a, minX, maxX) {
  const N = PN().thunder, q = Math.min(1, a.t / a.dur), pz = P.z; P.z = a.z0 + (a.z1 - a.z0) * (1 - (1 - q) * (1 - q) * .6 - (1 - q) * .4); P.inv = Math.max(P.inv, .05);
  if (a.th || P.c.dash) {
    const lo = Math.min(pz, P.z) - 12, hi = Math.max(pz, P.z) + 12; if (P.c.dash) dashVolts(); else for (let k = 0; k < 2; k++) addFx('spark', P.x + rnd(-16, 16), P.z, rnd(8, 80), { dur: .25, scale: rnd(.6, 1.1) });
    for (const e of enemies) { if (!grounded(e) || a.hit.has(e) || e.z < lo || e.z > hi || Math.abs(e.x - P.x) > N.width + e.w * .4) continue; a.hit.add(e); dashHit(a, e); }
  }
  if (a.t >= a.dur) { P.act = null; if (a.strike) startDashAttack(minX, maxX); else P.dashT = G0.dash.grace; }
}
// whoever is in the way of a dash of lightning: Thunder Dashers, or Jupiter, whose every dash is one (with the perk both count)
function dashHit(a, e) {
  const N = PN().thunder, J = P.c.dash, d = (a.th ? N.damage : 0) + (J ? J.damage * (skN('thunderstep', 'dash') || 1) : 0), t = Math.max(a.th ? N.stun : 0, J ? J.stun : 0); if (!d && !t) return; hurtEnemy(e, d * might(), J ? { noKb: !G.vs, kb: 60, soft: true, direct: true, snd: 'voltHit', srcX: P.x - P.face * 30, col: '#bfe6ff', noSpark: true } : { quiet: true, noKb: true, col: '#bfe6ff' });
  if (J) shock(e, t); else if (!e.boss) { e.stun = Math.max(e.stun || 0, t); e.kx = 0; } addFx('spark', e.x, e.z, e.h * .5, { dur: .3, scale: 1.4 });
}
const dashVolts = () => { for (let k = 0; k < 2; k++) addFx('voltbit', P.x + rnd(-20, 20), P.z + 1, rnd(10, 84), { dur: rnd(.12, .26), r: rnd(0, 6), s: rnd(8, 18), red: !!P.skin }); };
function updDash(a, minX, maxX) {
  if (a.v) { updDodge(a, minX, maxX); return; }
  const N = PN().thunder, q = Math.min(1, a.t / a.dur), px = P.x; P.x = a.x0 + (a.x1 - a.x0) * (1 - (1 - q) * (1 - q) * (a.th ? 1 : .6) - (1 - q) * (a.th ? 0 : .4)); P.inv = Math.max(P.inv, .05);
  if (a.th || P.c.dash) { const lo = Math.min(px, P.x) - 14, hi = Math.max(px, P.x) + 14; if (P.c.dash) dashVolts();
    for (const e of enemies) {
      if (!grounded(e) || a.hit.has(e) || e.x < lo - e.w * .4 || e.x > hi + e.w * .4 || Math.abs(e.z - P.z) > N.width) continue;
      a.hit.add(e); dashHit(a, e);
    } }
  if (a.t >= a.dur) { P.act = null; if (a.strike) startDashAttack(minX, maxX); else P.dashT = G0.dash.grace; }
}
// DASH JUMP: a jump out of a dash, or just after it: a long, low leap (global.dashJump). Which way he goes is settled as he takes off; the stick only slows or steers him a little. Out of a dash up or down the street he goes forwards and keeps drifting that way
const canLeap = () => P.y === 0 && P.state !== 'down' && !P.latch && !P.pull && !(P.stoneT > 0) && (P.act ? P.act.type === 'dash' : P.dashT > 0);
function startLeap(I, run) {      // run = how fast he runs at the moment: the horse, the werewolf, boots and the like carry him further
  const D = G.vs ? VB.dashJump : G0.dashJump, a = P.act, ww = isWW(), v = a ? a.v : 0; if (!v && a) P.face = sgn(a.x1 - a.x0) || P.face; else if (Math.abs(I.ax) > .3) P.face = sgn(I.ax);
  if (a && a.strike) P.mBuf = .2; P.act = null; P.dashT = 0; P.kx = 0; P.jumps = 0; P.flipT = 0; P.leap = { dir: P.face, v: D.speed * (ww ? 1.15 : 1) + Math.max(0, run - D.from) * D.run, vz: (v || 0) * D.drift, t: 0 }; P.vy = P.c.jumpVelocity * D.up * (ww ? P.c.special.jumpMult : 1); P.inv = Math.min(P.inv, D.guard);
  AU.sfx('leap', 1.12); AU.sfx('jump', .84, .6); for (const k of [6, 20, 34]) addFx('puff', P.x - P.face * k, P.z + (k === 20 ? -1 : 1), 2, { dur: .34 + k / 200, scale: 1 - k / 90 });
}
function leapStep(I, dt) {      // -> how far he gets in this step
  const L = P.leap, D = G.vs ? VB.dashJump : G0.dashJump, a = P.act, on = a && a.leap ? a : null; L.t += dt; L.v = Math.max(D.slow, L.v - D.drag * dt * (I.ax * L.dir < -.3 ? D.brake : 1)); let v = L.v;
  if (on && on.fired && on.got.size) v *= D.hitSlow;      // the blow has landed: he does not fly on past them, so that he can go on hitting
  else if (G.vs) { const q = mateOf(P); if (q && vsLift(q) && Math.abs(q.z - P.z) < 40) { const g = (q.x - P.x) * L.dir - VB.juggle.near; if (g > -60 && g < v * dt) v = Math.max(0, g / dt); } }      // (after somebody in the air: he ends up in front of him)
  return [L.dir * v * dt, (L.vz + I.az * P.c.moveSpeed * .5) * dt];
}
function endLeap() { if (P.y === 0 && P.state !== 'down') { addFx('puff', P.x - 10, P.z + 1, 2, { dur: .3, scale: .7 }); addFx('puff', P.x + 12, P.z + 1, 2, { dur: .3, scale: .7 }); } P.leap = null; }
// DASH JUMP ATTACK: melee during a dash jump. He throws himself into it: faster, flatter, straight ahead. Whoever stands in the way is lifted off his feet, so that the next blow can follow
function startLeapAttack(a, D) {
  const L = P.leap; a.leap = true; a.d0 = a.dur; a.got = new Set(); L.v = Math.max(L.v, D.speed || (G.vs ? VB.dashJump : G0.dashJump).thrust); P.vy = clamp(P.vy, 40, 150); if (G.vs) P.dashCd += VB.leapAttack.wait;
  AU.sfx(jonesSword() ? 'energySword' : bare() ? PUNCH[0] : LUNGE[P.id][0], .9); AU.sfx('leap', 1.3, .6);
}
function leapMelee(a) {
  const D = P.c.leapAttack, f = P.face, sw = jonesSword(), b = hitBoxOf('djatk'), L = sw ? LUNGE.john : bare() ? PUNCH : LUNGE[P.id]; let dmg = P.c.melee.damage * bladeK() * D.damageMult * (1 + skN('skyward', 'dmg')) * might(), x1 = Math.max(b[1], D.x1 || 0), depth = D.depth;
  if (sw) { const c3 = P.c.spells.spellSword; dmg *= c3.damageMult * P.swK; depth *= c3.areaMult; } if (isWW()) dmg *= P.c.special.damageMult; dmg *= craze('claw'); clawCost();
  zones.push({ air: true, bx: [b[0], x1, -34, b[3]], x: P.x, z: P.z, hw: (x1 - b[0]) / 2, hd: depth, t: .2, delay: 0, dmg, hit: a.got, pop: true, lift: D.launch, charge: true, mel: true, burn: P.id === 'jragon' ? 1 : 0, kb: D.knockback, stop: 'finisher', shock: P.id === 'jupiter' ? D.stun : 0, snd: sw ? 'cut' : L[1] });
  cam.shake = Math.max(cam.shake, P.id === 'jragon' ? 8 : 5); const at = f * Math.max(76, x1 - 12), y = P.y + 40; 
  if (P.id === 'jupiter') voltFx('joltburst', P.x + at, P.z - 1, y + 4, { dur: .28, scale: .9, follow: true, deep: true, who: P, off: at }); if (P.id === 'jones' && !sw) addFx('boltburst', P.x + at, P.z - 1, y, { dur: .28, follow: true, deep: true, who: P, off: at }); if (P.id === 'jerome') addFx('holyburst', P.x + at + f * 14, P.z - 1, y + 4, { dur: .3, scale: .7, deep: true });
  flurry(P.x + f * 30, P.z, y, f, 0, 0, dmg);
}
function leapLand(a) {      // back on the ground: a blow that landed is over at once, one into thin air leaves him open for a moment (Versus)
  if (P.y > 0 || P.vy > 0 || a.down) return; a.down = a.t || .01; a.dur = a.got.size ? Math.min(a.dur, a.t + .05) : Math.max(Math.min(a.dur, a.t + .12), a.t + (G.vs ? VB.leapAttack.land : 0));
}
// DASH ATTACK: the speed of the dash goes into one lunging blow. John thrusts, Jane slides in boot first, Jones punches with the rune gauntlet, Jaggy pounces, Jerome runs them down behind his raised book, Juno cuts her way past, Jragon charges shoulder first, Jacques lunges with the point ahead, Jupiter with both fists.
// Everything in front of the fighter while he is moving is hit once
const PUNCH = ['airPunch', 'blunt'], LUNGE = { jracula: ['jraculaAir', 'rake'], john: ['bladeDive', 'cut'], jane: ['slide', 'deepKick'], jones: ['palm', 'fizz'], jaggy: ['jaggyAir', 'rake'], jragon: ['charge', 'chop'], jerome: ['faith', 'holyhit'], juno: ['dashcut', 'nick'], jacques: ['thrust', 'pierce'], jasper: ['clip', 'smack'], jackson: ['hoeBig', 'till'], jupiter: ['voltBig', 'voltHit'] };      // [sound, sound of the hit]
function startDashAttack(minX, maxX) {
  const D = P.c.dashAttack, f = P.face, sw = jonesSword(), b = hitBoxOf('dashatk'), fist = swordOut(), L = sw ? LUNGE.john : fist ? PUNCH : LUNGE[P.id], A_ = {}; let dmg = P.c.melee.damage * bladeK() * arm(A_) * (skN('footwork', 'mult') || 1) * (1 + skN('savageleap', 'dmg')) * D.damageMult * might(), x1 = b[1], depth = D.depth;
  if (sw) { const c3 = P.c.spells.spellSword; dmg *= c3.damageMult * P.swK; x1 *= 1.5; depth *= c3.areaMult; } if (isWW()) dmg *= P.c.special.damageMult; dmg *= craze('claw'); clawCost();
  P.dashT = 0; P.mBuf = 0; P.kx = 0; P.act = { type: 'dashatk', t: 0, dur: D.duration, fired: true, x0: P.x, x1: clamp(P.x + f * D.dist, minX, maxX), time: D.time, blow: false, reach: x1, dmg, sw, hit: new Set(), L, rip: A_.rip, fist }; P.inv = Math.max(P.inv, D.time * (D.guard == null ? 1 : D.guard)); if (G.vs) P.dashCd += VB.dashAttack.wait;
  zones.push({ air: true, bx: [b[0], x1, 0, b[3]], x: P.x, z: P.z, hw: (x1 - b[0]) / 2, hd: depth, t: D.time * .88 + .06, delay: D.time * .12, dmg, hit: P.act.hit, push: P.act, charge: true, mel: true, burn: P.id === 'jragon' ? 1 : 0, kb: D.knockback, stop: 'finisher', stun: P.id === 'jupiter' ? 0 : D.stun + skN('steelboots', 'stun'), shock: P.id === 'jupiter' ? D.stun : 0, snd: sw ? 'cut' : L[1] });
  AU.sfx(sw ? 'energySword' : L[0], isWW() ? .85 : 1);
}
function plough(a, e) {      // whoever is struck is driven along in front of him
  if (e.dead || e.boss || e.flyer || e.isBat) return; const f = P.face, lim = P.x + f * Math.min(58, a.reach * .7); if ((e.x - lim) * f < 0) e.x = clamp(lim, cam.x + 24, cam.x + W - 24);
}
function updDashAttack(a) {
  const q = Math.min(1, a.t / a.time), f = P.face; P.x = a.x0 + (a.x1 - a.x0) * (1 - (1 - q) * (1 - q));
  if (q < 1) a.hit.forEach(e => plough(a, e));
  if (!a.blow && a.t >= a.time * .3) {
    a.blow = true; cam.shake = Math.max(cam.shake, P.id === 'jragon' ? 8 : 4); if (P.id === 'jupiter') voltFx('joltburst', P.x + f * (a.reach - 10), P.z + 2, 54, { dur: .28, scale: .9, follow: true, who: P, off: f * (a.reach - 10) });
    flurry(a.x1 + f * (a.reach - 30), P.z, 48, f, 0, 0, a.dmg, { wait: Math.max(0, a.time - a.t - .06) });
    if (P.id === 'jones' && !a.sw) addFx('boltburst', P.x + f * a.reach, P.z + 2, 52, { dur: .28, follow: true, who: P, off: f * a.reach });
    if (P.id === 'jerome') addFx('holyburst', P.x + f * (a.reach - 16), P.z + 2, 56, { dur: .3, scale: .6, follow: true, deep: true, who: P, off: f * (a.reach - 16) });
    if (P.id === 'jragon') { for (let k = 0; k < 14; k++) addFx('cinder', P.x + f * rnd(-30, 60), P.z + 2, rnd(6, 90), { dur: rnd(.3, .8), vx: -f * rnd(20, 200), vy: rnd(20, 200) }); addFx('ring', P.x + f * 60, P.z, 4, { dur: .4, col: '255,130,50', r: 110 }); for (let k = 0; k < 5; k++) fx.push({ kind: 'debris', x: P.x + f * rnd(10, 60), z: P.z + rnd(-10, 10), y: 0, vy: rnd(140, 280), t: 0, delay: 0, dur: .6, rot: rnd(0, 6), sc: rnd(.7, 1.2) }); }
  }
  a.dust = (a.dust || 0) - 1; if (q < 1 && a.dust <= 0) { a.dust = 3; addFx(P.id === 'jane' || P.id === 'jragon' ? 'dust' : 'puff', P.x - f * 20, P.z + 1, 2, { dur: .4, scale: P.id === 'jragon' ? .55 : P.id === 'jane' ? .42 : .8, face: -f }); }
  if (a.t >= a.dur) { P.act = null; P.nextHit = 1; P.chainT = chainOf().window; }      // tap on and it flows into the second hit of the melee combo
}
// ------------------------------------------------------------------ PRACTICE MODE (main menu > Practice mode)
// One screen without waves. T (or the flask button) opens its menu: any fighter you have unlocked and what he can do, unlimited health / Ultimate / ammo, zombies on demand, any major perk.
function startTest() {
  const id = store.get('practice', 'john'); AU.resume(); G.test = { hp: false, power: false, ammo: false, zombies: false, zt: 0 }; G.tmenu = false; TM.tab = 0;
  CP.on = VSM.on = false; seat([B.players[id] && isOpen(id) ? id : 'john']); stats = { kills: 0, stages: 0, time: 0 }; stageIdx = 0; G.clock = 0; R = null; G.paused = false;
  hideScreens(); resetStage(); G.state = 'fight'; G.t = 0; G.fadeA = 1; AU.music(0, false); setBanner('Practice mode', device === 'touch' ? '' : device === 'pad' ? 'The menu is in the pause screen' : 'Press T for the menu', 3);
  rangeLabel(); $('btnTest').classList.remove('hidden'); buildTestMenu();
}
function setTestFighter(id) {      // another fighter (or his other look) steps in where the old one stood. The perks stay on
  const o = P; if (o.latch) detach(o.latch); if (o.act && o.act.prey) letGo(o.act.prey); if (o.act && o.act.preys) o.act.preys.forEach(letGo); hold(null); players = [makePlayer(id, 0)]; P = players[0]; hold(P); resetFighter();
  Object.assign(P, { x: o.x, z: o.z, face: o.face, inv: 1 }); o.perks.forEach(k => P.perks.add(k)); P.up.dogs = (P.c.startDogs || 0) + (P.perks.has('dog') ? 1 : 0); recalc(); P.hp = P.maxHp; dogs = []; syncDogs();
  enemies.forEach(e => { e.tgt = null; if (e.fireBy) e.fireBy = P; }); eshots.forEach(q => { q.tg = null; }); addFx('poof', P.x, P.z, 0, { dur: .5 }); store.set('practice', id); useArt(); rangeLabel(); buildTestMenu(); refreshTestMenu();
}
function spawnTestZombie() {
  const t = G0.test, L = Math.random() < .5, e = spawnEnemy(TM.foe, L ? cam.x - 40 : cam.x + W + 40, rnd(ZMIN, ZMAX), {});
  e.hp = e.maxHp = t.zombieHp * (e.d.hpMult || 1); return e;
}
function updTest(dt) {
  if (G.test.les) { updLesson(dt); return; }
  const T = G.test, t = G0.test;
  if (T.hp) P.hp = P.maxHp; if (T.power) P.power = P.powerMax; if (T.ammo) P.ammo = P.ammoMax;
  if (T.zombies) { T.zt -= dt; if (T.zt <= 0 && ART.ready(foeArt(TM.foe)) && enemies.filter(e => !e.dead).length < t.maxZombies) { spawnTestZombie(); T.zt = t.interval; } }
}
// ---- THE TUTORIAL: offered once, when somebody who has never played a campaign alone picks his first Fighter. An old swordsman, a straw dummy and The Road on a sunny day. It is a practice room (G.test) with a lesson in it (G.test.les), so nothing in it is saved or counted. The steps and all texts: LESSON in js/guide.js
const LS = { id: 'john' }, LT = window.LESSON, LX = 580, LZ = 430, LMARKS = [[360, 500], [250, 350], [470, 400]], offering = () => !$('offer').classList.contains('hidden');
const firstTime = () => !NET.on && !VSM.on && !CP.on && store.get('tutorial', '') !== 'done' && !HEROES.some(id => SAVE.runs(id).played), taught = () => store.set('tutorial', 'done');
function offerLesson(id) {
  LS.id = id; AU.resume(); AU.sfx('pick'); $('ofText').textContent = LT.offer[0]; $('ofSub').textContent = LT.offer[1]; $('offer').classList.remove('hidden'); ART.queue(stageArt(stageNo('lesson')).concat(artOf(id, wears(id)))); NAV.since = 0; if (device !== 'touch') setTimeout(() => $('ofYes').focus({ preventScroll: true }), 60);
}
function startLesson(id) {
  meetOff(); AU.resume(); AU.stopMusic(); G.test = { hp: false, power: false, ammo: false, zombies: false, zt: 0, les: { i: -1, n: 0, t: 0, ok: 0, at: {}, act: null, last: null, hitAt: -9, ball: null, wait: 0, ready: false, them: { spr: 'teacher', an: 'stand', x: 850, z: 378, face: -1, t: 0 } } };
  G.tmenu = false; CP.on = VSM.on = false; seat([id]); stats = { kills: 0, stages: 0, time: 0 }; stageIdx = stageNo('lesson'); G.clock = 0; G.stop = 0; G.stopReady = 0; R = null; G.meet = null; G.paused = false; hideScreens(); resetStage(); P.x = 200; G.state = 'fight'; G.t = 0; G.fadeA = 1; G.banner = null; AU.music(stageIdx, false); rangeLabel();
}
function lessonOff() { $('lesson').classList.add('hidden'); $('offer').classList.add('hidden'); }
function endLesson() {      // done, or skipped in the pause menu: on to the map
  if (!G.test || !G.test.les) return; const id = P.id; taught(); if (G.paused) setPaused(false); clearGame(); hideScreens(); beginRun([id]);
}
function lessonText(s) {      // the buttons and moves in it are his own
  const dev = device, tap = dev === 'touch', n = a => tap ? { melee: 'Melee', range: P.id === 'jaggy' ? 'Command' : 'Ranged', block: 'Block', special: 'Ultimate', jump: 'Jump' }[a] : IN.show(a, dev), k = v => `<kbd>${v.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</kbd>`, nd = tap ? '\u2013' : n('dash'), two = tap ? 'a double flick of the stick' : dev === 'pad' ? 'a double flick' : 'a direction twice';
  const K = { move: () => tap ? 'your left thumb' : dev === 'pad' ? 'the left stick' : ['up', 'left', 'down', 'right'].map(a => k(n(a))).join(' '), jump: () => k(n('jump')), dash: () => nd === '\u2013' ? two : 'a direction and ' + k(nd), melee: () => k(n('melee')), range: () => k(n('range')), block: () => k(n('block')), ult: () => k(n('special')), smelee: () => k(n('block')) + ' + ' + k(n('melee')), srange: () => k(n('block')) + ' + ' + k(n('range')), grab: () => k(n('block')) + ' + left or right', name: () => P.c.name, drop: () => ({ mana: 'crystals give you energy', heart: 'so pick up every one you see' }[P.c.ammoDrop] || 'bags refill your ammo') };
  return s.replace(/\{(\w+)\}/g, (m, a) => K[a]()).replace(/\[(\w+)\]/g, (m, a) => { const q = GUIDE[P.id].moves.find(v => v[0] === a); return `<i>${q ? q[1] : ''}</i>`; });
}
function lessonShow() {
  const L = G.test.les, s = LT.steps[L.i], good = L.ok > 0; L.dev = device; $('lsWho').textContent = LT.who; $('lsSay').innerHTML = good ? L.praise : lessonText(s.say); $('lsTask').innerHTML = good ? '' : s.any ? lessonText('{melee} to go on') : lessonText(s.hold && P.id === 'jones' ? s.hold : s.task); $('lsPips').innerHTML = s.any ? '' : Array.from({ length: s.n }, (v, i) => `<i class="${i < L.n ? 'on' : ''}"></i>`).join(''); $('lesson').classList.toggle('good', good); $('lesson').classList.remove('hidden');
}
function lessonStep() {
  const L = G.test.les; L.i++; const s = LT.steps[L.i]; if (!s) { endLesson(); return; } Object.assign(L, { n: 0, t: 0, ok: 0, at: {}, last: null, hitAt: -9, ball: null, wait: 1.6 }); L.them.an = 'talk'; L.them.t = 0; AU.sfx('sayTeacher', rnd(.96, 1.04), .8);
  const d = enemies.find(e => e.d.dummy && !e.dead); if (s.dummy && !d) addDummy(); else if (!s.dummy && d) { enemies = enemies.filter(e => e !== d); addFx('poof', d.x, d.z, 0, { dur: .5 }); }
  if (s.id === 'pick') { P.hp = Math.min(P.hp, P.maxHp * .5); const k = P.c.ammoDrop || 'ammo'; if (k === 'ammo') P.ammo = 0; else if (k === 'mana') P.power = 0; L.drops = ['heart', k].map((kind, i) => ({ kind, x: P.x > 480 ? 200 + 130 * i : 560 + 110 * i, z: 400 + 60 * i, t: 0, life: 1e8 })); drops.push(...L.drops); L.drops.forEach(q => addFx('poof', q.x, q.z, 0, { dur: .5 })); }
  lessonShow();
}
function lessonDone(n) {      // one more time right. n = how often altogether
  const L = G.test.les, s = LT.steps[L.i]; if (L.ok > 0 || !s) return; L.n = Math.min(n == null ? L.n + 1 : n, s.n || 1); if (L.n < (s.n || 1)) { AU.sfx('pickup', 1 + .12 * L.n, .8); lessonShow(); return; }
  if (s.any) { lessonStep(); return; } L.ok = 1.5; L.praise = pick(LT.good); L.them.an = 'cheer'; L.them.t = 0; AU.sfx('reward', 1, .7); lessonShow();
}
function addDummy() { const e = spawnEnemy('strawman', LX, LZ, { poof: true }); e.maxHp = e.hp = 5000; e.quietT = 0; e.face = -1; return e; }
function updDummy(e, dt) {      // he stands where he stands: blows only shake him. Whoever carries him off finds him back in his place a moment later
  e.moving = false; e.hp = e.maxHp; e.state = 'move'; if (e.stun > 0) e.stun -= dt; if (e.kx) { e.x = clamp(e.x + e.kx * .3 * dt, cam.x + 40, cam.x + W - 40); e.kx *= Math.pow(.0005, dt); if (Math.abs(e.kx) < 8) e.kx = 0; } if (!(e.stun > 0) && Math.abs(P.x - e.x) > 10) e.face = P.x > e.x ? 1 : -1;
  e.quietT = e.ouch < .5 ? 0 : (e.quietT || 0) + dt; if (e.quietT > 1.6 && (Math.abs(e.x - LX) > 50 || Math.abs(e.z - LZ) > 20) && !(e.stun > 0)) { addFx('poof', e.x, e.z, 0, { dur: .5 }); e.x = LX; e.z = LZ; e.y = 0; addFx('poof', e.x, e.z, 0, { dur: .5 }); e.quietT = 0; }
}
function lessonHit(e, o) {      // the dummy has been struck: by what?
  if (!G.test || !G.test.les) return; const L = G.test.les, s = LT.steps[L.i], a = P.act; if (!s || !s.dummy || L.ok > 0) return;
  if (s.id === 'melee') { if (o.pet || !a || a.type !== 'melee' || a.air || a === L.last) return; L.last = a; const n = G.clock - L.hitAt < 1.5 ? L.n + 1 : 1; L.hitAt = G.clock; lessonDone(n); return; }
  if (s.id === 'grab' || s.id === 'ult' || L.at[s.id] == null) return; if (s.id !== 'air' && a && a.type === 'melee') return; if (G.clock - L.at[s.id] < (s.id === 'air' || s.id === 'dashatk' ? 1 : 3.5)) lessonDone();
}
function lessonThrow(big) { const L = G.test.les, a = L.them; a.an = 'toss'; a.t = 0; L.ball = { t: -.2, dur: .8, x0: a.x + a.face * 26, z0: a.z + 2, x1: P.x, z1: P.z, big }; }
function updBall(dt) {
  const L = G.test.les, b = L.ball, a = b.t; b.t += dt; if (a < 0) { b.x1 = P.x; b.z1 = P.z; if (b.t >= 0) AU.sfx('throwBody', 1.3, .6); return; } if (b.t < b.dur) return; L.ball = null; const hit = Math.abs(P.x - b.x1) < 34 && Math.abs(P.z - b.z1) < 24 && P.y < 60; AU.sfx('onCloth', 1, .8);
  for (let k = 0; k < 7; k++) fx.push({ kind: 'debris', x: b.x1 + rnd(-8, 8), z: b.z1 + 2, y: hit ? 46 : 4, vy: rnd(60, 190), t: 0, delay: 0, dur: .5, rot: rnd(0, 6), sc: rnd(.3, .6) }); if (!hit || P.state === 'down') return;
  if (b.big) { P.inv = 0; knockDown(null); return; } const g = guarding(b.x0); hurtPlayer(P.maxHp * .06, b.x0, null); if (g && LT.steps[L.i].id === 'block') lessonDone();
}
function updLesson(dt) {
  const L = G.test.les, a = P.act, m = L.them; if (!L.ready) { if (!ART.ready(stageArt(stageIdx).concat(artOf(P.id, P.skin)))) { G.fadeA = 1; return; } L.ready = true; lessonStep(); }
  let s = LT.steps[L.i]; L.t += dt; m.t += dt; m.face = P.x > m.x ? 1 : -1; if (m.an === 'talk' && m.t > 2 && (s.dummy || s.id === 'move' || s.id === 'pick')) { m.an = 'point'; m.t = 0; } else if ((m.an === 'talk' || m.an === 'point') && m.t > 2 || m.an === 'toss' && m.t > .5) { m.an = 'stand'; m.t = 0; } if (L.dev !== device) lessonShow();
  if (s.id !== 'pick') { P.hp = Math.min(P.maxHp, P.hp + P.maxHp * .25 * dt); if (P.ammo < 2) P.ammo = P.ammoMax; if (!a && !(P.buff > 0)) P.power = P.powerMax; P.ready = P.power >= costOf(ULT) - .001; }
  if (L.ball) updBall(dt); if (a && a !== L.act) { const k = a.type === 'combo' ? a.k : a.type === 'melee' ? a.air ? 'air' : 'melee' : a.type === 'cast' || a.type === 'slam' ? 'ult' : a.type === 'special' ? 'ult' : a.type; L.at[k] = G.clock; if (k === 'ult' && s.id === 'ult' && !(L.ok > 0) || k === 'dash' && s.id === 'dash' || k === 'getup' && s.id === 'getup' || k === 'melee' && s.any && L.t > .6) lessonDone(); } L.act = P.act;
  if (P.cmdCd > (L.cmd || 0)) L.at.range = G.clock; L.cmd = P.cmdCd || 0;      // (Jaggy's wolf)
  if (L.ok > 0) { if ((L.ok -= dt) <= 0 && P.state !== 'down') lessonStep(); else if (L.ok <= 0) L.ok = .01; return; }
  s = LT.steps[L.i]; if (!s) return;
  if (s.id === 'move') { const q = LMARKS[L.n]; if (Math.abs(P.x - q[0]) < 26 && Math.abs(P.z - q[1]) < 16) { addFx('ring', q[0], q[1], 2, { dur: .4, col: '160,230,130', r: 60 }); lessonDone(); } }
  if (s.id === 'jump' && P.y > 24) lessonDone(); if (s.id === 'melee' && L.n && G.clock - L.hitAt > 1.5) { L.n = 0; lessonShow(); }
  if (s.id === 'grab') { const e = enemies.find(q => q.d.dummy); if (e && e.lau && e.thr) lessonDone(); }
  if (s.id === 'pick') { const n = L.drops.filter(q => q.t >= 1e8).length; if (n > L.n) lessonDone(n); }
  if (s.id === 'block' && !L.ball && (L.wait -= dt) <= 0) { lessonThrow(false); L.wait = 1.5; }
  if (s.id === 'getup') { if (P.state === 'down') { P.t = Math.min(P.t, RC().after + .06); L.wait = 1.8; } else if (!L.ball && (L.wait -= dt) <= 0) { lessonThrow(true); L.wait = 1.8; } }      // (he stays down until the button is pressed)
}
function lessonItems(items) {
  const L = G.test.les, s = LT.steps[L.i]; if (!L.ready) return; items.push({ z: L.them.z, f: () => meetActDraw(L.them) });
  if (s && s.id === 'move' && !(L.ok > 0)) { const q = LMARKS[L.n], u = .5 + .5 * Math.sin(G.clock * 5); pxRing(q[0] - cam.x, q[1], 30 + 4 * u, 11 + u, 3, '255,236,120', .95); const y = q[1] - 34 - 6 * u, x = q[0] - cam.x; ctx.fillStyle = '#2a1a14'; for (let i = 0; i < 7; i++) ctx.fillRect(Math.round(x) - 14 + 2 * i, Math.round(y) + 2 * i - 2, 28 - 4 * i, 6); ctx.fillStyle = '#ffec78'; for (let i = 0; i < 6; i++) ctx.fillRect(Math.round(x) - 11 + 2 * i, Math.round(y) + 2 * i, 22 - 4 * i, 2); }
  const b = L.ball; if (b && b.t >= 0) { const u = Math.min(1, b.t / b.dur), x = b.x0 + (b.x1 - b.x0) * u, z = b.z0 + (b.z1 - b.z0) * u, y = 62 + (48 - 62) * u + 190 * u * (1 - u), r = b.big ? 17 : 10; items.push({ z: z + 2, f: () => { shadow(x, z, r); ballDraw(x - cam.x, z - y, r, b.t); } }); }
}
function ballDraw(x, y, r, t) {      // a ball of straw, in dots of 2 pixels
  const D = 2, n = Math.ceil(r / D) + 1; x = Math.round(x); y = Math.round(y); for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) { const d = Math.hypot(i, j) * D; if (d > r + 1.6) continue; const c = Math.cos(t * 9), s = Math.sin(t * 9), p = i * c + j * s, q = j * c - i * s; ctx.fillStyle = d > r - .6 ? '#3a2414' : Math.abs(p * D - 1) < 1.6 ? '#7a4a2c' : (Math.floor(q + 40) + (Math.floor(p + 40) >> 2)) % 3 === 0 ? '#b8862e' : i + j < -r / 4 ? '#f2d478' : '#d8ae4a'; ctx.fillRect(x + i * D, y + j * D, D, D); }
}
function setTestMenu(v) {
  if (v && (!G.test || G.test.les)) return; G.tmenu = !!v; if (v) G.banner = null; $('tmenu').classList.toggle('hidden', !v);
  if (v) { for (const k in keys) keys[k] = false; refreshTestMenu(); showLocks(); showMoves(P.id); testTab(TM.tab); $('tmenu').scrollTop = 0; if (device !== 'touch') setTimeout(() => (TM.tab ? $('tmT' + TM.tab) : document.querySelector('#tmCards .card[data-id="' + P.id + '"]') || $('tmClose')).focus(), 30); $('tmClose').textContent = device === 'key' ? 'Close (T)' : 'Close'; }
}
const TM = { tab: 0, foe: 'zombie' }, FOES = () => FOES.L || (FOES.L = B.stages.filter(s => !s.road).flatMap(s => [...s.minions, ...s.uncommon, ...s.rares]));      // foe = the Frighter that is summoned in Practice mode
function pickFoe(d) { const L = FOES(), k = L[(L.indexOf(TM.foe) + d + L.length) % L.length]; TM.foe = k; const e = LORE.frighters[k]; $('tmFoe').textContent = e ? e.name : k; ART.get(foeArt(k)); }
const foeArt = k => { const out = [], add = q => { const d = B.enemies[q], a = SP[d.sprite].a; if (!out.includes(a)) out.push(a); if (d.split) add(d.split); if (d.box) out.push(SP.jackbite.a); }; add(k); return out; };
function testTab(n) { TM.tab = n; for (const i of [0, 1, 2]) { $('tmP' + i).classList.toggle('hidden', i !== n); $('tmT' + i).classList.toggle('on', i === n); $('tmT' + i).setAttribute('aria-pressed', i === n); } if (!n) fitMoves($('tmMoves')); }
function refreshTestMenu() {
  if (!G.test) return; const T = G.test, set = (id, on) => { $(id).classList.toggle('on', on); $(id).querySelector('.st').textContent = on ? 'On' : 'Off'; };
  document.querySelectorAll('#tmCards .card').forEach(c => c.classList.toggle('t1', c.dataset.id === P.id)); set('tmHp', T.hp); set('tmPower', T.power); set('tmAmmo', T.ammo); set('tmZomb', T.zombies);
  $('tPerks').querySelectorAll('.tg').forEach(b => { const on = P.perks.has(b.dataset.id) || P.sk.has(b.dataset.id); b.classList.toggle('on', on); b.querySelector('.st').textContent = on ? 'On' : 'Off'; });
}
function buildTestMenu() {
  const row = (r, name) => `<button class="btn sec tg" data-id="${r.id}" title="${r.desc.replace(/"/g, '&quot;')}"><span>${iconHtml(r.id, 'pic')} ${name}</span><b class="st">Off</b></button>`;
  $('tPerks').innerHTML = `<h3>Skills of ${P.c.name}</h3>` + Object.values(B.skills[P.id]).map(r => row(r, r.name)).join('') + '<h3>Perks</h3>' + B.perks.major.map(r => row(r, localPerk(r, 'major').name)).join('');
  $('tPerks').querySelectorAll('.tg').forEach(b => b.addEventListener('click', () => {
    const id = b.dataset.id, on = P.perks.has(id); if (B.skillOf[id]) { if (!P.sk.delete(id)) { P.sk.add(id); perkSound(id); } skillsChanged(); refreshTestMenu(); return; }      // here the tree does not count: any of them, in any mixture
    if (on) { P.perks.delete(id); if (id === 'flame') embers = []; } else { P.perks.add(id); perkSound(id); }
    if (id === 'dog') { if (on) dogs = dogs.filter(d => !d.pet); fixDogs(); syncDogs(); }   // Animal Companion: one extra dog on / off
    refreshTestMenu();
  }));
  paintIcons($('tPerks'));
}
function bindTest() {
  [['tmHp', 'hp'], ['tmPower', 'power'], ['tmAmmo', 'ammo'], ['tmZomb', 'zombies']].forEach(([id, k]) => $(id).addEventListener('click', () => { G.test[k] = !G.test[k]; if (k === 'zombies') G.test.zt = 0; refreshTestMenu(); }));
  $('tmFoeL').addEventListener('click', () => pickFoe(-1)); $('tmFoeR').addEventListener('click', () => pickFoe(1)); $('tmSpawn').addEventListener('click', () => { if (ART.ready(foeArt(TM.foe))) spawnTestZombie(); });
  $('tmClear').addEventListener('click', () => { enemies.length = 0; eshots.length = 0; });
  [0, 1, 2].forEach(i => $('tmT' + i).addEventListener('click', () => testTab(i))); $('pmTest').addEventListener('click', () => { setPaused(false); setTestMenu(true); }); $('pmLesson').addEventListener('click', endLesson); $('ofYes').addEventListener('click', () => { $('offer').classList.add('hidden'); startLesson(LS.id); }); $('ofNo').addEventListener('click', () => { $('offer').classList.add('hidden'); taught(); startRun(LS.id); }); $('tmClose').addEventListener('click', () => setTestMenu(false)); $('tmExit').addEventListener('click', toMenu);
  $('btnTest').addEventListener('click', () => setTestMenu(!G.tmenu));
}
// ------------------------------------------------------------------ VERSUS: one fighter against another, a friend or the computer
// The numbers are in js/versus.js, the computer's head is in js/bot.js. All attacks are the campaign's: for whoever is `P`, the list `enemies` holds just one, a stand-in for the other fighter (rivalOf). What is done to it is done to him, and hurtRival decides what that means
const VB = B.versus, BOT = window.NBBot, VSM = { mode: 'bot', level: 'normal', need: VB.firstTo, stage: -1, picks: [] };      // VSM = what is set in the menu
function rivalOf(q) {
  const e = { rival: true, q, boss: false, type: 'rival', d: { sprite: q.id }, inView: true, offx: 0, sf: 1, state: 'move', dead: false, air: false, stunS: 0 }, link = (k, get, set) => Object.defineProperty(e, k, { get, set: set || (() => {}) });
  for (const k of ['x', 'z', 'y', 'vy', 'kx', 'flash', 'ouch', 'face']) link(k, () => q[k], v => { q[k] = v; }); for (const k of ['hp', 'maxHp', 'w', 'h']) link(k, () => q[k]);
  Object.defineProperty(e, 'dead', { get: () => q.hp <= 0, set() {} }); link('spawnT', () => q.jug && q.state === 'down' && q.y > 4 ? 0 : q.inv > 0 || q.state === 'down' ? 1 : 0); link('stun', () => q.stunT, v => vsStun(q, v)); link('sip', () => q.sip, v => { q.sip = v; });
  link('held', () => q.held, v => { if (v && !q.held) as(q, vsBreak); q.held = !!v; }); return e;
}
const gripping = q => q.hp > 0 && q.act && q.act.type === 'grab' && !!q.act.prey;      // he has hold of the other one: a wolf, a bolt or a flask still on its way hurts him, but does not open his grip
function vsBreak() {      // whatever P was doing is over
  const a = P.act; P.act = null; P.leap = null; if (a && a.prey) { if (a.type === 'grab') { a.prey.held = false; a.prey.hooked = false; if (a.prey.rival) a.prey.q.lift = false; } else letGo(a.prey); } if (a && a.preys) a.preys.forEach(letGo); P.mBuf = 0; P.rBuf = 0; P.chainT = 0; P.nextHit = 0; P.sBuf = 0; P.gBuf = 0; P.jBuf = 0; P.uBuf = 0; P.dashQ = 0; P.dashT = 0; P.pull = null; zones = zones.filter(z => !z.air);
}
function vsStun(q, v) { if (!(v > 0)) { q.stunT = 0; return; } if (q.state === 'down' || q.hp <= 0 || gripping(q)) return; as(q, vsBreak); q.stunT = Math.max(q.stunT, v); q.freeT = 0; q.hurtT = 0; }
function vsDown(q, dir, kb, o) {      // o: vy, kx = how he flies, jug = he can be hit again before he lands
  if (gripping(q)) return; o = o || {};
  as(q, () => { if (P.held) P.held = false; vsBreak(); Object.assign(P, { state: 'down', t: 0, upB: 0, jug: !!o.jug, fly: true, slam: false, dazeT: 0, stunT: 0, vy: o.vy || Math.max(P.vy, VB.down.pop), kx: dir * (o.kx || clamp(kb * .85, 230, 420)) * VB.push * (P.c.knockbackMult || 1), freeT: 0 }); }); AU.sfx('fall'); cam.shake = Math.max(cam.shake, o.jug ? 3 : 6);
}
function vsFly(dt) {      // struck off his feet: through the air at full speed, then he slides to a stop. The time on the ground only begins when he is down there
  if (P.y > 0) P.t = Math.min(P.t, .2); P.x = clamp(P.x + P.kx * dt, cam.x + 26, cam.x + W - 26); if (P.y > 0) return; P.kx *= Math.pow(VB.down.slide, dt); if (Math.abs(P.kx) < 30) { P.kx = 0; P.fly = false; }
}
function vsAfter() {      // the last blow has lifted him: a jump cuts the rest of the swing short and goes after him
  const a = P.act; if (!a || !a.fired || a.air || !(a.type === 'melee' || a.type === 'range' && P.c.range.hits) || P.y > 0 || P.state === 'down' || !vsLift(mateOf(P))) return; P.act = null; P.chainT = 0; P.nextHit = 0; P.mBuf = 0; P.jBuf = 0; jumpQ = true;
}
const vsLift = q => q.jug && q.state === 'down' && (q.y > 4 || q.vy > 0), vsUp = q => vsLift(q) && q.y > 4;      // in the air and open for another blow
function vsReach(dir, x1, dur) {      // a dash after somebody in the air ends just in front of him, not behind him
  const q = mateOf(P); if (!q || !vsLift(q) || (q.x - P.x) * dir < 0 || Math.abs(q.z - P.z) > 40) return x1; const x = q.x + q.kx * dur - dir * VB.juggle.near; return (x1 - x) * dir > 0 ? (x - P.x) * dir > 0 ? x : P.x : x1;
}
function vsJuggle(q, dir, kb, o) {      // struck in the air: up again and away. Every blow lifts him less, a heavy one or the last one sends him off for good
  const J = VB.juggle, n = q.jn = (q.jn || 0) + 1, end = n >= J.max || q.cN >= VB.combo.max || q.hp <= 0 || !o.push && !o.pop && kb >= VB.down.kb; vsDown(q, dir, kb, { vy: end ? J.off[1] : J.pop[n - 1], kx: end ? J.off[0] : o.push || o.pop ? J.dash : J.push, jug: !end });
}
// how long a blow of the combo has to hold him so that the next one still finds him there
function chainStun(a) { if (a.type === 'range') return Math.max(0, a.dur - a.t) + P.c.range.duration * P.c.range.fireAt * 1.3 + VB.stun.chain; const h = chainOf().hits, n = h[(a.hit + 1) % h.length], d = a.dur / h[a.hit].dur * n.dur; return Math.max(0, a.dur - a.t) + d * (n.hitAt || P.c.melee.hitAt) + VB.stun.chain; }
function hurtRival(e, dmg, o) {
  const q = e.q, V = G.vs, me_ = P, dot = !!(o.quiet && o.noKb), soft = dot || o.pet; if (V.ph !== 'fight' || q.hp <= 0 || q.stoneT > 0 || !dot && (q.state === 'down' ? !vsUp(q) : q.inv > 0)) return false; if (q.leafT > 0) dmg *= 1 - Math.min(.8, q.c.spells.nature.reduce * q.leafK);
  if (G.meet) dmg *= dealtK(); if (unseen()) dmg *= P.c.special.damageMult; if (!dot) dmg *= venom(e); const from = o.srcX == null ? P.x : o.srcX;
  if (!dot && as(q, () => guarding(from))) {      // it hits his guard: a fifth of the damage, no stun, nobody falls. He is pushed back a little and has to keep his guard up for a moment
    dmg *= (1 - VB.block.reduce) * VB.damage * (P.c.power || 1); const was = q.hp; q.hp = Math.max(0, q.hp - dmg); if (q.hp < .05) q.hp = 0; if (V.log) V.log(me_, q, was - q.hp, Object.assign({ kept: true }, o)); if (!soft) me_.kept = G.clock; q.freeT = 0;
    addText(q.x, q.z, q.y + q.h * .8, Math.max(1, Math.round(dmg)), '#a9c4e0'); as(q, () => { guardHit(from, (o.kb || 0) >= VB.down.kb || !!o.push); P.kx = (sgn(P.x - from) || -P.face) * Math.min(o.kb || 150, 300) * VB.block.push * VB.push * (P.c.knockbackMult || 1); }); if (o.charge && (P.buff <= 0 || P.id === 'jerome')) gain((P.c.powerPerHit || VB.energy.hit) * .4);
    if (q.hp <= 0) vsDown(q, sgn(q.x - from), o.kb || 150); return true;
  }
  if (!soft) { q.cN = q.cN > 0 ? q.cN + 1 : 1; dmg *= Math.max(VB.combo.min, 1 - VB.combo.step * (q.cN - 1)); q.freeT = 0; me_.landed = G.clock; } dmg *= VB.damage * (P.c.power || 1); if (dmg <= 0) return false;
  const was = q.hp; q.hp = Math.max(0, q.hp - dmg); if (q.hp < .05) q.hp = 0; q.cD = (q.cN > 0 ? q.cD || 0 : 0) + (soft && !(q.cN > 0) ? 0 : dmg); if (V.log) V.log(me_, q, was - q.hp, o); if (!dot) { q.flash = .12; q.ouch = OUCH; q.calmT = 0; } if (q.cN > 1 && !soft) { q.showN = q.cN; q.showT = 1.3; }
  addText(q.x, q.z, q.y + q.h * .8, Math.max(1, Math.round(dmg)), o.col || '#fff'); if (!o.quiet) { if (!o.noSpark) addFx('spark', q.x + q.face * 4, q.z, q.y + q.h * .55, { dur: .24 }); impactSound('flesh', o, false); }
  if (!o.quiet && (o.snd === 'nick' || P.id === 'jracula' && o.snd === 'rake')) addFx('gash', q.x - P.face * 4, q.z + 2, q.y + q.h * .55, { dur: .17, face: P.face, rot: GASH[P.act && P.act.hit || 0], n: P.id === 'jracula' ? 3 : 1, s: 1 });
  if (o.charge && (P.buff <= 0 || P.id === 'jerome')) gain(P.c.powerPerHit || VB.energy.hit); if (q.buff <= 0) as(q, () => gain((was - q.hp) / q.maxHp * 100 * VB.energy.hurt));
  if (soft) { if (o.pet) q.kx += sgn(q.x - (o.srcX == null ? P.x : o.srcX)) * 40; return true; }
  const dir = sgn(q.x - (o.srcX == null ? P.x : o.srcX)), kb = o.kb || 150, chain = o.mel && P.act && (P.act.type === 'melee' || P.act.type === 'range' && P.c.range.hits) && !P.act.air && !o.push;
  if (!q.held && (q.state === 'down' || q.y > 0 && !o.soft)) { if (o.mel) hitStop('', VB.pause); vsJuggle(q, dir, kb, o); return true; }
  if (q.hp > 0 && !q.held && chain && lastBlow(P.act) && q.cN < VB.combo.max) { vsDown(q, dir, kb, { vy: VB.juggle.up, kx: VB.juggle.drift, jug: true }); return true; }      // the last blow of the combo lifts him off his feet: go after him
  if (o.pop && q.hp > 0 && !q.held && q.cN < VB.combo.max) { hitStop('', VB.pause); vsDown(q, dir, kb, { vy: VB.leapAttack.up, kx: VB.leapAttack.drift, jug: true }); return true; }      // a dash jump attack does the same, all by itself
  if (q.hp <= 0 || !q.held && (!o.push && kb >= VB.down.kb && !o.soft || q.cN >= VB.combo.max)) { vsDown(q, dir, kb, q.hp <= 0 ? { vy: VB.juggle.off[1], kx: VB.juggle.off[0] } : null); return true; }
  if (o.mel) hitStop('', VB.pause); if (q.held) return true; vsStun(q, chain ? chainStun(P.act) : o.mel ? VB.stun.air : o.direct && !o.mel ? VB.stun.shot : VB.stun.hit); q.kx = dir * Math.min(kb, o.push ? VB.dashAttack.push : 240) * VB.push * (q.c.knockbackMult || 1); if (q.y > 0) q.vy = Math.min(q.vy, VB.stun.lift); return true;
}
// One step of a fighter in Versus. Jump and the Ultimate wait for a moment if he is still busy (`buffer`; the other buttons have a memory of their own). Whoever has just got up cannot be hit, but only until he attacks: then all that protects him is what the attack itself brings along
function vsStep(d, go) {
  if (go && (jumpQ || P.jBuf > 0)) vsAfter();
  const a = P.act, busy = P.state === 'down' || P.stunT > 0 || P.held || !!a && a.type !== 'block' && a.type !== 'dash', hop = !busy && (P.y === 0 || (P.jumps || 0) < (hasPerk('boots') || wingOf() ? 1 : 0) + (P.c.doubleJump ? 1 : 0));
  if (P.jBuf > 0) P.jBuf -= d; if (P.uBuf > 0) P.uBuf -= d;
  if (go && jumpQ && !hop) { P.jBuf = VB.buffer; jumpQ = false; } else if (go && P.jBuf > 0 && hop) { jumpQ = true; P.jBuf = 0; P.mBuf = 0; P.rBuf = 0; }
  if (go && P.id !== 'jones' && P.ready && P.buff <= 0) { if (specQ && busy) { P.uBuf = VB.buffer; specQ = false; } else if (P.uBuf > 0 && !busy) { specQ = true; P.uBuf = 0; } }
  const w = P.wakeT > 0 ? P.inv : 0; if (w > 0) { P.wakeT -= d; P.inv = 0; } updPlayer(d, go); if (w > 0) { if (P.act && !/^(block|dash|aim|win)$/.test(P.act.type)) P.wakeT = 0; else P.inv = Math.max(P.inv, w - d); }
}
function vsHeld(dt) { P.hurtT += dt; if (P.dazeT > 0) P.dazeT -= dt; if (P.shockT > 0) P.shockT -= dt;      // struck or in somebody's grip: he can do nothing. What he presses in the last moment of it (`buffer`) he does as soon as he is free
  const I = readInput(), tM = I.melee && !P.mPrev, tR = I.range && !P.rPrev, both = bothTap(tM, tR); P.mPrev = I.melee; P.rPrev = I.range; jumpQ = specQ = false; P.moving = false; P.drink = 0; dashRead(I.ax, I.az, dt); if (P.sBuf > 0) P.sBuf -= dt; if (P.gBuf > 0) P.gBuf -= dt;
  if (!P.held && (tM || tR)) { P.mBuf = P.rBuf = P.sBuf = P.gBuf = 0; if (I.block) { P.sBuf = VB.buffer; P.sKind = tM ? 'smelee' : 'srange'; } else if (both) P.gBuf = VB.buffer; else if (tM) P.mBuf = VB.buffer; else P.rBuf = VB.buffer; }
  if (P.held) { const o = mateOf(P), a = o && o.act; if (!(a && (a.prey && a.prey.q === P || a.preys && a.preys.some(e => e.q === P)))) P.held = false; return; }      // (out of a grip only by a throw, or when the other one has to let go)
  P.stunT -= dt; if (P.kx) { P.x = clamp(P.x + P.kx * dt, cam.x + 26, cam.x + W - 26); P.kx *= Math.pow(.0008, dt); if (Math.abs(P.kx) < 10) P.kx = 0; }
}
const vsSlow = () => { const o = mateOf(P); return (o && o.chillT > 0 ? o.c.spells.blizzard.speedFactor : 1) * (P.stand && P.stand.pois ? 1 - P.stand.pois.q.slow : 1) * (P.stand && P.stand.frzT > 0 ? P.stand.frzK : 1); };
const vsAlpha = () => G.vs.mode === 'bot' && !(P.ctl && P.ctl.dev === 'bot') || P.ctl && P.ctl.me ? P.c.special.alpha : VB.juno.alpha;      // the computer goes by js/bot.js; against a friend she really has to be hard to see
function vsDraw() {      // whoever has just been struck is thrown aside by the blow and then sways on his feet, slowly
  const e = P.stand, on = e && e.fires && e.fires.length && P.hp > 0, hit = (P.stunT > 0 || P.held) && P.state !== 'down', t = P.hurtT || 0, dx = !hit ? 0 : t < .14 && !P.held ? -P.face * 5 * Math.sin(t / .14 * Math.PI) : 2.2 * Math.sin((t - .14) * 7.5);
  if (hit) { ctx.save(); ctx.translate(Math.round(dx), 0); } if (on) burnDraw(e, false); playerDraw(); if (e && e.pois && P.hp > 0) toxinDraw(P.x, P.z, P.y, P.h, e.pois); if (P.dazeT > 0 && P.stunT > 0) dazeDraw(P.x - cam.x, P.z - P.y - P.h - 6); if (P.shockT > 0 && P.stunT > 0) shockDraw(P.x - cam.x, P.z - P.y, P.h, P.w, P.shockV); if (on) burnDraw(e, true); if (hit) ctx.restore();
}
// ---- the computer
function botInput() {
  const o = mateOf(P), v = G.vs, b = P.brain || (P.brain = BOT.make(VB.bot[P.botLevel || v.level] || VB.bot.normal)), i = v.ph === 'fight' ? BOT.think(b, { me: P, foe: o, shots: o.box.shots, aoes: o.box.aoes, mine: shots, time: G.clock, zmin: ZMIN, zmax: ZMAX, x0: cam.x, x1: cam.x + W, ult: ULT }, vsDt) : { ax: 0, az: 0 };
  if (i.jump) jumpQ = true; if (i.ult) specQ = true; if (i.dash && P.dashCd <= 0) { P.dashQ = .1; P.dashV = i.dash === 'u' || i.dash === 'd'; P.dashDir = i.dash === 'r' || i.dash === 'd' ? 1 : -1; }
  return { ax: i.ax || 0, az: i.az || 0, melee: !!i.melee, range: !!i.range, block: !!i.block, special: !!i.special };
}
let vsDt = 1 / 60;
// ---- the match
function startVersus(o) {      // o: picks [{ id, skin }, { id, skin }], mode 'bot', 'duo' or 'net' (online), level, need, stage
  hold(null); G.vs = null; enemies = []; const dev = G.dev; G.dev = false; G.test = null; $('btnTest').classList.add('hidden'); AU.resume(); AU.stopMusic(); stageIdx = o.stage; G.clock = 0; G.stop = 0; G.stopReady = 0; stats = { kills: 0, stages: 0, time: 0 }; R = null; SC = null; G.say = null;
  players = o.picks.map((p, i) => Object.assign(makePlayer(p.id, i, VB.of(p.id)), { skin: p.skin || 0 })); const [a, b] = players; b.twin = a.id === b.id && a.skin === b.skin;
  if (o.mode === 'duo') players.forEach(q => { q.ctl = ctlOf(q.i); }); else if (o.mode === 'net') players.forEach(q => { q.ctl = netCtl(q.i); }); else { b.ctl = { dev: 'bot' }; if (o.watch) a.ctl = { dev: 'bot' }; }
  G.vs = Object.assign({ need: 2, level: 'normal', wins: [0, 0], round: 0, ph: 'ready', t: 0, left: VB.time, dev, turn: 0 }, o); for (const q of players) q.stand = rivalOf(q); for (const q of players) q.rivals = [mateOf(q).stand];
  P = a; hold(a); document.body.classList.toggle('coop', o.mode === 'duo'); document.body.classList.toggle('net', o.mode === 'net'); document.body.classList.toggle('vs', true); hideScreens();
  rangeLabel(); players.forEach(q => { q.power = q.c.startPower || 0; }); ART.use(['effects', 'stage' + (stageIdx + 1)].concat(...players.map(q => artOf(q.id, q.skin)))); G.state = 'fight'; G.t = 0; vsRound(); AU.music(stageIdx, true);
}
function vsRound() {
  const v = G.vs, gap = VB.start.gap; v.round++; v.ph = 'ready'; v.t = 0; v.left = VB.time; v.said = 0; v.win = null; eshots = []; fx = []; drops = []; hazards = []; cam.x = 0; cam.shake = 0; G.fadeA = 1; G.banner = null;
  each(() => { const e = Math.min(P.powerMax, P.power * (v.round > 1 ? VB.energy.carry : 1)); resetFighter(); const right = v.meet ? P.ctl && P.ctl.dev === 'bot' && P === players[players.length - 1] : !!P.i; Object.assign(P, { x: W / 2 + (right ? gap : -gap) / 2 - (v.meet && P.i === 1 && !right ? 40 : 0), z: v.meet && !right ? laneOf(P) : 430, face: right ? -1 : 1, power: e, stunT: 0, held: false, sip: 0, cN: 0, cD: 0, freeT: 9, showT: 0, koT: 0, reT: 0, inv: 0, ghost: P.maxHp, dashCd: 0, mBuf: 0, chainT: 0, kx: 0, t: 0, brain: null, jug: false, jn: 0, fly: false, slam: false, dazeT: 0, shockT: 0, sBuf: 0, gBuf: 0, jBuf: 0, uBuf: 0, wakeT: 0, upB: 0 }); P.stand.fires = null; P.stand.pois = null; P.stand.frzT = 0; dogs = []; syncDogs(); dogs.forEach(d => { d.x = clamp(P.x - P.face * 60, 30, W - 30); d.face = P.face; }); });
}
function updVersus(dt) {
  const v = G.vs, o = v.t; v.t += dt; const at = q => o < q && v.t >= q, [a, b] = players, slow = v.ph === 'ko' && v.t < 1.1 ? .32 : 1, d = dt * slow; vsDt = d;
  if (v.ph === 'ready') {
    if (at(.35)) { const last = v.wins[0] === v.need - 1 && v.wins[1] === v.need - 1 && v.need > 1; setBanner(v.meet ? players[players.length - 1].c.name : last ? 'Final round' : 'Round ' + v.round, v.meet ? 'The challenger' : '', 1.15); AU.sfx('wave'); } if (at(1.55)) { setBanner('Fight!', '', .8); AU.sfx('gong'); v.ph = 'fight'; v.t = 0; }
  }
  const go = v.ph === 'fight', L = (v.turn ^= 1) ? players : v.meet ? players.slice().reverse() : [b, a], all = f => { for (const q of L) as(q, () => tinted(f)); };      // (they take turns at going first)
  all(() => vsStep(d, go)); all(() => spawnHue(firePal(P), () => updPerks(d)));
  all(() => { if (angels.length) updAngels(d); if (vbats.length) updVBats(d); if (motes.length || P.sipped > 0) updMotes(d); updDogs(d); updZones(d); updAoes(d); });
  for (const q of players) { if (q.stand.fires) as(q, () => spawnHue(firePal(q.stand.fireBy), () => updFire(q.stand, d))); if (q.stand.pois) updPoison(q.stand, d); if (q.stand.frzT > 0) q.stand.frzT -= d; if (q.jug && (q.y <= 0 && q.vy === 0 || q.state !== 'down')) q.jug = false; if (q.slam && q.y <= 0) { landed(q); q.slam = false; } } all(() => updShots(d)); updFx(d);
  for (const q of players) as(q, () => {
    q.ghost = q.hp > q.ghost ? q.hp : q.hp > 0 && (q.stunT > 0 || q.held || q.state === 'down') ? q.ghost : Math.max(q.hp, q.ghost - q.maxHp * .55 * d); q.showT -= d; if (q.hp <= 0) q.koT += d;
    if (q.stunT > 0 || q.held || q.state === 'down') q.freeT = 0; else if ((q.freeT += d) > VB.combo.reset) { q.cN = 0; q.cD = 0; } if (q.state === 'down' && q.y === 0 && !(q.vy > 0)) { q.cN = 0; q.cD = 0; } if (!(q.cN > 0)) q.jn = 0;
    if (go && q.c.reload && q.ammo < q.ammoMax && !(q.id === 'jane' && q.buff > 0)) { q.reT += d; if (q.reT >= q.c.reload) { q.reT = 0; q.ammo++; } }
  });
  if (go && v.meet) { duelTick(); return; }
  if (go) { const near = q => !q.held && !slips(q), dx = b.x - a.x; if (near(a) && near(b) && Math.abs(dx) < 40 && Math.abs(a.z - b.z) < 14) { const p = (40 - Math.abs(dx)) * Math.min(1, 9 * d) * .5 * (dx < 0 ? -1 : 1); a.x = clamp(a.x - p, 26, W - 26); b.x = clamp(b.x + p, 26, W - 26); } }      // nobody stands inside the other
  if (go) { v.left = Math.max(0, v.left - d); if (v.left <= 10 && Math.ceil(v.left) !== v.tick) { v.tick = Math.ceil(v.left); if (v.left > 0) AU.sfx('tick'); }
    const out = a.hp <= 0 || b.hp <= 0; if (out || v.left <= 0) { const x = a.hp / a.maxHp, y = b.hp / b.maxHp; v.win = Math.abs(x - y) < .002 ? -1 : x > y ? 0 : 1; v.ko = out; v.perfect = v.win >= 0 && players[v.win].hp >= players[v.win].maxHp - .5; v.ph = 'ko'; v.t = 0; v.tick = 0; if (v.win >= 0) v.wins[v.win]++; stats.time = G.clock; for (const q of players) { as(q, vsStop); if (q.hp <= 0 && q.state !== 'down') vsDown(q, sgn(q.x - mateOf(q).x) || 1, 230); } setBanner(out ? 'K.O.' : 'Time!', '', 1.5); AU.sfx(out ? 'ko' : 'gong'); if (out) { G.stopReady = 0; hitStop('bossDeath'); cam.shake = 14; } } }
  else if (v.ph === 'ko') {
    if (at(2.0)) { const w = v.win; setBanner(v.meet ? w === players.length - 1 ? 'You lose' : 'You win' : w < 0 ? 'Draw' : vsName(w) + (vsYou(w) ? ' win' : ' wins'), w >= 0 && v.perfect ? 'Not a scratch' : '', 1.9); if (w >= 0) { AU.sfx('win', 1, .8); as(players[w], vsPose); } }
    if (v.win >= 0) as(players[v.win], () => winTick(d)); if (v.t > (v.win >= 0 ? v.meet ? 4.6 : 5.6 : 4.1)) { if (v.meet) { duelEnd(v.win !== players.length - 1); return; } if (Math.max(...v.wins) >= v.need || v.round >= v.need * 2 + 3) vsEnd(); else vsRound(); }
  }
}
function duelTick() {      // the challenger's fight has no clock: it ends when he is down, or everybody who fights him
  const v = G.vs, b = players[players.length - 1], hs = players.slice(0, -1); for (const a of hs) { if (a.hp <= 0 && a.perks.has('stone')) { const k = G.meet.keep[a.i]; a.perks.delete('stone'); k.perks.delete('stone'); a.hp = a.maxHp * PN().stone.hp; a.inv = Math.max(a.inv, 2); a.koT = 0; AU.sfx('stoneBurst'); addFx('ring', a.x, a.z, 20, { dur: .6, col: '255,60,80', r: 160 }); addText(a.x, a.z, 90, 'Philosopher\u2019s Stone', '#ff6a7a', 17); } if (a.held || b.held || slips(a) || slips(b) || a.hp <= 0) continue; const dx = b.x - a.x; if (Math.abs(dx) < 40 && Math.abs(a.z - b.z) < 14) { const p = (40 - Math.abs(dx)) * .06 * (dx < 0 ? -1 : 1); a.x = clamp(a.x - p, 26, W - 26); b.x = clamp(b.x + p, 26, W - 26); } }
  const lost = hs.every(q => q.hp <= 0); if (b.hp > 0 && !lost) return; v.win = b.hp <= 0 && !lost ? hs.findIndex(q => q.hp > 0) : players.length - 1; v.ko = true; v.perfect = false; v.ph = 'ko'; v.t = 0; for (const q of players) { as(q, vsStop); if (q.hp <= 0 && q.state !== 'down') vsDown(q, sgn(q.x - mateOf(q).x) || 1, 230); } setBanner('K.O.', '', 1.5); AU.sfx('ko'); G.stopReady = 0; hitStop('bossDeath'); cam.shake = 14;
}
function vsStop() { if (P.hp > 0) { P.stunT = 0; P.held = false; if (P.act && P.act.prey) P.act.prey = null; if (P.act && P.act.preys) P.act.preys = []; } P.stand.fires = null; P.stand.pois = null; P.stand.frzT = 0; if (P.hp > 0 && P.act && P.act.type !== 'melee') P.act = null; P.chillT = 0; P.chillTicks = 0; vbats.forEach(b => { b.st = 'leave'; b.out = b.out || 0; b.vx = b.vx || 0; b.vy = 160; }); aoes = aoes.filter(a => a.kind === 'lava'); shots = shots.filter(s => s.type !== 'anchor' && s.type !== 'sword'); P.krk = null; }
// The winner's pose (row `win`, poses in tools/r3d/guard.py). fps = of the way into it, then its last `loop` pictures go round at `lfps`. snd: [picture, sound, pitch, loudness]
const WINS = {
  john: { fps: 8, loop: 4, lfps: 5, snd: [[2, 'unsheathe', 1]] }, jane: { fps: 17, loop: 4, lfps: 5, snd: [[1, 'rifleAir', 1.2, .7], [4, 'rifleAir', 1.3, .7], [7, 'rifleAir', 1.4, .7], [14, 'deepKick', 1.2, .6]] },
  jaggy: { fps: 7, loop: 4, lfps: 7, snd: [[2, 'claw', .85]] }, jones: { fps: 5.5, loop: 8, lfps: 5, snd: [[1, 'cloak', 1.2, .6], [4, 'thump', 1.4, .5], [5, 'book', 1.4, .5]] },
  jerome: { fps: 5.5, loop: 4, lfps: 4, snd: [[1, 'thump', 1.3, .5], [4, 'heaven', 1.1]] }, juno: { fps: 7, loop: 4, lfps: 4, snd: [[0, 'cloak', 1.4, .6], [3, 'cloak', 1, .5]] },
  jragon: { fps: 8, loop: 4, lfps: 10, snd: [[0, 'dragonWin', 1], [8, 'dragonWin', .9], [22, 'dragonWin', .96]] }, jracula: { fps: 5.5, loop: 4, lfps: 4, snd: [[1, 'cloak', 1], [3, 'cloak', 1.5, .5]] },
  jacques: { fps: 14, loop: 4, lfps: 4, snd: [[2, 'rifleSwing', 1.2, .7], [8, 'rifleSwing', 1.35, .7], [14, 'unsheathe', 1.1], [17, 'crit', 1.8, .35]] }, jupiter: { fps: 6, loop: 8, lfps: 8, snd: [[2, 'thump', 1.3, .4]] },
  jasper: { fps: 7, loop: 4, lfps: 4, snd: [[3, 'clink', 1.2, .5], [6, 'crit', 1.6, .4]] }, jackson: { fps: 9, loop: 4, lfps: 4, snd: [[4, 'rifleSwing', .9, .7], [6, 'rockHit', 1, .8]] } };
const winPic = t => { const w = WINS[P.id], n = SP[lookOf()].anims.win.frames - w.loop, k = Math.floor(t * w.fps); return k < n ? k : n + Math.floor((t - n / w.fps) * w.lfps) % w.loop; };
function vsPose() {      // the winner shows off
  if (P.hp <= 0 || P.state === 'down') return; P.act = null; P.buff = 0; P.kn = null; P.hidden = false; P.moving = false; P.leafT = 0; const o = mateOf(P); P.face = sgn(o.x - P.x); P.act = { type: 'win', t: 0, dur: 1e9, at: 2, fired: true, calm: true, n: 0 };
}
function winTick(dt) {
  const a = P.act; if (!a || a.type !== 'win') return; const w = WINS[P.id]; a.t += dt; while (a.n < w.snd.length && a.t * w.fps >= w.snd[a.n][0]) { const [, s, p, v] = w.snd[a.n++]; AU.sfx(s, (p || 1) * (P.skin && s.startsWith('cry') ? .88 : 1), v == null ? 1 : v); }
}
function winLight() {      // behind the winner: light on the raised blade, a halo of prayer
  const t = P.act.t, x = P.x - cam.x, y = P.z - P.y; if (P.id === 'john' && t > .42) { const k = Math.min(1, (t - .42) / .2), X = x + P.face * 26; glow(X, y - 132, 38 * k + 3 * Math.sin(t * 7), '255,224,130', .3); }
  if (P.id === 'jerome' && t > .8) { const k = Math.min(1, (t - .8) / .7); ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, P.z, 74 * k, 20 * k, '255,214,100', .4 * k); ctx.restore(); withHue(palOf(P), () => glow(x, y - 62, 62 * k + 3 * Math.sin(t * 3), '255,220,120', .26)); }
}
const vsYou = i => G.vs.mode === 'net' ? i === NET.me : G.vs.mode === 'bot' && !G.vs.watch && i === 0, vsName = i => vsYou(i) ? 'You' : G.vs.mode !== 'bot' ? 'Player ' + (i + 1) : players[i].c.name;
function vsEnd() {
  const v = G.vs, w = v.wins[0] === v.wins[1] ? -1 : v.wins[0] > v.wins[1] ? 0 : 1; G.state = 'over'; AU.stopMusic(); AU.sfx(w >= 0 && v.mode !== 'duo' && !vsYou(w) && !v.watch ? 'over' : 'win');
  $('veTitle').textContent = w < 0 ? 'Draw' : vsName(w) + (vsYou(w) ? ' win' : ' wins'); $('veScore').textContent = v.wins[0] + ' : ' + v.wins[1]; $('veWho').innerHTML = players.map((q, i) => `<div class="ve p${i + 1}${w === i ? ' won' : ''}">${faceHtml(q.id + sfx(q))}<b>${q.c.name}</b><span>${v.mode !== 'bot' ? 'Player ' + (i + 1) + (vsYou(i) ? ', you' : '') : i ? 'Computer, ' + VB.bot[v.level].name : 'You'}</span></div>`).join('<i>vs</i>'); paintIcons($('veWho'));
  const far = NET.on && !NET.host; $('veAgain').classList.toggle('hidden', far); $('veFight').classList.toggle('hidden', far); $('veWait').textContent = far ? 'The host chooses what comes next.' : ''; $('veMenu').textContent = NET.on ? 'Leave' : 'Main menu'; $('vsend').classList.remove('hidden'); setTimeout(() => $(far ? 'veMenu' : 'veAgain').focus(), 50); if (NET.on) netOver();
}
function vsLeave() { if (!G.vs) return; const dev = G.vs.dev; hold(null); G.vs = null; G.dev = dev; enemies = []; players = []; P = null; document.body.classList.remove('vs', 'coop', 'net'); }      // back to the campaign's rules
// ---- the menus: player 1 picks (difficulty and rounds are set on the same page) > the opponent is picked (by player 2, or by you for the computer) > the arena. Until the arena is chosen everybody can be changed
const arenas = () => B.stages.map((q, i) => i).filter(i => !B.stages[i].road);
function openVs() { VSM.on = true; VSM.mode = { solo: 'bot', duo: 'duo', net: 'net' }[MENU.who]; CP.on = false; CP.picks = []; VSM.picks = []; VSM.kept = null; if (VSM.mode !== 'duo') { openSelect(); return; } const seen = store.get('duo', '') !== ''; openCoop(); if (seen && coopReady()) openSelect(); }      // (two players: first who plays with what, unless that is known)
function saveVs() { store.set('vs', ['', VSM.level, VSM.need, VSM.stage].join(',')); drawVsTop(); drawVs(); }
const vsRow = (id, list, now, f) => { const key = document.activeElement && $(id).contains(document.activeElement) ? document.activeElement.dataset.v : null; $(id).innerHTML = list.map(([v, n]) => `<button class="btn sec${String(v) === String(now) ? ' on' : ''}" data-v="${v}" aria-pressed="${String(v) === String(now)}">${n}</button>`).join(''); $(id).querySelectorAll('button').forEach(b => b.addEventListener('click', () => { f(b.dataset.v); saveVs(); })); const k = key != null && $(id).querySelector(`[data-v="${key}"]`); if (k) k.focus(); };
function drawVsTop() {      // above the fighters: how good the computer is, and how long the match lasts. Online the host sets it
  vsRow('vsLevel', Object.entries(VB.bot).map(([k, q]) => [k, q.name]), VSM.level, v => { VSM.level = v; }); vsRow('vsNeed', VB.rounds.map(n => [n, String(n)]), VSM.need, v => { VSM.need = +v; });
  $('vsBox').classList.toggle('hidden', !VSM.on || NET.on && !NET.host); $('vsLevRow').classList.toggle('hidden', VSM.mode !== 'bot');
}
function drawVs() {
  if (!arenas().includes(VSM.stage)) VSM.stage = -1; const P2 = NET.on ? NET.picks : VSM.picks, nm = q => q ? B.players[q.id].name : '';
  vsRow('vsArena', [[-1, 'Random'], ...arenas().map(i => [i, B.stages[i].name])], VSM.stage, v => { VSM.stage = +v; if (G.screen === 'versus') setTimeout(vsBegin, 0); }); $('vsWho').textContent = P2[0] && P2[1] ? nm(P2[0]) + ' vs ' + nm(P2[1]) : '';
  $('vsCh1').textContent = VSM.mode === 'duo' ? 'Change Player 1' : 'Change your Fighter'; $('vsCh2').textContent = VSM.mode === 'duo' ? 'Change Player 2' : 'Change opponent'; $('vsCh2').classList.toggle('hidden', NET.on);
}
function vsTwin() { const [a, b] = VSM.picks; if (!b) return; b.skin = wears(b.id); if (a.id === b.id && a.skin === b.skin && skinOpen(b.id)) b.skin = 1 - b.skin; }      // two of the same: the second one comes in his other look
function vsPick(id) {
  if (VSM.picks.length > 1 || G.state !== 'title') return; AU.resume(); AU.sfx('pick'); VSM.picks.push({ id, skin: wears(id) }); if (VSM.kept) { VSM.picks.push(VSM.kept); VSM.kept = null; }
  vsTwin(); CP.picks = VSM.picks.map(q => q.id); if (VSM.picks.length < 2) { drawPicks(); return; } showScreen('versus');
}
function vsChange(i) {      // from the arena back to the fighters: this one is chosen anew, the other one stays
  if (G.screen !== 'versus') return; if (NET.on) { netBack(); return; } VSM.kept = i ? null : VSM.picks[1]; VSM.picks.length = i ? 1 : 0; CP.picks = VSM.picks.map(q => q.id); openSelect();
}
function vsBegin() { if (NET.on) { netStart(); return; } if (VSM.picks.length < 2) return; const L = arenas(); CP.picks = []; startVersus({ mode: VSM.mode, level: VSM.level, need: VSM.need, stage: VSM.stage < 0 ? pick(L) : VSM.stage, picks: VSM.picks }); }
function bindVs() {
  const [, l, n, a] = store.get('vs', '').split(','); if (VB.bot[l]) VSM.level = l; if (VB.rounds.includes(+n)) VSM.need = +n; if (a !== undefined && a !== '' && B.stages[+a]) VSM.stage = +a;
  $('vsCh1').addEventListener('click', () => vsChange(0)); $('vsCh2').addEventListener('click', () => vsChange(1));
  $('tSelRnd').addEventListener('click', () => chooseCard(pick(HEROES.filter(canPick)))); $('veAgain').addEventListener('click', () => { if (NET.on) { netAgain(); return; } vsLeave(); if (VSM.mode === 'duo') CP.on = true; vsBegin(); }); $('veMenu').addEventListener('click', toMenu);
  $('veFight').addEventListener('click', () => { if (NET.on) { netLobby('select'); return; } vsLeave(); $('vsend').classList.add('hidden'); G.state = 'title'; stageIdx = 0; useArt(); VSM.picks = []; VSM.kept = null; CP.picks = []; if (VSM.mode === 'duo') CP.on = true; openSelect(); });
}
// ---- what is on the screen: player 1 on the left, the other one mirrored, the clock and the rounds in the middle
function hudVersus() {
  if (G.vs.meet) { hudDuel(); return; }
  const k = PT ? 1.5 : 1, w = W / k; ctx.save(); ctx.scale(k, k); each(() => vsSide(w, H / k, PT)); const v = G.vs, t = Math.ceil(v.left), low = v.ph === 'fight' && t <= 10; text(String(t), w / 2, PT ? 40 : 46, PT ? 30 : 36, low && Math.floor(G.clock * 4) % 2 ? '#ff5a4a' : '#e8dfc6', 'center', '900');
  for (const i of [0, 1]) for (let n = 0; n < v.need; n++) { const x = w / 2 + (i ? 1 : -1) * (PT ? 24 : 30) + (i ? 1 : -1) * n * 15, y = PT ? 54 : 62, on = v.wins[i] > n; ctx.fillStyle = '#0b0810'; ctx.beginPath(); ctx.arc(x, y, 6.5, 0, 7); ctx.fill(); ctx.fillStyle = on ? PCOL[i] : '#4a3a44'; ctx.beginPath(); ctx.arc(x, y, 4.5, 0, 7); ctx.fill(); }
  ctx.restore();
}
function hudDuel() {      // one player: both sides, as in Versus, without clock and rounds. Two: their own bars, and his in the middle
  const k = PT ? 1.5 : 1, w = W / k, b = players[players.length - 1]; ctx.save(); ctx.scale(k, k); if (players.length < 3) each(() => vsSide(w, H / k, PT)); else { players.slice(0, 2).forEach(q => as(q, () => hudSide(w, H / k, PT))); text(b.c.name, w / 2, 23, 15, '#ff9a8a', 'center'); bar(w / 2 - 150, 30, 300, 12, b.hp / b.maxHp, '#a02a3a'); } ctx.restore();
}
function vsSide(W, H, pt) {
  const R_ = P.i === 1, bot = P.ctl && P.ctl.dev === 'bot', mid = pt ? 34 : 44, fw = pt ? 44 : 64, bx0 = 12 + fw + 8, bw = W / 2 - mid - bx0, bx = R_ ? W - bx0 - bw : bx0, fx0 = R_ ? W - 12 - fw : 12, al = R_ ? 'right' : 'left', nx = R_ ? bx + bw : bx, c1 = PCOL[P.i], fr = P.hp / P.maxHp, bh = pt ? 14 : 20, y = 26;
  ctx.fillStyle = 'rgba(0,0,0,.65)'; ctx.fillRect(fx0, 8, fw, fw); ctx.fillStyle = P.flash > 0 ? '#ff5a4a' : c1; ctx.fillRect(fx0 + 2, 10, fw - 4, fw - 4); drawSpr('portraits', hurtFace(), FACES.indexOf(faceOf()), fx0 + fw / 2, 8 + fw / 2, R_, Object.assign(pt ? { scale: PX * .68 } : {}, P.hp <= 0 ? { tint: 'rgba(20,14,24,.78)' } : P.flash > 0 ? { tint: 'rgba(220,30,30,.45)' } : {}));
  text(P.c.name + (bot && !G.vs.meet ? '  \u00B7  ' + 'Computer' : ''), nx, 20, pt ? 13 : 16, c1, al);
  const part = (f, col, y0, h) => { const q = Math.round(bw * clamp(f, 0, 1)); ctx.fillStyle = col; ctx.fillRect(R_ ? bx : bx + bw - q, y0, q, h); };      // both bars run dry towards the outside, away from the clock ... the full end is in the middle
  ctx.fillStyle = 'rgba(0,0,0,.65)'; ctx.fillRect(bx - 2, y - 2, bw + 4, bh + 4); part(P.ghost / P.maxHp, '#e8c9a0', y, bh); part(fr, fr < .25 ? '#e0303c' : '#b8283a', y, bh); ctx.fillStyle = 'rgba(255,255,255,.13)'; part(fr, 'rgba(255,255,255,.13)', y, 4); if (!pt) text(Math.ceil(P.hp) + ' / ' + Math.ceil(P.maxHp), R_ ? bx + bw - 6 : bx + 6, y + 15, 13, '#fff', al);
  const ey = y + bh + 7, eh = pt ? 7 : 10, ew = Math.round(bw * .72), ex = R_ ? bx + bw - ew : bx; if (P.id === 'jones') spellBar(ex, ey, ew, eh); else { bar(ex, ey, ew, eh, P.power / P.powerMax, P.ready ? (Math.floor(G.clock * 6) % 2 ? '#ffe27a' : '#e0a13a') : '#3a7bd5'); lackBar(ex, ey, ew, eh); }
  const ty = ey + eh + (pt ? 13 : 16), fs = pt ? 11 : 13; let line = '', col = '#ffe27a';
  if (P.id === 'jones' && P.buff > 0) { line = 'Spell sword'; col = '#7ab8ff'; } else if (P.id === 'jones' && P.chillT > 0) { line = 'Blizzard'; col = '#a8e0ff'; } else if (P.leafT > 0) { line = 'Nature shield'; col = '#8fdc5a'; } else if (P.id === 'jones') line = spellsLeft() ? spellsLeft() + (spellsLeft() > 1 ? ' SPELLS READY' : ' SPELL READY') + keyTag('special') : ''; else if (P.buff > 0) { line = buffName(); col = '#e0a13a'; } else if (P.ready) line = 'ULTIMATE READY' + keyTag('special');
  const u = P.id === 'jones' && P.chillT > 0 && P.buff <= 0 ? P.chillT / P.chillMax : P.buff > 0 ? P.buff / P.buffMax : 0; if (u > 0) bar(R_ ? bx + bw - ew : bx, ey + eh + 3, ew, 3, u, col);
  let own = ''; if (P.id === 'jaggy') own = P.cmdCd > 0 ? 'Command ' + P.cmdCd.toFixed(1) + 's' : 'Command ready'; else if (P.id === 'jracula') own = 'Bloodthirst ' + Math.round(thirst() * 100) + '%'; else if (P.c.ammo > 0) own = (P.id === 'juno' ? 'Shuriken ' : P.id === 'john' ? 'Bolts ' : 'Bullets ') + (P.id === 'jane' && P.buff > 0 ? '\u221E' : P.ammo + ' / ' + P.ammoMax);
  if (own) text(own, nx, ty, fs, P.c.ammo > 0 && P.ammo === 0 && !(P.buff > 0) ? '#ff6a5a' : '#c9bda0', al); if (line) text(line, nx, ty + (own ? fs + 5 : 0), fs, col, al);
  const o = mateOf(P); if (o.showT > 0 && o.showN > 1) { const q = Math.min(1, o.showT / .3); ctx.globalAlpha = q; text(o.showN + ' hits', R_ ? W - 16 : 16, pt ? 150 : devNow() === 'touch' ? 132 : 172, pt ? 24 : 30, c1, al, 'italic 900'); ctx.globalAlpha = 1; }
  if (!bot && devNow() !== 'far') drawMoves(H, R_);
}
// ------------------------------------------------------------------ ONLINE: two computers, one game
// Both computers run the whole game, step by step, 60 steps a second. All that travels between them is what the two players press in each step: with the same presses, the same dice (NET.seed) and the same arithmetic (EXACT) both come to the same result, so there is nothing else to send. The line itself is js/net.js.
// Everybody plays `delay` steps behind his own hands, so that his presses have time to arrive on the other side. If they have not, the game waits for them. Twice a second both compare a checksum; should they ever differ, the host's run is taken over and the wave (or round) starts again.
// The menus: the host chooses the mode and its settings, everybody chooses his own fighter on his own screen.
const NBNet = window.NBNet, NET = { lock: [], hisLock: [], on: false, host: false, me: 0, ui: 'start', code: '', msg: '', bad: false, room: null, picks: [null, null], skins: [0, 0], play: false, step: false, run: 0, seed: 1, f: 0, delay: 3, sent: 0, ackd: 0, got: 0, his: 0, acc: 0, hit: 0, cmd: 0, mine: [], theirs: [], stall: 0, tail: 0, over: false, menu: null, sums: new Map(), sums2: new Map(), wait: 0, extra: 0, resync: 0 };
// sine and company, written out. Browsers are free to round them differently in the last digit, and after a minute that would be two different games. + - * / and the square root are the same everywhere
const EXACT = (() => {
  const S = [-1.66666666666666324348e-01, 8.33333333332248946124e-03, -1.98412698298579493134e-04, 2.75573137070700676789e-06, -2.50507602534068634195e-08, 1.58969099521155010221e-10], C = [4.16666666666666019037e-02, -1.38888888888741095749e-03, 2.48015872894767294178e-05, -2.75573143513906633035e-07, 2.08757232129817482790e-09, -1.13596475577881948265e-11];
  const A = [3.33333333333329318027e-01, -1.99999999998764832476e-01, 1.42857142725034663711e-01, -1.11111104054623557880e-01, 9.09088713343650656196e-02, -7.69187620504482999495e-02, 6.66107313738753120669e-02, -5.83357013379057348645e-02, 4.97687799461593236017e-02, -3.65315727442169155270e-02, 1.62858201153657823623e-02];
  const poly = (c, z) => { let r = 0; for (let i = c.length - 1; i >= 0; i--) r = r * z + c[i]; return r; }, ks = x => { const z = x * x; return x + x * z * poly(S, z); }, kc = x => { const z = x * x; return 1 - z * .5 + z * z * poly(C, z); }, red = (x, f) => { const n = Math.round(x * .6366197723675814); return f(x - n * 1.5707963267341256 - n * 6.077100506506192e-11, n & 3); };
  const sin = x => x - x !== 0 ? NaN : red(+x, (r, q) => q === 0 ? ks(r) : q === 1 ? kc(r) : q === 2 ? -ks(r) : -kc(r)), cos = x => x - x !== 0 ? NaN : red(+x, (r, q) => q === 0 ? kc(r) : q === 1 ? -ks(r) : q === 2 ? -kc(r) : ks(r));
  const core = x => { const z = x * x; return x - x * z * poly(A, z); }, at = x => x > 2.414213562373095 ? 1.5707963267948966 - core(1 / x) : x > .41421356237309503 ? .7853981633974483 + core((x - 1) / (x + 1)) : core(x), atan = x => x < 0 ? -at(-x) : at(x);
  const atan2 = (y, x) => { y = +y; x = +x; if (y !== y || x !== x) return NaN; if (y === 0) return x < 0 || Object.is(x, -0) ? Object.is(y, -0) ? -Math.PI : Math.PI : y; if (x === 0) return y > 0 ? 1.5707963267948966 : -1.5707963267948966; const a = atan(Math.abs(y / x)), r = x < 0 ? Math.PI - a : a; return y < 0 ? -r : r; };
  const two = k => { let v = 1, b = k < 0 ? .5 : 2; for (k = Math.abs(k); k; k >>= 1) { if (k & 1) v *= b; b *= b; } return v; };
  const exp = x => { x = +x; if (x !== x) return NaN; if (x > 709.7) return Infinity; if (x < -740) return 0; const k = Math.round(x * 1.4426950408889634), r = x - k * .6931471803691238 - k * 1.9082149292705877e-10; let s = 1; for (let i = 17; i > 0; i--) s = 1 + s * r / i; return s * two(k); };
  const log = x => { x = +x; if (!(x > 0)) return x === 0 ? -Infinity : NaN; if (x === Infinity) return x; let k = 0; while (x > 1.4142135623730951) { x *= .5; k++; } while (x < .7071067811865476) { x *= 2; k--; } const s = (x - 1) / (x + 1), z = s * s; let r = 0; for (let i = 25; i > 0; i -= 2) r = r * z + 1 / i; return 2 * s * r + k * .6931471803691238 + k * 1.9082149292705877e-10; };
  const pow = (x, y) => { x = +x; y = +y; if (y === 0) return 1; if (x !== x || y !== y) return NaN; const n = Math.abs(y); if (n <= 1024 && n === Math.floor(n)) { let v = 1, b = x; for (let k = n; k; k >>= 1) { if (k & 1) v *= b; b *= b; } return y < 0 ? 1 / v : v; } if (x === 0) return y > 0 ? 0 : Infinity; return x < 0 ? NaN : y === .5 ? Math.sqrt(x) : exp(y * log(x)); };
  const hypot = (...a) => { let s = 0; for (const v of a) s += v * v; return Math.sqrt(s); };
  const E = { sin, cos, tan: x => sin(x) / cos(x), atan, atan2, exp, log, pow, hypot, random() { if (!NET.step) return own.random(); let t = NET.seed = NET.seed + 0x6D2B79F5 | 0; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; } }, own = {}; for (const k in E) own[k] = Math[k];      // (inside a step the dice are the shared ones; for pictures and sounds they are everybody's own)
  return { E, own, on() { for (const k in E) Math[k] = E[k]; }, off() { for (const k in E) Math[k] = own[k]; } };
})();
const netCtl = i => ({ dev: 'net', me: i === NET.me });
// ---- the buttons. One step = 5 bytes: what is held, what was pressed, the stick (x, z) in eighths, and a choice made in a menu
const NBIT = [['jump', 1], ['special', 2], ['dash', 4], ['melee', 8], ['range', 16]], NBUF = 512, NOIN = { ax: 0, az: 0, h: 0 };
function netPress(a) { const b = NBIT.find(q => q[0] === a); if (b && !G.paused) NET.hit |= b[1]; }
function netSample() {
  const on = a => IN.held(keys, a) || IN.padHeld(a), st = IN.state, e = v => Math.round(clamp(v, -1, 1) * 8) + 8, h = NET.hit; NET.hit = 0; const c = NET.cmd; NET.cmd = 0;
  return [(on('melee') || tch.melee || h & 8 ? 1 : 0) | (on('range') || tch.range || h & 16 ? 2 : 0) | (on('block') || tch.block ? 4 : 0) | (on('special') || tch.special ? 8 : 0), h, e(on('right') - on('left') + tch.ax + st.ax), e(on('down') - on('up') + tch.az + st.az), c];
}
function netInput() { const n = P.ni || NOIN, tm = tapMQ, tr = tapRQ; tapMQ = tapRQ = false; return { ax: n.ax, az: n.az, melee: !!(n.h & 1) || tm, range: !!(n.h & 2) || tr, block: !!(n.h & 4), special: !!(n.h & 8) }; }
function netFeed() { while (NET.sent < NET.f + NET.delay) NET.mine[NET.sent++ % NBUF] = netSample(); }
function netFlush() {      // everything he has not confirmed yet, again and again: a packet that gets lost does not matter
  const a = NET.ackd, n = Math.min(250, NET.sent - a), b = new Uint8Array(14 + n * 5), v = new DataView(b.buffer); b[0] = NET.run; v.setUint32(1, a); v.setUint32(5, NET.got); v.setUint32(9, NET.f); b[13] = n; for (let i = 0; i < n; i++) b.set(NET.mine[(a + i) % NBUF], 14 + i * 5); NBNet.fast(b);
}
function netFast(b) {
  if (b.length < 14 || b[0] !== NET.run) return; const v = new DataView(b.buffer, b.byteOffset, b.length), from = v.getUint32(1); NET.ackd = Math.max(NET.ackd, Math.min(NET.sent, v.getUint32(5))); NET.his = Math.max(NET.his, v.getUint32(9));
  for (let i = 0; i < b[13]; i++) if (from + i === NET.got) { NET.theirs[NET.got % NBUF] = b.slice(14 + i * 5, 19 + i * 5); NET.got++; }
}
// ---- the clock: called once for every picture instead of update()
const netArt = () => G.state === 'meet' && G.meet && G.meet.list[G.meet.i] && ('to' in G.meet.list[G.meet.i] || G.meet.list[G.meet.i].art) ? ART.ready(meetArt()) : !(NET.f === 0 || G.state === 'stagecard' && G.cardSet && G.t >= 3.2) || ART.ready(G.vs ? ['effects', 'stage' + (stageIdx + 1)].concat(...players.map(q => artOf(q.id, q.skin))) : stageArt(stageIdx).concat(...players.map(q => artOf(q.id, q.skin))));      // both wait until the pictures of the stage are there
function netTick(dt) {
  if (G.paused) { netFlush(); return; } netFeed(); const ahead = NET.f - NET.his - Math.min(12, NBNet.rtt * .03); NET.acc = Math.min(8, NET.acc + dt * 60 * (ahead > 1.6 ? .94 : 1)); let n = 0;      // whoever is ahead walks a little slower, so that the waiting is shared
  while (NET.acc >= .999 && n++ < 6) { if (NET.got <= NET.f || !netArt()) { NET.acc = Math.min(NET.acc, 1); NET.stall += dt; if (NET.stall < .5) NET.wait += dt; break; } netStep(); NET.acc--; NET.stall = 0; if (!NET.play) break; netFeed(); }
  netFlush();
}
function netStep() {
  NET.step = true;
  try {
    const A = [NET.mine[NET.f % NBUF], NET.theirs[NET.f % NBUF]]; if (NET.me) A.reverse();
    players.forEach((q, i) => { const b = A[i]; if (!b) return; q.ni = { h: b[0], ax: (b[2] - 8) / 8, az: (b[3] - 8) / 8 }; for (const [a, k] of NBIT) if (b[1] & k) press(a, i); if (b[4] && G.state === 'reward' && G.picker === q) pickReward(b[4] - 1); if (b[4] && G.state === 'map' && i === 0) choosePlace(b[4] - 1); if (b[4] && G.state === 'meet' && i === 0) meetPick(b[4] - 1); });
    update(1 / 60); const m = !['intro', 'fight', 'advance', 'dying', 'stagecard'].includes(G.state); if (m !== NET.menu) { NET.menu = m; each(() => { jumpQ = specQ = false; }); }
  } finally { NET.step = false; }
  NET.f++; if (NET.f % 30 === 0) netSum(); if (NET.f % 90 === 0) netPace(); if (G.state === 'over') { NET.play = false; NET.tail = 4; NBNet.send({ t: 'over', run: NET.run }); }
}
const netDelay = () => clamp(Math.ceil((NBNet.rtt / 2 + 9) / 16.7) + 1 + Math.round(NET.extra), 2, 14);
function netPace() { NET.extra = clamp(NET.extra + (NET.wait > .3 ? 2 : NET.wait > .1 ? 1 : -.12), 0, 9); NET.wait = 0; NET.delay += clamp(netDelay() - NET.delay, -1, 2); }      // as little delay as the line allows. Whenever the game had to wait for the other one, a little more, which wears off again while all goes well
// ---- are the two games still the same?
const F64 = new Float64Array(1), U32 = new Uint32Array(F64.buffer);
function netSum() {
  let h = 0x811c9dc5; const add = v => { F64[0] = +v || 0; h = Math.imul(h ^ U32[0], 0x01000193); h = Math.imul(h ^ U32[1], 0x01000193); }; add(NET.seed); add(G.clock); for (const q of players) for (const k of ['x', 'z', 'y', 'hp', 'power', 'ammo']) add(q[k]); if (!G.vs) for (const e of enemies) { add(e.x); add(e.z); add(e.hp); }
  h >>>= 0; NET.sums.set(NET.f, h); NET.sums.delete(NET.f - 600); NBNet.send({ t: '#', r: NET.run, f: NET.f, h }); netCompare(NET.f);
}
function netCompare(f) { const a = NET.sums.get(f), b = NET.sums2.get(f); if (a == null || b == null) return; NET.sums2.delete(f); if (a !== b && NET.host && NET.play) { NET.resync++; const o = { t: 'sync', run: NET.run + 1 & 255, seed: netDice(), snap: netSnap() }; NBNet.send(o); netRestore(o); } }
function netSnap() {
  if (G.vs && !G.vs.meet) return { wins: G.vs.wins, round: G.vs.round, power: players.map(q => q.power) };
  if (G.meet) return Object.assign({}, G.meetSave, { at: 'meet', meet: G.meet.kind }); return runSnap();
}
function runSnap() {
  return { stage: stageIdx, depth: G.depth, route: JSON.parse(JSON.stringify(G.route)), way: G.way, wayT: G.wayT, round, boss: !!(R && R.boss) || G.state === 'entrance', at: G.state, kind: G.rewardKind, turns: G.state === 'reward' && G.picker ? [{ q: G.picker, own: !!G.own }, ...G.turns].map(t => [t.q.i, t.own ? 1 : 0]) : null, next: G.nextStage, clock: G.clock, stats: Object.assign({}, stats), ps: players.map(q => ({ up: Object.assign({}, q.up), perks: [...q.perks], seen: [...q.seen], offer: q.offer, minors: Object.assign({}, q.minors), boon: q.boon || null, boonNext: q.boonNext || null, fullNext: !!q.fullNext, sk: [...q.sk], hp: q.out ? 0 : q.hp / q.maxHp, power: q.power, ammo: q.ammo, kills: q.kills })) };
}
function netRestore(o) {
  const s = o.snap, L = NET.last, ids = L.picks.map(p => p.id); clearGame(); netZero(o); NET.play = NET.step = true; VSM.on = L.vs;      // everything is built anew, on both sides: the two were not at the same step, so whatever is kept from before would be the next difference
  try {
    if (L.vs) { startVersus({ mode: 'net', need: L.need, stage: L.stage, picks: L.picks }); G.vs.wins = s.wins; G.vs.round = s.round - 1; players.forEach((q, i) => { q.power = s.power[i]; }); vsRound(); return; }
    beginRun(ids);
    $('reward').classList.add('hidden'); G.banner = null; G.say = null; G.picker = null; G.clock = s.clock; stats = s.stats; stageIdx = s.stage; G.depth = s.depth; G.route = JSON.parse(JSON.stringify(s.route)); closeMap(); players.forEach((q, i) => { const p = s.ps[i]; q.up = p.up; q.perks = new Set(p.perks); q.seen = new Set(p.seen); q.offer = p.offer; q.minors = p.minors; q.sk = new Set(p.sk || []); q.kills = p.kills; q.boon = p.boon; q.boonNext = p.boonNext; q.fullNext = p.fullNext; }); resetStage(); if (s.at === 'meet') { startMeet(s.meet); return; }
    if (s.at === 'stagecard') { beginCard(s.next); return; } if (s.at === 'map') { openMap(); G.way = s.way; G.wayT = s.wayT; return; }
    round = s.round; cam.x = round * LOCK; players.forEach((q, i) => as(q, () => { const p = s.ps[i]; P.x += cam.x + 60; P.hp = Math.max(P.maxHp * .5, P.maxHp * p.hp); P.power = p.power; P.ammo = p.ammo; dogs.forEach(d => { d.x += cam.x + 60; }); })); if (s.at === 'reward') { R = { boss: s.kind !== 'minor' }; openReward(s.kind, s.turns && s.turns.map(([i, own]) => ({ q: players[i], own: !!own }))); } else if (s.boss) beginEntrance(); else { AU.music(stageIdx, false); startRound(); }
  } finally { NET.step = false; }
}
const netDice = () => EXACT.own.random() * 4294967296 | 0;
function netZero(o) { Object.assign(NET, { run: o.run, seed: o.seed, f: 0, sent: 0, ackd: 0, got: 0, his: 0, acc: 0, hit: 0, cmd: 0, stall: 0, wait: 0, tail: 0, over: false, menu: null }); NET.sums.clear(); NET.sums2.clear(); NET.delay = netDelay(); G.stop = 0; G.stopReady = 0; noiseT = 0; }
// ---- starting a match, on both computers
function netStart() {
  if (!NET.on || !NET.host || NET.play || !NET.picks[0] || !NET.picks[1]) return; const L = arenas(); netBegin(NET.last = { t: 'start', run: NET.run + 1 & 255, seed: netDice(), vs: VSM.on, picks: NET.picks, diff: G.diff, need: VSM.need, stage: VSM.stage < 0 ? pick(L) : VSM.stage, lock: SAVE.locked().length ? SAVE.locked() : NET.hisLock }, true);
}
function netBegin(o, tell) {
  if (tell) NBNet.send(o); clearGame(); netZero(o); NET.last = o; NET.lock = (o.lock || []).filter(k => HEROES.includes(k)); NET.skins = o.picks.map(p => p.skin); NET.play = NET.step = true; G.diff = o.diff; VSM.on = o.vs; if (o.vs) VSM.need = o.need;
  try { if (o.vs) startVersus({ mode: 'net', need: o.need, stage: o.stage, picks: o.picks }); else beginRun(o.picks.map(p => p.id)); } finally { NET.step = false; }
}
function netAgain() {      // the host wants a rematch. The other computer may still be a few steps behind
  if (!NET.host || !NET.last) return; if (!NET.over) { setTimeout(() => { if (NET.on && G.state === 'over') netAgain(); }, 80); return; } const o = NET.last; netBegin({ t: 'start', run: NET.run + 1 & 255, seed: netDice(), vs: o.vs, picks: o.picks, diff: o.diff, need: o.need, stage: VSM.stage < 0 ? pick(arenas()) : o.stage, lock: SAVE.locked().length ? SAVE.locked() : NET.hisLock }, true);
}
function netOver() { NET.picks = [null, null]; }
// ---- the room: between two matches
function netLobby(at) {      // back to the choices. The host decides, the other one follows
  const vs = VSM.on; clearGame(); MENU.who = 'net'; NET.picks = [null, null]; if (!NET.host) { netRoom(); return; } if (at === 'select') { VSM.on = vs; VSM.mode = 'net'; openSelect(); } else showScreen('mode');
}
function netShare() { if (NET.on && NET.host && G.state === 'title') NBNet.send({ t: 'room', at: G.screen, vs: VSM.on, diff: G.diff, picks: NET.picks }); }
function netRoom() {      // the other one's screen shows what the host is doing
  const o = NET.room; if (!NET.on || NET.host || G.state !== 'title') return; if (!o || o.at !== 'select' && !(o.at === 'versus' && o.vs)) { VSM.on = false; NET.picks = [null, null]; NET.ui = 'room'; if (G.screen !== 'online') showScreen('online'); else drawOnline(); return; }
  VSM.on = o.vs; VSM.mode = 'net'; NET.picks = o.picks.slice(); if (G.screen !== 'select') { G.diff = o.diff; openSelect(); } else { if (G.diff !== o.diff) pickDiff(o.diff); drawPicks(); }
}
function netPick(id) {
  const his = NET.picks[1 - NET.me]; if (!VSM.on && his && his.id === id) { shake($('cards').querySelector(`.card[data-id="${id}"]`)); return; } AU.resume(); AU.sfx('pick'); NET.picks[NET.me] = { id, skin: wears(id) }; showMoves(id); drawPicks(); if (NET.host) { netShare(); netReady(); } else NBNet.send({ t: 'pick', p: NET.picks[NET.me], lock: SAVE.locked() });
}
function netReady() {      // both have chosen: the campaign begins, in Versus the host still chooses the arena
  if (!NET.picks[0] || !NET.picks[1]) return; if (!VSM.on) { setTimeout(netStart, 450); return; }
  setTimeout(() => { if (NET.on && NET.host && VSM.on && G.state === 'title' && G.screen === 'select' && NET.picks[0] && NET.picks[1]) showScreen('versus'); }, 350);
}
function netPicks() {
  const me_ = NET.me, a = NET.picks[me_], b = NET.picks[1 - me_]; $('select').dataset.p = me_ + 1; $('selTitle').textContent = a ? b ? VSM.on && !NET.host ? 'The host is choosing the arena' : 'Get ready' : 'Waiting for the other player' : 'Choose your Fighter'; $('tSelBack').textContent = a ? 'Change ' + B.players[a.id].name : 'Back';
  $('cards').querySelectorAll('.card').forEach(c => { const id = c.dataset.id, gone = !!b && b.id === id && !VSM.on; for (const i of [0, 1]) c.classList.toggle('t' + (i + 1), !!NET.picks[i] && NET.picks[i].id === id); c.classList.toggle('taken', gone); c.tabIndex = gone || !canPick(id) ? -1 : 0; }); showMoves(a ? a.id : INFO.id);
}
function netBack() { if (NET.picks[NET.me]) { NET.picks[NET.me] = null; if (G.screen === 'versus') showScreen('select'); if (NET.host) netShare(); else NBNet.send({ t: 'pick', p: null }); drawPicks(); return; } if (NET.host) { NET.picks = [null, null]; leaveVs(); } else { netLeave(); showScreen('online'); } }
function netMsg(o) {
  if (o.t === '#') { if (o.r === NET.run) { NET.sums2.set(o.f, o.h); netCompare(o.f); } return; } if (o.t === 'pause') { if (NET.play) setPaused(!!o.v, true); return; } if (o.t === 'over') { if (o.run === NET.run) NET.over = true; return; }
  if (o.t === 'pick' && NET.host) { const p = o.p; if (Array.isArray(o.lock)) NET.hisLock = o.lock.filter(k => HEROES.includes(k)); if (G.state !== 'title' || G.screen !== 'select' && G.screen !== 'versus') return; if (!p) NET.picks[1] = null; else if (HEROES.includes(p.id) && (VSM.on || !NET.picks[0] || NET.picks[0].id !== p.id)) NET.picks[1] = { id: p.id, skin: p.skin ? 1 : 0 }; if (G.screen === 'versus') { if (NET.picks[1]) drawVs(); else showScreen('select'); } drawPicks(); netShare(); netReady(); return; }
  if (NET.host) return; if (o.t === 'room') { NET.room = o; if (G.vs && G.state === 'over') netLobby(); else netRoom(); } else if (o.t === 'start' && o.picks) netBegin(o); else if (o.t === 'sync' && NET.play) { NET.resync++; netRestore(o); }
}
// ---- hosting, joining, leaving
function netSay(t, bad) { NET.msg = t; NET.bad = !!bad; if (G.screen === 'online') drawOnline(); }
function drawOnline() {
  const u = NET.ui; $('olStart').classList.toggle('hidden', u !== 'start'); $('olWait').classList.toggle('hidden', u !== 'wait'); $('olShow').textContent = NET.code; $('olCopy').textContent = 'Copy code'; $('olMsg').textContent = u === 'room' ? 'You are connected. The host is choosing what to play.' : NET.msg; $('olMsg').classList.toggle('bad', NET.bad && u !== 'room'); $('olBack').textContent = u === 'start' ? 'Back' : u === 'room' ? 'Leave' : 'Cancel';
}
function netOpen(code) {
  const host = code == null; NET.ui = 'busy'; netSay(host ? 'Opening a game\u2026' : 'Looking for the game\u2026');
  NBNet.open(code, {
    code(c) { NET.code = c; NET.ui = 'wait'; netSay('Send this code to your friend and keep this screen open.'); AU.sfx('pickup'); },
    up() { Object.assign(NET, { on: true, host, me: host ? 0 : 1, room: null, picks: [null, null], ui: 'room', msg: '', bad: false, last: null, extra: 0, resync: 0 }); EXACT.on(); G.dev = false; AU.sfx('ready'); MENU.who = 'net'; if (host) showScreen('mode'); else netRoom(); },
    msg: netMsg, fast: netFast, down: netDown, fail(t) { NET.ui = 'start'; netSay(t, true); AU.sfx('empty'); }
  });
}
function netLeave() { NBNet.close(); netOff(); NET.msg = ''; NET.bad = false; }
function netOff() { if (NET.on) { EXACT.off(); G.diff = store.get('diff', 'normal'); } Object.assign(NET, { on: false, host: false, me: 0, ui: 'start', play: false, step: false, room: null, picks: [null, null], tail: 0 }); }
function netDown(t) {      // he is gone. A match against him is over; the campaign goes on with whoever is left
  const play = NET.play, i = NET.me, over = G.state === 'over', diff = G.diff; if (G.paused) setPaused(false, true); netOff(); NET.msg = t; NET.bad = true;
  if (play && (!G.vs || G.vs.meet)) { G.diff = diff; netAlone(i); return; } if (over && !G.vs) { $('btnAgain').textContent = G.won ? 'Main menu' : 'Fight again'; return; } clearGame(); MENU.who = 'net'; showScreen('online'); drawOnline(); AU.sfx('empty');
}
function netAlone(i) {
  const M = G.meet; if (M) { $('reward').classList.add('hidden'); if (M.keep) duelOff(); players.forEach((o, k) => { o.hp = Math.max(1, o.hp); o.out = false; const p = G.meetSave.ps[k]; o.up = Object.assign({}, p.up); o.perks = new Set(p.perks); o.minors = Object.assign({}, p.minors); as(o, recalc); }); }
  const q = players[i], o = players[1 - i]; if (!q || q.out || q.hp <= 0) { finish(false); return; } if (o.latch) as(o, () => detach(o.latch)); hold(null); const c = G0.coop; q.ctl = null; q.i = 0; players = [q]; P = q; hold(q); document.body.classList.remove('net'); MENU.who = 'solo'; CP.on = VSM.on = false;
  for (const e of enemies) { const k = 1 / (e.boss ? c.bossHp : c.enemyHp); e.hp *= k; e.maxHp *= k; if (e.tgt === o) e.tgt = null; if (e.fireBy === o) e.fireBy = q; } if (M) { startMeet(M.kind); setBanner('Player ' + (2 - i) + ' has left', 'You go on alone', 3); return; } eshots.forEach(z => { z.tg = null; }); if (R && !R.boss) R.quota = Math.max(R.spawned, Math.round(R.quota / c.enemies));
  if (G.state === 'reward') { G.turns = G.turns.filter(z => z.q === q); if (G.picker === o) nextTurn(); else as(q, showOffers); } setBanner('Player ' + (2 - i) + ' has left', 'You fight on alone', 3);
}
function bindOnline() {
  const join = () => { AU.resume(); const c = NBNet.clean($('olCode').value); if (c.length !== NBNet.LEN) { netSay('A code has ' + NBNet.LEN + ' letters.', true); return; } $('olCode').blur(); netOpen(c); };
  $('olHost').addEventListener('click', () => { AU.resume(); netOpen(null); }); $('olJoin').addEventListener('click', join); $('olCode').addEventListener('keydown', e => { if (e.code === 'Enter' || e.code === 'NumpadEnter') join(); }); $('olBack').addEventListener('click', () => { if (NET.ui === 'start') goBack(); else { netLeave(); drawOnline(); } });
  $('olCopy').addEventListener('click', () => { const done = () => { $('olCopy').textContent = 'Copied'; }, old = () => { const t = document.createElement('textarea'); t.value = NET.code; document.body.appendChild(t); t.select(); try { document.execCommand('copy'); done(); } catch (e) { /* he can still read it */ } t.remove(); }; if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(NET.code).then(done, old); else old(); });
}
function drawNet() {      // the other one's presses are missing: say so, instead of just standing still
  if (!NET.play || NET.stall < .5 || G.paused) return; ctx.fillStyle = 'rgba(0,0,0,.55)'; ctx.fillRect(0, H / 2 - 34, W, 58); text(netArt() ? 'Waiting for the other player\u2026' : 'Loading\u2026', W / 2, H / 2 + 5, 26, '#e8dfc6', 'center', 'italic 700');
}
// ---- offers
function localPerk(r, group) { return Object.assign({ group }, r, r[P.id] || {}); }      // a perk can have its own wording (and numbers) for one fighter
const suits = r => !r.boss && !r.road && !r.wing && !(r.id === 'dog' && P.id === 'jaggy') && !(r.not && r.not.includes(P.id));      // may this neutral perk be offered to him? The wings come from an angel only
// THE SKILL TREE: after each of the first four bosses one skill of the next row, out of those that the last one leads to (js/skills.js)
const TREE = B.skillTree, skillsOf = q => TREE.rows.flat().map(at => B.skills[q.id][at]).filter(s => q.sk.has(s.id)), nextRow = q => skillsOf(q).reduce((n, s) => Math.max(n, +s.at[0]), 0);
function skillOffers() {
  const n = nextRow(P), row = TREE.rows[n]; if (!row) return []; const last = skillsOf(P).filter(s => +s.at[0] === n).map(s => s.at);
  return row.filter(at => !n || last.some(a => TREE.links[a].includes(at))).map(at => Object.assign({ group: 'skill' }, B.skills[P.id][at]));
}
function skillsChanged() { fixDogs(); recalc(); syncDogs(); if (!sk('guardangel')) for (const a of angels) if (a.own && a.leave == null) a.leave = 0; if (!sk('unmoored')) P.fanc = null; if (!sk('grace')) P.shield = 0; }
// The whole tree, always: what he has, what he can take now, what he can still get to, and what is closed. Only those he can take now are cards to the keys and the controller
function treeHtml(offers) {
  const WD = 30.6, HT = 10.6, GX = 2.1, GY = 2.5, n = nextRow(P), have = at => P.sk.has(B.skills[P.id][at].id), can = {}, pos = {}; TREE.rows.forEach((row, y) => row.forEach((at, x) => { pos[at] = [48 - (row.length * (WD + GX) - GX) / 2 + x * (WD + GX), y * (HT + GY)]; }));
  const open = offers.map(o => o.at), feet = [...open]; for (let i = 0; i < feet.length; i++) for (const q of TREE.links[feet[i]] || []) if (!feet.includes(q)) feet.push(q); feet.forEach(at => { can[at] = true; });
  let L = ['', '', '']; for (const a in TREE.links) for (const b of TREE.links[a]) { const k = have(a) && have(b) ? 2 : (have(a) && open.includes(b)) || can[a] && can[b] ? 1 : 0, [x1, y1] = pos[a], [x2, y2] = pos[b], side = Math.sign(x2 - x1) * WD * .24; L[k] += `<path class="l${k}" d="M${x1 + WD / 2 + side} ${y1 + HT}L${x2 + WD / 2 - side} ${y2}"/>`; }
  return `<svg viewBox="0 0 96 ${4 * HT + 3 * GY}">${L.join('')}</svg>` + TREE.rows.flat().map(at => {
    const s = B.skills[P.id][at], i = open.indexOf(at), st = have(at) ? 'have' : i >= 0 ? 'card now' : can[at] ? 'later' : 'shut';
    return `<div class="skl ${st}" ${i >= 0 ? `tabindex="0" data-i="${i}"` : ''} style="left:calc(${pos[at][0]}*var(--u));top:calc(${pos[at][1]}*var(--u))">${iconHtml(s.id)}<div><b class="nm">${s.name}</b><p class="ds">${s.desc}</p></div>${have(at) ? '<i class="tag">Learned</i>' : i >= 0 ? `<i class="tag">${i + 1}</i>` : ''}</div>`;
  }).join('');
}
function perkOffers(kind) {
  const PK = B.perks, free = r => !P.perks.has(r.id);
  if (kind === 'minor') return PK.minor.filter(r => !r.only || r.only.includes(P.id)).map(r => localPerk(r, 'minor'));      // (the fourth depends on the fighter)
  if (kind === 'wings') return PK.major.filter(r => r.wing && free(r)).map(r => localPerk(r, 'major'));
  if (kind === 'gift') { const g = PK.major.find(r => r.id === P.gift); return (g ? [localPerk(g, 'major')] : []).concat({ id: 'none', group: 'none', name: 'Leave it', desc: 'Go on without this perk.' }); }
  const winged = PK.major.some(r => r.wing && !free(r)), open = PK.major.filter(r => free(r) && !(r.wing && winged)), own = open.find(r => r.boss && r.boss === S().boss), neutral = open.filter(suits), N = own ? 2 : 3;      // one pair of wings is enough for anybody. Whoever has the boss's own perk already gets a third neutral one instead
  let out;
  if (G.dev) out = open.map(r => localPerk(r, r.boss ? 'boss' : 'major'));      // developer mode: every perk that is still available
  else {
    if (!P.offer || P.offer.s !== G.depth) { const l = shuffle(neutral.filter(r => !P.seen.has(r.id))).slice(0, N); if (l.length < N) l.push(...shuffle(neutral.filter(r => !l.includes(r))).slice(0, N - l.length)); P.offer = { s: G.depth, l: l.map(r => r.id) }; P.offer.l.forEach(id => P.seen.add(id)); }      // what one boss has offered no later boss offers again, as long as there is enough left
    out = neutral.filter(r => P.offer.l.includes(r.id)).map(r => localPerk(r, 'major')); if (own) out.push(localPerk(own, 'boss'));
  }
  return out;
}
// The players choose one after the other, player 1 first. After a wave only those still standing choose; if the other one is down, bringing him back is one of the choices
// After a boss everybody chooses twice: first one of three perks, then a skill out of the tree of his Fighter. G.turns = who is still to choose: { q, own }, own = a skill
function openReward(kind, turns) {
  G.state = 'reward'; G.rewardKind = kind; if (kind === 'gift') players.forEach(q => as(q, () => { P.gift = giftFor(); })); AU.sfx('reward'); G.turns = turns || (kind === 'minor' && duo() ? standing() : players).flatMap(q => kind === 'major' && nextRow(q) < TREE.rows.length && !lastStage() ? [{ q, own: false }, { q, own: true }] : [{ q, own: false }]); nextTurn();
}
function nextTurn() {
  const t = G.turns.shift(); if (!t) { $('reward').classList.add('hidden'); G.picker = null; G.own = false; afterReward(); return; }
  const q = t.q; G.picker = q; G.own = t.own; as(q, showOffers); NAV.lock = duo() || t.own ? performance.now() + 350 : 0; if ((duo() || t.own && (device === 'pad' || document.body.classList.contains('nav'))) && !(NET.play && q.i !== NET.me)) { NAV.since = 0; document.body.classList.add('nav'); const c = $('rwCards').querySelector('.card'); if (c) c.focus(); }      // (a double tap must not choose twice, or for the other player)
}
function showOffers() {
  const kind = G.rewardKind, mine = kind === 'major' && G.own, offers = mine ? skillOffers() : perkOffers(kind), two = duo(), mate = two ? mateOf(P) : null, far = NET.play && P.i !== NET.me, who = two && !NET.play ? 'Player ' + (P.i + 1) + ', choose ' : 'Choose ', down = kind === 'minor' && mate && mate.out; G.offers = offers;
  if (down) offers.push({ id: 'revive', group: 'revive', name: 'Revive ' + mate.c.name, desc: `Bring player ${mate.i + 1} back with ${Math.round(G0.coop.reviveHp * 100)}% health instead of taking a stat upgrade.` });
  $('rwTitle').textContent = kind === 'minor' ? 'Wave cleared. ' + (down ? 'Player ' + (P.i + 1) + ': a stat upgrade, or your partner?' : who + 'a stat upgrade.') : kind === 'wings' ? 'The angel\u2019s last gift. ' + (two && !NET.play ? 'Player ' + (P.i + 1) + ', choose ' : 'Choose ') + 'one pair of wings.' : kind === 'gift' ? 'You won. ' + (two && !NET.play ? 'Player ' + (P.i + 1) + ', do you want it?' : 'Do you want this perk?') : mine ? (two && !NET.play ? 'Player ' + (P.i + 1) + ', learn' : 'Learn') + ' a new skill.' : 'Boss down. ' + who + 'a perk.';
  if (far) $('rwTitle').textContent = 'Player ' + (P.i + 1) + ' is choosing ' + (kind === 'minor' ? 'a stat upgrade' : mine ? 'a skill' : 'a perk'); $('reward').classList.toggle('wait', far); $('reward').dataset.p = two ? P.i + 1 : ''; $('rwCards').classList.toggle('many', offers.length > 5); $('rwCards').classList.toggle('five', offers.length === 5); $('rwCards').classList.toggle('tree', mine); $('reward').classList.toggle('tall', mine);
  $('rwCards').innerHTML = mine ? treeHtml(offers) : offers.map((r, i) => { const n = r.group === 'minor' ? P.minors[r.id] || 0 : 0;
    return `<div class="card rw${r.group === 'revive' ? ' rev' : r.group === 'boss' ? ' bo' : ''}" tabindex="0" data-i="${i}"><div class="ic">${r.group === 'revive' ? faceHtml(mate.id + sfx(mate)) : r.group === 'none' ? '\u2715' : iconHtml(r.id)}</div><div class="nm">${r.name}</div>${r.group === 'boss' ? `<div class="only">Only from ${bossName(r.boss).replace(/^The /, 'the ')}</div>` : ''}<p class="ds">${r.desc}</p>${n ? `<div class="own">You have x${n}</div>` : ''}<div class="key">${i < 9 ? 'press ' + (i + 1) : ''}</div></div>`; }).join('');
  $('rwCards').querySelectorAll('.card').forEach(c => c.addEventListener('click', () => { if (performance.now() > (NAV.lock || 0)) pickReward(+c.dataset.i); })); paintIcons($('rwCards'));
  $('reward').classList.remove('hidden');
}
function pickReward(i) {
  if (NET.play && !NET.step) { if (G.picker && G.picker.i === NET.me && G.offers[i]) NET.cmd = i + 1; return; }
  if (G.state !== 'reward' || !G.offers[i] || G.paused && !NET.play) return; const r = G.offers[i], q = G.picker || P;
  as(q, () => {
    const u = P.up; if (r.group === 'none') return; if (r.group === 'revive') { revive(mateOf(P)); return; }
    if (r.group === 'minor') {
      P.minors[r.id] = (P.minors[r.id] || 0) + 1;
      if (r.hp) u.hp += r.hp; if (r.regen) u.regen += r.regen; if (r.dmg) u.dmg += r.dmg; if (r.speed) u.speed = (u.speed || 0) + r.speed; if (r.reduce) u.taken *= 1 - r.reduce; if (r.specDur) u.specDur += r.specDur; if (r.charge) u.gain += r.charge; if (r.energy) u.energy += r.energy;      // (each damage reduction works on what the others let through, so it never reaches 100%)
    } else if (r.group === 'skill') { tookPerk(P, r.id); P.sk.add(r.id); skillsChanged(); }
    else if (r.id === 'dog') { tookPerk(P, r.id); u.dogs++; P.perks.add('dog'); }   // Animal Companion
    else { tookPerk(P, r.id); P.perks.add(r.id); }
    recalc(); syncDogs();
  });
  AU.sfx(r.group === 'revive' ? 'raise' : 'pick'); nextTurn();
}
const counts = () => B.unlocks.on && !G.test && (!stats.dev || B.unlocks.devRuns);      // does what is happening now unlock anything?
function afterReward() {
  if (G.meet) { endMeet(); return; }
  if (G.rewardKind === 'minor') { if (round >= 2) return beginEntrance(); round++; G.state = 'advance'; G.t = 0; }
  else { stats.stages++; if (lastStage()) return finish(true); AU.sfx('win'); nextPlaces(); openMap(); }
}

function finish(win) {
  G.state = 'over'; AU.stopMusic(); if (win) { AU.sfx('win'); if (tally()) for (const id of NET.play ? [players[NET.me].id] : stats.ids || players.map(q => q.id)) SAVE.finished(id); if (counts()) SAVE.win(NET.play ? [players[NET.me].id] : stats.ids || players.map(q => q.id), G.diff); } stats.time = G.clock;
  const m = Math.floor(stats.time / 60), s = Math.floor(stats.time % 60);
  $('fnTitle').textContent = (win ? 'Congratulations' : stats.ids && stats.ids.length > 1 && duo() ? 'You both died' : 'You died') + (G.diff !== 'normal' ? ' (' + DF().name + ')' : ''); $('fnKills').textContent = stats.kills + (duo() ? '  (' + players.map(q => 'P' + (q.i + 1) + ' ' + q.kills).join(', ') + ')' : ''); $('fnStages').textContent = stats.stages + ' / ' + LEVELS;
  G.won = !!win; $('btnAgain').textContent = NET.on ? 'Continue' : win ? 'Main menu' : 'Fight again'; if (NET.on) netOver();
  $('fnTime').textContent = m + ':' + String(s).padStart(2, '0');
  $('finish').classList.remove('hidden'); setTimeout(() => $('btnAgain').focus(), 50);
}

// ------------------------------------------------------------ THE MAP: five stages, and from the second on a choice between two roads (BALANCE.campaign)
// G.depth = which of the five stages is next or being played (0 to 4). G.route: path = the places already played, each { i: stage, k: which of the two places on the map }, next = the stages that can be chosen now, seen = every stage that has ever been offered.
// G.way = the road that has been taken (-1 = still choosing), G.wayT = how long he has been walking on it. The picture and its fog are only for the eye; the choice goes through the same steps on both computers
const LEVELS = B.campaign.levels.length, stageNo = id => B.stages.findIndex(q => q.id === id), FIRSTS = B.campaign.first.map(stageNo), FIRST = FIRSTS[0], LAST = B.campaign.last.map(stageNo), MIDDLE = B.stages.map((q, i) => i).filter(i => !FIRSTS.includes(i) && !LAST.includes(i) && !B.stages[i].road);
const MAPS = { wide: { w: 960, h: 540, at: [[[112, 206], [112, 424]], [[302, 206], [302, 424]], [[488, 206], [488, 424]], [[674, 206], [674, 424]], [[860, 206], [860, 424]]] }, tall: { w: 540, h: 960, at: [[[142, 872], [398, 872]], [[142, 698], [398, 698]], [[142, 522], [398, 522]], [[142, 346], [398, 346]], [[142, 170], [398, 170]]] } }, WALKT = 1.5;
const bossName = t => B.enemies[t].title.toLowerCase().replace(/(^|\s)\S/g, c => c.toUpperCase()).replace(/ The /g, ' the ');
function nextPlaces() {      // a boss is dead: which roads open now?
  G.depth++; const r = G.route; if (G.depth === LEVELS - 1) r.next = LAST.slice(); else { r.next = shuffle(MIDDLE.filter(i => !r.seen.includes(i))).slice(0, B.campaign.choices); r.seen.push(...r.next); } r.meet = rollMeet(); chooseMon();
}
function openMap() {
  G.state = 'map'; G.t = 0; G.way = -1; G.wayT = 0; G.banner = null; G.say = null; enemies = []; eshots = []; hazards = []; const r = G.route, mine = !NET.play || NET.me === 0, road = G.depth > 0 && !r.met[G.depth]; G.roadT = 0; if (road && !MEETS[r.meet]) { r.meet = rollMeet(); chooseMon(); } ART.get(['map']); if (road) ART.queue(stageArt(ROAD).concat('road', r.mon ? [SP[B.enemies[r.mon].sprite].a] : [])); if (!NET.play) ART.queue(r.next.flatMap(stageArt)); AU.music('menu', false); G.mapAt = 0;
  $('mpTitle').textContent = road ? 'On the road' : !mine ? 'Player 1 is choosing the way' : G.depth === 0 ? 'The night begins: choose where' : G.depth === LEVELS - 1 ? 'Choose your last stage' : 'Choose your next stage';
  $('mpSpots').innerHTML = r.path.map((p, d) => `<button class="spot done" disabled data-d="${d}" data-k="${p.k}"><b>${B.stages[p.i].name}</b></button>`).join('') + (road ? [] : r.next).map((i, k) => `<button class="spot go" data-d="${G.depth}" data-k="${k}" ${mine ? '' : 'disabled'}><b>${B.stages[i].name}</b></button>`).join('');
  $('mpSpots').querySelectorAll('.go').forEach(b => { b.addEventListener('click', () => choosePlace(+b.dataset.k)); b.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse' && !b.disabled) b.focus({ preventScroll: true }); }); });
  $('map').classList.remove('hidden'); NAV.since = 0; if (mine && device !== 'touch') setTimeout(() => { const b = $('mpSpots').querySelector('.go'); if (G.state === 'map' && b) b.focus({ preventScroll: true }); }, 60); drawMap(true);
}
const onMapRoad = () => G.depth > 0 && !G.route.met[G.depth];      // still between two stages: something is going to happen first
function closeMap() { $('map').classList.add('hidden'); }
function choosePlace(k) {
  if (G.state !== 'map' || onMapRoad() || G.way >= 0 || G.paused || !(k in G.route.next)) return; if (NET.play && !NET.step) { if (NET.me === 0 && G.t > .5) NET.cmd = k + 1; return; } if (!NET.play && G.t < .5) return;
  G.way = k; G.wayT = 0; AU.sfx('pick'); $('mpSpots').querySelectorAll('.go').forEach(b => { b.disabled = true; b.classList.toggle('on', +b.dataset.k === k); if (+b.dataset.k !== k) b.classList.remove('in'); }); $('mpTitle').textContent = '';
}
function updMap(dt) {
  G.t += dt; if (onMapRoad()) { const a = G.roadT; G.roadT = Math.max(0, G.t - .7); if (Math.floor(a / .3) !== Math.floor(G.roadT / .3) && G.roadT < WALKT) AU.sfx('hoof', .8, .25); if (G.roadT > WALKT + .5) startMeet(G.route.meet); return; } if (G.way < 0) return; const a = G.wayT; G.wayT += dt; if (Math.floor(a / .3) !== Math.floor(G.wayT / .3) && G.wayT < WALKT) AU.sfx('hoof', .8, .25);
  if (G.wayT >= WALKT + .45) { const i = G.route.next[G.way]; G.route.path.push({ i, k: G.way }); closeMap(); beginCard(i); }
}
// ---- the picture
const FOG = document.createElement('canvas'), roadPt = (a, b, t) => { const u = 1 - t, dx = b[0] - a[0], dy = b[1] - a[1], q = Math.abs(dx) > Math.abs(dy) ? [a[0] + dx * .5, a[1] + 14] : [a[0] - dx * .1, a[1] + dy * .5]; return [u * u * a[0] + 2 * u * t * q[0] + t * t * b[0], u * u * a[1] + 2 * u * t * q[1] + t * t * b[1]]; };      // the road from one place to the next: a shallow curve
function mapHole(x, cx, cy, rx, ry, seed) {      // a hole in the fog: three steps from thick to clear, with a wobbly edge
  if (rx < 4) return; for (const [k, a] of [[1.16, .4], [1.07, .5], [1, 1]]) { x.globalAlpha = a; x.beginPath(); for (let i = 0; i < 40; i++) { const w = i / 40 * Math.PI * 2, q = k * (1 + .06 * Math.sin(w * 5 + seed + bgT * .5) + .04 * Math.sin(w * 9 - seed * 2 - bgT * .35)); x.lineTo(cx + Math.cos(w) * rx * q, cy + Math.sin(w) * ry * q); } x.fill(); } x.globalAlpha = 1;
}
function drawMap(place) {
  const c = $('mapPic'), M = PT ? MAPS.tall : MAPS.wide, w = M.w, h = PT ? Math.round(clamp(w * innerHeight / innerWidth, 820, 1300)) : M.h, oy = Math.round((h - M.h) / 2) + (PT ? 14 : 0), x = c.getContext('2d'), r = G.route, D = G.depth, at = (d, k) => { const L = M.at[d], q = L[Math.min(k, L.length - 1)]; return [q[0], q[1] + oy]; };
  const size = w + 'x' + h; if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } if (place || G.mapAt !== size) { G.mapAt = size; $('mpSpots').querySelectorAll('.spot').forEach(b => { const [X, Y] = at(+b.dataset.d, +b.dataset.k); b.style.cssText = `left:${X / w * 100}%;top:${(Y - 92) / h * 100}%;width:${160 / w * 100}%;height:${(92 + 54) / h * 100}%`; }); }
  if (G.way < 0) $('mpSpots').querySelectorAll('.spot').forEach(b => { if (!b.classList.contains('go') || G.t > .75) b.classList.add('in'); });
  const pic = (n, i, X, Y, k) => { const q = SP[n], a = q && Object.values(q.anims)[0]; if (a) ART.blit(x, q.a, a.f, i, Math.round(X - q.ax * (k || 1)), Math.round(Y - q.ay * (k || 1)), k || 1, k || 1); };
  x.setTransform(1, 0, 0, 1, 0, 0); x.imageSmoothingEnabled = false; x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.fillStyle = '#0f1626'; x.fillRect(0, 0, w, h); if (PT) pic('maplandp', 0, 0, oy); else pic('mapland', 0, 0, 0);
  const start = PT ? [270, h - 30] : [46, 306], road_ = onMapRoad(), next = road_ ? [] : r.next, stops = r.path.map((p, d) => at(d, p.k)), mid = d => { const a = stops[d - 1], b = [at(d, 0), at(d, 1)], c = [(b[0][0] + b[1][0]) / 2, (b[0][1] + b[1][1]) / 2]; return PT ? [c[0], a[1] + (c[1] - a[1]) * .42] : [a[0] + (c[0] - a[0]) * .5, a[1] + (c[1] - a[1]) * .62]; }, last = stops.length ? stops[stops.length - 1] : start, way = stops.length ? mid(stops.length) : null, from = way && !road_ ? way : last,      /* (mid = the point on the road where something happens) */ sel = G.way >= 0 ? G.way : next.findIndex((q, k) => { const b = document.activeElement; return b && b.classList && b.classList.contains('go') && +b.dataset.k === k; }), walk = G.way >= 0 ? clamp(G.wayT / WALKT, 0, 1) : 0, open = clamp((G.t - .15) / .8, 0, 1), grow = open * open * (3 - 2 * open);
  const road = (a, b, col, dim) => { const n = Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 13); for (let i = 1; i < n; i++) { const [X, Y] = roadPt(a, b, i / n); x.fillStyle = 'rgba(0,0,0,.55)'; x.fillRect(Math.round(X) - 4, Math.round(Y) - 1, 9, 5); x.fillStyle = col; x.globalAlpha = dim || 1; x.fillRect(Math.round(X) - 3, Math.round(Y) - 2, 7, 4); x.globalAlpha = 1; } };
  let a0 = start; stops.forEach((s, d) => { if (d) { road(a0, mid(d), '#a3202f'); a0 = mid(d); } road(a0, s, '#a3202f'); a0 = s; }); if (way) road(last, way, road_ ? '#cfc4a8' : '#a3202f', road_ ? .7 : 1); const flag = q => { x.fillStyle = 'rgba(0,0,0,.5)'; x.fillRect(Math.round(q[0]) - 5, Math.round(q[1]) - 1, 11, 6); x.fillStyle = '#cfc4a8'; x.fillRect(Math.round(q[0]) - 4, Math.round(q[1]) - 3, 9, 5); x.fillStyle = '#a3202f'; x.fillRect(Math.round(q[0]) - 2, Math.round(q[1]) - 2, 5, 3); }; for (let d = 1; d < stops.length; d++) flag(mid(d)); if (way) flag(way); next.forEach((i, k) => { const on = k === sel; road(from, at(D, k), on ? '#ffd24a' : '#cfc4a8', on ? .75 + .25 * Math.sin(bgT * 7) : .7); });
  // the places, the farthest first
  const L = r.path.map((p, d) => ({ q: at(d, p.k), i: p.i, done: 1 })).concat(next.map((i, k) => ({ q: at(D, k), i, k }))).sort((a, b) => a.q[1] - b.q[1]);
  for (const o of L) { const [X, Y] = o.q; if (!o.done && o.k === sel) { const b = .5 + .5 * Math.sin(bgT * 5); for (const [R_, col] of [[74 + b * 3, 'rgba(255,190,70,.22)'], [68 + b * 2, 'rgba(255,214,110,.5)']]) { x.fillStyle = col; x.beginPath(); x.ellipse(X, Y + 3, R_, R_ * .44, 0, 0, 7); x.fill(); } } pic('mapplace', o.i > ROAD ? o.i - 1 : o.i, X, Y); if (o.done) { x.globalAlpha = .34; x.fillStyle = '#0d0a14'; x.beginPath(); x.ellipse(X, Y + 2, 62, 27, 0, 0, 7); x.fill(); x.globalAlpha = 1; } }
  // the fog, half as fine, over everything that is not known
  const fw = w >> 1, fh = h >> 1, f = FOG.getContext('2d'), sp = SP.mapfog; if (FOG.width !== fw || FOG.height !== fh) { FOG.width = fw; FOG.height = fh; } f.setTransform(1, 0, 0, 1, 0, 0); f.globalCompositeOperation = 'source-over'; f.globalAlpha = 1; f.imageSmoothingEnabled = false; f.fillStyle = '#1f192d'; f.fillRect(0, 0, fw, fh);
  if (sp) { const dx = Math.floor(bgT * 5) % sp.w, dy = Math.floor(bgT * 1.5) % sp.h, A = Object.values(sp.anims)[0].f; for (let X = dx - sp.w; X < fw; X += sp.w) for (let Y = dy - sp.h; Y < fh; Y += sp.h) ART.blit(f, sp.a, A, 0, X, Y, 1, 1); }
  f.globalCompositeOperation = 'destination-out'; f.fillStyle = '#000'; const hole = (q, k, s) => mapHole(f, q[0] / 2, (q[1] - 26) / 2, 54 * k, 48 * k, s), path = (a, b, k, s) => { for (let i = 0; i <= 6; i++) { if (i / 6 > k) break; const [X, Y] = roadPt(a, b, i / 6); mapHole(f, X / 2, Y / 2, 17, 13, s + i); } };
  a0 = start; stops.forEach((s, d) => { hole(s, 1, d * 3); if (d) { path(a0, mid(d), 1, d * 7); a0 = mid(d); } path(a0, s, 1, d * 5); a0 = s; }); if (way) { const k = road_ ? clamp(G.roadT / WALKT + .25, 0, 1) : 1; path(last, way, k, 61); if (k > .9) mapHole(f, way[0] / 2, way[1] / 2 - 8, 26, 24, 77); } next.forEach((i, k) => { const q = G.way >= 0 && k !== G.way ? 1 - clamp(G.wayT / .8, 0, 1) : grow; hole(at(D, k), q, 20 + k * 4); path(from, at(D, k), q, 30 + k * 7); });
  x.drawImage(FOG, 0, 0, w, h);
  // whoever is walking
  const rw = road_ ? clamp(G.roadT / WALKT, 0, 1) : 0, wk = road_ ? rw : walk, e = wk * wk * (3 - 2 * wk), end = road_ ? way : G.way >= 0 ? at(D, G.way) : from, [hx, hy] = road_ ? roadPt(last, way, e) : G.way >= 0 ? roadPt(from, end, e) : from;
  players.forEach((q, i) => as(q, () => { const n = lookOf(), s = SP[n] || SP[P.id], go = road_ ? rw > 0 && rw < 1 : G.way >= 0 && walk < 1, A = s.anims[go ? 'walk' : 'stand'], left = go && end[0] < from[0] - 20, X = Math.round(hx - 8 - (i ? 26 : 0)), Y = Math.round(hy + 26 + (i ? -7 : 0)); x.fillStyle = 'rgba(0,0,0,.4)'; x.beginPath(); x.ellipse(X, Y, 17, 5, 0, 0, 7); x.fill(); x.save(); x.translate(X, 0); if (left) x.scale(-1, 1); ART.blit(x, s.a, A.f, Math.floor(bgT * A.fps) % A.frames, -Math.round(s.ax), Y - Math.round(s.ay), 1, 1); x.restore(); }));
  const dark = Math.max(1 - G.t / .4, road_ ? (G.roadT - WALKT) / .5 : G.way >= 0 ? (G.wayT - WALKT) / .45 : 0); if (dark > 0) { x.fillStyle = `rgba(0,0,0,${Math.min(1, dark)})`; x.fillRect(0, 0, w, h); }
}

// ------------------------------------------------------------ CHANCE ENCOUNTERS: what happens on the road between two stages (BALANCE.campaign.meets)
// G.route.meet = what waits before the next stage, G.route.met[depth] = it is over. While one is running: G.meet = { kind, list: its steps, i: the one it is at, t: seconds in it, dark: 0 to 1, act: whoever stands on the road }, G.state 'meet' (or 'fight' and 'reward' for those with a fight).
// A step is one of { text, opts, on, over } (a box, black behind it unless `over`; on = what each answer leads to), { to: 0 or 1 } (the light comes and goes), { run(t, dt, M) } (until it says true), { go() } (at once)
const ROAD = stageNo('road'), MT = B.campaign.meets;
const MEETS = {
  challenger: () => [{ text: 'A mysterious challenger approaches you aggressively with a weapon, what do you do?', opts: [['Fight!', 'Risk your life for a random perk'], ['Run away!', 'No risk, no reward']], on: [[{ go: startDuel }], []] }],
  monster: () => [{ text: 'You feel an evil presence approaching. Do you stay to fight or run?', opts: [['Fight!', ''], ['Run!', '']], on: [[{ go: () => ART.get(meetArt()) }, { art: 1, run: () => NET.play || ART.ready(meetArt()) }, { go: startMonster }], []] }],
  horde: () => [{ text: 'You hear a horde of zombies running at you!' }, { go: startHorde }],
  stranger: () => [{ text: 'You cross paths with a kind-looking man.' }, { go: () => { const k = pick(Object.keys(MT.boons)); G.meet.boon = k; meetPlace(150); G.meet.act = { spr: 'stranger', an: 'walk', x: W + 60, z: 424, face: -1, t: 0 }; } }, { to: 0 }, { run: meetStranger }, { to: 1 }],
  camp: () => [{ go: () => meetPlace(-50) }, { to: 0 }, { run: meetStroll }, { to: 1 }, { text: 'You decide to rest for the night. You wake up the next morning with full energy.', go: () => { AU.sfx('heal'); players.forEach(q => { q.fullNext = true; }); } }],
  calm: () => [{ go: () => meetPlace(-50) }, { to: 0 }, { run: meetStroll }, { to: 1 }, { text: 'You cautiously walk along the road. Nothing happens. You relish finally having a calm night.' }],
  dealer: () => [{ text: 'A dodgy looking character approaches you.' }, { go: () => { meetPlace(300); G.meet.act = { spr: 'dealer', an: 'walk', x: W + 60, z: 426, face: -1, t: 0 }; } }, { to: 0 }, { run: meetDealer }, { text: 'Drink the potion?', over: true, opts: [['Yes', ''], ['No', '']], on: [[{ to: 1 }, { go: drinkPotion }, { run: t => t > 1.5 }, { result: true }], [{ to: 1 }]] }],
  stray: () => [{ text: 'A friendly dog approaches you' }, { go: () => { meetPlace(330); G.meet.act = { spr: 'dog', an: 'walk', x: W + 40, z: 440, face: -1, t: 0 }; } }, { to: 0 }, { run: meetDog }, { text: 'You have gained an animal companion!', over: true, go: () => { AU.sfx('reward'); G.meet.act = null; players.forEach(q => { if (!q.perks.has('dog')) givePerk(q, 'dog'); }); } }, { to: 1 }],
  angel: () => [{ text: 'You see a winged celestial creature struggling to breathe on the path.' }, { go: () => { meetPlace(90); G.meet.act = { spr: 'fallen', an: 'lie', x: 640, z: 430, face: -1, t: 0 }; } }, { to: 0 }, { run: meetAngel }, { go: () => openReward('wings') }],
  stone: () => [{ text: 'You see a mysterious stone. It would bring you back to life once. But its price is a quarter of your life: your maximum health drops by ' + Math.round(MT.stone.cost * 100) + '% for the rest of the campaign. What do you do?', opts: [['Take the stone', 'Lose ' + Math.round(MT.stone.cost * 100) + '% of your maximum health for good'], ['Leave the stone', 'Nothing happens']], on: [[{ go: () => { meetPlace(170); G.meet.act = { spr: 'redstone', an: 'fx', x: 640, z: 430, y: 46, face: 1, t: 0, u: 0 }; } }, { to: 0 }, { run: meetStone }, { text: 'You have gained the Philosopher\u2019s stone, at the cost of a quarter of your life.', over: true, go: () => players.forEach(q => { if (!q.perks.has('stone')) { givePerk(q, 'stone'); tookPerk(q, 'stone'); as(q, () => { P.up.lost = MT.stone.cost; recalc(); }); } }) }, { to: 1 }], []] }]
};
function chooseMon() { const r = G.route; r.mon = r.meet === 'monster' ? r.devMon || pickMonster() || 'gargoyle' : null; r.devMon = null; }
function rollMeet() {      // which one waits before the next stage. (The dice are the shared ones when two play online)
  const r = G.route, all = id => players.every(q => q.perks.has(id)), can = Object.keys(MT.odds).filter(k => k !== r.last && k !== 'challenger' && !(k === 'angel' && (r.angel || G.depth < 3 || players.every(q => B.perks.major.some(w => w.wing && q.perks.has(w.id))))) && !(k === 'monster' && r.beast) && !(k === 'stray' && all('dog')) && !(k === 'stone' && all('stone'))); if (G.dev && G.devMeet && G.devMeet.startsWith('monster ')) { r.devMon = G.devMeet.slice(8); return 'monster'; } if (G.dev && MEETS[G.devMeet]) return G.devMeet; if (G.depth === r.duel) return 'challenger';      // (he comes once in every campaign, before a stage that was drawn at its start)
  let n = Math.random() * can.reduce((v, k) => v + MT.odds[k], 0); for (const k of can) if ((n -= MT.odds[k]) < 0) return k; return can[0];
}
// A short material or magic accent when a perk or skill is learned.
const perkCues = new Map();
for (const [cue, ids] of Object.entries({
  fireSmall: 'flame flameA hellfire drake moltencore moltenedge greatfire stoke wildfire eternal dragonbreath',
  zap: 'thunder shock chain emp chainbolt discharge shockwave stormgaunt chargedstaff stormeye stormfists thunderstep conductor overload heavenfists stormheart wrathless',
  frost: 'icy', bark: 'dog wolf lonewolf fullmoon packleader callwild alpha endlesspack',
  holy: 'angel celestial ankh blessing judgement guardangel guidinglight heavyscript radiance absolution lastjudge grace heavenhost',
  heal: 'heal restore', guard: 'guard thorns magicskin mirror scales steelboots steelring',
  stoneBurst: 'stone stoneform groundbreak earthsplit', hammerHit: 'hammer', bellToll: 'gravebell',
  soul: 'demon necro spirit vamp taste shroud dream deathtouch hex shadowdance vthrall bloodpact bloodfeast undying bloodlord',
  bat: 'hungrybats twinbats lordbats', anchorGrab: 'anchor2 deadweight reelin keelhaul unmoored',
  tide: 'kraken undertow', gas: 'poison contaminated formula', shatter: 'stocktake volatile goggles critmass clearshelf',
  unsheathe: 'blade crit mastery duellist riposte bounceknife goldensword runeblade backstab thousandcuts bladerain opening masterthrust sharphoe',
  lever: 'ricochet pointblank demolition quickload tripleshot explobolts heavynades extmag boomstick shocktrooper carpetbomb bulletstorm',
  ropePull: 'borntoride hogtie longrope crackwhip', claw: 'frenzy berserk sharpclaws ripntear',
  dodge: 'agility lurkfeet evade decoy savageleap quickhands footwork rushed', summon: 'helper monhand ventdoll'
})) for (const id of ids.split(' ')) perkCues.set(id, cue);
function perkSound(id) { AU.sfx(perkCues.get(id) || 'cast', 1.18, .65); }
function givePerk(q, id) { perkSound(id); as(q, () => { if (id === 'dog' && !P.perks.has('dog')) P.up.dogs++; P.perks.add(id); if (id === 'decoy') ART.queue(['road']); recalc(); syncDogs(); }); }
function startMeet(kind) {
  const r = G.route; G.meetSave = runSnap(); r.last = kind; if (kind === 'challenger') r.fought = true; if (kind === 'angel') r.angel = true; if (kind === 'monster') { r.beast = true; if (!r.mon) r.mon = pickMonster() || 'gargoyle'; } closeMap(); AU.stopMusic(); stageIdx = ROAD; resetStage(); G.meet = { kind, list: MEETS[kind](), i: -1, t: 0, dark: 1, act: null, pick: -1, keep: null }; G.state = 'meet'; G.t = 0; G.banner = null; G.say = null; R = null; AU.music(ROAD, false); meetNext();
}
function meetNext() {
  const M = G.meet; if (!M) return; M.i++; M.t = 0; M.pick = -1; const s = M.list[M.i]; if (!s) { endMeet(); return; } if (s.result) { M.list.splice(M.i + 1, 0, { text: M.good ? 'The man was not lying, you feel healthier!' : 'The man was a trickster, you feel sick!', sub: M.good ? '+' + Math.round(MT.potion.good * 100) + '% health for the rest of the campaign' : '\u2212' + Math.round(MT.potion.bad * 100) + '% health for the rest of the campaign', go: () => AU.sfx(M.good ? 'heal' : 'cough') }); meetNext(); return; }
  if (s.go) { s.go(); if (!G.meet || G.state !== 'meet') return; } if (s.text) showMeet(s); else { $('meet').classList.add('hidden'); if (s.go && !s.run) meetNext(); }
}
function endMeet() { $('meet').classList.add('hidden'); const M = G.meet; if (M && M.keep) duelOff(); G.meet = null; G.meetSave = null; G.say = null; G.banner = null; G.fadeA = 0; enemies = []; eshots = []; fx = []; drops = []; hazards = []; R = null; G.route.met[G.depth] = true; AU.stopMusic(); openMap(); if (M && M.join) showUnlocks([{ id: M.join, skin: 0 }], () => { AU.music('menu', false); G.t = 0; const b = $('mpSpots').querySelector('.go'); if (b && !b.disabled && device !== 'touch') b.focus({ preventScroll: true }); }); }
function showMeet(s) {
  const mine = !NET.play || NET.me === 0, two = !!s.opts, L = s.opts || [['Continue', '']]; $('meet').classList.toggle('over', !!s.over); $('meet').classList.toggle('wait', !mine); $('mtText').textContent = s.text; $('mtSub').textContent = !mine ? 'Player 1 decides' : s.sub || ''; $('mtOpts').className = two ? 'two' : '';
  $('mtOpts').innerHTML = L.map(([n, d], i) => `<button class="btn${i ? ' sec2' : ''}" data-i="${i}" ${mine ? '' : 'disabled'}>${n}${d ? `<small>${d}</small>` : ''}</button>`).join(''); $('mtOpts').querySelectorAll('button').forEach(b => b.addEventListener('click', () => meetPick(+b.dataset.i)));
  $('meet').classList.remove('hidden'); NAV.since = 0; if (mine && device !== 'touch') setTimeout(() => { const b = $('mtOpts').querySelector('button'); if (b && b.offsetParent) b.focus({ preventScroll: true }); }, 60);
}
function meetPick(i) {
  const M = G.meet, s = M && G.state === 'meet' && M.list[M.i]; if (!s || !s.text || M.pick >= 0 || i < 0 || i >= (s.opts ? s.opts.length : 1)) return; if (NET.play && !NET.step) { if (NET.me === 0 && M.t > .35) NET.cmd = i + 1; return; } if (!NET.play && (M.t < .35 || G.paused)) return;
  AU.sfx('pick'); M.pick = i; if (s.on) M.list.splice(M.i + 1, M.list.length, ...s.on[i]); $('meet').classList.add('hidden');
}
function updMeet(dt) {
  const M = G.meet, s = M.list[M.i]; M.t += dt; G.t += dt; each(() => { readInput(); jumpQ = specQ = false; P.at = (P.at || 0) + dt; P.flash = 0; P.ouch = 0; updDogs(dt); }); updFx(dt); updSay(dt); if (M.act) M.act.t += dt;
  if (s.text) { if (M.pick >= 0) meetNext(); } else if ('to' in s) { M.dark = clamp(M.dark + (s.to ? dt : -dt) / .7, 0, 1); if (!s.to && !NET.play && !ART.ready(stageArt(ROAD).concat('road'))) M.dark = 1; if (M.dark === s.to) meetNext(); } else if (s.run && s.run(M.t, dt, M)) meetNext();
}
function meetPlace(x, face) { const M = G.meet; cam.x = 0; M.dark = 1; M.n = 0; each(() => { Object.assign(P, { x: x + (face < 0 ? 44 : -44) * P.i, z: laneOf(P), y: 0, vy: 0, face: face || 1, moving: false, act: null, state: 'idle', inv: 0 }); dogs.forEach((d, i) => { d.x = P.x - (face || 1) * (60 + 26 * i); d.face = face || 1; }); }); }
const meetAt = (M, t, dt, s) => t >= s && t - dt < s;
function meetStroll(t, dt) { let gone = true; each(() => { P.moving = true; P.face = 1; P.x += 172 * dt; if (P.x < W + 70) gone = false; }); if (gone) each(() => { P.moving = false; }); return gone; }
function strollTo(a, x, v, dt) { const d = x - a.x, s = v * dt; if (Math.abs(d) <= s) { a.x = x; return true; } a.x += Math.sign(d) * s; a.face = Math.sign(d); return false; }
function meetStranger(t, dt, M) {      // he comes up, holds out his hand, and light goes over to the fighter
  const a = M.act, b = MT.boons[M.boon], at = s => meetAt(M, M.st, dt, s); if (!M.st) { if (!strollTo(a, 330, 92, dt)) return false; a.an = 'stand'; a.t = 0; M.st = 0; } M.st += dt; if (at(.5)) { a.an = 'cast'; a.t = 0; AU.sfx('cast', .8); } if (M.st > 1.05 && a.an === 'cast') { a.an = 'hold'; a.t = 0; }
  if (M.st > 1.0 && M.st < 2.7) { M.n += dt * 46; while (M.n > 1) { M.n--; const q = pick(players), k = rnd(.45, .8), x0 = a.x - 44, y0 = 62, x1 = q.x + rnd(-14, 14), y1 = rnd(20, 90); addFx('boonmote', x0, q.z + 2, y0, { dur: k, vx: (x1 - x0) / k, vy: (y1 - y0) / k, col: b.col }); } }
  if (at(1.7)) { AU.sfx('nature'); each(() => { P.boonNext = M.boon; P.boon = M.boon; addFx('ring', P.x, P.z, 4, { dur: .7, col: b.col, r: 110 }); addText(P.x, P.z, 104, b.text, `rgb(${b.col})`, 17); }); } if (at(3.0)) { a.an = 'stand'; a.t = 0; say('stranger', { x: a.x, z: a.z, y: 0, face: -1 }); } return M.st > 3.0 + SAY.stranger.dur + .5;
}
function meetDealer(t, dt, M) { const a = M.act, at = s => meetAt(M, M.st, dt, s); if (!M.st) { if (!strollTo(a, 540, 120, dt)) return false; a.an = 'stand'; a.t = 0; M.st = 0; } M.st += dt; if (at(.3)) { a.an = 'offer'; a.t = 0; AU.sfx('clink'); } if (at(.9)) { a.an = 'talk'; a.t = 0; say('dealer', { x: a.x, z: a.z, y: 0, face: -1 }); } return M.st > .9 + SAY.dealer.dur - .4; }
function drinkPotion() { const M = G.meet, g = M.good = Math.random() < .5; AU.sfx('gulp'); M.act = null; players.forEach(q => as(q, () => { P.up.hp += g ? MT.potion.good : -MT.potion.bad; recalc(); })); G.say = null; }
function meetDog(t, dt, M) {      // he trots up, barks, and runs rings round his new friend
  const a = M.act; if (!M.st) { if (!strollTo(a, 420, 130, dt)) return false; a.an = 'stand'; M.st = 0; M.bk = .2; } M.st += dt; M.bk -= dt; if (M.bk <= 0) { M.bk = rnd(.42, .8); AU.sfx('bark', rnd(1.05, 1.25)); a.y = .01; a.vy = 120; } if (a.y > 0) { a.vy -= 620 * dt; a.y = Math.max(0, a.y + a.vy * dt); }
  if (M.st > 1.1 && M.st < 4.6) { const u = (M.st - 1.1) / 3.5 * Math.PI * 4, x = 330 + Math.cos(u) * 90, z = 430 + Math.sin(u) * 34; a.an = 'run'; a.face = x > a.x ? 1 : -1; a.x = x; a.z = z; each(() => { P.face = a.x > P.x ? 1 : -1; }); } else { a.an = 'stand'; a.face = -1; each(() => { P.face = 1; }); } return M.st > 5.5;
}
function meetStone(t, dt, M) {
  const a = M.act, q0 = players[0]; if (!M.st) { let there = true; if (t < .6) return false; each(() => { const x = 560 - P.i * 60; P.moving = P.x < x - 2; if (P.moving) { P.x += 150 * dt; there = false; } }); if (!there) return false; M.st = 0; AU.sfx('stoneHum'); } M.st += dt; a.u = clamp((M.st - .3) / 1.9, 0, 1); if (a.u > .15 && !a.gone && Math.random() < dt * 34) { const w = rnd(0, 6.28), d = rnd(50, 110); addFx('redmote', a.x + Math.cos(w) * d, a.z + 1, 56 + Math.sin(w) * d * .6, { dur: .35, vx: -Math.cos(w) * d * 2.8, vy: -Math.sin(w) * d * 1.7 }); }
  if (!a.gone && M.st > 2.25) { a.gone = true; AU.sfx('stoneBurst'); G.flash = .16; cam.shake = 12; addFx('ring', a.x, a.z, 40, { dur: .5, col: '255,60,80', r: 220 }); for (let k = 0; k < 90; k++) { const q = pick(players), T = rnd(.5, 1.25), x0 = a.x + rnd(-16, 16), y0 = 56 + rnd(-18, 18); addFx('stonemote', x0, q.z + 2, y0, { dur: T, x1: q.x + rnd(-10, 10), y1: rnd(24, 84), bx: a.x + rnd(-130, 130), by: 56 + rnd(-40, 130) }); } }
  if (meetAt(M, M.st, dt, 3.3)) each(() => { P.flash = .2; addFx('ring', P.x, P.z, 4, { dur: .6, col: '255,60,80', r: 90 }); AU.sfx('heal', .7); }); return M.st > 4.1 && !!q0;
}
function meetActDraw(a) {
  const x = a.x - cam.x, y = a.z - (a.y || 0); if (a.spr === 'redstone') { if (a.gone) return; const u = a.u || 0, t = G.clock, sh = u * 3; shadow(a.x, a.z, 12); glow(x, y, 34 + 90 * u * u + 4 * Math.sin(t * 5), '255,30,56', .35 + .4 * u); drawSpr('redstone', 'fx', Math.floor(t * (8 + 14 * u)) % 8, x + Math.sin(t * 70) * sh, y - 3 * Math.sin(t * 2.4) + Math.cos(t * 61) * sh, false, { scale: PX * (1 + .15 * u), flash: u > .85 && Math.floor(t * 20) % 2 > 0 }); return; }
  shadow(a.x, a.z, a.spr === 'dog' ? 13 : 20); const A = SP[a.spr].anims[a.an]; drawSpr(a.spr, a.an, A.loop ? Math.floor(a.t * A.fps) % A.frames : Math.min(A.frames - 1, Math.floor(a.t * A.fps)), x, y, a.face < 0);
}
// ---- the horde: one wave of the first stage's zombies, as strong as the next stage's
function startHorde() { G.meet.fight = true; resetStage(); G.fadeA = 1; round = 0; R = { quota: S().enemiesPerRound[0], spawned: 0, spawnT: .8, boss: false, bossSpawned: false, clearT: 0 }; G.state = 'fight'; G.t = 0; setBanner('Zombie horde', '', 1.8); AU.sfx('wave'); AU.music(ROAD, true); }
// ---- the challenger: a round of Versus on the road. The player's fighter takes his Versus numbers for it and keeps his perks; the challenger is the stronger the later he comes. players[...] = the player (or both), and he last
function startDuel() {
  const M = G.meet, C = MT.challenger, d = clamp(G.depth - 1, 0, C.hp.length - 1), free = L => L.filter(k => C.who.includes(k) && !players.some(q => q.id === k)), new_ = free(NET.play ? NET.lock : SAVE.locked()), id = pick(new_.length ? new_ : free(C.who)), keep = players, two = players.length > 1; hold(null); M.foe = id; M.fresh = new_.length > 0; ART.queue(artOf(id, 0).filter(k => window.ATLAS[k])); M.keep = keep; M.fight = true; M.dev = G.dev; G.dev = false; enemies = []; eshots = []; fx = []; hazards = [];
  const hs = keep.map(q => { const o = makePlayer(q.id, q.i, VB.of(q.id)); return Object.assign(o, { skin: q.skin, ctl: q.ctl, up: Object.assign({}, q.up, { dogs: q.up.dogs - (q.c.startDogs || 0) + (o.c.startDogs || 0) }), perks: new Set(q.perks), minors: q.minors, sk: new Set(q.sk), ni: q.ni, kills: q.kills }); }), b = makePlayer(id, hs.length, VB.of(id)); b.skin = 0; b.ctl = { dev: 'bot' }; b.c.maxHp *= C.hp[d] * (two ? C.coopHp : 1); b.c.power = (b.c.power || 1) * C.dmg[d]; b.maxHp = b.hp = b.c.maxHp;
  players = hs.concat(b); G.vs = { meet: true, need: 1, level: C.level[G.diff] || 'normal', wins: [0, 0, 0], round: 0, ph: 'ready', t: 0, left: 1e6, dev: M.dev, turn: 0, mode: 'bot' }; for (const q of players) q.stand = rivalOf(q); for (const q of hs) q.rivals = [b.stand]; b.rivals = hs.map(q => q.stand);
  P = players[0]; hold(P); document.body.classList.toggle('vs', !two); ART.use(['effects', 'stage' + (ROAD + 1)].concat(...players.map(q => artOf(q.id, q.skin)))); $('meet').classList.add('hidden'); players.forEach(q => as(q, recalc)); G.state = 'fight'; G.t = 0; vsRound(); players.forEach(q => { q.power = q.c.startPower || 0; }); AU.music(ROAD, true);
}
function vsFoe(q) { const b = players[players.length - 1]; if (q !== b) return b; let r = players[0], d = 1e9; for (const o of players) if (o !== b && o.hp > 0) { const v = Math.abs(o.x - b.x) + Math.abs(o.z - b.z) + (o === b.foeQ ? -60 : 0); if (v < d) { d = v; r = o; } } b.foeQ = r; return r; }
function meetOff() { duelOff(); G.meet = null; $('meet').classList.add('hidden'); }      // the campaign is left, or begun anew, in the middle of an encounter
function duelOff() { const M = G.meet; if (!M || !M.keep) return; hold(null); G.vs = null; players = M.keep; M.keep = null; G.dev = M.dev; P = players[0]; hold(P); enemies = []; document.body.classList.remove('vs'); }
function duelEnd(won) {      // the last picture of the fight has been seen
  duelOff(); G.fadeA = 0; if (!won) { players.forEach(q => { q.hp = 0; }); G.meet = null; finish(false); return; } if (G.meet.fresh && counts()) { G.meet.join = G.meet.foe; SAVE.join(G.meet.foe); } openReward('gift');
}
const giftFor = () => { if (G.meet && G.meet.prize) return P.perks.has(G.meet.prize) ? null : G.meet.prize; const L = B.perks.major.filter(r => suits(r) && !P.perks.has(r.id)); return L.length ? pick(L).id : null; };
// ---- what the old man gave: a thin coloured edge and a little smoke
function boonAura(k, me_, an, fi, rot) {
  const col = MT.boons[k].col, t = G.clock, b = .5 + .5 * Math.sin(t * 3), x = P.x - cam.x, y = P.z - P.y; for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; drawSpr(me_, an, fi, x + Math.cos(a) * 3, y + Math.sin(a) * 3, P.face < 0, { tint: `rgba(${col},1)`, alpha: .26 + .1 * b, rot }); }
  if (P.state !== 'down') for (let i = 0; i < 9; i++) { const u = (t * (.26 + i % 3 * .05) + i * .377) % 1, X = x + Math.sin(i * 2.4 + t * .9) * (24 + 12 * u), Y = y - 10 - u * (P.h + 20), r = 4 + 9 * u; ctx.fillStyle = `rgba(${col},${.2 * Math.sin(u * Math.PI)})`; ctx.beginPath(); ctx.arc(Math.round(X), Math.round(Y), r, 0, 7); ctx.fill(); }
}
// ---- JACK'S LITTLE HELPER: walks behind the fighter. For every `every` seconds his energy stays full he throws a pumpkin at somebody
function updHelper(dt) {
  const N = PN().helper, h = P.hj || (P.hj = { x: P.x - P.face * 46, z: P.z + 6, face: P.face, t: 0, full: 0, th: -1, v: 0, b: [] }), tx = P.x - P.face * 46, tz = clamp(P.z + 6, ZMIN, ZMAX), dx = tx - h.x, dz = tz - h.z, far = Math.hypot(dx, dz); if (Math.abs(h.x - P.x) > 700) { h.x = tx; h.z = tz; } h.t += dt;
  if (h.th >= 0) { const o = h.th; h.th += dt; h.v = 0; if (o < .24 && h.th >= .24) helperThrow(h, N); if (h.th > .55) h.th = -1; } else { const s = Math.min(far, Math.max(90, far * 3.4) * dt), on = far > (h.v ? 5 : 22); h.v = on ? 1 : 0; if (on) { h.x += dx / far * s; h.z += dz / far * s; if (Math.abs(dx) > 4) h.face = sgn(dx); } else h.face = P.face; }
  if (P.power >= P.powerMax - .01 && P.buff <= 0 && P.hp > 0) h.full += dt; else h.full = 0; const L = enemies.filter(e => !e.dead && !(e.spawnT > 0) && !e.air && !e.cut && Math.abs(e.x - cam.x - W / 2) < W / 2 + 10); if (h.full >= N.every && L.length && h.th < 0) { h.full = 0; h.th = 0; h.e = pick(L); h.face = sgn(h.e.x - h.x) || 1; AU.sfx('giggle', 1.5, .6); }
  for (const b of h.b) { b.t += dt; if (b.e && !b.e.dead && b.t < b.T * .8) { b.x1 = b.e.x; b.z1 = clamp(b.e.z, ZMIN, ZMAX); } if (Math.random() < 26 * dt) { const q = helperAt(b); addFx('cinder', q[0], q[1], q[2] + 8, { dur: rnd(.2, .4), vx: rnd(-30, 30), vy: rnd(10, 80) }); } if (b.t >= b.T) { b.done = true; const X = b.x1, Z = b.z1; AU.sfx('blast', 1.25, .8); cam.shake = Math.max(cam.shake, 6); addFx('blast', X, Z + 2, 14, { dur: .55, r: N.radius, fire: true }); addFx('ring', X, Z, 4, { dur: .4, col: '255,140,40', r: N.radius * 1.5 }); for (let k = 0; k < 8; k++) addFx('rind', X + rnd(-12, 12), Z + 2, rnd(8, 30), { dur: rnd(.5, .9), vx: rnd(-190, 190), vy: rnd(90, 260), s: rnd(2, 4) }); aoeHit(X, Z, N.radius, N.depth, N.damage * might(), { kb: N.knockback, srcX: X - 1 }); } } h.b = h.b.filter(b => !b.done);
}
function helperThrow(h) { const e = h.e && !h.e.dead ? h.e : enemies.find(q => !q.dead); if (!e) return; const T = clamp(Math.abs(e.x - h.x) / 520, .45, .95); AU.sfx('lob', 1.2); h.b.push({ e, x0: h.x + h.face * 12, z0: h.z, x1: e.x, z1: e.z, t: 0, T }); }
const helperAt = b => { const u = b.t / b.T; return [b.x0 + (b.x1 - b.x0) * u, b.z0 + (b.z1 - b.z0) * u, 46 * (1 - u) + 10 * u + 4 * (70 + 60 * b.T) * u * (1 - u)]; };
function helperItems(push) {
  const h = P.hj; if (!h || P.out) return; const x = h.x - cam.x, an = h.th >= 0 ? 'throw' : h.v ? 'walk' : 'stand', A = SP.littlejack.anims[an], k = clamp(h.full / PN().helper.every, 0, 1); push(h.z, () => { shadow(h.x, h.z, 11); if (k > .5) glow(x, h.z - 34, 16 + 14 * (k - .5), '255,150,40', .5 * (k - .5)); drawSpr('littlejack', an, h.th >= 0 ? Math.min(A.frames - 1, Math.floor(h.th * A.fps)) : Math.floor(h.t * A.fps) % A.frames, x, h.z, h.face < 0); });
  for (const b of h.b) { const [X, Z, Y] = helperAt(b); push(Z + 1, () => { shadow(X, Z, 8); glow(X - cam.x, Z - Y, 26, '255,130,30', .3); drawSpr('jackbomb', 'rot', frameAt('jackbomb', 'rot', b.t), X - cam.x, Z - Y, b.x1 < b.x0, { scale: PX * .72 }); }); }
}

// ------------------------------------------------------------ THE SHINIGAMI, THE GARGOYLE, THE MASKED MURDERER (v69). Whatever they do has state 'mon' and e.mo = { k: what, a: its numbers from balance.js, t: seconds in it, p2 }
const MONK = { shinigami: 1, gargoyle: 1, murderer: 1, lurker: 1, witch: 1, baron: 1, doll: 1, cosmicCommander: 1 }, WF = () => Math.max(1, DF().windup), RED = '255,44,60';
function startMon(e, k, a, p2) { e.state = 'mon'; e.cur = null; e.moving = false; e.face = P.x > e.x ? 1 : -1; e.mo = { k, a, t: 0, p2: !!p2, w: (a.windup || 0) * WF(), hits: new Map(), n: 0, hum: 0, x0: e.x, z0: e.z, y0: e.y }; const q = MONS[k]; if (q.start) q.start(e, e.mo, a); }
function endMon(e, rt) { e.state = 'recover'; e.cur = null; e.mo = null; e.air = false; e.hard = false; e.rt = rt; e.swCd = Math.max(e.swCd, .5); }
const lineUp = (e, dt, v) => { e.face = P.x > e.x ? 1 : -1; e.z = clamp(e.z + clamp(P.z - e.z, -v * dt, v * dt), ZMIN, ZMAX); };
const monHurt = (e, a, x) => hurtPlayer((a.dmg || 0) * S().dmgMult, x == null ? e.x : x, e);
function spinAround(e, m, a, dt, top) {      // blades all round: everybody inside the ring is cut, again and again
  if ((m.hum -= dt) <= 0) { m.hum = .24; AU.sfx('scytheWhirl', 1.2, .8); } if (Math.random() < dt * 20) addFx('dust', e.x + rnd(-90, 90), e.z + rnd(-10, 16), 0, { dur: .45, scale: .45, face: Math.random() < .5 ? 1 : -1 });
  eachUp(() => { if ((m.hits.get(P) || 0) > m.t || P.state === 'down' || P.inv > 0 || P.y > (top || 104)) return; const u = (P.x - e.x) / (a.radius + P.w * .25), v = (P.z - e.z) / a.depth; if (u * u + v * v < 1) { m.hits.set(P, m.t + a.tick); monHurt(e, a); } });
}
const MONS = {
  // ---- the Shinigami: both blades out, round and round after the player
  whirl: { start() { AU.sfx('unsheathe', .9); AU.sfx('rasp', .85); }, upd(e, m, a, dt) {
    if (m.t < m.w) { e.face = P.x > e.x ? 1 : -1; return; } const v = a.speed * slowF(e) * Math.min(1, (m.t - m.w) * 3), dx = P.x - e.x, dz = P.z - e.z; if (Math.abs(dx) > 8) e.x += sgn(dx) * v * dt; if (Math.abs(dz) > 3) e.z = clamp(e.z + sgn(dz) * v * .5 * dt, ZMIN, ZMAX); spinAround(e, m, a, dt); if (m.t >= m.w + a.time) endMon(e, .7);
  } },
  // half health: both swords go up into the sky, and for five seconds it rains swords on wherever somebody stands
  swordrain: { start(e) { AU.sfx('reaperCall', .8); e.srain = null; }, upd(e, m, a, dt) {
    const u = m.t - m.w; if (u < 0) return; if (!m.on) { m.on = true; m.next = .35; AU.sfx('slashBig', .8); AU.sfx('scythe', 1.2); for (const s of [-1, 1]) addFx('swordup', e.x + s * 30, e.z + 1, 150, { dur: .5, vy: 1500 }); addFx('ring', e.x, e.z, 120, { dur: .5, col: RED, r: 190 }); }
    m.next -= dt; if (m.next <= 0 && u < a.time) {
      m.next += a.gap; const L = players.filter(q => !q.out && q.hp > 0), q = L[m.n % L.length] || P, drop = (x, z) => hazards.push({ kind: 'sword', t: 0, x: clamp(x, cam.x + 24, cam.x + W - 24), z: clamp(z, ZMIN, ZMAX), warn: a.warn, dur: a.warn + .95, r: a.radius, dmg: a.dmg * S().dmgMult, e, tilt: rnd(-.12, .12) }); m.n++; drop(q.x + rnd(-8, 8), q.z + rnd(-3, 3)); if (m.n % 2) drop(q.x + (Math.random() < .5 ? -1 : 1) * rnd(90, 230), q.z + rnd(-50, 50));
    }
    if (u >= a.time + a.warn + .15) { AU.sfx('unsheathe', 1.1); for (const s of [-1, 1]) addFx('glint', e.x + s * 24, e.z + 2, 60, { dur: .35, vx: 0, vy: 60, cold: true }); endMon(e, .55); }
  } },
  // half health: the lane shows, and he comes down it with both swords going
  flurry: { start() { AU.sfx('unsheathe', 1.1); AU.sfx('unsheathe', .8, .7); }, upd(e, m, a, dt) {
    if (m.t < m.w) { if (m.t < .35 * WF()) lineUp(e, dt, 230); return; } const x0 = e.x, u = m.t - m.w; if (!m.on) { m.on = true; AU.sfx('dive', .9); } e.x += e.face * a.speed * Math.min(1, .35 + u * 4) * dt; if ((m.hum -= dt) <= 0) { m.hum = .09; AU.sfx('flurry', rnd(.85, 1.1), .8); addFx('smokebit', e.x - e.face * rnd(20, 70), e.z + 1, rnd(10, 90), { dur: rnd(.3, .6), vx: -e.face * 60, vy: rnd(0, 40), s: rnd(5, 10) }); }
    const f = e.face, lo = Math.min(x0, e.x) - (f < 0 ? 96 : 0), hi = Math.max(x0, e.x) + (f > 0 ? 96 : 0); eachUp(() => { if (m.hits.has(P) || !hitsPlayer(lo, hi, 0, 118, e.z, a.depth)) return; m.hits.set(P, 1); monHurt(e, a, e.x - f * 30); for (let k = 0; k < 4; k++) addFx('gash', P.x + rnd(-12, 12), P.z + 2, rnd(30, 74), { dur: .22, face: f, rot: rnd(-1, 1), n: 1, s: 1.2, hue: null, delay: k * .05 }); });
    if (f > 0 ? e.x > cam.x + W - 70 : e.x < cam.x + 70) { e.x = clamp(e.x, cam.x + 70, cam.x + W - 70); endMon(e, .95); }
  } },
  // ---- the Masked Murderer: axe, cleaver, both
  combo: { start(e, m) { m.T = [.62, 1.24, 1.98].map((t, i) => t * (i ? 1 : 1) * WF()); noiseOf(e, .6, .8); }, upd(e, m, a, dt) {
    const T = m.T, i = m.n; if (i > 2) { if (m.t > T[2] + .55) { endMon(e, .35); e.swCd = a.rest; } return; } const s0 = i ? T[i - 1] + .16 : 0; if (m.t >= s0 && m.i !== i) { m.i = i; e.face = P.x > e.x ? 1 : -1; } if (m.t > s0 && m.t < T[i]) { if (Math.abs(P.x - e.x) > 60) e.x += e.face * 92 * dt; e.z = clamp(e.z + clamp(P.z - e.z, -46 * dt, 46 * dt), ZMIN, ZMAX); }
    if (m.t < T[i]) return; if (!m.sfx) { m.sfx = true; AU.sfx(...[['slashBig', .7], ['slash', .8], ['slashBig', .6]][i]); if (i === 2) { AU.sfx('slam', 1.1, .7); cam.shake = Math.max(cam.shake, 8); addFx('crackhit', e.x + e.face * 84, e.z + 3, 0, { dur: 1.2 }); } }
    const f = e.face, x0 = e.x - f * 12, x1 = e.x + f * a.reach[i]; if (!m.hit && strike(e, () => { if (!hitsPlayer(Math.min(x0, x1), Math.max(x0, x1), 0, 116, e.z, 26)) return false; hurtPlayer(a.dmgs[i] * S().dmgMult, e.x, e); return true; })) m.hit = true; if (m.t > T[i] + .13) { m.n++; m.sfx = m.hit = false; }
  } },
  // the cleaver flies out half a screen, hangs there spinning, and comes back to his open hand
  cleaver: { start() { AU.sfx('unsheathe', .7); }, upd(e, m, a, dt) {
    if (m.t < m.w) { if (m.t < m.w - a.lock) lineUp(e, dt, 150); return; } if (!m.on) { m.on = true; AU.sfx('starThrow', .6); AU.sfx('scythe', 1.3, .7); eshots.push({ kind: 'cleaver', x: e.x + e.face * 66, z: e.z, y: 76, vx: 0, vz: 0, vy: 0, g: 0, dir: e.face, d: 0, ph: 'out', pt: 0, t: 0, a, owner: e, hits: new Set(), life: 9 }); }
    const s = eshots.find(q => q.kind === 'cleaver' && q.owner === e && q.life > 0); if (!s) { endMon(e, .35); return; } if (s.ph === 'back' && Math.random() < dt * 40) { const k = rnd(0, 1), x = e.x + e.face * 62, y = 84; addFx('boonmote', x + (s.x - x) * k, e.z + 2, y + (s.y - y) * k, { dur: .35, vx: (x - s.x) * .6, vy: 10, col: '255,50,60' }); }
  } },
  // half health: his eyes flash, he is gone, and he is there again where the red ring was
  blink: { start(e) { AU.sfx('reaperCall', 1.1); addFx('ring', e.x, e.z, 110, { dur: .5, col: RED, r: 120 }); }, upd(e, m, a, dt) {
    if (m.t < m.w) return; const u = m.t - m.w; if (!m.gone) { m.gone = true; e.air = true; m.q = P; AU.sfx('smoke', .7); smokeOut(e); }
    if (u < a.wait) { const q = m.q && !m.q.out && m.q.hp > 0 ? m.q : P; if (m.tx == null || u < a.wait - a.lock) { m.tx = clamp(q.x, cam.x + 60, cam.x + W - 60); m.tz = q.z; } return; }
    if (!m.back) { m.back = true; e.air = false; e.x = m.tx; e.z = m.tz; AU.sfx('smoke', .9); AU.sfx('slashBig', .7); smokeOut(e); cam.shake = Math.max(cam.shake, 9); addFx('ring', e.x, e.z, 6, { dur: .4, col: RED, r: a.radius * 1.4 }); } spinAround(e, m, a, dt); if (u >= a.wait + a.time) endMon(e, 1.05);
  } },
  // ---- the Gargoyle: down with the claws first, through whoever stands there, and slowly up again
  swoop: { start(e) { AU.sfx('shriek', .6); }, upd(e, m, a, dt) {
    if (m.t < m.w) { e.face = P.x > e.x ? 1 : -1; e.y += (118 - e.y) * Math.min(1, 5 * dt); if (m.tx == null || m.t < m.w - a.lock) { m.tx = clamp(P.x, cam.x + 40, cam.x + W - 40); m.tz = P.z; } m.x0 = e.x; m.z0 = e.z; m.y0 = e.y; m.D = Math.max(.34, Math.abs(m.tx - e.x) / a.speed); return; }
    const u = (m.t - m.w) / m.D; if (!m.on) { m.on = true; AU.sfx('swoop', .7); e.face = m.tx > e.x ? 1 : -1; } if (u < 1) { const q = u * u; e.x = m.x0 + (m.tx - e.face * 46 - m.x0) * u; e.z = clamp(m.z0 + (m.tz - m.z0) * u, ZMIN, ZMAX); e.y = m.y0 + (6 - m.y0) * q; return; }
    const v = m.t - m.w - m.D; if (!m.dn) { m.dn = true; AU.sfx('clawBig', .7); addFx('dust', e.x + e.face * 40, e.z + 3, 0, { dur: .4, scale: .8, face: e.face }); } if (v < .16) { e.x += e.face * 330 * dt; const x0 = e.x - e.face * 20, x1 = e.x + e.face * 78; if (!m.hit && strike(e, () => { if (!hitsPlayer(Math.min(x0, x1), Math.max(x0, x1), 0, 104, e.z, 24)) return false; monHurt(e, a); return true; })) m.hit = true; }
    e.y += (12 - e.y) * Math.min(1, 6 * dt); if (v > .42) { e.gb = { high: false, t: 0, T: rnd(2.4, 3.2) }; endMon(e, .25); }
  } },
  rock: { start(e, m) { AU.sfx('quake', 1.4, .6); e.gb.high = true; }, upd(e, m, a, dt) {
    e.y += (122 + 5 * Math.sin(e.at * 5) - e.y) * Math.min(1, 5 * dt); if (m.t < m.w) { e.face = P.x > e.x ? 1 : -1; if (m.tx == null || m.t < m.w - a.lock) { m.tx = clamp(P.x, cam.x + 30, cam.x + W - 30); m.tz = P.z; } return; }
    if (!m.on) { m.on = true; const T = a.flight, x = e.x + e.face * 74, y = e.y + 118; AU.sfx('lob', .7); eshots.push({ kind: 'boulder', x, z: e.z, y, tx: m.tx, tz: m.tz, vx: (m.tx - x) / T, vz: (m.tz - e.z) / T, g: 700, vy: (.5 * 700 * T * T - y) / T, T, r: a.radius, dmg: a.dmg * S().dmgMult, owner: e, life: T + .5, t: 0 }); } if (m.t > m.w + .45) { e.gb.t = 0; endMon(e, .1); }
  } },
  // half health: down, wings shut, stone. Nothing hurts him, and he grows back a little (never above the half)
  shell: { start(e) { AU.sfx('cloak', .6); }, upd(e, m, a, dt) {
    const D = .45, C = .75, u = m.t - D; if (u < 0) { e.y = m.y0 * (1 - ease(m.t / D)); return; } if (!m.dn) { m.dn = true; e.y = 0; AU.sfx('slam', 1.1); cam.shake = Math.max(cam.shake, 8); for (const s of [-1, 1]) addFx('dust', e.x + s * 40, e.z + 3, 0, { dur: .5, scale: .9, face: s }); }
    if (u > C * .7 && !m.on) { m.on = true; e.hard = true; AU.sfx('stoneHum', .7); AU.sfx('quake', 1.3, .6); addFx('ring', e.x, e.z, 40, { dur: .5, col: '210,214,210', r: 130 }); }
    if (u > C && u < C + a.time) { const top = e.maxHp * e.d.phase2.at, add = Math.min(Math.max(0, top - e.hp), e.maxHp * a.heal / a.time * dt); e.hp += add; m.got = (m.got || 0) + add; if (Math.random() < dt * 9) addFx('heal' in SP ? 'heal' : 'glint', e.x + rnd(-34, 34), e.z + 3, rnd(20, 90), { dur: .5, vx: 0, vy: 50 }); }
    if (u >= C + a.time && !m.out) { m.out = true; e.hard = false; if (m.got > 1) addText(e.x, e.z, e.h + 6, '+' + Math.round(m.got), '#6f6'); AU.sfx('shatter', .6); AU.sfx('roar', 1.1, .7); cam.shake = Math.max(cam.shake, 10); stoneBits(e.x, e.z, 50, 24); } if (u >= C + a.time + .7) { e.gb = { high: true, t: 0, T: rnd(2.4, 3.4) }; endMon(e, .05); }
  } }
};
function smokeOut(e) { for (let k = 0; k < 22; k++) addFx('smokebit', e.x + rnd(-40, 40), e.z + rnd(-2, 4), rnd(0, 140), { dur: rnd(.4, .9), vx: rnd(-90, 90), vy: rnd(-10, 90), s: rnd(8, 20) }); for (let k = 0; k < 14; k++) addFx('cinder', e.x + rnd(-30, 30), e.z + 2, rnd(10, 130), { dur: rnd(.3, .7), vx: rnd(-160, 160), vy: rnd(-20, 160) }); }
function stoneBits(x, z, y, n) { for (let k = 0; k < n; k++) addFx('rind', x + rnd(-34, 34), z + 2, y + rnd(-34, 40), { dur: rnd(.5, 1), vx: rnd(-240, 240), vy: rnd(60, 300), s: rnd(2, 6), col: ['#83878b', '#b2b5b6', '#575a64'][k % 3] }); }
// the Gargoyle between two attacks: up out of reach for a while, then down low, and up again. e.gb = { high, t, T }
function gargoyleMove(e, dt) {
  const g = e.gb || (e.gb = { high: true, t: 0, T: 2.6 }), dx = P.x - e.x; e.moving = true; e.hov = true; g.t += dt; if (g.t > g.T) { g.high = !g.high; g.t = 0; g.T = g.high ? rnd(2.2, 3.2) : rnd(2.8, 3.8); AU.sfx('cloak', g.high ? .7 : .55, .7); }
  if (Math.abs(dx) > 6) e.face = dx > 0 ? 1 : -1; const ty = (g.high ? 112 : 5) + Math.sin(e.at * 3.2) * 6, tx = clamp(P.x - (sgn(dx) || 1) * (g.high ? 170 + 60 * Math.sin(e.at * .8) : 92), cam.x + 60, cam.x + W - 60), tz = clamp(P.z + (g.high ? Math.cos(e.at * .9) * 40 : 0), ZMIN, ZMAX), v = e.d.speed * slowF(e) * (g.high ? 1.25 : .8); e.y += (ty - e.y) * Math.min(1, 2.8 * dt);
  const mx = tx - e.x, mz = tz - e.z; e.x += clamp(mx, -v * dt, v * dt); e.z = clamp(e.z + clamp(mz, -v * .55 * dt, v * .55 * dt), ZMIN, ZMAX); if (Math.floor(e.at * 1.25) !== Math.floor((e.at - dt) * 1.25)) AU.sfx('cloak', .5, .35);
}
// what the three of them decide, once a frame while they are free. true = something has begun
function monThink(e) {
  if (P.state === 'down' || G.state === 'dying' || !e.inView) return false; const dx = Math.abs(P.x - e.x), dz = Math.abs(P.z - e.z);
  for (const ab of e.ab.slice().sort((a, b) => a.cd - b.cd)) if (ab.cd <= 0 && MONS[ab.a.type] && (ab.a.type === 'cleaver' ? dx > 130 && dx < ab.a.reach + 40 : ab.a.type === 'whirl' ? dx < 380 : ab.a.type === 'gas' ? dx < ab.a.reach - 40 : ab.a.type === 'bash' ? dx > 120 : ab.a.type === 'potion' ? dx > 70 : ab.a.type === 'lunge' ? dx > 100 && dx < ab.a.reach + 60 : ab.a.type === 'rock' ? e.gb && dx > 60 : ab.a.type === 'rifle' ? !e.p2 && dx > 120 : ab.a.type === 'tendrils' ? e.p2 && dx < ab.a.reach && dz < 30 : true)) { ab.cd = rr(ab.a.interval) * (e.p2 && e.d.phase2.haste || 1); startMon(e, ab.a.type, ab.a); return true; }
  const cl = e.p2 && e.d.phase2.claws; if (cl && e.swCd <= 0 && dx < cl.near && dz < 22) { startMon(e, 'claws', cl); return true; }
  if (e.d.combo && e.swCd <= 0 && dx < e.d.combo.near && dz < 22) { startMon(e, 'combo', e.d.combo); return true; } return false;
}
function updCleaver(s, dt) {
  const e = s.owner, a = s.a; if (!e || e.dead) { s.life = 0; return; } s.t += dt; s.pt += dt; const x0 = s.x, hx = e.x + e.face * 65, next = p => { s.ph = p; s.pt = 0; s.hits = new Set(); }; if ((s.hum = (s.hum || 0) - dt) <= 0) { s.hum = .2; AU.sfx('scytheWhirl', 1.5, .7); }
  if (s.ph === 'out') { const v = a.speed * (1 - .72 * s.d / a.reach) * dt; s.d += v; s.x += s.dir * v; if (s.d >= a.reach * .985 || s.x < cam.x + 20 || s.x > cam.x + W - 20) next('hang'); } else if (s.ph === 'hang') { if (s.pt >= a.hang) { next('back'); AU.sfx('reaperCall', 1.4, .5); } }
  else { const d = hx - s.x, v = a.back * Math.min(1, .25 + s.pt * 2.4) * dt; if (Math.abs(d) <= v + 8) { s.life = 0; AU.sfx('anchorGrab', 1.6, .5); return; } s.x += Math.sign(d) * v; }
  const lo = Math.min(x0, s.x) - 30, hi = Math.max(x0, s.x) + 30; eachUp(() => { if (s.hits.has(P) || P.state === 'down' || P.inv > 0 || P.x + P.w * .3 < lo || P.x - P.w * .3 > hi || Math.abs(P.z - s.z) > a.depth || P.y > 88) return; s.hits.add(P); hurtPlayer(a.dmg * S().dmgMult, s.x + (s.x > P.x ? 20 : -20), e, true); });
}
function updBoulder(s, dt) {
  s.x += s.vx * dt; s.z += s.vz * dt; s.y += s.vy * dt; s.vy -= s.g * dt; s.t += dt; s.life -= dt; let on = s.y <= 6 || s.life <= 0; eachUp(() => { if (P.state !== 'down' && P.inv <= 0 && Math.abs(P.x - s.x) < P.w * .45 + 16 && Math.abs(P.z - s.z) < 18 && s.y > P.y - 14 && s.y < P.y + P.h + 6) on = true; }); if (!on) return;
  s.life = 0; AU.sfx('slam', 1.1); AU.sfx('shatter', .55, .8); cam.shake = Math.max(cam.shake, 10); addFx('crackhit', s.x, s.z, 0, { dur: 1.3 }); addFx('ring', s.x, s.z, 4, { dur: .4, col: '214,206,190', r: s.r * 1.6 }); for (const d of [-1, 1]) addFx('dust', s.x + d * s.r * .5, s.z + 2, 0, { dur: .6, scale: 1, face: d }); for (let k = 0; k < 20; k++) addFx('rind', s.x + rnd(-14, 14), s.z + 2, Math.max(4, s.y) + rnd(0, 24), { dur: rnd(.5, 1), vx: rnd(-240, 240), vy: rnd(80, 300), s: rnd(3, 7), col: ['#867e70', '#aea693', '#5e584e'][k % 3] });
  eachUp(() => { if (P.inv <= 0 && P.y < 100 && inSpot(s.x, s.z, s.r, s.r * .42)) hurtPlayer(s.dmg, s.x, s.owner); });
}
function drawMonFloor() {      // where it is going to hurt
  drawMindFloor();
  for (const e of enemies) {
    if (e.dead || e.state !== 'mon') continue; const m = e.mo, a = m.a, p = clamp(m.t / (m.w || 1), 0, 1), x = e.x - cam.x; if (m.k === 'whirl') warnRing(x, e.z, a.radius, a.depth, p, RED); if (m.k === 'flurry' && m.t < m.w && m.t > .35 * WF()) reapLane(x + e.face * 30, e.face > 0 ? W + 20 : -20, e.z, a.depth, clamp((m.t - .35) / (m.w - .35), 0, 1), e.face);
    if (m.k === 'stretch' && m.t < m.w) reapLane(x + e.face * 40, x + e.face * a.reach, e.z, a.depth, p, e.face); if (m.k === 'tendrils' && m.t < m.w) reapLane(x + e.face * 30, x + e.face * a.reach, e.z, a.depth, p, e.face); if (m.k === 'rifle' && m.t < m.w) reapLane(x + e.face * 54, e.face > 0 ? W + 20 : -20, e.z, 11, p, e.face);
    if (m.k === 'lunge' && m.t < m.w) reapLane(x + e.face * 34, x + e.face * (a.reach + 96), e.z, a.depth, p, e.face);
    if (m.k === 'cleaver' && m.t < m.w) reapLane(x + e.face * 40, x + e.face * (a.reach + 70), e.z, a.depth, p, e.face); if (m.k === 'swoop' && m.t < m.w + m.D) warnRing(m.tx - cam.x, m.tz, 58, 24, clamp(m.t / (m.w + m.D), 0, 1), '255,150,70'); if (m.k === 'rock' && m.t < m.w && m.t > m.w * .3) warnRing(m.tx - cam.x, m.tz, a.radius, a.radius * .42, .3 * p, '255,150,70');
    if (m.k === 'blink' && m.gone) warnRing((m.back ? e.x : m.tx) - cam.x, m.back ? e.z : m.tz, a.radius, a.depth, m.back ? 1 : clamp((m.t - m.w) / a.wait, 0, 1), RED);
  }
  for (const e of enemies) if (e.empC && !e.dead) for (const q of players) if (!q.out && q.hp > 0) warnRing(q.x - cam.x, q.z, 40, 15, clamp(1 - e.empT / (e.d.emp.charge * WF()), 0, 1), COSMIC);      // now dash
  for (const s of eshots) if (s.kind === 'boulder') warnRing(s.tx - cam.x, s.tz, s.r, s.r * .42, clamp(.3 + .7 * s.t / s.T, 0, 1), '255,150,70');
}
function drawSwordHaz(h, x, z) {      // the shadow of a sword, the sword, and the sword standing in the ground
  const F = .2; if (h.t < h.warn - F) return; const u = (h.t - h.warn + F) / F; if (u < 1) { drawSpr('swordfall', 'fall', 0, x, z - 560 * (1 - u), false); return; } const a = clamp((h.dur - h.t) / .35, 0, 1); drawSpr('swordfall', 'stuck', 0, x, z, false, { alpha: a, rot: h.tilt + (u < 2.4 ? .06 * Math.sin(G.clock * 90) * (2.4 - u) : 0) });
}
function monItems(items) {      // two red lights in the empty air: here he is going to appear
  for (const e of enemies) if (e.state === 'mon' && !e.dead && e.mo.k === 'blink' && e.mo.gone && !e.mo.back) { const m = e.mo, u = clamp((m.t - m.w) / m.a.wait, 0, 1); items.push({ z: m.tz + 1, f: () => { const x = m.tx - cam.x, y = m.tz - 122; ctx.save(); ctx.globalAlpha = u; for (const d of [-9, 8]) { glow(x + d, y, 15 + 8 * u, '255,30,40', .7); ctx.fillStyle = '#ffd8c8'; ctx.fillRect(Math.round(x + d) - 2, Math.round(y) - 1, 4, 3); } ctx.restore(); redFumes(x, m.tz, 120, 14, .55 * u); } }); }
}
function redFumes(x, y, h, n, al, col) { const t = G.clock; for (let i = 0; i < n; i++) { const u = (t * (.24 + i % 4 * .05) + i * .377) % 1, X = x + Math.sin(i * 2.4 + t * .8) * (h * .26 + h * .14 * u), Y = y - 4 - u * h * 1.05, r = h * (.05 + .07 * u); ctx.fillStyle = `rgba(${col || (i % 3 ? '170,14,28' : '230,50,54')},${al * Math.sin(u * Math.PI)})`; ctx.beginPath(); ctx.arc(Math.round(X), Math.round(Y), r, 0, 7); ctx.fill(); } }
function monFrame(e) {
  if (e.type === 'doll') return dollFrame(e); if (e.type === 'cosmicCommander') return commanderFrame(e);
  const sp = SP[e.d.sprite].anims, A = (a, f) => [a, clamp(Math.floor(f), 0, sp[a].frames - 1)], L = a => [a, frameAt(e.d.sprite, a, e.mo ? e.mo.t : e.at)], m = e.mo;
  if (e.state === 'mon') {
    const a = m.a, p = m.w ? m.t / m.w : 1, u = m.t - m.w; if (e.type === 'witch' || e.type === 'baron') return swampFrame(e, A, L, m); switch (m.k) {
      case 'whirl': return p < 1 ? A('ready', p * 6) : L('whirl'); case 'flurry': return p < 1 ? A('ready', Math.min(5, p * 7)) : L('flurry'); case 'swordrain': return p < 1 ? A('toss', p * 3) : u < .26 ? A('toss', 3 + u / .1) : u > a.time + a.warn - .05 ? A('toss', 5) : L('rain');
      case 'combo': { const i = Math.min(2, m.n), T = m.T, an = ['swing', 'swing2', 'swing3'], s0 = i ? T[i - 1] + .13 : 0; if (m.n > 2) return A('swing3', 7 + (m.t - T[2] - .13) / .1); if (m.t >= T[i]) return A(an[i], 6 + (m.t - T[i]) / .08); return A(an[i], Math.min(5.5, (i ? 1.5 : 0) + (m.t - s0) / (T[i] - s0) * (i ? 4.5 : 6))); }
      case 'lunge': return p < 1 ? A('wind', p * 6.5) : m.dn ? A('swing', 7 + (u - m.dn) / .1) : L('lunge'); case 'brood': return L('cry');
      case 'cleaver': return p < 1 ? A('throw', Math.min(5, p * 6)) : u < .22 ? A('throw', 6 + u / .1) : L('pull'); case 'blink': return p < 1 ? A('flash', p * 6) : m.back ? L('whirl') : A('flash', 5);
      case 'swoop': { if (p < 1) return A('swoop', p < .4 ? 0 : 1); const q = u / m.D; return q < .55 ? A('swoop', 2) : q < 1 ? A('swoop', 3) : A('swoop', u - m.D < .2 ? 4 : 5); } case 'rock': return p < 1 ? A('rock', Math.min(2, p * 3.4)) : A('rock', 3 + u / .16);
      case 'shell': { const q = m.t - .45; return q < 0 ? A('land', 0) : q < .75 ? A('stone', q / .75 * 7) : q < .75 + a.time ? A('stone', 6) : A('stone', 6 - (q - .75 - a.time) / .7 * 6); }
    }
  }
  if (e.type === 'gargoyle') return [e.y > 3 || e.state !== 'recover' ? 'fly' : 'stand', frameAt('gargoyle', 'fly', e.at)]; return null;
}
// ---- how they arrive
function enterPortal(s, dt, at) {      // the Shinigami: a hole full of red light opens in the ground, and he climbs out of it
  const t = s.t, C = 1.9, E = 4.3, b0 = s.b; if (at(.2)) { AU.sfx('reaperCall', .7); AU.sfx('quake', .8); } s.dark = .55 * ease(t / 1) * (1 - ease((t - E - .4) / .9)); s.portal = ease((t - .4) / .9) * (1 - ease((t - E - .1) / .7)); if (t > .5 && t < 1.6) cam.shake = Math.max(cam.shake, 3);
  if (s.portal > .3 && Math.random() < dt * 34 * s.portal) addFx('cinder', s.x + rnd(-110, 110), s.z + rnd(-14, 14), 2, { dur: rnd(.6, 1.2), vx: rnd(-16, 16), vy: rnd(50, 170) }); if (at(C)) { sceneBoss(0, ['climb', 0]); AU.sfx('rasp', .8); } if (at(C + .75) || at(C + 1.25)) { AU.sfx('fist', .7, .7); cam.shake = Math.max(cam.shake, 4); } if (at(3.6)) AU.sfx('cloak', .7);
  const b = s.b || b0; if (b) { const u = (t - C) / (E - C); b.veil = u < 1 ? `rgba(90,4,14,${.5 * (1 - u)})` : null; b.cut = u < 1 ? ['climb', Math.min(13, Math.floor(u * 14))] : speaks(t, E + .8, 'shinigami') ? loopCut(b, 'talk') : t > E + 4 && t < E + 4.9 ? loopCut(b, 'whirl') : loopCut(b, 'stand'); }
  if (at(E)) { AU.sfx('unsheathe', .9); AU.sfx('unsheathe', 1.15, .7); for (const d of [-1, 1]) addFx('glint', s.x + d * 34, s.z + 2, 44, { dur: .4, vx: 0, vy: 40, cold: true }); addFx('ring', s.x, s.z, 40, { dur: .5, col: RED, r: 170 }); } if (at(E + .8)) { say('shinigami', b); cam.shake = Math.max(cam.shake, 8); } if (at(E + 4)) { AU.sfx('scytheWhirl', 1.1); announce(RED); }
}
function enterGargoyle(s, dt, at) {      // his shadow first, then he
  const t = s.t, L = 1.75; if (at(.3)) AU.sfx('falling', .8); s.sh = t < L ? ease((t - .3) / 1.4) : 0; if (at(1.25)) sceneBoss(620, ['swoop', 2]); const b = s.b; if (b) { b.y = t < L ? 620 * (1 - (t - 1.25) / (L - 1.25)) : t > 4.35 ? 60 * ease((t - 4.35) / .8) : 0; const u = t - L; b.cut = u < 0 ? ['swoop', 2] : u < .75 ? ['land', Math.min(5, Math.floor(u / .13))] : u > .95 && u < 2.45 ? loopCut(b, 'roar') : t > 4.35 ? loopCut(b, 'fly') : loopCut(b, 'stand'); }
  if (at(L)) { crash(s.x, s.z, 1.1); AU.sfx('boom', .7, .7); stoneBits(s.x, s.z, 20, 26); } if (at(L + .95)) { AU.sfx('roar', .85); AU.sfx('shriek', .5, .8); AU.sfx('drake', 1.15, .6); for (let k = 0; k < 3; k++) addFx('ring', s.x, s.z, 90, { dur: .7, col: '255,80,60', r: 240 + k * 130, delay: k * .16 }); } if (t > L + .95 && t < L + 2.4) cam.shake = Math.max(cam.shake, 6); if (at(4.35)) { AU.sfx('cloak', .55, 1.2); announce('255,60,50'); }
}
function enterMurderer(s, dt, at) {      // she runs for her life, and he does not have to run
  const t = s.t, IN = 2.7, V = 178, b0 = s.b; if (at(.1)) AU.music('menu', false); if (at(.15)) { s.npc = { x: cam.x + W + 70, z: ZMIN + 34, t: 0 }; AU.sfx('scream', 1.25); } if (at(1.9)) AU.sfx('scream', 1.35, .6); if (s.npc) { const n = s.npc; n.t += dt; n.x -= 318 * dt; if (G.say && G.say.key === 'woman') for (const k of ['x0', 'tx', 'cx']) G.say[k] -= 318 * dt; if (Math.random() < dt * 9) addFx('puff', n.x + 14, n.z + 1, 0, { dur: .3, scale: .6 }); if (n.x < cam.x - 90) s.npc = null; } if (at(.75)) say('woman', { x: s.npc.x, z: s.npc.z, y: 0, face: -1 });
  s.dark = .5 * ease((t - 1.8) / 1.4) * (1 - ease((t - 8.4) / .8)); if (at(IN)) { sceneBoss(0, ['walk', 0]); s.b.x = cam.x + W + 110; AU.sfx('heart', .8); } const b = s.b || b0; if (!b) return; const d = b.x - s.x, go = d > 1; if (go) { b.x -= Math.min(d, V * dt); if (Math.floor(b.at * 1.84) !== Math.floor((b.at - dt) * 1.84)) { AU.sfx('fist', .5, .7); cam.shake = Math.max(cam.shake, 3); } } else if (!s.there) s.there = t;
  const T = s.there ? t - s.there : -1; b.cut = go ? loopCut(b, 'walk') : T > .5 && T < .5 + SAY.murderer.dur ? loopCut(b, 'talk') : T > 4.3 && T < 5.1 ? ['flash', Math.min(5, Math.floor((T - 4.3) / .1))] : loopCut(b, 'stand'); const o = T - dt, q = v => o < v && T >= v; if (s.there && q(.5)) say('murderer', b); if (s.there && q(4.4)) announce(RED);
}
function monSceneItems(items, s, x, z) {
  if (s.portal > 0) { const f = frameAt('bloodportal', 'open', s.t), sc = PX * s.portal; items.push({ z: -1, f: () => { ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, z, 230 * s.portal, 74 * s.portal, '220,24,34', .5); ctx.restore(); drawSpr('bloodportal', 'open', f, x, z, false, { scale: sc }); } }); items.push({ z: z + 3, f: () => drawSpr('bloodportal', 'rim', f, x, z, false, { scale: sc }) }); }
  if (s.tele > .01) items.push({ z: z - 1, f: () => teleDraw(x, z, s.tele, s.t) });
  if (s.mire > 0) items.push({ z: -1, f: () => puddle(x, z, s.mire, 150) });
  if (s.tux) tuxItems(s, items);
  if (s.npc) { const n = s.npc; items.push({ z: n.z, f: () => { shadow(n.x, n.z, 17); drawSpr('woman', 'run', frameAt('woman', 'run', n.t), n.x - cam.x, n.z, true); } }); }
}
// ------------------------------------------------------------ THE SWAMP LURKER and LURKER'S FEET (v70): puddles, and what comes out of them
MONS.lunge = { start(e) { AU.sfx('growl', .7); }, upd(e, m, a, dt) {      // bent back, then flat out along the lane that shows
  if (m.t < m.w) { if (m.t < m.w - a.lock) lineUp(e, dt, 170); return; } const u = m.t - m.w, x0 = e.x, f = e.face; if (!m.on) { m.on = true; m.go = 0; AU.sfx('pounce', .55); AU.sfx('tide', 1.5, .6); wetBits(e.x, e.z, 14); }
  if (m.go < a.reach) { const v = Math.min(a.reach - m.go, a.speed * Math.max(.25, 1 - Math.pow(m.go / a.reach, 4)) * dt); m.go += Math.max(v, 2); e.x += f * v; if (Math.random() < dt * 40) addFx('drop', e.x - f * rnd(20, 80), e.z + rnd(-6, 8), rnd(10, 60), { dur: .5, vx: -f * rnd(20, 120), vy: rnd(20, 120) });
    const lo = Math.min(x0, e.x) - (f < 0 ? 92 : 0), hi = Math.max(x0, e.x) + (f > 0 ? 92 : 0); eachUp(() => { if (m.hits.has(P) || !hitsPlayer(lo, hi, 0, 100, e.z, a.depth)) return; m.hits.set(P, 1); AU.sfx('clawBig', .7); monHurt(e, a, e.x - f * 30); }); if (e.x < cam.x + 60 || e.x > cam.x + W - 60) m.go = a.reach; return; }
  if (!m.dn) { m.dn = u; AU.sfx('squelch', .6); cam.shake = Math.max(cam.shake, 6); wetBits(e.x + f * 40, e.z, 12); } if (u > m.dn + .22) endMon(e, .8);
} };
// ------------------------------------------------------------ THE COSMIC COMMANDER
MONS.rifle = { start() { AU.sfx('rifleCharge'); }, upd(e, m, a, dt) {      // three shots along the lane that shows
  if (m.t < m.w) { if (m.t < m.w - a.lock) lineUp(e, dt, 150); return; } const f = e.face;
  if (m.n < a.count && m.t >= m.w + m.n * a.gap) { m.n++; m.shot = m.t; AU.sfx('rifleShot', rnd(.97, 1.04)); cam.shake = Math.max(cam.shake, 3); const x = e.x + f * 56, y = 92; eshots.push({ kind: 'cosmic', x, z: e.z, y, vx: f * a.speed, vz: 0, vy: -46 / .2, g: 0, dmg: a.dmg * S().dmgMult, owner: e, life: 4, t: 0, wide: 14 }); for (let k = 0; k < 7; k++) addFx('boonmote', x, e.z + 2, y, { dur: rnd(.15, .35), vx: f * rnd(40, 260), vy: rnd(-90, 90), col: COSMIC }); }
  if (m.t > m.w + a.count * a.gap + .4) endMon(e, .3);
} };
MONS.breakout = { start(e, m) { e.hard = true; m.h = 0; AU.sfx('commanderBreak'); }, upd(e, m, a, dt) {      // the rifle falls, the helmet bursts, and what was underneath comes out
  const u = m.t / a.time; if (u > .25 && u < .8) { cam.shake = Math.max(cam.shake, 4); if (Math.random() < dt * 40) { const w = rnd(0, 6.28), d = rnd(50, 120); addFx('boonmote', e.x + Math.cos(w) * d, e.z + 2, 96 + Math.sin(w) * d, { dur: .35, vx: -Math.cos(w) * d * 2.6, vy: -Math.sin(w) * d * 2.6, col: COSMIC }); } }
  if (u > .36 && !m.on) { m.on = true; AU.sfx('shatter', .8); cam.shake = Math.max(cam.shake, 12); G.flash = Math.max(G.flash || 0, .1); shards(e.x + e.face * 10, e.z, 142, ['#3c3a56', '#9a5ae0', '#e0c0ff'], 16, 230); for (let k = 0; k < 3; k++) addFx('ring', e.x, e.z, 120, { dur: .7, col: COSMIC, r: 200 + k * 130, delay: k * .1 }); }
  if (u > .62 && !m.lg) { m.lg = true; AU.sfx('commanderCall', .9, 1.2); } if (m.t >= a.time) { e.swCd = .3; e.empT = e.d.emp.every; endMon(e, .05); }
} };
MONS.claws = { start(e, m, a) { m.T = [m.w, m.w + a.gap * WF()]; noiseOf(e, .35, .7); }, upd(e, m, a, dt) {      // one hand, then the other together with the tendrils
  const T = m.T, i = m.n; if (i > 1) { if (m.t > T[1] + .5) { endMon(e, .2); e.swCd = a.rest; } return; } if (m.t < T[i]) { if (m.t < T[i] - .14) { e.face = P.x > e.x ? 1 : -1; if (Math.abs(P.x - e.x) > 62) e.x += e.face * 130 * dt; e.z = clamp(e.z + clamp(P.z - e.z, -60 * dt, 60 * dt), ZMIN, ZMAX); } return; }
  const f = e.face, x0 = e.x - f * 12, x1 = e.x + f * a.reach[i]; if (!m.sfx) { m.sfx = true; AU.sfx('commanderClaw', i ? .9 : 1.05); if (i) AU.sfx('tendrilLash', 1.2, .6); } if (!m.hit && strike(e, () => { if (!hitsPlayer(Math.min(x0, x1), Math.max(x0, x1), 0, 120, e.z, 25)) return false; monHurt(e, a); return true; })) m.hit = true; if (m.t > T[i] + .14) { m.n++; m.sfx = m.hit = false; }
} };
MONS.tendrils = { start() { AU.sfx('tendrilWind', 1.2, .8); }, upd(e, m, a, dt) {      // all of them at once, as far as they reach by themselves
  if (m.t < m.w) { if (m.t < m.w - .2) lineUp(e, dt, 70); return; } const u = m.t - m.w, f = e.face; if (!m.on) { m.on = true; AU.sfx('tendrilLash'); cam.shake = Math.max(cam.shake, 5); }
  if (u < .3) { const x0 = e.x - f * 10, x1 = e.x + f * a.reach * Math.min(1, .5 + u * 6); eachUp(() => { if (m.hits.has(P) || !hitsPlayer(Math.min(x0, x1), Math.max(x0, x1), 0, 110, e.z, a.depth)) return; m.hits.set(P, 1); monHurt(e, a); }); } if (u > .62) endMon(e, .35);
} };
// half health: the lane shows, and the tendrils go down it, nearly the whole street. Out of the lane, or over them with a jump. m.L = how long they are at this moment
MONS.stretch = { start(e, m) { m.L = 0; AU.sfx('tendrilWind'); }, upd(e, m, a, dt) {
  if (m.t < m.w) { if (m.t < m.w - a.lock) lineUp(e, dt, 190); return; } const u = m.t - m.w, f = e.face; if (!m.on) { m.on = true; AU.sfx('tendrilStretch'); cam.shake = Math.max(cam.shake, 10); } m.L = a.reach * (u < .18 ? ease(u / .18) : u < .42 ? 1 : 1 - ease((u - .42) / .3));
  if (u < .46) { const x0 = e.x, x1 = e.x + f * m.L; eachUp(() => { if (m.hits.has(P) || !hitsPlayer(Math.min(x0, x1), Math.max(x0, x1), 0, a.height, e.z, a.depth)) return; m.hits.set(P, 1); monHurt(e, a, P.x - f * 30); }); if (Math.random() < dt * 40) addFx('dust', e.x + f * rnd(120, Math.max(130, m.L)), e.z + rnd(0, 6), 0, { dur: .4, scale: .5, face: f }); } if (u > .78) endMon(e, .6);
} };
function updCube(e, dt) {      // the cube over his head: it glows for a second, and then it goes off. It never starts to glow while the long tendrils are out, and the tendrils never start while it glows
  const q = e.d.emp; if (!e.p2 || e.dead || e.state === 'mon' && e.mo.k === 'breakout') return; if (e.empT == null) e.empT = q.every; const C = q.charge * WF(); if (!e.empC && e.empT <= C + .02 && e.state === 'mon' && e.mo.k === 'stretch') return; e.empT -= dt;
  if (!e.empC && e.empT <= C) { e.empC = true; AU.sfx('cubeCharge'); } if (e.empT > 0) return; e.empC = false; e.empT = q.every; AU.sfx('cubePulse'); cam.shake = Math.max(cam.shake, 7); G.flash = Math.max(G.flash || 0, .05); addFx('empwave', e.x, e.z, e.y + CUBEY, { dur: .8 });
  eachUp(() => { if (P.act && P.act.type === 'dash' || P.leap) { addText(P.x, P.z, 96, 'DODGED', '#d9a6ff', 14); return; } afflict({ numb: q.numb }); });
}
const CUBEY = 184;
function commanderFrame(e) {
  const F = SP.commander.anims, A = (a, f) => [a, clamp(Math.floor(f), 0, F[a].frames - 1)], L = a => [a, frameAt('commander', a, e.at)], m = e.mo;
  if (e.state === 'mon') {
    const p = m.w ? m.t / m.w : 1, u = m.t - m.w; switch (m.k) {
      case 'breakout': return A('break', m.t / m.a.time * 14); case 'rifle': return p < 1 ? A('shoot', p * 3) : m.n < m.a.count || m.t - m.shot < .2 ? A('shoot', m.t - m.shot < .07 ? 3 : 4) : A('shoot', 5 + (m.t - m.shot - .2) / .12);
      case 'claws': { const T = m.T; return m.t < T[0] ? A('swing_b', m.t / T[0] * 3) : m.t < T[0] + .16 ? A('swing_b', 3 + (m.t - T[0]) / .08) : m.t < T[1] ? A('swing_b', 5 + (m.t - T[0] - .16) / (T[1] - T[0] - .16) * 2) : A('swing_b', 7 + (m.t - T[1]) / .1); }
      case 'tendrils': return p < 1 ? A('lash', p * 3) : A('lash', 3 + u / .085); case 'stretch': return ['stretch', Math.floor(p < 1 ? p * 4 : u < .18 ? 4 + u / .045 : u < .42 ? 8 + (u - .18) / .08 : u < .72 ? 11 + Math.min(4, (u - .42) / .06) : Math.min(17, 16 + (u - .72) / .03))];
    }
  }
  if (e.state === 'swing') { const s = e.sw, u = e.swT - s.windup; return A('swing', u < 0 ? e.swT / s.windup * 3 : 3 + u / .08); }
  return L((e.moving ? 'walk' : 'stand') + (e.p2 ? '_b' : ''));
}
function commanderDraw(e, o) {      // the cube that hangs in the air over him
  const x = e.x - cam.x, y = e.z - e.y, f = e.face, m = e.state === 'mon' ? e.mo : null;
  if (!e.p2 || m && m.k === 'breakout') return; const t = e.dc || 0, h = e.dead ? Math.max(8, CUBEY - 420 * t * t) : CUBEY + 4 * Math.sin(G.clock * 2.4), X = x + (e.dead ? 0 : f * 4), Y = y - h, c = e.empC ? clamp(1 - e.empT / (e.d.emp.charge * WF()), 0, 1) : 0, al = e.dead ? o.alpha : 1;
  if (!e.dead) glow(X, Y, 20 + 44 * c, COSMIC, .24 + .5 * c); drawSpr('empcube', 'fx', e.dead ? 0 : loopFx('empcube', G.clock * (1 + 2 * c)), X + (c ? Math.round(Math.sin(G.clock * 70) * 2 * c) : 0), Y, false, { scale: PX * (1.25 + .25 * c), alpha: al }); if (c) { pxRing(X, Y, 14 + 92 * (1 - c), 14 + 92 * (1 - c), 3, '236,170,255', .35 + .6 * c); for (let k = 0; k < 8; k++) { const v = (G.clock * 2.2 + k / 8) % 1, a = k * 2.4, r = 86 * (1 - v); ctx.fillStyle = `rgba(226,150,255,${v})`; ctx.fillRect(Math.round(X + Math.cos(a) * r) - 2, Math.round(Y + Math.sin(a) * r) - 2, 4, 4); } }
}
function enterCommander(s, dt, at) {      // a column of light out of the sky, and he is put together inside it. What he says nobody can read
  const t = s.t, A = 1.3, D = 2.7, T = 3.4; s.dark = .5 * ease(t / .8) * (1 - ease((t - 7.4) / .8)); s.tele = ease((t - .25) / .7) * (1 - ease((t - D) / .55)); if (at(.2)) AU.sfx('teleport'); if (t > .6 && t < D) cam.shake = Math.max(cam.shake, 2);
  if (s.tele > .2 && Math.random() < dt * 46 * s.tele) addFx('boonmote', s.x + rnd(-44, 44), s.z + rnd(-8, 10), rnd(0, 30), { dur: rnd(.5, 1), vx: 0, vy: rnd(120, 300), col: COSMIC }); if (at(A)) { sceneBoss(0, ['stand', 0]); s.b.fade = 0; } const b = s.b; if (!b) return;
  const u = clamp((t - A) / (D - A), 0, 1); b.fade = u < 1 ? (Math.floor(t * 22) % 3 ? u : u * .35) : null; b.veil = u < 1 ? `rgba(226,140,255,${1 - .7 * u})` : t < D + .35 ? `rgba(226,140,255,${.3 * (1 - (t - D) / .35)})` : null;
  if (at(D)) { AU.sfx('teleportIn'); cam.shake = Math.max(cam.shake, 10); G.flash = Math.max(G.flash || 0, .08); for (let k = 0; k < 3; k++) addFx('ring', s.x, s.z, 6 + k * 50, { dur: .5, col: COSMIC, r: 150 + k * 60, delay: k * .05 }); }
  b.cut = speaks(t, T, 'cosmicCommander') ? loopCut(b, 'talk') : t > T + 4 && t < T + 4.5 ? ['shoot', Math.min(2, Math.floor((t - T - 4) * 8))] : loopCut(b, 'stand'); if (at(T)) say('cosmicCommander', b); if (at(T + 4)) { AU.sfx('rifleCharge', 1.1); announce(COSMIC); }
}
function teleDraw(x, z, k, t) {      // the column itself, in bands of light that run upwards, and the ring on the ground under it
  const w = 54 * k, top = -10; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, z, 150 * k, 44 * k, COSMIC, .5); for (const [q, a] of [[1, .10], [.68, .14], [.34, .22]]) { ctx.fillStyle = `rgba(${COSMIC},${a})`; ctx.fillRect(Math.round(x - w * q), top, Math.round(w * 2 * q), z - top); }
  for (let y = 0; y < z; y += 18) { const u = (y + t * 420) % 18, v = .5 + .5 * Math.sin(y * .09 + t * 11); ctx.fillStyle = `rgba(240,190,255,${.16 * v})`; ctx.fillRect(Math.round(x - w * (.5 + .4 * v)), Math.round(z - y - u), Math.round(w * (1 + .8 * v)), 4); } ctx.restore(); for (let i = 0; i < 3; i++) { const u = (t * 1.4 + i / 3) % 1; pxRing(x, z - 190 * u, 62 * k, 17 * k, 3, '236,170,255', .8 * (1 - u) * k); }
}
// half health: he calls, four puddles open round him, and his brood climbs out. Not while most of the last ones are still about
const broodLeft = () => enemies.filter(m => m.type === 'lurkling' && !m.dead).length;
MONS.brood = { start(e) { AU.sfx('roar', .75); AU.sfx('shriek', .55, .8); }, upd(e, m, a, dt) {
  if (m.t > .25 && m.t < m.w + .5) cam.shake = Math.max(cam.shake, 4); if (!m.rg && m.t > .3) { m.rg = true; for (let k = 0; k < 3; k++) addFx('ring', e.x, e.z, 110, { dur: .7, col: '150,220,110', r: 200 + k * 120, delay: k * .15 }); }
  if (!m.on && m.t >= m.w) { m.on = true; AU.sfx('tide', 1.3, .8); for (let k = 0; k < a.count; k++) { const sx = k % 2 ? 1 : -1, sz = k < 2 ? -1 : 1; let x = e.x + sx * rnd(105, 165); if (x < cam.x + 44 || x > cam.x + W - 44) x = e.x - sx * rnd(190, 240); const q = spawnEnemy(a.minion, clamp(x, cam.x + 44, cam.x + W - 44), clamp(e.z + sz * rnd(26, 44), ZMIN + 4, ZMAX), { summoned: true }); q.spawnT = q.climb = a.climb + k * .16; q.wet = true; q.inView = true; } } if (m.t > m.w + .7) endMon(e, .35);
} };
function wetBits(x, z, n) { for (let k = 0; k < n; k++) addFx('drop', x + rnd(-34, 34), z + rnd(-6, 8), rnd(0, 20), { dur: rnd(.4, .8), vx: rnd(-150, 150), vy: rnd(80, 280) }); }
function puddle(x, z, k, r) {      // k = how far it has spread (0 to 1), r = half its width in px
  if (k <= .01) return; const t = G.clock, rx = r * k, ry = rx * .27, blob = q => { ctx.beginPath(); for (let i = 0; i <= 28; i++) { const a = i / 28 * Math.PI * 2, w = 1 + .06 * Math.sin(a * 3 + x) + .04 * Math.sin(a * 5 - x * 2 + t); ctx.lineTo(Math.round(x + Math.cos(a) * rx * q * w), Math.round(z + Math.sin(a) * ry * q * w)); } ctx.fill(); }; ctx.save(); ctx.globalAlpha = Math.min(1, k * 1.6);
  ctx.fillStyle = '#0c1a14'; blob(1.05); ctx.fillStyle = '#1d3f34'; blob(1); ctx.fillStyle = '#2c5f4a'; blob(.82); ctx.fillStyle = '#17352c'; blob(.6); ctx.strokeStyle = 'rgba(170,226,190,.55)'; ctx.lineWidth = 2; for (let i = 0; i < 2; i++) { const u = (t * .7 + i / 2) % 1; ctx.globalAlpha = (1 - u) * Math.min(1, k * 1.6); ctx.beginPath(); ctx.ellipse(x, z, rx * .9 * u, ry * .9 * u, 0, 0, 7); ctx.stroke(); }
  ctx.globalAlpha = Math.min(1, k * 1.6); ctx.fillStyle = 'rgba(206,244,214,.7)'; ctx.fillRect(Math.round(x - rx * .5), Math.round(z - ry * .45), Math.round(rx * .26), 2); ctx.fillRect(Math.round(x + rx * .2), Math.round(z + ry * .42), Math.round(rx * .16), 2); ctx.restore();
}
function drawWetClimb(e) {      // one of the brood on its way up
  const p = clamp(1 - e.spawnT / e.climb, 0, 1), x = e.x - cam.x, k = p < .25 ? p / .25 : p > .88 ? Math.max(0, (1 - p) / .12) : 1, u = clamp((p - .22) / .74, 0, 1), n = SP[e.d.sprite].anims.climb.frames; puddle(x, e.z, k, 46); if (u > 0) drawSpr(e.d.sprite, 'climb', Math.min(n - 1, Math.floor(u * n)), x, e.z, e.face < 0);
}
function enterLurker(s, dt, at) {      // black water comes up through the road, and something takes its time getting out of it
  const t = s.t, C = 1.9, E = 5.1; if (at(.2)) { AU.sfx('tide', .6, .8); AU.sfx('heart', .7); } s.dark = .4 * ease(t / 1.2) * (1 - ease((t - E - .6) / .8)); s.mire = ease((t - .3) / 1.5) * (1 - ease((t - E - 1.2) / 1.2)); if (t > .8 && t < E && Math.random() < dt * 9) { addFx('drop', s.x + rnd(-80, 80), s.z + rnd(-8, 10), 2, { dur: .5, vx: rnd(-20, 20), vy: rnd(50, 150) }); if (Math.random() < .3) AU.sfx('squelch', rnd(.5, .7), .4); }
  if (at(C)) sceneBoss(0, ['climb', 0]); if (at(C + .7) || at(C + 1.0)) { AU.sfx('squelch', .5); cam.shake = Math.max(cam.shake, 5); wetBits(s.x + 30, s.z, 8); } if (at(C + 2.1)) AU.sfx('growl', .55); const b = s.b; if (b) { const u = (t - C) / (E - C); b.veil = u < 1 ? `rgba(6,24,18,${.5 * (1 - u)})` : null; b.cut = u < 1 ? ['climb', Math.min(13, Math.floor(Math.pow(u, .85) * 14))] : t > E + .9 && t < E + 2.3 ? ['cry', Math.floor((t - E - .9) * 10) % 8] : loopCut(b, 'stand'); if (u > .4 && u < 1.2 && Math.random() < dt * 24) addFx('drop', b.x + rnd(-44, 44), b.z + 2, rnd(30, 110), { dur: .5, vx: 0, vy: -20 }); }
  if (at(E + 1.0)) { AU.sfx('roar', .7); AU.sfx('shriek', .5, .8); announce('120,220,90'); }
}
// ---- LURKER'S FEET: Jump while Block is held. Down into one puddle, up out of another at least half the field away. P.dv = { t, x0, z0, x1, z1, up }
const DV = { down: .32, under: .28, up: .36 };
function lurkDive() {
  const N = PN().lurkfeet, lo = cam.x + 44, hi = cam.x + W - 44, far = Math.min(W * N.far, Math.max(P.x - lo, hi - P.x) - 6), L = [], a = P.x - far, b = P.x + far; if (a > lo) L.push([lo, a]); if (b < hi) L.push([b, hi]); const q = pick(L.length ? L : [[P.x > cam.x + W / 2 ? lo : hi - 20, P.x > cam.x + W / 2 ? lo + 20 : hi]]);
  P.dv = { t: 0, x0: P.x, z0: P.z, x1: rnd(q[0], q[1]), z1: rnd(ZMIN + 6, ZMAX - 2) }; P.diveCd = N.cooldown; if (P.latch) detach(P.latch); P.pull = null; P.act = { type: 'block', t: 0, dur: 1e9, at: 2, fired: true, hitT: 0, lock: 9, dive: true }; P.mBuf = P.sBuf = P.rBuf = 0; P.kx = 0; P.dashT = 0; AU.sfx('squelch', .8); AU.sfx('tide', 1.7, .5); wetBits(P.x, P.z, 8);
}
function updDive(dt) {      // true = he is under way
  if (P.diveCd > 0) P.diveCd -= dt; const d = P.dv; if (!d) return false; d.t += dt; P.inv = Math.max(P.inv, .06); P.moving = false; if (!d.go && d.t >= DV.down + DV.under * .5) { d.go = true; P.x = clamp(d.x1, cam.x + 30, cam.x + W - 30); P.z = d.z1; d.x1 = P.x; } if (!d.pop && d.t >= DV.down + DV.under) { d.pop = true; AU.sfx('squelch', 1.1); AU.sfx('tide', 1.9, .5); wetBits(P.x, P.z, 10); const e = enemies.filter(q => !q.dead).sort((p, q) => Math.abs(p.x - P.x) - Math.abs(q.x - P.x))[0]; if (e) P.face = e.x > P.x ? 1 : -1; }
  if (d.t >= DV.down + DV.under + DV.up || P.state === 'down' || P.hp <= 0) { P.dv = null; P.wetT = .5; if (P.act && P.act.dive) P.act = null; P.inv = Math.max(P.inv, .3); return false; } return true;
}
function diveFloor() {      // both puddles, flat on the ground
  const d = P.dv; if (d) { const T = DV.down + DV.under + DV.up; puddle(d.x0 - cam.x, d.z0, Math.min(1, d.t / .1) * clamp((DV.down + DV.under + .1 - d.t) / .2, 0, 1), 44); puddle(d.x1 - cam.x, d.z1, clamp((d.t - DV.down * .6) / .2, 0, 1), 44); d.last = T; } else if (P.wetT > 0) { P.wetT -= .016; puddle(P.x - cam.x, P.z, clamp(P.wetT / .4, 0, 1), 44); }
}
const diveSink = () => { const d = P.dv; if (!d) return 0; const u = d.t - DV.down - DV.under; return d.t < DV.down ? ease(d.t / DV.down) : u < 0 ? 1 : 1 - ease(u / DV.up); };
const MOSS = [0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => ({ a: i * .698 + (i % 3) * .17, r: 26 + (i * 7) % 13, h: 5 + (i * 11) % 21, s: .5 + .07 * (i % 4), k: 'abcd'[(i * 3) % 4], v: .62 + .05 * (i % 3) }));
function mossFeet(front) {      // torn pads of moss that hang in the air and drift round his feet, half of them behind him. They lose their colour until he can dive again
  if (P.state === 'down') return; const on = !(P.diveCd > 0), x = P.x - cam.x, y = P.z - P.y, t = G.clock; if (!front) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, y - 4, 52, 17, on ? '90,170,50' : '70,80,60', .26); ctx.restore(); }
  for (const m of MOSS) { const w = m.a + t * m.v, s_ = Math.sin(w); if (s_ > 0 !== front) continue; const X = x + Math.cos(w) * m.r - (P.moving ? P.face * 5 : 0), Y = y - m.h + s_ * 8 + 2.4 * Math.sin(t * 2.3 + m.a * 5); drawSpr('mossbit', m.k, (frameAt('mossbit', m.k, t + m.a) | 0), X, Y, Math.cos(w * 1 + 1.57) < 0, { scale: PX * m.s * (1 + .12 * s_), tint: on ? undefined : 'rgba(84,88,82,.62)', alpha: on ? 1 : .8 }); }
  if (on) for (let i = front ? 0 : 1; i < 9; i += 2) { const u = (t * .42 + i * .271) % 1, w = i * 2.4 + t * .8; ctx.fillStyle = `rgba(${i % 4 ? '170,226,96' : '232,250,170'},${.85 * Math.sin(Math.PI * u)})`; ctx.fillRect(Math.round(x + Math.cos(w) * (18 + 12 * u)), Math.round(y - 2 - u * 34), 2, 2); }
}

// ------------------------------------------------------------ THE COMPENDIUM: a leather book. Contents, a double page for every fighter, one for every stage and one for the road. Texts: js/compendium.js, numbers: the save file.
// A double page is a "spread" (0 = contents, then the fighters, then the frighters), a page is spread x 2 + side. On an upright phone one page at a time is shown
const LORE = window.LORE, LU = LORE.ui, BOOKN = Object.fromEntries(Object.entries(LORE.frighters).map(([k, q]) => [k, q.name]));
const titleCase = t => t.toLowerCase().replace(/(^|[\s-])([a-z])/g, (m, a, b) => a + b.toUpperCase()).replace(/ (Of|The|And) /g, m => m.toLowerCase());
const BOOKP = () => BOOK.list || (BOOK.list = [...FIRSTS, ...MIDDLE, ...LAST].map(i => B.stages[i]).map(s => ({ t: s.name, n: B.campaign.first.includes(s.id) ? LU.first : B.campaign.last.includes(s.id) ? LU.last : LU.middle, L: [...s.minions, ...s.uncommon, ...s.rares].slice(0, 4), boss: s.boss })).concat({ t: LU.road, n: LU.roadSub, L: Object.keys(MONSTERS()), road: true }));
const pageAll = p => p.boss ? p.L.concat(p.boss) : p.L, onPage = (p, right) => p.road ? p.L.slice(right * 2, right * 2 + 2) : right ? [p.boss] : p.L;      // a stage: its four minions on the left, its boss on the right. The road: two and two
const BOOKALL = () => BOOK.all || (BOOK.all = new Set(BOOKP().flatMap(pageAll))), BOOK = { p: 0, run: 0, busy: false, shut: true, leaves: [], fit: {} }, bookOk = () => !G.test && !G.vs && G.state !== 'title';
function bookMet(e) { if (e.booked || !bookOk()) return; e.booked = true; if (BOOKALL().has(e.type)) SAVE.met(e.type); }
function bookKill(e) { if (bookOk() && BOOKALL().has(e.type) && !e.booked2) { e.booked2 = true; SAVE.met(e.type); SAVE.kill(e.type); } }
const SPREADS = () => 1 + HEROES.length + BOOKP().length, bookOne = () => PT, FROM = { fighters: 1, frighters: 1 + HEROES.length }, nice = n => (n || 0).toLocaleString('en'), pageAt = () => bookOne() ? BOOK.p : BOOK.p * 2;
// ---- what campaigns are counted for: every one that has been started, left early or not, also in developer mode. Not Practice or Versus. Online every player writes down his own fighter only
const tally = () => !G.test, mineOnly = () => NET.play ? [players[NET.me]] : players.filter(q => !q.ctl || q.ctl.dev !== 'bot');
function tookPerk(q, id) { perkSound(id); if (!tally() || G.vs || NET.play && q.i !== NET.me) return; const f = stats.favs || (stats.favs = {}), L = f[q.i] || (f[q.i] = []); if (L.includes(id)) return; L.push(id); SAVE.fav(q.id, id); }      // (a perk that stacks counts once in a campaign)
const perkOf = (id, who) => { const r = B.perks.major.find(q => q.id === id) || B.skillOf[id]; return r && Object.assign({}, r, r[who] || {}); };
// ---- the pages
const pic = (k, on, cls) => `<div class="fig ${cls || ''}"><u><canvas data-k="${k}"${on ? '' : ' data-dark="1"'}></canvas>${on ? '' : '<i>?</i>'}</u></div>`, headL = (a, b) => `<div class="pgh"><span>${a}</span><b>${b}</b></div>`;
function bookTree(id) {      // the skill tree of a Fighter, icons only. What a skill does stands in the label that comes up next to it (bookTip)
  const S_ = 4.4, GX = 4.4, GY = 1.1, WD = 3 * S_ + 2 * GX, HT = 4 * S_ + 3 * GY, pos = {}; TREE.rows.forEach((row, y) => row.forEach((at, x) => { pos[at] = [(WD - row.length * (S_ + GX) + GX) / 2 + x * (S_ + GX), y * (S_ + GY)]; })); let L = '';
  for (const a in TREE.links) for (const b of TREE.links[a]) L += `<path d="M${pos[a][0] + S_ / 2} ${pos[a][1] + S_}L${pos[b][0] + S_ / 2} ${pos[b][1]}"/>`;
  return `<div class="btree" style="--tw:${WD};--th:${HT}"><svg viewBox="0 0 ${WD} ${HT}">${L}</svg>${TREE.rows.flat().map(at => `<div class="bsk" tabindex="0" data-who="${id}" data-at="${at}" style="--x:${pos[at][0]};--y:${pos[at][1]};--s:${S_}">${iconHtml(B.skills[id][at].id)}</div>`).join('')}</div>`;
}
function bookTip(el) {      // the whole skill, above its icon (below it if there is no room)
  const T = $('bkTip'); if (!el || BOOK.busy) { T.classList.add('hidden'); return; } const s = B.skills[el.dataset.who][el.dataset.at]; T.innerHTML = `<b>${s.name}</b><p>${s.desc}</p>`; T.classList.remove('hidden');
  const o = $('book').getBoundingClientRect(), r = el.getBoundingClientRect(), w = T.offsetWidth, h = T.offsetHeight, gap = r.height * .16; T.style.left = clamp(r.left - o.left + r.width / 2 - w / 2, 8, o.width - w - 8) + 'px'; T.style.top = (r.top - o.top - h - gap > 4 ? r.top - o.top - h - gap : r.bottom - o.top + gap) + 'px';
}
function pageHtml(i) {
  const sp = i >> 1, right = i & 1, no = i > 1 ? `<div class="pgno">${i - 1}</div>` : '', bk = SAVE.book;
  if (sp === 0) {
    if (!right) { const n = Object.values(bk.kills).reduce((a, b) => a + b, 0), met = [...BOOKALL()].filter(k => bk.met[k]).length; return `<div class="in front"><h3>${LU.title}</h3><p class="lead">${LU.intro}</p><dl><dt>${LU.fighters}</dt><dd>${HEROES.filter(SAVE.open).length} / ${HEROES.length}</dd><dt>${LU.frighters}</dt><dd>${met} / ${BOOKALL().size}</dd><dt>${LU.killed}</dt><dd>${nice(n)}</dd></dl></div>`; }
    return `<div class="in toc"><h3>${LU.contents}</h3><button class="ch" data-go="fighters">${pic('@john', true)}<span><b>${LU.fighters}</b><small>${LU.fightersSub}</small></span></button><button class="ch" data-go="frighters">${pic('zombie', true)}<span><b>${LU.frighters}</b><small>${LU.frightersSub}</small></span></button></div>`;
  }
  if (sp < FROM.frighters) {
    const id = HEROES[sp - 1], on = SAVE.open(id), L = LORE.fighters[id], c = B.players[id];
    if (!right) { const r = SAVE.runs(id), F = Object.entries(r.perks).map(([k, n]) => [perkOf(k, id), n, k]).filter(q => q[0]).sort((a, b) => b[1] - a[1]).slice(0, 3);
      return `<div class="in who${on ? '' : ' dark'}">${headL(LU.fighters, on ? c.name : LU.unknown)}${pic('@' + id, on, 'big')}` + (on ? `<p class="lead">${L.desc}</p><dl><dt>${LU.played}</dt><dd>${nice(r.played)}</dd><dt>${LU.won}</dt><dd>${nice(r.won)}</dd></dl><div class="fav"><h4>${LU.favourites}</h4>${F.length ? `<div>${F.map(([q, n, k]) => `<span>${iconHtml(k, 'pi')}<b>${q.name}</b><small>${LU.times}${nice(n)}</small></span>`).join('')}</div>` : `<p>${LU.noFavourites}</p>`}</div>` : `<p class="lead">${id === B.unlocks.last ? LU.lockedLast : LU.lockedFighter}</p>`) + no + '</div>'; }
    if (!on) return `<div class="in moves2 dark"><i class="q">?</i>${no}</div>`;
    const mv = ([a, n, t]) => `<li>${LU.kinds[a] ? `<em>${LU.kinds[a]}</em>` : ''}<b>${n}.</b> ${t}</li>`; return `<div class="in moves2"><h4>${LU.attacks}</h4><ul>${GUIDE[id].moves.filter(m => m[0] === 'smelee' || m[0] === 'srange' || m[0] === 'ult').map(mv).join('')}</ul>${GUIDE[id].trait ? `<h4>${LU.trait}</h4><p>${GUIDE[id].trait}</p>` : ''}<h4>${LU.tree}</h4>${bookTree(id)}${no}</div>`;  }
  const p = BOOKP()[sp - FROM.frighters]; if (!p) return '<div class="in"></div>';
  return `<div class="in fr${p.road ? '' : right ? ' one' : ' four'}">${right ? '' : headL(p.n, p.t)}` + onPage(p, right).map(k => { const on = !!bk.met[k], q = LORE.frighters[k] || { name: k, desc: '', attacks: [] }; return `<div class="en${on ? '' : ' dark'}${B.enemies[k].boss ? ' boss' : ''}">${pic(k, on, !p.road && right ? 'big' : '')}<div class="tx"><b>${on ? q.name : LU.unknown}</b>${on ? `<p>${q.desc}</p><ul>${q.attacks.map(([n, t, rage], j) => `${rage && !(q.attacks[j - 1] || [])[2] ? `<li class="rg">${LU.rage}</li>` : ''}<li><b>${n}.</b> ${t}</li>`).join('')}</ul><span class="kl">${LU.killed}: ${nice(bk.kills[k])}</span>` : `<p>${LU.lockedFrighter}</p>`}</div></div>`; }).join('') + no + '</div>';
}
const bookArts = i => { const sp = i >> 1, p = BOOKP()[sp - FROM.frighters]; return p ? [...new Set(pageAll(p).map(k => SP[B.enemies[k].sprite].a))] : sp ? [SP[HEROES[sp - 1]].a] : ['john', SP.zombie.a]; };
function setPage(el, i) {      // one page of paper; if there is too much on it, the letters get a little smaller
  el.dataset.i = i; if (i < 0 || i >= SPREADS() * 2) { el.innerHTML = ''; return; } ART.get(bookArts(i)); el.innerHTML = pageHtml(i); paintIcons(el); const q = el.firstElementChild, key = i + (bookOne() ? 'p' : 'w') + el.clientHeight; let k = BOOK.fit[key] || 1; const set = () => q.style.setProperty('--k', k.toFixed(2)); set(); while (el.clientHeight > 0 && q.scrollHeight > q.clientHeight + 1 && k > .62) { k -= .02; set(); } BOOK.fit[key] = k;
}
function bookRest() {      // the book lies still: both pages, and which buttons there are
  const one = bookOne(), i = pageAt(); $('bkL').innerHTML = ''; if (one) setPage($('bkR'), i); else { setPage($('bkL'), i); setPage($('bkR'), i + 1); } $('bkLeaves').innerHTML = ''; BOOK.busy = false;
  $('book').querySelectorAll('[data-go]').forEach(b => b.addEventListener('click', () => bookChapter(b.dataset.go))); bookTip(null); $('bkR').querySelectorAll('.bsk').forEach(b => { b.addEventListener('mouseenter', () => bookTip(b)); b.addEventListener('mouseleave', () => bookTip(document.activeElement === b ? b : null)); b.addEventListener('focus', () => bookTip(b)); b.addEventListener('blur', () => bookTip(null)); }); const last = one ? SPREADS() * 2 - 1 : SPREADS() - 1; $('bkPrev').disabled = BOOK.p <= 0; $('bkNext').disabled = BOOK.p >= last; $('bkToc').disabled = one ? BOOK.p < 2 : BOOK.p === 0; bookPaint();
  if (device !== 'touch') { const f = document.activeElement, b = $('bkR').querySelector('[data-go]'); if (b) b.focus({ preventScroll: true }); else if (!f || f === document.body || f.disabled || !f.offsetParent) $('bkNext').disabled ? $('bkPrev').focus() : $('bkNext').focus(); }
  const n = i + (one ? 1 : 2); for (const j of [n, i - 2]) if (j >= 0 && j < SPREADS() * 2) ART.queue(bookArts(j));
}
function openBook() {
  AU.resume(); showScreen('book'); BOOK.p = bookOne() ? 1 : 0; BOOK.busy = true; BOOK.shut = true; BOOK.fit = {}; const b = $('bkBody'); b.className = 'shut opening' + (bookOne() ? ' one' : ''); $('bkL').innerHTML = $('bkLeaves').innerHTML = ''; setPage($('bkR'), 1); leaf(0, [null, bookOne() ? null : 0], 'cover'); bookRun(); setTimeout(() => $('bkBack').focus({ preventScroll: true }), 40);
  leafSide($('bkLeaves').lastChild, 0); BOOK.leaves = [{ el: $('bkLeaves').lastChild, t: -.85, dur: 1.05, from: 0, to: -180, cover: true }]; BOOK.done = () => { BOOK.shut = false; b.className = bookOne() ? 'one' : ''; bookRest(); };
}
function leaf(z, faces, cls) { const el = document.createElement('div'); el.className = 'leaf ' + (cls || ''); el.innerHTML = '<div class="face a"></div><div class="face b"></div>'; $('bkLeaves').appendChild(el); el.style.zIndex = z; faces.forEach((i, k) => { if (i != null) setPage(el.children[k], i); }); return el; }
function bookGo(to) {      // turn to a double page (or a page): one leaf, or a few of them if it is further away
  const one = bookOne(), last = one ? SPREADS() * 2 - 1 : SPREADS() - 1; to = clamp(to, 0, last); if (BOOK.busy || to === BOOK.p) return; bookTip(null); const from = BOOK.p, fw = to > from, n = Math.min(5, Math.max(1, Math.ceil(Math.abs(to - from) / (one ? 2 : 1) / 2.5))), R_ = p => one ? p : p * 2 + 1, L_ = p => one ? null : p * 2; BOOK.busy = true; BOOK.p = to; ART.get(bookArts(one ? to : to * 2)); BOOK.leaves = [];
  if (fw) { setPage($('bkR'), R_(to)); for (let k = 0; k < n; k++) BOOK.leaves.push({ el: leaf(n - k, [k ? null : R_(from), k < n - 1 ? null : L_(to)]), t: -k * .11, dur: .62, from: 0, to: -180, z: [n - k, n + k + 1] }); }
  else { if (!one) setPage($('bkL'), L_(to)); for (let k = 0; k < n; k++) BOOK.leaves.push({ el: leaf(n - k, [k < n - 1 ? null : R_(to), k ? null : L_(from)]), t: -k * .11, dur: .62, from: -180, to: 0, z: [n - k, n + k + 1] }); }
  BOOK.done = bookRest; BOOK.leaves.forEach(q => { q.el.style.transform = `rotateY(${q.from}deg)`; leafSide(q.el, q.from); }); bookPaint();
}
// only the side of a leaf that faces the reader is there at all. (backface-visibility alone is not enough: where the graphics card draws the moving pictures, they shone through the paper)
function leafSide(el, deg) { const back = deg < -90; el.children[0].style.display = back ? 'none' : ''; el.children[1].style.display = back ? '' : 'none'; }
const bookTurn = d => bookGo(BOOK.p + d), bookChapter = c => bookGo(bookOne() ? FROM[c] * 2 : FROM[c]);
function bookNav(dx, dy) {      // arrow keys and controllers: left and right turn the pages, down goes to the buttons under the book
  const f = document.activeElement, low = [...$('bkBtns').children].filter(b => !b.disabled), toc = [...$('bkR').querySelectorAll('[data-go]')], i = low.indexOf(f), j = toc.indexOf(f), turn = f === $('bkNext') || f === $('bkPrev'); if (BOOK.shut) return;
  const sk_ = [...$('bkR').querySelectorAll('.bsk')], me_ = sk_.indexOf(f); if (me_ >= 0) {      // in the skill tree: from icon to icon, and out of it at the bottom
    const at = f.dataset.at, y = +at[0], row = n => sk_.filter(b => +b.dataset.at[0] === n), c = b => { const r = b.getBoundingClientRect(); return r.left + r.width / 2; }; if (dx) { const q = row(y)[row(y).indexOf(f) + dx]; if (q) q.focus(); return; } const R_ = row(y + dy); if (R_.length) R_.sort((a, b) => Math.abs(c(a) - c(f)) - Math.abs(c(b) - c(f)))[0].focus(); else if (dy > 0) $('bkNext').focus(); return;
  }
  if (dy < 0 && sk_.length && !BOOK.busy) { sk_[sk_.length - 2].focus(); return; }
  if (dy > 0) { if (j >= 0 && j < toc.length - 1) toc[j + 1].focus(); else if (i < 0 || turn) ($('bkToc').disabled ? $('bkBack') : $('bkToc')).focus(); return; } if (dy < 0) { if (i >= 0) { if (toc.length) toc[toc.length - 1].focus(); else f.blur(); } else if (j > 0) toc[j - 1].focus(); return; }
  if (i >= 0 && !turn) { const q = low[i + dx]; if (q) q.focus(); return; } bookTurn(dx);
}
function bookKeyBack() { if (BOOK.busy) return; if (BOOK.p > 1 || !bookOne() && BOOK.p) bookGo(bookOne() ? 1 : 0); else showScreen('title'); }
function bookRun() {
  if (BOOK.run) return; BOOK.run = 1; let last = performance.now(); const go = now => { if (G.screen !== 'book') { BOOK.run = 0; BOOK.busy = false; $('bkLeaves').innerHTML = ''; return; } const dt = Math.min(.05, (now - last) / 1000); last = now; bookStep(dt); requestAnimationFrame(go); }; requestAnimationFrame(go);
}
function bookStep(dt) {
  if (BOOK.leaves.length) { let run = false; for (const q of BOOK.leaves) { const a = q.t; q.t += dt; if (a <= 0 && q.t > 0) { AU.sfx(q.cover ? 'bookBig' : 'book', q.cover ? .8 : rnd(.95, 1.15), .8); if (q.cover) $('bkBody').classList.remove('shut'); } const u = clamp(q.t / q.dur, 0, 1), e = u < .5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2, r = q.from + (q.to - q.from) * e, up = Math.sin(-r * Math.PI / 180); if (u < 1) run = true; q.el.style.transform = `rotateY(${r.toFixed(2)}deg)`; leafSide(q.el, r); q.el.style.setProperty('--sh', (up * .5).toFixed(3)); if (q.z) q.el.style.zIndex = u > .5 ? q.z[1] : q.z[0]; }
    if (!run) { BOOK.leaves = []; const f = BOOK.done; BOOK.done = null; if (f) f(); } }
  bookPaint();
}
function bookPaint() {      // everybody at the size he has in the game, but never larger than his frame
  $('bkBody').querySelectorAll('canvas[data-k]').forEach(c => { const k = c.dataset.k, hero = k[0] === '@', s = hero ? SP[k.slice(1)] : SP[B.enemies[k].sprite], an = s.anims.stand ? 'stand' : 'fly', A = s.anims[an]; if (!ART.ready([s.a])) return; const on = !c.dataset.dark, f = on ? Math.floor(performance.now() / 1000 * A.fps) % A.frames : 0; if (c.dataset.f === String(f)) return; c.dataset.f = f;
    let x0 = 1e9, y0 = 1e9, x1 = 0, y1 = 0; for (let i = 0; i < A.frames; i++) { const F = A.f, q = i * 6; x0 = Math.min(x0, F[q + 4]); y0 = Math.min(y0, F[q + 5]); x1 = Math.max(x1, F[q + 4] + F[q + 2]); y1 = Math.max(y1, F[q + 5] + F[q + 3]); } const w = x1 - x0, h = y1 - y0; if (c.width !== w || c.height !== h || !c.style.getPropertyValue('--w')) { c.width = w; c.height = h; const big = c.closest('.big'), toc = c.closest('.ch'), z = c.closest('.four') ? Math.min(1, 108 / w, 78 / h) : c.closest('.one') ? Math.min(1.6, 300 / w, 190 / h) : big ? Math.min(2, 300 / w, 196 / h) : toc ? Math.min(1, 120 / w, 100 / h) : Math.min(1, 150 / w, 178 / h); c.style.setProperty('--w', (w * z).toFixed(1)); c.style.setProperty('--h', (h * z).toFixed(1)); }
    const x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingEnabled = false; x.clearRect(0, 0, w, h); ART.blit(x, s.a, A.f, f, -x0, -y0, 1, 1); if (!on) { x.globalCompositeOperation = 'source-in'; x.fillStyle = '#1a0f0c'; x.fillRect(0, 0, w, h); x.globalCompositeOperation = 'source-over'; } });
}

// ---- A MONSTER APPROACHES: which one it is was settled when the last boss fell (G.route.mon), so that its pictures can be loaded on the way
const MONSTERS = () => MT.monster.who, pickMonster = () => { const L = Object.keys(MONSTERS()).filter(k => !players.every(q => q.perks.has(MONSTERS()[k]))); return L.length ? pick(L) : null; };
const meetArt = () => stageArt(ROAD).concat('road', G.route && G.route.mon && G.meet && G.meet.kind === 'monster' ? [SP[B.enemies[G.route.mon].sprite].a] : []);
function startMonster() { const t = G.route.mon; $('meet').classList.add('hidden'); G.meet.fight = true; G.meet.prize = MONSTERS()[t]; resetStage(); each(() => { P.x = cam.x + 120 - 44 * P.i; P.z = laneOf(P); }); G.fadeA = 1; round = 2; R = { quota: 0, spawned: 0, spawnT: 1e9, boss: true, bossSpawned: false, clearT: 0 }; beginEntrance(); }
const bossKind = () => G.meet && G.meet.prize && G.route.mon || S().boss;
// ---- the three perks
const minionsHere = () => enemies.reduce((n, e) => n + (!e.dead && !e.boss && !e.rival && !(e.spawnT > 0) && !e.cut ? 1 : 0), 0), frenzyK = () => hasPerk('frenzy') ? 1 + PN().frenzy.each * minionsHere() : 1;      // BLOOD FRENZY: faster for every minion there is
function stoneForm() {      // STONE FORM: Block tapped twice
  const N = PN().stoneform; P.stoneT = N.time; P.stoneCd = N.cooldown; P.act = { type: 'block', t: 0, dur: 1e9, at: 2, fired: true, hitT: 0, lock: N.time, stone: true }; P.mBuf = P.sBuf = P.rBuf = 0; P.kx = 0; P.dashT = 0; AU.sfx('quake', 1.5, .7); AU.sfx('stoneHum', .9); addFx('ring', P.x, P.z, 40, { dur: .4, col: '214,216,212', r: 96 }); for (const d of [-1, 1]) addFx('dust', P.x + d * 14, P.z + 2, 0, { dur: .4, scale: .6, face: d });
}
function updStone(dt, tapB, canAct) {
  if (P.stoneCd > 0) P.stoneCd -= dt; if (P.stoneT > 0) { const N = PN().stoneform; P.stoneT -= dt; P.inv = Math.max(P.inv, .05); P.hp = Math.min(P.maxHp, P.hp + P.maxHp * N.heal / N.time * healK() * dt); P.sBuf = P.mBuf = 0; if (P.stoneT <= 0 || !P.act || !P.act.stone) { P.stoneT = 0; AU.sfx('shatter', 1, .7); stoneBits(P.x, P.z, 44, 14); if (P.act && P.act.stone) P.act = null; P.inv = Math.max(P.inv, .25); } return; }
  if (!tapB || !hasPerk('stoneform')) return; const quick = G.clock - (P.blkT == null ? -9 : P.blkT) < .32; P.blkT = G.clock; if (quick && canAct && P.y === 0 && !(P.stoneCd > 0) && (!P.act || P.act.type === 'block')) { P.blkT = -9; stoneForm(); }
}
function deathTouch(e, dmg, o) {      // DEATH'S TOUCH: every tenth blow that lands on a minion is its last
  if (o.quiet || e.boss || e.isBat || e.rival) return dmg; P.dtN = (P.dtN || 0) + 1; if (P.dtN < PN().deathtouch.every) return dmg; P.dtN = 0; const y = e.y + e.h * .55; o.col = '#ff4a58'; AU.sfx('soulcall', .7); AU.sfx('impale', .9, .7); addFx('ring', e.x, e.z + 1, y, { dur: .4, col: '255,30,46', r: 96 }); for (let k = 0; k < 12; k++) addFx('smokebit', e.x + rnd(-14, 14), e.z + 2, y + rnd(-24, 24), { dur: rnd(.4, .9), vx: rnd(-50, 50), vy: rnd(30, 120), s: rnd(5, 11) }); for (let k = 0; k < 10; k++) addFx('cinder', e.x + rnd(-12, 12), e.z + 2, y, { dur: rnd(.3, .7), vx: rnd(-150, 150), vy: rnd(20, 200) }); return Math.max(dmg, e.hp + 1);
}
function headSmoke(col, k, n) {      // smoke all round the head, behind him so that it never hides the face. k = how thick
  const t = G.clock, x = P.x - cam.x, y = P.z - P.y - (P.state === 'down' ? 20 : P.h - 12); glow(x, y, 40 + 10 * k, col, .22 * k); n += 5; for (let i = 0; i < n; i++) { const u = (t * (.30 + i % 4 * .05) + i * .377) % 1, sd = i % 2 ? 1 : -1, X = x + sd * (21 + i % 3 * 5 - 13 * u * u) + 4 * Math.sin(t * 2 + i), Y = y + 18 - u * 52, w = 5 + 7 * Math.sin(u * Math.PI), al = (.12 + .26 * k) * Math.sin(u * Math.PI); for (const [q, m] of [[1, 1], [.6, .8]]) { ctx.fillStyle = `rgba(${col},${al * m})`; ctx.beginPath(); ctx.arc(Math.round(X), Math.round(Y), w * q, 0, 7); ctx.fill(); } }
}
function deathHand(q, k) { const [x, y] = q, t = G.clock, b = .5 + .5 * Math.sin(t * 6 + k * 2), hot = P.dtN >= PN().deathtouch.every - 1; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, y, 19 + 5 * b + (hot ? 9 : 0), 18 + 5 * b + (hot ? 9 : 0), '255,24,40', .75); ctx.restore(); for (let i = 0; i < 5; i++) { const u = (t * .9 + i * .23 + k * .4) % 1; ctx.fillStyle = `rgba(${i % 2 ? '255,60,70' : '150,8,24'},${.8 * (1 - u)})`; ctx.fillRect(Math.round(x + Math.sin(i * 2.7 + t * 3) * 8) - 1, Math.round(y + 5 - u * 24) - 1, 3, 3); } }

// ------------------------------------------------------------ v71: what can happen to a fighter besides being hit: paralysed (moth dust, the witch's shock), turned into a frog, slowed (ink, cold), and damage every second (fire, poison, acid)
const helpless = () => P.numbT > 0 || P.frogT > 0;
function afflict(o) {      // o: numb (s), slow (x his speed), slowT (s), dot (damage a second), dotT (s), col
  if (P.stoneT > 0 || P.hp <= 0 || P.state === 'down') return; if (o.numb && !(P.numbG > G.clock)) { P.numbG = G.clock + o.numb + 1.5; P.numbT = Math.max(P.numbT || 0, o.numb); AU.sfx('voltHit', .8, .7); } if (o.slow) { P.slK = P.slT > 0 ? Math.min(P.slK, o.slow) : o.slow; P.slT = Math.max(P.slT || 0, o.slowT); P.slC = o.col; } if (o.dot) (P.dots = P.dots || []).push({ d: o.dot * S().dmgMult, t: o.dotT, tk: 0, col: o.col });
}
function sap(d, col) {      // damage that is no blow: it pushes nobody, floors nobody, and no guard stops it
  if (P.stoneT > 0 || P.hp <= 0 || P.out) return; d *= P.up.taken * takenK(); if (!G.dev) P.hp -= d; if (G.test && G.test.hp) P.hp = P.maxHp; addText(P.x, P.z, 78, Math.max(1, Math.round(d)), col); P.flash = .06; P.ouch = OUCH; if (P.hp <= 0) { P.hp = 0; die(); }
}
function updAfflicted(dt) {      // true = he can do nothing
  if (P.slT > 0) P.slT -= dt; if (P.dots && P.dots.length) { for (const q of P.dots) { q.t -= dt; q.tk += dt; if (q.tk >= .5) { q.tk -= .5; sap(q.d * .5, q.col); if (Math.random() < .8) addFx(q.col === '#ff9a3a' ? 'cinder' : 'toxin', P.x + rnd(-12, 12), P.z + 1, rnd(10, 70), { dur: rnd(.4, .7), vx: rnd(-20, 20), vy: rnd(20, 90) }); } } P.dots = P.dots.filter(q => q.t > 0); }
  if (!helpless()) return false; const was = P.frogT > 0; if (P.numbT > 0) P.numbT -= dt; if (P.frogT > 0) P.frogT -= dt; if (was && !(P.frogT > 0)) { AU.sfx('hexed', 1.4, .7); addFx('poof', P.x, P.z, 0, { dur: .5 }); }
  const I = readInput(); P.mPrev = I.melee; P.rPrev = I.range; P.bRaw = I.block; jumpQ = specQ = false; if (P.act && P.act.prey) letGo(P.act.prey); if (P.act && P.act.preys) P.act.preys.forEach(letGo); P.act = null; P.moving = false; P.dashQ = 0; P.mBuf = P.rBuf = P.sBuf = 0; P.drink = 0; if (P.kx) { P.x = clamp(P.x + P.kx * dt, cam.x + 26, cam.x + W - 26); P.kx *= Math.pow(.0008, dt); if (Math.abs(P.kx) < 10) P.kx = 0; } return true;
}
function toFrog(t) { if (P.stoneT > 0 || P.out || P.hp <= 0) return; if (P.latch) detach(P.latch); P.pull = null; P.frogT = t; P.state = 'idle'; P.log = []; AU.sfx('ribbit', 1.1); addFx('poof', P.x, P.z, 0, { dur: .5 }); addFx('ring', P.x, P.z, 20, { dur: .5, col: '190,90,255', r: 110 }); }
function frogDraw(x, z, y, face, t, big) { shadow(x, z, 13); const hop = y > 2 ? 'hop' : 'stand', X = x - cam.x; glow(X, z - y - 10, 24, '150,70,230', .12); drawSpr('frog', hop, hop === 'hop' ? y > 14 ? 1 : 2 : frameAt('frog', 'stand', t), X, z - y, face < 0, { scale: PX * (big || 1.15) }); }
function numbDraw() { const x = P.x - cam.x, y = P.z - P.y; for (let k = 0; k < 9; k++) { const u = (G.clock * 1.1 + k / 9) % 1, a = k * 2.4 + G.clock; ctx.fillStyle = `rgba(${k % 2 ? '232,206,150' : '255,240,190'},${.85 * (1 - u)})`; ctx.fillRect(Math.round(x + Math.cos(a) * 24) - 1, Math.round(y - 12 - u * P.h) - 1, 3, 3); } dazeDraw(x, y - P.h - 8); }

// ------------------------------------------------------------ v71: THE NEW PERKS
const cureK = () => P.calmT >= PN().heal.calm ? PN().heal.mult : 1;      // COAT OF CURE: twice as much once nobody has hit him for a while
const rageK = () => PN().berserk.dmg * clamp((1 - P.hp / P.maxHp) / .99, 0, 1);      // BERSERKER'S BLINDNESS: nothing at full health, everything at 1%
const takenK = () => (hasPerk('angel') ? 1 - PN().angel.reduce : 1) * (1 - skN('scales', 'reduce')) * (P.id === 'jracula' && lowLife() ? 1 - skN('nothinglose', 'reduce') : 1) * (P.gogT > 0 ? 1 - skN('goggles', 'reduce') : 1), dealtK = () => (hasPerk('demon') ? 1 + PN().demon.dmg : 1) * (hasPerk('berserk') ? 1 + rageK() : 1);
let ZON = null, FLY = null;      // the shot that is being moved at this moment: the Mechanical Eye wants to know how far it has come
const farK = e => FLY && FLY.type !== 'drakefire' && hasPerk('mecheye') ? 1 + PN().mecheye.max * clamp((Math.abs(e.x - FLY.ox) - 40) / PN().mecheye.at, 0, 1) : 1;
function evades() {      // NINJA TACTICS: the blow goes past him, into one of his shadows
  if (!hasPerk('evade') || Math.random() >= PN().evade.chance) return false; P.evT = G.clock; P.inv = Math.max(P.inv, G0.hurtIframes); AU.sfx('dodge'); addText(P.x, P.z, 90, 'Evaded', '#c4c4d2'); if (P.shown) for (const v of [-1, 1]) (P.shades || (P.shades = [])).push(shadeOf(v * 150, .45)); for (let k = 0; k < 14; k++) addFx('rind', P.x + rnd(-16, 16), P.z + 2, rnd(10, P.h), { dur: rnd(.3, .6), vx: rnd(-140, 140), vy: rnd(-20, 130), s: rnd(2, 5), col: k % 3 ? '#26262e' : '#4a4a56' }); return true;
}
function flinch(e) {      // an ordinary enemy that is struck loses whatever it was about to do
  if (e.boss || e.rival || e.isBat || e.dead) return; if (e.bx && e.bx.st === 'bite' && e.bx.t < e.d.box.windup) { e.bx.st = 'out'; e.bx.t = 0; e.bx.rest = .3; } if (e.flyer) { if (e.fs !== 'hover') { e.fs = 'hover'; e.ft = 0; e.nextDive = rr(e.d.arrow ? e.d.arrow.every : G0.flyers.nextDive); } e.stun = Math.max(e.stun, .16); return; }
  if (e.state === 'leap') { e.leapHit = true; return; } if (e.state === 'latch') return; if (e.state === 'swing' || e.state === 'wind' || e.state === 'dash') { e.state = 'move'; e.cur = null; e.aim = null; e.ds = null; } e.swCd = Math.max(e.swCd || 0, .45); e.stun = Math.max(e.stun || 0, .34);
}
function touch(e) {      // POISON TOUCH: every hit is one more dose, all of them start their time anew
  const N = PN().poison, t = e.tox || (e.tox = { n: 0, t: 0, tk: 0 }); if (t.n < N.max) { t.n++; if (t.n === N.max) { AU.sfx('gas', 1.2, .6); addFx('ring', e.x, e.z, e.h * .5, { dur: .4, col: '120,230,60', r: 70 }); } } t.t = N.time; t.by = me; t.d = N.dps * might(); for (let k = 0; k < 3; k++) addFx('toxin', e.x + rnd(-10, 10), e.z + 1, e.y + e.h * rnd(.3, .8), { dur: rnd(.4, .7), vx: rnd(-30, 30), vy: rnd(20, 70) });
}
const toxK = e => { if (!e || !e.tox) return 1; const k = 1 - PN().poison.slow * e.tox.n; return e.boss ? Math.max(1 - PN().poison.boss, k) : Math.max(0, k); };
function updTox(e, dt) { const p = e.tox; if (e.dead) { e.tox = null; return; } p.t -= dt; p.tk += dt; if (p.n >= PN().poison.max && !e.boss) { e.stun = Math.max(e.stun || 0, .1); if (e.flyer) { e.fs = 'hover'; e.ft = 0; } else if (e.state === 'swing' || e.state === 'wind') { e.state = 'move'; e.cur = null; } } if (p.tk >= 1) { p.tk -= 1; const fl = e.flash; as(p.by || me, () => hurtEnemy(e, p.d * p.n, { quiet: true, noKb: true, col: '#7be04a' })); e.flash = fl; } if (p.t <= 0) e.tox = null; }
const huntable = e => !e.dead && !e.boss && !e.rival && !e.isBat && !(e.spawnT > 0) && !e.air && !e.cut && !e.held && e.inView && e.x > cam.x + 10 && e.x < cam.x + W - 10;
function updBell(dt) {      // GRAVE BELL
  P.bellT = (P.bellT == null ? PN().gravebell.every : P.bellT) - dt; if (P.bellT > 0 || !enemies.some(huntable)) return; P.bellT = PN().gravebell.every; P.bellR = G.clock; AU.sfx('bellToll'); cam.shake = Math.max(cam.shake, 5); for (let k = 0; k < 3; k++) addFx('ring', P.x - P.face * 40, P.z, P.h + 30, { dur: .8, col: '214,190,120', r: 220 + k * 190, delay: k * .14 }); for (const e of enemies) if (huntable(e)) { daze(e, PN().gravebell.stun); if (e.flyer) e.stun = Math.max(e.stun, PN().gravebell.stun); }
}
function updHex(dt) {      // WITCH'S HEX
  const N = PN().hex; P.hexT = (P.hexT == null ? N.every : P.hexT) - dt; if (P.hexT > 0) return; const L = enemies.filter(e => huntable(e) && !(e.frogT > 0) && !e.hh); if (!L.length) return; P.hexT = N.every; P.hexG = G.clock; const e = pick(L); AU.sfx('hexed'); AU.sfx('ribbit', 1.2, .6); enemyFrog(e, N.time); for (let k = 0; k < 12; k++) { const u = k / 12; addFx('boonmote', P.x + (e.x - P.x) * u, P.z + (e.z - P.z) * u, P.h * .8 * (1 - u) + 30 * u, { dur: .3 + .3 * u, vx: rnd(-20, 20), vy: rnd(-10, 30), col: '190,100,255' }); }
}
function enemyFrog(e, t) { if (e.state === 'latch') for (const q of players) if (q.latch === e) as(q, () => detach(e)); if (players.some(q => q.pull && q.pull.e === e)) players.forEach(q => { if (q.pull && q.pull.e === e) q.pull = null; }); e.frogT = t; e.state = 'move'; e.cur = null; e.aim = null; e.ds = null; e.vy = 0; e.hopQ = .3; e.lau = false; e.fell = 0; addFx('poof', e.x, e.z, 4, { dur: .5 }); addFx('ring', e.x, e.z, 12, { dur: .45, col: '190,90,255', r: 80 }); }
function updFrogE(e, dt) {      // it hops about and does no harm to anybody
  e.frogT -= dt; if (e.kx) { e.x += e.kx * dt; e.kx *= Math.pow(.002, dt); if (Math.abs(e.kx) < 8) e.kx = 0; } e.vy = (e.vy || 0) - 900 * dt; e.y = Math.max(0, e.y + e.vy * dt); if (e.y === 0) { e.vy = 0; if ((e.hopQ -= dt) <= 0 && e.frogT > .4 && !(e.stun > 0)) { e.hopQ = rnd(.5, 1.1); const a = rnd(0, 6.28); e.fx = Math.cos(a) * 90; e.fz = Math.sin(a) * 50; e.vy = 230; e.face = sgn(e.fx) || 1; if (Math.random() < .4) AU.sfx('ribbit', rnd(1, 1.3), .4); } } else { e.x = clamp(e.x + (e.fx || 0) * dt, cam.x + 24, cam.x + W - 24); e.z = clamp(e.z + (e.fz || 0) * dt, ZMIN, ZMAX); }
  if (e.stun > 0) e.stun -= dt; if (e.frogT <= 0) { e.state = 'move'; e.y = 0; e.vy = 0; e.swCd = .6; e.stun = .3; if (e.flyer) { e.fs = 'hover'; e.ft = 0; } addFx('poof', e.x, e.z, 4, { dur: .5 }); AU.sfx('hexed', 1.5, .4); }
}
// THE MONSTER'S HAND: it crawls about near him, runs at the first minion it sees, takes it by the collar and drags it back
function updFriendHand(dt) {
  const N = PN().monhand, h = P.fh || (P.fh = { x: P.x - P.face * 60, z: clamp(P.z + 12, ZMIN, ZMAX), y: 0, vy: 0, face: P.face, st: 'idle', t: 0, at: 0, cd: 1, wx: 0, wz: 0, wt: 0 }), go = s => { h.st = s; h.t = 0; }, to = (x, z, v) => { const dx = x - h.x, dz = z - h.z, l = Math.hypot(dx, dz), s = Math.min(l, v * dt); h.v = l > 5; if (l > 5) { h.x += dx / l * s; h.z = clamp(h.z + dz / l * s, ZMIN, ZMAX); if (Math.abs(dx) > 3) h.face = sgn(dx); } return l; }, e = h.e, off = () => { if (h.e) h.e.hh = null; h.e = null; h.cd = N.rest; go('idle'); };
  h.t += dt; h.at += dt; h.cd -= dt; if (h.y > 0 || h.vy) { h.vy -= 900 * dt; h.y = Math.max(0, h.y + h.vy * dt); if (!h.y) h.vy = 0; } if (Math.abs(h.x - P.x) > 1100) { h.x = P.x - P.face * 60; h.z = P.z; off(); } if (h.st !== 'idle' && (!e || e.dead || e.held || e.air || e.frogT > 0)) { off(); return; }
  if (h.st === 'idle') { if ((h.wt -= dt) <= 0) { h.wt = rnd(.8, 2); h.wx = Math.random() < .7 ? rnd(-100, -48) : rnd(44, 80); h.wz = rnd(-26, 30); } to(P.x + h.wx * P.face, P.z + h.wz, Math.abs(P.x - h.x) > 170 ? N.speed : 130); if (h.cd > 0 || P.state === 'down') return; let b = null, bd = 1e9; for (const m of enemies) if (huntable(m) && !m.flyer && !m.hh && m.y < 14 && !(m.frogT > 0)) { const d = Math.abs(m.x - h.x) + Math.abs(m.z - h.z); if (d < bd) { bd = d; b = m; } } if (b) { h.e = b; go('run'); AU.sfx('snatch', 1.3, .6); } return; }
  if (h.st === 'run') { if (to(e.x, e.z, N.speed) < 26) { h.vy = 210; e.hh = P; flinch(e); if (e.state === 'latch') for (const q of players) if (q.latch === e) as(q, () => detach(e)); e.state = 'move'; e.cur = null; e.y = 0; e.vy = 0; h.sd = sgn(e.x - P.x) || P.face; go('pull'); AU.sfx('grab'); } else if (h.t > 3) off(); return; }
  e.stun = Math.max(e.stun || 0, .16); e.kx = 0; if (e.state !== 'move') { e.state = 'move'; e.cur = null; }
  if (h.st === 'pull') { const tx = clamp(P.x + h.sd * N.gap, cam.x + 30, cam.x + W - 30), dx = tx - e.x, dz = P.z - e.z, l = Math.hypot(dx, dz), s = Math.min(l, N.pull * dt); if (l > 4) { e.x += dx / l * s; e.z = clamp(e.z + dz / l * s, ZMIN, ZMAX); } if (Math.random() < dt * 14) addFx('puff', e.x, e.z + 2, 0, { dur: .3 }); if (l < 8 || h.t > 4) go('hold'); } else { if ((h.sq = (h.sq || 0) + dt) >= .5) { h.sq -= .5; hurtEnemy(e, N.squeeze * .5 * might(), { quiet: true, noKb: true, col: '#b9d48a' }); if (e.dead) { off(); return; } } if (h.t > N.hold) { off(); return; } } h.x = e.x + h.sd * 12; h.z = clamp(e.z - 2, ZMIN, ZMAX); h.y = 0; h.face = -h.sd; h.v = h.st === 'pull';
}
function friendHandItems(push) { const h = P.fh; if (!h || P.out) return; push(h.z + (h.st === 'hold' || h.st === 'pull' ? 1.5 : 0), () => { shadow(h.x, h.z, 15); const an = h.st === 'hold' || h.st === 'pull' ? 'hold' : h.y > 4 ? 'jump' : h.v ? 'walk' : 'stand'; drawSpr('frankhand', an, an === 'jump' ? 3 : frameAt('frankhand', an, h.at), h.x - cam.x, h.z - h.y, h.face < 0); }); }
function eyesOf(me_, an, fi, rot) { const H = SP[me_].eyes, L = H && H[an]; fi = Math.floor(fi); if (!L || L.length < fi * 4 + 4) return []; const c = Math.cos(rot || 0), s = Math.sin(rot || 0); return [0, 2].filter(k => L[fi * 4 + k] < 900).map(k => { const x = L[fi * 4 + k] * P.face, y = 3 - L[fi * 4 + k + 1]; return [P.x - cam.x + x * c - y * s, P.z - P.y + x * s + y * c]; }); }
function eyeLight(q, r, cols, a) { const [x, y] = q; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, y, r * 1.9, r * 1.6, cols[0], a * .8); ctx.restore(); for (const [k, c] of [[1, cols[1]], [.55, cols[2]]]) { const s = Math.max(2, Math.round(r * k)); ctx.fillStyle = c; ctx.fillRect(Math.round(x - s / 2), Math.round(y - s / 2), s, s); } }
function perkEyes(me_, an, fi, rot) {
  if (P.out || P.state === 'down' || gone(P)) return; const E = eyesOf(me_, an, fi, rot); if (!E.length) return; const b = .5 + .5 * Math.sin(G.clock * 7);
  if (hasPerk('berserk')) { for (const q of E) { eyeLight(q, 5, ['255,20,20', '#ff2020', '#ffd0b0'], .8); for (let k = 0; k < 3; k++) { const u = (G.clock * 1.6 + k / 3) % 1; ctx.fillStyle = `rgba(255,40,30,${.7 * (1 - u)})`; ctx.fillRect(Math.round(q[0] - P.face * (3 + 16 * u)), Math.round(q[1] - 1 - 5 * u), Math.round(5 * (1 - u)) + 1, 2); } } }
  if (hasPerk('mecheye')) { const q = E[0]; eyeLight(q, 6, ['40,130,255', '#2a86ff', '#eafcff'], .9 + .1 * b); ctx.fillStyle = 'rgba(150,215,255,.9)'; ctx.fillRect(Math.round(q[0]) - 7, Math.round(q[1]), 14, 1); ctx.fillRect(Math.round(q[0]), Math.round(q[1]) - 5, 1, 10); }
}
function greenHand(q, k, front) { const [x, y] = q, t = G.clock + k * 1.3, b = .5 + .5 * Math.sin(t * 5); ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, y, front ? 13 + 2 * b : 23 + 3 * b, front ? 13 + 2 * b : 23 + 3 * b, '90,220,40', front ? .4 : .6); ctx.restore(); for (let i = front ? 0 : 4; i < (front ? 4 : 8); i++) { const u = (t * .8 + i * .27) % 1, s = i % 2 ? 3 : 4; ctx.fillStyle = `rgba(${i % 2 ? '190,255,90' : '80,190,40'},${.9 * (1 - u)})`; ctx.fillRect(Math.round(x + Math.sin(i * 2.6 + t * 2) * 8) - 1, Math.round(y + 4 - (i % 3 ? u * 24 : -u * 20)), s, s); } }
function bellDraw(x, fy) { const u = G.clock - (P.bellR == null ? -99 : P.bellR), on = u < .95, X = x - P.face * 44, Y = (P.state === 'down' ? P.z - 60 : fy - P.h) - 26 + 3 * Math.sin(G.clock * 2.1); if (on) glow(X, Y + 20, 44 * (1 - u * .6), '230,200,110', .5 * (1 - u)); drawSpr('gravebell', on ? 'ring' : 'idle', on ? Math.min(9, Math.floor(u * 11)) : 0, X, Y, P.face < 0); }
const fy_ = () => P.z - P.y - P.h * .5;
function hexDraw(x, fy) { const u = G.clock - (P.hexG == null ? -99 : P.hexG), on = clamp(1 - u / 1, 0, 1), y = (P.state === 'down' ? P.z - 40 : fy - P.h * .84) + 2 * Math.sin(G.clock * 1.8); glow(x, y, 52 + 46 * on, '150,60,240', .16 + .55 * on); drawSpr('hexring', 'fx', Math.floor(G.clock * (7 + 20 * on)) % 10, x, y, false, { alpha: .66 + .34 * on, tint: on > .05 ? `rgba(236,200,255,${.75 * on})` : undefined }); if (on) pxRing(x, y, 56 + 70 * (1 - on), 56 + 70 * (1 - on), 4, '190,100,255', on); }

// ------------------------------------------------------------ v71: SPOOKY SWAMP and CURSED CASTLE
const WITCHY = 96, POUR = { x: 23, y: 64, fall: .3, lag: 12 };      // POUR: the lip of her cauldron in the picture (ahead of her, up), how long the acid takes to the ground, how far the stream trails behind her down there
function witchMove(e, dt) {      // she circles out of reach of everything that is not in the air
  const dx = P.x - e.x, sd = sgn(dx) || 1, v = e.d.speed * slowF(e); e.hov = true; if (Math.abs(dx) > 6) e.face = sd; const tx = clamp(P.x - sd * (160 + 60 * Math.sin(e.at * .7)), cam.x + 80, cam.x + W - 80), tz = clamp(P.z + 30 * Math.sin(e.at * .9), ZMIN, ZMAX), mx = tx - e.x, mz = tz - e.z; e.x += clamp(mx, -v * dt, v * dt); e.z = clamp(e.z + clamp(mz, -v * .6 * dt, v * .6 * dt), ZMIN, ZMAX); e.y += (WITCHY + 7 * Math.sin(e.at * 2.4) - e.y) * Math.min(1, 3.2 * dt); e.moving = Math.abs(mx) > 26; if (Math.floor(e.at / 5.5) !== Math.floor((e.at - dt) / 5.5) && Math.random() < .5) AU.sfx('witchlaugh', rnd(.95, 1.1), .5);
}
const hover = (e, dt, y, k) => { e.y += (y - e.y) * Math.min(1, (k || 4) * dt); };
Object.assign(MONS, {
  potion: { start(e, m, a) { AU.sfx('witchlaugh', 1.05, .9); m.kind = pick(Object.keys(a.flasks)); }, upd(e, m, a, dt) {
    hover(e, dt, WITCHY); if (m.t < m.w) { e.face = P.x > e.x ? 1 : -1; return; } if (!m.on) { m.on = true; AU.sfx('lob', 1.1); const x = e.x + e.face * 52, y = e.y + 78, T = clamp(Math.abs(P.x - x) / 520, .55, .95), g = 900; eshots.push({ kind: 'wpot', fl: m.kind, x, z: e.z, y, tx: P.x, tz: P.z, vx: (P.x - x) / T, vz: (P.z - e.z) / T, vy: (.5 * g * T * T - y) / T, g, T, a, owner: e, life: T + .4, t: 0 }); } if (m.t > m.w + .5) endMon(e, .1);
  } },
  broom: { start() { AU.sfx('witchlaugh', 1.15); }, upd(e, m, a, dt) {      // down to the ground, along the lane, out of the picture, and in again high up on the other side
    const L = .5 * WF(); if (m.t < m.w) { if (m.t < L) { hover(e, dt, WITCHY); lineUp(e, dt, 240); } else { hover(e, dt, 6, 7); e.x -= e.face * 50 * dt; } return; }
    if (!m.on) { m.on = true; m.go = 0; AU.sfx('swoop', .7); AU.sfx('dive', .8); e.inView = false; } if (m.go === 0) { const x0 = e.x, f = e.face; e.y = 6; e.x += f * a.speed * dt; if (Math.random() < dt * 40) addFx('dust', e.x - f * 40, e.z + rnd(-6, 8), 0, { dur: .5, scale: .5, face: -f }); const lo = Math.min(x0, e.x) - 62, hi = Math.max(x0, e.x) + 62; eachUp(() => { if (m.hits.has(P) || !hitsPlayer(lo, hi, 0, 90, e.z, a.depth)) return; m.hits.set(P, 1); AU.sfx('thump', .8); monHurt(e, a, e.x - f * 30); }); if (e.x < cam.x - 130 || e.x > cam.x + W + 130) { m.go = 1; m.g0 = m.t; } e.inView = false; return; }
    const u = m.t - m.g0 - a.away; e.inView = false; if (u < 0) return; if (m.go === 1) { m.go = 2; m.x0 = e.face > 0 ? cam.x - 120 : cam.x + W + 120; m.x1 = m.x0 + e.face * 290; AU.sfx('cloak', .7); } const k = ease(u / .9); e.x = m.x0 + (m.x1 - m.x0) * k; e.y = WITCHY + 50 * (1 - k); if (u >= .9) { e.inView = true; endMon(e, .35); }
  } },
  cauldron: { start(e, m) { AU.sfx('witchlaugh', .95, 1.1); m.ph = 'go'; m.p0 = 0; }, upd(e, m, a, dt) {      // over to the right, out with the cauldron, and along the whole street with it
    const u = m.t - m.p0, next = p => { m.ph = p; m.p0 = m.t; }; hover(e, dt, WITCHY - 2, 6);
    if (m.ph === 'go') { const X = cam.x + W - 74, d = X - e.x, v = 620 * dt; e.face = Math.abs(d) > 20 ? sgn(d) || 1 : -1; e.x += clamp(d, -v, v); e.z = clamp(e.z + clamp(P.z - e.z, -190 * dt, 190 * dt), ZMIN + a.depth * .6, ZMAX - a.depth * .5); if (Math.abs(d) < 4 && u > .7) { e.face = -1; next('out'); AU.sfx('clank', .6); m.z = e.z; } return; }
    e.face = -1; e.z = m.z; if (m.ph === 'out') { if (u >= a.windup * WF()) { next('pour'); AU.sfx('acid', .8); m.h = { kind: 'acid', t: 0, warn: 0, dur: a.last, z: m.z, d: a.depth, x1: 0, x0: 0, dmg: a.dmg * S().dmgMult, e, s: rnd(0, 9) }; m.h.x1 = m.h.x0 = e.x - POUR.x + 14; m.h.wet = false; } return; }
    if (m.t - m.p0 < POUR.fall) return; if (!m.h.wet) { m.h.wet = true; hazards.push(m.h); AU.sfx('squelch', .7); for (let k = 0; k < 14; k++) addFx('rind', e.x - POUR.x + rnd(-8, 8), m.z + rnd(-4, 6), 3, { dur: rnd(.3, .6), vx: rnd(-120, 120), vy: rnd(60, 210), s: rnd(2, 4), col: '#9cf04a' }); }      // (it has to fall first)
    e.x -= a.speed * dt; m.h.x0 = Math.min(m.h.x0, e.x - POUR.x - 8); m.h.x1 = Math.min(cam.x + W + 40, m.h.x1 + 520 * dt); m.h.t = 0; if ((m.hum -= dt) <= 0) { m.hum = .5; AU.sfx('acid', rnd(.9, 1.1), .7); } if (Math.random() < dt * 40) addFx('rind', e.x - POUR.x + 4 + rnd(-8, 8), m.z + rnd(-6, 8), 4, { dur: rnd(.3, .6), vx: rnd(-90, 90), vy: rnd(60, 200), s: rnd(2, 4), col: '#9cf04a' }); if (e.x < cam.x + 40) { m.h.x0 = cam.x - 40; endMon(e, .5); }
  } },
  hexcast: { start() { AU.sfx('witchlaugh', 1.1, 1.1); AU.sfx('cast', .7); }, upd(e, m, a, dt) {
    hover(e, dt, WITCHY + 8); e.face = P.x > e.x ? 1 : -1; if (m.t < m.w) { if (Math.random() < dt * 40) { const w = rnd(0, 6.28), d = rnd(40, 100); addFx('boonmote', e.x + e.face * 58 + Math.cos(w) * d, e.z + 2, e.y + 86 + Math.sin(w) * d, { dur: .35, vx: -Math.cos(w) * d * 2.6, vy: -Math.sin(w) * d * 2.6, col: '200,100,255' }); } return; }
    if (!m.on) { m.on = true; AU.sfx('hexed', .8, 1.2); G.flash = Math.max(G.flash || 0, .1); cam.shake = Math.max(cam.shake, 8); for (let k = 0; k < 3; k++) addFx('ring', e.x + e.face * 58, e.z, e.y + 86, { dur: .6, col: '190,90,255', r: 300 + k * 200, delay: k * .08 }); eachUp(() => toFrog(a.time)); } if (m.t > m.w + .6) endMon(e, .2);
  } },
  // ---- the Betrayed Baron
  bash: { start(e) { AU.sfx('clank', .7); AU.sfx('growl', .7, .7); }, upd(e, m, a, dt) {      // head down behind his shield, or behind his shoulder while the shield is out on its own
    if (m.t < m.w) { if (m.t < m.w - a.lock) lineUp(e, dt, 190); return; } const x0 = e.x, u = m.t - m.w, f = e.face; if (!m.on) { m.on = true; AU.sfx('roar', 1.1, .7); } e.x += f * a.speed * Math.min(1, .3 + u * 4) * dt; if ((m.hum -= dt) <= 0) { m.hum = .17; AU.sfx('fist', .6, .7); cam.shake = Math.max(cam.shake, 3); addFx('dust', e.x - f * 26, e.z + 3, 0, { dur: .4, scale: .6, face: -f }); }
    const lo = Math.min(x0, e.x) - (f < 0 ? 66 : 0), hi = Math.max(x0, e.x) + (f > 0 ? 66 : 0); eachUp(() => { if (m.hits.has(P) || !hitsPlayer(lo, hi, 0, 118, e.z, a.depth)) return; m.hits.set(P, 1); AU.sfx('shieldBounce', .7); monHurt(e, a, e.x - f * 30); }); if (f > 0 ? e.x > cam.x + W - 70 : e.x < cam.x + 70) { e.x = clamp(e.x, cam.x + 70, cam.x + W - 70); cam.shake = Math.max(cam.shake, 8); AU.sfx('slam', 1.2, .8); endMon(e, .9); }
  } },
  goldwave: { start() { AU.sfx('unsheathe', .8); AU.sfx('goldblade', .8); }, upd(e, m, a, dt) {
    if (m.t < m.w) { if (m.t < m.w - a.lock) lineUp(e, dt, 200); if (Math.random() < dt * 30) addFx('glint', e.x - e.face * 14 + rnd(-10, 10), e.z + 2, rnd(130, 220), { dur: rnd(.3, .6), vx: rnd(-40, 40), vy: rnd(-20, 60) }); return; }
    if (!m.on) { m.on = true; AU.sfx('slashBig', .8); AU.sfx('goldblade', 1.1); cam.shake = Math.max(cam.shake, 7); const hit = new Set(); for (let k = 0; k < a.count; k++) eshots.push({ kind: 'goldslash', x: e.x + e.face * (70 - k * 44), z: e.z, y: 46, vx: e.face * a.speed, vz: 0, vy: 0, g: 0, k, dmg: a.dmg * S().dmgMult, d: a.depth, owner: e, hit, life: 3, t: -k * .05 }); } if (m.t > m.w + .6) endMon(e, .35);
  } },
  shieldtoss: { start() { AU.sfx('clank', .8); }, upd(e, m, a, dt) {
    if (m.t < m.w) { e.face = P.x > e.x ? 1 : -1; return; } if (!m.on) { m.on = true; e.bare = true; AU.sfx('anchorThrow', 1.2); AU.sfx('shieldBounce', .8); const x = e.x + e.face * 62, y = 84, dx = P.x - x, dy = (P.y + 34) - y, l = Math.hypot(dx, dy) || 1; let vx = dx / l * a.speed, vy = dy / l * a.speed; if (Math.abs(vy) < a.speed * .3) { vy = -a.speed * .3; vx = sgn(vx || e.face) * a.speed * .954; } eshots.push({ kind: 'bshield', x, z: e.z, y, vx, vy, vz: 0, g: 0, n: 0, a, owner: e, hits: new Set(), life: 60, t: 0 }); } if (!m.dust) { m.dust = true; cam.shake = Math.max(cam.shake, 6); addFx('dust', e.x + e.face * 34, e.z + 2, 0, { dur: .4, scale: .8, face: e.face }); } if (m.t < m.w + .16) e.x = clamp(e.x + e.face * 190 * dt, cam.x + 50, cam.x + W - 50); if (m.t > m.w + .46) endMon(e, .2);      // (he steps into the throw)
  } }
});
function updSwampShot(s, dt) {      // true = dealt with here
  const e = s.owner; if (s.kind === 'wpot') { s.x += s.vx * dt; s.z += s.vz * dt; s.y += s.vy * dt; s.vy -= s.g * dt; s.t += dt; s.life -= dt; if (s.y <= 6 || s.life <= 0) { s.life = 0; witchBurst(s); } return true; }
  if (s.kind === 'goldslash') { s.t += dt; s.life -= dt; if (s.t < 0) return true; const x0 = s.x; s.x += s.vx * dt; const lo = Math.min(x0, s.x) - 34, hi = Math.max(x0, s.x) + 34; eachUp(() => { if (s.hit.has(P) || !hitsPlayer(lo, hi, 0, 78, s.z, s.d)) return; s.hit.add(P); hurtPlayer(s.dmg, s.x - sgn(s.vx) * 40, e, true); }); if (Math.random() < dt * 30) addFx('glint', s.x - sgn(s.vx) * 20, s.z + 1, rnd(10, 80), { dur: .4, vx: 0, vy: rnd(0, 40) }); if (s.x < cam.x - 120 || s.x > cam.x + W + 120) s.life = 0; return true; }
  if (s.kind === 'dust') { s.t += dt; s.life -= dt; s.x += s.vx * dt; s.z += s.vz * dt; s.y += s.vy * dt; if (s.y < 6) s.life = Math.min(s.life, 0); if (Math.random() < dt * 60) addFx('puff', s.x + rnd(-24, 24), s.z + rnd(-4, 4), s.y + rnd(-22, 26), { dur: .3, scale: .5, tint: 'rgba(206,164,96,.6)' }); eachUp(() => { if (s.life > 0 && !s.hit.has(P) && P.state !== 'down' && P.inv <= 0 && Math.abs(P.x - s.x) < 30 + P.w * .4 && Math.abs(P.z - s.z) < 18 && s.y > P.y - 24 && s.y < P.y + P.h + 16) { s.hit.add(P); if (guarding(s.x - sgn(s.vx) * 40)) guardHit(s.x - sgn(s.vx) * 40, false); else if (!evades()) afflict({ numb: s.numb }); } }); return true; }
  if (s.kind !== 'bshield') return false;
  if (!e || e.dead) { s.life = 0; addFx('poof', s.x, s.z, s.y, { dur: .5 }); return true; } s.t += dt; const a = s.a, q = !duo() ? P : someNear(s); s.z += clamp((s.home ? e.z : q.z) - s.z, -520 * dt, 520 * dt); s.x += s.vx * dt; s.y += s.vy * dt; const top = s.z - 26, hop = (x, y) => { s.n++; s.hits.clear(); AU.sfx('shieldBounce', rnd(.95, 1.1)); cam.shake = Math.max(cam.shake, 3); for (let k = 0; k < 7; k++) addFx('glint', s.x, s.z + 1, s.y, { dur: rnd(.2, .45), vx: x * rnd(20, 200) + rnd(-60, 60), vy: y * rnd(20, 200) + rnd(-60, 60) }); if (s.n >= a.bounces) s.home = true; };
  if (s.home) { const tx = e.x + e.face * 49 - s.x, ty = 66 - s.y, l = Math.hypot(tx, ty) || 1; s.vx = tx / l * a.speed * 1.35; s.vy = ty / l * a.speed * 1.35; if (l < 34 || l < a.speed * 1.35 * dt + 8) { s.life = 0; e.bare = false; AU.sfx('anchorGrab', 1.3); addFx('ring', e.x + e.face * 30, e.z, 80, { dur: .3, col: '255,226,140', r: 70 }); return true; } }
  else { if (s.y < 16 && s.vy < 0) { s.y = 16; s.vy = -s.vy; hop(0, 1); } else if (s.y > top && s.vy > 0) { s.y = top; s.vy = -s.vy; hop(0, -1); } if (s.x < cam.x + 24 && s.vx < 0) { s.x = cam.x + 24; s.vx = -s.vx; hop(1, 0); } else if (s.x > cam.x + W - 24 && s.vx > 0) { s.x = cam.x + W - 24; s.vx = -s.vx; hop(-1, 0); } }
  eachUp(() => { if (s.hits.has(P) || P.state === 'down' || P.inv > 0 || Math.abs(P.x - s.x) > P.w * .4 + 26 || Math.abs(P.z - s.z) > 20 || s.y < P.y - 14 || s.y > P.y + P.h + 12) return; s.hits.add(P); hurtPlayer(a.dmg * S().dmgMult, s.x - sgn(s.vx) * 20, e); }); return true;
}
const someNear = s => players.filter(q => !q.out && q.hp > 0).sort((a, b) => Math.abs(a.x - s.x) - Math.abs(b.x - s.x))[0] || P;
function witchBurst(s) {      // the same five bottles as Jasper's, and what they do to a fighter
  const a = s.a, k = s.fl, f = a.flasks[k], x = s.x, z = clamp(s.z, ZMIN, ZMAX), C = { boom: '255,190,90', flame: '255,130,50', poison: '150,230,70', freeze: '150,220,255', shock: '255,236,120' }[k]; AU.sfx('shatter', rnd(.94, 1.08), .8); shards(x, z, 8, GLASS[k], 11, 190); addFx('ring', x, z, 4, { dur: .38, col: C, r: a.radius * 1.5 });
  if (k === 'boom') { AU.sfx('boom', 1.1); cam.shake = Math.max(cam.shake, 7); addFx('blast', x, z, 14, { dur: .6, r: a.radius, fire: true }); } else { cam.shake = Math.max(cam.shake, 3); addFx('flaskfx', x, z + 1, 0, { an: k, dur: { flame: .72, poison: .95, freeze: .8, shock: .5 }[k], scale: a.radius / 96, face: s.vx < 0 ? -1 : 1 }); AU.sfx({ flame: 'flames', poison: 'gas', freeze: 'iceburst', shock: 'voltHit' }[k]); }
  eachUp(() => { if (P.inv > 0 || P.y > 70 || !inSpot(x, z, a.radius, a.radius * .42)) return; const kept = guarding(x); hurtPlayer(f.dmg * S().dmgMult, x, s.owner); if (!kept && P.evT !== G.clock && P.hp > 0) afflict(Object.assign({ col: { flame: '#ff9a3a', poison: '#9be04a', freeze: '#8fd8ff' }[k] }, f)); });
}
function updAcid(h, dt) { if (Math.random() < dt * 16) { const x = rnd(Math.max(h.x0, cam.x), Math.min(h.x1, cam.x + W)); addFx('toxin', x, h.z + rnd(-h.d * .7, h.d * .7), 2, { dur: rnd(.4, .8), vx: 0, vy: rnd(20, 60) }); } eachUp(() => { if ((P.acT || 0) > G.clock || P.y > 8 || P.state === 'down' || P.inv > 0 && P.act && P.act.type === 'dash' || P.x < h.x0 || P.x > h.x1 || Math.abs(P.z - h.z) > h.d) return; P.acT = G.clock + .5; AU.sfx('gas', 1.4, .5); sap(h.dmg, '#a8f04a'); }); }
function pourDraw(e) {      // the stream itself: out of the lip of the cauldron and down into the strip, wherever she happens to be
  const m = e.mo; if (!m || m.k !== 'cauldron' || m.ph !== 'pour') return; const t = G.clock, u = clamp((m.t - m.p0) / POUR.fall, 0, 1), x = e.x - cam.x + e.face * POUR.x, y0 = e.z - e.y - POUR.y, y1 = m.z + 1, L = (y1 - y0) * u * u;
  for (const [w, c] of [[8, '#17260c'], [6.4, '#4e9c18'], [4.6, '#86de30'], [1.8, '#e2ffa0']]) { ctx.fillStyle = c; for (let q = 0; q < L; q += 3) { const k = q / (y1 - y0), X = x - e.face * POUR.lag * k * k + (w < 2 ? -2 : 0), W_ = w * (1 - .28 * k + .22 * Math.sin(q * .16 - t * 26)); ctx.fillRect(Math.round(X - W_), Math.round(y0 + q), Math.max(1, Math.round(W_ * 2)), 3); } }
  if (u < 1) return; const X = x - e.face * POUR.lag; for (const [r_, c] of [[21, '#17260c'], [18, '#62b41e'], [11, '#c4ff6a']]) { ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(Math.round(X), y1, r_ + 2 * Math.sin(t * 30), r_ * .36, 0, 0, 7); ctx.fill(); } for (let k = 0; k < 7; k++) { const v = (t * 3.1 + k * .143) % 1, d = k % 2 ? 1 : -1; ctx.fillStyle = k % 3 ? '#9cf04a' : '#e2ffa0'; ctx.fillRect(Math.round(X + d * (4 + 22 * v)), Math.round(y1 - 26 * Math.sin(Math.PI * v) * (.5 + .13 * k)), 3, 3); }
}
function acidFloor(h) {      // a strip of the street that boils
  const x0 = Math.max(-10, h.x0 - cam.x), x1 = Math.min(W + 10, h.x1 - cam.x); if (x1 <= x0) return; const t = G.clock, al = clamp((h.dur - h.t) / 1.2, 0, 1), cap = x => { const q = Math.min(1, (x + cam.x - h.x0) / 26, (h.x1 - x - cam.x) / 26); return Math.sqrt(Math.max(0, 1 - (1 - q) * (1 - q))); }, edge = (x, s, k) => h.z + s * cap(x) * (h.d * k + 3 * Math.sin((x + cam.x) * .045 + s + h.s) + 2 * Math.sin((x + cam.x) * .11 + t * 2 * s)); ctx.save(); ctx.globalAlpha = al; for (const [k, c] of [[1.06, '#17260c'], [.96, '#3c7a14'], [.74, '#62b41e'], [.42, '#8ee034']]) { ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(x0, edge(x0, -1, k)); for (let x = x0; x <= x1; x += 6) ctx.lineTo(x, Math.round(edge(x, -1, k))); ctx.lineTo(x1, edge(x1, -1, k)); for (let x = x1; x >= x0; x -= 6) ctx.lineTo(x, Math.round(edge(x, 1, k))); ctx.closePath(); ctx.fill(); }
  for (let k = 0; k < 44; k++) { const u = (t * (.5 + k % 5 * .12) + k * .618) % 1, X = ((k * 137.5 + Math.floor(t * (.5 + k % 5 * .12) + k * .618) * 61 - cam.x) % (W + 40) + W + 40) % (W + 40) - 20; if (X < x0 + 6 || X > x1 - 6) continue; const Y = h.z + Math.sin(k * 7.3) * h.d * .72, r = 1 + 4 * u; ctx.fillStyle = u > .86 ? '#eaffb0' : '#c4ff6a'; ctx.beginPath(); ctx.arc(Math.round(X), Math.round(Y - r * .5), r, 0, 7); ctx.fill(); ctx.fillStyle = '#4e9418'; if (u < .86) ctx.fillRect(Math.round(X) - 1, Math.round(Y - r * .5), 2, 2); } ctx.restore();
}
function drawSwampFloor() {      // where the two new bosses are going to hurt
  for (const e of enemies) { if (e.dead || e.state !== 'mon') continue; const m = e.mo, a = m.a, x = e.x - cam.x, p = clamp(m.t / (m.w || 1), 0, 1), edge = e.face > 0 ? W + 20 : -20; if (m.t < m.w && (m.k === 'bash' || m.k === 'goldwave')) reapLane(x + e.face * 30, edge, e.z, a.depth, p, e.face); if (m.k === 'broom' && m.t < m.w && m.t > .4 * WF()) reapLane(x + e.face * 30, edge, e.z, a.depth, clamp((m.t / WF() - .4) / (a.windup - .4), 0, 1), e.face); if (m.k === 'cauldron' && m.ph === 'out') reapLane(W + 20, -20, m.z, a.depth, clamp((m.t - m.p0) / (a.windup * WF()), 0, 1), -1); }
  for (const e of enemies) { if (e.dead || e.state !== 'mon' || !e.mo) continue; const m = e.mo, a = m.a, x = e.x - cam.x; if (m.k === 'gas' && m.t < m.w + a.time * .4) reapLane(x + e.face * 30, x + e.face * a.reach, e.z, a.depth, clamp(m.t / m.w, 0, 1), e.face); if (m.k === 'armfly') for (const q of m.L) if (!q.gone && m.t > q.at - m.w) reapLane(x + q.dir * 30, q.dir > 0 ? W + 20 : -20, q.z, a.depth, clamp(1 - (q.at - m.t) / m.w, 0, 1), q.dir); }
  for (const s of eshots) if (s.kind === 'wpot') warnRing(s.tx - cam.x, s.tz, s.a.radius, s.a.radius * .42, clamp(s.t / s.T, 0, 1), '190,110,255');
}
function swampShotDraw(s) {      // true = drawn
  const x = s.x - cam.x, y = s.z - s.y; if (s.kind === 'wpot') { shadow(s.x, s.z, 9); glow(x, y, 22, '190,110,255', .22); drawSpr('flasks', s.fl, Math.floor(s.t * 13) % 8, x, y, s.vx < 0); return true; }
  if (s.kind === 'cosmic') { ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, s.z, 62, 13, COSMIC, .32); lightPool(x, y, 52, 30, COSMIC, .32); ctx.restore(); flySpr('cosmicbolt', 'fly', frameAt('cosmicbolt', 'fly', s.t), x, y, s); return true; }
  if (s.kind === 'goldslash') { if (s.t < 0) return true; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, s.z, 60, 16, '255,196,60', .34); lightPool(x, y, 56, 56, '255,196,60', .26); ctx.restore(); drawSpr('slash', 'fx', Math.min(2, 1 + Math.floor(s.t * 6) % 2), x, s.z - s.y + 4, s.vx < 0, { scale: PX * (1.25 - s.k * .16), tint: 'rgba(255,208,80,.55)' }); return true; }
  if (s.kind === 'dust') { const al = clamp(s.life / .3, 0, 1); for (let k = 0; k < 26; k++) { const a = k * 2.4 + s.t * (k % 2 ? 5 : -4), r = 5 + (k * 7 % 27); ctx.fillStyle = `rgba(${['236,206,138', '196,154,88', '255,238,190'][k % 3]},${al * (.5 + .4 * (k % 2))})`; const q = 2 + k % 3; ctx.fillRect(Math.round(x + Math.cos(a) * r * 1.2 - sgn(s.vx) * (k % 5) * 5), Math.round(y + Math.sin(a) * r), q, q); } glow(x, y, 32, '220,180,100', .2 * al); return true; }
  if (s.kind === 'bshield') { shadow(s.x, s.z, 18); glow(x, y, 34, s.home ? '255,214,110' : '170,196,255', .24); for (let k = 2; k > 0; k--) drawSpr('shieldfly', 'fly', Math.floor(s.t * 26 - k) % 8 & 7, x - s.vx * .02 * k, y + s.vy * .02 * k, false, { alpha: .3 - k * .08 }); drawSpr('shieldfly', 'fly', Math.floor(s.t * 26) % 8, x, y, false); return true; }
  if (s.kind === 'ink') { flySpr('inkball', 'fly', frameAt('inkball', 'fly', s.t), x, y, s); return true; } if (s.kind === 'tongue') { ctx.fillStyle = '#5a1626'; ctx.beginPath(); ctx.arc(Math.round(x), Math.round(y), 8, 0, 7); ctx.fill(); ctx.fillStyle = '#c4485a'; ctx.beginPath(); ctx.arc(Math.round(x), Math.round(y), 6, 0, 7); ctx.fill(); ctx.fillStyle = '#f0929a'; ctx.fillRect(Math.round(x) - 3, Math.round(y) - 4, 4, 2); return true; } return false;
}
function tongueRope(o, tx, ty) { const ox = o.x - cam.x + o.face * 22, oy = o.z - o.y - 24, mx = (ox + tx) / 2, my = (oy + ty) / 2 + 5; ctx.lineCap = 'round'; for (const [w, c] of [[9, '#4a1220'], [6, '#b83c50'], [2, '#ee8c96']]) { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(ox, oy); ctx.quadraticCurveTo(mx, my, tx, ty); ctx.stroke(); } ctx.lineCap = 'butt'; }
function rimLight(e, an, fi, x, y, o, col, a, r) { const pu = .5 + .5 * Math.sin(G.clock * 3 + (e.offx || 0)); for (let i = 0; i < 8; i++) { const w = i * Math.PI / 4; drawSpr(lookE(e), an, fi, x + Math.cos(w) * r, y + Math.sin(w) * r, e.face < 0, { tint: `rgba(${col},1)`, alpha: (o.alpha == null ? 1 : o.alpha) * (a + .1 * pu) }); } for (let k = 0; k < 6; k++) { const u = (G.clock * (.4 + k % 3 * .1) + k * .37) % 1; ctx.fillStyle = `rgba(${col},${.5 * (1 - u) * (o.alpha == null ? 1 : o.alpha)})`; ctx.fillRect(Math.round(x + Math.sin(k * 2.4 + G.clock) * e.w * .6), Math.round(y - u * e.h * 1.1), 3, 3); } }
function swampFrame(e, A, L, m) {      // pictures of the Witch and the Baron while state is 'mon'
  const a = m.a, p = m.w ? m.t / m.w : 1, u = m.t - m.w, L_ = .5 * WF(), n = s => e.bare ? s + '_n' : s; switch (m.k) {
    case 'potion': return p < 1 ? A('throw', p * 4.9) : A('throw', 5 + u / .12); case 'broom': return m.t < L_ ? L('laugh') : m.go === 2 ? L('walk') : L('dive');
    case 'cauldron': return m.ph === 'go' ? L(m.t < .9 ? 'laugh' : 'walk') : m.ph === 'out' ? A('pour', (m.t - m.p0) / (a.windup * WF()) * 3.9) : A('pour', 4 + Math.floor(m.t * 9) % 4); case 'hexcast': return m.t < L_ ? L('laugh') : A('cast', p < 1 ? Math.min(3, (m.t - L_) * 9) : 4 + Math.floor(m.t * 9) % 4);
    case 'bash': return p < 1 ? A(n('charge'), 0) : L(n('charge')); case 'goldwave': return p < 1 ? A(n('gold'), Math.min(5.5, p * 6)) : A(n('gold'), 6 + u / .09); case 'shieldtoss': return p < 1 ? A('toss', Math.min(5, p * 5.8)) : A('toss', 6 + u / .13);
  } return null;
}
function enterWitch(s, dt, at) {      // first one only hears her
  const t = s.t, IN = 2.6, F = 4.3; if (at(.3)) AU.sfx('witchlaugh', .8, .7); if (at(1.5)) AU.sfx('witchlaugh', .95, 1); s.dark = .4 * ease(t / 1.2) * (1 - ease((t - 9.6) / .8)); if (at(IN)) { sceneBoss(WITCHY + 40, ['walk', 0]); s.b.x = cam.x + W + 150; AU.sfx('swoop', .8); } const b = s.b; if (!b) return; const u = ease((t - IN) / (F - IN)); b.x = cam.x + W + 150 + (s.x - cam.x - W - 150) * u; b.y = WITCHY + 40 * (1 - u) + 6 * Math.sin(t * 2.4); b.hov = true; b.cut = t < F - .2 ? loopCut(b, 'walk') : speaks(t, F + .2, 'witch') ? loopCut(b, 'talk') : t > F + .2 + SAY.witch.dur ? loopCut(b, 'laugh') : loopCut(b, 'stand');
  if (at(F + .2)) say('witch', b); if (at(F + .4 + SAY.witch.dur)) { announce('190,90,255'); }
}
function enterBaron(s, dt, at) {      // he has been standing there all the time
  const t = s.t, A = 1.0, B_ = 3.6; if (at(.2)) { AU.sfx('ghost', .6); AU.sfx('heart', .8); } s.dark = .42 * ease(t / 1.2) * (1 - ease((t - 7.4) / .8)); if (at(A)) { sceneBoss(0, ['stand', 0]); s.b.fade = 0; AU.sfx('wail', .6, .8); } const b = s.b; if (!b) return; const u = ease((t - A) / (B_ - A)); b.fade = u < 1 ? u * (.82 + .18 * Math.sin(t * 17)) : null; b.veil = u < 1 ? `rgba(150,214,255,${.85 * (1 - u)})` : null; if (u < 1 && Math.random() < dt * 40) addFx('boonmote', b.x + rnd(-50, 50), b.z + 1, rnd(0, 150), { dur: rnd(.5, .9), vx: rnd(-16, 16), vy: rnd(20, 70), col: '160,220,255' });
  b.cut = speaks(t, B_ + .3, 'baron') ? loopCut(b, 'talk') : t > 7.3 && t < 8.1 ? ['gold', Math.min(4, Math.floor((t - 7.3) * 9))] : loopCut(b, 'stand'); if (at(B_ + .3)) say('baron', b); if (at(7.4)) { AU.sfx('unsheathe', .8); announce('150,205,255'); }
}
// ------------------------------------------------------------ v72: THE CREEPY CARNIVAL
// THE JACK IN THE BOX: st = hop (a box that jumps after people) -> open -> out (his head sways on its neck) <-> bite -> shut
function updJack(e, dt) {
  const q = e.d.box, b = e.bx || (e.bx = { st: 'hop', t: rnd(0, q.hop), rest: 0, wait: 0 }), t0 = b.t, dx = P.x - e.x, dz = P.z - e.z, ad = Math.abs(dx), up = P.state !== 'down', to = s => { b.st = s; b.t = 0; }; b.t += dt * slowF(e); e.moving = false; e.h = b.st === 'hop' || b.st === 'shut' ? e.h0 || (e.h0 = e.h) : 112;
  if (b.st === 'hop') {
    const u = b.t / q.hop; if (u >= 1) { b.t -= q.hop; if (e.inView && up && ad < q.near && Math.abs(dz) < 46) { e.face = dx > 0 ? 1 : -1; to('open'); AU.sfx('boing', rnd(.94, 1.06)); cam.shake = Math.max(cam.shake, 4); addFx('ring', e.x, e.z, 50, { dur: .35, col: '120,170,255', r: 80 }); return; } } if (ad > 8) e.face = dx > 0 ? 1 : -1;
    if (t0 < .72 * q.hop && b.t >= .72 * q.hop && e.inView) { AU.sfx('boxhop', rnd(.9, 1.1), .7); addFx('puff', e.x, e.z + 2, 0, { dur: .3 }); }
    if (u > .1 && u < .72) { const tx = e.inView ? P.x - sgn(dx) * 90 : clamp(e.x, cam.x + 90, cam.x + W - 90), mx = tx - e.x, v = e.d.speed / .62 * slowF(e) * dt; e.x += clamp(mx, -v, v); e.z = clamp(e.z + clamp(dz, -v * .55, v * .55), ZMIN, ZMAX); } return;
  }
  if (b.st === 'open') { if (b.t >= q.open) { to('out'); b.rest = .12; b.wait = 0; } return; }
  if (b.st === 'shut') { if (b.t >= .36) to('hop'); return; }
  if (b.st === 'out') {
    if (ad > 6) e.face = dx > 0 ? 1 : -1; const near = ad < q.reach + 18 && Math.abs(dz) < 32; b.rest -= dt; b.wait = near ? 0 : b.wait + dt; if (ad > q.far || !up || b.wait > 1.1) { to('shut'); AU.sfx('creak', 1.5, .6); return; }
    if (near && b.rest <= 0) { to('bite'); b.hit = b.snap = false; b.w = q.windup * DF().windup; noiseOf(e, .7, .6); } return;
  }
  const u = b.t - b.w; if (u < 0) { if (b.t < b.w * .55) { if (ad > 6) e.face = dx > 0 ? 1 : -1; e.z = clamp(e.z + clamp(dz, -40 * dt, 40 * dt), ZMIN, ZMAX); } return; }      // drawn back like a spring, and then all of it at once
  if (!b.snap) { b.snap = true; AU.sfx('boing', 1.4, .5); AU.sfx('bite', .8); } if (u < .17 && !b.hit) { const x0 = e.x + e.face * 14, x1 = e.x + e.face * (14 + (q.reach) * Math.min(1, u / .06)); if (strike(e, () => { if (!hitsPlayer(Math.min(x0, x1), Math.max(x0, x1), 14, 100, e.z, q.depth)) return false; hurtPlayer(q.dmg * S().dmgMult, e.x, e); return true; })) b.hit = true; }
  if (u > .52) { to('out'); b.rest = rr(q.rest); }
}
function jackFrame2(e, A) {
  const b = e.bx, q = e.d.box; switch (b.st) { case 'hop': return A('hop', Math.max(0, Math.floor(b.t / q.hop * 8))); case 'open': return A('open', Math.floor(b.t / q.open * 8)); case 'shut': return A('shut', Math.floor(b.t / .36 * 5)); case 'out': return ['idle_o', frameAt('jackbox', 'idle_o', b.t)]; }
  const u = b.t - b.w; return A('bite', u < 0 ? Math.min(3, Math.floor(b.t / b.w * 4)) : u < .06 ? 4 : u < .2 ? 5 : u < .3 ? 6 : u < .4 ? 7 : 8);
}
// THE POSSESSED DOLL. First he is one piece. After half his strength he is e.big (numbers: balance.js, `big`): his pictures are doll2, his two arms are creatures of their own (type dollArm, limb = the Doll) that hang beside him and go wherever he sends them
const DOLLM = [[34, 84], [36, 198]];      // his mouth, before and after: ahead of him, up
Object.assign(MONS, {
  gas: { start() { AU.sfx('clack', .8); AU.sfx('creak', .8, .6); }, upd(e, m, a, dt) {
    if (m.t < m.w) { if (m.t < m.w - .22) lineUp(e, dt, 110); return; } const u = m.t - m.w, f = e.face, M = DOLLM[e.big ? 1 : 0]; if (!m.on) { m.on = true; AU.sfx('gas', .7, 1.2); AU.sfx('breath', .7, .8); } if ((m.hum -= dt) <= 0 && u < a.time) { m.hum = .3; AU.sfx('gas', rnd(.7, .9), .8); }
    m.next = (m.next || 0) - dt; while (m.next <= 0 && u < a.time) { m.next += .042; const far = (a.reach - M[0]) * rnd(.25, 1); addFx('gaspuff', e.x + f * M[0], e.z + rnd(-3, 5), M[1], { dur: rnd(.7, 1.15), face: f, far, y1: rnd(18, 62), sc: rnd(.62, 1.05) * (.7 + .5 * far / a.reach) }); }
    const front = Math.min(a.reach, 30 + a.speed * u), x0 = e.x + f * 16, x1 = e.x + f * front; if (u < a.time + .3) eachUp(() => { if (m.hits.has(P) || !hitsPlayer(Math.min(x0, x1), Math.max(x0, x1), 0, 96, e.z, a.depth)) return; m.hits.set(P, 1); const kept = guarding(e.x); monHurt(e, a); if (!kept && P.evT !== G.clock && P.hp > 0) { AU.sfx('cough'); afflict({ dot: a.dot, dotT: a.dotT, col: '#9be04a' }); } }); if (u > a.time + .4) endMon(e, .25);
  } },
  // half his strength: the wood creaks, the head comes off the neck, and everything that was one piece hangs in the air
  dollturn: { start(e) { e.hard = true; AU.sfx('creak', .6); AU.sfx('bones', .7); }, upd(e, m, a, dt) {
    const C = a.time * .5; if (m.t < C) { if ((m.hum -= dt) <= 0) { m.hum = .16; AU.sfx('clack', rnd(.7, 1.3)); cam.shake = Math.max(cam.shake, 4); } if (Math.random() < dt * 40) { const w = rnd(0, 6.28), d = rnd(60, 130); addFx('boonmote', e.x + Math.cos(w) * d, e.z + 2, 80 + Math.sin(w) * d, { dur: .35, vx: -Math.cos(w) * d * 2.6, vy: -Math.sin(w) * d * 2.6, col: '190,110,255' }); } return; }
    if (!m.on) { m.on = true; e.big = e.d.big; e.w = SP.doll2.body[0]; e.h = SP.doll2.body[1]; e.hb = [-10, e.big.reach, 0, 130]; e.sw = Object.assign({}, e.sw, { windup: e.big.windup * DF().windup, dmg: e.big.dmg }); G.flash = Math.max(G.flash || 0, .12); cam.shake = Math.max(cam.shake, 16); AU.sfx('snapBig', .6); AU.sfx('clownmad', .6, 1.2); AU.sfx('soulcall', .6); for (let k = 0; k < 4; k++) addFx('ring', e.x, e.z, 110, { dur: .7, col: '190,110,255', r: 220 + k * 130, delay: k * .08 }); for (let k = 0; k < 34; k++) { const w = rnd(0, 6.28); addFx('boonmote', e.x, e.z + 2, 140, { dur: rnd(.5, 1.1), vx: Math.cos(w) * rnd(80, 320), vy: Math.sin(w) * rnd(80, 300), col: '190,110,255' }); }
      e.arms = [0, 1].map(k => Object.assign(spawnEnemy('dollArm', e.x, e.z, { summoned: true }), { limb: e, k, boss: true, booked: true, inView: true, y: 90, fly: null, row: 'float', w: 78, h: 58, face: e.face })); }
    if (m.t > C + .25 && !m.lg) { m.lg = true; AU.sfx('dolllaugh', .8, 1.2); } if (m.t >= a.time) { e.swCd = .4; endMon(e, .1); }
  } },
  // both arms on their own, one after the other, each along the lane somebody stands on, right out of the picture and home again. He himself stays where he is
  armfly: { start(e, m, a) { AU.sfx('creak', 1.1); AU.sfx('soulcall', 1.2, .7); m.L = [0, 1].map(k => ({ k, at: m.w + k * a.gap, z: P.z, dir: e.face, gone: false })); }, upd(e, m, a, dt) {
    const L = players.filter(q => !q.out && q.hp > 0); for (const q of m.L) { if (q.gone) continue; const p = L[(q.k + e.swN || q.k) % (L.length || 1)] || P; if (m.t < q.at - a.lock) { q.z = p.z; q.dir = p.x > e.x ? 1 : -1; if (!m.L[0].gone || q.k) e.face = q.dir; } if (m.t >= q.at) { q.gone = true; const arm = e.arms[q.k]; Object.assign(arm, { fly: { dir: q.dir, z: q.z, hits: new Set(), a, st: 'out', hum: 0 }, face: q.dir }); AU.sfx('snapBig', .8); AU.sfx('swoop', .9); addFx('ring', arm.x, arm.z, arm.y + 20, { dur: .35, col: '190,110,255', r: 80 }); } }
    if (m.L[1].gone && !e.arms.some(q => q.fly)) endMon(e, .3);
  } }
});
const dollSwing = e => e.state === 'swing' ? { p: Math.min(1, e.swT / e.sw.windup), u: e.swT - e.sw.windup, k: (e.swN || 0) % 2, slap: (e.swN || 0) % 4 > 1 } : null;
function updArm(a, dt) {
  const b = a.limb; if (!b || b.dead) { a.dead = true; return; } a.kx = 0; a.stun = 0; a.fires = null; a.tox = null; a.iceT = 0; a.hp = a.maxHp; a.air = !!b.air; const f = b.face, go = (x, y, z, k) => { const q = Math.min(1, k * dt); a.x += (x - a.x) * q; a.y += (y - a.y) * q; a.z += (z - a.z) * q; }, t = b.at + a.k * 1.7, h = a.fly;
  if (h) {
    a.row = 'fist'; if ((h.hum -= dt) <= 0) { h.hum = .12; AU.sfx('swoop', 1.6, .3); } if (Math.random() < dt * 50) addFx('boonmote', a.x - a.face * rnd(20, 70), a.z + 1, a.y + rnd(10, 50), { dur: rnd(.25, .5), vx: 0, vy: rnd(-20, 30), col: '190,110,255' });
    if (h.st === 'out') { const x0 = a.x; a.face = h.dir; a.x += h.dir * h.a.speed * dt; a.y += (22 - a.y) * Math.min(1, 14 * dt); a.z += (h.z - a.z) * Math.min(1, 14 * dt); const lo = Math.min(x0, a.x) - 32, hi = Math.max(x0, a.x) + 32; eachUp(() => { if (h.hits.has(P) || !hitsPlayer(lo, hi, 4, 84, h.z, h.a.depth)) return; h.hits.add(P); AU.sfx('fist', .7); monHurt(b, h.a, a.x - h.dir * 40); }); if (a.x < cam.x - 90 || a.x > cam.x + W + 90) h.st = 'back'; return; }
    const tx = b.x + f * 24, ty = 110, dx = tx - a.x, dy = ty - a.y, dz = b.z - a.z, l = Math.hypot(dx, dy, dz), v = h.a.back * dt; if (l < v + 10) { a.fly = null; AU.sfx('clack', 1.1); return; } a.x += dx / l * v; a.y += dy / l * v; a.z += dz / l * v; return;
  }
  a.face = f; if (a.k === 0) { if (b.state === 'swing') { if (!b.swOn) { b.swOn = true; b.swN = (b.swN || 0) + 1; } } else b.swOn = false; }
  const w = dollSwing(b); if (w && w.k === a.k) { if (w.u < 0) { a.row = w.slap ? 'slap' : 'aim'; go(b.x - f * (30 + 24 * w.p), 92 - 40 * w.p, b.z + 2, 12); } else if (w.u < .2) { a.row = w.slap ? 'slap' : 'fist'; go(b.x + f * (b.big.reach - 30), 24, b.z + 2, 40); } else { a.row = 'float'; go(b.x + f * 40, 80, b.z + 2, 9); } return; }
  const cast = b.state === 'mon' && b.mo.k === 'armfly' && !b.mo.L[a.k].gone; a.row = cast ? 'aim' : 'float'; go(b.x + f * (a.k ? 64 : 18) + (cast ? -f * 30 + rnd(-2, 2) : 0), (a.k ? 118 : 110) + 6 * Math.sin(t * 2.3) + (cast ? -8 : 0), b.z + (a.k ? -1 : 1), 10);
}
function dollArmDraw(a) {
  const b = a.limb, x = a.x - cam.x, dead = a.dead, y = a.z - a.y + (dead ? 0 : 50); let al = 1; if (dead) al = clamp((deadLife(b) - a.deadT) / .45, 0, 1); ctx.save(); ctx.globalAlpha = al; shadow(a.x, a.z, dead ? 24 : 16); ctx.restore(); if (!dead) glow(x, a.z - a.y - 26, 40, '190,110,255', .16);
  const rw = dead ? 'lie' : a.row, w = !dead && dollSwing(b), fi = rw === 'slap' && w && w.k === a.k ? (w.u < 0 ? 0 : w.u < .05 ? 1 : 2) : rw === 'slap' ? 0 : frameAt('dollarm', rw, G.clock + a.k * .4), o = { flash: a.flash > 0 || b.flash > 0 && !dead, alpha: al, tint: b.iceT > 0 || b.frzT > 0 ? 'rgba(120,200,255,.46)' : undefined };
  if (!dead && (a.fly && a.fly.st === 'out' || w && w.k === a.k && w.u >= 0 && w.u < .16)) for (let k = 3; k > 0; k--) drawSpr('dollarm', rw, fi, x - a.face * 24 * k, y, a.face < 0, { alpha: .22 - .05 * k, tint: 'rgba(190,110,255,.8)' }); drawSpr('dollarm', rw, fi, x, y, a.face < 0, o);
}
const lowHit = (e, o) => o.limb ? false : FLY ? FLY.y < e.big.legs : ZON ? ZON.air ? P.y + ZON.bx[3] < e.big.legs : true : !!o.pet;      // what only reaches his legs: everything done standing on the ground
function limbHit(a, dmg, o) { const b = a.limb; if (a.dead || !b || b.dead || (b.bodyT || -9) > G.clock - .14 || (b.limbT || -9) > G.clock - .05) return false; b.limbT = G.clock; a.flash = .1; return hurtEnemy(b, dmg, Object.assign({}, o, { limb: a })); }      // (whoever hits the body and an arm in one blow only hits the body)
function dollFrame(e) {
  const L = lookE(e), sp = SP[L].anims, A = (a, f) => [a, clamp(Math.floor(f), 0, sp[a].frames - 1)], lp = a => [a, frameAt(L, a, e.at)], m = e.mo, mon = e.state === 'mon';
  if (mon && m.k === 'gas') { const p = m.t / m.w, u = m.t - m.w; return p < 1 ? A('gas', Math.min(3, p * 4)) : u < m.a.time ? A('gas', 4 + Math.floor(m.t * 12) % 4) : A('gas', 8 + (u - m.a.time) / .2); }
  if (mon && m.k === 'dollturn') return e.big ? lp('laugh') : A('turn', m.t / (m.a.time * .5) * 8); if (!e.big) return null;
  if (mon && m.k === 'armfly') { const last = m.L[1].at; return m.t < m.w ? A('cast', Math.min(3, m.t / m.w * 4)) : m.t < last + .5 ? A('cast', 4) : A('cast', 5 + (m.t - last - .5) / .14); }
  if (e.state === 'swing') { const w = dollSwing(e); return w.u < 0 ? A('cast', Math.min(3, w.p * 4)) : A('cast', 4 + w.u / .1); } return lp('stand');
}
function enterDoll(s, dt, at) {      // a man runs in and swears it was not him. It was not
  const t = s.t, RUN = 1.7, IN = 3.5, G_ = 5.0, F = 1.5, E = G_ + F; if (at(.1)) { AU.sfx('scream', .7, .7); s.tux = { x: cam.x + W + 70, z: s.z + 1, t: 0, an: 'run', face: -1 }; } const n = s.tux, b0 = s.b; if (n) { n.t += dt; if (t < RUN) { n.x += (s.x - 88 - n.x) * 0 - (W + 70 - (s.x - cam.x - 88)) / (RUN - .1) * dt; if (Math.random() < dt * 9) addFx('puff', n.x + 14, n.z + 1, 0, { dur: .3, scale: .6 }); if (Math.floor(t * 6) !== Math.floor((t - dt) * 6)) AU.sfx('step', 1.3, .5); } else if (n.an === 'run') { n.an = 'talk'; n.x = s.x - 88; } }
  s.dark = .4 * ease((t - IN + .6) / 1) * (1 - ease((t - E - 1.6) / .8)); if (at(RUN + .1)) say('tux', { x: n.x, z: n.z, y: 0, face: -1 }); if (at(IN)) { sceneBoss(0, ['walk', 0]); s.b.x = cam.x + W + 120; AU.sfx('dolllaugh', .7, .6); } const b = s.b || b0; if (!b) return; if (at(IN + .5) && n) n.face = 1;
  if (t < G_) { const d = b.x - s.x; if (d > 1) { b.x -= Math.min(d, 300 * dt); b.cut = loopCut(b, 'walk'); if (Math.floor(t * 5) !== Math.floor((t - dt) * 5)) { AU.sfx('clack', .7, 1); cam.shake = Math.max(cam.shake, 3); } } else b.cut = loopCut(b, 'stand'); return; }
  const u = (t - G_) / F; if (u < 1) { b.cut = ['grab', Math.min(11, Math.floor(u * 12))]; if (at(G_)) AU.sfx('creak', .8); if (at(G_ + .28)) { AU.sfx('snatch', .7); AU.sfx('scream', .8); n.an = 'held'; } if (at(G_ + F * .60)) { AU.sfx('gulp', .6, 1.4); AU.sfx('bite', .6); } if (at(G_ + F * .74)) { s.tux = null; cam.shake = Math.max(cam.shake, 8); AU.sfx('gulp', .8, 1.4); addFx('ring', b.x, b.z, 70, { dur: .5, col: '255,220,160', r: 110 }); } if (n) n.u = clamp((u - .19) / .55, 0, 1); return; }
  b.cut = t < E + 2.4 ? loopCut(b, 'laugh') : loopCut(b, 'stand'); if (at(E + .05)) AU.sfx('dolllaugh', .85, 1.3); if (at(E + 1.5)) AU.sfx('dolllaugh', .78, 1.2); if (at(E + .9)) announce('190,110,255');
}
function tuxItems(s, items) {      // u = how far he is on his way: up in both hands, over the wide open mouth, and down
  const n = s.tux, b = s.b; items.push({ z: n.u > 0 && b ? b.z + 1 : n.z, f: () => { if (!(n.u > 0) || !b) { shadow(n.x, n.z, 17); drawSpr('showman', n.an, frameAt('showman', n.an, n.t), n.x - cam.x, n.z, n.face < 0); return; }
    const bx = b.x - cam.x, my = b.z - 92, f = b.face, u = n.u, up = ease(u / .55), dn = clamp((u - .58) / .42, 0, 1), x = bx + f * (72 - 60 * up), y = b.z - (up * 128) + dn * dn * 120, k = 1 - .62 * dn; ctx.save(); if (dn > 0) { ctx.beginPath(); ctx.rect(0, -200, W, my + 212); ctx.clip(); } ctx.translate(Math.round(x), Math.round(y)); ctx.scale(k, 1 - .2 * dn); drawSpr('showman', 'held', frameAt('showman', 'held', n.t), 0, 0, n.face < 0, { rot: .1 * Math.sin(n.t * 22) * (1 - dn) }); ctx.restore(); } });
}
// VENTRILOQUIST'S DOLL: whatever he shoots or throws himself, ordinary shots and Special ranged attacks, the doll behind his shoulder sends after it once more. Not Ultimates that are thrown, not what his other perks and pets do
const DOLLOWN = new Set(['quarrel', 'bullet', 'bolt', 'fireball_big', 'vbat', 'holybolt', 'shuriken', 'dart', 'grenade', 'flask', 'lab', 'jolt', 'anchor', 'sword']);
function dollSpeaks() { if (P.vdT !== G.clock) AU.sfx('clack', 1.4, .5); P.vdT = G.clock; }
function dollCopies() {
  const N = PN().ventdoll, L = []; for (const s of shots) {
    if (s.vq) continue; s.vq = true; if (s.vent || s.to || !DOLLOWN.has(s.type) || s.arc || s.type === 'fireball_big' && s.pierce) continue; const f = sgn(s.vx) || P.face, y = P.y + dollieY() + 26, back = 74, c = Object.assign({}, s, { x: s.x - f * back, y, z: s.z - 1, dmg: (s.dmg || 0) * N.dmg, vent: 1, vq: true, wait: .07, silver: false, ox: null, hit: new Set(), past: null });
    if (s.power != null) c.power = s.power * N.dmg; if (s.pois) c.pois = null; if (s.maxD) c.maxD = s.maxD + back; if (s.type === 'jolt') c.px = c.x; if (!(s.g > 0)) c.ty = s.y; if (s.type === 'anchor') { const v = Math.max(500, Math.abs(s.vx)); Object.assign(c, { type: 'dollanchor', vx: f * v, vz: 0, vy: 0, g: 0, ty: 50, z: s.z1 != null ? s.z1 : s.z, life: ((s.hook ? s.c.distance : P.c.range.distance || s.c.distance) || 420) / v + .12, t: 0, c: null }); } L.push(c); dollSpeaks();
  } shots.push(...L);
}
const dollieY = () => P.h * .52 + (hasPerk('drake') ? 20 : 0);
function dollieDraw(x, fy) {
  if (P.out) return; const n = SP.littledoll.anims, u = G.clock - (P.vdT == null ? -9 : P.vdT), on = u >= 0 && u < n.shoot.frames / n.shoot.fps, f = P.face, y = (P.state === 'down' ? P.z - 24 : fy - dollieY()) + 3 * Math.sin(G.clock * 2.7), X = x - f * 34; glow(X, y - 24, 26, '110,255,150', on ? .4 : .17);
  drawSpr('littledoll', on ? 'shoot' : 'float', on ? Math.min(n.shoot.frames - 1, Math.floor(u * n.shoot.fps)) : frameAt('littledoll', 'float', G.clock), X, y, f < 0);
}
// ---- ANGEL'S GIFT
function meetAngel(t, dt, M) {
  const a = M.act, at = s => meetAt(M, M.st, dt, s); if (!M.st) { let there = true; if (t < .5) return false; each(() => { const x = 330 - P.i * 60; P.moving = P.x < x - 2; P.face = 1; if (P.moving) { P.x += 130 * dt; there = false; } }); if (!there) return false; M.st = 0; } M.st += dt; if (at(.7)) { a.an = 'lift'; a.t = 0; AU.sfx('heaven', .8, .7); } if (M.st > 1.65 && a.an === 'lift') { a.an = 'hold'; a.t = 0; } if (at(1.8)) say('fallen', { x: a.x, z: a.z, y: 0, face: -1 }); if (Math.random() < dt * 12) addFx('boonmote', a.x - 34 + rnd(-20, 20), a.z + 2, rnd(40, 80), { dur: .7, vx: rnd(-10, 10), vy: rnd(10, 40), col: '110,190,255' }); return M.st > 1.8 + SAY.fallen.dur + .3;
}

// ---- UNLOCKED: everything goes black, and the new fighter somersaults into the middle of the screen. After a challenger has been beaten (then it is back to the map), and after a campaign that has been won
const UN = { u: null, list: [], then: null, t: 0, wait: 0 }, UNT = { jump: .55, fly: 1.05, a: 2, b: 2.7, go: 3.5 };      // seconds: when he jumps, how long he is in the air, when the two lines and the button appear
function showUnlocks(list, then) { UN.list = list; UN.then = then; nextUnlock(); }
function nextUnlock() {
  const u = UN.u = UN.list.shift() || null; $('unlock').classList.toggle('hidden', !u); $('unGo').classList.add('hidden'); if (!u) { showLocks(); UN.then(); return; }
  SAVE.reveal(u.id, u.skin); if (u.skin) { SKINS[u.id] = 1; store.set('skins', JSON.stringify(SKINS)); } UN.t = UN.wait = 0; UN.look = u.id + (u.skin ? '_v' : ''); UN.art = artOf(u.id, u.skin).filter(k => window.ATLAS[k]); ART.get(UN.art); AU.stopMusic();
  const n = B.players[u.id].name; $('unA').textContent = u.skin ? 'You have unlocked a new variant skin for ' + n + '!' : n + ' has joined the fight!'; $('unB').textContent = u.skin ? '' : 'They are now selectable in Campaign and Versus mode'; $('unA').style.opacity = $('unB').style.opacity = 0; if (document.activeElement) document.activeElement.blur(); drawUnlock();
}
function updUnlock(dt) {
  const t0 = UN.t, at = s => t0 < s && UN.t >= s; if (!NET.play && !ART.ready(UN.art) && (UN.wait += dt) < 8) return; UN.t += dt;      // (his pictures may still be on their way. Online both computers have to stay in step, so nobody waits)
  const land = UNT.jump + UNT.fly; if (at(UNT.jump + .3)) AU.sfx('jump', 1.1); if (at(land)) { AU.sfx('slam', 1.3, .6); } if (at(UNT.a)) AU.sfx('win');
  $('unA').style.opacity = clamp((UN.t - UNT.a) / .5, 0, 1); $('unB').style.opacity = clamp((UN.t - UNT.b) / .5, 0, 1); if (NET.play) { if (at(UNT.go + 1.6)) { nextUnlock(); return; } } else if (at(UNT.go)) { $('unGo').classList.remove('hidden'); $('unGo').focus(); }
  drawUnlock();
}
function drawUnlock() {
  const c = $('unPic'), tall = document.body.classList.contains('pt'), w = tall ? 540 : W, x = c.getContext('2d'), sp = SP[UN.look], land = UNT.jump + UNT.fly, u = clamp((UN.t - UNT.jump) / UNT.fly, 0, 1), s = UN.t - land, K = 2, fl = 330; if (c.width !== w) c.width = w;
  x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = '#000'; x.fillRect(0, 0, w, H); x.imageSmoothingEnabled = false; if (UN.t < UNT.jump) return;
  if (s > 0) { const a = clamp(s / .35, 0, 1), g = x.createRadialGradient(0, 0, 0, 0, 0, 170); g.addColorStop(0, `rgba(255,214,140,${.34 * a})`); g.addColorStop(1, 'rgba(255,190,110,0)'); x.save(); x.translate(w / 2, fl); x.scale(1, .22); x.fillStyle = g; x.fillRect(-170, -170, 340, 340); x.restore(); }      // a pool of light where he lands
  const px = Math.round(-130 + (w / 2 + 130) * u), py = Math.round(fl - 4 * 104 * u * (1 - u)), q = (u - .16) / .7;      // he comes in from the left, in an arc, and turns over once
  const [an, f] = u >= 1 ? ['stand', Math.floor(s * 6) % sp.anims.stand.frames] : q < 0 ? ['jump', 1] : q < 1 ? ['flip', Math.min(7, Math.floor(q * 8))] : ['fall', 0], sq = s > 0 && s < .16 ? 1 - .12 * Math.sin(s / .16 * Math.PI) : 1, sh = s > 0 && s < .25 ? Math.round(5 * (1 - s / .25) * Math.sin(s * 90)) : 0;
  const A = sp.anims[an] || sp.anims.stand; ART.blit(x, sp.a, A.f, Math.min(f, A.frames - 1), px - Math.round(sp.ax * K / sq), py + sh - Math.round(sp.ay * K * sq), K / sq, K * sq);
  if (s > 0 && s < .7) { const d = SP.dust, i = Math.min(d.anims.fx.frames - 1, Math.floor(s / .7 * d.anims.fx.frames)); x.globalAlpha = .8 * (1 - s / .7); for (const m of [-1, 1]) { x.setTransform(m, 0, 0, 1, w / 2 + m * (40 + 60 * s), fl + 6); ART.blit(x, d.a, d.anims.fx.f, i, -d.ax * 1.4, -d.ay * 1.4, 1.4, 1.4); } x.globalAlpha = 1; x.setTransform(1, 0, 0, 1, 0, 0); }
}

// ------------------------------------------------------------ update
function updZones(dt) {
  for (const z of zones) {
    ZON = z; if (z.delay > 0) { z.delay -= dt; continue; } z.t -= dt; if (z.go) { AU.sfx('flurry', .9 + z.go * .07); z.go = 0; }
    if (z.air) { const b = z.bx; z.x = P.x + P.face * (b[0] + b[1]) / 2; z.z = P.z; z.y0 = P.y + b[2]; z.y1 = P.y + b[3]; }   // jump attacks travel with the fighter
    for (const e of enemies) {
      if (e.dead || e.spawnT > 0 || z.hit.has(e) || z.y0 != null && (e.y > z.y1 || e.y + e.h < z.y0)) continue;
      if (Math.abs(e.x - z.x) < z.hw + e.w / 2 && Math.abs(e.z - z.z) < z.hd + 6) { z.hit.add(e); if (z.stop) hitStop(z.stop); if (z.push) plough(z.push, e); hurtEnemy(e, z.dmg, { pop: z.pop, charge: z.charge, direct: z.direct, mel: z.mel, near: z.near, kb: z.kb || 170, srcX: P.x, snd: z.snd, col: z.col, push: !!z.push, spike: z.spike, fin: z.stop === 'finisher' ? 1 : z.stop === 'heavy' ? .6 : 0 }); if (z.lift && !(e.rival && z.pop)) launch(e, z.lift); if (z.spike) spike(e); if (z.burn) ignite(e, z.burn); if (z.bless && !e.dead) blessHit(e, z.bless); if (z.shock) shock(e, z.shock); if (z.stun && !e.dead && !e.boss && !e.isBat) e.stun = Math.max(e.stun, z.stun); }
    }
  } ZON = null; zones = zones.filter(z => z.delay > 0 || z.t > 0);
}
const bounced = [], FREE = ['bolt', 'holybolt', 'dart', 'lab'];      // (shots that earn no energy: they were paid for with it, or cost nothing at all)
function updShots(dt) {
  if (hasPerk('ventdoll')) dollCopies(); bounced.length = 0; for (const s of shots) { FLY = s; if (s.wait > 0) { s.wait -= dt; if (s.wait <= 0 && s.hx) { s.x = P.x + s.hx; s.y += P.y - s.hy; } continue; } if (s.ty != null) s.y += (s.ty - s.y) * Math.min(1, 7 * dt); if (s.ox == null) s.ox = s.x;
    if (s.type === 'anchor') { updAnchor(s, dt); continue; } if (s.type === 'sword') { updSword(s, dt); continue; } if (s.type === 'flask') { updFlask(s, dt); continue; }
    if (s.to && !s.to.dead) { const q = s.to, t = Math.max(dt, s.life - .25); s.vx = (q.x - s.x) / t; s.vz = (q.z - s.z) / t; s.vy = (q.y + q.h * .55 - s.y) / t; }
    s.x += s.vx * dt; s.y += s.vy * dt; if (s.vz) s.z += s.vz * dt; s.vy -= s.g * dt; s.life -= dt; s.t = (s.t || 0) + dt; if (s.type === 'drakefire' && Math.random() < dt * 24) addFx('cinder', s.x - sgn(s.vx) * 10, s.z, s.y, { dur: rnd(.2, .4), vx: s.vx * .2, vy: rnd(0, 60) });
    if (s.maxD) { s.dist += Math.hypot(s.vx, s.vy) * dt; if (s.dist >= s.maxD) { s.life = 0; continue; } }   // energy bolts fade out after their max distance
    if (s.type === 'jolt') { updJolt(s); continue; }
    if (s.pierce) {   // Fireball: burns through everything in its path, once per enemy
      for (const e of enemies) {
        if (e.dead || e.spawnT > 0 || s.hit.has(e)) continue;
        if (Math.abs(e.x - s.x) < e.w / 2 + s.hw && Math.abs(e.z - s.z) < s.hd && e.y < s.y + 50) { s.hit.add(e); hurtEnemy(e, s.dmg, { kb: 260, srcX: s.x - sgn(s.vx) * 30, snd: 'emberHit' }); if (s.burn) ignite(e, s.burn); addFx('spark', e.x, e.z, e.h * .55, { dur: .3, scale: 1.4 }); }
      }
      if (Math.random() < dt * 60) addFx('cinder', s.x - sgn(s.vx) * rnd(10, 70), s.z + rnd(-6, 6), s.y + rnd(-22, 22), { dur: rnd(.3, .7), vx: s.vx * .25, vy: rnd(20, 90) }); if (Math.random() < dt * 26) addFx('haze', s.x - sgn(s.vx) * rnd(20, 90), s.z - 1, s.y + rnd(-14, 14), { dur: rnd(.3, .55), r: rnd(16, 34), vx: s.vx * .3 });
      if (s.x < cam.x - 160 || s.x > cam.x + W + 160) s.life = 0; continue;
    }
    if (s.type === 'shuriken' && s.y <= 0) { s.life = 0; if (s.x > cam.x && s.x < cam.x + W) { AU.sfx('kunaiLand', 1.4, .5); addFx('starstuck', s.x, s.z, 0, { dur: 1.1, face: sgn(s.vx) }); } continue; }
    if (s.y <= 0) { s.life = 0; if (s.splash) explode(s.x, s.z, s.splash, s.dmg, s.type === 'grenade' ? 'grenade' : 'fire', true); else if (s.type === 'lab') labBreak(s); else addFx('spark', s.x, s.z, 4, { dur: .15, scale: .5 }); continue; }
    for (const e of enemies) {
      if (e.dead || e.spawnT > 0 || e === s.off || s.past && s.past.has(e)) continue; const lo = e.y - 5, hi = e.y + e.h + 5;
      if (Math.abs(e.x - s.x) < e.w / 2 + 6 && Math.abs(e.z - s.z) < 16 && s.y >= lo && s.y <= hi) { if (s.splash) explode(s.x, s.z, s.splash, s.dmg, s.type === 'grenade' ? 'grenade' : 'fire', true); else if (s.type === 'drakefire') { hurtEnemy(e, s.dmg, { kb: 70, srcX: s.x - sgn(s.vx) * 30, col: '#ffb060', snd: 'burn' }); ignite(e, 1, 0, 'drake'); for (let k = 0; k < 6; k++) addFx('cinder', s.x, s.z + 1, s.y, { dur: rnd(.25, .5), vx: rnd(-90, 90), vy: rnd(0, 150) }); } else { hurtEnemy(e, s.dmg, { charge: !FREE.includes(s.type) && !s.vent, direct: true, kb: s.type === 'dart' ? 20 : s.kb || 110, srcX: s.x - sgn(s.vx) * 30, noSpark: s.type === 'bolt' || s.type === 'holybolt', by: s.type, snd: { quarrel: 'thunk', bullet: 'pock', bolt: 'fizz', shuriken: 'starHit', vbat: 'nip', holybolt: 'holyhit', dart: 'dartHit', lab: 'labHit' }[s.type] }); if (s.type === 'lab') { labBreak(s); if (sk('contaminated') && !s.vent && Math.random() < skN('contaminated', 'chance')) { const k = pick(['flame', 'poison', 'freeze', 'shock']); flaskDoes(e, k); addFx('flaskfx', s.x, s.z + 1, 0, { an: k, dur: .6, scale: .5, face: P.face }); } } if (s.pois && !(e.rival && e.q.act && e.q.act.type === 'block' && e.q.act.hitT > .15)) poison(e, s.pois); if (s.type === 'holybolt') addFx('holyburst', s.x + sgn(s.vx) * 6, s.z + 1, s.y, { dur: .24, scale: .24 }); if (s.type === 'vbat') spill(s.x, s.z, s.y, 9); if (s.type === 'bolt') boltHit(s); if (s.silver && !s.off || s.bn > 0) bounced.push([s, e]); if (s.type === 'bullet') demolish(s); if (s.type === 'quarrel' && !s.blown && sk('explobolts')) { s.blown = true; explode(s.x, s.z, skN('explobolts', 'radius'), s.dmg * skN('explobolts', 'dmg'), 'bolt', true); } if (s.type === 'holybolt') anoint(e); if (s.thru > 0) { s.thru--; (s.past = s.past || new Set()).add(e); break; } } if (!s.splash && s.type === 'fireball_big') addFx('spark', e.x, e.z, e.h * .55, { dur: .3, scale: 1.4 }); s.life = 0; break; }
    }
    if (s.x < cam.x - 120 || s.x > cam.x + W + 120) s.life = 0;
  } FLY = null; for (const [s, e] of bounced) (s.bn > 0 ? skip : glanceOff)(s, e); shots = shots.filter(s => s.life > 0);
}
function reflect(s) {      // Mirror Charm: it flies back the way it came, and now it is the Frighters it hits
  P.mirT = G.clock; ding(s.x, s.z, s.y); Object.assign(s, { risen: true, mirrored: true, by: P, owner: { blow: s.dmg * PN().mirror.mult, hurtCol: '#dfe8ff', x: P.x, face: P.face, d: {} }, vx: -s.vx, vz: -(s.vz || 0), home: 0, t: 0, life: Math.max(s.life, 1.4), x: P.x + P.face * 34 });
}
function updEshots(dt) {
  for (const s of eshots) {
    if (!s.risen && updSwampShot(s, dt)) continue; if (s.kind === 'cleaver') { updCleaver(s, dt); continue; } if (s.kind === 'boulder') { updBoulder(s, dt); continue; } if (s.kind === 'crock') { updCrock(s, dt); continue; } if (s.kind === 'scythe') { updScythe(s, dt); continue; } if (s.kind === 'jackbomb') { updBomb(s, dt); continue; } if ((s.kind === 'angelarrow' || s.kind === 'ink') && s.y <= 1) { s.life = 0; addFx('spark', s.x, s.z, 2, { dur: .15, scale: .5 }); continue; }
    if (s.home) {      // homing energy ball: steers at the player's chest for `home` seconds, then drifts on and fades (harmless while fading)
      const q = !duo() ? P : s.tg && !s.tg.out ? s.tg : s.tg = someUp(); if (s.t < s.home) { const w = Math.atan2(q.z - s.z, q.x - s.x), c = Math.atan2(s.vz, s.vx), d = Math.atan2(Math.sin(w - c), Math.cos(w - c)), n = c + clamp(d, -s.turn * dt, s.turn * dt); s.vx = Math.cos(n) * s.sp; s.vz = Math.sin(n) * s.sp; s.y += (Math.max(30, q.y + 38) - s.y) * Math.min(1, 3 * dt); }
      if (Math.random() < 20 * dt) addFx('mote', s.x, s.z, s.y + rnd(-6, 6), { dur: .35 });
    }
    if (s.kind === 'cosmic' && s.t > .2) s.vy = 0; if (s.kind === 'godbolt') { s.y = s.y0 + (36 - s.y0) * Math.min(1, s.t / .16); }
    s.x += s.vx * dt; s.z += s.vz * dt; s.y += s.vy * dt; s.vy -= s.g * dt; s.life -= dt; s.t += dt;
    if (s.g > 0 && s.y <= 0) { s.life = 0; if (s.kind === 'rock') AU.sfx('rockHit'); if (s.kind === 'bigbone') { AU.sfx('bones'); AU.sfx('rockHit'); cam.shake = Math.max(cam.shake, 5); addFx('dropbone', s.x, s.z, 0, { dur: .8, vx: s.vx * .3, face: sgn(s.vx) }); for (let k = 0; k < 4; k++) addFx('dust', s.x + rnd(-24, 24), s.z + 3, 0, { dur: rnd(.4, .7), scale: rnd(.4, .7), face: k % 2 ? 1 : -1 }); } addFx('spark', s.x, s.z, 4, { dur: .15, scale: .5 }); continue; }
    if (s.risen) { as(s.by || P, () => risenShot(s)); if (s.x < cam.x - 160 || s.x > cam.x + W + 160) s.life = 0; continue; }
    eachUp(() => { if (s.life > 0 && P.state !== 'down' && P.inv <= 0 && !(gone(P) && !(s.owner && s.owner.boss)) && Math.abs(P.x - s.x) < P.w * .45 + (s.kind === 'godbolt' ? 34 : s.wide || 0) && Math.abs(P.z - s.z) < (s.kind === 'godbolt' ? 17 : 14) && !(s.home && s.t > s.home) && s.y >= P.y - 4 && s.y <= P.y + P.h) {
      if (hasPerk('mirror') && s.vx * P.face < 0 && s.kind !== 'tongue' && s.kind !== 'bandage' && Math.random() < PN().mirror.chance) { reflect(s); return; }
      s.life = 0; addFx('spark', s.x, s.z, s.y, { dur: .2 }); const sx = s.x - sgn(s.vx || 1) * 34, kept = guarding(sx); hurtPlayer(s.dmg, sx, s.owner, s.kind === 'jknife');
      if (!kept && P.evT !== G.clock && (s.kind === 'bandage' || s.kind === 'tongue') && s.owner && !s.owner.dead) { P.pull = { e: s.owner, t: 0, dur: s.a.pullTime, speed: s.a.pullSpeed, tongue: s.kind === 'tongue' }; AU.sfx('grab'); }
      if (s.kind === 'ink') { AU.sfx('squelch', .9, .8); for (let k = 0; k < 14; k++) addFx('rind', s.x, s.z + 2, s.y, { dur: rnd(.4, .8), vx: rnd(-140, 140), vy: rnd(0, 200), s: rnd(2, 5), col: k % 3 ? '#12121c' : '#34344a' }); if (!kept && P.evT !== G.clock && P.hp > 0) afflict({ slow: s.owner && s.owner.d.arrow ? s.owner.d.arrow.slow : .75, slowT: s.owner && s.owner.d.arrow ? s.owner.d.arrow.slowT : 2, col: 'ink' }); }
      if (s.kind === 'webball') { if (!kept && P.evT !== G.clock) P.webT = 1; AU.sfx('squelch', 1.3, .8); }
    } });
    if (s.x < cam.x - 160 || s.x > cam.x + W + 160 || s.z < ZMIN - 60 || s.z > ZMAX + 60) s.life = 0;
  } eshots = eshots.filter(s => s.life > 0);
}
// THE DOGS. Each has a place of its own near its master and strolls about there. An enemy that comes close to him is chased and bitten again and again until it is dead, or until the master has gone too far away: then the dog runs after him
const HEEL = [[-60, 12], [64, -14], [-104, -20], [108, 18], [-34, -36], [38, 36], [-146, 12], [150, -10]], dogPrey = e => e && !e.dead && !(e.spawnT > 0) && !e.air && !e.cut && e.y <= B.dogs.biteHeight && e.state !== 'latch' && e.x > cam.x - 30 && e.x < cam.x + W + 30;
const dogN = () => P.c.wolf || B.dogs;
const packK = () => (1 + skN('wolf', 'bite')) * (isWW() && sk('alpha') ? skN('alpha', 'bite') : 1);
function dogBite(d, e, k, pet) { d.biteT = 0; d.bface = sgn(e.x - d.x) || d.face; d.face = d.bface; hurtEnemy(e, dogN().damageFactor * P.c.melee.damage * might() * packK() * k * (d.gh ? skN('endlesspack', 'petBite') || 1 : 1), { kb: 110, srcX: d.x, snd: 'petBite', pet }); if (e.dead && !e.boss && !e.isBat && sk('endlesspack')) ghostWolf(e); }
function updDogs(dt) {
  const D = dogN(); for (const d of dogs) if (d.gh && (d.gh -= dt) <= 0) { d.gone = true; addFx('poof', d.x, d.z, 6, { dur: .5, scale: PX * .4 }); } if (dogs.some(d => d.gone)) dogs = dogs.filter(d => !d.gone);
  dogs.forEach((d, i) => {
    d.t += dt; d.hold -= dt; d.look -= dt; if (d.biteT != null) d.biteT += dt; const cc = P.c.command, x0 = d.x, z0 = d.z;
    if (d.cmd) {   // Jaggy's Command: leap to the target and bite. If it dies on the way, jump at the next closest enemy
      d.cmd.t += dt; if (!d.cmd.e || d.cmd.e.dead || d.cmd.e.spawnT > 0) d.cmd.e = cmdTarget(); if (!d.cmd.e || d.cmd.t > cc.timeout) d.cmd = null;
    }
    if (d.cmd) {
      const e = d.cmd.e, side = i % 2 ? 1 : -1, tx = e.x + side * (e.w * .5 + 12), tz = e.z + ((i % 3) - 1) * 7, dx = tx - d.x, dz = tz - d.z, dist = Math.hypot(dx, dz), step = cc.leapSpeed * dt; d.face = sgn(e.x - d.x) || d.face;
      if (dist <= step) { d.x = tx; d.z = tz; d.y = e.y; d.cmd = null; d.foe = e; d.hold = D.biteEvery; dogBite(d, e, cc.damageMult); }
      else { d.x += dx / dist * step; d.z += dz / dist * step; const q = clamp(1 - dist / d.cmd.d0, 0, 1); d.y = Math.sin(q * Math.PI) * Math.min(60, d.cmd.d0 * .25) + q * e.y; }   // on Command they leap high enough to catch flyers
      d.v = cc.leapSpeed; return;
    }
    d.y = Math.max(0, (d.y || 0) - 420 * dt); const far = Math.hypot(P.x - d.x, (P.z - d.z) * 1.2), go = (tx, tz, v) => { const dx = tx - d.x, dz = tz - d.z, L = Math.hypot(dx, dz); d.sp = clamp(v, (d.sp || 0) - 1500 * dt, (d.sp || 0) + 1500 * dt); if (L < .01) return; const k = Math.min(1, d.sp * dt / L); d.x += dx * k; d.z = clamp(d.z + dz * k, ZMIN, ZMAX); };
    if (far > D.leash) { d.back = true; d.foe = null; } else if (d.back && far < 130) d.back = false;
    if (!d.back) {
      if (d.foe && !dogPrey(d.foe)) d.foe = null;
      if (!d.foe && d.look <= 0 && P.hp > 0) { d.look = .2; let bd = 1e9; for (const e of enemies) { if (!dogPrey(e) || Math.abs(e.x - P.x) > D.guard || Math.abs(e.z - P.z) > D.guard * .5) continue; const q = Math.hypot(e.x - d.x, e.z - d.z) + 130 * dogs.filter(o => o !== d && o.foe === e).length; if (q < bd) { bd = q; d.foe = e; } } }      // they share the enemies out between them
    }
    const e = d.foe, was = Math.hypot(P.x - (d.px == null ? P.x : d.px), P.z - (d.pz == null ? P.z : d.pz)) / Math.max(dt, .001); d.px = P.x; d.pz = P.z; d.pv = (d.pv || 0) + (Math.min(was, 900) - (d.pv || 0)) * Math.min(1, 12 * dt);      // pv = how fast the fighter himself is going: at heel they keep pace with him instead of falling behind and catching up
    if (e) {
      const mates = dogs.filter(o => o.foe === e), k = mates.indexOf(d), s = mates.length > 1 ? k % 2 ? 1 : -1 : sgn(d.x - e.x) || -d.face, gap = e.w * .5 + 14, ready = d.hold < .22, tx = e.x + s * (gap + (ready ? 0 : 26)), tz = e.z + (k >> 1) * 12 - (mates.length > 2 ? 6 : 0);
      go(tx, tz, D.run * (ready ? 1 : .55)); if (!(d.biteT < .3)) d.face = sgn(e.x - d.x) || d.face;
      if (d.hold <= 0 && Math.abs(d.x - e.x) < gap + 12 && Math.abs(d.z - e.z) < 24) { d.hold = D.biteEvery * rnd(.88, 1.12); dogBite(d, e, 1, true); }
    } else {      // at heel: his own spot, with a few steps this way and that while nothing happens
      d.wt -= dt; if (d.wt <= 0) { d.wt = rnd(1.3, 3.4); d.wx = rnd(-24, 24); d.wz = rnd(-12, 12); }
      const h = HEEL[i % HEEL.length], mv = P.moving || P.act && P.act.type === 'dash', ease = (v, to) => v == null ? to : v + clamp(to - v, -70 * dt, 70 * dt), rim = 16 + (i >> 1) * 20;      // (at the edge of the screen each has a place of his own, too)
      d.ox = ease(d.ox, mv ? -P.face * 24 : d.wx); d.oz = ease(d.oz, mv ? 0 : d.wz);      // his spot shifts slowly, never in one jump
      const tx = clamp(P.x + h[0] + d.ox, cam.x + rim, cam.x + W - rim), tz = clamp(P.z + h[1] + d.oz, ZMIN, ZMAX), L = Math.hypot(tx - d.x, tz - d.z);
      if (L > 20 || mv && d.pv > 40) d.trot = true; else if (L < 3 && !mv) d.trot = false; if (d.trot) go(tx, tz, Math.max(D.stroll, d.pv + L * 3.2)); else d.sp = 0;
      d.fv = (d.fv || 0) + ((d.x - x0) / Math.max(dt, .001) - (d.fv || 0)) * Math.min(1, 12 * dt); if (Math.abs(d.fv) > 24) d.face = d.fv > 0 ? 1 : -1; else if (!d.trot && d.wt < .1) d.face = P.face;
    }
    for (const o of dogs) if (o !== d && Math.abs(o.x - d.x) < 40 && Math.abs(o.z - d.z) < 12 && !o.cmd) { d.x += (sgn(d.x - o.x) || (i % 2 ? 1 : -1)) * 70 * dt; d.z = clamp(d.z + (sgn(d.z - o.z) || (i % 2 ? 1 : -1)) * 40 * dt, ZMIN, ZMAX); }      // never one inside the other
    d.v += (Math.hypot(d.x - x0, d.z - z0) / Math.max(dt, .001) - d.v) * Math.min(1, 14 * dt); d.gait = d.v > (d.gait === 'run' ? 125 : 185) ? 'run' : d.v > (d.gait ? 10 : 22) ? 'walk' : '';      // (he changes from walking to running only once, not back and forth at the limit)
    d.legs = (d.legs || 0) + dt * (d.gait === 'run' ? clamp(d.v / 300, .75, 1.5) : d.gait ? clamp(d.v / 85, .8, 1.7) : 1);
  });
}
function rollDrops(e) {
  const D = G0.drops, xs = clamp(e.x, cam.x + 30, cam.x + W - 30); let off = 0;
  if (Math.random() < D.heartChance * DF().hearts) { drops.push({ kind: 'heart', x: xs, z: e.z, t: 0, life: D.lifetime }); off = 18; }
  if (Math.random() < D.ammoChance) drops.push({ kind: (P.c || players[0].c).ammoDrop || 'ammo', x: xs + off, z: e.z, t: 0, life: D.lifetime });
}
function updDrops(dt) {
  for (const d of drops) d.t += dt; if (G.state !== 'dying') eachUp(grabDrops); drops = drops.filter(d => d.t < d.life);
}
function grabDrops() {      // whoever gets there first has it
  if (P.state === 'down') return;
  for (const d of drops) {
    if (d.t < d.life && Math.abs(P.x - d.x) < 28 && Math.abs(P.z - d.z) < 24) {
      if (d.kind === 'heart' && P.hp < P.maxHp - .01) { heal(P.maxHp * G0.drops.heartHeal); d.t = 1e9; AU.sfx('heal'); }
      else if (d.kind === 'mana' && P.power < P.powerMax - .01) {   // energy crystal: a slice of the Energy bar
        const g = G0.drops.manaGain; gain(g, true); d.t = 1e9; AU.sfx('pickup');
        addText(P.x, P.z, 84, '+' + g + ' energy', '#8fd0ff'); addFx('spark', P.x, P.z, 40, { dur: .3 });
      }
      else if (d.kind === 'ammo' && P.ammo < P.ammoMax) { const n = Math.min(P.c.ammoBag, P.ammoMax - P.ammo); P.ammo += n; d.t = 1e9; AU.sfx('pickup'); addText(P.x, P.z, 84, '+' + n + (P.id === 'juno' ? ' shuriken' : P.id === 'john' ? n > 1 ? ' bolts' : ' bolt' : n > 1 ? ' bullets' : ' bullet'), '#ffd24a'); }
    }
  }
}
function updFx(dt) {
  for (const f of fx) { if (f.delay > 0) { f.delay -= dt; continue; } f.t += dt; } fx = fx.filter(f => f.delay > 0 || f.t < f.dur);
}
const updPlayers = (dt, canAct) => each(() => tinted(() => { updPlayer(dt, canAct); if (P.root) updRoot(dt); }));
function updWorld(dt) {
  if (P.hp > 0 && G.state !== 'dying' || duo()) for (const e of enemies) { if (e.slowT > 0) e.slowT -= dt; if (e.iceT > 0) e.iceT -= dt; if (e.frzT > 0) e.frzT -= dt; }
  for (const e of enemies) if (e.ouch >= 0) e.ouch += dt;      // (how long ago the last blow was, for his pictures)
  each(() => spawnHue(firePal(P), () => updPerks(dt)));
  if (duo()) enemies.forEach(e => as(e.dead || e.spawnT > 0 ? P : seek(e, dt), () => gone(P) && !e.boss ? updBlind(e, dt) : lured(e, dt)));
  else { const un = gone(P); enemies.forEach(e => un && !e.boss ? updBlind(e, dt) : lured(e, dt)); }
  enemies = enemies.filter(e => !(e.dead && e.deadT > deadLife(e)));
  each(() => tinted(() => { updAllies(dt); if (angels.length) updAngels(dt); if (vbats.length) updVBats(dt); if (motes.length || P.sipped > 0) updMotes(dt); updDogs(dt); updZones(dt); updAoes(dt); }));
  updBodies(dt); for (const x of enemies) { spawnHue(firePal(x.fireBy), () => updFire(x, dt)); if (x.pois) updPoison(x, dt); if (x.bld) updBleed(x, dt); if (x.tox) updTox(x, dt); if (x.iceT > 0 && x.iceBy) updIce(x, dt); } FAR = true; updHazards(dt); FAR = false; each(() => tinted(() => updShots(dt))); FAR = true; updEshots(dt); FAR = false; updDrops(dt); updFx(dt); pinWorms();
}
// Hit-stop: the whole fight freezes for a few hundredths of a second when a heavy blow lands. Button taps during the freeze are kept.
function hitStop(kind, light) { const H = G0.hitStop, t = (light || H[kind] || 0) * H.scale; if (t > 0 && G.clock >= (G.stopReady || 0)) { G.stop = Math.max(G.stop || 0, t); if (!light) G.stopReady = G.clock + H.gap; } }      // (light = seconds, for an ordinary blow in Versus: it never stands in the way of a heavy one)
function update(dt) {
  if (UN.u) { updUnlock(dt); return; }
  if (G.state === 'title' || G.state === 'over' || G.paused || G.tmenu) return;
  if (G.stop > 0) { G.stop -= dt; return; }
  if (!['reward', 'stagecard', 'map'].includes(G.state)) G.clock += dt; if (G.white > 0) G.white -= dt;
  G.fadeA = Math.max(0, (G.fadeA || 0) - dt);
  if (G.banner) { G.banner.t += dt; if (G.banner.t > G.banner.dur) G.banner = null; }
  if (G.dev) stats.dev = true; cam.shake = Math.max(0, cam.shake - 30 * dt); G.flash = Math.max(0, G.flash - dt);
  switch (G.state) {
    case 'intro': updPlayers(dt, true); updWorld(dt); G.t += dt; if (G.t > 1.8) startRound(); break;
    case 'entrance': updEntrance(dt); break;
    case 'stagecard':
      G.t += dt;
      if (G.t < 1) { updPlayers(dt, false); updWorld(dt); }
      else if (!G.cardSet) { G.cardSet = true; stageIdx = G.nextStage; resetStage(); each(() => { P.boon = P.boonNext || null; P.boonNext = null; if (P.fullNext) { P.power = P.powerMax; P.ready = P.power >= costOf(ULT) - .001; P.fullNext = false; } }); }
      if (G.t >= 3.3 && !NET.play && !ART.ready(stageArt(stageIdx).concat(...players.map(q => artOf(q.id, q.skin))))) G.t = 3.3;      // the name card stays up until the stage has arrived
      if (G.t >= 3.8) enterIntro();
      break;
    case 'fight': {
      if (G.vs) { updVersus(dt); break; }
      if (G.test) { updPlayers(dt, true); updTest(dt); updWorld(dt); break; }   // test room: no waves, no rewards
      updPlayers(dt, true); updSpawner(dt); updWorld(dt);
      const left = enemies.filter(e => !e.dead && !e.isBat).length;
      if (R.spawned >= R.quota && (!R.boss || R.bossSpawned) && left === 0) {
        R.clearT += dt; if (R.clearT > (R.boss ? lastStage() ? 3.4 : 2.3 : 1.2)) { eshots.length = 0; if (R.boss && lastStage() && !G.meet) { stats.stages++; finish(true); } else openReward(R.boss ? G.meet ? 'gift' : 'major' : 'minor'); }   // (no perk after the last stage)
      }
      break;
    }
    case 'advance': {
      updPlayers(dt, true); updWorld(dt); const target = round * LOCK, up = standing(), want = (up.length ? up.reduce((v, q) => v + q.x, 0) / up.length : P.x) - 380;      // two players: the picture follows the middle between them, and its edge takes whoever stays behind along
      if (want > cam.x) cam.x = Math.min(target, want); if (cam.x >= target - .5) { cam.x = target; startRound(); } break;
    }
    case 'dying': updPlayers(dt, false); updWorld(dt); G.t += dt; if (G.t > 1.8) finish(false); break;
    case 'reward': break;
    case 'map': updMap(dt); break;
    case 'meet': updMeet(dt); break;
  }
}

// ------------------------------------------------------------ drawing
const vig = document.createElement('canvas'); vig.width = W; vig.height = H;
(function () { const c = vig.getContext('2d'), g = c.createRadialGradient(W / 2, H / 2, 200, W / 2, H / 2, 620); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,.62)'); c.fillStyle = g; c.fillRect(0, 0, W, H); })();
let bgT = 0;   // animation clock for the backgrounds (keeps running on the menus, freezes on pause)
function drawBG() {
  ctx.fillStyle = '#0b0810'; ctx.fillRect(0, 0, W, H); window.BGFX.scene(ctx, stageIdx, cam, bgT);   // sky, distance, scenery, floor and everything that moves in them (js/bgfx.js)
}
function shadow(x, z, r) { ctx.fillStyle = 'rgba(0,0,0,.38)'; ctx.beginPath(); ctx.ellipse(x - cam.x, z, r, r * .28, 0, 0, 7); ctx.fill(); }
function shineDraw() {      // Jane's, John's and Jerome's specials: the raised weapon catches the light. On John's sword it runs up the blade to the point; Jerome's open book pours it out from behind the pages
  const a = P.act, u = a.t / a.dur, jh = P.id === 'john', je = P.id === 'jerome', u0 = jh ? .25 : je ? .22 : .2, u1 = jh ? .76 : je ? .78 : .86; if (u <= u0 || u >= u1) return;
  const x = P.x - cam.x + P.face * (je ? 35 : 28), y = P.z - P.y - (jh ? 92 + 50 * Math.min(1, (u - u0) / .14) : je ? 92 : 130), k = Math.min(1, (u - u0) / .1) * Math.min(1, (u1 - u) / .08), L = je ? 150 : 96;
  ctx.save(); ctx.globalAlpha = .34 * k; ctx.fillStyle = '#ffe27a'; for (let q = 0; q < 8; q++) { const t = q / 8 * Math.PI * 2 + G.clock * .9, w = q % 2 ? .07 : .12; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(t - w) * L * k, y + Math.sin(t - w) * L * k); ctx.lineTo(x + Math.cos(t + w) * L * k, y + Math.sin(t + w) * L * k); ctx.fill(); } ctx.restore();
  if (jh || je) { if (jh) glow(x, P.z - P.y - 116, 60 * k, '255,206,64', .42); if (a.t - (a.sp || 0) > .05) { a.sp = a.t; if (je) addFx('cross', P.x + P.face * 35 + rnd(-20, 20), P.z + 1, rnd(96, 116), { dur: rnd(.5, .8), s: rnd(0, 1) < .3 ? 3 : 2 }); else addFx('glint', P.x + P.face * 28 + rnd(-10, 10), P.z + 1, rnd(90, 150), { dur: rnd(.3, .5), vx: rnd(-70, 70), vy: rnd(10, 90) }); } }
  glow(x, y, (je ? 58 : 46) * k, '255,220,120', .5); if (!je) drawSpr('shine', 'fx', loopFx('shine', a.t), x, y, false, { scale: PX * (.4 + .55 * k) });
}
// VAMPIRIC PRESENCE: a red glow that follows his outline and beats like a heart, with drops of blood drifting up out of it
function vampAura(me_, an, fi, rot) {
  const t = G.clock, b = Math.pow(.5 + .5 * Math.sin(t * 5.2), 2), x = P.x - cam.x, y = P.z - P.y, d = P.state === 'down' ? .5 : 1; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(P.x - cam.x, P.z, 54 + 8 * b, 15 + 2 * b, '210,10,30', .34); lightPool(x, y - P.h * .5 * d, P.h * .52, P.h * .68 * d, '200,8,34', .26 + .1 * b); ctx.restore();
  for (const [r, col, al] of [[6 + 2 * b, 'rgba(150,6,26,1)', .30], [3, 'rgba(255,40,60,1)', .5]]) for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4 + .2; drawSpr(me_, an, fi, x + Math.cos(a) * r, y + Math.sin(a) * r, P.face < 0, { tint: col, alpha: al * (.72 + .28 * b), rot }); }
  for (let k = 0; k < 12; k++) { const u = (t * (.38 + k % 3 * .09) + k * .377) % 1, X = x + Math.sin(k * 2.4 + t * 1.3) * (30 + 8 * u), Y = y - 6 - u * (P.h * d + 26), s = k % 3 ? 3 : 4; ctx.fillStyle = `rgba(${k % 2 ? '255,56,72' : '176,10,34'},${.85 * Math.sin(u * Math.PI)})`; ctx.fillRect(Math.round(X), Math.round(Y), s, s + (k % 2)); }
}
// ICY TOUCH: where his hands are in this very frame (measured on the 3D models, sprites/layouts.js `hands`): [[x, y] of the far hand, [x, y] of the near one] on the screen
function handsOf(me_, an, fi, rot) {
  const S_ = SP[me_], L = S_.hands && S_.hands[an]; fi = Math.floor(fi); if (!L || L.length < fi * 4 + 4) return null; const c = Math.cos(rot || 0), s = Math.sin(rot || 0); return [0, 2].map(k => { const x = L[fi * 4 + k] * P.face, y = -L[fi * 4 + k + 1]; return [P.x - cam.x + x * c - y * s, P.z - P.y + x * s + y * c]; });
}
function frostHand(q, k, front) {      // cold light round one hand, ice crystals turning about it, breath sinking down from it
  const t = G.clock + k * 1.7, [x, y] = q, b = .5 + .5 * Math.sin(t * 4); ctx.save();
  if (!front) { ctx.globalCompositeOperation = 'lighter'; lightPool(x, y, 25 + 3 * b, 25 + 3 * b, '70,160,255', .55); lightPool(x, y, 13, 13, '190,236,255', .5); ctx.restore(); return; }
  ctx.globalCompositeOperation = 'lighter'; lightPool(x, y, 15 + 2 * b, 15 + 2 * b, '110,196,255', .42); ctx.globalCompositeOperation = 'source-over';
  for (let i = 0; i < 4; i++) { const a = t * 2.1 + i * Math.PI / 2, X = Math.round(x + Math.cos(a) * 13), Y = Math.round(y + Math.sin(a) * 9), s = i % 2 ? 2 : 3; ctx.fillStyle = '#8fd4ff'; ctx.fillRect(X - s, Y - 1, s * 2 + 1, 2); ctx.fillRect(X - 1, Y - s, 2, s * 2 + 1); ctx.fillStyle = '#ffffff'; ctx.fillRect(X - 1, Y - 1, 2, 2); }
  for (let i = 0; i < 7; i++) { const u = (t * .8 + i / 7) % 1; ctx.fillStyle = `rgba(${i % 2 ? '224,246,255' : '130,206,255'},${.8 * (1 - u)})`; ctx.fillRect(Math.round(x + Math.sin(i * 2.7 + t * 2) * (5 + 7 * u)), Math.round(y + 3 + u * 22), i % 3 ? 2 : 3, i % 3 ? 2 : 3); } ctx.restore();
}
function weaponOf(me_, an, fi) {      // both ends of his staff (or spell sword) in this very frame, measured like the hands: [[x, y], [x, y]] on the screen
  const L = SP[me_].weapon && SP[me_].weapon[an]; fi = Math.floor(fi); if (!L || L.length < fi * 4 + 4) return null; return [0, 2].map(k => [P.x - cam.x + L[fi * 4 + k] * P.face, P.z - P.y - L[fi * 4 + k + 1]]);
}
function mageAura(q, front) {      // BATTLE MAGE: his weapon is charged. Light all along it, sparks winding round it; in the last second and a half it flickers
  const t = G.clock, [[x0, y0], [x1, y1]] = q, col = P.skin ? '190,90,255' : '70,150,255', k = P.mageT < 1.5 ? .45 + .55 * (Math.floor(t * 9) % 2) : 1, b = .5 + .5 * Math.sin(t * 7), L = Math.hypot(x1 - x0, y1 - y0) || 1, nx = -(y1 - y0) / L, ny = (x1 - x0) / L; ctx.save();
  if (!front) { ctx.globalCompositeOperation = 'lighter'; for (let i = 0; i <= 7; i++) { const u = i / 7, r = 13 + 7 * u + 2 * b; lightPool(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r, r, col, (.34 + .2 * u) * k); } lightPool(x1, y1, 32 + 5 * b, 32 + 5 * b, col, .6 * k); ctx.restore(); return; }
  for (let i = 0; i < 16; i++) { const u = (i / 16 + t * .55) % 1, a = u * 15 + t * 5 + (i % 2) * Math.PI, w = Math.sin(a) * (6 + 3 * u); if (Math.cos(a) < -.2) continue; const X = x0 + (x1 - x0) * u + nx * w, Y = y0 + (y1 - y0) * u + ny * w; if (Math.hypot(X - P.x + cam.x, Y - P.z + P.y + P.h * .82) < 20) continue; const s = i % 3 ? 2 : 3; ctx.globalAlpha = k * .95; ctx.fillStyle = i % 3 ? P.skin ? '#d79aff' : '#8fd0ff' : '#ffffff'; ctx.fillRect(Math.round(X) - 1, Math.round(Y) - 1, s, s); } ctx.restore();      // (never across his face)
}
function timeBar(u, up, col) { bar(Math.round(P.x - cam.x) - 22, Math.round(P.z - P.y - up), 44, 4, u, col); }      // how long something still lasts, above his head
function goldSpiral(q, k, front) {      // HANDS OF THE WOLF (`agility`): two golden arms of a spiral turning round each hand, wider on the outside
  const [x, y] = q, t = G.clock * (k ? -9 : 9) + k * 2, near = Math.hypot(x - P.x + cam.x, y - P.z + P.y + P.h * .82) < 30, z = near ? .55 : 1; ctx.save();      // (a hand right before his face: small and faint)
  if (!front) { ctx.globalCompositeOperation = 'lighter'; lightPool(x, y, 22 * z, 20 * z, '255,190,50', .42 * z); ctx.restore(); return; }
  for (let arm = 0; arm < 2; arm++) for (let i = 0; i < 15; i++) { const u = i / 14, a = t + arm * Math.PI + (k ? -1 : 1) * u * 4.2, R_ = (4 + 14 * u) * z, s_ = u < .3 ? 2 : u < .85 ? 3 : 2; ctx.globalAlpha = (.95 - .5 * u) * z; ctx.fillStyle = u < .35 ? '#fff6cc' : u < .7 ? '#ffd54a' : '#e09a22'; ctx.fillRect(Math.round(x + Math.cos(a) * R_) - 1, Math.round(y + Math.sin(a) * R_ * .8) - 1, s_, s_); } ctx.restore();
}
function aimGlow() {      // the head of the staff gathers light: motes run in, the glow beats, the floor lights up
  const t = P.act.t, k = Math.min(1, t / .2), x = P.x - cam.x + P.face * 53, y = P.z - P.y - 111, b = .5 + .5 * Math.sin(t * 12); ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(P.x - cam.x, P.z, 90 * k, 26 * k, '90,140,255', .35); glow(x, y, (34 + 10 * b) * k, '90,150,255', .5); glow(x, y, (16 + 5 * b) * k, '210,235,255', .7);
  for (let i = 0; i < 14; i++) { const u = (t * 1.5 + i / 14) % 1, a = i * 2.4 + t * 2, r = 58 * (1 - u); ctx.fillStyle = `rgba(${i % 3 ? '150,200,255' : '255,255,255'},${.85 * u * k})`; ctx.fillRect(Math.round(x + Math.cos(a) * r) - 1, Math.round(y + Math.sin(a) * r) - 1, 3, 3); }
  for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + Math.PI / 4 * b, L = (22 + 12 * b) * k; ctx.fillStyle = 'rgba(220,240,255,.7)'; for (let q = 5; q < L; q += 3) ctx.fillRect(Math.round(x + Math.cos(a) * q) - 1, Math.round(y + Math.sin(a) * q) - 1, 2, 2); } ctx.restore();
}
function comboFrame(a, sp, A) {      // which picture of which row a Special attack is showing
  const t = a.t, c = a.spell ? P.c.spells.beam : P.c[a.k], own = { swordthrow: 'srange', tornado: 'gale', ravage: 'srange', holybeam: 'srange', dart: 'srange', polekick: 'smelee', firespin: 'smelee', burst: 'smelee', zap: 'smelee', anchorswing: 'smelee', strike: 'smelee', joltbeam: 'srange', bang: 'smelee', flask: 'srange', lashes: 'smelee', lasso: 'srange' }[a.mv], an = A(own || 'combo'), n = sp.anims[an].frames, even = Math.min(n - 1, Math.floor(t / a.dur * n));
  if (a.mv === 'anchorswing') { const u = swingU(a, c, 0); return [an, u < 0 ? t / a.dur < .1 ? 0 : 1 : u < 1 ? 2 + Math.min(3, Math.floor(u * 4)) : u < 1.25 ? 6 : 7]; }
  if (a.mv === 'strike') { const h = a.dur * c.hitAt; return [an, t < h * .22 ? 0 : t < h * .5 ? 1 : t < h ? 2 : t < h + .16 ? 3 + Math.floor(t * 16) % 2 : t < h + .28 ? 5 : 6]; }
  if (a.mv === 'joltbeam') { const h = a.dur * c.hitAt; return [an, t < h * .4 ? 0 : t < h * .8 ? 1 : t < h ? 2 : t < h + c.time ? 3 + Math.floor(t * 16) % 3 : 6]; }
  if (a.mv === 'swordthrow') { const h = a.dur * c.fireAt; return [an, t < h * .3 ? 0 : t < h * .65 ? 1 : t < h ? 2 : Math.min(n - 1, 3 + Math.floor((t - h) / (a.dur - h) * 4))]; }
  if (a.mv === 'whirl') return [an, Math.floor(t / a.dur * c.spins * (n - 1)) % (n - 1)];
  if (a.mv === 'bang') { const u = t - c.hitAt; return [an, u < 0 ? Math.min(2, Math.floor(t / c.hitAt * 3)) : u < .1 ? 3 : u < .42 ? 4 + Math.floor((u - .1) / .107) : u < .74 ? 7 + Math.floor((u - .42) / .107) : u < .84 ? 10 : 11]; }
  if (a.mv === 'lashes') { const u = (t / a.dur - c.from) / (c.to - c.from); return [an, u < 0 ? 0 : u >= 1 ? 11 : 1 + Math.floor(u * 10)]; }
  if (a.mv === 'lasso') return [an, a.ph === 'out' ? a.pt < .06 ? 5 : 6 : a.ph === 'reel' ? a.pt < .05 ? 7 : 8 + Math.floor(a.pt * 9) % 2 : a.ph === 'back' ? a.pt < .1 ? 7 : 10 : t > c.twirl - .07 ? 4 : Math.floor(t * 20) % 4];
  if (a.mv === 'polekick') { const turn = (a.dur - c.plant - .12) / c.turns; return [an, t < c.plant * .5 ? 0 : t < c.plant ? 1 : t > a.dur - .12 ? 7 : 2 + Math.floor((t - c.plant) / turn % 1 * 5)]; }
  if (a.mv === 'zap') { const h = a.dur * c.hitAt, v = (t - h) / (a.dur - h); return [an, t < h * .28 ? 0 : t < h * .6 ? 1 : t < h - .09 ? 2 : v < .2 ? 3 : v < .8 ? 4 + Math.floor(t * 14) % 2 : 6]; }      // (the fist lands a moment before the lightning starts)
  if (a.mv === 'tornado') { const h = a.dur * c.hitAt, v = (t - h) / (a.dur - h); return [an, t < h * .2 ? 0 : t < h * .42 ? 1 : t < h ? 2 + Math.floor(t * 12) % 2 : v < .2 ? 4 : v < .78 ? 5 : 6]; }
  if (a.mv === 'holybeam') return [an, Math.min(n - 1, Math.floor(t / c.pose * n))];
  if (a.spell === 'beam') { const h = a.dur * c.hitAt; return ['srange', t < h * .5 ? 0 : t < h ? 1 : t < h + .06 ? 2 : t < h + c.time + .05 ? 3 + Math.floor(t * 14) % 2 : 5]; }
  if (a.mv === 'ravage') { const u = (t - c.crouch) / a.fly, v = (t - c.crouch - a.fly) / c.land; return [an, u < 0 ? 0 : u < .25 ? 1 : u < .7 ? 2 : u < 1 ? 3 : v < .3 ? 4 : v < .72 ? 5 : 6]; }
  if (a.mv === 'burst') return [an, t < c.out[0] * .5 ? 0 : t < c.out[0] ? 1 : Math.min(5, 3 + Math.floor((t - c.out[1]) / (a.dur - c.out[1]) * 3))];
  if (a.mv === 'flame') return [a.tilt < -.4 ? A('combo_u') : a.tilt > .4 ? A('combo_d') : an, t < .3 ? Math.min(1, Math.floor(t / .15)) : 2 + Math.floor((t - .3) * 12) % 4];      // two pictures of breathing in, then a looping breath
  if (a.mv === 'drain') return a.ph === 'drain' ? ['drain', frameAt(lookOf(), 'drain', a.sip)] : ['combo', t < .14 ? Math.floor(t / .07) : 2 + Math.floor((t - .14) * 10) % 4];
  return [an, even];
}
// JEROME, Holy Beam: a wheel of light stands up behind him, and light breaks out of the ground. It flies apart as the beam leaves
function sigilDraw(a) {
  const c = P.c.srange, go = a.dur * c.fireAt, out = a.fired ? clamp((a.t - go) / .24, 0, 1) : 0, k = clamp(a.t / .22, 0, 1) * (1 - out); if (k <= 0) return; const x = P.x - cam.x + P.face * 4, y = P.z - P.y - 60;
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(P.x - cam.x, P.z, 130 * k, 36 * k, '255,206,80', .5);
  for (let q = 0; q < 7; q++) { const X = Math.round(P.x - cam.x + (q - 3) * 27 + 3 * Math.sin(q * 5)), h = (150 + 70 * Math.sin(q * 2.1 + G.clock * 5)) * k * (1 + out), g = ctx.createLinearGradient(0, P.z, 0, P.z - h); g.addColorStop(0, `rgba(255,222,120,${.22 * k})`); g.addColorStop(1, 'rgba(255,222,120,0)'); ctx.fillStyle = g; ctx.fillRect(X - 6 - q % 3, Math.round(P.z - h), 12 + q % 3 * 2, Math.round(h)); } ctx.restore();
  drawSpr('sigil', a.t < .36 ? 'open' : 'turn', a.t < .36 ? Math.floor(a.t / .06) : Math.floor((a.t - .36) * 12) % 8, x, y, false, { alpha: .92 * (1 - out), scale: PX * .86 * (1 + .5 * out) });
}
const LIGHTC = ['rgba(255,190,70,.28)', 'rgba(255,220,120,.6)', '#ffeeb0', '#fffbe6', '#ffffff'];
const ARCANEC = ['rgba(104,28,214,.38)', 'rgba(176,58,246,.85)', '#ea78ff', '#ffc4f4', '#ffffff'];
function lightDraw(a) {      // Jerome's Holy Beam in gold, Jones' Arcane Laser in purple and pink
  const q_ = a.arcane, k = Math.min(1, a.t / .06) * clamp((a.dur - a.t) / .14, 0, 1), x = a.x - cam.x, y = a.z - a.y, X = a.face > 0 ? W + 40 : -40; if (k <= 0) return; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool((x + X) / 2, a.z, Math.abs(X - x) * .6, 28, q_ ? '190,70,255' : '255,220,130', .42 * k); ctx.restore(); pxBeam(x, y, X, y, q_ ? 21 : 24, q_ ? ARCANEC : LIGHTC, k); glow(x, y, q_ ? 38 : 26, q_ ? '240,130,255' : '255,246,214', .6 * k);
  for (let q = 0; q < 16; q++) { ctx.fillStyle = q_ ? q % 3 ? '#ff9cf0' : '#c78aff' : q % 3 ? '#ffe9a0' : '#fff'; ctx.fillRect(Math.round(x + (X - x) * ((q * .618 + G.clock * 1.7) % 1)), Math.round(y + Math.sin(q * 9 + G.clock * 11) * 30), 4, 4); }
  if (q_) for (const s of [0, Math.PI]) for (let d = 0, L = Math.abs(X - x); d < L; d += 7) { const v = Math.sin(d * .035 - G.clock * 30 + s); ctx.fillStyle = v > 0 ? '#ffb0f6' : '#a050f0'; ctx.fillRect(Math.round(x + a.face * d), Math.round(y + 20 * k * Math.cos(d * .035 - G.clock * 30 + s)) - 1, 5, 3); }      // two threads of energy wind round it
}
function galeDraw(a) {      // Jones' tornado: the funnel itself, and the wind it drags along the ground behind it
  if (a.t < 0) return;
  const x = (a.at == null ? a.x : a.at) - cam.x, k = Math.min(1, a.t / .1) * clamp((a.travel + .28 - a.t) / .26, 0, 1), f = a.face, L = Math.abs(x + cam.x - a.x); ctx.save(); for (let q = 0; q < 9; q++) { const u = (q * .37 + a.t * 3.1) % 1, w = 26 + 34 * ((q * 7) % 5) / 4, X = a.x - cam.x + f * L * u, y = a.z - 8 - q * 13; ctx.fillStyle = `rgba(236,244,252,${.5 * k * (1 - Math.abs(u - .5))})`; ctx.fillRect(Math.round(f > 0 ? X - w : X), Math.round(y + 3 * Math.sin(q + a.t * 20)), Math.round(w), q % 3 ? 2 : 3); }
  ctx.fillStyle = `rgba(20,16,30,${.28 * k})`; ctx.beginPath(); ctx.ellipse(Math.round(x), Math.round(a.z), 34, 9, 0, 0, 7); ctx.fill(); ctx.restore(); drawSpr('tornado', 'fx', Math.floor(a.t * 22) % 8, x, a.z + 3, f < 0, { alpha: .95 * k, scale: PX * (.62 + .38 * Math.min(1, a.t / .16)) * (a.small ? .6 : 1) });
}
// NATURE SHIELD: leaves on three slanted rings round him, over a soft green light. Half of each ring passes behind him
const LEAF = [['..gg.', '.gGGg', 'gGgGg', 'gGGg.', 'dgg..'], ['.ggg.', 'gGGGg', 'dgggd', '..d..'], ['gg...', 'gGg..', '.gGgd', '..gg.']], LEAFC = { g: '#3f8a2a', G: '#8fdc5a', d: '#22541a' };
function leafDraw(x, y, k, a) { const L = LEAF[k % 3]; x = Math.round(x); y = Math.round(y); ctx.globalAlpha = a; L.forEach((row, j) => { for (let i = 0; i < row.length; i++) if (row[i] !== '.') { ctx.fillStyle = LEAFC[row[i]]; ctx.fillRect(x + (i - 2) * 2, y + (j - 2) * 2, 2, 2); } }); ctx.globalAlpha = 1; }
function leafShield(x, fy, front) {
  const t = G.clock, on = clamp(P.leafT / .5, 0, 1) * clamp((P.leafMax - P.leafT) / .35, 0, 1), fl = P.leafT < 1.6 && Math.floor(t * 9) % 2 ? .45 : 1, by = fy - P.h * .5; if (on <= 0) return;
  if (!front) { ctx.save(); glow(x, by, 60 + 3 * Math.sin(t * 3), '110,210,70', .24 * on * fl); ctx.globalCompositeOperation = 'lighter'; lightPool(x, P.z, 58, 18, '110,220,70', .34 * on); ctx.restore(); }
  for (let r_ = 0; r_ < 3; r_++) for (let k = 0; k < 8; k++) { const a = t * (r_ === 1 ? -6.4 : 5.6) + k * Math.PI / 4 + r_ * .5, s_ = Math.sin(a); if (s_ >= 0 !== front) continue; if (front && r_ === 0 && Math.abs(Math.cos(a)) < .62) continue; const R_ = (r_ === 1 ? 50 : 44) * (.4 + .6 * on), Y = by + (r_ - 1) * 30 + s_ * 11 + Math.cos(a) * (r_ - 1) * 9 + 3 * Math.sin(t * 5 + k * 2); leafDraw(x + Math.cos(a) * R_, Y, k + r_, on * fl * (front ? .95 : .6)); }
}
function dazeDraw(x, y) { for (let k = 0; k < 4; k++) { const q = G.clock * 4.4 + k * Math.PI / 2, X = Math.round(x + Math.cos(q) * 19), Y = Math.round(y + Math.sin(q) * 6), s = Math.sin(q) > 0 ? 3 : 2; ctx.fillStyle = k % 2 ? '#fff6cc' : '#ffd95a'; ctx.fillRect(X - s, Y - 1, s * 2 + 1, 2); ctx.fillRect(X - 1, Y - s, 2, s * 2 + 1); } }      // little stars of light round his head
function toxinDraw(x, z, y, h, p) { const X = x - cam.x, Y = z - y, on = clamp(p.t / .4, 0, 1); ctx.save(); ctx.globalAlpha = on; ctx.globalCompositeOperation = 'lighter'; lightPool(X, Y - h * .5, h * .4, h * .55, '96,200,40', .12); ctx.globalCompositeOperation = 'source-over'; for (let k = 0; k < 3; k++) { const u = (G.clock * .8 + k / 3) % 1; ctx.fillStyle = k % 2 ? '#5ea82a' : '#a6e84e'; ctx.fillRect(Math.round(X + (k - 1) * 11), Math.round(Y - h * (.62 - .34 * u)), 3, 4 + Math.round(3 * u)); } ctx.restore(); }
const grabbedBy = () => { const o = mateOf(P); return !!(o && o.act && o.act.type === 'grab'); };
function playerDraw() {
  if (P.frogT > 0 && !P.out) { frogDraw(P.x, P.z, P.y, P.face, G.clock, 1.35); return; } if (P.numbT > 0 && !P.out && !P.dv) { playerDraw2(); numbDraw(); return; }
  if (!P.dv) { const ms = hasPerk('lurkfeet') && !P.out && !P.hidden; if (ms) mossFeet(false); playerDraw2(); if (ms) mossFeet(true); return; } const k = diveSink(), z = P.z; if (k > .97) return; ctx.save(); ctx.beginPath(); ctx.rect(P.x - cam.x - 200, 0, 400, z + 3); ctx.clip(); P.y -= k * (P.h + 26); playerDraw2(); P.y += k * (P.h + 26); ctx.restore();
}
function downPic() {      // [is he beaten, which picture of the fall or of the end]
  const b = P.out ? P.outT : G.vs && P.hp <= 0 ? P.koT : G.state === 'dying' && P.hp <= 0 ? G.t : -1; if (b < 0) return [false, P.t < .07 ? 0 : P.y > 0 || P.t < .2 ? 1 : P.t < .62 ? 2 : P.t < .82 ? 3 : 4]; if (b < .08 || P.y > 0) return [false, b < .08 ? 0 : 1]; return [true, b < .36 ? 0 : b < .5 ? 1 : b < .68 ? 2 : 3];
}
function playerDraw2() {
  if (P.out && P.outT > 2) return;
  const me_ = lookOf(), sp = SP[me_], sw = jonesSword(); let an, fi, rev = false;
  const ww = isWW(), A = a => sw && sp.anims[a + '_sw'] ? a + '_sw' : ww && sp.anims[a + '_ww'] ? a + '_ww' : P.kn && sp.anims[a + '_nk'] ? a + '_nk' : a, vis = P.out ? clamp((2 - P.outT) / .5, 0, 1) : gone(P) ? (G.vs ? vsAlpha() : P.c.special.alpha) + .06 * Math.sin(G.clock * 5) : 1;   // spell sword / werewolf form have their own animation rows
  if (P.state === 'down') {      // knocked down: thrown back, flat on his back, up on an elbow, up on a knee. Beaten: he hits the ground, bounces and lies still
    const [dead, k] = downPic(); an = dead ? 'dead' : A('fall'); fi = k;
  }
  else if (P.held && P.lift) { an = A('fall'); fi = 1; }
  else if (P.held && grabbedBy()) { an = A('held'); fi = Math.floor(G.clock * 8) % 4; }
  else if (P.held || P.stunT > 0) { an = A('hurt'); fi = P.hurtT < .16 && !P.held ? 0 : 1 + Math.floor((P.hurtT - (P.held ? 0 : .16)) * 3.4) % 3; }      // struck: his head snaps back, then he sways on his feet (see also vsDraw)
  else if (P.act && P.act.type === 'dash') { an = A('walk'); fi = 0; }
  else if (P.act && P.act.type === 'dashatk') { const a = P.act, u = a.t / a.time; an = A('dashatk'); fi = u < .12 ? 0 : u < .27 ? 1 : u < .85 ? 2 : a.t < a.time * 1.25 ? 3 : a.t < a.dur * .84 ? 4 : 5; }
  else if (P.act && P.act.leap) { const a = P.act; if (a.down) { an = A('dashatk'); fi = a.t - a.down < .07 ? 4 : 5; } else { an = A('djatk'); fi = Math.min(5, Math.floor(a.t / a.d0 * 6)); } }
  else if (P.act && P.act.up) { an = 'jup'; fi = Math.min(4, Math.floor(P.act.t / P.act.dur * 5)); }
  else if (P.id === 'jane' && P.aimT > 0 && P.buff > 0 && (!P.act || P.act.type === 'range')) { const a = P.act, q = a ? a.t - a.dur * a.at : -1; if (P.gunWalk && P.y === 0) { an = 'walkfire'; fi = frameAt(me_, an, P.at); } else { an = P.y > 0 ? 'jrange' : 'range'; fi = q >= 0 && q < .055 ? 2 : q >= 0 && q < .1 ? 3 : 4; } }
  else if (P.act && P.act.type === 'range' && P.gunWalk && P.y === 0 && P.id === 'jane') { an = 'walkfire'; fi = frameAt(me_, an, P.at); }   // machine gun: walking and firing
  else if (P.act && P.act.type === 'aim') { an = 'cast'; fi = P.act.t < .07 ? 1 : 2 + Math.floor(P.act.t * 6) % 2; }      // Jones, staff up, waiting for a direction
  else if (P.act && P.act.type === 'win') { an = 'win'; fi = winPic(P.act.t); winLight(); }
  else if (P.act && P.act.type === 'block') { const a = P.act; an = A('block'); fi = a.hitT > 0 ? 3 : a.t < .06 ? 0 : 1 + Math.floor(a.t * 1.8) % 2; }
  else if (P.act && P.act.type === 'grab') [an, fi] = grabFrame(P.act, A);
  else if (P.act && P.act.type === 'getup') { an = A('getup'); fi = Math.min(7, Math.floor(P.act.t / P.act.dur * 8)); rev = fi > 3; }      // (the second blow goes the other way)
  else if (P.act && P.act.anchor) { an = A(P.act.mv ? 'srange' : P.y > 0 ? 'jrange' : 'range'); fi = anchorFrame(P.act); }
  else if (P.act && P.act.box) { const a = P.act, c = P.c.special, u = a.t - c.up, d = u - c.time; an = 'special'; fi = u < 0 ? Math.floor(a.t / c.up * 4) : d < 0 ? 4 + Math.floor(u / c.gap * 4) % 8 : d < c.down * .5 ? 12 : 13; }      // digging: two throws to every eight pictures
  else if (P.act && P.act.shake) { const a = P.act, u = a.t - a.shake; an = 'special'; fi = u < 0 ? Math.floor(a.t * 16) % 4 : u < .12 ? 4 : u < .3 ? 5 + Math.floor(u * 12) % 2 : 7; }
  else if (P.act && (P.act.type === 'combo' || P.act.spell === 'beam')) [an, fi] = comboFrame(P.act, sp, A);
  else if (P.act) { const ty = P.act.type; an = A(P.act.air && ty === 'melee' ? 'jmelee' : P.act.air && ty === 'range' ? 'jrange' : ty === 'melee' && P.act.hit ? 'melee' + (P.act.hit + 1) : ty); if (!sp.anims[an]) an = A(ty); fi = Math.min(sp.anims[an].frames - 1, Math.floor(P.act.t / P.act.dur * sp.anims[an].frames)); }

  else if (P.y > 0 && P.flipT > 0 && sp.anims[A('flip')]) { an = A('flip'); fi = Math.min(7, Math.floor((1 - P.flipT / FLIP) * 8)); }      // the second jump, head over heels
  else if (P.leap && P.y > 0 && sp.anims[A('djump')]) { an = A('djump'); fi = P.leap.t < .07 ? 0 : P.vy < 0 && P.y < 26 ? 3 : 1 + Math.floor(P.leap.t * 9) % 2; }
  else if (P.y > 0) { an = A('jump'); fi = P.vy > 140 ? 0 : P.vy > -140 ? 1 : 2; }
  else if (P.moving) { an = P.id === 'jracula' && mood() ? 'run' : A('walk'); fi = frameAt(me_, an, P.at); } else { an = A('stand'); fi = frameAt(me_, an, P.at); }
  ctx.save(); ctx.globalAlpha = vis; shadow(P.x, P.z, riding() ? 38 : P.c.shadow || 22); ctx.restore();
  const jt = hasPerk('evade') ? SHADE : P.c.dash ? P.skin ? 'rgba(255,90,70,.85)' : 'rgba(120,190,255,.85)' : null; if (P.buff > 0 && P.id !== 'juno' && P.id !== 'jackson') {
    withHue(ultPal(P), () => glow(P.x - cam.x, P.z - P.y - 46, 62 + Math.sin(G.clock * 9) * 4, P.id === 'jacques' ? P.skin ? '200,60,50' : '40,190,160' : P.id === 'john' || P.id === 'jerome' ? '255,200,60' : P.id === 'jones' ? '120,170,255' : P.id === 'jaggy' ? '255,50,40' : '255,110,40', P.id === 'jones' || P.id === 'jacques' ? .2 : .42));
    if (P.id === 'jones') swordMotes();
  }
  const mv = P.act && P.act.type === 'combo' ? P.act.mv : '', flip = P.face < 0 !== rev; P.shown = [an, fi, flip, me_]; const ox = P.act && P.act.shake && P.act.t < P.act.shake ? Math.round(3 * Math.sin(P.act.t * 70)) : mv === 'polekick' && fi > 1 && fi < 7 ? P.face * 21 : 0;      // (Jane swings round the rifle, which stands a step in front of her)
  if (mv === 'burst') { const u = burstU(P.act, P.c.smelee); if (u >= 0 && u <= 1) { burstDraw(P.act, P.c.smelee); return; } }
  if (!P.out) perkBack(P.x - cam.x, P.z - P.y); else wingDraw(P.x - cam.x, P.z - P.y, vis); if (P.leafT > 0 && !P.out) leafShield(P.x - cam.x, P.z - P.y, false); const da = P.act && P.act.type === 'dash' ? P.act : null, lu = P.act && P.act.type === 'dashatk' && P.act.t < P.act.time ? P.act : null;
  if (lu) for (let k = 2; k > 0; k--) drawSpr(me_, an, fi, P.x - cam.x - P.face * Math.min(60, Math.abs(P.x - lu.x0)) * k / 2, P.z - P.y, P.face < 0, { tint: jt === SHADE ? SHADE : 'rgba(232,240,255,.6)', alpha: .32 - k * .09 });
  if (da && da.v) {      // up or down: the after-images stay behind along the way he came
    const x = P.x - cam.x, L = P.z - da.z0; for (let k = 3; k > 0; k--) drawSpr(me_, an, fi, x, P.z - P.y - L * k / 3, P.face < 0, { tint: jt || (da.th ? 'rgba(120,190,255,.85)' : 'rgba(232,240,255,.6)'), alpha: .42 - k * .09 });
  } else if (da) {      // dash: leaning into it, three fading after-images and wind lines behind
    const x = P.x - cam.x, y = P.z - P.y, L = Math.min(Math.abs(P.x - da.x0), da.th ? 150 : 84); for (let k = 3; k > 0; k--) drawSpr(me_, an, fi, x - P.face * L * k / 3, y, P.face < 0, { tint: jt || (da.th ? 'rgba(120,190,255,.85)' : 'rgba(232,240,255,.6)'), alpha: .42 - k * .09, rot: P.face * .16 });
    ctx.fillStyle = jt === SHADE ? '#4a4a56' : jt ? P.skin ? '#ffb8a8' : '#bfe6ff' : da.th ? '#bfe6ff' : '#eef2ff'; for (let k = 0; k < 6; k++) { ctx.globalAlpha = .7 - k * .08; ctx.fillRect(Math.round(x - P.face * (L * (.5 + (k * .37) % .6)) - (P.face > 0 ? 34 : 0)), Math.round(y - 12 - k * 14), 34, k % 2 ? 2 : 3); } ctx.globalAlpha = 1;
  }
  if (!P.out) shadesDraw(); withHue(palOf(P), ghostsDraw); if (P.id === 'jracula') thirstDraw(); if (P.boon && !P.out) boonAura(P.boon, me_, an, fi, da && !da.v ? P.face * .16 : 0); if (hasPerk('vamp') && !P.out) vampAura(me_, an, fi, da && !da.v ? P.face * .16 : 0); if (hasPerk('magicskin') && !P.out) skinAura(me_, an, fi, da && !da.v ? P.face * .16 : 0); if (!P.out) { if (hasPerk('stoneform')) headSmoke('176,182,190', P.stoneCd > 0 ? .12 : .8, 8); if (hasPerk('frenzy')) { const n = minionsHere(); headSmoke('226,28,40', .22 + .78 * Math.min(1, n / 14), 5 + Math.min(9, n)); } } const hands = (hasPerk('icy') || hasPerk('agility') || hasPerk('deathtouch') || hasPerk('poison')) && !P.out && P.state !== 'down' && !rev ? handsOf(me_, an, fi, da && !da.v ? P.face * .16 : 0) : null, cold = hasPerk('icy') && hands, gold = hasPerk('agility') && hands; if (gold) goldSpiral(gold[0], 0, false); if (cold) frostHand(cold[0], 0, false); if (hands && hasPerk('deathtouch')) { deathHand(hands[0], 0); deathHand(hands[1], 1); } const tox = hasPerk('poison') && hands; if (tox) { greenHand(tox[0], 0, false); greenHand(tox[1], 1, false); }
  if (P.act && P.act.shine && P.id === 'jerome') withHue(palOf(P), () => tinted(shineDraw)); if (mv === 'holybeam') withHue(palOf(P), () => sigilDraw(P.act));
  const mage = P.mageT > 0 && !P.out && P.state !== 'down' && !rev && !da ? weaponOf(me_, an, fi) : null; if (mage) mageAura(mage, false);
  const how = { flash: P.flash > 0, tint: P.slT > 0 && P.slC ? { '#8fd8ff': 'rgba(120,200,255,.42)', '#9be04a': 'rgba(120,200,50,.32)' }[P.slC] || 'rgba(14,12,24,.55)' : P.stand && P.stand.frzT > 0 ? 'rgba(120,200,255,.46)' : P.stoneT > 0 ? 'rgba(112,116,124,.74)' : P.twin ? 'rgba(40,70,230,.3)' : undefined, rot: da && !da.v ? P.face * .16 : 0, alpha: !da && !lu && P.inv > 0 && !(P.stoneT > 0) && P.state !== 'down' && !(P.act && (P.act.shine || P.act.calm || P.act.type === 'getup' || mv || P.act.spell || P.id === 'juno' && (P.act.type === 'blink' || P.act.type === 'special'))) && Math.floor(G.clock * 20) % 2 ? .6 * vis : vis }; drawSpr(me_, an, fi, P.x - cam.x + ox, P.z - P.y, flip, how); if (P.flNext && P.id === 'jasper' && /^jasper(_v)?$/.test(me_)) drawSpr('jflask_' + P.flNext + (P.skin ? '_v' : ''), an, fi, P.x - cam.x + ox, P.z - P.y, flip, how);      // what is in the flask he carries: the next one he throws (tools/flaskhand.py)
  if (!rev && (hasPerk('berserk') || hasPerk('mecheye'))) perkEyes(me_, an, fi, da && !da.v ? P.face * .16 : 0); if (tox) { greenHand(tox[0], 0, true); greenHand(tox[1], 1, true); }
  if (cold) { frostHand(cold[0], 0, true); frostHand(cold[1], 1, false); frostHand(cold[1], 1, true); } if (gold) { goldSpiral(gold[0], 0, true); goldSpiral(gold[1], 1, false); goldSpiral(gold[1], 1, true); }
  if (mage) mageAura(mage, true);
  const volt = hasPerk('blessing') && !P.out && P.state !== 'down' ? handsOf(me_, an, fi, da && !da.v ? P.face * .16 : 0) : null; if (volt) { voltHand(volt[0], 0); voltHand(volt[1], 1); }
  if (P.act && P.act.shine && P.id !== 'jerome') withHue(ultPal(P), () => spawnHue(ultPal(P), shineDraw)); if (P.act && P.act.type === 'aim') aimGlow(); if (P.act && P.act.item && !P.act.fired) inHand(me_, an, fi); if (rows()) rowCount(); if (!P.out) { if (riding()) timeBar(P.buff / P.buffMax, P.h + 32, '#e0a13a'); if (P.veilT > 0) timeBar(P.veilT / (P.veilM || 1), P.h + 20, '#e05a6a'); if (P.shield > 0) timeBar(P.shield / skN('grace', 'max'), P.h + 20, '#8fd0ff'); if (P.undT > 0) timeBar(P.undT / skN('undying', 'time'), P.h + 20, '#e01c38'); if (sk('lordbats')) lordBatsDraw(); } if (sk('duellist')) duelCount();
  if (P.leafT > 0 && !P.out) leafShield(P.x - cam.x, P.z - P.y, true); if (!P.out) perkFront(P.x - cam.x, P.z - P.y);
}
// ------------------------------------------------------------------ v11: perk overlays (drawn procedurally on and around the player)
function glow(x, y, r, col, al) { x = Math.round(x); y = Math.round(y); for (const [k, q] of [[1, .34], [.72, .42], [.44, .5]]) { ctx.fillStyle = `rgba(${col},${al * q})`; ctx.beginPath(); ctx.arc(x, y, Math.round(r * k), 0, 7); ctx.fill(); } }   // light as flat colour bands, like the sprites
const fxAt = (n, p) => { const f = SP[n].anims.fx.frames; return clamp(Math.floor(p * f), 0, f - 1); };
const loopFx = (n, t, k) => Math.floor(t * SP[n].anims.fx.fps + (k || 0) * 1.7) % SP[n].anims.fx.frames;
function pxRing(cx, cy, rx, ry, w, col, al) {   // a chunky ring built from square pixels
  const n = Math.max(16, Math.min(260, Math.round(rx * 2.2))); ctx.fillStyle = `rgba(${col},${al})`; let lx = 1e9, ly = 1e9;
  for (let k = 0; k < n; k++) { const a = k / n * Math.PI * 2, x = Math.round((cx + Math.cos(a) * rx) / 2) * 2, y = Math.round((cy + Math.sin(a) * ry) / 2) * 2; if (x === lx && y === ly) continue; lx = x; ly = y; ctx.fillRect(x - w / 2, y - w / 2, w, w); }
}
// ------------------------------------------------------------------ v13: perk icons (sprites in sprites/perk_icons.png, one frame per perk, in this order)
const PERK_ICONS = ['hp', 'dmg', 'dr', 'dur', 'boots', 'flame', 'thunder', 'heal', 'flameA', 'guard', 'thorns', 'dog', 'demon', 'angel', 'celestial', 'necro', 'ankh', 'spirit', 'energy', 'vamp', 'icy', 'drake', 'blade', 'ricochet', 'clear', 'wolf', 'restore', 'crit', 'hellfire', 'taste', 'shroud', 'agility', 'effic', 'hammer', 'stone', 'dream', 'anchor2', 'shock', 'lasting', 'chain', 'kraken', 'helper', 'stoneform', 'deathtouch', 'frenzy', 'lurkfeet', 'berserk', 'gravebell', 'evade', 'mecheye', 'poison', 'monhand', 'hex', 'ventdoll', 'blessing', 'mirror', 'magicskin', 'decoy', 'emp', 'mastery', 'pointblank', 'weaver', 'fullmoon', 'judgement', 'shadowdance', 'scales', 'vthrall', 'duellist', 'stocktake', 'borntoride', 'chainbolt', 'riposte', 'demolition', 'battlemage', 'lonewolf', 'guardangel', 'bounceknife', 'moltencore', 'bloodpact', 'deadweight', 'chainreact', 'hogtie', 'discharge', 'skyward', 'quickload', 'shockwave', 'tripleshot', 'goldensword', 'fallingstar', 'explobolts', 'steelboots', 'heavynades', 'extmag', 'boomstick', 'shocktrooper', 'carpetbomb', 'bulletstorm', 'runedstaff', 'stormgaunt', 'chargedstaff', 'overflow', 'runeblade', 'stormeye', 'archmage', 'sharpclaws', 'packleader', 'savageleap', 'callwild', 'ripntear', 'alpha', 'endlesspack', 'guidinglight', 'heavyscript', 'radiance', 'absolution', 'lastjudge', 'grace', 'heavenhost', 'quickhands', 'pockets', 'backstab', 'steelring', 'thousandcuts', 'onenight', 'bladerain', 'moltenedge', 'greatfire', 'stoke', 'wildfire', 'earthsplit', 'eternal', 'dragonbreath', 'hungrybats', 'nothinglose', 'twinbats', 'bloodfeast', 'undying', 'bloodlord', 'lordbats', 'footwork', 'reelin', 'opening', 'undertow', 'masterthrust', 'keelhaul', 'unmoored', 'volatile', 'goggles', 'rushed', 'contaminated', 'critmass', 'formula', 'clearshelf', 'sharphoe', 'longrope', 'groundbreak', 'reap', 'crackwhip', 'grimharvest', 'endlessharv', 'stormfists', 'thunderstep', 'conductor', 'overload', 'heavenfists', 'stormheart', 'wrathless'];
const faceHtml = id => `<canvas class="pic" data-face="${id}" width="${SP.portraits.w}" height="${SP.portraits.h}"></canvas>`;
const iconHtml = (id, cls) => `<canvas class="${cls || 'pic'}" data-pi="${id}" width="${SP.perk_icons.w}" height="${SP.perk_icons.h}"></canvas>`;
function paintIcons(root) {   // fills every <canvas data-pi> under root from the icon sheet (canvases, not data URLs, so it also works from file://)
  root.querySelectorAll('canvas[data-pi]').forEach(c => { const i = PERK_ICONS.indexOf(c.dataset.pi); if (i >= 0) paintFrame(c, 'perk_icons', 'icons', i); });
  root.querySelectorAll('canvas[data-face]').forEach(c => paintFrame(c, 'portraits', 'face', FACES.indexOf(c.dataset.face)));
}
// where his shoulder blades are, in every picture of the fall (0 to 4) and of the end (5 to 8): px behind him, px above the ground. The same for everybody, they all fall the same way
const BLADES = [[16, 58], [34, 42], [38, 12], [17, 30], [-1, 43], [38, 12], [38, 19], [38, 12], [38, 12]];
function wingDraw(x, fy, al) {
  const wing = wingOf(); if (!wing) return; const t = G.clock, back = -(P.face || 1), by = fy - 50, low = P.state === 'down' ? downPic() : P.held && P.lift ? [false, 1] : null; ctx.save(); if (al < 1) ctx.globalAlpha = al;
  if (low) {      // down with him: thrown up as he falls, spread out on the ground once he lies there
    const i = low[1] + (low[0] ? 5 : 0), sc = PX * (P.h > 104 ? 1.2 : 1), X = x + back * BLADES[i][0] * sc, Y = fy - BLADES[i][1] * sc, o = { scale: sc }; if (al < 1) o.alpha = al; glow(x + back * 20, fy - 22, 54, WINGC[wing], low[0] ? .16 : .24); drawSpr('wings_' + wing, 'farfall', i, X, Y, P.face < 0, o); drawSpr('wings_' + wing, 'nearfall', i, X, Y, P.face < 0, o); ctx.restore(); return;
  }
  if (wing === 'demon') { glow(x, by, 66, '255,40,20', .3 + .06 * Math.sin(t * 8)); }
  else if (wing === 'angel') glow(x, by, 70, '255,215,70', .3 + .05 * Math.sin(t * 3));
  else { glow(x, by, 70, '90,170,255', .3 + .06 * Math.sin(t * 2.4)); for (let k = 0; k < 6; k++) { const ph = (t * .5 + k / 6) % 1, a = k * 2.4; ctx.fillStyle = `rgba(200,235,255,${.7 * (1 - ph)})`; ctx.fillRect(x + Math.cos(a) * 30 * (.6 + ph * .5) - 1, by + 30 - ph * 80 - 1, 2.4, 2.4); } }
  // Two sprites: the near wing trails behind him, the far wing shows past his other shoulder. Both are 3D renders drawn 1:1, rooted at the shoulder blades.
  const wn = 'wings_' + wing, k = wing === 'demon' ? .8 : wing === 'angel' ? .6 : .55, fl = P.face < 0, sy = fy - P.h * .62 + (P.moving ? Math.sin(t * 14) * 1.2 : 0), fr = frameAt(wn, 'near', t * k * (P.moving ? 1.35 : 1)), sc = PX * (P.h > 104 ? 1.2 : 1);
  const flap = P.flapT > 0 && P.y > 0, ff = flap ? clamp(Math.floor((1 - P.flapT / PN().wings.flap) * 9), 0, 8) : 0, sf = sc * (flap ? 1.16 : 1); drawSpr(wn, flap ? 'farflap' : 'far', flap ? ff : fr, x - back * 6, sy, fl, { scale: sf }); drawSpr(wn, flap ? 'nearflap' : 'near', flap ? ff : fr, x + back * 7, sy, fl, { scale: sf });
  ctx.restore();
}
function mirrorDraw(x, fy) {      // ahead of his head, never over it
  if (P.state === 'down') return; const u = G.clock - P.mirT, lit = u < .35, X = x + P.face * 46, y = fy - P.h * .8 + 3 * Math.sin(G.clock * 2.9); if (lit) { glow(X, y, 22, '220,235,255', .7 * (1 - u / .35)); pxRing(X, y, 12 + 40 * u, 12 + 40 * u, 3, '235,244,255', 1 - u / .35); }
  drawSpr('mirror', 'fx', lit ? 4 + Math.min(1, Math.floor(u * 8)) : loopFx('mirror', G.clock), X, y, P.face < 0);
}
function cubeDraw(x, fy) {
  if (P.state === 'down') return; const u = G.clock - P.empT, y = fy - cubeY() + 3 * Math.sin(G.clock * 2.2); glow(x, y, u < .4 ? 26 : 15, '200,80,255', u < .4 ? .8 * (1 - u / .4) : .22); drawSpr('empcube', 'fx', loopFx('empcube', G.clock), x, y, false);
}
// Magic Skin: a ghostly blue rim round the whole of him, behind the sprite. It fades as the shield is used up
function skinAura(me_, an, fi, rot) {
  const k = 1 - P.skinUsed / PN().magicskin.shield; if (k <= 0) return; const t = G.clock, x = P.x - cam.x, y = P.z - P.y, b = .5 + .5 * Math.sin(t * 4);
  for (const [r, al] of [[5 + 2 * b, .26], [2.5, .7]]) for (let q = 0; q < 8; q++) { const a = q * Math.PI / 4; drawSpr(me_, an, fi, x + Math.cos(a) * r, y + Math.sin(a) * r, P.face < 0, { tint: 'rgba(110,190,255,1)', alpha: al * (.35 + .65 * k), rot }); }
}
// Jupiter's Blessing: electricity crackles round both hands
function voltHand(q, k) {
  const [x, y] = q, t = G.clock + k * .37, f = Math.floor(t * 14), near = Math.hypot(x - P.x + cam.x, y - P.z + P.y + P.h * .82) < 30, z = near ? .55 : 1, rn = i => { const v = Math.sin(f * 12.9898 + i * 78.233 + k * 41.7) * 43758.5453; return v - Math.floor(v); }; ctx.save();      // (a hand right before his face: small)
  ctx.globalCompositeOperation = 'lighter'; lightPool(x, y, 17 * z, 17 * z, '90,170,255', .5); ctx.globalCompositeOperation = 'source-over';
  for (let j = 0; j < 3; j++) {
    const a = rn(j) * 6.283, len = (11 + 9 * rn(j + 3)) * z, P_ = [0, 1, 2, 3].map(i => { const r = len * i / 3, o = i && i < 3 ? (rn(j * 5 + i + 6) - .5) * 9 * z : 0; return [Math.round(x + Math.cos(a) * r - Math.sin(a) * o), Math.round(y + Math.sin(a) * r + Math.cos(a) * o)]; });
    for (const [w, col] of [[3, 'rgba(60,130,255,.9)'], [1, '#f0faff']]) { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); P_.forEach(([X, Y], i) => i ? ctx.lineTo(X, Y) : ctx.moveTo(X, Y)); ctx.stroke(); }
  }
  ctx.fillStyle = '#cfeaff'; for (let i = 0; i < 3; i++) ctx.fillRect(Math.round(x + (rn(i + 20) - .5) * 30 * z), Math.round(y + (rn(i + 30) - .5) * 30 * z), 2, 2); ctx.restore();
}
function perkBack(x, fy) {   // behind the sprite
  const t = G.clock, back = -(P.face || 1), by = fy - 50; if (hasPerk('hex')) hexDraw(x, fy); if (hasPerk('gravebell')) bellDraw(x, fy); if (hasPerk('dream')) dreamHead(x, fy, false);
  if (hasPerk('flameA')) withHue(firePal(P), () => {   // Demon's Fury: a blaze standing round the whole body, feet to well over the head. A few veils of it pass in front of him, see perkFront
    const dn = P.state === 'down', k = PX * .84 * P.h / 92; ctx.save(); ctx.globalCompositeOperation = 'lighter'; const fl = .9 + .1 * Math.sin(t * 23) * Math.sin(t * 7); lightPool(x, P.z, 118 * fl, 34 * fl, '255,96,20', .30); lightPool(x, by, 92 * fl, 104 * fl, '255,80,16', .30); ctx.restore();
    drawSpr('flameaura', 'back', frameAt('flameaura', 'back', t), x, fy + 3, false, { scale: dn ? k * .72 : k, alpha: dn ? .7 : .94 });
  });
  if (hasPerk('heal')) { ctx.save(); glow(x, by, 52 + 3 * Math.sin(t * 3), '90,230,120', .22 + .05 * Math.sin(t * 3)); ctx.globalCompositeOperation = 'lighter'; lightPool(x, P.z, 50, 16, '60,220,100', .4); ctx.globalCompositeOperation = 'source-over'; pxRing(x, P.z, 34 + 3 * Math.sin(t * 3), 12, 2, '120,255,150', .45); ctx.restore(); cureCrosses(x, 0); }
  if (hasPerk('shroud')) shroudSmoke(x, fy, false); if (hasPerk('effic') && P.state !== 'down') sunRays(x, fy - P.h * .84); if (hasPerk('hammer')) hammerDraw(false);
  if (hasPerk('guard')) spiritShields(x, by, false); if (hasPerk('boots')) breeze(x, false); if (hasPerk('decoy')) strawPet();
  wingDraw(x, fy, 1);
  relicDraw(); if (hasPerk('drake')) withHue(firePal(P), drakeDraw); if (hasPerk('ventdoll')) dollieDraw(x, fy);
}
// PHANTOM SHROUD: dark smoke that rises off him. In front of him only below the chest, so his face stays clear
function shroudSmoke(x, fy, front) {
  const t = G.clock, H_ = P.state === 'down' ? 40 : P.h; ctx.save(); if (!front) { glow(x, fy - H_ * .5, 50, '44,32,82', .5); ctx.fillStyle = 'rgba(16,12,32,.5)'; ctx.beginPath(); ctx.ellipse(Math.round(x), Math.round(P.z), 44, 13, 0, 0, 7); ctx.fill(); }
  const N_ = front ? 12 : 26; for (let k = 0; k < N_; k++) {
    const v = .30 + k % 4 * .07, u = (t * v + k * .618) % 1, side = k % 2 ? 1 : -1, w = .55 + .45 * Math.abs(Math.sin(k * 12.9)), X = x + side * w * (front ? 36 : 40 - 12 * u) + 7 * Math.sin(t * 1.6 + k * 2 + u * 4) - P.face * (P.moving ? 10 * u : 0), Y = front ? P.z - P.y + 5 - u * H_ * .5 : fy + 6 - u * (H_ + 26), R_ = (front ? 10 : 17) * (.5 + .8 * Math.sin(Math.PI * Math.min(1, u * 1.1))), al = Math.sin(Math.PI * u) * (front ? .42 : .6);
    for (const [q, c, m] of [[1, '34,26,62', 1], [.68, '66,52,110', .8], [.36, '122,102,178', .7]]) { ctx.fillStyle = `rgba(${c},${al * m})`; ctx.beginPath(); ctx.arc(Math.round(X), Math.round(Y - (1 - q) * R_ * .3), Math.max(2, Math.round(R_ * q)), 0, 7); ctx.fill(); }
  } ctx.restore();
}
function sunRays(x, y) {      // ENERGY EFFICIENCY: thin blue lines streaming out of his head on all sides
  const t = G.clock; ctx.save(); ctx.lineCap = 'butt'; for (let k = 0; k < 18; k++) { const a = k / 18 * Math.PI * 2 + t * .25, w = .5 + .5 * Math.sin(t * 5 + k * 2.4), r0 = 21 + 3 * w, r1 = 34 + 15 * w * (k % 2 ? 1 : .6) + (k % 2 ? 4 : 0), c = Math.cos(a), s_ = Math.sin(a); for (const [lw, col] of [[3, `rgba(50,120,255,${.26 + .2 * w})`], [1.2, `rgba(170,222,255,${.65 + .35 * w})`]]) { ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath(); ctx.moveTo(x + c * r0, y + s_ * r0); ctx.lineTo(x + c * r1, y + s_ * r1); ctx.stroke(); } } ctx.restore();
}
function hammerDraw(front) {      // the Enchanted Hammer on its way round him
  const h = hammerAt(), s_ = Math.sin(P.hamA); if (s_ >= 0 !== front) return; const x = h.x - cam.x, y = P.z - h.y + s_ * PN().hammer.radius * .34, k = PX * (1.1 + .14 * s_); for (let q = 3; q > 0; q--) { const a = P.hamA - q * .17; ctx.fillStyle = `rgba(255,232,150,${.26 - q * .06})`; ctx.beginPath(); ctx.arc(Math.round(P.x - cam.x + Math.cos(a) * PN().hammer.radius), Math.round(P.z - h.y + Math.sin(a) * PN().hammer.radius * .34), 13 - q * 2.4, 0, 7); ctx.fill(); }
  ctx.fillStyle = 'rgba(0,0,0,.25)'; ctx.beginPath(); ctx.ellipse(Math.round(x), Math.round(h.z), 12, 3, 0, 0, 7); ctx.fill(); drawSpr('hammer', 'fly', Math.floor(G.clock * 11) % 8, x, y, Math.cos(P.hamA + Math.PI / 2) < 0, { scale: k });
}
function stoneDraw(x, y, u) {      // PHILOSOPHER'S STONE over his head. u = 0..1: it is about to break, shakes and shines more and more
  const t = G.clock; y += u ? 0 : 3 * Math.sin(t * 2.4); if (u) { x += Math.sin(t * 70) * 3.4 * u; y += Math.cos(t * 61) * 2.4 * u; } glow(x, y, 21 + 3 * Math.sin(t * 4) + 60 * u * u, '255,30,56', .3 + .4 * u); drawSpr('redstone', 'fx', u ? Math.floor(t * 20) % 8 : loopFx('redstone', t), x, y, false, { scale: PX * (.92 + .7 * u), flash: u > .86 });
}
const DREAM = { k: 1.12, x: 8.45, y: -10.4, gap: 9.6, dur: 1.05 };      // k = size of his head over the fighter's. x, y = the middle between his eyes in the picture `dreamhead`, gap = from there to each eye
const dreamAt = (x, fy) => [x, (P.state === 'down' ? P.z - 66 : fy - P.h - 17) + 2 * Math.sin(G.clock * 2.2)], dreamU = () => (G.clock - P.dreamT) / DREAM.dur;
function dreamHead(x, fy, eyes) {      // EYES OF THE DREAMER: two eyes hang over the fighter's head. When a blow is blocked the rest of the head appears round those same eyes, behind him, they flash, and it fades away again
  const [ex, ey] = dreamAt(x, fy), f = P.face, u = dreamU(), on = u >= 0 && u < 1, k = DREAM.k * PX / SP.dreamhead.res, X = ex - f * DREAM.x * k, Y = ey - DREAM.y * k, al = on ? Math.min(1, u / .16) * clamp((1 - u) / .38, 0, 1) : 0, fl = on ? clamp(1 - Math.abs(u - .34) / .27, 0, 1) : 0;
  if (!eyes) {
    if (!on) return; glow(ex, ey, 74, '40,190,150', .2 * al); drawSpr('dreamhead', 'fx', 0, X, Y, f < 0, { scale: PX * DREAM.k, alpha: .62 * al, tint: 'rgba(90,240,200,.22)' });
    if (fl > 0) { const L = PN().dream.range; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x + f * L * .55, P.z, L * .6, 34, '255,214,60', .5 * fl); ctx.restore(); } return;
  }
  for (const q of [-1, 1]) glow(ex + f * q * DREAM.gap * k, ey, 9 + 1.5 * Math.sin(G.clock * 3) + 24 * fl, '255,206,50', .34 + .4 * fl);
  drawSpr('dreameyes', 'fx', 0, X, Y, f < 0, { scale: PX * DREAM.k }); if (fl > .1) { drawSpr('dreameyes', 'fx', 0, X, Y, f < 0, { scale: PX * DREAM.k, tint: `rgba(255,255,232,${.95 * fl})` }); ctx.fillStyle = `rgba(255,232,120,${.9 * fl})`; for (const q of [-1, 1]) { const a = Math.round(ex + f * q * DREAM.gap * k), b = Math.round(ey), l = Math.round(26 * fl); ctx.fillRect(a - l, b - 1, l * 2, 2); ctx.fillRect(a - 1, b - Math.round(l * .6), 2, Math.round(l * 1.2)); } }
}
// SPIRIT GUARD: two see-through shields circling him, one always opposite the other. They turn edge-on at the sides, pass behind him and come round in front again
function spiritShields(x, by, front) {
  const t = G.clock * 1.9, lit = clamp(1 - (G.clock - P.sgT) / .4, 0, 1); for (const q of [0, Math.PI]) {
    const a = t + q, s = Math.sin(a), c = Math.cos(a); if (s >= 0 !== front) continue; const X = x + c * 46, Y = by + 6 + s * 9 + 3 * Math.sin(G.clock * 2.6 + q), w = .3 + .7 * Math.abs(s), k = PX * (1.02 + .14 * s); ctx.save(); glow(X, Y, 25 + 34 * lit, lit ? '60,150,255' : '110,180,255', .16 + .6 * lit); ctx.translate(Math.round(X), Math.round(Y)); ctx.scale(w, 1);
    drawSpr('shield', 'fx', 0, 0, 0, false, { scale: k * (1 + .28 * lit), alpha: (front ? .52 : .4) + .5 * lit, tint: lit > .1 ? `rgba(40,140,255,${.75 * lit})` : undefined }); ctx.globalCompositeOperation = 'lighter'; drawSpr('shield', 'fx', 0, 0, 0, false, { scale: k * 1.1, alpha: .16 + .08 * Math.sin(G.clock * 5 + q), tint: 'rgba(120,190,255,.9)' }); ctx.restore();
  }
}
// COAT OF CURE: green crosses rise out of the light round his feet
function cureCrosses(x, front) {
  const t = G.clock; ctx.save(); for (let k = 0; k < 10; k++) {
    if (k % 2 !== front) continue; const u = (t * (.42 + k % 3 * .07) + k * .37) % 1, n = Math.floor(t * (.42 + k % 3 * .07) + k * .37), r = Math.sin(k * 12.9 + n * 78.2) * 43758.5, rr = r - Math.floor(r), X = Math.round(x + (rr - .5) * 78 + 3 * Math.sin(u * 7 + k)), Y = Math.round(P.z + (front ? 6 : -6) - u * (P.h * .95 + 10)), s = k % 3 ? 3 : 4, al = Math.min(1, u / .12) * Math.min(1, (1 - u) / .4); ctx.globalAlpha = al;
    for (const [g, c] of [[1, '#0f5a2c'], [0, u < .35 ? '#b8ffc4' : '#4fe07a']]) { ctx.fillStyle = c; ctx.fillRect(X - s / 2 - g, Y - s * 1.5 - g, s + 2 * g, s * 3 + 2 * g); ctx.fillRect(X - s * 1.5 - g, Y - s / 2 - g, s * 3 + 2 * g, s + 2 * g); }
  } ctx.restore();
}
// FEATHER BOOTS: a light wind turning round his feet, with a feather or two in it
const PLUME = ['.......kkk', '.....kkwwk', '...kkwwwbk', '..kwwwbbk.', '.kwwbbwk..', '.kwbwwk...', 'kbkkkk....', 'k.........'];      // a small downy feather, drawn by hand
function plume(x, y, d) { PLUME.forEach((r, j) => { for (let i = 0; i < r.length; i++) if (r[i] !== '.') { ctx.fillStyle = { k: 'rgba(24,22,38,.8)', w: '#f4f8ff', b: '#b9cbe6' }[r[i]]; ctx.fillRect(x + (i - 5) * d, y + j - 4, 1, 1); } }); }
function breeze(x, front) {
  const t = G.clock, R = 46, D = 20; ctx.save(); for (let k = 0; k < 6; k++) {
    const a0 = t * 1.5 + k * Math.PI / 3, q = k % 2 ? .97 : .74; for (let j = 0; j < 26; j++) { const a = a0 - j * .026, s = Math.sin(a), n = j < 2 ? 2 : j < 12 ? 4 : j < 19 ? 3 : 2; if (s >= 0 !== front) continue; ctx.fillStyle = `rgba(226,240,255,${.34 * (1 - j / 26)})`; ctx.fillRect(Math.round(x + Math.cos(a) * R * q), Math.round(P.z + s * D * q * .8) - (n >> 1), 4, n); }
    if (k % 3 === 0) { const s = Math.sin(a0 + .12); if (s >= 0 === front) { const X = Math.round(x + Math.cos(a0 + .12) * R * q), Y = Math.round(P.z + s * D * q * .8 - 5 - 4 * Math.sin(t * 3 + k)); plume(X, Y, Math.sin(t * 2.2 + k) > 0 ? 1 : -1); } }
  } ctx.restore();
}
function perkFront(x, fy) {   // in front of the sprite
  const t = G.clock, back = -(P.face || 1), by = fy - 46; ctx.save();
  if (hasPerk('flameA') && P.state !== 'down') withHue(firePal(P), () => drawSpr('flameaura', 'front', frameAt('flameaura', 'front', t + .2), x, fy + 5, false, { scale: PX * .84 * P.h / 92, alpha: .8 }));
  if (hasPerk('boots')) {
    const mv = P.moving && P.y === 0;
    if (mv) for (let k = 0; k < 4; k++) { const ph = (t * 2.6 + k / 4) % 1, r = Math.round(3 + 5 * ph); ctx.fillStyle = `rgba(235,245,255,${.5 * (1 - ph)})`; ctx.beginPath(); ctx.ellipse(Math.round(x + back * (8 + ph * 34)), Math.round(fy - 5 - 6 * ph - (k % 2) * 4), r, r * .75, 0, 0, 7); ctx.fill(); }      // little puffs of air behind his heels
  }
  if (hasPerk('boots')) breeze(x, true); if (hasPerk('heal')) cureCrosses(x, 1);
  if (hasPerk('thunder')) {
    for (let k = 0; k < 3; k++) { const q = Math.floor(t * 9 + k * 3.1), v = Math.sin(q * 12.9898 + k * 7) * 43758.5453, u = v - Math.floor(v); drawSpr('zapbit', 'fx', q % 6, x + (u - .5) * 40, fy + 1, k % 2 === 1); }
  }
  if (hasPerk('guard')) spiritShields(x, by, true); if (hasPerk('shroud')) shroudSmoke(x, fy, true); if (hasPerk('hammer')) hammerDraw(true);
  let top = fy - P.h - 13; if (P.state === 'down') top = P.z - 62; if (hasPerk('dream')) { dreamHead(x, fy, true); top -= 25; } if (hasPerk('stone')) stoneDraw(x, top - 7, 0); if (hasPerk('mirror')) mirrorDraw(x, fy); if (hasPerk('emp')) cubeDraw(x, fy); if (P.riseT > PN().stone.burst) stoneDraw(x, P.z - 66, 1 - (P.riseT - PN().stone.burst) / (PN().stone.time - PN().stone.burst));
  if (hasPerk('thorns')) for (const q of [-1, 1]) for (let k = 0; k < 3; k++) drawSpr('thorn', 'fx', 0, x + q * (36 + (k % 2) * 5), by + 22 - k * 23 + Math.sin(t * 2.6 + k * 2.1 + q) * 4, q < 0, { rot: Math.sin(t * 2 + k) * .25 });
  ctx.restore();
}
function drawEmbers() {
  if (P.pools.length) moltenDraw();
  for (const m of embers) {
    const x = m.x - cam.x, y = m.z, fade = Math.min(1, (m.life - m.t) / .7), grow = Math.min(1, m.t / .15) * fade; ctx.save();
    ctx.globalCompositeOperation = 'lighter'; lightPool(x, y, 26 * grow + 4, 9 * grow + 2, '255,96,20', .42 * fade); ctx.globalCompositeOperation = 'source-over';
    for (let k = 0; k < 2; k++) drawSpr('ember', 'fx', loopFx('ember', G.clock, m.s + k * 2), x + (k ? 6 : -5), y + 2 - k, k === 1, { scale: PX * clamp((k ? .62 : .86) * grow, .2, 1), alpha: .3 + .7 * fade });
    ctx.restore();
  }
}
const FACES = ['john', 'jane', 'jones', 'jaggy', 'jaggy_ww', 'jragon', 'jerome', 'juno', 'jracula', 'jracula_mad', 'jracula_wild']; FACES.push(...FACES.map(n => n + '_v'), 'jacques', 'jupiter', 'jacques_v', 'jupiter_v', 'jasper', 'jackson', 'jasper_v', 'jackson_v');      // the frames of the portraits sprite
function keyCap(s, x, y, on, col) {      // a small key with its name on it; returns the x where the next thing can go
  const w = Math.max(16, Math.ceil(wideOf(s, fnt(10))) + 8); ctx.font = fnt(10); ctx.textAlign = 'center'; ctx.fillStyle = 'rgba(8,5,10,.85)'; ctx.fillRect(x, y - 12, w, 16); ctx.fillStyle = on ? col || '#e8dfc6' : '#6f6552'; ctx.fillRect(x + 1, y - 11, w - 2, 12); ctx.fillStyle = '#17101c'; ctx.fillText(s, x + w / 2, y - 1.5); ctx.textAlign = 'left'; return x + w + 3;
}
const keyName = a => devNow() === 'touch' ? { melee: 'MELEE', range: P.id === 'jaggy' ? 'COMMAND' : 'RANGED', special: 'ULTIMATE', block: 'BLOCK' }[a] : showKey(a);
// ---- the mouse on a perk icon: what it is doing right now, in numbers (all copies together, with his damage bonus worked in)
let MOUSE = null, ICONK = 1; const ICONS = [];
addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; const r = cv.getBoundingClientRect(); MOUSE = { x: (e.clientX - r.left) / r.width * W, y: (e.clientY - r.top) / r.height * H }; }, { passive: true });
document.addEventListener('mouseleave', () => { MOUSE = null; });
function perkNow(id, n) {      // [name, what it does] for fighter P
  const N = PN(), r = B.skillOf[id] || [...B.perks.minor, ...B.perks.major].find(q => q.id === id), one = v => String(Math.round(v * 10) / 10), pc = v => one(v * 100) + '%', K = might(), dmg = v => one(v * K), h = healK(), F = B.fire, fire = `${dmg(F.dps + skN('hellfire', 'dps'))} damage a second for ${one(F.time + skN('hellfire', 'time'))} seconds`, left = (t, a) => t > 0 ? ` ${a || 'Still'} ${Math.ceil(t)} second${Math.ceil(t) > 1 ? 's' : ''}.` : '';
  const T = {
    hp: () => `Max health +${pc(r.hp * n)}. Damage taken \u2212${pc(1 - Math.pow(1 - r.reduce, n))}. Heals ${one(r.regen * n * h * 5)} health every 5 seconds.`, dmg: () => `All damage +${pc(r.dmg * n)}. Attack speed +${pc(r.speed * n)}.`,
    dur: () => `Ultimate lasts ${one(r.specDur * n)} seconds longer. Energy gained +${pc(r.charge * n)}.`, energy: () => `Max energy +${one(r.energy * n)}. Energy gained +${pc(r.charge * n)}.`,
    boots: () => `Speed +${pc(N.boots.speedBonus)}. ${P.id === 'juno' ? 'Triple' : 'Double'} jump.`, flame: () => `Embers behind you set Frighters on fire: ${fire}.`, thunder: () => `Dash ${N.thunder.distMult}x as far: ${dmg(N.thunder.damage)} damage, and paralyses for ${N.thunder.stun} seconds.`,
    heal: () => `Heals ${pc(N.heal.pct * h)} of your max health a second (${one(P.maxHp * N.heal.pct * h)}), and ${N.heal.mult === 2 ? 'twice' : N.heal.mult + ' times'} as much once nobody has hit you for ${N.heal.calm} seconds.`, flameA: () => `${dmg(N.flameA.dps)} damage a second to everybody close by, and sets them on fire: ${fire}.`, guard: () => `Every ${N.guard.every}th blow meets a shield: \u2212${pc(G0.block.reduce)} damage, and it cannot knock you down.`,
    dog: () => 'A dog fights at your side: ' + dmg(B.dogs.damageFactor * P.c.melee.damage) + ' damage a bite.', drake: () => `A fireball with every ${P.id === 'jaggy' ? 'Command' : P.id === 'jackson' ? 'third lash in a row, and every lash in the air' : 'ranged attack'}: ${dmg(N.drake.damage)} damage, and sets on fire: ${fire}.`, thorns: () => `Frighters that hurt you take ${pc(N.thorns.reflect)} of that damage.`,
    necro: () => `Every ${N.necro.every}th kill rises and fights for you for ${N.necro.life} seconds: ${dmg(N.necro.damage)} damage a blow.`, ankh: () => `Every ${N.ankh.every}th Frighter you hit bursts with light: ${dmg(N.ankh.damage)} damage all round.`, spirit: () => `A ghost repeats the last hit of your combo for ${pc(N.spirit.damageMult)} of its damage and stuns for ${N.spirit.stun} seconds.`,
    vamp: () => `Melee attacks heal you for ${pc(N.vamp.steal * h)} of their damage.`, icy: () => `Melee attacks slow Frighters by ${pc(1 - N.icy.slow)} for ${N.icy.time} seconds and do ${dmg(N.icy.dps)} damage a second.`, shroud: () => `Nobody stands in your way. Walking through a Frighter: ${dmg(N.shroud.damage)} damage, and speed \u2212${pc(1 - N.shroud.slow)} for ${N.shroud.time} seconds.`, agility: () => `Melee speed +${pc(N.agility.speed)}.`, effic: () => `Everything costs ${pc(N.effic.reduce)} less energy. Ultimate: ${one(costOf(P.id === 'jones' ? spellCost() : ULT))}.`,
    stoneform: () => P.stoneCd > 0 ? `Ready again in ${Math.ceil(P.stoneCd)} seconds.` : 'Ready: tap Block twice.',
    deathtouch: () => `${N.deathtouch.every - (P.dtN || 0)} more hits on Frighter minions until the next one kills.`,
    lurkfeet: () => P.diveCd > 0 ? `Ready again in ${Math.ceil(P.diveCd)} seconds.` : 'Ready: hold Block and press Jump.',
    frenzy: () => `${pc(minionsHere() * N.frenzy.each)} faster right now.`,
    berserk: () => `All damage +${pc(rageK())} right now. The lower your health, the more: up to +${pc(N.berserk.dmg)}.`, gravebell: () => `Tolls again in ${Math.max(0, Math.ceil(P.bellT == null ? N.gravebell.every : P.bellT))} seconds: stuns every Frighter minion for ${one(N.gravebell.stun)} second.`, evade: () => `${pc(N.evade.chance)} chance that an attack misses you.`, mecheye: () => `Projectiles do up to ${pc(N.mecheye.max)} more damage the further away the target is.`,
    poison: () => `Every hit poisons: ${dmg(N.poison.dps)} damage a second and speed \u2212${pc(N.poison.slow)}, up to ${N.poison.max} times over.`, monhand: () => `The hand brings you one Frighter minion after another, holds it still and squeezes it: ${dmg(N.monhand.squeeze)} damage a second.`, ventdoll: () => `Every shot and every throw of yours is copied for ${pc(N.ventdoll.dmg)} of its damage.`, hex: () => `Every ${N.hex.every} seconds a Frighter minion turns into a frog for ${N.hex.time} seconds.`,
    helper: () => `A pumpkin bomb for every ${N.helper.every} seconds your energy is full: ${dmg(N.helper.damage)} damage to everybody close by.`,
    blessing: () => `Last hit of your combo: +${pc(N.blessing.dmg)} damage, and paralyses for ${N.blessing.stun} seconds, bosses too.`, mirror: () => `${pc(N.mirror.chance)} of projectiles from the front fly back at ${N.mirror.mult} times their damage.`, magicskin: () => `Shield: ${Math.round(N.magicskin.shield - P.skinUsed)} of ${N.magicskin.shield}. Grows back after ${N.magicskin.wait} seconds without being hit.`,
    decoy: () => P.decWait > 0 ? `Ready again in ${Math.ceil(P.decWait)} seconds.` : `Ready: dash, and the straw man takes your place for ${N.decoy.time} seconds.`, emp: () => `A Special attack or Ultimate stuns all Frighters for 1 second per ${one(N.emp.per)} energy spent.`,
    kraken: () => `Six arms out of your back: each strikes somebody close to you now and then for ${dmg(N.kraken.damage)} damage and throws him back.`, hammer: () => `Circles you: ${dmg(N.hammer.damage)} damage and ${N.hammer.stun} seconds of stun for every Frighter minion it hits.`, stone: () => `Brings you back to life once, with ${pc(N.stone.hp)} of your health.`, dream: () => `Blocking an attack stuns the Frighter minions in front of you for ${one(N.dream.stun)} seconds.`, demon: () => `All damage +${pc(N.demon.dmg)}.`, angel: () => `Damage taken \u2212${pc(N.angel.reduce)}.`, celestial: () => `Energy +${N.celestial.regen} a second.`,
    // skills: their own text, and what is going on right now
    riposte: () => r.desc + (P.ripUp ? ' Ready!' : left(P.ripCd, 'Again in')), weaver: () => r.desc + (P.lastSp ? ' Last spell: ' + OLDNAMES[P.lastSp] + '.' : ''), battlemage: () => r.desc + left(P.mageT), chargedstaff: () => r.desc + (P.chgN > 0 ? ` ${P.chgN} left.` : ''), demolition: () => `${r.desc} ${r.every - P.demN % r.every} more to go.`,
    callwild: () => r.desc + left(P.wildT), bloodpact: () => r.desc + left(P.pactT), bloodfeast: () => r.desc + (P.feastFree ? ' The next Drain is free.' : ''), undying: () => r.desc + (P.undUsed ? ' Used up in this stage.' : ' Ready.'), onenight: () => r.desc + left(P.nightCd, 'Again in'), goggles: () => r.desc + left(P.gogT), grace: () => `${r.desc} Shield: ${Math.round(P.shield)}.`, discharge: () => r.desc + left(r.every - P.disT, 'Again in')
  };
  return [(r[P.id] && r[P.id].name || r.name) + (n > 1 ? '  x' + n : ''), T[id] ? T[id]() : r.desc];
}
function perkTip() {
  const m = MOUSE, q = m && ICONS.find(i => m.x >= i.x && m.x < i.x + i.s && m.y >= i.y && m.y < i.y + i.s); if (!q) return; const [name, t] = as(q.q, () => perkNow(q.id, q.n)), f = PT ? 24 : 15, w = PT ? 560 : 330, F = (b, s) => fnt(b === 'bold' ? s + 1 : s), L = []; ctx.save(); ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left'; ctx.font = F('normal', f);
  let s = ''; for (const o of t.split(' ')) { if (s && ctx.measureText(s + ' ' + o).width > w - 24) { L.push(s); s = o; } else s = s ? s + ' ' + o : o; } L.push(s); const wide = Math.max(...L.map(l => ctx.measureText(l).width)); ctx.font = F('bold', f + 1); const bw = Math.ceil(Math.max(wide, ctx.measureText(name).width)) + 24, bh = Math.round(f * 1.35 * (L.length + 1)) + 16, x = clamp(Math.round(q.x), 8, W - bw - 8), y = Math.round(q.y - bh - 8);
  ctx.fillStyle = '#17101c'; ctx.fillRect(x, y, bw, bh); ctx.strokeStyle = '#8a5a4a'; ctx.lineWidth = 2; ctx.strokeRect(x + 1, y + 1, bw - 2, bh - 2); ctx.fillStyle = '#e0a13a'; ctx.fillText(name, x + 12, y + 8 + f); ctx.font = F('normal', f); ctx.fillStyle = '#e8dfc6'; L.forEach((l, i) => ctx.fillText(l, x + 12, y + 8 + f + Math.round(f * 1.35 * (i + 1)))); ctx.restore();
}
// bottom left: the perks, and above them the two Special attacks: the buttons, and what they cost. Grey = not enough energy
function drawMoves(H, side, w0) {      // side: on the right, for player 2. w0 = how wide the picture is here (an upright phone draws its HUD larger)
  const W_ = w0 || W;
  const names = []; Object.keys(P.minors).forEach(id => names.push([id, P.minors[id]]));
  B.perks.major.forEach(r => { if (P.perks.has(r.id)) names.push([r.id, 0]); }); for (const s of skillsOf(P)) names.push([s.id, 0]);
  const y1 = H - (names.length ? 66 : 20), wd = (t, f) => Math.ceil(wideOf(t, fnt(f)));
  const row = (label, y, ok, col, caps, note) => {
    if (devNow() === 'far') caps = []; const x0 = !side ? 14 : W_ - 14 - wd(label, 12) - 7 - caps.reduce((v, c) => v + Math.max(16, wd(c, 10) + 8) + 3, 0) - Math.max(0, caps.length - 1) * 9 - (note ? wd(note, 11) + 2 : 0);
    let x = x0 + Math.ceil(words(label, x0, y, fnt(12), ok ? col : '#8c7f66', 3, 'rgba(0,0,0,.8)')) + 7;
    caps.forEach((c, i) => { if (i) { words('+', x - 1, y, fnt(11), '#b9aa8c', 3, 'rgba(0,0,0,.8)'); x += 7; } x = keyCap(c, x, y, ok); });
    if (note) words(note, x + 2, y, fnt(11), ok ? '#7ab8ff' : '#6d7686', 3, 'rgba(0,0,0,.8)');
  };
  ctx.save(); ctx.textBaseline = 'alphabetic'; const nm = k => (GUIDE[P.id].moves.find(m => m[0] === k) || [])[1].toUpperCase();
  for (const [k, y] of [['smelee', y1 - 19], ['srange', y1]]) { const c = P.c[k]; if (k === 'smelee' && P.kn) row('TELEPORT', y, true, '#ff6a72', [keyName('melee')], 'to the kunai'); else row(nm(k), y, !P.anc && !swordOut() && !(P.spCd > 0 && !(P.act && P.act.type === 'combo')) && canPay(spCost(k)) && !(spAmmo(k) && P.ammo < spAmmo(k) && !G.dev), '#e0a13a', [keyName('block'), keyName(k === 'smelee' ? 'melee' : 'range')], (!spCost(k) ? 'free' : Math.round(costOf(spCost(k)) * 10) / 10 + ' energy') + (c.move === 'drain' ? ', hold' : c.move === 'flask' && P.flNext ? ', next: ' + { boom: 'explosion', flame: 'fire', poison: 'poison', freeze: 'cold', shock: 'shock' }[P.flNext] : '')); }
  names.forEach(([id, n], i) => { const x = side ? W_ - 12 - (names.length - i) * 28 : 14 + i * 28, y = H - 28; ICONS.push({ x: (x - 2) * ICONK, y: (y - 20) * ICONK, s: 28 * ICONK, id, n, q: P }); ctx.fillStyle = 'rgba(0,0,0,.45)'; ctx.fillRect(x - 2, y - 20, 28, 28); drawSpr('perk_icons', 'icons', PERK_ICONS.indexOf(id), x + 12, y - 6, false, { scale: .78 }); if (n > 1) words('x' + n, x + 14, y + 6, fnt(11), '#ffd24a', 3, '#000'); });
  ctx.restore();
}
// the four spells around Jones while he is casting: blizzard above, earthquake below, the fireball in front of him (left or right casts it, so it has both arrows), the sword behind him with the melee button on it; grey if he cannot pay
const SPELL_ART = {
  fireball: ['....o....', '...oo....', '...ooo.o.', '.o.oyo.oo', '.oooyyooo', 'ooyyyyyoo', 'ooyywyyoo', '.oyywyyo.', '..oyyyo..'], blizzard: ['....w....', '.b..w..b.', '..b.w.b..', '...bwb...', 'wwwwwwwww', '...bwb...', '..b.w.b..', '.b..w..b.', '....w....'],
  sword: ['.......ww', '......wbw', '.....wbw.', '....wbw..', '.o.wbw...', '..obw....', '...o.....', '.so.o....', 'ss.......'], earthquake: ['....s....', '..s.ss.s.', '..sssy.ss', '.ssyyssss', 'ddddddddd', 'd.dd.d.dd', '..d..d..d', '.d..d....', '....d....'],
  beam: ['.v.......', '..v.p....', '.pvpp....', 'pwwwppppp', 'wwwwwwwww', 'pwwwppppp', '.pvpp....', '..v.p....', '.v.......'], nature: ['......ggg', '....ggGGg', '...gGGgGg', '..gGGgGGg', '..gGgGGg.', '..ggGGgg.', '..gggg...', '.gg......', 'g........'] }, SPELL_INK = { g: '#3f8a2a', G: '#8fdc5a', o: '#ff8a2a', y: '#ffd24a', w: '#ffffff', b: '#7ab8ff', s: '#c09a62', d: '#7a5634', p: '#ff8cf0', v: '#a050f0' };
function aimGuide() {
  const a = P.act; if (!a || a.type !== 'aim' || G.state === 'entrance') return; const k = Math.min(1, a.t / .12), ok = spellsLeft() > 0, x = clamp(P.x - cam.x, 150, W - 150), y = clamp(P.z - P.y - 50, 150, H - 134), f = P.face; ctx.save(); ctx.textBaseline = 'alphabetic';
  for (const [d, dx, dy] of [['u', 0, -100], ['d', 0, 94], [f > 0 ? 'r' : 'l', f * 112, 0], ['melee', -f * 116, -86], ['range', -f * 130, 0], ['block', -f * 116, 86]]) {
    const btn = d.length > 1, sp = AIM[d] || { melee: 'sword', range: 'beam', block: 'nature' }[d], X = Math.round(x + dx * (.6 + .4 * k)), Y = Math.round(y + dy * (.6 + .4 * k)), c = ok ? SPELL_COLS[sp] : '#7d7468', L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L; ctx.globalAlpha = k * (ok ? 1 : .75);
    ctx.fillStyle = 'rgba(12,8,18,.78)'; ctx.beginPath(); ctx.arc(X, Y, 24, 0, 7); ctx.fill(); ctx.strokeStyle = c; ctx.lineWidth = 2.5; ctx.stroke();
    if (!btn) for (const s of uy ? [1] : [1, -1]) { const vx = ux * s, vy = uy * s; ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(X + vx * 38, Y + vy * 38); ctx.lineTo(X + vx * 29 - vy * 8, Y + vy * 29 + vx * 8); ctx.lineTo(X + vx * 29 + vy * 8, Y + vy * 29 - vx * 8); ctx.fill(); }
    SPELL_ART[sp].forEach((row, j) => { for (let i = 0; i < 9; i++) if (row[i] !== '.') { ctx.fillStyle = ok ? SPELL_INK[row[i]] : '#8d8478'; const q = d === 'l' ? 8 - i : i; ctx.fillRect(X - 13 + q * 3, Y - 13 + j * 3, 3, 3); } });
    if (btn) { const n = keyName(d), w = Math.max(16, Math.ceil(wideOf(n, fnt(10))) + 8); keyCap(n, X - w / 2, Y - 24, ok, c); }
    text(P.skin ? OLDNAMES[sp] : SPELL_LABEL[sp], X, d === 'u' ? Y - 40 : d === 'd' ? Y + 52 : Y + 40, P.skin ? 17 : 13, c, 'center', P.skin ? 'old' : '');
  } ctx.restore();
}
const SPELL_LABEL = { fireball: 'Fireball', sword: 'Spell sword', earthquake: 'Earthquake', blizzard: 'Blizzard', beam: 'Arcane laser', nature: 'Nature shield' };
// Jones' bar: a marker at every spell's worth of energy, gold as far as whole spells reach, blue for what is on its way to the next one
const lackBar = (x, y, w, h) => { if (P.lackT > 0 && Math.floor(P.lackT * 12) % 2) { ctx.fillStyle = 'rgba(255,40,40,.75)'; ctx.fillRect(x - 2, y - 2, w + 4, h + 4); } };      // he has just tried something he has no energy for
const notch = (x, y, h) => { ctx.fillStyle = '#120a14'; ctx.fillRect(Math.round(x) - 2, y - 2, 4, h + 4); ctx.fillStyle = '#e8dfc6'; ctx.fillRect(Math.round(x) - 1, y - 3, 2, h + 6); }, ultNotch = (x, y, w, h) => { if (P.powerMax > costOf(ULT) + .5) notch(x + w * costOf(ULT) / P.powerMax, y, h); };
function spellBar(x, y, w, h) {
  const n = spellsLeft(), c = costOf(spellCost()), M = P.powerMax, p = G.dev ? M : P.power, full = n * c / M, blink = Math.floor(G.clock * 6) % 2; bar(x, y, w, h, 0, '#000'); ctx.fillStyle = '#3a7bd5'; ctx.fillRect(x, y, w * clamp(p / M, 0, 1), h);
  if (n) { ctx.fillStyle = blink && p >= M - .01 ? '#ffe27a' : '#e0a13a'; ctx.fillRect(x, y, w * full, h); ctx.fillStyle = 'rgba(255,246,200,.75)'; ctx.fillRect(x, y, w * full, 2); } for (let k = c; k < M - .5; k += c) notch(x + w * k / M, y, h); lackBar(x, y, w, h);
}
const spellText = () => { const n = spellsLeft(); return n ? n + (n > 1 ? ' SPELLS READY' : ' SPELL READY') + keyTag('special') : ''; };
function drawZapLine(f, p, x, y) {
  const x1 = f.x1 - cam.x, L = Math.abs(x1 - x), d = sgn(x1 - x) || 1; ctx.save(); ctx.beginPath(); ctx.rect(Math.min(x, x1) - 12, y - 70, L + 24, 140); ctx.clip(); drawSpr('zapline', 'fx', fxAt('zapline', p), x, y, d < 0); ctx.restore();
}
function drawCloud(f, p, x, y) {
  const R = PN().boots.pushRadius, fr = fxAt('puff', p); for (let k = 0; k < 5; k++) { const q = (k - 2) / 2; drawSpr('puff', 'fx', fr, x + q * R * (.35 + p * .65), y + 6 - (k % 2) * 5, k % 2 === 1); }
}
// The Infernal Drake has longer rows than the others: he coils before he claws, rears up before he slams, drops onto all fours to breathe fire
const step = (p, T) => { let k = 0; while (k < T.length && p >= T[k]) k++; return k; };
function drakeFrame(e) {
  const st = e.state, t = e.cur && e.cur.a.type;
  if (st === 'swing') return ['swing', e.swT < e.sw.windup ? step(e.swT / e.sw.windup, [.15, .36, .6, .86]) : 5 + step(e.swT - e.sw.windup, [.1, .24, .46])];
  if (st === 'p2laser') { const l = e.lz, q = e.q2; if (l.st === 'crouch') return ['jump', l.t < q.windup * .5 ? 0 : 1]; if (l.st === 'up' && l.t < q.rise * .7) return ['jump', l.t < q.rise * .3 ? 2 : 3]; if (l.st === 'down') return ['jump', 4]; const an = 'aim' + l.k; return [an, frameAt(e.d.sprite, an, G.clock)]; }
  if (st === 'recover' && e.landT === 0 && !e.cur) return ['jump', e.rt > .34 ? 5 : e.rt > .12 ? 6 : 0];
  if (st === 'p2cast') { const c = e.pc; return ['stomp', c.t < c.wind ? step(c.t / c.wind, [.15, .34, .54, .8]) : 5 + step(c.t - c.wind, [.1, .3, .42])]; }
  if (st === 'slam') { const q = e.sl, a = q.a; return ['jump', q.t < a.riseTime * .5 ? 2 : q.t < a.riseTime + a.airTime * .6 ? 3 : 4]; }
  if (st === 'wind') { const p = e.wt / e.windup; if (t === 'slam') return ['jump', p < .3 ? 0 : 1]; if (t === 'shoot') return ['range', p < .16 ? 0 : p < .38 ? 1 : p < .52 ? 2 : p < .76 ? 3 : 4]; }
  if (st === 'recover' && t === 'slam') return e.rt > .7 ? ['jump', 5] : e.rt > .3 ? ['jump', 6] : ['jump', 0];
  if (st === 'recover' && t === 'shoot') { const q = e.cur.a.rest || .4; return ['range', e.rt > q * .64 ? 5 : e.rt > q * .28 ? 6 : 7]; }
  return null;
}
// the ground gives way: broken earth with fire in it, stones, dust, embers. k = size
function breakGround(x, z, k) {
  addFx('cracks', x, z, 0, { dur: 2.6, k: .5 * k }); addFx('crackhit', x, z, 0, { dur: 2.2, k: 1.15 * k }); cam.shake = Math.max(cam.shake, 20 * k); AU.sfx('quake', 1.15, .7);
  for (let q = 0; q < 9; q++) { const a = q / 9 * Math.PI * 2 + rnd(-.2, .2), d = rnd(24, 150) * k; addFx('shaft', x + Math.cos(a) * d, clamp(z + Math.sin(a) * d * .36, ZMIN - 6, ZMAX + 14), 0, { dur: rnd(.5, 1.1), delay: d / 1100, w: rnd(10, 24) * k, h: rnd(50, 120) * k }); }
  for (let q = 0; q < 18 * k; q++) fx.push({ kind: 'debris', x: x + rnd(-90, 90) * k, z: z + rnd(-20, 20), y: 0, vx: rnd(-130, 130), vy: rnd(200, 520), t: 0, delay: rnd(0, .07), dur: 1, rot: rnd(0, 6), sc: rnd(.7, 1.9) });
  for (let q = 0; q < 10; q++) { const s = q % 2 ? 1 : -1; addFx('dust', x + s * rnd(16, 130) * k, z + rnd(-12, 18), 0, { dur: rnd(.6, 1), scale: rnd(.7, 1.3) * k, face: s, delay: rnd(0, .1), alpha: .8 }); }
  for (let q = 0; q < 22 * k; q++) addFx('cinder', x + rnd(-80, 80) * k, z + rnd(-14, 18), rnd(0, 20), { dur: rnd(.5, 1.2), vx: rnd(-170, 170), vy: rnd(60, 330) });
}
// everything he stirs up as he moves; runs once a frame
function drakeFx(e, dt) {
  const f = e.face, st = e.state, fr = drakeFrame(e) || (e.moving ? ['walk', frameAt('dragon_boss', 'walk', e.at)] : ['stand', 0]), key = fr[0] + fr[1], first = key !== e.fxK; e.fxK = key; if (e.air) return;
  if (fr[0] === 'walk' && first && (fr[1] === 0 || fr[1] === 4)) { cam.shake = Math.max(cam.shake, 2.6); AU.sfx('fist', .5, .5); for (const d of [-1, 1]) addFx('dust', e.x + f * 32 + d * 25, e.z + 4, 0, { dur: .5, scale: .7, face: d, alpha: .6 }); }
  if (key === 'jump2' && first) { for (let k = 0; k < 10; k++) addFx('dust', e.x + (k % 2 ? 1 : -1) * rnd(15, 180), e.z + rnd(-10, 14), 0, { dur: rnd(.6, .9), scale: rnd(.9, 1.7), face: k % 2 ? 1 : -1, alpha: .8 }); addFx('crackhit', e.x, e.z, 0, { dur: 1.4 }); cam.shake = Math.max(cam.shake, 10); AU.sfx('cloak', .55, 1.2); }
  if (st === 'wind' && fr[0] === 'range' && fr[1] >= 2) { const M = e.cur.a.muzzle, mx = e.x + f * (M[0] - 47), my = M[1]; if (Math.random() < dt * 60) { const a = rnd(0, 6.28), d = rnd(56, 110); addFx('cinder', mx + Math.cos(a) * d, e.z + 2, my + Math.sin(a) * d, { dur: .3, vx: -Math.cos(a) * d * 3, vy: -Math.sin(a) * d * 3 }); } if (fr[1] === 3 && first) for (const d of [-1, 1]) addFx('dust', e.x + f * 90 + d * 29, e.z + 5, 0, { dur: .45, scale: .7, face: d }); }
  if (fr[0] === 'swing' && fr[1] === 6 && first) { const x = e.x + f * 166; addFx('crackhit', x, e.z + 2, 0, { dur: 1.2, k: 1.1 }); cam.shake = Math.max(cam.shake, 7); for (let k = 0; k < 14; k++) addFx('cinder', x + rnd(-30, 20) * f, e.z + 3, rnd(0, 26), { dur: rnd(.3, .7), vx: f * rnd(20, 230), vy: rnd(40, 240) }); for (let k = 0; k < 6; k++) fx.push({ kind: 'debris', x: x + rnd(-20, 20), z: e.z + rnd(-4, 8), y: 0, vx: f * rnd(0, 120), vy: rnd(140, 340), t: 0, delay: 0, dur: .7, rot: rnd(0, 6), sc: rnd(.6, 1.2) }); }
}
// A minion that has been hit or stunned: knocked back, doubled over, and back on guard. As long as a stun lasts he stands bent and sways
const reels = e => !e.boss && !e.rival && !e.dead && !e.cut && !e.held && !e.limb && !e.big && e.state !== 'latch' && !(e.spawnT > 0) && !!SP[e.d.sprite].anims.hurt && (e.stun > 0 || e.flyer && (e.dazeT > 0 || e.shockT > 0 || e.fs === 'hover' && e.ouch < .26));
function reelFrame(e) {
  const an = SP[e.d.sprite].anims, row = e.bx && ['open', 'out', 'bite'].includes(e.bx.st) && an.hurt_o ? 'hurt_o' : e.rage && an.hurt_r ? 'hurt_r' : e.rage && an.hurt_m ? 'hurt_m' : 'hurt', u = e.ouch >= 0 ? e.ouch : 9, left = e.flyer ? Math.max(e.stun || 0, e.dazeT || 0, e.shockT || 0, .26 - u) : e.stun;
  return [row, u < .07 ? 0 : u < .15 ? 1 : left < .08 ? 3 : 2 + Math.floor(e.at * 3.5) % 2];
}
const lookE = e => e.d.mind === 'infested' && e.mn && e.mn.st === 'lash' && e.state === 'move' && !e.dead && !e.cut && !reels(e) && !e.held && !e.lau && !(e.fell > 0) ? 'infestedlash' : e.d.emp && e.state === 'mon' && e.mo.k === 'stretch' && !e.dead ? 'comstretch' : e.big ? e.big.sprite : e.bx && e.bx.st === 'bite' && !e.dead && !reels(e) && !e.held && !e.lau && !(e.fell > 0) ? 'jackbite' : e.d.sprite;      // (some have more than one set of pictures)
// ------------------------------------------------------------ THE FOURTH FRIGHTER MINION OF EVERY STAGE (v109)
// Each of them has a head of its own (`mind` in js/balance.js). e.mn = what goes on in it: st = what he is doing, t = for how long, cd = until his next special move. MINDS[..] returns true if he has been dealt with, false = he walks and strikes like everybody else
const mindTo = (e, st) => { const m = e.mn; m.st = st; m.t = 0; m.on = false; e.moving = false; return true; }, mindOf = e => e.mn || (e.mn = { st: '', t: 0, cd: rnd(.5, 1.8) }), upright = () => P.state !== 'down' && P.hp > 0 && G.state !== 'dying';
const others = (e, r) => enemies.filter(o => o !== e && !o.dead && !o.boss && !(o.spawnT > 0) && !o.air && !o.held && o.inView && !o.d.solo && Math.abs(o.x - e.x) < r).sort((a, b) => Math.abs(a.x - e.x) - Math.abs(b.x - e.x));
function mindWalk(e, tx, tz, v, dt) {
  if (!e.inView) tx = clamp(e.x, cam.x + 70, cam.x + W - 70); const mx = tx - e.x, mz = tz - e.z; e.moving = false; if (Math.abs(mx) <= 5 && Math.abs(mz) <= 5) return;
  v *= slowF(e); e.x += sgn(mx) * Math.min(1, Math.abs(mx) / 12) * v * dt; e.z = clamp(e.z + sgn(mz) * Math.min(1, Math.abs(mz) / 12) * v * .7 * dt, ZMIN, ZMAX); e.moving = true;
}
function turnSlowly(e, wait, dt) { const dx = P.x - e.x, s = dx > 0 ? 1 : -1; if (s === e.face || Math.abs(dx) <= 6) { e.mn.tw = 0; return; } if ((e.mn.tw = (e.mn.tw || 0) + dt) >= wait) { e.face = s; e.mn.tw = 0; } }
const mindHits = (e, a, b, y1, dz, dmg) => strike(e, () => { if (!hitsPlayer(Math.min(a, b), Math.max(a, b), 0, y1, e.z, dz)) return false; hurtPlayer(dmg * S().dmgMult, e.x, e); return true; });
const bits = (x, z, y, n, C, v) => { for (let k = 0; k < n; k++) addFx('rind', x + rnd(-14, 14), z + 2, y + rnd(-6, 10), { dur: rnd(.35, .8), vx: rnd(-v, v), vy: rnd(40, v * 1.4), s: rnd(2, 5), col: C[k % C.length] }); };
const BARK = ['#584230', '#7c6048', '#36281c'], CHINA = ['#f4f1e2', '#dedac6', '#4e6cac'], GOOP = ['#a8c43c', '#7a2a4a', '#5c8a2a', '#c04a54'], SPARKY = '120,200,255';
const MINDS = {
  // Scarab Swarm: a carpet. It does not strike, it nibbles at whoever stands in it
  scarabs(e, m, dt) {
    const q = e.d.nibble; if (Math.abs(P.x - e.x) < q.r && Math.abs(P.z - e.z) < q.depth && (m.n = (m.n || 0) - dt) <= 0) { m.n = q.tick; if (strike(e, () => { if (P.state === 'down' || P.inv > 0 || P.y > 14 || Math.abs(P.x - e.x) > q.r || Math.abs(P.z - e.z) > q.depth) return false; if (P.fake) P.fake(q.dmg, e.x, e); else sap(q.dmg * S().dmgMult, '#ffb45a'); return true; })) AU.sfx('nip', rnd(1.1, 1.4), .5); } return false;
  },
  // Living Stump: takes up a place in the street, pulls in his arms and is a stump until somebody comes past
  stump(e, m, dt) {
    const q = e.d.grasp, dx = P.x - e.x, ad = Math.abs(dx);
    if (!m.up) {
      if (m.st === '') { m.post = clamp(e.x < cam.x + W / 2 ? cam.x + rnd(110, 380) : cam.x + W - rnd(110, 380), cam.x + 60, cam.x + W - 60); m.pz = clamp(e.z + rnd(-30, 30), ZMIN, ZMAX); return mindTo(e, 'come'); }
      if (m.st === 'come') { e.face = m.post > e.x ? 1 : -1; mindWalk(e, m.post, m.pz, e.d.speed * 1.5, dt); if (e.inView && (Math.abs(m.post - e.x) < 7 || m.t > 12)) mindTo(e, 'sleep'); return true; }
      if (m.st === 'sleep') { e.moving = false; if (upright() && ad < q.near && Math.abs(P.z - e.z) < 70 || m.t > q.nap) { e.face = dx > 0 ? 1 : -1; mindTo(e, 'wake'); AU.sfx('creak', .9); bits(e.x, e.z, 8, 8, BARK, 110); } return true; }
      if (m.st === 'wake') { if (m.t > .5) { m.up = true; m.cd = rnd(.6, 1.6); mindTo(e, ''); } return true; }
    }
    if (m.st === 'grasp') {
      if (m.t < m.w - .3) { m.tx = P.x; m.tz = P.z; if (ad > 6) e.face = dx > 0 ? 1 : -1; }
      if (m.t >= m.w && !m.on) {
        m.on = true; AU.sfx('creak', .7); AU.sfx('quake', 1.4, .6); cam.shake = Math.max(cam.shake, 4); bits(m.tx, m.tz, 4, 12, BARK, 150);
        strike(e, () => { if (P.state === 'down' || P.inv > 0 || P.y > 16 || !inSpot(m.tx, m.tz, q.r, q.r * .42)) return false; const kept = guarding(e.x); hurtPlayer(q.dmg * S().dmgMult, e.x, e); if (!P.fake && !kept && P.hp > 0 && P.state !== 'down' && !P.root) { P.root = { x: P.x, z: P.z, t: 0, n: q.hits, hold: q.hold, by: e, last: P.act }; P.act = null; addText(P.x, P.z, 96, 'STUCK', '#c8a878', 14); } return true; });
      }
      if (m.t > m.w + .55) { m.cd = rr(q.every); mindTo(e, ''); } return true;
    }
    if (m.cd <= 0 && ad > 70 && ad < q.range && e.inView && upright() && !P.root) { m.w = q.windup * WF(); m.tx = P.x; m.tz = P.z; AU.sfx('creak', 1.1); return mindTo(e, 'grasp'); } return false;
  },
  // Blood Priestess: never strikes. Her blood runs over to one of the others and closes his wounds, until somebody hits her or comes too close
  priestess(e, m, dt) {
    const q = e.d.mend; if (m.st === 'mend') {
      const o = m.to; if (!o || o.dead || o.held || o.air || Math.abs(o.x - e.x) > q.range * 1.3) { m.cd = .6; return mindTo(e, ''); } e.face = o.x > e.x ? 1 : -1; o.hp = Math.min(o.maxHp, o.hp + o.maxHp * q.heal * dt); if ((m.n = (m.n || 0) - dt) <= 0) { m.n = 1; if (o.hp < o.maxHp) { addText(o.x, o.z, o.y + o.h + 10, '+' + Math.round(o.maxHp * q.heal), '#ff6a7a'); AU.sfx('heal', .7, .35); } }
      if (upright() && Math.abs(P.x - e.x) < 105 && m.t > 1.6) { m.cd = 1.8; mindTo(e, ''); } return true;
    }
    if (m.cd <= 0 && e.inView) { const L = others(e, q.range).sort((a, b) => a.hp / a.maxHp - b.hp / b.maxHp); if (L.length) { m.to = L[0]; m.n = .4; AU.sfx('chant', 1.25, .45); return mindTo(e, 'mend'); } m.cd = .5; } return false;
  },
  // Tesla Zombie: fills himself up, then all of it goes into the floor. Whoever hits him while he glows gets it as well (see mindBlow)
  tesla(e, m, dt) {
    const q = e.d.zap; if (m.st === 'charge') {
      if ((m.n -= dt) <= 0) { m.n = .22; AU.sfx('tick', 1.6, .5); addFx('voltbit', e.x + rnd(-20, 20), e.z + 2, rnd(20, 90), { dur: .3, vx: rnd(-80, 80), vy: rnd(-40, 120) }); }
      if (m.t >= m.w) { mindTo(e, 'zap'); AU.sfx('zap', .8); AU.sfx('voltHit', .7); cam.shake = Math.max(cam.shake, 6); for (let k = 0; k < 2; k++) addFx('ring', e.x, e.z, 3, { dur: .3 + k * .12, col: SPARKY, r: q.radius * (1 + .3 * k) }); strike(e, () => { if (P.state === 'down' || P.inv > 0 || P.y > 18 || !inSpot(e.x, e.z, q.radius, q.depth)) return false; hurtPlayer(q.dmg * S().dmgMult, e.x, e); if (!P.fake && P.hp > 0) afflict({ numb: q.numb }); return true; }); } return true;
    }
    if (m.st === 'zap') { if (m.t > .55) { m.cd = rr(q.every); mindTo(e, ''); } return true; }
    if (m.cd <= 0 && e.inView && upright() && Math.abs(P.x - e.x) < q.near && Math.abs(P.z - e.z) < 36) { m.w = q.windup * WF(); m.n = 0; AU.sfx('boltcharge', .8, .7); return mindTo(e, 'charge'); } return false;
  },
  // Sewn Beast: slow to turn round. In front of him are the tusks, behind him the hooves
  beast(e, m, dt) {
    const q = e.d.ram, k = e.d.kick, dx = P.x - e.x, ad = Math.abs(dx), dz = Math.abs(P.z - e.z); m.kc = (m.kc || 0) - dt;
    if (m.st === 'low') { if (m.t < m.w - q.lock) e.z = clamp(e.z + clamp(P.z - e.z, -110 * dt, 110 * dt), ZMIN, ZMAX); if (m.t >= m.w) { mindTo(e, 'ram'); m.x0 = e.x; AU.sfx('hoof', .8); AU.sfx('growl', 1.3); } return true; }
    if (m.st === 'ram') {
      const x0 = e.x; e.x += e.face * q.speed * slowF(e) * dt; if ((m.n = (m.n || 0) - dt) <= 0) { m.n = .16; AU.sfx('hoof', rnd(.85, 1), .6); addFx('dust', e.x - e.face * 30, e.z + 2, 0, { dur: .4, scale: .5, face: -e.face }); }
      if (!m.on && mindHits(e, x0, e.x + e.face * 46, 84, q.depth, q.dmg)) m.on = true; const wall = e.x < cam.x + 26 || e.x > cam.x + W - 26;
      if (Math.abs(e.x - m.x0) > q.reach || wall || m.t > 2) { m.cd = rr(q.every); mindTo(e, ''); e.state = 'recover'; e.rt = wall ? 1.3 : .7; if (wall) { AU.sfx('thump', .8); cam.shake = Math.max(cam.shake, 4); } } return true;
    }
    if (m.st === 'kick') { if (m.t >= m.w && m.t < m.w + .14) { if (!m.sfx) { m.sfx = true; AU.sfx('hoof', .7); AU.sfx('heft', 1.1); } if (!m.on && mindHits(e, e.x, e.x - e.face * k.reach, 74, 24, k.dmg)) m.on = true; } if (m.t > m.w + .42) { m.kc = k.rest; m.sfx = false; mindTo(e, ''); } return true; }
    const front = sgn(dx) === e.face; if (e.inView && upright()) {
      if (!front && ad < k.reach + 12 && dz < 24 && m.kc <= 0) { m.w = k.windup * WF(); m.sfx = false; return mindTo(e, 'kick'); }
      if (front && m.cd <= 0 && ad < q.range && dz < 80) { m.w = q.windup * WF(); AU.sfx('growl', 1.2, .8); return mindTo(e, 'low'); }
    }
    turnSlowly(e, q.turn, dt); if (front || !e.inView) mindWalk(e, ad > 84 ? P.x - sgn(dx) * 80 : e.x, P.z, e.d.speed, dt); else e.moving = false; if (!e.inView) e.face = e.x < cam.x + W / 2 ? 1 : -1; return true;
  },
  // Lantern Ghost: everybody in her light is faster. Without her lantern she comes herself
  lantern(e, m, dt) {
    if (e.bare) return false; const q = e.d.light; e.swCd = Math.max(e.swCd, .4); let n = 0; for (const o of enemies) if (o !== e && !o.dead && !o.boss) { n++; if (Math.abs(o.x - e.x) < q.radius && Math.abs(o.z - e.z) < 110) o.quick = G.clock + .2; }
    m.lone = n || !e.inView ? 0 : (m.lone || 0) + dt; if (e.hp < e.maxHp * q.at || m.lone > 3.5) dropLantern(e); return false;
  },
  // Barnacle Brute: nothing gets past the claw (mindGuard). His back is open, and so is he after a blow
  brute(e, m, dt) {
    const q = e.d.claw, dx = P.x - e.x, ad = Math.abs(dx), front = sgn(dx) === e.face;
    if (m.st === 'swing') {
      if (m.t >= m.w && m.t < m.w + .13) { if (!m.sfx) { m.sfx = true; blow(e); AU.sfx('slam', 1.1, .7); cam.shake = Math.max(cam.shake, 7); addFx('ring', e.x + e.face * 56, e.z + 3, 2, { dur: .3, col: '214,210,196', r: 66 }); addFx('dust', e.x + e.face * 60, e.z + 3, 0, { dur: .5, scale: .8, face: e.face }); } if (!m.on && mindHits(e, e.x - e.face * 10, e.x + e.face * q.reach, 130, 26, q.dmg)) m.on = true; }
      if (m.t > m.w + .3) mindTo(e, 'tired'); return true;
    }
    if (m.st === 'tired') { if (m.t > q.tired) { m.cd = .5; mindTo(e, ''); } return true; }
    if (m.blk > 0) m.blk -= dt; if (e.inView && upright() && front && m.cd <= 0 && ad < q.reach + 4 && Math.abs(P.z - e.z) < 22) { m.w = q.windup * WF(); m.sfx = false; noiseOf(e, .6, .8); return mindTo(e, 'swing'); }
    turnSlowly(e, q.turn, dt); if (!e.inView) e.face = e.x < cam.x + W / 2 ? 1 : -1; if ((front || !e.inView) && !(m.blk > 0)) mindWalk(e, ad > 68 ? P.x - sgn(dx) * 64 : e.x, P.z, e.d.speed, dt); else e.moving = false; return true;
  },
  // Magma Crawler: the ground burns where he has been
  magma(e, m) {
    const q = e.d.trail; if (e.inView && (m.x0 == null || Math.abs(e.x - m.x0) + Math.abs(e.z - m.z0) * 1.6 > q.step)) { m.x0 = e.x; m.z0 = e.z; if (hazards.filter(h => h.kind === 'embers').length < 40) hazards.push({ kind: 'embers', t: 0, x: e.x, z: clamp(e.z + 1, ZMIN, ZMAX), dur: q.time, r: q.r, dmg: q.dmg * S().dmgMult, flip: Math.random() < .5 }); } return false;
  },
  // Fallen Choirboy: when his song is over, those around him stand behind a shield
  choir(e, m, dt) {
    const q = e.d.song; if (m.st === 'sing') {
      if ((m.n -= dt) <= 0) { m.n = .3; addFx('mote', e.x + e.face * 14 + rnd(-6, 6), e.z + 2, 78, { dur: .7, vx: e.face * 30, vy: 50 }); } if (m.t >= q.time) { m.cd = rr(q.every); AU.sfx('holy', .7, .6); for (const o of others(e, q.range).slice(0, q.count)) { o.ward = { hp: o.maxHp * q.ward, max: o.maxHp * q.ward, end: G.clock + q.last }; addFx('ring', o.x, o.z, o.y + o.h * .5, { dur: .4, col: '255,90,90', r: o.h * .7 }); } mindTo(e, ''); } return true;
    }
    if (m.cd <= 0 && e.inView) { if (others(e, q.range).some(o => !warded(o))) { m.n = 0; AU.sfx('chant', .8, .6); return mindTo(e, 'sing'); } m.cd = .6; } return false;
  },
  // Bog Leech: a wake in the mud nobody can hit. Up close she comes out, leaps, holds on and drinks energy
  leech(e, m, dt) {
    const q = e.d.drink, dx = P.x - e.x, ad = Math.abs(dx), dz = P.z - e.z;
    if (e.state === 'latch') {
      e.air = false; e.x = P.x + P.face * 12; e.z = P.z + 1; e.y = 0; e.face = -P.face; const w = P; if (P.state === 'down' || P.latch !== e || P.hp <= 0) { detach(e); m.cd = 1.5; mindTo(e, 'up'); return true; }
      if (!G.dev && P.power != null) P.power = Math.max(0, P.power - q.drain * dt); if ((m.n -= dt) <= 0) { m.n = .5; AU.sfx('suck', 1.2, .8); addText(w.x, w.z, 92, '-' + Math.round(q.drain * .5) + ' energy', '#8fd0ff'); for (let k = 0; k < 4; k++) addFx('mote', w.x + rnd(-10, 10), w.z + 2, rnd(30, 60), { dur: .5 }); }
      if (m.t > q.hold || e.hitsL >= q.hits) { detach(e); m.cd = 1.5; mindTo(e, 'up'); } return true;
    }
    if (m.st === '' || m.st === 'swim') {
      if (m.st === '') { mindTo(e, 'swim'); m.wait = rnd(.4, 1.2); } e.air = true; e.y = 0; if (ad > 6) e.face = dx > 0 ? 1 : -1; mindWalk(e, P.x - sgn(dx) * 80, P.z, e.d.speed, dt);
      if (e.inView && m.t > m.wait && (upright() && ad < 125 && Math.abs(dz) < 16 || m.t > 7)) { e.air = false; mindTo(e, 'rise'); AU.sfx('squelch', .9); bits(e.x, e.z, 6, 10, ['#3a3418', '#5c5426', '#2a2612'], 120); } return true;
    }
    if (m.st === 'rise') { if (m.t > q.windup * WF()) { mindTo(e, 'leap'); e.vy = 190; m.vx = clamp(dx, -170, 170) / .42; AU.sfx('leap', 1.3, .7); } return true; }
    if (m.st === 'leap') {
      e.x += m.vx * dt; e.vy -= 900 * dt; e.y = Math.max(0, e.y + e.vy * dt);
      if (!m.on && upright() && P.inv <= 0 && Math.abs(P.x - e.x) < (e.w + 26) / 2 && Math.abs(dz) < 18 && P.y < e.y + 50) { m.on = true; if (P.fake) P.fake(4, e.x, e); else if (guarding(e.x)) { guardHit(e.x, false, e); m.vx *= -.5; } else if (!P.latch && !P.root) { e.state = 'latch'; P.latch = e; e.hitsL = 0; m.t = 0; m.n = .1; e.moving = false; AU.sfx('squelch', 1.2); return true; } }
      if (e.y <= 0 && m.t > .1) { e.y = 0; e.vy = 0; m.cd = 1.2; mindTo(e, 'up'); } return true;
    }
    if (m.st === 'up') { e.y = 0; if (m.cd <= 0) { mindTo(e, 'dive'); AU.sfx('squelch', .7, .7); } return true; }
    if (m.st === 'dive') { if (m.t > .5) mindTo(e, ''); return true; } return mindTo(e, '');
  },
  // Hunchbacked Butler: the whole kitchen, one piece after another
  butler(e, m) {
    const q = e.d.serve, dx = P.x - e.x, ad = Math.abs(dx); if (m.st === 'throw' || m.st === 'lob') {
      if (m.t < m.w && ad > 6) e.face = dx > 0 ? 1 : -1; if (m.t >= m.w && m.k < m.L.length && m.t >= m.w + m.k * .2) serve(e, m.L[m.k++], q); if (m.t > m.w + m.L.length * .2 + .2) { m.cd = rr(q.every); mindTo(e, ''); } return true;
    }
    if (m.cd <= 0 && e.inView && upright() && ad < 580) { const r = Math.random(), fast = r < q.fast; m.L = fast ? shuffle(['knife', 'fork', 'spoon']).slice(0, 2) : [r < q.fast + q.wine ? 'goblet' : pick(['plate', 'bowl'])]; m.k = 0; m.w = q.windup * WF(); noiseOf(e, .35, .7); return mindTo(e, fast ? 'throw' : 'lob'); } return false;
  },
  // Pickpocket Monkey: takes something and runs
  monkey(e, m, dt) {
    const q = e.d.steal, dx = P.x - e.x, ad = Math.abs(dx); if (m.st === 'snatch') { if (m.t >= m.w && m.t < m.w + .12) { if (!m.sfx) { m.sfx = true; AU.sfx('snatch'); } if (!m.on) m.on = strike(e, () => { if (m.loot || !hitsPlayer(Math.min(e.x, e.x + e.face * 50), Math.max(e.x, e.x + e.face * 50), 0, 70, e.z, 20)) return false; pocket(e, m, q); return true; }); } if (m.t > m.w + .3) { m.cd = .9; mindTo(e, m.loot ? 'gloat' : ''); if (m.loot) AU.sfx('giggle', 1.5); } return true; }
    if (m.st === 'gloat') { if (m.t > .6) { mindTo(e, 'flee'); e.face = m.dir = e.x < P.x ? -1 : 1; } return true; }
    if (m.st === 'flee') { m.free = true; e.moving = true; e.x += m.dir * q.run * slowF(e) * dt; e.face = m.dir; if (e.x < cam.x - 44 || e.x > cam.x + W + 44) { const w = m.loot.who; addText(clamp(e.x, cam.x + 50, cam.x + W - 50), e.z, 70, 'Got away', '#ff8a7a', 14); AU.sfx('giggle', 1.3, .7); if (w) as(w, () => { P.emptyT = .4; }); e.dead = true; e.deadT = 99; } return true; }
    if (m.cd <= 0 && e.inView && upright() && ad < 46 && Math.abs(P.z - e.z) < 18) { m.w = q.windup * WF(); m.sfx = false; e.face = dx > 0 ? 1 : -1; return mindTo(e, 'snatch'); } return false;
  },
  // Crawler: up the edge of the screen, along the top of it, and down on somebody. m.h = how high its middle is on the wall, m.side = which wall (-1 left). Once it is on the ground it stays there
  skitter(e, m, dt) {
    if (m.gone) return false; const q = e.d.climb, v = q.speed * slowF(e), dx = P.x - e.x, edge = m.side < 0 ? cam.x + 20 : cam.x + W - 20, top = e.z - 3 - e.h, off = () => { m.gone = true; m.free = false; m.st = ''; };
    if (crawling(m) && Math.abs(e.y - m.y) > 9) { crawlFall(e); return false; }      // (something has taken it off the wall)
    if (m.st === '') { if (Math.random() > q.share) { off(); return false; } m.side = e.x < cam.x + W / 2 ? -1 : 1; m.free = true; m.off = rnd(-70, 70); return mindTo(e, 'come'); }
    if (m.st === 'come') { const d = edge - e.x; if (Math.abs(d) > 1) { e.face = d > 0 ? 1 : -1; e.moving = true; } e.x += clamp(d, -v * dt, v * dt); if (Math.abs(d) <= 1) { e.inView = true; m.h = 18; m.y = e.y = 0; m.hum = 0; mindTo(e, 'climb'); e.face = m.side; } return true; }
    if (crawling(m) && (m.hum -= dt) <= 0) { m.hum = .21; AU.sfx('crawlClimb', rnd(.9, 1.15), .5); }
    if (m.st === 'climb') {
      e.x = edge; e.face = m.side; m.h += v * dt; m.y = e.y = Math.max(0, Math.min(top, m.h - 18)); if (m.h > 130 && upright() && Math.abs(dx) < 105) { m.wall = true; return crawlDrop(e, m, q); } if (m.h >= e.z - 30) { mindTo(e, 'ceil'); m.wall = false; } return true;
    }
    if (m.st === 'ceil') {
      const tx = clamp(P.x + (upright() ? m.off * Math.max(0, 1 - m.t / 2.5) : 200 * Math.sin(m.t + m.off)), cam.x + 34, cam.x + W - 34), d = tx - e.x; if (Math.abs(d) > 5) e.face = d > 0 ? 1 : -1; if (m.t > .2) e.x = clamp(e.x + clamp(d, -v * dt, v * dt), cam.x + 20, cam.x + W - 20); e.z = clamp(e.z + clamp(P.z - e.z, -60 * dt, 60 * dt), ZMIN, ZMAX); m.y = e.y = e.z - 3 - e.h;
      if (m.t > .35 && (upright() && Math.abs(dx) < q.near || m.t > q.max)) return crawlDrop(e, m, q); return true;
    }
    if (m.st === 'hang') {
      if (m.wall) e.x = edge; if (m.t < m.w - .16) { m.tx = clamp(P.x, e.x - 150, e.x + 150); m.tx = clamp(m.tx, cam.x + 30, cam.x + W - 30); m.tz = P.z; } if (!m.wall) m.y = e.y = e.z - 3 - e.h;
      if (m.t >= m.w) { mindTo(e, 'drop'); m.x0 = e.x; m.z0 = e.z; m.y0 = e.y; e.face = m.tx > e.x ? 1 : -1; AU.sfx('crawlDrop', rnd(.94, 1.08)); } return true;
    }
    if (m.st === 'drop') {
      const u = Math.min(1, m.t / q.fall); e.x = m.x0 + (m.tx - m.x0) * u; e.z = clamp(m.z0 + (m.tz - m.z0) * u, ZMIN, ZMAX); e.y = m.y0 * (1 - u * u);
      if (!m.on && u > .6 && strike(e, () => { if (!hitsPlayer(e.x - 30, e.x + 30, e.y, e.y + e.h, e.z, 20)) return false; hurtPlayer(q.dmg * S().dmgMult, e.x, e); return true; })) { m.on = true; AU.sfx('crawlBite', .9); }
      if (u >= 1) { e.y = 0; mindTo(e, 'land'); AU.sfx('crawlLand', rnd(.94, 1.08)); for (const s of [-1, 1]) addFx('dust', e.x + s * 16, e.z + 2, 0, { dur: .35, scale: .45, face: s }); } return true;
    }
    if (m.st === 'land') { if (m.t > .34) { off(); e.swCd = .25; } return true; } off(); return false;
  },
  // Infested Soldier: keeps his distance, and his arm does not
  infested(e, m, dt) {
    const q = e.d.limb, dx = P.x - e.x, ad = Math.abs(dx); if (m.st === 'lash') {
      if (m.t < m.w - q.lock) { if (ad > 6) e.face = dx > 0 ? 1 : -1; e.z = clamp(e.z + clamp(P.z - e.z, -55 * dt, 55 * dt), ZMIN, ZMAX); } const u = m.t - m.w; if (u < 0) return true;
      if (!m.sfx) { m.sfx = true; AU.sfx('limbStretch', rnd(.95, 1.06)); } if (!m.on && u > .04 && u < .38 && mindHits(e, e.x, e.x + e.face * (38 + LIMBL[Math.min(7, Math.floor(u / .07))]), 86, q.depth, q.dmg)) { m.on = true; AU.sfx('limbHit'); }
      if (u > .68) { m.cd = rr(q.every); mindTo(e, ''); } return true;
    }
    if (m.cd <= 0 && e.inView && upright() && ad < q.range && Math.abs(P.z - e.z) < 24) { m.w = q.windup * WF(); m.sfx = false; e.face = dx > 0 ? 1 : -1; AU.sfx('limbWind', rnd(.95, 1.06), .8); return mindTo(e, 'lash'); } return false;
  },
  // Alien Worm: cracks in the ground that nobody can hit. They stop next to somebody, and then there is a mouth
  sandworm(e, m, dt) {
    const q = e.d.burrow, dx = P.x - e.x, ad = Math.abs(dx), dz = P.z - e.z, f = e.face;
    if (m.st === '') { mindTo(e, 'dig'); m.hum = 0; m.lx = e.x; m.sd = Math.random() < .5 ? -1 : 1; }
    if (m.st === 'dig') {
      e.air = true; e.y = 0; let tx = P.x + m.sd * q.gap; if (tx < cam.x + 46 || tx > cam.x + W - 46) { m.sd = -m.sd; tx = P.x + m.sd * q.gap; } const gx = tx - e.x; if (Math.abs(gx) > 8) e.face = gx > 0 ? 1 : -1; mindWalk(e, tx, P.z, e.d.speed, dt);
      if (e.inView && (m.hum -= dt) <= 0) { m.hum = .34; AU.sfx('wormDig', rnd(.9, 1.1), .7); } if (Math.abs(e.x - m.lx) > 46) { m.lx = e.x; addFx('crackhit', e.x - e.face * 24, e.z + 1, 0, { cold: true, dur: 1.5, k: .42 }); if (Math.random() < .5) cam.shake = Math.max(cam.shake, 2); }
      if (e.inView && m.t > .8 && (upright() && Math.abs(gx) < 16 && Math.abs(dz) < 14 || m.t > 9)) { mindTo(e, 'still'); m.w = q.pause * WF(); AU.sfx('wormRumble'); } return true;
    }
    if (m.st === 'still') { e.air = true; if (Math.random() < dt * 30) fx.push({ kind: 'debris', x: e.x + rnd(-24, 24), z: e.z + rnd(-4, 6), y: 0, vy: rnd(80, 200), t: 0, delay: 0, dur: .45, rot: rnd(0, 6), sc: rnd(.4, .8) }); if (m.t >= m.w) { e.air = false; if (ad > 6) e.face = dx > 0 ? 1 : -1; mindTo(e, 'wrise'); m.n = 0; AU.sfx('wormRise'); cam.shake = Math.max(cam.shake, 6); addFx('crackhit', e.x, e.z + 1, 0, { cold: true, dur: 4.4, k: .8 }); bits(e.x, e.z, 8, 16, DIRT, 190); } return true; }
    if (m.st === 'wrise') { if (m.t > .42) { m.cd = 0; mindTo(e, 'wup'); m.up = 0; } return true; }
    if (m.st === 'bite') {
      const u = m.t - m.w; if (u < 0 && u < -.18 && ad > 6) e.face = dx > 0 ? 1 : -1; if (u >= 0 && !m.sfx) { m.sfx = true; AU.sfx('wormBite', rnd(.95, 1.06)); } if (!m.on && u > .04 && u < .24 && mindHits(e, e.x - f * 12, e.x + f * q.reach, 96, q.depth, q.dmg)) m.on = true; if (u > .1 && !m.hitG) { m.hitG = true; cam.shake = Math.max(cam.shake, 5); addFx('dust', e.x + f * 62, e.z + 3, 0, { dur: .4, scale: .7, face: f }); }
      if (u > .6) { m.n++; m.cd = .55; mindTo(e, 'wup'); } return true;
    }
    if (m.st === 'wup') {
      m.up += dt; if (ad > 6) e.face = dx > 0 ? 1 : -1; if (m.cd <= 0 && m.n < q.bites && upright() && ad < q.reach + 8 && Math.abs(dz) < q.depth) { m.w = q.windup * WF(); m.sfx = m.hitG = false; AU.sfx('wormCall', rnd(.94, 1.06), .8); return mindTo(e, 'bite'); }
      if (m.up > (m.n >= q.bites ? 1.1 : q.out)) { mindTo(e, 'wsink'); AU.sfx('wormSink'); bits(e.x, e.z, 6, 10, DIRT, 140); } return true;
    }
    if (m.st === 'wsink') { if (m.t > .45) { e.air = true; mindTo(e, ''); } return true; } return mindTo(e, '');
  }
};
// ------------------------------------------------------------ THE SINISTER SECTOR
const DIRT = ['#7a5c3e', '#9a7850', '#4e3a28'], LIMBL = [50, 115, 195, 232, 236, 195, 122, 60], COSMIC = '200,90,255', crawling = m => !!m && (m.st === 'climb' || m.st === 'ceil' || m.st === 'hang');
const offFloor = e => e.d.mind === 'skitter' && !e.dead && !e.risen && !e.held && !e.lau && !(e.fell > 0) && !e.sink && e.state === 'move' && crawling(e.mn);
function crawlFall(e) {      // off the wall, off the ceiling, or in the middle of its jump: it cannot hold on any more, and it is as heavy as anything else
  const m = e.mn; if (!m || m.gone || !crawling(m) && m.st !== 'drop') return; m.gone = true; m.free = false; mindTo(e, ''); e.x = clamp(e.x, cam.x + 26, cam.x + W - 26); if (e.y > 0) { e.sink = true; e.sinkV = 60; AU.sfx('crawlDrop', 1.3, .7); }
}
function pinWorms() {      // a worm that is out of the ground stands where it came out, dead or alive, until it goes down again
  for (const e of enemies) { if (!e.d.burrow) continue; if (!(e.dead ? e.pin : e.mn && /^(wrise|wup|bite|wsink)$/.test(e.mn.st))) { e.pin = null; continue; } if (!e.pin) e.pin = { x: e.x, z: e.z }; e.x = e.pin.x; e.z = e.pin.z; e.y = e.kx = e.vy = 0; }
}
function crawlDrop(e, m, q) { mindTo(e, 'hang'); m.w = q.windup * WF(); m.tx = clamp(P.x, e.x - 150, e.x + 150); m.tz = P.z; AU.sfx('crawlCall', rnd(.94, 1.1), .8); return true; }
function crawlDraw(e, o) {      // on the wall it is drawn lying on its side, on the ceiling upside down
  const m = e.mn, hang = m.st === 'hang', n = 'skitter', jit = hang ? Math.round(Math.sin(G.clock * 60)) * 2 : 0, fr = frameAt(n, 'wall', hang ? e.at * .35 : e.at), HP_ = Math.PI / 2; if (!(m.st === 'climb' || m.wall)) shadow(e.x, e.z, 14 + (hang ? 6 : 0));
  if (m.st === 'climb' || hang && m.wall) { drawSpr(n, 'wall', fr, (m.side < 0 ? 0 : W) + jit, e.z - m.h, m.side < 0, Object.assign({}, o, { rot: m.side < 0 ? HP_ : -HP_ })); return; }
  const u = m.st === 'ceil' ? clamp(m.t / .2, 0, 1) : 1, s = m.side; if (u < 1) { drawSpr(n, 'wall', fr, (s < 0 ? 0 : W) + (e.x - cam.x - (s < 0 ? 0 : W)) * u, 2 + 28 * (1 - u), s < 0, Object.assign({}, o, { rot: (s < 0 ? 1 : -1) * HP_ * (1 + u) })); return; }
  drawSpr(n, 'wall', fr, e.x - cam.x + jit, 2, e.face > 0, Object.assign({}, o, { rot: Math.PI }));
}
function wormTrack(e) { const m = e.mn, s = m && m.st === 'still', x = e.x - cam.x + (s ? Math.round(Math.sin(G.clock * 70)) * 2 : 0); drawSpr('wormtrack', 'dig', s ? Math.floor(G.clock * 20) % 6 : frameAt('wormtrack', 'dig', e.at), x, e.z + 2, e.face < 0, { scale: PX * (s ? 1.25 : 1) }); }
function sectorFloor(e, m, x, p) {      // where it is going to hurt
  if (m.st === 'hang') warnRing(m.tx - cam.x, m.tz, 34, 14, p, '130,230,110'); if (m.st === 'drop') warnRing(m.tx - cam.x, m.tz, 34, 14, 1, '130,230,110'); if (m.st === 'lash' && m.t < m.w) reapLane(x + e.face * 30, x + e.face * e.d.limb.reach, e.z, e.d.limb.depth, p, e.face); if (m.st === 'still') warnRing(x, e.z, 44, 18, p, '214,170,90');
}
function updMind(e, dt) {      // true = dealt with
  const k = e.d.mind; if (e.state !== 'move' && !(e.state === 'latch' && k === 'leech')) return false; const m = mindOf(e); m.t += dt; if (m.cd > 0) m.cd -= dt; if (!MINDS[k](e, m, dt)) return false;
  if (!e.inView && e.x > cam.x + 30 && e.x < cam.x + W - 30) e.inView = true; if (e.inView && !m.free && e.state !== 'latch') e.x = clamp(e.x, cam.x + 24, cam.x + W - 24); return true;
}
const warded = e => !!e.ward && e.ward.hp > 0 && e.ward.end > G.clock, glowing = e => e.d.mind === 'tesla' && !!e.mn && e.mn.st === 'charge' && !e.dead;
function mindGuard(e, o) {      // the claw of the Barnacle Brute: true = nothing of it arrives
  const m = e.mn; if (e.d.mind !== 'brute' || !m || o.quiet || m.st || e.stun > 0 || e.held || e.lau || e.fell > 0 || e.state !== 'move' || P.buff > 0) return false; const s = (o.srcX == null ? P.x : o.srcX) - e.x; if (s && sgn(s) !== e.face) return false;
  m.blk = .28; if (!((e.tink || 0) > G.clock)) { e.tink = G.clock + .12; AU.sfx('clank', .9, .8); addFx('guard', e.x + e.face * 46, e.z + 2, 62, { dur: .22, face: e.face, s: 1.1 }); if (!((m.say || 0) > G.clock)) { m.say = G.clock + 1.2; addText(e.x, e.z, e.h + 12, 'BLOCKED', '#ffb27a', 13); } } return true;
}
function mindTakes(e, dmg, o) {      // what is left of a blow
  if (e.d.mind === 'scarabs' && !(o.quiet && o.noKb)) { const big = o.fin || o.charge && !o.mel || !o.mel; dmg *= big ? e.d.nibble.heavy : e.d.nibble.lightHit; if (big) bits(e.x, e.z, 14, 7, ['#2a1c3a', '#5a3a1a', '#b8862a'], 190); }
  if (warded(e)) { const w = e.ward, s = Math.min(w.hp, dmg); w.hp -= s; dmg -= s; AU.sfx('clink', 1.3, .5); if (w.hp <= 0) { AU.sfx('shatter', 1.4, .5); addFx('ring', e.x, e.z, e.h * .5, { dur: .3, col: '255,110,110', r: e.h * .8 }); } } return dmg;
}
function mindBlow(e, o) {      // somebody has hit him: what becomes of what he was doing. true = he does not even notice
  const m = e.mn, k = e.d.mind; if (!m || e.dead) return false;
  if (glowing(e)) { if (!o.mel || o.pet) { m.cd = 1.4; mindTo(e, ''); return false; } if (!((m.bk || 0) > G.clock)) { m.bk = G.clock + .5; AU.sfx('voltHit', 1.1); addFx('voltarc', e.x, e.z + 2, e.h * .5, { dur: .24, x2: P.x, z2: P.z, y2: P.y + P.h * .5 }); if (P.inv <= 0) { sap(e.d.zap.back * S().dmgMult, '#8fd8ff'); afflict({ numb: e.d.zap.numb }); } } return true; }
  if (k === 'stump') { if (m.st === 'sleep') { m.up = true; m.cd = .6; mindTo(e, ''); AU.sfx('creak', 1); } else if (m.st === 'grasp' && !m.on) { m.cd = 1.5; mindTo(e, ''); } }
  if (k === 'priestess' && m.st) { m.cd = 2.2; mindTo(e, ''); } if (k === 'choir' && m.st) { m.cd = 3; mindTo(e, ''); addText(e.x, e.z, e.h + 14, '...', '#ffd0d0', 14); }
  if (k === 'beast' && (m.st === 'low' || m.st === 'kick' && m.t < m.w)) { m.cd = Math.max(m.cd, .9); mindTo(e, ''); } if (k === 'butler' && m.st && m.t < m.w || k === 'monkey' && m.st === 'snatch' || k === 'brute' && m.st === 'swing' && m.t < m.w) { m.cd = Math.max(m.cd, .7); mindTo(e, ''); }
  if (k === 'leech' && m.st === 'rise') { m.cd = .8; mindTo(e, 'up'); } if (k === 'sandworm') return true;      // (he is far too big to be put off)
  if (k === 'infested' && m.st === 'lash' && m.t < m.w) { m.cd = .7; mindTo(e, ''); } if (k === 'skitter') crawlFall(e); return false;
}
function mindDead(e) {      // in killEnemy
  const m = e.mn; if (e.d.burst) { e.bst = { t: 0, w: e.d.burst.fuse }; e.kx *= .4; AU.sfx('fuse', .6, .5); } if (e.d.mind === 'leech' || e.d.rooted) { e.air = false; } if (e.d.rooted) { e.kx = 0; e.vy = 0; } if (e.d.mind === 'lantern' && !e.bare) dropLantern(e);
  if (m && m.loot) { const l = m.loot; m.loot = null; const w = l.who; if (w && w.hp > 0) as(w, () => { if (l.k === 'ammo') P.ammo = Math.min(P.ammoMax, P.ammo + l.n); else gain(l.n, true); addText(P.x, P.z, 92, '+' + Math.round(l.n) + (l.k === 'ammo' ? ' ammo' : ' energy'), l.k === 'ammo' ? '#ffd24a' : '#8fd0ff'); }); AU.sfx('pickup'); drops.push({ kind: 'heart', x: clamp(e.x, cam.x + 30, cam.x + W - 30), z: e.z, t: 0, life: G0.drops.lifetime }); }
}
function corpseBurst(e, dt) {      // the Bloated Corpse has been killed: he swells, and then he is all over the street
  const b = e.bst, q = e.d.burst; e.x += (e.kx || 0) * dt; e.kx = (e.kx || 0) * Math.pow(.02, dt); e.y = Math.max(0, e.y - 260 * dt); b.t += dt; if (b.done || b.t < b.w) return; b.done = true; AU.sfx('squelch', .6); AU.sfx('blast', .77, .7); cam.shake = Math.max(cam.shake, 8);
  addFx('ring', e.x, e.z, 4, { dur: .4, col: '176,206,70', r: q.radius * 1.3 }); for (let k = 0; k < 26; k++) addFx('rind', e.x + rnd(-16, 16), e.z + 2, rnd(14, 66), { dur: rnd(.45, .95), vx: rnd(-270, 270), vy: rnd(40, 330), s: rnd(3, 7), col: GOOP[k % 4] }); for (let k = 0; k < 10; k++) addFx('toxin', e.x + rnd(-40, 40), e.z + rnd(-6, 8), rnd(8, 50), { dur: rnd(.5, 1), vx: rnd(-60, 60), vy: rnd(20, 80) });
  eachUp(() => { if (P.inv <= 0 && P.y < 74 && inSpot(e.x, e.z, q.radius, q.depth)) hurtPlayer(q.dmg * S().dmgMult, e.x, e); });
  for (const o of enemies.slice()) { const dx = (o.x - e.x) / (q.radius + o.w / 2), dz = (o.z - e.z) / q.depth; if (o === e || o.dead || o.spawnT > 0 || o.air || o.y > 80 || dx * dx + dz * dz > 1) continue; hurtEnemy(o, o.boss ? q.boss : o.maxHp * q.friends, { srcX: e.x, kb: 260, snd: 'squelch', col: '#c8e05a' }); }
}
function dropLantern(e) { e.bare = true; e.d = Object.assign({}, e.d, { ai: 'chase', speed: e.d.light.angry }); AU.sfx('shatter', 1.1); AU.sfx('shriek', 1, .6); shards(e.x + e.face * 38, e.z, 40, ['#ffe08a', '#c89a34', '#8a5a1c'], 12, 170); addFx('ring', e.x + e.face * 38, e.z, 30, { dur: .4, col: '255,190,90', r: 90 }); }
function pocket(e, m, q) {      // the paw is in somebody's pocket
  if (P.fake) { P.fake(q.dmg, e.x, e); return; } const kept = guarding(e.x); hurtPlayer(q.dmg * S().dmgMult, e.x, e); if (kept || P.hp <= 0) return; const a = P.ammo >= 1 && P.ammoMax > 0, en = P.power >= 6; if (!a && !en) return;
  const k = a && (!en || Math.random() < .5) ? 'ammo' : 'energy', n = k === 'ammo' ? Math.max(1, Math.ceil(P.ammo * q.share)) : P.power * q.share; if (!G.dev) { if (k === 'ammo') P.ammo -= n; else P.power -= n; } m.loot = { k, n: G.dev ? 0 : n, who: P }; addText(P.x, P.z, 94, '-' + Math.round(n) + (k === 'ammo' ? ' ammo' : ' energy'), '#ff8a7a', 14);
}
function serve(e, k, q) {
  const x = e.x + e.face * 30, y = 58; if (k === 'knife' || k === 'fork' || k === 'spoon') { const a = Math.atan2(P.z - e.z, P.x - x), L = Math.max(60, Math.hypot(P.x - x, P.z - e.z)); AU.sfx('starThrow', rnd(.9, 1.1)); eshots.push({ kind: 'cutlery', an: k, x, z: e.z, y, vx: Math.cos(a) * q.speed, vz: Math.sin(a) * q.speed, vy: -10 * q.speed / L, g: 0, dmg: q.dmg * S().dmgMult, owner: e, life: 4, t: 0 }); return; }
  const tx = P.x, tz = P.z, T = clamp(Math.abs(tx - x) / 330, .55, 1.15), g = 900; AU.sfx('lob', k === 'goblet' ? 1.2 : 1); eshots.push({ kind: 'crock', an: k, x, z: e.z, y, vx: (tx - x) / T, vz: (tz - e.z) / T, vy: (4 - y + .5 * g * T * T) / T, g, tx, tz, T, r: q.radius, dmg: q.crock * S().dmgMult, owner: e, life: T + .4, t: 0 });
}
function updCrock(s, dt) {
  s.x += s.vx * dt; s.z += s.vz * dt; s.y += s.vy * dt; s.vy -= s.g * dt; s.t += dt; s.life -= dt; let on = s.y <= 6 || s.life <= 0; eachUp(() => { if (P.state !== 'down' && P.inv <= 0 && Math.abs(P.x - s.x) < P.w * .45 + 12 && Math.abs(P.z - s.z) < 16 && s.y > P.y - 8 && s.y < P.y + P.h) on = true; }); if (!on) return;
  s.life = 0; const w = s.an === 'goblet', e = s.owner, z = clamp(s.z, ZMIN, ZMAX); AU.sfx(w ? 'clink' : 'shatter', w ? .8 : 1.2, .8); shards(s.x, z, Math.max(5, s.y), w ? ['#942036', '#c04a54', '#e8c864'] : CHINA, 12, 180); addFx('ring', s.x, z, 3, { dur: .26, col: w ? '190,60,80' : '236,232,214', r: s.r * 1.2 });
  eachUp(() => { if (P.inv <= 0 && P.y < 70 && inSpot(s.x, z, s.r, s.r * .46)) hurtPlayer(s.dmg, s.x - sgn(s.vx || 1) * 20, e); }); if (w) { const q = e.d.serve; hazards.push({ kind: 'wine', t: 0, x: s.x, z, r: q.pool, dur: q.poolT, slow: q.slow }); }
}
function updPatch(h, dt) {      // something on the ground: wine slows, embers burn
  if (h.t < .15 || h.t > h.dur - .35) return; if (h.kind === 'embers' && Math.random() < dt * 1.5) addFx('cinder', h.x + rnd(-h.r, h.r) * .7, h.z + 1, 8, { dur: rnd(.4, .8), vx: rnd(-20, 20), vy: rnd(40, 90) });
  eachUp(() => { if (P.y > 8 || P.state === 'down' || !inSpot(h.x, h.z, h.r, h.r * .4)) return; if (h.kind === 'wine') { afflict({ slow: h.slow, slowT: .3, col: '#942036' }); return; } if ((P.emT || 0) > G.clock || P.inv > 0) return; P.emT = G.clock + .5; AU.sfx('burn', 1.2, .4); sap(h.dmg, '#ff9a3a'); });
}
function patchDraw(h) { const n = h.kind === 'wine' ? 'winepool' : 'firetrail', A = SP[n].anims, a = h.t < A.in.frames / A.in.fps ? 'in' : h.t > h.dur - A.out.frames / A.out.fps ? 'out' : 'fx', t = a === 'in' ? h.t : a === 'out' ? h.t - h.dur + A.out.frames / A.out.fps : h.t; if (a === 'fx' && h.kind !== 'wine') glow(h.x - cam.x, h.z - 6, 38, '255,120,40', .16); drawSpr(n, a, frameAt(n, a, t), h.x - cam.x, h.z, !!h.flip); }
// ---- the roots of the Living Stump round the legs of P: he can strike, but he cannot leave. Every blow of his tears some of them
function updRoot(dt) {
  const r = P.root; if (!r) return; r.t += dt; if (r.off != null) { if ((r.off += dt) > .33) P.root = null; return; } const a = P.act; if (a && a !== r.last && /melee|range|special|dashatk|lab|flask|combo/.test(a.type)) { r.last = a; r.n--; AU.sfx('rootChop', 1.2, .7); bits(r.x, r.z, 16, 8, BARK, 160); }
  if (r.n <= 0 || r.t > r.hold || r.by.dead || P.state === 'down' || P.out || P.hp <= 0 || P.stoneT > 0 || G.state !== 'fight') { r.off = 0; AU.sfx('snapBig', 1.2, .6); bits(r.x, r.z, 20, 12, BARK, 190); return; } if (P.leap) endLeap(); P.x = r.x; P.z = r.z; P.y = 0; P.vy = 0; P.kx = 0; P.moving = false;
}
function rootDraw() { const r = P.root, A = SP.rootgrab.anims, u = r.off != null ? ['down', Math.min(3, Math.floor(r.off * 12))] : r.t < .31 ? ['up', Math.min(4, Math.floor(r.t * 16))] : ['hold', Math.floor(r.t * A.hold.fps) % 4]; drawSpr('rootgrab', u[0], u[1], r.x - cam.x, r.z + 1, false); }
// ---- pictures
function mindFrame(e) {
  const m = e.mn, k = e.d.mind; if (!m || e.state !== 'move' && !(e.state === 'latch' && k === 'leech') && !(e.state === 'recover' && k === 'leech')) return null; const n = e.d.sprite, F = SP[n].anims, L = a => [a, frameAt(n, a, e.at)], A = (a, f) => [a, clamp(Math.floor(f), 0, F[a].frames - 1)], p = m.w ? m.t / m.w : 1, u = m.t - (m.w || 0), wind = (a, r) => A(a, p < 1 ? p * 3 : 3 + u / (r || .12));
  switch (m.st) {
    case 'sleep': return A('sleep', 0); case 'wake': return A('wake', m.t / .1); case 'grasp': return wind('grasp', .19); case 'mend': return L('cast'); case 'charge': return L('charge'); case 'zap': return A('zap', m.t * 11); case 'low': return A('low', p * 4); case 'ram': return L('charge'); case 'kick': return wind('kick', .13);
    case 'bite': return wind('swing', .1); case 'lash': return ['lash', m.t < m.w ? Math.min(2, Math.floor(p * 3)) : Math.min(12, Math.floor(u < .56 ? 3 + u / .07 : 11 + (u - .56) / .06))]; case 'wrise': return A('rise', m.t / .07); case 'wup': return L('stand'); case 'wsink': return A('sink', m.t / .075); case 'come': if (k === 'skitter') return L('walk'); break; case 'drop': return A('pounce', m.t < .1 ? 1 : 3); case 'land': return A('pounce', 4);
    case 'swing': return wind('swing', .1); case 'tired': return L('tired'); case 'sing': return L('sing'); case 'throw': return wind('throw', .14); case 'lob': return wind('lob', .14); case 'snatch': return wind('swing', .1); case 'gloat': return A('gloat', m.t * 10); case 'flee': return L('flee');
  }
  if (k === 'brute' && m.blk > 0) return A('block', (.28 - m.blk) * 18); if (k === 'leech') return e.state === 'latch' ? L('latch') : m.st === 'rise' ? A('dive', 4.99 - Math.min(1, m.t / .4) * 5) : m.st === 'leap' ? A('leap', m.t < .12 ? 0 : e.vy > -60 ? 1 : 2) : m.st === 'dive' ? A('dive', m.t * 10) : m.st === 'up' || e.state === 'recover' ? L('stand') : L('swim'); return null;
}
function drawMindFloor() {      // where it is going to hurt
  for (const e of enemies) {
    if (e.bst && !e.bst.done) { const q = e.d.burst; warnRing(e.x - cam.x, e.z, q.radius, q.depth, clamp(e.bst.t / e.bst.w, 0, 1), '190,220,70'); } const m = e.mn; if (!m || e.dead || e.state !== 'move') continue; const x = e.x - cam.x, p = clamp(m.t / (m.w || 1), 0, 1);
    sectorFloor(e, m, x, p); if (m.st === 'charge') warnRing(x, e.z, e.d.zap.radius, e.d.zap.depth, p, SPARKY); if (m.st === 'low') reapLane(x + e.face * 26, x + e.face * (e.d.ram.reach + 46), e.z, e.d.ram.depth, p, e.face); if (m.st === 'grasp' && m.t < m.w) warnRing(m.tx - cam.x, m.tz, e.d.grasp.r, e.d.grasp.r * .42, p, '190,140,80');
    if (m.st === 'zap' && m.t < .3) { const q = e.d.zap, s = Math.floor(G.clock * 20); for (let k = 0; k < 9; k++) { const a = k / 9 * 6.283 + (s % 5) * .17; boltLine(x, e.z, x + Math.cos(a) * q.radius, e.z + Math.sin(a) * q.depth, s + k * 7, 2.2, false, .9); } }
    if (e.d.light && !e.bare) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, e.z, e.d.light.radius, 74, '255,170,70', .22 + .03 * Math.sin(G.clock * 7)); ctx.restore(); }
  }
  for (const s of eshots) if (s.kind === 'crock') warnRing(s.tx - cam.x, s.tz, s.r, s.r * .46, clamp(s.t / s.T, 0, 1), s.an === 'goblet' ? '200,60,90' : '255,190,120');
}
function mindDraw(e) {      // over the Frighter himself: shields, sparks, the thread of blood, the light
  const x = e.x - cam.x, y = e.z - e.y, m = e.mn;
  if (warded(e)) { const w = e.ward, r = Math.max(e.w, e.h) * .62, cy = y - e.h * .5, al = clamp((w.end - G.clock) / .4, 0, 1) * (.45 + .4 * w.hp / w.max); pxRing(x, cy, r * .82, r, 3, '255,110,110', al); ctx.fillStyle = `rgba(255,70,80,${.13 * al})`; ctx.beginPath(); ctx.ellipse(x, cy, r * .82, r, 0, 0, 7); ctx.fill(); }
  if (e.quick > G.clock) { const q = (G.clock * 1.6 + (e.offx || 0) * .1) % 1; ctx.fillStyle = `rgba(255,190,90,${.8 * (1 - q)})`; for (const s of [-1, 1]) ctx.fillRect(Math.round(x + s * e.w * .4), Math.round(y - 8 - q * e.h * .8), 3, 7); }
  if (!m || e.state !== 'move') return; if (glowing(e)) { glow(x, y - 54, 66, SPARKY, .22 + .12 * Math.sin(G.clock * 30)); shockDraw(x, y, e.h * .7, e.w * 1.3); }
  if (m.st === 'mend' && m.to && !m.to.dead) { const o = m.to, x0 = x + e.face * 26, y0 = y - 66, x1 = o.x - cam.x, y1 = o.z - o.y - o.h * .55, n = Math.max(6, Math.round(Math.hypot(x1 - x0, y1 - y0) / 13)); for (let k = 0; k < n; k++) { const u = (k / n + G.clock * .7) % 1, h = Math.sin(u * Math.PI), s = k % 3 ? 4 : 6; ctx.fillStyle = k % 2 ? '#e0304a' : '#8a1028'; ctx.fillRect(Math.round(x0 + (x1 - x0) * u - s / 2), Math.round(y0 + (y1 - y0) * u - 22 * h + 3 * Math.sin(u * 20 + G.clock * 9)), s, s); } glow(x1, y1, 34, '255,60,80', .22); }
}
function enemyFrame(e) { const q = enemyFrame0(e); return e.bare && !e.dead && SP[e.d.sprite].anims[q[0] + '_n'] ? [q[0] + '_n', q[1]] : q; }      // (the Baron while his shield is out on its own)
function enemyFrame0(e) {
  const sp = SP[lookE(e)], has = a => sp.anims[a], dn = e.rage && has('death_m') ? 'death_m' : 'death', A = (a, f) => [a, Math.min(sp.anims[a].frames - 1, f)];
  if (e.held && e.lift && !e.dead && has('death')) return A(dn, sp.anims.death.frames > 8 ? 4 : 2); if (e.held && !e.dead && has('drained')) return ['drained', e.sip > 0 || sp.anims.drained.frames > 4 ? frameAt(lookE(e), 'drained', e.sip > 0 ? e.sip : G.clock) : Math.floor(G.clock * 7) % 2];
  if (e.dead && e.bst) { const b = e.bst; return A('burst', b.t < b.w ? Math.min(2, Math.floor(b.t / b.w * 3)) : 3 + Math.floor((b.t - b.w) / .09)); }
  if (e.dead && has('death')) { const t = e.dc || 0; return A(e.noHand ? 'death_h' : dn, e.type === 'dragonBoss' ? step(t, [.06, .14, .21, .28, .35, .43, .52]) : step(t, sp.anims.death.frames > 8 ? [.05, .1, .15, .21, .28, .34, .40, .47, .54, .62, .70] : [.06, .16, .28, .36, .47, .58, .74])); }
  if ((e.lau || e.fell > 0) && has('death')) return A(dn, sp.anims.death.frames > 8 ? e.lau ? e.vy > 90 ? 2 : 4 : e.fell > .3 ? 8 : e.fell > .2 ? 4 : e.fell > .1 ? 2 : 0 : e.lau ? e.vy > 90 ? 1 : 2 : e.fell > .3 ? 3 : e.fell > .12 ? 5 : 0);      // thrown into the air, then flat on his back
  if (reels(e)) return reelFrame(e); if (e.d.mind && !e.dead && !e.risen) { const q = mindFrame(e); if (q) return q; }
  if (e.d.arrow && !e.dead) return e.fs === 'wind' ? A('shoot', Math.min(3, Math.floor(e.ft / (e.d.arrow.windup * DF().windup) * 4))) : e.fs === 'loose' ? A('shoot', e.ft < .18 ? 4 : 5) : [e.fast ? 'walk' : 'stand', frameAt(lookE(e), 'stand', e.at + e.seed)];
  if (e.flyer && e.d.slap && !e.dead) return e.fs === 'slap' ? A('slap', Math.floor(e.ft / e.d.slap.time * 5)) : e.fs === 'wind' ? ['wind', frameAt(lookE(e), 'wind', e.at)] : ['fly', frameAt(lookE(e), 'fly', e.at + e.seed)];
  if (e.flyer) return e.dead ? ['fly', 0] : e.fs === 'wind' ? ['wind', frameAt(lookE(e), 'wind', e.at)] : e.fs === 'dive' ? ['dive', e.dP < e.pb * .55 ? 0 : e.dP < e.pb * 1.15 ? 1 : 2] : ['fly', frameAt(lookE(e), 'fly', e.at + e.seed)];
  if (e.dead) return A('stand', 0);
  if (e.cut) return A(e.cut[0], e.cut[1]); if (e.bx) return jackFrame2(e, A);
  if (MONK[e.type]) { const q = monFrame(e); if (q) return q; } if (e.type === 'dragonBoss') { const q = drakeFrame(e); if (q) return q; } if (e.type === 'jackBoss') { const q = jackFrame(e); if (q) return q; } if (e.type === 'frankBoss') return frankFrame(e); if (e.d.loose) return handFrame(e);
  if (e.d.hop && !(e.d.swing && (e.state === 'swing' || e.state === 'wind' || e.state === 'recover' && e.cur && e.cur.a.type === 'grab'))) return e.state === 'leap' ? A('jump', e.lt < .07 ? 2 : e.vy > 110 ? 3 : e.vy > -110 ? 4 : 5) : e.state === 'recover' ? A('jump', e.rt > .14 ? 6 : 7) : e.hopT < .3 ? A('jump', e.hopT > .16 ? 0 : 1) : ['stand', frameAt(lookE(e), 'stand', e.at)];
  if (e.state === 'unveil') return A(e.d.mad ? 'turn' : 'unveil', Math.floor(e.ut / (e.d.veil || e.d.mad).time * 8)); if (e.rage && e.state !== 'swing') { const a = (e.moving ? 'walk' : 'stand') + (e.d.mad ? '_m' : '_r'); return [a, frameAt(lookE(e), a, e.at)]; } if (isReaper(e)) { const q = reaperFrame(e); if (q) return q; } if (e.state === 'reload') return ['reload', frameAt(lookE(e), 'reload', e.at)];
  if (has('bolt')) {      // the Corrupted God
    if (e.state === 'swing') { const sw = e.sw, an = e.arm || 'swing'; return A(an, e.swT < sw.windup ? Math.min(2, Math.floor(e.swT / sw.windup * 3)) : e.swT < sw.windup + .1 ? 3 : e.swT < sw.windup + sw.recover * .6 ? 4 : 5); }
    if (e.state === 'p2cast' && e.q2.kind === 'host') { const c = e.pc; return A('lift', c.t < c.wind * .3 ? 0 : c.t < c.wind * .55 ? 1 : c.t > c.wind + c.tail - .14 ? 1 : 2 + Math.floor(c.t * 8) % 4); }
    if (e.state === 'p2cast') { const c = e.pc; return A('fury', c.t < c.wind * .7 ? 0 : c.t < c.wind ? 1 : 2 + Math.floor((c.t - c.wind) * 9) % 4); }
    if ((e.state === 'wind' || e.state === 'recover') && e.cur) { const hu = e.cur.a.type === 'hurl', p = e.wt / e.windup; if (e.state === 'wind') return hu ? A('bolt', e.windup - e.wt < .08 ? 4 : p < .22 ? 0 : p < .45 ? 1 : 2 + Math.floor(e.at * 9) % 2) : A('call', p > .95 ? 4 : p < .2 ? 0 : 1 + Math.floor(e.at * 9) % 3); if (e.rt > .06) return hu ? A('bolt', e.rt > .57 ? 5 : e.rt > .3 ? 6 : 7) : A('call', e.rt > .28 ? 4 : 5); }
  }
  if (e.state === 'swing' && sp.anims.swing.frames > 10) { const sw = e.sw, u = e.swT - sw.windup; return A('swing', u < 0 ? Math.min(5, Math.floor(e.swT / sw.windup * 6)) : 6 + Math.floor(u / Math.min(.08, sw.recover / 5))); }      // six pictures of drawing back, the blow, four of coming to rest
  if (e.state === 'swing') { const sw = e.sw; return A('swing', e.swT < sw.windup ? Math.min(2, Math.floor(e.swT / sw.windup * 3)) : 3 + Math.min(2, Math.floor((e.swT - sw.windup) / .1))); }
  if (e.state === 'p2cast' && ALT[e.q2.kind]) {
    const c = e.pc, p = c.t / c.wind, u = c.t - c.wind, k = e.q2.kind;
    if (k === 'bone') return A('bone', u < 0 ? step(p, [.12, .25, .44, .62, .82]) : u < .16 ? 6 : u < .42 ? 7 : 0);
    if (k === 'ray') return A('point', u < 0 ? c.t < e.q2.line * .5 ? 0 : c.t < e.q2.line ? 1 : p < .7 ? 2 : p < .88 ? 3 : 4 : u < e.q2.time ? 3 + Math.floor(c.t * 14) % 2 : 5);
    if (k === 'gust') return A('blast', u < 0 ? step(p, [.2, .55]) : u < .42 ? 3 + Math.floor(u * 12) % 3 : 6);
    if (k === 'dark') return A('laugh', c.t < .14 ? 0 : c.t > c.wind + c.tail - .1 ? 0 : 1 + Math.floor((c.t - .14) * 10) % 4);
    if (k === 'rain') return A('rain', p < .3 ? 0 : p < .55 ? 1 : c.t > c.wind + c.tail - .12 ? 1 : 2 + Math.floor(c.t * 8) % 4);
  }
  if (e.state === 'p2cast') { const c = e.pc, k = e.q2.kind, an = k === 'wave' || k === 'graves' ? 'slam' : k === 'sunbeam' ? 'raise' : k === 'pillars' ? 'stomp' : 'swing'; if (c.t < c.wind) return A(an, Math.min(2, Math.floor(c.t / c.wind * 3))); if (an === 'raise') return A(an, c.t > c.wind + c.tail - .2 ? 5 : 3 + Math.floor(c.t * 6) % 2); return A(an, 3 + Math.min(2, Math.floor((c.t - c.wind) / c.tail * 3))); }
  if (e.state === 'p2leap') { const l = e.pl, q = e.q2, u = (l.t - q.warn) / q.flight; return A('leap', l.t < q.warn * .45 ? 0 : u < 0 ? 1 : u < .35 ? 2 : u < .62 ? 3 : 4); }
  if (e.state === 'recover' && e.landT && !e.cur && has('leap')) return A('leap', 5);
  if (e.state === 'slam') return A('jump', e.sl.t < e.sl.a.riseTime ? 0 : 1);
  if (e.state === 'wind') {
    const t = e.cur.a.type, cand = { shoot: ['cast', 'fire', 'range', 'shoot', 'throw'], lob: ['throw', 'shoot'], grab: ['throw'], summon: ['summon'], bats: ['summon'], howl: ['howl'], pounce: ['pounce'], suck: ['jump'], slam: ['jump'], dash: ['dash'] }[t] || [];
    if (t === 'lob' && has('throw')) return A('throw', Math.min(3, Math.floor(e.wt / e.windup * 4)));
    const an = cand.find(has) || 'stand', n = sp.anims[an].frames; let f = Math.floor(e.wt / e.windup * n); if (t === 'shoot' && an === 'throw') f = Math.min(2, Math.floor(e.wt / e.windup * 3)); if (t === 'pounce') f = Math.min(f, 1); if (t === 'dash') f = e.wt < e.windup * .45 ? 0 : 1; if (n === 5 && t === 'shoot' && e.boss) f = Math.min(f, 2); if (t === 'suck' || t === 'slam') f = 0; if (e.cur.a.reload) f = Math.min(2, Math.floor(e.wt / e.windup * 3)); if (n > 10) f = Math.min(5, Math.floor(e.wt / e.windup * 6)); return A(an, f);
  }
  if (e.state === 'leap') { const half = e.lt < e.leapT / 2; return e.cur.a.type === 'pounce' && has('pounce') ? A('pounce', half ? 2 : 3) : has('jump') ? A('jump', half ? 0 : 2) : A('stand', 0); }
  if (e.state === 'dash') { const q = e.ds; return A('dash', q.t < q.run - .08 ? 2 : q.t < q.run ? 3 : 4); }
  if (e.state === 'latch') return A('suck', Math.floor(e.at * 8) % 4);
  if (e.state === 'recover' && e.cur) {
    const t = e.cur.a.type; if (e.cur.a.reload) return A('shoot', e.rt > .3 ? 3 : e.rt > .14 ? 4 : 5); if (t === 'lob' && has('throw')) return A('throw', e.rt > .36 ? 4 : e.rt > .16 ? 5 : 6); if (t === 'pounce' && has('pounce')) return A('pounce', 4); if (t === 'slam') return A('jump', 2); if (t === 'dash') return A('dash', 5); if (e.type === 'jester') return A('throw', e.rt > .28 ? 3 : e.rt > .14 ? 4 : 5); if (e.d.boss && t === 'shoot' && has('range')) return A('range', e.rt > .2 ? 3 : 4);
    const cand = { shoot: ['cast', 'fire', 'range', 'shoot', 'throw'], lob: ['throw', 'shoot'], grab: ['throw'] }[t], an = cand && cand.find(has); if (an && sp.anims[an].frames > 10) return A(an, 6 + Math.floor((1 - e.rt / (e.cur.a.rest || .4)) * 5)); if (an) return A(an, sp.anims[an].frames - 1);
  }
  if (e.moving) return ['walk', frameAt(lookE(e), 'walk', e.at)]; return ['stand', frameAt(lookE(e), 'stand', e.at)];
}
function drawSlamMarker(e) {
  const s = e.sl, a = s.a, p = clamp((s.t - a.riseTime) / (a.airTime + a.fallTime), 0, 1), x = s.tx - cam.x, rx = a.radius, ry = rx * .42;
  ctx.save(); ctx.fillStyle = 'rgba(0,0,0,' + (.25 + .4 * p) + ')'; ctx.beginPath(); ctx.ellipse(x, s.tz, rx * (.45 + .55 * p), ry * (.45 + .55 * p), 0, 0, 7); ctx.fill();
  ctx.fillStyle = 'rgba(255,40,30,' + (.1 + .22 * p) + ')'; ctx.strokeStyle = s.locked ? (Math.floor(G.clock * 12) % 2 ? '#ff2a2a' : '#ffb0a0') : '#ff9a3a'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.ellipse(x, s.tz, rx, ry, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore();
}
const isReaper = e => e.type === 'reaperBoss';
const deadLife = e => e.bst ? e.bst.w + 1.3 : e.type === 'dragonBoss' ? 3 : e.boss ? 2.6 : e.isBat ? 1.1 : 1.55;      // how long a body lies there
const sinkAt = (L, f) => { const i = Math.floor(f), a = L[i] || 0; return f === i ? a : Math.round((a + (L[i + 1] || 0)) / 2); };
const SINK = { god: [0, 44, 46], abyss_boss: [0, 30, 18], zombie_boss: [0, 18, 28], pharaoh_boss: [0, 14, 14], werewolf_boss: [0, 18, 8], vampire_boss: [0, 12, 12] };      // giants topple over, they do not fly: how much lower than ordinary bodies they are in the first pictures of the fall
function enemyDraw(e) {
  if (e.limb) { dollArmDraw(e); return; }
  if (e.spawnT > 0) { if (e.wet) drawWetClimb(e); else if (e.climb) drawClimb(e); else if (e.fall) drawFall(e); return; }
  if (e.frogT > 0 && !e.dead) { frogDraw(e.x, e.z, e.y, e.face, e.at + (e.offx || 0)); if (e.hp < e.maxHp) { ctx.fillStyle = 'rgba(0,0,0,.6)'; ctx.fillRect(e.x - cam.x - 15, e.z - e.y - 42, 30, 5); ctx.fillStyle = '#b8283a'; ctx.fillRect(e.x - cam.x - 14, e.z - e.y - 41, 28 * e.hp / e.maxHp, 3); } return; }
  if (e.d.rooted && e.air && !e.dead) { wormTrack(e); return; } if (e.state === 'mon' && e.air && !e.dead) return; if (e.type === 'murderer' && !e.dead) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(e.x - cam.x, e.z - 70, 74, 92, '190,12,26', .22 * (e.fade == null ? 1 : e.fade)); ctx.restore(); redFumes(e.x - cam.x, e.z - e.y, 158, 26, .42); }      // (gone: the Murderer between two places) (the red smoke that always hangs about him)
  if (e.flyer) { const q = clamp(1 - e.y / 260, .35, 1); ctx.fillStyle = `rgba(0,0,0,${.2 + .3 * q})`; ctx.beginPath(); ctx.ellipse(e.x - cam.x, e.z, e.w * .5 * (.55 + .45 * q), e.w * .15 * (.55 + .45 * q), 0, 0, 7); ctx.fill(); }   // shows where it is on the floor; grows as it swoops
  if (e.state === 'slam' && e.sl && e.sl.t >= e.sl.a.riseTime) drawSlamMarker(e);
  const [an, fi] = enemyFrame(e), up_ = offFloor(e), hole = !!e.d.burrow && !!e.pin; if (!e.air && !e.flyer && !up_ && !hole) { if (e.dead) { const q = clamp((e.dc || 0) / .3, 0, 1), a = clamp((deadLife(e) - e.deadT) / .45, 0, 1); ctx.save(); ctx.globalAlpha = a; shadow(e.x - e.face * 28 * q * e.sf, e.z, (20 + 20 * q) * e.sf); ctx.restore(); } else shadow(e.x, e.z, 20 * e.sf); }
  const o = { flash: e.flash > 0, tint: e.iceT > 0 || e.frzT > 0 ? 'rgba(120,200,255,.46)' : e.slowT > 0 || e.wgtT > 0 ? 'rgba(88,88,104,.6)' : slowF() < 1 ? 'rgba(110,185,255,.42)' : (e.pois || e.tox) && !e.dead ? `rgba(110,190,50,${e.tox ? .2 + .03 * e.tox.n : .34})` : e.dazeT > 0 && e.stun > 0 ? 'rgba(255,248,214,.34)' : null }; if (e.d.spriteScale) o.scale = PX * e.d.spriteScale;   // the Stage 6 boss is Jragon's sheet drawn larger
  if (e.d.alpha) { o.alpha = e.d.alpha * (.9 + .1 * Math.sin(e.at * 5)); glow(e.x - cam.x, e.z - e.y - e.h * .5, 44, '150,235,230', .16); }
  if (e.dead) { const L = deadLife(e); o.alpha = (o.alpha || 1) * clamp((L - e.deadT) / .45, 0, 1); }
  if (e.state === 'p2bat') { ctx.fillStyle = 'rgba(0,0,0,.3)'; ctx.beginPath(); ctx.ellipse(e.x - cam.x, e.z, 26, 8, 0, 0, 7); ctx.fill(); const f = frameAt('bat_boss', 'fly', e.at), bx = e.x - cam.x, by = e.z - e.y - 50; drawAura(e, 'bat_boss', 'fly', f, bx, by, {}); drawSpr('bat_boss', 'fly', f, bx, by, e.face < 0); return; }
  if (hole) drawSpr('wormhole', 'back', 0, e.x - cam.x, e.z, false, { alpha: o.alpha == null ? 1 : o.alpha });
  if (up_ && !(e.stun > 0 && e.y < 2)) { crawlDraw(e, o); return; }
  if (e.veil) o.tint = e.veil; if (e.fade != null) o.alpha = (o.alpha || 1) * e.fade;
  if (e.held && !e.dead && !e.hooked) { if (e.sip > 0) o.tint = `rgba(226,214,232,${.1 + .5 * clamp(1 - e.hp / e.maxHp, 0, 1)})`; else { o.tint = `rgba(200,30,70,${.22 + .1 * Math.sin(G.clock * 20)})`; glow(e.x - cam.x, e.z - e.y - e.h * .5, 52, '220,30,70', .3); } }
  const hot = !e.dead && e.fires && e.fires.length > 0; if (hot) withHue(firePal(e.fireBy), () => burnDraw(e, false));
  if (e.d.loose && e.hs === 'crouch' && e.grab && !e.dead) { warnRing(e.x - cam.x, e.z, 34, 12, clamp(e.ht / e.d.loose.tell, 0, 1), '255,60,50'); glow(e.x - cam.x, e.z - 18, 44, '255,60,50', .3); }
  if (e.d.heavenly && !e.dead && !o.flash && !o.tint) glow(e.x - cam.x, e.z - e.y - 50, 46, '255,50,40', .12);
  const lean = e.lz && e.lz.lean; if (lean) { ctx.save(); const cx = e.x - cam.x, cy = e.z - e.y - e.h * .55; ctx.translate(cx, cy); ctx.rotate(-lean); ctx.translate(-cx, -cy); }
  if (e.p2 && !e.dead) drawAura(e, lookE(e), an, fi, e.x - cam.x, e.z - e.y, o); else if (e.d.rim && !e.dead) rimLight(e, an, fi, e.x - cam.x, e.z - e.y, o, ...e.d.rim);
  drawSpr(lookE(e), an, fi, e.x - cam.x, e.z - e.y - (e.d.sprite === 'bat' ? e.dead ? 4 : e.h / 2 : 0) + (an === 'death' && SINK[e.d.sprite] ? sinkAt(SINK[e.d.sprite], fi) : 0), e.face < 0, o);
  if (hole) drawSpr('wormhole', 'front', 0, e.x - cam.x, e.z, false, { alpha: o.alpha == null ? 1 : o.alpha }); if (e.d.emp) commanderDraw(e, o); if (lean) ctx.restore(); if (e.lz && !e.dead && e.lz.st === 'charge') drawMaw(e);
  if (e.type === 'dragonBoss' && !e.dead && an === 'range' && fi > 1 && fi < 6) { const M = mouthOf(e)[1], k = fi === 5 ? .9 : clamp((e.wt / e.windup - .38) / .5, 0, 1); lightSpr('fireorb', loopFx('fireorb', G.clock), M[0] - cam.x, M[1], .15 + .6 * k, .3); }      // the ball he is about to spit
  if (hot) withHue(firePal(e.fireBy), () => burnDraw(e, true));
  if (!e.dead && (e.iceT > 0 || e.frzT > 0 || slowF() < 1)) for (let k = 0; k < 3; k++) { const q = (G.clock * .35 + k / 3 + (e.offx || 0) * .07) % 1; ctx.fillStyle = `rgba(206,234,255,${.20 * Math.sin(q * Math.PI)})`; ctx.beginPath(); ctx.ellipse(e.x - cam.x + (k - 1) * 13 * (e.sf || 1) + Math.sin(q * 6 + k) * 5, e.z - 2 - q * 9, (17 + 9 * q) * (e.sf || 1), 5 + 3 * q, 0, 0, 7); ctx.fill(); }      // cold mist round its feet
  if (e.pois && !e.dead) toxinDraw(e.x, e.z, e.y, e.h, e.pois); if (e.tox && !e.dead) { toxinDraw(e.x, e.z, e.y, e.h, e.tox); const n = e.tox.n; for (let k = 0; k < n; k++) { ctx.fillStyle = n >= PN().poison.max ? '#d8ff8a' : '#6fd030'; ctx.fillRect(Math.round(e.x - cam.x - n * 2 + k * 4), Math.round(e.z - e.y - e.h - 22), 3, 3); } } if (e.dazeT > 0 && !e.dead && (e.stun > 0 || e.flyer)) dazeDraw(e.x - cam.x, e.z - e.y - e.h - 8); if (e.bound && !e.dead) boundDraw(e); if (e.jdg > G.clock && !e.dead) markDraw(e); if (e.shockT > 0 && !e.dead && (e.stun > 0 || e.flyer)) shockDraw(e.x - cam.x, e.z - e.y, e.h, e.w, e.shockV);
  if (!e.dead && (e.ward || e.mn || e.quick)) mindDraw(e);
  if (!e.boss && !e.dead && !e.air && e.hp < e.maxHp) { const bw = 34 * e.sf, x = e.x - cam.x - bw / 2, y = e.z - e.y - e.h - 16; ctx.fillStyle = 'rgba(0,0,0,.6)'; ctx.fillRect(x - 1, y - 1, bw + 2, 5); ctx.fillStyle = '#b8283a'; ctx.fillRect(x, y, bw * e.hp / e.maxHp, 3); }
}
function dogDraw(d) {      // (Jaggy's are wolves, white direwolves with his other look; everybody else's Animal Companion is a dog)
  const S_ = P.id === 'jaggy' && !d.pet ? P.skin ? 'wolf_v' : 'wolf' : 'dog'; shadow(d.x, d.z, S_ === 'dog' ? 13 : P.skin ? 19 : 16); const dy = d.y || 0, bt = SP[S_].anims.bite, biting = d.biteT != null && d.biteT < bt.frames / bt.fps, big = S_ !== 'dog' && isWW() && sk('alpha') ? skN('alpha', 'size') : 1; d.sz = (d.sz || 1) + (big - (d.sz || 1)) * .08; const o = d.sz > 1.01 || d.gh ? { scale: PX * d.sz } : null; if (d.gh) { o.alpha = Math.min(.62, d.gh) + .1 * Math.sin(G.clock * 7); glow(d.x - cam.x, d.z - 22, 44, '120,190,255', .34); }      // (huge beside an Alpha; the ghosts of the Endless Pack shine through)
  if (biting) drawSpr(S_, 'bite', Math.min(bt.frames - 1, Math.floor(d.biteT * bt.fps)), d.x - cam.x, d.z - dy, d.bface < 0, o);   // lunges and snaps at the enemy it hit
  else { const an = dy > 2 ? 'run' : d.gait || 'stand'; drawSpr(S_, an, frameAt(S_, an, d.gait ? d.legs : d.t), d.x - cam.x, d.z - dy, d.face < 0, o); }
}
function boltHit(s) { addFx('boltburst', s.x + sgn(s.vx) * 6, s.z + 1, s.y, { dur: .32 }); addFx('ring', s.x, s.z, 4, { dur: .22, col: '150,150,255', r: 34 }); }
function shotDraw(s) {
  if (s.wait > 0) return;      // still in his hand: it shows when it flies
  if (s.type === 'dollanchor' && !(s.wait > 0)) { const n = P.skin ? 'anchorfly_v' : 'anchorfly', x = s.x - cam.x, y = s.z - s.y; shadow(s.x, s.z, 8); glow(x, y, 20, '110,255,150', .25); drawSpr(n, 'rot', s.vx > 0 ? 0 : 8, x, y, false, { scale: PX * .7 }); return; }
  if (s.vent) { if (s.wait > 0) return; const x = Math.round(s.x - cam.x), y = Math.round(s.z - (s.y || 0)); s.vent = 0; ctx.save(); ctx.translate(x, y); ctx.scale(.7, .7); ctx.translate(-x, -y); try { shotDraw(s); } finally { s.vent = 1; ctx.restore(); } return; }      // (the doll's are smaller)
  const x = s.x - cam.x, y = s.z - s.y;
  if (s.type === 'anchor') { anchorDraw(s); return; } if (s.type === 'sword') { swordDraw(s); return; }
  if (s.type === 'jolt') { const g = Math.min(1, s.t * 9), n = P.skin ? 'joltbolt_v' : 'joltbolt'; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, s.z, 90 * g, 16, voltC(), .3); ctx.restore(); drawSpr(n, 'fly', frameAt(n, 'fly', s.t), x + sgn(s.vx) * 36, y, s.vx < 0, { scale: PX * (.4 + .6 * g) }); return; }
  if (s.type === 'bolt') {   // energy bolt: fades away over the last third of its range
    const al = clamp((s.maxD - s.dist) / (s.maxD * .3), 0, 1); ctx.fillStyle = 'rgba(0,0,0,' + .22 * al + ')'; ctx.beginPath(); ctx.ellipse(x, s.z, 8, 3, 0, 0, 7); ctx.fill(); glow(x, y, 30 + 3 * Math.sin(s.t * 40), '110,130,255', .30 * al); glow(x, s.z, 16, '110,130,255', .18 * al);
    flySpr('bolt', 'fly', frameAt('bolt', 'fly', s.t), x, y, s, { alpha: al }); return;
  }
  if (s.type === 'holybolt') { const al = clamp((s.maxD - s.dist) / (s.maxD * .3), 0, 1); ctx.fillStyle = `rgba(255,214,90,${.22 * al})`; ctx.beginPath(); ctx.ellipse(x, s.z, 15, 4, 0, 0, 7); ctx.fill(); glow(x, y, 28 + 3 * Math.sin(s.t * 40), '255,206,70', .32 * al); flySpr('holybolt', 'fly', frameAt('holybolt', 'fly', s.t), x, y, s, { alpha: al }); return; }
  if (s.type === 'flask' || s.type === 'lab') {      // everything Jasper throws turns over and over in the air
    const fk = s.type === 'flask', k = clamp(1 - (s.y || 0) / 420, .35, 1); ctx.fillStyle = `rgba(0,0,0,${.16 + .16 * k})`; ctx.beginPath(); ctx.ellipse(x, s.z, 11 * k, 4 * k, 0, 0, 7); ctx.fill(); drawSpr(fk ? P.skin ? 'flasks_v' : 'flasks' : 'labgear', fk ? s.kind : s.item, (Math.floor(s.t * (fk ? 13 : 17)) % 8 + 8) % 8, x, y, (s.vx || P.face) < 0); return;
  }
  if (s.type === 'dart') { const f = sgn(s.vx), X = Math.round(x), Y = Math.round(y), bar_ = (a, w, dy, h, c) => { ctx.fillStyle = c; ctx.fillRect(f > 0 ? X + a : X - a - w, Y + dy, w, h); }; bar_(-46, 40, 0, 1, 'rgba(190,240,120,.35)'); bar_(-30, 24, -1, 2, 'rgba(210,250,150,.4)'); bar_(-9, 20, -2, 4, '#14180f'); bar_(-8, 18, -1, 2, '#d5dce4'); bar_(8, 5, -1, 2, '#8fe03c'); bar_(-13, 6, -3, 6, '#14180f'); bar_(-12, 4, -2, 4, '#c23a4a'); return; }
  if (s.type === 'drakefire') { ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, s.z, 34, 9, '255,110,30', .3); lightPool(x, y, 30, 26, '255,96,20', .3); ctx.restore(); drawSpr('drakefire', 'fly', frameAt('drakefire', 'fly', s.t), x, y, s.vx < 0); return; }
  if (s.type === 'shuriken') { ctx.fillStyle = 'rgba(0,0,0,.25)'; ctx.beginPath(); ctx.ellipse(x, s.z, 9, 3, 0, 0, 7); ctx.fill(); drawSpr('shuriken', 'fly', frameAt('shuriken', 'fly', s.t), x, y, s.vx < 0); return; }
  if (s.type === 'vbat') { ctx.fillStyle = 'rgba(0,0,0,.28)'; ctx.beginPath(); ctx.ellipse(x, s.z, 14, 4, 0, 0, 7); ctx.fill(); glow(x, y, 26, BATC(), .24); drawSpr(BATS(), 'fly', frameAt('vbat', 'fly', s.t), x, y + 2 * Math.sin(s.t * 26), s.vx < 0); return; }
  if (s.type === 'grenade') { ctx.fillStyle = 'rgba(0,0,0,.3)'; ctx.beginPath(); ctx.ellipse(x, s.z, 7, 2.6, 0, 0, 7); ctx.fill(); drawSpr(P.skin ? 'dynamite' : 'grenade', 'fly', P.skin ? Math.floor(s.t * 16) % 4 : 0, x, y, false, { rot: s.t * 14 * sgn(s.vx || 1) }); return; }
  const gun = s.type === 'bullet', pic = gun ? !s.lit ? 'bullet_grey' : P.skin ? 'bullet_blue' : 'bullet' : s.type;      // Jane's bullets are grey. Fired during her Ultimate they are golden, and blue in her other look
  if (s.type === 'fireball_big') {
    ctx.fillStyle = 'rgba(0,0,0,.3)'; ctx.beginPath(); ctx.ellipse(x, s.z, 30 * (s.sc || 1), 9 * (s.sc || 1), 0, 0, 7); ctx.fill();
    const q = s.sc || 1, fk = 1 + .07 * Math.sin(s.t * 31); ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, s.z, 118 * q * fk, 30 * q, '255,110,30', .22); glow(x, y, 88 * q * fk, '255,96,20', .16); ctx.restore();
    flySpr('fireball_big', 'fly', frameAt('fireball_big', 'fly', s.t), x, y, s, { scale: PX * q }); return;   // tilts to match a diagonal flight
  } ctx.fillStyle = 'rgba(0,0,0,.25)'; ctx.beginPath(); ctx.ellipse(x, s.z, 8, 3, 0, 0, 7); ctx.fill();
  if (s.silver) glow(x, y, 24, s.lit ? P.skin ? '90,180,255' : '255,214,100' : '214,230,255', .5); flySpr(pic, 'fly', 0, x, y, s, s.silver ? { tint: 'rgba(246,250,255,.7)' } : undefined);
}
// every projectile is drawn flying right: mirrored when it goes left, then tilted along its real path on screen (height and depth together)
function flySpr(n, an, f, x, y, s, o) { const dy = (s.vz || 0) - (s.vy || 0); drawSpr(n, an, f, x, y, s.vx < 0, Object.assign({ rot: Math.atan2(dy, Math.abs(s.vx) + .01) * sgn(s.vx) }, o || {})); }
function kunaiDraw() {
  const k = P.kn, x = k.x - cam.x; ctx.fillStyle = 'rgba(0,0,0,.3)'; ctx.beginPath(); ctx.ellipse(x, k.z, 13, 4, 0, 0, 7); ctx.fill();
  if (k.state === 'fly') { ctx.fillStyle = 'rgba(255,232,226,.5)'; const L = Math.min(70, k.dist * .5), n = Math.round(L / 7); if (!k.wall) for (let q = 0; q < n; q++) { const s = 22 + q * 7, t = s / P.c.smelee.speed; ctx.fillRect(Math.round(x - k.dir * s) - 4, Math.round(k.z - k.y + (k.vy + t * dropG(k.y0, P.c.smelee.distance, P.c.smelee.speed) / 2) * t) - 1, 8, 2); } flySpr(P.skin ? 'sai' : 'kunai', 'fly', 0, x, k.z - k.y, { vx: k.dir * P.c.smelee.speed, vy: k.vy }); return; }
  glow(x, k.z - 16, 24 + 3 * Math.sin(k.t * 5), '255,70,84', .28); drawSpr(P.skin ? 'saiground' : 'kunaiground', 'stand', 0, x, k.z, k.dir < 0, { rot: k.t < .3 ? Math.sin(k.t * 60) * .16 * (1 - k.t / .3) : 0 });      // it quivers as it lands
}
function eshotDraw(s) {
  if ((!s.risen || ['dust', 'tongue', 'ink', 'cosmic'].includes(s.kind)) && swampShotDraw(s)) return;
  if (s.kind === 'scythe') { scytheDraw(s); return; } if (s.kind === 'cleaver') { shadow(s.x, s.z, 16); glow(s.x - cam.x, s.z - s.y, 46, '255,40,50', .32); drawSpr('cleaverfly', 'rot', Math.floor(s.t * 24) % 8, s.x - cam.x, s.z - s.y, s.dir < 0); return; } if (s.kind === 'boulder') { shadow(s.x, s.z, 15); drawSpr('boulder', 'rot', Math.floor(s.t * 14) % 8, s.x - cam.x, s.z - s.y, s.vx < 0); return; } const x = s.x - cam.x, y = s.z - s.y; ctx.fillStyle = 'rgba(0,0,0,.25)'; ctx.beginPath(); ctx.ellipse(x, s.z, 9, 3, 0, 0, 7); ctx.fill();
  if (s.kind === 'jackbomb') { ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, y, 58, 50, '255,130,30', .34); lightPool(x, s.z, 40, 11, '255,130,30', .25); ctx.restore(); drawSpr('jackbomb', 'rot', frameAt('jackbomb', 'rot', s.t), x, y, s.vx < 0); return; }
  if (s.kind === 'lead') { glow(x, y, 15, s.risen ? '158,96,255' : '255,190,90', .3); drawSpr('leadball', 'fx', Math.floor(s.t * 20) % 2, x, y, s.vx < 0, { rot: Math.atan2(s.vz || 0, Math.abs(s.vx) + .01) * sgn(s.vx), tint: s.risen ? 'rgba(158,96,255,.55)' : undefined }); return; }
  if (s.risen && !s.mirrored && SP[{ orb: 'particle', fire: 'fireball' }[s.kind] || s.kind]) {      // thrown by a risen enemy: the same thing in violet
    const n = { orb: 'particle', fire: 'fireball' }[s.kind] || s.kind, o = { tint: 'rgba(158,96,255,.55)' }; glow(x, y, 24, '158,96,255', .34); if (s.kind === 'rock') drawSpr('rock', 'fly', 0, x, y, false, { rot: s.t * 9, tint: o.tint }); else flySpr(n, 'fly', frameAt(n, 'fly', s.t), x, y, s, o); return;
  }
  if (s.kind === 'abyss') { const fd = s.t > s.home ? Math.max(0, 1 - (s.t - s.home) / .35) : 1; glow(x, y, 34, '70,255,190', .26 * fd); drawSpr('depthorb', 'fly', frameAt('depthorb', 'fly', s.t + (s.wob || 0)), x, y, false, { alpha: fd, scale: PX * (.65 + .35 * fd) }); }
  else if (s.kind === 'godbolt') {      // it is drawn from the hand that threw it: it dips from there onto its flat course in one smooth curve and points along it all the way (what it hits is counted on the lane, as before)
    const T = .6, u = Math.min(1, s.t / T), X = x + sgn(s.vx) * s.x1 * (1 - u), h = 36 + (s.y1 - 36) * (1 - u) * (1 - u), Y = s.z - h, v = { vx: s.vx - sgn(s.vx) * (u < 1 ? s.x1 / T : 0), vz: s.vz, vy: u < 1 ? -2 * (s.y1 - 36) * (1 - u) / T : 0 }, fr = frameAt('godbolt', 'fly', s.t);
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(X, s.z, 130, 26, '255,50,34', .34); lightPool(X, Y, 120, 74, '255,50,34', .30); ctx.restore(); flySpr('godbolt', 'fly', fr, X, Y, v); ctx.save(); ctx.globalCompositeOperation = 'lighter'; flySpr('godbolt', 'fly', fr, X, Y, v, { alpha: .3 }); ctx.restore();
  }
  else if (s.kind === 'orb') { glow(x, y, 22, '66,214,170', .3); flySpr('particle', 'fly', frameAt('particle', 'fly', s.t), x, y, s); }
  else if (s.kind === 'fire') { const fr = frameAt('fireball', 'fly', s.t); ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, y, 58, 44, '255,110,30', .4); lightPool(x, s.z, 50, 14, '255,96,24', .3); ctx.restore(); flySpr('fireball', 'fly', fr, x, y, s); ctx.save(); ctx.globalCompositeOperation = 'lighter'; flySpr('fireball', 'fly', fr, x, y, s, { alpha: .25 }); ctx.restore(); }
  else if (s.kind === 'rock') drawSpr('rock', 'fly', 0, x, y, false, { rot: s.t * 9 });
  else if (s.kind === 'bigbone') drawSpr('bigbone', 'fly', frameAt('bigbone', 'fly', s.t), x, y, s.vx < 0);
  else if (s.kind === 'webball') drawSpr('webball', 'fly', frameAt('webball', 'fly', s.t), x, y, s.vx < 0);
  else if (s.kind === 'cutlery') { shadow(s.x, s.z, 8); flySpr('cutlery', s.an, 0, x, y, s); }
  else if (s.kind === 'crock') drawSpr('crockery', s.an, Math.floor(s.t * 14) % 8, x, y, s.vx < 0);
  else if (s.kind === 'jknife') { shadow(s.x, s.z, 8); drawSpr('jknife', 'fly', Math.floor(s.t * 22) % 8, x, y, s.vx < 0); }
  else if (s.kind === 'angelarrow') { glow(x, y, 20, '255,50,44', .26); flySpr('angelarrow', 'fly', frameAt('angelarrow', 'fly', s.t), x, y, s); }
  else if (s.kind === 'arrow') flySpr('arrow', 'fly', 0, x, y, s);
  else if (s.kind === 'bandage') flySpr('bandage', 'fly', 0, x, y, s);
}
function dropDraw(d) {
  if (d.life - d.t < 4 && Math.floor(d.t * 8) % 2) return;
  const bob = Math.abs(Math.sin(d.t * 4)) * 4, n = d.kind === 'heart' || d.kind === 'mana' ? d.kind : 'ammo'; shadow(d.x, d.z, 11);
  drawSpr(n, 'idle', frameAt(n, 'idle', d.t), d.x - cam.x, d.z - 2 - bob, false, { scale: 1.5 });
}
function rope(o, tx, ty) {
  const ox = o.x - cam.x + o.face * 14, oy = o.z - o.y - o.h * .5; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(ox, oy); ctx.lineTo(tx, ty);
  ctx.strokeStyle = '#2a1c14'; ctx.lineWidth = 6; ctx.stroke(); ctx.strokeStyle = '#e6d6a8'; ctx.lineWidth = 3.5; ctx.stroke(); ctx.lineCap = 'butt';
}
function drawRopes() {
  for (const s of eshots) if ((s.kind === 'bandage' || s.kind === 'tongue') && s.owner && !s.owner.dead) (s.kind === 'tongue' ? tongueRope : rope)(s.owner, s.x - cam.x, s.z - s.y);
  for (const q of players) if (q.pull && q.pull.e && !q.pull.e.dead && !q.pull.claw) (q.pull.tongue ? tongueRope : rope)(q.pull.e, q.x - cam.x, q.z - q.y - 30);
}
function drawFx(f) {
  if (f.hue && DH !== f.hue) { withHue(f.hue, () => drawFx(f)); return; }
  if (f.delay > 0) return; const p = f.t / f.dur, x = f.x - cam.x, y = f.z - f.y;
  if (f.kind === 'text') { ctx.globalAlpha = 1 - p * p; words(f.txt, x, y - 34 - p * 34, f.old ? f.size + 'px ' + OLDFONT : fnt(f.size), f.col, 3, '#000', 'center'); ctx.globalAlpha = 1; return; }
  if (f.kind === 'gaspuff') { const n = SP.gaspuff.anims.fx.frames, q = 1 - (1 - p) * (1 - p); drawSpr('gaspuff', 'fx', Math.min(n - 1, Math.floor(p * n)), x + f.face * f.far * q, y + (f.y - f.y1) * Math.min(1, q * 1.5), f.face < 0, { scale: PX * f.sc, alpha: .9 }); return; }
  if (f.kind === 'flaskfx') { const n = SP.flaskfx.anims[f.an].frames; drawSpr('flaskfx', f.an, clamp(Math.floor(p * n), 0, n - 1), x, y, f.face < 0, { scale: PX * (f.scale || 1) }); return; }
  if (f.kind === 'ring') {   // a shock wave: a bright front with a fading wake of light behind it
    const e = 1 - (1 - p) * (1 - p), R = f.r * e, a = 1 - p, w = p < .3 ? 5 : p < .65 ? 3 : 2; ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (let k = 0; k < 4; k++) { const q = R - (8 + f.r * .035) * k * (1 + p); if (q < 4) break; ctx.strokeStyle = `rgba(${f.col},${[.42, .20, .11, .05][k] * a})`; ctx.lineWidth = Math.round((6 + Math.min(8, f.r * .018)) * (k ? 1.4 : 1)); ctx.beginPath(); ctx.ellipse(x, f.z - 6, q, q * .35, 0, 0, 7); ctx.stroke(); }
    ctx.globalCompositeOperation = 'source-over'; ctx.strokeStyle = `rgba(255,255,255,${.7 * a})`; ctx.lineWidth = w; ctx.beginPath(); ctx.ellipse(x, f.z - 6, R, R * .35, 0, 0, 7); ctx.stroke(); ctx.restore(); return;
  }
  if (f.kind === 'arc') { drawArc(f, p, x, y); return; }
  if (f.kind === 'rind') { const X = Math.round(x + f.vx * f.t), Y = Math.round(Math.min(f.z, y - f.vy * f.t + 420 * f.t * f.t)), s = Math.round(f.s); ctx.globalAlpha = 1 - p * p * p; ctx.fillStyle = f.col ? f.col : f.leaf ? ['#8c4016', '#b8601e', '#6e4e18'][s % 3] : ['#e06c1a', '#f7963a', '#ad4310'][s % 3]; ctx.fillRect(X - s, Y - (s >> 1), s * 2, s); ctx.fillStyle = 'rgba(30,10,4,.45)'; ctx.fillRect(X - s, Y - (s >> 1) + s - 1, s * 2, 1); ctx.globalAlpha = 1; return; }      // bits of pumpkin, dead leaves
  if (f.kind === 'frostbit') { const s = f.s; ctx.fillStyle = p < .4 ? '#ffffff' : '#9adcff'; ctx.globalAlpha = 1 - p * p; const X = Math.round(x + (f.vx || 0) * f.t), Y = Math.round(y - (f.vy || 0) * f.t + 160 * f.t * f.t); ctx.fillRect(X - s, Y, s * 2 + 1, 1); ctx.fillRect(X, Y - s, 1, s * 2 + 1); ctx.fillRect(X - 1, Y - 1, 3, 3); ctx.globalAlpha = 1; return; }
  if (f.kind === 'dropbone') { const h = Math.abs(Math.sin(p * 9.4)) * 26 * (1 - p); ctx.fillStyle = `rgba(0,0,0,${.25 * (1 - p)})`; ctx.beginPath(); ctx.ellipse(x + f.vx * f.t, f.z, 18, 5, 0, 0, 7); ctx.fill(); drawSpr('bigbone', 'fly', p < .75 ? Math.floor(p * 14) % 8 : 0, x + f.vx * f.t, f.z - h - 12, f.face < 0, { alpha: clamp((1 - p) * 3, 0, 1) }); return; }
  if (f.kind === 'scorch') { ctx.fillStyle = p < .25 ? 'rgba(255,170,60,.8)' : p < .55 ? 'rgba(200,64,16,.6)' : `rgba(24,10,8,${.55 * (1 - p) / .45})`; ctx.beginPath(); ctx.ellipse(x, f.z, 17 * (1 - p * .25), 6 * (1 - p * .25), 0, 0, 7); ctx.fill(); return; }
  if (f.kind === 'leaf') { leafDraw(x + f.vx * f.t * (1 - p * .5) + 6 * Math.sin(f.t * 9 + f.k), y - f.vy * f.t + 90 * f.t * f.t, f.k, 1 - p * p); return; }
  if (f.kind === 'windbit') { const w = clamp(Math.hypot(f.vx, f.vy) * .07, 6, 26); ctx.fillStyle = `rgba(232,242,252,${.75 * (1 - p)})`; ctx.fillRect(Math.round(x + f.vx * f.t - w / 2), Math.round(y - f.vy * f.t), Math.round(w), 2); return; }
  if (f.kind === 'boonmote') { ctx.fillStyle = `rgba(${p < .3 ? '255,255,255' : f.col},${1 - p * .6})`; const n = p < .5 ? 4 : 3; ctx.fillRect(Math.round(x + f.vx * f.t), Math.round(y - f.vy * f.t + Math.sin(f.t * 14 + f.vx) * 5), n, n); return; }
  if (f.kind === 'stonemote') { const u = p * p * (3 - 2 * p), v = 1 - u, X = v * v * f.x + 2 * v * u * f.bx + u * u * f.x1, Y = v * v * f.y + 2 * v * u * f.by + u * u * f.y1, n = p < .6 ? 5 : 3; ctx.fillStyle = `rgba(${p < .25 ? '255,224,224,.95' : p < .6 ? '255,74,92,.85' : '192,28,56,.7'})`; ctx.fillRect(Math.round(X - cam.x), Math.round(f.z - Y), n, n); return; }
  if (f.kind === 'redmote') { const n = p < .5 ? 4 : 2; ctx.fillStyle = `rgba(${p < .3 ? '255,208,208,.95' : p < .6 ? '255,74,92,.8' : '160,16,40,.55'})`; ctx.fillRect(Math.round(x + f.vx * f.t), Math.round(y - f.vy * f.t), n, n); return; }
  if (f.kind === 'redshard') { drawSpr('redshard', 'fx', (f.k + Math.floor(f.t * 16)) % 6, x + f.vx * f.t, Math.min(f.z, y - f.vy * f.t + 420 * f.t * f.t), false, { scale: PX * f.s, alpha: 1 - p * p * p }); return; }
  if (f.kind === 'stoneburst') { const e = 1 - (1 - p) * (1 - p), a = 1 - p; for (const [R_, c, q] of [[230, '160,0,24', .34], [150, '230,20,46', .42], [84, '255,90,100', .55], [40, '255,230,226', .9]]) { ctx.fillStyle = `rgba(${c},${q * a})`; ctx.beginPath(); ctx.arc(x, y, Math.round(R_ * e), 0, 7); ctx.fill(); } ctx.fillStyle = `rgba(255,120,120,${.6 * a})`; for (let k = 0; k < 14; k++) { const q = k / 14 * 6.283 + .2; ctx.beginPath(); ctx.moveTo(x + Math.cos(q - .05) * 30, y + Math.sin(q - .05) * 30); ctx.lineTo(x + Math.cos(q) * (120 + 190 * e), y + Math.sin(q) * (120 + 190 * e) * .8); ctx.lineTo(x + Math.cos(q + .05) * 30, y + Math.sin(q + .05) * 30); ctx.fill(); } return; }
  if (f.kind === 'smokebit') { ctx.fillStyle = `rgba(${p < .5 ? '90,76,134' : '48,40,78'},${.6 * (1 - p)})`; ctx.beginPath(); ctx.arc(Math.round(x + f.vx * f.t), Math.round(y - f.vy * f.t), Math.round(f.s * (.7 + .6 * p)), 0, 7); ctx.fill(); return; }
  if (f.kind === 'cinder') { const s = p < .5 ? 4 : 2; ctx.fillStyle = `rgba(${p < .25 ? '255,240,176,.95' : p < .5 ? '255,184,58,.85' : p < .75 ? '240,112,30,.7' : '154,44,20,.5'})`; ctx.fillRect(Math.round(x + (f.vx || 0) * f.t + Math.sin(f.t * 14 + f.z) * 4), Math.round(y - (f.vy || 0) * f.t), s, s); return; }
  if (f.kind === 'empwave') {      // the EMP: rings of purple and pink that run out over the whole screen
    const e = 1 - (1 - p) * (1 - p), a = 1 - p * p; ctx.save(); glow(x, y, 30 + 60 * e, '220,90,255', .5 * (1 - p));
    for (const [d, w, col] of [[0, 8, '190,70,255'], [34, 6, '255,100,210'], [70, 4, '150,60,230']]) { const r = 1000 * e - d; if (r > 6) pxRing(x, y, r, r * .55, w, col, a); } ctx.restore(); return;
  }
  if (f.kind === 'guard') {      // a blow has met his guard: two short bright bows in front of it
    const e = 1 - (1 - p) * (1 - p), a = 1 - p * p; ctx.save(); ctx.translate(x, y); ctx.scale(f.face, 1); for (const [r_, w, c] of [[16 + 20 * e, 7, `rgba(120,170,230,${.55 * a})`], [15 + 18 * e, 3, `rgba(255,255,255,${.95 * a})`], [26 + 24 * e, 2, `rgba(200,226,255,${.7 * a})`]]) { ctx.strokeStyle = c; ctx.lineWidth = w * f.s; ctx.beginPath(); ctx.ellipse(-14, 0, r_ * .8 * f.s, r_ * 1.15 * f.s, 0, -1.05, 1.05); ctx.stroke(); } ctx.restore(); return;
  }
  if (f.kind === 'crit') {      // a jagged red star round a white heart
    const e = 1 - Math.pow(1 - p, 3), a = 1 - p * p; ctx.save(); ctx.translate(x, y); ctx.rotate(f.rot); for (const [k, c] of [[1, `rgba(120,6,16,${.75 * a})`], [.82, `rgba(240,30,34,${.95 * a})`], [.42, `rgba(255,226,214,${a})`]]) { ctx.fillStyle = c; ctx.beginPath(); for (let q = 0; q < 20; q++) { const R_ = (q % 2 ? 13 : q % 4 ? 38 : 58) * k * f.s * (.45 + .55 * e), an = q / 20 * Math.PI * 2; ctx.lineTo(Math.cos(an) * R_, Math.sin(an) * R_); } ctx.fill(); } ctx.restore(); return;
  }
  if (f.kind === 'toxin') { const n = p < .7 ? 4 : 2; ctx.globalAlpha = 1 - p * p; ctx.fillStyle = '#2c5a14'; ctx.fillRect(Math.round(x + f.vx * f.t) - 1, Math.round(y - f.vy * f.t) - 1, n + 2, n + 2); ctx.fillStyle = p < .5 ? '#b6f25a' : '#7cc83a'; ctx.fillRect(Math.round(x + f.vx * f.t), Math.round(y - f.vy * f.t), n, n); ctx.globalAlpha = 1; return; }
  if (f.kind === 'glint') { const n = p < .4 ? 4 : p < .75 ? 3 : 2; ctx.fillStyle = `rgba(${f.cold ? p < .4 ? '255,255,255,.95' : '169,205,242,.75' : p < .3 ? '255,251,224,.95' : p < .65 ? '255,217,90,.85' : '232,160,40,.6'})`; ctx.fillRect(Math.round(x + f.vx * f.t), Math.round(y - f.vy * f.t + 160 * f.t * f.t), n, n); return; }
  if (f.kind === 'cross') { const k = f.s, X = Math.round(x + Math.sin(f.t * 5 + f.x) * 5), Y = Math.round(y - 74 * f.t); ctx.globalAlpha = 1 - p * p; ctx.fillStyle = p < .5 ? '#fff3b8' : '#ffd24a'; ctx.fillRect(X - k / 2, Y - k * 3, k, k * 5); ctx.fillRect(X - k * 1.5, Y - k * 2, k * 3, k); ctx.globalAlpha = 1; return; }
  if (f.kind === 'gash') {      // the cut itself, for an instant: a white sliver with a red edge. Three of them for claws
    const e = Math.min(1, p / .35), a = 1 - p * p; ctx.save(); ctx.translate(x, y); ctx.scale(f.face, 1); ctx.rotate(f.rot); for (let k = 0; k < f.n; k++) { const o = (k - (f.n - 1) / 2) * 13, L = (f.n > 1 ? 30 : 44) * f.s, w = f.n > 1 ? 4.5 : 6; for (const [q, c] of [[1.7, `rgba(224,30,56,${.62 * a})`], [.75, `rgba(255,246,240,${.96 * a})`]]) { ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(-L, o); ctx.lineTo(-L + 2 * L * e * .55, o - w * q * (1 - p)); ctx.lineTo(-L + 2 * L * e, o); ctx.lineTo(-L + 2 * L * e * .55, o + w * q * (1 - p)); ctx.fill(); } } ctx.restore(); return;
  }
  if (f.kind === 'dropped') { const u = Math.min(1, f.t / .55), y0 = 60 * Math.sin(Math.min(1, u * 1.05) * Math.PI) * (1 - u * .4), X = x + f.vx * u; ctx.save(); ctx.globalAlpha = clamp((f.dur - f.t) / .45, 0, 1); shadow(f.x + f.vx * u, f.z, 34); drawSpr(f.spr, 'fx', Math.min(3, Math.floor(u * 4)), X, f.z - y0, f.face < 0, { alpha: clamp((f.dur - f.t) / .45, 0, 1) }); ctx.restore(); return; }
  if (f.kind === 'dropscythe') { const u = Math.min(1, f.t / .6), al = clamp((f.dur - f.t) / .45, 0, 1), y0 = 96 * Math.sin((.25 + .75 * u) * Math.PI) * (1 - u * .3), X = x + f.vx * u; ctx.save(); ctx.globalAlpha = al; shadow(f.x + f.vx * u, f.z, 40); ctx.restore(); if (u < 1) drawSpr('scythefly', 'spin', Math.floor(f.t * 20) % 8, X, f.z - 20 - y0, f.face < 0, { alpha: al }); else drawSpr('scythefly', 'lie', 0, X, f.z, f.face < 0, { alpha: al }); return; }
  if (f.kind === 'voltbit') { const L = f.s * (1 - p * .4), c = Math.cos(f.r) * L, s = Math.sin(f.r) * L; boltLine(x - c, y - s, x + c, y + s, f.x + Math.floor(f.t * 30), 1.6, f.red, 1 - p); return; }
  if (f.kind === 'voltarc') { boltLine(x, y, f.x2 - cam.x, f.z2 - f.y2, f.x + Math.floor(f.t * 26), 2.4, f.red, 1 - p * p); return; }
  if (f.kind === 'rag') { ctx.save(); ctx.globalAlpha = 1 - p * p; ctx.translate(x + f.vx * f.t * (1 - p * .4), Math.min(f.z, y - f.vy * f.t + 260 * f.t * f.t)); ctx.rotate(f.r + f.t * 7); ctx.fillStyle = '#26262c'; ctx.fillRect(-f.s / 2 - 1, -f.s / 3 - 1, f.s + 2, f.s * .66 + 2); ctx.fillStyle = '#787880'; ctx.fillRect(-f.s / 2, -f.s / 3, f.s, f.s * .66); ctx.restore(); return; }
  if (f.kind === 'flit') { drawSpr('bat', 'fly', Math.floor(f.t * 18 + f.r) % 6, x + f.vx * f.t, y - f.vy * f.t - 30 * Math.sin(f.t * 9 + f.r), f.vx < 0, { scale: PX * .62, tint: 'rgba(20,6,18,.8)', alpha: Math.min(1, (1 - p) * 3) }); return; }
  if (f.kind === 'gore') { const n = f.s * (p < .7 ? 1 : .6); ctx.fillStyle = p < .35 ? '#ff4a5c' : p < .7 ? '#c8152e' : '#7a0c1e'; const Y = Math.min(f.z, y - f.vy * f.t + 340 * f.t * f.t); ctx.fillRect(Math.round(x + f.vx * f.t), Math.round(Y), n, n); return; }
  if (f.kind === 'shade') { drawSpr(f.look, 'dashatk', 1, x, y, f.face < 0, { tint: 'rgba(200,30,50,.75)', alpha: .5 * (1 - p) }); return; }      // where she was, on the way to the kunai
  if (f.kind === 'starstuck') { drawSpr('shuriken', 'fly', 1, x, f.z - 5, f.face < 0, { alpha: Math.min(1, (1 - p) * 3) }); return; }
  if (f.kind === 'mote') { ctx.fillStyle = `rgba(110,255,205,${.8 * (1 - p)})`; ctx.fillRect(Math.round(x) - 2, Math.round(y) - 2, 4, 4); return; }
  if (f.kind === 'drop') { ctx.fillStyle = `rgba(200,228,214,${1 - p})`; ctx.fillRect(Math.round(x + f.vx * f.t), Math.round(y - f.vy * f.t + 420 * f.t * f.t), 5, 5); return; }

  if (f.kind === 'zapline') { drawZapLine(f, p, x, y); return; }
  if (f.kind === 'cloud') { drawCloud(f, p, x, y); return; }
  if (f.kind === 'blast') {   // grenade / fireball burst: the sheet closest to the blast radius
    const n = f.r < 64 ? 48 : f.r < 98 ? 84 : 112; if (p < .4) glow(x, y - 10, f.r * 1.35, '255,150,60', .42 * (1 - p / .4)); drawSpr('boom_' + n, 'fx', fxAt('boom_' + n, p), x, y - 10, false, { scale: PX * f.r / n }); return;
  }
  if (f.kind === 'cracks') {   // earthquake: the floor splits open from his feet outwards; the glow in the deep part throbs, then it all closes and fades
    const K = f.k || 1, g = (1 - Math.pow(1 - Math.min(1, f.t / .34), 2)) * K, al = p < .62 ? 1 : 1 - (p - .62) / .38; ctx.save(); ctx.beginPath(); ctx.ellipse(x, f.z, 620 * g + 8, 210 * g + 4, 0, 0, 7); ctx.clip(); ctx.beginPath(); ctx.rect(0, 306, W, H - 306); ctx.clip();
    if (f.cold) { drawSpr('cracks', 'fx', 0, x, f.z, false, { alpha: al, tint: 'rgba(14,9,13,.86)', scale: PX * K }); ctx.restore(); return; }
    drawSpr('cracks', 'fx', 0, x, f.z, false, { alpha: al, scale: PX * K }); ctx.globalCompositeOperation = 'lighter'; const th = al * (.75 + .25 * Math.sin(f.t * 17)); lightPool(x, f.z, 420 * g, 150 * g, '255,96,24', .24 * th); lightPool(x, f.z, 190 * g, 62 * g, '255,170,70', .26 * th); ctx.restore(); return;
  }
  if (f.kind === 'haze') { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const r = f.r * (1 - p * .7); lightPool(x + f.vx * f.t, y - 26 * p, r, r * .8, p < .4 ? '255,130,40' : '220,60,20', .34 * (1 - p)); ctx.restore(); return; }
  if (f.kind === 'shaft') { shaftDraw(f, p, x); return; }
  if (f.kind === 'frostpop') { frostPop(f, p, x, y); return; }
  if (f.kind === 'skybolt') {      // see-through lightning: the light it throws, the bolt, and a little of it once more as pure light
    const fr = fxAt('skybolt', p), a = 1 - p; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, f.z, 230, 62, '255,60,40', .55 * a); lightPool(x, f.z - 200, 150, 330, '255,50,34', .26 * a); ctx.restore(); drawSpr('skybolt', 'fx', fr, x, f.z, f.flip); ctx.save(); ctx.globalCompositeOperation = 'lighter'; drawSpr('skybolt', 'fx', fr, x, f.z, f.flip, { alpha: .3 * a }); ctx.restore(); return;
  }
  if (f.kind === 'hurl') { hurlDraw(f, p, x); return; }
  if (f.kind === 'crackhit') { const k = f.k || 1, g = (1 - Math.pow(1 - Math.min(1, f.t / .16), 2)) * k, al = p < .6 ? 1 : 1 - (p - .6) / .4; ctx.save(); ctx.beginPath(); ctx.ellipse(x, f.z, 152 * g + 4, 54 * g + 2, 0, 0, 7); ctx.clip(); drawSpr('crackhit', 'fx', 0, x, f.z, false, { alpha: al, scale: PX * k, tint: f.cold ? 'rgba(14,9,13,.86)' : null }); ctx.restore(); return; }
  if (f.kind === 'shard') { const n = SP.shard.anims[f.v].frames, u = p < .16 ? p / .16 * 2.99 : p < .7 ? 3 + (p - .16) / .54 * 1.5 : 4.5 + (p - .7) / .3 * 2.49; drawSpr('shard', f.v, Math.min(n - 1, Math.floor(u)), x, f.z, f.face < 0, { scale: PX * f.scale, alpha: p > .72 ? 1 - (p - .72) / .28 * .8 : 1 }); return; }
  if (f.kind === 'debris') {
    const t = f.t, up = f.vy * t - 520 * t * t, yy = Math.max(0, up); if (up < 0 && t > .3) return;
    drawSpr('rock', 'fly', 0, x + (f.vx || 0) * t, f.z - yy, false, { scale: f.sc, rot: f.rot + t * 8, alpha: 1 - p * p }); return;
  }
  if (!SP[f.kind]) return;
  const a = SP[f.kind].anims.fx, fr = Math.min(a.frames - 1, Math.floor(p * a.frames));
  drawSpr(f.kind, 'fx', fr, f.follow && f.who ? f.who.x + f.off - cam.x : x, y, f.face < 0, { scale: PX * (f.scale || 1), flipY: f.up, tint: f.tint, rot: f.rot, alpha: f.alpha ? f.alpha * (1 - p * p * .6) : 1 });   // up = a rising swing: the slash sweeps from low to high
}
// Spell sword swing: a crisp, tapered crescent swept from above Jones down to the ground in front of him (drawn as vector so it can be any size)
// It is made of light: a fan of haze between the hand and the edge, and an edge that is bright at the front and thins out to nothing behind
function drawArc(f, p, x, y) {
  const ud = f.up ? -1 : 1, end = -84 + 166 * Math.min(1, p * 1.7), start = Math.max(-84, end - 124), n = 30, R = f.R, Ry = f.Ry, fa = p < .55 ? 1 : 1 - (p - .55) / .45, wm = Math.max(15, R * .10) * (.7 + .3 * fa), rad = Math.PI / 180;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  ctx.save(); ctx.translate(x, y); ctx.scale(f.face, ud * Ry / R); const fan = ctx.createRadialGradient(0, 0, R * .16, 0, 0, R); fan.addColorStop(0, 'rgba(70,90,255,0)'); fan.addColorStop(.6, `rgba(80,110,255,${.10 * fa})`); fan.addColorStop(1, `rgba(120,170,255,${.26 * fa})`); ctx.fillStyle = fan; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, R, (start + (end - start) * .25) * rad, end * rad); ctx.closePath(); ctx.fill(); ctx.restore();
  for (const [sc, col, al, pw] of [[3.6, '60,70,255', .12, .9], [2.3, '80,120,255', .22, 1.1], [1.3, '130,190,255', .40, 1.5], [.55, '235,248,255', .85, 2]]) {
    for (let k = 0; k < n; k++) {
      const t0 = k / n, t1 = (k + 1) / n, w = t => wm * sc * Math.pow(Math.sin(Math.PI * (.10 + t * .82)), .9) * .5, at = (t, q) => { const a = (start + (end - start) * t) * rad; return [x + Math.cos(a) * (R + q) * f.face, y + Math.sin(a) * (Ry + q * .75) * ud]; };
      ctx.fillStyle = `rgba(${col},${al * fa * Math.pow((t0 + t1) / 2, pw)})`; const P0 = at(t0, w(t0)), P1 = at(t1, w(t1)), P2 = at(t1, -w(t1)), P3 = at(t0, -w(t0)); ctx.beginPath(); ctx.moveTo(...P0); ctx.lineTo(...P1); ctx.lineTo(...P2); ctx.lineTo(...P3); ctx.fill();
    }
  }
  for (let k = 0; k < 22; k++) { const u = (k * .618) % 1, ang = (start + (end - start) * u) * rad, q = 1 - .10 + .34 * p * ((k * 7) % 5) / 4, sz = k % 3 ? 2 : 3; ctx.fillStyle = `rgba(${k % 3 ? '210,236,255' : '190,160,255'},${fa * (.35 + .65 * u)})`; ctx.fillRect(Math.round(x + Math.cos(ang) * R * q * f.face), Math.round(y + Math.sin(ang) * Ry * q * ud - p * 8), sz, sz); }
  ctx.restore();
}
function swordMotes() {      // flecks of blue light circling Jones while the sword is out
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let k = 0; k < 12; k++) { const a = G.clock * (1.2 + (k % 3) * .3) + k * 2.1, q = (G.clock * .45 + k / 12) % 1, x = P.x - cam.x + Math.cos(a) * (34 - 10 * q), y = P.z - P.y - 6 - q * 100 + Math.sin(a) * 7, b = Math.sin(q * Math.PI); ctx.fillStyle = `rgba(110,150,255,${.22 * b})`; ctx.fillRect(Math.round(x) - 3, Math.round(y) - 3, 8, 8); ctx.fillStyle = `rgba(214,236,255,${.8 * b})`; ctx.fillRect(Math.round(x), Math.round(y), 2, 2); }
  ctx.restore();
}
function lightPool(x, y, rx, ry, col, al) {      // light lying on the ground, soft towards the edge: three flat steps, like the sprites
  if (rx < 2 || ry < 1) return; if (DH) col = hueOf(col, DH); const old = ctx.fillStyle; for (const [k, q] of [[.86, .16], [.6, .22], [.34, .3]]) { ctx.fillStyle = `rgba(${col},${al * q * 1.1})`; ctx.beginPath(); ctx.ellipse(x, y, rx * k, ry * k, 0, 0, 7); ctx.fill(); } ctx.fillStyle = old;
}
function shaftDraw(f, p, x) {      // a sheet of light standing up out of a crack
  const a = Math.sin(Math.min(1, p * 1.25) * Math.PI) * .9, h = f.h * (.55 + .45 * Math.min(1, p * 3)), w = f.w; ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (const [k, col, al] of [[1, '255,90,20', .20], [.5, '255,150,50', .24], [.2, '255,226,150', .34]]) { const g = ctx.createLinearGradient(0, f.z, 0, f.z - h); g.addColorStop(0, `rgba(${DH ? hueOf(col, DH) : col},${al * a})`); g.addColorStop(.5, `rgba(${DH ? hueOf(col, DH) : col},${al * a * .4})`); g.addColorStop(1, `rgba(${DH ? hueOf(col, DH) : col},0)`); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x - w * .5 * k, f.z); ctx.lineTo(x + w * .5 * k, f.z); ctx.lineTo(x + w * .72 * k, f.z - h); ctx.lineTo(x - w * .72 * k, f.z - h); ctx.fill(); }
  ctx.restore();
}
function hurlDraw(f, p, x) {      // the red light the bolt leaves in the air on its way over his head into the throw
  const n = 16, A0 = [BOLT.x0, BOLT.y0], C = [200, 400], E = [BOLT.hx, BOLT.hy], at = u => { const v = 1 - u; return [x + f.face * (v * v * A0[0] + 2 * u * v * C[0] + u * u * E[0]), f.z - (v * v * A0[1] + 2 * u * v * C[1] + u * u * E[1])]; }, t0 = p * p; ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  for (const [w, c, a] of [[26, '255,40,28', .16], [15, '255,60,40', .24], [7, '255,140,110', .4], [3, '255,236,226', .7]]) for (let k = 0; k < n; k++) { const u = t0 + (1 - t0) * k / n, q = at(u), r = at(u + (1 - t0) / n), g = (k + 1) / n; ctx.strokeStyle = `rgba(${c},${a * g * (1 - p)})`; ctx.lineWidth = Math.max(1, w * g); ctx.lineCap = 'butt'; ctx.beginPath(); ctx.moveTo(q[0], q[1]); ctx.lineTo(r[0], r[1]); ctx.stroke(); } ctx.restore();
}
function frostPop(f, p, x, y) {      // splinters of ice jumping off whoever the cold bites
  ctx.save(); const e = 1 - (1 - p) * (1 - p); for (let k = 0; k < 7; k++) { const a = f.r + k * .9, d = (10 + (k * 13) % 17) * f.s * e, X = Math.round(x + Math.cos(a) * d), Y = Math.round(y + Math.sin(a) * d * .9 + 14 * p * p), L = 5 + k % 3 * 2, al = 1 - p; ctx.fillStyle = `rgba(150,210,255,${.30 * al})`; ctx.fillRect(X - 2, Y - L, 5, L * 2); ctx.fillStyle = `rgba(236,250,255,${.75 * al})`; ctx.fillRect(X, Y - L + 1, 1.5, L * 2 - 2); } ctx.restore();
}
// timed area effects: Jones' lightning and Jragon's flame breath
function aoeDraw(a) { if (SKAOE[a.kind]) { if (a.kind === 'eye' && a.t >= 0) galeDraw({ t: a.t, x: a.x, at: a.x, z: a.z, face: a.face, travel: a.dur - .28 }); return; }
  if (a.kind === 'lava' || a.kind === 'chant') return;      // (the chant is painted on the floor, under everybody)
  const p = a.t / a.dur;
  if (a.kind === 'zap') {      // the light goes up in one flash and flickers out; the bolts are drawn over it, then once more, faintly, as pure light
    const q = Math.min(1, .5 + a.t * 5) * a.rx / 180, x = a.ox - cam.x, fr = loopFx('zapburst', a.t), out = clamp((1 - p) / .3, 0, 1), fl = Math.floor(a.t * 11) % 2 ? .6 : 1; ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(x, a.oz, a.rx * 1.25 * q, a.rx * .46 * q, '70,110,255', .34 * fl * out); lightPool(x, a.oz - 14, a.rx * .5 * q, a.rx * .4 * q, '150,190,255', .30 * fl * out); ctx.restore();
    drawSpr('zapburst', 'fx', fr, x, a.oz, a.face < 0, { scale: PX * q, alpha: .35 + .65 * out }); ctx.save(); ctx.globalCompositeOperation = 'lighter'; drawSpr('zapburst', 'fx', fr, x, a.oz, a.face < 0, { scale: PX * q, alpha: .4 * out }); ctx.restore(); return;
  }
  if (a.kind === 'wrath' || a.kind === 'jstrike') return; if (a.kind === 'joltbeam') { joltBeamDraw(a); return; }
  if (a.kind === 'light') { withHue(a.pal, () => lightDraw(a)); return; } if (a.kind === 'gale') { galeDraw(a); return; }
  // flame breath: a looping jet that shoots out of the mouth, clipped to how far it has got
  const jt = P.act && P.act.tilt || 0, gx = P.x - cam.x + a.face * (a.off + (jt > .4 ? -2 : jt < -.4 ? 3 : 0)), sl = a.face * jetSlope(), gy = P.z - P.y - a.hy, L = Math.min(1, a.t * 6) * (p > .93 ? (1 - p) / .07 : 1) * 324;
  const fr = loopFx('flamejet', a.t), wb = 1 + .08 * Math.sin(a.t * 37); ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(gx + a.face * L * .5, P.z + L * .5 * sl * a.face, L * .55, 26 * wb, '255,96,20', .34); lightPool(gx + a.face * L * .55, gy + L * .55 * sl * a.face, L * .5, 62 * wb, '255,84,16', .20); ctx.restore();      // see-through fire: the light it throws, the flames, and once more a little of them as pure light
  ctx.save(); if (sl) ctx.transform(1, sl, 0, 1, 0, -gx * sl); ctx.beginPath(); const F_ = a.face; ctx.moveTo(gx - F_ * 6, gy - 80); ctx.lineTo(gx + F_ * Math.max(0, L - 60), gy - 80); for (let i = 0; i <= 16; i++) { const v = i / 8 - 1; ctx.lineTo(gx + F_ * Math.max(0, L - 34 * v * v - (i % 2 ? 0 : 13 + 6 * Math.sin(a.t * 31 + i * 2))), gy + v * 70); } ctx.lineTo(gx + F_ * Math.max(0, L - 60), gy + 80); ctx.lineTo(gx - F_ * 6, gy + 80); ctx.clip();      // (the far end is torn into tongues, not cut off straight)
  drawSpr('flamejet', 'fx', fr, gx, gy, a.face < 0); ctx.globalCompositeOperation = 'lighter'; drawSpr('flamejet', 'fx', fr, gx, gy, a.face < 0, { alpha: .14 }); ctx.restore();
}
let FROST = null;      // pictures the blizzard needs, made once: three sizes of snowflake and the ice that grows in from the edges of the screen
function makeFrost() {
  const mk = (w, h, fn) => { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d')); return c; }, px = (c, x, y, w, h, a) => { c.fillStyle = `rgba(232,246,255,${a})`; c.fillRect(x, y, w, h); };
  FROST = { fl: [mk(4, 4, c => { px(c, 0, 1, 4, 2, .28); px(c, 1, 0, 2, 4, .28); px(c, 1, 1, 2, 2, .5); }), mk(9, 9, c => { px(c, 0, 4, 9, 1, .34); px(c, 4, 0, 1, 9, .34); px(c, 2, 2, 5, 5, .22); px(c, 3, 3, 3, 3, .72); }), mk(17, 17, c => { px(c, 0, 8, 17, 1, .4); px(c, 8, 0, 1, 17, .4); for (let k = 2; k < 15; k++) { px(c, k, k, 1, 1, .4); px(c, k, 16 - k, 1, 1, .4); } px(c, 4, 4, 9, 9, .12); px(c, 6, 6, 5, 5, .4); px(c, 7, 7, 3, 3, .8); })] };
  FROST.fog = mk(256, 256, c => { const g = c.createRadialGradient(128, 128, 0, 128, 128, 128); g.addColorStop(0, 'rgba(214,234,255,.17)'); g.addColorStop(.55, 'rgba(214,234,255,.08)'); g.addColorStop(1, 'rgba(214,234,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 256, 256); });
  FROST.mist = mk(W / 2, H / 2, c => { FROST.mx = c; });      // fog and ice are laid over each other here, at half size, and go over the screen in one piece
  FROST.gust = [...Array(11)].map((_, k) => { const L = 120 + (k * 47) % 130, d = L * .28; return { L, d, c: mk(L + 4, Math.ceil(d) + 4, c => { const g = c.createLinearGradient(2, d + 2, L + 2, 2); g.addColorStop(0, 'rgba(236,247,255,0)'); g.addColorStop(.3, 'rgba(236,247,255,.34)'); g.addColorStop(1, 'rgba(236,247,255,0)'); c.strokeStyle = g; c.lineWidth = 1 + k % 3; c.beginPath(); c.moveTo(2, d + 2); c.lineTo(L + 2, 2); c.stroke(); }) }; });
  let sd = 7; const r = () => (sd = (sd * 16807) % 2147483647) / 2147483647, w = W / 2, h = H / 2;
  FROST.ice = mk(w, h, c => {      // haze, pale edges and ice in one picture: the whole screen is painted over once and not three times
    const g = c.createRadialGradient(w / 2, h / 2, 125, w / 2, h / 2, 300); g.addColorStop(0, 'rgba(190,225,255,0)'); g.addColorStop(1, 'rgba(190,225,255,.30)'); c.fillStyle = 'rgba(110,170,240,.09)'; c.fillRect(0, 0, w, h); c.fillStyle = g; c.fillRect(0, 0, w, h); c.globalAlpha = .74;
    const line = (x, y, a, L, al, d) => { let X = x, Y = y; for (let k = 0; k < L; k++) { const q = 1 - k / L; c.fillStyle = `rgba(222,242,255,${al * q})`; c.fillRect(Math.round(X), Math.round(Y), 1, 1); X += Math.cos(a); Y += Math.sin(a); if (d < 2 && k > 2 && k % (d ? 4 : 5) === 0) { line(X, Y, a + 1.05, (L - k) * .42, al * q * .8, d + 1); line(X, Y, a - 1.05, (L - k) * .42, al * q * .8, d + 1); } } };
    for (let k = 0; k < 74; k++) { const u = r() * 2 * (w + h), t = r() - .5, L = 16 + 40 * r() * r(); if (u < w) line(u, 0, Math.PI / 2 + t, L, .55, 0); else if (u < w * 2) line(u - w, h, -Math.PI / 2 + t, L, .55, 0); else if (u < w * 2 + h) line(0, u - w * 2, t, L, .55, 0); else line(w, u - w * 2 - h, Math.PI + t, L, .55, 0); }
  });
}
function drawChill() {   // Blizzard: a cold haze, banks of driven snow at three distances, streaks of wind and ice creeping in from the edges
  const al = clamp(Math.min(P.chillT, P.chillMax - P.chillT + .3) / .8, 0, 1); if (al <= 0) return; if (!FROST) makeFrost();
  ctx.save(); const t = G.clock, m = FROST.mx; m.globalAlpha = 1; m.clearRect(0, 0, W / 2, H / 2); const mod = (v, m) => ((v % m) + m) % m;
  for (let k = 0; k < 7; k++) {      // drifting fog
    const rx = 230 + (k * 83) % 150, ry = 46 + (k * 37) % 40, x = mod(k * 311 - t * (46 + (k * 29) % 40), W + rx * 2) - rx, y = 120 + (k * 97) % 400 + 14 * Math.sin(t * .5 + k * 2); m.drawImage(FROST.fog, (x - rx) / 2, (y - ry) / 2, rx, ry);
  }
  m.globalAlpha = .95 + .05 * Math.sin(t * 2); m.drawImage(FROST.ice, 0, 0); ctx.globalAlpha = al; ctx.imageSmoothingEnabled = false; ctx.drawImage(FROST.mist, 0, 0, W, H);
  for (let i = 0; i < 380; i++) {      // small, faint and slow far away; large and fast close by. The wind drives all of it to the left
    const d = i < 210 ? 0 : i < 340 ? 1 : 2, v = [150, 260, 430][d] * (.85 + (i % 7) * .05), s = FROST.fl[d], y = mod(i * 211.3 + (i * i * 7) % 173 + t * v, H + 40) - 20, x = mod(i * 613.7 + (i * i) % 379 - t * v * .62 + Math.sin(t * 1.4 + i * 1.7) * [3, 6, 10][d], W + 40) - 20; ctx.globalAlpha = al * [.7, .75, .62][d] * (.65 + .35 * Math.sin(i * 2.4)); ctx.drawImage(s, Math.round(x), Math.round(y));
  }
  ctx.globalAlpha = al; FROST.gust.forEach((q, k) => { const u = mod(t * (1.1 + (k % 4) * .22) + k * .37, 1.6); if (u <= 1.25) ctx.drawImage(q.c, W + 58 - u * (W + 260), 58 - q.d + (k * 113) % 420 + u * 150); });
  ctx.restore();
}
function bar(x, y, w, h, fr, col, back) { ctx.fillStyle = back || 'rgba(0,0,0,.65)'; ctx.fillRect(x - 2, y - 2, w + 4, h + 4); ctx.fillStyle = col; ctx.fillRect(x, y, Math.max(0, w * clamp(fr, 0, 1)), h); }
// WORDS: a text with its dark edge is painted once on a small canvas of its own and kept, because edges round letters are slow. t = the text, font = fnt(size), lw / edge = width and colour of the edge
const WORDS = new Map(), WIDE = new Map();
function wideOf(t, font) { const k = font + t; let w = WIDE.get(k); if (w == null) { if (WIDE.size > 800) WIDE.clear(); ctx.font = font; WIDE.set(k, w = ctx.measureText(t).width); } return w; }
function words(t, x, y, font, col, lw, edge, align) {
  t = String(t); const w = wideOf(t, font); x = Math.round(align === 'center' ? x - w / 2 : align === 'right' ? x - w : x); y = Math.round(y);
  if (PT) { ctx.font = font; ctx.textAlign = 'left'; ctx.lineWidth = lw; ctx.strokeStyle = edge; ctx.strokeText(t, x, y); ctx.fillStyle = col; ctx.fillText(t, x, y); return w; }      // upright on a phone the whole display is drawn larger: there the letters have to be new ones
  if (DH) { col = hueOf(col, DH); edge = hueOf(edge, DH); } const k = font + '|' + col + '|' + lw + edge + '|' + t; let q = WORDS.get(k);
  if (!q) {
    if (WORDS.size > 260) { let n = 90; for (const o of WORDS.keys()) { if (!n--) break; WORDS.delete(o); } }
    const c = document.createElement('canvas'), g = c.getContext('2d'); g.font = font; const m = g.measureText(t), up = Math.ceil(m.actualBoundingBoxAscent || 20) + lw + 1, e = lw + 1; c.width = (Math.ceil(w) + e * 2 + 2) * RS; c.height = (up + Math.ceil(m.actualBoundingBoxDescent || 6) + e) * RS;
    g.scale(RS, RS); g.lineJoin = 'round'; g.font = font; g.lineWidth = lw; g.strokeStyle = edge; g.strokeText(t, e, up); g.fillStyle = col; g.fillText(t, e, up); WORDS.set(k, q = { c, e, up });
  }
  ctx.drawImage(q.c, x - q.e, y - q.up, q.c.width / RS, q.c.height / RS); return w;
}
// RS = how many dots the canvas has for every pixel of the game: 2 on a full HD screen, 3 at most. A computer that cannot keep up gets fewer
let RS = 1, RSMAX = 3, lag = 0;
function fitCanvas() {
  const s = clamp(Math.ceil(cv.clientWidth * (window.devicePixelRatio || 1) / W - .15), 1, Math.min(RSMAX, document.body.classList.contains('touch') ? 2 : 3)); if (s === RS && cv.width === W * s) return;
  RS = s; cv.width = W * s; cv.height = H * s; ctx.setTransform(s, 0, 0, s, 0, 0); ctx.imageSmoothingEnabled = false; WORDS.clear();
}
function text(t, x, y, size, col, align, weight) { words(t, x, y, weight === 'old' ? size + 'px ' + OLDFONT : fnt(size), col || '#e8dfc6', 4, 'rgba(0,0,0,.85)', align); }
const energyText = bx => text((G.dev ? P.powerMax : Math.floor(P.power + .01)) + ' / ' + P.powerMax, bx + 6, 64.5, 11, !canPay(Math.min(P.c.range.energy || 99, spCost('smelee'), spCost('srange'))) ? '#ff9a8a' : '#fff');      // reddish: too little for his cheapest attack
function drawHUD() {
  ICONS.length = 0; drawHUD2(); perkTip();
}
function drawHUD2() {
  if (G.vs) { hudVersus(); drawBanner(); return; }
  if (duo()) { hudDuo(); drawBanner(); return; }
  if (!PT) { hudBody(W, H, W - 164, false); drawBanner(); return; }
  const k = 1.7; ctx.save(); ctx.scale(k, k); ICONK = k; hudBody(W / k, H / k, W / k - 14, true); ICONK = 1; ctx.restore(); drawBanner();   // portrait: the game is shown small, so the HUD is drawn bigger
}
function drawBanner() {
  if (G.banner) {
    const b = G.banner, p = b.t / b.dur, a = p < .15 ? p / .15 : p > .8 ? (1 - p) / .2 : 1; ctx.globalAlpha = a;
    text(b.a, W / 2, 190, b.b ? 56 : 64, '#e8dfc6', 'center', 'italic 900'); if (b.b) text(b.b, W / 2, 232, 30, '#e0a13a', 'center', 'italic 700'); ctx.globalAlpha = 1;
  }
}
function drawBoxes() {   // developer mode, H: what can hit and be hit
  ctx.save(); ctx.lineWidth = 2; const box = (x0, x1, y0, y1, z, c, fill) => { const X = Math.min(x0, x1) - cam.x, w = Math.abs(x1 - x0); ctx.strokeStyle = c; if (fill) { ctx.globalAlpha = .28; ctx.fillStyle = c; ctx.fillRect(X, z - y1, w, y1 - y0); ctx.globalAlpha = 1; } ctx.strokeRect(X, z - y1, w, y1 - y0); };
  box(P.x - P.w / 2, P.x + P.w / 2, P.y, P.y + P.h, P.z, '#5ad1ff');
  for (const e of enemies) if (!e.dead && e.spawnT <= 0) {
    box(e.x - e.w / 2, e.x + e.w / 2, e.y, e.y + e.h, e.z, '#ffd84a');
    if (e.state === 'swing' && e.hb) box(e.x + e.face * e.hb[0], e.x + e.face * e.hb[1], e.hb[2], Math.min(e.hb[3], e.h), e.z, '#ff4a3a', e.swT >= e.sw.windup && e.swT < e.sw.windup + .13);
  }
  for (const q of zones) if (q.delay <= 0) box(q.x - q.hw, q.x + q.hw, q.y0 || 0, q.y1 || 88, q.z, '#7dff6a', true);
  for (const q of shots) box(q.x - 6, q.x + 6, q.y - 5, q.y + 5, q.z, '#7dff6a'); for (const q of eshots) box(q.x - 6, q.x + 6, q.y - 5, q.y + 5, q.z, '#ff4a3a'); ctx.restore();
}
// ---- TWO PLAYERS: player 1 on the left, player 2 the same thing mirrored on the right, the stage and the boss in the middle
const PCOL = ['#ffd24a', '#5ad1ff', '#ff6a5a'], PRGB = ['255,210,74', '90,209,255', '255,106,90'];
function padRing(q) { if (G.vs && q.hidden) return; if (!q.out && !(q.hidden && Math.floor(G.clock * 6) % 2)) pxRing(q.x - cam.x, q.z, 27, 8, 2, PRGB[q.i], .6); }
function nameTag(q) {
  if (q.out || G.vs && (q.hidden || G.vs.meet && q.ctl && q.ctl.dev === 'bot') || G.vs && G.vs.meet && players.length < 3) return; const who = q.ctl && q.ctl.dev === 'bot' ? 'CPU' : q.ctl && q.ctl.me ? 'YOU' : 'P' + (q.i + 1); const x = Math.round(q.x - cam.x), y = Math.round(q.z - q.y - (q.state === 'down' ? 46 + Math.min(q.h - 28, q.y) : q.h + (q.perks.has('flameA') ? 34 : 18))); ctx.save(); words(who, x, y, fnt(13), PCOL[q.i], 4, 'rgba(8,5,10,.9)', 'center'); ctx.fillStyle = PCOL[q.i];
  for (const [g, c] of [[2, 'rgba(8,5,10,.9)'], [0, PCOL[q.i]]]) { ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(x - 5 - g, y + 4 - g / 2); ctx.lineTo(x + 5 + g, y + 4 - g / 2); ctx.lineTo(x, y + 10 + g); ctx.fill(); } ctx.restore();
}
const buffName = () => ({ john: 'Sword flurry', jaggy: 'Werewolf', jerome: 'Holy army', juno: 'Vanished', jacques: 'Cursed Anchor', jackson: P.skin ? 'Demon horse' : 'On horseback' }[P.id] || 'Golden Gun');
function hudSide(W, H, pt) {      // pt = an upright phone (online): no room between the two, so what goes beside the bars goes under them
  const R_ = P.i === 1, c1 = PCOL[P.i], bx = R_ ? W - 298 : 86, bw = 212, fx0 = R_ ? W - 76 : 12, tx = pt ? R_ ? W - 14 : 14 : R_ ? bx - 8 : bx + bw + 8, ty = pt ? 112 : 64, al = R_ ? 'right' : 'left', ex = R_ ? W - 14 : 14, nx = R_ ? bx + bw : bx, jn = P.id === 'jones', fr = P.hp / P.maxHp;
  ctx.fillStyle = 'rgba(0,0,0,.65)'; ctx.fillRect(fx0, 8, 64, 64); ctx.fillStyle = P.out ? '#3a333c' : P.flash > 0 ? '#ff5a4a' : c1; ctx.fillRect(fx0 + 2, 10, 60, 60);
  drawSpr('portraits', hurtFace(), FACES.indexOf(faceOf()), fx0 + 32, 40, false, P.out ? { tint: 'rgba(20,14,24,.78)' } : P.flash > 0 ? { tint: 'rgba(220,30,30,.45)' } : P.state === 'down' ? { tint: 'rgba(20,10,20,.55)' } : undefined);
  text('P' + (P.i + 1) + '  ' + P.c.name, nx, 22, 16, P.out ? '#8c7f66' : c1, al); bar(bx, 28, bw, 16, fr, fr < .3 ? '#d4202f' : '#b8283a');
  if (P.out) { text('DOWN', bx + bw / 2, 41, 13, '#ff6a5a', 'center'); text(R && R.boss ? 'Back once the boss is beaten' : 'Can be revived after this wave', nx, 64, 13, '#c9bda0', al); return; }
  text(Math.ceil(P.hp) + ' / ' + Math.ceil(P.maxHp), bx + 6, 41, 12, '#fff'); if (jn) spellBar(bx, 54, bw, 12); else { bar(bx, 54, bw, 12, G.dev ? 1 : P.power / P.powerMax, P.ready ? (Math.floor(G.clock * 6) % 2 ? '#ffe27a' : '#e0a13a') : '#3a7bd5'); ultNotch(bx, 54, bw, 12); lackBar(bx, 54, bw, 12); } energyText(bx);
  if (jn) { text(spellText(), tx, ty, 13, '#ffe27a', al); [[P.buff, P.buffMax, '#7ab8ff', 'Spell sword'], [P.chillT, P.chillMax, '#a8e0ff', 'Blizzard'], [P.leafT, P.leafMax, '#8fdc5a', 'Nature shield']].filter(q => q[0] > 0).forEach((q, i) => { bar(bx, 71 + i * 10, bw, 5, q[0] / q[1], q[2]); text(q[3], tx, ty + 15 + i * 13, 13, q[2], al); }); }
  else { if (P.buff > 0) bar(bx, 70, bw, 5, P.buff / P.buffMax, '#e0a13a'); if (P.ready && !(P.id === 'jerome' && P.buff > 0)) text('ULTIMATE READY' + keyTag('special'), tx, ty, 13, '#ffe27a', al); else if (P.buff > 0) text(buffName(), tx, ty, 13, '#e0a13a', al); }
  if (P.id === 'jaggy') { const cd = !G.dev && P.cmdCd > 0; text(cd ? 'Command ' + P.cmdCd.toFixed(1) + 's' : 'Command READY' + keyTag('range'), ex, 94, 13, cd ? '#8c7f66' : '#ffd24a', al); }
  else if (P.id === 'jracula') { const q = thirst(); text('Bloodthirst ' + Math.round(q * 100) + '%', ex, 94, 13, q > .66 ? '#ff4a5c' : q > .33 ? '#e88a7a' : '#a3967c', al); bar(R_ ? W - 196 : 136, 86, 60, 6, q, '#d01f3c'); }
  else if (P.c.ammo > 0) { const inf = G.dev || (P.id === 'jane' && P.buff > 0); text((P.id === 'juno' ? 'Shuriken ' : P.id === 'john' ? 'Bolts ' : 'Bullets ') + (inf ? '\u221E' : P.ammo + ' / ' + P.ammoMax), ex, 94, 13, !inf && P.ammo === 0 ? '#ff6a5a' : '#e8dfc6', al); }
  if (!pt || devNow() !== 'far') drawMoves(H, R_, W);
}
const devLine = () => 'DEV MODE  \u00B7  P: skip wave  \u00B7  B: boss at half health  \u00B7  U: one-hit kills ' + (G.oneHit ? 'on' : 'off') + '  \u00B7  H: hit boxes  \u00B7  F2: write a note  \u00B7  N: next encounter ' + (G.devMeet || 'random');
function hudDuo() {
  const k = PT ? 1.5 : 1, w = W / k, y0 = PT ? 100 : 0; ctx.save(); ctx.scale(k, k); ICONK = k; each(() => hudSide(w, H / k, PT)); ICONK = 1; const bs = enemies.find(e => e.boss && !e.dead), left = G.state === 'fight' && R ? (R.quota - R.spawned) + enemies.filter(e => !e.dead && !e.isBat && !e.boss).length : 0;
  if (bs) bossBars(bs, 300, (w - 300) / 2, 30 + y0, 'duo');
  else { text(G.meet ? 'The Road' : 'Stage ' + (G.depth + 1) + (R && R.boss ? '  \u00B7  ' + (lastStage() ? 'Final boss' : 'Boss') : '  \u00B7  Wave ' + Math.min(3, round + 1) + '/3') + (G.diff !== 'normal' ? '  \u00B7  ' + DF().name : ''), w / 2, 22 + y0, 15, '#e8dfc6', 'center'); if (G.state === 'fight' && !(R && R.boss)) text('Frighters left ' + left, w / 2, 42 + y0, 13, '#c9bda0', 'center'); } ctx.restore();
  if (G.dev) text(devLine(), W / 2, H - 58, 13, '#ff6a5a', 'center');
  if (G.state === 'advance' && Math.floor(G.clock * 2.5) % 2) text('GO  >>>', W - 40, H / 2 - 30, 40, '#e0a13a', 'right');
}
function bossBars(bs, bw, x, y, up) { bossBar(bs, bw, x, y); const m = enemies.find(e => e.d.minor && !e.dead); if (m && m !== bs) { const w = Math.round(bw * .58), mid = up === 'duo', X = mid ? x + (bw - w) / 2 : x + bw - w, Y = y + (mid ? 54 : up ? -36 : 33); text(m.d.title, X + w / 2, Y - 6, 13, '#e8c9a0', 'center'); bar(X, Y, w, 9, m.hp / m.maxHp, '#b0702a'); } }
function bossBar(bs, bw, x, y) { const sl = swarmLeft(bs), q2 = bs.d.phase2; text(sl ? 'Kill the bats!  ' + sl + ' left' : bs.d.title, x + bw / 2, y - 7, 15, bs.p2 ? `rgb(${q2.aura})` : '#e8dfc6', 'center'); bar(x, y, bw, 12, bs.hp / bs.maxHp, bs.p2 ? '#d02a3a' : '#7a1fa8'); if (q2 && !bs.p2) { ctx.fillStyle = 'rgba(255,255,255,.55)'; ctx.fillRect(Math.round(x + bw * q2.at) - 1, y, 2, 12); } }      // the notch marks where phase 2 starts
function hudBody(W, H, rx, pt) {
  const bx = 86, bw_ = 212, jn = P.id === 'jones', fr = P.hp / P.maxHp;      // face on the left, name and bars beside it
  ctx.fillStyle = 'rgba(0,0,0,.65)'; ctx.fillRect(12, 8, 64, 64); ctx.fillStyle = P.flash > 0 ? '#ff5a4a' : P.buff > 0 ? '#e0a13a' : '#8a7a5c'; ctx.fillRect(14, 10, 60, 60);
  drawSpr('portraits', hurtFace(), FACES.indexOf(faceOf()), 44, 40, false, P.flash > 0 ? { tint: 'rgba(220,30,30,.45)' } : P.state === 'down' ? { tint: 'rgba(20,10,20,.55)' } : undefined);
  text(P.c.name, bx, 22, 16, '#e8dfc6'); bar(bx, 28, bw_, 16, fr, fr < .3 ? '#d4202f' : '#b8283a'); text(Math.ceil(P.hp) + ' / ' + Math.ceil(P.maxHp), bx + 6, 41, 12, '#fff');
  const pr = G.dev ? 1 : P.power / P.powerMax; if (jn) spellBar(bx, 54, bw_, 12); else { bar(bx, 54, bw_, 12, pr, P.ready ? (Math.floor(G.clock * 6) % 2 ? '#ffe27a' : '#e0a13a') : '#3a7bd5'); ultNotch(bx, 54, bw_, 12); lackBar(bx, 54, bw_, 12); } energyText(bx);
  if (jn) { text(spellText(), bx + bw_ + 8, 64, 13, '#ffe27a'); [[P.buff, P.buffMax, '#7ab8ff', 'Spell sword'], [P.chillT, P.chillMax, '#a8e0ff', 'Blizzard'], [P.leafT, P.leafMax, '#8fdc5a', 'Nature shield']].filter(q => q[0] > 0).forEach((q, i) => { bar(bx, 71 + i * 10, bw_, 5, q[0] / q[1], q[2]); text(q[3], bx + bw_ + 8, 79 + i * 13, 13, q[2]); }); }
  else { if (P.buff > 0) bar(bx, 70, bw_, 5, P.buff / P.buffMax, '#e0a13a'); if (P.ready && !(P.id === 'jerome' && P.buff > 0)) text('ULTIMATE READY' + keyTag('special'), bx + bw_ + 8, 64, 13, '#ffe27a'); else if (P.buff > 0) text(buffName(), bx + bw_ + 8, 64, 13, '#e0a13a'); }
  if (P.id === 'jaggy') { const cd = !G.dev && P.cmdCd > 0; text(cd ? 'Command ' + P.cmdCd.toFixed(1) + 's' : 'Command READY' + keyTag('range'), 14, 92, 13, cd ? '#8c7f66' : '#ffd24a'); }
  else if (P.id === 'jracula') { const q = thirst(); text('Bloodthirst ' + Math.round(q * 100) + '%', 14, 92, 13, q > .66 ? '#ff4a5c' : q > .33 ? '#e88a7a' : '#a3967c'); bar(122, 84, 60, 6, q, '#d01f3c'); }
  else if (P.c.ammo > 0) { const inf = G.dev || (P.id === 'jane' && P.buff > 0); text((P.id === 'juno' ? 'Shuriken ' : P.id === 'john' ? 'Bolts ' : 'Bullets ') + (inf ? '\u221E' : P.ammo + ' / ' + P.ammoMax), 14, 92, 13, !inf && P.ammo === 0 ? '#ff6a5a' : '#e8dfc6'); }
  drawMoves(H - (pt && enemies.some(e => e.boss && !e.dead) ? enemies.some(e => e.d.minor && !e.dead) ? 72 : 36 : 0));
  if (G.test) text((devNow() === 'key' && !G.test.les ? 'T: practice menu' : '') + (G.dev ? '  \u00B7  DEV MODE' : ''), W - 18, H - 14, 13, '#7ad0ff', 'right');
  if (G.dev && !G.test) text(devLine(), W - 18, H - 14, 13, '#ff6a5a', 'right');
  const left = G.state === 'fight' && R ? (R.quota - R.spawned) + enemies.filter(e => !e.dead && !e.isBat && !e.boss).length : 0;
  text(G.test ? G.test.les ? 'TUTORIAL' : 'PRACTICE' : G.meet ? 'The Road' : 'Stage ' + (G.depth + 1) + (R && R.boss || G.state === 'entrance' ? '  ·  ' + (lastStage() ? 'Final boss' : 'Boss') : '  ·  Wave ' + Math.min(3, round + 1) + '/3') + (G.diff !== 'normal' && !G.test ? '  ·  ' + DF().name : ''), G.test && !G.test.les && !PT ? rx - 58 : rx, 22, 15, G.test ? '#7ad0ff' : '#e8dfc6', 'right');
  if (G.state === 'fight' && !G.test && !(R && R.boss)) text('Frighters left ' + left, rx, 42, 13, '#c9bda0', 'right'); if (!G.test) text('Kills ' + stats.kills, rx, 60, 13, '#c9bda0', 'right');
  const bs = enemies.find(e => e.boss && !e.dead);
  if (bs) { const bw = pt ? W - 40 : 340; bossBars(bs, bw, (W - bw) / 2, pt ? H - 40 : 30, pt); }
  if (G.state === 'advance' && Math.floor(G.clock * 2.5) % 2) text('GO  >>>', W - 40, H / 2 - 30, 40, '#e0a13a', 'right');
}
const FLOOR_FX = new Set(['scorch', 'cracks', 'crackhit', 'ring', 'staticfield', 'staticfield_v']), DEPTH_FX = new Set(['gaspuff', 'flame', 'skybolt', 'hurl', 'shard', 'dust', 'debris', 'puff', 'poof', 'cloud', 'redpoof', 'shade', 'starstuck', 'shaft', 'dropped', 'dropscythe', 'joltstrike', 'joltstrike_v', 'joltburst', 'joltburst_v', 'flaskfx', 'dropbone', 'rag', 'splash']);      // whoever stands nearer to the camera than a rock or dust cloud is drawn in front of it
// ---- THE TITLE: John at a campfire in the middle of a dark forest, and he is not alone. A small picture (art/camp, 480 x 270) shown at twice its size
const EYES = [      // whoever is out there: [x, y, how far apart, red?, when they open, how long one round is]. They face the man at the fire. Every place is a gap between the trees: tools/r3d/camp.py knows where those are
  [70, 168, 3, 1, 0, 11], [121, 114, 2, 0, 5, 13], [164, 103, 3, 1, 2, 14], [203, 110, 2, 0, 0, 12], [255, 172, 3, 1, 7, 15]
];
function drawCamp() {
  const t = bgT, P2 = (n, an, i, x, y) => { const q = SP[n]; ART.blit(ctx, q.a, q.anims[an].f, i, (x - q.ax) * 2, (y - q.ay) * 2, 2, 2); }, dot = (x, y, w, h, c) => { ctx.fillStyle = c; ctx.fillRect(x * 2, y * 2, w * 2, h * 2); }, R1 = v => Math.abs(Math.sin(v * 78.233) * 43758.5453) % 1, fl = 1 + .05 * Math.sin(t * 9.1) + .04 * Math.sin(t * 15.7 + 1) + .03 * Math.sin(t * 23.3);
  ctx.fillStyle = '#05070f'; ctx.fillRect(0, 0, W, H); if (!ART.ready(['camp'])) return; P2('campback', 'fx', 0, 0, 0);
  for (const [i, [x, y, g, red, at, len]] of EYES.entries()) {      // they open, stare, blink now and then, look about, and close again
    const u = (t + at + 2) % len, on = clamp(u / .5, 0, 1) * clamp((len * .74 - u) / .4, 0, 1), k = Math.floor((t + at) / len), bl = (t * .31 + i * .37) % 1; if (on <= 0 || bl < .028 || bl > .05 && bl < .066 && i % 2) continue; const X = x + Math.round((R1(i + k * 7.1) - .5) * 2), Y = y + Math.round((R1(i * 3 + k) - .5) * 4), d = X < 160 ? 1 : 0, C = red ? '255,48,36' : '255,206,50';
    ctx.globalAlpha = on; glow(X * 2 + 1, Y * 2, 26 + 3 * Math.sin(t * 2 + i), C, .22); for (const s_ of [-1, 1]) { const a = X + s_ * g + (s_ > 0 ? 0 : -2); dot(a + (s_ < 0 ? 0 : 1), Y - 1, 2, 1, `rgba(${C},.7)`); dot(a, Y, 3, 1, `rgb(${C})`); dot(a + (s_ < 0 ? 1 : 0), Y + 1, 2, 1, `rgba(${C},.8)`); dot(a + (d ? 2 : 0), Y, 1, 1, red ? '#ffd8c0' : '#fffbe0'); } ctx.globalAlpha = 1;
  }
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(392, 380, 330 * fl, 210 * fl, '255,104,32', .17 * fl); lightPool(392, 432, 420 * fl, 96 * fl, '255,130,50', .20 * fl); ctx.restore();
  const T = t % 27, J = SP.campjohn.anims, row = T < 15 ? 'sit' : T < 18.4 ? 'look' : 'warm', f = row === 'look' ? Math.min(7, Math.floor([0, .16, .32, .5, 1.3, 2.4, 2.9, 3.15].filter(q => q <= T - 15).length - 1)) : Math.floor(t * J[row].fps) % J[row].frames; P2('campjohn', row, f, 128, 210);
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(300, 340, 90, 90, '255,120,40', .10 * fl * fl); ctx.restore(); P2('campfire', 'fx', Math.floor(t * 13) % 12, 196, 215); P2('campfront', 'fx', 0, 0, 0);
  for (let k = 0; k < 16; k++) { const L = 3.2 + 2 * R1(k), u = ((t + k * 1.7) % L) / L, n = Math.floor((t + k * 1.7) / L), x = 196 + (R1(k + n * 3.3) - .5) * 26 + 16 * u * Math.sin(u * 5 + k) + 10 * u, y = 190 - 150 * u * (.6 + .4 * R1(k * 2 + n)); dot(Math.round(x), Math.round(y), 1, 1, `rgba(${u < .4 ? '255,214,110' : '255,126,40'},${.95 * (1 - u)})`); }
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(392, 400, 150 * fl, 130 * fl, '255,150,60', .13 * fl); ctx.restore(); ctx.drawImage(vig, 0, 0);
}
// ---- THE PAUSE: the picture stands still and moves in on the fighter, a little to the left of the middle, where the menu leaves room. Only he goes on breathing. The canvas itself is enlarged (CSS), so the dots stay dots
const PV = { on: false, u: 0, q: null };
function pauseView(v) { PV.on = v && ['intro', 'fight', 'advance'].includes(G.state) && players.length > 0 && !PT; PV.u = 0; PV.q = NET.play ? players[NET.me] : players.find(q => !q.out) || players[0]; if (!PV.on) cv.style.transform = ''; }
function renderPaused() {      // the picture moves in on the fighter, who stays exactly as he was
  const q = PV.q, k = PV.u * PV.u * (3 - 2 * PV.u), x0 = cam.x, sh = cam.shake, mr = Math.random, Z = 1 + .5 * k, y = H * .57 - 1.5 * (q.z - q.y - q.h * .5); let n = 7; cam.shake = 0; cam.x = Math.round(x0 + (q.x - W * .19 - x0) * k); Math.random = () => (n = n * 16807 % 2147483647) / 2147483647;      // (the same lots in every picture, or whatever flickers would go on flickering)
  const S_ = [...players, ...enemies].map(o => [o, o.flash, o.inv]); for (const [o] of S_) { o.flash = 0; o.inv = 0; }      // (nobody stays white, or gone, because he was hit in that very moment)
  try { renderGame(); } finally { cam.x = x0; cam.shake = sh; Math.random = mr; for (const [o, f, i] of S_) { o.flash = f; o.inv = i; } }
  cv.style.transformOrigin = '0 0'; cv.style.transform = `translate(0, ${(clamp(y, -.5 * H, 0) * k / H * 100).toFixed(3)}%) scale(${Z.toFixed(4)})`;
}
function render() { if (G.state === 'title') drawCamp(); else if (G.state === 'map') drawMap(); else if (G.paused && PV.on) renderPaused(); else renderGame(); }
function renderGame() {
  const shx = cam.shake > 0 ? Math.round(rnd(-cam.shake, cam.shake) * .5) : 0, shy = cam.shake > 0 ? Math.round(rnd(-cam.shake, cam.shake) * .5) : 0; ctx.save();
  if (shx || shy) {      // the edge that the shake uncovers gets the scenery as it stands without the shake. (Never copy the canvas onto itself for this: that costs more than all the rest of the picture)
    ctx.save(); ctx.beginPath(); if (shx) ctx.rect(shx > 0 ? 0 : W + shx, 0, Math.abs(shx), H); if (shy) ctx.rect(0, shy > 0 ? 0 : H + shy, W, Math.abs(shy)); ctx.clip(); drawBG(); ctx.restore(); ctx.translate(shx, shy);
  }
  drawBG(); const still = G.paused && PV.on;
  if (G.state !== 'title') {
    const items = [], mine = (z, f) => { const q = P; items.push({ z, f: duo() ? () => as(q, f) : f }); };      // mine = something that belongs to the player it is drawn for
    drawHazardFloor(); if (P) { if (duo() && G.state !== 'entrance' && !(G.vs && G.vs.meet && players.length < 3)) players.forEach(padRing); each(() => withHue(firePal(P), () => { drawEmbers(); aoes.forEach(a => { if (a.kind === 'chant') chantFloor(a); else if (a.kind === 'jstrike') strikeMark(a); }); })); }
    hazards.forEach(h => { if (h.kind === 'acid' || h.kind === 'wine' || h.kind === 'embers') return; if (h.kind === 'beam') { items.push({ z: h.z - 3, f: () => drawBeam(h, false) }); items.push({ z: h.z + h.r * .42, f: () => drawBeam(h, true) }); } else if (h.kind === 'wave') { for (let i = 0; i < WV.lanes; i++) items.push({ z: waveZ(i), f: () => drawWaveSlice(h, i) }); items.push({ z: 1e9, f: () => drawWaveText(h) }); } else items.push({ z: h.kind === 'ray' ? h.z + 3 : h.z + 1, f: () => drawHazard(h) }); });
    if (P) each(() => { mine(P.z + (P.act && P.act.type === 'dashatk' ? 14 : 0), G.vs ? vsDraw : playerDraw); if (P.kn) mine(P.kn.z, () => withHue(palOf(P), kunaiDraw)); if (P.root) mine(P.root.z + 1, rootDraw); if (P.webT > 0 && !P.out) mine(P.z + 1, () => drawSpr('websnare', 'fx', 0, P.x - cam.x, P.z - P.y + 3, false, { alpha: clamp(P.webT / .2, 0, 1) })); });
    if (!G.vs) enemies.forEach(e => items.push({ z: e.state === 'latch' && (e.tgt || P) ? (e.tgt || P).z + 1 : e.z, f: () => enemyDraw(e) }));
    if (G.test && G.test.les) lessonItems(items);
    monItems(items); if (G.meet && G.meet.act && (G.state === 'meet' || G.state === 'reward')) { const a = G.meet.act; items.push({ z: a.z, f: () => meetActDraw(a) }); } each(() => { if (P.hj) helperItems(mine); if (P.fh) friendHandItems(mine); });
    enemies.forEach(e => { if (e.type === 'witch' && !e.dead && e.state === 'mon') items.push({ z: e.z + .5, f: () => pourDraw(e) }); });
    enemies.forEach(e => { if (e.lz && e.lz.st === 'burn' && !e.dead) items.push({ z: Math.max(e.lz.z, e.z + 1), f: () => drawGaze(e) }); });
    enemies.forEach(e => { if (e.state === 'reach' && e.rc && !e.dead) items.push({ z: e.rc.got ? Math.max(e.z, e.rc.got.z) + .8 : e.z + .5, f: () => reachDraw(e) }); });
    eshots.forEach(s => items.push({ z: s.z, f: () => eshotDraw(s) }));
    fx.forEach(f => { if (DEPTH_FX.has(f.kind) || f.deep) items.push({ z: f.deep ? (f.who || f).z - 1 : f.z + 1, f: () => drawFx(f) }); else if (FLOOR_FX.has(f.kind)) drawFx(f); });
    drops.forEach(d => items.push({ z: d.z, f: () => dropDraw(d) }));
    if (P) each(() => {
      dogs.forEach(d => mine(d.z, () => dogDraw(d))); const hu = palOf(P); shots.forEach(s => mine(s.z, () => withHue(hu, () => shotDraw(s)))); aoes.forEach(a => { if (a.kind === 'lava' && a.t >= a.wait) for (let i = 0; i < WV.lanes; i++) items.push({ z: waveZ(i), f: () => withHue(hu, () => lavaSlice(a, i)) }); }); aoes.forEach(a => mine(a.kind === 'zap' ? a.oz - .5 : P.z + 2, () => withHue(hu, () => aoeDraw(a)))); allies.forEach(a => mine(a.z + 1, () => allyDraw(a))); angels.forEach(a => mine(a.z + 1, () => withHue(hu, () => angelDraw(a))));
      vbats.forEach(b => mine((b.st === 'latch' ? b.e.z : b.z) + 1.5, () => vbatDraw(b))); if (P.act && P.act.prey && P.act.mv === 'drain') mine(P.z + 1, tetherDraw); if (P.act && P.id === 'jackson') ropeItems(mine); if (P.dec) mine(P.dec.z, decoyDraw); phantoms.forEach(p => mine(p.z + 1, () => phantomDraw(p))); if (P.act && P.act.mv === 'anchorswing') swingItems(mine); if (P.krk) krakenItems(mine); if (P.anc) ancItems(mine); if (P.fanc && !P.out) ancItems(mine, P.fanc); if (P.act && P.act.shake && !P.act.fired) mine(P.z + .5, () => { const u = clamp(P.act.t / P.act.shake, 0, 1), [bx, by] = ancBack(), b = .8 + .2 * Math.sin(P.act.t * 60); ctx.save(); ctx.globalCompositeOperation = 'lighter'; lightPool(bx - P.face * 8 - cam.x, P.z - by, 14 + 34 * u, 14 + 34 * u, ancC(), .8 * u * b); lightPool(bx - P.face * 8 - cam.x, P.z - by, 8 + 14 * u, 8 + 14 * u, '255,255,255', .5 * u * b); ctx.restore(); });
    });
    if (SC && G.state === 'entrance') sceneItems(items); items.sort((a, b) => a.z - b.z); items.forEach(i => i.f()); drawRopes(); if (P) each(motesDraw); fx.forEach(f => { if (!DEPTH_FX.has(f.kind) && !f.deep && !FLOOR_FX.has(f.kind)) drawFx(f); }); if (duo() && G.state !== 'entrance') players.forEach(nameTag); if (P) each(aimGuide); if (G.dev && G.boxes && P) each(drawBoxes);
    if (window.BGFX) window.BGFX.front(ctx, stageIdx, cam, bgT);   // light particles in front of the action (sand, leaves, embers)
    drawRain(); drawDark();
  }
  ctx.restore();
  if (!still) { if (G.test && G.test.les) ctx.globalAlpha = .25; ctx.drawImage(vig, 0, 0); ctx.globalAlpha = 1; }      // (hardly any dark corners on the sunny road)
  if (P && G.state !== 'title') { const q = players.find(o => o.chillT > 0); if (q) as(q, drawChill); }
  if (S().id === 'hell') { ctx.fillStyle = `rgba(255,70,0,${.04 + .03 * Math.sin(G.clock * 1.6)})`; ctx.fillRect(0, 0, W, H); }
  if (G.white > 0) { ctx.fillStyle = `rgba(255,236,230,${clamp(G.white * 1.9, 0, 1)})`; ctx.fillRect(0, 0, W, H); }
  if (G.flash > 0) { ctx.fillStyle = `rgba(200,20,20,${G.flash * .5})`; ctx.fillRect(0, 0, W, H); }
  if (G.state === 'entrance' && SC) {
    if (SC.dark > 0) { ctx.fillStyle = `rgba(6,2,10,${SC.dark * .55})`; ctx.fillRect(0, 0, W, H); } if (SC.red > 0) { ctx.fillStyle = `rgba(190,10,20,${.34 * SC.red})`; ctx.fillRect(0, 0, W, H); }
    const h = Math.round(54 * Math.min(1, G.t / .5) * (SC.t < 0 ? 1 : clamp((SC.E.end - SC.t) / .4, 0, 1))); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, h); ctx.fillRect(0, H - h, W, h); drawBanner(); drawSay();
  }
  else if (G.state === 'meet') { drawBanner(); drawSay(); ctx.fillStyle = `rgba(0,0,0,${G.meet ? G.meet.dark : 1})`; ctx.fillRect(0, 0, W, H); }
  else if (G.state !== 'title' && P && !still) drawHUD();
  const fa = G.state === 'stagecard' ? Math.min(1, G.t) : (G.fadeA || 0);
  if (fa > 0) { ctx.fillStyle = `rgba(0,0,0,${Math.min(1, fa)})`; ctx.fillRect(0, 0, W, H); }
  if (G.state === 'stagecard' && G.t >= 1) {
    const ta = clamp((G.t - 1.2) / .6, 0, 1) * clamp((3.8 - G.t) / .5, 0, 1), st = B.stages[G.cardSet ? stageIdx : G.nextStage]; ctx.globalAlpha = ta;
    text('STAGE ' + (G.depth + 1), W / 2, H / 2 - 52, 30, '#e0a13a', 'center', 'italic 700');
    text(st.name, W / 2, H / 2 + 20, 76, '#e8dfc6', 'center', 'italic 900');
    ctx.fillStyle = 'rgba(160,30,45,.9)'; ctx.fillRect(W / 2 - 150, H / 2 + 42, 300, 3);
    text(st.sub, W / 2, H / 2 + 82, 24, '#a99d84', 'center', 'italic 600'); ctx.globalAlpha = 1;
  }
  if (G.paused && !still) { ctx.fillStyle = 'rgba(0,0,0,.55)'; ctx.fillRect(0, 0, W, H); } drawNet();
}

// ------------------------------------------------------------ UI + loop
function toggleMute() { store.set('mute', AU.toggleMute() ? 'on' : 'off'); refreshOpts(); }
// the small signs on the buttons, dot by dot like everything else
const SIGNS = {
  pause: ['##..##', '##..##', '##..##', '##..##', '##..##', '##..##', '##..##', '##..##'],
  sound: ['....#.....', '...##...#.', '..###.#..#', '#####..#.#', '#####..#.#', '#####..#.#', '..###.#..#', '...##...#.', '....#.....'],
  mute: ['....#......', '...##......', '..###.#...#', '#####..#.#.', '#####...#..', '#####..#.#.', '..###.#...#', '...##......', '....#......'],
  full: ['####..####', '#........#', '#........#', '#........#', '..........', '..........', '#........#', '#........#', '#........#', '####..####'],
  flask: ['..####..', '...##...', '...##...', '..#..#..', '.#....#.', '.######.', '########', '########', '.######.'],
  left: ['...#', '..##', '.###', '####', '.###', '..##', '...#'], right: ['#...', '##..', '###.', '####', '###.', '##..', '#...']
};
function icon(id, k) {
  const el = $(id), g = SIGNS[k]; if (el.dataset.sign === k) return; el.dataset.sign = k;
  el.innerHTML = `<svg viewBox="0 0 ${g[0].length} ${g.length}" style="height:${g.length / 11}em" shape-rendering="crispEdges" fill="currentColor"><path d="${g.map((r, y) => [...r].map((c, x) => c === '#' ? `M${x} ${y}h1v1h-1z` : '').join('')).join('')}"/></svg>`;
}
let menuArm = false;
// The pause menu and the main-menu Options screen share the same settings; 'pm' and 'op' are the element-id prefixes of the two copies.
const OPTSETS = ['pm', 'op'];
function refreshOpts() {
  for (const x of OPTSETS) {
    for (const [n, k] of [['Sfx', 'sfx'], ['Music', 'music']]) { const v = Math.round(AU.vol(k) * 100), el = $(x + n); el.value = v; el.style.setProperty('--v', v + '%'); $(x + n + 'V').textContent = AU.sfxOn || AU.musicOn ? v ? v + '%' : 'Off' : 'Muted'; }
  }
  $('pmDev').classList.toggle('hidden', !G.dev || !!G.vs || !!G.test || NET.play); $('pmMeet').classList.toggle('hidden', $('pmDev').classList.contains('hidden')); $('pmMeet').textContent = 'Next encounter: ' + (G.devMeet || 'random'); $('pmTest').classList.toggle('hidden', !G.test || !!G.test.les); $('pmLesson').classList.toggle('hidden', !G.test || !G.test.les); $('opSave').classList.toggle('hidden', !G.dev || !B.unlocks.on); icon('btnMute', AU.muted ? 'mute' : 'sound');
}
function refreshPause() { $('pmTitle').textContent = 'Paused'; refreshOpts(); $('pmMenu').textContent = NET.play ? 'Leave the game' : 'Main menu'; menuArm = false; }
function setPaused(v, far) {      // far = the other player did it, at his computer
  if (v && (G.state === 'title' || G.state === 'over')) return; if (NET.play && !far && v !== G.paused) NBNet.send({ t: 'pause', v });
  G.paused = v; pauseView(v); $('pause').classList.toggle('hidden', !v); if (G.test && G.test.les) $('lesson').classList.toggle('hidden', v); $('pause').classList.toggle('solid', !!v && ['map', 'meet', 'reward'].includes(G.state)); if (v) refreshPause(); else { const m = menuRoot(), b = m && ['map', 'meet', 'reward'].includes(m.id) && device !== 'touch' && menuItems(m)[0]; if (b) setTimeout(() => b.focus({ preventScroll: true }), 30); } if (v && far) $('pmTitle').textContent = 'Player ' + (2 - NET.me) + ' has paused the game';
}
function togglePause() { setPaused(!G.paused); }
// ---- THE MAIN MENU: who plays (alone, two here, two online) > what (campaign or versus) > its settings > the fighters
const MENU = { who: 'solo' }, WHO = { solo: 'Singleplayer', duo: 'Local Multiplayer', net: 'Online Multiplayer' }, SCREENS = ['title', 'multi', 'quit', 'mode', 'online', 'select', 'options', 'coop', 'versus', 'book', 'wipe'];
function hideScreens() { document.body.classList.remove('attitle'); [...SCREENS, 'finish', 'vsend'].forEach(i => $(i).classList.add('hidden')); G.screen = null; }
function openMode(who) { AU.resume(); MENU.who = who; MENU.at = null; VSM.on = false; CP.on = false; CP.picks = []; VSM.picks = []; showLocks(); showScreen('mode'); }
function openCamp() { VSM.on = false; CP.picks = []; if (MENU.who === 'duo') { openCoop(); return; } CP.on = false; openSelect(); }
function openSelect() { showLocks(); showScreen('select'); drawPicks(); }
function pickDiff(d) { if (!B.difficulty[d]) d = 'normal'; G.diff = d; if (!NET.on || NET.host) store.set('diff', d); netShare(); document.querySelectorAll('.diffs .btn[data-d]').forEach(b => { const on = b.dataset.d === d; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); document.querySelectorAll('.difftxt').forEach(q => { q.textContent = B.difficulty[d].desc; }); }
function showScreen(name) {
  if (name === 'select') { drawVsTop(); $('diffBox').classList.toggle('hidden', VSM.on); $('diffBox').classList.toggle('far', NET.on && !NET.host); $('tSelRnd').classList.toggle('hidden', !VSM.on); }
  G.screen = name; SCREENS.forEach(i => $(i).classList.toggle('hidden', i !== name)); if (name === 'select' || name === 'options') pickDiff(G.diff); document.body.classList.toggle('attitle', G.state === 'title'); if (G.state === 'title') AU.music('menu', false);
  if (name === 'mode') { $('mdTitle').textContent = WHO[MENU.who]; $('mdNote').textContent = MENU.who === 'net' ? 'You are connected. Choose what to play.' : ''; } if (name === 'online') drawOnline(); if (name === 'coop') drawCoop(); if (name === 'versus') drawVs(); if (name === 'options') { refreshOpts(); codeMsg(''); } if (name === 'title') $('tSave').classList.toggle('hidden', SAVE.ok); netShare();
  setTimeout(() => { if (G.screen !== name) return; const b = { title: { solo: 'tPlay', duo: 'tMulti', net: 'tMulti', book: 'tBook' }[MENU.at || MENU.who], multi: MENU.who === 'net' ? 'tNet' : 'tDuo', quit: 'qtBack', mode: VSM.last ? 'mdVs' : 'mdCamp', online: 'olHost', options: 'opBack', wipe: 'wpNo', coop: coopReady() ? 'cpGo' : 'cpM_' + CP.mode }[name]; const el = name === 'select' ? document.querySelector('#select .card:not(.locked)') : name === 'versus' ? document.querySelector('#vsArena .on') : b && $(b); if (el && el.offsetParent) el.focus(); }, 30);
}
function escKey() { if (!$('controls').classList.contains('hidden')) { closeControls(); return; } if (!$('movesPage').classList.contains('hidden')) { closePauseMoves(); return; } if (G.tmenu) { setTestMenu(false); return; } if (G.state === 'title') { if (G.screen !== 'title') goBack(); } else togglePause(); }
// ---- LOCAL MULTIPLAYER: how do you play > player 1 picks a fighter > player 2 picks one
const DUO_MODES = [['kp', 'Keyboard + controller'], ['pp', 'Two controllers'], ['kk', 'One keyboard']];
function openCoop() { CP.on = true; CP.picks = []; const m = store.get('duo', 'kp'); CP.swap = store.get('duoswap', '') === '1'; setCoop(DUO_MODES.some(q => q[0] === m) ? m : 'kp'); showScreen('coop'); }
function setCoop(m) { CP.mode = m; store.set('duo', m); IN.join({ kp: 1, pp: 2, kk: 0 }[m]); drawCoop(); }
const coopReady = () => [0, 1].every(i => { const c = ctlOf(i); return c.dev === 'key' || IN.slots[c.slot].on; });
function drawCoop() {
  document.querySelectorAll('#cpModes .btn').forEach(b => { const on = b.dataset.m === CP.mode; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
  $('cpWho').innerHTML = [0, 1].map(i => {
    const c = ctlOf(i), wait = c.dev === 'pad' && !IN.slots[c.slot].on, n = a => IN.show(a, c.dev, c), k = IN.setOf(c.set), mv = c.dev === 'pad' ? 'Left stick' : ['up', 'left', 'down', 'right'].map(a => IN.keyName(k[a][0] || k[a][1])).join(' ');
    const rows = [['Move', mv], ['Melee', n('melee')], ['Ranged', n('range')], ['Jump', n('jump')], ['Dash', c.dev === 'pad' || k.dash.some(Boolean) ? n('dash') : 'A direction twice'], ['Block', n('block')], ['Special attacks', n('block') + ' + ' + n('melee') + ' / ' + n('range')], ['Ultimate', n('special')]];
    return `<div class="pl p${i + 1}${wait ? ' wait' : ''}"><h3>Player ${i + 1}</h3><div class="dv">${c.dev === 'pad' ? 'Controller' : 'Keyboard'}</div>${wait ? '<p>Press any button on the controller to join</p>' : '<dl>' + rows.map(q => `<dt>${q[0]}</dt><dd>${q[1].replace(/&/g, '&amp;').replace(/</g, '&lt;')}</dd>`).join('') + '</dl>'}</div>`;
  }).join('');
  $('cpGo').classList.toggle('off', !coopReady()); $('cpGo').textContent = coopReady() ? 'Choose Fighters' : 'Waiting for controller';
}
function coopPads() {      // every frame while that screen is open. true = this button press only said "here I am"
  const j = IN.slots.some(s => s.joined); if (j || IN.slots.some(s => s.lost)) { drawCoop(); if (j) { AU.resume(); AU.sfx('pickup'); if (coopReady()) $('cpGo').focus(); } } return j;
}
function chooseFighter(id) {
  if (CP.picks.includes(id)) return; AU.resume(); AU.sfx('pick'); CP.picks.push(id); if (CP.picks.length < 2) { drawPicks(); return; } const ids = CP.picks; CP.picks = []; drawPicks(); beginRun(ids);
}
function drawPicks() {      // whose turn it is, and who has been taken
  if (NET.on) { netPicks(); return; } const t = CP.picks.length, vs = VSM.on; $('tSelBack').textContent = t ? 'Change ' + B.players[CP.picks[t - 1]].name : 'Back'; NAV.since = 0; $('select').dataset.p = CP.on || vs ? Math.min(t, 1) + 1 : ''; $('selTitle').textContent = CP.on ? 'Player ' + (Math.min(t, 1) + 1) + ', choose your Fighter' : vs && t ? 'Choose your opponent' : 'Choose your Fighter';
  $('cards').querySelectorAll('.card').forEach(c => { const on = CP.picks.includes(c.dataset.id), gone = on && CP.on && !vs; c.classList.toggle('taken', gone); c.classList.toggle('t1', on); c.classList.remove('t2'); c.tabIndex = gone || !canPick(c.dataset.id) ? -1 : 0; }); showMoves(INFO.id);
  if (CP.on || vs && t && document.body.classList.contains('nav')) { document.body.classList.add('nav'); setTimeout(() => { const c = $('cards').querySelector('.card:not(.taken):not(.locked)'); if (c && G.screen === 'select') c.focus(); }, 40); }
}
function goBack() {
  if (offering()) { $('offer').classList.add('hidden'); const c = $('cards').querySelector(`.card[data-id="${INFO.id}"]`); if (c) c.focus(); return; }
  const at = G.screen; if (at === 'book') { bookKeyBack(); return; } if (at === 'online') { netLeave(); showScreen('multi'); return; } if (at === 'mode') { if (NET.on) { netLeave(); showScreen('online'); } else showScreen(MENU.who === 'duo' ? 'multi' : 'title'); return; }
  if (at === 'select') { if (NET.on) { netBack(); return; } if (CP.picks.length) { CP.picks.pop(); VSM.picks.pop(); drawPicks(); return; } VSM.kept = null; if (CP.on) { showScreen('coop'); return; } leaveVs(); return; }
  if (at === 'coop') { CP.on = false; leaveVs(); return; } if (at === 'versus') { vsChange(NET.on ? 0 : 1); return; } if (at === 'wipe') { showScreen('options'); return; } showScreen('title');
}
function leaveVs() { if (VSM.on) { VSM.on = false; VSM.last = true; showLocks(); } showScreen('mode'); }
function bindCoop() {
  $('cpModes').innerHTML = DUO_MODES.map(([m, n]) => `<button class="btn sec" id="cpM_${m}" data-m="${m}">${n}</button>`).join(''); document.querySelectorAll('#cpModes .btn').forEach(b => b.addEventListener('click', () => setCoop(b.dataset.m)));
  $('cpSwap').addEventListener('click', () => { CP.swap = !CP.swap; store.set('duoswap', CP.swap ? '1' : ''); drawCoop(); }); $('cpKeys').addEventListener('click', openControls); $('cpBack').addEventListener('click', goBack);
  $('cpGo').addEventListener('click', () => { if (!coopReady()) return; CP.picks = []; VSM.picks = []; openSelect(); }); bindVs();
  if (window.matchMedia && matchMedia('(hover: none) and (pointer: coarse)').matches) $('tDuo').classList.add('hidden');      // a phone: no room for two
}
function toMenu() { if (NET.on) netLeave(); clearGame(); showScreen('title'); }
function clearGame() {      // whatever was being played is over
  lessonOff(); meetOff(); vsLeave(); VSM.on = false; $('vsend').classList.add('hidden');
  if (UN.u) { UN.u = null; UN.list = []; $('unlock').classList.add('hidden'); }
  G.meet = null; $('meet').classList.add('hidden'); setPaused(false, true); AU.stopMusic(); G.state = 'title'; G.banner = null; stageIdx = 0; enemies = []; shots = []; eshots = []; fx = []; zones = []; dogs = []; drops = []; aoes = []; hazards = []; allies = []; phantoms = []; embers = []; angels = []; vbats = []; motes = []; hold(null); players = []; P = null; CP.on = false; document.body.classList.remove('coop', 'net'); R = null; ART.use(['camp']); G.test = null; setTestMenu(false); $('btnTest').classList.add('hidden');
  $('reward').classList.add('hidden'); closeMap(); $('finish').classList.add('hidden');
}
function bindOpts(x) {
  for (const [n, k] of [['Sfx', 'sfx'], ['Music', 'music']]) $(x + n).addEventListener('input', e => {
    AU.resume(); if (!AU.sfxOn || !AU.musicOn) { AU.setSfx(true); AU.setMusic(true); store.set('mute', 'off'); } AU.setVol(k, e.target.value / 100); store.set('vol_' + k, e.target.value); refreshOpts();
    if (k === 'sfx') { const t = performance.now(); if (t - volT > 160) { volT = t; AU.sfx('hit'); } }       // (so you hear what you are setting)
  });
  $(x + 'Ctl').addEventListener('click', openControls);
}
// ---- CHEAT CODES (Options). Each returns what is written under the box
const CODES = {
  ALL() { SAVE.openAll(); showLocks(); return 'Every Fighter and every Variant look is unlocked.'; },
  DEV() { G.dev = !G.dev; G.oneHit = false; refreshOpts(); return G.dev ? 'Developer mode is on, until you enter DEV again or close the game. F2 writes a note.' : 'Developer mode is off.'; }
};
function codeMsg(t, good) { $('opCodeMsg').textContent = t; $('opCodeMsg').className = 'opt note' + (t ? good ? ' good' : ' bad' : ''); }
function tryCode() { const q = $('opCode'), c = q.value.trim().toUpperCase(); if (!c) return; AU.resume(); const ok = Object.prototype.hasOwnProperty.call(CODES, c); AU.sfx(ok ? 'reward' : 'empty'); codeMsg(ok ? CODES[c]() : 'Nothing happens.', ok); q.value = ''; }
// ---- the Controls screen
const CT = { tab: 'keys', wait: null, from: null, t: 0 };
// the list of moves, out of the pause menu. Two players: a tab for each
function openPauseMoves(i) {
  const q = players[i] || players[0], two = players.length > 1; $('movesPage').classList.remove('hidden'); $('mvTabs').classList.toggle('hidden', !two); players.slice(0, 2).forEach((o, k) => { const b = $('mvT' + k); b.textContent = (NET.play ? k === NET.me ? 'You: ' : 'The other one: ' : 'Player ' + (k + 1) + ': ') + o.c.name; b.classList.toggle('on', o === q); });
  $('mvList').innerHTML = movesHtml(q.id, two && !NET.play && q.ctl && q.ctl.dev !== 'bot' ? q.ctl : null); fitMoves($('mvList')); $('movesPage').scrollTop = 0;
}
function closePauseMoves() { $('movesPage').classList.add('hidden'); if ($('pmMoves').offsetParent) $('pmMoves').focus(); }
function openControls() { CT.from = document.activeElement; CT.tab = CP.on && CP.mode === 'kk' ? 'k1' : device === 'pad' && !(CP.on && CP.mode === 'kp') ? 'pad' : 'keys'; $('controls').classList.remove('hidden'); ctMsg(''); drawControls(); setTimeout(() => $('ctBack').focus(), 30); }
function closeControls() { CT.wait = null; $('controls').classList.add('hidden'); if (CT.from && CT.from.offsetParent) CT.from.focus(); if (G.screen === 'coop') drawCoop(); }
const CTABS = [['ctKeys', 'keys'], ['ctPad', 'pad'], ['ctK1', 'k1'], ['ctK2', 'k2']];
function ctMsg(t) { $('ctMsg').textContent = t || (CT.tab !== 'pad' ? (CT.tab === 'keys' ? '' : 'For two players on one keyboard. ') + 'Pick a box, then press the new key. Esc always pauses. Block + Melee or Ranged: Special attacks. Block + Left or Right: grab.' : (IN.state.on ? 'Controller connected. Pick a box, then press the new button. Block + Melee or Ranged: Special attacks. Block + Left or Right: grab.' : 'No controller found. Connect one and press any button on it.') + ' The left stick always moves you.'); }
function drawControls() {
  CTABS.forEach(([id, t]) => $(id).classList.toggle('on', CT.tab === t)); const set = CT.tab === 'k1' || CT.tab === 'k2' ? CT.tab : null, ks = IN.setOf(set), w = CT.wait, b = (a, i, t, none) => `<button class="btn sec${w && w.a === a && w.i === i ? ' wait' : ''}${none ? ' none' : ''}" data-a="${a}" data-i="${i}">${w && w.a === a && w.i === i ? 'press\u2026' : t.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</button>`;
  const f = document.activeElement, keep = f && f.dataset && f.dataset.a ? `[data-a="${f.dataset.a}"][data-i="${f.dataset.i}"]` : null;
  $('ctList').innerHTML = IN.ACTIONS.filter(q => !set || IN.DUO.includes(q[0])).map(([a, n]) => `<div class="bind${CT.tab === 'pad' ? ' one' : ''}"><span>${n}</span>${CT.tab === 'pad' ? b(a, 0, IN.padName(IN.pad[a]), IN.pad[a] == null) : [0, 1].map(i => b(a, i, IN.keyName(ks[a][i]), !ks[a][i])).join('')}</div>`).join('');
  $('ctList').querySelectorAll('button').forEach(q => q.addEventListener('click', () => { if (CT.tab === 'pad' && !IN.state.on) { ctMsg(''); return; } CT.wait = { a: q.dataset.a, i: +q.dataset.i, clear: false }; CT.t = 0; drawControls(); $('ctMsg').textContent = CT.tab === 'pad' ? 'Press a button on the controller for ' + IN.label(q.dataset.a) + '.' : 'Press a key for ' + IN.label(q.dataset.a) + '. Esc cancels.'; }));
  if (keep && $('ctList').querySelector(keep)) $('ctList').querySelector(keep).focus();
}
function captured(r) { if (r && !r.ok) { $('ctMsg').textContent = r.msg; return; } CT.wait = null; drawControls(); ctMsg(r && r.msg); }
function captureKey(e) { e.preventDefault(); if (e.code === 'Escape') { captured(null); return; } if (CT.tab !== 'pad') captured(IN.setKey(CT.wait.a, CT.wait.i, e.code, CT.tab === 'keys' ? null : CT.tab)); }
function capturePad(s) { if (CT.tab !== 'pad') return; if (!CT.wait.clear) { if (!s.down.size) CT.wait.clear = true; return; } const [i] = s.hit; if (i != null) captured(IN.setPad(CT.wait.a, i)); }      // the button that opened the box has to be let go first
function bindControls() {
  CTABS.forEach(([id, t]) => $(id).addEventListener('click', () => { CT.tab = t; CT.wait = null; drawControls(); ctMsg(''); }));
  $('ctReset').addEventListener('click', () => { CT.wait = null; IN.reset(CT.tab); drawControls(); $('ctMsg').textContent = (CT.tab === 'pad' ? 'Controller' : 'Keyboard') + ' controls are back to normal.'; }); $('ctBack').addEventListener('click', closeControls);
  addEventListener('gamepadconnected', () => { if (!$('controls').classList.contains('hidden')) setTimeout(() => { drawControls(); ctMsg(''); }, 60); });
}
let volT = 0;
function loadSound() { for (const k of ['sfx', 'music']) { const v = parseInt(store.get('vol_' + k, '70'), 10); AU.setVol(k, (v >= 0 && v <= 100 ? v : 70) / 100); } if (store.get('mute', 'off') === 'on') { AU.setSfx(false); AU.setMusic(false); } }
function bindPause() {
  loadSound(); bindControls(); document.querySelectorAll('.diffs').forEach(q => { q.innerHTML = Object.keys(B.difficulty).map(d => `<button class="btn sec" data-d="${d}">${B.difficulty[d].name}</button>`).join(''); }); document.querySelectorAll('.diffs .btn').forEach(b => b.addEventListener('click', () => pickDiff(b.dataset.d))); G.diff = store.get('diff', 'normal'); if (!B.difficulty[G.diff]) G.diff = 'normal';
  OPTSETS.forEach(bindOpts); bindTest();
  $('pmResume').addEventListener('click', () => setPaused(false)); $('pmMoves').addEventListener('click', () => { openPauseMoves(NET.play ? NET.me : 0); setTimeout(() => $('mvBack').focus(), 30); }); $('mvBack').addEventListener('click', closePauseMoves); for (const k of [0, 1]) $('mvT' + k).addEventListener('click', () => openPauseMoves(k));
  $('pmSkip').addEventListener('click', () => { setPaused(false); devSkip(); }); $('pmBoss').addEventListener('click', () => { setPaused(false); devBoss(); });
  $('pmMenu').addEventListener('click', () => { if (!menuArm) { menuArm = true; $('pmMenu').textContent = NET.play ? 'Tap again to leave' : G.vs && !G.vs.meet ? 'Tap again to leave the match' : G.test ? 'Tap again to leave' : 'Tap again to abandon this run'; } else toMenu(); });
  bindCoop(); bindOnline(); for (const [b, w] of [['tPlay', 'solo'], ['tDuo', 'duo']]) $(b).addEventListener('click', () => openMode(w)); $('tNet').addEventListener('click', () => { AU.resume(); MENU.who = 'net'; showScreen('online'); }); $('tMulti').addEventListener('click', () => { AU.resume(); MENU.at = null; if (MENU.who === 'solo') MENU.who = 'duo'; showScreen('multi'); }); $('muBack').addEventListener('click', goBack); $('qtBack').addEventListener('click', () => { AU.music('menu', false); showScreen('title'); });
  $('mdCamp').addEventListener('click', () => { VSM.last = false; openCamp(); }); $('mdVs').addEventListener('click', () => { VSM.last = true; openVs(); }); $('mdBack').addEventListener('click', goBack);
  $('tTest').addEventListener('click', startTest); $('opCodeGo').addEventListener('click', tryCode); $('opCode').addEventListener('keydown', e => { if (e.code === 'Enter' || e.code === 'NumpadEnter') tryCode(); });
  $('tBook').addEventListener('click', () => { MENU.at = 'book'; openBook(); }); $('bkBack').addEventListener('click', () => showScreen('title')); $('bkToc').addEventListener('click', () => bookGo(bookOne() ? 1 : 0)); $('bkBody').addEventListener('click', () => { if (BOOK.shut && BOOK.leaves[0] && BOOK.leaves[0].t < 0) BOOK.leaves[0].t = 0; }); $('bkPrev').addEventListener('click', () => bookTurn(-1)); $('bkNext').addEventListener('click', () => bookTurn(1));
  $('tOptions').addEventListener('click', () => { AU.resume(); showScreen('options'); });
  $('tSelBack').addEventListener('click', goBack); $('opBack').addEventListener('click', () => showScreen('title')); $('opWipe').addEventListener('click', () => showScreen('wipe')); $('wpNo').addEventListener('click', goBack);
  $('wpYes').addEventListener('click', () => { SAVE.wipe(); location.reload(); });      // the game starts anew, as on the first day
  $('dvNext').addEventListener('click', () => { const l = SAVE.next(true).slice(0, 1); if (l.length) showUnlocks(l, () => showScreen('options')); }); $('dvNone').addEventListener('click', () => { SAVE.reset(); store.set('tutorial', ''); showLocks(); AU.sfx('empty'); });
}
// ---- CHOOSING A FIGHTER: ten cards. In the practice menu they have what the highlighted one can do next to them (js/guide.js)
const INFO = { id: 'john' };
function movesHtml(id, c) {      // c = the controls of whoever reads it, if there are two of them
  const g = GUIDE[id], dev = c ? c.dev : device, n = a => dev === 'touch' ? { melee: 'Melee', range: id === 'jaggy' ? 'Command' : 'Ranged', block: 'Block', special: 'Ultimate', jump: 'Jump' }[a] : IN.show(a, dev, c), dbl = dev === 'touch' || dev === 'pad' ? 'Flick twice' : 'Tap twice', dsh = dev === 'touch' || n('dash') === '\u2013' ? dbl : n('dash'), esc = t => t.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const key = { melee: n('melee'), range: n('range'), block: 'Hold ' + n('block'), dashbtn: dsh, smelee: n('block') + ' + ' + n('melee'), srange: n('block') + ' + ' + n('range'), ult: (g.hold ? 'Hold ' : '') + n('special'), air: n('jump') + ', ' + n('melee'), dash: dsh + ', ' + n('melee'), leap: dsh + ', ' + n('jump'), getup: n('melee'), grab: n('block') + ' + left / right' }, li = m => `<li><b>${m[1]}</b>${key[m[0]] ? `<kbd>${esc(key[m[0]])}</kbd>` : ''}<span>${m[2]}</span></li>`;
  return `<h3>${B.players[id].name}</h3><ul>` + g.moves.map(li).join('') + '</ul><ul class="all">' + window.GUIDE_ALL.map(li).join('') + '</ul>';
}
function showMoves(id) {
  if (!canPick(id)) id = canPick(INFO.id) ? INFO.id : 'john'; INFO.id = id; document.querySelectorAll('.cards .card').forEach(q => q.classList.toggle('sel', q.dataset.id === id));
  $('tmMoves').innerHTML = movesHtml(id, !G.test && CP.on ? ctlOf(turnOf()) : null); fitMoves($('tmMoves'));
}
function fitMoves(box) {      // the box stays as it is, the letters get smaller until everything is in it
  if (PT || !box.offsetParent) return; let k = 1; const set = () => { for (const c of box.children) c.style.setProperty('--u', k.toFixed(3) + 'cqw'); }; set(); while (box.scrollHeight > box.clientHeight + 1 && k > .6) { k -= .02; set(); }
}
let cardTimer = 0, cardF = 0, cardDraw = null;
const cardBox = sp => { const U = 10 / 64; return `width:calc(${sp.w / sp.res * U}*var(--su));height:calc(${sp.h / sp.res * U}*var(--su));margin-bottom:calc(${-((sp.h - sp.ay) / sp.res - 4) * U}*var(--su));`; };      // design px -> cqw, so every fighter is drawn at the same scale on the cards
function pickSkin(id, k) { SKINS[id] = k; store.set('skins', JSON.stringify(SKINS)); if (k) ART.get(artOf(id, 1)); showSkins(); cardDraw(cardF); if (G.test && G.tmenu) setTestFighter(P.id); if (NET.on && NET.picks[NET.me] && NET.picks[NET.me].id === id) netPick(id); }
function showSkins() {
  document.querySelectorAll('.cards .sk button').forEach(b => { const id = b.dataset.id, k = +b.dataset.k, on = wears(id) === k, shut = !!k && !skinOpen(id); b.classList.toggle('on', on); b.classList.toggle('shut', shut); b.setAttribute('aria-pressed', on); b.textContent = k ? 'Variant' : 'Normal'; b.closest('.card').querySelector('.how').innerHTML = skinOpen(id) ? '' : PADLOCK + 'Win on Hard'; });
}
const PADLOCK = '<svg viewBox="0 0 9 11" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" d="M2.3 5V3.4a2.2 2.2 0 0 1 4.4 0V5"/><path fill="currentColor" d="M.8 4.8h7.4v5.6H.8z"/></svg>';
function showLocks() {      // who can be chosen. The others are a dark shape with a question mark
  document.querySelectorAll('.cards .card').forEach(c => { const shut = !canPick(c.dataset.id); c.classList.toggle('locked', shut); c.tabIndex = shut ? -1 : 0; if (shut) c.setAttribute('aria-label', 'Locked Fighter'); else c.removeAttribute('aria-label'); }); showSkins(); cardDraw(cardF);
}
function shade(c) { const x = c.getContext('2d'); x.globalCompositeOperation = 'source-atop'; x.fillStyle = '#07040b'; x.fillRect(0, 0, c.width, c.height); x.globalCompositeOperation = 'source-over'; }      // only his outline is left
function chooseCard(id) {
  if (offering()) return; if (canPick(id)) { if (firstTime()) offerLesson(id); else startRun(id); return; } shake($('cards').querySelector(`.card[data-id="${id}"]`));
}
function shake(c) { AU.resume(); AU.sfx('empty'); c.classList.remove('no'); void c.offsetWidth; c.classList.add('no'); }
function buildTitle() {
  const html = HEROES.map(id => { const sp = SP[id]; return `<div class="card" tabindex="0" data-id="${id}"><div class="sprw"><canvas class="spr" data-id="${id}" width="${sp.w}" height="${sp.h}" style="${cardBox(sp)}"></canvas></div><div class="nm">${B.players[id].name}</div><div class="how"></div><div class="sk">${[0, 1].map(k => `<button type="button" data-id="${id}" data-k="${k}"></button>`).join('')}</div></div>`; }).join('');
  for (const [box, take] of [['cards', chooseCard], ['tmCards', id => { if (!canPick(id)) shake($('tmCards').querySelector(`.card[data-id="${id}"]`)); else { showMoves(id); if (id !== P.id) { AU.sfx('pick'); setTestFighter(id); } } }]]) {
    $(box).innerHTML = html; $(box).querySelectorAll('.card').forEach(c => { const id = c.dataset.id, look = () => { if (canPick(id) && INFO.id !== id && !(NET.on && NET.picks[NET.me])) showMoves(id); }; c.addEventListener('click', () => take(id)); c.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') look(); }); c.addEventListener('focusin', () => { if (document.body.classList.contains('nav')) look(); }); });
    $(box).querySelectorAll('.sk button').forEach(b => { const how = b.closest('.card').querySelector('.how'), tell = on => how.classList.toggle('tell', on && +b.dataset.k > 0), hint = () => tell(true); b.addEventListener('click', () => { AU.resume(); hint(); if (+b.dataset.k && !skinOpen(b.dataset.id)) { AU.sfx('empty'); return; } pickSkin(b.dataset.id, +b.dataset.k); }); for (const [on, off] of [['mouseenter', 'mouseleave'], ['focus', 'blur']]) { b.addEventListener(on, hint); b.addEventListener(off, () => tell(false)); } }); $(box).querySelectorAll('.sk').forEach(d => d.addEventListener('click', ev => ev.stopPropagation()));
  }
  const draw = f => (G.tmenu ? $('tmCards') : $('cards')).querySelectorAll('canvas.spr').forEach(s => {
    const id = s.dataset.id, v = id + '_v', n = wears(id) && ART.ready([v]) ? v : id, sp = SP[n]; if (s.width !== sp.w || s.height !== sp.h) { s.width = sp.w; s.height = sp.h; s.style.cssText = cardBox(sp); }
    const shut = !canPick(id); paintFrame(s, n, 'stand', shut ? 0 : f % sp.anims.stand.frames); if (shut) shade(s);
  });
  cardDraw = draw; draw(cardF);
  if (cardTimer) return;
  cardTimer = setInterval(() => { if (G.screen === 'select' || G.tmenu && !TM.tab) cardDraw(++cardF); }, 200);
}
let last = 0, idle = 0;      // a paused picture does not change, so it is redrawn only now and then (a turned phone still lays itself out again)
let struck = -1;
function thunder() { const BG = window.BGFX; if (!BG || !['port', 'heaven'].includes(S().id) || !BG.on() || !['intro', 'fight', 'advance'].includes(G.state) || G.paused) return; const L = BG.strike(bgT); if (L.u > .45 && L.u < 1.5 && struck !== L.i) { struck = L.i; AU.sfx('thunder'); } }   // the thunder follows the flash
// A mistake somewhere in the game costs one picture and not the whole evening: the next picture is asked for first, whatever happens in this one. What went wrong is kept with the save, so that a note (F2) can tell
const TRIPS = new Set();
function tripped(e) {
  cv.width = W * RS; ctx.setTransform(RS, 0, 0, RS, 0, 0); ctx.imageSmoothingEnabled = false; const s = String(e && e.stack || e).slice(0, 600); if (TRIPS.has(s) || TRIPS.size > 9) return; TRIPS.add(s);
  setTimeout(() => { throw e; }); try { store.set('trip', G.state + ', ' + (S() || {}).id + ', ' + players.map(q => q.id + sfx(q)).join('+') + ', version ' + GAME_VERSION + ': ' + s); } catch (x) {}
}
cv.addEventListener('contextrestored', () => { RS = 0; FROST = null; fitCanvas(); });      // the graphics card has thrown the picture away and given a new one back
function loop(ts) { requestAnimationFrame(loop); const raw = (ts - last) / 1000 || 0, dt = Math.min(.05, raw); last = ts; if (raw < .2 && (lag = Math.max(0, lag + (raw > .021 ? 1 : -1))) > 240 && RS > 1) { RSMAX = RS - 1; lag = 0; fitCanvas(); } try { updPad(dt); if (!G.paused) bgT += dt; if (window.BGFX) window.BGFX.calm = G.state === 'entrance'; if (NET.play) netTick(dt); else { if (NET.tail > 0) { NET.tail -= dt; netFlush(); } update(dt); } if (G.paused && PV.on) { PV.u = Math.min(1, PV.u + dt / .3); } } catch (e) { tripped(e); } try { if (!G.paused || ++idle % (PV.on && PV.u < 1 ? 1 : 10) === 0) render(); thunder(); syncTouchLayer(); } catch (e) { tripped(e); } }
// On touch devices the on-screen controls must not sit on top of menus (title, pause, reward, finish), or they swallow the taps.
let menuUp = null;
function syncTouchLayer() {
  const m = G.paused || G.tmenu || !['intro', 'fight', 'advance', 'dying', 'stagecard'].includes(G.state);
  document.body.classList.toggle('camp', ['map', 'meet', 'reward', 'entrance'].includes(G.state) && !G.paused);
  if (m !== menuUp) { menuUp = m; document.body.classList.toggle('uimenu', m); if (m) { tch.ax = tch.az = 0; tch.melee = tch.range = tch.block = tch.special = false; } if (!NET.play) each(() => { jumpQ = specQ = false; }); }
}
function init() {
  buildTitle(); bindTouch(); bindPause(); refreshOpts(); showScreen('title'); addEventListener('pointerdown', () => AU.resume(), { passive: true });
  document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('button, .card, .rw, .spot'); if (!b || b.disabled || b.classList.contains('locked')) return; const n = AU.count; setTimeout(() => { if (AU.count === n) AU.sfx('click'); }, 0); }, true);      // a soft click for everything in the menus that has no sound of its own
  $('pmMeet').addEventListener('click', devMeet); $('btnAgain').addEventListener('click', () => { $('finish').classList.add('hidden'); showUnlocks(SAVE.next(), afterRun); }); $('unGo').addEventListener('click', nextUnlock);
  const afterRun = () => { if (NET.on) { netLobby('mode'); return; } if (G.won) { G.won = false; toMenu(); return; } const two = stats.ids.length > 1 && CP.on; clearGame(); CP.on = two; openSelect(); };
  $('tQuit').addEventListener('click', () => { SAVE.flush(); if (window.FOF_DESKTOP && window.FOF_DESKTOP.quit) { window.FOF_DESKTOP.quit(); return; } AU.stopMusic(); showScreen('quit'); window.close(); });      // (a browser only lets a page close itself if a page has opened it: otherwise there is a goodbye)
  icon('btnPause', 'pause'); icon('btnFs', 'full'); icon('btnTest', 'flask'); icon('bkPrev', 'left'); icon('bkNext', 'right'); $('btnMute').addEventListener('click', toggleMute); $('btnPause').addEventListener('click', togglePause);
  $('btnFs').addEventListener('click', () => { if (document.fullscreenElement) { document.exitFullscreen(); return; } const d = document.documentElement; (d.requestFullscreen ? d.requestFullscreen() : Promise.reject()).then(() => { try { screen.orientation.lock('landscape'); } catch (e) {} }).catch(() => {}); });
  fitCanvas(); addEventListener('resize', fitCanvas); if (window.ResizeObserver) new ResizeObserver(fitCanvas).observe(cv);
  requestAnimationFrame(loop);
}
window.GAME_VERSION = '0.1.141';      // the last number goes up by one with every version (CHANGELOG.md); it stands in the corner of the main menu and on every note (js/notes.js)
window.NB = { runSnap, setPaused, bookGo, bookStep, BOOK, addPerk(i, id) { givePerk(players[i], id); }, setSkills(i, ids) { as(players[i], () => { P.sk = new Set(ids); skillsChanged(); }); }, skillOffers(i) { return as(players[i], skillOffers); }, toMenu, PV, trySpecial, poison, shock, flaskBurst, daze, launch, guarding, riseUp, startBlock, spiritBlock, dreamStare, costOf, walk, updBodies, NET, netStep, netBegin, netRestore, netSnap, netTick, exact: EXACT, showMoves, startTest, setTestFighter, tryCode, updPad, startVersus, get VSM() { return VSM; }, updVersus, godWind, SAY, say, get SP() { return SP; }, get players() { return players; }, by(i, fn) { return as(players[i], fn); }, startDuo(ids, mode) { CP.on = true; if (mode) CP.mode = mode; beginRun(ids); }, CP, seek, afterReward, revive, get device() { return device; }, beginEntrance, startBossFight, get SC() { return SC; }, set round(v) { round = v; }, finish, startRound, get R() { return R; }, get hazards() { return hazards; }, startP2, darkness, rainF, runs2, mouthOf, enemyFrame, swarmLeft, hitStop, pickDiff, S, hurtPlayer, hurtEnemy, knockDown, fireAbility, openReward, perkOffers, get embers() { return embers; }, quake, spawnEnemy, startCombo, explode, aoeHit, get aoes() { return aoes; }, get vbats() { return vbats; }, get motes() { return motes; }, thirst, setDev(v) { G.dev = v; }, MEETS, chooseMon, stoneForm, startMon, minionsHere, startMeet, meetPick, rollMeet, givePerk, updHelper, gotoStage(i, d) { G.meet = null; $('meet').classList.add('hidden'); stageIdx = i; G.depth = d != null ? d : i === FIRST ? 0 : LAST.includes(i) ? LEVELS - 1 : clamp(G.depth || 1, 1, LEVELS - 2); closeMap(); resetStage(); }, openMap, choosePlace, nextPlaces, MAPS, get bgT() { return bgT; }, set bgT(v) { bgT = v; }, syncDogs, showScreen, castSpell, ignite, startLesson, endLesson, LMARKS, lookOf, press, get shots() { return shots; }, get fx() { return fx; }, dogBiting() { return dogs.some(d => d.biteT != null && d.biteT < .2); }, get drops() { return drops; }, get dogs() { return dogs; }, get allies() { return allies; }, get angels() { return angels; }, get phantoms() { return phantoms; }, doCommand, startRun, update, render, pickReward, get G() { return G; }, get P() { return P; }, get enemies() { return enemies; }, get stats() { return stats; }, get stageIdx() { return stageIdx; }, set stageIdx(v) { stageIdx = v; }, SKINS, pickSkin, SAVE, showLocks, showUnlocks, UN, hueOf, artOf, craze, cmdTarget, recalc, get round() { return round; }, get cam() { return cam; }, get eshots() { return eshots; }, killEnemy };
// ---- THE START: a picture and a bar while the pictures and letters are on their way. A browser lets nothing be heard before a key is pressed or the screen is touched, so there it waits for that; the desktop version goes on by itself
const DESK = window.FOF_DESKTOP, FIRSTL = ['camp', 'effects', 'map', ...HEROES], REST = () => ['road', ...LOOKS.slice(1), ...HEROES.filter(wears).flatMap(id => artOf(id, 1)), ...new Set(B.stages.flatMap((s, i) => stageArt(i)))];      // (the other looks are fetched when somebody asks for them)
const LOADS = DESK ? [...new Set([...FIRSTL, ...REST()])].filter(k => window.ATLAS[k]) : FIRSTL;
ART.boot(LOADS, p => { $('ldBar').firstElementChild.style.width = p * 100 + '%'; }, () => LETTERS.then(() => {
  $('ver').textContent = window.GAME_VERSION; init(); ART.queue(REST()); const go = () => { if (go.done) return; go.done = true; clearInterval(pads); AU.resume(); AU.music('menu', false); const L = $('loading').classList; addEventListener('keydown', key, true); addEventListener('pointerdown', tap, true); L.add('by');      // the music starts, the picture fades to black with the logo of the studio, that stays for a second, then the main menu. Until then nothing reaches the menu underneath (for controllers see updPad)
    setTimeout(() => L.add('gone'), 1600); setTimeout(() => { L.add('hidden'); removeEventListener('keydown', key, true); removeEventListener('pointerdown', tap, true); showScreen('title'); }, 2300); };
  const key = e => { if (/^(Shift|Control|Alt|Meta|F\d+)/.test(e.key || '')) return; e.preventDefault(); e.stopImmediatePropagation(); go(); }, tap = e => { e.stopImmediatePropagation(); go(); }, padOn = () => navigator.getGamepads && [...navigator.getGamepads()].some(g => g && g.buttons.some(b => b.pressed)), pads = setInterval(() => { if (padOn()) go(); }, 60);
  if (DESK) { clearInterval(pads); setTimeout(go, Math.max(0, 1500 - performance.now())); return; } $('loading').classList.add('ready'); $('ldTxt').textContent = 'ontouchstart' in window && !matchMedia('(pointer: fine)').matches ? 'Tap to start' : 'Press any key'; addEventListener('keydown', key, true); addEventListener('pointerdown', tap, true);
}));
})();
