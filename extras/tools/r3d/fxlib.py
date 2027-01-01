"""Fire, smoke, lightning and energy for the game's effects. Everything is simulated as heat: dozens of small puffs that are thrown out, slow down, rise, shrink and cool,
torn up by moving turbulence, then painted with an eight-step colour ramp from white-hot to dull red. Loops are seamless because every puff restarts exactly once per loop."""
import math, random
import numpy as np
from PIL import Image
TAU = 2 * math.pi
# v26: cartoon palettes. Four or five flat colours each, dark to light, and one outline colour, like the characters
R8 = dict(
    fire=[(176, 36, 24), (238, 88, 26), (255, 158, 40), (255, 220, 92), (255, 250, 214)],
    ember=[(74, 44, 44), (150, 52, 34), (222, 92, 34), (255, 166, 62), (255, 224, 140)],
    ice=[(40, 84, 214), (74, 146, 255), (140, 206, 255), (214, 242, 255), (255, 255, 255)],
    volt=[(62, 78, 226), (96, 150, 255), (158, 212, 255), (226, 246, 255), (255, 255, 255)],
    soul=[(18, 96, 78), (36, 160, 116), (92, 220, 160), (184, 252, 208), (250, 255, 246)],
    gold=[(186, 96, 22), (240, 158, 36), (255, 208, 78), (255, 240, 160), (255, 255, 244)],
    holy=[(222, 160, 22), (252, 206, 44), (255, 232, 96), (255, 248, 176), (255, 255, 248)],
    arcane=[(84, 40, 190), (132, 70, 240), (184, 124, 255), (232, 200, 255), (255, 255, 255)],
    wrath=[(126, 14, 26), (214, 34, 34), (255, 92, 66), (255, 190, 160), (255, 250, 244)],
    toxin=[(44, 74, 20), (80, 130, 30), (130, 190, 48), (188, 234, 92), (240, 255, 190)],
    amp=[(150, 96, 12), (226, 164, 24), (255, 218, 64), (255, 244, 160), (255, 255, 250)],
    redsmoke=[(112, 26, 40), (142, 38, 50), (170, 54, 62), (196, 76, 80), (222, 112, 110)],
    smoke=[(150, 146, 164), (184, 180, 196), (212, 209, 220), (234, 232, 239), (252, 251, 254)],
    dust=[(186, 162, 130), (212, 192, 162), (232, 217, 192), (246, 237, 220), (255, 251, 242)])
OUT = dict(toxin=(20, 38, 10), amp=(70, 40, 8), fire=(74, 16, 22), ember=(40, 22, 28), ice=(18, 26, 92), volt=None, soul=(8, 42, 42), gold=(92, 42, 12), holy=(134, 84, 12), arcane=(38, 16, 92), wrath=(48, 6, 16), smoke=(104, 98, 120), redsmoke=(48, 8, 20), dust=(136, 110, 84))
TH = (.14, .32, .52, .72, .88)
def grid(w, h): Y, X = np.mgrid[0:h, 0:w]; return X + .5, Y + .5
def _h(a, b, s): q = np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453; return q - np.floor(q)
def noise(x, y, s=0, px=0):
    """smooth noise; px = period along x (0 = never repeats)"""
    i, j = np.floor(x), np.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); m = (lambda k: np.mod(k, px)) if px else (lambda k: k)
    return (_h(m(i), j, s) * (1 - u) + _h(m(i + 1), j, s) * u) * (1 - v) + (_h(m(i), j + 1, s) * (1 - u) + _h(m(i + 1), j + 1, s) * u) * v
