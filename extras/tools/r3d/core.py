"""3D -> pixel sprite pipeline. Scene builds primitives in WORLD space (X forward, Y up, Z = the character's left = far side); 1 unit = 1 sprite pixel."""
import ctypes, math, os, colorsys
import numpy as np
from PIL import Image
def hk(i): return float(np.interp(i, (0, 1, 2, 3), (1, .8, .5, .2)))      # how hard a blow still shows, over the four pictures of being hurt
_lib = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sdf.so'))
_f = np.ctypeslib.ndpointer(np.float32, flags='C')
_lib.depths.argtypes = _lib.render.argtypes = [_f, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_float, ctypes.c_float, _f, _f]
_lib.surfaces.argtypes = [_f, *[ctypes.c_int] * 3, *[ctypes.c_float] * 4, *[_f] * 4]
V = lambda *a: np.array(a, float)
def seq(L, i):
    """the i-th entry of a list, i may lie between two (after the last one comes the first again: rows that repeat need that, the others never ask for it)"""
    a = int(i); t = i - a; A = L[a % len(L)]; B = L[(a + 1) % len(L)]; f = lambda x, y: type(x)(f(u, v) for u, v in zip(x, y)) if isinstance(x, (tuple, list)) else x if isinstance(x, (str, bool)) or x is None or y is None else x + (y - x) * t
    return A if t < 1e-6 else f(A, B)
def norm(v): return v / (np.linalg.norm(v) + 1e-9)
def rx(a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
YAW, PITCH = 38, 9
def view_matrix(yaw=YAW, pitch=PITCH):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); A = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch)); return np.array([[1, 0, 0], [0, c, s], [0, -s, c]]) @ A
def frame_from(d, up):
    """rotation whose columns are (d, up', side)"""
    d = norm(d); u = norm(up - d * np.dot(up, d)); return np.stack([d, u, np.cross(d, u)], 1)
def ik(a, b, l1, l2, pole):
    """two-bone solve: returns (joint, reachable end)"""
    v = b - a; L = np.linalg.norm(v); d = v / (L + 1e-9); L = min(max(L, abs(l1 - l2) + .5), (l1 + l2) * .985); e = a + d * L
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); p = norm(pole - d * np.dot(pole, d)); return a + d * x + p * h, e

