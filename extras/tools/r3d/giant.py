"""v65: the patchwork giant and his runaway hand, modelled again from the bones up (they were in haunt.py before)."""
import math
import numpy as np
from core import *
from cast import Mats
from flesh import *
def _S(*a):
    from creatures import Scene
    return Scene(*a)
def tip():
    import creatures; return creatures.TIP_
FSK = ('#1f3a2c', '#37644a', '#5a9468', '#8ac088', '#c4e6b0'); FSK2 = ('#4a3226', '#7a5642', '#ac8264', '#d4ab88', '#f0d2b2'); FSK3 = ('#3a3450', '#5e5678', '#8a82a4', '#b4aec8', '#dcd8e8')      # his own skin, half a face and a hand of somebody else, the other hand of a third man
COAT = ('#12131f', '#212436', '#343950', '#4e5672', '#78829e'); COAT2 = ('#1c1520', '#33283a', '#4e4056', '#6e5e76', '#94859a'); SHIRT = ('#4c4236', '#7a6c58', '#aa9a7e', '#d2c4a4', '#eee4ca'); TROU = ('#1e1613', '#362a24', '#544238', '#766052', '#9c8474'); BOOT = ('#0e0b0c', '#1d1716', '#322724', '#4e3d37', '#74605a'); SOLE = ('#08070a', '#121014', '#1e1a20', '#2e2830', '#443c46')
FCOL = dict(skin=FSK, hand2=FSK2, hand1=FSK3, coat=COAT, patch=COAT2, shirt=SHIRT, trou=TROU, bootm=BOOT, sole=SOLE, hairm=('#07070b', '#10111a', '#1c1e2c', '#2f3346', '#4c5268'), thread='#120d10', copper=('#4e2010', '#8c421c', '#c87032', '#ee9e58', '#ffd49a'), brass=('#5a3a14', '#946a22', '#cf9f3c', '#f0cc6a', '#fff0b4'), bone=('#6e6450', '#a89c80', '#d8ceb0', '#f0e8d0', '#fffaf0'), gore=('#3a0a14', '#6c1626', '#a02a38', '#c84a50', '#e8807a'), nail=('#5c5238', '#8a7c54', '#b8a878', '#dcd0a0', '#f4ecc8'))
def stitch(s, m, c, d, r, n=9, L=2.4, w=.62):
    """thread round a wrist: a ring and the stitches across it"""
    d = norm(d); s.group(); s.ring(m('thread'), c, d, r, .75); e1 = norm(np.cross(d, V(.2, .3, 1))); e2 = np.cross(d, e1)
    for k in range(n): a = (k + .5 * (k % 2) * .4) / n * T_; o = c + (e1 * math.cos(a) + e2 * math.sin(a)) * (r + .25); l = L * (1 + .25 * (k % 2)); s.group(); s.cone(m('thread'), o - d * l, o + d * l, w)
HIP, UA, FA = 41., 22.5, 22.
BASE = K(x=0., y=0., zz=0., lean=9., tw=4., tp=0., rl=0., af=(8., .93, 5.), an=(2., .93, -5.), wf=4., wn=4., gf=.42, gn=.42, rf=.25, rn=.25, nod=4., turn=0., tilt=0., mo=.12, br=0., ff=(9., 0., 12., 0.), fn=(-8., 0., -12., 0.), sq=0., blink=0., off=0., hold=0., ho=0.)
#   x y zz = the hips; lean = chest forward, tw / tp = twist of chest / hips, rl = roll to the side; af an = (angle, stretch, sideways) of the far / near arm; wf wn = wrist; gf gn = grip; rf rn = 0 palm in, 1 palm down; ff fn = feet (forward, up, sideways, pitch); sq = chest full of air
SWING = [(0, K()), (1.2, K(y=-4, x=-1, lean=15, tw=8, tp=3, af=(20, .84, 7), an=(8, .9, -7), gf=.8, wf=0, nod=8, mo=.2, ff=(13, 0, 12, 0), fn=(-9, 0, -12, 0))), (3, K(y=0, x=-3, lean=0, tw=-14, tp=-5, af=(100, .74, 10), an=(26, .88, -9), gf=1., wf=-10, nod=0, mo=.5)), (5, K(y=1.5, x=-5, lean=-12, tw=-26, tp=-9, af=(176, .84, 12), an=(34, .86, -11), wf=-24, nod=-7, mo=.9, br=1., ff=(14, 0, 12, 7), fn=(-11, 0, -12, 0), sq=1.)), (6, K(y=1.8, x=-5.5, lean=-14, tw=-29, tp=-10, af=(183, .86, 12), an=(36, .86, -11), wf=-28, nod=-8, mo=1.)),
         (6.65, K(y=-4, x=2, lean=22, tw=0, tp=-2, af=(118, .97, 6), an=(4, .92, -9), wf=-6, nod=-10, ff=(20, 1, 12, 8), sq=0.)), (7, K(y=-14, x=8, lean=50, tw=20, tp=8, af=(38, .985, -3), an=(-46, .9, -12), wf=8, nod=-22, mo=1., ff=(25, 0, 12, 0), fn=(-15, 0, -12, -16))), (8, K(y=-16.5, x=9, lean=55, tw=23, tp=9, af=(33, .95, -3), an=(-52, .88, -12), nod=-24, mo=.8, fn=(-16, 0, -12, -20))), (9.2, K(y=-14, x=8, lean=47, tw=19, af=(34, .92, 0), an=(-36, .88, -11), nod=-18, mo=.4, br=.4)), (11, K(y=-5, x=4, lean=22, tw=9, tp=3, af=(24, .88, 4), an=(-6, .92, -7), gf=.7, wf=4, nod=-3, mo=.2, br=0., ff=(17, 0, 12, 0), fn=(-10, 0, -12, 0)))]
