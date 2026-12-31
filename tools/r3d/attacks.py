"""Hand-keyed attack choreography. Every table is a list of key poses with the STRIKE at index `ks`; it is resampled so that the strike lands on the frame where the game deals the damage."""
import math
import numpy as np
K = dict
def lerp(a, b, t):
    if isinstance(a, str) or isinstance(b, str): return a if t < .5 else b      # (what he holds is one thing or the other)
    if isinstance(a, (tuple, list)): return tuple(x + (y - x) * t for x, y in zip(a, b))
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or a is None or b is None: return a if t < .5 else b
    return a + (b - a) * t
def slerp(a, b, t):      # directions turn along an arc, never through the middle
    na, nb = math.hypot(*a) or 1, math.hypot(*b) or 1; a = [q / na for q in a]; b = [q / nb for q in b]; d = max(-1, min(1, sum(x * y for x, y in zip(a, b)))); w = math.acos(d)
    if w < 1e-3: return tuple(b)
    return tuple((math.sin((1 - t) * w) * x + math.sin(t * w) * y) / math.sin(w) for x, y in zip(a, b))
def swing(a, b, t):      # hands swing around the shoulder
    ra, rb = math.hypot(a[0], a[1] - 57), math.hypot(b[0], b[1] - 57); p, q = math.atan2(a[1] - 57, a[0]), math.atan2(b[1] - 57, b[0]); d = (q - p + math.pi) % (2 * math.pi) - math.pi; g = p + d * t; r = ra + (rb - ra) * t
    return r * math.cos(g), 57 + r * math.sin(g), a[2] + (b[2] - a[2]) * t
def mix(A, B, t):
    o = {}
    for k in set(A) | set(B):
        d = 0
        if k in ('fn', 'ff'): a, b = (tuple(A.get(k, B.get(k))) + (0,))[:4], (tuple(B.get(k, A.get(k))) + (0,))[:4]
        else:
            z = A.get(k, B.get(k)); d = tuple(0 for _ in z) if isinstance(z, (tuple, list)) else 0; a, b = A.get(k, d if not isinstance(z, (tuple, list)) else z), B.get(k, d if not isinstance(z, (tuple, list)) else z)
        o[k] = slerp(a, b, t) if k == 'sd' else swing(a, b, t) if k in ('hf', 'hn') else lerp(a, b, t)
    return o
def sample(T, ks, i, n, h):
    """key pose for (fractional) frame i of n, strike frame h"""
    i = max(0.0, min(n - 1.0, i)); k = i * ks / h if i <= h else ks + (i - h) * (len(T) - 1 - ks) / max(1, n - 1 - h); a = int(k); return dict(T[a]) if a >= len(T) - 1 else mix(T[a], T[a + 1], k - a)

# ------------------------------------------------------------------------------------------------ weapon sets (sd = where the business end points)
CHOP = (3, [      # shoulder-high diagonal cut with a long lunge
    K(fn=(-6, 0, -9), ff=(6, 0, 9), px=-2, py=-4, lean=-3, twist=-16, hn=(12, 44, -16), hf=(8, 66, 20), sd=(.15, .98, .1), lag=0, angry=1),
    K(fn=(-9, 0, -9), ff=(5, 0, 9), px=-6, py=-5, lean=-10, twist=-34, hip=-12, hn=(20, 50, -12), hf=(-8, 80, 22), sd=(-.75, .66, .15), lag=-4, angry=1, hyy=-1),
    K(fn=(-10, 0, -9), ff=(9, 7, 9, 14), px=-6, py=-5, lean=-14, twist=-44, hip=-18, hn=(23, 52, -8), hf=(-14, 78, 22), sd=(-.95, .3, .1), lag=-5, angry=1, hyy=-1.4, mouth=.35),
    K(fn=(-15, 0, -9, -18), ff=(25, 0, 9), px=12, py=-10, lean=22, twist=34, hip=18, hn=(-12, 46, -20), hf=(35, 46, 6), sd=(.98, .05, .0), lag=13, sway=-4, angry=1, mouth=1, hx=2),
    K(fn=(-16, 0, -9, -24), ff=(27, 0, 9), px=14, py=-12, lean=27, twist=46, hip=22, hn=(-15, 44, -20), hf=(28, 28, 2), sd=(.62, -.78, -.05), lag=15, sway=-5, angry=1, mouth=.8, hx=2),
    K(fn=(-14, 0, -9, -18), ff=(25, 0, 9), px=12, py=-11, lean=24, twist=42, hip=18, hn=(-11, 40, -20), hf=(24, 26, 2), sd=(.6, -.8, -.05), lag=8, sway=-2, angry=1, mouth=.3),
    K(fn=(-6, 0, -8), ff=(11, 0, 8), px=4, py=-4, lean=8, twist=16, hip=6, hn=(1, 35, -18), hf=(18, 35, 13), sd=(.9, .3, .05), lag=2, angry=1)])
RISE = (3, [      # crouch, then an uppercut slash that lifts him onto his toes
    K(fn=(-9, 0, -9), ff=(8, 0, 9), px=-2, py=-8, lean=14, twist=-24, hip=-8, hn=(18, 42, -14), hf=(-4, 34, 22), sd=(-.7, -.7, .1), lag=2, angry=1, hyy=1),
    K(fn=(-11, 0, -9), ff=(8, 0, 9), px=-5, py=-12, lean=20, twist=-42, hip=-16, hn=(24, 40, -10), hf=(-14, 31, 23), sd=(-.97, -.22, .1), lag=-2, angry=1, hyy=1.5, mouth=.2),
    K(fn=(-11, 0, -9), ff=(12, 4, 9, 10), px=0, py=-12, lean=20, twist=-20, hip=-8, hn=(16, 36, -16), hf=(8, 24, 20), sd=(.35, -.93, .1), lag=4, angry=1, mouth=.4),
    K(fn=(-13, 0, -9, -22), ff=(21, 0, 9), px=13, py=-3, lean=6, twist=36, hip=16, hn=(-14, 40, -20), hf=(33, 66, 9), sd=(.80, .60, .0), lag=12, sway=-4, angry=1, mouth=1, hyy=-1, nod=-6),
    K(fn=(-11, 1, -9, -34), ff=(19, 0, 9), px=13, py=1, lean=-9, twist=46, hip=20, hn=(-16, 44, -20), hf=(16, 93, 14), sd=(-.05, 1, .05), lag=9, lift=6, sway=-5, angry=1, mouth=.8, hyy=-2, nod=-12),
    K(fn=(-9, 0, -9, -14), ff=(16, 0, 9), px=9, py=-2, lean=-6, twist=34, hip=12, hn=(-8, 40, -20), hf=(6, 86, 20), sd=(-.55, .83, .1), lag=4, lift=3, angry=1, mouth=.2, nod=-6)])
