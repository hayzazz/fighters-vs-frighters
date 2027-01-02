"""More of the remade bosses, see bosses3d.py: the Monster, Jack, the Shinigami, the Dreamer."""
from bosses3d import *

def face_x(M): return STACK[-1] @ M @ RY(90)      # a flat shape that looks forwards
def put(o, M):
    if o is not None and not K.DRY[0]: o.matrix_world = M
    return o

# ------------------------------------------------------------------------------------------------ the Professor's Monster
def loose(m, f=None, curl=None, k=1.0, pale=0):
    """his big hand on its own, made like the one on his arm: x = where the fingers go, y = its back, the knuckles at 0. f = where the tips stand (frankhand in bossanim.py), or curl = 0 stretched .. 1 a fist. At its end a bone, and the thread it was sewn on with"""
    w, rad, pl = 6.6, 4.3, 10.6; z = -1; P = []
    with at(sc(k)):
        for q in range(4):
            u = q / 3; K0 = V(-1.6 * (u - .38) ** 2 * 6, .5, (.5 - u) * 3 * w * z); L = 21 * (.93, 1, .95, .78)[q] * 1.15
            if curl is None: g = f[q + 1]; T = V(15 + 3 * (q in (1, 2)) + g[0], g[2] + g[1], K0.z * 1.45)
            else: T = None
            if T is not None: e, T = K.ik(K0, T, L * .52, L * .56, V(.25, 1, 0)); e2 = e.lerp(T, .55) + V(.8, 1.2, 0); P.append([K0, e, e2, T])
            else:
                an = 6; R_ = [K0]
                for ln, b in ((.45, 6 + 70 * curl), (.31, 12 + 70 * curl), (.24, 8 + 42 * curl)): an -= b; R_.append(R_[-1] + V(cos(an), sin(an), .10 * (.5 - u) * 2 * z * (1 - curl)) * L * ln)
                P.append(R_)
        B_ = V(-15, -2.4, 5.4 * z)
        if curl is None: g = f[0]; e, T = K.ik(B_, V(-1 + g[0], g[2] + g[1], 20 * z), 13, 12, V(.2, .8, z)); TH = [B_, e, e.lerp(T, .6) + V(.6, .8, 0), T]
        else: TH = [B_, V(-7, -6, 14 * z), V(1, -9 - 5 * curl, (17 - 9 * curl) * z), V(6, -10 - 8 * curl, (17 - 15 * curl) * z)]
        def body(): tube(m, [(-27, 0, 0), (-19, .4, 0), (-11, .6, 0)], [6.6, 7.2, 7.4]); [tube(m, [V(-15, .4, q[0].z * .55), q[0]], [6.4, rad * 1.24]) for q in P]; tube(m, [TH[0], TH[0].lerp(TH[1], .6)], [rad * 1.35, rad * 1.35])
        flesh(m, body, vox=.95, smooth=3); [tube(m, q, [rad * 1.12, rad * 1.1, rad, rad * .84], n=12) for q in P]; tube(m, TH, [rad * 1.3, rad * 1.28, rad * 1.15, rad * .9], n=12)
        tube('blood', [(-29, 0, 0), (-26, 0, 0)], [5.6, 6.9]); tube('bone', [(-35, .6, 0), (-27, 0, 0)], 2.7); ball('bone', (-35.4, 2, 0), 2.6); ball('bone', (-35.4, -1.4, 0), 2.6)
        with at(TR(-25, 0, 0) @ RY(90)): torus('stitch', (0, 0, 0), 7.2, .9)
        [tube('stitch', [(-28, 7 * cos(q), 7 * sin(q)), (-22, 7.7 * cos(q), 7.7 * sin(q))], .8) for q in range(0, 360, 45)]; [tube('stitch', [(-26, 6.6 * cos(q), 6.6 * sin(q)), (-32, 8 * cos(q) - 2, 9 * sin(q)), (-37, 8 * cos(q) - 5, 8 * sin(q))], .6) for q in (70, 200)]
def frankhand(r, p, a):
    M = TR(p['x'], p['up'], 0) @ RZ(-p['tilt']) @ RX(p['roll'])
    with at(M): loose('fpale', [(g[0], g[1], -p['up'] + 2.5) for g in p['f']] if p.get('curl') is None and not p.get('fly') else [(g[0], g[1], -18) for g in p['f']], p.get('curl'))
BOSS['frankhand'] = (dict(leg=(10, 10)), dict(stand={}), frankhand)
@boss('frank', dict(leg=(31, 31), hip=15, torso=68, chest=.5, sw=32, arm=(42, 43), neck=2, ank=6),
      dict(open=28, lean=10, bend=17, nod=-4, turn=22, py=-4, fn=(-11, 0, 0, 6), ff=(17, 0, 0, 5), hn=(12, -66, 8), hf=(26, -58, 7), grip=.4, jaw=.3),
      dict(open=14, lean=16, bend=12, nod=-6, turn=20, px=4, py=-9, fn=(27, 0, 0, 5), ff=(-22, 0, 0, 4), hn=(-24, 52, 44), hf=(56, -16, 6), en=(-.7, .3, .9), grip=.9, jaw=1))
