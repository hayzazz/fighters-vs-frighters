"""v71: the Cursed Castle. One suit of plate, three owners: a spectral soldier, a suit that nobody wears any more, and the Betrayed Baron. Also his shield on its own, for when he throws it."""
import math
import numpy as np
from core import *
from creatures import Mats, Scene
from flesh import curve, hand, strand, gait
from monsters import lights, keys, K, UP, T_, ss, fist
from swamp import tip, FALL8
SILVER = ('#3a404c', '#666f7e', '#9ba5b3', '#cfd7e0', '#ffffff'); GOLDT = ('#5c3c10', '#94681c', '#c89a34', '#e8c864', '#fff0b4'); IRONB = ('#1e222c', '#363c4a', '#596171', '#858e9e', '#bcc4d0'); MAIL = ('#16181e', '#282c34', '#3e444e', '#5a626e', '#828c98')
GHO = ('#1c5a78', '#3c8cac', '#74c2d8', '#aee8f0', '#eaffff'); GHO2 = ('#184a66', '#2f7494', '#5caac4', '#92d8e6', '#d4fafc'); BLAZE = ('#b06808', '#f0a81c', '#ffd850', '#fff2a4', '#ffffff')
def sword(s, m, h, d, e, L=46, k=1.0, mt='steel', guard='gold'):
    d = norm(d); e = norm(e - d * (e @ d) + 1e-6); f = np.cross(d, e); s.group(.5); s.cone(m('grip_'), h - d * 6 * k, h + d * 5 * k, 1.8 * k, 1.8 * k); s.group(.3); s.ell(m(guard), h - d * 8 * k, (2.6 * k,) * 3); s.group(.3); s.cone(m(guard), h + d * 5.6 * k - e * 8.4 * k, h + d * 5.6 * k + e * 8.4 * k, 1.7 * k, 1.7 * k); o = h + d * 6.6 * k; s.group(.2); w = 3.1 * k; A = [o - e * w, o + e * w, o + d * (L - 8) * k + e * w * .82, o + d * L * k, o + d * (L - 8) * k - e * w * .82]; s.quad(m(mt), A[0], A[1], A[2], A[4], .9 * k); s.tri(m(mt), A[2], A[3], A[4], .9 * k)
    s.tex.append(((s.g,), lambda P, N: np.where(np.abs((P - h) @ e) < .75 * k, -2, np.where((P - h) @ e > w * .35, -3, 0)))); return h + d * 12 * k, h + d * (L + 6) * k
def shield(s, m, c, n, u, r=15.0):
    """round, silver, with a gold rim, a gold boss and four gold bars. c = its middle, n = the way it faces, u = up on it"""
    n = norm(n); u = norm(u - n * (u @ n)); F = frame_from(n, u); s.group(1.0); s.ell(m('plate'), c, (3.0, r, r), F); g = s.g; s.group(.5); s.ring(m('gold'), c + n * .4, n, r * .985, 1.7); s.group(.5); s.ell(m('gold'), c + n * 2.6, (3.0, r * .27, r * .27), F); v = np.cross(n, u)
    look = s.V0[2]; k = float(look @ n); on = lambda P: P - look * (((P - c) @ n - 1.6) / k)[:, None] if abs(k) > .2 else P      # the pattern is painted on the disc itself, exactly where the eye sees it: it cannot slide about when he moves
    s.tex.append(((g,), lambda P, N: (lambda a, b: np.where((np.minimum(np.abs(a), np.abs(b)) < r * .085) & (np.hypot(a, b) < r * .93), m('gold'), np.where(np.abs(np.hypot(a, b) - r * .62) < r * .035, -2, 0)))((on(P) - c) @ u, (on(P) - c) @ v)))
def axe2(s, m, h, d, e, L=52, back=30):
    """a two-headed battle-axe, h = the lower hand"""
    d = norm(d); e = norm(e - d * (e @ d) + 1e-6); a, t = h - d * back * .55, h + d * L; s.group(.6); s.cone(m('wood_'), a, t, 2.0, 2.0); s.group(.3); s.ell(m('gold'), a, (2.8, 2.8, 2.8)); s.cone(m('steel'), t, t + d * 8, 2.1, .3); o = t - d * 4; s.group(.4); s.box(m('plate'), o, (5.0, 2.8, 2.8), frame_from(d, e), .6)
    for q in (1, -1):
        n = 6; P = [(o + e * q * 2.4 + d * (k / n * 2 - 1) * 3.6, o + e * q * (15.5 - 2.6 * (k / n * 2 - 1) ** 2) + d * (k / n * 2 - 1) * 12.6) for k in range(n + 1)]; s.group(.2); [s.quad(m('steel'), P[k][0], P[k][1], P[k + 1][1], P[k + 1][0], 1.0) for k in range(n)]; s.tex.append(((s.g,), lambda X, N, q=q: (lambda x, y: np.where(x > 12.2 - 2.4 * (y / 12.6) ** 2, -3, np.where(np.abs(x - 6) < .6, -2, 0)))((X - o) @ e * q, (X - o) @ d)))
    return h + d * 26, o + e * 14 + d * 8
