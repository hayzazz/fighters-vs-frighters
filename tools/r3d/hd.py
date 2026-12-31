"""The renderer: a posed 3D model -> clean pixel art, one pixel per unit. Everything is worked out at R times its size (light, contact shadows, a rim of light), then every pixel goes to the part that fills most of it."""
import math
import cv2
import numpy as np
from PIL import Image
from core import LIGHT, shade_ramp, _lib
cv2.setNumThreads(1)
TH = (-.30, .14, .62, .90)      # where one step of a colour gives way to the next
RIM = np.array((.80, .42, -.10)); RIM /= np.linalg.norm(RIM)
OUT = np.array((20., 15, 26))
ss_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(c)
def scaled(P, R):
    P = np.array(P, np.float32); t = P[:, 0].astype(int); P[:, 4] *= R; P[:, 24:28] *= R
    for k, cols in {0: (*range(5, 8), *range(17, 20)), 2: (*range(5, 8), *range(17, 21)), 1: range(5, 13), 3: range(5, 15)}.items():
        m = t == k
        for c in cols: P[m, c] *= R
    return P
class Z:
    """what the painters (eyes, mouths, stitches) draw on. All positions in fine pixels, R = fine pixels per unit"""
    def __init__(z, sc, col, mat, grp, dep, ink, R, ox, oy): z.sc, z.col, z.mat, z.grp, z.dep, z.ink, z.R, z.ox, z.oy = sc, col, mat, grp, dep, ink, R, ox, oy
    def fr(z, p): q = z.sc.pt(p); return q[0] * z.R + z.ox, z.oy - q[1] * z.R
    def win(z, x0, y0, x1, y1):
        h, w = z.grp.shape; x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(w, int(x1) + 1), min(h, int(y1) + 1)
        if x0 >= x1 or y0 >= y1: return None
        Y, X = np.mgrid[y0:y1, x0:x1]; return (slice(y0, y1), slice(x0, x1)), X + .5, Y + .5
    def fill(z, sl, m, c, groups, a=1.0): m = ((np.where(m >= .5, 1., 0.) if CLEAN else m) * a * np.isin(z.grp[sl], list(groups)))[..., None]; z.col[sl] = z.col[sl] * (1 - m) + np.array(hx(c), float) * m
    def poly(z, pts, c, groups, a=1.0, soft=0):
        P = np.array(pts, float); g = 3 + soft * 3; q = z.win(P[:, 0].min() - g, P[:, 1].min() - g, P[:, 0].max() + g, P[:, 1].max() + g)
        if q is None: return
        sl = q[0]; m = np.zeros(z.grp[sl].shape, np.uint8); cv2.fillPoly(m, [np.int32(np.round((P - (sl[1].start, sl[0].start)) * 16))], 255, cv2.LINE_AA, 4); m = m / 255.
        if soft and not CLEAN: m = cv2.GaussianBlur(m, (0, 0), soft)
        z.fill(sl, m, c, groups, a) if not callable(c) else c(sl, m, a)
    def stroke(z, pts, w, c, groups, a=1.0):
        """a brush line; w = one width or one per point"""
        P = np.array(pts, float); w = np.full(len(P), float(w)) if np.isscalar(w) else np.array(w, float); g = w.max() + 2; q = z.win(P[:, 0].min() - g, P[:, 1].min() - g, P[:, 0].max() + g, P[:, 1].max() + g)
        if q is None: return
        sl, X, Y = q; m = np.zeros(X.shape)
        for (ax, ay), (bx, by), wa, wb in zip(P[:-1], P[1:], w[:-1], w[1:]): dx, dy = bx - ax, by - ay; t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1); m = np.maximum(m, np.clip((wa + (wb - wa) * t) / 2 - np.hypot(X - ax - dx * t, Y - ay - dy * t) + .5, 0, 1))
        z.fill(sl, m, c, groups, a)
    def oval(z, x, y, rx, ry, c, groups, a=1.0, soft=0):
        soft = 0 if CLEAN else soft; g = 2 + soft; q = z.win(x - rx - g, y - ry - g, x + rx + g, y + ry + g)
        if q is None: return
        sl, X, Y = q; d = np.hypot((X - x) / rx, (Y - y) / ry); z.fill(sl, np.clip((1 - d) * min(rx, ry) / (1 + soft) + .5, 0, 1), c, groups, a)


