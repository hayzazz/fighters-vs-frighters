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
    ramps = np.array([shade_ramp(COL[m.rstrip('*')]) if m else [[0] * 3] * 5 for m in mats], float); img = np.zeros((h, w, 4), np.uint8); col = ramps[mat, band]
    ink = np.zeros((h, w), bool)
    for a, g, d in zip(R4(solid), R4(grp), R4(dep)): ink |= solid & a & (((g != grp) & (dep - d > .9)) | (dep - d > 7))
    near = sum(np.roll(np.roll(ink, j, 0), i, 1).astype(int) for j in (-1, 0, 1) for i in (-1, 0, 1)) - 1; ink &= near > 1; small = np.array([m.startswith(('tooth', 'glint', 'eye')) for m in mats])[mat]; ink &= ~small
    col = np.where(ink[..., None], np.where(glow[..., None], ramps[mat, 0] * .62, ramps[mat, 0] * .40), col); img[..., :3] = np.clip(col, 0, 255); img[..., 3] = solid * 255; img[~solid] = 0
    if outline: o = solid.copy(); o[1:] |= solid[:-1]; o[:-1] |= solid[1:]; o[:, 1:] |= solid[:, :-1]; o[:, :-1] |= solid[:, 1:]; img[o & ~solid] = (*OUT, 255)
    return img, solid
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
