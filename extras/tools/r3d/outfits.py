"""Clothing and body parts. Each function takes the Body being built."""
import math
import numpy as np
from core import *

def mantle(b):
    s, m, tl, T = b.s, b.m, b.tl, b.T; s.group(2.2); s.cone(m('hood'), tl(-1, 22, -8.5), tl(-1, 22, 8.5), 6.4); s.cone(m('hood'), tl(-1, 17, -11), tl(-1, 17, 11), 5.8); s.ell(m('hood'), tl(2.0, 19.6, 0), (7.6, 5, 10.4), T)
def navycoat(b):
    """Jane: a long navy trench coat, double-breasted and belted tight, with a short shoulder cape and a turned-up collar over a grey shirt and scarf; bandolier of brass cartridges"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; tg = b.body_g; c0 = tl(0, 0, 0); lag, sw = b.g('lag'), b.g('sway')
    def f(P, N): d = (P - c0) @ T; w = np.clip(d[:, 1] - 12.5, 0, 12) * .46; return np.where((d[:, 0] > 2) & (np.abs(d[:, 2]) < w), m('shirt'), 0)
    s.tex.append(((tg,), f)); b.sheet('coat', tl, T, 20.5, 10.4, 7.2, 47, 10.5, 1.7); _coatfront(b, 'coat', 25.4, 13.0, 2.2, 3.4, 'lapel')
    s.group(1.8); s.cone(m('coat'), p + H @ V(0, 3, 0), p + H @ V(0, -5, 0), 7.7, 9.0)      # the skirt of the coat flares out under the belt
    s.group(2.2); s.cone(m('coat'), tl(-1, 21.4, -8.4), tl(-1, 21.4, 8.4), 6.0); s.cone(m('coat'), tl(-1.8, 17.2, -10.6), tl(-1.8, 17.2, 10.6), 5.2); s.ell(m('coat'), tl(4.0, 18.2, -8.0), (4.2, 5.0, 4.4), T); s.ell(m('coat'), tl(4.0, 18.2, 8.0), (4.2, 5.0, 4.4), T)
    s.group(.8)
    for z in (-1, 1): s.quad(m('lapel'), tl(4.6, 22.6, z * 6.2), tl(8.8, 17.6, z * 5.8), tl(8.9, 11.4, z * 1.0), tl(8.0, 19.6, z * 2.6), .8)
    for y in (10.6, 7.4):
        for z in (-1, 1): s.group(); s.ell(m('silver'), tl(8.5, y, z * 3.4), (.9, 1.05, 1.05), T)
    s.group(1.2); s.cone(m('scarf'), tl(-.6, 23.4, -4.6), tl(-.6, 23.4, 4.6), 5.4); s.ell(m('scarf'), tl(5.4, 21.6, -.4), (2.8, 2.6, 3.4), T); s.group()
    for z in (-1, 1): s.quad(m('coat'), tl(-6, 21, z * 5.4), tl(5.0, 20, z * 7.4), tl(1.2, 26.0, z * 12.6), tl(-9.2, 30, z * 11.8), .9)      # turned-up collar
    s.group(); s.ell(m('strap'), tl(.3, 4.2, 0), (8.6, 1.9, 9.0), T); s.group(); s.box(m('silver'), tl(8.7, 4.2, -.6), (.9, 2.3, 2.6), T, .6); s.group(); s.chain(m('strap'), [tl(8.4, 3.6, -3.4), p + H @ V(8.6 - lag * .2, -4, -4.6), p + H @ V(8.0 - lag * .5, -10, -5.2 + sw * .3)], [1.2, 1.3, .8])
    s.group(); pts = [tl(-1, 24, 8), tl(6.6, 19.6, 5.2), tl(9.0, 13, -1.4), tl(7.6, 5.4, -7.8)]; s.chain(m('leather'), pts, [1.6] * 4)
    for k in range(4): a = pts[1] + (pts[2] - pts[1]) * (k * .33) if k < 3 else pts[2] + (pts[3] - pts[2]) * .4; s.group(); s.cone(m('gold'), a + T @ V(1.4, -1.9, 0), a + T @ V(1.6, 2.3, 0), 1.0, .5)
    s.group(.8); s.box(m('leather'), tl(1, -.8, -10.8), (3.4, 4.2, 2.1), T, 1.2); s.group(); s.box(m('strap'), tl(1, 1.6, -11.4), (3.6, 1.5, 2.0), T, .7)
def rags(b): b.rags('rag', b.H, -1, 8.6 * b.st.get('bulk', 1) ** .8, b.st.get('ragl', 12))
def strap(b):
    s, m, tl = b.s, b.m, b.tl; k = b.st.get('bulk', 1.0) ** .7; s.group(); s.chain(m('leather'), [tl(-1, 24, 8), tl(6.4 * k, 19, 5), tl(8.2 * k, 13, -1), tl(7 * k, 6, -7)], [1.7] * 4)
def torn(b):       # torn shirt: jagged hem and a bare, wounded patch on the chest
    s, m, tl, T = b.s, b.m, b.tl, b.T; b.rags('top', T, 3, 8.8 * b.st.get('bulk', 1) ** .8, 8, 1); k = b.st.get('bulk', 1) ** .7; tg = b.body_g; c = tl(8 * k, 14.5, -2)
    def f(P, N):
        d = P - c; r = np.hypot(d[:, 1] * 1.1 + d[:, 2] * .4, d[:, 2]) + 1.1 * np.sin(d[:, 1] * 1.6)
        if b.st.get('run') or b.p.get('clean'): return np.where(r < 3.4, m('skin'), 0)      # the runner bends double: one clean hole in the shirt, or it turns into stripes
        return np.where(r < 2.2, m('red'), np.where(r < 4.9, m('skin'), 0))
    s.tex.append(((tg,), f))
def dungarees(b):
    """the thrower: denim dungarees straight over his bare chest, one strap gone, a bib with a pocket"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; s.group(2.0); s.ell(m('pants'), tl(1.0, 5.0, 0), (9.4, 6.4, 10.8), T); s.ell(m('pants'), p + H @ V(0, -1, 0), (8.8, 6.4, 10.6), H)
    s.group(.8); q = lambda y, z, x=0: tl(9.0 + x + (17 - y) * .08, y, z); s.quad(m('pants'), q(15.4, -5.4), q(15.4, 5.4), q(5, 6.6, .6), q(5, -6.6, .6), 1.4); s.group(); s.quad(m('pants'), q(12.6, -2.9, 1.5), q(12.6, 2.9, 1.5), q(8.0, 2.7, 1.9), q(8.0, -2.7, 1.9), .7)
    s.group(.4); s.chain(m('pants'), [tl(9.4, 15.0, 4.6), tl(7.6, 21.6, 6.6), tl(-1, 24.4, 6.6), tl(-9, 16, 2)], [1.7] * 4); s.group(.4); s.chain(m('pants'), [tl(9.8, 15.0, -4.6), tl(11.4, 10.4, -6.4), tl(11.2 - b.g('lag') * .2, 4.6, -7.6 + b.g('sway') * .3)], [1.6, 1.5, 1.0])      # the near strap has torn and hangs down
    for z in (-4.6, 4.6): s.group(); s.ell(m('brass'), tl(10.8, 14.6, z), (.9, 1.3, 1.3), T)
def wristband(b, el, h, d): s, m = b.s, b.m; s.group(); s.cone(m('wrist'), el + (h - el) * .62, h - d * .6, b.st.get('ar', 4.7) * .92, b.st.get('ar', 4.7) * .84)
def cord(b):      # a rope for a belt, one end hanging
    s, m, tl, T = b.s, b.m, b.tl, b.T; s.group(); s.ell(m('cord'), tl(.4, 4.0, 0), (8.6, 1.5, 9.4), T); s.group(.5); s.ell(m('cord'), tl(8.8, 4.0, -2.4), (1.6, 1.8, 1.8), T); s.cone(m('cord'), tl(8.8, 3.4, -2.6), tl(9.0 - b.g('lag') * .2, -3.6, -3.4), 1.0, .8)
def amulet(b):      # a gold collar with a glowing stone, still around a dead man's neck
    s, m, tl = b.s, b.m, b.tl; s.group(.6); s.chain(m('gold'), [tl(-1, 22.8, -8.4), tl(6.2, 20.0, -6.0), tl(8.6, 17.6, 0), tl(6.2, 20.0, 6.0), tl(-1, 22.8, 8.4)], [1.7, 1.8, 2.0, 1.8, 1.7]); s.group(); s.ell(m('gold'), tl(9.4, 14.6, 0), (1.6, 3.2, 3.2), b.T); s.group(); s.ell(m('gem'), tl(10.6, 14.6, 0), (1.2, 1.9, 1.9), b.T)
def boneplate(b):      # what is left of a soldier's armour: a dented plate on the near shoulder and a strap across the ribs
    s, m, tl, T = b.s, b.m, b.tl, b.T; s.group(.8); s.ell(m('helm'), tl(-.6, 22.4, -10.8), (5.6, 3.4, 4.6), T @ rx(-24)); s.group(); s.ell(m('helm'), tl(-.6, 19.6, -13.0), (4.8, 2.6, 3.4), T @ rx(-50)); s.group(); s.chain(m('grip'), [tl(0, 22.4, -7), tl(8.0, 17.0, -2), tl(7.6, 11, 4.4)], [1.1] * 3)
def quiver(b):
    s, m, tl = b.s, b.m, b.tl; lo, hi = tl(-8, 5, 6), tl(-10, 22, -8); s.group(); s.cone(m('leather'), lo, hi, 3.0, 3.8); u = norm(hi - lo)
    for q, z in ((-1.4, 0), (1.3, -1.2), (.2, 1.6)): a = hi + V(q, 0, z); s.group(); s.cone(m('fletch'), a, a + u * 6.0, 1.5, 1.2)
def ropebelt(b):
    s, m, pel, H, T = b.s, b.m, b.pel, b.H, b.T; g0 = s.g + 1; s.group(.4); s.ell(m('cord'), pel + H @ V(.2, 2.6, 0), (11.4, 1.5, 11.4), H); s.group(.4); s.cone(m('cord'), pel + H @ V(10.0, 3, -3), pel + H @ V(11.0 - b.g('lag') * .2, -8, -4), 1.2, 1.0); s.ell(m('cord'), pel + H @ V(11.0 - b.g('lag') * .2, -9, -4), (1.7, 2.0, 1.7)); s.shift(set(range(g0, s.g + 1)), -9 * b.k)
def muscle(b):
    s, m, tl, T = b.s, b.m, b.tl, b.T; k = b.st.get('bulk', 1.0); s.group(1.4)
    for z in (-1, 1): s.ell(m('skin'), tl(4.6 * k ** .7, 17, z * 4.8 * k), (4.6 * k ** .7, 4.4, 5.0 * k), T)
    for y in (10.6, 6.6):
        for z in (-1, 1): s.ell(m('skin'), tl(5.4 * k ** .7, y, z * 2.7 * k), (2.8 * k ** .7, 2.3, 2.7 * k), T)
