"""3D models of the scenery. Every function returns (picture(s), ax, ay): ax/ay is the foot of the model inside the picture. X = along the street, Y = up, Z = away from the camera."""
from bgcore import *
T = 0
def scene(yaw=24, pitch=9, S=1.0): return Scene(S, yaw, pitch)
def fin(s, m, w, h, ax, ay, **k):
    im = rend(s, m, w, h, ax, ay, **k); b = im.getbbox() or (0, 0, 1, 1); return im.crop(b), ax - b[0], ay - b[1]
def anim(fn, n, w, h, ax, ay, **k):
    """fn(phase 0..1) -> (scene, mats). Renders n frames and trims them together"""
    return trim([rend(*fn(i / n), w, h, ax, ay, **k) for i in range(n)], ax, ay)
P3 = lambda *a: V(*a)
# ---- surface patterns: they get the point on the model (object space) and give a code: 0 as is, -1 one step darker, -2 joint line, -3 one step lighter, >0 another material
def h2(a, b, s=0): q = np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453; return q - np.floor(q)
def bricks(bw, bh, seed=0, dark=.2, light=.12):
    def f(p, n, m):
        u = np.where(np.abs(n[:, 0]) > np.abs(n[:, 2]), p[:, 2], p[:, 0]); r = np.floor(p[:, 1] / bh); u = u + (r % 2) * bw / 2; c = np.floor(u / bw); q = h2(c, r, seed); o = np.zeros(len(p), int); o[q < dark] = -1; o[q > 1 - light] = -3
        o[(p[:, 1] - r * bh < 1.0) | (u - c * bw < 1.0)] = -1; return np.where(n[:, 1] > .7, 0, o)
    return f
def planks(step, seed=0, vertical=False):
    def f(p, n, m):
        u = np.where(np.abs(n[:, 0]) > np.abs(n[:, 2]), p[:, 2], p[:, 0]) if vertical else p[:, 1]; w = p[:, 1] if vertical else p[:, 0] + p[:, 2]; r = np.floor(u / step); o = np.zeros(len(p), int); q = h2(r, np.floor(w / 17 + r * .37), seed); o[q < .16] = -1; o[q > .9] = -3; o[u - r * step < 1.0] = -1; return o
    return f
def rows(axis, step, seed=0, wob=0):      # layers of rock, rings, tiles
    def f(p, n, m): u = p[:, axis] + wob * np.sin(p[:, 0] * .13 + p[:, 2] * .2); r = np.floor(u / step); o = np.zeros(len(p), int); o[h2(r, 0 * r, seed) < .3] = -1; o[u - r * step < 1.1] = -1; return o
    return f
def grain(seed=0, k=.35, sq=.16, dark=.22):      # bark: long streaks running up the trunk
    def f(p, n, m): a = np.arctan2(p[:, 2], p[:, 0]) * 6 + p[:, 0] * k * .4; q = h2(np.floor(a * 1.3 + np.sin(p[:, 1] * .09) * 1.2), np.floor(p[:, 1] * sq + np.floor(a) * .5), seed); return np.where(q < dark, -1, np.where(q > .92, -3, 0))
    return f
def mottle(cell, seed=0, dark=.25, light=.1, alt=0, altk=0):
    def f(p, n, m):
        g = np.random.RandomState(seed).rand(64, 64, 64); q = p / cell + 500; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); v = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): v = v + g[(i[:, 0] + a) % 64, (i[:, 1] + b) % 64, (i[:, 2] + c) % 64] * (t[:, 0] if a else 1 - t[:, 0]) * (t[:, 1] if b else 1 - t[:, 1]) * (t[:, 2] if c else 1 - t[:, 2])
        o = np.where(v < .3 + dark * .4, -1, np.where(v > .8 - light, -3, 0)); return np.where((v > 1 - altk) & (altk > 0), alt, o) if altk else o
    return f
def topcover(mat, lo=.55, seed=3):      # moss or snow or ash lying on top of things
    mo = mottle(5, seed)
    def f(p, n, m): k = mo(p, n, m); return np.where(n[:, 1] + .12 * k > lo, mat, 0)
    return f
def both(*fs):
    def f(p, n, m):
        o = np.zeros(len(p), int)
        for g in fs: v = g(p, n, m); o = np.where(v != 0, v, o)
        return o
    return f
def box(s, m, x0, y0, z0, x1, y1, z1, rd=.6, R=None):
    c = V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); s.box(m, c, (abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2), np.eye(3) if R is None else R, rd)
def gable(s, m, x0, x1, z0, z1, y, h, over=4, th=1.2, wall=None):
    """a two-sided roof whose ridge runs away from the camera; wall = material of the triangular wall under it"""
    xm = (x0 + x1) / 2
    if wall is not None: s.group(); [s.tri(wall, V(x0, y - .5, z), V(x1, y - .5, z), V(xm, y + h, z), .8) for z in (z0, z1)]
    s.group(); k = over * h / (xm - x0)
    for x in (x0, x1): sx = -1 if x == x0 else 1; s.quad(m, V(xm, y + h, z0 - over), V(x + sx * over, y - k, z0 - over), V(x + sx * over, y - k, z1 + over), V(xm, y + h, z1 + over), th)
    return s.g
def gable_x(s, m, x0, x1, z0, z1, y, h, over=4, th=1.2, wall=None):
    """a roof whose ridge runs along the street"""
    zm = (z0 + z1) / 2
    if wall is not None: s.group(); [s.tri(wall, V(x, y - .5, z0), V(x, y - .5, z1), V(x, y + h, zm), .8) for x in (x0, x1)]
    s.group(); k = over * h / (zm - z0)
    for z in (z0, z1): sz = -1 if z == z0 else 1; s.quad(m, V(x0 - over, y + h, zm), V(x0 - over, y - k, z + sz * over), V(x1 + over, y - k, z + sz * over), V(x1 + over, y + h, zm), th)
    return s.g
