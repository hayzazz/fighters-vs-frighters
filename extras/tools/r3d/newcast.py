"""Jacques, the captain with the anchor, and Jupiter, the God Emperor before he fell: styles, clothes, heads, weapons and every pose of their own. (Block, getting up and the victories are in guard.py like everybody else's.)"""
import math
import numpy as np
from core import *
import attacks
K = dict; UP = V(0, 1, 0); LF = V(0, 0, 1)
# ================================================================================================ JACQUES
ROYAL = ('#101a4a', '#1a2c78', '#2744ac', '#4468d0', '#7c9cec'); GOLDB = ('#6a4a14', '#a87a24', '#dcae42', '#f2d070', '#fff0b4'); SILV = ('#3c4452', '#656f80', '#98a3b4', '#c4ccd8', '#f0f4fa'); GREY = ('#4a4b56', '#6e707c', '#9596a2', '#b4b5be', '#d6d7de'); OLD = ('#7f5347', '#bd8a6c', '#e6b991', '#f2cfab', '#fae0c4')
JACQUES = dict(id='jacques', face=dict(carve=.9, jw=1.10, br=1.1, ns=1.2), lip=(142, 74, 64), head='seadog', outfit=['seacoat', 'anchorkit'], weapon='rapier', blen=56, sleeve='top', skirt=False, booth=.80, leg=1.07, waist=.9, sw=11.2, cuffmat='cuff', handmat='glove', hclear=21, g2=-7, sd=(.84, .54, .06), arm='seaarm', eyes=dict(soft=1, c='#3f8fb4', brow='#7c7e8a'),
    c=dict(skin=OLD, stub=GREY, hair=GREY, hair2=('#3c3d47', '#5c5e6a', '#80828e', '#a2a4ae', '#c6c8d0'), ribbon='#22357c', top=ROYAL, coat=ROYAL, edge=GOLDB, vest=('#6a6456', '#a09880', '#d2cab0', '#e8e2cc', '#fbf8ec'), shirt='#eef0ea', silver=SILV, blade_=('#66707e', '#9aa6b6', '#d2dae6', '#f0f4fa', '#ffffff'), hilt=GOLDB, anchor=SILV, rope=('#5a4426', '#86683c', '#b8955a', '#d6b87e', '#eed8a8'),
           leather=('#2a1a12', '#46301f', '#6a4a30', '#8a6644', '#ac8660'), pants=('#16181f', '#242730', '#363a46', '#4c515f', '#696f7e'), boot=('#120f12', '#201b20', '#322b31', '#4a4148', '#695e66'), sole='#0d0a0c', cuff='#5a3a26', belt='#3a2618', glove=('#241610', '#3d2619', '#5e3d28', '#7d5539', '#9c7150'), grip='#2a1c16'))
ROT = ('#2c4232', '#4c6c48', '#74976a', '#92b484', '#b8d2a4'); DEADRED = ('#38080c', '#621016', '#94202a', '#b63c3e', '#d8706a')
def rapier(b, c, v):
    """a long thin blade behind a swept golden hilt"""
    s, m = b.s, b.m; v = norm(v); L = b.st.get('blen', 56); e = norm(np.cross(v, LF) + V(0, 0, .2)); f = np.cross(v, e); q = c + v * 5.2
    s.group(); s.cone(m('grip'), c - v * 6, c + v * 5, 1.4); s.ell(m('hilt'), c - v * 7.6, (2.1, 2.1, 2.1)); s.group(.6); s.ell(m('hilt'), q, (2.1, 5.0, 5.0), frame_from(v, e)); s.box(m('hilt'), q - v * 3.4, (3.2, 7, 7), frame_from(v, e), op=1); s.group(); s.cone(m('hilt'), q + v * .4 - e * 6.6, q + v * .4 + e * 6.6, 1.05); s.chain(m('hilt'), [q - e * 4.4, c - v * .6 - e * 5.0, c - v * 6.4 - e * 1.6], [1.0, 1.0, .9])
    s.group(); s.chain(m('blade_'), [q + v * 1.4, q + v * L * .55, q + v * (L - 5)], [1.65, 1.35, .95]); s.cone(m('blade_'), q + v * (L - 5), q + v * L, .95, .25); b.seg = (c + v * L * .5, c + v * (L + 5))
    if b.p.get('tip'): import newcast2; s.over.append(newcast2.glint([c + v * L], b.p['tip'], 0))      # the light on the very tip
def anchor(s, m, o, R, k=1.0, mt='anchor'):
    """o = the ring, R = its frame: x across the flukes, -y down the shank"""
    q = lambda x, y, z=0: o + R @ (V(x, y, z) * k); a = m(mt); s.group(.8); s.cone(a, q(0, -3), q(0, -30), 1.7 * k, 2.2 * k); s.chain(a, [q(-14, -20), q(-10.5, -26.6), q(0, -31), q(10.5, -26.6), q(14, -20)], [1.4 * k, 2.1 * k, 2.7 * k, 2.1 * k, 1.4 * k])
    for x in (-1, 1): s.tri(a, q(x * 14, -14.6), q(x * 9.4, -21.6), q(x * 17.6, -22.4), 1.5 * k)
    s.group(); s.cone(a, q(-7.5, -7, 1.4), q(7.5, -7, -1.4), 1.6 * k); s.group(); s.ring(a, q(0, .4), R @ V(0, 0, 1), 3.5 * k, 1.05 * k)
def seacoat(b):
    """a sea officer's long coat: royal blue, every edge in gold braid, wide lapels turned back over two rows of buttons, a standing collar, a white cravat over a cream waistcoat"""
    import outfits
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; tg = b.body_g; c0 = tl(0, 0, 0); torn = b.st.get('dead')
    def f(P, N): d = (P - c0) @ T; w = 2.6 + np.clip(d[:, 1] - 3, 0, 18) * .20; return np.where((d[:, 0] > 2) & (np.abs(d[:, 2]) < w) & (d[:, 1] > 1), np.where((np.abs(d[:, 2] + .3) < .8) & (np.mod(d[:, 1], 3.6) < 1.4), m('edge'), m('vest')), 0)
    s.tex.append(((tg,), f)); b.sheet('coat', tl, T, 20.5, 10.8, 7.6, 49, 10.5, 1.8); g0 = s.g; outfits._coatfront(b, 'coat', 26, 12.6, 3.0, 3.6, 'edge')
    s.group(1.6); s.cone(m('coat'), p + H @ V(-1.4, 3, 0), p + H @ V(-1.4, -5, 0), 7.5, 8.9)
    if torn:      # holes with something dark behind them, a hem in rags
        s.tex.append((set(range(g0, s.g + 1)), lambda P, N: np.where(np.sin(P[:, 1] * .47 + P[:, 2] * .3) + np.sin(P[:, 2] * .61 - P[:, 1] * .22 + 1) + np.sin(P[:, 0] * .5) > 2.12, m('under_'), 0))); b.rags('coat', H, -20, 11.0, 13, 4, 12)
    s.group(1.6); s.ell(m('coat'), tl(4.4, 17.0, -8.4), (4.4, 6.6, 4.4), T); s.ell(m('coat'), tl(4.4, 17.0, 8.4), (4.4, 6.6, 4.4), T)
    for z in (-1, 1):      # lapels with their braid and buttons
        s.group(.5); A = [tl(5.8, 22.4, z * 5.2), tl(8.9, 18.2, z * 8.4), tl(9.4, 9.2, z * 6.2), tl(9.2, 5.6, z * 2.6), tl(8.8, 17.4, z * 3.2)]; s.quad(m('coat'), A[0], A[1], A[2], A[4], .9); s.tri(m('coat'), A[2], A[3], A[4], .9); s.group(); s.chain(m('edge'), [A[0], A[1], A[2], A[3]], [.7, .85, .85, .7])
        for y, w in ((16.6, 6.2), (12.8, 5.8), (9.2, 4.8)): s.group(); s.ell(m('edge'), tl(10.3, y, z * w), (.9, 1.2, 1.2), T)
        s.group(); s.quad(m('coat'), tl(-6, 21, z * 5.6), tl(5.2, 20, z * 7.6), tl(1.2, 26.6, z * 13.2), tl(-9.4, 30.4, z * 12.2), .9); s.group(); s.chain(m('edge'), [tl(5.2, 20.2, z * 7.8), tl(1.4, 26.8, z * 13.4), tl(-9.4, 30.6, z * 12.4)], [.7] * 3)
    s.group(.8); s.ell(m('shirt'), tl(6.4, 21.0, 0), (3.0, 3.2, 3.6), T); s.cone(m('shirt'), tl(8.0, 19.6, -.4), tl(9.8, 13.6, -.8), 2.6, 1.7); s.cone(m('shirt'), tl(8.4, 18.6, .6), tl(9.8, 15.0, 2.2), 1.9, 1.2)
    s.group(); s.ell(m('belt'), tl(.3, 3.6, 0), (8.5, 1.9, 9.2), T); s.group(); s.box(m('edge'), tl(8.9, 3.6, 0), (.9, 2.3, 2.6), T, .6)
