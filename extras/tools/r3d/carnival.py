"""v72: the Creepy Carnival. The clown (before and after), the jester, the jack in the box, the ventriloquist's dummy in both his shapes, his arms, and the man who swears it was not him. Figures on two legs are built on the players' own body."""
import math
import numpy as np
from core import *
import styles as Y, skins, heads, outfits
from cast import disc
from knights import K, UP, LF, T_, lines, waves, paint, ss_
WHITE = ('#8e8a9c', '#c2bfcb', '#eceaf0', '#fbfafc', '#ffffff'); REDH = ('#4a0a0c', '#841416', '#c4261e', '#ec4a32', '#ff8a64'); NOSE = ('#6c0a10', '#a81420', '#e42a34', '#ff5c5c', '#ffc0b8'); GLOVE = ('#4c0a10', '#861420', '#c42630', '#e84c4c', '#ff9088')
GREYS = ('#3a3d46', '#5c606c', '#868b98', '#aeb3be', '#d6dae2'); BLUES = ('#152a5c', '#22458e', '#3468c4', '#5a92e4', '#98c0fa'); STRIPE = ('#8c96ac', '#bcc6d8', '#e6ecf4', '#f8fafc', '#ffffff'); SHOE = ('#08080b', '#121217', '#1f1f27', '#33333f', '#5c5c6c')
def grin(z, x, y, U, w, h, fg, lip, gum=(66, 6, 16), teeth=(250, 246, 226), n=9, bend=.42, open_=1., rows=2, w1=None):
    """a mouth full of sharp teeth: corners pulled up. x, y = its middle, w = half its width, h = how far it gapes"""
    T = np.linspace(-1, 1, 21); w1 = w1 or w; X = x + np.where(T < 0, T * w, T * w1) * U; top = y - bend * w * np.abs(T) ** 1.9 * U; bot = top + h * U * (1 - np.abs(T) ** 2.4); P = [*zip(X, top), *zip(X[::-1], bot[::-1])]
    z.poly([(px + (.9 if k < 21 else -.0) * 0, py) for k, (px, py) in enumerate([*zip(X * 1.0, top - 1.0 * U), *zip(X[::-1], bot[::-1] + 1.0 * U)])], lip, fg); z.poly(P, gum, fg)
    for q in range(n):
        t0, t1 = -1 + 2 * q / n, -1 + 2 * (q + 1) / n; tm = (t0 + t1) / 2; f = lambda t, A: (np.interp(t, T, X), np.interp(t, T, A)); hh = np.interp(tm, T, bot - top); long_ = 1.16 if q % 2 else .9
        a, b_ = f(t0, top), f(t1, top); z.poly([a, b_, ((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2 + hh * .56 * long_)], teeth, fg)
        if rows > 1 and h > 1.6: a, b_ = f(t0 + 1 / n, bot) if q < n - 1 else (None, None), f(min(1, t1 + 1 / n), bot); a[0] is not None and z.poly([a, b_, ((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2 - hh * .46 * long_)], tuple(int(v * .9) for v in teeth), fg)
# ================================================================================================ THE CREEPY CLOWN
def tufts(b, mad):
    """bald in front, a cloud of red curls over each ear; when he turns, the curls shoot out into spikes"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; lag, sw = b.g('lag'), b.g('sway'); r = np.random.RandomState(3)
    if mad < .5:
        for z in (-1, 1):
            for k in range(11): a = k * 2.4; q = math.sqrt((k + .5) / 11); s.group(.5); s.ell(m('hair' if k % 3 else 'hair2'), hl(-3.6 + 8.0 * q * math.cos(a) - lag * .25, 3.0 + 9.0 * q * math.sin(a), z * (15.4 + 3.4 * (1 - q))), (4.4, 4.4, 4.2))
        for k in range(6): a = -2.2 + k * .9; s.group(.5); s.ell(m('hair' if k % 2 else 'hair2'), hl(-13.4, 3 + 5 * math.sin(k * 2.0), a * 4), (4.4, 4.6, 4.4))
        s.group(.4); s.chain(m('hair'), [hl(5, 16.0, 0), hl(8, 19.6, 1.4), hl(12.6, 18.4, 0), hl(12.0, 14.8, -1.4)], [1.5, 1.7, 1.4, .5])
        return
    for z in (-1, 1):
        s.group(.6); s.ell(m('hair2'), hl(-4.4, 3.0, z * 11.0), (9.4, 10.6, 5.6), HR)
        for k in range(17): t = -1.05 + 3.9 * k / 16; L = 13 + 7 * r.random() + 4 * math.sin(k * 2.3); o = V(-4.4 + 5.6 * math.cos(t), 3.0 + 6.4 * math.sin(t), z * 12.4); d = norm(V(math.cos(t) * .9 - .30, math.sin(t) * 1.05 + .25, z * (.75 + .3 * math.sin(k * 1.7)))); e = o + d * L; md = o + d * L * .5 + V(0, 1.4 * math.sin(k), 0); s.group(.35); s.chain(m('hair' if k % 2 else 'hair2'), [hl(*o), hl(*md) - V(lag * .2, 0, 0), hl(*e) - V(lag * .6, 0, -sw * .3)], [3.4, 2.5, .25])
    for k in range(9): zz = (k - 4) * 2.7; d = norm(V(-1, .25 + .5 * r.random(), zz * .06)); o = V(-11.4, 4 + 2 * math.sin(k * 1.9), zz); s.group(.35); s.chain(m('hair' if k % 2 else 'hair2'), [hl(*o), hl(*(o + d * 8)), hl(*(o + d * (15 + 5 * r.random()))) - V(lag * .5, 0, 0)], [3.4, 2.4, .25])
    for k in range(3): s.group(.35); s.chain(m('hair'), [hl(-1 - 3 * k, 16.4, (k - 1) * 3), hl(-3 - 4 * k, 22, (k - 1) * 5), hl(-9 - 5 * k, 26 - 2 * k, (k - 1) * 6)], [1.6, 1.3, .25])
def clownhead(b):
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; mad = b.g('mad'); heads.base(b, nose=False, ears=False); fg0 = list(b.face_groups); tufts(b, mad); s.group(.6); s.ell(m('nose_'), hl(16.4, -4.6, 0), (3.5, 3.4, 3.5)); b.nose_g = s.g
    for z in (-1, 1): s.group(.3); s.ell(m('skin'), hl(1.2, -3.0, z * 13.6), (2.4, 3.4, 1.5), HR)
    mo = b.g('mouth')
    def face(z, at, U, fg):
        fg = fg0; ink = (18, 14, 24)
        if mad < .5:      # the paint of a hundred birthday parties
            for zz, k in ((-5.6, 1.), (5.2, .82)):
                x, y = at(.4, zz); z.poly([(x, y - 5.6 * U), (x + 2.3 * U * k, y), (x, y + 5.0 * U), (x - 2.3 * U * k, y)], (62, 124, 226), fg); z.oval(x, y, 2.5 * U * k, 2.7 * U, ink, fg); z.oval(x, y, 2.0 * U * k, 2.2 * U, (250, 250, 255), fg); z.oval(x + .5 * U, y + .3 * U, 1.1 * U, 1.3 * U, ink, fg); z.oval(x + .1 * U, y - .3 * U, .4 * U, .4 * U, (255, 255, 255), fg)
                z.stroke([at(6.6, zz - 2.4), at(7.8, zz), at(6.6, zz + 2.4)], 1.0 * U, (150, 34, 30), fg); x, y = at(-6.4, zz * 1.75); z.oval(x, y, 1.9 * U * k, 1.7 * U, (240, 132, 128), fg, .8, soft=.5 * U)
            x, y = at(-10.4, .2); z.poly([(x - 6.0 * U, y - 2.4 * U), (x - 2.4 * U, y - .8 * U), (x + 2.2 * U, y - .8 * U), (x + 5.0 * U, y - 2.4 * U), (x + 4.4 * U, y + .8 * U), (x + 1.8 * U, y + 3.0 * U), (x - 2.0 * U, y + 3.0 * U), (x - 5.2 * U, y + .8 * U)], (214, 36, 40), fg)
            if mo < .25: z.stroke([(x - 4.4 * U, y - .7 * U), (x - 2 * U, y + .9 * U), (x + 1.8 * U, y + .9 * U), (x + 3.8 * U, y - .7 * U)], .8 * U, ink, fg)
            else: z.oval(x, y + .9 * U, 2.6 * U, (.6 + 1.6 * mo) * U, ink, fg)
            return
        for zz, k, s_ in ((-5.6, 1., 1), (5.2, .82, -1)):      # what was under the paint
            x, y = at(.6, zz); z.poly([(x - 3.9 * U * k, y - 2.6 * U), (x, y - 3.6 * U), (x + 3.9 * U * k, y - 1.8 * U), (x + 3.0 * U * k, y + 2.4 * U), (x + .4 * U * k, y + 6.6 * U), (x - 1.0 * U * k, y + 2.8 * U), (x - 3.4 * U * k, y + 1.8 * U)], (38, 22, 40), fg)
            z.poly([(x - 2.9 * U * k, y + (-1.7 if s_ > 0 else .5) * U), (x + 2.9 * U * k, y + (.5 if s_ > 0 else -1.7) * U), (x + 1.3 * U * k, y + 2.1 * U), (x - 1.4 * U * k, y + 2.1 * U)], (255, 34, 26), fg); z.oval(x + .2 * U, y + .7 * U, 1.0 * U, 1.0 * U, (255, 216, 120), fg, soft=.3 * U); z.oval(x + .2 * U, y + .7 * U, .5 * U, .8 * U, (40, 0, 0), fg)
            z.stroke([at(6.8, zz - 3.6 * s_), at(3.4, zz + 2.8 * s_)], 1.4 * U, (120, 12, 16), fg)
        x, y = at(-9.0, .1); grin(z, x, y, U, 8.4, 2.9 + 3.4 * mo, fg, (190, 20, 30), n=10, bend=.48, w1=6.8)
        z.stroke([at(-2.4, -10.6), at(-6.4, -9.4)], .7 * U, (150, 146, 166), fg); z.stroke([at(9.0, -2.4), at(8.4, .4), at(9.2, 3)], .7 * U, (150, 146, 166), fg)
    paint(b, face)
    if mad > .5:
        from monsters import lights
        lights(s, b.hc, [hl(14.2, .0, zz) for zz in (-5.4, 5.0)], 2.3, k=.75, slit=1.2)
def clownsuit(b):
    """overalls in blue and white stripes over a long grey shirt, two big buttons, a frill, shoes like boats"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; X, U_, Z_ = T[:, 0], T[:, 1], T[:, 2]; mad = b.g('mad'); o = tl(0, 0, 0)
    bib = lambda P: (lambda x, y, z: (y < 15.6) & (x > 0) & (np.abs(z) < 7.4 - .12 * np.maximum(0, y - 8)) | (y < 7.4) | (np.abs(np.abs(z) - 5.6) < 1.5) & (y < 24))((P - o) @ X, (P - o) @ U_, (P - o) @ Z_)
    st_ = lambda q: np.where(np.mod(q + 40.9, 4.6) < 2.1, m('stripe'), m('blue_'))
    s.tex.append((set(range(b.body_g, s.g + 1)), lambda P, N: np.where(bib(P), st_((P - o) @ Z_ + .0), 0)))
    s.group(1.4); s.ell(m('blue_'), p + H @ V(0, -2.6, 0), (9.2, 7.6, 10.6), H); g = s.g; s.tex.append(((g,), lambda P, N: st_((P - p) @ H[:, 2])))
    for sd in (-1, 1):      # baggy legs, turned up above the shoe
        hip, kn, an, F = b.leg[sd]; hem = kn + (an - kn) * .66; u, d = norm(kn - hip), norm(an - kn); s.group(1.4); s.cone(m('blue_'), hip, kn, 7.2, 6.6); s.cone(m('blue_'), kn, hem, 6.6, 6.9); g = s.g; e1 = norm(np.cross(u, V(1, 0, .2))); e2 = np.cross(u, e1); s.tex.append(((g,), lambda P, N, hip=hip, e1=e1, e2=e2: np.where(np.mod(np.arctan2((P - hip) @ e2, (P - hip) @ e1) * 1.75 + 20, 1.6) < .72, m('stripe'), m('blue_')))); s.group(.4); s.cone(m('cuff_'), hem - d * 1.2, hem + d * 1.2, 7.3, 7.3)
        s.group(1.0); s.ell(m('boot'), an + F @ V(-1, -1.6, 0), (5.4, 4.6, 5.2), F); s.ell(m('boot'), an + F @ V(8.6, -2.6, 0), (9.6, 3.9, 5.9), F); s.ell(m('boot'), an + F @ V(14.4, -1.6, 0), (6.4, 5.2, 6.6), F); s.group(.2); s.box(m('sole'), an + F @ V(7, -5.6, 0), (13.6, .9, 6.0), F, .8); s.group(.2); s.chain(m('nose_'), [an + F @ V(5.5, 1.6, -2.4), an + F @ V(6.6, 2.2, 0), an + F @ V(5.5, 1.6, 2.4)], [.9, 1.2, .9])
    for z in (-1, 1): s.group(.3); s.ell(m('gold'), tl(8.4, 14.2, z * 5.6), (1.2, 2.1, 2.1), T)
    s.group(.4); s.box(m('blue2'), tl(8.4, 9.0, 0), (1.0, 2.8, 3.6), T, .6)
    n = 13; C = []      # the frill
    for k in range(n * 2 + 1): a = T_ * k / (n * 2); w = 1.7 if k % 2 else -1.0; C.append((tl(5.6 * math.cos(a), 23.0, 6.6 * math.sin(a)), tl(11.4 * math.cos(a), 20.6 + w, 12.8 * math.sin(a)))) 
    s.group(.5); [s.quad(m('frill'), A[0], B[0], B[1], A[1], .7) for A, B in zip(C, C[1:])]
def madhands(b, c, d, near=0):
    """the fingers have grown through the gloves: a red claw as long as a knife on each"""
    pass
CLO = Y.S('clown', own='carnival', fine=1, curl=.35, face=dict(smooth=1, jw=1.0, hl=0, hollow=0, lip=0), hclear=22, head='clownhead', outfit=['clownsuit'], topmat='grey_', sleeve='grey_', fore='grey_', legmat='blue_', handmat='glove', cuffmat='glove', skirt=False, booth=.1, hand=1.1, mouthk=None, face_planes=0, trailc=((120, 10, 20), (220, 40, 44), (255, 214, 196)),
    c=dict(skin=WHITE, hair=REDH, hair2=('#3a0608', '#6a0e10', '#a01c18', '#c83826', '#f07050'), nose_=NOSE, glove=GLOVE, claw=('#5c0a0e', '#981018', '#d8242a', '#ff5a4a', '#ffc0a8'), grey_=GREYS, blue_=BLUES, blue2=('#101f46', '#1a3670', '#284f9c', '#4474c4', '#7ca4e8'), stripe=STRIPE, cuff_=('#b08a1c', '#d4ac2c', '#f4d048', '#ffe484', '#fff6c8'), frill=('#a09cac', '#c8c4d2', '#eceaf0', '#fbfafc', '#ffffff'), gold=('#7a4a10', '#b87c1c', '#ecb438', '#ffdc70', '#fff6c8'), top=GREYS, pants=BLUES, boot=SHOE, sole='#5a1a1e'))
CLOM = dict(CLO, claws=True, clawlen=2.3, c=dict(CLO['c'], glove=('#38060c', '#64101a', '#961c26', '#c03038', '#e8686a'), claw=('#8c0c10', '#d01c20', '#ff4034', '#ff8a6a', '#ffe0cc')), hand=1.62, fa=13.6, ua=13.8, curl=.12, face=dict(gaunt=.9, ch=1.2, br=1.3, jw=1.0, chin=1.1, hl=0, hollow=0, lip=0))
C0 = K(fn=(-5, 0, -9), ff=(6, 0, 10), hf=(15, 36, 19), hn=(5, 32, -20), lean=2, twist=6, hip=2, px=0, py=-1, nod=-1, mouth=0, lag=1, sway=0, hx=0, hyy=0, mad=0, angry=0, gf=.35, gn=.35, hunch=0)
M0 = K(C0, fn=(-10, 0, -11), ff=(9, 0, 12), hf=(29, 41, 23), hn=(17, 36, -27), lean=20, twist=6, py=-6, nod=-14, hx=3, mad=1, mouth=.25, angry=1, hunch=.9, gf=.12, gn=.12)
CSW = [M0, K(M0, hn=(-8, 58, -31), hf=(31, 44, 19), lean=2, twist=30, hip=8, px=-4, py=-4, nod=-2, mouth=.8), K(M0, hn=(-12, 66, -30), hf=(32, 45, 18), lean=-4, twist=36, hip=10, px=-6, py=-3, nod=2, mouth=1.), K(M0, hn=(42, 33, -9), hf=(2, 44, 28), lean=36, twist=-26, hip=-10, px=9, py=-10, nod=-22, mouth=1., fn=(-19, 0, -11, -26), ff=(20, 0, 12), lag=9), K(M0, hn=(30, 18, -4), hf=(0, 46, 29), lean=38, twist=-30, hip=-10, px=9, py=-11, nod=-22, mouth=.7, fn=(-19, 0, -11, -26), ff=(20, 0, 12), lag=6), K(M0, lag=3)]
def clown(st, anim, i, n):
    from monsters import keys
    from flesh import gait
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a)
    if anim == 'stand': return K(C0, py=-1.2 + .7 * sn, hf=(15, 36 + math.sin(a - .5), 19), hn=(5, 32 + .9 * sn, -20), hyy=.4 * math.sin(a - .6), nod=3 * sn, ph=a, lag=1 + sn)
    if anim == 'walk':      # a waddle, toes out
        F_, N_ = gait(i / n + .5, 11, 5), gait(i / n, 11, 5); return K(C0, ff=(F_[0], F_[1], 11, F_[2]), fn=(N_[0], N_[1], -10, N_[2]), py=-2 - 1.5 * math.cos(2 * a - .4), hip=-8 * cs, twist=9 * cs, lean=3, hf=(12 + 7 * cs, 37, 21), hn=(6 - 8 * cs, 34, -21), nod=4 * sn, sway=3 * sn, lag=4 + math.sin(2 * a), ph=a)
    if anim == 'turn':      # a shiver, he folds over, and comes up as something else
        T = [C0, K(C0, lean=16, nod=-20, hf=(17, 48, 13), hn=(13, 46, -14), py=-5, twist=0), K(C0, lean=30, nod=-26, hf=(18, 44, 12), hn=(15, 42, -13), py=-9, twist=0, mad=0), K(M0, lean=8, nod=-10, hf=(18, 66, 30), hn=(2, 62, -36), py=-3, twist=8, mouth=.9, hunch=.5), K(M0, lean=-6, nod=-14, hf=(14, 72, 33), hn=(-6, 68, -39), py=-1, twist=10, mouth=1.3, hunch=.3), K(M0, mouth=.7)]
        p = keys(C0, T, (0, 1.4, 3, 4, 5.4, 7), i, ('mad',)); p['ph'] = i; return p
    if anim == 'stand_m': return K(M0, py=-6 + 1.0 * sn, hf=(29 + sn, 41 + 1.6 * sn, 23), hn=(17, 36 + 1.6 * math.sin(a - .7), -27), nod=-14 + 3 * math.sin(2 * a), mouth=.3 + .2 * sn, ph=a, lag=1 + 2 * sn)
    if anim == 'walk_m': F_, N_ = gait(i / n + .5, 19, 11, 14, 34, .46), gait(i / n, 19, 11, 14, 34, .46); return K(M0, ff=(F_[0], F_[1], 11, F_[2]), fn=(N_[0], N_[1], -11, N_[2]), py=-8 - 2.4 * math.cos(2 * a - .4), hip=-10 * cs, twist=12 * cs, lean=30, nod=-20, hf=(34 + 5 * cs, 40 + 3 * sn, 22), hn=(26 - 7 * cs, 36 - 3 * sn, -25), mouth=.6 + .2 * sn, sway=2 * sn, lag=10 + 2 * math.sin(2 * a), ph=a)
    if anim == 'swing': at = (0, 1.1, 2.2, 3, 4, 5.6); p = keys(M0, CSW, at, i, ()); p['ph'] = i; return p
    if anim in ('death', 'death_m'): import moves; q = dict(moves.death(dict(st, weapon=None), i)); q.update(mad=int(anim == 'death_m'), mouth=.5 if anim == 'death_m' else .8); return q
    if anim in ('hurt', 'hurt_m'): import moves; q = dict(moves.hurt(dict(st, weapon=None), i, C0 if anim == 'hurt' else M0)); q.update(mad=int(anim == 'hurt_m')); return q
    if anim == 'drained': import jracula; q = dict(jracula.drained(st, i, C0)); q.update(mad=0); return q
# ================================================================================================ THE EVIL JESTER
def jesterhead(b):
    """white grease paint, black round the eyes with a tear under each, a smile that was cut rather than painted; a cap with three horns and a bell on each"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; lag, sw, ph = b.g('lag'), b.g('sway'), b.g('ph'); heads.base(b, nose=False); fg0 = list(b.face_groups); s.group(.7); s.chain(m('skin'), [hl(13.0, -.4, 0), hl(16.6, -3.6, 0), hl(18.4, -6.6, 0)], [1.1, 1.7, 1.1]); b.nose_g = s.g
    s.group(1.0); s.ell(m('hatp'), hl(-1.6, 4.8, 0), (15.6, 13.8, 15.4), HR); s.ell(m('hatp'), hl(17.0, -7.4, 0), (16.6, 17.0, 17.4), HR, op=1); g = s.g; hc = b.hc; s.tex.append(((g,), lambda P, N: (lambda q: np.where(q[:, 2] > 0, m('hatr'), 0))((P - hc) @ HR)))
    s.group(.4); s.chain(m('trim_'), [hl(4.6, -8.6, -14.6), hl(8.4, 1.6, -13.2), hl(12.6, 8.4, -8.0), hl(14.6, 10.2, 0), hl(12.6, 8.4, 8.0), hl(8.4, 1.6, 13.2), hl(4.6, -8.6, 14.6)], [1.3, 1.5, 1.6, 1.6, 1.6, 1.5, 1.3])
    for P, mt, k in (([(1, 13, -7), (4, 23, -15), (3, 25, -25), (4.6, 15, -31)], 'hatp', 0), ([(1, 13, 7), (4, 23, 15), (3, 25, 25), (4.6, 15, 31)], 'hatr', 1), ([(-6, 13, 0), (-14, 23, 0), (-24, 23, 0), (-29, 12, 0)], 'hatr', 2)):      # the horns: they swing a moment after the head
        pts, rs, n = [], [], 12; w = 2.0 * math.sin(ph * 1.0 + k * 2)
        for q in range(n): t = q / (n - 1); u = t * 3; j = min(2, int(u)); f = u - j; a_ = [V(*P[max(0, j - 1)]), V(*P[j]), V(*P[j + 1]), V(*P[min(3, j + 2)])]; c_ = .5 * (2 * a_[1] + (a_[2] - a_[0]) * f + (2 * a_[0] - 5 * a_[1] + 4 * a_[2] - a_[3]) * f * f + (3 * a_[1] - a_[0] - 3 * a_[2] + a_[3]) * f ** 3); pts.append(hl(*c_) + V(-lag * .8 * t * t, w * t * t, sw * .6 * t * t)); rs.append(7.4 * (1 - t) ** .85 + 1.0)
        s.group(.8); s.chain(m(mt), pts, rs); e = pts[-1] + norm(pts[-1] - pts[-2]) * 2.6; s.group(.3); s.ell(m('gold'), e, (2.9, 2.9, 2.9)); s.group(.1); s.ell(m('dark_'), e + norm(V(.5, -.7, -.6)) * 2.3, (1.0, 1.0, 1.0))
    mo = max(.18, b.g('mouth'))
    def face(z, at, U, fg):
        fg = fg0; ink = (16, 10, 22)
        for zz, k, s_ in ((-5.6, 1., 1), (5.2, .82, -1)):
            x, y = at(.4, zz); z.poly([(x - 4.0 * U * k, y - (1.2 if s_ > 0 else .0) * U), (x - 1.4 * U * k, y - 2.7 * U), (x + 1.4 * U * k, y - 2.7 * U), (x + 4.0 * U * k, y - (.0 if s_ > 0 else 1.2) * U), (x + 1.9 * U * k, y + 2.1 * U), (x + .0 * U, y + 7.0 * U), (x - 1.9 * U * k, y + 2.1 * U)], ink, fg); z.poly([(x - 2.7 * U * k, y - (.5 if s_ > 0 else -.3) * U), (x, y - 1.6 * U), (x + 2.7 * U * k, y + (.3 if s_ > 0 else -.5) * U), (x, y + 1.6 * U)], (246, 244, 232), fg); z.oval(x + .5 * U, y - .1 * U, 1.2 * U, 1.3 * U, (150, 40, 200), fg); z.oval(x + .5 * U, y - .1 * U, .6 * U, .8 * U, ink, fg)
            z.stroke([at(6.6, zz - 3.4 * s_), at(6.4, zz), at(3.8, zz + 2.6 * s_)], [.5 * U, 1.5 * U, .9 * U], ink, fg)
        x, y = at(-9.4, .1); grin(z, x, y, U, 7.6, 2.2 + 2.6 * mo, fg, ink, gum=(70, 8, 26), n=9, bend=.52, w1=6.2)
        for zz in (-9.0, 8.4): x, y = at(-5.6, zz); z.poly([(x, y - 1.7 * U), (x + 1.1 * U, y), (x, y + 1.7 * U), (x - 1.1 * U, y)], (196, 30, 46), fg)
    paint(b, face)
def motley(b):
    """a costume in halves, purple and red: every limb has one colour, the other one than the half of the body it belongs to; a collar of eight points with bells, long black shoes that curl"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; X, U_, Z_ = T[:, 0], T[:, 1], T[:, 2]; o = tl(0, 0, 0)
    s.tex.append((set(range(b.body_g, s.g + 1)), lambda P, N: np.where((P - o) @ Z_ > 0, m('hatr'), m('hatp'))))
    n = 8; s.group(.5)      # the skirt of the tunic in points
    for k in range(n): a0, a1 = T_ * k / n, T_ * (k + 1) / n; am = (a0 + a1) / 2; f = lambda a, y, r: p + H @ V(r * math.cos(a), y, r * 1.12 * math.sin(a)) - V(b.g('lag') * .2 * (y < -4), 0, 0); s.group(.3); s.quad(m('hatp' if k % 2 else 'hatr'), f(a0, 2, 8.6), f(a1, 2, 8.6), f(a1, -5, 10.2), f(a0, -5, 10.2), .8); s.tri(m('hatp' if k % 2 else 'hatr'), f(a0, -5, 10.2), f(a1, -5, 10.2), f(am, -12.5, 11.4), .8); s.group(.2); s.ell(m('gold'), f(am, -13, 11.4), (1.3,) * 3)
    s.group(.4); s.ell(m('belt_'), tl(0, 3.2, 0), (7.9, 1.7, 9.0), T); s.group(.2); s.box(m('gold'), tl(8.0, 3.2, 0), (.8, 1.9, 1.9), T, .4)
    for k in range(8):
        a0, a1 = T_ * (k - .5) / 8, T_ * (k + .5) / 8; am = T_ * k / 8; f = lambda a, y, r: tl(r * math.cos(a), y, r * 1.18 * math.sin(a)); s.group(.35); s.tri(m('hatr' if k % 2 else 'hatp'), f(a0, 23.4, 5.6), f(a1, 23.4, 5.6), f(am, 16.6, 13.8), 1.2); s.quad(m('hatr' if k % 2 else 'hatp'), f(a0, 23.4, 5.6), f(a1, 23.4, 5.6), f(a1, 21.4, 8.8), f(a0, 21.4, 8.8), 1.1); s.group(.2); s.ell(m('gold'), f(am, 15.9, 14.2), (1.5,) * 3)
    for sd in (-1, 1):
        hip, kn, an, F = b.leg[sd]; lg = b.leg_g[sd]; mt = 'hatr' if sd < 0 else 'hatp'; s.tex.append(({lg}, lambda P, N, mt=mt: np.full(len(P), m(mt))))
        s.group(.8); s.ell(m('boot'), an + F @ V(-.6, -1.8, 0), (4.8, 4.2, 4.4), F); s.chain(m('boot'), [an + F @ V(2, -3.0, 0), an + F @ V(12, -3.6, 0), an + F @ V(18.4, -1.4, 0), an + F @ V(20.4, 3.4, 0), an + F @ V(17.6, 5.4, 0)], [3.7, 3.2, 2.1, 1.3, .7]); s.group(.2); s.ell(m('gold'), an + F @ V(16.6, 5.8, 0), (1.5,) * 3)
        a, el, h, d = b.arm[sd] if hasattr(b, 'arm') and sd in b.arm else (None,) * 4
def motleyarm(b, sd, a, el):
    s, m = b.s, b.m; h = b.arm[sd][2]; u, d = norm(el - a), norm(h - el); g = b.arm_g[sd]; mt = 'hatr' if sd < 0 else 'hatp'
    s.tex.append(({g}, lambda P, N: np.full(len(P), m(mt)))); s.group(.5); s.ell(m(mt), a + u * 1.6, (6.6, 6.4, 6.6)); s.group(.3); s.cone(m('trim_'), h - d * 3.4, h - d * .4, 4.0, 5.4)
def jknife(s, m, c, v, k=1.0):
    v = norm(v); e = norm(np.cross(v, LF) + V(0, 0, .3)); s.group(.4); s.cone(m('grip_'), c - v * 5 * k, c + v * 3.4 * k, 1.5 * k, 1.5 * k); s.group(.2); s.ell(m('gold'), c - v * 5.6 * k, (1.8 * k,) * 3); s.cone(m('gold'), c + v * 3.6 * k - e * 3.8 * k, c + v * 3.6 * k + e * 3.8 * k, 1.1 * k, 1.1 * k); q = c + v * 4.4 * k; s.group(.2); s.quad(m('steel'), q - e * 2.5 * k, q + e * 2.5 * k, q + v * 13 * k + e * 2.1 * k, q + v * 13 * k - e * 2.4 * k, .7 * k); s.tri(m('steel'), q + v * 13 * k + e * 2.1 * k, q + v * 13 * k - e * 2.4 * k, q + v * 20 * k - e * 1.0 * k, .7 * k)
def knifehand(b, c, d):
    if b.p.get('nk') or b.p.get('rot'): return
    jknife(b.s, b.m, c, b.swordv, 1.05)
def knifegrip(b, d2): v = V(*b.p.get('nd', (.8, .6, 0))); b.swordv = norm(v - d2 * (v @ d2) * .7); return b.swordv
PUR = ('#22103c', '#3c1c66', '#5c2e96', '#8450c4', '#b48cec'); CRI = ('#4a0a18', '#821426', '#bc2438', '#e44c54', '#ff908c')
JEST = Y.S('jester', own='carnival', fine=1, curl=.3, face=dict(gaunt=.8, ch=1.15, br=1.2, jw=.86, jl=1.05, chin=1.15, hl=0, hollow=0, lip=0), hclear=22, head='jesterhead', outfit=['motley'], topmat='hatp', sleeve='hatp', fore='hatr', legmat='hatp', handmat='glove', cuffmat='boot', skirt=False, booth=.30, waist=.82, arm='motleyarm', nearfn='knifehand', neargrip='knifegrip', mouthk=None, face_planes=0,
    c=dict(skin=WHITE, hatp=PUR, hatr=CRI, trim_=('#8a7420', '#c0a030', '#f0d050', '#ffe88c', '#fff8d0'), gold=('#7a4a10', '#b87c1c', '#ecb438', '#ffdc70', '#fff6c8'), dark_=('#1a0c08',) * 5, glove=('#8e8a9c', '#c2bfcb', '#eceaf0', '#fbfafc', '#ffffff'), belt_=SHOE, top=PUR, pants=PUR, boot=SHOE, sole='#08080a', steel=('#4a525e', '#7e8996', '#b8c4d0', '#e2eaf0', '#ffffff'), grip_=('#1c0c10', '#34181c', '#54282c', '#7a4040', '#a86c64')))
J0 = K(fn=(-7, 0, -8), ff=(7, 0, 9), hf=(18, 40, 19), hn=(10, 35, -19), nd=(.8, .6, 0), lean=6, twist=8, hip=2, px=0, py=-2.4, nod=-5, mouth=.2, lag=1, sway=0, hx=1, hyy=0, gf=.25, gn=1., nk=0, angry=1)
JTH = [J0, K(J0, hn=(-6, 56, -24), nd=(-.5, .85, 0), lean=-4, twist=26, hip=8, px=-3, nod=0, hf=(28, 46, 14), mouth=.5), K(J0, hn=(-10, 62, -25), nd=(-.75, .6, 0), lean=-9, twist=34, hip=12, px=-5, nod=3, hf=(31, 48, 12), mouth=.9, ff=(9, 4, 9, 10), lag=-2), K(J0, hn=(37, 46, -9), nd=(1, .1, 0), lean=20, twist=-20, hip=-8, px=6, py=-6, nod=-12, hf=(2, 38, 25), mouth=1., nk=1, gn=.1, fn=(-15, 0, -8, -22), ff=(16, 0, 9), lag=8), K(J0, hn=(27, 36, -10), lean=16, twist=-14, px=5, py=-5, nod=-10, hf=(6, 38, 24), nk=1, gn=.3, mouth=.7, fn=(-14, 0, -8, -18), ff=(15, 0, 9), lag=5), K(J0, nk=0, lag=3)]
def jester(st, anim, i, n):
    from monsters import keys
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a)
    if anim == 'stand': return K(J0, py=-2.6 + .9 * sn, hf=(18, 40 + 1.4 * math.sin(a - .5), 19), hn=(10, 35 + 1.2 * sn, -19), nod=-5 + 5 * math.sin(a), hyy=.5 * math.sin(a - .7), sway=2 * math.sin(a - 1), ph=a, lag=1 + sn)
    if anim == 'walk':      # he skips
        from flesh import gait
        F_, N_ = gait(i / n + .5, 14, 10, 16, 32, .5), gait(i / n, 14, 10, 16, 32, .5); return K(J0, ff=(F_[0], F_[1], 9, F_[2]), fn=(N_[0], N_[1], -8, N_[2]), py=-2.4 + 2.2 * abs(sn), hip=-10 * cs, twist=12 * cs, lean=8, hf=(14 + 9 * cs, 42 + 3 * abs(sn), 21), hn=(9 - 9 * cs, 37 + 2 * abs(cs), -21), nod=-5 + 4 * sn, sway=4 * sn, lag=6 + 3 * math.sin(2 * a), ph=a)
    if anim == 'throw': p = keys(J0, JTH, (0, 1.1, 2.2, 3, 4, 5.6), i, ('nk',)); p['ph'] = i; return p
    if anim == 'death': import moves; q = dict(moves.death(dict(st, weapon=None), i)); q.update(mouth=.6, nk=1, lag=0); return q
    if anim == 'hurt': import moves; return moves.hurt(st, i, J0)
    if anim == 'drained': import jracula; q = dict(jracula.drained(st, i, J0)); q.update(nk=1); return q