def spire(s, m, x, y, z, r, h, over=3, th=.8):
    s.group(); c = [V(x + a * (r + over), y, z + b * (r + over)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; t = V(x, y + h, z); [s.tri(m, c[i], c[(i + 1) % 4], t, th) for i in range(4)]; return s.g
def cross(s, m, x, y, z, h, w=None, r=1.0): w = w or h * .3; s.group(); s.cone(m, V(x, y, z), V(x, y + h, z), r); s.cone(m, V(x - w, y + h * .68, z), V(x + w, y + h * .68, z), r)

# ---- trees ------------------------------------------------------------------------------------------------------------------------------------------------------
def dead_tree(seed, H=170, r=8, cols=('#3a2f45', '#2a2136'), sway=0, ph=0, spread=1.0, twist=1.0, roots=5, yaw=24, low=.35, depth=5):
    """a bare tree. sway leans every branch a little more the thinner it is, so the frames loop as wind"""
    rnd = random.Random(seed); s = scene(yaw); m = Mats(bark=cols[0], dark=cols[1]); s.group(2.2); G = s.g; w = lambda d: sway * d * (math.sin(ph * math.tau + d * .7) + .35 * math.sin(2 * ph * math.tau + d * 1.9 + seed))
    def br(p, d, L, r, k):
        n = 3; q = p; dd = d
        for i in range(n):
            dd = norm(dd + V(rnd.uniform(-1, 1), rnd.uniform(-.2, .7), rnd.uniform(-.7, .7)) * .28 * twist); lean = rz(-w(k + i / n) * .9) @ dd; e = q + lean * L / n; r1 = r * (1 - .20 * (i + 1) / n * 2); s.cone(m('bark'), q, e, r * (1 - .20 * i / n * 2), max(.55, r1)); q = e
        if k >= depth or r < .95: return
        for j in range(2 if k else 3):
            a = rnd.uniform(28, 62) * spread * (1 if (j + k) % 2 else -1); nd = rz(a) @ ry(rnd.uniform(-60, 60)) @ dd; br(q, norm(nd + V(0, .15, 0)), L * rnd.uniform(.58, .76), r * rnd.uniform(.5, .66), k + 1)
    q = V(0, -3, 0); dd = V(rnd.uniform(-.12, .12), 1, 0); n = 6; tl = H * .5
    for i in range(n):
        dd = norm(dd + V(rnd.uniform(-1, 1), .5, rnd.uniform(-.5, .5)) * .2 * twist); lean = rz(-w(i / n * .8) * .6) @ dd; e = q + lean * tl / n; s.cone(m('bark'), q, e, r * (1 - .09 * i), r * (1 - .09 * (i + 1)))
        if i / n >= low: a = rnd.uniform(48, 74) * (1 if i % 2 else -1); br(e, norm(rz(a) @ ry(rnd.uniform(-50, 50)) @ dd), H * rnd.uniform(.17, .26), r * .5, 2)
        q = e
    br(q, dd, H * .2, r * .5, 1)
    for i in range(roots): a = i / roots * 360 + rnd.uniform(-20, 20); d = ry(a) @ V(1, 0, 0); s.chain(m('bark'), [V(0, 7, 0), d * r * 1.2 + V(0, 2.5, 0), d * r * rnd.uniform(2, 2.9) + V(0, -2, 0)], [r * .55, r * .42, .8])
    s.tex.append(({G}, grain(seed))); return s, m
def rock(s, m, c, r, seed, k=1.5, sq=.72):
    """a chunky faceted boulder built from a few turned blocks"""
    rnd = random.Random(seed); s.group(k); m = m('stone') if callable(m) else m
    for i in range(4): R = ry(rnd.uniform(0, 90)) @ rx(rnd.uniform(-25, 25)) @ rz(rnd.uniform(-25, 25)); s.box(m, V(*c) + V(rnd.uniform(-.35, .35), rnd.uniform(-.1, .22) * sq, rnd.uniform(-.3, .3)) * r, (r * rnd.uniform(.45, .7), r * sq * rnd.uniform(.4, .62), r * rnd.uniform(.4, .6)), R, r * .14)
    return s.g
def skull(s, m, c, r, R=np.eye(3), hole='hole'):
    s.group(r * .3); q = lambda x, y, z: V(*c) + R @ (V(x, y, z) * r); s.ell(m('bone'), q(0, .25, 0), (r, r * .9, r * .95), R); s.ell(m('bone'), q(.45, -.45, 0), (r * .6, r * .5, r * .55), R)
    s.group(); [s.ell(m(hole), q(.72, .12, z), (r * .3, r * .28, r * .25), R) for z in (-.42, .42)]; s.ell(m(hole), q(1.0, -.22, 0), (r * .12, r * .16, r * .12), R)
def beast(s, m, c, r, R):
    """a long skull with a jaw full of teeth"""
    b = m('bone'); q = lambda x, y, z: V(*c) + R @ (V(x, y, z) * r); s.group(r * .4); s.ell(b, q(0, .1, 0), (r, r * .82, r * .84), R); s.cone(b, q(.5, -.12, 0), q(1.7, -.42, 0), r * .56, r * .34); s.ell(b, q(.62, .42, -.46), (r * .42, r * .2, r * .3), R); s.ell(b, q(.62, .42, .46), (r * .42, r * .2, r * .3), R)
    s.group(); [s.ell(m('hole'), q(.52, .10, z), (r * .36, r * .33, r * .30), R) for z in (-.66, .66)]; [s.ell(m('hole'), q(1.92, -.30, z), (r * .12, r * .10, r * .09), R) for z in (-.17, .17)]; s.group(r * .1); s.cone(b, q(.1, -.66, 0), q(1.5, -1.0, 0), r * .30, r * .2); s.group(); [s.cone(b, q(x, -.62, z), q(x + .04, -.95, z), r * .09, r * .02) for x in (.75, 1.05, 1.35, 1.65) for z in (-.3, .3)]
def bone(s, m, a, b, r):
    s.group(r * .8); s.cone(m('bone'), a, b, r); d = norm(b - a); u = norm(np.cross(d, V(.1, 1, .2)))
    for e in (a, b): [s.ell(m('bone'), e + u * r * k, (r * 1.5,) * 3) for k in (-1, 1)]

# ---- graveyard --------------------------------------------------------------------------------------------------------------------------------------------------
STONE = dict(stone='#6d6a80', dark='#3c394c', moss='#4d6248', iron='#3a3848', bone='#b9b3a0', hole='#1a1620')
def tomb(kind, seed, h=34, tilt=0, S=1.0, cols=STONE, yaw=24, **kw):
    rnd = random.Random(seed); s = scene(yaw, S=S); m = Mats(**cols); w = h * .36; R = rz(tilt); s.place(R, V(0, 0, 0)); st = m('stone')
    if kind == 'cross': s.group(); box(s, st, -w * .8, -4, -5, w * .8, 5, 5); s.group(.8); box(s, st, -3.6, 4, -3, 3.6, h, 3, .9); box(s, st, -w * .95, h * .62, -2.9, w * .95, h * .62 + 7, 2.9, .9)
    elif kind == 'celtic': s.group(); box(s, st, -w * .9, -4, -5, w * .9, 5, 5); s.group(.8); s.cone(st, V(0, 4, 0), V(0, h, 0), 4.6, 3.2); box(s, st, -w * .95, h * .66, -2.6, w * .95, h * .66 + 6, 2.6, .8); s.group(); s.ell(st, V(0, h * .66 + 3, .6), (w * .72, w * .72, 1.9)); [s.ell(m('dark'), V(a * w * .34, h * .66 + 3 + b * w * .34, -1.2), (w * .15, w * .15, 1.6)) for a in (-1, 1) for b in (-1, 1)]
    elif kind == 'obelisk': s.group(); box(s, st, -w * .8, -4, -w * .7, w * .8, 6, w * .7); box(s, st, -w * .62, 6, -w * .55, w * .62, 11, w * .55); s.group(); s.cone(st, V(0, 10, 0), V(0, h, 0), 5.6, 3.6); s.cone(st, V(0, h, 0), V(0, h + 7, 0), 4.4, .3)
    elif kind == 'slab': s.group(); box(s, st, -w, -4, -3.4, w, h * .86, 3.4, 1.4); s.group(); box(s, m('dark'), -w * .6, h * .3, -3.9, w * .6, h * .62, -3, .3)
    else: s.group(.6); box(s, st, -w, -4, -3.4, w, h * .66, 3.4, 1.1); s.ell(st, V(0, h * .66, 0), (w, h * .34, 3.5)); s.group(); box(s, m('dark'), -w * .55, h * .28, -4, w * .55, h * .3 + 1.2, -3, .2); box(s, m('dark'), -w * .55, h * .42, -4, w * .55, h * .43 + 1.2, -3, .2); box(s, m('dark'), -w * .34, h * .56, -4, w * .34, h * .57 + 1.2, -3, .2)
    s.tex.append((set(range(1, 9)), both(mottle(5, seed, .2, .08), topcover(m('moss'), .72 if seed % 3 else .5, seed)))); s.tex[-1] = (s.tex[-1][0], (lambda g: lambda p, n, mt: np.where(mt == m('dark'), 0, g(p, n, mt)))(s.tex[-1][1]))
    if seed % 2: s.place(np.eye(3), V(0, 0, 0)); s.group(3); s.ell(m('moss'), V(-w * .7, -2, -5), (w * .8, 4.4, 5)); s.ell(m('moss'), V(w * .6, -2.4, -5), (w * .9, 4, 5))
    return fin(s, m, 90, 100, 45, 84, **kw)
def fence(seg=96, h=46, out=(15, 12, 20), cols=('#3a3548', '#5d5870')):
    """one repeating piece of iron railing, seen square on so the pieces join up"""
    s = scene(0, 6); m = Mats(iron=cols[0], stone=cols[1]); n = 8; st = seg / n
    for y in (8, h * .72): s.group(); box(s, m('iron'), -seg, y, -1, seg * 2, y + 2.4, 1, .3)
    for i in range(-2, n + 3):
        x = (i + .5) * st; s.group(); s.cone(m('iron'), V(x, -2, 0), V(x, h, 0), 1.05); s.cone(m('iron'), V(x, h, 0), V(x, h + 7, 0), 2.1, .2); s.ell(m('iron'), V(x, h, 0), (1.9, 1.2, 1.9))
        if i % 2 == 0: s.group(); s.ring(m('iron'), V(x + st / 2, h * .72 + 6.4, 0), V(0, 0, 1), 3.6, 1.0); s.ell(m('iron'), V(x + st / 2, h * .72 + 6.4, 0), (2.4, 2.4, 3), op=1)
    return rend(s, m, seg, 70, 0, 64, out=out), 0, 64
def pillar(h=60, seed=1, top='ball', w=8, cols=STONE, lamp=False):
    s = scene(24); m = Mats(**cols, lit=dict(c='#ffd36a', flat=True)); st = m('stone'); s.group(); G = s.g; box(s, st, -w, -4, -w, w, h, w, .8); s.group(); box(s, st, -w - 2.5, h, -w - 2.5, w + 2.5, h + 4, w + 2.5, .8); box(s, st, -w - 2, -4, -w - 2, w + 2, 6, w + 2, .8)
    if top == 'ball': s.group(1); s.ell(st, V(0, h + 11, 0), (6.4,) * 3); s.cone(st, V(0, h + 3, 0), V(0, h + 7, 0), 4.4, 2.4)
    s.tex.append(({G, G + 1}, both(bricks(9, 7, seed), topcover(m('moss'), .8, seed)))); return fin(s, m, 60, 110, 30, 100)
def mausoleum(seed=2):
    s = scene(24); m = Mats(**STONE, roof='#4c4a60', door='#25212e', bar='#5b5870'); st = m('stone'); w, d, h = 40, 32, 62
    s.group(); box(s, st, -w - 7, -5, -d - 7, w + 7, 4, d + 7, .8); box(s, st, -w - 3, 3, -d - 3, w + 3, 8, d + 3, .8); s.group(); G = s.g; box(s, st, -w, 6, -d, w, h, d, .8); s.group(); box(s, m('door'), -11, 8, -d - 1, 11, 42, -d + 2, .4); s.ell(m('door'), V(0, 42, -d), (11, 8, 1.6))
    s.group(); [s.cone(m('bar'), V(x, 8, -d - 2), V(x, 48 - abs(x) * .35, -d - 2), .7) for x in (-8, -4, 0, 4, 8)]; [box(s, m('bar'), -11, y, -d - 2.6, 11, y + 1.6, -d - 1.6, .2) for y in (20, 34)]
    for x in (-32, -18, 18, 32): s.group(); s.cone(st, V(x, 10, -d - 5), V(x, h - 5, -d - 5), 3.9, 3.3); box(s, st, x - 5.4, 7, -d - 10, x + 5.4, 11, -d, .5); box(s, st, x - 5.4, h - 6, -d - 10, x + 5.4, h - 2, -d, .5)
    s.group(); box(s, st, -w - 6, h - 2, -d - 11, w + 6, h + 6, d + 4, .7); gable(s, m('roof'), -w - 2, w + 2, -d - 7, d, h + 5, 24, 4, 1.4, st); R = s.g; cross(s, st, 0, h + 27, -d - 7, 20, 7, 1.9); s.group(); skull(s, m, V(0, h + 14, -d - 9), 6, ry(90))
    s.tex += [({G}, both(bricks(13, 8, seed), topcover(m('moss'), .8))), ({R}, both(rows(1, 5, seed), mottle(7, 5, .2, .1, m('moss'), .3)))]; return fin(s, m, 170, 170, 78, 142)
def chapel(seed=0, lit=True, tall=92, cols=None, S=1.0, yaw=26):
    s = scene(yaw, S=S); c = cols or dict(wall='#4a4163', roof='#2e2844', lit=dict(c='#ffce5c', flat=True), dark='#1c1729'); m = Mats(**c); wl = m('wall'); s.group(); G = s.g; box(s, wl, -26, -6, -14, 26, 40, 40, .5); a = gable(s, m('roof'), -26, 26, -14, 40, 40, 28, 3, 1, wl)
    s.group(); box(s, wl, -11, -6, -30, 11, tall, -10, .5); t = s.g; s.group(); box(s, wl, -13, tall - 4, -32, 13, tall, -8, .4); b = spire(s, m('roof'), 0, tall, -20, 11, 44, 3); cross(s, m('roof'), 0, tall + 42, -20, 16, 5, 1)
    s.group(); L = m('lit') if lit else m('dark'); box(s, L, -4, tall - 28, -31, 4, tall - 16, -29.6, .2); s.ell(L, V(0, tall - 16, -30.4), (4, 5, .9)); s.group(); box(s, m('dark'), -5, -6, -31, 5, 16, -29.6, .2); s.ell(m('dark'), V(0, 16, -30.4), (5, 6, .9)); [box(s, L if k else m('dark'), 25.6, 10, 2 + k * 16, 27, 28, 8 + k * 16, .2) for k in (0, 1)]
    s.group(); [s.cone(m('dark'), V(0, tall - 29, -32), V(0, tall - 10, -32), .5), s.cone(m('dark'), V(-4, tall - 20, -32), V(4, tall - 20, -32), .5)]; s.tex += [({G, t}, bricks(9, 6, seed)), ({a, b}, rows(1, 5, seed))]; return s, m
def grass(seed, n=9, h=10, cols=('#4b6a48', '#33503a', '#6f8a55'), bend=0, spread=8):
    rnd = random.Random(seed); s = scene(24); m = Mats(a=cols[0], b=cols[1], c=cols[2])
    for i in range(n): s.group(); x = rnd.uniform(-spread, spread); a = x * .5 + rnd.uniform(-3, 3) + bend; L = h * rnd.uniform(.6, 1.1); s.chain(m('abc'[i % 3]), [V(x, -1, rnd.uniform(-3, 3)), V(x + a * .3, L * .55, 0), V(x + a, L, 0)], [1.15, .95, .45])
    return s, m
def lantern(ph=0, hang=False):
    s = scene(24); f = math.sin(ph * math.tau) * .5 + math.sin(ph * math.tau * 2 + 1) * .3; m = Mats(iron='#3f3a4c', glass=dict(c='#f0a53c', flat=True), hot=dict(c='#ffe9a0', flat=True))
    s.group(); box(s, m('iron'), -5, 0, -5, 5, 2.4, 5, .3); box(s, m('iron'), -5.4, 14, -5.4, 5.4, 16, 5.4, .3); s.cone(m('iron'), V(0, 15, 0), V(0, 21, 0), 4.6, .6); s.ring(m('iron'), V(0, 23, 0), V(0, 0, 1), 2.6, .7); s.group(); box(s, m('glass'), -3.6, 2, -3.6, 3.6, 14, 3.6, .4); s.group(); s.cone(m('hot'), V(0, 4, -4), V(f * .8, 9 + f * 1.6, -4), 1.9, .4)
    s.group(); [s.cone(m('iron'), V(a * 4.4, 1, b * 4.4), V(a * 4.4, 15, b * 4.4), .75) for a in (-1, 1) for b in (-1, 1)]; return s, m

# ---- sky pieces -------------------------------------------------------------------------------------------------------------------------------------------------
def cloud(seed, w=130, h=26, col='#2c2446', S=1.0):
    """a flat-bottomed bank of cloud: many squashed balls, lit from the upper left like everything else"""
    rnd = random.Random(seed); s = scene(0, 0); m = Mats(a=col); s.group(5); n = int(w / 9)
    for i in range(n): t = (i + .5) / n * 2 - 1; e = math.sqrt(max(.04, 1 - t * t)); r = h * (.3 + .5 * e) * rnd.uniform(.7, 1.15); s.ell(m('a'), V(t * w * .46, r * .35 + rnd.uniform(0, h * .3) * e, rnd.uniform(-5, 5)), (r * 1.7, r * .72, r))
    s.group(0); im = rend(s, m, w + 40, h * 2 + 20, w // 2 + 20, h * 2, out=None, contrast=.7); a = np.array(im); a[h * 2 + 2:] = 0; return Image.fromarray(a, 'RGBA').crop(Image.fromarray(a, 'RGBA').getbbox())
def moon(r, col='#e8e4d0', seed=1, craters=9):
    rnd = random.Random(seed); s = scene(0, 0); m = Mats(a=dict(ramp=[hexc(mixc(col, '#40406a', k)) for k in (.62, .30, .10, 0, -.0)]), b=dict(ramp=[hexc(mixc(col, '#40406a', k)) for k in (.7, .42, .26, .16, .12)])); s.group(); s.ell(m('a'), V(0, 0, 0), (r, r, r))
    for _ in range(craters): a, q = rnd.uniform(0, math.tau), math.sqrt(rnd.random()) * .78; x, y = math.cos(a) * q, math.sin(a) * q; z = -math.sqrt(1 - x * x - y * y); k = r * rnd.uniform(.08, .2); s.ell(m('b'), V(x, y, z) * r, (k, k, k * .5), frame_from(V(x, y, z), V(0, 1, .1)) @ np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0.]]), op=1)
    return rend(s, m, r * 2 + 4, r * 2 + 4, r + 2, r + 2, out=None)