SLAM = (4, [      # gather, leap, blade far back over the head, crash down
    K(fn=(-9, 0, -9), ff=(8, 0, 10), py=-11, lean=16, twist=-14, two=1, hf=(12, 34, 14), sd=(-.3, -.9, .2), lag=1, angry=1, hyy=1),
    K(fn=(-11, 0, -9, -30), ff=(10, 4, 9, 10), gy=9, py=2, lean=-6, twist=-12, two=1, hf=(10, 88, 9), sd=(.1, 1, .1), lag=2, angry=1, mouth=.3, nod=-8),
    K(fn=(-15, 9, -9, -50), ff=(14, 13, 9, 14), gy=20, px=3, py=1, lean=-17, twist=-14, two=1, hf=(-7, 97, 9), sd=(-.86, .5, .08), lag=-3, angry=1, mouth=.6, nod=-10),
    K(fn=(-15, 11, -9, -50), ff=(17, 13, 9, 20), gy=18, px=8, py=0, lean=-18, twist=-10, two=1, hf=(-12, 95, 9), sd=(-.9, .42, .08), lag=-4, angry=1, mouth=.9, nod=-6),
    K(fn=(-14, 0, -11, -30), ff=(24, 0, 12), px=15, py=-15, lean=36, twist=18, hip=10, two=1, hf=(36, 40, 5), sd=(.96, -.24, .06), lag=17, lift=16, sway=-3, angry=1, mouth=1, hx=3, hyy=-3),
    K(fn=(-14, 0, -11, -30), ff=(24, 0, 12), px=16, py=-17, lean=40, twist=20, hip=10, two=1, hf=(33, 29, 5), sd=(.84, -.54, .06), lag=13, lift=6, angry=1, mouth=.8, hx=3, hyy=-3),
    K(fn=(-13, 0, -11, -24), ff=(23, 0, 12), px=14, py=-15, lean=35, twist=18, hip=8, two=1, hf=(31, 29, 5), sd=(.84, -.54, .06), lag=7, angry=1, mouth=.3, hx=2, hyy=-2),
    K(fn=(-7, 0, -9), ff=(12, 0, 9), px=5, py=-5, lean=12, twist=8, two=1, hf=(19, 36, 9), sd=(.8, .5, .1), lag=3, angry=1)])
SWEEP = (3, [    # John's finisher: both hands on the hilt, blade drawn right back on the near side, then one flat slash at full stretch across his whole front
    K(fn=(-8, 0, -10), ff=(7, 0, 10), px=-1, py=-5, lean=3, twist=24, hip=8, two=1, hf=(15, 44, -12), sd=(.15, .55, -.8), lag=0, angry=1),
    K(fn=(-10, 0, -11), ff=(6, 0, 10), px=-5, py=-7, lean=-2, twist=54, hip=24, two=1, hf=(-1, 45, -25), sd=(-.88, .14, -.46), lag=-3, angry=1, hyy=-1),
    K(fn=(-11, 0, -11), ff=(9, 6, 10, 14), px=-7, py=-7, lean=-5, twist=62, hip=28, two=1, hf=(-6, 46, -25), sd=(-.97, .08, -.22), lag=-4, angry=1, hyy=-1, mouth=.35),
    K(fn=(-19, 0, -11, -24), ff=(28, 0, 10), px=15, py=-12, lean=20, twist=2, hip=8, two=1, hf=(39, 48, -5), sd=(1, .03, -.12), lag=15, sway=5, angry=1, mouth=1, hx=2),
    K(fn=(-19, 0, -11, -28), ff=(29, 0, 10), px=16, py=-12, lean=19, twist=-34, hip=-12, two=1, hf=(33, 49, 16), sd=(.62, .06, .78), lag=14, sway=8, angry=1, mouth=.8, hx=2),
    K(fn=(-18, 0, -11, -26), ff=(28, 0, 10), px=14, py=-11, lean=16, twist=-44, hip=-16, two=1, hf=(25, 51, 24), sd=(.05, .16, .98), lag=8, sway=5, angry=1, mouth=.4, hx=1),
    K(fn=(-7, 0, -9), ff=(12, 0, 9), px=5, py=-4, lean=7, twist=-14, hip=-4, two=1, hf=(17, 42, 12), sd=(.6, .74, .3), lag=2, angry=1)])
AIR = (3, [       # mid-air: weapon thrown back over the shoulder, then whipped forward in a wide arc with a scissor kick
    K(fn=(-12, 5, -8, -30), ff=(12, 13, 8, 10), lean=-4, twist=-16, two=1, hf=(6, 88, 10), sd=(.0, 1, .1), lag=4, angry=1, nod=-4),
    K(fn=(-17, 9, -8, -50), ff=(15, 17, 8, 16), lean=-16, twist=-26, two=1, hf=(-9, 94, 12), sd=(-.85, .5, .1), lag=0, lift=4, angry=1, mouth=.3, nod=-8),
    K(fn=(-18, 11, -8, -55), ff=(16, 18, 8, 16), lean=-19, twist=-30, two=1, hf=(-13, 92, 13), sd=(-.93, .36, .08), lag=-1, lift=6, angry=1, mouth=.6, nod=-8),
    K(fn=(-22, 14, -8, -60), ff=(6, 9, 8, -10), px=4, lean=24, twist=26, two=1, hf=(35, 55, 6), sd=(.99, .10, .0), lag=12, lift=12, angry=1, mouth=1, hx=2),
    K(fn=(-23, 16, -8, -64), ff=(-2, 8, 8, -20), px=5, lean=33, twist=36, two=1, hf=(27, 32, 4), sd=(.45, -.88, .0), lag=13, lift=16, angry=1, mouth=.7, hx=2),
    K(fn=(-17, 10, -8, -44), ff=(2, 7, 8, -10), px=3, lean=22, twist=26, two=1, hf=(22, 34, 6), sd=(.4, -.9, .0), lag=9, lift=12, angry=1, mouth=.2)])
JUP = (2, [       # John on the way up: a rising slash, body stretched like a spring
    K(fn=(-9, 7, -8, -30), ff=(7, 10, 8, -10), lean=18, twist=-30, hn=(20, 46, -12), hf=(2, 28, 22), sd=(-.2, -.98, .1), lag=4, angry=1, mouth=.2),
    K(fn=(-10, 3, -8, -50), ff=(5, 6, 8, -30), lean=14, twist=-10, hn=(10, 40, -18), hf=(18, 30, 18), sd=(.75, -.65, .1), lag=5, angry=1, mouth=.6),
    K(fn=(-9, -3, -8, -70), ff=(3, -1, 8, -50), px=3, lean=2, twist=30, hip=10, hn=(-14, 38, -20), hf=(33, 72, 9), sd=(.72, .69, .0), lag=7, lift=-6, angry=1, mouth=1, nod=-10, hyy=-1),
    K(fn=(-8, -4, -8, -74), ff=(1, -2, 8, -56), px=3, lean=-9, twist=44, hip=14, hn=(-16, 42, -20), hf=(13, 97, 14), sd=(-.15, .99, .05), lag=6, lift=-6, angry=1, mouth=.8, nod=-16, hyy=-2),
    K(fn=(-8, 2, -8, -50), ff=(5, 5, 8, -30), lean=-6, twist=30, hip=8, hn=(-6, 44, -20), hf=(2, 90, 20), sd=(-.7, .7, .1), lag=4, angry=1, mouth=.2, nod=-8)])
