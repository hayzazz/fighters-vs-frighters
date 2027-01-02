"""More of the remade bosses, see bosses3d.py: the Drake, the Deity, the Witch, the Baron, the Doll."""
from bosses3d import *
from bosses3d_b import *

def cracks(o, m, f=.2, s=0, w=.07, where=None, F=None):
    """thin lines of light all over a body"""
    return paint(o, m, lambda x, y, z: (np.abs(noise(x, y, z, f, s)) < w) & (noise(x, y, z, f * .5, s + 5) > -.15) & (where(x, y, z) if where else True), F)
def bolt(m, a, b, seed=0, r=1.6, jag=6, n=7, twigs=2):
    rnd = random.Random(seed); a, b = V(*a), V(*b); F = frame(b - a); P = [a.lerp(b, t / n) + (F.col[1].xyz * rnd.uniform(-jag, jag) + F.col[2].xyz * rnd.uniform(-jag, jag) * .5 if 0 < t < n else V(0, 0, 0)) for t in range(n + 1)]
    with whole():
        tube(m, P, [r * (1 - .6 * abs(2 * t / n - 1)) for t in range(n + 1)], soft=False)
        for k in range(twigs): q = P[1 + (k * 2 + 1) % (n - 1)]; d = (b - a).normalized() * jag * 1.4; u = F.col[1].xyz * (1 if k % 2 else -1) * jag * 1.5; tube(m, [q, q + d * .6 + u * .6, q + d * .8 + u * 1.3, q + d * 1.8 + u * 1.9], [r * .6, r * .5, r * .4, .25], soft=False)

# ------------------------------------------------------------------------------------------------ the Infernal Drake
@boss('dragon_boss', dict(leg=(45, 45), hip=22, torso=76, chest=.5, sw=34, arm=(38, 38), neck=0, ank=8),
      dict(open=20, lean=8, bend=10, nod=0, turn=0, py=-8, fn=(-14, 0, 0, 12), ff=(26, 0, 0, 8), hn=(34, -36, 14), hf=(46, -28, 10), grip=.25, jaw=.45, nk=((16, 24), (20, 50), (36, 64)), ht=-12, flap=0),
      dict(open=8, lean=18, bend=14, py=-14, fn=(40, 0, 0, 10), ff=(-30, 0, 0, 8), hn=(30, 12, 34), hf=(54, -14, 14), grip=.06, jaw=1.1, nk=((20, 18), (40, 34), (66, 36)), ht=-4, flap=1))
def dragon_boss(r, p, a):
    m = 'drake'; OWN = STACK[-1].inverted(); U = TR(r.N @ V(0, 0, 0)) @ RY(-p['open'] * .6); f_ = p['flap']; f1 = max(0, min(1, f_)); nk = p['nk'] if len(p['nk']) == 3 else [p['nk'][q:q + 2] for q in (0, 2, 4)]; rnd = random.Random(3)
    for sd in (-1, 1):
        with at(TR(r.C @ V(-16, 24, 15 * sd)) @ RY((16 if sd > 0 else -128) + 6 * f_) @ RZ(-4 - (8 if f_ > 0 else 15) * f_)): wing('dwing', 'dhorn', 1.55 + .14 * f1, W=(-30, 52), tips=((-60, 84), (-92, 48), (-88, 4), (-58, -28)), r=3.6, claw='bone')
    tl = [r.pel @ V(*q) for q in ((-8, 2, 0), (-40, -24, 6), (-74, -54, 14), (-112, -66, 20), (-146, -52, 22), (-166, -24, 20))]
    t = flesh(m, lambda: tube(m, tl, [26, 21, 15, 10.5, 7, 3]), vox=1.3, smooth=3); paint(t, 'drake2', lambda x, y, z: noise(x, y, z, .13, 1) > .5); cracks(t, 'lava*', .12, 3, .05)
    for k in range(1, 5):
        for q in (0, .5): a_ = tl[k].lerp(tl[k + 1], q); d = (tl[k + 1] - tl[k]).normalized(); o = V(-d.y, d.x, 0); o = o if o.y > 0 else -o; spike('dhorn', a_ + o * (18 - 3.4 * (k + q)), o + d * .5, 17 - 2 * k, 4.6 - .6 * k)
    e_ = tl[-1]; [spike('dhorn', e_, V(-.35, 1, .1) * 1 + V(q * .6, 0, 0), 24 - 7 * abs(q), 5 - abs(q)) for q in (-1, 0, 1)]
    for sd in (-1, 1):
        o = []; h, k, an, _ = r.leg[sd]; kn = h.lerp(an, .40) + V(17, 4, 4 * sd); hk = h.lerp(an, .76) + V(-15, 2, 0)
        l = flesh(m, lambda: tube(m, [h, h.lerp(kn, .5) + V(2, 0, 0), kn, kn.lerp(hk, .5), hk, hk.lerp(an, .6), an], [26, 24, 17, 13, 9.6, 8.6, 9]), vox=1.3, smooth=3); paint(l, 'drake2', lambda x, y, z: noise(x, y, z, .14, 2) > .45); cracks(l, 'lava*', .11, 2 + sd, .06); foot(m, r, sd, 30, 11, 3, 'claw2', 12, 8); spike('claw2', hk + V(-6, 0, 0), (-1, -.4, 0), 12, 4)
    b = bulk(m, r, 35, 26, 38, 6, .86, 1.35); paint(b, 'drake2', lambda x, y, z: noise(x, y, z, .12, 4) > .5); cracks(b, 'lava*', .10, 6, .055)
    hN = V(*nk[2], 0); NP = [V(-6, -18, 0), V(2, 4, 0), V(*nk[0], 0), V(*nk[1], 0), hN]
    with at(U):
        n_ = flesh(m, lambda: tube(m, NP, [27, 24, 18, 15, 13]), vox=1.2, smooth=3); paint(n_, 'drake2', lambda x, y, z: noise(x, y, z, .15, 7) > .5); cracks(n_, 'lava*', .13, 9, .05)
        for k in range(1, 4):
            for q in (0, .5): d = (NP[k + 1] - NP[k]).normalized(); o = V(-d.y, d.x, 0); spike('dhorn', NP[k].lerp(NP[k + 1], q) + o * (20 - 2.4 * (k + q)), o * 1 - d * .55, 24 - 3 * k, 5.6 - .5 * k)
    for k in range(13):      # the plates of the belly, light shines between them
        t = k / 12
        with at(r.T if k < 6 else U):
            if k < 6: y = 4 + 9.6 * k; x = 25 + 4.6 * math.sin(k / 6 * 3.0) + y * .02; w = 15 + 2.6 * math.sin(k / 6 * 3)
            else: j = (k - 6) / 6 * 3 + .6; i_ = min(3, int(j)); c = NP[i_].lerp(NP[i_ + 1], j - i_); d = (NP[i_ + 1] - NP[i_]).normalized(); R_ = 24 - 3.2 * j; x, y = c.x + d.y * R_, c.y - d.x * R_; w = 14 - (k - 6) * .9
            ball('dbelly', (x - 3, y, 0), (5.6, 7.0, w));
    ball('lava*', r.T @ V(22, 32, 0), (8, 27, 12))
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; l = arm(m, r, sd, (17, 14.6, 10.6, 12, 8), 1.15); paint(l, 'drake2', lambda x, y, z: noise(x, y, z, .15, 1) > .5); cracks(l, 'lava*', .14, 4 + sd, .06); flesh(m, lambda: ball(m, s, (18, 17, 16)), vox=1.2); o = (e - s.lerp(w, .5)).normalized(); spike('dhorn', e + o * 6, o, 17, 5); [spike('dhorn', s + V(-4 - 5 * q, 13 - 2 * q, 8 * sd), (-.6, 1, .5 * sd), 17 - 3 * q, 5) for q in range(3)]; paw(r, sd, m, 19, 7, 4, 9.6, p['grip'], 'claw2', 14)
    with at(U @ TR(hN) @ RY(-p['open'] * .2 - 12) @ RZ(p['ht']) @ sc(1.95 * HEAD['dragon_boss'])):
        j = p['jaw']; r.mark['deep'] = OWN @ STACK[-1] @ V(11, -4 - 1.5 * j, 0); r.mark['lips'] = OWN @ STACK[-1] @ V(23, -4.5 - 4 * j, 0)
        def hd():
            ball(m, (0, 3, 0), (10.6, 9, 9.4)); tube(m, [(5, 2, 0), (14, .6, 0), (23, -.4, 0)], [7.4, 6, 4.8]); ball(m, (23, 1.4, 0), (4, 3.8, 5)); [tube(m, [(14, 4.4, 2.6 * z), (9, 8, 5.4 * z), (2, 9.4, 8.4 * z), (-4, 9, 10 * z)], [1.6, 2.6, 2.6, 1.6]) for z in (-1, 1)]
            [spike(m, (-1 - 2 * q, 1 - 4 * q, 8 * z), (-.9, -.05 - .25 * q, .6 * z), 13 - 2 * q, 3) for q in range(3) for z in (-1, 1)]; [spike(m, (20 - 4 * q, 4.6 + .4 * q, 0), (-.5, 1, 0), 3.6 + q, 1.8) for q in range(3)]
        h = flesh(m, hd, vox=.72, smooth=2); paint(h, 'drake2', lambda x, y, z: (y > 7) & (noise(x, y, z, .4, 1) > .2)); cracks(h, 'lava*', .22, 2, .07, lambda x, y, z: x < 17); paint(h, 'socket', lambda x, y, z: (np.hypot((x - 9.4) / 4, (y - 4.4) / 2.6) < 1) & (np.abs(z) > 3)); eyes('lavah*', 10.2, 4.6, 5.6, (2, 1.7, 2.6), 22, None)
        with at(TR(3, -4, 0) @ RZ(-6 - 24 * j)):
            jw = flesh(m, lambda: (tube(m, [(0, 0, 0), (10, -1.8, 0), (19, -1, 0)], [5.6, 4.2, 3.6]), [spike(m, (4 + 6 * q, -3, 0), (-.5, -1, 0), 8 - q, 2.6) for q in range(3)]), vox=.7, smooth=2); cracks(jw, 'lava*', .25, 5, .08); tube('lava*', [(-1, 2.4, 0), (8, 1.4, 0), (17, 1.8, 0)], [4.4, 3.2, 2]); tube('lavah*', [(1, 3.6, 0), (8, 3, 0), (14, 2.8, 0)], [2.6, 1.8, 1])
            for z in (-1, 1): [spike('tooth', (x, 1, zz * z), (.05, 1, .12 * z), L, 1.2, n=3) for x, zz, L in ((20.4, 1.8, 6.4), (17.4, 3, 3.4), (14, 3.6, 3.2), (10.6, 4, 3.6))]
        for z in (-1, 1):
            [spike('tooth', (x, -4, zz * z), (.05, -1, .06 * z), L, 1.35, n=3) for x, zz, L in ((25, 2.4, 7.4), (21.8, 3.9, 3.6), (18.6, 4.4, 4.6), (15.2, 5, 3.4), (12, 5.4, 4))]; ball('lavah*', (26.2, 2.6, 2.4 * z), (1, 1, 1.2))
            tube('dhorn', [(-2, 9, 6 * z), (-7, 17, 10 * z), (-12, 29, 11 * z), (-9, 41, 9 * z), (-1, 49, 8 * z)], [4.4, 4, 3.3, 2.2, .4]); [torus('lava*', q, rr, .5, ry=w_, rx=70) for q, rr, w_ in (((-4.4, 13, 8 * z), 4.2, 20),)]; tube('dhorn', [(-5, 5, 8 * z), (-14, 8, 13 * z), (-20, 15, 14 * z)], [3, 2.3, .4])

