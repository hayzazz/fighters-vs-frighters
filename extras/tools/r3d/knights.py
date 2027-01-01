"""v72: the spectral knight and the Betrayed Baron, built on the players' own body (cast.humanoid), so that head, trunk and limbs have the players' proportions. Heads, armour, weapons, and the poses that only they have."""
import math
import numpy as np
from core import *
import styles as Y, skins, heads, outfits
from cast import disc
UP = V(0, 1, 0); LF = V(0, 0, 1); T_ = math.tau
def K(*a, **k):      # a pose: a foot always has its angle with it
    d = dict(*a, **k); d.update({q: (*d[q], 0) for q in ('fn', 'ff') if q in d and len(d[q]) == 3}); return d
lines = lambda cond: np.where(cond, -2, 0)
def band(o, ax, ys, w=.34):
    """dark lines across a plate: where the distance from o along ax is one of ys"""
    return lambda P: np.any([np.abs((P - o) @ ax - y) < w for y in ys], axis=0)
def waves(b, P, r, k, mt='hair', a=1.5, n=11, tip=.35, lagk=.55):
    """a lock of hair through its key points (head space), with a little life of its own"""
    lag, sw = b.g('lag'), b.g('sway'); pts, rs = [], []
    for i in range(n):
        t = i / (n - 1); u = t * (len(P) - 1); j = min(len(P) - 2, int(u)); f = u - j; q = V(*P[j]) * (1 - f) + V(*P[j + 1]) * f; w = t ** .8
        pts.append(b.hl(q[0] + math.sin(t * 7.5 + k) * a * w - lag * lagk * t * t, q[1], q[2] + math.cos(t * 6.5 + k * 1.7) * a * w + sw * .45 * t * t)); rs.append(max(tip, r * (.72 + .42 * math.sin(math.pi * min(1, t * 1.1))) * (1 if t < .62 else 1 - (t - .62) / .38 * .9)))
    b.s.group(.45); b.s.chain(b.m(mt), pts, rs)
def paint(b, f):
    """a painter for the face, in head units: f(z, at, U) with at(y, z, x=0) = a point on the front of the face"""
    fg = b.face_groups
    b.s.hd.append(lambda z: f(z, lambda y, zz, x=13.4: z.fr(b.hl(x - .034 * zz * zz, y, zz)), z.R * b.k, fg))
# ================================================================================================ THE SPECTRAL KNIGHT
def ghoulhead(b):
    """a dead man's face: hollow cheeks, no eyes but two lights far back in the holes, a gaping mouth, wet hair to the shoulders"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b, nose=False); s.group(.6); s.cone(m('skin'), hl(13.6, -1.6, 0), hl(15.0, -4.6, .3), .9, 1.2); b.nose_g = s.g
    s.group(.8); s.ell(m('hair'), hl(-2.4, 3.6, 0), (14.4, 14.0, 14.4), HR); s.ell(m('hair'), hl(17.0, -5.4, 0), (15.8, 17.6, 16.2), HR, op=1)
    for z in (-1, 1):
        for j, (P, r, mt) in enumerate((([(10.6, 13, z * 1), (11.6, 6, z * 9.4), (8.6, -4, z * 13.0), (9.4, -14 - 2 * z, z * 12.0)], 1.5, 'hair2'), ([(7.4, 15.6, z * 1.4), (6.6, 7, z * 12.6), (4.6, -6, z * 14.6), (6.6, -22 + z, z * 14.6)], 2.2, 'hair'), ([(3.6, 16.8, z * 1.6), (2.0, 8, z * 14.0), (.4, -6, z * 15.2), (1.8, -17 - 2 * z, z * 17.0)], 2.1, 'hair2'), ([(-.6, 17, z * 1.8), (-3, 8, z * 14.0), (-4, -7, z * 14.4), (-4.6, -25, z * 14.6)], 2.6, 'hair'), ([(-6, 16, z * 2), (-10, 7, z * 11.0), (-11.6, -7, z * 11.4), (-13.4, -21, z * 12.0)], 2.7, 'hair2'))): waves(b, P, r, j * 1.7 + z, mt, 2.2)
    for z, k in ((0, .4), (4.6, 2.2), (-4.6, 3.9)): waves(b, [(-10, 14, z * .3), (-15.8, 5, z), (-15.6, -8, z), (-17.4, -25 + abs(z), z)], 3.0, k, 'hair2' if not z else 'hair', 2.2)
    for P, k in (([(-2, 16.0, -5), (-9, 14.4, -11), (-15, 6, -14)], .4), ([(-9, 14, 2), (-16, 13, 3), (-21, 7, 4)], 3.), ([(8, 14, -5), (13, 14.6, -9), (15.4, 9, -11.4)], 4.4)): waves(b, P, 1.1, k, 'hair2', .8, 8)
    waves(b, [(11.6, 12.6, -1), (15, 8, -4.6), (14.6, 1, -8.4), (14.2, -8, -9.2)], 1.05, .3, 'hair2', 1.0); waves(b, [(12, 12.6, 1), (15, 7.4, 4.4), (13.8, -3, 8.4)], .95, 2., 'hair2', 1.0)
    mo = max(.6, b.g('mouth')); an = b.g('angry')
    def face(z, at, U, fg):
        ink = (10, 34, 54)
        for zz, k in ((-5.3, 1.), (4.9, .82)):      # sunken sockets, cheeks fallen in under the bone
            x, y = at(-.6, zz); z.oval(x, y, 3.7 * U * k, 3.5 * U, (36, 92, 122), fg, .8, soft=.7 * U); z.poly([(x - 3.0 * U * k, y - .4 * U), (x - 1.2 * U * k, y - 2.7 * U), (x + 1.7 * U * k, y - 2.3 * U), (x + 2.9 * U * k, y + .5 * U), (x + .8 * U * k, y + 2.7 * U), (x - 2.0 * U * k, y + 2.0 * U)], ink, fg); z.oval(x + .3 * U, y + .2 * U, 1.35 * U, 1.35 * U, (90, 236, 255), fg, .9, soft=.5 * U); z.oval(x + .3 * U, y + .2 * U, .7 * U, .7 * U, (240, 255, 255), fg)
            c = [at(-6.2, zz * 1.75), at(-7.6, zz * 1.25), at(-11.4, zz * 1.05)]; z.stroke(c, [.5 * U, 1.5 * U, .5 * U], (44, 106, 136), fg, .85)
        x, y = at(-5.4, 0, 14.6); z.poly([(x - 1.4 * U, y + .9 * U), (x - .2 * U, y - 1.2 * U), (x + 1.1 * U, y + .8 * U)], ink, fg + [b.nose_g])
        x, y = at(-11.0 - .8 * mo, .2); w, h = 2.7 * U, (1.3 + 2.5 * mo) * U; z.oval(x, y, w + .5 * U, h + .5 * U, (44, 106, 136), fg, .9); z.oval(x, y, w, h, ink, fg)
        for q in range(-2, 3): z.poly([(x + (q - .42) * 1.05 * U, y - h * (1 - .1 * q * q)), (x + (q + .42) * 1.05 * U, y - h * (1 - .1 * q * q)), (x + q * 1.05 * U, y - h * (.35 - .06 * q * q))], (222, 250, 252), fg)
        for q in (-1.4, -.3, .8): z.poly([(x + (q - .4) * 1.05 * U, y + h * .92), (x + (q + .4) * 1.05 * U, y + h * .92), (x + q * 1.05 * U, y + h * .42)], (190, 236, 244), fg)
    paint(b, face)
def ghostplate(b):
    """the armour he died in: a dented breastplate, narrow lames, tassets, half a tabard in rags"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; s.group(2.2); o = tl(.8, 15.6, 0); s.ell(m('plate'), o, (8.8, 8.2, 10.6), T); s.cone(m('plate'), tl(8.6, 20.0, 0), tl(9.2, 10.6, 0), 1.5, 1.1); g = s.g; X, U_, Z_ = T[:, 0], T[:, 1], T[:, 2]
    s.tex.append(((g,), lambda P, N: (lambda x, y, z: lines((x > 0) & ((np.abs(z) < .34) | (np.abs(y + 3.6 - .05 * z * z) < .36) | (np.abs(y - 5.8 + .06 * z * z) < .34) | (np.abs(y - 2.4 + .8 * (z - 3.5)) < .36) & (z > 2) & (z < 7))))((P - o) @ X, (P - o) @ U_, (P - o) @ Z_)))
    for k, y in enumerate((8.4, 5.8, 3.4)): s.group(.4); s.ell(m('plate2' if k % 2 else 'plate'), tl(.6, y, 0), (8.2 - k * .2, 1.9, 9.6 - k * .3), T)
    s.group(); s.ell(m('mail'), tl(.4, 1.6, 0), (8.6, 1.5, 9.7), T); s.group(.8); s.cone(m('plate'), tl(-.6, 22.8, -3.6), tl(-.6, 22.8, 3.6), 6.2)
    g0 = s.g + 1
    for z, kn in ((-1, b.knees[0]), (1, b.knees[1])):
        f = V(max(-2, (kn[0] - p[0]) * .45), 0, 0)
        for k in range(3): s.group(.4); s.ell(m('plate' if k % 2 else 'plate2'), p + H @ V(1.6, -3.2 - k * 3.4, z * (6.6 + k * .7)) + f * (.3 + k * .35), (6.9, 2.6, 5.2), H)
    s.shift(set(range(g0, s.g + 1)), -3 * b.k); b.rags('cloth_', H, 1, 8.0, 17, 3, 9); s.group(1.2); s.cone(m('mail'), p + H @ V(-1, 1, 0), p + H @ V(-1.4, -9.5, 0), 7.2, 8.6)
    for sd in (-1, 1): hip, kn, an, F = b.leg[sd]; s.group(.5); fw = V(1, .15, 0); s.ell(m('plate2'), kn + fw * 2.4, (4.6, 4.4, 5.0)); s.group(); s.ell(m('plate'), kn + fw * 5.6, (1.2, 1.7, 1.7)); d = norm(an - kn); s.group(); s.cone(m('plate2'), kn + d * 5.2, kn + d * 6.4, 5.4, 5.2)
