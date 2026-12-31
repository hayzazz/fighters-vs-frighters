/* PIXEL SHAPES. The canvas smooths every line and circle it draws, which looks out of place next to the sprites. NBPixel(ctx) makes that canvas draw its paths
   (fill and stroke) in hard square pixels instead: the same calls as always, the same colours, gradients and blend modes. Clipping, text and pictures are left alone.
   BLOCK = the side of one square in game units. */
window.NBPixel = function (ctx) {
  const BLOCK = 2, W0 = ctx.canvas.width, N = {}, P = CanvasRenderingContext2D.prototype;
  for (const k of ['beginPath', 'moveTo', 'lineTo', 'closePath', 'rect', 'arc', 'ellipse', 'quadraticCurveTo', 'bezierCurveTo', 'arcTo', 'roundRect', 'fill', 'stroke']) N[k] = P[k];
  let subs = [], cur = null, plain = false;      // the path so far, in canvas pixels. plain = it holds something not followed here: leave it to the canvas
  const dev = (m, x, y) => [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f];
  const start = q => { cur = { p: [q], closed: false }; subs.push(cur); };
  const add = q => { if (!cur) start(q); else cur.p.push(q); };
  const user = () => { const m = ctx.getTransform(), q = cur.p[cur.p.length - 1], i = m.inverse(); return dev(i, q[0], q[1]); };
  ctx.beginPath = function () { subs = []; cur = null; plain = false; N.beginPath.call(this); };
  ctx.moveTo = function (x, y) { start(dev(this.getTransform(), x, y)); N.moveTo.call(this, x, y); };
  ctx.lineTo = function (x, y) { add(dev(this.getTransform(), x, y)); N.lineTo.call(this, x, y); };
  ctx.closePath = function () { if (cur) { cur.closed = true; const q = cur.p[0]; start(q); } N.closePath.call(this); };
  ctx.rect = function (x, y, w, h) { const m = this.getTransform(); start(dev(m, x, y)); add(dev(m, x + w, y)); add(dev(m, x + w, y + h)); add(dev(m, x, y + h)); cur.closed = true; cur = null; N.rect.call(this, x, y, w, h); };
  function round(x, y, rx, ry, rot, a0, a1, ccw) {
    let d = a1 - a0; const T = Math.PI * 2; if (!ccw) d = d >= T ? T : ((d % T) + T) % T; else d = -d >= T ? -T : -(((-d % T) + T) % T);
    const m = ctx.getTransform(), R = Math.max(rx, ry) * Math.hypot(m.a, m.b), n = Math.max(6, Math.min(96, Math.ceil(Math.abs(d) * R / 5))), c = Math.cos(rot), s = Math.sin(rot);
    for (let i = 0; i <= n; i++) { const a = a0 + d * i / n, X = Math.cos(a) * rx, Y = Math.sin(a) * ry; add(dev(m, x + X * c - Y * s, y + X * s + Y * c)); }
  }
  ctx.arc = function (x, y, r, a0, a1, ccw) { round(x, y, r, r, 0, a0, a1, ccw); N.arc.call(this, x, y, r, a0, a1, ccw); };
  ctx.ellipse = function (x, y, rx, ry, rot, a0, a1, ccw) { round(x, y, rx, ry, rot, a0, a1, ccw); N.ellipse.call(this, x, y, rx, ry, rot, a0, a1, ccw); };
  function curve(at) { const m = ctx.getTransform(); for (let i = 1; i <= 16; i++) { const [x, y] = at(i / 16); add(dev(m, x, y)); } }
  ctx.quadraticCurveTo = function (ax, ay, x, y) { if (cur) { const [x0, y0] = user(); curve(t => { const u = 1 - t; return [u * u * x0 + 2 * u * t * ax + t * t * x, u * u * y0 + 2 * u * t * ay + t * t * y]; }); } N.quadraticCurveTo.call(this, ax, ay, x, y); };
  ctx.bezierCurveTo = function (ax, ay, bx, by, x, y) { if (cur) { const [x0, y0] = user(); curve(t => { const u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t; return [a * x0 + b * ax + c * bx + d * x, a * y0 + b * ay + c * by + d * y]; }); } N.bezierCurveTo.call(this, ax, ay, bx, by, x, y); };
  for (const k of ['arcTo', 'roundRect']) if (N[k]) ctx[k] = function (...a) { plain = true; N[k].apply(this, a); };
  const size = () => Math.max(1, Math.round(BLOCK * ctx.canvas.width / W0));
  // the squares are worked out in canvas pixels and handed back through the inverse of the transform, so gradients still lie where they did
  function paint(path, style) {
    const m = ctx.getTransform(); if (!(Math.abs(m.a * m.d - m.b * m.c) > 1e-6)) return; const out = new Path2D(); out.addPath(path, m.inverse()); const old = ctx.fillStyle; if (style !== undefined) ctx.fillStyle = style; N.fill.call(ctx, out); ctx.fillStyle = old;
  }
  ctx.fill = function (a, b) {
    if (plain || typeof a === 'object') return N.fill.apply(this, arguments);
    const g = size(), even = a === 'evenodd', E = []; let y0 = 1e9, y1 = -1e9, x0 = 1e9, x1 = -1e9;
    for (const s of subs) for (let i = 0; i < s.p.length; i++) { const p = s.p[i], q = s.p[(i + 1) % s.p.length]; if (s.p.length < 3) break; y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); if (p[1] !== q[1]) E.push([p[0], p[1], q[0], q[1], q[1] > p[1] ? 1 : -1]); }
    if (!E.length) return; const path = new Path2D(), H = this.canvas.height, Wc = this.canvas.width; let any = false;
    for (let j = Math.max(0, Math.floor(y0 / g)), end = Math.min(Math.ceil(H / g), Math.ceil(y1 / g)); j < end; j++) {
      const y = (j + .5) * g, X = []; for (const [ax, ay, bx, by, d] of E) if ((ay <= y && by > y) || (by <= y && ay > y)) X.push([ax + (bx - ax) * (y - ay) / (by - ay), d]);
      X.sort((p, q) => p[0] - q[0]); let w = 0, from = 0;
      for (let i = 0; i < X.length; i++) { const was = even ? w & 1 : w !== 0; w += even ? 1 : X[i][1]; const is = even ? w & 1 : w !== 0; if (!was && is) from = X[i][0]; else if (was && !is) { const l = Math.max(0, Math.round(from / g)), r = Math.min(Math.ceil(Wc / g), Math.round(X[i][0] / g)); if (r > l) { path.rect(l * g, j * g, (r - l) * g, g); any = true; } } }
    }
    if (!any && x1 - x0 > .5 && x1 - x0 < g * 3 && y1 - y0 < g * 3) path.rect(Math.floor((x0 + x1) / 2 / g) * g, Math.floor((y0 + y1) / 2 / g) * g, g, g);      // (too small to cover the middle of a square: still one square)
    paint(path);
  };
  ctx.stroke = function (a) {
    if (plain || typeof a === 'object') return N.stroke.apply(this, arguments);
    const g = size(), m = this.getTransform(), n = Math.max(1, Math.round(this.lineWidth * Math.hypot(m.a, m.b) / g)), o = (n - 1) / 2, path = new Path2D(), H = this.canvas.height, Wc = this.canvas.width; let last = '';
    const dot = (x, y) => { const i = Math.floor(x / g - o), j = Math.floor(y / g - o), k = i + ',' + j; if (k === last) return; last = k; if (i + n < 0 || j + n < 0 || i * g > Wc || j * g > H) return; path.rect(i * g, j * g, n * g, n * g); };
    for (const s of subs) { const L = s.closed ? s.p.concat([s.p[0]]) : s.p; for (let i = 1; i < L.length; i++) { const [ax, ay] = L[i - 1], [bx, by] = L[i], steps = Math.min(2000, Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) / (g * .5)))); for (let k = 0; k <= steps; k++) dot(ax + (bx - ax) * k / steps, ay + (by - ay) * k / steps); } }
    paint(path, this.strokeStyle);
  };
};