def seaarm(b, sd, a, el):
    """a gold epaulette with a fringe on each shoulder, a deep turned-back cuff with braid"""
    s, m = b.s, b.m; h = b.arm[sd][2]; d = norm(h - el); r = b.st.get('ar', 4.7); u = norm(el - a); n = norm(norm(b.T @ V(.04, .82, sd * .56)) - u * .2); F = frame_from(n, u); o = a + n * 3.8 - u * .4
    s.group(.4); s.ell(m('edge'), o, (1.9, 4.8, 4.6), F); s.group()
    if not (b.st.get('dead') and sd < 0):
        for q in range(7): w = (q - 3) * 1.45; e = o + u * 3.2 + F[:, 2] * w - n * (.5 + .10 * w * w); s.cone(m('edge'), e, e + u * 4.4 - n * 1.6, .85, .7)
    s.group(.6); s.cone(m('coat'), h - d * 6.6, h - d * 1.6, r * 1.0, r * 1.22); s.group(); s.ring(m('edge'), h - d * 6.4, d, r * 1.06, .85); s.ring(m('edge'), h - d * 1.8, d, r * 1.20, .8)
def anchorkit(b):
    """the anchor on his back and its rope: across the chest and coiled at the hip. pose['anchor']: 'back' (default), 'hand', or 0 while it is somewhere else"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; lag, sw = b.g('lag'), b.g('sway'); w = b.p.get('anchor', 'back'); w = 0 if b.st.get('free') and w == 'back' else w      # (free: during his Ultimate it floats behind him, drawn by the game)
    s.group(); s.chain(m('rope'), [tl(-3, 24.4, 9.4), tl(6.6, 20.6, 6.6), tl(10.2, 12.8, -1.8), tl(8.4, 5.2, -8.2)], [1.45] * 4); g = s.g; s.tex.append(((g,), lambda P, N: np.where(np.mod(P[:, 1] * .9 + P[:, 2] * .9, 2.3) < .8, -1, 0)))
    g1 = s.g + 1; c = p + H @ V(1.6 - lag * .1, -5.6, -11.4 + sw * .1)
    for k, (r, dy) in enumerate(((5.8, 0), (5.2, .9), (4.6, 1.8))): s.group(); s.ring(m('rope'), c + V(0, dy, -k * 1.0), V(.18, 0, 1), r, 1.25); s.tex.append(((s.g,), lambda P, N: np.where(np.mod(np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0]) * 4.2, 2.2) < .8, -1, 0)))
    s.shift(set(range(g1, s.g + 1)), -8 * b.k)
    if w == 'back' and abs(b.g('rot')) > 55 and b.g('hit'):      # he is down: it lies on the ground beside him
        R0, t0 = s.GR, s.GT; s.place(np.eye(3), V(0, 0, 0)); d = norm(V(.94, .10, -.10)); z = norm(np.cross(d, UP) + V(0, .55, 0)); anchor(s, m, V(-22, 13, 17), np.stack([norm(np.cross(-d, z)), -d, z], 1) if False else np.stack([z, -d, np.cross(z, -d)], 1), 1.16); s.place(R0, t0)
    elif w == 'back':      # hung slantwise, turned so that its shape is always seen behind him
        u = V(.80, 0, .60); R = T @ np.stack([u, UP, np.cross(u, UP)], 1) @ rz(207); anchor(s, m, tl(-14.0 - lag * .10, 5.5, 4.5), R, 1.16)
def seadog(b):
    """long grey hair combed back from the brow and tied low in a short tail, a short full beard"""
    import heads
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b, ears=True); fg = b.face_groups[-1]; hc = b.hc; lag, sw = b.g('lag'), b.g('sway')
    def beard(P, N): q = (P - hc) @ HR; z = np.abs(q[:, 2]); jaw = q[:, 1] < -10.4 + .84 * np.maximum(0, z - 3.4) + .30 * np.maximum(0, 8 - q[:, 0]); tache = (z < 5.6) & (q[:, 1] < -7.9 - .12 * z) & (q[:, 1] > -10.8 - .8 * np.maximum(0, z - 1.2)); return np.where((jaw | tache) & (q[:, 1] > -20), m('stub'), 0)
    s.tex.append(((fg,), beard)); s.group(1.4); s.ell(m('stub'), hl(9.6, -15.4, 0), (4.4, 3.2, 5.6), HR); s.cone(m('stub'), hl(10.2, -16.0, 0), hl(11.4, -20.4, 0), 3.6, 1.3)
    s.group(.8)
    for z in (-1, 1): s.chain(m('stub'), [hl(15.6, -7.9, z * .7), hl(14.8, -8.8, z * 4.0), hl(12.4, -11.2, z * 7.4)], [1.1, 1.4, .5])
    if b.st.get('hat'): deadhat(b); return
    s.group(1.4); s.ell(m('hair'), hl(-2.4, 3.8, 0), (14.8, 14.6, 14.9), HR); s.ell(m('hair'), hl(17.6, -5.6, 0), (17.0, 16.4, 17.6), HR, op=1)
    def comb(P, N): x, y, z = ((P - hc) @ HR).T; w = np.mod(z * .9 + .10 * x + .8 * np.sin(x * .22), 3.6); return np.where(w < .8, -1, np.where((w > 1.8) & (w < 2.7), -3, 0))
    s.tex.append(((s.g,), comb)); s.group(2.4)
    for z, r in ((-9.6, 2.7), (-5.4, 3.3), (0, 3.6), (5.4, 3.3), (9.6, 2.7)): e = 1 - (z / 15.0) ** 2; s.chain(m('hair'), [hl(12.6 - abs(z) * .32, 8.2 + 1.4 * e, z), hl(8.6 - abs(z) * .2, 12.4 + 3.4 * e, z), hl(1.4, 12.0 + 5.6 * e, z), hl(-7.0, 9.6 + 5.2 * e, z * .92), hl(-13.4, 5.2 + 2.6 * e, z * .72), hl(-15.2, -2.6, z * .34)], [r * .42, r * .85, r, r, r * .95, 2.4])
    s.tex.append(((s.g,), comb))
    for z in (-1, 1): s.group(1.0); s.chain(m('hair2'), [hl(3.4, 6.0, z * 13.2), hl(-4, 3.6, z * 14.0), hl(-12.0, -2.8, z * 6.4)], [2.2, 3.2, 2.2]); s.group(.4); s.cone(m('hair2'), hl(2.4, 3.0, z * 13.6), hl(3.4, -6.0, z * 12.9), 1.9, 1.3)
    k = hl(-15.6, -4.6, 0); s.group(); s.cone(m('ribbon'), k + V(.6, .8, 0), k + V(-1.8, -1.6, 0), 3.2); s.group(.4); [s.tri(m('ribbon'), k, k + V(-3 - lag * .3, -9, z * 4), k + V(-5.5 - lag * .3, -6, z * 5), .8) for z in (-1, 1)]
    s.group(1.0); s.chain(m('hair'), [k + V(-1, -1, 0), k + V(-6.5 - lag * .30, -5.0, sw * .2), k + V(-9 - lag * .7, -12, sw * .5), k + V(-8 - lag * 1.0, -18.5, sw * .8)], [2.9, 4.2, 3.2, .5]); s.group(.5); s.chain(m('hair2'), [k + V(-1, -2, 1.4), k + V(-5.0 - lag * .3, -8.0, 1.6 + sw * .2), k + V(-6 - lag * .8, -16.0, 1 + sw * .5)], [1.7, 2.2, .5])
def deadhat(b):
    """what is left of a pirate's hat, over hair that has gone to strings"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; lag, sw = b.g('lag'), b.g('sway'); rnd = np.random.RandomState(3)
    s.group(1.2); s.ell(m('hair'), hl(-3.0, 2.4, 0), (14.2, 13.6, 14.6), HR); s.ell(m('hair'), hl(17.6, -6.6, 0), (17.2, 16.4, 17.8), HR, op=1)
    for a, c, e, r in (((1.5, 1, 13.4), (1, -9, 14.4), (3, -17, 13), 2.2), ((-4, 1, 13), (-6, -10, 14), (-5, -22, 13), 2.6), ((-10, 0, 9), (-13, -12, 10), (-12, -25, 9), 2.8), ((-13, 0, 0), (-17, -12, 0), (-16, -27, 0), 3.0)):
        for z in ((1, -1) if a[2] else (1,)): s.group(.6); s.chain(m('hair2' if a[0] == -4 else 'hair'), [hl(a[0], a[1], a[2] * z), hl(c[0], c[1], c[2] * z) - V(lag * .4, 0, 0), hl(e[0], e[1], e[2] * z) - V(lag * .9, 0, -sw * .5)], [r, r * .8, .5])
    B = HR @ rz(5); q = lambda x, y, z: hl(-.6, 0, 0) + B @ V(x, y, z); s.group(1.6); s.ell(m('hat'), q(-.6, 12.6, 0), (12.6, 10.0, 12.4), B); s.box(m('hat'), q(0, 2.6, 0), (24, 8, 24), B, op=1); g = [s.g]; s.group(); s.ell(m('band'), q(-.4, 10.9, 0), (13.4, 1.5, 13.2), B)
    s.group(.8); g.append(s.g); n = 30      # the brim, turned up in three places, bitten away along the edge
    def rim(a): t = a % (2 * math.pi / 3) / (2 * math.pi / 3); up = .5 - .5 * math.cos(2 * math.pi * t); return up
    P = []
    for i in range(n + 1): a = i / n * math.tau + math.pi / 3; u = rim(a - math.pi / 3 + .0); r = 23.0 - 6.4 * u; h = 9.4 + 11.4 * u; j = (0, 1.8, .4, 2.6)[i * 7 % 4] if i % 5 == 2 else 0; P.append(((13 * math.cos(a), 9.6, 13 * math.sin(a)), ((r - j) * math.cos(a), h - j * .6, (r - j) * math.sin(a) * .96)))
    for (a0, a1), (b0, b1) in zip(P, P[1:]): s.quad(m('hat'), q(*a0), q(*a1), q(*b1), q(*b0), .9)
    s.group(); s.chain(m('edge'), [q(*e[1]) for i, e in enumerate(P) if i % 5 != 2], [.75] * sum(1 for i in range(len(P)) if i % 5 != 2))
    c = q(16.6, 14.2, 0); s.group(.4); s.ell(m('bone'), c + B @ V(.6, .8, 0), (1.0, 2.6, 2.6), B); s.ell(m('bone'), c + B @ V(.8, -1.8, 0), (.9, 1.3, 1.6), B); s.group(); [s.ell(m('hat'), c + B @ V(1.5, .8, z), (.6, .8, .7), B) for z in (-1.1, 1.1)]; s.group(); [s.cone(m('bone'), c + B @ V(.3, -4.6, z), c + B @ V(.3, -1.6, -z), .7) for z in (-4, 4)]