def mist(seed, w=230, h=26, col='#8f8fb8', a=(34, 26)):
    """a drifting scrap of fog: two flat see-through steps with crisp edges"""
    rnd = random.Random(seed); Y, X = np.mgrid[0:h, 0:w]; d = np.full((h, w), 9.0)
    for _ in range(11): t = rnd.uniform(-.8, .8); rr = w * rnd.uniform(.08, .2); d = np.minimum(d, np.hypot((X - w / 2 - t * w * .42) / rr, (Y - h * rnd.uniform(.45, .62)) / (h * rnd.uniform(.16, .4) * (1.1 - abs(t) * .7))))
    o = np.zeros((h, w, 4), np.uint8); o[..., :3] = hx(col); o[..., 3] = np.where(d < .66, a[0] + a[1], np.where(d < 1, a[0], 0)); return Image.fromarray(o, 'RGBA')

# ---- desert -----------------------------------------------------------------------------------------------------------------------------------------------------
SAND = dict(stone='#a07a62', dark='#4a3040', sand='#b98a5e', gold='#d9a441', bone='#d8c8a4', hole='#2a1a22')
def pyramid(r, h, seed=0, col='#6b4358', broken=.0, yaw=30):
    s = scene(yaw, 6); m = Mats(a=col, stone=col); s.group(); G = s.g; c = [V(a * r, 0, b * r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; t = V(0, h, 0); [s.tri(m('a'), c[i], c[(i + 1) % 4], t, .8) for i in range(4)]
    if broken: s.box(m('a'), V(-r * .1, h * 1.02, 0), (r * .3, h * broken, r * .4), rz(24), 2, op=1); rock(s, m, (0, h * (1 - broken * 1.5), 0), r * .09, seed)
    st = h / 13; s.tex.append(({G}, bricks(st * 2.1, st, seed, .16, .1))); return fin(s, m, int(r * 3) + 20, int(h * 1.3) + 20, int(r * 1.5) + 10, int(h * 1.2) + 8, out=None)
def column(h, seed=0, broken=False, r=11, cols=SAND, lying=False):
    s = scene(24); m = Mats(**cols); st = m('stone'); s.group(); box(s, st, -r - 6, -5, -r - 6, r + 6, 4, r + 6, .8); s.group(); s.cone(st, V(0, 6, 0), V(0, 7, 0), r + 1.5, r + 1.5); s.group(); G = s.g; s.cone(st, V(0, 6, 0), V(0, h, 0), r, r * .86)
    for i in range(10): a = i / 10 * math.tau; s.cone(st, V(math.cos(a) * r * 1.06, 6, math.sin(a) * r * 1.06), V(math.cos(a) * r * .92, h, math.sin(a) * r * .92), 1.5, op=0) if False else None
    if broken: s.box(st, V(4, h + 4, 0), (r * 1.6, 9, r * 2), rz(28), .5, op=1); s.box(st, V(-9, h + 9, 0), (r * 1.2, 9, r * 2), rz(-34), .5, op=1)
    else:
        s.group(); s.ell(st, V(0, h - 1, 0), (r + 1.6, 3, r + 1.6)); s.group(); s.cone(st, V(0, h + 1, 0), V(0, h + 8, 0), r * .9, r + 4); s.box(st, V(0, h + 18, 0), (30, 7, 30), op=1); s.group(); box(s, st, -r - 6, h + 10, -r - 6, r + 6, h + 17, r + 6, .8)
    def flute(p, n, mt): a = np.arctan2(p[:, 2], p[:, 0]) / math.tau * 14; f = a - np.floor(a); o = np.where(f < .3, -1, 0); y = (p[:, 1] + 3 * h2(np.floor(p[:, 1] / 22), 0 * a, seed)) % 22; return np.where(y < 1.1, -2, o)
    s.tex += [({G}, both(flute, mottle(8, seed, .0, .08))), (set(range(1, 9)) - {G}, mottle(6, seed + 1, .16, .08))]; return fin(s, m, 90, int(h) + 60, 45, int(h) + 44)
def glyph_obelisk(h=120, seed=1):
    s = scene(24); m = Mats(**SAND); st = m('stone'); s.group(); box(s, st, -17, -5, -17, 17, 6, 17, .8); box(s, st, -13, 5, -13, 13, 11, 13, .8); s.group(); G = s.g; c0, c1 = 9.5, 6.4; b = [V(a * c0, 10, z * c0) for a, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; t = [V(a * c1, h, z * c1) for a, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    [s.quad(st, b[i], b[(i + 1) % 4], t[(i + 1) % 4], t[i], .6) for i in range(4)]; g = s.group(); [s.tri(m('gold'), t[i], t[(i + 1) % 4], V(0, h + 13, 0), .6) for i in range(4)]
    def glyph(p, n, mt): u = np.where(np.abs(n[:, 0]) > np.abs(n[:, 2]), p[:, 2], p[:, 0]); r = np.floor(p[:, 1] / 9); a, b_ = np.floor((u + 4) / 1.6), np.floor((p[:, 1] % 9) / 1.6); return np.where((np.abs(u) < 4) & (b_ > 0) & (h2(a + r * 7, b_, seed) > .52), -2, 0)
    s.tex.append(({G}, both(mottle(9, seed, .12, .06), glyph))); return fin(s, m, 70, int(h) + 50, 35, int(h) + 34)
def cactus(seed, h=64, S=1.0):
    rnd = random.Random(seed); s = scene(24, S=S); m = Mats(a='#4f7a4e', f='#d0587a', sp='#c9d0a0'); a = m('a'); s.group(3); G = s.g; s.cone(a, V(0, -3, 0), V(0, h, 0), 6.6, 5.2)
    for sx in (-1, 1): y = h * rnd.uniform(.36, .56); L = h * rnd.uniform(.24, .4); x = sx * rnd.uniform(14, 17); s.chain(a, [V(sx * 4, y, 0), V(x, y + 2, 0), V(x + sx, y + 7, 0), V(x + sx, y + L, 0)], [4, 4.2, 4.2, 3.4])
    if seed % 2: s.group(1); [s.ell(m('f'), V(k * 2, h + 5.6, -1), (2, 1.8, 2)) for k in (-1, 0, 1)]
    s.tex.append(({G}, lambda p, n, mt: np.where((np.floor(p[:, 0] * .62 + 40) % 3 == 0), -1, np.where((np.floor(p[:, 0] * .62 + 40) % 3 == 1) & (np.floor(p[:, 1]) % 6 == 0), m('sp'), 0)))); return fin(s, m, 70, 110, 35, 98)
def jackal(seed=0):
    """a seated stone guardian of the ruins"""
    s = scene(30); m = Mats(**SAND, blue='#5a6a8c'); st = m('stone'); s.group(); G = s.g; box(s, st, -26, -5, -18, 40, 12, 18, .8); s.group(4); B = s.g; s.ell(st, V(-10, 26, 0), (17, 15, 13)); s.cone(st, V(-6, 28, 0), V(10, 52, 0), 13, 10); [s.cone(st, V(12, 46, z), V(16, 16, z), 5, 4) for z in (-7, 7)]; [s.ell(st, V(20, 14.6, z), (8, 3.4, 4.4)) for z in (-7, 7)]; [s.ell(st, V(-2, 18, z), (15, 8, 5)) for z in (-12, 12)]
    s.group(2.5); s.cone(st, V(10, 50, 0), V(15, 70, 0), 8, 7); s.ell(st, V(17, 74, 0), (9, 8.4, 7.6)); s.cone(st, V(22, 73, 0), V(39, 69, 0), 5.4, 2.8); s.group(1); [s.cone(st, V(11, 80, z * 4.6), V(7, 99, z * 6.4), 3.6, .6) for z in (-1, 1)]; s.group(); s.ell(m('hole'), V(22, 76.4, -6), (2.4, 1.3, 1.4)); s.ell(m('hole'), V(40.4, 70, 0), (1.8, 1.6, 1.9))
    s.group(); s.ring(m('gold'), V(12, 57, 0), V(.3, 1, 0), 10.4, 2.4); s.ring(m('blue'), V(12, 53.4, 0), V(.4, 1, 0), 11.6, 2.2); s.tex += [({G}, bricks(12, 8, 3)), ({B, B + 1}, mottle(8, seed, .15, .08))]; return fin(s, m, 130, 140, 60, 126)
def arch(seed=4):
    s = scene(24); m = Mats(**SAND); st = m('stone'); gs = set()
    for x in (-34, 34): s.group(); gs.add(s.g); box(s, st, x - 11, -5, -11, x + 11, 74, 11, .9); s.group(); box(s, st, x - 14, 72, -14, x + 14, 79, 14, .8)
    n = 9
    for i in range(n):
        if i in (5, 6): continue
        a = math.pi * (1 - (i + .5) / n); s.group(); gs.add(s.g); s.box(st, V(math.cos(a) * 35, 79 + math.sin(a) * 33, 0), (9.4, 6.4, 10.5), rz(math.degrees(a)), .9)
    rock(s, m, (12, 1, -16), 10, 5); rock(s, m, (-6, 0, -20), 6, 8); s.tex.append((gs, both(bricks(13, 9, seed), mottle(7, seed, .1, .05)))); return fin(s, m, 150, 150, 70, 132)
def banner(ph, w=22, h=52, col='#8c2f3c', trim_='#d9a441', emblem=True):
    """torn cloth moving in the wind, hung from a leaning pole"""
    s = scene(18); m = Mats(a=col, t=trim_, p='#5a4038'); s.group(); s.cone(m('p'), V(-w * .62, -6, 0), V(-w * .62, h * 1.75, 0), 1.7, 1.3); s.cone(m('p'), V(-w * .7, h * 1.62, 0), V(w * .7, h * 1.62, 0), 1.2); s.ell(m('t'), V(-w * .62, h * 1.79, 0), (2.4,) * 3)
    s.group(); G = s.g; n, k = 7, 9; top = h * 1.6
    q = lambda i, j: V(-w * .5 + w * i / n + math.sin(math.tau * (ph - j / k * .8)) * (j / k) ** 1.3 * 5, top - h * j / k - (0 if j < k else (4 if (i % 2) else -5)), math.sin(math.tau * (ph + i / n * .9 - j / k * .7)) * (1 + 6 * j / k))
    for i in range(n):
        for j in range(k): s.quad(m('t') if (j == 0 or i in (0, n - 1)) else m('a'), q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1), .55)
    return s, m
def tumble(ph, r=14):
    rnd = random.Random(5); s = scene(20); m = Mats(a='#8a6238', b='#a9824e', c='#5e4028'); s.place(rz(-ph * 360), V(0, 0, 0))
    for i in range(26):
        ax = norm(V(rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))); u = norm(np.cross(ax, V(.3, .7, .2))); v = np.cross(ax, u); R = r * rnd.uniform(.62, 1.0); off = ax * r * rnd.uniform(-.35, .35); a0 = rnd.uniform(0, 6); s.group(); pts = [off + (u * math.cos(a0 + t * .62) + v * math.sin(a0 + t * .62)) * R * (1 - .03 * t) for t in range(7)]; s.chain(m('abc'[i % 3]), pts, [.72] * 7)
    return s, m
def carcass(n=7, L=86, h=46, cols=None, S=1.0, seed=1, head=True, yaw=28):
    """ribs and spine of something enormous, half buried"""
    rnd = random.Random(seed); s = scene(yaw, S=S); m = Mats(**(cols or SAND)); b = m('bone'); s.group(1.5); sp = lambda t: V(-L / 2 + L * t, h * (.80 + .22 * math.sin(t * math.pi)), 0)
    for i in range(n * 2 + 1): s.ell(b, sp(i / (n * 2)), (L / n * .30, 4.2, 4.0)); s.cone(b, sp(i / (n * 2)), sp(i / (n * 2)) + V(-1.5, 7.5, 0), 1.8, .7)
    for i in range(n):
        t = (i + .5) / n; k = .7 + .3 * math.sin(t * math.pi)
        for z in (-1, 1):
            if rnd.random() < .13: continue
            cut = 7 if rnd.random() > .22 else 4; s.group(.6); pts = [sp(t) + V(j * .7, -h * k * (1 - math.cos(j / 6 * 1.75)) * .92, z * h * .52 * k * math.sin(j / 6 * 2.35)) for j in range(cut)]; s.chain(b, pts, [2.9 - j * .22 for j in range(cut)])
    if head: beast(s, m, V(L / 2 + 20, h * .56, -3), h * .33, ry(20) @ rz(-2)); s.group(.5); q = V(L / 2 + 20, h * .56, -3); [s.chain(b, [q + V(-4, h * .22, z * 9), q + V(-11, h * .46, z * 17), q + V(-3, h * .64, z * 21)], [3.4, 2.4, .5]) for z in (-1, 1)]
    s.tex.append((set(range(1, s.g + 1)), mottle(6, seed, .16, .1))); return fin(s, m, int(L * 2.2 * S) + 40, int(h * 2.2 * S) + 30, int(L * 1.0 * S) + 20, int(h * 1.8 * S) + 14)
def urn(seed=1, broken=False):
    s = scene(24); m = Mats(a='#9c5a3e', b='#3f3148', hole='#23161c'); a = m('a'); s.group(2); s.ell(a, V(0, 8, 0), (7.4, 8.6, 7.4)); s.cone(a, V(0, 14, 0), V(0, 20, 0), 3.4, 3.0); s.group(); G = s.g; s.ell(a, V(0, 20.5, 0), (4.6, 1.5, 4.6)); s.group(); s.ell(m('hole'), V(0, 21.4, 0), (3, .8, 3)); s.group(); s.ring(m('b'), V(0, 10, 0), V(0, 1, 0), 7.9, 1.6); return fin(s, m, 40, 40, 20, 32)

# ---- forest -----------------------------------------------------------------------------------------------------------------------------------------------------
WOOD = dict(bark='#5b4636', dark='#1b1512', moss='#4f7040', leaf='#2f5a3c', leaf2='#3f7048', cap='#c8453c', dot='#f1e2c4', stem='#d9cba6', eye=dict(c='#ffcf5a', flat=True))
def big_tree(seed, r=24, H=330, cols=WOOD, face=False, moss=True, yaw=24, **k):
    rnd = random.Random(seed); s = scene(yaw); m = Mats(**cols); b = m('bark'); s.group(7); G = s.g; lean = rnd.uniform(-10, 10); pts = [V(math.sin(i * .9 + seed) * r * .22 + lean * i / 6, i * H / 6 - 4, 0) for i in range(7)]; rs = [r * (1.22, .98, .88, .84, .82, .86, 1.0)[i] for i in range(7)]; s.chain(b, pts, rs)
    for i in range(8): a = i / 8 * 360 + rnd.uniform(-16, 16); d = ry(a) @ V(1, 0, 0); L = r * rnd.uniform(2.0, 2.9); s.chain(b, [V(0, r * .95, 0) + d * r * .55, d * L * .55 + V(0, r * .34, 0), d * L + V(0, -3, 0)], [r * .52, r * .34, r * .12])
    s.group(4)
    for i in range(3): sx = -1 if i % 2 else 1; y = H * rnd.uniform(.46, .8); d = V(sx, .55, rnd.uniform(-.8, 0)); q = V(sx * r * .5, y, 0); s.chain(b, [q, q + d * r * 1.4, q + d * r * 2.4 + V(0, r * .7, 0), q + d * r * 3.2 + V(sx * 6, r * 1.1, 0)], [r * .42, r * .3, r * .2, r * .08])
    s.group(3); fy = H * .36
    if face: [s.ell(m('dark'), V(x, fy + 14, -r * .86), (r * .22, r * .26, r * .3), rz(x * 1.4)) for x in (-r * .38, r * .38)]; s.ell(m('dark'), V(0, fy - r * .55, -r * .9), (r * .5, r * .3, r * .3)); s.group(); [s.ell(m('eye'), V(x, fy + 13, -r * 1.12), (1.8, 1.8, 1)) for x in (-r * .38, r * .38)]
    else: s.group(); s.ell(m('dark'), V(rnd.uniform(-4, 4), fy, -r * .84), (r * .3, r * .52, r * .3)); s.group(1); s.ring(b, V(0, fy, -r * .98), V(0, 0, 1), 1, 1)
    s.tex.append(({G, G + 1}, both(grain(seed, sq=.10, dark=.3), topcover(m('moss'), .42 if moss else 2, seed), lambda p, n, mt: np.where((n[:, 0] < -.55) & (p[:, 1] < H * .34 + 12 * np.sin(p[:, 2])) & moss, m('moss'), 0)))); w = int(r * 9); return fin(s, m, w, H + 40, w // 2, H + 16, **k)
def foliage(seed, w=150, h=60, col='#2c5a40', n=26, out=(15, 12, 20), S=1.0):
    """a bank of leaves seen from below: overlapping clumps with leaf-shaped nicks"""
    rnd = random.Random(seed); s = scene(20, 0); m = Mats(a=col, b=hexc(mixc(col, '#7fa060', .28)), d=hexc(mixc(col, '#0a1410', .45))); g = set()
    for i in range(n): s.group(1); g.add(s.g); r = rnd.uniform(.16, .30) * h; t = rnd.uniform(-1, 1); s.ell(m('abd'[(i * 7) % 5 % 3]), V(t * w * .42, rnd.uniform(-.28, .3) * h * (1.1 - abs(t) * .5), rnd.uniform(-14, 14)), (r * 1.7, r * .9, r * 1.2), rz(rnd.uniform(-14, 14)))
    def lf(p, n_, mt): a, b = p[:, 0] + p[:, 2] * .6, p[:, 1]; i, j = np.floor((a + b * .7) / 5), np.floor((b - a * .35) / 3.4); q = h2(i, j, seed); u = (a + b * .7) / 5 - i; return np.where(u < .2, -1, np.where(q < .22, -1, np.where(q > .8, -3, 0)))
    s.tex.append((g, lf)); im = rend(s, m, int(w * 1.3), int(h * 1.7), int(w * .65), int(h * .85), out=out, ink=.8, contrast=.8); a = np.array(im); return im.crop(im.getbbox())
def fern(seed, L=30, sway=0, cols=('#3f7a4a', '#2c5a3a', '#5d9a56')):
    rnd = random.Random(seed); s = scene(20); m = Mats(a=cols[0], b=cols[1], c=cols[2])
    for i in range(9):
        a = (i - 4) / 4; z = rnd.uniform(-4, 4) + abs(a) * -2; Lk = L * rnd.uniform(.8, 1.1); s.group(.4); M = m('abc'[i % 3]); pts = []
        for j in range(8): t = j / 7; x = a * Lk * .95 * t + sway * t * t * 3.2; y = Lk * (1.12 - abs(a) * .5) * (t - .52 * t * t * (1 + abs(a) * .5)); pts.append(V(x, y, z))
        s.chain(M, pts, [.8] * 8)
        for j in range(1, 8): d = norm(pts[j] - pts[j - 1]); u = V(-d[1], d[0], 0); k = (1 - j / 8.6) * Lk * .24 + 1.4; [s.cone(M, pts[j], pts[j] + (u * q * .8 + d * .8) * k, 1.0, .4) for q in (-1, 1)]
    return s, m
def mushroom(seed, S=1.0, cap='#c8453c', dots=True, n=3, glow_=0):
    rnd = random.Random(seed); s = scene(24, 12, S=S); m = Mats(**{**WOOD, 'cap': cap}); m.l[m('stem')]['c'] = '#d9cba6'
    for i in range(n):
        x, z, h, r = (i - (n - 1) / 2) * 8 + rnd.uniform(-2, 2), rnd.uniform(-4, 4), rnd.uniform(6, 14), rnd.uniform(4, 6.4); s.group(); s.cone(m('stem'), V(x, -1, z), V(x + 1, h, z), 1.9, 1.5); s.group(); s.ell(m('cap'), V(x + 1, h, z), (r, r * .78, r)); s.box(m('stem'), V(x + 1, h - r * .62, z), (r * 1.4, r * .6, r * 1.4), op=1)
        if dots: s.group(); [s.ell(m('dot'), V(x + 1 + r * .8 * math.cos(a) * .7, h + r * .52, z - r * .8 * abs(math.sin(a)) * .7), (1.1, .8, 1.1)) for a in (.4, 1.6, 2.8)]
    return fin(s, m, int(60 * S), int(40 * S) + 6, int(30 * S), int(32 * S) + 2)
def vine(seed, L=120, ph=0, col='#3a6a42'):
    rnd = random.Random(seed); s = scene(20, 0); m = Mats(a=hexc(mixc(col, '#1a2a1c', .4)), b=col, c=hexc(mixc(col, '#9ab060', .3))); n = 14; x = lambda t: math.sin(ph * math.tau + t * 2.2) * 6.5 * t * t + math.sin(t * 5 + seed) * 3; pts = [V(x(i / n), -L * i / n, 0) for i in range(n + 1)]; s.group(); s.chain(m('a'), pts, [1.4 - .05 * i for i in range(n + 1)])
    for i in range(1, n + 1): k = -1 if i % 2 else 1; p = pts[i]; q = p + V(k * 6, -3.4 + math.sin(ph * math.tau + i) * .8, -1); s.group(); s.ell(m('bc'[i % 2]), (p + q) / 2, (4, 1.9, 1), rz(k * -30))
    return s, m
def log(seed=1, L=70, r=9):
    s = scene(24); m = Mats(**WOOD, ring='#a07a50'); b = m('bark'); s.group(2); G = s.g; s.cone(b, V(-L / 2, r * .8, 0), V(L / 2, r * .9, 0), r, r * .92); s.box(b, V(L / 2 + r + 1, r, 0), (r + 1, r * 2, r * 2), op=1); s.cone(b, V(-L * .1, r, 0), V(-L * .16, r * 2.7, -4), 3.4, 2); s.group(); e = s.g; s.ell(m('ring'), V(L / 2 + .2, r * .9, 0), (1.4, r * .86, r * .86)); s.group(); s.ell(m('dark'), V(L / 2 + 1.4, r * .9, 0), (1, r * .5, r * .5))
    s.tex.append(({G}, both(lambda p, n, mt: np.where(h2(np.floor(p[:, 0] / 9 + np.floor(p[:, 1] / 2.4) * .3), np.floor((p[:, 1] + p[:, 2] * .5) / 2.4)) < .3, -1, 0), topcover(m('moss'), .7)))); return fin(s, m, 120, 60, 60, 46)
def eyes_(k, col=dict(c='#ffd24a', flat=True)):
    s = scene(0, 0); m = Mats(a=col, b=dict(c='#1a0c08', flat=True)); [(s.group(), s.ell(m('a'), V(x, 0, 0), (3.2, max(.5, 2.7 * k), 1), rz(-x * 2.4)), s.group(), s.ell(m('b'), V(x, 0, -1), (.7, 2.0 * k, 1))) for x in (-5.4, 5.4)]; return s, m
def leaf(ph, col): s = scene(0, 0); m = Mats(a=col, b=hexc(mixc(col, '#2a1810', .5))); s.group(); R = ry(ph * 360) @ rx(35 + 30 * math.sin(ph * math.tau)) @ rz(ph * 360); s.ell(m('a'), V(0, 0, 0), (4.4, 2.3, .6), R); s.cone(m('b'), R @ V(-6, 0, 0), R @ V(3, 0, 0), .6, .4); return s, m

# ---- cavern -----------------------------------------------------------------------------------------------------------------------------------------------------
def spike(seed, h, r, col='#5a4a68', down=False, S=1.0, n=1, wet=None):
    """stalagmite or stalactite: dripstone with uneven rings"""
    rnd = random.Random(seed); s = scene(20, 4, S=S); m = Mats(a=col, w=wet or hexc(mixc(col, '#c0a8d8', .4))); s.group(4); G = s.g; f = -1 if down else 1
    for j in range(n):
        x0 = 0 if j == 0 else rnd.uniform(-1.5, 1.5) * r; hh = h if j == 0 else h * rnd.uniform(.35, .62); rr = r if j == 0 else r * rnd.uniform(.5, .7); k = 7; lx = rnd.uniform(-.06, .06) * hh; ps = [V(x0 + lx * (i / k) ** 2, f * (hh * i / k - 4), rnd.uniform(-1, 1) - (6 if j else 0)) for i in range(k + 1)]; rs = [max(.5, rr * ((1 - i / k) ** 1.25 * (1 + .12 * math.sin(i * 2.6 + seed + j)) + .02)) for i in range(k + 1)]; s.chain(m('a'), ps, rs)
        if not down: [s.ell(m('a'), V(x0 + rnd.uniform(-1, 1) * rr, 0, rnd.uniform(-.6, .6) * rr), (rr * .8, rr * .35, rr * .7)) for _ in range(3)]
    s.tex.append(({G}, lambda p, n_, mt: np.where((p[:, 1] * f + 3 * np.sin(p[:, 0] * .4 + p[:, 2] * .3)) % 11 < 1.6, -1, np.where(h2(np.floor(p[:, 0] / 3 + p[:, 2] / 4), 0 * p[:, 0], seed) > .86, -3, 0)))); w = int(r * 6 * S) + 30; H = int(h * S) + 40; return fin(s, m, w, H, w // 2, (12 if down else H - 14))
def crystals(seed, h=46, n=6, col='#e0447a', k=0, S=1.0, base='#4a3c58', spread=1.0):
    """a cluster of sharp six-sided crystals; k = how brightly it is glowing (-1 .. 1)"""
    rnd = random.Random(seed); s = scene(24, 9, S=S); c = lambda t: hexc(mixc(mixc(col, '#1a0820', max(0, -t)), '#ffffff', max(0, t))); m = Mats(a=dict(ramp=[c(-.62 + k * .12), c(-.34 + k * .16), c(-.05 + k * .2), c(.24 + k * .2), c(.62 + k * .2)]), b=base); m.add('stone', base)
    for i in range(n):
        t = (i - (n - 1) / 2) / max(1, (n - 1) / 2); L = h * (1 - abs(t) * .5) * rnd.uniform(.72, 1.05); r = L * .13 + 1.2; d = norm(V(t * .62 * spread, 1, rnd.uniform(-.35, .2))); F = frame_from(d, V(.1, .2, 1)); o = V(t * n * 2.6 * spread, -3, rnd.uniform(-5, 5)); a0 = rnd.uniform(0, 1); ring = [(math.cos(a0 + j * math.tau / 6), math.sin(a0 + j * math.tau / 6)) for j in range(6)]; q = lambda x, u: o + F @ V(x, u[0] * r, u[1] * r)
        for j in range(6): s.group(); u, v = ring[j], ring[(j + 1) % 6]; s.quad(m('a'), q(0, u), q(0, v), q(L * .78, v), q(L * .78, u), .3); s.tri(m('a'), q(L * .78, u), q(L * .78, v), o + d * L, .3)
    [rock(s, m, (x, -1, -7 + (j % 2) * 3), 6 * min(1, h / 40) * rnd.uniform(.8, 1.2), seed + j) for j, x in enumerate((-n * 2.6 * spread, 0, n * 2.6 * spread))]; w = int(h * 3 * S) + 40; H = int(h * 1.3 * S) + 30; return rend(s, m, w, H, w // 2, H - 12, ink=.8), w // 2, H - 12
def mine(seed=1):
    s = scene(26); m = Mats(w='#7a5638', iron='#5a5468', dark='#0d0a12'); w = m('w'); s.group(); s.ell(m('dark'), V(0, 34, 26), (40, 48, 6)); s.group(); s.box(m('dark'), V(0, 30, 24), (36, 44, 4)); gs = set()
    for z in (-6, 14):
        for x in (-34, 34): s.group(); gs.add(s.g); box(s, w, x - 5, -6, z - 4.5, x + 5, 78, z + 4.5, 1.2)
        s.group(); gs.add(s.g); s.box(w, V(0, 82, z), (47, 5.6, 5.4), rz(1.6), 1.2); s.group(); [s.box(w, V(x * 25, 68, z), (12, 2.6, 2.8), rz(x * -45), .8) for x in (-1, 1)]
    s.group(); gs.add(s.g); s.box(w, V(4, 50, -9), (46, 3.6, 2), rz(-22), .6)
    for i in range(5): s.group(); s.box(w, V(0, -1.5, -8 - i * 9), (18, 1.6, 2.6), np.eye(3), .5)
    s.group(); [s.cone(m('iron'), V(x, 1, 16), V(x, 1, -52), 1.4) for x in (-12, 12)]; s.tex.append((gs, planks(3.2, seed))); return fin(s, m, 170, 150, 80, 118)
def cart(seed=1):
    s = scene(30); m = Mats(iron='#6a6478', w='#7a5638', dark='#2a2434', ore='#e0447a', stone='#5a4a68'); s.group(); G = s.g; b = [V(-17, 8, -10), V(17, 8, -10), V(17, 8, 10), V(-17, 8, 10)]; t = [V(-23, 30, -14), V(23, 30, -14), V(23, 30, 14), V(-23, 30, 14)]; [s.quad(m('iron'), b[i], b[(i + 1) % 4], t[(i + 1) % 4], t[i], 1) for i in range(4)]; s.group(); [s.cone(m('dark'), t[i], t[(i + 1) % 4], 1.7) for i in range(4)]
    for i in range(5): rock(s, m, (-14 + i * 7, 29 + (i % 2) * 3, 0), 7, i)
    s.group(); [s.cone(m('iron'), V(x, 5, z), V(x, 5, z + 2), 5.4) for x in (-11, 11) for z in (-13, 10)]; s.group(); [s.ell(m('dark'), V(x, 5, -14), (2, 2, 2.4)) for x in (-11, 11)]; s.tex.append(({G}, lambda p, n, mt: np.where(np.floor(p[:, 0] + 40) % 11 == 0, -2, 0))); return fin(s, m, 80, 64, 40, 52)

# ---- street -----------------------------------------------------------------------------------------------------------------------------------------------------
HOUSE = [dict(wall='#6a6488', trim='#8a84a4'), dict(wall='#587078', trim='#7e969a'), dict(wall='#7d5a62', trim='#a08088'), dict(wall='#5c6a58', trim='#84927c')]
def house_mats(i, **kw): return Mats(**HOUSE[i], roof='#363750', roof2='#484a68', dark='#14131d', glass='#2c3a52', lit=dict(c='#f2bd55', flat=True), green=dict(c='#7fd68c', flat=True), who=dict(c='#3a2226', flat=True), wood='#8c6c4c', door='#6e3434', brick='#6a4a4e', iron='#3c3e54', **kw)
def window(s, m, x, y, z, w, h, kind='dark', arch=False, tilt=0):
    """window on a wall facing the street. z = the wall's front"""
    t = m('trim'); s.group(); box(s, t, x - 2, y - 2, z - 1.5, x + w + 2, y + h + (0 if arch else 2), z + 1, .4); arch and s.ell(t, V(x + w / 2, y + h, z - .2), (w / 2 + 2, w / 2 + 2, 1.4)); box(s, t, x - 3.4, y - 3.6, z - 3, x + w + 3.4, y - 1.6, z + 1, .4)
    p = m({'lit': 'lit', 'green': 'green'}.get(kind, 'dark')); s.group(); box(s, p, x, y, z - 2.1, x + w, y + h, z, .2); arch and s.ell(p, V(x + w / 2, y + h, z - 1), (w / 2, w / 2, 1.3))
    if kind == 'lit': s.group(.6); s.ell(m('who'), V(x + w / 2, y + h * .58, z - 2.2), (w * .2, w * .24, .6)); s.ell(m('who'), V(x + w / 2, y + h * .12, z - 2.2), (w * .36, h * .3, .6))
    if kind == 'dark': s.group(); s.tri(m('glass'), V(x, y + h, z - 2.4), V(x + w * .7, y + h, z - 2.4), V(x, y + h * .35, z - 2.4), .2); s.tri(m('glass'), V(x + w, y, z - 2.4), V(x + w, y + h * .4, z - 2.4), V(x + w * .4, y, z - 2.4), .2)
    s.group(); box(s, t, x + w / 2 - .6, y, z - 3, x + w / 2 + .6, y + h + (w * .45 if arch else 0), z - 2, .1); box(s, t, x, y + h * .52, z - 3, x + w, y + h * .52 + 1.2, z - 2, .1)
    if kind == 'board':
        for k in range(3): s.group(); s.box(m('wood'), V(x + w / 2, y + h * (.18 + .32 * k), z - 3.8), (w / 2 + 4.5, 2.5, .8), rz((7, -11, 5)[k]), .3)
    if kind == 'shut': s.group(); G = s.g; s.box(m('roof2'), V(x + w + 6, y + h / 2 - 1.5, z - 2), (4.2, h / 2 + 1, .9), rz(-7), .3); s.tex.append(({G}, rows(1, 3)))
def door3(s, m, x, z, open_=False, y=6, w=15, h=32):
    s.group(); box(s, m('trim'), x - 2.4, y, z - 1.6, x + w + 2.4, y + h + 2.4, z + 1, .4); s.group(); box(s, m('dark' if open_ else 'door'), x, y, z - 2.3, x + w, y + h, z, .3)
    if open_: s.group(); s.quad(m('door'), V(x, y, z - 2), V(x + 6, y, z - 11), V(x + 6, y + h, z - 11), V(x, y + h, z - 2), .7)
    else: s.group(); [box(s, m('dark'), x + 2.6, y + a, z - 2.7, x + w - 2.6, y + b, z - 2, .2) for a, b in ((3, 12), (15, 28))]; s.group(); s.ell(m('lit'), V(x + w - 2, y + 14, z - 3.2), (1.1,) * 3)
def chimney(s, m, x, y, z, h): s.group(); G = s.g; box(s, m('brick'), x - 6, y, z - 5, x + 6, y + h, z + 5, .4); s.group(); box(s, m('brick'), x - 7.6, y + h - 4, z - 6.6, x + 7.6, y + h, z + 6.6, .4); s.tex.append(({G}, bricks(6, 4, 2)))
def roof_tex(seed): return both(bricks(6, 5, seed, .26, .1))
def house(i, off=()):
    """the four empty houses. off = numbers of windows whose light is out (for the flicker frames)"""
    s = scene(22, 7); m = house_mats(i); wl, tr, rf = m('wall'), m('trim'), m('roof'); k = [0]
    def wn(x, y, z, w, h, kind, arch=False):
        if kind in ('lit', 'green'): kind = 'dark' if k[0] in off else kind; k[0] += 1
        window(s, m, x, y, z, w, h, kind, arch)
    def body(x0, x1, z0, z1, y0, y1): s.group(); box(s, wl, x0, y0, z0, x1, y1, z1, .4); s.tex.append(({s.g}, planks(5, i + 1))); [(s.group(), box(s, tr, x - 1.4, y0, z0 - 1, x + 1.4, y1, z0 + 1.4, .3)) for x in (x0, x1)]
    def rtx(g): s.tex.append(({g}, roof_tex(i)))
    if i == 0:
        body(-66, 40, -24, 40, -6, 128); chimney(s, m, 14, 150, 10, 40); rtx(gable_x(s, rf, -66, 40, -24, 40, 128, 48, 6, 1.4, wl)); body(-38, 0, -30, 0, 120, 150); rtx(gable(s, rf, -38, 0, -30, 4, 150, 24, 4, 1.2, wl)); body(34, 72, -36, 6, -6, 152); s.group(); box(s, tr, 30, 150, -40, 76, 154, 10, .5); rtx(spire(s, rf, 53, 154, -15, 20, 62, 3)); s.group(); s.cone(m('iron'), V(53, 214, -15), V(53, 232, -15), .9); s.cone(m('iron'), V(47, 226, -15), V(59, 226, -15), .8)
        wn(46, 104, -36, 14, 26, 'green', True); wn(-26, 126, -30, 14, 16, 'lit', True); wn(-54, 86, -24, 16, 26, 'shut'); wn(4, 86, -24, 16, 26, 'dark'); wn(46, 52, -36, 14, 24, 'board'); wn(-56, 24, -24, 14, 26, 'board'); wn(6, 24, -24, 16, 26, 'dark'); door3(s, m, -26, -24, True)
        s.group(); s.box(rf, V(-16, 64, -40), (56, 1.6, 17), rz(-1.8) @ rx(-14), .5); rtx(s.g); s.group(); box(s, tr, -72, 2, -56, 32, 6, -24, .5); [(s.group(), s.cone(tr, V(x, 5, -52), V(x, 60 - x * .03, -52), 1.9)) for x in (-68, -36, 0, 28)]; s.group(); box(s, tr, -68, 20, -53, -38, 22, -51, .3); [s.cone(tr, V(-64 + 5 * q, 6, -52), V(-64 + 5 * q, 20, -52), .8) for q in range(6)]
    if i == 1:
        s.place(rz(-3.2), V(0, 0, 0)); body(-46, 46, -26, 30, -6, 140); chimney(s, m, -26, 150, 6, 52); g = gable(s, rf, -46, 46, -26, 30, 140, 74, 7, 1.4, wl); rtx(g); s.group(); s.box(m('dark'), V(28, 170, -6), (12, 1.8, 13), rz(-58), 1); [(s.group(), s.box(m('wood'), V(29.4, 171, -15 + q * 9), (14, 1.2, 1.3), rz(-58), .3)) for q in range(3)]
        wn(-8, 150, -27, 15, 18, 'dark', True); wn(-36, 94, -26, 18, 28, 'board'); wn(16, 94, -26, 18, 28, 'lit'); wn(-38, 28, -26, 18, 28, 'dark'); door3(s, m, 10, -26); s.group(); s.box(rf, V(18, 52, -34), (16, 1.4, 9), rx(-24), .4); s.group(); [s.cone(m('wood'), V(x, 40, -27), V(x, 50, -40), 1) for x in (4, 32)]
    if i == 2:
        body(-100, 100, -16, 40, -6, 146); [chimney(s, m, x, 160, 16, 44) for x in (-70, 66)]; rtx(gable_x(s, rf, -100, 100, -16, 40, 146, 46, 6, 1.4, wl)); s.group(); [s.cone(m('iron'), V(-34 + q * 8.5, 188, 12), V(-34 + q * 8.5, 202, 12), .8) for q in range(9)]; s.cone(m('iron'), V(-36, 200, 12), V(36, 200, 12), .9)
        for x in (-66, 66): body(x - 28, x + 28, -34, 0, -6, 160); rtx(gable(s, rf, x - 28, x + 28, -34, 6, 160, 62, 5, 1.4, wl)); s.group(); s.cone(m('iron'), V(x, 222, -38), V(x, 238, -38), .9); s.group(); s.ring(tr, V(x, 184, -34.6), V(0, 0, 1), 9.6, 1.4); s.group(); lit = x > 0; s.ell(m('lit' if lit and 9 not in off else 'dark'), V(x, 184, -35.6), (7, 7, 1.3)); s.group(); [s.cone(tr, V(x + a * 7, 184 + b * 7, -37), V(x - a * 7, 184 - b * 7, -37), .6) for a, b in ((1, 0), (0, 1))]
        for x, y, q in ((-88, 100, 'dark'), (-62, 100, 'green'), (48, 100, 'board'), (72, 100, 'dark'), (-88, 28, 'board'), (-62, 28, 'board'), (48, 28, 'lit'), (72, 28, 'dark')): wn(x, y, -34, 14, 32, q, True)
        wn(-9, 100, -16, 18, 28, 'shut'); s.group(); box(s, tr, -26, -4, -46, 26, 5, -16, .5); door3(s, m, -8, -16, True); rtx(gable(s, rf, -24, 24, -44, -16, 60, 20, 4, 1.3, tr)); [(s.group(), s.cone(tr, V(x, 5, -42), V(x, 60, -42), 2.8, 2.4)) for x in (-21, 21)]
    if i == 3:
        body(-64, 62, -24, 36, -6, 84); chimney(s, m, 36, 100, 10, 40); g = gable_x(s, rf, -64, 62, -24, 36, 84, 46, 7, 1.4, wl); s.k = 0; s.box(m('dark'), V(12, 134, 0), (17, 15, 26), rz(14), 2, op=1); s.box(m('dark'), V(20, 116, -14), (9, 9, 12), rz(40), 1, op=1); rtx(g); [(s.group(), s.box(m('wood'), V(4 + q * 9, 112, -8), (1.3, 15, 1.3), rx(42) @ rz(8 * q - 8), .3)) for q in range(3)]
        wn(-52, 32, -24, 24, 24, 'board'); wn(32, 32, -24, 20, 24, 'green'); door3(s, m, -10, -24); s.group(); s.box(rf, V(-3, 52, -34), (16, 1.4, 11), rz(5) @ rx(-22), .4); rtx(s.g); s.group(); [s.cone(tr, V(x, 0, -42), V(x, 48 + (x > 0) * 2, -42), 1.6) for x in (-15, 10)]
    w = (230, 170, 290, 210)[i]; return s, m, w, 260, w // 2, 246
def street_lamp(on=True, h=128):
    s = scene(24); m = Mats(iron='#4c4e66', lit=dict(c='#ffe2a0' if on else '#4a4650', flat=on), dark='#2a2a3a'); i = m('iron'); s.group(1); s.cone(i, V(0, -3, 0), V(0, 12, 0), 4.6, 3); s.cone(i, V(0, 10, 0), V(0, h, 0), 2, 1.5); s.ell(i, V(0, 13, 0), (3.6, 1.6, 3.6)); s.ell(i, V(0, h * .72, 0), (2.8, 1.4, 2.8)); s.chain(i, [V(0, h, 0), V(3, h + 9, 0), V(12, h + 12, 0), V(22, h + 9, 0)], [1.5] * 4); s.group(); s.cone(i, V(22, h + 8, 0), V(22, h + 2, 0), 1.6, 7.4); s.box(i, V(22, h - 7, 0), (12, 6.4, 12), op=1); s.group(); s.ell(m('lit'), V(22, h - 1, 0), (4.4, 4, 4.4)); return s, m
def pole(h=210):
    s = scene(24); m = Mats(w='#57465a', iron='#6a6c84'); s.group(); G = s.g; s.cone(m('w'), V(0, -4, 0), V(0, h, 0), 3.6, 2.8); [s.box(m('w'), V(0, y, 0), (w, 1.9, 1.9), np.eye(3), .4) for y, w in ((h - 10, 24), (h - 26, 18))]; s.group(); [s.cone(m('iron'), V(x, y, 0), V(x, y + 4.4, 0), 1.3) for y, w in ((h - 8, 21), (h - 24, 15)) for x in (-w, -w * .5, w * .5, w)]; s.group(1); s.cone(m('iron'), V(7, h - 50, -3), V(7, h - 36, -3), 4.4); s.tex.append(({G}, grain(4))); return fin(s, m, 80, h + 40, 40, h + 16)
def pickets(seed, x0, x1, h=34):
    rnd = random.Random(seed); s = scene(0, 7); m = Mats(a='#a8a4b8', b='#8f8ba2', c='#7c7890'); w = x1 - x0
    for y in (10, 24): s.group(); s.box(m('c'), V(w / 2, y, 2), (w / 2, 1.5, .9), rz(rnd.uniform(-.7, .7)), .3)
    x = 4
    while x < w - 3:
        if rnd.random() > .10: s.group(); t = rnd.uniform(-2, 2) if rnd.random() > .16 else rnd.uniform(-13, 13); R = rz(t); H = h * rnd.uniform(.84, 1.06); M = m('aab'[rnd.randrange(3)]); s.box(M, V(x, 0, 0) + R @ V(0, H / 2 - 2, 0), (2.7, H / 2, .9), R, .3); q = lambda a, b: V(x, 0, 0) + R @ V(a, b, 0); s.tri(M, q(-2.7, H - 2.2), q(2.7, H - 2.2), q(0, H + 3.6), .8)
        x += 8
    s.tex.append((set(range(1, s.g + 1)), lambda p, n, mt: np.where(h2(np.floor(p[:, 0] / 2), np.floor(p[:, 1] / 9), seed) < .14, -1, 0))); return fin(s, m, w + 40, 60, 20, 50)
def letterbox():
    s = scene(30); m = Mats(w='#8c6c4c', a='#7a8096', r='#b0404a', d='#1c1a24'); s.group(); s.cone(m('w'), V(0, -2, 0), V(1, 22, 0), 1.9); s.group(); s.cone(m('a'), V(-6, 27, 0), V(8, 28, 0), 5.2); s.group(); s.ell(m('d'), V(13, 28, 0), (1, 3.6, 3.6)); s.group(); box(s, m('r'), -3, 29, -6.6, -1, 37, -5.6, .2); box(s, m('r'), -3, 34, -6.6, 3, 37, -5.6, .2); return fin(s, m, 50, 60, 25, 48)
def bin_():
    s = scene(24); m = Mats(a='#7c8296', d='#3a3c4e'); s.group(); G = s.g; s.cone(m('a'), V(0, 3, 0), V(0, 20, 0), 8, 9); s.box(m('a'), V(0, -6, 0), (14, 6, 14), op=1); s.box(m('a'), V(0, 29, 0), (14, 6, 14), op=1); s.group(); s.ell(m('a'), V(1, 24, 0), (10.6, 2.8, 10.6), rz(8)); s.ring(m('d'), V(1, 27.4, 0), V(0, 0, 1), 2.4, .8); s.tex.append(({G}, lambda p, n, mt: np.where(np.floor(p[:, 1]) % 6 == 0, -1, 0))); return fin(s, m, 40, 50, 20, 40)

# ---- inferno ----------------------------------------------------------------------------------------------------------------------------------------------------
HELL = dict(rock='#5a2c30', dark='#2a1216', bone='#c0a184', hole='#200c10', hot=dict(c='#ffd45c', flat=True), lava=dict(c='#ff8a24', flat=True), red=dict(c='#d8401c', flat=True), stone='#5a2c30', iron='#4c3a44')
def volcano(seed, h, r, ph=0, streams=3, col='#6a2c2c'):
    """lava runs down in bands that move with ph"""
    rnd = random.Random(seed); s = scene(20, 5); m = Mats(**{**HELL, 'rock': col}); a = m('rock'); s.group(h * .16); G = s.g; n = 6; prof = lambda t: r * ((1 - t) ** 1.5 * .84 + .17); [s.cone(a, V(0, h * i / n, 0), V(0, h * (i + 1) / n, 0), prof(i / n), prof((i + 1) / n)) for i in range(n)]
    for i in range(11): t = i / 11 * math.tau + rnd.uniform(-.2, .2); u = V(math.cos(t), 0, math.sin(t)); k = rnd.uniform(.2, .55); s.chain(a, [u * prof(k) + V(0, h * k, 0), u * prof(k * .5) * 1.05 + V(0, h * k * .5, 0), u * prof(0) * 1.12], [r * .05, r * .10, r * .15])
    s.box(a, V(0, h + r * .5, 0), (r, r * .5, r), op=1); s.ell(m('hot'), V(0, h + r * .01, 0), (r * .15, r * .06, r * .15), op=1); s.group(); s.ell(m('hot'), V(0, h - r * .02, 0), (r * .14, r * .02, r * .14)); A = [(-1.57 + (i - (streams - 1) / 2) * 1.0 + rnd.uniform(-.15, .15), rnd.uniform(.05, .5), rnd.uniform(0, 6)) for i in range(streams)]; L = [m('hot'), m('lava'), m('red')]
    def flow(p, n_, mt):
        t = np.arctan2(p[:, 2], p[:, 0]); R_ = np.hypot(p[:, 0], p[:, 2]); y = p[:, 1] / h; o = mottle(max(6, h * .09), seed, .22, .06)(p, n_, mt)
        for t0, end, q in A:
            d = np.abs(np.angle(np.exp(1j * (t - t0 - .13 * np.sin(y * 9 + q) - .06 * np.sin(y * 23 + q))))) * R_; w = 1.6 + r * .022 * (1.4 - y); b = (y * 9 + ph + .25 * np.sin(q + y * 5)) % 1; c = np.where(d < w * .5, np.where(b < .5, L[0], L[1]), np.where(d < w, np.where(b < .7, L[1], L[2]), L[2])); o = np.where((d < w * 1.35) & (y > end), c, o)
        return o
    s.tex.append(({G}, flow)); w = int(r * 2.5) + 20; H = int(h * 1.25) + 24; return rend(s, m, w, H, w // 2, H - 10, out=None), w // 2, H - 10
def obsidian(seed, h, r, S=1.0, glow_=True, col='#4a2a38'):
    rnd = random.Random(seed); s = scene(24, S=S); m = Mats(**{**HELL, 'rock': col}); g = set()
    for i in range(4):
        L = h * (1 if i == 0 else rnd.uniform(.3, .7)); x = 0 if i == 0 else rnd.uniform(-1.6, 1.6) * r; rr = r * (1 if i == 0 else .6); d = norm(V(rnd.uniform(-.2, .2) + x / r * .12, 1, rnd.uniform(-.1, .1))); F = frame_from(d, V(.1, .2, 1)); o = V(x, -5, -i * 2.5); a0 = rnd.uniform(0, 1); q = lambda t, j, k: o + F @ V(t * L, math.cos(a0 + j * math.tau / 5) * rr * k, math.sin(a0 + j * math.tau / 5) * rr * k); ks = (1, .72, .34)
        for j in range(5): s.group(); g.add(s.g); s.quad(m('rock'), q(0, j, 1), q(0, j + 1, 1), q(.38, j + 1, .72), q(.38, j, .72), .4); s.quad(m('rock'), q(.38, j, .72), q(.38, j + 1, .72), q(.74, j + 1, .34), q(.74, j, .34), .4); s.tri(m('rock'), q(.74, j, .34), q(.74, j + 1, .34), o + d * L, .4)
    if glow_: s.tex.append((g, lambda p, n, mt: np.where(np.abs(p[:, 0] + 3 * np.sin(p[:, 1] * .23 + seed) + 1.6 * np.sin(p[:, 1] * .7)) < .95 * (1 - p[:, 1] / h * 1.5), m('lava'), np.where((p[:, 1] < h * .05), -1, 0))))
    w = int(r * 8 * S) + 30; H = int(h * 1.2 * S) + 30; return fin(s, m, w, H, w // 2, H - 14)
def flame(s, m, x, y, z, h, r, ph, seed=0):
    for M, k, al in (('red', 1, 150), ('lava', .72, 196), ('hot', .42, 232)):
        s.group(r * .5); s.thin = {**getattr(s, 'thin', {}), s.g: al}
        for j in range(4): a = j * 1.57 + seed; q = (ph + j * .27) % 1; L = h * k * (.62 + .38 * math.sin(math.tau * (ph + j * .25) + seed)); b = V(x + math.cos(a) * r * .42 * k, y, z + math.sin(a) * r * .3 * k - (1 - k) * r * 1.1); s.chain(m(M), [b, b + V(math.sin(math.tau * (ph + j * .3)) * r * .3, L * .5, 0), b + V(math.sin(math.tau * (ph + .3 + j * .3)) * r * .5, L, 0)], [r * .62 * k, r * .42 * k, .4])
def brazier(ph=0, h=74, seed=1, bare=False):
    """a horned stone idol holding a bowl of fire"""
    s = scene(24); m = Mats(**HELL); st, b = m('stone'), m('bone'); s.group(); G = s.g; box(s, st, -15, -5, -13, 15, 7, 13, .9); s.group(); box(s, st, -9, 6, -8, 9, h * .5, 8, 1); s.group(2.5); s.ell(st, V(0, h * .64, -1), (12, 13, 11)); s.group(2); s.ell(st, V(0, h * .56, -9), (7, 5, 4.4)); s.group(); [s.ell(m('hole'), V(x, h * .67, -11), (3.2, 2.4, 2), rz(-x * 4)) for x in (-5, 5)]; [s.ell(m('hot'), V(x, h * .665, -12.6), (1.4, 1.1, .8)) for x in (-5, 5)]; s.ell(m('hole'), V(0, h * .53, -12.6), (4.8, 1.6, 1.4)); s.group(); [s.cone(b, V(x, h * .55, -13), V(x, h * .49, -13.6), 1, .3) for x in (-3, 0, 3)]
    s.group(1); [s.chain(b, [V(x * 9, h * .72, 0), V(x * 18, h * .76, 0), V(x * 21, h * .92, 0), V(x * 17, h * 1.06, 0)], [4, 3.2, 2.2, .5]) for x in (-1, 1)]; s.group(); s.cone(m('iron'), V(0, h * .82, 0), V(0, h * .95, 0), 5, 11); s.box(m('iron'), V(0, h * .95 + 14, 0), (20, 9, 20), op=1); s.group(); s.ring(m('iron'), V(0, h * 1.02, 0), V(0, 1, 0), 13.6, 1.7); flame(s, m, 0, h * 1.03, 0, 30, 9, ph, seed); s.tex.append(({G, G + 1}, bricks(11, 7, seed))); return s, m
def hangchain(seed, L=130, ph=0, cage=True):
    s = scene(24, 0); m = Mats(**HELL); a = math.sin(ph * math.tau) * 3.2; R = rz(a); n = int(L / 7); q = lambda y, x=0, z=0: R @ V(x, -y, z)
    for i in range(n): s.group(); s.ring(m('iron'), q(i * 7 + 3), (R @ V(0, 0, 1)) if i % 2 else (R @ V(1, 0, 0)), 3.6, 1.05); s.ell(m('iron'), q(i * 7 + 3), (1.9, 2.0, 3) if i % 2 else (3, 2.0, 1.9), R, op=1)
    if cage:
        s.group(1); s.ell(m('iron'), q(L + 4), (9, 3, 9), R); s.group(); [s.chain(m('iron'), [q(L + 5, math.cos(t) * 8, math.sin(t) * 8), q(L + 16, math.cos(t) * 12, math.sin(t) * 12), q(L + 38, math.cos(t) * 11, math.sin(t) * 11)], [1] * 3) for t in np.arange(8) / 8 * math.tau]; s.group(); s.ell(m('iron'), q(L + 38), (12, 2, 12), R); s.group(); [s.ring(m('iron'), q(y), R @ V(0, 1, 0), 12.6, 1.1) for y in (L + 17,)]; skull(s, m, q(L + 31, 0, 0), 5, R); [bone(s, m, q(L + 35, -7, -3), q(L + 34, 6, 3), 1.1)]
    return s, m
def lavafall(ph, w=26, h=150, seed=1):
    rnd = random.Random(seed); s = scene(20); m = Mats(**HELL); s.group(6); G = s.g; [s.cone(m('rock'), V(x * (w * .72) + rnd.uniform(-2, 2), -4, 4), V(x * (w * .55) + rnd.uniform(-3, 3), h * rnd.uniform(.9, 1.05), 6), w * .52, w * .30) for x in (-1, 1)]; s.box(m('rock'), V(0, h * .5, 12), (w * .6, h * .5, 6), rd=3); s.group(2); F = s.g; s.box(m('lava'), V(0, h * .5 - 4, 1), (w * .33, h * .47, 4), rd=2); s.ell(m('lava'), V(0, h * .97, 0), (w * .4, 6, 7)); s.group(3); P = s.g; s.ell(m('lava'), V(0, 0, -7), (w * .95, 3.4, 12))
    def fall(p, n, mt): c = np.floor(p[:, 0] / 3.4); v = (p[:, 1] / 44 + ph + h2(c, 0 * c, seed)) % 1; return np.where(v < .34, m('hot'), np.where(v < .8, m('lava'), m('red')))
    def pool(p, n, mt): d = (np.hypot(p[:, 0], (p[:, 2] + 4) * 1.8) / 9 - ph) % 1; return np.where(d < .4, m('hot'), np.where(d < .8, m('lava'), m('red')))
    s.tex += [({G}, both(mottle(7, seed, .25, .06), rows(1, 13, seed, 3))), ({F}, fall), ({P}, pool)]; return s, m

# ---- fallen heaven ------------------------------------------------------------------------------------------------------------------------------------------------
MARBLE = dict(stone='#8f909c', dark='#3c3d48', gold='#8a7440', hole='#1a1a22', red=dict(c='#d82c20', flat=True))
def redcracks(seed, w=.035, cell=16):      # corruption: thin red lines eating into the marble
    from outfits import _n3
    return lambda p, n, mt: np.where((np.abs(_n3(p, cell, seed) - .5) < w) & (_n3(p, cell * 1.7, seed + 4) > .52), 1, 0)
def marble(s, m, G, seed, amt=.035):
    rc = redcracks(seed, amt); mo = mottle(9, seed, .16, .08); r = m('red')
    def f(p, n, mt): a = rc(p, n, mt); return np.where(a > 0, r, mo(p, n, mt))
    s.tex.append((set(G), f))
def heaven_arch(seed=1, R_=52, H=96, gone=(), one_leg=False, S=1.0, w=11):
    """a tall arch of white marble, half fallen"""
    s = scene(22, 8, S); m = Mats(**MARBLE); st = m('stone'); gs = []; rnd = random.Random(seed)
    for i, x in enumerate((-R_, R_)):
        h = H if not (one_leg and i) else H * .42
        s.group(); gs.append(s.g); box(s, st, x - w - 5, -5, -w - 5, x + w + 5, 8, w + 5, .9); s.group(); gs.append(s.g); s.cone(st, V(x, 8, 0), V(x, h, 0), w, w * .88); [s.cone(st, V(x + math.cos(a) * w * 1.02, 9, math.sin(a) * w * 1.02), V(x + math.cos(a) * w * .9, h, math.sin(a) * w * .9), 1.3) for a in [k / 9 * math.tau for k in range(9)]]
        if one_leg and i: s.box(st, V(x + 6, h + 4, 0), (w * 1.6, 9, w * 2), rz(30), .5, op=1); continue
        s.group(); s.ring(m('gold'), V(x, h - 5, 0), V(0, 1, 0), w * 1.0, 1.8); s.group(); gs.append(s.g); box(s, st, x - w - 4, h, -w - 4, x + w + 4, h + 8, w + 4, .9)
    n = 13
    for i in range(n):
        if i in gone or (one_leg and i > 6): continue
        a = math.pi * (1 - (i + .5) / n); s.group(); gs.append(s.g); s.box(st, V(math.cos(a) * (R_ + 2), H + 8 + math.sin(a) * (R_ + 2), 0), (8.2 + (R_ - 52) * .12, 7.4, w * .95), rz(math.degrees(a) + rnd.uniform(-2, 2)), .9)
    for i in range(5): rock(s, m, (rnd.uniform(-R_, R_), 0, rnd.uniform(-24, -14)), rnd.uniform(5, 11), seed + i)
    marble(s, m, gs, seed); k = int(R_ * 2 + 80); return fin(s, m, int(k * S), int((H + R_ + 60) * S), int(k * S / 2), int((H + R_ + 40) * S))
def feather_wing(s, m, o, tip, down, side, n=9, L=34, w=4.6, gone=(), bend=.5):
    """a wing: a bone from the shoulder to the tip with long feathers hanging off it"""
    o, tip, down = V(*o), V(*tip), norm(V(*down)); s.group(1); mid = (o + tip) * .5 - down * np.linalg.norm(tip - o) * .16; s.chain(m('wing'), [o, mid, tip], [3.6, 3.8, 2.4])
    for layer, (k, q, mt) in enumerate(((1.0, 0, 'wing'), (.55, -1.6, 'wing2'))):
        for i in range(n):
            if i in gone and layer == 0: continue
            t = i / (n - 1); a = o * (1 - t) ** 2 + mid * 2 * t * (1 - t) + tip * t * t; out = norm(tip - o); d = norm(down + out * bend * (t - .15)); ln = L * k * (.62 + .5 * math.sin(math.pi * (.2 + .7 * t))); s.group(.4); s.ell(m(mt), a + d * ln * .5 + V(0, 0, side * q), (ln * .56, 1.2, w * (.86 if layer == 0 else .95)), frame_from(d, V(0, 0, 1)))
def angel(pose='slump', seed=1, S=1.0, yaw=24, col=None):
    """the dead of heaven: a grey robe, a hidden face, wings that will not open again and a halo that has gone out"""
    s = scene(yaw, 8, S); m = Mats(robe='#8b8c9a', robe2='#6d6e7c', skin='#a08f8a', hair='#a79c86', wing='#c4c5d0', wing2='#e0e1e8', halo='#8a7440', stone=MARBLE['stone'], hole='#1a1a22', steel='#7d808e', red=MARBLE['red']); G = []
    def g(sm=1.5): s.group(sm); G.append(s.g)
    def halo(c, n, r=8, half=True):
        s.group(); s.ring(m('halo'), V(*c), norm(V(*n)), r, 1.0)
        if half: s.box(m('halo'), V(*c) + V(r, 0, 0), (r * .5, 6, r * .7), op=1)
    if pose == 'slump':      # sitting against a stump of a pillar, head on the chest
        s.group(); q = s.g; s.cone(m('stone'), V(-15, -4, 6), V(-15, 46, 6), 12, 11); s.box(m('stone'), V(-10, 52, 6), (20, 9, 20), rz(22), .5, op=1); marble(s, m, [q], seed); feather_wing(s, m, (-6, 34, 8), (-40, 26, 12), (-.15, -1, 0), 1, 9, 30, gone=(3, 6)); g(3); s.cone(m('robe'), V(-3, 8, 0), V(-5, 32, 1), 9, 7); s.cone(m('robe'), V(-2, 7, 4), V(26, 7, 5), 7.6, 4.6); s.cone(m('robe'), V(-2, 7, -4), V(24, 5, -7), 7.6, 4.8); g(1); s.cone(m('robe2'), V(-3, 30, -7), V(4, 13, -13), 4, 3.4); s.ell(m('skin'), V(6, 8, -13.6), (3.6, 2.2, 2.4)); s.group(); s.ell(m('skin'), V(28, 6.4, 5), (3.4, 4.6, 2.6)); s.ell(m('skin'), V(26, 4.4, -7), (3.4, 4.4, 2.6))
        s.group(1); s.ell(m('skin'), V(1.4, 37.6, 0), (6.6, 7.4, 6.2), rz(-34)); s.group(1); s.ell(m('hair'), V(-1.4, 41, 0), (8, 7.2, 7.6), rz(-30)); s.ell(m('hair'), V(6.6, 37, -3), (3, 6.4, 4)); s.ell(m('hair'), V(6.4, 36, 3), (3, 7, 4)); feather_wing(s, m, (-7, 33, -7), (-34, 13, -30), (.25, -1, .1), -1, 9, 26, gone=(5,)); halo((24, 1.6, -22), (0, 1, .15), 8)
    elif pose == 'lie':      # face down where it fell, one broken wing still standing up like a torn sail
        feather_wing(s, m, (-4, 10, 5), (-14, 58, 14), (-1, -.42, 0), 1, 10, 32, gone=(2, 7), bend=.3); g(3); s.cone(m('robe'), V(-30, 5, 1), V(8, 8, 0), 8.6, 8.4); s.cone(m('robe'), V(-44, 3, 4), V(-26, 5, 1), 7, 7); s.group(); s.ell(m('skin'), V(-52, 2.6, 5), (5, 2.6, 2.6)); s.ell(m('skin'), V(-50, 2.4, -2), (5, 2.6, 2.6)); g(1); s.cone(m('robe2'), V(10, 8, -6), V(27, 2.4, -13), 4, 3.2); s.ell(m('skin'), V(32, 1.8, -14.6), (4, 1.6, 2.4)); s.group(1); s.ell(m('skin'), V(18, 7, 0), (7, 6, 6)); s.group(1); s.ell(m('hair'), V(17, 9, 0), (8, 6.4, 7)); s.ell(m('hair'), V(22, 3.6, -5), (7, 2.8, 5)); feather_wing(s, m, (-2, 12, -5), (-34, 5, -30), (.9, -.12, -.45), -1, 9, 24, w=4.2, gone=(4,)); halo((44, 8, 2), (.8, .5, .2), 9)
    elif pose == 'kneel':      # on its knees, held up only by its own lance
        s.group(); s.cone(m('steel'), V(20, -4, -4), V(12, 88, -2), 1.5, 1.4); s.group(); s.tri(m('steel'), V(7.5, 86, -2), V(16.5, 86, -2), V(11, 104, -2), 1.2); feather_wing(s, m, (-6, 40, 6), (-36, 34, 14), (-.2, -1, 0), 1, 10, 38, gone=(4, 5)); g(3); s.cone(m('robe'), V(-4, 6, 0), V(-1, 40, 0), 13, 7.4); s.cone(m('robe'), V(-26, 3, 0), V(-2, 8, 0), 6, 9); g(1); s.cone(m('robe2'), V(0, 38, -7), V(12, 50, -7), 4, 3.2); s.cone(m('robe2'), V(12, 50, -7), V(16.4, 56, -4), 3.2, 2.8); s.group(); s.ell(m('skin'), V(16.4, 58, -4), (3.2, 3.4, 3.4))
        s.group(1); s.ell(m('skin'), V(7, 46, 0), (6.6, 7.2, 6.2), rz(-42)); s.group(1); s.ell(m('hair'), V(5, 49.6, 0), (8, 7, 7.6), rz(-40)); s.ell(m('hair'), V(12.6, 43, 0), (3, 7.4, 6)); feather_wing(s, m, (-6, 39, -6), (-30, 20, -24), (.1, -1, .1), -1, 9, 32, gone=(2, 6)); halo((-2, 66, 0), (.3, 1, 0), 9)
    else:      # draped backwards over a fallen block, arms hanging
        s.group(); q = s.g; s.box(m('stone'), V(0, 12, 6), (30, 17, 17), rz(-4), 1); marble(s, m, [q], seed, .05); feather_wing(s, m, (4, 36, 6), (40, 30, 12), (.1, -1, 0), 1, 9, 36, gone=(6,)); g(3); s.chain(m('robe'), [V(-32, 14, -2), V(-22, 32, 0), V(-4, 37, 0), V(12, 34, 0)], [6, 7.4, 8.6, 7.4]); s.group(); s.ell(m('skin'), V(-34, 7, -2), (2.6, 5, 2.6)); g(1); s.chain(m('robe2'), [V(10, 34, -7), V(22, 25, -13), V(23, 12, -14)], [4, 3.4, 2.8]); s.group(); s.ell(m('skin'), V(23, 7, -14), (2.2, 4.4, 2.4)); s.group(1); s.ell(m('skin'), V(23, 28, -1), (6.2, 7.2, 6.2), rz(120)); s.group(1); s.ell(m('hair'), V(26, 25, -1), (6.4, 7.6, 7.2), rz(120)); s.ell(m('hair'), V(28, 16, -1), (3.4, 9, 5)); feather_wing(s, m, (2, 36, -7), (-22, 12, -30), (.35, -1, 0), -1, 9, 28, gone=(3,)); halo((42, 2, -20), (.1, 1, .3), 8)
    fold = lambda p, n, mt: np.where(np.mod(p[:, 0] * .8 + p[:, 1] * .22 + p[:, 2] * .7, 5.6) < 1.0, -1, 0); s.tex.append((set(G), fold)); k = S; return fin(s, m, int(190 * k), int(150 * k), int(95 * k), int(128 * k))
def temple(seed=1, S=1.0, n=6):
    """a far palace of heaven with its roof broken in"""
    s = scene(26, 6, S); m = Mats(**MARBLE); st = m('stone'); gs = []; rnd = random.Random(seed); w = n * 9
    s.group(); gs.append(s.g); box(s, st, -w - 8, -6, -22, w + 8, 4, 22, .6); box(s, st, -w - 3, 4, -18, w + 3, 9, 18, .6)
    for z in (16, -14):
        for i in range(n + 1): x = -w + i * 2 * w / n; h = 52 if not (z < 0 and i == n - 1) else 22; s.group(); gs.append(s.g); s.cone(st, V(x, 8, z), V(x, 8 + h, z), 3.6, 3.0)
    s.group(); gs.append(s.g); box(s, st, -w - 4, 60, -18, w - 14, 68, 18, .6); s.group(); gs.append(s.g); t = V(-w * .16, 92, 0)
    for z in (-19, 19): s.tri(st, V(-w - 6, 68, z), V(w * .55, 68, z), t + V(0, 0, z), 1.2)
    s.quad(m('dark'), V(-w - 6, 69, -19), V(-w - 6, 69, 19), t + V(0, 0, 19), t + V(0, 0, -19), 1.2); marble(s, m, gs, seed, .03); return fin(s, m, int((w * 2 + 80) * S), int(130 * S), int((w + 40) * S), int(112 * S), out=None)
def isle(seed, r=34, S=1.0, arch_=False):
    """a floating scrap of the old road"""
    s = scene(24, 8, S); m = Mats(**MARBLE); rnd = random.Random(seed); s.group(); a = s.g; box(s, m('stone'), -r, -6, -r * .5, r, 2, r * .5, 1.5); s.group(2); b = s.g; [s.cone(m('dark'), V(x, -4, 0), V(x * .5 + rnd.uniform(-4, 4), -r * (.5 + .7 * (1 - abs(x) / r)) - 6, 0), r * .30, 1.4) for x in (-r * .7, -r * .3, r * .15, r * .6)]
    if arch_: s.group(); G = s.g; s.cone(m('stone'), V(-r * .4, 2, 0), V(-r * .4, 40, 0), 5, 4.4); s.cone(m('stone'), V(r * .5, 2, 0), V(r * .5, 20, 0), 5, 4.6); marble(s, m, [G], seed)
    marble(s, m, [a], seed + 3, .05); s.tex.append(({b}, mottle(8, seed, .3, .1))); return fin(s, m, int(r * 3 * S) + 20, int((r * 2 + 90) * S), int(r * 1.5 * S) + 10, int(64 * S), out=None)
def blackhalo(r=92):
    """what is left of the light: a ring of dead gold broken in three, with something red behind it"""
    s = scene(10, -6); m = Mats(gold='#6e6150', red=dict(c='#b0241c', flat=True)); s.group(); g = s.g; n = 60
    for i in range(n):
        if i in (7, 8, 9, 10, 31, 32, 49, 50, 51): continue
        a = i / n * math.tau; b = (i + 1.15) / n * math.tau; s.cone(m('gold'), V(math.cos(a) * r, math.sin(a) * r, 0), V(math.cos(b) * r, math.sin(b) * r, 0), 5.4)
        if i % 5 == 0: s.cone(m('gold'), V(math.cos(a) * r, math.sin(a) * r, 0), V(math.cos(a) * r * (1.26 if i % 10 else 1.42), math.sin(a) * r * (1.26 if i % 10 else 1.42), 0), 4.2, .5)
    s.tex.append(({g}, redcracks(4, .05, 14) and (lambda p, n_, mt: np.where(redcracks(4, .05, 14)(p, n_, mt) > 0, m('red'), 0)))); k = int(r * 3.1); return fin(s, m, k, k, k // 2, k // 2, out=None)
def feather(ph, col='#c9cad4'):
    s = scene(0, 0); m = Mats(a=col, b='#8d8e9c'); R = rz(35 + 30 * math.sin(ph * math.tau)) @ ry(ph * 360); s.group(); s.ell(m('a'), V(0, 0, 0), (6.4, 1.9, .6), R); s.group(); s.cone(m('b'), R @ V(-8.6, 0, -.5), R @ V(5, 0, -.8), .4, .3); return s, m
