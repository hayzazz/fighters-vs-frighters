"""v71: the Flying Octopus of the harbour, everything that lives in the Spooky Swamp (three-eyed toad, giant spider, giant moth), the Swamp Witch on her broom, and the frog she turns people into."""
import math
import numpy as np
from core import *
from creatures import Mats, Scene
from flesh import curve, hand, strand, gait, turn, lock, hang
from monsters import lights, keys, K, UP, T_, ss, fist
INKY = ('#08080c', '#14131a', '#22212b', '#383744', '#5a596a')
def tip(s, deg, dx=0, dy=0, pv=(0, 0, 0)):
    R = rz(deg); p = V(*pv) * s.S; s.place(R, p - R @ p + V(dx, dy, 0))
FALL8 = ((12, 0, 7), (36, -2, 16), (64, -4, 15), (90, -6, 1), (78, -6, 6), (88, -6, 1), (91, -6, 0), (91, -6, 0))      # thrown on the back, a bounce, still
def fallen(s, i, pv=(0, 20, 0), lift=0, k=1.0): d, x, y = seq(list(FALL8), min(7, i)); tip(s, d * k, x, y + lift * ss(i / 3), pv)
def floor(s, q, h=1.2, out=.0):
    """a point that may not go through the ground, whichever way the body is lying: it is lifted onto it, and slides away from the body by what it lost"""
    w = s.GR @ (np.asarray(q, float) * s.S) + s.GT; d = h * s.S - w[1]
    if d <= 0: return np.asarray(q, float)
    w = w + V(np.sign(w[0]) * d * out, d, 0); return s.GR.T @ (w - s.GT) / s.S
def world(s, x, y, z): return s.GR.T @ (V(x, y, z) * s.S - s.GT) / s.S      # a point given from the ground, not from the body
def spots(s, g, c, R, mt, q=((.62, 1), (.71, 2), (.55, .4)), th=2.05):
    s.tex.append(((g,), lambda P, N: (lambda d: np.where(np.sin(d[:, 0] * q[0][0] + q[0][1]) + np.sin(d[:, 1] * q[1][0] + q[1][1]) + np.sin(d[:, 2] * q[2][0] + q[2][1]) > th, mt, 0))((P - c) @ R)))

# ================================================================================================ THE FLYING OCTOPUS
TURQ = ('#06282e', '#0c434a', '#146169', '#2b858a', '#62b3b0'); TURQ2 = ('#2c5a58', '#4c8480', '#78b0a6', '#a4d2c4', '#d4f0e2')
def octopus(anim, i, n):
    """a swollen dark turquoise head that drifts along on eight arms, two orange lamps for eyes"""
    s = Scene(1.22, 30, 6); m = Mats(K(skin=TURQ, under=TURQ2, brow=('#041c22', '#08323a', '#0e4a52', '#1e686e', '#3f8f90'), beak=INKY, ink=('#050508', '#0a0a10', '#14141c', '#262632', '#4a4a5c'))); a = T_ * i / n; sn = math.sin(a); s.segs = []; fly = anim in ('stand', 'walk'); sp = 1 + .5 * sn; ln, y, puff, cur = 14, 46 + 2.4 * sn, 0., 0.
    if anim == 'walk': ln = 30
    if anim == 'shoot':      # 0-3 it swells up and draws its arms back, 4 the jet, 5 slack again
        y, puff, ln, cur, sp = [np.interp(i, (0, 1, 2, 3, 4, 5), q) for q in ((46, 48, 50, 51, 44, 45), (.1, .5, .8, 1, -.35, -.1), (10, 0, -8, -12, 34, 22), (0, .4, .8, 1, 0, 0), (1, .8, .6, .5, 1.7, 1.3))]
    lie = 0.
    if anim == 'death': lie = ss((i - 1.4) / 3.0); y = float(np.interp(i, range(8), (47, 45, 34, 20, 11, 13.5, 11, 11))); ln = float(np.interp(i, range(8), (-6, -16, -26, -44, -66, -60, -66, -66))); sp, cur = 1.2, .1
    if anim == 'hurt': h = hk(i); tip(s, 26 * h, -4 * h, 2 * h, (0, 46, 0)); sp = 1 + .7 * h; puff = -.30 * h
    if anim == 'drained': tip(s, 14 + 6 * sn, 0, 3 + sn, (0, 46, 0)); sp = 1.4 + .3 * sn
    H = ry(24) @ rz(-ln); c = V(0, y, 0); q = lambda x, yy, z: c + H @ V(x, yy, z); g = 1 + .12 * puff
    for k in range(8):      # the arms: out from under the head, down, and curling at the ends
        th = math.radians(22.5 + 45 * k); dx, dz = math.cos(th), math.sin(th); L = 35 + 5 * math.sin(k * 2.1); P, R_ = [], []; w = [math.sin(a - t * .75 + k * 1.7) for t in range(8)]
        for j in range(8):
            t = j / 7; out = (5.4 + 13.5 * sp * math.sin(min(1, t * 1.15) * 1.9)) * (1 - .3 * cur * t); back = (-13 if anim == 'walk' else -5) * t * t - 10 * cur * t; crl = 11.0 * (max(0, t - .62) / .38) ** 1.3
            P.append(c + ry(24) @ V(dx * out + back + 3.2 * w[j] * t + crl * (.8 if dx > 0 else -.6), -7 - L * t * (1 - .16 * sp * t) + crl * .95, dz * (out * .95) + 2.0 * w[j] * t)); R_.append(3.6 * (1 - t) ** .7 + .7)
            if lie: far = 7 + (L * .92) * t; wv = 5.0 * math.sin(t * 5.2 + k * 1.9) * t; flat = V(c[0] - 1 + dx * far - dz * wv + (6 if dx > 0 else -4) * t, max(R_[-1], 7.5 * (1 - t) ** 2.2), dz * far * .9 + dx * wv); P[-1] = P[-1] * (1 - lie) + flat * lie; P[-1][1] = max(R_[-1], P[-1][1])
        s.group(.7); s.chain(m('skin'), P, R_)
        if k in (5, 6, 7, 4): s.group(.1); [s.ell(m('under'), P[j] + V(.8 if dx > 0 else -.6, -.6, -R_[j] * .72), (R_[j] * .5, R_[j] * .5, R_[j] * .42)) for j in (2, 3, 4, 5)]
    s.group(1.6); s.ell(m('skin'), q(2, -3.4, 0), (10.0, 6.6, 10.4), H); s.group(2.4); s.ell(m('skin'), q(-4.0 - 1.6 * g, 13.0 * g, 0), (13.6 * g, 15.6 * g, 13.4 * g), H @ rz(22)); s.ell(m('skin'), q(2.4, 3.4, 0), (10.8, 9.0, 11.8), H); hg = s.g; spots(s, hg, c, H, m('brow'), th=1.75)
    for z in (-1, 1): s.group(.8); s.ell(m('skin'), q(9.0, 4.2, z * 7.0), (5.0, 5.4, 4.8), H); s.group(.4); s.chain(m('brow'), [q(12.6, 9.4, z * 3.2), q(13.0, 9.6, z * 7.2), q(9.4, 8.2, z * 11.0)], [1.5, 2.3, 1.3])
    s.group(.4); s.cone(m('brow'), q(11, -3.2, 0), q(15.4 + 3 * max(0, -puff) * 2, -4.6, 0), 2.9 + .5 * puff, 2.2); s.group(.1); s.ell(m('ink'), q(15.6 + 6 * max(0, -puff), -4.7, 0), (.9, 1.5, 1.5), H)
    if anim != 'death' or i < 3: lights(s, c, [q(13.2, 4.4, z * 7.2) for z in (-1, 1)], 3.4, ((255, 120, 20), (255, 184, 60), (255, 246, 200)), k=1.0 + .15 * puff, slit=1.25)
    s.pel = c; return s, m.l, (260, 220, 130, 170), 4