class Scene:
    def __init__(s, S=1.0, yaw=YAW, pitch=PITCH):
        s.P = []; s.g = 0; s.V0 = view_matrix(yaw, pitch); s.S = S; s.k = 0; s.lines = []; s.decals = []; s.hd = []; s.px = []; s.tex = []; s.under = []; s.over = []; s.place(np.eye(3), V(0, 0, 0))
    def place(s, R, t): s.GR, s.GT = R, t; s.VM = s.V0 @ R          # whole-body rotation (falls, dives) and offset
    def pt(s, p): return s.V0 @ (s.GR @ (np.asarray(p, float) * s.S) + s.GT)
    def group(s, k=0): s.g += 1; s.k = k; return s.g
    def _add(s, t, m, data, c, r, op=0, k=None):
        a = np.zeros(28, np.float32); a[:5] = [t, s.g, m, op, s.k if k is None else k]; a[5:5 + len(data)] = data; a[4] *= s.S; a[24:27] = s.pt(c); a[27] = r * s.S + a[4] * .5; s.P.append(a)
    def ell(s, m, c, r, R=np.eye(3), op=0, k=None): s._add(0, m, [*s.pt(c), *(s.VM @ R).T.ravel(), *(np.array(r) * s.S)], c, max(r), op, k)
    def box(s, m, c, h, R=np.eye(3), rd=.5, op=0, k=None): s._add(2, m, [*s.pt(c), *(s.VM @ R).T.ravel(), *(np.array(h) * s.S), rd * s.S], c, float(np.linalg.norm(h)), op, k)
    def cone(s, m, a, b, r1, r2=None, k=None):
        r2 = r1 if r2 is None else r2; s._add(1, m, [*s.pt(a), *s.pt(b), r1 * s.S, r2 * s.S], (a + b) / 2, np.linalg.norm(b - a) / 2 + max(r1, r2), 0, k)
    def chain(s, m, pts, rs):
        for i in range(len(pts) - 1): s.cone(m, pts[i], pts[i + 1], rs[i], rs[i + 1])
    def tri(s, m, a, b, c, th=.5):
        q = (a + b + c) / 3; s._add(3, m, [*s.pt(a), *s.pt(b), *s.pt(c), th * s.S], q, max(np.linalg.norm(x - q) for x in (a, b, c)) + th)
    def shift(s, groups, dz):
        """move whole parts nearer to (dz < 0) or farther from the camera. The view is orthographic, so nothing changes in the picture except what covers what"""
        for a in s.P:
            if int(a[1]) in groups:
                for i in {0: (7,), 2: (7,), 1: (7, 10), 3: (7, 10, 13)}[int(a[0])] + (26,): a[i] += dz
    def depth(s, groups, W, H, ax, ay):
        P = [q for q in s.P if int(q[1]) in groups]
        if not P: return np.full((H, W), np.nan)
        P = np.array(P, np.float32); buf = np.zeros((H, W, 8), np.float32); _lib.depths(P, len(P), W, H, 1, ax, ay, LIGHT.astype(np.float32), buf); return np.where(buf[..., 0] >= 0, buf[..., 2], np.nan)
    def ring(s, m, c, ax, r, t): s.ell(m, c, (t, r, r), frame_from(ax, V(.3, .2, 1) if abs(norm(ax)[2]) < .8 else V(0, 1, 0)))
    def web(s, m, wr, A, B, sag=.2, th=.6, n=8):
        """the skin of a wing between two fingers that end in A and B: its edge hangs in a smooth curve towards the wrist"""
        A, B, wr = (np.asarray(q, float) for q in (A, B, wr)); C = (A + B) / 2; C = C + (wr - C) * min(.9, sag * 2.1); p = [A * (1 - t) ** 2 + C * 2 * t * (1 - t) + B * t * t for t in np.linspace(0, 1, n + 1)]
        for a, b in zip(p, p[1:]): s.tri(m, wr, a, b, th)
    def finger(s, m, a, b, r1, r2, bow=.10, up=None, n=6):
        """a wing bone: never quite straight"""
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; u = V(0, 1, 0) if up is None else up; u = u - d * (u @ d) / (d @ d + 1e-6); u = u / (np.linalg.norm(u) + 1e-6); L = np.linalg.norm(d); s.chain(m, [a + d * t + u * L * bow * math.sin(math.pi * t) for t in np.linspace(0, 1, n + 1)], [r1 + (r2 - r1) * t for t in np.linspace(0, 1, n + 1)])
    def quad(s, m, a, b, c, d, th=.5): s.tri(m, a, b, c, th); s.tri(m, a, c, d, th)

LIGHT = norm(V(-.50, .72, -.62))
def shade_ramp(hexc):
    r, g, b = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]; h, l, sa = colorsys.rgb_to_hls(r, g, b); out = []
    for f, dh in ((.44, .045), (.70, .02), (1.0, 0), (1.27, -.012), (1.55, -.02)):       # shadows drift cool, lights drift warm
        hh = h + (dh if .12 < h < .6 else -dh * .6); L = l * f if f <= 1 else l + (1 - l) * (f - 1) * .55
        out.append([int(round(255 * c)) for c in colorsys.hls_to_rgb(hh % 1, min(1, L), min(1, sa * (1.08 if f < 1 else 1)))])
    return out
OUT = (13, 11, 17)

