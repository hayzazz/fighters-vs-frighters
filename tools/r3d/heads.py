"""Heads and headgear. Local head space: x = where the face looks, y = up, z = the character's left."""
import math
import numpy as np
from core import *

def base(b, mat='skin', nose=True, ears=False, k=1.0):
    """a sculpted face: cranium, cheekbones, brow ridge, tapered jaw, chin and nose. style['face'] tunes it per character:
    jw jaw width, jl jaw length, ch cheekbones, br brow ridge, ns nose size, gaunt = hollow cheeks"""
    import faces
    if faces.of(b): return faces.head(b, mat, ears)
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; h = b.st.get('hs', 1.0); F = dict(jw=1.0, jl=1.0, ch=1.0, br=1.0, ns=1.0, gaunt=0, chin=1.0); F.update(b.st.get('face', {})); b.F = F; M = m(mat); q = lambda x, y, z: hl(x * h, y * h, z * h); r = lambda *a: tuple(v * h for v in a)
    jw, jl, ch, br, ns = F['jw'], F['jl'], F['ch'], F['br'], F['ns']; g = F['gaunt']
    if F.get('round'):      # a soft, rounded face: full cheeks running into a small chin, no ridges, button nose
        s.group(4.5 * k); s.ell(M, q(-.6, 3.0, 0), r(14.8, 13.8, 14.2), HR); s.ell(M, q(2.6, -4.2, 0), r(11.6, 9.4, 12.0), HR); s.ell(M, q(6.2, -9.4, 0), r(7.6, 6.2, 7.4), HR); b.face_groups.append(s.g)
        s.group(1.2); s.ell(M, q(15.0, -5.6, 0), r(1.9, 1.4, 1.6), HR); b.nose_g = s.g
        s.group(); s.cone(M, hl(-2, -10 * h, 0), b.tl(0, 21, 0), 4.6, 5.0)
        if ears:
            for z in (-1, 1): s.group(); s.ell(M, q(-.8, -3.0, z * 13.4), r(2.6, 3.6, 1.7), HR)
        return h
    if F.get('carve'):      # the smooth face with bones under it: a brow, cheekbones with a shallow dip below them, the corner of a jaw and a chin with an edge. carve = how much of all that
        c = F['carve']; s.group(3.2 * k); s.ell(M, q(-.6, 3.2, 0), r(14.8, 13.6, 14.0), HR); s.ell(M, q(3.4, -4.4, 0), r(10.9, 8.4, 10.7 - .9 * c), HR); s.ell(M, q(5.2, -9.8, 0), r(7.2, 5.6, 7.0 * jw), HR)
        for z in (-1, 1):
            s.cone(M, q(-1.6, -8.0, z * (8.6 + .7 * c) * jw), q(7.8, -14.0 * jl, z * 3.7 * jw), (3.0 + .5 * c) * h, 2.7 * h); s.ell(M, q(8.6, -3.7, z * 9.3), r(3.8, 2.0 + .5 * c, 2.8 + .7 * c) if ch == 1 else r(3.8 * ch, (2.0 + .5 * c) * ch, (2.8 + .7 * c) * ch), HR, k=1.5)
        s.ell(M, q(9.6, -14.3 * jl, 0), r(3.3 * F['chin'], 2.6, 4.2 * jw), HR, k=1.6); s.cone(M, q(12.6, 2.0, -6.4), q(12.6, 2.0, 6.4), (1.3 + .5 * c) * br * h, (1.3 + .5 * c) * br * h, k=1.6); b.face_groups.append(s.g)
        s.group(.8); s.cone(M, q(13.6, -.8, 0), q(16.0 + ns * .9, -6.0, 0), .9 * h, 1.5 * h * ns); s.ell(M, q(15.0, -6.6, 0), r(1.6, 1.2, 2.2 * ns), HR); b.nose_g = s.g
        s.group(); s.cone(M, hl(-2, -10 * h, 0), b.tl(0, 21, 0), 5.0, 5.4)
        if ears:
            for z in (-1, 1): s.group(); s.ell(M, q(-.8, -3.0, z * 13.2), r(2.6, 3.6, 1.7), HR)
        return h
    if F.get('smooth'):      # John: a clean oval, cheeks running straight down into a firm jaw, no ridges, a straight small nose
        s.group(5.0 * k); s.ell(M, q(-.6, 3.0, 0), r(14.8, 13.8, 14.2), HR); s.ell(M, q(3.0, -4.6, 0), r(11.4, 9.2, 11.4), HR); s.ell(M, q(5.4, -10.2, 0), r(7.6, 6.0, 8.2 * jw), HR); s.ell(M, q(9.6, -14.0 * jl, 0), r(3.0, 2.6, 3.8 * jw), HR); b.face_groups.append(s.g)
        s.group(1.0); s.cone(M, q(14.0, -1.6, 0), q(15.6 + ns * .6, -5.8, 0), .8 * h, 1.35 * h * ns); b.nose_g = s.g
        s.group(); s.cone(M, hl(-2, -10 * h, 0), b.tl(0, 21, 0), 5.0, 5.4)
        if ears:
            for z in (-1, 1): s.group(); s.ell(M, q(-.8, -3.0, z * 13.2), r(2.6, 3.6, 1.7), HR)
        return h
    s.group(3.0 * k); s.ell(M, q(-.6, 3.0, 0), r(14.8, 13.8, 14.2), HR); s.ell(M, q(3.0, -4.6, 0), r(10.6, 8.4, 10.6 - 1.4 * g), HR)
    for z in (-1, 1): s.cone(M, q(-1.0, -7.0, z * 8.0 * jw), q(8.6, -13.6 * jl, z * 2.8 * jw), 3.9 * h, 3.0 * h)
    s.ell(M, q(9.8, -14.0 * jl, 0), r(3.4 * F['chin'], 2.8, 3.8 * jw), HR)
    for z in (-1, 1): s.ell(M, q(9.6, -4.4, z * 8.4), r(3.2 * ch, 2.2 * ch, 3.2), HR, k=1.6)
    s.cone(M, q(13.0, 2.2, -5.5), q(13.0, 2.2, 5.5), 1.7 * br * h, 1.7 * br * h, k=1.6)
    b.face_groups.append(s.g)
    if nose:
        s.group(.8); s.cone(M, q(13.2, -.6, 0), q(16.6 + 1.2 * ns, -6.4, 0), 1.2 * h * ns, 1.9 * h * ns); s.ell(M, q(15.0, -7.0, 0), r(1.8, 1.3, 2.7 * ns), HR); b.nose_g = s.g
    s.group(); s.cone(M, hl(-2, -10 * h, 0), b.tl(0, 21, 0), 5.0, 5.4)
    if ears:
        for z in (-1, 1): s.group(); s.ell(M, q(-.8, -3.0, z * 13.4), r(2.8, 3.8, 1.8), HR)
    return h

FRINGE = [((13.6, 11, -6), (15.0, 5.6, -8.5), 2.6), ((14, 11.5, -1), (16.0, 5.0, -2.6), 2.7), ((14, 11, 4), (15.4, 5.8, 4.8), 2.6), ((11, 9, 9), (12.4, 1.4, 10.8), 2.4), ((10.5, 9, -10), (11.4, 0, -11.8), 2.4)]

def hood(b):
    s, m, hl, tl, HR = b.s, b.m, b.hl, b.tl, b.HR; base(b); hollow = b.st.get('gaunt'); lag = b.g('lag')
    if not hollow: s.group(1.2); s.ell(m('hair'), hl(-1.0, 2.6, 0), (15.2, 14.4, 14.6), HR); s.ell(m('hair'), hl(17, -8.2, 0), (15.5, 15, 17), HR, op=1); [s.cone(m('hair'), hl(*a), hl(*c), r, .7) for a, c, r in FRINGE]
    # a cloth hood: narrow over the crown, a soft peak that falls back, a folded rim around the face, and sides that run straight down onto the shoulders
    t = 3 if hollow else 0; s.group(6.0); s.ell(m('hood'), hl(-2.4, 2.2, 0), (17.0, 17.4 + t * .5, 15.8), HR); s.cone(m('hood'), hl(-5, 8.5, 0), hl(-14 - lag * .2, 14.5 + t, 0), 11.5, 6.0); s.cone(m('hood'), hl(-14 - lag * .2, 14.5 + t, 0), hl(-24 - lag * .7, 8 + t - lag * .3, 0), 6.0, 1.8)
    for z in (-1, 1): s.cone(m('hood'), hl(-2.5, -1, z * 8.6), tl(-.5, 22.5, z * 8.6), 9.6, 8.6)
    s.cone(m('hood'), hl(-9, -4, 0), tl(-4, 22, 0), 11, 9.5)
    s.ell(m('hoodin'), hl(16.5, -2.6, 0), (19, 17.4, 14.0), HR, op=1, k=0); s.ell(m('hoodin'), b.hc, (15.4, 17.0, 14.4), HR, op=1, k=0)
    s.group(1.2); R_ = [hl(9.0, 18.2 + t * .4, 0)] + [hl(6.6, 13.8, 8.0), hl(6.0, 5.5, 13.6), hl(6.0, -5, 14.4), hl(6.2, -13, 11.4), hl(5.6, -18.4, 6.5)]
    s.chain(m('hood'), R_, [2.6, 2.6, 2.5, 2.5, 2.6, 2.4]); s.chain(m('hood'), [R_[0]] + [hl(6.6, 13.8, -8.0), hl(6.0, 5.5, -13.6), hl(6.0, -5, -14.4), hl(6.2, -13, -11.4), hl(5.6, -18.4, -6.5)], [2.6, 2.6, 2.5, 2.5, 2.6, 2.4])