# ================================================================================================ JACK IN THE BOX
class Head:
    """just enough of a body for a head to be built on: a scene, colours, and the place where the head is"""
    def __init__(b, s, m, hc, HR, st, p, neck): b.s, b.m, b.mats, b.hc, b.HR, b.st, b.p, b.k = s, m, m, hc, HR, st, p, s.S; b.face_groups = []; b.HRAD = V(14.6, 13.8, 14.2); b.hl = lambda x, y, z: hc + HR @ (V(x, y, z) * st.get('hs', 1.)); b.tl = lambda *a: neck
    def g(b, k, d=0): return b.p.get(k, d)
BLUEH = ('#0c1f5c', '#16389c', '#2c62e0', '#5c98ff', '#a8d0ff'); YEL = ('#8c6410', '#c4921c', '#f4c838', '#ffe47c', '#fff8d0'); BOXR = ('#4c0a12', '#861622', '#c22a34', '#e65250', '#ff9a88'); BOXB = ('#0f2c5c', '#1b4a94', '#2f72cc', '#5c9cec', '#a4ccff')
def jackhead(b):
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; mo = b.g('mouth'); h = b.st['hs']; r = np.random.RandomState(8); q_ = lambda *a: tuple(v * h for v in a); lag = b.g('lag'); jd = 4.4 * mo
    s.group(3.0 * h); s.ell(m('skin'), hl(-.6, 3.2, 0), q_(14.6, 13.6, 14.0), HR); s.ell(m('skin'), hl(3.4, -4.0, 0), q_(11.0, 8.6, 11.8), HR); s.cone(m('skin'), hl(7, 5.0, -6), hl(7, 5.0, 6), 6.0 * h, 6.0 * h); fg0 = [s.g]
    s.group(2.2 * h); s.ell(m('skin'), hl(4.4, -11.4 - jd, 0), q_(9.4, 4.8, 10.4), HR @ rz(-10 * mo)); s.ell(m('skin'), hl(9.4, -13.4 - jd * 1.1, 0), q_(4.6, 3.6, 5.6), HR); fg0.append(s.g); s.group(.8 * h); s.ell(m('maw_'), hl(5.2, -8.4 - jd * .5, 0), q_(8.6, 2.0 + jd * .72, 9.8), HR); mg = s.g; fg0.append(mg); b.face_groups = fg0
    s.group(.7 * h); s.ell(m('nose_'), hl(16.0, -2.6, 0), q_(4.2, 4.0, 4.2)); b.nose_g = s.g
    for z in (-1, 1): s.group(.4); s.ell(m('skin'), hl(0, -2.4, z * 13.6), q_(2.6, 4.2, 1.6), HR)
    for z in (-1, 1):      # blue hair: it stands out sideways as if he had put his fingers in a socket
        s.group(.6); s.ell(m('hair2'), hl(-4.4, 4.0, z * 11.0), q_(9.4, 10.6, 5.6), HR)
        for k in range(19): t = -1.0 + 4.0 * k / 18; L = 12 + 9 * r.random(); o = V(-4.4 + 5.6 * math.cos(t), 4.0 + 6.8 * math.sin(t), z * 12.4); d = norm(V(math.cos(t) * .9 - .30, math.sin(t) * 1.1 + .30, z * (.85 + .35 * math.sin(k * 1.7)))); e = o + d * L; md = o + d * L * .5 + V(1.6 * math.sin(k * 2), 1.8 * math.cos(k * 1.3), 0); s.group(.35); s.chain(m('hair' if k % 2 else 'hair2'), [hl(*o), hl(*md) - V(lag * .3, 0, 0), hl(*e) - V(lag * .8, 0, 0)], [3.4 * h, 2.5 * h, .3])
    for k in range(9): zz = (k - 4) * 2.7; o = V(-11.4, 5 + 2 * math.sin(k * 1.9), zz); d = norm(V(-1, .4 + .6 * r.random(), zz * .06)); s.group(.35); s.chain(m('hair' if k % 2 else 'hair2'), [hl(*o), hl(*(o + d * 8)) - V(lag * .3, 0, 0), hl(*(o + d * (14 + 7 * r.random()))) - V(lag * .8, 0, 0)], [3.4 * h, 2.4 * h, .3])
    if mo > 1.05: s.group(.4); s.chain(m('nose2'), [hl(3, -11 - jd * .8, 0), hl(10, -11.4 - jd * .8, 0), hl(17, -13 - jd, 1.4)], [3.0 * h, 2.8 * h, 1.4 * h])
    def face(z, at, U, fg):
        fg = fg0[:1]; U = U * h; ink = (20, 14, 40)
        for zz, k, s_ in ((-5.8, 1., 1), (5.4, .84, -1)):
            x, y = at(2.4, zz); z.poly([(x - 4.4 * U * k, y - 2.0 * U), (x, y - 4.6 * U), (x + 4.4 * U * k, y - 2.0 * U), (x + 3.4 * U * k, y + 3.0 * U), (x, y + 5.4 * U), (x - 3.4 * U * k, y + 3.0 * U)], (30, 58, 160), fg); z.oval(x, y + .2 * U, 3.0 * U * k, 3.1 * U, ink, fg); z.oval(x, y + .3 * U, 2.5 * U * k, 2.5 * U, (255, 244, 170), fg); z.oval(x + .6 * U * s_, y + .5 * U, .75 * U, .75 * U, (190, 10, 20), fg); z.oval(x + .6 * U * s_, y + .5 * U, .36 * U, .4 * U, (10, 0, 0), fg)
            z.stroke([at(9.4, zz - 3.6 * s_), at(9.0, zz), at(5.6, zz + 3.0 * s_)], [.7 * U, 1.7 * U, 1.0 * U], (24, 48, 150), fg)
        for zz in (-9.4, 8.6): z.stroke([at(-3.8, zz), at(-6.8, zz * 1.02), at(-9.0, zz * .92)], [.5 * U, 1.3 * U, .6 * U], (190, 24, 40), fg0)
        x, y = at(-6.6, .1, 13.6); grin(z, x, y, U, 10.4, 4.6 + jd * 1.12, fg0, (186, 18, 34), gum=(52, 6, 22), teeth=(255, 248, 224), n=11, bend=.36, w1=8.8)
    paint(b, face)