def ribcage(b):
    s, m, tl, T = b.s, b.m, b.tl, b.T; k = m('skin'); s.group(.8); s.cone(k, tl(-2, 0, 0), tl(-1.5, 21, 0), 2.2, 2.0); s.ell(k, tl(0, .5, 0), (5, 3.6, 7.4), T); s.cone(k, tl(1, 21, -10), tl(1, 21, 10), 1.8)
    s.group(); s.cone(k, tl(7.2, 19, 0), tl(7.6, 10, 0), 1.6, 1.2)
    for i, y in enumerate((18.6, 14.8, 11.0)):
        w = 8.8 - i * .7
        for z in (-1, 1): s.group(); s.chain(k, [tl(-1.5, y + 1.6, 0), tl(-1, y + 1.4, z * w * .8), tl(3.4, y + .4, z * w), tl(7.2, y - .6, z * 2.0)], [1.2, 1.35, 1.35, 1.0])
    s.group(); s.ell(m('dark'), tl(.8, 14, 0), (4.8, 7, 6.4), T)
def loin(b): b.rags('rag', b.H, 0, 6.6, b.st.get('ragl', 13), 2, 9)
class _Lazy:      # a set of parts that is worked out when the picture is drawn (arms and hands do not exist yet when the outfit is put on)
    def __init__(s, f): s.f = f
    def __iter__(s): return iter(sorted(s.f()))
def winding(P, parts):
    """how far along the bandage every point lies. The linen is wound round the bones themselves, so it bends, swings and turns with every arm and leg. parts = (start, end, sideways axis, slant, phase)"""
    best = np.full(len(P), 1e9); y = np.zeros(len(P)); at = np.zeros((len(P), 2))
    for A, B, z, sl, ph in parts:
        u = B - A; L_ = np.linalg.norm(u) + 1e-9; u = u / L_; e2 = z - u * (z @ u); e2 = e2 / (np.linalg.norm(e2) + 1e-9); e1 = np.cross(u, e2); r = P - A; t = r @ u; d = np.linalg.norm(r - np.clip(t, 0, L_)[:, None] * u, axis=1); a, c = r @ e2, r @ e1
        k = d < best; best[k] = d[k]; y[k] = (t + sl * a + .5 * sl * c + .7 * np.sin(a * .45 + ph) + ph)[k]; at[k] = np.stack([t + ph * 3, a * 1.3 + c + ph * 5], 1)[k]
    return y, at
def bones(b, what):
    """the bones of an arm (what = ('arm', side)), a leg or the trunk, as parts for winding()"""
    z = V(0, 0, 1)
    if what == 'trunk': return [(b.tl(0, -8, 0), b.tl(0, 24, 0), b.T @ z, -.34, 0.0)]
    k, sd = what
    if k == 'arm': a, e, h, d = b.arm[sd]; q = b.T @ z; l1 = np.linalg.norm(e - a); return [(a, e, q, .42 * sd, 1.3 * sd), (e, h, q, -.46 * sd, l1 + .6), (h, h + d * 7, q, .30 * sd, l1 + 14.0)]
    hp, kn, an, F = b.leg[sd]; q = b.H @ z; return [(hp, kn, q, -.40 * sd, 2.1 * sd), (kn, an, q, .44 * sd, 17.0 + sd), (an, an + F @ V(12, -3, 0), F @ z, .5 * sd, 3.0)]
def wraps(b):
    """bandage lines over the whole body plus two loose ends"""
    s, m, tl = b.s, b.m, b.tl; sw, lag = b.g('sway'), b.g('lag'); s.group(); s.chain(m('skin'), [tl(-6, 9, -7), tl(-12 - lag * .6, 5, -10 + sw), tl(-14 - lag, -4, -10 + sw * 1.5), tl(-18 - lag * 1.3, -9, -9 + sw * 2)], [1.9, 1.8, 1.6, .9]); lo = s.g
    b.wrap_from = b.body_g
    def lines(what):
        def f(P, N): a = np.mod(winding(P, bones(b, what))[0], 4.8); return np.where(a < 1.05 / b.k, -2, np.where(a > 3.9, -1, 0))
        return f
    legs = {-1: range(b.leg_g[-1], b.leg_g[1]), 1: range(b.leg_g[1], b.body_g)}
    for sd in (-1, 1): s.tex.append((tuple(legs[sd]), lines(('leg', sd)))); s.tex.append((_Lazy(lambda sd=sd: arm_groups(b, sd)), lines(('arm', sd))))
    s.tex.append((_Lazy(lambda: set(range(b.body_g, b.arm_g[1])) - {lo}), lines('trunk')))
def arm_groups(b, sd, hands=True):
    g = set(range(b.arm_g[1], b.arm_g[-1])) if sd == 1 else set(range(b.arm_g[-1], min([q.start for q in b.hand_g.values()] or [b.face_groups[0]])))
    return g | set(b.hand_g.get(sd, ())) if hands else g
class _All:      # every body group except the head and the loose ends (resolved when rendering)
    def __init__(s, b, lo): s.b, s.lo = b, lo
    def __iter__(s): f = s.b.face_groups; return (g for g in range(1, f[0]) if g != s.lo)
def collar(b):     # broad Egyptian collar + kilt sash
    s, m, tl, T = b.s, b.m, b.tl, b.T; k = b.st.get('bulk', 1.0) ** .6; s.group(1); s.ell(m('gold'), tl(.6, 19.4, 0), (9.4 * k, 4.6, 12.0 * k), T); g_ = s.g
    def f(P, N): d = (P - tl(0, 19.4, 0)) @ T; r = np.hypot(d[:, 0], d[:, 2]) - d[:, 1] * .7; return np.where(np.mod(r, 3.6) < 1.3, m('blue'), 0)
    s.tex.append(((g_,), f)); s.group(); H = b.H; p = b.pel; s.quad(m('blue'), p + H @ V(9.4 * k, 3, -2.6), p + H @ V(9.4 * k, 3, 2.6), p + H @ V(14 * k, -14, 3.6), p + H @ V(14 * k, -14, -3.6), .8); s.group(); s.cone(m('gold'), p + H @ V(14 * k, -14.4, -3.6), p + H @ V(14 * k, -14.4, 3.6), 1.4); s.shift({s.g, s.g - 1}, -8 * b.k)
def kilt(b):      # white linen in stiff pleats, a gold hem, swinging with the legs
    s, m, H, p = b.s, b.m, b.H, b.pel; k = b.st.get('bulk', 1.0) ** .6; n = 16; lag, sw = b.g('lag'), b.g('sway'); g0 = s.g + 1; kn = [q[0] - p[0] for q in b.knees]; s.group(.5); hem = []
    for q in range(n + 1):
        a = 2 * math.pi * q / n; d = V(math.cos(a), 0, math.sin(a)); push = max(0, (kn[0] if d[2] < 0 else kn[1]) * d[0]) * .55 * abs(d[0]); r = (11.6 if q % 2 else 10.9) * k; hem.append((p + H @ (d * (8.4 if q % 2 else 8.0) * k + V(0, 3, 0)), p + H @ (d * r + V(0, -11.5, 0)) + V(d[0] * push - lag * .25, push * .22, sw * .3)))
    for (a0, c0), (a1, c1) in zip(hem[:-1], hem[1:]): s.quad(m('kilt'), a0, a1, c1, c0, .8)
    s.group(); s.chain(m('gold'), [c for _, c in hem], [.95] * (n + 1)); s.shift(set(range(g0, s.g + 1)), -5 * b.k)
def scarf(b):
    s, m, tl = b.s, b.m, b.tl; sw, lag = b.g('sway'), b.g('lag'); s.group(1); s.cone(m('scarf'), tl(0, 23.5, -4.5), tl(0, 23.5, 4.5), 5.6); s.chain(m('scarf'), [tl(-5, 23, -3), tl(-14 - lag * .8, 20, -7 + sw), tl(-21 - lag * 1.4, 13, -8 + sw * 1.6)], [3.4, 3.0, 1.2])
def cape(b):       # vampire: full cape with a red lining and a standing collar
    s, m, tl, T = b.s, b.m, b.tl, b.T; k = b.st.get('bulk', 1.0) ** .5; b.sheet('cape', tl, T, 22, 12.5 * k, 7.5, 53, 13.5, 1.6); g_ = s.g
    F = T @ V(1, 0, 0)
    def f(P, N): return np.where(N @ F > .1, m('lining'), 0)
    s.tex.append(((g_,), f)); s.group()
    for z in (-1, 1): a, c, d, e = tl(-5, 21, z * 5), tl(6, 20, z * 9), tl(4, 31, z * 17), tl(-9, 38, z * 13); s.quad(m('cape'), a, c, d, e, .9)
    cg = s.g; s.tex.append(((cg,), lambda P, N: np.where(N @ (T @ V(.7, 0, 0)) + 0 > .12, m('lining'), 0))); s.group(); s.ell(m('gold'), tl(8.2 * k, 20.4, 0), (1.4, 2.4, 2.4), T)
def vvest(b):
    s, m, tl = b.s, b.m, b.tl; k = b.st.get('bulk', 1.0) ** .7; tg = b.body_g; c = tl(0, 0, 0); T = b.T
    def f(P, N): d = (P - c) @ T; w = 1.2 + np.clip(d[:, 1] - 11, 0, 9) * .42; return np.where((d[:, 0] > 2) & (np.abs(d[:, 2]) < w) & (d[:, 1] > 10.5), m('shirt'), np.where((d[:, 0] > 2) & (np.abs(d[:, 2]) < 5.4 * k) & (d[:, 1] > 1.5), m('vest'), 0))
    s.tex.append(((tg,), f))
def wings(b):
    f = b.g('flap', math.sin(b.g('ph')) * .5); sc = b.st.get('wsc', 1.0)
    for z in (-1, 1):
        g = b.s.g + 1; b.wing(b.tl, z, 'wing', sc, f)
        if b.st.get('fine'): import detail; detail.wingveins(b, g)
def flat(b, pts):      # lying on its back: the tail trails out between the legs instead of poking through the floor
    r = max(0, min(1, (b.p.get('rot', 0) - 30) / 50)); return pts if r == 0 else [tuple(p + (q - p) * r for p, q in zip(a, c)) for a, c in zip(pts, [(-6, -2, 0), (-9, -12, -5), (-10, -22, -9), (-11, -31, -12), (-9, -39, -13)])]
