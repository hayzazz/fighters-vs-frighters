"""Blender side of the remade bosses: the parts that several of them are made of (cloth, hands, wings, chains, heads). The models are in bosses3d.py, the space and the bones in alienkit.py."""
import math, random
import numpy as np
from aliens3d import *          # everything of alienkit, claws(), foot(), cut()
import alienkit as K
from icons3d import sm, star, rrect, crescent

def cloth(m, rings, a0=0, a1=360, folds=7, amp=.08, rag=0, seed=1, th=1.1, lining=None, n=84, per=6):
    """a skirt, a coat or a cape: rings = (x, y, z, half depth, half width) from top to bottom. Angle 0 = in front, 90 = the near side, 180 = behind; a0..a1 is the part that is there. rag = how torn the hem is"""
    R = np.array(rings, float); k = len(R); Q = []
    for i in range(k - 1):
        a, b, c, d = R[max(0, i - 1)], R[i], R[i + 1], R[min(k - 1, i + 2)]
        for t in (j / per for j in range(per)): Q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    Q.append(R[-1]); q = len(Q); full = a1 - a0 >= 360; N = n if full else n + 1; rnd = random.Random(seed); teeth = [rnd.uniform(0, 1) for _ in range(200)]; outer, inner = [], []
    for i, (x, y, z, rx, rz) in enumerate(Q):
        t = i / (q - 1)
        for j in range(N):
            a = a0 + (a1 - a0) * j / n; f = 1 + amp * (.25 + .75 * t) * math.sin(math.radians(a) * folds + seed + .7 * math.sin(math.radians(a) * 3 + seed)); u = j / n * 26; w = teeth[int(u) % 200]; tri = 1 - abs((u % 1) * 2 - 1); dy = rag * t ** 5 * (w * .6 + tri * (.3 + .7 * teeth[(int(u) + 60) % 200]))
            outer.append((x + rx * f * cos(a), y + dy, z + rz * f * sin(a))); g = 1 - th / max(rx, rz, 1); inner.append((x + rx * f * g * cos(a), y + dy, z + rz * f * g * sin(a)))
    L = len(outer); F = []; idx = lambda i, j: i * N + (j % N)
    for off in (0, L): F += [(off + idx(i, j), off + idx(i, j + 1), off + idx(i + 1, j + 1), off + idx(i + 1, j)) for i in range(q - 1) for j in range(n)]
    half = len(F) // 2
    F += [(idx(i, j), idx(i, j + 1), L + idx(i, j + 1), L + idx(i, j)) for i in (0, q - 1) for j in range(n)]
    if not full: F += [(idx(i, j), idx(i + 1, j), L + idx(i + 1, j), L + idx(i, j)) for j in (0, n) for i in range(q - 1)]
    o = I.mesh(m, outer + inner, F)
    if lining and not K.DRY[0]: o.data.materials.append(I.material(lining)); mi = np.zeros(len(F), np.int32); mi[half:2 * half] = 1; o.data.polygons.foreach_set('material_index', mi)
    return o

def handup(d, sd):
    """where the back of a loose hand looks: outwards and a little up, the thumb in front; the higher the hand is raised the more it turns its palm forwards"""
    return V(-.1 - 1.6 * max(0, d.y), .6, .9 * sd)