def render(sc, mats, W, H, ax, ay, ss=4, want_grp=False):
    """mats: list of dict(c=hex, flat=bool, spec=bool). returns an RGBA image, 1 px = 1 unit"""
    P = np.array(sc.P, np.float32); buf = np.zeros((H * ss, W * ss, 8), np.float32); _lib.render(P, len(P), W, H, ss, ax, ay, LIGHT.astype(np.float32), buf)
    B = buf.reshape(H, ss, W, ss, 8).transpose(0, 2, 1, 3, 4).reshape(H, W, ss * ss, 8); hit = B[..., 0] >= 0; cov = hit.mean(-1)
    key = np.where(hit, B[..., 1] * 64 + B[..., 0], -1).astype(int); img = np.zeros((H, W, 4), np.uint8); mat = np.full((H, W), -1); grp = np.full((H, W), -1); dep = np.full((H, W), 1e6); val = np.zeros((H, W)); nrm = np.zeros((H, W, 3))
    for y, x in zip(*np.where(cov >= .42)):
        kk = key[y, x]; u, c = np.unique(kk[kk >= 0], return_counts=True)
        w = c * np.array([mats[int(q) % 64].get('w', 1.0) for q in u]); q = u[np.argmax(w)]; s = B[y, x][kk == q]
        mat[y, x] = q % 64; grp[y, x] = q // 64; dep[y, x] = s[:, 2].mean(); n = s[:, 3:6].mean(0); n /= np.linalg.norm(n) + 1e-6; nrm[y, x] = n
        val[y, x] = n @ LIGHT - mats[q % 64].get('sh', .62) * (s[:, 6].mean() > .5) * max(.0, min(1, .4 + n @ LIGHT))
    solid = mat >= 0; band = np.digitize(val, [-.28, .16, .66, .90])
    # remove single-pixel speckle in the shading
    for _ in range(2):
        nb = band.copy()
        for y, x in zip(*np.where(solid)):
            v = [band[j, i] for j, i in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)) if 0 <= j < H and 0 <= i < W and mat[j, i] == mat[y, x] and grp[j, i] == grp[y, x]]
            if len(v) >= 3 and band[y, x] not in v: nb[y, x] = sorted(v)[len(v) // 2]
        band = nb
    ramps = [[[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in m['ramp']] if 'ramp' in m else shade_ramp(m['c']) for m in mats]
    for y, x in zip(*np.where(solid)):
        m = mats[mat[y, x]]; img[y, x] = (*ramps[mat[y, x]][2 if m.get('flat') else band[y, x]], 255)
    iVM = sc.VM.T
    for groups, fn in sc.tex:
        ys, xs = np.where(np.isin(grp, list(groups)))
        if len(ys) == 0: continue
        q = np.stack([xs + .5 - ax, ay - ys - .5, dep[ys, xs]], 1); wp = ((q - sc.V0 @ sc.GT) @ iVM.T) / sc.S; res = fn(wp, nrm[ys, xs] @ iVM.T)
        for y, x, v in zip(ys, xs, res):
            if v == -1: img[y, x, :3] = ramps[mat[y, x]][max(0, band[y, x] - 1)]
            elif v == -3: img[y, x, :3] = ramps[mat[y, x]][min(4, band[y, x] + 1)]
            elif v == -2: img[y, x, :3] = [int(c * .55) for c in ramps[mat[y, x]][0]]
            elif v > 0: img[y, x, :3] = ramps[v][band[y, x]]
    # inner contour lines: drawn on the farther surface where another part passes in front of it
    ink = np.zeros((H, W), bool)
    for y, x in zip(*np.where(solid)):
        for j, i in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= j < H and 0 <= i < W and solid[j, i]:
                dz = dep[y, x] - dep[j, i]
                if (grp[j, i] != grp[y, x] and dz > .9) or dz > 6: ink[y, x] = True
    pad = np.pad(ink, 1); near = sum(np.roll(np.roll(pad, j, 0), i, 1).astype(int) for j in (-1, 0, 1) for i in (-1, 0, 1))[1:-1, 1:-1] - 1; ink &= near > 1      # drop stray specks
    for y, x in zip(*np.where(ink)): img[y, x, :3] = [int(c * .34) for c in ramps[mat[y, x]][0]]
    fr = lambda p: (lambda q: (q[0] + ax, ay - q[1], q[2]))(sc.pt(p))
    for f in sc.decals: f(img, mat, grp, dep, fr, ink)
    for a, b, col in sc.lines:
        p, q = np.array(fr(a)), np.array(fr(b)); n = int(max(abs(q - p)[:2])) + 1
        for t in np.linspace(0, 1, n + 1):
            x, y, z = p + (q - p) * t; x, y = int(x), int(y)
            if 0 <= x < W and 0 <= y < H and (not solid[y, x] or z < dep[y, x]): img[y, x] = (*col, 255)
    a = img[..., 3] > 0; o = a.copy()
    o[1:] |= a[:-1]; o[:-1] |= a[1:]; o[:, 1:] |= a[:, :-1]; o[:, :-1] |= a[:, 1:]      # the outline is exactly one pixel wide everywhere
    if want_grp: return grp
    img[o & ~a] = (*OUT, 255); im = Image.fromarray(img, 'RGBA')
    if sc.under:
        u = Image.new('RGBA', im.size, (0, 0, 0, 0))
        for f in sc.under: u.alpha_composite(f(im.size, fr))
        u.alpha_composite(im); im = u
    for f in sc.over: im.alpha_composite(f(im.size, fr))
    return im


def disc(rings, at):
    """banded translucent glow: rings = [(radius, rgba)], drawn pixel-crisp. at = world point (or callable)"""
    def f(size, fr, q=1):
        a = np.zeros((size[1], size[0], 4), np.uint8); x, y, _ = fr(at); Y, X = np.mgrid[0:size[1], 0:size[0]]; d = np.hypot(X + .5 - x, Y + .5 - y)
        for r, c in rings: a[d < r * q] = c
        return Image.fromarray(a, 'RGBA')
    return f
