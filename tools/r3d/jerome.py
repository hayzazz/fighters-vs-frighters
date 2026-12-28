"""Jerome, the exorcist: his holy book, his key poses, and the angels who come when he calls. Style and colours are in styles.py, clothes in outfits.py, hair in heads.py."""
import math
import numpy as np
from core import *
import attacks
K = dict; LF = V(0, 0, 1); UP = V(0, 1, 0)
# ------------------------------------------------------------------------------------------------ the book (c = the hand that holds it)
def book(b, c, v, op=0, n=None, holy=0, off=(0, 0, 0)):
    """op 0 = shut: it stands up out of the fist along v, cover to the camera. op > 0 = open on the palm, pages towards n"""
    s, m = b.s, b.m; box = lambda mt, o, h, R, rd=.5: s.box(m(mt), o, h, R, rd)
    if op <= 0:
        v = norm(v); u = norm(np.cross(v, LF)); w = np.cross(u, v); R = np.stack([u, v, w], 1); o = c + v * 9.5; at = lambda x, y, z: o + R @ V(x, y, z)
        s.group(); box('page', at(.8, 0, 0), (7.6, 10.2, 2.9), R, .3); s.group(.4)
        for z in (-1, 1): box('cover', at(0, 0, z * 3.6), (8.8, 11.6, .9), R, .6)
        s.cone(m('cover'), at(-8.4, -11.2, 0), at(-8.4, 11.2, 0), 3.9); s.group()
        for y in (-4.4, 4.4): s.cone(m('gilt'), at(-8.4, y - .5, 0), at(-8.4, y + .5, 0), 4.3)
        for z in (-1, 1):
            s.group()
            for x in (-1, 1):
                for y in (-1, 1): s.tri(m('gilt'), at(x * 8.9, y * 11.7, z * 4.5), at(x * 4.6, y * 11.7, z * 4.5), at(x * 8.9, y * 7.2, z * 4.5), .5)
            s.group(); box('gilt', at(.3, -.2, z * 4.8), (.95, 6.0, .7), R, .2); box('gilt', at(.3, 2.0, z * 4.8), (4.2, .95, .7), R, .2)
        mid = o
    else:
        n = norm(V(*(n or (-.45, .75, -.5)))); h = norm(V(.86, .5, .1) - n * np.dot(V(.86, .5, .1), n)); w = np.cross(n, h); o = c + n * 4.2 + V(*off); a = math.radians(66 - 52 * op)      # the two halves fold up around the spine
        for q in (-1, 1):
            d = norm(w * q * math.cos(a) + n * math.sin(a)); nn = norm(n * math.cos(a) - w * q * math.sin(a)); R = np.stack([d, h, nn], 1); at = lambda x, y, z, R=R: o + R @ V(x, y, z)
            s.group(); box('cover', at(8.4, 0, -1.6), (8.8, 11.6, .8), R, .5); s.group(); box('page', at(7.8, 0, .5), (7.6, 10.4, 1.5), R, .5); g = s.g
            def text(P, N, at=at, R=R, q=q):      # lines of script, a red initial, a gold edge
                p = (P - at(0, 0, 0)) @ R; f = p[:, 2] > 1.2; ln = np.mod(p[:, 1] + 10, 3.3) < 1.1; ini = (np.abs(p[:, 0] - 4.0) < 1.7) & (np.abs(p[:, 1] - 6.6) < 1.8); return np.where(f & ini, m('stole'), np.where(f & ln & (p[:, 0] > 2.4) & (p[:, 0] < 13) & ~ini & (np.abs(p[:, 1]) < 8.6), m('ink'), 0))
            s.tex.append(((g,), text))
        lf = b.p.get('leaf')
        if lf: t = math.pi * lf; d = norm(w * math.cos(t) + n * math.sin(t) * 1.1); s.group(.3); s.quad(m('page'), o + h * 10, o - h * 10, o - h * 9 + d * 14, o + h * 9 + d * 14, .5)
        s.group(); s.cone(m('gilt'), o - h * 11.4 - n * 1.4, o + h * 11.4 - n * 1.4, 1.3); mid = o + n * 3
    if holy: s.under.append(disc([(17 + 10 * holy, (255, 196, 60, 44)), (10 + 7 * holy, (255, 222, 110, 70))], mid))
    b.bookw = mid; return mid