def widehat(b):      # Jane: ponytail under a wide-brimmed hat
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; base(b, ears=True); sw, lag = b.g('sway'), b.g('lag')
    s.group(1.4); s.ell(m('hair'), hl(-2.0, 1.4, 0), (15.6, 13.6, 15.6), HR); s.ell(m('hair'), hl(16, -8.6, 0), (15, 15.6, 17.4), HR, op=1)
    for a, c, r in [((13, 10, -7), (15.2, 3.0, -9.6), 2.7), ((13.6, 10.5, 0), (16.2, 4.6, -3.6), 2.8), ((13, 10, 6), (15.2, 4.6, 7.4), 2.7), ((9, 6, -12), (9.6, -7.5, -14.2), 2.6), ((9, 6, 12), (9.8, -6, 13.6), 2.4)]: s.cone(m('hair'), hl(*a), hl(*c), r, .8)
    s.group(1.5); t = [hl(-13, -3, 0), hl(-20 - lag * .4, -3, sw * .5), hl(-23 - lag * .9, -13 + lag * .5, sw), hl(-21 - lag * 1.3, -23 + lag * .9, sw * 1.4)]; s.chain(m('hair'), t, [4.0, 5.6, 5.0, .9]); s.group(); s.ell(m('red'), t[0] * .55 + t[1] * .45, (3.4, 3.8, 3.8), HR)
    s.group(1.0); br = [hl(-8, -7, -11), b.tl(-9.5 - lag * .1, 21.5, -11.6), b.tl(-12.6 - lag * .4, 15.0 + lag * .1, -12.0 + sw * .3), b.tl(-13.6 - lag * .8, 8.4 + lag * .3, -11.8 + sw * .6), b.tl(-12.6 - lag * 1.2, 2.4 + lag * .6, -11.6 + sw)]      # a thick braid down her back
    for q in range(4):
        for t in (0, .5): c = br[q] * (1 - t) + br[q + 1] * t; s.group(.3); s.ell(m('hair'), c, (3.3 - q * .2, 2.6, 3.3 - q * .2))
    s.group(); s.ell(m('red'), br[4], (1.9, 1.5, 1.9)); s.group(.4); s.cone(m('hair'), br[4], br[4] - V(lag * .2 - .4, 4.4, 0), 1.9, .5)
    B = HR @ rz(7); s.group(1.2); s.ell(m('hat'), hl(-1, 8.8, 0), (26.5, 2.0, 22.5), B)
    for z in (-1, 1): s.cone(m('hat'), hl(-13, 9.6, z * 17), hl(12, 12.2, z * 17), 2.4, 2.0)
    s.group(2); s.cone(m('hat'), hl(-1.5, 9.5, 0), hl(-2.4, 15, 0), 14.4, 12.6); s.box(m('hat'), hl(-3.4, 31.0, 0), (24, 9.2, 24), B @ rz(-3), 1.0, op=1, k=1.2)      # low crown with a flat top
    s.group(); s.ell(m('band'), hl(-1.6, 12.0, 0), (15.6, 2.4, 15.6), B); s.group(); s.box(m('silver'), hl(14.2, 12.4, -2), (1.4, 2.2, 2.2), B, .7)

UPv = V(0, 1, 0)

def shaggy(b):
    """messy hair swept back in uneven tufts"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; h = base(b, ears=True); lag = b.g('lag'); s.group(1.8)
    s.ell(m('hair'), hl(-2.2, 3.6 * h, 0), (15.4 * h, 15.6 * h, 15.4 * h), HR); s.ell(m('hair'), hl(17 * h, -7.6 * h, 0), (15.5 * h, 15 * h, 18 * h), HR, op=1)
    T = [((6, 14, -5), (16, 19, -9), 4.4), ((2, 16, 1), (-3, 24, 2), 4.6), ((7, 13, 6), (14, 20, 9), 4.0), ((-6, 14, -6), (-17, 20, -10), 4.8), ((-7, 14, 6), (-12, 24, 8), 4.6), ((-12, 6, -7), (-22, 12, -11), 4.8), ((-13, 5, 5), (-23, 10, 8), 4.8), ((-12, -4, -6), (-21, -7, -9), 4.4), ((-12, -5, 5), (-20, -10, 7), 4.2),
         ((12, 10, -6), (17, 4.5, -7.5), 2.8), ((13, 11, -1), (18, 6, 0), 2.8), ((12, 10, 6), (16.4, 4.6, 8), 2.8), ((7, 6, -12.5), (8, -5, -15), 2.8), ((7, 6, 12.5), (8, -4, 15), 2.6)]
    for a, c, r in T: s.cone(m('hair'), hl(*(q * h for q in a)), hl(*(q * h for q in c)) - V(lag * .3, 0, 0), r * h, .6)
    if b.st.get('beard'):      # scruffy: patchy growth along the jaw with uneven tufts
        s.group(1.0); s.cone(m('hair'), hl(0, -8.4, -10.4), hl(8.2, -15.2, -3.4), 2.9, 3.0); s.cone(m('hair'), hl(0, -8.4, 10.4), hl(8.2, -15.2, 3.4), 2.9, 3.0); s.ell(m('hair'), hl(9.0, -15.6, 0), (3.8, 2.7, 5.0), HR)
        for a, c, r in [((9.6, -16, 0), (12.6, -22.4, .6), 2.3), ((8.6, -16, -3.6), (10.6, -21.4, -4.6), 2.2), ((8.6, -16, 3.6), (10.4, -20.6, 4.8), 2.2), ((5, -14, -7), (5.6, -19, -8.8), 2.0), ((5, -14, 7), (5.4, -18.6, 8.6), 2.0), ((0, -9, -10.6), (-1, -14, -12.2), 1.8), ((0, -9, 10.6), (-1, -14, 12.2), 1.8)]: s.cone(m('hair'), hl(*a), hl(*c), r, .5)
        for z in (-1, 1):
            s.group(.4); s.cone(m('hair'), hl(14.8, -8.9, z * 1.0), hl(12.2, -10.6, z * 5.6), 1.0, .8)
            b.face_groups.append(s.g)
    if b.st['id'] != 'jaggy': return

    for a,t,r in [((5,14,-6),(8,25,-12),3.4),((0,15,-4),(-9,22,-13),3.5),((-10,10,-5),(-21,19,-6),3.6),((-12,4,-9),(-24,2,-12),3),((-11,-4,-6),(-17,-14,-10),3.6),((9,11,-8),(16,4,-11),2.6),((5,5,-13),(9,-7,-13),3.3),((-7,9,-12),(-16,8,-18),3.3),((12,13,2),(18,9,6),2.2),((4,14,6),(8,22,12),3.1)]:
        s.group(.6); s.cone(m('hair'),hl(*a),hl(*t),r,.38)
    s.group(1.5)
    s.ell(m('hair'),hl(9,-16.5,0),(5.5,5.1,8.3),HR)
    for z in (-1,1):
        s.chain(m('hair'),[hl(1,-4,11*z),hl(4,-10,10*z),hl(10,-15,5*z)],[2.4,3.4,3.7])
        for a,t,r in [((3,-8,11),(1,-16,14),2.2),((5,-11,10),(4,-20,11),3),((8,-15,6),(10,-24,8),3.1),((10,-16,3),(14,-22,5),2.7),((10,-14,5),(14,-17,7),1.9)]:
            s.cone(m('hair'),hl(a[0],a[1],a[2]*z),hl(t[0],t[1],t[2]*z),r,.4)
    s.cone(m('hair'),hl(10,-17,0),hl(12,-26,-1),3.8,.6)
    b.face_groups.append(s.g)


def patchy(b):
    """zombie: balding, a few limp strands"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; h = base(b, ears=True, nose=not b.st.get('nonose')); lag = b.g('lag'); s.group(1.6); s.ell(m('hair'), hl(-4.6 * h, 5.0 * h, 0), (14.2 * h, 14.0 * h, 15.2 * h), HR); s.ell(m('hair'), hl(17 * h, -5 * h, 0), (17.4 * h, 17 * h, 18 * h), HR, op=1)
    for a, c, r in [((3, 16, -4), (11, 15.5, -8.5), 2.6), ((4, 16, 2), (13, 13, 3.5), 2.4), ((0, 17, 0), (-3, 24, -3), 2.6), ((-7, 15, 4), (-13, 21, 6), 2.8), ((-8, 14, -6), (-15, 18, -9), 2.8), ((-8, 0, -13), (-10, -11, -15), 3.0), ((-13, -3, 2), (-19, -12, 3), 3.4), ((-8, 0, 13), (-9, -10, 15), 2.6)]: s.cone(m('hair'), hl(*(q * h for q in a)), hl(*(q * h for q in c)) - V(lag * .3, 0, 0), r * h, .5)

