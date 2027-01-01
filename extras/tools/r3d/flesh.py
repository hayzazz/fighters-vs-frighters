"""v65: the toolbox for the finer monsters. Smooth keys (curves instead of straight lines between poses), arms that swing round the shoulder, feet that roll from heel to toe, hands with knuckles, folds in cloth, hair in strands."""
import math
import numpy as np
from core import *
UP = V(0, 1, 0); T_ = math.tau; K = dict
def curve(base, T, u):
    """T = [(time, {what changes})...]: every value keeps its last setting until a key changes it, and runs through its keys on a smooth curve that never overshoots"""
    ts = [t for t, _ in T]; full = []; q = dict(base)
    for _, d in T: q = {**q, **d}; full.append(q)
    if u <= ts[0]: return dict(full[0])
    if u >= ts[-1]: return dict(full[-1])
    j = max(k for k in range(len(ts)) if ts[k] <= u); h = ts[j + 1] - ts[j]; x = (u - ts[j]) / h; out = {}
    def slope(f, k):
        if k == 0 or k == len(ts) - 1: return 0.
        a, b = (f[k] - f[k - 1]) / (ts[k] - ts[k - 1]), (f[k + 1] - f[k]) / (ts[k + 1] - ts[k]); return 0. if a * b <= 0 else 2 * a * b / (a + b)
    def one(f): p0, p1, m0, m1 = f[j], f[j + 1], slope(f, j) * h, slope(f, j + 1) * h; return p0 * (1 + 2 * x) * (1 - x) ** 2 + m0 * x * (1 - x) ** 2 + p1 * x * x * (3 - 2 * x) + m1 * x * x * (x - 1)
    for k, v in full[j].items(): out[k] = v if isinstance(v, str) or v is None else tuple(one([f[k][c] for f in full]) for c in range(len(v))) if isinstance(v, tuple) else one([f[k] for f in full])
    return out
def gait(u, L, up, toe=20, heel=26, st=.58):
    """one foot of a walk: (forward, lift, pitch). Lands on the heel, rolls over, leaves from the toe, swings through"""
    u %= 1; ss = lambda x: x * x * (3 - 2 * x)
    if u < st:
        t = u / st; x = L - 2 * L * t; pit = toe * max(0, 1 - t / .16) if t < .16 else -heel * ss(max(0, (t - .62) / .38)); return x, 0., pit
    t = (u - st) / (1 - st); return -L + 2 * L * ss(t), up * math.sin(math.pi * min(1, t * 1.06)) ** 1.1, -heel * (1 - ss(min(1, t / .45))) if t < .45 else toe * ss((t - .45) / .55)
def reach(sh, ang, r, z, l1, l2, out=.55):
    """an arm by the clock: ang 0 = hanging, 90 = straight ahead, 180 = over the head, negative = behind him. r = how far stretched. z = sideways. returns elbow, wrist"""
    a = math.radians(ang); L = (l1 + l2) * min(.985, r); d = V(math.sin(a), -math.cos(a), 0); h = sh + d * math.sqrt(max(1, L * L - z * z)) + V(0, 0, z); return ik(sh, h, l1, l2, V(-math.cos(a), -math.sin(a), (1 if z >= 0 else -1) * out))
def turn(v, ax, deg): a = math.radians(deg); ax = norm(ax); return v * math.cos(a) + np.cross(ax, v) * math.sin(a) + ax * np.dot(ax, v) * (1 - math.cos(a))
def hand(s, M, w, d, pal, cu=.3, k=1.0, spread=.3, side=1, seg=1.0, nail=None, thumb=None, fat=1.0):
    """a hand with a back, knuckles, three joints to a finger and a ball under the thumb. cu 0 = open, 1 = fist. returns the middle of the palm"""
    d = norm(d); pal = norm(pal - d * np.dot(pal, d) + 1e-6); ax = np.cross(d, pal) * side; P = lambda x, y, z: w + (d * x + pal * y + ax * z) * k; F = frame_from(d, pal); th = cu if thumb is None else thumb
    s.group(1.3 * k); s.cone(M, P(-1.5, 0, 0), P(2, 0, 0), 3.7 * k * fat, 4.0 * k * fat); s.ell(M, P(5.2, -.2, 0), (5.6 * k, 3.2 * k * fat, 5.6 * k), F); s.ell(M, P(8.4, -.4, .2), (3.0 * k, 2.8 * k * fat, 5.9 * k), F); s.ell(M, P(3.8, 1.6, -3.6), (4.0 * k, 2.4 * k, 2.6 * k), F)
    for q in range(4):
        z = (q - 1.5) * 2.95; a = P(9.6 - abs(q - 1.3) * .8, -.9, z); f = norm(d + ax * (q - 1.5) * spread * (1 - .85 * cu)); L = (4.6, 5.2, 4.9, 3.9)[q] * seg * k; w_ = (1.95, 2.0, 1.95, 1.7)[q] * k * fat; v = lambda t: f * math.cos(t) + pal * math.sin(t); t1 = .10 + cu * (1.25 + .06 * q); t2 = t1 + .16 + cu * 1.45; t3 = t2 + .14 + cu * .95
        s.group(.35 * k); s.ell(M, a, (w_ * 1.18,) * 3); b = a + v(t1) * L; s.cone(M, a, b, w_ * .98, w_ * .94); c = b + v(t2) * L * .74; s.cone(M, b, c, w_ * .96, w_ * .86); e = c + v(t3) * L * .56; s.cone(M, c, e, w_ * .86, w_ * .66)
        if nail is not None: s.group(); n = turn(v(t3), np.cross(f, pal), -90); s.ell(nail, e + n * w_ * .34 + v(t3) * w_ * .34, (w_ * .66, w_ * .40, w_ * .56), frame_from(v(t3), n))
    a = P(3.6, 1.2, -4.8); u = norm(d * (.72 - .05 * th) - ax * (.80 - .75 * th) + pal * (.30 + .55 * th)); s.group(.5 * k); b = a + u * 4.9 * k * seg; s.cone(M, a, b, 2.4 * k * fat, 2.1 * k * fat); g = norm(u + d * .35 + pal * .2 + ax * .5 * th); e = b + g * 3.9 * k * seg; s.cone(M, b, e, 2.05 * k * fat, 1.5 * k * fat)
    if nail is not None: s.group(); s.ell(nail, e + g * .4 * k - pal * .8 * k, (1.5 * k, .9 * k, 1.2 * k), frame_from(g, -pal))
    return P(6, 0, 0)
