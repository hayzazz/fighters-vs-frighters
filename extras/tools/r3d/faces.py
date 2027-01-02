"""The faces of the Fighters (v111): a small head with a jaw, almond eyes full of colour, a nose of three pixels, a short mouth. Placed pixel by pixel.
FACES says who has one and what is different about it; everybody else keeps the face of cast.py and heads.py.
    head   slim (a small chin), strong (the corners of the jaw show) long or small (under a mask or a thick beard): see HEADS. head_v = in the other look
    lift   how far eyes and nose sit above the middle of the face, in degrees: a high hairline needs more, a mask less
    mouth  how far the mouth sits up, in degrees; with a beard it stays down in the beard
    brow   how many pixels thick the brows are
    bare   a little skin under the lower lip, in the middle of a full beard, and a mouth 1 pixel wider"""
import math
import cv2
import numpy as np
from core import *
FACES = dict(john=dict(head='strong', mouth=1, bare=True), jane=dict(mouth=8), jones=dict(head='long', mouth=2), jaggy=dict(head='strong', mouth=-9), jerome=dict(mouth=8), juno=dict(head='small', lift=8), jackson=dict(head='strong', mouth=5),
             jacques=dict(head='strong', lift=15, mouth=5, brow=2), jupiter=dict(head='strong', lift=16, mouth=5, brow=2), jasper=dict(head='long', mouth=4), jracula=dict(lift=12, mouth=7), jragon=dict(head='strong', head_v='small', mouth=3))
# slim: three balls, each smaller than the one before (where, how big). The others: half the width of the cheeks; then on each side: the corner of the jaw, where it meets the chin; how deep and how wide the chin is
HEADS = dict(slim=[((2.8, -3.6, 0), (11.4, 8.6, 11.0)), ((5.6, -8.4, 0), (7.2, 5.0, 6.8)), ((8.2, -11.6, 0), (3.6, 2.6, 3.0))], strong=(11.2, (-.6, -8.2, 8.5), (8.4, -13.2, 4.3), -13.8, 4.7), small=(11.0, (.4, -6.8, 7.4), (7.6, -10.6, 3.0), -11.0, 3.4), long=(10.6, (-.4, -8.0, 7.6), (8.6, -14.0, 3.0), -14.7, 3.7))
# D lash, d iris dark, c iris, h iris light, P pupil, W white, w white in shadow. An almond: a corner on each side, the upper lid higher than the lower one. The eye on our side, then the far one; the face looks to the right
EYES = (['..DDDDD.', '.DDdddDD', 'DWWdWdWD', '.WWcPcW.', '..wchc..'], ['.DDDD.', 'DDdddD', 'WdWdWD', 'WcPcW.', '.chc..'])
LARGE = (['...DDDDD...', '..DDDDDDDD.', '.DWddddddWD', 'DDWdWWPdWWD', '.WWcWPPcWWD', '..wccPPcww.', '...wchhcw..'], ['..DDDDD.', '.DDDDDDD', 'DWddddWD', 'WWdWWPdD', 'WWcWPPcD', '.wccPPc.', '..chhc..'])      # the portraits
# the portraits: narrow eyes under a heavy lid, the same size on the head as in the game
STERN = (['..DDDDDD.', '.DDDDDDDDD', 'DDWddPPddD', '.WWcPPhwD.', '..wcccw...'], ['.DDDDD.', 'DDDDDDDD', 'DWdPPddD', 'WcPPhwD.', '.cccw...'])
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
mix = lambda a, b, t: tuple(int(x + (y - x) * t) for x, y in zip(a, b))
def of(b): return b.st.get('newface') or FACES.get(b.st['id'])      # newface = the trainer of the tutorial, who is a John with another head
def scale(b): return b.k * b.st.get('hs', 1.0)
def tall(b): f = of(b); e = b.st.get('eyes'); return bool(f and e and e.get('soft'))
def ramp(b): sm = b.m.l[b.m('skin')]; return [hx(q) for q in sm['ramp']] if 'ramp' in sm else [tuple(int(v) for v in q) for q in shade_ramp(sm['c'])]
def head(b, mat, ears):
    s, hl, HR = b.s, b.hl, b.HR; h = b.st.get('hs', 1.0); M = b.m(mat); q = lambda x, y, z: hl(x * h, y * h, z * h); r = lambda *a: tuple(v * h for v in a); b.F = dict(hl=0, hollow=0, lip=0, gaunt=0)
    H = HEADS[b.st.get('variant') and of(b).get('head_v') or of(b).get('head', 'slim')]
    if isinstance(H, list):      # cheeks that run into the chin in one line, no corners: nothing on it catches a light of its own
        s.group(5.0); s.ell(M, q(-.6, 3.2, 0), r(14.6, 13.6, 13.8), HR)
        for c, e in H: s.ell(M, q(*c), r(*e), HR)
    else:
        cw, A, C, cy, cz = H; s.group(3.4); s.ell(M, q(-.6, 3.2, 0), r(14.6, 13.6, 13.8), HR); s.ell(M, q(3.0, -4.4, 0), r(11.3, 8.8, cw), HR)
        for z in (-1, 1): s.cone(M, q(A[0], A[1], A[2] * z), q(C[0], C[1], C[2] * z), 3.5 * h, 3.0 * h)
        s.ell(M, q(9.7, cy, 0), r(3.3, 2.8, cz), HR)
    b.face_groups.append(s.g); b.nose_g = s.g; s.group(); s.cone(M, hl(-2, -10 * h, 0), b.tl(0, 21, 0), 4.8, 5.2)
    if ears:
        for z in (-1, 1): s.group(); s.ell(M, q(-.8, -3.0, z * 13.3), r(2.6, 3.6, 1.7), HR)
    return h
