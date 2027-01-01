"""v63: the harvest. Jack the Reaper (the boss of Stage 5), his pumpkin bomb and his reaching arm, and the big black crow."""
import math
import numpy as np
from core import *
from cast import Mats
K = dict; UP = V(0, 1, 0); T_ = math.tau
WOOD = ('#24170f', '#432c1c', '#69482e', '#8f6844', '#b99064'); WOOD2 = ('#1b120d', '#332117', '#513626', '#70503a', '#94705a')
PUMP = ('#6e2408', '#ad4310', '#e06c1a', '#f7963a', '#ffc474'); STEM = ('#26301a', '#41502a', '#627440', '#879a5c', '#b0be86'); LEAFC = ('#5c260e', '#8c4016', '#b8601e', '#d88434', '#f0b060')
SICK = ('#4a505c', '#747d8c', '#a8b2c0', '#dbe2ea', '#ffffff'); STRAW = ('#7a5a1c', '#a8822c', '#d8b24a', '#f0d078', '#fff0b0')
COLS = dict(skin=WOOD, wood_=WOOD, twig=WOOD2, pump=PUMP, stem=STEM, leaf_=LEAFC, sick=SICK, straw=STRAW)
FIREC = ((255, 120, 26), (255, 206, 74), (255, 252, 214))

def pumpkin(s, m, c, R, r=13.0, lit=1.0, mood=0, stem=1, stem_sway=0, face=1):
    """a carved head: eight fat ribs, a crooked stem, light behind the eyes and the teeth. returns its group"""
    q = lambda x, y, z: c + R @ V(x, y, z) * (r / 13); s.group(1.1); k = r / 13
    for a in range(9):
        t = T_ * a / 9 + .35; d = V(math.cos(t), 0, math.sin(t)); s.ell(m('pump'), q(d[0] * 5.6, 0, d[2] * 5.8), (8.6 * k, 11.6 * k, 7.2 * k), R @ ry(-math.degrees(t)))
    hg = s.g; s.group(.8); s.chain(m('stem'), [q(-.6, 9.6, 0), q(-1.4, 14, .4), q(-5 - stem_sway * .4, 18.6, 1.0), q(-9.6 - stem_sway, 18.8, 1.4)], [3.8 * k, 2.7 * k, 2.1 * k, 2.5 * k]) if stem else None
    if face and lit > .02:
        def f(z):
            H = [hg]; g = lambda y, zz: z.fr(q(math.sqrt(max(4, 14.4 ** 2 * (1 - (y / 12.4) ** 2) - zz * zz)) - .6, y, zz)); w = min(1, lit); mix = lambda a, b: tuple(int(u * w + v * (1 - w)) for u, v in zip(a, b)); dk = (60, 18, 6)
            def cut(P, grow=.9):
                C = np.mean(P, 0); z.poly([g(*(C + (np.array(p) - C) * (1 + grow / 4))) for p in P], dk, H); z.poly([g(*p) for p in P], mix(FIREC[0], (30, 12, 8)), H); z.poly([g(*(C + (np.array(p) - C) * .74)) for p in P], mix(FIREC[1], (30, 12, 8)), H)
                if lit > .5: z.poly([g(*(C + (np.array(p) - C) * .40)) for p in P], mix(FIREC[2], (30, 12, 8)), H)
            for s_ in (-1, 1): cut([(.4 + .3 * mood, s_ * 1.9), (6.6 + 1.0 * mood, s_ * 9.4), (.2, s_ * 8.0)], 1.2)      # slanted eyes
            cut([(-1.2, 0), (-3.4, -1.5), (-3.4, 1.5)], .6)
            o = .6 + 1.5 * mood; up = [(-3.8, -9.6), (-5.4, -6.6), (-4.7, -4.6), (-6.4, -2.6), (-5.3, 0), (-6.4, 2.6), (-4.7, 4.6), (-5.4, 6.6), (-3.8, 9.6)]; lo = [(-7.0 - o, 6.4), (-6.2 - o, 4.0), (-8.6 - o, 2.4), (-7.2 - o, 0), (-8.6 - o, -2.4), (-6.2 - o, -4.0), (-7.0 - o, -6.4)]
            P = up + lo; z.poly([g(y - (.9 if k_ >= 9 else -.8), zz * 1.04) for k_, (y, zz) in enumerate(P)], dk, H); z.poly([g(*p) for p in P], mix(FIREC[0], (30, 12, 8)), H); mid = [((a + b) / 2) for a, b in zip(*[np.interp(np.linspace(-8, 8, 17), [p[1] for p in sorted(L_, key=lambda p: p[1])], [p[0] for p in sorted(L_, key=lambda p: p[1])]) for L_ in (up, lo)])]
            z.stroke([g(y, zz) for y, zz in zip(mid, np.linspace(-7, 7, 17))], (1.5 + mood) * z.R * z.sc.S * .8, mix(FIREC[1], (30, 12, 8)), H, .9)
        s.hd.append(f)
    return hg

def bone_(s, m, a, b, r1, r2, seed, side=1, mt='wood_'):
    """a branch: never quite straight, a second thin shoot wound round it, a snapped-off twig"""
    g = np.random.RandomState(seed); d = norm(b - a); L = np.linalg.norm(b - a); u = norm(np.cross(d, V(.2, .3, 1))); w = np.cross(d, u); N = 5; pts, rs = [], []
    for i in range(N): t = i / (N - 1); j = math.sin(math.pi * t); pts.append(a + d * L * t + (u * g.uniform(-1, 1) + w * g.uniform(-1, 1)) * 1.5 * j); rs.append((r1 + (r2 - r1) * t) * (1 + .22 * (i % 2)))
    s.group(.5); s.chain(m(mt), pts, rs); G = s.g; s.group(.2); p2 = [a + d * L * t + (u * math.cos(t * 7 + seed) + w * math.sin(t * 7 + seed)) * ((r1 + r2) * .62) for t in np.linspace(.04, .96, 9)]; s.chain(m('twig'), p2, [.9] * 9)
    if side: t = g.uniform(.35, .65); q = a + d * L * t; e = norm(d * .7 + (u * g.choice((-1, 1)) + w * g.uniform(-.4, .4))); s.group(.2); s.chain(m('twig'), [q, q + e * 4.0, q + e * 7.4 + UP * 1.6], [1.0, .8, .35])
    return G

