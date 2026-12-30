"""The eight stages, built from the 3D models in props3d.py. Run:  python3 stages.py [stage numbers]   (writes the pictures to art/stages; then run python3 tools/pack.py to put them in the game)
Every stage has:  sky (bg_far, slowest) -> back (bg_back, distant scenery) -> mid (bg_mid, the row behind the fighters) -> ground (bg_ground), all 960 px wide and joining up at the edges,
plus moving pieces: small frame strips with a list of places. js/bgfx.js plays them."""
import sys, os, json, time
from props5 import *
import creatures, hd, bgcore
OUTD = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'art', 'stages')
class Stage:
    def __init__(s, n): s.n, s.props, s.img = n, [], {}
    def add(s, name, fr, layer, at, fps=6, **k):
        """fr = (frames, ax, ay); at = [(x, y, phase 0..1)] in the layer's own pixels. extra: vx (drift, px/s), a (opacity), pong, every (seconds between showings) ..."""
        f, ax, ay = fr; s.img['bg_prop_%d_%s' % (s.n, name)] = sheet(f); s.props.append(dict(s='bg_prop_%d_%s' % (s.n, name), layer=layer, n=len(f), cols=cols_(f), w=f[0].width, h=f[0].height, ax=ax, ay=ay, fps=fps, at=[[round(x), round(y), round(p, 2)] for x, y, p in at], **k))
def one(r, x, y, l, **t): im = tint(r[0], *t['tint']) if 'tint' in t else r[0]; l.put(im, x - r[1], y - r[2])
def many(fn, n, w, h, ax, ay, tn=None, **k): f, a, b = anim(fn, n, w, h, ax, ay, **k); return ([tint(i, *tn) for i in f] if tn else f), a, b
def diff(frames, x, y):
    """keeps only the part that changes between a set of same-sized pictures. frame 0 is already painted on the layer"""
    A = [np.array(f).astype(int) for f in frames]; d = sum((np.abs(a - A[0]).sum(-1) > 0) for a in A[1:]) > 0; ys, xs = np.where(d); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; o = []
    for f in frames: a = np.array(f); a[~d] = 0; o.append(Image.fromarray(a, 'RGBA').crop((x0, y0, x1, y1)))
    return (o, 0, 0), x + x0, y + y0
def bat_frames(col, S=.34):
    f = []
    for i in range(6): r = creatures.bat('stand', i, 6, S, dict(skin=col, belly=col, wing=hexc(mixc(col, '#000000', .25)), wing2=hexc(mixc(col, '#000000', .45)), ear=col)); s, m, (w, h, ax, ay) = r[:3]; s.decals = []; f.append(rend(s, m, w, h, ax, ay, out=None))
    return trim(f, ax, ay)
def hills(l, seed, y, hh, col, out=None, n=9, tex=None, fog=None, fl=1.0):
    """a rolling ridge: a row of huge squashed balls; copies left and right keep the seam closed"""
    rnd = random.Random(seed); s = scene(0, 5); m = Mats(a=col, moss='#4d6248'); s.group(26); G = s.g
    for i in range(n):
        x, r, a = (i + rnd.uniform(.2, .8)) * W / n, W / n * rnd.uniform(.75, 1.15), hh * rnd.uniform(.45, 1.0) * fl
        for o in (-W, 0, W): s.ell(m('a'), V(x + o, 0, rnd.uniform(-20, 20) if 0 else (i % 3 - 1) * 16), (r, a, 46))
    if tex: s.tex.append(({G}, tex))
    im = rend(s, m, W, int(hh * 1.3) + 40, 0, int(hh * 1.3) + 10, out=out, contrast=.75); l.put(tint(im, *fog) if fog else im, 0, y - int(hh * 1.3) - 10)
THIN = [1.0]; QUIET = {1: (.30, .62, .74), 2: (.34, .60, .70), 4: (.40, .60, .74), 5: (.32, .62, .74), 6: (.30, .55, .62), 7: (.34, .70, .74), 8: (.36, .70, .74), 10: (.30, .60, .74), 11: (.34, .60, .70), 14: (.34, .55, .70), 15: (.34, .60, .70)}      # stage: how much lies about on the floor, how far its colours are apart, how strong its relief is
def spots(rnd, n, y0, y1, gap=26):
    """scattered places on the ground, never on top of each other, far ones first. (v73: far fewer of them where the picture had become too busy)"""
    p = []; t = 0; n, gap = round(n * THIN[0]), gap / max(.55, THIN[0]) ** .7
    while len(p) < n and t < 4000:
        t += 1; x, y = rnd.randrange(W), rnd.uniform(y0, y1)
        if all(min(abs(x - a), W - abs(x - a)) + abs(y - b) * 2 > gap for a, b in p): p.append((x, y))
    return sorted(p, key=lambda q: q[1])
def lip(l, col, h=5): a = np.array(l.im); a[:h, :, :3] = hx(col); a[h:h + 2, :, :3] = (a[h:h + 2, :, :3] * .7).astype(np.uint8); l.im = Image.fromarray(a, 'RGBA')
def bones(seed, S=1.0):
    rnd = random.Random(seed); s = scene(24, 18, S=S); m = Mats(bone='#a9a38f', hole='#1a1620'); k = seed % 3
    if k == 0: skull(s, m, (0, 4, 0), 5.4, rz(-8) @ ry(rnd.uniform(-20, 60)))
    if k == 1: bone(s, m, V(-9, 1, 2), V(8, 1.6, -4), 1.5); bone(s, m, V(-4, 1, -6), V(7, 1.6, 5), 1.3)
    if k == 2: s.group(.5); [s.chain(m('bone'), [V(x, 0, 6), V(x + 1, 9, 4), V(x + 2, 11, -2), V(x + 2, 6, -7)], [1.4, 1.2, 1.0, .5]) for x in (-9, -3, 3, 9)]
    return fin(s, m, 50, 40, 25, 30)
def pebble(seed, r, col): s = scene(24, 14); m = Mats(stone=col); rock(s, m, (0, r * .2, 0), r, seed, sq=.6); return fin(s, m, int(r * 5) + 8, int(r * 4) + 8, int(r * 2.5) + 4, int(r * 2.6) + 4)