# ================================================================================================ THE MUTATED TOAD
TOAD = ('#0a2c30', '#114a4c', '#1c6a68', '#378e86', '#74bba8'); BELLY = ('#5c5a34', '#8c884e', '#bcb670', '#dcd89a', '#f6f2cc'); GUM = ('#4c1420', '#7c2434', '#ac3c4c', '#d2646c', '#f0a0a0')
def toad(anim, i, n):
    """as big as a dog, three yellow eyes, and a mouth it has no business having"""
    s = Scene(1.30, 32, 9); m = Mats(K(skin=TOAD, dark=('#071f24', '#0c3438', '#144c4e', '#276a68', '#4f9186'), belly=BELLY, gum=GUM, tooth=('#a89c78', '#cfc49c', '#efe8c8', '#fbf8e6', '#ffffff'), maw_=('#14040a', '#220810', '#360e18', '#501824', '#70283a'), yel=('#8a6a08', '#c89a10', '#f4c820', '#ffe45a', '#fff8c0'), pup='#0c0a08')); a = T_ * i / n; sn = math.sin(a); s.segs = []
    p = K(y=12, lean=8, mo=.10, thr=0., hl=(-13, 0, 15), fl=(15, 0, 12), sq=1., st=0.)      # y = height of the body, st = how far the hind legs are stretched
    if anim == 'stand': p.update(y=12 + .7 * sn, thr=.5 + .5 * sn)
    if anim == 'jump':      # 0-1 down into the knees, 2-5 through the air, 6-7 landing
        T = [K(y=9, lean=4, sq=.94), K(y=7.5, lean=12, sq=.88), K(y=17, lean=38, st=1., fl=(17, 6, 11), sq=1.06), K(y=19, lean=24, st=1., fl=(18, 9, 11), sq=1.08), K(y=18, lean=2, st=.6, fl=(20, 6, 12)), K(y=16, lean=-14, st=.15, fl=(21, 1, 12)), K(y=8, lean=10, sq=.86, fl=(18, 0, 14)), K(y=11, lean=8, sq=.95)]; p.update({k: seq([dict(p, **q)[k] for q in T], min(7, i)) for k in p})
    if anim == 'throw':      # the tongue: chest out, mouth wide, snap
        T = [K(lean=2, thr=.9), K(lean=-10, y=13, thr=1.3, mo=.35), K(lean=-14, y=14, thr=1.2, mo=.6), K(lean=16, y=11, mo=1.15, thr=0), K(lean=12, y=11.5, mo=.95)]; p.update({k: seq([dict(p, **q)[k] for q in T], min(4, i)) for k in p})
    if anim == 'swing':      # the bite: rears back, then the whole head goes forward
        T = [K(lean=-6, y=13, mo=.4), K(lean=-20, y=15, mo=1.0), K(lean=-24, y=16, mo=1.25), K(lean=30, y=13, mo=.25), K(lean=26, y=11, mo=.05), K(lean=14, mo=.1)]; p.update({k: seq([dict(p, **q)[k] for q in T], min(5, i)) for k in p})
    if anim == 'death': fallen(s, i, (0, 12, 0), -2, 1.92); p.update(mo=.8 - .35 * ss((i - 2) / 3), st=.55 * ss(i / 2) * (1 - ss((i - 2) / 3))); limp = ss((i - 1.6) / 2.6)
    else: limp = 0.
    if anim == 'hurt': h = hk(i); tip(s, 16 * h, -3 * h, 0, (-12, 0, 0)); p.update(y=12 + 1.5 * h, lean=8 - 10 * h, mo=.1 + .8 * h, sq=1 - .06 * h)
    if anim == 'drained': tip(s, 26 + 5 * sn, 0, 8 + sn, (-6, 12, 0)); p.update(mo=.8 + .2 * sn, st=.6)
    x0 = 4 * (p['lean'] / 30 if anim == 'swing' else 0); T = rz(-p['lean']); c = V(x0, p['y'], 0); tl = lambda x, y, z: c + T @ V(x, y, z); sq = p['sq']
    # ---- hind legs, folded like jack-knives
    for z in (1, -1):
        h = tl(-9, -1, z * 9); f0 = V(x0 * .3 + p['hl'][0], 0, z * p['hl'][2]); f1 = h + V(-21, -9, z * 3); f = f0 * (1 - p['st']) + f1 * p['st']; f[1] = max(1.4, f[1]) if anim not in ('jump', 'death', 'drained') else f[1]; f = f * (1 - limp) + (h + V(-9, -7 + 2.5 * z, z * 13)) * limp; kn, f = ik(h, f, 14.5, 14, V(.75, .8, z * .55) * (1 - limp) + V(.55, -.55, z * .9) * limp); s.group(1.8); s.cone(m('skin'), h, kn, 7.0, 4.8); g1 = s.g; s.group(1.0); s.cone(m('dark'), kn, f, 4.6, 2.7); spots(s, g1, c, T, m('dark'), th=1.9)
        for q in (-1, 0, 1): s.group(.3); d = norm(V(1, -.02, q * .42 + z * .22)) if p['st'] < .5 else norm(V(-1, -.4, q * .4)); s.cone(m('dark'), f, f + d * 9.6, 2.0, 1.2); s.ell(m('dark'), f + d * 9.8, (1.9, 1.4, 1.9))
    # ---- body, belly, throat
    s.group(2.6); s.ell(m('skin'), tl(-3, 2, 0), (16.6, 11.4 * sq, 15.4), T); s.ell(m('skin'), tl(-12, -.5, 0), (9, 8.6 * sq, 12), T); bg = s.g; spots(s, bg, c, T, m('dark'), th=1.55); s.group(1.4); s.ell(m('belly'), tl(5.4, -3.8, 0), (11.0 + 1.6 * p['thr'], 8.4 * sq + 1.4 * p['thr'], 12.0 + 1.2 * p['thr']), T)
    for k in range(11): v = norm(V(math.sin(k * 1.9) - .5, .9 + .3 * math.sin(k), 1.1 * math.cos(k * 2.6))); s.group(.2); s.ell(m('dark'), tl(-3, 2, 0) + T @ (v * V(16.4, 11.6 * sq, 15.2)), (1.7 + .5 * (k % 3),) * 3)
    # ---- the head: nearly all mouth
    mo = p['mo']; hd = tl(11, 6, 0); HU = T @ rz(9 + 17 * mo) @ ry(8); HL = T @ rz(4 - 24 * mo) @ ry(8); u = lambda x, y, z: hd + HU @ V(x, y, z); l = lambda x, y, z: hd + HL @ V(x, y, z)
    s.group(.5); s.ell(m('maw_'), hd + T @ V(4.6, -.4, 0), (8.6, 2.2 + 4.8 * mo, 11.0), T); s.group(1.8); s.ell(m('skin'), u(4, 3.6, 0), (12.4, 5.8, 13.4), HU); s.ell(m('skin'), u(10, 2.8, 0), (7.4, 4.0, 9.8), HU); hg = s.g; spots(s, hg, hd, HU, m('dark'), th=1.9); s.group(1.4); s.ell(m('belly'), l(4.8, -3.4, 0), (12.4, 3.8, 12.8), HL); s.group(.5); s.chain(m('skin'), [l(2, -1.4, -13.0), l(10.5, -1.4, -10.2), l(16.4, -1.5, -3.6), l(16.4, -1.5, 3.6), l(10.5, -1.4, 10.2), l(2, -1.4, 13.0)], [1.4, 1.7, 1.8, 1.8, 1.7, 1.4])
    for q in range(11):
        z = (q - 5) * 2.3; x = 16.8 * math.sqrt(max(.05, 1 - (z / 13.6) ** 2)); long_ = 1.25 if q % 2 else .85; s.group(.1); s.cone(m('tooth'), u(x - 1.4, .4, z), u(x - .8, -4.0 * long_, z), 1.05, .2); s.group(.1); s.cone(m('tooth'), l(x - 1.8, -1.6, z + 1.1), l(x - 1.4, 2.6 * long_, z + 1.1), .95, .2)
    if anim == 'throw' and i >= 2.5: s.group(.6); s.cone(m('gum'), l(2, .6, 0), l(17, 1.8, 0), 3.0, 2.4)
    elif limp > .3: s.group(.5); q0 = l(8, 1.0, -3); q1 = l(17, 2.0, -7); s.chain(m('gum'), [q0, q1, floor(s, q1 + s.GR.T @ V(-5, -9, -3), 1.6), floor(s, q1 + s.GR.T @ V(-14, -16, -5), 1.6)], [3.0, 2.8, 2.8, 2.2])
    elif mo > .3: s.group(.5); s.ell(m('gum'), l(7, .2, 0), (7.4, 1.8, 6.0), HL)
    [(s.group(.1), s.ell(m('pup'), u(16.6, 4.4, z * 2.2), (.8, .8, .8), HU)) for z in (-1, 1)]
    # ---- three eyes: one on each side of the skull and a bigger one between them
    for e, r in ((u(6.6, 7.4, -9.4), 4.3), (u(6.6, 7.4, 9.4), 4.3), (u(3.2, 12.0, 0), 5.0)):
        s.group(.9); s.ell(m('skin'), e - HU @ V(1.6, .9, 0), (r + .5,) * 3); s.group(.3); s.ell(m('yel'), e, (r, r, r)); eg = s.g
        def slit(z, e=e, r=r, eg=eg): x, y = z.fr(e + s.GR.T @ s.V0.T @ V(1.2, 0, -r)); k = z.R * 1.30; z.oval(x, y, r * .95 * k, r * .95 * k, (255, 214, 40), [eg]); z.oval(x + .5 * k, y - .8 * k, r * .5 * k, r * .5 * k, (255, 238, 120), [eg]); z.oval(x + .2 * k, y, .85 * k, r * .72 * k, (20, 12, 8), [eg])
        s.hd.append(slit)
    # ---- front legs
    for z in (1, -1):
        sh = tl(8, -2, z * 10.4); f = V(x0 * .4 + p['fl'][0], p['fl'][1] + 1.6, z * p['fl'][2]); f = f if anim not in ('jump',) else c + V(p['fl'][0] - 2, p['fl'][1] - p['y'] + 2 + (3 if 2 <= i <= 5 else 0), z * p['fl'][2]); f = f * (1 - limp) + (sh + V(5, -3 - 2 * z, z * 12)) * limp; el, f = ik(sh, f, 9, 9.4, V(-.6, .3 - 1.0 * limp, z)); s.group(1.2); s.cone(m('skin'), sh, el, 4.4, 3.3); s.cone(m('skin'), el, f, 3.3, 2.3)
        for q in (-1, 0, 1): s.group(.3); d = norm(V(1, -.02, q * .5 - z * .1)); s.cone(m('dark'), f, f + d * 6.4, 1.7, 1.0); s.ell(m('dark'), f + d * 6.6, (1.5, 1.2, 1.5))
    s.segs.append((u(6, -2, 0), u(18, -4, 0))); s.pel = c; return s, m.l, (300, 230, 150, 180), 4

