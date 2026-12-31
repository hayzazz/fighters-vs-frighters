"""The cast members that are not humanoid: dog, bat, mutant, dragon boss. Each function returns (scene, materials, (W, H, ax, ay), supersampling)."""
import math
import numpy as np
from core import *
import hdface
from cast import Mats, Body, disc
_Scene = Scene; TIP_ = None
class Scene(_Scene):
    """a scene that can be tipped over as a whole: TIP_ = (degrees backwards, pivot, offset), used for the death falls"""
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        if TIP_: d, pv, of = TIP_; R = rz(d); pv = V(*pv) * s.S; s.place(R, pv - R @ pv + V(*of))
UP = V(0, 1, 0)
def K_(a, i):      # key list at a fractional frame
    k = int(i); return a[-1] if k >= len(a) - 1 else (lambda t: tuple(x + (y - x) * t for x, y in zip(a[k], a[k + 1])) if isinstance(a[k], tuple) else a[k] + (a[k + 1] - a[k]) * t)(i - k)

def _eye(sc, groups, at, w, h, col, rim=(24, 16, 22), dot=1, lid=None):
    def f(img, mat, grp, dep, fr, ink):
        x, y, _ = fr(at); x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
        ins = lambda i, j: ((i + .5 - w / 2) / (w / 2)) ** 2 + ((j + .5 - h / 2) / (h / 2)) ** 2 <= 1.08
        for j in range(h):
            for i in range(w):
                Y, X = y0 + j, x0 + i
                if not ins(i, j) or not (0 <= Y < img.shape[0] and 0 <= X < img.shape[1]) or grp[Y, X] not in groups: continue
                r = not (ins(i - 1, j) and ins(i + 1, j) and ins(i, j - 1) and ins(i, j + 1)); c = rim if r else col
                if abs(i - (w - 1) / 2) < dot * .6 and abs(j - (h - 1) / 2) < dot * .9: c = (255, 255, 255)
                img[Y, X, :3] = c
        if lid:
            for i in range(-1, w + 1):
                Y = y0 - 2 + int(round(lid[1] * i / w)); X = x0 + i
                for q in range(lid[2]):
                    if 0 <= Y + q < img.shape[0] and 0 <= X < img.shape[1] and grp[Y + q, X] in groups: img[Y + q, X, :3] = lid[0]
    sc.decals.append(f)
    if w <= 4 and not lid: sc.px.append(f)      # tiny eyes are placed pixel by pixel
    else: sc.hd.append(hdface.beast_eye(groups, at, w, h, col, rim, dot, lid))

def dog(anim, i, n):
    s = Scene(.66, 30, 9); m = Mats(dict(skin='#c98f4a', belly='#ecd2a0', ear='#8f5a2c', nose='#2a1c20', gum='#8a3a40', collar='#c0392b')); a = 2 * math.pi * i / n; bite = anim == 'bite'
    if bite: st, nk, mo, up = seq([.2, .8, 1, .4], i), seq([0, 8, 12, 4], i), seq([.5, 1, .15, .1], i), seq([0, 5, 4, 1], i); b = 4 + up; pit = seq([-6, 14, 6, 0], i)
    else: st = math.sin(a); b = 3 + 2.6 * abs(math.cos(a)); nk = 2 * math.sin(a + .6); mo = .3; pit = 9 * math.sin(a + .5)
    calm = anim in ('stand', 'walk')
    if calm: st = math.sin(a); b = 1.6 + (.5 * math.sin(a) if anim == 'stand' else .8 * abs(math.cos(a))); nk = .8 * math.sin(a + 1); mo = .25 + .15 * math.sin(a); pit = 3 + (1.2 * math.sin(a * 2) if anim == 'walk' else 0)
    R = rz(pit); c = V(0, 22 + b, 0); P = lambda x, y, z: c + R @ V(x, y, z)
    # legs: gallop, front pair and hind pair opposite, slight left/right offset
    for x, front in ((13, 1), (-13, 0)):
        for z in (-1, 1):
            ph = a + (0 if front else math.pi * .9) + (.5 if z > 0 else 0); hip = P(x, -3, z * 5)
            if bite: ft = hip + (V(13, -9, 0) if front else V(-12, -17 - up, 0)) * (.6 + .4 * st) + V(0, -6 * (1 - st), 0)
            elif anim == 'stand': ft = V(hip[0] + (1 if front else -3) + z * .8, 1.5, hip[2])
            elif calm: ph = a + (0 if front else math.pi / 2) + (0 if z > 0 else math.pi); ft = V(hip[0] + 8 * math.cos(ph), 1.5 + max(0, 5 * math.sin(ph)), hip[2])
            else: ft = V(hip[0] + 15 * math.cos(ph), max(1.5, 1.5 + 9 * math.sin(ph)), hip[2])
            ft[1] = max(ft[1], 1.5); k, ft = ik(hip, ft, 11, 11, V(-1 if front else 1, 0, 0) if not front else V(-.6, .3, 0)); s.group(1.2); s.cone(m('skin'), hip, k, 4.2 if front else 5.4, 2.8); s.cone(m('skin'), k, ft, 2.6, 2.0); s.ell(m('belly'), ft + V(1.5, .3, 0), (3.4, 2.0, 2.4))
    s.group(3); s.cone(m('skin'), P(-12, 1, 0), P(13, 2, 0), 7.6, 8.8); s.ell(m('belly'), P(5, -4.6, 0), (12, 5, 6), R); s.cone(m('skin'), P(14, 4, 0), P(22 + nk * .4, 14, 0), 6.8, 5.4)
    s.group(); d = norm(P(22 + nk * .4, 14, 0) - P(14, 4, 0)); s.ring(m('collar'), P(19 + nk * .3, 10.4, 0), d, 7.4, 1.8); s.group(); s.ell(m('gold'), P(23 + nk * .3, 4.6, -2), (1.7, 1.9, 1.7))
    s.group(1.4); w = 3 * math.sin(a * 2 + 1) * (2 if calm else 1); s.chain(m('skin'), [P(-18, 5, 0), P(-26, 11, w * .5), P(-31, 20, w)], [3.2, 2.6, 2.0]); s.cone(m('belly'), P(-31, 20, w), P(-32, 25, w * 1.2), 2.2, .6)
    H = ry(16) @ rz(pit * .3 - (0 if not bite else 6)); h = P(25 + nk, 20, 0); q = lambda x, y, z: h + H @ V(x, y, z); s.group(2); s.ell(m('skin'), h, (9.4, 8.8, 8.4), H); s.cone(m('skin'), q(6, -2, 0), q(15.5, -3, 0), 5.0, 3.4); hg = s.g; s.cone(m('belly'), q(11, -4.6, 0), q(15.6, -4.4, 0), 2.8, 2.4)
    s.group(); s.ell(m('nose'), q(18.6, -1.4, 0), (1.9, 1.7, 2.1), H); J = rz(-6 - 30 * mo); j = lambda x, y: q(*(V(5, -6, 0) + J @ V(x, y, 0))); s.group(); s.cone(m('gum'), j(2, .8), j(9, .8), 2.4, 1.6); s.group(); s.cone(m('belly'), j(0, -1), j(9.6, -.8), 2.8, 1.9)
    s.group()
    for z in (-1, 1): s.cone(m('white'), q(15, -5.6, z * 2), q(15.2, -9.0, z * 2), 1.0, .3)
    fl = -3 if not bite else -7
    if calm: fl = 1
    for z in (-1, 1): s.group(.8); s.cone(m('ear'), q(-2, 6, z * 5.4), q(-5 + fl * .6, 16, z * 9), 4.0, .7)
    for z, w_ in ((-4.6, 3), (4.4, 3)): _eye(s, [hg], q(6.6, 2.6, z), w_, 4, (58, 34, 22), rim=(44, 24, 20), dot=.6)
    return s, m.l, (150, 110, 70, 86), 4