def ghostarm(b, sd, a, el):
    skins._pad(b, sd, a, el, 'plate', 'plate2', ((3.6, 5.2), (.6, 5.9), (-2.4, 6.2)), .4); s, m = b.s, b.m; s.group(.6); s.ell(m('plate2'), el, (4.5, 4.3, 4.5)); h = b.arm[sd][2]; d = norm(h - el); s.group(.4); s.cone(m('plate2'), h - d * 5.2, h - d * 2.6, 4.2, 5.0)
GH = ('#1f5f80', '#3c8cac', '#74c2d8', '#aee8f0', '#eaffff'); GH2 = ('#184a66', '#2f7494', '#5caac4', '#92d8e6', '#d4fafc'); GH3 = ('#12384e', '#1f5672', '#347a98', '#5a9fb8', '#8cc8d8'); GSK = ('#3a8098', '#6fb4c6', '#aee0e6', '#d6f6f6', '#ffffff')
SPECTRE = Y.S('spectre', own='knights', face=dict(gaunt=1.7, ch=1.15, br=1.25, jw=.84, jl=1.06, chin=.9, hollow=0, lip=0), hclear=21, head='ghoulhead', outfit=['ghostplate'], topmat='mail', sleeve='mail', fore='plate', legmat='mail', handmat='skin', cuffmat='plate2', skirt=False, booth=.8, waist=.84, arm='ghostarm', weapon='sword', blen=54, mouthk=None, fine=1, curl=.25, trailc=((60, 150, 190), (140, 220, 240), (235, 255, 255)),
    c=dict(skin=GSK, hair=GH3, hair2=('#184c66', '#2a6a88', '#4690ac', '#74b6ca', '#a8dae6'), plate=GH, plate2=GH2, mail=GH3, cloth_=GH2, top=GH3, pants=GH3, boot=GH, sole='#1c5674', gold=GH2, grip='#1f5f80', steel=('#5ab0c8', '#8cd4e4', '#c4f2f8', '#ecffff', '#ffffff'), silver='#aee8f0'))