def stabs(b, k):
    """a thrust seen as light: one hard bright spear along the blade, sharp at both ends"""
    a, e = b.seg[0], b.seg[1]; v = norm(e - a); a = b.cf + v * 2; e = e + v * 13 * k
    def f(size, fr, q=1):
        from PIL import Image, ImageDraw
        A = np.zeros((size[1], size[0], 4), np.uint8); p0, p1 = (np.array(fr(x)[:2], float) for x in (a, e)); u = (p1 - p0) / (np.hypot(*(p1 - p0)) + 1e-6); n = np.array((-u[1], u[0])); L_ = np.hypot(*(p1 - p0)); cols = b.st.get('trailc') or ((92, 140, 226), (176, 214, 255), (255, 255, 255))
        for col, al, w, t0, t1 in zip(cols, (120, 205, 250), (6.6, 4.2, 1.9), (.0, .16, .34), (1, .97, .94)):
            L = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); w = w * k ** .5 * b.k * q; m_ = p0 + u * L_ * .72; d.polygon([tuple(p0 + u * L_ * t0), tuple(m_ + n * w), tuple(p0 + u * L_ * t1), tuple(m_ - n * w)], fill=(*col, al)); B = np.array(L); h = B[..., 3] > 0; A[h] = B[h]
        return Image.fromarray(A, 'RGBA')
    b.s.under.append(f)
G = dict(angry=1, noclear=1, nochest=1)
GUARD = K(fn=(-9, 0, -9), ff=(8, 0, 9), px=0, py=-3, lean=3, twist=12, hip=4, hf=(24, 42, 12), hn=(-9, 40, -23), sd=(.94, .34, .04), lag=2, **G)
STAB1 = [      # straight at the heart: draw back, lunge, out again
    K(G, fn=(-9, 0, -9), ff=(7, 0, 9), px=-3, py=-5, lean=1, twist=-16, hf=(4, 47, 20), hn=(8, 42, -21), sd=(1, .07, .02), lag=-1), K(G, fn=(-10, 0, -9), ff=(9, 4, 9, 10), px=-5, py=-6, lean=0, twist=-30, hip=-8, hf=(-7, 47, 21), hn=(15, 44, -19), sd=(1, .05, .02), lag=-3),
    K(G, fn=(-22, 0, -9, -30), ff=(26, 0, 9), px=12, py=-11, lean=17, twist=40, hip=18, hf=(45, 50, 5), hn=(-21, 52, -23), sd=(1, .0, 0), lag=14, sway=-3, mouth=.8, hx=1, stab=1), K(G, fn=(-22, 0, -9, -32), ff=(27, 0, 9), px=13, py=-12, lean=18, twist=42, hip=18, hf=(46, 49, 5), hn=(-22, 50, -23), sd=(1, -.01, 0), lag=11, sway=-4, mouth=.6, hx=1, stab=.55),
    K(G, fn=(-15, 0, -9, -14), ff=(20, 0, 9), px=8, py=-8, lean=10, twist=26, hip=10, hf=(30, 46, 10), hn=(-14, 45, -23), sd=(.99, .10, .03), lag=5, mouth=.2), GUARD]
STAB2 = [      # the back foot comes through and the point goes in low
    K(G, fn=(-10, 0, -9), ff=(9, 0, 9), px=1, py=-6, lean=8, twist=-10, hf=(8, 40, 20), hn=(4, 41, -22), sd=(.98, -.10, .02), lag=1), K(G, fn=(2, 9, -9, 8), ff=(-4, 0, 9), px=2, py=-8, lean=10, twist=-26, hip=-10, hf=(-4, 39, 21), hn=(14, 42, -20), sd=(.98, -.10, .02), lag=2),
    K(G, fn=(25, 0, -9), ff=(-23, 0, 9, -34), px=13, py=-15, lean=27, twist=34, hip=-14, hf=(45, 38, 6), hn=(-20, 50, -24), sd=(.99, -.14, 0), lag=15, sway=4, mouth=.9, hx=2, stab=1), K(G, fn=(26, 0, -9), ff=(-23, 0, 9, -36), px=14, py=-16, lean=28, twist=36, hip=-14, hf=(46, 37, 6), hn=(-21, 48, -24), sd=(.99, -.15, 0), lag=11, sway=5, mouth=.7, hx=2, stab=.55),
    K(G, fn=(16, 0, -9), ff=(-14, 0, 9, -14), px=8, py=-10, lean=16, twist=20, hip=-6, hf=(30, 40, 11), hn=(-13, 44, -23), sd=(.98, .10, .02), lag=5, mouth=.2), GUARD]
CUT3 = [       # the wrist turns over: one flat whistling cut across everybody in front of him
    K(G, fn=(-9, 0, -9), ff=(9, 0, 9), px=-1, py=-6, lean=2, twist=-22, hf=(-4, 60, 23), hn=(14, 42, -19), sd=(-.30, .94, .12), lag=0), K(G, fn=(-10, 0, -9), ff=(9, 5, 9, 12), px=-4, py=-6, lean=-5, twist=-40, hip=-14, hf=(-16, 64, 24), hn=(21, 44, -16), sd=(-.88, .44, .15), lag=-3, mouth=.3),
    K(G, fn=(-20, 0, -9, -26), ff=(25, 0, 9), px=12, py=-11, lean=18, twist=28, hip=14, hf=(40, 47, 8), hn=(-16, 48, -23), sd=(.99, .06, .08), lag=15, sway=-4, mouth=1, hx=1, trail=1), K(G, fn=(-20, 0, -9, -28), ff=(26, 0, 9), px=13, py=-12, lean=19, twist=46, hip=20, hf=(31, 41, -4), hn=(-19, 48, -23), sd=(.70, -.18, -.68), lag=13, sway=-6, mouth=.8, hx=1, trail=1),
    K(G, fn=(-15, 0, -9, -14), ff=(20, 0, 9), px=8, py=-8, lean=11, twist=32, hip=10, hf=(26, 40, 4), hn=(-13, 45, -23), sd=(.86, .10, -.42), lag=6, mouth=.2), GUARD]
STAB4 = [      # the fleche: he coils right down behind the blade, then throws his whole length after it
    K(G, fn=(-10, 0, -9), ff=(9, 0, 9), px=-2, py=-10, lean=8, twist=-20, hf=(2, 40, 21), hn=(18, 45, -19), sd=(1, .06, .02), lag=0), K(G, fn=(-13, 0, -9, -8), ff=(8, 0, 9), px=-8, py=-14, lean=3, twist=-44, hip=-16, hf=(-17, 42, 22), hn=(28, 52, -14), sd=(1, .08, .02), lag=-4, mouth=.4), K(G, fn=(-13, 0, -9, -10), ff=(8, 3, 9, 8), px=-9, py=-15, lean=3, twist=-47, hip=-18, hf=(-19, 42, 22), hn=(30, 53, -13), sd=(1, .08, .02), lag=-5, mouth=.7),
    K(G, fn=(-36, 6, -9, -62), ff=(33, 0, 9), px=20, py=-13, lean=31, twist=46, hip=22, hf=(55, 47, 4), hn=(-31, 60, -23), sd=(1, .0, 0), lag=21, lift=8, sway=-4, mouth=1, hx=3, stab=1.75), K(G, fn=(-36, 3, -9, -60), ff=(34, 0, 9), px=21, py=-15, lean=32, twist=47, hip=22, hf=(56, 45, 4), hn=(-32, 56, -23), sd=(1, -.01, 0), lag=17, lift=5, sway=-6, mouth=1, hx=3, stab=1.1),
    K(G, fn=(-34, 0, -9, -50), ff=(33, 0, 9), px=20, py=-15, lean=29, twist=44, hip=20, hf=(53, 44, 5), hn=(-29, 52, -23), sd=(1, -.01, 0), lag=9, sway=-2, mouth=.5, hx=2), K(G, fn=(-20, 0, -9, -26), ff=(23, 0, 9), px=11, py=-9, lean=14, twist=28, hip=10, hf=(34, 42, 10), hn=(-16, 46, -23), sd=(.98, .16, .03), lag=4), GUARD]
