"""The second look of every fighter ("Variant" on the cards): other clothes, hair, colours and effects on the same body, in the same poses.
Everything the game measures (body size, reach) is copied from the normal look, so nothing changes but the picture. Sheets are called <name>_v."""
import math, colorsys
import numpy as np
from core import *
import outfits, heads, styles as Y
UP = V(0, 1, 0); K = dict
# ------------------------------------------------------------------------------------------------ effect colours: fire turned green, holy gold turned red. js/game.js does the same to everything it paints itself (HUES)
def hue(im, kind):
    from PIL import Image
    a = np.array(im.convert('RGBA')); c = a[..., :3].astype(float) / 255; mx, mn = c.max(-1), c.min(-1); d = mx - mn; s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0); r, g, b = c[..., 0], c[..., 1], c[..., 2]; dd = np.maximum(d, 1e-6)
    h = np.where(mx == r, ((g - b) / dd), np.where(mx == g, 2 + (b - r) / dd, 4 + (r - g) / dd)) * 60; h = np.where(h > 180, h - 360, h)
    if kind == 'b': on = (s > .10) & (h > 12) & (h < 72); h2 = 206 + (h - 45) * .35; s2 = np.minimum(1, s * 1.08); v2 = mx
    elif kind == 'p': on = (s > .10) & (h > -42) & (h < 30); h2 = 272 + h * .4; s2 = s * .92; v2 = np.minimum(1, mx * 1.04)
    elif kind == 'g': on = (s > .10) & (h > -24) & (h < 72); h2 = 128 - .85 * h; s2, v2 = s, mx * np.where(h < 12, .86, .97)
    else: on = (s > .10) & (h > 12) & (h < 72); h2 = (h - 45) * .2; s2 = np.minimum(1, s * 1.12 + .10); v2 = mx * .94
    h2 = np.mod(h2, 360) / 60; i = np.floor(h2).astype(int) % 6; f = h2 - np.floor(h2); p, q, t = v2 * (1 - s2), v2 * (1 - s2 * f), v2 * (1 - s2 * (1 - f)); R = np.choose(i, [v2, q, p, p, t, v2]); G = np.choose(i, [t, v2, v2, q, p, p]); B = np.choose(i, [p, p, t, v2, v2, q])
    for k, X in enumerate((R, G, B)): a[..., k] = np.where(on, np.clip(np.rint(X * 255), 0, 255), a[..., k])
    return Image.fromarray(a, 'RGBA')
def dynamite(s, m, o, v, ph=0):      # three red sticks tied together, the fuse burning
    v = norm(v); e = norm(np.cross(v, V(0, 0, 1))); w = np.cross(v, e)
    for x, z in ((-1, .55), (1, .55), (0, -.95)): q = o + e * x * 2.1 + w * z * 1.9; s.group(.5); s.cone(m('tnt'), q - v * 5.6, q + v * 5.6, 2.15)
    s.group(); s.ring(m('fuse'), o - v * 1.2, v, 4.0, .75); s.ring(m('fuse'), o + v * 1.6, v, 4.0, .75); s.group(); s.chain(m('fuse'), [o + v * 5.4, o + v * 9 + e * 1.4, o + v * 11.5 + e * 4], [.75, .7, .65]); s.group(); s.ell(m('spark_'), o + v * 12 + e * 4.6, (1.7, 1.7, 1.7))
def dress(sc, kind):      # every painted light around the body (trails, flames, glows) goes through hue()
    for L in (sc.under, sc.over): L[:] = [(lambda *a, f=f, **k: hue(f(*a, **k), kind)) for f in L]
# ------------------------------------------------------------------------------------------------ small helpers
def _pad(b, sd, a, el, mt, rim, sizes, lift=0, spike=None):
    """a shoulder guard of overlapping plates that rides on the arm"""
    s, m = b.s, b.m; u = norm(el - a); n = norm(norm(b.T @ V(.04, .78, sd * .62)) - u * .22); F = frame_from(n, u)
    for k, (q, r) in enumerate(sizes): s.group(.5); o = a + n * (2.6 + k * 1.0 + lift) + u * q; s.ell(m(mt), o, (4.4, 3.4, r), F); s.group(); s.ell(m(rim), o + u * 2.6 - n * .5, (3.6, .8, r * .97), F)
    if spike: e = a + n * (6.4 + lift) - u * 1.4; s.group(); s.cone(m(spike), e, e + norm(n + V(0, .45, sd * .2)) * 8.6, 2.5, .3)
# ------------------------------------------------------------------------------------------------ JOHN: a knight in full plate, bare-headed, with a golden sword
def platemail(b):
    """polished plate over mail: a ridged breastplate, a belly of narrow lames, a gorget, hinged tassets over the hips, knee cops, gold rims"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel
    s.group(2.4); s.ell(m('plate'), tl(.8, 15.6, 0), (8.8, 8.2, 10.6), T); s.cone(m('plate'), tl(8.8, 20.0, 0), tl(9.4, 10.6, 0), 1.6, 1.2)
    for k, y in enumerate((8.6, 6.0, 3.6)): s.group(.4); s.ell(m('plate'), tl(.6, y, 0), (8.2 - k * .2, 1.9, 9.6 - k * .3), T)
    s.group(); s.ell(m('gold'), tl(.4, 1.6, 0), (8.6, 1.5, 9.7), T); s.group(); s.box(m('gold'), tl(8.8, 1.6, 0), (.9, 2.0, 2.2), T, .6)
    s.group(.8); s.cone(m('plate'), tl(-.6, 22.8, -3.6), tl(-.6, 22.8, 3.6), 6.2); s.group(); s.chain(m('gold'), [tl(5.0, 22.0, -6.0), tl(7.6, 20.6, 0), tl(5.0, 22.0, 6.0)], [.9] * 3)
    g0 = s.g + 1
    for z, kn in ((-1, b.knees[0]), (1, b.knees[1])):      # tassets
        f = V(max(-2, (kn[0] - p[0]) * .45), 0, 0)
        for k in range(3): s.group(.4); o = p + H @ V(1.6, -3.2 - k * 3.6, z * (6.6 + k * .7)) + f * (.3 + k * .35); s.ell(m('plate'), o, (6.9, 2.7, 5.2), H)
        s.group(); s.ell(m('gold'), p + H @ V(1.6, -12.6, z * 8.2) + f * 1.1, (6.4, .8, 4.8), H)
    s.shift(set(range(g0, s.g + 1)), -3 * b.k)
    s.group(1.2); s.cone(m('mail'), p + H @ V(-1, 1, 0), p + H @ V(-1.4, -9.5, 0), 7.4, 9.0)
    for sd in (-1, 1): hip, kn, an, F = b.leg[sd]; d = norm(norm(an - kn) + norm(hip - kn)); s.group(.5); fw = V(1, .15, 0); s.ell(m('plate'), kn + fw * 2.6, (4.6, 4.6, 5.2)); s.group(); s.ell(m('gold'), kn + fw * 6.0, (1.0, 1.5, 1.5))
def platearm(b, sd, a, el): _pad(b, sd, a, el, 'plate', 'gold', ((3.6, 5.2), (.6, 5.9), (-2.4, 6.2)), .4); s, m = b.s, b.m; s.group(.6); s.ell(m('plate'), el, (4.6, 4.4, 4.6))
# ------------------------------------------------------------------------------------------------ JANE: the frontier look she started with
def janevest(b):
    s, m, tl, T, p, H = b.s, b.m, b.tl, b.T, b.pel, b.H; s.group(1.5)
    for z in (-1, 1): s.cone(m('vest'), tl(1.2, 19.5, z * 6.8), tl(2.2, 7, z * 6.6), 5.6, 5.4)
    s.cone(m('vest'), tl(-2, 18, 0), tl(-2, 7, 0), 7.4, 7.2); s.group(1); s.cone(m('red'), tl(-1, 23.5, -5), tl(-1, 23.5, 5), 5.2); s.cone(m('red'), tl(5, 23, 0), tl(7.6, 18, 0), 3.8, .8); s.group()
    for i in range(5): s.cone(m('gold'), tl(8.0 - i * .4, 4.6, -3.4 - i * 1.7), tl(8.0 - i * .4, 1.6, -3.4 - i * 1.7), .9)
    s.group(); s.box(m('leather'), tl(1, -1.5, -10.5), (3.6, 4.6, 2.2), T, 1.3)
def cowboy(b):
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b, ears=True); sw, lag = b.g('sway'), b.g('lag')
    s.group(1.4); s.ell(m('hair'), hl(-2.0, 1.6, 0), (15.6, 14.4, 15.6), HR); s.ell(m('hair'), hl(16, -8.6, 0), (15, 15.6, 17.4), HR, op=1)
    for a, c, r in [((13, 10, -7), (15.2, 3.0, -9.6), 2.7), ((13.6, 10.5, 0), (16.2, 4.6, -3.6), 2.8), ((13, 10, 6), (15.2, 4.6, 7.4), 2.7), ((9, 6, -12), (9.6, -7.5, -14.2), 2.6), ((9, 6, 12), (9.8, -6, 13.6), 2.4)]: s.cone(m('hair'), hl(*a), hl(*c), r, .8)
    s.group(1.5); t = [hl(-13, -3, 0), hl(-20 - lag * .4, -3, sw * .5), hl(-23 - lag * .9, -13 + lag * .5, sw), hl(-21 - lag * 1.3, -23 + lag * .9, sw * 1.4)]; s.chain(m('hair'), t, [4.0, 5.6, 5.0, .9]); s.group(); s.ell(m('red'), t[0] * .55 + t[1] * .45, (3.4, 3.8, 3.8), HR)
    B = HR @ rz(7); s.group(1.2); s.ell(m('hat'), hl(-1, 8.8, 0), (26.5, 2.0, 22.5), B)
    for z in (-1, 1): s.cone(m('hat'), hl(-13, 9.6, z * 17), hl(12, 12.2, z * 17), 2.4, 2.0)
    s.group(2); s.cone(m('hat'), hl(-1.5, 9.5, 0), hl(-2.4, 15, 0), 14.4, 12.6); s.box(m('hat'), hl(-3.4, 31.0, 0), (24, 9.2, 24), B @ rz(-3), 1.0, op=1, k=1.2)
    s.group(); s.ell(m('band'), hl(-1.6, 12.0, 0), (15.6, 2.4, 15.6), B); s.group(); s.ell(m('gold'), hl(13.8, 13.6, -1), (1.6, 2.6, 2.6), HR)
# ------------------------------------------------------------------------------------------------ JONES: high priest of Egypt
def priestly(b):
    """bare to the waist under a broad collar of gold and lapis, a long pleated linen kilt with a purple sash, a leopard skin over one shoulder"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; lag, sw = b.g('lag'), b.g('sway'); air = b.g('flip') or b.g('gy') or max(a[1] for a in b.ank) > 16; n = 18; L = 25 if not air else 18
    s.group(1.4)      # his chest
    for z in (-1, 1): s.ell(m('skin'), tl(4.0, 15.4, z * 4.2), (4.2, 3.8, 4.4), T)
    s.group(1.2); s.cone(m('spot'), tl(1.0, 22.6, -8.0), tl(6.4, 11.0, -1.6), 4.4, 4.2); s.cone(m('spot'), tl(6.2, 11.4, -1.4), tl(5.0, 3.0, 5.0), 4.0, 3.2); s.cone(m('spot'), tl(-1, 22.4, -8.0), tl(-6.4, 8, -1.0), 4.4, 4.0); g_ = s.g; c0 = tl(0, 0, 0)
    def f(P, N): d = (P - c0) @ T; u, v = d[:, 2] / 3.1, d[:, 1] / 3.1; i, j = np.floor(u + .5 * np.mod(np.floor(v), 2)), np.floor(v); r = np.hypot(u + .5 * np.mod(j, 2) - i - .5, v - j - .5); return np.where((r < .36) & (r > .13), m('spots'), 0)
    s.tex.append(((g_,), f))
    g0 = s.g + 1; kn = [q[0] - p[0] for q in b.knees]; s.group(.5); hem = []      # the kilt: narrow pleats down to the shins, the front follows the forward knee
    for q in range(n + 1):
        a = 2 * math.pi * q / n; d = V(math.cos(a), 0, math.sin(a)); push = max(0, (kn[0] if d[2] < 0 else kn[1]) * d[0]) * .8 * abs(d[0]); r = 11.9 if q % 2 else 10.9; c = p + H @ (d * r + V(0, -L, 0)) + V(d[0] * push - lag * .3, push * .14, sw * .4); c = V(c[0], max(c[1], 3.4), c[2]) if not air else c; hem.append((p + H @ (d * (8.6 if q % 2 else 8.1) + V(0, 3.4, 0)), c))
    for (a0, c0_), (a1, c1) in zip(hem[:-1], hem[1:]): s.quad(m('kilt'), a0, a1, c1, c0_, .8)
    s.group(); s.chain(m('gold'), [c for _, c in hem], [1.0] * (n + 1)); fx = max(0, max(kn)) * .7
    s.group(.5); s.quad(m('sash'), p + H @ V(9.4, 3.4, -2.6), p + H @ V(9.4, 3.4, 2.6), p + H @ V(13.0, -L + 4, 3.4) + V(fx, 0, 0), p + H @ V(13.0, -L + 4, -3.4) + V(fx, 0, 0), .9); s.group(); s.cone(m('gold'), p + H @ V(13.0, -L + 4, -3.4) + V(fx, 0, 0), p + H @ V(13.0, -L + 4, 3.4) + V(fx, 0, 0), 1.4)
    s.shift(set(range(g0, s.g + 1)), -5 * b.k)
    s.group(.8); s.ell(m('gold'), tl(.4, 2.6, 0), (8.8, 2.4, 9.4), T); s.group(); s.ell(m('gem_'), tl(9.0, 2.6, 0), (1.0, 1.9, 2.0), T)
    s.group(1); s.ell(m('gold'), tl(.6, 19.8, 0), (9.0, 4.4, 11.4), T); g_ = s.g      # the broad collar, ring by ring
    def rings(P, N): d = (P - tl(0, 19.8, 0)) @ T; r = np.hypot(d[:, 0], d[:, 2]) - d[:, 1] * .7; k = np.mod(r, 4.4); return np.where(k < 1.2, m('lapis'), np.where((k > 2.2) & (k < 3.0), m('sash'), 0))
    s.tex.append(((g_,), rings))