# ================================================================================================ THE BETRAYED BARON
def baronhead(b):
    """a proud, wasted face: high cheekbones, a jaw with corners, a nose broken once; black hair swept back in heavy waves, a long moustache"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; hc = b.hc; M = m('skin'); mo = b.g('mouth'); jd = 1.5 * mo
    b.F = dict(gaunt=0, hl=0, lip=0, hollow=0)
    s.group(1.9); s.ell(M, hl(-.8, 4.4, 0), (13.8, 12.6, 12.6), HR); s.ell(M, hl(4.2, -3.4, 0), (8.6, 8.8, 9.0), HR)      # skull, middle of the face
    for z in (-1, 1): s.cone(M, hl(-.6, -5.6, z * 9.6), hl(1.4, -11.2 - jd * .6, z * 8.6), 2.7, 2.5); s.cone(M, hl(1.4, -11.2 - jd * .6, z * 8.6), hl(10.4, -15.4 - jd, z * 2.9), 2.5, 2.5)      # the jaw: down from the ear, a corner, forward to the chin
    s.ell(M, hl(6.2, -10.8 - jd * .6, 0), (6.0, 4.6, 6.4), HR); s.ell(M, hl(10.6, -15.0 - jd, 0), (2.5, 2.3, 3.0), HR); b.face_groups.append(s.g)
    s.group(1.1)
    for z in (-1, 1): s.cone(M, hl(4.6, -3.0, z * 11.0), hl(11.6, -5.0, z * 6.4), 1.9, 1.75)      # cheekbones
    s.cone(M, hl(11.9, 2.7, -6.6), hl(12.9, 2.2, 0), 1.5, 1.4); s.cone(M, hl(12.9, 2.2, 0), hl(11.9, 2.7, 6.6), 1.4, 1.5); b.face_groups.append(s.g)      # brow
    s.group(.7); s.chain(M, [hl(12.7, 1.0, .1), hl(14.9, -1.7, .75), hl(15.2, -3.4, -.15), hl(16.5, -5.7, -.55)], [.85, 1.15, 1.0, 1.25]); s.ell(M, hl(15.0, -6.2, -.4), (1.4, .95, 2.0), HR); b.nose_g = s.g      # small, with a bump, and bent
    s.group(); s.cone(M, hl(-2, -10, 0), b.tl(0, 21, 0), 4.9, 5.6)
    for z in (-1, 1): s.group(.4); s.ell(M, hl(-1.4, -2.6, z * 12.4), (2.4, 3.5, 1.5), HR); s.group(.2); s.ell(m('skin2'), hl(-1.0, -2.6, z * 13.7), (1.2, 2.1, .6), HR)
    # hair: a cap with a high hairline, then heavy waves combed back off the brow and down behind the ears
    s.group(.8); s.ell(m('hair'), hl(-3.0, 4.4, 0), (14.0, 12.8, 13.9), HR); s.ell(m('hair'), hl(17.4, -6.6, 0), (16.4, 18.4, 17.0), HR, op=1)
    for j, (z0, h0, r) in enumerate(((-9.6, 7.0, 2.3), (-6.8, 10.8, 2.6), (-3.5, 13.0, 2.7), (.0, 13.7, 2.8), (3.6, 13.0, 2.7), (6.9, 10.8, 2.6), (9.6, 7.0, 2.3))):      # over the crown: each wave stands up at the hairline, then lies back
        z = z0; up = 1.5 - abs(z) * .06; waves(b, [(9.6 - abs(z) * .35, h0 - 1.6, z * .96), (7.4 - abs(z) * .3, h0 + up, z), (-1, h0 + up + .3, z * 1.14), (-10, h0 - 1.0, z * 1.22), (-16.2, h0 * .30 - 2, z * 1.16), (-16.4, -13 + (j % 3) * 2, z * 1.1), (-19.6 + (j % 2) * 2, -22 - (j % 3) * 1.6, z * 1.16)], r, j * 1.3, 'hair' if j % 2 else 'hair2', .7, 16, .5, .5)
    for z in (-1, 1):
        waves(b, [(6.6, 7.4, z * 11.8), (-1, 6.6, z * 14.4), (-7.0, -1.0, z * 14.4), (-8.4, -11, z * 13.0), (-7.0, -20.0, z * 13.6)], 2.6, 1.1 + z, 'hair2', 1.0, 13, .4, .4); waves(b, [(4.6, 3.4, z * 12.4), (-4.4, 2.0, z * 14.2), (-9.4, -7, z * 12.8), (-11.8, -18, z * 12.2), (-9.8, -25.0, z * 11.6)], 2.6, 2.4 + z, 'hair', 1.0, 13, .4, .4)
        s.group(.2); s.tri(m('hair2'), hl(3.6, 1.4, z * 12.2), hl(.4, 1.4, z * 12.8), hl(2.6, -5.4, z * 11.6), .7)      # sideburns
    for z in (-1, 1): waves(b, [(9.4, 9.6, z * 8.6), (4.0, 9.6, z * 12.4), (-5, 6.4, z * 14.4), (-11, 0, z * 13.8)], 2.7, 3 + z, 'hair', .4, 11, .5, .3)      # the temples
    for z in (-1, 1): s.group(.3); s.chain(m('hair'), [hl(14.4, -8.5, z * .5), hl(14.0, -9.2, z * 2.8), hl(12.0, -10.2, z * 5.6), hl(10.4, -9.2, z * 8.6), hl(10.0, -6.6, z * 10.8)], [1.05, 1.2, 1.0, .7, .25])
    gl = b.g('glow', 0)
    def face(z, at, U, fg):
        ng = fg + [b.nose_g]; sh1, sh2 = (126, 124, 146), (92, 90, 116)
        for sd, zz, k in ((-1, -4.9, 1.), (1, 4.6, .84)):
            x, y = at(-1.0, zz, 13.6); z.oval(x, y + .1 * U, 3.5 * U * k, 2.5 * U, sh1, fg, .85, soft=.7 * U)      # tired hollows round the eyes
            if b.g('shut'): z.stroke([(x - 2.7 * U * k, y + .2 * U), (x, y + 1.0 * U), (x + 2.6 * U * k, y + .2 * U)], .9 * U, (22, 18, 32), fg); a, c = at(3.0, zz - 3.0), at(3.0, zz + 3.0); z.stroke([a, c], 1.3 * U, (14, 13, 20), fg); continue
            z.poly([(x - 2.9 * U * k, y + .35 * U), (x - 1.0 * U * k, y - 1.15 * U), (x + 1.5 * U * k, y - 1.05 * U), (x + 2.8 * U * k, y + .25 * U), (x + .4 * U * k, y + 1.25 * U)], (232, 238, 250), fg); ix = x + .35 * U
            z.oval(ix, y, 1.25 * U, 1.3 * U, (40, 92, 168), fg); z.oval(ix, y + .15 * U, .9 * U, .9 * U, (116, 190, 255), fg); z.oval(ix, y, .42 * U, .5 * U, (8, 14, 34), fg); z.oval(ix - .4 * U, y - .45 * U, .32 * U, .32 * U, (255, 255, 255), fg)
            z.stroke([(x - 3.0 * U * k, y + .35 * U), (x - 1.0 * U * k, y - 1.3 * U), (x + 1.5 * U * k, y - 1.2 * U), (x + 2.9 * U * k, y + .3 * U)], [.4 * U, .85 * U, .85 * U, .4 * U], (22, 18, 32), fg); z.stroke([(x - 1.9 * U * k, y + 1.9 * U), (x + .4 * U, y + 2.3 * U), (x + 2.2 * U * k, y + 1.6 * U)], .42 * U, sh2, fg, .8)
            a, c = (at(3.5, zz - 3.2 if sd < 0 else zz + 3.1), at(1.5, zz + 3.0 if sd < 0 else zz - 3.0)); z.stroke([a, ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2 - .9 * U), c], [.7 * U, 1.7 * U, 1.3 * U], (14, 13, 20), fg)
            z.poly([at(-5.6, sd * 10.4, 12.8), at(-7.4, sd * 7.0, 13.0), at(-10.6, sd * 6.2, 12.0), at(-12.2, sd * 7.8, 11.4), at(-9.4, sd * 9.8, 11.4)], sh1, fg, .8, soft=.45 * U)      # the hollow under the cheekbone
            z.stroke([at(-6.6, sd * 2.7, 14.0), at(-8.0, sd * 3.9, 13.6)], .45 * U, sh2, fg, .8)
        z.stroke([at(2.2, -.9, 13.9), at(.6, -.7, 14.2)], .45 * U, sh2, fg, .9)
        x, y = at(-11.6 - .5 * jd, 0, 13.0); z.oval(x, y, 2.5 * U, (.5 + 1.7 * mo) * U, (44, 14, 24), fg)
        if mo > .3: z.stroke([(x - 1.6 * U, y - (.1 + 1.2 * mo) * U), (x + 1.6 * U, y - (.1 + 1.2 * mo) * U)], .7 * U, (232, 230, 236), fg)
        z.stroke([(x - 1.5 * U, y + (1.4 + 1.7 * mo) * U), (x + 1.4 * U, y + (1.4 + 1.7 * mo) * U)], .5 * U, sh1, fg, .8)
        x, y = at(-15.2 - jd, 0, 13.4); z.stroke([(x, y - .5 * U), (x + .1 * U, y + .9 * U)], .4 * U, sh2, fg, .7)
    paint(b, face)
def baronplate(b):
    """plate armour with a line round every single plate, gold along the edges that show"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; X, U_, Z_ = T[:, 0], T[:, 1], T[:, 2]; bk = b.st.get('bulk', 1)
    s.group(1.6); o = tl(1.0, 15.4, 0); s.ell(m('plate'), o, (9.4, 8.8, 12.4), T); s.cone(m('plate'), tl(9.2, 20.4, 0), tl(10.2, 10.4, 0), 1.5, 1.2); g = s.g
    def chest(P, N):
        q = P - o; x, y, z = q @ X, q @ U_, q @ Z_; fr = x > -.5; top = 6.2 - .045 * z * z; gold = fr & (np.abs(y - top) < .62); low = -4.6 + .035 * z * z; g2 = fr & (np.abs(y - low) < .55); r = np.hypot(y - 1.2, (np.abs(z) - 5.2)); return np.where(gold | g2, m('gold'), np.where(fr & (np.abs(z) < .30) | (np.abs(y - top + 1.05) < .28) & fr | (np.abs(y - low - .95) < .28) & fr | (np.abs(y - low + .95) < .28) & fr | (np.abs(x + .8) < .34) | fr & (np.abs(np.abs(z) - 9.4) < .3) & (y < top) & (y > low), -2, 0))
    s.tex.append(((g,), chest))
    for k, y in enumerate((8.0, 5.3, 2.7)):      # the belly: three lames, each over the next
        s.group(.35); c = tl(.6, y, 0); s.ell(m('plate' if k != 1 else 'plate2'), c, (8.9 - k * .1, 2.1, 10.8 - k * .1), T); s.tex.append(((s.g,), lambda P, N, c=c: lines((np.abs((P - c) @ U_ + 1.0) < .30) | (np.abs((P - c) @ Z_) < .28) & ((P - c) @ X > 0))))
    s.group(.3); s.ell(m('belt_'), tl(.4, .7, 0), (9.4, 1.6, 10.8), T); s.group(.2); s.box(m('gold'), tl(9.6, .7, 0), (1.0, 2.1, 2.3), T, .6); s.group(.2); s.ell(m('gem_'), tl(10.8, .7, 0), (.7, 1.0, 1.1), T)
    s.group(.9); s.cone(m('plate2'), tl(-.6, 23.2, -4.2), tl(-.6, 23.2, 4.2), 6.4); gg = s.g; s.group(.2); s.chain(m('gold'), [tl(3.4, 25.6, -7.4), tl(6.6, 23.8, -3.6), tl(7.4, 23.0, 0), tl(6.6, 23.8, 3.6), tl(3.4, 25.6, 7.4)], [.9] * 5)
    e = tl(11.4, 16.8, 0); s.group(.3); s.ell(m('gold'), e, (1.0, 2.7, 2.5), T); s.group(.2); s.ell(m('gem_'), e + X * .7, (.9, 1.6, 1.4), T)
    g0 = s.g + 1
    for z, kn in ((-1, b.knees[0]), (1, b.knees[1])):      # tassets: three plates over each thigh
        f = V(max(-2, (kn[0] - p[0]) * .5), 0, 0)
        for k in range(3): s.group(.35); c = p + H @ V(1.8, -3.0 - k * 3.5, z * (7.2 + k * .8)) + f * (.3 + k * .35); s.ell(m('plate' if k != 1 else 'plate2'), c, (7.4, 2.7, 5.8), H); s.tex.append(((s.g,), lambda P, N, c=c: lines(np.abs((P - c)[:, 1] + 1.25) < .30)))
        s.group(.2); s.ell(m('gold'), p + H @ V(1.8, -12.4, z * 8.9) + f * 1.1, (6.8, .8, 5.3), H)
    s.shift(set(range(g0, s.g + 1)), -3 * b.k); s.group(1.2); s.cone(m('mail'), p + H @ V(-1, 1, 0), p + H @ V(-1.4, -9.5, 0), 8.4, 10.0)
    for sd in (-1, 1):      # legs: a line down the shin, a knee with wings, a foot of narrow plates
        hip, kn, an, F = b.leg[sd]; d = norm(an - kn); u = norm(kn - hip); fw = norm(V(1, .1, 0) - d * d[0]); sw_ = np.cross(d, fw); lg = b.leg_g[sd]
        s.tex.append((set(range(lg, lg + 1)), lambda P, N, kn=kn, u=u, hip=hip: lines((np.abs((P - kn) @ u + 5.2) < .32) | (np.abs((P - kn) @ u + 8.0) < .32)))); s.group(.5); s.cone(m('plate'), kn + d * 4.6, an - d * 1.0, 6.0, 4.7); g = s.g; s.tex.append(((g,), lambda P, N, kn=kn, d=d, sw_=sw_, fw=fw: lines((np.abs((P - kn) @ sw_) < .30) & ((P - kn) @ fw > 0) | (np.abs((P - kn) @ d - 11.6) < .32))))
        s.group(.2); s.ring(m('gold'), kn + d * 4.6, d, 6.2, .8); s.group(.2); s.ring(m('gold'), an - d * .8, d, 5.0, .8)
        s.group(.4); s.ell(m('plate2'), kn + fw * 2.4, (5.0, 4.9, 5.6)); s.group(.3); s.ell(m('plate'), kn + fw * 5.0, (2.4, 3.0, 3.0)); s.group(.2); s.ell(m('gold'), kn + fw * 7.0, (.9, 1.2, 1.2)); s.group(.3); s.ell(m('plate'), kn + sw_ * sd * 5.4 * (1 if sw_[2] > 0 else -1), (3.2, 3.6, .9))
        o_ = an + F @ V(5.6, -2.9, 0); s.group(.6); s.ell(m('plate'), an + F @ V(-.6, -1.8, 0), (5.6, 4.5, 5.0), F); s.ell(m('plate'), o_, (7.7, 3.8, 5.1), F); s.cone(m('plate'), an + F @ V(9, -3.4, 0), an + F @ V(14.6, -4.2, 0), 2.7, .9); s.tex.append(((s.g,), lambda P, N, an=an, F=F: (lambda x: lines(np.any([np.abs(x - v) < .32 for v in (2.6, 5.4, 8.2, 11.0)], axis=0)))((P - an) @ F[:, 0] + .10 * np.abs((P - an) @ F[:, 1] + 3))))