def sickle(s, m, o, d, pal, L, ax, open_=0):
    """a finger: a knuckle of wood, then a long curved blade"""
    d, pal = norm(d), norm(pal - d * np.dot(pal, d)); s.group(.2); s.cone(m('wood_'), o - d * 1.2, o + d * 3.0, 1.7, 1.3); s.group(.15); b = o + d * 2.4; N = 9; hook = 1.0 - .30 * open_; O, I = [], []
    for i in range(N):
        t = i / (N - 1); a = t * 1.75 * hook; r = L * .72; c = b + pal * r * (1 - .10); p = b + d * r * math.sin(a) * 1.18 + pal * r * (1 - math.cos(a)) * 1.02; n = norm(-pal * math.cos(a) + d * math.sin(a)); w = 2.7 * math.sin(math.pi * min(1, .20 + .80 * t)) ** .8 + .12; O.append(p + n * w * .55); I.append(p - n * w * .75)
    for i in range(N - 1): s.quad(m('sick'), O[i], O[i + 1], I[i + 1], I[i], .42)
    return O[-1]

def claw(s, m, h, d, pal, op=0, L=26, sc=1.0):
    """the hand: a knot of wood and four sickles. returns the span of the blades (for the light they leave behind)"""
    d = norm(d); pal = norm(pal - d * np.dot(pal, d)); ax = np.cross(d, pal); s.group(.6); s.ell(m('wood_'), h + d * 1.6, (4.4 * sc, 3.2 * sc, 4.6 * sc), frame_from(d, -pal)); tips = []
    for k in range(4):
        q = k - 1.5; dd = norm(d + ax * q * (.24 + .26 * op) - pal * (.30 * op - .05 * abs(q)) + pal * .10 * (k % 2)); tips.append(sickle(s, m, h + d * 3.6 * sc + ax * q * 2.5 * sc, dd, pal, (L - 1.6 * abs(q - .3)) * sc, ax, op))
    t = ax * -1; s.group(.2); sickle(s, m, h + d * .6 - ax * 4.2 * sc, norm(d * .55 - ax * .8), pal, L * .62 * sc, ax, op); return h + d * 5, tips[1] * .5 + tips[2] * .5

def bomb_at(s, m, c, i=0, r=8.6):
    pumpkin(s, m, c, ry(20) @ rz(-6), r, 1.0, .5, stem=0); s.group(); s.chain(m('straw'), [c + V(0, r * .82, 0), c + V(-1.5, r * 1.25, 0), c + V(-4.4, r * 1.45, 0)], [1.2, 1.0, .8]); return c + V(-4.4, r * 1.5, 0)