# ------------------------------------------------------------------------------------------------ the Fallen Deity
@boss('god', dict(leg=(45, 45), hip=24, torso=100, chest=.5, sw=50, arm=(62, 62), neck=2, ank=10),
      dict(open=30, lean=7, bend=11, nod=-3, turn=18, py=-5, fn=(-18, 0, 0, 10), ff=(28, 0, 0, 8), hn=(14, -96, 12), hf=(52, -72, 10), grip=.75, jaw=.2, zap=0),
      dict(open=22, lean=-3, bend=2, nod=0, turn=14, py=-10, fn=(30, 0, 0, 10), ff=(-26, 0, 0, 8), hn=(-20, 72, 62), hf=(76, -30, 14), en=(-.3, -.6, 1), grip=.7, jaw=1, zap=1))
def god(r, p, a):
    m = 'gods'; rnd = random.Random(5)
    with at(r.T): cloth('toga2', [(-10, 90, 0, 18, 42), (-20, 60, 0, 22, 46), (-30, 10, 0, 26, 50), (-38, -40, 0, 30, 54), (-44, -80, 0, 34, 58)], 104, 256, 13, .09, 24, 4, 2.2, 'toga')
    for sd in (-1, 1):
        l = leg(m, r, sd, (26, 23, 16, 17, 11), 1.5); h, k, an, _ = r.leg[sd]; paint(l, 'tunic', lambda x, y, z: x < (k - h).length * 1.06, limb(h, k)); d = (k - an).normalized(); flesh('gold2', lambda: tube('gold2', [an + d * 4, an + d * 22 + V(-1, 0, 0), an + d * 40], [13.6, 18.4, 18]), vox=1.2, smooth=2); [tube('gold', [an + d * q + V(0, 0, 0), an + d * (q + 2.6)], 19 - abs(q - 30) * .17, n=28) for q in (8, 37)]; flesh('gold', lambda: ball('gold', k + V(9, -7, 0), (8, 9, 11)), vox=1.0); ball('wrath*', k + V(16.6, -7, 0), (1.8, 3.4, 3)); shoe('leather', r, sd, 32, 13, 11, 'leather2'); [torus('gold2', an + V(8 + 9 * q, -1, 0), 11.6 - 1.6 * q, 1.5, ry=90) for q in range(3)]
    b = bulk(m, r, 50, 29, 49, 3, .8, 1.6); paint(b, 'gods2', lambda x, y, z: (np.abs(z) < .9) & (x > 8) & (y > -36) & (y < 34) | (np.abs(y + 2 + .16 * np.abs(z)) < 1.1) & (x > 12) & (np.abs(z) < 34) | (np.abs(np.mod(y + .1 * np.abs(z), 13) - 6.5) < .9) & (x > 8) & (y < -4) & (y > -40) & (np.abs(z) < 19), r.C); cracks(b, 'wrath*', .068, 2, .05)
    neck = lambda y: .62 * (y - 17)      # a tunic, black with gold, from the shoulders to the knees
    paint(b, 'tunic', lambda x, y, z: ~((x > 0) & (np.abs(z) < neck(y))) & (y < 47), r.C); paint(b, 'tgold', lambda x, y, z: (x > 0) & (y < 47) & ((np.abs(np.abs(z) - neck(y) - 2) < 2.2) & (y > 13) | (np.abs(z) < 2.2) & (y < 16) | (np.abs(np.abs(z) - 23 - .12 * y) < 1.3)), r.C)
    with at(r.pel):
        Pi = r.pel.inverted(); LG = [(Pi @ r.leg[q][0], Pi @ r.leg[q][1]) for q in (1, -1)]; rings_ = [(1, 20, 0, 29.5, 36.5), (1, 6, 0, 32, 41)]
        for q in (.45, .78, 1.0): A_, B_ = LG[0][0].lerp(LG[0][1], q), LG[1][0].lerp(LG[1][1], q); R_ = 35 - 3.4 * q; rings_.append(((A_.x + B_.x) / 2, (A_.y + B_.y) / 2, (A_.z + B_.z) / 2, abs(A_.x - B_.x) / 2 + R_, abs(A_.z - B_.z) / 2 + R_ + 1))
        K_ = cloth('tunic', rings_, folds=11, amp=.045, seed=2, th=2.2, n=260, per=22, lining='toga2'); yh, cx, cz = rings_[-1][1], rings_[-1][0], rings_[-1][2]; key = np.array([[int(c) for c in q] for q in ('1111101', '1000101', '1010101', '1011101', '1000001')])
        def trim(x, y, z):
            v = y - yh; u = np.arctan2(z - cz, x - cx) * 48; i, j = np.clip((18.6 - v) / 2.3, 0, 4.99).astype(int), (np.mod(u, 16.1) / 2.3).astype(int) % 7; return (v < 4) | (v > 7) & (v < 18.6) & (key[i, j] > 0) | (v > 20.5) & (v < 22.8)
        paint(K_, 'tgold', trim); cloth('tgold', [(1, 24, 0, 30.4, 37), (1, 11, 0, 32.4, 40)], folds=1, amp=0, th=3); ball('tgold', (33.4, 17, 0), (4, 11, 11)); ball('wrath*', (36, 17, 0), (3.4, 6.4, 6.4))
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; d = (w - e).normalized(); l = arm(m, r, sd, (25, 23.6, 17, 21, 13), 1.5); cracks(l, 'wrath*', .085, 6 + sd, .06); paint(l, 'tunic', lambda x, y, z: x < (e - s).length * .58, limb(s, e)); flesh('tunic', lambda: (ball('tunic', s + V(0, 2, 2 * sd), (26, 25, 23)), tube('tunic', [s, s.lerp(e, .3), s.lerp(e, .52)], [26, 26.4, 26.8])), vox=1.5, smooth=3); tube('gold2', [e.lerp(w, .34), e.lerp(w, .56), e.lerp(w, .86)], [22.4, 21, 15.6], n=30); [tube('gold', [e.lerp(w, q), e.lerp(w, q + .05)], c, n=30) for q, c in ((.32, 23.4), (.84, 17))]; [torus('gold', s.lerp(e, q), 24.6, 2.6, ry=90).__class__ for q in ()]
        M = frame((e - s).normalized(), V(0, 1, 0), s.lerp(e, .58))
        with at(M @ RY(90)): torus('tgold', (0, 0, 0), 26.2, 2.8)
        zap = p['zap'] and sd > 0; F = fist(r, sd, m, V(.94, .18, -.2), 15, name='god') if zap else paw(r, sd, m, 29, 9.6, 6.2, 15, p['grip'])
        with at(frame(d, V(0, 1, 0), w - d * 4) @ RY(90)): torus('iron', (0, 0, 0), 15.6, 3.4)
        if not (p['zap'] and sd > 0): chain('iron', [w - d * 4 + V(0, -14, 8 * sd), w + V(-7, -32, 10 * sd), w + V(-4, -50, 12 * sd)], 5, 1.7)
        if p['zap'] and sd > 0: c = F.translation; u = V(.94, .18, -.2).normalized(); [bolt('white*' if q else 'wrath*', c - u * 88, c + u * 66, 4, 2.6 if q else 7, 11, 9, 4) for q in (0,)]; bolt('white*', c - u * 86 + V(0, 0, 5), c + u * 64 + V(0, 0, 5), 4, 3, 11, 9, 0)
    if p.get('orb'):
        k_ = p['orb']; c = r.arm[-1][2] + (r.arm[-1][2] - r.arm[-1][1]).normalized() * 52 + V(0, 4, 0); r.mark['orb'] = c; ball('wrath*', c, 9 * k_); ball('white*', c + V(0, 0, 3), 6.4 * k_); [bolt('wrath*', c, c + V(cos(q + 40 * k_), sin(q + 40 * k_), .3) * (30 + 12 * (q % 7) / 6) * k_, int(q + 10 * k_), 1.8, 5, 5, 1) for q in range(0, 360, 60)]
    flesh(m, lambda: tube(m, [r.N @ V(-5, -14, 0), r.H @ V(2, 12, 0)], [26, 22]), vox=1.4)
    with at(r.H @ TR(8, 26, 0) @ sc(2.3)):
        j = p['jaw']; h = head(m, 'gods2', j, (11, 10.4, 10.2), (8.8, 10, 8.8), (6.4, 5, 6.4), 2.8, 2.9, 2.1, .6, 1, 0, 3.2, 4.4, .75); cracks(h, 'wrath*', .2, 8, .06, lambda x, y, z: (z > 0) & (y > 0) | (z < -4)); eyes('wrath*', 10.4, 1.9, 4.4, (1.7, 1.9, 3.0), 16, 'white*')
        for z in (-1, 1): tube('beard', [(12.8, 5.2, 1.2 * z), (12.6, 7.2, 5 * z), (8.4, 7.4, 9.4 * z)], [1.2, 1.7, .6])
        if j > .4: ball('mouthd', (11.6, -7.6 - j, 0), (2, 2.4 + j, 3.8)); [spike('tooth', (12.6, -5.2, 1.3 * q), (.1, -1, 0), 1.6, .9, n=3) for q in (-2, -1, 0, 1, 2)]
        with whole():
            for z in (-1, 1): tube('beard', [(13, -4.4, .4 * z), (13, -5.6, 3.4 * z), (10.4, -10, 6.6 * z), (9, -14, 7 * z)], [1.7, 2.3, 1.9, .5])
            for q in range(13): t = (q - 6) / 6; an_ = t * 84; c = V(3.2 + 8.2 * cos(an_), -10.4 - 2.2 * j + 6.4 * abs(t) ** 2, 8.4 * sin(an_)); L = 25 - 11 * abs(t) ** 1.4; tube('beard', [c, c + V(1.6, -L * .35, .6 * math.sin(q * 2)), c + V(.8, -L * .7, -1.5 * t + math.sin(q * 3)), c + V(2, -L, -4 * t)], [3.0, 3.1, 2.3, .4])
        with whole():
            flesh('beard', lambda: ball('beard', (-4, 9, 0), (11.6, 11, 11.4)), vox=.8); [tube('beard', [(4 - 3.6 * q, 15 - q, 4 * z), (2 - 3.6 * q, 10, 10.6 * z), (-1 - 3.4 * q, -2, (11.8 + .5 * q) * z), (-2 - 3.4 * q, -13 - 2 * q, (12.6 + (q % 2)) * z), (1 - 4 * q, -22 - 2 * q, 12.4 * z)], [2.6, 3.4, 3.6, 2.9, .5]) for q in range(4) for z in (-1, 1)]
        for z in (-1, 1): [ridge('gold', [(0, -1.6), (3.4, -2), (8.6, 0), (3.4, 2), (0, 1.6)], 1, 2).__class__ for _ in ()]; [put(ridge('gold', [(0, -1.2), (3.6, -2.3), (9.4, 0), (3.6, 2.3), (0, 1.2)], 1.3, 2), STACK[-1] @ TR(-3 + 12 * cos(q), 11.2, 11.8 * sin(q) * z) @ RY(-q * z + 62 * z) @ RZ(38 if k % 2 else 12)) for k, q in enumerate(range(8, 172, 14))]
        torus('gold2', (-3, 10.8, 0), 11.8, 1.1, rx=90)
        with at(TR(-15, 9, 0) @ RY(90 - 30) @ sc(.84)):      # the halo is broken, and pieces of it hang in the air
            for a0, a1 in ((-28, 62), (70, 118), (128, 196)): torus('gold', (0, 0, 0), 27, 2.2, a0, a1); torus('wrath*', (0, 0, .6), 23.4, .7, a0 + 3, a1 - 3)
            for a_, L in ((-16, 8), (8, 11), (32, 8), (54, 11), (80, 14), (106, 11), (138, 11), (162, 8), (184, 11)): spike('gold', (28 * cos(a_), 28 * sin(a_), 0), (cos(a_), sin(a_), 0), L, 2.1)
            [put(ridge('gold', [(0, 3.4), (3, 0), (1, -3), (-2.6, -1)], 1.3, 2), STACK[-1] @ TR(x, y, 0) @ RZ(q)) for x, y, q in ((20, 27, 20), (-20, 29, 60), (-32, -12, 10), (34, -18, 100))]

