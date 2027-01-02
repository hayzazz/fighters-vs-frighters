"""The background of the Sinister Sector (scenery 16): models from Blender (sector3d.py), put together like every other stage (stages.py).
    python3 extras/tools/r3d/sector.py [--old]      writes extras/art/stages/*_16*; then run pack.py"""
import sys
from stages import *
import alienpix as A
from sector3d_info import PROPS
HZ = 296
def models(old):
    if not old: A.render([(k, 'x', i) for k, v in PROPS.items() for i in range(v[0])])
def get(k, i=0, tn=None, flip=False):
    """a model -> (picture, foot x, foot y)"""
    D = np.load(os.path.join(A.DIR, '%s_x_%d.npz' % (k, i)), allow_pickle=False); a, _ = A.pixels(D, k != 'smoke'); W_, H_, ax, ay = PROPS[k][1]; im = Image.fromarray(a, 'RGBA'); b = im.getbbox(); im = im.crop(b); ax, ay = ax - b[0], ay - b[1]
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT); ax = im.width - ax
    return (tint(im, *tn) if tn else im), ax, ay
def row(k, tn=None):
    n, (W_, H_, ax, ay), _ = PROPS[k]; f = [Image.fromarray(A.pixels(np.load(os.path.join(A.DIR, '%s_x_%d.npz' % (k, i)), allow_pickle=False), k != 'smoke')[0], 'RGBA') for i in range(n)]; f, ax, ay = trim(f, ax, ay); return [tint(q, *tn) if tn else q for q in f], ax, ay
GL = {'A': '01110 10001 10001 11111 10001 10001 10001', 'C': '01111 10000 10000 10000 10000 10000 01111', 'D': '11110 10001 10001 10001 10001 10001 11110', 'E': '11111 10000 10000 11110 10000 10000 11111', 'G': '01111 10000 10000 10011 10001 10001 01111', 'I': '111 010 010 010 010 010 111', 'N': '10001 11001 11101 10111 10011 10001 10001',
      'O': '01110 10001 10001 10001 10001 10001 01110', 'R': '11110 10001 10001 11110 10100 10010 10001', 'S': '01111 10000 10000 01110 00001 00001 11110', 'T': '11111 00100 00100 00100 00100 00100 00100', 'W': '10001 10001 10001 10101 10101 11011 10001', 'K': '10001 10010 10100 11000 10100 10010 10001', 'P': '11110 10001 10001 11110 10000 10000 10000', 'U': '10001 10001 10001 10001 10001 10001 01110', '!': '1 1 1 1 1 0 1', ' ': '00 00 00 00 00 00 00'}
def words(im, cx, y, t, col):
    G = [GL[c].split() for c in t]; x = round(cx - (sum(len(g[0]) + 1 for g in G) - 1) / 2)
    for g in G:
        for j, r in enumerate(g):
            for i, b in enumerate(r):
                if b == '1': im.putpixel((x + i, y + j), (*col, 255))
        x += len(g[0]) + 1
def board(i):
    im, ax, ay = get('board', i); r = (2, -4, 5, 0)[i]; t = Image.new('RGBA', im.size); red, ink = (168, 40, 40), (34, 28, 34)
    if i == 0: words(t, ax, ay - 9, 'DO NOT', red); words(t, ax, ay + 2, 'ENTER', red)
    if i == 1: words(t, ax, ay - 15, 'WARNING!', ink); words(t, ax, ay - 4, 'RESTRICTED', ink); words(t, ax, ay + 7, 'AREA', ink)
    if i == 2: words(t, ax, ay - 8, 'KEEP', red); words(t, ax, ay + 1, 'OUT', red)
    if i == 3: d = ImageDraw.Draw(t); d.rectangle((ax - 2, ay - 7, ax + 1, ay + 3), fill=(*ink, 255)); d.rectangle((ax - 2, ay + 6, ax + 1, ay + 9), fill=(*ink, 255))
    t = t.rotate(r, resample=Image.NEAREST, center=(ax, ay)); im.alpha_composite(t); return im, ax, ay