def paw(r, sd, m, L=10, w=2.8, rad=1.6, palm=4.2, grip=.35, nail=None, nl=4, n=4, up=None, spread=1.0):
    """a hand like a real one: a flat palm, knuckles in a bow, fingers of four lengths with three joints, the thumb on the inner side; it lies across the fingers when the hand is a fist. grip 0 = stretched out, 1 = a fist. nail = the colour of its claws.
    -> its frame: x = along the forearm, y = the back of the hand"""
    s_, e_, w_ = r.arm[sd]; hd = getattr(r, 'press', {}).get(sd); d_ = hd[0] if hd else (w_ - e_).normalized(); up = hd[1] if hd else up if up is not None else r.p.get('un' if sd > 0 else 'uf'); F = frame(d_, V(*up) if up is not None else handup(d_, sd), w_); g = max(0, min(1, grip)); z = -sd; W = w * (n - 1) / 2; pl = palm * 1.5; f = []
    for k in range(n):      # 0 = the forefinger
        u = k / max(1, n - 1); l = L * (.93, 1, .95, .78)[min(3, round(u * 3))]; c = (.5 - u) * 2; q = V(pl + palm * (.12 - .22 * (u - .38) ** 2 * 3), palm * .05, c * W * z); az = c * 13 * spread * (1 - g) * z; P = [q]; an = 4
        for ln, bend in ((.45, 6 + 74 * g), (.31, 12 + 84 * g), (.24, 8 + 46 * g)): an -= bend; P.append(P[-1] + V(cos(an) * cos(az), sin(an), cos(an) * sin(az)) * l * ln)
        f.append(P)
    B = V(palm * .3, -palm * .2, palm * .5 * z); e = W + rad
    O = [B, V(palm * .95, -palm * .42, (e * .98) * z)]; O.append(O[1] + V(.74, -.30, .60 * z) * L * .36); O.append(O[2] + V(.90, -.34, .22 * z) * L * .30)
    C = [B, V(palm * 1.0, -palm * .62, (e * .86) * z), V(pl + L * .10, -L * .44 - rad * .5, (W * .95) * z), V(pl + L * .17, -L * .47 - rad * 1.1, (W * .05) * z)]; t_ = max(0, (g - .25) / .75); T = [o.lerp(c, t_) for o, c in zip(O, C)]
    r.fing[sd] = f + [T]; r.tip['n' if sd > 0 else 'f'] = (F @ V(palm * 1.5 + L * .9 + (nl if nail else 0), -L * .2, 0), F @ V(-L * 1.1, 0, 0))
    with at(F):
        def f_():
            tube(m, [(-palm * .5, 0, 0), (palm * .35, 0, 0)], [palm * .56, palm * .6]); [tube(m, [(palm * .15, 0, P[0].z * .55), P[0]], [palm * .5, rad * 1.22]) for P in f]; tube(m, [T[0], T[0].lerp(T[1], .6)], [rad * 1.3, rad * 1.35])
        flesh(m, f_, vox=max(.6, rad * .24), smooth=3)
        for P in f: tube(m, P, [rad * 1.12, rad * 1.1, rad, rad * .84], n=12)
        tube(m, T, [rad * 1.25, rad * 1.25, rad * 1.18, rad * .9], n=12)
        if nail: [spike(nail, P[-1] - (P[-1] - P[-2]).normalized() * .6, (P[-1] - P[-2]).normalized() + V(0, -.15, 0), nl, rad * .95, bow=(0, -nl * .25, 0)) for P in f + [T]]
    return F
def grasp(r, sd, W, palm=4.2):
    """a fist round a shaft that points along W: -> the back of the hand for paw(), the frame of the shaft (x = W, the hand at 0)"""
    s, e, w = r.arm[sd]; f = (w - e).normalized(); W = W.normalized(); up = W.cross(f)
    if up.length < .2: up = V(0, 1, .3 * sd)
    if up.dot(V(0, 1, .3 * sd)) < 0: up = -up
    F = frame(f, up, w); return up, frame(W, V(0, 1, 0) if abs(W.y) < .9 else V(-1, 0, 0), F @ V(palm * 1.65, -palm * .55, 0))
def arm(m, r, sd, R=(7, 6, 4.6, 5.4, 3.4), vox=.85):
    s, e, w = r.arm[sd]; o = (e - s.lerp(w, .5)).normalized()
    return flesh(m, lambda: (tube(m, [s, s.lerp(e, .45), e, e.lerp(w, .35), w], list(R)), ball(m, s.lerp(e, .5) - o * R[1] * .35, R[1] * .95)), vox=vox, smooth=3)
def leg(m, r, sd, R=(9, 8, 6, 6.4, 4.4), vox=.95):
    h, k, an, _ = r.leg[sd]; return flesh(m, lambda: (tube(m, [h, h.lerp(k, .45) + V(.8, 0, 0), k, k.lerp(an, .38) + V(-1.3, 0, 0), an], list(R)), ball(m, k + V(1, 0, 0), R[2] * .95)), vox=vox, smooth=3)