JK0 = K(y=0, sq=1., lid=0., out=0., ln=0., reach=0., hy=0., mo=.5, nod=0, tw=0, lag=0, sway=0)
def jack(anim, i, n):
    """a wooden box with a crank. Shut it hops; open there is a spring, and on the spring there is a head"""
    s = Scene(1.12, 32, 13); m = _mats(K(skin=WHITE, nose_=BLUEH, nose2=('#5c0a1c', '#94142c', '#d02c48', '#f05c70', '#ffa0a8'), hair=BLUEH, hair2=('#081440', '#102a74', '#1e48b4', '#4478e4', '#84b0ff'), tooth=('#a89c78', '#d8cca4', '#f6efd4', '#fffbea', '#ffffff'), maw_=('#1c0410', '#2c0818', '#440e24', '#641834', '#8a2848'), red_=BOXR, blue_=BOXB, yel=YEL, spr=('#5c5a6c', '#8c8a9c', '#bebccc', '#e6e4ee', '#ffffff'), cl1=BOXR, cl2=YEL, wood_=('#2c1a10', '#4e301c', '#77502f', '#a27a4c', '#cfae7c'), dark_=('#0a060c', '#120a14', '#1c1220', '#2c1e30', '#443048'), iron=('#23262e', '#454a56', '#707786', '#a0a8b6', '#d8dee8')))
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); s.segs = []; p = dict(JK0); from monsters import keys
    if anim == 'stand': p.update(lid=.0 + (6 if i in (2, 3) else 0), sq=1 + .015 * sn)
    if anim == 'hop': u = [K(sq=.84, y=0, lid=0), K(sq=1.10, y=7, lid=4, tw=-4), K(sq=1.05, y=20, lid=9, tw=-7), K(sq=1.0, y=25, lid=6, tw=-3), K(sq=1.02, y=17, lid=16, tw=3), K(sq=1.0, y=4, lid=30, tw=3), K(sq=.80, y=0, lid=36), K(sq=.95, y=0, lid=12)][int(i)]; p.update(u)
    O = K(JK0, lid=118, out=46, ln=8, mo=.55, nod=-4)
    if anim == 'open': p = keys(JK0, [K(JK0, sq=.86), K(JK0, sq=.80, lid=14, out=0), K(O, out=74, lid=150, sq=1.12, ln=-6, mo=1.3, nod=10, lag=-6), K(O, out=36, lid=112, sq=.94, ln=14, mo=.9, nod=-8, lag=3), K(O, out=52, sq=1.02, ln=4, mo=1.1), O], (0, 1, 2.4, 3.8, 5.2, 7), i, ())
    if anim == 'idle_o': p = K(O, out=46 + 4 * sn, ln=8 + 7 * math.sin(a - .8), mo=.55 + .25 * math.sin(2 * a), nod=-4 + 7 * math.sin(a + .6), sway=3 * cs, lag=2 * cs)
    if anim == 'bite': p = keys(O, [O, K(O, out=36, ln=-26, mo=.5, nod=18, sq=.92, lag=-2), K(O, out=34, ln=-32, mo=1.1, nod=24, sq=.90), K(O, out=52, ln=30, reach=140, hy=-2, mo=1.6, nod=-4, sq=1.06, lag=10), K(O, out=48, ln=34, reach=156, hy=-8, mo=.15, nod=-10, sq=1.04, lag=4), K(O, out=48, ln=24, reach=74, hy=0, mo=.3, nod=-4, lag=-5), O], (0, 1.6, 3, 4, 5, 6.4, 8), i, ())
    if anim == 'shut': p = keys(O, [O, K(O, out=20, ln=0, mo=.2, lid=110), K(JK0, out=0, lid=60), K(JK0, sq=.9), JK0], (0, 1, 2, 3, 4), i, ())
    fall = 0.; dead = anim == 'death'
    if dead: p = keys(O, [K(O, mo=1.3, out=64, ln=-14, nod=22), K(O, mo=1., out=70, ln=18, reach=18, nod=-10), K(O, mo=.8, out=44, ln=46, reach=50, hy=-26, nod=-22), K(O, mo=.5, out=20, ln=60, reach=64, hy=-50, nod=-34, sq=.97), K(O, mo=.35, out=22, ln=60, reach=63, hy=-47, nod=-30), K(O, mo=.3, out=20, ln=60, reach=64, hy=-50, nod=-34)], (0, 1.4, 2.8, 4, 5, 6), i, ()); fall = ss_((i - 1.4) / 2.6)
    if anim == 'hurt': h = hk(i); p = K(JK0, sq=1 - .16 * h, tw=-10 * h, lid=26 * h * (i > .5) + 6 * h)
    if anim == 'hurt_o': h = hk(i); p = K(O, out=46 + 8 * h, ln=8 - 42 * h, nod=-4 + 24 * h, mo=.55 + .7 * h, sway=5 * h, lag=-5 * h, sq=1 - .06 * h)
    if anim == 'drained': p = K(O, out=52 + 3 * sn, ln=-8 + 4 * sn, nod=16, mo=1.1)
    B = ry(p['tw'] + 6); q = p['sq']; w, h = 20.5 * (1 + (1 - q) * .7), 19.5 * q; c = V(0, p['y'] + h, 0); bl = lambda x, y, z: c + B @ V(x, y, z)
    # ---- the box: painted panels with a star, brass corners, a crank
    open_ = p['lid'] > 60; s.group(.5); s.box(m('red_'), c - UP * .6, (w, h - .6, w), B, 1.2); g = s.g
    def panel(P, N):
        d = (P - c) @ B; ax = np.abs(N @ B); fx = ax[:, 0] > ax[:, 2]; u = np.where(fx, d[:, 2], d[:, 0]); v = d[:, 1] / q; side = ax[:, 1] < .7; frame = (np.abs(u) > w - 4.2) | (np.abs(v) > 15.4); r_, t_ = np.hypot(u, v), np.arctan2(v, u); star = r_ < 10.5 * (.52 + .48 * np.abs(np.cos((t_ - math.pi / 2) * 2.5))) ** 1.6 + 1.2; line = (np.abs(np.abs(u) - (w - 4.2)) < .4) & (np.abs(v) < 15.6) | (np.abs(np.abs(v) - 15.4) < .4) & (np.abs(u) < w - 4)
        return np.where(side & line, -2, np.where(side & star & ~frame, m('yel'), np.where(side & ~frame, m('blue_'), 0)))
    s.tex.append(((g,), panel))
    for x, z in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        for y in (1, -1): s.group(.2); s.box(m('yel'), bl(x * (w - 1.6), y * (h - 2.4) - .6, z * (w - 1.6)), (2.6, 2.6, 2.6), B, .5)
    k = bl(2, 1, -w - .6); th = p['ln'] * .06 + i * .5 * (anim == 'hop'); s.group(.3); s.cone(m('iron'), k, k + B @ V(0, 0, -4), 2.0, 1.6); e = k + B @ V(8 * math.sin(th + .6), -8 * math.cos(th + .6), -4); s.group(.2); s.cone(m('iron'), k + B @ V(0, 0, -4), e, 1.2, 1.2); s.group(.2); s.cone(m('wood_'), e, e + B @ V(0, 0, -6), 2.0, 2.2)
    # ---- the lid turns on its back edge
    hg = bl(-w, h - .6, 0); LR = B @ rz(p['lid']); lc = hg + LR @ V(w, 1.8, 0); s.group(.5); s.box(m('red_'), lc, (w + 1.2, 2.2, w + 1.2), LR, .8); g = s.g; s.tex.append(((g,), lambda P, N: (lambda d: np.where((np.abs(d[:, 1]) < 1.7) & (np.abs(np.mod(d[:, 0] + d[:, 2] + 80, 8) - 4) < 2), m('yel'), 0))((P - lc) @ LR))); s.group(.3); s.ell(m('yel'), lc + LR @ V(0, 2.8, 0), (3.2, 1.8, 3.2), LR) if not open_ else None
    if p['out'] > 2 or open_:
        s.group(.2); s.box(m('dark_'), bl(0, h - .2, 0), (w - 2.4, .5, w - 2.4), B, .2)
        # ---- the neck: a spring in a striped sleeve, along a curve from the box to the head
        o = bl(0, h - 1, 0); lr = math.radians(p['ln']); e = o + V(p['out'] * math.sin(lr) + p['reach'], p['out'] * math.cos(lr) + p['hy'], p['sway']); c1 = o + V(p['reach'] * .08, max(14, p['out'] * .75), 0); c2 = e + V(-14 - p['reach'] * .28, 4 + p['reach'] * .06, 0) if p['reach'] > 8 else e + V(-3 * math.sin(lr), -p['out'] * .4, 0)
        bz = lambda t: o * (1 - t) ** 3 + c1 * 3 * t * (1 - t) ** 2 + c2 * 3 * t * t * (1 - t) + e * t ** 3; N_ = 26; L_ = sum(np.linalg.norm(bz((j + 1) / N_) - bz(j / N_)) for j in range(N_)); nc = max(5, int(12 + p['reach'] / 11)); fat = 7.4 - 1.6 * min(1, p['reach'] / 110)
        for j in range(nc): t0, t1 = j / nc, (j + 1) / nc; A, C = bz(t0), bz(t1); md = (A + C) / 2; f = fat * (1.12 - .22 * t0); s.group(.35); s.ell(m('cl1' if j % 2 else 'cl2'), md, (np.linalg.norm(C - A) * .62 + .6, f, f), frame_from(norm(C - A), V(.1, .3, 1)))
        for j in range(0, nc): A, C = bz(j / nc), bz((j + .02) / nc); s.group(.15); s.ring(m('spr'), A, norm(C - A), fat * (1.16 - .22 * j / nc), .9)
        HR = ry(14) @ rz(p['nod'] - p['ln'] * .15); hc = e + V(3.0, 11, 0); b = Head(s, m, hc, HR, dict(hs=1.22, k=1), dict(mouth=p['mo'], lag=p['lag']), e); s.head = s.g + 1; jackhead(b); s.head = (s.head, s.g, hc); s.segs.append((hc + HR @ V(6, -6, 0), hc + HR @ V(18, -9, 0)))
    s.pel = c; return s, m.l, (760, 330, 330, 270), 4
