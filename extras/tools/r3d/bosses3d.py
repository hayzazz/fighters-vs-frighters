"""The remade bosses as 3D models, posed and rendered by Blender. bosspix.py starts this file and turns the renders into pixel art.
    blender -b --factory-startup -P extras/tools/r3d/bosses3d.py -- <folder for the renders> <pixels per pixel> zombie_boss:stand zombie_boss:show ...
Every boss has an entry in BOSS: the length of his bones, his poses (see Rig in alienkit.py) and the function that builds him in one."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bosskit import *
import bmesh
from alienrows import COL as aliens_col
from bossrows import CAN, COL, HEAD, ROWS
from fighterrows import FCAN, FCOL, FHEAD, FBODY, FROWS, FTRAIL, FTINT, FTURN, BASE, WHO, ROW
CAN, COL, HEAD = {**CAN, **FCAN}, {**COL, **FCOL}, {**HEAD, **FHEAD}
BOSS = {}
def boss(name, rig, stand, show):
    def f(fn): BOSS[name] = (rig, dict(stand=stand, show=dict(stand, **show)), fn); return fn
    return f
sc = lambda k: Matrix.Scale(k, 4)
def broad(r, name):
    """the Fighters: chest and hips as deep and as broad as on the older sprites, with everything that is worn on them"""
    if name in FBODY: x, z = FBODY[name]; M = Matrix.Diagonal((x, 1, z, 1)); r.C, r.T, r.pel = r.C @ M, r.T @ M, r.pel @ M

# ------------------------------------------------------------------------------------------------ the Grave Giant
def coffin(op=0):
    box_ = [(-13, -58), (13, -58), (23, 24), (13, 50), (-13, 50), (-23, 24)]; plate('wood2', box_, 9 if not op else 3); LID = TR(23, 0, 9.4) @ RY(-118 * op) @ TR(-23, 0, -9.4)
    if op:      # open: dark inside, and somebody is still in there
        [tube('wood2', [(*box_[q], 4), (*box_[(q + 1) % 6], 4)], 2.6) for q in range(6)]; plate('black', [(x * .9, y * .94) for x, y in box_], .6, z=4.4); ball('bone', (0, 32, 7), (6, 7, 4)); [ball('black', (2.4 * z, 32, 10.6), 1.6) for z in (-1, 1)]; tube('bone', [(0, 24, 7), (0, -14, 7)], 1.6); [tube('bone', [(-9 + q, 18 - 7 * q, 6), (0, 20 - 7 * q, 9), (9 - q, 18 - 7 * q, 6)], 1.4) for q in range(4)]; [tube('bone', [(0, -14, 7), (5 * z, -30, 7), (4 * z, -50, 7)], 1.6) for z in (-1, 1)]
    with at(LID): lid()
def lid():
    box_ = [(-13, -58), (13, -58), (23, 24), (13, 50), (-13, 50), (-23, 24)]; plate('wood', [(x * .93, y * .96) for x, y in box_], 2.4, z=9.4)
    [plate('wood2', [(x - .5, -50), (x + .5, -50), (x + .5, 46), (x - .5, 46)], .5, z=11.6) for x in (-8, 0, 8)]
    box('iron', (0, 20, 11.5), (2.6, 17, 1.2)); box('iron', (0, 26, 11.6), (11, 2.6, 1.2)); [torus('iron', (0, y, 0), 1, .1) for y in ()]
    for y, w in ((-38, 17), (4, 21.5)): box('iron', (0, y, 0), (w, 2.4, 10.6), bev=.6); [ball('steel', (x * w * .8, y, 11), 1.5) for x in (-1, 1)]
    [ball('moss', (x, y, 8.6), s) for x, y, s in ((-15, 40, (6, 3.4, 3)), (-18, 31, (4, 5, 3)), (13, -52, (6, 3, 3)))]
@boss('zombie_boss', dict(leg=(26, 26), hip=12, torso=48, chest=.5, sw=25, arm=(31, 31), neck=3, ank=5),
      dict(open=26, lean=12, bend=20, nod=-6, turn=24, py=-5, fn=(-9, 0, 0, 5), ff=(15, 0, 0, 4), hn=(14, -46, 7), hf=(24, -38, 6), grip=.4, jaw=.5, coffin=0),
      dict(open=10, lean=10, bend=14, nod=-10, turn=20, px=-2, py=-7, fn=(25, 0, 0, 4), ff=(-19, 0, 0, 3), hn=(44, -22, 4), hf=(50, -20, -2), grip=.85, jaw=1, coffin=1))
def zombie_boss(r, p, a):
    if p.get('cof'):
        hx, hy, rz, ry, op, hz = (*p['cof'], 0)[:6]; club = p.get('club'); M = TR(hx, hy, hz) @ RZ(rz) @ RY(ry) @ TR(0, 50 if club else 24, 0); N = M.to_3x3(); r.press = {}
        # he presses it between his palms: the near hand lies flat on the lid, the far one on the bottom. club = held by the narrow end
        for sd, q in ((1, V(0, -60, 18) if club else V(-19, -20, 18.5)), (-1, V(0, -58, -15) if club else V(-6, -24, -15))):
            if sd < 0 or not p.get('one'): s = r.arm[sd][0]; el, w = K.ik(s, M @ q, 31, 31, V(-.3, -.9, .7 * sd) if club else V(-.5, -.5, .9 * sd)); r.arm[sd] = (s, el, w); r.press[sd] = ((N @ V(*((0, 1, 0) if club else (1, .12, 0)))).normalized(), N @ V(0, 0, sd))
        with at(M): coffin(op)
        r.tip['cof'] = (M @ V(0, 50, 0), M @ V(0, 0, 0))
    elif p['coffin'] < 0: pass      # it falls off him on its own (oldcoffin)
    elif p['coffin']:
        with at(r.C @ TR(64, -6, 2) @ RZ(34) @ RY(40)): coffin()
    else:
        with at(r.C @ TR(-34, 14, 4) @ RZ(20) @ RY(46)): coffin()
    for sd in (-1, 1):
        leg('ztrous', r, sd, (11, 10, 8, 7.6, 5.6)); shoe('leather', r, sd, 17, 7.4, 6.4, 'leather2', 17, 'leather2')
        h, k, an, _ = r.leg[sd]
        if sd > 0: ball('zskin', k + V(4, 1, 3), (5, 5, 5)); ball('bone', k + V(7.6, 1.4, 4.4), (2.4, 3, 2.6))
    b = bulk('zshirt', r, 25, 15, 24, 4, .8); paint(b, 'zskin', lambda x, y, z: (np.abs(z + 2) < 6 + 2.5 * np.sin(y * .8)) & (x > 2) & (y > -12), r.C); paint(b, 'zskin2', lambda x, y, z: (np.abs(z + 2) < 5) & (np.abs(np.mod(y, 5.4) - 2.7) < .8) & (x > 3) & (y < 6) & (y > -12), r.C); paint(b, 'blood', lambda x, y, z: (np.hypot((y + 14) / 5, (z - 6) / 6) + .12 * np.sin(y * 2 + z) < 1) & (x > 2), r.C)
    with at(r.C): [tube('bone', [(8, y, 11), (14, y - 1, 9), (16, y - 2.4, 5)], 1.5) for y in (-9, -13.5, -18)]
    with at(r.pel): torus('leather2', (1, 7, 0), 1, .1); cloth('leather2', [(1, 9, 0, 17, 21), (1, 3, 0, 17, 21)], folds=1, amp=0); box('gold2', (18, 6, 2), (1.6, 4.4, 5), bev=.8)
    with at(r.T): cloth('zcoat', [(-2, 48, 0, 9, 15), (-2, 41, 0, 17, 27), (-1, 28, 0, 19, 27), (-1, 10, 0, 18, 24), (-3, -10, 0, 20, 25), (-6, -28, 0, 25, 28)], 62, 298, 6, .07, 13, 3, 1.6, 'zcoat2')
    with at(r.C):
        for z in (-1, 1): plate('zcoat2', [(0, 16), (7, 12), (6, -6), (0, -14)], 1.2).matrix_world = STACK[-1] @ TR(13.5, 0, 15 * z) @ RY(-60 * z if z < 0 else -50) if not K.DRY[0] else None
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; arm('zskin', r, sd, (11, 10.5, 8, 9.4, 6)); flesh('zcoat', lambda: tube('zcoat', [s, s.lerp(e, .45), e, e.lerp(w, .3)], [13, 12.6, 10.4, 10.2]), smooth=3)
        d = (w - e).normalized(); F = frame(d, V(0, 1, 0), e.lerp(w, .3))
        with at(F): [spike('zcoat', (-1, 9 * cos(q), 9 * sin(q)), (1, .12 * cos(q), .12 * sin(q)), 9 + 3 * sin(q * 5), 3.4) for q in range(0, 360, 45)]
        F_ = paw(r, sd, 'zskin', 15, 4.8, 3.0, 7.2, .03 if sd in getattr(r, 'press', {}) else p['grip'], 'bone2', 3.4)
        if sd > 0 and p.get('bone'):
            with at(F_ @ TR(13, -5, 0) @ RX(90)): tube('bone', [(0, -17, 0), (0, 17, 0)], 2.7); [ball('bone', (x, y, 0), 3.7) for x in (-2.7, 2.7) for y in (-19, 19)]; r.mark['bone'] = F_ @ V(13, -5, 0)
        torus('iron', w - d * 3, 1, .1); M = frame(d, V(0, 1, 0), w - d * 4)
        with at(M @ RY(90)): torus('iron', (0, 0, 0), 6.8, 1.9)
        if not p['coffin']: chain('steel', [w - d * 4 + V(0, -6, 4 * sd), w + V(-3, -16, 5 * sd), w + V(1, -25, 6 * sd)], 2.3, .8)
    if not p['coffin']:
        with at(r.C): chain('steel', [(-14, 24, 16), (4, 22, 17), (17, 8, 7), (18, -6, -8), (6, -14, -22), (-14, -16, -20)], 3, 1.05)
    with at(r.C @ TR(-2, 17, 27)):      # a piece of his own headstone as a shoulder plate
        with at(RY(24) @ RX(-14) @ RZ(8)): plate('stone', [(-12, -10), (12, -12), (13, 6), (9, 13), (2, 11), (-4, 16), (-12, 11)], 3.4, z=3); [plate('stone2', q, .6, z=6.4) for q in ([(-1.4, -6), (1.4, -6), (1.4, 8), (-1.4, 8)], [(-6, 2), (6, 2), (6, 4.6), (-6, 4.6)])]; ball('moss', (-9, 9, 5), (5, 3.6, 2.4)); ball('moss', (9, -9, 5), (4, 3, 2.4))
    with at(r.C): chain('iron', [(8, 17, 20), (2, 6, 26), (-8, 2, 26)], 2.2, .8)
    flesh('zskin', lambda: tube('zskin', [r.N @ V(-2, -6, 0), r.H @ V(1, 4, 0)], [9.5, 8.4]))
    with at(r.H @ TR(5, 11, 0) @ sc(1.16)):
        h = head('zskin', 'zskin2', p['jaw'], (11.4, 9.5, 10.8), (9, 10, 9.4), (8.4, 5.4, 8), 2.8, 2.9, 1.9, 0, 1, 1.1)
        paint(h, 'bone', lambda x, y, z: (y > 11 + 1.2 * np.sin(z * .9) + .8 * np.sin(x)) & (x < 9.5)); paint(h, 'zskin2', lambda x, y, z: (np.abs(z - 7 + .4 * y) < .55) & (y < 4) & (y > -9) & (x > 2))
        rnd = random.Random(4); flesh('brain', lambda: ball('brain', (-2, 12.6, 0), (9, 6.4, 8.6)), vox=.7, smooth=1)
        for z in (-1, 1): [tube('brain', [(x - 2, 17.4 - .045 * (x + 1) ** 2 - .05 * (z * q) ** 2, z * q) for x, q in ((-6, 2 + k * 2.4), (-3, 3.2 + k * 2.3), (0, 1.6 + k * 2.6), (3, 3 + k * 2.2), (6, 1.8 + k * 2))], 1.35) for k in range(3)]
        tube('ooze*', [(4, 15, 6), (6, 11, 8.6), (6.6, 5, 9.6), (6, 1, 10)], [1.3, 1.6, 1.2, 1.7])
        eyes('red*', 10.2, 1.9, 4.5, (1.9, 2.2, 3.0), 12, 'white*'); teeth(11.6, -7.6 - p['jaw'], 5.4, 1.4 + 2.6 * p['jaw'], 6, 2.6, 1.3)
        [box('steel', (7.2, 7.4 - q * 2.1, 8.1 + .25 * q), (1.7, .45, .5), rz=12) for q in range(-1, 2)]

# ------------------------------------------------------------------------------------------------ the Cursed Pharaoh
@boss('pharaoh_boss', dict(leg=(31, 31), hip=8, torso=44, chest=.5, sw=18, arm=(26, 27), neck=7, ank=5),
      dict(open=34, lean=3, bend=5, nod=-2, turn=22, py=-2, fn=(-7, 0, 0, 2), ff=(11, 0, 0, 2), hn=(22, -13, 15), hf=(30, -12, 6), grip=.25, jaw=.25, staff=(.08, 1, 0)),
      dict(open=22, lean=-3, bend=-2, nod=-4, turn=14, fn=(15, 0, 0, 1), ff=(-12, 0, 0, 1), hn=(8, -2, 34), hf=(18, 30, 10), en=(-.6, -.9, .3), grip=.08, jaw=1, staff=(.55, .9, 0)))
def pharaoh_boss(r, p, a):
    def jackal():
        flesh('jackal', lambda: (ball('jackal', (0, 0, 0), (6.4, 5.6, 5)), tube('jackal', [(2, -.5, 0), (8, -2, 0), (13, -3, 0)], [4.4, 3, 1.8]), [tube('jackal', [(-2, 3, 2.6 * z), (-4, 10, 3.4 * z), (-4, 16, 3.6 * z)], [2.6, 2, .5]) for z in (-1, 1)]), vox=.6, smooth=2); torus('gold', (-4, -3, 0), 5.4, 1.4, ry=90); [ball('curse*', (4.6, 1, 3.3 * z), (1.3, .9, .9)) for z in (-1, 1)]
    with at(r.C): cloth('lapis', [(-4, 19, 0, 10, 20), (-9, 6, 0, 13, 23), (-15, -22, 0, 15, 25), (-20, -50, 0, 18, 29), (-26, -80, 0, 20, 33)], 112, 248, 15, .10, 9, 7, 1.3, 'lapis2')
    for sd in (-1, 1):
        l = leg('wrap', r, sd, (8.4, 7.2, 5.6, 6, 4.2)); h, k, an, _ = r.leg[sd]; paint(l, 'wrap2', lambda x, y, z: np.abs(np.mod(x + .35 * y * sd, 5.2) - 2.6) < .55, limb(k, an)); flesh('gold', lambda: tube('gold', [k.lerp(an, .12), k.lerp(an, .45) + V(-.6, 0, 0), k.lerp(an, .95)], [6.6, 7.4, 5.8]), smooth=2); ridge('lapis', [(-3, 9), (3, 9), (2, -9), (-2, -9)], 1.6, 3).matrix_world = STACK[-1] @ limb(k.lerp(an, .5), an) @ TR(0, 7, 0) @ RZ(90) @ RY(90) if not K.DRY[0] else None; ball('gold', k + V(4, 0, 0), (3.6, 5, 4.6)); shoe('gold2', r, sd, 16, 5, 4.4)
    b = bulk('mummy', r, 18, 11, 22, 0, .62); paint(b, 'mummy2', lambda x, y, z: (np.abs(np.mod(y + .4 * np.abs(z), 5) - 2.5) < .9) & (y < 3) & (x > -2), r.C); paint(b, 'wrap', lambda x, y, z: (np.mod(y + .55 * z, 17) < 6.5) & (y < 4), r.C)
    with at(r.pel):
        cloth('wrap', [(0, 7, 0, 10.5, 12.5), (1, -4, 0, 13.5, 16), (2, -20, 0, 15.5, 18), (2, -37, 0, 17, 20)], folds=17, amp=.07, th=1.4, rag=3); cloth('gold', [(0, 9, 0, 11.4, 13.4), (0, 3, 0, 12.4, 14.6)], folds=1, amp=0, th=2); ball('curse*', (12.6, 6, 0), (1.6, 2.6, 2.6)); torus('gold2', (12.6, 6, 0), 3.4, 1.1, ry=90)
        for c, x0, w in (('gold', 0, 6.6), ('lapis', 1.2, 4.6)): cloth(c, [(1.4 + x0, 4, 0, 12, 12), (4 + x0, -12, 0, 14.4, 15), (5.5 + x0, -30, 0, 15.6, 17), (6 + x0, -42 + 1.5 * x0, 0, 16, 17.4)], -w * 4, w * 4, 1, 0, th=1.3)
        [box('gold', (18.6 + .11 * -y, y, 0), (.9, 1.1, 5.4), bev=.3) for y in (-12, -19, -26, -33)]
        for z in (-1, 1): tube('wrap2', [(-6, 2, 13 * z), (-14, -16, 18 * z), (-16, -30, 17 * z), (-24, -42, 20 * z)], [1.8, 1.7, 1.5, .8])
    with at(r.C):      # the broad collar, with the shoulders of Anubis
        for c, y0, y1, a_, b_, e in (('gold', 21, 9, 7, 20, 0), ('lapis', 21.4, 13, 6.6, 16.4, 0), ('gold', 21.8, 16.4, 6, 12.4, 0)): cloth(c, [(-.5, y0, 0, a_, a_ + 1), (0, (y0 + y1) / 2 + 1.6, 0, (a_ + b_) / 2 * .84 + 1, (a_ + b_) / 2 + 2.5), (.5, y1, 0, b_ * .68 + 1.5, b_ + 2)], folds=1, amp=0, th=1.6)
        flesh('gold', lambda: ball('gold', (11, 3, 0), (3, 5, 5)), vox=.6); ball('curse*', (13.6, 3, 0), (1.6, 2.8, 2.8)); [ridge('gold', [(0, 3), (11, 6), (17, 11), (14, 2), (8, -2), (0, -3)], 1.4, 2.4).matrix_world for _ in ()]
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; m = arm('mummy', r, sd, (6, 5.2, 4.2, 4.6, 3.2)); paint(m, 'wrap', lambda x, y, z: np.mod(x + .5 * y, 9) < 4.6, limb(s, e)); d = (w - e).normalized(); tube('gold', [e.lerp(w, .42), e.lerp(w, .9)], [5.6, 4.8], n=24); tube('lapis', [e.lerp(w, .6), e.lerp(w, .72)], 5.9, n=24); tube('gold', [s.lerp(e, .58), s.lerp(e, .72)], 6, n=24)
        with at(r.C @ TR(-1, 17, 19 * sd)): flesh('gold', lambda: ball('gold', (0, 0, 1.5 * sd), (10, 7, 8)), smooth=2); cloth('lapis', [(0, 2, 2 * sd, 9, 8), (0, -5, 3 * sd, 11.4, 10)], folds=1, amp=0, th=1.5); cloth('gold', [(0, -4, 3 * sd, 11.5, 10), (0, -8, 3.6 * sd, 12, 10.6)], folds=1, amp=0, th=1.5)
        with at(r.C @ TR(1, 25, 20 * sd) @ RZ(p['lean']) @ RY(-12 - 20 * sd) @ sc(.95)): jackal()
        if sd < 0:
            S = fist(r, sd, 'mummy', V(*p['staff']), 4.5, 'bone2', 'pharaoh ' + a)
            with at(S):
                [tube(c, [(-66 + 12 * q, 0, 0), (-54 + 12 * q, 0, 0)], 2.1, n=18) for q, c in enumerate(['gold', 'lapis'] * 5)]; tube('gold', [(54, 0, 0), (63, 0, 0), (74, 4, 0), (80, 13, 0), (76, 23, 0), (67, 24, 0), (62, 18, 0)], [2.6, 2.8, 3, 3, 2.8, 2.4, 1.4]); torus('gold', (54, 0, 0), 3, 1.4, ry=90); ball('curse*', (70, 14, 0), 4)
        else:
            F = paw(r, sd, 'mummy', 11, 2.7, 1.6, 4, p['grip'], 'bone2', 3.4)
            o_ = p.get('orb', 1 if a == 'stand' else 1.5); d_ = (r.arm[1][2] - r.arm[1][1]).normalized(); oc = F.translation + d_ * 13 + V(0, 7, 2); r.mark['orb'] = oc
            if o_ > .05:
                with at(TR(oc)): ball('curse*', (0, 0, 0), 4.4 * o_); ball('white*', (.6, .6, 1), 2.4 * o_); [worm('curse*', (0, 1, 0), (cos(q), sin(q), .4), 9 * o_, 1.5, 2, q / 360 + p.get('sway', 0), n=6, tip=.1) for q in (60, 95, 130, 210, 330)]
    flesh('mummy', lambda: tube('mummy', [r.N @ V(0, -4, 0), r.H @ V(0, 5, 0)], [5.4, 5]))
    with at(r.H @ TR(2, 10, 0) @ sc(1.02)):
        j = p['jaw']; h = head('mummy', 'mouthd', j, (11.4, 11, 10), (8.2, 9.6, 8), (5.8, 4, 5.6), 2.9, 2.2, .9, 0, 0, 1.2); paint(h, 'gold', lambda x, y, z: (z > -1.2 + 1.1 * np.sin(y * .9) + .6 * np.sin(y * 2.3)) & (x > -3)); paint(h, 'lapis2', lambda x, y, z: (np.hypot((y - 2) / 2.0, (z - 4.6) / 3.9) < 1) & (x > 4)); paint(h, 'lapis2', lambda x, y, z: (np.abs(y - 1 - .14 * (z - 7)) < .7) & (z > 7) & (x > 0)); paint(h, 'mummy2', lambda x, y, z: (np.abs(z - 4 - .5 * (y + 6) - 1.2 * np.sin(y)) < .4) & (y < -.5) & (x > 2))
        eyes('curse*', 9.9, 1.9, 4.4, (1.6, 1.8, 3.0), 10, 'white*'); teeth(10.8, -7 - j, 4.4, 1 + 2.4 * j, 7, 2.2, .9)
        n_ = flesh('lapis', lambda: (ball('lapis', (-4, 9, 0), (13.6, 12, 13.6)), ball('lapis', (-8, 1, 0), (9, 12, 12)), [tube('lapis', [(-4, 6, 12 * z), (-3, -6, 14 * z), (1, -20, 12 * z), (4, -28, 10 * z)], [5, 5.4, 4.6, 3.6]) for z in (-1, 1)]), vox=.9, smooth=3)
        if n_: cut(n_, lambda c: not (c.x > 3.4 and c.y < 9.4 and abs(c.z) < 8.8)); paint(n_, 'gold', lambda x, y, z: np.where(y > 6, np.mod(np.hypot(x - 8, (y - 9) * 1.1) + 1, 5.6) < 2.6, np.mod(y, 5.6) < 2.6))
        torus('gold', (-3, 9.6, 0), 13.6, 1.9, rx=90); tube('gold', [(5, -14, 0), (8, -18, 0), (9.4, -24, 0)], [2.2, 2.4, 3]); tube('lapis', [(7, -16.6, 0), (7.9, -18.4, 0)], 3)
        tube('gold', [(10, 10, 0), (14, 13, 0), (12.4, 17, 0), (15.6, 20, 0), (18.4, 19, 0)], [2.2, 2, 2, 2.6, 1]); ball('curse*', (17, 20.8, 1.5), .9)
        with at(TR(-3, 21, 0) @ RY(-20) @ sc(.8)):
            lathe('gold', [(7, -3), (8.4, 0), (6, 2.6)]); [tube('gold', [(0, 1, 5 * z), (0, 8, 13 * z), (0, 20, 14.5 * z), (0, 31, 9 * z)], [3.2, 3.2, 2.5, .5]) for z in (-1, 1)]; ball('sun*', (0, 15, 0), (4.4, 9.6, 9.6)); torus('gold', (0, 15, 0), 10, 1.3, ry=90); [spike('gold', (0, 15 + 10 * cos(q), 10 * sin(q)), (0, cos(q), sin(q)), 4.6, 1.5) for q in (-28, 0, 28)]

# ------------------------------------------------------------------------------------------------ the Alpha Wolf
def digileg(m, r, sd, R=(11, 9, 6.4, 4.4, 4), f=1.0, tuft=None):
    """the leg of an animal: knee forward, heel high up behind. -> heel, toes"""
    h, k, an, _ = r.leg[sd]; kn = h.lerp(an, .42) + V(12, 2, 1.5 * sd) * f; hk = h.lerp(an, .74) + V(-9, 1, 0) * f
    o = flesh(m, lambda: (tube(m, [h, h.lerp(kn, .5) + V(1, 0, 0), kn, kn.lerp(hk, .5), hk, hk.lerp(an, .6), an], [R[0], R[1], R[2], R[2] * .82, R[3], R[4] * .9, R[4]]), tuft(h, kn, hk, an) if tuft else None), smooth=3); return hk, an
@boss('werewolf_boss', dict(leg=(28, 28), hip=10, torso=48, chest=.48, sw=23, arm=(31, 32), neck=5, ank=4),
      dict(open=24, lean=17, bend=17, nod=-10, turn=26, py=-7, fn=(-8, 0, 0, 7), ff=(17, 0, 0, 5), hn=(13, -42, 13), hf=(34, -34, 10), grip=.28, jaw=.55),
      dict(open=8, lean=36, bend=18, nod=-8, turn=16, px=2, py=-14, fn=(27, 0, 0, 5), ff=(-24, 0, 0, 4), hn=(-8, 42, 18), hf=(56, -10, 4), en=(-.8, .3, .8), grip=.08, jaw=1))
def werewolf_boss(r, p, a):
    m = 'fur'; rnd = random.Random(7)
    def tail():
        b = r.pel @ V(-10, 2, 0); tube(m, [b, b + V(-14, 2, 2), b + V(-28, -6, 5), b + V(-40, -6, 8), b + V(-52, 4, 9)], [4, 6, 8.4, 7, 2]); [spike(m, b + V(-16 - 8 * q, -2 - 3 * (q % 3), 4 + q), (-.9, -.6 + .25 * (q % 3), .3), 13, 4) for q in range(4)]
    t = flesh('fur2', tail); paint(t, 'fur3', lambda x, y, z: x < (r.pel @ V(-10, 0, 0)).x - 42 + 2 * np.sin(y * 1.4))
    for sd in (-1, 1):
        hk, an = digileg('fur2', r, sd, (13, 11, 7, 4.8, 4.4), 1, lambda h, kn, hk, an: ([spike('fur2', h.lerp(kn, q) + V(-6, 0, 2 * sd), (-.8, -.9, .2 * sd), 12, 4) for q in (.2, .55, .9)], spike('fur2', hk, (-1, .5, 0), 9, 3.4)))
        foot('fur2', r, sd, 16, 5.4, 3, 'bone', 6, 4)
    def body():
        with at(r.pel): ball(m, (0, 1, 0), (11, 10, 14));
        with at(r.T): ball(m, (1, 13, 0), (11, 16, 13.6))
        with at(r.C):
            ball(m, (1, 5, 0), (16, 19, 21)); tube(m, [(-4, 17, -20), (-5, 23, 0), (-4, 17, 20)], [8.4, 11, 8.4]); [ball(m, (9, 8, 9 * z), (8, 8.4, 9)) for z in (-1, 1)]
            for q in range(30): y = 27 - 1.5 * q; z = (rnd.uniform(-1, 1)) * (13 if q < 14 else 9); spike(m, (-9 - 3 * sin(q * 6), y, z), (-1, .75 - .04 * q, z * .035), rnd.uniform(13, 19), 4.4, bow=(0, -4, 0))
            for q in range(14): an_ = q * 24 - 160; spike(m, (3 + 5 * cos(an_), 20, 13 * sin(an_)), (.5 * cos(an_) - .2, -.5 + .5 * (abs(an_) > 90), sin(an_)), 14, 4.4)
    b = flesh(m, body, vox=1.0, smooth=3); paint(b, 'fur3', lambda x, y, z: (np.abs(z) < 11 + 2.4 * np.sin(y * 1.1) - .22 * np.abs(y - 4)) & (x > 6) & (y > -26) & (y < 17), r.C); paint(b, 'fur2', lambda x, y, z: (x < -7 + 1.6 * np.sin(y * .9 + z * .7)) & (y > -30), r.C); paint(b, 'fur', lambda x, y, z: ((np.abs(z) < .8) & (y > -20) & (y < 6) | (np.abs(y + 1 + .2 * np.abs(z)) < .8) | (np.abs(y + 10 + .1 * np.abs(z)) < .7)) & (x > 7) & (np.abs(z) < 9), r.C)
    with at(r.pel):      # what is left of the old man's trousers, and his rope for a belt
        cloth('cloth', [(1, 8, 0, 13, 16), (1, 0, 0, 14.6, 17.6), (2, -17, 0, 17, 21)], folds=5, amp=.08, rag=15, seed=5, th=1.5); [cloth('rope', [(1, y, 0, 14, 17), (1, y - 2.6, 0, 14, 17)], folds=40, amp=.03, th=2.2) for y in (9.4,)]; tube('rope', [(14, 7, 5), (17, 0, 6), (17, -9, 7)], [1.6, 1.5, 1.9])
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; o = (e - s.lerp(w, .5)).normalized(); d = (w - e).normalized()
        A = flesh(m, lambda: (tube(m, [s, s.lerp(e, .45), e, e.lerp(w, .4), w], [11, 9.6, 7, 8.6, 5.2]), ball(m, s, (11, 11, 10)), [spike(m, e.lerp(w, q) + o * 3, o * .8 - d * (.9 - q * .4), 13 - 3 * q, 4) for q in (0, .25, .5, .75)], [spike(m, s + V(-3, 5, 3 * sd * q), V(-1, .5 - .5 * q, .7 * sd), 13, 4.6) for q in (0, 1, 2)]), smooth=3); paint(A, 'fur2', lambda x, y, z: x > (w - e).length * .62 + 1.4 * np.sin(z * 1.6), limb(e, w))
        paw(r, sd, 'fur2', 15, 4.2, 2.7, 6, p['grip'], 'bone', 10)
        if sd > 0:
            with at(frame(d, V(0, 1, 0), e.lerp(w, .82)) @ RY(90)): torus('iron', (0, 0, 0), 7, 2);
            chain('steel', [w - d * 6 + V(0, -6, 4), w - d * 8 + V(-1, -13, 6), w - d * 7 + V(-3, -21, 6)], 2.2, .75)
    with at(r.H @ TR(7, 9, 0) @ sc(1.34)):
        j = p['jaw']
        def hd():
            ball(m, (-2, 3, 0), (11, 10, 10.5)); tube(m, [(4, 1.4, 0), (12, 0, 0), (21, -1.4, 0)], [7.6, 5.4, 4]); [tube(m, [(13, 3.4, 1.4 * z), (9, 6.6, 4.4 * z), (3, 7.6, 7.4 * z)], [1.6, 2.5, 2]) for z in (-1, 1)]
            for z in (-1, 1): tube(m, [(-3, 9, 6 * z), (-6, 15, 8.4 * z), (-9, 21.5, 9.2 * z)], [4.6, 3.8, .7]); [spike(m, (-1 - 2.4 * q, -1 - 3.4 * q, 8 * z), (-.85, -.25 - .25 * q, .55 * z), 13 - q, 3.8) for q in range(4)]
            [spike(m, (-4 - 3 * q, 11 - 2 * q, 0), (-.8, .8, 0), 10, 3.6) for q in range(3)]
        h = flesh(m, hd, vox=.75, smooth=2); paint(h, 'fur3', lambda x, y, z: (x > 7) & (y < .6 + .12 * (x - 7)) | (np.hypot((y + 5) / 5, (np.abs(z) - 8) / 5) < 1) & (x < 4) & (x > -6)); paint(h, 'wear', lambda x, y, z: (y > 11) & (x > -7.4 - .28 * (y - 14)) & (np.abs(z) > 5.5) & (np.abs(np.abs(z) - 8.6) < 2.2)); paint(h, 'fur2', lambda x, y, z: (np.hypot((x - 9) / 3.6, (y - 3.4) / 2.2) < 1) & (np.abs(z) > 2.4))
        with at(TR(4, -4, 0) @ RZ(-8 - 24 * j)):
            jw = flesh(m, lambda: (tube(m, [(0, 0, 0), (8, -1.6, 0), (15, -.8, 0)], [5, 3.6, 2.6]), spike(m, (4, -3, 0), (-.2, -1, 0), 7, 3.6)), vox=.7, smooth=2); paint(jw, 'fur3', lambda x, y, z: y < 0); tube('mouthd', [(1, 1.8, 0), (8, 1.1, 0), (14.4, 1.2, 0)], [3.9, 2.7, 1.9]); tube('wear', [(3, 3, 0), (9, 3, 0), (14, 2.6, 0)], [1.8, 1.9, 1.2])
            for z in (-1, 1): [spike('tooth', (x, 1, zz * z), (.05, 1, .1 * z), L, 1.1, n=3) for x, zz, L in ((15.4, 1.5, 6), (12.6, 2.4, 2.8), (10, 2.8, 2.6), (7.4, 3.2, 3))]
        for z in (-1, 1): [spike('tooth', (x, -3.2, zz * z), (.05, -1, .06 * z), L, 1.2, n=3) for x, zz, L in ((21.6, 2.2, 7.4), (23.4, .9, 3), (18.4, 3.2, 3), (15.6, 3.7, 3.4), (12.8, 4.3, 3))]
        ball('wnose', (24.6, 1, 0), (2.6, 2.3, 2.9)); eyes('red*', 10.4, 4.2, 4.4, (2.6, 2.3, 3.7), 24, 'white*')

# ------------------------------------------------------------------------------------------------ the Count
@boss('vampire_boss', dict(leg=(33, 33), hip=6.5, torso=44, chest=.5, sw=16, arm=(27, 28), neck=8, ank=5),
      dict(open=30, lean=3, bend=7, nod=-3, turn=24, py=-2, fn=(-7, 0, 0, 2), ff=(11, 0, 0, 1), hn=(15, -20, 19), hf=(33, -17, 8), grip=.3, jaw=.15, wings=0),
      dict(open=16, lean=16, bend=12, nod=-6, turn=14, px=3, py=-7, fn=(23, 0, 0, 1), ff=(-20, 0, 0, 1), hn=(-8, 22, 34), hf=(46, 6, 10), en=(-.5, -.6, .9), grip=.05, jaw=1, wings=1))
def vampire_boss(r, p, a):
    W = p['wings']
    for sd in (-1, 1):
        with at(r.C @ RZ(p['lean']) @ TR(-9, 8, 6 * sd) @ RY((28 if sd > 0 else -112) + 10 * W) @ RZ(-8 * W)): wing('wingm', 'vcape', .86 + .16 * W, tips=((-66, 70), (-82, 30), (-72, -8), (-46, -30)), claw='bone')
    with at(r.C):      # the cape stands out behind him
        k = 8 + 5 * W; cloth('vcape', [(-3, 20, 0, 9, 17), (-7, 8, 0, 14, 22), (-12 - k * .3, -20, 0, 16, 25), (-17 - k * .7, -52, 0, 19, 29), (-22 - k, -88 + 10 * W, 0, 23, 35)], 98, 262, 13, .11, 12, 4, 1.4, 'vlining')
    for sd in (-1, 1): leg('black2', r, sd, (7.6, 6.8, 5, 5.4, 4)); shoe('black', r, sd, 17, 4.6, 4.4, 'black2', 20, 'gold2')
    bulk('vest', r, 15.5, 10, 22, 0, .68)
    with at(r.T): cloth('vcoat', [(-.5, 42, 0, 8, 13), (-.5, 36, 0, 12.4, 18), (0, 24, 0, 13, 17.4), (0, 8, 0, 10.6, 13.6), (-1, -6, 0, 13, 16), (-4, -28, 0, 17, 20), (-7, -50, 0, 20, 23)], 34, 326, 9, .06, 0, 2, 1.5, 'vcoat2')
    with at(r.T):
        for z in (-1, 1): tube('gold', [(7.6, 40, 7 * z), (11.4, 30, 9.6 * z), (10.6, 16, 9 * z), (9.6, 6, 7.8 * z), (12, -8, 9 * z), (11.4, -28, 11.6 * z), (10.4, -49, 13.6 * z)], 1.1); [ball('gold', (12.4 - .12 * abs(y - 24), y, 6.6 * z), 1.3) for y in (30, 23, 16, 9)]
        cloth('black', [(0, 5, 0, 11.6, 14), (0, 1, 0, 12, 14.6)], folds=1, amp=0, th=1.5); ridge('gold', [(-4, 0), (0, 4), (4, 0), (0, -4)], 2, 3).matrix_world = STACK[-1] @ TR(12.6, 3, 0) @ RY(90) if not K.DRY[0] else None
    with at(r.C):
        for q, (y, w_) in enumerate(((19, 5), (14, 5.8), (9, 4.8), (4, 3.4))): ball('white', (11.4 - .1 * q, y, 0), (2.6, 3.4, w_))
        ball('gold', (14, 18.4, 0), (1.6, 3.6, 3)); ball('gem*', (15.2, 18.4, 0), (1.2, 2.3, 1.9)); tube('gold', [(8, 21, 9), (13, 9, 7), (13.6, 3, 0), (13, 9, -7), (8, 21, -9)], .7); ridge('gold', [(0, 5), (3.6, 0), (0, -7), (-3.6, 0)], 1.6, 3).matrix_world = STACK[-1] @ TR(14, 0, 0) @ RY(90) if not K.DRY[0] else None
        # the collar: two high wings of stiff cloth, red inside
        cloth('vcape', [(-4, 41, 0, 19, 23), (-3, 34, 0, 14.5, 18), (-1.5, 24, 0, 9.4, 12), (-1, 18, 0, 11, 15)], 78, 282, 1, 0, -5, 1, 1.5, 'vlining')
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; d = (w - e).normalized(); flesh('vcoat', lambda: tube('vcoat', [s, s.lerp(e, .45), e, e.lerp(w, .5), e.lerp(w, .78)], [6.6, 5.8, 4.8, 5.6, 7.2]), smooth=3)
        with at(frame(d, V(0, 1, 0), e.lerp(w, .78)) @ RY(90)): torus('gold', (0, 0, 0), 6.6, 1.5)
        with at(frame(d, V(0, 1, 0), e.lerp(w, .84))): [spike('white', (0, 4.6 * cos(q), 4.6 * sin(q)), (1, .5 * cos(q), .5 * sin(q)), 5.5, 2.6, n=3) for q in range(0, 360, 45)]
        tube('pale', [e.lerp(w, .7), w], [3.6, 2.9]); paw(r, sd, 'pale', 14, 2.7, 1.5, 3.9, p['grip'], 'claw', 7)
        with at(r.C @ TR(-1, 18, 16.5 * sd)): flesh('gold', lambda: ball('gold', (0, 0, 1 * sd), (8, 5, 6.6)), vox=.7, smooth=2); [spike('gold2', (x, 2, 3.4 * sd), (x * .05, 1, .8 * sd), 7, 1.9) for x in (-4.6, 0, 4.6)]
    flesh('pale2', lambda: tube('pale2', [r.N @ V(0, -4, 0), r.H @ V(0, 5, 0)], [4.8, 4.6]))
    with at(r.H @ TR(2, 10, 0) @ sc(1.02)):
        j = p['jaw']; h = head('pale', 'pale2', j, (11, 11, 9.8), (8.4, 10.4, 7.8), (5.6, 4.8, 4.8), 3.0, 1.9, 1.5, 1, 0, 1.2, 3.1, 4.3, .75, lambda: [tube('pale', [(-1, 1, 8.6 * z), (-5, 5, 12 * z), (-10, 12, 14 * z)], [2.4, 2.2, .5]) for z in (-1, 1)]); eyes('red*', 9.9, 1.9, 4.3, (1.6, 1.7, 2.9), 20, 'white*', 'vhair')
        teeth(11, -6.8 - 1.2 * j, 3.8 + .6 * j, .5 + 3 * j, 7, 1.3 + 1.2 * j, .8, fang=2.6, bend=2.6, lower=j > .4)
        if j < .4: [spike('tooth', (11.4, -6.4, 1.7 * z), (.1, -1, 0), 4.2, 1.0) for z in (-1, 1)]
        with whole():
            flesh('vhair', lambda: (ball('vhair', (-4, 8.4, 0), (12, 11.6, 11)), tube('vhair', [(6, 15, 0), (9.4, 12, 0), (10, 8.6, 0)], [3, 2.6, .8])), vox=.8, smooth=2); [tube('vhair', [(-8 + 1.5 * q, 10, z * (9.6 - q * .5)), (-11, -2, z * 11.6), (-10 - q, -16, z * (11 + q)), (-7 - 2 * q, -28 - 3 * q, z * (12 + q))], [4, 3.8, 3, .7]) for z in (-1, 1) for q in range(3)]; [tube('vhair', [(-12, 10, z), (-16, -4, z * 1.2), (-17, -22, z * 1.4)], [4.4, 4, 1]) for z in (-5, 0, 5)]
        with at(TR(-2.6, 15, 0) @ RZ(6)):
            cloth('gold', [(0, 3, 0, 11.8, 11.2), (0, -1.6, 0, 11.6, 11)], folds=1, amp=0, th=2); [spike('gold', (11 * cos(q), 2, 10.4 * sin(q)), (.16 * cos(q), 1, .16 * sin(q)), 12 if q % 90 == 0 else 7.5, 2.5) for q in range(0, 360, 45)]; [ball('gem*', (12 * cos(q), .8, 11.4 * sin(q)), 1.7) for q in (0, 45, 90, -45)]

# ------------------------------------------------------------------------------------------------ all of them
def build(name, a):
    rig, poses, fn = BOSS[name]; p = dict(Rig.D, **poses[a]); r = Rig(poses[a], **rig); r.H = r.H @ sc(HEAD[name]); broad(r, name)
    with at(r.root): fn(r, p, a)
    return r
HPOSE = {}
def hero(name, a, i, n):
    """a Fighter in a picture of a move"""
    import heroes3d as H
    who = WHO(name, a, i); rig, poses, fn = BOSS[who]; row = ROW(a)
    if name not in HPOSE: HPOSE[name] = json.load(open(os.path.join(OUT, name + '.json')))
    if row == 'stand' and name not in ('jackson_ride', 'jracula_mad', 'jracula_wild'):      # the look the owner approved, and he breathes
        b = math.sin(2 * math.pi * i / n); c = math.sin(2 * math.pi * (i - .8) / n); s = poses['stand']; q = dict(s, py=s.get('py', 0) + .55 * b, bend=s.get('bend', 0) - 1.0 * b, hn=(s['hn'][0], s['hn'][1] + .5 * c, s['hn'][2]), hf=(s['hf'][0], s['hf'][1] + .7 * c, s['hf'][2]), back=s.get('back', 5) + .8 * c, bare=int('_free' in name), sword=int('_sw' in a), nk=int('_nk' in a)); r = Rig(q, **rig)
    else: J = HPOSE[name]['%s %d' % (a, max(0, round(i * 12)))]; r, q = H.joints(J, rig, row, dict(Rig.D, **poses['stand']), name); r.J = J
    r.H = r.H @ sc(HEAD[who]); broad(r, who); r.rig = rig; r.row, r.i, r.name = row, i, name
    if name == 'john_free' and a in ('melee', 'melee2', 'melee3', 'jmelee', 'dashatk', 'djatk', 'getup', 'block'): q['grip'] = 1
    with at(r.root): fn(r, dict(Rig.D, **{**poses['stand'], **q}), a)
    for sd, c in ((1, 'n'), (-1, 'f')):
        s, e, w = r.arm[sd]; d = (w - e).normalized(); l = 1.4 if who == 'jaggy_ww' else 1; r.tip['h' + c] = (w + d * 13 * l, w + d * 1); r.tip['c' + c] = (w + d * 17 * l, w - d * 1); k, an = r.leg[sd][1:3]; f = V(cos(r.leg[sd][3]), sin(r.leg[sd][3]), 0); r.tip['k' + c] = (an + f * 15, an.lerp(k, .8) if (BASE(name), a) in FTURN else an - f * 1)
        if BASE(name) != 'john': r.mark['c' + c] = w + d * 5
    if not K.DRY[0] and (name != 'jackson_ride' and row not in ('jump', 'jmelee', 'jrange', 'jup', 'flip', 'held', 'dead', 'djump', 'djatk', 'fall', 'melee5', 'melee6') and not (name.startswith('jane') and a == 'smelee' and 1 < i < 7) and not (BASE(name) == 'john' and a == 'combo') or row == 'fall' and i >= 3): floor_(-1.0)
    return r
def posed(name, a, i, n):
    if name in FROWS: return hero(name, a, i, n)
    from bossanim import ANIM
    rig, poses, fn = BOSS[name]; q = ANIM[name](a, i, n, dict(Rig.D, **poses['stand'])); r = Rig(q, **rig); r.H = r.H @ sc(HEAD.get(name, 1)); broad(r, name); r.rig = rig; r.row, r.i = a, i
    if q.get('spin'): r.root = r.root @ TR(q['px'], 0, 0) @ RY(q['spin']) @ TR(-q['px'], 0, 0)
    if q.get('sink'): r.root = TR(0, -q['sink'], 0) @ r.root
    with at(r.root): fn(r, dict(Rig.D, **{**poses['stand'], **q}), a)
    if q.get('sink') and not K.DRY[0]: buried()
    if not K.DRY[0] and not q.get('sink') and not q.get('air'): floor_()
    return r
def buried():
    """he is still partly in the ground: nothing below the floor is there"""
    J = STACK[-1].inverted(); bpy.context.view_layer.update()
    for o in list(bpy.context.scene.collection.objects):
        if o.type != 'MESH' or not o.data.vertices: continue
        M = J @ o.matrix_world; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=M.inverted() @ V(0, 0, 0), plane_no=(M.to_3x3().transposed() @ V(0, 1, 0)).normalized(), clear_inner=True); b.to_mesh(o.data); b.free()
def floor_(low=-1.5):
    """what would hang through the floor lies on it"""
    Vw = STACK[-1]; J = Vw.inverted(); bpy.context.view_layer.update()
    for o in list(bpy.context.scene.collection.objects):
        if o.type != 'MESH' or not o.data.vertices or o.get('keep'): continue
        if o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in ('blade', 'bsteel'): continue      # a blade stays as long as it is
        M = np.array(J @ o.matrix_world); c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', c); w = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; u = w[:, 1] < low
        if not u.any(): continue
        w[u, 1] = low + .04 * np.maximum(-30, w[u, 1] - low); b = np.linalg.inv(M); o.data.vertices.foreach_set('co', (w @ b[:3, :3].T + b[:3, 3]).ravel()); o.data.update()
# what leaves a streak of light: row -> first and last picture, the colours, which point (a name in r.tip, set by the model)
STEEL = ((110, 120, 150), (176, 188, 212), (246, 248, 255)); BONE = ((120, 104, 90), (196, 182, 156), (255, 246, 226)); BLOOD = ((92, 16, 30), (176, 40, 52), (255, 168, 150)); SEAC = ((20, 70, 64), (60, 150, 130), (190, 255, 226)); EMB = ((110, 40, 16), (226, 110, 30), (255, 216, 130)); GOLDC = ((120, 80, 20), (226, 170, 50), (255, 244, 180)); CLAW = ((130, 30, 44), (216, 70, 80), (255, 236, 226)); RED = ((96, 12, 26), (206, 30, 46), (255, 170, 160)); VOLT = ((30, 70, 170), (80, 160, 250), (226, 244, 255))
TRAIL = dict(zombie_boss=dict(swing=(3, 3, STEEL, 'cof')), werewolf_boss=dict(swing=(3, 4, BONE, 'n'), leap=(4, 4, BONE, 'n')), vampire_boss=dict(swing=(3, 4, BONE, 'n')), frank=dict(swing=(7, 8, STEEL, 'n'), swing_h=(7, 8, STEEL, 'f')), jack=dict(swing=(3, 4, EMB, 'n')), shinigami=dict(swing=(6, 7, BLOOD, 'wn'), flurry=[(6, 7, BLOOD, 'wn'), (2, 3, BLOOD, 'wf')], whirl=[(0, 11, BLOOD, 'wn'), (0, 11, BLOOD, 'wf')]), abyss_boss=dict(swing=(3, 4, SEAC, 'n')), dragon_boss=dict(swing=(5, 6, BONE, 'n')), p_scythe=dict(spin=(0, 7, BLOOD, 'x')), p_cleaver=dict(rot=(0, 7, BLOOD, 'x')), gargoyle=dict(swoop=(2, 4, BONE, 'n')), reaper=dict(swing=(6, 7, BLOOD, 'ss'), whirl=(0, 11, BLOOD, 'sc')), murderer=dict(swing=(6, 7, BLOOD, 'wn'), swing2=(6, 7, BLOOD, 'wf'), swing3=[(6, 7, BLOOD, 'wn'), (6, 7, BLOOD, 'wf')], whirl=[(0, 11, BLOOD, 'wn'), (0, 11, BLOOD, 'wf')]), lurker=dict(swing=(6, 7, SEAC, 'n')), baron=dict(swing=(6, 7, STEEL, 'ws'), swing_n=(6, 7, STEEL, 'ws'), gold=(6, 7, GOLDC, 'ws'), gold_n=(6, 7, GOLDC, 'ws')), doll=dict(swing=(6, 7, SEAC, 'n')), god=dict(swing=(3, 4, BLOOD, 'n'), swing2=(3, 4, BLOOD, 'f')))
THICK = dict(god=1.9, dragon_boss=1.5, frank=1.5, abyss_boss=1.4, lurker=1.4, werewolf_boss=1.2)      # how much thicker his striking arm is than a normal one (a near blur never lies on it)
NEAR = ('n', 'wn', 'ws', 'cof', 'sc', 'ss')      # points on the arm that is nearer to us, or held in both hands
def curve(P, per=3):
    """the same way without its corners, in finer steps; both ends stay"""
    P = np.array(P, float)
    for _ in range(2): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    k = len(P); G = lambda i: P[min(k - 1, max(0, i))]; out = [.5 * (2 * G(i) + (G(i + 1) - G(i - 1)) * t + (2 * G(i - 1) - 5 * G(i) + 4 * G(i + 1) - G(i + 2)) * t * t + (3 * G(i) - G(i - 1) - 3 * G(i + 1) + G(i + 2)) * t ** 3) for i in range(k - 1) for t in (j / per for j in range(per))]
    return [[round(float(c), 2) for c in q] for q in out + [P[-1]]]
def trails(name, a, i, n):
    """the way of a claw or a blade during this picture. side: 'near' = the arm nearer to us strikes, its blur lies in FRONT of head and body. 'far' = behind him. 'turn' = he spins: in front or behind, wherever the blade is (z > 0 = in front)"""
    T = TRAIL.get(name, {}).get(a); out = []
    if name in FROWS: T = FTRAIL.get(name, {}).get(a); G = globals(); T = [(q[0], q[1], G[q[3] if len(q) > 3 else FTINT.get(BASE(name), 'STEEL')], q[2] if len(q) > 2 else 'sw') for q in (T if isinstance(T, list) else [T])] if T else []; T += [(2, 3, G[FTINT.get(BASE(name), 'STEEL')], 'stab')] if (BASE(name), a) in (('jackson', 'dashatk'), ('jones', 'dashatk_sw')) else [(i, i, STEEL, 'stab')] if BASE(name) == 'jacques' and a != 'stand' and HPOSE[name]['%s %d' % (a, i * 12)]['x'].get('stab', 0) > .3 else []
    for first, last, col, who in (T if isinstance(T, list) else [T]) if T else []:
        if not first <= i <= last: continue
        if who in ('kn', 'kf') and name in FROWS and (BASE(name), a) not in FTURN:      # a kick: the boot comes up in a bow round the hip
            K.DRY[0] = True; r = posed(name, a, i, n); K.DRY[0] = False; M = STACK[-1] @ r.root; sd = 1 if who == 'kn' else -1; h, t = M @ r.leg[sd][0], M @ Vector(r.tip[who][0]); R_ = math.hypot(t.x - h.x, t.y - h.y) + 2; a1 = math.degrees(math.atan2(t.y - h.y, t.x - h.x)); fl = (M @ V(0, 0, 0)).y - 2
            a0 = a1 - (78 if i == first else 46); C = [(a0 + (a1 - a0) * t_ / 12) for t_ in range(13)]; C = [q for q in C if h.y + R_ * sin(q) > fl] or C[-3:]; C = [C[0] + (C[-1] - C[0]) * t_ / 12 for t_ in range(13)]
            out.append(dict(fine=1, a=[(h.x + R_ * cos(q), h.y + R_ * sin(q)) for q in C], b=[(h.x + (R_ - 16) * cos(q), h.y + (R_ - 16) * sin(q)) for q in C], c=col, z=[0] * 13, side='far', limb=[])); continue
        if who == 'stab':      # a thrust: a lens of light along the weapon
            K.DRY[0] = True; r = posed(name, a, i, n); K.DRY[0] = False; M = STACK[-1] @ r.root; p, q = (M @ Vector(c) for c in r.tip['sw']); d = V(p.x - q.x, p.y - q.y, 0); d = d.normalized() if d.length > 1 else V(1, 0, 0); s_ = V(-d.y, d.x, 0); e = V(p.x, p.y, 0) + d * (6 if i == first else 2); L = 66 if i == first else 46
            for k in (-1, 1): C = [e - d * L * (1 - t / 12) for t in range(13)]; out.append(dict(fine=1, a=[tuple(c)[:2] for c in C], b=[tuple(c + s_ * k * 7.5 * math.sin(math.pi * (t / 12) ** 1.6))[:2] for t, c in enumerate(C)], c=col, z=[0] * 13, side='far', limb=[]))
            continue
        A, B, Z = [], [], []; K.DRY[0] = True
        for k in range(13):
            r = posed(name, a, max(0, i - 1.0 + 1.0 * k / 12), n); M = STACK[-1] @ r.root; p, q = (Vector(c) for c in r.tip[who]); A.append(tuple(M @ p)[:2]); B.append(tuple(M @ q)[:2]); c = r.C.translation; Z.append(round((M @ p).z - (M @ V(c.x, p.y, c.z)).z, 1))
        K.DRY[0] = False; near = who in NEAR or name in FROWS and who[1] == 'n' or who == 'sw' and bool(r.J['two']); g = THICK.get(name, 1); L = [M @ Vector(c) for c in r.arm[1 if near else -1]] if r.arm else []; limb = [[*x, *y, 17 * g] for x, y in zip(L, L[1:])] + [[*(M @ q), *(M @ p), 30 if who == 'cof' else 14 * g]] + ([[*L[-1], *(M @ q), 14 * g]] if L else [])
        fine = {}
        if name in FROWS: A, B, Z = curve(A), curve(B), [q[0] for q in curve([(z,) for z in Z])]; fine = dict(fine=1)
        if who[0] == 'c' and name in FROWS:      # three claws, three thin lines
            S3 = [(1.0, .84), (.74, .60), (.50, .38)]; mix = lambda u: [[b_ + (a_ - b_) * u for a_, b_ in zip(x, y)] for x, y in zip(A, B)]
            for u, v in S3: out.append(dict(**fine, a=mix(u), b=mix(v), c=col, z=Z, side='near' if near else 'far', limb=limb))
            continue
        out.append(dict(**fine, a=A, b=B, c=col, z=Z, side='far' if name.startswith('p_') else 'turn' if (BASE(name), a) in FTURN or name not in FROWS and a in ('whirl', 'combo') else 'near' if near else 'far', limb=limb))
    return out
def heromarks(r, M, far=True):
    """what the step from render to pixels has to know: eyes, nose, mouth, hands, which part is the face, and where the far arm and leg are"""
    k = {k: ([round(c, 2) for c in tuple(M @ Vector(v))[:2]] if k != 'jaw' else list(v)) for k, v in r.mark.items()}; k['face'] = getattr(r, 'face', 0); J = getattr(r, 'J', None)
    k['wolf'] = int(getattr(r, 'wolf', 0)); k['far'] = [[*(M @ p), *(M @ q), R_] for p, q, R_ in ([(r.arm[-1][0], r.arm[-1][1], 8.5), (r.arm[-1][1], r.arm[-1][2] + (r.arm[-1][2] - r.arm[-1][1]) * .5, 8), (r.leg[-1][0], r.leg[-1][1], 8.5), (r.leg[-1][1], r.leg[-1][2], 8), (r.leg[-1][2], r.leg[-1][2] + V(10, -2, 0), 7.5)] if far and r.arm else [])]
    if J:
        u = (M.to_3x3() @ r.H.to_3x3() @ V(0, 1, 0)).normalized(); x = (M.to_3x3() @ r.H.to_3x3() @ V(1, 0, 0)).normalized(); k['eyes'] = [*k['en'], *k['ef']] if 'en' in k and 'ef' in k else []; k['front'] = round(x.z, 2); k['blaze'], k['hit'], k['mad'], k['soot'] = J['blaze'], J['hit'], .45 * J['angry'], int(J['x'].get('soot', 0) > .5)
        if J['shut'] or u.y < .86 or x.z < .30: [k.pop(q, None) for q in ('en', 'ef')]      # the face drawn by hand is for an upright head that looks our way; otherwise the one of the model stays
        if J['two'] or (BASE(r.name), r.row) in FTURN or r.name == 'jackson_ride': k['far'] = []
    return k
if __name__ == '__main__':
    sys.modules['bosses3d'] = sys.modules['__main__']
    import bosses3d_b, bosses3d_c, bosses3d_d, bosses3d_e, heroes3d
    OUT, SS, JOBS = sys.argv[sys.argv.index('--') + 1], int(sys.argv[sys.argv.index('--') + 2]), sys.argv[sys.argv.index('--') + 3:]; I.COL = {**aliens_col, **COL}
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    tmp = os.path.join(OUT, 'tmp_%d' % os.getpid()); os.makedirs(tmp, exist_ok=True); last = None
    for j in JOBS:
        name, a, *i = j.split(':'); i = int(i[0]) if i else None
        try:
            if last != name:
                for o in list(bpy.context.scene.collection.objects): bpy.data.objects.remove(o)
                setup(tmp, *CAN[name], SS); last = name
            clear(); STACK.append(STACK[-1] @ view())
            if i is None: r = build(name, a); M = STACK[-1] @ r.root; shoot(os.path.join(OUT, '%s_%s.npz' % (name, a)), tmp, dict(mark=np.array(json.dumps(heromarks(r, M, name in FCAN)))))
            else:
                n = dict((q[0], q[1]) for q in {**ROWS, **FROWS}[name])[a]; r = posed(name, a, i, n); M = STACK[-1] @ r.root; mk = {k: [round(c, 1) for c in tuple(M @ Vector(v))[:2]] for k, v in r.mark.items()} if name not in FROWS else heromarks(r, M); t = trails(name, a, i, n); f = os.path.join(OUT, '%s_%s_%d.npz' % (name, a, i)); x = dict(trail=np.array(json.dumps(t)), mark=np.array(json.dumps(mk)))
                if os.environ.get('TRAILS'): D = np.load(f, allow_pickle=False); np.savez_compressed(f, **{**{k: D[k] for k in D.files}, **x})      # only the blurs again, without a new render
                else: shoot(f, tmp, x)
            print('BOSS', j)
        except Exception as e: import traceback; print('FAILED', j, repr(e)); traceback.print_exc(limit=-4)
    import shutil; shutil.rmtree(tmp, ignore_errors=True)