def wolf(anim, i, n, dire=0):
    """one of Jaggy's pack: the dog's gait, but a wolf, dull brown like Jaggy himself once he has changed: longer legs and muzzle, a thick ruff, pricked ears, a pale face and a heavy brush of a tail carried low. dire = the black direwolves of his other look: bigger, shaggier, blue eyes"""
    s = Scene(.98 if dire else .82, 30, 9); m = Mats(dict(skin=('#08080c', '#15151d', '#24242f', '#383845', '#545464'), belly=('#15151c', '#262630', '#3a3a46', '#525260', '#727280'), ear='#16161e', dark=('#050508', '#0c0c12', '#16161e', '#262631', '#3c3c4a'), nose='#050507', gum='#8a3a40') if dire else dict(skin='#7d6350', belly='#c4ac90', ear='#54412f', dark='#574433', nose='#1c1a22', gum='#8a3a40')); a = 2 * math.pi * i / n; bite = anim == 'bite'
    if bite: st, nk, mo, up = seq([.2, .8, 1, .4], i), seq([0, 8, 12, 4], i), seq([.5, 1, .15, .1], i), seq([0, 5, 4, 1], i); b = 4 + up; pit = seq([-6, 14, 6, 0], i)
    else: st = math.sin(a); b = 3 + 2.6 * abs(math.cos(a)); nk = 2 * math.sin(a + .6); mo = .3; pit = 9 * math.sin(a + .5)
    calm = anim in ('stand', 'walk')
    if calm: st = math.sin(a); b = 1.6 + (.5 * math.sin(a) if anim == 'stand' else .8 * abs(math.cos(a))); nk = .8 * math.sin(a + 1); mo = .25 + .15 * math.sin(a); pit = 3 + (1.2 * math.sin(a * 2) if anim == 'walk' else 0)
    R = rz(pit); c = V(0, 22 + b, 0); P = lambda x, y, z: c + R @ V(x, y, z)
    # legs: gallop, front pair and hind pair opposite, slight left/right offset
    for x, front in ((13, 1), (-13, 0)):
        for z in (-1, 1):
            ph = a + (0 if front else math.pi * .9) + (.5 if z > 0 else 0); hip = P(x, -3, z * 5)
            if bite: ft = hip + (V(13, -9, 0) if front else V(-12, -17 - up, 0)) * (.6 + .4 * st) + V(0, -6 * (1 - st), 0)
            elif anim == 'stand': ft = V(hip[0] + (1 if front else -3) + z * .8, 1.5, hip[2])
            elif calm: ph = a + (0 if front else math.pi / 2) + (0 if z > 0 else math.pi); ft = V(hip[0] + 8 * math.cos(ph), 1.5 + max(0, 5 * math.sin(ph)), hip[2])
            else: ft = V(hip[0] + 15 * math.cos(ph), max(1.5, 1.5 + 9 * math.sin(ph)), hip[2])
            ft[1] = max(ft[1], 1.5); k, ft = ik(hip, ft, 11, 11, V(-1 if front else 1, 0, 0) if not front else V(-.6, .3, 0)); s.group(1.2); s.cone(m('skin'), hip, k, 4.2 if front else 5.4, 2.8); s.cone(m('skin'), k, ft, 2.6, 2.0); s.ell(m('belly'), ft + V(1.5, .3, 0), (3.4, 2.0, 2.4))
    s.group(3); s.cone(m('skin'), P(-13, 1, 0), P(13, 2, 0), 6.8, 8.6); s.cone(m('dark'), P(-12, 5.4, 0), P(12, 7.2, 0), 4.0, 4.8); s.ell(m('belly'), P(5, -4.6, 0), (12, 5, 6), R); s.cone(m('skin'), P(14, 3, 0), P(24 + nk * .4, 11.5, 0), 7.4, 6.0)
    for q in range(7): t = (q - 3) * .62; s.group(1.2); o = P(15 + nk * .2, 6 + 6.4 * math.cos(t), 7.6 * math.sin(t)); s.cone(m('skin' if q % 2 else 'dark'), o, o + R @ V(-8.5, -3.5 + 4 * math.cos(t), 4 * math.sin(t)), 4.6, .6)      # the ruff
    if dire:      # a mane down to his chest
        for q in range(9): t = (q - 4) * .5; s.group(1.2); o = P(19 + nk * .3, 5 + 8.4 * math.cos(t), 8.8 * math.sin(t)); s.cone(m('dark' if q % 2 else 'skin'), o, o + R @ V(-10, -5 + 6 * math.cos(t), 6 * math.sin(t)), 5.0, .5)
    s.group(1); s.ell(m('belly'), P(17 + nk * .3, 1.5, 0), (5, 7, 5.6), R)
    s.group(2); w = 2.4 * math.sin(a * 2 + 1) * (1.4 if calm else 1); up_ = 0 if calm else 9; s.chain(m('skin'), [P(-17, 4, 0), P(-25, 1 + up_ * .6, w * .5), P(-32, -4 + up_, w)], [3.6, 5.6, 5.4]); s.cone(m('dark'), P(-32, -4 + up_, w), P(-41, -9 + up_ * 1.2, w * 1.2), 5.2, .5)
    H = ry(16) @ rz(pit * .3 - (0 if not bite else 6)); h = P(28 + nk, 16.5, 0); q = lambda x, y, z: h + H @ V(x, y, z); s.group(2); s.ell(m('skin'), h, (9.4, 8.8, 8.4), H); s.cone(m('skin'), q(6, -2, 0), q(18.5, -3.4, 0), 4.8, 2.9); hg = s.g; s.cone(m('belly'), q(9, -4.8, 0), q(18.4, -4.6, 0), 2.8, 2.1); s.group(1); s.ell(m('belly'), q(1, -5, -6.4), (4.6, 4.2, 2.6), H); s.ell(m('belly'), q(1, -5, 6.4), (4.6, 4.2, 2.6), H)
    s.group(); s.ell(m('nose'), q(21.4, -2.0, 0), (1.9, 1.7, 2.0), H); J = rz(-6 - 30 * mo); j = lambda x, y: q(*(V(5, -6, 0) + J @ V(x, y, 0))); s.group(); s.cone(m('gum'), j(2, .8), j(11.5, .8), 2.3, 1.5); s.group(); s.cone(m('belly'), j(0, -1), j(12, -.8), 2.7, 1.7)
    s.group()
    for z in (-1, 1): s.cone(m('white'), q(17.6, -5.8, z * 1.9), q(17.8, -9.8, z * 1.9), 1.1, .3)
    fl = -3 if not bite else -7
    if calm: fl = 1
    for z in (-1, 1): s.group(.8); s.cone(m('ear'), q(-2.5, 5.5, z * 5.0), q(-4.5 + fl * .7, 14.4, z * 7.0), 4.6, .5)
    for z, w_ in ((-4.6, 3), (4.4, 3)): _eye(s, [hg], q(6.6, 2.4, z), 4, 4, (90, 200, 255) if dire else (255, 206, 60), rim=(24, 20, 28), dot=0)
    return s, m.l, (230, 160, 111, 126) if dire else (190, 130, 92, 104), 4

def wolf_v(anim, i, n): return wolf(anim, i, n, 1)
def babydrake(anim, i, n):
    """a dragon no bigger than a cat: round belly, a head too large for it, stubby horns and hard-working little wings. 'spit': he rears back, then throws his head forward with his mouth open"""
    s = Scene(.62, 30, 8); m = Mats(dict(skin='#d8322c', belly='#ffd28a', dark='#9c1c26', horn='#f2e2bc', gum='#5c1020', wing=('#5a0e1c', '#8c1a24', '#c4342c', '#e8603a', '#ff9a58'), white='#ffffff')); a = 2 * math.pi * i / n; sp = anim == 'spit'
    if sp: fl, hx, hy, mo, tilt = seq([.9, -.4, -.9, -.2, .5], i), seq([-4, 6, 6, 3, 0], i), seq([3, -2, -2, 0, 0], i), seq([.2, 1, 1, .6, .15], i), seq([16, -10, -10, -4, 0], i)
    else: fl, hx, hy, mo, tilt = math.sin(a), 0, .8 * math.sin(a + 1), .12, 2 * math.sin(a)
    b = -2.2 * (fl if not sp else 0); Q = rz(14); c = V(-3, b, 0); P = lambda x, y, z: c + Q @ V(x, y, z)
    for z in (-1, 1): s.group(1); s.ell(m('skin'), P(-5, -9, z * 5), (4.6, 5.2, 3.6), Q); s.cone(m('skin'), P(-4, -11, z * 5), P(1, -16, z * 5.4), 2.6, 1.9); s.ell(m('horn'), P(2.6, -16.4, z * 5.4), (2.4, 1.3, 1.9), Q); s.group(1); s.cone(m('skin'), P(6, -3, z * 6), P(11, -8, z * 6.4), 2.1, 1.5)
    t = [P(-9, -4, 0), P(-19, -10, 1.5 * math.sin(a)), P(-27, -6 + 2 * math.sin(a + 1), 3 * math.sin(a)), P(-33, 2 + 3 * math.sin(a + .6), 4 * math.sin(a))]; s.group(2); s.chain(m('skin'), t, [5.6, 3.8, 2.6, 1.5]); d = norm(t[3] - t[2]); s.group(.6); s.cone(m('dark'), t[3] - d * 1, t[3] + d * 8, 4.2, .3)
    s.group(3); s.ell(m('skin'), P(0, -2, 0), (10, 9.6, 8.4), Q); s.ell(m('belly'), P(4.6, -4.4, 0), (6.8, 8.2, 6.6), Q)
    for q in range(3): s.group(); s.cone(m('dark'), P(-8 + q * 5.6, 6.4 + q * 1.1, 0), P(-11 + q * 5.6, 11.4 + q * 1.1, 0), 2.1, .3)
    h = P(9 + hx, 12 + hy, 0); H = ry(14) @ rz(tilt); q_ = lambda x, y, z: h + H @ V(x, y, z); s.group(2); s.cone(m('skin'), P(5, 3, 0), h - V(1, 3, 0), 5.8, 5.2); s.group(2); s.ell(m('skin'), h, (9.8, 9.0, 9.0), H); s.cone(m('skin'), q_(6, -2, 0), q_(14.5, -2.4, 0), 5.6, 4.0); hg = s.g
    J = rz(-4 - 30 * mo); jw = lambda x, y: q_(*(V(4, -6, 0) + J @ V(x, y, 0))); s.group(); s.cone(m('gum'), jw(1, 1), jw(8.6, 1), 3.0, 2.2); s.group(); s.cone(m('belly'), jw(0, -1), jw(9.4, -.8), 3.1, 2.3)
    for z in (-1, 1): s.group(); s.cone(m('horn'), q_(-3, 6.6, z * 4.2), q_(-9.5, 14.5, z * 6), 2.3, .4); s.group(.6); s.cone(m('dark'), q_(-6, .5, z * 7), q_(-13, 4, z * 11), 2.6, .3); s.group(); s.cone(m('white'), q_(12.6, -5.0, z * 2.4), q_(12.8, -8.0, z * 2.4), .9, .3)
    for z in (-4.8, 4.6): _eye(s, [hg], q_(6.4, 2.6, z), 4, 5, (255, 214, 60), rim=(40, 12, 18), dot=.55)
    for z in (-1, 1):      # the wings: an arm, a wrist and three fingers with skin between them
        an = math.radians(18 + 46 * fl); o0 = norm(V(-.52, 0, z)); up = UP * math.cos(an) - o0 * math.sin(an); ou = o0 * math.cos(an) + UP * math.sin(an); W = lambda o, u: P(-4, 5, z * 4) + ou * o + up * u; r0, wr = W(0, 0), W(12, 9); T = [W(30, 7), W(24, -7), W(11, -9)]; s.group()
        for A, B in zip(T, T[1:]): s.web(m('wing'), wr, A, B, .26)
        s.tri(m('wing'), wr, T[-1], r0, .6); s.group(.6); s.chain(m('dark'), [r0, wr, T[0]], [2.2, 1.8, .6]); [s.finger(m('dark'), wr, q, 1.0, .4) for q in T[1:]]
    return s, m.l, (84, 72, 42, 38), 4