def _mats(c):
    from creatures import Mats
    return Mats(c)
# ================================================================================================ THE POSSESSED DOLL
def dollhead(b):
    """carved and varnished: black glass eyes, a jaw that is a separate piece of wood, hair painted on and combed flat. Afterwards the jaw hangs free and there are teeth in it"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; h = b.st.get('hs', 1.0); mad = b.g('mad'); mo = b.g('mouth'); q_ = lambda *a: tuple(v * h for v in a); r = lambda x, y, z: hl(x * h, y * h, z * h); hc = b.hc; jd = 7.5 * mo + 3.4 * mad
    s.group(4.0 * h); s.ell(m('skin'), r(-.6, 3.6, 0), q_(14.6, 13.6, 14.2), HR); s.ell(m('skin'), r(3.4, -4.0, 0), q_(11.2, 8.6, 12.0), HR)
    for z in (-1, 1): s.ell(m('skin'), r(8.6, -4.6, z * 7.4), q_(4.4, 3.8, 4.2), HR, k=1.2)
    s.ell(m('skin'), r(11.0, 1.6, 0), q_(3.4, 2.4, 8.4), HR, k=1.2); s.box(m('skin'), r(4, -20.5, 0), q_(30, 9.5, 7.2), HR, op=1); fg = s.g; b.face_groups.append(fg)
    s.group(.8 * h); s.chain(m('skin'), [r(13.4, .4, 0), r(16.0, -2.6, 0), r(17.2, -5.0, 0)], [1.2 * h, 1.7 * h, 2.3 * h]); b.nose_g = s.g
    jr = HR @ rz(-9 * mo - 4 * mad); jl = lambda x, y, z: hc + HR @ V(0, -7.4 * h - jd * h * .62, 0) + jr @ V(x * h, y * h, z * h)      # the jaw: a block between the two lines at the corners of the mouth
    s.group(.35 * h); s.ell(m('maw_'), r(5.6, -9.6 - jd * .35, 0), q_(7.4, 3.6 + jd * .5, 7.0), HR); mg = s.g; s.group(1.4 * h); s.ell(m('skin'), jl(6.2, -4.6, 0), q_(8.4, 4.8, 7.0), jr); s.ell(m('skin'), jl(10.6, -5.6, 0), q_(4.2, 4.2, 5.2), jr); s.box(m('skin'), jl(4, 5.6, 0), q_(30, 6.4, 12), jr, op=1); jg = s.g; b.face_groups += [mg, jg]
    s.group(.4); s.cone(m('neck_'), r(-2, -12, 0), b.tl(0, 22.6, 0), 4.4, 4.8) if not b.st.get('apart') else None
    for z in (-1, 1): s.group(.4); s.ell(m('skin'), r(-1, -3.0, z * 14.0), q_(2.8, 4.2, 1.7), HR); s.group(.15); s.ell(m('neck_'), r(-.6, -3.0, z * 15.2), q_(1.2, 2.4, .7), HR)
    # hair: one lacquered shell, a side parting, comb lines, a small wave in front; it comes loose later
    s.group(.7); s.ell(m('hair'), r(-2.2, 5.0, 0), q_(15.0, 13.8, 15.0), HR); s.ell(m('hair'), r(17.6, -5.4, 0), q_(16.4, 18.8, 17.6), HR, op=1); hg = s.g; s.tex.append(((hg,), lambda P, N: (lambda q: np.where(np.abs(q[:, 2] + 6.0 * h) < .5 * h, m('part_'), np.where(np.mod(np.hypot(q[:, 1] - 2 * h, q[:, 2] + 6 * h) + .12 * q[:, 0], 3.3 * h) < .62 * h, -2, 0)))((P - hc) @ HR)))
    s.group(.5); s.chain(m('hair'), [r(8.6, 13.0, -4), r(12.6, 14.6, 0), r(12.0, 13.0, 6), r(8.4, 9.8, 11.4)], [2.0 * h, 2.8 * h, 2.4 * h, .8 * h]); [(s.group(.3), s.tri(m('hair'), r(5.4, 2.0, z * 13.6), r(.6, 2.0, z * 14.4), r(3.8, -6.4, z * 13.2), .8)) for z in (-1, 1)]
    if mad > .5:
        for k, P in enumerate(([(8, 14, -6), (14, 20, -9), (19, 16, -12)], [(4, 17, 2), (6, 24, 4), (2, 28, 6)], [(-4, 17, -5), (-9, 23, -9), (-16, 22, -11)], [(-9, 14, 5), (-17, 17, 8), (-23, 12, 9)], [(9, 14, 5), (15, 19, 8), (20, 14, 11)])): s.group(.3); s.chain(m('hair'), [r(*q) for q in P], [1.9 * h, 1.5 * h, .3])
        T = [(12.2 - .085 * zz * zz, zz) for zz in np.linspace(-6.0, 6.0, 7)]
        for k, (x, zz) in enumerate(T): L = 4.4 if k % 2 else 5.8; s.group(.12); s.cone(m('tooth'), r(x, -7.4, zz), r(x + .8, -7.4 - L, zz), 1.35 * h, .15); s.group(.12); s.cone(m('tooth'), jl(x - .4, -1.4, zz * .92), jl(x + .2, -1.4 + L * .8, zz * .92), 1.25 * h, .15)
    def face(z, at, U, fgs):
        U = U * h; F = [fg]; ink = (14, 10, 16); dk = (122, 74, 58); A = lambda y, zz, x=13.4: at(y * h, zz * h, x * h)
        for zz, k, s_ in ((-5.7, 1., 1), (5.3, .83, -1)):
            x, y = A(.4, zz); z.oval(x, y + .1 * U, 4.3 * U * k, 3.7 * U, dk, F, .55, soft=.8 * U)
            if mad < .5:
                z.oval(x, y, 3.7 * U * k, 3.3 * U, ink, F); z.oval(x, y, 3.1 * U * k, 2.7 * U, (250, 246, 236), F); z.oval(x + .15 * U, y + .05 * U, 2.65 * U * k, 2.45 * U, (6, 4, 10), F); z.oval(x - .3 * U, y - .9 * U, .6 * U, .6 * U, (255, 255, 255), F); z.stroke([A(6.6, zz - 3.6), A(7.7, zz), A(6.4, zz + 3.6)], [.8 * U, 1.7 * U, .8 * U], (24, 16, 22), F)
            else:
                if b.g('out') > .5: z.oval(x, y + .5 * U, 3.7 * U * k, 3.2 * U, ink, F); z.oval(x - .8 * U, y - .4 * U, .7 * U, .7 * U, (120, 110, 130), F); continue
                z.poly([(x - 4.4 * U * k, y - (2.4 if s_ > 0 else .4) * U), (x + 4.4 * U * k, y - (.4 if s_ > 0 else 2.4) * U), (x + 3.0 * U * k, y + 3.4 * U), (x - 3.0 * U * k, y + 3.4 * U)], ink, F); z.oval(x, y + .7 * U, 2.7 * U * k, 2.3 * U, (255, 26, 20), F); z.oval(x, y + .7 * U, 1.5 * U * k, 1.3 * U, (255, 150, 70), F); z.oval(x, y + .7 * U, .6 * U * k, .9 * U, (255, 250, 220), F); z.stroke([A(8.4, zz - 3.8 * s_), A(3.8, zz + 3.4 * s_)], [1.0 * U, 2.0 * U], (24, 16, 22), F)
        for zz in (-9.6, 8.8): x, y = A(-5.0, zz); z.oval(x, y, 2.4 * U, 2.1 * U, (226, 104, 86), F, .7, soft=.8 * U)
        if mad < .5:      # the painted smile, right across to the cheeks; the lower half of it is on the jaw
            x, y = A(-8.0, .1); z.stroke([A(-4.6, -8.8), A(-7.0, -7.0), A(-8.0, -3.4), A(-8.2, 0), A(-8.0, 3.2), A(-7.0, 6.2), A(-4.8, 7.8)], [.7 * U, 1.5 * U, 1.7 * U, 1.7 * U, 1.7 * U, 1.5 * U, .7 * U], (170, 26, 34), F + [jg])
            if mo > .12: [z.poly([A(-7.6, q * 1.9 - .8), A(-7.6, q * 1.9 + .8), A(-9.6, q * 1.9 + .7), A(-9.6, q * 1.9 - .7)], (250, 246, 232), F + [mg]) for q in range(-2, 3)]
        else:
            for a_, b_, c_ in ((A(10.6, -8), A(6.4, -9.6), A(2.0, -9.0)), (A(-3, 9), A(-6, 7.6), A(-7, 9))): z.stroke([a_, b_, c_], .7 * U, (40, 14, 16), F)      # cracks in the varnish
    if b.st.get('apart') and not b.g('out'): hauntglow(b)
    paint(b, face)
    if mad > .5 and b.g('out') < .5:
        from monsters import lights
        lights(s, hc, [r(14.4, -.2, zz) for zz in (-5.6, 5.2)], 3.0, k=.9, slit=1.2)
def tux(b, coat='coat_', lapel='lapel', bow='bow_'):
    """a dinner jacket: lapels, a white shirt front with studs, a bow tie, two tails"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; X, U_, Z_ = T[:, 0], T[:, 1], T[:, 2]; bk = b.st.get('bulk', 1) ** .8; o = tl(0, 0, 0)
    def f(P, N): x, y, z = (P - o) @ X, (P - o) @ U_, (P - o) @ Z_; w = .6 + np.maximum(0, y - 5.0) * .33; return np.where((x > 0) & (np.abs(z) < w * bk), np.where((np.abs(z) < .7) & (np.abs(np.mod(y, 4.4) - 2.2) < .7), m('stud'), m('shirt_')), np.where((x > 0) & (np.abs(z + .4) < .3) & (y <= 5), -2, 0))
    s.tex.append((set(range(b.body_g, s.g + 1)), f)); s.group(1.4); s.ell(m(coat), tl(.2, 9.4, 0), (8.2 * bk, 7.0, 9.8 * bk), T); s.tex.append(((s.g,), f)); s.group(1.0); s.cone(m(coat), tl(0, 4.4, 0), p + H @ V(0, -3.6, 0), 8.4 * bk, 9.6 * bk); g = s.g; s.tex.append(((g,), lambda P, N: (lambda x, y, z: np.where((x > 0) & (np.abs(z) < .5 + .55 * np.maximum(0, 2 - y)), m('trou'), 0))((P - o) @ X, (P - o) @ U_, (P - o) @ Z_)))
    for z in (-1, 1):
        A, B, C, D = tl(5.8, 22.6, z * 5.6 * bk), tl(9.4 * bk ** .5, 15.4, z * 6.4 * bk), tl(9.2 * bk ** .5, 5.2, z * .9), tl(8.8 * bk ** .5, 16.8, z * 3.4 * bk); s.group(.3); s.tri(m(lapel), A, B, D, .8); s.tri(m(lapel), D, B, C, .8); s.group(.2); s.ell(m('stud'), tl(9.0 * bk ** .5, 5.0 - 0, z * 2.6), (.8, 1.0, 1.0), T)
        lag, sw = b.g('lag'), b.g('sway'); q = p + H @ V(-3.4, 0, z * 4.8 * bk); e = q + V(-5 - lag * .9, -15.5, z * 1.4 + sw * .4); s.group(.5); s.quad(m(coat), q + H @ V(1.6, 0, -4.4 * z), q + H @ V(1.6, 0, 4.4 * z), e + V(0, 0, 3.6 * z), e + V(0, 0, -2.4 * z), 1.3) if not b.p.get('rot') else None
        s.group(.3); s.tri(m('shirt_'), tl(4.4, 25.2, z * 5.0), tl(8.0, 23.4, z * 1.2), tl(7.4, 20.2, z * 5.4), .7)
    k = tl(9.4 * bk ** .4, 21.6, 0); s.group(.3)
    for z in (-1, 1): s.tri(m(bow), k, k + T @ V(.4, 3.4, z * 6.8), k + T @ V(.4, -3.2, z * 6.8), 1.4)
    s.group(.2); s.ell(m(bow), k + X * .6, (1.6, 1.9, 1.7), T)