def spadetail(b): b.tail('skin', b.H, flat(b, [(-6, -1, 0), (-14, -8, -4), (-22, -8, -8), (-27, 1, -10), (-26, 10, -10)]), [2.8, 2.4, 2.1, 1.8, 1.5], 'horn2')
def wolftail(b): b.tail('mane', b.H, flat(b, [(-6, 0, 0), (-14, -2, -4), (-22, -7, -7), (-29, -5, -8), (-33, 2, -8)]), [3.4, 5.4, 6.4, 5.2, .9])
def ruff(b):       # shaggy shoulders and chest
    s, m, tl = b.s, b.m, b.tl; k = b.st.get('bulk', 1.0); s.group(2.2); s.cone(m('mane'), tl(-2, 20, -8 * k), tl(-2, 20, 8 * k), 6.6)
    for a, c in [((4, 20, -4), (10.5, 11, -5)), ((5, 20, 0), (12, 10, 0)), ((4, 20, 4), (10.5, 11, 5)), ((-6, 20, 5), (-15, 14, 7)), ((-6, 20, -5), (-15, 14, -8)), ((0, 21, -9), (-2, 13, -16)), ((0, 21, 9), (-2, 13, 16))]: s.cone(m('mane'), tl(*a), tl(*c), 4.6, .8)
def armpad(b, sd, a, el):      # spiked shoulder plates that ride on the upper arm, so they turn with it instead of sliding off the shoulder
    s, m = b.s, b.m; u = norm(el - a); o = norm(b.T @ V(0, .82, sd * .57)); n = norm(o - u * .30); o = a + n * 2.6 - u * 1.0; F = frame_from(n, u); s.group(.8); s.ell(m('leather'), o, (6.2, 9.2, 8.8), F); s.group(); w = norm(np.cross(n, u))
    for q in (-3.4, 3.0): e = o + n * 4.6 + w * q; s.cone(m('horn'), e, e + norm(n + w * q * .06 + V(0, .35, sd * .3)) * 9.4, 2.2, .3)
def pauldron(b, a, el):      # John: a layered leather shoulder guard on the near arm, edged in silver
    s, m = b.s, b.m; u = norm(el - a); n = norm(norm(b.T @ V(.10, .75, -.62)) - u * .2); F = frame_from(n, u)
    for k, (q, r) in enumerate(((4.6, 4.7), (1.6, 5.3), (-1.4, 5.5))): s.group(.6); s.ell(m('pad'), a + n * (3.0 + k * 1.1) + u * (q + .6), (4.6, 3.2, r), F)
    s.group(); s.ell(m('silver'), a + n * 8.0 + u * .2, (.9, 1.2, 1.2), F); s.group(); s.ell(m('silver'), a + n * 6.0 + u * 5.6, (.8, 1.0, 1.0), F)
def armcap(b, sd, a, el):      # Jaggy's vest: two leather scales over the top of each shoulder, riding on the arm
    s, m = b.s, b.m; u = norm(el - a); n = norm(norm(b.T @ V(0, .85, sd * .53)) - u * .25); F = frame_from(n, u)
    s.group(.8); s.ell(m('vest2'), a + n * 1.2 + u * 2.6, (4.6, 4.2, 5.5), F); s.group(.8); s.ell(m('vest'), a + n * 1.9 - u * .9, (4.4, 4.6, 5.6), F); s.group(); s.ell(m('steel'), a + n * 6.0 - u * .4, (.8, 1.0, 1.0), F)
def chain_neck(b):
    s, m, tl = b.s, b.m, b.tl; s.group(); s.chain(m('gold'), [tl(1, 23, -7), tl(7.6, 18, -4), tl(9, 15.4, 0), tl(7.6, 18, 4), tl(1, 23, 7)], [1.2] * 5); s.ell(m('gold'), tl(9.6, 13.6, 0), (1.4, 2.4, 2.4))
def leathervest(b):
    """Jaggy: a sleeveless leather armour vest. A stitched breastplate over two broad bands, doubled leather on the shoulders, dull steel rivets, buckles down the side"""
    s, m, tl, T = b.s, b.m, b.tl, b.T; k = b.st.get('bulk', 1.0) ** .7; tg = b.body_g
    s.group(1.6); s.ell(m('vest2'), tl(.2, 6.2, 0), (7.9 * k, 3.6, 9.5 * k), T); s.group(1.6); s.ell(m('vest'), tl(.5, 11.4, 0), (8.3 * k, 3.7, 9.9 * k), T)
    s.group(1.6); s.ell(m('vest2'), tl(.9, 17.8, 0), (8.5 * k, 5.4, 10.4 * k), T)
    for z in (-1, 1): s.group(1); s.cone(m('vest'), tl(4.6, 22.6, z * 6.6 * k), tl(-3.4, 23.4, z * 6.8 * k), 3.5, 3.3)
    s.group(1); s.cone(m('vest2'), tl(-2.4, 23.4, -4), tl(-2.4, 23.4, 4), 3.9); s.group(1.4)
    for q in range(9): a = -2.0 + q * .5; o = tl(-1.5 + 7.2 * math.cos(a), 22.8 + .6 * (q % 2), 10.4 * math.sin(a)); s.cone(m('fur'), o, o + T @ V(3.0 * math.cos(a) - .8, -3.6 - 1.2 * (q % 2), 3.6 * math.sin(a)), 3.0, .7)      # a wolf-fur collar
    s.group(); s.chain(m('strap2'), [tl(5.6, 21, -5.4), tl(9.6, 16.8, -2.4), tl(10, 16.0, 0), tl(9.6, 16.8, 2.4), tl(5.6, 21, 5.4)], [.7] * 5)
    for z, L in ((-2.6, 3.4), (0, 4.6), (2.6, 3.4)): s.group(); s.cone(m('claw'), tl(10.2 - abs(z) * .14, 16.4 + abs(z) * .16, z), tl(10.6 - abs(z) * .1, 16.4 - L, z), 1.15, .35)
    for y, z in ((19.4, -5.4), (19.4, 4.6), (11.4, -5.6), (11.4, 4.4)): s.group(); s.ell(m('steel'), tl((8.6 if y > 15 else 8.2) * k * math.sqrt(1 - (z / (10.4 * k)) ** 2) + .6, y, z), (.8, .95, .95), T)
    for y in (6.6, 11.6): s.group(); s.box(m('belt'), tl(1.4, y, -9.7 * k), (3.8, 1.0, .9), T, .4)
def torn_vest(b): b.rags('top', b.T, 3, 8.8 * b.st.get('bulk', 1) ** .8, 7, 1)
def pcape(b): b.sheet('cape', b.tl, b.T, 20, 13, 8.5, 48, 12, 1.4)
def cassock(b):
    s, m, pel, H = b.s, b.m, b.pel, b.H; s.group(6); s.cone(m('top'), pel + H @ V(0, 3, 0), pel + H @ V(-1, -15, 0), 10, 12)
    for a, k in zip(b.ank, b.knees): s.cone(m('top'), k * .8 + pel * .2, a + (k - a) * .75, 7.6, 7.6)
    b.rags('top', H, -17, 11.5, 10, 3); s.shift({s.g, s.g - 1}, -5 * b.k)      # the robe always covers the legs

def longcoat(b):      # the scarecrow's rotten greatcoat: ragged tails, turned-up lapels, straw at the waist and wrists
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; lag, sw = b.g('lag'), b.g('sway'); b.sheet('top', tl, T, 18, 9.5, 7.5, 44, 10, 2.4)
    s.group(2); s.cone(m('top'), p + H @ V(0, 2, 0), p + H @ V(-1, -7, 0), 8.4, 9.8); b.rags('top', H, -4, 9.4, 17, 4, 12); s.group()
    for z in (-1, 1): s.quad(m('lapel'), tl(3, 24, z * 6), tl(8.6, 17, z * 5.4), tl(8.8, 9, z * 1.6), tl(7.4, 20, z * 2.2), .8)
    s.group(.4)
    for k in range(7): a = k * .9; s.cone(m('straw'), tl(8.2, 8 - k * .6, -4 + k * 1.3), tl(12.5 + (k % 2) * 2, 4 - (k % 3) * 2, -6 + k * 1.9), 1.2, .3)
def barnacles(b):
    s, m, tl = b.s, b.m, b.tl; k = b.st.get('bulk', 1.0); s.group()
    for x, y, z, r in ((-1, 25, -14, 2.6), (3, 24, -16, 2.0), (-5, 23, -15, 2.2), (0, 24.5, 14.5, 2.4), (5, 9, -7, 1.6), (6, 5, -5, 1.4)): s.ell(m('barn'), tl(x, y, z * k ** .5), (r, r, r))

def patch(b, mt, A, B, C, z=1, nu=7, nv=9, bow=1.3, wave=.95):
    """a hanging panel of cloth through three edges (top, middle, hem; each from its inner to its outer corner): rounded across, with real folds that open towards the hem"""
    s = b.s; ph = b.g('ph'); G = []
    for r in range(nv):
        t = r / (nv - 1); q = [(P * (2 * t - 1) * (t - 1) + Q * 4 * t * (1 - t) + R * t * (2 * t - 1)) for P, Q, R in zip(A, B, C)]; o, i_ = q; dn = (C[0] - A[0]) + (C[1] - A[1]); n = norm(np.cross(i_ - o, dn) * (1 if np.cross(i_ - o, dn) @ (b.H @ V(1, 0, 0)) > 0 else -1) + 1e-6)
        G.append([o + (i_ - o) * u + n * (bow * (.25 + .75 * t) * math.sin(math.pi * u) + wave * t ** .8 * math.sin(2 * math.pi * (1.75 * u + .12 * z) + .5 * math.sin(ph + z)) * math.sin(math.pi * u) ** .5) for u in (k / (nu - 1) for k in range(nu))])
    for r in range(nv - 1):
        for k in range(nu - 1): s.quad(mt, G[r][k], G[r][k + 1], G[r + 1][k + 1], G[r + 1][k], .8)
    return G
def _coatfront(b, mt, L, w=11.5, open_=3.0, out=0, trim=None):      # the two front panels of an open long coat, swinging with the legs
    s, m, p, H = b.s, b.m, b.pel, b.H; lg = b.g('lag'); L = min(L, p[1] - 2.5) if b.g('floor') else L
    g0 = s.g + 1
    for z, k in ((-1, b.knees[0]), (1, b.knees[1])):
        f = V(max(0, k[0] - p[0]) * .75 - lg * .25, 0, b.g('sway') * .4); s.group(1.0); a, c, d, e = p + H @ V(8.4, 3.5, z * open_ * .5), p + H @ V(2.0, 3.5, z * 9.4), p + H @ V(1.0, -L, z * (w + 1.2)) + f * .8, p + H @ V(9.6 + out, -L, z * (open_ + 1.6)) + f; md = p + H @ V(9.4 + out, -L * .45, z * open_) + f * .6; me = p + H @ V(3.0 + out * .6, -L * .45, z * (11.2 + out * .7)) + f * .4; G_ = patch(b, m(mt), (a, c), (md, me), (e, d), z)
        if trim: s.group(); q_ = [r_[0] + V(.5, 0, -.3) for r_ in G_[::2]] + [v_ + V(.35, .7, -.75 * math.sin(math.pi * k_ / 6) - .3) for k_, v_ in enumerate(G_[-1])]; s.chain(m(trim), q_, [1.05] * len(q_))      # braid along the edge and the hem
    s.shift(set(range(g0, s.g + 1)), -7 * b.k)      # the cloth always lies over the knees