def shoe(m, r, sd, L=15, w=5.5, h=5, sole=None, shaft=0, cuff=None, toe=0):
    """a boot; toe = how far its tip curls up"""
    h_, k, an, tl = r.leg[sd]
    with at(TR(an) @ RY(-6 * sd) @ RZ(tl)):
        flesh(m, lambda: (tube(m, [(-3, 0, 0), (1, -.4, 0), (L * .5, -1, 0), (L * .8, -1.2 + toe * .5, 0), (L, -1 + toe, 0)], [h * .95, h, h * .8, h * .72, h * (.55 if toe < 3 else .25)]), ball(m, (L * .55, -1.6, 0), (L * .42, h * .6, w))), vox=.8, smooth=3)
        if sole: box(sole, (L * .34, -h * .78, 0), (L * .62, 1.1, w * .95), bev=.9)
    if shaft:
        d = (k - an).normalized(); tube(m, [an, an + d * shaft * .5, an + d * shaft], [h * .95, h * 1.05, h * 1.22], n=24)
        if cuff: tube(cuff, [an + d * (shaft - 1.5), an + d * (shaft + 1.5)], h * 1.34, n=24)
def bulk(m, r, sw, d, up=22, belly=0, waist=.72, vox=1.05):
    """a strong naked upper body: sw = half its width, d = half its depth"""
    def f():
        with at(r.pel): ball(m, (0, 1, 0), (d * .85, d * .75, sw * .6))
        with at(r.T): ball(m, (belly * .4, up * .45, 0), (d * .8 + belly * .6, up * .62, sw * .86 * waist + belly * .3))
        with at(r.C):
            ball(m, (0, up * .3, 0), (d * .95, up * .72, sw * .8)); tube(m, [(-2, up * .72, -sw * .88), (-2, up * .95, 0), (-2, up * .72, sw * .88)], [sw * .24, sw * .3, sw * .24])
            [ball(m, (d * .5, up * .38, z * sw * .36), (d * .58, up * .36, sw * .40)) for z in (-1, 1)]
    return flesh(m, f, vox=vox, smooth=4)
def hold(r, sd, A, W, xs, l1, l2, palm, poles):
    """puts a hand on a shaft that cannot move (it starts at A and runs along W): the place out of xs and the elbow out of poles that bend the wrist least"""
    s = r.arm[sd][0]; W = W.normalized(); best = None
    for x in xs:
        for po in poles:
            T = A + W * x; w = T.copy()
            for _ in range(30):
                e, w1 = K.ik(s, w, l1, l2, V(*po)); f0 = (w1 - e).normalized(); f = (f0 - W * f0.dot(W)).normalized(); n = W.cross(f) * sd; w = w.lerp(T - (f * 1.4 + n * .56) * palm, .5)
            off = (w1 + (f * 1.4 + n * .56) * palm - T).length; c = abs(math.degrees(math.asin(max(-1, min(1, f0.dot(W)))))) + 40 * off
            if best is None or c < best[0]: best = (c, x, off, e, w1)
    if best[2] > 1: print('WRIST does not reach', sd, round(best[2], 1))
    r.arm[sd] = (s, best[3], best[4])