# ------------------------------------------------------------------------------------------------ the Swamp Witch
def flask(c, k=1.0):
    with at(sc(k)): lathe('glass_', [(.1, -6), (4.6, -5.4), (6, -2), (4.8, 1.6), (2, 4), (1.9, 7.6), (2.7, 8)]) if 0 else None; ball(c, (0, -1.6, 0), (5.6, 5, 5.6)); cyl(c, (0, 2), (0, 7), 2); cyl('wood', (0, 6.6), (0, 9.6), 2.3); ball('white*', (-1.6, .6, 4.6), 1.2)
@boss('witch', dict(leg=(23, 23), hip=7, torso=37, chest=.48, sw=12.5, arm=(22, 24), neck=5, ank=4),
      dict(open=20, lean=16, bend=24, nod=-4, turn=26, py=20, px=-4, fn=(12, 21, -24, 2), ff=(22, 24, -18, 1), hn=(19, -24, 5), hf=(32, -13, 2), grip=.85, jaw=.4, cast=0),
      dict(open=22, lean=4, bend=12, nod=-10, turn=24, py=24, px=-4, fn=(4, 20, -34, 3), ff=(18, 26, -24, 2), hn=(-20, 15, 34), hf=(30, -20, 2), en=(-.6, -.2, 1), grip=.5, jaw=1, cast=1))