LEG = 49; ARM = 27
FEET = [(16, 0), (6, 0), (-6, 0), (-16, 1), (-15, 9), (-3, 13), (10, 11), (18, 5)]
def jack(anim, i, n):
    """Jack the Reaper: a carved pumpkin on a tall thin body of twisted branches, sickles for fingers"""
    import attacks
    from creatures import Scene
    s = Scene(1.40, 34, 7); m = Mats(COLS); a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); s.segs = []; frame = int(i)
    p = K(y=.8 * sn, x=0, lean=13, tw=8, hf=(27, 42 + 1.2 * sn, 22), hn=(13, 38 + 1.2 * sn, -26), df=(.70, -.70, .10), dn=(.62, -.78, -.10), pf=(-.7, -.7, 0), pn=(-.7, -.6, 0), of=.2, on=.2, nod=2 + 1.5 * sn, mood=.15, fn=(-9, 0, -8), ff=(11, 0, 9), lit=1, sway=1.2 * sn, hh=0)
    if anim == 'walk':
        u = (i / n * 8) % 8; f = lambda u: K__(FEET, u % 8); A, B = f(u), f(u + 4); p.update(y=-1.5 + 1.8 * math.cos(2 * a), lean=20, tw=9 * cs, ff=(A[0], A[1], 9), fn=(B[0], B[1], -8), hf=(25 - 7 * cs, 43 + 2 * sn, 23), hn=(15 + 7 * cs, 39 - 2 * sn, -26), nod=-3 + 2 * sn, sway=4 + sn)
    if anim == 'talk': k = (0, 1, .35, .85, .15, .7)[frame % 6]; p.update(lean=10, hf=(33, 62 + 2 * sn, 22), df=(.55, .82, .1), pf=(.9, -.2, 0), of=.9, hn=(20, 36, -27), mood=.2 + .8 * k, nod=2 + 5 * k)
    SW = [K(lean=2, tw=-22, hf=(16, 80, 30), hn=(24, 40, -22), df=(-.1, .98, .1), pf=(.95, .1, 0), of=.5, nod=2, mood=.3), K(lean=-9, tw=-42, hf=(-6, 92, 34), hn=(26, 42, -22), df=(-.62, .78, .1), pf=(.75, .65, 0), of=.8, nod=2, mood=.5), K(lean=-12, tw=-48, hf=(-10, 94, 36), hn=(26, 42, -22), df=(-.78, .62, .1), pf=(.6, .8, 0), of=.9, nod=1, mood=.7),
          K(lean=30, tw=36, x=8, y=-7, hf=(50, 40, 6), hn=(-4, 44, -28), df=(.94, -.30, -.1), pf=(-.3, -.95, 0), of=.55, nod=-10, mood=1, ff=(24, 0, 9), fn=(-15, 0, -8), sway=8), K(lean=33, tw=50, x=9, y=-9, hf=(41, 22, -2), hn=(-6, 44, -28), df=(.62, -.78, -.1), pf=(-.8, -.6, 0), of=.4, nod=-12, mood=.9, ff=(25, 0, 9), fn=(-16, 0, -8), sway=6), K(lean=20, tw=22, x=4, y=-4, hf=(32, 34, 16), hn=(8, 40, -26), df=(.7, -.7, 0), pf=(-.7, -.7, 0), of=.2, nod=-2, mood=.4, ff=(17, 0, 9), fn=(-11, 0, -8))]
    RE = [K(lean=2, tw=-26, hf=(22, 58, 30), hn=(24, 42, -22), df=(.4, .9, .1), pf=(.7, -.6, 0), of=.6, nod=2, mood=.4), K(lean=-6, tw=-40, hf=(16, 62, 34), hn=(28, 46, -20), df=(.75, .6, .1), pf=(.5, -.8, 0), of=1, nod=0, mood=.8), K(lean=26, tw=34, x=6, y=-6, hf=(46, 31, 14), hn=(-6, 44, -26), df=(1, 0, 0), pf=(0, -1, 0), nod=-10, mood=1, ff=(23, 0, 9), fn=(-15, 0, -8), hh=1), K(lean=24, tw=32, x=6, y=-6, hf=(45, 31, 14), hn=(-5, 43, -26), df=(1, 0, 0), pf=(0, -1, 0), nod=-9, mood=.8, ff=(23, 0, 9), fn=(-15, 0, -8), hh=1), K(lean=13, tw=8, x=1, y=-2, hf=(27, 46, 20), hn=(8, 40, -26), df=(.9, -.4, 0), pf=(-.4, -.9, 0), of=.3, nod=0, mood=.3)]
    BO = [K(lean=8, tw=18, hf=(26, 44, 20), hn=(-12, 40, -20), dn=(-.8, -.5, .3), pn=(-.3, .2, .9), nod=4, mood=.3), K(lean=12, tw=34, hf=(30, 44, 16), hn=(-17, 34, -2), dn=(-.3, -.3, .9), pn=(-.8, 0, 0), nod=6, mood=.6, back=1), K(lean=2, tw=14, hf=(30, 40, 18), hn=(-17, 72, -30), dn=(-.1, .98, 0), pn=(.98, 0, 0), on=.5, nod=0, mood=.8, bomb=1), K(lean=-10, tw=36, hf=(34, 46, 14), hn=(-30, 76, -28), dn=(-.35, .93, 0), pn=(.93, .35, 0), on=.5, nod=-2, mood=1, bomb=1),
          K(lean=26, tw=-34, x=6, y=-5, hf=(-2, 46, 26), hn=(48, 62, -14), dn=(.95, .1, 0), pn=(.1, -.95, 0), on=1, nod=-10, mood=1, ff=(12, 0, 9), fn=(18, 0, -8), sway=8), K(lean=20, tw=-22, x=4, y=-4, hf=(8, 44, 25), hn=(40, 44, -18), dn=(.8, -.6, 0), pn=(-.6, -.8, 0), on=.5, nod=-4, mood=.5, ff=(10, 0, 9), fn=(12, 0, -8))]
    CL = [K(lean=10, tw=0, hf=(24, 50, 22), hn=(18, 48, -24), df=(.4, .9, .1), dn=(.3, .9, -.1), pf=(.9, -.4, 0), pn=(.9, -.4, 0), nod=4, mood=.3), K(lean=-2, tw=0, hf=(24, 74, 32), hn=(-10, 66, -38), df=(.30, .92, .30), dn=(-.02, .92, -.36), pf=(.94, -.3, 0), pn=(.94, 0, 0), of=1, on=1, nod=2, mood=.9), K(lean=-7, tw=0, hf=(25, 80, 35), hn=(-14, 70, -42), df=(.34, .88, .38), dn=(-.10, .90, -.42), pf=(.94, -.3, 0), pn=(.99, 0, 0), of=1.25, on=1.25, nod=0, mood=1), K(lean=-7, tw=0, hf=(25, 81, 35), hn=(-14, 71, -42), df=(.36, .87, .40), dn=(-.12, .89, -.44), pf=(.94, -.3, 0), pn=(.99, 0, 0), of=1.35, on=1.35, nod=0, mood=1)]
    X = dict(swing=SW, reach=RE, bomb=BO, claws=CL).get(anim)
    if X: k = int(max(0, min(len(X) - 1, i))); p.update(attacks.mix({**{q: v for q, v in p.items()}, **X[k]}, {**{q: v for q, v in p.items()}, **X[min(len(X) - 1, k + 1)]}, i - k)); p.update({q: X[k].get(q, 0) for q in ('hh', 'bomb', 'back')})
    if anim == 'sweep': u = (i / n * 8) % 8; f = lambda u: K__(FEET, u % 8); A, B = f(u * 1), f(u + 4); p.update(y=-9 + 1.5 * math.cos(2 * a), x=4, lean=44, tw=10 * sn, ff=(A[0] * 1.25 - 6, A[1] * 1.1, 9), fn=(B[0] * 1.25 - 6, B[1] * 1.1, -8), hf=(62, 44 + 3 * sn, 17), hn=(56, 38 - 3 * sn, -21), df=(.97, .05, .22), dn=(.97, -.1, -.26), pf=(0, -.9, -.4), pn=(0, -.9, .4), of=.75, on=.75, nod=-24, mood=1, sway=16)
    fall = 0
    if anim == 'death': fall = (0, .06, .22, .46, .70, .86, .96, 1)[min(7, frame)]; p.update(lean=-6 - 20 * min(1, fall * 4) + 20 * fall, tw=0, hf=(26 + 14 * fall, 62 * (1 - fall) + 3, 24), hn=(-10 - 16 * fall, 58 * (1 - fall) + 3, -28), df=(.8, .5 - .5 * fall, .2), dn=(-.8, .5 - .5 * fall, -.2), pf=(0, -1, .2), pn=(0, -1, -.2), of=.8, on=.8, nod=-20, mood=.8 * (1 - fall), lit=(1, 1, 1, .95, .85, .75, .6, 0)[min(7, frame)], sway=0)
    Y = 1 - fall * .93; T = ry(p['tw']) @ rz(-p['lean'] * (1 - fall * .6)); hip = V(p['x'], (LEG + p['y']) * Y + 3 * fall, 0); tl = lambda x, y, z: hip + T @ V(x, y * Y, z); sw = p['sway']
    # ---- legs: two bare branches with roots for feet
    for z, ft, sd in ((-1, p['fn'], 11), (1, p['ff'], 17)):
        ft = V(*ft[:3]) + V((-14 if z < 0 else 12) * fall, 1.6, 6 * z * fall); h = hip + ry(p['tw'] * .4) @ V(0, -1, z * 4.6); kn, ft = ik(h, ft, 26, 26, V(1, .1, z * .3)) if fall < .3 else ((h + ft) / 2 + V(3 * z, 1.5, 5 * z), ft)
        bone_(s, m, h, kn, 2.7, 2.2, sd); bone_(s, m, kn, ft + UP * 1.6, 2.1, 1.7, sd + 1); s.group(.6); s.ell(m('wood_'), kn, (3.1, 3.1, 3.1)); s.group(.4)
        for k in (-1, 0, 1): s.chain(m('wood_'), [ft + UP * 2.2, ft + V(5, .8, k * 3.2), ft + V(10 - abs(k) * 2, -.4, k * 5.4)], [2.2, 1.6, .5])
        s.chain(m('wood_'), [ft + UP * 2, ft + V(-5, -.3, -z)], [1.8, .5])
    # ---- trunk: branches twisted round each other, ribs of twigs
    sp = [tl(0, 0, 0), tl(-1.6, 9, .6), tl(.4, 18, -.6), tl(-.6, 27, 0), tl(1.2, 35, 0)]; s.group(1.0); s.chain(m('wood_'), sp, [4.2, 3.0, 3.4, 4.2, 2.8]); s.ell(m('wood_'), tl(0, 0, 0), (5.2, 4.4 * max(.5, Y), 7.0), T); g0 = s.g
    for q in range(3): s.group(.3); s.chain(m('twig' if q % 2 else 'wood_'), [tl(4.4 * math.cos(t * 5.4 + q * 2.1), 1 + 31 * t, 4.8 * math.sin(t * 5.4 + q * 2.1)) for t in np.linspace(0, 1, 13)], [1.5] * 13)
    s.group(.8); s.chain(m('wood_'), [tl(-1, 28, -14.6), tl(1, 30.6, -7), tl(0, 31.4, 0), tl(1, 30.6, 7), tl(-1, 28, 14.6)], [3.4, 2.9, 3.2, 2.9, 3.4])
    for r, (y, w) in enumerate(((25.5, 10.2), (20.4, 9.6), (15.4, 8.2))):
        for z in (-1, 1): s.group(.2); s.chain(m('wood_' if r % 2 == 0 else 'twig'), [tl(-3, y + 1.5, z * 1.2), tl(-1, y + 1.6, z * w), tl(6.6, y - 1.0, z * w * .74), tl(9.2, y - 3.2, z * 1.7)], [1.4, 1.6, 1.4, .7])
    for z, q in ((-1, 0), (1, 1), (-1, 2), (1, 3)): s.group(.2); b_ = tl(-1, 30.5, z * (9 + q)); s.chain(m('twig'), [b_, b_ + T @ V(-4 - q * .5, 6.5, z * 3), b_ + T @ V(-5 - q, 12.5 - q, z * 5.5)], [1.4, 1.1, .4])      # shoots standing up from the shoulders
    for q in range(9): t = q * .7 - 2.8; s.group(.3); o = tl(1 + 4.0 * math.cos(t), 34.0, 4.4 * math.sin(t)); s.cone(m('leaf_' if q % 3 else 'straw'), o, o + (T @ V(7.4 * math.cos(t), -4.6 - (q % 3) * 2.0, 8.6 * math.sin(t))) * (1, max(.3, Y), 1) + V(-sw * .25, 0, 0), 2.5, .4)      # a collar of dead leaves
    # ---- head
    HR = ry(20 + p['tw'] * .2) @ rz(-p['nod'] - p['lean'] * .22 * (1 - fall)); c = tl(4.2, 46.5, 0); hg = None
    if fall: c = V(c[0] * (1 - fall) + 9 * fall, max(12.4, c[1] * (1 - fall ** 1.5) + 12.4 * fall ** 1.5 + (6 if frame == 5 else 0)), 0); HR = ry(20) @ rz(-fall * 24)
    s.hg = pumpkin(s, m, c, HR, 14.4, p['lit'], p['mood'], stem_sway=sw * .5)
    if p['lit'] > .3: Eg = [c + HR @ V(13, 3.6, z * 6) for z in (-1, 1)]; s.over.append(lambda size, fr, q=1: _halo(size, [fr(e) for e in Eg], 7.5 * p['lit'], q))
    # ---- arms
    s.segs = []
    for z, h, d, pal, op, sd in ((1, p['hf'], p['df'], p['pf'], p['of'], 23), (-1, p['hn'], p['dn'], p['pn'], p['on'], 29)):
        sh = tl(-1, 28, z * 14.6); h = V(*h); h[1] += p['y'] * .5 + LEG - 40; h[0] += p['x'] * .4; ex = 1.55 if anim in ('sweep',) else 1.15 if p.get('hh') else 1.0; el, h = ik(sh, h, ARM * ex, ARM * ex, T @ V(-.6, -.8, z * .7)) if fall < .3 else ((sh + h) / 2 + V(0, 2, 6 * z), h); d, pal = norm(V(*d)), norm(V(*pal))
        bone_(s, m, sh, el, 2.5, 2.1, sd); s.group(.4); s.ell(m('wood_'), el, (2.9, 2.9, 2.9)); bone_(s, m, el, h, 2.1, 1.8, sd + 1, 0)
        if z > 0 and p.get('hh'): s.wrist = s.pt(h); s.group(.3); [s.cone(m('twig'), h, h + V(4, q * 1.4, q * 1.2), 1.2, .5) for q in (-1, 0, 1)]; continue
        if z < 0 and p.get('back') and False: continue
        A, B = claw(s, m, h, d, pal, op); s.segs.append((A - norm(B - A) * 2, B)) if not (anim == 'swing' and z < 0) else None
        if z < 0 and p.get('bomb'): f_ = bomb_at(s, m, h + d * 14 + pal * 3 + V(3, 0, -12), r=10); s.over.append(lambda size, fr, q=1: _halo(size, [fr(f_)], 6, q, (255, 220, 120)))
    s.pel = hip; return s, m.l, (620, 400, 310, 320), 3

