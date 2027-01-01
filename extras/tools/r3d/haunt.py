"""v64: the Lurking Laboratory (the patchwork giant, his runaway hand, slimes in three sizes) and the Vile Village (the crawling child, the woman behind her hair, the spider woman)."""
import math
import numpy as np
from core import *
from cast import Mats
K = dict; UP = V(0, 1, 0); T_ = math.tau
def _S(*a):
    from creatures import Scene
    return Scene(*a)
def tip():
    import creatures; return creatures.TIP_
def limp():      # 0 = alive, 1 = flat on the back: arms fall down
    t = tip(); return max(0, min(1, (t[0] - 40) / 40)) if t else 0
def mixp(a, b, t): return {k: (tuple(x + (y - x) * t for x, y in zip(a[k], b.get(k, a[k]))) if isinstance(a[k], tuple) else a[k] + (b.get(k, a[k]) - a[k]) * t) if not isinstance(a[k], str) else a[k] for k in a}
def key(base, T, i):
    k = int(max(0, min(len(T) - 1, i))); f = lambda q: {**base, **T[q]}; return mixp(f(k), f(min(len(T) - 1, k + 1)), max(0, min(1, i - k)))
def step(u, L, up):      # a foot on its way: planted for the first half, lifted for the second
    u %= 1; return (L - 4 * L * u, 0) if u < .5 else (-L + 4 * L * (u - .5), up * math.sin(math.pi * (u - .5) * 2))
def cyl(s, m, a, b, r1, r2):      # flat ends
    s.cone(m, a, b, r1, r2); d = norm(b - a); R = frame_from(d, V(.3, .2, 1) if abs(d[2]) < .9 else UP); q = max(r1, r2) + 6; s.box(m, a - d * q, (q, q, q), R, op=1); s.box(m, b + d * q, (q, q, q), R, op=1)

from giant import frank, frankhand as hand, stitch, FCOL, FFALL      # the patchwork giant and his hand live in giant.py

