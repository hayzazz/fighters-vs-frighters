"""What the bosses do for their second special move, once they are below half health: one table of key poses per boss (numbers as in moves.py)."""
import math
import numpy as np
from core import V, norm
K = dict
S_, C_ = math.sin, math.cos
# ---- the Grave Giant stands his coffin on end, throws the lid open, takes a bone out of it and throws it overarm. lid = how far it is open (degrees), nbone = there is one in his near hand
_box = dict(hf=(29, 60, 12), sd=(-.03, 1, 0), cn_=(.2, 0, -1), cg=56)
BONE = [
    K(_box, fn=(-9, 0, -9), ff=(9, 0, 9), px=-1, py=-3, hn=(16, 40, -22), lean=5, nod=2, angry=1, mouth=.2, lid=0),
    K(_box, fn=(-9, 0, -9), ff=(9, 0, 9), px=-1, py=-2, hn=(27, 46, -17), lean=9, twist=-6, nod=3, angry=1, mouth=.3, lid=40),
    K(_box, fn=(-10, 0, -9), ff=(10, 0, 9), px=1, py=-5, hn=(33, 30, -9), lean=20, twist=-14, nod=8, angry=1, mouth=.4, lid=105),
    K(_box, fn=(-9, 0, -9), ff=(9, 0, 9), px=-2, py=-2, hn=(12, 44, -26), lean=2, twist=12, nod=-2, angry=1, mouth=.6, lid=112, nbone=1),
    K(_box, fn=(-11, 0, -9, -6), ff=(12, 0, 9), px=-6, py=-3, hn=(-18, 60, -27), lean=-11, twist=30, hip=14, nod=-9, angry=1, mouth=.9, lid=112, nbone=1, lag=-3),
    K(_box, fn=(-11, 0, -9, -6), ff=(12, 0, 9), px=-7, py=-3.5, hn=(-22, 64, -27), lean=-14, twist=34, hip=15, nod=-11, angry=1, mouth=1, lid=112, nbone=1, lag=-4),
    K(_box, fn=(-15, 0, -9, -22), ff=(11, 0, 9), px=1, py=-6, hn=(46, 40, -27), lean=16, twist=-26, hip=-10, nod=0, angry=1, mouth=1, lid=108, lag=7),
    K(_box, fn=(-13, 0, -9, -18), ff=(11, 0, 9), px=1, py=-6, hn=(32, 18, -20), lean=18, twist=-22, hip=-10, nod=5, angry=1, mouth=.6, lid=70, lag=5)]
# ---- the Cursed Pharaoh levels the ankh like a spear, both fists behind it, and holds it there while it burns
def _lvl(q, **k): return K(dict(fn=(-13, 0, -9, -14), ff=(15, 0, 9), px=3 + q, py=-7, hf=(27 + q, 44, 4), sd=(1, .02, .0), lean=12 + q, twist=-6, nod=-6, angry=1, mouth=.8, lag=5), **k)
POINT = [
    K(fn=(-6, 0, -8), ff=(7, 0, 9), py=-2, hf=(25, 36, 6), sd=(.86, .5, 0), lean=1, twist=10, nod=-3, angry=1, mouth=.2),
    K(fn=(-9, 0, -8), ff=(9, 0, 9), px=-4, py=-3, hf=(16, 42, 7), sd=(.99, .12, 0), lean=-7, twist=20, hip=8, nod=-5, angry=1, mouth=.4, lag=-2, sway=1),
    _lvl(0, sway=1), _lvl(.6, sway=-1), _lvl(0, sway=2), K(dict(_lvl(-3), lean=4, hf=(22, 46, 5), sd=(.98, .2, 0), py=-5, lag=9))]
# ---- the Alpha folds his arms across his chest, holds it all in, and then howls it out straight ahead
BLAST = [
    K(fn=(-7, 0, -10), ff=(7, 0, 10), py=-4, hf=(26, 46, -4), hn=(21, 40, -4), lean=10, nod=2, hunch=.6, angry=1, noclear=1),
    K(fn=(-9, 0, -10), ff=(8, 0, 10), py=-7, hf=(25, 50, -15), hn=(21, 41, 9), lean=16, nod=4, hunch=1, angry=1, noclear=1, lag=2),
    K(fn=(-10, 0, -10), ff=(8, 0, 10), px=-3, py=-9, hf=(22, 52, -17), hn=(19, 42, 11), lean=9, nod=2, hunch=1, angry=1, noclear=1, lag=-1, mouth=.1),
    K(fn=(-16, 0, -11, -20), ff=(16, 0, 11), px=6, py=-9, hf=(-3, 36, 32), hn=(-14, 34, -33), lean=36, nod=-20, angry=1, mouth=1, lag=9, hx=4, lift=4),
    K(fn=(-16, 0, -11, -20), ff=(16, 0, 11), px=7, py=-9.5, hf=(-5, 38, 33), hn=(-16, 36, -34), lean=38, nod=-22, angry=1, mouth=1, lag=11, hx=5, sway=2, lift=5),
    K(fn=(-16, 0, -11, -20), ff=(16, 0, 11), px=6, py=-9, hf=(-4, 36, 32), hn=(-15, 34, -33), lean=36, nod=-21, angry=1, mouth=1, lag=10, hx=4, sway=-2, lift=4),
    K(fn=(-9, 0, -10), ff=(10, 0, 10), px=2, py=-5, hf=(18, 32, 22), hn=(8, 30, -26), lean=16, nod=-4, angry=1, mouth=.4, lag=3)]