def frank(r, p, a):
    for sd in (-1, 1): leg('leather', r, sd, (14.5, 13, 10, 9.6, 7)); shoe('black2', r, sd, 22, 9, 7.6, 'black', 16, 'iron'); h, k, an, _ = r.leg[sd]
    ball('zshirt', r.leg[1][1] + V(5.4, 0, 4), (6, 7, 6)); [tube('stitch', [r.leg[1][1] + V(10, q, 1), r.leg[1][1] + V(9.6, q + .6, 7)], .7) for q in (-4, 0, 4)]
    b = bulk('fgreen', r, 32, 19, 33, 4, .84, 1.15); F_ = r.C
    paint(b, 'fpale', lambda x, y, z: z + .25 * y + 1.5 * np.sin(y * .5) > 4, F_); paint(b, 'stitch', lambda x, y, z: (np.abs(z + .25 * y + 1.5 * np.sin(y * .5) - 4) < .8) & (x > 0), F_); paint(b, 'stitch', lambda x, y, z: (np.abs(z + .25 * y + 1.5 * np.sin(y * .5) - 4) < 3.2) & (np.abs(np.mod(y, 5) - 2.5) < .6) & (x > 0), F_)
    paint(b, 'fgreen2', lambda x, y, z: (np.abs(y + 2 + .2 * np.abs(z + 2)) < .8) & (x > 6) & (z < 2), F_)
    with at(r.pel): cloth('black2', [(1, 15, 0, 20, 27), (1, 8, 0, 20, 27)], folds=1, amp=0, th=2); box('gold2', (21.6, 11, 0), (1.8, 5.4, 6), bev=1); box('black2', (23, 11, 0), (1, 3, 3.4), bev=.4)
    with at(r.T):      # the professor's coat burst at the seams a long time ago
        cloth('fcoat', [(-3, 66, 0, 12, 20), (-3, 58, 0, 22, 34), (-2, 40, 0, 25, 35), (-1, 14, 0, 22, 30), (-4, -10, 0, 24, 31), (-8, -36, 0, 28, 34)], 66, 294, 7, .07, 14, 3, 1.8, 'fcoat2')
    with at(r.C):      # leather straps and the machine that keeps him going
        tube('leather2', [(-16, 26, 24), (4, 27, 20), (18, 14, 9), (19, 2, -4), (12, -12, -20)], 2.5); box('iron', (20.6, 8, 3), (2, 8, 8), rx=-14, bev=1.4); torus('copper', (22.6, 8, 3), 5, 1.3, ry=90); ball('volt*', (22.4, 8, 3), (1.6, 3.6, 3.6)); [ball('steel', (22.6, 8 + y, 3 + z), 1.1) for y in (-6, 6) for z in (-6, 6)]
        for z, L in ((15, 1), (-13, .9)):
            with at(TR(-17, 24, z) @ RZ(18) @ RX(z * .8) @ sc(L)): cyl('iron', (0, -14), (0, 6), 7.6); cyl('iron', (0, 6), (0, 9), 8.8); cyl('black2', (0, 8), (0, 34), 3.2); [torus('copper', (0, 11 + 3.5 * q, 0), 5.6 - .45 * q, 1.6, rx=90) for q in range(6)]; ball('steel', (0, 36, 0), 5)
        A_, B_ = TR(-17, 24, 15) @ RZ(18) @ RX(12) @ V(0, 36, 0), TR(-17, 24, -13) @ RZ(18) @ RX(-10.4) @ sc(.9) @ V(0, 36, 0); rnd = random.Random(3); P = [A_.lerp(B_, t / 7) + V(rnd.uniform(-3, 3), 5 * math.sin(math.pi * t / 7) + (rnd.uniform(-5, 5) if 0 < t < 7 else 0), 0) for t in range(8)]; tube('spark*', P, 1.1, soft=False); [tube('spark*', [P[k], P[k] + V(-5, 7, 2), P[k] + V(-4, 11, 1), P[k] + V(-9, 16, 0)], .7, soft=False) for k in (1, 4)]
        [tube('copper', [(-10, 20, 17 * z), (4, 28, 19 * z), (17, 18, 10 * z), (21, 11, 6 * z + 3)], 1.2) for z in (-1, 1)]
    off = p.get('off') or p.get('rip'); rp = p.get('rip') or 0
    if p.get('grab'):      # the other hand closes round the wrist
        s, e, w = r.arm[1]; d = (w - e).normalized(); q = w + d * (4 + rp); s = r.arm[-1][0]; el, w2 = K.ik(s, q + V(1, 15, -6), 42, 43, V(-.3, .5, -1)); r.arm[-1] = (s, el, w2); r.p['uf'] = (.3, .2, -1)
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; d = (w - e).normalized(); m = 'fgreen' if sd > 0 else 'fpale'; hm = 'fpale' if sd > 0 else 'fpurp'; arm(m, r, sd, (16, 15, 11, 13.6, 8.6), 1.1)
        flesh('fcoat', lambda: (tube('fcoat', [s, s.lerp(e, .45), e, e.lerp(w, .18)], [18, 17.4, 14, 14]), ball('fcoat', s + V(0, 2, 0), (18, 16, 16))), vox=1.1, smooth=3); F = frame(d, V(0, 1, 0), e.lerp(w, .18))
        with at(F): [spike('fcoat', (-1, 12.6 * cos(q), 12.6 * sin(q)), (1, .1 * cos(q), .1 * sin(q)), 11 + 4 * sin(q * 5), 4.6) for q in range(0, 360, 40)]
        q_ = frame(d, V(0, 1, 0), w - d * 3)
        with at(q_ @ RY(90)): torus('stitch', (0, 0, 0), 9, 1)
        with at(q_): [tube('stitch', [(-4, 9.3 * cos(q), 9.3 * sin(q)), (4, 9.5 * cos(q), 9.5 * sin(q))], .9) for q in range(0, 360, 30)]
        if sd > 0 and off: tube('blood', [w - d * 2, w + d * 1.5], [7.6, 6.6]); tube('bone', [w, w + d * 7], 2.7); [ball('bone', w + d * 7.4 + V(0, z * 1.7, z), 2.5) for z in (-1, 1)]; r.mark['stump'] = w
        if sd > 0 and rp:
            with at(frame(d, handup(d, 1), w + d * (26 + rp))): loose(hm, curl=.3)
        elif sd < 0 or not off: F_ = paw(r, sd, hm, 21 if sd > 0 else 18, 6.6, 4.3 if sd > 0 else 3.4, 10.6 if sd > 0 else 9, p['grip'], None if sd > 0 else 'bone2', 5)
        if sd < 0 and p.get('held'):
            c = F_ @ V(18, -6, 0); r.mark['held'] = c
            with at(TR(c) @ RZ(62 if d.y > .3 else 20) @ TR(25, 0, 0)): loose('fpale', curl=.25)
    flesh('fgreen', lambda: tube('fgreen', [r.N @ V(-3, -9, 0), r.H @ V(2, 5, 0)], [14, 12]))
    for sd in (-1, 1): a_, b_ = r.H @ V(1, 2, 9 * sd), r.H @ V(1, 3, 19 * sd); cyl('iron', a_, b_, 2.8); cyl('steel', b_, r.H @ V(1, 3.4, 22 * sd), 5)
    with at(r.H @ TR(6, 15, 0) @ sc(1.46)):
        j = p['jaw']; h = head('fgreen', 'fgreen2', j, (10.6, 9, 10), (9, 10, 9), (8.4, 6.2, 8.2), 2.6, 3.2, 2, 0, 1, .8, 3.0, 4.3, .75, lambda: ball('fgreen', (-1, 13, 0), (9.6, 4.6, 9.6)))
        seam = lambda y: 1.6 + 1.1 * np.sin(y * .7)
        paint(h, 'fpale', lambda x, y, z: (z > seam(y)) & ~((np.hypot((y - 1.9) / 2.85, (np.abs(z) - 4.3) / 3.0) < 1) & (x > 4))); paint(h, 'stitch', lambda x, y, z: (np.abs(z - seam(y)) < .45) & (x > 0)); paint(h, 'stitch', lambda x, y, z: (np.abs(z - seam(y)) < 1.9) & (np.abs(np.mod(y, 3.4) - 1.7) < .42) & (x > 0) & (np.abs(y - 2) > 2))
        eyes('volt*', 10.4, 1.9, 4.3, (1.6, 1.9, 2.8), 6, 'socket'); tube('fhair', [(12.6, 5.6, 1.6), (12.2, 5.6, 5), (9, 5, 8)], 1.0); tube('fhair', [(12.6, 5.6, -1.6), (12.2, 5.6, -5), (9, 5, -8)], 1.0)
        teeth(12, -8.6 - j, 5.4, .8 + 2.6 * j, 6, 2.2, 1.3, lower=True)
        with whole():
            flesh('fhair', lambda: ball('fhair', (-3, 13.6, 0), (11.6, 6.4, 11)), vox=.8, smooth=2); rnd = random.Random(2)
            for q in range(26): a_ = q * 137.5; t = (q / 26) ** .5; spike('fhair', (-3 + 10 * t * cos(a_), 17 - 4.6 * t * t, 9.6 * t * sin(a_)), (cos(a_) * t - .25, .75 - .8 * t, sin(a_) * t), rnd.uniform(7, 11), 2.8, bow=(1.5, -2, 0))
            [spike('fhair', (-4, 9 - 3 * q, 10 * z), (-.5, -.9, .3 * z), 8, 2.8) for q in range(3) for z in (-1, 1)]
        box('iron', (4, 8.6, 9.4), (4.4, 3.4, 1), rx=-14, rz=8, bev=.6); [ball('steel', (4 + x, 8.6 + y, 10.6 - .2 * y), .8) for x in (-3, 3) for y in (-2, 2)]

