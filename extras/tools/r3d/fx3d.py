"""Wings, projectiles, pickups and effects, in the same style as the cast. Solid things are small 3D models; fire, light and lightning are drawn as hard-edged colour bands.
usage: python3 fx3d.py [names]   -> the labelled master sheets in art/effects. Then run python3 extras/tools/pack.py to put them in the game."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from core import *
from cast import Mats
import fxlib as L
import hd
import skillicons
def render(sc, mats, w, h, ax, ay, ss=4): return hd.pixels(sc, mats, w, h, ax, ay)      # the same clean pixel look as the characters
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import sheets, creatures; ALL = {}; UP = V(0, 1, 0)
def fx(name, size, rows):
    """size = (w, h, ax, ay) in screen px; rows = [(anim, frames, fps, loop)]; the function draws one frame"""
    def d(f): ALL[name] = (size, rows, f); return f
    return d
def solid(size, cols, build, yaw=0, pitch=0, S=1.0, ss=5):
    s = Scene(S, yaw, pitch); m = Mats(cols); build(s, m); return render(s, m.l, *size, ss)
# ------------------------------------------------------------------------------------------------ bands
FIRE = [(92, 18, 16), (196, 44, 20), (255, 120, 30), (255, 196, 64), (255, 246, 196)]; ICE = [(24, 40, 110), (52, 96, 214), (96, 176, 255), (178, 228, 255), (255, 255, 255)]; GOLD = [(110, 62, 14), (206, 130, 30), (255, 200, 70), (255, 236, 150), (255, 255, 240)]; BGREY = [(44, 48, 58), (84, 91, 105), (126, 134, 150), (168, 176, 190), (218, 224, 234)]; BBLUE = [(12, 58, 168), (20, 112, 238), (56, 176, 255), (140, 220, 255), (240, 252, 255)]
def bands(F, ramp, th=(.12, .28, .46, .64, .82), al=(255,) * 5):
    a = np.zeros((*F.shape, 4), np.uint8)
    for t, c, q in zip(th, ramp, al): a[F > t] = (*c, q)
    return Image.fromarray(a, 'RGBA')
def _hs(a, s): q = np.sin(a * 127.1 + s * 74.7) * 43758.5453; return q - np.floor(q)
def grid(w, h): Y, X = np.mgrid[0:h, 0:w]; return X + .5, Y + .5
def noise(x, y, seed=0):      # smooth value noise
    xi, yi = np.floor(x), np.floor(y); u, v = x - xi, y - yi; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); h = lambda a, b: (lambda q: q - np.floor(q))(np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453)
    return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v
def fbm(x, y, s=0): return .55 * noise(x, y, s) + .3 * noise(x * 2.1, y * 2.1, s + 3) + .15 * noise(x * 4.3, y * 4.3, s + 7)
def jag(a, b, n, amp, rng):
    p = [a]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) + 1e-6
    for k in range(1, n): t = k / n; q = (rng.random() - .5) * 2 * amp; p.append((a[0] + dx * t - dy / L * q, a[1] + dy * t + dx / L * q))
    return p + [b]
# ------------------------------------------------------------------------------------------------ wings: 'near' trails behind, 'far' shows past the other shoulder
WFALL = ((20, 0, 1.5, 0, 9), (50, .25, 2.4, 0, 14), (82, 1, -.2, 2, 30), (21, .15, -1.5, 0, 9), (-10, 0, -.8, 0, 9), (84, 1, .9, 34, 30), (76, 1, 1.3, 46, 30), (83, 1, .3, 14, 30), (83, 1, -.4, 1, 30))      # knocked down: fall 0 to 4, dead 0 to 3. How far the back leans, how flat they lie, spread, how far they stand up off the ground, the camera
def wing_scene(kind, sd, f, S=1.0, fall=None):
    cols = dict(angel=dict(skin='#f2e8d2', f1=('#8f7f78', '#c9bba8', '#f0e6d2', '#fbf5e8', '#ffffff'), f2=('#8a6a34', '#c89c4a', '#eccf84', '#f8e6b0', '#fff6d8'), bone='#e6d6b4'),
                celestial=dict(skin='#9fd0ff', f1=('#2c4cae', '#5a90ea', '#9ccbff', '#cfe8ff', '#ffffff'), f2=('#3a2e9a', '#6a64e0', '#a49cff', '#d0ccff', '#ffffff'), bone='#dff0ff'),
                demon=dict(skin='#7a1626', wing=('#30080f', '#5c101a', '#8e1c26', '#b0322e', '#cc5240'), wing2=('#1c0a10', '#341019', '#4c1822', '#6a2a30', '#8a4040')))[kind]
    s = Scene(S, 38, fall[4] if fall else 9); m = Mats(cols); an = math.radians(20 * f); out0 = norm(V(-.62 if sd < 0 else -.05, 0, sd * .9)); H_ = UP
    if fall:      # they go down with him: on the way he leans back and they stream up, on the ground they lie spread out on either side of him
        th, fl, _, li, _ = fall; th, li = math.radians(th), math.radians(li); H_, fd = V(-math.sin(th), math.cos(th), 0), V(math.cos(th), math.sin(th), 0); a_ = norm(fd * (-.62 if sd < 0 else -.05) + V(0, 0, sd * .9)); b_ = norm(V(-.12, 0, sd) * math.cos(li) + UP * math.sin(li)); out0 = norm(a_ * (1 - fl) + b_ * fl); H_ = norm(H_ - out0 * (H_ @ out0))
    out = out0 * math.cos(an) + H_ * math.sin(an); up = H_ * math.cos(an) - out0 * math.sin(an); nr = np.cross(out, up); k = 1.0 if sd < 0 else .84
    P = lambda o, u, d=0: (out * o + up * u + nr * d) * k
    if kind == 'demon':
        root, el, wr = P(0, 0), P(13, 17), P(24, 33); T = [P(58, 46), P(66, 18), P(56, -8), P(38, -25), P(14, -24)]
        s.group()
        for A, B in zip(T, T[1:]): s.web(m('wing'), wr, A, B, .24, .7)
        s.tri(m('wing'), wr, T[-1], el, .7); s.tri(m('wing'), el, T[-1], root, .7); s.group(.8); s.chain(m('wing2'), [root, el, wr, T[0]], [3.8, 3.2, 2.9, .8]); s.group()
        for q in T[1:4]: s.finger(m('wing2'), wr, q, 1.8, .5, .10)
        s.cone(m('claw'), wr, wr + up * 9 + out * 1, 2.2, .3); [s.cone(m('claw'), q, q + (q - wr) * .09, 1.1, .2) for q in T[:4]]; return s, m
    def feather(b, ang, L, w, mt, d):
        v = out * math.cos(ang) + up * math.sin(ang); R = np.stack([v, np.cross(nr, v), nr], 1); s.group(); s.ell(m(mt), P(*b, d) + v * L * .5 * k, (L * .54 * k, w * k, 1.1), R); s.cone(m(mt), P(*b, d) + v * L * .55 * k, P(*b, d) + v * L * 1.06 * k, w * .55 * k, .4)
    arm = lambda t: (t * 36, 27 * math.sin(min(1, t * 1.25) * math.pi * .5))
    for q in range(10): t = q / 9; feather(arm(.24 + .76 * t), math.radians(-94 + 122 * t ** 1.25), 30 + 24 * t, 4.4, 'f1', 0 - q * .1)
    for q in range(9): t = q / 8; feather(arm(.12 + .84 * t), math.radians(-92 + 112 * t ** 1.2), 17 + 14 * t, 4.0, 'f1', -2.4)
    for q in range(8): t = q / 7; feather(arm(.06 + .88 * t), math.radians(-88 + 104 * t), 9 + 7 * t, 3.6, 'f2', -4.6)
    s.group(1.5); s.chain(m('f1'), [P(*arm(t), -5) for t in (0, .3, .6, .85, 1)], [4.4, 4.2, 3.8, 3.2, 1.8]); return s, m
for kd in ('angel', 'demon', 'celestial'):
    @fx('wings_' + kd, (236, 236, 118, 122), [('near', 8, 9, True), ('far', 8, 9, True), ('nearflap', 9, 18, False), ('farflap', 9, 18, False), ('nearfall', 9, 10, False), ('farfall', 9, 10, False)])
    def _w(a, i, n, kd=kd):      # (flap = the one mighty beat that carries a jump in mid-air: right up, right down, and back)
        s, m = wing_scene(kd, -1 if a[0] == 'n' else 1, WFALL[i][2] if 'fall' in a else (1.2, 2.9, 3.2, 1.0, -1.7, -3.1, -2.9, -1.5, -.4)[i] if 'flap' in a else math.sin(2 * math.pi * i / n), fall=WFALL[i] if 'fall' in a else None); im = render(s, m.l, 236, 236, 118, 122, 4)
        if a[0] == 'f': A = np.array(im); A[..., :3] = (A[..., :3] * .78).astype(np.uint8); im = Image.fromarray(A, 'RGBA')
        if kd == 'celestial': A = np.array(im); A[..., 3] = np.where(A[..., 3] > 0, 226, 0); im = Image.fromarray(A, 'RGBA')
        return im
# ------------------------------------------------------------------------------------------------ projectiles (flying right, anchor = centre)
@fx('arrow', (52, 18, 30, 9), [('fly', 1, 1, True)])
def arrow(a, i, n):
    def B(s, m):
        s.group(); s.cone(m('wood'), V(-20, 0, 0), V(12, 0, 0), 1.0); s.group(); s.tri(m('steel'), V(10, 3.6, 0), V(10, -3.6, 0), V(20, 0, 0), .5); s.group()
        for d in (1, -1): s.quad(m('fl'), V(-13, d * .6, 0), V(-17, d * 4, 0), V(-24, d * 4, 0), V(-20, d * .6, 0), .5)
    return solid((52, 18, 30, 9), dict(skin='#ffffff', fl='#dfe6ea', wood='#a07040'), B)
@fx('quarrel', (44, 18, 24, 9), [('fly', 1, 1, True)])
def quarrel(a, i, n):
    def B(s, m):
        s.group(); s.cone(m('w'), V(-13, 0, 0), V(9, 0, 0), 1.5); s.group(); s.cone(m('s'), V(7, 0, 0), V(17, 0, 0), 3.4, .3); s.group()
        for q in (V(0, 1, 0), V(0, -.6, -.8)): s.quad(m('f'), V(-15, 0, 0), V(-7, 0, 0), V(-9, 0, 0) + q * 4.4, V(-16, 0, 0) + q * 4.4, .6)
    return solid((44, 18, 24, 9), dict(w='#6a4228', s='#cfd8e2', f='#a8343a'), B)

KN = dict(kblade=('#4a5262', '#7c8698', '#b4bece', '#dbe2ec', '#ffffff'), wrapk=('#3a0c14', '#6a1824', '#982a36', '#b84a50', '#d47a78'))
@fx('shuriken', (26, 26, 13, 13), [('fly', 4, 24, True)])
def shuriken(a, i, n):      # a throwing star, spinning flat out: seen a little from above
    def B(s, m): import juno; juno.star(s, m, V(0, 0, 0), V(0, 0, 1), 10.5, .2 + i * math.pi / 8)
    return solid((26, 26, 13, 13), KN, B)
@fx('kunai', (52, 30, 26, 15), [('fly', 1, 1, True), ('air', 1, 1, True)])
def kunai(a, i, n):
    def B(s, m): import juno; juno.kunai(s, m, V(-7, 0, 0), V(1, 0, 0), V(0, .92, .4), 30)
    return solid((52, 30, 26, 15), KN, B)
# ------------------------------------------------------------------ the bosses' entrances
WOODC = dict(plank=('#2a1a14', '#46301f', '#6a4a30', '#8a6644', '#aa8660'), iron=('#1c1c22', '#34343c', '#54545e', '#7a7a86', '#a6a6b2'), moss='#5c6a34')
@fx('oldcoffin', (170, 130, 85, 110), [('fx', 4, 8, False)])
def oldcoffin(a, i, n):      # the Grave Giant's, falling flat when he dies
    import bosses; t = (72, 44, 14, 0)[i]; s = Scene(1.4, 26, 8); m = Mats(WOODC); v = V(-math.cos(math.radians(t)), math.sin(math.radians(t)), 0); bosses.coffin(s, m, V(32, 7 + (0 if t < 20 else 3), 0), v, V(-math.sin(math.radians(t)) * .8, .8 * math.cos(math.radians(t)) + .25, -1)); return render(s, m.l, 170, 130, 85, 110)
@fx('ankhfall', (120, 110, 60, 92), [('fx', 4, 8, False)])
def ankhfall(a, i, n):
    import bosses; t = (80, 48, 18, 2)[i]; s = Scene(1.4, 26, 8); m = Mats(dict(ankhg=('#6a4410', '#a8761e', '#e0a934', '#f6d068', '#fff0b0'), blue='#5c2fb0', gem='#ff7ae6')); v = V(-math.cos(math.radians(t)), math.sin(math.radians(t)), 0); bosses.ankh(s, m, V(2, 4 + 26 * math.sin(math.radians(t)), 0), v, V(v[1], -v[0], .9)); return render(s, m.l, 120, 110, 60, 92)
@fx('blackcoffin', (190, 202, 89, 185), [('fx', 8, 12, False), ('front', 8, 12, False)])
def blackcoffin(a, i, n):
    """the Count's coffin, standing on its foot: black lacquer, gold edges, red silk inside. The lid swings out on its hinges. 'fx' = box and lid, 'front' = only the open lid (drawn over him while he steps out)"""
    s = Scene(1.72, 26, 6); m = Mats(dict(black=('#07060a', '#121016', '#211d28', '#37313f', '#5a5264'), gold=('#5a3c10', '#94681c', '#cc9a34', '#ecc866', '#fff0b4'), silk=('#2a060e', '#4e0c18', '#7e1626', '#a82c3a', '#cc5058'), dark='#0a0508')); u = i / (n - 1); u = u * u * (3 - 2 * u)
    if a == 'front' and u <= .25: return Image.new('RGBA', (190, 202), (0, 0, 0, 0))
    th = math.radians(118 * u); L = 100
    out = [(0, 13.5), (68, 21.5), (L, 13.0)]; D = 11; ny = norm(V(.42, 0, -1)); w = np.cross(V(0, 1, 0), ny); B = lambda t, x, z: V(0, t, 0) + w * x + ny * z
    def panel(mt, Q, th_=1.0, ins=0.0):
        for (t0, p), (t1, q) in zip(out, out[1:]): t0_ = t0 + (ins if t0 == 0 else 0); t1_ = t1 - (ins if t1 == L else 0); s.quad(m(mt), Q(t0_, -p + ins), Q(t0_, p - ins), Q(t1_, q - ins), Q(t1_, -q + ins), th_)
    def rim(mt, Q, r, ins=0.0): c = [(0 + ins, -13.5 + ins), (68, -21.5 + ins), (L - ins, -13 + ins), (L - ins, 13 - ins), (68, 21.5 - ins), (0 + ins, 13.5 - ins)]; s.chain(m(mt), [Q(*q) for q in c + c[:1]], [r] * 7)
    if a == 'fx':
        s.group(.8); panel('black', lambda t, x: B(t, x, -D), 1.2)
        c = [(0, -13.5), (68, -21.5), (L, -13), (L, 13), (68, 21.5), (0, 13.5)]
        for (t0, x0), (t1, x1) in zip(c, c[1:] + c[:1]): s.quad(m('black'), B(t0, x0, -D), B(t0, x0, D), B(t1, x1, D), B(t1, x1, -D), 1.2)
        if u > 0:
            s.group(.6); panel('silk', lambda t, x: B(t, x, -D + 3.0), .8, 2.4); sg = s.g; s.tex.append(((sg,), lambda P, N: (lambda t, x: np.where(np.abs(np.sin(t * .20 + x * .16)) * np.abs(np.sin(t * .20 - x * .16)) < .045, -2, 0))(P[:, 1], P @ w))); s.group(.8); s.ell(m('silk'), B(82, 0, -D + 7), (11, 7.5, 5.5))
        s.group(.4); rim('gold', lambda t, x: B(t, x, D + .4), 1.5)
    # the lid, hinged on its far edge
    hx = 1; piv = lambda t: B(t, hx * 17.5, D + 1.2)
    def lid(t, x, z=0.0): o = x - hx * 17.5; return piv(t) + w * (o * math.cos(th)) + ny * (abs(o) * math.sin(th)) + (ny * math.cos(th) + w * hx * math.sin(th)) * z
    if a == 'fx' or u > .25:
        s.group(.8); panel('black', lambda t, x: lid(t, x, 1.6), 1.7); s.group(.4); rim('gold', lambda t, x: lid(t, x, 3.4), 1.3, 1.6)
        if u < .75: s.group(.4); s.quad(m('gold'), lid(26, -1.5, 4.2), lid(26, 1.5, 4.2), lid(90, 1.5, 4.2), lid(90, -1.5, 4.2), .7); s.quad(m('gold'), lid(66, -9, 4.2), lid(66, 9, 4.2), lid(69.4, 9, 4.2), lid(69.4, -9, 4.2), .7)
    return render(s, m.l, 190, 202, 89, 185)
def _wrapnoise(w, h, cx, cy, seed):      # value noise that repeats from top to bottom
    G = np.random.RandomState(seed).rand(cy, cx + 2); X, Y = np.meshgrid((np.arange(w) + .5) / w * cx, (np.arange(h) + .5) / h * cy); i, j = X.astype(int), Y.astype(int); f = lambda t: t * t * (3 - 2 * t); u, v = f(X - i), f(Y - j); j1 = (j + 1) % cy
    return (G[j, i] * (1 - u) + G[j, i + 1] * u) * (1 - v) + (G[j1, i] * (1 - u) + G[j1, i + 1] * u) * v
@fx('torrent', (300, 288, 150, 144), [('fx', 1, 1, True)])
def torrent(a, i, n):
    """one length of a gigantic column of sea water. It repeats from top to bottom: the game races it upwards, slice by slice, to the sky (torrentDraw)"""
    W, H = 300, 288; X, Y = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); y = 2 * np.pi * Y / H; x = X - 150 + 7 * np.sin(y) + 4 * np.sin(2 * y + 1.2); N = lambda cx, cy, sd: _wrapnoise(W, H, cx, cy, sd)
    long, mid, fine = N(34, 3, 1), N(62, 6, 2), N(110, 16, 3); warp = lambda T, k: T[(np.arange(H)[:, None]), np.clip((X + k * np.sin(y + 2)).astype(int), 0, W - 1)]; st = warp(long, 9) * .5 + warp(mid, 6) * .32 + fine * .18
    d = np.abs(x) / (122 + 16 * (N(3, 9, 5) - .5) + 12 * (N(2, 22, 6) - .5)); nz = np.sqrt(np.clip(1 - d * d, 0, 1)); lit = np.clip(.30 + .52 * nz - .30 * x / 122, 0, 1); v = lit * .74 + (st - .5) * 1.25 + .10
    cols = [(6, 26, 38), (12, 46, 60), (20, 72, 86), (38, 108, 114), (74, 150, 148), (136, 200, 190), (226, 248, 240)]; k = np.digitize(v, [.16, .32, .47, .62, .76, .90]); ridge = (warp(mid, 6) > .76) & (long > .42); k = np.where(ridge, 6, k); k = np.where((d > .84) & (fine > .52), np.maximum(k, 5), k)
    A = np.zeros((H, W, 4), np.uint8)
    for q, c in enumerate(cols): A[k == q, :3] = c
    e = d + (fine - .5) * .30 + (mid - .5) * .22; al = np.select([e < .62, e < .80, e < .92, e < 1.0], [232, 206, 166, 104], 0); al = np.where((k == 6) & (al > 0), np.minimum(250, al + 34), al); A[..., 3] = al; return Image.fromarray(A, 'RGBA')
@fx('splash', (230, 150, 115, 138), [('fx', 9, 16, False)])
def splash(a, i, n):
    """a crown of water thrown up and outwards: drops that stretch into each other while they are close, and rain down at the end"""
    W, H, ax, ay = 230, 150, 115, 138; X, Y = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); t = (i + .6) / n; r = np.random.RandomState(11); F = np.zeros((H, W)); T_ = t * 1.05
    for q in range(120):
        sd = -1 if q % 2 else 1; vx = sd * (10 + 118 * r.rand() ** .8); vy = 96 + 210 * r.rand() * (1 - .45 * abs(vx) / 128); x0 = ax + sd * r.rand() * 26; R0 = 2.4 + 5.0 * r.rand() ** 2.4; dl = .16 * r.rand(); u = max(0, T_ - dl)
        for lagk, rk in ((0, 1), (.025, .86), (.05, .7), (.08, .54), (.115, .4)):      # a drop and the tail it drags
            w = max(0, u - lagk); px, py = x0 + vx * w, ay - (vy * w - 255 * w * w); 
            if py > ay + 2: continue
            rr = R0 * rk * (1 - .45 * t) * min(1, u * 7 + .2); F += np.minimum(3, (rr * rr / ((X - px) ** 2 + (Y - py) ** 2 + .6)) ** 2.2)
    g = np.clip(1 - np.abs((X - ax) / (26 + 78 * t)) ** 2, 0, 1) * 26 * np.sin(math.pi * min(1, t * 1.15)) ** .8 * (1 - .5 * t); F += np.clip((Y - (ay - g)) / 7, 0, 1.4) * (Y < ay + 3) * (t < .86)
    m = F > 1; A = np.zeros((H, W, 4), np.uint8); k = np.digitize(F * (.55 + .9 * (Y - ay + 120) / 120), [1.0, 4.0, 14.0, 60.0]); k = np.where(m, np.maximum(k, 1), 0); lum = X * 0 + (np.roll(F, 2, 0) < 1) * 1
    for q, c in ((1, (196, 236, 226)), (2, (136, 200, 190)), (3, (74, 150, 148)), (4, (34, 100, 110))): A[m & (k == q)] = (*c, 236 if q > 1 else 250)
    A[m & (lum > 0)] = (240, 252, 248, 252); return Image.fromarray(A, 'RGBA')
@fx('meteor', (110, 110, 55, 55), [('fx', 6, 14, True)])
def meteor(a, i, n):      # a boulder from hell, turning as it falls, split all over by fire
    s = Scene(1.0, 20, 10); m = Mats(dict(rock=('#0e0a0c', '#1e1518', '#342427', '#50383a', '#765552'), lava=('#d8400c', '#ff7a18', '#ffa83a', '#ffd870', '#fff6cc'), lava2=('#7a1c0a', '#a82c0c', '#d04812', '#ec6a1e', '#ff9a40'))); R = rz(-60.0 * i / n * 1) @ rx(0) if False else rz(-60.0 * i / n); s.group(9); s.ell(m('rock'), V(0, 0, 0), (35, 33, 34))
    for k in range(18): u = k * 2.4; zz = 1 - 2 * (k + .5) / 18; q = V(math.cos(u) * math.sqrt(1 - zz * zz), math.sin(u) * math.sqrt(1 - zz * zz), zz); s.ell(m('rock'), R @ q * 25, (14 + k % 4 * 2, 12 + k % 3 * 2, 13))
    def f(P, N): x, y, z = (P @ R).T; d = np.minimum(np.abs(np.sin(x * .085 + 1.7 * np.sin(y * .07) + z * .03)), np.abs(np.sin(y * .09 + 1.5 * np.sin(x * .06 + 2) + z * .05))); return np.where(d < .11, m('lava'), np.where(d < .24, m('lava2'), 0))
    s.tex.append(((s.g,), f)); s.under.append(disc([(50 + 2 * math.sin(i * 2.1), (255, 90, 20, 70)), (44, (255, 150, 50, 120))], V(0, 0, 0))); return render(s, m.l, 110, 110, 55, 55)


@fx('vbat', (92, 78, 46, 38), [('fly', 4, 18, True), ('latch', 4, 12, True)])
def vbat(anim, i, n):      # Jracula's own bats: small, black and red
    s, mats, _, _ = creatures.bat(anim, i, n, .66, dict(skin='#2c2632', belly='#6a2230', wing='#7e1626', wing2='#1a141e', ear='#c02840')); return render(s, mats, 92, 78, 46, 38)


@fx('vbat_v', (92, 78, 46, 38), [('fly', 4, 18, True), ('latch', 4, 12, True)])
def vbat_v(anim, i, n):      # ... and the white ones of his other look
    s, mats, _, _ = creatures.bat(anim, i, n, .66, dict(skin='#dfe4ec', belly='#ffffff', wing='#eef1f6', wing2='#a9b2c2', ear='#e8b8c0')); return render(s, mats, 92, 78, 46, 38)


@fx('dynamite', (30, 40, 15, 22), [('fly', 4, 16, True)])
def dynamite(a, i, n):      # what Jane's other look throws instead of a grenade
    import skins
    im = solid((30, 40, 15, 22), dict(skin='#ffffff', tnt=skins.TNT, fuse='#e8dcc0', spark_='#ffd860'), lambda s, m: skins.dynamite(s, m, V(0, -3, 0), V(0, 1, 0)), 15, 10); d = ImageDraw.Draw(im); g = np.random.RandomState(i)
    for k in range(6): an = k * 1.05 + g.rand(); q = 3 + 4 * g.rand(); x, y = 20.5 + math.cos(an) * q, 6 + math.sin(an) * q; d.rectangle((x, y, x + (k % 2), y + (k % 2)), fill=((255, 226, 110, 255), (255, 150, 50, 255), (255, 255, 235, 255))[k % 3])
    return im
@fx('bigbone', (76, 76, 38, 38), [('fly', 8, 20, True)])
def bigbone(a, i, n):      # the Grave Giant throws it: tumbling end over end
    import bosses; s = Scene(1.5, 20, 8); m = Mats(dict(bone=('#6f6455', '#a89b84', '#ddd2ba', '#eee6d2', '#fcf8ea'))); an = -2 * math.pi * i / n; bosses.bone(s, m, V(0, 0, 0), V(math.cos(an), math.sin(an), .12), 1.05); return render(s, m.l, 76, 76, 38, 38)
@fx('gust', (150, 150, 104, 75), [('fly', 8, 16, True)])
def gust(a, i, n):      # a howl you can see: three bent walls of pressed air, one behind the other, torn at the ends, with streaks trailing after them
    X, Y = grid(150, 150); x, y = X - 104, Y - 75; ph = 2 * math.pi * i / n; F = np.zeros_like(x)
    for k, (dx, R, w, amp) in enumerate(((30, 70, 6.5, 1.0), (4, 60, 5.0, .74), (-20, 49, 4.0, .56))):
        d = np.hypot(x - dx + R, y * 1.02) - R; th = np.abs(np.arctan2(y, x - dx + R)) ; wob = 2.2 * np.sin(np.arctan2(y, x - dx + R) * 9 + ph * (1 if k % 2 else -1) + k); lim = 1.06 - k * .1 + .08 * np.sin(ph + k * 2)
        F = np.maximum(F, amp * np.clip(1 - np.abs(d + wob) / w, 0, 1) * np.clip((lim - th) * 5, 0, 1) + amp * .34 * np.clip(1 + (d + wob) / 26, 0, 1) * (d + wob < 0) * np.clip((lim - .12 - th) * 4, 0, 1))
    r = np.random.RandomState(4)
    for k in range(6): t = (i / n + r.rand()) % 1; y0 = ((k + .5) / 6 - .5) * 84; L_ = 30 + r.rand() * 18; u = (8 - abs(y0) * .5 - t * 46 - x) / L_; w = (4.6 - 1.4 * t) * np.where(u < 0, np.sqrt(np.clip(1 - (u / .2) ** 2, 0, 1)), np.clip(1 - u, 0, 1) ** .8); F = np.where((u > -.2) & (u < 1) & (np.abs(y - y0 - 1.6 * np.sin(u * 3 + k)) < w), np.maximum(F, .30 * (1 - .5 * t)), F)      # tongues of dust torn along behind it
    return bands(F, [(150, 158, 196), (178, 186, 216), (208, 214, 234), (236, 240, 250), (255, 255, 255)], (.13, .26, .42, .62, .82), (54, 96, 148, 205, 240))
@fx('babydrake', (84, 72, 42, 38), [('fly', 8, 16, True), ('spit', 5, 15, False)])
def babydrake(a, i, n): s, mats, _, _ = creatures.babydrake(a, i, n); return render(s, mats, 84, 72, 42, 38)
@fx('drakefire', (84, 44, 60, 22), [('fly', 8, 18, True)])
def drakefire(a, i, n): return L.fireball(84, 44, 60, 22, 10.5, 40, i, n, 5, soft=True)
@fx('kunaiground', (52, 44, 30, 37), [('stand', 1, 1, True)])
def kunaiground(a, i, n):      # stuck in the ground at a slant, ring up; the point is under the soil
    def B(s, m): import juno; v = norm(V(.62, -.78, 0)); juno.kunai(s, m, V(0, 0, 0) - v * 21, v, norm(V(.78, .62, .35)), 30)
    im = solid((52, 44, 30, 37), KN, B); A = np.array(im); A[38:] = 0; return Image.fromarray(A, 'RGBA')
@fx('bullet', (30, 12, 20, 6), [('fly', 1, 1, True)])
def bullet(a, i, n, pal=None):
    X, Y = grid(30, 12); F = np.clip(1.25 - np.hypot((X - 21) / np.where(X < 21, 19, 6), (Y - 6) / 4.2), 0, 1) * 1.1; return bands(F, pal or GOLD, (.2, .34, .5, .68, .84))
@fx('bullet_grey', (30, 12, 20, 6), [('fly', 1, 1, True)])      # Jane's bullets: grey, golden during her Ultimate (`bullet`), blue during the one of her other look
def bulletgrey(a, i, n): return bullet(a, i, n, BGREY)
@fx('bullet_blue', (30, 12, 20, 6), [('fly', 1, 1, True)])
def bulletblue(a, i, n): return bullet(a, i, n, BBLUE)
def rockm(s, m):
    s.group(1.4); s.ell(m('rock'), V(0, 0, 0), (7.4, 6.2, 6.8)); s.ell(m('rock'), V(3.4, 2.6, -2.6), (4.6, 4.2, 4.6)); s.ell(m('rock'), V(-3.6, 1.6, -1.4), (4.2, 5, 4)); s.ell(m('rock'), V(1, -3.4, -2), (5, 3.4, 4))
@fx('rock', (24, 24, 12, 12), [('fly', 1, 1, True)])
def rock(a, i, n): return solid((24, 24, 12, 12), dict(skin='#ffffff'), rockm, 20, 15)
@fx('grenade', (22, 26, 11, 14), [('fly', 1, 1, True)])
def gren(a, i, n):
    def B(s, m):
        s.group(); s.ell(m('ol'), V(0, 0, 0), (6, 7.2, 6)); g = s.g; s.tex.append(((g,), lambda P, N: np.where((np.mod(P[:, 1] + 1, 4) < 1.3) | (np.mod(P[:, 0] + 6, 4) < 1.2), -2, 0))); s.group(); s.cone(m('gunm'), V(0, 6.4, 0), V(0, 9.6, 0), 2.4); s.group(); s.chain(m('gold'), [V(1, 9.6, 0), V(6, 8, 0), V(7, 3, 0)], [1.1, 1.1, 1])
    return solid((22, 26, 11, 14), dict(skin='#ffffff', ol='#5f8a3c'), B, 15, 10)
@fx('bandage', (22, 20, 11, 10), [('fly', 1, 1, True)])
def bandage(a, i, n):
    def B(s, m): s.group(); s.ell(m('b'), V(0, 0, 0), (7, 6.2, 6.4)); g = s.g; s.tex.append(((g,), lambda P, N: np.where(np.mod(P[:, 1] + P[:, 0] * .5, 3.6) < 1.15, -2, 0))); s.group(); s.cone(m('b'), V(-5, 1, 0), V(-9, -4, 0), 1.6, .8)
    return solid((22, 20, 11, 10), dict(skin='#ffffff', b=('#6e5f44', '#a3916a', '#d3c193', '#e4d6ae', '#f3ead0')), B)
@fx('fireball', (76, 44, 52, 22), [('fly', 8, 18, True)])
def fireball(a, i, n): return L.fireball(76, 44, 52, 22, 11, 40, i, n, 3, soft=True)
@fx('fireball_big', (208, 124, 142, 64), [('fly', 10, 18, True)])
def fireball_big(a, i, n): return L.fireball(208, 124, 142, 64, 34, 112, i, n, 7, soft=True)
@fx('bolt', (92, 44, 62, 22), [('fly', 8, 24, True)])
def bolt(a, i, n):      # an arcane dart: a blinding star at the tip, two ribbons of light winding round the shaft, glitter in its wake
    X, Y = grid(92, 44); t = i / n; cx, cy = 62, 22; F = np.zeros((44, 92)); back = np.clip((cx - X) / 56, 0, 1); on = X <= cx + 2
    shaft = np.clip(1.15 - np.abs(Y - cy) / (3.4 * (1 - back) ** .8 + .2), 0, 1) * on; F = np.maximum(F, shaft * (1 - back) ** .35)
    G = np.zeros_like(F)
    for s in (0, math.pi):
        yy = cy + np.sin(back * 9.5 + 2 * math.pi * t + s) * 8.6 * np.sin(np.clip(back * 1.15 + .06, 0, 1) * math.pi) ** .8; z = np.cos(back * 9.5 + 2 * math.pi * t + s); G = np.maximum(G, np.clip(1.25 - np.abs(Y - yy) / (1.9 + .7 * z), 0, 1) * (.62 + .30 * z) * on * (back < .98) * (1 - back * .5))
    th = np.arctan2(Y - cy, X - cx); r = np.hypot(X - cx, Y - cy); pul = 1 + .16 * math.sin(4 * math.pi * t); star = np.clip(1.5 * (1 - r / (pul * (6.8 + 9.5 * np.abs(np.cos(th * 2)) ** 14 + 5.5 * np.abs(np.cos(th * 2 + math.pi / 2)) ** 18))), 0, 1); F = np.maximum(F, star)
    H = np.maximum(F, G * .9); im = L.stack(L.aura(H, (70, 110, 255), 7, ((.05, 24), (.13, 34))), L.ramp(G, 'arcane', (90, 130, 170, 210, 240), out=False), L.ramp(F, 'ice', (100, 160, 215, 255, 255), out=False)); r_ = np.random.RandomState(5); D = []
    for k in range(13): ph = (r_.rand() + t) % 1; q = r_.rand() - .5; tw = math.sin(ph * 20 + k) > -.2; D.append((cx - 4 - 54 * ph, cy + q * (8 + 24 * ph), 2 if ph < .35 else 1, [(255, 255, 255), (190, 236, 255), (232, 190, 255)][k % 3], 255 if tw else 0))
    return L.dots(im, D)