DOWNCUT = (2, [   # John on the way down: one long cut from over his head to below his feet, out in front of him
    K(fn=(-14, 8, -8, -40), ff=(13, 16, 8, 14), lean=-12, twist=-26, hip=-8, two=0, hn=(22, 44, -18), hf=(-4, 95, 12), sd=(-.62, .78, .1), lag=2, lift=8, angry=1, mouth=.5, nod=-6),
    K(fn=(-16, 9, -8, -46), ff=(15, 18, 8, 16), lean=-15, twist=-30, hip=-10, two=0, hn=(26, 48, -16), hf=(-10, 94, 13), sd=(-.88, .46, .1), lag=2, lift=10, angry=1, mouth=.8, nod=-6),
    K(fn=(-24, 13, -8, -64), ff=(9, 11, 8, 0), px=6, lean=22, twist=24, hip=12, two=0, hn=(-14, 46, -20), hf=(38, 54, 6), sd=(.96, -.28, .0), lag=10, lift=18, angry=1, mouth=1, hx=2, nod=-6),
    K(fn=(-26, 15, -8, -68), ff=(3, 9, 8, -12), px=7, lean=34, twist=36, hip=16, two=0, hn=(-14, 46, -20), hf=(27, 27, 3), sd=(.30, -.95, .0), lag=12, lift=22, angry=1, mouth=.9, hx=3, nod=-8),
    K(fn=(-22, 13, -8, -56), ff=(4, 9, 8, -10), px=5, lean=29, twist=30, hip=12, two=0, hn=(-14, 46, -20), hf=(24, 28, 4), sd=(.22, -.97, .0), lag=9, lift=16, angry=1, mouth=.4, hx=2, nod=-6)])
# ------------------------------------------------------------------------------------------------ two-handers (Jane's rifle, Jragon's axe): wound up over the near shoulder, where both arms can really reach, then driven across to the front
def both(S, new): return S[0], [dict(o, two=1, **n) for o, n in zip(S[1], new)]
CHOP2 = both(CHOP, [K(hf=(17, 47, -3), sd=(.25, .95, -.1), twist=12), K(hf=(7, 57, -14), sd=(-.58, .66, -.48), twist=34, hip=12), K(hf=(4, 60, -16), sd=(-.66, .68, -.32), twist=44, hip=18), K(hf=(33, 47, 0), sd=(.99, .10, 0), twist=-4, hip=0),
    K(hf=(28, 32, 5), sd=(.72, -.68, .1), twist=-18, hip=-6), K(hf=(24, 30, 5), sd=(.72, -.68, .1), twist=-16, hip=-6), K(hf=(18, 39, 1), sd=(.86, .48, 0), twist=0, hip=0)])
RISE2 = both(RISE, [K(hf=(11, 37, -11), sd=(-.35, -.75, -.3), twist=26, hip=8), K(hf=(5, 34, -16), sd=(-.86, -.30, -.3), twist=42, hip=14), K(hf=(18, 31, -8), sd=(.45, -.86, -.1), twist=16, hip=6), K(hf=(32, 58, 2), sd=(.80, .60, 0), twist=-8, hip=-2),
    K(hf=(24, 72, 6), sd=(.28, .95, .05), twist=-20, hip=-8), K(hf=(20, 66, 5), sd=(.12, .98, .05), twist=-14, hip=-5)])
SLAM2 = both(SLAM, [K(hf=(12, 40, -11), sd=(-.55, .62, -.55), twist=24), K(hf=(7, 58, -14), sd=(-.60, .64, -.48), twist=32), K(hf=(4, 61, -16), sd=(-.76, .54, -.36), twist=42), K(hf=(3, 61, -16), sd=(-.66, .70, -.28), twist=44),
    K(hf=(36, 37, 0), sd=(.98, -.16, 0), twist=-2, hip=2), K(hf=(32, 31, 3), sd=(.84, -.54, 0), twist=-8, hip=0), K(hf=(30, 31, 3), sd=(.84, -.54, 0), twist=-8, hip=0), K(hf=(19, 38, 1), sd=(.84, .52, 0), twist=0)])
AIR2 = both(AIR, [K(hf=(8, 57, -12), sd=(-.50, .74, -.45), twist=20), K(hf=(4, 60, -15), sd=(-.80, .48, -.36), twist=38), K(hf=(4, 60, -15), sd=(-.66, .70, -.28), twist=42), K(hf=(33, 53, 1), sd=(.99, .12, 0), twist=-4), K(hf=(27, 35, 4), sd=(.55, -.83, 0), twist=-16), K(hf=(22, 36, 4), sd=(.5, -.86, 0), twist=-10)])
# ------------------------------------------------------------------------------------------------ claws, fists and arms
RAKE = (3, [      # one claw drawn back beside the head with a bent elbow, then down across the front; the other arm stays bent at the ribs
    K(fn=(-8, 0, -10), ff=(7, 0, 10), px=-2, py=-6, lean=8, twist=-14, hn=(18, 42, -18), hf=(8, 58, 25), lag=0, angry=1, mouth=.2),
    K(fn=(-10, 0, -10), ff=(6, 0, 10), px=-4, py=-6, lean=2, twist=-28, hip=-12, hn=(21, 43, -17), hf=(1, 72, 27), lag=-3, angry=1, mouth=.3, hyy=-1),
    K(fn=(-11, 0, -10), ff=(10, 5, 10, 12), px=-4, py=-6, lean=1, twist=-32, hip=-14, hn=(22, 44, -16), hf=(0, 75, 27), lag=-4, angry=1, mouth=.6, hyy=-1),
    K(fn=(-14, 0, -10, -22), ff=(21, 0, 10), px=11, py=-9, lean=21, twist=30, hip=16, hn=(3, 36, -24), hf=(36, 48, 7), lag=11, sway=-4, angry=1, mouth=1, hx=2),
    K(fn=(-14, 0, -10, -26), ff=(22, 0, 10), px=12, py=-10, lean=24, twist=36, hip=20, hn=(1, 36, -25), hf=(29, 28, 0), lag=10, sway=-4, angry=1, mouth=.8, hx=2),
    K(fn=(-12, 0, -10, -18), ff=(20, 0, 10), px=10, py=-9, lean=20, twist=28, hip=14, hn=(3, 36, -23), hf=(24, 27, 4), lag=6, angry=1, mouth=.4, hx=2),
    K(fn=(-7, 0, -9), ff=(10, 0, 9), px=4, py=-5, lean=13, twist=10, hn=(8, 38, -20), hf=(18, 40, 16), lag=2, angry=1)])
UPPER = (3, [
    K(fn=(-8, 0, -10), ff=(8, 0, 10), py=-10, lean=20, twist=24, hip=10, hf=(24, 44, 12), hn=(-6, 34, -24), lag=1, angry=1, mouth=.2),
    K(fn=(-8, 0, -10), ff=(9, 0, 10), px=-3, py=-14, lean=25, twist=42, hip=16, hf=(27, 46, 8), hn=(-16, 28, -25), lag=-2, angry=1, mouth=.4, hyy=1),
    K(fn=(-10, 0, -10), ff=(12, 4, 10, 10), px=0, py=-13, lean=22, twist=24, hip=10, hf=(20, 44, 14), hn=(8, 22, -24), lag=4, angry=1, mouth=.6),
    K(fn=(-14, 4, -10, -30), ff=(18, 5, 10), gy=5, px=13, py=0, lean=3, twist=-32, hip=-16, hf=(-12, 46, 23), hn=(33, 64, -9), lag=11, sway=4, angry=1, mouth=1, nod=-8),
    K(fn=(-13, 6, -10, -40), ff=(15, 7, 10), gy=9, px=14, py=2, lean=-9, twist=-46, hip=-20, hf=(-16, 50, 23), hn=(20, 80, -20), lag=9, lift=6, sway=4, angry=1, mouth=.9, nod=-14, hyy=-1),
    K(fn=(-9, 0, -10), ff=(12, 0, 10), px=9, py=-4, lean=3, twist=-24, hip=-8, hf=(4, 42, 22), hn=(4, 66, -27), lag=3, angry=1, mouth=.3)])
