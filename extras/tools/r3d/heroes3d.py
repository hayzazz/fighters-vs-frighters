"""The Fighters, second attempt (the first ones were turned down): detailed models on the head and the proportions of the older sprites (faces.py, cast.py). bosses3d.py loads this file. Two poses so far: stand and show.
The face is there twice: in 3D for the model, and for the sprite it is set pixel by pixel like on the older sprites (alienpix.stamp); r.mark says where eyes, nose and mouth are."""
from bosses3d import *
W2 = 15                               # the length of an upper arm and of a forearm
BONES = dict(leg=(18, 18), hip=5.2, torso=25, chest=.5, sw=11.4, arm=(W2, W2), neck=3.2, ank=4)

# ------------------------------------------------------------------------------------------------ parts
def spline_(P, n=6):
    P = [V(*p) for p in P]; out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        out += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (j / n for j in range(n))]
    return out + [P[-1]]
def lock(m, P, w=4, t=1.5, c=(-2, 0, 0), root=.55, tip=.08, grooves=3, full=.35, point=False):
    """a lock of hair: a flat, curved strand with grooves that gets thin towards its tip. It lies on the head (c = the middle of it)"""
    if K.DRY[0]: return None
    Q = spline_(P, 7); k = len(Q); vs, fs, N = [], [], 20; C = V(*c)
    for i, q in enumerate(Q):
        u = i / (k - 1); d = (Q[min(k - 1, i + 1)] - Q[max(0, i - 1)]).normalized(); o = q - V(C.x, min(C.y + 4, q.y), C.z); o = (o - d * o.dot(d)); o = o.normalized() if o.length > 1e-3 else d.orthogonal().normalized(); s = d.cross(o); g = (root + (1 - root) * min(1, u / full)) * (1 if u < .5 else max(tip, 1 - ((u - .5) / .5) ** 2.1))
        if point: g = max(tip, min(1, root + (1 - root) * u / full) * min(1, (1 - u) / .62))
        for j in range(N): a = 2 * math.pi * j / N; h = 1 - .22 * (.5 + .5 * math.cos(grooves * 2 * a)) * (math.sin(a) > 0); vs.append(q + s * (w * g * math.cos(a)) + o * (t * (.35 + .65 * g) * h * math.sin(a)))
    for i in range(k - 1): fs += [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for j in range(N)]
    return I.mesh(m, vs, fs + [tuple(range(N)), tuple((k - 1) * N + j for j in range(N))])
def shell(m, rings, a0=0, a1=360, trim=None, lining=None, tw=1.5, hem=1.7, folds=7, amp=.04, th=1.0, seed=1, n=120, per=9, sharp=1.0):
    """cloth that hangs round a body, finely woven: rings as in cloth(), a0 and a1 may be lists (one angle for every ring: an opening that gets narrower). trim = a border of even width along its edges and its hem"""
    if K.DRY[0]: return None
    k = len(rings); A0 = a0 if isinstance(a0, (list, tuple)) else [a0] * k; A1 = a1 if isinstance(a1, (list, tuple)) else [a1] * k; R = np.array([[*r, p, q] for r, p, q in zip(rings, A0, A1)], float); Q = []
    for i in range(k - 1):
        a, b, c, d = R[max(0, i - 1)], R[i], R[i + 1], R[min(k - 1, i + 2)]
        Q += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (j / per for j in range(per))]
    Q = np.array(Q + [R[-1]]); q = len(Q); O = np.zeros((q, n + 1, 3)); J = np.zeros_like(O)
    for i, (x, y, z, rx, rz, p0, p1) in enumerate(Q):
        t = i / (q - 1); a = np.radians(np.linspace(p0, p1, n + 1)); w = np.sin(a * folds + seed + .7 * np.sin(a * 3 + seed)); f = 1 + amp * (.15 + .85 * t) * np.sign(w) * np.abs(w) ** sharp; g = 1 - th / max(rx, rz)
        O[i] = np.stack([x + rx * f * np.cos(a), np.full(n + 1, y), z + rz * f * np.sin(a)], -1); J[i] = np.stack([x + rx * f * g * np.cos(a), np.full(n + 1, y), z + rz * f * g * np.sin(a)], -1)
    idx = np.arange(q * (n + 1)).reshape(q, n + 1); L = idx.size; cell = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); F = [*map(tuple, cell), *map(tuple, cell + L)]; rim = []
    for e in (idx[0], idx[-1]): rim += [(a, b, L + b, L + a) for a, b in zip(e, e[1:])]
    for e in (idx[:, 0], idx[:, -1]): rim += [(a, b, L + b, L + a) for a, b in zip(e, e[1:])]
    o = I.mesh(m, [tuple(v) for v in O.reshape(-1, 3)] + [tuple(v) for v in J.reshape(-1, 3)], F + rim); mi = np.zeros(len(F) + len(rim), np.int32); h = len(cell); names = [m]
    def use(x): names.append(x); o.data.materials.append(I.material(x)); return len(names) - 1
    if lining: mi[h:2 * h] = use(lining)
    if trim:
        u = np.linalg.norm(np.diff(O, axis=1), axis=-1); l = np.concatenate([np.zeros((q, 1)), u.cumsum(1)], 1); l = (l[:, 1:] + l[:, :-1]) / 2; d = np.minimum(l, u.sum(1)[:, None] - l); v = np.linalg.norm(np.diff(O, axis=0), axis=-1)[::-1].cumsum(0)[::-1]; v = (v[:, 1:] + v[:, :-1]) / 2; hit = ((d[:-1] + d[1:]) / 2 < tw) | (v < hem); c = use(trim); mi[:h][hit.ravel()] = c; mi[2 * h:] = c
    o.data.polygons.foreach_set('material_index', mi); return o
def legrings(r, L, top, rz, back=0, wide=0, fat=1.0):
    """the rings of the lower half of a coat: it goes round both legs wherever they are"""
    J = r.pel.inverted(); G = [[J @ q for q in r.leg[sd][:3]] for sd in (1, -1)]; out = []; r.raised = False
    if getattr(r, 'J', None) and getattr(r, 'name', 'john')[:4] != 'john':      # a knee that comes up steps out of the open front, and in a wide stance the coat ends above the knees
        up = [q for q in G if q[1].y > -12.5 and q[1].x > 5 and r.row not in ('walk', 'run', 'walkfire')]; r.raised = bool(up); wide_ = abs(G[0][2].x - G[1][2].x); L = max(16.5, L - .42 * max(0, wide_ - 19)); G = [q for q in G if q not in up] or [[V(q[0].x, q[0].y, q[0].z), V(q[0].x - 1, -16, q[0].z), V(q[0].x - 3, -30, q[0].z)] for q in G]
    def at_(y):
        X = []
        for h, kn, an in G:
            if y < min(kn.y, an.y): X.append((an.x, an.z, 5.2 * fat)); continue
            for a, b, r0, r1 in ((h, kn, 5.6, 4.9), (kn, an, 4.9, 5.2)):
                if min(a.y, b.y) - .1 <= y <= max(a.y, b.y) + .1: q = (y - a.y) / ((b.y - a.y) or 1); X.append((a.x + (b.x - a.x) * q, a.z + (b.z - a.z) * q, (r0 + (r1 - r0) * q) * fat))
        return X or [(0, 0, 5)]
    mv = getattr(r, 'J', None); lift = [(an.x + 5, an.z, 5.6, an.y) for h, kn, an in G if an.y > -L] if mv else []      # a lifted boot
    if mv and r.row in ('djump', 'djatk'): L = 21
    if mv and r.root.to_3x3()[1][1] > .97: L = max(17, min(L, (r.root @ r.pel.translation).y - 8.5))      # low down the coat gathers and the boots stay in sight
    for t in (.03, .16, .36, .66, 1):
        y = 1 - (L + 1) * t; X = at_(y) + (at_(y + 3.5) + at_(y - 3.5) + [q[:3] for q in lift if abs(y - q[3]) < 9] if mv else []); lo = min(min(x - q for x, z, q in X) - .6, -8.6 - 3 * t) - back * t; hi = max(8.6, max(x + q for x, z, q in X) + .6); c, a, b, s = (lo + hi) / 2, (hi - lo) / 2, rz + .6 + (2.8 + wide) * t, 1
        while s < (2.1 if mv else 1.7) and any(((x - c) / max(.5, a * s - q - 1.8)) ** 2 + (z / max(.5, b * s - q - 1.8)) ** 2 > 1 for x, z, q in X): s += .03
        out.append((c, y, 0, a * s, b * s))
    c, y, _, a, b = out[0]; return [(c * .5, top, 0, a * .88, b * .92)] + out
def S_at(yaw, pit, k=1.0, s=1): return V(15 * cos(pit) * cos(yaw), 16.8 * sin(pit), 14.4 * cos(pit) * sin(yaw) * s) * k
def head3(r, M, sk='sk', jaw='strong', j=0, iris='eyejo', brow='jbrow', by=.75, lift=-2, mouth=-36, beard=None, ears=True, slant=-1, white='eyew', eyes_=True, old=0, nose=1.0, shut=False):
    """the head of the older sprites as a real one. (0, 0, 0) = its middle, looking along x"""
    cw, A, C, cy, cz = dict(strong=(11.2, (-.6, -8.2, 8.5), (8.4, -13.2, 4.3), -13.8, 4.7), slim=(11.0, (.2, -7.0, 7.6), (7.6, -11.0, 3.0), -11.6, 3.2), fem=(10.3, (.6, -6.6, 6.6), (8.0, -10.6, 2.2), -11.2, 2.4), long=(10.6, (-.4, -8.0, 7.6), (8.6, -14.0, 3.0), -14.7, 3.7))[jaw]; o = 1.6 * j
    def f():
        ball(sk, (-.6, 3.2, 0), (14.6, 13.6, 13.8)); ball(sk, (3, -4.0 if jaw == 'fem' else -4.4, 0), (10.9, 7.9, 9.9) if jaw == 'fem' else (11.3, 8.8, cw)); ball(sk, (9.7, cy - o, 0), (3.3, 2.8, cz)); tube(sk, [(13.3, 1.6, 0), (14.7, -2.4, 0), (15.3, -4.6, 0)], [.9 * nose, 1.2 * nose, 1.6 * nose]); ball(sk, (14.2, -5.3, 0), (1.3, 1.0, 2.1 * nose))
        for z in (-1, 1):
            tube(sk, [(A[0], A[1] - o * .4, A[2] * z), (C[0], C[1] - o, C[2] * z)], [3.5, 3.0], soft=False); ball(sk, (8.4, -5.2, 6.0 * z) if jaw == 'fem' else (9.6, -5.4, 6.6 * z), (3.2, 2.8, 3.4)); tube(sk, [S_at(5, 11, .97, z), S_at(24, 15, .97, z), S_at(44, 9, .96, z)], [1.1, 1.5, 1.0])
            if ears: tube(sk, [(-1.4, -6.0, 12.4 * z), (-1.8, -2.4, 14.0 * z), (-3.4, 1.2, 14.4 * z)], [1.3, 2.2, 1.7])
    with whole():
        h = flesh(sk, f, vox=.55, smooth=3)
        if beard: paint(h, beard, lambda x, y, z: (y < -9.4 - o * .5 + .95 * np.maximum(0, np.abs(z) - 4.6) + .34 * np.maximum(0, 8 - x)) | (np.abs(z) < 5.6) & (y < -6.6 - .16 * np.abs(z)) & (x > 6))
        for s in (-1, 1):
            E = S_at(23, lift, .955, s)
            with at(TR(E) @ RY(-23 * s) @ RX(-slant * s)):
                if shut: tube('lash', [(.6, -.6, 3.4 * s), (1.5, -1.5, 0), (.6, -.8, -3.0 * s)], [.5, .8, .5])
                elif eyes_: ball(white + '*', (-.7, 0, 0), (1.7, 2.2, 3.3)); ball(iris + '*', (.55, -.05, -.1 * s), (.75, 2.15, 1.95)); ball('eyeb*', (1.0, -.2, -.1 * s), (.45, 1.25, .95)); ball('eyew*', (1.3, .75, .5), (.3, .5, .5)); tube('lash', [(.1, .7, 3.7 * s), (1.0, 2.1, 1.9 * s), (1.35, 2.5, 0), (.9, 1.7, -3.1 * s)], [.45, .85, .8, .4]); tube(sk, [(-.2, -1.6, 3.4 * s), (.7, -2.6, 0), (.1, -1.9, -3.0 * s)], [.4, .55, .4])
                lock(brow, [(.5, 4.6, -3.0 * s), (1.5, 5.4, 0), (.2, 5.0, 4.0 * s)], by, .7, c=(-8, 0, 0), root=.8, tip=.15)
        mp = S_at(1, mouth, 1.0)
        if j > .3: ball('mouthd', mp + V(-.3, -.6 - .8 * j, 0), (1.2, .8 + 1.6 * j, 3.0)); box('tooth', tuple(mp + V(.5, .5, 0)), (.4, .5, 2.0), bev=.2)
        else: tube('lipm', [mp + V(-.7, .1, 3.0), mp + V(.5, -.2, 0), mp + V(-.7, .1, -3.0)], [.35, .7, .35])
    r.face = IDS[0]; W = lambda p: M @ V(*p); r.mark.update(en=W(S_at(23, lift)), ef=W(S_at(22, lift, 1, -1)), no=W(S_at(1, lift - 10)), mo=W(S_at(1, mouth)), jaw=(j, 0, 0)); return h
def creased(m, P, R, dents=(), vox=.55, smooth=2):
    """a sleeve or a trouser leg with creases: dents = (where along it 0..1, how deep)"""
    Q = spline_(P, 12); k = len(Q); u = np.linspace(0, 1, k); r_ = np.interp(u, np.linspace(0, 1, len(R)), R)
    for c, d in dents: r_ = r_ - d * np.exp(-((u - c) / .022) ** 2) + d * .6 * np.exp(-((u - c - .045) / .025) ** 2)
    return flesh(m, lambda: tube(m, Q, [float(v) for v in r_], soft=False, n=24), vox=vox, smooth=smooth)
def strapped(m, a, b, rr, buckle='brass', h=.9, face=V(.4, .2, 1)):
    """a strap round a limb with a buckle on the side we see"""
    d = (b - a).normalized(); c = a.lerp(b, .5); tube(m, [c - d * h, c + d * h], rr, n=28, round_=False); o = (face - d * face.dot(d)).normalized(); F = frame(d, o, c + o * (rr + .2)); 
    with at(F): box(buckle, (0, 0, 0), (h + .5, .5, 1.3), bev=.25)
def boot3(r, sd, m='fboot', sole='boot2', shaft=12, strap='glove2'):
    h, kn, an, tl = r.leg[sd]; d = (kn - an).normalized()
    with at(TR(an) @ RY(-6 * sd) @ RZ(tl)):
        flesh(m, lambda: (tube(m, [(-3.4, -.2, 0), (1, 0, 0), (6, -.9, 0), (10, -1.5, 0), (13.4, -1.7, 0)], [4.4, 4.9, 4.1, 3.6, 2.7]), ball(m, (8.4, -1.5, 0), (6, 2.9, 5.0))), vox=.55, smooth=3); flesh(sole, lambda: (ball(sole, (8.2, -3.9, 0), (6.6, 1.3, 5.2)), ball(sole, (-2.4, -3.9, 0), (3.8, 1.5, 4.1)), box(sole, (3, -3.9, 0), (6, 1.0, 3.7))), vox=.55, smooth=2)
        tube(strap, [(1.2, -2.4, 5.0), (3.6, 1.9, 3.6), (4.4, 2.9, 0), (3.6, 1.9, -3.6), (1.2, -2.4, -5.0)], .75); ball('brass', (3.5, 1.5, 4.4), 1.1)
    creased(m, [an, an + d * shaft * .5, an + d * shaft], [4.4, 4.9, 5.7], ((.22, .5), (.42, .35))); tube(sole, [an + d * (shaft - 1.6), an + d * (shaft + 1.4)], [6.1, 6.3], n=28)

# what they hold and carry
def hand(r, sd, m, grip=None, nail=None, nl=3, k=1.0): return paw(r, sd, m, 7.2 * k, 1.95 * k, 1.25 * k, 3.1 * k, r.p['grip'] if grip is None else grip, nail, nl)
def grab(r, sd, m, W, name='', fixed=0, k=1.0): return fist(r, sd, m, V(*W), 3.3 * k, None, name, fixed)
def both(r, A, W, xn, xf, pn=((-.6, -.8, .6), (-.9, -.2, .7), (-.3, -1, .9)), pf=((-.4, -1, .3), (0, -1, .6), (-.6, -.6, .8))):
    """both hands on a shaft that starts at A and runs along W"""
    hold(r, 1, A, W, xn, W2, W2, 3.3, pn); hold(r, -1, A, W, xf, W2, W2, 3.3, pf)

def wizstaff(lit=1.0):
    """(0, 0) = the hand, along x"""
    tube('staffw', [(-42, 0, 0), (-20, .7, 0), (0, 0, 0), (18, -.6, 0), (27, 0, 0)], [1.5, 1.8, 1.8, 2, 2.4]); [torus('brass', (x, 0, 0), 2, .9, ry=90) for x in (8, 11, -12, 25)]; cyl('brass', (-44, 0), (-39, 0), 2)
    for s in (-1, 1): tube('staffw', [(27, 0, 0), (31, 5.6 * s, 0), (37, 7.4 * s, 0), (43, 5 * s, 0), (45, 1.8 * s, 0)], [2.3, 2, 1.8, 1.5, .6])
    ball('rune*', (37, 0, 0), 5); ball('white*', (38.4, 1, 3.4), 1.9)
def beaker(c='sflu*', k=1.0):
    """a round flask, (0, 0) = its neck"""
    flesh(c, lambda: (ball(c, (0, -7.4, 0), (4.9, 4.5, 4.9))), vox=.6, smooth=1); ball('white*', (1.4, -6, 4.3), (1, 1.5, .6)); tube('glassw', [(0, -3.2, 0), (0, 2, 0)], 1.8); torus('glassw', (0, 2.2, 0), 1.9, .7, rx=90); cyl('stock', (0, 2, 0), (0, 5, 0), 1.5)
def clipboard():
    plate('board', rrect(8.4, 11, 1.4), 1.0); plate('page', rrect(7, 8.8, .6), .5, z=1.3 - .2).matrix_world
    with at(TR(0, -1, 0)): [box('sline', (-.6 * (q % 2), 6.4 - 2.9 * q, 1.75), (5.2 - .7 * (q % 2), .5, .2), bev=0) for q in range(5)]
    box('sclip', (0, 10.4, 1.2), (3.6, 1.5, 1.1)); torus('sclip', (0, 12, 1), 1.5, .6)
def coil(k=1.0):
    with whole(): [torus('krope', (.5 * q, .6 * q, 1.5 * q), 8 - .25 * q, 1.35, rz=12 * q, ry=5 * q, sx=.86) for q in (-1, 0, 1)]
    tube('krope', [(6, -4, 1), (8.4, -9, 1.5), (6.8, -13, 2)], [1.2, 1.2, 1.4])
def kunai_(k=1.0): ridge('blade', [(4, -1.2), (7, -4.4), (21, 0), (7, 4.4), (4, 1.2)], 1.5, 3); cyl('umask', (-4.5, 0), (4.6, 0), 1.2); [torus('linen', (x, 0), 1.25, .45, ry=90) for x in (-2, 1)]; torus('usil', (-6.8, 0), 2.1, .8)
def shuriken(): ridge('blade', star(4, 5.4, 1.7), 1.2, 2); torus('umask', (0, 0, .6), 1.1, .6)
def rapier_(L=62):
    tube('blade', [(4, 0, 0), (L * .6, 0, 0), (L, 0, 0)], [1.5, 1.25, .5]); cyl('glove2', (-5, 0), (3, 0), 1.2); ball('gold', (-6.4, 0, 0), 2); flesh('gold', lambda: ball('gold', (3.6, 0, 0), (1.6, 4.6, 4.6)), vox=.5, smooth=1); tube('gold', [(4, -4, 0), (0, -5.6, 1), (-5.6, -2, 0)], [1, 1.1, .9]); tube('gold', [(3.6, 0, 0), (4, 7.4, 0)], [1.1, 1.3])
