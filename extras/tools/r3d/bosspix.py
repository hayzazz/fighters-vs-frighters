"""The remade bosses: rendered in Blender (bosses3d.py), then turned into pixels by the rules of alienpix.py. So far these are proposals: a standing picture and one in action. Nothing here goes into the game yet.
    python3 extras/tools/r3d/bosspix.py --see /tmp/a.png 3 zombie_boss pharaoh_boss:show       a look at the pixels (--old: with the renders that are there)
    python3 extras/tools/r3d/bosspix.py --sheet <folder> [names]                               one page for every boss: now, the 3D model, the new sprite, in action
The renders stay in $BOSSES (~/fvf-bosses)."""
import os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import alienpix as A, sheets
from bossrows import NAMES, CAN, COL
DIR = os.environ.get('BOSSES') or os.path.expanduser('~/fvf-bosses'); BG = (62, 58, 76)
A.COL.update(COL); A.SHINY = A.SHINY + ('gold', 'steel', 'blade', 'gem', 'glass', 'iron', 'wet', 'porc')

def render(jobs):
    os.makedirs(DIR, exist_ok=True); n = min(len(jobs), int(os.environ.get('PROCS') or 8)); R = [subprocess.Popen([A.BLENDER, '-b', '--factory-startup', '-P', os.path.join(HERE, 'bosses3d.py'), '--', DIR, str(A.SS), *['%s:%s' % j for j in jobs[k::n]]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for k in range(n)]
    done = set()
    for t in [p.communicate()[0] for p in R]:
        [print(l) for l in t.split('\n') if l.startswith('WRIST')]; done |= set(re.findall(r'^BOSS (\S+)', t, re.M))
        if 'FAILED' in t or 'Traceback' in t: print('\n'.join([l for l in t.split('\n') if re.search(r'FAILED|Error|line \d+', l)][:14]))
    miss = ['%s:%s' % j for j in jobs if '%s:%s' % j not in done]
    if miss: print('not rendered:', *miss)
def load(n, a): return np.load(os.path.join(DIR, '%s_%s.npz' % (n, a)), allow_pickle=False)
def crop(im): return im.crop(im.getbbox() or (0, 0, 2, 2))
def sprite(n, a): return crop(Image.fromarray(A.pixels(load(n, a))[0], 'RGBA'))
def model(n, a, z):
    """the render itself, smooth, as it looks before it becomes pixels"""
    D = load(n, a); mats = ['', *map(str, D['mats'])]; C = np.array([[0] * 3] + [[int(A.COL[m.rstrip('*')][i:i + 2], 16) for i in (1, 3, 5)] for m in mats[1:]], float); ma = D['ma']; lit = np.clip(D['lit'].astype(float), 0, 1.5); glow = np.array([m.endswith('*') for m in mats])[ma]
    f = np.where(glow, 1.05, .30 + .78 * lit)[..., None]; c = np.clip(C[ma] * f + 40 * np.clip(f - 1, 0, 1), 0, 255).astype(np.uint8); im = crop(Image.fromarray(np.dstack([c, (ma > 0) * np.uint8(255)]), 'RGBA')); return im.resize((im.width * z // A.SS, im.height * z // A.SS), Image.LANCZOS)
def old(n): m, F = sheets.load('enemies', n); f = F['stand'][0].convert('RGBA'); return crop(f)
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

if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if q != '--old']; keep = '--old' in sys.argv
    if a[0] == '--see':
        out, z = a[1], int(a[2]); J = [tuple(q.split(':')) if ':' in q else (q, 'stand') for q in a[3:]]
        if not keep: render(J)
        J = [j for j in J if os.path.exists(os.path.join(DIR, '%s_%s.npz' % j))]; Q = [page([up(sprite(*j), z) for j in J[k:k + 4]], ['%s %s' % j for j in J[k:k + 4]]) for k in range(0, len(J), 4)]; S = Image.new('RGB', (max(q.width for q in Q), sum(q.height for q in Q)), BG); [S.paste(q, (0, sum(o.height for o in Q[:k]))) for k, q in enumerate(Q)]; S.save(out)
    else:
        folder = a[1]; names = a[2:] or list(NAMES); J = [(n, k) for n in names for k in ('stand', 'show')]; os.makedirs(folder, exist_ok=True)
        if not keep: render(J)
        for n in names:
            z = 2 if n in ('dragon_boss', 'god') else 3; page([up(old(n), z), model(n, 'stand', z), up(sprite(n, 'stand'), z), up(sprite(n, 'show'), z)], ['Now', 'New 3D model', 'New sprite', 'In action'], NAMES[n]).save(os.path.join(folder, n + '.png')); print(n)