# ------------------------------------------------------------------------------------------------ poses
OPN = (-.44, .66, -.62)      # pages turned to his face
CALL = [      # the Holy Spirit: the book falls open, he draws the light together over the page, then throws it forward
    K(fn=(-5, 0, -8), ff=(6, 0, 9), py=-2, lean=4, twist=-6, hf=(24, 42, 10), hn=(18, 40, -15), open=.45, bn=OPN, nod=7, angry=1, holy=0),
    K(fn=(-7, 0, -8), ff=(7, 0, 9), px=-2, py=-3, lean=-3, twist=10, hip=4, hf=(27, 46, 9), hn=(4, 47, -25), open=.9, bn=OPN, nod=2, angry=1, mouth=.3, holy=.4, lag=2, lift=2),
    K(fn=(-9, 0, -8, -6), ff=(9, 0, 9), px=-4, py=-4, lean=-9, twist=22, hip=9, hf=(26, 50, 10), hn=(-10, 66, -26), open=1, bn=(-.35, .84, -.42), nod=-4, angry=1, mouth=.6, holy=.8, lag=-1, lift=4, sway=2),
    K(fn=(-15, 0, -8, -20), ff=(19, 0, 9), px=8, py=-7, lean=15, twist=-12, hip=-4, hf=(36, 48, 10), hn=(37, 46, -17), open=1, bn=(.42, .82, -.40), nod=-2, angry=1, mouth=1, holy=1.2, lag=11, lift=9, sway=-4),
    K(fn=(-14, 0, -8, -18), ff=(18, 0, 9), px=7, py=-6, lean=12, twist=-10, hip=-4, hf=(34, 47, 10), hn=(34, 44, -18), open=1, bn=(.34, .86, -.40), nod=-1, angry=1, mouth=.8, holy=.7, lag=8, lift=6, sway=-3),
    K(fn=(-7, 0, -8), ff=(10, 0, 9), px=3, py=-3, lean=6, twist=-4, hf=(25, 43, 11), hn=(16, 42, -18), open=.6, bn=OPN, nod=2, angry=1, mouth=.2, holy=.2, lag=3)]
CHANT = [      # open book in one hand, the other raised in blessing, coat lifting in the light
    K(fn=(-5, 0, -8), ff=(6, 0, 9), py=-3, lean=5, twist=-6, hf=(24, 41, 10), hn=(16, 40, -16), open=.5, bn=OPN, nod=8, holy=.1),
    K(fn=(-6, 0, -9), ff=(7, 0, 10), py=-1, lean=0, twist=2, hf=(27, 45, 10), hn=(-2, 62, -27), open=.95, bn=OPN, nod=3, mouth=.4, holy=.5, lag=4, lift=4, sway=2)] + [
    K(fn=(-7, 0, -9), ff=(8, 0, 10), py=.4 + .5 * math.sin(k * 1.57), lean=-4 + math.cos(k * 1.57), twist=3, hf=(27, 46 + .8 * math.sin(k * 1.57), 10), hn=(-13, 78 + 1.4 * math.cos(k * 1.57), -26), open=1, bn=OPN, nod=-7 + 3 * math.cos(k * 1.57), mouth=(1, .35, .9, .5, 1)[k], holy=.9 + .25 * math.sin(k * 1.57), lag=7 + 2 * math.sin(k * 1.57), lift=10 + 2 * math.cos(k * 1.57), sway=4 * math.cos(k * 1.57)) for k in range(5)] + [
    K(fn=(-5, 0, -8), ff=(6, 0, 9), py=-2, lean=4, twist=-2, hf=(23, 42, 11), hn=(6, 44, -21), open=.5, bn=OPN, nod=3, holy=.2, lag=3)]