def bluetux(b): tux(b)
def dollarm(b, sd, a, el):
    """a ball at the shoulder, a line at the elbow, a line at the wrist: he can be taken apart"""
    s, m = b.s, b.m; h = b.arm[sd][2]; u, d = norm(el - a), norm(h - el); ar = b.st.get('ar', 4.7); s.group(.4); s.ell(m('coat_'), a + u * 1.0, (ar * 1.3,) * 3); s.group(.15); s.ring(m('dark_'), a + u * 4.6, u, ar * 1.10, .55); s.group(.15); s.ring(m('dark_'), el - u * .6, norm(u + d), ar * 1.02, .55); s.group(.3); s.cone(m('shirt_'), h - d * 3.0, h - d * .2, ar * .98, ar * .98); s.group(.15); s.ring(m('dark_'), h + d * .3, d, ar * .72, .5); s.group(.15); s.ell(m('gold'), h - d * 1.4 + V(0, 0, sd * ar * .9), (.9,) * 3)
def dollleg(b):
    s, m = b.s, b.m
    for sd in (-1, 1): hip, kn, an, F = b.leg[sd]; u, d = norm(kn - hip), norm(an - kn); lr = b.st.get('lr', 6.); s.group(.15); s.ring(m('dark_'), hip + u * 5.0, u, lr * 1.0, .6); s.group(.15); s.ring(m('dark_'), kn, norm(u + d), lr * .86, .6); s.group(.15); s.ring(m('dark_'), an + UP * 2.6, d, lr * .72, .5); s.group(.2); s.ell(m('shine'), an + F @ V(8.4, -.6, -1.6), (1.8, .8, 1.0), F)