def greatcloak(b, L=55, near=1.72, far=2.0, r0=(8.6, 12.6), r1=(24.0, 26.0), trim='trimm'):
    """one great cloak from the shoulders to the ankles: open in front, lined, pushed back by the legs and the wind"""
    s, m, tl, T, p, H, g = b.s, b.m, b.tl, b.T, b.pel, b.H, b.g; N, Q = 25, 13; lie = g('lie'); lag, sw, ph = max(-5, min(13, g('lag'))), g('sway'), g('ph'); lm = max(-6, min(8, g('lift', 0))); G = []
    grounded = min(q[1] for q in b.ank) < 9 and not (lie or g('flip') or g('gy') or g('rot'))
    legs = [(a, c) for sd in (-1, 1) for a, c in ((b.leg[sd][0], b.leg[sd][1]), (b.leg[sd][1], b.leg[sd][2]))]
    for r in range(Q):
        t = r / (Q - 1); row = []; q0 = min(1, t / .35); B_ = T if t < .3 else ry(g('twist') * (1 - t) + g('hip') * t)
        for k in range(N):
            u = k / (N - 1); an = -near + (near + far) * u; e = 1 + .055 * t ** .7 * math.cos(an * 7.5 + ph * .5 + .6); rx, rz_ = r0[0] + (r1[0] - r0[0]) * t ** .8, r0[1] + (r1[1] - r0[1]) * t ** .8
            back = .5 + .5 * math.cos(an); x = -math.cos(an) * rx * e - lag * t * t * (.45 + .6 * back) - 1.5 * t; z = math.sin(an) * rz_ * e + sw * t * t * .8; y = 21.8 - L * t + abs(an) * .5 * (1 - t) + abs(lag) * .5 * t * t * back + lm * t * t
            if lie: x += (-r0[0] * (.72 - .30 * t) - .5 * math.sin(k + r) - x) * lie; z *= 1 + .22 * lie * t
            v = p + (B_ @ V(x, 0, z)) + (T @ V(0, y, 0) if t < .3 else V(0, y, 0) + (T @ V(0, 6, 0) - V(0, 6, 0)) * (1 - t))
            if t > .3 and not lie:      # the legs push the cloth, never go through it
                for a, c in legs:
                    d = c - a; w = max(0, min(1, float((v - a) @ d) / float(d @ d))); o = v - (a + d * w); D_ = float(np.linalg.norm(o)); R_ = 13.5 if g('flip') else 9.6
                    if D_ < R_ or (back > .5 and abs(o[2]) < R_ and o[0] > 0 and abs(o[1]) < 6): v = V((a + d * w)[0] - math.sqrt(max(0, R_ * R_ - min(R_, abs(o[2])) ** 2)) - .5, v[1], v[2]) if back > .35 else v + V(0, 0, (1 if an > 0 else -1) * (R_ - D_))
            if (g('floor') or grounded) and v[1] < 1.4: v = V(v[0] - (1.4 - v[1]) * (.8 if g('floor') else .35), 1.4 + .4 * (r % 2), v[2])      # it gathers on the ground when he crouches
            row.append(v)
        G.append(row)
    for _ in range(2):      # smooth: no kinks where a leg pushes
        A_ = np.array(G); A_[2:-1, :] = (A_[1:-2] + 2 * A_[2:-1] + A_[3:]) / 4; A_[2:, 1:-1] = (A_[2:, :-2] + 4 * A_[2:, 1:-1] + A_[2:, 2:]) / 6; G = [list(r_) for r_ in A_]
    if getattr(b, 'skirt', None):      # and it lies over the tunic
        T_, Y_, hem = b.skirt; n_ = len(T_); dy = Y_[0] - Y_[1]
        for r in range(2, Q):
            for k in range(N):
                v = (G[r][k] - p) @ H; c = int(round(math.atan2(v[2], v[0]) / math.tau * n_)) % n_; y = v[1]
                if y < hem[c] - 3 or y > 6: continue
                w = max(T_[(c + q) % n_, max(0, min(len(Y_) - 1, int(round((Y_[0] - max(y + e, hem[c])) / dy))))] for q in (-1, 0, 1) for e in (-2, 0, 2)) + 2.6; h = math.hypot(v[0], v[2])
                if h < w: v = V(v[0] * w / h, y, v[2] * w / h); G[r][k] = p + H @ v
    s.group(); cg = s.g
    for r in range(Q - 1):
        for k in range(N - 1): s.quad(m('cloak'), G[r][k], G[r][k + 1], G[r + 1][k + 1], G[r + 1][k], .8)
    pts = np.array([q for row in G for q in row]); ang = np.array([-near + (near + far) * k / (N - 1) for _ in range(Q) for k in range(N)]); nor = np.zeros_like(pts); A = np.array(G)
    du = np.gradient(A, axis=1); dv = np.gradient(A, axis=0); nn = np.cross(du, dv).reshape(-1, 3); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
    out = np.stack([-np.cos(ang), 0 * ang, np.sin(ang)], 1); nn *= np.sign((nn * out).sum(1))[:, None]
    def f(P, N_):      # inside = the darker lining; outside = long folds
        i = np.concatenate([((P[j:j + 400, None] - pts[None]) ** 2).sum(-1).argmin(1) for j in range(0, len(P), 400)]) if len(P) else np.zeros(0, int); inside = (N_ * nn[i]).sum(1) < 0
        a, y = ang[i], i // N / (Q - 1); fold = (np.abs(np.mod(a * 2.1 + .25 * np.sin(y * 4) + .2, 1.0) - .5) < .05 + .13 * y) & (y > .22 + .1 * np.sin(a * 9))
        return np.where(inside, m('lining'), np.where(fold, m('cloakd'), 0))
    s.tex.append(((cg,), f))
    if trim: s.group(); s.chain(m(trim), [G[r][0] for r in range(1, Q)], [.95] * (Q - 1)); s.group(); s.chain(m(trim), [G[r][-1] for r in range(1, Q)], [.95] * (Q - 1))
def cloakcap(b, sd, a, el, trim='trimm', n=.62):
    """the cloak falling over the shoulder and the upper arm"""
    s, m = b.s, b.m; r = b.st.get('ar', 4.7); u = norm(el - a); e = a + (el - a) * n; s.group(1.6); s.ell(m('cloak'), a, (r * 1.32, r * 1.3, r * 1.28)); s.cone(m('cloak'), a, e, r * 1.3, r * 1.46)
    if trim: s.group(); s.ring(m(trim), e, u, r * 1.42, .9)