def fbm(x, y, s=0, px=0): return .68 * noise(x, y, s, px) + .32 * noise(x * 2, y * 2, s + 3, px * 2)      # big soft shapes only: fine grain is what made the effects look like photographs
def ramp(F, name, al=None, th=TH, clean=None, out=True):
    """heat -> flat colour shapes with a one-pixel outline. clean = size of the filter that swallows specks"""
    from scipy.ndimage import median_filter, maximum_filter, label; import cv2
    C = R8[name] if isinstance(name, str) else name; al = al or (255,) * 5; al = tuple(al[-5:]); big = max(F.shape) > 90; F = cv2.GaussianBlur(np.asarray(F, np.float32), (0, 0), 1.1 if big else .5) if clean is None or clean > 1 else F; k = np.digitize(F, th[:len(C)]); clean = clean or (7 if max(F.shape) > 230 and F.shape[0] > 170 else 5 if max(F.shape) > 90 else 3); k = median_filter(k, size=clean)
    if out:      # no crumbs: a flame shape is at least a few pixels big
        L, n = label(k > 0)
        if n: s = np.bincount(L.ravel()); k = np.where((s[L] < (30 if clean > 3 else 5)) & (L > 0), 0, k)
        L, n = label(k == 0)      # and no pinholes
        if n: s = np.bincount(L.ravel()); k = np.where((s[L] < (40 if clean > 3 else 4)) & (L > 0), np.maximum(1, median_filter(maximum_filter(k, size=clean), size=3)), k)
    a = np.zeros((*F.shape, 4), np.uint8)
    for q, (c, v) in enumerate(zip(C, al)): a[k == q + 1] = (*c, v)
    o = OUT.get(name) if isinstance(name, str) and out else None
    if o: m = k > 0; e = np.zeros_like(m); e[1:] |= m[:-1]; e[:-1] |= m[1:]; e[:, 1:] |= m[:, :-1]; e[:, :-1] |= m[:, 1:]; a[e & ~m] = (*o, al[0])
    return Image.fromarray(a, 'RGBA')
def puffs(X, Y, L):
    """L = [(x, y, rx, ry, heat)] -> soft union of all puffs, 0..1"""
    K = np.ones_like(X)
    for x, y, rx, ry, q in L:
        if q <= 0 or rx < .3 or ry < .3: continue
        x0, x1, y0, y1 = (int(max(0, v)) for v in (x - rx * 2.6, x + rx * 2.6 + 1, y - ry * 2.6, y + ry * 2.6 + 1))
        if x1 <= x0 or y1 <= y0: continue
        s = (slice(y0, y1), slice(x0, x1)); K[s] *= 1 - min(.97, q) * np.exp(-(((X[s] - x) / rx) ** 2 + ((Y[s] - y) / ry) ** 2))
    return 1 - K
def aura(F, col, r, steps=((.16, 44),)):
    """light spilling into the air around something hot: a blurred copy in flat see-through steps"""
    import cv2
    B = cv2.GaussianBlur(np.clip(F, 0, 1).astype(np.float32), (0, 0), r); a = np.zeros((*F.shape, 4), np.uint8)
    for t, q in steps: a[B > t] = (*col, q)
    return Image.fromarray(a, 'RGBA')
def stack(*L):
    o = L[0].copy()
    for q in L[1:]: o.alpha_composite(q)
    return o
def dots(im, L):
    """L = [(x, y, size, colour, alpha)] square sparks"""
    a = np.array(im); h, w = a.shape[:2]
    for x, y, s, c, q in L:
        x, y, s = int(round(x)), int(round(y)), max(1, int(round(s)))
        a[max(0, y):max(0, min(h, y + s)), max(0, x):max(0, min(w, x + s))] = (*c, int(q))
    return Image.fromarray(a, 'RGBA')