def kunoichi(b):
    """Juno: a black cloth mask over nose and mouth, a straight black fringe, long side locks and a high ponytail that streams out behind her"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; base(b, ears=True); sw, lag = b.g('sway'), b.g('lag')
    s.group(3.5); s.ell(m('mask'), hl(2.4, -4.6, 0), (13.0, 10.8, 13.4), HR); s.ell(m('mask'), hl(7.2, -10.1, 0), (8.6, 7.4, 8.7), HR); s.ell(m('mask'), hl(14.6, -6.6, 0), (2.4, 2.4, 2.2), HR); s.box(m('mask'), hl(-2, 9.2, 0), (30, 16.6, 30), HR @ rz(7), .3, op=1, k=0)
    s.group(1.2); s.ell(m('hair'), hl(-2.0, 2.4, 0), (15.6, 14.8, 15.4), HR); s.ell(m('hair'), hl(17.4, -9.6, 0), (15.4, 13.6, 17.2), HR, op=1)
    s.cone(m('hair'), hl(7.6, 12.6, -5), hl(7.6, 12.6, 5), 5.4)
    for a, c, r in [((9.4, 11.5, -10.0), (14.0, 4.6, -11.0), 3.2), ((11.0, 13.0, -5.6), (15.8, 4.2, -7.2), 3.4), ((11.6, 13.6, -1), (16.6, 5.0, -2.8), 3.4), ((11.2, 13.0, 3.8), (16.4, 4.0, 1.8), 3.4), ((9.6, 11.4, 8.4), (15.0, 4.8, 6.4), 3.2), ((7, 9, 11.4), (12.4, 3.6, 10.6), 3.0)]: s.cone(m('hair'), hl(*a), hl(*c), r, 1.0)
    for z in (-1, 1): s.group(.5); s.chain(m('hair'), [hl(8.4, 7, z * 12.0), hl(9.2, -4, z * 13.8), hl(8.6 - lag * .1, -15.5, z * 12.8 + sw * .3)], [2.6, 2.4, .6])
    k = [(-10.5, 11.0, -2), (-19, 15.5, -5), (-28.5, 13.0, -8), (-35.5, 4, -10), (-38.0, -8, -11), (-36.0, -20, -12), (-31, -29, -12)] if b.p.get('rot', 0) < 30 else [(-9, 12, -2), (-13, 18, -5), (-15, 25, -8), (-16, 33, -10), (-16, 41, -11), (-16, 48, -12), (-15, 55, -12)]; P = [hl(x - lag * 1.05 * (j / 6) ** 1.3 * 1.6, y + lag * 1.5 * (j / 6) ** 1.5 + b.g('lift') * .35 * j / 6, z + sw * .9 * (j / 6) ** 1.4) for j, (x, y, z) in enumerate(k)]
    s.group(1.6); s.chain(m('hair'), P, [3.6, 5.2, 5.9, 5.6, 4.9, 3.6, .5]); s.group(.8); s.chain(m('hair'), [P[2] + V(1, -2, -3), P[3] + V(2.4, 0, -3.6), P[4] + V(3.0, 1, -3.4), P[5] + V(3.4, 5, -2.4)], [3.2, 3.6, 2.8, .5]); s.group(); s.ell(m('tie'), P[0] * .42 + P[1] * .58, (3.4, 4.6, 4.6), HR @ rz(38))
    for z in (-1, 1): s.group(); s.chain(m('tie'), [P[0] * .5 + P[1] * .5 + V(0, 3, z), P[1] + V(-4 - lag * .5, 5.5 + z, z * 3 + sw * .3), P[1] + V(-11 - lag * 1.1, 2.6 + 2.2 * z + lag * .3, z * 4 + sw * .7)], [1.3, 1.5, .7])
def wildhair(b):
    """the runner: still balding at the front, but what is left hangs down past his shoulders in long, matted, uneven strands that fly out behind him"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; base(b, ears=True); lag, sw = b.g('lag'), b.g('sway'); s.group(1.6); s.ell(m('hair'), hl(-4.0, 4.6, 0), (15.0, 14.8, 15.8), HR); s.ell(m('hair'), hl(17, -5, 0), (17.0, 17, 18), HR, op=1)
    def lock(P, r, k, a=1.6):      # P = key points; the further down, the more it waves and trails
        n = 11; pts = []; rs = []; s.group(.9)
        for i in range(n):
            t = i / (n - 1); u = t * (len(P) - 1); j = min(len(P) - 2, int(u)); f = u - j; q = V(*P[j]) * (1 - f) + V(*P[j + 1]) * f; w = t ** .8
            pts.append(hl(q[0] + math.sin(t * 9 + k) * a * w, q[1], q[2] + math.cos(t * 8 + k * 1.7) * a * w) + V(-lag * 1.15 * t ** 1.5, lag * .62 * t ** 1.7, sw * .8 * t * t)); rs.append(max(.45, r * (1 if t < .55 else 1 - (t - .55) / .45 * .9)))
        s.chain(m('hair'), pts, rs)
    lock([(-2, 15, -8), (-7, 6, -15.5), (-9, -8, -16.5), (-7, -24, -15)], 3.3, .4); lock([(-8, 12, -10), (-14, 0, -13), (-15, -14, -13), (-17, -31, -12)], 3.6, 1.7, 2.2); lock([(-11, 11, -3), (-19, 0, -5), (-21, -14, -6), (-20, -29, -7)], 3.8, 2.9, 2.0)
    lock([(-11, 11, 4), (-18, 0, 5), (-20, -12, 6), (-22, -26, 6)], 3.6, 4.1, 2.2); lock([(-4, 14, 9), (-8, 4, 15.6), (-9, -10, 16), (-8, -23, 15)], 3.2, 5.3)
    for a, e, c, r, k in [((4, 16, -4), (12, 15, -9), (15.5, 4, -12.5), 2.0, .5), ((5, 16.5, 2), (14, 13, 3), (17.5, 5.5, 5.0), 1.8, 1.5), ((2, 16, -8), (7, 8, -15), (8, -9, -16.2), 2.2, 2.6)]: s.group(.5); s.chain(m('hair'), [hl(*a), hl(*e), hl(*c) - V(lag * .35, 0, 0)], [r, r, .5])      # strands across the face
    for a, c, r in [((-2, 17, 0), (-6, 25, -4), 2.4), ((-7, 15, 5), (-16, 21, 7), 2.6), ((-8, 14, -7), (-18, 18, -10), 2.6), ((3, 17, 3), (4, 23.5, 5), 1.9), ((-12, 6, 0), (-24, 9, -1), 2.6)]: s.group(.5); s.cone(m('hair'), hl(*a), hl(*c) - V(lag * .3, 0, 0), r, .5)
def baldbeard(b):
    """the thrower: a bare skull, bushy brows and a thick grey beard"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; base(b, ears=True); lag, sw = b.g('lag'), b.g('sway')
    for z in (-1, 1): s.group(1.2); s.chain(m('hair'), [hl(1.0, 1.0, z * 14.0), hl(3.0, -7, z * 13.0), hl(8.0, -14.0, z * 7.0)], [1.9, 3.4, 3.8])
    s.group(1.8); s.ell(m('hair'), hl(9.4, -16.4, 0), (5.2, 4.4, 7.8), HR)
    for z, y, r in ((-5.4, -23.5, 3.4), (0, -26.0, 3.8), (5.4, -23.5, 3.4)): s.cone(m('hair'), hl(9.6, -16, z * .8), hl(8.6, y, z) - V(lag * .25, 0, -sw * .2), r + .6, .8)
    for z in (-1, 1): s.group(.6); s.chain(m('hair'), [hl(16.2, -8.8, z * .8), hl(15.2, -10.0, z * 4.6), hl(11.6, -13.2, z * 7.6)], [1.7, 1.9, .8])
def wrap(b):
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; base(b, nose=False); g_ = s.g; sw, lag = b.g('sway'), b.g('lag'); hg = b.face_groups[-1]
    s.group(); s.chain(m('skin'), [hl(-13, 4, -2), hl(-20 - lag * .5, 1, -3 + sw * .5), hl(-24 - lag, -8, -2 + sw), hl(-27 - lag * 1.3, -13, sw * 1.4)], [2.2, 2.0, 1.8, 1.0])
    inv = HR.T; hc = b.hc; er = b.HRAD
    def f(P, N):
        q = (P - (b.s.GT / b.s.S) if False else b_unplace(b, P)) - hc; q = q @ inv.T; y = q[:, 1] + .22 * q[:, 2] + 1.2 * np.sin(q[:, 2] * .22); a = np.mod(y, 5.0); out = np.where(a < 1.05 / b.k, -2, np.where(a > 4.0, -1, 0)); return np.where((q[:, 0] > 6) & (np.abs(q[:, 1] + 1.8) < 4.6), np.where(np.abs(q[:, 1] + 1.8) < 3.4, m('dark'), -2), out)
    s.tex.append(((hg,), f))
def b_unplace(b, P): return P      # points arrive already in un-placed body space

def nemes(b):
    s, m, hl, tl, HR = b.s, b.m, b.hl, b.tl, b.HR; base(b, ears=False); lag, sw = b.g('lag'), b.g('sway'); s.group(2.4)
    s.ell(m('hat'), hl(-2.4, 3.6, 0), (17.2, 17.2, 17.6), HR)
    for z in (-1, 1): s.cone(m('hat'), hl(-4, -2, z * 14.6), hl(4, -21, z * 13.5 + sw * .3), 6.6, 4.4)
    s.cone(m('hat'), hl(-13, -2, 0), hl(-18 - lag * .6, -20, sw * .5), 9, 5); s.ell(m('hat'), hl(17.5, -7.5, 0), (16, 16.6, 15.2), HR, op=1, k=0); ng = s.g; hc, inv = b.hc, HR.T
    def f(P, N): q = (P - hc) @ inv.T; r = np.hypot(q[:, 1] * .92 - 4, q[:, 2] * .55) + q[:, 0] * -.35; return np.where(np.mod(r, 5.2) < 1.9, m('gold'), 0)
    s.tex.append(((ng,), f)); s.group(); s.ell(m('gold'), hl(-.6, 7.6, 0), (17.6, 2.2, 17.4), HR @ rz(5))
    s.group(.6); s.chain(m('gold'), [hl(16.6, 8.6, 0), hl(19.4, 13, 0), hl(17.4, 17, 0), hl(20.4, 18.6, 0)], [1.9, 1.9, 1.8, 1.4]); s.group(); s.cone(m('blue'), hl(13.2, -16.4, 0), hl(15.6, -25, 0), 2.2, 2.9); s.group(); s.cone(m('gold'), hl(15.5, -24.6, 0), hl(15.8, -26.4, 0), 3.1)

def slick(b):
    s, m, hl, tl, HR = b.s, b.m, b.hl, b.tl, b.HR; base(b); s.group(1.2); s.ell(m('hair'), hl(-2.4, 3.4, 0), (15.6, 15.8, 15.2), HR); s.ell(m('hair'), hl(17.5, -4.5, 7.4), (14.5, 14.6, 11.4), HR, op=1); s.ell(m('hair'), hl(17.5, -4.5, -7.4), (14.5, 14.6, 11.4), HR, op=1)
    s.cone(m('hair'), hl(12, 11, 0), hl(16.2, 5.6, 0), 3.0, .6); s.cone(m('hair'), hl(-12, 2, 0), hl(-19, -8, 0), 7, 2.4)
    for z in (-1, 1): s.group(.8); s.ell(m('skin'), hl(-.5, -2.4, z * 14.6), (2.8, 3.4, 1.6), HR); s.cone(m('skin'), hl(-1, -.6, z * 15), hl(-6, 8.4, z * 18.6), 2.2, .5)

def skull(b):
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; s.group(2.2); s.ell(m('skin'), hl(-1, 3.4, 0), (15.8, 14.4, 14.4), HR); s.ell(m('skin'), hl(7, -4.4, 0), (8.6, 7.6, 10.4), HR); b.face_groups.append(s.g)
    mo = b.g('mouth') * 3.5; s.group(1.2); s.ell(m('skin'), hl(6.4, -13.2 - mo, 0), (8.6, 4.0, 8.8), HR); s.cone(m('skin'), hl(1, -5, -9.6), hl(3, -12 - mo, -8.6), 1.9, 2.2); b.face_groups.append(s.g); s.group(); s.cone(m('skin'), hl(-2, -9, 0), b.tl(0, 19, 0), 2.6, 2.8)
    st, k = b.st, b.k
    def f(img, mat, grp, dep, fr, ink):
        def put(x, y, c):
            if 0 <= y < img.shape[0] and 0 <= x < img.shape[1] and grp[y, x] in b.face_groups: img[y, x, :3] = c
        D = (30, 18, 26); x, y, _ = fr(hl(15.4, -4.8, 0)); x, y = int(round(x)), int(round(y))
        for j in range(int(3 * k)):
            for i in range(-(j // 2 + 1), j // 2 + 2): put(x + i, y + j, D)
        x, y, _ = fr(hl(14.6, -10.4, 0)); x, y = int(round(x)), int(round(y)); hw = int(round(6 * k))
        for i in range(-hw, hw + 1):
            put(x + i, y + 1 - abs(i) // 5, D)
            if i % 2 == 0: put(x + i, y - abs(i) // 5, D); put(x + i, y + 2 - abs(i) // 5, D)
    s.decals.append(f); s.px.append(f); hm = st.get('helm')
    if hm == 'iron':      # a dented kettle helmet: dome, rim, nose guard, one missing horn
        B = HR @ rz(5); s.group(1.0); s.ell(m('helm'), hl(-1.4, 5.8, 0), (16.6, 14.2, 15.6), B); s.box(m('helm'), hl(-1, -11.4, 0), (26, 15.6, 26), B, op=1, k=0); s.group(.8); s.ell(m('helm'), hl(-.8, 5.2, 0), (18.8, 1.7, 17.6), B); s.group(); s.cone(m('helm'), hl(17.4, 6.0, 0), hl(17.6, -1.4, 0), 1.5, 1.2); s.group(); s.cone(m('gold'), hl(15.0, 7.6, -9.6), hl(15.0, 7.6, 9.6), .01, .01)
        for z in (-1, 1): s.group(1); s.chain(m('gold'), [hl(-1, 11, z * 13.0), hl(-2, 15.6, z * 18), hl(0, 22, z * 19.4)][:3 if z < 0 else 2], [3.4, 2.6, .5][:3 if z < 0 else 2])

def horned(b):
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; h = base(b); st = b.st; s.group(1.2)
    for z in (-1, 1): s.cone(m('skin'), hl(13.0, 1.4, z * 2.5), hl(10.6, 5.0, z * 11.5), 2.2, 1.8)
    b.face_groups.append(s.g); q = st.get('horn', 1.0)
    for z in (-1, 1):
        s.group(.8); s.chain(m('horn'), [hl(3, 11.5, z * 9), hl(4, 17.5 * q ** .3, z * 15 * q ** .3), hl(3, 24 * q ** .8, z * 16.5), hl(7, 31 * q, z * 13)], [4.0, 3.5, 2.5, .6]); s.group(); s.cone(m('horn2'), hl(3, 11, z * 8.6), hl(3.4, 13.4, z * 11), 4.6)
        s.group(.8); s.ell(m('skin'), hl(-.5, -1.6, z * 14.4), (2.8, 3.4, 1.8), HR); s.cone(m('skin'), hl(-1, 0, z * 15), hl(-5, 4.6, z * 23), 2.6, .5)
    if st.get('goatee'): s.group(.8); s.cone(m('hair'), hl(12.4, -15, 0), hl(16, -23, 0), 2.6, .5)
    if st.get('mohawk'):
        s.group(1.2)
        for i in range(5): a = math.radians(20 + i * 34); c = V(math.cos(a) * 14, math.sin(a) * 15.6, 0); s.cone(m('hair'), hl(*c), hl(*(c * 1.42 + V(-3 - b.g('lag') * .3, 0, 0))), 3.4, .7)

def sidepart(b):
    """Jracula: thick dark hair with a deep side parting, the long top combed right across and over, short and neat at the sides, sideburns and slightly pointed ears"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; base(b); lag = b.g('lag'); pz = -6.0      # pz = where the parting runs (his near side)
    s.group(.8); s.ell(m('hair2'), hl(-2.2, 2.0, 0), (14.9, 14.6, 14.9), HR); s.ell(m('hair2'), hl(17.4, -7.0, 0), (16.2, 15.6, 16.8), HR, op=1)
    for z in (-1, 1): s.group(.6); s.cone(m('hair2'), hl(1.4, 1.6, z * 13.7), hl(3.8, -7.6, z * 12.8), 2.1, .8); s.group(.8); s.ell(m('skin'), hl(-1.2, -2.2, z * 14.0), (2.5, 3.5, 1.6), HR); s.cone(m('skin'), hl(-1.8, -.4, z * 14.4), hl(-4.6, 4.8, z * 17.0), 2.0, .5)
    c0 = b.hc; ln = lambda P: ((P - c0) @ HR).T
    def comb(P, N): x, y, z = ln(P); w = np.mod(x + .16 * z + .9 * np.sin(z * .28), 4.4); return np.where((np.abs(z - pz - .35) < .85) & (x > -3) & (y > 8), m('part'), np.where(w < 1.0, -1, np.where((w > 2.1) & (w < 3.4), -3, 0)))      # the parting itself, and the lines the comb has left
    A = lambda x, r, dy, fr: ([hl(x - .4, 13.6 + dy, pz + 2.0), hl(x + .8 + fr, 17.4 + dy, pz + 6.4), hl(x + 1.0 + fr * 1.6, 16.6 + dy, 3.6), hl(x + .8 + fr * 1.8, 11.8 + dy, 10.0), hl(x - .4 + fr * .8, 4.4 + dy * .5, 14.2) - V(lag * .12, 0, 0)], [r * .8, r, r * 1.05, r * .95, .9])
    s.group(2.6)
    for x, r, dy, fr in ((9.2, 3.5, -1.6, 1.6), (5.0, 4.0, .2, .5), (.4, 4.2, .8, 0), (-4.2, 4.2, .3, 0), (-8.6, 4.0, -1.4, 0)): s.chain(m('hair'), *A(x, r, dy, fr))      # one thick sweep from the parting, up over the crown and down the far side
    s.tex.append(((s.g,), comb))
    s.group(.7); s.chain(m('hair'), [hl(10.6, 12.6, pz + 2.0), hl(14.6, 11.4, -.2), hl(16.2, 7.4, 4.8), hl(14.2, 2.0, 9.8)], [1.7, 2.4, 2.2, .6])      # one strand has come down over the brow
    s.group(1.6)
    for x, r in ((7.6, 2.4), (3.0, 2.9), (-2.0, 3.1), (-7.4, 3.1)): s.chain(m('hair2'), [hl(x, 11.6, pz - 2.2), hl(x - 1.0, 8.4, pz - 5.8), hl(x - 2.8, 1.8, pz - 7.8)], [r * .75, r, .9])      # the short side, combed down
    s.group(.8); s.cone(m('hair2'), hl(-12.4, -2, 0), hl(-13.5 - lag * .15, -11, 0), 5.2, 2.0)
    if b.st.get('tousled'):      # the comb is long forgotten: it stands out behind him in spikes, and strands hang into his face
        s.group(1.2)
        for a, c, r in [((4, 15, -4), (-7, 25, -7), 4.0), ((3, 16, 3), (-8, 26, 5), 4.2), ((-3, 14, -7), (-17, 21, -11), 4.2), ((-4, 14, 6), (-18, 22, 9), 4.2), ((-10, 9, -5), (-25, 13, -8), 4.4), ((-10, 9, 5), (-25, 14, 8), 4.4), ((-12, 2, -4), (-26, 3, -6), 4.4), ((-12, 1, 5), (-25, 2, 8), 4.2), ((-12, -5, 0), (-22, -9, 0), 4.0)]: s.cone(m('hair'), hl(*a), hl(*c) - V(lag * .5, -lag * .12, 0), r, .5)
        s.group(.6)
        for a, k_, c in [((11, 11, -5), (15.6, 6, -6.4), (15.4, 1.0, -8.0)), ((11.6, 11, 2), (16.8, 6.6, 2.4), (17.0, 3.0, 3.4))]: s.chain(m('hair'), [hl(*a), hl(*k_), hl(*c)], [1.7, 1.3, .3])
