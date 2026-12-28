/* FIGHTERS VS FRIGHTERS - artwork. Downloads the sprite files (sprites/, listed in sprites/layouts.js), keeps only what the current stage needs unpacked in memory, and draws single frames.
   window.NBArt.boot(list, progress, done)   load these first      .queue(list)   load the rest quietly, a few at a time
                .use(list)                   unpack these for fast drawing and let go of all the others      .ready(list)   have these arrived?
                .blit(ctx, atlas, f, i, x, y, kx, ky)   draw piece i of a frame list with its untrimmed top left corner at x, y */
(function () {
'use strict';
const AT = window.ATLAS, files = {}; let active = new Set(), wait = [], busy = 0;
function get(k, first) {      // k = atlas name
  let q = files[k]; if (q) { if (first && !q.im) { wait = wait.filter(n => n !== k); start(k, q); } return q; }
  q = files[k] = { im: null, bmp: null, ok: false, tries: 0, then: [] }; if (first) start(k, q); else { wait.push(k); pump(); } return q;
}
function pump() { while (busy < 4 && wait.length) { const k = wait.shift(); start(k, files[k]); } }
function start(k, q) {
  busy++; const im = q.im = new Image();
  im.onload = () => { busy--; done(k, q); };
  im.onerror = () => { busy--; if (q.tries++ < 3) setTimeout(() => start(k, q), 400 * q.tries); else done(k, q); };      // a hiccup on the line: try again before giving up
  im.src = AT[k][0];
}
function done(k, q) { q.ok = true; q.then.splice(0).forEach(f => f()); if (active.has(k)) unpack(k, q); pump(); }
function unpack(k, q) {      // a bitmap stays decoded, so the first punch of a stage never stutters
  if (q.bmp || !q.im.naturalWidth || !window.createImageBitmap) return;
  createImageBitmap(q.im).then(b => { if (!active.has(k) || q.bmp) { b.close(); return; } q.bmp = b; const c = window.NBArt.screen; if (c) c.drawImage(b, 0, 0, 1, 1, 0, 0, 1, 1); }, () => {});      // one dot of it on the screen at once: the graphics card fetches a picture when it is drawn for the first time, and that must not happen in the middle of a fight
}
window.NBArt = {
  boot(list, progress, cb) { let n = 0; list.forEach(k => { const q = get(k, true), f = () => { progress(++n / list.length); if (n === list.length) cb(); }; if (q.ok) f(); else q.then.push(f); }); },
  queue(list) { list.forEach(k => get(k)); },
  get(list) { list.forEach(k => get(k, true)); },      // now, before everything that is still waiting
  use(list) {
    active = new Set(list); list.forEach(k => { const q = get(k, true); if (q.ok) unpack(k, q); });
    for (const k in files) if (!active.has(k) && files[k].bmp) { files[k].bmp.close(); files[k].bmp = null; }
  },
  ready: list => list.every(k => files[k] && files[k].ok),
  src(k) { const q = files[k] || get(k); return q.bmp || (q.ok && q.im.naturalWidth ? q.im : null); },
  blit(ctx, k, f, i, x, y, kx, ky) { const im = this.src(k); if (!im) return; i *= 6; const w = f[i + 2], h = f[i + 3]; ctx.drawImage(im, f[i], f[i + 1], w, h, x + f[i + 4] * kx, y + f[i + 5] * ky, w * kx, h * ky); }
};
})();