def baronarm(b, sd, a, el):
    """a shoulder of four overlapping plates with gold rims, an elbow with a wing, a forearm in two halves, a flared cuff"""
    s, m = b.s, b.m; h = b.arm[sd][2]; u, d = norm(el - a), norm(h - el); s.group(.4); s.cone(m('plate2'), a + u * 6.0, el - u * 1.6, 5.8, 5.2); s.tex.append(((s.g,), lambda P, N: lines(np.abs((P - a) @ u - 9.0) < .32)))
    n = norm(norm(b.T @ V(.04, .78, sd * .62)) - u * .22); F = frame_from(n, u); G = []
    for k, (q, r) in enumerate(((6.0, 5.9), (3.4, 6.9), (.6, 7.7), (-2.4, 8.0))): s.group(.4); o = a + n * (2.2 + k * .9) + u * q; s.ell(m('plate' if k != 1 else 'plate2'), o, (5.0, 3.5, r), F); s.tex.append(((s.g,), lambda P, N, o=o: lines(np.abs((P - o) @ u - 1.9) < .30))); k == 0 and (s.group(.2), s.ell(m('gold'), o + u * 3.1 + n * .2, (4.7, 1.15, r * 1.02), F))      # (one gold rim, on the lowest plate: on all four they came out as crumbs)
    w = norm(np.cross(u, d) + V(0, 0, sd * .4)); s.group(.4); s.ell(m('plate'), el, (5.0, 4.8, 5.0)); s.group(.2); s.ell(m('plate2'), el + w * 3.6, (3.6, 3.6, 1.1), frame_from(u, np.cross(w, u))); s.group(.2); s.ell(m('gold'), el + w * 4.6, (1.2, 1.2, .8), frame_from(u, np.cross(w, u)))
    s.group(.4); s.cone(m('plate'), el + d * 3.4, h - d * 2.2, 5.6, 4.5); e1 = norm(np.cross(d, UP) + 1e-6); s.tex.append(((s.g,), lambda P, N: lines((np.abs((P - el) @ np.cross(d, e1)) < .30) | (np.abs((P - el) @ d - 5.6) < .30)))); s.group(.4); s.cone(m('plate2'), h - d * 4.4, h - d * .4, 4.6, 6.2); s.group(.2); s.ring(m('gold'), h - d * .4, d, 6.3, .85)