def demonman(b):
    """Jragon: a man's face in red, black hair combed back from a widow's peak, pointed ears, a trimmed chin beard and two ringed horns sweeping back and up from the temples"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; base(b); lag = b.g('lag')
    s.group(1.4); s.ell(m('hair'), hl(-2.8, 3.2, 0), (15.0, 14.8, 15.0), HR); s.ell(m('hair'), hl(17.0, -6.6, 0), (16.6, 17.6, 16.6), HR, op=1)
    s.cone(m('hair'), hl(9.0, 14.0, 0), hl(14.6, 8.2, 0), 3.2, .7)      # the widow's peak
    for a, c, r in [((4, 16.4, -4), (-8, 19.0, -5), 3.0), ((4, 16.8, 3), (-8, 19.4, 4), 3.0), ((-7, 14, 0), (-17, 14.4, 0), 3.4), ((-11, 8, -6), (-20, 5.6, -7), 3.4), ((-11, 8, 6), (-20, 5.6, 7), 3.4), ((-12, 0, -3), (-18.5, -7, -4), 3.6), ((-11, -5, 5), (-16, -13, 5), 3.4)]: s.cone(m('hair'), hl(*a), hl(*c) - V(lag * .3, 0, 0), r, .7)
    for z in (-1, 1):
        s.group(.7); s.cone(m('hair'), hl(1.6, 1.6, z * 13.8), hl(4.2, -9.0, z * 12.6), 2.0, .8)      # sideburns
        s.group(.8); s.ell(m('skin'), hl(-1.4, -2.0, z * 14.0), (2.6, 3.6, 1.7), HR); s.cone(m('skin'), hl(-2.0, -.4, z * 14.4), hl(-6.4, 6.4, z * 20.0), 2.3, .4)
        P = [hl(3.4, 11.6, z * 9.6), hl(2.0, 16.8, z * 14.2), hl(-1.6, 21.6, z * 16.0), hl(-3.0, 26.8, z * 13.6)]; s.group(.6); s.chain(m('horn'), P, [3.9, 3.3, 2.3, .5]); s.group(); s.cone(m('horn2'), hl(3.6, 11.0, z * 8.8), hl(3.0, 13.6, z * 10.8), 4.3)
        for t in (.45, .85, 1.3): k = int(t); c = P[k] * (1 - t + k) + P[k + 1] * (t - k); d = norm(P[k + 1] - P[k]); s.group(); s.cone(m('horn2'), c - d * .5, c + d * .5, (3.95, 3.7, 3.2)[int(t * 2.3) if t < 1 else 2])
    s.group(.9); s.ell(m('hair'), hl(11.2, -16.2, 0), (2.8, 2.4, 3.6), HR); s.cone(m('hair'), hl(11.8, -16.4, 0), hl(12.6, -21.4, 0), 2.4, .5)
def wolf(b):
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; mo = b.g('mouth') if b.g('mouth') > 0 else .12; r = b.HRAD; lag = b.g('lag'); s.group(2.6); s.ell(m('fur'), b.hc, (14.6, 15.0, 14.4), HR); s.cone(m('fur'), hl(8, -4.5, 0), hl(15, -5.4, 0), 9.4, 7.6)
    for z in (-1, 1): s.cone(m('fur'), hl(1, -5, z * 11), hl(-6 - lag * .3, -14, z * 17.5), 5.4, .8); s.cone(m('fur'), hl(-1, -1, z * 12), hl(-9 - lag * .3, -5, z * 19.5), 4.6, .8)
    b.face_groups.append(s.g); s.group(1.6); s.cone(m('muzzle'), hl(14, -5.0, 0), hl(25.5, -6.8, 0), 6.4, 4.2); mg = s.g; import hd; hd.CLEAN and s.tex.append(((mg,), lambda P, N: (lambda q: np.full(len(q), m('fur')))((P - hl(0, 0, 0)) @ HR))); s.group(); s.ell(m('dark'), hl(28.8, -4.6, 0), (2.4, 2.3, 3.0), HR)
    J = rz(-8 - 30 * mo); j = lambda x, y, z: hl(*(V(9, -10, 0) + J @ V(x, y, z))); s.group(1); s.cone(m('gum'), j(3, .8, 0), j(13.5, 1.2, 0), 3.6, 2.2); s.group(1.2); s.cone(m('muzzle'), j(0, -1.6, 0), j(14.5, -.8, 0), 4.4, 2.5)
    s.group()
    for z in (-1, 1):
        s.cone(m('claw'), hl(25.0, -8.8, z * 2.9), hl(25.4, -13.0, z * 2.9), 1.3, .3); s.cone(m('claw'), j(13.2, .6, z * 1.9), j(13.6, 4.2, z * 1.9), 1.1, .3); s.cone(m('claw'), hl(20, -9.6, z * 4), hl(20.2, -12.2, z * 4), 1.0, .3)
        s.group(1); s.cone(m('fur'), hl(-1, 10, z * 8.6), hl(-3 - lag * .4, 26, z * 13.5), 5.4, .7); s.group(); s.cone(m('gum'), hl(1.9, 12, z * 9.4), hl(-1 - lag * .4, 22.4, z * 12.6), 2.8, .5); s.group()
    s.group(1.8)
    for i, (a, c) in enumerate([((4, 13, 0), (3, 21, 0)), ((-4, 13, 0), (-10, 22, 0)), ((-10, 9, 0), (-19, 15, 0)), ((-13, 2, 0), (-23, 4, 0)), ((-13, -6, 0), (-23, -9, 0))]): s.cone(m('mane'), hl(*a), hl(*c) - V(lag * .4, 0, 0), 6.0, .8)


def sack(b):
    """scarecrow: a burlap sack pulled over the head and tied at the neck, stitched mouth, straw poking out"""
    s, m, hl, tl, HR = b.s, b.m, b.hl, b.tl, b.HR; lag = b.g('lag'); s.group(5); s.ell(m('sack'), hl(-.4, 1.4, 0), (14.6, 15.4, 14.0), HR); s.cone(m('sack'), hl(1.5, -5, 0), hl(3.0, -12, 0), 11.4, 7.4); s.ell(m('sack'), hl(9, -6.4, -3), (5, 4.4, 5), HR); b.face_groups.append(s.g); hg = s.g
    s.group(2); s.cone(m('sack'), hl(-4, 13, 1), hl(-10 - lag * .3, 22, 3), 7, 3.0); s.cone(m('sack'), hl(-10 - lag * .3, 22, 3), hl(-19 - lag * .8, 24 - lag * .3, 5), 3.4, 4.6); s.group(); s.ring(m('rope'), hl(-9.6 - lag * .3, 21, 3), norm(HR @ V(-.55, .8, .1)), 4.0, 1.5)
    s.group(); s.ring(m('rope'), hl(.6, -15.6, 0), norm(HR @ V(.1, 1, 0)), 8.4, 2.0); s.group(.4)
    for k in range(9): a = k * .72 - 2.6; s.cone(m('straw'), hl(1 + 7 * math.cos(a), -16, 8 * math.sin(a)), hl(2 + 13.5 * math.cos(a), -21 - (k % 3) * 2.4, 14 * math.sin(a)), 1.5, .4)
    inv = HR.T; hc = b.hc
    def weave(P, N): q = (P - hc) @ inv.T; return np.where((np.mod(q[:, 1] + .12 * q[:, 2], 4.4) < .8) | (np.abs(q[:, 2] - 6.5 - .12 * q[:, 1]) < .5), -1, np.where((q[:, 1] > 4) & (q[:, 1] < 11.5) & (np.abs(q[:, 2] + 5.4) < 4.0) & (q[:, 0] > 4), m('patch'), 0))
    s.tex.append(((hg,), weave)); K = b.k
    def f(img, mat, grp, dep, fr, ink):
        def put(x, y, c):
            if 0 <= y < img.shape[0] and 0 <= x < img.shape[1] and grp[y, x] == hg: img[y, x, :3] = c
        D = (28, 16, 14); mo = max(0, b.g('mouth')); pts = [hl(12.0 - abs(z) * .28, -8.6 + abs(z) * .34, z) for z in (-8, -6, -4, -2, 0, 2, 4, 6, 8)]
        for k in range(len(pts) - 1):      # one long crooked grin, sewn shut
            (x0, y0, _), (x1, y1, _) = fr(pts[k]), fr(pts[k + 1])
            for t in np.linspace(0, 1, 6):
                x, y = int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t))
                for q in range(1 + int(round(2.4 * mo))): put(x, y + q, D)
            for q in range(-2, 3 + int(2 * mo)): put(int(round(x0)), int(round(y0)) + q, (212, 190, 140) if q in (-2, 2 + int(2 * mo)) else D)
    s.decals.append(f); s.px.append(f)

def squid(b):
    """the Stage 5 boss: a swollen, ridged cranium over a mass of writhing face tentacles"""
    s, m, hl, tl, HR = b.s, b.m, b.hl, b.tl, b.HR; lag, sw, ph, mo = b.g('lag'), b.g('sway'), b.g('ph'), b.g('mouth') * (1 - b.g('lie')); lie = b.g('lie'); s.group(5); s.ell(m('skin'), hl(-3.5, 5.5, 0), (17, 16.5, 15.4), HR); s.ell(m('skin'), hl(-10 - lag * .15, 10, 0), (14, 13.5, 13.2), HR); s.ell(m('skin'), hl(4, -4, 0), (11.5, 9, 12), HR)
    for z in (-1, 1): s.cone(m('skin'), hl(12.4, 4.2, z * 1.6), hl(8.8, 7.8, z * 11.5), 2.8, 2.4, k=1.6)
    import detail; detail.cranium(b, s.g, 0)
    b.face_groups.append(s.g); hg = s.g; s.group(1.2)
    for z in (-1, 0, 1): s.chain(m('skin2'), [hl(11 - abs(z) * 2, 12, z * 5), hl(3, 20.6 - abs(z) * 2.4, z * 7), hl(-10, 23.4 - abs(z) * 3, z * 8), hl(-21, 17 - abs(z) * 3, z * 7)], [1.6, 2.3, 2.3, 1.0])
    s.group(2)
    for z in (-1, 1): s.cone(m('skin'), hl(0, -2, z * 13), hl(-9 - lag * .3, 1, z * 23), 4.2, .7); s.cone(m('skin'), hl(0, -5, z * 13), hl(-7 - lag * .3, -9, z * 20), 3.4, .6)      # fins
    T = [(-10, 9, 26, .2), (-6.4, 11.5, 33, 1.3), (-2.4, 13, 37, 2.6), (2.0, 13, 35, 3.7), (6.0, 11.5, 34, 4.9), (10, 9, 27, 5.8), (-4.4, 10.6, 22, 2.0), (4.2, 10.6, 21, 4.2)]
    for k, (z, x0, L, o) in enumerate(T):      # every tentacle is its own wave; they flare open when he spits
        s.group(.7); pts = []; rs = []; N = 7; L *= .84 - .16 * mo
        for i in range(N):
            t = i / (N - 1); w = math.sin(ph + o - t * 3.4); pts.append(hl(x0 + 2 + t * (4 + 15 * mo * (1 if k < 6 else .6)) + w * 2.6 * t * (1 - .7 * lie) - lag * .35 * t * t - lie * 13 * t * t, -6 - L * t * (1 - .35 * mo) + 5 * t * t * mo, z * (1 + t * (.35 + 1.0 * mo)) + math.cos(ph * 1 + o * 1.7 - t * 3) * 3.0 * t + sw * t)); rs.append(3.9 * (1 - t) ** .8 + .7)
        s.chain(m('skin' if k % 2 else 'tent'), pts, rs)
        import detail; detail.suckers(b, pts, rs, k < 6)
    if mo > .5:
        s.group(); s.ell(m('dark'), hl(13.4, -8, 0), (3.4, 4.2, 5.4), HR)

def bigclaw(b, c, d, v):
    """the scarecrow's far hand: a rusted gauntlet with four hooked blades as long as his arm"""
    s, m = b.s, b.m; v = norm(v); side = norm(np.cross(v, V(0, 0, 1))); side = side if side[1] > 0 else -side; z = norm(np.cross(v, side)); s.group(1.2); s.cone(m('rust'), c - v * 9, c + v * 3, 6.0, 6.6); s.ell(m('rust'), c + v * 3, (6.6, 6.6, 7.6)); s.group(); s.ring(m('dark'), c - v * 7, v, 6.6, 1.2)
    for q in range(4):
        o = c + v * 6 + z * (q - 1.5) * 4.2; s.group(.5); sp = z * (q - 1.5) * 2.4; s.chain(m('rust'), [o, o + v * 9 + sp + side * 3.4], [2.6, 2.3]); s.group(.4); k = o + v * 9 + sp + side * 3.4; s.chain(m('steel'), [k, k + v * 11 + sp * .8 + side * .8, k + v * 21 + sp * .9 - side * 6.5], [2.4, 1.9, .4])
    s.group(.5); t = c + z * -6 + v * 1; s.chain(m('steel'), [t, t + v * 6 - z * 6 - side * 3, t + v * 14 - z * 6 - side * 9], [2.4, 1.9, .4]); b.seg = (c + v * 10, c + v * 37)