MAUL = (4, [      # pounce with both claws
    K(fn=(-9, 0, -10), ff=(8, 0, 10), py=-14, lean=26, hf=(6, 30, 20), hn=(0, 28, -22), lag=1, angry=1, mouth=.2, hyy=1),
    K(fn=(-12, 1, -10, -40), ff=(8, 5, 10), gy=10, py=2, lean=-4, hf=(-2, 82, 25), hn=(-10, 76, -28), lag=2, angry=1, mouth=.6, nod=-10),
    K(fn=(-18, 11, -10, -60), ff=(12, 15, 10, 10), gy=22, px=4, lean=-13, hf=(-11, 88, 26), hn=(-19, 80, -28), lag=-2, angry=1, mouth=.9, nod=-10),
    K(fn=(-19, 13, -10, -60), ff=(16, 15, 10, 14), gy=19, px=9, lean=-8, hf=(-9, 90, 26), hn=(-18, 82, -28), lag=-2, angry=1, mouth=1, nod=-6),
    K(fn=(-16, 0, -11, -34), ff=(23, 0, 11), px=17, py=-17, lean=39, twist=5, hf=(38, 36, 9), hn=(34, 32, -15), lag=16, lift=14, angry=1, mouth=1, hx=4, hyy=-3),
    K(fn=(-16, 0, -11, -34), ff=(23, 0, 11), px=18, py=-19, lean=43, twist=5, hf=(31, 14, 12), hn=(26, 11, -18), lag=12, lift=4, angry=1, mouth=.8, hx=4, hyy=-3),
    K(fn=(-14, 0, -11, -24), ff=(22, 0, 11), px=15, py=-16, lean=35, twist=4, hf=(28, 16, 13), hn=(22, 14, -19), lag=6, angry=1, mouth=.4, hx=3, hyy=-2),
    K(fn=(-8, 0, -10), ff=(10, 0, 10), px=5, py=-7, lean=17, hf=(18, 36, 17), hn=(12, 34, -20), lag=2, angry=1)])
# ---- Jaggy: a street fighter with claws. He squares up low and wide and hooks from the side, then jumps in with one hand (as a wolf: one long lunge)
HOOK = (3, [      # the near hand swings round from far behind him, flat and wide, right through whoever is in front
    K(fn=(-14, 0, -11, -8), ff=(12, 0, 12), px=0, py=-13, lean=20, twist=26, hip=10, hf=(25, 46, 15), hn=(-4, 36, -26), nod=-6, lag=0, angry=1, mouth=.3),
    K(fn=(-15, 0, -11, -10), ff=(12, 0, 12), px=-4, py=-16, lean=20, twist=50, hip=22, hf=(28, 48, 10), hn=(-26, 44, -30), nod=-7, lag=-3, angry=1, mouth=.6, hyy=1),
    K(fn=(-15, 0, -11, -12), ff=(14, 5, 12, 10), px=-4, py=-16, lean=18, twist=56, hip=24, hf=(29, 48, 10), hn=(-31, 50, -30), nod=-7, lag=-4, angry=1, mouth=.9, hyy=1),
    K(fn=(-24, 0, -11, -38), ff=(27, 0, 12), px=16, py=-15, lean=15, twist=-36, hip=-18, hf=(-14, 38, 27), hn=(45, 42, -9), nod=-9, lag=16, sway=5, angry=1, mouth=1, hx=3),
    K(fn=(-24, 0, -11, -40), ff=(27, 0, 12), px=17, py=-16, lean=17, twist=-48, hip=-24, hf=(-22, 38, 27), hn=(33, 29, -12), nod=-9, lag=14, sway=7, angry=1, mouth=.9, hx=3),
    K(fn=(-19, 0, -11, -26), ff=(22, 0, 12), px=11, py=-15, lean=18, twist=-32, hip=-14, hf=(-14, 38, 27), hn=(25, 26, -17), nod=-8, lag=6, sway=3, angry=1, mouth=.5, hx=2),
    K(fn=(-14, 0, -11, -8), ff=(13, 0, 12), px=5, py=-13, lean=19, twist=-14, hf=(10, 46, 25), hn=(17, 29, -22), nod=-6, lag=2, angry=1, mouth=.3)])
BACKRAKE = (3, [  # and the far hand after it, over the top and down, with a stamp
    K(fn=(-13, 0, -11, -8), ff=(11, 0, 12), px=1, py=-13, lean=16, twist=-30, hip=-12, hn=(25, 32, -19), hf=(-4, 66, 26), nod=-6, lag=1, angry=1, mouth=.4),
    K(fn=(-15, 0, -11, -14), ff=(13, 9, 12, 14), px=-2, py=-12, lean=6, twist=-46, hip=-18, hn=(28, 31, -18), hf=(-16, 80, 26), nod=-4, lag=-3, angry=1, mouth=.7),
    K(fn=(-16, 0, -11, -18), ff=(17, 12, 12, 16), px=0, py=-11, lean=3, twist=-50, hip=-20, hn=(30, 32, -18), hf=(-20, 82, 26), nod=-4, lag=-4, angry=1, mouth=1),
    K(fn=(-24, 0, -11, -40), ff=(27, 0, 12), px=17, py=-19, lean=34, twist=40, hip=20, hn=(-22, 50, -27), hf=(41, 42, 6), nod=-12, lag=17, lift=6, sway=-5, angry=1, mouth=1, hx=4),
    K(fn=(-24, 0, -11, -40), ff=(27, 0, 12), px=18, py=-20, lean=38, twist=52, hip=24, hn=(-25, 53, -27), hf=(28, 19, -3), nod=-13, lag=14, lift=4, sway=-6, angry=1, mouth=.9, hx=4),
    K(fn=(-17, 0, -11, -20), ff=(20, 0, 12), px=11, py=-16, lean=28, twist=28, hip=12, hn=(-10, 46, -26), hf=(24, 26, 6), nod=-9, lag=5, angry=1, mouth=.4, hx=2)])
LEAP1 = (4, [     # the last one: a high jump with one hand drawn right back, and down with his whole weight in it
    K(fn=(-15, 0, -11, -14), ff=(11, 0, 12), px=-2, py=-21, lean=34, twist=24, hip=8, hf=(26, 28, 16), hn=(-10, 20, -27), nod=-16, lag=1, angry=1, mouth=.4, hyy=1),
    K(fn=(-22, 6, -10, -58), ff=(16, 13, 11, 12), gy=17, px=4, py=0, lean=6, twist=40, hip=16, hf=(36, 58, 12), hn=(-24, 62, -31), nod=-7, lag=0, lift=8, angry=1, mouth=.8),
    K(fn=(-28, 14, -10, -74), ff=(22, 22, 11, 20), gy=27, px=8, lean=-4, twist=52, hip=22, hf=(38, 60, 10), hn=(-30, 74, -31), nod=-5, lag=-2, lift=12, angry=1, mouth=1),
    K(fn=(-28, 15, -10, -74), ff=(24, 21, 11, 22), gy=23, px=13, lean=0, twist=52, hip=22, hf=(38, 56, 10), hn=(-31, 76, -30), nod=-7, lag=1, lift=12, angry=1, mouth=1),
    K(fn=(-32, 2, -11, -56), ff=(25, 0, 12), px=23, py=-21, lean=29, twist=-36, hip=-20, hf=(-20, 32, 28), hn=(47, 30, -9), nod=-12, lag=20, lift=14, sway=4, angry=1, mouth=1, hx=5, hyy=-2),
    K(fn=(-31, 0, -11, -52), ff=(25, 0, 12), px=24, py=-24, lean=36, twist=-46, hip=-24, hf=(-24, 34, 28), hn=(35, 8, -12), nod=-14, lag=15, lift=6, sway=6, angry=1, mouth=.9, hx=5, hyy=-2),
    K(fn=(-25, 0, -11, -36), ff=(21, 0, 12), px=18, py=-22, lean=33, twist=-28, hip=-14, hf=(-12, 34, 27), hn=(30, 8, -17), nod=-13, lag=7, angry=1, mouth=.5, hx=3, hyy=-1),
    K(fn=(-14, 0, -11, -10), ff=(12, 0, 12), px=6, py=-13, lean=22, twist=-4, hf=(20, 40, 20), hn=(15, 27, -22), nod=-8, lag=2, angry=1, mouth=.3)])
