/* FIGHTERS VS FRIGHTERS - the living backgrounds.
   Each stage is a stack of still pictures (sky -> back -> mid -> ground) plus small animated pieces cut from the same 3D models: swaying trees, flames, lava, clouds, bats ...
   The pieces and where they stand are listed in window.STAGE_ART (sprites/layouts.js, written by tools/pack.py from what tools/r3d/stages.py made).
   This file plays them and adds the weather: stars, fireflies, sand, rain, lightning, embers. Everything is drawn on whole pixels with hard edges, like the sprites.
   Nothing is stored between frames, so it costs very little. BALANCE.background.animated = false freezes the scenery and switches the weather off.
     BGFX.scene(ctx, stage, cam, t)        the whole background        BGFX.front(ctx, stage, cam, t)   leaves, sparks and rain in front of the fighters
     BGFX.strike(t)                        the lightning clock of the harbour (the thunder sound uses it)      */
(function () {
'use strict';
const W = 960, H = 540, TAU = Math.PI * 2, R = Math.round;
const CFG = () => (window.BALANCE && window.BALANCE.background) || {}, on = () => CFG().animated !== false;
const mod = (a, n) => ((a % n) + n) % n, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const hash = (i, s) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };   // stable pseudo-random 0..1
const PAR = () => { const p = window.BALANCE.parallax || {}; return INSIDE ? { far: 1, back: 1, mid: 1 } : { far: p.far || .12, back: p.back || .26, mid: p.mid || .5 }; };
let FEW = 1;      // how much of what flies about in the air is shown: less in the stages that were too busy (v73). The forest, the laboratory, the swamp and the castle were right as they were
const place = stage => { INSIDE = !!(window.BALANCE.stages[stage] || {}).indoor; FEW = [2, 4, 11, 12].includes(stage) ? 1 : .6; };
let INSIDE = false;      // a room: walls, furniture and floor are all equally far away, nothing slides over anything else (BALANCE.stages: indoor)
const factor = l => { const p = PAR(); return INSIDE ? 1 : l === 'far' ? p.far : l === 'behind' || l === 'back' ? p.back : l === 'ground' || l === 'floor' ? 1 : l === 'sky' ? p.far * .5 : p.mid; };
const flick = (t, s, k) => Math.sin(t * 13 + s) * Math.sin(t * 7.3 + s * 2) * Math.sin(t * 2.1 + s * 3) > k;      // a light that keeps failing

// ---- light: two flat rings with hard edges instead of a soft gradient -----------------------------------------------------------
const cache = {};
function make(key, w, h, fn) { if (cache[key]) return cache[key]; const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d')); return cache[key] = c; }
function rings(col, r) {
  return make('r' + col + r, r * 2, r * 2, g => { g.fillStyle = col; for (const [k, a] of [[1, .45], [.68, .55], [.38, .6]]) { g.globalAlpha = a; const q = Math.round(r * k); for (let y = -q; y < q; y++) { const hw = Math.round(Math.sqrt(Math.max(0, q * q - (y + .5) * (y + .5)))); g.fillRect(r - hw, r + y, hw * 2, 1); } } });
}
function glow(ctx, x, y, r, col, a) { const g = ctx.globalAlpha; ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = a; ctx.drawImage(rings(col, r), R(x) - r, R(y) - r); ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = g; }
function beamPic(w, h) { return make('b' + w + '_' + h, w * 2, h, g => { for (const [k, a] of [[1, .5], [.6, .5]]) { g.globalAlpha = a; g.fillStyle = '#ffdc96'; for (let y = 0; y < h; y++) { const q = Math.round((6 + (w - 6) * y / h) * k); g.fillRect(w - q, y, q * 2, 1); } } }); }

// ---- the animated pieces ---------------------------------------------------------------------------------------------------------
function put(ctx, im, p, fr, x, y, flip) {
  x = R(x); y = R(y); const f = p.f, i = fr * 6, w = f[i + 2], h = f[i + 3], ox = f[i + 4] - p.ax, oy = y - p.ay + f[i + 5];
  if (flip) { ctx.save(); ctx.translate(x, 0); ctx.scale(-1, 1); ctx.drawImage(im, f[i], f[i + 1], w, h, ox, oy, w, h); ctx.restore(); }
  else ctx.drawImage(im, f[i], f[i + 1], w, h, x + ox, oy, w, h);
}
function props(ctx, stage, layer, cam, t, im) {
  const list = window.STAGE_ART[stage + 1].props, live = on(); if (!live) t = 0;
  for (const p of list) {
    if (p.layer !== layer) continue; const f = factor(layer), cx = R(cam.x * f);
    if (!live && (p.fly || p.roll || p.fall || p.blow || p.blink)) continue;
    p.at.forEach((q, i) => {
      const ph = q[2]; let x = q[0], y = q[1], fr = p.fps ? Math.floor(t * p.fps + ph * p.n) % p.n : p.n > 1 && !p.flick && !p.blink ? i % p.n : 0, dark = false;
      if (p.flick) { dark = live && flick(t, ph * 40 + 3, p.flick); fr = dark ? 1 : 0; }
      if (p.blink) { const u = mod(t / p.blink + ph, 1), o = .42; if (u > o) return; fr = Math.min(p.n - 1, Math.floor(Math.min(u, o - u) * p.blink / .07)); if (!fr) return; }
      if (p.fly) {      // bats and vultures crossing the sky, each on its own timetable
        const sp = p.fly * (.8 + hash(i, 7) * .5), per = (W + 160) / sp + 5 + hash(i, 3) * 9, k = t / per + ph, u = mod(k, 1) * per, dir = hash(Math.floor(k) * 3 + i, 9) > .5 ? 1 : -1, d = u * sp - 80; if (d > W + 80) return;
        put(ctx, im, p, fr, dir > 0 ? d : W - d, y + Math.sin(u * 1.7 + i) * 13, dir < 0); return;
      }
      if (p.fall || p.blow) {      // leaves: tumbling down, or blown along the street
        const a = hash(i, 21), b = hash(i, 22);
        if (p.fall) { x = mod(ph * 1130 + Math.sin(t * .8 + i) * 38 + t * p.fall[1] - cam.x * (.7 + a * .4), W + 80) - 40; y = mod(b * (H + 40) + t * p.fall[0] * (.7 + a * .7), H + 40) - 20; }
        else { x = mod(ph * 1130 + t * p.blow[0] * (.6 + a * .8) - cam.x, W + 80) - 40; y = p.blow[1] + b * (p.blow[2] - p.blow[1]) - Math.abs(Math.sin(t * (1.6 + a) + i)) * 18; }
        put(ctx, im, p, fr, x, y); return;
      }
      if (p.roll) {      // tumbleweed: rolls through, hops, casts a shadow
        const FW = 2300; x = mod(t * p.roll + 400 - cam.x, FW) - 150; if (x < -40 || x > W + 40) return; const hop = Math.abs(Math.sin(t * 2.1)) * 9; ctx.fillStyle = 'rgba(10,6,10,.34)'; for (const [w, h] of [[24, 3], [18, 5]]) ctx.fillRect(R(x) - w / 2, y + 15 - (h >> 1), w, h); put(ctx, im, p, fr, x, y - hop); return;
      }
      if (p.vx) x += t * p.vx * (.85 + hash(i, 5) * .3); if (p.wander) { x += Math.sin(t * .5 + ph * TAU) * p.wander[0]; y += Math.sin(t * 1.1 + ph * 9) * p.wander[1]; }
      if (p.bob) y += R(p.bob[0] * Math.sin(t * TAU / p.bob[1] + ph * TAU));      // ships and buoys on the swell
      const SP = p.span || W; x = mod(R(x) - cx, SP);      // span = after how many px it comes round again
      for (const xx of [x, x - SP, x + SP]) {
        if (xx - p.ax > W || xx - p.ax + p.w < 0) { if (!p.glow) continue; if (xx < -140 || xx > W + 140) continue; }
        if (p.a) ctx.globalAlpha = p.a;
        if (p.glow && !dark) { const s = Math.floor((Math.sin(t * 3.1 + ph * 20) * .5 + .5) * 3.99) / 3; glow(ctx, xx + (p.glow[3] || 0), y + (p.glow[4] == null ? -Math.min(p.h, 40) / 2 : p.glow[4]), p.glow[1], p.glow[0], p.glow[2] * (.75 + .4 * s)); }
        if (p.beam && !dark) { const b = beamPic(p.beam[2], p.beam[3]); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = .13; ctx.drawImage(b, xx + p.beam[0] - p.beam[2], y + p.beam[1]); ctx.restore(); }
        if (p.a) ctx.globalAlpha = p.a; put(ctx, im, p, fr, xx, y); ctx.globalAlpha = 1;
      }
    });
  }
}

// ---- weather and sparks, all made of whole pixels ---------------------------------------------------------------------------------
function stars(ctx, cam, t, n, ymax, seed, col) {
  const cx = R(cam.x * PAR().far); ctx.fillStyle = col;
  for (let i = 0; i < n; i++) {
    const a = Math.sin(t * (1.2 + hash(i, seed + 2) * 3) + hash(i, seed + 3) * TAU); if (a < .1) continue; const x = mod(R(hash(i, seed) * W) - cx, W), y = R(Math.pow(hash(i, seed + 1), 1.3) * ymax), big = hash(i, seed + 4) > .8;
    ctx.globalAlpha = a > .7 ? 1 : .55; ctx.fillRect(x, y, 1, 1); if (big && a > .7) { ctx.globalAlpha = .5; ctx.fillRect(x - 1, y, 3, 1); ctx.fillRect(x, y - 1, 1, 3); }
  } ctx.globalAlpha = 1;
}
// fireflies, spores, embers. o: n seed y0 y1 f(parallax) core/col colours, vx vy drift, wx wy wobble, blink, size
function floaters(ctx, cam, t, o) {
  const FW = W + 120, n = o.n * FEW;
  for (let i = 0; i < n; i++) {
    const sp = .5 + hash(i, o.seed + 2), ph = hash(i, o.seed + 3) * TAU, k = o.blink ? Math.sin(t * o.blink * sp + ph) * .5 + .5 : 1; if (k < .22) continue;
    let x = hash(i, o.seed) * FW + (o.vx || 0) * t * sp + Math.sin(t * .5 * sp + ph) * o.wx - cam.x * o.f, y = o.y0 + hash(i, o.seed + 1) * (o.y1 - o.y0) + (o.vy || 0) * t * sp + Math.cos(t * .7 * sp + ph) * o.wy;
    x = R(mod(x, FW) - 60); if (o.vy) y = o.y0 + mod(y - o.y0, o.y1 - o.y0); y = R(y); const s = hash(i, o.seed + 4) > .6 ? 2 : 1;
    if (o.halo) { ctx.globalAlpha = k > .7 ? .30 : .16; ctx.fillStyle = o.col; ctx.fillRect(x - 3, y - 2, s + 6, s + 4); ctx.fillRect(x - 2, y - 3, s + 4, s + 6); }
    ctx.globalAlpha = k > .6 ? 1 : .6; ctx.fillStyle = k > .6 ? o.core : o.col; ctx.fillRect(x, y, s, s); if (o.tail) { ctx.globalAlpha = .5; ctx.fillStyle = o.col; ctx.fillRect(x, y + s, s, 2); }
  } ctx.globalAlpha = 1;
}
function grains(ctx, cam, t, o) {      // sand blown past in front of the fighters: loose handfuls of grains. (It used to be long thin lines, which looked like a fault in the picture whenever one crossed a fighter)
  ctx.fillStyle = o.col; for (let i = 0; i < o.n; i++) { const v = o.v * (.8 + hash(i, o.seed) * .4), X = mod(hash(i, o.seed + 1) * (W + 200) + t * v - cam.x * o.f, W + 200) - 100, Y = o.y0 + hash(i, o.seed + 2) * (o.y1 - o.y0) + Math.sin(t * 3 + i) * 5; for (let k = 0; k < 7; k++) { const q = hash(i * 9 + k, o.seed + 3), s = q > .7 ? 3 : 2; ctx.globalAlpha = o.a * (.5 + .5 * q); ctx.fillRect(R(X - k * 9 - q * 12), R(Y + (hash(i * 9 + k, o.seed + 4) - .5) * 16), s, s - 1); } } ctx.globalAlpha = 1;
}
function streaks(ctx, cam, t, o) {      // wind-blown sand: broken one-pixel lines
  const FW = W + 300; ctx.fillStyle = o.col;
  for (let i = 0; i < o.n; i++) {
    const L = R(o.len * (.4 + hash(i, o.seed + 1))), x = R(mod(hash(i, o.seed + 2) * FW + t * o.v * (.6 + hash(i, o.seed) * .8) - cam.x * o.f, FW) - 150), y = R(o.y0 + hash(i, o.seed + 3) * (o.y1 - o.y0) + Math.sin(t * 1.3 + i) * 3);
    ctx.globalAlpha = hash(i, o.seed + 4) > .5 ? o.a : o.a * .55; ctx.fillRect(x, y, L * .62, 1); ctx.fillRect(x + L * .7, y + 1, L * .3, 1);
  } ctx.globalAlpha = 1;
}
function motes(ctx, cam, t, n, seed, col, v0, v1, f, a, sw) { ctx.fillStyle = col; n *= FEW; for (let i = 0; i < n; i++) { const x = R(mod(hash(i, seed) * (W + 60) + Math.sin(t * .8 + i) * sw - cam.x * f, W + 60) - 30), y = R(mod(hash(i, seed + 1) * H + t * (v0 + hash(i, seed + 2) * (v1 - v0)), H)), s = hash(i, seed + 3) > .6 ? 2 : 1; ctx.globalAlpha = a; ctx.fillRect(x, y, s, s); } ctx.globalAlpha = 1; }
const ringPic = (w, col) => make('o' + w + col, w * 2 + 2, w + 2, g => { g.fillStyle = col; const h = w * .34, cy = (w + 2) >> 1; for (let a = 0; a < 80; a++) { const k = a / 80 * TAU; g.fillRect(R(w + Math.cos(k) * w), R(cy + Math.sin(k) * h), 1, 1); } });
function ripples(ctx, cam, t, n, seed, col, rate, y0, a) {      // rain rings, lava bubbles
  for (let i = 0; i < n; i++) { const x = mod(R(hash(i, seed) * (W + 80)) - R(cam.x), W + 80) - 40, y = R(y0 + hash(i, seed + 1) * (H - 8 - y0)), u = mod(t * rate * (1 + hash(i, seed + 2)) + hash(i, seed + 3) * 3, 1.8); if (u > .5) continue; const w = 2 + Math.floor(u / .5 * 4) * 3, im = ringPic(w, col); ctx.globalAlpha = a * (1 - u / .6); ctx.drawImage(im, x - w, y - (im.height >> 1)); } ctx.globalAlpha = 1;
}
const veil = (ctx, col, a, y, h) => { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = a; ctx.fillStyle = col; ctx.fillRect(0, y, W, h); ctx.restore(); };

// lightning over the harbour: one strike every 6 to 11 seconds. i = strike number, u = seconds since it hit (negative = not yet)
function strike(t) { const i = Math.floor(t / 8.5); return { i, u: t - i * 8.5 - 1 - hash(i, 401) * 5 }; }
const fade = u => clamp(1 - u / .6, 0, 1);      // one gentle fade, never a strobe
function bolt(ctx, L, C) {
  let x = R(90 + hash(L.i, 402) * 780), y = 0; const seg = (x0, y0, x1, y1, w) => { const n = Math.abs(y1 - y0) || 1; for (let k = 0; k <= n; k += 1) ctx.fillRect(R(x0 + (x1 - x0) * k / n) - (w >> 1), y0 + k, w + (Math.abs(x1 - x0) / n | 0), 1); }, pts = [[x, y]];
  for (let q = 0; q < 10; q++) { x += R((hash(L.i * 9 + q, 403) - .5) * 56); y += R(16 + hash(L.i * 9 + q, 404) * 12); pts.push([x, y]); }
  ctx.save(); for (const [c, w, a] of C || [['#5a6ae0', 7, .4], ['#aebcff', 4, .8], ['#ffffff', 2, 1]]) { ctx.fillStyle = c; ctx.globalAlpha = a * clamp((.34 - L.u) / .12, 0, 1); for (let q = 1; q < pts.length; q++) seg(...pts[q - 1], ...pts[q], w); for (const q of [3, 6]) { const s = hash(L.i + q, 405) > .5 ? 1 : -1, [a0, b0] = pts[q]; seg(a0, b0, a0 + s * 20, b0 + 16, Math.max(1, w - 2)); seg(a0 + s * 20, b0 + 16, a0 + s * 34, b0 + 42, Math.max(1, w - 3)); } } ctx.restore();
}

const FX = [      // the weather of the stages: sky (behind everything) / mid (just behind the fighters) / ground / front
  { sky(c, cam, t) { stars(c, cam, t, 60, 190, 11, '#e4e8ff'); } },
  { sky(c, cam, t) { stars(c, cam, t, 45, 120, 12, '#ffe8cc'); },
    mid(c, cam, t) { streaks(c, cam, t, { n: 24, seed: 3, y0: 206, y1: 298, v: 330, len: 46, f: .5, col: '#f0c898', a: .5 }); },
    ground(c, cam, t) { streaks(c, cam, t, { n: 38, seed: 4, y0: 308, y1: 536, v: 420, len: 58, f: 1, col: '#ecc89a', a: .34 }); },
    front(c, cam, t) { grains(c, cam, t, { n: 14, seed: 7, y0: 330, y1: 536, v: 520, f: 1.2, col: '#f8dcb4', a: .55 }); } },
  { mid(c, cam, t) { floaters(c, cam, t, { n: 24, seed: 41, y0: 90, y1: 284, f: .5, core: '#f6ffc8', col: '#9ae05a', wx: 50, wy: 24, blink: 1.6, vx: 4, halo: true }); } },
  { mid(c, cam, t) { floaters(c, cam, t, { n: 26, seed: 51, y0: 110, y1: 298, f: .5, core: '#ffd8ea', col: '#e060a0', wx: 30, wy: 10, blink: 1, vy: -9, halo: true }); },
    front(c, cam, t) { motes(c, cam, t, 18, 8, '#b8a0c0', 50, 120, .8, .5, 4); } },
  { mid(c, cam, t) { floaters(c, cam, t, { n: 26, seed: 91, y0: 90, y1: 298, f: .5, core: '#e8ffd8', col: '#6ad86a', wx: 16, wy: 6, blink: 1.4, vy: -12, halo: true }); },      // the laboratory: whatever rises out of the glasses
    front(c, cam, t) { motes(c, cam, t, 20, 97, '#8fb8a4', 40, 110, .7, .4, 6); } },
  { sky(c, cam, t) { stars(c, cam, t, 42, 130, 15, '#ffe9d0'); },      // the harvest: chaff and fireflies over the fields
    mid(c, cam, t) { floaters(c, cam, t, { n: 22, seed: 47, y0: 170, y1: 296, f: .5, core: '#fff2b0', col: '#e0a040', wx: 44, wy: 16, blink: 1.3, vx: 5, halo: true }); },
    front(c, cam, t) { floaters(c, cam, t, { n: 26, seed: 48, y0: 40, y1: 536, f: 1.1, core: '#f2d9a0', col: '#c09a5a', wx: 26, wy: 10, vx: 58, vy: 9 }); } },
  { sky(c, cam, t) { stars(c, cam, t, 34, 110, 17, '#d8f0ea'); },      // the village: cold little flames that belong to nobody
    mid(c, cam, t) { floaters(c, cam, t, { n: 15, seed: 93, y0: 170, y1: 292, f: .5, core: '#e8fbff', col: '#5ab4f0', wx: 60, wy: 20, blink: .7, vx: 6, halo: true }); } },
  { sky(c, cam, t) { const L = strike(t); if (L.u >= 0 && L.u < .6) { veil(c, '#7088d0', .34 * fade(L.u), 0, 300); glow(c, 90 + hash(L.i, 402) * 780, 24, 190, '#8098e0', .5 * fade(L.u)); if (L.u < .34) bolt(c, L); } },
    mid(c, cam, t) { const L = strike(t); if (L.u >= 0 && L.u < .6) veil(c, '#8098dc', .17 * fade(L.u), 0, 300); },
    ground(c, cam, t) { const L = strike(t); if (L.u >= 0 && L.u < .6) veil(c, '#8098dc', .13 * fade(L.u), 300, 240); ripples(c, cam, t, 36, 170, '#a8c0e0', .9, 350, .6); },
    front(c, cam, t) { c.fillStyle = '#a8bcdc'; for (let i = 0; i < 74; i++) { const x = R(mod(hash(i, 180) * (W + 100) - t * 90 - cam.x * .9, W + 100) - 50), y = R(mod(hash(i, 181) * (H + 60) + t * (560 + hash(i, 182) * 240), H + 60) - 40); c.globalAlpha = hash(i, 183) > .5 ? .30 : .18; c.fillRect(x, y, 1, 8); c.fillRect(x - 1, y + 8, 1, 8); } c.globalAlpha = 1; } },
  { sky(c, cam, t) { floaters(c, cam, t, { n: 30, seed: 13, y0: 0, y1: 290, f: .2, core: '#ffd080', col: '#e06a20', wx: 14, wy: 0, blink: 2, vy: -16, vx: 5 }); },
    mid(c, cam, t) { floaters(c, cam, t, { n: 40, seed: 61, y0: 60, y1: 298, f: .5, core: '#ffe49a', col: '#ff8a30', wx: 22, wy: 0, blink: 3, vy: -34, vx: 10, tail: true }); },
    ground(c, cam, t) { ripples(c, cam, t, 18, 70, '#ffa040', .4, 312, .6); },
    front(c, cam, t) { floaters(c, cam, t, { n: 22, seed: 81, y0: 0, y1: H, f: 1.1, core: '#fff0b0', col: '#ff9a3a', wx: 20, wy: 0, blink: 4, vy: -48, vx: 18, tail: true }); motes(c, cam, t, 20, 90, '#7a6262', 28, 58, .9, .5, 30); } },
  { sky(c, cam, t) { const L = redStrike(t); if (L.u >= 0 && L.u < .6) { veil(c, '#c03028', .26 * fade(L.u), 0, 300); glow(c, 90 + hash(L.i, 402) * 780, 24, 190, '#e04a3a', .45 * fade(L.u)); if (L.u < .34) bolt(c, L, [['#8a1420', 7, .5], ['#ff5a44', 4, .9], ['#ffe6dc', 2, 1]]); } },
    mid(c, cam, t) { const L = redStrike(t); if (L.u >= 0 && L.u < .6) veil(c, '#c03028', .14 * fade(L.u), 0, 300); floaters(c, cam, t, { n: 26, seed: 71, y0: 40, y1: 298, f: .5, core: '#ff9a80', col: '#c8281e', wx: 26, wy: 8, blink: 2, vy: -14, vx: -8 }); },
    ground(c, cam, t) { const L = redStrike(t); if (L.u >= 0 && L.u < .6) veil(c, '#c03028', .10 * fade(L.u), 300, 240); },
    front(c, cam, t) { motes(c, cam, t, 26, 95, '#a8a6b4', 18, 40, .9, .45, 34); } }      // the last stage: silent red lightning over the clouds, ash and sparks
  , { },
  { sky(c, cam, t) { stars(c, cam, t, 26, 110, 19, '#d8ffe0'); },      // the swamp: will-o'-the-wisps over the water, bubbles in the mud
    mid(c, cam, t) { floaters(c, cam, t, { n: 30, seed: 141, y0: 120, y1: 292, f: .5, core: '#eaffb0', col: '#7ae04a', wx: 54, wy: 22, blink: 1.3, vx: 4, halo: true }); },
    ground(c, cam, t) { ripples(c, cam, t, 22, 170, '#8fc0a0', .7, 336, .4); },
    front(c, cam, t) { motes(c, cam, t, 14, 98, '#7f9c86', 40, 110, .6, .35, 4); } },
  { mid(c, cam, t) { floaters(c, cam, t, { n: 14, seed: 151, y0: 60, y1: 292, f: 1, core: '#e8f8ff', col: '#6aa8f0', wx: 60, wy: 24, blink: .7, vx: 5, halo: true }); },      // the castle: dust in the moonlight, and lights that are not candles
    front(c, cam, t) { motes(c, cam, t, 24, 99, '#a8b0cc', 18, 50, .6, .4, 3); } },
  { sky(c, cam, t) { stars(c, cam, t, 20, 70, 21, '#ffe0f0'); },      // the carnival: fireflies between the tents, and old scraps of coloured paper that the wind still finds
    mid(c, cam, t) { floaters(c, cam, t, { n: 18, seed: 161, y0: 130, y1: 294, f: .5, core: '#fff2c0', col: '#ff9a40', wx: 40, wy: 16, blink: 1.2, vx: 6, halo: true }); },
    front(c, cam, t) { for (const [i, col, k] of [[0, '#c8404a', 1], [1, '#e0b850', 2], [2, '#5a8ab8', 3]]) floaters(c, cam, t, { n: 6, seed: 170 + i, y0: 60, y1: 530, f: 1.1, core: col, col, wx: 24 + 6 * k, wy: 14, vx: 46 + 9 * k, vy: 12 }); } },
  { sky(c, cam, t) { stars(c, cam, t, 60, 150, 23, '#e2e8ff'); },      // the sector: a clear sky full of stars, and dust that the wind carries over the road
    front(c, cam, t) { motes(c, cam, t, 26, 103, '#a8937a', 6, 20, 1, .4, 60); } }
];
function redStrike(t) { return window.BGFX.calm ? { i: 0, u: -1 } : strike(t); }
function fx(ctx, stage, layer, cam, t) { const s = FX[stage]; if (on() && s && s[layer]) { ctx.save(); s[layer](ctx, cam, t); ctx.restore(); } }

window.BGFX = {
  strike, on,
  scene(ctx, stage, cam, t) {
    place(stage);
    const im = window.NBArt.src('stage' + (stage + 1)); if (!im) return;
    const p = PAR(), art = window.STAGE_ART[stage + 1].pics, go = l => props(ctx, stage, l, cam, t, im);
    const pic = (k, f, y) => { const [sx, sy, w, h, ox, oy] = art[k]; for (let x = -mod(R(cam.x * f), W); x < W; x += W) ctx.drawImage(im, sx, sy, w, h, x + ox, y + oy, w, h); };
    pic('far', p.far, 0); fx(ctx, stage, 'sky', cam, t); go('far'); go('sky'); go('behind');
    pic('back', p.back, 0); go('back'); go('midback');
    pic('mid', p.mid, 0); go('mid'); fx(ctx, stage, 'mid', cam, t); go('midfront');
    pic('ground', 1, 300); go('ground'); fx(ctx, stage, 'ground', cam, t); go('floor');
  },
  front(ctx, stage, cam, t) { place(stage); const im = window.NBArt.src('stage' + (stage + 1)); if (im) props(ctx, stage, 'front', cam, t, im); fx(ctx, stage, 'front', cam, t); }
};
})();