# ================================================================================================ THE GIANT SPIDER
BLK = ('#07070b', '#111118', '#1e1d28', '#343240', '#5a566a'); BLK2 = ('#0c090e', '#1b141f', '#2d2333', '#46394e', '#6c5c76')
def gspider(anim, i, n):
    """black, bristly, low on eight legs, a cluster of red lights in front"""
    s = Scene(1.22, 34, 11); m = Mats(K(skin=BLK, back=BLK2, joint=('#1a0c10', '#34161c', '#54242c', '#7a3a40', '#a86060'), mark=('#560a10', '#92141a', '#d02c28', '#f86048', '#ffb090'), fang=('#5a4634', '#8c7050', '#bc9c74', '#e0c8a0', '#fff0d0'))); a = T_ * i / n; sn = math.sin(a); s.segs = []; lp = 0
    p = K(y=17, pit=0, x=0, ab=6, rear=0., up=0., bite=0.)
    if anim == 'stand': p.update(y=17 + .8 * sn, ab=6 + 2 * math.sin(a - 1))
    if anim == 'walk': p.update(y=16 + 1.0 * math.sin(2 * a), pit=2 * math.sin(2 * a + .6), ab=5 + 2 * math.sin(2 * a))
    if anim == 'pounce': T = [K(y=12, pit=8, x=-3), K(y=10, pit=14, x=-6, rear=.35), K(y=20, pit=16, up=1., rear=1., bite=.8, x=4), K(y=19, pit=-6, up=.9, rear=1., bite=1., x=4), K(y=12, pit=-10, bite=.3, rear=.2)]; p.update({k: seq([dict(p, **q)[k] for q in T], min(4, i)) for k in p})
    if anim == 'shoot': T = [K(pit=6, ab=14), K(pit=14, ab=26, y=18, rear=.4), K(pit=17, ab=36, y=18, rear=.55), K(pit=4, ab=46, y=15, rear=.3, x=2), K(pit=2, ab=30), K(pit=0, ab=12)]; p.update({k: seq([dict(p, **q)[k] for q in T], min(5, i)) for k in p})
    if anim == 'death': lp = ss((i - .6) / 4.4); fallen(s, i, (0, 17, 0), -8, 1.98); p.update(ab=2)
    if anim == 'hurt': h = hk(i); p.update(y=17 + 3 * h, pit=20 * h, x=-5 * h, ab=6 - 10 * h, rear=.75 * h, bite=.8 * h)
    if anim == 'drained': tip(s, 24 + 5 * sn, 0, 8, (0, 17, 0)); lp = .45 + .12 * sn
    R = rz(p['pit']); c = V(p['x'], p['y'], 0); P = lambda x, y, z: c + R @ V(x, y, z); Ra = R @ rz(-p['ab']); ac = P(-9, 2, 0) + Ra @ V(-12, 1, 0)
    s.group(1.2); s.cone(m('skin'), P(-6, 0, 0), ac + Ra @ V(9, 0, 0), 3.6, 3.6); s.group(2.6); s.ell(m('back'), ac, (14.6, 11.6, 12.8), Ra); s.ell(m('back'), ac + Ra @ V(-9, -1.4, 0), (8.6, 8.0, 8.8), Ra); ag = s.g; s.group(.4); [s.cone(m('skin'), ac + Ra @ V(-15.5, -4, z * 2), ac + Ra @ V(-19.5, -6, z * 2.6), 1.8, .6) for z in (-1, 1)]
    s.tex.append(((ag,), lambda Q, N: (lambda d: np.where((np.abs(d[:, 2] + 2) < 1.5 + .6 * np.abs(np.mod(d[:, 0] + 20, 9) - 4.5)) & (np.abs(d[:, 0] + 2) < 9) & (d[:, 1] > 1), m('mark'), 0))((Q - ac) @ Ra)))
    for k in range(20): v = norm(V(math.cos(k * 2.4), .35 + .6 * math.sin(k * 1.3), math.sin(k * 2.4) * .95)); s.group(); s.cone(m('skin'), ac + Ra @ (v * V(14, 11, 12.2)), ac + Ra @ (v * V(19, 15.6, 17)), .8, .15) if v[1] > -.15 else None
    s.group(2.0); s.ell(m('skin'), c, (10.4, 6.6, 8.8), R); s.group(1.2); s.ell(m('skin'), P(9.6, 1.4, 0), (6.8, 6.4, 7.4), R)
    for z in (-1, 1): s.group(.7); s.cone(m('skin'), P(13.6, -1.2, z * 2.9), P(16.8 + p['bite'], -5.6, z * 3.2), 3.0, 2.3); s.group(.2); q0 = P(16.8 + p['bite'], -5.8, z * 3.2); s.cone(m('fang'), q0, q0 + R @ V(1.2 + 4 * p['bite'], -5.4 + 1.6 * p['bite'], -z * 1.0), 1.4, .2)
    for z in (1, -1):
        s.group(.6); q1 = P(12, -2, z * 5.6); q2 = q1 + R @ V(7, 1.6 + 2 * math.sin(a * 2 + z), z * 2.6); s.chain(m('back'), [q1, q2, q2 + R @ V(3.4, -5.4, -z * .6)], [1.9, 1.7, 1.1])      # feelers
        for k in range(4):
            o = P(6.4 - k * 4.2, -.4, z * 7.0); gx = (27, 12, -13, -29)[k]; gz = z * (17 + (3, 11, 11, 4)[k]); f = V(p['x'] * .4 + gx, 0, gz)
            if anim == 'walk': A = gait(i / n + (.5 if (k + (z > 0)) % 2 else 0) + k * .05, 8, 9, 0, 0, .56); f = f + V(A[0], A[1], 0)
            if k == 0 and p['rear'] > 0: f = f * (1 - p['rear']) + (c + V(27, 16, z * 10)) * p['rear']
            if p['up'] and k: f = f * (1 - p['up']) + (c + V((0, 16, -19, -30)[k], (0, -13, -13, -9)[k], z * (0, 20, 19, 13)[k])) * p['up']
            if lp: f = f * (1 - lp) + (V(p['x'] - 3 + (1.5 - k) * 5.2, p['y'] - 15.5 - 2.2 * math.sin(k * 2.1 + z), z * (1.4 + .8 * k))) * lp
            kn, f = ik(o, f, 17.5, 23.5, V(.25 * (1 - k * .5), 1, z * .5) * (1 - lp) + V(.9 * (1.5 - k) * .6, -.10, z * 1.0) * lp); s.group(1.0); s.cone(m('skin'), o, kn, 3.1, 2.4); s.group(.4); s.ell(m('joint'), kn, (2.9, 2.9, 2.9)); u = norm(f - kn); bend = norm(np.cross(np.cross(u, UP), u) + 1e-6); md = kn + (f - kn) * .5 + bend * 1.4; s.group(.7); s.cone(m('skin'), kn, md, 2.4, 1.9); s.cone(m('skin'), md, f, 1.8, .4)
            for q in range(5): t = .14 + q * .18; b_ = kn + (f - kn) * t; s.group(); s.cone(m('skin'), b_, b_ + norm(bend * (1 if q % 2 else -.5) + V(0, 0, z * .8)) * 3.6, .6, .15)
            if k == 0: s.segs.append((md, f))
    if anim != 'death' or i < 3:
        E = [P(15.0, 4.0, z * 2.3) for z in (-1, 1)]; lights(s, c, E, 2.4, wd=(1, 1), slit=1.0); lights(s, c, [P(13.6, 6.4, z * 4.6) for z in (-1, 1)], 1.6, wd=(1, 1), slit=1.0); lights(s, c, [P(14.6, 1.0, z * 4.8) for z in (-1, 1)], 1.4, wd=(1, 1), slit=1.0)
    s.pel = c; return s, m.l, (320, 230, 165, 180), 4