# ------------------------------------------------------------------------------------------------ Jack the Reaper
def vine(m, pts, r, n=3, tw=1.4, ph=0):
    """a limb of branches that wind round each other"""
    with whole():
        P = [V(*q) for q in pts]
        for k in range(n):
            Q = []
            for i in range(13):
                t = i / 12 * (len(P) - 1); j = min(len(P) - 2, int(t)); c = P[j].lerp(P[j + 1], t - j); F = frame(P[j + 1] - P[j], V(.3, .2, 1)); q_ = math.tau * (k / n + tw * i / 12) + ph; w = r * (1 - .35 * i / 12); Q.append(c + F.col[1].xyz * w * .62 * math.cos(q_) + F.col[2].xyz * w * .62 * math.sin(q_))
            tube(m, Q, [r * .66 * (1 - .35 * i / 12) for i in range(13)], n=10)
def jackhand(r, p, sd):
    F = paw(r, sd, 'bark', 13, 3.8, 2.0, 5, p['grip'])
    if sd > 0: r.tip['n'] = (F @ V(46, -18, 0), F @ V(6, 0, 0))
    if sd > 0 and p.get('bomb'):
        r.mark['bomb'] = F @ V(14, 4, 0)
        with at(TR(F @ V(14, 4, 0)) @ RY(-30)): flesh('pump', lambda: [ball('pump', (4 * cos(q), 0, 4 * sin(q)), (6, 8, 6)) for q in range(0, 360, 60)], vox=.8); [ball('ember*', (9.2, 1.6, 3.4 * z), (1.4, 1.8, 1.9)) for z in (-1, 1)]; ball('ember*', (9.2, -3.4, 0), (1.4, 1.4, 4)); tube('stem', [(0, 7, 0), (-1, 11, 0), (-4, 15, 0)], [2, 1.5, 1]); ball('ember*', (-5, 17, 0), 2.6); ball('white*', (-5, 17, 1.6), 1.4)
    with at(F):
        for k in (0, 1, 2, 3, -1): P = r.fing[sd][k]; g = (P[-1] - P[-2]).normalized(); L = 24 if k < 0 else 37 - 3 * abs(k - 1.5); cyl('iron', P[-1] - g * 3, P[-1] + g * 2, 2.5); spike('blade', P[-1], g, L, 2.5, bow=(-2, -L * .34, 0), n=8)