def witch(r, p, a):
    c = p['cast']; free = p.get('free', c); fl_ = p.get('flask', c); sp_ = p.get('spell'); pot = p.get('pot'); dr = p.get('drop') or 0; Y = r.pel.translation.y - 7; rnd = random.Random(9); tlt = 5 + 8 * min(1, c)
    if pot:      # the cauldron hangs at her right side, past the broom, so that what runs out of it falls free
        PM = TR(p['px'] + pot[0], Y + 7 + pot[1], 17) @ RZ(-pot[2]); r.mark['lip'] = PM @ V(12.6, 9.4, 0)
        with at(PM):
            put(lathe('iron', [(.1, -12.6), (7, -11.6), (12, -7), (13.8, 0), (12, 6), (10.6, 8), (13, 9.6), (12.4, 11), (9.6, 10), (9.4, 7)]), STACK[-1]); [spike('iron', (8 * cos(q), -9.6, 8 * sin(q)), (.3 * cos(q), -1, .3 * sin(q)), 7, 2) for q in (30, 150, 270)]; torus('iron', (0, 1, 0), 13.6, .9, rx=90)
            if pot[3] > .5: cyl('glassg*', (0, 7.6), (0, 8.8), 9.8); [ball('glassg*', (5 * cos(q), 9, 5 * sin(q)), 1.6 + .6 * (q % 3)) for q in (20, 130, 250)]
            if pot[2] > 50: ball('glassg*', (10.4, 9, 0), (3.4, 2.6, 5.4));
            for z in (-1, 1): tube('iron', [(-6, 3, 13 * z), (-4.6, 3, 16.6 * z), (4.6, 3, 16.6 * z), (6, 3, 13 * z)], 1.2)
        for sd in (-1, 1): s = r.arm[sd][0]; w = PM @ V(-4, 3, 16.6 * sd) + V(-2.5, 1.5, .8 * sd); el, w = K.ik(s, w, 22, 24, V(-.7, -.5, .9 * sd)); r.arm[sd] = (s, el, w)
    bm = TR(p['px'], Y, 0) @ RZ(tlt)
    if dr: bm = r.root.inverted() @ TR(p['px'] + 10 * dr, Y * (1 - dr) + 4 * dr, 34 * dr) @ RZ(tlt * (1 - dr))
    with at(bm):      # the broom is a living branch, with a lantern in front
        tube('bwood', [(-30, 0, 0), (-10, .8, 0), (16, -1, 0), (40, 1.5, 0), (62, 0, 0), (70, 7, 0), (66, 13, 0)], [3, 2.8, 2.7, 2.6, 2.4, 2, .8]); tube('bwood', [(36, 1, 0), (44, 8, 2), (51, 9, 3)], [1.7, 1.3, .4]); [spike('bwood', (26, -1, 1), (.3, -1, .2), 7, 1.4)]
        with whole(): [tube('broom', [(-28, 1.8 * cos(q * 40), 1.8 * sin(q * 40)), (-42, 5.6 * cos(q * 40), 6 * sin(q * 40)), (-58, 9 * cos(q * 40) - 1, 9 * sin(q * 40)), (-74 - 7 * (q % 3), 9.6 * cos(q * 40) + 3 * (q % 2), 9 * sin(q * 40))], [1.6, 3, 2.8, .5]) for q in range(9)]; tube('broom', [(-30, 0, 0), (-50, 0, 0), (-76, 2, 0)], [3, 8, 2])
        [torus('obi', (-32 - 4 * q, 0, 0), 4 + .9 * q, 1.1, ry=90) for q in range(3)]
        with at(TR(66, 12, 0) @ RZ(-tlt)): chain('iron', [(0, 0, 0), (0, -8, 0)], 1.5, .5); cyl('iron', (0, -11), (0, -13), 3.4, 6); ball('lamp*', (0, -18, 0), (4.4, 5.4, 4.4)); [tube('iron', [(4.9 * cos(q), -12.6, 4.9 * sin(q)), (5.6 * cos(q), -18, 5.6 * sin(q)), (4.9 * cos(q), -23.6, 4.9 * sin(q))], .8) for q in range(0, 360, 60)]; cyl('iron', (0, -23.4), (0, -25.6), 6)
    for sd in (-1, 1):
        h, k, an, _ = r.leg[sd]; l = leg('ghair', r, sd, (5.6, 5, 4, 4.2, 3)); paint(l, 'robe2', lambda x, y, z: np.mod(x, 6.4) < 3.2, limb(k, an)); shoe('black2', r, sd, 17, 4, 3.8, 'black', 0, toe=8); box('gold', an + V(5, 1.4, 3.4 * sd), (1.9, 1.9, .9), bev=.4)
    with at(r.pel @ RZ(0)):
        cloth('robe', [(-1, 9, 0, 9.4, 11.4), (-1, 0, 0, 12, 14), (-9, -12, 0, 17, 17), (-24 - 5 * c, -23, 0, 23, 19), (-42 - 7 * c, -28 + 4 * c, 0, 28, 20)], 60, 300, 9, .10, 15, 4, 1.3, 'robe2'); flesh('robe', lambda: [tube('robe', [(0, 0, 4 * z), r.pel.inverted() @ r.leg[z][1]], [9.4, 7.4]) for z in (-1, 1)], smooth=3)
        cloth('leather', [(0, 10, 0, 10, 12), (0, 6, 0, 10.4, 12.6)], folds=1, amp=0, th=1.8); box('gold', (10.8, 8, 0), (1, 3, 3.4), bev=.6)
        for q, (an_, col) in enumerate(((42, 'glassg*'), (82, 'glassb*'))):
            with at(TR(12.6 * cos(an_), .6, 14.6 * sin(an_))): flask(col, .74)
    flesh('robe', lambda: ([ball('robe', r.C @ V(0, 5, 0), (9, 12, 12))], tube('robe', [r.T @ V(0, 3, 0), r.C @ V(0, 0, 0)], [9, 9.4]), tube('robe', [r.C @ V(-3, 13, -10), r.C @ V(-5, 16, 0), r.C @ V(-3, 13, 10)], [5.4, 7, 5.4])))
    with at(r.C):
        cloth('robe2', [(-1, 22, 0, 7, 8), (-1, 16, 0, 12, 14), (-2, 7, 0, 14.6, 18), (-4, -3, 0, 16, 20)], 20, 340, 9, .09, 9, 2, 1.3, 'moss'); [ball('moss', (-4 + 8 * cos(q), 15 + 2 * sin(q * 3), 13 * sin(q)), (5, 2.6, 4)) for q in (70, 120, 180, 250)]; rp = [(8 + 3.4 * math.sin(t * 3.14), 15 - 11 * math.sin(t * 3.14), 9 - 18 * t) for t in (i / 8 for i in range(9))]; [ball('bone', q, (1.3, 2, 1.5)) for q in rp]; ball('bone', (12.6, 2.4, 0), (2.4, 2.8, 2.5)); [ball('socket', (14.6, 2.8, 1 * z), .8) for z in (-1, 1)]
        for x, z, s in ((-9, 9, 1), (-12, 4, .7)): cyl('bone', (x, 15, z), (x, 22 * s + 1, z), 1.4); put(lathe('shroom', [(5 * s, 0), (4.6 * s, 2 * s), (2.6 * s, 4 * s), (.1, 4.8 * s)]), STACK[-1] @ TR(x, 20 * s + 2, z)); [ball('white', (x + 3 * s * cos(q), 22 * s + 3, z + 3 * s * sin(q)), .9) for q in (40, 110, 170)]
    BW = V(1, math.tan(math.radians(tlt)), 0).normalized()
    for sd in (-1, 1):
        if not pot and not dr and not p.get('dead') and (sd < 0 or not free): hold(r, sd, V(p['px'], Y, 0), BW, range(20, 31, 2) if sd > 0 else range(34, 47, 2), 22, 24, 3.9, [(x, y, z * sd) for x in (-.6, 0, .6) for y in (.2, .8) for z in (.4, 1)])
        s, e, w = r.arm[sd]; d = (w - e).normalized(); tube('hag', [e.lerp(w, .2), w], [3, 2.3]); flesh('robe', lambda: tube('robe', [s, s.lerp(e, .5), e], [5.6, 5, 5.2]), smooth=3)
        with at(frame(d, V(0, 1, 0), e) @ RZ(90)): cloth('robe', [(0, 2, 0, 5.4, 5.4), (-1, -7, 0, 7, 6.4), (-3.4, -15, 0, 10, 7.6)], folds=5, amp=.08, rag=6, seed=5 + sd, th=1.1, lining='robe2')
        if pot: paw(r, sd, 'hag', 11, 2.4, 1.4, 3.5, .6, 'bone2', 4); F = None
        elif p.get('dead'): paw(r, sd, 'hag', 11, 2.4, 1.4, 3.5, p['grip'], 'bone2', 4); F = None
        elif sd > 0 and free: F = paw(r, sd, 'hag', 11, 2.4, 1.4, 3.5, p['grip'], 'bone2', 4)
        else: fist(r, sd, 'hag', BW, 3.9, 'bone2', 'witch ' + a, 1); F = None
        if F and sp_: q = F @ V(15, -3, 0); r.mark['spell'] = q; ball('dspell*', q, 5 * sp_); ball('white*', q + V(0, 0, 2.6 * sp_), 2.8 * sp_); [tube('dspell*', [q + V(cos(x), sin(x), .2) * 6 * sp_, q + V(cos(x + 30), sin(x + 30), .2) * 10 * sp_], [.9, .3]) for x in range(0, 360, 72)]
        if F and fl_:
            r.mark['flask'] = F @ V(9, -1, 0)
            with at(TR(F @ V(9, -1, 0)) @ TR(0, 3, 0) @ RZ(18)): flask('glassg*', 1.5); [ball('glassg*', (-4 + 4 * q, 16 + 4 * q, 1), 2.2 - .5 * q) for q in range(3)]
    flesh('hag', lambda: tube('hag', [r.N @ V(-2, -3, 0), r.H @ V(1, 4, 0)], [4, 4]))
    with at(r.H @ TR(4, 9, 0) @ sc(1.08)):
        j = p['jaw']; h = head('hag', 'hag2', j, (10.4, 9.6, 9.6), (8, 9.4, 7.8), (6.6, 3.8, 4), 3.0, 2.3, 1.7, 5.4, 1.1, 1.1, 3.0, 4.2, .72, lambda: (tube('hag', [(8, -10 - 2 * j, 0), (12.6, -12 - 2 * j, 0), (15.4, -10.4 - 2 * j, 0)], [3, 2.4, 1.3]), ball('hag', (16.4, -1, 1.4), 1.3))); paint(h, 'hag2', lambda x, y, z: (np.hypot((y - 4.4 + .2 * x) / .5, 1) < 0)); eyes('red*', 10.2, 2, 4.3, (1.6, 1.8, 2.8), 18, 'white*'); teeth(10.8, -7 - j, 4.2, .8 + 2.6 * j, 5, 2.2, 1.1, bend=2.8)
        with whole():
            for z in (-1, 1): [tube('ghair', [(3 - 3.2 * q, 9, 9 * z), (1 - 3.6 * q, -2, (11 + .5 * q) * z), (-3 - 5 * q - 3 * c, -14, (12 + q) * z), (-8 - 7 * q - 8 * c, -26 - 2 * q + 4 * c, (11 + q) * z)], [2.6, 3.2, 2.6, .5]) for q in range(4)]
            [tube('ghair', [(-8, 8, z), (-13, -4, z), (-20 - 4 * c, -20, z * 1.3)], [4, 4, .7]) for z in (-5, 0, 5)]
        with at(TR(-1, 10, 0) @ RZ(8) @ RX(-5) @ sc(.88)):      # the hat has seen much weather
            with whole(): put(cloth('hat', [(0, 2.6, 0, 11, 11), (0, 1, 0, 17, 17.6), (0, -1.6, 0, 25, 26)], folds=5, amp=.07, seed=3, th=.9, lining='robe2'), STACK[-1]); flesh('hat', lambda: tube('hat', [(0, 1, 0), (-1, 11, 0), (-3, 22, 0), (-9, 32, 0), (-18, 37, 1), (-25, 33, 2)], [12.4, 10.6, 8, 5.4, 3.4, .9]), vox=.8, smooth=2)
            torus('obi', (0, 4.4, 0), 12.2, 1.9, rx=90); box('gold', (12.6, 4.6, 2), (1, 3.3, 3.3), rx=8, bev=.6); box('hat', (13.4, 4.6, 2), (.6, 1.6, 1.6), rx=8, bev=.2); tube('rope', [(4, 15, 10), (7.4, 17, 6), (8.4, 20, 1)], .7); torus('hat', (-3, 20.4, 0), 8.2, .9, rx=84)
            for x, z, s in ((-2, 17, 1), (4, 19, .7), (-9, 15, .8)): cyl('bone', (x, 0, z), (x, 5 * s, z), 1.2); put(lathe('shroom', [(4.6 * s, 0), (4.2 * s, 2 * s), (2.4 * s, 3.8 * s), (.1, 4.4 * s)]), STACK[-1] @ TR(x, 4.4 * s, z)); ball('white', (x + 1.6 * s, 7.4 * s, z + 2.4 * s), .8)