def hard(T, k=1.9): return np.clip((T - .5) * k + .5, 0, 1)
def fireball(w, h, cx, cy, R, L, i, n, seed=0, col='fire', glow=(255, 96, 24), soft=False):
    """a burning ball flying to the right: a small white-hot heart, a boiling skin with dark cracks in it, long tongues torn off backwards and rags of flame that break away"""
    rnd = random.Random(seed); X, Y = grid(w, h); t = i / n; B = []; N = 30
    for k in range(N):      # each tongue leaves the skin of the ball, is dragged back, licks upwards and burns out
        ph = (k * .618 + t) % 1; th = rnd.uniform(0, TAU); d = rnd.uniform(.45, 1.0); sp = rnd.uniform(.60, 1.35); wob = rnd.uniform(0, TAU); q = rnd.uniform(.7, 1.15); lane = math.sin(th) * d
        x = cx + math.cos(th) * R * d * .45 - L * sp * ph ** 1.1; y = cy + lane * R * (1.0 - .25 * ph) + math.sin(ph * 6 + wob) * R * .30 * ph - R * .34 * ph * ph
        r = R * (.40 * (1 - ph) ** .7 + .07) * q; B.append((x, y, r * (1.25 + 1.6 * ph), r * .74, .72 * (1 - ph) ** .45))
    for k in range(10): a = k / 10 * TAU + rnd.uniform(-.2, .2); b = math.sin(TAU * t + k * 2.1); B.append((cx + math.cos(a) * R * (.56 + .10 * b), cy + math.sin(a) * R * (.58 + .10 * b), R * .40, R * .40, .66))
    D = puffs(X, Y, B); per = 4; u = X / (R * 1.25) + 40; back = np.clip((cx + R * .2 - X) / L, 0, 1); r = np.hypot((X - cx) / 1.05, Y - cy) / R
    T = hard(fbm(u + per * t + .35 * np.sin(Y / R * 3), Y / (R * .46), seed + 5, per)); T2 = hard(noise(X / (R * .42) + 10 * t + 40, Y / (R * .20), seed + 9, 10), 1.5); F = D * (1.02 - .30 * back) - (.40 * (1 - T) + .20 * (1 - T2)) * (.62 + .75 * back) * (D > .02)
    F = np.minimum(F, .86 - .16 * np.clip(r - .4, 0, 1)); S = hard(fbm(u * 1.3 + per * 2 * t, Y / (R * .36) + .3 * math.sin(TAU * t), seed + 2, per * 2), 1.7); F = np.maximum(F, np.clip(1.10 - r * 1.05, 0, 1) * (.62 + .62 * S) * (r < 1.05)); F = np.maximum(F, 1.12 - np.hypot((X - cx - R * .18) / 1.25, Y - cy + R * .04) / (R * .50) - .22 * (1 - S)); F = np.clip(F, 0, 1)
    im = stack(aura(np.maximum(F, D * .5), glow, R * .30), ramp(F, col)) if not soft else stack(aura(np.maximum(F, D * .6), glow, R * .32, ((.06, 26), (.15, 34), (.30, 46))), ramp(np.maximum(F, D * .42), col, (88, 138, 190, 232, 255), (.10, .27, .48, .70, .88), out=False)); Q = []      # soft = see-through flames without an outline: Jones' spell
    for k in range(int(8 + R / 3)): ph = (rnd.random() + t) % 1; Q.append((cx - R * .2 - L * 1.1 * ph * rnd.uniform(.7, 1.0), cy + rnd.uniform(-1, 1) * R * (.6 + .7 * ph) - R * .4 * ph, 2 if R > 16 and ph < .6 else 1, R8[col][4 if ph < .3 else 3 if ph < .6 else 2], 255))
    return dots(im, Q)