def anchor_(k=1.0):
    """upside down on his back: the arms on top"""
    with whole(): tube('qanch', [(0, -18, 0), (0, 15, 0)], [2, 2.6]); tube('qanch', [(-14.5, 5, 0), (-10, 12.6, 0), (0, 16.4, 0), (10, 12.6, 0), (14.5, 5, 0)], [1.8, 2.7, 3.2, 2.7, 1.8])
    for s in (-1, 1): ridge('qanch', [(s * 7.4, 4.6), (s * 14.6, 12), (s * 19.6, 7.4), (s * 16.4, -3.6)], 2.8, 3.4)
    tube('qanch2', [(-8.4, -12, 0), (8.4, -12, 0)], 1.7); [ball('qanch2', (8.8 * s, -12, 0), 2.2) for s in (-1, 1)]; torus('qanch2', (0, -21.4, 0), 3.4, 1.2); [torus('krope', (0, y, 0), 2.7, 1.0, rx=90) for y in (-4, -1.8, .4)]
def axe_(hot=0):
    """(0, 0) = the hand, along x; the edge looks along +y"""
    tube('dlea', [(-20, 0, 0), (0, .3, 0), (30, 0, 0)], [1.9, 1.8, 2]); [torus('glove2', (x, 0, 0), 1.8, .7, ry=90) for x in (-8, -5, 5, 8)]; cyl('kiron', (-23, 0), (-18, 0), 2.5); cyl('kiron', (20, 0), (28, 0), 3)
    ridge('dax', sm([(20, 2, 1), (16, 9), (11, 14, 1), (17, 19.4), (24, 21.4), (31, 19.6), (37.4, 14, 1), (31.4, 9), (28, 2, 1)]), 2.2, 6); ridge('kiron', [(21, -2), (24, -10), (27, -2)], 2, 3); spike('kiron', (29, 0, 0), (1, 0, 0), 9, 2.4)
    if hot: [spike('flame*', (x, y - 1, 1.6), (.8, .45 - .3 * (q % 2), .2), 13 - q % 3 * 2, 3, bow=(4, -4, 0)) for q, (x, y) in enumerate(((14, 17), (19, 19), (24, 19.6), (29, 18.6), (34, 15.6)))]; [spike('flameh*', (x, y - 1, 2.8), (.8, .5, .2), 7, 1.9) for x, y in ((17, 17), (23, 18.4), (29, 17.6))]
def cross(m, k=1.0, z=0): box(m, (0, 0, z), (.9 * k, 4 * k, .5), bev=.2); box(m, (0, 1.2 * k, z), (2.7 * k, .9 * k, .5), bev=.2)
def holybook(op=0):
    """(0, 0) = its middle, the cover looks along z"""
    if not op:
        box('epage', (.6, 0, 0), (7.2, 9.4, 2.3), bev=.3); [box('ebook', (0, 0, 2.9 * s), (8.4, 10.6, .8), bev=.4) for s in (-1, 1)]; tube('ebook', [(-8.2, -10.4, 0), (-8.2, 10.4, 0)], 3.0); cross('gold', 1.35, 4); [box('gold', (7 * x, 9.2 * y, 3.5), (1.7, 1.7, .7), bev=.3) for x in (-1, 1) for y in (-1, 1)]; box('gold', (8.6, 0, 0), (.7, 2, 3.4), bev=.3)
    else:
        for s in (-1, 1):
            with at(RY(-17 * s)): box('ebook', (8 * s, 0, -1.6), (8.4, 10.6, .7), bev=.4); box('epage*', (7.6 * s, 0, .2), (7.2, 9.4, 1.3), bev=.4); [box('sline', (7.6 * s, 6 - 3 * q, 1.7), (4.8, .45, .2), bev=0) for q in range(5) if s > 0 or q > 2]
        with at(TR(-7.4, 3.4, 0) @ RY(17)): cross('ered', 1.0, 1.9)
def zap(a, b, seed=0, r=1.1, jag=4, n=6):
    a, b = V(*a), V(*b); rnd = random.Random(seed); P = [a.lerp(b, i / n) + V(*(rnd.uniform(-jag, jag) * (0 < i < n) for _ in range(3))) for i in range(n + 1)]
    with whole(): [tube('volt2*', [u, v], [r * (1 - i / n * .6), r * (1 - (i + 1) / n * .6)], n=10) for i, (u, v) in enumerate(zip(P, P[1:]))]

# ------------------------------------------------------------------------------------------------ John
M4 = lambda M: Matrix([(*q, 0) for q in M] + [(0, 0, 0, 1)])
OPEN = dict(stand=30, walk=22, jump=18, hurt=18, win=20, held=16, range=0, jrange=0, combo=0, flip=8, fall=8, dead=8, melee3=8, grab=6, ghit=6, throw=6)      # how far his chest turns to us in a move
SHIFT = {('jump', 'near'): (3, -11, 0), ('throw', 'near'): (-3, -6, 0)}      # a hand that would lie on his face
def joints(J, rig, a, base, name='john'):
    """a skeleton that stands exactly like the older figure did (heropose.py). -> the bones and the values the model asks for"""
    q = dict(base, J=J, two=0, jaw=min(1, J['mouth']), back=max(1, min(13, 5 + .55 * J['lag'])), grip=.55); r = Rig({}, **rig); r.p = q; O = 13 if a == 'combo' and name != 'john' else OPEN.get(a, 13); B_ = rig['torso'] * .5; l = J['lean']
    r.root = TR(*J['at']) @ M4(J['root']); P = TR(J['pel'][0], J['pel'][1] - 1.3, J['pel'][2]); r.pel = P @ RY(-.35 * O) @ M4(J['hips']); T = RY(-O) @ M4(J['chest']); r.T = P @ T @ RZ(.3 * l); r.C = r.T @ TR(0, B_, 0) @ RZ(-.55 * l); r.N = r.C @ TR(0, B_, 0)
    r.H = TR(r.N.translation) @ M4(J['head']) @ TR(0, rig['neck'], 0)
    for sd, L_, A_ in ((1, 'nleg', 'near'), (-1, 'fleg', 'far')):
        h, k, an, t = J[L_]; h, k, an = V(*h), V(*k), V(*an) - V(0, 2, 0); H = r.pel @ V(0, 0, rig['hip'] * sd); z = V(0, 0, (1.2 if (name, a) != ('john', 'combo') else 0) * sd); kn, an = K.ik(H, an + z, *rig['leg'], k - (h + an) / 2 + V(2, 0, .6 * sd)); r.leg[sd] = (H, kn, an, t)
        s, e, w = (V(*v) for v in J[A_]); w += V(*SHIFT.get((a, A_), (0, 0, 0))); S = r.C @ V(0, B_ * .78, rig['sw'] * sd); el, w = K.ik(S, w, *rig['arm'], e - (s + w) / 2 + V(-.5, -.5, .5 * sd)); r.arm[sd] = (S, el, w)
    return r, q
def wield(r, p):
    """where his weapon is. -> (what, its frame, its direction). The hands go to it"""
    J = p['J']; w = J['weapon']
    if not J['seg'] or not w: return None, None, None
    a, b = (V(*v) for v in J['seg']); W = (b - a).normalized(); yy = lambda W: V(-W.y, W.x, 0) if abs(W.z) < .96 else V(0, 1, 0)
    if w == 'xbow':
        A = V(*J['near'][2]) + W * 13 + V(0, 1.5, 0); hold(r, 1, A, W, (-10, -11, -9), W2, W2, 3.0, ((-.3, -1, .5), (-.6, -.8, .6), (0, -1, .9))); hold(r, -1, A, W, (3, 2, 4, 0), W2, W2, 3.0, ((-.2, -1, .3), (0, -1, .6), (-.4, -1, .5))); return w, frame(W, V(0, 1, 0), A) @ RX(-28), W
    if J['two']: A = V(*J['far'][2]) + W * 1.6; hold(r, 1, A, W, (-8, -7, -6), W2, W2, 3.3, ((-.6, -.8, .6), (-.3, -1, .9), (-.9, -.2, .7), (-.2, -.4, 1))); hold(r, -1, A, W, (1, 0, 2), W2, W2, 3.3, ((-.4, -1, .3), (0, -1, .6), (-.6, -.6, .8), (0, -.3, 1))); M = frame(W, yy(W), A)
    else:
        s, e, h = r.arm[-1]; x = (h - s).normalized(); best = None      # the elbow goes where the wrist has to bend least
        for g in (0, 15, -15, 30, -30, 45, -45, 60, -60):
            el, w1 = K.ik(s, h, W2, W2, Matrix.Rotation(math.radians(g), 3, x) @ (e - (s + h) / 2)); c = max(0, abs((w1 - el).normalized().dot(W)) - .6) + .003 * abs(g)
            if best is None or c < best[0]: best = (c, el, w1)
        r.arm[-1] = (s, best[1], best[2]); f0 = (best[2] - best[1]).normalized(); d = f0.dot(W)
        if abs(d) > .95: W = (f0 * math.copysign(.95, d) + (W - f0 * d).normalized() * .312).normalized()
        f = (f0 - W * f0.dot(W)).normalized(); n = W.cross(f) * -1; M = frame(W, yy(W), best[2] + (f * 1.4 + n * .56) * 3.3 * 1.05)
    r.tip['sw'] = (M @ V(61, 0, 0), M @ V(20, 0, 0)); return w, M, W
def longsword(L=62):
    """(0, 0) = the near hand, along x"""
    ridge('blade', [(5, -3.9), (L - 11, -3.3), (L, 0), (L - 11, 3.3), (5, 3.9)], 1.3, 3); ridge('bsteel', [(6, -.7), (L * .62, -.4), (L * .62, .4), (6, .7)], 1.55, .6)
    with whole(): tube('gold', [(5.4, -9, 0), (4.4, -5, 0), (4, 0, 0), (4.4, 5, 0), (5.4, 9, 0)], [1.2, 1.25, 1.9, 1.25, 1.2]); [ball('gold', (5.6, 9.4 * s, 0), 1.7) for s in (-1, 1)]
    cyl('glove2', (-9, 0), (3.4, 0), 1.35); [torus('glove', (x, 0, 0), 1.4, .4, ry=90) for x in (-7.4, -5.6, -3.8)]; lathe_ = ball('gold', (-10.8, 0, 0), (2.0, 2.5, 2.5)); ball('gem', (4, 0, 1.7), 1.1)
def crossbow3(bolt=1):
    """in the plane x, y, its front at +y"""
    flesh('stock', lambda: (tube('stock', [(0, -17, 0), (0, -8, 0), (0, 11, 0)], [2.7, 1.9, 1.8]), box('stock', (0, 2, 0), (1.9, 9, 1.5))), vox=.55, smooth=1); ridge('steel', sm([(-15.5, 1.5, 1), (-11, 7.6), (-5, 11), (0, 12.2), (5, 11), (11, 7.6), (15.5, 1.5, 1), (10, 9.6), (4.6, 13.4), (0, 14.4), (-4.6, 13.4), (-10, 9.6)]), 1.4, 1.5)
    box('gunm', (0, -2, 1.9), (1.4, 2.4, 1), bev=.3); torus('steel', (0, 16.4, 0), 2.5, .7); tube('glove2', [(0, 9.4, 0), (0, 13, 0)], 2.4); tube('fshaft', [(0, -1, 1.9), (0, 15, 1.9)], .6) if bolt else 0
@boss('john', dict(BONES, hip=5.4, sw=11.6, neck=3.0), dict(open=30, lean=1, bend=2, nod=0, turn=17, py=-.8, fn=(-6, 0, 0, 2.5), ff=(9, 0, 0, 2.5), hn=(-2, -26, 9), hf=(19, -15, 7), ef=(-.5, -1, .3), grip=.55, jaw=0, W=(.80, .60, .05)),
      dict(open=16, lean=9, bend=5, nod=-3, turn=20, px=2, py=-4.5, fn=(-14, 1, -16, 3), ff=(16, 0, 0, 3), ga=(22, -2, 5), W=(.80, .60, .02), jaw=.5, back=8, two=1))
def john(r, p, a):
    bk = p.get('back', 5); rnd = random.Random(4); J = p.get('J'); what, Wm, Wd = wield(r, p) if J else (None if p.get('bare') else 'sword', None, None)
    if K.DRY[0]: return
    if p.get('two'): Wd = V(*p['W']).normalized(); A = r.C @ V(*p['ga']); hold(r, 1, A, Wd, (-8, -7, -6), 15, 15, 3.3, ((-.6, -.8, .6), (-.3, -1, .9), (-.9, -.2, .7))); hold(r, -1, A, Wd, (1, 0, 2), 15, 15, 3.3, ((-.4, -1, .3), (0, -1, .6), (-.6, -.6, .8)))
    if what != 'xbow':
        with at(r.C @ TR(-13, 0, 9) @ RY(34) @ RZ(52)): crossbow3()
    else:      # the sword waits at his far hip while he shoots
        with at(Wm @ RZ(-90)): crossbow3(J['loaded'])
        with at(frame(V(-.62, -.76, -.16), V(-.7, .6, 0), r.pel @ V(3, 5, -12.5))): longsword(50)
    if J and J['drop']:
        with at(frame(V(*J['drop'][3:]), V(0, 0, 1), V(*J['drop'][:3]))): longsword()
    for sd in (-1, 1): h, k, an, _ = r.leg[sd]; creased('trs', [h, h.lerp(k, .5) + V(.8, 0, 0), k, k.lerp(an, .5) + V(-1, 0, 0), an], [6.2, 5.8, 4.9, 4.7, 3.8], ((.30, .4), (.46, .5), (.54, .5))); boot3(r, sd)
    # the lower half of the coat: two tails, open in front and behind
    R = legrings(r, 28.5, 5, 10.8, 1, .8); R2 = [(x - t * bk * 2.2 - .8, y, z, rx, rz * .96) for (x, y, z, rx, rz), t in zip(R, (0, .03, .16, .36, .66, 1))]
    with at(r.pel):
        shell('jgreen', R2, [176, 168, 160, 152, 144, 138], [214] * 6, 'jtrim', 'jgreen2', seed=3, folds=9, amp=.07); shell('jgreen', R, [206] * 6, [344, 343, 341, 338, 335, 332], 'jtrim', 'jgreen2', seed=5, folds=9, amp=.06)
        shell('jgreen', R, [16, 17, 19, 22, 25, 28], [172, 166, 158, 150, 143, 138], 'jtrim', 'jgreen2', seed=2, folds=9, amp=.075, sharp=.7)
    # shirt, waistcoat, the upper half of the coat with its lapels
    t = bulk('jvest', r, 10.2, 6.9, 12.5, 0, .92, .6); paint(t, 'linen', lambda x, y, z: (y > 3.4 + .9 * np.abs(z)) & (x > 1), r.C); paint(t, 'sk', lambda x, y, z: (y > 7.4 + 1.5 * np.abs(z)) & (x > 1), r.C)
    with at(r.C):
        [ball('brass', (7.7 - .12 * abs(y), y, .2), .8) for y in (1, -2.6, -6.2)]; rg = [(-.4, 13, 0, 5.8, 8), (-.2, 10.4, 0, 7.6, 11.6), (.2, 5, 0, 9.0, 12.6), (.2, -2, 0, 8.8, 11.6), (0, -9, 0, 8.4, 10.9), (0, -13.4, 0, 8.6, 11.2)]
        shell('jgreen', rg, [52, 44, 33, 25, 20, 18], [308, 316, 327, 335, 340, 342], 'jtrim', 'jgreen2', folds=4, amp=.02, hem=0)
        for s in (1, -1):      # lapels
            q = [(x, y, z, rx + 1.0, rz + 1.0) for x, y, z, rx, rz in rg[:5]]; LA = [(50, 74), (42, 74), (31, 62), (24, 42), (19, 23)]; shell('jgreen2', q, [s * u if s > 0 else -v for u, v in LA], [s * v if s > 0 else -u for u, v in LA], 'jtrim', None, tw=.9, hem=.5, folds=1, amp=0, th=.8, n=40)
        shell('jgreen', [(-1.8, 20.5, 0, 9.6, 12.6), (-1.2, 16.6, 0, 7.6, 10.2), (-.5, 12.4, 0, 6.2, 8.6)], [70, 62, 52], [290, 298, 308], 'jtrim', 'jgreen2', folds=1, amp=0, hem=0)      # the collar stands up
        tube('glove2', [(-5, 11, 9), (3, 10.4, 8.4), (8.6, 4, 3.4), (9.6, -2, -2), (8.8, -9, -7.4)], 1.15); box('brass', (9.9, .6, .6), (.6, 1.6, 1.5), rx=-38, bev=.3)
    with at(r.pel):
        shell('glove2', [(0, 7.4, 0, 8.9, 11.3), (0, 3.6, 0, 9.3, 11.8)], 0, 360, None, None, folds=1, amp=0, th=1.3); box('brass', (9.9, 5.5, 0), (.8, 2.3, 2.4), bev=.4); box('glove2', (10.4, 5.5, 0), (.5, 1.1, 1.2), bev=.2)
        for x, z, k in ((5.4, 10.6, 1), (-1.4, 12.2, .9)):
            with at(TR(x, 1.2, z) @ RY(-62 if x > 0 else -84) @ sc(k)): flesh('jpad', lambda: box('jpad', (0, 0, 0), (1.7, 3.3, 2.7), bev=.9), vox=.5, smooth=2); box('glove2', (1.3, 1.5, 0), (.9, 1.7, 2.9), bev=.5); ball('brass', (2.3, .4, 0), .8)
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; creased('jgreen', [s, s.lerp(e, .5), e, e.lerp(w, .34), e.lerp(w, .56)], [5.9, 5.3, 4.8, 4.9, 4.9], ((.34, .4), (.52, .6), (.62, .6), (.72, .4))); tube('jgreen2', [e.lerp(w, .36), e.lerp(w, .56)], [5.4, 6.2], n=28, round_=False); tube('jtrim', [e.lerp(w, .49), e.lerp(w, .575)], 6.35, n=28, round_=False)
        tube('jpad', [e.lerp(w, .5), e.lerp(w, 1)], [4.6, 3.9], n=28); strapped('glove2', e.lerp(w, .78), e.lerp(w, .82), 4.5, h=.7)
        if p.get('two') or J and what and (what == 'xbow' or J['two'] or sd < 0): grab(r, sd, 'glove', Wd, '', 1, 1.05)
        elif sd < 0 and what and not J:
            G = grab(r, sd, 'glove', p['W'], 'john ' + a, k=1.05)
            with at(G): longsword()
        else: hand(r, sd, 'glove', k=1.08)
    if p.get('two'):
        with at(frame(Wd, V(0, 1, 0), A)): longsword()
    if J and what == 'sword':
        with at(Wm): longsword()
    for sd, k in ((1, 'cn'), (-1, 'cf')): s, e, w = r.arm[sd]; r.mark[k] = w + (w - e).normalized() * 5
    with at(r.C @ TR(-.5, 9.6, 11.8) @ RX(-16)):      # three plates of hard leather on his shoulder
        for q in range(3):
            o = flesh('jshld', lambda: ball('jshld', (0, .6 - 3.1 * q, 1.4 + 1.1 * q), (7.2 - .5 * q, 4.4, 5.6 - .5 * q)), vox=.5, smooth=1); paint(o, 'glove2', lambda x, y, z, q=q: y < -1.7 - 3.1 * q)
            [ball('brass', (x, .3 - 3.1 * q, 5.6 + .7 * q), .7) for x in (-3.6, 3.2)]
    M = r.H @ TR(1.4, 14.4, 0); j = p['jaw']
    flesh('skd', lambda: tube('skd', [r.N @ V(-.5, -4, 0), M @ V(-1, -8, 0)], [5.4, 5.0]), vox=.7)
    with at(M):
        h = head3(r, M, j=j, beard='jhair', shut=bool(J and J['shut']))
        LOCK[0] = True      # the beard is one with the face
        for y_ in range(-84, 85, 14): b = V(3 + 8.4 * cos(y_), -11.6 - 2.4 * cos(y_) - 1.5 * j, 9.6 * sin(y_)); lock('jhair', [b + V(-.6, 3, 0), b + V(.5, 0, .5 * sin(y_)), b + V(.3, -2.6 - 1.4 * cos(y_), -.6 * sin(y_))], 2.5, 1.1, root=.7)
        for s in (-1, 1): lock('jhair', [(14.2, -6.9, .3 * s), (13.6, -7.8, 2.8 * s), (11.3, -10, 5.4 * s), (9.4, -12.4, 6.4 * s)], 1.5, 1.0, root=.7)
        LOCK[0] = False
        # hair: a dark mass underneath, long locks from the parting over it
        flesh('jhair2', lambda: (ball('jhair2', (-2.6, 4.6, 0), (14.0, 13.4, 14.5)), ball('jhair2', (-7.4, -8, 0), (7.4, 13.5, 12.4))), vox=.7, smooth=2)
        top = lambda x: 3.4 + 14.9 * math.sqrt(max(.02, 1 - ((x + .8) / 15.4) ** 2)) + .6; E_ = lambda az, el, k, s: V(-.8 + 15.4 * k * cos(el) * cos(az), 3.4 + 14.8 * k * sin(el), 14.9 * k * cos(el) * sin(az) * s)
        bl = -.4 * (bk - 3)      # the wind of his own movement
        for s in (-1, 1):
            for layer, AZ, w, kk in ((0, (72, 96, 120, 146, 170), 4.4, 1.0), (1, (44, 60, 82, 106, 132, 158, 176), 3.5, 1.055)):
                for i, az in reversed(list(enumerate(AZ))):
                    q = min(1, max(0, (az - 40) / 136)); x0 = 10 - 18 * q + 2 * layer; k = kk + .035 * (i % 2); ae = max(az, 64); L = 20.5 + 3.5 * rnd.random() - 2 * (i == 0) - 1.5 * layer; g = E_(ae, 0, k, s); wv = rnd.uniform(1.0, 2.0) * (-1) ** i; tw = rnd.uniform(-1, 1)
                    lock('jhair', [(x0, top(x0) + .5 * layer, 2.2 + 1.0 * s), E_(az - 4, 54, k, s), E_(az + (ae - az) * .6 + 3 * tw, 24, k * 1.01, s), (g.x + .4 * wv, -3, g.z * 1.02), (g.x * .95 - .8 - wv + bl * .3, -11, g.z * 1.0 + .6 * tw), (g.x * .92 - 1.0 + wv * .8 + bl * .7, -17, g.z * .95), (g.x * .92 - 2.0 - wv * .5 + bl, -L, (g.z * .92 + 1.4 * s))], w, 2.5, c=(-2, 3, 0), grooves=2, full=.25, tip=.04)
            # the front locks frame his face: over the temple, past the cheek
            lock('jhair', [(11.0, top(11) - .2, 2.2 + .8 * s), E_(20, 50, 1.05, s), E_(38, 27, 1.05, s), E_(54, 6, 1.07, s), (7.2 + .2 * bl, -7, 13.4 * s), (7.0 + .5 * bl, -12.5, 14.4 * s), (5.6 + bl, -17, 13.4 * s)], 2.9, 1.9, c=(-2, 3, 0), grooves=2, tip=.04)
        lock('jhair', [(12.0, top(12) - .4, 2.6), (14.2, 11.4, 4.8), (14.3, 7.6, 7.4), (12.6, 3.6, 9.6)], 1.25, .9, c=(-2, 3, 0))      # one that has come loose