@boss('jack', dict(leg=(35, 35), hip=7, torso=46, chest=.5, sw=17, arm=(36, 38), neck=7, ank=4),
      dict(open=26, lean=9, bend=16, nod=-4, turn=26, py=-7, fn=(-11, 0, 0, 5), ff=(16, 0, 0, 3), hn=(2, -40, 20), hf=(44, -28, 8), en=(-1, .1, .8), grip=.12, jaw=.3),
      dict(open=8, lean=24, bend=14, nod=-20, turn=30, px=3, py=-14, fn=(30, 0, 0, 4), ff=(-25, 0, 0, 4), hn=(-28, 40, 36), hf=(62, -12, 6), en=(-.7, .5, .9), grip=.04, jaw=.6))
def jack(r, p, a):
    for sd in (-1, 1):
        h, k, an, _ = r.leg[sd]; vine('bark', [h, h.lerp(k, .5), k], 6, ph=sd); vine('bark', [k, k.lerp(an, .5), an], 5, ph=2 + sd); ball('bark', k, 5.4); spike('bark2', k + V(3, 1, 0), (1, .8, .2 * sd), 9, 2.4); spike('bark2', k.lerp(an, .5), (-1, .5, .5 * sd), 8, 1.8)
        with at(TR(an)): [tube('bark', [(-3, 0, 0), (6, -1, 5 * z), (13, -3, 8 * z), (18, -2.6, 7.4 * z)], [3.6, 3, 2.1, .6]) for z in (-1, 0, 1)]; tube('bark', [(0, 0, 0), (-7, -2, 0), (-11, -3, 1)], [3, 2, .6])
    with at(r.pel): flesh('bark', lambda: (ball('bark', (0, 1, 0), (7, 6, 10)), tube('bark', [(0, 0, -9), (0, 3, 0), (0, 0, 9)], [5, 5, 5])))
    vine('bark', [r.pel @ V(0, 2, 0), r.T @ V(-1, 13, 0), r.C @ V(-2, 0, 0)], 7.6, 4, 1.2)
    with at(r.C):      # a fire burns where his heart was
        ball('emberd*', (1, 8, 0), (8, 9.4, 9.6)); ball('ember*', (4, 7.4, 1), (6, 6.4, 6.6)); vine('bark2', [(-8, -4, 0), (-9, 8, 0), (-6, 22, 0)], 6, 3)
        for q in range(5): y = 17 - 5 * q; w = 14.5 - .5 * abs(q - 1.6) * 2; [tube('bark', [(-8, y + 2, 2 * z), (-3, y + 2.4, w * z), (7, y - .6, w * .84 * z), (12.4 - .5 * q, y - 3, 2.4 * z)], [1.9, 1.7, 1.5, 1.0]) for z in (-1, 1)]
        tube('bark', [(12.6, 16, 0), (13, 6, .6), (10.4, -7, 0)], [2.2, 1.8, 1]); tube('bark', [(-2, 18, -17), (0, 21, 0), (-2, 18, 17)], [5.4, 5, 5.4])
        for z in (-1, 1): [spike('bark2', (-5 - 2 * q, 20, (9 + 4 * q) * z), (-.7, 1, .5 * z), 14 - 3 * q, 2.4) for q in range(3)]
        cloth('sack', [(-2, 27, 0, 9, 11), (-2, 22, 0, 15, 20), (-4, 12, 0, 18, 25), (-7, -2, 0, 20, 27)], 46, 314, 9, .08, 11, 6, 1.5, 'sack2'); cloth('sack', [(-9, 20, 0, 10, 20), (-14, 0, 0, 14, 23), (-19, -26, 0, 17, 25), (-24, -54, 0, 20, 27)], 116, 244, 11, .12, 24, 8, 1.5, 'sack2')
        rnd = random.Random(6); [spike('straw', (-2 + 11 * cos(q), 24, 13 * sin(q)), (cos(q), -.35 + rnd.uniform(-.5, .4), sin(q)), rnd.uniform(8, 13), 1.4, bow=(0, -3, 0)) for q in range(-150, 151, 25)]; tube('rope', [(-4, 26, -11), (8, 24, -8), (11.4, 22, 0), (8, 24, 8), (-4, 26, 11)], 1.8)
    with at(r.pel): cloth('sack', [(0, 8, 0, 9, 12), (0, -2, 0, 12, 15), (0, -22, 0, 15, 19)], folds=7, amp=.1, rag=17, seed=4, th=1.3, lining='sack2'); cloth('rope', [(0, 9, 0, 10, 13), (0, 5.4, 0, 10.6, 13.6)], folds=40, amp=.03, th=2)
    for sd in (-1, 1):
        s, e, w = r.arm[sd]
        if sd > 0 and p.get('gone'): vine('bark', [s, e, w], 5.8, ph=sd); r.mark['arm'] = w; continue      # from the wrist on the game draws it (reachDraw)
        vine('bark', [s, s.lerp(e, .5), e], 5.8, ph=sd); vine('bark', [e, e.lerp(w, .5), w], 4.8, ph=1 + sd); ball('bark', e, 4.8); d = (w - e).normalized(); [spike('bark2', e.lerp(w, q) , V(-.4, 1, .5 * sd) - d * .5, 9 - 4 * q, 2) for q in (.05, .45)]
        jackhand(r, p, sd)
    vine('bark', [r.N @ V(-1, -3, 0), r.H @ V(1, 3, 0)], 5)
    with at(r.H @ TR(5, 18, 0) @ RX(-4)):      # the lantern on his shoulders
        j = p['jaw']; R = 20
        def pk():
            for q in range(12): an_ = q * 30 + 15; ball('pump', (8.6 * cos(an_), 0, 8.8 * sin(an_)), (12.2, 16.6, 12.2), n=20)
        k = flesh('pump', pk, vox=.75, smooth=2)
        ey = lambda y, z, g: ((np.abs(z) - 3 + g > 0) & (y > -1.4 - g + .10 * (np.abs(z) - 3)) & (y < 3.2 + g * 1.4 + .62 * (np.abs(z) - 3)) & (np.abs(z) < 13 + g) & (y < 12.5 + g - .55 * (np.abs(z) - 3) * (np.abs(z) > 10)))
        def mo(y, z, g): c = -8.4 + .05 * z * z; o = (4.2 + 2.0 * j) * np.sqrt(np.clip(1 - (z / (14.4 + g)) ** 2, 0, 1)) + g * .8; tooth = (np.abs(np.mod(z + 20.5, 7) - 3.5) < 1.5) ; return (np.abs(z) < 14.4 + g) & (y < c + o - (tooth & (g < .1)) * 2.3) & (y > c - o + ((np.abs(np.mod(z + 17, 7) - 3.5) < 1.4) & (g < .1)) * 2.1)
        no = lambda y, z, g: (np.abs(z) < 1.9 + g - .5 * (y + 3)) & (y > -4.4 - g) & (y < .4 + g)
        for g, c in ((1.1, 'pump2'), (0, 'emberd*'), (-.9, 'ember*')):
            paint(k, c, lambda x, y, z: (x > 0) & (ey(y, z, g) | (mo(y, z, g) if g > -.5 else mo(y, z * 1.12, g)) | no(y, z, g)))
        paint(k, 'pump2', lambda x, y, z: (np.hypot((x + 6) / 5, (z - 15) / 7) < 1) & (y > 6) & (np.sin(y * 2 + x) > .2)); tube('stem', [(0, 13, 0), (-1, 20, 0), (-5, 27, 1), (-12, 30, 2)], [5.4, 3.6, 3, 3.4]); [tube('stem', [(2 * cos(q), 15.6, 2 * sin(q)), (7 * cos(q), 16.6, 7 * sin(q)), (11 * cos(q), 15, 11 * sin(q))], [2.4, 1.8, .6]) for q in range(0, 360, 60)]
        tube('stem', [(-3, 19, 2), (2, 24, 8), (-3, 20, 15), (-4, 12, 19), (-1, 8, 20)], [1.1, 1, .9, .8, .5])