def stage1():
    S = Stage(1); rnd = random.Random(1)
    f = sky(['#0d0a20', '#1c1438', '#33204f', '#4a2c62', '#5f3d70']); stars(f, rnd, 130, 210, ['#cfd2f4', '#8f8fc4', '#6a68a0', '#ffffff']); glow(f, 740, 82, [(118, '#8a86c8', .07), (84, '#9a96d4', .09), (56, '#b4b0e4', .14)]); mo = moon(36); f.put(mo, 740 - 38, 82 - 38); S.img['bg_far_1'] = f.im
    S.add('cloud1', ([cloud(3, 150, 20, '#2c2148')], 0, 0), 'far', [(60, 34, 0), (560, 22, 0)], vx=5); S.add('cloud2', ([cloud(9, 100, 15, '#3b2b5a')], 0, 0), 'far', [(330, 96, 0), (880, 118, 0)], vx=8)
    b = Layer(300); hills(b, 3, 312, 74, '#4b3566', fog=('#5f3d70', .35)); fg = ('#5a3b6c', .34)
    for x, sd, H in ((880, 24, 118),): one(fin(*dead_tree(sd, H, 5), 200, 180, 100, 160), x, 268, b, tint=('#523766', .5))
    fr = [chapel(1, lit) for lit in (True, False)]; ims = [tint(rend(s, m, 190, 230, 90, 200), *fg) for s, m in fr]
    for x, y, p in ((610, 272, .5),): b.put(ims[0], x - 90, y - 200); d, dx, dy = diff(ims, x - 90, y - 200); S.add('chapelwin%d' % (p > 0), d, 'back', [(dx, dy, p)], fps=0, flick=.36)
    hills(b, 8, 322, 60, '#3a2a54', fog=('#5a3b6c', .15)); 
    for i in range(8): x = i * 120 + rnd.randint(-22, 22); one(tomb(('round', 'cross', 'slab', 'round')[i % 4], i, rnd.randint(13, 19), rnd.uniform(-9, 9)), x, 281 + rnd.randint(-5, 4), b, tint=('#4a3262', .55))
    b.fog('#6a5288', 240, 300, .5); S.img['bg_back_1'] = b.im
    M = Layer(300); tn = ('#2a2040', .12); fe = fence()
    for i in range(10): M.put(tint(fe[0], '#46345c', .52), i * 96, 294 - 64)
    for x, k in ((0, 1), (384, 2), (576, 3)): one(pillar(56, k), x, 297, M, tint=tn)
    one(mausoleum(), 480, 296, M, tint=tn); 
    for x, k, h, t in ((70, 'round', 38, -5), (160, 'cross', 46, 4), (348, 'slab', 36, 5), (626, 'obelisk', 54, 0), (884, 'celtic', 52, -3)): one(tomb(k, x, h, t), x, 298, M, tint=tn)
    for x in (112, 300, 590, 726, 930): one(fin(*grass(x, 11, 13), 60, 40, 30, 30), x, 301, M, tint=tn)
    M.fog('#5d5080', 262, 300, .30); S.img['bg_mid_1'] = M.im
    for i, (x, sd, H, r) in enumerate(((250, 3, 236, 13), (770, 8, 262, 14))): S.add('tree%d' % i, many(lambda p: dead_tree(sd, H, r, sway=1.5, ph=p), 10, 340, 330, 170, 300, tn), 'mid', [(x, 298, 0)], fps=5)
    S.add('lamp', many(lambda p: lantern(p), 6, 50, 50, 25, 40, None), 'mid', [(444, 292, 0), (116, 299, .4)], fps=8, glow=['#ffb84a', 30, .16])
    def s_(p): s, m = scene(0, 0), Mats(a=dict(c='#4fd8b0', flat=True), b=dict(c='#a8ffe0', flat=True), c=dict(c='#f0fff8', flat=True)); flame_ghost(s, m, p); return s, m
    S.add('wisp', many(s_, 8, 30, 44, 15, 32, None, out=None), 'mid', [(70, 232, 0), (400, 214, .3), (690, 226, .6)], fps=9, wander=[26, 12], a=.85, glow=['#7affd0', 20, .14])
    S.add('mist', ([mist(1), mist(4), mist(7)], 0, 0), 'midfront', [(0, 262, 0), (300, 270, .4), (620, 260, .7), (820, 272, .1)], fps=0, vx=11); S.add('mistg', ([mist(2, 300, 30, a=(16, 12)), mist(6, 300, 30, a=(16, 12))], 0, 0), 'ground', [(80, 306, 0), (520, 330, .6), (800, 312, 0)], fps=0, vx=17)
    S.add('bat', bat_frames('#2c2040'), 'sky', [(0, 60, 0), (0, 96, .35), (0, 130, .7)], fps=14, fly=70)
    X, Y = floor_xy(); q = fbm(X, Y, 150, 5, 4); n = fbm(X, Y, 30, 11, 3); path = q + .22 * (n - .5); m = Mats(soil='#4b3d3a', grass='#3d4d3a', dark='#352b30', tuft='#4f6344'); Mx = np.where(path > .52, m('grass'), m('soil')); Mx = np.where((path > .52) & (n > .66), m('tuft'), Mx); Mx = np.where((path < .40), m('dark'), Mx); H = 26 * q + 9 * n + 1.5 * fbm(X, Y, 14, 3, 1) + np.where(path > .52, 2.4, 0)
    g = relief(H, Mx, m, 1.0, .66, .62); lip(g, '#17131f'); 
    for i, (x, y) in enumerate(spots(rnd, 74, 14, 236, 30)):
        k = i % 12
        if k < 8: drop(g, *(lambda r: (tint(r[0], '#20202a', .12), x, y, r[1], r[2]))(fin(*grass(i, 8, 9), 60, 40, 30, 30, out=(24, 28, 26))))
        elif k < 10: drop(g, *(lambda r: (tint(r[0], '#20202a', .2), x, y, r[1], r[2]))(pebble(i, rnd.uniform(3, 6), '#6a6478')), sh=8)
        else: drop(g, *(lambda r: (tint(r[0], '#302834', .22), x, y, r[1], r[2]))(bones(i // 12 + k, .8)), sh=9)
    S.img['bg_ground_1'] = g.im; return S
def flame_ghost(s, m, p):
    for k, M in ((1, 'a'), (.66, 'b'), (.34, 'c')): s.group(3); s.ell(m(M), V(0, 0, -6 * (1 - k)), (6 * k, 6 * k, 4)); w = math.sin(p * math.tau); s.chain(m(M), [V(0, 1, -6 * (1 - k)), V(w * 2 * k, 9 * k, -6 * (1 - k)), V(-w * 3 * k, 19 * k, -6 * (1 - k))], [5 * k, 3.2 * k, .5])

def stage2():
    S = Stage(2); rnd = random.Random(2)
    f = sky(['#161230', '#33203f', '#5e2f4c', '#8c4552', '#b9685a']); stars(f, rnd, 90, 130, ['#ffe9c8', '#c89a9a', '#8f6a80']); glow(f, 200, 132, [(150, '#e8a080', .08), (112, '#f0b090', .10), (84, '#f6c6a0', .14)]); mo = moon(60, '#f2cfa2', 5, 11); f.put(mo, 200 - 62, 132 - 62); S.img['bg_far_2'] = f.im
    S.add('cloud1', ([cloud(13, 170, 14, '#6a3852')], 0, 0), 'far', [(400, 48, 0)], vx=7); S.add('cloud2', ([cloud(17, 120, 11, '#8a4a58')], 0, 0), 'far', [(20, 104, 0), (820, 88, 0)], vx=11)
    b = Layer(300); fg = ('#8c4a58', .30); one(pyramid(112, 150, 1, '#7a4a5c', .10), 560, 282, b, tint=fg); one(pyramid(62, 84, 2, '#7a4a5c'), 772, 280, b, tint=('#8c4a58', .42)); rip = lambda sd: rows(1, 9, sd, 5)
    hills(b, 5, 322, 86, '#a0604f', n=6, tex=mottle(26, 4, .2, .1), fog=('#8c4a58', .34)); one(column(96, 9, False, 8), 350, 292, b, tint=('#8c4a58', .5)); hills(b, 9, 326, 66, '#b0714f', n=5, fog=('#8c4a58', .22), tex=mottle(26, 8, .2, .1)); b.fog('#c07a62', 250, 300, .30); S.img['bg_back_2'] = b.im
    M = Layer(300); tn = ('#3a2030', .12); hills(M, 12, 316, 34, '#a8734f', n=8, tex=mottle(20, 9, .22, .1), fog=('#5a3040', .12))
    for r, x, y in ((column(178, 1, False, 13), 70, 297), (arch(), 268, 297), (jackal(1), 700, 298), (column(150, 4, False, 13), 576, 296), (glyph_obelisk(136, 3), 850, 296), (cactus(1, 74), 162, 299)): one(r, x, y, M, tint=tn)
    ca = carcass(6, 80, 44, seed=4); one(ca, 416, 299, M, tint=tn)
    for i in range(5): r = pebble(i, rnd.uniform(5, 9), '#96705a'); one(r, i * 190 + rnd.randint(0, 60), 301, M, tint=tn)
    M.fog('#c98c68', 268, 300, .22); S.img['bg_mid_2'] = M.im
    S.add('banner', many(lambda p: banner(p, 24, 60), 8, 100, 150, 50, 120, tn), 'mid', [(632, 298, 0)], fps=9); S.add('tree', many(lambda p: dead_tree(12, 128, 7, ('#6a4640', '#4a3030'), 1.2, p), 8, 220, 190, 110, 165, tn), 'midback', [(946, 299, .4)], fps=6)
    S.add('tumble', many(lambda p: tumble(p), 10, 44, 44, 22, 22), 'floor', [(0, 442, 0)], fps=11, roll=88)
    S.add('mist', ([mist(1, 260, 22, '#e0a884', (30, 22)), mist(4, 260, 22, '#e0a884', (30, 22))], 0, 0), 'midfront', [(0, 268, 0), (340, 274, .6), (660, 264, 0), (860, 276, .6)], fps=0, vx=46)
    S.add('vulture', bat_frames('#3a2230', .30), 'sky', [(0, 70, 0), (0, 110, .5)], fps=9, fly=44)
    X, Y = floor_xy(); q = fbm(X, Y, 190, 21, 4); n = fbm(X, Y, 40, 23, 3); u = Y * .16 + 9 * q + 2.6 * np.sin(X / W * math.tau * 5) + 3 * n; rip_ = np.abs(((u * .5) % 1) - .4) ; mask = np.clip((fbm(X, Y, 120, 29, 2) - .38) * 5, 0, 1); H = 34 * q + 7 * n - 3.4 * rip_ * mask + .8 * fbm(X, Y, 7, 25, 1)
    m = Mats(sand='#a5784f', dark='#8c6248', hard='#7a5546'); Mx = np.where(q + .15 * n < .44, m('dark'), m('sand')); pl, idn = cells(X, Y, 34, 5); cr = (q + .15 * n < .40); Mx = np.where(cr, m('hard'), Mx); H = H + np.where(cr, np.minimum(pl, 2.6) * 1.6, 0); g = relief(H, Mx, m, 1.0, .72, .5); lip(g, '#3a2430')
    for i, (x, y) in enumerate(spots(rnd, 52, 14, 236, 40)):
        k = i % 8
        if k < 5: r = pebble(i, rnd.uniform(3, 7), '#8a6a5c'); drop(g, tint(r[0], '#5a3a34', .2), x, y, r[1], r[2], 8)
        elif k == 5: r = bones(i // 8 * 2 + 1); drop(g, tint(r[0], '#8a6248', .3), x, y, r[1], r[2], 9)
        elif k == 6: r = bones(i // 8 * 3); drop(g, tint(r[0], '#8a6248', .3), x, y, r[1], r[2], 8)
        else: r = fin(*grass(i, 7, 11, ('#8a7a48', '#6a5a3c', '#a5925a')), 60, 40, 30, 30); drop(g, tint(r[0], '#5a3a34', .15), x, y, r[1], r[2])
    S.img['bg_ground_2'] = g.im; return S

def stage3():
    S = Stage(3); rnd = random.Random(3); f = sky(['#07201d', '#0d2e29', '#17443a', '#265a49', '#3a7259'])
    a = np.array(f.im).astype(float); Yy, Xx = np.mgrid[0:300, 0:W]
    for x0, w in ((60, 46), (330, 40), (600, 54), (820, 38)): d = (Xx - x0 - Yy * .34) % W; a[(d < w), :3] = a[(d < w), :3] * .90 + np.array([150, 215, 180]) * .10; a[(d > 8) & (d < w * .55), :3] = a[(d > 8) & (d < w * .55), :3] * .92 + np.array([170, 230, 190]) * .08
    f.im = Image.fromarray(a.astype(np.uint8), 'RGBA')
    for i in range(24): one(big_tree(i % 6 + 30, rnd.uniform(5, 9), 320, moss=False, out=None), i * 40 + rnd.randint(-12, 12), 292 + rnd.randint(-6, 4), f, tint=('#1c4a3e', .78))
    f.fog('#4a8468', 190, 300, .45); S.img['bg_far_3'] = f.im
    b = Layer(300); fg = ('#163c33', .56)
    for i in range(11): one(big_tree(i % 5 + 40, rnd.uniform(10, 15), 320, moss=i % 2 == 0), i * 87 + rnd.randint(-16, 16), 288 + rnd.randint(-4, 6), b, tint=fg)
    for i in range(12): b.put(tint(foliage(50 + i % 4, 150, 62), '#12332b', .5), i * 80 - 60, -34 + rnd.randint(-10, 12))
    hills(b, 6, 322, 46, '#2f5a42', n=11, fog=('#163c33', .4)); [one(fin(*fern(60 + i % 4, 24), 90, 60, 45, 48), i * 53 + rnd.randint(0, 20), 292, b, tint=('#1c4a3c', .4)) for i in range(18)]; b.fog('#4f8a6c', 226, 300, .42); S.img['bg_back_3'] = b.im
    M = Layer(300); tn = ('#0c201c', .24); hills(M, 15, 312, 24, '#33503a', n=10, tex=mottle(9, 3, .3, .1), fog=('#10261f', .2))
    for x, sd, r in ((110, 1, 25), (404, 2, 21), (640, 5, 27), (868, 7, 20)): one(big_tree(sd, r, 330), x, 297, M, tint=tn)
    one(log(1, 84, 10), 268, 300, M, tint=tn); one(log(4, 60, 8), 760, 301, M, tint=tn)
    for i in range(9): r = pebble(i + 3, rnd.uniform(6, 12), '#56685c'); one(r, i * 107 + 30, 301, M, tint=tn)
    for x, sd, c in ((186, 1, '#c8453c'), (330, 2, '#7a5ac8'), (500, 3, '#c8453c'), (716, 4, '#7a5ac8'), (930, 5, '#c8453c')): one(mushroom(sd, 1.25, c), x, 301, M, tint=('#0c201c', .1))
    for i in range(12): M.put(tint(foliage(70 + i % 5, 170, 66), '#0c201c', .34), i * 80 - 70, -44 + rnd.randint(-8, 10))
    M.fog('#3f705a', 266, 300, .22); S.img['bg_mid_3'] = M.im
    S.add('fern', many(lambda p: fern(3, 34, math.sin(p * math.tau)), 8, 110, 70, 55, 56, ('#0c201c', .16)), 'mid', [(x, 302, (x * .37) % 1) for x in (36, 176, 236, 344, 470, 548, 700, 812, 944)], fps=6)
    for i, L in enumerate((120, 84)): S.add('vine%d' % i, many(lambda p: vine(i + 1, L, p), 8, 60, 150, 30, 6, tn), 'mid', [(x, 4 + i * 6, (x * .13) % 1) for x in ((66, 300, 566, 800) if i == 0 else (180, 470, 720, 930))], fps=6)
    for i, c in enumerate(('#b0702c', '#8f9a3c', '#a8482a')): S.add('leaf%d' % i, many(lambda p: leaf(p, c), 8, 16, 16, 8, 8, None, out=(20, 16, 14)), 'front', [(0, 0, k / 7 + i * .05) for k in range(7)], fps=7, fall=[46, -16])
    S.add('mist', ([mist(1, 260, 28, '#8fc4a4', (24, 20)), mist(5, 260, 28, '#8fc4a4', (24, 20))], 0, 0), 'midfront', [(40, 258, 0), (360, 268, .6), (640, 256, 0), (860, 270, .6)], fps=0, vx=10); S.add('mistg', ([mist(2, 300, 30, '#7fae92', (14, 12))], 0, 0), 'ground', [(100, 308, 0), (600, 326, 0)], fps=0, vx=15)
    X, Y = floor_xy(); q = fbm(X, Y, 130, 35, 4); n = fbm(X, Y, 26, 37, 3); m = Mats(soil='#40382c', moss='#38482e', dark='#2c2a24', lf='#6a4a26', lf2='#5a5a2c'); Mx = np.where(q + .2 * n > .58, m('moss'), np.where(q + .2 * n < .47, m('dark'), m('soil'))); H = 24 * q + 11 * n + 1.4 * fbm(X, Y, 14, 39, 1); r1 = np.abs(fbm(X, Y * 1.6, 120, 41, 2) - .5); rt = r1 < .012; H += np.where(rt, 5, 0)
    R = np.random.RandomState(4)
    for k in range(1250):
        x, y = R.randint(W), int(6 + 232 * R.rand()); c = m('lf') if k % 3 else m('lf2'); w = 2 + R.randint(3)
        for i in range(w): Mx[y, (x + i) % W] = c; H[y, (x + i) % W] += 3
        if y + 1 < 240: Mx[y + 1, (x + 1) % W] = c
    g = relief(H, Mx, m, .9, .66, .6); lip(g, '#0e1a16')
    for i, (x, y) in enumerate(spots(rnd, 50, 14, 236, 38)):
        k = i % 8
        if k in (0, 4): r = mushroom(i, .8, '#c8453c' if k else '#7a5ac8', n=2 + i % 2); drop(g, tint(r[0], '#1c2018', .14), x, y, r[1], r[2], 7)
        elif k in (1, 5): r = pebble(i, rnd.uniform(3, 7), '#5c6a5c'); drop(g, tint(r[0], '#1c2018', .2), x, y, r[1], r[2], 8)
        elif k == 2: r = fin(*fern(i, 15), 60, 40, 30, 32); drop(g, tint(r[0], '#1c2018', .2), x, y, r[1], r[2])
        else: r = fin(*grass(i, 8, 9, ('#4b6a3e', '#33503a', '#6f8a45')), 60, 40, 30, 30); drop(g, tint(r[0], '#1c2018', .2), x, y, r[1], r[2])
    S.img['bg_ground_3'] = g.im; return S

def wall(seed, cols, cell=74, h=300, rough=1.5):
    """a rock face seen straight on"""
    Y, X = np.mgrid[0:h, 0:W].astype(float); d, idn = cells(X, Y * .8 + 14 * fbm(X, Y, 90, seed, 2), cell, seed + 1); n = fbm(X, Y, 60, seed + 2, 4); H = np.minimum(d, 11) * 1.1 + 26 * n + 5 * fbm(X, Y, 14, seed + 3, 2) + h2(idn, idn * 0, 1) * 8; gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2; gy = np.gradient(H, axis=0); nr = np.stack([-gx * rough, gy * rough, -np.ones_like(gx) * 1.0], -1); nr /= np.linalg.norm(nr, axis=-1, keepdims=True); v = nr @ LIGHT; b = np.digitize(v, [-.05, .3, .62, .86])
    for _ in range(2): eq = sum((np.roll(b, k, ax) == b).astype(int) for k in (1, -1) for ax in (0, 1)); av = sum(np.roll(b, k, ax) for k in (1, -1) for ax in (0, 1)) / 4; b = np.where(eq == 0, np.rint(av).astype(int), b)
    C = np.array([hx(c) for c in cols], float); a = np.full((h, W, 4), 255, np.uint8); a[..., :3] = C[b]; l = Layer(h); l.im = Image.fromarray(a, 'RGBA'); return l
def stage4():
    S = Stage(4); rnd = random.Random(4); f = wall(3, ['#150e20', '#1b1229', '#231833', '#2b1e3d', '#352648']); a = np.array(f.im).astype(float); Yy = np.mgrid[0:300, 0:W][0]; k = np.floor(np.abs(Yy - 170) / 170 * 5) / 5; a[..., :3] = a[..., :3] * (1 - k[..., None] * .55); f.im = Image.fromarray(a.astype(np.uint8), 'RGBA')
    f.fog('#4a2c5a', 200, 300, .5); S.img['bg_far_4'] = f.im; b = Layer(300); fg = ('#2a1a3c', .5)
    for i in range(9): r = spike(i % 8 + 10, rnd.uniform(60, 130), rnd.uniform(14, 20), '#5c4a70', True); one(r, i * 107 + rnd.randint(-10, 10), -2, b, tint=fg)
    for i in range(6): r = spike(i % 6 + 30, rnd.uniform(40, 90), rnd.uniform(12, 18), '#5c4a70', n=3); one(r, i * 160 + rnd.randint(-14, 14), 292, b, tint=fg)
    for x, y, h in ((250, 288, 44),):
        fr = [crystals(x, h, 5, '#a03a8c', kk) for kk in (0, .3, .55, .3, 0, -.25)]; S.add('dcry%d' % x, trim([tint(i[0], '#2a1a3c', .34) for i in fr], *fr[0][1:]), 'back', [(x, y, x % 7 / 7)], fps=3, glow=['#e060c0', 40, .09])
    hills(b, 9, 322, 50, '#4a3a5e', n=9, tex=mottle(12, 3, .3, .1), fog=('#2a1a3c', .35)); b.fog('#5a3a6c', 240, 300, .4); S.img['bg_back_4'] = b.im
    M = Layer(300); tn = ('#1a1026', .14)
    for i in range(7): r = spike(i % 6 + 50, (118, 60, 92, 44, 104, 70, 52)[i], rnd.uniform(18, 27), '#675680', True); one(r, i * 137 + rnd.randint(-16, 16), -4, M, tint=tn)
    one(mine(), 470, 297, M, tint=tn); one(cart(), 566, 299, M, tint=tn)
    for x, sd, h, r in ((36, 60, 100, 20), (320, 62, 112, 20), (850, 64, 120, 22)): one(spike(sd, h, r, '#675680', n=3), x, 300, M, tint=tn)
    for i in range(4): r = pebble(i + 20, rnd.uniform(7, 13), '#6a5a80'); one(r, i * 240 + 60 + rnd.randint(0, 30), 302, M, tint=tn)
    M.fog('#5a3a6c', 268, 300, .22); S.img['bg_mid_4'] = M.im
    for i, (x, h, n) in enumerate(((150, 62, 7), (930, 48, 5), (716, 70, 7))):
        fr = [crystals(i + 1, h, n, '#ff4a86' if i % 2 == 0 else '#5a8cff', kk) for kk in (-.12, .05, .25, .45, .25, .05)]; S.add('cry%d' % i, trim([q[0] for q in fr], *fr[0][1:]), 'mid', [(x, 300, i * .23)], fps=4, glow=[('#ff5a96', '#6a9cff')[i % 2], int(h * 1.15), .12])
    S.add('lamp', many(lambda p: lantern(p), 6, 50, 50, 25, 40), 'mid', [(498, 254, 0)], fps=8, glow=['#ffb84a', 34, .16])
    pass
    S.add('bat', bat_frames('#3a2a4c', .34), 'sky', [(0, 90, 0), (0, 140, .4), (0, 170, .75)], fps=14, fly=74); S.add('mist', ([mist(1, 250, 24, '#a07ab8', (26, 20)), mist(5, 250, 24, '#a07ab8', (26, 20))], 0, 0), 'midfront', [(40, 264, 0), (380, 272, .6), (700, 262, 0)], fps=0, vx=9)
    X, Y = floor_xy(); d, idn = cells(X, Y, 104, 7); q = fbm(X, Y, 150, 45, 4); n = fbm(X, Y, 28, 47, 3); m = Mats(rock='#4a4058', alt='#54486a', gap='#2a2236', red=dict(c='#7a2440', flat=True), blue=dict(c='#2c4a80', flat=True), redh=dict(c='#a83a56', flat=True), blueh=dict(c='#5a86c0', flat=True), rim='#5c5072'); H = np.minimum(d, 5) * 1.8 + 22 * q + 10 * n + 1.0 * fbm(X, Y, 14, 49, 1) + h2(idn, idn * 0, 2) * 5; Mx = np.where(d < 1.0, m('gap'), np.where(h2(idn, idn * 0, 5) > .6, m('alt'), m('rock'))); lk = fbm(X, Y, 170, 51, 3) + .06 * n
    free = np.where((lk > .672).sum(0) == 0)[0]; s0, s1 = (min(free, key=lambda x: min(abs(x - t), W - abs(x - t))) for t in (0, 480)); left = ((X - s0) % W) < ((s1 - s0) % W)      # red and blue pools change over only where there is no pool
    for c, hi, cond in (('red', 'redh', left), ('blue', 'blueh', ~left)): e = lk > .689; Mx = np.where(e & cond, m(c), Mx); Mx = np.where(e & cond & (fbm(X, Y * 3, 60, 53, 2) > .60), m(hi), Mx)
    e = (lk > .672) & (lk <= .689); Mx = np.where(e, m('rim'), Mx); H = np.where(e, H + 4, H); g = relief(H, Mx, m, .8, .66, .6); lip(g, '#140d1e')
    for i, (x, y) in enumerate(spots(rnd, 40, 14, 236, 46)):
        if lk[int(y), x] > .65: continue
        k = i % 6
        if k in (0, 3): r = crystals(i, 15, 4, '#e0447a' if k else '#5a8cff', 0, 1, '#4a4058'); r = fin_(r); drop(g, tint(r[0], '#241a30', .14), x, y, r[1], r[2], 8)
        elif k == 1: r = bones(i); drop(g, tint(r[0], '#2c2238', .3), x, y, r[1], r[2], 8)
        elif k == 4: r = spike(i, 20, 6, '#5c5072', n=2); drop(g, tint(r[0], '#241a30', .14), x, y, r[1], r[2], 9)
        else: r = pebble(i, rnd.uniform(3, 7), '#5e5272'); drop(g, tint(r[0], '#241a30', .14), x, y, r[1], r[2], 8)
    S.img['bg_ground_4'] = g.im; return S
def fin_(r): b = r[0].getbbox(); return r[0].crop(b), r[1] - b[0], r[2] - b[1]

def stage5():
    """a farming town nobody harvests any more, under a harvest moon"""
    S = Stage(5); rnd = random.Random(5); f = sky(['#0d0d1e', '#1b1830', '#33243c', '#5a3742', '#84503e']); stars(f, rnd, 80, 130, ['#d8cdd8', '#8a7a94', '#6a5a78']); glow(f, 300, 118, [(150, '#c07a4a', .07), (112, '#cc8850', .10), (82, '#d89a5c', .14)])
    mo = moon(50, '#e0a45c', 4, 11); f.put(mo, 300 - mo.width / 2, 118 - mo.height / 2)
    for y, n, c in ((20, 3, '#17152a'), (196, 3, '#4a3040')): [f.put(cloud(rnd.randrange(99), rnd.randint(150, 230), rnd.randint(14, 20), c), rnd.randrange(W), y - 24 + rnd.randint(-10, 10)) for _ in range(n)]
    S.img['bg_far_5'] = f.im; S.add('cloud1', ([cloud(31, 210, 16, '#241c34')], 0, 0), 'far', [(40, 26, 0), (560, 44, 0)], vx=6); S.add('cloud2', ([cloud(35, 160, 12, '#47303e')], 0, 0), 'far', [(420, 128, 0)], vx=10)
    b = Layer(300); fg = ('#4a2f3c', .60); hills(b, 4, 300, 74, '#4a3a3c', n=7, fog=('#5a3a40', .5)); 
    a = np.array(b.im); Y, X = np.mgrid[0:300, 0:W]; e = np.sin(X / W * math.tau * 3) * 9; m_ = (a[..., 3] > 0) & (((Y + e) % 9) < 2) & (a[..., :3].sum(-1) > 90); a[m_, :3] = (a[m_, :3] * .84).astype(np.uint8); b.im = Image.fromarray(a, 'RGBA')      # ploughed fields on the hills
    def small(r, k, x, y, t=fg): im = r[0].resize((int(r[0].width * k), int(r[0].height * k)), Image.NEAREST); one((tint(im, *t), r[1] * k, r[2] * k), x, y, b)
    for x, i, k in ((420, 1, .46), (890, 3, .5)): s, m, w, h, ax, ay = house(i); small(fin(s, m, w, h, ax, ay), k, x, 276 + (x * 7 % 5))
    small(fin(*chapel(2, True, 112), 220, 260, 110, 230), .8, 300, 274); 
    for x, sd in ((130, 21), (640, 24)): one(fin(*dead_tree(sd, 84, 4), 200, 180, 100, 160), x, 280, b, tint=('#4a2f3c', .6))
    hills(b, 8, 326, 44, '#4c3c34', n=10, fog=('#4a2f3c', .35))
    for i in range(0): one(fin(*corn(i % 5 + 20, 5, 17, w=26), 60, 40, 30, 32), i * 22 + rnd.randint(-5, 5), 294 + rnd.randint(-5, 4), b, tint=('#4a2f38', .52))
    b.fog('#a0603e', 222, 300, .34); S.img['bg_back_5'] = b.im
    M = Layer(300); tn = ('#1c1424', .22); q = barn(); one(fin(*q), 150, 297, M, tint=tn); one(fin(*silo(158), 80, 230, 40, 204), 274, 297, M, tint=tn)
    s, m, w, h, ax, ay = house(0); base = tint(rend(s, m, w, h, ax, ay), *tn); M.put(base, 620 - ax, 297 - ay)
    for j in range(2): s, m, *_ = house(0, (j,)); d, dx, dy = diff([base, tint(rend(s, m, w, h, ax, ay), *tn)], 620 - ax, 297 - ay); S.add('win%d' % j, d, 'mid', [(dx, dy, .37 * j)], fps=0, flick=(.36, .5)[j])
    for i, x in enumerate(range(716, 960, 17)): one(fin(*corn(i + 1, 4, 52 - (i % 3) * 5, w=24), 60, 90, 30, 78), x, 297, M, tint=('#1c1424', .42))
    for sd, x0, x1 in ((1, 296, 560), (3, 690, 1000)): r = railfence(sd, x0, x1); one(r, x0, 301, M, tint=('#1c1424', .26))
    one(wagon(), 398, 300, M, tint=tn); one(well(), 500, 301, M, tint=tn); one(fin(*hay(1, 15), 70, 50, 35, 40), 62, 301, M, tint=tn);
    for x, r in ((336, 8), (690, 9)): one(fin(*pumpkin(x, r), 40, 40, 20, 30), x, 302, M, tint=tn)
    M.fog('#8a5a48', 272, 300, .14); S.img['bg_mid_5'] = M.im
    S.add('mill', many(lambda p: windmill(p), 6, 130, 260, 60, 236, tn), 'midback', [(556, 298, 0)], fps=9)      # one blade's worth of turning, six pictures
    for i, (x, sd, H, r) in enumerate(((330, 31, 176, 9), (944, 33, 170, 9))): S.add('tree%d' % i, many(lambda p: dead_tree(sd, H, r, ('#483a48', '#2c2432'), 1.7, p), 8, 260, 240, 130, 212, tn), 'midback', [(x, 298, 0)], fps=6)
    fr = [tint(rend(*scarecrow(k / 8, True), 120, 130, 60, 116), '#1c1424', .12) for k in range(8)]; S.add('crow', trim(fr, 60, 116), 'mid', [(820, 296, .3)], fps=5)
    S.add('corn', many(lambda p: corn(3, 4, 40, math.sin(p * math.tau), 26), 6, 80, 80, 40, 66, tn), 'mid', [(x, 302, (x * .37) % 1) for x in (772, 868, 900)], fps=6)
    for i in range(2): fr = [rend(*pumpkin(3 + i, 10 - i * 2, 1), 44, 44, 22, 34) for _ in range(1)]; S.add('jack%d' % i, trim(fr, 22, 34), 'mid', [((106, 303, .2), (672, 303, .6))[i]], fps=0, glow=['#ffb040', 26, .16, 0, -7])
    for i, c in enumerate(('#a8622c', '#7a4630', '#b0863a')): S.add('leaf%d' % i, many(lambda p: leaf(p, c), 8, 16, 16, 8, 8, None, out=(16, 15, 22)), 'front', [(0, 0, k / 6 + i * .06) for k in range(6)], fps=9, blow=[120, 330, 520])
    S.add('mist', ([mist(1, 270, 26, '#c0948c', (22, 18)), mist(5, 270, 26, '#c0948c', (22, 18))], 0, 0), 'midfront', [(40, 262, 0), (360, 272, .6), (660, 260, 0), (850, 272, .6)], fps=0, vx=11); S.add('mistg', ([mist(2, 300, 30, '#a88894', (12, 10))], 0, 0), 'ground', [(100, 312, 0), (600, 336, 0)], fps=0, vx=16); S.add('bat', bat_frames('#1a1420', .32), 'sky', [(0, 60, 0), (0, 104, .5)], fps=14, fly=76)
    X, Yd = floor_xy(); Y = Yd / SQ; m = Mats(dirt='#5a4538', dirt2='#4e3b32', dry='#6a5340', grass='#4a5038', grass2='#3e4632', rut='#3c2d2a', straw='#a8873f', mud='#33282a', wat=dict(c='#3c3a54', flat=True), wath=dict(c='#6a5a72', flat=True))
    n = fbm(X, Yd, 60, 61, 4); fine = fbm(X, Yd, 7, 63, 2); q = fbm(X, Yd, 140, 65, 3); H = 11 * n + 3 * fine + 9 * q; Mx = np.where(q > .56, m('dry'), np.where(q < .44, m('dirt2'), m('dirt'))); wob = 9 * np.sin(X / W * math.tau * 2) + 5 * np.sin(X / W * math.tau * 5 + 1) + 5 * fbm(X, Yd, 30, 67, 2)
    edge = 22 + wob * .55 + 7 * fine; Mx = np.where(Y < edge, np.where(fine > .5, m('grass'), m('grass2')), Mx); H = np.where(Y < edge, H + 5 + 5 * fine, H); lo = 222 + wob * .5 - 7 * fine; Mx = np.where(Y > lo, np.where(fine > .5, m('grass'), m('grass2')), Mx); H = np.where(Y > lo, H + 5 + 5 * fine, H)
    for y0, w in ((84, 7), (152, 10)):      # wheel ruts
        d = np.abs(Y - y0 - wob) / w; r_ = d < 1; Mx = np.where(r_ & (fbm(X, Yd, 40, 71, 2) > .36), m('rut'), Mx); H = np.where(d < 1.7, H - 9 * np.clip(1.4 - d, 0, 1) + 3 * (np.abs(d - 1.35) < .3), H)
    wl = fbm(X, Yd * 1.3, 170, 73, 3) - .16 * np.clip((66 - Y) / 30, 0, 1) - .16 * np.clip((Y - 176) / 34, 0, 1); pud = wl > .69; Mx = np.where(wl > .674, m('mud'), Mx); Mx = np.where(pud, m('wat'), Mx); Mx = np.where(pud & (wl > .715) & (fbm(X, Yd * 4, 90, 75, 2) > .55), m('wath'), Mx); R_ = np.random.RandomState(6)
    for k in range(110):      # loose straw
        x, y = R_.randint(W), int(16 + 220 * R_.rand()); w = 2 + R_.randint(4)
        if pud[y, x]: continue
        for i in range(w): Mx[min(239, y + (i // 2 if k % 3 == 0 else 0)), (x + i) % W] = m('straw')
    g = relief(H, Mx, m, .9, .72, .6); lip(g, '#1a1218', 4)
    for i, (x, y) in enumerate(spots(rnd, 56, 10, 236, 32)):
        if pud[int(y), x]: continue
        k = i % 9
        if k in (0, 4): r = pebble(i, rnd.uniform(2.6, 5), '#6c5f5c'); drop(g, tint(r[0], '#241a20', .2), x, y, r[1], r[2], 6)
        elif k in (1, 5, 7): r = fin(*grass(i, 7, 9, ('#5c6038', '#464c32', '#86803c')), 60, 40, 30, 30); drop(g, tint(r[0], '#241a20', .2), x, y, r[1], r[2])
        elif k == 2 and y > 30: r = fin(*pumpkin(i, rnd.uniform(4, 6)), 40, 40, 20, 30); drop(g, tint(r[0], '#241a20', .2), x, y, r[1], r[2], 7)
        elif k == 6: r = bones(i, .8); drop(g, tint(r[0], '#241a20', .25), x, y, r[1], r[2])
        else: r = fin(*leaf(rnd.random(), rnd.choice(('#a8622c', '#7a4630', '#b0863a'))), 16, 16, 8, 8, out=(30, 22, 26)); drop(g, tint(r[0], '#241a20', .2), x, y, r[1], r[2])
    S.img['bg_ground_5'] = g.im; return S

def sea(h, cols, ph, seed, y0=0, near=1.0, foam=None):
    """water seen from the shore: flat bands of colour that run together, longer and wider the nearer they are. The pattern joins up at the edges and after one turn of ph"""
    Y, X = np.mgrid[0:h, 0:W].astype(float); u = (Y + y0) / (h + y0); z = 26 * np.log(u + .22) * near; rnd = random.Random(seed); v = np.zeros((h, W))
    for i in range(9): k = rnd.randint(3, 13) * (1 if i % 2 else -1); v += math.sin(i + 1) * .4 * np.sin(math.tau * (k * X / W) + z * rnd.uniform(.5, 1.5) * (1 + i % 3) + math.tau * ph * (1 if i % 3 else 2) + rnd.uniform(0, 6)) + .30 * np.sin(z * 2.2 * (1 + i % 2) + math.tau * (ph + k * X / W * .5 * 2))
    v += .9 * np.sin(z * 3.1 + 2.2 * np.sin(math.tau * (X / W * 4 + ph)) + math.tau * ph); b = np.digitize(v, [-1.5, -.1, 1.25, 2.3]); C = np.array([hx(c) for c in cols], float)[np.minimum(b, len(cols) - 1)]; a = np.full((h, W, 4), 255, np.uint8); a[..., :3] = C
    if foam: t = 3 + 2.2 * np.sin(math.tau * (X / W * 9 + ph)) + 1.6 * np.sin(math.tau * (X / W * 23 - ph)); a[Y < t - 2, 3] = 0; a[(Y >= t - 2) & (Y < t - .4), :3] = hx(foam)
    return Image.fromarray(a, 'RGBA')
def stage6():
    """the haunted port: a stone quay, wooden jetties, and ships that should have sunk two hundred years ago"""
    S = Stage(6); rnd = random.Random(66); f = sky(['#0a1218', '#122028', '#1c323a', '#2c4a4e', '#44696a']); glow(f, 640, 96, [(140, '#6a9a90', .06), (96, '#7aaaa0', .09), (58, '#94c4b4', .12)])
    for y, n, c in ((22, 6, '#121c26'), (62, 4, '#1a2a34'), (112, 3, '#253c44')): [f.put(cloud(rnd.randrange(99), rnd.randint(170, 260), rnd.randint(24, 38) - y // 9, c), rnd.randrange(W), y - 34 + rnd.randint(-10, 10)) for _ in range(n)]
    S.img['bg_far_6'] = f.im; S.add('cloud1', ([cloud(31, 240, 28, '#16222c')], 0, 0), 'far', [(40, 8, 0), (520, 30, 0)], vx=17); S.add('cloud2', ([cloud(35, 180, 20, '#223740')], 0, 0), 'far', [(260, 84, 0)], vx=24)
    HZ = 196; fg = ('#33565a', .58); b = Layer(300); S.img['bg_back_6'] = b.im
    S.add('sea', ([sea(300 - HZ, ('#17303a', '#1e3d46', '#294f56', '#3c6a6c', '#5c8f8a'), k / 8, 5, 14) for k in range(8)], 0, 0), 'back', [(0, HZ, 0)], fps=5)
    def far(r, k, t=fg): im = r[0].resize((int(r[0].width * k), int(r[0].height * k)), Image.NEAREST); return tint(im, *t), r[1] * k, r[2] * k
    q = Layer(120)      # what stands on the horizon: cliffs, a lighthouse, ships that never came in
    [one(rk, x, 104, q) for x, rk in ((770, far(fin(*rockpile(3), 220, 120, 110, 90), 1)), (870, far(fin(*rockpile(5), 220, 120, 110, 90), .8)), (60, far(fin(*rockpile(8), 220, 120, 110, 90), .7)))]; a = np.array(q.im); a[104:, :, 3] = 0; bb = Image.fromarray(a, 'RGBA'); S.add('cliff', ([bb], 0, 104), 'behind', [(0, HZ + 1, 0)], fps=0)
    lh = [far(fin(*lighthouse(o), 120, 200, 60, 170), .74, ('#33565a', .42 if o else .52)) for o in (True, False)]; w = max(r[0].width for r in lh); S.add('light', ([r[0].crop((0, 0, w, r[0].height)) for r in lh], lh[0][1], lh[0][2]), 'behind', [(806, HZ - 26, .1)], fps=1, glow=['#b8ffe0', 38, .14, 0, -84])
    for i, (kd, k, x, y) in enumerate(((0, .40, 560, HZ + 6),)):
        s, m = ship(kd, 0, True, i); r = far(fin(s, m, 420, 280, 190, 240), k, ('#33565a', .62)); im = r[0].crop((0, 0, r[0].width, int(r[2] + 2))); S.add('farship%d' % i, ([im], r[1], r[2]), 'back', [(x, y, i * .4)], fps=0, bob=[1.2, 5 + i])
    tn = ('#142630', .20)
    for i, (kd, x, y) in enumerate(((0, 330, 270), (1, 806, 268))): S.add('ship%d' % i, many(lambda p: ship(kd, 0, True, int(p * 4)), 4, 420, 280, 190, 240, tn), 'midback', [(x, y, i * .5)], fps=4, bob=[2.4, 6 + i * 1.3], glow=['#8affd0', 34, .12, -96 if kd == 0 else -72, -52])
    S.add('near', ([sea(300 - 262, ('#14292f', '#1b363c', '#27494c', '#3c6664', '#64948a'), k / 8, 9, 60, 1.3, '#8fb8ac') for k in range(8)], 0, 0), 'midback', [(0, 262, 0)], fps=6)
    M = Layer(300)
    for x, L, sd, br in ((236, 118, 1, False), (690, 104, 4, False)): one(fin(*pier(L, 40, sd, br), 220, 190, 80, 150), x, 296, M, tint=tn)
    for fn, x, y in ((crate(1), 60, 301), (crate(3), 92, 302), (crate(4, .8), 74, 279), (barrel(1), 122, 302), (oldanchor(), 440, 301), (crate(6), 604, 301), (barrel(7), 634, 302)): one(fin(*fn, 110, 110, 50, 92), x, y, M, tint=tn)
    for x in (380, 756): one(fin(*bollard(1.1), 90, 60, 30, 46), x, 302, M, tint=tn)
    M.fog('#5a8a86', 276, 300, .12); S.img['bg_mid_6'] = M.im
    S.add('net', many(netrack, 6, 130, 90, 65, 76, tn), 'mid', [(806, 300, .3)], fps=5)
    ims = [tint(rend(*shiplamp(o), 80, 140, 30, 118), *(tn if not o else ('#142630', .06))) for o in (True, False)]; S.add('lamp', trim(ims, 30, 118), 'mid', [(146, 301, .2), (556, 301, .7), (946, 301, .45)], fps=0, flick=.4, glow=['#8affd0', 40, .16, 20, -62])
    S.add('mist', ([mist(1, 270, 26, '#9cc8bc', (24, 20)), mist(5, 270, 26, '#9cc8bc', (24, 20))], 0, 0), 'midfront', [(40, 256, 0), (360, 268, .6), (660, 254, 0), (850, 268, .6)], fps=0, vx=18); S.add('mistg', ([mist(2, 300, 30, '#88b0a8', (14, 12))], 0, 0), 'ground', [(100, 312, 0), (600, 336, 0)], fps=0, vx=24); S.add('gull', bat_frames('#56686e', .22), 'sky', [(0, 80, 0), (0, 130, .5)], fps=8, fly=54)
    Y, X = np.mgrid[0:240, 0:W].astype(float); Yd = Y * SQ; m = Mats(a='#5c6468', b='#525a60', c='#676f70', d='#4a5158', gap='#2a3036', kerb='#7a827e', iron='#3c4048', moss='#48604a', weed='#3c5a48', wat=dict(c='#2c4a52', flat=True), wath=dict(c='#5a8684', flat=True), rust='#6a4a3c')
    n = fbm(X, Yd, 60, 61, 4); fine = fbm(X, Yd, 6, 63, 2); RH = 16; T0 = 24; r_ = np.floor((Y - T0) / RH); wd = 48; u = X + Y * .30 + (r_ % 2) * wd / 2; c = np.floor(u / wd) % (W / wd); fu = u % wd; fy = (Y - T0) - r_ * RH; t = h2(c, r_, 3); Mx = np.select([t < .34, t < .62, t < .84], [m('a'), m('b'), m('c')], m('d')); jag = fine * 1.6
    H = 5 * n + 2.6 * fine + 7 * h2(c, r_, 5) + 2.6 * np.minimum(np.minimum(fu, wd - fu), 3) + 2.4 * np.minimum(np.minimum(fy, RH - fy), 2.4); gap = (fu < .8 + jag) | (fy < .5 + jag * .7); Mx = np.where(gap, np.where(fbm(X, Yd, 90, 67, 2) > .52, m('moss'), m('gap')), Mx)
    K = Y < T0; k_ = np.floor(X / 80 + .001); Mx = np.where(K, m('kerb'), Mx); H = np.where(K, 30 + 4 * n + 2 * fine + 6 * h2(k_ % 12, k_ * 0, 9), H); Mx = np.where(K & ((X % 80) < 1.4), m('gap'), Mx); Mx = np.where((Y >= T0 - 2) & (Y < T0), m('gap'), Mx); mo = fbm(X, Yd * 1.2, 110, 69, 3); Mx = np.where((mo > .70) & (fine > .46) & ~gap, m('weed'), Mx)
    wl = fbm(X, Yd * 1.3, 170, 73, 3); pud = (Y >= 34) & (wl > .672); Mx = np.where(pud, m('wat'), Mx); Mx = np.where(pud & (wl > .70) & (fbm(X, Yd * 4, 90, 75, 2) > .54), m('wath'), Mx)
    for x in (40, 360, 680):      # mooring rings let into the kerb
        d = np.hypot((X - x) / 9, (Y - 13) / 5); Mx = np.where((d < 1) & (d > .62), m('iron'), Mx); Mx = np.where(np.hypot((X - x) / 4, (Y - 8) / 2.6) < 1, m('rust'), Mx)
    g = relief(H, Mx, m, .95, .74, .66, shade=np.where(K & (Y < 2), 1, np.where((Y >= T0) & (Y < T0 + 3), -1, 0))); lip(g, '#101a20', 4)
    for i, (x, y) in enumerate(spots(rnd, 46, 32, 236, 36)):
        if pud[int(y), x]: continue
        k = i % 7
        if k in (0, 3): r = pebble(i, rnd.uniform(2.6, 4.6), '#6a7478'); drop(g, tint(r[0], '#142026', .2), x, y, r[1], r[2], 6)
        elif k in (1, 4): r = fin(*grass(i, 6, 7, ('#4a6a54', '#38544a', '#6a8a62')), 60, 40, 30, 30); drop(g, tint(r[0], '#142026', .25), x, y, r[1], r[2])
        elif k == 2: r = fishbone(i); drop(g, tint(r[0], '#142026', .2), x, y, r[1], r[2])
        else: r = shell(i); drop(g, tint(r[0], '#142026', .15), x, y, r[1], r[2], 4)
    S.img['bg_ground_6'] = g.im; return S

def stage7():
    S = Stage(7); rnd = random.Random(6); f = sky(['#1a070c', '#3a0f10', '#6e1f12', '#a83c14', '#d8661c']); 
    for y, n, c in ((18, 5, '#2a0c12'), (62, 3, '#4a1614')): [f.put(cloud(rnd.randrange(99), rnd.randint(130, 220), rnd.randint(16, 26), c), rnd.randrange(W), y - 26 + rnd.randint(-10, 10)) for _ in range(n)]
    S.img['bg_far_7'] = f.im; S.add('cloud1', ([cloud(41, 190, 20, '#2a0d12')], 0, 0), 'far', [(100, 10, 0), (620, 30, 0)], vx=9); S.add('cloud2', ([cloud(45, 140, 15, '#541a14')], 0, 0), 'far', [(380, 80, 0)], vx=14)
    b = Layer(300); fg = ('#4a1612', .42)
    for i, (x, h, r, sd, st) in enumerate(((190, 156, 140, 1, 2), (740, 196, 176, 3, 3))):
        fr = [tint(volcano(sd, h, r, k / 8, st)[0], *fg) for k in range(8)]; im, ax, ay = volcano(sd, h, r, 0, st); b.put(fr[0], x - ax, 290 - ay); d, dx, dy = diff(fr, x - ax, 290 - ay); S.add('volcano%d' % i, d, 'back', [(dx % W, dy, 0)], fps=7, glow=['#ffb040', 46, .18, int(x - dx), int(290 - h - dy)])
        pf = many(lambda p: plume(p, sd), 8, 90, 120, 45, 110, ('#5a1c16', .25), out=None); S.add('smoke%d' % i, pf, 'behind', [(x, 290 - h - 1, i * .3)], fps=5)
    hills(b, 5, 324, 56, '#4a1e20', n=10, tex=mottle(10, 6, .3, .1), fog=('#7a2a18', .15)); [one(obsidian(i % 5 + 3, rnd.uniform(30, 62), rnd.uniform(6, 10), glow_=False), i * 192 + rnd.randint(-19, 19), 296, b, tint=('#6a2418', .4)) for i in range(5)]; b.fog('#c0501c', 236, 300, .34); S.img['bg_back_7'] = b.im
    M = Layer(300); tn = ('#2a0c10', .10); hills(M, 21, 312, 26, '#43201f', n=12, tex=mottle(8, 9, .32, .08), fog=('#1a080a', .15))
    for x, sd, h, r in ((26, 1, 126, 17), (392, 7, 148, 18), (884, 4, 100, 15)): one(obsidian(sd, h, r), x, 300, M, tint=tn)
    one(carcass(7, 92, 56, HELL, 1.1, 3), 210, 300, M, tint=tn); s = scene(30); m = Mats(**HELL); beast(s, m, (0, 23, 0), 20, ry(18) @ rz(-3)); one(fin(s, m, 90, 80, 45, 60), 760, 300, M, tint=tn)
    for i in range(4): one(pebble(i + 40, rnd.uniform(6, 11), '#5a3034'), i * 240 + rnd.randint(0, 30), 302, M, tint=tn)
    M.fog('#a03c18', 270, 300, .20); S.img['bg_mid_7'] = M.im
    S.add('fall', many(lambda p: lavafall(p, 34, 186, 2), 8, 130, 240, 65, 222, ('#2a0c10', .04)), 'midback', [(556, 299, 0)], fps=10, glow=['#ff8a2a', 74, .12, 0, -60]); S.add('brazier', many(lambda p: brazier(p, 86), 8, 90, 170, 45, 156, ('#2a0c10', .05)), 'mid', [(108, 300, 0), (480, 300, .4)], fps=10, glow=['#ffa03a', 46, .15, 0, -104])
    for i, (L, cg) in enumerate(((96, True), (64, True))): S.add('chain%d' % i, many(lambda p: hangchain(i + 1, L, p, cg), 8, 90, 200, 45, 4, tn), 'mid', [((268, 0), (830, 0))[i] + (i * .3,)], fps=5)
    S.add('bat', bat_frames('#3a1014', .36), 'sky', [(0, 80, 0), (0, 130, .5)], fps=13, fly=70); S.add('mist', ([mist(1, 260, 24, '#ff9a50', (18, 14)), mist(5, 260, 24, '#ff9a50', (18, 14))], 0, 0), 'midfront', [(40, 268, 0), (380, 274, .6), (700, 266, 0)], fps=0, vx=10)
    X, Y = floor_xy(); d, idn = cells(X, Y + 16 * fbm(X, Y, 70, 81, 2), 118, 9); q = fbm(X, Y, 150, 83, 4); n = fbm(X, Y, 26, 85, 3); lk = fbm(X, Y, 180, 87, 3) + .05 * n; act = fbm(X, Y, 200, 91, 2); m = Mats(rock='#4c2a2c', alt='#3e2226', gap='#1c0c10', rim='#5e3432', hot=dict(c='#ffb84a', flat=True), lava=dict(c='#ee7420', flat=True), red=dict(c='#a82e18', flat=True), ember=dict(c='#7a2018', flat=True)); base = np.where(h2(idn, idn * 0, 5) > .55, m('alt'), m('rock')); H = np.minimum(d, 6) * 1.9 + 20 * q + 9 * n + 1.4 * fbm(X, Y, 14, 89, 1) + h2(idn, idn * 0, 2) * 6; fr = []
    for k in range(6):
        w = 1.0 + .5 * math.sin(k / 6 * math.tau); t = act + .05 * math.sin(k / 6 * math.tau); Mx = np.where(d < 1.7, m('gap'), base); hotk = t > .56; Mx = np.where(hotk & (d < 2.6), m('red'), Mx); Mx = np.where(hotk & (d < 1.5), m('lava'), Mx); Mx = np.where((t > .62) & (d < .5 + w * .25), m('hot'), Mx); Mx = np.where((t > .48) & (t <= .56) & (d < 1.2), m('ember'), Mx)
        e = lk > .715; Mx = np.where(lk > .698, m('rim'), Mx); Mx = np.where(e, m('red'), Mx); sw = fbm(X + k * 0, Y * 2.2, 60, 93, 2) + .10 * np.sin(k / 6 * math.tau + X / W * math.tau * 9 + Y * .05); Mx = np.where((lk > .722), np.where(sw > .56, m('hot'), np.where(sw > .40, m('lava'), m('red'))), Mx); fr.append(relief(np.where(lk > .698, H + 5, H), Mx, m, .85, .66, .62))
    for l in fr: lip(l, '#18080c')
    put = []
    for i, (x, y) in enumerate(spots(rnd, 40, 14, 236, 46)):
        if lk[int(y), x] > .68: continue
        k = i % 6; r = bones(i) if k == 1 else obsidian(i, 20, 4.4, glow_=False) if k in (0, 3) else pebble(i, rnd.uniform(3, 7), '#5a3436'); put.append((r, x, y, k))
    for l in fr: [drop(l, tint(r[0], '#2a1214', .28 if k == 1 else .1), x, y, r[1], r[2], 8) for r, x, y, k in put]
    S.img['bg_ground_7'] = fr[0].im; (o, _, _), dx, dy = diff([l.im for l in fr], 0, 0); S.add('lava', (o, 0, 0), 'ground', [(dx, 300 + dy, 0)], fps=4); return S
def plume(p, seed):
    """smoke rolling up out of a crater"""
    rnd = random.Random(seed); s = scene(20, 0); m = Mats(a='#4a2226', b='#7a3422'); s.group(4)
    for i in range(7): t = (i + p) / 7; r = (5 + 17 * t) * (1 if t < .82 else (1 - t) / .18 * .9 + .1); s.ell(m('a' if t > .22 else 'b'), V(math.sin(i * 2.1 + t * 3) * 5 + t * t * 20, t * 88, 0), (r * 1.15, r, r))
    return s, m
def cloudbank(l, seed, y, r, cols, n=14, h=None):
    """a sea of cloud that joins up at the edges: rows of heavy balls, lit like the models, nearer rows darker"""
    rnd = random.Random(seed)
    for q, c in enumerate(cols):
        s = scene(0, 4); m = Mats(a=c); s.group(5)
        for i in range(n):
            x, k = (i + rnd.uniform(.1, .9)) * W / n, r * rnd.uniform(.6, 1.2)
            for o in (-W, 0, W): s.ell(m('a'), V(x + o, 0, 0), (k * 1.7, k * .8, k)); s.ell(m('a'), V(x + o + k * .8, k * .35 * rnd.uniform(.6, 1), -4), (k * .9, k * .6, k * .7))
        im = rend(s, m, W, int(r * 3), 0, int(r * 1.8), out=None, contrast=.8); l.put(im, 0, int(y + q * r * .52 - r * 1.8))
def stage8():
    """Fallen Heaven: a broken marble road over dead clouds"""
    S = Stage(8); rnd = random.Random(7); f = sky(['#0d0e13', '#1b1c24', '#30313b', '#4c4c57', '#6d6a72', '#84737a'])
    glow(f, 610, 132, [(210, '#4a2830', .16), (150, '#5e2a30', .20), (112, '#7a2c30', .26), (66, '#e0503a', .85), (60, '#0f0c12', 1)]); one(blackhalo(88), 610, 132, f)
    for y, n, c in ((12, 5, '#22232b'), (52, 3, '#2c2d37'), (96, 2, '#3d3e49')): [f.put(cloud(rnd.randrange(99), rnd.randint(150, 260), rnd.randint(18, 30), c), rnd.randrange(W), y - 26 + rnd.randint(-10, 10)) for _ in range(n)]
    for x, y, sd, sc in ((300, 124, 4, .6),): one(isle(sd, 34, sc, sd != 4), x, y, f, tint=('#4a4852', .45))
    S.img['bg_far_8'] = f.im; S.add('cloud1', ([cloud(41, 210, 24, '#33343f')], 0, 0), 'far', [(60, 26, 0), (470, 48, 0), (820, 14, 0)], vx=8); S.add('cloud2', ([cloud(45, 170, 18, '#474854')], 0, 0), 'far', [(240, 96, 0)], vx=13)
    b = Layer(300); fg = ('#54525c', .46); cloudbank(b, 3, 236, 34, ['#5d5d69'], 12)
    one(temple(2, 1.25, 7), 214, 250, b, tint=fg); one(temple(5, .9, 5), 760, 244, b, tint=fg)
    cloudbank(b, 5, 262, 30, ['#4c4d58', '#41424d'], 14); b.fog('#8a5a5c', 236, 300, .16); S.img['bg_back_8'] = b.im
    for i, (x, y, sd) in enumerate(((420, 140, 11), (890, 150, 14))): S.add('isle%d' % i, ([tint(isle(sd, 26 + i * 5, 1.0, i == 1)[0], '#4a4852', .34)], *isle(sd, 26 + i * 5, 1.0, i == 1)[1:]), 'behind', [(x, y, i * .33)], wander=[5, 7])
    M = Layer(300); tn = ('#1c1c24', .16)
    cloudbank(M, 11, 286, 26, ['#3b3c47'], 16)
    one(heaven_arch(1, 62, 128, (7, 8), S=1.12), 180, 300, M, tint=tn); one(heaven_arch(9, 58, 120, (3, 4, 5, 10), S=1.05), 780, 300, M, tint=tn)
    one(angel('drape', 3, 1.5), 384, 303, M, tint=('#1c1c24', .06)); one(angel('slump', 2, 1.6), 600, 302, M, tint=('#1c1c24', .06)); one(angel('lie', 4, 1.5, 20), 910, 303, M, tint=('#1c1c24', .06))
    for i in range(5): one(pebble(i + 40, rnd.uniform(5, 9), '#6d6e7a'), i * 192 + rnd.randint(0, 30), 303, M, tint=tn)
    M.fog('#5a3a40', 272, 300, .16); S.img['bg_mid_8'] = M.im
    S.add('mist', ([mist(1, 280, 28, '#b8b4c0', (26, 20)), mist(5, 280, 28, '#b8b4c0', (26, 20))], 0, 0), 'midfront', [(20, 266, 0), (350, 274, .6), (690, 264, 0)], fps=0, vx=12)
    fe = many(feather, 10, 26, 26, 13, 13); S.add('feather', trim(*fe), 'front', [(0, 0, i / 9 + rnd.uniform(-.04, .04)) for i in range(9)], fps=7, fall=[34, 14])
    # the road: big worn slabs with torn edges, cloud showing past them on both sides
    X, Y = floor_xy(); y = Y / SQ; q = fbm(X, Y, 160, 83, 4); n = fbm(X, Y, 30, 85, 3); m = Mats(slab='#6f707c', alt='#62636f', pale='#7d7e8a', gap='#24242d', side='#3a3a45', cl='#444550', cl2='#565764', gold='#6e6040', hot=dict(c='#ff5a3a', flat=True), red=dict(c='#b4221c', flat=True), ember=dict(c='#5e1c20', flat=True), abyss='#17171e')
    E_ = np.array([0, 26, 49, 76, 108, 146, 190, 240.0]); row = np.clip(np.searchsorted(E_, y[:, 0], 'right') - 1, 0, 6)[:, None] * np.ones_like(X, int); rh = (E_[1:] - E_[:-1])[row]; off = h2(row, row * 0, 4) * 150; sw = 160.0; col = np.floor(((X + off) % W) / sw); u = ((X + off) % W) % sw; v = y - E_[row]; idn = row * 31 + col; wob = 2.4 * (n - .5); ed = np.minimum(np.minimum(u, sw - u), np.minimum(v, rh - v) * 1.7) + wob; hs = h2(idn, idn * 0, 2)
    top, bot = 31 + 40 * (fbm(X, Y * 0, 90, 61, 3) - .5) + 5 * (h2(col, 0 * col, 8) - .5), 214 + 34 * (fbm(X, Y * 0, 110, 62, 3) - .5) + 6 * (h2(col, 0 * col + 3, 9) - .5); road = (y > top) & (y < bot); face = (y >= bot) & (y < bot + 9 + 5 * n)
    hole = road & (fbm(X, Y, 120, 71, 3) > .685) & ((y < 46) | (y > 200)); road &= ~hole; dC, _ = cells(X, Y + 18 * fbm(X, Y, 60, 81, 2), 200, 9); crk = road & (dC < 1.1); act = fbm(X, Y, 170, 91, 2)
    cd, cid = cells(X, Y * 1.1 + 30 * fbm(X, Y, 80, 77, 2), 60, 21, .9); bil = .2 + .6 * h2(cid, cid * 0, 6); H = np.where(road, 26 + hs * 3 + np.minimum(ed, 3.4) * 1.5 + 6 * q + 5 * n, np.sqrt(np.clip(cd, 0, 26)) * 9); base = np.select([hs > .74, hs > .40], [m('pale'), m('slab')], m('alt')); fr = []
    for k in range(6):
        t = act + .06 * math.sin(k / 6 * math.tau); Mx = np.where(road, np.where(ed < 1.3, m('gap'), base), np.where(bil > .52, m('cl2'), m('cl'))); Mx = np.where(face | hole, np.where(hole, m('abyss'), m('side')), Mx); Mx = np.where(crk, m('gap'), Mx); Mx = np.where(crk & (t > .50), m('ember'), Mx); Mx = np.where(crk & (t > .54), m('red'), Mx); Mx = np.where(crk & (t > .62) & (dC < .6), m('hot'), Mx); fr.append(relief(np.where(face, 10, H), Mx, m, .85, .72, .66))
    sea = Layer(240); cloudbank(sea, 31, 6, 26, ['#4e4f5b', '#5a5b68', '#5a5b68', '#5a5b68'], 13); cloudbank(sea, 37, 216, 24, ['#50515d', '#5c5d6a', '#666774'], 13); sa = np.array(sea.im); out_ = ~(road | face | hole); shd = (y < bot + 24) & (y > bot)
    for l in fr: a = np.array(l.im); c_ = sa[..., :3] * np.where(shd, .62, 1)[..., None]; a[out_ & (sa[..., 3] > 0), :3] = c_[out_ & (sa[..., 3] > 0)]; a[out_ & (sa[..., 3] == 0), :3] = (42, 43, 52); l.im = Image.fromarray(a, 'RGBA')
    put = []
    for i, (x, yy) in enumerate(spots(rnd, 26, 34, 214, 60)):
        if not road[int(yy), x]: continue
        k = i % 5; put.append((pebble(i, rnd.uniform(2.5, 6), '#7d7e8a'), x, yy) if k else (feather_flat(i), x, yy))
    for l in fr: [drop(l, tint(r[0], '#20202a', .10), x, yy, r[1], r[2], 6) for r, x, yy in put]
    for l in fr: lip(l, '#22222b', 3)
    S.img['bg_ground_8'] = fr[0].im; (o, _, _), dx, dy = diff([l.im for l in fr], 0, 0); S.add('veins', (o, 0, 0), 'ground', [(dx, 300 + dy, 0)], fps=5)
    S.add('low', ([mist(3, 300, 24, '#8f8f9e', (30, 24)), mist(8, 300, 24, '#8f8f9e', (30, 24))], 0, 0), 'floor', [(60, 520, 0), (420, 526, .6), (760, 518, 0), (240, 300, .6), (620, 304, 0)], fps=0, vx=-16); return S
def stage9():
    """the Lurking Laboratory: one long room. A wall of old stone with windows, and here and there something standing against it: a tank with somebody in it, a bookcase, a desk. The game keeps the whole room still behind the fighters (BALANCE: indoor),
    and what stands in it only repeats after two screens (span)"""
    S = Stage(9); rnd = random.Random(9); s = scene(0, 0); m = Mats(a='#46565a'); s.group(); box(s, m('a'), -W, -20, 0, 2 * W, 320, 10, .1); B_ = bricks(48, 24, 5, .16, .10); s.tex.append(({s.g}, lambda p, n, mm: B_(np.stack([np.mod(p[:, 0], W), p[:, 1], p[:, 2]], 1), n, mm))); f = Layer(300); im = rend(s, m, W, 300, 0, 300, out=None); f.put(tint(im, '#1c2e34', .50), 0, 0)
    for x in (120, 600): r = labwindow(); one(r, x, 178, f, tint=('#16242c', .26)); glow(f, x, 104, [(96, '#6a88b8', .05), (62, '#7a98c8', .06)])
    r = pipe(0, W, 24, 5, 'iron'); f.put(tint(r[0], '#16242c', .46), 0, 24 - r[2])
    s = scene(0, 0); m = Mats(a='#3c4446', b='#2c3336'); s.group(); box(s, m('a'), -W, 0, 0, 2 * W, 13, 6, .3); s.group(); box(s, m('b'), -W, 13, 0, 2 * W, 16, 8, .3); f.put(tint(rend(s, m, W, 30, 0, 24), '#1c3034', .30), 0, 276); f.fog('#2f5450', 210, 300, .30); S.img['bg_far_9'] = f.im      # the skirting board
    S.img['bg_back_9'] = Layer(300).im; S.img['bg_mid_9'] = Layer(300).im; tn = ('#101c22', .14); SP_ = 1920; still = lambda name, r, x, y=300: S.add(name, ([tint(r[0], *tn)], r[1], r[2]), 'mid', [(x, y, 0)], fps=0, span=SP_)
    still('shelf1', fin(*shelf(12, 84, 146)), 420); still('board', blackboard(), 852, 236); still('desk1', fin(*bench(1)), 852); still('optable', optable(), 1262); still('shelf2', fin(*shelf(5, 92, 138)), 1416); still('desk2', fin(*bench(2)), 1846); still('books', bookpile(2, 5), 498, 301); still('cage', cage(), 1538)
    for i, (x, c, mon, w, h) in enumerate([(262, 'g', monster('mutant', 'stand', 0), 92, 184), (1030, 'c', monster('horror', 'fly', 0, 1), 74, 168), (1690, 'p', monster('werewolf', 'stand', 0), 84, 180)]):
        S.add('tank%d' % i, tank(mon, LIQ[c], w, h, i + 1), 'mid', [(x, 300, i * .3)], fps=6, glow=[LIQ[c], 88, .10, 0, -84], span=SP_)
    S.add('coil', many(lambda p: coil(p, 126), 6, 110, 190, 55, 166, tn), 'mid', [(706, 300, 0)], fps=9, glow=['#8ad0ff', 46, .13, 0, -118], span=SP_)
    S.add('lamp', many(lambda p: lantern(p, True), 6, 50, 60, 25, 10), 'mid', [(340, 40, 0), (1330, 40, .5)], fps=8, glow=['#ffc860', 52, .16], span=SP_); S.add('mist', ([mist(1, 260, 24, '#7ac8a0', (20, 14)), mist(5, 260, 24, '#7ac8a0', (20, 14))], 0, 0), 'midfront', [(40, 274, 0), (560, 278, .6)], fps=0, vx=8)
    X, Y = floor_xy(); R_ = 23; row = np.floor(Y / 34); w_ = 48.; u = X + (row % 2) * w_ / 2 + h2(row, 0 * row, 3) * 14; col = np.floor(np.mod(u, W) / w_); dx = np.mod(u, w_) - w_ / 2; dy = np.mod(Y, 34) - 17; jx, jy = h2(col, row, 4) * 5, h2(col, row, 6) * 3; d = 1 - np.maximum(0, (np.abs(dx) / (22.4 - jx * .5)) ** 3.2 + (np.abs(dy) / (15.6 - jy * .5)) ** 3.2); d = np.clip(d, -.2, 1); m = Mats(a='#5a666a', b='#4e5a62', c='#687270', gap='#232c30', goo=dict(c='#3f8a48', flat=True), gooh=dict(c='#7ad86a', flat=True), gr='#30383c'); n = fbm(X, Y, 24, 91, 3)
    H = 17 * np.sqrt(np.clip(d, 0, 1)) + 3 * n + h2(col, row, 8) * 4; Mx = np.where(d <= 0, m('gap'), np.where(h2(col, row, 5) < .3, m('b'), np.where(h2(col, row, 5) > .8, m('c'), m('a')))); lk = fbm(X, Y, 150, 95, 3) + .04 * n; goo = lk > .722; Mx = np.where(goo, m('goo'), Mx); Mx = np.where(goo & (lk > .742) & (fbm(X, Y * 3, 60, 53, 2) > .56), m('gooh'), Mx); H = np.where(goo, 14, H); g = relief(H, Mx, m, .8, .72, .6); lip(g, '#141c20', 4)
    for i, (x, y) in enumerate(spots(rnd, 13, 14, 234, 90)):
        if goo[int(y), x]: continue
        k = i % 7
        if k in (0, 3, 5): s = scene(0, 32); mm = lm(); s.group(); R = ry(rnd.randrange(180)); s.box(mm('paper' if k else 'paper2'), V(0, .4, 0), (7, .3, 5), R, .1); s.group(); [s.box(mm('dark'), R @ V(-1, .9, z), (4.4, .15, .35), R, .05) for z in (-2.6, 0, 2.4)]; r = fin(s, mm, 30, 24, 15, 14); drop(g, tint(r[0], '#1c2428', .24), x, y, r[1], r[2])
        elif k == 1: r = bookpile(i, 1); drop(g, tint(r[0], '#1c2428', .2), x, y, r[1], r[2], 9)
        elif k == 2: r = bones(i, .8); drop(g, tint(r[0], '#1c2428', .3), x, y, r[1], r[2], 7)
        elif k == 4: s = scene(20, 14); mm = lm(); s.place(rz(82), V(0, 3.4, 0)); flask(s, mm, 0, 0, 0, .7, 'gpoc'[i % 4]); r = fin(s, mm, 40, 30, 20, 20); drop(g, tint(r[0], '#1c2428', .14), x, y, r[1], r[2], 7)
        else: r = pebble(i, rnd.uniform(2.4, 4.4), '#5a666a'); drop(g, tint(r[0], '#1c2428', .2), x, y, r[1], r[2], 5)
    S.img['bg_ground_9'] = g.im; return S

def stage10():
    """the Vile Village: thatched houses in the fog, a broken gate, lanterns that nobody lights"""
    S = Stage(10); rnd = random.Random(10); f = sky(['#0b1020', '#142036', '#22364a', '#365060', '#4e6a70']); stars(f, rnd, 60, 110, ['#c8dcdc', '#7a94a0', '#56707c']); glow(f, 640, 96, [(150, '#8ab4b4', .06), (108, '#9cc4c0', .08), (78, '#b4d8d0', .12)]); mo = moon(48, '#d4e0cc', 6, 10); f.put(mo, 640 - mo.width / 2, 96 - mo.height / 2)
    hills(f, 5, 304, 150, '#2c4250', n=4, fog=('#3c5662', .55)); hills(f, 9, 306, 96, '#304854', n=6, fog=('#48646c', .45)); f.fog('#5c7c80', 190, 300, .4); S.img['bg_far_10'] = f.im
    S.add('cloud1', ([cloud(41, 220, 15, '#1c2c40')], 0, 0), 'far', [(40, 30, 0), (780, 20, 0)], vx=5); S.add('cloud2', ([cloud(45, 170, 11, '#446068')], 0, 0), 'far', [(330, 112, 0)], vx=8)
    b = Layer(300); fg = ('#31505a', .58); hills(b, 14, 306, 66, '#33504e', n=7, fog=('#3c5c62', .45)); r = pagoda(5, 1.0); one(r, 452, 262, b, tint=('#34525c', .58))
    def small(r, k, x, y, t=fg): im = r[0].resize((int(r[0].width * k), int(r[0].height * k)), Image.NEAREST); one((tint(im, *t), r[1] * k, r[2] * k), x, y, b)
    H0, H1 = fin(*minka(0)), fin(*minka(1, True))
    for x, q, k in ((330, H1, .46), (850, H0, .5)): small(q, k, x, 280 + x % 5)
    small(torii(1, False, False), .5, 664, 284)
    for x, sd in ((22, 3), (560, 5)): small(pine(sd), .72, x, 284)
    for i in range(5): one(fin(*bamboos(i % 5 + 11, 5, 44, 70 + i % 3 * 14), 100, 130, 50, 112), i * 192 + rnd.randint(-14, 14), 300, b, tint=('#2e4a52', .66))
    hills(b, 18, 326, 40, '#3a5048', n=11, fog=('#3c5c62', .4)); b.fog('#6a9090', 214, 300, .42); S.img['bg_back_10'] = b.im
    M = Layer(300); tn = ('#131e2a', .18); [one(fin(*bamboos(k + 1, 8, 90, 190), 170, 250, 85, 216), x + 85, 303, M, tint=('#131e2a', .34)) for k, x in ((1, 884),)]      # rooted in the ground, just behind the edge of the road
    s, m, w, h, ax, ay = minka(0); base = tint(rend(s, m, w, h, ax, ay), *tn); M.put(base, 170 - ax, 297 - ay); s, m, *_ = minka(0, True); d, dx, dy = diff([base, tint(rend(s, m, w, h, ax, ay), *tn)], 170 - ax, 297 - ay); S.add('win0', d, 'mid', [(dx, dy, .2)], fps=0, flick=.40)
    s, m, w, h, ax, ay = minka(1); base = tint(rend(s, m, w, h, ax, ay), *tn); M.put(base, 748 - ax, 297 - ay); s, m, *_ = minka(1, True); d, dx, dy = diff([base, tint(rend(s, m, w, h, ax, ay), *tn)], 748 - ax, 297 - ay); S.add('win1', d, 'mid', [(dx, dy, .7)], fps=0, flick=.52)
    one(torii(1.14), 454, 300, M, tint=tn); one(pine(1), 616, 300, M, tint=tn); one(jwell(), 336, 300, M, tint=tn)
    for sd, x in ((1, 544), (2, 568)): one(jizo(sd), x, 301, M, tint=tn)
    for i, x in enumerate((522, 590, 880, 930)): one(lily(i + 1), x, 301, M, tint=('#131e2a', .10))
    M.fog('#5c8484', 266, 300, .20); S.img['bg_mid_10'] = M.im
    S.add('toro', ([tint(rend(*toro(k == 0), 50, 90, 25, 74), *tn) for k in range(2)], 25, 74), 'mid', [(376, 300, .1), (900, 300, .8)], fps=0, flick=.42, glow=['#ffce7a', 40, .16, 0, -42]); S.add('chochin', many(lambda p: chochin(p), 8, 50, 60, 25, 10, None), 'mid', [(108, 224, 0), (236, 224, .4), (748, 226, .7)], fps=6, glow=['#ff8a50', 36, .15, 0, 20])
    for i, c in enumerate(('#c08a98', '#8a5a6a', '#a83c44')): S.add('leaf%d' % i, many(lambda p: leaf(p, c), 8, 16, 16, 8, 8, None, out=(16, 15, 22)), 'front', [(0, 0, k / 6 + i * .06) for k in range(6)], fps=8, fall=[34, -26])
    S.add('mist', ([mist(1, 290, 30, '#a8c8c4', (30, 22)), mist(5, 290, 30, '#a8c8c4', (30, 22))], 0, 0), 'midfront', [(20, 252, 0), (330, 266, .6), (640, 254, 0), (860, 268, .6)], fps=0, vx=9); S.add('mistg', ([mist(2, 320, 30, '#a0c0bc', (16, 12))], 0, 0), 'ground', [(80, 310, 0), (600, 326, 0)], fps=0, vx=13); S.add('low', ([mist(3, 320, 26, '#a0c0bc', (20, 14))], 0, 0), 'floor', [(140, 520, 0), (640, 526, 0)], fps=0, vx=-12)
    X, Yd = floor_xy(); Y = Yd / SQ; m = Mats(dirt='#4c4a48', dirt2='#403f42', dry='#5a5650', grass='#3e5648', grass2='#324a40', st='#6c7474', st2='#5c6668', gap='#2a2c32', wat=dict(c='#2c4254', flat=True), wath=dict(c='#5a8088', flat=True)); n = fbm(X, Yd, 60, 161, 4); fine = fbm(X, Yd, 7, 163, 2); q = fbm(X, Yd, 140, 165, 3); H = 11 * n + 3 * fine + 9 * q; Mx = np.where(q > .56, m('dry'), np.where(q < .44, m('dirt2'), m('dirt')))
    ga = fbm(X, Yd * 1.4, 120, 167, 3) + .30 * np.clip((34 - Y) / 30, 0, 1) + .34 * np.clip((Y - 196) / 34, 0, 1); G_ = ga + .10 * fine > .63; Mx = np.where(G_, np.where(fine > .5, m('grass'), m('grass2')), Mx); H = np.where(G_, H + 5 + 5 * fine, H); cy = 118 + 13 * np.sin(X / W * math.tau * 2); dd, idn = cells(X, Yd, 60, 21, .55); cyc = np.zeros_like(cy)
    on_ = (np.abs(Y - cy) < 27) & (h2(idn, idn * 0, 9) > .5); st = on_ & (dd > 3.2); Mx = np.where(on_ & (dd <= 3.2) & (dd > 1.6), m('gap'), Mx); Mx = np.where(st, np.where(h2(idn, idn * 0, 4) > .5, m('st'), m('st2')), Mx); H = np.where(st, 20 + np.minimum(dd - 3.2, 4) * 2.4 + 5 * fine + 5 * n, H)      # a path of old stones
    wl = fbm(X, Yd * 1.3, 170, 173, 3) - .2 * (np.abs(Y - cy) < 34); pud = wl > .69; Mx = np.where(pud, m('wat'), Mx); Mx = np.where(pud & (wl > .715) & (fbm(X, Yd * 4, 90, 175, 2) > .55), m('wath'), Mx); g = relief(H, Mx, m, .9, .72, .6); lip(g, '#141c24', 4)
    for i, (x, y) in enumerate(spots(rnd, 56, 10, 236, 32)):
        if pud[int(y), x]: continue
        k = i % 9
        if k in (0, 4): r = pebble(i, rnd.uniform(2.6, 5), '#6c7474'); drop(g, tint(r[0], '#18222a', .2), x, y, r[1], r[2], 6)
        elif k in (1, 5, 7): r = fin(*grass(i, 7, 9, ('#4a6a54', '#38544a', '#6a7a58')), 60, 40, 30, 30); drop(g, tint(r[0], '#18222a', .2), x, y, r[1], r[2])
        elif k in (2, 6): r = ofuda(i); drop(g, tint(r[0], '#18222a', .2), x, y, r[1], r[2])
        elif k == 3 and (y < 60 or y > 190): r = lily(i); drop(g, tint(r[0], '#18222a', .12), x, y, r[1], r[2], 7)
        else: r = bones(i, .8); drop(g, tint(r[0], '#18222a', .3), x, y, r[1], r[2])
    S.img['bg_ground_10'] = g.im; return S
def feather_flat(i): s, m = feather(.06 + .1 * (i % 3)); return fin(s, m, 26, 22, 13, 13)
def roadlamp(ph=0, on=True):
    """a leaning wooden pole with one arm, a lantern swinging from it"""
    s = scene(24, 8); m = Mats(w='#4a3830', w2='#382a26', iron='#4c5060', glow_=dict(c='#ffd070', flat=True), hot=dict(c='#fff2c0', flat=True), st='#5c5a68'); a = .07 * math.sin(ph * math.tau); s.group(.6); s.chain(m('w'), [V(0, 0, 0), V(1.5, 60, 0), V(0, 128, 0)], [4.0, 3.4, 2.7]); s.tex.append(({s.g}, grain(3, .4, .16, .24))); s.group(); s.cone(m('w2'), V(-6, 116, 0), V(26, 121, 0), 2.1, 1.7); s.group(); s.cone(m('w2'), V(1, 102, 0), V(15, 118, 0), 1.4)
    o = V(23, 119, 0); d = V(math.sin(a), -math.cos(a), 0); s.group(); s.chain(m('iron'), [o, o + d * 8], [.7, .7]); c = o + d * 17; s.group(); s.cone(m('iron'), c - d * 8, c - d * 5, 1.4, 5.4); s.group(); s.cone(m('glow_' if on else 'iron'), c - d * 5, c + d * 5, 4.2, 4.2); s.group(); s.ell(m('hot'), c + V(0, -1, -3.6), (1.8, 2.9, 1.4)); s.group(); s.cone(m('iron'), c + d * 5, c + d * 6.6, 4.9); [s.cone(m('iron'), c - d * 5 + V(q * 4.2, 0, -2.4), c + d * 5 + V(q * 4.2, 0, -2.4), .6) for q in (-1, 1)]
    for q in (-1, 1): s.group(.5); s.ell(m('st'), V(q * 4, 1.5, -1), (4, 2.6, 3.4))
    return s, m
def stage11():
    """The Road: a dirt track through the woods by night, a full moon, lanterns on poles. Only for what happens between two stages"""
    S = Stage(11); rnd = random.Random(11)
    f = sky(['#070b1e', '#0e1630', '#182544', '#243656', '#314a66']); stars(f, rnd, 170, 200, ['#dfe6ff', '#93a3cf', '#62709c', '#ffffff']); glow(f, 640, 96, [(150, '#7f93cc', .06), (108, '#90a4da', .09), (74, '#b2c2ec', .15)]); mo = moon(52); f.put(mo, 640 - 54, 96 - 54); S.img['bg_far_11'] = f.im
    S.add('cloud1', ([cloud(5, 170, 18, '#202c4c')], 0, 0), 'far', [(60, 40, 0), (800, 56, 0)], vx=5); S.add('cloud2', ([cloud(12, 120, 13, '#2d3c5e')], 0, 0), 'far', [(330, 96, 0)], vx=9)
    b = Layer(300); hills(b, 5, 306, 78, '#22324a', fog=('#314a66', .4)); fg = ('#2a3f5a', .78)
    for i in range(12):      # the far wood
        x = i * 80 + rnd.randint(-12, 12); r = fin(*dead_tree(40 + i, rnd.randint(86, 128), 5), 220, 200, 110, 176) if i % 3 == 0 else pine(i + 1, rnd.uniform(.62, .86)); one(r, x, 280 + rnd.randint(-5, 5), b, tint=fg)
    hills(b, 9, 322, 50, '#1a2838', fog=('#26384f', .2)); b.fog('#42597a', 236, 300, .5); S.img['bg_back_11'] = b.im
    M = Layer(300); tn = ('#141d2c', .30)
    for i in range(7):      # the edge of the wood: trunks, pines, undergrowth
        x = i * 137 + rnd.randint(-14, 14); r = pine(20 + i, rnd.uniform(1.05, 1.3)) if i % 3 else fin(*dead_tree(60 + i, rnd.randint(170, 214), 10), 340, 300, 170, 270); one(r, x, 296, M, tint=('#16202f', .46))
    one(railfence(3, 0, 180), 300, 299, M, tint=tn) if 0 else None
    for i in range(13): x = i * 74 + rnd.randint(-19, 19); one(fin(*grass(i, 12, rnd.randint(12, 20), ('#3c5a48', '#28402f', '#5a7a58')), 60, 50, 30, 38), x, 301, M, tint=tn)
    for x, sd in ((412, 4), (905, 9)): one(pebble(sd, 11, '#5a6070'), x, 300, M, tint=tn)
    one(log(3, 74, 8), 236, 300, M, tint=tn); M.fog('#3d5474', 262, 300, .34); S.img['bg_mid_11'] = M.im
    S.add('lamp', many(lambda p: roadlamp(p), 8, 80, 160, 30, 146, ('#141d2c', .06)), 'mid', [(160, 302, 0), (480, 302, .35), (800, 302, .7)], fps=6)
    S.add('lampglow', ([Image.new('RGBA', (2, 2), (255, 208, 112, 1))], 1, 1), 'mid', [(183, 200, 0), (503, 200, .35), (823, 200, .7)], fps=0, glow=['#ffbe5a', 62, .20])
    S.add('mist', ([mist(1, col='#5f7aa0'), mist(4, col='#5f7aa0'), mist(7, col='#5f7aa0')], 0, 0), 'midfront', [(40, 266, 0), (420, 272, .4), (760, 262, .7)], fps=0, vx=9); S.add('mistg', ([mist(2, 300, 30, '#5f7aa0', a=(14, 10)), mist(6, 300, 30, '#5f7aa0', a=(14, 10))], 0, 0), 'ground', [(80, 306, 0), (600, 326, .6)], fps=0, vx=14)
    S.add('bat', bat_frames('#141b2e'), 'sky', [(0, 70, 0), (0, 120, .5)], fps=14, fly=62)
    X, Y = floor_xy(); q = fbm(X, Y * 3.2, 240, 5, 4); n = fbm(X, Y, 28, 11, 3); yy = Y / Y.max(); ed = np.minimum(yy, 1 - yy) + .10 * (q - .5) + .05 * (n - .5); grassy = ed < .105; w1, w2 = (np.abs(yy + .05 * (q - .5) - c) < .035 + .02 * (n - .5) for c in (.36, .66)); m = Mats(dirt='#6a503c', pale='#7e6248', rut='#4c382c', grass='#36503c', tuft='#48664a'); Mx = np.where(n > .60, m('pale'), m('dirt')); Mx = np.where(w1 | w2, m('rut'), Mx); Mx = np.where(grassy, np.where(n > .55, m('tuft'), m('grass')), Mx)
    H = 14 * q + 8 * n + 2 * fbm(X, Y, 12, 3, 1) - 4.5 * (w1 | w2) + 3 * grassy; g = relief(H, Mx, m, 1.0, .64, .62); lip(g, '#0e131c')
    for i, (x, y) in enumerate(spots(rnd, 70, 10, 236, 30)):
        if y < 34 or y > 208: drop(g, *(lambda r: (tint(r[0], '#141d2c', .2), x, y, r[1], r[2]))(fin(*grass(i, 9, 11, ('#3f5e4a', '#2a4433', '#5c7d5a')), 60, 40, 30, 30, out=(18, 24, 26))))
        else: drop(g, *(lambda r: (tint(r[0], '#1c2230', .22), x, y, r[1], r[2]))(pebble(i, rnd.uniform(2.6, 6), '#76706c')), sh=7)
    a = np.array(g.im.convert('RGBA')).astype(float); gx, gy = np.meshgrid(np.arange(a.shape[1]), np.arange(a.shape[0])); L = np.zeros(gx.shape)      # pools of light under the lanterns, in three steps
    for cx in (183, 503, 823): d = np.hypot(gx - cx, (gy - 26) * 2.3); L += np.select([d < 74, d < 118, d < 168], [.62, .36, .16], 0)
    k = np.clip(L, 0, .7)[..., None]; a[..., :3] = a[..., :3] * (.66 + .62 * k) + np.array((60, 34, 4)) * k * .8; a[..., 2] += 8 * (1 - k[..., 0]); g.im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    S.img['bg_ground_11'] = g.im; return S
# ------------------------------------------------------------------------------------------------ v71: the Spooky Swamp and the Cursed Castle
def hut(ph=0):
    """a witch lives here: a crooked house on four crooked legs, a roof like a hat, two windows and a door that glow"""
    s = scene(24, 6, 1.0); m = Mats(w='#4a3a30', w2='#34281f', roof='#3c3448', roof2='#2a2434', lit=dict(c='#b8f05a', flat=True), hot=dict(c='#f0ffc0', flat=True), st='#4c4a50', dark='#0e0c12')
    for x, z, q in ((-24, -14, -7), (22, -14, 6), (-22, 14, -4), (22, 14, 8)): s.group(.6); s.chain(m('w2'), [V(x + q, 0, z * 1.3), V(x + q * .2, 18, z * 1.05), V(x, 42, z)], [3.4, 2.6, 2.8])
    s.group(); box(s, m('w2'), -32, 40, -21, 33, 45, 21, .4); s.group(); s.box(m('w'), V(0, 63, 0), (25, 19, 17), rz(-3), .4); g = s.g; s.tex.append(({g}, planks(5, 3, True)))
    for x, y, r in ((-12, 66, 5.4), (13, 68, 4.6)): s.group(); s.ell(m('w2'), V(x, y, -17), (r + 1.6, r + 1.6, 1.6)); s.group(); s.ell(m('lit'), V(x, y, -18.4), (r, r, 1.2)); s.group(); s.cone(m('w2'), V(x - r, y, -19.6), V(x + r, y, -19.6), .7); s.cone(m('w2'), V(x, y - r, -19.6), V(x, y + r, -19.6), .7)
    s.group(); box(s, m('lit'), -2.4, 46, -18.6, 5.4, 60, -17, .3); s.group(1.2); s.chain(m('roof'), [V(-2, 80, 0), V(0, 96, 0), V(6, 112, 0), V(16, 124, 0), V(27, 126, 0)], [27, 18, 10.5, 5, 1.2]); rg = s.g; s.tex.append(({rg}, bricks(8, 6, 4, .28, .1))); s.group(.4)
    for k in range(18): t = k / 18 * math.tau; o = V(-2 + 26 * math.cos(t), 77, 24 * math.sin(t)); s.cone(m('roof2'), o, o + V(5 * math.cos(t), -8 - 3 * math.sin(k * 2.3), 5 * math.sin(t)), 3.0, .7)
    s.group(.4); s.chain(m('st'), [V(-18, 84, 4), V(-21, 100, 4), V(-19, 112, 4)], [4.4, 4.0, 4.6]); s.group(.3)
    for k in range(5): u = (k / 5 + ph) % 1; s.ell(m('roof2'), V(-19 + 14 * u * u + 3 * math.sin(k * 2 + ph * 6), 114 + 40 * u, 4), (3 + 6 * u, 2.6 + 4.6 * u, 3 + 5 * u)) if u < .86 else None
    s.group(.4); [s.box(m('w'), V(-40 - 6 * k, 36 - 8 * k, -4), (4.4, 1.2, 8), rz(4), .3) for k in range(4)]; return s, m
def cattail(seed, p=0):
    s = scene(20, 6); m = Mats(g='#4a6a3c', g2='#33502f', c='#5e3c22'); r = random.Random(seed)
    for k in range(9): x, h, b = r.uniform(-13, 13), r.uniform(30, 58), r.uniform(-9, 9) + 3 * math.sin(p * math.tau + k); s.group(.2); s.chain(m('g' if k % 2 else 'g2'), [V(x, 0, k % 3 * 3), V(x + b * .3, h * .55, k % 3 * 3), V(x + b, h, k % 3 * 3)], [1.3, 1.1, .5]); (s.group(.2), s.cone(m('c'), V(x + b * .74, h * .80, k % 3 * 3 - 1), V(x + b, h * .99, k % 3 * 3 - 1), 2.6, 2.4)) if k % 3 == 0 else None
    return s, m
def swamptree(seed, r=20, H=330):
    """a fat trunk standing on roots like stilts, out of the water"""
    q = random.Random(seed); s = scene(20 + seed * 11 % 30, 5); m = Mats(w='#3c3a2c', w2='#2b2a22', moss='#4a6a34'); lean = q.uniform(-16, 16); s.group(2); P = [V(lean * (t ** 1.5) + 4 * math.sin(t * 5 + seed), 38 + (H - 38) * t, 0) for t in np.linspace(0, 1, 7)]; s.chain(m('w'), P, [r * (1 - .45 * t) for t in np.linspace(0, 1, 7)]); g = s.g
    for k in range(9): a = k / 9 * math.tau + q.random(); R = r * q.uniform(1.7, 2.6); s.group(1.2); s.chain(m('w' if math.sin(a) < 0 else 'w2'), [V(0, 62 + 8 * math.sin(k * 3), 0), V(math.cos(a) * r * .9, 40, math.sin(a) * r * .8), V(math.cos(a) * R * .85, 18, math.sin(a) * R * .6), V(math.cos(a) * R, -4, math.sin(a) * R * .6)], [r * .5, r * .34, r * .24, r * .2]); s.tex.append(({s.g}, grain(seed + k, .4, .2, .3)))
    s.br = []
    for k in range(5): y = 150 + 32 * k; sd = 1 if k % 2 else -1; o = V(lean * ((y - 38) / (H - 38)) ** 1.5, y, 0); e = o + V(sd * q.uniform(40, 74), q.uniform(16, 44), 0); s.group(1); s.chain(m('w'), [o, (o + e) / 2 + V(0, -7, 0), e, e + V(sd * 14, 12, 0)], [r * .3, r * .2, r * .13, 1.0]); s.br.append([s.pt(v)[:2] for v in (o, (o + e) / 2 + V(0, -7, 0), e, e + V(sd * 14, 12, 0))])      # (br: where the branches are in the picture, for whatever hangs on them)
    s.tex.append(({g}, both(grain(seed, .4, .16, .3), topcover(m('moss'), .5, seed)))); return s, m
def moss_(seed, br, L=44, p=0, t0=.34, t1=.97):
    """moss on a branch: every strand is tied to the branch at a place of its own and hangs straight down from there, longer in some places than in others. br = the branch in the picture (px, y up)"""
    s = scene(0, 0); m = Mats(a='#4c6440', b='#384e32', c='#5a7448'); r = random.Random(seed); B = np.array(br, float); D = np.hypot(*np.diff(B, axis=0).T); T = np.r_[0, np.cumsum(D)] / D.sum(); at = lambda t: np.array([np.interp(t, T, B[:, 0]), np.interp(t, T, B[:, 1])]); n = max(5, int(D.sum() * (t1 - t0) / 3.1)); ph = r.uniform(0, 6)
    for k in range(n):
        u = (k + r.uniform(-.3, .3)) / (n - 1); x, y = at(t0 + (t1 - t0) * min(1, max(0, u))); clump = .5 + .5 * math.sin(ph + u * 9.5); l = L * (.22 + .78 * clump ** 1.4) * r.uniform(.7, 1.12) * min(1, .35 + 3 * u, .35 + 3 * (1 - u)); sw = 2.6 * math.sin(p * math.tau + x * .06) * l / 40; z = -k % 3 - 1.
        s.group(.2); s.chain(m('abc'[k * 7 % 5 % 3]), [V(x, y + 2.2, z), V(x + r.uniform(-.8, .8), y - 2.5, z - .6), V(x + sw * .35, y - l * .5, z), V(x + sw, y - l, z)], [1.6, 2.3, 1.7, .45])
    return s, m
def mossed(seed, tree, L=44, few=3, top=292):
    """[(branch in px round its own middle, dx, dy)]: the branches of a tree that carry moss. Nothing above `top`: the leaves are there"""
    s = tree[0]; q = random.Random(seed); o = []
    for br in sorted(s.br, key=lambda _: q.random()):
        if len(o) < few and br[2][1] < top: c = (br[1] + br[2]) / 2; o.append(([v - c for v in br], c[0], c[1]))
    return o
def frogs(col, S=.8, n=8):
    """a toad at the water's edge: it sits, its throat goes in and out, and now and then it blinks"""
    import swamp; f = []
    for i in range(n): s, m, (w, h, ax, ay) = swamp.toad('stand', i % 6, 6)[:3] if col is None else swamp.frog('stand', i % 4, 4)[:3]; f.append(tint(hd.pixels(s, m, w, h, ax, ay), '#0c1c18', .24))
    if col is None: k = .52; f = [q.resize((round(q.width * k), round(q.height * k)), Image.BOX) for q in f]; f = [Image.fromarray(np.where((np.array(q)[..., 3:] > 110), np.array(q) | np.array([0, 0, 0, 255], np.uint8), 0).astype(np.uint8), 'RGBA') for q in f]; ax, ay = round(ax * k), round(ay * k)
    return trim(f, ax, ay)
def stage12():
    """the Spooky Swamp: green dark, black water between trees that stand on their roots, one light in the distance, and a path of mud"""
    S = Stage(12); rnd = random.Random(12); f = sky(['#060d12', '#0b1a1c', '#122c2a', '#1d4038', '#30584a']); stars(f, rnd, 60, 120, ['#93b3a8', '#5f8078']); glow(f, 250, 70, [(120, '#9ad0a0', .05), (80, '#aee0b0', .07), (52, '#c4f0c0', .10)]); mo = moon(34, '#cfe8c0'); f.put(tint(mo, '#1d4038', .22), 250 - 36, 70 - 36)
    for i in range(22): one(fin(*swamptree(i % 6 + 3, rnd.uniform(5, 9), 300), 420, 380, 210, 350), i * 44 + rnd.randint(-12, 12), 288 + rnd.randint(-5, 4), f, tint=('#1c4038', .80))
    f.fog('#3a6a54', 200, 300, .5); S.img['bg_far_12'] = f.im
    S.add('hut', many(lambda p: hut(p), 8, 190, 230, 88, 212, ('#1c4038', .22)), 'far', [(500, 288, 0)], fps=3, glow=['#a8f050', 74, .10, 0, -66], span=1920)
    S.add('cloud1', ([cloud(5, 170, 16, '#16302c')], 0, 0), 'far', [(40, 34, 0), (430, 18, 0), (760, 58, 0)], vx=4)
    b = Layer(300); fg = ('#14302a', .56)
    hang = []
    for i in range(10):
        if i in (4, 5): rnd.random(); continue
        tr = swamptree(i % 5 + 11, rnd.uniform(11, 16), 330); x, y = i * 96 + rnd.randint(-18, 18), 288 + rnd.randint(-3, 5); one(fin(*tr, 460, 400, 230, 370), x, y, b, tint=fg); hang += [(br, x + dx, y - dy) for br, dx, dy in mossed(i, tr, few=3)]
    for i in range(10): rnd.randint(40, 80), rnd.randint(-4, 46)
    for i, (br, x, y) in enumerate(hang): one(fin(*moss_(i, br, 26 + i * 11 % 22), 150, 150, 75, 60), x, y, b, tint=fg)
    a = np.array(b.im); Y, X = np.mgrid[0:300, 0:W]; wv = np.sin(Y * 1.7 + np.sin(X / 960 * math.tau * 9) * 1.6 + np.sin(X / 960 * math.tau * 23) * .7); w0 = Y > 262; c = np.where((wv > .86)[..., None], np.array(hx('#4c7a68')), np.where((wv > .2)[..., None], np.array(hx('#1a3a34')), np.array(hx('#142e2a')))); a[w0, :3] = c[w0]; a[w0, 3] = 255; b.im = Image.fromarray(a, 'RGBA')      # black water
    for i in range(16): one(fin(*cattail(i), 70, 90, 35, 76), i * 60 + rnd.randint(-14, 14), 282 + rnd.randint(-6, 6), b, tint=('#17352c', .5))
    b.fog('#3f6e58', 226, 300, .42); S.img['bg_back_12'] = b.im
    M = Layer(300); tn = ('#0c1c18', .26); hills(M, 21, 314, 22, '#2e3a28', n=12, tex=mottle(9, 3, .3, .1), fog=('#0e1f1a', .2))
    hang = []
    for x, sd, r in ((84, 31, 23), (330, 32, 19), (690, 33, 26), (880, 34, 20)): tr = swamptree(sd, r, 340); one(fin(*tr, 520, 420, 260, 390), x, 299, M, tint=tn); hang += [(br, x + dx, 299 - dy) for br, dx, dy in mossed(sd, tr)]
    one(log(1, 88, 9), 236, 300, M, tint=tn); one(log(4, 66, 8), 742, 301, M, tint=tn)
    for i in range(13): one(fin(*cattail(i + 30), 70, 90, 35, 76), i * 75 + rnd.randint(-12, 12), 302, M, tint=tn)
    for i in range(6): one(pebble(i + 3, rnd.uniform(6, 11), '#4c5a50'), i * 161 + 50, 301, M, tint=tn)
    for x, sd in ((170, 1), (520, 3), (806, 5)): one(mushroom(sd, 1.1, '#7a5ac8'), x, 301, M, tint=('#0c1c18', .12))
    for i in range(12): M.put(tint(foliage(90 + i % 5, 170, 56, '#28442c'), '#0c1c18', .36), i * 80 - 70, -44 + rnd.randint(-8, 8))
    M.fog('#31584a', 266, 300, .24); S.img['bg_mid_12'] = M.im
    for i, (br, x, y) in enumerate(hang): S.add('moss%d' % i, many(lambda p: moss_(i + 5, br, 34 + i * 13 % 26, p), 8, 160, 160, 80, 60, tn), 'mid', [(round(x), round(y), (x * .13) % 1)], fps=5)
    S.add('reeds', many(lambda p: cattail(77, p), 8, 70, 90, 35, 76, ('#0c1c18', .14)), 'mid', [(x, 303, (x * .37) % 1) for x in (22, 300, 470, 690, 948)], fps=5)
    S.add('toad', frogs(None), 'mid', [(248, 288, .1), (930, 302, .6)], fps=6); S.add('frog', frogs(1, 1.0), 'mid', [(214, 287, .3), (424, 303, 0), (560, 303, .5), (752, 288, .8)], fps=5)
    S.add('mist', ([mist(1, 260, 30, '#7fb498', (30, 24)), mist(5, 260, 30, '#7fb498', (30, 24))], 0, 0), 'midfront', [(40, 254, 0), (360, 266, .6), (640, 254, 0), (860, 268, .6)], fps=0, vx=9); S.add('mistg', ([mist(2, 300, 30, '#6f9c86', (15, 12))], 0, 0), 'ground', [(100, 306, 0), (600, 324, 0)], fps=0, vx=13)
    X, Y = floor_xy(); q = fbm(X, Y * 2.2, 190, 61, 4); n = fbm(X, Y, 26, 63, 3); yy = Y / Y.max(); ed = np.minimum(yy, 1 - yy) + .12 * (q - .5) + .05 * (n - .5); grassy = ed < .10; pool = (fbm(X, Y * 2.8, 150, 65, 3) + .03 * n > .655) & (ed > .13); shine = pool & (np.sin(Y * .7 + np.sin(X / 960 * math.tau * 14) * 1.5) > .90); m = Mats(mud='#4a3a28', wet='#392c20', pale='#5c4a34', grass='#2e4a2e', tuft='#40623a', pool=dict(c='#1c2c28', flat=True), sh=dict(c='#6c9484', flat=True), rim='#2c2318')
    Mx = np.where(n > .60, m('pale'), np.where(q < .46, m('wet'), m('mud'))); rim = (fbm(X, Y * 2.8, 150, 65, 3) + .03 * n > .635) & (ed > .12); Mx = np.where(rim, m('rim'), Mx); Mx = np.where(grassy, np.where(n > .55, m('tuft'), m('grass')), Mx); Mx = np.where(pool, m('pool'), Mx); Mx = np.where(shine, m('sh'), Mx); H = 22 * q + 13 * n + 3 * fbm(X, Y, 14, 67, 2) + 3 * grassy; H = np.where(pool, H.mean() - 6, H); g = relief(H, Mx, m, 1.15, .66, .66); lip(g, '#0a1412')
    for i, (x, y) in enumerate(spots(rnd, 56, 12, 236, 34)):
        if pool[int(y), int(x) % W]: continue
        k = i % 7
        if y < 34 or y > 206 or k in (1, 4): r = fin(*grass(i, 9, 10, ('#41643a', '#2a442c', '#5e8450')), 60, 40, 30, 30); drop(g, tint(r[0], '#12201a', .22), x, y, r[1], r[2])
        elif k == 0: r = bones(i, .8); drop(g, tint(r[0], '#141c18', .34), x, y, r[1], r[2], 7)
        elif k == 3: r = mushroom(i, .7, '#7a5ac8', n=2); drop(g, tint(r[0], '#12201a', .2), x, y, r[1], r[2], 6)
        else: r = pebble(i, rnd.uniform(3, 6), '#55604f'); drop(g, tint(r[0], '#12201a', .24), x, y, r[1], r[2], 7)
    S.img['bg_ground_12'] = g.im; return S
CW = dict(st='#5a6078', st2='#474c62', st3='#6c7288', dark='#0c0e18', night=dict(c='#1c2c54', flat=True), moonl=dict(c='#7f9ad4', flat=True), lead='#20242e', cloth='#7a1f2c', cloth2='#5a1620', gold='#b08a3c', wood='#4a3424', wood2='#34241a', iron='#3a3e4c', bone='#cfc6a8', hole='#141018', wax='#d8d0b0', flame_=dict(c='#ffb040', flat=True), hot=dict(c='#fff0b0', flat=True))
def gothic(w=34, h=122, broken=0):
    """a tall pointed window: moonlight in small leaded panes, some of them gone"""
    s = scene(0, 0); m = Mats(**CW); H = h * .72; pts = lambda R, y0: [V(-R, y0, 0), V(-R, H, 0), V(-R * .72, H + (h - H) * .62, 0), V(0, h, 0), V(R * .72, H + (h - H) * .62, 0), V(R, H, 0), V(R, y0, 0)]; P = pts(w, 0); s.group(); [s.quad(m('night'), V(p[0], 0, 3), V(q[0], 0, 3), q + V(0, 0, 3), p + V(0, 0, 3), .4) for p, q in zip(P[1:], P[2:-1])]; g = s.g; r = np.random.RandomState(int(w * 7 + h) + broken)
    gone = {(r.randint(-3, 3), r.randint(0, 9)) for _ in range(6 + broken * 5)}; cell = lambda p: (np.floor(p[:, 0] / 11), np.floor(p[:, 1] / 13))
    def panes(p, n, mm): a, b = cell(p); hole = np.array([(int(u), int(v)) in gone for u, v in zip(a, b)], bool); edge = (np.mod(p[:, 0], 11) < 1.3) | (np.mod(p[:, 1], 13) < 1.3); lit = np.mod(a * 3 + b * 5, 7) < 3; return np.where(edge, m('lead'), np.where(hole, m('dark'), np.where(lit, m('moonl'), 0)))
    s.tex.append(({g}, panes)); s.group(.6); s.chain(m('st3'), P, [5.2] * 7); s.group(); box(s, m('st3'), -w - 9, -7, -5, w + 9, 0, 8, .5); s.group(); s.cone(m('st'), V(0, 0, -1), V(0, H + 8, 0), 2.0); return s, m
def pier_(h=292, seed=1):
    """half a pillar against the wall, with a carved foot and head"""
    s = scene(18, 4); m = Mats(**CW); s.group(); s.cone(m('st'), V(0, 16, 0), V(0, h - 26, 0), 15.5, 14.5); s.tex.append(({s.g}, lambda p, n, mm: np.where(np.mod(np.arctan2(p[:, 2], p[:, 0]) * 3.2, 1) < .16, -1, np.where(np.mod(p[:, 1] + 7, 46) < 1.5, -2, 0)))); [(s.group(), box(s, m('st3'), -r, y, -r, r, y + k, r, .6)) for r, y, k in ((22, 0, 9), (18.5, 9, 7), (18.5, h - 28, 7), (23, h - 21, 9))]
    r = random.Random(seed); s.group(); [s.ell(m('dark'), V(r.uniform(-14, 14), r.uniform(40, 230), -15), (1.0, r.uniform(8, 18), 2), rz(r.uniform(-24, 24))) for _ in range(4)]; return s, m
def stair(broken=1):
    """a flight of steps up to nowhere: the upper half has come down"""
    s = scene(14, 9); m = Mats(**CW); n = 11
    for k in range(n): s.group(.3); box(s, m('st3' if k % 2 else 'st'), k * 13, 0 if k < 7 else k * 10 - 26 + 4 * (k % 2), -16, k * 13 + 13.6, k * 10 + 10, 17, .6)
    g = random.Random(4); s.group(); s.chain(m('wood'), [V(-3, 8, -17), V(-3, 34, -17)], [2.6, 2.4]); s.group(); s.ell(m('gold'), V(-3, 37, -17), (3.6, 3.6, 3.6)); s.group(); s.cone(m('wood'), V(-3, 30, -17), V(72, 88, -17), 1.9); [(s.group(), s.cone(m('wood2'), V(6 + 13 * k, 10 + 10 * k, -17), V(6 + 13 * k, 36 + 10.2 * k, -17), 1.2)) for k in range(6) if k != 3]
    for k in range(13): s.group(); x = g.uniform(96, 176); s.box(m('st' if k % 2 else 'st2'), V(x, g.uniform(2, 9) + max(0, 14 - abs(x - 132) * .5) * g.random(), g.uniform(-14, 14)), (g.uniform(3, 9), g.uniform(3, 6), g.uniform(3, 8)), ry(g.uniform(0, 90)) @ rz(g.uniform(-30, 30)), .7)
    return s, m
def flag(ph=0, seed=1, w=22, h=112):
    """a long banner, more hole than cloth"""
    s = scene(0, 0); m = Mats(**CW); a = ph * math.tau; s.group(); s.cone(m('gold'), V(-w - 6, 0, 0), V(w + 6, 0, 0), 2.0); [(s.group(), s.ell(m('gold'), V(z * (w + 7), 0, 0), (3, 3, 3))) for z in (-1, 1)]; n = 12; R = random.Random(seed); G = [[V(x * w * (1 - .06 * r / n) + 2.6 * math.sin(a + r * .5) * r / n, -h * r / n + (R.uniform(-13, 9) if r == n else 0), 2.2 * math.sin(a + r * .6 + x)) for x in np.linspace(-1, 1, 7)] for r in range(n + 1)]; s.group(.4); [s.quad(m('cloth'), G[r][k], G[r][k + 1], G[r + 1][k + 1], G[r + 1][k], .6) for r in range(n) for k in range(6)]
    H_ = [(R.uniform(-.8, .8) * w, -R.uniform(.25, .95) * h, R.uniform(3, 8)) for _ in range(6)]
    def t(p, nn, mm): x, y = p[:, 0], p[:, 1]; hole = np.zeros(len(p), bool); [hole.__ior__(np.hypot(x - q[0], (y - q[1]) * .6) < q[2] * (1 + .3 * np.sin(np.arctan2(y - q[1], x - q[0]) * 5))) for q in H_]; crest = (np.abs(np.hypot(x, (y + h * .36)) - 9.5) < 1.6) | (np.abs(x) < 1.4) & (np.abs(y + h * .36) < 9) | (np.abs(y + h * .36) < 1.4) & (np.abs(x) < 9); return np.where(hole, m('dark'), np.where(crest | (np.abs(np.abs(x) - w * .86) < 1.0), m('gold'), 0))
    s.tex.append(({s.g}, t)); return s, m
def cobweb(seed=1, R_=64, side=1):
    im = Image.new('RGBA', (R_ + 6, R_ + 6), (0, 0, 0, 0)); from PIL import ImageDraw; d = ImageDraw.Draw(im); r = random.Random(seed); A = [math.radians(t) for t in (0, 17, 35, 54, 72, 90)]; L = [R_ * r.uniform(.82, 1) for _ in A]; q = lambda k, u: (1 + math.cos(A[k]) * L[k] * u, 1 + math.sin(A[k]) * L[k] * u); [d.line((*q(k, 0), *q(k, 1)), fill=(190, 198, 216, 120)) for k in range(6)]
    for u in (.2, .36, .52, .7, .88): [d.line((*q(k, u), *((q(k, u)[0] + q(k + 1, u)[0]) / 2 * .97, (q(k, u)[1] + q(k + 1, u)[1]) / 2 * .97), *q(k + 1, u)), fill=(190, 198, 216, 100)) for k in range(5)]
    return im if side > 0 else im.transpose(Image.FLIP_LEFT_RIGHT)
def emptysuit():
    """a suit of armour on its stand: the same steel as the one that walks, but with nothing behind the slit"""
    import cast, knights, math as _m; dk = ('#0a0d16',) * 5; st = dict(knights.ARMOUR, k=1.0, c=dict(knights.ARMOUR['c'], **{q: dk for q in ('spirit', 'top', 'pants')})); po = knights.haunted(st, 'stand', 0, 8); po.update(eye=0., hyy=0., hf=(24, 44, 11), sd=(.12, .99, .05), lean=0, py=-.5, ff=(6, 0, 10, 0), fn=(-5, 0, -10, 0)); b = cast.humanoid(st, po); im = hd.pixels(b.s, b.m.l, 360, 320, 180, 240); return trim([im], 180, 240)
def candles(ph=0):
    s = scene(12, 8); m = Mats(**CW); s.group(.4); s.chain(m('iron'), [V(0, 0, 0), V(0, 74, 0)], [2.2, 1.8]); [(s.group(.3), s.chain(m('iron'), [V(0, 4, 0), V(9 * math.cos(t), 0, 9 * math.sin(t))], [2, 1.6])) for t in (.4, 2.5, 4.6)]; T = ((-19, 80), (0, 92), (19, 80)); s.group(.4); s.chain(m('iron'), [V(-19, 78, 0), V(-10, 66, 0), V(0, 62, 0), V(10, 66, 0), V(19, 78, 0)], [1.5] * 5); s.group(.3); s.cone(m('iron'), V(0, 74, 0), V(0, 90, 0), 1.5)
    for k, (x, y) in enumerate(T): s.group(.3); s.cone(m('iron'), V(x, y, 0), V(x, y + 2, 0), 5.0); s.group(.2); s.cone(m('wax'), V(x, y + 2, 0), V(x, y + 14, 0), 2.6, 2.4); f = 1 + .22 * math.sin(ph * math.tau + k * 2); s.group(); s.thin = {**getattr(s, 'thin', {}), s.g: 205}; s.chain(m('flame_'), [V(x, y + 16.5, 0), V(x + 1.0 * math.sin(ph * math.tau * 2 + k), y + 20 + 4 * f, 0)], [2.6, .5]); s.group(); s.ell(m('hot'), V(x, y + 17.6, -2.4), (1.2, 2.2, 1.0))
    return s, m
def deadman(seed=1):
    """somebody who sat down against the wall and never got up again"""
    s = scene(26, 10); m = Mats(**CW); b = m('bone'); s.group(.4); s.ell(b, V(0, 7, 0), (6, 4, 7)); s.chain(b, [V(-1, 8, 0), V(-4, 18, 0), V(-3, 30, 0)], [1.8, 1.7, 1.7]); [(s.group(.2), s.chain(b, [V(-4 + k * .3, 16 + 4 * k, 0), V(3, 15.4 + 4 * k, -5 * z), V(5.4, 16.4 + 4 * k, 0 * z)], [1.0, 1.1, .8])) for k in range(4) for z in (-1, 1)]; skull(s, m, V(1, 37, 0), 7.4, rz(-24)); [(s.group(.3), s.chain(b, [V(1, 7, z * 5), V(17, 13 if z < 0 else 3, z * 7), V(31, 2, z * 8), V(36, 4, z * 8)], [2.2, 1.9, 1.5, 1.3])) for z in (-1, 1)]; [(s.group(.3), s.chain(b, [V(-3, 29, z * 8), V(3, 17, z * 12), V(12, 7, z * 11)], [1.6, 1.4, 1.2])) for z in (-1, 1)]; s.group(); s.box(m('iron'), V(20, 2.4, -16), (17, .8, 2), ry(12), .3); return s, m
def stage13():
    """the Cursed Castle: a great hall nobody has swept for three hundred years. One room, like the Laboratory: nothing slides over anything else"""
    S = Stage(13); rnd = random.Random(13); s = scene(0, 0); m = Mats(a='#4c5268'); s.group(); box(s, m('a'), -W, -20, 0, 2 * W, 320, 10, .1); B_ = bricks(60, 28, 6, .18, .10); s.tex.append(({s.g}, lambda p, n, mm: B_(np.stack([np.mod(p[:, 0], W), p[:, 1], p[:, 2]], 1), n, mm))); f = Layer(300); f.put(tint(rend(s, m, W, 300, 0, 300, out=None), '#141a30', .54), 0, 0); tn = ('#101426', .28)
    for x, k in ((160, 0), (480, 1), (800, 2)): r = fin(*gothic(34, 132, k), 120, 180, 60, 160); one(r, x, 206, f, tint=('#141a30', .16)); glow(f, x, 130, [(110, '#5a78c8', .06), (74, '#7a98e0', .07)])
    for x in (0, 320, 640): one(fin(*pier_(292, x), 80, 330, 40, 312), x, 300, f, tint=tn)
    s = scene(0, 0); m = Mats(a='#4a5064', b='#383d50'); s.group(); box(s, m('a'), -W, 0, 0, 2 * W, 14, 6, .3); s.group(); box(s, m('b'), -W, 14, 0, 2 * W, 17, 8, .3); f.put(tint(rend(s, m, W, 30, 0, 24), '#141a30', .34), 0, 276)
    for x, y, sd, R_ in ((24, 28, 1, 62), (344, 20, 1, 70), (664, 30, 1, 56)): f.put(cobweb(sd + x, R_, 1), x, y)
    for x, y, R_ in ((228, 22, 66), (552, 30, 58), (872, 20, 70)): f.put(cobweb(x, R_, -1), x, y)
    f.fog('#2c3a66', 214, 300, .26); S.img['bg_far_13'] = f.im; S.img['bg_back_13'] = Layer(300).im; S.img['bg_mid_13'] = Layer(300).im; SP_ = 1920; still = lambda name, r, x, y=300: S.add(name, ([tint(r[0], *tn)], r[1], r[2]), 'mid', [(x, y, 0)], fps=0, span=SP_)
    a = emptysuit(); still('suit', (a[0][0], a[1], a[2]), 74); still('suit2', (a[0][0].transpose(Image.FLIP_LEFT_RIGHT), a[0][0].width - a[1], a[2]), 1040); still('suit3', (a[0][0], a[1], a[2]), 1530)
    still('dead1', fin(*deadman(1), 100, 80, 40, 60), 700); d_ = fin(*deadman(2), 100, 80, 40, 60); still('dead2', (d_[0].transpose(Image.FLIP_LEFT_RIGHT), d_[0].width - d_[1], d_[2]), 1420); q_ = column(74, 3, True, 13, dict(STONE)); still('col', q_ if isinstance(q_[0], Image.Image) else fin(*q_, 120, 130, 60, 116), 1222)
    for i, xs in enumerate(((250, 1210), (890, 1850))): S.add('flag%d' % i, many(lambda p: flag(p, i + 1), 8, 70, 150, 35, 8, tn), 'mid', [(x, 34, (x * .13) % 1) for x in xs], fps=6, span=SP_)
    S.add('candle', many(lambda p: candles(p), 6, 60, 130, 30, 116, ('#101426', .08)), 'mid', [(322, 303, 0), (960, 303, .4), (1290, 303, .7), (1660, 303, .2)], fps=9, glow=['#ffb850', 70, .17, 0, -96], span=SP_)
    S.add('chain', many(lambda p: hangchain(2, 96, p, True), 8, 90, 220, 45, 10, tn), 'mid', [(576, 0, 0), (1130, 0, .5)], fps=5, span=SP_); S.add('mist', ([mist(1, 260, 24, '#6f86c4', (20, 14)), mist(5, 260, 24, '#6f86c4', (20, 14))], 0, 0), 'midfront', [(40, 272, 0), (560, 278, .6)], fps=0, vx=8)
    X, Y = floor_xy(); row = np.floor(Y / 60); w_ = 80.; u = X + (row % 2) * w_ / 2; col = np.floor(np.mod(u, W) / w_); dx = np.mod(u, w_) - w_ / 2; dy = np.mod(Y, 60) - 30; d = 1 - np.maximum(0, (np.abs(dx) / 38.6) ** 9 + (np.abs(dy) / 28) ** 9); d = np.clip(d, -.2, 1); m = Mats(a='#565c74', b='#4a5068', c='#646a80', gap='#1c2030', rug='#6c1c2a', rug2='#54141f', trim_='#a07c38'); n = fbm(X, Y, 24, 93, 3); crack = np.abs(fbm(X, Y * 1.4, 110, 97, 3) - .5) < .006
    Mx = np.where(d <= 0, m('gap'), np.where(h2(col, row, 5) < .3, m('b'), np.where(h2(col, row, 5) > .8, m('c'), m('a')))); H = 7 * np.sqrt(np.clip(d, 0, 1)) + 3 * n + h2(col, row, 8) * 3; H = np.where(crack, H - 5, H); Mx = np.where(crack, m('gap'), Mx); yy = Y / Y.max(); ra = fbm(X, Y * 2, 60, 99, 3); e_ = np.abs(yy - .50); rug = (e_ < .20 - .05 * (ra > .60)) & ~((fbm(X, Y * 2, 90, 95, 3) > .655)); tr = rug & (np.abs(e_ - .165) < .010); Mx = np.where(rug, np.where(n > .44, m('rug'), m('rug2')), Mx); Mx = np.where(tr, m('trim_'), Mx); H = np.where(rug, 9 + 2.4 * n + 1.6 * fbm(X, Y, 12, 5, 2), H); g = relief(H, Mx, m, .8, .70, .6); lip(g, '#0e1222', 4)
    for i, (x, y) in enumerate(spots(rnd, 24, 14, 234, 64)):
        k = i % 5
        if k in (0, 3): r = bones(i, .85); drop(g, tint(r[0], '#141a2c', .3), x, y, r[1], r[2], 8)
        elif k == 1: s = scene(30, 20); mm = Mats(**CW); skull(s, mm, V(0, 6, 0), 6.4, ry(i * 70)); r = fin(s, mm, 40, 30, 20, 22); drop(g, tint(r[0], '#141a2c', .2), x, y, r[1], r[2], 7)
        else: r = pebble(i, rnd.uniform(3, 7), '#5c6278'); drop(g, tint(r[0], '#141a2c', .22), x, y, r[1], r[2], 7)
    S.img['bg_ground_13'] = g.im; return S
# ------------------------------------------------------------------------------------------------ v72: the Creepy Carnival
FAIR = dict(red='#a83238', cream='#d8c8a0', dark='#1c1218', wood='#6a4a34', wood2='#4a3226', iron='#5a5468', rust='#8a5238', gold='#c8963c', blue='#3a5c92', teal='#3c7c7c', hole='#120a12', bulb=dict(c='#ffd878', flat=True), dead=dict(c='#5c4c48', flat=True), pale='#e4d8b8', pop='#e8d8a0', skin='#c89a78')
def ragged(p, holes):
    h = np.zeros(len(p), bool)
    for x, y, r_ in holes: q = np.arctan2(p[:, 1] - y, p[:, 0] - x); h |= np.hypot(p[:, 0] - x, (p[:, 1] - y) * .55) < r_ * (1 + .34 * np.sin(q * 5 + x) + .16 * np.sin(q * 9))
    return h
def bigtop(seed=1, R_=110, h=74, H=120, c1='red', c2='cream', ph=0):
    """a circus tent: striped walls, a sagging roof to a pole with a pennant, long tears you can see the dark through"""
    s = scene(12, 5); m = Mats(**FAIR); rnd = random.Random(seed); n = 32; g = []; P = lambda a, r, y: V(r * math.cos(a), y, r * .55 * math.sin(a)); sag = lambda t: h + (H - h) * t ** 1.7
    for k in range(n):
        a0, a1 = math.tau * k / n, math.tau * (k + 1) / n; mt = m(c1 if k % 4 < 2 else c2); s.group(.3); g.append(s.g); s.quad(mt, P(a0, R_, 0), P(a1, R_, 0), P(a1, R_, h), P(a0, R_, h), 1.0)
        for j in range(4): t0, t1 = j / 4, (j + 1) / 4; s.quad(mt, P(a0, (R_ + 8) * (1 - t0) + 2, sag(t0) + 2), P(a1, (R_ + 8) * (1 - t0) + 2, sag(t0) + 2), P(a1, (R_ + 8) * (1 - t1) + 2, sag(t1) + 2), P(a0, (R_ + 8) * (1 - t1) + 2, sag(t1) + 2), 1.0)
        s.group(.2); am = (a0 + a1) / 2; L = 11 + 5 * math.sin(k * 2.7); s.tri(m(c2 if k % 4 < 2 else c1), P(a0, R_ + 9, h + 3), P(a1, R_ + 9, h + 3), P(am, R_ + 10, h - L), 1.0)
    H_ = [(rnd.uniform(-.8, .8) * R_, rnd.uniform(8, H * .78), rnd.uniform(5, 12)) for _ in range(7)] + [(rnd.uniform(-.5, .5) * R_, rnd.uniform(h * .5, H * .7), rnd.uniform(14, 20))]
    s.tex.append((set(g), lambda p, nn, mm: np.where(ragged(p, H_), m('hole'), 0))); s.group(.4); s.tri(m('hole'), P(-math.pi / 2 - .16, R_ + 1.6, 0), P(-math.pi / 2 + .16, R_ + 1.6, 0), P(-math.pi / 2, R_ + 1.6, h * .8), 1.2); [(s.group(.2), s.tri(m(c1), P(-math.pi / 2 + q * .16, R_ + 2.4, 0), P(-math.pi / 2 + q * .27, R_ + 2.4, 2), P(-math.pi / 2, R_ + 2.4, h * .82), 1.0)) for q in (-1, 1)]
    s.group(); s.cone(m('wood'), V(0, H - 4, 0), V(0, H + 26, 0), 2.0, 1.4); s.group(); w = 3 * math.sin(ph * math.tau); s.tri(m('gold'), V(0, H + 26, 0), V(0, H + 14, 0), V(24, H + 19 + w, 2), .7); return s, m
def coaster(seed=1, w=430, gap=True):
    """what is left of the rollercoaster: a lattice of timber, a hill, a drop, and a piece of the track that is not there any more"""
    s = scene(8, 3); m = Mats(**FAIR); f = lambda x: 74 + 86 * math.sin((x / w) * math.tau * 1.05 - 1.1) * (1 - .35 * x / w) + 20 * math.sin(x * .045); n = 40; bad = (24, 28) if gap else (99, 99)
    for k in range(n + 1):
        x = w * k / n; y = max(14, f(x))
        if bad[0] < k < bad[1]: s.group(.2); s.cone(m('wood2'), V(x, 0, 0), V(x + 3, y * .45, 0), 1.3, 1.0); continue
        for z in (-9, 9): s.group(.2); s.cone(m('wood2' if z > 0 else 'wood'), V(x, 0, z), V(x, y, z), 1.5)
        for q in range(1, int(y // 24) + 1): s.group(.2); s.cone(m('wood'), V(x, q * 24, -9), V(min(w, x + w / n), q * 24, -9), 1.0) if k < n and not bad[0] <= k < bad[1] else None; (s.group(.2), s.cone(m('wood2'), V(x, q * 24 - 24, -9), V(min(w, x + w / n), q * 24, -9), .8)) if k < n and k % 2 and not bad[0] <= k < bad[1] else None
        if k < n and not bad[0] <= k < bad[1]:
            x1 = w * (k + 1) / n; y1 = max(14, f(x1))
            for z in (-8, 8): s.group(.2); s.cone(m('rust'), V(x, y + 3, z), V(x1, y1 + 3, z), 1.8)
            s.group(.2); s.cone(m('iron'), V((x + x1) / 2, (y + y1) / 2 + 2, -9), V((x + x1) / 2, (y + y1) / 2 + 2, 9), 1.0)
    if gap: x = w * 24 / n; y = max(14, f(x)); [(s.group(.2), s.chain(m('rust'), [V(x, y + 3, z), V(x + 9, y - 1, z), V(x + 15, y - 14, z)], [1.8, 1.7, 1.3])) for z in (-8, 8)]
    return s, m
def ferris(ph=0, R_=92):
    """the big wheel: it still creaks round a little when there is wind. Two of the gondolas are gone"""
    s = scene(16, 3); m = Mats(**FAIR); a0 = .10 * math.sin(ph * math.tau); c = V(0, R_ + 24, 0); q = lambda a, r, z: c + V(r * math.cos(a), r * math.sin(a), z)
    for z in (-7, 7):
        s.group(.3); s.chain(m('iron'), [q(a0 + math.tau * k / 36, R_, z) for k in range(37)], [1.7] * 37); s.group(.3); s.chain(m('iron'), [q(a0 + math.tau * k / 24, R_ * .55, z) for k in range(25)], [1.0] * 25)
        for k in range(12): s.group(.2); s.cone(m('iron' if k % 2 else 'rust'), c + V(0, 0, z), q(a0 + math.tau * k / 12, R_, z), 1.1)
        for sg in (-1, 1): s.group(.4); s.cone(m('rust'), c + V(0, 0, z * 1.6), V(sg * R_ * .55, 0, z * 1.9), 2.6, 3.2)
    s.group(); s.ell(m('gold'), c, (7, 7, 12))
    for k in range(12):
        if k in (4, 9): continue
        o = q(a0 + math.tau * k / 12, R_, 0); t = rz((14 if k == 7 else 4) * math.sin(ph * math.tau + k)); s.group(.2); s.cone(m('iron'), o + V(0, 0, -7), o + V(0, 0, 7), .9); s.group(.3); w = m(('red', 'blue', 'gold', 'teal')[k % 4]); s.box(w, o + t @ V(0, -13, 0), (8.4, 4.6, 6.4), t, 1.4); s.group(.2); s.tri(w, o + t @ V(-9.5, -2, -5), o + t @ V(9.5, -2, -5), o + t @ V(0, 3.5, 0), 1.0); [(s.group(), s.cone(m('iron'), o + t @ V(x, -9, -5), o + t @ V(x, -2, -5), .7)) for x in (-7, 7)]
    return s, m
def carousel(ph=0):
    """horses that stopped in the middle of a jump under a torn striped roof"""
    s = scene(14, 7); m = Mats(**FAIR); R_ = 62; P = lambda a, r, y: V(r * math.cos(a), y, r * .5 * math.sin(a)); n = 24; g = []; s.group(); s.ell(m('wood'), V(0, 4, 0), (R_, 4.5, R_ * .52)); s.group(); s.cone(m('gold'), V(0, 4, 0), V(0, 78, 0), 9, 8)
    for k in range(n):
        a0, a1 = math.tau * k / n, math.tau * (k + 1) / n; mt = m('red' if k % 4 < 2 else 'cream'); s.group(.3); g.append(s.g); s.quad(mt, P(a0, R_ + 4, 78), P(a1, R_ + 4, 78), P(a1, 4, 112), P(a0, 4, 112), 1.0); s.group(.2); am = (a0 + a1) / 2; s.tri(m('gold'), P(a0, R_ + 5, 79), P(a1, R_ + 5, 79), P(am, R_ + 5, 68 - 2 * (k % 3)), 1.0)
    H_ = [(-30, 92, 9), (24, 88, 12), (4, 101, 7)]; s.tex.append((set(g), lambda p, nn, mm: np.where(ragged(p, H_), m('hole'), 0))); s.group(); s.ell(m('gold'), V(0, 114, 0), (4, 5, 4))
    for k in range(7):
        a = math.tau * k / 7 + .3; o = P(a, R_ * .78, 0); y = 30 + 9 * math.sin(k * 2.1); w = m(('pale', 'blue', 'teal', 'pale')[k % 4]); s.group(.2); s.cone(m('gold'), o + V(0, 6, 0), o + V(0, 78, 0), 1.2)
        if k == 5: continue
        s.group(.8); s.ell(w, o + V(0, y, 0), (13, 6.6, 5.4)); s.cone(w, o + V(9, y + 3, 0), o + V(17, y + 14, 0), 4.6, 3.2); s.cone(w, o + V(17, y + 14, 0), o + V(24, y + 10, 0), 3.2, 2.0); [s.chain(w, [o + V(x, y - 4, z), o + V(x + dx, y - 11, z), o + V(x + dx * 1.7, y - 17, z)], [2.2, 1.7, 1.2]) for x, dx, z in ((8, 6, -3), (7, 2, 3), (-9, -4, -3), (-8, -7, 3))]; s.group(.3); s.chain(m('dark'), [o + V(17, y + 17, 0), o + V(11, y + 11, 0), o + V(6, y + 6, 0)], [1.6, 1.9, 1.2]); s.chain(m('dark'), [o + V(-12, y + 2, 0), o + V(-19, y - 3, 0), o + V(-20, y - 11, 0)], [1.6, 1.8, .6]); s.group(.2); s.box(m('red'), o + V(-1, y + 6, 0), (5, 1.6, 5.4), np.eye(3), .8)
    return s, m
def stall(kind=0, ph=0):
    """the shops: a ticket booth, a popcorn cart, a shooting gallery. Boards nailed over, awnings in rags"""
    s = scene(16, 8); m = Mats(**FAIR); rnd = random.Random(kind + 3)
    if kind == 1:      # the popcorn cart
        s.group(.6); box(s, m('red'), -34, 20, -15, 34, 48, 15, 1.4); s.group(.3); box(s, m('gold'), -36, 46, -17, 36, 50, 17, .6); s.group(.3); box(s, m('teal'), -26, 50, -12, 26, 80, 12, .8); g = s.g; s.tex.append(({g}, lambda p, n, mm: np.where((p[:, 1] < 60 + 3 * np.sin(p[:, 0] * .4)), m('pop'), np.where(np.abs(np.mod(p[:, 0] + p[:, 1] * .8, 17) - 8) < .8, m('pale'), m('hole'))))); [(s.group(.2), s.cone(m('gold'), V(x, 48, z), V(x, 84, z), 1.6)) for x in (-29, 29) for z in (-14, 14)]
        k = 12; [(s.group(.2), s.quad(m('red' if q % 2 else 'cream'), V(-40 + 80 * q / k, 84, -22), V(-40 + 80 * (q + 1) / k, 84, -22), V(-34 + 68 * (q + 1) / k, 96, 0), V(-34 + 68 * q / k, 96, 0), 1.0), s.tri(m('red' if q % 2 else 'cream'), V(-40 + 80 * q / k, 84, -22), V(-40 + 80 * (q + 1) / k, 84, -22), V(-40 + 80 * (q + .5) / k, 84 - rnd.uniform(6, 14), -22), 1.0)) for q in range(k) if q not in (3, 8)]
        for x in (-24, 27): s.group(.4); s.ring(m('gold'), V(x, 15, -17), V(0, 0, 1), 14, 1.6); [(s.group(.1), s.cone(m('wood'), V(x, 15, -17), V(x + 13 * math.cos(t), 15 + 13 * math.sin(t), -17), .9)) for t in np.linspace(0, math.pi, 5)]; s.group(); s.ell(m('gold'), V(x, 15, -18), (2.6,) * 3)
        return s, m
    w, h = (30, 86) if kind == 0 else (62, 82); g0 = s.g + 1; s.group(.6); box(s, m('blue' if kind == 0 else 'teal'), -w, 0, -14, w, h, 14, 1.0); g = s.g; op = (-w + 8, 34, w - 8, h - 12); s.tex.append(({g}, lambda p, n, mm: (lambda x, y: np.where((x > op[0]) & (x < op[2]) & (y > op[1]) & (y < op[3]), m('hole'), np.where((np.mod(x + 90, 9) < .9) & (y < 32), -2, 0)))(p[:, 0], p[:, 1]))); s.group(.4); box(s, m('wood'), -w - 3, 30, -20, w + 3, 34, -12, .8); [(s.group(.3), box(s, m('gold'), x - 2, 0, -17, x + 2, h, -13, .5)) for x in (-w + 1, w - 1)]
    n = 8 if kind == 0 else 14; W_ = w + 8      # the awning, some of its stripes gone
    for q in range(n):
        if (q * 5 + kind) % 7 == 3: continue
        x0, x1 = -W_ + 2 * W_ * q / n, -W_ + 2 * W_ * (q + 1) / n; c = m(('red' if kind == 0 else 'gold') if q % 2 else 'cream'); s.group(.25); s.quad(c, V(x0, h + 4, -12), V(x1, h + 4, -12), V(x1, h - 9, -34), V(x0, h - 9, -34), 1.0); s.tri(c, V(x0, h - 9, -34), V(x1, h - 9, -34), V((x0 + x1) / 2, h - 9 - rnd.uniform(7, 16), -34), 1.0)
    s.group(.5); box(s, m('red' if kind else 'gold'), -w * .8, h + 6, -13, w * .8, h + 24, -8, 1.4); sg = s.g; s.tex.append(({sg}, lambda p, n, mm: np.where((np.abs(p[:, 1] - h - 15) < 4.4) & (np.mod(p[:, 0] + 90, 7.2) < 4.2) & (np.abs(p[:, 0]) < w * .66) & (h2(np.floor((p[:, 0] + 90) / 1.8), np.floor(p[:, 1] / 2.2), kind) > .3), m('dark'), 0)))
    for x0, y0, x1, y1 in (((-26, 40, 24, 62), (-24, 66, 26, 48)) if kind == 0 else ((-20, 38, 34, 66), (2, 66, 48, 42))): s.group(.3); s.cone(m('wood2'), V(x0, y0, -17), V(x1, y1, -17), 2.6)
    if kind == 2: [(s.group(.3), s.ell(m('gold'), V(-44 + 12 * q, 39, -17), (4, 2.8, 3)), s.ell(m('gold'), V(-40 + 12 * q, 43, -17), (2.2, 2.2, 2.2)), s.cone(m('red'), V(-38.4 + 12 * q, 43, -17), V(-36 + 12 * q, 42.6, -17), .9, .3)) for q in range(3)]      # the ducks
    return s, m
def festoon(ph=0, w=190, seed=1):
    """a string of light bulbs on a wire; most of them have had enough"""
    s = scene(0, 0); m = Mats(**FAIR); n = 14; Q = [V(-w / 2 + w * k / n, -26 * math.sin(math.pi * k / n) + 1.2 * math.sin(ph * math.tau + k * .4), 0) for k in range(n + 1)]; s.group(.1); s.chain(m('dark'), Q, [.7] * (n + 1))
    for k in range(1, n): on = (k * 7 + seed) % 5 in (0, 2) and not ((k * 3 + seed) % 7 == 1 and int(ph * 8) in (2, 3, 6)); s.group(.1); s.cone(m('dark'), Q[k], Q[k] - UPV_ * 3, 1.2); s.group(.1); s.ell(m('bulb' if on else 'dead'), Q[k] - UPV_ * 5.6, (2.5, 3.0, 2.5))
    return s, m
UPV_ = V(0, 1, 0)
def poleflag(ph=0, seed=1):
    s = scene(10, 0); m = Mats(**FAIR); s.group(); s.cone(m('wood'), V(0, 0, 0), V(0, 150, 0), 3.0, 2.4); g = s.g; s.tex.append(({g}, lambda p, n, mm: np.where(np.mod(p[:, 1] + np.arctan2(p[:, 2], p[:, 0]) * 4, 25) < 9, m('red'), m('cream')))); s.group(); s.ell(m('gold'), V(0, 153, 0), (4.4, 4.4, 4.4)); a = ph * math.tau; G = [[V(3 + 7 * k, 146 - 18 * j + 1.8 * math.sin(a + k * .9) * k / 5 - k * .8, 3 * math.sin(a + k)) for j in (0, 1)] for k in range(6)]; s.group(.2); [s.quad(m('teal' if seed % 2 else 'gold'), G[k][0], G[k + 1][0], G[k + 1][1], G[k][1], .7) for k in range(5) if k != 3]; return s, m
def litter(i):
    s = scene(24, 18); m = Mats(**FAIR); k = i % 5
    if k == 0: s.group(.4); R = rz(80) @ ry(20 * i); s.cone(m('cream'), V(-5, 4, 0), V(6, 3.4, 0), 4.4, 3.2); s.tex.append(({s.g}, lambda p, n, mm: np.where(np.mod(np.arctan2(p[:, 2], p[:, 1] - 4) * 2.2, 2) < 1, m('red'), 0))); [(s.group(.1), s.ell(m('pop'), V(-11 - 3 * (q % 3), .9, -4 + 2.6 * q), (1.5, 1.2, 1.5))) for q in range(5)]
    elif k == 1: [(s.group(.1), s.box(m('gold' if q % 2 else 'cream'), V(-7 + 6 * q, .6, 3 * math.sin(q * 2 + i)), (3.2, .5, 1.8), ry(40 * q + i * 20), .2)) for q in range(3)]
    elif k == 2: s.group(.3); s.cone(m('wood2'), V(-13, 1.6, 2), V(13, 1.8, -2), 2.2, 2.0); s.group(.1); s.cone(m('iron'), V(9, 2, -2), V(9, 6, -2), .7, .4)
    elif k == 3: s.group(.5); s.ell(m('red'), V(0, 1.4, 0), (5.6, 1.4, 3.6), ry(30 * i)); s.group(.1); s.chain(m('dark'), [V(5, 1, 0), V(10, .8, 3), V(15, .8, 0)], [.6, .5, .4])
    else: s.group(.4); s.ell(m('skin'), V(0, 5, 0), (6, 5.4, 5.6)); s.group(.2); s.ell(m('red'), V(4.6, 4.6, -3.4), (2, 2, 2)); [(s.group(.2), s.ell(m('hole'), V(2.6 + 1.6 * z, 6.6, -3.6 - z), (1.2, 1.5, 1.2))) for z in (-1, 1)]; s.group(.3); s.ell(m('teal'), V(-5, 7, 0), (4, 3.6, 5))      # a doll's head
    return fin(s, m, 60, 40, 30, 28)
def stage14():
    """the Creepy Carnival: the last red light of the evening on a fair that closed a long time ago"""
    S = Stage(14); rnd = random.Random(14); f = sky(['#1c1238', '#3c1c50', '#74285a', '#b63e50', '#e8703c', '#ffac50', '#ffd47c'], n=34); stars(f, rnd, 36, 70, ['#c8b0e0', '#8c74b0']); glow(f, 600, 232, [(210, '#ff9a48', .10), (150, '#ffb45c', .14), (100, '#ffd07c', .20), (64, '#ffe8a8', .30)]); s = scene(0, 0); m = Mats(a=dict(c='#fff0b8', flat=True)); s.group(); s.ell(m('a'), V(0, 0, 0), (38, 38, 38)); f.put(rend(s, m, 80, 80, 40, 40, out=None), 560, 192)
    for x, y, w, h, c in ((90, 60, 210, 20, '#7c2c5c'), (400, 100, 240, 16, '#c44a50'), (860, 116, 220, 14, '#e0743e')): f.put(cloud(int(x), w, h, c), x - w // 2, y)
    sil = ('#4a1c44', .74); one(fin(*coaster(2, 470), 520, 260, 16, 230), 20, 292, f, tint=sil); hills(f, 31, 330, 40, '#3c1a3c', fog=('#4a1c44', .5)); f.fog('#e87848', 214, 300, .34); S.img['bg_far_14'] = f.im
    S.add('cloud1', ([cloud(5, 170, 14, '#8c3058')], 0, 0), 'far', [(620, 36, 0)], vx=5)
    S.add('wheel', many(lambda p: ferris(p), 8, 250, 240, 125, 228, ('#4a1c44', .52)), 'far', [(560, 296, 0)], fps=3, span=1920)
    b = Layer(300); fg = ('#3a1838', .46)
    for x, sd, R_, h, H, c1, c2 in ((130, 1, 120, 66, 138, 'red', 'cream'), (800, 6, 126, 70, 150, 'red', 'gold')): one(fin(*bigtop(sd, R_, h, H, c1, c2), 330, 230, 165, 200), x, 292, b, tint=fg)
    for i in (2, 6): x = i * 107 + rnd.randint(-20, 20); one(fin(*dead_tree(70 + i, rnd.randint(70, 110), 5), 220, 200, 110, 176), x, 292, b, tint=('#341632', .7))
    hills(b, 9, 326, 44, '#341a30', fog=('#3a1838', .3)); b.fog('#c85a48', 226, 300, .30); S.img['bg_back_14'] = b.im
    M = Layer(300); tn = ('#28122a', .24); r = random.Random(3)
    for x0, x1 in ((0, 120), (570, 700)):      # a fence of palings, some kicked in
        x = x0
        while x < x1:
            h = r.randint(24, 34); s = scene(8, 4); m = Mats(**FAIR); s.group(); box(s, m('wood'), -3.6, 0, -1.5, 3.6, h, 1.5, .5); s.tri(m('wood'), V(-3.6, h, 0), V(3.6, h, 0), V(0, h + 5, 0), 1.4); im = fin(s, m, 30, 50, 15, 44); a = r.choice((0, 0, 0, 4, -6, 16)); q = im[0].rotate(a, expand=True, resample=Image.NEAREST); x += 11
            if r.random() < .86: M.put(tint(q, *tn), x - q.width // 2, 300 - q.height + 2)
    for i in range(12): one(fin(*grass(i, 11, rnd.randint(9, 16), ('#5c5034', '#40381f', '#80703e')), 60, 50, 30, 38), i * 80 + rnd.randint(-8, 8), 301, M, tint=tn)
    M.fog('#a84840', 268, 300, .22); S.img['bg_mid_14'] = M.im; SP_ = 1920; still = lambda name, r_, at, t_=tn: S.add(name, ([tint(r_[0], *t_)], r_[1], r_[2]), 'mid', [(x, 301, 0) for x in at], fps=0, span=SP_)
    still('booth', fin(*stall(0), 130, 150, 65, 130), (190,)); still('popcorn', fin(*stall(1), 130, 130, 65, 112), (700,)); still('gallery', fin(*stall(2), 190, 150, 95, 130), (1060,))
    S.add('carousel', many(lambda p: carousel(p), 1, 190, 150, 95, 132, tn), 'mid', [(440, 300, 0), (1620, 300, 0)], fps=0, span=SP_); S.add('pole', many(lambda p: poleflag(p), 8, 80, 180, 14, 166, tn), 'mid', [(300, 302, 0), (860, 302, .4), (1270, 302, .7), (1900, 302, .2)], fps=7, span=SP_)
    S.add('lights', many(lambda p: festoon(p), 8, 210, 60, 105, 10, ('#28122a', .05)), 'mid', [(105, 152, 0), (395, 152, .3), (585, 148, .6), (765, 152, .2), (955, 152, .8)], fps=5, span=960)
    S.add('glow', ([Image.new('RGBA', (2, 2), (255, 208, 112, 1))], 1, 1), 'mid', [(105, 176, 0), (395, 176, .3), (765, 176, .6)], fps=0, glow=['#ffb050', 58, .12]); S.add('mist', ([mist(1, 260, 24, '#c87860', (22, 16)), mist(5, 260, 24, '#c87860', (22, 16))], 0, 0), 'midfront', [(40, 272, 0), (560, 276, .6)], fps=0, vx=10)
    S.add('bat', bat_frames('#2c1230'), 'sky', [(0, 60, 0), (0, 104, .5)], fps=14, fly=58)
    X, Y = floor_xy(); q = fbm(X, Y * 2.4, 200, 71, 4); n = fbm(X, Y, 26, 73, 3); yy = Y / Y.max(); ed = np.minimum(yy, 1 - yy) + .12 * (q - .5) + .05 * (n - .5); gr = (ed < .08) | (fbm(X, Y * 2, 130, 79, 3) > .66); pud = (fbm(X, Y * 2.8, 150, 77, 3) + .03 * n > .69) & (ed > .13); rut = np.zeros(X.shape, bool)
    for c in (.33, .69): rut |= np.abs(yy + .06 * (q - .5) - c) < .014 + .012 * (n - .5)
    m = Mats(dirt='#7a5444', pale='#946850', wet='#5c3c38', rut='#4c302e', grass='#5c5232', tuft='#7c6c3c', pud=dict(c='#4a2844', flat=True), sh=dict(c='#ff9c60', flat=True)); Mx = np.where(n > .60, m('pale'), np.where(q < .45, m('wet'), m('dirt'))); Mx = np.where(rut, m('rut'), Mx); Mx = np.where(gr, np.where(n > .52, m('tuft'), m('grass')), Mx); Mx = np.where(pud, m('pud'), Mx); Mx = np.where(pud & (np.sin(Y * .7 + np.sin(X / 960 * math.tau * 14) * 1.5) > .95), m('sh'), Mx); H = 15 * q + 9 * n + 2 * fbm(X, Y, 12, 3, 1) - 4 * rut + 3 * gr; H = np.where(pud, H.mean() - 6, H); g = relief(H, Mx, m, 1.0, .66, .62); lip(g, '#1c0c18')
    for i, (x, y) in enumerate(spots(rnd, 46, 12, 236, 40)):
        if pud[int(y), int(x) % W]: continue
        k = i % 4
        if y < 32 or y > 210 or k == 1: r_ = fin(*grass(i, 9, 10, ('#6c6038', '#4a4226', '#8c7c48')), 60, 40, 30, 30); drop(g, tint(r_[0], '#28122a', .2), x, y, r_[1], r_[2])
        elif k == 3: r_ = pebble(i, rnd.uniform(3, 5), '#86706c'); drop(g, tint(r_[0], '#28122a', .22), x, y, r_[1], r_[2], 6)
        else: r_ = litter(i // 2 + k); drop(g, tint(r_[0], '#28122a', .16), x, y, r_[1], r_[2], 8)
    S.img['bg_ground_14'] = g.im; return S
def stage15():
    """The Road on a sunny day, for the tutorial: the same track and the same wood, nothing to be afraid of"""
    S = Stage(15); rnd = random.Random(11)
    f = sky(['#4a9ade', '#62aee6', '#80c2ec', '#a4d6f0', '#cce8f2']); glow(f, 720, 84, [(150, '#fff6d0', .10), (100, '#fff2c0', .18), (62, '#fff4c8', .32)]); s = scene(0, 0); m = Mats(a=dict(c='#fff8d8', flat=True)); s.group(); s.ell(m('a'), V(0, 0, 0), (30, 30, 30)); f.put(rend(s, m, 64, 64, 32, 32, out=None), 688, 52); S.img['bg_far_15'] = f.im
    S.add('cloud1', ([cloud(5, 170, 30, '#f4f8fc')], 0, 0), 'far', [(90, 50, 0), (820, 90, 0)], vx=5); S.add('cloud2', ([cloud(12, 120, 22, '#ffffff')], 0, 0), 'far', [(420, 104, 0)], vx=9)
    b = Layer(300); hills(b, 5, 306, 84, '#7fae8e', fog=('#a8d0d8', .45)); fg = ('#8cb8a0', .42)
    for i in range(12):      # the far wood
        x = i * 80 + rnd.randint(-12, 12)
        if i % 3 == 0: one(fin(*foliage(40 + i, 92, 62, '#5c9a58', 18)), x, 262, b, tint=fg) if 0 else one(pine(40 + i, rnd.uniform(.7, .9)), x, 282, b, tint=('#7cb48c', .5))
        else: one(pine(i + 1, rnd.uniform(.62, .86)), x, 280 + rnd.randint(-5, 5), b, tint=('#78b088', .5))
    hills(b, 9, 322, 50, '#6aa25c', fog=('#8cbc84', .2)); b.fog('#cfe8e4', 236, 300, .28); S.img['bg_back_15'] = b.im
    M = Layer(300); tn = ('#ffe9b0', .06)
    for i in range(7):      # the edge of the wood in full leaf
        x = i * 137 + rnd.randint(-14, 14); one(pine(20 + i, rnd.uniform(1.0, 1.25)), x, 296, M, tint=('#5fa552', .40))
    for x0 in (30, 610): one(railfence(3 + x0 % 5, 0, 180), x0, 300, M, tint=tn) if isinstance(railfence(3, 0, 180)[0], Image.Image) else one(fin(*railfence(3 + x0 % 5, 0, 180), 230, 70, 20, 56), x0, 300, M, tint=tn)
    for x, sd, sq in ((300, 1, False), (338, 4, True), (556, 7, False)): r = hay(sd, 14, sq); one(r if isinstance(r[0], Image.Image) else fin(*r, 80, 70, 40, 56), x, 301, M, tint=tn)
    for i in range(13): x = i * 74 + rnd.randint(-19, 19); one(fin(*grass(i, 12, rnd.randint(12, 20), ('#5fa84c', '#458a3c', '#8ccc64')), 60, 50, 30, 38), x, 301, M, tint=tn)
    S.img['bg_mid_15'] = M.im
    S.add('lamp', ([roadlamp_day()[0]], 30, 146), 'mid', [(160, 302, 0), (480, 302, 0), (800, 302, 0)], fps=0)
    X, Y = floor_xy(); q = fbm(X, Y * 3.2, 240, 5, 4); n = fbm(X, Y, 28, 11, 3); yy = Y / Y.max(); ed = np.minimum(yy, 1 - yy) + .10 * (q - .5) + .05 * (n - .5); grassy = ed < .115; w1, w2 = (np.abs(yy + .05 * (q - .5) - c) < .035 + .02 * (n - .5) for c in (.36, .66)); m = Mats(dirt='#c09a68', pale='#d0ac78', rut='#a8845a', grass='#5c9c48', tuft='#74b456'); Mx = np.where(n > .60, m('pale'), m('dirt')); Mx = np.where(w1 | w2, m('rut'), Mx); Mx = np.where(grassy, np.where(n > .55, m('tuft'), m('grass')), Mx)
    H = 14 * q + 8 * n + 2 * fbm(X, Y, 12, 3, 1) - 4.5 * (w1 | w2) + 3 * grassy; g = relief(H, Mx, m, 1.0, .64, .62); lip(g, '#3c6a34')
    for i, (x, y) in enumerate(spots(rnd, 70, 10, 236, 30)):
        if y < 34 or y > 208:
            r = fin(*grass(i, 9, 11, ('#62aa4c', '#4a903e', '#94d068')), 60, 40, 30, 30, out=(40, 70, 36)); drop(g, r[0], x, y, r[1], r[2])
            if i % 2: d = ImageDraw.Draw(g.im); c = ('#f4d24a', '#f6f2ea', '#e0708c', '#8a7ae0')[i // 2 % 4]; X0, Y0 = int(x) % 950 + 2, int(y) - 7; [d.rectangle((X0 + a, Y0 + e, X0 + a + 1, Y0 + e + 1), fill=c) for a, e in ((-2, 0), (2, 0), (0, -2), (0, 2))]; d.rectangle((X0, Y0, X0 + 1, Y0 + 1), fill='#8a5a1c' if c != '#f4d24a' else '#c07820')      # flowers
        else: r = pebble(i, rnd.uniform(2.6, 5), '#b0a698'); drop(g, r[0], x, y, r[1], r[2], sh=7)
    S.img['bg_ground_15'] = g.im; return S
def roadlamp_day(): f, a, b = many(lambda p: roadlamp(p, False), 1, 80, 160, 30, 146); return f
ALL = (stage1, stage2, stage3, stage4, stage5, stage6, stage7, stage8, stage9, stage10, stage11, stage12, stage13, stage14, stage15)
if __name__ == '__main__':
    os.makedirs(OUTD, exist_ok=True)
    for n in [int(a) for a in sys.argv[1:]] or range(1, 16):
        t = time.time(); q = QUIET.get(n, (1., 1., 1.)); THIN[0] = q[0]; bgcore.CALM[:] = q[1:]; S = ALL[n - 1]()
        for f in os.listdir(OUTD):
            if f.startswith('bg_prop_%d_' % n): os.remove(os.path.join(OUTD, f))
        for k, im in S.img.items(): im.save(os.path.join(OUTD, k + '.png'))
        json.dump(S.props, open(os.path.join(OUTD, 'props_%d.json' % n), 'w')); print('stage', n, len(S.props), 'moving pieces', round(time.time() - t, 1), 's', flush=True)