# ------------------------------------------------------------------------------------------------ what the others share, made after John
STAND = dict(open=30, lean=1, bend=2, nod=0, turn=17, py=-.8, fn=(-6, 0, 0, 2.5), ff=(9, 0, 0, 2.5), hn=(-2, -26, 9), hf=(19, -15, 7), ef=(-.5, -1, .3), grip=.5, jaw=0, back=5)
MEN = dict(BONES, hip=5.4, sw=11.6, neck=3.0); LADY = dict(MEN, hip=4.9, sw=10.2); BIG = dict(MEN, hip=6.2, sw=14.6, torso=26)
TOP = lambda x: 3.4 + 14.9 * math.sqrt(max(.02, 1 - ((x + .8) / 15.4) ** 2)) + .6
EL = lambda az, el, k=1.03, s=1: V(-.8 + 15.4 * k * cos(el) * cos(az), 3.4 + 14.8 * k * sin(el), 14.9 * k * cos(el) * sin(az) * s)
COMB = lambda th, ph, k=1.03: V(-.8 + 15.4 * k * cos(th), 3.4 + 14.8 * k * sin(th) * cos(ph), 14.9 * k * sin(th) * sin(ph))      # lines that run from the forehead over the head to the back of it
def legs3(r, m='trs', boot='fboot', sole='boot2', shaft=12, k=1.0, **q):
    for sd in (-1, 1): h, kn, an, _ = r.leg[sd]; creased(m, [h, h.lerp(kn, .5) + V(.8, 0, 0), kn, kn.lerp(an, .5) + V(-1, 0, 0), an], [6.2 * k, 5.8 * k, 4.9 * k, 4.5, 3.6], ((.30, .4), (.46, .5), (.54, .5))); boot3(r, sd, boot, sole, shaft, **q)
def coatlow(r, m, dk, tr, bk, L=28.5, w=1.0, O=(16, 17, 19, 22, 25, 28), lin=None, amp=.07):
    R = legrings(r, L, 5, 10.8 * w, 1, .8); O = (24, 34, 46, 54, 58, 60) if r.raised else O; R2 = [(x - t * bk * 2.2 - .8, y, z, rx, rz * .96) for (x, y, z, rx, rz), t in zip(R, (0, .03, .16, .36, .66, 1))]; lin = lin or dk
    with at(r.pel): shell(m, R2, [176, 168, 160, 152, 144, 138], [214] * 6, tr, lin, seed=3, folds=9, amp=amp); shell(m, R, [206] * 6, [360 - o for o in O], tr, lin, seed=5, folds=9, amp=amp); shell(m, R, list(O), [172, 166, 158, 150, 143, 138], tr, lin, seed=2, folds=9, amp=amp, sharp=.7)
def coatup(r, m, dk, tr, w=1.0, A=(52, 44, 33, 25, 20, 18), lap=True, collar=1, lin=None, low=-13.4, lapm=None):
    rg = [(-.4, 13, 0, 5.8, 8 * w), (-.2, 10.4, 0, 7.6, 11.6 * w), (.2, 5, 0, 9.0, 12.6 * w), (.2, -2, 0, 8.8, 11.6 * w), (0, -9, 0, 8.4, 10.9 * w), (0, low, 0, 8.6, 11.2 * w)]; lin = lin or dk
    with at(r.C):
        shell(m, rg, list(A), [360 - q for q in A], tr, lin, folds=4, amp=.02, hem=0 if low > -14 else 1.5)
        if lap:
            for s in (1, -1): q = [(x, y, z, rx + 1.0, rz + 1.0) for x, y, z, rx, rz in rg[:5]]; LA = [(A[0] - 2, 74), (A[1] - 2, 74), (A[2] - 2, 62), (A[3] - 1, 42), (A[4] - 1, A[4] + 3)]; shell(lapm or dk, q, [s * u if s > 0 else -v for u, v in LA], [s * v if s > 0 else -u for u, v in LA], tr, None, tw=.9, hem=.5, folds=1, amp=0, th=.8, n=40)
        if collar: c = collar; shell(m, [(-1.2 - .6 * c, 16.5 + 4 * c, 0, 7.6 + 2 * c, (9.8 + 2.8 * c) * w), (-1.2, 16.6, 0, 7.6, 10.2 * w), (-.5, 12.4, 0, 6.2, 8.6 * w)], [70, 62, 52], [290, 298, 308], tr, lin, folds=1, amp=0, hem=0)
def coatarm(r, sd, m, dk, tr, brac='jpad', strap='glove2', k=1.0, buckle='brass'):
    s, e, w = r.arm[sd]; creased(m, [s, s.lerp(e, .5), e, e.lerp(w, .34), e.lerp(w, .56)], [5.9 * k, 5.3 * k, 4.8 * k, 4.9 * k, 4.9 * k], ((.34, .4), (.52, .6), (.62, .6), (.72, .4))); tube(dk, [e.lerp(w, .36), e.lerp(w, .56)], [5.4 * k, 6.2 * k], n=28, round_=False); tube(tr, [e.lerp(w, .49), e.lerp(w, .575)], 6.35 * k, n=28, round_=False)
    if brac: tube(brac, [e.lerp(w, .5), e.lerp(w, 1)], [4.6 * k, 3.9 * k], n=28)
    if strap: strapped(strap, e.lerp(w, .78), e.lerp(w, .82), 4.5 * k, buckle, h=.7)
def belt3(r, m='glove2', buckle='brass', w=1.0, y=5.0, h=2.4):
    with at(r.pel):
        shell(m, [(0, y + h, 0, 8.9, 11.3 * w), (0, y - h, 0, 9.3, 11.8 * w)], 0, 360, None, None, folds=1, amp=0, th=1.3)
        if buckle: box(buckle, (9.9, y, 0), (.8, 2.3, 2.4), bev=.4); box(m, (10.4, y, 0), (.5, 1.1, 1.2), bev=.2)
def pouch(r, x, z, a, k=1.0, m='jpad', y=1.2):
    with at(r.pel @ TR(x, y, z) @ RY(a) @ sc(k)): flesh(m, lambda: box(m, (0, 0, 0), (1.7, 3.3, 2.7), bev=.9), vox=.5, smooth=2); box('glove2', (1.3, 1.5, 0), (.9, 1.7, 2.9), bev=.5); ball('brass', (2.3, .4, 0), .8)
def headat(r, sk2='skd', nk=5.2):
    M = r.H @ TR(1.4, 14.4, 0); flesh(sk2, lambda: tube(sk2, [r.N @ V(-.5, -4, 0), M @ V(-1, -8, 0)], [nk * 1.04, nk * .96]), vox=.7); return M
def fullbeard(m, j=0, L=0, w=1.0, tache=1.5, step=14, curl=0):
    """one with the face (call it right after head3)"""
    LOCK[0] = True
    for y_ in range(-84, 85, step): b = V(3 + 8.4 * cos(y_), -11.6 - 2.4 * cos(y_) - 1.5 * j, 9.6 * sin(y_)); l = 2.6 + 1.4 * cos(y_) + L * max(0, cos(y_)) ** 2; lock(m, [b + V(-.6, 3, 0), b + V(.5 + .06 * L, 0, .5 * sin(y_)), b + V(.3 + curl, -l * .55, -.6 * sin(y_)), b + V(-.2 + curl, -l, -(.6 + .35 * L) * sin(y_))] if L else [b + V(-.6, 3, 0), b + V(.5, 0, .5 * sin(y_)), b + V(.3, -l, -.6 * sin(y_))], 2.5 * w, 1.1 + .05 * L, root=.7)
    for s in (-1, 1): lock(m, [(14.2, -6.9, .3 * s), (13.8, -7.8, 2.8 * s), (11.5, -10, 5.4 * s), (9.6, -12.4, 6.4 * s)], tache, .7 * tache, root=.7)
    LOCK[0] = False
def scalp(m, back=True, k=1.0): flesh(m, lambda: (ball(m, (-2.6, 4.6, 0), (14.0 * k, 13.4, 14.5 * k)), ball(m, (-7.4, -5, 0), (7.4, 9, 11.4)) if back else None), vox=.7, smooth=2)
def mop(m, low, step=20, w=3.7, seed=1, sweep=0, layers=((0, 0, 1.0), (.5, 8, 1.05)), crown=(-5, 0), start=75, skip=None, v=3, hat=False, t=2.2, point=False):
    """short hair that falls from the crown to all sides; low(az) = how far down the tips go (degrees; on the forehead not below 12)"""
    rnd = random.Random(seed)
    for off, up, k in layers:
        for i in range(int(360 / step)):
            az = -180 + (i + off) * step
            if skip and skip(az): continue
            e = low(az) + up + rnd.uniform(-v, v); kk = k + .03 * (i % 2); c = V(crown[0], TOP(crown[0]) + 1.2 * off, crown[1]); lock(m, ([EL(az, 56, .8), EL(az, 42, .87)] if hat else [c, EL(az - .5 * sweep, 58, kk)]) + [EL(az, 28 + .2 * e if hat else 32 + .2 * e, kk - .05 if hat else kk + .01), EL(az + .6 * sweep, e + .35 * (32 - e), kk + .02), EL(az + sweep, e, kk + .01)], w, t, c=(-2, 3, 0), grooves=2, full=.3, tip=.04, point=point)
def slick(m, th0=42, phs=range(-84, 85, 14), w=3.0, k=1.04, end=188, nape=None, seed=1):
    """combed back from the forehead"""
    rnd = random.Random(seed)
    for i, ph in enumerate(phs): kk = k + .025 * (i % 2); P = [COMB(t, ph, kk) for t in (th0 + 3 * (i % 2), 72, 104, 136, 164)] + ([COMB(end, ph, kk * .98)] if nape is None else [V(-13.6, 1, 6.5 * sin(ph)), V(-12.4 + rnd.uniform(-1, 1), nape + rnd.uniform(-1.5, 1.5), 9 * sin(ph))]); lock(m, P, w, 2.0, c=(-2, 3, 0), grooves=2, full=.15, root=.7, tip=.1)
def fan(a, d, l):
    """a place round the head as the camera sees it: a = degrees from straight up (+ = to the right, where he looks), d = degrees towards us, l = how far out"""
    R_, U_, C_ = V(.788, 0, -.616), V(0, 1, 0), V(.616, 0, .788); return V(-.8, 3.4, 0) + (R_ * sin(a) * cos(d) + U_ * cos(a) * cos(d) + C_ * sin(d)) * 15.2 * l
def spikes(m, L, w=6, t=3.6):
    """wild hair: (from where, towards us, to where, how far out)"""
    for a, d, b, l in L: e = fan(b, d * .8, l); p = fan(a, d, 1.02); q = fan(a, d, .80); flesh(m, lambda: spike(m, tuple(q), tuple(e - q), (e - q).length * 1.06, w), vox=.5, smooth=1)
def sides(m, az=(70, 88), low=-6, w=2.4):
    for s in (-1, 1): [lock(m, [EL(a, 30, 1.03, s), EL(a, 8, 1.04, s), V(EL(a, 0, 1.0, s).x, low, 13.6 * s)], w, 1.3, c=(-2, 3, 0)) for a in az]
def curtain(m, L=20.5, bl=0, seed=4, frame_=True, w=1.0, wave=1.0):
    """long hair with a parting, as John's"""
    rnd = random.Random(seed)
    for s in (-1, 1):
        for layer, AZ, w_, kk in ((0, (72, 96, 120, 146, 170), 4.4, 1.0), (1, (44, 60, 82, 106, 132, 158, 176), 3.5, 1.055)):
            for i, az in reversed(list(enumerate(AZ))):
                q = min(1, max(0, (az - 40) / 136)); x0 = 10 - 18 * q + 2 * layer; k = kk + .035 * (i % 2); ae = max(az, 64); l = L + 3.5 * rnd.random() - 2 * (i == 0) - 1.5 * layer; g = EL(ae, 0, k, s); wv = wave * rnd.uniform(1.0, 2.0) * (-1) ** i
                lock(m, [(x0, TOP(x0) + .5 * layer, .6 * s), EL(az - 4, 54, k, s), EL(az + (ae - az) * .6, 24, k * 1.01, s), (g.x + .4 * wv, -3, g.z * 1.02), (g.x * .95 - .8 - wv + bl * .3, -11, g.z), (g.x * .92 - 1 + wv * .8 + bl * .7, -11 - (l - 11) * .6, g.z * .95), (g.x * .92 - 2 - wv * .5 + bl, -l, g.z * .92 + 1.4 * s)], w_ * w, 2.5, c=(-2, 3, 0), grooves=2, full=.25, tip=.04)
def muscle(m, dk, r, sw, d, vox=.65, cut=1.0):
    """a strong bare upper body with its muscles"""
    def f():
        with at(r.pel): ball(m, (0, 1, 0), (d * .88, d * .8, sw * .66))
        with at(r.T): ball(m, (0, 7.5, 0), (d * .84, 9.5, sw * .70)); [ball(m, (d * .58, y, 2.5 * z), (2.4, 2.0, 2.3)) for y in (4.4, 8.2, 11.8) for z in (-1, 1)]
        with at(r.C):
            ball(m, (-.4, 3.4, 0), (d * .95, 9.6, sw * .82)); tube(m, [(-2, 8.6, -sw * .9), (-2.4, 12.6, 0), (-2, 8.6, sw * .9)], [sw * .25, sw * .32, sw * .25])
            for z in (-1, 1): ball(m, (d * .54, 4.8, z * sw * .41), (d * .56, 4.5, sw * .43), rx=-10 * z); ball(m, (-1.4, .6, z * sw * .68), (d * .72, 8.4, sw * .29))
    o = flesh(m, f, vox=vox, smooth=2)
    if cut > 1: paint(o, dk, lambda x, y, z: (x > 1) & (np.abs(z) < sw * .36) & ((np.abs(y - 6.4) < .5) | (np.abs(y - 10.2) < .5) | (np.abs(y - 2.4) < .5)), r.T); paint(o, dk, lambda x, y, z: (x > 1) & (np.abs(np.abs(z) - sw * .37) < .55) & (y < 12.5) & (y > 1), r.T); paint(o, dk, lambda x, y, z: (np.abs(z) > sw * .48) & (x > -3) & (np.abs(np.mod(y + .5 * np.abs(z), 3.6) - 1.8) < .5) & (y > 5) & (y < 13), r.T)
    return paint(o, dk, lambda x, y, z: ((np.abs(z) < .45 * cut) & (y < 7) & (y > -13) | (np.abs(y - .6 - .035 * np.abs(z) ** 2) < .55 * cut) & (np.abs(z) < sw * .74) & (np.abs(z) > .8)) & (x > 2), r.C)
def strongarm(m, r, sd, k=1.0):
    s, e, w = r.arm[sd]; o = (e - s.lerp(w, .5)).normalized(); return flesh(m, lambda: (ball(m, s + V(0, .4, .6 * sd), (5.9 * k, 6.2 * k, 5.6 * k)), tube(m, [s, s.lerp(e, .5), e, e.lerp(w, .32), w], [5.0 * k, 4.9 * k, 3.9 * k, 4.8 * k, 2.9 * k]), ball(m, s.lerp(e, .55) - o * 1.5 * k, 4.5 * k), ball(m, s.lerp(e, .5) + o * 1.3 * k, 4.3 * k)), vox=.6, smooth=2)
def two(r, p, xn, xf):
    W = V(*p['W']).normalized(); A = r.C @ V(*p['ga']); both(r, A, W, xn, xf); return W, frame(W, V(0, 1, 0), A)
def scarf3(r, m, y=11.4, R=6.6, tails=()):
    with at(r.C):
        flesh(m, lambda: [torus(m, (-.2, y + 1.6 * q, 0), R - .6 * q, 2.0, rx=84 + 5 * q, ry=6 * q, sx=1.0) for q in (0, 1)], vox=.55, smooth=1)
        for T in tails: lock(m, T, 2.7, 1.1, c=(0, 0, 0), root=.7, tip=.75, grooves=2)

# ------------------------------------------------------------------------------------------------ the moves of the others: what they hold
class Kept:
    """what is built in here keeps its shape where it dips through the floor (floor_)"""
    def __enter__(self): self.o = set(bpy.context.scene.collection.objects)
    def __exit__(self, *_):
        for o in bpy.context.scene.collection.objects:
            if o not in self.o: o['keep'] = 1
# weapon: how far its middle lies before the far hand when both hold it, where the hands may go (near, far), and the two points on it that draw the blur
WEP = dict(rifle=(-1.5, (0, -2, 2), (15, 13, 17, 11, 9), (48.5, 2.9), (20, 2.9)), club=(-4, (-5, -7, -3), (4, 6, 2), (48.5, 2.9), (20, 2.9)), wizstaff=(0, (-8, -7, -9), (1, 0, 2), (44, 0), (22, 0)), mysticsword=(0, (-8, -7, -6), (1, 0, 2), (62, 0), (22, 0)), hoe=(10, (-25, -23, -27, -21), (-10, -8, -12), (40, -7), (24, -5)), axe=(0, (-12, -10, -8), (2, 4, 6, 0), (40, -18), (23, -10)),
           kunai=(0, (), (), (25, 0), (8, 0)), rapier=(0, (), (), (62, 0), (26, 0)), clipboard=(0, (), (), (26, 0), (8, 0)), book=(0, (), (), (22, 0), (6, 0)), pipe=(0, (), (), (20, 0), (8, 0)))
class Carry:
    """a move: what he holds, its frame M, its direction W, two = both hands on it. Without a move (the two first poses) what = None"""
    J = None; X = {}; what = M = W = None; tw = False; shut = False