N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
def _R(a, d): return np.roll(np.roll(a, d[0], 0), d[1], 1)
def thin(m, keep=None):
    """takes the corner pixels out of one-pixel lines, so that they run diagonally instead of in little steps"""
    m = np.pad(m, 1); ys, xs = np.where(m)
    for y, x in zip(ys, xs):
        u, d, l, r = m[y - 1, x], m[y + 1, x], m[y, x - 1], m[y, x + 1]
        if (u ^ d) and (l ^ r) and not (m[y + (1 if u else -1), x + (1 if l else -1)] or (m[y - 1 if u else y + 1, x - 1 if l else x + 1])): m[y, x] = False
    return m[1:-1, 1:-1]
import os; CLEAN = os.environ.get('LOOK', '1') == '1'      # v88: crisp eyes, no patches of a few pixels, softer lines inside the body, dark figures easier to read. LOOK=0 = as before
FACE = np.array((-.16, .74, -.65)); FACE /= np.linalg.norm(FACE)
SOFT_CHIN = np.array((-.24,.52,-.82))
FLAT = True      # v70: three flat shades of every colour, no grain, no drawn folds. False = the look of v66 to v69 (nine shades, every surface with a pattern of its own)
def three(ramps): return np.stack([a for q in [(ramps[:, 0] * .35 + ramps[:, 1] * .65, ramps[:, 2], ramps[:, 3] * .8 + ramps[:, 4] * .2)] for a in (q[0], q[0], q[1], q[2], q[2])], 1)
def vote_(c, pm, part, pn, R):
    """painted eyes: a pixel is one colour or the other, never a mixture"""
    P = part.copy(); a = (pn >= .5 * R * R).astype(float)[..., None]
    for y, x in zip(*np.where(pn > 0)): q, n = np.unique(np.rint(c[y, x][pm[y, x]]).astype(int), axis=0, return_counts=True); P[y, x] = q[n.argmax()]
    return P, a
def lift(r):
    """nearly black colours: still dark, but their three shades lie further apart"""
    r = r.copy()
    for m in r:
        l = m[2].mean()
        if l < 62: k = (62 - l) / 62; m[2] += (m[2] * .55 + 5) * k; m[3:] += (m[3:] * .45 + 14) * k
    return r