LUNGE_W = (4, [   # the wolf's last blow: right down on his haunches with the near claw hauled back behind him, then one long, flat lunge and the whole arm comes over and goes through whoever is there
    K(fn=(-17, 0, -12, -16), ff=(9, 0, 12), px=-5, py=-20, lean=42, twist=24, hip=8, hf=(28, 24, 18), hn=(-8, 24, -28), nod=-15, lag=1, angry=1, mouth=.5, hyy=1),
    K(fn=(-20, 0, -12, -26), ff=(8, 0, 12), px=-9, py=-23, lean=38, twist=44, hip=18, hf=(34, 32, 13), hn=(-32, 42, -31), nod=-13, lag=-3, angry=1, mouth=.8, hyy=1),
    K(fn=(-21, 0, -12, -30), ff=(9, 0, 12), px=-11, py=-24, lean=35, twist=54, hip=22, hf=(35, 35, 12), hn=(-38, 52, -31), nod=-12, lag=-4, angry=1, mouth=1.1, hyy=1),
    K(fn=(-34, 6, -11, -64), ff=(18, 15, 12, 14), gy=8, px=6, py=-15, lean=26, twist=40, hip=16, hf=(34, 40, 14), hn=(-34, 74, -31), nod=-10, lag=10, lift=10, angry=1, mouth=1.2, hx=1),
    K(fn=(-44, 4, -11, -64), ff=(36, 0, 12), px=24, py=-21, lean=9, twist=-52, hip=-28, hf=(-28, 34, 29), hn=(66, 37, -16), nod=-9, lag=24, lift=16, sway=5, angry=1, mouth=1.2, hx=-5, hyy=2),
    K(fn=(-43, 1, -11, -60), ff=(36, 0, 12), px=26, py=-23, lean=20, twist=-56, hip=-30, hf=(-30, 35, 29), hn=(60, 12, -15), nod=-10, lag=18, lift=8, sway=8, angry=1, mouth=1, hx=-3, hyy=1),
    K(fn=(-32, 0, -11, -42), ff=(27, 0, 12), px=19, py=-22, lean=32, twist=-32, hip=-16, hf=(-14, 32, 28), hn=(34, 8, -18), nod=-12, lag=8, sway=3, angry=1, mouth=.6, hx=2, hyy=-1),
    K(fn=(-16, 0, -11, -12), ff=(12, 0, 12), px=7, py=-15, lean=30, twist=-6, hf=(21, 36, 20), hn=(16, 27, -22), nod=-14, lag=2, angry=1, mouth=.35)])
def beast(S, d=7):      # the same blow, lower and heavier: for the wolf
    return S[0], [dict(o, lean=o.get('lean', 0) + d, py=o.get('py', 0) - 3, nod=o.get('nod', 0) - d, lag=o.get('lag', 0) * 1.25, px=o.get('px', 0) * 1.1, mouth=min(1.15, o.get('mouth', 0) + .2)) for o in S[1]]
AIRCLAW = (3, [
    K(fn=(-12, 8, -9, -30), ff=(12, 15, 9, 10), lean=0, twist=-14, hf=(0, 80, 25), hn=(12, 48, -20), lag=4, angry=1, mouth=.2),
    K(fn=(-17, 11, -9, -50), ff=(14, 18, 9, 14), lean=-12, twist=-32, hf=(-13, 84, 26), hn=(20, 48, -17), lag=0, angry=1, mouth=.4, nod=-6),
    K(fn=(-18, 12, -9, -54), ff=(15, 18, 9, 14), lean=-15, twist=-38, hf=(-17, 82, 26), hn=(24, 50, -14), lag=-1, angry=1, mouth=.7, nod=-6),
    K(fn=(-22, 15, -9, -62), ff=(5, 9, 9, -10), px=5, lean=29, twist=36, hf=(37, 54, 5), hn=(-15, 56, -24), lag=12, lift=10, angry=1, mouth=1, hx=3),
    K(fn=(-23, 16, -9, -64), ff=(-2, 8, 9, -20), px=6, lean=36, twist=48, hf=(27, 27, -3), hn=(-18, 60, -24), lag=12, lift=14, angry=1, mouth=.8, hx=3),
    K(fn=(-16, 10, -9, -40), ff=(3, 8, 9), px=3, lean=22, twist=26, hf=(22, 30, 6), hn=(-8, 50, -22), lag=8, lift=8, angry=1, mouth=.3)])
FLAIL = (3, [     # shambling double-arm swipe: arms heave up and back, then the whole body falls into the blow
    K(fn=(-6, 0, -8), ff=(5, 0, 8), px=-1, py=-2, lean=-1, twist=-12, hf=(14, 74, 20), hn=(4, 62, -24), lag=1, angry=1, mouth=.4, hx=1),
    K(fn=(-7, 0, -8), ff=(5, 0, 8), px=-4, py=-2, lean=-10, twist=-24, hip=-8, hf=(-3, 84, 23), hn=(-11, 74, -28), lag=-2, angry=1, mouth=.7, hyy=-1, nod=-8),
    K(fn=(-8, 0, -8), ff=(7, 5, 8, 10), px=-5, py=-2, lean=-14, twist=-30, hip=-10, hf=(-9, 86, 24), hn=(-17, 76, -28), lag=-3, angry=1, mouth=.9, hyy=-1, nod=-10),
    K(fn=(-14, 0, -8, -20), ff=(20, 0, 8), px=11, py=-9, lean=27, twist=26, hip=10, hf=(36, 46, 5), hn=(30, 42, -14), lag=11, angry=1, mouth=1, hx=3),
    K(fn=(-14, 0, -8, -22), ff=(21, 0, 8), px=13, py=-11, lean=34, twist=34, hip=12, hf=(28, 21, -2), hn=(23, 20, -19), lag=10, angry=1, mouth=.7, hx=3),
    K(fn=(-8, 0, -8), ff=(12, 0, 8), px=6, py=-5, lean=16, twist=14, hf=(24, 40, 10), hn=(18, 36, -17), lag=3, mouth=.4, hx=1)])