def carry(r, p):
    c = Carry(); J = c.J = p.get('J')
    if not J: return c
    c.X = J['x']; c.shut = bool(J['shut']); w = J['weapon']; rec = next((q for q in J['weap'] if q[0] == w), None)
    if not w or not rec: return c
    c.what, c.tw = w, bool(J['two']); W = V(*rec[2]).normalized(); gun = w == 'rifle' and r.row in ('range', 'jrange', 'walkfire', 'stand', 'walk', 'jump', 'hurt', 'fall', 'flip', 'djump'); off, xn, xf, t1, t0 = WEP['club' if w == 'rifle' and not gun else w]; yy = V(-W.y, W.x, 0) if abs(W.z) < .96 else V(0, 1, 0)
    if c.tw:
        h = V(*J['far'][2]); A = h + (h - V(*J['far'][1])).normalized() * 3.2 + W * off
        if w == 'rifle' and r.row in ('walk', 'jump'): W = V(*p['W']).normalized(); yy = V(0, 1, 0); A = r.C @ V(*p['ga'])      # at her hip, as when she stands
        if w == 'axe' and not K.DRY[0]:      # the broad blade never before his face: the axe swings round him until the face is free
            S0 = STACK[-1].to_3x3(); W0 = W.copy(); fc = S0 @ (r.H @ V(7, 13, 0)); up = -1 if c.X.get('edge', 1) < 0 or r.row == 'melee2' else 1
            for g in sorted(range(-96, 97, 6), key=lambda q: q if q >= 0 else 3.1 * -q):
                W = (S0.inverted() @ RZ(g).to_3x3() @ S0 @ W0).normalized(); B = A.copy()
                for _ in range(6):
                    for sd, x_ in ((1, xn[0]), (-1, xf[0])):
                        q = B + W * x_ - r.arm[sd][0]; l = q.length
                        if l > 28: B = B - q * (1 - 28 / l)
                F_ = frame(W, V(-W.y, W.x, 0), B); b_ = [S0 @ (F_ @ V(u * 1.12, -v * 1.12 * up, 0)) for u, v in ((13, 10), (18, 19), (25, 21), (36, 15), (25, 11), (27, 3), (24, -6), (24, -10))]
                if all(math.hypot(q.x - fc.x, q.y - fc.y) > 12.5 for q in b_): break
            else: W = W0
            yy = V(-W.y, W.x, 0)
        for _ in range(10):      # no farther away than both arms reach
            for sd, x_ in ((1, xn[0]), (-1, xf[0])):
                q = A + W * x_ - r.arm[sd][0]; l = q.length
                if l > 28: A = A - q * (1 - 28 / l)
        hold(r, 1, A, W, xn, W2, W2, 3.3, ((-.6, -.8, .6), (-.3, -1, .9), (-.9, -.2, .7), (-.2, -.4, 1))); hold(r, -1, A, W, xf, W2, W2, 3.3, ((-.4, -1, .3), (0, -1, .6), (-.6, -.6, .8), (0, -.3, 1))); c.M = frame(W, yy, A)
    else:
        s, e, h = r.arm[-1]; x = (h - s).normalized(); best = None
        for g in (0, 15, -15, 30, -30, 45, -45, 60, -60):
            el, w1 = K.ik(s, h, W2, W2, Matrix.Rotation(math.radians(g), 3, x) @ (e - (s + h) / 2)); q = max(0, abs((w1 - el).normalized().dot(W)) - .6) + .003 * abs(g)
            if best is None or q < best[0]: best = (q, el, w1)
        r.arm[-1] = (s, best[1], best[2]); f0 = (best[2] - best[1]).normalized(); d = f0.dot(W)
        if abs(d) > .95: W = (f0 * math.copysign(.95, d) + (W - f0 * d).normalized() * .312).normalized()
        f = (f0 - W * f0.dot(W)).normalized(); n = W.cross(f) * -1; c.M = frame(W, V(-W.y, W.x, 0) if abs(W.z) < .96 else V(0, 1, 0), best[2] + (f * 1.4 + n * .56) * 3.3 * 1.05)
        if w == 'hoe' and r.row in ('melee4', 'jmelee', 'djatk', 'dashatk', 'getup', 'win'): c.M = c.M @ TR(10, 0, 0)      # he holds it lower down and reaches farther
    if c.X.get('edge', 1) < 0 and w != 'clipboard' or r.row == 'melee2' and w == 'axe': c.M = c.M @ RX(180)      # the edge looks up
    c.W = W; r.tip['sw'] = (c.M @ V(*t1, 0), c.M @ V(*t0, 0)); return c
def grasp_(r, p, c, sd, m, k=1.0, grip=None, **kw):
    """his hand in a move: round the weapon, round what he has grabbed, or free"""
    if c.tw or c.what and sd < 0: return grab(r, sd, m, c.W, '', 1, k)
    g = c.X.get('gn' if sd > 0 else 'gf'); return hand(r, sd, m, (.15 if c.X.get('pray') else .2 + .7 * g if g is not None else grip), k=k, **kw)
def others(c, **fn):
    """what lies on the ground, hangs on the back or sits in the other hand: name=(function, a turn of its own)"""
    for q in c.J['weap'] if c.J else ():
        if q[0] in fn and not (q[0] == c.what):
            f, M = fn[q[0]]; W = V(*q[2])
            with at(frame(W, V(-W.y, W.x, 0) if c.J['x']['dropped'] != q[0] and abs(W.z) < .9 else V(0, 0, 1), V(*q[1])) @ M), Kept(): f()
def blaze3(c, R, d=V(0, 1, 0), seed=0, n=9, core=True):
    """a fire: tongues round a bright heart"""
    rnd = random.Random(seed); d = d.normalized()
    with whole():
        for q in range(n): u = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)).normalized(); o = c + u * R * .55; spike('flame*', o, (u * .5 + d).normalized(), R * rnd.uniform(1.1, 1.9), R * .42); spike('flameh*', o + V(0, 0, .8), (u * .4 + d).normalized(), R * rnd.uniform(.7, 1.1), R * .28)
        if core: ball('flame*', c, R * .8); ball('flameh*', c + V(.1, .1, .5) * R, R * .55); ball('white*', c + V(.15, .15, .8) * R, R * .28)
def grenade(): flesh('nade', lambda: ball('nade', (1, 0, 0), (4.4, 3.6, 3.6)), vox=.5, smooth=1); cyl('gunm', (4.4, 0), (7, 0), 1.5); tube('steel', [(6.6, 0, 0), (6.4, 2.6, .6), (2, 4.4, 1)], .7)
def mystic():
    """Jones' sword of light, along x"""
    ridge('rune*', [(6, -3.0), (52, -2.8), (62, 0), (52, 2.8), (6, 3.0)], 1.3, 2.6); ridge('white*', [(8, -.8), (50, -.6), (56, 0), (50, .6), (8, .8)], 1.75, .6); tube('brass', [(6, -7.4, 0), (4.4, -4, 0), (4, 0, 0), (4.4, 4, 0), (6, 7.4, 0)], [1.1, 1.4, 1.9, 1.4, 1.1]); cyl('staffw', (-8, 0), (3.4, 0), 1.35); ball('brass', (-9, 0, 0), 2); ball('rune*', (4, 0, 1.7), 1.2)
def spellbook(op=1):
    if op < .3: box('page', (.4, 0, 0), (6.6, 8.6, 1.6), bev=.3); [box('jop', (0, 0, 2.1 * s), (7.4, 9.4, .7), bev=.4) for s in (-1, 1)]; box('rune*', (0, 0, 3), (2, 2, .3), rz=45, bev=.1); return
    for s in (-1, 1):
        with at(RY(-(90 - 62 * min(1, op)) * .6 * s)): box('jop', (7.4 * s, 0, -1.4), (7.6, 9.4, .6), bev=.4); box('page', (7 * s, 0, .1), (6.6, 8.6, 1.1), bev=.4); [box('sline', (7 * s, 5.6 - 2.8 * q, 1.4), (4.6, .45, .2), bev=0) for q in range(5)]
def flute3(): cyl('staffw', (-7, 0), (30, 0), 1.35); [torus('brass', (x, 0, 0), 1.5, .5, ry=90) for x in (-6, 0, 28)]; [ball('black', (x, 1.1, .4), .6) for x in (8, 12, 16, 20, 24)]
def toolbox(op):
    with Kept():
        for s in (-1, 1): box('board', (0, 7.4, 9.4 * s), (14, 7.4, 1), bev=.3); box('board', (13.4 * s, 7.4, 0), (1, 7.4, 9.4), bev=.3); [box('sclip', (13.6 * s, 7.4, 9.6 * z), (1.5, 7.8, 1.5), bev=.3) for z in (-1, 1)]
        [box('staffw', (0, 5 + 5 * q, 10.5), (12, .35, .2), bev=0) for q in (0, 1)]; box('black2', (0, 9, 0), (13, 4, 9), bev=0)
        with at(TR(0, 15, -9.6) @ RX(-105 * op)): box('board', (0, .6, 9.6), (14.4, 1, 10.4), bev=.3)
        if op > .1:
            for x, z, h, m in ((-9, 0, 20, 'srub*'), (-4, 5, 21, 'glassw'), (1, -2, 19, 'stie'), (6, 4, 20.5, 'sflu*'), (10, 0, 18.5, 'sclip')): cyl(m, (x, 10, z), (x + .6, h, z), 1.9); ball('linen', (x + .7, h, z), (1.7, 1, 1.7))
def horse3(r, J):
    """his horse. It stands on the ground by itself, so it is not turned with him"""
    u, mode = J['x']['horse']; a = 2 * math.pi * u; sn = math.sin(a); bob, pit, nk = .6 * sn, 0, 2 * math.sin(a - .6); rs = {(1, 1): 21, (1, -1): 24, (-1, 1): -25, (-1, -1): -21}; HO = (1, 1)
    if mode == 'run': bob, pit, nk = 3 * math.sin(a - .5), 5 * math.sin(a + .7), -10 + 8 * math.sin(a + 1.6)
    if mode == 'jump': k = int(u); bob, pit, nk = 3, (14, 0, -12)[k], (-4, -8, 6)[k]
    if mode == 'rear': bob, pit, nk = 6 * u, 24 * u, 8 * u
    B = TR(-3, 35 + bob, 0) @ RZ(pit); st = 4 if mode in ('run', 'jump') else 0
    def body():
        for o, R_ in (((11, 1.6, 0), (14, 12.2, 10.2)), ((-4, .4, 0), (17, 11, 10.2)), ((-19, 2.6, 0), (12.6, 12.2, 10.4))): ball('horse', B @ V(*o), R_)
        N = B @ TR(18, 6, 0) @ RZ(nk); tube('horse', [B @ V(13, 3, 0), N @ V(5, 9, 0), N @ V(11, 18, 0), N @ V(14.5, 27, 0)], [10.6, 8.6, 6.8, 5.6])
    N = B @ TR(18, 6, 0) @ RZ(nk); Q = N @ TR(15.5, 28.5, 0) @ RZ(-38 - .3 * nk)
    with at(r.root.inverted()):
        for fr in (1, -1):
            for z in (1, -1):
                x = rs[(fr, z)]; f, y, fl = x, 0, 0
                if mode == 'run': t = (u + {(1, 1): .5, (1, -1): .62, (-1, 1): 0, (-1, -1): .12}[(fr, z)]) % 1; q = (t - .42) / .58; f, y = (x + 17 - 34 * t / .42, 0) if t < .42 else (x - 17 * math.cos(math.pi * q), 12 * math.sin(math.pi * q)); fl = -38 * min(1, y / 9)
                elif mode == 'jump': f, y, fl = (x + (10, 16, 6)[k], (16, 13, 3)[k], (-50, -30, 0)[k]) if fr > 0 else (x + (-6, -14, -2)[k], (0, 9, 14)[k], (-20, -60, -30)[k])
                elif mode == 'rear' and fr > 0: f, y, fl = x + 10 * u - 3 * z, (26 + 5 * z) * u, -60 * u
                ho = V(f, y + 2, 6.4 * z); pa = ho + RZ(fl) @ V(-1.2, 4.6, 0)
                if fr > 0: s = B @ V(16, 1, 6 * z); kn, pa = K.ik(s, pa, 14.5, 14, V(1, .1, 0)); flesh('horse', lambda: (tube('horse', [s, s.lerp(kn, .5), kn], [7.2, 5.4, 3.6]), ball('horse', kn, 3.7), tube('horse', [kn, pa], [3.2, 2.5])), vox=.65, smooth=2)
                else: h = B @ V(-19, 2, 6.2 * z); sf = h + V(6.5, -11.5, 0) + (pa - h) * .12; hk, pa = K.ik(sf, pa, 11.5, 14, V(-1, .15, 0)); flesh('horse', lambda: (ball('horse', h, (9.6, 11.2, 7)), tube('horse', [h, sf, hk], [8.6, 5.9, 3.3]), ball('horse', hk, 3.4), tube('horse', [hk, pa], [2.9, 2.4])), vox=.65, smooth=2)
                with at(TR(ho) @ RZ(fl)): tube('linen', [(-1.2, 6.2, 0), (.2, 1.4, 0)], [2.8, 3.2]); tube('black2', [(.4, 1.4, 0), (1.0, -1.4, 0)], [3.4, 4.0])
        flesh('horse', body, vox=.75, smooth=3)
        with at(Q):
            flesh('horse', lambda: (ball('horse', (0, 0, 0), (7.2, 6.3, 5.5)), tube('horse', [(1, -.4, 0), (8, -1.2, 0), (15.5, -2.4, 0)], [5.6, 4.4, 3.7]), ball('horse', (3, -4, 0), (5.3, 4, 3.9))), vox=.55, smooth=2); ball('muzz', (17, -2.8, 0), (3.6, 3.6, 3.6)); [ball('black', (19.6, -1.4, 1.8 * z), (.7, .7, .6)) for z in (-1, 1)]; tube('linen', [(1, 5.9, 0), (8, 3.6, 0), (14, 1.2, 0)], [1.0, 1.5, 1.0])
            for z in (-1, 1): spike('horse', (-3, 4.4, 3 * z), (-.2, 1, .15 * z), 8, 2.4); ball('black*', (4.4, 1.6, 4.9 * z), (1.7, 1.8, .9)); ball('white*', (5, 2.3, 5.7 * z), .55)
            torus('glove2', (11.5, -1.6, 0), 4.4, .8, ry=90); [tube('glove2', [(11.5, -1.4, 4.4 * z), (4, -.4, 5.5 * z), (-3.4, 3.8, 4.8 * z)], .75) for z in (-1, 1)]; [lock('hmane', [(-3, 5.4, z), (1, 7.4, z * 1.5), (5.4, 4.4, z * 1.8)], 1.9, 1.3, c=(0, 0, 0), tip=.1) for z in (-1.6, 0, 1.6)]
        for q in range(9): t = q / 8; o = N @ V(4 + 9.4 * t - 5.4 * (1 - t * .5), 6 + 22.5 * t, 0); w_ = 1.5 * math.sin(a * (2 if mode == 'run' else 1) + q); lock('hmane', [o + V(1, .6, -.5), o + V(-3, .6, 2.6), o + V(-5 - st, -5 + st + w_, 5), o + V(-5.5 - 2 * st, -12 + 2 * st + w_, 5.4)], 3.4, 2.0, c=tuple(o + V(4, -4, 0)), grooves=2, tip=.05)
        for q in range(5): z = q - 2; o = B @ V(-29.5, 7.4, z); w_ = 2 * math.sin(a * (2 if mode == 'run' else 1) + q * .5); lock('hmane', [o, o + V(-5, 1, z * .3), o + V(-8 - 1.6 * st, -10 + 1.6 * st + w_, z * .7), o + V(-9 - 3 * st, -22 + 4 * st + w_, z), o + V(-7 - 5 * st, -31 + 6 * st, z)], 3.4, 2.4, c=tuple(o + V(6, -8, 0)), grooves=2, tip=.05)
        with at(B): shell('nred', [(-3.4, 12.2, 0, 10, 5.5), (-3.4, 8, 0, 12, 11), (-3.4, 0, 0, 12.6, 12.2), (-3.4, -5, 0, 12.8, 12.4)], 0, 360, 'kplaid2', 'nred', folds=1, amp=0); flesh('jpad', lambda: (ball('jpad', (-3, 12, 0), (9.4, 3.2, 7)), ball('jpad', (5.2, 15, 0), (2.4, 3.6, 3.2)), ball('jpad', (-11.6, 15, 0), (2.4, 3.8, 5.2))), vox=.6, smooth=2); tube('glove2', [(-4, 4, 11.8), (-2, -12, 13)], .9)
# ------------------------------------------------------------------------------------------------ Jane
def rifle3():
    """(0, 0) = the grip, along x"""
    with whole(): flesh('stock', lambda: (tube('stock', [(-19, -5, 0), (-11, -3.2, 0), (-1, 0, 0), (8, 1, 0)], [3.3, 2.5, 1.7, 2.1]), ball('stock', (-18, -6, 0), (2.4, 4, 1.9))), vox=.5, smooth=1); tube('stock', [(13, .7, 0), (30, .9, 0)], [2.1, 1.7])
    box('steel', (-20.6, -5.8, 0), (.8, 4, 1.9), rz=14); box('gunm', (8, 2.1, 0), (5.6, 1.9, 1.7)); cyl('gunm', (12, 2.9), (47, 2.9), 1.45); cyl('steel', (45, 2.9), (48.5, 2.9), 1.9); [torus('brass', (x, 2, 0), 2.2, .7, ry=90) for x in (19, 30)]; torus('gunm', (3, -1.8, 0), 2, .5); tube('steel', [(5, 2, 1.5), (4, 1, 4), (3, -.6, 4.4)], [.7, .7, 1.1])
    cyl('glove2', (3, 6.4), (16, 6.4), 1.5); [cyl('brass', (x, 6.4), (x + 1.6, 6.4), 2) for x in (2, 15.6)]; [box('gunm', (x, 4.6, 0), (.7, 1.4, .7), bev=.1) for x in (6, 12)]
def flathat(m='nhat', band='nband'):
    with whole(): lathe(m, [(0, -1), (17, -.5), (22.4, .7), (23, 1.5), (22.4, 1.9), (17, 1.0), (13.4, 1.6), (13.0, 7), (12.2, 11.0), (11.0, 12.2), (9.2, 11.7), (0, 11.2)], 56)
    lathe(band, [(13.6, 1.6), (13.5, 4.9), (12.6, 5.0)], 48); box('silver', (13.7, 3.3, 3), (.6, 1.7, 2.0), ry=-13, bev=.3)
@boss('jane', LADY, dict(STAND, ga=(6, -7, 6), W=(.95, .28, -.12)),
      dict(open=8, lean=5, bend=3, nod=4, turn=14, px=-1, py=-3, fn=(-13, 0, 0, 2), ff=(13, 0, 0, 2), ga=(10, 4.5, 7), W=(.995, .05, -.1), back=7))
