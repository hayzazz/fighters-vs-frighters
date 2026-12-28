"""3D models for the mad scientist's laboratory and the dead Japanese village (v64). Same rules as props3d.py: X along the street, Y up, Z away from the camera."""
from props4 import *

import os, json
from PIL import ImageDraw
ARTD = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'art')
LIQ = dict(g='#5ad860', p='#b45ae0', o='#f09038', c='#48c8dc', r='#e0485a', y='#e8d84a', b='#5a80e8')
LAB = dict(wood='#6e4e3a', wood2='#54392c', iron='#5c6474', iron2='#444a58', brass='#b88a3c', stone='#5a6468', dark='#12151a', paper='#cfc4a2', paper2='#b0a27e', glass='#9cc4c8', cork='#a07a4c', slate='#2c3c3a', chalk=dict(c='#a8b8b0', flat=True), bone='#c8bea0', cloth='#8a9088', red='#a03a34', rub='#2c2a34')
UP3 = V(0, 1, 0)
def cyl(s, m, x, y0, y1, z, r, r2=None):
    """a cylinder with flat ends (the renderer's cones are round at both)"""
    r2 = r if r2 is None else r2; R_ = max(r, r2) + 8; s.cone(m, V(x, y0, z), V(x, y1, z), r, r2); s.box(m, V(x, y0 - R_, z), (R_, R_, R_), op=1); s.box(m, V(x, y1 + R_, z), (R_, R_, R_), op=1)
BOOKS = ('#7a3434', '#34506e', '#3e6048', '#6e5a34', '#5a3a64', '#8a6a3c', '#44464e', '#7a4a34')
def lm(**k): return Mats(**LAB, **{'l_' + q: dict(c=c, flat=False) for q, c in LIQ.items()}, **{'bk%d' % i: c for i, c in enumerate(BOOKS)}, **k)

# ---------------------------------------------------------------- glass things. (x, y, z) = the middle of the foot
def flask(s, m, x, y, z, k=1.0, c='g'): s.group(.8 * k); s.cone(m('l_' + c), V(x, y + .4, z), V(x, y + 6 * k, z), 5.6 * k, 3.4 * k); s.group(); s.cone(m('glass'), V(x, y + 6 * k, z), V(x, y + 13 * k, z), 2.6 * k, 1.5 * k); s.group(); s.cone(m('glass'), V(x, y + 13 * k, z), V(x, y + 14.2 * k, z), 2.4 * k)
def globe(s, m, x, y, z, k=1.0, c='p'): s.group(); s.ell(m('l_' + c), V(x, y + 5.6 * k, z), (5.8 * k,) * 3); s.group(); s.cone(m('glass'), V(x, y + 10.4 * k, z), V(x, y + 17 * k, z), 1.8 * k, 1.5 * k); s.group(); s.cone(m('cork'), V(x, y + 17 * k, z), V(x, y + 19 * k, z), 1.9 * k)
def beaker(s, m, x, y, z, k=1.0, c='c'): s.group(); s.cone(m('l_' + c), V(x, y + 1, z), V(x, y + 7 * k, z), 4.4 * k); s.group(); s.cone(m('glass'), V(x, y + 7 * k, z), V(x, y + 11 * k, z), 4.4 * k, 4.8 * k)
def tubes(s, m, x, y, z, n=5, cs='gpocr'):
    for q in (1.5, 9): s.group(); box(s, m('wood'), x - 2, y + q, z - 2.6, x + n * 5, y + q + 1.6, z + 2.6, .3)
    for i in range(n): X = x + 1.5 + i * 5; s.group(); s.cone(m('l_' + cs[i % len(cs)]), V(X, y + 1.8, z - 2.6), V(X, y + 9, z - 2.6), 1.6); s.group(); s.cone(m('glass'), V(X, y + 9, z - 2.6), V(X, y + 14, z - 2.6), 1.6)
def jar(s, m, x, y, z, k=1.0, c='y', what=0):
    """something pale is floating in it"""
    s.group(1.2); s.cone(m('l_' + c), V(x, y + 1.4, z), V(x, y + 11 * k, z), 6 * k); s.group(); s.cone(m('iron'), V(x, y + 12.4 * k, z), V(x, y + 14.4 * k, z), 5.4 * k); Z = z - 6 * k; s.group(.9)
    if what == 0: s.ell(m('bone'), V(x, y + 7 * k, Z), (3.0 * k, 3.4 * k, 1.4)); s.group(); s.ell(m('dark'), V(x - .4 * k, y + 7.4 * k, Z - 1.5), (1.2 * k, 1.4 * k, .6))      # an eye
    elif what == 1: s.ell(m('red'), V(x, y + 7.4 * k, Z), (3.6 * k, 2.8 * k, 1.4)); [s.chain(m('red'), [V(x + q * 1.6 * k, y + 6 * k, Z), V(x + q * 2.6 * k, y + 3.6 * k, Z), V(x + q * 2.0 * k, y + 1.8 * k, Z)], [.9, .7, .4]) for q in (-1, 0, 1)]      # a thing with legs
    elif what == 2: s.ell(m('bone'), V(x, y + 8 * k, Z), (3.8 * k, 2.6 * k, 1.4)); s.ell(m('bone'), V(x + 1.6 * k, y + 5.6 * k, Z), (2.2 * k, 1.8 * k, 1.2)); s.group(); s.chain(m('red'), [V(x - 3 * k, y + 8 * k, Z - 1.4), V(x, y + 9 * k, Z - 1.5), V(x + 3 * k, y + 8 * k, Z - 1.4)], [.5] * 3)      # a brain
    else: s.ell(m('bone'), V(x + .6 * k, y + 8.6 * k, Z), (2.6 * k, 2.4 * k, 1.4)); s.chain(m('bone'), [V(x - .4 * k, y + 7 * k, Z), V(x - 2.4 * k, y + 5 * k, Z), V(x - .6 * k, y + 3 * k, Z)], [1.8 * k, 1.5 * k, .6])      # not yet born
