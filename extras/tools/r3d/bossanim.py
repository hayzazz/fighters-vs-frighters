"""The moves of the remade bosses: one function per boss, ANIM[name](row, picture, number of pictures, his standing pose) -> the pose (see Rig in alienkit.py).
The rows and the number of pictures are those of the old sheets, and every picture has to show what the game expects of it (enemyFrame, monFrame, frankFrame ... in js/game.js): in a blow of 6 pictures the 4th is the hit, of 11 the 7th, of 12 the 8th."""
import math
from alienkit import keys, step, lerp, Rig, V
S_ = lambda u: math.sin(math.tau * u)
C_ = lambda u: math.cos(math.tau * u)
ANIM = {}
def anim(*names):
    def f(fn): [ANIM.__setitem__(n, fn) for n in names]; return fn
    return f
def add(a, b): return tuple(x + y for x, y in zip(a, (*b, *(0,) * (len(a) - len(b)))))
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def seq(L, i):
    """a value out of a list, also between two pictures"""
    i = max(0, min(len(L) - 1, i)); q = int(i); return L[q] + (L[min(len(L) - 1, q + 1)] - L[q]) * (i - q)
def mix(A, B, t): return {k: lerp(A.get(k, Rig.D.get(k)), B.get(k, A.get(k, Rig.D.get(k))), t) for k in {**A, **B}}

# ---------------------------------------------------------------- what nearly everybody does
def stand(B, i, n, b=1.2, h=1.6, **more):
    """breathing: the chest leads, head and hands follow a little later"""
    u = i / n; return dict(B, py=B['py'] - b * .5 + b * S_(u), bend=B['bend'] + 1.3 * S_(u - .1), nod=B['nod'] - 1.6 * S_(u - .2), hn=add(B['hn'], (.6 * S_(u - .2), h * S_(u - .18), 0)), hf=add(B['hf'], (-.4 * S_(u - .2), h * S_(u - .24), 0)), sway=u, **more)
def walk(B, i, n, A=16, lift=8, arm=12, tw=8, bob=1.6, lean=4, z=None, **more):
    u = i / n; zn, zf = (B['fn'][3], B['ff'][3]) if z is None else (z, z)
    return dict(B, lean=B['lean'] + lean, py=B['py'] - bob * C_(2 * u), twist=-tw * C_(u), fn=step(u, A, lift, zn), ff=step(u + .5, A, lift, zf), hn=add(B['hn'], (-arm * C_(u - .04), 1.5 * S_(2 * u), 0)), hf=add(B['hf'], (arm * C_(u - .04), 1.5 * S_(2 * u), 0)), nod=B['nod'] + 1.5 * C_(2 * u - .1), sway=u, **more)
def talk(B, i, n, hand=(8, 14, 6), **more):
    u = i / n; g = .5 - .5 * C_(u); return dict(B, jaw=[.2, .9, .45, 1, .3, .7, .15, .6][int(i) % 8], nod=B['nod'] - 5 * S_(u), turn=B['turn'] + 3 * S_(u), py=B['py'] + .8 * S_(u), twist=4 * S_(u), hn=add(B['hn'], tuple(q * g for q in hand)), sway=u, **more)
def swing(B, i, n, R, k=1.0, up=None, hit=None, low=None, grip=None, **more):
    """a blow with the near hand from high behind him, down in front: R = how long the arm is. Shoulder and hip turn first, the hand comes last"""
    up, hit, low = up or (-.38 * R, .52 * R, .42 * R), hit or (.90 * R, -.12 * R, .04 * R), low or (.52 * R, -.74 * R, -.14 * R); f = B['fn'][3], B['ff'][3]; L = B['lean']; P = B['py']; E = B.get('en', (-1, -.3, .35)); G = {} if grip is None else dict(grip=grip)
    pre = dict(hn=(.05 * R, -.2 * R, .5 * R), en=(-.9, -.1, .7), twist=-12 * k, lean=L + 2, px=-2, py=P - 2, hf=add(B['hf'], (.08 * R, .06 * R, 0)), **G)
    w = dict(hn=up, en=(-.6, .35, .9), twist=-26 * k, lean=L - 7 * k, px=-5 * k, py=P + 1, jaw=.7, nod=B['nod'] - 4, fn=(8, 0, 0, f[0]), ff=(-12, 0, 0, f[1]), hf=(.46 * R, -.38 * R, .16 * R)); w2 = dict(w, twist=-30 * k, lean=L - 9 * k, hn=add(up, (-.05 * R, .04 * R, 0)))
    b = dict(hn=hit, en=(-.5, .5, .9), twist=20 * k, lean=L + 15 * k, px=9 * k, py=P - 6, jaw=1, nod=B['nod'] - 8, fn=(25, 0, 0, f[0]), ff=(-19, 0, 0, f[1]), hf=(-.12 * R, -.5 * R, .3 * R))
    lo = dict(hn=low, en=(-.7, .1, .8), twist=29 * k, lean=L + 20 * k, px=11 * k, py=P - 9); lo2 = dict(lo, twist=30 * k, lean=L + 19 * k, hn=add(low, (-.03 * R, -.02 * R, 0)), jaw=.7)
    c = dict(hn=(.34 * R, -.66 * R, .1 * R), en=(-1, -.2, .5), twist=12 * k, lean=L + 9 * k, px=6, py=P - 4, jaw=.5, fn=(14, 0, 0, f[0]), ff=(-8, 0, 0, f[1]), hf=(.2 * R, -.56 * R, .2 * R)); e = dict({q: B[q] for q in B}, px=1, twist=3, en=E)
    K = [pre, w, w2, b, lo, c] if n == 6 else [mix(B, pre, .7), dict(mix(pre, w, .5)), w, w2, dict(w2, lean=L - 10 * k), dict(w2, twist=-32 * k, lean=L - 10 * k)][-(n - 5):] + [b, lo, lo2, c, e] if n == 11 else [mix(B, pre, .5), pre, mix(pre, w, .55), w, w2, dict(w2, lean=L - 10 * k), dict(w2, twist=-32 * k)] + [b, lo, lo2, c, e]
    return dict(keys(K, i, B), sway=i / n, **more)
def die_back(B, i, n, legs, ank=5, back=12, **more):
    """hit, the knees give, over backwards, a small bounce, still. legs = one thigh, one shin"""
    t = [0, .10, .30, .56, .82, 1.0, .95, 1.0]; a = i * 7 / (n - 1); q = int(a); t = t[q] + (t[min(7, q + 1)] - t[q]) * (a - q); k = min(1, t * 2.6); l = ease((t - .15) / .85); P = B['py']
    return dict(B, rot=87 * l, ry=-(legs[0] - back) * l, rx=16 * l, py=P - .28 * sum(legs) * k * (1 - l) + 2 * l, lean=B['lean'] * (1 - k) - 10 * k * (1 - l) - 2 * l, bend=B['bend'] * (1 - k) - 8 * k * (1 - l), nod=B['nod'] - 12 * k + 14 * l, open=B['open'] * (1 - .5 * l), fn=(B['fn'][0] + 8 * k - 2 * l, 7 * S_(l / 2), 10 * k, B['fn'][3]), ff=(B['ff'][0] * (1 - l) - 2 * l, 11 * S_(l / 2), 6 * k, B['ff'][3]), hn=lerp(B['hn'], (20 * (1 - l) + 2, -.55 * legs[0] - 14 * l, 26 + 6 * l), k), hf=lerp(B['hf'], (26 * (1 - l) + 4, -.3 * legs[0] - 18 * l, 22 + 8 * l), k), en=(-.8, -.3, .7), ef=(-.8, -.3, .7), jaw=max(.25, 1 - .6 * l) if i else .8, grip=.15 + .25 * l, twist=-8 * k * (1 - l), sway=.3 * t, dead=t, **more)
def die_front(B, i, n, legs, torso, arm, ank=5, deep=14, **more):
    """hit, down on his knees, forwards onto his hands, flat on his chest"""
    H = sum(legs) + ank - 1.5; L = sum(legs); f = B['fn'][3], B['ff'][3]; kn = -(H - legs[0] - 3)
    K = [dict(lean=B['lean'] - 10, bend=B['bend'] - 8, nod=-14, jaw=1, px=-3, hn=(.15 * arm, -.5 * arm, .5 * arm), hf=(.35 * arm, -.4 * arm, .4 * arm), grip=.1), dict(py=B['py'] + .45 * (kn - B['py']), lean=B['lean'] - 2, fn=(-6, 0, 0, f[0]), ff=(-2, 0, 0, f[1]), hn=(.1 * arm, -.66 * arm, .4 * arm)),
         dict(py=kn, px=2, lean=B['lean'] + 6, bend=B['bend'], nod=10, fn=(-legs[1] * .84, 4, -62, f[0]), ff=(-legs[1] * .72, 4, -62, f[1]), hn=(.2 * arm, -.7 * arm, .25 * arm), hf=(.3 * arm, -.66 * arm, .25 * arm), jaw=.6),
         dict(py=kn - 2, px=3, lean=34, bend=28, nod=2, hn=(.55 * arm, -.62 * arm, .22 * arm), hf=(.62 * arm, -.58 * arm, .22 * arm), jaw=.8), dict(py=kn - .35 * legs[0], px=0, lean=50, bend=34, fn=(-L * .74, 3, -66, f[0]), ff=(-L * .66, 3, -66, f[1]), hn=(.62 * arm, -.42 * arm, .34 * arm), hf=(.72 * arm, -.38 * arm, .3 * arm)),
         dict(py=-(H - deep), px=-4, lean=62, bend=27, nod=16, fn=(-4 - L * .95, 2, -70, f[0] + 2), ff=(-4 - L * .9, 2, -70, f[1] + 2), hn=(.6 * arm, -.2 * arm, .42 * arm), hf=(.78 * arm, -.2 * arm, .3 * arm), jaw=.5), dict(py=-(H - deep) + 2, nod=10), dict(py=-(H - deep), nod=18, jaw=.3, grip=.3)]
    q = i * 7 / (n - 1); return dict(keys(K, q, dict(B, open=B['open'] * .7)), en=(-.5, .5, .9), ef=(-.5, .5, .9), sway=.04 * i, dead=q / 7, **more)

# ---------------------------------------------------------------- the Grave Giant. cof = his coffin in his hands: (x, y of the hands, the way it points: 0 up, 90 back, -90 forwards, turned to the camera, its lid open)
@anim('zombie_boss')
def zombie_boss(a, i, n, B):
    G = dict(B, grip=.8, coffin=1); W = dict(fn=(16, 0, 0, 5), ff=(-15, 0, 0, 4))
    if a == 'stand': return stand(B, i, n)
    if a == 'walk': return walk(B, i, n, 15, 6, 10, 9, 1.8, 3)
    if a == 'talk': return talk(B, i, n, (16, 20, 8))
    if a == 'swing': return keys([dict(cof=(-16, 92, 28, 40, 0, 34), lean=4, bend=10, twist=-10, px=-2, **W), dict(cof=(-22, 112, 44, 40, 0, 34), lean=-5, bend=4, twist=-16, jaw=.8, px=-5, py=-3), dict(cof=(-26, 114, 52, 40, 0, 34), lean=-8, px=-6, twist=-18), dict(cof=(52, 56, -96, 30, 0, 4), lean=26, bend=22, nod=-18, twist=10, px=6, py=-12, jaw=1, fn=(28, 0, 0, 5), ff=(-20, 0, 0, 4)), dict(cof=(52, 44, -112, 30, 0, 4), lean=30, bend=24, py=-15), dict(cof=(42, 62, -62, 36, 0, 4), lean=18, bend=18, nod=-8, twist=4, px=2, py=-8, jaw=.5, fn=(18, 0, 0, 5))], i, G)
    if a == 'slam': return keys([dict(cof=(50, 60, -6, 40, 0), lean=6, bend=12, **W), dict(cof=(50, 78, -8, 40, 0), lean=-3, bend=4, jaw=.8, py=-3), dict(cof=(49, 85, -8, 40, 0), lean=-7, bend=2, nod=-10, py=-2), dict(cof=(44, 27, -6, 40, 0), lean=26, bend=22, nod=-16, px=3, py=-15, jaw=1, fn=(22, 0, 0, 5), ff=(-19, 0, 0, 4)), dict(cof=(44, 26, -5, 40, 0), py=-16), dict(cof=(41, 34, -5, 40, 0), lean=16, bend=18, nod=-8, py=-9, jaw=.6)], i, G)
    if a == 'drop': return keys([dict(cof=(-22, 112, 42, 40, 0, 34), lean=-4, bend=4, fn=(14, 20, -20, 5), ff=(-12, 14, -30, 4), py=8, jaw=1), dict(cof=(50, 50, -66, 34, 0, 4), lean=32, bend=26, nod=-20, py=-22, px=2, fn=(24, 0, 0, 6), ff=(-20, 0, 0, 5)), dict(cof=(42, 62, -36, 38, 0, 4), lean=14, bend=16, nod=-8, py=-9)], i, G)
    if a == 'bone':
        D = dict(G, cof=(42, 31, -3, 24, 0), one=1, **W); back = dict(hn=(-20, 26, 28), en=(-.7, .1, .9), twist=-22, lean=2, px=-5)
        return keys([dict(one=0, lean=14, bend=18, py=-8), dict(one=0, lean=17, py=-9), dict(one=1, cof=(42, 31, -3, 24, 1), hn=(30, -16, 20), lean=14, twist=-4), dict(hn=(33, -16, 18), bone=1, lean=16, jaw=.8), dict(back, hn=(-4, 14, 30), twist=-12, lean=8), back, dict(hn=(52, -12, 18), en=(-.6, .1, .9), bone=0, twist=18, lean=22, px=4, jaw=1, grip=.15), dict(hn=(36, -18, 16), cof=(42, 31, -3, 24, 0), twist=6, lean=15, px=1, jaw=.5)], i, D)
    return dict(die_front(B, i, n, (26, 26), 48, 62, deep=19), coffin=-1)