# ================================================================================================ THE GIANT MOTH
def moth(anim, i, n):
    """brown wings as wide as a door, a fur collar, green lamps"""
    s = Scene(1.15, 30, 8); m = Mats(K(wing=('#2c1a10', '#4e301c', '#77502f', '#a27a4c', '#cfae7c'), wing2=('#3a2616', '#644426', '#95703f', '#c0995e', '#e6ca94'), fur=('#4c3824', '#7c6040', '#b09064', '#d6ba8c', '#f4e2bc'), body=('#24160e', '#40281a', '#64422a', '#8c6442', '#b89068'), vein=('#1c100a', '#2e1c10', '#46301c', '#64482e', '#8a6a48'), spot=('#0c1c0c', '#1a3a18', '#2e6428', '#5a9c44', '#a6dc84'), cream=('#a08c5c', '#c8b47c', '#e8d8a4', '#f8eecc', '#ffffff'))); a = T_ * i / n; s.segs = []; f = math.cos(a); y = 48 - 3.0 * f; ln = 34
    if anim == 'walk': ln = 48
    if anim == 'shoot': f, y, ln = [np.interp(i, range(6), q) for q in ((1.0, 1.35, 1.45, 1.5, -1.25, -.6), (48, 52, 55, 56, 49, 50), (30, 14, 4, 0, 34, 34))]      # both wings far back, then one beat that empties them
    lie = 0.
    if anim == 'death': lie = ss((i - 2) / 2.6); f = float(np.interp(i, range(8), (1.2, -.7, 1.0, .5, .30, .42, .30, .28))); y = float(np.interp(i, range(8), (47, 42, 31, 17, 9.4, 11, 9.4, 9.4))); ln = float(np.interp(i, range(8), (20, 60, 24, 44, 20, 14, 18, 18))); rl = float(np.interp(i, range(8), (0, -10, 14, 22, 26, 22, 25, 25))); pv = V(0, y, 0) * s.S; R0 = rx(-rl); s.place(R0, pv - R0 @ pv)
    if anim == 'hurt': h = hk(i); tip(s, 30 * h, -4 * h, 0, (0, 48, 0)); f = float(np.interp(i, range(4), (1.45, .4, -.7, .3)))
    if anim == 'drained': tip(s, 12 + 5 * math.sin(a), 0, 2, (0, 48, 0)); f = 1.1 + .25 * math.sin(a)
    H = ry(20) @ rz(-ln + 34); B = ry(20) @ rz(-ln); c = V(0, y, 0); q = lambda x, yy, z: c + H @ V(x, yy, z); b = lambda x, yy, z: c + B @ V(x, yy, z); up = 26 * f; fl_ = (lambda v: floor(s, v, .9, .12)) if lie else (lambda v: v)
    for z in (1, -1):      # hind wing first, the big fore wing over it
        r = q(-2, 4, z * 4); w = lambda x, yy, k: fl_(q(x, yy, z * k)); lift = lambda k: (up * (1 - lie) - (13 if z > 0 else -4) * lie) * k; s.group(.6)
        A = [w(-2, 4, 4), w(-14, 2 + lift(.55), 24), w(-24, -8 + lift(.5), 25), w(-26, -20 + lift(.28), 17), w(-18, -22 + lift(.1), 8)]; [s.tri(m('wing2'), r, A[k], A[k + 1], .7) for k in range(1, 4)]; s.web(m('wing2'), r, A[2], A[3], -.12, .7, 6); g2 = s.g; e2 = (r + A[2] * 1.5 + A[3]) / 3.5
        s.group(.6); C = [w(5, 7, 4), w(8, 16 + lift(1.05), 32), w(0, 15 + lift(1.15), 44), w(-13, 4 + lift(.95), 38), w(-16, -2 + lift(.6), 24), w(-10, 0, 6)]; [s.tri(m('wing'), r, C[k], C[k + 1], .8) for k in range(5)]; s.web(m('wing'), r, C[2], C[3], -.10, .8, 6); s.web(m('wing'), r, C[3], C[4], .10, .8, 6); g1 = s.g; e1 = r * .36 + (C[1] + C[2] + C[3]) / 3 * .64
        def deco(P, N, e, R1, r0=r, L=np.linalg.norm(C[2] - r)): d = np.linalg.norm(P - e, axis=1); u = np.linalg.norm(P - r0, axis=1) / L; return np.where(d < R1 * .34, m('vein'), np.where(d < R1 * .72, m('spot'), np.where(d < R1, m('cream'), np.where((u > .80) & (u < .87), m('cream'), np.where(u > .93, m('vein'), 0)))))
        s.tex.append(((g1,), lambda P, N, e=e1: deco(P, N, e, 5.6))); s.tex.append(((g2,), lambda P, N, e=e2: (lambda d: np.where(d < 1.6, m('vein'), np.where(d < 3.8, m('cream'), 0)))(np.linalg.norm(P - e, axis=1)))); s.group(.3); s.finger(m('vein'), C[0], C[1], 1.5, .9, .05); s.finger(m('vein'), C[1], C[2], .9, .4, .05); s.finger(m('vein'), r, C[3], 1.0, .4, .04)
    s.group(1.4); [s.ell(m('body' if k % 2 else 'fur'), b(-6 - 5.2 * k, -3 - 1.2 * k - .2 * k * k, 0), (4.4, 7.0 - .85 * k, 6.8 - .85 * k), B) for k in range(6)]
    s.group(2.0); s.ell(m('fur'), b(0, 0, 0), (8.0, 8.4, 8.4), B); fg = s.g
    for k in range(18): th = T_ * k / 18; s.group(.3); o = b(4.4, 6.6 * math.cos(th), 6.8 * math.sin(th)); s.cone(m('fur'), o, o + B @ V(1.2, 4.6 * math.cos(th), 4.6 * math.sin(th)), 2.0, .4)
    HH = ry(22) @ rz(-10); hc = b(9.6, 3.4, 0); h = lambda x, yy, z: hc + HH @ V(x, yy, z); s.group(1.4); s.ell(m('body'), hc, (6.0, 6.2, 6.4), HH); s.group(.3); s.chain(m('vein'), [h(5, -3, 0), h(8, -6, 0), h(6.4, -8.6, 0), h(4.6, -7, 0)], [.9, .8, .7, .5])
    for z in (-1, 1):
        pts = [h(2.6, 5, z * 2.4), h(8, 11, z * 5.6), h(15, 14.5 + math.sin(a + z), z * 9)]; s.group(.3); s.chain(m('fur'), pts, [.9, .8, .5])
        for k in range(7): t = (k + 1.2) / 8; o = pts[0] + (pts[1] - pts[0]) * min(1, t * 2) if t < .5 else pts[1] + (pts[2] - pts[1]) * (t * 2 - 1); [(s.group(), s.cone(m('fur'), o, o + HH @ V(-.6, sg * 3.6 * (1.1 - t), z * 1.2), .55, .2)) for sg in (-1, 1)]
    for z in (-1, 1): [(s.group(.3), s.chain(m('body'), [b(4 - 4 * k, -6, z * 4), fl_(b(6 - 5 * k, -12, z * (7 + 6 * lie))), fl_(b(9 - 5 * k, -16 + 5 * lie, z * (6 + 11 * lie)))], [1.2, 1.0, .5])) for k in range(3)]
    if anim != 'death' or i < 3: lights(s, c, [h(4.2, 1.6, z * 4.6) for z in (-1, 1)], 3.3, ((40, 220, 60), (150, 255, 120), (240, 255, 220)), slit=1.1)
    s.pel = c; return s, m.l, (300, 260, 150, 200), 4

