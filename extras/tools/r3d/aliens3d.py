"""The Frighters of the Sinister Sector as 3D models, posed and rendered by Blender. alienpix.py starts this file and turns the renders into pixel art.
    blender -b --factory-startup -P extras/tools/r3d/aliens3d.py -- <folder for the renders> <pixels per pixel> grey:walk:0 grey:walk:1 ...
Every Frighter has a function of its name that gives the pose of a picture (a dict, see Rig) and draw_<name>, which builds him in it."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alienkit import *
import alienkit as K
from alienrows import ROWS, CAN, COL
from sector3d_info import PROPS, PCOL
from sector3d import *
S_ = lambda a: math.sin(math.tau * a)
C_ = lambda a: math.cos(math.tau * a)
WHITE = ((150, 150, 170), (205, 205, 220), (245, 245, 250)); GREEN = ((40, 90, 40), (90, 170, 60), (190, 250, 130)); VIOLET = ((70, 36, 120), (140, 76, 220), (232, 200, 255)); BLACK = ((30, 26, 44), (64, 58, 92), (130, 120, 170))

def claws(r, sd, n=4, L=11, w=2.2, grip=.35, m='grey', mc='claw', rad=1.25, nail=4, spread=1.0, palm=3.2, thumb=True):
    """a hand with long fingers that end in claws. grip: 0 = stretched out, 1 = a fist"""
    F = r.hand(sd); tips = []
    with at(F):
        flesh(m, lambda: (ball(m, (palm * .7, 0, 0), (palm * 1.15, palm * .62, palm)), [fing(m, k, n, L, w, grip, rad, spread, palm) for k in range(n)], fing(m, -1, n, L * .72, w, grip * .8, rad, spread, palm, sd) if thumb else None), vox=.6, smooth=2)
        for k in ([*range(n)] + ([-1] if thumb else [])): P = bones(k, n, L * (.72 if k < 0 else 1), w, grip * (.8 if k < 0 else 1), spread, palm, sd); d = (P[-1] - P[-2]).normalized(); spike(mc, P[-1] - d * .6, d + V(0, -.25, 0), nail, rad * .95, bow=(0, -nail * .25, 0)); tips.append(tuple(F @ (P[-1] + d * nail)))
    return tips
def bones(k, n, L, w, grip, spread, palm, sd=1):
    if k < 0: a = V(palm * .5, -palm * .2, palm * .75 * sd); d = -25
    else: a = V(palm * 1.3, 0, (k - (n - 1) / 2) * w); d = 0
    az = (k - (n - 1) / 2) * 11 * spread if k >= 0 else 48 * sd; P = [a]; e = 6
    for q in range(3): e -= (10 + 62 * grip) * (1 if q else .7); v = V(cos(e), sin(e), 0); P.append(P[-1] + RY(-az).to_3x3() @ v * L * (.42, .33, .25)[q])
    return P
def fing(m, k, n, L, w, grip, rad, spread, palm, sd=1): tube(m, bones(k, n, L, w, grip, spread, palm, sd), [rad * 1.1, rad * 1.15, rad, rad * .85], n=10)
def foot(m, r, sd, L=12, w=4, toes=3, mc='claw', nail=2.6, h=2.6):
    hip, kn, an, tl = r.leg[sd]
    with at(TR(an) @ RY(-4 * sd) @ RZ(tl)):
        flesh(m, lambda: (ball(m, (0, 0, 0), (3.2, 3.2, 2.9)), tube(m, [(-2.5, -1.6, 0), (2, -1.4, 0), (L * .55, -2.2, 0)], [2.2, h, h * .8]), [tube(m, [(L * .3, -2.0, 0), (L * .62, -2.0, z * w * .8), (L, -3.0, z * w * 1.3)], [1.9, 1.7, 1.2], n=10) for z in ([-1, 0, 1] if toes == 3 else [-.6, .6])]), vox=.65, smooth=2)
        [spike(mc, (L - .4, -3, z * w * 1.3), (1, -.15, z * .25), nail, 1.1) for z in ([-1, 0, 1] if toes == 3 else [-.6, .6])]
def fall(i, n=8, kneel=.4, back=True, low=-20, d=0):
    """the pictures of a death: the knees give way, he goes over backwards, lies and settles"""
    t = [0, .10, .28, .52, .78, 1.0, .96, 1.0]; a = i * 7 / (n - 1); q = int(a); t = t[q] + (t[min(7, q + 1)] - t[q]) * (a - q); return t

# ------------------------------------------------------------------------------------------------ the Grey Alien
def grey(a, i, n):
    u = i / n; B = dict(open=6, lean=10, bend=14, nod=-3, turn=10, py=-5, fn=(6, 0, 0, 0), ff=(-8, 0, 0, 0), hn=(13, -33, 5), hf=(17, -30, 4), grip=.28)
    if a == 'stand': return dict(B, py=-5 + .9 * S_(u), bend=14 + 1.8 * S_(u), nod=-3 + 2 * S_(u + .2), hn=(13, -33 + 1.5 * S_(u + .1), 5 + S_(u)), hf=(17, -30 + 1.5 * S_(u + .3), 4), tilt=3 * S_(u), grip=.28 + .12 * S_(u))
    if a == 'walk': return dict(B, lean=14, py=-5 - 1.6 * C_(2 * u), twist=-9 * C_(u), fn=step(u, 15, 7), ff=step(u + .5, 15, 7), hn=(12 - 9 * C_(u), -32 + 2 * S_(u), 5), hf=(15 + 9 * C_(u), -30 - 2 * S_(u), 4), tilt=3 * S_(u))
    if a == 'swing': return keys([dict(twist=-18, lean=2, hn=(-17, 4, 13), hf=(14, -18, 6), en=(-.6, .5, .8), grip=.1, jaw=.3), dict(twist=-34, lean=-6, px=-3, hn=(-15, 27, 12), jaw=.6), dict(twist=8, lean=18, px=5, hn=(42, -4, 4), fn=(15, 0, 0, 0), grip=.1, jaw=1), dict(twist=32, lean=26, px=8, hn=(33, -26, -4), hf=(-4, -24, 12), grip=.35), dict(twist=36, lean=26, px=8, hn=(18, -38, -6)), dict(twist=18, lean=22, px=4, hn=(12, -35, 2), jaw=.4), dict(twist=4, lean=14, px=1, fn=(8, 0, 0, 0), hn=(13, -33, 5), en=(-1, -.3, .35), jaw=0)], i, B)
    if a == 'hurt': k = (1, .8, .5, .2)[int(i)]; return dict(B, lean=10 - 26 * k, bend=14 - 14 * k, nod=-3 - 14 * k, px=-5 * k, hn=(13 + 6 * k, -33 + 22 * k, 5 + 8 * k), hf=(17 + 6 * k, -30 + 20 * k, 8 * k), jaw=k, grip=.1, tilt=8 * k)
    if a == 'drained': return dict(B, lean=-8 + 2 * S_(u), bend=-8, nod=-20 + 4 * S_(u * 2), py=-9, px=-2, hn=(8, -36 + S_(2 * u), 7), hf=(7, -36, 8), jaw=.9, grip=.5, tilt=6 * S_(u))
    t = fall(i, n); q = min(1, t * 2.6); return dict(B, rot=86 * max(0, t - .1) / .9, ry=-22 * t - 11 * max(0, t - .4), rx=4 * t, py=-5 - 9 * q * (1 - t * .5), lean=10 - 18 * t, bend=14 - 16 * t, nod=-3 - 12 * q + 12 * t, fn=(6 + 5 * S_(t / 2), 6 * S_(t / 2), 8 * t, 3), ff=(-8 + 10 * t, 9 * S_(t / 2), 8 * t, 3), hn=(13 + 12 * q - 30 * t, -33 + 22 * q + 14 * t, 5 + 14 * t), hf=(17 - 18 * t, -30 + 26 * q + 8 * t, 4 + 14 * t), jaw=q, grip=.2)
def greyhead(r, jaw):
    with at(r.H @ TR(1.5, 9, 0)):
        h = flesh('grey', lambda: (ball('grey', (-2.5, 8.5, 0), (16.5, 15.5, 15)), ball('grey', (2.5, 0, 0), (11, 11, 10.5)), ball('grey', (6.5, -9 - 1.6 * jaw, 0), (5.6, 5.5, 5.2)), ball('grey', (-4, -5, 0), (7, 7, 6)), [tube('grey', [(13.6, 7.0, 1.6 * z), (11.4, 10.2, 7.5 * z), (5.5, 12.4, 12 * z)], [1.7, 2.3, 1.7]) for z in (-1, 1)], tube('grey', [(13, 2, 0), (13.8, -2.4, 0)], [1.1, 1.5])), vox=.8, smooth=4)
        paint(h, 'gshade', lambda x, y, z: (np.hypot((y - 18) / 2.2, (z - 5) / 4) < 1) | (np.hypot((y - 20) / 1.6, (z + 3) / 3) < 1) | (np.hypot((x + 9) / 3.5, (y - 14) / 2.5) < 1))
        for z in (-1, 1):
            with at(TR(10.6, 3.0, 6.0 * z) @ RY(-36 * z) @ RX(24 * z)): ball('eye', (0, 0, 0), (3.6, 4.6, 6.6)); ball('glint*', (3.4, 2.0, -1.7), (.7, 1.25, 1.25)); ball('glint*', (3.1, -1.6, 1.8), (.5, .6, .6))
        [ball('mouth', (14.6, -4.6, .9 * z), (.7, .9, .5)) for z in (-1, 1)]
        o = 2.1 + 2.9 * jaw
        with at(TR(11.6, -8.6 - 1.0 * jaw, 0)):
            ball('mouth', (0, 0, 0), (1.9, o, 4.6))
            for z in (-3.6, -1.8, 0, 1.8, 3.6): e = (1 - (z / 5) ** 2) ** .5; spike('tooth', (1.6 * e, o * e, z), (.18, -1, 0), 1.9 + 1.0 * jaw, .95, n=3); spike('tooth', (1.6 * e, -o * e, z + .9), (.18, 1, 0), 1.4 + .9 * jaw, .8, n=3)
def draw_grey(r, p, a, i):
    m = 'grey'; tips = None
    for sd in (-1, 1):
        h, k, an, _ = r.leg[sd]
        with whole(): flesh(m, lambda: (tube(m, [h, h.lerp(k, .45) + V(.8, 0, 0), k, k.lerp(an, .35) + V(-1.4, 0, 0), an], [4.6, 3.9, 2.9, 3.0, 2.0]), ball(m, k + V(.8, 0, 0), (2.9, 3.3, 2.9)))); foot(m, r, sd, 11, 3.4)
    def torso():
        with at(r.pel): ball(m, (0, 1, 0), (5.2, 5, 6.6))
        with at(r.T): tube(m, [(0, 0, 0), (-.5, 8, 0), (0, 16, 0)], [5.2, 4.0, 5.4])
        with at(r.C): ball(m, (0, 4, 0), (6.8, 9.5, 8.2)); tube(m, [(-1, 10, -9), (-.5, 12, 0), (-1, 10, 9)], [2.8, 3.4, 2.8]); [tube(m, [(-6.5, y + 1, 0), (-5.4, y + .6, 0)], 1.5) for y in (9, 4, -1, -6)]
    t = flesh(m, torso); paint(t, 'gshade', lambda x, y, z: (np.abs(np.mod(y + .35 * np.abs(z), 3.4) - 1.7) < .55) & (y > -5) & (y < 7.5) & (np.abs(z) > 1.4) & (x > -1), r.C); paint(t, 'gshade', lambda x, y, z: (np.abs(z) < .5) & (x > 0) & (y > -4) & (y < 8), r.C)
    flesh(m, lambda: tube(m, [r.N @ V(-.5, -2.5, 0), r.N @ V(1, 3, 0), r.H @ V(0, 5, 0)], [3.2, 2.4, 2.8]))
    for sd in (-1, 1):
        s, e, w = r.arm[sd]
        with whole(): flesh(m, lambda: (tube(m, [s, s.lerp(e, .4), e, e.lerp(w, .3), w], [3.3, 2.5, 2.1, 2.5, 1.7]), ball(m, e, 2.5))); q = claws(r, sd, 4, 12.5, 2.0, p['grip'], m, rad=1.15, nail=5.5, palm=3.0)
        if sd == 1: tips = (q[1], tuple(w))
    greyhead(r, p['jaw']); return dict(tip=tips)

# ------------------------------------------------------------------------------------------------ the Crawler (skitter): half insect, half lizard, on six legs
def skitter(a, i, n):
    u = i / n; B = dict(h=16, pitch=0, x=0, y=0, roll=0, jaw=.25, tail=0, tailup=4, stride=0, ph=0, head=0, neck=0, strike=0, curl=0, spread=0)
    if a == 'stand': return dict(B, h=16.5 + .9 * S_(u), jaw=.25 + .2 * S_(u), tail=S_(u) * 4, head=3 * S_(u + .3))
    if a in ('walk', 'wall'): return dict(B, h=16.5 + .9 * S_(2 * u), stride=9, ph=u, jaw=.3 + .2 * S_(2 * u), tail=6 * S_(u), head=3 * S_(2 * u), ryg=1)
    if a == 'pounce': return keys([dict(h=10, pitch=8, tailup=10, jaw=.2), dict(h=20, pitch=24, y=5, x=3, spread=.6, jaw=.7, strike=.4), dict(h=20, pitch=8, y=12, spread=1, strike=.8, jaw=1), dict(h=20, pitch=-18, y=10, spread=1, strike=1, jaw=1), dict(h=11, pitch=-4, y=0, spread=.1, strike=.3, jaw=.5)], i, B)
    if a == 'swing': return keys([dict(h=15, pitch=10, x=-3, jaw=.5), dict(h=17, pitch=24, x=-6, strike=.5, jaw=1, neck=-4), dict(h=17, pitch=2, x=8, strike=1, jaw=1, neck=6), dict(h=14, pitch=-10, x=10, strike=.5, jaw=.05, neck=6), dict(h=15, pitch=-3, x=5, strike=.1, jaw=.3, neck=2), dict(h=16.5, pitch=0, x=1, strike=0, neck=0)], i, B)
    if a == 'hurt': k = (1, .8, .5, .2)[int(i)]; return dict(B, h=17 - 3 * k, pitch=14 * k, x=-5 * k, jaw=k, head=20 * k, tail=8 * k, spread=.3 * k)
    if a == 'drained': return dict(B, h=10 + S_(2 * u), pitch=-6, jaw=.8, head=-8 + 4 * S_(2 * u), tail=3 * S_(u), tailup=-4)
    t = fall(i, n); q = min(1, t * 1.7); return dict(B, h=17, roll=178 * q, y=16 * S_(q / 2) - 5 * q, x=-7 * t, curl=q, jaw=1 - .5 * t, head=14 * q, tail=8 * (1 - t), tailup=4 - 8 * q)
def draw_skitter(p, a, i):
    m, c2 = 'chitin', 'chitin2'; p = dict(p, wv=i / dict((r[0], r[1]) for r in ROWS['skitter'])[a]); R = TR(p['x'], p['h'] + p['y'], 0) @ RX(p['roll']) @ RZ(p['pitch']); feet = []; dead = p['curl']
    hips = [(13, 0, 5.5), (1, 0, 6.5), (-11, 0, 5.5)]
    for sd in (-1, 1):
        for k, (hx, hy, hz) in enumerate(hips):
            h = R @ V(hx, hy, hz * sd); ph = p['ph'] + (k * .5 if sd > 0 else k * .5 + .5); st = step(ph, p['stride'] * .5, 6) if p['stride'] else (0, 0); w = V((30, 2, -25)[k] + st[0], st[1], (20, 26, 21)[k] * sd)
            if p['spread']: w = w.lerp(h + V((20, 4, -18)[k], -11, 17 * sd), p['spread'])
            if k == 0 and p['strike']: w = w.lerp(h + V(25, 4, 7 * sd), p['strike'])
            if dead: w = w.lerp(R @ V((14, 2, -10)[k] + hx * .2, 13 * -1 - 4, 9 * sd), dead)
            up = (R.to_3x3() @ V(0, 1, 0)) if dead else V(0, 1, 0); el, w = ik(h, w, 24, 31, up + V(0, 0, .5 * sd)); feet.append(w)
            with whole():
                tube(m, [h, h.lerp(el, .5) + up * 1.2, el], [3.4, 3.6, 2.2]); tube(m, [el, el.lerp(w, .45) + up * .8, w], [2.5, 2.1, 1.0])
            spike(c2, el, (el - h).normalized() + up * .8, 5, 1.7); d = (w - el).normalized()
            for z in (-.5, .5): spike('claw', w - d * 1.5, d + V(.55, 0, z), 5.5 if k else 7.5, 1.35, bow=(0, -1.5, 0))
    with at(R):
        tl, tu = p['tail'], p['tailup']; T = [(-14, 1, 0), (-24, 1 + tu * .3, tl * .3), (-35, tu * .9, tl * .9), (-46, tu * 1.7, tl * 1.5), (-55, tu * 2.9, tl * 1.2)]
        b = flesh(m, lambda: (ball(m, (10, 2, 0), (11, 8, 8.4)), ball(m, (-5, 1.5, 0), (13, 8.5, 8.6)), tube(m, T, [7, 5.2, 3.6, 2.2, .9]), tube(m, [(16, 3, 0), (22 + p['neck'], 5, 0)], [6.4, 5])), vox=.8, smooth=3)
        paint(b, 'belly', lambda x, y, z: y < -2.6 - .1 * np.abs(x)); paint(b, c2, lambda x, y, z: (np.abs(np.mod(x + .5 * np.abs(z), 6.4) - 3.2) < .75) & (y > -2) & (y < 6))
        for k, x in enumerate((14, 7.5, 1, -5.5, -12)): h = (9.2, 10, 10.2, 9.8, 8.2)[k]; spike(c2, (x, h - 1.8, 0), (-.75, 1, 0), (7, 9, 10, 8.5, 6.5)[k], 2.5, bow=(-3, 0, 0))
        for k, (x, y, z) in enumerate(((11, 8.4, 4.4), (4.5, 9.2, 5), (-2, 9.2, 5), (-8.5, 8.4, 4.4))):      # little tendrils that never keep still
            for sd in (-1, 1): worm('sprout', (x, y - 1.2, z * sd), (-.5, 1, .55 * sd), (17 - 1.2 * k) * (1 - .6 * max(0, min(1, p['curl']))), 1.7, 2.8, p['wv'] + k * .21 + (.4 if sd > 0 else 0), 9, .45)
        for k, q in enumerate(T[1:4]): spike(c2, (q[0] + 2, q[1] + (3.6, 2.2, 1.2)[k], q[2]), (-.8, 1, 0), (5, 4, 3)[k], 1.7)
        ball('claw', T[-1], 1.0); spike('claw', T[-1], (-1, .5, 0), 7, 1.7, bow=(0, 2, 0))
        with at(TR(23 + p['neck'], 6, 0) @ RZ(p['head'] - .6 * p['pitch'])):
            j = p['jaw']; e = flesh(m, lambda: (ball(m, (0, 1.5, 0), (8, 6.4, 7.4)), tube(m, [(0, 1, 0), (9, .3, 0), (16.5, -.6, 0)], [6, 4.6, 2.7]), [tube(m, [(-3, 5, 4.5 * z), (4, 5.6, 4.6 * z), (9, 3.4, 2.8 * z)], [1.6, 2, 1]) for z in (-1, 1)]), vox=.65, smooth=2)
            paint(e, c2, lambda x, y, z: (y > 4.6) & (np.abs(z) < 2.2))
            for z in (-1, 1): spike(c2, (-4, 5, 4.2 * z), (-1, .75, .3 * z), 12, 2.4, bow=(0, 3, 0)); spike(c2, (-3, 0, 6 * z), (-1, .1, .55 * z), 8, 1.9); ball('eyeg*', (4.4, 2.4, 5.3 * z), (2.4, 1.7, 1.2), rz=-16); ball('pupil', (5.2, 2.3, 6.3 * z), (.6, 1.3, .5)); [ball('eyeg*', q, s) for q, s in (((8.6, 3.6, 3.7 * z), 1.45), ((3.2, 6.2, 4.3 * z), 1.5), ((-.8, 4.4, 6.3 * z), 1.35))]
            with at(TR(-1, -2.4, 0) @ RZ(-6 - 30 * j)):
                flesh(m, lambda: tube(m, [(0, -.6, 0), (8, -1.4, 0), (14.5, -1.2, 0)], [3.8, 2.8, 1.7]), vox=.6, smooth=2); tube('jawin', [(2, 1, 0), (11, .2, 0)], [2.6, 1.3])
                for x in (5.5, 8.5, 11.5, 14): [spike('tooth', (x, .2, (3.1 - .14 * x) * z), (.15, 1, 0), 3, .85, n=3) for z in (-1, 1)]
            for x in (6, 9, 12, 15): [spike('tooth', (x, -2, (4.2 - .16 * x) * z), (.1, -1, 0), 3.3, .9, n=3) for z in (-1, 1)]
            for z in (-1, 1): tube('claw', [(3, -2, 5 * z), (9, -3.4, (8.4 + 4 * j) * z), (14.5, -4, (8 + 4 * j) * z), (19, -4.4, (4.6 + 4 * j) * z)], [1.8, 1.6, 1.1, .25])
    f = feet[3]; return dict(tip=((f.x + 6, f.y, f.z), (f.x - 5, f.y + 3, f.z)))

# ------------------------------------------------------------------------------------------------ the Infested Soldier
def infested(a, i, n):
    u = i / n; B = dict(open=14, lean=7, bend=8, nod=2, turn=20, py=-3, fn=(5, 0, 0, 0), ff=(-6, 0, 0, 1), hn=(8, -28, 4), hf=(14, -24, 3), grip=.4, wave=u, swell=0)
    if a == 'stand': return dict(B, py=-3 + .6 * S_(u), bend=8 + 1.5 * S_(u), nod=2 + 2 * S_(u + .2), tilt=5 + 4 * S_(u), hn=(8, -28 + S_(u), 4))
    if a == 'walk': return dict(B, lean=11, py=-3 - 1.2 * C_(2 * u), twist=-8 * C_(u), fn=step(u, 12, 5), ff=step(u + .5, 9, 2), hn=(7 - 8 * C_(u), -28, 4), hf=(14 + 5 * C_(u), -23, 3), tilt=6 + 5 * S_(u))
    if a == 'hurt': k = (1, .8, .5, .2)[int(i)]; return dict(B, lean=7 - 24 * k, bend=8 - 10 * k, nod=2 - 14 * k, px=-5 * k, hn=(8 + 8 * k, -28 + 16 * k, 4 + 8 * k), hf=(14 + 6 * k, -24 + 16 * k, 3 + 8 * k), jaw=k, tilt=10 * k)
    if a == 'drained': return dict(B, lean=-8 + 2 * S_(u), bend=-8, nod=-20 + 4 * S_(u * 2), py=-6, px=-2, hn=(5, -30 + S_(2 * u), 6), hf=(5, -30, 7), jaw=.9, tilt=6 * S_(u))
    t = fall(i, n); q = min(1, t * 2.6); return dict(B, rot=87 * max(0, t - .1) / .9, ry=-17 * t - 8 * max(0, t - .4), rx=4 * t, py=-3 - 7 * q * (1 - t * .6), lean=7 - 14 * t, bend=8 - 10 * t, nod=2 - 10 * q + 8 * t, fn=(5 + 4 * S_(t / 2), 5 * S_(t / 2), 8 * t, 3), ff=(-6 + 8 * t, 8 * S_(t / 2), 8 * t, 3), hn=(8 + 14 * q - 24 * t, -28 + 20 * q + 8 * t, 4 + 14 * t), hf=(14 - 14 * t, -24 + 24 * q, 3 + 15 * t), jaw=q, grip=.2)
def draw_infested(r, p, a, i):
    w_ = p['wave']; sw = p['swell']; g = 'goo'
    def cam(o, F, s):
        paint(o, 'camo1', lambda x, y, z: noise(x, y, z, .24, s) > .28, F); paint(o, 'camo2', lambda x, y, z: noise(x, y, z, .27, s + 4) > .42, F); return paint(o, 'camo3', lambda x, y, z: noise(x, y, z, .3, s + 9) > .55, F)
    def rip(o, F, *at_):
        for m, x0, y0, z0, rx, rz in at_: paint(o, 'strap', lambda x, y, z: (np.hypot((x - x0) / (rx + 1), (z - z0) / (rz + 1)) + .22 * np.sin(z * 2.3 + x) < 1) & (y * y0 > 0), F); paint(o, m, lambda x, y, z: (np.hypot((x - x0) / rx, (z - z0) / rz) + .22 * np.sin(z * 2.3 + x) < 1) & (y * y0 > 0), F)
        return o
    for sd in (-1, 1):
        h, k, an, tl = r.leg[sd]
        with whole():
            o = flesh('camo', lambda: (tube('camo', [h, h.lerp(k, .5), k, k.lerp(an, .45) + V(-1, 0, 0), k.lerp(an, .78)], [6.6, 6.2, 5.0, 5.3, 4.9]),)); F = limb(h, k, V(1, 0, 0)); cam(o, F, 1 + sd)
            rip(o, F, ('goo' if sd > 0 else 'skin', 20, 1, 0, 4.5, 4)); rip(o, F, ('skin', 9, 1, 3 * sd, 2.2, 3.4))
        box('pouch', h.lerp(k, .5) + V(0, 0, 6 * sd), (3.4, 4, 1.4), bev=.8)
        with at(TR(an) @ RZ(tl)): flesh('boot', lambda: (tube('boot', [(0, 9, 0), (0, 3, 0), (.5, 0, 0)], [4.4, 4.0, 4.0]), tube('boot', [(-2.6, -1, 0), (4, -1, 0), (9.5, -1.4, 0)], [3.1, 3.4, 2.8])), vox=.7, smooth=2); box('strap', (3.2, -3.6, 0), (8, .9, 3.5), bev=.5)
        d = (k - h).normalized(); [spike(g, k + V(2, 1.5, z * 2), (1, .9 - .5 * abs(z), z), 8 - 2 * abs(z), 1.9, bow=(0, 2, 0)) for z in (-.8, 0, .8)] if sd > 0 else spike(g, k + V(2, 0, 0), (1, .6, 0), 7, 2)
    def torso():
        with at(r.pel): ball('camo', (0, 1, 0), (6.6, 5.4, 8))
        with at(r.T): tube('camo', [(0, 0, 0), (0, 8, 0), (0, 16, 0)], [6.8, 6.6, 7.6])
        with at(r.C): ball('camo', (0, 4, 0), (8, 9.5, 10.5)); tube('camo', [(-.5, 9, -11), (0, 11, 0), (-.5, 9, 11)], [4.2, 4.2, 4.2])
    cam(flesh('camo', torso), r.C, 5)
    with at(r.C):
        v = flesh('vest', lambda: (ball('vest', (.3, 2, 0), (9, 8.6, 9.6)), ball('vest', (.3, -5, 0), (8.2, 6, 8.8))), vox=.8, smooth=2); rip(v, RZ(90), ('goo', 1, -1, -3.6, 5, 3.6)); [box('pouch', (8.2, -7.5, z), (1.9, 3.2, 2.5), bev=.7) for z in (5.4, -.2)]; tube('strap', [(4, 11, 6.5), (8.4, 6, 6.2), (9.2, 1, 5.8)], 1.3)
        for z, y, L, k in ((2, 5, 9, 0), (-3, 2, 7, 1), (-6, 6, 9, 2)): worm(g, (8.3, y - 1, z - 3), (1, .5, -.3), L * .6, 1.3, 1.6, w_ + k * .3, 7)
        for k, (y, z, L) in enumerate(((11, -5, 30), (7, 5, 32), (1, -2, 27), (-5, 5, 20))): worm(g, (-6, y, z), (-1, .8 - .25 * k, .12 * z), L, 3.1, 4.5, w_ + k * .23, 12, .12, curl=(6, 9 - 4 * k, 0))
        with whole(): flesh(g, lambda: [ball(g, (-7, y, z), q) for y, z, q in ((9, -4, 4.6), (6, 4, 5), (0, -1, 5), (-5, 4, 3.6))], vox=.8, smooth=2)
    with at(r.pel): torus('strap', (0, 3.5, 0), 7.4, 1.5, rx=90); box('metal', (7.9, 3.5, 0), (.8, 1.5, 1.8), bev=.4)
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; F = limb(s, e); Fe = limb(e, w); big = sw if sd > 0 else 0; h = r.hand(sd)
        with whole():
            o = cam(flesh('camo', lambda: tube('camo', [s, s.lerp(e, .5), e, e.lerp(w, .3)], [5.4, 4.8, 4.3, 4.6])), F, 7 + sd); rip(o, F, ('goo', 9, 1, 0, 4, 3.4))
        [spike(g, s + V(-1, 3, sd * 2), (.25 * q - .3, 1, .55 * sd), 11 - 3 * abs(q), 2.3, bow=(-3, 0, 0)) for q in (-1, 0, 1)]; [spike(g, e, ((e - s).normalized() * .3 + (e - s.lerp(w, .5)).normalized() * 1.2 + V(0, .25 * q, 0)), 9 - 2 * abs(q), 2.1) for q in (-1, 0, 1)]
        if big and p.get('far'): longarm(g, e, w, p)
        elif big:
            b = lambda: (tube(g, [e.lerp(w, .1), e.lerp(w, .6), w, w + (w - e).normalized() * 5 * big], [4.4 + .6 * big, 4 + 2.8 * big, 3 + 4.4 * big, 2.4 + 3.6 * big]), ball(g, e.lerp(w, .5) + V(0, 2.4 * big, 0), 2 + 2.4 * big)); flesh(g, b, smooth=2)
            for q in range(5): az = q * 72 + 360 * w_; worm(g, tuple(h @ V(-3, 2.5 * cos(az), 2.5 * sin(az))), (h.to_3x3() @ V(1, .7 * cos(az), .7 * sin(az))), 7 + 9 * big, 1.9, 2.4, w_ + q * .2, 7)
        else:
            m = 'skin' if sd > 0 else g
            if sd < 0: [worm(g, e.lerp(w, .5), (-.2 + .5 * q, -.7, .4 * q), 9, 1.3, 1.5, w_ + q * .2, 7) for q in (-1, 1)]
            tube(m, [e.lerp(w, .2), w], [3.5, 2.6]); claws(r, sd, 4, 7.5 if sd > 0 else 11, 1.8, p['grip'], m, mc='claw' if sd > 0 else 'goo2', rad=1.15, nail=2 if sd > 0 else 5.5, palm=3)
    jaw = p['jaw']; flesh('skin', lambda: tube('skin', [r.N @ V(0, -3, 0), r.H @ V(0, 3, 0)], [4.4, 4.2])); worm(g, r.N @ V(3, 0, 2), (.3, 1, .1), 11, 1.3, 1, w_, 6)
    with at(r.H @ TR(1.5, 9, 0)):
        h = flesh('skin', lambda: (ball('skin', (-.5, 4, 0), (12, 12, 11)), ball('skin', (4, -4 - jaw, 0), (7.4, 6.6, 7.4)), tube('skin', [(10.5, 3, 0), (13, -1, 0)], [1.5, 2]), [tube('skin', [(10.8, 5.6, 1.5 * z), (10, 6.6, 6 * z)], [1.3, 1.6]) for z in (-1, 1)]), vox=.75, smooth=3); edge = lambda x, y, z: z + 1.5 * np.sin(y * .9) + .9 * np.sin(y * 2.1 + x)
        paint(h, 'vein', lambda x, y, z: (edge(x, y, z) < 3.6) | ((np.abs(edge(x, y, z) - 6 - 1.6 * np.sin(y * .5)) < .55) & (y < 6))); paint(h, g, lambda x, y, z: edge(x, y, z) < 2)
        for z in (-1, 1):
            b_ = z < 0
            with at(TR(10.3, 2.6 + (1.2 if b_ else 0), 5.2 * z) @ RY(-30 * z)): ball('hole', (0, 0, 0), (1.5, 2.9 + b_, 3.3 + .8 * b_)); ball('eyegreen*', (1, 0, 0), (1.3, 1.9 + 1.1 * b_, 2.3 + .9 * b_)); ball('glint*', (2.1, .7, -.3), (.5, .8, .8))
        o = 1.5 + 3 * jaw
        with at(TR(10.4, -5.8 - jaw, 0)):
            ball('mouth', (0, 0, -.4), (1.7, o, 5))
            for z in (-4, -2.5, -1, .6, 2.2, 3.7): b_ = z < 0; e_ = (1 - (z / 5.6) ** 2) ** .5; spike('tooth', (1.5 * e_, o * e_, z), (.15, -1, 0), (3.2 if b_ else 1.5) + jaw, 1.0, n=3); spike('tooth', (1.5 * e_, -o * e_, z + .4), (.15, 1, 0), (2.4 if b_ else 1.2) + jaw * .8, .9, n=3)
        k = flesh('helmet', lambda: (ball('helmet', (-2, 8.4, 1.2), (13.6, 10.4, 12.4)), tube('helmet', [(11.2, 7.6, 2), (10.5, 7.2, 8), (3, 6.4, 13), (-8, 5.4, 11.5)], [1.7, 1.7, 1.5, 1.7])), vox=.8, smooth=2)
        if k: cut(k, lambda c: c.y > 5.2 + .1 * abs(c.x) and c.z + 1.6 * math.sin(c.x * .8) + .8 * math.sin(c.y * 1.7) > 1.6); cam(k, None, 12)
        tube('strap', [(1, 6, 12), (4, -2, 9.4), (5, -9 - jaw, 5)], .8)
        with whole(): flesh(g, lambda: (ball(g, (-3, 8, -4.2), (11.6, 9.8, 8.8)), ball(g, (-6, 2, -5), (7, 8, 7)), ball(g, (5, 9, -5.5), (5, 5, 5)), [tube(g, [(x, 14, -2), (x + 1, 16.5, 2), (x + 3, 16, 7)], [2.2, 1.7, .6]) for x in (-7, 0)]), vox=.75, smooth=3)
        for k, (x, y, z, d, L) in enumerate(((4, 14, -6, (.5, 1, -.3), 12), (-3, 17, -6, (-.2, 1, -.2), 15), (-10, 13, -6, (-.9, .8, -.2), 14), (-12, 5, -5, (-1, .2, -.2), 11), (0, 8, -13, (0, .4, -1), 9))): worm(g, (x, y, z), d, L, 2.6, 2.4, w_ + k * .21, 9, .1)
        [ball('eyegreen*', q, .95) for q in ((5.4, 10.4, -1.6), (7.6, 9, -3.6))]
    return {}
def cut(o, keep):
    """throws away the faces whose middle does not pass"""
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if not keep(f.calc_center_median())], context='FACES'); b.to_mesh(o.data); b.free(); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .9; s.offset = 1; return o

# his blow: the arm swells, and then it is the limb. far = how far from him its claws are (picture px)
def infestedlash(a, i, n):
    B = infested('stand', 0, 6); hit = dict(twist=22, lean=14, px=5, fn=(13, 0, 0, 0), hn=(34, -6, -2), en=(0, -1, .3), swell=1, jaw=1)
    return keys([dict(twist=-16, lean=2, hn=(-8, -16, 8), swell=.35, far=0, whip=0), dict(twist=-34, lean=-6, px=-3, hn=(-17, -6, 9), en=(-1, .2, .5), swell=.7, jaw=.5), dict(twist=-38, lean=-7, px=-4, hn=(-19, -4, 9), swell=1, jaw=.8),
        dict(hit, far=92, whip=.1), dict(far=156, whip=.5), dict(far=234, whip=1), dict(far=270, whip=.55), dict(far=274, whip=.25), dict(far=234, whip=.5), dict(far=162, whip=.7, twist=18, lean=13), dict(far=98, whip=.5, twist=14, lean=12, px=4),
        dict(far=0, twist=6, lean=10, px=2, hn=(22, -16, 3), swell=.6, jaw=.5, fn=(8, 0, 0, 0)), dict(twist=0, lean=7, px=0, hn=(10, -27, 4), swell=.2, jaw=0, en=(-1, -.3, .35), fn=(5, 0, 0, 0))], i, dict(B, wave=i / 13, i=i))
def draw_infestedlash(r, p, a, i): return draw_infested(r, p, a, i)
ALONG, TOWARDS = V(cos(38), 0, -sin(38)), V(sin(38), 0, cos(38))      # along the picture, and towards whoever looks at it (view(): yaw 38)
def spline(Q, per=8):
    """a smooth way through all points of Q"""
    Q = [V(*q) for q in Q]; E = [Q[0] * 2 - Q[1], *Q, Q[-1] * 2 - Q[-2]]; out = []
    for k in range(1, len(E) - 2):
        a, b, c, d = E[k - 1:k + 3]
        for j in range(per): t = j / per; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [Q[-1]]
def longarm(g, e, w, p):
    """from the elbow on his arm is the limb: four strands wound round each other that grow out of it, and five claws at the end"""
    f = (w - e).normalized(); T = ALONG * (p['far'] - 34) + V(0, 58, 0); D_ = max(1, (T - w).length); c1, c2 = w + f * min(24, D_ * .35), T - ALONG * min(60, D_ * .4); n = 34; C = [e.lerp(w, .1), e.lerp(w, .5)]; k_ = p['whip']
    for k in range(n + 1): t = k / n; q = w * (1 - t) ** 3 + c1 * 3 * t * (1 - t) ** 2 + c2 * 3 * t * t * (1 - t) + T * t ** 3; C.append(q + V(0, 6 * k_ * math.sin(t * math.tau * 1.25 + p['i']) * t * (1 - t * .7), 0))
    m = len(C) - 1; S = []
    for s in range(4):
        q = []
        for k, c in enumerate(C): t = k / m; d = (C[min(m, k + 1)] - C[max(0, k - 1)]).normalized(); F = frame(d, V(0, 1, 0), c); az = 360 * (t * (.7 + 1.5 * p['far'] / 274) + s / 4 + .1 * p['i']); r_ = (2.2 + 2.6 * min(1, t * 5) - 1.4 * t) * (1 + .5 * k_ * math.sin(t * 9 + s)); q.append(F @ V(0, r_ * cos(az), r_ * sin(az)))
        S.append(q)
    with whole(): flesh(g, lambda: [tube(g, q, [5.4 - 2.2 * k / m for k in range(m + 1)], n=12, soft=False) for q in S] + [ball(g, e.lerp(w, .55) + V(0, 2, 0), 6)], vox=1.0, smooth=2)
    for k in range(5, m - 2, 4): d = (C[k + 1] - C[k - 1]).normalized(); u = 1 if k % 8 == 1 else -1; worm(g, C[k] + V(0, 4 * u, 0), d * .5 + V(0, u, 0) + TOWARDS * .4, 7 + 5 * k_, 1.6, 2, k * .17 + .12 * p['i'], 7)
    s = .62 + .38 * p['far'] / 274; d = (C[-1] - C[-3]).normalized()
    with at(frame(d, V(0, 1, 0), C[-1]) @ Matrix.Scale(s, 4)):
        o = 16 + 40 * (p['i'] in (4, 5, 6))
        with whole(): flesh(g, lambda: [ball(g, (1, 0, 0), (9, 7.6, 7.6))] + [tube(g, [(3, 4.2 * cos(z), 4.2 * sin(z)), (3 + 11 * cos(o), (4.2 + 11 * sin(o)) * cos(z), (4.2 + 11 * sin(o)) * sin(z)), (15 + 11 * cos(o), (2 + 6 * sin(o)) * cos(z), (2 + 6 * sin(o)) * sin(z))], [3.9, 3.0, .7]) for z in (36, 108, 180, 252, 324)], vox=.8, smooth=1)

# ------------------------------------------------------------------------------------------------ the Alien Worm
def sandworm(a, i, n):
    u = i / n; B = dict(up=1, hx=27, hy=86, dr=-14, open=.55, sway=0, ph=0, spray=0, turn=12)
    if a == 'stand': return dict(B, hx=27 + 4 * S_(u), hy=86 + 2.5 * S_(2 * u), dr=-14 + 6 * S_(u + .2), open=.55 + .2 * S_(u * 2), sway=4 * S_(u), ph=u)
    if a == 'rise': return keys([dict(up=.14, hx=2, hy=90, dr=82, open=.1, spray=.5), dict(up=.42, spray=1), dict(up=.78, hx=4, hy=98, dr=78, open=.6, spray=.9), dict(up=1, hx=6, hy=104, dr=62, open=1, spray=.6), dict(up=1, hx=17, hy=96, dr=20, open=.9, spray=.3), dict(hx=26, hy=87, dr=-8, open=.6, spray=0)], i, B)
    if a == 'sink': return keys([dict(hx=18, hy=94, dr=20, open=.3), dict(hx=6, hy=98, dr=66, open=.1), dict(up=.72, hx=3, dr=80, spray=.4), dict(up=.45, spray=.7), dict(up=.2, spray=.7), dict(up=.03, spray=.4)], i, B)
    if a == 'swing': return keys([dict(hx=18, hy=94, dr=0, open=.7), dict(hx=4, hy=101, dr=12, open=.9), dict(hx=-3, hy=103, dr=16, open=1), dict(hx=46, hy=74, dr=-30, open=1), dict(hx=69, hy=40, dr=-36, open=1), dict(hx=71, hy=35, dr=-32, open=.12), dict(hx=68, hy=37, dr=-28, open=.2), dict(hx=50, hy=66, dr=-22, open=.4), dict(hx=32, hy=83, dr=-15, open=.5)], i, B)
    if a == 'hurt': k = (1, .8, .5, .2)[int(i)]; return dict(B, hx=27 - 30 * k, hy=86 + 8 * k, dr=-14 + 50 * k, open=.55 + .45 * k)
    if a == 'drained': return dict(B, hx=8 + 3 * S_(u), hy=90 + 2 * S_(2 * u), dr=54 + 6 * S_(u), open=.9, sway=2 * S_(2 * u))
    return keys([dict(hx=4, hy=98, dr=50, open=1), dict(hx=-4, hy=100, dr=74, open=1, sway=6), dict(hx=12, hy=96, dr=30, sway=-4), dict(hx=42, hy=74, dr=-24, open=.8, sway=0), dict(hx=66, hy=36, dr=-46, open=.7), dict(hx=76, hy=18, dr=-14, open=.6, spray=.6), dict(hx=76, hy=20, dr=-8, open=.5, spray=.2), dict(hx=77, hy=17, dr=-6, open=.45, spray=0)], i, B)
def draw_sandworm(p, a, i):
    import random
    A, d = V(0, -34 - 110 * (1 - p['up']), 0), V(cos(p['dr']), sin(p['dr']), .25); E = V(p['hx'], p['hy'] - 110 * (1 - p['up']), 0); L = (E - A).length; b = [A, A + V(-p['hx'] * .22 - 4, L * .52, p['sway']), E - d * L * .44 + V(0, 0, p['sway'] * .5), E]; n = 44; P = []
    for k in range(n + 1): t = k / n; P.append(b[0] * (1 - t) ** 3 + b[1] * 3 * t * (1 - t) ** 2 + b[2] * 3 * t * t * (1 - t) + b[3] * t ** 3)
    s = [0]; [s.append(s[-1] + (P[k + 1] - P[k]).length) for k in range(n)]; tot = s[-1]; Q, R = [], []; m = 260
    for k in range(m + 1):
        q = tot * k / m; j = min(n - 1, next((c for c in range(n) if s[c + 1] >= q), n - 1)); Q.append(P[j].lerp(P[j + 1], (q - s[j]) / max(1e-6, s[j + 1] - s[j]))); w = ((tot - q + 40 * 0) % 11.5) / 11.5; t = q / tot; R.append((19.5 - 1.5 * abs(t - .5) + 1.2 * t) * (.90 + .13 * math.sin(math.pi * w) ** .55) * (1 if tot - q > 5 else .97))
    def under(o):
        if o is None: return
        M = STACK[-1].inverted(); b_ = bmesh.new(); b_.from_mesh(o.data); N = o.matrix_world; L_ = STACK[-1]; c0 = N.inverted() @ (L_ @ V(0, 0, 0)); nn = (N.inverted().to_3x3() @ (L_.to_3x3() @ V(0, 1, 0))).normalized(); bmesh.ops.bisect_plane(b_, geom=[*b_.verts, *b_.edges, *b_.faces], plane_co=c0, plane_no=nn, clear_inner=True); b_.to_mesh(o.data); b_.free()
    far = next((k for k in range(m + 1) if tot * k / m > tot - 12), m); o = tube('worm', Q[:far], R[:far], soft=False, round_=False, n=40)
    if not K.DRY[0]:
        C = np.array([tuple(q) for q in Q]); X = np.array([tuple((Q[min(m, k + 1)] - Q[max(0, k - 1)]).normalized()) for k in range(m + 1)]); al = np.arange(m + 1) * tot / m
        def along(x, y, z): c = np.stack([x, y, z], 1); k = np.minimum((np.arange(len(c)) // 40), m); d_ = c - C[k]; n_ = np.stack([-X[k][:, 1], X[k][:, 0], 0 * k], 1); return tot - al[k], (d_ * n_).sum(1)
        def seam(x, y, z): q, h = along(x, y, z); return (np.mod(q, 11.5) < 1.5)
        def belly(x, y, z): q, h = along(x, y, z); return h < -8.5 + 1.6 * np.sin(q * .55)
        def blot(x, y, z): q, h = along(x, y, z); return noise(q, h, z, .17, 3) > .45
        paint(o, 'worm2', blot); paint(o, 'wormb', belly); paint(o, 'worm2', seam)
    under(o)
    for k in range(2, 11):
        q = tot - 11.5 * k + 5.5
        if q < 6: break
        j = int(q / tot * m); c, x = Q[j], (Q[min(m, j + 1)] - Q[j - 1]).normalized(); y = V(-x.y, x.x, 0)
        for z in (-.62, .62):
            w = y * .8 + V(0, 0, z); h = c + w.normalized() * (R[j] - 1.5)
            if h.y > 5: spike('worm2', h, w - x * .8, 7.5, 2.6)
    F = frame(d, V(0, 1, 0), E); op = p['open']; rr = 9 + 10.5 * op
    if E.y > 2:
        with at(F):
            flesh('worm', lambda: [tube('worm', [(-13, 18.3 * cos(t), 18.3 * sin(t)), (-6, 18.5 * cos(t), 18.5 * sin(t)), (2, 18.8 * cos(t), 18.8 * sin(t)), (8 + 3 * (1 - op), (rr + 3) * cos(t), (rr + 3) * sin(t))], [3.2, 3.6, 4.2, 3.2]) for t in range(0, 360, 20)], vox=1.1, smooth=4)
            lathe_x('throat', [(rr + 1.5, 8.5), (rr * .86, 3), (rr * .72, -3), (rr * .6, -5.4)]); lathe_x('throat2', [(rr * .7, -4.2), (rr * .5, -8.5), (.1, -10)]); lathe_x('wormb', [(rr + 2.8, 9.8), (rr + 1.2, 11), (rr + .2, 9.4)])
            for ring, (N_, rad, x, le, w, lean) in enumerate(((16, rr + .6, 9.5, 10, 2.2, .62), (12, rr * .80, 3.5, 7.5, 1.7, .9), (8, rr * .55, -2, 5, 1.3, 1.1))):
                for k in range(N_): t = 360 * (k + .5 * ring) / N_; c = (x, rad * cos(t), rad * sin(t)); spike('tooth', c, (1, -lean * cos(t) * (1.25 - .55 * op), -lean * sin(t) * (1.25 - .55 * op)), le, w, bow=(0, -2.6 * cos(t), -2.6 * sin(t)))
            for t, y_ in ((38, 1), (-38, 1), (74, 1), (-74, 1)): ball('eyeg*', (-3, 21.6 * cos(t), 21.6 * sin(t)), (2.0, 1.4, 1.4)) if 0 else None
    rnd = random.Random(9)
    if 1:
        if p['spray']:
            for k in range(22): t, v, z = rnd.uniform(0, 360), rnd.uniform(.3, 1), rnd.uniform(1.2, 3.4); q = 20 + 24 * v * p['spray']; clod(rnd, 'dirt' if k % 2 else 'dirt2', (q * cos(t), 46 * v * p['spray'] * abs(math.sin(k * 1.7)), q * sin(t) * .8), z)
    return {}
# the burst ground round him: what is behind him (back) and what is in front of him (front)
def wormhole(a, i, n): return {}
def draw_wormhole(p, a, i):
    import random; rnd = random.Random(7)
    if a == 'back': lathe_y('hole', [(23, .3), (.1, .2)])
    for k in range(30):
        t = 360 * k / 30 + rnd.uniform(-5, 5); q = rnd.uniform(20, 27); r_ = rnd.uniform(3.4, 7.5); h = rnd.uniform(-2.5, .6); c = V(q * cos(t), h, q * .92 * sin(t))
        if (c.dot(TOWARDS) > 0) == (a == 'front'): clod(rnd, 'dirt' if k % 3 else 'dirt2', tuple(c), r_)
        else: [rnd.random() for _ in range(14)]
    return {}
def lathe_y(m, prof, n=36): k = len(prof); return I.mesh(m, [(r * cos(360 * j / n), y, r * sin(360 * j / n)) for r, y in prof for j in range(n)], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)])
def clod(rnd, m, c, r):
    """a lump of earth with flat sides"""
    V_, F_ = [(0, 1, 0), (.9, .45, .3), (.1, .5, .95), (-.85, .4, .35), (-.5, .55, -.8), (.55, .4, -.85), (1, -.35, -.3), (.55, -.4, .85), (-.6, -.4, .8), (-1, -.3, -.3), (0, -.4, -1), (0, -.9, 0)], [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 5, 4), (0, 1, 5), (1, 7, 6), (1, 2, 7), (2, 8, 7), (2, 3, 8), (3, 9, 8), (3, 4, 9), (4, 10, 9), (4, 5, 10), (5, 6, 10), (5, 1, 6), (11, 6, 7), (11, 7, 8), (11, 8, 9), (11, 9, 10), (11, 10, 6)]
    Q = TR(*c) @ RY(rnd.uniform(0, 360)) @ RZ(rnd.uniform(-22, 22)); k = [rnd.uniform(.75, 1.2) for _ in V_]; I.mesh(m, [Q @ V(x * r * 1.25 * q, y * r * .8 * q, z * r * 1.05 * q) for (x, y, z), q in zip(V_, k)], F_, False)
def lathe_x(m, prof, n=36):
    """a funnel round the x axis, open at both ends: prof = (radius, x)"""
    k = len(prof); return I.mesh(m, [(x, r * cos(360 * j / n), r * sin(360 * j / n)) for r, x in prof for j in range(n)], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)])
# the ground that breaks open over him while he digs: a low heap with cracks running out of it
def wormtrack(a, i, n): return dict(u=i / n, i=i)
def draw_wormtrack(p, a, i):
    import random; rnd = random.Random(3); u = p['u']
    for k in range(9):
        t = k * 40 + 11; P = [V(6 * cos(t), .2, 6 * sin(t))]; h = t
        for q in range(4): h += rnd.uniform(-38, 38); P.append(P[-1] + V(8.5 * cos(h), 0, 8.5 * sin(h)))
        tube('hole', P, [2.6, 2.2, 1.7, 1.1, .4], soft=False, n=6)
    for k in range(24):
        t, q = rnd.uniform(0, 360), rnd.uniform(0, 21); h = (1 - q / 24) * 6; w = 1.6 * math.sin(math.tau * (u + k * .37)); r_ = rnd.uniform(2.6, 5.4); clod(rnd, 'dirt' if k % 3 else 'dirt2', (q * cos(t), h + w - 1, q * .8 * sin(t)), r_ * 1.25)
    for k in range(7): t = (u + k / 7) % 1; az = k * 137; ball('dirt2', ((8 + 14 * t) * cos(az), 5 + 40 * t * (1 - t), (8 + 14 * t) * sin(az) * .8), 1.5, n=6)
    return {}

# ------------------------------------------------------------------------------------------------ the Cosmic Commander
CB = dict(open=34, lean=5, bend=6, nod=1, turn=14, py=-4, fn=(12, 0, 0, 1), ff=(-12, 0, 0, 1), gun=(8, -17, 12, -12), grip=.8, mad=0, wave=0, glass=0, cube=None, drop=None, tl=1, reach=0, jaw=.35, claw=0)
CM = dict(CB, mad=1, gun=None, open=22, lean=18, bend=20, nod=1, py=-9, fn=(15, 0, 0, 2), ff=(-15, 0, 0, 2), hn=(20, -38, 9), hf=(26, -32, 8), grip=.22, jaw=.6, claw=1, glass=1)
def commander(a, i, n):
    u = i / n; b = a.endswith('_b'); k = a.replace('_b', '')
    if a == 'stand': return dict(CB, py=-4 + S_(u), bend=6 + 1.5 * S_(u), gun=(8, -17 + S_(u + .2), 12, -12 + 2 * S_(u)), wave=u, jaw=.35 + .1 * S_(u))
    if a == 'walk': return dict(CB, lean=8, py=-4 - 2 * C_(2 * u), twist=-5 * C_(u), fn=step(u, 21, 9), ff=step(u + .5, 21, 9), gun=(8, -17 + 1.5 * S_(2 * u), 12, -11 + 3 * S_(2 * u)), wave=u)
    if a == 'talk': return dict(CB, py=-4 + S_(u), jaw=.35 + .6 * abs(S_(u)), nod=1 - 5 * S_(u), twist=4 * S_(u), gun=(8, -16, 12, -9 + 4 * S_(u)), wave=u)
    if a == 'shoot': return keys([dict(gun=(12, -8, 10, -5), lean=6, open=24), dict(gun=(17, 1, 8, 0), lean=8, fn=(18, 0, 0, 1), ff=(-16, 0, 0, 1), open=14), dict(gun=(18, 2, 8, 0)), dict(gun=(9, 3, 8, 7), lean=1, px=-3, jaw=.9), dict(gun=(13, 2, 8, 3), lean=4, px=-1), dict(gun=(16, 1, 8, 0), lean=7, px=0), dict(gun=(12, -8, 11, -8), lean=6, jaw=.35, open=26)], i, CB)
    if a == 'swing': return keys([dict(gun=(2, -18, 15, -40), twist=-10, open=30), dict(gun=(-8, -20, 19, -72), twist=-26, lean=10, px=-4, jaw=.8), dict(gun=(-10, -20, 19, -80), twist=-30, lean=11), dict(gun=(16, -12, 11, -32), twist=12, lean=14, px=8, fn=(28, 0, 0, 1), jaw=1, open=16), dict(gun=(27, -2, 6, 6), twist=26, lean=12, px=13), dict(gun=(25, 1, 5, 17), twist=32, lean=8, px=14), dict(gun=(24, 0, 6, 15), twist=30), dict(gun=(18, -8, 8, 4), twist=16, px=8, jaw=.5), dict(gun=(12, -13, 10, -6), twist=6, lean=6, px=3, fn=(16, 0, 0, 1), open=26), dict(gun=(8, -17, 12, -12), twist=0, lean=5, px=0, fn=(12, 0, 0, 1), jaw=.35, open=34)], i, CB)
    if a == 'break':
        q = int(i); g = [(13, -4, 9, -20), None] ; D_ = [None, (30, 62, 14, -40), (38, 34, 20, -88), (44, 7, 24, -176)] + [(45, 4, 24, -180)] * 10; t = max(0, min(1, (i - 2) / 6)); c = max(0, min(1, (i - 6) / 6))
        s = dict(CB, gun=None if q else (13, -6, 9, -20), drop=D_[q], lean=5 + 22 * min(1, i / 3) - (34 * max(0, min(1, (i - 6) / 3)) if i < 10 else 34) + 25 * max(0, min(1, (i - 11) / 2)), bend=6 + 20 * min(1, i / 3) - 24 * max(0, min(1, (i - 6) / 3)) + 18 * max(0, min(1, (i - 11) / 2)), nod=1 + 14 * min(1, i / 3) - 30 * max(0, min(1, (i - 6) / 2)) + 16 * max(0, min(1, (i - 11) / 2)), py=-4 - 8 * t, hn=(18, -26 + 8 * S_(i * .37), 8 + 12 * c), hf=(22, -24 + 8 * S_(i * .37 + .3), 8 + 12 * c), grip=.9 - .85 * c, jaw=min(1, .4 + .12 * i), wave=i / 7, twist=3 * S_(i * .5))
        s.update(mad=max(0, min(1, (i - 3) / 6)), glass=0 if i < 4 else 1, shards=max(0, i - 4) if 4 <= i < 11 else 0, crack=min(1, i / 4), claw=c, cube=c if i > 6 else None, fn=(13, 0, 0, 2), ff=(-14, 0, 0, 2)); return s
    if a == 'stand_b': return dict(CM, py=-9 + 1.3 * S_(u), bend=20 + 2 * S_(u), nod=1 + 3 * S_(u + .2), hn=(20, -38 + 2 * S_(u), 9 + 2 * S_(u)), hf=(26, -32 + 2 * S_(u + .3), 8), wave=u, grip=.22 + .1 * S_(u), jaw=.6 + .15 * S_(u))
    if a == 'walk_b': return dict(CM, lean=24, py=-10 - 2.6 * C_(2 * u), twist=-12 * C_(u), fn=step(u, 27, 12, 1), ff=step(u + .5, 27, 12, 1), hn=(16 - 16 * C_(u), -36 + 4 * S_(u), 9), hf=(22 + 16 * C_(u), -32 - 4 * S_(u), 8), wave=u)
    if a == 'talk_b': return dict(CM, jaw=.35 + .65 * abs(S_(u)), nod=1 - 6 * S_(u), hn=(24, -26 + 4 * S_(u), 14), hf=(28, -22 + 4 * S_(u + .3), 12), grip=.1, wave=u)
    if a == 'swing_b': return keys([dict(twist=-20, lean=8, hn=(-10, 6, 16), en=(-.5, .5, .8), jaw=.8, wave=.0), dict(twist=-38, lean=0, px=-6, hn=(-22, 26, 17), grip=.05, wave=.1), dict(twist=-40, lean=0, hn=(-24, 30, 17), wave=.2), dict(twist=10, lean=26, px=10, fn=(30, 0, 0, 2), hn=(62, -8, 6), jaw=1, wave=.3), dict(twist=34, lean=34, px=15, hn=(44, -46, -6), hf=(-16, 8, 16), ef=(-.5, .5, .8), wave=.4), dict(twist=36, lean=34, hn=(24, -56, -8), hf=(-28, 4, 18), wave=.5), dict(twist=34, lean=28, hf=(-32, 6, 18), wave=.6), dict(twist=-14, lean=28, px=20, hn=(4, -46, 12), hf=(62, -8, 4), reach=.45, wave=.7), dict(twist=-32, lean=34, px=23, hf=(46, -44, -4), reach=.5, wave=.8), dict(twist=-32, lean=34, hf=(28, -52, -6), reach=.3, wave=.9), dict(twist=-14, lean=26, px=10, hf=(26, -42, 4), hn=(14, -42, 9), reach=.1, wave=1, jaw=.7), dict(twist=0, lean=18, px=2, fn=(15, 0, 0, 2), hn=(20, -38, 9), hf=(26, -32, 8), en=(-1, -.3, .35), ef=(-1, -.3, .35), reach=0, wave=1.05, jaw=.6)], i, CM)
    if a == 'lash': return keys([dict(reach=-.3, lean=14, wave=0), dict(reach=-.7, lean=6, hn=(4, -30, 16), hf=(8, -28, 16), wave=.1), dict(reach=-.9, lean=2, jaw=.9, wave=.16), dict(reach=.6, lean=17, px=8, fn=(28, 0, 0, 2), hn=(-6, -34, 20), hf=(-2, -32, 18), jaw=1, wave=.2), dict(reach=1, lean=19, px=11, wave=.26), dict(reach=1, wave=.36), dict(reach=.85, wave=.46), dict(reach=.5, lean=18, px=7, wave=.6), dict(reach=.2, lean=18, px=3, fn=(18, 0, 0, 2), hn=(14, -38, 11), hf=(20, -32, 10), wave=.8), dict(reach=0, lean=18, px=0, fn=(15, 0, 0, 2), wave=.95, jaw=.6)], i, CM)
    t = fall(i, n); q = min(1, t * 2.4); return dict(CM, rot=86 * max(0, t - .12) / .88, ry=-27 * t - 13 * max(0, t - .4), rx=6 * t, py=-9 - 16 * q * (1 - t) + 6 * t, lean=18 - 26 * t, bend=20 - 22 * t, nod=1 - 14 * q + 12 * t, fn=(15 + 4 * S_(t / 2), 9 * S_(t / 2), 8 * t, 4), ff=(-15 + 16 * t, 13 * S_(t / 2), 8 * t, 4), hn=(20 + 14 * q - 10 * t, -38 + 34 * q - 24 * t, 9 + 24 * t), hf=(26 - 26 * t, -32 + 44 * q - 8 * t, 8 + 24 * t), jaw=1 - .3 * t, grip=.1 + .3 * t, tl=1 - t, wave=.5 * t)
def rifle():
    """along x, the grip at (0, 0), the muzzle at x = 62"""
    g, l = 'gun', 'gunl'; box(g, (10, 5, 0), (20, 4.2, 3), bev=1.2); ridge_z(l, [(-22, 9), (-8, 9.5), (-4, 6), (-4, 1), (-20, -3), (-25, -2)], 2.6); tube(g, [(0, 2, 0), (-2, -7, 0)], [2.3, 2.1]); tube(g, [(3, 0, 0), (7, -3.4, 0), (9, 1, 0)], .7)
    box(l, (38, 5.5, 0), (13, 2.9, 2.5), bev=1); cyl(g, (48, 5.5), (62, 5.5), 2.6, 2.2); torus('laser*', (53, 5.5, 0), 2.7, .9, ry=90); torus('laser*', (58, 5.5, 0), 2.5, .8, ry=90); cyl('laser*', (62, 5.5), (62.6, 5.5), 1.5); [box('laser*', (x, 5.4, 3.1), (1.2, 2.4, .5), bev=.3) for x in (2, 7, 12, 17)]; box('laser*', (38, 5.8, 2.7), (9, .7, .4), bev=.2)
    cyl(g, (6, 12.4), (22, 12.4), 2.1, 2.6); cyl('laser*', (22, 12.4), (22.5, 12.4), 1.9); [box(g, (x, 10, 0), (1, 1.6, 1), bev=.2) for x in (9, 19)]; ridge_z(l, [(26, 2.6), (40, 2.6), (36, -2.8), (30, -3.4)], 2); [spike(l, (x, 8.4, 0), (-.7, 1, 0), 5, 1.5) for x in (30, 36, 42)]
def ridge_z(m, poly, h): return plate(m, poly, h)
def cube(s=7, spin=0):
    with at(RY(spin) @ RX(18)):
        box('cube', (0, 0, 0), (s, s, s), bev=.7)
        for x in (-1, 1):
            for y in (-1, 1): [cyl('cubel*', q, w, .75) for q, w in (((x * s, y * s, -s), (x * s, y * s, s)), ((x * s, -s, y * s), (x * s, s, y * s)), ((-s, x * s, y * s), (s, x * s, y * s)))]
        [box('cubel*', c, h, bev=.2) for c, h in (((0, 0, s), (2.4, 2.4, .5)), ((s, 0, 0), (.5, 2.4, 2.4)), ((0, s, 0), (2.4, .5, 2.4)))]
def draw_commander(r, p, a, i):
    sk, pl, p2 = 'cskin', 'plate', 'plate2'; mad = p['mad']; w_ = p['wave']; jaw = p['jaw']; L = p['tl']; out = {}
    if p['gun']:
        gx, gy, gz, gr = p['gun']; G = r.C @ RZ(p['lean'] + p['bend']) @ TR(gx, gy, gz) @ RY(p['open'] - .5 * p['twist'] - 6) @ RZ(gr); hx = G @ V(0, -2, 0), G @ V(33, 1, 0)
        for sd, t in ((1, hx[0]), (-1, hx[1])): s, _, _ = r.arm[sd]; e, w = ik(s, t, 35, 35, V(-.5, -1, .8 * sd)); r.arm[sd] = (s, e, w)
        with at(G): rifle()
        out['gun'] = (tuple(G @ V(62, 5, 0)), tuple(G @ V(20, 5, 0)))
    if p['drop']:
        with at(TR(*p['drop'][:3]) @ RZ(p['drop'][3])): rifle()
    if mad > .05:      # what was hidden in his back. reach: -1 = drawn back, 0 = waving round him, 1 = thrown forward
        rc = p['reach']; U = r.C @ RZ(p['lean'] + p['bend']) if L > .98 else r.C
        IDLE = ([(0, 0), (-15, 10), (-29, 32), (-25, 60), (-2, 74), (25, 66)], [(0, 0), (-18, 6), (-38, 24), (-45, 52), (-30, 74), (-6, 78)], [(0, 0), (-18, 0), (-38, 8), (-54, 27), (-52, 50), (-34, 60)]); BACK = ([(0, 0), (-15, 10), (-30, 26), (-47, 44), (-66, 58), (-88, 64)], [(0, 0), (-18, 5), (-38, 13), (-58, 25), (-78, 34), (-100, 36)], [(0, 0), (-18, 0), (-38, 1), (-58, 6), (-78, 10), (-98, 8)]); FWD = ([(0, 0), (-9, -7), (26, -17), (70, -14), (114, -20), (158, -25)], [(0, 0), (-9, -5), (26, -13), (70, -19), (114, -15), (160, -20)], [(0, 0), (-8, -1), (26, -5), (70, -2), (114, -8), (156, -13)])
        if p.get('far'): longtendrils(U, p)
        for k, (y, z) in enumerate(() if p.get('far') else ((16, 7), (17, -7), (8, 9), (10, -9), (-2, 7), (0, -8))):
            j = k // 2; s = U @ V(-9, y, z); g_ = (.2 + .8 * mad) * (1 - .07 * (k % 2)); P = []; sd = 1 if z > 0 else -1
            for q in range(6):
                t = q / 5; A_ = V(*IDLE[j][q], sd * (6 + 9 * j) * t) * g_; wv = 9 * t * L; A_ += V(wv * .7 * math.cos(math.tau * (w_ + k * .19 - .5 * t)), wv * math.sin(math.tau * (w_ + k * .19 - .5 * t)), 0)
                B_ = V(*FWD[j][q], sd * (14 * math.sin(math.pi * min(1, t * 1.6)) * (t < .63) + 3 * t)) + V(0, 3 * math.sin(math.tau * (w_ * 2 + t + k * .3)), 0) if rc > 0 else V(*BACK[j][q], sd * (6 + 7 * j) * t) + V(0, 2.5 * math.sin(math.tau * (w_ * 3 + t + k * .3)), 0)
                v = A_.lerp(B_, min(1.12, abs(rc))); P.append(s + (v if L > .98 else v.lerp(V(-10 * t, 62 * t * (.5 + .1 * k), sd * 34 * t), 1 - L)))
            tube('goo', P, [5.0, 4.6, 3.9, 3.1, 2.1, .9], n=12); spike('goo2', P[-1], P[-1] - P[-2], 11, 1.7)
            for q in (1, 2, 3, 4): d = (P[q + 1] - P[q - 1]).normalized(); o = V(-d.y, d.x, 0); o = o if o.dot(V(-1, .6, 0)) > 0 else -o; spike('goo2', P[q] + o * 2, o + d * .6, 7.5 - q, 1.8)
            out['tend%d' % k] = tuple(P[-1])
    for sd in (-1, 1):
        h, k, an, tl = r.leg[sd]
        with whole():
            flesh(sk, lambda: tube(sk, [h, h.lerp(k, .5), k, k.lerp(an, .4), an], [6.4, 5.2, 4.2, 4.4, 3.2]))
        flesh(pl, lambda: (tube(pl, [h.lerp(k, .12), h.lerp(k, .5), h.lerp(k, .78)], [8.2, 7.4, 6.0]),), smooth=2); flesh(pl, lambda: (tube(pl, [k.lerp(an, .2), k.lerp(an, .45) + V(-.8, 0, 0), k.lerp(an, .9)], [6.1, 6.4, 5.2]),), smooth=2)
        with at(limb(h, k, V(1, 0, 0)) @ TR(0, 7.0, 0) @ RX(-90)): ridge(p2, [(5, -3), (26, -2.6), (30, 0), (26, 2.6), (5, 3)], 1.6, 3)
        ball(p2, k + V(3.2, .5, 0), (3.8, 5, 4.4)); spike(p2, k + V(5, 2, 0), (1, 1.1, 0), 8, 2.6); tube('cubel*', [k.lerp(an, .28) + V(5.6, 0, 2.4 * sd), k.lerp(an, .7) + V(5.4, 0, 2.2 * sd)], .7)
        foot(pl, r, sd, 17, 5, 3, 'claw', 4.6 + 2 * mad, 3.8)
    def torso():
        with at(r.pel): ball(sk, (0, 1, 0), (8, 7, 10))
        with at(r.T): tube(sk, [(0, 0, 0), (-.5, 12, 0), (0, 25, 0)], [8, 6.8, 8.5])
        with at(r.C): ball(sk, (0, 6, 0), (10.5, 15, 14)); tube(sk, [(-1, 18, -16), (0, 21, 0), (-1, 18, 16)], [5, 5.6, 5])
    t = flesh(sk, torso, vox=1.0); paint(t, 'cskin2', lambda x, y, z: (np.abs(np.mod(y + .3 * np.abs(z), 4.6) - 2.3) < .7) & (y < 0), r.C)
    with at(r.pel): flesh(pl, lambda: (torus(pl, (0, 3, 0), 9.6, 3.0, rx=90), ball(pl, (6, -1, 0), (5, 6, 6))), smooth=2); ridge(p2, [(-4, 5), (4, 5), (0, -6)], 2, 3, z=0).matrix_world = STACK[-1] @ TR(9.6, 0, 0) @ RY(90) if not K.DRY[0] else None
    with at(r.T):
        for y in (8, 14): torus(pl, (0, y, 0), 7.6, 2.0, rx=90)
    with at(r.C):
        c = flesh(pl, lambda: (ball(pl, (.5, 9, 0), (12.2, 12, 15.4)), ball(pl, (5, 9, 7), (7.6, 8, 7.6)), ball(pl, (5, 9, -7), (7.6, 8, 7.6)), ball(pl, (1, 0, 0), (10, 7, 11.5))), vox=1.0, smooth=3); paint(c, p2, lambda x, y, z: (np.abs(np.abs(z) - 13 + .5 * (15 - y)) < .9) & (x > 2)); paint(c, p2, lambda x, y, z: (np.abs(y + 1 - .25 * np.abs(z)) < .8) & (x > 0))
        if mad > .2: paint(c, 'hole', lambda x, y, z: (np.abs(z - 6 - 2.4 * np.sin(y * .9) - y * .3) < .8) & (x > 0) | (np.abs(z + 6 - 2 * np.sin(y * .8 + 2) + y * .25) < .7) & (x > 0))
        with at(TR(12.4, 7, 0) @ RY(90)):
            torus(p2, (0, 0, 0), 9.6, 2.3)
            if p['cube'] is None and not mad > .55 and a != 'death':
                with at(RZ(45)): box('cube', (0, 0, 2), (6, 6, 3.6), bev=.5); [cyl('cubel*', (x0 * 6, y0 * 6, 5.6), (x1 * 6, y1 * 6, 5.6), .95) for x0, y0, x1, y1 in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]; box('cubel*', (0, 0, 5.6), (2.4, 2.4, .6), bev=.2)
            else: ball('hole', (0, 0, -1), (8, 8, 2.8)); [tube('cubel*', [(6 * cos(q), 6 * sin(q), .6), (2.6 * cos(q + 25), 2.6 * sin(q + 25), 1.6)], .6) for q in (20, 110, 200, 290)]
        [tube('cubel*', [(9.5, 1, 4.2 * z), (11.6, -4, 2.6 * z), (9, -8, 1.4 * z)], .65) for z in (-1, 1)]; flesh(pl, lambda: [ball(pl, (-9, y, 0), (4.5, 4.5, 4)) for y in (16, 9, 2, -5)], smooth=2); [spike(p2, (-12, y, 0), (-1, .7, 0), 10, 3.0, bow=(0, 2, 0)) for y in (17, 10, 3, -4)]
        flesh(pl, lambda: torus(pl, (0, 21, 0), 7.4, 2.8, rx=90), smooth=2)
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; F = r.C @ TR(0, 19, 18 * sd)
        with whole(): flesh(sk, lambda: (tube(sk, [s, s.lerp(e, .45), e, e.lerp(w, .35), w], [5.8, 4.9, 3.8, 4.4, 2.9]),)); tips = claws(r, sd, 4, 15 + 3 * p['claw'], 2.8, p['grip'], sk, rad=1.75, nail=7 + 9 * p['claw'], palm=4.4)
        flesh(pl, lambda: tube(pl, [e.lerp(w, .22), e.lerp(w, .5), e.lerp(w, .86)], [6.1, 5.9, 4.3]), smooth=2); f = (w - e).normalized(); o = (e - s.lerp(w, .5)).normalized(); [spike(p2, e.lerp(w, q) + o * 4, o - f * .5, 8, 2.3) for q in (.35, .6)]; spike(p2, e, o * 1.0 - f * .7, 9, 2.8)
        with at(F): flesh(pl, lambda: (ball(pl, (0, 0, 2 * sd), (10, 8.4, 8.6)),), smooth=2); ball(p2, (0, 3.4, 2.4 * sd), (8, 6.4, 7)); spike(p2, (-1, 8, 3 * sd), (-.5, 1, .6 * sd), 14, 3.4, bow=(-3, 2, 0)); spike(p2, (-5, 5, 4 * sd), (-1, .7, .7 * sd), 11, 2.8)
        out['tip' if sd > 0 else 'tipf'] = (tips[1], tuple(w))
    flesh(sk, lambda: tube(sk, [r.N @ V(0, -4, 0), r.H @ V(0, 5, 0)], [5.6, 5.2])); [tube('goo', [r.N @ V(3, -2, 2.6 * z), r.N @ V(6.4, 4, 3 * z), r.H @ V(3, 4, 3.6 * z)], 1.1) for z in (-1, 1)]
    with at(r.H @ TR(2.5, 12, 0)):
        h = flesh(sk, lambda: (ball(sk, (-3, 8, 0), (14.6, 14, 13)), ball(sk, (-6, 13, 0), (11, 9.5, 10.5)), ball(sk, (4, -4, 0), (10, 8, 9.6)), ball(sk, (7, -8 - 2.4 * jaw, 0), (7, 5.6, 7.6)), [tube(sk, [(12, 5, 1.5 * z), (11.5, 8.4, 6 * z), (6, 10, 11 * z)], [1.6, 2.2, 1.6]) for z in (-1, 1)]), vox=.85, smooth=3)
        if mad > .2: paint(h, 'cskin2', lambda x, y, z: (np.abs(z - 2 * np.sin(x * .45) - 3) < .7) & (y > 12) | (np.abs(z + 3 - 2 * np.sin(x * .4 + 2)) < .7) & (y > 12) | (np.abs(y - 14 + .5 * np.abs(z) + 2 * np.sin(x * .5)) < .6) & (x < 2)); paint(h, 'cskin2', lambda x, y, z: (np.hypot((y - 8.5) / 7.6, (np.abs(z) - 6.2) / 6.4) + .10 * np.sin(y * 1.9 + z * 1.3) < 1) & (x > 2)) if mad > .2 else None
        o = 2.6 + 3.2 * jaw      # the snarl: always open a little, far up the cheeks
        with at(TR(12.6, -6.6 - jaw, 0)):
            lip = [(-3.6 * abs(q / 8) ** 2.2, o * 1.0 * (1 - (q / 9) ** 2) ** .5 + 1.5 * abs(q / 8) ** 2, q) for q in range(-8, 9, 2)]; lo = [(-3.6 * abs(q / 8) ** 2.2, -o * (1 - (q / 9) ** 2) ** .5 + 1.5 * abs(q / 8) ** 2, q) for q in range(-8, 9, 2)]
            ball('mouth', (-1.8, .4, 0), (3.2, o + .6, 8)); tube('gum', lip, 1.1); tube('gum', lo, 1.1)
            for q in (1, 2, 3, 4, 5, 6, 7): big = 1.35 if q in (2, 6) else 1; spike('tooth', lip[q], (.12, -1, 0), (3.6 + 1.5 * jaw) * big, 1.25, n=4); l_ = lo[q]; spike('tooth', (l_[0], l_[1], l_[2] + .9), (.12, 1, 0), (2.8 + 1.3 * jaw) * big, 1.1, n=4)
        [ball('hole', (14.0, 1.6, 1.3 * z), (.8, 1.3, .6)) for z in (-1, 1)]
        if not p['glass']:
            k = flesh(pl, lambda: (ball(pl, (-3.5, 9, 0), (17, 15, 15.4)), tube(pl, [(8, -5, 11.4), (0, -3, 14.4), (-10, -3, 13), (-17, -2, 0), (-10, -3, -13), (0, -3, -14.4), (8, -5, -11.4)], [2.2, 3, 3.2, 3.4, 3.2, 3, 2.2])), vox=.95, smooth=3)
            if k: cut(k, lambda c: c.y > (1.5 if c.x > 9 else -9))
            v = flesh('visor', lambda: (ball('visor', (-2.2, 6.6, 0), (18.2, 9, 15.4)),), vox=.9, smooth=2)
            if v: cut(v, lambda c: c.x > 2.5 - .25 * (c.y - 6) and 1.5 < c.y < 12.5)
            [tube(p2, [(1, y, 15.2), (8, y, 12.6), (14, y, 6.4), (x, y, 0), (14, y, -6.4), (8, y, -12.6), (1, y, -15.2)], 1.5) for y, x in ((1.4, 16), (13, 14.6))]; flesh(p2, lambda: tube(p2, [(9, 20, 0), (1, 25, 0), (-9, 24, 0), (-18, 17, 0), (-21, 8, 0)], [1.5, 2.6, 3, 2.8, 1.8]), smooth=2)
            for z in (-1, 1): cyl(p2, (-4, 6, 13 * z), (-4, 6, 17.5 * z), 5.4); cyl('cubel*', (-4, 6, 17.4 * z), (-4, 6, 18 * z), 2.6)
            if p.get('crack', 0) > .4: [tube('glint*', q, .5, soft=False) for q in ([(15, 9, 2), (14.3, 7, 5), (12, 9, 7.6), (11, 6, 9)], [(14.3, 7, 5), (13.6, 4, 6)])]
        else:      # the rim that is left of the helmet, and what looked out of it all the time
            k = flesh(pl, lambda: (ball(pl, (-4, 8.6, 0), (17, 15.6, 15.2)),), vox=.95, smooth=2)
            if k: cut(k, lambda c: c.x < -9 + 3.2 * math.sin(c.z * .9 + 1) + 2.4 * math.sin(c.y * .8) - .35 * max(0, c.y - 8) and c.y < 17 + 2.5 * math.sin(c.z * 1.1))
            for z in (-1, 1):
                for x, y, q, s in ((10.2, 5.6, 5.6, 3.5), (11.2, 10.6, 3.0, 2.4), (7.0, 10.0, 9.2, 2.6), (4.8, 4.4, 10.8, 2.0), (7.4, 15.0, 5.4, 2.0)): ball('eye', (x, y, q * z), s); (ball('glint*', (x + s * .55, y + s * .62, q * z - .25 * s + .4 * s * (z > 0)), .8) if s > 2.2 else None)
            [spike(sk, (-6 - 5 * q, 18.5 - q, 4 * z), (-.8, 1, .4 * z), 8, 2.4) for q in range(2) for z in (-1, 1)]
            if p.get('shards'):
                import random; rnd = random.Random(5); t = p['shards'] / 6
                for q in range(13): an_ = rnd.uniform(-60, 200); v = rnd.uniform(16, 46); ridge('visor' if q % 2 else pl, [(0, 4), (3.6, -2), (-3, -3)], 1, 2).matrix_world = STACK[-1] @ TR(6 + v * cos(an_) * (.35 + t), 10 + v * sin(an_) * (.35 + t) - 46 * t * t, rnd.uniform(-20, 20)) @ RZ(rnd.uniform(0, 360) + 300 * t) @ RY(rnd.uniform(0, 90)) @ Matrix.Scale(1.4, 4)
    if p['cube'] is not None and p['cube'] < 1.01:
        c = p['cube']; A_ = r.C @ V(18, 8, 0); B_ = V(p['px'] + 4, 196, 0)
        with at(TR(A_.lerp(B_, c * c * (3 - 2 * c)) + V(1, 0, -1) * 34 * math.sin(math.pi * c)) @ RZ(8)): cube(5 + 2 * c, 45 + 200 * c)
    return out
# the long blow. far = how far along the street his tendrils are (picture px; 0 = they are not on their way)
def comstretch(a, i, n):
    go = dict(reach=1, lean=18, bend=10, px=10, fn=(30, 0, 0, 2), hn=(-4, -36, 20), hf=(0, -34, 18)); F = (180, 350, 570, 712, 730, 730, 730, 692, 566, 400, 260, 170)
    K_ = [dict(reach=-.5, lean=10, far=0), dict(reach=-.9, lean=2, hn=(10, -22, 20), hf=(14, -20, 18), grip=.05, jaw=.9), dict(reach=-1, lean=-2), dict(reach=-1, lean=-3, jaw=1), *[dict(go if k == 0 else dict(px=12, lean=19) if k == 1 else {}, far=f) for k, f in enumerate(F)],
        dict(far=0, reach=.45, lean=18, bend=16, px=5), dict(reach=0, lean=18, bend=20, px=0, fn=(15, 0, 0, 2), hn=(20, -38, 9), hf=(26, -32, 8), grip=.22, jaw=.6)]
    return dict(keys(K_, i, CM), wave=i * .09)
def draw_comstretch(r, p, a, i): return draw_commander(r, p, a, i)
def longtendrils(U, p):
    """all six, from his back to their tips: round his sides, down to the street, and along it wound round each other"""
    L, w_ = p['far'], p['wave']; ROOT = ((16, 7), (17, -7), (8, 9), (10, -9), (-2, 7), (0, -8)); sm = lambda t: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, t))); X0 = 62
    for k, (y, z) in enumerate(ROOT):
        sd = 1 if z > 0 else -1; j = k // 2; s = U @ V(-9, y, z); end = L - (6, 20, 40, 12, 54, 30)[k]; N = max(6, int((end - X0) / 14)); Q = []
        for q in range(N + 1):
            d = X0 + (end - X0) * q / N; tip = sm((end - d) / 130); az = 360 * (d / 210 + k / 6 + w_ * 1.3); rr = 5 + 8 * tip; Q.append(ALONG * d + V(0, 31 + 62 * (1 - sm((d - X0 + 20) / 230)) + 4 * math.sin(d * .021 + w_ * 9) + rr * cos(az), 0) + TOWARDS * (10 * (1 - sm((d - X0) / 160)) + rr * sin(az)))
        A = [s, s + V(-10, 1 - 2 * j, sd * 9), s + V(6, -9 + 2 * j, sd * (20 + 2 * j)), s.lerp(Q[0], .72) + V(0, 0, sd * 9)]; P = spline(A + Q, 4); n = len(P) - 1; D_ = [0]; [D_.append(D_[-1] + (P[q + 1] - P[q]).length) for q in range(n)]; R = [max(.5, 5.6 * sm(.12 + (D_[-1] - d) / 120)) for d in D_]
        tube('goo' if k % 3 else 'goo2', P, R, soft=False, n=12); spike('claw', P[-2], P[-1] - P[-3], 15, 2.2); last = 40 + 9 * k
        for q in range(2, n - 2):
            if D_[q] < last: continue
            last = D_[q] + 62; d = (P[q + 1] - P[q - 1]).normalized(); o = (V(0, 1 if q % 2 else -1, 0) + TOWARDS * .35).normalized(); spike('goo2', P[q] + o * (R[q] - 1.5), o + d * .9, 9, 2.3)
# the shot of the Commander's rifle
def cosmicbolt(a, i, n): return dict(i=i, u=i / n)
def draw_cosmicbolt(p, a, i):
    k = 1 + .12 * S_(p['u']); tube('laser*', [(-34, 0, 0), (-16, 0, 0), (4, 0, 0), (13, 0, 0)], [.6, 3.4 * k, 5.2 * k, 2.4]); tube('glint*', [(-12, .6, 6), (7, .6, 6)], [1, 2])
    for q in range(3): x = 8 - ((q / 3 + p['u']) % 1) * 34; torus('cubel*', (x, 0, 0), 7.5 - .12 * (8 - x), 1.0, ry=90 + 14)
    return {}

# ------------------------------------------------------------------------------------------------ one picture
RIG = dict(grey=dict(leg=(24, 25), hip=4.4, torso=31, chest=.5, sw=9.5, arm=(23, 24), neck=5.5), infested=dict(leg=(21, 21), hip=5.4, torso=29, chest=.5, sw=12.5, arm=(18, 18), neck=5), commander=dict(leg=(37, 37), hip=8, torso=48, chest=.5, sw=18, arm=(35, 35), neck=9, ank=5))
RIG['infestedlash'] = RIG['infested']; RIG['comstretch'] = RIG['commander']
TRAIL = dict(grey=dict(swing=(2, 4, WHITE)), skitter=dict(swing=(2, 3, GREEN)), commander=dict(swing=(3, 5, VIOLET, 'gun'), swing_b=[(3, 4, BLACK, 'tip'), (7, 8, BLACK, 'tipf')]))
HERE_ = globals()
def build(name, a, i, n):
    p = HERE_[name](a, i, n)
    if name in RIG:
        r = Rig(p, **RIG[name])
        with at(r.root): return HERE_['draw_' + name](r, dict(Rig.D, **p), a, i), r
    return HERE_['draw_' + name](p, a, i), None
def shoot_(f, tmp, x):
    if os.environ.get('TRAILS'): D = np.load(f, allow_pickle=False); np.savez_compressed(f, **{**{k: D[k] for k in D.files}, **x})      # only the blurs again, without a new render
    else: shoot(f, tmp, x)
def trails(name, a, i, n):
    T = TRAIL.get(name, {}).get(a); out = []
    if not T: return out
    L = T if isinstance(T, list) else [T]
    for first, last, col, *who in L:
        if not first <= i <= last: continue
        A, B = [], []; K.DRY[0] = True
        for k in range(13):
            o, r = build(name, a, i - 1.15 + 1.15 * k / 12, n); M = STACK[-1] @ (r.root if r else Matrix.Identity(4)); t = o[who[0] if who else 'tip']; A.append(tuple(M @ Vector(t[0]))[:2]); B.append(tuple(M @ Vector(t[1]))[:2])
        K.DRY[0] = False; w = who[0] if who else 'tip'; L = [M @ Vector(c) for c in r.arm[-1 if w == 'tipf' else 1]] if r else [M @ Vector(c) for c in t]; out.append(dict(a=A, b=B, c=col, side='far' if w == 'tipf' else 'near', limb=[[*x, *y, 13] for x, y in zip(L, L[1:])] + [[*(M @ Vector(t[1])), *(M @ Vector(t[0])), 12]]))      # side: see trails() in bosses3d.py
    return out
if __name__ == '__main__':
    OUT, SS, JOBS = sys.argv[sys.argv.index('--') + 1], int(sys.argv[sys.argv.index('--') + 2]), sys.argv[sys.argv.index('--') + 3:]; I.COL = {**COL, **PCOL}
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    tmp = os.path.join(OUT, 'tmp_%d' % os.getpid()); os.makedirs(tmp, exist_ok=True); last = None
    for j in JOBS:
        name, a, i = j.split(':'); i = int(i); pr = PROPS.get(name); n = pr[0] if pr else dict((r[0], r[1]) for r in ROWS[name])[a]
        try:
            if last != name:
                for o in list(bpy.context.scene.collection.objects): bpy.data.objects.remove(o)
                setup(tmp, *(pr[1] if pr else CAN[name]), SS); last = name
            clear(); STACK.append(STACK[-1] @ view(*(pr[2] if pr else (0, 0) if a == 'wall' or name == 'cosmicbolt' else ()))); t = [] if pr else None; HERE_['draw_' + name](i) if pr else build(name, a, i, n); t = t if pr else trails(name, a, i, n); shoot_(os.path.join(OUT, '%s_%s_%d.npz' % (name, a, i)), tmp, dict(trail=np.array(json.dumps(t)))); print('ALIEN', j)
        except Exception as e: import traceback; print('FAILED', j, repr(e)); traceback.print_exc(limit=-4)
    import shutil; shutil.rmtree(tmp, ignore_errors=True)