KR = dict(spectre=K(y=0, x=0, lean=6, tw=6, hf=(13, 20, 15), hn=(13, 9, -18), dn=(.86, -.42, -.05), en=(-.42, -.86, 0), ff=(-8, 0, 8, 0), fn=(9, 0, -9, 0), nod=0, sw=1, gold=0., sh=0, lag=2, mo=0., eye=1.),
          armour=K(y=0, x=0, lean=5, tw=2, hf=(16, 20, 8), hn=(9, 1, -16), dn=(.52, .66, .54), en=(.66, -.52, 0), ff=(-10, 0, 10, 0), fn=(10, 0, -11, 0), nod=-4, sw=1, gold=0., sh=0, lag=0, mo=0., eye=1.),
          baron=K(y=0, x=0, lean=5, tw=4, hf=(22, 19, 17), hn=(8, 5, -24), dn=(.80, -.58, -.10), en=(-.58, -.80, 0), ff=(-10, 0, 9, 0), fn=(11, 0, -11, 0), nod=-2, sw=1, gold=0., sh=1, lag=3, mo=0., eye=1.))
SWINGS = dict(spectre=(K(lean=-6, tw=20, hn=(-6, 46, -17), dn=(-.72, .69, 0), en=(.69, .72, 0), hf=(18, 24, 12)), K(lean=-9, tw=26, hn=(-10, 47, -16), dn=(-.90, .44, 0), en=(.44, .90, 0), hf=(20, 25, 11)), K(lean=24, tw=-20, x=7, y=-3, hn=(33, 24, -8), dn=(.94, -.30, .1), en=(-.30, -.94, 0), hf=(-4, 20, 19), ff=(-14, 0, 8, -14), fn=(16, 0, -9, 0), nod=-8, lag=10), K(lean=26, tw=-24, x=7, y=-4, hn=(24, 6, -4), dn=(.5, -.86, .1), en=(-.86, -.5, 0), hf=(-5, 19, 19), ff=(-14, 0, 8, -14), fn=(16, 0, -9, 0), nod=-9, lag=7)),
              armour=(K(lean=-6, tw=10, y=-1, hn=(6, 30, -17), dn=(-.10, .90, .42), en=(.95, .30, 0)), K(lean=-15, tw=14, y=1, hn=(2, 40, -17), dn=(-.58, .66, .48), en=(.60, .80, 0), nod=6, eye=1.5), K(lean=34, tw=-18, x=9, y=-8, hn=(21, 15, -14), dn=(.88, -.42, .30), en=(-.42, -.88, 0), ff=(-17, 0, 10, -15), fn=(19, 0, -12, 0), nod=-14, eye=1.5), K(lean=39, tw=-20, x=9, y=-10, hn=(18, 6, -14), dn=(.80, -.60, .30), en=(-.60, -.80, 0), ff=(-17, 0, 10, -17), fn=(19, 0, -12, 0), nod=-16)),
              baron=(K(lean=-4, tw=22, hn=(-9, 44, -23), dn=(-.62, .78, 0), en=(.78, .62, 0), nod=2), K(lean=-9, tw=32, hn=(-14, 47, -21), dn=(-.88, .47, 0), en=(.47, .88, 0), nod=4, lag=0), K(lean=26, tw=-24, x=9, y=-5, hn=(38, 17, -12), dn=(.95, -.24, .08), en=(-.24, -.95, 0), hf=(6, 20, 23), ff=(-17, 0, 9, -15), fn=(19, 0, -11, 0), nod=-10, lag=16), K(lean=30, tw=-30, x=9, y=-7, hn=(28, 5, -5), dn=(.55, -.83, .1), en=(-.83, -.55, 0), hf=(4, 19, 24), ff=(-17, 0, 9, -16), fn=(19, 0, -11, 0), nod=-12, lag=11)))