def huntercoat(b):
    """John: long dark green coat with a shoulder cape and a high collar over a waistcoat and white cravat; bandolier of silver bolts"""
    s, m, tl, T = b.s, b.m, b.tl, b.T; tg = b.body_g; c0 = tl(0, 0, 0)
    def f(P, N): d = (P - c0) @ T; w = 2.2 + np.clip(d[:, 1] - 3, 0, 18) * .20; return np.where((d[:, 0] > 2) & (np.abs(d[:, 2]) < w) & (d[:, 1] > 2), np.where((np.abs(d[:, 2] + .4) < .8) & (np.mod(d[:, 1], 3.6) < 1.5), m('silver'), m('vest')), 0)
    s.tex.append(((tg,), f)); b.sheet('coat', tl, T, 20.5, 10.8, 7.6, 49, 10.5, 1.8); _coatfront(b, 'coat', 26, 12.5, 2.6, 3.4, 'edge')
    s.group(2.2); s.cone(m('coat'), tl(-1, 21.6, -8.8), tl(-1, 21.6, 8.8), 6.4); s.cone(m('coat'), tl(-1.8, 16.6, -11.4), tl(-1.8, 16.6, 11.4), 5.7); s.ell(m('coat'), tl(4.6, 17.5, -8.6), (4.6, 6.2, 4.6), T); s.ell(m('coat'), tl(4.6, 17.5, 8.6), (4.6, 6.2, 4.6), T)
    s.group(.8); s.ell(m('shirt'), tl(6.6, 20.6, 0), (3.0, 3.4, 3.4), T); s.cone(m('shirt'), tl(8.2, 19, -.6), tl(9.6, 12.4, -1.2), 2.4, 1.2); s.group(); s.ell(m('red'), tl(10.0, 19.2, -.4), (1.1, 1.4, 1.4), T)
    s.group()
    for z in (-1, 1): s.quad(m('coat'), tl(-6, 21, z * 5.5), tl(5.4, 20, z * 7.6), tl(1.4, 26.6, z * 13.4), tl(-9.6, 31, z * 12.4), .9)      # turned-up collar
    s.group(); pts = [tl(-1, 24, 8), tl(6.8, 19.5, 5.4), tl(9.2, 13, -1.4), tl(7.8, 5, -8)]; s.chain(m('leather'), pts, [1.7] * 4)
    for k in range(4): a = pts[1] + (pts[2] - pts[1]) * (k * .33) if k < 3 else pts[2] + (pts[3] - pts[2]) * .4; s.group(); s.cone(m('silver'), a + T @ V(1.4, -2.0, 0), a + T @ V(1.6, 2.6, 0), 1.0, .4)
def hunterkit(b):
    """crossbow slung across the back, bolt case and scabbard at the hip (whatever is in his hands is not also on his back)"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; lag = b.g('lag'); w = b.p.get('weapon', b.st.get('weapon'))
    if w != 'xbow':
        c = tl(-13 - lag * .12, 10, -3); v = norm(T @ V(-.06, .90, -.40)); n = norm(T @ V(-1, 0, -.1)); b.crossbow(c - v * 4, v, n, 0, 0)
    q0, q1 = p + H @ V(-1, -10, -11.6), p + H @ V(.5, 1, -11.0); s.group(.6); s.cone(m('leather'), q0, q1, 3.0, 3.6); s.group(); s.cone(m('silver'), q1 - V(0, .6, 0), q1 + V(0, .6, 0), 3.9)
    for a, z in ((-1.4, 0), (1.2, 1.0), (.2, -1.6)): x = q1 + V(a, 0, z); s.group(); s.cone(m('fletch'), x, x + V(0, 5.2, 0), 1.5, 1.2)
    a, e = p + H @ V(2, 2, 10.6), p + H @ V(-19 - lag * .3, -21, 13.5); s.group(); s.cone(m('leather'), a, e, 2.0, 1.5); s.cone(m('silver'), e, e + norm(e - a) * 2.4, 1.9, .8); s.group(); s.cone(m('silver'), a, a + norm(a - e) * 1.8, 2.5)
    if w not in ('sword',) and not b.st.get('free') and not b.p.get('flown'): g = a + norm(a - e) * 2; u = norm(a - e); s.group(); s.cone(m('grip'), g, g + u * 9, 1.5); s.ell(m('gold'), g + u * 10, (2.1, 2.1, 2.1)); s.group(); x = norm(np.cross(u, V(0, 0, 1))); s.cone(m('gold'), g + u - x * 5, g + u + x * 5, 1.4)
def trenchcoat(b):
    """Jones: army greatcoat, red scarf, leather webbing with vials that still glow, a scroll case on his back"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; lag, sw = b.g('lag'), b.g('sway'); b.sheet('top', tl, T, 19, 10.2, 7.4, 46, 11, 1.8); _coatfront(b, 'top', 26, 12.6, 2.6, 3.6, 'brass')
    s.group(1.6); s.cone(m('top'), p + H @ V(0, 3, 0), p + H @ V(0, -7, 0), 8.2, 9.6); s.group()
    for z in (-1, 1): s.quad(m('lapel'), tl(4.4, 23, z * 6.4), tl(9.0, 17.5, z * 6.2), tl(9.2, 11, z * 1.4), tl(8.4, 20, z * 2.0), .8)
    for y in (13.5, 9.4, .8, -3.4):
        for z in (-1, 1): s.group(); s.ell(m('brass'), tl(9.0 if y > 0 else 9.6, y, z * 3.5), (1.0, 1.15, 1.15), T)
    for z in (-1, 1): s.group(.6); s.ell(m('strap'), tl(-.4, 24.6, z * 11.0), (3.6, 1.5, 4.6), T); s.group(); s.ell(m('brass'), tl(.6, 25.8, z * 8.0), (1.0, 1.0, 1.0))
    s.group(1.4); s.cone(m('scarf'), tl(0, 23.6, -5), tl(0, 23.6, 5), 6.0); s.cone(m('scarf'), tl(5.6, 22.4, -2), tl(5.6, 22.4, 3), 3.6); s.group(.8); s.chain(m('scarf'), [tl(-6, 23, -4), tl(-14 - lag * .8, 20.5, -8 + sw), tl(-20 - lag * 1.4, 13, -9 + sw * 1.6)], [3.0, 2.8, 1.3])
    s.group(); s.chain(m('strap'), [tl(-1, 24, 8), tl(7.0, 19, 5), tl(9.4, 12.6, -1), tl(8.2, 4, -7.6)], [1.6] * 4)
    g1 = s.g + 1
    for k, (x, z, mt) in enumerate(((7.4, -7.0, 'vial'), (5.0, -9.6, 'vial2'), (8.6, 5.0, 'vial'))): a = tl(x, 1.6, z); s.group(); s.cone(m(mt), a, a - V(0, 4.6, 0), 1.7, 1.9); s.group(); s.cone(m('brass'), a + V(0, .4, 0), a + V(0, 2.0, 0), 1.3, 1.0)
    s.group(.8); s.box(m('strap'), tl(1.4, .2, -11.4), (3.2, 3.4, 2.0), T, 1.1); s.shift(set(range(g1, s.g + 1)), -8 * b.k); s.group(); s.cone(m('leather'), tl(-9, 7, -10), tl(-10, 19, 7), 3.0); s.group(); s.cone(m('brass'), tl(-9, 6.2, -11.2), tl(-9, 7.4, -9.4), 3.4)

def under_face(b, mt):
    """cuts away every part of the current group that would be drawn over the face: the shape of the face, swept towards the camera"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; h = b.st.get('hs', 1.0); to = (s.V0 @ s.GR).T @ V(0, 0, -1)
    for q in range(-3, 9):
        for c, r in (((-.6, 3.0, 0), (14.8, 13.8, 14.2)), ((3.0, -4.6, 0), (11.4, 9.2, 11.4)), ((5.4, -10.2, 0), (7.8, 6.2, 8.4)), ((9.6, -14.0, 0), (3.2, 2.8, 4.0))): s.ell(m(mt), hl(*(v * h for v in c)) + to * q * 5.0, tuple(v * h for v in r), HR, op=1, k=0)
def priestcoat(b):
    """Jerome: a long white trench coat edged in gold, with a short shoulder cape and a high collar over a black cassock and clerical collar; a crimson stole, a gold cross on a chain, beads and flasks of holy water at the belt"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; tg = b.body_g; c0 = tl(0, 0, 0); lag, sw = b.g('lag'), b.g('sway')
    def f(P, N): d = (P - c0) @ T; w = 4.4 + np.clip(d[:, 1] - 3, 0, 18) * .2; return np.where((d[:, 0] > 2) & (np.abs(d[:, 2]) < w) & (d[:, 1] > 1), m('vest'), 0)
    s.tex.append(((tg,), f)); b.sheet('coat', tl, T, 20.5, 10.6, 7.4, 49, 10.5, 1.8); _coatfront(b, 'coat', 26, 12.6, 3.6, 3.4, 'edge')
    s.group(1.6); s.cone(m('coat'), p + H @ V(-1.4, 3, 0), p + H @ V(-1.4, -5, 0), 7.4, 8.8)
    s.group(2.2); s.cone(m('coat'), tl(-1, 21.5, -8.6), tl(-1, 21.5, 8.6), 6.2); s.cone(m('coat'), tl(-1.8, 16.8, -11.2), tl(-1.8, 16.8, 11.2), 5.5); s.ell(m('coat'), tl(4.2, 17.6, -8.8), (4.4, 6.0, 4.6), T); s.ell(m('coat'), tl(4.2, 17.6, 8.8), (4.4, 6.0, 4.6), T)
    for z in (-1, 1): s.group(); s.chain(m('edge'), [tl(6.8, 11.6, z * 10.2), tl(-.6, 10.9, z * 14.8), tl(-7.0, 12.0, z * 12.4)], [.75] * 3)      # gold along the hem of the cape
    s.group(.6); s.cone(m('vest'), tl(1.2, 20.4, 0), tl(1.8, 25.0, 0), 5.8, 5.2); s.group(); s.box(m('shirt'), tl(7.0, 23.4, 0), (.9, 1.5, 2.1), T, .5)      # the white tab of the clerical collar
    s.group()
    for z in (-1, 1): s.quad(m('coat'), tl(-6, 21, z * 5.6), tl(5.0, 20, z * 7.6), tl(1.0, 26.4, z * 13.0), tl(-9.4, 30.6, z * 12.0), .9)      # turned-up collar
    def stole():      # made after the head, so that it can be cut to the outline of his chin
        g0 = s.g + 1
        for z in (-1, 1):      # the stole
            w = 2.0; P = [tl(5.0, 21.6, z * 6.4), tl(8.8, 16.0, z * 6.2), tl(9.4, 8.0, z * 5.4), p + H @ V(9.8 - lag * .1, -1, z * 4.0), p + H @ V(11.4 - lag * .25, -10, z * 4.4 + sw * .2), p + H @ V(11.6 - lag * .5, -18.5, z * 4.8 + sw * .5)]; s.group()
            for a, c in zip(P, P[1:]): s.quad(m('stole'), a + V(0, 0, -w), a + V(0, 0, w), c + V(0, 0, w), c + V(0, 0, -w), .7)
            under_face(b, 'stole')
            e = P[-1]; s.group(); s.quad(m('edge'), e + V(.4, 2.4, -w), e + V(.4, 2.4, w), e + V(.4, 0, w), e + V(.4, 0, -w), .8); q = P[4] + V(1.0, -2.0, 0); s.group(); s.cone(m('edge'), q + V(0, 2.6, 0), q - V(0, 2.6, 0), .75); s.cone(m('edge'), q + V(0, .9, -1.7), q + V(0, .9, 1.7), .75)
        s.shift(set(range(g0, s.g + 1)), -15 * b.k)
        b.over_body = set(range(g0, s.g + 1))
    b.after_head = stole
    s.group(); s.ell(m('strap'), tl(.3, 4.0, 0), (8.6, 1.9, 9.1), T); s.group(); s.box(m('edge'), tl(8.9, 4.0, 0), (.9, 2.2, 2.4), T, .6)
    g1 = s.g + 1; q = tl(10.6, 11.4, 0); s.group(); s.cone(m('edge'), q + V(0, 3.4, 0), q - V(0, 4.2, 0), .9); s.cone(m('edge'), q + V(0, .9, -2.6), q + V(0, .9, 2.6), .9); s.shift(set(range(g1, s.g + 1)), -10 * b.k)      # the cross on his chest
    s.group(.8); s.box(m('leather'), tl(1, -.6, -10.8), (3.4, 4.0, 2.1), T, 1.2); s.group(); s.box(m('strap'), tl(1, 1.8, -11.4), (3.6, 1.4, 2.0), T, .7)
    s.group(.3); r0 = p + H @ V(6.4, 1.6, -9.6)      # rosary beads swinging from the belt
    for k in range(7): t = k / 6; s.ell(m('edge'), r0 + V(-lag * .25 * t + 2.4 * math.sin(t * 3.14), -11 * t, sw * .3 * t - .4), (1.05, 1.05, 1.05))