# ------------------------------------------------------------------------------------------------ the Shinigami
def katana(L=74, w=2.9):
    """along x, the hand at 0"""
    c = lambda t: 9 * t * t; n = 14; top = [(6 + L * i / n, c(i / n) + w * .8) for i in range(n)]; bot = [(6 + L * i / n, c(i / n) - w) for i in range(n)]; ridge('blade', bot + [(7 + L, c(1) + w)] + top[::-1], 1.5, 2.4); torus('gold', (5.4, 0, 0), 3.2, 1.5, ry=90); cyl('gold', (4.4, 0), (6.4, 0), 3.6); cyl('obi', (4, 0), (-15, 0), 1.9); [torus('black', (x, 0, 0), 1.9, .7, ry=90) for x in (1, -3, -7, -11)]; ball('gold', (-15.4, 0, 0), 2.3); tube('obi', [(-16, -1, 0), (-20, -6, 1), (-18, -12, 2), (-21, -18, 2)], [1, 1, 1.2, 1.8])
@boss('shinigami', dict(leg=(31, 31), hip=6, torso=46, chest=.5, sw=15.5, arm=(27, 27), neck=8, ank=4),
      dict(open=30, lean=4, bend=6, nod=-3, turn=22, py=0, fn=(-5, 0, 0, 1), ff=(8, 0, 0, 1), hn=(15, -27, 11), hf=(31, -21, 7), jaw=.1, wn=(.9, -.72, .1), wf=(.95, -.42, 0), fly=0),
      dict(open=12, lean=18, bend=8, nod=-10, turn=20, px=4, py=-6, fn=(18, 0, 0, 1), ff=(-14, 0, 0, 1), hn=(2, 27, 24), hf=(44, -2, 8), en=(-.8, 0, .9), jaw=1, wn=(-.45, .9, .25), wf=(1, .12, 0), fly=1))