def bat_boss(anim, i, n): return bat(anim, i, n, 1.95, dict(skin='#3a2444', belly='#7a2440', wing='#7a1430', wing2='#2a1230', ear='#c0304c'), (300, 240, 150, 112))
def bat(anim, i, n, S_=.92, cols=dict(skin='#5c3f86', belly='#8a68b4', wing='#4a2f72', wing2='#2f1c4c', ear='#c76a9a'), size=(170, 150, 85, 70)):
    big = S_ > 1.5; s = Scene(S_, 26, 6); m = Mats(cols); a = 2 * math.pi * i / n; f = math.sin(a); c = V(0, -2.6 * f - 2, 0); H = ry(34); s.segs = []; cols = dict(dict(claw_='#d8ccb4'), **cols); m = Mats(cols)
    if anim == 'wind': f = seq([1.15, .85], i); c = V(-2, 3 + i, 0)
    if anim == 'dive': f = K_([.7, .25, -.5], i); c = V(0, 0, 0); s.place(rz(K_([-38, -30, 6], i)), V(0, 0, 0))
    if anim == 'latch': f = seq((1.25, .8, 1.15, .55), i); c = V(0, 0, 0); s.place(rz(seq((-34, -30, -36, -31), i)), V(0, 0, 0))      # clinging on with its teeth, wings beating
    q = lambda x, y, z: c + H @ V(x, y, z); lg = 1.4 * math.cos(a)
    for z in (-1, 1):      # an arm with an elbow and a wrist, three long fingers and the skin between them and the hip
        up = 15 * f; w = lambda x, y, k: q(x, y, z * k); r, el, wr = w(-2.5, 4.5, 5.0), w(-5, 1.5 + up * .45, 13.5), w(-3, 9.5 + up * .95, 19.5); t1, t2, t3, hp = w(-6, 12.5 + up * 1.6, 41), w(-6, -4 + up * 1.1, 37), w(-5, -10.5 + up * .55, 25), w(-4, -10, 4.0); s.group()
        for A, B in ((t1, t2), (t2, t3), (t3, hp)): s.web(m('wing'), wr, A, B, .26, .5)
        s.tri(m('wing'), wr, el, hp, .5); s.tri(m('wing'), el, r, hp, .5); s.group(); s.finger(m('wing2'), r, el, 2.3, 1.8, .04); s.finger(m('wing2'), el, wr, 1.9, 1.5, .05); s.finger(m('wing2'), wr, t1, 1.5, .4, .12); s.finger(m('wing2'), wr, t2, 1.1, .3, .10); s.finger(m('wing2'), wr, t3, 1.1, .3, .08); s.group(); s.cone(m('claw_'), wr, wr + H @ V(4.4, 3.6, z * .6), 1.0, .2)
    s.group(2.2); s.ell(m('skin'), q(-3.0, -3.0, 0), (5.6, 7.8, 5.8), H @ rz(-30)); s.ell(m('skin'), q(-.6, 1.6, 0), (6.4, 5.8, 6.8), H); s.group(1.2); s.ell(m('belly'), q(.6, -3.0, 0), (4.2, 6.2, 4.4), H @ rz(-28))      # chest and belly
    for k, (x, y, z, L) in enumerate(((2.6, 3.4, -4.6, 5.0), (4.2, 2.6, -1.8, 6.0), (4.2, 2.6, 1.8, 6.0), (2.6, 3.4, 4.6, 5.0), (3.8, 4.4, 0, 6.6))): s.group(); s.cone(m('skin'), q(x, y, z), q(x + 2.4, y - L, z * 1.12), 2.5, .4)      # a ruff of fur
    for z in (-1, 1):      # legs that hang down, with three hooked toes each
        k_, an = q(-6.2 + lg * .3, -12.2, z * 3.9), q(-9.6 + lg, -14.8, z * 4.1); s.group(); s.cone(m('skin'), q(-4.6, -8.2, z * 2.9), k_, 2.7, 1.6); s.cone(m('skin'), k_, an, 1.4, 1.0); s.group(); [s.cone(m('claw_'), an, an + H @ V(-1.6, -3.4 - .5 * (t == 0), t * 2.0), .9, .15) for t in (-1, 0, 1)]
    s.group(1.8); s.ell(m('skin'), q(4.4, 9.6, 0), (6.4, 6.0, 6.4), H); s.cone(m('skin'), q(8.2, 7.8, 0), q(12.8, 6.6, 0), 3.7, 2.7); s.ell(m('skin'), q(10.4, 4.8, 0), (3.2, 1.6, 2.6), H); s.cone(m('skin'), q(8.6, 12.0, -3.8), q(8.6, 12.0, 3.8), 1.7, 1.7); hg = s.g; s.group(); s.ell(m('ear'), q(15.2, 7.7, 0), (1.0, 1.0, 1.7), H)      # a head with a brow, a snout, a jaw and a nose
    for z in (-1, 1): s.group(.8); s.cone(m('skin'), q(2.6, 12.6, z * 4.0), q(-1.2, 23.6, z * 9.0), 3.9, .5); s.group(); s.cone(m('ear'), q(4.4, 14.0, z * 4.6), q(.6, 21.2, z * 8.4), 2.1, .3)
    for z, w_ in ((-3.5, 5), (3.5, 4)): _eye(s, [hg], q(10.0, 10.2, z), w_ * (2 if big else 1) * (.9 if big else .8), 9 if big else 4, (255, 60, 60), dot=2 if big else 1, lid=((26, 14, 40), (2.2 if z < 0 else -2.2) * (2 if big else 1), 2 if big else 1))
    def mouth(img, mat, grp, dep, fr, ink):
        x, y, _ = fr(q(14.4, 4.9, 0)); x, y = int(round(x)), int(round(y))
        if big:
            for k in range(-6, 7):
                for j in range(5):
                    if grp[y + j, x + k] == hg and (j < 3 or abs(k) < 5): img[y + j, x + k, :3] = (255, 252, 240) if abs(k) in (3, 4) and j < 4 else (40, 14, 30)
            return
        for k in range(-3, 4):
            for j in range(3):
                if 0 <= y + j < img.shape[0] and grp[y + j, x + k] == hg and (j < 2 or abs(k) < 3): img[y + j, x + k, :3] = (255, 252, 240) if abs(k) == 2 else (40, 14, 30)
    s.decals.append(mouth); s.hd.append(hdface.bat_mouth(q(14.2, 5.0, 0), hg, big)); return s, m.l, size, 4

def ghost(anim, i, n):
    """a drowned-looking spirit: long hollow face, reaching hands, and a body that frays into wisps"""
    s = Scene(1.32, 32, 6); m = Mats(dict(skin=('#2f4a63', '#5b8399', '#9cc6cd', '#cfeae6', '#f2fffb'), rag=('#23394f', '#446a80', '#7fabb6', '#b4d8d8', '#dff5f0'), dark='#16202e')); a = 2 * math.pi * i / n; s.segs = []; w = anim == 'wind'; d = anim == 'dive'
    b = 2.2 * math.sin(a); mo = .35 + .15 * math.sin(a); ln = 8; ar = 0
    if w: b = 3 + 2 * i; mo = 1; ln = -14; ar = 1
    if d: s.place(rz(seq([-46, -34, 4], i)), V(seq([-16, -10, 0], i), seq([16, 10, 0], i), 0)); mo = 1; ar = .55; ln = 10; b = 0
    H = ry(26) @ rz(-ln); c = V(0, 44 + b, 0); q = lambda x, y, z: c + H @ V(x, y, z); t = ry(18); T = lambda x, y, z: V(0, b, 0) + t @ V(x, y, z)
    s.group(5); s.cone(m('rag'), T(-2, 34, -7), T(-2, 34, 7), 6.2); s.cone(m('rag'), T(-1, 32, 0), T(-4, 17, 0), 9.4, 7.4)
    s.group(.9)
    for k, (x, z, L, ph) in enumerate(((5, -7, 7, 0), (-1, -8, 1, .5), (-7, -7, 9, 1.0), (-11, -2, 3, 1.5), (-9, 5, 8, 2.0), (4, 6, 4, 2.5), (7, 0, 10, 3.0))):      # the hem, torn into strips of different lengths
        sw = 3 * math.sin(a - 1 + ph) - (3 if not d else 7); s.cone(m('rag'), T(-3 + x * .5, 20, z * .6), T(-4 + x + sw * .4, 12, z), 4.6, 3.0); s.cone(m('rag'), T(-4 + x + sw * .4, 12, z), T(-5 + x * 1.25 + sw, L * .6 - 2, z * 1.15), 3.0, .4)
    s.group(3); s.ell(m('skin'), c, (11.4, 13.4, 11.4), H); s.cone(m('skin'), q(3, -5, 0), q(6, -13 - 2 * mo, 0), 8.2, 5.4); hg = s.g; s.group(1.5)
    for k in range(6): an = k * 1.05; s.cone(m('rag'), q(-5, 8 - k * 1.6, 8 * math.cos(an)), q(-14 - 2 * math.sin(a + k), 5 - k * 4.4, 10 * math.cos(an)), 3.6, .5)      # hair, drifting as if under water
    for z in (-1, 1):
        A = T(1, 33, z * 9); e = A + t @ V(8 + 5 * ar, -6 + 13 * ar + 1.5 * math.sin(a + z), z * (6 + 4 * ar)); h = e + t @ V(13 - 5 * ar, 3 + 9 * ar, z * (-1.5 + 5 * ar)); lp = max(0, min(1, (TIP_[0] - 50) / 34)) if TIP_ else 0; e = e * (1 - lp) + (A + V(-3, 9, z * 6)) * lp; h = h * (1 - lp) + (A + V(-9, 20, z * 9)) * lp; s.group(1); s.chain(m('rag'), [A, e], [4.6, 3.8]); s.group(1); s.cone(m('skin'), e, h, 2.9, 2.3); dd = norm(h - e); s.group(.5); s.ell(m('skin'), h, (3.2, 2.8, 3.2))
        s.group(.6)
        for t_, L in ((.25, 7), (.62, 10), (.95, 6)): o = A + (e - A) * t_ if t_ < .5 else e + (h - e) * (t_ - .5); s.cone(m('rag'), o + V(0, -1, 0), o + V(-2.4 + math.sin(a + t_ * 5), -3 - L, z * .8), 2.8, .4)      # tatters hanging from the sleeve
        s.group(.5)
        for f in (-1, 0, 1): s.cone(m('skin'), h, h + dd * 8 + V(0, -2.4 + f * .5, f * 3.4), 1.4, .4)
    def face(img, mat, grp, dep, fr, ink):
        D = (20, 26, 42)
        for z, rx, ry_ in ((-4.6, 3.2, 4.4), (4.4, 2.6, 4.2)):
            x, y, _ = fr(q(10, 1.4, z))
            for j in range(-6, 7):
                for k in range(-5, 6):
                    X, Y = int(round(x)) + k, int(round(y)) + j
                    if (k / rx) ** 2 + ((j - k * .25 * (1 if z < 0 else -1)) / ry_) ** 2 <= 1 and 0 <= Y < img.shape[0] and grp[Y, X] == hg: img[Y, X, :3] = (150, 255, 240) if abs(k) < 1 and abs(j - 1) < 1.2 else D
        x, y, _ = fr(q(11, -9.4 - 1.4 * mo, 0)); h_ = 2 + 4.6 * mo
        for j in range(-8, 9):
            for k in range(-4, 5):
                X, Y = int(round(x)) + k, int(round(y)) + j
                if (k / 2.8) ** 2 + (j / h_) ** 2 <= 1 and 0 <= Y < img.shape[0] and grp[Y, X] == hg: img[Y, X, :3] = D
    s.decals.append(face); s.hd.append(hdface.ghost_face(((q(10, 1.4, -4.6), 3.2, 4.4), (q(10, 1.4, 4.4), 2.6, 4.2)), q(11, -9.4 - 1.4 * mo, 0), 2 + 4.6 * mo, hg)); return s, m.l, (270, 190, 140, 136), 4