def baroncape(b):
    b.sheet('cape', b.tl, b.T, 21.5, 14.5, 8.8, 50, 12.5, 1.6); s, m, tl = b.s, b.m, b.tl
    for z in (-1, 1): s.group(.3); s.ell(m('gold'), tl(3.0, 23.4, z * 10.4), (1.7, 1.9, 1.9), b.T)
def shieldhand(b, c, d):
    """the shield on his far arm; when he has thrown it there is only the empty hand"""
    if b.p.get('noshield') or b.p.get('rot'): return
    import castle; n = norm(V(*b.p.get('shn', (.90, .06, -.42)))); castle.shield(b.s, b.m, c + n * 3.0 + V(0, .5, 0), n, UP, 15.4)
def swordhand(b, c, d):
    """the sword stands square to the forearm: the direction asked for loses whatever runs along the arm"""
    if b.p.get('nosword') or b.p.get('rot'): return
    import castle; v = b.swordv; e = norm(np.cross(v, LF) + V(0, 0, .3)); A = castle.sword(b.s, b.m, c, v, e, 52, 1.06, 'blaze' if b.p.get('gold') else 'steel'); b.seg = A
    if b.p.get('gold'): k = b.k; q = A[0] + (A[1] - A[0]) * .5; b.s.under.append(disc([(20 * k, (255, 190, 40, 36)), (13 * k, (255, 206, 70, 54))], q)); b.s.over.append(disc([(4 * k, (255, 250, 214, 90))], A[1]))
def swordgrip(b, d2):
    v = V(*b.p.get('nd', (.6, .8, 0))); v = norm(v - d2 * (v @ d2) * b.p.get('sq', 1.)); lo = -max(0., b.p['hn'][1] - 14) / 62      # (the point never goes through the floor)
    if v[1] < lo and b.st['id'] == 'baron': f = norm(V(max(.5, v[0]), 0, v[2] * .6)); v = V(0, lo, 0) + f * (1 - lo * lo) ** .5
    b.swordv = norm(v); return b.swordv
PALE = ('#5c5a70', '#8e8ca0', '#c0bdca', '#e4e1e8', '#ffffff'); PL = ('#343a48', '#667082', '#a2acba', '#d4dbe4', '#ffffff'); PL2 = ('#2a303c', '#525c6c', '#8590a0', '#b6bfcb', '#eaf0f6'); GOLDT = ('#5c3c10', '#94681c', '#d0a038', '#f0ce68', '#fff0b4')
BARON = Y.S('baron', own='knights', k=1.5, fine=1, curl=.3, bulk=1.22, sw=13.4, ar=5.0, lr=6.4, hand=1.10, leg=1.10, hclear=22, head='baronhead', outfit=['baronplate', 'baroncape'], topmat='mail', sleeve='mail', fore='plate2', legmat='plate2', handmat='plate', cuffmat='plate', skirt=False, booth=.5, arm='baronarm', farfn='shieldhand', nearfn='swordhand', neargrip='swordgrip', mouthk=None, face_planes=0, trailc=((90, 100, 130), (170, 184, 210), (246, 250, 255)),
    c=dict(skin=PALE, skin2=('#4c4a60', '#767488', '#a09db0', '#c0bdca', '#e0dde6'), hair=('#050509', '#0e0e17', '#1d1e2b', '#343750', '#5a6082'), hair2=('#040407', '#0a0a11', '#151621', '#282a3e', '#474c68'), plate=PL, plate2=PL2, mail=('#14161c', '#262a34', '#3a404c', '#565e6c', '#7e8896'), top='#3a404c', gold=GOLDT, belt_=('#1a0f0a', '#321e13', '#52341f', '#74502f', '#9a7448'), gem_=('#0c1c50', '#16348c', '#2c5cd4', '#6c9cff', '#d8e8ff'), cape=('#0a0e1c', '#141c38', '#223058', '#36487c', '#5a6ea4'), boot=PL, sole='#20242c', pants=PL2, grip_=('#1c100a', '#341f14', '#523422', '#735036', '#987454'), steel=('#48505e', '#7c8796', '#b8c2ce', '#e4eaf0', '#ffffff'), blaze=('#b06808', '#f0a81c', '#ffd850', '#fff2a4', '#ffffff')))
