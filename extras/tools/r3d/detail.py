"""Surface detail for the two biggest bosses, drawn the way a pixel artist would put it on by hand: muscle creases, strands of hair, scales, suckers, folds, stitching.
Everything is fixed to the part it lies on (distance along the bone, angle round it), so it moves with the body and never swims. A pattern returns, per point: -1 a step darker, -3 a step lighter, -2 a line, > 0 another material, 0 nothing."""
import math
import numpy as np
from core import *
from outfits import _n3, Lazy
LF = V(0, 0, 1); AR = np.array; pi = math.pi
def cells(q, size, seed=0, jit=.8):
    """3D cell pattern: (distance to the nearest edge between two cells, a random number per cell). Scales, cracks, wet skin"""
    g = q / size; i0 = np.floor(g); d1 = np.full(len(q), 9.); d2 = d1.copy(); idn = np.zeros(len(q))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i0 + (dx, dy, dz); h = np.sin(c @ AR((127.1, 311.7, 74.7)) + seed) * 43758.5453; r1 = h - np.floor(h); h2 = r1 * 917.3; r2 = h2 - np.floor(h2); h3 = r2 * 713.7; r3 = h3 - np.floor(h3)
                p = c + .5 + (np.stack([r1, r2, r3], 1) - .5) * jit; d = np.linalg.norm(g - p, axis=1); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idn = np.where(m, r3, idn); d1 = np.minimum(d1, d)
    return (d2 - d1) * size, idn
def over(*L):      # the first pattern that has something to say wins
    o = L[-1]
    for a in L[-2::-1]: o = np.where(a != 0, a, o)
    return o