# ------------------------------------------------------------------------------------------------ the Betrayed Baron
def longsword(lit=0):
    if lit: tube('ember*', [(12, 0, 0), (66, 0, 0), (78, 0, 0)], [5.6, 4.6, 1.2], soft=False)
    ridge('swordg*' if lit else 'blade', [(8, -4.2), (66, -3.2), (78, 0), (66, 3.2), (8, 4.2)], 2, 3.4); plate('steel2', [(10, -.9), (54, -.6), (54, .6), (10, .9)], .7, z=1.7); tube('gold', [(9, -13, 0), (6, -7, 0), (6, 0, 0), (6, 7, 0), (9, 13, 0)], [2.3, 1.9, 2.6, 1.9, 2.3]); ball('ice*', (6.6, 0, 2), 1.9); cyl('bcape2', (5, 0), (-9, 0), 2.1); [torus('gold', (x, 0, 0), 2.1, .6, ry=90) for x in (1, -3, -7)]; ball('gold', (-11, 0, 0), 3.3)
def shield_():
    """looks along z"""
    lx = lambda m, prof: put(lathe(m, prof, 40), STACK[-1] @ RX(90)); lx('plate_', [(25, -1), (24, 1.6), (17, 4.6), (9, 6.4), (.1, 7)]); torus('gold', (0, 0, .4), 25, 2.1); torus('plated', (0, 0, 4.6), 16.6, 1.1); [put(ridge('gold', [(6, -2.4), (23, -3.4), (23, 3.4), (6, 2.4)], 1.5, 2.4), STACK[-1] @ RZ(q) @ TR(0, 0, 4.2) @ RY(15)) for q in range(0, 360, 90)]; ball('gold', (0, 0, 6.6), (7, 7, 3)); ball('ice*', (0, 0, 8.6), (3.6, 3.6, 2.2)); [ball('gold2', (25 * cos(q), 25 * sin(q), 1.8), 1.3) for q in range(0, 360, 45)]; tube('plated', [(-14, 13, 4.8), (-9, 8, 6.4), (-6, 9, 6.6)], .6)
@boss('baron', dict(leg=(31, 31), hip=8, torso=44, chest=.5, sw=18, arm=(26, 27), neck=7, ank=5),
      dict(open=28, lean=4, bend=5, nod=-3, turn=20, py=-3, fn=(-9, 0, 0, 3), ff=(13, 0, 0, 3), hn=(12, -31, 9), hf=(33, -20, 9), jaw=.05, ws=(.93, .36, -.1), sh=(8, 2)),
      dict(open=6, lean=10, bend=4, nod=-5, turn=24, px=3, py=-7, fn=(23, 0, 0, 2), ff=(-20, 0, 0, 2), hn=(-20, 18, 36), hf=(38, -12, 6), en=(-.8, .1, .9), jaw=.9, ws=(-.62, .74, .25), sh=(6, 0)))