AIRSTAB = [    # from above: knees up, the blade comes down in front of him like a spike
    K(G, fn=(-12, 7, -8, -34), ff=(11, 13, 8, 8), px=0, lean=-4, twist=-18, hf=(4, 72, 22), hn=(16, 50, -20), sd=(.80, .58, .05), lag=3, lift=4), K(G, fn=(-15, 9, -8, -44), ff=(14, 17, 8, 14), px=0, lean=-13, twist=-34, hip=-8, hf=(-10, 80, 23), hn=(24, 52, -17), sd=(.62, .78, .05), lag=1, lift=6, mouth=.4, nod=-5),
    K(G, fn=(-24, 13, -8, -62), ff=(7, 10, 8, -4), px=5, lean=24, twist=34, hip=12, hf=(39, 44, 6), hn=(-16, 60, -23), sd=(.80, -.60, 0), lag=11, lift=16, mouth=1, hx=2, nod=-5, stab=1.2), K(G, fn=(-25, 14, -8, -64), ff=(4, 9, 8, -10), px=6, lean=27, twist=36, hip=12, hf=(39, 40, 6), hn=(-17, 58, -23), sd=(.78, -.63, 0), lag=10, lift=18, mouth=.9, hx=2, nod=-6, stab=.8),
    K(G, fn=(-19, 11, -8, -50), ff=(5, 9, 8, -8), px=4, lean=20, twist=26, hf=(30, 42, 10), hn=(-12, 52, -23), sd=(.88, -.46, 0), lag=7, lift=11, mouth=.3)]
SD_ = dict(hf=(8, 34, 22), sd=(.86, -.42, .08))      # the rapier hangs low at his far side while the other arm does the work
THROW = [      # 0 the hand goes over the shoulder, 1 it has the shank, 2-3 hauled right back, 4 let go, 5 the rope runs out through his fist, 6 he stands and holds, 7 and 8 the pull, 9 it goes back where it hung
    K({**G, **SD_}, fn=(-8, 0, -9), ff=(8, 0, 9), px=-1, py=-4, lean=-2, twist=12, hn=(-13, 66, -15), nod=2, lag=0), K({**G, **SD_}, fn=(-10, 0, -9), ff=(8, 0, 9), px=-3, py=-4, lean=-6, twist=22, hip=8, hn=(-12, 80, -22), anchor='hand', av=(-.62, .78, .1), nod=0, mouth=.3, lag=1),
    K({**G, **SD_}, fn=(-13, 0, -9, -8), ff=(10, 0, 9), px=-8, py=-7, lean=-14, twist=36, hip=16, hn=(-26, 70, -26), anchor='hand', av=(-.96, .24, .1), nod=-3, mouth=.6, lag=-4), K({**G, **SD_}, fn=(-13, 0, -9, -8), ff=(15, 9, 9, 14), px=-10, py=-7, lean=-18, twist=42, hip=20, hn=(-30, 66, -27), anchor='hand', av=(-.99, .06, .1), nod=-4, mouth=1, lag=-5),
    K({**G, **SD_}, fn=(-20, 0, -9, -30), ff=(24, 0, 9), px=11, py=-10, lean=20, twist=-40, hip=-18, hf=(-10, 36, 24), hn=(50, 60, -9), anchor=0, nod=-3, mouth=1, lag=17, lift=6, sway=3), K({**G, **SD_}, fn=(-20, 0, -9, -30), ff=(24, 0, 9), px=10, py=-10, lean=17, twist=-38, hip=-17, hf=(-9, 35, 24), hn=(49, 52, -9), anchor=0, nod=-2, mouth=.7, lag=11, sway=4),
    K({**G, **SD_}, fn=(-14, 0, -9, -12), ff=(17, 0, 9), px=4, py=-8, lean=5, twist=-22, hip=-8, hf=(0, 34, 24), hn=(38, 44, -16), anchor=0, nod=0, lag=4), K({**G, **SD_}, fn=(-15, 0, -9), ff=(18, 0, 9, 10), px=-3, py=-10, lean=-10, twist=6, hf=(6, 34, 24), hn=(17, 43, -23), anchor=0, nod=2, mouth=.6, lag=-2, sway=-2),
    K({**G, **SD_}, fn=(-16, 0, -9), ff=(18, 0, 9, 14), px=-8, py=-13, lean=-20, twist=34, hip=14, hf=(12, 33, 22), hn=(-17, 41, -27), anchor=0, nod=4, mouth=1, lag=-5, lift=5, sway=-4), K({**G, **SD_}, fn=(-9, 0, -9), ff=(9, 0, 9), px=-2, py=-4, lean=-2, twist=14, hn=(-13, 66, -15), nod=1, lag=1)]
REEL = THROW + [K(o, **{'lag': o['lag'] * .8}) for o in STAB1[1:4]]      # srange: the same throw, and at the end of the rope a blade: 10 drawn back, 11 through, 12 and out
SWING = [      # the anchor on a short rope, right round him from the near side to the far side (the game draws rope and anchor)
    K({**G, **SD_}, fn=(-8, 0, -9), ff=(8, 0, 9), px=-1, py=-4, lean=-2, twist=12, hn=(-13, 66, -15), nod=2, lag=0), K({**G, **SD_}, fn=(-13, 0, -10, -8), ff=(10, 0, 10), px=-5, py=-9, lean=2, twist=46, hip=20, hn=(-29, 46, -27), anchor=0, nod=2, mouth=.4, lag=-4, sway=3),
    K({**G, **SD_}, fn=(-15, 0, -10, -12), ff=(14, 0, 10), px=0, py=-11, lean=8, twist=20, hip=10, hf=(6, 36, 24), hn=(6, 48, -36), anchor=0, nod=0, mouth=1, lag=9, lift=6, sway=8), K({**G, **SD_}, fn=(-17, 0, -10, -18), ff=(18, 0, 10), px=5, py=-12, lean=12, twist=-14, hip=-4, hf=(-4, 36, 24), hn=(44, 50, -18), anchor=0, nod=0, mouth=1, lag=14, lift=9, sway=9),
    K({**G, **SD_}, fn=(-17, 0, -10, -20), ff=(18, 0, 10), px=6, py=-12, lean=13, twist=-40, hip=-18, hf=(-13, 36, 23), hn=(46, 50, 5), anchor=0, nod=0, mouth=1, lag=13, lift=9, sway=10), K({**G, **SD_}, fn=(-15, 0, -10, -16), ff=(16, 0, 10), px=4, py=-10, lean=8, twist=-54, hip=-24, hf=(-17, 38, 22), hn=(32, 50, 20), anchor=0, nod=1, mouth=.6, lag=8, lift=4, sway=9),
    K({**G, **SD_}, fn=(-11, 0, -9), ff=(12, 0, 9), px=1, py=-6, lean=2, twist=-24, hip=-8, hf=(-4, 36, 23), hn=(16, 50, -12), anchor=0, nod=1, lag=3, sway=3), K({**G, **SD_}, fn=(-8, 0, -9), ff=(8, 0, 9), px=-1, py=-4, lean=-1, twist=14, hn=(-13, 66, -15), nod=1, lag=1)]
KRAKEN = [K(G, fn=(-9, 0, -10), ff=(9, 0, 10), px=0, py=-11 - (k % 2) * 1.2, lean=25 + (k % 2) * 3, twist=(-4, 5, -5, 4)[k], hx=(0, 1.4, -.6, 1)[k], hf=(20, 28 + (k % 2), 16), hn=(14, 26 - (k % 2), -20), sd=(.94, -.30, .1), nod=(16, 13, 17, 12)[k], mouth=.3 + .3 * (k % 2), lag=(1, 3, 0, 3)[k], sway=(2, -3, 3, -2)[k], shut=1) for k in range(4)] + [      # the curse shakes him, and breaks out
    K(G, fn=(-12, 0, -10), ff=(12, 0, 10), px=2, py=-4, lean=-15, twist=0, hf=(26, 62, 36), hn=(-16, 58, -40), sd=(.72, .68, .1), nod=-20, mouth=1.2, lag=15, lift=13, sway=3), K(G, fn=(-12, 0, -10), ff=(12, 0, 10), px=2, py=-3.4, lean=-17, twist=0, hf=(27, 64, 36), hn=(-17, 60, -40), sd=(.68, .72, .1), nod=-23, mouth=1.3, lag=17, lift=15, sway=-4),
    K(G, fn=(-12, 0, -10), ff=(12, 0, 10), px=1, py=-4, lean=-11, twist=2, hf=(27, 58, 32), hn=(-15, 54, -36), sd=(.78, .60, .1), nod=-14, mouth=1, lag=12, lift=10, sway=3), GUARD]