def _halo(size, pts, r, q=1, col=(255, 140, 30)):
    from PIL import Image
    A = np.zeros((size[1], size[0], 4), np.uint8); Y_, X_ = np.mgrid[0:size[1], 0:size[0]]
    for x, y, *_ in pts:
        d = np.hypot(X_ + .5 - x, Y_ + .5 - y) / q
        for R_, al in ((1.0, 34), (.62, 60)): A[d < R_ * r] = np.maximum(A[d < R_ * r], (*col, al))
    return Image.fromarray(A, 'RGBA')
def K__(a, u): k = int(u) % len(a); t = u - int(u); b = a[(k + 1) % len(a)]; return tuple(x + (y - x) * t for x, y in zip(a[k], b))

# ------------------------------------------------------------------------------------------------ the crow
def crow(anim, i, n):
    """a crow as big as a dog: ragged wings, a heavy beak, red eyes"""
    from creatures import Scene, _eye, TIP_, K_
    import creatures
    FE = ('#07070c', '#12121b', '#20202e', '#343548', '#565a74'); FE2 = ('#050509', '#0d0d15', '#181823', '#282939', '#43465c')
    s = Scene(1.16, 30, 7); m = Mats(dict(skin=FE, fe=FE, fe2=FE2, beak=('#17151a', '#2c2930', '#48444e', '#6b6672', '#97929e'), leg_=('#1c181c', '#352e33', '#544a50', '#75696f', '#988b90'))); a = T_ * i / n; f = math.sin(a); c = V(0, 40 - 2.6 * f, 0); s.segs = []; tilt = 5; mo = .12
    if anim == 'wind': f = seq([1.2, .95], i); c = V(-4, 44 + i, 0); tilt = 34; mo = 1
    if anim == 'dive': k = max(0, min(2, i)); f = seq([.95, 1.05, .2], k); tilt = seq((-40, -34, 0), k); c = V(seq((0, 4, 0), k), seq((38, 34, 36), k), 0); mo = seq((.9, 1, .3), k)
    tipd = creatures.TIP_; limp = max(0, min(1, (tipd[0] - 50) / 34)) if tipd else 0
    R = rz(tilt); q = lambda x, y, z: c + R @ V(x, y, z)
    # wings: a bone and a fan of separate long feathers
    for z in (1, -1):
        r = q(3, 5, z * 6); up = f; w1 = r + R @ V(-3, 10 + 9 * up, 0) + V(0, 0, z * 13); w2 = r + R @ V(-12, 11 + 20 * up, 0) + V(0, 0, z * 25)
        if limp: w1 = w1 * (1 - limp) + (r + R @ V(-4, 5, z * 15)) * limp; w2 = w2 * (1 - limp) + (r + R @ V(-14, 9, z * 28)) * limp
        s.group(.8); s.chain(m('fe'), [r, w1, w2], [4.4, 3.4, 2.0])
        for lay, (mt, L, wd, N) in enumerate((('fe', 27, 4.0, 9), ('fe2', 14, 3.8, 8))):
            for k in range(N):
                t = k / (N - 1); o = r + (w1 - r) * min(1, t * 2) if t < .5 else w1 + (w2 - w1) * (t - .5) * 2; dn = norm(R @ V(-.95, -.55 - .25 * up, 0) * (1 - t * .5) + (w2 - w1) / 24 * (t ** 1.6) * 1.15 + V(-.25 * t, 0, 0)); ln = L * (.74 + .42 * math.sin(math.pi * (.12 + .74 * t))) * (1 - .10 * (k % 2)); s.group(.25); s.ell(m(mt), o + dn * ln * .5 + V(0, 0, -.9 * lay), (ln * .55, 1.3, wd), frame_from(dn, norm(np.cross(dn, V(.2, .5, z)))))
    # tail, body, legs
    for k in (-2, -1, 0, 1, 2): e = q(-31 - (2 - abs(k)) * 2, -2 - abs(k), k * 5.6); s.group(.3); s.cone(m('fe2' if k % 2 else 'fe'), q(-13, 0, k * 1.8), e, 3.8, 1.8)
    s.group(3); s.ell(m('fe'), q(-2, 0, 0), (17, 10.6, 10.4), R @ rz(8)); s.ell(m('fe'), q(8, 3, 0), (10.6, 10.4, 9.8), R)
    for k in range(5): t = k * 1.2 - 2.4; o = q(14, -1, 4.4 * math.sin(t)); s.group(.4); s.cone(m('fe2'), o, o + R @ V(1.0, -8 - (k % 2) * 2, 2.6 * math.sin(t)), 3.0, .4)      # ragged feathers on the breast
    for z in (-1, 1):
        k_ = q(0, -8, z * 4.4); hang = 1 - min(1, abs(tilt + 34) / 50) if anim == 'dive' else (.24 + .07 * math.sin(a - .8 + .5 * z)) if anim == 'fly' and not limp else 0; e = k_ + R @ V(-5 + 16 * hang, -7 - 1 * hang, 0) + V(-2, 0, 0); s.group(.4); s.cone(m('fe2'), k_, e, 3.4, 1.8); s.group(.2); g_ = e + R @ V(-3 + 7 * hang, -5, 0); s.cone(m('leg_'), e, g_, 1.4, 1.2); [s.cone(m('leg_'), g_, g_ + R @ V(4.6, -2.6, x * 2.6), 1.1, .35) for x in (-1, 0, 1)]; s.cone(m('leg_'), g_, g_ + R @ V(-3, -1.6, 0), 1.0, .35)
    HR = ry(22) @ rz(tilt * .25 - (4 if anim == 'dive' else 0)); h = q(20, 13, 0); hq = lambda x, y, z: h + HR @ V(x, y, z); s.group(2.4); s.cone(m('fe'), q(10, 6, 0), h, 9.4, 8.8); s.ell(m('fe'), h, (11.6, 10.8, 10.4), HR); hg = s.g
    for k in range(4): s.group(.3); s.cone(m('fe'), hq(-4 - k * 1.8, 8.6 - k * 2.6, (k % 2 - .5) * 5), hq(-13 - k * 1.6, 12.6 - k * 4.2, (k % 2 - .5) * 7), 3.0, .4)
    s.group(.5); s.chain(m('beak'), [hq(8, .4, 0), hq(16, .2, 0), hq(23, -3.2, 0), hq(25.4, -7.0, 0)], [5.2, 4.0, 2.2, .5]); s.group(.4); s.chain(m('beak'), [hq(8, -4.0 - mo, 0), hq(15, -5.6 - 3.4 * mo, 0), hq(21, -7.6 - 6.4 * mo, 0)], [3.6, 2.5, .6])
    for z, w_ in ((-6.4, 1), (6.2, .9)): _eye(s, [hg], hq(7.4, 3.2, z), 6.2 * w_, 6, (255, 36, 30), rim=(60, 6, 10), dot=1, lid=((8, 8, 14), (2.4 if z < 0 else -2.4), 1.6))
    s.over.append(lambda size, fr, q=1: _halo(size, [fr(hq(8.6, 3.2, -6.4))], 6.4, q, (255, 30, 30)))
    return s, m.l, (300, 220, 150, 156), 4