def jacketskirt(b, mt, L=16.5, r=11.6, hem='hem_'):
    """the skirt of a tunic, closed all round. It is laid over the legs: every strip of cloth runs down from the belt, out over a thigh that is in its way, hangs from there, and ends when its length is used up"""
    s, m, p, H = b.s, b.m, b.pel, b.H; n, rows, lag = 36, 9, b.g('lag'); A = np.arange(n) * math.tau / n; D = np.stack([np.cos(A), 0 * A, np.sin(A)], 1); Y = np.arange(25.0, -L - 1, -.5); K0 = 44; R_ = np.arange(0, 36, .5); q0 = np.maximum(0, 3 - Y) / (L + 3)      # (row K0 = the belt; above it only a knee that is lifted very high)
    base = 9.0 + (r - 9.0) * q0[None] + (.5 * np.sin(np.arange(n) * 2.2))[:, None] * q0[None] - lag * .22 * D[:, :1] * q0[None] ** 2
    X = (D[:, None, None] * R_[None, None, :, None] + np.array([0, 1, 0]) * Y[None, :, None, None]) @ H.T + p; hit = np.zeros(X.shape[:3], bool); free = hit.copy()
    for hip, kn, an, _ in b.leg.values():
        for a, c, ra, rc, g in ((hip, kn, 7.2, 6.6, 0), (hip * .55 + kn * .45, kn, 6.9, 6.6, 1), (kn, an, 6.6, 7.0, 1)): d = c - a; w = np.clip(((X - a) @ d) / (d @ d), 0, 1); q = np.linalg.norm(X - a - w[..., None] * d, axis=-1) < ra + (rc - ra) * w; hit |= q; free |= q & bool(g)
    far = lambda h: np.where(h, R_[None, None] + .6, 0).max(-1); T_ = np.maximum(far(free), np.minimum(far(hit), base + np.maximum(0, 1 - Y) * .7)); up = np.array([next((k for k in range(K0) if T_[c, k] > 11.5), K0) for c in range(n)]); T_ = np.maximum(base, T_)      # (at the hips themselves the belt keeps it flat)
    for _ in range(3): T_ = np.maximum(T_, (np.roll(T_, 1, 0) + np.roll(T_, -1, 0)) / 2 - .25)      # no creases as sharp as a knife
    for k in range(K0 + 1, len(Y)): T_[:, k] = np.maximum(T_[:, k], T_[:, k - 1] - .12)      # cloth hangs from a knee, it does not tuck in below it
    G = []
    for c in range(n):
        k0 = up[c]; P = np.concatenate([[[base[c, K0], 3.0]], np.stack([T_[c], Y], 1)[k0 + (k0 == K0):]]); u = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); e = np.linspace(0, min(L + 3 + max(0, Y[k0] - 3), u[-1]), rows); x, y = np.interp(e, u, P[:, 0]), np.interp(e, u, P[:, 1]); G.append([p + H @ (D[c] * x[k] + V(0, y[k], 0)) for k in range(rows)])
    b.skirt = (T_, Y, np.array([float(((q[-1] - p) @ H)[1]) for q in G])); G.append(G[0]); s.group(1.0); g0 = s.g
    for U, W in zip(G, G[1:]):
        for k in range(rows - 1): s.quad(m(mt), U[k], W[k], W[k + 1], U[k + 1], .9)
    if hem: s.group(); s.chain(m(hem), [q[-1] for q in G], [.95] * len(G))
def wanderer(b):
    """a blue tunic with a broad belt over brown trousers, and over it all the great grey cloak"""
    s, m, tl, T = b.s, b.m, b.tl, b.T; jacketskirt(b, 'top'); greatcloak(b)
    s.group(.8); g0 = s.g; s.ell(m('leather'), tl(.3, 3.4, 0), (9.6, 2.3, 10.2), T); s.group(); s.box(m('silver'), tl(9.9, 3.4, 0), (.9, 2.4, 2.6), T, .6); s.group(.8); s.box(m('leather'), tl(3.2, -.8, -10.4), (3.2, 3.6, 2.0), T, 1.2); s.group(); s.box(m('silver'), tl(3.4, .2, -12.4), (.9, .9, .5), T, .3); s.shift(set(range(g0, s.g + 1)), (-2 if b.g('flip') else -5.5) * b.k)
    s.group(2.4); s.cone(m('cloak'), tl(-1.2, 21.8, -9.2), tl(-1.2, 21.8, 9.2), 6.6); s.cone(m('cloak'), tl(-2, 18.4, -9.8), tl(-2, 18.4, 9.8), 6.0)      # over his shoulders
    for z in (-1, 1): s.ell(m('cloak'), tl(4.4, 19.4, z * 9.4), (4.8, 6.6, 4.8), T)
    for z in (-1, 1): s.group(); s.ell(m('silver'), tl(8.6, 19.0, z * 5.6), (1.4, 2.2, 2.2), T)
def wizard(b):
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b, ears=True); sw, lag = b.g('sway'), b.g('lag'); ang = b.g('angry')
    s.group(2); s.ell(m('hair'), hl(-3.5, 0, 0), (14.6, 16, 15.6), HR); s.cone(m('hair'), hl(-9, -4, -5), hl(-13 - lag * .5, -24, -7 + sw * .3), 7.5, 2.6); s.cone(m('hair'), hl(-9, -4, 5), hl(-13 - lag * .5, -24, 7 + sw * .3), 7.5, 2.6); s.ell(m('hair'), hl(15, -4, 0), (14, 18, 17.4), HR, op=1)
    s.group(2.4); bx = lag * -.25; s.ell(m('hair'), hl(7.0, -13.2, 0), (9.6, 6.2, 11.6), HR); s.cone(m('hair'), hl(9.0, -15, 0), hl(12 + bx, -25, sw * .3), 8.4, 5.2); s.cone(m('hair'), hl(12 + bx, -25, sw * .3), hl(13.6 + bx * 1.8, -34, sw * .8), 5.0, .9)      # one full beard, down to his chest
    for z in (-1, 1): s.cone(m('hair'), hl(6, -8, z * 11.6), hl(3.6, .5, z * 14.2), 3.2, 1.6)
    b.face_groups.append(s.g); s.group(1.0)
    for z in (-1, 1): s.chain(m('hair'), [hl(16.2, -7.6, z * .8), hl(16.4, -8.4, z * 5), hl(13.6, -9.4, z * 10), hl(11.4, -8.0, z * 13.4)], [1.7, 2.1, 1.5, .5])
    s.group(.8)
    for z in (-1, 1): s.cone(m('hair'), hl(14.4, 3.0 + (0 if ang else 1), z * 3.2), hl(12.4, 4.0 + (1.6 if ang else 0), z * 9.4), 1.4, .8)
    B = HR @ rz(6) @ rx(4); o = lambda x, y, z: b.hc + B @ V(x, y, z); n = 28; s.group(1.0); W = []      # an old hat: the brim out of true, the crown sagging in thick folds, the tip bent over
    for q in range(n + 1): a = math.tau * q / n; w = 1.5 * math.sin(2 * a + .7) + .8 * math.sin(3 * a + 2.0); W.append((o(-1 + 11 * math.cos(a), 9.6, 10.5 * math.sin(a)), o(-1 + 25.5 * math.cos(a), 8.0 + w, 22.5 * math.sin(a))))
    for (a0, a1), (c0, c1) in zip(W, W[1:]): s.quad(m('hat'), a0, c0, c1, a1, 1.7)
    l1, l2 = lag * .3, lag * .8; c1, c2, c3, c4, c5 = hl(-2.6, 17.0, .6), hl(-7.2 - l1 * .3, 23.4, 1.0 + sw * .1), hl(-4.4 - l1 * .6, 30.2, sw * .3), hl(-15.5 - l1, 35.0, sw * .6), hl(-24.5 - l2, 26.5 - lag * .2, sw)
    s.group(1.6); s.cone(m('hat'), hl(-1.5, 9.5, 0), c1, 14.4, 12.2); g_ = {s.g}; s.group(1.6); s.ell(m('hat'), hl(-3.2, 18.2, .5), (12.9, 3.6, 12.4), HR @ rz(-9)); s.cone(m('hat'), hl(-3.4, 18.6, .5), c2, 11.4, 8.8); g_.add(s.g)
    s.group(1.4); s.ell(m('hat'), c2 + HR @ V(.4, .8, 0), (9.4, 3.0, 9.2), HR @ rz(13)); s.cone(m('hat'), c2, c3, 8.6, 5.6); g_.add(s.g); s.group(1.2); s.cone(m('hat'), c3, c4, 5.7, 3.7); s.cone(m('hat'), c4, c5, 3.6, .8); g_.add(s.g)
    def creases(P, N): d = (P - b.hc) @ HR; x, y, z = d.T; a = np.arctan2(z, x + 3); e = lambda y0, k, w, a0, a1: (np.abs(y - y0 - k * np.sin(a * 1.6 + y0)) < w) & (a > a0) & (a < a1); return np.where(e(15.4, 1.3, .55, -2.4, -.5) | e(14.4, 1.0, .5, .1, 1.6) | e(21.6, 1.4, .55, -1.5, .4) | e(27.2, 1.2, .5, -2.6, -.6), m('hatd'), 0)
    s.tex.append((tuple(g_), creases)); s.group(); s.ell(m('band_'), hl(-1.8, 12.4, 0), (15.9, 2.5, 15.9), B)
def kinghead(b):
    """John's own head and hair, and on it a gold crown: a band with rubies and sapphires, eight points with a ball on each"""
    getattr(heads, Y.JOHN['head'])(b); s, m, hl, HR = b.s, b.m, b.hl, b.HR; B = HR @ rz(5); o = lambda x, y, z: b.hc + B @ np.array((x, y, z), float); R, c, n = 15.0, -1.6, 40; f = lambda t, y, r=0.: o(c + (R + r) * math.cos(t), y, (R + r) * .97 * math.sin(t)); s.group(.6)
    P = [(f(t, 8.4), f(t, 12.6, .5)) for t in np.linspace(0, math.tau, n + 1)]; [s.quad(m('gold'), P[k][0], P[k + 1][0], P[k + 1][1], P[k][1], 1.3) for k in range(n)]
    for k in range(8):
        t = math.tau * k / 8 + .16; w = .27; A, Q, T_ = f(t - w, 12.2, .5), f(t + w, 12.2, .5), f(t, 19.8, 2.2); s.tri(m('gold'), A, Q, T_, 1.2); s.ell(m('gold'), T_, (1.9, 1.9, 1.9))
    s.group(.2)
    for k in range(8): t = math.tau * k / 8 + .16; s.ell(m('ruby_' if k % 2 else 'saph_'), f(t, 10.6, 1.2), (1.9, 1.9, 1.9))
