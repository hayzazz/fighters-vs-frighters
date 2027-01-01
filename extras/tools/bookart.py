"""The Compendium: its leather cover and one leaf of old paper, in the pixels of the game. Writes pics/cover.webp and pics/page.webp.   python3 extras/tools/bookart.py"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import sheets
W, H = 430, 452; R = np.random.RandomState(7); OUT = os.path.join(D, '..', '..', 'pics')
GOLD = np.array([(66, 38, 10), (124, 78, 20), (190, 134, 36), (236, 190, 78), (255, 236, 160)], float)
def noise(cell, seed=0):
    r = np.random.RandomState(seed); g = r.rand(H // cell + 3, W // cell + 3); return np.array(Image.fromarray((g * 255).astype('u1')).resize(((W // cell + 3) * cell, (H // cell + 3) * cell), Image.BICUBIC))[:H, :W] / 255.
def steps(v, pal): return np.array(pal, float)[np.clip((v * len(pal)).astype(int), 0, len(pal) - 1)]
Y, X = np.mgrid[0:H, 0:W]; edge = np.minimum(np.minimum(X, W - 1 - X), np.minimum(Y, H - 1 - Y))
def gold(a, m, light=None):
    """a stamped shape: lit from the upper left, a dark line round it where it is pressed into the leather"""
    sh = lambda dx, dy: np.roll(np.roll(m, dy, 0), dx, 1); up, lo = m & ~sh(1, 1), m & ~sh(-1, -1); rim = (sh(1, 0) | sh(-1, 0) | sh(0, 1) | sh(0, -1) | sh(1, 1)) & ~m
    a[rim] = a[rim] * .35; a[m] = GOLD[2] if light is None else GOLD[np.clip(light, 0, 4)][m]; a[lo] = GOLD[1]; a[up] = GOLD[4] if light is None else GOLD[3]
def cover():
    v = .30 * noise(46, 1) + .22 * noise(17, 2) + .16 * noise(6, 3) + .22 * R.rand(H, W) + .10; v -= np.clip(34 - edge, 0, 34) / 34. * .26; v += .10 * np.exp(-((X - W * .45) ** 2 + (Y - H * .36) ** 2) / 24000.)
    a = steps(v, [(34, 17, 10), (48, 25, 14), (64, 34, 19), (80, 44, 24), (96, 54, 30), (112, 66, 37)]); r = R.rand(H, W)
    for _ in range(26):      # creases and scratches
        x, y, t = R.randint(20, W - 20), R.randint(20, H - 20), R.rand() * 6.3
        for k in range(R.randint(8, 34)): t += R.randn() * .2; x += np.cos(t); y += np.sin(t); i, j = int(y) % H, int(x) % W; a[i, j] *= .72; a[(i + 1) % H, j] = np.minimum(255, a[(i + 1) % H, j] * 1.12)
    a[:, :26] *= .62; a[:, 26:28] *= .35; a[:, 28:30] *= 1.25      # the hinge at the back
    m = np.zeros((H, W), bool); q = Image.new('1', (W, H)); d = ImageDraw.Draw(q)
    for o, w in ((20, 3), (27, 1)): d.rectangle((30 + o - 8, o, W - 1 - o, H - 1 - o), outline=1, width=w)
    gold(a, np.array(q)); q = Image.new('1', (W, H)); d = ImageDraw.Draw(q)
    for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):      # metal corners
        P = lambda x, y: ((W - 1 - x) if sx else 36 + x, (H - 1 - y) if sy else y); d.polygon([P(0, 0), P(58, 0), P(50, 10), P(34, 14), P(26, 26), P(14, 34), P(10, 50), P(0, 58)], fill=1)
    M = np.array(q); lt = np.clip((1.2 + 2.2 * noise(9, 5) + (edge < 3) * 1.).astype(int), 1, 3); gold(a, M, lt); q = Image.new('1', (W, H)); d = ImageDraw.Draw(q)
    for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)): x, y = (W - 15 if sx else 50), (H - 15 if sy else 14); d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=1)
    gold(a, np.array(q)); im = Image.fromarray(a.clip(0, 255).astype('u1')).convert('RGBA')
    # the title
    f = ImageFont.truetype(os.path.join(D, 'font', 'texgyrepagella-bold.otf'), 54); q = Image.new('1', (W, H)); d = ImageDraw.Draw(q); w = d.textlength('Compendium', font=f); cx = (30 + W) / 2; d.text((cx - w / 2, 110), 'Compendium', 1, font=f, anchor='ls'); a = np.array(im.convert('RGB')).astype(float); T = np.array(q); l = np.clip(4 - ((Y - 66) // 14), 1, 4); gold(a, T, l)
    # crossed swords and a skull in a ring
    q = Image.new('1', (W, H)); d = ImageDraw.Draw(q); cy = 268; [d.ellipse((cx - r_, cy - r_, cx + r_, cy + r_), outline=1, width=w_) for r_, w_ in ((104, 4), (95, 1))]
    for k in range(24): t = k * np.pi / 12; x, y = cx + np.cos(t) * 112, cy + np.sin(t) * 112; d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=1)
    gold(a, np.array(q)); im = Image.fromarray(a.clip(0, 255).astype('u1')).convert('RGBA')
    def stamp(s, z, x, y):
        s = s.convert('RGBA'); s = s.crop(s.getbbox()); s = s.resize((s.width * z, s.height * z), 0); b = np.array(s).astype(float); L = b[..., :3] @ (.3, .59, .11) / 255; b[..., :3] = GOLD[np.clip((L * 4.8).astype(int), 0, 4)]; b[..., 3] = (b[..., 3] > 128) * 255; im.alpha_composite(Image.fromarray(b.astype('u1'), 'RGBA'), (int(x - s.width / 2), int(y - s.height / 2)))
    _, F = sheets.load('effects', 'perk_icons'); I = list(F.values())[0]; stamp(I[22], 5, cx, cy + 4)
    _, F = sheets.load('enemies', 'skeleton_archer'); k = F['stand'][0].convert('RGBA'); k = k.crop(k.getbbox()); k = k.crop((10, 0, 48, 37)); stamp(k, 2, cx, cy - 6); im.convert('RGB').save(os.path.join(OUT, 'cover.webp'), lossless=True, method=6); return im
def page():      # a right-hand page: the fold is on its left. The left-hand one is the same, turned round
    v = .50 + .26 * noise(70, 11) + .14 * noise(23, 12) + .08 * noise(7, 13) + .07 * R.rand(H, W); v -= np.clip(26 - X, 0, 26) / 26. * .34; v -= np.clip(14 - np.minimum(np.minimum(W - 1 - X, Y), H - 1 - Y), 0, 14) / 14. * .20
    a = steps(v, [(132, 100, 62), (150, 116, 74), (168, 134, 88), (186, 152, 102), (200, 168, 116), (212, 182, 130), (222, 194, 143), (229, 203, 154), (234, 210, 163), (238, 216, 171)])
    for _ in range(46): x, y = R.randint(8, W - 8), R.randint(8, H - 8); a[y:y + R.randint(1, 3), x:x + R.randint(1, 3)] *= .84
    t = np.array([int(2 * n) for n in noise(9, 21)[:, 5]]); a[X > W - 2 - t[Y[:, 0]][:, None]] *= .8; Image.fromarray(a.clip(0, 255).astype('u1')).save(os.path.join(OUT, 'page.webp'), lossless=True, method=6); return Image.fromarray(a.clip(0, 255).astype('u1'))
if __name__ == '__main__':
    c, p = cover(), page(); S = Image.new('RGB', (W * 2 + 20, H)); S.paste(c.convert('RGB'), (0, 0)); S.paste(p, (W + 20, 0)); S.save('/tmp/bookart.png'); print([os.path.getsize(os.path.join(OUT, n)) for n in ('cover.webp', 'page.webp')])