CFALL = [('wind', 0, 2, 16, (0, 40, 0), (0, 0, 0)), ('wind', 1, 2, 44, (0, 40, 0), (-2, 4, 0)), ('fly', 1, 6, 84, (0, 40, 0), (-4, -6, 0)), ('fly', 2, 6, 118, (0, 40, 0), (-4, -24, 0)), ('fly', 3, 6, 126, (0, 40, 0), (-4, -21, 0)), ('fly', 4, 6, 132, (0, 40, 0), (-4, -26, 0)), ('fly', 4, 6, 136, (0, 40, 0), (-4, -28, 0)), ('fly', 4, 6, 138, (0, 40, 0), (-4, -28, 0))]
CDRAIN = [('wind', 0, 2, 16, (0, 40, 0), (0, 4, 0)), ('wind', 1, 2, 24, (0, 40, 0), (-1, 5, 0)), ('fly', 2, 6, 14, (0, 40, 0), (0, 3, 0)), ('wind', 0, 2, 26, (0, 40, 0), (1, 5, 0))]

# ------------------------------------------------------------------------------------------------ the farmer scarecrow: straw hat, checked shirt, dungarees, bundles of straw for hands
LINEN = ('#5e5a4e', '#8d8776', '#beb7a2', '#dad4c0', '#f2eedf'); CHECK = ('#4a1014', '#7c1c20', '#b03230', '#cc5648', '#e48a74'); DENIM = ('#1c2a44', '#2c4166', '#42608e', '#6082ae', '#8aa8cc'); HAY = ('#6e4e18', '#a07a2a', '#d0a848', '#eccc78', '#fbecb4')
FARMER = dict(id='farmer', head='farmhead', outfit=['farmgear'], weapon=None, strawhand=1, sleeve='top', topmat='top', legmat='pants', skirt=False, booth=.46, cuffmat='pants', bulk=1.0, sw=11.4, ar=5.0, lr=6.2, ua=14.6, fa=14.6, mouthk=None, hclear=22, k=1.04, eyes=None, trailc=((150, 110, 40), (226, 186, 92), (255, 246, 206)),
    c=dict(skin=LINEN, sack=LINEN, straw=STRAW, hat=HAY, band='#7a2a24', top=CHECK, check=('#2a0a0e', '#4a1216', '#6c1c20', '#8c3430', '#aa584c'), pants=DENIM, patch=('#6a5a2a', '#94803e', '#c0a85a', '#d8c480', '#eee0ac'), brass='#d8a43c', boot=('#1e1410', '#36261c', '#52392a', '#6e503c', '#8e6e54'), sole='#120c0a', rope=('#4a3a22', '#705a36', '#9a8052', '#bca476', '#dac8a0'), btn='#17141c'))