def blast(R, i, n, seed=0):
    """explosion: a white flash, billows of fire bursting out in fingers, holes opening as it burns out, dark smoke rolling upwards"""
    W, H = int(R * 3.7) // 2 * 2, int(R * 3.4) // 2 * 2; X, Y = grid(W, H); cx, cy = W / 2, H * .62; rnd = random.Random(seed); u = i / (n - 1); e = 1 - (1 - min(1, u * 1.35 + .06)) ** 3; B, S = [], []; F = np.zeros((H, W)); lit = np.zeros((H, W))
    J = 15
    for k in range(J * 3):      # fingers of three billows each, the front one biggest and coolest
        f, m = k % J, k // J; a = f / J * TAU + (rnd.uniform(-.18, .18) if m == 0 else 0); s0 = [.62, 1.0, .8, 1.12, .7, .95, 1.06, .66, .9, 1.1, .74, 1.0, .85, 1.08, .7][f]; d = (.30 + .33 * m) * s0; x = cx + math.cos(a) * d * R * 1.06 * e; y = cy + math.sin(a) * d * R * .84 * e - R * .40 * u * u * (1 + .3 * m); r = R * (.17 + .075 * m) * (.40 + .95 * e) * rnd.uniform(.85, 1.2); life = 1.05 - max(0, u - .08) * (1.05 + .35 * m + .25 * rnd.random())
        if life > 0:
            z = np.hypot(X - x, (Y - y) * 1.05) / (r * (.55 + .55 * min(1, life * 1.4))); b = np.clip(1.22 - z, 0, 1) * (.50 + .50 * life) * (1.06 - .10 * m); g = b + .16 * np.clip(-(Y - y) / r * .5 - (X - x) / r * .3, -1, 1) * (z < 1.1); F = np.where(g > F, g, F)
        S.append((x, y - R * .18 * u, r * (1.0 + .4 * u), r * (.92 + .35 * u), min(.70, max(0, (u - .14) * 2.6)) * max(0, 1 - max(0, u - .60) / .40) ** .7))
    T = hard(fbm(X / (R * .27), Y / (R * .27) + u * 1.6, seed + 4)); T2 = hard(noise(X / (R * .15), Y / (R * .15) + u * 2, seed + 6), 1.4); F = np.clip(F * 1.02 - (.20 + .62 * u) * (1 - T) - .12 * (1 - T2) + .06 * (F > .2), 0, 1); core = np.clip(1.0 - np.hypot(X - cx, Y - cy + R * .2 * u) / (R * .55), 0, 1) * max(0, .9 - 1.7 * u); F = np.clip(F + core * (.6 + .5 * T), 0, 1)
    shade = np.clip((cy - R * .2 - Y) / R * .16 + (cx - X) / R * .08, -.14, .16); G = np.clip(puffs(X, Y, S) - .50 * (1 - T) - .10 * T2, 0, 1); G = np.where(G > .10, np.clip(G * .62 + shade, .105, 1), 0); k_ = 1 - max(0, u - .55) / .5; al = [int(q * k_) for q in (120, 140, 156, 170, 184)]; im = stack(ramp(G, 'smoke', al, out=False), aura(F, (255, 110, 30), R * .16, ((.05, 24), (.14, 34), (.30, 40))), ramp(F, 'fire' if u < .62 else 'ember', (92, 138, 184, 220, 250), (.10, .27, .48, .70, .88), out=False))      # (see-through like all fire)
   
    if i < 2: A = np.arctan2(Y - cy, X - cx); r = np.hypot(X - cx, (Y - cy) * 1.1) / (R * (.70, 1.02)[i]); st = .42 + .58 * np.abs(np.cos(A * 5.5 + 1)) ** 16; Q = np.clip(1.5 * (1 - r / st), 0, 1); im = stack(im, ramp(Q, 'gold', (110, 160, 210, 240, 255), out=False))
    D = []
    for k in range(int(16 + R / 5)):
        a = rnd.uniform(-math.pi, 0) if k % 4 else rnd.uniform(0, math.pi); v = rnd.uniform(1.0, 1.55); q = min(1, u * 1.25 + .1) ** .6
        for j in range(4):
            z = q - j * .035
            if z > .62: D.append((cx + math.cos(a) * R * v * z, cy + math.sin(a) * R * v * .8 * z + R * .55 * z * z * u, 2 if j < 1 and R > 60 else 1, R8['fire'][max(1, 4 - j - int(u * 2.6))], 255 if u < .9 else 0))
    return dots(im, D), W, H, cx, cy
def column(w, h, ax, ay, HH, WW, i, n, seed=0, loop=False, env=None, col='fire'):
    """fire standing on the ground: flames born at the foot race upwards, wind round each other, tear apart and burn out"""
    X, Y = grid(w, h); rnd = random.Random(seed); t = i / n; e = env or dict(h=1, w=1, q=1); B = []; N = int(24 + HH / 4)
    for k in range(N):
        ph = (k * .618 + t * (1 if loop else 1.9)) % 1; a = rnd.uniform(0, TAU); q = rnd.uniform(.62, 1.15); y = ay - HH * e['h'] * ph ** .9 * q; sw = math.sin(a + ph * 6.5) * WW * e['w'] * (.74 - .34 * ph); r = WW * e['w'] * (.42 * (1 - ph) ** .55 + .08); B.append((ax + sw, y, r * .72, r * 1.9, .74 * (1 - ph) ** .38 * e['q']))
    D = puffs(X, Y, B); per = 5 if loop else 0; ww = max(WW, 9); T = hard(fbm(Y / (ww * .90) + 40 + (5 * t if loop else t * 7), X / (ww * .36) + .5 * np.sin(Y / ww * 1.3), seed + 3, per)); up = np.clip((ay - Y) / (HH * e['h'] + 1), 0, 1.3); F = D * 1.0 - .52 * (1 - T) * (.50 + .62 * up) * (D > .02); F = np.minimum(F, .97 - .30 * up); core = np.clip(1.12 - np.abs(X - ax) / (WW * e['w'] * .40 * (1 - .6 * up) + .5) - up * 1.25 - .35 * (1 - T), 0, 1) * (Y < ay + 1) * e['q']; F = np.maximum(F, core); F[Y > ay + WW * .30] = 0; return np.clip(F, 0, 1), X, Y