def vampcoat(b):
    """Jracula: a long black trench coat lined in blood red, its collar standing up in two points beside his face, over a dark red waistcoat, a white shirt and a cravat with a ruby. pose['open'] = 0..1: he holds it open like a pair of wings"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; tg = b.body_g; c0 = tl(0, 0, 0); lag, sw = b.g('lag'), b.g('sway'); op = b.g('open'); F = T @ V(1, 0, 0)
    def f(P, N):
        d = (P - c0) @ T; x, y, z = d.T; w = 4.0 + np.clip(y - 3, 0, 18) * .26; nk = np.clip(y - 13.5, 0, 12) * .62
        return np.where((x > 1.5) & (np.abs(z) < w + 5 * min(1, op)) & (y > .5), np.where(np.abs(z) < nk, m('shirt'), np.where((np.abs(z + .3) < .85) & (np.mod(y, 3.4) < 1.5) & (y > 3) & (y < 13), m('silver'), m('vest'))), 0)
    s.tex.append(((tg,), f)); b.sheet('coat', tl, T, 20.8, 10.4, 7.3, 50, 11.0, 1.9); g_ = s.g; s.tex.append(((g_,), lambda P, N: np.where(N @ F > .12, m('lining'), 0)))
    if op < .5: _coatfront(b, 'coat', 27, 12.8, 3.2 + 3 * op, 3.6 + 3 * op, 'edge')
    s.group(1.6); s.cone(m('coat'), p + H @ V(-1.6, 3, 0), p + H @ V(-1.6, -5, 0), 7.2, 8.6)
    s.group(2.0); s.cone(m('coat'), tl(-1, 21.5, -8.6), tl(-1, 21.5, 8.6), 6.0); s.cone(m('coat'), tl(-1.8, 17.0, -10.6), tl(-1.8, 17.0, 10.6), 5.1); s.ell(m('coat'), tl(3.8, 17.8, -8.8), (4.2, 5.6, 4.2), T); s.ell(m('coat'), tl(3.8, 17.8, 8.8), (4.2, 5.6, 4.2), T)
    s.group(.8)
    for z in (-1, 1): s.quad(m('lining'), tl(4.4, 23.0, z * 6.2), tl(8.3, 18.0, z * 6.8), tl(8.7, 9.4, z * 3.6), tl(8.0, 18.2, z * 4.0), .8)      # lapels turned back: the lining shows
    s.group(1.0); s.cone(m('shirt'), tl(.6, 22.6, -2.6), tl(.6, 22.6, 2.6), 5.0); s.group(.8); s.ell(m('shirt'), tl(7.6, 19.0, 0), (2.0, 3.0, 2.9), T); s.cone(m('shirt'), tl(8.0, 18.4, 0), tl(9.2, 13.4, -.4), 2.2, 2.8); s.group(); s.ell(m('gem'), tl(9.7, 19.6, 0), (1.1, 1.6, 1.6), T)
    s.group()
    for z in (-1, 1): s.quad(m('coat'), tl(-6.0, 21, z * 5.6), tl(5.0, 20.2, z * 7.6), tl(3.6, 29.4, z * 14.6), tl(-9.6, 33.6, z * 13.0), .9)      # the standing collar, two points
    cg = s.g; s.tex.append(((cg,), lambda P, N: np.where(N @ F > .16, m('lining'), 0)))
    s.group(); s.ell(m('belt'), tl(.3, 3.8, 0), (8.2, 1.7, 8.7), T); s.group(); s.box(m('silver'), tl(8.4, 3.8, 0), (.9, 1.9, 2.1), T, .6)
    def spread():      # both halves of the coat, pulled out by his hands: red inside, scalloped along the bottom like a bat's wing
        if op < .15: return
        q = min(1, op); near = set()
        for sd in (1, -1):
            a, el, h, d = b.arm[sd]; h = h + d * 2; hp = p + H @ V(1.0, -3, sd * 8.6); lo = hp + V(-3 - lag * .3, -29, sd * 5 + sw * .4); ti = h + V(-3 - lag * .5, -30 * q - 6, -sd * 4 + sw); g0 = s.g + 1; s.group(.5); M1 = (ti * .55 + lo * .45) + V(0, 7.5 * q, 0); top = a + V(0, 2.4, 0)
            for A, B_, C_ in ((top, h, ti), (top, ti, M1), (top, M1, lo), (top, lo, hp)): s.tri(m('lining'), A, B_, C_, .8)
            s.group(); s.chain(m('coat'), [top, el + V(0, 2.5, 0), h + V(0, .5, 0), h * .5 + ti * .5 + V(0, 0, sd * 1.6), ti], [1.5, 1.6, 1.8, 1.5, .8]); s.group(); s.chain(m('coat'), [ti, M1, lo], [.8, 1.1, 1.1]); r_ = set(range(g0, s.g + 1)); near |= r_ if sd < 0 else set(); s.shift(r_, (16 if sd > 0 else 4) * b.k)
        b.over_body = near
    b.after_head = spread
def demoncoat(b):
    """Jragon: a heavy black trench coat with the sleeves torn off at the shoulder, edged in bronze and worn open over his bare chest; a broad belt with a bronze buckle"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; tg = b.body_g; c0 = tl(0, 0, 0); lag, sw = b.g('lag'), b.g('sway'); k = b.st.get('bulk', 1.0)
    def f(P, N): d = (P - c0) @ T; return np.where((d[:, 0] > 1) & (np.abs(d[:, 2]) < 9.6) & (d[:, 1] > 1), m('skin'), 0)
    s.tex.append(((tg,), f)); b.sheet('coat', tl, T, 21.0, 11.4, 7.8, 49, 10.8, 1.9); _coatfront(b, 'coat', 26, 13.6, 5.2, 3.6, 'edge')
    s.group(1.6); s.cone(m('coat'), p + H @ V(-1.6, 3, 0), p + H @ V(-1.6, -5, 0), 8.0, 9.4)
    s.group(2.0); s.cone(m('coat'), tl(-2.4, 21.6, -10.4 * k ** .5), tl(-2.4, 21.6, 10.4 * k ** .5), 5.6); s.cone(m('coat'), tl(-3.4, 16.0, -9.6), tl(-3.4, 16.0, 9.6), 6.0)
    g0 = s.g + 1
    for z in (-1, 1):      # the front edges hang open, wide of the chest, and run in under the belt
        s.group(.9); s.quad(m('coat'), tl(-3.0, 25.0, z * 8.4), tl(2.0, 19.8, z * 11.8), tl(4.2, 5.2, z * 11.0), tl(-3.0, 12.0, z * 13.4), 1.1); s.quad(m('coat'), tl(-3.0, 12.0, z * 13.4), tl(4.2, 5.2, z * 11.0), tl(6.0, 2.4, z * 9.6), tl(-1.0, 3.0, z * 11.8), 1.1)
        s.group(); s.chain(m('edge'), [tl(-.6, 24.6, z * 8.0), tl(2.8, 19.8, z * 11.2), tl(4.4, 11.6, z * 11.4), tl(6.6, 4.6, z * 9.4)], [.8, .85, .85, .85])
    s.shift(set(range(g0, s.g + 1)), -5 * b.k); s.group()
    for z in (-1, 1): s.quad(m('coat'), tl(-6, 21, z * 5.6), tl(5.0, 20.4, z * 7.8), tl(1.4, 27.0, z * 13.4), tl(-9.4, 31.0, z * 12.4), .9)      # turned-up collar
    g2 = s.g + 1; s.group(.8); s.ell(m('belt'), tl(.4, 3.4, 0), (9.6, 2.9, 10.4), T); s.group(); s.box(m('edge'), tl(10.0, 3.4, 0), (1.0, 2.9, 3.2), T, .7); s.group(); s.box(m('belt'), tl(10.9, 3.4, 0), (.7, 1.2, 1.4), T, .4)
    for z in (-6.4, -4.4, 4.4, 6.4): s.group(); s.ell(m('edge'), tl(.4 + 9.8 * math.sqrt(1 - (z / 10.6) ** 2), 3.4, z), (.8, .9, .9))
    s.shift(set(range(g2, s.g + 1)), -5 * b.k)
