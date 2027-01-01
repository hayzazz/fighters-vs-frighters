"""The title screen: John at a campfire at night. A small picture (480 x 270) that the game shows at twice its size, so one dot of it is two dots of the fight.
    python3 camp.py        then python3 ../pack.py     (files: art/camp)"""
import math, os, random, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sheets, moves, cast, hd, build3d as B, bosshands
from core import V
SIT = dict(fn=(27, 0, -7, 0), ff=(22, 0, 10, 0), px=0, py=-20, lean=13, twist=4, hip=0, hn=(27, 26, -10), hf=(31, 29, 8), nod=2, gn=.12, gf=.12, two=False, near='', weapon=None, noclear=1, nochest=1, sway=0, lag=0)
def sitcoat(b):
    """his coat when he sits: over the shoulders as always, but open in front, with a lap over each thigh and the tails hanging over the log behind him. No crossbow and no scabbard: nobody sits on those"""
    import outfits; from core import rz, ry
    s, m, T, pel = b.s, b.m, b.T, b.pel; sh, b.sheet = b.sheet, lambda *a, **k: None; cf, outfits._coatfront = outfits._coatfront, lambda *a, **k: None
    try: outfits.huntercoat(b)
    finally: del b.sheet; outfits._coatfront = cf
    R = [(T, 21, 7.4, 11.4), (T, 14, 8.6, 11.6), (T, 7, 8.6, 11.2), (np.eye(3), 1, 9.6, 12.0), (np.eye(3), -5, 12.0, 13.6), (np.eye(3), -10.5, 13.6, 14.8), (np.eye(3), -15.4, 14.6, 15.8)]; N = 15; G = []
    for r, (B_, y, rx, rz_) in enumerate(R):
        row = []
        for q in range(N): u = q / (N - 1) * 2 - 1; a = u * math.radians(82 + 2.5 * r); f = max(0, r - 3) * .45 * math.cos(u * 11); row.append(pel + B_ @ V(-math.cos(a) * (rx + f), y, math.sin(a) * (rz_ + f)))
        G.append(row)
    s.group()
    for r in range(len(R) - 1):
        for q in range(N - 1): s.quad(m('coat'), G[r][q], G[r][q + 1], G[r + 1][q + 1], G[r + 1][q], .8)
    s.group()
    for q in range(N - 1): s.cone(m('edge'), G[-1][q], G[-1][q + 1], 1.1)
    for sd in (1, -1):
        hip, knee, an, F = b.leg[sd]; d = knee - hip; s.group(1.2); s.cone(m('coat'), hip - d * .05, hip + d * .74, 7.6, 7.0); s.group(); s.cone(m('edge'), hip + d * .75, hip + d * .80, 6.9, 6.6)
def john(row, i, n):
    st = B.style_for('john', 'stand', 0); st = dict(st, weapon=None, outfit=['sitcoat']); w = 2 * math.pi * i / n; p = dict(moves.get(B.style_for('john', 'stand', 0), 'stand', 0, 6)); [p.pop(k, None) for k in ('sd',)]; p.update(SIT); b = math.sin(w); import outfits; outfits.sitcoat = sitcoat
    p['lean'] += 1.3 * b; p['py'] += .5 * b; p['nod'] += -1.2 * b; p['hn'] = (27, 27 + .8 * b, -11); p['hf'] = (31, 31 + .8 * b, 9); p['lag'] = .6 * b
    if row == 'warm': k = math.sin(2 * w); p['hn'] = (27 + 1.6 * k, 28 + .6 * b, -7); p['hf'] = (29 - 1.6 * k, 29 + .6 * b, 5); p['gn'] = p['gf'] = .3
    if row == 'look':      # somebody is there: his head comes up and turns, he listens, and goes back to the fire
        k = np.interp(i, (0, 1, 2, 3, 4, 5, 6, 7), (.35, .8, 1, 1, 1, 1, .7, .3)); p['nod'] = 2 - 12 * k; p['lean'] = 15 - 9 * k; p['twist'] = 4 + 22 * k; p['hn'] = (27 - 13 * k, 27 - 3 * k, -13); p['hf'] = (31 - 4 * k, 31 - 3 * k, 10); p['gn'] = p['gf'] = .12 + .6 * k
    b_ = cast.humanoid(st, p); return b_
