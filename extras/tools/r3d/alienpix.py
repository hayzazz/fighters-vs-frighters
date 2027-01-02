"""The Frighters of the Sinister Sector: modelled and rendered in Blender (aliens3d.py, alienkit.py), then turned into pixels by the rules of all other sprites: the five-tone ramps of core.shade_ramp,
a dark line where one part lies in front of another, a 1 px outline.
    python3 extras/tools/r3d/alienpix.py                          all of them, writes the sheets into extras/art/ (then run pack.py)
    python3 extras/tools/r3d/alienpix.py grey infested            only these
    python3 extras/tools/r3d/alienpix.py --see /tmp/a.png 3 6 grey:swing:* infested:stand:0       a look at some pictures, no sheet
    add --old to use the renders that are there
Needs Blender 4.5 ($BLENDER or ~/blender/blender). The renders stay in $ALIENS (~/fvf-aliens)."""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
from core import shade_ramp, OUT
import sheets
from alienrows import ROWS, CAN, COL, INFO
from sector3d_info import PCOL; COL = {**COL, **PCOL}
BLENDER = os.environ.get('BLENDER') or os.path.expanduser('~/blender/blender'); DIR = os.environ.get('ALIENS') or os.path.expanduser('~/fvf-aliens'); SS = 4
RAMP = {}      # colours whose five tones are given and not worked out (skin)
SKINS = ('sk', 'skd', 'tan', 'tand', 'pskin', 'pskind', 'rpale', 'rpaled', 'dred')
SHINY = ('chitin', 'visor', 'goo', 'gun', 'plate', 'eye', 'claw', 'tooth')