def shinigami(r, p, a):
    fl = p['fly']; rnd = random.Random(8)
    with at(r.pel):      # the robe: no feet, it ends in shreds and grave light
        cloth('kimono', [(-1, 10, 0, 10, 13), (-1, -4, 0, 13, 17), (-3 - 4 * fl, -28, 0, 18, 22), (-7 - 12 * fl, -60, 0, 24, 28)], 22, 382, 11, .09, 25, 5, 1.5, 'obi'); cloth('kimono2', [(-3, 8, 0, 11, 14), (-6, -14, 0, 17, 21), (-11 - 8 * fl, -42, 0, 23, 27)], 60, 300, 9, .10, 20, 9, 1.4, 'obi')
        cloth('obi', [(0, 17, 0, 11.4, 14), (0, 5, 0, 11.8, 14.6)], folds=1, amp=0, th=2); tube('rope', [(-2, 11, 15), (9, 11, 11), (13, 11, 0), (9, 11, -11), (-2, 11, -15)], 1.7); [tube('rope', [(12.6, 10, z), (15, 2, z * 1.6), (15.4, -12 - z, z * 1.8)], [1.5, 1.4, 2.2]) for z in (-2, 2.4)]
        [put(plate('paper', [(-3, 0), (3, 0), (3, -17), (1, -15.4), (-1, -18), (-3, -16)], .5), STACK[-1] @ TR(7 - 3 * q, 8, 13.6 + q) @ RY(50 + 14 * q) @ RZ(-6 + 9 * q)) for q in range(2)]
    flesh('kimono', lambda: ([ball('kimono', r.C @ V(0, 8, 0), (11, 15, 15.5))], tube('kimono', [r.C @ V(-1, 17, -14), r.C @ V(-1, 20, 0), r.C @ V(-1, 17, 14)], [6, 7, 6]), tube('kimono', [r.T @ V(0, 4, 0), r.C @ V(0, 0, 0)], [11.5, 12])), vox=1)
    with at(r.C):
        tube('white', [(6, 22, 6.6), (10.6, 12, 3), (11.6, 2, -2.6)], 1.9); tube('obi', [(4, 23, 9), (10, 12, 6), (11.4, 0, 0)], 1.6); tube('white', [(6, 22, -6.6), (10.4, 13, -2)], 1.9); tube('obi', [(4, 23, -9), (9.8, 12, -5.6), (10.8, 3, -3.4)], 1.5); rp = [(9 + 2 * math.sin(t * 3.14), 9 - 13 * math.sin(t * 3.14), 14 - 28 * t) for t in (i / 12 for i in range(13))]; [ball('barn', q, 2.5) for q in rp]; ball('maskr', rp[6], 3.2)
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; d = (w - e).normalized(); tube('mask', [e.lerp(w, .3), w], [3.4, 2.7]); flesh('kimono', lambda: tube('kimono', [s, s.lerp(e, .5), e], [7.6, 7, 7.4]), smooth=3); M = frame(d, V(0, 1, 0), e)      # wide sleeves, open at the wrist
        with at(M @ RZ(90)): cloth('kimono', [(0, 3, 0, 7.4, 7.4), (-1, -7, 0, 9, 8), (-6, -19, 0, 14.5, 9)], folds=5, amp=.07, rag=3, seed=3 + sd, th=1.3, lining='obi')
        W = V(*p['wn' if sd > 0 else 'wf'])
        if p.get('sw', 1) < .5: paw(r, sd, 'mask', 11, 2.7, 1.5, 4, p['grip']); continue
        S = fist(r, sd, 'mask', W, 4.3, None, 'shinigami ' + a); r.tip['wn' if sd > 0 else 'wf'] = (S @ V(82, 9, 0), S @ V(22, 1, 0))
        with at(S): katana()
    flesh('mask', lambda: tube('mask', [r.N @ V(0, -4, 0), r.H @ V(0, 5, 0)], [4.6, 4.4]))
    with at(r.H @ TR(2, 10, 0) @ sc(1.06)):
        j = p['jaw']; h = head('mask', 'maskr', j, (10.6, 11, 9.6), (8.6, 11, 8.2), (5.6, 5, 5.4), 2.9, 2.3, 1.6, .6, 0, 0, 3.2)
        paint(h, 'maskr', lambda x, y, z: (x > 3) & ((np.abs(np.abs(z) - 7.2 + .16 * (y + 1)) < .9) & (y < 0) & (y > -11) | (np.abs(y - 7.4 - .55 * (np.abs(z) - 3)) < .9) & (np.abs(z) > 2) | (np.abs(z) < .9) & (y > 6) | (np.abs(np.abs(z) - 3.4) < .7) & (y < -1.6) & (y > -7)))
        eyes('amber*', 10.5, 1.9, 4.3, (1.6, 1.8, 2.9), 20, 'socket'); teeth(11.2, -7.2 - j, 4.8, .9 + 2.8 * j, 7, 2.2, 1.0, fang=1.9, bg='maskr'); [spike('mask', (7.6, 11.6, 4.8 * z), (.5, 1, .35 * z), 15, 2.7, bow=(-5, 2, 0)) for z in (-1, 1)]; [torus('obi', (8.2, 12.6, 5 * z), 2.5, .9, rx=70) for z in (-1, 1)]
        with whole():
            flesh('hair', lambda: (ball('hair', (-4.4, 7.4, 0), (11.8, 12.4, 11.6)),), vox=.85, smooth=2)
            for z in (-1, 1): [tube('hair', [(5 - 3.4 * q, 15 - q, 3.4 * z), (4 - 3.6 * q, 9, 10.6 * z), (2.4 - 4 * q - 3 * fl, -8, (12 + .6 * q) * z), (1 - 5 * q - 10 * fl, -26, (13 + q) * z), (-2 - 6 * q - 20 * fl, -46 - 5 * q + 12 * fl, (12 + q) * z)], [2.4, 3.6, 3.5, 3, .6]) for q in range(4)]
            [tube('hair', [(-11, 14, z), (-16, 2, z * 1.3), (-19 - 5 * fl, -20, z * 1.6), (-20 - 14 * fl, -40 + 6 * fl, z * 1.7), (-24 - 24 * fl, -62 + 16 * fl, z * 1.6)], [4.4, 5, 4.8, 3.8, .7]) for z in (-8, -4, 0, 4, 8)]; tube('hair', [(-5, 18, 0), (-8, 24, 0), (-14, 27, 0), (-21, 22, 0)], [3, 3.6, 3.6, .8])
        torus('obi', (-6, 20.4, 0), 3.4, 1.3, rx=70); [put(plate('gold', [(-1, 0), (1, 0), (.5, 24), (-.5, 24)], .8), STACK[-1] @ TR(-6, 21, 0) @ RX(74 * z) @ RZ(12)) for z in (-1, 1)]