def priesthead(b):
    """straight black hair cut level at the shoulders and over the brow, a gold band with a rearing cobra, gold rings at the ends of the locks"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b, ears=False); sw, lag = b.g('sway'), b.g('lag')
    s.group(1.6); s.ell(m('hair'), hl(-2.2, 3.0, 0), (15.4, 14.8, 15.4), HR); s.ell(m('hair'), hl(17.2, -7.4, 0), (15.4, 15.4, 16.6), HR, op=1)
    s.group(.5)      # the fringe, cut in one straight line
    for z in (-10.4, -7.2, -4.0, -.8, 2.4, 5.6, 8.8): x = 14.6 - z * z * .034; s.cone(m('hair'), hl(x - 5.2, 13.2, z * .9), hl(x, 6.2, z), 2.6, 2.1)
    for z in (-1, 1):      # the long sides
        for x, zz, y, r in ((6.4, 13.6, -13.6, 2.5), (2.6, 14.8, -15.2, 2.9), (-1.8, 14.8, -16.0, 3.0), (-6.4, 13.0, -16.4, 3.1), (-10.6, 9.6, -16.6, 3.2)):
            s.group(.4); e = hl(x, y, z * zz) - V(lag * .55, -lag * .1, -sw * .4); s.chain(m('hair'), [hl(x * .8, 9, z * zz * .8), hl(x, -2, z * zz) - V(lag * .1, 0, 0), e], [r, r * 1.05, r * .92])
            s.group(); s.cone(m('gold'), e, e + V(0, 1.7, 0), r * .98)
    for z in (-5, 0, 5): s.group(.4); s.chain(m('hair'), [hl(-10, 8, z), hl(-15, -3, z) - V(lag * .2, 0, 0), hl(-14.6, -16.6, z) - V(lag * .8, -lag * .2, -sw * .5)], [4.4, 4.4, 3.4])
    B = HR @ rz(4); s.group(); s.ell(m('gold'), hl(-1.0, 8.6, 0), (16.6, 1.9, 16.4), B); s.group(.5); s.chain(m('gold'), [hl(15.4, 8.8, 0), hl(18.4, 11.6, 0), hl(16.8, 15.2, 0), hl(19.6, 17.0, 0)], [1.6, 1.7, 1.8, 1.0]); s.group(); s.ell(m('gem_'), hl(17.4, 9.2, 0), (1.0, 1.4, 1.4), HR)
def priestarm(b, sd, a, el):
    h = b.arm[sd][2]; s, m = b.s, b.m; r = b.st.get('ar', 5); u = norm(el - a); d = norm(h - el); s.group(.5); s.cone(m('gold'), a + u * 7.0, a + u * 9.6, r * 1.06); s.group(.5); s.cone(m('gold'), h - d * 7.4, h - d * 3.0, r * .98, r * .92); s.group(); s.ring(m('lapis'), h - d * 5.2, d, r * 1.0, .8)
# ------------------------------------------------------------------------------------------------ JAGGY: gone wild
def hairychest(b):
    """nothing above his belt but muscle and a great deal of brown hair: chest, belly, shoulders"""
    outfits.muscle(b); s, m, tl, T = b.s, b.m, b.tl, b.T; lag = b.g('lag'); c0 = tl(0, 0, 0); g_ = (b.body_g, s.g)
    def f(P, N): d = (P - c0) @ T; x, y, z = d.T; w = np.where(y > 11.5, 2.4 + 6.2 * np.exp(-((y - 17.0) / 4.0) ** 2), 1.7 + .2 * np.maximum(0, 6 - y)); j = .9 * np.sin(y * 3.1 + z * 1.7) + .7 * np.sin(z * 4.3 - y * 1.3); front = (x > 1) & (np.abs(z) < w + j) & (y < 21.5 + j * .5); back = (x < -2) & (y > 14 + 1.4 * j) & (np.abs(z) < 8); return np.where(front | back, m('chesth'), 0)
    s.tex.append((g_, f)); s.group(.5)
    for x, y, z in ((9.2, 19.6, -3.0), (9.8, 18.6, 1.2), (9.6, 17.0, 4.4), (10.0, 15.6, -1.4), (9.4, 16.2, -5.0), (8.6, 12.4, .6)): o = tl(x - 1.0, y, z); s.cone(m('chesth'), o, o + T @ V(1.7, -3.2, z * .12), 1.7, .4)
def hairyarm(b, sd, a, el):
    h = b.arm[sd][2]; s, m = b.s, b.m; d = norm(h - el); n = norm(np.cross(d, V(0, 0, 1))); s.group(.5); r = b.st.get('ar', 5)
    for t, q in ((.18, 1), (.42, -.4), (.66, .7)): o = el + (h - el) * t + n * r * .72 * (1 if q > 0 else -1) * .9 + V(0, 0, sd * r * .35); s.cone(m('chesth'), o, o + d * 4.6 + n * q * 1.4, 1.7, .4)
    o = a + V(-1, 3.4, sd * 1.6); s.cone(m('chesth'), o, o + norm(el - a) * 5.0 + V(-1.6, 1.0, 0), 2.0, .4)
def maneman(b):
    """a wild brown mane to below his shoulders, half of it hanging over his face; one eye and his mouth always show, the other looks out between two strands"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b, ears=False); lag, sw = b.g('lag'), b.g('sway')
    s.group(1.2); s.ell(m('hair'), hl(-2.2, 3.4, 0), (15.2, 15.2, 15.2), HR); s.ell(m('hair'), hl(17.4, -7.0, 0), (15.6, 15.4, 16.6), HR, op=1)
    def lock(P, r, mt='hair', j=0):
        n = len(P) - 1; Q = [hl(*q) - V(lag * .8 * (i / n) ** 1.6, -lag * .15 * i / n, -sw * .6 * (i / n) ** 1.4) + V(1.2 * math.sin(i * 2.4 + j), 0, 1.1 * math.cos(i * 2.1 + j)) * (i > 0) for i, q in enumerate(P)]; s.group(.7); s.chain(m(mt), Q, [r * .8, r * 1.1] + [r * .95] * (n - 2) + [.4])
    for z in (-1, 1):
        lock([(8, 14, z * 3), (7.0, 6, z * 13.4), (4.6, -8, z * 15.2), (6.6, -24, z * 13.6)], 3.0, 'hair2', z); lock([(3, 16, z * 3), (1.4, 7, z * 15.0), (-1.0, -10, z * 16.8), (2.0, -31, z * 15.4)], 3.4, 'hair', 1 + z)
        lock([(-3, 16.6, z * 3), (-5, 6, z * 14.6), (-7.5, -11, z * 15.6), (-6.4, -34, z * 14.0)], 3.6, 'hair2', 2 + z); lock([(-8, 14, z * 2), (-13, 5, z * 9.6), (-15, -11, z * 11.0), (-13, -37, z * 9.0)], 3.8, 'hair', 3 + z)
    lock([(-11, 12, 0), (-17, 4, 0), (-18, -12, 1), (-16, -39, 1)], 4.0, 'hair2', 1.2); lock([(-11, 12, 3), (-16.5, 3, 5), (-17.4, -11, 5), (-15, -33, 5)], 3.6, 'hair', 2.2)
    s.group(1.0)      # it stands up where he has slept on it
    for a, c, r in [((2, 16, -5), (-1, 23, -9), 3.4), ((4, 16.5, 2), (7, 22.5, 3), 3.0), ((-6, 15, 5), (-12, 21.5, 8), 3.6), ((-9, 13, -4), (-18, 18.5, -7), 3.6)]: s.cone(m('hair'), hl(*a), hl(*c) - V(lag * .3, 0, 0), r, .5)
    s.group(.4)      # over the face: thin strands past the near eye, a heavier one across the far cheek
    for P, r, mt in (([(10.5, 14.2, -2.0), (16.4, 8.4, -1.2), (17.4, 1.6, -.6), (17.6, -3.4, .4)], 1.5, 'hair2'), ([(10.0, 14.0, -4.0), (15.4, 8.6, -7.8), (14.2, 1.0, -10.2), (13.0, -9.6, -9.8), (12.2, -17.0, -9.0)], 1.9, 'hair'), ([(10.4, 14.0, 2.6), (16.2, 8.0, 4.4), (15.8, 2.0, 7.6), (14.2, -7.4, 8.4), (13.0, -16.0, 7.8)], 2.0, 'hair')): s.chain(m(mt), [hl(*q) - V(lag * .25 * i / 4, 0, 0) for i, q in enumerate(P)], [r, r * 1.05, r * .9, r * .7, .3][:len(P) - 1] + [.3])
    import faces; faces.beard(b, 'hair'); s.group(1.0); s.cone(m('hair'), hl(0, -8.4, -9.4), hl(7.6, -15.0, -3.6), 2.3, 2.5); s.cone(m('hair'), hl(0, -8.4, 9.4), hl(7.6, -15.0, 3.6), 2.3, 2.5); s.ell(m('hair'), hl(8.6, -15.4, 0), (3.6, 2.4, 4.6), HR)      # beard
    for a, c, r in [((9.6, -16, 0), (12.6, -24.0, .6), 2.5), ((8.6, -16, -3.6), (10.6, -22.6, -4.4), 2.3), ((8.6, -16, 3.6), (10.4, -22.0, 4.6), 2.3)]: s.cone(m('hair'), hl(*a), hl(*c), r, .5)
    for z in (-1, 1): s.group(.4); s.cone(m('hair'), hl(14.8, -8.9, z * 1.0), hl(12.2, -10.6, z * 5.6), 1.0, .8)
