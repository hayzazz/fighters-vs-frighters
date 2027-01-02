"""Every icon of a perk, stat upgrade and skill: modelled and rendered in Blender (icons3d.py), then turned into pixel art by the rules of all other sprites: the five-tone ramps of
core.shade_ramp, a dark line where one part lies in front of another, a 1 px outline.
    python3 extras/tools/r3d/iconpix.py                    render and draw all of them, write the sheet extras/art/effects/perk_icons (then run pack.py)
    python3 extras/tools/r3d/iconpix.py /tmp/a.png blade hp     only these, as a large picture, no sheet ('*' = all; add --old to use the renders that are there)
Needs Blender 4.5: the program in $BLENDER, or ~/blender/blender. The renders stay in $ICONS (~/fvf-icons): name.png = what Blender shows, name.npz = what the pixels are made of."""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); JS = os.path.join(HERE, '..', '..', '..', 'js'); sys.path.insert(0, os.path.join(HERE, '..'))
from core import shade_ramp, OUT
import sheets
BLENDER = os.environ.get('BLENDER') or os.path.expanduser('~/blender/blender')
DIR = os.environ.get('ICONS') or os.path.expanduser('~/fvf-icons')
SIZE, SS = 64, 6

COL = dict(steel='#b4c0d0', dsteel='#66748a', gold='#e6ae34', dgold='#a87424', copper='#c8743c', wood='#8f5430', dwood='#5c3a24', leather='#74422a', red='#d8304a', dred='#8a1c34', crimson='#a8182c', blue='#3f7fe0', lblue='#8cc4f8', navy='#2c448e',
           ice='#cdeaff', white='#f4f0ea', cream='#f0e2c8', bone='#e4d6b0', green='#3fb45c', dgreen='#26703c', lgreen='#84e494', olive='#7f8c42', dolive='#4c5628', purple='#9450dc', dpurple='#54308c', lilac='#c890ff', orange='#ff8420', yellow='#ffd442', lava='#ff5a1e',
           black='#2e2a3a', grey='#8a92a0', dgrey='#545a6a', lgrey='#b4bcc8', skin='#e8b284', hair='#6a3c22', hair2='#e0b050', fur='#8a6a50', dfur='#5a4030', tan='#c8a272', sand='#dcb46c', dsand='#9c7234', pink='#f080a0', glass='#b4dcea', teal='#3a9484', dteal='#245c56', rim='#808080', panel='#404040')
METAL = ('steel', 'dsteel', 'gold', 'dgold', 'copper', 'glass')
# whose tile it is
OWN = dict(john='#1f5c34', jane='#6e2a1c', jones='#4a2c78', jaggy='#6a4424', jerome='#8a6a1c', juno='#7a1c44', jragon='#8a3410', jracula='#3a1850', jacques='#14545a', jasper='#2c5a1c', jackson='#765420', jupiter='#1c3c86', perk='#33405c', boss='#6e121e', road='#1c4c4c')

def names(): return re.findall(r"'(\w+)'", re.search(r'const PERK_ICONS = \[(.*?)\]', open(os.path.join(JS, 'game.js'), encoding='utf-8').read(), re.S)[1])
def owners():
    """whose each icon is, read from the game's own lists, so that nothing has to be kept twice"""
    out = {}; who = None
    for l in open(os.path.join(JS, 'balance.js'), encoding='utf-8'):
        m = re.search(r"\{ id: '(\w+)'", l)
        if m: out[m[1]] = 'boss' if re.search(r"\bboss: '", l.split('desc:')[0]) else 'road' if 'road: true' in l else 'perk'
    for l in open(os.path.join(JS, 'skills.js'), encoding='utf-8'):
        m = re.match(r"\s*(\w+):\s*[\[\{]\s*$", l)
        if m and m[1] in OWN: who = m[1]
        for i in re.findall(r"id: '(\w+)'", l):
            if who: out[i] = who
    return out