# ---------------------------------------------------------------- the Cursed Pharaoh. orb = the curse in his hand, staff = the way his crook points
@anim('pharaoh_boss')
def pharaoh_boss(a, i, n, B):
    W = dict(fn=(15, 0, 0, 2), ff=(-12, 0, 0, 2))
    if a == 'stand': return stand(B, i, n, orb=1 + .12 * S_(i / n))
    if a == 'walk': return walk(B, i, n, 14, 6, 5, 6, 1.2, 2, orb=1)
    if a == 'talk': return talk(B, i, n, (10, 12, 4), orb=1)
    if a == 'cast': return keys([dict(hn=(16, 2, 18), orb=1.2, twist=-8, **W), dict(hn=(-2, 16, 26), en=(-.6, -.4, .9), orb=1.5, twist=-20, lean=-3, px=-4, jaw=.6), dict(hn=(-8, 20, 28), orb=1.8, twist=-24, lean=-5, px=-5), dict(hn=(-9, 21, 28), orb=2.0), dict(hn=(-10, 22, 28), orb=2.2, twist=-26, jaw=.8), dict(hn=(50, -8, 10), en=(-.6, -.3, .8), orb=0, twist=20, lean=20, bend=10, px=8, py=-8, jaw=1, grip=.02, fn=(24, 0, 0, 2), ff=(-18, 0, 0, 2))], i, B)
    if a == 'summon': return keys([dict(hf=(26, 4, 8), staff=(.1, 1, 0), lean=0, orb=1, **W), dict(hf=(20, 24, 10), lean=-5, hn=(14, 2, 24), jaw=.6, orb=1.2), dict(hf=(16, 32, 11), hn=(10, 10, 27), lean=-8, nod=-10, py=0, orb=1.4), dict(hf=(15, 34, 11), jaw=.8), dict(hf=(32, -20, 8), staff=(.2, 1, 0), hn=(20, -22, 26), lean=18, bend=12, nod=-6, px=3, py=-10, jaw=1, orb=1.8, fn=(20, 0, 0, 2))], i, B)
    if a == 'raise': return keys([dict(hf=(24, 6, 8), orb=1, **W), dict(hf=(18, 28, 10), hn=(18, 6, 22), lean=-2, nod=-8, orb=1.2), dict(hf=(14, 40, 11), hn=(14, 2, 30), en=(-.6, -.8, .5), lean=-7, nod=-16, jaw=.8, orb=1.5, glow=1), dict(hf=(13, 43, 11), hn=(13, 5, 31), jaw=1, glow=1.5), dict(hf=(14, 42, 11), hn=(14, 3, 30), jaw=.8, glow=1.15), dict(hf=(24, 10, 8), hn=(20, -2, 18), lean=1, nod=-4, jaw=.4, orb=1, glow=0)], i, B)
    if a == 'point': return keys([dict(hn=(18, -4, 20), orb=1.2, **W), dict(hn=(4, 10, 24), en=(-.7, -.4, .8), twist=-14, lean=-2, orb=1.4), dict(hn=(49, -12, 10), en=(-.6, -.4, .8), twist=12, lean=10, px=3, py=-5, orb=1.5, grip=.05, jaw=.7), dict(hn=(50, -12, 10), orb=2.0, jaw=1, lean=11), dict(hn=(48, -11, 10), orb=1.6, lean=9, px=2), dict(hn=(28, -6, 14), orb=1, twist=2, lean=5, px=0, py=-3, jaw=.3)], i, B)
    return die_back(B, i, n, (31, 31), orb=0, lay=1)

# ---------------------------------------------------------------- the Alpha Wolf
@anim('werewolf_boss')
def werewolf_boss(a, i, n, B):
    cr = dict(py=-20, lean=34, bend=24, nod=-22, hn=(8, -46, 20), hf=(26, -44, 14), fn=(10, 0, 0, 7), ff=(-12, 0, 0, 5)); W = dict(fn=(14, 0, 0, 7), ff=(-16, 0, 0, 5))
    if a == 'stand': return stand(B, i, n, 1.8, 2.2, tail=i / n)
    if a == 'walk': return walk(B, i, n, 23, 10, 20, 13, 2.4, 9, tail=i / n)
    if a == 'swing': return dict(swing(B, i, n, 62, 1.1, grip=.08), tail=i / n)
    if a == 'pounce': return keys([cr, dict(py=-24, lean=38, px=-5, twist=-6, tail=.1), dict(py=2, px=6, lean=50, bend=12, nod=-26, hn=(34, -20, 30), hf=(58, 12, 12), en=(-.6, .1, 1), ef=(-.3, .3, 1), fn=(-36, 16, -50, 7), ff=(-28, 22, -46, 5), jaw=1, grip=.03, twist=4, tail=.3), dict(py=0, lean=56, hn=(42, -26, 24), hf=(58, -4, 10), fn=(-30, 20, -40, 7), ff=(-16, 24, -36, 5), tail=.5), dict(cr, px=2, hn=(30, -42, 14), hf=(36, -40, 10), fn=(20, 0, 0, 7), jaw=.7, en=(-1, 0, .6), ef=(-1, 0, .6), twist=0, tail=.7)], i, B)
    if a == 'howl':
        up = dict(lean=-4, bend=-8, nod=-44, hn=(-2, -38, 34), hf=(18, -36, 30), en=(-1, .1, .7), ef=(-.8, .1, .9), jaw=1.1, grip=.1, py=-6, **W)
        return keys([dict(lean=22, bend=22, nod=8, jaw=.3, py=-10, **W), dict(lean=8, bend=6, nod=-16, jaw=.6), dict(up), dict(up, nod=-47, py=-5, hn=(-4, -37, 35), jaw=1.25), dict(up, nod=-45, jaw=1.15), dict(lean=12, bend=12, nod=-12, jaw=.4, hn=(10, -42, 16), hf=(30, -36, 12))], i, dict(B, tail=i / n))
    if a == 'leap': return keys([cr, dict(py=-25, lean=40, px=-4, tail=.1), dict(py=0, lean=12, bend=4, nod=-14, hn=(-6, 44, 24), hf=(16, 46, 18), en=(-.5, .2, 1), ef=(-.4, .2, 1), fn=(-10, 18, -40, 7), ff=(-20, 10, -46, 5), jaw=.9, grip=.04, tail=.3), dict(lean=4, bend=-2, hn=(-20, 42, 28), hf=(0, 48, 20), fn=(8, 24, -20, 7), ff=(-8, 18, -34, 5), tail=.45), dict(lean=38, bend=20, px=6, nod=-22, hn=(54, -18, 8), hf=(50, -32, 8), en=(-.4, .5, .9), fn=(18, 12, -6, 7), ff=(-16, 14, -30, 5), jaw=1.1, tail=.6), dict(cr, px=3, hn=(26, -50, 10), hf=(34, -46, 8), fn=(21, 0, 0, 7), ff=(-18, 0, 0, 5), py=-25, jaw=.8, en=(-1, .2, .7), ef=(-1, .2, .7), tail=.8)], i, B)
    if a == 'blast':
        o = dict(lean=32, bend=22, nod=-26, px=6, py=-15, hn=(-16, -40, 30), hf=(4, -42, 26), en=(-1, .3, .6), ef=(-1, .3, .6), jaw=1.25, fn=(25, 0, 0, 7), ff=(-22, 0, 0, 5), grip=.1)
        return keys([dict(lean=12, bend=8, nod=-10, **W), dict(lean=-2, bend=-4, nod=-22, hn=(-6, -34, 30), hf=(16, -32, 26), jaw=.5, px=-4, py=-5), dict(lean=-6, bend=-8, nod=-26, px=-6, jaw=.7), o, dict(o, lean=33, nod=-28, px=7), dict(o, lean=31, nod=-25, jaw=1.1), dict(B, px=2, jaw=.5, **W)], i, dict(B, tail=i / n))
    return die_back(B, i, n, (28, 28), tail=.4, lay=1)

# ---------------------------------------------------------------- the Count
@anim('vampire_boss')
def vampire_boss(a, i, n, B):
    W = dict(fn=(15, 0, 0, 2), ff=(-13, 0, 0, 1)); out = dict(hn=(-8, 24, 44), hf=(26, 30, 26), en=(-.5, -.7, .8), ef=(-.5, -.7, .8), grip=.03)
    if a == 'stand': return stand(B, i, n, wings=.1 + .1 * S_(i / n))
    if a == 'walk': return walk(B, i, n, 15, 7, 7, 7, 1.3, 2, wings=.15)
    if a == 'talk': return talk(B, i, n, (14, 18, 8), wings=.1)
    if a == 'swing': return dict(swing(B, i, n, 54, 1, grip=.06), wings=seq([.2, .7, .9, 1.1, .8, .4], i))
    if a == 'jump': return keys([dict(py=-18, lean=20, bend=14, nod=-10, hn=(4, -38, 24), hf=(18, -36, 18), wings=.9, **W), dict(py=2, lean=10, bend=4, hn=(-10, -22, 36), hf=(10, -18, 32), fn=(-6, 16, -30, 2), ff=(-16, 10, -44, 1), wings=1.3, jaw=.6), dict(py=3, lean=16, hn=(22, -12, 32), hf=(38, 4, 20), fn=(-14, 20, -36, 2), ff=(4, 22, -20, 1), wings=.5, jaw=1)], i, B)
    if a == 'suck': u = i / n; return dict(B, lean=15, bend=16, nod=8 + 4 * S_(u), jaw=1 - .35 * (.5 + .5 * S_(u)), hn=(40, -13 + S_(u), 20), hf=(43, 3 + S_(u), 8), en=(-.5, -.3, 1), ef=(-.5, -.3, 1), grip=.45, px=1 + S_(u), py=-6, wings=.9 + .15 * S_(u), **W)
    if a == 'summon': return keys([dict(hn=(18, -6, 20), hf=(32, -4, 14), lean=8, bend=12, nod=4, wings=.3, **W), dict(hn=(2, 2, 40), hf=(28, 12, 22), en=(-.5, -.8, .7), ef=(-.5, -.8, .7), lean=0, bend=4, nod=-6, jaw=.5, wings=.8, grip=.1), dict(out, lean=-5, bend=-2, nod=-12, jaw=.8, wings=1.2), dict(out, lean=-7, bend=-3, nod=-14, jaw=1, wings=1.35), dict(out, hn=(-7, 28, 43), hf=(27, 34, 26), wings=1.25)], i, B)
    if a == 'laugh':
        if i in (0, 5): return dict(mix(B, out, .35), wings=.5, nod=-6, **W)
        u = (i - 1) / 4; return dict(B, **W, hn=(-4, 6 + 2 * S_(u), 44), hf=(26, 16 + 2 * S_(u), 26), en=(-.5, -.7, .8), ef=(-.5, -.7, .8), grip=.15, lean=-6, bend=-4 + 3 * S_(u), nod=-20 + 4 * S_(u), jaw=.75 + .35 * S_(u + .25), py=-2 + 1.6 * S_(u), wings=1 + .1 * S_(u))
    return die_front(B, i, n, (33, 33), 44, 55, deep=13, wings=.3)