def jane(r, p, a):
    c = carry(r, p); J = c.J; Wd, G = (c.W, c.M) if J else two(r, p, (0,), (17, 19, 21, 15)); bk = p['back']
    if K.DRY[0]: return
    legs3(r, 'trs', k=.92); coatlow(r, 'navy', 'navy2', 'nsky', bk, w=.92)
    flesh('linen', lambda: 0) if 0 else None; t = bulk('linen', r, 9.0, 6.5, 12.5, 0, .84, .6); paint(t, 'jvest', lambda x, y, z: y < 1.5 - .5 * np.abs(z), r.C)
    coatup(r, 'navy', 'navy2', 'nsky', .9); belt3(r, w=.92); pouch(r, 4.6, 10.2, -62, .9)
    with at(r.pel): [cyl('brass', (8.4 - .35 * abs(z), 7.8, z), (8.4 - .35 * abs(z), 4.4, z), .7) for z in (4.4, 6, 7.6)]
    scarf3(r, 'nred', 11.6, 5.8, ([(5, 11, .6), (8.6, 8, 1.2), (9.6, 3.6, 1.6)],))
    for sd in (-1, 1): coatarm(r, sd, 'navy', 'navy2', 'nsky', k=.88); grab(r, sd, 'glove', Wd, 'jane ' + a, 1, .98) if not J else grasp_(r, p, c, sd, 'glove', .98)
    if c.what or not J:
        with at(G), Kept(): rifle3()
    others(c, rifle=(rifle3, TR(0, 0, 0)), gren=(grenade, TR(0, 0, 0)))
    if c.X.get('flash') and c.what:
        with at(G @ TR(49, 2.9, 0)): [spike('flame*', (0, 0, 0), d_, L_, 3.2) for d_, L_ in (((1, 0, 0), 19), ((.8, .5, 0), 11), ((.8, -.5, 0), 11), ((.1, 1, 0), 7), ((.1, -1, 0), 7))]; [spike('flameh*', (0, 0, 1.4), d_, L_, 2.4) for d_, L_ in (((1, 0, 0), 13), ((.8, .5, 0), 7), ((.8, -.5, 0), 7))]; ball('white*', (2, 0, 2.6), 2.4)
    M = headat(r, nk=4.5); j = p['jaw']
    with at(M):
        head3(r, M, jaw='fem', j=j, iris='eyeja', brow='nbrow', by=.45, mouth=-30, nose=.6, shut=c.shut); scalp('nhair2')
        mop('nhair', lambda az: (15 + 6 * math.sin(az * .09 + 1)) if abs(az) < 46 else -8, 24, 4.6, 3, 14, skip=lambda az: abs(az) > 100, hat=True)
        for s in (-1, 1): lock('nhair', [EL(50, 34, 1.06, s), EL(60, 10, 1.07, s), (6.4, -6, 14.0 * s), (7.4, -13.5, 12.4 * s)], 2.6, 1.7, c=(-2, 3, 0), grooves=2)
        for q, (az, el) in enumerate(((84, 34), (100, 10), (118, 34), (140, 10), (160, 36), (180, 14), (200, 34), (230, 20))): lock('nhair', [EL(az, el + 14, 1.05), EL(az, el - 10, 1.06), (-13, -9, 6.5)], 3.8, 2, c=(-2, 3, 0), grooves=2, tip=.5)
        B = [V(-13, -8, 7), V(-16, -15, 10), V(-16.5, -23, 12), V(-16 - .3 * bk, -31, 13), V(-15 - .6 * bk, -38, 13)]
        with whole():
            for q in range(10): t_ = q / 9 * 3.999; i = int(t_); c = B[i].lerp(B[i + 1], t_ - i); flesh('nhair', lambda: ball('nhair', c, (3.9 - .13 * q, 2.9, 3.9 - .13 * q), rz=26 * (-1) ** q), vox=.5, smooth=1)
        torus('nband', B[-1] + V(0, -1, 0), 2.1, 1, rx=90); spike('nhair', B[-1] + V(0, -1.4, 0), (-.1, -1, 0), 7, 2.5)
        with at(TR(-1.6, 12.6, 0) @ RZ(5)): flathat()

# ------------------------------------------------------------------------------------------------ Jones
@boss('jones', MEN, dict(STAND, W=(.05, 1, -.02), hf=(20, -15, 9), lit=0),
      dict(open=12, lean=9, bend=5, nod=-4, turn=20, px=2, py=-4.5, fn=(-15, 1, -22, 2), ff=(15, 0, 0, 2), hn=(-12, 7, 17), en=(-.5, -.8, .8), hf=(27, 2, 2), W=(.82, .56, 0), grip=.15, jaw=.6, lit=1, back=8))
def jones(r, p, a):
    c = carry(r, p); J = c.J; glow = J and (c.X.get('gl', 0) > .5 or c.X.get('stage'))
    if K.DRY[0]: return
    legs3(r); coatlow(r, 'jop', 'jop2', 'brass', p['back']); t = bulk('jvest', r, 10.2, 6.9, 12.5, 0, .94, .6); paint(t, 'linen', lambda x, y, z: (y > 4 + .9 * np.abs(z)) & (x > 1), r.C)
    coatup(r, 'jop', 'jop2', 'brass'); belt3(r)
    with at(r.C): tube('glove2', [(-5, 11, -8), (4, 10, -7), (9.4, 2, -1), (9.4, -7, 6), (4, -14, 12)], 1.1)
    for (x, z), c_ in (((8.6, 5.6), 'dspell*'), ((6.4, 8.8), 'sflu*'), ((3.6, 11), 'rune*')):
        with at(r.pel): cyl(c_, (x, 3.4, z), (x, -2.2, z), 1.6); cyl('jfur', (x, 4.6, z), (x, 3.2, z), 1.1)
    with at(r.pel @ TR(-5.4, -.6, 11.6) @ RY(-96)): flesh('jpad', lambda: box('jpad', (0, 0, 0), (2.2, 4.6, 4.4), bev=1), vox=.5, smooth=2); box('glove2', (1.8, 2, 0), (1, 2.6, 4.7), bev=.6); ball('brass', (2.9, .2, 0), .9); cyl('page', (0, 5.6, -5), (0, 5.6, 5), 1.5)
    scarf3(r, 'scarf', 11.4, 6.6, ([(-5, 11, 5), (-13, 10, 9), (-20, 5 + p['back'] * .5, 11), (-25 - p['back'] * .4, p['back'], 12)], [(-5, 11, 4), (-12, 6, 10), (-17, 0, 12), (-20 - p['back'] * .6, -6 + p['back'] * .7, 13)]))
    for sd in (-1, 1):
        if sd < 0:
            coatarm(r, sd, 'jop', 'jop2', 'brass', 'linen', None)
            if J: grasp_(r, p, c, sd, 'sk', 1.03); S = c.M
            else: S = grab(r, sd, 'sk', p['W'] if not p.get('sword') else (.80, .58, .1), 'jones ' + a, k=1.03)
            if c.what or not J:
                with at(S), Kept():
                    (mystic if c.what == 'mysticsword' or p.get('sword') else wizstaff)()
                    if glow and c.what == 'wizstaff': [spike('rune*', (37 + 4 * cos(q), 4 * sin(q), 2), (cos(q), sin(q), .2), 8 if q % 80 else 11, 1.5) for q in range(0, 360, 40)]
        else:      # the storm gauntlet: plates, a glowing crack, a stone on the back of the hand
            s, e, w = r.arm[sd]; creased('jop', [s, s.lerp(e, .5), e, e.lerp(w, .2)], [5.9, 5.3, 4.8, 4.8], ((.4, .4), (.7, .6))); d = (w - e).normalized()
            for q in range(4): tube('gaunt', [e.lerp(w, .1 + .22 * q), e.lerp(w, .1 + .22 * q + .24)], [6.3 - .45 * q, 5.3 - .42 * q], n=28, round_=False)
            tube('brass', [e.lerp(w, .06), e.lerp(w, .12)], 6.6, n=28, round_=False); tube('brass', [e.lerp(w, .95), e.lerp(w, 1.02)], 4.9, n=28, round_=False); F = frame(d, V(.3, .2, 1), e.lerp(w, .52))
            with at(F): box('rune*', (0, 5.0, 0), (4.0, .6, .9), bev=.2); [box('rune*', (x, 4.9 - .1 * x, 0), (.6, .6, 2.6), bev=.2) for x in (-2.6, 2.6)]
            H = grasp_(r, p, c, sd, 'gaunt', 1.2) if J else hand(r, sd, 'gaunt', k=1.2)
            with at(H if not c.tw else frame((r.arm[1][2] - r.arm[1][1]), V(.3, .2, 1), r.arm[1][2])): ball('rune*', (4.4, 3.4, 0), (1.9, 1.0, 1.9))
            if p['lit']: c_ = H @ V(7, -3, 0); ball('rune*', c_, 3.6); ball('white*', c_ + V(0, .5, 1.6), 2.4); [spike('rune*', c_, (cos(q), sin(q), .3), 10, 1.3) for q in (20, 92, 140, 215, 300)]
    others(c, wizstaff=(wizstaff, TR(0, 0, 0)))
    for q in (J['weap'] if J else ()):
        if q[0] == 'book':
            n = V(-.25, .72, .65).normalized(); x_ = V(.93, .1, .25)      # open, the pages turned up to his eyes
            with at(frame(x_, n.cross(x_), V(*q[1]) + V(0, 1, 2)) if c.X.get('open', 0) >= .3 else frame(V(.70, .05, -.5), V(.1, .9, 0), V(*q[1]))): spellbook(c.X.get('open', 1))
    M = headat(r); j = p['jaw']
    with at(M):
        head3(r, M, jaw='long', j=j, iris='eyejn', brow='gbrow', by=.9, mouth=-35, beard='jogrey', nose=1.2, shut=c.shut); fullbeard('jogrey', j, 6, 1.05, 1.7); scalp('jogrey2', False)
        rnd = random.Random(6)
        for i, ph in enumerate(range(-96, 97, 16)): u = rnd.uniform(0, 5); lock('jogrey', [COMB(40, ph, 1.03), COMB(70, ph, 1.07), COMB(100, ph, 1.05), COMB(122, ph, 1.05), COMB(146 + u, ph, 1.04)], 3.4, 1.9, c=(-2, 3, 0), grooves=2, full=.2, root=.7, tip=.03, point=True)
        spikes('jogrey', ((-66, 14, -82, 1.56), (-46, 24, -56, 1.48), (-30, 4, -36, 1.54), (-10, 20, -14, 1.44), (8, 0, 6, 1.46), (28, 14, 30, 1.36), (-88, 10, -104, 1.42)), 4.6)
        for s in (-1, 1): [lock('jogrey', [EL(az, 22, 1.04, s), EL(az + 4, 4, 1.03, s), EL(az + 8, -9, 1.0, s)], 3.0, 1.5, c=(-2, 3, 0), grooves=2, point=True) for az in (112, 136, 160)]
        torus('glove2', (-1.4, 9.0, 0), 14.0, 1.2, rx=82, sx=1.02)
        for z in (-1, 1):
            with at(TR(EL(20, 24, 1.02, z)) @ RY(90 - 20 * z) @ RX(-20)): cyl('brass', (0, 0, -1.6), (0, 0, 1.6), 4.5); torus('brass', (0, 0, 1.6), 4.1, .8); cyl('rune*', (0, 0, 1.0), (0, 0, 2.0), 3.2); ball('white*', (-1.2, 1.2, 1.9), .9)
        box('brass', (14.4, 9.6, 0), (.8, .8, 1.4), bev=.2)

# ------------------------------------------------------------------------------------------------ Jracula
@boss('jracula', MEN, dict(STAND, hn=(-1, -26, 9), hf=(20, -17, 7), grip=.3, back=6),
      dict(open=14, lean=10, bend=7, nod=-5, turn=20, px=2, py=-5.5, fn=(-16, 1, -24, 2), ff=(16, 0, 0, 2), hn=(-14, 9, 18), en=(-.5, -.6, 1), hf=(28, 2, 4), grip=.08, jaw=.8, back=11))
def jracula(r, p, a):
    c = carry(r, p); J = c.J; mood = (getattr(r, 'name', '').endswith('_mad') or 2 * getattr(r, 'name', '').endswith('_wild')) + 0; op = min(1.2, c.X.get('open', 0))
    if K.DRY[0]: return
    legs3(r, 'rcoat2', 'rcoat', 'black'); coatlow(r, 'rcoat', 'rcoat2', 'rred', p['back'] + 3 * op, lin='rred', w=.97 + .5 * op, O=(16, 17, 19, 22, 25, 28) if op < .2 else (20, 26, 34, 42, 48, 52)); t = bulk('rvest', r, 9.8, 6.8, 12.5, 0, .88, .6); paint(t, 'crav', lambda x, y, z: (y > 4 + .9 * np.abs(z)) & (x > 1), r.C)
    coatup(r, 'rcoat', 'rcoat2', 'rred', .97, collar=0); belt3(r, 'rcoat2', 'silver', .96)
    with at(r.C):
        shell('rcoat', [(-3.6, 25, 0, 12.6, 16.4), (-2.6, 19.5, 0, 9.8, 12.8), (-.8, 12.6, 0, 6.6, 8.8)], [66, 60, 50], [294, 300, 310], 'rred', 'rred', folds=1, amp=0, hem=0)      # the tall collar, red inside
        [ball('crav', (7.4 + .3 * q, 9.4 - 2.8 * q, 0), (1.8, 2.2, 3.5 - .6 * q)) for q in range(3)]; ball('gold', (9.2, 9.4, 0), (1, 2.4, 2.1)); ball('gem*', (10, 9.4, 0), (.8, 1.5, 1.3)); [ball('silver', (8.1, y, .2), .75) for y in (-1, -4.4, -7.8)]
    for sd in (-1, 1): coatarm(r, sd, 'rcoat', 'rred2', 'rred', 'crav', None, .94); (grasp_(r, p, c, sd, 'rpale', 1.05, .25, nail='claw', nl=(6.5, 7.5, 9.5)[mood]) if J else hand(r, sd, 'rpale', .04 if sd > 0 else None, nail='claw', nl=6.5, k=1.05))
    if c.X.get('tk', 0) > .5: c_ = r.arm[-1][2] + (r.arm[-1][2] - r.arm[-1][1]).normalized() * 11; ball('gem*', c_, 2.6); ball('white*', c_ + V(.3, .6, 1.8), 1.4); [spike('gem*', c_, (cos(q), sin(q), .2), 7.5, 1.1) for q in range(20, 380, 60)]
    M = headat(r, 'rpaled', 4.9); j = p['jaw']
    with at(M):
        head3(r, M, sk='rpale', jaw='slim', j=j, iris='eyer', brow='kbrow', by=.8, lift=-1, mouth=-30, ears=False, nose=.95, shut=c.shut)
        with whole(): [flesh('rpale', lambda: (tube('rpale', [(-1, -5, 12.8 * z), (-2, -1, 14.4 * z), (-4.6, 5, 16.4 * z), (-7, 10.6, 18 * z)], [1.3, 2.4, 1.7, .4])), vox=.5, smooth=1) for z in (-1, 1)]
        scalp('rhair2', True, .98)
        if mood: spikes('rhair', ((-70, 8, -84, 1.3 + .14 * mood), (-44, 18, -52, 1.26 + .16 * mood), (-16, -4, -20, 1.24 + .14 * mood), (12, 10, 18, 1.2 + .12 * mood), (-96, 20, -118, 1.3 + .14 * mood)), 4.4)      # the thirst has ruffled him
        pz = 6.2; rp = lambda x: V(x, TOP(x) * .955, pz)      # the parting on the near side; from there everything is combed over to the far side, a little to the near one
        for i, x in enumerate((9.5, 6, 2.5, -1, -4.5, -8, -11)): k = 1.05 + .03 * (i % 2); lock('rhair', [rp(x) + V(.5, 0, -.8), V(x + 1.6, TOP(x) + 2.8 - .12 * abs(x), 1.5), V(x + 1.8, TOP(x) * .97 + 1.4, -5.5), V(x * .95 + .8, 9.5, -12.6 * k), V(x * .85 - 1.5, 1.5, -14.4 * k), V(x * .8 - 3.5, -5, -13.2)], 3.4, 2.3, c=(-2, 3, 0), grooves=2, full=.15, root=.8, tip=.1)
        lock('rhair', [rp(10) + V(0, .4, 0), V(13.4, 14.8, 1.0), V(14.4, 11.4, -5.5), V(11.6, 6.6, -10.6), V(8.2, 2, -13.2)], 3.5, 2.1, c=(-2, 3, 0), grooves=2, root=.7, tip=.05)
        for i, x in enumerate((9.5, 5.5, 1.5, -2.5, -6.5, -10.5)): lock('rhair', [rp(x) + V(0, 0, .8), V(x * .97, 12.6, 11.2), V(x * .92 - 1, 6, 14.7), V(x * .86 - 3, -1, 14.6), V(x * .8 - 5, -6.5, 12.6)], 3.1, 1.9, c=(-2, 3, 0), grooves=2, full=.15, root=.8, tip=.08)
        for ph in (-60, -30, 0, 30, 60): lock('rhair', [COMB(110, ph, 1.04), COMB(145, ph, 1.05), V(-14, 0, 9 * sin(ph)), V(-12.5, -9, 9 * sin(ph))], 3.6, 2, c=(-2, 3, 0), grooves=2, root=.7)
        tube('rpart', [rp(x) + V(.3, 1.9, .3) for x in (10, 7, 3.5, 0, -3.5)], [.9, 1.0, 1.0, .9, .5])

# ------------------------------------------------------------------------------------------------ Jasper
@boss('jasper', MEN, dict(STAND, hn=(4, -24, 9), hf=(20, -9, 7), bo=(4, 7, 0), nod=2),
      dict(open=20, lean=7, bend=6, nod=-4, turn=18, px=2, py=-4.5, fn=(-14, 1, -22, 2), ff=(15, 0, 0, 2), hn=(-13, 9, 17), en=(-.6, -.7, .9), hf=(24, -8, 6), jaw=.6, bo=(4, 7, 0), back=8))
def jasper(r, p, a):
    c = carry(r, p); J = c.J; X = c.X; lap = X.get('lap', 0) > .5 and not (J and r.row in ('getup', 'flip', 'djump', 'djatk'))
    if K.DRY[0]: return
    legs3(r, 'strs', shaft=6); coatlow(r, 'scoat', 'scoat2', None, p['back'], 31); t = bulk('strs', r, 10, 6.9, 12.5, .8, .95, .6); paint(t, 'nsky', lambda x, y, z: (y > -1 + 1.3 * np.abs(z)) & (x > 1), r.C)
    coatup(r, 'scoat', 'scoat2', None, lapm='scoat', collar=0); belt3(r, 'glove2', 'brass', .9)
    with at(r.C):
        with whole(): ball('stie', (8.2, 9.6, 0), (1.3, 1.7, 1.9)); lock('stie', [(8, 9, 0), (9.2, 3, 0), (9.0, -4, .2), (8.8, -9, .2)], 2.3, .9, root=.5, tip=.2, grooves=0)
        for z in (-1, 1): tube('crav', [(5, 12.4, 5 * z), (8.4, 10.2, 2.6 * z), (8.8, 7.6, 3.6 * z)], [1.4, 1.5, .5])
        with at(TR(7.4, 1.4, 8.6) @ RY(-50)): box('scoat2', (1.4, 0, 0), (.5, 2.6, 2.6), bev=.3); [cyl(c, (1.6, 1, z), (1.6, 4.8, z), .6) for c, z in (('srub', -1.2), ('stie', .2), ('gunm', 1.5))]
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; creased('scoat', [s, s.lerp(e, .5), e, e.lerp(w, .5), e.lerp(w, .9)], [5.9, 5.3, 4.9, 4.9, 5.0], ((.34, .4), (.48, .6), (.56, .6), (.7, .4))); tube('scoat2', [e.lerp(w, .8), e.lerp(w, .93)], [5.2, 5.5], n=28, round_=False); tube('srub', [e.lerp(w, .9), e.lerp(w, 1.05)], [4.4, 4.0], n=24)
        if sd < 0:
            H = hand(r, sd, 'srub', .55, k=1.05) if not c.what or lap else grasp_(r, p, c, sd, 'srub', 1.05)
            if lap and c.what or not J:
                with at(TR(H.translation + V(*p['bo'])) @ RY(52) @ RZ(-9) @ sc(1.08)), Kept(): clipboard()
            elif c.what:      # he holds its lower edge and strikes with it
                with at(c.M @ RZ(-90) @ TR(0, 13, 0) @ RY(30) @ sc(1.08)), Kept(): clipboard()
        else:
            up = a == 'show'; full = not J or X['near'] == 'beaker' or X['near'] == 'flask' and not (c.tw or J['rot'] or X['dropped']); S = None if J and not full else grab(r, sd, 'srub', (.5, .85, .1) if up else (.25, 1, .05), 'jasper ' + a, 1, 1.05)
            if full:
                with at(TR(S.translation) @ RZ(18 if up else -4) @ TR(0, 9 if up else 1.6, 0) @ sc(1.05)), Kept(): beaker('gem*' if J and r.row == 'smelee' else 'sflu*')
            else: hand(r, sd, 'srub', .9 if X.get('push') else .2 + .7 * X['gn'] if 'gn' in X else .4, k=1.05)
    if X.get('box'):
        with at(r.root.inverted() @ TR(*X['box'][:3][:2], -X['box'][2]) @ RY(14) @ sc(.9)): toolbox(X['box'][3])
    others(c, clipboard=(lambda: clipboard(), RZ(-90) @ TR(0, 11, 0)))
    M = headat(r, nk=4.8); j = p['jaw']
    with at(M):
        head3(r, M, jaw='long', j=j, brow='gbrow', iris='eyejn', by=1.5, mouth=-35, nose=1.7, eyes_=False)
        LOCK[0] = True; [lock('shair', [(14.6, -7.0, .3 * s), (14.8, -8.2, 3.2 * s), (12.6, -9.2, 6.6 * s), (10.4, -7.6, 9.6 * s)], 2.3, 1.7, root=.8, tip=.2) for s in (-1, 1)]; LOCK[0] = False
        for z in (-1, 1):
            with at(TR(S_at(23, -2, 1.0, z) + V(1.3, -1.6 * X.get('gdrop', 0), 0)) @ RY(90 - 23 * z)): whole().__enter__(); cyl('lens*', (0, 0, -.5), (0, 0, .5), 5.1); tube('white*', [(-2.6, -1.6, .6), (1.6, 2.6, .6)], .8); tube('white*', [(-.4, -3.0, .6), (2.8, .2, .6)], .5); LOCK[0] = False; torus('iron', (0, 0, .3), 5.2, .75)
            tube('iron', [(10.4, .2, 10.2 * z), (4, .6, 13.6 * z), (-1, 0, 14.4 * z)], .6)
        if X.get('gleam', 0) > .5:
            with at(TR(S_at(23, -2, 1.0, -1) + V(3, 2.5, -2))), whole(): [spike('white*', (0, 0, 0), (.6 * cos(q), sin(q), -.7 * cos(q)), 2.5 + 2.6 * X['gleam'], 1.2) for q in range(0, 360, 90)]
        tube('iron', [(15.6, 0, -1.6), (16.2, .6, 0), (15.6, 0, 1.6)], .65); flesh('shair2', lambda: ball('shair2', (-5.4, 4.4, 0), (11.4, 12.6, 14.4)), vox=.7, smooth=2)
        rnd = random.Random(12)      # his hair stands out to all sides, high above the forehead
        for i, (az, el) in enumerate([(az, el) for el in (-12, 14, 40) for az in range(62 if el < 40 else 30, 181, 24)]):
            for s in (-1, 1): l = rnd.uniform(1.34, 1.56); u = rnd.uniform(-14, 14); t_ = rnd.uniform(6, 20); lock('shair', [EL(az, el, .96, s), EL(az, el + 4, 1.14, s), EL(az + u * .5, el + t_ * .7, 1.14 + (l - 1.14) * .6, s), EL(az + u, el + t_ * .3, l, s)], 4.2, 2.6, c=(-2, 3, 0), grooves=2, root=.8, tip=.12)
        for q in range(-3, 4): lock('shair', [COMB(66, q * 15, 1.0), COMB(78 + 5 * (q % 2), q * 17, 1.2), COMB(86 + 12 * (q % 2), q * 21, 1.38), COMB(98 + 18 * (q % 2), q * 25, 1.5)], 3.6, 2.4, c=(-2, 3, 0), grooves=2, root=.8, tip=.1)