# ---- lightning --------------------------------------------------------------------------------------------------------------------------------------------------
def fork(a, b, rnd, rough=.24, depth=6):
    depth = max(2, depth - 1); rough *= 1.15      # fewer, bolder zigzags
    return _fork(a, b, rnd, rough, depth)
def _fork(a, b, rnd, rough, depth):
    """midpoint displacement: the way real lightning wanders"""
    P = [np.array(a, float), np.array(b, float)]; A = math.dist(a, b) * rough
    for _ in range(depth):
        Q = [P[0]]
        for p, q in zip(P, P[1:]): d = q - p; L = np.hypot(*d) + 1e-6; Q += [(p + q) / 2 + np.array([-d[1], d[0]]) / L * rnd.gauss(0, 1) * A * .5, q]
        P = Q; A *= .54
    return P
def branches(P, rnd, n, L, spread=.7, up=0):
    o = []
    for _ in range(n):
        k = rnd.randrange(len(P) // 8, len(P) * 7 // 8); d = P[min(len(P) - 1, k + 6)] - P[max(0, k - 6)]; a = math.atan2(d[1], d[0]) + rnd.choice((-1, 1)) * rnd.uniform(.35, spread + .35); l = L * rnd.uniform(.4, 1); e = P[k] + np.array([math.cos(a), math.sin(a) - up]) * l; Q = fork(P[k], e, rnd, .26, 4); o.append(Q)
        if rnd.random() < .5: q = Q[len(Q) // 2]; a += rnd.uniform(-.9, .9); o.append(fork(q, q + np.array([math.cos(a), math.sin(a)]) * l * .45, rnd, .3, 3))
    return o
def dist(w, h, P, taper=1.0, w0=1.0):
    """how far every pixel is from the line, in units of the line's local width"""
    import cv2
    D = np.full((h, w), 99., np.float32); n = len(P) - 1; seg = 6
    for g in range(0, n, max(1, n // seg)):
        m = np.full((h, w), 255, np.uint8); pts = np.array([[int(round(p[0])), int(round(p[1]))] for p in P[g:g + max(1, n // seg) + 1]], np.int32); cv2.polylines(m, [pts], False, 0, 1); k = w0 * (1 - taper * (g + seg / 2) / n) if taper < 1 else w0 * (1 - .85 * g / n); D = np.minimum(D, cv2.distanceTransform(m, cv2.DIST_L2, 5) / max(.2, k))
    return D
def volts(w, h, mains, twigs, power=1.0, name='volt', halo=(74, 104, 255), soft=False):
    """white-hot thread inside a blue sheath inside a wide faint glow"""
    a = np.zeros((h, w, 4), np.uint8); M = np.full((h, w), 99., np.float32); T = M.copy()
    for P in mains: M = np.minimum(M, dist(w, h, P, 0, power))
    for P in twigs: T = np.minimum(T, dist(w, h, P, 1, power * .62))
    C = R8[name]; G = np.minimum(M, T * 1.15)
    for t, c, q in ((17, halo, 20), (11, halo, 38), (7, halo, 62), (4.2, C[1], 118), (2.7, C[2], 190), (1.3, C[4], 255)) if soft else ((8.5, halo, 46), (3.6, C[1], 255), (2.3, C[2], 255), (1.25, C[4], 255)): a[G < t] = (*c, q)
    return Image.fromarray(a, 'RGBA')