def flip(P):
    """near and far side change places: a move written for the near hand, done with the far one"""
    Q = dict(P); [Q.update({a: P[b], b: P[a]}) for a, b in (('hn', 'hf'), ('fn', 'ff')) if a in P and b in P]; Q['en'], Q['ef'] = P.get('ef', Rig.D['ef']), P.get('en', Rig.D['en']); Q['twist'] = -P.get('twist', 0); return Q
def climb(B, i, n, high, R, **more):
    """out of the floor: first the hands, they push, then the rest. sink = how deep he still is"""
    t = i / (n - 1); u = ease((t - .12) / .8); k = ease(t / .25) * (1 - ease((t - .78) / .22)); up = ease(t / .3) * (1 - ease((t - .3) / .4)); s = high * (1 - u) * (1 - .10 * up)
    return dict(B, sink=s + .01 if t < 1 else 0, lean=B['lean'] + 14 * k, nod=B['nod'] - 10 * k, twist=7 * math.sin(t * 15) * k, hn=lerp(B['hn'], (.34 * R, .62 * R - 1.15 * R * ease((t - .1) / .55), .30 * R), k), hf=lerp(B['hf'], (.5 * R, .70 * R - 1.15 * R * ease((t - .18) / .55), .22 * R), k), grip=.1 + .3 * (1 - k), jaw=.9 if .55 < t < .95 else .5, sway=t, **more)

# ---------------------------------------------------------------- the Professor's Monster. off = his right hand is gone, rip = how far it is pulled off, held = it is in his other hand
@anim('frank')
def frank(a, i, n, B):
    if a.endswith('_h'): B = dict(B, off=1); a = a[:-2]
    o = B.get('off'); W = dict(fn=(18, 0, 0, 6), ff=(-18, 0, 0, 5))
    if a == 'stand': return stand(B, i, n, 1.6, 2)
    if a == 'walk': return walk(B, i, n, 18, 6, 12, 9, 2, 3)
    if a == 'talk': return talk(B, i, n, (20, 26, 10))
    if a == 'swing':
        if not o: return swing(B, i, n, 82, .95, grip=.95)
        F = flip(B); return flip(swing(F, i, n, 82, .95, up=(-8, 60, 30), hit=(74, -14, 2), low=(46, -58, -6), grip=.95))
    if a == 'brace': return keys([dict(lean=6, **W), dict(lean=-2, bend=8, px=-5, twist=-10, py=-3, hn=(4, -50, 30), hf=(20, -44, 22), jaw=.7), dict(lean=-5, px=-7, twist=-14, grip=.9), dict(lean=20, bend=24, px=-4, py=-16, twist=8, nod=-18, hn=(14, -48, 24), hf=(36, -44, 16), fn=(24, 0, 0, 6), ff=(-26, 0, 0, 5)), dict(lean=28, bend=26, py=-20, px=-5, nod=-26, jaw=1), dict(lean=31, bend=27, py=-21, px=-6, nod=-28, twist=10)], i, dict(B, grip=.8))
    if a == 'charge': u = i / n; return dict(B, lean=32, bend=24, nod=-28, jaw=1, grip=.95, py=-13 - 4 * C_(2 * u), twist=-17 * C_(u), fn=step(u, 33, 17, 4), ff=step(u + .5, 33, 17, 3), hn=(4 - 34 * C_(u), -48 + 12 * abs(S_(u / 2)), 18), hf=(14 + 34 * C_(u), -46 + 10 * abs(C_(u / 2)), 14), en=(-1, .1, .6), ef=(-1, .1, .6), sway=u)
    if a == 'rip':
        g = dict(grab=1, grip=.55)
        K = [dict(hn=(30, -50, 14), hf=(38, -50, -4), **W), dict(hn=(40, -46, 14), nod=10, lean=12, **g), dict(hn=(42, -44, 14), jaw=.8, twist=-4), dict(hn=(39, -43, 15), rip=2, twist=-8, lean=9, nod=6), dict(hn=(42, -45, 14), rip=3.5, twist=-2, lean=13, nod=12), dict(hn=(38, -41, 16), rip=6, twist=-11, lean=7, nod=2, jaw=1), dict(hn=(35, -39, 17), rip=10, twist=-15, lean=4, nod=-4),
             dict(grab=0, rip=0, off=1, held=1, hn=(12, -44, 24), hf=(44, 16, 20), ef=(-.5, -.4, .9), twist=6, lean=2, nod=-10, grip=.8), dict(hf=(20, 58, 24), twist=14, lean=-5, nod=-14, jaw=1, px=-4), dict(hf=(12, 62, 26), twist=18, lean=-8, px=-6), dict(hf=(9, 62, 26), twist=20, lean=-9, px=-7),
             dict(held=0, hf=(74, 4, 4), ef=(-.5, .4, .9), twist=-20, lean=24, px=8, py=-10, hn=(-14, -40, 28), ff=(26, 0, 0, 5), fn=(-20, 0, 0, 6), grip=.1), dict(hf=(62, -34, -2), lean=28, twist=-24, py=-12), dict(hf=(44, -50, 4), lean=18, twist=-10, px=3, py=-7, jaw=.6), dict({k: B[k] for k in B}, off=1, grip=.4)]
        q = keys(K, i, dict(B, rip=0, off=0, held=0, grab=0)); q['off'], q['held'], q['grab'] = (round(q[k]) for k in ('off', 'held', 'grab')); return q
    return die_back(B, i, n, (31, 31), 6, 17)

# the hand on its own: f = how each finger stands (reach, lift of its tip) from the thumb to the little one, up = height of the knuckles, tilt = the wrist goes up, roll
@anim('frankhand')
def frankhand(a, i, n, B):
    u = i / n; R = [(0, 0)] * 5; b = dict(up=21, tilt=16, roll=0, f=R, x=0, lie=0)
    if a == 'stand': return dict(b, up=21 + .9 * S_(u), tilt=16 + 1.5 * S_(u), f=[(0, 0), (0, 0), (0, 3 * max(0, S_(u))), (0, 3 * max(0, -S_(u))), (0, 0)])
    if a == 'walk': return dict(b, up=21 + 1.4 * S_(2 * u), tilt=15 + 3 * S_(2 * u), roll=4 * S_(u), f=[(7 * C_(u + p), 8 * max(0, S_(u + p))) for p in (.3, 0, .5, .25, .75)])
    if a == 'jump': return keys([dict(up=16, tilt=8), dict(up=11, tilt=2, x=-4, f=[(-3, 0)] * 5), dict(up=34, tilt=-38, x=0, f=[(2, 8), (10, 10), (12, 12), (12, 10), (8, 8)], fly=1), dict(up=32, tilt=-20, f=[(4, 14), (14, 16), (16, 18), (16, 16), (12, 14)]), dict(up=30, tilt=12, f=[(4, 8), (12, 4), (14, 4), (14, 4), (10, 4)]), dict(up=24, tilt=34, f=[(2, 2), (4, -2), (5, -2), (5, -2), (3, -2)])], i, dict(b, fly=0))
    if a == 'hold': return dict(b, up=27 + 1.2 * S_(u), tilt=30 + 2 * S_(u), curl=.8 + .12 * S_(u), fly=1)
    if a == 'drained': return dict(b, up=[18, 16, 11, 9][i], tilt=[10, 6, 2, 0][i], f=[(4 * i, 0)] * 5, pale=i / 3)
    t = [0, .1, .22, .36, .5, .64, .8, .92, .97, 1][i]; return dict(b, up=21 + 16 * math.sin(math.pi * min(1, t * 1.7)) - 11 * t, roll=180 * ease(t * 1.5), tilt=16 - 14 * t, curl=.25 + .55 * ease((t - .5) * 2) + (.12 if i == 7 else 0), fly=1, lie=t)

# ---------------------------------------------------------------- Jack the Reaper. bomb = a small pumpkin in his hand, gone = his right arm is on its way (the game draws it)
@anim('jack')
def jack(a, i, n, B):
    W = dict(fn=(18, 0, 0, 5), ff=(-17, 0, 0, 3))
    if a == 'stand': return stand(B, i, n, 1.6, 2)
    if a == 'walk': return walk(B, i, n, 22, 9, 12, 9, 2, 4)
    if a == 'talk': return talk(B, i, n, (8, 16, 10))
    if a == 'swing': return swing(B, i, n, 70, 1, up=(-34, 30, 34), hit=(60, -12, 4), low=(32, -52, -6), grip=.06)
    if a == 'reach': return keys([dict(hn=(-8, -8, 34), en=(-.8, .2, .8), twist=-12, lean=5, **W), dict(hn=(-20, -2, 36), twist=-24, lean=1, px=-5, jaw=.7), dict(hn=(54, -33, 2), en=(-.5, .5, .8), gone=1, twist=24, lean=24, px=8, py=-13, jaw=1, fn=(30, 0, 0, 5), ff=(-22, 0, 0, 3), hf=(-34, -34, 16)), dict(twist=26, lean=26, px=9), dict(hn=(40, -26, 12), gone=0, twist=10, lean=16, px=3, py=-9, jaw=.5, fn=(18, 0, 0, 5))], i, B)
    if a == 'bomb': return dict(keys([dict(hn=(-22, -40, 22), en=(-.9, .2, .8), twist=-10, lean=14, **W), dict(hn=(-24, -38, 20), twist=-14, lean=16, nod=4), dict(hn=(-4, 0, 40), en=(-.6, -.6, .8), bomb=1, twist=-12, lean=4, nod=-4, jaw=.7), dict(hn=(-22, 30, 40), en=(-.7, 0, .9), twist=-26, lean=-4, px=-6, jaw=1), dict(hn=(64, 4, 10), en=(-.5, .4, .9), bomb=0, twist=22, lean=24, px=8, py=-13, fn=(30, 0, 0, 5), ff=(-22, 0, 0, 3)), dict(hn=(32, -42, 8), twist=12, lean=18, px=3, py=-9, jaw=.5, fn=(18, 0, 0, 5))], i, dict(B, bomb=0)), grip=.3 if i < 1.5 else .04)
    if a == 'claws': o = dict(hn=(-14, 18, 54), hf=(40, 20, 44), en=(-.5, -.6, .9), ef=(-.5, -.6, .9), lean=-2, bend=4, nod=-16, jaw=1, py=-10, **W); return keys([dict(hn=(16, -26, 34), hf=(46, -20, 20), lean=14, py=-10, **W), o, dict(o, hn=(-16, 22, 53), hf=(40, 24, 44), lean=-4), dict(o, hn=(-12, 15, 55), hf=(42, 17, 45), nod=-13, py=-11)], i, dict(B, grip=.05))
    if a == 'sweep': u = i / n; return dict(B, lean=38, bend=20, nod=-28, jaw=1, grip=.05, py=-17 - 3 * C_(2 * u), twist=-14 * C_(u), fn=step(u, 36, 16, 5), ff=step(u + .5, 36, 16, 3), hn=(40 - 14 * C_(u), -34 - 5 * S_(u), 22), hf=(50 + 12 * C_(u), -28 + 5 * S_(u), 16), en=(-.5, .5, .9), ef=(-.5, .5, .9), sway=u)
    return die_back(B, i, n, (35, 35), 4, 12)