# ------------------------------------------------------------------------------------------------ Juno
@boss('juno', LADY, dict(STAND, lean=4, py=-2, fn=(-7, 0, 0, 2.5), ff=(10, 0, 0, 2.5), hn=(1, -24, 10), hf=(21, -14, 6), W=(.82, .55, .05), fl=0),
      dict(open=6, lean=18, bend=6, nod=-8, turn=20, px=3, py=-7.5, fn=(-20, 3, -32, 2), ff=(18, 0, 0, 2), hn=(-17, -4, 15), hf=(27, -4, 4), ef=(-.2, .6, .9), W=(.97, .24, 0), fl=1, back=11))
def juno(r, p, a):
    c = carry(r, p); J = c.J; X = c.X
    if K.DRY[0]: return
    k = max(0, min(1, (J['lag'] - 3) / 12)) if J else p['fl']; legs3(r, 'uleg', 'umask', 'black', 10, .9, strap='ugl')
    for sd in (-1, 1): h, kn, an, _ = r.leg[sd]; [torus('ugl', tuple(kn.lerp(an, q)), 4.9, .55, rx=90 + 14 * (-1) ** i) for i, q in enumerate((.2, .3, .4))]
    coatlow(r, 'ured', 'ured2', 'usil', p['back'], 26.5, .9, (34, 35, 37, 40, 43, 46))
    with at(r.pel): shell('ured', [(1, 6, 0, 8.6, 9), (2.2, -4, 0, 9.6, 10), (3.2 + 2 * k, -14, 0, 10.4, 11), (3.6 + 4 * k, -22, 0, 10.8, 11.4)], -22, 22, 'usil', 'ured2', folds=3, amp=.02)      # the cloth in front
    t = bulk('umask', r, 9.0, 6.5, 12.5, 0, .82, .6)
    with at(r.C):      # crossed like a kimono
        rg = [(-.4, 13, 0, 5.8, 7.4), (-.2, 10.4, 0, 7.6, 10.4), (.2, 5, 0, 8.8, 11.2), (.2, -2, 0, 8.4, 10.2), (0, -9, 0, 8.0, 9.8), (0, -13.4, 0, 8.4, 10.2)]; shell('ured', rg, [44, 34, 14, -10, -26, -32], [320] * 6, 'usil', 'ured2', folds=4, amp=.02, hem=0); shell('ured', [(x + .3, y, z, a_ + .5, b_ + .3) for x, y, z, a_, b_ in rg], [40] * 6, [316, 326, 346, 370, 386, 392] and [43.5, 45, 46, 48, 50, 52], None, None, hem=0) if 0 else None
        shell('ured2', [(-1.6, 18.6, 0, 8.6, 10.6), (-1.0, 15.8, 0, 7.4, 9.2), (-.4, 12.2, 0, 6.2, 8)], [64, 56, 46], [296, 304, 314], 'usil', 'ured2', folds=1, amp=0, hem=0)
    with at(r.pel): shell('umask', [(0, 9.6, 0, 8.4, 10.0), (0, 2.6, 0, 9.2, 10.8)], 0, 360, None, None, folds=1, amp=0); [torus('ugl', (0, y, 0), 9.6, .55, rx=90 + q, sx=.9) for y, q in ((7.6, 3), (4.6, -3))]
    with at(r.pel @ TR(6.2, .2, 10.4) @ RY(28)): shuriken()
    with at(r.C): [lock('urib', [(-6, 11, 3), (-13, 9 - 2 * q, 7 + q), (-19 - 6 * k, 4 + 6 * k - 4 * q, 9 + q), (-22 - 12 * k, -4 + 12 * k - 5 * q, 10 + q)], 2.4, .9, c=(0, 0, 0), root=.5, tip=.5, grooves=2) for q in (0, 1)]
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; creased('ured', [s, s.lerp(e, .5), e, e.lerp(w, .28)], [5.2, 4.7, 4.3, 4.5], ((.4, .4), (.7, .6))); tube('usil', [e.lerp(w, .22), e.lerp(w, .3)], 4.9, n=28, round_=False); tube('ugl', [e.lerp(w, .28), e.lerp(w, 1)], [4.2, 3.5], n=28); [tube('umask', [e.lerp(w, q), e.lerp(w, q + .05)], 4.3 - .5 * q, n=28, round_=False) for q in (.42, .56, .7, .84)]
        if sd < 0:
            if J: grasp_(r, p, c, sd, 'ugl', .98, .5); S = c.M
            elif p.get('nk'): hand(r, sd, 'ugl', .7, k=.98); S = None
            else: S = grab(r, sd, 'ugl', p['W'], 'juno ' + a, k=.98)
            if S is not None:
                with at(S @ (TR(-4, 0, 0) if c.what == 'pipe' else sc(1.15))), Kept(): (flute3 if c.what == 'pipe' else kunai_)()
        elif J: grasp_(r, p, c, sd, 'ugl', .98, .5)
        else: hand(r, sd, 'ugl', .7 if not k else .5, k=.98)
    if X.get('nstar'):
        with at(TR(r.arm[1][2] + (r.arm[1][2] - r.arm[1][1]).normalized() * 9 + V(0, 2, 1)) @ RY(14)), Kept(): shuriken()
    others(c, kunai=(lambda: kunai_(), sc(1.15)))
    M = headat(r, 'umask', 4.5)
    with at(M):
        if X.get('pipe'):
            with at(TR(15.6, -7.4, 0) @ RY(-8) @ RZ(-9)), Kept(): flute3()
        h = head3(r, M, jaw='slim', iris='eyeu', brow='kbrow', by=.6, lift=-4, mouth=-29, nose=.5, slant=7, shut=c.shut); LOCK[0] = True
        flesh('umask', lambda: (ball('umask', (3.4, -8.0, 0), (12.3, 8.4, 12.7)), tube('umask', [(14.0, -1.6, 0), (15.5, -4.4, 0), (14.6, -7.4, 0)], [1.3, 2.0, 1.6]), tube('umask', [(14.2, -2.6, 0), (12.6, -4.6, 6.6), (5, -5.0, 11.8)], [1.3, 2.5, 2.3]), tube('umask', [(14.2, -2.6, 0), (12.6, -4.6, -6.6), (5, -5.0, -11.8)], [1.3, 2.5, 2.3]), ball('umask', (8.2, -11.6, 0), (4.6, 3.6, 5)), tube('umask', [(14.6, -4.4, 0), (14.2, -7, 0)], 1.3)), vox=.55, smooth=2); LOCK[0] = False
        scalp('uhair2'); mop('uhair', lambda az: (13.5 + 3 * math.cos(az * .23)) if abs(az) < 50 else -12, 15, 3.1, 5, 4, skip=lambda az: abs(az) > 120, crown=(-6, 0))
        for s in (-1, 1): lock('uhair', [EL(52, 40, 1.07, s), EL(60, 10, 1.08, s), (7, -7, 14.2 * s), (7.6, -16, 13 * s), (7.0, -21, 12 * s)], 2.7, 1.7, c=(-2, 3, 0), grooves=2)
        for ph in range(-100, 101, 20): lock('uhair', [COMB(188, ph, 1.02), COMB(165, ph, 1.05), COMB(140, ph * .8, 1.07), (-11, 16.5, 3)], 3.6, 2, c=(-2, 3, 0), grooves=2, tip=.5)
        for q in range(4): z = (q - 1.5) * 2.4; lock('uhair', [(-10, 16.4, 3), (-15.5, 20.4 - .6 * abs(z), 10 + z * .5), (-20.5 - k, 14.5 + 4 * k, 15.5 + z), (-22.5 - 7 * k, 3 + 10 * k, 17.5 + z + 2 * k), (-22 - 14 * k, -9 + 15 * k - q, 17.5 + z + 5 * k), (-19.5 - 21 * k, -21 + 20 * k - 2 * q, 16 + .6 * z + 9 * k)], 3.9, 3.0, c=(-10, 0, 6), grooves=2, root=.5, full=.3, tip=.03)
        flesh('urib', lambda: torus('urib', (-11.6, 17.6, 5), 3.6, 1.7, ry=40, rz=30), vox=.5); [lock('urib', [(-11, 19, 6), (-13 - q, 25, 9 + q), (-18 - 2 * q, 26 - 4 * q, 14 + q)], 2.1, .8, c=(0, 0, 0), root=.5) for q in (0, 1)]

# ------------------------------------------------------------------------------------------------ Jacques
@boss('jacques', MEN, dict(STAND, W=(.84, .52, .05), hf=(20, -14, 6)),
      dict(open=4, lean=9, bend=3, nod=-3, turn=20, px=4, py=-6.5, fn=(-18, 0, 0, 2), ff=(19, 0, 0, 2), hn=(-17, 3, 13), en=(-.3, -.9, .6), hf=(28, -4, 3), W=(.99, .14, 0), ef=(-.2, .6, .9), jaw=.5, grip=.5, back=9))
def jacques(r, p, a):
    c = carry(r, p); J = c.J; X = c.X; an = X.get('anchor', 'back') if J and not J['x']['near'] else 'back'; an = 0 if an == 'back' and (getattr(r, 'name', '').endswith('_free') or p.get('bare')) else an
    if K.DRY[0]: return
    if an == 'back':
        with at(r.C @ TR(-16, 6, 10) @ RZ(30) @ RY(36)), Kept(): anchor_()
    elif an == 'hand':      # he holds it by the shaft, the heavy end away from him
        v_ = V(*X['av']); v_ = V(v_.x, v_.y, -v_.z).normalized(); h_ = r.arm[1][2] + (r.arm[1][2] - r.arm[1][1]).normalized() * 5
        with at(frame(V(-v_.y, v_.x, 0) * -1, v_, h_) @ TR(0, 11, 0)), Kept(): anchor_()
    legs3(r, 'qtrs', 'black2', 'black'); coatlow(r, 'qblue', 'qblue2', 'egold', p['back']); t = bulk('qvest', r, 10.2, 6.9, 12.5, 0, .94, .6); paint(t, 'crav', lambda x, y, z: (y > 3.6 + .9 * np.abs(z)) & (x > 1), r.C)
    coatup(r, 'qblue', 'qblue2', 'egold'); belt3(r, 'glove', 'gold')
    with at(r.C):
        [ball('crav', (7.6 + .3 * q, 9.6 - 2.8 * q, 0), (1.8, 2.3, 3.7 - .6 * q)) for q in range(3)]
        for z in (-1, 1): [ball('gold', (V(9.6, 0, 0).x - .1 * q, 1 - 4 * q, (8.0 - .5 * q) * z), 1.0) for q in range(3)]
        lock('qred', [(-4, 11.4, 9), (5, 9.6, 8.4), (9.8, 2, 1.5), (9.8, -8, -6.4)], 1.8, .7, c=(0, 0, 0), root=1, tip=.9, grooves=2)      # the sash of an admiral
        with at(TR(9.0, 2.0, -6.4) @ RY(36 + 90)): ridge('gold', star(5, 2.8, 1.3), .8, 1)
    for sd in (-1, 1):
        coatarm(r, sd, 'qblue', 'qblue2', 'egold', 'crav', None); s, e, w = r.arm[sd]; F = frame(w - e, V(.3, .2, 1), e.lerp(w, .44)); 
        with at(F): [ball('gold', (0, 5.9 * cos(q), 5.9 * sin(q)), .8) for q in (-36, 0, 36)]
        with at(r.C @ TR(-.5, 11.2, 12.2 * sd) @ RX(16 * sd)): flesh('gold', lambda: ball('gold', (0, 0, 0), (5.6, 2.0, 5.0)), vox=.5, smooth=1); [tube('egold', [(5.0 * cos(q), -.6, 4.6 * sin(q) * sd), (5.9 * cos(q), -2.6, 5.7 * sin(q) * sd), (6.0 * cos(q), -5, 5.8 * sin(q) * sd)], .75) for q in range(-40, 221, 20)]
        if sd < 0:
            if J: grasp_(r, p, c, sd, 'glove', 1.05); S = c.M
            else: S = grab(r, sd, 'glove', p['W'], 'jacques ' + a, k=1.05)
            if S is not None:
                with at(S), Kept(): rapier_()
        elif an == 'hand': grab(r, sd, 'glove', v_, '', 1, 1.05)
        else: grasp_(r, p, c, sd, 'glove', 1.08)
    others(c, rapier=(rapier_, TR(0, 0, 0)))
    M = headat(r); j = p['jaw']
    with at(M):
        head3(r, M, j=j, iris='eyeq', brow='gbrow', by=1.2, lift=2, mouth=-32, beard='qgrey', nose=1.15, shut=c.shut); fullbeard('qgrey', j, 4, 1.05, 1.9)
        scalp('qgrey2', False); slick('qgrey', 42, range(-96, 97, 16), 3.3); sides('qgrey', (74, 92), -7, 2.4)
        for q in range(3): z = q - 1; lock('qgrey', [(-15, 2, 1 + z), (-19.5, 1, 7 + z), (-21.5, -7, 11 + 1.6 * z), (-20 - .3 * p['back'], -16, 13 + 1.6 * z), (-17.5 - .8 * p['back'], -23 - q, 13 + z)], 3.0, 2.3, c=(-10, 0, 4), grooves=2, root=.6)
        flesh('qblue', lambda: torus('qblue', (-17, 2.4, 3.6), 3.0, 1.5, ry=40), vox=.5); [lock('qblue', [(-17, 3, 5), (-20, 6 - 9 * q, 9), (-22, 5 - 13 * q, 13)], 2.0, .7, c=(0, 0, 0), root=.4, tip=.5) for q in (0, 1)]

# ------------------------------------------------------------------------------------------------ Jerome
@boss('jerome', MEN, dict(STAND, hf=(20, -8, 6), bo=(4.4, 5, 0)),
      dict(open=14, lean=6, bend=4, nod=-3, turn=18, px=1, py=-3, fn=(-13, 0, 0, 2), ff=(14, 0, 0, 2), hn=(-9, 11, 17), en=(-.5, -.8, .9), hf=(25, -2, 5), bo=(5, 9, 0), grip=.05, jaw=.6, lit=1, back=8))
def jerome(r, p, a):
    c = carry(r, p); J = c.J; X = c.X
    if K.DRY[0]: return
    lit = p.get('lit', 0) if not J else int(X.get('open', 0) > .3); holy = 1 if not J else X.get('holy', 0) > .6; strike = c.what and not lit and r.row in ('melee', 'melee2', 'melee3', 'jmelee', 'djatk', 'getup', 'dashatk', 'flip', 'block', 'dead')
    legs3(r); coatlow(r, 'ewhite', 'ewhite2', 'egold', p['back']); t = bulk('eblk', r, 9.9, 6.8, 12.5, 0, .9, .6); coatup(r, 'ewhite', 'ewhite2', 'egold', .98); belt3(r, 'glove', 'gold', .98)
    with at(r.C):
        flesh('eblk', lambda: torus('eblk', (-.2, 12.6, 0), 5.0, 1.8, rx=84), vox=.55); box('white', (5.6, 12.6, 0), (.9, 1.4, 1.7), bev=.3); [ball('gold', (7.5, y, .2), .7) for y in (4, .4, -3.2, -6.8)]; tube('gold', [(5.6, 10, 2.6), (8.2, 4, 1.6), (8.6, 1, 0), (8.2, 4, -1.6), (5.6, 10, -2.6)], .45)
        with at(TR(9.0, -1.6, 0) @ RY(90)): cross('gold', 1.0)
    scarf3(r, 'ered', 11.6, 6.8); L_ = r.leg[1]; kx = max(0, min(5, (r.pel.inverted() @ L_[1]).x * .35))
    with at(r.C):      # the two ends of his scarf hang down in front
        for z, q in ((1, 0), (-1, 3)): lock('ered', [(5.4, 12, 4.6 * z), (9.6, 7, 4.8 * z), (10.2, 0, 4.8 * z), (10.0, -9, 4.8 * z), (10.6 + kx, -19 + q, 5.0 * z), (10.6 + kx, -24 + q, 5.0 * z)], 2.6, .9, c=(0, 0, 0), root=.8, tip=.9, grooves=0); M_ = TR(11.5 + kx, -18 + q, 5.0 * z) @ RY(90); STACK.append(STACK[-1] @ M_); cross('gold', .8, .6); box('gold', (0, -4.6, .2), (2.5, .5, .5), bev=.1); STACK.pop()
    for sd in (-1, 1):
        coatarm(r, sd, 'ewhite', 'ered', 'egold', 'eblk', None); H = grasp_(r, p, c, sd, 'glove', 1.06) if J and (strike or sd > 0 or not c.what) else hand(r, sd, 'glove', .55 if sd < 0 else None, k=1.06); c_ = H @ V(6, 0, 0)
        if sd < 0 and strike:      # he strikes with the closed book: his hand at its lower edge
            with at(c.M @ RZ(-90) @ TR(0, 9.5, 0) @ RY(20) @ sc(1.06)), Kept(): holybook()
        elif sd < 0 and (c.what or not J):
            bo = V(*(X['off'] if J and X.get('off') else (0, 0, 0))); bo = V(bo.x, bo.y, -bo.z) * .6 + V(*p['bo'])
            with at(TR(c_ + bo) @ RY(44) @ RZ(-8) @ sc(1.06)), Kept(): holybook(lit)
            if lit and holy: [(STACK.append(STACK[-1] @ TR(c_ + bo + V(*o)) @ RY(38)), cross('holy*', k_), STACK.pop()) for *o, k_ in ((-7, 17, 4, .9), (1, 22, 0, 1.3), (8, 16, -3, .8))]
        elif sd > 0 and lit and holy and (not J or c.what) and not (r.H.inverted() @ (c_ + V(2, 12, 2))).length < 21:      # never before his face
            with at(TR(c_ + V(2, 12, 2)) @ RY(38)): cross('holy*', 1.7)
    for q in (J['weap'] if J else ()):
        if q[0] == 'book' and not c.what:      # it hangs in the air before him, or it has fallen
            with at(TR(*q[1]) @ (RY(44) @ RZ(-8) if r.row == 'srange' else RX(-80)) @ sc(1.06)), Kept(): holybook(int(r.row == 'srange'))
            if r.row == 'srange' and holy:
                for *o, k_ in ((-8, 18, 4, 1.0), (1, 24, 0, 1.5), (10, 17, -3, .9)):
                    with at(TR(V(*q[1]) + V(*o)) @ RY(38)): cross('holy*', k_)
    M = headat(r, nk=4.9); j = p['jaw']
    with at(M):
        head3(r, M, jaw='slim', j=j, iris='eyee', brow='ebrow', by=.6, mouth=-29, nose=.9, ears=False, shut=c.shut); r.mark.update(ea=M @ V(-2.0, -2.4, 15.2)); [(flesh('sk', lambda: tube('sk', [(-1.4, -5.6, 12.8 * z), (-1.8, -2.4, 14.4 * z), (-3.0, .8, 14.8 * z)], [1.3, 2.2, 1.7]), vox=.45, smooth=1), tube('eard', [(-1.2, -3.4, 16.3 * z), (-2.0, -.6, 16.4 * z)], .75)) for z in (-1, 1)]; o = flesh('efade', lambda: ball('efade', (-1.7, 3.9, 0), (15.0, 13.8, 15.0)), vox=.6, smooth=2); paint(o, 'ehair2', lambda x, y, z: y > 3.4); paint(o, 'sk', lambda x, y, z: (y < -2.6) | (x > 6.2) & (y < 10.5))      # shaved at the sides: skin, stubble, hair
        pz = 7.6; rp = lambda x: V(x, TOP(x) * .93, pz)
        for i, x in enumerate((8.5, 5.5, 2.5, -.5, -3.5, -6.5, -9.5)): k = .03 * (i % 2); lock('ehair', [rp(x), V(x + 1.8, TOP(x) + 3.6 - .2 * abs(x - 5) + 20 * k, 2.5), V(x + 2.6, TOP(x) + 2.4, -4), V(x + 1.6, 12.6, -10.6), V(x + .2, 8.6, -13.6)], 3.1, 2.3, c=(-2, 3, 0), grooves=2, full=.15, root=.85, tip=.05)
        for z, h_ in ((6.5, 1.0), (3, 2.4), (-.5, 3.0), (-4, 2.2), (-7.5, .8)): lock('ehair', [V(6, TOP(6) - .5, z + 1.5), V(11.0, 15.2 + h_, z), V(14.2, 15.4 + h_, z - 2), V(15.2, 12.6 + h_ * .6, z - 5)], 2.8, 2.1, c=(-2, 3, 0), grooves=2, root=.85, full=.15, tip=.05)      # swept up in front