def curve(u, a, pts, w, v=-2, taper=.35):
    """a brush line on a limb: pts = [(distance along the bone, angle in degrees, ...)], thinner at both ends"""
    P = AR(pts, float); best = np.full(len(u), 9.); T = np.zeros(len(u)); n = len(P) - 1
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[i + 1]; dx, dy = x1 - x0, y1 - y0; t = np.clip(((u - x0) * dx + (a - y0) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1); d = np.hypot(u - x0 - dx * t, a - y0 - dy * t); m = d < best; best = np.where(m, d, best); T = np.where(m, (i + t) / n, T)
    return np.where(best < w * (taper + (1 - taper) * np.sin(pi * np.clip(T, .02, .98)) ** .6), v, 0)
SEE = V(0, 0, -1)
def limb(b, a, b_, side):
    """coordinates on a limb from a to b_: u = distance along it, y = arc length round it, 0 = the middle of what the camera sees, + towards `side`"""
    ax = norm(b_ - a); see = (b.s.V0 @ b.s.GR).T @ SEE; e1 = norm(see - ax * (see @ ax) + 1e-6); e2 = np.cross(ax, e1); e2 = e2 if e2 @ side > 0 else -e2
    def f(P): q = P - a; u = q @ ax; x, y = q @ e1, q @ e2; return u, np.arctan2(y, x) * np.hypot(x, y)
    return f
def fish(u, y, s_, mask):      # rows of overlapping scales
    row = np.floor(u / s_); f = np.mod(y / s_ + .5 * np.mod(row, 2), 1) - .5; t = u / s_ - row; r = np.hypot(f * 1.02, t); return np.where(mask, np.where((np.abs(r - .60) < .115) | (t > .60) & (np.abs(f) > .44), -2, np.where((r < .40) & (t > .10), -3, 0)), 0)
def armframe(b, sd):
    a, el, h, d = b.arm[sd]; up = norm(el - a); fl = d - up * (d @ up); fl = fl if np.linalg.norm(fl) > .12 else V(.9, .2, 0); ex = -up + d * (up @ d); ex = ex if np.linalg.norm(ex) > .12 else V(.2, .9, 0); return a, el, h, up, d, limb(b, a, el, fl), limb(b, el, h, ex)
def armlines(b, sd):
    """the point of the shoulder muscle, biceps and triceps on either side of it, the long muscles of the forearm. + = the side of the biceps"""
    a, el, h, up, d, A, B = armframe(b, sd); L1, L2 = np.linalg.norm(el - a), np.linalg.norm(h - el); R_ = b.st.get('ar', 4.7) * 1.25; w = .46 / b.k + .10; q = lambda L, P: [(x * L, y * R_) for x, y in P]
    def f(P, N):
        u, y = A(P); hi = u < L1 * .98; x, v = u / L1, y / R_
        p1 = over(curve(u, y, q(L1, [(.14, 1.05), (.34, .66), (.52, .10), (.36, -.44), (.18, -.90)]), w * 1.2), curve(u, y, q(L1, [(.52, .10), (.72, .06), (.98, .16)]), w * 1.1), curve(u, y, q(L1, [(.52, -.34), (.72, -.52), (.88, -.40), (.96, -.20)]), w),
                  curve(u, y, q(L1, [(.10, .42), (.26, .32), (.40, .16)]), w * .8, -1), curve(u, y, q(L1, [(.08, -.12), (.24, -.08), (.40, .02)]), w * .8, -1), np.where((np.abs(v - .42) < .13) & (x > .58) & (x < .84), -3, 0), np.where((np.abs(v + .20) < .10) & (x > .58) & (x < .80), -3, 0))
        u, y = B(P); x, v = u / L2, y / R_
        p2 = over(curve(u, y, q(L2, [(-.02, -.10), (.18, .10), (.42, .16), (.70, .02), (.96, -.04)]), w * 1.1), curve(u, y, q(L2, [(.04, -.46), (.28, -.34), (.56, -.24)]), w), curve(u, y, q(L2, [(.06, .62), (.30, .66), (.60, .42)]), w * .9), np.where((np.abs(v - .38) < .12) & (x > .14) & (x < .44), -3, 0), np.where((np.abs(v + .12) < .09) & (x > .14) & (x < .40), -3, 0))
        return np.where(hi, p1, p2)
    return f
def leglines(b, side, low=True):
    """thigh: the long front muscles and the drop above the knee; the calf. + = forward"""
    hip, kn, an_, F = b.leg[side]; Q = b.H @ V(1, 0, 0); A, B = limb(b, hip, kn, Q), limb(b, kn, an_, Q); L1, L2 = np.linalg.norm(kn - hip), np.linalg.norm(an_ - kn); R_ = b.st.get('lr', 6.0) * 1.1; w = .46 / b.k + .10; q = lambda L, P: [(x * L, y * R_) for x, y in P]
    def f(P, N):
        u, y = A(P); hi = u < L1; x, v = u / L1, y / R_
        p1 = over(curve(u, y, q(L1, [(.10, -.62), (.40, -.42), (.72, -.30), (.96, -.36)]), w * 1.1), curve(u, y, q(L1, [(.24, .36), (.54, .30), (.80, .12)]), w), curve(u, y, q(L1, [(.58, .74), (.76, .92), (.94, .60)]), w), np.where((np.abs(v + .02) < .13) & (x > .30) & (x < .64), -3, 0), curve(u, y, q(L1, [(.90, -.42), (1.0, .10), (.92, .62)]), w, -1))
        u, y = B(P); p2 = over(curve(u, y, q(L2, [(.04, -.62), (.32, -.30), (.62, -.56)]), w), curve(u, y, q(L2, [(.10, .20), (.44, .30), (.82, .16)]), w * .9), curve(u, y, q(L2, [(.02, -.4), (.10, .2), (.03, .7)]), w, -1)) if low else np.zeros(len(P), int)
        return np.where(hi, p1, p2)
    return f
def strands(pts, n, seed, w=.30, tone=-1, wob=1.0):
    """lines along a lock of hair, a beard or a tentacle; pts = the points of the chain it is made of"""
    Q = AR(pts, float); D = Q[1:] - Q[:-1]; L = np.linalg.norm(D, axis=1) + 1e-6; X = D / L[:, None]; cum = np.concatenate([[0], np.cumsum(L)])
    def f(P, N):
        best = np.full(len(P), 1e9); an = np.zeros(len(P)); T = np.zeros(len(P)); r = np.zeros(len(P))
        for i in range(len(D)):
            q = P - Q[i]; t = np.clip(q @ X[i], 0, L[i]); v = q - t[:, None] * X[i]; d = np.linalg.norm(v, axis=1); m = d < best; e1 = norm(np.cross(X[i], V(.3, .2, 1))); e2 = np.cross(X[i], e1); best = np.where(m, d, best); an = np.where(m, np.arctan2(v @ e1, v @ e2), an); T = np.where(m, cum[i] + t, T); r = np.where(m, d, r)
        s_ = an * n / (2 * pi) + wob * .30 * np.sin(T * .42 + seed) + seed * .37; fr = np.abs(s_ - np.rint(s_)) * 2 * pi / n * np.maximum(r, .4); idn = np.mod(np.rint(s_) * 7 + int(seed * 3), 5); gap = np.sin(T * .55 + idn * 1.9 + seed) > -.55; return np.where((fr < w) & gap, np.where(idn == 2, -2, tone), np.where((fr < w * 2.4) & (idn == 4) & gap, -3, 0))
    return f
# ------------------------------------------------------------------------------------------------ Stage 7
def god(b):
    s, m, T, H = b.s, b.m, b.T, b.H; c = b.tl(0, 0, 0); tx = s.tex.append; k = b.st.get('bulk', 1.0)
    for sd in (1, -1):
        def arm(P, N, sd=sd): q = P * 1.0; e, i_ = cells(q - b.arm[sd][0], 3.1, 3 + sd); return over(armlines(b, sd)(P, N), np.where((i_ > .90) & (e > .55), -1, 0))
        tx((Lazy(lambda sd=sd: [b.arm_g[sd]]), arm))
        tx(((b.leg_g[sd],), leglines(b, sd, low=False)))
def godboots(b):
    s, m = b.s, b.m; w = .50 / b.k + .10
    for sd in (1, -1):
        hip, kn, an, F = b.leg[sd]; g0 = b.leg_g[sd] + 1; ld = norm(kn - an); Lb = np.linalg.norm(kn - an); B = limb(b, an, kn, F @ V(1, 0, 0))
        def boot(P, N, an=an, F=F, B=B):      # laces up the front, a seam, wrinkles over the ankle, a toe cap
            u, y = B(P); y = y - 3.4; q = (P - an) @ F; z = q[:, 2]; x = q[:, 0]; shaft = q[:, 1] > .5; lac = np.abs(np.mod(u * .62 + np.abs(y) * .55, 1.7) - .85) < .20
            return np.where(shaft, over(np.where((np.abs(y) < 2.6) & lac, -2, 0), np.where(np.abs(np.abs(y) - 2.9) < .22, -1, 0), curve(u, y, [(1.2, -12), (2.2, -7), (1.4, -3)], w, -2), curve(u, y, [(3.2, -13), (4.0, -8), (3.0, -4)], w, -1), np.where((np.abs(y + 8.4) < .22), -1, 0)), over(np.where(np.abs(x - 8.2 + z * z * .05) < .24, -2, 0), np.where((np.abs(x - 7.3 + z * z * .05) < .16) & (np.mod(z, 1.1) < .55), -3, 0), np.where((np.abs(q[:, 1] + 4.4) < .2) & (np.mod(x, 1.3) < .7), -3, 0)))
        tx_ = s.tex.append; tx_(((g0,), boot))
        s.group(.5); top = an + ld * Lb * b.st.get('booth', .62)      # a trim of matted fur round the top of the boot
        e1 = norm(np.cross(ld, V(.2, 0, 1))); e2 = np.cross(ld, e1); lr = b.st.get('lr', 6.0)
        for row in range(2):
            for q in range(20):
                a = (q + .5 * row) * pi / 10; v = e1 * math.cos(a) + e2 * math.sin(a); s.group(.8); s.cone(m('fur'), top + ld * (2.4 - 1.7 * row) + v * lr * .86, top - ld * (.6 + 1.7 * row + .9 * ((q * 7) % 3)) + v * lr * 1.08, 1.6, .5)
def godarm(b, sd):
    """built with the arm: a ring of old gold round the near biceps, strips of leather round both wrists"""
    s, m = b.s, b.m; a, el, h, d = b.arm[sd]; up = norm(el - a); L1 = np.linalg.norm(el - a); ar = b.st.get('ar', 4.7); fl = norm(d - up * (d @ up) + 1e-3); fw = lambda t: ar * (1.18 + .10 * math.sin(pi * t))
    if sd < 0:
        g = s.g + 1; r0 = a + up * L1 * .70 + fl * ar * .12; s.group(); s.ring(m('gold'), r0, up, ar * 1.42, 1.7); s.group(); s.ring(m('gold'), r0 + up * 2.1, up, ar * 1.36, .9); s.group(); s.ring(m('gold'), r0 - up * 2.1, up, ar * 1.38, .9); e1 = norm(np.cross(up, V(.2, .1, 1))); e2 = np.cross(up, e1)
        s.tex.append(((g,), lambda P, N: (lambda q: np.where(np.abs(np.mod(np.arctan2(q @ e1, q @ e2) * 5.5 + np.sign(q @ up) * .5, 1.8) - .9) < .24, -2, 0))(P - r0)))
    g = s.g + 1; s.group(.3)
    for q in range(4): s.cone(m('strap'), h - d * (.6 + q * 1.5) - V(0, .12 * (q % 2), 0), h - d * (1.7 + q * 1.5) + V(0, .12 * (q % 2), 0), ar * (.80 + .02 * q))
    s.tex.append(((g,), lambda P, N: (lambda u: np.where(np.abs(np.mod(u + .35 * np.sin((P - h) @ V(.4, .6, .3)), 1.5) - .1) < .17, -2, 0))((h - P) @ d)))
def godcloth(b, g2, gb):      # the skirt: heavy folds, a border of square waves in old gold, frayed and torn
    s, m, H, p = b.s, b.m, b.H, b.pel; mg, mc = m('gold'), m('cape')
    def f(P, N): q = (P - p) @ H; a = np.arctan2(q[:, 2], q[:, 0]) * 8.4; y = -q[:, 1]; return np.where(np.abs(np.mod(a + .5 * np.sin(y * .5), 2.7) - 1.35) < .26, -2, np.where(np.mod(a + .5 * np.sin(y * .5), 2.7) < .8, -1, 0))
    s.tex.append(((g2,), f))
    def hem(P, N):
        q = (P - p) @ H; a = np.arctan2(q[:, 2], q[:, 0]) * 10.4; y = -q[:, 1] - 11.6; u = np.mod(a, 3.2); key = (y > 0) & (y < 2.8) & (((np.abs(y - .3) < .3) & (u < 2.0)) | ((np.abs(y - 2.4) < .3) & (u > 1.6)) | ((np.abs(u - 1.8) < .3)) | (np.abs(u - .15) < .3)); wear = _n3(q, 3.2, 21) > .30
        fold = np.abs(np.mod(a * .5, 1.5) - .75) < .12; return np.where(key & wear, mg, np.where(fold, -2, np.where(np.mod(a * .5, 1.5) < .45, -1, np.where(_n3(q, 2.2, 5) > .72, mc, 0))))
    s.tex.append(((gb,), hem))
def cloakfolds(b, g, front, lining):
    s, m, T, H, p = b.s, b.m, b.T, b.H, b.pel; F = T @ V(1, 0, 0)
    def f(P, N):
        q = P - p; a = np.arctan2(q[:, 2], -q[:, 0]) * 11; y = q[:, 1]; w = np.sin(y * .09 + a * .5) * 1.2; fr = np.mod(a + w, 3.6); inn = N @ F > .1; tear = (_n3(np.stack([a * .8, y * .45, 0 * a], 1), 3.4, 31) > .80) & (y < -4); return np.where(tear, -2, np.where(inn, np.where(np.abs(fr - 1.8) < .3, -2, lining), np.where(np.abs(fr - 1.8) < .26, -2, np.where(fr < .9, -1, np.where((y < -26 + 1.2 * np.sin(a * 2)) & (y > -27.6 + 1.2 * np.sin(a * 2)), m('strap'), 0)))))
    s.tex.append(((g,), f))
def oldface(b, z, h):
    """the lines of a very old, very angry face: forehead, between the brows, crow's feet, under the eyes, beside the nose"""
    sk = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in b.st['c']['skin']]; fg = b.face_groups; K = b.k * z.R * b.st.get('hs', 1.0); q = lambda y, p_: z.fr(b.surf(y, p_))
    for pts, w, c, al in (([(-30, 14), (-14, 17), (2, 13), (16, 17), (32, 14)], .75, 0, .9), ([(-34, 21), (-14, 24.5), (4, 21), (18, 24), (34, 21)], .7, 0, .8), ([(-24, 29), (-6, 31), (14, 29.5), (26, 30)], .6, 1, .8), ([(-6, 8), (-4.4, 1), (-5.6, -4)], .75, 0, .95), ([(6, 8), (4.8, 1), (5.6, -4)], .75, 0, .95),
                          ([(-36, -19), (-26, -23), (-14, -21)], .75, 0, .8), ([(-34, -23.5), (-25, -27), (-16, -25)], .6, 1, .8), ([(36, -19), (26, -23), (14, -21)], .7, 0, .8), ([(-44, -10), (-52, -6)], .7, 0, .9), ([(-44, -13), (-53, -13)], .7, 0, .9), ([(-43, -16), (-51, -20)], .6, 0, .8), ([(-13, -20), (-20, -28)], .75, 0, .8)):
        z.stroke([q(*p_) for p_ in pts], w * K, sk[c], fg, al)
    for pts in ([(-30, 16.6), (-14, 19.6), (0, 16.4)], [(-24, -17.0), (-15, -16)]): z.stroke([q(*p_) for p_ in pts], .5 * K, sk[4], fg, .7)
