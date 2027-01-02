"""The remade bosses: rendered in Blender (bosses3d.py), then turned into pixels by the rules of alienpix.py. bossanim.py moves them, bossrows.py has their rows, colours and hitboxes.
    python3 extras/tools/r3d/bosspix.py --anim /tmp/a.png 1 witch:pour jack:swing:1,3          draw these pictures and look at them (FAST=1 quick, FILL=1 only what is missing, PROCS = how many at once)
    python3 extras/tools/r3d/bosspix.py --make witch                                           her sheet, into extras/art/enemies; --props: what flies and falls, into extras/art/effects; --marks witch:pour: where hands and mouths are
    python3 extras/tools/r3d/bosspix.py --see /tmp/a.png 3 zombie_boss pharaoh_boss:show       a look at the pixels (--old: with the renders that are there)
    python3 extras/tools/r3d/bosspix.py --sheet <folder> [names]                               one page for every boss: now, the 3D model, the new sprite, in action
The renders stay in $BOSSES (~/fvf-bosses)."""
import os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import alienpix as A, sheets
from bossrows import NAMES, CAN, COL, ROWS, INFO
from fighterrows import FNAMES, FCAN, FCOL, FRAMP, FFACE, FROWS, SAME, GOLDS, SOOT, BASE
ROWS = {**ROWS, **FROWS}; hero = lambda n: BASE(n) in FNAMES
CAN, COL = {**CAN, **FCAN}, {**COL, **FCOL}
DIR = os.environ.get('BOSSES') or os.path.expanduser('~/fvf-bosses'); BG = (62, 58, 76)
if os.environ.get('FAST'): A.SS = 2; DIR += '-fast'
A.COL.update(COL); A.RAMP.update({k: [[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in v] for k, v in FRAMP.items()}); A.SHINY = A.SHINY + ('gold', 'steel', 'blade', 'gem', 'glass', 'iron', 'wet', 'porc')

def render(jobs):
    os.makedirs(DIR, exist_ok=True); jobs = list(dict.fromkeys((SAME.get(j[0], j[0]), *j[1:]) for j in jobs)); [subprocess.run([sys.executable, os.path.join(HERE, 'heropose.py'), os.path.join(DIR, n + '.json'), n], check=True) for n in {j[0] for j in jobs if len(j) > 2 and j[0] in FROWS}]; jobs = [j for j in jobs if not (os.environ.get('FILL') and os.path.exists(os.path.join(DIR, '_'.join(map(str, j)) + '.npz')))]; n = min(len(jobs), int(os.environ.get('PROCS') or 8)); LOG = [tempfile.TemporaryFile('w+') for _ in range(n)]      # files, not pipes: a full pipe stops the worker
    R = [subprocess.Popen([A.BLENDER, '-b', '-t', '1', '--factory-startup', '-P', os.path.join(HERE, 'bosses3d.py'), '--', DIR, str(A.SS), *[':'.join(map(str, j)) for j in jobs[k::n]]], stdout=LOG[k], stderr=subprocess.STDOUT) for k in range(n)]
    done = set()
    [p.wait() for p in R]
    for t in [(f.seek(0), f.read())[1] for f in LOG]:
        [print(l) for l in t.split('\n') if l.startswith('WRIST')]; done |= set(re.findall(r'^BOSS (\S+)', t, re.M))
        if 'FAILED' in t or 'Traceback' in t: print('\n'.join([l for l in t.split('\n') if re.search(r'FAILED|Error|line \d+', l)][:14]))
    miss = [q for q in (':'.join(map(str, j)) for j in jobs) if q not in done]
    if miss: print('not rendered:', *miss)
def load(n, a):
    return np.load(os.path.join(DIR, '%s_%s.npz' % (SAME.get(n, n), a)), allow_pickle=False)
def crop(im): return im.crop(im.getbbox() or (0, 0, 2, 2))
def look(n, D):
    if not hero(n): return A.pixels(D)
    if 'blaze' in str(D['mark']):      # the blade in gold: always with the golden sword, else while he is blessed
        g = n.endswith('_gold'); k = g or __import__('json').loads(str(D['mark'])).get('blaze'); D = {q: D[q] for q in D.files}; D['mats'] = np.array([GOLDS.get(m, m) if g or k and m in ('blade', 'bsteel') else m for m in map(str, D['mats'])])
    elif n.endswith('_gold'): D = {q: D[q] for q in D.files}; D['mats'] = np.array([GOLDS.get(m, m) for m in map(str, D['mats'])])
    M_ = __import__('json').loads(str(D['mark'])); F_ = None if M_.get('wolf') else FFACE.get(n)
    if M_.get('soot'): D = {q: D[q] for q in (D if isinstance(D, dict) else D.files)}; D['mats'] = np.array([SOOT.get(m, m) for m in map(str, D['mats'])]); F_ = dict(F_, sk='umask')
    import oldpix; im = np.array(oldpix.pixels(D, dict(F_, skin=FRAMP[F_.get('sk', 'sk')]) if F_ else None, *CAN[n])); return im, im[..., 3] > 0      # the Fighters are drawn by the method of all older sprites
def sprite(n, a): return crop(Image.fromarray(look(n, load(n, a))[0], 'RGBA'))
def model(n, a, z):
    """the render itself, smooth, as it looks before it becomes pixels"""
    D = load(n, a); mats = ['', *map(str, D['mats'])]; C = np.array([[0] * 3] + [[int(A.COL[m.rstrip('*')][i:i + 2], 16) for i in (1, 3, 5)] for m in mats[1:]], float); ma = D['ma']; lit = np.clip(__import__('cv2').medianBlur(D['lit'].astype(np.float32), 5).astype(float), 0, 1.5); glow = np.array([m.endswith('*') for m in mats])[ma]
    f = np.where(glow, 1.05, .30 + .78 * lit)[..., None]; c = np.clip(C[ma] * f + 40 * np.clip(f - 1, 0, 1), 0, 255).astype(np.uint8); im = crop(Image.fromarray(np.dstack([c, (ma > 0) * np.uint8(255)]), 'RGBA')); return im.resize((im.width * z // A.SS, im.height * z // A.SS), Image.LANCZOS)
def old(n): w = n.endswith('_ww'); m, F = sheets.load('fighters' if n in FNAMES else 'enemies', n[:-3] if w else n); f = F['stand_ww' if w else 'stand'][0].convert('RGBA'); return crop(f)
def up(im, z): return im.resize((im.width * z, im.height * z), 0)
def font(s):
    for p in ('/mnt/c/Windows/Fonts/segoeuib.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, s)
    return ImageFont.load_default()
def page(L, labels, title=None, gap=34):
    """pictures next to each other on one floor"""
    top = (64 if title else 12) + 30; w = sum(i.width for i in L) + gap * (len(L) + 1); h = max(i.height for i in L) + top + 22; S = Image.new('RGB', (w, h), BG); d = ImageDraw.Draw(S); x = gap
    if title: d.text((gap, 14), title, fill=(245, 240, 230), font=font(34))
    for i, t in zip(L, labels): S.paste(i, (x, h - 22 - i.height), i); d.text((x, top - 32), t, fill=(196, 188, 214), font=font(20)); x += i.width + gap
    return S

def frame(n, a, i):
    """one picture of a move, with the streaks of light, on its whole canvas"""
    D = load(n, '%s_%d' % (a, i)); W, H, ax, ay = CAN[n]; im = Image.fromarray(look(n, D)[0], 'RGBA')
    if (n, a) == ('gargoyle', 'stone'):      # he turns to stone: the colours go out of him
        k = [0, 0, .25, .5, .75, .95, 1][i]; f = np.array(im).astype(float); g = f[..., :3] @ [.34, .42, .24]; g = np.round((g * 1.12 + 14) / 14) * 14; s = np.stack([g * .96, g, g * 1.06], -1); f[..., :3] = np.clip(f[..., :3] * (1 - k) + s * k, 0, 255); im = Image.fromarray(f.astype(np.uint8), 'RGBA')
    if hero(n):
        m = __import__('json').loads(str(D['mark']))
        if m.get('hit'):      # he lies on the ground: up or down until he really touches it (2 = in the middle of a small bounce)
            dy = ay + 5 - (7 if m['hit'] == 2 else 0) - im.getbbox()[3]; q = Image.new('RGBA', im.size); q.paste(im, (0, dy)); im = q
        if 'trail' not in D or str(D['trail']) == '[]': return im
        if n.endswith('_gold'): t = __import__('json').loads(str(D['trail'])); [q.update(c=((236, 150, 28), (255, 212, 84), (255, 250, 214))) for q in t]; D = {q: D[q] for q in D.files}; D['trail'] = np.array(__import__('json').dumps(t))
        return A.blur(im, D, ax, ay)
    if 'trail' not in D or str(D['trail']) == '[]': return im
    z = D['z']; k = z.shape[0] // H; z = z[:H * k, :W * k].reshape(H, k, W, k).min((1, 3)); q = np.pad(z, 1, mode='edge'); z = np.min([q[1 + y:1 + y + H, 1 + x:1 + x + W] for y in (-1, 0, 1) for x in (-1, 0, 1)], 0)
    return A.blur(im, D, ax, ay, (z > 918) & (z < 1e5))
def jobs_of(words):
    J = []
    for w in words:
        n, *q = w.split(':'); rows = [(r[0], r[1]) for r in ROWS[n]]
        for a, k in rows:
            if not q or a in q[0].split(','): J += [(n, a, i) for i in (range(k) if len(q) < 2 or q[1] == '*' else map(int, q[1].split(',')))]
    return J
def many(fn, L):
    from concurrent.futures import ProcessPoolExecutor      # unlike a Pool it stops with an error when a worker dies, instead of waiting for ever
    with ProcessPoolExecutor(min(int(os.environ.get('POOL') or 4), max(1, len(L)))) as p: return list(p.map(tidy, [fn] * len(L), L, chunksize=4))
def tidy(fn, j):
    """one picture, and then the memory is given back: each leaves about 34 MB in loops that Python only clears now and then"""
    import gc, cv2; cv2.setNumThreads(1); r = fn(*j); gc.collect(); return r
def contact(J, out, z=1.0, width=1900):
    """all pictures of some moves, one row per move"""
    F = dict(zip(J, many(frame, J))); S = []; rows = list(dict.fromkeys(j[:2] for j in J))
    for n, a in rows:
        L = [F[j] for j in J if j[:2] == (n, a)]; bb = [f.getbbox() for f in L if f.getbbox()] or [(0, 0, 9, 9)]; b = (min(q[0] for q in bb), min(q[1] for q in bb), max(q[2] for q in bb), max(q[3] for q in bb)); L = [f.crop(b) for f in L]; w, h = L[0].size; im = Image.new('RGBA', (w * len(L), h)); [im.paste(f, (k * w, 0)) for k, f in enumerate(L)]; fl = CAN[n][3] - b[1]; d = ImageDraw.Draw(im); g = Image.new('RGBA', im.size); ImageDraw.Draw(g).line((0, fl, im.width, fl), fill=(255, 255, 255, 60)); g.alpha_composite(im); S.append(('%s %s' % (n, a), g.resize((max(1, int(im.width * z)), max(1, int(h * z))), Image.LANCZOS if z < 1 else 0)))
    x = y = rh = 0; P = []
    for t, im in S:
        if x and x + im.width > width: x = 0; y += rh + 16; rh = 0
        P.append((t, im, x, y)); x += im.width + 16; rh = max(rh, im.height)
    o = Image.new('RGB', (max(p[2] + p[1].width for p in P), y + rh + 16), (92, 88, 104)); d = ImageDraw.Draw(o)
    for t, im, x, y in P: o.paste(im, (x, y + 14), im); d.text((x, y), t, fill=(255, 255, 180))
    o.save(out); print(out, o.size)
def herosheet(n):
    """the sheet of a Fighter into extras/art/fighters. The boxes for hits stay those of the game so far; where hands and eyes are comes from the new pictures"""
    js = __import__('json'); J = jobs_of([n]); F = dict(zip(J, many(frame, J))); W, H, ax, ay = CAN[n]; bb = [f.getbbox() for f in F.values()]; x0, y0, x1, y1 = min(b[0] for b in bb) - 2, min(b[1] for b in bb) - 2, max(b[2] for b in bb) + 2, max(b[3] for b in bb) + 2
    assert min(x0, y0) >= 0 and x1 <= W and y1 <= H, ('canvas too small', x0, y0, x1, y1); k = max(ax - x0, x1 - ax); k += k % 2; x0, x1 = ax - k, ax + k; y1 += (y1 - y0) % 2; w, h = x1 - x0, y1 - y0; rows = ROWS[n]; S = Image.new('RGBA', (w * max(r[1] for r in rows), h * len(rows)))
    for j, r in enumerate(rows): [S.paste(F[(n, r[0], i)].crop((x0, y0, x1, y1)), (i * w, j * h)) for i in range(r[1])]
    hands, eyes = {}, {}
    for a, m, *_ in rows:
        hands[a], eyes[a] = [], []
        for i in range(m):
            D = load(n, '%s_%d' % (a, i)); M = js.loads(str(D['mark'])); dy = 0
            if M.get('hit'): q = Image.fromarray(look(n, D)[0], 'RGBA').getbbox()[3]; dy = q - (ay + 5 - (7 if M['hit'] == 2 else 0))      # the picture was moved, and with it
            hands[a] += [round(v) for c in ('cf', 'cn') for v in (M[c][0], M[c][1] + dy)]; e = M.get('eyes') or [*M['en'], *M['ef']]; eyes[a] += [round(e[0]), round(e[1] + dy), round(e[2]), round(e[3] + dy)] if M.get('front', 1) > .08 else [999, 0, 999, 0]
    old = sheets.load('fighters', n)[0]; keep = {q: old[q] for q in ('sf', 'body', 'hit', 'weapon') if q in old}; sheets.save('fighters', n, S, dict(w=w, h=h, ax=ax - x0, ay=ay - y0, res=1.5, rows=[list(r) for r in rows], **keep, hands=hands, eyes=eyes)); print(n, w, h, S.size)
def sheet(n):
    if hero(n): return herosheet(n)
    """the sheet of one boss into extras/art/enemies (then run pack.py)"""
    J = jobs_of([n]); F = dict(zip(J, many(frame, J))); W, H, ax, ay = CAN[n]; bb = [f.getbbox() for f in F.values()]; x0, y0, x1, y1 = min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb)
    if min(x0, y0) == 0 or x1 == W or y1 == H: print('  %s touches the edge of its canvas' % n, (x0, y0, x1, y1), (W, H))
    k = max(ax - x0, x1 - ax) + 1; x0, x1 = max(0, ax - k), min(W, ax + k); w, h = x1 - x0, y1 - y0; rows = ROWS[n]; S = Image.new('RGBA', (w * max(r[1] for r in rows), h * len(rows)))
    for j, r in enumerate(rows): [S.paste(F[(n, r[0], i)].crop((x0, y0, x1, y1)), (i * w, j * h)) for i in range(r[1])]
    if n == 'dragon_boss':      # where his mouth is, for the fire: deep inside and between the lips, x and y for every picture
        INFO[n]['mouth'] = {r[0]: [v for i in range(r[1]) for M in [__import__('json').loads(str(load(n, '%s_%d' % (r[0], i))['mark']))] for v in M['deep'] + M['lips']] for r in rows if r[0] == 'range' or r[0].startswith('aim')}
    sheets.save('enemies', n, S, dict(w=w, h=h, ax=ax - x0, ay=ay - y0, rows=[list(r) for r in rows], **INFO[n])); print(n, w, h, S.size)
def props(names=()):
    """what they throw and drop, into extras/art/effects, on a canvas as large as it has to be"""
    from bossrows import PROPS
    for n in names or PROPS:
        J = jobs_of([n]); F = {j: frame(*j) for j in J}; m, _ = sheets.load('effects', PROPS[n]); W, H, ax, ay = CAN[n]; bb = [f.getbbox() for f in F.values()]
        x0, x1, y0, y1 = min(ax - m['ax'], *(b[0] for b in bb)), max(ax - m['ax'] + m['w'], *(b[2] for b in bb)), min(ay - m['ay'], *(b[1] for b in bb)), max(ay - m['ay'] + m['h'], *(b[3] for b in bb)); w, h = x1 - x0, y1 - y0; rows = ROWS[n]; S = Image.new('RGBA', (w * max(r[1] for r in rows), h * len(rows)))
        if n == 'p_twigseg': x0, x1, w = ax, ax + 32, 32; S = Image.new('RGBA', (w, h))      # one turn of the vine: length after length without a seam
        if n == 'p_kunaiground': [f.paste((0, 0, 0, 0), (0, ay + 1, f.width, f.height)) for f in F.values()]      # the point is in the soil
        for j, r in enumerate(rows): [S.paste(F[(n, r[0], i)].crop((x0, y0, x1, y1)), (i * w, j * h)) for i in range(r[1])]
        sheets.save('effects', PROPS[n], S, {**m, 'w': w, 'h': h, 'ax': ax - x0, 'ay': ay - y0, 'rows': [list(r) for r in rows]}); print(PROPS[n], w, h)
def marks(words):
    """where hands, mouths and lips are, seen from the point he stands on (x, y up)"""
    for j in jobs_of(words): print(*j, str(load(j[0], '%s_%d' % j[1:])['mark']))

if __name__ == '__main__':
    if sys.argv[1] in ('--anim', '--draw', '--make', '--marks', '--props'):
        k, *w = [q for q in sys.argv[1:] if q != '--old']
        if k == '--marks': marks(w); sys.exit()
        if k == '--props': props(w); sys.exit()
        if k == '--make': [sheet(n) for n in w]; sys.exit()
        out, z, w = w[0], float(w[1]), w[2:]; J = jobs_of(w)
        if '--old' not in sys.argv: os.environ.get('FILL') or [os.path.exists(f) and os.remove(f) for f in (os.path.join(DIR, '%s_%s_%d.npz' % j) for j in J)]; render(J)
        J = [j for j in J if os.path.exists(os.path.join(DIR, '%s_%s_%d.npz' % (SAME.get(j[0], j[0]), *j[1:])))]; contact(J, out, z); sys.exit()
    a = [q for q in sys.argv[1:] if q != '--old']; keep = '--old' in sys.argv
    if a[0] == '--see':
        out, z = a[1], int(a[2]); J = [tuple(q.split(':')) if ':' in q else (q, 'stand') for q in a[3:]]
        if not keep: render(J)
        J = [j for j in J if os.path.exists(os.path.join(DIR, '%s_%s.npz' % j))]; Q = [page([up(sprite(*j), z) for j in J[k:k + 4]], ['%s %s' % j for j in J[k:k + 4]]) for k in range(0, len(J), 4)]; S = Image.new('RGB', (max(q.width for q in Q), sum(q.height for q in Q)), BG); [S.paste(q, (0, sum(o.height for o in Q[:k]))) for k, q in enumerate(Q)]; S.save(out)
    else:
        folder = a[1]; names = a[2:] or list(NAMES); J = [(n, k) for n in names for k in ('stand', 'show')]; os.makedirs(folder, exist_ok=True)
        if not keep: render(J)
        for n in names:
            z = 2 if n in ('dragon_boss', 'god') else 4 if n in FNAMES else 3; page([up(old(n), z), model(n, 'stand', z), up(sprite(n, 'stand'), z), up(sprite(n, 'show'), z)], ['Now', 'New 3D model', 'New sprite', 'In action'], {**NAMES, **FNAMES}[n]).save(os.path.join(folder, n + '.png')); print(n)