# ------------------------------------------------------------------------------------------------ JUNO: a shadow
def ninjasuit(b):
    """a close black suit: jacket crossed over the chest, sash with a short knot, bound shins and forearms"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; lag, sw = b.g('lag'), b.g('sway'); c0 = tl(0, 0, 0)
    def f(P, N): d = (P - c0) @ T; x, y, z = d.T; e = z - (y - 12.5) * .62; return np.where((x > 1) & (y > 3) & (y < 23), np.where(np.abs(e) < 1.0, m('edge'), np.where(e > 0, m('under'), 0)), 0)
    s.tex.append(((b.body_g,), f)); s.group(1.0); s.cone(m('mask'), tl(-.6, 22.4, -4.4), tl(-.6, 22.4, 4.4), 5.4); s.group(.8); s.ell(m('mask'), tl(4.0, 21.6, 0), (4.0, 3.0, 5.4), T)
    s.group(1.2); s.cone(m('top'), tl(0, 4, 0), p + H @ V(-.2, -5.6, 0), 7.4, 8.6)      # the skirt of the jacket
    s.group(.8); s.ell(m('obi'), tl(.3, 4.8, 0), (8.0, 2.8, 8.3), T); s.group(); s.ell(m('edge'), tl(.4, 4.8, 0), (8.3, .7, 8.6), T); g0 = s.g + 1; q = tl(3.4, 4.4, -8.0)
    for k, L in ((0, 12), (1, 9)): s.group(); w = V(1.3, 0, -.3); a, c = q + V(k * 1.5, 0, -.5 * k), q + V(-lag * .7 - 1 + k * 2.4, -L + lag * .2, -2.2 - k + sw * .5); s.quad(m('obi'), a - w, a + w, c + w * 1.2, c - w * 1.2, .7)
    s.shift(set(range(g0, s.g + 1)), -8 * b.k)
    s.group(.8); s.box(m('leather'), tl(-4.4, .2, -9.0), (3.2, 3.6, 1.8), T, 1.0); s.group(); s.ell(m('silver'), tl(-4.4, 1.0, -11.0), (.9, .9, .7), T)
    for sd in (-1, 1):      # cloth wound round her shins
        hip, kn, an, F = b.leg[sd]; d = norm(an - kn)
        for k in range(3): s.group(); o = kn + (an - kn) * (.34 + .17 * k); s.ring(m('edge'), o, norm(d + V(0, 0, .25 * (1 if k % 2 else -1))), 4.7 - k * .25, .75)
def ninjahood(b):
    """nothing but her eyes: a black hood drawn tight over all her hair, the mask below, a narrow band of skin between"""
    s, m, hl, tl, HR = b.s, b.m, b.hl, b.tl, b.HR; heads.base(b); lag, sw = b.g('lag'), b.g('sway')
    s.group(3.5); s.ell(m('mask'), hl(2.4, -4.6, 0), (12.5, 10.0, 12.9), HR); s.ell(m('mask'), hl(6.4, -9.6, 0), (8.2, 6.7, 8.0), HR); s.ell(m('mask'), hl(14.6, -6.6, 0), (2.4, 2.4, 2.2), HR); s.box(m('mask'), hl(-2, 9.2, 0), (30, 16.6, 30), HR @ rz(7), .3, op=1, k=0)
    s.group(4.0); s.ell(m('hood'), hl(-1.8, 2.6, 0), (16.4, 16.0, 15.8), HR); s.cone(m('hood'), hl(-7, 5, 0), hl(-14.5 - lag * .2, 5, sw * .2), 11.0, 6.0); s.cone(m('hood'), hl(-6, -6, 0), tl(-3, 21.4, 0), 11.4, 8.8)
    for z in (-1, 1): s.cone(m('hood'), hl(-1.5, -3, z * 8.4), tl(0, 21.6, z * 6.6), 8.6, 7.6)
    s.box(m('hood'), hl(17.0, -2.2, 0), (9.0, 5.6, 14.6), HR @ rz(5), 2.0, op=1, k=.6); s.ell(m('hood'), hl(19, -12.5, 0), (15.0, 9.0, 13.8), HR, op=1, k=.6)
    s.group(.8); s.chain(m('edge'), [hl(5.0, 6.6, -14.6), hl(12.4, 6.8, -9.4), hl(16.2, 7.0, 0), hl(12.4, 6.8, 9.4), hl(5.0, 6.6, 14.6)], [1.1, 1.4, 1.5, 1.4, 1.1])      # the folded edge over her brow
    s.group(1.0); s.chain(m('hood'), [hl(-13, 4, 0), hl(-19 - lag * .6, 1.5, -2 + sw * .4), hl(-24 - lag * 1.3, -6 + lag * .5, -3 + sw)], [3.2, 2.6, .8]); s.chain(m('hood'), [hl(-13, 3, 1), hl(-17.5 - lag * .5, -3, 1 + sw * .3), hl(-20 - lag * 1.1, -12 + lag * .4, 1 + sw * .8)], [3.0, 2.4, .7])      # the two ends of its knot
def onimask(b):
    """the black hood, and over her face a purple demon out of the kabuki: two gold horns, heavy black brows, gold paint, a grin full of tusks. Her own eyes burn behind it"""
    ninjahood(b); s, m, hl, HR, p = b.s, b.m, b.hl, b.HR, b.p; b.nose_g = None
    s.group(2.0); s.ell(m('oni'), hl(5.0, -1.2, 0), (11.4, 12.4, 12.6), HR); s.ell(m('oni'), hl(7.4, -9.6, 0), (8.6, 7.2, 8.6), HR)
    for z in (-1, 1): s.ell(m('oni'), hl(12.0, -5.0, z * 6.4), (3.6, 3.0, 3.6), HR); s.cone(m('oni'), hl(14.4, 5.2, z * 1.6), hl(12.6, 7.4, z * 8.2), 2.2, 1.6)
    G = s.g; s.group(.8); s.cone(m('oni'), hl(15.4, 1.0, 0), hl(18.6, -4.6, 0), 1.3, 2.3)
    for z in (-1, 1): s.group(.5); s.chain(m('hornm'), [hl(10.6, 9.4, z * 6.6), hl(13.2, 14.6, z * 9.0), hl(12.2, 20.0, z * 10.4), hl(8.8, 24.6, z * 9.4)], [2.9, 2.4, 1.6, .3]); s.group(); s.cone(m('goldm'), hl(10.6, 9.6, z * 6.6), hl(11.6, 11.6, z * 7.6), 3.2, 3.0)
    s.group(.5)
    for z in (-1, 1): s.chain(m('goldm'), [hl(2.0, -4, z * 13.4), hl(-6, -2.4, z * 15.8), hl(-13, 2, z * 11)], [.9, .8, .7])      # its cord
    eye = V(0, 0, 1)
    if s.pt(hl(14, 0, 0))[2] > s.pt(b.hc)[2] - 1.0: return
    S_ = b.k
    def paint(z):
        H = [G]; U = z.R * S_; g = lambda y, zz: z.fr(hl(5.0 + 11.4 * math.sqrt(max(.05, 1 - ((y + 2.4) / 14.6) ** 2 - (zz / 13.2) ** 2)), y, zz)); K = (20, 10, 26); Y_ = (244, 196, 70); W = (250, 244, 226)
        for q in (-1, 1):
            z.poly([g(2.4, q * 1.6), g(5.6, q * 5.0), g(7.4, q * 10.4), g(5.0, q * 10.6), g(2.8, q * 6.4), g(.8, q * 2.4)], K, H)      # brows
            z.poly([g(-.4, q * 2.2), g(2.0, q * 5.2), g(1.8, q * 9.2), g(-1.6, q * 8.4), g(-2.0, q * 4.4)], K, H); x, y = g(-.1, q * 5.8); z.oval(x, y, 2.4 * U, 1.7 * U, (255, 226, 90), H); z.oval(x, y, 1.0 * U, 1.4 * U, (216, 24, 40), H)
            z.stroke([g(-3.6, q * 5.6), g(-6.0, q * 8.2), g(-9.6, q * 8.6)], [.5 * U, 1.3 * U, .4 * U], Y_, H); z.stroke([g(9.6, q * 1.2), g(7.0, q * 1.0)], [.5 * U, 1.1 * U], Y_, H)
        z.poly([g(-7.4, -7.2), g(-6.6, -3.0), g(-7.2, 0), g(-6.6, 3.0), g(-7.4, 7.2), g(-10.6, 6.2), g(-12.2, 0), g(-10.6, -6.2)], K, H); z.poly([g(-8.0, -5.8), g(-7.6, 0), g(-8.0, 5.8), g(-9.6, 5.0), g(-9.9, 0), g(-9.6, -5.0)], W, H)
        for q in (-4.0, -2.0, 0, 2.0, 4.0): z.stroke([g(-7.8, q), g(-9.8, q)], [.5 * U, .5 * U], K, H)
        for q in (-1, 1): z.poly([g(-10.4, q * 3.4), g(-10.0, q * 5.8), g(-4.2, q * 5.8)], W, H)      # tusks
    s.hd.append(paint)
def sai(s, m, c, v, side=None, L=33):
    """a slim round blade with two shorter prongs curving forward from the guard, a bound grip, a round pommel"""
    v = norm(v); e = norm(np.cross(v, V(0, 0, 1)) if side is None else side); a = c + v * 5.4
    s.group(); s.cone(m('wrapk'), c - v * 6.2, a, 1.6); s.group(); s.ell(m('kblade'), c - v * 8.0, (2.3, 2.3, 2.3)); s.group(.4); s.cone(m('kblade'), a, c + v * (L - 7), 1.55, 1.15); s.cone(m('kblade'), c + v * (L - 7), c + v * L, 1.15, .25)
    for q in (-1, 1): s.group(.4); s.chain(m('kblade'), [a, a + e * q * 4.4 + v * .2, a + e * q * 6.9 + v * 3.4, a + e * q * 6.6 + v * 8.6, a + e * q * 7.8 + v * 12.4], [1.35, 1.35, 1.25, 1.0, .3])
    return c + v * L
# ------------------------------------------------------------------------------------------------ JRAGON: green, and dressed like the others
def ogrecoat(b):
    """a heavy black trench coat with full sleeves, a shoulder cape and a high collar, edged in green, over a buttoned dark waistcoat; a broad belt with a green stone"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; tg = b.body_g; c0 = tl(0, 0, 0); k = b.st.get('bulk', 1.0) ** .6
    def f(P, N): d = (P - c0) @ T; w = 3.4 + np.clip(d[:, 1] - 3, 0, 18) * .24; return np.where((d[:, 0] > 2) & (np.abs(d[:, 2]) < w) & (d[:, 1] > 1), np.where((np.abs(d[:, 2] + .4) < .9) & (np.mod(d[:, 1], 3.8) < 1.5), m('edge'), m('vest')), 0)
    s.tex.append(((tg,), f)); b.sheet('coat', tl, T, 21.0, 12.4, 8.2, 49, 11.6, 1.9); outfits._coatfront(b, 'coat', 26, 14.0, 3.6, 4.0, 'edge')
    s.group(1.6); s.cone(m('coat'), p + H @ V(-1.6, 3, 0), p + H @ V(-1.6, -5, 0), 8.4, 9.8)
    s.group(2.2); s.cone(m('coat'), tl(-1, 21.8, -10.6), tl(-1, 21.8, 10.6), 6.8); s.cone(m('coat'), tl(-1.8, 16.6, -13.4), tl(-1.8, 16.6, 13.4), 6.2); s.ell(m('coat'), tl(5.0, 17.4, -10.2), (5.0, 6.6, 5.2), T); s.ell(m('coat'), tl(5.0, 17.4, 10.2), (5.0, 6.6, 5.2), T)
    for z in (-1, 1): s.group(); s.chain(m('edge'), [tl(8.2, 11.4, z * 11.4), tl(-.4, 10.6, z * 17.4), tl(-7.4, 11.8, z * 14.8)], [.95] * 3); s.group(); s.quad(m('coat'), tl(-6, 21.4, z * 6.2), tl(5.4, 20.4, z * 8.6), tl(1.6, 27.0, z * 14.4), tl(-9.4, 31.0, z * 13.0), .9); s.group(); s.chain(m('edge'), [tl(5.4, 20.6, z * 8.8), tl(1.8, 27.0, z * 14.6), tl(-9.4, 31.0, z * 13.2)], [.7] * 3)
    s.group(.8); s.quad(m('edge'), tl(5.0, 22.8, -7.0), tl(9.6, 17.6, -6.6), tl(9.9, 11.2, -3.4), tl(9.0, 18.4, -3.8), .7); s.quad(m('edge'), tl(5.0, 22.8, 7.0), tl(9.6, 17.6, 6.6), tl(9.9, 11.2, 3.4), tl(9.0, 18.4, 3.8), .7)
    s.group(.8); s.ell(m('belt'), tl(.4, 3.6, 0), (9.4 * k ** .3, 2.5, 10.4 * k ** .3), T); s.group(); s.box(m('edge'), tl(9.9, 3.6, 0), (.9, 2.6, 2.9), T, .7); s.group(); s.ell(m('gem'), tl(11.0, 3.6, 0), (.8, 1.4, 1.5), T)