def folds(s, grp, m, a, b, r, n=3, ph=0., at=(.55, 1.), slant=.9, w=.2, lit=True):
    """creases in a sleeve or trouser leg between a and b: short slanted lines where the cloth is squeezed, with a lit edge above each"""
    L = np.linalg.norm(b - a); d = (b - a) / L; e1 = norm(np.cross(d, V(.13, .2, 1))); e2 = np.cross(d, e1)
    def f(P, N):
        q = P - a; t = q @ d / L; an_ = np.arctan2(q @ e2, q @ e1); u = (t - at[0]) / (at[1] - at[0]) * n + slant * np.sin(an_ + ph) * .5; fr = np.mod(u, 1); on = (t > at[0] - .04) & (t < at[1] + .02) & (np.sin(an_ * 1.5 + np.floor(u) * 2.3 + ph) > -.25); return np.where(on & (fr < w), -1, np.where(lit & on & (fr > w) & (fr < w * 1.9), -3, 0))
    s.tex.append(((grp,), f))
def rags(s, m, ring, drop, seed=0, th=.8, sway=V(0, 0, 0)):
    """torn edge: a row of uneven teeth hanging from a ring of points"""
    for q in range(len(ring) - 1): a, b = ring[q], ring[q + 1]; j = (q * 7 + seed) % 5; s.tri(m, a, b, (a + b) / 2 + drop * (.45 + .22 * j) + sway * (.6 + .2 * j), th)
def ringpts(c, d, r, n, r2=None, a0=0., a1=T_):
    d = norm(d); e1 = norm(np.cross(d, V(.13, .2, 1)) if abs(d[2]) < .9 else np.cross(d, UP)); e2 = np.cross(d, e1); return [c + e1 * math.cos(t) * r + e2 * math.sin(t) * (r2 or r) for t in np.linspace(a0, a1, n + 1)]
def strand(s, m, o, v, L, g, r=1.6, n=5, wav=0., ph=0., tip=.3, side=V(0, 0, 1)):
    """one lock of hair: leaves the head along v, bends towards g (gravity, wind)"""
    pts, p, d = [o], o, norm(v)
    for j in range(n): t = (j + 1) / n; d = norm(d + g * (1.9 / n)); p = p + d * L / n + side * wav * math.sin(ph + t * 5) * t; pts.append(p)
    s.chain(m, pts, [r * (1 - .25 * t) if t < .6 else r * (.85 * (1 - t) / .4) + tip for t in np.linspace(0, 1, n + 1)])
def hang(C, Rr, G, az, L, th0=18., th1=98., n=7, wav=0., ph=0., inw=.10):
    """the path of one lock of wet hair in head space: over the skull first, then straight down along G"""
    a = math.radians(az); f = lambda t: C + Rr * np.array((math.sin(math.radians(t)) * math.cos(a), math.cos(math.radians(t)), math.sin(math.radians(t)) * math.sin(a))); pts = [f(t) for t in np.linspace(th0, th1, 4)]; p = pts[-1]; g = norm(G); out = np.array((math.cos(a), 0, math.sin(a)))
    for j in range(1, n + 1): u = j / n; pts.append(p + g * L * u - out * inw * L * u * u + np.array((0, 0, 1)) * wav * math.sin(ph + u * 4) * u)
    return pts
def lock(s, m, hl, pts, r, tip=.25):
    n = len(pts) - 1; s.chain(m, [hl(*p) for p in pts], [r * (.8 if j == 0 else 1.) * (1 if j / n < .5 else 1 - ((j / n - .5) / .5) ** 1.4) + tip for j in range(n + 1)])