SCALE = dict(spectre=.96, armour=1.24, baron=1.58)
def knight(kind, anim, i, n):
    gone = anim.endswith('_n'); anim = anim[:-2] if gone else anim; S = SCALE[kind]; s = Scene(S, 34, 7); B, A_, G_ = kind == 'baron', kind == 'armour', kind == 'spectre'
    m = Mats(K(skin=('#5c5a68', '#8c8996', '#bdb9c2', '#e2dee2', '#ffffff'), sk_=('#5c5a68', '#8c8996', '#bdb9c2', '#e2dee2', '#ffffff'), plate=GHO if G_ else IRONB if A_ else SILVER, plate2=GHO2 if G_ else ('#181b24', '#2b303c', '#474e5d', '#6c7585', '#a0a9b7') if A_ else ('#2e3440', '#535c6a', '#828c9b', '#b4bdc9', '#eaf0f6'), gold=GHO if G_ else ('#4a3412', '#765420', '#a07c38', '#c8a45c', '#ecd098') if A_ else GOLDT, mail=GHO2 if G_ else MAIL, steel=('#4aa0bc', '#7ccadc', '#b4ecf4', '#e2ffff', '#ffffff') if G_ else SILVER, blaze=BLAZE, grip_=GHO2 if G_ else ('#1c100a', '#341f14', '#523422', '#735036', '#987454'), wood_=('#1c100a', '#341f14', '#523422', '#735036', '#987454'), dark_=('#0c3c56',) * 5 if G_ else ('#040810',) * 5, hair=('#040408', '#0c0c14', '#191a24', '#2c2e3e', '#50546c'), cape=('#0c1020', '#161d38', '#243054', '#384876', '#5a6c9c'), spirit=('#2a7ce0', '#4aa6ff', '#86ccff', '#c4ecff', '#ffffff'), white_=('#ffffff',) * 5))
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); s.segs = []; R0 = KR[kind]; p = dict(R0); ST = ('sw', 'sh'); bob = 1.0 if not A_ else 1.8; p['y'] = .8 * bob * sn; p['hn'] = tuple(np.array(p['hn'], float) + (0, bob * sn, 0)); p['hf'] = tuple(np.array(p['hf'], float) + (0, bob * math.sin(a - .6), 0)); p['lag'] += sn
    if anim == 'walk':
        L_ = 12 if G_ else 11 if A_ else 14; A, C = gait(i / n, L_, 6), gait(i / n + .5, L_, 6); p.update(y=-2 + 1.4 * math.cos(2 * a), lean=R0['lean'] + 5, tw=R0['tw'] + 7 * cs, ff=(A[0], A[1], R0['ff'][2], A[2]), fn=(C[0], C[1], R0['fn'][2], C[2]), lag=8 + 2 * sn, nod=-5)
        if not A_: q = np.array(R0['hn'], float); p['hn'] = tuple(q + (5 * cs, 1.4 * sn, 0)); q = np.array(R0['hf'], float); p['hf'] = tuple(q + (-4 * cs * (0 if B and not gone else 1), 1.2 * sn, 0))
    if anim == 'talk': k = (0, .7, 1, .3, .85, .5, 1, .35)[int(i) % 8]; p.update(lean=4 + 2 * k, nod=3 * k - 2, mo=.2 + .8 * k, hn=(13 + 3 * k, 7 + 3 * k, -26), dn=(.88, -.42 + .2 * k, -.12), en=(-.42, -.88, 0))
    if anim in ('swing', 'gold'):
        T = [R0, *SWINGS[kind], K(lag=4)]
        if anim == 'gold': T[1] = dict(T[1], gold=.6); T[2] = dict(T[2], gold=1., eye=1.6); T[3] = dict(T[3], gold=1., eye=1.6); T[4] = dict(T[4], gold=1.); T[5] = dict(T[5], gold=0.); T = [R0, K(lean=-4, tw=14, hn=(4, 42, -24), dn=(.05, .99, 0), en=(.99, -.05, 0), gold=1., nod=6, eye=1.3), *T[2:]]
        at = (0, 2.6, 5, 6, 7.2, 10) if n > 9 else (0, 1.2, 2.2, 3, 4, 5.6); p = keys(p, T, at, i, ST)
    if anim == 'charge':      # head down behind the shield (or behind his own shoulder), running
        A, C = gait(i / n, 21, 11, 14, 34, .46), gait(i / n + .5, 21, 11, 14, 34, .46); p.update(y=-3 + 2.6 * math.cos(2 * a), lean=30, tw=-22 if not gone else -40, ff=(A[0], A[1], 9, A[2]), fn=(C[0], C[1], -11, C[2]), lag=24 + 3 * sn, nod=-16, hf=(31, 7, 9) if not gone else (8, 8, 21), hn=(-14, 8 + 2 * cs, -23), dn=(-.80, -.30, -.2), en=(.3, -.8, 0), mo=.6, eye=1.5)
    if anim == 'toss':      # the shield arm goes back across his chest, and out
        T = [R0, K(lean=-2, tw=-30, hf=(8, 22, 26), hn=(14, 10, -23), nod=0), K(lean=-7, tw=-44, hf=(-10, 26, 28), hn=(18, 10, -21), nod=2, lag=-1, eye=1.4), K(lean=22, tw=30, x=7, y=-4, hf=(40, 28, 6), sh=0, hn=(-6, 14, -25), ff=(16, 0, 9, 0), fn=(-14, 0, -11, -14), nod=-8, lag=14, mo=.7), K(lean=17, tw=24, x=6, y=-3, hf=(36, 27, 9), sh=0, hn=(0, 14, -25), ff=(15, 0, 9, 0), fn=(-13, 0, -11, -9), nod=-6, lag=7)]; p = keys(p, T, (0, 2, 4.4, 6, 8), i, ST)
    if gone: p['sh'] = 0; p['hf'] = tuple(np.array(p['hf'], float) - ((6, 2, 0) if anim in ('stand', 'walk') else (0, 0, 0)))
    fall = 0; gap = 0.
    if anim == 'death' and not B and n < 10:
        d, x_, y_ = seq(list(FALL8), min(7, i)); tip(s, d, x_, y_ * .9 + 8 * ss(i / 3), (0, 20, 0)); p.update(lean=-6, hn=(8, 34, -24), hf=(12, 36, 22), sw=int(i < 2), ff=(-4, 3, 8, 0), fn=(8, 5, -9, 0), eye=max(0, 1 - i * .3))
    elif anim == 'death' and A_:      # nothing holds it together any more: it comes apart
        fall = float(np.interp(i, range(12), (0, .03, .08, .18, .34, .55, .78, 1, .96, 1, 1, 1)))
    elif anim == 'death': fall = float(np.interp(i, range(12), (0, .03, .08, .18, .32, .50, .72, .92, 1, .97, 1, 1))); p.update(tw=0, lean=4 - 6 * fall, hf=(18 - 22 * fall, 34 - 20 * fall, 24 + 8 * fall), hn=(8 - 10 * fall, 34 - 22 * fall, -26 - 6 * fall), sw=int(i < 3), sh=int(i < 3), nod=8 - 14 * fall, eye=max(0, 1 - i * .14), mo=.8, ff=(-4, 0, 9, 0), fn=(6, 0, -11, 0)); pv = V(-8, 0, 0) * S; R = rz(88 * fall); s.place(R, pv - R @ pv + V(-6 * fall, 15 * fall, 0))
    if anim == 'drained': tip(s, 14 + 4 * sn, 0, 3, (0, 10, 0)); p.update(lean=-8, nod=14, hn=(6, 12, -21), hf=(8, 14, 20), sw=0, ff=(-6, 3, 8, -20), fn=(4, 2, -9, -20))
    op = 1.9 if A_ else 0.; LG = 40 if not A_ else 42; hip = V(p['x'], LG + p['y'], 0); T = ry(p['tw']) @ rz(-p['lean']); tl = lambda x, y, z: hip + T @ V(x, y, z); lag = p['lag']; core = []
    dr = lambda q, z=0: V(0, 0, 0)
    if A_ and fall: r_ = np.random.RandomState(5); off = [V(r_.uniform(-26, 26), 0, r_.uniform(-14, 14)) for _ in range(12)]; dr = lambda q, z=0: off[q] * fall
    def low(o, q, h=5.0):      # where a piece lies once the spirit has left it
        return o if not (A_ and fall) else V(o[0], max(h, o[1] - (o[1] - h) * min(1, fall * (1 + .12 * (q % 4))) ** 1.6), o[2]) + off[q] * fall
    # ---- legs
    for q, (ft, z) in enumerate(((p['ff'], 1), (p['fn'], -1))):
        h = hip + ry(p['tw'] * .4) @ V(0, 0, z * 5.6); an = V(ft[0], ft[1] + 5.6, ft[2]); kn, an = ik(h, an, 18.6, 18.6, V(1, .05, z * .3)); F = rz(ft[3]); core += [(h, kn), (kn, an)]; u1, u2 = norm(kn - h), norm(an - kn)
        h1, k1, k2, a2, a3 = low(h + u1 * 5 * op, q, 7), low(kn - u1 * 4.6 * op, q, 7), low(kn + u2 * 4.4 * op, 2 + q, 5), low(an - u2 * 3.4 * op, 2 + q, 5), low(an, q, 5.6)
        if fall and A_: k1, a2 = h1 + (k1 - h1) * V(1, 1 - fall, 1) + V(9 * fall * z, 0, 0), k2 + (a2 - k2) * V(1, 1 - fall, 1) + V(-10 * fall, 0, 0)
        s.group(1.0); s.cone(m('mail' if not A_ else 'plate2'), h1, k1, 6.4, 5.0); s.group(.7); s.cone(m('plate'), h1 + u1 * 3 + V(.8, 0, 0), k1, 6.0, 5.2); s.group(.6); s.cone(m('plate'), k2, a2, 5.2, 4.2); s.group(.4); s.ell(m('plate2'), low(kn + V(1.8, 0, 0), 4 + q, 4), (4.4, 4.8, 4.4)); s.group(.2); s.ring(m('gold'), low(kn + V(1.8, 0, 0), 4 + q, 4), norm(u1 + u2), 4.6, 1.0) if not A_ or not fall else None
        s.group(.8); s.ell(m('plate'), a3 + F @ V(4.4, -2.4, 0), (8.8, 3.6, 4.6), F); s.ell(m('plate'), a3 + F @ V(-1, -1.4, 0), (5.0, 4.2, 4.6), F); s.group(.2); s.tri(m('plate'), a3 + F @ V(9, -2, 2.6), a3 + F @ V(9, -2, -2.6), a3 + F @ V(16.0, -4.0, 0), 1.2); s.group(.2); s.ring(m('gold'), a3 + F @ V(0, 2.6, 0), F @ UP, 4.7, .9)
    # ---- trunk: breastplate, belt, a skirt of plates
    tr = V(0, 0, 0) if not fall or not A_ else low(tl(0, 14, 0), 6, 11) - tl(0, 14, 0); TB = T if not (A_ and fall) else T @ rz(70 * fall); tb = lambda x, y, z: hip + tr + (T @ V(0, 14, 0)) + TB @ V(x, y - 14, z); core += [(tl(0, 2, 0), tl(0, 28, 0))]
    if not (A_ and fall > .3):
        for k in range(12):
            t = T_ * k / 12; t2 = T_ * (k + 1) / 12; f = lambda q, y, R_: tl(R_ * math.cos(q) * .92, y, R_ * math.sin(q)) if y > -3 else tl(R_ * math.cos(q) * .92, -3, R_ * math.sin(q)) + V(-lag * .12, y + 3, 0); s.group(.3); s.quad(m('plate' if k % 2 else 'plate2'), f(t, 1, 9.2), f(t2, 1, 9.2), f(t2, -10, 12.2), f(t, -10, 12.2), 1.1)
            s.group(.15); s.cone(m('gold'), f(t, -10, 12.4), f(t2, -10, 12.4), .9, .9) if not G_ else None
    s.group(.7); s.ell(m('mail'), tl(0, 1.4, 0), (9.0, 4.6, 9.8), T) if not (A_ and fall) else None; s.group(2.0); s.ell(m('plate'), tb(.6, 16.6, 0), (10.8, 11.6, 13.6), TB); s.ell(m('plate'), tb(.6, 8.4, 0), (8.8, 8.0, 10.6), TB); bg = s.g; c0, TT = tb(0, 0, 0), TB
    def chest(P, N): d = (P - c0) @ TT; edge = np.abs(d[:, 1] - (22.4 - .055 * d[:, 2] ** 2)) < .8; mid = np.abs(d[:, 2]) < .55; seam = np.abs(d[:, 1] - (9.6 + .03 * d[:, 2] ** 2)) < .6; return np.where((d[:, 0] > 0) & (edge | seam) & (not G_), m('gold'), np.where((d[:, 0] > 0) & mid, -2, np.where(seam, -2, 0)))
    s.tex.append(((bg,), chest)); s.group(.4); s.ell(m('gold'), tb(.4, 3.4, 0), (9.8, 1.7, 10.8), TB)
    if B: s.group(.4); s.ell(m('gold'), tb(10.6, 17.4, 0), (1.6, 3.8, 3.4), TB); s.group(.2); s.ell(m('cape'), tb(11.8, 17.4, 0), (1.0, 2.0, 1.8), TB)
    if 0: s.under.append(disc([(27 * S, (70, 150, 255, 26)), (17 * S, (120, 190, 255, 40))], tl(0, 14, 0))) if fall < .5 else None
    # ---- the Baron's cape
    if B:
        G = []; na = 11
        for r in range(7):
            u = r / 6; row = []
            for q in range(na + 1): an = math.radians(100 + 160 * q / na); R_ = 11.5 + 5.5 * u; w = ss((u - .1) / .7); rag = (2.4 * math.sin(q * 2.3 + 1) + 1.6 * math.sin(q * 5.2)) if r == 6 else 0; b_ = tl(-1, 27 - 24 * u, 0) * (1 - w) + V(hip[0] - 3, tl(0, 27, 0)[1] * (1 - u) + 9 * u, 0) * w; row.append(b_ + (T * (1 - w) + np.eye(3) * w) @ V(R_ * math.cos(an) * (.9 + .12 * u * math.cos(q * math.pi)), 0, R_ * 1.05 * math.sin(an)) + V(-lag * 1.5 * u * u, rag + (1.2 * math.sin(a + q) if r > 4 else 0), 0))
            G.append(row)
        s.group(1.0); [s.quad(m('cape'), G[r][q], G[r][q + 1], G[r + 1][q + 1], G[r + 1][q], 1.0) for r in range(6) for q in range(na)]; [s.tri(m('cape'), G[6][q], G[6][q + 1], (G[6][q] + G[6][q + 1]) / 2 + V(-lag * .3, -(3 + 2.4 * math.sin(q * 1.9)), 0), .8) for q in range(na)]
    # ---- head
    nod = p['nod']; HR = ry(20 + p['tw'] * .3) @ rz(nod - p['lean'] * .4); hy = 38.5 + 2.6 * op + (1.2 * math.sin(a - 1) if A_ else 0); c = tl(2.6, hy, 0); core += [(tl(0, 26, 0), c)]
    if A_ and fall: c = low(tl(2.6, hy, 0), 7, 9) + V(16 * fall, 0, -8 * fall); HR = HR @ rz(-120 * fall)
    hl = lambda x, y, z: c + HR @ V(x, y, z); s.head = s.g + 1
    s.group(.8); s.ell(m('plate2'), tb(.6, 26.0 + .4 * op, 0), (7.6, 3.4, 8.2), TB); s.group(.3); s.ring(m('gold'), tb(.8, 28.0 + .4 * op, 0), TB @ UP, 7.2, 1.0)
    if B:      # a proud pale face, hair combed back, a moustache with points
        mo = p['mo']; s.group(1.0); s.cone(m('skin'), tl(.6, 26, 0), hl(-1, -6, 0), 5.0, 4.8); s.group(2.2); s.ell(m('skin'), c, (10.2, 11.4, 9.8), HR); s.ell(m('skin'), hl(3.4, -5.6 - 1.2 * mo, 0), (7.0, 6.2 + .6 * mo, 7.6), HR); hg = s.g; s.group(.9); s.chain(m('skin'), [hl(9.4, 2.6, 0), hl(12.0, -.6, 0), hl(12.4, -2.6, 0)], [1.5, 2.0, 2.1]); ng = s.g
        for z in (-1, 1): s.group(.6); s.ell(m('skin'), hl(-.4, -.4, z * 9.8), (2.2, 3.2, 1.5), HR)
        s.group(1.4); s.ell(m('hair'), hl(-3.0, 3.4, 0), (10.6, 11.6, 10.9), HR); s.ell(m('hair'), hl(11.8, -4.0, 0), (9.6, 11.4, 9.6), HR, op=1); hr = s.g; s.tex.append(((hr,), lambda P, N: (lambda q: np.where(np.mod(q[:, 2] * 1.1 + .5 * np.sin(q[:, 0] * .3), 3.2) < .5, -2, 0))((P - c) @ HR)))
        s.group(.5); [strand(s, m('hair'), hl(-9.6, -1, z), HR @ V(-.4, -.8, z * .05), 7, V(-lag * .05, -.9, 0), 3.2, 5, .6, a + z, .4) for z in (-6, -2, 2, 6)]; [(s.group(.3), s.cone(m('hair'), hl(1.0, 2, z * 9.4), hl(2.0, -2.6, z * 9.2), 1.7, .7)) for z in (-1, 1)]
        for z in (-1, 1): s.group(.5); s.chain(m('hair'), [hl(11.9, -4.3, z * .5), hl(11.4, -5.1, z * 3.4), hl(9.0, -4.8, z * 6.8), hl(7.4, -2.4, z * 9.6)], [1.2, 1.5, 1.05, .3])
        def face(z):
            H = [hg]; U = z.R * S; g = lambda y, zz, x=0: z.fr(hl(9.9 + x - .050 * zz * zz, y, zz)); e_ = p['eye']
            for zz, k_ in ((-4.3, 1), (4.0, .86)):
                x, y = g(1.0, zz); z.oval(x, y + .3 * U, 3.2 * U * k_, 2.6 * U, (112, 108, 134), H, .75, soft=.6 * U)
                if e_ > .3: z.poly([(x - 2.6 * U * k_, y + .1 * U), (x, y - 1.5 * U), (x + 2.6 * U * k_, y + .1 * U), (x, y + 1.3 * U)], (238, 246, 255), H); z.oval(x + .3 * U, y - .1 * U, 1.15 * U, 1.35 * U, (64, 150, 232), H); z.oval(x + .3 * U, y - .1 * U, .5 * U, .6 * U, (8, 16, 40), H)
                z.stroke([g(4.0, zz - 2.7 * (1 if zz < 0 else -.6)), g(3.6, zz), g(2.9 if zz < 0 else 4.0, zz + 2.4)], 1.5 * U, (16, 16, 24), H)
            z.stroke([g(-2.2, -6.2), g(-4.8, -5.6)], .7 * U, (150, 146, 160), H); x, y = g(-8.0 - .7 * mo, 0); z.oval(x, y, 2.6 * U, (.5 + 2.0 * mo) * U, (44, 12, 22), H)
        s.hd.append(face)
    else:      # a closed helmet with a slit, and something behind the slit
        s.group(1.0); s.cone(m('mail'), tl(.6, 25, 0), hl(-.6, -6, 0), 5.6, 6.0) if not A_ else None; s.group(1.8); s.ell(m('plate'), hl(-.6, 1.6, 0), (10.8, 12.2, 10.6), HR); s.ell(m('plate'), hl(2.0, -5.4, 0), (8.6, 6.6, 9.0), HR); hg = s.g; s.group(.8); s.chain(m('plate2'), [hl(7.4, 6.6, 0), hl(12.6, -.2, 0), hl(13.2, -3.0, 0), hl(9.8, -10.6, 0)], [2.2, 3.4, 3.4, 2.2]); s.ell(m('plate2'), hl(5.0, -4.6, 0), (7.6, 5.8, 9.2), HR); vg = s.g
        s.tex.append(((vg,), lambda P, N: (lambda q: np.where((np.abs(np.mod(q[:, 1] + 20, 2.8) - 1.4) < .42) & (np.abs(q[:, 2]) > 2.0) & (np.abs(q[:, 2]) < 6.8) & (q[:, 1] < -3.6), m('dark_'), 0))((P - c) @ HR)))
        s.group(.4); s.chain(m('gold'), [hl(9.8, 9.2, 0), hl(3, 13.8, 0), hl(-6, 13.0, 0), hl(-11, 6, 0)], [1.1, 1.8, 1.8, 1.1])
        s.hd.append(lambda z: z.poly([z.fr(hl(12.4 - .05 * q * q, y_, q)) for q, y_ in [(-8.4, 2.4), (-4, 2.9), (0, 1.6), (4, 2.9), (8.0, 2.4), (8.0, -.2), (4, .1), (0, -.8), (-4, .1), (-8.4, -.2)]], (6, 40, 60) if G_ else (4, 8, 18), [hg, vg]))
        if A_: [s.chain(m('gold'), [hl(-4, 13, 0), hl(-9, 19 + k, k * 1.4), hl(-17 - lag * .3, 17 + k + sn, k * 2.4)], [1.6, 2.0, .4]) for k in (-1, 0, 1)]
        if p['eye'] > .1 and not (fall > .4): lights(s, c, [hl(11.4, 1.2, z * 4.4) for z in (-1, 1)], 2.5 * (S / 1.1) ** .5, ((60, 160, 255), (150, 214, 255), (240, 252, 255)) if A_ else ((90, 230, 255), (190, 250, 255), (255, 255, 255)), k=min(1.6, p['eye']), slit=1.6)
    # ---- arms, weapon, shield
    H_ = {}; gd = p['gold'] > .4
    dn, en = norm(V(*p['dn'])), V(*p['en']); hN = V(*p['hn']) + hip; hF = V(*p['hf']) + hip
    if A_ and anim != 'drained' and not (anim == 'death'): hF = hN + dn * 18
    for q, (z, h, d) in enumerate(((1, hF, dn if A_ else V(.3, .9, 0)), (-1, hN, dn))):
        sh = tl(0, 22.6, z * (14.0 + 1.6 * op)); el, h = ik(sh, h, 16.4, 17.0, T @ V(-.6, -.6, z * .7)); core += [(sh, el), (el, h)]; u1, u2 = norm(el - sh), norm(h - el); s0, e1, e2, w_ = low(sh + u1 * 5 * op, 8 + q, 5), low(el - u1 * 4 * op, 8 + q, 5), low(el + u2 * 3.6 * op, 10 + q, 4), low(h - u2 * (2 + 3.4 * op), 10 + q, 4)
        if fall and A_: e1, w_ = s0 + (e1 - s0) * V(1, 1 - fall, 1) + V(8 * fall, 0, 0), e2 + (w_ - e2) * V(1, 1 - fall, 1) + V(-9 * fall, 0, 0)
        s.group(1.0); s.cone(m('mail' if not A_ else 'plate2'), s0, e1, 4.9, 4.0); s.group(.5); s.cone(m('plate'), e2, w_, 4.0, 3.9); s.cone(m('plate'), w_, w_ - u2 * 3, 4.2, 5.2); s.group(.3); s.ell(m('plate2'), low(el, 10 + q, 4), (3.9, 3.9, 3.9)); po = low(tl(-.2, 24.4 + .8 * op, z * (15.0 + 1.8 * op)), 8 + q, 6)
        s.group(1.0); s.ell(m('plate'), po, (8.6, 7.2, 7.6), T @ rx(-z * 18)); s.group(.4); s.ell(m('plate2'), po + T @ V(0, -3.6, z * 2.6), (7.6, 4.6, 6.4), T @ rx(-z * 26)); s.group(.2); s.ring(m('gold'), po + T @ V(0, -2.0, z * 1.4), T @ norm(V(0, 1, z * .55)), 8.0, 1.0)
        if not (A_ and fall > .2): H_[z] = fist(s, m, 'plate2', el, h, d, .84)
    if p['sw'] and not (A_ and fall):
        if A_: s.segs.append(axe2(s, m, hN + norm(hN - tl(0, 20, -14)) * 1.0, dn, en))
        else: s.segs.append(sword(s, m, H_[-1], dn, en, 47 if B else 39, 1.0 if B else .92, 'blaze' if gd else 'steel'))
        if gd: A, C = s.segs[-1]; s.over.append(disc([(9 * S, (255, 200, 60, 40))], A + (C - A) * .55)); s.under.append(disc([(15 * S, (255, 190, 40, 40))], A + (C - A) * .5))
    elif A_ and fall: h = low(hN, 11, 3); s.segs.append(axe2(s, m, h * V(1, 1, 1) + V(6 * fall, 0, 0), norm(V(.34 + fall, .94 * (1 - fall), .3 * fall)), V(0, .1, 1) * fall + en * (1 - fall)))
    if p['sh']: nn = V(.82, .10, -.56) if anim != 'charge' else V(.96, -.05, -.26); shield(s, m, H_[1] + norm(nn) * 3.4 + V(0, 1, 0), nn, UP, 15.6)
    if A_ and not (fall > .5):      # what holds the pieces together
        for A, C in core: s.group(.2); s.chain(m('spirit'), [A, (A + C) / 2 + V(.8 * math.sin(a + A[1]), 0, 0), C], [3.1, 3.7, 3.1])
    s.head = (s.head, s.g, c); s.pel = tl(0, 8, 0); W = dict(spectre=(360, 290, 170, 220), armour=(460, 370, 220, 280), baron=(620, 460, 300, 360))[kind]; return s, m.l, W, 3