# ------------------------------------------------------------------------------------------------ Stage 5
def scales(q, size, seed, mask, wt=.42):
    e, i_ = cells(q, size, seed, .62); return np.where(mask, np.where(e < wt * 1.25, np.where(i_ > .5, -2, -1), np.where(i_ > .66, -3, 0)), 0)
def abyss(b):
    """scales on everything that faces away from the ground, wet spots, gills, belly plates, ragged fins"""
    s, m, T, H = b.s, b.m, b.T, b.H; tx = s.tex.append; c = b.tl(0, 0, 0); sp = m('spot'); k = b.st.get('bulk', 1.0)
    def spots(q, seed, th=.66): v = _n3(q, 4.6, seed); return np.where(v > th, sp, 0)
    for sd in (1, -1):
        def arm(P, N, sd=sd):
            a, el, h, up, d, A, B = armframe(b, sd); hi = (P - el) @ up < 0; u1, y1 = A(P); u2, y2 = B(P); q = np.where(hi[:, None], P - a, P - el + 50); n = _n3(q, 5.6, 11 + sd); y = np.where(hi, y1, y2); return over(armlines(b, sd)(P, N), fish(np.where(hi, u1, u2 + 7), y, 2.3, (n > .44) & (y < 1.5 + 5 * (n - .5))), spots(q, 5 + sd, .68))
        tx((Lazy(lambda sd=sd: [b.arm_g[sd]]), arm))
        def leg(P, N, sd=sd):
            hip, kn, an, F = b.leg[sd]; Q = b.H @ V(1, 0, 0); hi = (P - kn) @ norm(kn - hip) < 0; u1, y1 = limb(b, hip, kn, Q)(P); u2, y2 = limb(b, kn, an, Q)(P); q = np.where(hi[:, None], P - hip, P - kn + 40); n = _n3(q, 5.6, 14 + sd); y = np.where(hi, y1, y2); return over(leglines(b, sd)(P, N), fish(np.where(hi, u1, u2 + 7), y, 2.3, (n > .45) & (y < 2.0 + 5 * (n - .5)) & (P[:, 1] > an[1] + 1)), spots(q, 7 + sd, .68))
        tx(((b.leg_g[sd], b.leg_g[sd] + 1), leg))
    def body(P, N): q = (P - c) @ T; y, z, x = q[:, 1], q[:, 2], q[:, 0]; rib = (np.abs(z) > 5.5) & (y > 5) & (y < 16) & (np.abs(np.mod(y + np.abs(z) * .5, 2.9) - 1.4) < .30); return over(np.where(rib, -2, 0), fish(-y, np.arctan2(z, -x) * 9, 2.3, x < 1.5), spots(q, 2))
    tx(((b.body_g,), body))
