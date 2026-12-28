"""The dead of the haunted port (the pirate with the cutlass, the one with the flintlock, the flying horror) and the Reaper who waits in the farming town."""
import math
import numpy as np
from core import *
from cast import Mats, disc
K = dict; UP = V(0, 1, 0); LF = V(0, 0, 1)
DROWN = ('#25403f', '#41665f', '#6a9486', '#90b5a2', '#bcd5c2')
# ================================================================================================ the crew: styles for the shared body
def style(id_, **k): return dict(id=id_, **k)
PIRATE = style('pirate', face=dict(gaunt=1, ch=1.05, br=1.2, jw=.98), head='bandana', outfit=['sailor'], weapon='cutlass', sleeve='skin', fore='skin', shortsleeve=True, skirt=False, teeth=True, mouth0=.4, mw=3, booth=.34, cuffmat='skin', sd=(.66, .74, .1), eyes=dict(c='#ffd83a', h=7, brow='#1c2c28'), marks=[(-44, -34, [(0, 0), (1, 0), (2, 1)], (92, 34, 44))],
    c=dict(skin=DROWN, cloth_=('#5a1420', '#8a2030', '#bc3440', '#d65a58', '#ec8c80'), top=('#5e5a50', '#8e8876', '#bcb49c', '#d6cfb8', '#ece6d2'), stripe=('#1a2438', '#2a3852', '#3c4e70', '#546a8e', '#7388aa'), pants=('#241d1c', '#3a302d', '#54473f', '#6e5f54', '#8b7a6c'), boot=DROWN, sole='#22302c', sash='#8a2030', gold='#d8a43c', patch='#15131a', steel=('#3e4750', '#66727c', '#949fa8', '#bcc6cc', '#e2e8ea'), hilt_=('#5a3e14', '#8e6820', '#c0943a', '#dcb85e', '#f2de9e'), grip='#3a2418', weed='#4a7a4e'))
GUNNER = style('pirate_gunner', face=dict(gaunt=1.2, ch=1.1, br=1.2, jw=.92, chin=1.1), head='tricorne', outfit=['mate'], weapon='flintlock', sleeve='top', skirt=False, teeth=True, mouth0=.25, mw=3, booth=.72, cuffmat='cuff', bulk=.96, sd=(1, .02, .02), eyes=dict(c='#8affd0', h=7, brow='#1c2c28'),
    c=dict(skin=('#3a4248', '#5e6a70', '#8a979a', '#aebabb', '#d2dcda'), hair=('#1e2624', '#33403c', '#4c5c56', '#687a72', '#8a9c92'), hat=('#120f14', '#231e26', '#382f3a', '#4f4452', '#6c5f70'), trimh='#b08a3a', top=('#1e2a26', '#33463e', '#4c665a', '#698576', '#8ea896'), lining='#2a1c1e', vest='#7a5a3c', shirt='#b8b49c', pants=('#1c1a22', '#2e2b36', '#444050', '#5c576a', '#787287'), boot=('#1a1310', '#2e221c', '#48372d', '#614c3f', '#7d6555'), sole='#120d0b', cuff='#5a4030', belt='#3a2418', gunm=('#2a2e36', '#474d58', '#6c7480', '#98a0aa', '#c8ced4'), wood=('#3a2214', '#5c3820', '#825230', '#a06c44', '#c08c60'), gold='#c8983a', strap='#4a3022'))