# ---------------------------------------------------------------- the Shinigami. sw = his swords are in his hands, spin = he turns round himself
@anim('shinigami')
def shinigami(a, i, n, B):
    u = i / n; W = dict(fn=(16, 0, 0, 1), ff=(-13, 0, 0, 1)); B = dict(B, sw=1)
    if a == 'stand': return stand(dict(B, fly=.06 + .06 * S_(u)), i, n, 1.8, 1.4)
    if a == 'walk': return dict(stand(B, i, n, 2.4, 1.6), lean=11, px=0, fly=.55 + .12 * S_(u), hn=add(B['hn'], (-8, 2 * S_(u), 4)), hf=add(B['hf'], (-4, 2 * S_(u + .2), 2)), wn=(.72, -.95, .2), wf=(.85, -.8, 0))
    if a == 'talk': return talk(B, i, n, (6, 8, 4), fly=.05)
    if a == 'swing':
        up = dict(hn=(-20, 26, 24), en=(-.6, .1, .9), wn=(-.95, .5, .2), twist=-24, lean=-2, px=-4, jaw=.7, hf=(26, -28, 12), **W)
        return keys([dict(hn=(4, -18, 24), wn=(.3, -.9, .3), twist=-8), dict(hn=(-14, 4, 28), wn=(-.9, -.1, .3), twist=-16, lean=1, **W), up, dict(up, twist=-27, lean=-4), dict(up, twist=-28, lean=-5, hn=(-21, 27, 24)), dict(up, twist=-30, lean=-5, hn=(-22, 27, 24), jaw=1), dict(hn=(45, 2, 6), en=(-.5, .5, .9), wn=(1, .22, -.1), twist=20, lean=19, px=8, py=-6, jaw=1, fly=.9, fn=(24, 0, 0, 1), ff=(-18, 0, 0, 1)), dict(hn=(32, -34, -4), wn=(.62, -1, -.2), twist=28, lean=23, px=10, py=-8, fly=.7), dict(hn=(30, -36, -3), twist=27, lean=21, jaw=.6, fly=.4), dict(hn=(22, -32, 7), wn=(.8, -.85, 0), twist=12, lean=12, px=5, py=-3, fly=.2), dict({k: B[k] for k in B}, px=1, twist=3, fly=.1)], i, B)
    if a == 'ready': return keys([dict(hn=(4, -28, 18), **W), dict(hn=(-8, -24, 24), hf=(16, -26, 18), wn=(-.2, -1, .2), wf=(.5, -.9, .1), twist=-10, lean=8), dict(hn=(-20, -18, 26), hf=(2, -24, 24), wn=(-1, -.35, .2), wf=(-.5, -.9, .2), twist=-20, lean=14, bend=10, py=-5), dict(hn=(-25, -14, 27), hf=(-6, -20, 26), wn=(-1, .0, .15), wf=(-1, -.3, .2), twist=-27, lean=18, py=-8, jaw=.6), dict(twist=-29, lean=19, py=-9), dict(twist=-30, lean=20, py=-10, jaw=1)], i, B)
    if a == 'flurry':      # left and right in turn, without a pause
        hi, mid, lo = dict(h=(-8, 32, 24), w=(-.5, .95, .2)), dict(h=(46, 0, 6), w=(1, .15, 0)), dict(h=(26, -38, 2), w=(.55, -1, 0)); back = dict(h=(0, -4, 32), w=(-.3, -.2, 1))
        seq_ = [lo, lo, back, hi, hi, hi, mid, lo]; at_ = lambda x: {k: lerp(seq_[int(x) % 8][k], seq_[(int(x) + 1) % 8][k], x % 1) for k in 'hw'}; q, z = at_(i % 8), at_((i + 4) % 8); return dict(B, lean=21, bend=10, nod=-16, jaw=1, px=5, py=-7 + 1.5 * S_(2 * u), fly=.8 + .15 * S_(2 * u), twist=22 * C_(u + .2), hn=q['h'], wn=q['w'], hf=add(z['h'], (4, 0, 0)), wf=z['w'], en=(-.5, .1, .9), ef=(-.5, .1, .9), fn=(20, 0, 0, 1), ff=(-16, 0, 0, 1), sway=u)
    if a == 'whirl': return dict(B, lean=10, bend=4, nod=-10, jaw=1, py=2 + S_(2 * u), fly=.5, spin=360 * u, hn=(4, -4, 46), hf=(4, -2, 46), en=(-.8, 0, .5), ef=(-.8, 0, .5), wn=(.15, .06, 1), wf=(.15, .1, -1), sway=u)
    if a == 'toss': return keys([dict(lean=12, bend=12, py=-4, **W), dict(lean=21, bend=18, py=-10, hn=(10, -38, 14), hf=(26, -34, 10), wn=(.9, -.4, .1), wf=(.95, -.25, 0), nod=6), dict(lean=24, py=-12), dict(lean=-4, bend=-2, nod=-22, py=2, hn=(4, 40, 24), hf=(18, 42, 18), en=(-.6, -.3, .8), ef=(-.6, -.3, .8), wn=(.1, 1, .05), wf=(.2, 1, 0), jaw=1, fly=.3), dict(sw=0, hn=(-2, 24, 38), hf=(24, 28, 32), lean=-5, grip=.04), dict(hn=(-4, 18, 42), hf=(26, 22, 34), lean=-3, nod=-16)], i, B)
    if a == 'rain': return dict(B, sw=0, hn=(-4, 18 + 3 * S_(u), 42), hf=(26, 22 + 3 * S_(u + .25), 34), en=(-.5, -.7, .8), ef=(-.5, -.7, .8), lean=-3, nod=-16 + 2 * S_(u), jaw=.8, grip=.06 + .05 * S_(2 * u), fly=.12 + .08 * S_(u), py=S_(u), **W)
    if a == 'climb': return climb(dict(B, sw=0, grip=.2), i, n, 172, 52, fly=.25)
    return die_back(B, i, n, (31, 31), 4, 12)

# ---------------------------------------------------------------- the Drowned Dreamer. reach = his tentacles stand out
@anim('abyss_boss')
def abyss_boss(a, i, n, B):
    W = dict(fn=(17, 0, 0, 6), ff=(-17, 0, 0, 5)); up = dict(hn=(-18, 34, 54), hf=(44, 40, 40), en=(-.5, -.6, .9), ef=(-.5, -.6, .9), grip=.05)
    if a == 'stand': return stand(B, i, n, 1.8, 2.2, reach=.05)
    if a == 'walk': return walk(B, i, n, 17, 7, 12, 9, 2, 4, reach=.08)
    if a == 'talk': return talk(B, i, n, (10, 20, 8), reach=.18 + .14 * S_(i / n))
    if a == 'swing': return dict(swing(B, i, n, 75, 1, grip=.08), reach=seq([.1, .3, .45, .8, .6, .2], i))
    if a == 'range': return keys([dict(up, lean=2, hn=(-4, 6, 50), hf=(44, 8, 36), reach=.3, **W), dict(up, lean=-6, bend=6, px=-5, reach=.6, nod=-8), dict(up, lean=-8, hn=(-21, 37, 53), px=-6, reach=.8), dict(hn=(58, -14, 22), hf=(66, -4, 14), en=(-.5, .3, 1), ef=(-.5, .3, 1), lean=26, bend=18, px=8, py=-13, nod=-12, reach=1, fn=(28, 0, 0, 6), ff=(-20, 0, 0, 5)), dict(hn=(48, -28, 20), hf=(58, -18, 14), lean=22, px=5, reach=.6, py=-11)], i, B)
    if a == 'slam': return keys([dict(up, hn=(4, 10, 46), lean=4, reach=.3, **W), dict(up, hn=(-10, 54, 40), hf=(30, 58, 30), lean=-7, bend=2, px=-5, nod=-10, reach=.6), dict(up, hn=(-14, 56, 40), hf=(26, 60, 30), lean=-10, bend=0, px=-7, nod=-12, py=-2, reach=.8), dict(hn=(40, -58, 20), hf=(50, -54, 12), en=(-.6, .4, .9), ef=(-.6, .4, .9), lean=34, bend=26, nod=-28, px=4, py=-25, grip=.2, reach=.9, fn=(24, 0, 0, 7), ff=(-22, 0, 0, 6)), dict(py=-27, lean=35, reach=.7), dict(hn=(28, -56, 18), hf=(44, -46, 12), lean=20, bend=22, nod=-10, px=1, py=-12, reach=.25)], i, B)
    if a == 'rain': u = (i - 2) / 4; return keys([dict(up, hn=(8, -8, 44), hf=(46, -4, 30), lean=10, reach=.2, **W), dict(up, hn=(-6, 18, 52), hf=(46, 22, 38), lean=0, nod=-8, reach=.5)], i, B) if i < 2 else dict(B, **W, **{**up, 'hn': (-18, 36 + 3 * S_(u), 54), 'hf': (42, 42 + 3 * S_(u + .25), 40)}, lean=-7, bend=6, nod=-16 + 2 * S_(u), reach=.85 + .15 * S_(u), jaw=1)
    return die_front(B, i, n, (30, 30), 56, 77, deep=21, reach=.1)

# ---------------------------------------------------------------- the Infernal Drake. nk = three points of his neck, ht = where his head points, flap = his wings (1 = spread back, -2 = high). In the rows aim0 .. aim8 his open mouth points 8, 16 .. 72 degrees down, the beam of fire starts there
@anim('dragon_boss')
def dragon_boss(a, i, n, B):
    u = i / n; flat = lambda N: tuple(c for q in N for c in q); nk = flat(B['nk']); B = dict(B, nk=nk); W = dict(fn=(26, 0, 0, 12), ff=(-22, 0, 0, 8)); nod_ = lambda k: add(nk, (.4 * k, .3 * k, 1.0 * k, .8 * k, 1.6 * k, 1.5 * k)); air = dict(fn=(-20, 10, -42, 10), ff=(6, 18, -36, 8), air=1)
    if a == 'stand': return dict(stand(B, i, n, 2, 2.4), nk=nod_(S_(u - .1)), ht=B['ht'] - 1.5 * S_(u - .2), flap=.25 * S_(u), jaw=.45 + .08 * S_(u))
    if a == 'walk': return dict(walk(B, i, n, 26, 11, 13, 7, 3, 4), nk=nod_(1.2 * S_(2 * u)), flap=.3 * S_(2 * u))
    if a == 'talk': return dict(talk(B, i, n, (12, 18, 8)), nk=nod_(1.5 * S_(u)), flap=.2 * S_(u))
    if a == 'swing':
        j = seq([1, 2, 3, 4, 5, 6, 7, 9, 10], i); q = seq([.5, 1, 1, 1, 1, -1.2, -1.4, -.6, 0], i); return dict(swing(B, j, 11, 76, .8, up=(-34, 34, 44), hit=(66, -14, 8), low=(44, -54, 0), grip=.06), nk=add(nk, (-6 * q, 3 * q, -10 * q, 5 * q, -13 * q, 7 * q)), ht=B['ht'] + 5 * q, flap=.5 * q)
    cr = dict(py=-34, lean=18, bend=16, hn=(28, -40, 14), hf=(42, -34, 10), nk=(18, 20, 32, 40, 54, 48), ht=-8, flap=-1, **W)
    if a == 'jump': return keys([dict(cr, py=-22, flap=-.5), dict(cr, flap=-2, jaw=.7), dict(py=4, lean=2, bend=4, hn=(10, -44, 26), hf=(26, -42, 20), nk=(14, 26, 20, 54, 36, 74), ht=4, flap=1.4, jaw=.9, **air), dict(py=2, lean=6, flap=-.6, ht=-6, **air), dict(py=2, lean=12, hn=(26, -8, 34), hf=(44, -12, 28), nk=(18, 22, 34, 44, 56, 54), ht=-26, flap=-2.4, jaw=1, grip=.05, fn=(20, 14, 10, 12), ff=(-2, 12, -14, 8), air=1), dict(cr, py=-42, lean=26, nk=(20, 14, 42, 26, 68, 28), ht=-8, hn=(34, -58, 14), hf=(50, -54, 10), flap=.9, jaw=1.1, air=0), dict(cr, py=-22, flap=.3, jaw=.6)], i, B)
    if a == 'range':
        back = dict(lean=-6, bend=-4, nk=(10, 27, 6, 56, 16, 80), ht=12, hn=(4, -34, 40), hf=(30, -30, 32), px=-6, jaw=.5, flap=-.8, grip=.1, **W); low = dict(lean=24, bend=18, py=-22, nk=(20, 16, 42, 30, 68, 36), ht=-4, hn=(26, -46, 24), hf=(46, -40, 20), px=4, jaw=.8, flap=-.3, **W)
        return keys([dict(mix(B, back, .5)), back, mix(back, low, .6), low, dict(low, px=2, jaw=1), dict(low, lean=30, py=-26, px=8, nk=(22, 13, 47, 22, 76, 24), ht=0, jaw=1.3, flap=.9), dict(low, lean=28, py=-25, px=7, nk=(22, 14, 46, 24, 74, 26), jaw=1.05, flap=.6), dict(mix(B, low, .45), flap=.1)], i, B)
    if a == 'stomp':
        up = dict(lean=-8, bend=-4, px=-7, py=-4, nk=(10, 27, 10, 56, 24, 78), ht=6, hn=(-14, 30, 50), hf=(36, 34, 42), en=(-.5, -.3, .9), ef=(-.5, -.3, .9), grip=.06, jaw=.8, flap=-1.2, **W); dn = dict(lean=32, bend=24, py=-44, px=2, nk=(20, 14, 40, 26, 64, 28), ht=-12, hn=(38, -58, 20), hf=(50, -52, 16), en=(-.6, .4, .9), ef=(-.6, .4, .9), grip=.15, jaw=1.15, flap=.9, **W)
        return keys([mix(B, up, .4), mix(B, up, .8), up, dict(up, lean=-10, px=-8, flap=-1.6), dict(up, lean=-11, px=-9, hn=(-16, 33, 50), hf=(34, 37, 42), flap=-1.8, jaw=1), dn, dict(dn, py=-46, lean=33), dict(dn, py=-40, jaw=.8, flap=.4), mix(B, dn, .4)], i, B)
    if a == 'roar': o = dict(lean=-4, bend=-4, px=-4, nk=(12, 27, 18, 56, 36, 80), ht=14, hn=(-4, -28, 46), hf=(36, -24, 38), en=(-.7, .1, .9), ef=(-.7, .1, .9), grip=.06, jaw=1.2, flap=-1.2, **W); return keys([dict(lean=16, bend=14, py=-14, nk=(18, 20, 34, 42, 56, 50), ht=-16, jaw=.3, flap=.3, **W), mix(B, o, .7), o, dict(o, ht=17, jaw=1.35, flap=-1.5, px=-5)], i, B)
    if a[:3] == 'aim':
        d = 8 + 8 * int(a[3]); k = (d - 8) / 64; down = math.degrees(math.atan(.79 * math.tan(math.radians(d)))); w = S_(u)
        return dict(B, lean=8 + 8 * k, bend=8 + 6 * k, py=3 - 2.5 * C_(u), nk=(lerp(14, 20, k), 26, lerp(28, 38, k), lerp(50, 54, k), lerp(52, 66, k), lerp(66, 52, k)), ht=16 - down, jaw=1.15, hn=(8 + 4 * k, -36 - 2 * w, 34), hf=(32 + 4 * k, -32 - 2 * w, 28), grip=.1, flap=-.7 - 1.7 * w, fn=(-22, 10 + 1.5 * C_(u - .15), -42, 10), ff=(4, 18 + 1.5 * C_(u - .15), -36, 8), air=1, sway=u)
    t = ease(i / (n - 1) * 1.25); return dict(die_front(B, i, n, (45, 45), 76, 76, deep=34), nk=lerp(nk, (26, 4, 50, -8, 78, -16), t), ht=-12 + 10 * t, flap=lerp(0, -3.2, t), twist=0)