def booktile(s, m, x, y, z, n, rnd, lean=True):
    X = x
    for i in range(n):
        w, h = rnd.uniform(2.2, 4.2), rnd.uniform(11, 17); s.group(); M = m('bk%d' % rnd.randrange(8)); t = rz(-9) if lean and i == n - 1 else np.eye(3); s.box(M, V(X + w / 2, y + h / 2, z), (w / 2 - .1, h / 2, 5), t, .3)
        if w > 2.8: s.group(); s.box(m('brass'), V(X + w / 2, y + h * .72, z - 5.1), (w / 2 - .3, .7, .3), t, .1); s.box(m('brass'), V(X + w / 2, y + h * .24, z - 5.1), (w / 2 - .3, .5, .3), t, .1)
        X += w + .15
    return X
def bookpile(seed=1, n=5):
    rnd = random.Random(seed); s = scene(20, 10); m = lm(); y = 0
    for i in range(n): w, h = rnd.uniform(9, 13), rnd.uniform(2.6, 4.2); s.group(); R = ry(rnd.uniform(-22, 22)); s.box(m('bk%d' % rnd.randrange(8)), V(rnd.uniform(-1.5, 1.5), y + h / 2, 0), (w, h / 2, 7), R, .4); s.group(); s.box(m('paper'), V(.8, y + h / 2, -1), (w - .8, h / 2 - .7, 6.7), R, .2); y += h
    s.group(); s.quad(m('paper'), V(-8, y + .5, -5), V(6, y + .5, -7), V(8, y + .9, 3), V(-6, y + .7, 5), .3); return fin(s, m, 60, 60, 30, 46)
def shelf(seed=1, w=92, h=128, tint_=None):
    """a bookcase that has given up: old books, jars, bottles, a skull"""
    rnd = random.Random(seed); s = scene(0, 5); m = lm(); s.group(); box(s, m('wood2'), -w / 2, 0, 6, w / 2, h, 8, .3); s.group()
    for x in (-w / 2, w / 2 - 4): box(s, m('wood'), x, -2, -7, x + 4, h, 7, .4)
    s.group(); box(s, m('wood'), -w / 2 - 3, h - 2, -9, w / 2 + 3, h + 3, 8, .5); n = 5; st = (h - 4) / n
    for k in range(n):
        y = 2 + k * st; s.group(); box(s, m('wood'), -w / 2 + 2, y - 2, -7, w / 2 - 2, y + .4, 7, .3); X = -w / 2 + 6
        while X < w / 2 - 12:
            q = rnd.random()
            if q < .55: X = booktile(s, m, X, y + .4, 0, rnd.randint(4, 8) if X < w / 2 - 34 else 2, rnd) + 2
            elif q < .74: jar(s, m, X + 6, y + .4, -1, .95, rnd.choice('ygoc'), rnd.randrange(4)); X += 14
            elif q < .86: rnd.choice((globe, flask))(s, m, X + 6, y + .4, -1, .95, rnd.choice('gpocrb')); X += 13
            elif q < .92: s.group(); skull(s, m, (X + 6, y + 6, -1), 5, ry(rnd.uniform(40, 90)), 'dark'); X += 14
            else: s.group(); [s.cone(m('paper'), V(X + 2 + j * 3, y + 2 + (j % 2) * 2, -5), V(X + 3 + j * 3, y + 2 + (j % 2) * 2, 5), 1.7) for j in range(4)]; X += 14
    for k in range(4): x = rnd.uniform(-w / 2 + 8, w / 2 - 8); s.group(); box(s, m('paper'), x - 5, h + 3, -5, x + 5, h + 6 + rnd.random() * 5, 4, .3)
    return s, m, w + 30, h + 40, w // 2 + 15, h + 26