def torso(b):
    """Jragon's bare upper body: a broad chest, a six-pack with a line down the middle, shoulder blades and the slab of muscle between neck and shoulder"""
    s, m, tl, T = b.s, b.m, b.tl, b.T; k = b.st.get('bulk', 1.0) ** .7; s.group(1.6)
    for z in (-1, 1):
        s.ell(m('skin'), tl(5.2 * k, 16.4, z * 5.2 * k), (4.6 * k, 5.0, 5.8 * k), T); s.cone(m('skin'), tl(-1.5, 25.4, z * 3.0), tl(-1.2, 20.6, z * 11.4), 3.4, 3.9); s.ell(m('skin'), tl(-5.0, 16.0, z * 6.0), (3.6, 6.4, 5.2), T)
    for i, y in enumerate((11.6, 7.8, 4.2)):
        for z in (-1, 1): s.group(.5); s.ell(m('skin'), tl(5.7 * k - i * .15, y, z * 2.75 * k), (2.9 * k, 2.1, 2.7 * k), T)
    for z in (-1, 1): s.group(.7); s.ell(m('skin'), tl(2.2, 8.0, z * 8.2 * k), (4.2, 5.6, 2.4), T)      # the sides of the waist
def armhole(b, sd, a, el):      # where Jragon's coat stops: just over the point of the shoulder, with a bronze rim
    s, m, T = b.s, b.m, b.T; u = norm(el - a); r = b.st.get('ar', 4.7); n = norm(norm(T @ V(0, 1, -sd * .55)) - u * .25); F = frame_from(n, u); s.group(1.0); s.ell(m('coat'), a + n * r * .42 - u * .8, (r * .92, r * 1.02, r * 1.24), F); s.group(); s.ring(m('edge'), a + n * r * .30 + u * r * .50, norm(u + n * .35), r * 1.10, .75)