def rest_f(): return dict(fn=(-5, 0, -8), ff=(6, 0, 8), hn=(9, 43, -33), hf=(17, 47, 31), lean=5, twist=2, py=-1.2, nod=-5, nochest=1, noclear=1)
def strawhand(b, w, d, out):
    s, m = b.s, b.m; R = frame_from(d, out); s.group(.4); s.cone(m('straw'), w - d * 1.0, w + d * 4.0, 3.2, 3.6)
    for k in range(9): t = k * 2.4; r = (.25 + .75 * (k / 8)); e = norm(d + (R[:, 1] * math.cos(t) + R[:, 2] * math.sin(t)) * .62 * r - UP * .10); s.group(.15); s.cone(m('straw'), w + d * 2.2, w + d * 2.0 + e * (10.5 + (k % 3) * 2.2), 1.7, .45)
    s.group(); s.ring(m('rope'), w + d * .4, d, 3.6, 1.1); return w + d * 4
def farmhead(b):
    """a flour sack for a face: one button, one hole with a cold light in it, a mouth that has been sewn shut. A farmer's straw hat"""
    s, m, hl, tl, HR = b.s, b.m, b.hl, b.tl, b.HR; lag, sw = b.g('lag'), b.g('sway'); s.group(5); s.ell(m('sack'), hl(-.2, .6, 0), (13.6, 14.6, 13.4), HR); s.cone(m('sack'), hl(2.4, -6, 0), hl(3.0, -13, 0), 11.4, 7.6); b.face_groups.append(s.g); hg = s.g; hc = b.hc
    s.tex.append(((hg,), lambda P, N: (lambda q: np.where(np.abs(q[:, 2] + 8.6 + .1 * q[:, 1]) < .45, -1, np.where((np.abs(q[:, 1] + 3.0) < 3.2) & (np.abs(q[:, 2] - 8.8) < 3.0) & (q[:, 0] > 2), m('patch'), np.where(q[:, 1] < -12.4, m('rope'), 0))))((P - hc) @ HR)))
    s.group(); s.ring(m('rope'), hl(1.4, -12.8, 0), norm(HR @ V(.1, 1, 0)), 8.8, 1.9)
    for k in range(8): a = k * .8 - 2.8; s.group(.3); s.cone(m('straw'), hl(1 + 6.6 * math.cos(a), -13.4, 7.4 * math.sin(a)), hl(1.6 + 13.4 * math.cos(a), -18.4 - (k % 3) * 1.8, 13 * math.sin(a)), 1.4, .4)
    for k, z in enumerate((-11, -8, 9, 12)): s.group(.3); s.cone(m('straw'), hl(-1 - k, 7, z), hl(1 - k * 2, -1 - (k % 2) * 3, z * 1.32), 1.5, .4)      # straw hair
    B = HR @ rz(5); s.group(1.0); R0 = [hl(0, 9.6, 0) + B @ V(25.5 * math.cos(t) * (.90 if k == 2 else 1), -2.6 - 1.7 * math.sin(2 * t + .6) - (1.8 if k in (5, 6) else 0), 23.5 * math.sin(t)) for k, t in enumerate(np.linspace(0, T_, 15)[:-1])]; c0 = hl(-.6, 10.6, 0)      # a wide brim, gone soft and frayed
    for k in range(14):
        A, C = R0[k], R0[(k + 1) % 14]; s.tri(m('hat'), c0, A, C, 1.3)
        if k % 2: e = (A + C) / 2; o = norm(e - c0); s.cone(m('hat'), e, e + o * 3.6 - UP * 1.0, 1.0, .3)
    bg = s.g; s.group(1.6); s.cone(m('hat'), hl(-1, 9.6, 0), hl(-3.0 - lag * .1, 21.5, 0), 14.0, 9.6); s.ell(m('hat'), hl(-3.0 - lag * .1, 21.5, 0), (9.8, 3.4, 9.4), B); cg = s.g
    s.tex.append(((bg, cg), lambda P, N: (lambda q: np.where(np.mod(np.hypot(q[:, 0], q[:, 2]) + .0 * q[:, 1], 5.0) < .8, -1, np.where(np.mod(q[:, 1] * 1.0 + 30, 4.2) < .7, -1, 0)))((P - hc) @ HR)))
    s.group(); s.ell(m('band'), hl(-1.3, 12.8, 0), (14.4, 2.2, 14.2), B); q = hl(-9, 17, -8.4); s.group(.3); [s.cone(m('straw'), q, q + HR @ V(-2 + k * 2, 5.4 - abs(k - 1), -4), 1.1, .3) for k in range(3)]      # a hole in the crown
    def f(z):
        K_ = b.k * z.R; mo = max(0, b.g('mouth')); H = [hg]; D = (30, 24, 26); alive = not b.g('lie')
        x, y = z.fr(b.surf(-26, -4)); z.oval(x, y, 3.7 * K_, 3.7 * K_, D, H); z.oval(x, y, 2.9 * K_, 2.9 * K_, (64, 56, 72), H); [z.stroke([(x - 1.5 * K_ * a, y - 1.5 * K_), (x + 1.5 * K_ * a, y + 1.5 * K_)], .8 * K_, (206, 190, 150), H) for a in (-1, 1)]      # the button
        x, y = z.fr(b.surf(22, -4)); z.oval(x, y, 3.5 * K_, 4.2 * K_, D, H)
        for r, c in ((2.7, (74, 160, 60)), (1.9, (150, 240, 96)), (.95, (238, 255, 206))): z.oval(x, y + .2 * K_, r * K_, r * 1.15 * K_, c, H)
        P = [z.fr(hl(12.2 - abs(v) * .24, -8.2 + abs(v) * .22 - (.8 if v > 0 else 0), v)) for v in (-8, -5.4, -2.7, 0, 2.7, 5.4, 8)]; z.stroke(P, (1.1 + 2.6 * mo) * K_, D, H); [z.stroke([(p[0] - .4 * K_, p[1] - (2.0 + 1.2 * mo) * K_), (p[0] + .4 * K_, p[1] + (2.0 + 1.2 * mo) * K_)], .85 * K_, (120, 84, 48), H) for p in P]
    s.hd.append(f)