BRACE = [(0, K(lean=12, y=-2)), (1.5, K(lean=2, tw=-6, y=1, x=-3, af=(-12, .86, 9), an=(-18, .86, -9), gf=.9, gn=.9, nod=-4, mo=.6, sq=1., ff=(12, 0, 12, 6), br=.6)), (3.4, K(lean=30, tw=4, y=-12, x=-3, af=(-40, .84, 12), an=(-46, .84, -12), gf=1., gn=1., nod=-18, mo=.9, br=1., sq=.4, ff=(15, 0, 12, 0), fn=(-18, 0, -12, -10))), (5, K(lean=36, tw=6, y=-15, x=-6, af=(-54, .86, 13), an=(-60, .86, -13), nod=-25, mo=1., fn=(-23, 0, -12, -24)))]
RIP = [(0, K(lean=10)), (2, K(lean=16, tw=10, y=-3, af=(30, .70, -12), an=(33, .66, 6), gf=.3, gn=.35, wf=14, wn=8, rf=.2, nod=17, mo=.2, br=.4)), (3.5, K(lean=18, tw=13, y=-4, af=(29, .63, -16), an=(31, .63, 7), gf=.95, nod=19, mo=.5, br=1.)), (4.4, K(lean=14, tw=6, y=-2.5, af=(33, .68, -14), an=(27, .66, 5), nod=8, mo=.9)), (5.2, K(lean=19, tw=14, y=-4.5, af=(28, .62, -16), an=(32, .62, 7), nod=17, mo=.6)), (6.2, K(lean=8, tw=0, y=-1, af=(38, .72, -11), an=(23, .68, 3), nod=2, mo=1.)), (6.95, K(off=0., hold=0.)), (7, K(lean=-5, tw=-20, tp=-5, y=1, x=-2, af=(92, .72, 6), an=(8, .84, -8), gf=.75, wf=10, wn=8, rf=.6, nod=-9, mo=1., br=1., off=1., hold=1., ho=0.)), (8.6, K(lean=-10, tw=-28, tp=-9, y=1.5, x=-4, af=(158, .80, 11), an=(14, .88, -9), nod=-5, mo=.6, ff=(13, 0, 12, 8), ho=1.)), (9.6, K(lean=-13, tw=-32, tp=-11, x=-5, af=(178, .78, 12), an=(18, .88, -9), nod=-4, mo=.8, hold=1.)), (10, K(hold=1.)),
       (10.9, K(hold=0., lean=20, tw=14, tp=4, y=-4, x=4, af=(98, .97, 4), an=(-30, .9, -11), gf=.15, wf=-6, nod=-9, mo=1., ff=(21, 0, 12, 0), fn=(-13, 0, -12, -12))), (12, K(lean=30, tw=24, tp=8, y=-7, x=6, af=(66, .97, 0), an=(-44, .9, -11), nod=-13, mo=.8)), (14, K(lean=15, tw=8, tp=2, y=-2, x=2, af=(28, .93, 4), an=(-6, .93, -6), gf=.35, wf=6, rf=.3, nod=1, mo=.2, br=0., ff=(13, 0, 12, 0), fn=(-9, 0, -12, 0)))]
def pose(an, i, n):
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); p = dict(BASE)
    if an == 'walk':
        A, B = gait(i / n, 12, 6.5), gait(i / n + .5, 12, 6.5); c2 = math.cos(2 * a - 1.0); p.update(ff=(A[0], A[1], 11., A[2]), fn=(B[0], B[1], -11., B[2]), y=-2.2 - 1.7 * c2, zz=-2.6 * math.sin(a - .35), rl=4.5 * math.sin(a - .3), x=1., lean=15 + 2 * math.cos(2 * a - .4), tw=-9 * cs, tp=6 * cs, af=(9 - 19 * math.cos(a - .35), .92, 6. + 1.5 * sn), an=(7 + 19 * math.cos(a - .35), .92, -6. + 1.5 * sn), wf=6 + 9 * math.sin(a - .7), wn=6 - 9 * math.sin(a - .7), nod=6 - 3 * math.cos(2 * a - 1.4), turn=3 * cs, tilt=-3 * math.sin(a - .8), gf=.38 + .08 * sn, gn=.38 - .08 * sn)
    elif an == 'stand': b = math.sin(a - .5); p.update(y=.5 * sn - .6, sq=.5 + .5 * sn, lean=10 - 1.6 * sn, tw=4 + 1.2 * math.sin(a + .8), af=(8 + 2.6 * b, .93, 5.5 + .5 * sn), an=(2 - 2.6 * math.sin(a - .9), .93, -5.5 - .5 * sn), wf=5 + 3 * b, wn=5 + 3 * math.sin(a - 1.1), gf=.42 + .10 * math.sin(a - 1.2), gn=.40 + .10 * math.sin(a - 1.7), nod=5 - 2.2 * math.sin(a - .7), tilt=1.6 * math.sin(a + .4), mo=.1 + .08 * sn)
    elif an == 'talk': k = (.15, .8, 1., .45, .9, .55, .2, .1)[int(i) % 8]; p.update(lean=11 - 1.5 * sn, y=-1, af=(43 + 2.5 * sn, .66, -5), an=(47 - 2.5 * sn, .64, 2), gf=.16 + .1 * sn, gn=.16 - .1 * sn, wf=36, wn=36, rf=-.75, rn=-.75, nod=14 - 9 * (.5 - .5 * cs), turn=5 * sn, tilt=3 * math.sin(a + 1), mo=.12 + .75 * k, br=.9)
    elif an == 'charge': A, B = gait(i / n, 21, 13, 14, 48, .42), gait(i / n + .5, 21, 13, 14, 48, .42); p.update(ff=(A[0] - 5, A[1], 11., A[2]), fn=(B[0] - 5, B[1], -11., B[2]), y=-11 + 3.2 * math.sin(2 * a - .6), x=6, zz=-1.6 * sn, rl=5 * sn, lean=47 + 3 * math.cos(2 * a), tw=-12 * cs, tp=8 * cs, af=(-38 - 20 * cs, .78, 13), an=(-38 + 20 * cs, .78, -13), gf=1., gn=1., nod=-32 + 3 * math.cos(2 * a - .8), mo=.95, br=1.)
    elif an == 'death': p.update(lean=2, tw=0, af=(24, .9, 12), an=(14, .9, -12), gf=.15, gn=.15, wf=12, wn=12, nod=-8, mo=.7, ff=(10, 0, 13, 0), fn=(-2, 0, -13, 0))
    else: p = curve(p, dict(swing=SWING, brace=BRACE, rip=RIP)[an], i)
    return p