def warlock(b):
    """a deep black hood edged in green with his two horns coming out through it, and a short full black beard"""
    s, m, hl, tl, HR = b.s, b.m, b.hl, b.tl, b.HR; heads.base(b); lag, sw = b.g('lag'), b.g('sway')
    for z in (-1, 1):      # the horns: the same ones, a little further out
        P = [hl(4.0, 12.6, z * 10.4), hl(2.0, 18.4, z * 15.2), hl(-1.8, 23.6, z * 17.0), hl(-3.2, 29.0, z * 14.4)]; s.group(.6); s.chain(m('horn'), P, [4.1, 3.4, 2.3, .5]); s.group(); s.cone(m('cloak'), hl(3.6, 12.0, z * 9.6), hl(3.2, 16.2, z * 12.9), 5.6, 4.9); s.group(); s.cone(m('edge'), hl(3.2, 16.0, z * 12.8), hl(3.1, 16.8, z * 13.4), 4.6)
        for t in (.75, 1.3): k = int(t); c = P[k] * (1 - t + k) + P[k + 1] * (t - k); d = norm(P[k + 1] - P[k]); s.group(); s.cone(m('horn2'), c - d * .5, c + d * .5, 3.75 if t < 1 else 3.2)
    s.group(1.2)      # the beard: along the jaw from ear to ear, round the mouth, trimmed to a blunt point
    for z in (-1, 1):
        s.cone(m('beard'), hl(2.6, -.6, z * 13.0), hl(5.2, -10.4, z * 10.6), 2.9, 4.0); s.cone(m('beard'), hl(4.2, -10.4, z * 10.0), hl(9.6, -15.6, z * 4.0), 3.8, 3.9)
    s.ell(m('beard'), hl(10.2, -16.6, 0), (4.4, 3.6, 5.4), HR); s.cone(m('beard'), hl(10.6, -18.0, 0), hl(12.2, -23.0 + lag * .05, 0), 3.9, 1.4)
    for z, y in ((-3.4, -20.6), (3.4, -20.6)): s.cone(m('beard'), hl(9.4, -16.6, z), hl(10.8, y, z * 1.1), 2.8, .9)
    for z in (-1, 1): s.group(.4); s.cone(m('beard'), hl(15.0, -8.7, z * .8), hl(12.6, -10.4, z * 6.0), 1.15, 1.0); s.cone(m('beard'), hl(12.6, -10.4, z * 6.0), hl(10.8, -14.4, z * 6.4), 1.1, 1.5)
    s.group(6.0); s.ell(m('cloak'), hl(-2.8, 2.6, 0), (17.6, 17.8, 16.6), HR); s.cone(m('cloak'), hl(-6, 9, 0), hl(-15 - lag * .3, 12, sw * .3), 11.4, 5.4); s.cone(m('cloak'), hl(-15 - lag * .3, 12, sw * .3), hl(-23 - lag * .8, 5 - lag * .2, sw * .7), 5.4, 1.5)
    for z in (-1, 1): s.cone(m('cloak'), hl(-2.5, -1, z * 8.8), tl(-.5, 22.5, z * 8.8), 9.6, 8.6)
    s.cone(m('cloak'), hl(-9, -4, 0), tl(-4, 22, 0), 11, 9.5); s.ell(m('hoodin'), hl(18.4, -5.4, 0), (18.6, 14.6, 13.8), HR, op=1, k=0); s.ell(m('hoodin'), hl(0, -3.4, 0), (15.6, 14.6, 14.6), HR, op=1, k=0); s.group(3.0); s.ell(m('cloak'), hl(6.4, 13.0, 0), (9.4, 5.6, 11.6), HR)
    s.group(.8); s.chain(m('edge'), [hl(7.4, -11.6, -12.6), hl(8.8, -3.0, -14.6), hl(11.0, 4.6, -12.0), hl(14.0, 8.8, -6.6), hl(15.6, 10.6, 0), hl(14.0, 8.8, 6.6), hl(11.0, 4.6, 12.0), hl(8.8, -3.0, 14.6), hl(7.4, -11.6, 12.6)], [1.0, 1.15, 1.25, 1.35, 1.5, 1.35, 1.25, 1.15, 1.0])      # its hem
def scepter(b, c, v, side):
    """a black iron scepter: a ribbed shaft, a collar of green rings, and four curved claws round a green flame that never goes out"""
    s, m = b.s, b.m; a, e = c - v * 20, c + v * 25; w = norm(np.cross(v, side)); ph = b.g('ph'); s.group(.5); s.cone(m('iron_'), a, e, 2.0, 2.3); s.group(); s.cone(m('iron_'), a - v * 5.5, a, .5, 2.8); s.cone(m('iron_'), a, a + v * 2.4, 2.9)
    for q in (-13, -8, 9, 14): s.group(); s.cone(m('iron_'), c + v * q, c + v * (q + 1.5), 2.8)
    s.group(); s.cone(m('edge'), c + v * 19.5, c + v * 21, 2.8)
    s.group(.6); s.cone(m('iron_'), e - v * 1, e + v * 3.4, 3.0, 5.2); s.group(); s.cone(m('edge'), e + v * 3.4, e + v * 4.8, 5.0); o = e + v * 13.5; up = norm(v * .75 + UP * .55)      # the flame leans towards the sky
    s.group(1.6); g0 = s.g; j = math.sin(ph * 2.3) * .9; s.ell(m('flame_'), o - v * 1.5, (6.4, 6.4, 6.4)); s.cone(m('flame_'), o, o + up * 8 + side * j, 5.6, 3.4); s.cone(m('flame_'), o + up * 7 + side * j, o + up * 17 - side * j * 1.6, 3.3, .3); s.cone(m('flame_'), o + side * 3, o + side * (5.4 - j) + up * 9.5, 2.8, .3); s.cone(m('flame_'), o - side * 3, o - side * (5.0 + j) + up * 8.0, 2.8, .3)
    eye = s.V0.T @ V(0, 0, -1); s.tex.append(((g0,), lambda P, N: np.where(np.abs(N @ eye) > .93, m('flame2_'), 0)))
    for q in range(4): t = .3 + q * math.pi / 2; r = side * math.cos(t) + w * math.sin(t); s.group(.4); s.chain(m('iron_'), [e + v * 3.6 + r * 3.4, e + v * 8 + r * 9.4, e + v * 14 + r * 10.6, e + v * 20 + r * 8.2, e + v * 23 + r * 5.4], [1.7, 1.5, 1.3, 1.0, .3])
    s.under.append(disc([(21, (60, 220, 80, 34)), (14.5, (110, 255, 120, 60))], o + up * 2)); b.seg = (c + v * 22, c + v * 50)
def greencuff(b, sd, a, el): h = b.arm[sd][2]; d = norm(h - el); s, m = b.s, b.m; r = b.st.get('ar', 5); s.group(.6); s.cone(m('coat'), h - d * 6.4, h - d * 2.0, r * .95, r * 1.12); s.group(); s.ring(m('edge'), h - d * 2.2, d, r * 1.10, .95)
# ------------------------------------------------------------------------------------------------ JRACULA: armoured, with long white hair
def nightmail(b):
    """black steel made to look like something with wings: a breastplate with a sunken red stone, ribs of plate over the belly, pointed hip plates, a ragged cape lined in blood red. pose['open']: he pulls the cape wide, exactly as he does with his coat"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; lag, sw = b.g('lag'), b.g('sway'); op = b.g('open'); F = T @ V(1, 0, 0)
    b.sheet('coat', tl, T, 20.8, 10.8, 7.5, 50, 11.0, 1.9); g_ = s.g; s.tex.append(((g_,), lambda P, N: np.where(N @ F > .12, m('lining'), 0)))
    s.group(2.0); s.ell(m('plate'), tl(.8, 16.0, 0), (8.5, 7.6, 10.0), T); s.group(.5); s.tri(m('plate'), tl(8.4, 21.0, -7.6), tl(8.4, 21.0, 7.6), tl(9.8, 9.6, 0), 1.2)
    s.group()
    for z in (-1, 1): s.chain(m('rim'), [tl(6.0, 21.4, z * 8.4), tl(9.6, 16.4, z * 5.0), tl(10.4, 11.0, z * .6)], [.8, .9, .8])      # two wings of bright metal meeting below the stone
    s.group(); s.ell(m('gem'), tl(10.2, 16.8, 0), (1.3, 2.4, 2.0), T); s.group(); s.ring(m('rim'), tl(9.9, 16.8, 0), F, 2.5, .6)
    for k, y in enumerate((9.0, 6.6, 4.2)): s.group(.4); s.ell(m('plate'), tl(.7, y, 0), (7.9 - k * .2, 1.7, 9.1 - k * .3), T)
    s.group(); s.ell(m('belt'), tl(.3, 2.2, 0), (8.2, 1.5, 9.0), T); s.group(); s.tri(m('rim'), tl(8.6, 4.2, -2.6), tl(8.6, 4.2, 2.6), tl(9.4, -.8, 0), .9)
    s.group(.8); s.cone(m('plate'), tl(-.6, 22.6, -3.4), tl(-.6, 22.6, 3.4), 5.8); s.group(.6)
    for z in (-1, 1): s.tri(m('plate'), tl(-3.4, 22.0, z * 5.2), tl(4.6, 21.0, z * 7.0), tl(-3.4, 31.0, z * 11.4), 1.0)      # a gorget rising in two points
    g0 = s.g + 1
    for z, kn in ((-1, b.knees[0]), (1, b.knees[1])):
        f = V(max(-2, (kn[0] - p[0]) * .5), 0, 0); s.group(.5); a, c, d = p + H @ V(6.4, 1.0, z * 2.8), p + H @ V(-3.0, 1.0, z * 9.4), p + H @ V(3.4, -16.5, z * 8.6) + f; s.tri(m('plate'), a, c, d, 1.5); s.group(); s.chain(m('rim'), [a, d, c], [.65, .8, .65])
    s.shift(set(range(g0, s.g + 1)), -5 * b.k)
    for sd in (-1, 1): hip, kn, an, F_ = b.leg[sd]; s.group(.5); s.ell(m('plate'), kn + V(2.4, .3, 0), (4.3, 4.4, 4.9)); s.group(); s.cone(m('rim'), kn + V(5.0, .6, 0), kn + V(9.4, 3.2, 0), 1.9, .3)
    def spread():
        if op < .15: return
        q = min(1, op); near = set()
        for sd in (1, -1):
            a, el, h, d = b.arm[sd]; h = h + d * 2; hp = p + H @ V(1.0, -3, sd * 8.6); lo = hp + V(-3 - lag * .3, -29, sd * 5 + sw * .4); ti = h + V(-3 - lag * .5, -30 * q - 6, -sd * 4 + sw); g0 = s.g + 1; s.group(.5); M1 = (ti * .55 + lo * .45) + V(0, 7.5 * q, 0); top = a + V(0, 2.4, 0)
            for A, B_, C_ in ((top, h, ti), (top, ti, M1), (top, M1, lo), (top, lo, hp)): s.tri(m('lining'), A, B_, C_, .8)
            s.group(); s.chain(m('coat'), [top, el + V(0, 2.5, 0), h + V(0, .5, 0), h * .5 + ti * .5 + V(0, 0, sd * 1.6), ti], [1.5, 1.6, 1.8, 1.5, .8]); s.group(); s.chain(m('coat'), [ti, M1, lo], [.8, 1.1, 1.1]); r_ = set(range(g0, s.g + 1)); near |= r_ if sd < 0 else set(); s.shift(r_, (16 if sd > 0 else 4) * b.k)
        b.over_body = near
    b.after_head = spread
def batpad(b, sd, a, el): _pad(b, sd, a, el, 'plate', 'rim', ((3.8, 5.4), (.6, 6.3), (-2.4, 6.6)), .6, 'rim'); s, m = b.s, b.m; s.group(.5); s.ell(m('plate'), el, (4.0, 3.9, 4.0)); s.group(); u = norm(el - a); s.cone(m('rim'), el, el + norm(u * .5 - norm(b.arm[sd][2] - el)) * 6.4, 1.8, .3)
def silverhair(b):
    """long ash-white hair combed straight back from the brow, half of it tied behind his head, the rest falling past his shoulders; ears a little pointed"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b); lag, sw = b.g('lag'), b.g('sway'); wild = b.st.get('tousled')
    s.group(1.0); s.ell(m('hair'), hl(-2.4, 2.8, 0), (15.2, 14.8, 15.0), HR); s.ell(m('hair'), hl(17.2, -6.2, 0), (16.2, 17.0, 16.4), HR, op=1)
    for z in (-1, 1): s.group(.8); s.ell(m('skin'), hl(-.6, -2.4, z * 14.2), (2.5, 3.5, 1.6), HR); s.cone(m('skin'), hl(-1.2, -.6, z * 14.6), hl(-4.2, 4.6, z * 17.2), 2.0, .5)
    s.group(1.6)
    for x, z, h in ((9.4, -7.4, 0), (10.6, -3.6, 1.0), (11.0, .4, 1.4), (10.4, 4.4, 1.0), (9.0, 8.2, 0)): s.chain(m('hair'), [hl(x, 11.6 + h * .4, z), hl(x - 7, 17.0 + h, z * .95), hl(-6, 16.2 + h, z * .8), hl(-13.5, 9.4, z * .45)], [1.9, 3.0, 3.4, 2.6])      # swept back over the crown
    c0 = b.hc; s.tex.append(((s.g,), lambda P, N: (lambda d: np.where(np.mod(d[:, 2] + .6 * np.sin(d[:, 0] * .4), 3.7) < .9, -1, 0))((P - c0) @ HR)))
    s.group(1.2); s.ell(m('tie'), hl(-15.4, 9.0, 0), (2.4, 3.2, 3.2), HR); s.group(1.2); s.chain(m('hair'), [hl(-15.6, 9.0, 0), hl(-20.5 - lag * .4, 5, sw * .4), hl(-21.5 - lag * .9, -7 + lag * .3, sw * .8), hl(-19.5 - lag * 1.3, -21 + lag * .7, sw * 1.2)], [2.8, 4.0, 3.6, .7])
    for z in (-1, 1):
        for a, c, d, r in (((-1.5, 6, 13.2), (-4, -7, 14.2), (-3.0, -25, 13.0), 2.7), ((-7, 7, 11.6), (-10.5, -8, 12.2), (-9.5, -29, 11.2), 3.4)): s.group(.6); s.chain(m('hair2' if a[0] < -5 else 'hair'), [hl(a[0], a[1], z * a[2]), hl(c[0], c[1], z * c[2]) - V(lag * .3, 0, 0), hl(d[0], d[1], z * d[2]) - V(lag * .9, -lag * .25, -sw * .6)], [r, r * .95, .7])
    for z in (-4.5, 4.5): s.group(.8); s.chain(m('hair2'), [hl(-11, 5, z), hl(-15, -9, z * 1.3) - V(lag * .3, 0, 0), hl(-13.6, -31, z * 1.4) - V(lag * 1.0, -lag * .3, -sw * .7)], [5.2, 4.8, .9])
    s.group(.5); s.chain(m('hair'), [hl(11.4, 12.0, -2.4), hl(15.4, 8.4, -5.4), hl(14.6, 1.0, -8.8), hl(13.4, -7.0, -10.4)], [1.1, 1.3, 1.1, .3])      # one loose strand beside his eye
    if wild:
        s.group(1.2)
        for a, c, r in [((4, 15, -4), (-9, 24, -8), 3.6), ((3, 16, 3), (-10, 25, 6), 3.8), ((-4, 14, -7), (-20, 20, -12), 3.8), ((-5, 14, 6), (-21, 21, 10), 3.8), ((-11, 8, -5), (-28, 11, -9), 4.0), ((-11, 8, 5), (-28, 12, 9), 4.0), ((-12, 0, 0), (-29, 0, 0), 4.0)]: s.cone(m('hair'), hl(*a), hl(*c) - V(lag * .5, -lag * .12, 0), r, .5)