def render(jobs):
    """jobs = [(name, row, picture)]"""
    os.makedirs(DIR, exist_ok=True); n = min(len(jobs), int(os.environ.get('PROCS') or max(2, (os.cpu_count() or 4) - 1))); R = []
    for k in range(n):
        L = ['%s:%s:%d' % j for j in jobs[k::n]]; R.append(subprocess.Popen([BLENDER, '-b', '--factory-startup', '-P', os.path.join(HERE, 'aliens3d.py'), '--', DIR, str(SS), *L], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
    done = set(); T = [p.communicate()[0] for p in R]
    for t in T: done |= set(re.findall(r'^ALIEN (\S+)', t, re.M))
    for t in T:
        if 'FAILED' in t or 'Traceback' in t: print('\n'.join([l for l in t.split('\n') if re.search(r'FAILED|Error|line \d+', l)][:14])); break
    miss = ['%s:%s:%d' % j for j in jobs if '%s:%s:%d' % j not in done]
    if miss: sys.exit('not rendered: ' + ' '.join(miss[:20]))

def R4(a): return [np.roll(a, d, x) for d, x in ((1, 0), (-1, 0), (1, 1), (-1, 1))]
def pixels(D, outline=True):
    S = SS; h, w = D['ma'].shape[0] // S, D['ma'].shape[1] // S; c = lambda a: a.reshape(h, S, w, S, -1).transpose(0, 2, 1, 3, 4).reshape(h, w, S * S, -1); mats = ['', *map(str, D['mats'])]
    ma, ob, z, lit, n = c(D['ma'])[..., 0], c(D['ob'])[..., 0], c(D['z'])[..., 0], c(D['lit'].astype(np.float32))[..., 0], c(D['n'].astype(np.float32)); hit = ma > 0; key = np.where(hit, ob.astype(int) * 256 + ma, -1); solid = hit.mean(-1) >= .45
    W = np.array([0] + [2.2 if m.startswith(('tooth', 'glint', 'eye')) else 1 for m in mats[1:]]); cnt = np.stack([np.where(hit[..., k], (key == key[..., k:k + 1]).sum(-1) * W[ma[..., k]], 0) for k in range(S * S)], -1); q = np.take_along_axis(key, cnt.argmax(-1)[..., None], -1); same = (key == q) & hit; q = q[..., 0]; k = np.maximum(same.sum(-1), 1)
    mat, grp = np.where(solid, q % 256, 0), np.where(solid, q // 256, 0); dep = np.where(solid, (np.where(same, z, 0)).sum(-1) / k, 1e6); val = np.where(same, lit, 0).sum(-1) / k; nn = (n * same[..., None]).sum(2); nn /= np.linalg.norm(nn, axis=-1, keepdims=True) + 1e-6
    glow = np.array([m.endswith('*') for m in mats])[mat]; shiny = np.array([m.rstrip('*').startswith(SHINY) for m in mats])[mat]; facing = np.clip(nn @ np.array((-.26, .34, .90)), 0, 1); band = np.digitize(val, [.24, .48, .84, 1.06]); band = np.where(glow, np.clip(np.digitize(.30 + .62 * facing ** 1.5, [.1, .42, .80, .905]), 1, 4), band)
    band = np.where(shiny & ~glow & (nn @ np.array((-.36, .52, .775)) > .965), 4, band)
    for _ in range(2):      # single odd pixels in the shading
        eq = [(a == mat) & (b == grp) for a, b in zip(R4(mat), R4(grp))]; bs = R4(band); num = sum(e.astype(int) for e in eq); own = sum((e & (b == band)).astype(int) for e, b in zip(eq, bs)); av = np.rint(sum(np.where(e, b, 0) for e, b in zip(eq, bs)) / np.maximum(num, 1)).astype(int); band = np.where(solid & (num >= 3) & (own == 0), av, band)
    ramps = np.array([(RAMP.get(m.rstrip('*')) or shade_ramp(COL[m.rstrip('*')])) if m else [[0] * 3] * 5 for m in mats], float); img = np.zeros((h, w, 4), np.uint8); col = ramps[mat, band]
    ink = np.zeros((h, w), bool)
    for a, g, d in zip(R4(solid), R4(grp), R4(dep)): ink |= solid & a & (((g != grp) & (dep - d > .9)) | (dep - d > 7))
    near = sum(np.roll(np.roll(ink, j, 0), i, 1).astype(int) for j in (-1, 0, 1) for i in (-1, 0, 1)) - 1; ink &= near > 1; small = np.array([m.startswith(('tooth', 'glint', 'eye')) for m in mats])[mat]; ink &= ~small
    col = np.where(ink[..., None], np.where(glow[..., None], ramps[mat, 0] * .62, ramps[mat, 0] * .40), col); img[..., :3] = np.clip(col, 0, 255); img[..., 3] = solid * 255; img[~solid] = 0
    if outline: o = solid.copy(); o[1:] |= solid[:-1]; o[:-1] |= solid[1:]; o[:, 1:] |= solid[:, :-1]; o[:, :-1] |= solid[:, 1:]; img[o & ~solid] = (*OUT, 255)
    return img, solid
FACEPART = ('eye', 'lash', 'lip', 'mouthd', 'tooth')
def stamp(img, on, D, f, ax, ay):
    """the face, pixel by pixel, with the patterns of the older sprites (faces.py). on = the pixels that belong to the face. Everything is counted from the near eye"""
    import faces as Q; mk = json.loads(str(D['mark'])); P = lambda k: (mk[k][0] + ax, ay - mk[k][1]); (nx, ny), (fx, fy) = P('en'), P('ef'); tilt = fy - ny; y0 = (ny + fy) / 2; flat = abs(tilt) < 1.6; X0, Y0 = int(round(nx)), int(round(y0 if flat else ny)); at = lambda p, y=None: (X0 + int(round(p[0] - nx)), Y0 + int(round((p[1] if y is None else y) - (y0 if flat else ny))))
    def put(x, y, c):
        if 0 <= y < on.shape[0] and 0 <= x < on.shape[1] and on[y, x]: img[y, x, :3] = c
    hx, mix = Q.hx, Q.mix; col, bc = hx(f['c']), hx(f['brow']); sk = [hx(c) for c in f['skin']]; pal = dict(D=(30, 20, 26), W=(250, 246, 240), w=(206, 196, 204), c=col, d=mix(col, (16, 10, 24), .5), h=mix(col, (255, 255, 225), .42), P=(24, 16, 26)); mo = mk['jaw'][0]; mad = f.get('mad', 0) + .5 * mo + mk.get('mad', 0)
    if f.get('white'): pal.update(W=hx(f['white']), w=mix(hx(f['white']), (150, 60, 10), .35))
    if f.get('glow'): pal.update(W=(255, 206, 56), w=(240, 160, 24), c=(255, 226, 104), d=(255, 206, 56), h=(255, 250, 206), P=(255, 250, 206))
    if 'ea' in mk:      # an ear with an edge and a shadow inside
        ex, ey = (int(round(v)) for v in P('ea')); pl = dict(B=mix(sk[0], (70, 26, 30), .45), L=sk[3], M=sk[2], S=sk[0])
        for j, r_ in enumerate(('.BBB.', 'BLLLB', 'BLSSB', 'BLMSB', 'BLSMB', '.BMB.', '..B..')):
            for i, c_ in enumerate(r_):
                yy, xx = ey - 3 + j, ex - 2 + i
                if c_ != '.' and 0 <= yy < img.shape[0] and 0 <= xx < img.shape[1] and img[yy, xx, 3]: img[yy, xx, :3] = [int(v) for v in pl[c_]]
    for side, p in enumerate((P('en'), P('ef'))) if not f.get('noeyes') else ():
        X, Y = at(p, y0 if flat else None); pat, top = Q.shape(Q.EYES[side], f.get('shape', ()), side); w, h = len(pat[0]), len(pat); x0, y_ = X - w // 2, Y - h // 2
        for j, row in enumerate(pat): [put(x0 + i, y_ + j - top, pal[q]) for i, q in enumerate(row) if q != '.']
        n, th = max(w - 1, 5 - side), f.get('thick', 1)
        for i in range(n): t = i / (n - 1); u = t if side == 0 else 1 - t; dy = round(2.2 * u * mad - .4) if mad > 0 else -int(.3 < t < .8) - 1 if f.get('arch') else int(u + .45); [put(x0 + i + (0 if side else 1), y_ - (top > 0) - 2 - th + (th > 1) + dy + q, bc) for q in range(th) if not (f.get('arch') and i in (0, n - 1))]
    if f.get('nomouth'): return
    x, y = at(P('no')); y += 1; dk, lt = mix(sk[0], (70, 26, 30), .25), mix(sk[3], sk[4], .5); [put(x + i, y + j, c_) for c_, L_ in ((lt, ((1, -3), (1, -2), (1, -1), (0, -1)) if not f.get('small') else ((1, -2), (1, -1))), (sk[1], ((2, -3), (2, -2), (-1, -1)) if not f.get('small') else ((2, -2),)), (dk, ((0, 0), (1, 0), (2, -1), (2, 0)) if not f.get('small') else ((1, 0), (2, 0)))) for i, j in L_]; x, y = at(P('mo')); a, z = -1 - bool(f.get('beard')), 3
    if f.get('tache'):      # a moustache that stands out from the beard: light, with its shadow under it
        lt = hx(f['tache']); dk_ = mix(lt, (40, 34, 52), .55); b = f.get('big', 0); [put(x + i, y + j - 1, c_) for j, L_, c_ in ((-1 - b, range(-2, 4), lt), (-1, range(-4 - b, 6 + b), lt), (0, range(-5 - b, 7 + b), lt), (1, [q for q in range(-6 - b, 8 + b) if q < -3 or q > 4], lt), (2, (-6 - b, -5 - b, 6 + b, 7 + b), lt), (3, (-6 - b, 7 + b), dk_), (1, range(-3, 5), dk_)) for i in L_]
    if f.get('bigtache'):      # the moustache of the older sprite, pixel for pixel: one broad drooping shape, lit from the left, in front of the edge of the face
        H_, W_ = img.shape[:2]; b = mix(sk[0], (70, 26, 30), .35); pl = dict(L=(213, 214, 220), M=(171, 173, 182), S=(113, 115, 126), B=b, O=(22, 19, 27))
        for yy in range(max(0, y - 1), min(H_, y + 4)):      # what the one of the model leaves around it becomes skin
            for xx in range(max(0, x - 9), min(W_, x + 8)):
                q = img[yy, xx].astype(int)
                if on[yy, xx] is not None and q[3] and q[:3].max() - q[:3].min() < 30 and q[:3].min() > 75: img[yy, xx, :3] = sk[1]
        for j, r_ in enumerate(('......BBBLLLLMMMMB..', '.....BLLLLLLMMMMMMO.', '...BBLLLLLMMMMMMMMSSO', '.BBLLLLLMMMMSSSMMSSSO', 'BLLLLLMMMMSSSSSSSSSSO', '.BLMMMMMSSSBBBSSSSSSO', '..BMMSSSBBB...BOOOOO.', '...BBBBB.............')):
            for i, c_ in enumerate(r_):
                yy, xx = y - 4 + j, x - 12 + i
                if c_ != '.' and 0 <= yy < H_ and 0 <= xx < W_: img[yy, xx] = (*[int(v) for v in pl[c_]], 255)
        pn = dict(B=b, H=sk[4], L=sk[3], M=sk[2], S=sk[0])      # his nose lies over the middle of it
        for j, r_ in enumerate(('.LMS.', '.LMS.', 'BHLMB', 'BLLMB', '.BBB.')):
            for i, c_ in enumerate(r_):
                yy, xx = y - 7 + j, x + i
                if c_ != '.' and 0 <= yy < H_ and 0 <= xx < W_ and img[yy, xx, 3]: img[yy, xx, :3] = [int(v) for v in pn[c_]]
        y += 4
        if mo <= .3: return
    if mo > .3: h = int(round(3 + mo * 2)); [put(x + i, y - 1 + j, (250, 246, 238) if j == 0 else (206, 86, 86) if j == h - 1 else (62, 20, 28)) for j in range(h) for i in range(a - 1, z + 1) if not (j in (0, h - 1) and i in (a - 1, z))]
    else: h = 2; f.get('blush') and [put(x + i, y + 1, mix(hx('#d8707c'), sk[3], .25)) for i in (0, 1)]; [put(x + i, y, f.get('lip') or mix((112, 48, 46), (60, 16, 24), .3)) for i in range(a, z)]
    if f.get('fangs'): [put(x + i, y + (1 if mo <= .3 else 0) + q, (255, 252, 240)) for i in (a, z - 1) for q in range(2)]
    if f.get('beard'): [put(x + i, y + (h - 1 if mo > .3 else 1) + j, sk[2]) for j, (i0, i1) in enumerate(((a, z), (a + 1, z - 1))) for i in range(i0, i1)]
def pixels3(D, face=None, ax=0, ay=0):
    """the Fighters: the method of hd.py, which draws all older sprites. Three flat tones of every colour, chosen only by where the surface looks (smoothed, so that they lie in large calm areas), hard shadows, no patches of a few pixels"""
    import cv2, hd
    if face and 'mark' in D and '"en"' in str(D['mark']):      # eyes, brows and mouth of the model give way to the painted ones
        D = dict(D); M_ = ['', *map(str, D['mats'])]; F_ = json.loads(str(D['mark']))['face']; s_ = M_.index(face.get('sk', 'sk')); b_ = [i for i, m in enumerate(M_) if m.startswith(FACEPART) or m.endswith('brow')]; D['ma'] = np.where((D['ob'] == F_) & np.isin(D['ma'], b_), s_, D['ma'])
    else: face = None
    S = SS; H, W = D['ma'].shape; h, w = H // S, W // S; c = lambda a: a[:h * S, :w * S].reshape(h, S, w, S, -1).transpose(0, 2, 1, 3, 4).reshape(h, w, S * S, -1); mats = ['', *map(str, D['mats'])]; ma, ob, z = D['ma'].astype(int), D['ob'].astype(int), D['z'].astype(float); hit = ma > 0
    name = [m.rstrip('*') for m in mats]; is_ = lambda *p: np.array([m.startswith(p) for m in name]); skin = np.array([m in SKINS for m in name]); glow = np.array([m.endswith('*') for m in mats]); small = is_('tooth', 'glint', 'eye')
    n = hd.smooth_normals(np.where(hit[..., None], D['n'].astype(float), 0), np.where(hit, ob, -1), np.where(hit, z, 1e6), S); L, F = np.array((-.50, .72, .62)), np.array((-.16, .74, .65)); dl = np.where(skin[ma], n @ (F / np.linalg.norm(F)), n @ (L / np.linalg.norm(L)))
    sh = cv2.GaussianBlur(((D['lit'].astype(np.float32) < .30) & (dl > .2) & hit).astype(np.float32), (0, 0), .9 * S); val = dl - np.where(skin[ma], .30, .62) * (sh > .5) * np.clip(.4 + dl, 0, 1)
    ma_, ob_, z_, v_, n_ = c(ma)[..., 0], c(ob)[..., 0], c(z)[..., 0], c(val)[..., 0], c(n); hi = ma_ > 0; key = np.where(hi, ob_ * 256 + ma_, -1); solid = hi.mean(-1) >= .45; wt = np.where(small, 2.2, 1.); cnt = np.stack([np.where(hi[..., k], (key == key[..., k:k + 1]).sum(-1) * wt[ma_[..., k]], 0) for k in range(S * S)], -1); q = np.take_along_axis(key, cnt.argmax(-1)[..., None], -1); same = (key == q) & hi; q = np.where(solid, q[..., 0], -1); k = np.maximum(same.sum(-1), 1)
    mat, grp = np.where(solid, q % 256, 0), np.where(solid, q // 256, 0); dep = np.where(solid, np.where(same, z_, 0).sum(-1) / k, 1e6); v = np.where(same, v_, 0).sum(-1) / k; nn = (n_ * same[..., None]).sum(2); nn /= np.linalg.norm(nn, axis=-1, keepdims=True) + 1e-6
    eq = [(a == q) & solid for a in R4(q)]; v = (v * 2 + sum(np.where(e, a, 0) for e, a in zip(eq, R4(v)))) / (2 + sum(e.astype(int) for e in eq)); band = np.where(skin[mat], np.digitize(v, [.14, .84]), np.digitize(v, [.26, .80])); band = np.where(glow[mat], np.where(nn[..., 2] > .55, 1, 0), band)
    for _ in range(2):      # a patch of a few pixels goes to what lies round it
        for b in range(3):
            lab, L_ = 0, np.zeros((h, w), np.int32)
            _, L_, st, _ = cv2.connectedComponentsWithStats(((band == b) & solid).astype(np.uint8), connectivity=4)
            for i in np.where(st[:, 4] < 9)[0]:
                if i == 0: continue
                x, y, ww, hh = st[i, :4]; sl = (slice(max(0, y - 1), y + hh + 1), slice(max(0, x - 1), x + ww + 1)); m = L_[sl] == i; ring = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~m & solid[sl] & np.isin(q[sl], q[sl][m])
                if ring.sum() > 2: band[sl][m] = np.bincount(band[sl][ring]).argmax()
    ramps = np.array([(RAMP.get(m) or shade_ramp(COL[m])) if m else [[0] * 3] * 5 for m in name], float); ramps = hd.lift(hd.three(ramps))[:, 1:4]; col = ramps[mat, band]
    ink = np.zeros((h, w), bool); soft = ink.copy(); fam = np.unique([m.rstrip('0123456789') for m in name], return_inverse=True)[1][mat]; slope = np.hypot(nn[..., 0], nn[..., 1]) / (np.abs(nn[..., 2]) + .12)
    for a, g, d, f_ in zip(R4(solid), R4(grp), R4(dep), R4(fam)): dz = dep - d; i_ = solid & a & (((g != grp) & (dz > np.where(f_ == fam, 1.7, .9) + .5 * slope)) | (dz > 6 + 1.5 * slope)); ink |= i_; soft |= i_ & (f_ == fam)
    ink = hd.thin(ink); cc = cv2.connectedComponentsWithStats(ink.astype(np.uint8), connectivity=8); ink &= (cc[2][:, 4] > 2)[cc[1]]; ink &= ~small[mat]; col = np.where((ink & soft)[..., None], ramps[mat, 0], np.where(ink[..., None], ramps[mat, 0] * .66 + np.array((6, 4, 10)), col))      # a line between two pieces of the same stuff (locks of hair, folds) is softer
    img = np.zeros((h, w, 4), np.uint8); img[..., :3] = np.clip(np.rint(col), 0, 255); img[..., 3] = solid * 255; img[~solid] = 0; face and stamp(img, solid & (grp == F_) & ~ink, D, face, ax, ay); o = solid.copy(); o[1:] |= solid[:-1]; o[:-1] |= solid[1:]; o[:, 1:] |= solid[:, :-1]; o[:, :-1] |= solid[:, 1:]; img[o & ~solid] = (*map(int, hd.OUT), 255); return img, solid
def blur(im, D, ax, ay, rear=None):
    """the picture with its swing blurs. RULE: the arm nearer to us strikes -> the blur is in front of head and body, and only the striking arm and its weapon are in front of it. The far arm: behind him. rear = what else of the far blur may be seen (bosspix: in front of wings and capes)"""
    W, H = im.size; u = arcs(im.size, D, ax, ay, 'rear'); back = np.array(u); u.alpha_composite(im)
    if rear is not None: back[..., 3] = np.where(rear, back[..., 3], 0); u.alpha_composite(Image.fromarray(back, 'RGBA'))
    f = np.array(arcs(im.size, D, ax, ay, 'front'))
    if not f[..., 3].any(): return u
    z = D['z']; k = z.shape[0] // H; z = 900 - z[:H * k, :W * k].reshape(H, k, W, k).min((1, 3)); Y, X = np.mgrid[:H, :W]; P = np.stack([X + .5 - ax, ay - Y - .5, z], -1).astype(float); own = np.zeros((H, W), bool)
    for tr in json.loads(str(D['trail'])):
        for x0, y0, z0, x1, y1, z1, rad in tr.get('limb', []): a, d = np.array((x0, y0, z0)), np.array((x1 - x0, y1 - y0, z1 - z0)); t = np.clip((P - a) @ d / max(1e-6, d @ d), 0, 1); own |= np.linalg.norm(P - a - t[..., None] * d, axis=-1) < rad
    f[..., 3] = np.where(own & (z > -1e4), 0, f[..., 3]); u.alpha_composite(Image.fromarray(f, 'RGBA')); return u
def arcs(size, D, ax, ay, part=None):
    """the light a claw leaves behind it: bands of see-through colour along the way of its tip. part: 'front' or 'rear', None = all"""
    im = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for tr in json.loads(str(D['trail'])) if 'trail' in D else []:
        A, B = np.array(tr['a']), np.array(tr['b']); n = len(A); f = lambda p: (p[0] + ax, ay - p[1])
        if tr.get('fine'):      # a Fighter: a crescent, thin where the blow began, bright at the blade
            for lo, c in ((0, tr['c'][0]), (.40, tr['c'][1]), (.70, tr['c'][2])):
                q = lambda j: B[j] + (A[j] - B[j]) * (1 - (1 - lo) * (j / (n - 1)) ** .75)
                for i in range(n - 1):
                    side = tr['side']; front = side == 'near' or side == 'turn' and tr['z'][i] + tr['z'][i + 1] > 0
                    if not (part and front != (part == 'front')): d.polygon([f(A[i]), f(A[i + 1]), f(q(i + 1)), f(q(i))], fill=(*c, int(100 + 110 * (i + 1) / n)))
            continue
        for i in range(n - 1):
            t = (i + 1) / n; side = tr.get('side', 'far'); front = side == 'near' or side == 'turn' and tr['z'][i] + tr['z'][i + 1] > 0
            if part and front != (part == 'front'): continue
            for lo, c in ((0, tr['c'][0]), (.45, tr['c'][1]), (.74, tr['c'][2])):
                if t < lo * .8: continue
                q = lambda j: B[j] + (A[j] - B[j]) * (1 - (1 - lo) * (.35 + .65 * (j + .5) / n)) ; poly = [f(A[i]), f(A[i + 1]), f(q(i + 1)), f(q(i))]; d.polygon(poly, fill=(*c, int(60 + 110 * t)))
    return im
def picture(name, row, i):
    D = np.load(os.path.join(DIR, '%s_%s_%d.npz' % (name, row, i)), allow_pickle=False); img, _ = pixels(D, name not in ('dirt',)); W, H, ax, ay = CAN[name]; im = Image.fromarray(img, 'RGBA'); return blur(im, D, ax, ay)
def sheet(name):
    rows = ROWS[name]; W, H, ax, ay = CAN[name]; P = [[picture(name, r[0], i) for i in range(r[1])] for r in rows]; bb = [f.getbbox() for q in P for f in q if f.getbbox()]; x0, y0, x1, y1 = min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb)
    if min(x0, y0) == 0 or x1 == W or y1 == H: print('  %s touches the edge of its canvas' % name, (x0, y0, x1, y1), (W, H))
    k = max(ax - x0, x1 - ax) + 1 if INFO.get(name, {}).get('mid', True) else 0; x0, x1 = (max(0, ax - k), min(W, ax + k)) if k else (x0, x1); w, h = x1 - x0, y1 - y0; S = Image.new('RGBA', (w * max(r[1] for r in rows), h * len(rows)))
    [S.paste(f.crop((x0, y0, x1, y1)), (i * w, j * h)) for j, q in enumerate(P) for i, f in enumerate(q)]; inf = INFO.get(name, {}); more = {k_: v for k_, v in inf.items() if k_ not in ('mid', 'folder')}
    sheets.save(inf.get('folder', 'enemies'), name, S, dict(w=w, h=h, ax=ax - x0, ay=ay - y0, res=1.5, rows=[list(r) for r in rows], **more)); print(name, w, h)

if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if a != '--old']; old = '--old' in sys.argv
    if A and A[0] == '--see':
        out, z, C = A[1], int(A[2]), int(A[3]); J = []
        for a in A[4:]: n, r, f = a.split(':'); J += [(n, r, int(i)) for i in (range(dict((q[0], q[1]) for q in ROWS[n])[r]) if f == '*' else f.split(','))]
        if not old: render(J)
        L = [picture(*j) for j in J]; L = [f.crop(f.getbbox() or (0, 0, 2, 2)) for f in L]; w, h = max(f.width for f in L) * z + 6, max(f.height for f in L) * z + 14; S = Image.new('RGB', (w * min(C, len(L)), h * ((len(L) + C - 1) // C)), (92, 88, 104)); d = ImageDraw.Draw(S)
        for k, f in enumerate(L): f = f.resize((f.width * z, f.height * z), 0); S.paste(f, (k % C * w + 3, k // C * h + h - f.height - 2), f); d.text((k % C * w + 3, k // C * h), '%s %d' % J[k][1:], fill=(255, 255, 200))
        S.save(out); print(S.size)
    else:
        for n in A or list(ROWS):
            if not old: render([(n, r[0], i) for r in ROWS[n] for i in range(r[1])])
            sheet(n)