def trencher(b):
    """Jones, trench-war sorcerer: bare-headed, grey hair swept back, brass goggles pushed up, a short soldier's beard"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; base(b, ears=True); lag = b.g('lag'); ang = b.g('angry')
    s.group(2.0); s.ell(m('hair'), hl(-3.0, 4.4, 0), (14.8, 14.8, 15.0), HR); s.ell(m('hair'), hl(17.5, -5.0, 0), (17.4, 16.2, 18.0), HR, op=1)
    for a, c, r in [((8, 13.6, -6), (-7, 19.4, -8), 4.2), ((9, 14.4, -1), (-7, 21.6, -1), 4.6), ((8, 13.6, 5), (-7, 19.6, 7), 4.2), ((2, 9, -12), (-12, 11.5, -14.4), 3.8), ((2, 9, 12), (-12, 11.5, 14.4), 3.8), ((-10, 8, -4), (-21, 7, -5), 4.6), ((-10, 8, 4), (-21, 6.6, 5), 4.6), ((-11, 0, -6), (-19, -6, -8), 4.4), ((-11, 0, 6), (-19, -6, 8), 4.4), ((-9, -6, 0), (-15, -14, 0), 5.0)]: s.cone(m('hair'), hl(*a), hl(*c) - V(lag * .3, 0, 0), r, 1.0)
    s.group(1.6); s.ell(m('hair'), hl(8.6, -12.6, 0), (6.4, 4.6, 8.6), HR); s.cone(m('hair'), hl(9.4, -14, 0), hl(11.4, -23.5, 0), 5.8, 1.6)
    for z in (-1, 1): s.cone(m('hair'), hl(1, -4, z * 13.2), hl(7, -11.6, z * 8.6), 2.4, 3.4)
    b.face_groups.append(s.g); s.group(.8)
    for z in (-1, 1): s.chain(m('hair'), [hl(16.0, -8.2, z * .7), hl(15.2, -8.9, z * 4.2), hl(12.6, -11.0, z * 8.2)], [1.4, 1.7, .5])
    s.group(.8)
    for z in (-1, 1): s.cone(m('hair'), hl(14.4, 2.6 + (0 if ang else 1), z * 3.2), hl(12.4, 3.6 + (1.6 if ang else 0), z * 9.2), 1.3, .7)
    G = HR @ rz(24); s.group(); s.ell(m('strap'), hl(-.8, 9.0, 0), (15.9, 2.0, 15.9), HR @ rz(9)); s.group(.6); s.cone(m('brass'), hl(14.2, 11.0, -1.6), hl(14.2, 11.0, 1.6), 1.4)
    for z in (-1, 1): c = hl(12.6, 11.0, z * 5.0); n = norm(HR @ V(.86, .34, z * .36)); s.group(); s.cone(m('brass'), c - n * 1.6, c + n * 2.0, 4.6, 4.4); s.group(); s.ell(m('lens'), c + n * 5.0, (1.6, 3.1, 3.1), frame_from(n, V(0, 1, .1))); s.group(); s.ell(m('white'), c + n * 6.2 + V(0, 1.3, -1.1), (.8, .9, .9))

def longhair(b):
    """John: dark, wavy, shoulder-length hair parted in the middle, falling in uneven locks around a face with a short beard"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; base(b, ears=False); fg = b.face_groups[-1]; hc = b.hc; lag, sw = b.g('lag'), b.g('sway')
    def beard(P, N):      # short and trimmed: sideburns into the jaw, a moustache, the lower lip left free
        q = (P - hc) @ HR; z = np.abs(q[:, 2]); jaw = q[:, 1] < -10.8 + .94 * np.maximum(0, z - 3.6) + .30 * np.maximum(0, 8 - q[:, 0]); tache = (z < 5.6) & (q[:, 1] < -6.4 - .13 * z) & (q[:, 1] > -7.7 - .8 * np.maximum(0, z - 1.2)); return np.where((jaw | tache) & (q[:, 1] > -19), m('stub'), 0)
    s.tex.append(((fg,), beard))
    s.group(.7); s.ell(m('hair'), hl(-2.0, 3.0, 0), (14.6, 14.6, 14.6), HR); s.ell(m('hair'), hl(17.4, -6.0, 0), (16.0, 17.0, 16.4), HR, op=1)
    def lock(P, r, k, mt='hair', a=1.7):      # a lock follows its key points, waving more and swinging more towards the tip
        z_ = P[1][2]; P = [P[0], tuple((V(*P[0]) + V(*P[1])) / 2 + V(-.8 if P[1][0] < 0 else 1.0, .9, 1.1 * (z_ > 1) - 1.1 * (z_ < -1))), *P[1:]] if len(P) == 4 else P      # round over the crown instead of a corner
        n = 12; pts = []; rs = []
        for i in range(n):
            t = i / (n - 1); u = t * (len(P) - 1); j = min(len(P) - 2, int(u)); f = u - j; q = V(*P[j]) * (1 - f) + V(*P[j + 1]) * f; w = t ** .8
            pts.append(hl(q[0] + math.sin(t * 8.5 + k) * a * w - lag * .55 * t * t, q[1], q[2] + math.cos(t * 7.5 + k * 1.7) * a * w + sw * .45 * t * t)); rs.append(max(.4, r * (.75 + .4 * math.sin(math.pi * min(1, t * 1.1))) * (1 if t < .7 else 1 - (t - .7) / .3 * .85)))
        s.chain(m(mt), pts, rs)
    for z in (-1, 1):      # combed away from the middle parting, tucked close to the cheeks, ending unevenly on the shoulders
        lock([(11.2, 13.2, z * 1.2), (11.4, 7.0, z * 9.6), (7.4, -3, z * 13.6), (7.6, -15.5, z * 12.4)], 2.0, .3 + z, 'hair2')
        lock([(8.0, 15.8, z * 1.4), (7.2, 8.0, z * 12.4), (3.8, -4, z * 14.6), (5.6, -20.5, z * 14.4)], 2.5, 1.5 + z)
        lock([(4.4, 17.0, z * 1.6), (3.0, 8.4, z * 13.8), (.6, -5, z * 15.0), (1.4, -18.0, z * 15.6)], 2.4, 2.6 + z, 'hair2')
        lock([(.6, 17.4, z * 1.8), (-1.4, 8.6, z * 14.0), (-3.0, -6, z * 14.6), (-2.4, -24.5, z * 14.0)], 2.8, 3.5 + z)
        lock([(-3.6, 17.0, z * 2.0), (-7.0, 8.0, z * 12.8), (-8.0, -6, z * 13.0), (-7.6, -20.5, z * 12.6)], 2.8, 4.9 + z, 'hair2')
        lock([(-7.6, 15.6, z * 2.0), (-12.4, 7.0, z * 9.4), (-12.6, -6, z * 10.0), (-11.6, -26, z * 8.8)], 3.1, 5.8 + z)
    lock([(-10, 14.0, 0), (-16.0, 6, .6), (-15.6, -7, 0), (-14.6, -23, 1)], 3.3, .8, 'hair2')
    lock([(-10, 13.6, 1), (-15.6, 4, 4.4), (-15, -8, 4.6), (-13.6, -26.5, 4)], 2.9, 2.2); lock([(-10, 13.6, -1), (-15.6, 4, -4.4), (-15, -8, -4.6), (-13.8, -25, -4)], 2.9, 3.4)
    s.group(.4); lock([(12.4, 12.6, -1.0), (15.0, 9.0, -5.4), (13.8, 3.0, -9.2), (13.2, -5.0, -10.2)], 1.25, .2, 'hair2', .9); lock([(12.6, 12.4, 1.0), (15.0, 8.4, 4.8), (13.6, 1.0, 9.0)], 1.15, 2.0, 'hair2', .8)      # loose strands over the brow

    s.group(1.1)
    for z in (-1,1):
        s.chain(m('stub'),[hl(1,-5.6,11*z),hl(3,-9.3,10*z),hl(8.3,-13,5.6*z),hl(10,-14,0)],[1.65,2.25,2.5,2.45])
        s.cone(m('stub'),hl(14.8,-6.9,z*.9),hl(12.9,-9.3,z*5.2),.65,1.0)