def farmgear(b):
    """denim dungarees with both straps and a patch, over a red checked shirt; straw coming out wherever there is a gap"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; c0 = tl(0, 0, 0); tg = b.body_g
    plaid = lambda u, v: np.where((np.mod(u + 60, 6.0) < 2.0) | (np.mod(v + 60, 6.0) < 2.0), m('check'), 0)
    s.tex.append(((tg,), lambda P, N: (lambda q: plaid(q[:, 1], q[:, 2]))((P - c0) @ T))); 
    import outfits
    def arm(sd):
        def f(P, N): a, el, h, d = b.arm[sd]; u = (P - el) @ d; r = P - el - u[:, None] * d; return plaid(u, r[:, 1] * 1.0 + 1)
        return f
    for sd in (-1, 1): s.tex.append((outfits.Lazy(lambda sd=sd: outfits.arm_groups(b, sd, False)), arm(sd)))
    s.group(2.0); s.ell(m('pants'), tl(.8, 4.6, 0), (8.6, 6.2, 9.8), T); s.ell(m('pants'), p + H @ V(0, -1, 0), (8.0, 6.2, 9.6), H); g1 = s.g
    s.tex.append(((g1,), lambda P, N: (lambda q: np.where((np.abs(q[:, 1] - 1.6) < 3.0) & (np.abs(q[:, 2] - 2.6) < 3.0) & (q[:, 0] > 0), m('patch'), 0))((P - c0) @ T)))
    s.group(.8); q = lambda y, z, x=0: tl(8.4 + x + (17 - y) * .06, y, z); s.quad(m('pants'), q(16.0, -5.2), q(16.0, 5.2), q(4.6, 6.4, .6), q(4.6, -6.4, .6), 1.4); s.group(); s.quad(m('pants'), q(12.8, -2.8, 1.5), q(12.8, 2.8, 1.5), q(8.4, 2.6, 1.9), q(8.4, -2.6, 1.9), .7)
    for z in (-1, 1): s.group(.4); s.chain(m('pants'), [tl(9.2, 15.6, z * 4.6), tl(7.4, 21.8, z * 6.4), tl(-1, 24.0, z * 6.4), tl(-8, 15, z * 3)], [1.8] * 4); s.group(); s.ell(m('brass'), tl(10.4, 15.2, z * 4.5), (.9, 1.4, 1.4), T)
    for sd in (-1, 1):
        hip, kn, an, F = b.leg[sd]; d = norm(an - kn); s.group(.3); o = kn + (an - kn) * .50; e1 = norm(np.cross(d, V(.2, 0, 1))); e2 = np.cross(d, e1); [s.cone(m('straw'), o, o + d * 4.6 + (e1 * math.cos(a) + e2 * math.sin(a)) * 6.0, 2.2, .4) for a in np.arange(6) * 1.05 + sd]
        s.group(); s.ell(m('patch'), kn + V(4.4, 0, sd * .5), (2.0, 3.2, 3.2)) if sd < 0 else None
    s.group(.3); [s.cone(m('straw'), tl(3, 9, z * 9), tl(6, 6 - k, z * 13.5), 1.3, .3) for k, z in enumerate((-1, 1))]
SWAT = (3, [      # both arms swung up behind him like a gate, then thrown round flat, straw first
    dict(th=1, fn=(-6, 0, -8), ff=(5, 0, 8), px=-1, py=-2, lean=-2, twist=-20, hf=(2, 60, 32), hn=(22, 58, -26), lag=1, angry=1, mouth=.2, nod=-4),
    dict(th=1, fn=(-7, 0, -8), ff=(5, 0, 8), px=-4, py=-2, lean=-9, twist=-42, hip=-10, hf=(-20, 68, 26), hn=(26, 62, -20), lag=-2, angry=1, mouth=.5, nod=-4),
    dict(th=1, fn=(-8, 0, -8), ff=(7, 5, 8, 10), px=-5, py=-2, lean=-12, twist=-50, hip=-12, hf=(-24, 70, 24), hn=(28, 62, -18), lag=-3, angry=1, mouth=.8, nod=-4),
    dict(fn=(-14, 0, -8, -20), ff=(20, 0, 8), px=11, py=-8, lean=20, twist=34, hip=12, hf=(44, 50, 10), hn=(-16, 52, -28), th=1, lag=11, angry=1, mouth=1, nod=-6, hx=2),
    dict(fn=(-14, 0, -8, -22), ff=(21, 0, 8), px=13, py=-10, lean=26, twist=52, hip=16, hf=(38, 34, -8), hn=(-20, 50, -26), th=1, lag=10, angry=1, mouth=.7, nod=-6, hx=2),
    dict(th=1, fn=(-8, 0, -8), ff=(12, 0, 8), px=6, py=-5, lean=14, twist=22, hf=(26, 44, 20), hn=(0, 44, -32), lag=3, mouth=.3, nod=-4)])