def baron(r, p, a):
    pl, pd = 'plate_', 'plated'
    with at(r.C): cloth('bcape', [(-5, 20, 0, 9, 18), (-10, 6, 0, 14, 22), (-16, -22, 0, 17, 25), (-22, -52, 0, 20, 28), (-29, -84, 0, 23, 32)], 104, 256, 13, .11, 20, 5, 1.4, 'bcape2')
    with at(r.C):      # the daggers of his own knights
        for y, z, ry_ in ((20, 8, 20), (12, -4, 0), (5, 11, 26)):
            with at(TR(-11, y, z) @ RY(-ry_) @ RZ(152)): ridge('blade', [(-6, -2), (10, -2), (10, 2), (-6, 2)], 1.2, 2); tube('gold', [(10, -5, 0), (11, 0, 0), (10, 5, 0)], 1.4); cyl('blood', (11, 0), (19, 0), 1.7); ball('gold', (20, 0, 0), 2.2)
    for sd in (-1, 1):
        h, k, an, _ = r.leg[sd]; leg('black2', r, sd, (8, 7, 5, 5, 4)); flesh(pl, lambda: tube(pl, [h.lerp(k, .1), h.lerp(k, .45) + V(.8, 0, 0), h.lerp(k, .8)], [9.6, 9, 7]), smooth=2); flesh(pl, lambda: tube(pl, [k.lerp(an, .18), k.lerp(an, .45) + V(-1, 0, 0), k.lerp(an, .96)], [7.2, 8, 5.4]), smooth=2); flesh(pl, lambda: ball(pl, k + V(3, 0, 0), (5.4, 6.4, 6.2)), vox=.7, smooth=1); spike(pl, k + V(6, 1, 0), (1, .5, 0), 7, 3.2); d = (an - k).normalized()
        for q, rr in ((.2, 8.2), (.93, 6.4)): tube('gold', [k.lerp(an, q), k.lerp(an, q + .05)], rr, n=24)
        tube('gold', [h.lerp(k, .78), h.lerp(k, .84)], 7.7, n=24); shoe(pl, r, sd, 18, 5, 4.6, 'black2'); [torus(pd, an + V(4 + 4 * q, -1, 0), 5 - .5 * q, .8, ry=90) for q in range(3)]
    bulk('black2', r, 16.5, 10, 22, 0, .66)
    with at(r.T): [torus(pd, (0, y, 0), 10.4, 2.1, rx=90) for y in (4, 8.4, 12.8)]
    with at(r.C):
        c = flesh(pl, lambda: (ball(pl, (.6, 8, 0), (12.6, 13.6, 16.4)), ball(pl, (4, 3, 0), (10.4, 8, 11))), vox=.9, smooth=2); paint(c, 'gold', lambda x, y, z: ((np.abs(np.abs(z) - 2.4 - .55 * np.abs(y - 6)) < .9) | (np.abs(z) < .7) & (y < 2)) & (x > 4) & (y < 17)); torus('gold', (13, 6.6, 0), 4.6, 1.3, ry=90); ball('ice*', (13.6, 6.6, 0), (1.8, 3.6, 3.6)); flesh(pl, lambda: torus(pl, (0, 20, 0), 8.6, 2.5, rx=90), vox=.7, smooth=1); torus('gold', (0, 22, 0), 8.6, 1, rx=90)
    with at(r.pel):
        cloth(pl, [(0, 8, 0, 11, 13.6), (0, -1, 0, 13.6, 17), (0, -12, 0, 15.4, 19)], folds=1, amp=0, th=2); [cloth('gold', [(0, y, 0, rx, rz), (0, y - 2, 0, rx + .4, rz + .5)], folds=1, amp=0, th=2) for y, rx, rz in ((-10.6, 15.7, 19.3), (9, 11.6, 14.2))]; cloth('bcape', [(3, 6, 0, 12, 12), (6, -10, 0, 14, 15), (7, -34, 0, 15, 17)], -24, 24, 3, .03, 9, 3, 1.3, 'bcape2')
        with at(TR(9, -3, 15)): flesh('leather', lambda: (ball('leather', (0, -3, 0), (5.4, 6, 5)), tube('leather', [(0, 2, 0), (0, 5, 0)], [2.4, 3.4])), vox=.6); torus('gold', (0, 2, 0), 2.7, .8, rx=90); [cyl('silver', (x, y, 4.6), (x, y, 5.8), 2.1) for x, y in ((-2, 3.4), (2.4, 4.4))]      # the silver he was sold for
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; d = (w - e).normalized(); arm('black2', r, sd, (6, 5.4, 4.4, 4.6, 3.4)); flesh(pl, lambda: tube(pl, [s.lerp(e, .3), s.lerp(e, .85)], [7, 6]), smooth=2); flesh(pl, lambda: tube(pl, [e.lerp(w, .2), e.lerp(w, .45), e.lerp(w, .95)], [6.6, 6.6, 5]), smooth=2); tube('gold', [e.lerp(w, .8), e.lerp(w, .88)], 6.4, n=24); flesh(pl, lambda: ball(pl, e, 6), vox=.7, smooth=1); o = (e - s.lerp(w, .5)).normalized(); spike(pl, e + o * 3, o, 8, 3)
        with at(r.C @ TR(-.5, 17, 18 * sd)):
            for q in range(3): flesh(pl, lambda: ball(pl, (0, 2 - 5 * q, (1.4 + 1.5 * q) * sd), (11 - .9 * q, 7.4 - q, 9.4 - 1.1 * q)), vox=.75, smooth=1)
            torus('gold', (0, 1.4, 2.2 * sd), 10, 1.2, rx=78 * sd); spike(pl, (-1, 7, 3 * sd), (-.25, 1, .5 * sd), 9, 3)
        if sd > 0:
            S = fist(r, sd, pl, V(*p['ws']), 4.8, name='baron ' + a)
            r.tip['ws'] = (S @ V(76, 0, 0), S @ V(16, 0, 0))
            with at(S): longsword(p.get('lit', 0) > .5)
        elif p.get('bare'): F_ = paw(r, sd, pl, 9, 2.8, 1.8, 4.2, .15 if a == 'toss' else .6); r.mark['hand'] = F_ @ V(10, 0, 0)
        else:
            paw(r, sd, pl, 9, 2.8, 1.8, 4.2, .9); r.mark['shield'] = w + V(p['sh'][0], p['sh'][1], 0)
            with at(TR(w + V(p['sh'][0], p['sh'][1], 0)) @ RY(p.get('sr', 66 if a == 'stand' else 52)) @ RX(-4)): shield_()
    flesh('bskin2', lambda: tube('bskin2', [r.N @ V(0, -3, 0), r.H @ V(0, 5, 0)], [5.4, 5]))
    with at(r.H @ TR(2, 10, 0) @ sc(1.08)):
        j = p['jaw']; h = head('bskin', 'bskin2', j, (10.8, 10.6, 9.8), (8.4, 10.2, 8.2), (6.2, 4.8, 6), 3, 2.2, 1.7, .5, 1, 1.0, 3.1); eyes('ice*', 10.3, 1.9, 4.3, (1.6, 1.8, 2.8), 14, 'white*', 'bhair')
        if j > .4: ball('mouthd', (11, -8.4, 0), (2, 2.8, 3.8)); [box('tooth', (12.6, -6.6, 1.5 * q), (.5, .9, .6), bev=.2) for q in (-1.5, -.5, .5, 1.5)]
        else: tube('bskin2', [(11.4, -7.6, -3), (12, -7.3, 0), (11.4, -7.6, 3)], .7)
        with whole(): [tube('bhair', [(13, -4.6, .3 * z), (13.2, -5.6, 3 * z), (11.6, -5.2, 6.6 * z), (11, -2.4, 9.4 * z), (12, -1.4, 10 * z)], [1.3, 1.8, 1.4, .8, .3]) for z in (-1, 1)]
        spike('bhair', (11, -11.6 - 2 * j, 0), (.35, -1, 0), 8, 2.4)
        with whole():
            flesh('bhair', lambda: ball('bhair', (-4, 9.4, 0), (11.2, 10.4, 10.8)), vox=.8, smooth=2); [tube('bhair', [(7 - abs(q) * .5, 11.6, 2.2 * q), (3, 18 - .3 * abs(q), 2.5 * q), (-7, 20 - .6 * abs(q), 2.6 * q), (-15, 12, 2.5 * q)], [1.4, 2.8, 3, 2]) for q in range(-3, 4)]; [tube('bhair', [(1 - 4 * q, 10, 9.8 * z), (-3 - 4 * q, 0, 11 * z), (-7 - 3 * q, -10, 11 * z), (-9 - 4 * q, -18, 12 * z)], [3, 3.4, 2.9, .5]) for z in (-1, 1) for q in range(3)]
        with at(TR(-2, 14, 0) @ RZ(8)): torus('gold', (0, 0, 0), 11.4, 1.5, rx=90); [(cyl('gold', (11.4 * cos(q), 0, 11.4 * sin(q)), (11.8 * cos(q), 4, 11.8 * sin(q)), 1), ball('silver', (11.9 * cos(q), 5.4, 11.9 * sin(q)), 2.1)) for q in range(0, 360, 45)]

# ------------------------------------------------------------------------------------------------ the Possessed Doll
@boss('doll', dict(leg=(27, 27), hip=7.5, torso=38, chest=.5, sw=15, arm=(25, 26), neck=4, ank=5),
      dict(open=34, lean=2, bend=3, nod=0, turn=34, tilt=8, py=-2, fn=(-8, 0, 0, 3), ff=(12, 0, 0, 3), hn=(-3, -17, 35), hf=(31, -14, 12), en=(-.3, .8, 1), ef=(-.4, .5, .9), grip=.3, jaw=.35),
      dict(open=20, lean=14, bend=6, nod=-6, turn=34, tilt=-9, px=2, py=-5, fn=(20, 0, 0, 3), ff=(-16, 0, 0, 3), hn=(-16, 12, 38), hf=(44, 2, 12), en=(-.4, .8, 1), ef=(-.3, .9, .6), grip=.1, jaw=1))