# ---------------------------------------------------------------- the Fallen Deity. zap = a bolt of lightning in his right hand, orb = lightning gathers round his left
@anim('god')
def god(a, i, n, B):
    u = i / n; W = dict(fn=(28, 0, 0, 10), ff=(-27, 0, 0, 8)); B = dict(B, zap=0)
    if a == 'stand': return stand(B, i, n, 2.4, 3)
    if a == 'walk': return walk(B, i, n, 25, 10, 18, 8, 3, 3)
    if a == 'talk': return talk(B, i, n, (20, 40, 14))
    if a == 'swing': return swing(B, i, n, 116, 1, up=(-52, 54, 50), hit=(96, -24, 8), low=(58, -92, -4), grip=.95)
    if a == 'swing2': return flip(swing(flip(B), i, n, 116, 1, up=(-22, 84, 44), hit=(96, -20, 8), low=(62, -90, 0), grip=.95))
    if a == 'call':
        up = dict(hf=(38, 92, 40), ef=(-.5, .2, 1), orb=1, lean=-5, bend=2, nod=-10, px=-4, hn=(4, -84, 46), grip=.3, jaw=.6, twist=6, **W)
        return keys([dict(hf=(74, 20, 30), ef=(-.4, -.4, 1), orb=.5, grip=.3, **W), up, dict(up, orb=1.35, jaw=.9, hf=(37, 94, 40)), dict(up, orb=1.15, jaw=1, hf=(39, 91, 40)), dict(hf=(98, -42, 10), ef=(-.5, .4, .9), orb=.7, lean=26, bend=18, px=8, py=-18, twist=-18, nod=-10, jaw=1, hn=(-20, -80, 44)), dict(hf=(70, -74, 14), orb=0, lean=15, bend=14, px=3, py=-10, twist=-6, jaw=.4, hn=(8, -92, 24))], i, dict(B, orb=0))
    if a == 'bolt':
        b = dict(zap=1, hn=(-22, 66, 62), hf=(84, 10, 20), en=(-.3, -.6, 1), ef=(-.4, .2, 1), lean=-4, bend=2, twist=-10, px=-6, jaw=.8, py=-10, grip=.7, **W)
        return keys([dict(zap=1, hn=(20, -44, 50), en=(-.7, -.2, .9), lean=8, twist=-4, **W), b, dict(b, hn=(-25, 68, 62), lean=-6, twist=-13), dict(b, hn=(-23, 66, 62), lean=-5, twist=-11, jaw=1), dict(b, hn=(-32, 70, 60), lean=-9, twist=-18, px=-9, hf=(88, 16, 18)), dict(zap=0, hn=(104, -8, 14), en=(-.4, .5, .9), hf=(10, -80, 44), lean=25, bend=18, twist=22, px=11, py=-20, grip=.05, jaw=1, nod=-10, fn=(38, 0, 0, 10), ff=(-32, 0, 0, 8)), dict(hn=(72, -72, 2), lean=30, twist=28, px=12, py=-23), dict(hn=(34, -90, 12), lean=15, bend=14, twist=8, px=4, py=-10, grip=.5, jaw=.4, nod=-4, fn=(14, 0, 0, 10), ff=(-10, 0, 0, 8))], i, B)
    if a == 'fury':
        o = dict(hn=(-52, 22, 78), hf=(66, 46, 54), en=(-.5, -.5, .9), ef=(-.5, -.5, .9), grip=.95, jaw=1, lean=-7, bend=-2, nod=-14, px=-4, py=-10, **W)
        if i < 2: return keys([dict(hn=(40, -46, 42), hf=(64, -40, 30), grip=.95, lean=18, bend=18, nod=6, py=-14, **W), mix(B, o, .8)], i, B)
        v = (i - 2) / 4; return dict(B, **{**o, 'hn': (-52, 22 + 4 * S_(v), 78), 'hf': (66, 46 + 4 * S_(v), 54), 'nod': -14 + 3 * S_(v), 'jaw': .9 + .15 * S_(2 * v), 'py': -10 + 1.5 * S_(v)})
    if a == 'lift':
        o = dict(hn=(-34, 74, 72), hf=(52, 84, 56), en=(-.5, -.5, .9), ef=(-.5, -.5, .9), grip=.08, jaw=.9, lean=-6, bend=-2, nod=-16, py=-7, px=-3, **W)
        if i < 2: return keys([dict(hn=(34, -66, 40), hf=(60, -60, 30), grip=.2, lean=18, bend=18, py=-16, **W), dict(o, hn=(-14, 20, 74), hf=(64, 26, 56), lean=2, bend=4, nod=-8, jaw=.6)], i, B)
        v = (i - 2) / 4; return dict(B, **{**o, 'hn': (-34, 74 + 5 * S_(v), 72), 'hf': (52, 84 + 5 * S_(v), 56), 'nod': -16 + 2 * S_(v), 'py': -7 + 1.5 * S_(v)})
    if a == 'land': k = dict(py=-46, lean=34, bend=26, nod=-20, px=-2, fn=(42, 0, 0, 12), ff=(-36, 4, -58, 8), hn=(38, -92, 24), hf=(58, -62, 40), en=(-.6, .4, .9), grip=.95, jaw=.5); return keys([k, dict(k, py=-49, lean=37, bend=28, nod=-12, jaw=.3), dict(k, py=-45, lean=32, nod=-24), dict(mix(B, k, .45), ff=(-24, 0, 0, 8), jaw=.6)], i, B)
    return die_front(B, i, n, (45, 45), 100, 122, ank=10, deep=42)

# ---------------------------------------------------------------- the Swamp Witch on her broom. cast = her clothes in the wind, free = her right hand is off the broom, flask, spell = what it holds, pot = the cauldron in both hands (x, y of its middle seen from her seat, how far it is tipped, how full)
@anim('witch')
def witch(a, i, n, B):
    u = i / n; B = dict(B, free=0, flask=0, spell=0, pot=None, py=B['py'] + 1.6 * S_(u) if n == 8 and a != 'pour' else B['py'])
    fly = lambda p: dict(p, fn=add(p['fn'], (0, p['py'] - 20, 0)), ff=add(p['ff'], (0, p['py'] - 20, 0)))      # her feet hang on the broom with her
    if a == 'stand': return fly(dict(B, bend=B['bend'] + 1.5 * S_(u - .1), nod=B['nod'] - 2 * S_(u - .2), cast=.12 + .12 * S_(u - .2), sway=u))
    if a == 'walk': return fly(dict(B, lean=24, bend=26, nod=-12, cast=.6 + .15 * S_(2 * u), sway=u))
    if a == 'talk': return fly(dict(B, jaw=[.2, .9, .45, 1, .3, .7, .15, .6][i % 8], nod=B['nod'] - 5 * S_(u), turn=B['turn'] + 3 * S_(u), cast=.1, sway=u))
    if a == 'laugh': return fly(dict(B, lean=6 + 2 * S_(2 * u), bend=12 + 4 * S_(2 * u), nod=-20 + 5 * S_(2 * u), jaw=.75 + .35 * S_(2 * u + .25), cast=.25 + .1 * S_(u), sway=u))
    if a == 'dive': return fly(dict(B, lean=42, bend=26, nod=-34, jaw=1 + .1 * S_(u), cast=1.3 + .25 * S_(u), py=20 + .8 * S_(u), sway=u))
    if a == 'throw':
        b = dict(free=1, flask=1, hn=(-20, 15, 34), en=(-.6, -.2, 1), lean=4, bend=12, nod=-10, jaw=.8, twist=-16, cast=.3, grip=.5)
        return keys([dict(free=1, flask=1, hn=(8, -12, 24), en=(-.8, .1, .9), twist=-4, grip=.5), dict(b, hn=(-10, 4, 32), twist=-10, lean=9), b, dict(b, lean=2, twist=-19), dict(b, lean=1, twist=-21, hn=(-22, 17, 33), jaw=1), dict(flask=0, hn=(42, -4, 10), en=(-.5, .4, .9), lean=27, bend=24, twist=20, jaw=1, nod=-14, grip=.05), dict(hn=(34, -22, 2), lean=30, twist=24), dict(hn=(24, -24, 8), lean=22, twist=10, jaw=.7, grip=.3), dict({k: B[k] for k in B}, free=1, hn=(20, -22, 6), grip=.6)], i, B)
    if a == 'cast':
        b = dict(free=1, spell=1, hn=(38, -12, 22), en=(-.6, -.1, 1), lean=10, bend=16, nod=-10, jaw=.7, twist=8, grip=.25, cast=.35)
        if i < 4: return keys([dict(free=1, hn=(16, -16, 14), grip=.4), dict(free=1, spell=.4, hn=(4, -4, 30), en=(-.7, -.2, 1), twist=-8, lean=8, jaw=.5, cast=.2), dict(b, hn=(26, -8, 28), spell=.7, twist=2), b], i, B)
        v = (i - 4) / 4; return dict(B, **{**b, 'spell': 1 + .3 * S_(v), 'hn': (38 + S_(v), -12 + 1.5 * S_(v + .25), 22), 'jaw': .8 + .2 * S_(v)}, sway=v)
    if a == 'pour':
        v = (i - 4) / 4; L = [dict(pot=(18, 0, 0, .3), lean=18, bend=26), dict(pot=(26, 7, 0, 1), lean=14, bend=22, jaw=.6), dict(pot=(32, 15, 8, 1), lean=8, bend=16, nod=-6, jaw=.8), dict(pot=(34, 15, 38, 1), lean=12, bend=18, nod=-4, jaw=1)]
        return dict(B, free=1, jaw=B['jaw']) | L[i] if i < 4 else dict(B, free=1, pot=(35, 14, 82, 1), lean=15 + 1.2 * S_(v), bend=20, nod=-4 + 2 * S_(v), jaw=.85 + .25 * S_(2 * v), cast=.35 + .12 * S_(v), sway=v)
    d = i / (n - 1); l = ease((d - .12) / .6); q = ease(d / .12); z = dict(B, rot=96 * l, rx=10 * l, lean=B['lean'] - 24 * q, bend=B['bend'] - 20 * q, nod=-16 * q + 8 * l, py=B['py'] * (1 - l) - 2 * l + 2.5 * S_(.5 * max(0, min(1, (d - .72) / .2))), px=-4 - 4 * l, ry=-22 * l, free=1, drop=l, hn=lerp(B['hn'], (6, -24, 30), q), hf=lerp(B['hf'], (16, -18, 26), q), en=(-.8, -.2, .8), ef=(-.8, -.2, .8), jaw=max(.3, 1 - .7 * l), grip=.15 + .2 * l, cast=.5 * (1 - l), fn=lerp(B['fn'], (6, 3, 4, 3), l), ff=lerp(B['ff'], (0, 10, 2, 2), l), dead=d)
    return z