def frank(anim, i, n):
    """sewn together out of several people: half of the face is somebody else's, a crooked seam runs over the skull, two copper coils stand out of the back, and the hands never belonged to him"""
    one = anim.endswith('_h'); an = anim[:-2] if one else anim; S_ = 1.60; s = _S(S_, 34, 7); m = Mats(FCOL); s.segs = []; p = pose(an, i, n); loop = an in ('stand', 'walk', 'talk', 'charge'); q0 = pose(an, i - .9 if loop else max(0, i - .9), n); gone = one or p['off'] > .5; hold = p['hold'] > .5
    t_ = tip(); lp = max(0, min(1, (t_[0] - 30) / 45)) if t_ else 0; dead = t_ is not None and t_[0] > 70 and an == 'death'
    def frames(p):
        H = V(p['x'], HIP + p['y'], p['zz']); Rp = ry(p['tp']) @ rx(p['rl']) @ rz(-p['lean'] * .30); W = H + Rp @ V(0, 9, 0); Rm = ry((p['tp'] + p['tw']) / 2) @ rx(p['rl'] * .2) @ rz(-p['lean'] * .68); B = W + Rm @ V(0, 9, 0); Rc = ry(p['tw']) @ rx(-p['rl'] * .5) @ rz(-p['lean']); return H, Rp, W, Rm, B, Rc
    H, Rp, W, Rm, B, Rc = frames(p); H0, _, _, _, B0, Rc0 = frames(q0); pl = lambda x, y, z: H + Rp @ V(x, y, z); ml = lambda x, y, z: W + Rm @ V(x, y, z); tl = lambda x, y, z: B + Rc @ V(x, y, z); vel = (B0 + Rc0 @ V(0, 14, 0)) - tl(0, 14, 0); vel = vel * min(1, 9 / (np.linalg.norm(vel) + 1e-6)); sq = p['sq']
    # ---- legs
    for z, ft, w in ((-1, p['fn'], 0), (1, p['ff'], 1)):
        fx, fy, fz, fp = ft; Rf = rz(fp); o = V(fx + (9 if fp < 0 else -6) , fy + 0, fz + p['zz'] * .15); f = lambda x, y, z_: o + Rf @ V(x - (9 if fp < 0 else -6), y, z_)      # rolls over the ball of the foot, or stands on the heel
        hp = pl(0, -1, z * 8.8); ank = f(-1.5, 12, 0); kn, ank_ = ik(hp, ank, 18.2, 17.4, V(1, .08, z * .22)); sh_ = norm(kn - ank)
        s.group(2.6); s.cone(m('trou'), hp, kn, 9.6, 7.6); s.ell(m('trou'), hp + (kn - hp) * .45 + V(1.6, 0, 0), (8.8, 9.6, 8.6)); s.ell(m('trou'), kn + V(.8, 0, 0), (7.8, 7.6, 7.4)); cu_ = ank + sh_ * 4.6; s.cone(m('trou'), kn, cu_, 7.4, 7.8); g1 = s.g; folds(s, g1, m, kn, cu_, 7.6, 3, 1.1 * z, (.18, .95), 1.1, .24); folds(s, g1, m, hp, kn, 8, 3, .6 + z, (.62, 1.), 1.2, .26); s.group(.5); rags(s, m('trou'), ringpts(cu_ + sh_ * .6, sh_, 7.5, 9), -sh_ * 5.2, 2 * w, .9, vel * .2)
        if z < 0:      # a patch on the near knee, and its stitches
            c_ = kn + V(3.6, .4, -5.2); e = norm(V(.55, .05, -.84)); F = frame_from(np.cross(UP, e), UP); s.tex.append(((g1,), lambda P, N, c_=kn + V(2, 1, 0): (lambda q: np.where((np.abs(q[:, 0] - .1 * q[:, 1]) < 5.0) & (np.abs(q[:, 1] + .1 * q[:, 0]) < 4.4) & (q[:, 2] < 0), np.where((np.abs(q[:, 0] - .1 * q[:, 1]) > 4.0) & (np.mod(q[:, 1] + 20, 2.4) < 1.0) | (np.abs(q[:, 1] + .1 * q[:, 0]) > 3.5) & (np.mod(q[:, 0] + 20, 2.4) < 1.0), -2, m('patch')), 0))(P - c_)))
        s.group(); s.cone(m('skin'), ank + sh_ * 7, ank - sh_ * 1, 4.6, 4.6)
        s.group(1.5); s.cone(m('bootm'), f(-1.6, 13, 0), f(-1, 6, 0), 5.9, 6.3); s.ell(m('bootm'), f(3.4, 6.6, 0), (8.6, 4.8, 6.4), Rf); s.ell(m('bootm'), f(10.4, 5.2, 0), (6.6, 4.8, 6.9), Rf); s.ell(m('bootm'), f(-3.6, 5, 0), (5.2, 4.8, 6.0), Rf); s.box(m('bootm'), f(3, -7, 0), (30, 9, 20), Rf, 0, op=1); bg = s.g
        s.group(.6); s.ell(m('bootm'), f(12.6, 5.0, 0), (5.4, 4.2, 6.5), Rf); s.box(m('bootm'), f(3, -7, 0), (30, 9, 20), Rf, 0, op=1)      # toe cap
        s.group(.8); s.ell(m('sole'), f(8.6, 1.4, 0), (9.6, 2.6, 7.6), Rf); s.ell(m('sole'), f(-3.4, 1.4, 0), (6.6, 2.6, 6.8), Rf); s.box(m('sole'), f(3, -20, 0), (40, 20, 30), Rf, 0, op=1); s.box(m('sole'), f(3, 23, 0), (40, 20, 30), Rf, 0, op=1); s.group(); s.box(m('sole'), f(-3.6, 1.4, 0), (4.6, 1.6, 6.2), Rf, .5)
        [(s.group(), s.cone(m('shirt'), f(3.0 - k * 1.7, 11.0 + k * 1.5, -3.2), f(3.8 - k * 1.7, 11.4 + k * 1.5, 3.2), .62)) for k in range(3)]; s.group(); s.ring(m('sole'), f(-1.7, 13.4, 0), norm(f(-1.6, 13, 0) - f(-1, 6, 0)), 5.7, .9)
    # ---- hips, belly, chest
    s.group(4); s.ell(m('trou'), pl(-.6, 0, 0), (11.6, 9.0, 13.6), Rp); s.ell(m('trou'), pl(-4, -3, 0), (8.4, 7, 11), Rp); s.group(); s.ell(m('bootm'), pl(0, 6.2, 0), (12.6, 2.7, 14.2), Rp); s.group(); s.box(m('brass'), pl(12.2, 6.2, 0), (1.3, 3.2, 3.8), Rp, .6); s.group(); s.box(m('bootm'), pl(13.3, 6.2, 0), (.6, 1.4, 1.8), Rp, .3)
    s.group(4.5); s.ell(m('shirt'), ml(.8, 3, 0), (12.2, 10.6, 13.4), Rm); s.ell(m('shirt'), tl(1.6, 11, 0), (13.0 + sq, 14.6, 16.4), Rc); s.ell(m('shirt'), tl(6.4 + .6 * sq, 14.5, 6.6), (7.6, 6.6, 8.6), Rc); s.ell(m('shirt'), tl(6.4 + .6 * sq, 14.5, -6.6), (7.6, 6.6, 8.6), Rc); tg = s.g      # broad chest under a shirt that was white once
    s.tex.append(((tg,), lambda P, N: (lambda q: np.where((np.abs(np.mod(q[:, 1] + 1.6 * np.sin(q[:, 2] * .33) + 40, 6.4) - .5) < .5) & (q[:, 1] < 12) & (np.abs(q[:, 2]) > 2.4), -1, np.where((np.sin(q[:, 1] * .55 + 1) * np.sin(q[:, 2] * .6 + 2) > .80), -1, 0)))((P - B) @ Rc)))
    # the long scar down his front
    F_ = lambda y, z, e=0: (ml(13.0 + e - .02 * (y - 3) ** 2 - .04 * z * z, y, z) if y < 6 else tl(14.0 + e - .012 * (y - 24) ** 2 * (y > 24), y - 9, z)); s.group(); s.chain(m('thread'), [F_(y, z, .2) for y, z in ((0, 1.2), (6, -.6), (12, .8), (18, -.4), (24, .6))], [.55] * 5); [(s.group(), s.cone(m('thread'), F_(y, z - 2.2, .2), F_(y + 1, z + 2.2, .2), .55)) for y, z in ((3, .4), (8, 0), (13, .6), (18, -.4), (23, .4))]
    # ---- the short jacket: never closed, torn at the hem and at the elbows
    s.group(4); s.ell(m('coat'), tl(-2.6, 10.5, 0), (14.6 + sq, 16.4, 19.6), Rc); s.ell(m('coat'), tl(-4.6, 18, 0), (12, 9.6, 18), Rc); s.ell(m('coat'), ml(-2.0, 4, 0), (13.4, 10.6, 15.8), Rm)
    [s.ell(m('coat'), tl(-.4, 21.5 + .5 * sq, z * 19.5), (9.6, 8.0, 8.8), Rc) for z in (-1, 1)]; [s.cone(m('coat'), tl(-1.5, 27.5, z * 6), tl(-.5, 23, z * 19), 6.0, 7.0) for z in (-1, 1)]      # neck muscles running down into the shoulders
    s.box(m('coat'), tl(20.6, 4, 0), (12, 46, 8.6), Rc @ rz(4), op=1); s.box(m('coat'), ml(19.4, 0, 0), (11, 15, 10.4), Rm, op=1); s.box(m('coat'), ml(0, -16, 0), (40, 12, 40), Rm, op=1); cg = s.g
    def seams(P, N):
        q = (P - B) @ Rc; sh = np.abs(np.abs(q[:, 2]) - 14.2 - .06 * (q[:, 1] - 12) ** 2 * (q[:, 1] < 20) * .2); back = (np.abs(q[:, 2] + .4) < .55) & (q[:, 0] < -6); cr = np.mod(q[:, 1] * .16 + np.abs(q[:, 2]) * .11 + 5, 1); return np.where((sh < .6) & (q[:, 1] > 6) | back, -2, np.where((cr < .17) & (q[:, 1] < 13) & (q[:, 1] > -8), -1, np.where((cr < .34) & (cr > .2) & (q[:, 1] < 13), -3, 0)))
    s.tex.append(((cg,), seams))
    hem = [ml(-2.0 + 13.0 * math.cos(t), -4.6, 15.4 * math.sin(t)) for t in np.linspace(math.radians(52), math.radians(308), 14)]; s.group(.5); rags(s, m('coat'), hem, Rm @ V(0, -8.4, 0), 1, 1.0, vel * .55)
    for z in (-1, 1): s.group(.5); s.quad(m('patch'), tl(10.0, 25, z * 6.6), tl(12.2, 19.5, z * 12.2), tl(13.8, 9, z * 9.0), tl(13.2, 13, z * 6.6), 1.0); s.tri(m('patch'), tl(12.2, 19.5, z * 12.2), tl(12.6, 15.8, z * 13.6), tl(13.4, 14.8, z * 10.0), 1.0)      # lapels
    s.group(1.0); C_ = [(9.0, 25.5, 6.8), (3.0, 29.6, 10.6), (-4.4, 31.2, 9.6), (-8.2, 31.6, 4.2), (-8.2, 31.6, -4.2), (-4.4, 31.2, -9.6), (3.0, 29.6, -10.6), (9.0, 25.5, -6.8)]; [s.cone(m('patch'), tl(*C_[q]), tl(*C_[q + 1]), 2.5, 2.5) for q in range(7)]      # collar
    s.group(); [s.ell(m('brass'), tl(13.8 - .0 * k, 6 - 7 * k, 9.4), (1.0, 1.5, 1.5), Rc) for k in range(2)]
    # ---- the coils that woke him
    for z in (-1, 1):
        o = tl(-11.5, 22, z * 9.0); d = norm(Rc @ V(-.50, .85, z * .16)); s.group(.6); s.cone(m('bootm'), o - d * 4, o + d * 1.5, 4.6, 3.8); s.group(); s.cone(m('bone'), o, o + d * 15.5, 2.3); s.group(); [s.ring(m('copper'), o + d * (3.0 + k * 2.15), d, 3.3, 1.12) for k in range(6)]; s.group(1); s.cone(m('brass'), o + d * 15, o + d * 17, 2.8, 2.6); s.ell(m('brass'), o + d * 19.4, (3.9, 3.9, 3.9)); s.group(); s.chain(m('copper'), [o + d * 2, o + d * 1 + Rc @ V(-4, -3, z * 2), tl(-13, 12, z * 6), tl(-12, 4, z * 9)], [.9] * 4)
    # ---- head
    HR = ry(18 + p['tw'] * .25 + p['turn']) @ rx(p['tilt']) @ rz(-p['nod'] - p['lean'] * .22); c = tl(9.0, 42.5, 0); hl = lambda x, y, z: c + HR @ V(x, y, z); M = m('skin'); mo = p['mo']; br = p['br']; J = mo * 3.2
    s.group(3); s.cone(M, tl(0, 22, 0), hl(-3, -8, 0), 10.6, 9.2); [s.cone(M, tl(4, 23, z * 5), hl(-1, -8, z * 7.6), 3.4, 3.0) for z in (-1, 1)]; stitch(s, m, tl(3.0, 28.0, 0), hl(-1, 0, 0) - tl(0, 22, 0), 9.9, 11, 2.0)
    s.group(3.2); s.ell(M, hl(-1.8, 4.6, 0), (14.0, 14.2, 13.4), HR); s.ell(M, hl(2.8, -4.4, 0), (11.4, 11.2, 11.2), HR); s.ell(M, hl(5.0, -12.6 - J, 0), (8.2, 5.6, 8.8), HR); s.ell(M, hl(9.0, -14.4 - J, 0), (4.4, 3.8, 5.2), HR)      # skull, face, big jaw, chin
    s.cone(M, hl(11.4, 5.4, -7.4), hl(11.8, 4.8, 0), 3.2, 3.0); s.cone(M, hl(11.8, 4.8, 0), hl(10.4, 5.0, 7.2), 3.0, 2.6); hg = s.g
    tex = lambda P, N: (lambda q: np.where(q[:, 2] - 1.3 * np.sin(q[:, 1] * .5) < -1.6, m('hand2'), 0))((P - c) @ HR); s.tex.append(((hg,), tex))
    s.group(1.3); s.cone(M, hl(12.4, 3.2, 1.2), hl(15.4, -4.4, 1.0), 1.9, 2.8); s.ell(M, hl(13.6, -5.2, 3.0), (2.4, 2.0, 1.9), HR); s.ell(M, hl(13.6, -5.2, -1.2), (2.4, 2.0, 1.9), HR); ng = s.g
    for z in (-1, 1): Me = M if z > 0 else m('hand2'); s.group(.8); s.ell(Me, hl(-1.4, -1.4, z * 13.0), (3.9, 5.8, 2.3), HR @ ry(z * -18)); s.ell(Me, hl(-.2, -1.6, z * 14.8), (2.0, 3.2, 1.6), HR, op=1); s.ell(Me, hl(-.6, -5.6, z * 13.2), (1.8, 1.8, 1.5), HR)
    # hair: black, lank, combed by nobody
    vh = HR.T @ vel * .10
    for r, (th, L) in enumerate(((40, 10), (56, 12), (74, 13), (94, 13), (114, 13), (134, 13), (154, 11))):
        for k in range(-4, 5):
            ph = k * 21 + (r % 2) * 10 + 5 * math.sin(k * 5 + r * 3); a_, b_ = math.radians(th), math.radians(ph); e = V(math.cos(a_), math.sin(a_) * math.cos(b_), math.sin(a_) * math.sin(b_)); t = V(-math.sin(a_), math.cos(a_) * math.cos(b_), math.cos(a_) * math.sin(b_)); jig = .5 * math.sin(k * 7.1 + r * 4.3)
            if e[0] > .10 and e[1] < .60 or e[1] < -.45: continue
            o = V(-1.8, 4.6, 0) + e * V(13.4, 13.7, 12.8); s.group(.45); strand(s, m('hairm'), hl(*o), HR @ (t * 1.1 + e * (.55 + .3 * jig) + V(0, 0, jig * .5)), L * (1 + .22 * jig), HR @ (V(-.10, -.55, 0) + vh) if r > 1 else HR @ (V(.2 * (k % 2), -.3, .16 * k * .3) + vh), 2.7, 4, tip=.25)
    s.group(2); s.ell(m('hairm'), hl(-3.6, 6.0, 0), (13.4, 13.6, 13.6), HR); s.ell(m('hairm'), hl(20.4, -3.2, 0), (18.8, 13.8, 20), HR, op=1); s.box(m('hairm'), hl(0, -14, 0), (30, 11.4, 30), HR, op=1)
    def face(z_):
        Hg = [hg, ng]; U = z_.R * S_; g = lambda y, z, x=0: z_.fr(hl(14.0 + x - .036 * z * z - max(0, -y - 9) * .10, y, z)); D = (18, 20, 22)
        for z, w in ((-5.9, 1.04), (5.3, .92)):
            x, y = g(.6, z); z_.oval(x, y + .2 * U, 5.0 * U * w, 3.9 * U, (28, 40, 38) if z > 0 else (62, 40, 38), Hg, .85, soft=.7 * U)      # deep sockets
            if dead: z_.stroke([(x - 2.8 * U * w, y), (x, y + 1.0 * U), (x + 2.8 * U * w, y)], 1.0 * U, (20, 18, 20), Hg); continue
            z_.oval(x, y + .1 * U, 3.3 * U * w, 2.3 * U, (212, 214, 96), Hg); z_.oval(x, y + .1 * U, 2.5 * U * w, 1.7 * U, (250, 248, 176), Hg); z_.oval(x + .7 * U, y + .2 * U, 1.05 * U, 1.35 * U, (30, 22, 18), Hg)
            s_ = 1 if z > 0 else -1; cA, cB = (y - (1.0 - .2 * br) * U, y - (1.9 - 1.5 * br * 0) * U); lid = (54, 92, 68) if z > 0 else (122, 86, 68); T = 3.4 * U; inner, outer = (.4 + .9 * br, 1.2 - .5 * br); xi, xo = x - s_ * 3.7 * U * w, x + s_ * 3.7 * U * w; z_.poly([(xi, y - T), (xo, y - T), (xo, y - outer * U), (xi, y - inner * U)], lid, Hg); z_.stroke([(xi, y - inner * U), (xo, y - outer * U)], .75 * U, (22, 20, 22), Hg); z_.stroke([(x - 2.7 * U * w, y + 2.6 * U), (x + 2.4 * U * w, y + 2.9 * U)], .6 * U, (30, 38, 36), Hg, .8)      # heavy lids, bags under them
        SM = [(15, -3.0), (11.6, -.8), (7.4, -2.8), (3.0, -.9), (-1.2, -2.8), (-3.6, -2.2)]; z_.stroke([g(*q) for q in SM], 1.0 * U, (26, 16, 20), Hg); [z_.stroke([g(y, q - 2.2), g(y + .4, q + 2.2)], .85 * U, (26, 16, 20), Hg) for y, q in ((13.2, -1.8), (10.2, -1.3), (7.4, -2.8), (4.8, -1.6))]
        z_.stroke([g(-4.6, 8.4), g(-11.6, 6.8)], .9 * U, (26, 16, 20), Hg); [z_.stroke([g(q, 6.0), g(q - .5, 9.8)], .75 * U, (26, 16, 20), Hg) for q in (-6.0, -8.4, -10.6)]; [z_.oval(*g(-6.0, z, 2.2), .8 * U, .6 * U, (24, 30, 28), Hg) for z in (-.8, 2.6)]
        T, h = -9.0, 1.2 + 4.4 * mo; z_.poly([g(T + .3, -6.4), g(T + .7, -3), g(T + .4, 0), g(T + .7, 3), g(T + .2, 6.0), g(T - h * .8, 5.4), g(T - h, 2.4), g(T - h, -2.4), g(T - h * .8, -5.6)], D, Hg)
        if mo > .3: z_.poly([g(T - h * .62, -4.2), g(T - h * .62, 4.0), g(T - h, 2.4), g(T - h, -2.4)], (120, 40, 48), Hg)
        [z_.poly([g(T - h * .92 - .3, q - .95), g(T - h * .92 - .3, q + .95), g(T - h * .92 + t, q + .7), g(T - h * .92 + t, q - .7)], (226, 216, 170), Hg) for q, t in ((-4.4, 2.6), (-2.1, 1.4), (.2, 1.5), (2.3, 1.3), (4.3, 2.4))]      # the lower teeth stand out
        if mo > .3: [z_.poly([g(T + .4, q - .85), g(T + .4, q + .85), g(T - 1.1, q + .6), g(T - 1.1, q - .6)], (206, 196, 152), Hg) for q in (-3.4, -1.2, 1.1, 3.3)]
        z_.stroke([g(T - h - .5, -4.8), g(T - h - .9, 0), g(T - h - .5, 4.6)], .8 * U, (150, 180, 140), Hg, .35)
    s.hd.append(face)
    # ---- arms: coat to the elbow, his own skin, the seam, somebody else's hand
    for z, A, wr, gr, ro, off in ((1, p['af'], p['wf'], p['gf'], p['rf'], 0), (-1, p['an'], p['wn'], p['gn'], p['rn'], gone)):
        sh = tl(-.4, 21.5 + .5 * sq, z * 20.0); el, h = reach(sh, A[0], A[1], A[2], UA, FA)
        if lp: h2 = sh + V(-6, 13, z * 15); e2, h2 = ik(sh, h2, UA, FA, V(.2, 1, z * .6)); el, h = el * (1 - lp) + e2 * lp, h * (1 - lp) + h2 * lp; el = sh + norm(el - sh) * UA; h = el + norm(h - el) * FA
        u = norm(h - el); ax = norm(np.cross(norm(el - sh), u) + V(0, 0, 1e-3)); ax = ax if ax[2] > 0 else -ax; flex = np.cross(ax, u); s.group(2.6); s.ell(m('coat'), sh, (9.4, 9.2, 8.8)); mid = sh + (el - sh) * .5; s.cone(m('coat'), sh, el, 8.4, 7.4); s.ell(m('coat'), mid + flex * 1.4, (8.2, 8.6, 7.8)); cu_ = el + u * 5.0; s.cone(m('coat'), el, cu_, 7.4, 8.2); g1 = s.g; folds(s, g1, m, sh, el, 8, 3, .8 * z, (.45, 1.05), 1.2, .24); folds(s, g1, m, el, cu_, 8, 1.5, 2., (0, 1.), 1.0, .24); s.group(.5); rags(s, m('coat'), ringpts(cu_ - u * .4, u, 7.7, 9), u * 6.0, 3 + z, .9, vel * .25)
        s.group(2.0); s.cone(M, el, h - u * 1.0, 6.0, 4.6); s.ell(M, el + (h - el) * .40 - flex * .7, (6.6, 6.6, 6.4)); s.ell(M, el + (h - el) * .55 + flex * 1.0, (5.4, 7.0, 5.4), frame_from(ax, u)); ag = s.g; s.tex.append(((ag,), lambda P, N, el=el, u=u, ax=ax: np.where((np.abs(np.mod((P - el) @ u + .8 * np.sin((P - el) @ ax), 30) - 14.4) < .4) & (np.sin((P - el) @ ax * 1.0) > -2), -1, 0))); stitch(s, m, h - u * .2, u, 4.9, 9, 2.7, .72)
        d = turn(u, ax, wr); inn = V(0, 0, -z); pal = norm(inn * (1 - abs(ro)) + turn(flex, ax, wr) * ro + turn(flex, ax, wr) * .15)
        if lp: pal = V(.4, .8, -.2 * z)
        if off: s.group(); s.ell(m('gore'), h + u * .6, (4.3, 4.3, 4.3)); s.group(); s.cone(m('bone'), h, h + u * 4.6, 1.7, 1.8); s.ell(m('bone'), h + u * 5.2, (2.5, 2.0, 2.5)); s.group(); [s.chain(m('thread'), [h + V(0, q, q), h + u * 3 + V(1, -2 + q, q * 2), h + u * 4 + V(0, -8 + q, q * 2.4) + vel * .4], [.55] * 3) for q in (-2, 2)]
        else: c_ = hand(s, m('hand1' if z > 0 else 'hand2'), h + u * .6, d, pal, max(0, min(1, gr)), 1.28, .34, z, 1.0, m('nail'))
        if z > 0: s.segs.append((h, h + norm(d) * 17))
        if z > 0 and hold: k = p['ho']; o = c_ + norm(d) * 8 + pal * 3; q = norm(d * .9 + V(.35, .5, -.3)); hand(s, m('hand2'), o, q, V(.7, -.5, -.4), .3 + .1 * math.sin(i * 2), 1.24, .5, -1, 1., m('nail')); s.group(); s.ell(m('gore'), o - q * 2, (4.2, 4.2, 4.2)); s.group(); s.cone(m('bone'), o - q * 2, o - q * 7, 1.8, 2.1)
    s.pel = H; return s, m.l, (600, 440, 300, 340), 4