# ================================================================================================ THE POSSESSED ARMOUR
def ironhelm(b):
    """a great helm nobody is in: a ridge, a visor with a real slit, breathing holes, a moth-eaten plume. It floats a little above the collar"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; hc = b.hc; lag, sw = b.g('lag'), b.g('sway'); eye = b.g('eye', 1.)
    s.group(.6); s.cone(m('spirit'), hl(-1.5, -9, 0), b.tl(0, 21, 0), 5.0, 6.0); s.group(1.8); s.ell(m('plate'), hl(-.8, 2.8, 0), (14.2, 14.4, 13.8), HR); s.cone(m('plate'), hl(-.4, 0, 0), hl(.4, -10.4, 0), 13.0, 11.0); hg = s.g
    s.group(.6); s.ell(m('plate2'), hl(3.0, -5.6, 0), (12.6, 8.6, 12.6), HR); s.cone(m('plate2'), hl(13.0, -3.4, 0), hl(9.2, -13.2, 0), 3.0, 2.2); vg = s.g; b.face_groups += [hg, vg]
    s.tex.append(((vg,), lambda P, N: (lambda q: np.where((np.hypot(np.mod(q[:, 1] + 20, 3.0) - 1.5, np.mod(np.abs(q[:, 2]) + .2, 3.0) - 1.5) < .72) & (np.abs(q[:, 2]) > 2.6) & (np.abs(q[:, 2]) < 8.4) & (q[:, 1] < -6.0) & (q[:, 0] > 3), m('dark_'), 0))((P - hc) @ HR)))
    s.group(.3); s.chain(m('gold'), [hl(12.6, 7.4, 0), hl(9.0, 13.2, 0), hl(0, 17.2, 0), hl(-9, 13.8, 0), hl(-14.4, 5, 0)], [1.0, 1.5, 1.7, 1.6, 1.0]); s.group(.2); s.ring(m('gold'), hl(.4, -12.0, 0), HR @ V(-.05, 1, 0), 11.6, 1.1); [(s.group(.2), s.ell(m('gold'), hl(1.6, .6, z * 13.4), (2.6, 2.6, 1.2), HR)) for z in (-1, 1)]
    if not b.p.get('rot'):
        for j, z in enumerate((-2.4, 0, 2.4, -1, 1.4)): waves(b, [(1 - j, 16.6, z * .4), (-4 - 1.5 * j, 25 - j * 1.2, z), (-13 - j, 25 - 2.4 * j, z * 1.6), (-20 - j, 14 - 3.4 * j, z * 2.0)], 2.3, j * 1.3, 'plume', .9, 10, .3, .7)
    def face(z, at, U, fg):
        L = [at(3.2, zz, 15.0) for zz in np.linspace(-10.6, 9.6, 9)]; R = [at(-.9, zz, 15.0) for zz in np.linspace(9.6, -10.6, 9)]; z.poly([(x, y - .8 * U * (1 - abs(k - 4) / 4)) for k, (x, y) in enumerate(L)] + R, (4, 8, 18), fg); z.stroke([at(1.0, 0, 16.2), at(-4, 0, 16.4)], 1.0 * U, (22, 26, 36), fg)
    paint(b, face)
    if eye > .1:
        from monsters import lights
        s.surf_ = 0; lights(s, hc, [hl(14.4, .9, z * 5.0) for z in (-1, 1)], 2.9, ((60, 160, 255), (150, 214, 255), (240, 252, 255)), k=min(1.5, eye), slit=1.5)
def hauntplate(b):
    """the same suit as the Baron's guard once wore; it does not quite hang together, and what fills the gaps is blue"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; X, U_, Z_ = T[:, 0], T[:, 1], T[:, 2]; s.group(1.6); o = tl(1.0, 15.8, 0); s.ell(m('plate'), o, (9.6, 7.8, 12.6), T); s.cone(m('plate'), tl(9.2, 20.4, 0), tl(10.0, 11.6, 0), 1.5, 1.2); g = s.g
    def chest(P, N): q = P - o; x, y, z = q @ X, q @ U_, q @ Z_; fr = x > -.5; top = 5.4 - .045 * z * z; return np.where(fr & (np.abs(y - top) < .62), m('gold'), np.where(fr & ((np.abs(z) < .32) | (np.abs(y - top + 1.1) < .30) | (np.abs(y + 3.4 - .03 * z * z) < .32) | (np.abs(y - 1.5 + .7 * (z + 5)) < .34) & (z < -2.6) & (z > -8)) | (np.abs(x + .8) < .34), -2, 0))
    s.tex.append(((g,), chest))
    for k, y in enumerate((6.0, 2.4)): s.group(.35); c = tl(.6, y, 0); s.ell(m('plate2' if k else 'plate'), c, (9.0, 1.8, 10.8), T); s.tex.append(((s.g,), lambda P, N, c=c: lines((np.abs((P - c) @ Z_) < .3) & ((P - c) @ X > 0))))
    s.group(.3); s.ell(m('gold'), tl(.4, .0, 0), (9.4, 1.3, 10.8), T); s.group(.8); s.cone(m('plate2'), tl(-.6, 23.6, -4.0), tl(-.6, 23.6, 4.0), 6.6); s.group(.2); s.chain(m('gold'), [tl(3.4, 26.2, -7.4), tl(6.8, 24.4, -3.6), tl(7.6, 23.6, 0), tl(6.8, 24.4, 3.6), tl(3.4, 26.2, 7.4)], [.9] * 5)
    g0 = s.g + 1
    for z, kn in ((-1, b.knees[0]), (1, b.knees[1])):
        f = V(max(-2, (kn[0] - p[0]) * .5), 0, 0)
        for k in range(2): s.group(.35); c = p + H @ V(1.8, -3.6 - k * 4.8, z * (7.2 + k * 1.2)) + f * (.3 + k * .45); s.ell(m('plate2' if k else 'plate'), c, (7.4, 2.9, 5.8), H); s.group(.15); s.ell(m('gold'), c - UP * 1.9, (6.9, .7, 5.4), H)
    s.shift(set(range(g0, s.g + 1)), -3 * b.k)
    for sd in (-1, 1):
        hip, kn, an, F = b.leg[sd]; d = norm(an - kn); u = norm(kn - hip); fw = norm(V(1, .1, 0) - d * d[0]); sw_ = np.cross(d, fw); s.group(.5); s.cone(m('plate'), hip + u * 5.0, kn - u * 4.6, 7.0, 6.0); s.group(.5); s.cone(m('plate'), kn + d * 5.4, an - d * 2.4, 6.2, 4.9); g = s.g; s.tex.append(((g,), lambda P, N, kn=kn, d=d, sw_=sw_, fw=fw: lines((np.abs((P - kn) @ sw_) < .30) & ((P - kn) @ fw > 0) | (np.abs((P - kn) @ d - 10.4) < .32)))); s.group(.2); s.ring(m('gold'), kn + d * 5.4, d, 6.4, .8)
        s.group(.4); s.ell(m('plate2'), kn + fw * 2.2, (4.8, 3.9, 5.4)); s.group(.3); s.ell(m('plate'), kn + fw * 5.0, (2.2, 2.6, 2.8)); s.group(.2); s.ell(m('gold'), kn + fw * 6.9, (.9, 1.1, 1.1)); s.group(.6); s.ell(m('plate'), an + F @ V(-.6, -2.4, 0), (5.6, 3.9, 5.0), F); s.ell(m('plate'), an + F @ V(5.6, -2.9, 0), (7.7, 3.8, 5.1), F); s.cone(m('plate'), an + F @ V(9, -3.4, 0), an + F @ V(14.6, -4.2, 0), 2.7, .9); s.tex.append(((s.g,), lambda P, N, an=an, F=F: lines(np.any([np.abs((P - an) @ F[:, 0] - v) < .32 for v in (2.6, 5.6, 8.6, 11.2)], axis=0))))
def hauntarm(b, sd, a, el):
    s, m = b.s, b.m; h = b.arm[sd][2]; u, d = norm(el - a), norm(h - el); n = norm(norm(b.T @ V(.04, .78, sd * .62)) - u * .22); F = frame_from(n, u)
    for k, (q, r) in enumerate(((3.6, 6.8), (.6, 7.8), (-2.4, 8.2))): s.group(.4); o = a + n * (2.8 + k * 1.0) + u * q; s.ell(m('plate' if k != 1 else 'plate2'), o, (5.0, 3.6, r), F); s.group(.15); s.ell(m('gold'), o + u * 2.9 - n * .5, (4.1, .75, r * .97), F)
    s.group(.4); s.cone(m('plate2'), a + u * 8.4, el - u * 3.2, 5.6, 5.2); s.group(.4); s.ell(m('plate'), el, (4.6, 4.4, 4.6)); s.group(.4); s.cone(m('plate'), el + d * 4.8, h - d * 3.2, 5.6, 4.7); e1 = norm(np.cross(d, UP) + 1e-6); s.tex.append(((s.g,), lambda P, N: lines(np.abs((P - el) @ np.cross(d, e1)) < .30))); s.group(.2); s.ring(m('gold'), h - d * 3.2, d, 5.0, .85)
def hauntaxe(b, c, v):
    import castle; e = norm(np.cross(v, LF) + V(0, 0, .15)); A = castle.axe2(b.s, b.m, c + v * b.p.get('g2', b.st.get('g2', -17)), v, e, 56, 22); b.seg = (c + v * 14, A[1])
SPI = ('#1c5cc0', '#3a8cf4', '#72b8ff', '#b4e0ff', '#ffffff'); IR = ('#1c202a', '#383f4e', '#626b7c', '#9099a8', '#c8d0da'); IR2 = ('#161a22', '#2a303c', '#4a5262', '#707a8a', '#a4aebc')
ARMOUR = Y.S('armour', own='knights', k=1.2, fine=1, curl=.5, bulk=1.2, sw=13.6, ar=4.6, lr=5.6, hand=1.14, hclear=20, head='ironhelm', outfit=['hauntplate'], topmat='spirit', sleeve='spirit', fore='spirit', legmat='spirit', handmat='plate2', cuffmat='plate2', skirt=False, booth=.12, arm='hauntarm', weapon='hauntaxe', g2=-17, mouthk=None, face_planes=0, trailc=((60, 90, 150), (140, 170, 214), (236, 244, 255)),
    c=dict(skin=IR, spirit=SPI, plate=IR, plate2=IR2, gold=('#4a3412', '#765420', '#a8823c', '#d0ac60', '#f0d8a0'), dark_=('#040810',) * 5, plume=('#2c0c12', '#52161e', '#80242c', '#ac4444', '#d88474'), top=SPI, pants=SPI, boot=IR2, sole='#10131a', steel=('#48505e', '#7c8796', '#b8c2ce', '#e4eaf0', '#ffffff'), wood_=('#1c100a', '#341f14', '#523422', '#735036', '#987454')))