# ================================================================================================ THE FROG (whoever has been hexed)
def frog(anim, i, n):
    s = Scene(1.0, 34, 10); m = Mats(K(skin=('#164a16', '#25701e', '#3c9a2c', '#66c048', '#a8e47c'), dark=('#0f3812', '#1b5618', '#2c7a24', '#4a9c3a', '#7cc45c'), belly=('#8c9450', '#b4bc6c', '#dce094', '#f2f4c0', '#ffffff'), white=('#c8c8a8', '#e4e4cc', '#fafaec', '#ffffff', '#ffffff'), pup='#0c100a')); a = T_ * i / n; sn = math.sin(a); s.segs = []
    T4 = [K(y=7, l=16, st=0.), K(y=10, l=32, st=.9), K(y=11, l=8, st=.8), K(y=6.4, l=6, st=0.)]; p = T4[0] if anim == 'stand' else {k: seq([t[k] for t in T4], i % 4) for k in T4[0]}; y = p['y'] + (.4 * sn if anim == 'stand' else 0); T = rz(p['l']); c = V(0, y, 0); q = lambda x, yy, z: c + T @ V(x, yy, z)
    for z in (1, -1):
        h = q(-5, -1, z * 5); f = V(-5, .8, z * 9) * (1 - p['st']) + (h + V(-12, -5, z)) * p['st']; kn, f = ik(h, f, 8, 8, V(.7, .8, z * .5)); s.group(1.2); s.cone(m('skin'), h, kn, 4.2, 3.0); s.cone(m('dark'), kn, f, 2.8, 1.6); s.group(.3); s.cone(m('dark'), f, f + (V(6, 0, z) if p['st'] < .5 else V(-5, -2, 0)), 1.6, 1.2)
    s.group(2); s.ell(m('skin'), c, (10, 7, 8.4), T); s.ell(m('skin'), q(7, 2, 0), (6.4, 5.4, 7.6), T); bg = s.g; spots(s, bg, c, T, m('dark'), ((.8, 1), (.8, 2), (.8, 0)), 1.7); s.group(1); s.ell(m('belly'), q(5.4, -3.2, 0), (6.6 + .5 * sn, 4.6 + .6 * sn, 6.6), T)
    for z in (-1, 1):
        s.group(.6); s.ell(m('skin'), q(7, 7, z * 4.4), (3.6, 3.6, 3.4), T); s.group(.2); s.ell(m('white'), q(8.2, 7.4, z * 4.8), (2.9, 2.9, 2.9), T); e = q(8.2, 7.4, z * 4.8); g_ = norm(T @ V(.7, 0, -.7)); s.tex.append(((s.g,), lambda P, N, e=e, g_=g_: np.where(((P - e) / 2.9) @ g_ > .66, m('pup'), 0)))
        sh = q(5, -2, z * 6); s.group(.7); f = V(9, .8, z * 6) if p['st'] < .5 else sh + V(5, -5, z); s.cone(m('skin'), sh, f, 2.3, 1.4); s.cone(m('dark'), f, f + V(4, 0, z * .6), 1.4, .9)
    s.hd.append(lambda z: z.stroke([z.fr(q(8, 1.2, -7.4)), z.fr(q(12.4, .6, -4.4)), z.fr(q(13.6, .8, 0))], 1.0 * z.R, (14, 40, 14), [bg])); s.pel = c; return s, m.l, (90, 80, 42, 62), 4