def spot(b, fr, *at):
    """a place on the face in whole pixels. Everything is counted from the near eye: if eyes, nose and mouth were rounded each for itself, one of them would slip a pixel against the others from frame to frame"""
    lift = of(b).get('lift', 11); N, F = (fr(b.surf(w, -13 + lift)) for w in (-23, 22)); tilt = F[1] - N[1]; y0 = (N[1] + F[1]) / 2; x, y, _ = at if len(at) == 3 else fr(b.surf(*at))
    if len(at) == 2 and at[1] == -13 + lift and abs(tilt) < 1.6 * scale(b): y = y0      # (only a head that is really tilted has one eye higher than the other)
    return int(round(N[0])) + int(round(x - N[0])), int(round(y0)) + int(round(y - y0))
def nose(b, fr, put):
    if b.st.get('eyes') is None and b.st['id'] != 'jasper': return
    R = ramp(b); x, y = spot(b, fr, 1, -23 + of(b).get('lift', 11)); c = mix(R[0], (70, 26, 30) if R[0][0] >= R[0][1] else (10, 20, 24), .25)
    for i, j in ((1, -1), (0, 0), (1, 0)) if scale(b) < 1.12 else ((1, -2), (2, -1), (0, 0), (1, 0), (2, 0)): put(x + i, y + j, c)
def sculpt(b, img, mat, grp, fr, ink):
    """the portraits only: planes of light and shadow on bare skin, so that brow, nose, cheekbones and jaw stand out of the round head"""
    f = of(b) or {}; lift = f.get('lift', 11); skin = b.m('skin'); H, W = mat.shape; on = (mat == skin) & np.isin(grp, b.face_groups) & ~ink; k = np.ones((H, W))
    Y, X = np.mgrid[:H, :W] + .5
    def area(pts, v):
        P = [fr(b.surf(y, p))[:2] for y, p in pts]; inside = np.zeros((H, W), bool)
        for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]):
            if ay != by: inside ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
        k[inside] = v
    e, n, m = -13 + lift, -23 + lift, -37 + f.get('mouth', 0)
    for z in (-1, 1): area([(z * 38, e + 9), (z * 8, e + 6), (z * 8, e - 5), (z * 36, e - 7)], .84)      # the eye lies under the brow
    area([(-9, e + 4), (-1, e + 2), (-1, n - 1), (-11, n - 4)], .72)      # the side of the nose
    area([(0, e + 5), (6, e + 4), (7, n + 1), (1, n)], 1.16)      # its bridge
    area([(-11, n - 4), (10, n - 4), (4, n - 10), (-6, n - 10)], .68)      # the shadow under it
    area([(-9, m - 6), (11, m - 6), (7, m - 11), (-5, m - 11)], .78)      # under the lower lip
    area([(-5, m - 13), (8, m - 13), (6, m - 19), (-3, m - 19)], 1.10)      # chin
    # the cheeks: round like the face itself. A shade that follows the outline, wider on our side, gone again towards the eye; a soft hollow and a soft light on the cheekbone
    face = np.isin(grp, b.face_groups).astype(np.uint8); d = cv2.distanceTransform(face, cv2.DIST_L2, 5)
    eye = fr(b.surf(-23, e)); mid = fr(b.surf(4, n))[0]; low = np.clip((Y - eye[1] - 1) / 6, 0, 1); wide = np.where(X < mid, 5.5, 3.5)
    edge = np.clip((wide - d + .5) / wide, 0, 1) * low
    def blob(yaw, pit, rx, ry, turn):
        x, y = fr(b.surf(yaw, pit))[:2]; c, q = math.cos(turn), math.sin(turn); u = (X - x) * c + (Y - y) * q; v = (Y - y) * c - (X - x) * q
        return np.clip(1 - (u / rx) ** 2 - (v / ry) ** 2, 0, 1)
    soft = 1 - .24 * edge - .10 * blob(-36, (n + m) / 2, 6.0, 2.8, .6) + .10 * blob(-30, n + 2, 4.5, 2.6, .35)
    soft = 1 + np.rint((soft - 1) / .07) * .07      # (in clean steps, as pixel art is shaded)
    k = np.where(k == 1, soft, np.minimum(k, soft))
    t = img[..., :3].astype(float); lit = t + (np.array((255., 236, 205)) - t) * np.clip((k - 1) * 2, 0, 1)[..., None]; dark = t * np.clip(k[..., None] * np.array((1., .97, .98)), 0, 1)
    img[..., :3] = np.where((on & (k > 1))[..., None], lit, np.where((on & (k < 1))[..., None], dark, t))