A0 = K(fn=(-9, 0, -11), ff=(9, 0, 11), hf=(27, 42, 9), sd=(.50, .84, .22), two=1, lean=5, twist=2, hip=0, px=0, py=-1.6, nod=-2, lag=1, sway=0, eye=1., g2=-17, hyy=1.5, noclear=1, nochest=1)
ASW = [A0, K(A0, hf=(12, 47, -4), sd=(-.28, .84, -.52), lean=-3, twist=18, hip=6, px=-2), K(A0, hf=(2, 53, -6), sd=(-.64, .74, -.20), lean=-13, twist=34, hip=12, px=-5, nod=5, eye=1.5, fn=(-13, 0, -11), ff=(9, 3, 11, 8), lag=-3), K(A0, hf=(37, 36, 5), sd=(.93, -.32, .16), lean=33, twist=-16, hip=-8, px=9, py=-8, nod=-16, eye=1.5, fn=(-18, 0, -11, -24), ff=(20, 0, 11), lag=10), K(A0, hf=(34, 26, 4), sd=(.82, -.56, .10), lean=38, twist=-20, hip=-10, px=10, py=-10, nod=-18, eye=1.2, fn=(-18, 0, -11, -26), ff=(20, 0, 11), lag=6)]
def haunted(st, anim, i, n):
    from monsters import keys
    from flesh import gait
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); p = dict(A0)
    if anim == 'stand': p.update(py=-1.8 + 1.1 * sn, hyy=1.8 + 1.2 * math.sin(a - 1), hf=(27, 42 + 1.4 * math.sin(a - .5), 9), lag=1 + sn, ph=a)
    elif anim == 'walk': F_, N_ = gait(i / n + .5, 11.5, 6), gait(i / n, 11.5, 6); p.update(ff=(F_[0], F_[1], 11, F_[2]), fn=(N_[0], N_[1], -11, N_[2]), py=-3 - 1.6 * math.cos(2 * a - .4), hip=-9 * cs, twist=2 + 6 * cs, lean=8, hf=(26 + 1.5 * cs, 42 + 1.4 * math.sin(2 * a), 9), hyy=1.6 + 1.1 * math.sin(2 * a - 1), lag=6 + 2 * math.sin(2 * a), sway=2 * sn, ph=a)
    elif anim == 'swing': p = keys(A0, ASW + [K(A0, lag=3)], (0, 2.6, 5, 6, 7.2, 10), i, ('two', 'noclear', 'nochest')); p['ph'] = i * .5; p['trail'] = int(5.4 < i < 7.6)
    elif anim == 'hurt': h = hk(i); p.update(lean=5 - 22 * h, twist=2 - 14 * h, px=-5 * h, py=-1.6 - 3 * h, nod=-2 + 16 * h, hyy=1.5 + 3.5 * h, hf=(27 - 5 * h, 42 + 8 * h, 9 + 2 * h), sd=(.50 - .30 * h, .84 + .1 * h, .22), fn=(-9 - 5 * h, 0, -12), ff=(9 + 2 * h, 0, 12), lag=1 - 5 * h, eye=1 - .4 * h, ph=i)
    elif anim == 'drained': p.update(lean=-14 + 3 * sn, nod=14, py=2, hf=(16, 34, 18), hn=(4, 30, -22), two=0, weapon=None, ff=(6, 4, 9, -20), fn=(-3, 3, -9, -20), eye=.6, hyy=3 + sn, ph=a)
    elif anim == 'death':      # the light goes out of it: it stands a moment, empty, folds, and the helmet rolls away
        import moves
        if i < 3: u = i / 3; p.update(lean=5 - 14 * u, nod=-2 + 10 * u, eye=1.6 - 1.4 * u, hyy=1.5 + 3 * math.sin(math.pi * u), py=-1.6 - 3 * u, ph=0)
        else: p = moves.death(dict(st, weapon=None, own=None), 1.4 + (i - 3) * 5.6 / 8); u = ss_((i - 6) / 4); p.update(eye=max(0, .3 - (i - 3) * .15), weapon=None, two=0, hyy=9 * u, hx=-6 * u, nod=p.get('nod', 0) + 34 * u)
        p['out'] = min(1., i / 6)
    p.update(gf=.9, gn=.9, angry=1) if anim not in ('death', 'drained') else None; return p
ss_ = lambda x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., x)))
STYLES = dict(spectre=SPECTRE, baron=BARON, armour=ARMOUR)

# ------------------------------------------------------------------------------------------------ poses
B0 = K(fn=(-8, 0, -11), ff=(9, 0, 11), hf=(26, 40, 17), hn=(1, 29, -27), nd=(1, .10, 0), sq=1., shn=(.90, .06, -.42), lean=2, twist=10, hip=4, px=0, py=-1.4, nod=-1, mouth=0, lag=1, sway=0, hx=0, hyy=0, gf=1., gn=1., gold=0, noshield=0, lift=0)
BSW = [B0, K(B0, hn=(-7, 60, -28), nd=(-.5, .85, 0), lean=-5, twist=24, hip=8, px=-2, nod=3, mouth=.1, hf=(27, 42, 15), fn=(-11, 0, -11), ff=(8, 0, 11), lag=-1), K(B0, hn=(-13, 73, -26), nd=(-.85, .5, 0), lean=-11, twist=32, hip=12, px=-4, py=-1, nod=6, mouth=.4, hf=(29, 45, 14), fn=(-12, 0, -11), ff=(10, 3, 11, 8), lag=-3),
       K(B0, hn=(38, 40, -13), nd=(.90, -.34, 0), sq=.35, lean=23, twist=-22, hip=-8, px=9, py=-7, nod=-10, mouth=.9, hf=(4, 38, 24), shn=(.86, .06, -.46), fn=(-17, 0, -11, -22), ff=(20, 0, 11), lag=10, lift=4), K(B0, hn=(28, 20, -9), nd=(.45, -.9, .1), sq=.5, lean=27, twist=-28, hip=-10, px=10, py=-8, nod=-12, mouth=.6, hf=(3, 36, 25), shn=(.86, .06, -.46), fn=(-17, 0, -11, -24), ff=(20, 0, 11), lag=6, lift=2), K(B0, hn=(12, 28, -23), nd=(.8, -.2, 0), lean=9, twist=-2, px=3, py=-3, nod=-4)]