def hellhound(anim, i, n):
    """Stage 6 demon hound: horned, spined, embers glowing through its hide. rows: stand, walk (gallop), pounce (crouch, crouch, leap, bite, land)"""
    s = Scene(1.12, 32, 9); m = Mats(dict(skin=('#1c0f16', '#33202a', '#523441', '#6f4a55', '#95686a'), ember='#ff7a24', ember2='#ffd05a', flame_='#ff7a24', flame2_='#ffd05a', horn='#d8c8a4', gum='#c0342a', nose='#120a0e', spike='#24131b')); a = 2 * math.pi * i / n; s.segs = []; pz = anim == 'pounce'; std = anim == 'stand'; dn = anim == 'down'; dr = 0; sp = 0
    if dn: b = seq([1, 7, 9, 3, -12.6, -10.8, -13.4, -14], i); pit = seq([14, 36, 50, 30, -5, 4, -1, -3], i); nk = seq([4, 6, 6, 3, -2, 0, -3, -4], i); mo = seq([1.1, 1.25, 1.2, .9, .7, .55, .45, .4], i); st = 0; sp = seq([0, 0, 0, .4, 1, .9, 1, 1], i); dr = seq([0, -2, -4, 0, 9, 6, 13, 15.5], i); a = 0      # shot: it rears up, then its legs give way and it comes down on its belly
    elif pz: b = seq([-5, -7, 7, 8, -3], i); pit = seq([-7, -11, 17, 4, -9], i); nk = seq([-3, -6, 5, 9, 3], i); mo = seq([.5, .7, 1, 1.15, .25], i); st = seq([0, 0, 1, .7, 0], i)
    elif std: b = .6 * math.sin(a); pit = 0; nk = 1.2 * math.sin(a); mo = .35 + .1 * math.sin(a); st = 0
    else: b = 3 + 2.6 * abs(math.cos(a)); pit = 9 * math.sin(a + .5); nk = 2 * math.sin(a + .6); mo = .45; st = 0
    R = rz(pit); c = V(0, 24 + b, 0); P = lambda x, y, z: c + R @ V(x, y, z)
    for x, front in ((14, 1), (-13, 0)):
        for z in (-1, 1):
            ph = a + (0 if front else math.pi * .9) + (.5 if z > 0 else 0); hip = P(x, -3, z * 6)
            if pz and st: ft = hip + (V(17, -6 - 6 * (1 - st), 0) if front else V(-17, -14, 0))
            elif dn: ft = (hip + V(*seq([(13, -10, 0), (17, 2, 0), (16, 5, 0), (17, -4, 0), (20, -10, 0), (20, -10, 0), (20, -10, 0), (20, -10, 0)] if z < 0 else [(12, -14, 0), (15, -5, 0), (13, -2, 0), (15, -10, 0), (15, -10, 0), (15, -10, 0), (15, -10, 0), (15, -10, 0)], i)) + V(0, 0, z * 7 * sp)) if front else V(-14 - 5 * sp * (1 if z < 0 else .4), 1.6, z * (6 + 6 * sp)); ft = ft if not front else ft * (1 - sp) + V(ft[0], 1.7, ft[2]) * sp
            elif pz or std: ft = V(hip[0] + ((5 if i < 2 else 7) * (1 if front else -.4) if pz else 0) + z, 1.6, hip[2])
            else: ft = V(hip[0] + 16 * math.cos(ph), max(1.6, 1.6 + 9 * math.sin(ph)), hip[2])
            ft[1] = max(ft[1], 1.6); k, ft = ik(hip, ft, 12, 12, V(-.6, .3, 0) if front else V(1, 0, 0)); s.group(1.4); s.cone(m('skin'), hip, k, 5.4 if front else 6.4, 3.2); s.cone(m('skin'), k, ft, 3.0, 2.3); s.ell(m('skin'), ft + V(1.8, .3, 0), (4.2, 2.3, 3.0)); s.group()
            for q_ in (-1, 0, 1): s.cone(m('horn'), ft + V(4.6, .2, q_ * 1.7), ft + V(8, -1.0, q_ * 1.9), 1.0, .3)
    s.group(3.4); s.cone(m('skin'), P(-12, 1, 0), P(3, 1, 0), 8.0, 7.6); s.cone(m('skin'), P(3, 1, 0), P(14, 3, 0), 7.6, 10.6); s.cone(m('skin'), P(15, 5, 0), P(23 + nk * .4, 14 - dr * .8, 0), 8.4, 6.6); bg = s.g
    def cracks(Q, N): L = (Q - c) @ R; v = np.abs(np.sin(L[:, 0] * .42 + 1.6 * np.sin(L[:, 1] * .55 + L[:, 2] * .3)) + .35 * np.sin(L[:, 1] * 1.3 + L[:, 0] * .2)); return np.where((v < .13) & (L[:, 1] < 4), m('ember2'), np.where((v < .30) & (L[:, 1] < 5), m('ember'), 0))
    s.tex.append(((bg,), cracks)); s.group()
    for k, (x, y) in enumerate(((-15, 7), (-9, 8), (-2, 8), (5, 10), (12, 13), (18, 18))): s.cone(m('spike'), P(x, y - 2, 0), P(x - 5, y + 9 + (k % 2) * 2, 0), 3.4, .4)
    w = 4 * math.sin(a * 2 + 1) if not (pz or dn) else 0; t1, t2, t3, t4 = P(-28, 8 - 13 * sp, w * .5 + 3 * sp), P(-36, 16 - 23 * sp, w + 7 * sp), P(-41 - 3 * sp, 23 - 29 * sp, w * 1.3 + 10 * sp), P(-39 - 2 * sp, 20 - 27 * sp, w * 1.2 + 9 * sp); s.group(1); s.chain(m('skin'), [P(-18, 4, 0), t1, t2], [3.4, 2.6, 1.6]); s.group(); s.cone(m('flame_'), t2, t3, 4.2, .5); s.cone(m('flame2_'), t2, t4, 2.4, .4)
    H = ry(18) @ rz(pit * .3 - (4 if pz else 9 * sp if dn else 0)) @ rx(-16 * sp); h = P(27 + nk, 20 - dr, 0); q = lambda x, y, z: h + H @ V(x, y, z); s.group(2.2); s.ell(m('skin'), h, (10, 9, 9.4), H); s.cone(m('skin'), q(6, -1.6, 0), q(18, -3, 0), 5.8, 4.0); hg = s.g; s.cone(m('skin'), q(8, 4.4, -5), q(8, 4.4, 5), 2.0)
    s.group(); s.ell(m('nose'), q(21.4, -1.2, 0), (1.9, 1.7, 2.4), H); J = rz(-8 - 34 * mo); j = lambda x, y, z=0: q(*(V(5, -6, 0) + J @ V(x, y, z))); s.group(); s.cone(m('gum'), j(2, 1), j(11, 1), 3.4, 2.4); s.group(1); s.cone(m('skin'), j(0, -1.2), j(12.4, -1), 3.6, 2.4); s.group()
    for z in (-1, 1):
        for x, L in ((18, 6.2), (14, 3.8), (10.6, 3.4)): s.cone(m('horn'), q(x, -5.4, z * 2.9), q(x + .4, -5.4 - L, z * 2.9), 1.3, .3)
        for x, L in ((11.4, 5.2), (7.6, 3.4)): s.cone(m('horn'), j(x, .6, z * 2.0), j(x + .4, .6 + L, z * 2.0), 1.1, .3)
        s.group(.8); s.cone(m('skin'), q(-3, 5, z * 7), q(-11, 9, z * 14), 3.6, .6); s.group(.5); s.chain(m('horn'), [q(0, 7, z * 5.4), q(-3, 15, z * 9), q(2, 21, z * 10.5)], [2.8, 2.1, .5]); s.group()
    for z, w_ in ((-5, 6), (4.8, 4)): _eye(s, [hg], q(8.6, 1.8 - .8 * (dn and i > 5.2), z), w_, 2 if dn and i > 5.2 else 4, (150, 74, 30) if dn and i > 5.2 else (255, 206, 60), rim=(120, 24, 14), lid=((16, 8, 12), 2.4 if z < 0 else -2.4, 1))
    return s, m.l, (210, 160, 104, 126), 4