HEAVEN = [      # the army: both arms go up, the open book held to the sky
    K(fn=(-7, 0, -8), ff=(9, 0, 9), py=-8, lean=14, twist=-8, hf=(23, 34, 10), hn=(14, 33, -16), open=.4, bn=OPN, nod=9, angry=1, lag=1),
    K(fn=(-7, 0, -8), ff=(9, 0, 9), py=-4, lean=3, twist=-2, hf=(28, 56, 16), hn=(-2, 50, -26), open=.8, bn=(-.3, .86, -.4), nod=-2, angry=1, mouth=.4, holy=.4, lag=4, lift=4)] + [
    K(fn=(-7, 0, -8), ff=(9, 0, 9), py=.6, lean=-6 + .6 * math.cos(k * 1.57), twist=4, hf=(27, 84 + math.sin(k * 1.57), 17), hn=(-17, 80 + math.cos(k * 1.57), -27), open=1, bn=(.02, .76, -.62), off=(5, 7, 3), nod=-15, angry=1, mouth=1 - .15 * (k % 2), holy=1.1 + .2 * (k % 2), lag=9 + (k % 2), lift=10 + (k % 2), sway=(3, -3, 3, -2)[k]) for k in range(4)] + [
    K(fn=(-9, 0, -9), ff=(12, 0, 8), py=-4, lean=8, twist=-10, hf=(34, 58, 11), hn=(24, 62, -21), open=1, bn=(-.1, .9, -.42), nod=0, angry=1, mouth=.8, holy=.8, lag=5, lift=5),
    K(fn=(-7, 0, -8), ff=(9, 0, 8), py=-3, lean=5, twist=-4, hf=(25, 43, 11), hn=(8, 42, -20), open=.5, bn=OPN, nod=1, angry=1, holy=.2, lag=2)]
FAITH = [      # dash attack: he holds the book out in front of him in both hands and runs them down with it
    K(fn=(-16, 4, -9, -40), ff=(12, 6, 9, 12), px=1, py=-8, lean=18, twist=-4, hf=(20, 42, 9), hn=(14, 40, -14), sd=(.30, .95, 0), lag=11, angry=1, mouth=.2, holy=.3),
    K(fn=(-24, 6, -9, -56), ff=(20, 7, 9, 14), px=7, py=-9, lean=22, twist=-2, hf=(31, 45, 8), hn=(25, 40, -14), sd=(.20, .98, 0), lag=16, angry=1, mouth=.6, holy=.7),
    K(fn=(-27, 1, -9, -46), ff=(27, 0, 9), px=12, py=-13, lean=26, twist=4, hf=(43, 43, 7), hn=(37, 39, -12), sd=(.10, 1, 0), lag=19, lift=8, sway=3, angry=1, mouth=1, holy=1.3, hx=1),
    K(fn=(-26, 1, -9, -46), ff=(28, 0, 9), px=13, py=-14, lean=26, twist=4, hf=(43, 42, 7), hn=(37, 38, -12), sd=(.10, 1, 0), lag=14, lift=4, sway=4, angry=1, mouth=.9, holy=1.0, hx=1),
    K(fn=(-17, 0, -9, -26), ff=(23, 0, 9), px=9, py=-10, lean=17, twist=0, hf=(31, 43, 9), hn=(18, 42, -18), sd=(.22, .97, 0), lag=6, angry=1, mouth=.3, holy=.3),
    K(fn=(-6, 0, -8), ff=(10, 0, 8), px=3, py=-3, lean=6, twist=2, hf=(22, 41, 12), hn=(6, 36, -18), sd=(.28, .96, 0), lag=2, angry=1)]
BACK = (3, [      # second hit: a backhand, the book gathered low across his near hip and whipped up and out
    K(fn=(-8, 0, -9), ff=(7, 0, 9), px=-1, py=-6, lean=9, twist=20, hip=8, hf=(16, 34, -11), hn=(4, 48, -26), sd=(-.80, .50, -.25), lag=1, angry=1),
    K(fn=(-10, 0, -9), ff=(6, 0, 9), px=-5, py=-9, lean=10, twist=46, hip=18, hf=(3, 40, -19), hn=(-13, 54, -27), sd=(-.92, .30, -.25), lag=-2, angry=1, mouth=.2),
    K(fn=(-11, 0, -9), ff=(9, 5, 9, 12), px=-6, py=-9, lean=9, twist=54, hip=22, hf=(-1, 40, -20), hn=(-16, 55, -27), sd=(-.97, .12, -.2), lag=-3, angry=1, mouth=.4),
    K(fn=(-15, 0, -9, -20), ff=(23, 0, 9), px=13, py=-6, lean=10, twist=-10, hip=-4, hf=(38, 58, 8), hn=(-10, 44, -24), sd=(.92, .38, .05), lag=13, sway=4, angry=1, mouth=1, hx=1),
    K(fn=(-13, 1, -9, -26), ff=(21, 0, 9), px=13, py=-2, lean=-3, twist=-34, hip=-14, hf=(27, 78, 20), hn=(-2, 44, -25), sd=(.30, .95, .1), lag=10, lift=5, sway=5, angry=1, mouth=.8, nod=-6),
    K(fn=(-9, 0, -9, -10), ff=(15, 0, 9), px=8, py=-3, lean=1, twist=-22, hip=-8, hf=(24, 62, 20), hn=(3, 40, -22), sd=(.22, .97, .1), lag=4, angry=1, mouth=.2)])