def fence(S, tn):
    """chain link between steel posts, three strands and a roll of razor wire on top, torn open in places. (The wire itself is one pixel thin and is drawn as lines; the rest is modelled.)"""
    M = Layer(300); rnd = random.Random(8); a = np.array(M.im); top, bot = HZ - 88, 300; Y, X = np.mgrid[0:300, 0:W]; holes = [(190, 268, 33, 40), (588, 252, 27, 33), (770, 290, 42, 32)]; d = np.full((300, W), 9.)
    for x, y, rx_, ry_ in holes: q = np.hypot((X - x) / rx_, (Y - y) / ry_) + .13 * np.sin(np.arctan2(Y - y, X - x) * 5 + x) + .08 * np.sin(np.arctan2(Y - y, X - x) * 9); d = np.minimum(d, q)
    net = ((X + Y) % 10 == 0) | ((X - Y) % 10 == 0); on = net & (Y >= top) & (Y < bot) & (d > 1); a[on] = (112, 124, 140, 255); a[on & ((X + Y) % 10 == 0)] = (82, 92, 108, 255); a[(Y >= top) & (Y <= top + 1)] = (130, 142, 158, 255); M.im = Image.fromarray(a, 'RGBA'); D = ImageDraw.Draw(M.im)
    for x, y, rx_, ry_ in holes:      # the cut ends curl away from the hole
        for k in range(26):
            t = k * math.tau / 26; r = 1.0; px, py = x + rx_ * math.cos(t), y + ry_ * math.sin(t)
            if py > 298 or py < top + 3: continue
            q = rnd.uniform(3, 8); D.line([(px, py), (px - q * math.cos(t + .7) * .8, py - q * math.sin(t + .7) * .8), (px - q * math.cos(t + 1.5), py - q * math.sin(t + 1.5) * .7)], fill=(196, 206, 220, 255))
    e_ = (np.abs(d - 1.03) < .035) & (Y >= top) & (Y < bot); a = np.array(M.im); a[e_] = (150, 162, 178, 255); M.im = Image.fromarray(a, 'RGBA'); D = ImageDraw.Draw(M.im)
    for k, (dx, dy) in enumerate(((-2, -5), (-5, -9), (-9, -13))):      # the strands on the arms, a little slack between the posts
        for x in range(W):
            y = round(top + dy + 2.2 * math.sin(math.pi * ((x - dx) % 96) / 96)); M.im.putpixel((x, y), (120, 130, 146, 255))
            if (x + k * 5) % 15 == 0: [M.im.putpixel(((x + i) % W, y + j), (186, 194, 206, 255)) for i, j in ((-1, -1), (1, 1), (1, -1), (-1, 1))]
    for k in range(W // 8 + 1):
        x = k * 8; y = top - 20 + round(1.5 * math.sin(k * .8)); c = (168, 178, 192, 255) if k % 2 else (104, 114, 130, 255)
        for o in (-W, 0, W): D.ellipse((x - 6 + o, y - 8, x + 6 + o, y + 8), outline=c)
        if k % 2: [M.im.putpixel(((x + i) % W, y + j), (214, 220, 230, 255)) for i, j in ((-6, -2), (6, 2), (0, -9), (0, 9))]
    p = get('post')
    for x in range(0, W, 96): one((p[0], p[1], p[2]), x + 48, 300, M)
    M.im = tint(M.im, *tn); M.im.putalpha(Image.fromarray((np.array(M.im)[..., 3] > 0).astype(np.uint8) * 255)); return M
def stage16():
    """the Sinister Sector: a dirt road along the fence of an airfield nobody is supposed to know about, and what came down on it"""
    S = Stage(16); rnd = random.Random(16); f = sky(['#070a1c', '#0b1230', '#111f44', '#163252', '#1f4c5c', '#35706a'], n=34)
    a = np.array(f.im).astype(float); Y, X = np.mgrid[0:300, 0:W]; q = fbm(X.astype(float), Y * 2., 210, 5, 4); b_ = np.exp(-((Y - 74 - 34 * np.sin(X / W * math.tau)) / 30.) ** 2) * (q > .46) * (.5 + .5 * (q > .56)); a[..., :3] += b_[..., None] * np.array((26, 24, 46)); f.im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    stars(f, rnd, 330, 235, ['#ffffff', '#c8d8ff', '#8c9cd0', '#6674a8', '#f8e8c8'])
    for _ in range(17): x, y = rnd.randrange(4, W - 4), rnd.randrange(6, 170); [f.im.putpixel((x + i, y + j), c) for i, j, c in ((0, 0, (255, 255, 255, 255)), (1, 0, (150, 170, 220, 255)), (-1, 0, (150, 170, 220, 255)), (0, 1, (150, 170, 220, 255)), (0, -1, (150, 170, 220, 255)))]
    hills(f, 23, 322, 62, '#16283c', fog=('#1c4050', .5)); hills(f, 41, 326, 40, '#14202e', fog=('#183444', .35)); f.fog('#3c8078', 236, 300, .26); S.img['bg_far_16'] = f.im
    hz = ('#1f4656', .34); S.add('ship', row('ship', hz), 'far', [(520, 268, 0)], fps=0)      # far out in the desert, in the haze
    S.add('smoke2', row('smoke', hz), 'far', [(472, 229, .4)], fps=4, a=.75); S.add('smoke', row('smoke', hz), 'far', [(556, 258, 0)], fps=5, a=.85); S.add('shipglow', ([Image.new('RGBA', (2, 2), (255, 138, 60, 1))], 1, 1), 'far', [(560, 244, 0)], fps=0, glow=['#a050ff', 26, .18])
    S.add('ufo', row('ufo'), 'sky', [(0, 62, 0), (0, 118, .55)], fps=9, fly=74)
    b = Layer(300); tn = ('#1a3448', .24); X2 = np.array(b.im); X2[254:300] = (*hx('#26343e'), 255); X2[254:256] = (*hx('#466068'), 255); X2[268:292] = (*hx('#303c48'), 255); b.im = Image.fromarray(X2, 'RGBA')      # the runway and its lamps
    for x in range(0, W, 40): b.im.paste((*hx('#8c9498'), 255), (x, 280, x + 18, 281))
    one(get('hangar', 0, flip=True), 872, 262, b, tint=tn); one(get('jet', 0), 690, 273, b, tint=('#1a3448', .12))      # (few things, far apart: no more than one hangar and one jet)
    for x in range(12, W, 48):
        for y in (267, 292): c = '#8cc8ff' if x % 96 == 12 else '#ffd888'; b.im.paste((*hx(c), 255), (x, y - 2, x + 2, y)); b.im.paste((*hx('#50708c'), 255), (x - 1, y, x + 3, y + 1))
    b.fog('#3c8078', 200, 300, .10); S.img['bg_back_16'] = b.im
    S.add('tower', row('tower', tn), 'back', [(150, 262, 0)], fps=1); S.add('radar', row('radar', tn), 'back', [(330, 264, 0)], fps=5)
    mt = ('#0e1a2c', .16); S.img['bg_mid_16'] = fence(S, mt).im
    for k, i, at_ in (('sign1', 0, (96, 300 - 62, 0)), ('sign2', 1, (384, 300 - 58, 0)), ('sign3', 2, (672, 300 - 62, 0)), ('sign4', 3, (480, 300 - 66, 0))): r = board(i); S.add(k, ([tint(r[0], '#0e1a2c', .10)], r[1], r[2]), 'mid', [at_], fps=0)
    S.add('flood', row('flood', mt), 'mid', [(288, 300, 0), (1248, 300, .5)], fps=0, flick=.62, span=1920); S.add('floodglow', ([Image.new('RGBA', (2, 2), (255, 246, 216, 1))], 1, 1), 'mid', [(288, 136, 0), (1248, 136, 0)], fps=0, span=1920, glow=['#d8ecff', 46, .16])
    for i in range(11): x = i * 88 + rnd.randint(-22, 22); r = get('scrub', i % 4); M = Image.fromarray(np.array(S.img['bg_mid_16'])); l = Layer(300); l.im = M; one(r, x, 302, l, tint=('#14222e', .34)); S.img['bg_mid_16'] = l.im
    X, Y = floor_xy(); q = fbm(X, Y * 2.8, 220, 61, 4); n = fbm(X, Y, 26, 63, 3); yy = Y / Y.max(); ed = np.minimum(yy, 1 - yy) + .11 * (q - .5) + .05 * (n - .5); sand = ed < .10; rut = np.zeros(X.shape, bool); tread = np.zeros(X.shape, bool)
    for c in (.30, .41, .64, .75): w_ = np.abs(yy + .035 * (fbm(X, Y * 0 + 40, 320, 65, 2) - .5) - c); rut |= w_ < .017 + .010 * (n - .5); tread |= (w_ < .013) & (np.mod(X + Y * .8, 11) < 4.5)
    m = Mats(dirt='#705a4c', pale='#846a56', dark='#5c4a42', rut='#4a3a36', tread='#3c302e', sand='#5f5c4c', sand2='#6e6a54'); Mx = np.where(n > .61, m('pale'), np.where(q < .42, m('dark'), m('dirt'))); Mx = np.where(rut, m('rut'), Mx); Mx = np.where(tread, m('tread'), Mx); Mx = np.where(sand, np.where(n > .53, m('sand2'), m('sand')), Mx)
    H = 14 * q + 9 * n + 2 * fbm(X, Y, 12, 3, 1) - 4.5 * rut + 3 * sand; g = relief(H, Mx, m, 1.0, .66, .62); g.im = tint(g.im, '#16243c', .20); lip(g, '#101a22'); k4 = ('#16243c', .24)
    for i, (x, y) in enumerate(spots(rnd, 50, 12, 236, 38)):
        if y < 30 or y > 214: r = get('scrub', i % 4); drop(g, tint(r[0], *k4), x, y, r[1], r[2])
        elif i % 7 == 3: r = get('wreck', i // 7 % 4); drop(g, tint(r[0], '#16243c', .14), x, y, r[1], r[2], 11)
        else: r = get('rock', i % 6); drop(g, tint(r[0], *k4), x, y, r[1], r[2], 8)
    S.img['bg_ground_16'] = g.im; return S
if __name__ == '__main__':
    models('--old' in sys.argv); THIN[0] = .5; bgcore.CALM[:] = (.66, .74); S = stage16(); os.makedirs(OUTD, exist_ok=True)
    for f in os.listdir(OUTD):
        if f.startswith('bg_prop_16_'): os.remove(os.path.join(OUTD, f))
    for k, im in S.img.items(): im.save(os.path.join(OUTD, k + '.png'))
    json.dump(S.props, open(os.path.join(OUTD, 'props_16.json'), 'w')); print('stage 16', len(S.props), 'moving pieces')