# ---------------------------------------------------------------- the Betrayed Baron. bare = without his shield, lit = the sword burns gold, sh = where the shield sits on his hand, sr = the way it faces
@anim('baron')
def baron(a, i, n, B):
    B = dict(B, bare=0, lit=0, sr=66)
    if a.endswith('_n'): a = a[:-2]; B = dict(B, bare=1, hf=(22, -30, 12))
    u = i / n; W = dict(fn=(17, 0, 0, 3), ff=(-15, 0, 0, 3))
    if a == 'stand': return stand(B, i, n, 1.4, 1.6)
    if a == 'walk': return dict(walk(B, i, n, 18, 8, 6, 7, 1.7, 3), hf=add(B['hf'], (2 * C_(u), S_(2 * u), 0)))
    if a == 'talk': return dict(talk(B, i, n, (0, 4, 0)), hf=add(B['hf'], (4, 6 * (.5 - .5 * C_(u)), 2)))
    if a in ('swing', 'gold'):
        up = dict(hn=(-18, 24, 28), en=(-.7, .1, .9), ws=(-.78, .62, .15), twist=-22, lean=-1, px=-4, jaw=.5, hf=(32, -12, 10), **W); g = a == 'gold'; G = lambda q: dict(lit=q) if g else {}
        return keys([dict(hn=(10, -24, 20), ws=(.7, .7, 0), twist=-6), dict(hn=(-2, -4, 28), ws=(.1, 1, .1), twist=-12, **W), dict(up, hn=(-10, 18, 28), ws=(-.1, 1, .1), twist=-16, lean=1), dict(up, **G(1)), dict(up, twist=-25, lean=-3, hn=(-20, 25, 28)), dict(up, twist=-28, lean=-4, hn=(-21, 26, 27), jaw=.9), dict(hn=(42, -4, 6), en=(-.5, .5, .9), ws=(.96, -.25, -.1), twist=20, lean=19, bend=9, px=9, py=-9, jaw=1, nod=-9, hf=(14, -20, 22), fn=(29, 0, 0, 3), ff=(-23, 0, 0, 3)), dict(hn=(30, -32, 0), ws=(.84, -.52, 0), twist=27, lean=23, px=11, py=-11), dict(hn=(28, -33, 1), twist=26, lean=21, jaw=.6), dict(hn=(20, -31, 7), ws=(.95, .1, 0), twist=11, lean=12, px=5, py=-6, jaw=.3, nod=-5, hf=B['hf'], fn=(14, 0, 0, 3), ff=(-8, 0, 0, 3)), dict({k: B[k] for k in B}, px=1, twist=3)], i, B)
    if a == 'charge':
        p = dict(B, lean=21, bend=14, nod=-22, jaw=.9, py=-7 - 2.6 * C_(2 * u), twist=-16 if not B['bare'] else 18, fn=step(u, 27, 15, 3), ff=step(u + .5, 27, 15, 3), hn=(-22 + 3 * C_(u), 4 + 2 * S_(2 * u), 30), en=(-.9, .1, .8), ws=(-.72, .66, .1), sway=u)
        return dict(p, hf=(38, -4 + 1.4 * S_(2 * u), 4), sr=74, sh=(8, 2)) if not B['bare'] else dict(p, hn=(-20 + 3 * C_(u), -14 + 2 * S_(2 * u), 26), ws=(-.9, .3, .2), hf=(-4, -30, 20))
    if a == 'toss':
        b = dict(hf=(12, 22, 34), ef=(-.5, .1, 1), twist=22, lean=-4, px=-5, sr=40, sh=(4, 6), hn=(20, -24, 16), ws=(.9, .3, 0), jaw=.6, **W)
        return keys([dict(hf=(30, -12, 12), lean=6, **W), dict(hf=(24, 0, 20), lean=8, twist=8, sr=60), dict(b, hf=(16, 12, 30), lean=2, twist=15), b, dict(b, twist=26, lean=-6, px=-6), dict(b, hf=(8, 25, 34), twist=30, lean=-8, px=-8, jaw=1), dict(bare=1, hf=(50, 4, 6), ef=(-.5, .4, .9), twist=-24, lean=21, bend=10, px=8, py=-9, hn=(-14, -18, 24), ws=(-.3, -.9, .2), jaw=1, nod=-9, fn=(-20, 0, 0, 3), ff=(29, 0, 0, 3)), dict(hf=(44, -16, 2), twist=-28, lean=24, px=10, py=-11), dict(hf=(30, -28, 8), twist=-10, lean=13, px=4, py=-6, jaw=.4, hn=(2, -28, 14), ws=(.8, -.5, 0), ff=(18, 0, 0, 3), fn=(-12, 0, 0, 3))], i, B)
    return dict(die_back(B, i, n, (31, 31), 5, 12), ws=lerp(B['ws'], (.35, 1, .1), ease(i / 5)), sh=(6, 0), sr=66 + 20 * ease(i / 7))

# ---------------------------------------------------------------- the Possessed Doll. cut = his strings are torn, fall = how far the cross has fallen, hat = the same for his hat, mad = what is inside him shows: red eyes, teeth, wild hair
@anim('doll')
def doll(a, i, n, B):
    B = dict(B, ct=8, cx=0, cy=-32, cut=0, fall=0, hat=0, mad=0); u = i / n; W = dict(fn=(16, 0, 0, 3), ff=(-14, 0, 0, 3)); tw = .8 * S_(3 * u)      # he moves in small jerks, as if somebody pulled at him
    if a == 'stand': return dict(stand(B, i, n, 1.3, 2.4), ct=8 + 4 * S_(u), tilt=8 + 2 * S_(u), jaw=.35 + .1 * S_(u))
    if a == 'walk': return dict(walk(B, i, n, 18, 12, 9, 9, 2.2, 3), ct=8 * C_(u), tilt=8 * C_(u), hn=add(B['hn'], (-7 * C_(u), 7 * max(0, S_(u)), 0)), hf=add(B['hf'], (7 * C_(u), 7 * max(0, -S_(u)), 0)))
    if a == 'laugh': return dict(B, lean=-3 + 2 * S_(2 * u), bend=-2 + 3 * S_(2 * u), nod=-10 + 5 * S_(2 * u), jaw=.55 + .5 * S_(2 * u + .25), hn=(-6, -6 + 3 * S_(2 * u), 38), hf=(32, 0 + 3 * S_(2 * u + .2), 20), py=-2 + 1.6 * S_(2 * u), tilt=8 * S_(u), ct=8 + 6 * S_(2 * u))
    if a == 'swing': return dict(swing(B, i, n, 48, 1, grip=.95), ct=seq([6, 0, -8, -12, -13, -14, 14, 16, 14, 10, 8], i), cx=seq([0, 0, 0, 0, 0, 0, 16, 16, 14, 8, 0], i), cy=seq([-32, -32, -32, -32, -32, -32, 78, 82, 80, 20, -32], i), tilt=seq([8, 4, -4, -8, -9, -10, 6, 8, 6, 8, 8], i), nod=seq([0, -2, -4, -5, -6, -7, -8, -6, -5, -2, 0], i))
    if a == 'gas':
        o = dict(lean=22, bend=14, nod=-16, tilt=0, px=5, py=-8, jaw=1.5, hn=(-16, -22, 32), hf=(10, -24, 26), ct=-10, fn=(23, 0, 0, 3), ff=(-18, 0, 0, 3))
        return keys([dict(lean=6, jaw=.5, **W), dict(lean=-4, bend=-4, nod=-12, hn=(-4, -4, 38), hf=(28, 0, 24), jaw=.8, px=-3, ct=12), dict(lean=-8, bend=-6, nod=-16, px=-5, hn=(-8, 0, 38), jaw=.5), dict(lean=-9, px=-6, jaw=.3), o, dict(o, jaw=1.65, lean=23), dict(o, jaw=1.5, lean=22, nod=-18), dict(o, jaw=1.6, lean=23, nod=-15), dict(lean=12, bend=8, nod=-6, px=2, py=-4, jaw=.7, hn=(-8, -20, 34), hf=(24, -18, 16), ct=4), dict({k: B[k] for k in B}, lean=4)], i, B)
    if a == 'grab':
        o = dict(hn=(-18, 20, 42), hf=(34, 26, 30), lean=-8, bend=-6, nod=-20, jaw=2.1, tilt=0, px=-3, ct=10, grip=.1, **W)
        return keys([dict(lean=6, nod=6, **W), dict(hn=(14, -16, 28), hf=(34, -10, 16), lean=10, grip=.1, jaw=.6), dict(hn=(44, -6, 12), hf=(49, -2, 8), cx=32, cy=76, lean=24, bend=12, nod=-8, px=7, py=-7, grip=.05, jaw=.9, fn=(24, 0, 0, 3), ff=(-19, 0, 0, 3)), dict(hn=(38, -8, 12), hf=(43, -4, 8), grip=.5, lean=18, px=4), dict(hn=(16, -6, 38), hf=(36, 4, 18), cx=-14, cy=-32, lean=6, bend=4, nod=-12, px=0, py=-3, jaw=1.4, **W), dict(hn=(0, 10, 44), hf=(36, 16, 26), cx=0, lean=-3, nod=-18, jaw=1.9), o, dict(o, jaw=2.3, nod=-23, lean=-9), dict(o, jaw=2.2, hn=(-20, 22, 42), hf=(33, 28, 30)), dict(hn=(2, -2, 38), hf=(34, 0, 20), lean=0, bend=2, nod=-4, jaw=.7, grip=.3), dict(lean=7, bend=8, nod=8, jaw=.25, hn=(18, -20, 30), hf=(28, -20, 16), ct=8), dict({k: B[k] for k in B}, jaw=.5)], i, B)
    if a == 'turn':
        c = dict(hn=(16, -14, 30), hf=(28, -14, 18), lean=22, bend=24, nod=20, tilt=-8, py=-12, grip=.9, **W); o = dict(mad=1, lean=-7, bend=-6, nod=-18, tilt=-6, jaw=1.5, hn=(-30, 8, 36), hf=(40, 12, 28), en=(-.5, -.3, 1), ef=(-.5, -.3, 1), grip=.02, py=-4, fn=(22, 0, 0, 3), ff=(-20, 0, 0, 3), fall=1, hat=1, cut=1)
        q = keys([dict(ct=22, tilt=14, lean=8, nod=-10, jaw=.8, **W), dict(c, lean=14, bend=14, nod=6, py=-6, ct=34, cut=1, fall=.18, hat=.05), dict(c, ct=34, cut=1, fall=.62, hat=.2), dict(c, lean=25, bend=26, py=-15, cut=1, fall=1, hat=.65, jaw=.2), dict(c, lean=18, bend=20, nod=8, py=-12, mad=1, cut=1, fall=1, hat=1, jaw=.8), o, dict(o, nod=-22, lean=-9, jaw=1.8, tilt=-10), dict(o, nod=-16, jaw=1.6, tilt=-4, hn=(-29, 4, 36), hf=(40, 8, 28))], i, B); return dict(q, mad=round(q['mad']), cut=round(q['cut']))
    return dict(die_back(B, i, n, (27, 27), 5, 10), cut=1, fall=ease(i / 4.5), hat=ease((i - 1) / 5), ct=8 + 30 * ease(i / 4))