WOOD = None
W2, H2, GY, FX, JX = 480, 270, 204, 196, 128      # the picture, where the ground is, where the fire is, where he sits
def frames(row, n, size=(120, 110, 50, 92)):
    import finish; o = []
    for i in range(n): b = john(row, i, n); finish.surfaces(b.s, b.m.l, 'john', 1.0); o.append(hd.pixels(b.s, b.m.l, *size))
    return o
def wood():
    """the logs, propped against each other in the middle of the flames, their feet glowing"""
    from stages import fin, scene, Mats, V as V_
    o = Image.new('RGBA', (96, 120))
    for x0, y0, x1, y1 in ((-4, 4, 4, 25), (-19, 1, 6, 21), (19, 0, -5, 20)):
        s = scene(8, 10); m = Mats(w=dict(ramp=['#1a0c08', '#3a1c10', '#6a3018', '#98481e', '#c8702c'], c='#6a3018'), e=dict(ramp=['#c04c14', '#f08428', '#ffb850', '#ffd878', '#fff0b8'], c='#ffb850')); a, b = V_(x0, y0, 0), V_(x1, y1, 0); s.group(); s.cone(m('w'), a, b, 3.7, 2.3); s.group(.2); s.ell(m('e'), a, (3.0, 2.8, 2.8)); r = fin(s, m, 70, 60, 35, 46); o.alpha_composite(r[0], (int(48 - r[1]), int(108 - 2 - r[2])))
    return o
def fire(i, n):
    """the campfire: a wide foot, three tongues that lean on each other, the wood in the middle of them with small flames in front, sparks"""
    import fxlib as L; from fx3d import SOFT_TH
    global WOOD; WOOD = WOOD or wood()
    w, h, ax, ay = 96, 120, 48, 108; F, X, Y = L.column(w, h, ax + 1, ay - 2, 66, 14, i, n, 4, True); F = F * .92
    for dx, hh, ww, sd in ((-14, 44, 9, 9), (15, 40, 9, 13), (-7, 56, 10, 21), (9, 52, 9, 27), (0, 22, 24, 33)): F = np.maximum(F, L.column(w, h, ax + dx, ay - 2, hh, ww, i, n, sd, True)[0] * .92)
    Q = F * 0
    for dx, hh, ww, sd in ((-19, 15, 5, 41), (-9, 22, 5, 47), (2, 15, 6, 53), (10, 24, 5, 59), (19, 14, 5, 67)): Q = np.maximum(Q, L.column(w, h, ax + dx, ay, hh, ww, i, n, sd, True)[0] * .92)
    im = L.stack(L.aura(F, (255, 96, 24), 6, ((.05, 26), (.14, 42))), L.ramp(F, 'fire', (92, 136, 178, 214, 242), SOFT_TH, out=False), WOOD, L.ramp(Q, 'fire', (92, 150, 200, 226, 246), SOFT_TH, out=False)); a = np.array(im); a[..., 3] = (a[..., 3] * np.clip((ay + 3 - Y) / 5, 0, 1)).astype(np.uint8); r = np.random.RandomState(5); D = []
    for k in range(9): ph = (r.rand() + i / n) % 1; D.append((ax + (r.rand() - .5) * 40 + 5 * math.sin(ph * 6 + k), ay - 20 - 84 * ph, 2 if ph < .4 else 1, L.R8['fire'][3 if ph < .5 else 2], int(240 * (1 - ph * .8))))
    return L.dots(Image.fromarray(a, 'RGBA'), D)