def doll(r, p, a):
    BASE = STACK[-1] @ r.root.inverted(); j = p['jaw']; cut_, mad, big, out, gap = p.get('cut', 0), p.get('mad', 0), p.get('big', 0), p.get('out', 0), p.get('gap', 0); jn = 'hex*' if big and not out else 'pegs'; g0, g1 = (.05 + .05 * gap, .80 - .05 * gap) if big else (.02, .84); red = 'socket' if out else 'red*'
    with at(r.C):      # coat-tails
        for z in (-1, 1): cloth('dcoat', [(-3, 0, 2 * z, 11, 13), (-6, -18, 3 * z, 13, 14), (-12, -44, 6 * z, 14, 14)], *((112, 176) if z > 0 else (184, 248)), 5, .05, 7, 3, 1.5, 'obi')
    for sd in (-1, 1):
        h, k, an, _ = r.leg[sd]
        for a_, b_, q in ((h, k, 7), (k, an, 6)): flesh('dtrous', lambda: tube('dtrous', [a_.lerp(b_, g0), a_.lerp(b_, .5), a_.lerp(b_, g1)], [q, q * .98, q * .9]), smooth=2)
        [tube('hex*', [x.lerp(y, .8) + V(0, 0, q), x.lerp(y, 1.0) + V(2 * q, 0, -q), y.lerp(z_, .12) + V(0, 0, q)], 1.5, soft=False) for x, y, z_ in ((h, k, an), (k, an, an + V(3, -2, 0))) for q in (-2, 2)] if big and gap > .1 and not out else None; ball(jn, k, 4.2 if big else 5); cyl('gold', k + V(0, 0, 4.6 * sd), k + V(0, 0, 5.8 * sd), 2); ball(jn, an + V(0, 3, 0), 4); shoe('black2', r, sd, 17, 6, 5.4, 'black'); ball('white', an + V(4, 1.4, 0), (5, 4, 5.4))
    flesh('dcoat', lambda: ([ball('dcoat', r.C @ V(0, 5, 0), (10.4, 13, 14))], tube('dcoat', [r.pel @ V(0, 1, 0), r.C @ V(0, -2, 0)], [10, 9.6]), tube('dcoat', [r.C @ V(-1, 13, -12), r.C @ V(-1, 15, 0), r.C @ V(-1, 13, 12)], [5.4, 6, 5.4])), smooth=3)
    with at(r.C):
        flesh('dshirt', lambda: ball('dshirt', (5, 3, 0), (7.4, 13.6, 6.6)), vox=.7, smooth=2); [ball('black', (12.2 - .05 * (y - 4) ** 2, y, 0), 1.3) for y in (7, 1, -5)]
        for z in (-1, 1): put(plate('dcoat2', [(0, 15), (5, 12), (6, 3), (1.5, -11), (-1, -2)], 1.0), STACK[-1] @ TR(10.6, 1, 5.4 * z) @ RY(90 - 24 * z) @ Matrix.Scale(-z, 4, (1, 0, 0))); [ball('gold', (11.4, y, 6.6 * z), 1.2) for y in (-9,)]
        [flesh('obi', lambda: (ball('obi', (12, 17, 5.4 * z), (3, 5.2, 5.2)), ball('obi', (12, 17, 2 * z), (2.4, 2.6, 3))), vox=.6, smooth=1) for z in (-1, 1)]; ball('obi', (13.6, 17, 0), (2.6, 3, 2.6)); ball('gold', (11, 7, 9), (1.4, 2, 2)); [tube('hex*', q, .7, soft=False) for q in ([(11.6, -1, 2), (11.4, -5, 4), (10.4, -7, 1.6), (9.4, -12, 3)],)]
    TOP = V(p['px'] + 4 + p.get('cx', 0), 226, 0); S_end = []
    for sd in (-1, 1) if not big else ():
        s, e, w = r.arm[sd]; d = (w - e).normalized(); ball('dcoat', s, (7.4, 7.4, 7))
        flesh('dcoat', lambda: tube('dcoat', [s, s.lerp(e, .8)], [6.6, 5.4]), smooth=2); ball('pegs', e, 4.6); cyl('gold', e + V(0, 0, 4.2 * sd), e + V(0, 0, 5.4 * sd), 1.8); flesh('dcoat', lambda: tube('dcoat', [e.lerp(w, .18), e.lerp(w, .62)], [5.2, 6]), smooth=2); tube('dshirt', [e.lerp(w, .62), e.lerp(w, .80)], 6.2, n=24); ball('gold', e.lerp(w, .71) + V(0, 0, 6 * sd), 1.4); ball('pegs', w - d, 3.6)
        F = r.hand(sd); paw(r, sd, 'porc', 12.5, 3.3, 2.0, 5, p['grip']); [ball('porc2', F @ V(7, 2.4, z), .8) for z in (-3.3, 0, 3.3)]; S_end.append(F @ V(3, 3, 0))
    if big:      # the coat hangs in rags where his arms were torn out, and his head floats on what holds him together
        for sd in (-1, 1):
            s = r.arm[sd][0]; ball('dcoat', s + V(0, 0, -1.5 * sd), (7.6, 7.8, 6)); ball('pegs', s + V(0, 0, 3.4 * sd), (4.6, 4.8, 3)); [spike('dcoat', s + V(6 * cos(q), 6.4 * sin(q), 2 * sd), (.5 * cos(q), .5 * sin(q) - .2, 1 * sd), 6 + 2 * (q % 7) / 6, 2.2) for q in range(0, 360, 45)]
            if not out: ball('hex*', s + V(0, 0, 6 * sd), 2.8); [tube('hex*', [s + V(0, 0, 5 * sd), s + V(3 * q, 3, 10 * sd), s + V(6 * q, -1 + 4 * q, 15 * sd)], [1.5, 1.1, .2], soft=False) for q in (-1, 1)]
        nb, nt = r.N @ V(0, -2, 0), r.H @ V(2, 2, 0); F_ = frame(nt - nb); Ln = (nt - nb).length
        with whole():
            for q in range(4): tube('hexd*' if q % 2 else 'hex*', [nb + F_.col[0].xyz * Ln * t / 8 + (F_.col[1].xyz * cos(q * 90 + t * 42) + F_.col[2].xyz * sin(q * 90 + t * 42)) * (4.6 - .25 * t) for t in range(9)], 1.9, soft=False) if not out else None
        [ball('porc2', nb.lerp(nt, t), (2.6, 3.4, 3.4)) for t in (.1, .36, .62, .88)]
    else: flesh('porc2', lambda: tube('porc2', [r.N @ V(0, -4, 0), r.H @ V(0, 6, 0)], [5.2, 5])); torus('pegs', r.N @ V(0, 3, 0), 5.2, 1.4, rx=90)
    with at(r.H @ TR(3, 17, 0) @ sc(1.62 if not big else 1.42)):
        h = flesh('porc', lambda: (ball('porc', (-1, 4, 0), (12.4, 13, 12)), ball('porc', (2, -3, 0), (9.6, 8.6, 9.6)), [ball('porc', (6.4, -2.6, 6 * z), (3.6, 3.4, 3.4)) for z in (-1, 1)], ball('porc', (12, 0, 0), (2.6, 2.4, 2.2)), [ball('porc', (-1, 1, 12 * z), (2.4, 3.6, 1.7)) for z in (-1, 1)]), vox=.7, smooth=2)
        paint(h, 'blush', lambda x, y, z: (np.hypot((y + 1.8) / 1.9, (np.abs(z) - 8) / 2.0) < 1) & (x > 4)); paint(h, 'mouthd', lambda x, y, z: (x > 2) & (y < -5.6) & (np.abs(z) < 6.2)); paint(h, 'hex*', lambda x, y, z: (x > -2) & (z > .5) & (np.abs(z - 3.4 - .34 * (y - 5) - 1.1 * np.sign(np.sin(y * 1.5))) < .5) & (y > 5) | (x > 2) & (y > 9) & (np.abs(y - 11 - .5 * (z - 5) * np.sign(np.sin(z * 1.9))) < .5) & (z > 2) & (z < 11) | (x > 0) & (np.abs(z + 8 + .3 * (y + 4)) < .45) & (y < 1) & (y > -9))
        for z in (-1, 1):
            e_ = TR(9.2, 4.4, 4.7 * z) @ RY(-24 * z)
            with at(e_):
                if mad: ball('socket', (0, 0, 0), (2.4, 5.0, 4.6)); ball(red, (1.3, 0, 0), (1.9, 3.8 if z > 0 else 3.0, 3.6 if z > 0 else 2.8)); ball('white*' if not out else 'socket', (2.9, .2, -.4 * z), 1.1 if z > 0 else .8); ball('black', (3.2, .2, -.4 * z), .45)      # red, and not the same size
                elif z > 0: ball('socket', (0, 0, 0), (2.2, 4.4, 4.0)); ball('hex*', (1.4, 0, 0), (1.4, 2.4, 2.2)); ball('white*', (2.5, .3, 0), .8)      # where an eye fell out something else looks out
                else: ball('white', (0, 0, 0), (2.4, 4.4, 4.0)); ball('black', (1.2, -.2, 0), (1.7, 2.7, 2.5)); ball('white*', (2.6, 1, .8), .9)
            if mad: tube('dhair', [(13, 6.4, 1.2 * z), (12, 9.6, 5 * z), (8, 13, 8.4 * z)], [1.3, 1.6, .5])      # his brows meet in rage
            else: tube('dhair', [(11.2, 9.6 + (1.8 if z > 0 else 0), 2 * z), (10.2, 11.4 + (1.2 if z > 0 else 0), 5.4 * z), (6.6, 10.4, 8.8 * z)], [.8, 1.2, .5])
        with at(TR(0, -2.8 * j, 0)):      # the jaw hangs on its hinge
            jw = flesh('porc', lambda: (ball('porc', (3.6, -8.6, 0), (7.8, 4.4, 6.2))), vox=.6, smooth=1); tube('lips', [(9.4, -6, -5), (11.6, -6.6, -2), (11.8, -6.8, 0), (11.6, -6.6, 2), (9.4, -6, 5)], [.5, .9, 1.0, .9, .5]); [spike('tooth', (10.6, -5.2, 1.9 * q), (.1, 1, .1 * q), 3.6 + (q * 2) % 3 * .5, 1.1, n=4) for q in (-2, -1, 0, 1, 2)] if mad else [box('tooth', (10.4, -4.6, 1.9 * q), (.8, 1.5, .8), bev=.2) for q in (-1.5, -.5, .5, 1.5)]
        if mad: ball('mouthd', (6.6, -5.6 - 1.4 * j, 0), (4.4, 2 + 1.5 * j, 5.6)); [tube('porc2', [(9.4, -4.4, 6.2 * z), (9.6, -6 - 1.4 * j, 5.8 * z), (9, -7 - 2.8 * j, 5.6 * z)], [1, .5, .9]) for z in (-1, 1)]      # torn open from ear to ear
        elif j > 1.1: ball('mouthd', (6.6, -5.6 - 1.4 * j, 0), (4.4, 2 + 1.5 * j, 5.6))
        tube('lips', [(9, -2.4, -7), (11.2, -4.6, -4), (12, -4.8, 0), (11.2, -4.6, 4), (9, -2.4, 7)], [.5, .8, .9, .8, .5]); [spike('tooth', (11.2, -4.8, 1.9 * q), (.05, -1, .1 * q), 4.2 + (q * 2 + 1) % 3 * .5, 1.15, n=4) for q in (-2, -1, 0, 1, 2)] if mad else [box('tooth', (11, -6.1, 1.9 * q), (.8, 1.1, .8), bev=.2) for q in (-1.5, -.5, .5, 1.5)]; [tube('socket', [(10.4, -3.8, 6.7 * z), (8.4, -9 - 3 * j, 6.5 * z), (5, -12.4 - 3 * j, 6.2 * z)], .5) for z in (-1, 1)]
        with whole():
            g = flesh('dhair', lambda: (ball('dhair', (-3.4, 7.6, 0), (12.6, 12.6, 12.6)), tube('dhair', [(4, 16, -6), (8, 16.4, 0), (6, 15, 8), (0, 11, 12)], [2.6, 3.4, 3, 2])), vox=.75, smooth=2)
            if g: cut(g, lambda c: not (c.x > 2 and c.y < 11.4) and c.y > -3)
            if mad:      # his parting is gone, the hair stands up and hangs into his face
                rnd = random.Random(7)
                for q in range(22): an_ = q * 137.5; t = ((q + .5) / 22) ** .5; spike('dhair', (-3.4 + 10.5 * t * cos(an_), 19 - 7.5 * t * t, 10.5 * t * sin(an_)), (.8 * t * cos(an_) - .15 + rnd.uniform(-.3, .3), .95 - .5 * t, t * sin(an_) + rnd.uniform(-.3, .3)), rnd.uniform(8, 15), 2.5, bow=(rnd.uniform(-3, 4), -3, rnd.uniform(-4, 4)))
                [tube('dhair', [(7, 17.4, z0), (12, 15, z0 * 1.1), (13.6, 10.4, z1)], [2, 1.5, .3]) for z0, z1 in ((-7, -8.6), (-1, -.4), (7, 9.4))]
        ht = p.get('hat', 0); HT = TR(-4, 19, 1) @ RX(8) @ RZ(8)
        if ht: HT = STACK[-1].inverted() @ (BASE @ TR(*V(*(BASE.inverted() @ STACK[-1] @ HT).translation).lerp(V(p['px'] + 76, 8, 12), min(1, ht)) + V(0, 150 * ht * (1 - min(1, ht)), 0)) @ RY(-20) @ RZ(-250 * min(1, ht) + 160 * min(1, ht)) @ sc(1.62))
        if ht <= 1:
          with at(HT): cyl('black2', (0, 0), (0, 1.6), 9); cyl('black2', (0, 1), (0, 12), 5.6, 6.6); cyl('obi', (0, 1.6), (0, 4.6), 5.9, 6.1)      # the showman's hat, far too small
        S_end.append(STACK[-1] @ V(-4, 19, -4))
    if cut_:      # torn strings: short ends at his wrists, long ones on the cross
        if not big: [tube('bone2', [S_end[q], S_end[q] + V(-3, -7, 2), S_end[q] + V(1, -14, 1), S_end[q] + V(-2, -20, 3)], .55, n=8) for q in (0, 1)]
        if big: return
        f_ = p.get('fall', 0); C_ = BASE.inverted() @ BASE @ (r.root.inverted() @ TR(p['px'] + 4 - 66 * f_, 226 + (5 - 226) * f_ * f_, 30 * f_) @ RY(-32 - 20 * f_) @ RZ(p.get('ct', 8) * (1 - f_) + 30 * f_ * (1 - f_)))
        with at(C_): box('wood', (0, 0, 0), (27, 1.9, 2.6), bev=.7); box('wood2', (0, 2.6, 0), (2.6, 1.6, 41), bev=.7); box('wood', (17, 2.4, 0), (1.9, 1.5, 11), bev=.5); ball('hex*', (0, 5, 0), 2)
        for q, v in (((0, 1, -40), (6, -1, 4)), ((0, 1, 40), (-6, -1, 3)), ((-4, 0, 0), (-4, -1, 6)), ((17, 1, 10), (5, -1, 5)), ((-26, 0, 0), (-5, -1, 2))): t = C_ @ V(*q); k_ = 1 - f_; tube('bone2', [t, t + V(v[0] * .5 - 2, -14 * k_ - 1, v[2]), t + V(v[0] * 1.6, -30 * k_ - 1.5, v[2] * 2), t + V(v[0] * 3, -46 * k_ - 2, v[2] * 2.4)], .5, n=8)
        return
    R0 = STACK[-1].inverted(); ends = [S_end[0], S_end[1], R0 @ S_end[2]]; C_ = TR(TOP) @ RY(p.get('cy', -32)) @ RZ(p.get('ct', 8 if a == 'stand' else -12))
    with at(C_): box('wood', (0, 0, 0), (27, 1.9, 2.6), bev=.7); box('wood2', (0, 2.6, 0), (2.6, 1.6, 41), bev=.7); box('wood', (17, 2.4, 0), (1.9, 1.5, 11), bev=.5); ball('hex*', (0, 5, 0), 2)
    for q, t in ((ends[0], V(0, 2, -40)), (ends[1], V(0, 2, 40)), (ends[2], V(-4, 0, 0))): t = C_ @ t; tube('bone2', [t, t.lerp(q, .5) + V(1, 0, 0), q], .5, n=8)
    t = C_ @ V(17, 2, 10); tube('bone2', [t, t + V(1, -12, 1), t + V(-2, -24, 2), t + V(2, -33, 2)], .5, n=8); t = C_ @ V(-26, 0, 0); tube('bone2', [t, t + V(-1, -14, 1), t + V(2, -27, 2)], .5, n=8)