def islands(K, M, G, S, keep, n):
    """a patch of colour that is only a few pixels big goes to what lies round it"""
    for _ in range(2):
        for k in np.unique(K[S]):
            c, L, st, _c = cv2.connectedComponentsWithStats((K == k).astype(np.uint8), connectivity=8)
            for i in range(1, c):
                if st[i, 4] >= (4 if k // 64 % 2 else n): continue
                x, y, w, h = st[i, :4]; sl = (slice(max(0, y - 1), y + h + 1), slice(max(0, x - 1), x + w + 1)); m = L[sl] == i
                if keep[sl][m].any(): continue
                ring = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~m & S[sl]
                if ring.sum() < 3: continue
                same = ring & (G[sl] == G[sl][m][0]); ring = same if same.any() else ring; v, q = np.unique(K[sl][ring], return_counts=True); v = v[q.argmax()]; K[sl][m] = v
    return K
def smooth_normals(nr, grp, dep, R):
    """no polygon edges: the light runs round every part as if it were turned on a lathe. Only pixels of the same part that lie next to each other in depth are mixed"""
    out = nr.copy(); n = np.ones(grp.shape); h, w = grp.shape
    for d in (R * .75, R * 1.6, R * 2.6):
        for k in range(8):
            a = math.pi / 4 * k + d; dy, dx = int(round(math.sin(a) * d)), int(round(math.cos(a) * d)); y0, y1, x0, x1 = max(0, dy), min(h, h + dy), max(0, dx), min(w, w + dx); A = (slice(y0, y1), slice(x0, x1)); B = (slice(y0 - dy, y1 - dy), slice(x0 - dx, x1 - dx))
            m = (grp[A] == grp[B]) & (grp[A] >= 0) & (np.abs(dep[A] - dep[B]) < 2.2); out[A] += nr[B] * m[..., None]; n[A] += m
    return out / (np.linalg.norm(out, axis=-1, keepdims=True) + 1e-6)
SEE = dict(flame_=176, flame2_=214)      # v73: materials that let the picture behind them through (alpha); they have no dark line round them
def pixels(sc, mats, W, H, ax, ay, R=4, steps=None, contrast=1.0):
    P = np.array(sc.P, np.float32); s0 = P[P[:, 3] == 0]; r = s0[:, 27] + 3
    x0, x1 = max(0, int(ax + (s0[:, 24] - r).min())), min(W, int(ax + (s0[:, 24] + r).max()) + 1); y0, y1 = max(0, int(ay - (s0[:, 25] + r).max())), min(H, int(ay - (s0[:, 25] - r).min()) + 1)
    pw, ph = x1 - x0, y1 - y0; w, h = pw * R, ph * R; ox, oy = (ax - x0) * R, (ay - y0) * R; Q = scaled(sc.P, R); buf = np.zeros((h, w, 8), np.float32); _lib.render(Q, len(Q), w, h, 1, ox, oy, LIGHT.astype(np.float32), buf)
    solid = buf[..., 0] >= 0; mat = np.where(solid, buf[..., 0], 0).astype(int); grp = np.where(solid, buf[..., 1], -1).astype(int); dep = np.where(solid, buf[..., 2] / R, 1e6); nr = buf[..., 3:6].astype(float)
    ramps = np.array([[hx(c) for c in m['ramp']] if 'ramp' in m else shade_ramp(m['c']) for m in mats], float); flat = np.array([bool(m.get('flat')) for m in mats]); shk = np.array([m.get('sh', .62) for m in mats]); wt = np.array([m.get('w', 1.0) for m in mats])
    steps = steps or (1 if FLAT else 2)
    if FLAT: ramps = three(ramps); ramps = lift(ramps) if CLEAN else ramps; nr = smooth_normals(nr, grp, dep, R)
    # ---- light
    shadow = cv2.GaussianBlur(buf[..., 6], (0, 0), .5 * R); dl = nr @ LIGHT; fm_ = np.isin(grp, list(getattr(sc, 'faces', ()))) if CLEAN else None; dl = np.where(fm_, nr @ (SOFT_CHIN if getattr(sc,"soft_chin",False) else FACE), dl) if CLEAN else dl; val = dl - shk[mat] * shadow * np.clip(.4 + dl, 0, 1); f = solid.astype(np.float32); d0 = np.where(solid, dep, 0).astype(np.float32); ao = np.zeros((h, w))
    for sg, k in ((1.6 * R, .05), (4.5 * R, .022)): b = cv2.GaussianBlur(d0, (0, 0), sg) / (cv2.GaussianBlur(f, (0, 0), sg) + 1e-4); ao += np.clip((d0 - b) * k, 0, .22)
    fres = np.clip(1 + nr[..., 2], 0, 1); rim = ss_(.45, .85, fres) * ss_(.2, .8, nr @ RIM) * (1 - .6 * shadow); val = val - ao * 1.4 + rim * .55
    if CLEAN and getattr(sc,'soft_chin',False):
        val = np.where(fm_,np.minimum(val*.85+.085,.57+np.clip(nr[...,1]-.04,0,1)*.65),val)
    idx = np.interp(val, (-.62, TH[0], TH[1], TH[2], TH[3], 1.12), (0, .5, 1.5, 2.5, 3.5, 4)); idx = np.where(flat[mat], 2., idx)
    sf = getattr(sc, 'surf', None) if not FLAT else None; tone = np.zeros((h, w), np.float32)      # tone = the surface itself (creases, fur, grain), kept apart from the light so that it stays crisp
    if sf: _lib.surfaces(Q, len(Q), w, h, R, ox, oy, sf[2], sf[0], sf[1], buf, tone)
    m2 = mat.copy(); cloth = np.array([k in (1, 2) for k in sc.surf[0][:len(mats)]]) if FLAT and getattr(sc, 'surf', None) else np.zeros(max(len(mats), 1), bool); dark = np.zeros((h, w), bool); iV = sc.VM.T
    for groups, fn in sc.tex:
        ys, xs = np.where(np.isin(grp, list(groups)))
        if not len(ys): continue
        q = np.stack([(xs + .5 - ox) / R, (oy - ys - .5) / R, dep[ys, xs]], 1); wp = ((q - sc.V0 @ sc.GT) @ iV.T) / sc.S; v = np.asarray(fn(wp, nr[ys, xs] @ iV.T)); v = np.where((v < 0) & ((v != -2) | cloth[mat[ys, xs]]), 0, v) if FLAT else v; tone[ys, xs] += 1.15 * (v == -3) - .95 * (v == -1) + .55 * (v == -5) - .55 * (v == -4); dark[ys, xs] = np.where(v != 0, v == -2, dark[ys, xs]); m2[ys, xs] = np.where(v > 0, v, m2[ys, xs])
    # ---- painted details (faces) are drawn large on a flat copy, then reduced
    def shade(m, i): a = np.clip(np.floor(i), 0, 3).astype(int); t = (i - a)[..., None]; return ramps[m, a] * (1 - t) + ramps[m, a + 1] * t
    base = shade(m2, np.clip(np.rint((idx + tone) * steps) / steps, 0, 4)); col = base.copy(); z = Z(sc, col, m2, grp, dep, np.zeros((h, w), bool), R, ox, oy); [f_(z) for f_ in getattr(sc, 'hd', ())]; col = z.col; paint = np.abs(col - base).max(-1) > 5
    # ---- every pixel goes to the part that fills most of it
    blk = lambda a: a.reshape(ph, R, pw, R, *a.shape[2:]).swapaxes(1, 2).reshape(ph, pw, R * R, *a.shape[2:])
    cov = cv2.resize(cv2.GaussianBlur(f, (0, 0), .42 * R), (pw, ph), interpolation=cv2.INTER_AREA); S = cov >= .47; n4 = sum(_R(S, d).astype(int) for d in N4); n8 = n4 + sum(_R(S, d).astype(int) for d in ((1, 1), (1, -1), (-1, 1), (-1, -1))); S &= (n4 >= 2) | (n4 == 1) & (n8 < 3); S |= sum(_R(S, d).astype(int) for d in N4) == 4
    key = blk(np.where(solid, grp * 128 + m2 + 64 * dark, -1)); hit = key >= 0; S &= hit.any(-1); vote = np.zeros(key.shape)
    for k in range(R * R): vote[..., k] = np.where(hit[..., k], (key == key[..., k:k + 1]).sum(-1) * wt[np.maximum(key[..., k], 0) % 64], 0)
    best = np.take_along_axis(key, vote.argmax(-1)[..., None], -1)[..., 0]; same = (key == best[..., None]) & hit; n_ = np.maximum(same.sum(-1), 1); best = islands(np.where(S, best, -1), None, np.where(S, best // 128, -1), S, np.isin(best // 128, list(getattr(sc, 'faces', ()))) | flat[np.maximum(best, 0) % 64], 6) if CLEAN else best; same = (key == best[..., None]) & hit; same = np.where(same.any(-1)[..., None], same, hit); n_ = np.maximum(same.sum(-1), 1); M = np.where(S, best % 64, 0); G = np.where(S, best // 128, -1); K = np.where(S, best, -1); D = (best // 64 % 2 == 1) & S
    dp = np.where(S, (np.where(same, blk(dep), 0)).sum(-1) / n_, 1e6); i1 = (blk(idx) * same).sum(-1) / n_; t1 = (blk(tone) * same).sum(-1) / n_; N = (blk(nr) * same[..., None]).sum(2); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-6
    # ---- shading in clean steps
    eq = [(_R(K, d) == K) & S for d in N4]; i1 = (i1 * 2 + sum(np.where(e, _R(i1, d), 0) for e, d in zip(eq, N4))) / (2 + sum(e.astype(int) for e in eq)); bd = np.clip(np.rint(i1 * steps), 0, 4 * steps).astype(int)
    for _ in range(3):
        bs = [_R(bd, d) for d in N4]; k = sum(e.astype(int) for e in eq); own = sum((e & (b == bd)).astype(int) for e, b in zip(eq, bs)); av = sum(np.where(e, b, 0) for e, b in zip(eq, bs)) / np.maximum(k, 1); bd = np.where(S & (k >= 2) & (own <= (k >= 4)), np.rint(av).astype(int), bd)
    td = np.rint(t1 * steps * 1.1).astype(int); own = sum((e & (_R(td, d) == td)).astype(int) for e, d in zip(eq, N4)); td = np.where((own == 0) & (np.abs(td) < 2), 0, td); bd = np.clip(bd + td, 0, 4 * steps)      # single specks are dropped
    out = shade(M, np.where(flat[M], 2., bd / steps)); out = np.where(D[..., None], ramps[M, 0] * (.80 if CLEAN else .62), out)
    pm = blk(paint) & (blk(np.where(solid, grp, -1)) == G[..., None]) & S[..., None]; pn = pm.sum(-1); part = np.where((pn > 0)[..., None], (np.where(pm[..., None], blk(col), 0)).sum(2) / np.maximum(pn, 1)[..., None], 0); a = (pn / (R * R))[..., None]; part, a = vote_(blk(col), pm, part, pn, R) if CLEAN and not getattr(sc, 'softface', False) else (part, a); out = np.where(pn[..., None] > 0, out * (1 - a) + part * a, out)
    # ---- lines: one pixel, on the farther surface, no steps
    ink = np.zeros((ph, pw), bool); slope = np.hypot(N[..., 0], N[..., 1]) / (np.abs(N[..., 2]) + .12)
    for d in N4: o = _R(S, d) & S; dz = dp - _R(dp, d); ink |= o & (((_R(G, d) != G) & (dz > .9 + .5 * slope)) | (dz > 6 + 1.5 * slope))
    ink = thin(ink); c = cv2.connectedComponentsWithStats(ink.astype(np.uint8), connectivity=8); ink = (c[2][:, 4] > 2)[c[1]] & ink if c[0] > 1 else ink; ink &= pn < .5 * R * R
    for g, soft in getattr(sc, 'softline', {}).items(): m = ink & (cv2.dilate((G == g).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & np.isin(G, soft); out[m] = ramps[M[m], 0] * .8 + ramps[M[m], 1] * .2; ink &= ~m
    out[ink] = ramps[M[ink], 0] * (.66 if CLEAN else .46) + np.array((6, 4, 10))
    if CLEAN:
        dk = (ramps[M, 2].mean(-1) < 60) & (np.ptp(ramps[M, 2], axis=-1) < 26); ed = np.zeros((ph, pw), bool)
        for d in ((1, 0), (0, 1)): ed |= S & (_R(ink, d) & (_R(dp, d) > dp + .9) | ~_R(S, d))      # thin light edge on the lit side of dark parts
        ed &= dk & ~ink & ~np.isin(G, list(getattr(sc, 'faces', ()))) & (pn == 0); q_ = cv2.connectedComponentsWithStats(ed.astype(np.uint8), connectivity=8); ed &= (q_[2][:, 4] >= 7)[q_[1]]; out[ed] = ramps[M[ed], 4]
        fa = np.isin(G, list(getattr(sc, 'far', ()))) & S; out[fa] = out[fa] * np.array((.80, .80, .86))
    see = np.array([SEE.get(m.get('n'), 255) for m in mats])[M]; thin_ = S & (see < 255); ink &= ~thin_; out[thin_] = shade(M, bd / steps)[thin_]
    img = np.zeros((H, W, 4), np.uint8); sub = img[y0:y1, x0:x1]; sub[S, :3] = np.clip(np.rint(out[S]), 0, 255); sub[S, 3] = see[S]; dpf = np.full((H, W), 1e6); dpf[y0:y1, x0:x1] = dp
    if sc.px:      # faces painted pixel by pixel
        full = lambda a, v: (lambda q: (q.__setitem__((slice(y0, y1), slice(x0, x1)), a), q)[1])(np.full((H, W), v, a.dtype)); fr1 = lambda p: (lambda q: (q[0] + ax, ay - q[1], q[2]))(sc.pt(p)); MF, GF, IF = full(M, -1), full(G, -1), full(ink, False); [f_(img, MF, GF, dpf, fr1, IF) for f_ in sc.px]
    fr = lambda p: (lambda q: (q[0] + ax, ay - q[1], q[2]))(sc.pt(p))
    for a_, b_, c_ in sc.lines:
        p, q = np.array(fr(a_)), np.array(fr(b_)); n = int(max(abs(q - p)[:2])) + 1
        for t in np.linspace(0, 1, n + 1):
            x, y, zz = p + (q - p) * t; x, y = int(x), int(y)
            if 0 <= x < W and 0 <= y < H and zz < dpf[y, x]: img[y, x] = (*c_, 255)
    if getattr(sc, 'cut', None) is not None: img[int(ay - sc.cut):] = 0      # (climbing out of a hole: nothing below the ground)
    a = img[..., 3] > 0; o = a.copy()
    for d in N4: o |= _R(a, d)
    o &= ~a; nb = np.zeros((H, W, 3)); cn = np.zeros((H, W))
    for d in N4: m = _R(a, d); nb += np.where(m[..., None], _R(img[..., :3].astype(float), d), 0); cn += m
    img[o, :3] = np.clip(OUT * .62 + nb[o] / cn[o][:, None] * .09, 0, 255); img[o, 3] = 255; fo = o & ~sum(_R(img[..., 3] == 255, d) & _R(a, d) for d in N4).astype(bool) if thin_.any() else None; fo is not None and (img.__setitem__((fo, slice(0, 3)), (nb[fo] / cn[fo][:, None] * .8).astype(np.uint8)), img.__setitem__((fo, 3), 96)); im = Image.fromarray(img, 'RGBA')      # the outline: one pixel, dark, with a hint of the colour it goes round
    if sc.under:
        u = Image.new('RGBA', im.size, (0, 0, 0, 0)); [u.alpha_composite(f_(im.size, fr)) for f_ in sc.under]; u.alpha_composite(im); im = u
    for f_ in sc.over: im.alpha_composite(f_(im.size, fr))
    return im