_f = lambda d, x, y: ('death', 0, 12, d, (0, 0, 0), (x, y, 0))
FFALL = [_f(0, 0, 0), _f(8, 0, 0), _f(17, -1, 3), _f(32, -2, 8), _f(55, -3, 15), _f(86, 0, 23), _f(81, 0, 29), _f(80, 0, 31), _f(85, 0, 26), _f(88, 0, 23.5), _f(89, 0, 23), _f(90, 0, 22.5)]

# ================================================================ the hand on its own
def frankhand(anim, i, n):
    """runs on its fingertips like a crab, a bit of bone sticking out behind"""
    s = _S(2.05, 32, 12); m = Mats(FCOL); a = T_ * i / n; sn = math.sin(a); s.segs = []; M = m('hand2'); walk = anim == 'walk'; ground = anim in ('walk', 'stand')
    y, pit, curl, spread, rol = 12.5 + .5 * sn, 5. + 1.5 * sn, 0., 1., 0.
    if walk: y = 13.4 + 1.1 * math.sin(2 * a); pit = 3 + 5 * math.sin(2 * a + 1); rol = 7 * sn
    if anim == 'jump': q = curve(K(y=12., pit=3., curl=.1, spread=1.), [(0, K()), (1, K(y=8.2, pit=-3, curl=.2, spread=1.3)), (2, K(y=20, pit=34, curl=-.3, spread=1.2)), (3, K(y=26, pit=16, curl=-.55, spread=1.6)), (4, K(y=24, pit=-14, curl=-.2, spread=1.6)), (5, K(y=22, pit=-34, curl=.35, spread=1.4))], i); y, pit, curl, spread = q['y'], q['pit'], q['curl'], q['spread']
    if anim == 'jump' and i < 1.5: ground = True
    if anim == 'hold': y = 16; pit = 62 + 4 * sn; curl = .82 + .12 * sn; spread = .7
    if anim == 'death': q = curve(K(y=13., pit=10., curl=.1), [(0, K()), (1, K(y=18, pit=36, curl=-.3)), (2.4, K(y=24, pit=100, curl=-.1)), (3.8, K(y=16, pit=158, curl=.2)), (5, K(y=9, pit=180, curl=.45)), (6, K(y=10.5, pit=176, curl=.6)), (7.5, K(y=8.4, pit=180, curl=.92)), (9, K(y=8.4, pit=180, curl=1.0))], i); y, pit, curl = q['y'], q['pit'], q['curl']
    if anim == 'drained': y = 19 + 1.5 * sn; pit = 28 + 5 * math.sin(2 * a); curl = .45 + .35 * math.sin(a * 1 + 1)
    R = rx(rol) @ rz(pit); c = V(0, y, 0); P = lambda x, y_, z: c + R @ V(x, y_, z); s.group(2.0); s.ell(M, P(-.5, 1.6, 0), (8.8, 4.6, 7.4), R); s.ell(M, P(5.6, 1.8, .4), (4.4, 3.9, 7.9), R); s.ell(M, P(-1.5, -.6, -5.0), (6.4, 3.6, 4.2), R); s.cone(M, P(-5, 2.4, 0), P(-11.5, 4.6, 0), 5.8, 5.0); bg = s.g
    s.tex.append(((bg,), lambda Q, N: (lambda q: np.where((q[:, 1] > 3.0) & (q[:, 0] > -5) & (np.abs(np.mod((q[:, 2] * (1 + .03 * (8 - q[:, 0])) + 40) / 3.9, 1) - .5) < .10), -1, 0))((Q - c) @ R)))      # tendons on the back
    w = P(-11.5, 4.6, 0); d = norm(w - P(-5, 2.4, 0)); stitch(s, m, w - d * .6, d, 5.3, 9, 1.9, .66); s.group(); s.ell(m('gore'), w + d * 1.6, (4.3, 4.3, 4.3)); s.group(.6); s.cone(m('bone'), w + d, w + d * 7.0, 1.8, 1.9); s.ell(m('bone'), w + d * 7.8 + V(0, 1.2, .8), (2.1, 2.1, 2.1)); s.ell(m('bone'), w + d * 7.8 - V(0, 1.0, .8), (2.1, 2.1, 2.1)); s.group(); lag = 3 * math.sin(a - 1) if ground else 0; [s.chain(m('thread'), [w + V(0, q, q * 1.4), w + d * 4 + V(0, -1, q * 2), w + d * 6 + V(-2, -7 + lag, q * 2.6)], [.6] * 3) for q in (-2, 2)]
    for q in range(4):
        z = (q - 1.5) * 4.2; k = P(8.6 - abs(q - 1.4) * .9, .9, z); s.group(.5); s.ell(M, k + R @ V(0, .8, 0), (3.1, 3.0, 2.7)); lw = (2.5, 2.6, 2.5, 2.2)[q]
        if ground:
            A = gait(i / n + (0, .5, .22, .72)[q], 6.0, 7.0) if walk else (0, 2.6 * max(0, math.sin(a - q * .9)) ** 3, 0); f = V(k[0] * .3 + 17.5 + A[0] - abs(q - 1.4) * 1.4, 1.5 + A[1], z * 1.9 + (rol * -.05)); e, f = ik(k, f, 9.6, 12.4, V(.25, 1, z * .03)); j = e + (f - e) * .52 + norm(np.cross(np.cross(f - e, V(1, .3, 0)), f - e) + 1e-6) * 1.2
        else:
            t1 = -.30 + curl * 1.3; v = lambda t: R @ norm(V(math.cos(t), -math.sin(t), (q - 1.5) * .24 * spread)); e = k + v(t1) * 9.0; t2 = t1 + .45 + 1.1 * max(0, curl); j = e + v(t2) * 6.4; f = j + v(t2 + .3 + .8 * max(0, curl)) * 5.6
        s.cone(M, k, e, lw * 1.04, lw * .98); s.ell(M, e, (lw * 1.08,) * 3); s.cone(M, e, j, lw * .96, lw * .84); s.cone(M, j, f, lw * .86, lw * .60); g = norm(f - j); nn = norm(np.cross(np.cross(g, R @ UP), g) + 1e-6); s.group(); s.ell(m('nail'), f - g * .4 + nn * 1.1, (1.8, .9, 1.3), frame_from(g, nn))
    k = P(-1, 0, -7.2); s.group(.6)
    if ground: A = gait(i / n + .36, 5, 5) if walk else (0, 0, 0); f = V(k[0] + 9 + A[0], 1.6 + A[1], k[2] - 9.4)
    else: f = k + R @ V(8 - 3 * curl, -3 - 5 * max(0, curl), -8 * spread + 6 * max(0, curl))
    e, f = ik(k, f, 7.8, 7.8, V(0, 1, -.4)); s.cone(M, k, e, 3.3, 2.7); s.ell(M, e, (2.8,) * 3); s.cone(M, e, f, 2.6, 1.7); g = norm(f - e); s.group(); s.ell(m('nail'), f + V(-.4, .8, -.8), (1.8, 1.0, 1.4), frame_from(g, UP))
    s.pel = c; return s, m.l, (280, 200, 140, 160), 4