# ------------------------------------------------------------------------------------------------ dash attacks: melee pressed during a dash. Six frames, the blow lands on the third
THRUST = [        # John (and Jones with the spell sword): a fencer's lunge, blade first, everything behind it in one line
    K(fn=(-17, 4, -9, -42), ff=(13, 6, 9, 12), px=2, py=-8, lean=22, twist=-38, hip=-12, hn=(22, 48, -13), hf=(-9, 45, 21), sd=(.99, .10, .06), lag=12, angry=1, mouth=.2),
    K(fn=(-25, 6, -9, -58), ff=(21, 7, 9, 14), px=8, py=-9, lean=27, twist=-12, hip=0, hn=(6, 46, -20), hf=(15, 49, 15), sd=(1, .05, .02), lag=17, sway=2, angry=1, mouth=.6, hx=1),
    K(fn=(-27, 1, -9, -46), ff=(28, 0, 9), px=15, py=-14, lean=33, twist=44, hip=22, hn=(-24, 60, -22), hf=(44, 47, 3), sd=(1, -.02, 0), lag=19, lift=8, sway=-3, angry=1, mouth=1, hx=3, hyy=-1),
    K(fn=(-26, 1, -9, -46), ff=(29, 0, 9), px=16, py=-15, lean=34, twist=46, hip=22, hn=(-24, 57, -22), hf=(43, 45, 3), sd=(1, -.05, 0), lag=14, lift=4, sway=-4, angry=1, mouth=.9, hx=3, hyy=-1),
    K(fn=(-18, 0, -9, -28), ff=(24, 0, 9), px=12, py=-11, lean=21, twist=32, hip=14, hn=(-12, 48, -21), hf=(30, 43, 7), sd=(.98, .12, .04), lag=7, angry=1, mouth=.3, hx=1),
    K(fn=(-7, 0, -8), ff=(11, 0, 8), px=4, py=-4, lean=8, twist=12, hip=4, hn=(1, 36, -18), hf=(19, 38, 12), sd=(.86, .5, .08), lag=2, angry=1)]
SLIDE = [         # Jane: down on one hand and in under them, boot first, the rifle held clear behind her
    K(fn=(-12, 2, -9, -30), ff=(18, 8, 8, 14), px=1, py=-13, lean=2, twist=-6, hn=(-10, 30, -20), hf=(4, 48, 20), sd=(-.40, .90, .1), lag=8, angry=1, mouth=.2),
    K(fn=(3, 1, -10, 12), ff=(29, 6, 7, 30), px=-3, py=-22, lean=-30, twist=-14, hip=-6, hn=(-24, 12, -21), hf=(-6, 50, 22), sd=(-.70, .70, .1), lag=9, lift=8, angry=1, mouth=.6, nod=4, hx=-1),
    K(fn=(6, 1, -10, 16), ff=(40, 5, 6, 40), px=-4, py=-26, lean=-46, twist=-18, hip=-8, hn=(-31, 5, -21), hf=(-14, 48, 23), sd=(-.84, .52, .1), lag=11, lift=8, angry=1, mouth=1, nod=6, hx=-2),
    K(fn=(6, 1, -10, 16), ff=(40, 5, 6, 38), px=-4, py=-26, lean=-45, twist=-18, hip=-8, hn=(-31, 5, -21), hf=(-14, 47, 23), sd=(-.86, .48, .1), lag=9, lift=8, sway=2, angry=1, mouth=.9, nod=6, hx=-2),
    K(fn=(-4, 0, -10), ff=(22, 0, 8), px=2, py=-17, lean=2, twist=-8, hn=(-14, 22, -20), hf=(8, 46, 18), sd=(.1, .98, .1), lag=5, lift=5, angry=1, mouth=.4, nod=2),
    K(fn=(-5, 0, -8), ff=(8, 0, 8), px=2, py=-5, lean=6, twist=-6, hn=(8, 36, -14), hf=(20, 41, 10), sd=(.80, .58, .12), lag=2, angry=1)]
PALM = [          # Jones: the rune gauntlet does the work, a straight punch from the back foot with the staff trailing
    K(fn=(-16, 4, -9, -40), ff=(12, 6, 9, 12), px=1, py=-7, lean=12, twist=30, hip=12, hn=(-20, 48, -24), hf=(20, 44, 17), sd=(.30, .95, .1), lag=11, angry=1, mouth=.2),
    K(fn=(-24, 6, -9, -56), ff=(20, 7, 9, 14), px=7, py=-9, lean=16, twist=8, hip=4, hn=(-4, 50, -27), hf=(6, 42, 22), sd=(-.24, .96, .1), lag=16, angry=1, mouth=.6),
    K(fn=(-27, 1, -9, -46), ff=(27, 0, 9), px=9, py=-13, lean=9, twist=-48, hip=-20, hn=(52, 51, -13), hf=(-22, 42, 22), sd=(-.80, .59, .1), lag=18, lift=8, sway=3, angry=1, mouth=1, hx=-3, nod=-3),
    K(fn=(-26, 1, -9, -46), ff=(28, 0, 9), px=10, py=-14, lean=10, twist=-50, hip=-20, hn=(52, 50, -13), hf=(-23, 43, 22), sd=(-.84, .53, .1), lag=13, lift=4, sway=4, angry=1, mouth=.9, hx=-3, nod=-3),
    K(fn=(-17, 0, -9, -26), ff=(23, 0, 9), px=9, py=-10, lean=9, twist=-26, hip=-8, hn=(32, 46, -20), hf=(0, 40, 22), sd=(-.25, .96, .1), lag=6, angry=1, mouth=.3, hx=-1),
    K(fn=(-6, 0, -8), ff=(10, 0, 8), px=3, py=-3, lean=5, twist=-4, hn=(4, 38, -21), hf=(19, 39, 16), sd=(.10, .99, .05), lag=2, angry=1)]
POUNCE = [        # Jaggy, man and wolf: off all fours, stretched flat in the air, both claws coming down together
    K(fn=(-16, 3, -10, -44), ff=(6, 1, 10), px=0, py=-15, lean=38, hf=(6, 26, 22), hn=(-2, 24, -24), lag=6, angry=1, mouth=.4, nod=-10),
    K(fn=(-30, 13, -9, -70), ff=(-20, 10, 9, -62), gy=9, px=5, py=-3, lean=46, hf=(20, 82, 20), hn=(10, 80, -24), lag=15, lift=8, angry=1, mouth=.9, nod=-16, hx=1),
    K(fn=(-33, 16, -9, -74), ff=(-22, 13, 9, -66), gy=9, px=12, py=-7, lean=60, twist=6, hf=(46, 40, 9), hn=(40, 34, -15), lag=18, lift=12, angry=1, mouth=1, nod=-22, hx=3),
    K(fn=(-24, 7, -10, -58), ff=(4, 5, 10, -10), gy=3, px=16, py=-14, lean=52, twist=5, hf=(38, 18, 11), hn=(33, 14, -17), lag=15, lift=8, angry=1, mouth=1, nod=-16, hx=3),
    K(fn=(-15, 0, -11, -28), ff=(21, 0, 11), px=15, py=-17, lean=38, twist=4, hf=(29, 14, 13), hn=(23, 12, -19), lag=8, angry=1, mouth=.5, hx=3, hyy=-2),
    K(fn=(-8, 0, -10), ff=(10, 0, 10), px=5, py=-7, lean=17, hf=(18, 36, 17), hn=(12, 34, -20), lag=2, angry=1)]