# ================================================================================================ THE SWAMP WITCH
WSKIN = ('#3c5a30', '#5f8648', '#8db468', '#b4d48e', '#dcf0bc'); WROBE = ('#10071c', '#1e0d30', '#301748', '#472a66', '#6c4a8c'); WROBE2 = ('#0b0513', '#150a22', '#221034', '#351d4c', '#51346c'); WHAIR = ('#2a2c30', '#474a50', '#6c7078', '#979ca4', '#c8ccd2')
WR = K(y=0, x=0, lean=10, br=0, hf=(17, 9, 9), hn=(21, 9, -9), nod=0, mo=.1, eye=1., lag=3., op=0., pot=0, wand=0, caul=0., tilt=0., hu=0.)      # br = slope of the broom, hf / hn = hands seen from the hip
def witch(anim, i, n):
    """side-saddle is for ladies: she sits astride a crooked broom, hat bent by a hundred years of wind"""
    s = Scene(1.42, 34, 7); m = Mats(K(skin=WSKIN, sk_=WSKIN, robe=WROBE, robe2=WROBE2, hat=WROBE, band=('#4c1420', '#7c2430', '#ac3c40', '#d2685c', '#f0a890'), gold=('#5c3c10', '#94681c', '#c89a34', '#e8c864', '#fff0b4'), hair_=WHAIR, wood_=('#2c1a10', '#4e301c', '#77502f', '#a27a4c', '#cfae7c'), twig=('#3c2a14', '#644a22', '#947036', '#bc9a54', '#e0c684'), sock=('#1c0c10', '#341820', '#542834', '#7c4450', '#ac7480'), boot=INKY, iron=('#0c0c12', '#1a1a22', '#2c2c38', '#484858', '#74748a'), acid=('#2c7a10', '#4eb01c', '#84e034', '#b8ff6a', '#f0ffc8'), glass=('#4c2c7c', '#7a48b8', '#a878e4', '#d0acff', '#ffffff'), tooth='#e8dca8', wd=('#1c0c10', '#34181c', '#54282c', '#7a4040', '#a86c64')))
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); s.segs = []; p = dict(WR); p.update(y=2.2 * sn, lag=4 + 1.6 * cs); ST = ('pot', 'wand')
    if anim == 'walk': p.update(y=1.8 * sn, lean=24, br=-6, lag=13 + 2 * cs, nod=8, hf=(20, 6, 8), hn=(24, 6, -8))
    if anim == 'laugh': k = (0, .7, 1, .4, .9, .5, 1, .3)[int(i) % 8]; p.update(lean=2 - 7 * k, nod=12 + 12 * k, mo=.5 + .6 * k, hn=(17, 7 + 2 * k, -15), eye=1.25, y=1.5 * sn)
    if anim == 'talk': k = (0, .8, 1, .35, .9, .5, 1, .3)[int(i) % 8]; p.update(lean=14 + 3 * k, nod=2 + 3 * k, mo=.2 + .7 * k, hn=(30, 9 + 3 * k, -15), op=1., eye=1.1)
    if anim == 'throw':      # a bottle out of the sleeve, back over the shoulder, away
        T = [K(hn=(10, 6, -17), pot=1), K(hn=(-14, 14, -22), pot=1, nod=2, mo=.3), K(lean=0, hn=(-16, 28, -21), pot=1, nod=4, mo=.6), K(lean=-7, hn=(-18, 32, -20), pot=1, nod=6, mo=.9), K(lean=26, hn=(33, 12, -13), pot=0, op=1., nod=-2, mo=1., lag=10), K(lean=22, hn=(26, 1, -13), op=1., nod=0, mo=.6, lag=7), K()]; p = keys(p, T, (0, 1, 1.9, 4.1, 5, 6.4, 8), i, ST)
    if anim == 'dive': p.update(lean=46, br=-3 + sn, nod=26, lag=24 + 3 * cs, hf=(27, -4, 7), hn=(30, -4, -7), mo=.9 + .2 * sn, eye=1.5, y=1.2 * sn, hu=1.)
    if anim == 'pour':      # 0-1 reaches behind her, 2-3 there it is, 4-7 tips it out
        T = [K(lean=-4, hf=(-13, 8, 13), hn=(-11, 8, -13), nod=-4), K(lean=2, hf=(13, 6, 16), hn=(13, 6, -16), caul=1., nod=2, mo=.7), K(lean=4, hf=(22, 7, 15), hn=(22, 7, -15), caul=1., tilt=20, nod=-4, mo=.9), K(lean=10, hf=(26, 7, 15), hn=(26, 7, -15), caul=1., tilt=104, nod=-8, mo=1., eye=1.4)]; j = i if i < 4 else 4 + (i - 4) * .001; p = keys(p, T, (0, 1.4, 3, 4), j, ()); p['y'] = 1.3 * sn; p['caul'] = float(i >= 1)
    if anim == 'cast': u = ss(i / 3); q = math.sin(T_ * (i - 4) / 4) if i >= 4 else 0; p.update(lean=10 - 14 * u, hn=(21 + 9 * u + 2 * q, 9 + 4 * u + 1.6 * q, -9 - 7 * u), wand=int(i >= 1), nod=8 * u, mo=.1 + .8 * u, eye=1 + .7 * u, lag=3 + 4 * u)
    fall = 0; lie = 0.
    if anim == 'death':      # the broom is gone from under her; she drops, turning over backwards, loses the hat, and lies where she landed
        fall = float(np.interp(i, range(12), (0, .03, .10, .26, .48, .72, .94, 1.04, .97, 1, 1, 1))); lie = ss((i - 2.5) / 3.5); arm = ss((i - 6) / 3); tip(s, 90 * fall, 6 * fall, float(np.interp(i, range(12), (0, 2, 0, -8, -20, -33, -42.5, -40.5, -42.5, -42.5, -42.5, -42.5))), (0, 40, 0))
        L_ = lambda A, B: tuple(x + (y_ - x) * arm for x, y_ in zip(A, B)); p.update(y=0, lean=(6 - 10 * fall), hf=L_((15, 22 - 4 * lie, 19), (5, 9, 13)), hn=L_((13, 26 - 6 * lie, -21), (-5.5, 11, -25)), op=1., nod=14 - 10 * fall, mo=1. - .7 * arm, eye=max(0, 1 - i * .16), lag=-2 * (1 - lie), hu=0.)
    hip = V(p['x'], 40 + p['y'], 0); Rb = rz(p['br']); T = rz(-p['lean']); tl = lambda x, y, z: hip + T @ V(x, y, z); bl = lambda x, y, z: hip + Rb @ V(x, y - 4.6, z); lag = p['lag']
    # ---- the broom
    if not (anim == 'death' and i > 2):
        s.group(.7); s.chain(m('wood_'), [bl(-30, 1.4, 0), bl(-14, -.6, 0), bl(6, .6, 0), bl(26, -.4, 0), bl(47, 3.4, 0)], [2.3, 2.3, 2.1, 2.0, 1.7]); s.group(.5); s.ell(m('band'), bl(-31, 1.4, 0), (3.6, 5.0, 5.0), Rb)
        for k in range(24): t = k * 2.399; r = math.sqrt((k + .5) / 24); o = bl(-32, 1.4 + 3.4 * r * math.cos(t), 3.4 * r * math.sin(t)); L = 25 + 5 * math.sin(k * 3.1); e = bl(-32 - L, 1.4 + 9.0 * r * math.cos(t) + 1.2 * math.sin(a + k), 9.0 * r * math.sin(t)); s.group(.25); s.chain(m('twig'), [o, (o + e) / 2 + (o - bl(-32, 1.4, 0)) * .8, e], [1.7, 1.6, .5])
    # ---- legs: a boot on each side, robe hitched to the shin
    for z in (1, -1):
        h = tl(1, 0, z * 5); ft = hip + V(4 - (16 * p['hu']) - lag * .35, -25 + 7 * p['hu'] + 1.2 * math.sin(a + z), z * 6.4); ft = ft * (1 - lie) + (hip + V(-4.5 + 1.5 * (z > 0), -28 + 2 * (z > 0), z * 8.5)) * lie; kn, ft = ik(h, ft, 14.5, 15, V(1, .35, z * (.25 + .5 * lie))); s.group(1.3); s.cone(m('robe2'), h, kn, 6.2, 5.6); s.cone(m('robe2'), kn, kn + (ft - kn) * (.42 + .2 * lie), 5.6, 6.0); s.group(.5); s.cone(m('sock'), kn, ft, 2.5, 2.2); g_ = s.g; s.tex.append(((g_,), lambda P, N, kn=kn, d=norm(ft - kn): np.where(np.mod((P - kn) @ d, 4.4) < 2.2, m('gold'), 0)))
        s.group(.7); s.cone(m('boot'), ft + V(0, 3.4, 0), ft, 3.2, 3.0); s.cone(m('boot'), ft + V(1, -1.2, 0), ft + V(9.4, -2.2, 0), 2.9, 1.6); s.cone(m('boot'), ft + V(9.4, -2.2, 0), ft + V(13.2, 1.6, 0), 1.5, .5); s.group(.2); s.box(m('gold'), ft + V(3.6, .8, 0), (1.2, 1.4, 2.8), np.eye(3), .3)
    # ---- robe
    s.group(2.2); s.ell(m('robe'), tl(0, 1, 0), (9.6, 8.0, 10.0), T); s.ell(m('robe'), tl(.6, 10, 0), (7.8, 9.0, 8.8), T); s.ell(m('robe'), tl(1.0, 18, 0), (7.8, 6.6, 10.4), T); s.group(.6); s.ell(m('band'), tl(.4, 5.6, 0), (9.2, 2.0, 10.0), T); s.group(.2); s.box(m('gold'), tl(9.0, 5.4, 0), (1.0, 2.2, 2.4), T, .5)
    G = []; nq = 13
    for r in range(6):
        u = r / 5; row = []
        for q in range(nq + 1): an = math.radians(np.interp(q / nq, (0, 1), (78, 282))); R_ = 9.4 + 9.0 * u; rag = (2.4 * math.sin(q * 2.3) + 1.6 * math.sin(q * 4.1)) if r == 5 else 0; o = tl(-1, 3 - 4 * u, 0); qv = o + V(R_ * math.cos(an) - (12 + lag * 1.15) * u ** 1.3 + rag, -15 * u * (1 - .55 * p['hu']) + 1.8 * math.sin(a + q * .8 + u * 3) * u + rag * .5, R_ * .92 * math.sin(an)); row.append(qv if not lie else floor(s, qv * (1 - lie) + (o + V(R_ * .55 * math.cos(an), -21 * u + rag, R_ * 1.15 * math.sin(an))) * lie, .8 + .25 * (r % 2), .25))
        G.append(row)
    s.group(1.0); [s.quad(m('robe'), G[r][q], G[r][q + 1], G[r + 1][q + 1], G[r + 1][q], .9) for r in range(5) for q in range(nq)]; gc = s.g; [s.tri(m('robe'), G[5][q], G[5][q + 1], floor(s, (G[5][q] + G[5][q + 1]) / 2 + V((-4 - lag * .25) * (1 - lie), -3 - 2 * math.sin(q * 1.9) - 2 * lie, 0), .9), .8) for q in range(nq)]
    C = [[tl(9.0 * math.cos(t) * (.7 + .5 * u), 21 - 9 * u + (1.4 * math.sin(k * 2.6) if u else 0), 11.6 * math.sin(t) * (.7 + .42 * u)) + V(-lag * .25 * u, 0, 0) for k, t in enumerate(np.linspace(0, T_, 17))] for u in (0, .5, 1)]; s.group(.8); [s.quad(m('robe2'), C[r][k], C[r][k + 1], C[r + 1][k + 1], C[r + 1][k], .8) for r in range(2) for k in range(16)]
    # ---- head
    HR = ry(20 + 12 * lie) @ rz(p['nod'] - p['lean'] * .35); c = tl(4.0, 36.0, 0); hl = lambda x, y, z: c + HR @ V(x, y, z); mo = p['mo']; s.group(1.2); s.cone(m('skin'), tl(1, 20, 0), hl(-1, -6, 0), 3.4, 3.2); s.group(2.0); s.ell(m('skin'), c, (9.6, 10.2, 9.4), HR); s.ell(m('skin'), hl(4.4, -4.0, 0), (6.0, 5.4, 6.6), HR); hg = s.g; s.group(1.0); s.chain(m('skin'), [hl(5.6, -7.6 - 1.6 * mo, 0), hl(9.4, -10.8 - 2.6 * mo, 0), hl(13.4, -10.4 - 2.8 * mo, 0)], [4.4, 3.2, 1.6]); jg = s.g
    s.group(.8); s.chain(m('skin'), [hl(8.4, 2.6, 0), hl(14.0, 1.4, 0), hl(18.4, -2.6, 0), hl(19.0, -5.4, 0)], [2.0, 2.4, 1.9, 1.0]); s.group(.2); s.ell(m('skin'), hl(15.6, 1.9, -1.9), (1.2, 1.2, 1.0)); s.group(.2); s.ell(m('skin'), hl(11.2, -11.6 - 2.6 * mo, -1.6), (1.1, 1.0, 1.0))
    for z in (-1, 1): s.group(.7); s.chain(m('skin'), [hl(8.6, 5.2, z * 1.4), hl(9.6, 6.4, z * 5.0), hl(6.4, 4.8, z * 8.4)], [1.6, 2.0, 1.0]); s.group(.5); s.tri(m('skin'), hl(-.5, 2.4, z * 8.8), hl(-1.4, -3.2, z * 8.4), hl(-9.0, 4.6, z * 14.5), 1.0)
    s.group(.2); s.ell(m('boot'), hl(9.2, -6.6 - .8 * mo, 0), (3.0, .5 + 2.7 * mo, 4.4), HR); s.group(.1); [s.box(m('tooth'), hl(11.2, -5.6 + y_, z_), (.5, 1.1, .8), HR, .2) for y_, z_ in ((0, -1.8), (0, 1.6), (-1.0 - 3.2 * mo, .2))] if mo > .25 else None
    gr = norm(V(-lag * .06 - .1, -1, 0)) if not fall else norm(s.GR.T @ V(-.35 - .5 * lie, -1 + .9 * lie, 0)); s.group(.6)
    for q, (az, L) in enumerate(((62, 21), (-62, 21), (84, 26), (-84, 26), (108, 29), (-108, 29), (134, 30), (-134, 30), (158, 31), (-158, 31), (180, 32))): t = math.radians(az); o = hl(-1 + 8.6 * math.cos(t), 3.6, 9.4 * math.sin(t)); strand(s, m('hair_'), o, HR @ V(.3 * math.cos(t) - .1, -.9, .32 * math.sin(t)), L, gr * .9, 2.5, 6, 1.6, a + q, .3) if lie < .5 else s.chain(m('hair_'), [floor(s, o + HR @ V(-6 * v, (9 + 13 * abs(math.cos(t * .5))) * v ** 1.2 * (.5 + .5 * abs(math.sin(q * 1.7))) + 2 * v, math.sin(t) * 13 * v + 2.4 * math.sin(v * 5 + q) * v), .9) for v in np.linspace(0, 1, 6)], [2.5, 2.5, 2.3, 1.9, 1.3, .4])
    # ---- the hat
    hb = hl(-1.2, 7.4, 0); HT = HR @ rz(9)
    if lie: hu_ = ss((i - 3) / 4); hb = hb * (1 - hu_) + world(s, -44, 8.6 + 26 * math.sin(math.pi * hu_), 9) * hu_; HT = (lambda q: q[0] @ q[2])(np.linalg.svd(HT * (1 - hu_) + s.GR.T @ rz(74) @ ry(-24) * hu_))
    ht = lambda x, y, z: hb + HT @ V(x, y, z); s.group(.8); nk = 20; ring = [ht(19.4 * math.cos(t), 1.6 * math.sin(2 * t + 1) - 1.2 * math.cos(t), 18.4 * math.sin(t)) for t in np.linspace(0, T_, nk + 1)]; inn = [ht(9 * math.cos(t), 1.4, 9 * math.sin(t)) for t in np.linspace(0, T_, nk + 1)]; [s.quad(m('hat'), ring[k], ring[k + 1], inn[k + 1], inn[k], 1.1) for k in range(nk)]
    s.group(1.6); s.chain(m('hat'), [ht(0, 1.6, 0), ht(-1.0, 9.5, 0), ht(-4.4, 18, 0), ht(-11.6 - lag * .15, 25, 0), ht(-20 - lag * .3, 25.4 + 1.4 * sn, 0), ht(-26 - lag * .4, 20 + 2 * sn, 0)], [10.2, 8.2, 5.9, 4.0, 2.4, .6]); s.group(.5); s.ell(m('band'), ht(-.2, 3.6, 0), (10.6, 1.9, 10.6), HT); s.group(.2); s.box(m('gold'), ht(10.0, 3.6, -1.6), (.9, 2.6, 2.6), HT, .4)
    if p['eye'] > .1: lights(s, c, [hl(9.6, 2.2, z * 4.3) for z in (-1, 1)], 2.8, ((255, 24, 24), (255, 110, 70), (255, 236, 210)), k=min(1.7, p['eye']), slit=1.45)
    # ---- arms: wide sleeves, long green fingers
    Hn = {}
    for z, h in ((1, p['hf']), (-1, p['hn'])):
        sh = tl(1, 18.6, z * 9.4); h = hip + V(*h); el, h = ik(sh, h, 14.6, 15.4, T @ V(-.5, -.8, z * .6)); u = norm(h - el); s.group(1.3); s.cone(m('robe'), sh, el, 4.6, 5.0); s.cone(m('robe'), el, h - u * 3.4, 4.8, 6.4); s.group(.4); dn = norm(V(-.25, -1, 0)); s.quad(m('robe2'), el + u * 2, h - u * 3, h - u * 1.5 + dn * 11 + V(-lag * .2, 0, 0), el + u * 4 + dn * 6, 1.4); s.group(.5); s.cone(m('skin'), h - u * 5, h, 2.0, 1.8)
        grip = z == 1 and not p['caul'] or z == -1 and not (p['op'] or p['pot'] or p['wand'] or p['caul']) and anim not in ('laugh',)
        Hn[z] = hand(s, m('skin'), h, u, V(.3, -.9, 0) if not p['caul'] else V(.2, 0, -z), .95 if grip or p['wand'] else .55 if p['pot'] or p['caul'] else .22, .72, .55, z, 1.3, m('boot'))
    if p['pot']: o = Hn[-1] + V(1.5, 3, 0); s.group(.6); s.ell(m('glass'), o, (4.8, 4.8, 4.8)); s.cone(m('glass'), o + UP * 4, o + UP * 8, 1.8, 1.7); s.group(.2); s.cone(m('wood_'), o + UP * 8, o + UP * 10, 1.7, 1.5)
    if p['wand']: o = Hn[-1]; d = norm(V(.62, .78, -.1)); s.group(.4); s.cone(m('wd'), o - d * 5, o + d * 17, 1.5, .8); s.wtip = o + d * 18; st = ss((i - 1) / 3); s.over.append(disc([(9.5 * st * 1.42, (190, 90, 255, 70)), (6 * st * 1.42, (210, 130, 255, 130)), (3 * st * 1.42, (250, 230, 255, 255))], s.wtip))
    if p['caul']:
        o = (Hn[1] + Hn[-1]) / 2 + V(1, -3, 0); R = rz(-p['tilt']); k = lambda x, y, z: o + R @ V(x, y, z); s.group(1.6); s.ell(m('iron'), k(0, -1, 0), (13.4, 11.6, 13.4), R); s.group(.8); s.ring(m('iron'), k(0, 8.2, 0), R @ UP, 11.4, 2.0); s.group(.4); s.ell(m('acid'), k(0, 8.4, 0), (9.8, 1.6, 9.8), R); [(s.group(.5), s.cone(m('iron'), k(7 * math.cos(t), -10, 7 * math.sin(t)), k(8 * math.cos(t), -15, 8 * math.sin(t)), 1.9, 1.3)) for t in (0, 2.1, 4.2)]; s.lip = k(11, 9, 0)
        if p['tilt'] > 60: w = [k(9, 9.4, 0), k(12, 12, 0), k(12, 12, 0) + V(2, -6, 0)]; s.group(.4); s.chain(m('acid'), w, [4.6, 4.2, 3.6]); s.lip = w[2]      # (the rest of the stream is drawn by the game, down to where the acid really lands)
    s.pel = hip; return s, m.l, (440, 440, 215, 290), 3