for f_ in (platemail, janevest, priestly, wanderer, hairychest, ninjasuit, ogrecoat, nightmail): setattr(outfits, f_.__name__, f_)
for f_ in (cowboy, kinghead, priesthead, wizard, maneman, onimask, silverhair, warlock): setattr(heads, f_.__name__, f_)
from newcast import seaarm
from newcast2 import cuff65
ARMS = dict(cloakcap=cloakcap, cuff65=cuff65, seaarm=seaarm, platearm=platearm, priestarm=priestarm, hairyarm=hairyarm, greencuff=greencuff, batpad=batpad)      # style['arm'] = one of these, built with each arm
# ------------------------------------------------------------------------------------------------ the styles
STEEL = ('#3d4554', '#6c788d', '#9eabbd', '#ccd5e0', '#f6f9fc'); GOLD = ('#7a4a10', '#b87c1c', '#ecb438', '#ffdc70', '#fff6c8'); INK = ('#08090c', '#111318', '#1c1f26', '#2b2f39', '#454a57')
def V_(base, drop=(), c=None, **k): d = {q: v for q, v in base.items() if q not in drop}; d.update(k); d['c'] = {q: v for q, v in base['c'].items() if q not in k.get('_cd', ())}; d['c'].update(c or {}); d['variant'] = 1; return d
JOHN = V_(Y.JOHN, ('pauldron',), head='kinghead', outfit=['platemail', 'hunterkit'], topmat='mail', sleeve='mail', fore='plate', legmat='mail', handmat='plate', cuffmat='gold', arm='platearm', _cd=('belt',), trailc=((214, 128, 20), (255, 206, 60), (255, 252, 214)),
          c=dict(ruby_=('#5a0810', '#96141e', '#d82c34', '#ff6860', '#ffd0c0'), saph_=('#0c2460', '#1a48a8', '#3a80ec', '#7cb8ff', '#d8f0ff'), plate=STEEL, mail=('#2c313b', '#454c59', '#626b7b', '#838c9c', '#a9b1be'), steel=GOLD, silver='#dfe6ee', gold=('#7a5216', '#b58228', '#e2b44c', '#f6d684', '#fff2c4'), boot=STEEL, sole='#2a2f3a', bracer=STEEL, trim='#e2b44c', glove=STEEL, pants='#454c59'))
TNT = ('#5c0f14', '#94191e', '#cf2c2c', '#ec5a4c', '#ff9c88')
JANE = V_(Y.JANE, dynamite=1, head='cowboy', outfit=['janevest'], handmat='skin', cuffmat='boot2', _cd=('lapel', 'scarf'), c=dict(tnt=TNT, fuse='#e8dcc0', spark_='#ffd860', hat='#a8703a', band='#b8383a', red='#b8383a', top='#efe3cc', vest='#7d4526', pants='#3f5f92', boot='#6a3d24', boot2='#8a5432', sole='#3a2218', belt='#3a2416', leather='#6b3d22', grip='#5a3420', gold='#d8a03a'))
GOLDE = ('#6e4410', '#ac741c', '#e2ac34', '#f8d668', '#fff4c0'); BRONZE = ('#5a3020', '#8a5232', '#b87848', '#d09860', '#e6b880'); NIGHT = ('#07060c', '#100e18', '#1b1826', '#2b2738', '#454056'); LINEN = ('#8e8878', '#bcb6a2', '#e4dfcc', '#f6f2e4', '#ffffff')
JONES = V_(Y.JONES, ('rune',), beard3=True, hclear=25, face=dict(hollow=0, ns=1.35, br=1.1), head='wizard', outfit=['wanderer'], arm='cloakcap', skirt=False, booth=.42, cuffmat='leather', topmat='top', handmat='skin', mouthat=(18.0, -13.0, -2.6), eyes=dict(soft=1, c='#3f74c4', pit=-8), _cd=('gaunt', 'brass', 'belt'),
          c=dict(hair=('#8b8ca6', '#b9bace', '#e2e3ee', '#f1f2f8', '#ffffff'), hat=('#1f1038', '#341b58', '#4b2a7a', '#653f9a', '#8a62bc'), hatd=('#140a24', '#231240', '#331c56', '#472b70', '#62448e'), band_=('#7a4a10', '#b87c1c', '#ecb438', '#ffdc70', '#fff6c8'), top=('#28344a', '#3c4d69', '#566b8b', '#758bab', '#9cb0ca'), hem_='#a9aac0', trimm='#a9aac0', cloak=('#1f1038', '#341b58', '#4b2a7a', '#653f9a', '#8a62bc'), cloakd=('#180c2c', '#291546', '#3b2062', '#50307e', '#6e4c9c'), lining=('#140a24', '#201036', '#2f194c', '#402663', '#54387a'),
                 silver=('#5a606e', '#8d94a3', '#bcc3cf', '#e0e5ec', '#ffffff'), leather=('#2c1a10', '#4a2e1c', '#6b452b', '#8b6040', '#ab8260'), pants=('#2e2722', '#463c34', '#62554a', '#7e7062', '#9c8d7e'), boot=('#24180f', '#3e2a1b', '#5a3f2a', '#77573d', '#957358'), sole='#1d140e', wood='#7a5232'))
JONES_SW = dict(JONES, weapon='mysticsword', traila=(46, 92, 170), sd=(.70, .62, .12), g2=-7)
COAL = ('#08080c', '#13131a', '#20202a', '#32323f', '#4c4c5c'); RAVEN = ('#050508', '#0e0e14', '#1b1b24', '#2f2f3c', '#4b4b5c'); RAVEN2 = ('#040406', '#0a0a0f', '#14141b', '#242430', '#3c3c4a'); DENIM = ('#141f38', '#223459', '#355086', '#4f6fa8', '#7b98c8')
JAGGY = V_(Y.JAGGY, ('armcap',), head='maneman', outfit=['hairychest'], topmat='skin', sleeve='skin', fore='skin', arm='hairyarm', cuffmat='pants', _cd=('bracer', 'trim', 'vest', 'vest2'), hclear=22, eyes=dict(Y.JAGGY['eyes'], c='#38b0ff', brow='#08080c'),
           c=dict(hair=RAVEN, hair2=RAVEN2, chesth=RAVEN, top=Y.TAN, pants=DENIM, boot=Y.BLACK, belt=('#1c100a', '#331e12', '#4e301e', '#6c4630', '#8e6448')))