def bench(seed=1, w=118):
    """a table full of glass: things drip from one into the other"""
    rnd = random.Random(seed); s = scene(14, 9); m = lm(); s.group(); box(s, m('wood'), -w / 2, 38, -13, w / 2, 43, 13, .5); s.tex.append(({s.g}, planks(7, seed))); s.group()
    for x in (-w / 2 + 5, w / 2 - 5):
        for z in (-9, 9): box(s, m('wood2'), x - 2.4, -4, z - 2.4, x + 2.4, 38, z + 2.4, .4)
    s.group(); box(s, m('wood2'), -w / 2 + 4, 10, -9, w / 2 - 4, 12.6, 9, .3); jar(s, m, -w / 2 + 16, 12.6, -2, 1.25, 'y', seed % 4); jar(s, m, -w / 2 + 33, 12.6, -2, 1.1, 'g', (seed + 1) % 4); s.group(); box(s, m('wood'), 4, 12.6, -7, 30, 26, 7, .4); s.group(); [box(s, m('paper'), 34, 12.6 + k * 2.4, -5 + k, 48, 14.6 + k * 2.4, 6, .3) for k in range(4)]; y = 43
    if seed % 2:
        globe(s, m, -w / 2 + 14, y + 8, 0, 1.5, 'g'); s.group(); s.ring(m('iron'), V(-w / 2 + 14, y + 8, 0), UP3, 7, .8); [s.cone(m('iron'), V(-w / 2 + 14 + a * 6, y + 8, b * 5), V(-w / 2 + 14 + a * 8, y, b * 6), .8) for a, b in ((-1, -1), (1, -1), (0, 1))]
        s.group(); s.chain(m('glass'), [V(-w / 2 + 14, y + 34, 0), V(-w / 2 + 20, y + 40, 0), V(-w / 2 + 34, y + 36, 0), V(-w / 2 + 42, y + 20, 0), V(-w / 2 + 46, y + 14, 0)], [1.5] * 5); flask(s, m, -w / 2 + 47, y, 0, 1.25, 'c'); tubes(s, m, -w / 2 + 62, y, -2, 5, 'rgpoc'); beaker(s, m, w / 2 - 12, y, 2, 1.2, 'o'); bk = random.Random(9); s.group()
    else:
        tubes(s, m, -w / 2 + 6, y, -2, 6, 'gcpory'); flask(s, m, -w / 2 + 48, y, 1, 1.7, 'p'); beaker(s, m, -w / 2 + 64, y, -3, 1.1, 'g'); globe(s, m, -w / 2 + 78, y, 3, 1.35, 'r'); s.group(1); s.cone(m('iron2'), V(w / 2 - 14, y, 0), V(w / 2 - 14, y + 3, 0), 7); s.chain(m('brass'), [V(w / 2 - 10, y + 3, 2), V(w / 2 - 8, y + 14, 3), V(w / 2 - 14, y + 21, 1)], [1.8] * 3); s.group(); s.cone(m('brass'), V(w / 2 - 12, y + 26, 1), V(w / 2 - 19, y + 9, -2), 2.5, 1.7)      # a microscope
    s.group(); s.quad(m('paper'), V(-6, y + .6, -13), V(8, y + .6, -14), V(9, y - 10, -14.6), V(-4, y - 8, -14.4), .3); return s, m, w + 50, 130, w // 2 + 25, 110
def blackboard():
    s = scene(0, 5); m = lm(); s.group(); box(s, m('wood'), -44, 40, 0, 44, 98, 3, .5); s.group(); box(s, m('slate'), -41, 43, -1, 41, 95, 1, .3); c = m('chalk'); L = lambda *P: (s.group(), s.chain(c, [V(x, y, -1.6) for x, y in P], [.45] * len(P)))
    L((-34, 88), (-22, 88)); L((-34, 83), (-16, 83)); L((-34, 78), (-25, 78)); L((-36, 60), (-30, 72), (-24, 60), (-36, 60)); L((-20, 64), (-8, 64)); L((-10, 67), (-8, 64), (-10, 61)); a = [V(6 + 7 * math.cos(t), 80 + 8 * math.sin(t), -1.6) for t in np.linspace(0, math.tau, 13)]; s.group(); s.chain(c, a, [.45] * 13)      # a man, in chalk, and where to cut
    L((6, 72), (6, 52)); L((6, 68), (-4, 58)); L((6, 68), (16, 58)); L((6, 52), (0, 45)); L((6, 52), (12, 45)); L((20, 66), (28, 70), (36, 70)); L((14, 80), (24, 86), (36, 86)); L((22, 58), (38, 58)); L((22, 53), (34, 53)); s.group(); box(s, m('wood'), -42, 37, -4, 42, 40, 2, .3); return fin(s, m, 110, 110, 55, 100)
def coil(ph=0, h=118):
    """a tower of copper wire with a ball on top; sparks run over it"""
    s = scene(20, 8); m = lm(copper='#b06a3a', zap=dict(c='#d8f4ff', flat=True), zap2=dict(c='#6ab0ff', flat=True)); s.group(); cyl(s, m('iron2'), 0, -3, 14, 0, 20, 15); s.group(); s.cone(m('wood2'), V(0, 14, 0), V(0, h - 22, 0), 7); G = s.g + 1; s.group()
    for y in range(18, int(h) - 26, 5): s.ring(m('copper'), V(0, y, 0), UP3, 9.2 - y * .02, 1.9)
    s.group(); s.cone(m('iron'), V(0, h - 24, 0), V(0, h - 14, 0), 3.4); s.group(); s.ell(m('iron'), V(0, h - 6, 0), (14, 11, 14)); s.group(); s.ring(m('brass'), V(0, h - 6, 0), UP3, 14, 1.6); k = int(ph * 6 + .5); r = random.Random(k * 7 + 1)
    if k in (1, 2, 4):
        for j in range(2):
            a = r.uniform(-.6, 3.6); p = V(math.cos(a) * 13, h - 6 + math.sin(a) * 10, -8); P = [p]
            for q in range(5): p = p + V(math.cos(a) * 7 + r.uniform(-6, 6), math.sin(a) * 6 + r.uniform(-6, 6), 0); P.append(p)
            s.group(); s.chain(m('zap2' if j else 'zap'), P, [1.2, 1.1, 1, .9, .7, .4])
    return s, m