CHARGE = [        # Jragon: head down, near shoulder first, the axe dragged along behind
    K(fn=(-14, 0, -11, -20), ff=(9, 8, 11, 12), px=0, py=-9, lean=24, twist=-26, hip=-8, hn=(20, 36, -20), hf=(-6, 34, 25), sd=(-.55, .80, .2), lag=8, angry=1, mouth=.2, nod=10),
    K(fn=(12, 10, -11, 14), ff=(-20, 5, 11, -48), px=7, py=-11, lean=36, twist=-34, hip=-14, hn=(20, 26, -20), hf=(-17, 30, 25), sd=(-.86, .48, .2), lag=14, angry=1, mouth=.6, nod=10, hx=5, hyy=1),
    K(fn=(-25, 5, -11, -52), ff=(23, 0, 11), px=15, py=-15, lean=44, twist=-40, hip=-18, hn=(19, 25, -20), hf=(-21, 32, 25), sd=(-.92, .36, .2), lag=17, angry=1, mouth=1, nod=12, hx=8, hyy=1),
    K(fn=(-26, 3, -11, -48), ff=(24, 0, 11), px=16, py=-16, lean=45, twist=-42, hip=-18, hn=(19, 24, -20), hf=(-21, 34, 25), sd=(-.92, .38, .2), lag=13, sway=2, angry=1, mouth=1, nod=12, hx=8, hyy=1),
    K(fn=(-16, 0, -11, -24), ff=(21, 0, 11), px=11, py=-11, lean=26, twist=-28, hip=-8, hn=(20, 36, -20), hf=(-4, 34, 25), sd=(-.45, .87, .2), lag=6, angry=1, mouth=.4, nod=8, hx=2),
    K(fn=(-8, 0, -11), ff=(9, 0, 11), px=4, py=-4, lean=10, twist=-6, hn=(8, 34, -22), hf=(18, 38, 21), sd=(.35, .92, .16), lag=2, angry=1)]
DASHERS = dict(john=THRUST, jane=SLIDE, jones=PALM, jaggy=POUNCE, jaggy_ww=POUNCE, jragon=CHARGE)
def dash(st, anim, i):
    T = THRUST if anim.endswith('_sw') else DASHERS[st['id'] + ('2' if st.get('mood') == 2 else '')]; a = int(min(len(T) - 1, i)); p = mix(T[a], T[min(len(T) - 1, a + 1)], i - a)
    p.update(two=False, noclear=1, ph=i * .7, trail=int(T is POUNCE and 1.5 <= i < 4)); p['weapon'] = st.get('weapon')
    if T is SLIDE: p.update(club=1, floor=1)
    if T is PALM and 1 <= i <= 3: p['gl'] = 1
    if st.get('k', 1) > 1.15: p['px'] *= .7
    for h in ('hf', 'hn'): p[h] = (p[h][0] + max(0, p['px']) * (1 if p[h][0] > 0 else 0), *p[h][1:])
    return p
# ------------------------------------------------------------------------------------------------ the big versions, for Jane, Jones, Jragon and Jerome: the same blows with the whole body thrown into them.
# flip tilts the body about its middle (+ = backwards), gy lifts it off the ground: he winds up leaning right back on one leg and comes down in one long diagonal
def big(S, kind='chop', w=1.0):
    ks, T = S; out = []
    for k, o in enumerate(T):
        p = dict(o); g = lambda n, d=0: o.get(n, d); a = k / ks if k < ks else 0; b = max(0, 1 - (k - ks) / max(1, len(T) - 1 - ks)) if k >= ks else 0; fn, ff = (tuple(o['fn']) + (0,))[:4], (tuple(o['ff']) + (0,))[:4]; last = k == ks - 1
        p['lag'] = g('lag') * 1.45; p['sway'] = g('sway') * 1.4; p['twist'] = g('twist') * 1.1; p['hip'] = g('hip') * 1.2
        if kind == 'rise':      # down into a deep crouch, then up off the ground with it, bent back like a bow
            p.update(py=g('py') - 4 * a * w - (0 if b < 1 else -1), flip=(-9 * a if k < ks else [7, 15, 9, 3][min(3, k - ks)]) * w, gy=(2 * a if k < ks else [9, 15, 7, 0][min(3, k - ks)]) * w)
            if k < ks: p['fn'] = (fn[0] - 7 * a, fn[1] + 2 * a, fn[2], fn[3] - 16 * a); p['ff'] = (ff[0] + 6 * a, ff[1], ff[2], ff[3])
            else: q = min(1, b * 1.3); p['fn'] = (fn[0] - 6 * q, fn[1] + 5 * q, fn[2], fn[3] - 26 * q); p['ff'] = (ff[0] - 3 * q, ff[1] + 9 * q, ff[2], ff[3] - 12 * q); p['lift'] = g('lift') - 5 * q
        elif k < ks:
            hop = 1 if kind == 'slam' else 0; p.update(flip=(11 * a if not hop else [0, 8, 20, 13][min(3, k)]) * w, gy=g('gy') * 1.35 + (4 * a if not hop else 0), py=g('py') * (1.25 if k == 0 or not hop else 1), lean=g('lean') * 1.1)
            p['fn'] = (fn[0] - 5 * a, fn[1], fn[2], fn[3] - 8 * a); p['ff'] = (ff[0] + 8 * a, ff[1] + (9 if last and not hop else 5 * a if hop else 0), ff[2], ff[3] + 12 * a)
        else:
            f = {0: 1, 1: .92, 2: .6, 3: .22}.get(k - ks, 0) * w; hop = kind == 'slam'; p.update(flip=(-19 if hop else -16) * f, gy=(10 if hop else 9) * f, py=g('py') - 5 * f, px=g('px') + 6 * f, lean=g('lean') + (-9 if hop else 1) * f, nod=g('nod') - (13 if hop else 9) * f, hyy=g('hyy') + (3 if hop else 1) * f, lift=g('lift') + 9 * f, mouth=max(g('mouth'), .9 * f))
            p['fn'] = (fn[0] - 11 * f, fn[1] + 2 * f, fn[2], fn[3] - 24 * f); p['ff'] = (ff[0] + 7 * f, ff[1], ff[2], ff[3])
        out.append(p)
    return ks, out
def snap(T, ks, i, n, h):      # like sample, but the wind-up is held to the very last moment and the blow itself takes a single frame
    i = max(0.0, min(n - 1.0, i)); k = i * (ks - .9) / (h - 1) if i <= h - 1 else ks - .9 + (i - h + 1) * .9 if i <= h else ks + (i - h) * (len(T) - 1 - ks) / max(1, n - 1 - h); a = int(k); return dict(T[a]) if a >= len(T) - 1 else mix(T[a], T[a + 1], k - a)
def glide(T, ks, i, n, h):
    """Jracula: no pose is ever jumped over. He draws back slowly, hangs there for a moment, whips through in about three frames and runs out softly; the corners between the key poses are rounded off"""
    i = max(0.0, min(n - 1.0, i)); a = h - 2.6; e = lambda u: 1 - (1 - u) ** 1.8
    if i <= a: u = i / a; k = (ks - 1) * u * u * (3 - 2 * u)
    elif i <= h: k = ks - 1 + ((i - a) / (h - a)) ** 1.35
    else: k = ks + (len(T) - 1 - ks) * (lambda u: .35 * u + .65 * e(u))((i - h) / max(1, n - 1 - h))
    at = lambda q: (lambda q, b: dict(T[b]) if b >= len(T) - 1 else mix(T[b], T[b + 1], q - b))(max(0.0, min(len(T) - 1.0, q)), int(max(0.0, min(len(T) - 1.0, q)))); w = .34 * min(1, abs(k - ks) / .5); return mix(mix(at(k - w), at(k + w), .5), at(k), .5)