TREES = np.zeros((H2, W2), bool)      # every dot that belongs to a tree. The eyes in the title screen (EYES in js/game.js) must not touch it: python3 camp.py eyes
def scenery():
    from stages import fin, tint, dead_tree, pine, grass, pebble, log, fern, scene, Mats, V as V_, rend, bones, fbm
    rnd = random.Random(8); Y, X = np.mgrid[0:H2, 0:W2].astype(float); a = np.zeros((H2, W2, 4), np.uint8); a[..., 3] = 255
    cols = np.array([(4, 6, 14), (7, 10, 22), (11, 18, 32), (17, 30, 44), (24, 42, 54)], float); t = np.floor(np.clip(Y / GY, 0, .999) * 20) / 19 * 4; k = np.minimum(t.astype(int), 3); f = (t - k)[..., None]; a[..., :3] = cols[k] * (1 - f) + cols[k + 1] * f; im = Image.fromarray(a, 'RGBA')
    def put(r, x, y, col, amt, flip=False): q = tint(r[0], col, amt); q = q.transpose(Image.FLIP_LEFT_RIGHT) if flip else q; ax = q.width - r[1] if flip else r[1]; l = Image.new('RGBA', im.size); l.paste(q, (int(x - ax), int(y - r[2]))); im.alpha_composite(l)
    def trunks(n, col, w0, w1, seed, y1):      # bare trunks that go up past the edge of the picture
        r = random.Random(seed); d = np.zeros((H2, W2), bool)
        for i in range(n):
            x = (i + r.uniform(.1, .9)) * W2 / n; w = r.uniform(w0, w1); le = r.uniform(-.10, .10); wob = r.uniform(0, 6); c = x + le * (y1 - Y) + 1.6 * np.sin(Y * .045 + wob); hw = w * (.5 + .16 * np.clip((Y - y1 + 26) / 26, 0, 1) ** 2) * (1 - .22 * (y1 - Y) / y1) + .7 * np.sin(Y * .33 + wob * 3); d |= (np.abs(X - c) < hw) & (Y < y1)
            for b in range(3):      # a few boughs
                by = r.uniform(18, y1 - 60); s = r.choice((-1, 1)); L = r.uniform(16, 44) * w / 10; u = (X - (x + le * (y1 - by))) * s; d |= (u > 0) & (u < L) & (np.abs(Y - by + u * r.uniform(.4, .9) + 2.2 * np.sin(u * .3)) < np.maximum(.7, (1 - u / L) * w * .20))
        TREES[:] |= d; A = np.array(im); A[d, :3] = col; return Image.fromarray(A, 'RGBA')
    TREES[:] = False; im = trunks(11, (14, 24, 38), 5, 9, 3, GY - 10); put_fog = lambda y0, y1, c, m: None
    A = np.array(im).astype(float); fog = np.clip((Y - 120) / (GY - 120), 0, 1) ** 1.6 * .5; fog = np.floor(fog * 10) / 10; A[..., :3] = A[..., :3] * (1 - fog[..., None]) + np.array((34, 56, 66)) * fog[..., None]; im = Image.fromarray(A.astype(np.uint8), 'RGBA')
    im = trunks(8, (8, 14, 24), 10, 17, 11, GY - 2)
    b4 = np.array(im)
    for x, sd, H in ((36, 5, 120), (292, 9, 126), (420, 14, 140)): put(fin(*dead_tree(sd, H, 6), 220, 200, 110, 176), x, GY, '#070c16', .93)
    TREES[:] |= (np.array(im) != b4).any(-1)
    # the ground, darker with every step away from the fire
    q = fbm(np.mod(X, 960), (Y - GY) * 2.2 + 40, 60, 5, 3); n = fbm(X, Y * 2, 9, 7, 2); g = Y > GY - 4 + 3 * np.sin(X * .05) + 2 * (n - .5); d = np.hypot((X - FX), (Y - GY - 8) * 2.7); lit = np.select([d < 44, d < 78, d < 120, d < 172, d < 236], [1, .80, .58, .38, .22], .10); base = np.where((q > .53)[..., None], np.array((112, 82, 56)), np.where((n > .62)[..., None], np.array((96, 74, 50)), np.array((86, 62, 46)))); A = np.array(im).astype(float); c = base * lit[..., None] + np.array((6, 9, 16)) * (1 - lit[..., None]); c[..., 0] += 26 * np.clip(lit - .5, 0, 1); A[g, :3] = np.clip(c, 0, 255)[g]; im = Image.fromarray(A.astype(np.uint8), 'RGBA')
    dim = lambda x, y: min(.92, .18 + np.hypot(x - FX, (y - GY - 8) * 2.4) / 210)
    for i in range(34): x, y = rnd.uniform(4, W2 - 4), GY + rnd.uniform(-2, 62) ** 1.0; put(fin(*grass(i, 7, rnd.randint(6, 10), ('#5a6a40', '#3c4a30', '#7a8450')), 60, 40, 30, 30), x, y, '#060a12', dim(x, y)) if (abs(x - FX) > 34 or y > GY + 26) and not (abs(x - JX + 41) < 17 and y > GY - 3) else None      # (none in front of the sword)
    for i in range(9): x, y = rnd.uniform(10, W2 - 10), GY + rnd.uniform(4, 60); put(pebble(i, rnd.uniform(2.5, 5), '#7a7068'), x, y, '#060a12', dim(x, y)) if abs(x - FX) > 40 else None
    put(log(3, 74, 9), JX - 6, GY + 1, '#0c0a10', .34); put(bones(1, .8), FX + 74, GY + 22, '#0a0a10', .4)
    # his sword, in front of all the grass, driven into the ground beside him
    s = scene(16, 6); m = Mats(steel=dict(ramp=['#4a5a78', '#7488a6', '#a8bcd4', '#d6e4f2', '#ffffff'], c='#a8bcd4'), gold=dict(ramp=['#5a3a10', '#8a6020', '#c08c34', '#e4b85c', '#f8dc98'], c='#c08c34'), grip='#5a3520'); v = np.array((.14, .99, 0)); o = V_(0, -8, 0); q_ = lambda t, x=0, z=0: o + v * t + V_(x, 0, z); s.group(); s.quad(m('steel'), q_(0, -2.6), q_(0, 2.6), q_(46, 2.9), q_(46, -2.9), 1.0); s.group(.4); s.cone(m('gold'), q_(47, -8), q_(47, 8), 1.7); s.group(.3); s.cone(m('grip'), q_(48), q_(59), 1.6); s.ell(m('gold'), q_(61), (2.6, 2.6, 2.6)); r = fin(s, m, 60, 90, 30, 74); a_ = np.array(r[0]); a_[75:] = 0; put((Image.fromarray(a_, 'RGBA'), r[1], r[2]), JX - 44, GY + 3, '#0c0a10', .30)
    # stones in a ring: the far half here, the near half in front of the flames
    front = Image.new('RGBA', (W2, H2)); back = im
    for i in range(11):
        t_ = i / 11 * math.tau; x, y = FX + 27 * math.cos(t_), GY + 8 + 8.5 * math.sin(t_); r = pebble(30 + i, 5.6 + (i % 3), '#8a7e78'); q = tint(r[0], '#ff9040', .10); (back if math.sin(t_) < .1 else front).alpha_composite(q, (int(x - r[1]), int(y - r[2])))
    # what stands nearest: black shapes at the edges
    F_ = np.array(front); dk = np.zeros((H2, W2), bool); c = 6 + 5 * np.sin(Y * .03) + 2 * np.sin(Y * .21); dk |= X < c + 14 * np.clip((Y - 190) / 60, 0, 1) ** 2; dk |= Y > 252 + 5 * np.sin(X * .06) + 3 * np.sin(X * .31) - 14 * np.clip(1 - X / 60, 0, 1); F_[dk] = (3, 4, 9, 255); front = Image.fromarray(F_, 'RGBA')
    for i in range(26): x = rnd.uniform(0, W2); r = fin(*(fern(i, 26) if i % 3 == 0 else grass(i, 9, rnd.randint(12, 20))), 110, 70, 55, 56); l = Image.new('RGBA', front.size); l.paste(tint(r[0], '#03040a', .97), (int(x - r[1]), int(H2 - 12 + rnd.uniform(-6, 6) - r[2]))); front.alpha_composite(l)
    return back, front