def abyssarm(b, sd):
    s, m = b.s, b.m; ar = b.st.get('ar', 4.7)
    if 1:      # a ragged fin of skin and spines from the elbow down the forearm
        a, el, h, d = b.arm[sd]; up = norm(el - a); bk = norm(up * .9 - d * (up @ d) * .9 + V(-.15, .1, sd * .30)); L = np.linalg.norm(h - el); P0 = [el + d * L * t + bk * ar * .55 for t in (.02, .22, .42, .62, .80)]; tip = [P0[i] + bk * (6.4, 8.0, 6.8, 5.0, 3.0)[i] - d * (4.6, 4.0, 3.0, 2.0, 1.2)[i] for i in range(5)]; g = s.g + 1; s.group(.2)
        for i in range(4): md = (tip[i] + tip[i + 1]) / 2 * .72 + (P0[i] + P0[i + 1]) / 2 * .28; s.tri(m('wing'), P0[i], P0[i + 1], md, .4); s.tri(m('wing'), P0[i], md, tip[i], .4); s.tri(m('wing'), P0[i + 1], md, tip[i + 1], .4)
        for i in range(5): s.group(); s.cone(m('skin2'), P0[i], tip[i], 1.05, .35)
def suckers(b, pts, rs, big):
    """rings round a tentacle and two rows of suckers down the side that is seen"""
    s, m = b.s, b.m; Q = AR(pts, float); D = Q[1:] - Q[:-1]; L = np.linalg.norm(D, axis=1) + 1e-6; X = D / L[:, None]; cum = np.concatenate([[0], np.cumsum(L)]); gg = s.g; sk = m('sucker')
    def f(P, N):
        best = np.full(len(P), 1e9); T = np.zeros(len(P)); S_ = np.zeros(len(P)); see = b.s.V0.T @ V(.25, 0, -1)
        for i in range(len(D)): q = P - Q[i]; t = np.clip(q @ X[i], 0, L[i]); v = q - t[:, None] * X[i]; d = np.linalg.norm(v, axis=1); w = norm(np.cross(X[i], see)); c = d < best; best = np.where(c, d, best); T = np.where(c, cum[i] + t, T); S_ = np.where(c, v @ w, S_)
        U = np.mod(T, 3.1); R_ = np.clip(1.15 - T * .016, .45, 2) * (1 if big else .8); d1 = np.hypot(U - 1.55, S_ - .1); ringl = np.abs(np.mod(T + .4 * np.abs(S_), 3.1)) < .24; return np.where((T > 3) & (d1 < R_ * .42), -2, np.where((T > 3) & (d1 < R_), sk, np.where(ringl, -1, 0)))
    s.tex.append(((gg,), f))