def render(ids, jobs=6):
    os.makedirs(DIR, exist_ok=True); c = os.path.join(DIR, 'colours.json'); json.dump(COL, open(c, 'w')); L = [ids[i::jobs] for i in range(jobs) if ids[i::jobs]]
    R = [subprocess.Popen([BLENDER, '-b', '--factory-startup', '-P', os.path.join(HERE, 'icons3d.py'), '--', DIR, c, *q], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for q in L]; done = set()
    for p in R:
        t = p.communicate()[0]; done |= set(re.findall(r'^ICON (\w+)', t, re.M))
        if 'FAILED' in t or 'Error' in t: print('\n'.join(l for l in t.split('\n') if re.search(r'FAILED|Error|line \d+', l)))
    if set(ids) - done: sys.exit('not rendered: ' + ' '.join(sorted(set(ids) - done)))

def _hex(rgb): return '#%02x%02x%02x' % tuple(int(max(0, min(255, v))) for v in rgb)
def icon(k, owner):
    D = np.load(os.path.join(DIR, k + '.npz')); N, S = SIZE, SS; mats = ['', *map(str, D['mats'])]; cells = lambda a: a.reshape(N, S, N, S, -1).transpose(0, 2, 1, 3, 4).reshape(N, N, S * S, -1)
    ma, ob, z, lit, n = cells(D['ma'])[..., 0], cells(D['ob'])[..., 0], cells(D['z'])[..., 0], cells(D['lit'])[..., 0], cells(D['n']); key = ob.astype(int) * 256 + ma; hit = ma > 0
    mat, grp, dep, val = np.zeros((N, N), int), np.zeros((N, N), int), np.full((N, N), 1e6), np.zeros((N, N))
    for y, x in zip(*np.where(hit.mean(-1) >= .45)):
        q = key[y, x][hit[y, x]]; u, c = np.unique(q, return_counts=True); w = u[c.argmax()]; s = key[y, x] == w; m = mats[w % 256]; mat[y, x] = w % 256; grp[y, x] = w // 256; dep[y, x] = z[y, x][s].mean(); nn = n[y, x][s].mean(0); nn /= np.linalg.norm(nn) + 1e-6; v = lit[y, x][s].mean()
        if m.endswith('*'): v = .30 + .62 * max(0, float(nn @ (-.26, .34, .90))) ** 1.5      # a light of its own: brightest where it faces us
        elif m == 'rim': v = .30 + .85 * max(0, float(nn @ (-.48, .64, .60)))      # the frame stays clean: no shadows on it
        elif m in METAL and nn @ (-.30, .42, .857) > .955: v = 2
        val[y, x] = v
    solid = mat > 0; band = np.digitize(val, [.24, .48, .84, 1.06]); glow = np.array([m.endswith('*') for m in mats])[mat]; band[glow] = np.clip(np.digitize(val, [.1, .42, .80, .905])[glow], 1, 4)
    for _ in range(2):      # single odd pixels in the shading
        nb = band.copy()
        for y, x in zip(*np.where(solid)):
            v = [band[j, i] for j, i in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)) if 0 <= j < N and 0 <= i < N and mat[j, i] == mat[y, x] and grp[j, i] == grp[y, x]]
            if len(v) >= 3 and band[y, x] not in v: nb[y, x] = sorted(v)[len(v) // 2]
        band = nb
    base = np.array([int(OWN[owner][i:i + 2], 16) for i in (1, 3, 5)], float); ramps = [shade_ramp(_hex(base * 1.25 + 22) if m == 'rim' else COL.get(m.rstrip('*'), '#000000')) if m else None for m in mats]; img = np.zeros((N, N, 4), np.uint8)
    for y, x in zip(*np.where(solid)):
        if mats[mat[y, x]] == 'panel':
            r = np.hypot(x + .5 - 32, y + .5 - 30); c = base * (.78 if r < 13 else .62 if r < 20 else .48 if r < 27 else .36) + 7; img[y, x] = (*(c * (1 if val[y, x] > .5 else .5)).astype(np.uint8), 255)
        else: img[y, x] = (*ramps[mat[y, x]][band[y, x]], 255)
    back = np.isin(mat, [i for i, m in enumerate(mats) if m in ('panel', 'rim')]); ink = np.zeros((N, N), bool); edge = np.zeros((N, N), bool)
    for y, x in zip(*np.where(solid)):
        for j, i in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= j < N and 0 <= i < N and solid[j, i] and grp[j, i] != grp[y, x] and dep[y, x] - dep[j, i] > .9:
                if back[y, x]: edge[y, x] = True
                else: ink[y, x] = True
    pad = np.pad(ink | edge, 1); near = sum(np.roll(np.roll(pad, j, 0), i, 1).astype(int) for j in (-1, 0, 1) for i in (-1, 0, 1))[1:-1, 1:-1] - 1; ink &= near > 1
    for y, x in zip(*np.where(ink)): img[y, x, :3] = [int(c * (.62 if glow[y, x] else .40)) for c in ramps[mat[y, x]][0]]
    img[edge] = (*OUT, 255); a = solid; o = a.copy(); o[1:] |= a[:-1]; o[:-1] |= a[1:]; o[:, 1:] |= a[:, :-1]; o[:, :-1] |= a[:, 1:]; img[o & ~a] = (*OUT, 255); return Image.fromarray(img, 'RGBA')

def board(ims, path, C=14, z=2):
    w = SIZE * z + 6; B = Image.new('RGB', (C * w, (len(ims) + C - 1) // C * (w + 10)), (52, 46, 62)); d = ImageDraw.Draw(B)
    for i, (k, f) in enumerate(ims): x, y = i % C * w + 3, i // C * (w + 10) + 2; f = f.resize((SIZE * z, SIZE * z), 0); B.paste(f, (x, y), f); d.text((x + 2, y + SIZE * z), k, fill=(255, 255, 220))
    B.save(path)

if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if a != '--old']; ids = names(); O = owners(); pick = ids if len(A) < 2 or A[1] == '*' else A[1:]
    if '--old' not in sys.argv: render(pick)
    ims = [(k, icon(k, O.get(k, 'perk'))) for k in pick]
    if A: board(ims, A[0], 14 if len(pick) > 40 else 8, 2 if len(pick) > 40 else 3)
    else:
        S = Image.new('RGBA', (SIZE * len(ims), SIZE)); [S.paste(f, (i * SIZE, 0)) for i, (_, f) in enumerate(ims)]
        sheets.save('effects', 'perk_icons', S, dict(w=SIZE, h=SIZE, ax=SIZE // 2, ay=SIZE // 2, res=SIZE / 32, rows=[['icons', len(ims), 1, False]])); print(len(ims), 'icons')