# ================================================================ slimes
GEL = ('#1e5a2c', '#36963e', '#5ccc4c', '#96ec6a', '#dcffa8'); GEL2 = ('#123c24', '#1f6a34', '#36943e', '#58b84c', '#86d868')
def slime(anim, i, n, S_=1.5, seed=0):
    """a lump of something that got out of its jar. Bones and bubbles float in it"""
    s = _S(S_, 24, 9); m = Mats(dict(skin=GEL, core=GEL2, bone='#e8f0c8', eye_='#f4ffe4', dark='#10241a')); a = T_ * i / n; sn = math.sin(a); s.segs = []; fr = int(i); sq = 1 + .06 * sn; y = 0.; tl_ = 0.; mo = .2; shut = 0
    if anim == 'jump': sq = [(.80, 0, -3, .1), (.56, 0, -6, .1), (1.22, 0, 14, .4), (1.42, 0, 16, .6), (1.06, 0, 4, .9), (1.22, 0, -9, .8), (.48, 0, 0, .3), (1.14, 0, 0, .2)]; sq, y, tl_, mo = seq(sq, i)
    if anim == 'death': sq = [(1.25, .8, 0), (1.0, 1, 0), (.74, .9, 0), (.52, .7, 1), (.36, .3, 1), (.26, .2, 1), (.19, 0, 1), (.155, 0, 1), (.13, 0, 1), (.115, 0, 1), (.105, 0, 1), (.10, 0, 1)]; shut = seq([q_[2] for q_ in sq], min(11, i)) > .5; sq, mo = seq([q_[:2] for q_ in sq], min(11, i))
    if anim == 'hurt': sq = seq([.74, 1.20, .90, 1.05], min(3, i)); tl_ = -20 * hk(i); mo = .2 + .9 * hk(i)      # it is dented, and wobbles
    if anim == 'drained': sq = 1.28 + .08 * sn; tl_ = 10; mo = .9
    w = 1 / math.sqrt(max(.16, sq)); r = 20.; H_ = 17.5 * sq; R = rz(-tl_); c = V(0, H_ * .86, 0); q = lambda x, y_, z: c + R @ V(x * w, y_ * sq, z * w)
    s.group(4); s.ell(m('skin'), c, (r * w, H_, r * w), R); s.ell(m('skin'), q(-2, 9, 1), (13 * w, 11 * sq, 13 * w), R)
    for k in range(7): t = k * .9 + seed; s.ell(m('skin'), V(math.cos(t) * r * w * .92, 2.6, math.sin(t) * r * w * .92), (6.4 * w, 3.2 + (k % 3) * 1.4, 6 * w))      # its hem on the floor
    if anim != 'drained' and not (anim == 'jump' and fr in (2, 3, 4, 5)): s.box(m('skin'), V(0, -20, 0), (90, 20, 90), op=1)
    G = s.g; ph_ = i / n if anim in ('stand', 'drained') else i * .06; bub = [(x + .04 * math.sin(a * 2 + k), -.62 + 1.25 * ((y_ + ph_ * w_) % 1), r_ * (.8 + .3 * ((y_ + ph_ * w_) % 1))) for k, (x, y_, r_, w_) in enumerate(((-.5, .55, .15, 1), (.35, .15, .12, 1), (-.15, .85, .10, 2), (.12, .35, .12, 1), (-.68, .05, .09, 2), (.02, .7, .07, 2)))]
    def gel(P, N): v = N @ (s.V0.T @ V(0, 0, -1)); d = (P - c) @ R; return np.where((v > .82) & (d[:, 1] < 9 * sq), m('core'), 0)      # darker where it is thick
    s.tex.append(((G,), gel))
    def inside(z):
        H = [G]; x0, y0 = z.fr(c); U = z.R * S_
        for bx, by, br in bub: x, y_ = x0 + bx * r * w * U, y0 - by * H_ * U; z.oval(x, y_, br * r * U * .62, br * r * U * .62, (128, 226, 96), H, .8); z.oval(x - .5 * U, y_ - .5 * U, .7 * U, .7 * U, (228, 255, 190), H)
        if S_ > 1: b0 = z.fr(q(-12, -3, -11)); b1 = z.fr(q(-7, 3, -14)); z.stroke([b0, b1], 1.6 * U, (200, 226, 160), H, .8); [z.oval(x, y_, 1.5 * U, 1.5 * U, (200, 226, 160), H, .8) for x, y_ in (b0, b1)]
        x, y_ = z.fr(q(14.6, 3.6, -1.4)); B, D = (222, 238, 188), (18, 44, 26); kx = min(1.25, w); ky = min(1.2, max(.35, sq)); z.oval(x, y_, 8.4 * U * kx, 7.6 * U * ky, (54, 132, 58), H, .55, soft=1.0 * U); z.oval(x, y_, 7.2 * U * kx, 6.6 * U * ky, B, H, .95); jy = y_ + (5.0 + 3.2 * mo) * U * ky; z.poly([(x - 4.2 * U * kx, y_ + 3 * U * ky), (x + 4.4 * U * kx, y_ + 3 * U * ky), (x + 3.6 * U * kx, jy + 2.6 * U * ky), (x - 3.4 * U * kx, jy + 2.6 * U * ky)], B, H, .95)
        for q_, k in ((-1, 1), (1, .88)):
            ex = x + q_ * 3.0 * U * kx + .6 * U; z.poly([(ex - 2.3 * U * k, y_ - (.4 + .9 * (q_ > 0)) * U * ky), (ex + 2.3 * U * k, y_ - (.4 + .9 * (q_ < 0)) * U * ky), (ex + 1.9 * U * k, y_ + 2.4 * U * ky), (ex - 1.9 * U * k, y_ + 2.4 * U * ky)], D, H)
            if not shut: z.oval(ex, y_ + .9 * U * ky, .95 * U, .95 * U, (246, 255, 120), H)
        z.poly([(x + .6 * U, y_ + 2.2 * U * ky), (x - .3 * U, y_ + 4.0 * U * ky), (x + 1.5 * U, y_ + 4.0 * U * ky)], D, H); z.poly([(x - 3 * U * kx, y_ + 4.8 * U * ky), (x + 3.4 * U * kx, y_ + 4.8 * U * ky), (x + 3 * U * kx, jy + .8 * U), (x - 2.6 * U * kx, jy + .8 * U)], D, H); [z.stroke([(x + v * U * kx, y_ + 4.6 * U * ky), (x + v * U * kx, y_ + 6.0 * U * ky)], .9 * U, B, H) for v in (-2, 0, 2)]
        x, y_ = x0 - 7 * w * U, y0 - H_ * .62 * U; z.oval(x, y_, 3.4 * U * w, 1.9 * U, (240, 255, 214), H, .9); z.oval(x + 5.4 * U * w, y_ - 1.0 * U, 1.2 * U, .9 * U, (240, 255, 214), H, .9); z.stroke([(x0 + math.cos(q) * r * w * U * .86, y0 + math.sin(q) * H_ * U * .84) for q in np.linspace(.35, 1.25, 7)], 1.3 * U, (150, 240, 120), H, .6)
    s.hd.append(inside); s.pel = c; return s, m.l, (240, 190, 120, 160), 4
def slime_l(a, i, n): return slime(a, i, n, 1.55)
def slime_m(a, i, n): return slime(a, i, n, 1.05, 2)
def slime_s(a, i, n): return slime(a, i, n, .68, 4)

from village import crawler, onryo, spider      # the crawling child, the woman behind her hair, the spider woman

def _fall(D, Y, pv, X=None): return [('death', 0, 12, d, pv, ((X or (0,) * 12)[k], y, 0)) for k, (d, y) in enumerate(zip(D, Y))]      # knocked off the feet, down at 5, a bounce, still
def _held(D, pv, of): return [('drained', k, 6, d, pv, of) for k, d in enumerate(D)]
HFALLS = dict(frank=FFALL, frank_h=[('death_h', *q[1:]) for q in FFALL],
    crawler=_fall((6, 22, 50, 95, 140, 172, 164, 160, 168, 174, 177, 178), (2, 6, 12, 14, 11, 3, 7, 9, 6, 2, 1, 1), (0, 16, 0)),
    onryo=_fall((8, 20, 36, 55, 74, 88, 82, 80, 85, 88, 90, 90), (0, 3, 4, 1, -8, -14, -10, -8, -12, -14, -15, -15), (0, 30, 0), (0, 0, 1, 3, 5, 6, 6, 6, 6, 6, 6, 6)),
    spider=_fall((6, 20, 45, 85, 125, 152, 145, 142, 148, 154, 157, 158), (2, 7, 12, 15, 13, 10, 14, 16, 13, 10, 9, 9), (0, 24, 0)))
HDRAINS = dict(crawler=_held((20, 25, 28, 24, 19, 17), (0, 14, 0), (0, 6, 0)), onryo=_held((8, 12, 14, 11, 7, 6), (0, 0, 0), (0, 0, 0)), spider=_held((8, 11, 13, 11, 7, 6), (0, 10, 0), (0, 2, 0)))