def mutant(anim, i, n):
    """a lump of stitched-together mutant flesh: a sagging sack of a body, one club arm, one withered one, too many eyes"""
    a = 2 * math.pi * i / n; w = anim == 'walk'; s = Scene(1.0, 36, 9); m = Mats(dict(skin=('#6e3440', '#a86062', '#d8938a', '#eab4a4', '#f8d6c6'), raw=('#5a1c2c', '#8c3440', '#b85058', '#d07470', '#e49a90'), eyew='#f4f0e6', bile='#c9d45a', nail='#d8c690', tooth=('#a08a50', '#ccb878', '#ece0ae', '#f8f0cc', '#fffbe8'))); c_ = math.cos(a) if w else 0; b = 1.4 * math.sin(a * (2 if w else 1)); sg = anim == 'swing'; LN = K_([2, 9, 13, -20, -26, -10], i) if sg else 0; DX = K_([-2, -5, -6, 9, 10, 4], i) if sg else 0; sq = 1 + .03 * math.sin(a)
    L = 14 if w else 0      # a heavy, rolling waddle
    def foot(u, z): u %= 1; return V(L - 4 * L * u if u < .5 else -L + 4 * L * (u - .5), 0 if u < .5 else 9 * math.sin(math.pi * (u - .5) * 2), z)
    R = rx(5 * c_) @ rz(-5 - 2 * math.sin(a) + LN); c = V(DX, 34 + b, 0); P = lambda x, y, z: c + R @ V(x, y, z)
    for f, r in ((foot(i / n, -10) + V(-3, 0, 0), 7.4), (foot(i / n + .5, 10) + V(3, 0, 0), 6.2)):
        s.group(2.5); h = P(0, -10, f[2]); k = (h + f) / 2 + V(4, 2, 0); s.cone(m('skin'), h, k, r + 1.6, r); s.cone(m('skin'), k, f + V(0, 5, 0), r, r * .86); s.ell(m('raw'), f + V(3, 3, 0), (9, 3.6, 6.4)); s.group()
        for q in (-1, 0, 1): s.ell(m('nail'), f + V(11, 2.6, q * 3.6), (2.0, 1.6, 1.6))
    s.group(7); s.ell(m('skin'), P(0, 0, 0), (19 * sq, 20 / sq, 19), R); s.ell(m('skin'), P(-3, 18, -2), (15, 14, 16), R); s.ell(m('raw'), P(-15, 9, -8), (11, 13, 11), R); s.ell(m('skin'), P(9, -7, -7), (12, 10, 11), R); bg = s.g
    s.group(2)
    for x, y, z, r in ((-16, 22, -9, 4.4), (-21, 12, -12, 3.6), (-13, -3, -17, 4.2), (4, 6, -18, 3.4), (13, 1, 9, 4.2)): s.ell(m('raw'), P(x, y, z), (r, r, r))
    s.group(); [s.ell(m('bile'), P(x, y, z), (r, r, r)) for x, y, z, r in ((-19, 17, -14, 2.0), (8, -13, -15, 2.2), (2, 10, -18.6, 1.8))]
    # head growing out of the front, half melted into the body
    H = ry(22) @ rz(4 * math.sin(a - .8)); h = P(9, 31, 2) + V(0, .8 * math.sin(a - .7), 0); q = lambda x, y, z: h + H @ V(x, y, z); s.group(5); s.ell(m('skin'), h, (15, 14, 14), H); s.ell(m('skin'), q(-3, 9, 7), (10, 9, 9), H); s.ell(m('raw'), q(-6, 9, -8), (7, 7, 6), H); s.cone(m('skin'), q(-4, -8, 0), P(0, 16, 0), 12, 14); hg = s.g
    mo = .5 + .4 * math.sin(a - .4); s.group(2, ); s.ell(m('skin'), q(9, -10 - 3 * mo, 1), (9, 5, 11), H); jg = s.g; s.group(); s.ell(m('raw'), q(11.4, -5.6 - mo, 1), (5.2, 2.6 + 1.6 * mo, 8.4), H); s.group()
    for k, z in enumerate((-5.6, -.6, 4.6)): s.group(); s.cone(m('tooth'), q(15.6 - abs(z) * .25, -3.0, z), q(16.2 - abs(z) * .25, -7.4 - (k == 1) * .8, z), 1.7, .4)
    for z in (-3.4, 2.2): s.group(); s.cone(m('tooth'), q(15.4 - abs(z) * .25, -11 - 2 * mo, z), q(15.8 - abs(z) * .25, -7.0 - 2 * mo, z), 1.8, .4)
    s.group(); E = [(q(12.6, 5, -4.6), 6.0), (q(12.4, 7.6, 6.8), 4.2), (P(-8, 29, -14), 3.4), (P(15, 2, -13), 3.6)]
    for p, r in E: s.ell(m('eyew'), p, (r, r, r))
    eg = s.g; look = norm(V(1, -.1 + .25 * math.sin(a), -.75))
    for p, r in E: _eye(s, [eg], p + look * r * .8, max(3, int(r * .95)), max(3, int(r * .95)), (60, 24, 40), rim=(60, 24, 40))
    # club arm (far) and withered arm (near)
    sw = 5 * math.sin(a); s.group(3); A = P(8, 14, 15); B = P(20 + sw, 0, 20); C_ = P(31 + sw * 1.4, -11 + b, 17)
    if sg: B, C_ = A + V(*K_([(12, 8, 8), (0, 18, 10), (-8, 20, 10), (17, 2, 2), (13, -12, -2), (13, -10, 4)], i)), A + V(*K_([(22, 22, 8), (-4, 38, 12), (-24, 34, 12), (40, 2, -2), (30, -26, -6), (24, -24, 2)], i))
    limp = max(0, min(1, (TIP_[0] - 40) / 40)) if TIP_ and i != 3 else 0      # on his back: the arms fall to the ground
    if limp: B = B * (1 - limp) + (A + V(-7, 13, 7)) * limp; C_ = C_ * (1 - limp) + (A + V(-24, 24, 8)) * limp
    dA = norm(C_ - B); s.segs = [(C_ - dA * 10, C_ + dA * 14)] if sg else []; s.chain(m('skin'), [A, B, C_], [7.4, 6.2, 7.6]); s.ell(m('raw'), C_ + V(3, -2, 0), (10.5, 9.5, 9.5)); s.group()
    for k in range(3): p = C_ + V(12, 0, 0) + V(-1, 4 - k * 5, -3 + k); s.cone(m('nail'), p, p + V(5, -2, -1), 1.9, .5)
    s.group(2); A = P(5, 12, -17); B = P(12, 3, -24); C_ = P(20 + 2 * math.sin(a * 2), 8 + 3 * math.sin(a), -22);
    if limp: B = B * (1 - limp) + (A + V(-4, 2, -9)) * limp; C_ = C_ * (1 - limp) + (A + V(-13, -4, -11)) * limp
    s.chain(m('skin'), [A, B, C_], [4.4, 3.2, 2.8]); s.group(.5); [s.cone(m('raw'), C_, C_ + V(5.5, k * 2.6 + 1, -1), 1.4, .8) for k in (-1, 0, 1)]
    return s, m.l, (270, 180, 146, 144), 4

class _Only:      # texture for the parts painted in one colour only
    def __init__(s, sc, mi, first): s.sc, s.mi, s.first = sc, mi, first
    def __iter__(s): return iter(sorted({int(a[1]) for a in s.sc.P if int(a[2]) == s.mi and (int(a[1]) in s.first or True)}))
# ---- the Infernal Drake, key by key. ln = how far he leans forward (degrees), at = where his middle is, tw = twist, ff / fn = far and near foot (x, height), hf / hn = far and near claw from the shoulder,
# head = how far the head is carried away from its place on the neck, hp = its tilt (+ = up), mo = jaw, flap = wings up (+) or down (-), wa = wings turned back, tl = tail lifted
_D = dict(lie=0, shut=0, ln=6, at=(0, 58), tw=0, ff=(6, 0), fn=(-5, 0), hf=(23, -16, 4), hn=(23, -16, 4), head=(0, 0), hp=-4, mo=.12, flap=0., wa=0., tl=0., orb=0.)
_k = lambda **q: dict(_D, **q)
AIM_DEG = [8 + 8 * k for k in range(9)]
DRAKE = dict(
    swing=[      # he coils away from you, rears up over his claw, and throws his whole length behind it
        _k(ln=12, at=(-3, 54), tw=-10, ff=(9, 0), fn=(-9, 0), hn=(16, -4, -14), mo=.2, flap=.3),
        _k(ln=2, at=(-8, 55), tw=-24, ff=(12, 0), fn=(-12, 0), hn=(-6, 22, -22), hf=(26, -4, 0), head=(-4, 2), mo=.5, flap=.9, tl=4),
        _k(ln=-10, at=(-11, 60), tw=-32, ff=(18, 9), fn=(-13, 0), hn=(-20, 36, -24), hf=(28, 6, 0), head=(-5, 2), hp=6, mo=.8, flap=1.5, tl=10),
        _k(ln=-15, at=(-13, 61), tw=-36, ff=(21, 16), fn=(-14, 0), hn=(-25, 38, -23), hf=(29, 8, 0), head=(-6, 1), hp=9, mo=1, flap=1.8, tl=14),
        _k(ln=-13, at=(-10, 61), tw=-34, ff=(24, 18), fn=(-15, 0), hn=(-23, 40, -22), hf=(29, 7, 0), head=(-4, 0), hp=6, mo=1, flap=1.7, tl=14),
        _k(ln=27, at=(20, 49), tw=24, ff=(36, 0), fn=(-22, 4), hn=(60, -2, 40), hf=(-12, -16, 14), head=(-9, 7), hp=4, mo=1.1, flap=-1.1, wa=16, tl=24),
        _k(ln=36, at=(24, 45), tw=38, ff=(38, 0), fn=(-23, 5), hn=(46, -38, 52), hf=(-16, -10, 14), head=(0, 6), hp=2, mo=1, flap=-.8, wa=18, tl=26),
        _k(ln=34, at=(21, 46), tw=33, ff=(35, 0), fn=(-19, 2), hn=(38, -36, 40), hf=(-6, -14, 10), head=(3, 4), mo=.6, flap=-.2, wa=10, tl=14),
        _k(ln=17, at=(7, 53), tw=10, ff=(17, 0), fn=(-9, 0), hn=(24, -20, -2), head=(2, 0), mo=.3, flap=.1, tl=4)],
    range=[      # he sucks in air standing up, drops onto all fours and spits from there, his jaw at the height of your chest
        _k(ln=-4, at=(-3, 59), hf=(16, 0, 8), hn=(14, 0, 8), head=(-4, 3), hp=6, mo=.3, flap=.6, tl=4),
        _k(ln=-15, at=(-8, 61), ff=(9, 0), fn=(-10, 0), hf=(2, 18, 14), hn=(-2, 16, 14), head=(-8, 4), hp=14, mo=.6, flap=1.6, tl=10, orb=.25),
        _k(ln=36, at=(2, 50), ff=(-2, 0), fn=(-14, 0), hf=(36, -10, 2), hn=(34, -8, 2), head=(2, 0), hp=2, mo=.3, flap=1.1, wa=14, tl=12, orb=.35),
        _k(ln=66, at=(-6, 42), ff=(-16, 0), fn=(-32, 0), hf=(24, -40, 6), hn=(16, -40, 6), head=(-10, 11), hp=2, mo=.45, flap=.8, wa=26, tl=20, orb=.6),
        _k(ln=67, at=(-12, 39), ff=(-17, 0), fn=(-33, 0), hf=(28, -38, 6), hn=(20, -38, 6), head=(-20, 14), hp=5, mo=.6, flap=1.1, wa=28, tl=26, orb=.95),
        _k(ln=71, at=(8, 41), ff=(-16, 0), fn=(-35, 4), hf=(10, -41, 6), hn=(2, -41, 6), head=(17, 25), hp=2, mo=1.1, flap=-.3, wa=30, tl=34, orb=1.),
        _k(ln=69, at=(3, 41), ff=(-16, 0), fn=(-33, 1), hf=(15, -40, 6), hn=(7, -40, 6), head=(8, 20), hp=3, mo=.9, flap=.1, wa=28, tl=28, orb=.4),
        _k(ln=34, at=(0, 51), ff=(-4, 0), fn=(-14, 0), hf=(30, -18, 2), hn=(26, -18, 2), head=(0, 0), mo=.3, flap=.5, wa=12, tl=10)],
    stomp=[      # both fists and one foot go up, and everything comes down at once
        _k(ln=10, at=(-2, 53), hf=(18, 2, 4), hn=(16, 2, 4), mo=.3, flap=.3),
        _k(ln=-7, at=(-6, 60), ff=(12, 14), hf=(6, 28, 8), hn=(0, 26, 8), head=(-4, 2), hp=8, mo=.6, flap=1.1, tl=8),
        _k(ln=-16, at=(-8, 63), ff=(19, 27), hf=(-6, 40, 10), hn=(-13, 38, 10), head=(-6, 3), hp=14, mo=.9, flap=1.7, tl=16),
        _k(ln=-19, at=(-9, 64), ff=(22, 34), hf=(-10, 42, 11), hn=(-17, 39, 11), head=(-7, 3), hp=16, mo=1, flap=2.0, tl=20),
        _k(ln=-17, at=(-7, 65), ff=(23, 36), hf=(-8, 43, 10), hn=(-15, 41, 10), head=(-6, 2), hp=13, mo=1, flap=1.9, tl=20),
        _k(ln=52, at=(9, 42), ff=(26, 0), fn=(-17, 0), hf=(26, -42, -2), hn=(20, -43, -2), head=(-1, 8), hp=5, mo=1.1, flap=-1.1, wa=18, tl=28),
        _k(ln=55, at=(10, 39), ff=(27, 0), fn=(-18, 0), hf=(25, -39, -2), hn=(19, -40, -2), head=(-3, 11), hp=9, mo=1, flap=-.7, wa=18, tl=24),
        _k(ln=48, at=(8, 43), ff=(25, 0), fn=(-16, 0), hf=(26, -36, 0), hn=(20, -36, 0), head=(0, 6), hp=4, mo=.6, flap=-.1, wa=12, tl=16),
        _k(ln=20, at=(3, 53), ff=(13, 0), fn=(-9, 0), hf=(24, -20, 4), hn=(22, -20, 4), mo=.3, flap=.2, tl=6)],
    jump=[      # crouch, deeper, off with one beat of the wings, straight up, folded for the dive, the landing, up again
        _k(ln=22, at=(-2, 48), ff=(9, 0), fn=(-9, 0), hf=(18, -22, 6), hn=(14, -22, 6), mo=.2, flap=.9, tl=6),
        _k(ln=40, at=(-6, 38), ff=(10, 0), fn=(-14, 0), hf=(16, -30, 8), hn=(10, -30, 8), head=(-4, 8), hp=8, mo=.5, flap=2.0, wa=-6, tl=14),
        _k(ln=2, at=(2, 68), ff=(-6, 2), fn=(-15, -2), hf=(14, 28, 6), hn=(10, 26, 6), head=(0, 4), hp=16, mo=1, flap=-1.7, tl=-14),
        _k(ln=9, at=(0, 66), ff=(-9, 0), fn=(-18, -5), hf=(4, -26, 2), hn=(0, -26, 2), head=(2, 3), hp=10, mo=.6, flap=1.3, tl=-16),
        _k(ln=30, at=(-2, 62), ff=(25, 8), fn=(12, 2), hf=(20, 26, 10), hn=(14, 24, 10), head=(4, -4), hp=-14, mo=1.1, flap=1.9, wa=22, tl=30),
        _k(ln=58, at=(2, 36), ff=(22, 0), fn=(-21, 0), hf=(28, -36, 4), hn=(20, -37, 4), head=(-4, 12), hp=8, mo=1.1, flap=-1.2, wa=8, tl=30),
        _k(ln=38, at=(1, 45), ff=(16, 0), fn=(-15, 0), hf=(28, -28, 4), hn=(22, -28, 4), head=(0, 5), hp=4, mo=.6, flap=.4, wa=6, tl=14)],
    death=[      # one last scream, he sways on his feet, then the whole weight of him comes down on its belly: wings, neck and head slack on the ground
        _k(ln=0, at=(-4, 59), hf=(10, 2, 14), hn=(6, 2, 14), head=(-3, 4), hp=16, mo=.9, flap=1.1, tl=8),
        _k(ln=-14, at=(-8, 62), ff=(10, 0), fn=(-10, 0), hf=(2, 14, 24), hn=(-3, 13, 24), head=(-7, 8), hp=30, mo=1.2, flap=2.0, tl=18),
        _k(ln=-4, at=(-5, 58), tw=10, ff=(10, 0), fn=(-10, 0), hf=(10, -8, 14), hn=(6, -10, 14), head=(-2, 2), hp=8, mo=.7, flap=.8, tl=10),
        _k(ln=30, at=(2, 46), tw=-8, ff=(12, 0), fn=(-14, 0), hf=(20, -26, 10), hn=(14, -28, 10), head=(6, -8), hp=-22, mo=.4, flap=.1, wa=10, tl=8),
        _k(ln=78, at=(-4, 27), ff=(-6, 0), fn=(-24, 0), hf=(6, -30, 18), hn=(2, -30, 18), head=(12, 2), hp=-6, mo=1.0, flap=-.2, wa=40, tl=10, lie=1),
        _k(ln=74, at=(-4, 30), ff=(-6, 0), fn=(-24, 0), hf=(8, -31, 18), hn=(4, -31, 18), head=(10, 7), hp=2, mo=.7, flap=.3, wa=36, tl=8, lie=1),
        _k(ln=80, at=(-4, 25), ff=(-6, 0), fn=(-24, 0), hf=(6, -28, 20), hn=(2, -28, 20), head=(14, -2), hp=-2, mo=.4, flap=-.5, wa=44, tl=2, lie=1),
        _k(ln=80, at=(-4, 24), ff=(-6, 0), fn=(-24, 0), hf=(6, -27, 20), hn=(2, -27, 20), head=(14, -4), hp=-2, mo=.3, flap=-.7, wa=46, tl=0, lie=1, shut=1)],
    roar=[      # chest out, wings as wide as they go, screaming at the sky
        _k(ln=26, at=(-2, 51), hf=(12, -10, 10), hn=(10, -10, 10), head=(4, -8), hp=-16, mo=.1, flap=.2),
        _k(ln=-6, at=(-3, 60), hf=(8, 8, 20), hn=(4, 8, 20), head=(-2, 4), hp=14, mo=.7, flap=1.2, tl=8),
        _k(ln=-14, at=(-6, 62), ff=(9, 0), fn=(-9, 0), hf=(2, 14, 24), hn=(-3, 13, 24), head=(-6, 7), hp=25, mo=1.15, flap=1.9, tl=16),
        _k(ln=-15, at=(-6, 63), ff=(9, 0), fn=(-9, 0), hf=(1, 15, 24), hn=(-4, 14, 24), head=(-7, 8), hp=27, mo=1.05, flap=2.1, tl=18)])