BGO = [B0, K(B0, hn=(-5, 58, -27), nd=(-.32, .95, 0), lean=-3, twist=14, nod=5, gold=1, mouth=.2), *[K(q, gold=1) for q in BSW[2:5]], K(BSW[5], gold=0)]
# the throw: he points at his man with the sword, heaves the shield up behind his head, coils back on one leg, then steps into it and hurls it over the top, all the way through
BTO = [B0, K(B0, hf=(20, 55, 20), shn=(.80, .06, -.60), twist=-8, lean=-1, nod=4, py=-3, px=-1, hn=(9, 31, -27), nd=(.97, -.05, 0), fn=(-11, 0, -11), ff=(9, 0, 11), lag=1, mouth=.15),
       K(B0, hf=(-14, 88, 20), shn=(.62, .10, -.78), twist=-30, hip=-12, lean=-13, nod=13, py=-5, px=-8, hn=(16, 31, -26), nd=(.96, -.25, 0), fn=(-15, 0, -11), ff=(15, 15, 11, 18), lag=-3, mouth=.5),
       K(B0, hf=(18, 84, 17), shn=(.74, .20, -.64), twist=2, hip=4, lean=8, nod=10, py=-6, px=2, hn=(-15, 38, -26), nd=(-.7, .7, 0), fn=(-18, 0, -11, -16), ff=(22, 1, 11, 6), lag=6, mouth=.9),
       K(B0, hf=(43, 48, 14), noshield=1, gf=.05, twist=34, hip=18, lean=25, px=10, py=-9, nod=11, mouth=1., hn=(-21, 40, -26), nd=(-.8, .6, 0), ff=(25, 0, 11), fn=(-20, 0, -11, -28), lag=16, lift=4),
       K(B0, hf=(33, 25, 14), noshield=1, gf=.2, twist=42, hip=20, lean=31, px=12, py=-11, nod=14, mouth=.8, hn=(-20, 35, -27), nd=(-.88, .45, 0), ff=(25, 0, 11), fn=(-19, 0, -11, -28), lag=10, lift=2),
       K(B0, hf=(27, 38, 20), noshield=1, gf=.4, twist=20, hip=9, lean=11, px=5, py=-4, nod=4, mouth=.2, hn=(-5, 31, -27), nd=(.55, .8, 0), ff=(17, 0, 11), fn=(-12, 0, -11, -8), lag=3)]
STEP = ('gold', 'noshield', 'noclear')
def pose(st, anim, i, n):
    from monsters import keys
    from flesh import gait
    if st['id'] == 'spectre':
        import moves
        if anim == 'swing': p = moves.get(dict(st, id='john', own=None), 'melee', i * 6 / 5 if n == 6 else i, 7); p = dict(p); p.pop('weapon', None); p.update(mouth=1.0 if 1 < i < 5 else .5, noclear=1); return p
        return None
    if st['id'] == 'armour': return haunted(st, anim, i, n)
    gone = anim.endswith('_n'); A = anim[:-2] if gone else anim; a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); p = dict(B0)
    if A == 'death': return death(st, i)
    if A in ('stand', 'talk'):
        add = lambda v, *d: tuple(x + y for x, y in zip(v, d)); p.update(py=-1.6 + .8 * sn, hn=add(B0['hn'], .5 * sn, 1.1 * sn, 0), hf=add(B0['hf'], 0, 1.1 * math.sin(a - .5), 0), hyy=.4 * math.sin(a - .6), sway=1.2 * math.sin(a - 1), lag=1 + .8 * math.sin(a - 1), ph=.6 * sn)
        if A == 'talk': k = (0, .7, 1, .3, .85, .5, 1, .35)[int(i) % 8]; p.update(mouth=.15 + .85 * k, nod=-3 * k, lean=3 + 2 * k, hn=(3 + 2 * k, 30 + 1.5 * k, -27), hf=(28 + 3 * k, 41 + 3 * k, 18), nd=(1, .1, 0))
    elif A in ('walk', 'charge'):
        run = A == 'charge'; L_, up = (21, 12) if run else (14, 6.5); arg = (14, 34, .46) if run else (); F_, N_ = gait(i / n + .5, L_, up, *arg), gait(i / n, L_, up, *arg); p.update(ff=(F_[0], F_[1], 11, F_[2]), fn=(N_[0], N_[1], -11, N_[2]), py=(-5 if run else -3) - (2.4 if run else 1.5) * math.cos(2 * a - .4), hip=-10 * cs, sway=2 * sn, ph=a, lag=(15 if run else 6) + 2 * math.sin(2 * a))
        if run:      # head down, brows first, the shield shoulder in front and the sword drawn back for the blow. Everything goes a little up and down with his steps
            b2 = math.cos(2 * a - .4); p.update(lean=27 + 1.5 * b2, twist=(26 if not gone else 14) + 5 * cs, hip=-9 * cs, px=5, nod=17 - 2 * b2, hx=2.5, hyy=-1.5, mouth=.75 + .2 * b2, hf=(33 - 1.5 * cs, 37 - 1.2 * b2, 6) if not gone else (22 + 12 * cs, 36 + 5 * abs(cs), 18), shn=(.93, .10, -.36), hn=(-19 - 3 * cs, 36 - 1.5 * b2, -25), nd=(-.86, .50 + .05 * b2, 0), gf=1. if not gone else 1.)
        else: p.update(lean=6, twist=10 + 7 * cs, hn=(0 - 7 * cs, 30 + 1.5 * abs(cs), -27), hf=(26 + 2 * cs, 40 + 1.2 * math.sin(2 * a), 17), nd=(1, .12 + .1 * cs, 0), nod=-4)
    elif A in ('swing', 'gold'): p = keys(B0, BSW if A == 'swing' else BGO, (0, 2.6, 5, 6, 7.2, 10), i, STEP); p['trail'] = int(5.4 < i < 7.6)
    elif A == 'toss': p = keys(B0, BTO, (0, 1.4, 3.6, 5, 6, 7, 8.6), i, STEP)
    if gone:
        p['noshield'] = 1; p['gf'] = .55
        if A in ('stand', 'walk', 'talk'): p['hf'] = (p['hf'][0] - 9, p['hf'][1] - 5, p['hf'][2] + 3)
    p.update(ph=p.get('ph', i * .7), fgrip=(0, 1, .1) if not p['noshield'] else None, sg=1, angry=1); return p
def death(st, i):
    """hit once more: he sways, the sword slips from his hand, a step back that finds no ground, and he goes over like a felled tree"""
    import moves
    from monsters import keys
    D = [K(B0, lean=9, twist=16, nod=-10, mouth=.8, hn=(10, 40, -22), hf=(20, 44, 18), noshield=1, py=-3, gn=.6, gf=.5), K(B0, lean=-4, twist=4, nod=8, mouth=.9, hn=(3, 34, -30), hf=(15, 40, 26), noshield=1, nosword=1, py=-3, px=-3, gn=.2, gf=.2, fn=(-14, 2, -11, -10), ff=(8, 0, 11), lag=-2), K(B0, lean=-12, twist=0, nod=14, mouth=.7, hn=(-1, 40, -33), hf=(10, 46, 29), noshield=1, nosword=1, py=-3, px=-7, gn=.15, gf=.15, fn=(-19, 0, -11), ff=(7, 4, 11, 16), lag=-4)]
    if i < 4: p = keys(B0, D, (0, 1.7, 4), i, ('noshield', 'nosword')); p.update(ph=.3 * i, angry=0); return p
    q = moves.death(dict(st), 1.6 + (i - 4) * 5.4 / 7); q.update(noshield=1, nosword=1, weapon=None, mouth=.35 if i < 9 else .12, gold=0, shut=int(i > 7.5)); return q

for f in (ghoulhead, baronhead, ironhelm): setattr(heads, f.__name__, f)
for f in (ghostplate, hauntplate, baronplate, baroncape, shieldhand, swordhand, swordgrip): setattr(outfits, f.__name__, f)
skins.ARMS.update(ghostarm=ghostarm, baronarm=baronarm, hauntarm=hauntarm)