LEGS = [((-10, 7, -8, -34), (9, 12, 8, 4)), ((-12, 9, -8, -40), (11, 14, 8, 8)), ((-14, 10, -8, -46), (12, 15, 8, 10)), ((-19, 12, -8, -54), (8, 11, 8, -4)), ((-18, 12, -8, -52), (7, 10, 8, -6)), ((-13, 8, -8, -38), (8, 10, 8, 2))]
def table(anim): return dict(range=CALL, jrange=CALL, combo=CHANT, special=HEAVEN, dashatk=FAITH).get(anim)
def pose(st, anim, i, n, rest):
    T = table(anim); k = int(min(len(T) - 1, i)); p = dict(rest); p.pop('two', None); p.update(attacks.mix(T[k], T[min(len(T) - 1, k + 1)], i - k)); p.update(ph=i * .9, two=False, weapon='book', nochest=1)
    if anim == 'jrange': p['fn'], p['ff'] = LEGS[k]; p['py'] = 0; p['lift'] = p.get('lift', 0) + 5
    if anim == 'dashatk': p.update(noclear=1); p['hf'] = (p['hf'][0] + max(0, p['px']), *p['hf'][1:]); p['hn'] = (p['hn'][0] + max(0, p['px']), *p['hn'][1:])
    return p
# ------------------------------------------------------------------------------------------------ the angels (no feet on the ground: they hang on their wings)
SPEAR = (3, [
    K(px=-1, lean=4, twist=-14, hf=(12, 46, 20), hn=(20, 46, -14), sd=(1, .10, .05), angry=1, flap=.3),
    K(px=-6, lean=-4, twist=-34, hip=-10, hf=(-6, 50, 23), hn=(24, 50, -13), sd=(1, .06, .05), angry=1, mouth=.3, flap=.9),
    K(px=-8, lean=-7, twist=-42, hip=-12, hf=(-13, 51, 23), hn=(26, 50, -12), sd=(1, .04, .05), angry=1, mouth=.5, flap=1.1),
    K(px=14, lean=24, twist=36, hip=14, hf=(38, 48, 7), hn=(-14, 50, -23), sd=(1, -.04, 0), angry=1, mouth=1, flap=-.8, hx=2),
    K(px=15, lean=25, twist=38, hip=14, hf=(37, 47, 7), hn=(-14, 48, -23), sd=(1, -.06, 0), angry=1, mouth=.8, flap=-.5, hx=2),
    K(px=5, lean=12, twist=8, hf=(24, 42, 16), hn=(2, 40, -20), sd=(.9, .43, .05), angry=1, flap=.1)])