@fx('holybolt', (88, 44, 60, 22), [('fly', 8, 20, True)])
def holybolt(a, i, n):      # Jerome's free shot: a small cross of light with a tail that tears into short streaks
    X, Y = grid(88, 44); t = i / n; cx, cy = 60, 22; x, y = X - cx, Y - cy; r = np.hypot(x, y); back = np.clip(-x / 52, 0, 1); pul = 1 + .10 * math.sin(2 * math.pi * t)
    arm = lambda u, v, l, w: np.clip(1.3 - np.maximum(np.abs(u) / l, np.abs(v) / (w * (1 - .45 * np.clip(np.abs(u) / l, 0, 1)))) , 0, 1); cross = np.maximum(np.where(x < 0, arm(x, y, 13, 3.4), arm(x, y, 8.5, 3.4)), arm(y, x - 2, 9.6 * pul, 3.2)); F = np.maximum(cross * 1.15, np.clip(1.5 - r / 5.4, 0, 1))
    br = noise(X * .12 + i * 1.05 * 1.6, Y * .42, 3); tail = np.clip(1.2 - np.abs(y) / (6.6 * (1 - back) ** .7 + .3), 0, 1) * (x < 4) * (back < .97) * (br > .20 + .26 * back) * (1 - .4 * back)
    im = L.stack(L.aura(np.maximum(F, tail * .8), (255, 214, 84), 7, ((.05, 26), (.14, 40))), L.ramp(tail * .9, "holy", (150, 185, 215, 240, 255), out=False), L.ramp(F, "holy")); q = np.random.RandomState(3); D = []
    for k in range(9): ph = (q.rand() + t) % 1; w = q.rand() - .5; D.append((cx - 6 - 48 * ph, cy + w * (10 + 22 * ph), 2 if ph < .4 else 1, [(255, 255, 255), (255, 240, 160), (255, 208, 78)][k % 3], 255 if math.sin(ph * 18 + k) > -.3 else 0))
    return L.dots(im, D)
@fx('sigil', (168, 168, 84, 84), [('open', 6, 16, False), ('turn', 8, 12, True)])
def sigil(a, i, n):      # Jerome calls the Holy Spirit: a wheel of light stands up behind him. Two rings with signs running round between them, an eight-pointed star, rays breaking out of the rim
    X, Y = grid(168, 168); x, y = X - 83.5, Y - 83.5; r = np.hypot(x, y); th = np.arctan2(y, x); o = [.22, .46, .70, .88, 1.04, 1][i] if a == 'open' else 1; t = (i / n if a == 'turn' else (i - 6) / 8) * math.pi / 4; R = 62 * o
    line = lambda v, w: np.clip(1.25 - np.abs(v) / w, 0, 1); F = np.maximum(line(r - R, 2.3), line(r - R * .74, 1.7) * .9)
    q = np.mod((th - t) / (2 * math.pi) * 24, 24); k = np.floor(q).astype(int); u = (q - k - .5) * R * .87 * 2 * math.pi / 24; v = r - R * .87      # the signs: one of six in every field
    S = [np.maximum(line(u, 1.3) * (np.abs(v) < 4.6), line(v - 1.6, 1.3) * (np.abs(u) < 3)), np.maximum(line(np.abs(u) - 2.4, 1.1) * (np.abs(v) < 4), line(v, 1.1) * (np.abs(u) < 3)), line(np.hypot(u, v) - 2.8, 1.2), np.maximum(line(u - v * .6, 1.3), line(u + v * .6, 1.3)) * (np.abs(v) < 4.4), np.maximum(line(v - 3.4, 1.1) * (np.abs(u) < 3), line(u, 1.2) * (np.abs(v) < 4)), np.maximum(line(np.abs(v) - 3.2, 1.1) * (np.abs(u) < 2.8), line(u + 2.2, 1.1) * (np.abs(v) < 4))]
    if o > .5: F = np.maximum(F, np.choose(k % 6, S) * .86 * (np.abs(v) < 6))
    for d in (0, math.pi / 4):      # two squares, one turned against the other
        c_, s_ = math.cos(d - t * 1.0), math.sin(d - t * 1.0); a_, b_ = x * c_ + y * s_, -x * s_ + y * c_; F = np.maximum(F, line(np.maximum(np.abs(a_), np.abs(b_)) - R * .52, 1.5) * .74)
    ray = np.clip(1 - (r - R - 1) / (18 * o * (.62 + .38 * np.cos(th * 8 - t * 8) ** 2)), 0, 1) * (r > R) * (np.abs(np.cos(th * 8 - t * 8)) ** 9); F = np.maximum(F, ray * .72); core = np.clip(1 - r / (R * 1.02), 0, 1) ** .6 * .34
    im = L.stack(L.aura(np.where(r < R, 1., 0) if o > .3 else F, (255, 214, 90), 6, ((.10, 26), (.5, 44))), L.ramp(F, 'holy', (150, 190, 225, 245, 255), out=False, clean=1)); D = []; g = np.random.RandomState(6)
    for j in range(14): b = g.rand() * 6.283 + t; z = (g.rand() + (i / n)) % 1; D.append((84 + math.cos(b) * (R + 4 + 14 * z), 84 + math.sin(b) * (R + 4 + 14 * z), 2 if z < .5 else 1, [(255, 255, 255), (255, 240, 160), (255, 208, 78)][j % 3], 255 if z < .9 else 0))
    return L.dots(im, D)
@fx('tornado', (150, 196, 75, 182), [('fx', 8, 18, True)])
def tornado(a, i, n):      # Jones' wind: a funnel of torn rings, wide at the top and bent, with dust and leaves flying round it
    X, Y = grid(150, 196); t = i / n; F = np.zeros_like(X); y = (182 - Y) / 172.0; c = 75 + 11 * np.sin(y * 4.2 - 2 * math.pi * t) * np.clip(y, 0, 1); R = 7 + 48 * np.clip(y, 0, 1) ** 1.35; u = (X - c) / R; on = (y > 0) & (y < 1)
    body = np.clip(1.15 - np.abs(u), 0, 1) * on; th = np.arcsin(np.clip(u, -1, 1))
    for q, (sp, w, k) in enumerate(((9.5, .30, 1), (6.2, .42, -.6))): b = np.sin(y * sp * 6.283 - th * 1.5 * k - 2 * math.pi * t * (2 if q == 0 else 1) + q * 2 + 1.4 * noise(X * .05 + q * 9, Y * .09, 5)); F = np.maximum(F, np.clip((b - w) * 1.7, 0, 1) * np.clip(1.25 - np.abs(u) ** 2.2, 0, 1) * (np.abs(u) < 1.12) * on)
    F = np.maximum(F * (.55 + .45 * np.abs(u)), body * .20) * np.clip((1 - y) * 9, 0, 1); im = bands(F, [(120, 134, 170), (156, 176, 206), (196, 214, 232), (228, 240, 250), (255, 255, 255)], (.10, .28, .44, .62, .80), (70, 150, 200, 235, 255)); g = np.random.RandomState(8); D = []
    for k in range(22):
        h = g.rand(); p = 6.283 * (g.rand() + t * (1 + k % 2)); rr = (12 + 50 * h ** 1.3) * 1.12; D.append((75 + 11 * math.sin(h * 4.2 - 6.283 * t) * h + math.cos(p) * rr, 182 - 170 * h + math.sin(p) * rr * .22, 2 + k % 2, [(236, 244, 252), (150, 128, 92), (120, 168, 84)][k % 3], 255 if math.sin(p) > -.35 else 120))
    return L.dots(im, D)
@fx('hammer', (64, 64, 32, 32), [('fly', 8, 11, True)])
def hammer(a, i, n):      # the Enchanted Hammer: a war hammer of white steel and gold with a cross on its face, turning as it flies
    def B(s, m):
        T = rz(-360.0 * i / n) ; p = lambda x, y, z=0: T @ V(x, y - 5, z); s.group(.8); s.cone(m('wood'), p(0, -15), p(0, 9), 2.0); [s.cone(m('gold'), p(0, y), p(0, y + 2.2), 2.7) for y in (-9, -3, 3)]; s.group(); s.ell(m('gold'), p(0, -16.4), (3, 3, 3))
        s.group(); s.box(m('steel'), p(0, 14), (9.6, 6.4, 6), T, rd=1.2); [s.box(m('gold'), p(q * 10.6, 14), (1.9, 7.6, 7), T, rd=1) for q in (-1, 1)]; s.group(); s.box(m('gold'), p(0, 14, -6.6), (4.4, 1.2, .8), T, rd=.3); s.box(m('gold'), p(0, 14, -6.6), (1.2, 4.4, .8), T, rd=.3)
    return _halo(solid((64, 64, 32, 32), dict(wood=('#4a2c1a', '#7a4a2a', '#a06a3c', '#c08c58', '#dcb488'), gold=ANKH['g'], steel=('#7a86a8', '#a8b6d2', '#d6e0f0', '#f2f6ff', '#ffffff')), B, 14, 8), (255, 236, 150), 5, ((.12, 34), (.34, 60)))
RUBY = ('#4a0414', '#8e0a24', '#d8203c', '#ff5a6a', '#ffd0d0')
def _gem(s, m, c, R, h, sp, k='gem'):      # a long cut crystal: six sides, a point above and below
    c = V(*c); Q = [V(math.cos(sp + q * math.pi / 3) * R, 0, math.sin(sp + q * math.pi / 3) * R) for q in range(6)]; up, dn = V(0, h * .30, 0), V(0, -h * .42, 0)
    for q in range(6): a, b = Q[q], Q[(q + 1) % 6]; s.group(.5); s.quad(m(k), c + a + up, c + b + up, c + b + dn, c + a + dn, .5); s.tri(m(k), c + a + up, c + b + up, c + V(0, h, 0), .5); s.tri(m(k), c + a + dn, c + b + dn, c + V(0, -h, 0), .5)
@fx('redstone', (44, 58, 22, 29), [('fx', 8, 8, True)])
def redstone(a, i, n): im = solid((44, 58, 22, 29), dict(gem=RUBY), lambda s, m: _gem(s, m, (0, 0, 0), 7.6, 17, i / n * math.pi / 3), 0, 10); return _star(im, 16, 18, 3.6 + 1.6 * math.sin(6.283 * i / n), (255, 236, 236))
@fx('redshard', (26, 26, 13, 13), [('fx', 6, 12, True)])
def redshard(a, i, n): return solid((26, 26, 13, 13), dict(gem=RUBY), lambda s, m: (s.group(.5), s.tri(m('gem'), rz(60 * i) @ V(-5, -6, 0), rz(60 * i) @ V(5, -2, 2), rz(60 * i) @ V(0, 8, 0), 1.4)), 20 * i, 10)
def _dreamer():
    m, F = sheets.load('enemies', 'abyss_boss'); im = F['stand'][0]; M = Image.new('L', im.size, 0); ImageDraw.Draw(M).polygon([(149, 66), (145, 54), (149, 41), (157, 31), (172, 25), (190, 27), (203, 36), (209, 48), (212, 62), (213, 80), (214, 104), (213, 137), (205, 140), (190, 143), (183, 136), (175, 122), (169, 104), (164, 84), (152, 78)], fill=255); o = Image.new('RGBA', im.size); o.paste(im, (0, 0), M); return o