def _key(T, i):
    k = int(min(len(T) - 1, max(0, i))); A, B, t = T[k], T[min(len(T) - 1, k + 1)], i - k; return {q: (tuple(x + (y - x) * t for x, y in zip(v, B[q])) if isinstance(v, tuple) else v + (B[q] - v) * t) for q, v in A.items()}
def drake_pose(anim, i, n):
    a = 2 * math.pi * i / n; S_, C_ = math.sin, math.cos
    if anim in DRAKE: return _key(DRAKE[anim], i)
    if anim == 'talk': k = np.interp(i % 6, range(7), (0, 1, .4, .85, .2, .75, 0)); w = S_(a); return _k(ln=17 + 2 * w, at=(3, 57 + w), tw=3 * w, hf=(26, -8 + 3 * w, 9), hn=(21, -12 - 2 * w, 8), head=(7 + 2 * k, -2 + 2 * k), hp=-4 + 7 * k, mo=.12 + .78 * k, flap=.8 + .25 * w, tl=8 + 4 * w)
    if anim[:3] == 'aim':      # hanging in the air on slow wingbeats, the head turned down at whoever he is burning: aim0 = nearly level ... aim8 = almost straight down (AIM_DEG)
        th = AIM_DEG[int(anim[3:])]; d = (th - 8) / 64; w = S_(a); return _k(ln=14 + 8 * d - 2 * w, at=(0, 71 + 3.0 * w), tw=2 * w, ff=(-9 - 2 * w, 5 + 4 * w), fn=(-21 - 3 * w, 1 + 5 * w), hf=(22 + 2 * w, -14 + 3 * w, 8), hn=(16 + 2 * w, -15 + 3 * w, 8), head=(8 + 9 * d, 2 - 25 * d ** 1.2), hp=min(24, 27 - th * .98), mo=1.12 + .06 * w, flap=1.4 * C_(a) + .1, wa=6, tl=-10 + 4 * S_(a - 1))
    if anim == 'walk':      # he stalks: shoulders rolling, claws hanging low, the head carried level
        def foot(u): u %= 1; L = 18; return (L - 4 * L * u, 0) if u < .5 else (-L + 4 * L * (u - .5), 15 * S_(math.pi * (u - .5) * 2))
        c, s2 = C_(a), S_(2 * a); return _k(ln=17 + 2 * s2, at=(1.5 * s2, 54 - 3.2 * C_(2 * a)), tw=11 * c, ff=foot(i / n + .5), fn=foot(i / n), hf=(25 + 13 * c, -17 + 7 * abs(c), 3), hn=(21 - 13 * c, -18 + 7 * abs(c), 3), head=(3 + 1.5 * s2, 2 + 2.6 * C_(2 * a)), hp=-1 + 2 * s2, mo=.2 + .12 * S_(a), flap=.45 + .35 * S_(2 * a - .6), wa=5, tl=5 + 4 * S_(a))
    return _k(ln=8 + 1.6 * S_(a), at=(0, 57 + 1.8 * S_(a)), tw=2 * S_(a), hf=(21 + 1.5 * S_(a - .5), -15 + 2.4 * S_(a - .6), 5), hn=(19 + 1.5 * S_(a - .9), -15 + 2.4 * S_(a - 1), 5), head=(1.4 * S_(a - .8), 1.2 * S_(a - .5)), hp=-3 + 2 * S_(a - .9), mo=.16 + .12 * max(0, S_(a - .4)), flap=.35 * S_(a - .3) + .15, tl=2 * S_(a))