def shinobicoat(b):
    """Juno: a dark red trench coat with a grey braid, worn open over a crossed-over black and red top; a broad black sash with a steel plate, its tails flying; a pouch for her throwing stars"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; tg = b.body_g; c0 = tl(0, 0, 0); lag, sw = b.g('lag'), b.g('sway')
    def f(P, N): d = (P - c0) @ T; x, y, z = d.T; w = 3.4 + np.clip(y - 3, 0, 18) * .30; e = z - (y - 12.5) * .55; return np.where((x > 2) & (np.abs(z) < w) & (y > 1), np.where(np.abs(e) < .75, m('edge'), np.where(e > 0, m('under'), m('pants'))), 0)
    s.tex.append(((tg,), f)); b.sheet('coat', tl, T, 20.5, 10.0, 7.0, 47, 11.0, 1.9); _coatfront(b, 'coat', 24.5, 13.0, 3.2, 3.6, 'edge')
    s.group(1.6); s.cone(m('coat'), p + H @ V(-1.0, 3, 0), p + H @ V(-1.0, -5, 0), 7.2, 8.6)
    s.group(2.0); s.cone(m('coat'), tl(-1, 21.4, -8.2), tl(-1, 21.4, 8.2), 5.8); s.cone(m('coat'), tl(-1.8, 17.4, -10.0), tl(-1.8, 17.4, 10.0), 4.9); s.ell(m('coat'), tl(3.8, 18.0, -8.2), (4.2, 5.4, 4.0), T); s.ell(m('coat'), tl(3.8, 18.0, 8.2), (4.2, 5.4, 4.0), T)
    s.group(.8)
    for z in (-1, 1): s.quad(m('edge'), tl(4.4, 22.8, z * 6.0), tl(8.4, 18.2, z * 6.4), tl(8.6, 10.6, z * 3.6), tl(8.0, 18.4, z * 4.2), .7)      # lapels
    s.group(1.0); s.cone(m('mask'), tl(-.4, 22.6, -3.8), tl(-.4, 22.6, 3.8), 5.4)      # the cloth of the mask runs down into the collar
    s.group()
    for z in (-1, 1): s.quad(m('coat'), tl(-6, 21, z * 5.4), tl(4.6, 20, z * 7.4), tl(.6, 26.4, z * 12.4), tl(-9.2, 30.4, z * 11.4), .9)      # turned-up collar
    s.group(.8); s.ell(m('obi'), tl(.3, 5.0, 0), (8.2, 3.4, 8.6), T); s.group(); s.ell(m('tie'), tl(.4, 5.0, 0), (8.6, .95, 9.0), T); s.group(); s.box(m('edge'), tl(8.8, 5.0, 0), (.9, 2.5, 3.2), T, .7)
    g0 = s.g + 1; q = tl(4.0, 4.6, -8.4)
    for k, L in ((0, 17), (1, 13)): s.group(); w = V(1.5, 0, -.4); a, c, d = q + V(k * 1.6, 0, -.6 * k), q + V(-lag * .45 - 1 + k * 2, -L * .5, -2.4 - k + sw * .3), q + V(-lag * 1.1 - 2 + k * 3, -L + lag * .25, -2.8 - k + sw * .8); s.quad(m('obi'), a - w, a + w, c + w * 1.2, c - w * 1.2, .7); s.quad(m('obi'), c - w * 1.2, c + w * 1.2, d + w * 1.5, d - w * 1.5, .7)
    s.shift(set(range(g0, s.g + 1)), -9 * b.k)
    s.group(.8); s.box(m('leather'), tl(-4.4, .2, -9.6), (3.4, 3.8, 2.0), T, 1.0); s.group(); s.box(m('mask'), tl(-4.4, 2.6, -10.2), (3.6, 1.4, 2.0), T, .6); s.group(); s.ell(m('silver'), tl(-4.4, 1.6, -12.4), (1.0, 1.0, .8), T)
def featherwings(b):      # an angel's: a strong bone from the shoulder blade, two rows of long feathers. flap 1 = up, -1 = beaten down
    from props3d import feather_wing
    f = b.g('flap')
    for z in (-1, 1): r = b.tl(-6, 18, z * 4.5); feather_wing(b.s, b.m, r, r + V(-30 + 5 * abs(f), 19 + 23 * f, z * 17), V(-.42 - .22 * f, -1 + .28 * abs(f), 0), z, 8, 33 - 3 * abs(f), 5.0, bend=.45)
def angelplate(b):
    """a gold breastplate over a white tunic, shoulder plates, a pleated skirt and a red sash"""
    s, m, tl, T = b.s, b.m, b.tl, b.T; kilt(b); s.group(2.0); s.ell(m('gold'), tl(.6, 15.0, 0), (8.6, 8.8, 10.2), T); s.ell(m('gold'), tl(1.0, 8.4, 0), (7.6, 5.0, 8.4), T); s.group(.6)
    for z in (-1, 1): s.ell(m('gold'), tl(5.8, 16.2, z * 4.2), (4.0, 3.6, 4.2), T)
    s.group(); q = tl(9.8, 13.4, 0); s.cone(m('trim'), q + V(0, 3.4, 0), q - V(0, 4.0, 0), .9); s.cone(m('trim'), q + V(0, 1.0, -2.6), q + V(0, 1.0, 2.6), .9)
    for z in (-1, 1): s.group(.8); s.ell(m('gold'), tl(0, 22.0, z * 11.4), (5.6, 4.4, 5.0), T); s.group(); s.ring(m('trim'), tl(.4, 20.4, z * 12.6), T @ V(0, .8, z * .6), 5.2, .9)

# ------------------------------------------------------------------ v26: the first four bosses in their own gear
LF = V(0, 0, 1)
class Lazy:      # a set of body groups that is only known once the whole body has been built
    def __init__(s, f): s.f = f
    def __iter__(s): return iter(s.f())
def _n3(q, cell, seed=0):      # smooth 3D noise, 0..1
    g = np.random.RandomState(seed).rand(32, 32, 32); q = q / cell + 300; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); v = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): v = v + g[(i[:, 0] + a) % 32, (i[:, 1] + b) % 32, (i[:, 2] + c) % 32] * (t[:, 0] if a else 1 - t[:, 0]) * (t[:, 1] if b else 1 - t[:, 1]) * (t[:, 2] if c else 1 - t[:, 2])
    return v
def rot(b):      # the Grave Giant: flesh falling off the bone. Wounds are fixed to each limb, so they do not swim while he moves
    m = b.m; T = b.T; c = b.tl(0, 0, 0); G, R, B = m('gore'), m('rot'), m('bone')
    def body(P, N): q = (P - c) @ T; v = _n3(q, 5.4, 3); return np.where(v > .68, G, np.where(v > .56, R, 0))
    b.s.tex.append(((b.body_g,), body))
    def limb(sd):
        def f(P, N):
            a, el, h, d = b.arm[sd]; u = (P - el) @ d; r = P - el - u[:, None] * d; w = N @ (b.s.V0.T @ V(-.25, .1, -1)); L = np.linalg.norm(h - el); low = u > -.5; e = np.abs(u - L * .47) / (L * .34) + np.maximum(0, .55 - w) * 1.7 + .22 * np.sin(u * 2.1 + 1); v = _n3(np.stack([u, r[:, 1], r[:, 2]], 1), 4.6, 5 + sd)
            return np.where(low & (e < .62), B, np.where(low & (e < 1.0), G, np.where(v > .70, G, np.where(v > .57, R, 0))))
        return f
    for sd in (1, -1): b.s.tex.append((Lazy(lambda sd=sd: [b.arm_g[sd]]), limb(sd)))
    for q in range(2):      # trousers torn open over a bare, bitten knee
        kn, hip = b.knees[q], b.pel + b.H @ V(0, -1, (q * 2 - 1) * 5.2); g = q * 3 + 1
        b.s.tex.append(((g,), lambda P, N, kn=kn, hip=hip: (lambda r: np.where(r < 3.4, B, np.where(r < 5.2, G, np.where(r < 7.6, m('skin'), 0))))(np.linalg.norm((P - kn * .72 - hip * .28) * V(1, .8, 1) - V(3.4, 0, -4.4), axis=1) + .8 * np.sin(P[:, 1] * 1.7))))
def bonecage(b):      # half the chest has rotted away: gore, ribs in relief, a dark hollow
    s, m, tl, T = b.s, b.m, b.tl, b.T; k = b.st.get('bulk', 1.0) ** .7; tg = b.body_g; c = tl(6 * k, 12.5, -5)
    def f(P, N): d = (P - c) @ T; r = np.hypot(d[:, 1] * .92, d[:, 2]) + .9 * np.sin(d[:, 1] * 1.4) + 9 * (d[:, 0] < -6); return np.where(r < 6.6, m('dark'), np.where(r < 8.6, m('gore'), 0))
    s.tex.append(((tg,), f))
    for i, y in enumerate((17.4, 13.8, 10.2, 7.0)): s.group(); s.chain(m('bone'), [tl(8.6 * k, y - 1.0, 1.6), tl(9.6 * k, y - .6, -2.6), tl(8.0 * k, y + .2, -7.2), tl(3.6 * k, y + 1.0, -10.4)], [1.0, 1.3, 1.3, 1.0])
def scalearmor(b):      # polished scales from the neck to the hips
    s, m, tl, T = b.s, b.m, b.tl, b.T; c = tl(0, 0, 0)
    def f(P, N): q = (P - c) @ T; a = np.arctan2(q[:, 2], q[:, 0]) * 9.5; r = np.floor(q[:, 1] / 3.8); u = a / 3.8 + (r % 2) * .5; e = q[:, 1] / 3.8 - r + .9 * np.abs(u - np.floor(u) - .5) ** 2 * 1.6; return np.where(e < .30, -2, np.where(r % 3 == 0, m('blue'), 0))
    s.tex.append(((b.body_g,), f))
    s.group(1); s.ell(m('gold'), tl(6.2, 14.8, 0), (4.6, 5.4, 8.6), T); s.group(); s.ell(m('blue'), tl(10.6, 14.8, 0), (1.3, 3.2, 3.2), T); s.group(); s.ell(m('gem'), tl(11.8, 14.8, 0), (1.1, 1.9, 1.9), T)
    for z in (-1, 1): s.group(); s.chain(m('gold'), [tl(11.0, 15, z * 3), tl(9.8, 17.6, z * 6.4), tl(7.4, 19, z * 9.4)], [1.6, 1.4, .8])      # winged sun on the breastplate
def scalesleeves(b):      # rings of plate down the arms and thighs
    m = b.m
    def f(sd):
        def g(P, N): a, el, h, d = b.arm[sd]; up = norm(el - a); t = np.where((P - el) @ up < 0, (P - a) @ up, (P - el) @ d + 40); u = np.mod(t, 4.4); return np.where(u < .9, -2, np.where(np.mod(np.floor(t / 4.4), 2) == 0, m('gold'), 0))
        return g
    for sd in (1, -1): b.s.tex.append((Lazy(lambda sd=sd: [b.arm_g[sd]]), f(sd)))
def pteruges(b):      # armoured kilt: hanging plates, gold and cloth by turns
    s, m, H, p = b.s, b.m, b.H, b.pel; k = b.st.get('bulk', 1.0) ** .6; n = 13; lag = b.g('lag')
    for q in range(n):
        a = 2 * math.pi * q / n; d = V(math.cos(a), 0, math.sin(a)); sd = V(-math.sin(a), 0, math.cos(a)); r0, r1 = 9.6 * k, 12.6 * k; A = p + H @ (d * r0 + V(0, 2, 0)); C = p + H @ (d * r1 + V(0, -14, 0)) + V(-lag * .22, 0, b.g('sway') * .3); w0, w1 = H @ sd * 2.7 * k, H @ sd * 3.3 * k; M = 'gold' if q % 2 else 'blue'
        s.group(); s.quad(m(M), A - w0, A + w0, C + w1, C - w1, 1.0); s.group(); s.cone(m('gold'), C - w1 * .9, C + w1 * .9, 1.7)
def anubis_pads(b):      # shoulder guards: layered gold plates, each crowned by a black jackal's head looking forward
    s, m, tl, T = b.s, b.m, b.tl, b.T; sw = b.st.get('sw', 10.6)
    for z in (-1, 1):
        g0 = s.g + 1; o = tl(-3.4, 20.0, z * (sw + 2.2)); R = T @ ry(-z * 14) @ rx(z * 16); q = lambda x, y, k: o + R @ V(x, y, k * z)
        for i, (y, r) in enumerate(((-6.0, 8.0), (-2.6, 9.0), (1.0, 9.6))): s.group(); s.ell(m('gold' if i % 2 == 0 else 'blue'), q(0, y, 1.2), (r, 3.9, r * .92), R)
        s.group(1.6); s.cone(m('jack'), q(-1.6, 4, 1.4), q(1.0, 10.5, 1.4), 5.0, 4.4); s.ell(m('jack'), q(1.6, 12.6, 1.4), (6.4, 5.6, 5.2), R); s.cone(m('jack'), q(5.4, 11.8, 1.4), q(15.8, 9.4, 1.4), 3.7, 1.9); jg = s.g; s.group(); s.ell(m('gold'), q(17.2, 9.8, 1.4), (1.3, 1.2, 1.5), R)
        for e in (-1, 1): s.group(.8); s.cone(m('jack'), q(-1.2, 16.0, 1.4 + e * 3.0), q(-3.0, 28.6, 1.4 + e * 4.4), 3.0, .5); s.group(); s.cone(m('gold'), q(.8, 17.2, 1.4 + e * 3.0), q(-1.6, 25.6, 1.4 + e * 4.1), 1.5, .3)
        for e in (-1, 1): s.group(); s.ell(m('gem'), q(5.0, 14.0, 1.4 + e * 4.0), (1.9, 1.1, 1.0), R)
        s.group(); s.ring(m('gold'), q(-.6, 6.8, 1.4), R @ V(.35, 1, 0), 6.4, 2.0)
        if z == -1: b.pad_g = set(range(g0, s.g + 1))      # see cast.layer: the arm always comes out from under it
def _tuft(b, a, c, r, mt): b.s.cone(b.m(mt), a, c, r, .5)
def shag(b):      # the Alpha: long matted fur on back, chest, thighs and shins
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; k = b.st.get('bulk', 1.0); lg, sw = b.g('lag'), b.g('sway'); c0 = tl(0, 0, 0); s.tex.append((set(range(b.body_g, s.g + 1)), lambda P, N: (lambda d: np.where((d[:, 0] > 2) & (np.abs(d[:, 2]) < 9 * k), m('chest'), 0))((P - c0) @ T))); s.group(1.3)
    for i in range(9):      # mane down the spine, lifting as he moves
        y = 25 - i * 3.6
        for z in (-1, 0, 1): _tuft(b, tl(-4 - (z == 0), y, z * 5.0 * k), tl(-14 - lg * .35 - (z == 0) * 3.5 - (i % 2) * 2, y - 4.5 + (i < 3) * 5, z * 8.6 * k + sw * .4), 4.4, 'mane' if (i + z) % 2 else 'tip')
    s.group(1.3)
    for i, y in enumerate((20, 16.4, 12.6, 9, 5.4)):
        for z in (-1, -.35, .35, 1): _tuft(b, tl(6.2 * k ** .5, y, z * 6.4 * k), tl(10.8 * k ** .5 - abs(z) * 1.6, y - 6.4 - (i % 2), z * 6.0 * k), 3.7, 'chest')
    for q in range(2):
        hip, kn, an = p + H @ V(0, -1, (q * 2 - 1) * 5.2 * k), b.knees[q], b.ank[q]; s.group(1.2); u = norm(kn - hip); w = norm(an - kn)
        for t in (.15, .45, .75):
            for d in (V(-1, 0, 0), V(.55, 0, q * 2 - 1.0), V(.2, 0, -(1 if q == 0 else -1) * .9) if q else V(.3, 0, -1)): d = norm(d); a = hip + (kn - hip) * t + d * 4.2; _tuft(b, a, a + d * 3.6 + u * 7.0 + V(0, -2, 0), 3.5, 'fur' if t == .45 else 'mane')
        for t in (.10, .42, .72):
            for d in (V(-1, 0, -.3), V(-.3, 0, q * 2 - 1.0), V(.5, 0, -.9)): d = norm(d); a = kn + (an - kn) * t + d * 3.0; _tuft(b, a, a + d * 3.0 + w * 6.2 + V(-1, -1, 0), 3.0, 'fur' if t == .42 else 'mane')
def armfur(b, sd, a, el, h):      # called while the arms are built, so the fur belongs to the arm it grows on
    s = b.s; s.group(1.2); ar = b.st.get('ar', 4.7)
    for A, B, n in ((a, el, 4), (el, h, 4)):
        d = norm(B - A); out = norm(b.T @ LF * sd); u = norm(np.cross(d, V(.3, .2, 1)));
        for i in range(n):
            t = (i + .3) / n
            for q, e in enumerate((-u, out, norm(out * .5 + u * .6), norm(-u * .7 - out * .5 + V(0, -.6, 0)))): c = A + (B - A) * t + e * ar * .62; _tuft(b, c, c + e * 3.4 + d * 5.6 + V(0, -3.4, 0), 3.2 if i < 3 else 2.7, 'armf' if (i + q) % 4 else 'tip')
    s.group(1.0); c = el; _tuft(b, c, c + norm(el - (a + h) / 2 + V(0, -.01, 0)) * 9 + V(-1, -3, 0), 4.0, 'mane')
def bigtail(b): b.tail('mane', b.H, flat(b, [(-6, 0, 0), (-14, -1, -4), (-23, -6, -7), (-32, -4, -8), (-39, 5, -8)]), [4.0, 7.2, 8.8, 7.4, .9])
def lordcoat(b):      # the vampire lord: blood-red court coat edged in gold, white ruffles, a heavy chain with a ruby, shoulder plates
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; tg = b.body_g; c0 = tl(0, 0, 0); k = b.st.get('bulk', 1.0) ** .7
    def f(P, N): d = (P - c0) @ T; w = 2.6 + np.clip(d[:, 1] - 3, 0, 18) * .16; a = np.abs(d[:, 2]); F = (d[:, 0] > 2) & (d[:, 1] > 1); return np.where(F & (a < w), m('vest'), np.where(F & (a < w + 1.4), m('gold'), 0))
    s.tex.append(((tg,), f)); b.sheet('top', tl, T, 19, 10.4 * k, 7.6, 47, 10, 2.2); _coatfront(b, 'top', 25, 12.5)
    s.group(.8); s.ell(m('shirt'), tl(8.0 * k, 19.6, 0), (2.8, 3.0, 3.8), T); s.cone(m('shirt'), tl(9.4 * k, 18, 0), tl(10.4 * k, 11.6, 0), 2.6, 1.4); s.group(); s.ell(m('ruby'), tl(11.6 * k, 17.4, 0), (1.4, 2.2, 2.0), T)
    for z in (-1, 1):
        s.group(); s.quad(m('top'), tl(-6, 21, z * 5), tl(7, 20, z * 9), tl(6, 34, z * 19), tl(-11, 42, z * 15), 1.0); cg = s.g; s.tex.append(((cg,), lambda P, N: np.where(N @ (T @ V(.7, 0, 0)) > .12, m('lining'), 0))); s.group(); s.chain(m('gold'), [tl(7, 20, z * 9), tl(6, 34, z * 19), tl(-11, 42, z * 15)], [1.1, 1.1, 1.1])      # towering collar
        s.group(.8); s.ell(m('gold'), tl(0, 22.6, z * (b.st.get('sw', 10.6) + 1)), (7.0, 3.6, 6.4), T); s.group()
        for x in (-4, 0, 4): s.cone(m('gold'), tl(x, 24, z * (b.st.get('sw', 10.6) + 2)), tl(x * 1.3, 31 - abs(x) * .5, z * (b.st.get('sw', 10.6) + 6.4)), 1.8, .3)

# ------------------------------------------------------------------ v27: the Corrupted God
def veins(b):
    """glowing cracks under the skin. They are fixed to each limb (length, angle round the bone), so they move with him"""
    m, T = b.m, b.T; vn = m('vein'); rt = m('rot'); c = b.tl(0, 0, 0)
    def net(u, w, seed, width=1.0):      # a branching net: thin lines where smooth noise crosses its middle value
        z = 0 * u + seed * 7.3; a = _n3(np.stack([u, w * 1.25, z], 1), 9.0, seed); e = _n3(np.stack([u * .8, w, z + 40], 1), 13.0, seed + 1); return (np.abs(a - .5) < .018 * width) & (e > .40) | (np.abs(e - .5) < .011 * width)
    def drape(q, o):      # the tunic hangs from his left shoulder: cloth below a slanted hem with a tarnished border, and folds that run along it
        h = q[:, 1] - 10.5 - q[:, 2] * .78 - .9 * np.sin(q[:, 2] * .55); fold = np.mod(h * .9 + q[:, 0] * .12, 4.2) < .55; return np.where(h < 0, np.where(h > -1.7, m('gold'), np.where(fold, m('cape'), m('cloth'))), o)
    b.vein, b.drape = net, drape; k = b.st.get('bulk', 1.0)
    def body(P, N):
        q = (P - c) @ T; return b.drape(q, np.where(net(q[:, 2], q[:, 1], 3, 1.15), vn, np.where(_n3(q, 8, 9) > .70, rt, 0)))
    b.s.tex.append(((b.body_g,), body))
    def limb(sd):
        def f(P, N):
            a, el, h, d = b.arm[sd]; u = (P - el) @ d; r = P - el - u[:, None] * d; w = N @ (b.s.V0.T @ V(-.25, .1, -1)); L = np.linalg.norm(h - el); low = u > -.5; e = np.abs(u - L * .47) / (L * .34) + np.maximum(0, .55 - w) * 1.7 + .22 * np.sin(u * 2.1 + 1); v = _n3(np.stack([u, r[:, 1], r[:, 2]], 1), 4.6, 5 + sd)
            return np.where(low & (e < .62), B, np.where(low & (e < 1.0), G, np.where(v > .70, G, np.where(v > .57, R, 0))))
        return f
    for sd in (1, -1): b.s.tex.append((Lazy(lambda sd=sd: [b.arm_g[sd]]), limb(sd)))
    for q in range(2):      # trousers torn open over a bare, bitten knee
        kn, hip = b.knees[q], b.pel + b.H @ V(0, -1, (q * 2 - 1) * 5.2); g = q * 3 + 1
        b.s.tex.append(((g,), lambda P, N, kn=kn, hip=hip: (lambda r: np.where(r < 3.4, B, np.where(r < 5.2, G, np.where(r < 7.6, m('skin'), 0))))(np.linalg.norm((P - kn * .72 - hip * .28) * V(1, .8, 1) - V(3.4, 0, -4.4), axis=1) + .8 * np.sin(P[:, 1] * 1.7))))
def veins(b):
    """glowing cracks under the skin. They are fixed to each limb (length, angle round the bone), so they move with him"""
    m, T = b.m, b.T; vn = m('vein'); rt = m('rot'); c = b.tl(0, 0, 0)
    def net(u, w, seed, width=1.0):      # a branching net: thin lines where smooth noise crosses its middle value
        z = 0 * u + seed * 7.3; A = lambda u, w: _n3(np.stack([u, w * 1.25, z], 1), 9.0, seed); E_ = lambda u, w: _n3(np.stack([u * .8, w, z + 40], 1), 13.0, seed + 1); a, e = A(u, w), E_(u, w)
        def thin(F, f, k): g = np.hypot(F(u + .5, w) - f, F(u, w + .5) - f) * 2; return np.abs(f - .5) < np.minimum(k, g * .55) * width      # (never a broad band where the noise is nearly flat)
        return thin(A, a, .018) & (e > .40) | thin(E_, e, .011)
    def drape(q, o):      # the tunic hangs from his left shoulder: cloth below a slanted hem with a tarnished border, and folds that run along it
        h = q[:, 1] - 10.5 - q[:, 2] * .78 - .9 * np.sin(q[:, 2] * .55); fold = np.mod(h * .9 + q[:, 0] * .12, 4.2) < .55; return np.where(h < 0, np.where(h > -1.7, m('gold'), np.where(fold, m('cape'), m('cloth'))), o)
    b.vein, b.drape = net, drape; k = b.st.get('bulk', 1.0)
    def body(P, N):
        q = (P - c) @ T; f = q[:, 0] > 0; cloth = (q[:, 1] - 14.5 + q[:, 2] * .62 + 1.0 * np.sin(q[:, 2] * .5) > 0) & (q[:, 2] > -30) & False; tun = q[:, 1] < 4 + 1.0 * np.sin(q[:, 2] * .7); return np.where(tun, m('cloth'), np.where(net(q[:, 2] * 1.0, q[:, 1], 3, 1.15), vn, np.where(_n3(q, 8, 9) > .70, rt, 0)))
    b.s.tex.append(((b.body_g,), body))
    def limb(sd):
        def f(P, N):
            a, el, h, d = b.arm[sd]; up = norm(el - a); hi = (P - el) @ up < 0; o = np.where(hi[:, None], a, el); ax = np.where(hi[:, None], up, d); u = ((P - o) * ax).sum(1); r = P - o - u[:, None] * ax; e1 = norm(np.cross(d, V(.2, .3, 1))); e2 = np.cross(d, e1); an = np.arctan2(r @ e1, r @ e2); an = np.sin(an) * 9 + np.cos(an) * 5; w = np.where(hi, u, u + 40); return np.where(net(w, an, 5 + sd, 1.2), vn, 0)
        return f
    for sd in (1, -1): b.s.tex.append((Lazy(lambda sd=sd: [b.arm_g[sd]]), limb(sd)))
def titan(b):      # the muscles of a statue: shoulders, chest, a hard stomach, a neck like a tree
    s, m, tl, T = b.s, b.m, b.tl, b.T; k = b.st.get('bulk', 1.0); sw = b.st.get('sw', 10.6); G = []
    s.group(2.0); G.append(s.g)
    for z in (-1, 1): s.ell(m('skin'), tl(5.0 * k ** .6, 17.6, z * 5.6 * k), (5.4 * k ** .6, 5.0, 6.2 * k), T); s.ell(m('skin'), tl(-1.5, 23.6, z * 6.0 * k), (5.2, 4.6, 7.4 * k), T)
    s.group(1.0); G.append(s.g)
    for y in (11.6, 7.6):
        for z in (-1, 1): s.ell(m('skin'), tl(6.4 * k ** .6, y, z * 2.9 * k), (2.9 * k ** .6, 2.4, 3.0 * k), T)
    s.group(1.6); G.append(s.g); [s.ell(m('skin'), tl(0, 20.8, z * (sw + .6)), (8.6, 8.0, 7.8), T) for z in (-1, 1)]
    c = tl(0, 0, 0); s.tex.append((tuple(G), lambda P, N: (lambda q: b.drape(q, np.where(b.vein(q[:, 2], q[:, 1], 3, 1.15), m('vein'), np.where(_n3(q, 8, 9) > .72, m('rot'), 0))))((P - c) @ T)))
def godtunic(b):      # a torn grey tunic over one shoulder, a wide belt, a skirt of heavy folds
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; k = b.st.get('bulk', 1.0); lg, sw = b.g('lag'), b.g('sway'); kk = k ** .6
    s.group(2.4); s.cone(m('cloth'), p + H @ V(0, 3, 0), p + H @ V(-lg * .1, -8, 0), 8.6 * k ** .8, 9.4 * k ** .8); g2 = s.g; b.rags('cloth', H, -7, 10.0 * k ** .8, 12, 5, 15)
    import detail; detail.godcloth(b, g2, s.g)
    s.group(); s.ell(m('belt'), tl(0, 3.0, 0), (9.6 * kk, 3.2, 10.2 * k ** .85), T); c0 = tl(0, 3.0, 0); s.tex.append(((s.g,), lambda P, N: (lambda q, a: np.where(np.abs(np.abs(q[:, 1]) - 2.1) < .20, -2, np.where(np.hypot(np.mod(a, 3.0) - 1.5, q[:, 1]) < .62, m('gold'), np.where(np.hypot(np.mod(a, 3.0) - 1.5, q[:, 1]) < .95, -2, 0))))((P - c0) @ T, np.arctan2(((P - c0) @ T)[:, 2], ((P - c0) @ T)[:, 0]) * 12))); s.group(); s.ell(m('gold'), tl(9.9 * kk, 3.0, 0), (1.5, 3.4, 3.8), T); s.group(); s.ell(m('vein'), tl(11.3 * kk, 3.0, 0), (.9, 1.5, 1.7), T)
def godcloak(b):      # the cloak: shredded at the hem, pinned with a dead sun
    s, m, tl, T = b.s, b.m, b.tl, b.T; k = b.st.get('bulk', 1.0) ** .7; b.sheet('cape', tl, T, 23, 13.4 * k, 9.0, 49, 13, 2.2); import detail; detail.cloakfolds(b, s.g, 0, m('lining'))
    s.group(2.0); s.cone(m('cape'), tl(-3, 25, -9 * k), tl(-3, 25, 9 * k), 5.6); s.group(); s.ell(m('gold'), tl(4.4 * k, 22.8, 10.4 * k), (2.2, 3.8, 3.8), T)
def corpse(b): import bosses; bosses.corpse(b)
def goddetail(b): import detail; detail.god(b)
def godboots(b): import detail; detail.godboots(b)
def abyssdetail(b): import detail; detail.abyss(b)
def kelp(b): import detail; detail.kelp(b)
def greyrags(b):
    """a long grey rag of a robe, torn at the hem and shoulders, a rope round it"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; k = b.st.get('bulk', 1); b.rags('rag', H, -2, 9.4 * k, 17, 5, 11); b.rags('top', T, 3, 9.0 * k, 11, 1, 9); s.group(1); s.cone(m('top'), tl(-1, 21.5, -8 * k), tl(-1, 21.5, 8 * k), 4.6 * k); s.group(); s.ell(m('cord'), tl(0, 3.6, 0), (8.4 * k, 1.2, 9.2 * k), T); tg = b.body_g; c0 = tl(0, 0, 0)
    def f(P, N): d = (P - c0) @ T; x, y, z = d.T; return np.where((x > 2) & (np.abs(z) < (y - 11) * .55) & (y > 11), m('skin'), np.where(np.sin(z * .9 + y * .35) + np.sin(y * 1.1) > 1.62, m('rag'), 0))
    s.tex.append(((tg,), f))
from newcast import seacoat, anchorkit, jovebody, jovedress      # Jacques and Jupiter
from portcast import sailor, mate
from harvest import farmgear