# struck: a wince. The eyes are half shut, the upper lid dragged down and the lower one pushed up, only a slit of colour between
WINCE = (['.........', 'DDDD.....', 'DDDDDDDDD', '.WcPPcWD.', '..DDDDD..'], ['.......', '....DDD', 'DDDDDDD', 'WcPPcD.', '.DDDD..'])
def wince(X, Y, side, put, pal):
    pat = WINCE[side]; w = len(pat[0])
    for j, row in enumerate(pat):
        for i, q in enumerate(row):
            if q != '.': put(X - w // 2 + i, Y - 2 + j, pal[q], .6 if j == 4 else 1)
# the shape of the eyes, each Fighter's own: a few small changes made to the patterns above, so that it is the same at every size.
# John, Jragon and Jasper keep the plain almond.
SHAPES = dict(jane=('up', 'lash'), juno=('up', 'up', 'narrow', 'lash'), jerome=('flat', 'narrow'), jones=('droop',), jaggy=('round', 'up'), jracula=('long', 'up', 'narrow'),
              jacques=('droop', 'hooded'), jupiter=('long', 'hooded'), jackson=('round',))
def shape(pat, ops, side):
    """-> the new pattern and how many rows it grew upwards. The outer corner is on the left of the near eye (side 0) and on the right of the far one, so the far eye is turned round and back"""
    g = [list(r[::-1] if side else r) for r in pat]; top = 0
    for op in ops:
        w, h = len(g[0]), len(g); out = max(2, w // 3)
        if op == 'narrow': del g[h // 2]
        elif op == 'round': g.insert(h // 2, list(g[h // 2]))
        elif op == 'long':
            for r in g: r.insert(w // 2, r[w // 2])
        elif op == 'flat': g[0] = ['D' if c != '.' else '.' for c in g[1]]
        elif op == 'hooded':
            for i in range(w * 2 // 3):
                if g[1][i] != '.': g[1][i] = 'D'
        elif op == 'lash':
            i = next(i for i, c in enumerate(g[0]) if c == 'D') if 'D' in g[0] else 1; g = [['.'] + r for r in g]; g.insert(0, ['.'] * (w + 1)); g[0][i] = 'D'; top += 1
        else:      # up or droop: the outer third of the eye a row higher or lower
            g = [['.'] * w] + g + [['.'] * w]; d = -1 if op == 'up' else 1; col = [[r[i] for r in g] for i in range(out)]
            for i in range(out):
                for j in range(len(g)): g[j][i] = col[i][j - d] if 0 <= j - d < len(g) else '.'
            if any(c != '.' for c in g[0]): top += 1
            else: del g[0]
            if all(c == '.' for c in g[-1]): del g[-1]
    return [''.join(r[::-1] if side else r) for r in g], top
def eyes(b, fr, put):
    st, g, f = b.st, b.g, of(b); e = st['eyes']; col = hx(e.get('c', '#4a7c34')); D = (30, 20, 26); big = scale(b) >= 1.12; bc = hx(e.get('brow') or '#7c7e8a'); mad = max(g('angry'), e.get('mad', 0), .45 if st.get('portrait') else 0); sad = g('angry') < 0
    if st.get('portrait'): bc = mix(bc, D, .3)
    pal = dict(D=D, W=(250, 246, 240), w=(206, 196, 204), c=col, d=mix(col, (16, 10, 24), .5), h=mix(col, (255, 255, 225), .42), P=(24, 16, 26))
    for side, yaw in enumerate((-23, 22)):
        X, Y = spot(b, fr, yaw, -13 + f.get('lift', 11)); pat = (STERN if st.get('portrait') else LARGE if big else EYES)[side]; h = len(pat); pat, top = shape(pat, () if b.st.get('newface') else SHAPES.get(st['id'].split('_')[0], ()), side); w = len(pat[0]); x0, y0 = X - w // 2, Y - h // 2
        if st.get('hurt'): wince(X, Y, side, put, pal)
        elif g('shut'):      # closed: one line, hanging a little in the middle
            n = w - 1 - side
            for i in range(n): put(x0 + i + (1 - side), y0 + h // 2 + (0 < i < n - 1), D)
        else:
            for j, row in enumerate(pat):
                for i, q in enumerate(row):
                    if q != '.': put(x0 + i, y0 + j - top, pal[q])
        n = max(w - 1, 5 - side) - (1 if big else 0); th = f.get('brow', 1) + big
        for i in range(n):
            t = i / (n - 1); u = t if side == 0 else 1 - t; dy = round((2.2 * u * mad - .4) * (1.3 if big else 1)) if mad > 0 else -int(1.6 * u + .3) if sad else int(u + .45)      # angry: down towards the nose. Hurt or afraid: up
            for q in range(th if u > .2 else max(1, th - 1)): put(x0 + i + (0 if side else 1), y0 - (top > 0) - 2 - th + (th > 1 and not big) + bool(st.get('portrait')) + dy + q, bc)
def mouth(b, fr, put, mo):
    """False = no face of this kind, or the grin of a vampire: that is drawn in cast.py"""
    st, g, f = b.st, b.g, of(b)
    if not f: return False
    R = ramp(b); big = scale(b) >= 1.12; L = st['lip'] if st.get('variant') and 'lip' in st else (112, 48, 46) if R[0][0] >= R[0][1] else (24, 40, 30); L = mix(L, (60, 16, 24), .3) if st['id'] != 'jragon' else (44, 8, 14) if R[0][0] >= R[0][1] else (6, 24, 12)
    x, y = spot(b, fr, *fr(b.hl(*st['mouthat']))) if 'mouthat' in st else spot(b, fr, st.get('myaw', 1), -37 + f.get('mouth', 0)); a, z = (-2, 4) if big else (-1, 3); a -= bool(f.get('bare'))
    if st.get('hurt'):      # teeth clenched, the corners pulled down. The rim is only laid half over the face, so that the mouth sits in it
        for j, row in enumerate(('.ooooooo.', 'oWWdWWdWo', 'oWWdWWdWo', '.ooooooo.', 'c.......c')):
            for i, q in enumerate(row):
                if q != '.': put(x + i - 4, y - 1 + j, *dict(o=((62, 20, 28), .55), c=((62, 20, 28), .35), W=((244, 236, 226), .8 if i in (1, 7) else 1), d=((178, 150, 150), 1))[q])
    elif mo > .3 and not g('smug'):
        h = int(round((3 + mo * 2) * (1.25 if big else 1)))
        for j in range(h):
            for i in range(a - 1, z + 1):
                if not (j in (0, h - 1) and i in (a - 1, z)): put(x + i, y - 1 + j, (250, 246, 238) if j == 0 else (206, 86, 86) if j == h - 1 else (62, 20, 28))
    else:
        for i in range(a, z + (1 if g('smug') else 0)): put(x + i, y - (1 if g('smug') and i >= z - 1 else 0), L)
    if f.get('bare'):      # a little skin in the beard, right under the lower lip
        q = y + (4 if st.get('hurt') else h - 1 if mo > .3 and not g('smug') else 1)
        for j, (i0, i1) in enumerate(((a, z), (a + 1, z - 1))): [put(x + i, q + j, R[2]) for i in range(i0, i1)]
    if st.get('fangs'):
        for i in (a, z - 1): [put(x + i, y + (1 if mo <= .3 else 0) + q, (255, 252, 240)) for q in range(2 + big)]
    return True
def beard(b, mt, tache=1):
    """short and full, painted on the skin: sideburns into the jaw, all of the chin, a moustache that runs into it round the mouth"""
    hc, HR, h, k = b.hc, b.HR, b.st.get('hs', 1.0), b.m(mt)
    def f(P, N): q = (P - hc) @ HR / h; x, y, z = q[:, 0], q[:, 1], np.abs(q[:, 2]); jaw = y < -9.6 + .95 * np.maximum(0, z - 4.6) + .34 * np.maximum(0, 8 - x); t = (z < 5.4) & (y < -6.9 - .16 * z) if tache else jaw; return np.where(jaw | t, k, 0)
    b.s.tex.append(((b.face_groups[-1],), f))