def fairhair(b):
    """Jerome: short fair hair, parted on the far side and combed across his forehead, trimmed close around the ears"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; base(b, ears=True); lag, sw = b.g('lag'), b.g('sway')
    s.group(1.2); s.ell(m('hair'), hl(-1.8, 3.4, 0), (14.8, 14.8, 14.9), HR); s.ell(m('hair'), hl(17.0, -9.6, 0), (16.6, 16.0, 17.6), HR, op=1); s.ell(m('hair'), hl(2.0, -12.0, 0), (9.0, 8.4, 17), HR, op=1)
    def lock(P, r, mt='hair', w=0):
        pts = [hl(*q) - V(lag * .16 * w * i / 2, 0, -sw * .12 * w * i / 2) for i, q in enumerate(P)]; s.chain(m(mt), [pts[0], pts[0] * .3 + pts[1] * .7 + V(0, .5, 0), pts[1] * .55 + pts[2] * .45 + V(0, .7, 0), pts[2]], [r * .8, r, r * .85, r * .22])
    s.group(1.6)      # the top, combed over in one soft wave
    lock([(2, 15.4, 7.0), (10.4, 16.0, 2.0), (16.0, 6.6, -6.4)], 3.1); lock([(-1, 16.6, 6.0), (7.0, 17.6, -2.0), (13.6, 6.0, -11.4)], 3.3); lock([(-4, 16.8, 5.0), (1.4, 18.4, -5.0), (8.4, 6.4, -14.0)], 3.3)
    lock([(-8, 14.4, 4), (-6, 17.0, -6), (0, 7.0, -15.0)], 3.2); lock([(-10, 12, 4), (-14.6, 11, -4), (-14.4, -1, -8.4)], 3.8); lock([(-10, 12, 0), (-16.0, 8, 2), (-15.4, -6, 2)], 3.8, w=1); lock([(-9, 12, 6), (-13, 9, 10), (-11, -3, 11.6)], 3.6)
    s.group(.5); lock([(4.4, 15.0, 7.4), (12.6, 14.0, 3.4), (16.8, 5.0, -2.0)], 2.2, 'hair2'); lock([(1, 17.6, 4.4), (8.6, 17.6, -4.2), (13.8, 8.4, -10.4)], 1.7, 'hair2'); lock([(-3, 18.0, 3.0), (2.6, 18.6, -6.6), (7.4, 8.4, -14.8)], 1.5, 'hair2')      # darker strands show which way it is combed
    s.group(.8); lock([(4.6, 14.8, 7.8), (11.4, 12.4, 8.4), (13.2, 4.6, 8.8)], 2.4); lock([(12.4, 13.6, 3.6), (16.4, 9.6, 1.0), (16.6, 2.8, -4.2)], 1.5, w=1)      # one strand that will not stay put
    for z in (-1, 1): s.group(.5); s.cone(m('hair2'), hl(1.8, 3.6, z * 13.9), hl(3.2, -4.0, z * 13.3), 2.0, .8)      # sideburns
def angelhood(b):
    """the angel warriors: a deep hood of woven light drawn into a point over the brow, like a bird's beak. It throws the whole face into shadow down to the mouth: no eyes, no nose, only lips and chin catch the light"""
    s, m, hl, tl, HR = b.s, b.m, b.hl, b.tl, b.HR; base(b); c0 = b.hc; lag, sw = b.g('lag'), b.g('sway')
    def shade(P, N): d = (P - c0) @ HR; e = -7.8 + .024 * d[:, 2] ** 2; return np.where(d[:, 1] > e + 1.9, m('hoodin'), np.where(d[:, 1] > e, m('dusk'), 0))
    s.tex.append(((*b.face_groups, b.nose_g), shade))
    s.group(5.0); s.ell(m('hood'), hl(-2.4, 2.4, 0), (17.4, 17.6, 16.4), HR); s.cone(m('hood'), hl(-5, 9, 0), hl(-13 - lag * .3, 13.5, sw * .3), 11.8, 6.4); s.cone(m('hood'), hl(-13 - lag * .3, 13.5, sw * .3), hl(-23 - lag * .9, 7 - lag * .2, sw * .8), 6.4, 1.2)
    for z in (-1, 1): s.cone(m('hood'), hl(-2.5, -1, z * 8.8), tl(-.5, 22.5, z * 9.4), 9.8, 8.4)
    s.cone(m('hood'), hl(-9, -4, 0), tl(-4, 21.5, 0), 11, 10)
    s.ell(m('hoodin'), hl(17.5, -6.6, 0), (19, 17.2, 13.8), HR, op=1, k=0); s.ell(m('hoodin'), b.hc, (15.2, 16.8, 14.2), HR, op=1, k=0)
    s.group(2.0); tip = hl(23.0, 1.6, 0)      # the beak: two planes meeting in a ridge
    for z in (-1, 1): s.tri(m('hood'), hl(1.0, 19.6, 0), tip, hl(8.0, 6.0, z * 14.2), 1.5); s.tri(m('hood'), hl(1.0, 19.6, 0), hl(8.0, 6.0, z * 14.2), hl(-6, 10, z * 13.0), 1.5)
    s.group(.6)
    for z in (-1, 1): s.chain(m('hoodrim'), [tip, hl(16.4, 5.0, 7.4 * z), hl(8.6, 5.0, 14.0 * z), hl(6.6, -5, 14.8 * z), hl(6.4, -13.4, 11.8 * z), hl(5.8, -19.0, 6.4 * z)], [1.0, 1.5, 1.9, 2.1, 2.2, 2.0])      # the rolled edge around the face