def cranium(b, g, face):
    """the skull of the Drowned Dreamer: branching veins, wrinkles over the brow, spots, a crust of barnacles at the back"""
    s, m, HR = b.s, b.m, b.HR; hc = b.hc; sp = m('spot')
    def f(P, N):
        q = (P - hc) @ HR; x, y, z = q.T; F = lambda o: _n3(q * V(1, 1, 1) + o, 8.5, 41); a = F(0); g_ = np.abs(F(.6) - a) * 1.6; up = y > 3; vein = up & (np.abs(a - .5) < np.minimum(.030, g_ * .8)) & (_n3(q, 11, 44) > .40); wr = (x > 3) & (y > 7.6) & (y < 15) & (np.abs(np.mod(y - .028 * z * z + .5 * np.sin(z * .5), 2.5) - 1.25) < .26) & (np.abs(z) < 9 + 1.5 * np.sin(y * 2))
        v = _n3(q, 4.4, 45); return over(np.where(wr, -2, 0), np.where(vein, -2, 0), np.where((v > .70) & (x < 9), sp, 0), fish(-y - x * .5, np.arctan2(z, -x) * 13, 2.5, (x < -7) & (y < 11) & (_n3(q, 6, 46) > .42)))
    s.tex.append(((g,), f))
def kelp(b):
    """weed and rope hanging from his hips, with a few shells caught in it"""
    s, m, p, H = b.s, b.m, b.pel, b.H; k = b.st.get('bulk', 1.0) ** .8; lg, sw, ph = b.g('lag'), b.g('sway'), b.g('ph')
    for i, (a, L) in enumerate(((-78, 13), (-55, 19), (-34, 11), (30, 15), (58, 20), (84, 12), (-104, 17))):
        a = math.radians(a); o = p + H @ (V(math.cos(a), 0, math.sin(a)) * 9.6 * k + V(0, .5, 0)); pts = [o + V(-lg * .04 * t * t * .3 + .9 * math.sin(t * .9 + ph + i), -L * t / 5, sw * .06 * t * t + .8 * math.cos(t * 1.1 + ph + i * 2)) for t in range(6)]; pts = [V(max(q[0], p[0] - 7 * k) if b.g('lie') else q[0], q[1] if b.p.get('rot') else max(q[1], 1.0), q[2]) for q in pts]; s.group(.3); s.chain(m('kelp'), pts, [1.0, 1.35, 1.2, 1.3, 1.0, .4])
        if i % 2 == 0: s.group(); [s.ell(m('kelp'), pts[j] + V(.6, 0, -.8), (1.7, .9, 1.2)) for j in (2, 4)]
    s.group(.4)
    for i in range(18): a0, a1 = i * pi / 9, (i + 1) * pi / 9; f = lambda a, e: b.tl(0, 2.6, 0) + b.T @ V(math.cos(a) * 8.6 * k ** .9, e, math.sin(a) * 9.9 * k); s.group(.2); s.cone(m('rope'), f(a0, .7), f(a1, -.7), 1.25)
def wingveins(b, g):
    s, m = b.s, b.m; r = b.tl(-5, 18, 0); sp = m('wing2')
    s.tex.append(((g,), lambda P, N: (lambda q: np.where(np.abs(_n3(q, 11, 71) - .5) < .020, -1, 0))(P - r)))      # a few thin veins wandering through the skin of the wing