DWOOD = ('#6c3a2a', '#a8694c', '#dea47c', '#f4c8a0', '#ffe8cc'); TUXB = ('#0c1c4c', '#142e7c', '#2148b4', '#4070dc', '#80a4f8'); LAP = ('#070d24', '#0d1640', '#162360', '#26388c', '#4c62b8'); SHIRT = ('#8c90a4', '#bcc0d0', '#e8eaf2', '#fafbff', '#ffffff')
DOLL = Y.S('doll', own='carnival', k=1.5, hs=1.16, hup=1.5, fine=1, curl=.3, face=dict(smooth=1), hclear=24, head='dollhead', outfit=['bluetux', 'dollleg'], topmat='coat_', sleeve='coat_', fore='coat_', legmat='trou', handmat='skin', cuffmat='boot', skirt=False, booth=.16, hand=1.16, ar=4.6, lr=5.8, arm='dollarm', mouthk=None, face_planes=0, trailc=((110, 60, 60), (220, 170, 150), (255, 244, 230)),
    c=dict(skin=DWOOD, hair=('#050408', '#0e0c14', '#1c1a26', '#38364a', '#6c6a88'), part_='#6c3a2a', neck_=('#4a2418', '#7a4430', '#b07850', '#d09c70', '#e8c49c'), maw_=('#16040a', '#240810', '#360e18', '#501822', '#742834'), tooth=('#a89c78', '#d8cca4', '#f6efd4', '#fffbea', '#ffffff'), coat_=TUXB, lapel=LAP, bow_=('#5c0a10', '#981420', '#d8283a', '#ff5a5c', '#ffb0a4'), shirt_=SHIRT, stud='#16141c', trou=('#0a163c', '#102462', '#1a3890', '#3058b8', '#6488dc'), dark_=('#06060a',) * 5, gold=('#7a4a10', '#b87c1c', '#ecb438', '#ffdc70', '#fff6c8'), boot=SHOE, shine='#9a9ab0', sole='#08080a', top=TUXB, pants=LAP))
