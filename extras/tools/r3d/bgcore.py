"""Shared tools for the 3D-modelled stage art (stages.py): the same distance-field models, light, five-step shading and contour lines as the characters (core.py),
but with whole-picture maths so big canvases stay quick, plus layers that wrap every 960 px, relief-shaded grounds and stepped skies."""
import math, random, colorsys
import cv2
import numpy as np
from PIL import Image
from hd import thin
from core import Scene, V, norm, rx, ry, rz, LIGHT, shade_ramp, _lib, frame_from
W = 960
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def mixc(a, b, t): a, b = (hx(q) if isinstance(q, str) else q for q in (a, b)); return tuple(int(round(a[k] + (b[k] - a[k]) * t)) for k in range(3))
def hexc(c): return '#%02x%02x%02x' % tuple(int(v) for v in c)
class Mats:
    def __init__(s, **kw): s.l = [dict(c='#808080')]; s.n = {}; [s.add(k, v) for k, v in kw.items()]
    def add(s, k, v): s.n[k] = len(s.l); s.l.append(dict(c=v) if isinstance(v, str) else v); return s.n[k]
    def __call__(s, k): return s.n[k]
_c = lambda p: p if isinstance(p, np.ndarray) else np.array(p, float)
def rend(sc, mats, w, h, ax, ay, out=(15, 12, 20), ss=3, ink=.42, contrast=1.0):
    """model -> RGBA picture, 1 px = 1 screen px. out = colour of the one-pixel outline (None = no outline)"""
    mats = getattr(mats, 'l', mats); P = np.array(sc.P, np.float32); buf = np.zeros((h * ss, w * ss, 8), np.float32); _lib.render(P, len(P), w, h, ss, ax, ay, LIGHT.astype(np.float32), buf)
    B = buf.reshape(h, ss, w, ss, 8).transpose(0, 2, 1, 3, 4).reshape(h, w, ss * ss, 8); hit = B[..., 0] >= 0; key = np.where(hit, B[..., 1] * 64 + B[..., 0], -1).astype(int)
    f = hit.reshape(h, w, ss, ss).swapaxes(1, 2).reshape(h * ss, w * ss).astype(np.float32); cov = cv2.resize(cv2.GaussianBlur(f, (0, 0), .42 * ss), (w, h), interpolation=cv2.INTER_AREA); solid = (cov >= .47) & hit.any(-1); near4 = lambda s: sum(np.roll(np.roll(s, a, 0), c, 1).astype(int) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))); solid &= near4(solid) >= 1      # smooth edges, no stray pixels
    cnt = np.zeros(key.shape, int)
    for k in range(ss * ss): cnt[..., k] = np.where(hit[..., k], (key == key[..., k:k + 1]).sum(-1), 0)
    q = np.take_along_axis(key, cnt.argmax(-1)[..., None], -1)[..., 0]; mat = np.where(solid, q % 64, -1); grp = np.where(solid, q // 64, -1); same = (key == q[..., None]) & hit; n_ = np.maximum(same.sum(-1), 1)
    dep = np.where(solid, (B[..., 2] * same).sum(-1) / n_, 1e6); nr = (B[..., 3:6] * same[..., None]).sum(2); nr /= np.linalg.norm(nr, axis=-1, keepdims=True) + 1e-6; sh = (B[..., 6] * same).sum(-1) / n_ > .5
    ao = np.zeros((h, w)); f1 = solid.astype(np.float32); d0 = np.where(solid, dep, 0).astype(np.float32)
    for sg, k in ((1.8, .04), (5.0, .016)): b_ = cv2.GaussianBlur(d0, (0, 0), sg) / (cv2.GaussianBlur(f1, (0, 0), sg) + 1e-3); ao += np.clip((d0 - b_) * k, 0, .20)      # soft shade where one thing stands behind another
    dl = nr @ LIGHT; val = dl - .62 * sh * np.clip(.4 + dl, 0, 1) - ao; band = np.digitize(val, [-.28, .16, .66, .90]); R = lambda a, dy, dx: np.roll(np.roll(a, dy, 0), dx, 1); N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for _ in range(3):      # no single-pixel speckle
        eq = [(R(mat, *d) == mat) & (R(grp, *d) == grp) for d in N4]; bs = [R(band, *d) for d in N4]; k = sum(e.astype(int) for e in eq); own = sum((e & (b == band)).astype(int) for e, b in zip(eq, bs)); av = sum(np.where(e, b, 0) for e, b in zip(eq, bs)) / np.maximum(k, 1); band = np.where(solid & (k >= 3) & (own == 0), np.rint(av).astype(int), band)
    ramps = np.array([[hx(c) for c in m['ramp']] if 'ramp' in m else shade_ramp(m['c']) for m in mats], float); mid = ramps[:, 2:3]; ramps = mid + (ramps - mid) * contrast
    flat = np.array([m.get('flat', False) for m in mats]); band = np.where(flat[mat], 2, band); col = ramps[mat, band]
    for groups, fn in sc.tex:
        ys, xs = np.where(np.isin(grp, list(groups)))
        if not len(ys): continue
        iV = sc.VM.T; p = np.stack([xs + .5 - ax, ay - ys - .5, dep[ys, xs]], 1); wp = ((p - sc.V0 @ sc.GT) @ iV.T) / sc.S; v = np.asarray(fn(wp, nr[ys, xs] @ iV.T, mat[ys, xs])); b = band[ys, xs]; m = mat[ys, xs]
        c = col[ys, xs]; c = np.where((v == -1)[:, None], ramps[m, np.maximum(b - 1, 0)], c); c = np.where((v == -2)[:, None], ramps[m, 0] * .6, c); c = np.where((v == -3)[:, None], ramps[m, np.minimum(b + 1, 4)], c); c = np.where((v > 0)[:, None], ramps[np.maximum(v, 0), np.where(flat[np.maximum(v, 0)], 2, b)], c); col[ys, xs] = c
    line = np.zeros((h, w), bool); slope = np.hypot(nr[..., 0], nr[..., 1]) / (np.abs(nr[..., 2]) + .05)      # a surface seen almost edge-on is not a step
    for d in N4:
        o = R(solid, *d) & solid; dz = dep - R(dep, *d); line |= o & (((R(grp, *d) != grp) & (dz > .9)) | (dz > 6 + 1.6 * slope))
    near = sum(R(line, j, i).astype(int) for j in (-1, 0, 1) for i in (-1, 0, 1)) - 1; line = thin(line & (near > 1)); col = np.where((line & ~flat[mat])[..., None], ramps[mat, 0] * ink, col)
    img = np.zeros((h, w, 4), np.uint8); img[..., :3] = np.clip(col, 0, 255); img[..., 3] = np.where(solid, 255, 0); img[~solid] = 0
    fr = lambda p: (lambda q: (q[0] + ax, ay - q[1], q[2]))(sc.pt(p))
    for f in sc.decals: f(img, mat, grp, dep, fr, line)
    th = getattr(sc, 'thin', None)      # v73: groups that are fire: see-through, and no dark line round them
    if th: a_ = np.select([grp == g for g in th], list(th.values()), 255); img[..., 3] = np.where(solid, a_, 0)
    if out is not None:
        a = img[..., 3] == 255 if th else img[..., 3] > 0; o = a.copy(); o[1:] |= a[:-1]; o[:-1] |= a[1:]; o[:, 1:] |= a[:, :-1]; o[:, :-1] |= a[:, 1:]; img[o & (img[..., 3] == 0)] = (*out, 255)
    return Image.fromarray(img, 'RGBA')

# ---- pictures ---------------------------------------------------------------------------------------------------------------------------------------------------
class Layer:
    """a 960 px wide strip whose left and right edges join up"""
    def __init__(s, h, bg=None): s.im = Image.new('RGBA', (W, h), bg or (0, 0, 0, 0))
    def put(s, im, x, y):
        x = int(round(x)) % W; y = int(round(y))
        for o in (-W, 0, W):
            if x + o < W and x + o + im.width > 0:
                cx, cy = max(0, -(x + o)), max(0, -y); c = im.crop((cx, cy, im.width, im.height))
                if c.width and c.height: s.im.alpha_composite(c, (max(0, x + o), max(0, y)))
    def fog(s, col, y0, y1, amt, steps=5):
        """haze lying on the ground in stepped bands, only over what is already drawn"""
        a = np.array(s.im).astype(float); c = np.array(hx(col) if isinstance(col, str) else col, float)
        for y in range(max(0, y0), min(a.shape[0], y1)): t = math.ceil((y - y0) / (y1 - y0) * steps) / steps * amt; a[y, :, :3] += (c - a[y, :, :3]) * t
        s.im = Image.fromarray(a.astype(np.uint8), 'RGBA')
def tint(im, col, amt, dark=1.0):
    a = np.array(im).astype(float); c = np.array(hx(col) if isinstance(col, str) else col, float); a[..., :3] = a[..., :3] * dark * (1 - amt) + c * amt; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
def sky(cols, h=300, n=30, soft=0):
    """stepped sky: many thin flat bands of colour"""
    Y, X = np.mgrid[0:h, 0:W]; t = Y / h * n; d = (BAY[Y % 4, X % 4] - .5) * soft; k = np.clip(np.floor(t + d), 0, n - 1) / (n - 1) * (len(cols) - 1); i = np.minimum(k.astype(int), len(cols) - 2); f = (k - i)[..., None]
    C = np.array([hx(c) for c in cols], float); a = np.full((h, W, 4), 255, np.uint8); a[..., :3] = C[i] + (C[i + 1] - C[i]) * f; l = Layer(h); l.im = Image.fromarray(a, 'RGBA'); return l
def glow(l, x, y, rings, squash=1.0):
    """light around a lamp or the moon: a few flat translucent rings"""
    a = np.array(l.im).astype(float); Y, X = np.mgrid[0:a.shape[0], 0:W]; dx = np.abs(X + .5 - x) % W; dx = np.minimum(dx, W - dx); d = np.hypot(dx, (Y + .5 - y) / squash)
    for r, c, k in rings: m = (d < r) & (a[..., 3] > 0); a[m, :3] += (np.array(hx(c), float) - a[m, :3]) * k
    l.im = Image.fromarray(a.astype(np.uint8), 'RGBA')
def stars(l, rnd, n, ymax, cols):
    l.im = l.im.copy()
    for _ in range(n):
        x, y = rnd.randrange(W), int(rnd.random() ** 1.4 * ymax); l.im.putpixel((x, y), (*hx(rnd.choice(cols)), 255))

# ---- noise that repeats every 960 px, and grounds --------------------------------------------------------------------------------------------------------------
def noise(X, Y, cell, seed):
    """smooth value noise, 0..1; the pattern repeats every 960 in X"""
    n = max(1, round(W / cell)); u, v = X / W * n, Y / cell; g = np.random.RandomState(seed).rand(400, n); i, j = np.floor(u).astype(int), np.floor(v).astype(int); f, k = u - i, v - j; f, k = f * f * (3 - 2 * f), k * k * (3 - 2 * k); a = lambda jj, ii: g[jj % 400, ii % n]
    return (a(j, i) * (1 - f) + a(j, i + 1) * f) * (1 - k) + (a(j + 1, i) * (1 - f) + a(j + 1, i + 1) * f) * k
def fbm(X, Y, cell, seed, o=4): return sum(noise(X, Y, cell / 2 ** i, seed + i * 7) / 2 ** i for i in range(o)) / sum(1 / 2 ** i for i in range(o))
def cells(X, Y, cell, seed, jit=.8):
    """cracked plates: (distance to the nearest plate edge, plate number)"""
    n = max(1, round(W / cell)); s = W / n; r = np.random.RandomState(seed).rand(400, n, 2); i, j = np.floor(X / s).astype(int), np.floor(Y / s).astype(int); ds, idn = [], []
    for b in (-1, 0, 1):
        for a in (-1, 0, 1): ii, jj = i + a, j + b; q = r[jj % 400, ii % n]; ds.append(np.hypot((ii + .5 + (q[..., 0] - .5) * jit) * s - X, (jj + .5 + (q[..., 1] - .5) * jit) * s - Y)); idn.append((jj % 400) * n + ii % n)
    D = np.stack(ds); I = np.stack(idn); o = np.argsort(D, 0); d0, d1 = np.take_along_axis(D, o[:1], 0)[0], np.take_along_axis(D, o[1:2], 0)[0]; return (d1 - d0) / 2, np.take_along_axis(I, o[:1], 0)[0]
SQ = 2.5      # how far one screen row reaches into the depth of the ground
def floor_xy(h=240): Y, X = np.mgrid[0:h, 0:W].astype(float); return X, Y * SQ
CALM = [1.0, 1.0]      # (set by stages.py)
def relief(Hm, M, mats, rough=1.0, near=.72, contrast=.62, shade=None, lines=None):
    """height map -> shaded ground with the same light and five steps as the models. M = material number per pixel; near = brightness at the bottom of the screen"""
    gx = (np.roll(Hm, -1, 1) - np.roll(Hm, 1, 1)) / 2; gy = np.gradient(Hm, axis=0) / SQ; n = np.stack([-gx * rough, np.ones_like(gx), gy * rough], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); val = n @ LIGHT
    band = np.digitize(val, [.30, .56, .80, .93]); R = lambda a, dy, dx: np.roll(np.roll(a, dy, 0), dx, 1); N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
    if shade is not None: band = np.clip(band + shade, 0, 4)
    for _ in range(2): eq = sum((R(band, *d) == band).astype(int) for d in N4); av = sum(R(band, *d) for d in N4) / 4; band = np.where(eq == 0, np.rint(av).astype(int), band)
    ramps = np.array([[hx(c) for c in m['ramp']] if 'ramp' in m else shade_ramp(m['c']) for m in mats.l], float); flat = np.array([m.get('flat', False) for m in mats.l]); mid = ramps[:, 2:3].copy()
    if CALM[0] < 1:      # v73, a quieter floor: every material moves towards the average one, and light and shadow lie closer together. (The average is worked out once, so that the pictures of a moving floor stay alike)
        if not hasattr(mats, 'avg'): c_ = np.bincount(M.ravel(), minlength=len(flat)) * ~flat; mats.avg = (mid[:, 0] * c_[:, None]).sum(0) / max(1, c_.sum())
        mid[~flat] = mats.avg + (mid[~flat] - mats.avg) * CALM[0]; contrast *= CALM[1]
    ramps = mid + (ramps - ramps[:, 2:3]) * contrast
    col = ramps[M, np.where(flat[M], 2, band)]; e = np.zeros(M.shape, bool)
    for d in ((1, 0), (0, 1)): e |= (R(M, *d) != M)
    if lines is not None: col = np.where((e & lines)[..., None], ramps[M, 0] * .7, col)
    h = M.shape[0]; k = 1 - (1 - near) * np.floor(np.linspace(0, 6.99, h)) / 6; col = np.where(flat[M][..., None], col, col * k[:, None, None]); a = np.full((*M.shape, 4), 255, np.uint8); a[..., :3] = np.clip(col, 0, 255); l = Layer(h); l.im = Image.fromarray(a, 'RGBA'); return l
def drop(l, im, x, y, ax, ay, sh=0, a=95):
    """stands a small model on the ground: soft-edged shadow ellipse, then the model with its foot at (x, y)"""
    if sh:
        w, h = int(sh * 2 + 2), max(3, int(sh * .56 + 2)); Y, X = np.mgrid[0:h, 0:w]; m = ((X + .5 - w / 2) / (w / 2)) ** 2 + ((Y + .5 - h / 2) / (h / 2)) ** 2 <= 1; s = np.zeros((h, w, 4), np.uint8); s[m] = (6, 5, 10, a); l.put(Image.fromarray(s, 'RGBA'), x - w / 2, y - h / 2)
    l.put(im, x - ax, y - ay)
def sheet(frames):
    """frames side by side, folded into rows so no sheet is wider than phones like"""
    w, h = frames[0].size; c = cols_(frames); o = Image.new('RGBA', (w * c, h * math.ceil(len(frames) / c))); [o.paste(f, (i % c * w, i // c * h)) for i, f in enumerate(frames)]; return o
def cols_(frames): return max(1, min(len(frames), 2048 // frames[0].width))
def trim(frames, ax, ay):
    """crops a set of frames to what is drawn, keeping them lined up; returns (frames, ax, ay)"""
    bb = [f.getbbox() for f in frames if f.getbbox()]; x0, y0, x1, y1 = min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb); return [f.crop((x0, y0, x1, y1)) for f in frames], ax - x0, ay - y0