def dragon_boss(anim, i, n):
    a = 2 * math.pi * i / n; s = Scene(.86 * 1.5, 40, 8); m = Mats(dict(skin=('#14080c', '#290d13', '#46161b', '#662325', '#8a3630'), belly=('#5a1408', '#a83010', '#f07820', '#ffb84a', '#fff0b0'), wing=('#1c060c', '#3a0c14', '#62161c', '#8c2822', '#b4402a'), wing2=('#0c080b', '#1a1216', '#2c2024', '#443438', '#645054'), horn=('#0e0b0e', '#211b1f', '#3a3034', '#5c4e50', '#8c7c78'), horn2=('#3a0e08', '#7a1e0c', '#c84614', '#f08a2c', '#ffd070'), gum='#ff7a20', fang=('#8a7a60', '#bcae90', '#e8dcc0', '#f6eeda', '#fffaf0'), spike=('#0e0b0e', '#211b1f', '#3a3034', '#5c4e50', '#8c7c78'), lava=('#d8400c', '#ff7a18', '#ffa83a', '#ffd870', '#fff6cc'), lava2=('#7a1c0a', '#a82c0c', '#d04812', '#ec6a1e', '#ff9a40')))
    q0 = drake_pose(anim, i, n); ln, mo, flap, r = q0['ln'], q0['mo'], q0['flap'], anim == 'range'; S2 = Scene
    R = ry(q0['tw']) @ rz(-ln); c = V(q0['at'][0], q0['at'][1], 0); P = lambda x, y, z: c + R @ V(x, y, z)
    for f, z in ((V(q0['fn'][0], q0['fn'][1], -19), -1), (V(q0['ff'][0], q0['ff'][1], 19), 1)):
        h = P(-3, -19, z * 17); an = f + V(-3, 10, 0); d_ = np.linalg.norm(an - h) / 43; e_ = max(1, min(1.25, d_)); k, an = ik(h, an, 23 * e_, 21 * e_, V(1, .2, z * .3)); f = an - V(-3, 10, 0) if d_ > 1.25 else f; s.group(4); s.ell(m('skin'), h + V(1, -2, 0), (15, 17, 12)); s.cone(m('skin'), h, k, 13, 9.5); s.cone(m('skin'), k, an, 9.5, 7.4); s.ell(m('skin'), f + V(5, 5.4, 0), (14, 6, 9.6)); s.group()
        for q in (-1, 0, 1): x = f + V(17, 4, q * 5.6); s.cone(m('fang'), x, x + V(9.4, -2.8, 0), 3.0, .4)
    # tail with spikes
    sw = 5 * math.sin(a - .8); tl = q0['tl']; up_ = max(0, ln - 6) * .55; t0 = P(-14, -22, 0); T = [t0, t0 + V(-20, -12 + tl * .25 - min(6, up_ * .2), -5 + sw * .4), t0 + V(-38, -15 + tl * .7, -12 + sw), t0 + V(-52, -6 + tl * 1.2, -17 + sw * 1.5), t0 + V(-57, 9 + tl * 1.7, -18 + sw * 1.8)]; T = [V(x_[0], max(x_[1], 6 + 2 * (k_ < 2)), x_[2]) for k_, x_ in enumerate(T)]      # (it never sinks into the floor)
    if TIP_ and TIP_[0] > 40: T = [P(-12, -24, -2), P(-20, -42, -8), P(-24, -60, -13), P(-24, -76, -17), P(-18, -90, -18)]
    s.group(4); s.chain(m('skin'), T, [15, 11.5, 8, 5, 2.6]); s.group(); e = T[-1]; s.tri(m('spike'), e + V(-7, -1, 0), e + V(6, -2, 0), e + V(-2, 15, 0), 1.6)
    for k in range(3): p = (T[k] + T[k + 1]) / 2; rr = [13, 9.6, 6.4][k]; s.cone(m('spike'), p + V(0, rr - 2, 0), p + V(-9, rr + 13 - k * 2, 0), 4.2 - k * .6, .4)
    # wings
    for z in (-1, 1):
        Wr = rz(q0['wa']); q = lambda x, y, zz: P(-14, 22, z * 12) + Wr @ V(x, y, zz * z); u = 16 * flap; wr, t1, t2, t3, t4 = q(-16, 42 + u, 24), q(-30, 66 + u * 1.7, 50), q(-42, 24 + u * 1.1, 66), q(-34, -10 + u * .6, 54), q(-12, -26, 22); s.group()
        for A, B in ((t1, t2), (t2, t3), (t3, t4)): s.web(m('wing'), wr, A, B, .30, .8, 12)
        s.tri(m('wing'), wr, t4, q(0, 0, 0), .8); s.group(); s.finger(m('wing2'), q(0, 0, 0), wr, 4.8, 3.8, -.10); s.finger(m('wing2'), wr, t1, 3.6, .9, .12); [s.finger(m('wing2'), wr, t, 2.7, .7, .10) for t in (t2, t3)]; s.cone(m('horn'), wr, wr + V(4, 15, 0), 3.4, .4); [s.cone(m('horn'), t, t + (t - wr) * .10 + V(0, -4, 0), 1.6, .3) for t in (t1, t2, t3)]
    s.group(9); s.ell(m('skin'), P(0, -6, 0), (28, 29, 27), R); s.ell(m('skin'), P(2, 20, 0), (22, 21, 22), R); s.ell(m('belly'), P(12, -5, 0), (20, 26, 18), R, k=2.5); s.ell(m('belly'), P(12, 18, 0), (14.5, 17, 13.5), R, k=2.5); bg = s.g; bi = m('belly')
    hx_, hy_ = q0['head']; nk = 0; Nk = [P(3, 30, 0), P(11, 46, 0) + V(hx_ * .45, hy_ * .55, 0), P(20, 58, 0) + V(hx_, hy_, 0)]; s.group(6); s.chain(m('skin'), Nk, [17, 14, 12.5]); s.group(2); s.chain(m('belly'), [Nk[0] + V(9, -5, 0), Nk[1] + V(7, -4, 0), Nk[2] + V(4, -6, 0)], [11, 9.6, 8]); ng = s.g
    def plates(pts, N): y = (pts - c) @ R; return np.where(np.mod(y[:, 1] - .06 * y[:, 2] ** 2 * .3, 7.4) < 1.3, -2, 0)
    def f(img, mat, grp, dep, fr, ink):      # belly plates only on the belly colour
        ys, xs = np.where(np.isin(grp, [bg, ng]) & (mat == bi)); 
        if len(ys) == 0: return
        q = np.stack([xs + .5 - 430, 370 - ys - .5, dep[ys, xs]], 1); v = plates((q - s.V0 @ s.GT) @ s.VM / s.S, None)
        for y, x, t in zip(ys, xs, v):
            if t: img[y, x, :3] = [int(k * .62) for k in img[y, x, :3]]
    s.decals.append(f); s.hd.append(hdface.on_mat([bg, ng], bi, s, lambda P_: plates(P_, None) != 0))
    for k, (x, y) in enumerate(((-24, 14), (-20, 30), (-8, 45), (2, 60), (6, 72))): p = P(x, y, 0) if k < 2 else P(x + nk * (k - 2) * .4, y, 0); s.group(); s.cone(m('spike'), p, p + R @ V(-19, 13, 0), 5.8, .5); [(s.group(), s.cone(m('spike'), p + R @ V(3, -3, z * 9), p + R @ V(-8, 6, z * 15), 3.6, .4)) for z in (-1, 1)]
    s.segs = []; hide = set(range(1, s.g + 1)); pulse = .5 + .5 * math.sin(a * 2)
    def cracks(pts, N):
        x, y, z = ((pts - c) @ R).T; w1 = x * .15 + 1.9 * np.sin(y * .10 + 1.1) + 1.2 * np.sin(z * .13 + y * .06); w2 = y * .13 + 1.7 * np.sin(x * .11 + 2.0) + 1.3 * np.sin(z * .12); d1, d2 = np.abs(np.sin(w1)), np.abs(np.sin(w2)); on = np.sin(x * .07 + y * .09 + z * .05 + .6) > -.35; t = .075 + .02 * pulse
        return np.where(on & ((d1 < t) | (d2 < t)), m('lava'), np.where(on & ((d1 < t * 2.3) | (d2 < t * 2.3)), m('lava2'), 0))
    s.tex.append((_Only(s, m('skin'), hide), cracks))
    for z in (-1, 1):
        sg = anim == 'swing'; A = P(10, 24, z * 21); hv = q0['hf' if z > 0 else 'hn']; g = A + V(hv[0], hv[1], hv[2] * z if not (sg and z < 0) else hv[2]); g[1] = max(g[1], 15); low = g[1] < 22
        q_ = max(1, min(1.75, np.linalg.norm(g - A) / 34)); el, g = ik(A, g, 18 * q_, 17 * q_, V(-.4, -1, z * .6))
        if sg and z == -1: s.segs = [(g - norm(g - el) * 8, g + norm(g - el) * 32)]
        s.group(3); s.cone(m('skin'), A, el, 9.4, 7); s.cone(m('skin'), el, g, 7, 5.6); d = norm(g - el); s.ell(m('skin'), g + d * 3, (6.4, 6, 6.4)); s.group()
        for q in (-1, 0, 1): x = g + d * 8 + V(0, 1, q * 4); s.cone(m('fang'), x, x + (d * 11 + V(2, -5, 0) if not low else V(10, -7, q * 1.5)), 2.6, .4)
    # head
    H = ry(20) @ rz(q0['hp'] - 4 * mo); h = Nk[2] + V(4, 10 - max(0, ln - 40) * .16, 0); q = lambda x, y, z: h + H @ V(x, y, z); s.group(5); s.ell(m('skin'), h, (19, 16, 17), H); s.cone(m('skin'), q(12, -2, 0), q(33, -5, 0), 12, 8.6); s.ell(m('skin'), q(35, -1.5, 0), (6.5, 5, 7.6), H); hg = s.g; s.group(1.5)
    for z in (-1, 1): s.cone(m('skin'), q(18, 9, z * 4), q(4, 14.5, z * 14), 4, 3.4)
    br = s.g; J = rz(-7 - 27 * mo); jj = lambda x, y, z: q(*(V(8, -11, 0) + J @ V(x, y, z))); s.group(2); s.cone(m('gum'), jj(4, 1.4, 0), jj(24, 1.4, 0), 8, 5.4); s.group(3); s.cone(m('skin'), jj(0, -3, 0), jj(26, -2, 0), 9, 6); s.group()
    for z in (-1, 1):
        for x in (18, 25, 32): s.cone(m('fang'), q(x, -11 + (32 - x) * -.12, z * (8.6 - (x - 18) * .16)), q(x + .6, -20 - (x == 32) * 3, z * (8.4 - (x - 18) * .16)), 2.2, .3)
        for x in (15, 22): s.cone(m('fang'), jj(x, 2, z * 5.6), jj(x + .4, 9, z * 5.6), 1.9, .3)
        s.group(1); s.chain(m('horn'), [q(-4, 11, z * 9), q(-13, 22, z * 20), q(-15, 37, z * 27), q(-7, 52, z * 27), q(5, 61, z * 20)], [7.4, 6.6, 5.4, 3.4, .6]); s.group(1); s.chain(m('horn'), [q(-8, -3, z * 14), q(-14, -12, z * 23), q(-4, -20, z * 27), q(9, -18, z * 24)], [4.6, 4.2, 3.0, .5]); s.group(); s.cone(m('horn'), q(12, 12, z * 6), q(9, 22, z * 9), 2.8, .4); s.group(); s.cone(m('horn2'), q(-4, 11, z * 8.6), q(-6.5, 14, z * 11.4), 7.6); s.group(1); s.cone(m('skin'), q(-8, 2, z * 14), q(-22, 6, z * 26), 5, .8); s.group()
        s.ell(m('lava'), q(39.4, 1.2, z * 3.8), (2, 1.6, 1.5), H)
    for z, w_ in ((-10.5, 9), (10, 7)): _eye(s, [hg], q(14.6, 5.2, z), w_, 11 if not q0['shut'] else 4, *((((255, 236, 120), (255, 92, 16)) if not q0['shut'] else ((60, 20, 16), (30, 10, 12)))), dot=2 if not q0['shut'] else 0)
    s.muzzle = q(44, -12, 0)
    U = rz((-7 - 27 * mo) / 2 + 1); s.mouth = [q(*(V(8, -9, 0) + U @ V(d, 0, 0))) for d in (8, 30)]      # inside the open mouth, and between the lips: the line his fire leaves along
    if q0['orb'] > .1: s.under.append(disc([(57 * q0['orb'], (255, 110, 28, 26)), (40 * q0['orb'], (255, 140, 44, 40)), (25 * q0['orb'], (255, 180, 70, 60))], s.mouth[1]))      # (the ball of fire itself burns in the game: fx3d.fireorb)
    return s, m.l, (790, 490, 430, 370), 3