def rest_j(): return dict(fn=(-6, 0, -8), ff=(6, 0, 8), hn=(-7, 38, -22), hf=(20, 40, 14), lean=1, twist=9, py=-1.2, nochest=1)
SETS = dict(melee=STAB1, melee2=STAB2, melee3=CUT3, melee4=STAB4, jmelee=AIRSTAB, range=THROW, jrange=THROW, srange=REEL, smelee=SWING, special=KRAKEN)
AIRLEGS = [((-11, 8, -8, -36), (10, 12, 8, 6)), ((-12, 9, -8, -40), (11, 14, 8, 8)), ((-14, 10, -8, -46), (12, 16, 8, 12)), ((-14, 10, -8, -46), (13, 17, 8, 14)), ((-21, 12, -8, -56), (9, 11, 8, -4)), ((-20, 12, -8, -54), (8, 10, 8, -6)), ((-16, 10, -8, -46), (8, 10, 8, 0)), ((-14, 9, -8, -40), (10, 13, 8, 8)), ((-13, 9, -8, -36), (12, 14, 8, 12)), ((-12, 8, -8, -36), (9, 11, 8, 4))]
NOMIX = ('anchor', 'av', 'nbolt', 'shut')
def at(T, i): k = int(max(0, min(len(T) - 1, i))); c = lambda o: {q: v for q, v in o.items() if q not in NOMIX}; return dict(attacks.mix(c(T[k]), c(T[min(len(T) - 1, k + 1)]), max(0, i - k)))
def carry(p):      # the hands go with the step he takes
    x = max(0, p.get('px', 0)); p['hf'] = (p['hf'][0] + x * (p['hf'][0] > 20), *p['hf'][1:]); p['hn'] = (p['hn'][0] + x * (p['hn'][0] > 20), *p['hn'][1:]); return p
def jacques(st, anim, i, n, get_):
    T = SETS.get(anim)
    if anim == 'dashatk': p = attacks.dash(dict(st, id='john'), anim, i); p.update(weapon='rapier', stab=(0, 0, 1.4, 1, 0, 0)[int(min(5, i))]); return p
    if not T: p = get_(dict(st, id='jacques'), anim, i, n); return p
    p = at(T, i); k = int(min(len(T) - 1, i)); p.update(ph=i * .8, weapon='rapier', two=False)
    p['anchor'] = T[k].get('anchor', 'back')
    p['av'] = T[k].get('av', (0, 1, 0)); p['stab'] = p.get('stab', 0) if i == k and i >= 1 or T[k].get('stab') else 0; p['trail'] = int((p.get('trail') or 0) > .5); p['shut'] = T[k].get('shut', 0)
    if anim == 'jrange': p['fn'], p['ff'] = AIRLEGS[k]; p['py'] = 0; p['px'] = 0; p['lift'] = p.get('lift', 0) + 5
    return carry(p)
# ================================================================================================ JUPITER
PALE = ('#6e3f34', '#ad7560', '#dba486', '#eec2a4', '#fbdfc8'); LINEN = ('#7a8098', '#aab0c4', '#dadeea', '#f2f4fa', '#ffffff'); SKYV = ('#1a3ec8', '#2c74f4', '#5cb0ff', '#a4dcff', '#eefaff')
JUPITER = dict(id='jupiter', curl=1.0, head='jovehead', face=dict(jw=1.12, chin=1.0, br=1.25, ns=1.2, ch=.7, hl=0, hollow=0, lip=0), lip=(150, 82, 74), outfit=['jovebody', 'jovedress'], topmat='skin', sleeve='skin', fore='skin', legmat='skin', armdress='jovearm', skirt=False, k=1.06, bulk=1.30, sw=14.6, ar=6.0, muscarm=1, lr=6.3, leg=1.07, waist=.92, hand=1.12, hclear=23, booth=.62, cuffmat='strap', volt='volt', mouthk='human', mpit=-34, eyes=dict(soft=1, c='#2f8cf0', brow='#8a8c98'),
    c=dict(skin=PALE, vein=SKYV, rot=PALE, hair=('#4c4e5a', '#72747f', '#9c9ea9', '#bcbec7', '#dcdde3'), cloth=LINEN, fold_=('#5c6280', '#8a90aa', '#b8bed0', '#d4d8e6', '#eceef6'), cape=LINEN, lining=('#8a90a8', '#b4bace', '#d6dae6', '#eaecf4', '#ffffff'), gold=GOLDB, belt=('#4a2e1a', '#6e472a', '#94653e', '#b48558', '#d2a87c'), boot=('#2e1c12', '#4c3020', '#6e4830', '#8e6446', '#ae8462'), sole='#22140c', strap='#5a3a26', grip='#5a3420'))
def jovearm(b, sd):
    """the marks on his arms: thin forked lines that glow, fixed to the skin"""
    import outfits
    s, m = b.s, b.m; vn = m('vein')
    def f(P, N):
        a, el, h, d = b.arm[sd]; up = norm(el - a); hi = (P - el) @ up < 0; o = np.where(hi[:, None], a, el); ax = np.where(hi[:, None], up, d); u = ((P - o) * ax).sum(1); r = P - o - u[:, None] * ax; e1 = norm(np.cross(d, V(.2, .3, 1))); e2 = np.cross(d, e1); an = np.arctan2(r @ e1, r @ e2)
        z = np.mod(an * 1.6 + .42 * np.abs(np.mod(u * .30, 2) - 1) * 2, math.pi * 1.07) - .5; w = np.abs(z); br = np.abs(np.mod(an * 1.6 - u * .22, math.pi * 1.07) - .9); return np.where((w < .27) | (br < .17) & (np.mod(u, 9) < 4.5), vn, 0)
    s.tex.append((outfits.Lazy(lambda: [b.arm_g[sd]]), f)); a, el, h, d = b.arm[sd]; s.group(); s.cone(m('gold'), h - d * 3.6, h - d * 1.0, b.st['ar'] * .98, b.st['ar'] * .90)