def optable():
    """tilted, with straps. Whoever lay here has got up"""
    s = scene(20, 9); m = lm(); s.group(); box(s, m('iron2'), -16, -4, -9, 16, 2, 9, .5); s.cone(m('iron'), V(0, 0, 0), V(0, 32, 0), 4.6); R = rz(-15); c = V(0, 38, 0); q = lambda x, y, z: c + R @ V(x, y, z); s.group(); s.box(m('iron'), c, (50, 2.6, 14), R, .6); s.group(); s.box(m('cloth'), q(-2, 4, 0), (45, 2, 12), R, 1.2); s.group(); s.box(m('paper'), q(-38, 8, 0), (8, 2.6, 9), R, 1.4)
    for x in (-20, 6, 30): s.group(); s.box(m('red'), q(x, 6.4, 0), (2.4, .8, 13.4), R, .3); s.group(); s.box(m('red'), q(x, 0, -14.6), (2.4, 7 + (x > 0) * 4, .6), R, .3); s.group(); s.box(m('brass'), q(x, 3, -15.4), (3.2, 2, .4), R, .2)
    return fin(s, m, 150, 110, 75, 80)
def panel(ph=0):
    """switches, dials and one very big lever"""
    s = scene(16, 7); m = lm(on=dict(c='#ff5a48', flat=True), on2=dict(c='#7aff78', flat=True), off='#3a2a2c'); s.group(); box(s, m('iron2'), -26, -4, -10, 26, 84, 10, .7); s.group(); box(s, m('iron'), -23, 44, -11.6, 23, 80, -9, .4); k = int(ph * 6 + .5)
    for i, x in enumerate((-14, 0, 14)): s.group(); s.cone(m('paper'), V(x, 68, -12), V(x, 68, -13.4), 5.6); s.group(); a = math.pi * (.25 + .5 * ((math.sin(k * 1.7 + i * 2) + 1) / 2)); s.cone(m('dark'), V(x, 66.6, -14), V(x + 4.4 * math.cos(a), 66.6 + 4.4 * math.sin(a), -14), .6)
    for i in range(7): s.group(); lit = (k + i * 2) % 5 < 2; s.ell(m(('on' if i % 2 else 'on2') if lit else 'off'), V(-18 + i * 6, 53, -12.2), (1.8, 1.8, 1.4))
    s.group(); box(s, m('dark'), -8, 14, -11, 8, 38, -9, .3); s.group(.4); s.cone(m('iron'), V(0, 20, -11), V(6, 36, -19), 1.6); s.group(); s.ell(m('red'), V(6, 37.6, -19.8), (3.2,) * 3); s.group(); s.chain(m('rub'), [V(-20, 8, -11), V(-26, 0, -14), V(-36, -3, -13), V(-52, -3, -12)], [1.8] * 4); return s, m
def tankparts(w, h):
    s = scene(0, 6); m = lm(); r = w / 2; s.group(); cyl(s, m('iron2'), 0, -4, 9, 0, r + 8, r + 7); s.group(); cyl(s, m('iron'), 0, 9, 15, 0, r + 4, r + 2); s.group(); [s.ell(m('brass'), V(math.sin(a) * (r + 7), 4, -math.cos(a) * (r + 7)), (1.7,) * 3) for a in np.linspace(-1.2, 1.2, 6)]
    y = h - 14; s.group(); cyl(s, m('iron'), 0, y, y + 6, 0, r + 3, r + 4); s.group(); s.ell(m('iron2'), V(0, y + 6, 0), (r + 5, 11, r + 5)); s.box(m('iron2'), V(0, y - 14, 0), (r + 9, 20, r + 9), op=1); s.group(); s.cone(m('brass'), V(0, y + 14, 0), V(0, y + 20, 0), 4.6); s.group(); s.chain(m('rub'), [V(r * .5, y + 12, 0), V(r * .5 + 5, y + 26, 2), V(r + 12, y + 30, 6), V(r + 15, y + 90, 8)], [2.6] * 4)
    return rend(s, m, int(w + 60), int(h + 70), int(w / 2 + 30), int(h + 52))
def monster(name, an, fi, scale=1.0, rot=0):
    import sys; sys.path.insert(0, os.path.join(ARTD, "..", "tools")); import sheets
    fo = 'enemies' if os.path.exists(os.path.join(ARTD, 'enemies', name + '.json')) else 'fighters'; c = sheets.load(fo, name)[1][an][fi].convert('RGBA'); c = c.crop(c.getbbox())
    if rot: c = c.rotate(rot, Image.NEAREST, expand=True); c = c.crop(c.getbbox())
    return c.resize((int(c.width * scale), int(c.height * scale)), Image.NEAREST) if scale != 1 else c