BOSS['doll2'] = (dict(leg=(36, 36), hip=7.5, torso=42, chest=.5, sw=14, arm=(25, 26), neck=27, ank=5), dict(stand=dict(open=30, lean=4, bend=3, nod=-6, turn=32, tilt=-5, py=-3, fn=(-13, 0, 0, 3), ff=(15, 0, 0, 3), jaw=.7, big=1, mad=1, cut=1, hat=2, gap=1)), lambda r, p, a: big_(r, p, a))
def big_(r, p, a):
    with at(sc(1.34)): doll(r, p, a)
def dollarm(r, p, a):
    """one arm of the giant: shoulder, elbow, wrist are given as they stand on the picture"""
    k = .79; s, e, w = (V(q[0] / k, q[1], q[2]) for q in (p['S'], p['E'], p['H'])); d = (w - e).normalized(); f = 1.34; out = p.get('out'); jn = 'pegs' if out else 'hex*'; r.arm[1] = (s, e, w)
    with whole(): tube('dcoat', [s.lerp(e, .06), s.lerp(e, .45), s.lerp(e, .84)], [9.2, 9.6, 7.6]); tube('dcoat', [e.lerp(w, .16), e.lerp(w, .58)], [7.4, 8.4])
    u = (e - s).normalized(); ball('pegs', s, 6); [spike('dcoat', s.lerp(e, .09) + (frame(u) @ V(0, 8 * cos(q), 8 * sin(q))), -u + (frame(u) @ V(0, cos(q), sin(q))) * .35, 7 + 2 * (q % 7) / 6, 2.8) for q in range(0, 360, 45)]; ball(jn, e, 5.4); cyl('gold', e + V(0, 0, 5.4), e + V(0, 0, 7), 2.4)
    if not out: ball('hex*', s - u * 5, 3.4); [tube('hex*', [s - u * 4, s - u * 10 + V(0, 4 * q, 2), s - u * 17 + V(0, 2 * q, 0)], [1.9, 1.3, .2], soft=False) for q in (-1, 1)]; [tube('hex*', [s.lerp(e, .84) + V(0, 0, q), e + V(0, 1, -q), e.lerp(w, .16) + V(0, 0, q)], 1.7, soft=False) for q in (-3, 3)]
    tube('dshirt', [e.lerp(w, .58), e.lerp(w, .80)], 8.6, n=24); ball('gold', e.lerp(w, .69) + V(0, 0, 8.4), 1.9); ball(jn, w - d * 1.5, 4.8)
    F = paw(r, 1, 'porc', 12.5 * f, 3.3 * f, 2.0 * f, 5 * f, p['grip']); [ball('porc2', F @ V(9.4, 3.2, z), 1.1) for z in (-4.4, 0, 4.4)]; t = F @ V(2, 1, 7); q = 3 * math.sin(math.tau * p.get('str_', 0)); tube('bone2', [t, t + V(-5 + q, -9, 2), t + V(1 - q, -19, 1), t + V(-5 - q, -28, 3)], .65, n=8)
BOSS['dollarm'] = (dict(), dict(stand=dict(S=(-34, 98, 0), E=(-13, 56, 5), H=(24, 66, 2))), dollarm)
