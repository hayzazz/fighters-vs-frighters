"""The Blender models of the Fighters, drawn by the method of the older sprites: not an imitation, but hd.pixels itself. Blender only takes the place of the old ray caster (sdf.cpp): it says for every fine pixel
which part lies there, of what stuff it is, how deep it lies, where it faces and whether it lies in shadow. Light, contact shadows, rim, three flat tones, lines, outline and faces are those of hd.py."""
import json, types
import numpy as np
from PIL import Image
import hd, alienpix as A
HAIR = {'jhair', 'nhair', 'jogrey', 'gmane', 'rhair', 'shair', 'khair', 'uhair', 'qgrey', 'dhr', 'ehair', 'phair'}
def far_parts(ob, hit, z, L, S, ax, ay):
    """the parts that belong to the arm and the leg on the far side: the older sprites draw them a little darker. L = [x, y, z, x, y, z, radius] as the camera sees them"""
    ys, xs = np.where(hit); P = np.stack([(xs + .5) / S - ax, ay - (ys + .5) / S, 900 - z[ys, xs]], 1); o = ob[ys, xs]; near = np.zeros(len(P), bool)
    for *a, r in L: a = np.array(a); p, d = a[:3], a[3:] - a[:3]; t = np.clip((P - p) @ d / (d @ d + 1e-6), 0, 1); near |= np.linalg.norm(P - p - t[:, None] * d, axis=1) < r
    n = np.bincount(o); k = np.bincount(o, near.astype(float), len(n)); return {int(i) for i in np.where(n > 12)[0] if k[i] > .8 * n[i]}
def runs(m, n):
    """only connected pieces of at least n pixels"""
    import cv2; c = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8); return (c[2][:, 4] >= n)[c[1]] & m
def sh_(a, dy, dx): return np.roll(np.roll(a, dy, 0), dx, 1)
def tone_of(img, T, MF):
    """which of the three tones a pixel has"""
    return np.abs(img[..., None, :3].astype(float) - T[np.maximum(MF, 0)]).sum(-1).argmin(-1)
def strands(img, MF, GF, dp, IF, T, lid, hair, full=False):
    """the locks of the model show in the hair: a tone darker where one lies under the next, a tone lighter along the edge of some of them. Only lines of some length, no single specks"""
    m = np.isin(MF, hair) & (GF >= 900) & ~IF & (img[..., 3] == 255); t = tone_of(img, T, MF); L = np.zeros(m.shape, bool)
    for dy, dx in ((0, 1), (1, 0)): d = m & sh_(m, dy, dx) & (lid != sh_(lid, dy, dx)); far = dp >= sh_(dp, dy, dx); L |= d & far; L |= sh_(d & ~far, -dy, -dx) & m
    L = hd.thin(L)
    if not full: L &= ~(sh_(L, 0, 2) | sh_(L, 0, 1) & sh_(L, 1, 0))
    L = runs(L, 5); hi = runs(sh_(L, 0, -1) & m & ~L & (lid % 5 < 3) & (t > 0), 3); D_ = T[np.maximum(MF, 0)]
    for y, x in zip(*np.where(L)): q = D_[y, x]; img[y, x, :3] = np.clip(np.rint(q[t[y, x] - 1] if t[y, x] else q[0] * .74), 0, 255)
    for y, x in zip(*np.where(hi)): img[y, x, :3] = np.clip(np.rint(D_[y, x][min(2, t[y, x] + 1)]), 0, 255)
def beard(img, MF, GF, F, IF, T, hair, X0, Y0):
    """short strokes in a beard, fixed to the face"""
    m = np.isin(MF, hair) & (GF == F) & ~IF; t = tone_of(img, T, MF)
    for y, x in zip(*np.where(m)):
        v = y - Y0; u = x - X0 + v // 4; k = u * 7 % 10; q = T[MF[y, x]]; o = (v + u * 3) % 7
        if k in (0, 5) and o < 5: img[y, x, :3] = np.clip(np.rint(q[t[y, x] - 1] if t[y, x] else q[0] * .76), 0, 255)
        elif k in (2, 7) and o < 3 and t[y, x] < 2: img[y, x, :3] = np.rint(q[t[y, x] + 1])