# ------------------------------------------------------------------------------------------------ who uses what: anim -> (set, strike frame, extra pose values)
BIG = dict(big=1)
def table(st):
    i = st['id']; z = st.get('stance')
    if i == 'john': return dict(melee=(CHOP, 3), melee2=(RISE, 3), melee3=(SWEEP, 4, dict(wtrail=13)), jup=(JUP, 2), jmelee=(DOWNCUT, 2))
    if i == 'jane': return dict(melee=(big(CHOP2), 4, BIG), melee2=(big(RISE2, 'rise'), 5, BIG), melee3=(big(SLAM2, 'slam'), 6, BIG), jmelee=(AIR2, 3))
    if i == 'jones': return dict(melee=(big(CHOP), 4, dict(BIG, two=1)), melee2=(big(RISE, 'rise'), 5, dict(BIG, two=1)), melee3=(big(SLAM, 'slam'), 6, BIG), jmelee=(AIR, 3), slam=(SLAM, 5, dict(aura=((154, 122, 255), 13))), combo=(SLAM, 3, dict(aura=((106, 170, 255), 13))), melee_sw=(CHOP, 2), melee2_sw=(RISE, 4), melee3_sw=(SLAM, 4, dict(spin=1)), jmelee_sw=(AIR, 3))
    if i.startswith('angel'): return dict(swing=(CHOP, 3))
    if i == 'juno': import juno; return juno.table(st)
    if i == 'jracula': import jracula; return jracula.table(st)
    if i == 'jerome': import jerome; return dict(melee=(big(CHOP), 4, BIG), melee2=(big(jerome.BACK, 'rise', .8), 5, BIG), melee3=(big(SLAM, 'slam'), 6, BIG), jmelee=(AIR, 3))
    if i == 'jaggy_ww': return dict(melee=(beast(HOOK), 3, dict(th=-1)), melee2=(beast(BACKRAKE), 3, dict(th=1)), melee3=(LUNGE_W, 4, dict(th=-1)), jmelee=(AIRCLAW, 3, dict(th=1)))
    if i == 'jaggy': return dict(melee=(HOOK, 3, dict(th=-1)), melee2=(BACKRAKE, 3, dict(th=1)), melee3=(LEAP1, 4, dict(th=-1)), jmelee=(AIRCLAW, 3, dict(th=1)))
    if i == 'jragon': return dict(melee=(big(CHOP2), 5, BIG), melee2=(big(RISE, 'rise'), 5, dict(BIG, two=1)), melee3=(big(SLAM2, 'slam'), 6, BIG), jmelee=(AIR2, 3), special=(SLAM2, 5, dict(aura=((255, 90, 26), 13))))
    if i in ('skeleton', 'pirate'): return dict(swing=(CHOP, 3))
    if i == 'stalker': return dict(swing=(CHOP, 3))
    if i == 'farmer': import harvest; return dict(swing=(harvest.SWAT, 3))
    if i == 'abyss_boss': return dict(swing=(RAKE, 3, dict(th=1)))
    if i.startswith(('vampire', 'werewolf')): return dict(swing=(RAKE, 3, dict(th=1)))
    return dict(swing=(FLAIL, 3))
def get(st, anim, i, n):
    if anim.startswith('dashatk'): return dash(st, anim, i)
    base = anim.replace('_ww', ''); T = table(st); key = base if base in T else base.replace('_sw', '')
    if key not in T: return None
    (ks, keys), h, *ex = T[key]; q_ = float(np.interp(i, [0, 1, 2, 3, 4], [0, 1.5, 1.9, 2.25, 4])) if st['id'] == 'jragon' and key == 'melee_' and i < 4 else i      # (the axe waits behind his shoulder until the blow, or its blade would hide his face)
    B_ = bool(ex and ex[0].get('big')); p = glide(keys, ks, i, n, h) if st['id'] == 'jracula' else snap(keys, ks, i, n, h) if B_ else sample(keys, ks, q_, n, h); p.update({k: v for k, v in (ex[0] if ex else {}).items() if k not in ('spin', 'big')})
    if ex and ex[0].get('spin'):      # a full body turn during the leap
        u = max(0.0, min(1.0, (i - .6) / (h - .9))); p['spin'] = -360 * (u * u * (3 - 2 * u)) if 0 < u < 1 else 0
    if 'aura' in p and i < 1: p.pop('aura')
    if key in ('slam', 'combo'): p['gl'] = min(1, i / h)
    if st['id'] == 'jane': p['club'] = 1; q = p['sd']; p['sd'] = q if q[1] > -.42 else (q[0] + (.35 if q[0] > 0 else 0), -.42, q[2])      # both hands on the grip and stock: the barrel does the hitting (and never dips into the floor)
    if st['id'] == 'jones' and anim.endswith('_sw') or st['id'] == 'jones' and key == 'melee3': p['gl'] = .4 + .6 * max(0, 1 - abs(i - h) / 2)
    if st['id'] == 'jones' or st['id'] == 'jragon' and key == 'melee2' or st['id'] == 'jerome' and key in ('melee3', 'jmelee'):      # one-handed: the staff arm works on the far side, the near arm stays at his side, so neither ever cuts through the beard
        u = max(0, min(1, i / h)) if i <= h else max(0, 1 - (i - h) / max(1, n - 1 - h)); p['two'] = False; p['nochest'] = 1; p['hn'] = (-3 - 12 * u, 39 + 5 * u, -22 - 3 * u); p['hf'] = (*p['hf'][:2], max(p['hf'][2] + 5, 11)); p['twist'] = max(-22, min(22, p.get('twist', 0) * .55))
    p['weapon'] = st.get('weapon'); p['two'] = bool(p.get('two')); p['trail'] = int(h - .9 <= i <= h + 1.6); p['ph'] = i * .7      # light only follows the blow itself: during the wind-up or on the way back it would show as a stray sliver or line
    if B_: p['trail'] = int(h - 1.2 <= i <= h + 1.6); p['bits'] = 1
    if B_ and st['id'] == 'jane' and i > h - 1: c_ = max(0, 1 - (i - h) / 3); p['hf'] = (p['hf'][0] + 4 * c_, p['hf'][1] - (6 if key == 'melee3' else 4 if key == 'melee' else 0) * c_, p['hf'][2])      # her fists stay below her chin
    if st['id'] == 'jerome': p['trail'] = int(h - .6 <= i <= h + 1.6)      # light only follows the blow itself, not the wind-up
    if st['id'] == 'jragon' and p['two']: c_ = max(0, 1 - abs(i - h) / 2.2); p['hf'] = (p['hf'][0] + 3 * c_, p['hf'][1] - 7 * c_, p['hf'][2])      # fists below the chin at the moment of the blow
    # Cock the long weapon behind the shoulder before the downward cut.
    # Keep the two-hand solver in charge of the grip and leave contact alone.
    if st['id'] in ('jane','jragon') and key in ('melee','melee3') and i < h:
        x,y,z = p['hf']
        if key == 'melee' or i >= h-2:
            u = i / (h-1)
            p['hf'] = (x-6*u, y-3, z)
            p['sd'] = (-.78-.16*math.sin(math.pi*u), .16+.56*u, -.32)
    if st.get('k', 1) > 1.15: p['px'] = p.get('px', 0) * .7
    p['hf'] = (p['hf'][0] + max(0, p.get('px', 0)), *p['hf'][1:])
    if 'hn' in p: p['hn'] = (p['hn'][0] + max(0, p.get('px', 0)) * (1 if p['hn'][0] > 0 else 0), *p['hn'][1:])
    return p