from portcast import horror, reaper, HFALL, HDRAIN
from harvest import jack, crow, CFALL, CDRAIN
from haunt import frank, hand, slime_l, slime_m, slime_s, crawler, onryo, spider, HFALLS, HDRAINS
def shinigami(anim, i, n): return reaper(anim, i, n, mask=1)
ALL = dict(frank=frank, frankhand=hand, slime_l=slime_l, slime_m=slime_m, slime_s=slime_s, crawler=crawler, onryo=onryo, spider=spider, shinigami=shinigami, jack=jack, crow=crow, horror=horror, reaper=reaper, ghost=ghost, hellhound=hellhound, dog=dog, wolf=wolf, wolf_v=wolf_v, bat=bat, bat_boss=bat_boss, mutant=mutant, dragon_boss=dragon_boss)
# death falls: (pose to borrow, its frame, its frame count, tip backwards, pivot, offset). Thrown up and back, landing on the back
FALL = dict(
    crow=CFALL, horror=HFALL,
    ghost=[('wind', 0, 2, 14, (0, 40, 0), (0, 0, 0)), ('wind', 1, 2, 34, (0, 40, 0), (-2, 3, 0)), ('fly', 1, 6, 58, (0, 40, 0), (-4, -6, 0)), ('fly', 2, 6, 80, (0, 40, 0), (-6, -34, 0)), ('fly', 3, 6, 78, (0, 40, 0), (-6, -29, 0)), ('fly', 4, 6, 84, (0, 40, 0), (-6, -34, 0)), ('fly', 4, 6, 88, (0, 40, 0), (-6, -37, 0)), ('fly', 5, 6, 91, (0, 40, 0), (-6, -39, 0))],
    hellhound=[('down', k, 8, 0, (0, 24, 0), (0, 0, 0)) for k in range(8)],
    mutant=[('swing', 0, 6, 12, (0, 0, 0), (0, 0, 0)), ('swing', 0, 6, 34, (0, 10, 0), (4, 8, 0)), ('swing', 5, 6, 60, (0, 20, 0), (6, 8, 0)), ('swing', 5, 6, 86, (0, 30, 0), (8, -6, 0)), ('swing', 5, 6, 78, (0, 30, 0), (8, 0, 0)), ('swing', 5, 6, 87, (0, 30, 0), (8, -6, 0)), ('swing', 5, 6, 92, (0, 30, 0), (8, -7, 0)), ('swing', 5, 6, 94, (0, 30, 0), (8, -7, 0))],
    bat=[('wind', 0, 2, 30, (0, 0, 0), (0, 14, 0)), ('wind', 1, 2, 80, (0, 0, 0), (0, 14, 0)), ('fly', 0, 6, 110, (0, 0, 0), (0, 14, 0)), ('wind', 1, 2, 84, (0, 0, 0), (0, 10, 0)), ('fly', 1, 6, 78, (0, 0, 0), (0, 14, 0)), ('fly', 2, 6, 82, (0, 0, 0), (0, 11, 0)), ('fly', 3, 6, 84, (0, 0, 0), (0, 10, 0)), ('fly', 3, 6, 86, (0, 0, 0), (0, 10, 0))])
# in Jracula's grip (4 frames, loops): borrowed poses, tipped back and jerking
DRAINED = dict(
    crow=CDRAIN, horror=HDRAIN,
    ghost=[('wind', 0, 2, 16, (0, 40, 0), (0, 4, 0)), ('wind', 1, 2, 22, (0, 40, 0), (-1, 5, 0)), ('fly', 2, 6, 14, (0, 40, 0), (0, 3, 0)), ('wind', 0, 2, 24, (0, 40, 0), (1, 5, 0))],
    hellhound=[('pounce', 2, 5, 44, (-10, 20, 0), (0, 4, 0)), ('pounce', 3, 5, 50, (-10, 20, 0), (0, 5, 0)), ('pounce', 2, 5, 40, (-10, 20, 0), (1, 4, 0)), ('pounce', 3, 5, 47, (-10, 20, 0), (-1, 4, 0))],
    mutant=[('swing', 1, 6, 10, (0, 0, 0), (0, 0, 0)), ('swing', 2, 6, 15, (0, 0, 0), (0, 2, 0)), ('swing', 1, 6, 8, (0, 0, 0), (1, 1, 0)), ('swing', 2, 6, 13, (0, 0, 0), (-1, 1, 0))],
    bat=[('wind', 0, 2, 24, (0, 0, 0), (0, 2, 0)), ('wind', 1, 2, 38, (0, 0, 0), (0, 3, 0)), ('fly', 3, 6, 20, (0, 0, 0), (1, 1, 0)), ('wind', 1, 2, 32, (0, 0, 0), (-1, 2, 0))])
FALL.update(HFALLS); DRAINED.update(HDRAINS)
HURTS = dict(      # knocked back by a blow, and catching himself again
    crow=[('wind', 1, 2, 34, (0, 40, 0), (-5, 3, 0)), ('wind', 0, 2, 26, (0, 40, 0), (-4, 2, 0)), ('fly', 1, 6, 16, (0, 40, 0), (-2, 1, 0)), ('fly', 2, 6, 7, (0, 40, 0), (-1, 0, 0))],
    horror=[('wind', 1, 2, 36, (0, 0, 0), (-3, 2, 0)), ('wind', 0, 2, 28, (0, 0, 0), (-3, 1, 0)), ('fly', 1, 6, 17, (0, 0, 0), (-2, 0, 0)), ('fly', 2, 6, 7, (0, 0, 0), (0, 0, 0))],
    ghost=[('wind', 1, 2, 30, (0, 40, 0), (-5, 2, 0)), ('wind', 1, 2, 23, (0, 40, 0), (-4, 1, 0)), ('wind', 0, 2, 14, (0, 40, 0), (-2, 0, 0)), ('fly', 2, 6, 6, (0, 40, 0), (0, 0, 0))],
    bat=[('wind', 1, 2, 44, (0, 0, 0), (-3, 3, 0)), ('wind', 0, 2, 32, (0, 0, 0), (-3, 2, 0)), ('fly', 1, 6, 18, (0, 0, 0), (-1, 1, 0)), ('fly', 2, 6, 7, (0, 0, 0), (0, 0, 0))],
    hellhound=[('pounce', 1, 5, 36, (-16, 0, 0), (-4, 0, 0)), ('pounce', 1, 5, 26, (-16, 0, 0), (-4, 0, 0)), ('pounce', 0, 5, 9, (-16, 0, 0), (-2, 0, 0)), ('pounce', 0, 5, 3, (-16, 0, 0), (0, 0, 0))],
    mutant=[('swing', 1, 6, 16, (-8, 0, 0), (-4, 0, 0)), ('swing', 1, 6, 12, (-8, 0, 0), (-3, 0, 0)), ('swing', 0, 6, 8, (-8, 0, 0), (-2, 0, 0)), ('swing', 0, 6, 3, (-8, 0, 0), (0, 0, 0))])
def with_fall(name, f):
    def g(anim, i, n):
        global TIP_
        def step(L):      # between two pictures of a fall: the tilt always flows, the limbs do if both come from the same movement
            a = int(i); t = i - a
            if t < 1e-6 or a + 1 >= len(L) and anim[:5] == 'death': return L[min(a, len(L) - 1)]
            A, B = L[a], L[(a + 1) % len(L)]; q = seq([A[1:], B[1:]], t); k = q[0] if A[0] == B[0] and A[2] == B[2] and abs(A[1] - B[1]) <= 2 else (A if t < .5 else B)[1]; Z = A if t < .5 or A[0] == B[0] else B; return (Z[0], k, Z[2], *q[2:])
        if name == 'frank' and anim == 'death_h': an, k, m, d, pv, of = step(FALL['frank_h']); TIP_ = (d, pv, of); q_ = f(an, k, m); TIP_ = None; return q_
        if anim not in ('death', 'drained', 'hurt') or anim == 'drained' and name not in DRAINED or anim == 'hurt' and name not in HURTS: return f(anim, i, n)
        an, k, m, d, pv, of = step(dict(death=FALL, drained=DRAINED, hurt=HURTS)[anim][name]); TIP_ = (d, pv, of)
        try: return f(an, k, m)
        finally: TIP_ = None
    return g
import monsters      # the new Shinigami, the Gargoyle, the Masked Murderer (the Shinigami of old, a Reaper with a mask, is still portcast.reaper(mask=1))
ALL.update(monsters.NEW)
import swamp, castle      # v71: the octopus, the swamp and the castle
ALL.update(swamp.NEW); ALL.update({k: f for k, f in castle.NEW.items() if k != 'shieldfly'})
for k_ in [k for k in FALL if k != 'frank_h']: ALL[k_] = with_fall(k_, ALL[k_])
BODY = dict(lurker=[78, 124], lurkling=[42, 76], gargoyle=[70, 104], murderer=[66, 146], frank=[72, 150], frankhand=[50, 44], slime_l=[62, 50], slime_m=[42, 34], slime_s=[28, 23], crawler=[46, 46], onryo=[36, 88], spider=[60, 96], shinigami=[56, 128], jack=[56, 138], crow=[46, 60], horror=[34, 40], reaper=[60, 132], ghost=[38, 74], hellhound=[62, 56], dog=[60, 48], wolf=[72, 54], wolf_v=[72, 54], bat=[34, 32], bat_boss=[70, 66], mutant=[58, 84], dragon_boss=[126, 225])      # width, height of the solid body in screen px
ANCHOR = dict(lurker=(310, 340), lurkling=(200, 230), gargoyle=(260, 330), murderer=(300, 350), frank=(300, 340), frankhand=(140, 160), slime_l=(120, 160), slime_m=(120, 160), slime_s=(120, 160), crawler=(116, 150), onryo=(175, 220), spider=(215, 205), shinigami=(280, 350), jack=(310, 320), crow=(150, 156), horror=(120, 96), reaper=(280, 330), ghost=(140, 136), hellhound=(104, 126), dog=(70, 86), wolf=(92, 104), wolf_v=(111, 126), bat=(85, 70), bat_boss=(150, 112), mutant=(146, 144), dragon_boss=(430, 370))
BODY.update(swamp.BODY); BODY.update(castle.BODY); ANCHOR.update(swamp.ANCHOR); ANCHOR.update(castle.ANCHOR)
import carnival; ALL.update(carnival.NEW); BODY.update(carnival.BODY); ANCHOR.update(carnival.ANCHOR)      # v72
import fourth; ALL.update(fourth.NEW); BODY.update(fourth.BODY); ANCHOR.update(fourth.ANCHOR)      # v109: the fourth Frighter minion of every stage