def fist(r, sd, m, W, palm=4.2, nail=None, name='', fixed=0):
    """a hand closed round a shaft the way a real one does it: the shaft lies across the palm, four fingers go round it from one side and the thumb from the other, towards the end W points to.
    -> the frame of the shaft (x = W, its edge at -y, the hand at 0)"""
    s, e, w = r.arm[sd]; f0 = (w - e).normalized(); W = W.normalized(); f = f0 - W * f0.dot(W); lim = .69      # a wrist bends 44 degrees at most: a weapon turns with the hand
    if abs(f0.dot(W)) > lim and not fixed: W = f0 * math.copysign(lim, f0.dot(W)) + (W - f0 * f0.dot(W)).normalized() * math.sqrt(1 - lim * lim); f = f0 - W * f0.dot(W)
    f = f.normalized(); n = W.cross(f) * sd; p = palm; bend = 90 - math.degrees(math.acos(max(-1, min(1, f0.dot(W)))))
    if abs(bend) > 45: print('WRIST', name, sd, round(bend))
    P = lambda a, b, c: w + (f * a + n * b + W * c) * p
    def f_():
        tube(m, [w - f0 * p * .9, w, P(.55, 0, 0)], [p * .62, p * .6, p * .7])
        for c in (-.55, 0, .55): tube(m, [P(.1, -.02, c * .8), P(.8, -.06, c), P(1.5, -.06, c)], [p * .46, p * .46, p * .42])
    flesh(m, f_, vox=max(.6, p * .14), smooth=3); T = []
    for k in range(4):
        c = (1.5 - k) * .5; s_ = (.95, 1, .97, .86)[k]; Q = [P(1.42, -.08, c), P(1.42 + .78 * s_, .22, c), P(1.36 + .76 * s_, 1.0, c), P(1.42, 1.28 + .12 * s_, c), P(.98, 1.12, c)]; tube(m, Q, [p * .30, p * .29, p * .275, p * .26, p * .22], n=12)
        if nail: spike(nail, Q[-1], (Q[-1] - Q[-2]).normalized() * 1, p * .55, p * .17)
    tube(m, [P(.35, .15, .62), P(.72, .78, 1.02), P(1.22, 1.38, 1.0), P(1.68, 1.58, .66)], [p * .36, p * .34, p * .30, p * .25], n=12)
    return frame(W, V(-W.y, W.x, 0), P(1.4, .56, 0))
def chain(m, pts, R=2.6, r=.8):
    p = [V(*q) for q in pts]; P = []; step_ = R * 2.1; acc = 0
    for i in range(len(p) - 1):
        a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        for t in (j / 40 for j in range(40)): P.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    with whole():
        k = 0
        for a, b in zip(P, P[1:]):
            acc += (b - a).length
            if acc >= step_:
                acc = 0; k += 1; F = frame(b - a, V(.3, .5, .8), b)
                with at(F @ RX(90 * (k % 2))): torus(m, (0, 0, 0), R, r, sx=1.35)
def wing(mem, bone, s=1.0, W=(-26, 46), tips=((-74, 66), (-88, 22), (-70, -16), (-34, -30)), root=(-3, -24), r=2.2, h=.7, claw=None):
    """a bat wing in the plane x, y; (0, 0) = where it grows out of the back"""
    W = np.array(W, float) * s; T = [np.array(t, float) * s for t in tips]; E = np.array(root, float) * s; poly = [(0, 0), tuple(W * .5 + np.array((3, 2)) * s), tuple(W)]
    for a, b in zip(T, T[1:] + [E]):
        poly.append(tuple(a)); [poly.append(tuple((a + (b - a) * t) * (1 - .30 * math.sin(math.pi * t)) + (W * .6) * .30 * math.sin(math.pi * t))) for t in (.2, .35, .5, .65, .8)]
    poly.append(tuple(E)); plate(mem, poly, h, cell=.6)
    with whole():
        tube(bone, [(0, 0, 0), (*(W * .5 + np.array((3, 2)) * s), 0), (*W, 0)], [r * 1.5, r * 1.25, r * 1.2])
        for t in T: m_ = (W + t) / 2; o = np.array((-(t - W)[1], (t - W)[0])) * -.07; tube(bone, [(*W, 0), (*(m_ + o), 0), (*t, 0)], [r, r * .8, r * .35])
    spike(claw or bone, (*W, 0), (.3, 1, 0), 9 * s, r * 1.1, bow=(3 * s, 0, 0))