# the same doll, twice as tall: everything that held him together has come apart, and the thing inside keeps the pieces where they are. His arms fly on their own (dollarm)
@anim('doll2')
def doll2(a, i, n, B):
    B = dict(B, cut=1, fall=1, hat=2, mad=1, big=1); u = i / n; L = (36, 36); W = dict(fn=(15, 0, 0, 3), ff=(-17, 0, 0, 3)); gap = dict(gap=1 + .35 * S_(u))
    if a == 'stand': return dict(stand(B, i, n, 1.6, 0), **gap, tilt=-5 + 4 * S_(u - .1), jaw=.7 + .15 * S_(u))
    if a == 'laugh': return dict(B, **gap, lean=-3 + 2 * S_(2 * u), bend=-2 + 3 * S_(2 * u), nod=-12 + 6 * S_(2 * u), jaw=.9 + .7 * S_(2 * u + .25), tilt=-9 * S_(u), py=-3 + 1.6 * S_(2 * u))
    if a == 'cast': return keys([dict(lean=0, nod=-4, jaw=.8, **W), dict(lean=-5, bend=-4, nod=-10, px=-3, gap=1.3), dict(lean=-8, px=-4, nod=-14, jaw=.6, gap=1.5), dict(lean=-9, px=-5, gap=1.6), dict(lean=13, bend=12, nod=-14, px=5, py=-6, jaw=1.6, gap=.8, fn=(21, 0, 0, 3), ff=(-21, 0, 0, 3)), dict(lean=11, jaw=1.3, px=4), dict(lean=6, bend=6, px=2, py=-4, nod=-8, jaw=1, gap=1), dict({k: B[k] for k in B}, lean=3)], i, dict(B, gap=1))
    if a == 'gas':
        o = dict(lean=19, bend=16, nod=-14, px=5, py=-7, jaw=2.1, tilt=0, gap=1.1, fn=(21, 0, 0, 3), ff=(-20, 0, 0, 3))
        return keys([dict(lean=4, jaw=.6, **W), dict(lean=-5, bend=-4, nod=-12, px=-3, jaw=1), dict(lean=-9, bend=-6, nod=-18, px=-5, jaw=.5, gap=1.5), dict(lean=-10, px=-6, jaw=.35, gap=1.6), o, dict(o, jaw=2.3, lean=20), dict(o, jaw=2.1, nod=-16), dict(o, jaw=2.2, lean=20, nod=-13), dict(lean=9, bend=8, nod=-8, px=2, py=-4, jaw=1, gap=1), dict({k: B[k] for k in B}, lean=3)], i, dict(B, gap=1))
    l = ease(i / 7); return dict(die_back(B, i, n, L, 5, 10), gap=max(0, 1.4 - 1.6 * l), out=1 if i > n * .6 else 0)
@anim('dollarm')
def dollarm(a, i, n, B):
    """shoulder, elbow, wrist as (x, y, z) on the picture, the feet point at 0"""
    u = i / n; s, c = S_(u), C_(u); D = dict(un=None, str_=u)
    if a == 'float': return dict(B, **D, air=1, S=(-34, 98 + 1.5 * s, 0), E=(-13, 56 + 2 * S_(u - .1), 5), H=(24, 66 + 2.6 * S_(u - .2), 2), grip=.35 + .12 * S_(u - .3))
    if a == 'aim': return dict(B, **D, air=1, S=(-50, 80 + s, 0), E=(-24, 46, 6), H=(4, 72 + 1.5 * c, 2), grip=1)
    if a == 'fist': return dict(B, **D, air=1, S=(-78, 66 + .8 * s, 0), E=(-34, 61, 3), H=(7, 64 - .8 * s, 0), grip=1)
    if a == 'slap': k = [0, 1, 1, .6][i]; return dict(B, **{**D, 'un': (-1, .25, .1)}, air=1, S=(-66 + 4 * k, 84 - 8 * k, 0), E=(-32 + 4 * k, 48, 6), H=(-22 + 16 * k, 86 - 4 * k, 2), grip=.02)
    return dict(B, **D, S=(-50, 10, 0), E=(-10, 8.5, 9), H=(28, 7, 0), grip=.3, out=1)

# ---------------------------------------------------------------- the Gargoyle. up = his wings are open, wb = where they are in a beat, wy = how far they are folded back, rk = the block of stone over his head
@anim('gargoyle')
def gargoyle(a, i, n, B):
    B = dict(B, wb=0, wy=0, rk=0); u = i / n; W = dict(fn=(14, 0, 0, 9), ff=(-10, 0, 0, 6)); dang = dict(fn=(-20, 12, -44, 6), ff=(-2, 18, -36, 5), air=1)
    beat = lambda u: dict(up=1, wb=30 * C_(u) - 4, py=12 - 4 * C_(u - .2))
    if a == 'stand': return dict(stand(B, i, n, 1.4, 1.8), wb=4 * S_(u))
    if a == 'walk': return dict(walk(B, i, n, 17, 9, 9, 8, 2, 3), wb=5 * S_(2 * u), up=.1)
    if a == 'fly': return dict(B, **dang, **beat(u), lean=26, bend=8, nod=-14, hn=(6, -30 + 2 * S_(u), 26), hf=(30, -26 + 2 * S_(u), 18), grip=.2, sway=u)
    if a == 'roar': return dict(B, **dang, **beat(2 * u), lean=10, bend=0, nod=-20 + 2 * S_(2 * u), jaw=1.15 + .2 * S_(2 * u), hn=(-16, -4 + 2 * S_(2 * u), 42), hf=(38, 0 + 2 * S_(2 * u), 26), en=(-.5, -.2, 1), ef=(-.5, -.2, 1), grip=.06)
    if a == 'swoop':
        d = dict(up=1, lean=58, bend=8, nod=-34, hn=(36, -18, 20), hf=(46, -12, 12), en=(-.4, .3, 1), ef=(-.4, .3, 1), grip=.04, jaw=1.1, fn=(-44, 30, -62, 6), ff=(-36, 36, -58, 5), py=6, px=8, wb=-14, wy=12, air=1)
        return keys([dict(dang, up=1, lean=14, bend=0, nod=-18, py=12, wb=34, hn=(-12, 12, 38), hf=(24, 18, 28), en=(-.5, 0, 1), ef=(-.5, 0, 1), grip=.06, jaw=.7), dict(lean=8, nod=-22, py=15, wb=44, hn=(-16, 20, 38), hf=(20, 26, 28), jaw=1), d, dict(d, wb=-20, lean=62), dict(d, hn=(40, -30, 12), hf=(46, -26, 8), lean=52, wb=6, jaw=.8), dict(dang, lean=34, bend=10, nod=-18, py=10, px=3, hn=(14, -32, 22), hf=(34, -26, 14), wb=24, wy=0, jaw=.5)], i, B)
    if a == 'rock':
        o = dict(dang, up=1, rk=1, lean=2, bend=-2, nod=-6, hn=(6, 43, 14), hf=(18, 44, 10), en=(-.7, .1, 1), ef=(-.5, .1, 1), grip=.3, jaw=.6, py=12)
        return keys([dict(o, wb=26), dict(o, wb=-14, py=15), dict(o, lean=-4, hn=(-2, 42, 16), hf=(10, 44, 12), wb=36, jaw=1, px=-4, py=14), dict(o, rk=0, lean=38, bend=12, nod=-22, hn=(44, -14, 14), hf=(50, -10, 10), px=7, py=9, wb=-16, jaw=1.1, grip=.05), dict(o, rk=0, lean=40, hn=(34, -32, 12), hf=(42, -30, 8), px=8, wb=0, jaw=.8, grip=.1), dict(o, rk=0, lean=28, bend=8, nod=-14, hn=(14, -32, 22), hf=(34, -28, 14), px=2, wb=26, jaw=.4)], i, B)
    cr = dict(py=-33, lean=40, bend=28, nod=-30, hn=(26, -42, 10), hf=(36, -40, 8), fn=(4, 0, 0, 9), ff=(-8, 0, 0, 6), grip=.15)
    if a == 'land': return keys([dict(dang, up=1, wb=30, py=8, lean=22, bend=8, nod=-18, hn=(6, -24, 32), hf=(28, -20, 24), jaw=.7), dict(cr, py=-36, up=.8, wb=10, air=0, jaw=.9), dict(cr, py=-38, up=.4, wb=-4), dict(cr, up=.2, wb=0, jaw=.6), dict(cr, py=-30, lean=35, bend=24, nod=-22, up=.05), dict({k: B[k] for k in B}, air=0)], i, B)
    if a == 'stone': q = [0, .45, .8, 1, 1, 1, 1][int(i)]; c = dict(cr, py=-36, lean=34, bend=30, nod=-14, turn=20, hn=(22, -30, 12), hf=(34, -32, 6), grip=.35, jaw=.15, wb=-36, wy=52, up=0, fn=(2, 0, 0, 10), ff=(6, 0, 0, 8)); return mix(B, c, q)
    return dict(die_front(B, i, n, (27, 27), 40, 55, deep=15), wb=lerp(0, -30, ease(i / 8)), up=.3)

# ---------------------------------------------------------------- Death. hold = 0 without his scythe, 1 in the left hand, 2 in both hands (it then lies along the line from the left to the right hand)
@anim('reaper')
def reaper(a, i, n, B):
    B = dict(B, held=1); u = i / n; W = dict(fn=(16, 0, 0, 1), ff=(-12, 0, 0, 1)); back = dict(held=2, hn=(-16, 10, 34), hf=(18, -8, -4), en=(-.7, -.3, 1), ef=(-.6, -.2, 1), grip=.9, lean=3, bend=6, twist=-20, px=-4, jaw=.7, **W)
    if a == 'stand': return dict(stand(B, i, n, 2, 2), sw_=.12 + .1 * S_(u))
    if a == 'walk': return dict(stand(B, i, n, 2.6, 2), lean=14, sw_=.55 + .12 * S_(u), hn=add(B['hn'], (-10 + 3 * S_(u), 0, 2)))
    if a == 'talk': return dict(talk(B, i, n, (12, 22, 8)), sw_=.12)
    if a == 'swing':
        return keys([dict(held=2, hn=(14, -14, 18), hf=(22, -24, -8), grip=.9, twist=-4), dict(back, hn=(2, 0, 28), hf=(22, -14, -6), twist=-10, lean=6), dict(back, hn=(-8, 8, 33), twist=-16), back, dict(back, twist=-24, hn=(-18, 13, 34), lean=1), dict(back, twist=-26, hn=(-19, 14, 34), lean=0, jaw=1), dict(hn=(42, -10, -10), hf=(12, -22, -18), en=(-.5, .4, .9), twist=20, lean=22, bend=12, px=8, py=-2, sw_=1, jaw=1, nod=-9, fn=(24, 0, 0, 1), ff=(-18, 0, 0, 1)), dict(hn=(36, -30, -6), hf=(8, -24, -14), twist=30, lean=26, px=10, py=-4), dict(hn=(33, -31, -4), twist=28, lean=24, sw_=.7, jaw=.6), dict(hn=(24, -24, 8), hf=(16, -30, -8), twist=12, lean=15, px=5, sw_=.4), dict(hn=(14, -14, 18), hf=(22, -24, -8), twist=3, lean=9, px=1, sw_=.15, jaw=.2)], i, B)
    if a == 'throw':
        up = dict(back, hn=(-14, 22, 34), hf=(8, -2, 2), twist=-24, lean=-2, px=-6); out = dict(held=0, hn=(50, -12, 6), en=(-.5, .3, 1), hf=(8, -30, 22), lean=23, bend=12, twist=22, px=8, py=-1, sw_=1, jaw=1, grip=.05, nod=-9, fn=(25, 0, 0, 1), ff=(-19, 0, 0, 1))
        return keys([dict(held=2, hn=(14, -12, 18), hf=(22, -24, -8), grip=.9), dict(up, hn=(-4, 8, 30), hf=(16, -14, -4), twist=-12, lean=4), dict(up, twist=-20), up, dict(up, twist=-27, lean=-4), dict(up, twist=-29, lean=-5, jaw=1), out, dict(out, hn=(44, -22, 4), twist=26, lean=25), dict(out, hn=(38, -22, 12), twist=16, lean=18, sw_=.6, jaw=.6, px=5), dict(out, hn=(42, -18, 16), twist=8, lean=11, sw_=.3, jaw=.4, px=2, fn=(14, 0, 0, 1), ff=(-10, 0, 0, 1)), dict(out, hn=(43, -17, 16), twist=5, lean=9, sw_=.2, jaw=.3, px=1, fn=(12, 0, 0, 1), ff=(-9, 0, 0, 1))], i, B)
    if a == 'call': return dict(B, held=0, hn=(43 + S_(u), -17 + 2 * S_(u), 16), en=(-.5, .2, 1), hf=(14, -30, 16), lean=9, twist=5, grip=.12 + .22 * (.5 - .5 * C_(2 * u)), jaw=.4 + .2 * S_(2 * u), sw_=.25 + .1 * S_(u), py=4 + 1.4 * S_(u), **W)
    if a == 'raise':
        o = dict(hf=(30, 30, 16), ef=(-.4, .1, 1), hn=(-4, 2, 42), en=(-.7, -.4, 1), lean=-4, bend=2, nod=-14, px=-2, jaw=1, sw_=.45, grip=.1, **W)      # the scythe goes up, and the dead come
        return keys([dict(hf=(36, -12, 8), lean=12, bend=14), dict(hf=(36, -16, 8), lean=15, bend=16, py=0, jaw=.5), dict(o, hf=(34, 14, 14), hn=(2, -10, 38), lean=2, nod=-8, jaw=.6), o, dict(o, hf=(29, 34, 16), lean=-6, sw_=.5), dict(o, hf=(30, 32, 16), nod=-16)], i, B)
    if a == 'whirl': return dict(B, held=2, lean=10, bend=8, nod=-10, jaw=1, spin=360 * u, hn=(14, -14, 26), hf=(16, -14, -28), en=(-.8, 0, .6), ef=(-.5, -.4, 1), grip=.9, sw_=.9, py=5 + S_(2 * u))
    return dict(die_back(B, i, n, (31, 31), 4, 12), sw_=.2, held=0)      # his scythe falls beside him on its own (dropscythe)