# ------------------------------------------------------------------------------------------------ Jaggy
@boss('jaggy', dict(MEN, sw=12.4), dict(STAND, lean=5, bend=6, py=-2.2, hn=(3, -24, 10), hf=(21, -11, 7), grip=.3),
      dict(open=8, lean=20, bend=8, nod=-9, turn=20, px=3, py=-7, fn=(-19, 2, -28, 3), ff=(17, 0, 0, 2), hn=(-12, 12, 17), en=(-.6, -.6, 1), hf=(29, 2, 3), grip=.1, jaw=.9))
def jaggy(r, p, a):
    c = carry(r, p); J = c.J
    if K.DRY[0]: return
    legs3(r, 'gpants', 'gboot', 'black', 13, 1.08, strap='black2'); t = bulk('gvest', r, 10.8, 7.4, 12.5, 0, .9, .6); paint(t, 'tan', lambda x, y, z: (y > 5.4 + .9 * np.abs(z)) & (x > 1), r.C)
    with at(r.pel): [shell(m, [(0, 7 - 3.4 * q, 0, 8.8 + .3 * q, 11.0 + .3 * q), (0, 1.6 - 3.6 * q, 0, 9.8 + .5 * q, 12.2 + .5 * q)], a0, a1, 'gvest2', 'gvest2', tw=.8, hem=.9, folds=1, amp=0) for q, m in ((2, 'gvest'), (1, 'gvest'), (0, 'gvest')) for a0, a1 in ((24, 82), (86, 150), (154, 206), (210, 274), (278, 336))]
    belt3(r, 'glove2', 'steel', 1.0, 6.6)
    with at(r.C):      # leather plates on the chest, laced in the middle
        shell('gvest', [(0, 6.8, 0, 8.6, 12.0), (.2, 2, 0, 9.4, 12.4), (.2, -3.4, 0, 8.9, 11.6)], [26, 12, 12], [334, 348, 348], 'gvest2', 'gvest2', tw=.9, hem=.9, folds=1, amp=0); shell('gvest', [(.2, -2.4, 0, 8.7, 11.2), (0, -9.4, 0, 8.7, 11.3)], 14, 346, 'gvest2', 'gvest2', tw=.9, hem=.9, folds=1, amp=0)
        tube('glove2', [(2, 12, 6.4), (8, 7.4, 3), (8.8, 5.6, 0), (8, 7.4, -3), (2, 12, -6.4)], .6); [spike('tooth', (8.9 - .3 * abs(z), 6.2 + .25 * abs(z), z), (.15, -1, 0), 5 - .4 * abs(z), 1.2) for z in (-3, 0, 3)]
    for sd in (-1, 1):
        strongarm('tan', r, sd, .98); s, e, w = r.arm[sd]
        with at(r.C @ TR(-.5, 8.6, 12.8 * sd) @ RX(-18 * sd)):
            for q in range(2): o = flesh('gvest', lambda: ball('gvest', (0, 1 - 3 * q, (.6 + q) * sd), (6.8 - .4 * q, 4.2, 5.2 - .4 * q)), vox=.5, smooth=1); paint(o, 'gvest2', lambda x, y, z, q=q: y < -1.0 - 3 * q)
        tube('gpad', [e.lerp(w, .34), e.lerp(w, .96)], [5.1, 4.2], n=28, round_=False); [tube('glove2', [e.lerp(w, q), e.lerp(w, q + .07)], 5.4 - 1.0 * q, n=28, round_=False) for q in (.36, .6, .86)]; (grasp_(r, p, c, sd, 'tan', 1.15, .3, nail='fclaw', nl=5.4) if J else hand(r, sd, 'tan', nail='fclaw', nl=5.4, k=1.15))
    M = headat(r, 'tand', 5.8); j = p['jaw']
    with at(M):
        head3(r, M, sk='tan', j=j, iris='eyejg', brow='bbrow', by=1.1, mouth=-42, beard='gmane', nose=1.15, shut=c.shut); fullbeard('gmane', j, 3, 1.1, 1.6); scalp('gmane2'); rnd = random.Random(8)
        spikes('gmane', ((-80, 6, -88, 1.72), (-50, 2, -52, 1.86), (-20, -6, -16, 1.84), (8, 0, 12, 1.98), (36, -4, 42, 1.80), (62, 0, 68, 1.52)), 6.4)      # big spikes, spread over the whole head
        spikes('gmane', ((-66, 34, -78, 1.56), (-32, 38, -38, 1.66), (-2, 34, -2, 1.66), (26, 32, 32, 1.52), (-104, 26, -136, 1.36)), 5.4)
        for s in (-1, 1): [lock('gmane', [EL(az, 40, 1.0, s), EL(az, 14, 1.08, s), EL(az, -8, 1.08, s), EL(az + 4, -26 - q, 1.16, s)], 4.4, 2.4, c=(-2, 3, 0), grooves=2, root=.8, tip=.01, point=True) for az, q in ((74, 6), (96, 0), (118, 8), (142, 2), (166, 6))]      # ragged ends at the sides
        for az, e_ in ((-50, 10), (-30, 20), (-8, 12), (14, 22), (34, 11), (52, 16)): lock('gmane', [EL(az * .6, 74, 1.02), EL(az * .8, 46, 1.14), EL(az, 30, 1.14), EL(az + 7, e_, 1.08)], 4.2, 2.1, c=(-2, 3, 0), grooves=2, tip=.02, point=True)
        for s in (-1, 1): lock('gmane', [EL(56, 30, 1.06, s), EL(64, 4, 1.07, s), (6.4, -9, 14.2 * s)], 2.8, 1.7, c=(-2, 3, 0), grooves=2)
@boss('jaggy_ww', dict(leg=(23, 23), hip=7.6, torso=33, chest=.5, sw=17, arm=(20, 20), neck=3, ank=3.4),
      dict(STAND, open=30, lean=7, bend=9, nod=-4, turn=18, py=-3, fn=(-7, 0, 0, 4), ff=(12, 0, 0, 3), hn=(7, -28, 9), hf=(24, -18, 7), grip=.25, jaw=.6),
      dict(open=10, lean=24, bend=11, nod=-8, turn=16, px=3, py=-8, fn=(-20, 0, 0, 3), ff=(20, 0, 0, 3), hn=(-10, 20, 16), en=(-.8, .2, .8), hf=(33, -2, 4), grip=.06, jaw=1))
def jaggy_ww(r, p, a):
    c = carry(r, p); r.wolf = 1
    if K.DRY[0]: return
    m, rnd = 'wfur', random.Random(7); b = r.pel @ V(-7, 2, 0)
    for q in range(5): z = q - 2; lock('wfur2' if q % 2 else m, [b, b + V(-10, 1 + z, 3 + z), b + V(-19, -3 + 1.5 * z, 6 + 1.5 * z), b + V(-28, 0 + 1.5 * z, 8 + z), b + V(-34, 7 + z, 9)], 4.6, 3.4, c=tuple(b), grooves=2, root=.4)
    for sd in (-1, 1):
        h, k, an, _ = r.leg[sd]; digileg('wfur2', r, sd, (8.6, 7.6, 5.4, 4.0, 3.6), .62, lambda h, kn, hk, an: spike('wfur2', hk, (-1, .5, 0), 6, 2.6)); foot('wfur2', r, sd, 12.5, 4.4, 3.5, 'fclaw', 4.2, 3)
        kn = h.lerp(an, .42) + V(7.6, 1.2, 1 * sd); creased('gpants', [h, h.lerp(kn, .5) + V(.8, 0, 0), kn], [10.2, 9.2, 7.2], ((.4, .5), (.75, .6)), .7); [lock('gpants', [kn + V(6 * cos(q), 3, 6 * sin(q)), kn + V(6.8 * cos(q), -2, 6.8 * sin(q)), kn + V(6.4 * cos(q), -8 - rnd.uniform(0, 3), 6.4 * sin(q))], 2.9, .9, c=tuple(kn), root=.9) for q in range(0, 360, 45)]
    t = muscle(m, 'wfur2', r, 17, 10.6, .75); paint(t, 'wfur3', lambda x, y, z: (np.abs(z) < 7.5 + 1.2 * np.sin(y * 1.5)) & (x > 4) & (y > -15) & (y < 1) & (np.abs(z) > .5) & (np.abs(y + 1.6) > .0), r.T @ TR(0, 16.5, 0))
    with at(r.C):
        for q in range(34):      # the fur on neck and shoulders
            az = q * 137.5 % 360; u = (q + .5) / 34; R_ = 7 + 9.5 * u; c_ = V(-1 + R_ * .8 * cos(az), 16 - 7.5 * u * u, R_ * 1.12 * sin(az)); d = V(cos(az) * .8, -.55 - .4 * u, sin(az))
            if c_.x > 8: continue
            lock(m if q % 3 else 'wfur2', [c_ + V(0, 1, 0) - d * 2, c_ + d * 3 + V(0, 1.6, 0), c_ + d * 9], 3.3, 2.0, c=(-1, 0, 0), grooves=2, tip=.03)
    with at(r.pel): shell('gpants', [(.3, 7, 0, 9.8, 12), (.3, -2, 0, 10.6, 13.2)], 0, 360, None, None, folds=7, amp=.03)
    with at(r.pel @ Matrix.Diagonal((1.12, 1, 1.1, 1))): shell('black2', [(0, 8.2, 0, 9.4, 11.6), (0, 4.2, 0, 9.8, 12)], 0, 360, folds=1, amp=0); box('steel', (10.2, 6.2, 0), (.9, 2.6, 2.8), bev=.4)
    for sd in (-1, 1):
        strongarm(m, r, sd, 1.52); s, e, w = r.arm[sd]; o_ = (e - s.lerp(w, .5)).normalized(); d = (w - e).normalized()
        with whole(): [lock(m, [e.lerp(w, q) + o_ * 3, e.lerp(w, q) + o_ * 7 - d * 2, e.lerp(w, q) + o_ * 9.5 - d * 7], 2.8, 1.6, c=tuple(e), grooves=2) for q in (.05, .3, .55)]
        tube('gaunt', [e.lerp(w, .66), e.lerp(w, .96)], [6.4, 5.4], n=28, round_=False); paw(r, sd, 'wfur2', 9.6, 2.9, 2.0, 4.6, p['grip'] if not c.J else .2 + .5 * c.X['gn' if sd > 0 else 'gf'] if 'gn' in c.X else .22, 'fclaw', 7)
    with at(r.H @ TR(3.0, 8, 0) @ RY(-4) @ Matrix.Diagonal((1.02, 1.08, 1.28, 1))):
        j = p['jaw']
        def hd():
            ball(m, (-2, 3, 0), (11.4, 10.4, 10.8)); tube(m, [(4, 1.0, 0), (11, -.8, 0), (17, -2.2, 0)], [8.0, 6.0, 4.6]); [tube(m, [(12.4, 3.0, 1.6 * z), (9.6, 6.2, 4.6 * z), (3, 7.4, 7.6 * z)], [1.6, 2.5, 2]) for z in (-1, 1)]; [ball(m, (7, -3, 6.4 * z), (4.4, 3.6, 3.2)) for z in (-1, 1)]
            for z in (-1, 1): tube(m, [(-3, 9, 6.4 * z), (-5, 16, 8.8 * z), (-7, 24, 9.6 * z)], [5.0, 4.2, .8])
        with whole():
            h = flesh(m, hd, vox=.65, smooth=2); paint(h, 'wfur3', lambda x, y, z: (x > 8) & (y < -1.4 + .1 * (x - 7))); paint(h, 'wear2', lambda x, y, z: (y > 11) & (x > -6.0 - .2 * (y - 14)) & (np.abs(np.abs(z) - 8.6) < 2.2))
        for z in (-1, 1): [lock(m, [(1 - 2 * q, 4 - 4.4 * q, 9 * z), (-3 - 2 * q, 1 - 5 * q, 12.6 * z), (-9 - 1.5 * q, -3 - 6 * q, 14.4 * z)], 3.6, 2, c=(-2, 0, 0), grooves=2, tip=.03) for q in range(4)]
        [lock('wfur2', [(5 - 4 * q, 12 - .6 * q, 1.6 * (-1) ** q), (1 - 4.4 * q, 17 - q, 2 * (-1) ** q), (-6 - 4.4 * q, 19.5 - 2.5 * q, 1.5 * (-1) ** q)], 3.2, 2.0, c=(-2, 0, 0), grooves=2, tip=.03) for q in range(4)]
        with at(TR(4, -5, 0) @ RZ(-5 - 24 * j)):
            flesh(m, lambda: (tube(m, [(0, 0, 0), (8, -1.6, 0), (12.6, -1, 0)], [5.2, 3.8, 2.8])), vox=.6, smooth=2); tube('mouthd', [(1, 1.8, 0), (8, 1.1, 0), (12, 1.2, 0)], [4.1, 2.9, 2.0]); [spike('tooth', (x, 1, zz * z), (.05, 1, .1 * z), L, 1.3, n=3) for z in (-1, 1) for x, zz, L in ((12.6, 1.7, 4.8), (9, 2.9, 2.8))]
        for z in (-1, 1): [spike('tooth', (x, -4.4, zz * z), (.05, -1, .06 * z), L, 1.4, n=3) for x, zz, L in ((17, 2.5, 5.6), (13.4, 3.9, 3))]
        ball('wnose', (20.6, .4, 0), (2.7, 2.4, 2.8)); r.mark.update(en=r.H @ V(14.5, 3.6, 4.7), ef=r.H @ V(14.5, 3.6, -4.7)); eyes('eyew2*', 10.9, 3.6, 4.7, (2.2, 2.1, 3.2), 18, 'white*', 'black')

# ------------------------------------------------------------------------------------------------ Jackson
def scythehoe():
    """(0, 0) = the hand, along x; the blade goes out to +y and bends back"""
    tube('khaft', [(-41, 0, 0), (-20, .5, 0), (0, .3, 0), (20, -.3, 0), (40, 0, 0)], [1.9, 1.7, 1.6, 1.7, 1.8]); cyl('kiron', (35, 0), (42, 0), 2.6); [torus('iron', (x, 0, 0), 2.5, .5, ry=90) for x in (36, 41)]; tube('kiron', [(38.6, 0, 0), (39.8, 3, 0), (39.4, 6, 0)], [2.2, 1.9, 1.7])
    with at(TR(19.6, 3.4, 0)): ridge('kiron', crescent(21, 6.4, -4, 78), 1.5, 3)
    with at(TR(19.6, 3.4, 0)): ridge('silver', crescent(21.4, 1.6, 4, 77), 1.0, 1)
    [torus('glove', (x, .3, 0), 1.7, .45, ry=90) for x in (-4, -2, 0, 2, 4)]
@boss('jackson', MEN, dict(STAND, hn=(3, -23, 10), hf=(20, -14, 9), W=(.1, 1, -.05)),
      dict(open=10, lean=11, bend=6, nod=-5, turn=20, px=3, py=-5.5, fn=(-16, 2, -24, 2), ff=(17, 0, 0, 2), ga=(15, -3, 9), W=(.84, .53, -.12), jaw=.6, two=1))