def spectre(a, i, n): return knight('spectre', a, i, n)
def armour(a, i, n): return knight('armour', a, i, n)
def baron(a, i, n): return knight('baron', a, i, n)
def shieldfly(a, i, n):      # his shield in the air: flat like a plate, seen a little from above, turning
    s = Scene(1.5, 20, 34); m = Mats(K(skin=SILVER, plate=__import__('knights').PL, gold=__import__('knights').GOLDT)); t = math.tau * i / n; shield(s, m, V(0, 0, 0), norm(V(.10, 1, -.06)), V(math.cos(t / 4), 0, math.sin(t / 4)), 15.6); return s, m.l, (70, 60, 35, 30), 3
NEW = dict(shieldfly=shieldfly)
BODY = dict(spectre=[32, 86], armour=[50, 116], baron=[60, 140])
ANCHOR = dict(spectre=(170, 220), armour=(220, 280), baron=(300, 360))
ROWS = dict(spectre=(1.0, [['stand', 6, 6, True], ['walk', 8, 11, True], ['swing', 6, 10, False], ['death', 8, 10, False], ['drained', 4, 8, True]]), armour=(1.3, [['stand', 8, 7, True], ['walk', 12, 9, True], ['swing', 11, 14, False], ['death', 12, 12, False], ['drained', 6, 8, True]]),
    baron=(1.5, [['stand', 8, 6, True], ['walk', 12, 11, True], ['talk', 8, 9, True], ['swing', 11, 15, False], ['charge', 8, 14, True], ['gold', 11, 12, False], ['toss', 9, 12, False], ['stand_n', 8, 6, True], ['walk_n', 12, 11, True], ['swing_n', 11, 15, False], ['charge_n', 8, 14, True], ['gold_n', 11, 12, False], ['death', 12, 12, False]]), shieldfly=(1.0, [['fly', 8, 24, True]]))