def save(name, rows, w, h, ax, ay):
    S = Image.new('RGBA', (max(len(f) for _, f, *_ in rows) * w, len(rows) * h))
    for r, (a, f, fps, lp) in enumerate(rows):
        for i, im in enumerate(f): S.paste(im, (i * w, r * h))
    sheets.save('camp', name, S, dict(w=w, h=h, ax=ax, ay=ay, res=1.5, rows=[[a, len(f), fps, lp] for a, f, fps, lp in rows]))
if __name__ == '__main__':
    os.makedirs(os.path.join(sheets.ART, 'camp'), exist_ok=True); b, f = scenery(); save('campback', [('fx', [b], 1, True)], W2, H2, 0, 0); save('campfront', [('fx', [f], 1, True)], W2, H2, 0, 0)
    save('campfire', [('fx', [fire(i, 12) for i in range(12)], 13, True)], 96, 120, 48, 108); save('campjohn', [('sit', frames('sit', 8), 5, True), ('look', frames('look', 8), 5, False), ('warm', frames('warm', 8), 6, True)], 120, 110, 50, 92)
    if len(sys.argv) > 1:      # a look at it
        np.save('/tmp/trees.npy', TREES); im = b.copy(); im.alpha_composite(frames('sit', 1)[0], (JX - 50, GY + 6 - 92)); im.alpha_composite(fire(3, 12), (FX - 48, GY + 11 - 108)); im.alpha_composite(f); im.convert('RGB').resize((1920, 1080), 0).save(sys.argv[1])