NEW = dict(octopus=octopus, toad=toad, gspider=gspider, moth=moth, frog=frog, witch=witch)
BODY = dict(octopus=[44, 92], toad=[52, 46], gspider=[62, 48], moth=[48, 84], frog=[24, 22], witch=[56, 126])
ANCHOR = {k: f(('stand'), 0, 8)[2][2:] for k, f in NEW.items()}
ROWS = dict(octopus=(1.0, [['stand', 8, 9, True], ['walk', 8, 11, True], ['shoot', 6, 9, False], ['death', 8, 10, False], ['drained', 4, 8, True]]), toad=(1.0, [['stand', 6, 6, True], ['jump', 8, 10, False], ['throw', 5, 8, False], ['swing', 6, 10, False], ['death', 8, 10, False], ['drained', 4, 8, True]]),
    gspider=(1.1, [['stand', 6, 7, True], ['walk', 8, 18, True], ['pounce', 5, 8, False], ['shoot', 6, 10, False], ['death', 8, 10, False], ['drained', 4, 8, True]]), moth=(1.0, [['stand', 6, 12, True], ['walk', 6, 14, True], ['shoot', 6, 9, False], ['death', 8, 10, False], ['drained', 4, 8, True]]), frog=(.6, [['stand', 4, 5, True], ['hop', 4, 9, True]]),
    witch=(1.4, [['stand', 8, 8, True], ['walk', 8, 10, True], ['laugh', 8, 10, True], ['talk', 8, 10, True], ['throw', 9, 12, False], ['dive', 6, 12, True], ['pour', 8, 8, False], ['cast', 8, 9, False], ['death', 12, 12, False]]))