def tank(mon, col, w=78, h=168, seed=1, n=6):
    """a glass cylinder of coloured liquid with somebody asleep in it"""
    P = tankparts(w, h); ax, ay = int(w / 2 + 30), int(h + 52); fr = []; rnd = random.Random(seed); B = [(rnd.uniform(-.8, .8), rnd.random(), rnd.choice((1, 2, 2, 3))) for _ in range(15)]; C = np.array(hx(col), float); y0, y1 = ay - h + 13, ay - 12
    for k in range(n):
        A = np.zeros((*P.size[::-1], 4), np.uint8); Y, X = np.mgrid[0:P.height, 0:P.width]; u = (X + .5 - ax) / (w / 2); ins = (np.abs(u) < 1) & (Y >= y0) & (Y < y1); sh = np.select([np.abs(u) > .90, np.abs(u) > .70, np.abs(u) > .42], [.30, .42, .52], .62) * (1 - .14 * np.floor((Y - y0) / max(1, y1 - y0) * 4) / 4); A[ins, :3] = np.clip(C[None] * sh[ins][:, None] + 6, 0, 255); A[ins, 3] = 255; surf = ins & (Y < y0 + 9); A[surf, :3] = (C * .20 + 14).astype(np.uint8); A[ins & (Y == y0 + 9), :3] = np.clip(C * 1.05, 0, 255).astype(np.uint8); im = Image.fromarray(A, 'RGBA')
        q = tint(mon, hexc(tuple(C * .52)), .52); by = round(2 * math.sin(k / n * math.tau)); L_ = Image.new('RGBA', im.size); L_.paste(q, (ax - q.width // 2, (y0 + y1) // 2 - q.height // 2 + 4 + by), q); a = np.array(L_); a[~ins] = 0; im.alpha_composite(Image.fromarray(a, 'RGBA')); d = ImageDraw.Draw(im)
        for bx, p, r in B: yy = y1 - 2 - ((p + k / n * (1 if r > 1 else 2)) % 1) * (y1 - y0 - 14); xx = ax + bx * (w / 2 - 6); d.rectangle((xx, yy, xx + r, yy + r), fill=hexc(mixc(col, '#ffffff', .62)))
        for x, ww, al in ((-w * .36, 5, 120), (-w * .27, 2, 90), (w * .40, 2, 80)): o = Image.new('RGBA', im.size); ImageDraw.Draw(o).rectangle((ax + x, y0 + 14, ax + x + ww - 1, y1 - 10), fill=(255, 255, 255, al)); im.alpha_composite(o)
        for x in (ax - w // 2 - 1, ax + w // 2): ImageDraw.Draw(im).line((x, y0, x, y1), fill=(15, 12, 20, 255))
        im.alpha_composite(P); fr.append(im)
    return trim(fr, ax, ay - 4)
def labwindow(on=False):
    s = scene(0, 4); m = lm(sky='#39486a' if not on else '#c8d8ff', st='#66706f'); s.group(); box(s, m('st'), -30, 0, 0, 30, 84, 4, .5); s.ell(m('st'), V(0, 84, 2), (30, 30, 2.4)); s.group(); box(s, m('sky'), -23, 6, -1, 23, 84, 2, .3); s.ell(m('sky'), V(0, 84, 0), (23, 23, 1.4)); s.group(); [box(s, m('iron2'), x - 1.2, 6, -3, x + 1.2, 104, -1, .2) for x in (-8, 8)]; [box(s, m('iron2'), -23, y, -3, 23, y + 2, -1, .2) for y in (32, 58, 84)]; s.group(); box(s, m('st'), -34, -4, -5, 34, 4, 4, .6); return fin(s, m, 90, 140, 45, 128)
def pipe(x0, x1, y, r=5, col='iron'): s = scene(0, 4); m = lm(); s.group(); s.cone(m(col), V(0, 0, 0), V(x1 - x0, 0, 0), r); s.group(); [s.cone(m('iron2'), V(x, 0, 0), V(x + 4, 0, 0), r + 1.6) for x in range(20, int(x1 - x0) - 6, 74)]; im = rend(s, m, int(x1 - x0) + 4, int(r * 4) + 6, 0, int(r * 2) + 3); return im, 0, int(r * 2) + 3
def cage(): s = scene(22, 9); m = lm(); s.group(); box(s, m('iron2'), -18, 0, -12, 18, 3, 12, .3); box(s, m('iron2'), -18, 30, -12, 18, 33, 12, .3); s.group(); [s.cone(m('iron'), V(x, 3, z), V(x, 30, z), .8) for x in range(-17, 18, 5) for z in (-11, 11)]; s.group(); s.ell(m('dark'), V(0, 9, 0), (12, 8, 8)); s.group(); [s.ell(m('l_r'), V(x, 11, -9), (1.4,) * 3) for x in (-4, 2)]; return fin(s, m, 70, 60, 35, 46)

# ================================================================ the village
VIL = dict(thatch='#6a6252', thatch2='#544c42', wood='#4a3a38', wood2='#372b2e', wall='#8e8a80', wall2='#6e6a66', paper='#c4b894', lit=dict(c='#f0c878', flat=True), dark='#101019', red='#a83c32', red2='#7c2c2a', stone='#747a80', stone2='#5c6168', moss='#53684c', rope='#b8a470', white='#d8d4c4', bib='#b0383a', tile='#3c4454', bamboo='#6a8a58', bamboo2='#557048', ink=dict(c='#8a2a2a', flat=True), cloth='#7a2e34')
def vm(**k): return Mats(**VIL, **k)
def ttex(seed): return both(lambda p, n, m: np.where(h2(np.floor(p[:, 0] / 2.2), np.floor(p[:, 1] / 13 + h2(np.floor(p[:, 0] / 2.2), 0 * p[:, 0], seed)), seed) < .26, -1, 0), rows(1, 15, seed, 2.2))
def shoji(s, m, x, y, z, w, h, lit=False, torn=0, who=0):
    """a paper door: some panes are torn, some still have light behind them"""
    s.group(); box(s, m('wood'), x, y, z - 1.4, x + w, y + h, z + 1, .3); s.group(); box(s, m('lit' if lit else 'paper'), x + 1.6, y + 1.6, z - 2, x + w - 1.6, y + h - 1.6, z, .2); nx, ny = max(2, int(w / 7)), max(3, int(h / 9)); cw, ch = (w - 3.2) / nx, (h - 3.2) / ny; r = random.Random(torn * 7 + int(x))
    if who: s.group(.6); s.ell(m('dark'), V(x + w * .5, y + h * .62, z - 2.3), (w * .15, h * .10, .5)); s.cone(m('dark'), V(x + w * .5, y + h * .5, z - 2.3), V(x + w * .5, y + 2, z - 2.3), w * .13, w * .24)
    for i in range(nx):
        for j in range(ny):
            if torn and r.random() < .30: s.group(); s.tri(m('dark'), V(x + 1.6 + i * cw, y + 1.6 + j * ch, z - 2.4), V(x + 1.6 + (i + 1) * cw, y + 1.6 + (j + .3) * ch, z - 2.4), V(x + 1.6 + (i + r.random()) * cw, y + 1.6 + (j + 1) * ch, z - 2.4), .3)
    s.group(); [box(s, m('wood'), x + 1.6 + i * cw - .5, y, z - 3, x + 1.6 + i * cw + .5, y + h, z - 2, .1) for i in range(nx + 1)]; [box(s, m('wood'), x, y + 1.6 + j * ch - .5, z - 3, x + w, y + 1.6 + j * ch + .5, z - 2, .1) for j in range(ny + 1)]
def minka(kind=0, off=False):
    """a farmhouse under a mountain of rotten thatch"""
    s = scene(20, 7); m = vm(); W_, H_, D = ((84, 60, 34), (62, 56, 30))[kind]; s.group(); box(s, m('stone2'), -W_ - 4, -6, -D - 8, W_ + 4, 5, D, .6); s.group(); box(s, m('wall'), -W_, 5, -D, W_, H_, D, .4); s.tex.append(({s.g}, mottle(9, kind + 3, .34, .08))); s.group(); f = -D
    for x in (-W_, -W_ * .34, W_ * .34, W_): box(s, m('wood'), x - 2.2, 4, f - 2, x + 2.2, H_, f + 1, .3)
    box(s, m('wood'), -W_, 30 if kind else 34, f - 1.6, -W_ * .34, (30 if kind else 34) + 2.6, f + 1, .3); box(s, m('wood'), -W_ - 2, H_ - 4, f - 2.6, W_ + 2, H_, f + 1, .3)
    if kind == 0: shoji(s, m, -26, 7, f - 1, 26, 46, not off, 0, 1); shoji(s, m, 0, 7, f - 1, 26, 46, False, 3); s.group(); box(s, m('dark'), 34, 7, f - 1.6, 76, 50, f, .3); s.group(); s.box(m('wood2'), V(66, 27, f - 4), (9, 23, 1.2), rz(6), .3); shoji(s, m, -76, 12, f - 1, 40, 20, False, 5)
    else: s.group(); box(s, m('dark'), -20, 7, f - 1.6, 20, 48, f, .3); s.group(); s.quad(m('cloth'), V(-19, 48, f - 4), V(-3, 48, f - 4), V(-4, 28, f - 4), V(-17, 32, f - 4), .5); s.group(); s.quad(m('cloth'), V(1, 48, f - 4), V(18, 48, f - 4), V(15, 30, f - 4), V(4, 25, f - 4), .5); shoji(s, m, 27, 14, f - 1, 26, 26, not off, 2); shoji(s, m, -54, 14, f - 1, 26, 26, False, 4)
    s.group(); box(s, m('wood2'), -W_ - 2, 5, f - 14, W_ + 2, 8, f, .4); s.group(); [box(s, m('wood'), x - 1.6, 5, f - 14, x + 1.6, H_ - 4, f - 11, .3) for x in (-W_, -W_ * .34, W_ * .34, W_)]      # the veranda
    s.group(3); R_ = s.g; y, hh = H_ - 8, (92, 80)[kind]; ov = 18; zf, zb = -D - 22, D + 12; T1, T2 = V(-W_ * .62, y + hh, 0), V(W_ * .62, y + hh, 0); a, b, c, d = V(-W_ - ov, y, zf), V(W_ + ov, y, zf), V(W_ + ov, y, zb), V(-W_ - ov, y, zb); s.quad(m('thatch'), a, b, T2, T1, 5); s.quad(m('thatch'), d, c, T2, T1, 5); s.tri(m('thatch'), a, d, T1, 5); s.tri(m('thatch'), b, c, T2, 5); s.tex.append(({R_}, both(ttex(kind + 5), topcover(m('moss'), .92, kind + 2))))
    s.group(1); s.cone(m('thatch2'), T1 - V(7, -2, 0), T2 + V(7, 2, 0), 7); s.group(); [s.cone(m('wood2'), V(x, y + hh - 9, -11), V(x + 2, y + hh + 15, 5), 1.6) or s.cone(m('wood2'), V(x + 3, y + hh - 9, 11), V(x + 1, y + hh + 15, -5), 1.6) for x in np.linspace(-W_ * .55, W_ * .55, 5)]      # crossed beams on the ridge
    s.group(2); hx_ = (W_ * .3, -W_ * .3)[kind]; s.ell(m('dark'), V(hx_, y + 38, zf + 14), (12, 9, 9)); s.group(.4); [s.cone(m('wood2'), V(hx_ - 9 + q * 6, y + 27, zf + 4), V(hx_ - 11 + q * 7, y + 48, zf + 16), 1) for q in range(4)]      # a hole in it
    return s, m, 2 * (W_ + 34) + 10, 200, W_ + 39, 182
def torii(S=1.0, broken=False, rope_=True):
    s = scene(16, 6, S); m = vm(); s.group()
    for x, t in ((-42, 2.4), (42, -2.4)): s.cone(m('red'), V(x - t, -4, 0), V(x + t * .5, 112, 0), 6.4, 5.2)
    G = s.g; s.tex.append(({G}, mottle(5, 4, .36, .06))); s.group(); [(s.group(), cyl(s, m('stone2'), x, -5, 9, 0, 9, 8.4)) for x in (-44, 44)]; s.group(); s.box(m('red'), V(-2, 88, 0), (52, 4, 3.6), rz(-1.2 if broken else 0), .5); s.group(.6)
    P = [(-66, 124), (-40, 117), (0, 114), (40, 117), (66, 124)]; P = P[:4] + ([] if broken else P[4:]); s.chain(m('red'), [V(x, y, 0) for x, y in P], [5.4] * len(P)); s.group(.6); s.chain(m('dark'), [V(x, y + 6.4, 0) for x, y in P], [3.4] * len(P)); s.group(); box(s, m('wood2'), -8, 92, -5, 6, 112, 3, .4); s.group(); box(s, m('paper'), -5.6, 95, -5.6, 3.6, 109, -4.6, .2)
    if rope_:
        r = [V(x, 82 - 11 * math.sin((x + 40) / 80 * math.pi), -6) for x in np.linspace(-40, 40, 11)]; s.group(.5); s.chain(m('rope'), r, [2 + 1.6 * math.sin(k / 10 * math.pi) for k in range(11)])
        for k in (2, 4, 6, 8): p = r[k]; s.group(); s.chain(m('white'), [p + V(0, -3, -1), p + V(3, -8, -1), p + V(-1, -12, -1), p + V(3, -18, -1)], [1.5, 1.6, 1.6, .9])
    return fin(s, m, int(170 * S), int(160 * S), int(85 * S), int(142 * S))
def toro(on=True, h=1.0):
    """a stone lantern"""
    s = scene(24, 8, h); m = vm(glow_=dict(c='#ffd88a', flat=True)); s.group(); box(s, m('stone2'), -11, -3, -11, 11, 5, 11, 1); s.group(1); s.cone(m('stone'), V(0, 5, 0), V(0, 32, 0), 5.4, 4.8); G = s.g; s.group(); box(s, m('stone'), -9, 32, -9, 9, 37, 9, .8); s.group(); box(s, m('stone'), -7, 37, -7, 7, 51, 7, .5); s.group(); box(s, m('glow_' if on else 'dark'), -4, 39, -7.8, 4, 49, -6, .2); s.group(); box(s, m('stone'), -.8, 39, -8.4, .8, 49, -7, .1); g = spire(s, m('stone'), 0, 51, 0, 10, 13, 5, 1.6); s.group(); s.ell(m('stone'), V(0, 65, 0), (3.2, 4, 3.2)); s.tex.append(({G, g}, topcover(m('moss'), .5, 5))); return s, m
def jizo(seed=1):
    s = scene(24 + seed * 9 % 20, 9); m = vm(); s.group(); cyl(s, m('stone2'), 0, -3, 3, 0, 10); s.group(1.6); s.cone(m('stone'), V(0, 3, 0), V(0, 17, 0), 7, 5.6); s.group(.6); s.ell(m('stone'), V(0, 24, 0), (6.6, 7, 6.4)); s.group(); s.quad(m('bib'), V(-5, 18, -5), V(5, 18, -5), V(6.4, 9, -7.6), V(-6.4, 9, -7.6), .8); s.group(); [s.cone(m('stone2'), V(x - 1.4, 23.6, -6.4), V(x + 1.4, 23.6, -6.4), .5) for x in (-2.6, 2.6)]
    if seed % 2: s.group(1); s.ell(m('bib'), V(0, 29, 0), (7, 4, 7))
    return fin(s, m, 40, 50, 20, 40)
def chochin(ph=0, lit=True):
    """a paper lantern on its hook, swinging, with an ink stain that looks back"""
    s = scene(18, 5); m = vm(gl=dict(c='#f07a48' if lit else '#6a4a44', flat=False)); a = rz(5 * math.sin(ph * math.tau)); q = lambda x, y, z: a @ V(x, y, z); s.group(); s.cone(m('dark'), V(0, 0, 0), q(0, -8, 0), .6); s.group(); s.cone(m('dark'), q(0, -8, 0), q(0, -11, 0), 5); s.group(1); g = s.g; s.ell(m('gl'), q(0, -21, 0), (8.6, 10.6, 8.6), a); s.tex.append(({g}, rows(1, 3.2))); s.group(); s.cone(m('dark'), q(0, -31, 0), q(0, -33, 0), 4.4); s.group(); s.cone(m('red2'), q(0, -33, 0), q(0, -40, 0), .9, 1.6); return s, m
def bamboos(seed, n=7, w=70, h=170, sway=0):
    rnd = random.Random(seed); s = scene(10, 6); m = vm()
    for i in range(n):
        x = (i + rnd.uniform(.2, .8)) * w / n - w / 2; z = rnd.uniform(-10, 10); H = h * rnd.uniform(.8, 1.1); b = rnd.uniform(-8, 8); p = lambda t: V(x + b * t * t + sway * 5 * t * t, H * t, z); s.group(.3); M = m('bamboo' if i % 3 else 'bamboo2'); s.chain(M, [p(0) - V(0, 16, 0)] + [p(t / 7) for t in range(8)], [2.8] + [2.8 - t * .2 for t in range(8)]); s.group(); [s.ell(m('bamboo2'), p(t / 7), (3.3 - t * .2, .8, 3.3 - t * .2)) for t in range(1, 7)]
        for k in range(7): t = .42 + k * .09; d = -1 if k % 2 else 1; q = p(min(1, t)); s.group(.2); [s.cone(m('bamboo' if j % 2 else 'bamboo2'), q + V(d * 3, 2, 0), q + V(d * (13 + j * 3) + sway * 2, 2 - j * 5, rnd.uniform(-3, 3)), 1.5, .3) for j in range(3)]
    return s, m
def pine(seed=1, S=1.0):
    s = scene(18, 7, S); m = vm(nd='#33503e', nd2='#28402f', bark='#4c3a38'); P = [V(0, -4, 0), V(6, 26, 0), V(-6, 54, 2), V(8, 84, 0), V(2, 112, 0)]; s.group(1); G = s.g; s.chain(m('bark'), P, [9, 7.4, 6, 4.6, 3]); s.tex.append(({G}, grain(seed)))
    for a, b, r in ((1, (46, 44, -4), 24), (2, (-48, 68, 0), 26), (3, (44, 98, 4), 24), (4, (-14, 122, 0), 25)):
        e = V(*b); s.group(.6); s.cone(m('bark'), P[a], e, 3.4, 1.6); s.group(1.6); g = s.g; [s.ell(m('nd' if k % 2 else 'nd2'), e + V((k - 1.5) * r * .5, 3 + (k % 2) * 4, (k % 3 - 1) * 6), (r * .56, 6.6, r * .5)) for k in range(4)]; s.tex.append(({g}, mottle(3.4, seed + a, .4, .2)))
    return fin(s, m, int(190 * S), int(170 * S), int(95 * S), int(152 * S))
def jwell():
    s = scene(22, 9); m = vm(); s.group(); G = s.g; cyl(s, m('stone'), 0, -4, 24, 0, 21, 20); s.tex.append(({G}, bricks(11, 7, 3))); s.group(); s.ring(m('stone2'), V(0, 24, 0), UP3, 19, 3); s.group(); s.ell(m('dark'), V(0, 24, 0), (16.5, 1.4, 16.5)); s.group(1); s.ell(m('dark'), V(5, 27, -14), (6, 6, 4)); s.group(.4); [s.chain(m('dark'), [V(x, 27, -17), V(x * 1.1, 17, -22), V(x + (k % 2), 4 + k * 2 % 5, -22)], [1.6, 1.5, .5]) for k, x in enumerate((-1, 2, 5, 8, 11))]; s.group(.4); [s.cone(m('white'), V(x, 25.4, -17), V(x + q, 21, -22), 1.2, .7) for x in (-9, 17) for q in (-2, 0, 2)]; return fin(s, m, 70, 70, 35, 48)      # somebody is climbing out
def ofuda(seed=1): s = scene(0, 30); m = vm(); s.group(); a = ry(seed * 53 % 180); s.box(m('paper'), V(0, .4, 0), (2.6, .3, 6), a, .1); s.group(); [s.box(m('ink'), a @ V(0, .9, z), (1.2, .2, .5), a, .1) for z in (-3, 0, 3)]; return fin(s, m, 24, 20, 12, 12)
def lily(seed=1):
    """red spider lilies: they grow where the dead are"""
    rnd = random.Random(seed); s = scene(20, 9); m = vm(st='#55704a', pt='#d0303c')
    for i in range(3):
        x = (i - 1) * 6 + rnd.uniform(-1, 1); h = rnd.uniform(11, 16); s.group(); s.cone(m('st'), V(x * .7, 0, 0), V(x, h, 0), .8); s.group(.2)
        for k in range(8): a = k / 8 * math.tau; s.chain(m('pt'), [V(x, h, 0), V(x + 4 * math.cos(a), h + 2.4, 3 * math.sin(a)), V(x + 5.6 * math.cos(a), h + 4.8, 4 * math.sin(a))], [.8, .7, .4])
    return fin(s, m, 40, 40, 20, 30)
def pagoda(n=4, S=1.0):
    s = scene(20, 5, S); m = vm(); y = 0
    for k in range(n):
        r = 24 - k * 3.6; s.group(); box(s, m('red2'), -r, y, -r, r, y + 20, r, .4); s.group(); box(s, m('dark'), -r * .4, y + 2, -r - 1, r * .4, y + 16, -r + 1, .2); s.group(); q = r + 11; t = y + 20; c = [V(a * q, t + 1, b * q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; T = [V(a * r * .7, t + 11, b * r * .7) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): s.quad(m('tile'), c[i], c[(i + 1) % 4], T[(i + 1) % 4], T[i], 1.4)
        y += 30
    s.group(); s.cone(m('stone2'), V(0, y - 2, 0), V(0, y + 26, 0), 1.8, .6); [s.ell(m('stone2'), V(0, y + 4 + k * 4, 0), (4.4 - k * .6, .8, 4.4 - k * .6)) for k in range(5)]; return fin(s, m, int(90 * S), int((y + 60) * S), int(45 * S), int((y + 40) * S))