def jovedress(b):
    """a white tunic over one shoulder with a border of gold, a broad belt, heavy folds to the knee, a short white cloak pinned with a golden sun"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; k = b.st.get('bulk', 1.0); lg, sw = b.g('lag'), b.g('sway'); kk = k ** .6; c0 = tl(0, 0, 0)
    s.tex.append(((b.body_g,), lambda P, N: b.drape((P - c0) @ T, 0 * P[:, 0].astype(int))))
    g1 = s.g + 1; kn = b.knees; L = 25 if not b.g('floor') else 14; n = 16; R0, R1 = 8.4 * k ** .8, 11.6 * k ** .8; D = lambda a: V(math.cos(a), 0, math.sin(a)); W_ = []
    for q in range(n + 1):      # a ring of cloth that gives way where a knee pushes against it, long behind, hem just under the knee
        a = math.tau * q / n; d = D(a); push = 0
        for z, kk_ in ((-1, kn[0]), (1, kn[1])): w = H.T @ (kk_ - p); f_ = max(0, d[0] * .9 + d[2] * z * .42); push = max(push, max(0, w[0]) * f_ ** 2) if d[2] * z > -.35 else push
        f = V(-lg * (.30 + .25 * (d[0] < 0)), 0, sw * .5); W_.append([p + H @ (d * R0 + UP * 1.6), p + H @ (d * (R0 + 1.2) + UP * -6) + f * .3, p + H @ (d * (R1 + push * .75) + UP * (-L * .62)) + f * .7, p + H @ (d * (R1 + 1.0 + push * .8 + .8 * math.sin(q * 2.1)) + UP * (-L + .9 * math.sin(q * 2.4))) + f])
    for u in range(3):
        s.group(1.2)
        for q in range(n): s.quad(m('cloth'), W_[q][u], W_[q + 1][u], W_[q + 1][u + 1], W_[q][u + 1], .8)
    def folds(P, N): d = (P - p) @ H; a = np.arctan2(d[:, 2], d[:, 0]) * 11; y = d[:, 1]; w = np.mod(a + .5 * np.sin(y * .25), 5.2); return np.where((y < -L + 5.4) & (y > -L + 2.8), m('gold'), np.where(w < 1.0, m('fold_'), 0))
    s.tex.append((set(range(g1, s.g + 1)), folds)); s.shift(set(range(g1, s.g + 1)), -7 * b.k); g3 = s.g + 1; s.group(); s.ell(m('belt'), tl(.2, 3.0, 0), (9.8 * kk, 2.8, 10.6 * k ** .85), T); s.group(); s.ell(m('gold'), tl(10.2 * kk, 3.0, 0), (1.4, 3.0, 3.2), T); s.group(); s.ell(m('vein'), tl(11.4 * kk, 3.0, 0), (.8, 1.4, 1.5), T); s.shift(set(range(g3, s.g + 1)), -8 * b.k)
    b.sheet('cape', tl, T, 21.5, 12.6, 8.4, 47, 11.5, 2.0); s.tex.append(((s.g,), lambda P, N: np.where(np.abs(np.mod(P[:, 2] * .42 + P[:, 0] * .1 + .5 * np.sin(P[:, 1] * .09), 1.6)) < .3, -1, 0)))
    s.group(1.6); s.cone(m('cape'), tl(-3.4, 23.6, -9.5), tl(-3.4, 23.6, 9.5), 4.6); s.group(1.0); s.chain(m('cloth'), [tl(-3, 24.6, 10.6), tl(3.4, 22.4, 9.6), tl(8.2, 15.0, 4.4), tl(9.4, 7.0, -3.6)], [3.6, 3.4, 2.6, 1.8]); s.group(); s.ell(m('gold'), tl(5.6, 22.6, 10.6), (2.2, 2.9, 2.9), T)
    for sd in (1, -1):      # laces round the shin above the brown boots
        hip, kn, an, F = b.leg[sd]; ld = norm(kn - an); Lb = np.linalg.norm(kn - an); [(s.group(), s.ring(m('strap'), an + ld * Lb * t, ld, 4.9, .8)) for t in (.30, .46)]
def jovebody(b):
    """a strong old man's chest, the tunic hanging over it from his far shoulder"""
    import outfits
    m = b.m
    def drape(q, o): h = q[:, 1] - 17.4 - q[:, 2] * .66 - .8 * np.sin(q[:, 2] * .5); w = np.mod(h * .9 + q[:, 0] * .12, 3.4); return np.where(h < 0, np.where(h > -2.1, m('gold'), np.where(w < .8, m('fold_'), m('cloth'))), o)
    b.vein = lambda u, w, seed, width=1.0: np.zeros(len(u), bool); b.drape = drape; outfits.titan(b); s, tl, T, k = b.s, b.tl, b.T, b.st.get('bulk', 1.0); c = tl(0, 0, 0)
    s.group(2.0); s.ell(m('cloth'), tl(.9, 10.8, 1.0), (9.0 * k ** .6, 11.0, 9.9 * k ** .85), T); s.ell(m('cloth'), tl(.8, 18.0, 7.0), (8.2 * k ** .5, 7.4, 8.4), T)
    def tunic(P, N): q = (P - c) @ T; h = q[:, 1] - 15.6 - q[:, 2] * .60; w = np.mod(h * .55 + q[:, 0] * .16 + .5 * np.sin(q[:, 2] * .3), 3.6); return np.where(h > -2.4, m('gold'), np.where(w < .75, m('fold_'), 0))
    s.box(m('cloth'), c + T @ V(0, 33.6, 0), (30, 18, 40), T @ rx(-31), op=1); s.tex.append(((s.g,), tunic))
def jovehead(b):
    """grey mane, a full curling beard, a laurel crown with every leaf still on it"""
    import heads, detail
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b, ears=False); lag, sw = b.g('lag'), b.g('sway'); mo = max(0, b.g('mouth')); hc = b.hc
    s.group(1.4); s.ell(m('hair'), hl(-2.8, 4.0, 0), (15.2, 15.2, 15.2), HR); s.ell(m('hair'), hl(18.0, -4.6, 0), (17.0, 16.0, 17.8), HR, op=1)
    s.tex.append(((s.g,), lambda P, N: (lambda q: np.where(np.mod(np.arctan2(q[:, 2], q[:, 0] + 4) * 5 + .5 * np.sin(q[:, 1] * .4), 1.0) < .16, -1, 0))((P - hc) @ HR)))
    def wave(P, r, k, a=1.5, mt='hair'):
        n = 8; pts = []; rs = []
        for i in range(n): t = i / (n - 1); u = t * (len(P) - 1); j = min(len(P) - 2, int(u)); f = u - j; q = V(*P[j]) * (1 - f) + V(*P[j + 1]) * f; pts.append(hl(q[0] + math.sin(t * 9 + k) * a * t - lag * .5 * t * t, q[1], q[2] + math.cos(t * 8 + k * 1.6) * a * t + sw * .4 * t * t)); rs.append(max(.5, r * (1 if t < .65 else 1 - (t - .65) / .35 * .8)))
        s.chain(m(mt), pts, rs); s.tex.append(((s.g,), detail.strands(pts, 9, k, .34)))
    for z in (-1, 1):
        for i, (a, c, d, r) in enumerate((((4, 14, 8), (2.6, 4, 14.8), (3, -14, 14.4), 3.2), ((-3, 15, 7), (-4, 3, 15.4), (-3, -18, 15.2), 3.8), ((-10, 12, 6), (-12, 1, 11.4), (-12, -20, 11), 4.2))): s.group(.7); wave([(a[0], a[1], z * a[2]), (c[0], c[1], z * c[2]), (d[0], d[1], z * d[2])], r, i * 1.7 + z)
    s.group(.7); wave([(-11, 12, 0), (-16, 0, 0), (-16, -21, 0)], 4.4, 2.2); d = 3.0 * min(1, mo)
    s.group(2.0); s.ell(m('hair'), hl(8.2, -14.0 - d * .7, 0), (6.6, 5.0, 8.8), HR); [s.cone(m('hair'), hl(1, -3.6, z * 13.0), hl(6.8, -12.4 - d * .5, z * 8.8), 2.8, 3.8) for z in (-1, 1)]; b.face_groups.append(s.g)
    for i, (z, L, r) in enumerate(((-6.4, 9, 2.9), (-3.2, 13, 3.3), (.4, 15.5, 3.6), (3.8, 12.5, 3.3), (6.8, 8.5, 2.9))): s.group(.7); wave([(9.6, -14.6 - d, z), (12.0, -19 - d, z * .9), (10.4 - abs(z) * .2, -15 - d - L, z * .55)], r, i * 1.3, 1.0)
    s.group(.6); [s.chain(m('hair'), [hl(15.8, -7.7, z * .7), hl(15.0, -8.6, z * 4.2), hl(12.2, -12.0, z * 8.4)], [1.3, 1.7, .6]) for z in (-1, 1)]
    B = HR @ rz(10); C = hl(-.8, 8.6, 0); s.group(); s.ell(m('gold'), C, (15.9, 1.0, 15.7), B)
    for i in range(15):      # the laurels meet over the brow
        a = math.radians(-126 + i * 18); sg = 1 if a < 0 else -1
        if i == 7: continue
        o = C + B @ V(math.cos(a) * 16.0, .5, math.sin(a) * 15.8); t = norm(B @ V(math.sin(a) * -.86 * sg, .52, math.cos(a) * .86 * sg)); s.group(); s.ell(m('gold'), o + t * 2.2 + B @ V(0, .4, 0), (4.3, 1.9, 1.0), frame_from(t, B @ V(math.cos(a), 0, math.sin(a))))
def sparks_on(b, i):
    """lightning crawling over his fists. pose['zf'] / ['zn'] = how much on the far / near hand"""
    for key, c in (('zf', b.cf), ('zn', b.cn)):
        k = b.p.get(key)
        if k: d = norm(c - b.arm[1 if key == 'zf' else -1][1]); (b.s.under if k < .45 else b.s.over).append(fistvolt(c + d * 2.4, min(k, 1.35) * b.k, i, b.st.get('volt', 'volt'), b.hc))
def fistvolt(c, r, i, pal, head=None):
    def f(size, fr, q=1):
        import fxlib as L, random
        from PIL import Image
        halo = (74, 104, 255) if pal == 'volt' else (255, 44, 30); x, y, _ = fr(c); R = 10.0 * r; g = random.Random(i * 7 + 3); w, h = size; T = [L.fork((x + math.cos(a) * R * .55, y + math.sin(a) * R * .55), (x + math.cos(a) * R * u, y + math.sin(a) * R * u), g, .28, 4) for a, u in ((k * 1.05 + g.uniform(-.4, .4), g.uniform(1.2, 2.0)) for k in range(6))]; im = L.volts(w, h, [], T, .62, pal, halo); yy, xx = np.mgrid[0:h, 0:w]; d = np.hypot(xx + .5 - x, yy + .5 - y); a = np.array(im); ring = (d < R * 1.35) & (a[..., 3] == 0); a[ring] = (*halo, 52); ring = (d < R * .95) & (a[..., 3] <= 52); a[ring] = (*L.R8[pal][1], 92)
        if head is not None: hx_, hy_, _ = fr(head); kh = abs(fr(head + UP * 10)[1] - hy_) / 10; a[np.hypot(xx + .5 - hx_, (yy + .5 - hy_) * .92) < 17.5 * kh] = 0
        return Image.fromarray(a, 'RGBA')
    return f