@fx('dreamhead', (96, 144, 48, 72), [('fx', 1, 1, True)])
def dreamhead(a, i, n): return _dreamer().crop((134, 16, 230, 160))
@fx('dreameyes', (96, 144, 48, 72), [('fx', 1, 1, True)])
def dreameyes(a, i, n):      # his two eyes cut out of that very picture: on their own they hang over the fighter, and the head appears round them
    A = np.array(dreamhead(a, i, n)); c = A.astype(int); on = (A[..., 3] > 0) & (c[..., 0] > 190) & (c[..., 1] > 150) & (c[..., 0] - c[..., 2] > -8); from scipy.ndimage import label; lab, k = label(on, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; keep = np.isin(lab, np.argsort(sz)[-2:]); A[~keep] = 0; return Image.fromarray(A, 'RGBA')
@fx('boltburst', (108, 100, 54, 50), [('fx', 8, 24, False)])
def boltburst(a, i, n):      # where an energy bolt lands: a star flare, a broken ring of light and shooting glitter
    X, Y = grid(108, 100); u = i / (n - 1); x, y = X - 54, Y - 50; r = np.hypot(x, y); th = np.arctan2(y, x); R = [20, 34, 40, 38, 32, 24, 14, 6][i]
    s = np.clip(1.6 * (1 - r / (R * (.24 + .76 * np.abs(np.cos(th * 2 + .35)) ** 26 + .46 * np.abs(np.sin(th * 2 + .35)) ** 26 + .22 * np.abs(np.cos(th * 4)) ** 12))), 0, 1); rr = 8 + 38 * (1 - (1 - u) ** 2.2); br = noise(th * 2.4 + 9, np.full_like(r, i * .8), 3); ring = np.clip(1.15 - np.abs(r - rr) / (4.4 * (1 - u) + .5), 0, 1) * (br > .30 + .35 * u) * (1 - .45 * u)
    F = np.maximum(s, ring * .8); im = L.stack(L.aura(F, (84, 110, 255), 7, ((.05, 24), (.13, 34))), L.ramp(ring * .9, 'arcane', (80, 120, 165, 205, 240), out=False), L.ramp(s, 'ice', (90, 150, 210, 255, 255), out=False)); r_ = np.random.RandomState(2); D = []
    for k in range(20): a_ = r_.rand() * 6.283; v = 22 + 32 * r_.rand(); z = (u + .08) ** .6; D += [(54 + math.cos(a_) * v * (z - .05 * j), 50 + math.sin(a_) * v * (z - .05 * j), 2 if j == 0 and u < .6 else 1, [(255, 255, 255), (170, 226, 255), (214, 160, 255)][(k + j) % 3], 255 if u < .92 else 0) for j in range(3)]
    return L.dots(im, D)
@fx('particle', (56, 48, 32, 24), [('fly', 8, 16, True)])
def orb(a, i, n):      # a cursed soul: a pale core inside green ghost fire
    return L.fireball(56, 48, 34, 24, 10, 26, i, n, 11, 'soul', (40, 220, 150))
@fx('depthorb', (64, 64, 32, 32), [('fly', 8, 14, True)])
def abyss(a, i, n):      # the drowned god's homing eye: swirling water-light round a slit pupil
    X, Y = grid(64, 64); t = i / n; x, y = X - 32, Y - 32; r = np.hypot(x, y); th = np.arctan2(y, x); sw = np.sin(th * 3 + r * .42 - 2 * math.pi * t); F = np.clip(1.32 - r / (12.4 + 1.5 * sw), 0, 1); arms = np.clip(1.05 - np.abs(np.mod(th / (2 * math.pi) * 4 + r * .075 - t, 1) - .5) * 4.6, 0, 1) * np.clip(1.5 - np.abs(r - 15) / 7, 0, 1) * (r < 24); F = np.maximum(F * .86, arms * .66)
    im = L.stack(L.aura(F, (40, 230, 180), 5), L.ramp(F, 'soul')); A = np.array(im); A[(np.abs(x) / 2.2 + (np.abs(y) / 7.4) ** 1.6 < 1)] = (6, 30, 30, 255); A[(np.abs(x + .5) < 1) & (np.abs(y + 3) < 1.2)] = (255, 255, 255, 255); return Image.fromarray(A, 'RGBA')
# ------------------------------------------------------------------------------------------------ pickups (anchor = bottom)
@fx('ammo', (34, 36, 17, 33), [('idle', 1, 1, True)])
def ammo(a, i, n):
    def B(s, m):
        s.group(1); s.box(m('l'), V(0, 11, 0), (10, 10, 6), rd=3); s.group(); s.box(m('d'), V(0, 17, -.6), (11, 5.6, 6.6), rd=2.4); s.group(); s.box(m('gold'), V(0, 13, -7), (2.6, 2.6, 1), rd=.8); s.group(); s.chain(m('d'), [V(-6, 21, 0), V(-4, 27, 0), V(4, 27, 0), V(6, 21, 0)], [1.3] * 4)
    return solid((34, 36, 17, 33), dict(skin='#ffffff', l='#8a5a30', d='#6b4426'), B, 18, 14)
@fx('mana', (34, 40, 17, 37), [('idle', 4, 6, True)])
def mana(a, i, n):
    def B(s, m):
        t = i * math.pi / 2; c = V(0, 17, 0); s.group(); R = ry(20 + i * 22.5)
        for sg in (1, -1):
            for q in range(4): A = R @ V(8 * math.cos(q * math.pi / 2), 0, 8 * math.sin(q * math.pi / 2)); B_ = R @ V(8 * math.cos((q + 1) * math.pi / 2), 0, 8 * math.sin((q + 1) * math.pi / 2)); s.tri(m('c'), c + A, c + B_, c + V(0, 13 * sg, 0), .6)
        s.under.append(__import__('cast').disc([(16, (80, 160, 255, 50)), (12, (120, 200, 255, 80))], c))
    return solid((34, 40, 17, 37), dict(skin='#ffffff', c=('#1f46a8', '#3f86e8', '#7cc4ff', '#c4e8ff', '#ffffff')), B, 0, 12)
@fx('blood', (30, 38, 15, 35), [('idle', 1, 1, True)])
def blood(a, i, n):
    def B(s, m): s.group(1); s.box(m('b'), V(0, 13, 0), (8.6, 11.5, 4.4), rd=3.6); s.group(); s.box(m('w'), V(0, 13, -4), (5.2, 5.6, 1), rd=1); s.group(); s.box(m('b'), V(0, 13, -5.4), (1.4, 3.6, .7), rd=.3); s.box(m('b'), V(0, 13, -5.4), (3.6, 1.4, .7), rd=.3); s.group(); s.cone(m('w'), V(0, 24, 0), V(0, 28, 0), 2.2)
    return solid((30, 38, 15, 35), dict(skin='#ffffff', b=('#4c0a18', '#8a1424', '#c2283a', '#dc4c54', '#f0807c'), w='#f0ece4'), B, 14, 10)
@fx('heart', (34, 34, 17, 31), [('idle', 4, 6, True)])
def heart(a, i, n):
    def B(s, m):
        k = [1, 1.06, 1.1, 1.04][i]; c = V(0, 15, 0); s.group(2)
        for z in (-1, 1): s.ell(m('h'), c + V(z * 5.2, 4.4, 0) * k, (6.6 * k, 6.4 * k, 5 * k), rz(z * -18)); s.cone(m('h'), c + V(z * 6.2, 2.4, 0) * k, c + V(0, -9.4, 0) * k, 5.2 * k, 1.0)
        s.ell(m('h'), c, (6 * k, 6 * k, 5 * k))
    return solid((34, 34, 17, 31), dict(skin='#ffffff', h=('#6a0c20', '#a8182c', '#e0344a', '#f4687a', '#ffb4bc')), B)
# ------------------------------------------------------------------------------------------------ hits, puffs, fire
@fx('spark', (76, 72, 38, 36), [('fx', 6, 22, False)])
def spark(a, i, n):      # a blow landing: a hot flash, needles of light, flying sparks that fall
    X, Y = grid(76, 72); u = i / (n - 1); x, y = X - 38, Y - 36; r = np.hypot(x, y); th = np.arctan2(y, x); R = [22, 34, 30, 22, 12, 5][i]; r_ = np.random.RandomState(9); N = np.zeros_like(r)
    for k in range(9): a_ = k * .698 + r_.uniform(-.25, .25); q = r_.uniform(.55, 1.0); d = np.abs(np.angle(np.exp(1j * (th - a_)))); N = np.maximum(N, np.clip(1.25 - r / (R * q) - d * r / (3.0 * (1 - .55 * u)), 0, 1) * (r > [0, 0, 7, 12, 14, 0][i]))
    F = np.maximum(N, np.clip(1.35 - r / ([9, 8, 5, 2.4, .5, .1][i]), 0, 1)); im = L.stack(L.aura(F, (255, 190, 70), 3.4), L.ramp(F, 'gold')); D = []
    for k in range(14):
        a_ = r_.uniform(0, 6.283); v = r_.uniform(16, 34); z = (u + .1) ** .55
        for j in range(3): q = max(0, z - .07 * j); D.append((38 + math.cos(a_) * v * q, 36 + math.sin(a_) * v * q + 14 * u * u, 1 + (j == 0 and k % 3 == 0 and u < .7), L.R8['gold'][max(1, 4 - j - int(2 * u))], 255 if u < .95 else 0))
    return L.dots(im, D)
def smoke_cloud(w, h, cx, cy, i, n, seed, R, k_, rise, name='smoke', sq=.62, full=235):
    X, Y = grid(w, h); u = i / (n - 1); e = 1 - (1 - min(1, u + .14)) ** 2.4; r_ = np.random.RandomState(seed); B = []
    for k in range(k_): a_ = k / k_ * 6.283 + r_.uniform(-.3, .3); d = r_.uniform(.45, 1); q = r_.uniform(.75, 1.2); B.append((cx + math.cos(a_) * R * d * (.35 + .80 * e), cy + math.sin(a_) * R * d * sq * (.35 + .80 * e) - rise * e * q, R * (.16 + .13 * e) * q, R * (.15 + .12 * e) * q, .9 * (1 - u) ** .5))
    T = L.fbm(X / (R * .34), Y / (R * .30) + u * 1.2, seed); lit = np.clip((cy - Y) / R * .32 + (cx - X) / R * .14, -.22, .26); T = L.hard(T); F = np.clip(L.puffs(X, Y, B) * 1.05 - (.26 + .44 * u) * (1 - T), 0, 1); al = [int(q * (1 - .45 * u)) for q in (full,) * 5]
    G = np.where(F > .10, np.clip(F * .74 + lit * 1.2 + .08, .15, 1), 0); return L.ramp(G, name, al)
@fx('poof', (110, 96, 55, 70), [('fx', 9, 18, False)])
def poof(a, i, n): return smoke_cloud(110, 96, 55, 60, i, n, 4, 34, 13, 18)
@fx('redpoof', (150, 128, 75, 100), [('fx', 10, 15, False)])
def redpoof(a, i, n):      # Juno's vanishing trick: a flat, dusky red cartoon cloud: big round lobes, two soft tones, eaten away from the inside as it drifts up
    u = i / (n - 1); e = 1 - (1 - min(1, u + .16)) ** 2.6; Y, X = np.mgrid[0:128, 0:150].astype(float); L_ = []
    for k in range(9): t = k / 9 * 6.283 + .35; q = (1, .84, 1.12)[k % 3]; L_.append((75 + math.cos(t) * 45 * (.35 + .72 * e), 76 + math.sin(t) * 27 * (.35 + .72 * e) - 16 * e, (12 + 9 * e) * q))
    L_ += [(75, 74 - 18 * e, 16 + 10 * e), (56, 80 - 12 * e, 12 + 8 * e), (95, 80 - 13 * e, 12 + 8 * e), (75, 92 - 6 * e, 13 + 7 * e)]
    S = np.zeros((128, 150), bool); lit = np.zeros_like(S); hot = np.zeros_like(S)
    for x, y, r in L_: d = np.hypot(X - x, Y - y); S |= d < r; f = np.hypot(X - x - r * .22, Y - y - r * .30) > r * .92; lit = np.where(d < r, f & (Y < y + r * .35), lit); hot = np.where(d < r, f & (np.hypot(X - x - r * .42, Y - y - r * .55) > r * 1.22), hot)
    T = L.hard(L.fbm(X / 19, Y / 15 + u * 1.1, 7)); D = np.hypot((X - 75) / 60, (Y - 66 + 14 * e) / 44); S &= T + .35 * D > (u - .12) * 1.45; fat = np.pad(S, 1); fat = fat[:-2, 1:-1] | fat[2:, 1:-1] | fat[1:-1, :-2] | fat[1:-1, 2:]
    im = np.zeros((128, 150, 4), np.uint8); al = int(238 - 90 * u); im[fat] = (52, 12, 24, al); im[S] = (132, 34, 46, al); im[S & lit] = (168, 58, 64, al); im[S & hot] = (204, 104, 102, al); return Image.fromarray(im, 'RGBA')
@fx('puff', (56, 40, 28, 28), [('fx', 7, 16, False)])
def puff(a, i, n): return smoke_cloud(56, 40, 28, 26, i, n, 6, 17, 8, 9, sq=.4)
@fx('dust', (120, 74, 60, 62), [('fx', 9, 16, False)])
def dust(a, i, n): return smoke_cloud(120, 74, 60, 54, i, n, 8, 38, 13, 20, 'dust', .34)
def boom(R):
    q = L.blast(R, 0, 11, R)[1:]
    @fx('boom_%d' % R, (q[0], q[1], int(q[2]), int(q[3])), [('fx', 11, 18, False)])
    def f(a, i, n): return L.blast(R, i, n, R)[0]
boom(48); boom(84); boom(112)
@fx('flame', (34, 44, 17, 39), [('fx', 8, 14, True)])
def flame(a, i, n):
    F, X, Y = L.column(34, 44, 17, 37, 34, 10.5, i, n, 5, True); im = L.stack(L.aura(F, (255, 96, 24), 4, ((.06, 26), (.16, 40))), L.ramp(F, 'fire', (96, 140, 180, 212, 240), SOFT_TH, out=False)); r_ = np.random.RandomState(3); D = []
    for k in range(4): ph = (r_.rand() + i / n) % 1; D.append((17 + (r_.rand() - .5) * 18 + 3 * math.sin(ph * 7 + k), 32 - 30 * ph, 1, L.R8['fire'][3 if ph < .5 else 1], 255))
    return L.dots(im, D)
SOFT = (62, 96, 126, 150, 178); SOFT_TH = (.10, .27, .48, .70, .88)      # see-through fire: the outer flames let most of the picture through, only the heart is nearly solid
@fx('ember', (48, 62, 24, 55), [('fx', 10, 15, True)])
def ember(a, i, n):      # what Flamewalker leaves on the ground
    F, X, Y = L.column(48, 62, 24, 53, 44, 14, i, n, 5, True); im = L.stack(L.aura(F, (255, 96, 24), 4, ((.05, 22), (.14, 34))), L.ramp(F * (.74 + .20 * np.clip(1 - np.abs(X - 24) / 9, 0, 1)), 'fire', SOFT, SOFT_TH, out=False)); im_ = np.array(im); im_[..., 3] = (im_[..., 3] * np.clip((56 - Y) / 9, 0, 1)).astype(np.uint8); im = Image.fromarray(im_, 'RGBA'); r_ = np.random.RandomState(3); D = []
    for k in range(6): ph = (r_.rand() + i / n) % 1; D.append((24 + (r_.rand() - .5) * 24 + 3 * math.sin(ph * 7 + k), 48 - 42 * ph, 1, L.R8['fire'][3 if ph < .5 else 2], int(230 * (1 - ph * .7))))
    return L.dots(im, D)
@fx('flameaura', (200, 250, 100, 226), [('back', 10, 17, True), ('front', 10, 17, True)])
def flameaura(a, i, n):
    """Demon's Fury: a blaze standing round the whole body. Tongues of flame are born at the feet, race up the sides, curl outwards and meet in a crown of spikes over the head; hollow and see-through, so whoever wears it stays visible"""
    import cv2
    w, h, ax, ay = 200, 250, 100, 226; X, Y = grid(w, h); t = i / n; r = np.random.RandomState(21 if a == 'back' else 5); F = np.full((h, w), -99.); H_ = lambda v: 39 * float(np.interp(v, [-.06, 0, .08, .30, .58, .82, 1.0, 1.15], [.45, .72, .92, 1.0, .88, .58, .22, 0]))
    def blob(x, y, q): nonlocal F; F = np.maximum(F, q - np.hypot(X - x, (Y - y) * .92))
    def tongue(x0, v0, x1, v1, wd, bend, ph):      # a curved, pointed flame from (x0, v0) to (x1, v1); v = height in body lengths
        for q in np.linspace(0, 1, 15): c = math.sin(q * math.pi) * bend; blob(ax + x0 + (x1 - x0) * q + c + 2.2 * math.sin(ph + q * 5) * q, ay - (v0 + (v1 - v0) * q) * 172, wd * (1 - q) ** .82 + .4)
    if a == 'back':
        for v in np.linspace(-.03, .92, 26):      # the body of the fire
            for z in np.linspace(-1, 1, 7): blob(ax + z * max(0, H_(v) - 9), ay - v * 172, 11)
        for k in range(20):
            ph = (k * .618 + t) % 1; s_ = 1 if k % 2 else -1; v0 = -.05 + .84 * ph; L_ = r.uniform(.22, .36) * (.55 + .8 * math.sin(math.pi * min(1, ph * 1.1 + .12))); out = r.uniform(18, 40) * math.sin(math.pi * min(1, .15 + ph * .9)); wd = r.uniform(9, 13) * min(1, ph * 5 + .3) * (1 - max(0, ph - .72) * 2.2)
            if wd > 1.5: tongue(s_ * (H_(v0) - 7), v0, s_ * (H_(v0 + L_) + out), v0 + L_, wd, s_ * r.uniform(6, 15), ph * 6 + k)
        for k in range(9):      # the crown
            x = (k - 4) * 9.5 + r.uniform(-2, 2); q = .5 + .5 * math.sin(2 * math.pi * (t + k * .37)); top = 1.24 - abs(k - 4) * .085 + .15 * q; tongue(x * .9, .70 - abs(k - 4) * .035, x * 1.05 + 9 * math.sin(2 * math.pi * (t + k * .29)), top, 12.5 - abs(k - 4) * .8, 5 * math.sin(2 * math.pi * (t + k * .21) + 1), t * 6.28 + k)
        F = cv2.GaussianBlur(F.astype(np.float32), (0, 0), 1.0); M = (F > 0).astype(np.uint8); d = cv2.distanceTransform(M, cv2.DIST_L2, 5); o = cv2.distanceTransform(1 - M, cv2.DIST_L2, 5); o[M > 0] = 0; lick = L.fbm(X / 13, Y / 24 + 40 + 10 * t, 3); fall = np.clip((ay + 7 - Y) / 16, 0, 1); d = d + (lick - .42) * 15 * (d > 3) + (Y > ay - 14) * np.clip(Y - ay + 14, 0, 30) * .9 * (d > 2)
        im = np.zeros((h, w, 4), np.uint8); C = ((196, 34, 22), (240, 86, 26), (255, 150, 38), (255, 212, 84), (255, 246, 198))
        for th, al in ((13, 14), (8, 26), (4, 44)): im[(o > 0) & (o < th)] = (*C[0], al)
        for th, c, al in ((0, C[0], 150), (2.4, C[1], 196), (5.0, C[2], 206), (8.0, C[3], 200), (11.0, C[4], 176), (13.4, C[3], 140), (17, C[2], 104), (22, C[1], 74), (29, C[0], 50)): im[(M > 0) & (d > th)] = (*c, al)
        im[..., 3] = (im[..., 3] * fall).astype(np.uint8)
    else:      # a few veils in front of him, from the feet up along the sides
        for k in range(13):
            ph = (k * .618 + t) % 1; s_ = 1 if k % 2 else -1; v0 = -.04 + .42 * ph; L_ = r.uniform(.14, .24); x = s_ * r.uniform(.45, .95) * H_(v0); wd = r.uniform(5, 8.5) * min(1, ph * 6 + .2) * (1 - ph) ** .6
            if wd > 1.2: tongue(x, v0, x * 1.06 + r.uniform(-5, 5), v0 + L_, wd, s_ * 4, ph * 6 + k)
        d = cv2.GaussianBlur(F.astype(np.float32), (0, 0), .8); im = np.zeros((h, w, 4), np.uint8)
        for th, c, al in ((-2.5, (240, 86, 26), 40), (0, (240, 86, 26), 110), (2.2, (255, 150, 38), 140), (4.6, (255, 212, 84), 160)): im[d > th] = (*c, al)
    D = []
    for k in range(24 if a == 'back' else 6): ph = (r.rand() + t) % 1; s_ = r.choice((-1, 1)); D.append((ax + s_ * (24 + 48 * r.rand()) * (1 - .4 * ph) + 5 * math.sin(ph * 9 + k), ay - 6 - 214 * ph, 2 if ph < .55 else 1, (255, 246, 198) if ph < .3 else (255, 212, 84) if ph < .6 else (255, 150, 38), int(255 * (1 - ph * .6))))
    return L.dots(Image.fromarray(im, 'RGBA'), D)
@fx('burning', (120, 150, 60, 132), [('back', 10, 15, True), ('front', 10, 15, True)])
def burning(a, i, n):
    """somebody on fire: a see-through blaze behind him and loose tongues licking up in front, thin enough that he can still be made out"""
    import cv2
    w, h, ax, ay = 120, 150, 60, 132; X, Y = grid(w, h); t = i / n; r = np.random.RandomState(31 if a == 'back' else 8); F = np.full((h, w), -99.)
    def tongue(x0, y0, x1, y1, wd, bend, ph):
        nonlocal F
        for q in np.linspace(0, 1, 14): x = ax + x0 + (x1 - x0) * q + math.sin(q * math.pi) * bend + 1.8 * math.sin(ph + q * 5) * q; y = ay - y0 - (y1 - y0) * q; F = np.maximum(F, wd * (1 - q) ** .8 + .3 - np.hypot(X - x, (Y - y) * .92))
    back = a == 'back'
    for k in range(17 if back else 9):
        ph = (k * .618 + t) % 1; s_ = 1 if k % 2 else -1; y0 = (-2 + 66 * ph) if back else (2 + 58 * ph); L_ = r.uniform(26, 46) * (.5 + .8 * math.sin(math.pi * min(1, ph + .12))) * (1 if back else .72); x0 = s_ * r.uniform(2, 24 if back else 22) * (1 - .35 * ph); wd = r.uniform(7.5, 11.5) * (1 if back else .56) * min(1, ph * 5 + .25) * (1 - max(0, ph - .7) * 2.4)
        if wd > 1: tongue(x0, y0, x0 * .8 + r.uniform(-6, 6), y0 + L_, wd, s_ * r.uniform(2, 7), ph * 6 + k)
    F = cv2.GaussianBlur(F.astype(np.float32), (0, 0), .8); im = np.zeros((h, w, 4), np.uint8)
    for th, c, al in ((-5, (214, 48, 18), 30), (-2.4, (226, 60, 20), 64), (0, (224, 58, 20), 150), (2.0, (255, 122, 30), 176), (4.4, (255, 184, 56), 180), (7.0, (255, 236, 150), 176)) if back else ((-2.2, (240, 86, 26), 44), (0, (240, 86, 26), 128), (1.7, (255, 150, 38), 160), (3.4, (255, 218, 96), 184)): im[F > th] = (*c, al)
    im[..., 3] = (im[..., 3] * np.clip((ay + 9 - Y) / 10, 0, 1)).astype(np.uint8); D = []
    for k in range(12 if back else 5): ph = (r.rand() + t) % 1; D.append((ax + r.uniform(-30, 30) * (1 - .4 * ph) + 4 * math.sin(ph * 9 + k), ay - 6 - 118 * ph, 2 if ph < .5 else 1, (255, 246, 198) if ph < .3 else (255, 212, 84) if ph < .6 else (255, 150, 38), int(255 * (1 - ph * .6))))
    return L.dots(Image.fromarray(im, 'RGBA'), D)
@fx('pillar', (150, 250, 75, 228), [('fx', 12, 17, False)])
def pillar(a, i, n):
    E = [(.30, .8, .9), (.72, 1.0, 1), (1.04, 1.12, 1.1), (1.06, 1.05, 1.1), (1.02, 1, 1.05), (1, 1, 1.05), (1, .96, 1), (.98, .88, .98), (.92, .74, .9), (.78, .56, .78), (.56, .36, .6), (.32, .2, .4)][i]; F, X, Y = L.column(150, 250, 75, 226, 196, 27, i, n, 8, False, dict(h=E[0], w=E[1], q=E[2])); r_ = np.random.RandomState(1)
    B = [(75 + math.cos(k * .7) * 34 * E[1] * min(1, .4 + i * .22), 224 + math.sin(k * .7) * 7 - 7 * abs(math.sin(k * 1.7 + i)), 7 * E[1], (4 + 9 * abs(math.sin(k * 2.3 + i * 1.1))) * E[1], .52 * E[2]) for k in range(18)]; T = L.hard(L.fbm(X / 11, Y / 9 + i * .9, 4)); F = np.maximum(F, np.clip(L.puffs(X, Y, B) - .42 * (1 - T), 0, 1)); hot = np.clip(1 - np.abs(X - 75) / (30 * E[1]), 0, 1); im = L.stack(L.aura(F, (255, 96, 24), 13, ((.05, 20), (.14, 28), (.30, 34))), L.ramp(np.clip(F * (.70 + .30 * hot), 0, 1), 'fire', (100, 146, 184, 214, 240), SOFT_TH, out=False)); D = []      # see-through, only the heart is nearly solid
    for k in range(26): ph = (r_.rand() + i / n * 1.6) % 1; D.append((75 + (r_.rand() - .5) * (56 + 60 * ph) + 6 * math.sin(ph * 8 + k), 224 - 200 * ph * r_.uniform(.7, 1), 2 if ph < .5 else 1, L.R8['fire'][4 if ph < .3 else 3 if ph < .7 else 1], 255 if E[2] > .5 else 0))
    return L.dots(im, D)
JET = 320; TAU_ = 2 * math.pi
@fx('flamejet', (JET, 140, 0, 76), [('fx', 8, 18, True)])
def flamejet(a, i, n):      # dragon breath: a roaring stream that spreads, curls upwards at the end and sheds burning rags
    import random; w, h = JET, 140; X, Y = grid(w, h); t = i / n; r = random.Random(12); B = []
    for k in range(80): ph = (k * .618 + t) % 1; q = r.uniform(.8, 1.15); s = r.uniform(-1, 1); wd = 4 + 40 * ph ** .85; B.append((258 * ph ** .95 * q, 76 + s * wd * .72 + math.sin(ph * 9 + r.uniform(0, 6)) * 7 * ph - 26 * ph ** 2.4, 9 + 24 * ph ** .8, 5 + 15 * ph ** .8, .86 * (1 - ph ** 2.6) ** .7))
    u = X / w; T = L.hard(L.fbm(X / 34 + 60 - 6 * t, Y / 13, 11, 6), 1.7); T2 = L.noise(X / 13 + 60 - 12 * t, Y / 6, 4, 12); F = np.clip(L.puffs(X, Y, B) - (.60 * (1 - T) + .16 * T2) * (.25 + 1.0 * u) + .10, 0, 1); core = np.clip(1.25 - np.abs(Y - 76 + 5 * u) / (4 + 11 * u) - u * 1.9 - .3 * (1 - T), 0, 1); F = np.maximum(F, core) * np.clip((JET - 3 - X) / 34, 0, 1); im = L.stack(L.aura(F, (255, 96, 24), 9, ((.05, 20), (.14, 30), (.30, 36))), L.ramp(np.clip(F * (.98 - .22 * u), 0, 1), 'fire', SOFT, SOFT_TH, out=False)); D = []
    for k in range(34): ph = (r.random() + t) % 1; D.append((14 + 300 * ph, 76 + r.uniform(-1, 1) * (8 + 46 * ph) - 34 * ph * ph, 2 if ph < .6 else 1, L.R8['fire'][4 if ph < .4 else 3 if ph < .7 else 1], int(235 * (1 - .6 * ph))))
    return L.dots(im, D)
BEAMW = 256
@fx('firebeam', (BEAMW, 112, 0, 56), [('fx', 8, 22, True)])
def firebeam(a, i, n):      # a piece of the Drake's fire stream, endless to the right (the game lays pieces end to end and bends the width): racing flames round a white-hot thread
    w, h = BEAMW, 112; X, Y = grid(w, h); t = i / n; u = X / w; c = 56 + 2.4 * np.sin(TAU_ * (u * 2 - t * 2)) + 1.6 * np.sin(TAU_ * (u * 5 - t * 5) + 1); d = np.abs(Y - c); v = u - d / w * .9      # the tongues are swept back by their speed
    T = L.hard(L.fbm(v * 7 - 7 * t, Y / 15, 21, 7), 1.7); T2 = L.noise(v * 18 - 18 * t, Y / 7, 5, 18); T3 = L.noise(v * 9 - 18 * t, Y / 40 + 9 * (Y > c), 8, 9)
    R = 25 + 30 * T3 ** 1.4; F = np.clip(1.22 - d / R - .80 * (1 - T) * np.clip(d / 15, .15, 1) - .34 * T2 * np.clip(d / 20, 0, 1), 0, 1); core = np.clip(1.18 - d / (6 + 7 * T3) - .42 * (1 - T), 0, 1); F = np.maximum(F * .84, core)
    B = np.concatenate([F, F, F], 1); g = np.array(L.aura(B, (255, 96, 24), 10, ((.05, 20), (.14, 30), (.30, 36))))[:, w:2 * w]; m = np.array(L.ramp(B, 'fire', (84, 128, 168, 206, 240), SOFT_TH, out=False))[:, w:2 * w]; return L.stack(Image.fromarray(g, 'RGBA'), Image.fromarray(m, 'RGBA'))
@fx('fireorb', (120, 120, 60, 60), [('fx', 8, 16, True)])
def fireorb(a, i, n):      # fire gathering in front of an open mouth: a boiling ball, licks turning round it, light through it
    import random; X, Y = grid(120, 120); t = i / n; r = random.Random(5); B = []
    for k in range(26): ph = (k * .618 + t) % 1; A = r.uniform(0, 2 * math.pi) + 2.2 * ph; R = 44 * (1 - ph) ** .8; q = 5 + 8 * ph; B.append((60 + math.cos(A) * R, 60 + math.sin(A) * R * .92, q, q * .9, .75 * min(1, ph * 3)))      # rags of flame are sucked in
    d = np.hypot(X - 60, Y - 60); T = L.hard(L.noise(X / 9 + 3 * math.sin(2 * math.pi * t), Y / 9 + 3 * math.cos(2 * math.pi * t), 3)); F = np.clip(L.puffs(X, Y, B) - .34 * (1 - T), 0, 1) * .8; F = np.maximum(F, np.clip(1.35 - d / (21 + 1.6 * math.sin(2 * math.pi * t)) - .2 * (1 - T), 0, 1)); im = L.stack(L.aura(F, (255, 96, 24), 11, ((.05, 22), (.14, 32), (.30, 40))), L.ramp(F, 'fire', (60, 104, 150, 206, 246), SOFT_TH, out=False)); D = []
    for k in range(16): ph = (r.random() + t) % 1; A = r.uniform(0, 6.28) + 1.5 * ph; D.append((60 + math.cos(A) * 54 * (1 - ph), 60 + math.sin(A) * 54 * (1 - ph), 2, L.R8['fire'][3 if ph > .4 else 2], int(90 + 150 * ph)))
    return L.dots(im, D)
@fx('firesplash', (250, 150, 125, 112), [('fx', 8, 18, True)])
def firesplash(a, i, n):      # where the stream meets the street: it is thrown out flat to all sides and licks upwards
    import random; w, h = 250, 150; X, Y = grid(w, h); t = i / n; r = random.Random(14); B = []
    for k in range(64):
        ph = (k * .618 + t) % 1; A = r.uniform(0, 2 * math.pi); v = r.uniform(.6, 1.05); x = 125 + math.cos(A) * 98 * v * ph ** .7; y = 112 + math.sin(A) * 26 * v * ph ** .7 - r.uniform(14, 62) * ph ** 1.7; B.append((x, y, 15 * (1 - ph) + 5, 10 * (1 - ph) + 5, .84 * (1 - ph) ** .6))
    T = L.hard(L.fbm(X / 24 + 40, Y / 13 + 5 * t, 6), 1.5); e = np.hypot((X - 125) / 58, (Y - 111) / 17); F = np.clip(L.puffs(X, Y, B) - .50 * (1 - T) * np.clip(e, .2, 1) + .04, 0, 1); F = np.maximum(F * .86, np.clip(1.3 - e - .24 * (1 - T), 0, 1)); im = L.stack(L.aura(F, (255, 96, 24), 11, ((.05, 20), (.14, 30), (.30, 36))), L.ramp(F, 'fire', (56, 92, 132, 186, 236), SOFT_TH, out=False)); D = []
    for k in range(30): ph = (r.random() + t) % 1; A = r.uniform(0, math.pi); v = r.uniform(50, 118); D.append((125 + math.cos(A) * v * ph, 110 - math.sin(A) * 104 * ph + 62 * ph * ph, 2 if ph < .6 else 1, L.R8['fire'][4 if ph < .35 else 3 if ph < .7 else 1], int(240 * (1 - .6 * ph))))
    return L.dots(im, D)
@fx('zapburst', (440, 260, 220, 178), [('fx', 8, 22, True)])
def zapburst(a, i, n):      # lightning running out of the staff's orb on the floor and grounding itself all around: see-through sheaths of light round a thin white thread
    import random; r = random.Random(40 + i // 2 * 7); dim = i % 2; M, T, H = [], [], []; sx, sy = 220, 160
    for k in range(9):
        t = (k + r.random() * .8) / 9 * 2 * math.pi; q = r.uniform(.66, 1); e = (220 + math.cos(t) * 196 * q, 178 + math.sin(t) * 74 * q); s = (sx + r.uniform(-5, 5), sy + r.uniform(-6, 5)); m = (s[0] + (e[0] - s[0]) * r.uniform(.3, .6), s[1] + (e[1] - s[1]) * r.uniform(.1, .6) - r.uniform(16, 62)); P = L.fork(s, m, r, .26, 5) + L.fork(m, e, r, .26, 5)[1:]; (M if k % 3 == 0 else T if dim else M).append(P); T += L.branches(P, r, 2 if not dim else 1, 60, .8, .1); H.append(e)
    X, Y = grid(440, 260); pool = np.hypot((X - 220) / 206, (Y - 178) / 78); im = np.zeros((260, 440, 4), np.uint8); fl = 1 if not dim else .6
    for t, q in ((1.0, 16), (.82, 20), (.60, 26), (.36, 36)): im[(pool + .10 * noise(X / 22, Y / 9, i) < t)] = (84, 120, 255, int(q * fl))      # light pooling on the ground
    im = L.stack(Image.fromarray(im, 'RGBA'), L.volts(440, 260, M, T, .95 if not dim else .62, soft=True)); F = np.clip(1.25 - np.hypot((X - sx) / 22, (Y - sy) / 20) - .4 * noise(X / 6, Y / 6, i), 0, 1)
    for x, y in H: d = np.hypot(X - x, (Y - y) * 2.2); F = np.maximum(F, np.clip(1.2 - d / (13 if not dim else 8) - .35 * noise(X / 3, Y / 3, i), 0, 1))
    im = L.stack(im, L.ramp(F, 'volt', (50, 84, 130, 196, 255), out=False)); return L.dots(im, [(x + r.uniform(-16, 16), y - r.uniform(0, 26), r.choice((1, 2)), (220, 240, 255), r.choice((120, 190, 255))) for x, y in H for _ in range(5)])
@fx('zapline', (352, 140, 14, 70), [('fx', 8, 22, False)])
def zapline(a, i, n):
    import random; r = random.Random(7 + i // 2 * 5); pw = [1.5, 1.2, 1.4, .95, 1.05, .6, .5, .28][i]; P = L.fork((14, 70), (338, 70), r, .13, 7); M = [P]; T = L.branches(P, r, [7, 6, 6, 5, 4, 2, 1, 0][i], 56, .6)
    if i < 5: T.append(L.fork((14, 70), (338, 70), r, .20, 7))
    im = L.volts(352, 140, M, T, pw); return L.dots(im, [(r.uniform(14, 338), 70 + r.gauss(0, 15), 1 + (r.random() < .3), (214, 236, 255), 255) for _ in range(26 if i < 6 else 8)])
@fx('zapbit', (34, 34, 17, 29), [('fx', 6, 16, True)])
def zapbit(a, i, n):
    import random; r = random.Random(3 + i); P = L.fork((9 + r.random() * 16, 29), (6 + r.random() * 22, 5), r, .30, 4); return L.volts(34, 34, [P], L.branches(P, r, 1, 12), .5)
# ------------------------------------------------------------------------------------------------ earthquake
@fx('cracks', (1200, 380, 600, 190), [('fx', 1, 1, True)])
def cracks(a, i, n):      # one big floor picture, drawn growing outwards: fissures with a lit far lip, a dark drop and a hot glimmer deep inside
    import random, cv2; r = random.Random(17); W, H = 1200, 380; Z = np.zeros((H, W), np.float32); X, Y = grid(W, H)
    def crack(p, ang, L_, w, d=0):
        q = np.array(p, float); a0 = ang; steps = max(3, int(L_ / 21))
        for k in range(steps):
            ang = a0 + r.gauss(0, .42); e = q + np.array([math.cos(ang) * 1.0, math.sin(ang) * .40]) * L_ / steps * r.uniform(.7, 1.3); ww = w * (1 - k / steps) ** .8; f = [np.array([v[0] + r.gauss(0, 1.2), v[1] + r.gauss(0, .6)]) for v in (q, e)]; cv2.line(Z, tuple(int(v) for v in f[0]), tuple(int(v) for v in f[1]), 1, max(1, int(round(ww))))
            if d < 3 and r.random() < (.15, .10, .04)[d]: crack(e, ang + r.choice((-1, 1)) * r.uniform(.45, 1.15), L_ * r.uniform(.22, .46), ww * .62, d + 1)
            q = e
    for k in range(13): t = math.atan2(math.sin(k / 13 * 2 * math.pi + .2) * 1.9, math.cos(k / 13 * 2 * math.pi + .2)) + r.uniform(-.10, .10); crack((600 + math.cos(t) * 16, 190 + math.sin(t) * 7), t, r.uniform(400, 600) * (1 - .30 * abs(math.sin(t))), r.uniform(8, 12))
    cv2.ellipse(Z, (600, 190), (34, 13), 0, 0, 360, 1, -1); M = Z > .5; o = np.zeros((H, W, 4), np.uint8); sh = lambda dy, dx=0: np.roll(np.roll(M, dy, 0), dx, 1); D = cv2.distanceTransform(M.astype(np.uint8), cv2.DIST_L2, 5); rad = np.hypot(X - 600, (Y - 190) * 2.6)
    wide = cv2.dilate(M.astype(np.uint8), np.ones((3, 7), np.uint8)) > 0; o[wide] = (10, 6, 6, 60); o[(sh(1) | sh(2)) & ~M] = (0, 0, 0, 105); o[(sh(-1)) & ~M] = (255, 236, 206, 88); o[M] = (22, 13, 12, 250); o[M & sh(3) & sh(2) & sh(1)] = (8, 5, 6, 255); hot = M & sh(3) & (D > 2.6) & (rad < 280); o[hot] = (150, 48, 18, 255); o[hot & (D > 3.6) & (rad < 190)] = (232, 110, 36, 255); o[hot & (D > 6.5) & (rad < 60)] = (255, 170, 60, 255); return Image.fromarray(o, 'RGBA')
@fx('crackhit', (300, 104, 150, 52), [('fx', 1, 1, True)])
def crackhit(a, i, n):      # the dent a giant's fist leaves: a broken bowl with short fissures running out of it
    import random, cv2; r = random.Random(11); W, H = 300, 104; Z = np.zeros((H, W), np.uint8); X, Y = grid(W, H)
    def crack(p, ang, L_, w, d=0):
        q = np.array(p, float); a0 = ang; st = max(2, int(L_ / 13))
        for k in range(st):
            ang = a0 + r.gauss(0, .4); e = q + np.array([math.cos(ang), math.sin(ang) * .40]) * L_ / st; cv2.line(Z, tuple(int(v) for v in q), tuple(int(v) for v in e), 1, max(1, int(round(w * (1 - k / st)))))
            if d < 1 and r.random() < .3: crack(e, ang + r.choice((-1, 1)) * r.uniform(.5, 1.1), L_ * .4, w * .6, 1)
            q = e
    for k in range(10): t = k / 10 * 2 * math.pi + r.uniform(-.2, .2); crack((150 + math.cos(t) * 26, 52 + math.sin(t) * 10), t, r.uniform(66, 118), r.uniform(4, 6))
    cv2.ellipse(Z, (150, 52), (38, 14), 0, 0, 360, 1, -1); M = Z > 0; sh = lambda dy: np.roll(M, dy, 0); o = np.zeros((H, W, 4), np.uint8); o[sh(1) & ~M] = (0, 0, 0, 110); o[sh(-1) & ~M] = (226, 224, 236, 120); o[M] = (20, 18, 24, 250); d = np.hypot((X - 150) / 38, (Y - 52) / 14); o[(d < .92) & (Y < 50)] = (34, 32, 42, 255); o[(d < .80) & (Y >= 50)] = (62, 60, 74, 255); o[M & (d > .9) & sh(2) & (d < 2.2)] = (150, 26, 26, 255); return Image.fromarray(o, 'RGBA')
@fx('shard', (110, 128, 55, 110), [(k, 7, 14, False) for k in 'abc'])
def shard(a, i, n):      # slabs of ground driven up through the floor; what is still under the floor line is cut away
    import props3d as T, random; r = random.Random(ord(a)); s = T.scene(24); m = T.Mats(rock='#8a7a70', stone='#6e6058', dark='#3a302c'); up = [.30, .82, 1.08, 1.0, 1.0, .86, .52][i]; g = set(); y0 = -96 * (1 - up)
    for k in range(6):
        H = r.uniform(34, 88) * (1.12 if k == 0 else 1); x = 0 if k == 0 else r.uniform(-30, 30); d = norm(V(x * .016 + r.uniform(-.14, .14), 1, r.uniform(-.25, .12))); w = r.uniform(8, 13) * (1.2 if k == 0 else .9); F = T.frame_from(d, V(.2, .1, 1)); o = V(x, y0 - 8, r.uniform(-9, 9)); s.group(); g.add(s.g); q = lambda t, a_, b_: o + F @ V(t * H, a_ * w * (1 - .55 * t), b_ * w * .62 * (1 - .55 * t)); c = [(-1, -.8), (.9, -1), (1, .8), (-.8, 1)]; tp = [1 + r.uniform(-.22, .12) for _ in c]
        for j in range(4): A, B = c[j], c[(j + 1) % 4]; s.quad(m('rock'), q(0, *A), q(0, *B), q(tp[(j + 1) % 4], *B), q(tp[j], *A), .4)
        s.quad(m('rock'), *[q(tp[j], *c[j]) for j in range(4)], .4)
    s.tex.append((g, T.both(T.mottle(7, ord(a), .22, .1), T.rows(1, 11, ord(a), 2)))); im = np.array(T.rend(s, m, 110, 128, 55, 110)); im[110:] = 0; return Image.fromarray(im.astype(np.uint8), 'RGBA')
@fx('slash', (150, 130, 40, 66), [('fx', 5, 20, False)])
def slash(a, i, n):      # one of the flying blades of John's Sword flurry: a needle-pointed arc of light, white-hot along its cutting edge, with streaks torn off behind it
    im = np.zeros((130, 150, 4), np.uint8); X, Y = grid(150, 130); th = np.degrees(np.arctan2((Y - 66) * 1.35, X - 40)); r = np.hypot(X - 40, (Y - 66) * 1.35)
    e = [10, 48, 64, 66, 66][i]; st = [-70, -70, -58, -22, 14][i]; u = np.clip((th - st) / max(1, e - st), 0, 1); on = (th > st) & (th < e); w = 15 * np.sin(u * math.pi) ** 1.5 * [1, 1.1, 1, .8, .6][i]; R = np.random.RandomState(11)
    for k in range(9): rr = 84 - k * 5.2 - R.rand() * 3; c = R.uniform(-34, 34); h = R.uniform(9, 24) * [.5, .9, 1, .9, .6][i]; d = (th - c - i * 5) / h; im[(np.abs(r - rr) < (1.25 - .5 * (k > 4)) * (1 - d * d)) & (np.abs(d) < 1) & (th > st - 6) & (th < e + 6)] = (*((255, 226, 84), (255, 200, 40))[k % 2], 255 if k < 5 else 170)
    for c, k in (((255, 206, 38), 1), ((255, 236, 110), .72), ((255, 255, 246), .46)): im[on & (r > 100 - w * k) & (r < 100)] = (*c, 255)
    return Image.fromarray(im, 'RGBA')
def wisps(A, r, t, cols):
    """light torn off behind a flying spirit: short tongues with a round head that run out to a point and shrink on their way back (hard straight lines looked like something broken on the screen)"""
    Y, X = np.mgrid[:A.shape[0], :A.shape[1]].astype(float)
    for k in range(9):
        q = (t + r.rand()) % 1; y = 92 + ((k + .5 + r.uniform(-.3, .3)) / 9 - .5) * 84; x = 104 - q * 62; L_ = (18 + r.rand() * 20) * (1 - .55 * q); w = (3.4 + 1.6 * (k % 2)) * (1 - q) ** .6; u = (x - X) / L_; c = y + 2.2 * np.sin(u * 2.6 + k); on = (u > -.12) & (u < 1) & (np.abs(Y - c) < w * np.where(u < 0, np.sqrt(np.clip(1 - (u / .12) ** 2, 0, 1)), (1 - np.clip(u, 0, 1)) ** .8)); A[on] = (*cols[k % 3], 235)
SAIC = dict(kblade=('#4a5262', '#7c8698', '#b4bece', '#dbe2ec', '#ffffff'), wrapk=('#0b0c11', '#171920', '#252832', '#373b48', '#555a6a'), skin='#ffffff')
@fx('sai', (52, 30, 26, 15), [('fly', 1, 1, True), ('air', 1, 1, True)])
def sai(a, i, n):
    def B(s, m): import skins; skins.sai(s, m, V(-9, 0, 0), V(1, 0, 0), V(0, .92, .4), 33)
    return solid((52, 30, 26, 15), SAIC, B)
@fx('saiground', (52, 44, 30, 37), [('stand', 1, 1, True)])
def saiground(a, i, n):
    def B(s, m): import skins; v = norm(V(.62, -.78, 0)); skins.sai(s, m, V(0, 0, 0) - v * 24, v, norm(V(.78, .62, .35)), 33)
    im = solid((52, 44, 30, 37), SAIC, B); A = np.array(im); A[38:] = 0; return Image.fromarray(A, 'RGBA')
@fx('sanctum', (330, 122, 165, 61), [('fx', 8, 10, True)])
def sanctum(a, i, n):      # Jerome's chant: a ring of gold script turning slowly on the floor, a cross of light standing in it
    X, Y = grid(330, 122); x, y = (X - 165) / 158, (Y - 61) / 56; r = np.hypot(x, y); th = np.degrees(np.arctan2(y, x)); im = np.zeros((122, 330, 4), np.uint8); w = .5 + .5 * math.cos(2 * math.pi * i / n)
    im[r < .97] = (255, 206, 70, 46); im[r < .60] = (255, 222, 110, 64 + int(18 * w)); q = (np.abs(x) < .055 + .02 * w) & (np.abs(y) < .86) | (np.abs(y + .22) < .085 + .03 * w) & (np.abs(x) < .44); im[q & (r < .8)] = (255, 240, 170, 150)
    for R0, w0, c in ((.97, .045, (255, 226, 110, 255)), (.74, .032, (255, 206, 70, 255))): im[np.abs(r - R0) < w0 * (.55 + .45 * np.abs(np.sin(np.radians(th))))] = c
    t = (th - 360 / 20 * i / n) % 18; row = np.floor((th - 360 / 20 * i / n) % 360 / 18); u, v = t / 18, (r - .785) / .145      # twenty letters between the rings
    k = lambda s_: _hs(row, s_) > .5
    L_ = (np.abs(u - .3) < .08) | (np.abs(v - .16) < .13) & (u > .25) & (u < .8) & k(1) | (np.abs(v - .84) < .13) & (u > .25) & (u < .8) & k(2) | (np.abs(u - .72) < .08) & (v > np.where(k(3), .0, .5)) | (np.abs(v - .5) < .12) & (u > .25) & (u < .72) & ~k(1)
    im[L_ & (v > .06) & (v < .94)] = (255, 244, 190, 255); im[(np.hypot(x, y) > 1.02)] = 0; return Image.fromarray(im, 'RGBA')
PORTRAITS = (('JOHN', 1.30, 0, 0), ('JANE', 1.22, 1, 3), ('JONES', 1.30, 1, 1), ('JAGGY', 1.22, 1, 2), ('JAGGY_WW', 1.16, 5, 4), ('JRAGON', 1.16, 0, 6), ('JEROME', 1.22, -3, 4), ('JUNO', 1.24, -1, 4), ('JRACULA', 1.22, -1, 5), ('JRACULA_MAD', 1.22, -1, 4), ('JRACULA_WILD', 1.18, -1, 4))
PORTRAITS += tuple((k + '_V', *q) for k, *q in PORTRAITS) + (('JACQUES', 1.26, 1, 3), ('JUPITER', 1.20, 0, 3), ('JACQUES_V', 1.18, 1, 6), ('JUPITER_V', 1.20, 0, 3), ('JASPER', 1.20, 1, 3), ('JACKSON', 1.12, 1, 2), ('JASPER_V', 1.20, 1, 3), ('JACKSON_V', 1.16, 0, 6))      # and the same eleven in their other look
@fx('portraits', (56, 56, 28, 28), [('face', len(PORTRAITS), 1, False), ('hurt', len(PORTRAITS), 1, False)])
def portraits(a, i, n):      # the face beside the health bar: the same model, a little closer, on two flat bands of colour
    import cast, moves, styles, skins, newcast, newcast2
    k, z, dx, dy = PORTRAITS[i]; st = dict(getattr(newcast2, k) if k.startswith('JAS') or k.startswith('JACKS') else getattr(skins if k.endswith('_V') else styles, k.replace('_V', '')), k=z, portrait=True, hurt=a == 'hurt'); k = k.replace('_V', ''); k == 'JACKSON' and st.update(newface=dict(head='slim', mouth=5)); b = cast.humanoid(st, dict(moves.get(st, 'stand_ww' if k.endswith('_WW') else 'stand', 0, 6), weapon=None, two=False, anchor=0, near='', **(dict(shut=1, angry=1, mouth=.7, nod=11) if st['hurt'] else {}))); q = b.s.pt(b.hc); X, Y = grid(56, 56); r = np.hypot(X - 28, Y - 30); bg = np.zeros((56, 56, 4), np.uint8); bg[:] = (30, 20, 36, 255); bg[r < 27] = (52, 30, 50, 255); bg[r < 20] = (76, 38, 56, 255)
    if st.get('mood') == 2: import jracula; b.s.over.append(jracula.glare(b, 28 - q[0] + dx, 28 + q[1] + dy))
    import hd, finish; finish.surfaces(b.s, b.mats.l, st['id'] if not k.endswith('_WW') else 'jaggy_ww', 1.1, 1.35); im = Image.fromarray(bg, 'RGBA'); import strands; b.s.px.insert(0, strands.painter(b, k in ('JAGGY_WW', 'JRAGON')))      # (first: eyes and mouth are painted over the hair, not under it)
    flat, hd.FLAT = hd.FLAT, False      # a portrait is looked at closely: nine shades of every colour, strands in hair and fur, grain in cloth and leather
    try: im.alpha_composite(hd.pixels(b.s, b.mats.l, 56, 56, int(28 - q[0] + dx), int(28 + q[1] + dy)))
    finally: hd.FLAT = flat
    if st['hurt']: jolt = Image.fromarray(bg, 'RGBA'); a_ = np.array(im); fig = (a_ != bg).any(-1); fig = Image.fromarray(np.where(fig[..., None], a_, 0).astype(np.uint8), 'RGBA'); jolt.alpha_composite(fig.rotate(7, Image.NEAREST, center=(28, 50), translate=(-2, 0))); return jolt      # the head is knocked back
    return im
@fx('stab', (94, 156, 47, 140), [('fx', 6, 18, False)])
def stab(a, i, n):
    im = Image.new('RGBA', (94, 156), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = [9, 8, 6, 4, 2, 1][i]; r = [12, 22, 30, 36, 40, 43][i]; t = [2, 0, 18, 46, 84, 116][i]
    for c, q in ((GOLD[1], 1), (GOLD[3], .66), (GOLD[4], .3)): d.polygon([(47 - w * q, t + 16), (47, t + 2), (47 + w * q, t + 16), (47 + w * q * .7, 140), (47 - w * q * .7, 140)], fill=(*c, 255))
    d.ellipse((47 - r, 140 - r * .26, 47 + r, 140 + r * .26), outline=(*GOLD[3], 255), width=max(1, 4 - i // 2)); return im
@fx('shield', (30, 48, 15, 24), [('fx', 1, 1, True)])
def shield(a, i, n):
    def B(s, m):
        s.group(1.5); s.box(m('b'), V(0, 7, 0), (10, 11, 2.2), rd=2); s.cone(m('b'), V(0, 2, 0), V(0, -17, 0), 8.6, 1.4); s.group(); s.cone(m('s'), V(0, 13, -9), V(0, -10, -9), 1.6, .9); s.cone(m('s'), V(-6, 6, -9), V(6, 6, -9), 1.6)
    im = solid((30, 48, 15, 24), dict(skin='#ffffff', b=('#2a4a9a', '#4a7ed0', '#86b8f4', '#b4d8ff', '#e4f2ff'), s='#f0f6ff'), B, 18); A = np.array(im); A[..., 3] = np.where(A[..., 3] > 0, 190, 0); return Image.fromarray(A, 'RGBA')
@fx('thorn', (30, 20, 13, 10), [('fx', 1, 1, True)])
def thorn(a, i, n):
    def B(s, m): s.group(1); s.cone(m('t'), V(-8, 0, 0), V(13, 0, 0), 3.6, .4); s.cone(m('t'), V(-3, 1, 0), V(0, 7.6, 0), 2.2, .3); s.cone(m('t'), V(-1, -1, 0), V(2, -7.6, 0), 2.2, .3)
    return solid((30, 20, 13, 10), dict(skin='#ffffff', t=('#1f3a16', '#3d6628', '#5f923c', '#86b85a', '#b4dc88')), B)
@fx('shine', (96, 96, 48, 48), [('fx', 8, 14, True)])
def shine(a, i, n):      # light catching raised metal: a big four-pointed star with a smaller one turning behind it
    X, Y = grid(96, 96); x, y = X - 48, Y - 48; r = np.hypot(x, y); th = np.arctan2(y, x); k = .72 + .28 * math.sin(2 * math.pi * i / n); q = math.pi / 4 * i / n * 2; F = np.clip(1.5 * (1 - r / (44 * k * (.10 + .90 * np.abs(np.cos(2 * th)) ** 22))), 0, 1); G = np.clip(1.5 * (1 - r / (27 * (1.6 - k) * (.12 + .88 * np.abs(np.cos(2 * (th - q))) ** 16))), 0, 1) * .8; im = L.stack(L.aura(np.maximum(F, G), (255, 214, 110), 7), L.ramp(np.maximum(F, G), 'gold', clean=1)); D = []
    for j in range(7): u = (j * .37 + i / n) % 1; a_ = j * 2.4; D.append((48 + math.cos(a_) * (12 + 28 * u), 48 + math.sin(a_) * (12 + 28 * u), 3 if u < .5 else 2, (255, 250, 214), 255 if u < .85 else 0))
    return L.dots(im, D)
# ------------------------------------------------------------------------------------------------ v27: the Corrupted God's red lightning
def _inked(im, col=(48, 6, 16)):      # one-pixel outline round everything solid
    a = np.array(im); m = a[..., 3] > 0; e = np.zeros_like(m); e[1:] |= m[:-1]; e[:-1] |= m[1:]; e[:, 1:] |= m[:, :-1]; e[:, :-1] |= m[:, 1:]; a[e & ~m] = (*col, 255); return Image.fromarray(a, 'RGBA')
def _fork(d, pts, w, R8):
    for c, q in ((R8[1], w), (R8[2], w * .66), (R8[4], w * .30)): d.line(pts, fill=(*c, 255), width=max(1, int(round(q))), joint='curve')
RHALO = (255, 44, 30)
def redvolts(w, h, M, T, pw, al=1.0):      # the God Emperor's lightning: a white-hot thread in a red sheath in a wide glow, everything but the thread lets the picture through
    a = np.array(L.volts(w, h, M, T, pw, 'wrath', RHALO, soft=True)); a[..., 3] = (a[..., 3] * al).astype(np.uint8); return Image.fromarray(a, 'RGBA')
@fx('skybolt', (260, 560, 130, 536), [('fx', 8, 22, False)])
def skybolt(a, i, n):      # it comes down out of the top of the screen in one jump, burns white, breaks up into threads
    import random
    w, h, cx = 260, 560, 130; pw = [2.7, 4.2, 3.4, 2.7, 1.9, 1.3, .8, .5][i]; al = [1, 1, 1, .95, .88, .74, .52, .28][i]; rng = random.Random(5 + i // 2 * 3); P = L.fork((cx + rng.randint(-34, 34), -8), (cx, 534), rng, .17, 7); T = L.branches(P, rng, [6, 9, 8, 8, 6, 5, 3, 1][i], 150, .7, -.5) + ([L.fork((cx + rng.randint(-40, 40), -8), (cx + rng.randint(-8, 8), 534), rng, .22, 7)] if i < 6 else []); X, Y = grid(w, h)
    gr = [L.fork((cx, 534), (cx + s * rng.uniform(50, 118), 534 + rng.uniform(-12, 16)), rng, .22, 5) for s in (-1, 1, -1, 1)] if i < 6 else []; r = [40, 78, 100, 112, 118, 120, 120, 118][i]; b = np.hypot((X - cx) / r, (Y - 534) / (r * .24)); pool = np.zeros((h, w, 4), np.uint8)
    for t, q in ((1.0, 26), (.80, 34), (.58, 44), (.34, 60)): pool[(b + .10 * noise(X / 22, Y / 7, i) < t)] = (255, 50, 32, int(q * al))      # light on the ground
    T, gr = ([np.stack([cx + (w / 2 - 9) * np.tanh((np.array(q)[:, 0] - cx) / (w / 2 - 9)), np.minimum(np.array(q)[:, 1], h - 6)], 1) for q in Q] for Q in (T, gr))      # (no twig is cut off by the edge of the picture)
    im = L.stack(Image.fromarray(pool, 'RGBA'), redvolts(w, h, [P], T + gr, pw, al)); F = np.clip([1.0, 1.5, 1.35, 1.1, .8, .5, .25, 0][i] - np.hypot((X - cx) / 40, (Y - 530) / 24) - .4 * noise(X / 7, Y / 7, i), 0, 1); im = L.stack(im, L.ramp(F, 'wrath', tuple(int(v * al) for v in (70, 110, 160, 214, 255)), out=False)); q = random.Random(9); D = []
    for k in range(26): an = q.uniform(.1, math.pi - .1); v = q.uniform(60, 170); t = (i + .4) / n; D.append((cx + math.cos(an) * v * t, 532 - math.sin(an) * v * t + 90 * t * t, 3 if i < 3 else 2, L.R8['wrath'][4 if i < 3 else 3 if i < 5 else 2], int(255 * al)))
    return L.dots(im, D)
BOLTZ = [(14, 40), (92, 26), (78, 42), (150, 30), (136, 45), (204, 43), (112, 62), (126, 47), (54, 60), (70, 44)]
@fx('godbolt', (250, 110, 154, 55), [('fly', 6, 18, True)])
def godbolt(a, i, n):      # the thrown thunderbolt: three hard zigzags of light, a white heart, threads of lightning crawling round it, all of it see-through towards the edge
    import random, cv2
    w, h = 250, 110; rng = random.Random(i); j = lambda: rng.uniform(-2, 2); Z = [(x + 26 + (j() if k else 0), y + 12 + j() * .6) for k, (x, y) in enumerate(BOLTZ)]; m = np.zeros((h * 4, w * 4), np.uint8); cv2.fillPoly(m, [np.int32(np.array(Z) * 4)], 255); sd = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(255 - m, cv2.DIST_L2, 5); sd = cv2.resize(sd, (w, h), interpolation=cv2.INTER_AREA) / 4
    X, Y = grid(w, h); sd = sd + 1.2 * (noise(X / 7 - i * 2, Y / 5, 3) - .5); o = np.zeros((h, w, 4), np.uint8); R = L.R8['wrath']
    for t, c, q in ((-15, RHALO, 18), (-10, RHALO, 30), (-6, RHALO, 48), (-2.6, R[1], 96), (-.4, R[1], 160), (1.2, R[2], 204), (2.8, R[3], 236), (4.2, R[4], 255)): o[sd > t] = (*c, q)
    M = [L.fork((20, 55 + s * 9), (226, 55 + s * 4), rng, .16, 6) for s in (-1, 1)]; im = L.stack(redvolts(w, h, [], M + L.branches(M[0], rng, 3, 44, .6) + L.branches(M[1], rng, 3, 44, .6), 1.0, .9), Image.fromarray(o, 'RGBA')); return L.dots(im, [(rng.uniform(4, 120), rng.uniform(26, 84), rng.choice((2, 3)), R[rng.choice((2, 3, 4))], rng.choice((130, 200, 255))) for _ in range(12)])
# ------------------------------------------------------------------------------------------------ perk icons: small 3D models like everything else (order = PERK_ICONS in js/game.js)
# ------------------------------------------------------------------------------------------------ v34: the three relics that hover behind the fighter's head. '<id>' floats, '<id>_lit' is the flash when it does its work
BOOK = dict(cover=('#08070c', '#15121c', '#262130', '#3c354a', '#5c5470'), trim=('#221c2c', '#3a3346', '#5a5170', '#7e7398', '#b0a4c8'), page=('#6a5a48', '#a08c70', '#cdb994', '#e6d8b8', '#f8f0dc'), eye=('#3a0c6e', '#6a1fc0', '#9a48f0', '#c890ff', '#f2dcff'), ink='#2c1030')
BOOKLIT = dict(BOOK, cover=('#1a0c34', '#2e1658', '#46227e', '#6a3cae', '#9a6ade'), trim=('#5a3a9a', '#8a5ad8', '#b48aff', '#dcc4ff', '#ffffff'), page=('#9a4cf0', '#c088ff', '#dcb8ff', '#f2e2ff', '#ffffff'), eye=('#a050ff', '#c890ff', '#e4c4ff', '#ffffff', '#ffffff'), ink='#6a1fc0')
def book_build(o, k=1.0):      # o = how far the cover stands open, in degrees
    def B(s, m):
        T = rz(-9); at = lambda x, y, z: T @ (V(x, y, z) * k); bx = lambda c, p, h, R=np.eye(3), rd=.5: s.box(m(c), at(*p), tuple(q * k for q in h), T @ R, rd=rd)
        s.group(); bx('page', (.4, 0, 0), (8.6, 11.6, 2.4)); s.group(); bx('cover', (.6, 0, 3.2), (10, 13.4, .9)); s.group(); s.cone(m('cover'), at(-9.6, -12.8, 0), at(-9.6, 12.8, 0), 3.7 * k)
        for y in (-7.6, 7.6): s.group(); s.cone(m('trim'), at(-9.6, y - .5, 0), at(-9.6, y + .5, 0), 4.2 * k)
        R = ry(o); h = V(-9.2, 0, -3.2); f = lambda x, y, z: tuple(h + R @ V(x, y, z))      # the front cover and everything on it turn about the spine
        s.group(); bx('cover', f(10, 0, 0), (10, 13.4, .9), R)
        if o < 80:
            for x, y in ((18.2, 11.6), (18.2, -11.6)): s.group(); bx('trim', f(x, y, -.7), (2.3, 2.3, .7), R)
            s.group(); s.ell(m('trim'), at(*f(10.4, 0, -.9)), (6.6 * k, 5.0 * k, 1.1 * k), T @ R); s.group(); s.ell(m('eye'), at(*f(10.4, 0, -2.0)), (4.7 * k, 3.4 * k, 1.1 * k), T @ R); s.group(); s.ell(m('ink'), at(*f(10.4, 0, -3.1)), (1.0 * k, 3.0 * k, .5 * k), T @ R)
        else:
            s.group(); bx('page', f(9.6, 0, 1.6), (8.4, 11.6, .9), R)
            for y in (7, 3.4, -.2, -3.8, -7.4): s.group(0); bx('ink', (1.2, y, -2.9), (5.6 - (y == -7.4) * 2.4, .62, .3)); bx('ink', f(9.8, y, 2.9), (5.4 - (y == 3.4) * 2, .62, .3), R)
    return B
ANKH = dict(g=('#6a4614', '#a87424', '#e0ac3c', '#f4d070', '#fff0b4'), gem=('#0c5a5a', '#1a9a90', '#48d8c4', '#a4f6e6', '#ffffff')); ANKHLIT = dict(g=('#e0a030', '#ffd65a', '#ffec9a', '#fffbd8', '#ffffff'), gem=('#ffffff',) * 5)
def ankh_build(k=1.0, C=(0, 0, 0)):
    def B(s, m):
        o = V(*C); a = lambda x, y, z=0: o + V(x, y, z) * k; L_ = [a(math.sin(t) * 7.4 * (1 - .18 * math.cos(t)) * (1 if abs(math.sin(t)) > 1e-6 else 0), 9.6 - math.cos(t) * 8.6) for t in np.linspace(0, 2 * math.pi, 19)]
        s.group(1.2); s.chain(m('g'), L_, [2.3 * k] * 19); s.group(1); s.quad(m('g'), a(-1.6, 0), a(1.6, 0), a(3.7, -18.6), a(-3.7, -18.6), 1.7 * k)
        for q in (-1, 1): s.group(1); s.quad(m('g'), a(0, .6), a(q * 11.6, 2.6), a(q * 11.6, -4.6), a(0, -2.6), 1.7 * k)
        s.group(); s.ell(m('gem'), a(0, -1, -2.6), (3.0 * k, 3.0 * k, 1.7 * k))
    return B
def _halo(im, col, r, al): F = (np.array(im)[..., 3] > 0) * 1.0; return L.stack(L.aura(F, col, r, al), im)
@fx('relics', (76, 76, 38, 38), [(k + e, 8 if not e else 5, 7 if not e else 10, not e) for k in ('necro', 'ankh', 'spirit') for e in ('', '_lit')])
def relics(a, i, n):
    lit = a.endswith('_lit'); k = a.split('_')[0]; t = 2 * math.pi * i / n; X, Y = grid(76, 76); x, y = X - 38, Y - 38; r = np.hypot(x, y); th = np.arctan2(y, x); r_ = np.random.RandomState(5); u = i / (n - 1); D = []
    if k == 'necro':
        if not lit: return _halo(solid((76, 76, 38, 38), BOOK, book_build(5 + 4 * math.sin(t)), 14 * math.sin(t), 8), (150, 70, 255), 3.4, ((.22, 60),))
        im = solid((76, 76, 38, 38), BOOKLIT, book_build([58, 128, 142, 128, 50][i]), 4, 12); R = [25, 37, 37, 31, 20][i]; F = np.clip(1.5 * (1 - r / (R * (.34 + .66 * np.abs(np.cos(th * 5 + .3 + i * .12)) ** 12))), 0, .8); im = L.stack(L.ramp(F, 'arcane', al=(200,) * 5, out=False), _halo(im, (170, 90, 255), 4.6, ((.10, 60), (.30, 110))))
        for j in range(12): q = (j * .37 + u) % 1; b = r_.uniform(-14, 14); D.append((36 + b * (1 + q * .5), 34 - 30 * q, 2 if q < .6 else 1, [(255, 240, 255), (200, 140, 255), (150, 70, 250)][j % 3], 255))
        return L.dots(im, D)
    if k == 'ankh':
        if not lit: return _halo(solid((76, 76, 38, 38), ANKH, ankh_build(), 38 * math.sin(t), 6), (255, 210, 80), 3.4, ((.22, 54),))
        im = solid((76, 76, 38, 38), ANKHLIT, ankh_build(1.06), 0, 6); R = [26, 37, 36, 30, 20][i]; F = np.clip(1.4 * (1 - r / (R * (.30 + .70 * np.abs(np.cos(th * 4 + i * .2)) ** 14))), 0, .8); im = L.stack(L.ramp(F, 'holy', al=(200,) * 5, out=False), _halo(im, (255, 214, 90), 4.6, ((.10, 70), (.30, 130))))
        for j in range(10): b = j * .628 + .3; q = 16 + 20 * u + 4 * (j % 3); D.append((38 + math.cos(b) * q, 38 + math.sin(b) * q, 2 if j % 2 else 1, (255, 250, 210), 255 if q < 37 else 0))
        return L.dots(im, D)
    sw = np.sin(th * 2 + r * .36 - t) ; R = 12.4 if not lit else [15, 17, 16.4, 15, 13.4][i]; e = np.clip(1 - r / R, 0, 1); body = r < R      # an orb: a dark blue rim, turning bands of light, a hot heart and a glint of glass
    F = np.where(body, np.clip(.24 + .62 * e + .26 * (sw > .25) * (r > 3) + (.34 if lit else 0), .16, 1), 0); im = L.stack(L.aura(body * 1.0, (70, 150, 255), 5.4 if lit else 4, ((.10, 60), (.30, 110)) if lit else ((.16, 60),)), L.ramp(F, 'ice', clean=3))
    D = [(33.5, 32.5, 3, (255, 255, 255), 255), (37, 30, 1, (255, 255, 255), 255)]
    if lit: q = (np.abs(np.mod(th - i * .9 + .9 * np.sin(r * .3), 2 * math.pi / 3) - math.pi / 3) < .30) & (r > R + 1.6) & (r < R + 11 - i); im = L.stack(im, L.ramp(np.where(q, .62, 0), 'ice', clean=3))
    else:      # sparks circling it, each with a short tail
        for j in range(3): D += [(38 + math.cos(t + j * 2.094 - z * .24) * 17, 38 + math.sin(t + j * 2.094 - z * .24) * 15, [3, 2, 2, 1, 1][z], [(255, 255, 255), (178, 228, 255), (120, 190, 255), (96, 170, 255), (96, 170, 255)][z], 255) for z in range(4, -1, -1)]
    if lit: D += [(38 + math.cos(j * .79 + .2) * (R + 6 + 12 * u), 38 + math.sin(j * .79 + .2) * (R + 6 + 12 * u), 2, (220, 242, 255), 255) for j in range(8)]
    return L.dots(im, D)
@fx('wisp', (22, 30, 11, 22), [('fx', 6, 14, False)])
def wisp(a, i, n):      # a lick of purple ghost fire coming off a raised spirit
    X, Y = grid(22, 30); u = i / (n - 1); cy = 21 - 10 * u; R = [4.4, 5.4, 5, 4, 3, 1.8][i]; dy = np.where(Y < cy, (cy - Y) / 2.3, Y - cy); F = np.clip(1.25 - np.hypot(X - 11 - 1.6 * np.sin((Y + i * 4) * .5) * (Y < cy), dy) / R, 0, 1); return L.ramp(F, 'arcane', al=(int(235 * (1 - .5 * u)),) * 5)
@fx('holyburst', (216, 204, 108, 102), [('fx', 8, 19, False)])
def holyburst(a, i, n):      # holy light breaking out of a body: a white heart, long rays, a broken ring and falling glitter
    X, Y = grid(216, 204); u = i / (n - 1); x, y = X - 108, Y - 102; r = np.hypot(x, y); th = np.arctan2(y, x); R = [44, 78, 98, 96, 84, 66, 44, 22][i]; ray = np.abs(np.cos(th * 4)) ** 30 + .72 * np.abs(np.sin(th * 4)) ** 26 + .45 * np.abs(np.cos(th * 8 + .4)) ** 12
    S_ = np.clip(1.5 * (1 - r / (R * np.clip(.20 + .80 * ray, 0, 1))), 0, 1) * (1 - .25 * u); C = np.clip(1.35 - r / [22, 36, 34, 26, 17, 9, 3, .1][i], 0, 1); rr = 20 + 72 * (1 - (1 - u) ** 2.2); br = noise(th * 2.6 + 9, np.full_like(r, i * .7), 4); ring = np.clip(1.2 - np.abs(r - rr) / (6.4 * (1 - u) + .6), 0, 1) * (br > .26 + .4 * u) * (1 - .4 * u)
    F = np.maximum(S_, C); im = L.stack(L.aura(np.maximum(F, ring * .8), (255, 220, 90), 7, ((.14, 70),)), L.ramp(ring * .86, 'holy'), L.ramp(F, 'holy')); r_ = np.random.RandomState(4); D = []
    for k in range(30): b = r_.rand() * 6.283; v = 50 + 46 * r_.rand(); z = (u + .08) ** .6; D += [(108 + math.cos(b) * v * (z - .05 * j), 102 + math.sin(b) * v * (z - .05 * j) + 16 * u * u, 3 if j == 0 and u < .5 else 2 if j < 2 else 1, [(255, 255, 255), (255, 240, 160), (255, 208, 78)][(k + j) % 3], 255 if u < .92 else 0) for j in range(3)]
    return L.dots(im, D)
NEW71 = ('berserk', 'gravebell', 'evade', 'mecheye', 'poison', 'monhand', 'hex', 'ventdoll')
NEW91 = ('mastery', 'pointblank', 'weaver', 'fullmoon', 'judgement', 'shadowdance', 'scales', 'vthrall', 'duellist', 'stocktake', 'borntoride', 'chainbolt')      # the second perk of every fighter
NEW92 = ('riposte', 'demolition', 'battlemage', 'lonewolf', 'guardangel', 'bounceknife', 'moltencore', 'bloodpact', 'deadweight', 'chainreact', 'hogtie', 'discharge')      # and the third
ICONS3 = ['hp', 'dmg', 'dr', 'dur', 'boots', 'flame', 'thunder', 'heal', 'flameA', 'guard', 'thorns', 'dog', 'demon', 'angel', 'celestial', 'necro', 'ankh', 'spirit', 'energy', 'vamp', 'icy', 'drake', 'blade', 'ricochet', 'clear', 'wolf', 'restore', 'crit', 'hellfire', 'taste', 'shroud', 'agility', 'effic', 'hammer', 'stone', 'dream', 'anchor2', 'shock', 'lasting', 'chain', 'kraken', 'helper', 'stoneform', 'deathtouch', 'frenzy', 'lurkfeet', 'berserk', 'gravebell', 'evade', 'mecheye', 'poison', 'monhand', 'hex', 'ventdoll', 'blessing', 'mirror', 'magicskin', 'decoy', 'emp', *NEW91, *NEW92, *skillicons.SKILLS]      # the same order as PERK_ICONS in js/game.js
ICOL = dict(reap=('#6a240a', '#a8400e', '#e8701c', '#ff9c3c', '#ffd49a'), fur_=('#33241a', '#553d2c', '#7d6350', '#9c8069', '#c2a78d'), pale_=('#6e5842', '#9a8166', '#c4ac90', '#dcc8b0', '#f2e6d6'), grey=('#3c424e', '#5e6674', '#858e9c', '#a9b2be', '#ccd3dc'), skin='#ffffff', red=('#6a0c20', '#a8182c', '#e0344a', '#f4687a', '#ffb4bc'), white='#f2f0ea', gold=('#6a4614', '#a87424', '#e0ac3c', '#f4d070', '#fff0b4'), steel=('#4a5668', '#7c8ca2', '#b4c4d6', '#dce8f2', '#ffffff'), wood='#7a4a2a', wood2='#4a2c1a', glass=('#4a7a94', '#7ab0c8', '#b0dcec', '#d8f2fa', '#ffffff'), sand='#f0c050', leath=('#3c2014', '#643820', '#8f5430', '#b47444', '#d49c68'), sole='#2c1c14',
            blue=('#2a4a9a', '#4a7ed0', '#86b8f4', '#b4d8ff', '#e4f2ff'), green=('#14502a', '#228a40', '#3fcf62', '#80ec98', '#d0ffd8'), vine=('#1f3a16', '#3d6628', '#5f923c', '#86b85a', '#b4dc88'), cloud=('#7c86a4', '#a8b2cc', '#d8def0', '#f2f4fc', '#ffffff'), pad=('#5c3418', '#8f5a2c', '#c08448', '#dcaa70', '#f4d4a4'), fire=('#8a1a10', '#d03c16', '#ff7a1e', '#ffa63a', '#ffd070'), fire2='#ffd84a', ember='#4a1810', spike='#e8dcb8', smoke=('#14121f', '#2a2640', '#443e62', '#645c88', '#8a82b0'), void='#07060c', sand2=('#8a5a34', '#c08a56', '#e4b880', '#f6d8ac', '#fff0d8'), sand3='#fffbe0', ruby=RUBY, sea=('#12322e', '#1f5a50', '#348a78', '#58b49c', '#94dcc4'))
def _star(im, x, y, r, c=(255, 255, 255)):      # a four-point twinkle with the usual dark edge
    X, Y = grid(*im.size); F = np.abs(X - x - .5) ** .62 + np.abs(Y - y - .5) ** .62 < r ** .62; A = np.array(im); e = np.zeros_like(F); e[1:] |= F[:-1]; e[:-1] |= F[1:]; e[:, 1:] |= F[:, :-1]; e[:, :-1] |= F[:, 1:]; A[e & ~F & (A[..., 3] == 0)] = (24, 18, 32, 255); A[F] = (*c, 255); return Image.fromarray(A, 'RGBA')
def _mirror(s, m, c, k, turn):      # Mirror Charm: a silver hand mirror; turn = how far it is turned from us
    R_ = ry(turn); a = lambda x, y, z=0: V(*c) + R_ @ V(x * k, y * k, z * k)
    s.group(.4); s.ell(m('silver'), a(0, 4), (10.4 * k, 12.4 * k, 2.6 * k), R_); s.group(); s.ell(m('glass'), a(0, 4, -2.6), (7.6 * k, 9.6 * k, 1.4 * k), R_)
    s.group(.6); s.cone(m('silver'), a(0, -8), a(0, -19), 2.6 * k, 2.0 * k); s.ell(m('silver'), a(0, -20), (3.4 * k, 2.6 * k, 2.4 * k), R_); s.ell(m('silver'), a(0, 17.4), (3.0 * k, 2.2 * k, 1.8 * k), R_)
    s.group(); s.chain(m('white'), [a(-4.6, 6, -4.4), a(-1, 11, -4.4)], [1.1 * k, 1.1 * k])
MIRCOL = dict(skin='#ffffff', silver=('#4a5668', '#7c8ca2', '#b4c4d6', '#dce8f2', '#ffffff'), glass=('#4a7a94', '#7ab0c8', '#b0dcec', '#d8f2fa', '#ffffff'), white='#ffffff')
def _cube(s, m, c, k, spin):      # EMP Apparatus: a black cube, tipped towards us, with raised purple corners
    R_ = rz(8) @ rx(24) @ ry(spin); h = 9.0 * k; s.group(.3); s.box(m('black'), V(*c), (h, h, h), R_, rd=1.2 * k)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1): s.group(); s.box(m('purple'), V(*c) + R_ @ V(x * h, y * h, z * h), (2.7 * k, 2.7 * k, 2.7 * k), R_, rd=.7 * k)
CUBECOL = dict(skin='#ffffff', black=('#07060c', '#14121f', '#221f34', '#34304c', '#4c4668'), purple=('#3a1466', '#6420a8', '#9a3ce0', '#c478ff', '#ecc8ff'))
@fx('mirror', (44, 56, 22, 28), [('fx', 6, 8, True)])
def mirror(a, i, n):      # pictures 0 to 3: it turns a little to and fro; 4 and 5: it flashes
    im = solid((44, 56, 22, 28), MIRCOL, lambda s, m: _mirror(s, m, (0, 0, 0), 1.0, [18, 28, 38, 28, 8, 0][i]), 0, 6)
    return _star(_star(im, 26, 18, 7.0 if i == 4 else 4.6), 16, 30, 3.0) if i >= 4 else im
@fx('empcube', (48, 48, 24, 24), [('fx', 8, 10, True)])
def empcube(a, i, n): return solid((48, 48, 24, 24), CUBECOL, lambda s, m: _cube(s, m, (0, 0, 0), 1.0, 90 * i / n + 12), 0, 6)
def ic89(k):
    if k == 'mirror': return _star(solid((48, 48, 24, 24), MIRCOL, lambda s, m: _mirror(s, m, (1, 0, 0), 1.0, 24), 0, 6), 40, 9, 4.0)
    if k == 'emp': return _star(_star(solid((48, 48, 24, 24), CUBECOL, lambda s, m: _cube(s, m, (0, 0, 0), 1.22, 34), 0, 6), 42, 8, 4.0, (255, 150, 230)), 6, 40, 3.2, (214, 130, 255))
    from PIL import ImageDraw
    big = Image.new('RGBA', (48, 48), (0, 0, 0, 0)); d = ImageDraw.Draw(big); edge = (24, 18, 32, 255)
    def poly(pts, col): d.polygon(pts, fill=col, outline=edge)
    if k == 'blessing':      # a fist, and lightning round it
        d.rounded_rectangle([13, 17, 33, 34], 5, fill=(232, 178, 132, 255), outline=edge); d.rectangle([17, 34, 29, 42], fill=(70, 96, 170, 255), outline=edge)
        for x in (18, 23, 28): d.line([x, 18, x, 25], fill=(150, 98, 72, 255))
        d.line([14, 26, 26, 27], fill=(150, 98, 72, 255))
        for pts in ([(4, 30), (12, 21), (8, 18), (17, 7), (15, 14), (24, 10)], [(44, 12), (35, 17), (41, 24), (34, 30), (43, 36), (36, 44)]):
            d.line(pts, fill=edge, width=5); d.line(pts, fill=(90, 160, 255, 255), width=3); d.line(pts, fill=(235, 248, 255, 255), width=1)
        return _star(big, 36, 6, 4.0)
    if k == 'magicskin':      # a shape of a man in a ghostly blue rim
        for grow, col in ((7, (80, 150, 255, 110)), (4, (130, 200, 255, 220)), (1, edge)):
            d.ellipse([18 - grow, 7 - grow, 30 + grow, 19 + grow], fill=col); d.rounded_rectangle([14 - grow, 19 - grow, 34 + grow, 40 + grow], 6, fill=col)
        d.ellipse([18, 7, 30, 19], fill=(46, 66, 120, 255)); d.rounded_rectangle([14, 19, 34, 40], 6, fill=(46, 66, 120, 255)); d.line([19, 23, 19, 34], fill=(120, 170, 240, 255), width=2)
        return _star(big, 40, 9, 3.6)
    if k == 'decoy':      # the little straw man
        d.rectangle([22, 36, 26, 45], fill=(122, 74, 42, 255), outline=edge)
        poly([(6, 22), (20, 20), (20, 25), (7, 28)], (224, 176, 72, 255)); poly([(42, 22), (28, 20), (28, 25), (41, 28)], (224, 176, 72, 255))
        poly([(18, 19), (30, 19), (34, 38), (29, 35), (24, 39), (19, 35), (14, 38)], (240, 192, 80, 255))
        d.ellipse([16, 5, 32, 20], fill=(240, 206, 120, 255), outline=edge); d.rectangle([18, 19, 30, 22], fill=(150, 40, 40, 255), outline=edge)
        for x in (21, 27): d.line([x - 1, 11, x + 1, 13], fill=edge); d.line([x + 1, 11, x - 1, 13], fill=edge)
        d.line([21, 16, 27, 16], fill=edge)
        return _star(big, 40, 9, 3.6, (255, 240, 180))
def _icon(k):
    import iconset; return iconset.icon(k, iconset.owners().get(k, 'perk'))      # every icon is made the same way now: iconset.py
def _icon_old(k):
    if k in ('blessing', 'mirror', 'magicskin', 'decoy', 'emp'): return ic89(k)
    if k in skillicons.I: return skillicons.icon(k)      # skills
    if k in NEW71: return ic71(k)
    if k in NEW91: return ic91(k)
    if k in NEW92: return ic92(k)
    if k == 'necro': return _star(_star(solid((48, 48, 24, 24), BOOK, book_build(6, 1.24), 10, 8), 42, 7, 4.0, (226, 190, 255)), 6, 42, 3.2, (200, 140, 255))
    if k == 'ankh': return _star(_star(solid((48, 48, 24, 24), ANKH, ankh_build(1.08), 14, 6), 41, 12, 4.4), 7, 38, 3.2, (255, 236, 150))
    if k == 'drake':      # Baby Drake himself
        s_, m_, _, _ = creatures.babydrake('fly', 1, 8); return _star(render(s_, m_, 48, 48, 27, 24), 41, 40, 3.6, (255, 214, 110))
    if k == 'spirit':
        X, Y = grid(48, 48); x, y = X - 24, Y - 24; r = np.hypot(x, y); th = np.arctan2(y, x); sw = np.sin(th * 2 + r * .27 - .6); F = np.where(r < 15, np.clip(.24 + .62 * np.clip(1 - r / 15, 0, 1) + .26 * (sw > .25) * (r > 4), .16, 1), 0); W = np.where((np.abs(np.mod(th + r * .16, 2 * math.pi / 3) - math.pi / 3) < .34) & (r > 17.6) & (r < 23), .62, 0)
        return _star(L.dots(L.stack(L.ramp(F, 'ice', clean=3), L.ramp(W, 'ice', clean=3)), [(18, 16, 4, (255, 255, 255), 255), (23, 13, 2, (255, 255, 255), 255)]), 41, 8, 4.0)
    def B(s, m):
        if k == 'hp':
            c = V(-1, 1, 0); s.group(2)
            for z in (-1, 1): s.ell(m('red'), c + V(z * 8, 5.6, 0), (9.6, 9.4, 7), rz(z * -18)); s.cone(m('red'), c + V(z * 9, 3, 0), c + V(0, -15.6, 0), 7.8, 1.4)
            s.ell(m('red'), c, (9, 9, 7)); s.group(); [s.box(m('white'), V(11.5, -9.5, -12), h, rd=.6) for h in ((6.4, 2.1, 1.6), (2.1, 6.4, 1.6))]
        elif k == 'lasting':      # a flask with its own hourglass
            q = rz(-8); al = dict(fire_='green', cork='leath'); phial('flame')(s, lambda n: m(al.get(n, n)), q)
            s.group(); s.ring(m('gold'), V(10.5, -9.5, -13), V(0, 0, 1), 8.6, 1.2); s.group(); s.ell(m('white'), V(10.5, -9.5, -14), (7.0, 7.0, .8)); s.group(); s.cone(m('red'), V(10.5, -9.5, -16), V(10.5, -4.6, -16), .9); s.cone(m('red'), V(10.5, -9.5, -16), V(14.2, -9.5, -16), .9)
        elif k == 'chain':      # a hoe, and a rope round it
            import newcast2 as N2; b_ = type('B', (), dict(s=s, m=lambda _, n: m(dict(wood_='leath', iron_='steel').get(n, n)), st=dict(blen=22), p={}))(); d = norm(V(.52, 1, 0)); N2.hoe(b_, V(-4, -8, 0), d); s.group(); s.chain(m('gold'), [V(-3 + 11.5 * math.cos(t), -7 + 5.4 * math.sin(t), -9 - 5 * math.sin(t)) for t in np.linspace(.3, TAU_ + .3, 26)], [1.7] * 26); g = s.g; s.tex.append(((g,), lambda P, N: np.where(np.mod(np.arctan2(P[:, 1] + 7, P[:, 0] + 3) * 6, 2.2) < .8, -1, 0)))
        elif k == 'dmg':
            d = norm(V(1, 1, 0)); w = V(-d[1], d[0], 0); s.group(.6); s.cone(m('steel'), d * -6, d * 15, 3.4, 3.0); s.cone(m('steel'), d * 15, d * 23, 3.0, .3); g = s.g; s.tex.append(((g,), lambda P, N: np.where(np.abs(P @ w) < .7, -1, 0))); s.group(); s.cone(m('gold'), d * -7 - w * 8.4, d * -7 + w * 8.4, 2.0); [s.ell(m('gold'), d * -7 + w * 8.8 * q, (2.7, 2.7, 2.7)) for q in (-1, 1)]; s.group(); s.cone(m('leath'), d * -8, d * -17, 2.2); s.group(); s.ell(m('gold'), d * -19.4, (3.2, 3.2, 3.2))
        elif k == 'dr':      # Iron Skin: a steel breastplate
            s.group(2.2); s.ell(m('steel'), V(-6.2, 4, 0), (9.4, 10.4, 8)); s.ell(m('steel'), V(6.2, 4, 0), (9.4, 10.4, 8)); s.group(1.6); s.cone(m('steel'), V(0, 0, 1), V(0, -13.6, 1), 11.6, 9.2)
            for q in (-1, 1): s.group(1); s.ell(m('steel'), V(q * 15.6, 9.4, 0), (6.6, 6.0, 7), rz(q * -24)); s.group(); s.ell(m('gold'), V(q * 15.4, 12.8, -3), (5.2, 1.5, 4.4), rz(q * -24))
            s.group(); s.chain(m('gold'), [V(-7.4, 14.6, -4), V(0, 11.4, -8), V(7.4, 14.6, -4)], [1.7, 1.7, 1.7]); s.group(); s.cone(m('gold'), V(0, 8, -9.4), V(0, -10, -9.4), 1.3); s.group(.6); s.box(m('leath'), V(0, -17.6, 0), (10.6, 2.0, 9), rd=1.2); s.group(); s.box(m('gold'), V(0, -17.6, -9), (2.8, 2.6, 1.2), rd=.6)
        elif k == 'dur':
            s.group(1.4); [s.ell(m('glass'), V(0, q * 8.6, 0), (9.2, 7.4, 8)) for q in (-1, 1)]; [s.cone(m('glass'), V(0, q * 6, 0), V(0, 0, 0), 5.4, 1.5) for q in (-1, 1)]; s.group(1); s.ell(m('sand'), V(0, 6.4, -6), (5.6, 2.6, 3)); s.cone(m('sand'), V(0, 5.4, -6), V(0, 1.6, -4), 3.4, .8); s.group(); s.cone(m('sand'), V(0, 0, -4), V(0, -7, -5), .8); s.group(1); s.ell(m('sand'), V(0, -10.6, -5), (7.6, 3.8, 4.4)); s.group()
            for q in (-1, 1): s.box(m('gold'), V(0, q * 17.4, 0), (12.6, 2.2, 7), rd=1.6)
            s.group(); [s.cone(m('gold'), V(x, -15, -2), V(x, 15, -2), 1.3) for x in (-11.4, 11.4)]
        elif k == 'energy':      # Energy Boost: a bright crystal with a plus
            for x, y, h, w, a in ((0, 0, 19, 6.6, 0), (-8.6, -6, 11, 4.4, 16), (8.6, -7, 10, 4.2, -18)):
                u = rz(a) @ V(0, 1, 0); o = V(x, y, 0); s.group(.5); s.cone(m('blue'), o - u * h * .45, o + u * h * .35, w * .8, w); s.cone(m('blue'), o + u * h * .35, o + u * h, w, .3); s.cone(m('blue'), o - u * h * .45, o - u * h * .85, w * .8, .4)
            s.group(); [s.box(m('white'), V(12, -11.5, -12), h, rd=.6) for h in ((6.0, 2.0, 1.6), (2.0, 6.0, 1.6))]
        elif k == 'vamp':      # Vampiric Presence: two fangs in red gums, and what drips from them
            s.group(1.6); s.chain(m('red'), [V(-14, 9, 0), V(-6, 13, -2), V(0, 11.6, -2), V(6, 13, -2), V(14, 9, 0)], [4.2, 5.4, 5.0, 5.4, 4.2])
            for q in (-1, 1): s.group(.5); s.cone(m('white'), V(q * 8, 9, -4), V(q * 7.0, -9, -4), 4.0, .4)
            for q in (-3, 0, 3): s.group(.4); s.cone(m('white'), V(q * .95, 9, -4), V(q * .95, 4, -4), 2.0, 1.3)
            s.group(1); s.ell(m('red'), V(-7, -15.4, -5), (3.4, 3.4, 3)); s.cone(m('red'), V(-7, -14, -5), V(-7, -8.6, -5), 2.6, .4)
        elif k == 'icy':      # Icy Touch: a frozen star
            for q in range(6):
                a = q * math.pi / 3 + math.pi / 6; u = V(math.cos(a), math.sin(a), 0); w = V(-u[1], u[0], 0); s.group(.4); s.cone(m('glass'), u * 1, u * 19, 2.3, 1.1)
                for t, L_ in ((8.5, 6.4), (13.5, 4.6)): [s.cone(m('glass'), u * t, u * (t + L_ * .7) + w * z * L_, 1.5, .5) for z in (-1, 1)]
            s.group(); s.ell(m('blue'), V(0, 0, -2), (4.6, 4.6, 3.6))
        elif k == 'boots':
            s.group(1.4); s.cone(m('leath'), V(0, -9, 0), V(-1, 7.6, 0), 7.0, 6.6); s.ell(m('leath'), V(8, -10.4, 0), (10, 5.6, 6)); s.ell(m('leath'), V(0, -10, 0), (7.4, 6.4, 6.4)); s.group(); s.box(m('sole'), V(5, -16.4, 0), (13, 1.7, 6), rd=1); s.group(); s.box(m('gold'), V(-1.1, 13.4, 0), (8.2, 2.6, 7), rd=1.8)
            for q, (a, L) in enumerate(((158, 19), (178, 17), (198, 13))): v = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0); s.group(); s.ell(m('white'), V(-3, 4 - q * 3.6, -8) + v * L * .5, (L * .54, 2.9, 1.2), frame_from(v, V(0, 0, 1) if 0 else V(-v[1], v[0], 0)))
        elif k == 'thunder':
            P = [V(5, 21, 0), V(-11, -2, 0), V(-1, -1, 0), V(-6, -21, 0), V(12, 4, 0), V(2, 4, 0), V(12, 21, 0)]; s.group(.4)
            for a, b, c in ((0, 1, 5), (1, 2, 5), (0, 5, 6), (2, 3, 4), (2, 4, 5)): s.tri(m('gold'), P[a], P[b], P[c], 1.8)
        elif k == 'heal': s.group(); s.box(m('green'), V(-1, 0, 0), (15.5, 5.6, 4), rd=1.4); s.box(m('green'), V(-1, 0, 0), (5.6, 15.5, 4), rd=1.4)
        elif k == 'flame':
            s.group(3); s.ell(m('fire'), V(0, -8, 0), (12.4, 11, 7)); s.cone(m('fire'), V(-1, -4, 0), V(2.4, 11, 0), 10, 4.6); s.cone(m('fire'), V(2.4, 11, 0), V(-1.6, 21, 0), 4.6, .5); s.cone(m('fire'), V(-8, -6, 0), V(-12.4, 7, 0), 5.4, .5); s.cone(m('fire'), V(8, -6, 0), V(13, 5, 0), 5.4, .5)
            s.group(2); s.ell(m('fire2'), V(0, -10.4, -6), (7.6, 7, 3)); s.cone(m('fire2'), V(0, -8, -6), V(1.2, 6, -6), 5.4, .5);
        elif k == 'flameA':
            s.group(); s.ring(m('ember'), V(0, -9, 0), norm(V(0, 1, -.42)), 13.6, 3.0)
            for q in range(9):
                a = q / 9 * TAU_ + .35; o = V(math.cos(a) * 14, -9 - math.sin(a) * 5.8, math.sin(a) * -13); h = 13 + 5 * ((q * 5) % 3); s.group(.8); s.cone(m('fire'), o, o + V(1.2, h * .45, 0), 4.0, 3.0); s.cone(m('fire'), o + V(1.2, h * .45, 0), o + V(-.8, h, 0), 3.0, .4); s.group(); s.ell(m('fire2'), o + V(.4, 1.6, -3.4), (1.8, 3.8, 1.2))
        elif k == 'guard':
            s.group(1); Q = [V(-14.4, 16, 0), V(14.4, 16, 0), V(14, 1, 0), V(10, -9, 0), V(0, -19, 0), V(-10, -9, 0), V(-14, 1, 0)]; o = V(0, 3, -5); [s.tri(m('blue'), o, Q[q], Q[(q + 1) % 7], 1.4) for q in range(7)]; s.group(); s.chain(m('gold'), [V(-14, 17, -3), V(14, 17, -3)], [2.0, 2.0]); s.group(); s.cone(m('white'), V(0, 11.5, -12), V(0, -10, -12), 2.3, 1.6); s.cone(m('white'), V(-7.6, 3.6, -12), V(7.6, 3.6, -12), 2.2)
        elif k == 'thorns':
            for q in range(14):
                a, b = q / 14 * TAU_, (q + 1.1) / 14 * TAU_; f = lambda t: V(math.cos(t) * 13, math.sin(t) * 13, 3.4 * math.sin(3 * t)); s.group(1); s.cone(m('vine'), f(a), f(b), 2.7)
                if q % 2 == 0: u = norm(V(math.cos(a), math.sin(a), 0)); s.group(); s.cone(m('spike'), f(a) + u * 1.6, f(a) + u * 8.4 + V(-u[1], u[0], 0) * 2.4, 1.9, .3)
            for q, (r, y) in enumerate(((6.4, 0), (4.4, -2), (2.4, -4))): s.group(); s.ell(m('red'), V(-9.2 + q * .5, -8.2 + q * .5, -7 + y * 1.6), (r, r * .92, 3)) 
        elif k == 'blade':      # Art of the Blade: two crossed swords
            for q in (-1, 1):
                d = norm(V(q, 1.06, 0)); w = V(-d[1], d[0], 0); z = -4 if q > 0 else 0; o = V(0, -1, z); s.group(.6); s.cone(m('steel'), o - d * 9, o + d * 15, 2.9, 2.5); s.cone(m('steel'), o + d * 15, o + d * 22, 2.5, .3); s.group(); s.cone(m('gold'), o - d * 9.6 - w * 6.6, o - d * 9.6 + w * 6.6, 1.8); s.group(); s.cone(m('leath'), o - d * 10, o - d * 17, 1.9, 1.7); s.group(); s.ell(m('gold'), o - d * 18.4, (2.3, 2.3, 2.3))
        elif k == 'ricochet':      # Ricochet Bullet: down onto a steel plate, and off again somewhere else
            s.group(.6); s.box(m('steel'), V(-5, -17, 0), (12.5, 2.4, 5), rd=1.2); s.group(); d = norm(V(.92, 1, 0)); o = V(9.5, 6.2, 1)
            for q in range(4): t = q / 4; s.ell(m('grey'), V(-20 + 15 * t, 13 - 25 * t, 0), (1.5 + .35 * q,) * 3)
            for q in (1, 2): t = q / 3.2; s.ell(m('gold'), V(-4, -12, 0) * (1 - t) + (o - d * 7) * t, (1.5 + .3 * q,) * 3)
            s.group(.8); s.cone(m('gold'), o - d * 5, o + d * 3.4, 4.6, 4.5); s.group(); s.cone(m('gold'), o - d * 6.4, o - d * 4.6, 5.4, 5.4); s.group(.8); s.cone(m('leath'), o + d * 3.8, o + d * 7, 4.4, 3.6); s.cone(m('leath'), o + d * 7, o + d * 10.6, 3.6, .9)
        elif k == 'clear':      # Clear Mind: a calm blue spiral
            P_ = []; N_ = 46
            for q in range(N_): t = q / (N_ - 1); an_ = t * 4.1 * math.pi + .4; r = 2.4 + 15.4 * t; P_.append(V(math.cos(an_) * r, math.sin(an_) * r, 0))
            s.group(.5); s.chain(m('blue'), P_, [1.2 + 1.3 * q / N_ for q in range(N_)]); s.group(); s.ell(m('white'), V(0, 0, -5), (3.2, 3.2, 2.4))
        elif k == 'wolf':      # Wolf Pack: a brown wolf's head, from the front
            s.group(1.6); s.ell(m('fur_'), V(0, 1, 0), (12.6, 11.4, 8)); s.cone(m('fur_'), V(-8, 3, 1), V(-15, -7, 1), 7, .8); s.cone(m('fur_'), V(8, 3, 1), V(15, -7, 1), 7, .8)
            for q in (-1, 1): s.group(.8); s.cone(m('fur_'), V(q * 7.4, 8, 1), V(q * 11, 21, 1), 5.4, .5); s.group(); s.cone(m('red'), V(q * 7.8, 9.6, -4), V(q * 10.4, 17, -2.4), 2.4, .3)
            s.group(1.4); s.cone(m('pale_'), V(0, -2, -5), V(0, -12, -8), 7.0, 4.2); s.group(); s.ell(m('sole'), V(0, -9.6, -13), (3.4, 2.5, 2)); s.group()
            for q in (-1, 1): s.group(); s.ell(m('sand'), V(q * 5.8, 3.2, -8.4), (2.9, 1.9, 1.4), rz(q * 22)); s.group(); s.cone(m('white'), V(q * 2.6, -13, -10), V(q * 2.6, -18, -10), 1.4, .3)
        elif k == 'restore':      # Restorative Mastery: a heart held in gold with a cross on it
            c = V(0, 1, 0); s.group(2)
            for z in (-1, 1): s.ell(m('red'), c + V(z * 7.4, 5, 0), (8.8, 8.6, 6.4), rz(z * -18)); s.cone(m('red'), c + V(z * 8.2, 3, 0), c + V(0, -14.6, 0), 7.2, 1.4)
            s.ell(m('red'), c, (8.4, 8.4, 6.4)); s.group(); [s.box(m('gold'), V(0, 2.6, -9), h_, rd=.6) for h_ in ((7.4, 2.3, 1.6), (2.3, 8.6, 1.6))]
            for z in (-1, 1): s.group(); s.chain(m('gold'), [V(z * 6, -17, 1), V(z * 15, -12, 1), V(z * 19, -2, 1), V(z * 19, 7, 1)], [1.6, 2.3, 2.1, .8])
        elif k == 'crit':      # Deadly Precision: a throwing star dead centre on a target
            s.group(); s.ring(m('red'), V(0, 0, 3), V(0, 0, 1), 16.6, 2.6); s.group(); s.ring(m('white'), V(0, 0, 3), V(0, 0, 1), 10.8, 2.2); s.group(.4)
            for q in range(4): a_ = q * math.pi / 2 + .42; u = V(math.cos(a_), math.sin(a_), 0); w = V(-u[1], u[0], 0); s.tri(m('steel'), u * 20 + V(0, 0, -5), w * 5 + V(0, 0, -5), w * -5 + V(0, 0, -5), 1.3)
            s.group(); s.ell(m('sole'), V(0, 0, -8), (2.6, 2.6, 1.4))
        elif k == 'hellfire':      # Hellfire: a horned skull burning
            s.group(3); s.ell(m('fire'), V(0, 0, 4), (15, 13, 5)); [s.cone(m('fire'), V(x, 2, 4), V(x * 1.25 + 1, h_, 4), 6.4, .5) for x, h_ in ((-11, 14), (-4, 21), (4, 19), (11, 15))]
            s.group(1.6); s.ell(m('white'), V(0, 0, -4), (10, 9.2, 7)); s.cone(m('white'), V(0, -6, -5), V(0, -13, -5), 6.4, 5.4)
            for q in (-1, 1): s.group(); s.ell(m('sole'), V(q * 4.2, -.6, -11), (3.0, 3.2, 1.4), rz(q * 16)); s.group(); s.ell(m('fire2'), V(q * 4.2, -.8, -12.6), (1.2, 1.3, .8)); s.group(.6); s.chain(m('ember'), [V(q * 8, 5, -4), V(q * 14.6, 8, -4), V(q * 15.6, 16, -4)], [3.0, 2.3, .4])
            for q in (-3, 0, 3): s.group(); s.box(m('sole'), V(q, -13, -11), (.6, 2.6, .8), rd=.2)
        elif k == 'taste':      # Taste for Blood: a fat drop of blood and two small ones
            for x, y, r in ((-1, -5, 11.4), (13, 9, 4.4), (-14, 11, 3.4)): s.group(2); s.ell(m('red'), V(x, y, 0), (r, r, r * .7)); s.cone(m('red'), V(x, y + r * .35, 0), V(x, y + r * 1.25, 0), r * .86, r * .40); s.cone(m('red'), V(x, y + r * 1.25, 0), V(x + r * .1, y + r * 2.1, 0), r * .40, .3)
            s.group(); s.ell(m('white'), V(-6, -3, -8), (2.0, 3.4, 1), rz(-24))
        elif k == 'shroud':      # Phantom shroud: an empty hood of smoke
            s.group(2.4); s.ell(m('smoke'), V(0, 8, 2), (11.4, 12, 9)); s.cone(m('smoke'), V(0, 4, 2), V(-1, -13, 2), 11, 14); [s.cone(m('smoke'), V(x, -10, 2), V(x * 1.3 + 1, y, 2), 5.6, .5) for x, y in ((-11, -21), (-4, -18), (4, -22), (11, -17))]
            s.group(); s.ell(m('void'), V(1, 6, -7), (7.2, 8.6, 2.4)); [(s.group(), s.ell(m('blue'), V(1 + q * 3.1, 7, -10), (1.8, 1.3, .8), rz(q * 18))) for q in (-1, 1)]
        elif k == 'agility':      # Hands of the Wolf: a golden spiral round an open hand
            s.group(1); s.ell(m('sand2'), V(0, -4, 0), (6.4, 7, 3.6)); [s.cone(m('sand2'), V(x, 0, 0), V(x * 1.5, 11 - abs(x) * .4, 0), 2.1, 1.7) for x in (-4.6, -1.5, 1.6, 4.7)]; s.cone(m('sand2'), V(5, -5, 0), V(11, 1, 0), 2.3, 1.8); s.cone(m('sand2'), V(0, -9, 0), V(0, -17, 0), 4.4, 4.8)
            for q0 in (0, math.pi): P_ = [V(math.cos(q0 + t * 3.9) * (7 + 12.6 * t), math.sin(q0 + t * 3.9) * (7 + 12.6 * t) - 1, -6) for t in np.linspace(0, 1, 24)]; s.group(.4); s.chain(m('gold'), P_, [.7 + 1.9 * math.sin(math.pi * min(1, q / 23 * .9 + .1)) for q in range(24)])
        elif k == 'effic':      # Energy efficiency: a blue crystal of energy that gives off rays
            s.group(.6); s.ell(m('blue'), V(0, -3, 0), (7.4, 9.4, 6)); s.cone(m('blue'), V(0, 2, 0), V(0, 13, 0), 6.6, .6); s.group(); s.ell(m('white'), V(-2.4, -1, -6), (1.7, 3.2, .8), rz(-18))
            for q in range(9): a_ = math.radians(-28 + q * 29.5); u = V(math.cos(a_), math.sin(a_), 0); r_ = 1 if q % 2 else .84; s.group(); s.cone(m('blue'), u * 14 * (1.12 if 60 < math.degrees(a_) < 120 else 1), u * 21.4 * r_, 1.3, .8)
        elif k == 'hammer':
            T = rz(-34); p = lambda x, y, z=0: T @ V(x, y - 3, z); s.group(.8); s.cone(m('leath'), p(0, -17), p(0, 8), 2.3); [s.cone(m('gold'), p(0, y), p(0, y + 2), 3.0) for y in (-10, -4)]; s.group(); s.ell(m('gold'), p(0, -18), (3, 3, 3)); s.group(); s.box(m('steel'), p(0, 13), (10.4, 7, 6.4), T, rd=1.2); [s.box(m('gold'), p(q * 11.4, 13), (2.0, 8.2, 7.4), T, rd=1) for q in (-1, 1)]; s.group(); s.box(m('gold'), p(0, 13, -7), (4.8, 1.3, .8), T, rd=.3); s.box(m('gold'), p(0, 13, -7), (1.3, 4.8, .8), T, rd=.3)
        elif k == 'anchor2':      # Another Anchor: two of them, crossed
            import newcast
            for q, z in ((24, 5), (-24, -5)): R_ = rz(q); newcast.anchor(s, m, R_ @ V(0, 17.6, z), R_, 1.16, 'steel' if z > 0 else 'gold')
        elif k == 'shock':      # Lingering Shock: a bolt with a ring of sparks that will not go out
            P_ = [(3, 21), (-10, 1), (-1.6, 1), (-5.4, -20), (10.6, 4), (1.6, 4), (9, 21)]; s.group(.6); v = [V(x, y, 0) for x, y in P_]; s.quad(m('blue'), v[0], v[1], v[2], v[5], 2.4); s.tri(m('blue'), v[0], v[5], v[6], 2.4); s.tri(m('blue'), v[2], v[3], v[4], 2.4); s.tri(m('blue'), v[2], v[4], v[5], 2.4)
            for q in range(7): a_ = .5 + q * .9; u = V(math.cos(a_) * 19.5, math.sin(a_) * 19.5, 3); w = V(-math.sin(a_), math.cos(a_), 0); s.group(); s.chain(m('gold'), [u - w * 4.2, u + V(*(u[:2] * .10), 0), u - V(*(u[:2] * .08), 0) + w * 1.6, u + w * 5.0], [1.0, 1.3, 1.2, .6])
        elif k == 'kraken':      # Kraken's Tentacles: three of them curling up out of the dark
            s.group(); s.ell(m('void'), V(0, -20, 4), (17, 4.6, 4))
            for P_, r0, z in (([(-5, -21), (-12, -12), (-15, -1), (-11, 9), (-3, 12), (1, 6), (-3, 2)], 4.6, 1), ([(6, -21), (13, -13), (17, -3), (15, 7), (8, 9), (6, 3)], 4.2, 2), ([(1, -21), (0, -10), (4, 1), (4, 12), (-1, 20), (-9, 20), (-10, 14)], 5.4, -5)):
                Q_ = []
                for j in range(len(P_) - 1):
                    a_, b_, c_, d_ = (np.array(P_[max(0, min(len(P_) - 1, j + o))], float) for o in (-1, 0, 1, 2)); Q_ += [.5 * (2 * b_ + (c_ - a_) * t + (2 * a_ - 5 * b_ + 4 * c_ - d_) * t * t + (3 * b_ - a_ - 3 * c_ + d_) * t ** 3) for t in np.arange(4) / 4]
                Q_.append(np.array(P_[-1], float)); n_ = len(Q_) - 1; s.group(.5); s.chain(m('sea'), [V(x, y, z) for x, y in Q_], [r0 * (1 - .72 * j / n_) for j in range(n_ + 1)]); s.group()
                for j in range(3, n_ - 1, 3): q_ = Q_[j]; g_ = Q_[j + 1] - Q_[j - 1]; g_ = g_ / (np.hypot(*g_) + 1e-6); r_ = r0 * (1 - .72 * j / n_); s.ell(m('sand2'), V(q_[0] - g_[1] * r_ * .45, q_[1] + g_[0] * r_ * .45, z - r_ * .85), (r_ * .34, r_ * .34, .8))
        elif k == 'stone': _gem(s, m, (0, 0, 0), 10.4, 20, .3, 'ruby')
        elif k == 'dream':      # Eyes of the Dreamer
            for q in (-1, 1): s.group(); s.ell(m('sea'), V(q * 10, 1, 2), (10.4, 9, 4), rz(q * 18)); s.group(); s.ell(m('gold'), V(q * 10, 0, -4), (8, 4.6, 2.4), rz(q * 20)); s.group(); s.ell(m('sand3'), V(q * 9.6, 0, -7), (4.4, 2.5, 1.4), rz(q * 20))
            [(s.group(.6), s.chain(m('sea'), [V(x, -8, 0), V(x * 1.1, -14, 0), V(x * 1.1 + 1.6, -19 + abs(x) * .3, 0)], [2.6, 2.1, .8])) for x in (-9, -3, 3, 9)]
        elif k == 'dog':
            s.group(1.6); s.ell(m('pad'), V(0, -6.6, 0), (11.4, 8.6, 5)); s.ell(m('pad'), V(-6, -10, 0), (6, 5, 4)); s.ell(m('pad'), V(6, -10, 0), (6, 5, 4))
            for x, y, a in ((-15, 3.6, 24), (-5.8, 11.6, 8), (5.8, 11.6, -8), (15, 3.6, -24)): s.group(); s.ell(m('pad'), V(x, y, 0), (4.4, 6.2, 4), rz(a))
    if k in ('demon', 'angel', 'celestial'):
        im = _rescene(k, wing_scene(k, -1, .3)[1])
        if k == 'angel': return im
        return _star(_star(im, 39, 8, 4.4), 8, 40, 3.2, (206, 232, 255)) if k == 'celestial' else im
    if k == 'stoneform': import monsters as MO; return MO.bust(MO.gargoyle, .76, 4)
    if k == 'frenzy': import monsters as MO; return MO.bust(MO.murderer, .60)
    if k == 'lurkfeet': import monsters as MO; return MO.bust(MO.lurker, .52)
    if k == 'deathtouch':      # a hand of bone in a red light
        import creatures as cr; from flesh import hand; from cast import disc as dk; s_ = cr.Scene(1.0, 0, 0); m_ = cr.Mats(dict(bone=('#5c5548', '#948a74', '#cabfa4', '#e4dcc4', '#faf5e6'), robe=('#0d0c14', '#1a1826', '#2a273a', '#3f3b54', '#5e5876'))); s_.group(1); s_.cone(m_('robe'), V(0, -23, 2), V(0, -11, 1), 9.5, 7.6); hand(s_, m_('bone'), V(0, -9, 0), V(0, 1, 0), V(0, 0, -1), .22, 1.18, .55, 1, 1.15, None, None, .80); s_.under.append(dk([(22, (255, 24, 40, 60)), (17, (255, 34, 44, 100)), (12, (255, 80, 80, 130))], V(0, 2, 0))); return render(s_, m_.l, 48, 48, 24, 25)
    if k == 'helper':      # Jack's little helper: his head, a small pumpkin with lit eyes
        import harvest, creatures as cr; m_ = cr.Mats(dict(harvest.COLS)); s_ = cr.Scene(1.0, 30, 7); harvest.pumpkin(s_, m_, V(0, 0, 0), ry(14), 15.5, 1, .5); return render(s_, m_.l, 48, 48, 24, 27)
    im = solid((48, 48, 24, 24), ICOL, B, *(dict(boots=(0, 8), dur=(0, 6), dr=(12, 6), flameA=(0, 0)).get(k, (0, 0)))); return _star(_star(im, 41, 8, 4.0), 6, 40, 3.4) if k == 'heal' else _star(im, 20, 33, 5.4, (255, 244, 190)) if k == 'ricochet' else im
def ic91(k):      # v0.1.91: the second perk of every fighter
    def B(s, m):
        if k == 'mastery':      # a crossbow with a bolt on it
            d = norm(V(.8, 1, 0)); w = V(-d[1], d[0], 0); s.group(.6); s.cone(m('leath'), d * -20, d * 9, 3.4, 2.6); s.group(); s.box(m('gold'), d * -8 + V(0, 0, -2), (3.6, 1.6, 3), frame_from(w, d))
            tips = [d * 1 + w * q * 17 for q in (-1, 1)]; s.group(); s.chain(m('white'), [tips[0], d * -7, tips[1]], [.8, .8, .8]); s.group(.5); s.chain(m('steel'), [tips[0], d * 7 - w * 11, d * 10, d * 7 + w * 11, tips[1]], [1.3, 2.3, 2.9, 2.3, 1.3])
            s.group(); s.cone(m('gold'), d * -7 + V(0, 0, -6), d * 15 + V(0, 0, -6), 1.4); s.group(); s.cone(m('steel'), d * 14 + V(0, 0, -6), d * 23 + V(0, 0, -6), 3.4, .3)
        elif k == 'pointblank':      # looking down the barrel
            for q in range(8): a_ = q * math.pi / 4 + .2; u = V(math.cos(a_), math.sin(a_), 0); s.group(.6); s.cone(m('fire'), u * 8 + V(0, 0, 5), u * (22 if q % 2 else 17) + V(0, 0, 5), 5.6, .5); s.group(); s.cone(m('fire2'), u * 8 + V(0, 0, 1), u * (17 if q % 2 else 13.5) + V(0, 0, 1), 2.8, .4)
            s.group(); s.ell(m('steel'), V(0, 0, -3), (11.6, 11.6, 4)); s.group(); s.ell(m('void'), V(0, 0, -8), (7.2, 7.2, 2.4)); s.group(); s.ell(m('gold'), V(0, 0, -11), (3.4, 3.4, 1.4)); s.group(); s.cone(m('gold'), V(0, 12, -6), V(0, 16, -6), 1.6, 1.3)
        elif k == 'weaver':      # fire, ice and leaf, one after the other round a circle
            for q, c in enumerate(('fire', 'blue', 'green')):
                a0 = math.pi / 2 - q * TAU_ / 3; s.group(.4); s.chain(m(c), [V(math.cos(a0 + t) * 14.5, math.sin(a0 + t) * 14.5 - 1, 0) for t in np.linspace(0, 1.45, 12)], list(np.linspace(3.4, .6, 12))); s.group(); s.ell(m(c), V(math.cos(a0) * 14.5, math.sin(a0) * 14.5 - 1, -3), (6.6, 6.6, 5)); s.group(); s.ell(m('white'), V(math.cos(a0) * 14.5 - 2.2, math.sin(a0) * 14.5 + 1.2, -8), (1.5, 1.8, .6))
        elif k == 'fullmoon':      # the moon, and three claw marks across it
            s.group(); s.ell(m('sand2'), V(0, 0, 2), (18.5, 18.5, 7))
            for x, y, r_ in ((-8, 8, 3.6), (9, 9, 2.6), (-11, -5, 2.4), (6, -12, 3.0)): s.group(); s.ell(m('sand'), V(x, y, -3.6), (r_, r_, 1.2))
            for q in (-1, 0, 1): s.group(); P_ = [V(8 + q * 7 - t * 15, 13 - t * 26 + abs(q) * (t - .5) * 3, -9) for t in np.linspace(0, 1, 9)]; s.chain(m('red'), P_, [.4 + 2.1 * math.sin(math.pi * t) for t in np.linspace(.04, .96, 9)])
        elif k == 'judgement':      # a golden cross in a ring of rays
            for q in range(12): a_ = q * math.pi / 6; u = V(math.cos(a_), math.sin(a_), 0); s.group(); s.cone(m('fire2'), u * 15 + V(0, 0, 4), u * (22 if q % 3 else 19) + V(0, 0, 4), 1.7, .4)
            s.group(); s.ring(m('red'), V(0, 0, 3), V(0, 0, 1), 14, 1.8); s.group(.8); s.box(m('gold'), V(0, 0, -4), (3.0, 16.5, 2.6), rd=1); s.box(m('gold'), V(0, 5, -4), (10.5, 3.0, 2.6), rd=1)
        elif k == 'shadowdance':      # a kunai coming out of dark smoke
            for x, y, r_ in ((-12, -10, 8.5), (-3, -14, 7.4), (-14, 1, 6.6), (6, -15, 5.6), (-4, -4, 7.5)): s.group(1.6); s.ell(m('smoke'), V(x, y, 4), (r_, r_ * .9, 5))
            d = norm(V(1, 1, 0)); w = V(-d[1], d[0], 0); z = V(0, 0, -6); s.group(.3); s.cone(m('steel'), d * 4 + z, d * 9 + z, 1.8, 5.6); s.cone(m('steel'), d * 9 + z, d * 25 + z, 5.6, .3); g = s.g; s.tex.append(((g,), lambda P, N: np.where(P @ w > .6, -1, 0))); s.group(); s.cone(m('red'), d * 4 + z, d * -8 + z, 2.2); s.group(); s.ring(m('steel'), d * -12.4 + z, V(0, 0, 1), 3.4, 1.4)
        elif k == 'scales':      # a coat of overlapping red scales
            for j in range(5):
                for i in range(-2, 3):
                    x = i * 7.8 + (3.9 if j % 2 else 0); y = 17 - j * 6.6
                    if abs(x) < 17 - max(0, j - 2) * 4.4: s.group(.3); s.cone(m('reds'), V(x, y, 4 + j * 1.8), V(x, y - 5, -5 + j * 1.8), 4.4, 3.9); s.cone(m('reds'), V(x, y - 5, -5 + j * 1.8), V(x, y - 9.6, -5 + j * 1.8), 3.9, .8)
        elif k == 'vthrall':      # a coffin with its lid ajar, red light inside
            H_ = [(-5, 16.5), (5, 16.5), (10, 7.5), (6, -17.5), (-6, -17.5), (-10, 7.5)]
            for c, z, o, k_, t_ in (('leath', 5, -3, 1.0, 2.0), ('red', 0, -3, .80, 1.2), ('dark', -6, 5, .92, 2.0)):
                R_ = rz(0 if o < 0 else -13); s.group(1); Q = [R_ @ V(x * k_, y * k_, 0) + V(o, 0, z) for x, y in H_]; ce = V(o, 0, z); [s.tri(m(c), ce, Q[i], Q[(i + 1) % 6], t_) for i in range(6)]
            R_ = rz(-13); p = lambda x, y: R_ @ V(x, y, 0) + V(5, 0, -10); s.group(); s.cone(m('gold'), p(0, 10), p(0, -7), 1.4); s.cone(m('gold'), p(-4, 5), p(4, 5), 1.4)
        elif k == 'duellist':      # a rapier, and three marks for three hits
            d = norm(V(1, 1.05, 0)); w = V(-d[1], d[0], 0); s.group(.4); s.cone(m('steel'), d * -8, d * 26, 1.9, .5); s.group(); s.chain(m('gold'), [d * -9 - w * 8, d * -7 - w * 4, d * -7 + w * 4, d * -5 + w * 8], [1.3, 1.6, 1.6, 1.3]); s.group(.6); s.ell(m('gold'), d * -8.5 + V(0, 0, -3), (5.6, 5.6, 3.6)); s.group(); s.chain(m('gold'), [d * -9 + w * 6, d * -15 + w * 6.4, d * -20 + w * 1], [1.2, 1.2, 1.0]); s.group(); s.cone(m('leath'), d * -10, d * -19, 2.1); s.group(); s.ell(m('gold'), d * -21, (2.8, 2.8, 2.8))
            for q in range(3): s.group(); o = V(5 + q * 6.4, -17 + q * 5.4, 0); s.cone(m('red'), o - w * 3.6, o + w * 3.6, 1.7, 1.7)
        elif k == 'stocktake':      # a round flask and a tube, more than one hand can hold
            R_ = rz(14); p = lambda x, y, z=0: R_ @ V(x, y, z) + V(-7, -4, 0); s.group(1); s.ell(m('glass'), p(0, -5, 0), (11, 11, 8)); s.cone(m('glass'), p(0, 2, 0), p(0, 17, 0), 3.8, 3.4); s.group(); s.ell(m('fire'), p(0, -8, -6), (8.4, 6.4, 4)); s.group(); s.ell(m('leath'), p(0, 19, 0), (4, 2.8, 4)); s.group(); s.ell(m('white'), p(-5, -1, -8), (1.5, 2.6, .6))
            R2 = rz(-22); t = lambda x, y, z=-6: R2 @ V(x, y, z) + V(12, 1, 0); s.group(); s.cone(m('glass'), t(0, -14), t(0, 14), 4.6, 4.6); s.group(); s.cone(m('green'), t(0, -13, -10), t(0, 3, -10), 3.0, 3.0); s.group(); s.cone(m('leath'), t(0, 14), t(0, 18), 4.2, 3.6)
        elif k == 'borntoride':      # a horseshoe
            P_ = [V(math.sin(t) * 13.5, 1 + math.cos(t) * 15, 0) for t in np.linspace(-2.62, 2.62, 26)]; s.group(.6); s.chain(m('steel'), P_, [4.6 - .9 * abs(j / 12.5 - 1) for j in range(26)])
            for t in (-2.1, -1.45, -.8, .8, 1.45, 2.1): s.group(); s.ell(m('leath'), V(math.sin(t) * 13.5, 1 + math.cos(t) * 15, -5), (1.5, 1.5, .8))
        elif k == 'chainbolt':      # lightning from one to the next
            N_ = [V(-15, -13, -4), V(3, 13, -4), V(17, -9, -4)]
            for a_, b_ in ((0, 1), (1, 2)): u = N_[b_] - N_[a_]; w = norm(V(-u[1], u[0], 0)); Z = [N_[a_], N_[a_] + u * .36 + w * 4.4, N_[a_] + u * .48 - w * 3.4, N_[a_] + u * .72 + w * 3.0, N_[b_]]; s.group(.3); s.chain(m('blue'), [q + V(0, 0, 5) for q in Z], [2.6, 2.4, 2.4, 2.2, 1.8])
            for q, r_ in zip(N_, (6.4, 5.4, 4.6)): s.group(); s.ell(m('gold'), q, (r_, r_, 4)); s.group(); s.ell(m('white'), q + V(-r_ * .3, r_ * .3, -4), (r_ * .3, r_ * .3, .6))
    im = solid((48, 48, 24, 24), dict(ICOL, reds=('#4a0a12', '#8a1620', '#c42c2c', '#ec5a3c', '#ffa070'), dark=('#1c1420', '#322436', '#4c3850', '#6a5270', '#927a98')), B, 0, 0)
    if k == 'fullmoon': return im
    if k == 'vthrall': im = L.stack(L.aura(np.where(np.array(im)[..., 3] > 0, 1.0, 0), (255, 40, 50), 5), im)
    at = dict(shadowdance=(40, 7), duellist=(39, 8), borntoride=(10, 12), stocktake=(39, 40), judgement=(35, 10)).get(k); return _star(im, *at, 4.0) if at else im
def ic92(k):      # v0.1.92: the third perk of every fighter
    if k == 'lonewolf':      # a wolf's head in black against the moon
        a = np.array(_icon('wolf').resize((36, 36), 0)); on = a[..., 3] > 0; eye = on & (a[..., 0] > 200) & (a[..., 1] > 150) & (a[..., 2] < 140); a[on, :3] = (a[on, :3] * (.34, .36, .52)).astype(np.uint8); a[eye, :3] = (255, 214, 90); o = solid((48, 48, 24, 24), dict(ICOL, mo=('#5a6690', '#8a98c4', '#bcc8e8', '#dfe8fa', '#ffffff')), lambda s, m: s.ell(m('mo'), V(0, 2, 0), (20, 20, 6)), 0, 0); w = Image.fromarray(a, 'RGBA'); o.paste(w, (6, 11), w); return o
    def star(s, m, o, R, t0, c='steel'):
        for q in range(4): a_ = q * math.pi / 2 + t0; u = V(math.cos(a_), math.sin(a_), 0); w = V(-u[1], u[0], 0); s.tri(m(c), o + u * R, o + w * R * .27, o - w * R * .27, 1.1)
        s.group(); s.ell(m('sole'), o + V(0, 0, -3), (R * .16, R * .16, 1)); s.group()
    def B(s, m):
        if k == 'riposte':      # a shield, and the sword that comes from behind it
            d = norm(V(1, 1, 0)); w = V(-d[1], d[0], 0); s.group(.5); s.cone(m('steel'), d * -4 + V(3, 0, 4), d * 25 + V(3, 0, 4), 3.0, .4); Q = [V(-19, 9, -3), V(-1, 9, -3), V(-1, -5, -3), V(-10, -19, -3), V(-19, -5, -3)]; o = V(-10, -2, -8); s.group(1); [s.tri(m('blue'), o, Q[q], Q[(q + 1) % 5], 1.4) for q in range(5)]; s.group(); s.chain(m('gold'), Q + [Q[0]], [1.4] * 6); s.group(); s.ell(m('gold'), V(-10, -1, -12), (3.2, 3.2, 1.6))
            s.group(); s.cone(m('gold'), d * 3 + V(3, 0, 2) - w * 6, d * 3 + V(3, 0, 2) + w * 6, 1.7)
        elif k == 'demolition':      # a bullet with a lit fuse
            for q in range(9): a_ = q * TAU_ / 9; u = V(math.cos(a_), math.sin(a_), 0); s.group(.5); s.cone(m('fire'), u * 6 + V(5, 5, 6), u * (17 if q % 2 else 13) + V(5, 5, 6), 4.6, .5)
            s.group(); s.ell(m('fire2'), V(5, 5, 2), (8, 8, 3)); d = norm(V(1, 1, 0)); o = V(-6, -6, -5); s.group(.8); s.cone(m('gold'), o - d * 10, o + d * 4, 5.4, 5.3); s.group(); s.cone(m('gold'), o - d * 12, o - d * 9.6, 6.4, 6.4); s.group(.8); s.cone(m('red'), o + d * 4.4, o + d * 9, 5.2, 4.2); s.cone(m('red'), o + d * 9, o + d * 14, 4.2, .9)
        elif k == 'battlemage':      # a staff with a blue stone, and the arc of a blow
            d = norm(V(.62, 1, 0)); s.group(.5); s.cone(m('leath'), d * -24, d * 9, 2.2, 2.4); s.group(); [s.chain(m('gold'), [d * 8, d * 12 + V(q * 7, -q * 4, 0), d * 19 + V(q * 5, -q * 3, 0)], [2.2, 1.9, 1.0]) for q in (-1, 1)]; s.group(); s.ell(m('blue'), d * 15.5 + V(0, 0, -4), (5.0, 5.0, 4)); s.group(); s.ell(m('white'), d * 17 + V(-1.6, 1, -8), (1.4, 1.4, .6))
            s.group(.4); s.chain(m('blue'), [V(math.cos(t) * 19, math.sin(t) * 19, 6) for t in np.linspace(1.75, 3.5, 14)], [.5 + 2.6 * math.sin(math.pi * u) for u in np.linspace(.04, .96, 14)])
        elif k == 'guardangel':      # a small angel seen from the front: wings, robe, ring of light
            for q in (-1, 1):
                for j, (x, y, a) in enumerate(((13, 7, 32), (13, 1, 8), (11, -5, -14))): s.group(.6); s.ell(m('cloud'), V(q * x, y, 2 + j), (8.5 - j, 3.4, 2), rz(q * a))
            s.group(.8); s.cone(m('white'), V(0, 1, -2), V(0, -19, -2), 4.4, 9.4); s.group(); s.ell(m('sand2'), V(0, 7, -4), (5.4, 5.6, 5)); s.group(); s.ring(m('gold'), V(0, 17, -4), norm(V(0, 1, -.35)), 6.6, 1.5); s.group(); s.box(m('gold'), V(0, -8, -11), (1.2, 5, 1), rd=.4); s.box(m('gold'), V(0, -6, -11), (3.6, 1.2, 1), rd=.4)
        elif k == 'bounceknife':      # a star that has struck the ground and flies on
            s.group(.8); s.chain(m('gold'), [V(-21, 15, 4), V(-13, 1, 4), V(-5, -14, 4)], [.7, 1.7, 2.4]); s.chain(m('gold'), [V(-5, -14, 4), V(2, -5, 4), V(8, 4, 4)], [2.4, 2.2, 1.8]); star(s, m, V(9, 8, -4), 14.5, .4)
            for q in (150, 115, 65, 30): u = V(math.cos(math.radians(q)), math.sin(math.radians(q)), 0); s.group(.5); s.chain(m('white'), [V(-5, -17, 0) + u * 6 - V(0, 2, 0), V(-5, -17, 0) + u * 11 - V(0, 2, 0)], [1.5, .6])
        elif k == 'moltencore':      # a pool of lava with bubbles
            s.group(1); s.ell(m('ember'), V(0, -10, 3), (21, 10.5, 4)); s.group(); s.ell(m('fire'), V(0, -9.4, -1), (17.5, 7.6, 3)); s.group(); s.ell(m('fire2'), V(-3, -9, -4), (9.5, 3.8, 1.6))
            for x, y, r_ in ((8, -4, 4.4), (-9, -3, 3.2)): s.group(); s.ell(m('fire'), V(x, y, -7), (r_, r_, r_))
            for x, y, h in ((-10, 1, 11), (1, 1, 18), (11, 3, 10)): s.group(1); s.cone(m('fire'), V(x, y - 3, 1), V(x + 1, y + h * .5, 1), 4.4, 3); s.cone(m('fire'), V(x + 1, y + h * .5, 1), V(x - 1, y + h, 1), 3, .4)
        elif k == 'bloodpact':      # a goblet full of blood
            s.group(.8); s.cone(m('gold'), V(0, 12, 0), V(0, -1, 0), 11.5, 6); s.cone(m('gold'), V(0, -1, 0), V(0, -4, 0), 6, 2.2); s.group(); s.cone(m('gold'), V(0, -4, 0), V(0, -14, 0), 2.2, 2.6); s.group(); s.ell(m('gold'), V(0, -17, 0), (10.5, 3.2, 7)); s.group(); s.ell(m('gold'), V(0, 14, -7), (13, 6, 6)); s.group(); s.ell(m('red'), V(0, 14.6, -12), (10.4, 4.0, 3)); s.group(); s.ell(m('red'), V(0, 4, -11), (2.6, 2.6, 1.6)); s.group(1); s.ell(m('red'), V(8, 3, -14), (2.5, 3, 2)); s.cone(m('red'), V(8, 4, -14), V(8, 12, -14), 1.9, 2.2)
        elif k == 'deadweight':      # an iron ball on its chain
            s.group(); s.ell(m('grey'), V(-6, -7, 0), (13.5, 13.5, 10)); s.group(); s.ell(m('white'), V(-11, -2, -10), (2.4, 3.2, 1), rz(-30))
            for q in range(4): o = V(5 + q * 4.8, 4 + q * 4.8, -2 - q % 2 * 2); s.group(); s.ring(m('steel'), o, V(0, 0, 1) if q % 2 == 0 else norm(V(1, -1, .6)), 3.8, 1.35)
        elif k == 'chainreact':      # one flask sets off the other
            for x, y, c, z in ((-10, -5, 'green', -3), (10, 4, 'fire', 0)): p = lambda a, b, zz=0: V(x + a, y + b, z + zz); s.group(1); s.ell(m('glass'), p(0, -3), (8.6, 8.6, 6)); s.cone(m('glass'), p(0, 2), p(0, 12), 3, 2.8); s.group(); s.ell(m(c), p(0, -5, -5), (6.6, 5, 3)); s.group(); s.ell(m('leath'), p(0, 13.6), (3.4, 2.2, 3))
            Z = [V(-8, 14, -9), V(-1, 17, -9), V(0, 11, -9), V(8, 14, -9)]; s.group(.3); s.chain(m('gold'), [q + V(1, 3, 0) for q in Z], [1.6, 1.9, 1.9, 1.0]); Z = [V(-4, -16, -9), V(3, -12, -9), V(4, -18, -9), V(12, -13, -9)]; s.group(.3); s.chain(m('gold'), Z, [1.6, 1.9, 1.9, 1.0])
        elif k == 'hogtie':      # a coil of rope with a knot
            for q, z in ((9, 2), (3, 0), (-3, -2)): s.group(); s.chain(m('leath'), [V(math.cos(t) * 15, q + math.sin(t) * 6.5, z - 5 * math.sin(-t)) for t in np.linspace(0, TAU_, 26)], [3.0] * 26); g = s.g; s.tex.append(((g,), lambda P, N: np.where(np.mod(P[:, 0] * .9 + P[:, 1] * .5, 3.4) < 1.1, -1, 0)))
            s.group(.6); s.ell(m('pad'), V(0, -6, -12), (5.4, 5, 3)); s.group(); s.chain(m('pad'), [V(-2, -9, -11), V(-6, -15, -11), V(-9, -20, -11)], [2.6, 2.4, 2.8]); s.group(); s.chain(m('pad'), [V(2, -9, -11), V(6, -15, -11), V(8, -20, -11)], [2.6, 2.4, 2.8])
        elif k == 'discharge':      # a ball of lightning letting go in all directions
            for q in range(6): a_ = q * TAU_ / 6 + .3; u = V(math.cos(a_), math.sin(a_), 0); w = V(-u[1], u[0], 0); s.group(.3); s.chain(m('gold' if q % 2 else 'blue'), [u * 7 + V(0, 0, 3), u * 12 + w * 3.4 + V(0, 0, 3), u * 14.5 - w * 2.4 + V(0, 0, 3), u * 21.5 + V(0, 0, 3)], [2.4, 2.1, 1.9, .5])
            s.group(); s.ell(m('blue'), V(0, 0, -3), (9, 9, 6)); s.group(); s.ell(m('white'), V(-2, 2, -9), (4, 4, 1.4))
    im = solid((48, 48, 24, 24), ICOL, B, 0, 0); at = dict(riposte=(43, 4), battlemage=(39, 6), bounceknife=(40, 41), bloodpact=(12, 12), guardangel=None).get(k); return _star(im, *at, 3.8) if at else im
TAU_ = 2 * math.pi
def _rescene(k, m):      # one wing, folded to fit the frame
    s = wing_scene(k, -1, .15, .54)[0]; return render(s, m.l, 48, 48, *((43, 31) if k != 'demon' else (41, 29)), 5)
# the sheet perk_icons is made by iconpix.py (models in icons3d.py, rendered by Blender)
# ------------------------------------------------------------------------------------------------ v62: Jacques' anchor, Jupiter's lightning (blue, and red for his other look), the pirate's bullet, the Reaper's scythe
def _anchorpic(cols):
    def f(a, i, n):
        def B(s, m): import newcast; q = rz(90 + 360 * i / n); newcast.anchor(s, m, q @ V(0, 17.5, 0), q @ ry(18), 1.16)
        return solid((64, 64, 32, 32), dict(skin='#ffffff', anchor=cols), B, 0, 0)
    return f
def _nc(k): import newcast; return getattr(newcast, k)
ALL['anchorfly'] = ((64, 64, 32, 32), [('rot', 16, 12, True)], _anchorpic(('#3c4452', '#656f80', '#98a3b4', '#c4ccd8', '#f0f4fa'))); ALL['anchorfly_v'] = ((64, 64, 32, 32), [('rot', 16, 12, True)], _anchorpic(('#6a4a14', '#a87a24', '#dcae42', '#f2d070', '#fff0b4')))
@fx('leadball', (44, 14, 34, 7), [('fx', 2, 20, True)])
def leadball(a, i, n):      # a lead ball, and the streak of light it drags behind it
    im = Image.new('RGBA', (44, 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for c, w, x in (((255, 150, 60, 90), 2.6, 2 + i * 3), ((255, 214, 130, 170), 1.6, 12 + i * 3), ((255, 250, 220, 255), .8, 22)): d.polygon([(x, 7), (34, 7 - w), (34, 7 + w)], fill=c)
    d.ellipse((30, 3, 38, 11), fill=(16, 14, 20, 255)); d.ellipse((31, 4, 37, 10), fill=(92, 98, 112, 255)); d.ellipse((31, 4, 35, 8), fill=(158, 166, 180, 255)); d.rectangle((32, 5, 33, 6), fill=(244, 248, 252, 255)); return im
@fx('scythefly', (190, 190, 95, 95), [('spin', 8, 22, True), ('lie', 1, 1, False)])
def scythefly(a, i, n):
    import portcast
    cols = dict(skin='#ffffff', shaft=('#2a1a16', '#442c24', '#64453a', '#805d4e', '#a07c6a'), wrap_=('#3a1016', '#5c1a22', '#842a32', '#a84a4c', '#c87a74'), steel=portcast.SCY)
    if a == 'lie': return solid((190, 190, 95, 95), cols, lambda s, m: portcast.scythe(s, m, V(-6, 3, 0), norm(V(1, .02, .10)), V(.05, .55, -.8), 86, 46, 40), 20, 14, 1.52)
    t = -360 * i / n; im = solid((190, 190, 95, 95), cols, lambda s, m: (lambda q: portcast.scythe(s, m, q @ V(-2, -8, 0), q @ V(0, 1, 0), q @ V(1, 0, .12), 86, 46, 40))(rz(t)), 0, 0, 1.52); L_ = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L_); hx_ = math.radians(t + 62)      # the light it leaves in the air: a hoop with one bright end, behind the blade
    X, Y = grid(190, 190); x, y = X - 95, 95 - Y; rr = np.hypot(x, y); lag = np.mod(np.arctan2(y, x) - hx_, 2 * math.pi) / (2 * math.pi); A = np.zeros((190, 190, 4), np.uint8); w = 21 * (1 - lag) ** .8
    for col, al, k, cut in (((110, 20, 34), 96, 1.0, .74), ((206, 44, 52), 170, .66, .52), ((255, 214, 200), 235, .30, .32)): A[(rr < 86) & (rr > 86 - w * k) & (lag < cut)] = (*col, al)
    return L.stack(Image.fromarray(A, 'RGBA'), im)
def _swordfly(look):      # John's sword on its way: it lies flat in the air and spins like a frisbee, seen a little from above, and leaves a hoop of light with one bright end behind each half
    def f(a, i, n):
        import build3d, cast; st = build3d.style_for(look, 'stand', 0); gold = bool(st.get('golden')); t = -360 * i / n; T_ = st.get('trailc') or ((96, 120, 168), (176, 204, 240), (240, 248, 255)); S = 120; K_ = cast.humanoid(st, __import__('moves').get(st, 'stand', 0, 6)).s.S; q_ = K_ / 1.5; UP = 21; sq = math.sin(math.radians(UP))      # exactly as large as in his hand. UP = from how far above we look down on the disc
        class B_: pass
        def B(s, m):
            b = B_(); b.s, b.m = s, m; q = rx(90 - UP) @ rz(t); cast.Body.blade(b, q @ V(0, -27, 0), q @ V(0, 1, 0), q @ V(1, 0, 0), st.get('blen', 63), 3.9 if new else 3.4, 'blaze' if gold else 'steel')
        new = not look.endswith('_v'); im = solid((S, S, S // 2, S // 2), dict(st['c'], steel=('#4a5262', '#7c8698', '#d4dce8', '#e6ebf3', '#ffffff')) if new else st['c'], B, 0, 0, K_); X, Y = grid(S, S); x, y = X - S / 2, (S / 2 - Y) / sq; rr = np.hypot(x, y); A = np.zeros((S, S, 4), np.uint8)
        for hx, R, w, k0 in ((math.radians(t + 90), 62, 13, 1.), (math.radians(t + 270), 50, 8, .8)):
            lag = np.mod(np.arctan2(y, x) - hx, 2 * math.pi) / (2 * math.pi)
            for col, al, k, cut in ((T_[0], 110, 1.0, .40), (T_[1], 180, .62, .28), (T_[2], 235, .28, .17)): A[(rr < R * q_) & (rr > R * q_ - w * q_ ** .5 * k * np.clip(1 - lag / .42, 0, 1) ** .7) & (lag < cut * k0)] = (*[int(v) for v in col], al)
        return L.stack(Image.fromarray(A, 'RGBA'), im)
    return f
for _n, _l in (('swordfly', 'john'), ('swordfly_v', 'john_v'), ('swordgold', 'john_gold'), ('swordgold_v', 'john_gold_v')): ALL[_n] = ((120, 120, 60, 60), [('spin', 8, 22, True)], _swordfly(_l))
def _jolt(name, size, rows, f):      # one drawing, two colours
    for sfx, pal, halo in (('', 'volt', (74, 104, 255)), ('_v', 'wrath', RHALO)): ALL[name + sfx] = (size, rows, lambda a, i, n, pal=pal, halo=halo: f(a, i, n, pal, halo))
def _joltbolt(a, i, n, pal, halo):      # what he throws: a hard zigzag of light with threads crawling round it
    import random, cv2
    w, h = 170, 80; rng = random.Random(i); j = lambda: rng.uniform(-1.6, 1.6); Z = [((x - 14) * .74 + 16 + (j() if k else 0), (y - 44) * .92 + 40 + j() * .5) for k, (x, y) in enumerate(BOLTZ)]; m = np.zeros((h * 4, w * 4), np.uint8); cv2.fillPoly(m, [np.int32(np.array(Z) * 4)], 255); sd = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(255 - m, cv2.DIST_L2, 5); sd = cv2.resize(sd, (w, h), interpolation=cv2.INTER_AREA) / 4; o = np.zeros((h, w, 4), np.uint8); R = L.R8[pal]
    for t, c, q in ((-12, halo, 20), (-8, halo, 34), (-4.5, halo, 56), (-1.8, R[1], 120), (-.2, R[1], 200), (1.0, R[2], 235), (2.0, R[3], 255), (3.0, R[4], 255)): o[sd > t] = (*c, q)
    M = [L.fork((12, 40 + s * 7), (156, 40 + s * 3), rng, .16, 6) for s in (-1, 1)]; im = L.stack(L.volts(w, h, [], M + L.branches(M[0], rng, 2, 30, .6) + L.branches(M[1], rng, 2, 30, .6), .8, pal, halo, soft=True), Image.fromarray(o, 'RGBA')); return L.dots(im, [(rng.uniform(4, 90), rng.uniform(20, 60), rng.choice((1, 2)), R[rng.choice((2, 3, 4))], rng.choice((130, 200, 255))) for _ in range(10)])
_jolt('joltbolt', (170, 80, 110, 40), [('fly', 6, 18, True)], _joltbolt)
def _joltstrike(a, i, n, pal, halo):      # out of the sky and into the ground
    import random
    w, h, cx = 240, 560, 120; pw = [2.4, 3.8, 3.1, 2.4, 1.7, 1.2, .8, .5][i]; al = [1, 1, 1, .95, .88, .74, .52, .28][i]; rng = random.Random(15 + i // 2 * 3); P = L.fork((cx + rng.randint(-34, 34), -8), (cx, 534), rng, .17, 7); T = L.branches(P, rng, [6, 9, 8, 8, 6, 5, 3, 1][i], 130, .7, -.5) + ([L.fork((cx + rng.randint(-40, 40), -8), (cx + rng.randint(-8, 8), 534), rng, .22, 7)] if i < 6 else []); X, Y = grid(w, h)
    gr = [L.fork((cx, 534), (cx + s * rng.uniform(46, 106), 534 + rng.uniform(-12, 16)), rng, .22, 5) for s in (-1, 1, -1, 1)] if i < 6 else []; r = [40, 74, 94, 104, 110, 112, 112, 110][i]; b = np.hypot((X - cx) / r, (Y - 534) / (r * .24)); pool = np.zeros((h, w, 4), np.uint8)
    for t, q in ((1.0, 26), (.80, 34), (.58, 44), (.34, 60)): pool[(b + .10 * noise(X / 22, Y / 7, i) < t)] = (*halo, int(q * al))
    T, gr = ([np.stack([cx + (w / 2 - 9) * np.tanh((np.array(q)[:, 0] - cx) / (w / 2 - 9)), np.minimum(np.array(q)[:, 1], h - 6)], 1) for q in Q] for Q in (T, gr)); v_ = np.array(L.volts(w, h, [P], T + gr, pw, pal, halo, soft=True)); v_[..., 3] = (v_[..., 3] * al).astype(np.uint8)
    im = L.stack(Image.fromarray(pool, 'RGBA'), Image.fromarray(v_, 'RGBA')); F = np.clip([1.0, 1.5, 1.35, 1.1, .8, .5, .25, 0][i] - np.hypot((X - cx) / 38, (Y - 530) / 23) - .4 * noise(X / 7, Y / 7, i), 0, 1); im = L.stack(im, L.ramp(F, pal, tuple(int(v * al) for v in (70, 110, 160, 214, 255)), out=False)); q = random.Random(9); D = []
    for k in range(24): an = q.uniform(.1, math.pi - .1); v = q.uniform(60, 160); t = (i + .4) / n; D.append((cx + math.cos(an) * v * t, 532 - math.sin(an) * v * t + 90 * t * t, 3 if i < 3 else 2, L.R8[pal][4 if i < 3 else 3 if i < 5 else 2], int(255 * al)))
    return L.dots(im, D)
_jolt('joltstrike', (240, 560, 120, 536), [('fx', 8, 22, False)], _joltstrike)
def _joltbeam(a, i, n, pal, halo):      # one length of the beam from his hands: the game lays them end to end, so both ends meet in the middle
    import random
    w, h = 240, 84; r = random.Random(60 + i * 3); P = [L.fork((0, 42), (240, 42), r, .11, 6) for _ in range(2)]; T = [L.fork((0, 42), (240, 42), r, .26, 6)] + L.branches(P[0], r, 5, 40, .6)
    T = [np.stack([np.clip(np.array(q)[:, 0], 6, 234), np.array(q)[:, 1]], 1) if k else q for k, q in enumerate(T)]; X, Y = grid(w, h); d = np.abs(Y - 42) + 2.6 * np.sin(X / 240 * 2 * math.pi * 3 + i * 1.05) * .6; o = np.zeros((h, w, 4), np.uint8); R = L.R8[pal]; k = (1, .86, .95, .8, .9, .84)[i]
    for t, c, q in ((25, halo, 26), (17, halo, 40), (11, halo, 72), (7.4, R[1], 150), (5.4, R[2], 214), (3.6, R[3], 250), (2.2, R[4], 255)): o[d < t * k] = (*c, q)
    return L.stack(Image.fromarray(o, 'RGBA'), L.volts(w, h, P, T, .85, pal, halo))
_jolt('joltbeam', (240, 84, 0, 42), [('fx', 6, 22, True)], _joltbeam)
def _joltburst(a, i, n, pal, halo):      # where it goes in: a ragged star of forks
    import random
    r = random.Random(80 + i // 2 * 5); R_ = [26, 44, 54, 58, 60, 60][i]; T = [L.fork((66, 66), (66 + math.cos(q) * R_ * u, 66 + math.sin(q) * R_ * u), r, .26, 5) for q, u in ((k * .785 + r.uniform(-.3, .3), r.uniform(.6, 1.0)) for k in range(8))]; X, Y = grid(132, 132); al = [1, 1, 1, .85, .6, .32][i]; im = np.array(L.volts(132, 132, T[::3] if i < 4 else [], T, [1.6, 1.5, 1.2, .9, .6, .4][i], pal, halo, soft=True)); im[..., 3] = (im[..., 3] * al).astype(np.uint8)
    F = np.clip([1.5, 1.4, 1.1, .7, .3, 0][i] - np.hypot(X - 66, Y - 66) / 26 - .3 * noise(X / 6, Y / 6, i), 0, 1); return L.dots(L.stack(Image.fromarray(im, 'RGBA'), L.ramp(F, pal, (80, 130, 190, 235, 255), out=False)), [(66 + math.cos(q) * R_ * 1.05, 66 + math.sin(q) * R_ * 1.05, 2, L.R8[pal][3], int(255 * al)) for q in np.linspace(.2, 6.3, 11)])
_jolt('joltburst', (132, 132, 66, 66), [('fx', 6, 20, False)], _joltburst)
# ------------------------------------------------------------------------------------------------ v65: Jasper's equipment and flasks (and the bombs of his other look), what comes out of them, a web of frost
GEAR = dict(skin='#ffffff', glass=('#5c98a4', '#96c8d0', '#cdecee', '#ecfbfb', '#ffffff'), cork=('#4a2c14', '#7a4c26', '#a87848', '#cc9c68', '#ecc698'), l1=('#1c3a9a', '#2c62d4', '#4c94f4', '#8cc4ff', '#d4ecff'), l2=('#9a3a0c', '#d4681c', '#f89a34', '#ffc470', '#ffeac0'), l3=('#7a1450', '#b82a80', '#e854ac', '#ff94d0', '#ffd4ec'), steel_=('#23262f', '#3e434f', '#646b7a', '#949cac', '#ccd2dc'), brass=('#6a4a14', '#a87a24', '#dcae42', '#f2d070', '#fff0b4'), redm=('#5c0c12', '#98181e', '#d8302c', '#f46a54', '#ffb09c'), tip=('#5c6472', '#8c94a4', '#c0c8d4', '#e8ecf2', '#ffffff'), hand_=('#2a160c', '#4a2a16', '#744624', '#9a6438', '#c48c5c'),
    red_=('#7a0c10', '#b81c1c', '#f03c30', '#ff8068', '#ffd0c0'), fire_=('#8a2c08', '#cc5410', '#fc8c20', '#ffc05c', '#fff0b8'), tox_=('#1c5a14', '#2f9422', '#5cd438', '#a4f670', '#e4ffc4'), ice_=('#1c4a9a', '#3c84d8', '#7cc4fc', '#bce8ff', '#ffffff'), amp_=('#8a6408', '#cc9c14', '#fcd834', '#fff08c', '#fffde0'), case=('#12151c', '#232832', '#3a414f', '#586274', '#8893a8'), dark='#0e1016', bone='#f0ead8')
def _liq(s, m, g, mt, lv, u): s.tex.append(((g,), lambda P, N: np.where(P @ u < lv, m(mt), 0)))
def gear(k):
    def B(s, m, q):
        v = lambda x, y, z=0: q @ V(x, y, z); u = q @ V(0, 1, 0)
        if k == 'tube': s.group(); s.cone(m('glass'), v(0, -9.5), v(0, 8), 3.3); g = s.g; _liq(s, m, g, 'l1', 1.5, u); s.group(); s.ring(m('glass'), v(0, 8.6), u, 3.9, .9); s.group(); s.cone(m('cork'), v(0, 9.4), v(0, 12), 2.7, 3.0)
        elif k == 'round': s.group(.8); s.ell(m('glass'), v(0, -4), (8.6, 8.6, 8.6)); s.cone(m('glass'), v(0, 2), v(0, 10), 2.7, 2.6); g = s.g; _liq(s, m, g, 'l2', -3.4, u); s.group(); s.ring(m('glass'), v(0, 10.4), u, 3.3, .9)
        elif k == 'beaker': s.group(.5); s.cone(m('glass'), v(0, -7), v(0, 7), 7.0, 7.3); g = s.g; s.box(m('glass'), v(0, -19), (14, 10, 14), q, op=1); s.box(m('glass'), v(0, 19), (14, 10, 14), q, op=1); s.tex.append(((g,), lambda P, N: np.where(P @ u < 2.2, m('l3'), np.where((np.mod(P @ u + 40, 3.2) < .8) & (np.abs(P @ (q @ V(1, 0, 0)) - 2) < 2.2), -1, 0)))); s.group(); s.ring(m('glass'), v(0, 8.8), u, 7.6, 1.0); s.group(); s.cone(m('glass'), v(6.6, 8.6), v(9.6, 9.8), 1.4, .6)
        elif k == 'scope':
            s.group(.8); s.box(m('steel_'), v(1, -11.4), (8.4, 1.9, 5.4), q, 1.2); s.group(.8); s.chain(m('steel_'), [v(-5, -10), v(-8.6, -4), v(-8.4, 3), v(-3.6, 8.6)], [2.6, 2.4, 2.4, 2.6]); s.group(); s.box(m('steel_'), v(1.4, -4.4), (6.4, .9, 4.6), q, .5); s.group(); s.cone(m('brass'), v(-5.2, 13.2), v(3.0, -.4), 2.9, 2.4); s.group(); s.cone(m('steel_'), v(-7.4, 16.6), v(-5.4, 13.4), 2.6, 3.4); s.group(); s.cone(m('tip'), v(2.8, -.2), v(4.0, -2.2), 1.7, 1.2); s.group(); s.ell(m('brass'), v(-8.8, -2, -3.2), (2.4, 2.4, 1.2), q)
        elif k == 'magnet':
            A = [v(8.2 * math.cos(t), -2.0 - 8.4 * math.sin(t)) for t in np.linspace(0, math.pi, 9)]; s.group(); s.chain(m('redm'), [v(8.2, 4.4)] + A + [v(-8.2, 4.4)], [3.3] * 11); s.group(); [s.box(m('tip'), v(x * 8.2, 7.6), (3.5, 3.2, 3.5), q, .8) for x in (-1, 1)]
        else: s.group(); s.ell(m('glass'), v(0, 5), (8.0, 8.0, 1.2), q); s.group(); [s.cone(m('brass'), v(8.6 * math.cos(t), 5 + 8.6 * math.sin(t)), v(8.6 * math.cos(t + .4), 5 + 8.6 * math.sin(t + .4)), 1.35) for t in np.arange(0, TAU_, .4)]; s.group(); s.cone(m('brass'), v(0, -4), v(0, -6), 1.9); s.group(); s.cone(m('hand_'), v(0, -6), v(0, -16), 1.9, 2.3)
    return B
def phial(k):
    def B(s, m, q):
        v = lambda x, y, z=0: q @ V(x, y, z); u = q @ V(0, 1, 0); neck = lambda y0, y1, r=2.5: (s.cone(m('glass'), v(0, y0), v(0, y1), r, r * .95)); cork = lambda y, r=2.3: (s.group(), s.ring(m('glass'), v(0, y), u, r + .9, .9), s.group(), s.cone(m('cork'), v(0, y + .8), v(0, y + 3.6), r * .9, r))
        if k == 'boom': s.group(.8); s.ell(m('glass'), v(0, -3), (8.8, 8.8, 8.8)); neck(4, 10); g = s.g; _liq(s, m, g, 'red_', 0, u); cork(10); s.group(); s.chain(m('bone'), [v(0, 13.6), v(1.6, 15.6), v(4, 15.8)], [.7, .7, .6]); s.group(); s.ell(m('amp_'), v(4.8, 15.8), (1.9, 1.9, 1.9))
        elif k == 'flame': s.group(.6); s.cone(m('glass'), v(0, -9), v(0, 4), 9.2, 2.6); s.box(m('glass'), v(0, -20), (16, 10.4, 16), q, op=1); neck(3, 10, 2.5); g = s.g; _liq(s, m, g, 'fire_', -1.5, u); cork(10)
        elif k == 'poison': s.group(1.0); s.ell(m('glass'), v(0, -4), (10.0, 7.0, 6.4), q); neck(2, 9, 2.3); g = s.g; _liq(s, m, g, 'tox_', -1.4, u); cork(9, 2.0); s.group(); s.box(m('bone'), v(0, -4, -6.0), (4.6, 4.0, .7), q, .4); s.group(); [s.ell(m('dark'), v(x, -3.2, -6.9), (1.2, 1.3, .5), q) for x in (-1.8, 1.8)]; s.box(m('dark'), v(0, -6.4, -6.9), (1.8, .5, .4), q, .1)
        elif k == 'freeze': s.group(.5); s.cone(m('glass'), v(0, -9), v(0, 5), 5.2, 5.2); neck(6, 10, 2.8); g = s.g; s.tex.append(((g,), lambda P, N: np.where(P @ u < 3.0, m('ice_'), 0))); cork(10, 2.4); [(s.group(), s.cone(m('tip'), v(x, y, -3), v(x * 1.9, y + 3, -4.5), 1.3, .2)) for x, y in ((-4, -7), (4, -2), (-4.4, 1), (4.2, -9))]
        else: s.group(.4); s.box(m('glass'), v(0, -3), (7.4, 7.6, 5.4), q, 1.6); neck(4, 9.5, 2.6); g = s.g; _liq(s, m, g, 'amp_', .6, u); s.group(); s.ring(m('tip'), v(0, 9.6), u, 3.4, 1.0); s.group(); s.cone(m('tip'), v(-1.6, 9), v(-3.0, 15), .9, .7); s.cone(m('tip'), v(1.6, 9), v(3.0, 15), .9, .7); s.group(); s.ell(m('amp_'), v(-3.2, 15.4), (1.5,) * 3); s.ell(m('amp_'), v(3.2, 15.4), (1.5,) * 3)
    return B
def techb(k):
    C = dict(boom='red_', flame='fire_', poison='tox_', freeze='ice_', shock='amp_')[k]
    def B(s, m, q):
        v = lambda x, y, z=0: q @ V(x, y, z); u = q @ V(0, 1, 0); F_ = np.stack([u, q @ V(1, 0, 0), np.cross(u, q @ V(1, 0, 0))], 1)
        if k == 'boom': s.group(); s.ell(m('case'), v(0, -1), (8.8,) * 3); g = s.g; c = v(0, -1); s.tex.append(((g,), lambda P, N: (lambda d: np.where(np.abs(d @ u) < 1.5, m(C), np.where(np.abs(np.abs(d @ u) - 3.2) < .6, -2, np.where(np.hypot(d @ (q @ V(1, 0, 0)), d @ u - 5.4) < 1.5, m(C), 0))))(P - c))); s.group(.5); s.cone(m('tip'), v(0, 7), v(0, 10.4), 3.4, 2.8); s.group(); s.ell(m(C), v(0, 11.6), (1.9,) * 3)
        elif k == 'flame': s.group(.5); s.cone(m('case'), v(0, -8), v(0, 6), 5.8); g = s.g; s.tex.append(((g,), lambda P, N: np.where(np.abs(np.abs(P @ u + 1) - 4.6) < 1.1, m(C), np.where(np.abs(P @ u + 1) < .5, -2, 0)))); s.group(); s.cone(m('tip'), v(0, 11), v(0, 13.6), 2.8, 2.2); s.group(); s.chain(m('tip'), [v(2, 13), v(6.4, 12), v(6.8, 5)], [.9, .9, .8]); s.group(); s.cone(m('tip'), v(0, -13.4), v(0, -11.6), 4.4, 5.0)
        elif k == 'poison': s.group(.8); s.ell(m('case'), v(0, 0), (11, 5.2, 10), q); g = s.g; s.group(); s.ring(m(C), v(0, .4), u, 9.0, 1.6); s.group(.5); s.ell(m(C), v(0, 5), (4.6, 3.6, 4.6), q); s.group(); [s.cone(m('tip'), v(x * 10, 0), v(x * 13.6, -2.4), 1.7, .5) for x in (-1, 1)]; s.tex.append(((g,), lambda P, N: np.where(np.abs(P @ u + 2.6) < .5, -2, 0)))
        elif k == 'freeze': s.group(.5); s.cone(m(C), v(0, -6), v(0, 6), 4.6); s.group(); [s.cone(m('case'), v(0, y), v(0, y + 3.6 * z), 5.6, 4.4) for y, z in ((6, 1), (-6, -1))]; [(s.group(), s.cone(m('case'), v(5.0 * math.cos(t), -7, 5.0 * math.sin(t)), v(5.0 * math.cos(t), 7, 5.0 * math.sin(t)), 1.0)) for t in (.2, 1.8, 3.3, 4.9)]; s.group(); s.ell(m(C), v(0, 11.6), (1.7,) * 3)
        else: s.group(); s.box(m('case'), v(0, -1.6), (7.2, 7.2, 7.2), q, 1.6); g = s.g; s.tex.append(((g,), lambda P, N: (lambda a, b_, c_: np.where((np.abs(a + (b_ + 1.6) * .55 - 1.1 * np.sign(b_ + 1.6)) < 1.15) & (np.abs(b_ + 1.6) < 4.8), m(C), np.where((np.abs(a) > 5.6) | (np.abs(b_ + 1.6) > 5.8), -1, 0)))(P @ (q @ V(1, 0, 0)), P @ u, P @ (q @ V(0, 0, 1))))); [(s.group(), s.cone(m('tip'), v(x * 3, 5.6), v(x * 3.6, 11), 1.1, .9), s.ell(m(C), v(x * 3.7, 12), (1.7,) * 3)) for x in (-1, 1)]
    return B
def _tumble(name, kinds, make):
    def f(a, i, n): return solid((44, 44, 22, 22), GEAR, lambda s, m: make(a)(s, m, rz(-360 * i / n) @ ry(-24)), 0, 8)
    ALL[name] = ((44, 44, 22, 22), [(k, 8, 16, True) for k in kinds], f)
FK = ('boom', 'flame', 'poison', 'freeze', 'shock'); _tumble('labgear', ('tube', 'round', 'scope', 'beaker', 'magnet', 'lens'), gear); _tumble('flasks', FK, phial); _tumble('flasks_v', FK, techb)
@fx('flaskfx', (190, 150, 95, 122), [('flame', 10, 18, False), ('poison', 11, 14, False), ('freeze', 10, 17, False), ('shock', 9, 18, False)])
def flaskfx(a, i, n):
    """what comes out: fire, a green cloud, frost, lightning. Each bursts low over the ground and spreads"""
    import random
    w, h, cx, cy = 190, 150, 95, 112; X, Y = grid(w, h); u = (i + .5) / n; e = 1 - (1 - min(1, u * 1.5)) ** 3; r = random.Random(dict(flame=3, poison=8, freeze=5, shock=11)[a]); B, D = [], []; col = dict(flame='fire', poison='toxin', freeze='ice', shock='amp')[a]; R = L.R8[col]; pool = np.zeros((h, w, 4), np.uint8); b = np.hypot((X - cx) / (74 * e + 8), (Y - cy) / (18 * e + 3)); fade = 1 - max(0, u - .55) / .45
    for t, q in ((1., 34), (.78, 46), (.5, 60)): pool[b + .14 * noise(X / 16, Y / 6, 3) < t] = (*R[1 if a != 'freeze' else 2], int(q * fade))
    im = Image.fromarray(pool, 'RGBA')
    if a == 'shock':
        P = [L.fork((cx, cy - 14), (cx + math.cos(t) * 78 * e * k, cy - 22 + math.sin(t) * 40 * e * k), random.Random(i // 2 * 7 + q), .26, 5) for q, (t, k) in enumerate((q * .7 + r.uniform(-.2, .2), r.uniform(.6, 1.1)) for q in range(9))]; v_ = np.array(L.volts(w, h, P[::3] if u < .7 else [], P, 1.7 * (1 - u) + .5, 'amp', (255, 206, 60), soft=True)); v_[..., 3] = (v_[..., 3] * min(1, fade * 1.2)).astype(np.uint8); im = L.stack(im, Image.fromarray(v_, 'RGBA')); F = np.clip(1.5 - 1.9 * u - np.hypot(X - cx, Y - cy + 16) / 34, 0, 1); im = L.stack(im, L.ramp(F, 'amp', (90, 140, 200, 240, 255), out=False))
    else:
        N = dict(flame=26, poison=30, freeze=22)[a]; up = dict(flame=46, poison=26, freeze=14)[a]
        for k in range(N): t = r.uniform(-math.pi, math.pi); d = r.uniform(.25, 1.0); x = cx + math.cos(t) * 62 * d * e; y = cy - 8 + math.sin(t) * 13 * d * e - (18 + up * r.uniform(.3, 1.1)) * (u ** .8 if a != 'freeze' else e * .5) * (1.2 - d * .5); g = (13 + 7 * r.random()) * (.55 + .6 * e) * (1 if a != 'poison' else 1.12) * (max(.05, 1 - max(0, u - .35) / .65 * (1.0 if a != 'poison' else .72))); B.append((x, y, g * 1.15, g, .8 * min(1, fade * 1.6)))
        F = L.puffs(X, Y, B); T = L.hard(fbm(X / 17, Y / 15 + u * 3, 4)); F = np.clip(F * 1.05 - (.18 + .55 * u) * (1 - T), 0, 1); al = tuple(int(v * min(1, fade * 1.5)) for v in dict(flame=(255,) * 5, poison=(150, 176, 196, 214, 230), freeze=(130, 160, 190, 220, 245))[a]); im = L.stack(im, L.ramp(F, col, al, out=a != 'freeze'))
        if a == 'freeze':
            d_ = ImageDraw.Draw(im)
            for k in range(11):      # spikes of ice shoot up in a crown and crumble
                t = k / 11 * TAU_ + .3; x = cx + math.cos(t) * 50 * e; y = cy + math.sin(t) * 12 * e; H_ = (18 + 16 * r.random()) * min(1, u * 5) * (1 if u < .62 else max(0, 1 - (u - .62) * 2.9)); lean = math.cos(t) * H_ * .5; W_ = 4 + 2 * r.random()
                if H_ > 3: d_.polygon([(x - W_, y), (x + lean, y - H_), (x + W_, y)], fill=(96, 164, 240, 235)); d_.polygon([(x - W_ * .1, y), (x + lean, y - H_), (x + W_, y)], fill=(176, 224, 255, 245)); d_.line([(x + lean, y - H_), (x + W_ * .3, y)], fill=(255, 255, 255, 255))
    for k in range(26):
        t = r.uniform(-math.pi, 0); v = r.uniform(50, 92); x = cx + math.cos(t) * v * e; y = cy - 12 + math.sin(t) * v * .8 * e + 60 * u * u; q = 3 if k % 3 == 0 and u < .5 else 2
        if a != 'poison' or k % 2: D.append((x, y, q, R[(4, 3, 2)[k % 3]], int(255 * min(1, fade * 1.4))))
    return L.dots(im, D)
BLUE = ('slash', 'shine', 'spark'); PURPLE = ('redpoof', 'shuriken')      # and John's blade in magic blue (<name>_b), and Juno's smoke in purple (<name>_p)
GREEN = ('fireball_big', 'flamejet', 'burning', 'ember', 'flameaura', 'drakefire', 'babydrake', 'boom_48', 'boom_84', 'boom_112', 'spark', 'crackhit', 'cracks', 'flame'); RED = ('holyburst', 'holybolt', 'sigil', 'sanctum', 'shine', 'spark')      # these also exist in Jragon's green (<name>_g) and in the corrupted Jerome's red (<name>_r)
THROUGH = ('torrent', 'skybolt', 'firebeam', 'joltstrike', 'joltstrike_v', 'joltbeam', 'joltbeam_v')      # these really do go on past the frame
def taper(im, N=12):
    """whatever reaches the edge of its frame ends in a rounded tip there. Cut off flat it would show in the game as a straight line hanging in the air"""
    A = np.array(im); on = A[..., 3] > 0
    for turn in range(4):      # each side in turn, looked at as if it were the left one
        a_, o = np.rot90(A, turn), np.rot90(on, turn)
        if o[:, 0].sum() > 1:
            for d in range(min(N, o.shape[1])):
                e = np.flatnonzero(np.diff(np.r_[0, o[:, d].astype(int), 0]))
                for y0, y1 in zip(e[::2], e[1::2]):
                    if not o[max(0, y0 - 2 * d - 2):y1 + 2 * d + 2, 0].any(): continue
                    h = (y1 - y0) / 2; k = h * (1 - math.sqrt(1 - ((N - d) / (N + .5)) ** 2)); c = int(math.ceil(k)); a_[y0:min(y1, y0 + c), d] = 0; a_[max(y0, y1 - c):y1, d] = 0
    return Image.fromarray(A, 'RGBA')
# v73: light, fire and lightning let the picture behind them through: the darker the shade, the thinner it is, and a halo in two steps goes round it.  name = (alpha of the darkest shade, of the brightest, strength of the halo)
LUCENT = dict(holyburst=(96, 250, 1), shine=(96, 250, 1), spark=(100, 250, 1), depthorb=(132, 250, 1), slash=(110, 246, .7), stab=(100, 250, 1), wisp=(110, 236, 1), zapbit=(150, 250, 1), hexring=(120, 236, .8), swordfall=None)
def lucent(im, lo, hi, halo, lum=(.30, .95)):
    import cv2
    A = np.array(im); on = A[..., 3] > 200
    if not on.any(): return im
    L_ = A[..., :3].max(-1) / 255 * .55 + A[..., :3].mean(-1) / 255 * .45; t = np.clip((L_ - lum[0]) / (lum[1] - lum[0]), 0, 1); q = np.rint(t * 4) / 4; A[..., 3] = np.where(on, np.rint(lo + (hi - lo) * q), A[..., 3]).astype(np.uint8)
    if halo:
        big = cv2.morphologyEx(on.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); w = A[on][:, :3].astype(float); k = L_[on]; c = w[(k > .35) & (k < .85)]; c = (c if len(c) else w).mean(0); d = cv2.distanceTransform(1 - big, cv2.DIST_L2, 5); O = np.zeros_like(A)
        if big.any():
            for r, a in ((6.5, 30), (3.2, 62)): O[d <= r] = (*np.clip(c * 1.06, 0, 255).astype(int), int(a * halo))
        o = Image.fromarray(O, 'RGBA'); o.alpha_composite(Image.fromarray(A, 'RGBA')); return o
    return Image.fromarray(A, 'RGBA')
def shown(name, im): return lucent(im, *LUCENT[name]) if LUCENT.get(name) else im
def run(name):
    if name[-2:] in ('_g', '_r', '_b', '_p') and name not in ALL:      # painted over from the finished sheet
        import skins; meta, F = sheets.load('effects', name[:-2]); w, h = meta['w'], meta['h']; S = Image.new('RGBA', (max(r[1] for r in meta['rows']) * w, len(meta['rows']) * h))
        for r, (a, n, *_) in enumerate(meta['rows']):
            for i in range(n): S.paste(skins.hue(F[a][i], name[-1]), (i * w, r * h))
        sheets.save('effects', name, S, meta); return name
    (w, h, ax, ay), rows, f = ALL[name]; C = max(r[1] for r in rows); S = Image.new('RGBA', (C * w, len(rows) * h))
    for r, (a, n, *_ ) in enumerate(rows):
        for i in range(n): S.paste(f(a, i, n) if name in THROUGH else taper(shown(name, f(a, i, n))), (i * w, r * h))
    sheets.save('effects', name, S, dict(w=w, h=h, ax=ax, ay=ay, res=1.5, rows=[list(r) for r in rows])); return name
# ------------------------------------------------------------------------------------------------ v63: Jack's reaching arm (a branch that grows, and the hand at its end), his pumpkin bomb, the angel archer's arrow
def _hv(): import harvest; return harvest
@fx('twigarm', (120, 80, 36, 40), [('open', 1, 1, False), ('shut', 1, 1, False)])
def twigarm(a, i, n):
    H = _hv()
    def B(s, m): H.claw(s, m, V(-3, 0, 0), V(1, .0, 0), V(0, -.34, -.94) if a == 'open' else V(0, -.86, -.5), .8 if a == 'open' else .1, 26); H.bone_(s, m, V(-13, 0, 0), V(-1, 0, 0), 2.0, 1.9, 5, 0)
    return solid((120, 80, 36, 40), H.COLS, B, 24, 7, 1.4)
@fx('twigseg', (32, 20, 0, 10), [('fx', 1, 1, False)])
def twigseg(a, i, n):
    H = _hv(); im = solid((128, 20, 48, 10), H.COLS, lambda s, m: (s.group(.5), s.chain(m('wood_'), [V(x, 1.1 * math.sin(x * TAU_ / 22.857), 0) for x in np.linspace(-40, 60, 64)], [1.9 + .3 * math.sin(x * TAU_ / 11.4285) for x in np.linspace(-40, 60, 64)]), s.group(.2), s.chain(m('twig'), [V(x, 2.2 * math.sin(x * TAU_ / 11.4285 + 1), -2.4 * math.cos(x * TAU_ / 11.4285 + 1)) for x in np.linspace(-40, 60, 90)], [.9] * 90)), 0, 0, 1.4); return im.crop((32, 0, 64, 20))
@fx('jackbomb', (72, 72, 36, 36), [('rot', 8, 14, True)])
def jackbomb(a, i, n):
    H = _hv(); t = -360 * i / n; im = solid((72, 72, 36, 36), H.COLS, lambda s, m: (lambda q: (H.pumpkin(s, m, V(0, 0, 0), q @ ry(52), 10.0, 1.0, .5, stem=0), s.group(), s.chain(m('straw'), [q @ V(0, 8.4, 0), q @ V(-1.5, 12.6, 0), q @ V(-4.4, 14.4, 0)], [1.3, 1.1, .8])))(rz(t)), 0, 0, 1.4)
    A = np.array(im); X, Y = grid(72, 72); a_ = math.radians(t); fx_, fy_ = -5.4, 15.4; x, y = 36 + 1.4 * (fx_ * math.cos(a_) - fy_ * math.sin(a_)), 36 - 1.4 * (fx_ * math.sin(a_) + fy_ * math.cos(a_)); G = np.zeros((72, 72, 4), np.uint8); d = np.abs(X - x) + np.abs(Y - y); e = np.hypot(X - x, Y - y)
    for r, c in ((8, (255, 120, 30, 60)), (5.6, (255, 170, 50, 130))): G[e < r] = c
    for r, c in ((5 + i % 2, (255, 220, 110, 255)), (2.6, (255, 255, 235, 255))): G[d < r] = c
    return L.stack(Image.fromarray(A, 'RGBA'), Image.fromarray(G, 'RGBA'))
@fx('angelarrow', (72, 18, 46, 9), [('fly', 2, 16, True)])
def angelarrow(a, i, n):
    im = Image.new('RGBA', (72, 18), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for c, w, x in (((190, 24, 36, 70), 5, 3 + i * 4), ((240, 60, 60, 130), 3, 12 + i * 4)): d.polygon([(x, 9), (58, 9 - w), (66, 9), (58, 9 + w)], fill=c)
    d.rectangle((18, 7, 58, 10), fill=(14, 11, 17, 255)); d.rectangle((18, 8, 58, 9), fill=(110, 116, 130, 255)); d.polygon([(55, 4), (68, 8), (68, 9), (55, 13)], fill=(14, 11, 17, 255)); d.polygon([(56, 6), (65, 8), (65, 9), (56, 11)], fill=(230, 234, 242, 255))
    for x in (17, 22): d.polygon([(x, 8), (x - 6, 3), (x - 1, 3), (x + 5, 8)], fill=(14, 11, 17, 255)); d.polygon([(x, 9), (x - 6, 14), (x - 1, 14), (x + 5, 9)], fill=(14, 11, 17, 255)); d.line([(x - 3, 4), (x + 2, 7)], fill=(214, 50, 58, 255), width=2); d.line([(x - 3, 13), (x + 2, 10)], fill=(160, 28, 40, 255), width=2)
    return im
# ------------------------------------------------------------------------------------------------ v64: the spider woman's web ball, what sticks to whoever it hits, the slime's puddle
@fx('webball', (44, 44, 22, 22), [('fly', 4, 14, True)])
def webball(a, i, n):
    im = Image.new('RGBA', (44, 44), (0, 0, 0, 0)); d = ImageDraw.Draw(im); t = i / n * math.pi / 2; OUTL = (15, 12, 20, 255); d.ellipse((9, 9, 34, 34), fill=OUTL); d.ellipse((10, 10, 33, 33), fill=(176, 184, 200, 255)); d.ellipse((10, 10, 29, 29), fill=(214, 220, 230, 255)); d.ellipse((12, 12, 22, 21), fill=(255, 255, 255, 255)); c = 21.5
    for k in range(4): b = t + k * math.pi / 4; d.line((c - math.cos(b) * 11, c - math.sin(b) * 11, c + math.cos(b) * 11, c + math.sin(b) * 11), fill=(132, 140, 160, 255))
    for r in (4, 8): d.line([(c + math.cos(t + k * math.pi / 4) * r, c + math.sin(t + k * math.pi / 4) * r) for k in range(9)], fill=(132, 140, 160, 255))
    for k in range(5): b = t * 4 + k * 1.26; x, y = c + math.cos(b) * 12, c + math.sin(b) * 12; d.line((x, y, x + math.cos(b + .5) * 6, y + math.sin(b + .5) * 6), fill=(236, 240, 248, 230))
    return im
@fx('websnare', (72, 40, 36, 30), [('fx', 1, 1, False)])
def websnare(a, i, n):      # threads from the ground to the ankles and the knees
    import random; r = random.Random(5); im = Image.new('RGBA', (72, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); O = [(36 + math.cos(k / 11 * TAU_) * r.uniform(24, 33), 30 + math.sin(k / 11 * TAU_) * r.uniform(5, 8)) for k in range(11)]; I = [(36 + math.cos(k / 11 * TAU_) * 9, 17 + (k % 3) * 4 - 8) for k in range(11)]
    for w, c in ((3, (15, 12, 20, 150)), (1, (240, 244, 250, 255))): [d.line((*p, *q), fill=c, width=w) for p, q in zip(O, I)]; [d.line([tuple(np.array(p) * (1 - u) + np.array(q) * u) for p, q in zip(O + O[:1], I + I[:1])], fill=c, width=w) for u in (.2, .5, .82)]
    return im
# ------------------------------------------------------------------------------------------------ v69: the Shinigami's portal and falling swords, the murderer's cleaver, the Gargoyle's boulder
@fx('cleaverfly', (84, 84, 42, 42), [('rot', 8, 20, True)])
def cleaverfly(a, i, n):
    import monsters as MO; t = math.radians(-360 * i / n); d, e = V(math.cos(t), math.sin(t), 0), V(math.sin(t), -math.cos(t), 0)
    im = solid((84, 84, 42, 42), dict(steel=('#3c4048', '#686e78', '#9aa2ac', '#c8d0d8', '#f4f8fa'), gore=('#2e0608', '#560c10', '#84161a', '#ac302e', '#cc5a50'), hole='#141016', shaft=('#24140c', '#442818', '#6a4428', '#8e6440', '#b48c60')), lambda s, m: MO.cleaver(s, m, -d * 12 - e * 3, d, e), 0, 0, 1.6); X, Y = grid(84, 84); r = np.hypot(X - 42, Y - 42); q = np.mod(np.arctan2(-(Y - 42), X - 42) - t, TAU_); A = np.zeros((84, 84, 4), np.uint8)
    for lo, c in ((0, (150, 20, 34, 70)), (.5, (220, 50, 60, 110)), (.85, (255, 190, 176, 150))): A[(r < 37) & (r > 27 + 5 * lo) & (np.mod(q - .5, TAU_) < 1.9 * (1 - lo * .7))] = c
    return L.stack(Image.fromarray(A, 'RGBA'), im)
@fx('boulder', (56, 56, 28, 28), [('rot', 8, 12, True)])
def boulder(a, i, n):
    import monsters as MO; return solid((56, 56, 28, 28), dict(rock=('#3a3630', '#5e584e', '#867e70', '#aea693', '#d8d2c0')), lambda s, m: MO.boulder(s, m, V(0, 0, 0), 13.0, rz(-360 * i / n)), 0, 0, 1.42)
@fx('swordfall', (34, 128, 17, 118), [('fall', 1, 1, False), ('stuck', 1, 1, False)])
def swordfall(a, i, n):
    import monsters as MO; C = dict(steel=MO.STEELK, wrapr=('#2a0a10', '#4c121c', '#741e2a', '#9c3c42', '#c07070'), gold=('#5c3c10', '#94681c', '#c89a34', '#e8c864', '#fff0b4')); lean = 0 if a == 'fall' else .13
    im = solid((34, 128, 17, 118), C, lambda s, m: MO.katana(s, m, V(lean * 50, 50 if a == 'fall' else 41, 0), V(-lean, -1, 0), V(1, 0, 0)), 0, 0, 1.5)
    if a == 'stuck': A = np.array(im); A[119:] = 0; return Image.fromarray(A, 'RGBA')
    im2 = Image.new('RGBA', (34, 128)); d = ImageDraw.Draw(im2); d.polygon([(17, 0), (11, 60), (17, 118), (23, 60)], fill=(255, 60, 60, 60)); d.polygon([(17, 14), (14, 60), (17, 112), (20, 60)], fill=(255, 170, 150, 90)); return L.stack(im2, im)
@fx('bloodportal', (300, 92, 150, 52), [('open', 8, 9, True), ('rim', 8, 9, True)])
def bloodportal(a, i, n):
    """a hole in the ground full of dark red light, turning. rim = only its near edge, drawn over whoever stands in it"""
    X, Y = grid(300, 92); u = i / n; x, y = (X - 150) / 132, (Y - 50) / 33; r = np.hypot(x, y); t = np.arctan2(y, x); edge = .92 + .05 * np.sin(5 * t + TAU_ * u) + .035 * np.sin(9 * t - TAU_ * 2 * u); q = r / edge; A = np.zeros((92, 300, 4), np.uint8); sp = np.sin(3 * t + 9 * r - TAU_ * u) + .5 * np.sin(5 * t - 14 * r + TAU_ * 2 * u); C = [(20, 2, 8), (48, 4, 14), (92, 8, 20), (150, 18, 30), (214, 44, 44), (255, 128, 96)]
    v = np.clip(q * 3.3 + sp * .42, 0, 4.4).astype(int); v = np.where(q < .28, 0, v); v = np.where(q > .90, 5, np.where(q > .82, 4, v)); on = q < 1
    for k in range(6): A[on & (v == k)] = (*C[k], 255)
    for w, al in ((1.10, 120), (1.22, 60)): A[(q >= 1) & (q < w) & (A[..., 3] == 0)] = (190, 24, 34, al)
    if a == 'rim': A[(Y < 51) | (q < .84)] = 0
    im = Image.fromarray(A, 'RGBA'); D = []
    for k in range(16): g = (k * .618) % 1; h = (u + k * .37) % 1; tt = g * TAU_; yy = 50 + 33 * math.sin(tt) * .95; near = math.sin(tt) > 0; D.append((150 + 132 * .95 * math.cos(tt), yy - 26 * h, 3 if h < .5 else 2, (255, 110, 80) if k % 2 else (220, 40, 44), int(255 * (1 - h)))) if near == (a == 'rim') else None
    return L.dots(im, D)
# ------------------------------------------------------------------------------------------------ v71: a bell, a star, a hexing circle, ink, the Baron's shield
BRONZE = ('#16130c', '#322a1c', '#574a2c', '#86743f', '#cdb670'); STARG = ('#6e4408', '#b87a14', '#f0b428', '#ffde6c', '#fffbdc'); DWOOD = ('#1c120c', '#34231a', '#523a2a', '#74563f', '#9c7c5e')
def bell_build(sw, k=1.0):      # sw = how far it has swung, in degrees. It hangs from (0, 0, 0)
    def B(s, m):
        R = rz(sw); q = lambda x, y, z: R @ V(x, y, z) * k; s.group(.8); s.cone(m('wood_'), V(0, 1.5, -11) * k, V(0, 1.5, 11) * k, 2.2 * k, 2.2 * k); [(s.group(.3), s.ell(m('iron_'), V(0, 1.5, z * 11) * k, (2.8 * k,) * 3)) for z in (-1, 1)]; s.group(.4); s.ring(m('iron_'), q(0, -2, 0), R @ V(0, 0, 1), 3.4 * k, 1.1 * k); R2 = rz(-sw * 1.5); s.group(.4); s.cone(m('iron_'), q(0, -12, 0), q(0, -12, 0) + R2 @ V(0, -17, 0) * k, 1.2 * k, 1.2 * k); s.ell(m('iron_'), q(0, -12, 0) + R2 @ V(0, -18, 0) * k, (3.2 * k,) * 3)
        P = [(-3.4, 2.4), (-4.2, 5.4), (-6.2, 7.6), (-9.6, 8.6), (-15, 9.4), (-19.6, 10.6), (-23.4, 13.2), (-26, 16.0), (-28, 16.2)]; N_ = 24; ln_ = [[q(r * math.cos(t), y, r * math.sin(t)) for t in np.linspace(0, TAU_, N_ + 1)] for y, r in P]; s.group(.2); g = s.g; [s.quad(m('bell' if a not in (3, 5) else 'band_'), ln_[a][c], ln_[a][c + 1], ln_[a + 1][c + 1], ln_[a + 1][c], .9 * k) for a in range(len(P) - 1) for c in range(N_)]; s.group(.2); s.ell(m('hollow'), q(0, -27.0, 0), (15.0 * k, 1.0 * k, 15.0 * k), R)
        s.tex.append(((g,), lambda X, N: (lambda d: np.where((np.abs(d[:, 2] + 2) < 1.2 * k) & (np.abs(d[:, 1] + 14.6 * k) < 4.2 * k) & (d[:, 0] > 0) | (np.abs(d[:, 2] + 2) < 3.0 * k) & (np.abs(d[:, 1] + 13.4 * k) < 1.0 * k) & (d[:, 0] > 0), m('hollow'), 0))(X @ R)))
    return B
BELLC = dict(bell=BRONZE, band_=('#0f0d08', '#231d13', '#3f3520', '#62552f', '#9a8a54'), iron_=('#16161c', '#2a2a34', '#42424e', '#62626e', '#92929c'), wood_=DWOOD, hollow='#100c0a')
@fx('gravebell', (68, 60, 34, 12), [('idle', 1, 1, False), ('ring', 10, 11, False)])
def gravebell(a, i, n): return solid((68, 60, 34, 12), BELLC, bell_build(0 if a == 'idle' else 34 * math.sin(i / 10 * TAU_ * 1.5 + .5) * (1 - i / 11), 1.0), 24, 4)
def ninja_icon():      # Ninja Tactics: a masked head, and two shadows of it trailing behind
    C = dict(cloth=('#14141c', '#23232e', '#363644', '#4e4e60', '#747488'), skin=('#7a4a30', '#a86c48', '#d49a6c', '#ecbc90', '#fbdcb8'), band=('#5a0c18', '#8c1626', '#c42a38', '#e4545c', '#f89a98'), white='#ffffff', eye='#14101c')
    def B(s, m):
        s.group(1.2); s.ell(m('cloth'), V(0, 0, 0), (12.6, 14.6, 12)); s.ell(m('cloth'), V(1, -7, -2), (10.6, 8, 10.4)); s.group(.5); s.ell(m('skin'), V(1.6, 1.0, -8.6), (10.2, 4.2, 5.2)); s.group(.5); s.ell(m('band'), V(0, 7, 0), (13.1, 2.8, 12.6))
        s.group(.4); s.chain(m('band'), [V(-11, 7, 0), V(-16, 9.5, 0), V(-20, 7, 0)], [1.9, 1.8, .9]); s.chain(m('band'), [V(-11, 6, 0), V(-15, 4, 0), V(-18, -.5, 0)], [1.9, 1.7, .8])
        for x in (-2.4, 6): s.group(); s.ell(m('white'), V(x, .8, -13.8), (2.6, 1.9, 1)); s.group(); s.ell(m('eye'), V(x + .9, .8, -15), (1.2, 1.7, .8))
    im = np.array(solid((48, 48, 31, 24), C, B, 0, 0)); on = im[..., 3] > 0; O = np.zeros_like(im)
    for d, c in ((14, (52, 52, 62, 150)), (7, (74, 74, 88, 205))): M = np.zeros_like(on); M[:, :-d] = on[:, d:]; O[M] = c
    O[on] = im[on]; return Image.fromarray(O, 'RGBA')
def penta(size, R_, turn, w=1, cols=((22, 6, 40, 200), (142, 60, 226, 255), (224, 176, 255, 255))):
    """a circle with a five-pointed star in it and five small signs round the edge, all light"""
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size / 2 - .5; q = lambda t, r: (c + math.sin(t) * r, c - math.cos(t) * r)
    for ww, col in ((w + 4, cols[0]), (w + 2, cols[1]), (w, cols[2])):
        for r in (R_, R_ * .84): d.ellipse((c - r, c - r, c + r, c + r), outline=col, width=max(1, ww if r == R_ else ww - 1))
        P = [q(turn + k * TAU_ / 5, R_ * .84) for k in range(5)]; [d.line((*P[k], *P[(k + 2) % 5]), fill=col, width=ww) for k in range(5)]
    for k in range(5): x, y = q(turn + (k + .5) * TAU_ / 5, R_ * .60); d.ellipse((x - 2.6, y - 2.6, x + 2.6, y + 2.6), fill=cols[0]); d.ellipse((x - 1.6, y - 1.6, x + 1.6, y + 1.6), fill=cols[2])
    return im
@fx('hexring', (88, 88, 44, 44), [('fx', 10, 7, True)])
def hexring(a, i, n): return penta(88, 38, TAU_ / 5 * i / n)
@fx('inkball', (60, 34, 42, 17), [('fly', 4, 12, True)])
def inkball(a, i, n):
    def B(s, m):
        s.group(1.6); s.ell(m('ink'), V(0, 0, 0), (9.4, 8.2 + .7 * math.sin(i * 1.6), 8.6)); s.chain(m('ink'), [V(-4, 0, 0), V(-14, 1.4 * math.sin(i * 1.6), 0), V(-25, 2.4 * math.sin(i * 1.6 + 1), 0)], [6.6, 3.6, .8]); [(s.group(.4), s.ell(m('ink'), V(-14 - 8 * ((k * .37 + i / n) % 1), 7 * math.sin(k * 2.6), 0), (2.2, 2.0, 2.0))) for k in range(4)]
    return solid((60, 34, 42, 17), dict(ink=('#040407', '#0b0b12', '#171722', '#34344a', '#8c8cb0')), B)
def _castle(): import castle; return castle
@fx('shieldfly', (70, 60, 35, 30), [('fly', 8, 24, True)])
def shieldfly(a, i, n): s, ml, z, _ = _castle().shieldfly(a, i, n); return render(s, ml, *z)
def ic71(k):
    if k == 'gravebell': return solid((48, 48, 24, 8), BELLC, bell_build(-14, 1.22), 24, 4)
    if k == 'evade': return ninja_icon()
    if k == 'hex': return penta(48, 21, .0)
    if k == 'ventdoll': A = np.array(minidoll(48, 48, 23, 103, .96)); A[:4] = 0; return Image.fromarray(A, 'RGBA')
    if k == 'berserk':      # a face in the dark, and what looks out of it
        im = solid((48, 48, 24, 24), dict(skin=('#120608', '#241012', '#3c1a1c', '#5a2a2a', '#7c4040'), hr=('#080406', '#12090c', '#1e1014', '#301a20', '#4a2c34')), lambda s, m: (s.group(2), s.ell(m('skin'), V(1, -1, 0), (14.4, 16.4, 13.6)), s.ell(m('skin'), V(5, -9, 0), (8.6, 8.0, 9)), s.group(1.4), s.ell(m('hr'), V(-2.4, 5, 0), (15.6, 14.4, 15)), s.ell(m('hr'), V(15.6, -5, 0), (14, 13.6, 13), op=1), s.group(.6), s.chain(m('skin'), [V(13, 4.4, -10), V(16, 1.8, -5), V(16.6, .4, 0), V(16, 1.8, 5), V(13, 4.4, 10)], [1.6, 2.4, 2.0, 2.4, 1.6])), 34, 4); X, Y = grid(48, 48); A = np.array(im)
        for x, y in ((25.4, 25.6), (36.4, 25.2)):
            q = np.hypot(X - x, (Y - y) * 1.5 - (X - x) * (.35 if x < 30 else -.35)); on = A[..., 3] > 0
            for r, c in ((8, (140, 10, 16)), (5.4, (255, 26, 26)), (3.3, (255, 120, 84)), (1.7, (255, 246, 220))): A[(q < r) & on, :3] = c
        return Image.fromarray(A, 'RGBA')
    if k == 'mecheye':
        im = solid((48, 48, 24, 24), dict(steel=('#22283a', '#3e475e', '#66728e', '#98a6c0', '#dce6f6'), lens='#0a1630', bolt_=('#4a3412', '#765420', '#a07c38', '#c8a45c', '#ecd098')), lambda s, m: (s.group(1), s.ell(m('steel'), V(0, 0, 2), (20, 20, 7)), s.group(.4), s.ell(m('lens'), V(0, 0, -3), (13.4, 13.4, 4)), [(s.group(.2), s.ell(m('bolt_'), V(16.6 * math.cos(t), 16.6 * math.sin(t), -3.4), (2.2, 2.2, 1.8))) for t in np.arange(6) * TAU_ / 6 + .3]), 0, 0); X, Y = grid(48, 48); q = np.hypot(X - 24, Y - 24); A = np.array(im)
        for r, c in ((12, (16, 60, 170)), (9.4, (36, 120, 255)), (6.4, (110, 200, 255)), (3.4, (236, 252, 255))): A[q < r, :3] = c
        A[(np.abs(q - 10.6) < .7), :3] = (120, 210, 255); return _star(Image.fromarray(A, 'RGBA'), 33, 14, 5.0)
    if k == 'poison':
        from flesh import hand
        def B(s, m): hand(s, m('skin'), V(-2, -16, 0), V(.08, 1, 0), V(0, 0, -1), .16, 1.75, .34, 1, 1.1, m('nail_'))
        im = solid((48, 48, 24, 25), dict(skin=('#10360c', '#1e5c14', '#37921e', '#66c838', '#b4f47c'), nail_=('#0c2408', '#163c0e', '#245c16', '#387c22', '#5ca83c')), B, 0, 0); X, Y = grid(48, 48); F = np.where(np.array(im)[..., 3] > 0, 1.0, 0); im = L.stack(L.aura(F, (120, 255, 60), 5), im); return L.dots(im, [(9, 14, 5, (150, 240, 70), 230), (39, 9, 4, (190, 255, 110), 230), (41, 22, 3, (150, 240, 70), 200), (7, 27, 3, (190, 255, 110), 200), (34, 3, 3, (150, 240, 70), 160)])
    if k == 'monhand':
        m, F = sheets.load('enemies', 'frankhand'); im = F['stand'][0]; bb = im.getbbox(); c = im.crop(bb); z = min(46 / c.width, 46 / c.height); z = 1 if z >= 1 else z; c = c.resize((round(c.width * z), round(c.height * z)), 0 if z == 1 else 4); o = Image.new('RGBA', (48, 48)); o.paste(c, ((48 - c.width) // 2, 46 - c.height)); return o
    return None
# ------------------------------------------------------------------------------------------------ v72: moss round the feet, the jester's knife, the doll's breath, and the doll that sits behind your shoulder
MOSSC = dict(m1=('#101c0c', '#1f3416', '#335022', '#4d7230', '#7a9c4a'), m2=('#0c1810', '#18301c', '#2a4a2a', '#42683a', '#6a8e56'), st=('#0e180c', '#1c2e14', '#2e4a1e', '#46682c', '#6c8c44'), fl_=('#3a4a16', '#64782a', '#94a83e', '#c0d060', '#eaf6a0'))
@fx('mossbit', (40, 40, 20, 14), [('a', 8, 7, True), ('b', 8, 7, True), ('c', 8, 7, True), ('d', 8, 7, True)])
def mossbit(a, i, n):      # a torn-off pad of moss hanging in the air: a lumpy top with little shoots on it, wet threads trailing from below
    k = 'abcd'.index(a); rng = __import__('random').Random(k * 7 + 2); u = TAU_ * i / n; W_ = (12.5, 9.0, 7.0, 10.5)[k]
    def B(s, m):
        t = 5 * math.sin(u + k); R = rz(t)
        s.group(.8); [s.ell(m('m1' if q % 3 else 'm2'), R @ V(W_ * (q / 3 - 1) * .8, rng.uniform(-.6, 1.2), rng.uniform(-3, 3)), (W_ * rng.uniform(.34, .46), rng.uniform(2.8, 3.9), W_ * .4)) for q in range(7)]
        for q in range(9): x = W_ * (q / 4 - 1) * .86; s.group(.3); L_ = rng.uniform(3, 5.4); s.chain(m('m1' if q % 2 else 'fl_'), [R @ V(x, 2, -2), R @ V(x + .6 * math.sin(u + q), 2 + L_, -2)], [1.0, .55])
        for q in range(6): x = W_ * (q / 2.5 - 1) * .8; L_ = rng.uniform(5, 14) * (1 - .3 * abs(x) / W_); s.group(.3); s.chain(m('st'), [R @ V(x, -1.6, -1), R @ V(x + 1.1 * math.sin(u + q * .7), -2 - L_ * .5, -1), R @ V(x + 2.6 * math.sin(u + q * .7 - .9), -2 - L_, -1)], [1.3, 1.0, .5])
    return solid((40, 40, 20, 14), MOSSC, B, 0, 14)
def _carn(): import carnival; return carnival
@fx('jknife', (52, 52, 26, 26), [('fly', 8, 22, True)])
def jknife(a, i, n):
    C = _carn(); t = -TAU_ * i / n; v = V(math.cos(t), math.sin(t), 0); return solid((52, 52, 26, 26), dict(C.style('jester', 'throw', 0)['c']), lambda s, m: C.jknife(s, m, V(0, 0, 0) - v * 7, v, 1.0))
@fx('gaspuff', (120, 104, 60, 60), [('fx', 12, 12, False)])
def gaspuff(a, i, n):      # one breath of it: it rolls out, hangs there and goes to rags
    X, Y = grid(120, 104); u = i / (n - 1); x, y = (X - 60) / 1.12, Y - 58; r = np.hypot(x, y); R_ = 14 + 34 * (1 - (1 - u) ** 2.4); th = np.arctan2(y, x); bl = np.zeros_like(r)
    for k in range(9): t = k * TAU_ / 9 + .8 * u; rr = R_ * (.56 + .1 * math.sin(k * 2.3)); bl = np.maximum(bl, 1 - np.hypot(x - rr * math.cos(t), (y - rr * math.sin(t) * .8)) / (R_ * (.44 + .10 * math.sin(k * 1.7))))
    bl = np.maximum(bl, 1 - r / (R_ * .72)); f = bl - np.clip(u - .45, 0, 1) * 1.35 * fbm(X / 11 + 7, (Y + 20 * u) / 11, 6) - .16 * u; sh = bl + .40 * (fbm((X - 14 * u) / 13, Y / 13, 9) - .5) - .018 * (y + .5 * x) * 26 / R_; A = np.zeros((104, 120, 4), np.uint8); al = 1 - .45 * u
    for t, c, q in ((-9, (50, 66, 18), 150), (.16, (84, 112, 28), 176), (.42, (128, 160, 42), 190), (.70, (176, 206, 74), 200)): A[(f > 0) & (sh > t)] = (*c, int(q * al))
    e = f > 0; ed = e & ~(np.roll(e, 1, 0) & np.roll(e, -1, 0) & np.roll(e, 1, 1) & np.roll(e, -1, 1)); A[ed] = (34, 46, 14, int(210 * al)); D = [(60 + math.cos(k * 2.4) * R_ * (.5 + .7 * u), 58 + math.sin(k * 2.4) * R_ * .8 * (.5 + .6 * u) - 10 * u, 3 if k % 3 else 2, (214, 240, 110), int(220 * (1 - u))) for k in range(6)]; return L.dots(Image.fromarray(A, 'RGBA'), D)
def minidoll(w, h, ax, ay, k=.5, anim='stand', i=0, n=8, yaw=None):
    import cast; C = _carn(); st = dict(C.style('doll', anim, i), k=k); po = dict(C.pose(st, anim, i, n)); po.update(anchor=0); b = cast.humanoid(st, po); return hd.pixels(b.s, b.m.l, w, h, ax, ay)
@fx('littledoll', (84, 84, 42, 66), [('float', 8, 7, True), ('shoot', 5, 14, False)])
def littledoll(a, i, n):      # a small copy of the Possessed Doll. Its jaw drops when it copies a shot
    if a == 'float': return minidoll(84, 84, 42, 66, .44, 'stand', i, 8)
    return minidoll(84, 84, 42, 66, .44, 'gas', (3, 5, 6, 7, 9)[i], 10)
# ------------------------------------------------------------------------------------------------ the third perks: Jragon's pool of lava, the rope (or chain) of Hogtie, Jupiter's field
LAVA = [(58, 16, 14), (122, 26, 16), (206, 58, 20), (250, 122, 30), (255, 194, 66), (255, 244, 170)]
@fx('lavapool', (228, 104, 114, 66), [('in', 5, 15, False), ('fx', 10, 10, True), ('out', 6, 11, False)])
def lavapool(a, i, n):
    """Molten Core: a pool of lava lying on the street. A dark crust round the edge, plates drifting on it, bubbles that swell and burst, drops thrown up"""
    w, h, cx, cy = 228, 104, 114, 66; X, Y = grid(w, h); X, Y = np.floor(X / 2) * 2 + 1, np.floor(Y / 2) * 2 + 1; t = i / n if a == 'fx' else 0.; g = [.34, .62, .86, .97, 1.][i] if a == 'in' else 1 - .05 * i if a == 'out' else 1.; cool = i / (n - 1) if a == 'out' else 0.
    x, y = (X - cx) / (104 * g), (Y - cy) / (31 * g); th = np.arctan2(y, x); edge = 1 + .06 * np.sin(th * 5 + 1) + .05 * np.sin(th * 3 - 2) + .03 * np.sin(th * 9); r = np.hypot(x, y) / edge; c, s_ = math.cos(t * TAU_), math.sin(t * TAU_)
    f = fbm(X / 19 + .5 * c + 3, Y / 7.5 + .5 * s_, 5); v = np.clip(1.06 - r, 0, 1) ** .55 * .62 + .62 * (f - .32) - .75 * cool; k = np.digitize(v, (.10, .24, .40, .58, .74)); A = np.zeros((h, w, 4), np.uint8); on = r < 1; A[on] = (*LAVA[0], 255)
    for q, col in enumerate(LAVA): A[on & (k == q)] = (*col, 255)
    A[on & (r > .93)] = (*LAVA[0], 255); A[on & (r > .86) & (r <= .93) & (k > 1)] = (*LAVA[1], 255); up = on & (r > .90) & (y < -.25) & (np.sin(th * 13) > 0); A[up] = (96, 40, 30, 255)
    im = Image.fromarray(A, 'RGBA'); d = ImageDraw.Draw(im); O = (24, 14, 18, 255)
    if a != 'in' or i > 2:
        for j, (bx, by, br, ph) in enumerate(((-52, 2, 8, .0), (6, -9, 7, .35), (40, 6, 10, .6), (-14, 12, 9, .8), (72, -4, 6, .15))):      # bubbles
            u = (t + ph) % 1; R_ = br * min(1, u / .6) * (1 - .8 * cool); px, py = cx + bx, cy + by
            if u < .7:
                if R_ > 2: d.ellipse((px - R_ - 1, py - R_ * .95 - 1, px + R_ + 1, py + R_ * .5 + 1), fill=(*LAVA[1], 255)); d.ellipse((px - R_, py - R_ * .95, px + R_, py + R_ * .5), fill=(*LAVA[3 if cool < .4 else 2], 255)); d.ellipse((px - R_ * .7, py - R_ * .8, px + R_ * .3, py), fill=(*LAVA[4 if cool < .4 else 3], 255)); d.rectangle((px - R_ * .4, py - R_ * .6, px - R_ * .4 + 2, py - R_ * .6 + 1), fill=(*LAVA[5], 255))
            elif cool < .5:
                z = (u - .7) / .3; d.ellipse((px - br - 3 * z, py - br * .4 - z, px + br + 3 * z, py + br * .4 + z), outline=(*LAVA[4], 255), width=2)
                for q in (-1, 0, 1): e = 4 - 2 * z; ex, ey = px + q * (4 + 11 * z), py - (20 + 8 * (q == 0)) * math.sin(z * math.pi) - 2; d.rectangle((ex - e / 2, ey - e / 2, ex + e / 2, ey + e / 2), fill=(*LAVA[4], 255))
    A = np.array(im); e = A[..., 3] > 0; o = np.zeros_like(e); o[1:] |= e[:-1]; o[:-1] |= e[1:]; o[:, 1:] |= e[:, :-1]; o[:, :-1] |= e[:, 1:]; A[o & ~e] = O
    if cool: A[..., 3] = (A[..., 3] * (1 - .8 * max(0, cool - .35) / .65)).astype(np.uint8)
    return Image.fromarray(A, 'RGBA')
ROPEC = dict(twist=('#2e1a0c', '#56341a', '#7e5228', '#9a6a38', '#b4824a'), rope=('#4a2e16', '#7e5228', '#b4824a', '#d8ae70', '#f2d8a4'), knot=('#5c3a1c', '#946434', '#c8965a', '#e6c088', '#fae8c0'), steel=('#23262f', '#444a58', '#747d90', '#a8b2c4', '#e6ecf6'))
def _hogtie(chain):
    def draw(a, i, n):      # three turns round the body, only the half in front of him, and a knot with two loose ends. When it goes on it whips round from one side
        got = (i + 1) / n * 3.6 if a == 'tie' else 9; b = math.sin(i / n * TAU_) if a == 'bound' else 0.
        def B(s, m):
            for q in range(3):
                u = min(1, max(0, got - q)); yy = (q - 1) * 7.4 + .5 * b * (q - 1); R_ = 17.4 - .5 * b - (q == 1) * .8
                if u <= 0: continue
                P_ = [V(math.cos(t) * R_, yy + math.sin(t) * 3.6 + (t - 4.71) * .7, math.sin(t) * 9) for t in np.linspace(math.pi, math.pi + math.pi * u, max(3, int(24 * u)))]
                if chain:
                    L_ = P_[::2]
                    for j, (p, r) in enumerate(zip(L_, L_[1:])): s.group(.5); (s.ring(m('steel'), (p + r) / 2, V(0, 0, 1), 2.7, 1.05) if j % 2 == 0 else s.chain(m('steel'), [p, r], [1.5, 1.5]))
                else: s.group(.8); s.chain(m('rope'), P_, [2.5] * len(P_)); g = s.g; s.tex.append(((g,), lambda P, N: np.where(np.mod(P[:, 0] + P[:, 1] * .9, 4.6) < 1.7, m('twist'), 0)))
            if got > 3:
                K = 'steel' if chain else 'knot'; s.group(.8); s.ell(m(K), V(0, -4, -13), (5.0, 4.6, 3)); s.group(.6); s.ell(m(K), V(0, -4, -15.5), (2.0, 4.8, 2))
                for sd in (-1, 1): s.group(.6); s.chain(m(K if chain else 'rope'), [V(2 * sd, -7, -12), V(5 * sd + b, -12, -12), V((7 if sd > 0 else 6) * sd + 1.6 * b, -18 - sd, -12)], [1.9, 1.8, 2.2])
        return solid((76, 64, 38, 30), ROPEC, B, 0, 0)
    return draw
for _s, _c in (('', False), ('_v', True)): fx('hogtie' + _s, (76, 64, 38, 30), [('tie', 5, 18, False), ('bound', 6, 7, True)])(_hogtie(_c))
def _staticfield(a, i, n, pal, halo):      # Static Discharge: a ring of lightning runs out over the ground, and forks stand up out of it
    import random
    r = random.Random(40 + i // 2 * 7); w, h, cx, cy = 420, 230, 210, 158; u = [.30, .58, .80, .93, 1., 1.02, 1.03][i]; al = [1.6, 1.6, 1.4, 1.15, .85, .6, .35][i]; Rx, Ry = 194 * u, 58 * u; at = lambda t, k=1.: (cx + math.cos(t) * Rx * k, cy + math.sin(t) * Ry * k); N = 14; J = [r.uniform(.93, 1.06) for _ in range(N)]; main, tw = [], []
    for k in range(N): main.append(L.fork(at(k * TAU_ / N, J[k]), at((k + 1) * TAU_ / N, J[(k + 1) % N]), r, .16, 4))
    if i < 5:
        for k in range(9): p = at(k * TAU_ / 9 + r.uniform(-.2, .2)); tw.append(L.fork(p, (p[0] + r.uniform(-16, 16), p[1] - r.uniform(24, 62) * (1 - i * .1)), r, .28, 4))
        for k in range(6): t = k * TAU_ / 6 + r.uniform(-.3, .3); tw.append(L.fork(at(t, .2), at(t, .92), r, .22, 5))
    im = L.volts(w, h, main, tw, al, pal, halo); return L.dots(im, [(at(q)[0], at(q)[1] - 6 - 10 * u, 2, L.R8[pal][3], 235) for q in np.linspace(.2, 6.2, 16)] if i < 6 else [])
_jolt('staticfield', (420, 230, 210, 158), [('fx', 7, 17, False)], _staticfield)
# ------------------------------------------------------------------------------------------------ v90: what the new Frighter minions throw, spill and leave behind
TABLE = dict(silver=('#4a505c', '#7e8894', '#b8c4ce', '#e4ecf2', '#ffffff'), wood_=('#2a160c', '#4a2a16', '#704426', '#986640', '#c49468'), china=('#8a8674', '#b6b29c', '#dedac6', '#f4f1e2', '#ffffff'), blue_=('#1c2c5c', '#2e4684', '#4e6cac', '#8aa4d4', '#c4d4f0'), gold=('#5c3c10', '#94681c', '#c89a34', '#e8c864', '#fff0b4'), wine=('#3c0614', '#641022', '#942036', '#c04a54', '#e88e8c'))
@fx('cutlery', (52, 20, 26, 10), [('knife', 1, 1, True), ('fork', 1, 1, True), ('spoon', 1, 1, True)])
def cutlery(a, i, n):
    import fourth; X_, Y_ = V(1, 0, 0), V(0, 1, 0)
    def B(s, m):
        if a == 'knife': fourth.knife(s, m, V(-5, -.6, 0), X_, Y_, 1.15)
        elif a == 'fork': fourth.fork(s, m, V(-5, 0, 0), X_, Y_, 1.15)
        else: s.group(.5); s.cone(m('silver'), V(-16, 0, 0), V(5, 0, 0), 1.7, 1.2); s.ell(m('silver'), V(10, 0, 0), (6.6, 4.4, 1.8))
    return solid((52, 20, 26, 10), TABLE, B, 0, 0)
def _crock(k):
    def B(s, m, R):
        g = lambda x, y, z: R @ V(x, y, z)
        if k == 'plate': s.group(.5); s.ell(m('china'), V(0, 0, 0), (12.5, 1.5, 12.5), R); s.group(.3); s.ell(m('blue_'), g(0, .7, 0), (9.6, 1.3, 9.6), R); s.group(.3); s.ell(m('china'), g(0, 1.0, 0), (7.6, 1.3, 7.6), R)
        elif k == 'bowl': s.group(.6); [s.ell(m('china'), g(0, -5 + 2.2 * q, 0), (4.6 + 5.2 * (q / 4) ** .6, 1.5, 4.6 + 5.2 * (q / 4) ** .6), R) for q in range(5)]; s.group(.3); s.ell(m('blue_'), g(0, 4.2, 0), (9.9, .9, 9.9), R); s.group(.3); s.ell(m('wine'), g(0, 5.0, 0), (8.2, .8, 8.2), R)
        else: s.group(.5); s.ell(m('gold'), g(0, -9.6, 0), (5.2, 1.2, 5.2), R); s.cone(m('gold'), g(0, -9, 0), g(0, -1, 0), 1.3, 1.5); s.cone(m('gold'), g(0, 2, 0), g(0, 8.5, 0), 4.2, 5.4); s.group(.3); s.ell(m('wine'), g(0, 13.0, 0), (5.2, 1.1, 5.2), R)
    return B
def crockery(a, i, n): return solid((44, 44, 22, 22), TABLE, lambda s, m: _crock(a)(s, m, rz(-360 * i / n - 20) @ rx(28)), 0, 8)
ALL['crockery'] = ((44, 44, 22, 22), [(k, 8, 16, True) for k in ('plate', 'bowl', 'goblet')], crockery)
def _pool(w, h, cx, cy, rx_, ry_, ramp, a, i, n, seed, th=(.10, .24, .40, .58, .74)):      # something wet (or burning) lying on the street
    X, Y = grid(w, h); X, Y = np.floor(X / 2) * 2 + 1, np.floor(Y / 2) * 2 + 1; t = i / n if a == 'fx' else 0.; g = (.35, .68, .92, 1.)[i] if a == 'in' else 1 - .07 * i if a == 'out' else 1.; cool = i / (n - 1) if a == 'out' else 0.; x, y = (X - cx) / (rx_ * g), (Y - cy) / (ry_ * g); q = np.arctan2(y, x); r = np.hypot(x, y) / (1 + .09 * np.sin(q * 5 + seed) + .07 * np.sin(q * 3 - 2 * seed)); c, s_ = math.cos(t * TAU_), math.sin(t * TAU_)
    f = fbm(X / 12 + .5 * c + seed, Y / 5 + .5 * s_, 5); v = np.clip(1.06 - r, 0, 1) ** .55 * .62 + .62 * (f - .32) - .6 * cool; k = np.digitize(v, th); A = np.zeros((h, w, 4), np.uint8); on = r < 1; al = int(255 * (1 - .55 * cool))
    for j, col in enumerate(ramp): A[on & (k == j)] = (*col, al)
    A[on & (r > .88)] = (*ramp[0], al); return A
@fx('winepool', (92, 40, 46, 22), [('in', 4, 14, False), ('fx', 6, 6, True), ('out', 5, 9, False)])
def winepool(a, i, n):
    A = _pool(92, 40, 46, 22, 42, 14, [(34, 6, 40), (64, 14, 70), (92, 26, 96), (124, 46, 122), (170, 90, 160), (236, 180, 226)], a, i, n, 3, (.10, .30, .55, .80, .92)); return Image.fromarray(A, 'RGBA')
@fx('firetrail', (84, 60, 42, 44), [('in', 4, 14, False), ('fx', 8, 11, True), ('out', 5, 9, False)])
def firetrail(a, i, n):      # where the Magma Crawler has been: a glowing patch with small flames on it
    im = Image.fromarray(_pool(84, 60, 42, 44, 36, 11, LAVA, a, i, n, 7), 'RGBA'); d = ImageDraw.Draw(im); up = (.2, .6, .9, 1)[i] if a == 'in' else 1 - i / (n - .4) if a == 'out' else 1.
    for j, (x, y) in enumerate(((-22, 0), (-8, -5), (9, -4), (23, 1), (-13, 5), (4, 4))):
        t = (i / 8 + j * .37) % 1; h = (9 + 11 * abs(math.sin(math.pi * (t + j * .2)))) * up; b = 4.2 * up; sw = 2.6 * math.sin(TAU_ * t + j); X, Y = 42 + x, 44 + y
        for q, col in ((1., (206, 58, 20, 255)), (.68, (250, 122, 30, 255)), (.36, (255, 214, 96, 255))): h > 4 and d.polygon([(X - b * q, Y), (X - b * .7 * q, Y - h * .35 * q), (X + sw * q, Y - h * q), (X + b * .8 * q, Y - h * .3 * q), (X + b * q, Y), (X, Y + 1.6 * q)], fill=col)
    return im
@fx('rootgrab', (84, 72, 42, 58), [('up', 5, 16, False), ('hold', 4, 6, True), ('down', 4, 12, False)])
def rootgrab(a, i, n):      # the roots of the Living Stump round somebody's legs
    u = (.18, .45, .72, .92, 1.)[i] if a == 'up' else 1. if a == 'hold' else (.8, .52, .26, .08)[i]; w = math.sin(TAU_ * i / n) if a == 'hold' else 0.; C_ = dict(bark=('#1c140e', '#36281c', '#584230', '#7c6048', '#a88a68'), moss=('#1c2c14', '#30481e', '#4c6c2c', '#729444', '#a4c074'))
    def B(s, m):
        for k in range(8):
            t0 = TAU_ * k / 8 + .3; P = []
            for q in range(8): v = q / 7 * u; t = t0 + v * 2.3; r = 24 - 13.5 * ss_(v * 1.5) + .8 * w; P.append(V(r * math.cos(t), -1 + 33 * v ** 1.25 + (k % 3) * 3 * v, r * math.sin(t) * .8))
            s.group(.7); s.chain(m('bark'), P, [(3.6 * (1 - .82 * q / 7) + .35) * (.55 + .45 * u) for q in range(8)])
            if k % 3 == 0 and u > .7: s.group(.3); s.ell(m('moss'), P[3], (3.0, 1.6, 2.8))
            s.group(.5); s.ell(m('bark'), V(25 * math.cos(t0), .6, 20 * math.sin(t0)), (5.0, 2.0, 4.0))
    return solid((84, 72, 42, 58), C_, B, 0, 14)
ss_ = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., x)))
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(2) as p: print(*p.imap(run, sys.argv[1:] or list(ALL))); print(*p.imap(run, [n + '_g' for n in GREEN if not sys.argv[1:] or n in sys.argv[1:]] + [n + q for q, L_ in (('_r', RED), ('_b', BLUE), ('_p', PURPLE)) for n in L_ if not sys.argv[1:] or n in sys.argv[1:]]))