# ------------------------------------------------------------------------------------------------ the Drowned Dreamer
@boss('abyss_boss', dict(leg=(30, 30), hip=14, torso=56, chest=.5, sw=28, arm=(38, 39), neck=3, ank=5),
      dict(open=26, lean=10, bend=17, nod=0, turn=24, py=-5, fn=(-10, 0, 0, 6), ff=(17, 0, 0, 5), hn=(12, -54, 12), hf=(40, -36, 9), grip=.25, jaw=.3, reach=0),
      dict(open=14, lean=12, bend=8, nod=-10, turn=22, px=2, py=-7, fn=(24, 0, 0, 6), ff=(-20, 0, 0, 5), hn=(-22, 30, 44), hf=(54, 10, 18), en=(-.5, -.5, .9), grip=.05, jaw=1, reach=1))
def abyss_boss(r, p, a):
    m = 'sea'; rnd = random.Random(12); R_ = p['reach']
    for sd in (-1, 1):
        with at(r.C @ RZ(p['lean']) @ TR(-14, 12, 9 * sd) @ RY((30 if sd > 0 else -106) + 8 * R_) @ RZ(-6 - 10 * R_)): wing('seaw', 'sea2', 1.0 + .12 * R_, tips=((-58, 74), (-84, 36), (-78, -6), (-48, -34)), r=2.9, claw='bone')
    flesh('sea2', lambda: (tube('sea2', [r.pel @ V(-8, 0, 0), r.pel @ V(-26, -16, 5), r.pel @ V(-44, -38, 9), r.pel @ V(-62, -44, 12), r.pel @ V(-76, -36, 12)], [12, 10, 7.6, 5, 1])), smooth=3)
    for sd in (-1, 1):
        l = leg(m, r, sd, (16, 14, 10, 10, 7.4), 1.05); h, k, an, _ = r.leg[sd]; paint(l, 'sea2', lambda x, y, z: noise(x, y, z, .28, 2) > .42); foot(m, r, sd, 20, 8, 3, 'bone', 6, 5); [spike('sea3', k.lerp(an, q) + V(-6, 0, 0), (-1, .5, .2 * sd), 9, 3) for q in (.2, .55)]
    b = bulk(m, r, 28, 18, 27, 5, .84, 1.1); paint(b, 'sea2', lambda x, y, z: noise(x, y, z, .24, 1) > .45); paint(b, 'seab', lambda x, y, z: (np.abs(z) < 11 - .012 * (y + 6) ** 2) & (x > 5) & (y > -32) & (y < 16), r.C); paint(b, 'sea2', lambda x, y, z: (np.abs(z) < 10.5 - .012 * (y + 6) ** 2) & (x > 5) & (y > -30) & (y < 14) & (np.abs(np.mod(y + .12 * np.abs(z), 6) - 3) < .7), r.C)
    with at(r.C):
        [spike('sea3', (-16 + .25 * q, 24 - 9 * q, 0), (-1, .6, 0), 17 - 2 * q, 4.4) for q in range(5)]
        for c, n_ in (((-2, 20, 24), 9), ((2, 18, -25), 5)):
            for _ in range(n_): q = V(*c) + V(rnd.uniform(-9, 9), rnd.uniform(-3, 6), rnd.uniform(-5, 5)); d = V(rnd.uniform(-.4, .4), 1, rnd.uniform(-.5, .8) * (1 if c[2] > 0 else -1)).normalized(); cyl('barn', q - d * 2, q + d * 4, 3.3, 1.9, n=12); ball('socket', q + d * 4, 1.3)
        chain('iron', [(-14, 25, -14), (6, 24, -20), (19, 10, -8), (20, -2, 6), (12, -14, 22), (-8, -22, 24)], 3.6, 1.25)      # the chain of a ship that never came home
    with at(r.pel):
        cloth('leather2', [(1, 11, 0, 19, 24), (1, 5, 0, 19.4, 24.6)], folds=40, amp=.02, th=2); cloth('weed', [(1, 8, 0, 19, 24), (2, -6, 0, 21, 26), (2, -26, 0, 23, 28)], -60, 60, 13, .12, 21, 2, 1.3); cloth('weed', [(0, 8, 0, 19, 24), (0, -8, 0, 21, 26)], 80, 280, 11, .12, 14, 7, 1.3); ball('barn', (20.6, 8, 3), (3, 6, 6)); ball('bone', (22, 8.4, 3), (3, 4.4, 4)); [ball('socket', (24.4, 9, 3 + 1.7 * z), 1.2) for z in (-1, 1)]
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; o = (e - s.lerp(w, .5)).normalized(); l = arm(m, r, sd, (15, 13.4, 10, 12.4, 7.6), 1.05); paint(l, 'sea2', lambda x, y, z: noise(x, y, z, .28, 4) > .42); flesh(m, lambda: ball(m, s + V(0, 2, 0), (15, 14, 14)), vox=1.0)
        [spike('sea3', e.lerp(w, q) + o * 7, o - (w - e).normalized() * .6, 15 - 9 * q, 3.8) for q in (.05, .35, .65)]; [ball('bio*', e.lerp(w, .25 + .17 * q) + V(4, 1, 10.5 * sd - 2 * q * sd), 1.7) for q in range(3)]; paw(r, sd, m, 17, 5.6, 3.3, 8, p['grip'], 'bone', 10)
    flesh(m, lambda: tube(m, [r.N @ V(-3, -8, 0), r.H @ V(2, 6, 0)], [14, 13]))
    with at(r.H @ TR(6, 17, 0) @ sc(1.5)):
        j = p['jaw']
        def hd():
            ball(m, (-4, 9, 0), (13.6, 14.6, 12)); ball(m, (-9, 14, 0), (11, 11.4, 10)); ball(m, (4, 0, 0), (8.6, 8, 9)); [tube(m, [(11.6, 5.4, 1.2 * z), (10.6, 7.4, 5 * z), (4, 9, 10 * z)], [2, 2.7, 2]) for z in (-1, 1)]
            [tube(m, [(9 - .5 * abs(q), 9 + 2 * abs(q), 2.6 * q), (2, 20, 3.0 * q), (-9, 25.4 - .8 * abs(q), 2.8 * q), (-19, 16, 2.4 * q)], [1.2, 1.9, 2.0, 1.2]) for q in (-2, -1, 0, 1, 2)]
        h = flesh(m, hd, vox=.8, smooth=2); paint(h, 'sea3', lambda x, y, z: (y > 12) & (noise(x, y, z, .4, 2) > .35)); paint(h, 'socket', lambda x, y, z: (np.hypot((y - 2.6) / 3.1, (np.abs(z) - 5) / 3.4) < 1) & (x > 4)); eyes('dream*', 10.4, 2.6, 5, (2, 2.1, 3.3), 16, 'white*')
        for z in (-1, 1):      # ears like fins
            with at(TR(-3, 5, 9.6 * z) @ RY(-62 * z if z > 0 else 62 + 20) @ RZ(8)): put(plate('seaw', [(0, -4), (-8, -7), (-17, -5), (-14, 0), (-22, 5), (-14, 7), (-17, 14), (-8, 10), (0, 6)], .7), STACK[-1]); [tube('sea3', [(0, 1, 0), (x, y, 0)], [1.5, .5]) for x, y in ((-17, -5), (-22, 5), (-17, 14))]
        for q in range(9):
            t = (q - 4) / 4; an_ = t * 78; c = V(5 + 6.4 * cos(an_), -3 - 1.6 * (1 - abs(t)), 8.4 * sin(an_)); L = 25 - 9 * abs(t) + 7 * (q % 2); ph = q * .27; d = V(.28 + .9 * R_ * cos(an_), -1 + .8 * R_, .55 * R_ * sin(an_)).normalized(); c_ = V(3 * R_, 4 * R_ + 2, 2.0 * t * (1 + 3 * R_))
            P = worm('sea3' if q % 2 else m, c, d, L, 3.3, 2.2 + 2.4 * R_, ph, 12, .22, curl=c_); [ball('bone2', P[k] + V(2.3 - .14 * k, .4, 0), 1.0 - .04 * k) for k in range(2, 10, 2)] if q in (1, 3, 5, 7) else None