def fistbolt(b, c, v, i):
    """the bolt before it is thrown, held like a javelin: a jagged bar of light"""
    pal = b.st.get('volt', 'volt'); halo = (74, 104, 255) if pal == 'volt' else (255, 44, 30)
    def f(size, fr, q=1):
        import fxlib as L, random
        g = random.Random(i * 5 + 1); p0, p1 = (np.array(fr(c + v * u)[:2], float) for u in (-19, 24)); P = [p0 + (p1 - p0) * t + np.array((-(p1 - p0)[1], (p1 - p0)[0])) / 43 / q * o for t, o in ((0, 0), (.30, 3.4), (.36, -1.8), (.64, 3.0), (.70, -2.2), (1, 0))]; return L.volts(size[0], size[1], [], [P, P[::-1]] + [L.fork(tuple(p0 + (p1 - p0) * g.uniform(.1, .9)), tuple(p0 + (p1 - p0) * g.uniform(0, 1) + np.array((g.uniform(-9, 9), g.uniform(-11, 11))) * q), g, .3, 3) for _ in range(4)], 1.25, pal, halo)
    b.s.over.append(f)
F_ = dict(angry=1, noclear=1, nochest=1)
JAB = [        # a straight right hand with a storm in it
    K(F_, fn=(-11, 0, -11), ff=(9, 0, 11), px=-2, py=-6, lean=6, twist=16, hf=(22, 48, 17), hn=(-2, 44, -25), lag=0, zn=.5), K(F_, fn=(-13, 0, -11, -8), ff=(10, 0, 11), px=-6, py=-8, lean=1, twist=38, hip=14, hf=(29, 50, 13), hn=(-20, 46, -28), lag=-3, mouth=.2, zn=.8),
    K(F_, fn=(-21, 0, -11, -28), ff=(22, 0, 11), px=10, py=-10, lean=15, twist=-40, hip=-18, hf=(-4, 44, 25), hn=(50, 50, -10), lag=14, sway=3, mouth=.9, hx=-1, zn=1.25), K(F_, fn=(-21, 0, -11, -30), ff=(23, 0, 11), px=11, py=-11, lean=16, twist=-42, hip=-18, hf=(-5, 43, 25), hn=(50, 48, -10), lag=10, sway=4, mouth=.7, hx=-1, zn=1.0),
    K(F_, fn=(-14, 0, -11, -14), ff=(16, 0, 11), px=6, py=-7, lean=10, twist=-22, hf=(8, 44, 24), hn=(32, 44, -18), lag=4, mouth=.2, zn=.5), K(F_, fn=(-10, 0, -10), ff=(10, 0, 10), px=2, py=-4, lean=5, twist=0, hf=(20, 42, 18), hn=(12, 38, -21), lag=2)]
HOOKJ = [      # and the left, round from the outside
    K(F_, fn=(-10, 0, -11), ff=(11, 0, 11), px=1, py=-7, lean=8, twist=-14, hn=(24, 44, -17), hf=(4, 48, 26), lag=1, zf=.5), K(F_, fn=(-12, 0, -11, -8), ff=(11, 5, 11, 10), px=-3, py=-8, lean=4, twist=-40, hip=-14, hn=(27, 46, -13), hf=(-17, 54, 28), lag=-3, mouth=.3, zf=.8),
    K(F_, fn=(-20, 0, -11, -26), ff=(24, 0, 11), px=11, py=-10, lean=17, twist=42, hip=20, hn=(-8, 46, -25), hf=(48, 49, 5), lag=14, sway=-4, mouth=.9, hx=0, zf=1.25), K(F_, fn=(-20, 0, -11, -28), ff=(25, 0, 11), px=12, py=-11, lean=18, twist=54, hip=24, hn=(-12, 47, -25), hf=(38, 46, -7), lag=11, sway=-6, mouth=.7, hx=0, zf=1.0),
    K(F_, fn=(-14, 0, -11, -12), ff=(17, 0, 11), px=7, py=-7, lean=11, twist=28, hf=(27, 42, 9), hn=(-2, 42, -24), lag=5, mouth=.2, zf=.5), K(F_, fn=(-10, 0, -10), ff=(10, 0, 10), px=3, py=-4, lean=5, twist=6, hf=(21, 42, 17), hn=(10, 38, -21), lag=2)]
HAMMER = [     # both fists over his head, together, and down: the blow that numbs
    K(F_, fn=(-10, 0, -11), ff=(10, 0, 11), px=0, py=-9, lean=16, hf=(22, 32, 9), hn=(20, 31, -9), lag=1, zf=.6, zn=.6), K(F_, fn=(-13, 0, -11, -16), ff=(12, 8, 11, 12), px=-3, py=0, lean=-10, noclear=1, hf=(3, 86, 25), hn=(-14, 82, -28), lag=2, lift=5, mouth=.6, nod=-8, zf=.9, zn=.9), K(F_, fn=(-15, 1, -11, -26), ff=(14, 12, 11, 16), gy=4, px=-5, py=1, lean=-17, noclear=1, hf=(-4, 90, 25), hn=(-19, 84, -28), lag=0, lift=8, mouth=.9, nod=-10, zf=1.1, zn=1.1),
    K(F_, fn=(-20, 0, -11, -34), ff=(23, 0, 11), px=12, py=-15, lean=35, hf=(42, 34, 7), hn=(39, 32, -8), lag=17, lift=13, mouth=1, hx=2, nod=-6, zf=1.5, zn=1.5), K(F_, fn=(-20, 0, -11, -34), ff=(23, 0, 11), px=13, py=-17, lean=39, hf=(37, 20, 8), hn=(34, 18, -9), lag=13, lift=6, mouth=.9, hx=2, nod=-6, zf=1.3, zn=1.3), K(F_, fn=(-19, 0, -11, -30), ff=(22, 0, 11), px=12, py=-16, lean=35, hf=(34, 20, 9), hn=(31, 18, -10), lag=7, mouth=.4, hx=1, nod=-5, zf=.8, zn=.8),
    K(F_, fn=(-13, 0, -11, -10), ff=(15, 0, 11), px=6, py=-9, lean=19, hf=(26, 32, 14), hn=(20, 30, -17), lag=3, zf=.4, zn=.4), K(F_, fn=(-10, 0, -10), ff=(10, 0, 10), px=2, py=-4, lean=6, hf=(20, 40, 17), hn=(12, 36, -21), lag=2)]
AIRFIST = [K(F_, fn=(-13, 8, -9, -40), ff=(12, 14, 9, 10), lean=-2, twist=-14, hn=(18, 48, -20), hf=(0, 74, 25), lag=3, lift=4, zf=.7), K(F_, fn=(-16, 10, -9, -48), ff=(14, 18, 9, 14), lean=-13, twist=-32, hn=(24, 50, -16), hf=(-13, 82, 26), lag=0, lift=6, mouth=.5, nod=-5, zf=1.0),
    K(F_, fn=(-24, 14, -9, -62), ff=(6, 10, 9, -6), px=6, lean=28, twist=36, hn=(-14, 54, -25), hf=(42, 40, 5), lag=12, lift=13, mouth=1, hx=2, nod=-4, zf=1.45), K(F_, fn=(-24, 15, -9, -64), ff=(2, 9, 9, -12), px=6, lean=33, twist=42, hn=(-16, 56, -25), hf=(36, 26, 2), lag=11, lift=15, mouth=.9, hx=2, nod=-5, zf=1.2), K(F_, fn=(-18, 11, -9, -46), ff=(4, 9, 9, -6), px=4, lean=21, twist=24, hn=(-8, 48, -24), hf=(28, 32, 10), lag=8, lift=9, mouth=.3, zf=.5)]
BOLT = [       # the bolt is pulled out of the air and thrown flat from beside the shoulder
    K(F_, fn=(-9, 0, -11), ff=(9, 0, 11), px=-1, py=-4, lean=3, twist=14, hf=(24, 46, 18), hn=(-6, 58, -29), zn=.6), K(F_, fn=(-13, 0, -11, -8), ff=(12, 4, 11, 10), px=-7, py=-6, lean=-11, twist=38, hip=16, hf=(34, 56, 14), hn=(-25, 63, -30), nbolt=(1, .10, 0), mouth=.4, lag=-3, nod=-3), K(F_, fn=(-13, 0, -11, -10), ff=(16, 10, 11, 16), px=-9, py=-6, lean=-15, twist=43, hip=18, hf=(36, 58, 13), hn=(-29, 62, -30), nbolt=(1, .06, 0), mouth=.8, lag=-4, nod=-4),
    K(F_, fn=(-21, 0, -11, -28), ff=(24, 0, 11), px=11, py=-10, lean=20, twist=-42, hip=-18, hf=(-10, 44, 26), hn=(51, 52, -9), zn=1.3, mouth=1, lag=16, sway=4, nod=-2), K(F_, fn=(-20, 0, -11, -28), ff=(24, 0, 11), px=11, py=-11, lean=22, twist=-40, hip=-17, hf=(-9, 43, 26), hn=(49, 42, -9), zn=.7, mouth=.7, lag=10, sway=4), K(F_, fn=(-11, 0, -10), ff=(12, 0, 10), px=4, py=-5, lean=9, twist=-14, hf=(14, 42, 22), hn=(24, 38, -20), lag=3)]