def angel(st, anim, i, n):
    a = 2 * math.pi * i / n; s, c = math.sin(a), math.cos(a); sp = st['weapon'] == 'spear'; sd = (.24, .97, .06) if sp else (.62, .78, .1)
    hang = dict(fn=(-7 - .8 * s, 5 + .6 * c, -6, -46), ff=(2 - .6 * s, 8 + .8 * c, 7, -30)); trail = dict(fn=(-23, 9 + c, -7, -68), ff=(-15, 12 - c, 8, -60)); o = dict(ph=a, two=False, nochest=1, weapon=st['weapon'], sway=1.4 * c, lag=2)
    if st.get('idlebow') and anim in ('stand', 'walk', 'descend'): k_ = dict(stand=0, walk=1, descend=2)[anim]; return dict(o, **(trail if k_ == 1 else hang), py=1.3 * s, bow=0, aim=(1, (-.30, -.22, .1)[k_], .1), hf=(20, (40, 42, 50)[k_] + s, 17), hn=(6, (35, 37, 44)[k_] - s, -20), lean=(3, 20, 2)[k_], twist=4, nod=(0, -9, 6)[k_], flap=(.9, 1.2, 1.25)[k_] * c, lag=(2, 8, -3)[k_])
    if anim == 'stand': return dict(o, **hang, py=1.2 * s, hf=(21, 40 + .8 * s, 18), hn=(5, 36 + .8 * s, -20), sd=sd, lean=3, twist=3, flap=.9 * c)
    if anim == 'walk': return dict(o, **trail, py=1.4 * s, hf=(20, 41 + s, 18), hn=(8, 38 - s, -20), sd=(sd[0] + .12, sd[1], sd[2]), lean=22, twist=5, nod=-9, hx=2, flap=1.2 * c, lag=8)
    if anim == 'descend': return dict(o, fn=(-4, -2, -5, -62), ff=(1, 0, 6, -56), hf=(19, 58, 19), hn=(0, 62, -26), sd=(.20, -.98, .1) if not sp else (.12, .99, .06), lean=2, nod=9, flap=1.25 + .25 * c, lag=-3, lift=6)
    if anim == 'shoot':      # she draws, holds, lets go
        dr, ar, th = ((.15, 1, -.10), (.7, 1, -.06), (1, 1, -.05), (1, 1, -.05), (0, 0, -.04), (0, 0, -.12))[int(i)]; A = (1, th); cx, cy = 3, 53; q = 14 - 21 * dr if ar else 4; return dict(o, **{**hang, 'fn': (-13, 7, -6, -56), 'ff': (-3, 9, 7, -38)}, py=0, bow=dr, arrow=ar, aim=(1, th, .10), hf=(cx + 27, cy + 27 * th, 12), hn=(cx + q, cy + q * th, -14), twist=-14, hip=-4, lean=(3, 1, -1, -2, 1, 3)[int(i)], nod=0, noclear=1, angry=1, mouth=(0, .1, .3, .3, .8, .2)[int(i)], flap=(.5, .9, 1.0, .9, -.2, .2)[int(i)])
    ks, T = SPEAR if sp else attacks.CHOP; p = attacks.sample(T, ks, i, n, 3); p.update(o, ph=i * .7, py=0, trail=int(2.4 <= i <= 4.6 and not sp)); f = max(0, 1 - abs(i - 3.3) / 2.4); p.pop('hip', None); p['flap'] = p.get('flap', (.4, 1.0, 1.1, -.9, -.5, .1)[int(i)]); L_ = lambda u, v: tuple(x + (y - x) * f for x, y in zip(u, v))
    p['fn'], p['ff'] = L_(hang['fn'], (-20, 10, -7, -66)), L_(hang['ff'], (-6, 9, 8, -44)); p['hf'] = (p['hf'][0] + max(0, p['px']), *p['hf'][1:]); return p