def head(m, dark, jaw=0, sk=(12, 11.5, 10.5), face=(8.5, 10, 8.5), chin=(6.4, 4.4, 6), cheek=2.6, brow=2, nose=1.5, hook=0, ear=1, gaunt=0, sock=3.1, wide=4.3, vox=.8, more=None):
    """a human head, (0, 0, 0) = between the ears, looking along x. gaunt = hollow cheeks"""
    def f():
        ball(m, (-2, 7, 0), sk); ball(m, (3, -1, 0), face); ball(m, (4.6, -9 - 2 * jaw, 0), chin)
        for z in (-1, 1):
            ball(m, (8, -.6, 5.4 * z), (cheek, cheek * .8, cheek)); tube(m, [(11.2, 5.0, 1.4 * z), (10.6, 6.0, wide * z), (6.2, 5.6, 8.2 * z)], [brow * .8, brow, brow * .7])
            if ear: ball(m, (-1, .5, 9.6 * z), (2.6 * ear, 3.6 * ear, 1.6))
        if nose: tube(m, [(10.8, 4, 0), (13.2 + hook * .6, 0, 0), (14 + hook, -2.8 - hook * .4, 0), (11.4, -3.6, 0)], [nose * .8, nose, nose * 1.15, nose])
        if more: more()
    h = flesh(m, f, vox=vox, smooth=3)
    paint(h, 'socket', lambda x, y, z: (np.hypot((y - 1.9) / (sock * .95), (np.abs(z) - wide) / sock) < 1) & (x > 4))
    if gaunt: paint(h, dark, lambda x, y, z: (np.hypot((y + 5.5 + .5 * (x - 5)) / (2.2 * gaunt), (x - 5.5) / 3.6) < 1) & (np.abs(z) > 4.6))
    return h
def eyes(m='red*', x=10.3, y=1.9, z=4.3, r=(1.6, 1.9, 2.9), slant=16, core=None, lid=None):
    for s in (-1, 1):
        with at(TR(x, y, z * s) @ RY(-22 * s) @ RX(-slant * s)):
            ball(m, (0, 0, 0), r)
            if core: ball(core, (r[0] * .75, 0, 0), (r[0] * .5, r[1] * .6, r[1] * .6))
            if lid: tube(lid, [(1.0, r[1] * .9, -r[2] * 1.5 * s), (1.6, r[1] * 1.15, 0), (.4, r[1] * 1.3, r[2] * 1.5 * s)], [.95, 1.1, .6])
def teeth(x, y, w=5, o=2, n=7, L=2.2, r=1.0, fang=None, m='tooth', bg='mouth', gum=None, bend=3.0, lower=True):
    """an open mouth at the front of a head: w = half its width, o = half its height"""
    with at(TR(x, y, 0)):
        ball(bg, (-1.4, 0, 0), (2.4, o + .5, w))
        for q in range(n):
            t = (q / (n - 1) * 2 - 1) * .86; z = t * w; e = (1 - t * t) ** .5; X = .9 - bend * abs(t) ** 2.2; big = fang if fang and abs(abs(t) - .5) < .9 / n else 1
            spike(m, (X, o * e + .3, z), (.1, -1, 0), L * big, r, n=3)
            if lower: spike(m, (X, -o * e - .3, z), (.1, 1, 0), L * .8, r * .9, n=3)
        if gum: [tube(gum, [(.7 - bend * abs(t) ** 2.2, s * (o * (1 - t * t) ** .5 + .6), t * w) for t in (-.98, -.6, 0, .6, .98)], .8) for s in (-1, 1)]
def rock(m, c, s, seed=0, rot=0):
    """a broken stone"""
    rnd = random.Random(seed); o = ridge(m, [(s * rnd.uniform(.7, 1.1) * cos(a), s * rnd.uniform(.7, 1.1) * sin(a)) for a in range(0, 360, 60)], s * .6, s * .5)
    if not K.DRY[0]: o.matrix_world = STACK[-1] @ TR(*c) @ RZ(rot) @ RY(rnd.uniform(-50, 50))
def lump(m, rnd, c, R, n, s, f=None):
    """small balls on a ball"""
    for _ in range(n): a, b = rnd.uniform(0, math.tau), rnd.uniform(-1, 1); q = (1 - b * b) ** .5; p = (c[0] + R[0] * q * math.cos(a), c[1] + R[1] * b, c[2] + R[2] * q * math.sin(a)); (f(p) if f else ball(m, p, s * rnd.uniform(.7, 1.3)))