CALLJ = [      # both arms to the sky, and the sky answers (smelee)
    K(F_, fn=(-9, 0, -11), ff=(9, 0, 11), py=-10, lean=20, hf=(20, 30, 13), hn=(16, 28, -16), nod=8, lag=0, zf=.5, zn=.5), K(F_, fn=(-9, 0, -11), ff=(9, 0, 11), py=-3, lean=0, hf=(16, 68, 27), hn=(4, 64, -30), nod=-6, mouth=.5, lag=4, lift=4, zf=.8, zn=.8), K(F_, fn=(-10, 0, -11), ff=(10, 0, 11), py=.6, lean=-9, hf=(10, 92, 27), hn=(-7, 88, -31), nod=-17, mouth=1, lag=8, lift=9, sway=2, zf=1.2, zn=1.2),
    K(F_, fn=(-10, 0, -11), ff=(10, 0, 11), py=.9, lean=-10, hf=(9, 94, 27), hn=(-9, 90, -31), nod=-19, mouth=1.1, lag=15, lift=16, sway=-4, zf=1.6, zn=1.6), K(F_, fn=(-10, 0, -11), ff=(10, 0, 11), py=.6, lean=-9, hf=(10, 93, 27), hn=(-8, 89, -31), nod=-17, mouth=1, lag=16, lift=18, sway=4, zf=1.4, zn=1.4), K(F_, fn=(-10, 0, -11), ff=(10, 0, 11), py=0, lean=-7, hf=(12, 88, 27), hn=(-5, 84, -31), nod=-13, mouth=.8, lag=11, lift=11, sway=-3, zf=1.0, zn=1.0), K(F_, fn=(-9, 0, -11), ff=(9, 0, 11), py=-3, lean=4, hf=(20, 48, 21), hn=(9, 44, -25), nod=0, lag=4, zf=.4, zn=.4)]
BEAM = [       # hands together at the hip, then out, and the light goes to the end of the world (srange)
    K(F_, fn=(-11, 0, -11), ff=(9, 0, 11), px=-3, py=-7, lean=7, twist=24, hip=8, hf=(18, 40, 4), hn=(8, 38, -20), zf=.6, zn=.6), K(F_, fn=(-14, 0, -11, -10), ff=(10, 0, 11), px=-7, py=-11, lean=3, twist=44, hip=18, hf=(7, 38, -10), hn=(-8, 37, -25), zf=1.0, zn=1.0, mouth=.4, lag=-3), K(F_, fn=(-14, 0, -11, -10), ff=(10, 0, 11), px=-8, py=-12, lean=3, twist=46, hip=18, hf=(5, 38, -11), hn=(-10, 37, -25), zf=1.3, zn=1.3, mouth=.6, lag=1, lift=4, sway=3),
    K(F_, fn=(-24, 0, -11, -36), ff=(23, 0, 11), px=8, py=-12, lean=13, twist=0, hf=(45, 41, 6), hn=(44, 40, -7), zf=1.6, zn=1.6, mouth=1, lag=17, lift=11, sway=-3, hx=-1), K(F_, fn=(-24, 0, -11, -36), ff=(23, 0, 11), px=6, py=-12, lean=11, twist=0, hf=(44, 41, 6), hn=(43, 40, -7), zf=1.5, zn=1.5, mouth=1, lag=20, lift=14, sway=4, hx=-1), K(F_, fn=(-23, 0, -11, -34), ff=(22, 0, 11), px=6, py=-11, lean=11, twist=0, hf=(43, 41, 6), hn=(42, 40, -7), zf=1.1, zn=1.1, mouth=.7, lag=13, lift=8, sway=-3, hx=-1),
    K(F_, fn=(-12, 0, -11), ff=(12, 0, 11), px=2, py=-6, lean=7, twist=4, hf=(24, 44, 15), hn=(18, 40, -19), lag=4, zf=.3, zn=.3)]
WRATH = [      # both fists up as far as they go, then through the floor (special)
    K(F_, fn=(-10, 0, -11), ff=(10, 0, 11), py=-8, lean=14, hf=(22, 34, 13), hn=(18, 32, -16), nod=6, zf=.6, zn=.6), K(F_, fn=(-11, 0, -11), ff=(11, 0, 11), py=-1, lean=-6, hf=(12, 82, 24), hn=(0, 78, -28), nod=-10, mouth=.6, lag=4, lift=5, zf=1.0, zn=1.0), K(F_, fn=(-12, 0, -11, -14), ff=(12, 0, 11), gy=2, py=1, lean=-14, hf=(3, 95, 22), hn=(-11, 90, -27), nod=-20, mouth=1.1, lag=8, lift=9, zf=1.5, zn=1.5), K(F_, fn=(-13, 1, -11, -18), ff=(13, 5, 11, 12), gy=5, py=1, lean=-16, hf=(1, 96, 22), hn=(-13, 91, -27), nod=-22, mouth=1.2, lag=6, lift=11, sway=3, zf=1.8, zn=1.8),
    K(F_, fn=(-15, 1, -11, -50), ff=(16, 0, 11), px=6, py=-21, lean=54, hf=(35, 3, 14), hn=(30, 2, -17), nod=-22, mouth=1.1, lag=17, lift=15, hx=2, zf=1.9, zn=1.9), K(F_, fn=(-15, 1, -11, -50), ff=(16, 0, 11), px=6, py=-22, lean=56, hf=(35, 2, 14), hn=(30, 1, -17), nod=-24, mouth=1, lag=13, lift=17, sway=4, hx=2, zf=1.6, zn=1.6), K(F_, fn=(-15, 1, -11, -50), ff=(16, 0, 11), px=6, py=-21.6, lean=55, hf=(35, 2, 14), hn=(30, 1, -17), nod=-24, mouth=.8, lag=9, lift=12, sway=-4, hx=2, zf=1.2, zn=1.2), K(F_, fn=(-11, 0, -10), ff=(12, 0, 10), px=3, py=-9, lean=17, hf=(24, 32, 17), hn=(16, 28, -21), nod=-3, lag=3, zf=.4, zn=.4)]
RAM = [        # dash attack: the storm itself, one fist first
    K(F_, fn=(-16, 4, -10, -42), ff=(12, 6, 10, 12), px=1, py=-8, lean=20, twist=-26, hip=-8, hn=(22, 46, -16), hf=(-8, 46, 25), lag=10, mouth=.2, zf=.8), K(F_, fn=(-25, 6, -10, -58), ff=(20, 7, 10, 14), px=7, py=-9, lean=26, twist=-8, hn=(6, 46, -23), hf=(16, 50, 18), lag=16, mouth=.6, zf=1.2), K(F_, fn=(-30, 6, -10, -60), ff=(26, 0, 10), px=13, py=-12, lean=31, twist=42, hip=20, hn=(-22, 52, -25), hf=(46, 47, 5), lag=20, lift=8, sway=-3, mouth=1, hx=1, zf=1.9),
    K(F_, fn=(-29, 3, -10, -54), ff=(27, 0, 10), px=14, py=-13, lean=31, twist=44, hip=20, hn=(-23, 50, -25), hf=(46, 45, 5), lag=15, lift=4, sway=-4, mouth=.9, hx=1, zf=1.5), K(F_, fn=(-18, 0, -10, -28), ff=(22, 0, 10), px=10, py=-10, lean=19, twist=26, hf=(31, 43, 11), hn=(-10, 44, -24), lag=7, mouth=.3, zf=.6), K(F_, fn=(-9, 0, -10), ff=(10, 0, 10), px=3, py=-4, lean=7, twist=6, hf=(20, 41, 17), hn=(10, 37, -21), lag=2)]
def rest_u(): return dict(fn=(-6, 0, -10), ff=(6, 0, 10), hn=(6, 33, -24), hf=(17, 37, 21), lean=2, twist=4, py=-1.4, nochest=1)
SETU = dict(melee=JAB, melee2=HOOKJ, melee3=HAMMER, jmelee=AIRFIST, range=BOLT, jrange=BOLT, smelee=CALLJ, srange=BEAM, special=WRATH, dashatk=RAM)
BARE = dict(melee=JAB, melee2=HOOKJ, melee3=HAMMER, jmelee=AIRFIST, dashatk=RAM)      # John while his sword is on its way: two straight fists and both together
def bare(anim, i): p = at(BARE[anim], i); p.update(ph=i * .8, weapon=None, two=False, th={'melee': -1}.get(anim, 1), zf=0, zn=0); return carry(p)
def jupiter(st, anim, i, n, get_):
    T = SETU.get(anim)
    if not T: return get_(st, anim, i, n)
    p = at(T, i); k = int(min(len(T) - 1, i)); p.update(ph=i * .8, weapon=None, two=False); nb = T[k].get('nbolt')
    if nb: p['jbolt'] = nb
    if anim == 'jrange': p['fn'], p['ff'] = AIRLEGS[(0, 2, 3, 4, 5, 6)[k]]; p['py'] = p['px'] = 0; p['lift'] = p.get('lift', 0) + 5
    p['th'] = {'melee': -1, 'melee2': 1, 'melee3': 1}.get(anim, 1); return carry(p)