# ------------------------------------------------------------------------------------------------ the Holy Spirit: a hooded robe full of light, flying flat out behind its own reaching hands
def spirit(i, n, dark=0):      # dark = the corrupted one: ash and shadow, two red lights for eyes
    from cast import Mats
    from props3d import feather_wing
    a = 2 * math.pi * i / n; s = Scene(1.0, 27, 10); L = ('#cf8c22', '#f4c84a', '#ffec9c', '#fffae0', '#ffffff'); m = Mats(dict(robe=L, robe2=('#b87414', '#e6a42a', '#ffd860', '#fff2b8', '#ffffff'), hoodin=('#7a4a10', '#9a6418', '#bc8424', '#d8a43c', '#f0c868'), wing=('#d09a34', '#f2ce66', '#fff2bc', '#fffdf0', '#ffffff'), wing2=('#d8a040', '#f6d478', '#fff0b4', '#fffbe6', '#ffffff'), face=('#e8b858', '#fbe09a', '#fff6d6', '#ffffff', '#ffffff'), sash=('#8a4a10', '#c0761c', '#eaa430', '#f8c860', '#ffe9a8')) if not dark else dict(robe=('#23262e', '#3f444f', '#666c79', '#8f95a2', '#bfc4cd'), robe2=('#1c1e25', '#343842', '#555a66', '#7a808d', '#a8adb8'), hoodin=('#050406', '#09080b', '#0d0b10', '#121016', '#18151d'), wing=('#1f2229', '#3b404b', '#626875', '#8b919e', '#b9bec8'), wing2=('#191b21', '#30343e', '#505662', '#747a87', '#a0a6b1'), face=('#050406', '#0a090c', '#100e13', '#17141a', '#1f1b23'), sash=('#3a060c', '#6e0c16', '#a81824', '#d0343a', '#f07068'))); w = lambda t, k: math.sin(a - t * 5.0 + k)
    for z in (1, -1):
        f = .5 + .8 * math.sin(a + .3); r = V(-3, 13, z * 5); feather_wing(s, m, r, r + V(-25 + 5 * abs(f), 14 + 25 * f, z * 17), V(-.55, -.9 + .3 * abs(f), 0), z, 7, 32, 5.0, bend=.4)
        if z > 0:
            s.group(2.6); s.chain(m('robe'), [V(9, 14, 0), V(3, 3, 0), V(-7, -9 + .5 * w(.3, 0), 0), V(-20, -17 + 1.6 * w(.6, 0), 0)], [8.4, 9.6, 10.6, 9.4])      # the robe: shoulders, waist, a skirt that streams away into rags of light
            for k, (y, zz, ln) in enumerate(((-12, 6, 50), (-20, -7, 58), (-27, 1, 50), (-16, -2, 64), (-25, -8, 42))): s.group(1.2); s.chain(m('robe2' if k % 2 else 'robe'), [V(-12, -10 + (y + 18) * .3, zz * .8), V(-.52 * ln - 2, y - 1 + 2.4 * w(.6, k), zz), V(-.8 * ln - 4, y - 1 + 3.8 * w(.85, k), zz), V(-ln - 7, y + 1 + 5.0 * w(1.1, k), zz)], [7.4, 5.6, 3.2, .5])
            s.group(); s.chain(m('sash'), [V(8.6, 5.0, 8.0), V(10.6, 1.0, 0), V(7.0, .4, -8.6), V(-3.4, 3.4, -8.8)], [1.7] * 4)
    for z, up in ((1, 5.0), (-1, 0)):
        k = 1.4 * math.sin(a + z); sh, el, wr, h = V(8, 15, z * 8.6), V(18, 7 + up, z * 11.5), V(29, 9 + up + k, z * 9.0), V(34, 10 + up + k, z * 8.4); s.group(1.4); s.cone(m('robe'), sh, el, 4.8, 5.2); s.cone(m('robe'), el, wr, 5.0, 7.0); s.group(); s.cone(m('hoodin'), wr - V(.4, 0, 0), wr + V(.7, .2, 0), 5.8); s.group(.5); s.ell(m('face' if not dark else 'robe'), h, (3.6, 2.6, 2.8)); [s.cone(m('face' if not dark else 'robe'), h + V(1.6, q * .5, q * 1.6), h + V(6.6, 1.0 + q * 1.1, q * 2.6), 1.3, .7) for q in (-1, 0, 1)]
    c = V(14, 29, 0); R = ry(26) @ rz(-10); d = R @ V(1, 0, 0); s.group(1.8); s.ell(m('robe'), c, (12.6, 13.4, 12.4), R); s.cone(m('robe'), c + R @ V(-5, 6, 0), c + R @ V(-20, 9 + w(.2, 2), 0), 8.0, .8); s.cone(m('robe'), c - V(3, 9, 0), V(6, 15, 0), 8.6, 8.8); s.ell(m('robe'), c + d * 11.5 + V(0, -1.6, 0), (9.6, 10.4, 9.8), R, op=1)
    s.group(); s.ell(m('hoodin'), c + d * .6 + V(0, -1.4, 0), (9.6, 10.8, 10.2), R); s.group(); s.ell(m('face'), c + d * 3.8 + V(0, -2.4, 0), (7.4, 8.6, 7.6), R); g = s.g
    def eyes(img, mat, grp, dep, fr, ink):
        for z, wd in ((-3.6, 3), (3.2, 2)):
            x, y, _ = fr(c + R @ V(10.6, -1.6, z)); x, y = int(round(x)) - 1, int(round(y))
            for dx in range(wd):
                for dy in range(3):
                    if (dy == 0 and dx == 0 and z < 0): continue
                    if 0 <= y + dy < grp.shape[0] and 0 <= x + dx < grp.shape[1] and grp[y + dy, x + dx] == g: img[y + dy, x + dx, :3] = ((255, 44, 44) if dy < 2 else (190, 16, 26)) if dark else (40, 128, 214) if dy else (150, 92, 22)
    s.decals.append(eyes); s.px.append(eyes); return s, m