def jackson(r, p, a):
    c = carry(r, p); J = c.J; X = c.X; coil_ = not J or X['near'] == 'coil' and not (c.tw or J['rot'] or X['dropped']); hoe_ = lambda: scythehoe()
    if K.DRY[0]: return
    if X.get('horse'): horse3(r, J)
    if p.get('two'): Wd, G = two(r, p, (-4, -2, 0), (9, 11, 13, 7))
    legs3(r, 'kden', 'fboot', 'boot2', 5, 1.1)
    for sd in (-1, 1):
        h, k, an, _ = r.leg[sd]; tube('kden2', [k.lerp(an, .46), k.lerp(an, .74)], [6.9, 7.3], n=28, round_=False)
    t = bulk('kplaid', r, 10.2, 6.9, 12.5, 0, .95, .6); paint(t, 'kplaid2', lambda x, y, z: (np.abs(np.mod(z, 4) - 2) < .6) | (np.abs(np.mod(y, 4) - 2) < .6), r.C)
    with at(r.pel): shell('kden', [(0, 8, 0, 8.4, 10.6), (0, 0, 0, 8.9, 11.4), (.4, -5, 0, 8.4, 11.2)], 0, 360, None, None, folds=5, amp=.02, hem=0)
    with at(r.C):
        shell('kden', [(.2, 3.6, 0, 8.8, 11), (.2, -4, 0, 8.6, 10.9), (0, -11, 0, 8.6, 11)], [-34, -44, -60], [34, 44, 60], 'kden2', None, tw=.7, hem=0, folds=1, amp=0); box('kden2', (9.2, -4, 0), (.5, 2.4, 2.8), bev=.3)
        for z in (-1, 1): tube('kden', [(8.4, 2.4, 4.8 * z), (7.8, 8, 5.6 * z), (2, 12.4, 6.4 * z)], [1.5, 1.5, 1.4]); ball('brass', (9.3, 2.6, 4.7 * z), 1.3)
        flesh('kplaid', lambda: (torus('kplaid', (0, 12, 0), 5.4, 1.9, rx=82),), vox=.55)
    coatup(r, 'kjkt', 'kjkt2', 'kjkt2', 1.02, (62, 56, 48, 44, 42, 42), collar=0, low=-15, lapm='jfur')
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; creased('kjkt', [s, s.lerp(e, .5), e, e.lerp(w, .5), e.lerp(w, .8)], [6.1, 5.5, 5.0, 5.0, 4.9], ((.34, .5), (.50, .7), (.60, .7), (.74, .5))); tube('kjkt2', [e.lerp(w, .74), e.lerp(w, .92)], [5.2, 5.0], n=28, round_=False)
        if p.get('two'): grab(r, sd, 'tan', Wd, 'jackson ' + a, 1, 1.08)
        elif J and (sd < 0 or not coil_): grasp_(r, p, c, sd, 'tan', 1.08)
        elif sd < 0:
            S = grab(r, sd, 'tan', p['W'], 'jackson ' + a, k=1.08)
            with at(S @ RX(180)): scythehoe()
        else:
            S = grab(r, sd, 'tan', (.9, .1, .35), 'jackson ' + a, 1, 1.08)
            with at(TR(S.translation + V(0, -7.5, 0)) @ RY(26) @ sc(1.1)): coil()
    if c.what:
        with at(c.M @ RX(180)), Kept(): scythehoe()
    others(c, **({} if X.get('planted') else dict(hoe=(scythehoe, RX(180)))))
    if X.get('planted'):      # it stands in the ground
        q = next(q for q in J['weap'] if q[0] == 'hoe'); W = V(*q[2])
        with at(frame(W, V(-W.y, W.x, 0), V(*q[1])) @ RX(180)): scythehoe()
        g = V(*q[1]) + W * (q[1][1] / max(.2, -W.y)); [ball('jpad', g + V(x, .6, z), (4.4, 2.6, 3.6)) for x, z in ((-4, 1), (1, -2), (5, 2), (1, 4))]
    if J and not coil_ and X['near'] != 'grab':
        with at(r.pel @ TR(-2, -5, 13) @ RY(26)): coil()
    if p.get('two'):
        with at(G @ RX(180)): scythehoe()
        with at(r.pel @ TR(-2, -5, 13) @ RY(26)): coil()
    M = headat(r, 'tand'); j = p['jaw']
    with at(M):
        head3(r, M, sk='tan', j=j, iris='eyek', brow='bbrow', by=.8, mouth=-32, shut=c.shut); scalp('khair2', False); mop('khair', lambda az: (17 + 4 * math.sin(az * .11) if abs(az) < 50 else -9 if abs(az) < 100 else -20), 15, 3.2, 11, 12, hat=True, v=5); sides('khair', (68, 84), -6, 2.5); rk = random.Random(5); flesh('khair2', lambda: ball('khair2', (-7, -2, 0), (6, 9, 11)), vox=.7, smooth=2); [lock('khair', [EL(az, 24, 1.03, s), EL(az, -4, 1.08, s), V(EL(az, 0, 1.05, s).x - 1, -9, EL(az, 0, 1.05, s).z), V(EL(az, 0, 1.0, s).x - 2.5 - rk.uniform(0, 2), -13 - rk.uniform(0, 2), EL(az, 0, 1.02, s).z * 1.05 + 1.5 * s)], 3.3, 2.1, c=(-2, 3, 0), grooves=2, tip=.05) for s in (-1, 1) for az in (94, 110, 126, 142, 158, 174)]
        mp = S_at(1, -35) if not X.get('nostraw') else V(-4, 0, 0); k_ = .02 if X.get('nostraw') else 1; tube('fstraw', [mp] * 2 if k_ < 1 else [mp + V(-.8, .2, 0), mp + V(6, -1.0, -1.5), mp + V(14, -3.2, -4)], [.9, 1.0, 1.1]); [spike('fstraw', mp + V(0, 0, 0) if k_ < 1 else mp + V(11 + 1.6 * q, -2.4 - .6 * q, -3.0 - .5 * q), (1, .7 * (-1) ** q, .1), 3.8, 1.1) for q in range(4)]
        with at(TR(-1.8, 11.4, 0) @ RZ(6)):
            with whole(): lathe('khat', [(0, -1), (13, -.6), (19, .3), (24, -.8), (24.8, 0), (24, .8), (19, 1.7), (13.4, 1.5), (13.4, 5), (12.4, 10), (9.6, 13.2), (5, 14.9), (0, 15.3)], 56)
            [torus('khat2', (0, .9 - .5 * (R_ > 21), 0), R_, .35, rx=90) for R_ in (17, 20.4)]; lathe('kjkt2', [(13.8, 1.4), (13.7, 4.4), (12.6, 4.6)], 48)
            with at(TR(-5, 4, 12.6) @ RY(-14) @ RZ(140)): ridge('kfea', sm([(0, 0, 1), (6, 3), (14, 2.4), (19, 0, 1), (13, -2.4), (5, -1.6)]), 1.2, 2)

# ------------------------------------------------------------------------------------------------ Jragon
@boss('jragon', BIG, dict(STAND, lean=4, bend=5, py=-1.4, hn=(4, -25, 9), hf=(21, -13, 9), W=(.42, .9, 0), fn=(-7, 0, 0, 2), ff=(10, 0, 0, 2), grip=.9),
      dict(open=8, lean=13, bend=7, nod=-5, turn=20, px=3, py=-6, fn=(-18, 2, -26, 3), ff=(18, 0, 0, 2), ga=(18, -3, 9), W=(.84, .54, -.1), jaw=.9, two=1))
def jragon(r, p, a):
    c = carry(r, p); J = c.J; X = c.X; hot = J and (r.row == 'melee3' and 1 <= r.i <= 10 or r.row in ('smelee', 'djatk'))
    if K.DRY[0]: return
    if p.get('two'): Wd, G = two(r, p, (-12, -10, -8), (2, 4, 6, 0))
    legs3(r, 'dpant', 'gboot', 'black', 12, 1.2, strap='dlea'); muscle('dred', 'dred2', r, 14.4, 9.2, cut=1.7)
    with at(r.pel): shell('dpant', [(0, 5, 0, 8.8, 11), (.2, -4, 0, 9.2, 12)], 0, 360, folds=5, amp=.02); shell('dlea', [(0, 7.2, 0, 9.2, 11.4), (0, 3, 0, 9.6, 11.9)], 0, 360, folds=1, amp=0, th=1.3); flesh('dbrz', lambda: ball('dbrz', (10.2, 5, 0), (1.3, 3.2, 3.6)), vox=.5, smooth=1); [ball('black', (11.4, 5.5, 1.3 * z), (.4, .9, .8)) for z in (-1, 1)]
    for sd in (-1, 1):
        o = strongarm('dred', r, sd, 1.36); s, e, w = r.arm[sd]; tube('dlea', [e.lerp(w, .4), e.lerp(w, .96)], [6.0, 4.9], n=28, round_=False); [tube('dbrz', [e.lerp(w, q), e.lerp(w, q + .1)], rr, n=28, round_=False) for q, rr in ((.38, 6.4), (.86, 5.3))]
        with at(frame(w - e, V(.3, .2, 1), e.lerp(w, .66))): [spike('dbrz', (x, 5.2, 0), (0, 1, 0), 2.6, 1.3) for x in (-1.6, 1.6)]
        if J: grasp_(r, p, c, sd, 'dred', 1.18)
        elif p.get('two'): grab(r, sd, 'dred', Wd, 'jragon ' + a, 1, 1.18)
        elif sd < 0:
            S = grab(r, sd, 'dred', p['W'], 'jragon ' + a, k=1.18)
            with at(S @ RX(180) @ sc(1.12)): axe_()
        else: hand(r, sd, 'dred', k=1.2)
    if p.get('two'):
        with at(G @ RX(180) @ sc(1.12)): axe_(1)
    if c.what:
        with at(c.M @ RX(180) @ sc(1.12)), Kept():
            axe_(1 if hot else 0)
            if hot: [blaze3(V(x, y, 0), 4.2, c.M.to_3x3().inverted() @ V(-.5, -1, 0) if 0 else V(-.5, 1, 0), r.i * 7 + x, 6, False) for x, y in ((18, 15), (27, 18), (34, 13))]
    if J and r.row.startswith('combo'):      # on all fours it lies flat on his back
        B3 = r.C.to_3x3(); W_ = (B3 @ V(-.10, 1, .10)).normalized()
        with at(frame(W_, B3 @ V(0, 0, 1), r.C @ V(-14.5, -20, 3)) @ RX(180) @ sc(1.12)), Kept(): axe_()
    else: others(c, axe=(axe_, RX(180) @ sc(1.12)))
    if X.get('bfire'): w_, e_ = r.arm[1][2], r.arm[1][1]; blaze3(w_ + (w_ - e_).normalized() * 12, 2.6 + .32 * X['bfire'], V(-.2, 1, 0), r.i)
    if J and r.row == 'dashatk' and 1 <= r.i <= 4:      # he burns while he charges
        for q, v_ in enumerate((r.H @ V(-13, 24, 4), r.C @ V(-15, 8, 9), r.C @ V(-14, -6, 9), r.arm[1][1] + V(-3, 0, 6), r.leg[1][1] + V(-6, 2, 7), r.leg[-1][1] + V(-8, 3, 7))): blaze3(v_, 6.4 if r.i < 4 else 4.2, V(-1.5, .3, 0), r.i * 5 + q, 7, False)
    M = headat(r, 'dred2', 6.4); j = p['jaw']
    with at(M):
        head3(r, M, sk='dred', j=j, iris='eyed', brow='kbrow', by=1.1, mouth=-34, ears=False, slant=9, white='eyed', shut=c.shut)
        if X.get('mfire'): blaze3(S_at(1, -36) + V(9, -1, 0), 4.4 * X['mfire'], V(1, .1, 0), r.i, 10)
        with whole(): [flesh('dred', lambda: tube('dred', [(-1, -5, 12.8 * z), (-2, -1, 14.6 * z), (-5, 4, 18.4 * z), (-8, 8.6, 22 * z)], [1.3, 2.5, 1.8, .4]), vox=.5, smooth=1) for z in (-1, 1)]; [lock('dhr', [(12.6, -12.6 - 1.5 * j, z), (13.6, -15 - 1.5 * j, z * 1.1), (13.2, -21 - 1.5 * j, 0)], 2.4, 1.7, root=.8, tip=.05) for z in (-1.3, 1.3)]
        flesh('dhr2', lambda: (ball('dhr2', (-4.2, 4.8, 0), (13.2, 13.0, 14.0)), ball('dhr2', (-8, -3, 0), (6.4, 8, 10.6))), vox=.7, smooth=2)
        for i, ph in enumerate(range(-96, 97, 12)):      # slicked back; a peak in the middle of the forehead, bare temples where the horns grow
            a_ = abs(ph); t0 = 21 if a_ < 7 else 34 if a_ < 14 else 56 if a_ < 30 else 66 if a_ < 55 else 62; k = 1.035 + .02 * (i % 2); lock('dhr', [COMB(t0, ph, 1.0), COMB(t0 + 13, ph, k), COMB(96, ph, k), COMB(130, ph, k), COMB(160, ph, k), V(-13.5, -2, 8 * sin(ph)), V(-13.5, -9 - 2 * (i % 2), 8.5 * sin(ph))], 2.5, 1.8, c=(-2, 3, 0), grooves=2, full=.2, root=.35, tip=.08)
        for z in (-1, 1):
            H_ = [EL(62, 44, .9, z), EL(64, 45, 1.25, z), EL(68, 49, 1.62, z), EL(68, 59, 1.95, z), EL(60, 68, 2.28, z)]
            with whole(): tube('dhornb', H_[:4], [3.9, 3.7, 3.1, 2.3]); tube('dhorna', H_[3:], [2.4, .4]); [torus('dhorna', tuple(H_[i].lerp(H_[i + 1], .5)), 3.9 - .5 * i, .55, rx=90 - 34 * z) for i in (1, 2)]

def veins(s, e, w, sd):
    """the lightning in his arms: blue veins on the side we see"""
    cam = V(.60, .16, .78)
    def line(a, b, R0, R1, P, rr):
        d = (b - a).normalized(); u = (cam - d * cam.dot(d)).normalized(); t = d.cross(u); q = [a.lerp(b, x) + (u * cos(g) + t * sin(g)) * (R0 + (R1 - R0) * x) for x, g in P]; tube('vblue', [tuple(v) for v in q], rr)
    with whole():
        line(s, e, 7.9, 6.3, ((-.12, 30), (.10, 4), (.24, 20), (.42, -12), (.60, 8), (.80, -10), (1.0, 6)), .85); line(s, e, 7.7, 6.6, ((.24, 20), (.36, 42), (.56, 34)), .7); line(s, e, 7.0, 6.4, ((.42, -12), (.54, -40), (.72, -34)), .7); line(e, w, 5.9, 6.0, ((0, 6), (.16, -14), (.36, 8)), .8)

# ------------------------------------------------------------------------------------------------ Jupiter
@boss('jupiter', BIG, dict(STAND, lean=2, bend=4, py=-1.2, hn=(1, -26, 9), hf=(21, -17, 9), grip=.95, fn=(-7, 0, 0, 2), ff=(10, 0, 0, 2)),
      dict(open=6, lean=11, bend=6, nod=-5, turn=20, px=3, py=-5.5, fn=(-17, 1, -22, 3), ff=(18, 0, 0, 2), hn=(-8, -12, 15), en=(-1, .1, .5), hf=(29, 2, 2), grip=1, jaw=.7, lit=1))
def jupiter(r, p, a):
    c = carry(r, p); J = c.J; X = c.X
    if K.DRY[0]: return
    lit = p.get('lit', 0)
    for sd in (-1, 1):
        h, k, an, _ = r.leg[sd]; creased('pskin', [h, h.lerp(k, .5), k, k.lerp(an, .4) + V(-1, 0, 0), an], [7.4, 6.8, 5.0, 5.4, 3.7], ((.5, -.3),)); boot3(r, sd, 'fboot', 'boot2', 9); [torus('glove2', tuple(k.lerp(an, q)), 5.5, .6, rx=90 + 12 * (-1) ** i) for i, q in enumerate((.24, .36, .48))]
    t = muscle('pskin', 'pskind', r, 14.4, 8.8); E = lambda x, y, z: y - 3.4 + .95 * z; C_ = r.C
    with at(r.C):      # the tunic leaves the near shoulder free
        rg = [(-.6, 12.4, 0, 7.4, 9), (-.2, 9.4, 0, 9.0, 13.6), (.4, 4, 0, 10.2, 14.6), (.2, -3, 0, 9.6, 13.6), (0, -13, 0, 9.4, 12.6)]; o = shell('ptoga', rg, 0, 360, None, 'ptoga2', folds=13, amp=.03)
        if o is not None:
            paint(o, 'ptoga2', lambda x, y, z: np.abs(np.mod(E(x, y, z), 5.4) - 2.7) < .5, C_); paint(o, 'egold', lambda x, y, z: E(x, y, z) > -1.7, C_); b_ = bmesh.new(); b_.from_mesh(o.data); N_ = V(0, 1, .95).normalized(); bmesh.ops.bisect_plane(b_, geom=b_.verts[:] + b_.edges[:] + b_.faces[:], plane_co=N_ * (3.4 / math.sqrt(1 + .95 ** 2)), plane_no=N_, clear_outer=True); b_.to_mesh(o.data); b_.free()
        with at(TR(5.8, 9.4, -9.4)): ball('gold', (0, 0, 0), (1.6, 2.6, 2.6)); ball('volt2*', (1.4, .2, .4), (.7, 1.3, 1.3))
    R = legrings(r, 24, 5, 12.2, 1, .8, 1.2); R = [(x, y, z, a_ * (1.24 if i < 3 else 1.1), b_ * (1.16 if i < 3 else 1.06)) for i, (x, y, z, a_, b_) in enumerate(R)]
    with at(r.pel): shell('ptoga', R, 0, 360, 'egold', 'ptoga2', tw=0, hem=2.2, folds=12, amp=.085, seed=3); shell('dlea', [(0, 7.4, 0, 10.2, 13.2), (0, 3.4, 0, 10.7, 13.7)], 0, 360, folds=1, amp=0, th=1.3); flesh('gold', lambda: ball('gold', (11.2, 5.4, 0), (1.2, 3, 3.2)), vox=.5)
    with at(r.C): shell('ptoga', [(-3, 12, -4, 7, 9), (-6, 5, -3, 8.4, 11.6), (-9 - 2 * lit, -12, -2, 9.6, 13), (-11 - 5 * lit, -32 + 3 * lit, -2, 11, 14.6)], 162, 222, 'egold', 'ptoga2', folds=10, amp=.07, seed=3)
    for sd in (-1, 1):
        strongarm('pskin', r, sd, 1.3); s, e, w = r.arm[sd]; veins(s, e, w, sd); tube('gold', [e.lerp(w, .42), e.lerp(w, .96)], [6.1, 4.9], n=28, round_=False); [tube('egold', [e.lerp(w, q), e.lerp(w, q + .08)], rr, n=28, round_=False) for q, rr in ((.4, 6.4), (.64, 5.9), (.9, 5.3))]
        Q = [s.lerp(e, q) for q in (.1, .35, .6, .85)]; F = frame(e - s, V(0, 0, 1)); u = F.col[1].xyz; t_ = F.col[2].xyz; [0 for q in ()] if 1 else [zap(Q[q] + u * 7.0 * (1 - .06 * q) + t_ * (1.6 if q % 2 else -1.6), Q[q + 1] + u * 6.6 * (1 - .06 * q) + t_ * (-1.6 if q % 2 else 1.6), q, .6, .5, 2) for q in range(3)] if lit else None
        H = grasp_(r, p, c, sd, 'pskin', 1.22, 1) if J else hand(r, sd, 'pskin', k=1.22); z_ = X.get('zn' if sd > 0 else 'zf', 0) if J else 0
        if z_ > .3: c_ = H @ V(5, -1, 0); [zap(c_ + V(cos(q), sin(q), .3) * 5, c_ + V(cos(q + 9 * r.i), sin(q + 9 * r.i), .3) * (8 + 9 * z_ + (4 if q % 120 else 0)), q + 31 * r.i, .6 + .5 * z_, 3) for q in range(int(17 * r.i) % 60, 360, 60) if (STACK[-1].to_3x3() @ (c_ + V(cos(q), sin(q), 0) * (6 + 7 * z_) - r.H @ V(8, 11, 0))).xy.length > 15]
        if X.get('jbolt') and sd > 0: v_ = V(*X['jbolt']).normalized(); c_ = H @ V(5, -1, 0); zap(c_ - v_ * 21, c_ + v_ * 27, 5 + r.i, 2.6, 3.4, 7); zap(c_ + v_ * 27, c_ - v_ * 21, 9 + r.i, 1.6, 3.4, 6)
        if lit and sd < 0: o_ = H @ V(5, -1, 0); [zap(o_ + V(cos(q), sin(q), .3) * 5, o_ + V(cos(q), sin(q), .2) * (19 if q % 80 else 26), q, 1.35, 3) for q in (0, 45, 80, 130, 205, 260, 315)]; ball('white*', o_ + V(4.5, 0, 2), 2.4)
    M = headat(r, 'pskind', 6.2); j = p['jaw']
    with at(M):
        head3(r, M, sk='pskin', j=j, iris='eyep', brow='gbrow', by=1.4, lift=3, mouth=-32, beard='phair', nose=1.2, shut=bool(J and J['shut'])); fullbeard('phair', j, 11, 1.2, 2.1)
        for q in range(-2, 3): lock('phair', [(11.4 - .6 * abs(q), -12 - 1.5 * j, 2.6 * q), (13.4 - .7 * abs(q), -17 - j, 2.7 * q), (12.2 - .5 * abs(q), -22 - j, 2.2 * q), (11, -27 + 1.6 * abs(q) - j, 1.4 * q)], 2.6, 1.9, c=(0, -10, 0), grooves=2, tip=.05)
        flesh('phair2', lambda: (ball('phair2', (-2.6, 4.6, 0), (14.0, 13.4, 14.5)), ball('phair2', (-7.4, -8, 0), (7.4, 13.5, 12.4))), vox=.7, smooth=2); curtain('phair', 20, -3 * lit, 9, wave=1.9)
        with at(TR(-1.4, 10.6, 0) @ RZ(7)):      # the laurel
            torus('egold', (0, 0, 0), 15.4, 1.5, rx=90)
            for q in range(-168, 169, 21): lock('gold', [(15.6 * cos(q), -.4, 15.6 * sin(q)), (16.8 * cos(q + 7 * (1 if q < 0 else -1)), 1.3 * (-1) ** (q // 21), 16.8 * sin(q + 7 * (1 if q < 0 else -1))), (17.0 * cos(q + 17 * (1 if q < 0 else -1)), 1.5 * (-1) ** (q // 21), 17.0 * sin(q + 17 * (1 if q < 0 else -1)))], 1.6, .8, c=(0, 0, 0), root=.3, full=.5, tip=.05, grooves=1)

# ------------------------------------------------------------------------------------------------ what they throw, from the same models as in their hands (bosspix.py --props)
def flat_(): return STACK[-1].to_3x3().inverted().to_4x4()      # x = to the right, y = up, as on the picture
def p_kunai(r, p, a):
    with at(flat_() @ TR(-7, 0, 0) @ RX(24)): kunai_()
def p_kunaiground(r, p, a):
    with at(flat_() @ RZ(-52) @ TR(-15, 0, 0) @ RX(20)): kunai_()
def p_anchor(r, p, a):
    with at(flat_() @ RZ(22.5 * p['i']) @ RZ(-90) @ RY(24)): anchor_()
for n_, f_ in (('p_kunai', p_kunai), ('p_kunaiground', p_kunaiground), ('p_anchor', p_anchor)): BOSS[n_] = (dict(), dict(stand={}), f_)