JAGGY_WW = V_(Y.JAGGY_WW, eyes=dict(Y.JAGGY_WW['eyes'], c='#38b0ff', brow='#08080c'), c=dict(skin=COAL, fur=COAL, mane=('#050508', '#0c0c12', '#16161e', '#262631', '#3c3c4a'), muzzle=('#14141b', '#24242e', '#373743', '#50505e', '#70707e'), top=COAL, pants=DENIM))
ASH = ('#3a3f4a', '#5f6672', '#878f9b', '#a9b0ba', '#ccd2d9'); JET = ('#07070a', '#111116', '#1c1c24', '#2b2b36', '#454554'); BLOODY = ('#3a060c', '#6e0c16', '#a81824', '#d0343a', '#f07068')
JEROME = V_(Y.JEROME, lip=(64, 22, 30), hue='r', eyes=dict(soft=1, c='#ff2222', brow='#c9ccd6', mad=.7), c=dict(skin=ASH, hair=('#6c7080', '#9da2b2', '#d0d4df', '#eef0f5', '#ffffff'), hair2=('#5e6272', '#8b90a0', '#bcc1cd', '#dfe2ea', '#f7f8fb'), top=JET, coat=JET, edge=BLOODY, gilt=BLOODY, vest=('#1a0408', '#320a10', '#50121a', '#701e26', '#96343a'), shirt='#8c1a24', stole=('#30060c', '#5a0c14', '#8a1620', '#b02a30', '#d85450'), cover=('#050507', '#0e0e12', '#19191f', '#272730', '#3e3e4a'), page=('#5a5450', '#8a827a', '#bab0a4', '#d8d0c4', '#efe9de'), ink='#8a1620', bracer=('#1a0408', '#3a0a10', '#64141c', '#8e2228', '#b84440'), trim='#d0343a', glove=JET, cuff='#2b2b36', pants='#1c1c24', boot=JET, sole='#050507', belt='#50121a', leather='#25252e', strap='#3a0a10', silver='#a9b0ba'))
SMOKE = ('#23262e', '#3f444f', '#666c79', '#8f95a2', '#bfc4cd'); SMOKE2 = ('#1c1e25', '#343842', '#555a66', '#7a808d', '#a8adb8')
ANGEL = V_(Y.ANGEL, hue='r', redeyes=1, lip=(60, 20, 26), trailc=((120, 16, 26), (214, 44, 48), (255, 206, 196)), c=dict(skin=ASH, hair=SMOKE2, top=SMOKE, hood=SMOKE, hoodrim=SMOKE2, hoodin=('#050406', '#09080b', '#0d0b10', '#121016', '#18151d'), dusk=('#17151b', '#232029', '#312d38', '#403b48', '#514b5a'), gold=SMOKE2, kilt=SMOKE, wing=('#1f2229', '#3b404b', '#626875', '#8b919e', '#b9bec8'), wing2=('#191b21', '#30343e', '#505662', '#747a87', '#a0a6b1'), halo=('#c01c26',) * 5, steel=('#3a3f4a', '#6a717e', '#a2a9b5', '#d2d7de', '#ffffff'), bracer=SMOKE2, trim='#a81824', boot=SMOKE2, sole='#1c1e25', belt=BLOODY, wood='#3f444f', grip='#50121a'))
ANGEL2 = dict(ANGEL, id='angel_spear', weapon='spear', spearlen=60); ANGEL3 = dict(ANGEL, id='angel_bow', weapon=None, idlebow=True, c=dict(ANGEL['c'], bow=('#1a060a', '#4a0e16', '#841c24', '#b43a3c', '#e08078'), fletch='#c8323a', wood='#4a4e58', silver='#e6eaf0', grip='#17151b'))
BLK = ('#0b0c11', '#171920', '#252832', '#373b48', '#555a6a'); BLK2 = ('#08090d', '#111318', '#1b1e26', '#2a2e39', '#434857'); GRY = ('#23262f', '#3a3e4a', '#555a69', '#747a8a', '#9aa0b0')
JUNO = V_(Y.JUNO, trailc=((112, 34, 196), (178, 104, 255), (240, 226, 255)), head='onimask', buckle='edge', outfit=['ninjasuit'], sai=1, _cd=('coat',), c=dict(top=BLK, pants=BLK2, under=BLK2, hood=BLK, mask=BLK2, edge=GRY, obi=BLK2, tie=GRY, glove=BLK2, bracer=GRY, trim='#2a2e39', boot=BLK2, sole='#07080b', belt='#1b1e26', leather=('#101217', '#1c1f27', '#2b2f3a', '#3f4452', '#5a6070'), wrapk=BLK, silver='#8a90a0', grip='#252832'))
JUNO['c'].update(oni=('#2c0f4e', '#4e1e86', '#7836bc', '#a064e0', '#d0a4fa'), hornm=('#6a5424', '#a08440', '#d4ba6c', '#f0dea0', '#fffae0'), goldm=GOLDE)
JUNO_NK = dict(JUNO, weapon=None)
LEAF = ('#143a1c', '#27632c', '#43933e', '#66b558', '#98d684'); VENOM = ('#0d3a1a', '#1a6a2c', '#2fa844', '#62d86a', '#b0f4a4')
JRAGON = V_(Y.JRAGON, ('muscarm',), hue='g', head='warlock', scepter=1, outfit=['ogrecoat'], sleeve='coat', fore='coat', topmat='coat', arm='greencuff', lip=(18, 52, 24), eyes=dict(Y.JRAGON['eyes'], c='#e8ff4a', rim=(12, 36, 16), brow='#0c1a0e'), _cd=('bracer', 'trim', 'belt'),
            c=dict(skin=LEAF, coat=('#08090b', '#121417', '#1e2125', '#2e3237', '#484e55'), edge=VENOM, vest=('#0c120e', '#17211a', '#253229', '#36463a', '#506354'), gem='#9cff7a', belt=('#0a120c', '#16241a', '#26392b', '#39503e', '#547058'), horn=('#2e3324', '#555d42', '#868f68', '#b4bc92', '#dfe4c4'), horn2='#3c4430', trimm='#5a8a5e', cloak=('#07080a', '#101215', '#1a1d21', '#2a2e33', '#434950'), hoodin=('#050607', '#08090b', '#0c0e10', '#121517', '#1a1e20'), beard=('#050506', '#0c0d0f', '#16181b', '#25282c', '#3a3f44'), iron_=('#08090b', '#15171b', '#262a30', '#434952', '#737b86'), flame_=('#0e6a24', '#1f9c36', '#3fd24c', '#7cf070', '#c4ffa8'), flame2_=('#8cf47c', '#b4ffa0', '#d8ffc4', '#efffe2', '#ffffff'), pants=('#0e1210', '#1a201c', '#29312b', '#3b453d', '#566258'), boot=INK))
MAIL = ('#141821', '#2c323f', '#4d5667', '#7d889b', '#c6d0de'); FROST = ('#4e5466', '#7c8396', '#adb4c3', '#d3d8e2', '#f4f6fa')
JRACULA = V_(Y.JRACULA, head='silverhair', outfit=['nightmail'], topmat='mail', sleeve='mail', fore='plate', legmat='mail', cuffmat='rim', arm='batpad', _cd=('belt',),
             c=dict(plate=MAIL, mail=('#0a0b0f', '#15171d', '#23262f', '#343844', '#4c5261'), rim=('#3e1218', '#701c24', '#a42c34', '#ca5450', '#ec9488'), hair=FROST, hair2=('#434959', '#6c7386', '#9aa1b2', '#c0c6d2', '#e4e8ef'), tie='#1c2029', bracer=MAIL, trim='#a42c34', boot=MAIL, sole='#07080b', belt='#50121a'), eyes=dict(soft=1, c='#c8a030', brow='#8c92a4'))
JRACULA_MAD = dict(JRACULA, mood=1, grin=1, clawlen=2.0, trailc=Y.JRACULA_MAD['trailc'], eyes=dict(Y.JRACULA_MAD['eyes'], brow='#8c92a4'))
JRACULA_WILD = dict(JRACULA, mood=2, grin=2, tousled=1, clawlen=3.0, ua=14.6, fa=15.4, trailc=Y.JRACULA_WILD['trailc'], eyes=dict(Y.JRACULA_WILD['eyes'], brow='#6a7080'), c=dict(JRACULA['c'], skin=Y.JRACULA_WILD['c']['skin']))
import newcast as _N
JACQUES = V_(_N.JACQUES, ('lip',), dead=1, hat=1, lip=(60, 40, 40), face=dict(_N.JACQUES['face'], gaunt=1), trailc=((196, 120, 24), (255, 210, 90), (255, 252, 220)), eyes=dict(soft=1, c='#e2d23a', brow='#3a4638', rim=(20, 26, 22)), marks=[(-46, 26, [(0, 0), (1, 0), (2, 1), (3, 1), (4, 2)], (96, 30, 40)), (-46, 26, [(1, -1), (1, 1), (3, 0), (3, 2)], (36, 30, 32)), (38, -30, [(0, 0), (1, 1), (0, 2)], (96, 30, 40))],
            c=dict(skin=_N.ROT, stub=('#33382f', '#4c5244', '#6a7060', '#888d7a', '#a8ac98'), hair=('#30342e', '#484d42', '#666b5c', '#848876', '#a4a894'), hair2=('#252922', '#3a3e34', '#54594b', '#6f7463', '#8d917e'), top=_N.DEADRED, coat=_N.DEADRED, under_='#2a0a0e', edge=('#5a3e12', '#8e681e', '#c0963a', '#dcb862', '#f2dc9c'), vest=('#4a4636', '#736c54', '#9c9476', '#bab292', '#d6d0b4'), shirt='#b8b49c', anchor=_N.GOLDB, hat=('#0e0b0c', '#1c1618', '#2f2527', '#453739', '#614f50'), band='#6a1a22', bone='#d8d0b4', silver=_N.GOLDB, glove=('#1c1512', '#2f241d', '#483729', '#64503c', '#806a52'), boot=('#120e0d', '#231b18', '#382c27', '#50423b', '#6c5c53'), pants=('#1a1a18', '#2a2a26', '#3e3e38', '#56564e', '#72726a'), rope=('#4a3f2a', '#6e5f40', '#968558', '#b6a578', '#d2c49a')))
STORM = ('#232e44', '#3c4c6a', '#5b6f92', '#7b90b2', '#a4b6d0'); NIGHT = ('#101116', '#1c1d25', '#2c2e39', '#42444f', '#5e606d')
JUPITER = V_(_N.JUPITER, volt='wrath', lip=(40, 32, 48), eyes=dict(soft=1, c='#ff2a1e', brow='#8f9098', mad=.6), c=dict(skin=STORM, rot=STORM, vein=('#7a0c12', '#c01a1c', '#ff3a2a', '#ff6a4a', '#ffa080'), hair=('#6c6e7c', '#9a9ca9', '#c8cad3', '#e4e6ec', '#fafafc'), cloth=NIGHT, fold_=('#08080b', '#101116', '#1a1b22', '#2a2b34', '#40424c'), cape=('#0b0b0f', '#15161c', '#22232b', '#33343e', '#4a4c57'), lining='#2a2229', gold=('#4a3a1c', '#7a6230', '#a88c48', '#c8b070', '#e6d8a4'), belt=('#2c1a14', '#46291d', '#653f2a', '#83583c', '#a07554'), boot=('#1c120e', '#32211a', '#4c342a', '#684b3e', '#866658'), strap='#3a2418'))
NAMES = [n + '_v' for n in ('jacques', 'jupiter', 'john', 'jane', 'jones', 'jaggy', 'jerome', 'juno', 'jragon', 'jracula', 'jracula_mad', 'jracula_wild', 'angel', 'angel_spear', 'angel_bow')]
def style(name, anim, i):
    n = name[:-2]
    if n == 'jones': return JONES_SW if anim.endswith('_sw') else JONES
    if n == 'juno': return JUNO_NK if anim.endswith('_nk') else JUNO
    if n == 'jaggy': return JAGGY_WW if anim.endswith('_ww') or (anim == 'special' and i >= 2) else JAGGY
    return dict(jacques=JACQUES, jupiter=JUPITER, john=JOHN, jane=JANE, jerome=JEROME, jragon=JRAGON, jracula=JRACULA, jracula_mad=JRACULA_MAD, jracula_wild=JRACULA_WILD, angel=ANGEL, angel_spear=ANGEL2, angel_bow=ANGEL3)[n]