# ------------------------------------------------------------------ v26: boss heads
def carve(b, g, build):
    """adds pieces to a part that is already finished (used to cut a hole in a skull): the renderer wants all pieces of a part next to each other"""
    s = b.s; keep, s.g, k0 = s.g, g, s.k; n = len(s.P); build(); new = s.P[n:]; del s.P[n:]; i = max(q for q, a in enumerate(s.P) if int(a[1]) == g) + 1; s.P[i:i] = new; s.g, s.k = keep, k0
def openskull(b):
    """the Grave Giant: the top of his skull is gone. A broken rim of bone, a rotting brain, slime running down his temple"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; h = base(b, ears=True); fg = b.face_groups[0]; lag = b.g('lag'); n = norm(V(-.20, .82, -.54)); e1 = norm(np.cross(n, V(0, 0, 1))); e2 = np.cross(n, e1); o = V(-.6, 5.6, -.6) * h; F = HR @ np.stack([n, e1, e2], 1); at = lambda a, r, u=0: hl(*(o + (e1 * math.cos(a) + e2 * math.sin(a)) * r * h + n * u * h))
    carve(b, fg, lambda: s.box(m('gore'), hl(*(o + n * 20 * h)), (20 * h, 30, 30), F, .1, op=1, k=0)); s.group(.5); N = 22; R = [13.3 + .5 * math.sin(i * 2.1) for i in range(N)]
    for i in range(N): a, c = i / N * 2 * math.pi, (i + 1) / N * 2 * math.pi; s.cone(m('bone'), at(a, R[i], .4 + 1.0 * abs(math.sin(i * 1.7))), at(c, R[(i + 1) % N], .4 + 1.0 * abs(math.sin(((i + 1) % N) * 1.7))), 1.75 * h)
    for i in (2, 6, 9, 14, 19): a = i / N * 2 * math.pi; s.cone(m('bone'), at(a, 13.2, .5), at(a + .08, 12.6, 4.6 + (i % 3)), 1.7 * h, .4)      # splinters
    s.group(1.0); pu = 1 + .03 * math.sin(b.g('ph') * 2)
    for z in (-1, 1): s.ell(m('brain'), hl(*(o + n * 2.6 * h + e2 * z * 4.9 * h)), (9.4 * h * pu, 11.0 * h, 6.0 * h), F, k=.2)
    bg = s.g; oc = hl(*o); IF = F
    def folds(P, N_): q = (P - oc) @ IF; u, v = q[:, 1] / h, q[:, 2] / h; w = np.sin(u * .95 + 1.7 * np.sin(v * .8 + 1)) + np.sin(v * 1.25 + 1.5 * np.sin(u * .7)); return np.where(np.abs(v) < .8, -2, np.where(np.abs(w) < .34, -2, np.where(w > 1.25, m('rot2'), 0)))
    s.tex.append(((bg,), folds)); s.group(.8); s.chain(m('slime'), [at(4.2, 12.4, 1), hl(6.0 * h, 6.5 * h, -13.4 * h), hl(7.4 * h, -1 * h, -13.0 * h), hl(7.8 * h, -7 * h, -11.8 * h)], [1.7, 1.5, 1.2, .8]); s.ell(m('slime'), hl(7.8 * h, -8.4 * h, -11.6 * h), (1.6, 1.9, 1.4))
    hc = b.hc; s.tex.append(((fg,), lambda P, N_: (lambda q: np.where((np.hypot(q[:, 0] - 5.5 * h, q[:, 1] + 9.0 * h) + .8 * np.sin(q[:, 0]) < 3.6 * h) & (q[:, 2] < 0), np.where((np.abs(q[:, 1] + 9.0 * h) < 1.9 * h) & (np.mod(q[:, 0], 2.2) < 1.5), m('bone'), m('gore')), np.where(np.hypot(q[:, 0] - 11 * h, q[:, 1] - 3.6 * h) + 9 * (q[:, 2] > 0) < 2.2, m('rot'), 0)))((P - hc) @ HR)))      # teeth showing through the cheek
    s.group(1.2)
    for a, c, r in [((-10, -1, -10), (-12, -13, -12), 2.8), ((-13, -3, 2), (-20, -13, 3), 3.2), ((-8, -1, 13), (-9, -13, 15), 2.6), ((-11, 0, 8), (-17, -10, 11), 2.6)]: s.cone(m('hair'), hl(*(q * h for q in a)), hl(*(q * h for q in c)) - V(lag * .4, 0, 0), r * h, .5)
def sunnemes(b):      # the Pharaoh boss: striped headcloth under a horned sun crown
    nemes(b); s, m, hl, HR = b.s, b.m, b.hl, b.HR; s.group(); s.ell(m('gold'), hl(-2, 18.6, 0), (8.4, 3.6, 8.4), HR); s.group(); s.ell(m('sun'), hl(1.5, 28.4, 0), (2.6, 7.6, 7.6), HR); s.group(.6)
    for z in (-1, 1): s.chain(m('gold'), [hl(0, 19.5, z * 5), hl(0, 22.5, z * 10.6), hl(-.4, 30, z * 12.4), hl(-.8, 38, z * 9.0)], [2.4, 2.2, 1.6, .5])
def alphawolf(b):      # the werewolf boss: the wolf's head buried in a lion's mane, torn ear, scar
    wolf(b); s, m, hl = b.s, b.m, b.hl; lag, sw = b.g('lag'), b.g('sway'); s.group(1.4)
    for i in range(13):
        a = math.radians(-62 + i * 27.4)
        for ring, (r0, r1, x0, x1) in enumerate(((11.4, 22.5, 1.5, -4.0), (11.0, 23.5, -5.0, -14.0))):
            q = a + ring * .24; c = V(0, math.sin(q), math.cos(q)); L = r1 + 2.4 * math.sin(i * 2.7 + ring); s.cone(m('mane' if (i + ring) % 2 else 'tip'), hl(x0, *(c[1:] * r0)), hl(x1, *(c[1:] * L)) - V(lag * .5, 1.5, -sw * .3), 4.7, .6)
    b.face_groups and s.group(); s.group(.8)
    for z in (-1, 1):
        for x, y, L in ((9, -10, 8), (5, -12, 10), (13, -12.4, 6)): s.cone(m('tip'), hl(x, y, z * 4.6), hl(x - 1.5, y - L, z * 5.6) - V(lag * .3, 0, 0), 2.7, .4)
def lordhead(b):      # the vampire lord: long white hair, widow's peak, a spiked black-gold crown with a ruby
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; base(b); lag, sw = b.g('lag'), b.g('sway'); s.group(1.2); s.ell(m('hair'), hl(-2.4, 3.4, 0), (15.6, 15.6, 15.2), HR); s.ell(m('hair'), hl(17.5, -4.5, 7.4), (14.5, 14.6, 11.4), HR, op=1); s.ell(m('hair'), hl(17.5, -4.5, -7.4), (14.5, 14.6, 11.4), HR, op=1); s.cone(m('hair'), hl(12, 11, 0), hl(16.2, 5.0, 0), 3.0, .6)
    for z in (-1, 1):
        for a, c, d, r in (((1, 8, 13), (-1, -6, 15.6), (1.5, -26, 15.0), 3.6), ((-6, 9, 12), (-8, -6, 14.6), (-7, -31, 14.0), 4.6)): s.group(.6); s.chain(m('hair'), [hl(a[0], a[1], z * a[2]), hl(c[0], c[1], z * c[2]) - V(lag * .3, 0, 0), hl(d[0], d[1], z * d[2]) - V(lag * .9, 0, -sw * .6)], [r, r * .92, .8])
        s.group(.8); s.ell(m('skin'), hl(1.5, -2.4, z * 15.0), (2.8, 3.4, 1.6), HR); s.cone(m('skin'), hl(1, -.6, z * 15.6), hl(-5, 9.6, z * 21), 2.4, .5)
    for z in (-5, 0, 5): s.group(.6); s.chain(m('hair'), [hl(-10, 8, z), hl(-15, -8, z * 1.3) - V(lag * .3, 0, 0), hl(-14, -33, z * 1.4) - V(lag, 0, -sw * .7)], [6, 5.4, 1.0])
    B = HR @ rz(8); C = b.hc + HR @ V(-1.6, 10.6, 0); s.group(); s.ell(m('gold'), C, (15.0, 2.0, 14.8), B); s.group()
    for i in range(11): a = i / 11 * 2 * math.pi; d = V(math.cos(a) * 14.0, 0, math.sin(a) * 13.8); L = 13 if i == 0 else 9.4 if i % 2 == 0 else 6.4; s.cone(m('gold'), C + B @ d, C + B @ (d * 1.14 + V(0, L, 0)), 2.2, .4)
    s.group(); s.ell(m('ruby'), C + B @ V(15.2, 1.4, 0), (1.5, 2.6, 2.3), B)

def zeushead(b):
    """the Corrupted God: white mane and a beard like a waterfall, a cracked laurel crown, a heavy brow"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; h = base(b, ears=False); fg = b.face_groups[0]; lag, sw = b.g('lag'), b.g('sway'); mo = max(0, b.g('mouth')); q = lambda x, y, z: hl(x * h, y * h, z * h); hc = b.hc
    s.tex.append(((fg,), lambda P, N: (lambda p: np.where(b.vein(p[:, 1] * 1.1, p[:, 2] + p[:, 0] * .4, 9, 1.0) & (p[:, 1] > -6) & (np.abs(p[:, 2]) > 3.4), m('vein'), 0))(((P - hc) @ HR) / h)))
    s.group(1.6); s.ell(m('hair'), q(-3.0, 4.0, 0), (15.8 * h, 15.8 * h, 15.6 * h), HR); s.ell(m('hair'), q(18.0, -5.0, 0), (16.6 * h, 15.6 * h, 17.4 * h), HR, op=1)
    s.tex.append(((s.g,), lambda P, N: (lambda q, A: np.where((np.abs(np.mod(A * 7 + .5 * np.sin(q[:, 1] * .4 + A * 3), 1.0) - .5) < .09) & (np.sin(q[:, 1] * .5 + np.floor(A * 7) * 2) > -.5), np.where(np.mod(np.floor(A * 7), 3) == 0, -2, -1), 0))((P - hc) @ HR, np.arctan2(((P - hc) @ HR)[:, 2], ((P - hc) @ HR)[:, 0] + 4)))); hg0 = s.g      # combed back from the forehead
    def wave(P, r, k, a=1.6):
        n = 9; pts = []; rs = []
        for i in range(n): t = i / (n - 1); u = t * (len(P) - 1); j = min(len(P) - 2, int(u)); f = u - j; p = V(*P[j]) * (1 - f) + V(*P[j + 1]) * f; pts.append(q(p[0] + math.sin(t * 9 + k) * a * t - lag * .5 * t * t, p[1], p[2] + math.cos(t * 8 + k * 1.6) * a * t + sw * .4 * t * t)); rs.append(max(.5, r * h * (1 if t < .65 else 1 - (t - .65) / .35 * .8)))
        s.chain(m('hair'), pts, rs); import detail; s.tex.append(((s.g,), detail.strands(pts, 15, k, .28)))
    for z in (-1, 1):
        for i, (a, c, d, r) in enumerate((((4, 15, 7), (3, 4, 15.6), (5, -20, 15), 4.0), ((-3, 16, 6), (-4, 3, 16.4), (-3, -26, 16.4), 4.6), ((-10, 13, 5), (-12, 1, 12.6), (-12, -28, 12), 5.0))): s.group(.7); wave([(a[0], a[1], z * a[2]), (c[0], c[1], z * c[2]), (d[0], d[1], z * d[2])], r, i * 1.7 + z)
    s.group(.7); wave([(-11, 13, 0), (-17, 0, 0), (-17, -29, 0)], 5.4, 2.2)
    d = 6.0 * mo      # the beard: a mass from ear to ear, then long locks; it drops with the jaw
    s.group(2.2); s.ell(m('hair'), q(8.4, -13.0 - d * .7, 0), (8.0 * h, 6.4 * h, 10.6 * h), HR); [s.cone(m('hair'), q(1, -3, z * 13.6), q(7.4, -12.5 - d * .6, z * 9), 3.4 * h, 4.6 * h) for z in (-1, 1)]; b.face_groups.append(s.g)
    for i, (z, L, r) in enumerate(((-8, 15, 3.6), (-4.4, 22, 4.2), (0, 27, 4.8), (4.4, 21, 4.2), (8, 14, 3.6))): s.group(.8); wave([(10.6, -14 - d, z), (12.4, -20 - d, z * .9), (10.6 - abs(z) * .2, -15 - d - L, z * .55)], r, i * 1.3, 1.1)
    s.group(.7)
    for z in (-1, 1): s.chain(m('hair'), [q(16.6, -8.4, z * .8), q(15.6, -9.6, z * 5.0), q(12.6, -13.6 - d * .4, z * 9.6)], [1.9 * h, 2.3 * h, .8])
    s.group(.7); [s.cone(m('hair'), q(14.8, 3.2, z * 2.6), q(12.4, 5.2, z * 10.0), 1.9 * h, 1.0 * h) for z in (-1, 1)]
    if mo > .3: s.group(); s.ell(m('mouthin'), q(15.6, -11.6 - d * .35, 0), (1.8 * h, (1.4 + 3.0 * mo) * h, 4.0 * h), HR)
    B = HR @ rz(12); C = q(-1.2, 8.4, 0); s.group(); s.ell(m('gold'), C, (16.8 * h, 1.3 * h, 16.6 * h), B)
    for i in range(13):
        a = math.radians(-120 + i * 20)
        if i in (3, 8): continue      # leaves broken off
        o = C + B @ (V(math.cos(a) * 16.8, .4, math.sin(a) * 16.6) * h); t = B @ V(math.cos(a) * .5 - math.sin(a) * -.5 * (1 if a < 0 else -1), 1.0, math.sin(a) * .5 + math.cos(a) * .3 * (1 if a < 0 else -1)); s.group(); s.ell(m('gold'), o + norm(t) * 3.4 * h, (4.4 * h, 1.8 * h, .9 * h), frame_from(t, B @ V(0, 0, 1))); c1, t1, w1 = o, norm(t), norm(np.cross(t, B @ V(math.cos(a), 0, math.sin(a)))); s.tex.append(((s.g,), lambda P, N, c1=c1, t1=t1, w1=w1: (lambda u, w: np.where((np.abs(w) < .22 * h + .06) & (u < 6.4 * h), -2, np.where(np.abs(np.mod(u - np.abs(w) * .9, 2.0 * h) - h) < .16 * h + .05, -1, 0)))((P - c1) @ t1, (P - c1) @ w1))); s.group(); a_ = a + math.radians(10); o2 = C + B @ (V(math.cos(a_) * 16.9, .1, math.sin(a_) * 16.7) * h); s.ell(m('gold'), o2 + norm(t) * 2.0 * h, (2.7 * h, 1.3 * h, .8 * h), frame_from(norm(t + B @ V(0, 0, .5)), B @ V(0, 0, 1)))
    import detail; s.hd.append(lambda z: detail.oldface(b, z, h))