def rags_hem(b, mt, y, rad, ln, seed, n=11): b.rags(mt, b.H, y, rad, ln, seed, n)
def sailor(b):
    """a striped shirt with half of it gone, a red sash, trousers torn off at the knee, weed that came up with him"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; tg = b.body_g; c0 = tl(0, 0, 0)
    def f(P, N): d = (P - c0) @ T; hole = np.sin(d[:, 1] * .55 + d[:, 2] * .2) + np.sin(d[:, 2] * .7 + 1) > 1.35; return np.where(hole & (d[:, 0] > 0) & (d[:, 1] > 6), m('skin'), np.where(np.mod(d[:, 1] + .12 * d[:, 2], 5.0) < 2.2, m('stripe'), 0))
    s.tex.append(((tg,), f)); b.rags('top', T, 3.4, 8.4, 6, 1); s.group(.8); s.ell(m('sash'), tl(.2, 3.4, 0), (8.7, 2.5, 9.3), T); lag, sw = b.g('lag'), b.g('sway')
    s.group(.5); q = tl(5.0, 2.0, -7.6); [s.quad(m('sash'), q, q + V(3, 0, -1), q + V(2 - lag * .3, -L, z + sw * .3), q + V(-1.5 - lag * .3, -L + 2, z + sw * .3), .7) for L, z in ((13, -1), (10, -3))]
    for sd in (-1, 1): hip, kn, an, F = b.leg[sd]; b_ = kn + (an - kn) * .30; s.group(1.0); s.cone(m('pants'), kn, b_, 5.0, 5.6); d = norm(kn - an); e1 = norm(np.cross(d, V(.2, 0, 1))); e2 = np.cross(d, e1); s.group(.4); [s.tri(m('pants'), b_ + (e1 * math.cos(a) + e2 * math.sin(a)) * 5.4, b_ + (e1 * math.cos(a + .8) + e2 * math.sin(a + .8)) * 5.4, b_ - d * (3.4 + 1.6 * (k % 3)) + (e1 * math.cos(a + .4) + e2 * math.sin(a + .4)) * 5.6, .6) for k, a in enumerate(np.arange(8) * .785)]
    s.group(.5); s.chain(m('weed'), [tl(-2, 22, -7), tl(4, 20, -9), tl(8.0, 13, -6), tl(8.6, 6, -7)], [1.0, 1.3, 1.1, .5]); s.group(); s.ring(m('gold'), tl(8.8, 3.4, -1), T @ V(1, 0, 0), 2.2, .8)
def bandana(b):
    """a red cloth knotted at the back, one eye under a patch, a gold ring in what is left of the ear"""
    import heads
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b, ears=True); lag, sw = b.g('lag'), b.g('sway'); s.group(1.2); s.ell(m('cloth_'), hl(-1.4, 5.2, 0), (15.4, 13.6, 15.2), HR); s.box(m('cloth_'), hl(2, -9.4, 0), (24, 14, 24), HR @ rz(9), op=1); g = s.g; hc = b.hc
    s.tex.append(((g,), lambda P, N: (lambda q: np.where((np.hypot(np.mod(q[:, 0] + 40, 8.4) - 4.2, np.mod(q[:, 2] + .5 * q[:, 1] + 40, 8.4) - 4.2) < 1.15), -3, 0))((P - hc) @ HR))); s.group(); s.ell(m('cloth_'), hl(-.4, 5.0, 0), (15.9, 1.5, 15.7), HR @ rz(9))
    k = hl(-15, 2.6, -2); s.group(.8); s.ell(m('cloth_'), k, (3.2, 3.2, 3.2)); s.group(.4); [s.chain(m('cloth_'), [k, k + V(-6 - lag * .4, -3 + d, z), k + V(-11 - lag * .8, -9 + d * 1.5, z * 1.6 + sw * .5)], [2.0, 2.4, .6]) for d, z in ((1, -3), (-2, 3))]
    c = b.surf(21, -10); n = norm(HR @ V(.9, -.1, .36)); s.group(); s.ell(m('patch'), c + n * .4, (1.0, 4.0, 3.7), frame_from(n, UP)); s.group(); s.chain(m('patch'), [hl(6, 5.4, 13.6), c + n * .8, hl(14.6, 5.4, 1), hl(9, 9.5, -11)], [.7] * 4); b.face_groups.append(s.g); s.group(); s.ring(m('gold'), hl(-.6, -8.6, -14.6), V(.4, 0, 1), 2.1, .7)
def mate(b):
    """a rotting green coat hanging open over a leather waistcoat, a bandolier with a second pistol stuck in it"""
    import outfits
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; tg = b.body_g; c0 = tl(0, 0, 0)
    def f(P, N): d = (P - c0) @ T; w = 3.6 + np.clip(d[:, 1] - 3, 0, 18) * .24; return np.where((d[:, 0] > 2) & (np.abs(d[:, 2]) < w) & (d[:, 1] > 1), np.where(d[:, 1] > 17, m('shirt'), m('vest')), 0)
    s.tex.append(((tg,), f)); g0 = s.g + 1; b.sheet('top', tl, T, 20.5, 10.4, 7.4, 44, 10.5, 2.2); outfits._coatfront(b, 'top', 21, 12.0, 3.4, 3.0); b.rags('top', H, -16, 10.4, 11, 2, 12)
    s.tex.append((set(range(g0, s.g + 1)), lambda P, N: np.where(np.sin(P[:, 1] * .5 + P[:, 2] * .3) + np.sin(P[:, 2] * .6 - P[:, 1] * .2) + np.sin(P[:, 0] * .5) > 2.1, m('lining'), 0)))
    s.group(1.6); s.cone(m('top'), tl(-1, 21.2, -8.0), tl(-1, 21.2, 8.0), 5.6); s.group(); s.chain(m('strap'), [tl(-1, 24, 8), tl(7.2, 19, 5), tl(9.6, 12.6, -1), tl(8.4, 4, -7.6)], [1.7] * 4); s.group(); s.ell(m('belt'), tl(.2, 3.4, 0), (8.4, 1.8, 9.0), T); s.group(); s.box(m('gold'), tl(8.7, 3.4, 0), (.8, 2.2, 2.4), T, .5)
    g1 = s.g + 1; c = tl(9.8, 11.4, .6); v = norm(T @ V(.1, .62, .75)); s.group(.4); s.cone(m('wood'), c, c - v * 6, 1.7, 2.2); s.group(); s.cone(m('gunm'), c, c + v * 6, 1.3); s.shift(set(range(g1, s.g + 1)), -4)
def tricorne(b):
    """three corners, one of them bitten off; lank wet hair and a jaw with a goatee of weed"""
    import heads
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b); lag, sw = b.g('lag'), b.g('sway'); s.group(1.2); s.ell(m('hair'), hl(-3.0, 2.4, 0), (14.2, 13.6, 14.6), HR); s.ell(m('hair'), hl(17.6, -6.6, 0), (17.2, 16.4, 17.8), HR, op=1)
    for a, c, e, r in (((1, 0, 13.4), (.4, -9, 14.2), (2, -16, 13), 2.0), ((-5, 0, 13), (-7, -11, 13.6), (-6, -23, 12.6), 2.6), ((-11, 0, 7), (-15, -12, 7), (-14, -26, 6), 2.9)):
        for z in (1, -1): s.group(.6); s.chain(m('hair'), [hl(a[0], a[1], a[2] * z), hl(c[0], c[1], c[2] * z) - V(lag * .4, 0, 0), hl(e[0], e[1], e[2] * z) - V(lag * .9, 0, -sw * .5)], [r, r * .8, .5])
    s.group(.8); s.chain(m('hair'), [hl(12.4, -14.4, 0), hl(13.0, -19, 0), hl(11.4, -24, .6)], [2.4, 1.9, .5]); B = HR @ rz(4); q = lambda x, y, z: hl(-.6, 0, 0) + B @ V(x, y, z); s.group(1.6); s.ell(m('hat'), q(-.6, 12.0, 0), (12.8, 8.6, 12.6), B); s.box(m('hat'), q(0, 2.4, 0), (24, 8, 24), B, op=1); s.group(.8); n = 30; P = []
    for i in range(n + 1): a = i / n * math.tau + math.pi; u = .5 - .5 * math.cos(3 * (a - math.pi)); r = 25.0 - 9.0 * u; h = 9.0 + 9.0 * u; j = (0, 1.4, .3, 2.2)[i * 7 % 4] if i % 4 == 1 else 0; P.append(((13 * math.cos(a), 9.4, 13 * math.sin(a)), ((r - j) * math.cos(a), h - j * .6, (r - j) * math.sin(a) * .96)))
    for (a0, a1), (b0, b1) in zip(P, P[1:]): s.quad(m('hat'), q(*a0), q(*a1), q(*b1), q(*b0), .9)
    s.group(); s.chain(m('trimh'), [q(*e[1]) for i, e in enumerate(P) if i % 4 != 1], [.7] * sum(1 for i in range(len(P)) if i % 4 != 1))
def cutlass(b, c, v):
    s, m = b.s, b.m; v = norm(v); e = norm(np.cross(v, LF) + V(0, 0, .2)); f = np.cross(v, e); q = c + v * 5; s.group(); s.cone(m('grip'), c - v * 5, c + v * 5, 1.5); s.group(.5); s.ell(m('hilt_'), q, (1.8, 5.2, 4.6), frame_from(v, e)); s.chain(m('hilt_'), [q - e * 4.6, c - e * 5.2, c - v * 5.6 - e * 1.4], [1.2, 1.3, 1.1]); L = 40; pts = [q + v * L * t + e * (-7.0 * t * t) for t in (0, .25, .5, .75, 1)]; s.group()
    for k in range(4):
        w0, w1 = (2.7, 2.9, 3.3, 3.6, .3)[k], (2.7, 2.9, 3.3, 3.6, .3)[k + 1]
        for sg in (1, -1): s.quad(m('steel'), pts[k] - e * w0 + f * sg * .3, pts[k] + e * w0, pts[k + 1] + e * w1, pts[k + 1] - e * w1 + f * sg * .3, .55)
    b.seg = (c + v * 18, c + v * 46 - e * 5)
def flintlock(b, c, v):
    s, m, p = b.s, b.m, b.p; v = norm(v); u = norm(UP - v * (v @ UP)) if abs(v[1]) < .95 else V(-1, 0, 0); s.group(.8); s.cone(m('wood'), c + v * 2 + u * 2.6, c - v * 2 - u * 2.4, 2.3, 2.0); s.cone(m('wood'), c + v * 1 + u * 2.8, c + v * 15 + u * 3.0, 2.2, 1.8); s.group(); s.ell(m('gold'), c - v * 2.6 - u * 3.6, (2.4, 2.0, 2.2)); s.group(); s.cone(m('gunm'), c + v * 3 + u * 4.8, c + v * 23 + u * 4.8, 1.7, 1.6); s.cone(m('gunm'), c + v * 21 + u * 4.8, c + v * 24 + u * 4.8, 2.3); s.group(); s.chain(m('gunm'), [c + v * 2 + u * 5.6, c - v * .6 + u * 8.4, c + v * 1.6 + u * 9.6], [1.0, 1.1, .8]); b.seg = None; b.tipw = c + v * 24 + u * 4.8
    if p.get('flash'): b.burst(c + v * 25 + u * 4.8, 15 * p['flash'], v)
def rest_p(): return dict(fn=(-6, 0, -8), ff=(6, 0, 8), hn=(-2, 34, -20), hf=(16, 36, 17), lean=4, twist=3, py=-1.6, nod=-2, nochest=1)
def rest_g(): return dict(fn=(-5, 0, -8), ff=(6, 0, 8), hn=(2, 33, -19), hf=(16, 33, 17), sd=(.80, -.56, .1), lean=4, twist=5, py=-1.4, nod=-2, nochest=1)
AIM = [K(fn=(-7, 0, -8), ff=(8, 0, 8), py=-2, lean=3, twist=10, hf=(20, 42, 16), hn=(0, 36, -20), sd=(.94, -.30, .05), nod=0, noclear=1, nochest=1), K(fn=(-9, 0, -8), ff=(10, 0, 8), px=-1, py=-3, lean=-1, twist=26, hf=(33, 51, 7), hn=(-9, 40, -22), sd=(1, .02, 0), nod=2, angry=1, noclear=1, nochest=1), K(fn=(-9, 0, -8), ff=(10, 0, 8), px=-1, py=-3, lean=-2, twist=28, hf=(34, 52, 6), hn=(-10, 40, -22), sd=(1, .01, 0), nod=3, angry=1, noclear=1, nochest=1),
       K(fn=(-10, 0, -8), ff=(9, 0, 8), px=-4, py=-3, lean=-9, twist=22, hf=(29, 56, 8), hn=(-13, 43, -22), sd=(.95, .30, 0), nod=-2, angry=1, mouth=.9, flash=1, lag=6, noclear=1, nochest=1), K(fn=(-10, 0, -8), ff=(9, 0, 8), px=-4, py=-2, lean=-8, twist=18, hf=(25, 62, 11), hn=(-11, 42, -22), sd=(.78, .62, 0), nod=-3, angry=1, mouth=.5, lag=4, noclear=1, nochest=1), K(fn=(-7, 0, -8), ff=(8, 0, 8), py=-2, lean=2, twist=10, hf=(20, 44, 14), hn=(2, 36, -19), sd=(.9, .1, .05), nod=2, noclear=1, nochest=1)]
RELOAD = [K(fn=(-5, 0, -8), ff=(6, 0, 8), py=-2.4 + .4 * math.sin(k * 1.05), lean=8, twist=-4, hf=(24, 27, 8), sd=(.42, .90, .05), hn=((22, 43, -5), (22, 48, -4), (22, 42, -5), (22, 48, -4), (18, 40, -9), (14, 36, -14))[k], nod=11, noclear=1, nochest=1, lag=1) for k in range(6)]
def crew(st, anim, i, n, get_):
    import attacks
    T = dict(shoot=AIM, reload=RELOAD).get(anim)
    if not T: return None
    k = int(max(0, min(len(T) - 1, i))); p = attacks.mix(T[k], T[min(len(T) - 1, k + 1)], i - k); p.update(ph=i * .8, two=False, weapon='flintlock', flash=T[k].get('flash', 0) if abs(i - k) < .01 else 0); return p
# ================================================================================================ the flying horror
def horror(anim, i, n):
    """something small that hangs under two torn fins: one swollen body that is mostly eye, a mouth under it, a skirt of tentacles, and two long arms that it uses like whips"""
    from creatures import Scene, _eye, K_
    s = Scene(1.0, 28, 6); m = Mats(dict(skin=('#2a1230', '#4c2150', '#76366f', '#a0568e', '#c98ab2'), belly=('#1c2c34', '#2e4a50', '#486e6e', '#6c9690', '#a0c4b8'), fin='#3a2048', fin2='#1e1028', tent=('#331638', '#582860', '#844084', '#ac649f', '#d298bc'), suck=('#4a7a70', '#74a898', '#a4d0bc', '#c8e8d8', '#ecfaf0'), white=('#8a7c5a', '#c4b484', '#ece0b4', '#faf4d8', '#ffffff'), iris=('#e8b020',) * 5, pupil=('#14060e',) * 5, glint=('#ffffff',) * 5, tooth='#ece4cc', maw_=('#1a0612',) * 5)); a = math.tau * i / n; s.segs = []; w, d = anim == 'wind', anim == 'slap'
    f = math.sin(a); b = -2.4 * f; ln = 6; k0 = 0
    if w: b = 2 + i; ln = -12; f = .8; k0 = 1
    if d: b = K_((3, 0, -2, -1, 0), i); ln = K_((-16, 16, 20, 12, 6), i); f = K_((1, -.6, -.8, 0, .4), i)
    H = ry(28) @ rz(-ln); c = V(0, 4 + b, 0); q = lambda x, y, z: c + H @ V(x, y, z)
    for z in (-1, 1):      # two ragged wings high on its back
        r_ = q(-6, 7, z * 5); up = 15 * f; w_ = lambda x, y, u: q(x, y, z * u); t0, t1, t2, t3 = w_(-10, 17 + up * .7, 14), w_(-13, 25 + up * 1.3, 30), w_(-14, 10 + up * 1.1, 33), w_(-12, 2 + up * .5, 22); s.group()
        for A, B in ((t1, t2), (t2, t3), (t3, r_ + V(0, -5, 0))): md = (A + B) / 2 * .78 + t0 * .22; s.tri(m('fin'), t0, A, md, .5); s.tri(m('fin'), t0, md, B, .5)
        s.tri(m('fin'), t0, r_, r_ + V(0, -5, 0), .5); s.group(); s.chain(m('fin2'), [r_, t0, t1], [1.7, 1.3, .5]); s.cone(m('fin2'), t0, t2, .8, .4); s.cone(m('fin2'), t0, t3, .8, .4)
    for k in range(7):      # the skirt
        z = (k - 3) * 2.5; x = 2.5 - abs(k - 3) * 1.4; L = 17 + 5 * math.sin(k * 2.3); P = []; R_ = []
        for j in range(6): t = j / 5; wv = math.sin(a - t * 3.2 + k * 1.3) * 3.4 * t; P.append(q(x - 6 * t * t + wv - (5 * t if d else 0), -7 - L * t, z * (1 + .35 * t) + math.cos(a - t * 3 + k) * 1.8 * t)); R_.append(2.9 * (1 - t) ** .8 + .5)
        s.group(.6); s.chain(m('tent' if k % 2 else 'belly'), P, R_)
    s.group(2.2); s.ell(m('skin'), c + H @ V(-1.5, 3, 0), (13.0, 12.4, 12.4), H); s.ell(m('skin'), c + H @ V(3, -6.0, 0), (8.6, 6.4, 9.0), H); s.ell(m('skin'), c + H @ V(6.4, 3.0, 0), (6.6, 9.4, 9.6), H); hg = s.g; s.tex.append(((hg,), lambda P, N: (lambda p: np.where((p[:, 0] < 5) & (np.sin(p[:, 0] * .7 + 1) + np.sin(p[:, 2] * .7) + np.sin(p[:, 1] * .6) > 1.5), m('belly'), 0))((P - c) @ H)))
    s.group(.8); [s.cone(m('skin'), q(x, 12, z), q(x - 5, 19 + h, z * 1.5), 2.6, .5) for x, z, h in ((3, -5, 1), (-2, 0, 3), (3, 5, 1), (-8, -4, 0), (-8, 4, 0))]      # a crown of soft horns
    E = q(12.6, 3.6, -.6); es = .12 if w and i == 0 else 0; s.group(); s.ell(m('white'), E, (6.0, 7.4, 7.6), H); eg = s.g; look = H @ norm(V(1, -.04, -.34)); eye_ = s.V0.T @ V(0, 0, -1)
    def ball(P, N): d = norm(P - E) if False else (P - E) / np.linalg.norm(P - E, axis=1)[:, None]; g = norm(look * .75 + eye_ * .6); b2 = d @ g; o = norm(np.cross(g, UP)); xx = d @ o; return np.where((b2 > .78) & (np.abs(xx) < .14), m('pupil'), np.where(b2 > .78, m('iris'), 0))
    s.tex.append(((eg,), ball)); s.group(.8); s.chain(m('skin'), [q(9.0, 7.6, -8.8), q(14.6, 11.2, -4), q(15.6, 11.4, 1), q(11.4, 9.4, 7.6)], [1.5, 2.4, 2.4, 1.5]); s.chain(m('skin'), [q(9.0, -1.0, -8.4), q(14.2, -3.6, -3.4), q(14.8, -3.6, 1.4), q(11.0, -1.8, 7.0)], [1.3, 1.8, 1.8, 1.3])
    mo = 1.0 if w or d and i < 3 else .45; s.group(); s.ell(m('maw_'), q(10.4, -8.8, 0), (3.6, 1.4 + 2.2 * mo, 5.6), H); s.group(); [s.cone(m('tooth'), q(13.4, -7.0 + .5 * abs(z) * .2, z), q(13.6, -9.8 - .6 * mo, z), .9, .3) for z in (-3.6, -1.2, 1.2, 3.6)]
    for z in (-1, 1):      # the two whips
        if d: F = [[(-6, 6), (-20, 16), (-30, 30), (-26, 42)], [(6, 8), (18, 20), (32, 26), (46, 22)], [(10, 2), (26, 5), (42, 2), (56, -5)], [(9, -3), (20, -9), (30, -18), (36, -30)], [(5, -7), (8, -16), (9, -25), (7, -33)]]; F = seq(F, i)
        elif w: F = [[(-5, 5), (-17, 14), (-26, 26), (-24, 37)], [(-6, 6), (-20, 16), (-30, 30), (-26, 42)]]; F = seq(F, i)
        else: o = z * 1.4; F = [(4 + 1.5 * math.sin(a + o), -8), (7 + 3 * math.sin(a + o - .8), -18), (7 + 5 * math.sin(a + o - 1.6), -28), (5 + 6 * math.sin(a + o - 2.4), -37)]
        r = q(5, -4, z * 6); P = [r] + [c + ry(14) @ V(x, y, z * (7 + 3 * t)) for t, (x, y) in enumerate(F)]; s.group(.7); s.chain(m('tent'), P, [3.0, 2.6, 2.1, 1.8, 3.4]); s.group(); [s.ell(m('suck'), P[j] * (1 - t) + P[j + 1] * t + V(.6, -1.2, -1.8 if z < 0 else -1.2), (.9, .9, .9)) for j, t in ((2, .2), (2, .7), (3, .2), (3, .65))]; s.segs.append((P[4] - (P[4] - P[3]) * .18, P[4] + (P[4] - P[3]) * .16))
    return s, m.l, (240, 190, 120, 96), 4
HFALL = [('wind', 0, 2, 20, (0, 0, 0), (0, 10, 0)), ('wind', 1, 2, 56, (0, 0, 0), (0, 14, 0)), ('fly', 0, 6, 96, (0, 0, 0), (0, 12, 0)), ('wind', 1, 2, 92, (0, 0, 0), (0, 14, 0)), ('fly', 1, 6, 82, (0, 0, 0), (0, 15, 0)), ('fly', 2, 6, 86, (0, 0, 0), (0, 13, 0)), ('fly', 3, 6, 88, (0, 0, 0), (0, 12, 0)), ('fly', 3, 6, 90, (0, 0, 0), (0, 12, 0))]
HDRAIN = [('wind', 0, 2, 18, (0, 0, 0), (0, 2, 0)), ('wind', 1, 2, 30, (0, 0, 0), (0, 3, 0)), ('fly', 3, 6, 16, (0, 0, 0), (1, 1, 0)), ('wind', 1, 2, 26, (0, 0, 0), (-1, 2, 0))]
# ================================================================================================ THE REAPER
SHROUD = ('#0d0c14', '#1a1826', '#2a273a', '#3f3b54', '#5e5876'); SH2 = ('#0a0910', '#14121d', '#211e2e', '#322e44', '#4b465f'); RBONE = ('#5c5548', '#948a74', '#cabf a4'.replace(' ', ''), '#e4dcc4', '#faf5e6'); SCY = ('#333a46', '#5a6474', '#8c98a8', '#bcc8d4', '#f0f6fa')
def scythe(s, m, c, v, e, L=88, blade=50, back=40):
    """c = the middle of the shaft, v = up the shaft, e = the way the blade points"""
    v = norm(v); e = norm(e - v * (e @ v)); f = np.cross(v, e); a, t = c - v * back, c + v * (L - back); s.group(.6); s.chain(m('shaft'), [a, c - v * 12 + e * 1.6, c + v * 14 - e * 1.2, t], [2.0, 2.1, 2.2, 2.3]); s.group()
    for q in (-back + 3, -14, -8, 12, L - back - 6): s.cone(m('wrap_'), c + v * q, c + v * (q + 2.2), 2.9)
    s.group(.6); s.ell(m('wrap_'), t, (3.8, 3.8, 3.8)); s.cone(m('steel'), t - e * 2, t - e * 9, 2.6, .4); s.group(); n = 8; P = []      # the blade: a long hooked crescent, thick along its back
    for k in range(n + 1): u = k / n; o = t + e * (3 + blade * u ** .95) + v * (3.5 + 7.0 * math.sin(u * 2.2) - 21 * u * u); g = norm(e * (1 - .25 * u) - v * (.9 * u - .25)); w = (6.4 * (1 - u) ** .62 + .35) * (1 if k else .8); P.append((o + np.cross(f, g) * w * -.35, o + np.cross(f, g) * w * 1.0))
    for (a0, a1), (b0, b1) in zip(P, P[1:]):
        for sg in (1, -1): s.quad(m('steel'), a0 + f * sg * .7, a1, b1, b0 + f * sg * .7, .5)
    s.segs = [((P[2][0] + P[2][1]) / 2, P[-1][1])]
def reaper(anim, i, n, mask=0):
    """a tall shroud with nothing under it: a hood full of darkness with two red lights in it, long bone hands, a hem of rags that never touches the ground"""
    import attacks
    from creatures import Scene
    S_ = 1.52; s = Scene(S_, 34, 7); m = Mats(dict(skin=RBONE, robe=SHROUD, robe2=SH2, hoodin=('#040307', '#060409', '#08060c', '#0b0810', '#0f0b15'), bone=RBONE, shaft=('#2a1a16', '#442c24', '#64453a', '#805d4e', '#a07c6a'), wrap_=('#3a1016', '#5c1a22', '#842a32', '#a84a4c', '#c87a74'), steel=SCY, cord=('#4a4030', '#726448', '#9c8c66', '#bcae88', '#dcd2b2'))); a = math.tau * i / n; s.segs = []
    sn, cs = math.sin(a), math.cos(a); p = K(y=7 + 1.4 * sn, lean=4, tw=6, sway=1.6 * sn, lag=2 + sn, hf=(19, 47 + .8 * sn, 18), hn=(9, 38 + .8 * sn, -21), sd=(.10, .99, .05), ed=(.96, -.1, -.28), nod=4, eye=1, sc=1, grip=0)
    if anim == 'walk': p.update(y=7 + 1.6 * math.sin(2 * a), lean=15, lag=9 + 2 * sn, sway=2.4 * cs, nod=-2, hf=(23, 46 + sn, 17), hn=(12, 36, -21), sd=(.24, .96, .05))
    if anim == 'talk': k = (0, .7, 1, .35, .85, .5, .15, .6)[int(i) % 8]; p.update(lean=8, hn=(30 + 2 * k, 52 + 2.5 * sn, -19), nod=2 + 4 * k, eye=.8 + .5 * k, open=1)
    SW = [K(y=7, lean=0, tw=-20, hf=(4, 56, 21), hn=(16, 40, -20), sd=(-.30, .94, .15), ed=(.6, .3, -.74), lag=0, nod=4), K(y=8, lean=-9, tw=-44, hf=(-12, 62, 22), hn=(16, 42, -21), sd=(-.80, .56, .20), ed=(.35, .55, -.75), lag=-4, nod=2), K(y=8, lean=-11, tw=-50, hf=(-16, 60, 22), hn=(15, 42, -22), sd=(-.90, .38, .20), ed=(.25, .6, -.76), lag=-5, nod=2),
          K(y=6, lean=20, tw=34, hf=(36, 42, 9), hn=(16, 40, -14), sd=(.95, -.10, .28), ed=(-.10, -.30, -.95), lag=17, nod=-6), K(y=6, lean=22, tw=52, hf=(31, 38, -1), hn=(10, 40, -22), sd=(.66, -.16, -.74), ed=(-.72, -.20, -.66), lag=14, nod=-6), K(y=7, lean=10, tw=26, hf=(24, 42, 12), hn=(10, 40, -20), sd=(.55, .82, .05), ed=(.8, -.5, -.3), lag=5, nod=0)]
    TH = [K(y=7, lean=1, tw=16, hf=(16, 48, 17), hn=(-4, 58, -23), sd=(-.35, .92, -.1), ed=(.9, .35, 0), nod=2), K(y=8, lean=-8, tw=34, hf=(28, 50, 13), hn=(-20, 72, -24), sd=(-.76, .64, -.1), ed=(.62, .77, 0), lag=-3, nod=1, nh=1), K(y=8, lean=-12, tw=40, hf=(31, 52, 12), hn=(-26, 72, -24), sd=(-.88, .46, -.1), ed=(.46, .88, 0), lag=-4, nod=0, nh=1), K(y=6, lean=18, tw=-34, hf=(-2, 44, 23), hn=(46, 54, -12), sc=0, lag=15, nod=-4, open=1), K(y=6, lean=14, tw=-30, hf=(2, 42, 23), hn=(44, 50, -13), sc=0, lag=9, nod=-2, open=1), K(y=7, lean=8, tw=-22, hf=(8, 42, 22), hn=(40, 52, -14), sc=0, lag=5, nod=0, open=1)]
    RA = [K(y=7, lean=6, tw=0, hf=(22, 44, 13), hn=(18, 42, -16), sd=(.2, .2, .96), ed=(.9, -.2, 0), nod=6, both=1), K(y=9, lean=0, tw=0, hf=(33, 52, 15), hn=(29, 50, -17), sd=(.1, .1, .99), ed=(.97, .1, 0), nod=2, both=1, lag=3), K(y=11, lean=-4, tw=0, hf=(19, 82, 17), hn=(11, 80, -20), sd=(.08, .06, .99), ed=(.98, .1, 0), nod=-2, both=1, lag=5, eye=1.4), K(y=11, lean=-4, tw=0, hf=(19, 83, 17), hn=(11, 81, -20), sd=(.08, .06, .99), ed=(.98, .1, 0), nod=-3, both=1, lag=6, eye=1.6)]
    if anim in ('swing', 'throw', 'raise'):      # the same poses as ever, on a smooth curve and with more pictures in between
        from flesh import curve
        T = dict(swing=SW, throw=TH, **{'raise': RA})[anim]; at = dict(swing=(0, 2.6, 5, 6, 7.2, 10), throw=(0, 2.6, 5, 6, 7.4, 10), **{'raise': (0, 1.7, 3.8, 5)})[anim]; fl_ = lambda q: {x: v for x, v in q.items() if x not in ('sc', 'nh', 'both', 'open')}; k = max(q for q in range(len(at)) if at[q] <= max(0, i) + 1e-6)
        if anim == 'throw' and 0 < i < 2.6: k = int(i > .9)
        p = curve(p, [(u, fl_(q)) for u, q in zip(at, T)], i); p.update({x: T[k].get(x, d_) for x, d_ in (('sc', 1), ('nh', 0), ('both', 0), ('open', 0))})
    if anim == 'call': p.update(y=8 + sn, lean=8, tw=-26, hf=(6, 40 + sn, 23), hn=(41, 54 + 1.2 * sn, -14), sc=0, open=1, nod=2, eye=1.3, lag=3 + sn, glow_=1)
    if anim == 'whirl': p.update(y=9, lean=5, tw=0, hf=(27, 45, 9), hn=(24, 43, -10), sd=(.90, .06, .42), ed=(-.42, 0, .90), nod=0, both=1, lag=7, sway=4, eye=1.5, flare=1); s.place(ry(-360.0 * i / n), V(0, 0, 0))
    if mask and anim == 'talk' or mask and anim == 'throw' and i >= 3: p['hn'] = (p['hn'][0] + 3, p['hn'][1] - 11, p['hn'][2])
    fall = 0
    if anim == 'death': fall = float(np.interp(i, range(12), (0, .05, .13, .25, .40, .56, .70, .81, .89, .93, .95, .95))); p.update(y=7 * (1 - fall), lean=4 - 16 * min(1, fall * 3) + 20 * fall, tw=0, hf=(22 + 8 * fall, 58 * (1 - fall) + 4, 20), hn=(-8 - 10 * fall, 56 * (1 - fall) + 4, -24), nod=-14 + 30 * fall, sc=int(i < 1.5), eye=max(0, 1 - i * .19), open=1, lag=4, sway=0)
    if anim == 'drained': p.update(lean=-10 - 3 * (i % 2), nod=-18)
    Yk = 1 - fall; T = ry(p['tw']) @ rz(-p['lean']); hip = V(0, 30 * Yk + 3 + p['y'], 0); tl = lambda x, y, z: hip + T @ V(x, y * (Yk if fall else 1), z); lag, sw = p['lag'], p['sway']; fl = 1.35 if p.get('flare') else 1 + .55 * fall
    # ---- the shroud
    nq = 18; NR = 6; rows = []; rad = [(np.interp(q / 5, (0, .333, .667, 1), (9.4, 10.4, 12.6 * fl, 14.6 * fl)), np.interp(q / 5, (0, .333, .667, 1), (9.8, 11.4, 13.8 * fl, 16.0 * fl))) for q in range(NR)]
    for r, (rx_, rz_) in enumerate(rad):
        u = r / 5; last = r == 5; up_ = u < .34; row = []
        for q in range(nq + 1): an = math.tau * q / nq; pl_ = 1 + .11 * u * math.cos(q * math.pi) + .05 * u * math.sin(q * 1.9 + a); x, z = rx_ * math.cos(an) * pl_, rz_ * math.sin(an) * pl_; rag = (.5 + .5 * math.sin(q * 2.7 + 1) * math.cos(q * 1.1)) * 7 if last else 0; base_ = tl(0, 22 - 22 * min(1, u * 1.5), 0) if up_ else V(hip[0], (hip[1] - 1) * (1 - (u - .33) / .67) + (p['y'] * .9 + 1) * (u - .33) / .67, 0); row.append(base_ + (T if up_ else np.eye(3)) @ V(x, 0, z) + V(-lag * u * u * (1.0 if x < 0 else .72), rag * (.7 if last else 0) + (1.4 * math.sin(a + q * 1.3) if last and not fall else 0), sw * u * u))
        rows.append(row)
    s.group(1.4); g0 = s.g
    for r in range(5):
        for q in range(nq): s.quad(m('robe'), rows[r][q], rows[r][q + 1], rows[r + 1][q + 1], rows[r + 1][q], 1.0)
    for q in range(nq):      # the hem goes out in strips
        A, B = rows[5][q], rows[5][q + 1]; mid = (A + B) / 2; low = max(1.0, mid[1] - (5 + 3.4 * math.sin(q * 2.1))); s.tri(m('robe'), A, B, V(mid[0] - lag * .25 + 1.4 * math.sin(a + q), low, mid[2]), .8)
    def folds(P, N): an = np.arctan2(P[:, 2], P[:, 0] + lag * .4) * 9; w = np.mod(an + .5 * np.sin(P[:, 1] * .13), 3.1416); tear = np.sin(P[:, 1] * .31 + P[:, 2] * .4) + np.sin(P[:, 2] * .55 - P[:, 1] * .17 + 2) + np.sin(P[:, 0] * .4) > 2.32; return np.where(tear & (P[:, 1] < 34), m('hoodin'), np.where(w < .42, -2, np.where(w < .95, -1, np.where((w > 1.5) & (w < 1.9), -3, 0))))
    s.tex.append(((g0,), folds)); s.group(2.0); s.ell(m('robe'), tl(0, 16, 0), (9.6, 10.4 * max(.35, Yk), 11.8), T); s.group(); s.chain(m('cord'), [tl(9.4, 1.6, 4.0), tl(10.2, .6, -1.5), tl(7.0, 1.0, -8.6)], [1.0] * 3); s.chain(m('cord'), [tl(10.4, .4, -1.0), tl(11.0 - lag * .2, -7, -1.6), tl(10.4 - lag * .4, -14, -1.0)], [1.0, .9, .7])
    # ---- a torn cape behind him
    if not fall:
        G = []
        for r in range(6): t = r / 5; G.append([tl(-7 - 3 * t, 24, 0) * (1 - t) + V(-10 - 1.35 * lag * t - 5 * t + 2.0 * math.sin(a + u * 3 + t * 3) * t, hip[1] + 22 - 40 * t + (3.4 * math.sin(u * 9) * t), 0) * t + T @ V(-1.5 * (1 - abs(u)), 0, u * (12 + 7 * t)) + V(0, 0, sw * t) for u in np.linspace(-1, 1, 8)])
        s.group(); [s.quad(m('robe2'), G[r][q], G[r][q + 1], G[r + 1][q + 1], G[r + 1][q], .8) for r in range(5) for q in range(7)]
    # ---- hood
    HR = ry(24 + p['tw'] * .25) @ rz(-p['nod'] - p['lean'] * .4); c = tl(2.6, 35, 0) if not fall else tl(3, 33, 0) + V(0, 3 * fall, 0); hl = lambda x, y, z: c + HR @ V(x, y, z); s.group(3.4); s.ell(m('robe'), hl(-1.5, 1.6, 0), (14.8, 15.4, 14.2), HR); s.cone(m('robe'), hl(-5, 8, 0), hl(-17 - lag * .3, 9, sw * .4), 9.4, 3.6); s.cone(m('robe'), hl(-17 - lag * .3, 9, sw * .4), hl(-24 - lag * .6, 1, sw * .8), 3.6, .9); s.cone(m('robe'), hl(-3, -7, 0), tl(-1, 23, 0), 10.6, 11.0); [s.ell(m('robe'), tl(-.6, 22, z * 9.4), (7.6, 5.6, 6.8), T) for z in (-1, 1)]
    hg_ = s.g; s.ell(m('hoodin'), hl(16.0, -3.4, 0), (15.6, 12.8, 10.9), HR, op=1, k=0); s.group(1.0); s.chain(m('robe'), [hl(7.4, -13.0, -9.6), hl(9.8, -4, -12.0), hl(12.2, 5.0, -9.4), hl(14.6, 10.6, 0), hl(12.2, 5.0, 9.4), hl(9.8, -4, 12.0), hl(7.4, -13.0, 9.6)], [1.6, 2.0, 2.2, 2.6, 2.2, 2.0, 1.6])
    s.group(); s.ell(m('hoodin'), hl(1.0, -2.6, 0), (9.0, 11.4, 10.4), HR); vg = s.g; ey = p['eye']
    if mask: from kabuki import mask as kmask; kmask(s, m, hl, HR, c, p, S_, ey); ey = 0
    if ey > .1:
        E_ = [hl(9.8, -1.2, z) for z in (-4.2, 4.0)]
        def eyes(size, fr, q=1):
            from PIL import Image
            A = np.zeros((size[1], size[0], 4), np.uint8); Y_, X_ = np.mgrid[0:size[1], 0:size[0]]; sc_ = q
            for (e, wd) in zip(E_, (1.0, .82)):
                if s.pt(e)[2] > s.pt(c)[2] - 2.0: continue      # (turned away from us)
                x, y, _ = fr(e); dx, dy = (X_ + .5 - x) / wd, (Y_ + .5 - y - (X_ + .5 - x) * (.22 if wd == 1 else -.22)); r = np.hypot(dx, dy * 1.75) / sc_
                for R_, col, al in ((8.6, (255, 20, 30), 40), (6.0, (255, 26, 30), 84), (3.9, (255, 40, 36), 255), (2.3, (255, 120, 92), 255), (1.1, (255, 240, 220), 255)): A[r < R_ * min(1.25, ey)] = (*col, al)
            return Image.fromarray(A, 'RGBA')
        s.over.append(eyes)
    # ---- arms: wide sleeves, bones
    gn = {}
    for z, h in ((1, V(*p['hf'])), (-1, V(*p['hn']))):
        sh = tl(0, 20.5, z * 11.4); h = h * V(1, 1, 1); h[1] += (p['y'] - 7) + 9; el, h = ik(sh, h, 16.5, 17.5, T @ V(-.5, -.9, z * .55)); d = norm(h - el); gn[z] = s.g + 1; s.group(1.8); s.cone(m('robe'), sh, el, 6.0, 5.8); wr = h - d * 5.0; s.cone(m('robe'), el, wr, 5.6, 7.6); dn = norm(V(0, -1, 0) + d * (d[1])); s.cone(m('robe'), wr - d * 2, wr - d * 3 + dn * 8.5, 4.6, 1.4); s.group(); s.cone(m('hoodin'), wr - d * .4, wr + d * .7, 6.4)
        s.group(); s.cone(m('bone'), wr - d * 3, h - d * 1.0, 1.7, 1.5); s.group(.6); s.ell(m('bone'), h + d * 1.6, (3.6, 2.4, 3.4), frame_from(d, UP)); op_ = p.get('open') and z < 0 or anim == 'death' or p['sc'] == 0; ax = norm(np.cross(d, UP))
        for k in range(4):
            o = h + d * 3.6 + ax * (k - 1.5) * 1.9; s.group(.2)
            if op_: e1 = o + d * 4.8 + ax * (k - 1.5) * 1.5 + UP * (.8 - .5 * abs(k - 1.5)); s.cone(m('bone'), o, e1, 1.15, 1.0); s.cone(m('bone'), e1, e1 + d * 4.6 + ax * (k - 1.5) * .8 - UP * 1.8, 1.0, .5)
            else: e1 = o + d * 2.2 - UP * 1.2; s.cone(m('bone'), o, e1, 1.2, 1.1); s.cone(m('bone'), e1, e1 - d * 1.6 - UP * 2.6, 1.1, .8)
        s.group(.2); t = h + d * 1.2 + UP * 2.4; s.cone(m('bone'), t, t + d * 3.4 + UP * (1.6 if op_ else -.4), 1.2, .7); p['h%d' % (1 if z > 0 else 0)] = h + d * 3
    if p.get('glow_'):
        s.under.append(disc([(26, (255, 30, 40, 30)), (17, (255, 40, 44, 58)), (9, (255, 90, 80, 96))], p['h0'] + V(5, 2, 0)))
    if p['sc']:
        hd_ = p['h0'] if p.get('nh') else p['h1']; v = norm(V(*p['sd'])); e = V(*p['ed'])
        if p.get('both'): hd_ = (p['h0'] + p['h1']) / 2; v = norm(p['h1'] - p['h0']) if anim == 'raise' else v
        scythe(s, m, hd_, v, e, 86, 46, 40 if not p.get('both') else 34)
    s.pel = tl(0, 8, 0); return s, m.l, (560, 420, 280, 330), 3