# ---- the Count laughs: head back, one hand on his chest, the other thrown out, his shoulders shaking
def _ha(q, w): return K(fn=(-6, 0, -9), ff=(7, 0, 9), py=-2 + 2.6 * q, hf=(20 + w, 62 + 2 * q, 30), hn=(15, 44 + 1.5 * q, -11), lean=-9 - 5 * q, twist=6, nod=-20 - 9 * q, mouth=1.2 + .7 * q, angry=1, lag=3 + 2 * q, sway=2 * w, flap=.25 + .3 * q)
LAUGH = [K(fn=(-6, 0, -9), ff=(6, 0, 9), py=-2, hf=(20, 40, 18), hn=(16, 40, -12), lean=8, twist=2, nod=6, mouth=.2, angry=1), _ha(0, 0), _ha(1, 1), _ha(0, 0), _ha(1, -1), _ha(.3, 0)]
# ---- the Drowned Dreamer reaches for the sky and pulls the rain down
def _up(q): return K(fn=(-8, 0, -13), ff=(8, 0, 13), py=.5 + .6 * q, hf=(15 + q, 90 + q, 34), hn=(-1 - q, 88 + q, -37), lean=-12 - q, nod=-20 - 2 * q, flap=1.3 + .35 * q, mouth=1, angry=1, lag=2 * q)
RAIN = [K(lean=10, hf=(18, 44, 25), hn=(8, 40, -28), nod=2, flap=.2, mouth=.2, angry=1, py=-5), K(lean=-3, hf=(17, 72, 31), hn=(3, 69, -34), nod=-10, flap=.9, mouth=.6, angry=1), _up(0), _up(1), _up(0), _up(-1)]
# ---- the God Emperor: both arms straight up
def _hi(q): return K(gf=.12, gn=.12, sf=1, sn=1, fn=(-13, 0, -16), ff=(12, 0, 16), py=.5 + .4 * q, lean=-9 - q, twist=1.5 * q, hf=(9 + q, 98, 27), hn=(-3 - q, 97, -30), nod=-22 - q, mouth=1, angry=1, lag=7 + 3 * q, lift=9, sway=3 * q)
LIFT = [K(fn=(-10, 0, -14), ff=(9, 0, 14), py=-7, lean=20, hf=(27, 34, 18), hn=(20, 32, -22), nod=8, mouth=.2, angry=1), K(fn=(-12, 0, -15), ff=(11, 0, 15), py=-2, lean=2, hf=(24, 68, 27), hn=(12, 66, -32), nod=-8, mouth=.7, angry=1, lag=4, lift=5), _hi(0), _hi(1), _hi(0), _hi(-1)]
ROWS = dict(zombie_boss=dict(bone=BONE), pharaoh_boss=dict(point=POINT), werewolf_boss=dict(blast=BLAST), vampire_boss=dict(laugh=LAUGH), abyss_boss=dict(rain=RAIN), god=dict(lift=LIFT))
def get(st, anim, i, rest):
    T = ROWS.get(st['id'], {}).get(anim)
    if not T: return None
    import attacks
    k = int(min(len(T) - 1, i)); p = dict(rest); p.pop('two', None); p.update(attacks.mix(T[k], T[min(len(T) - 1, k + 1)], i - k)); p.update(ph=i * .8, two=False); n = T[k]
    for q in ('nbone', 'noclear'):
        if q in n: p[q] = n[q]
        else: p.pop(q, None)
    if anim == 'bone': p.update(nochest=1, noclear=1)
    if anim == 'point': p.update(two=True, nochest=1, noclear=1, orb=((0, 2.6, 4, 5.4, 6.6, 4)[k], (255, 122, 230)))
    if anim == 'laugh': p.update(nochest=1, noclear=1)
    return p