# ---------------------------------------------------------------- the Masked Murderer. wn, wf = the way his axe and his cleaver point, axe, clv = they are in his hands
@anim('murderer')
def murderer(a, i, n, B):
    B = dict(B, axe=1, clv=1); u = i / n; W = dict(fn=(18, 0, 0, 5), ff=(-17, 0, 0, 4)); bl = dict(fn=(29, 0, 0, 5), ff=(-24, 0, 0, 4))
    if a == 'stand': return stand(B, i, n, 1.8, 2)
    if a == 'walk': return dict(walk(B, i, n, 18, 7, 8, 9, 2, 3), hf=add(B['hf'], (4 * C_(u), 1.5 * S_(2 * u), 0)))
    if a == 'talk': return dict(talk(B, i, n, (6, 12, 6)), jaw=0)
    up = dict(hn=(-22, 30, 34), en=(-.7, .2, .9), wn=(-.75, .66, .1), twist=-24, lean=0, px=-5, hf=(34, -30, 12), **W)
    if a == 'swing': return keys([dict(hn=(6, -36, 24), wn=(.8, .6, .1), twist=-6), dict(hn=(-4, -6, 32), wn=(.1, 1, .1), twist=-14, lean=5, **W), dict(up, hn=(-14, 22, 34), wn=(-.3, 1, .1), twist=-19), up, dict(up, twist=-27, lean=-2), dict(up, twist=-30, lean=-3, hn=(-24, 31, 33)), dict(hn=(50, -8, 4), en=(-.5, .5, .9), wn=(.95, -.35, -.1), twist=20, lean=24, bend=18, px=9, py=-12, nod=-14, hf=(10, -36, 26), **bl), dict(hn=(38, -42, -2), wn=(.75, -.75, 0), twist=28, lean=30, px=11, py=-15), dict(hn=(35, -43, 0), twist=26, lean=28), dict(hn=(28, -42, 6), twist=18, lean=22, px=7, py=-11, hf=(24, -30, 14)), dict(hn=(22, -42, 8), twist=12, lean=18, px=5, py=-9)], i, B)
    if a == 'swing2':      # the cleaver, from below across
        b = dict(hf=(12, -14, 42), ef=(-.9, -.1, .9), wf=(-.5, .6, -.6), twist=24, lean=6, px=-3, hn=(18, -42, 14), **W)
        return keys([dict(hn=(24, -42, 8), twist=12, lean=14, px=3, py=-7, **W), dict(b, hf=(14, -16, 30), wf=(0, 1, -.3), twist=17), b, dict(b, twist=27), dict(b, twist=29, lean=4), dict(b, twist=31, lean=3, px=-5), dict(hf=(52, -8, 2), ef=(-.5, .2, .9), wf=(.95, .1, .3), twist=-22, lean=20, bend=16, px=8, py=-10, nod=-10, hn=(-8, -44, 22), fn=(-20, 0, 0, 5), ff=(28, 0, 0, 4)), dict(hf=(40, -14, -14), wf=(.7, 0, .7), twist=-30, lean=22, px=10), dict(hf=(38, -15, -14), twist=-28, lean=20), dict(hf=(38, -22, 0), wf=(.5, .8, 0), twist=-16, lean=14, px=5, py=-7, hn=(2, -46, 16)), dict(hf=(36, -22, 6), wf=(.35, .92, 0), twist=-8, lean=11, px=3, py=-5)], i, B)
    if a == 'swing3':      # both at once
        b = dict(hn=(-18, 36, 30), hf=(10, 42, 26), en=(-.6, .2, 1), ef=(-.6, .2, 1), wn=(-.6, .8, .1), wf=(-.5, .85, -.1), lean=-7, bend=4, px=-6, py=-1, nod=-8, **W)
        return keys([dict(lean=5, hf=(30, -10, 14), **W), dict(b, hn=(0, 2, 34), hf=(30, 10, 26), wn=(.1, 1, .1), wf=(.1, 1, 0), lean=2, px=-2), dict(b, hn=(-12, 28, 32), hf=(16, 34, 28), lean=-3), b, dict(b, lean=-9, px=-7), dict(b, lean=-10, px=-8, hn=(-20, 37, 30), hf=(8, 43, 26)), dict(hn=(48, -12, 10), hf=(50, -10, 8), en=(-.5, .5, .9), ef=(-.5, .5, .9), wn=(.93, -.4, 0), wf=(.95, -.3, 0), lean=30, bend=24, px=8, py=-18, nod=-22, **bl), dict(hn=(40, -42, 8), hf=(44, -38, 4), wn=(.75, -.75, 0), wf=(.8, -.6, 0), lean=36, px=9, py=-22), dict(lean=35, py=-21), dict(hn=(34, -42, 10), hf=(40, -36, 6), lean=26, bend=20, px=5, py=-14, nod=-14), dict(hn=(24, -44, 12), hf=(38, -30, 8), lean=18, px=3, py=-9, nod=-8)], i, B)
    if a == 'throw':
        b = dict(hf=(12, 20, 44), ef=(-.6, .1, 1), wf=(-.5, .85, 0), twist=24, lean=-2, px=-5, hn=(20, -40, 14), **W); o = dict(clv=0, hf=(56, 0, 2), ef=(-.5, .4, .9), twist=-24, lean=22, bend=16, px=8, py=-11, nod=-12, grip=.05, hn=(-10, -44, 22), wn=(.4, -.9, .1), fn=(-21, 0, 0, 5), ff=(29, 0, 0, 4))
        return keys([dict(hf=(32, -8, 16), **W), dict(b, hf=(24, 10, 34), wf=(0, 1, 0), twist=14, lean=4), b, dict(b, twist=27, lean=-4), dict(b, twist=29, lean=-5, px=-6), dict(b, twist=31, lean=-6, px=-7, hf=(9, 22, 44)), o, dict(o, hf=(50, -16, 0), twist=-27, lean=24), dict(o, hf=(46, -8, 6), twist=-16, lean=15, px=4, py=-7, grip=.15)], i, B)
    if a == 'pull': return dict(B, clv=0, hf=(50 - 3 * S_(u), -4 + S_(u), 8), ef=(-.5, .1, .9), twist=-15 + 3 * S_(u), lean=7 + 2 * S_(u), nod=-8, px=-2, py=-6, grip=.12 + .35 * (.5 - .5 * C_(u)), hn=(0, -46, 18), fn=(-16, 0, 0, 5), ff=(20, 0, 0, 4))
    if a == 'flash': c = dict(hn=(2, -14, 44), en=(-.9, -.1, .8), wn=(-.15, 1, .1), hf=(42, -12, 16), wf=(.2, 1, 0), lean=14, bend=20, nod=2, py=-13, **W); return keys([dict(mix(B, c, .35)), dict(mix(B, c, .75)), c, dict(c, py=-15, lean=16, nod=5), dict(c, py=-16, lean=17, nod=6), dict(c, py=-16, lean=17, nod=-4)], i, B)
    if a == 'whirl': return dict(B, lean=12, bend=10, nod=-10, spin=360 * u, hn=(6, -8, 52), hf=(8, -8, 50), en=(-.8, 0, .6), ef=(-.8, 0, .6), wn=(.1, .05, 1), wf=(.1, .05, -1), py=-5 + 1.5 * S_(2 * u), fn=(6, 3 * max(0, S_(2 * u)), 0, 7), ff=(-6, 3 * max(0, -S_(2 * u)), 0, 6), sway=u)
    l = ease(i / 6); return dict(die_front(B, i, n, (30, 30), 50, 62, deep=17), jaw=0, grip=.8, wn=lerp(B['wn'], (.97, .1, 0), l), wf=lerp(B['wf'], (.95, .02, -.3), l))

# ---------------------------------------------------------------- the Swamp Lurker
@anim('lurker')
def lurker(a, i, n, B):
    u = i / n; W = dict(fn=(18, 0, 0, 7), ff=(-18, 0, 0, 6)); low = dict(py=-24, lean=36, bend=26, nod=-32, **W)
    if a == 'stand': return stand(B, i, n, 2, 2.6)
    if a == 'walk': return walk(B, i, n, 18, 8, 14, 11, 2.2, 5)
    if a == 'swing': return swing(B, i, n, 72, 1, up=(-26, 30, 48), hit=(62, -28, 10), low=(38, -58, 0), grip=.05)
    if a == 'wind': return keys([dict(lean=24, py=-12, **W), dict(low, py=-18, hn=(0, -50, 20), hf=(24, -44, 14)), dict(low, px=-5, hn=(-14, -44, 28), hf=(10, -42, 22), jaw=.7, twist=-8), dict(low, px=-8, py=-26, hn=(-18, -42, 30), hf=(4, -42, 24), twist=-10), dict(low, px=-10, py=-27, lean=38, hn=(-20, -41, 30), hf=(2, -41, 24), twist=-11, jaw=.9), dict(low, px=-11, py=-28, lean=39, hn=(-21, -41, 30), hf=(1, -41, 24), twist=-12, jaw=1)], i, B)
    if a == 'lunge': k = S_(u); return dict(B, air=1, lean=60 + 2 * k, bend=10 + 3 * k, nod=-42 - 2 * k, px=8, py=-14 + 2 * S_(2 * u), hn=(50, -16 + 3 * k, 20), hf=(62, -10 - 3 * k, 14), en=(-.4, .2, 1), ef=(-.4, .2, 1), grip=.04, jaw=1 + .15 * S_(2 * u), twist=5 * k, fn=(-40 + 5 * k, 22 + 3 * k, -62, 7), ff=(-32 - 5 * k, 26 - 3 * k, -56, 6), sway=u)
    if a == 'cry':
        o = dict(hn=(46, -22, 36), en=(-.5, 0, 1), hf=(14, -44, 26), lean=8, bend=8, nod=-24, twist=10, jaw=1.1, grip=.06, py=-8, **W)
        if i < 2: return keys([dict(lean=26, bend=24, nod=-4, jaw=.3, py=-13, **W), mix(B, o, .6)], i, B)
        v = (i - 2) / 6; return dict(B, **{**o, 'nod': -24 + 3 * S_(2 * v), 'jaw': 1.05 + .2 * S_(2 * v + .2), 'hn': (46, -22 + 2 * S_(v), 36), 'py': -8 + S_(2 * v)})
    if a == 'climb': return climb(B, i, n, 142, 72)
    return die_front(B, i, n, (25, 25), 50, 72, deep=21)

# ---------------------------------------------------------------- what flies and falls (bosses3d_e.py)
@anim('p_shield', 'p_scythe', 'p_cleaver', 'p_sword', 'p_coffin', 'p_twigarm', 'p_twigseg', 'p_boulder', 'p_kunai', 'p_kunaiground', 'p_anchor')
def prop(a, i, n, B): return dict(B, i=i, air=1, **(dict(sink=.01) if a == 'stuck' else {}))