def deadface(b): import bosses; bosses.deadface(b)
def straggle(b):
    """the old man: a bald crown, thin grey hair hanging to his shoulders, a long wispy beard"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; base(b, ears=True); lag, sw = b.g('lag'), b.g('sway')
    for z in (-1, 1): s.group(1.2); s.ell(m('hair'), hl(-4.4, 1.6, z * 9.4), (9.4, 7.6, 6.4), HR)
    s.group(1.2); s.ell(m('hair'), hl(-9.6, 0, 0), (7.0, 8.4, 12.0), HR)
    for a, c, e, r in [((-3, 1, -14), (-5, -10, -15.5), (-3, -21, -14), 2.6), ((-9, 0, -11), (-13, -13, -12), (-13, -26, -11), 3.0), ((-13, 0, -4), (-18, -13, -4), (-18, -28, -5), 3.0), ((-12, 0, 5), (-17, -12, 6), (-17, -25, 6), 2.8), ((-4, 1, 14), (-6, -10, 15), (-4, -20, 13.5), 2.4)]: s.group(.8); s.chain(m('hair'), [hl(*a), hl(*c) - V(lag * .3, 0, 0), hl(*e) - V(lag * .8, 0, -sw * .5)], [r, r * .85, .5])
    for z in (-1, 1): s.group(.8); s.chain(m('hair'), [hl(9, -8.6, z * 6.4), hl(13, -9.6, z * 3.0), hl(12.6, -15, z * 5.6)], [1.0, 1.7, .6])      # moustache
    for a, c, e, r in [((9, -14, 0), (12, -23, 0), (10, -33, 1), 4.2), ((7, -13, -5), (8, -22, -5), (7, -29, -4), 3.2), ((7, -13, 5), (8, -21, 5), (6, -28, 4), 3.0)]: s.group(1); s.chain(m('hair'), [hl(*a), hl(*c), hl(*e) - V(lag * .6, 0, -sw * .4)], [r, r * .8, .5])
    s.group(.4); s.chain(m('hair'), [hl(2, 16.4, -3), hl(-5, 17.6, -6), hl(-12, 13, -10)], [.9, .9, .4]); s.group(.4); s.chain(m('hair'), [hl(4, 16.4, 2), hl(-4, 18.4, 3), hl(-12, 14, 4)], [.9, .9, .4])
def splitface(b):
    """halfway: his own screaming face, stretched over a muzzle that is tearing out of it, wolf's ears through the grey hair"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; base(b); lag = b.g('lag'); mo = 1.0
    s.group(1.6); s.cone(m('skin'), hl(8, -8.4, 0), hl(21, -9.6, 0), 6.2, 4.2); s.ell(m('gum'), hl(23.4, -7.4, 0), (2.4, 2.0, 2.8), HR); mg = s.g; s.group(1.0); s.cone(m('skin'), hl(6, -17, 0), hl(17, -24, 0), 6.2, 3.6); s.group(); s.cone(m('gore'), hl(8, -14, 0), hl(18, -17.5, 0), 5.4, 3.4)
    for z in (-1, 1):
        for x in (12, 16, 20): s.group(); s.cone(m('claw' if 'claw' in b.st['c'] else 'gum2'), hl(x, -12.4, z * 4.0), hl(x + .8, -18, z * 3.8), 1.3, .3); s.cone(m('gum2'), hl(x - 2, -21.5, z * 3.4), hl(x - 1.4, -16.6, z * 3.4), 1.2, .3)
        s.group(1); s.cone(m('fur'), hl(-3, 11, z * 10), hl(-9, 29, z * 15), 5.6, .6); s.group(.8); s.ell(m('hair'), hl(-4.4, 2.6, z * 9.4), (9.6, 9.0, 6.6), HR)
    s.group(1.2); s.ell(m('hair'), hl(-9.6, 1, 0), (7.6, 10, 12.0), HR)
    for a, c, r in [((-6, 14, 0), (-20, 25, 0), 4), ((-10, 9, -8), (-26, 13, -13), 4), ((-11, 2, 0), (-29, 2, 0), 4.4), ((-9, -4, -11), (-22, -10, -17), 4), ((-9, -4, 10), (-22, -9, 15), 4), ((-10, 9, 8), (-25, 14, 12), 4)]: s.group(.8); s.cone(m('mane'), hl(*a), hl(*c) - V(lag * .4, 0, 0), r, .5)
    def tears(P, N): d = (P - b.hc) @ HR; x, y, z = d.T; e = np.minimum(np.abs(z + 1.5 + 1.6 * np.sin(y * .8)) + (y < 3) * 9, np.abs(y + 4.5 + .55 * z + 1.3 * np.sin(z * 1.1)) + (np.abs(z) < 5) * 9); return np.where((e < .8) & (x > 1), m('gore'), np.where(np.sin(x * .5 + z * .35) * 3.4 + y > 10.5, m('fur'), 0))
    s.tex.append(((*b.face_groups, mg), tears))
from newcast import seadog, jovehead
from portcast import bandana, tricorne
from harvest import farmhead