D0 = K(fn=(-7, 0, -9), ff=(8, 0, 10), hf=(21, 38, 20), hn=(8, 34, -22), lean=3, twist=6, hip=2, px=0, py=-1.4, nod=-2, mouth=0, mad=0, lag=1, sway=0, hx=0, hyy=0, gf=.3, gn=.3, angry=0)
DPU = [D0, K(D0, hn=(-10, 42, -24), gn=1., hf=(26, 46, 14), gf=1., lean=-5, twist=30, hip=10, px=-4, nod=2, fn=(-10, 0, -9), ff=(9, 2, 10, 6), lag=-2), K(D0, hn=(-14, 45, -23), gn=1., hf=(27, 47, 13), gf=1., lean=-10, twist=36, hip=12, px=-6, nod=5, mouth=.3, fn=(-11, 0, -9), ff=(10, 4, 10, 12), lag=-4), K(D0, hn=(44, 47, -8), gn=1., hf=(-2, 40, 25), gf=1., lean=22, twist=-28, hip=-12, px=9, py=-7, nod=-12, mouth=.5, fn=(-18, 0, -9, -24), ff=(20, 0, 10), lag=9), K(D0, hn=(36, 43, -10), gn=1., hf=(0, 39, 25), gf=1., lean=18, twist=-22, hip=-9, px=8, py=-6, nod=-10, mouth=.3, fn=(-17, 0, -9, -20), ff=(19, 0, 10), lag=5), D0]
DGA = [D0, K(D0, lean=-9, nod=-8, mouth=.15, hf=(17, 46, 25), hn=(5, 44, -28), py=-1, px=-3), K(D0, lean=-14, nod=-13, mouth=.35, hf=(15, 50, 28), hn=(2, 48, -31), px=-5, hyy=1), K(D0, lean=20, nod=-6, mouth=1.35, hf=(5, 36, 29), hn=(-7, 34, -31), px=4, py=-5, hx=4, fn=(-14, 0, -9, -16), ff=(14, 0, 10), lag=5), K(D0, lean=17, nod=-4, mouth=1.2, hf=(6, 37, 29), hn=(-6, 35, -31), px=4, py=-5, hx=4, fn=(-14, 0, -9, -16), ff=(14, 0, 10), lag=4), D0]
DGR = [D0, K(D0, hf=(38, 48, 12), hn=(33, 46, -13), gf=0, gn=0, lean=22, twist=0, px=6, py=-5, nod=-6, mouth=.6, fn=(-14, 0, -9, -16), ff=(16, 0, 10)), K(D0, hf=(32, 50, 11), hn=(28, 48, -12), gf=.9, gn=.9, lean=12, px=4, py=-4, nod=0, mouth=.7), K(D0, hf=(26, 86, 22), hn=(-6, 84, -30), gf=.9, gn=.9, lean=-8, px=-2, nod=-24, mouth=1.8), K(D0, hf=(24, 82, 24), hn=(-9, 78, -32), gf=.4, gn=.4, lean=-9, px=-2, nod=-28, mouth=2.0), K(D0, hf=(18, 44, 22), hn=(8, 42, -24), gf=.3, gn=.3, lean=-6, px=-2, nod=8, mouth=0, hyy=1), K(D0, hf=(20, 34, 11), hn=(16, 32, -12), gf=.2, gn=.2, lean=4, nod=0, mouth=0)]
def doll(st, anim, i, n):
    from monsters import keys
    from flesh import gait
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a)
    if anim == 'stand': return K(D0, py=-1.6 + .7 * sn, hf=(21, 38 + math.sin(a - .5), 20), hn=(8, 34 + sn, -22), nod=-2 + 2 * sn, hyy=.4 * math.sin(a - .7), ph=a, lag=1 + sn)
    if anim == 'walk': F_, N_ = gait(i / n + .5, 13, 9, 22, 20, .54), gait(i / n, 13, 9, 22, 20, .54); return K(D0, ff=(F_[0], F_[1], 10, F_[2]), fn=(N_[0], N_[1], -9, N_[2]), py=-2.6 - 1.4 * math.cos(2 * a - .4), hip=-9 * cs, twist=12 * cs, lean=5, hf=(14 + 10 * cs, 40 + 2 * abs(cs), 21), hn=(9 - 11 * cs, 36 + 2 * abs(cs), -22), nod=-2 + 5 * sn, sway=3 * sn, lag=5 + 2 * math.sin(2 * a), ph=a)      # stiff, as if somebody else moved the legs
    if anim == 'laugh': k = (0, .8, 1, .3, .9, .4, 1, .25)[int(i) % 8]; return K(D0, mouth=.15 + .85 * k, nod=-6 - 9 * k, lean=-3 - 4 * k, hyy=1.6 * k, hf=(20, 42 + 3 * k, 22), hn=(7, 38 + 3 * k, -25), ph=i)
    if anim == 'swing': p = keys(D0, DPU, (0, 2.6, 5, 6, 7.2, 10), i, ()); p['ph'] = i; return p
    if anim == 'gas': p = keys(D0, DGA, (0, 1.6, 3, 4, 7, 9), i, ()); p['ph'] = i; p['nod'] += 1.6 * math.sin(i * 2.1) if 4 <= i < 8 else 0; return p
    if anim == 'grab': p = keys(D0, DGR, (0, 2, 3.4, 6, 8, 10, 11), i, ()); p['ph'] = i; return p
    if anim == 'turn':      # the wood creaks, the head comes up off the neck
        T = [D0, K(D0, lean=14, nod=-22, py=-6, hf=(17, 46, 13), hn=(12, 44, -14)), K(D0, lean=16, nod=-24, py=-7, hf=(17, 46, 12), hn=(12, 44, -13)), K(D0, lean=-10, nod=-16, hf=(12, 70, 33), hn=(-6, 66, -38), gf=0, gn=0, mouth=1.4, mad=1, hyy=5, py=2), K(D0, lean=-4, nod=4, hf=(18, 58, 34), hn=(0, 54, -38), gf=.1, gn=.1, mouth=.8, mad=1, hyy=6, py=3)]; p = keys(D0, T, (0, 1.6, 3.6, 5, 7), i, ('mad',)); p['ph'] = i; p['twist'] = 6 + (5 * (-1) ** int(i) if 1 < i < 4.5 else 0); return p
    if anim == 'death': import moves; return dict(moves.death(dict(st, weapon=None), i * 7 / 11), mouth=.8)
# ---- after half his strength: the pieces float. The arms are sheets of their own; the game moves them
DOLL2 = dict(DOLL, id='doll2', k=1.8, apart=1, nohand=1, hup=21, arm=None, limbfn='gaplimb', outfit=['bluetux2'], c=dict(DOLL['c'], coat_=('#0a1638', '#10245c', '#1a3888', '#3458b0', '#6c8cd8'), ghost=('#2c8c50', '#4cc474', '#8cf0a4', '#ccffd4', '#ffffff')))
def bluetux2(b):
    tux(b); s, m, tl, T = b.s, b.m, b.tl, b.T
    for z in (-1, 1): s.group(.4); s.ell(m('neck_'), tl(0, 20.5, z * 10.4), (3.4, 3.6, 3.0), T)      # sockets
    s.group(.4); s.ell(m('neck_'), tl(0, 24.6, 0), (5.0, 2.2, 5.0), T)
    for P in ([(9.2, 12, -4), (9.6, 8, -6), (8.6, 4, -5)], [(8.6, 17, 6), (9.2, 13, 7)]): s.group(.15); s.chain(m('dark_'), [tl(*q) for q in P], [.5] * len(P))
def hauntglow(b):
    """what holds him together: green threads of light between the pieces"""
    s, m, tl = b.s, b.m, b.tl; ph = b.g('ph'); W = lambda A, B, k, r=1.0: (s.group(.15), s.chain(m('ghost'), [A + (B - A) * t + V(1.6 * math.sin(ph + k + t * 6), 0, 1.6 * math.cos(ph * 1.3 + k + t * 5)) * math.sin(math.pi * t) for t in np.linspace(0, 1, 7)], [r * (1.5 - abs(t - .5) * 2) for t in np.linspace(0, 1, 7)]))
    for k in range(5): W(tl(3.4 * math.cos(k * 1.26), 25, 4.6 * math.sin(k * 1.26)), b.hc + V(-2 + 4 * math.cos(k * 1.26), -15.5, 6.5 * math.sin(k * 1.26)), k * 2, 1.3)
    for n, (A, B) in enumerate(getattr(b, 'ghosts', [])):
        for k in range(3): o = V(2.6 * math.cos(k * 2.1 + n), 0, 2.6 * math.sin(k * 2.1 + n)); W(A + o, B + o, k * 2 + n, 1.2)
    for sd in (-1, 1): s.group(.3); s.ell(m('ghost'), tl(0, 20.5, sd * 12.6), (2.4, 2.4, 1.6))
GAPS = (14.0, 21.0, 26.5)      # how far thigh, shin and foot have come away
def gaplegs(b, side, hip, knee, an, F, ld, lr):
    s, m = b.s, b.m; k = 1 - b.g('out'); A, B, C = (-UP * g * k for g in GAPS); u, d = norm(knee - hip), norm(an - knee); s.group(1.0); s.cone(m('trou'), hip + u * 4.0 + A, knee - u * 1.6 + A, lr * 1.12, lr * .94); s.group(.2); s.ell(m('neck_'), hip + u * 1.6 + A, (lr * .74,) * 3); s.ell(m('neck_'), knee - u * .8 + A, (lr * .70,) * 3); s.group(1.0); s.cone(m('trou'), knee + d * 2.4 + B, an + UP * 5.6 + B, lr * .94, lr * .84); s.group(.3); s.ell(m('neck_'), knee + d * 1.0 + B, (lr * .66,) * 3); s.cone(m('neck_'), an + UP * 5.6 + B, an + UP * 4.2 + B, lr * .56, lr * .56)
    s.group(1.2); s.ell(m('boot'), an + F @ V(-.8, -1.4, 0) + C, (5.6, 4.8, 5.0), F); s.ell(m('boot'), an + F @ V(6.6, -2.9, 0) + C, (8.2, 3.8, 5.0), F); s.group(.2); s.box(m('sole'), an + F @ V(3.4, -5.7, 0) + C, (9.6, .9, 4.8), F, .8); s.group(.2); s.ell(m('shine'), an + F @ V(9.0, -.4, -1.6) + C, (2.0, .8, 1.2), F); s.group(.3); s.ell(m('neck_'), an + UP * 2.4 + C, (lr * .62, 1.8, lr * .62))
    if k > .5: b.ghosts = getattr(b, 'ghosts', []) + [(hip + UP * 2, hip + u * 1.6 + A), (knee + A, knee + d + B), (an + UP * 4 + B, an + UP * 3 + C)]
E0 = K(fn=(-13, 33, -12, -14), ff=(13, 36, 13, 8), hf=(20, 50, 22), hn=(10, 46, -24), lean=4, twist=4, hip=2, px=0, py=39, nod=-4, mouth=.35, mad=1, lag=2, sway=0, hx=2, hyy=0, angry=1, noclear=1)
def doll2(st, anim, i, n):
    from monsters import keys
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); fl = lambda p, k=1.: dict(p, py=p['py'] + 2.2 * k * math.sin(a), hyy=p['hyy'] + 1.8 * k * math.sin(a - 1.1), fn=(p['fn'][0] + k * cs, p['fn'][1] + 2.4 * k * math.sin(a - 2), p['fn'][2], p['fn'][3] + 5 * k * math.sin(a - 1)), ff=(p['ff'][0] - k * cs, p['ff'][1] + 2.4 * k * math.sin(a - 3), p['ff'][2], p['ff'][3] + 5 * k * math.sin(a)), ph=a)
    if anim == 'stand': return fl(dict(E0, nod=-4 + 5 * math.sin(a - .6), mouth=.35 + .12 * sn))
    if anim == 'laugh': k = (0, .8, 1, .3, .9, .4, 1, .25)[int(i) % 8]; return fl(dict(E0, mouth=.3 + .9 * k, nod=-5 - 11 * k, lean=-4 - 4 * k, hyy=3 * k), .5)
    if anim == 'cast': p = keys(E0, [E0, K(E0, lean=-12, nod=8, px=-6, twist=12, mouth=.7), K(E0, lean=22, nod=-12, px=7, twist=-10, mouth=1.2, hx=5, lag=8), E0], (0, 2, 4, 7), i, ()); p['ph'] = i; return p
    if anim == 'gas': p = keys(E0, [E0, K(E0, lean=-12, nod=-8, mouth=.4, px=-4), K(E0, lean=-15, nod=-12, mouth=.6, px=-6, hyy=3), K(E0, lean=20, nod=-4, mouth=1.5, px=4, hx=6, lag=6), K(E0, lean=17, nod=-2, mouth=1.4, px=4, hx=6, lag=5), E0], (0, 1.6, 3, 4, 7, 9), i, ()); p['ph'] = i; return p
    if anim == 'death':      # the green goes out and every piece drops for itself
        u = ss_((i - 1.6) / 3.6); w = max(0, 1 - abs(i - 6.4) / 1.2) * (i > 5); f = lambda A, B: tuple(x * (1 - u) + y * u for x, y in zip(A, B)); q = K(E0, mouth=1.5 - 1.0 * u, nod=20 - 92 * u, py=39 - 67.5 * u + 2 * w, px=4 * u, lean=-8 - 74 * u, twist=4 + 6 * u, fn=f(E0['fn'], (34, 1.5 + 3 * w, -20, 66)), ff=f(E0['ff'], (38, 2 + 2 * w, 17, 78)), hx=2 - 30 * u, hyy=(4 * math.sin(min(1, i / 2.) * math.pi) * (1 - u) - 29 * u + 6 * w), lag=0, out=u, mad=1, ph=0); return q