def flesh_(img, MF, GF, F, IF, q, skin, X0, Y0, nx, ny, mx, my, f):
    """the planes of a face: shadow under hair and hat, on the cheek by the hair, under the cheekbone and along the jaw; light on forehead, cheekbone, chin"""
    on = (MF == skin) & (GF == F) & ~IF; a = img[..., 3] == 255; oth = a & ~(GF == F); s, b, l = q; mid = s * .45 + b * .55; H, W = on.shape; Y, X = np.mgrid[:H, :W]; c = np.tile(b, (H, W, 1)); el = lambda x, y, rx, ry: ((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2 < 1
    c[el(X0 + 5, Y0 - 7, 4.6, 2.3)] = l; c[el(X0 - .5, Y0 + 5, 3.1, 1.5)] = b if f.get('blush') else l; c[el(mx + .5, my + 3.4, 2.1, 1.2)] = l
    w = lambda k: sum(sh_(on, 0, j).astype(int) for j in range(1, k + 1)) < k      # fewer than k pixels of skin to the left
    low = Y > Y0 + 2; c[w(3) & low] = mid; c[w(1)] = mid; c[w(2) & (Y > Y0 + 4)] = s
    c[(~sh_(on, 0, -1)) & low] = mid; up = sh_(oth, 1, 0); c[sh_(up, 1, 0) & on] = mid; c[up] = s
    dn = lambda k: ~sh_(on, -k, 0); c[dn(2) & (Y > my)] = mid; c[dn(1) & (Y > my - 1)] = s
    c[el(nx + 2.2, ny - 3, 1.1, 2.2)] = mid      # the far side of the nose
    img[on, :3] = np.clip(np.rint(c[on]), 0, 255)
    if f.get('blush'): m = on & el(X0 - .5, Y0 + 5, 2.1, .9); img[m, :3] = np.rint(img[m, :3] * .88 + np.array((236, 110, 104)) * .12)
def pixels(D, face, W, H, ax, ay):
    S = A.SS; h, w = H * S, W * S; cut = lambda a: a[:h, :w]; M = ['', *map(str, D['mats'])]; ma, ob, z = cut(D['ma']).astype(int), cut(D['ob']).astype(int), cut(D['z']).astype(float); mk = json.loads(str(D['mark'])); F = mk.get('face', -5); hit = ma > 0
    if face and 'en' in mk: b_ = [i for i, m in enumerate(M) if m.startswith(A.FACEPART) or m.endswith('brow')]; ma = np.where((ob == F) & np.isin(ma, b_), M.index(face.get('sk', 'sk')), ma)
    else: face = None
    far = far_parts(ob, hit, z, mk.get('far', []), S, ax, ay) - {F}; name = [m.rstrip('*') for m in M]; fam = [m.rstrip('0123456789') for m in name]
    lid = ob[S // 2::S, S // 2::S].copy()
    for i, f in enumerate(sorted(HAIR)):      # all locks of his hair are one part, as on the older models
        u = [k for k, m in enumerate(fam) if m == f]
        if u: ob = np.where(np.isin(ma, u) & (ob != F), 900 + i, ob)
    use = [k for k in np.unique(ma) if k]; ix = np.zeros(len(M), int); ix[use] = range(len(use)); assert len(use) < 64
    mats = [dict(n=name[k], c=A.COL.get(name[k], '#808080'), flat=M[k].endswith('*'), sh=.42 if name[k] in A.SKINS else .62, w=2.2 if name[k].startswith(('tooth', 'eye')) else 1.0, **({'ramp': ['#%02x%02x%02x' % tuple(c) for c in A.RAMP[name[k]]]} if name[k] in A.RAMP else {})) for k in use]
    n = D['n'][:h, :w].astype(float) * (1, 1, -1); dl = n @ hd.LIGHT; sh = (cut(D['lit']).astype(float) < .30) & (dl > .2)
    buf = np.zeros((h, w, 8), np.float32); buf[..., 0] = np.where(hit, ix[ma], -1); buf[..., 1] = ob; buf[..., 2] = np.where(hit, z * S, 1e6); buf[..., 3:6] = np.where(hit[..., None], n, 0); buf[..., 6] = sh & hit
    sc = types.SimpleNamespace(P=[[0, 0, 0, 0, 0, *[0] * 19, W / 2 - ax, ay - H / 2, 0, max(W, H)]], lines=[], hd=[], px=[], tex=[], under=[], over=[], V0=np.eye(3), VM=np.eye(3), GT=np.zeros(3), S=1.0, faces={F} if face else set(), far=far, pt=lambda p: p)
    hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)); T = hd.lift(hd.three(np.array([[hx(c) for c in m['ramp']] if 'ramp' in m else hd.shade_ramp(m['c']) for m in mats], float)))[:, 1:4]; hair = [k for k, m in enumerate(mats) if m['n'].rstrip('0123456789') in HAIR]; nm = [m['n'] for m in mats]
    def paint(img, MF, GF, dp, fr, IF):
        strands(img, MF, GF, dp, IF, T, lid, hair, bool(face and face.get('strands')))
        if 'jshld' in nm:      # hair never melts into the plates on his shoulder
            p = MF == nm.index('jshld'); h_ = np.isin(MF, hair); m = p & (sh_(h_, 1, 0) | sh_(h_, 0, -1) | sh_(h_, 0, 1)); img[m, :3] = (26, 14, 16)
        if face:
            P = lambda k: (mk[k][0] + ax, ay - mk[k][1]); X0, Y0 = map(round, P('en')); flesh_(img, MF, GF, F, IF, T[nm.index(face.get('sk', 'sk'))], nm.index(face.get('sk', 'sk')), X0, Y0, *P('no'), *P('mo'), face); beard(img, MF, GF, F, IF, T, hair, X0, Y0)
            if 'umask' in nm:      # no skin below the upper edge of the mask
                Y, X = np.mgrid[:H, :W]; img[(MF == nm.index(face.get('sk', 'sk'))) & (GF == F) & ~IF & (Y > Y0 + 3) & (X > X0 - 10), :3] = np.rint(T[nm.index('umask')][1])
            A.stamp(img, (GF == F) & ~IF, D, face, ax, ay)
    sc.px.append(paint)
    class Lib:      # Blender in the place of the ray caster
        def render(s, Q, n_, w_, h_, *a): a[-1][:] = buf[:h_, :w_]
    was = hd._lib; hd._lib = Lib()
    try: return hd.pixels(sc, mats, W, H, ax, ay, R=S)
    finally: hd._lib = was