def dollhand(anim, i, n):
    """one arm on its own, reaching to the right: sleeve, a gap, forearm, a gap, hand. It hangs loose, makes a fist, or comes with the flat of the hand"""
    s = Scene(1.86, 30, 9); m = _mats(dict(DOLL2['c'])); a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); s.segs = []; b = Head(s, m, V(0, 0, 0), np.eye(3), dict(fine=1, hand=1.36, curl=.3, c={}), {}, V(0, 0, 0)); fl = anim in ('float', 'aim')
    A = dict(float=(V(-19, 14 + sn, 0), V(-6, -5 + sn, -1), V(13, 5 + 1.6 * math.sin(a - 1), 0), .35), aim=(V(-24, 4, 0), V(-9, -9, -2), V(-1, 11 + sn, 0), 1.), fist=(V(-39, 1.2 * sn, 0), V(-19, -1.6, 0), V(6, 0, 0), 1.), slap=(V(-32, 5, 0), V(-14, -4, -1), V(8, 3, 0), .04), lie=(V(-20, 5.4, 2), V(-3, 5.4, -4), V(15, 4.6, 1), .3))[anim]; sh, el, h, cu = A
    if anim != 'lie': up = V(0, 34, 0); sh, el, h = sh + up, el + up, h + up
    if anim == 'slap': k = (.0, .4, 1, 1)[int(i) % 4]; h = h + V(0, 9 * (1 - k), 0)
    u, d = norm(el - sh), norm(h - el); s.group(1.0); s.cone(m('coat_'), sh, el - u * 4.6, 6.4, 5.4); s.ell(m('coat_'), sh, (7.0,) * 3); s.group(.3); s.ell(m('neck_'), el - u * 3.8, (4.0,) * 3); s.group(.3); s.ell(m('neck_'), sh - u * 6.4, (3.2,) * 3); s.group(1.0); s.cone(m('coat_'), el + d * 6.6, h - d * 9.4, 5.4, 4.8); s.group(.3); s.ell(m('neck_'), el + d * 4.8, (3.8,) * 3); s.group(.4); s.cone(m('shirt_'), h - d * 10.0, h - d * 7.4, 5.1, 5.1); s.group(.2); s.ell(m('gold'), h - d * 8.6 + V(0, 0, -5), (1.1,) * 3); s.group(.3); s.ell(m('neck_'), h - d * 6.6, (3.0,) * 3)
    if anim != 'lie':
        for k in range(2): s.group(.15); q = lambda A_, B_: s.chain(m('ghost'), [A_ + (B_ - A_) * t + V(0, 1.2 * math.sin(a + k * 3 + t * 6), 1.2 * math.cos(a + k * 2 + t * 5)) * math.sin(math.pi * t) for t in np.linspace(0, 1, 6)], [.9, 1.3, 1.5, 1.5, 1.3, .9]); q(el - u * 2.4 + LF * (k - .5) * 4, el + d * 4.4 + LF * (k - .5) * 4); q(h - d * 5.6 + LF * (k - .5) * 3.4, h + d * .8 + LF * (k - .5) * 3.4)
    import bosshands; b.p = dict(gn=cu, sn=.7 if anim == 'slap' else .3); out = norm(V(-.25, .30, -1)) if anim != 'slap' else norm(V(-1, .1, -.5)); hd = d if anim != 'slap' else norm(V(.25, 1, -.1)); hd = hd if anim != 'aim' else norm(V(1, .1, 0)); bosshands.hand(b, h, hd, out, norm(V(.1, .3, 1)) if cu > .9 else None, 1.0); s.pel = el; return s, m.l, (230, 170, 115, 130), 4
# ================================================================================================ THE MAN WHO SWEARS IT WAS NOT HIM
def showhead(b):
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b, ears=True); lag = b.g('lag'); s.group(.7); s.ell(m('hair'), hl(-2.2, 4.4, 0), (14.8, 13.8, 14.8), HR); s.ell(m('hair'), hl(17.6, -5.6, 0), (16.4, 18.0, 17.2), HR, op=1)
    for k, z in enumerate((-9, -5, -1, 3, 7)): waves(b, [(9.6, 11.6 - abs(z) * .3, z), (4, 17.6 - abs(z) * .35, z * 1.1), (-6, 16.4 - abs(z) * .3, z * 1.2), (-14.6, 8, z * 1.2)], 2.0, k * 1.7, 'hair' if k % 2 else 'hair2', .8, 10)
    waves(b, [(9.6, 13, -3), (15, 11, -6), (15.4, 5, -7.4)], .9, 1, 'hair', .5, 8)
    for z in (-1, 1): s.group(.3); s.chain(m('hair2'), [hl(15.2, -8.4, z * .6), hl(14.6, -9.0, z * 3.4), hl(12.6, -7.8, z * 6.6)], [.9, 1.0, .3])
    mo = b.g('mouth')
    def face(z, at, U, fg):
        for zz, k in ((-5.6, 1.), (5.2, .82)): x, y = at(-.4, zz); z.oval(x, y, 3.2 * U * k, 3.3 * U, (60, 34, 34), fg); z.oval(x, y, 2.7 * U * k, 2.8 * U, (255, 255, 255), fg); z.oval(x + .6 * U, y + .2 * U, .95 * U, 1.0 * U, (50, 32, 24), fg); s_ = 1 if zz < 0 else -1; z.stroke([at(4.2, zz - 3.2 * s_), at(6.0, zz), at(6.6, zz + 2.6 * s_)], 1.0 * U, (52, 32, 22), fg)
        x, y = at(-11.8 - .8 * mo, .1); z.oval(x, y, 2.6 * U, (.8 + 2.2 * mo) * U, (70, 16, 24), fg)
        if mo > .3: z.stroke([(x - 1.7 * U, y - 1.7 * mo * U), (x + 1.7 * U, y - 1.7 * mo * U)], .9 * U, (250, 246, 236), fg)
        for yy, zz in ((7.6, -8.6), (2.4, -11.4), (8.4, 6.8)): x, y = at(yy, zz); z.oval(x, y, .8 * U, 1.3 * U, (170, 220, 255), fg)
    paint(b, face)
MAN = Y.S('showman', own='carnival', fine=1, curl=.2, face=dict(smooth=1, jw=.96, hl=0, hollow=0, lip=0), hclear=22, head='showhead', outfit=['bluetux'], topmat='coat_', sleeve='coat_', fore='coat_', legmat='trou', handmat='skin', cuffmat='boot', skirt=False, booth=.3, mouthk=None, face_planes=0,
    c=dict(skin=Y.SKIN, hair=('#1c100a', '#38220f', '#5a381c', '#7c5230', '#a0754c'), hair2=('#140b06', '#2a180b', '#462a14', '#644024', '#866038'), coat_=('#08080b', '#121217', '#202028', '#363642', '#5a5a6c'), lapel=('#050507', '#0b0b0f', '#15151b', '#26262f', '#44444f'), bow_=('#050507', '#0c0c10', '#18181f', '#2e2e3a', '#565666'), shirt_=SHIRT, stud='#16141c', trou=('#0a0a0e', '#15151b', '#22222b', '#373743', '#585868'), gold='#d8a43c', top='#202028', pants='#22222b', boot=SHOE, sole='#08080a'))
P0 = K(fn=(-4, 0, -8), ff=(6, 0, 9), hf=(20, 48, 20), hn=(12, 46, -22), lean=4, twist=4, hip=0, px=0, py=-1.6, nod=0, mouth=.4, lag=1, sway=0, hx=0, hyy=0, gf=.05, gn=.05)
def showman(st, anim, i, n):
    from flesh import gait
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a)
    if anim == 'run': F_, N_ = gait(i / n + .5, 20, 12, 14, 34, .46), gait(i / n, 20, 12, 14, 34, .46); return K(P0, ff=(F_[0], F_[1], 9, F_[2]), fn=(N_[0], N_[1], -8, N_[2]), py=-4 - 2.4 * math.cos(2 * a - .4), hip=-10 * cs, twist=14 * cs, lean=16, nod=-10, hf=(18 + 12 * cs, 44 + 5 * cs, 18), hn=(10 - 13 * cs, 42 - 5 * cs, -20), mouth=.8, lag=9, sway=2 * sn, ph=a)
    if anim == 'talk': k = (0, 1, .5, 1, .3, .9, .6, 1)[int(i) % 8]; return K(P0, mouth=.2 + .8 * k, nod=-3 - 5 * k, hf=(24, 52 + 4 * k, 26), hn=(14, 50 + 4 * k, -30), lean=-3 + 2 * k, twist=6 * math.sin(i * 1.6), ph=i)
    if anim == 'held': return K(P0, mouth=1., nod=-14, hf=(14, 66 + 5 * sn, 32), hn=(0, 64 - 5 * sn, -36), lean=-8 + 4 * sn, ff=(10 + 9 * sn, 9 + 4 * cs, 10, -20), fn=(-2 - 9 * sn, 7 - 4 * cs, -9, -24), py=4, twist=8 * cs, ph=i, lag=-2)
POSES = dict(clown=clown, jester=jester, doll=doll, doll2=doll2, showman=showman)
def pose(st, anim, i, n): return POSES[st['id']](st, anim, i, n)
STYLES = dict(clown=CLO, jester=JEST, doll=DOLL, doll2=DOLL2, showman=MAN)
NEW = dict(jackbox=jack, jackbite=jack, dollarm=dollhand); ANCHOR = dict(jackbox=(330, 270), jackbite=(330, 270), dollarm=(115, 130)); BODY = dict(jackbox=[46, 50], jackbite=[46, 50], dollarm=[52, 40])
def style(name, anim, i):
    if name == 'clown' and (anim in ('stand_m', 'walk_m', 'swing', 'death_m') or anim == 'turn' and i >= 4): k = min(1., .45 + .3 * (i - 3)) if anim == 'turn' else 1.; return dict(CLOM, hand=1.1 + .52 * k, clawlen=.4 + 1.9 * k)
    return STYLES[name]
for f in (clownhead, jesterhead, dollhead, showhead): setattr(heads, f.__name__, f)
for f in (clownsuit, motley, knifehand, knifegrip, bluetux, bluetux2, dollleg, hauntglow, gaplegs): setattr(outfits, f.__name__, f)
skins.ARMS.update(motleyarm=motleyarm, dollarm=dollarm)
