"""The minibosses of the Road, remade, see bosses3d.py: the Gargoyle, Death, the Masked Murderer, the Swamp Lurker."""
from bosses3d import *
from bosses3d_b import put
from bosses3d_c import cracks

# ------------------------------------------------------------------------------------------------ the Gargoyle
@boss('gargoyle', dict(leg=(27, 27), hip=12, torso=40, chest=.5, sw=20, arm=(27, 28), neck=3, ank=4),
      dict(open=20, lean=30, bend=20, nod=-16, turn=24, py=-25, fn=(-4, 0, 0, 9), ff=(18, 0, 0, 6), hn=(18, -36, 12), hf=(38, -22, 8), grip=.3, jaw=.4, up=0),
      dict(open=10, lean=28, bend=6, nod=-12, turn=20, px=0, py=20, ry=0, fn=(-22, 26, -40, 6), ff=(-4, 32, -30, 5), hn=(-14, 2, 46), hf=(46, 2, 12), grip=.05, jaw=1, up=1))
def gargoyle(r, p, a):
    m = 'gstone'; g = p['up']
    for sd in (-1, 1):
        with at(TR(r.C @ V(-11, 14, 8 * sd)) @ RY((30 if sd > 0 else -108) + 4 * g + p.get('wy', 0) * sd) @ RZ(-8 - 12 * g - p.get('wb', 0))): wing('gwing', 'gstone2', 1.05 + .22 * g, W=(-18, 50), tips=((-42, 88), (-74, 56), (-76, 14), (-50, -20)), r=3, claw='bone2')
    tl = [r.pel @ RZ(p['lean'] * .0) @ V(*q) for q in ((-6, 0, 0), (-22, -10, 6), (-38, -8, 14), (-52, 6, 16), (-58, 20, 14))]; flesh(m, lambda: tube(m, tl, [7, 5.4, 4, 3, 2.4]), smooth=3); d = (tl[-1] - tl[-2]).normalized()
    with at(frame(d, V(0, 1, 0), tl[-1])): ridge('gstone2', [(-3, 0), (4, 7), (16, 0), (4, -7)], 2.6, 4)
    for sd in (-1, 1): l = None; hk, an = digileg(m, r, sd, (13, 11, 8, 5, 5), .75); foot(m, r, sd, 15, 5.6, 3, 'bone2', 6, 4.4)
    b = bulk(m, r, 21, 14, 20, 0, .74); paint(b, 'gstone2', lambda x, y, z: noise(x, y, z, .3, 2) > .5); paint(b, 'moss', lambda x, y, z: (y + 2.4 * noise(x, y, z, .6, 1) > 15) & (x < 6) | (noise(x, y, z, .22, 5) > .62), r.C); paint(b, 'gcrack', lambda x, y, z: (np.abs(noise(x, y, z, .17, 8)) < .045) & (x > -4), r.C); paint(b, 'gstone2', lambda x, y, z: (np.abs(y + .2 * np.abs(z)) < .8) & (x > 6) | (np.abs(z) < .7) & (x > 6) & (y < 14), r.C)
    with at(r.C): [spike('gstone2', (-13 - .2 * q, 18 - 8 * q, 0), (-1, .7, 0), 11 - q, 3.4) for q in range(4)]
    with at(TR(r.N @ V(1, -2, 0)) @ RZ(-34)): torus('iron', (0, 0, 0), 11.4, 2.4, rx=90); [spike('iron', (11.4 * cos(q), 0, 11.4 * sin(q)), (cos(q), .1, sin(q)), 6, 1.9) for q in range(-90, 91, 36)]
    chain('iron', [r.N @ V(9, -7, 8), r.N @ V(13, -18, 10), r.N @ V(11 - 8 * g, -31, 12)], 2.8, .95)
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; l = arm(m, r, sd, (10.6, 9.4, 7, 8.2, 5.2)); paint(l, 'gstone2', lambda x, y, z: noise(x, y, z, .3, 4 + sd) > .5); paint(l, 'gcrack', lambda x, y, z: np.abs(noise(x, y, z, .2, 3 + sd)) < .05); flesh(m, lambda: ball(m, s + V(0, 1, 0), (11, 10, 10))); ball('moss', s + V(-1, 9, 1 * sd), (7, 3.4, 6)); o = (e - s.lerp(w, .5)).normalized(); spike('gstone2', e + o * 3, o, 10, 3.4); paw(r, sd, m, 14, 4.4, 2.6, 6, p['grip'], 'bone2', 7)
    if p.get('rk', 0) > .5: c = r.arm[1][2].lerp(r.arm[-1][2], .5) + V(2, 24, 0); rock('stone', c, 27, 5); rock('stone2', c + V(7, -6, 11), 15, 8); r.mark['rock'] = c
    flesh(m, lambda: tube(m, [r.N @ V(-2, -5, 0), r.H @ V(2, 4, 0)], [8.6, 7.6]))
    with at(r.H @ TR(6, 8, 0) @ sc(1.22)):
        j = p['jaw']
        def more():
            for z in (-1, 1): tube(m, [(0, 1, 8 * z), (-6, 4, 14 * z), (-14, 9, 19 * z)], [3.6, 2.8, .5]); ball(m, (8, -5, 4 * z), (4.4, 3.4, 3.4))
            ball(m, (11, -3, 0), (4.4, 4, 5))
        h = head(m, 'gstone2', j, (10, 9, 9.6), (8.6, 9, 8.8), (7.4, 4.6, 7), 3, 3, 1.4, -1, 0, .8, 3.1, 4.4, .75, more); paint(h, 'moss', lambda x, y, z: (y + 2 * noise(x, y, z, .6, 2) > 12.6)); paint(h, 'gcrack', lambda x, y, z: (np.abs(z - 2.6 - .4 * (y - 8) - np.sign(np.sin(y * 1.6))) < .45) & (y > 3) & (x > 2)); eyes('red*', 10.6, 2.2, 4.5, (1.7, 1.9, 3.0), 18, 'white*'); teeth(13.8, -8.4 - j, 5.6, 1.2 + 2.8 * j, 6, 2.4, 1.3); [spike('bone2', (13, -9 - 3 * j, 4.4 * z), (.1, 1, .15 * z), 7, 1.5) for z in (-1, 1)]
        tube('gstone2', [(0, 11, 6), (-5, 18, 11), (-3, 28, 15), (5, 33, 15)], [4, 3.6, 2.6, .5]); tube('gstone2', [(0, 11, -6), (-5, 18, -11), (-5, 23, -13)], [4, 3.6, 3.2]); rock('gstone2', (-5, 24, -13.4), 3.6, 3)      # one horn broke off when the church fell down

# ------------------------------------------------------------------------------------------------ Death
def scythe_():
    """along x, the near hand at 0"""
    P = [(-62, 2, 0), (-30, -2, 0), (0, 0, 0), (36, 3, 0), (74, 0, 0)]; tube('dwood_', P, [2.1, 2.3, 2.4, 2.4, 2.6]); [torus('bone2', (x, .6 if x > 0 else -.6, 0), 2.6, 1.0, ry=90) for x in (-50, -44, 20, 26, 32)]; ball('bone', (77, 1, 0), (6, 5.6, 5.4)); ball('bone', (82, -2, 0), (4, 3.4, 3.8)); [ball('socket', (82, 1.4, 2.6 * z), 1.5) for z in (-1, 1)]; cyl('iron', (64, .6), (71, .4), 3.6)
    ridge('blade', sm([(76, -2, 1), (84, -14), (80, -34), (64, -54), (38, -66, 1), (58, -44), (68, -26), (70, -8), (68, -2, 1)]), 2.2, 4.4); ridge('iron', [(70, 4), (80, 4), (79, 18), (75, 24)], 2, 3)
@boss('reaper', dict(leg=(31, 31), hip=7, torso=48, chest=.5, sw=17.5, arm=(28, 29), neck=6, ank=4),
      dict(open=30, lean=7, bend=13, nod=-4, turn=18, py=4, fn=(-6, 0, 0, 1), ff=(9, 0, 0, 1), hn=(20, -24, 11), hf=(34, -6, 9), grip=.3, jaw=.15, sw_=0),
      dict(open=8, lean=18, bend=12, nod=-10, turn=22, px=2, py=0, fn=(18, 0, 0, 1), ff=(-14, 0, 0, 1), hn=(-8, -10, 32), hf=(25, -16, -6), en=(-.7, -.5, 1), grip=.9, jaw=1, sw_=1))
def reaper(r, p, a):
    q_ = p['sw_']; hd_ = p.get('held', 2 if q_ > .5 else 1); two = hd_ > 1.5; none = hd_ < .5
    with at(r.pel):
        ribs_ = [(-1, 12, 0, 10, 14), (-2, -6, 0, 14, 18), (-5 - 5 * q_, -32, 0, 20, 24), (-11 - 12 * q_, -66, 0, 27, 30)]; cloth('kimono', [(0, 12, 0, 9, 13), (0, -8, 0, 12, 16), (0, -34, 0, 16, 20), (-4, -58, 0, 20, 24)], folds=9, amp=.1, rag=20, seed=3, th=1.3); cloth('rcloak', ribs_, 30, 330, 12, .11, 30, 7, 1.7, 'rlining'); tube('rope', [(-2, 10, 15), (9, 9, 12), (13, 8, 0), (9, 9, -12), (-2, 10, -15)], 1.9)
        with at(TR(13.6, -4, 9) @ RZ(5)):      # the time that is left
            chain('gold', [(0, 12, 0), (0, 6, 0)], 1.5, .5); [cyl('gold', (0, y), (0, y + 2), 4.6) for y in (4, -14)]; put(lathe('glassw', [(3.6, 4), (3.6, 1), (.9, -4), (3.6, -9), (3.6, -12)]), STACK[-1]); ball('red*', (0, -9.4, 0), (3.9, 2.6, 3.9)); [cyl('gold', (4.2 * cos(c), -13, 4.2 * sin(c)), (4.2 * cos(c), 5, 4.2 * sin(c)), .6) for c in (0, 90, 180, 270)]
    with at(r.C):
        flesh('socket', lambda: ball('socket', (-2, 4, 0), (8, 15, 12)), vox=1); tube('bone', [(8, 17, 0), (9.6, 6, 0), (8, -6, 0)], [1.9, 1.9, 1.1]); [tube('bone', [(-4, y + 2, 12.4 * z), (5, y + .6, 10.6 * z), (9.4, y - 2, 1.4 * z)], [1.6, 1.6, 1.2]) for y in (15, 9.6, 4.2, -1.2) for z in (-1, 1)]; ball('red*', (3, 5, 1), (3.6, 4.6, 4.4))      # empty ribs with a last ember in them
        tube('bone2', [(-3, -6, 0), (-2, -14, 0), (0, -24, 0)], [3.6, 3, 3]); cloth('rcloak', [(-2, 24, 0, 9, 11), (-2, 18, 0, 13, 18), (-3, 6, 0, 16.4, 21.6), (-5, -12, 0, 17, 22)], 42, 318, 9, .09, 9, 5, 1.7, 'rlining')
        cloth('rcloak2', [(-2, 27, 0, 9, 11), (-2, 20, 0, 15, 20), (-3, 9, 0, 18.4, 25)], 34, 326, 13, .10, 11, 8, 1.6, 'rlining'); [ball('gold', (9, 19, 9 * z), 2.6) for z in (-1, 1)]; chain('gold', [(9, 19, 9), (13, 15, 0), (9, 19, -9)], 1.6, .55)
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; d = (w - e).normalized(); flesh('rcloak', lambda: tube('rcloak', [s, s.lerp(e, .5), e], [8.4, 7.6, 7.6]), smooth=3); [tube('bone', [e.lerp(w, .2) + o * 1.4, e.lerp(w, .6) + o * 1.9, w + o], [1.6, 1.2, 1.5]) for o in (V(0, 1, 0), V(0, -1, 0))]
        with at(frame(d, V(0, 1, 0), e) @ RZ(90)): cloth('rcloak', [(0, 4, 0, 7.6, 7.6), (-1, -7, 0, 9.4, 8.4), (-6, -19, 0, 14.6, 9.6)], folds=6, amp=.09, rag=12, seed=6 + sd, th=1.4, lining='rlining')
    W = V(.06, 1, .05)
    if two:
        G = r.arm[1][2]; W = (r.arm[1][2] - r.arm[-1][2]).normalized()
    for sd in (-1, 1):
        if none: F_ = paw(r, sd, 'bone', 13, 2.8, 1.25, 4, p['grip'], 'bone2', 3.6); r.mark['hand' if sd > 0 else 'handf'] = F_ @ V(10, 0, 0); continue
        if sd < 0 or two: up, S = grasp(r, sd, W, 4.2); paw(r, sd, 'bone', 11, 2.7, 1.25, 4, .9, up=up, n=4)
        else: paw(r, sd, 'bone', 13, 2.8, 1.25, 4, p['grip'], 'bone2', 3.6)
        if sd < 0 and not two:
            with at(frame(W, V(-1, 0, 0), S.translation)): scythe_()
        if sd > 0 and two:
            q3 = frame(W, V(-W.y, W.x, 0), S.translation); r.tip['sc'] = (q3 @ V(52, -58, 0), q3 @ V(80, -20, 0)); r.tip['ss'] = (q3 @ V(52, -58, 0), q3 @ V(68, -2, 0)); r.mark['scythe'] = S.translation
            with at(frame(W, V(-W.y, W.x, 0), S.translation)): scythe_()
    with at(r.H @ TR(1, 10, 0) @ sc(1.1)):
        j = p['jaw']; h = flesh('bone', lambda: (ball('bone', (-1, 5.4, 0), (10.6, 10, 9.2)), ball('bone', (5, -1.4, 0), (5.8, 6.4, 6.6)), [ball('bone', (6.4, -.8, 5.4 * z), (3, 2, 2.6)) for z in (-1, 1)], [tube('bone', [(10.4, 4.8, 1.6 * z), (9.8, 5.8, 4.6 * z), (6, 5.4, 7.8 * z)], [1.5, 1.7, 1.2]) for z in (-1, 1)]), vox=.7, smooth=2); paint(h, 'socket', lambda x, y, z: (np.hypot((y - 1.6) / 3.0, (np.abs(z) - 4) / 3.0) < 1) & (x > 2) | (np.abs(z) < 1.5 + .25 * (-1 - y)) & (y < -.6) & (y > -4) & (x > 6)); eyes('red*', 9.4, 1.6, 4, (1.5, 1.7, 2.3), 10, 'white*'); [box('tooth', (10, -7.2, 1.7 * q), (.8, 1.6, .75), bev=.2) for q in (-2, -1, 0, 1, 2)]
        with at(TR(0, -1.6 - 3 * j, 0)): flesh('bone2', lambda: tube('bone2', [(-1, -4, -6.6), (6, -9, -4.6), (9.4, -9.6, 0), (6, -9, 4.6), (-1, -4, 6.6)], [1.5, 2, 2.3, 2, 1.5]), vox=.6, smooth=1); [box('tooth', (9.6, -7, 1.7 * q), (.7, 1.3, .7), bev=.2) for q in (-1.5, -.5, .5, 1.5)]
        k = flesh('rcloak2', lambda: (ball('rcloak2', (-4, 5, 0), (16.6, 17, 15)), tube('rcloak2', [(-8, 15, 0), (-14, 22, 0), (-22, 24, 0)], [9, 5, 1]), ball('rcloak2', (-7, -6, 0), (11, 12, 13.6))), vox=.9, smooth=3)
        if k: cut(k, lambda c: not (c.x > -3 and ((c.y - 2) / 13.4) ** 2 + (c.z / 10.8) ** 2 < 1) and not c.x > 11.5 + .2 * (c.y - 6)); k.modifiers.new('t', 'SOLIDIFY').thickness = 1.6
        tube('rlining', [(6, 15.4, 0), (5, 12, 7.4), (3.4, 3, 11.4), (2, -7, 9), (3, -12, 3)], [2, 1.9, 1.8, 1.8, 1.4]); tube('rlining', [(6, 15.4, 0), (5, 12, -7.4), (3.4, 3, -11.4), (2, -7, -9), (3, -12, -3)], [2, 1.9, 1.8, 1.8, 1.4]); ball('socket', (-5, 2, 0), (11, 13, 11))

# ------------------------------------------------------------------------------------------------ the Masked Murderer
def waraxe():
    tube('wood', [(-22, 0, 0), (0, 0, 0), (30, 1, 0), (44, 0, 0)], [2.7, 2.4, 2.5, 2.7]); [torus('leather2', (x, 0, 0), 2.6, .9, ry=90) for x in (-16, -12, -8, -4, 0, 4)]; o = ridge('blade', sm([(30, -5, 1), (28, -14), (20, -27, 1), (36, -31), (54, -25, 1), (44, -13), (42, -5, 1)]), 2.8, 7); paint(o, 'blood', lambda x, y, z: y < -23.5 + 2.4 * np.sin(x * .5) + 1.4 * np.sin(x * 1.3)); ridge('blade', [(32, 4), (30, 11), (37, 17), (42, 10), (41, 4)], 2.3, 4); box('iron', (36, 0, 0), (6.4, 5, 3.6), bev=1); spike('iron', (43, 0, 0), (1, 0, 0), 9, 2.3)
def cleaver():
    cyl('wood2', (-10, 0), (8, 0), 2.5); [ball('gold2', (x, 0, 2.4), 1) for x in (-6, 0, 5)]; o = plate('blade', [(8, 4), (46, 5), (48, -12), (44, -18), (10, -14)], 1.5, cell=.4); paint(o, 'blood', lambda x, y, z: y < -13 + 2 * np.sin(x * .45) + 1.2 * np.sin(x * 1.1)); cyl('socket', (41, -.5, 1.2), (41, -.5, 1.9), 2.2)
@boss('murderer', dict(leg=(30, 30), hip=11, torso=50, chest=.5, sw=25, arm=(31, 31), neck=3, ank=5),
      dict(open=26, lean=8, bend=15, nod=-4, turn=22, py=-4, fn=(-10, 0, 0, 5), ff=(15, 0, 0, 4), hn=(6, -50, 13), hf=(38, -20, 8), jaw=0, wn=(.95, -.06, .2), wf=(.3, .95, -.05)),
      dict(open=8, lean=16, bend=12, nod=-8, turn=22, px=3, py=-8, fn=(26, 0, 0, 4), ff=(-22, 0, 0, 4), hn=(-22, 28, 38), hf=(46, -10, 8), en=(-.8, .2, .9), jaw=1, wn=(-.72, .66, -.1), wf=(.42, .9, 0)))
def murderer(r, p, a):
    with at(r.C): cloth('rcloak', [(-5, 23, 0, 10, 24), (-11, 8, 0, 15, 28), (-17, -24, 0, 18, 30), (-24, -58, 0, 21, 32), (-30, -86, 0, 24, 35)], 106, 254, 11, .11, 28, 3, 1.6, 'rlining')
    for sd in (-1, 1):
        l = leg('mtrous', r, sd, (12, 11, 8.6, 8.4, 6.4)); shoe('leather', r, sd, 18, 7.4, 6.4, 'leather2', 20, 'leather2'); h, k, an, _ = r.leg[sd]; [torus('rope', an + (k - an).normalized() * q, 8 + .05 * q, .9, rx=90) for q in (8, 13)]
    b = bulk('mskin', r, 25, 15, 25, 4, .84); paint(b, 'scar', lambda x, y, z: (np.abs(z - 4 - .6 * (y - 8)) < .6) & (y > 0) & (y < 17) & (x > 2) | (np.abs(z + 9 + .3 * (y - 8)) < .6) & (y > 2) & (y < 15) & (x > 2), r.C)
    with at(r.C):      # a butcher's apron, and the belt of a collector
        for z in (-1, 1): tube('leather2', [(13, 3, 9 * z), (12, 16, 12 * z), (2, 25, 13 * z), (-10, 22, 9 * z), (-14, 8, 0)], 2)
    with at(r.T): A_ = cloth('apron', [(3, 29, 0, 16, 18), (4, 14, 0, 19, 22), (3, 0, 0, 18, 22), (5, -18, 0, 20, 24), (6, -42, 0, 21, 25)], -46, 46, 5, .04, 9, 5, 1.6, 'leather2'); paint(A_, 'blood', lambda x, y, z: noise(x, y, z, .2, 3) > .48)
    with at(r.pel):
        cloth('leather2', [(1, 11, 0, 19, 23), (1, 5, 0, 19.6, 24)], folds=1, amp=0, th=2.2); ball('gold2', (21, 8, 0), (1.6, 5, 5)); ball('leather2', (22.4, 8, 0), (1, 2.6, 2.6))
        for an_, k in ((34, 1), (66, .86), (-36, .9)):      # his trophies
            with at(TR(21 * cos(an_), -1, 25 * sin(an_)) @ RY(-an_) @ sc(k)): tube('rope', [(0, 8, 0), (0, 3, 0)], .8); flesh('bone', lambda: (ball('bone', (0, -2, 0), (5, 5.4, 5)), ball('bone', (2, -7, 0), (3.2, 3, 3.2))), vox=.55, smooth=1); [ball('socket', (4.2, -2.4, 2.1 * z), (1.3, 1.6, 1.5)) for z in (-1, 1)]; [box('tooth', (4.8, -8.4, q), (.5, 1.2, .5), bev=.1) for q in (-1.5, 0, 1.5)]
        tube('iron', [(6, 6, -25), (8, -8, -26), (12, -14, -26), (15, -9, -26)], [1.3, 1.3, 1.2, .3])
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; d = (w - e).normalized(); l = arm('mskin', r, sd, (12, 11.4, 8, 9.6, 5.8)); paint(l, 'scar', lambda x, y, z: (np.abs(np.mod(x, 7) - 3.5) < .55) & (x > 7) & (x < 26) & (z * sd > 0) & (y > -4), limb(s, e)); flesh('rcloak2', lambda: ball('rcloak2', s + V(-1, 3, 0), (13.6, 11, 13))); tube('leather', [e.lerp(w, .36), e.lerp(w, .6), e.lerp(w, .96)], [9.8, 9.2, 7], n=24); [torus('leather2', e.lerp(w, q), 1, .1) for q in ()]
        for q in (.46, .8):
            with at(frame(d, V(0, 1, 0), e.lerp(w, q)) @ RY(90)): torus('iron', (0, 0, 0), 9.8 - 3 * (q - .36), 1.3)
        if not p.get('axe' if sd > 0 else 'clv', 1) > .5: F_ = paw(r, sd, 'mskin', 16, 4.6, 2.9, 6.6, p['grip']); r.mark['hand'] = F_ @ V(14, 0, 0); continue
        S = fist(r, sd, 'mskin', V(*p['wn' if sd > 0 else 'wf']), 6, name='murderer ' + a); r.tip['wn' if sd > 0 else 'wf'] = (S @ (V(48, -28, 0) if sd > 0 else V(50, -14, 0)), S @ (V(24, -4, 0) if sd > 0 else V(16, -4, 0)))
        with at(S): (waraxe if sd > 0 else cleaver)()
    with at(r.C): cloth('rcloak2', [(-3, 29, 0, 11, 13), (-3, 22, 0, 16, 24), (-4, 10, 0, 19, 31)], 40, 320, 11, .09, 11, 4, 1.7, 'rlining')
    flesh('mskin', lambda: tube('mskin', [r.N @ V(-2, -5, 0), r.H @ V(1, 4, 0)], [10, 8.6]))
    with at(r.H @ TR(4, 12, 0) @ sc(1.2)):
        k = flesh('rcloak2', lambda: (ball('rcloak2', (-4, 5, 0), (14.4, 15, 13.6)), tube('rcloak2', [(-8, 14, 0), (-15, 18, 0), (-21, 15, 0)], [7.4, 4.6, 1]), ball('rcloak2', (-7, -6, 0), (10, 10, 12))), vox=.9, smooth=3)
        if k: cut(k, lambda c: not c.x > 5)
        M = flesh('tmask', lambda: (ball('tmask', (2, 1, 0), (10.6, 15, 10.6)), ball('tmask', (4, -8, 0), (7.6, 7, 8)), [tube('tmask', [(13, 5.6, 1.4 * z), (12.4, 7.2, 5 * z), (7, 7.6, 10 * z)], [2, 2.4, 1.5]) for z in (-1, 1)], tube('tmask', [(12, 5, 0), (14.6, 0, 0), (14.8, -2.6, 0)], [1.6, 1.9, 2.6]), [ball('tmask', (10, -1.6, 6.6 * z), (2.8, 2.4, 2.8)) for z in (-1, 1)]), vox=.75, smooth=2)
        if M: cut(M, lambda c: c.x > 0)
        paint(M, 'socket', lambda x, y, z: (np.hypot((y - 2.6) / 2.9, (np.abs(z) - 4.8) / 3.5) < 1)); paint(M, 'white', lambda x, y, z: (np.abs(z) > 4) & (np.abs(z) < 9.4) & ((np.abs(y + 3 - .16 * np.abs(z)) < .6) | (np.abs(y + 5.6 - .16 * np.abs(z)) < .6)) | (np.abs(z) < .8) & (y > 8)); paint(M, 'lips', lambda x, y, z: (np.abs(np.abs(z) - 3.4) < .8) & (y > 8.6) & (y < 14)); paint(M, 'tmask2', lambda x, y, z: (np.abs(z + 5.4 + .5 * np.sin(y * 1.2) + .2 * y) < .45) & (y > 4)); eyes('red*', 11, 2.6, 4.8, (1.5, 1.7, 2.6), 12, 'white*')
        ball('mouthd', (10.6, -9.6, 0), (2.2, 3.4, 5.6)); [box('tooth', (12.4 - .07 * (2 * q) ** 2, -7.8 if abs(q) != 1.5 else -8.1, 1.9 * q), (.8, 1.9 if abs(q) != 1.5 else 2.5, .8), bev=.25) for q in (-2.5, -1.5, -.5, .5, 1.5, 2.5)]; [box('tooth', (12 - .07 * (2 * q) ** 2, -12, 1.9 * q), (.8, 1.5, .8), bev=.25) for q in (-2, -1, 0, 1, 2)]
        [spike('bone2', (3, 1 + 14.6 * cos(q), 10.8 * sin(q)), (.28, cos(q), sin(q)), 11 if k_ % 2 else 7.4, 1.9) for k_, q in enumerate(range(-126, 127, 21))]; chain('iron', [(11, -13, 4), (12, -19, 2), (10, -23, 0)], 1.5, .5)

# ------------------------------------------------------------------------------------------------ the Swamp Lurker
@boss('lurker', dict(leg=(25, 25), hip=14, torso=50, chest=.5, sw=25, arm=(36, 37), neck=0, ank=5),
      dict(open=20, lean=21, bend=20, nod=-16, turn=24, py=-8, fn=(-12, 0, 0, 7), ff=(17, 0, 0, 6), hn=(14, -52, 12), hf=(40, -38, 9), grip=.22, jaw=.45),
      dict(open=8, lean=38, bend=10, nod=-22, turn=18, px=3, py=-16, fn=(26, 0, 0, 7), ff=(-26, 0, 0, 6), hn=(-26, 24, 50), hf=(60, 0, 12), en=(-.5, .2, 1), grip=.03, jaw=1))
def lurker(r, p, a):
    m = 'lsk'; rnd = random.Random(11); j = p['jaw']
    fin = lambda s, n=4, c='lfin': (plate(c, [(-4 * s, 0)] + [q for k in range(n) for q in ((s * (-14 + 7 * k), s * (17 - 2.4 * abs(k - 1))), (s * (-9 + 6.6 * k), s * (9 - 1.0 * k)))] + [(9 * s, 0)], .8), [tube('lsk2', [(s * (-3 + 2.4 * k), 0, 0), (s * (-14 + 7 * k), s * (17.6 - 2.4 * abs(k - 1)), 0)], [1.5, .5]) for k in range(n)])
    tl = [r.pel @ V(*q) for q in ((-8, 2, 0), (-28, -12, 6), (-48, -28, 12), (-70, -32, 16), (-92, -18, 18))]; t = flesh(m, lambda: tube(m, tl, [17, 13, 9, 6, 1.4]), smooth=3); paint(t, 'lsk2', lambda x, y, z: noise(x, y, z, .24, 2) > .4)
    for k in range(1, 4):
        with at(TR(tl[k] + V(0, 9 - 2 * k, 0)) @ RZ(20 - 16 * k)): fin(.66 - .08 * k, 3)
    for sd in (-1, 1): l = leg(m, r, sd, (15, 13, 9.6, 9, 7)); paint(l, 'lsk2', lambda x, y, z: noise(x, y, z, .28, 3 + sd) > .4); foot(m, r, sd, 20, 8.4, 3, 'bone', 7, 4.6)
    b = bulk(m, r, 25, 18, 25, 7, .9); paint(b, 'lsk2', lambda x, y, z: noise(x, y, z, .24, 1) > .4); paint(b, 'lbel', lambda x, y, z: (np.abs(z) < 13 - .010 * (y + 8) ** 2) & (x > 4), r.C); paint(b, 'lbel2', lambda x, y, z: (np.abs(z) < 12.6 - .010 * (y + 8) ** 2) & (x > 4) & (np.abs(np.mod(y + .1 * np.abs(z), 6) - 3) < .8), r.C)
    with at(r.C):
        for q in range(4):
            with at(TR(-15 + .6 * q, 22 - 11 * q, 0) @ RZ(34 + 18 * q)): fin(1.15 - .14 * q, 4)
        for z in (-1, 1): [worm('weed', (2 - 5 * q, 20, (17 + q) * z), (-.25 - .1 * q, -1, .12 * z), 30 + 9 * (q % 3), 2.9, 2, q * .3, 8, .15) for q in range(4)]      # half of the swamp hangs on him
        [ball('moss', (-5 + 9 * cos(q), 19 + 2 * sin(q * 2), 20 * sin(q)), (8, 4.4, 8)) for q in (60, 100, 150, 210, 260, 300)]; put(lathe('lily', [(.1, 0), (9, .4), (9, 1.6), (.1, 1.2)]), STACK[-1] @ TR(-2, 24.6, 18) @ RX(20)); [put(ridge('lpink', [(0, -1.5), (5, -2), (7.4, 0), (5, 2), (0, 1.5)], 1, 2), STACK[-1] @ TR(-2, 26.4, 18) @ RY(q) @ RZ(38)) for q in range(0, 360, 60)]; ball('gold', (-2, 28.4, 18), 2)
    for sd in (-1, 1):
        s, e, w = r.arm[sd]; l = arm(m, r, sd, (13.4, 12, 9, 11, 7)); paint(l, 'lsk2', lambda x, y, z: noise(x, y, z, .26, 5 + sd) > .4); paint(l, 'lbel', lambda x, y, z: (y < -5.4) & (x > 5), limb(e, w)); flesh(m, lambda: ball(m, s, (13.6, 13, 12.4))); o = (e - s.lerp(w, .5)).normalized()
        with at(frame(-(w - e), o, e.lerp(w, .34) + o * 5)): fin(.92, 4)
        F = paw(r, sd, m, 19, 5.8, 2.9, 7.6, p['grip'], 'bone', 9, spread=1.5)
        with at(F):      # skin between the fingers
            for k in range(3): A_, B_ = r.fing[sd][k], r.fing[sd][k + 1]; I.mesh('lfin', [*A_[:3], *B_[:3], *[q - V(0, .8, 0) for q in A_[:3]], *[q - V(0, .8, 0) for q in B_[:3]]], [(0, 1, 4, 3), (1, 2, 5, 4), (6, 7, 10, 9), (7, 8, 11, 10), (2, 5, 11, 8)])
    flesh(m, lambda: tube(m, [r.N @ V(-4, -9, 0), r.H @ V(4, 6, 0)], [16, 14]))
    with at(r.H @ TR(8, 8, 0) @ sc(1.42)):
        h = flesh(m, lambda: (ball(m, (-1, 4, 0), (11.6, 9, 11)), tube(m, [(4, 2, 0), (12, 1, 0), (18, 0, 0)], [8.6, 7.4, 5.4]), ball(m, (15, 0, 0), (5.4, 4, 7.4)), [ball(m, (6, 8, 5.8 * z), (4.2, 3.6, 3.8)) for z in (-1, 1)]), vox=.75, smooth=2); paint(h, 'lsk2', lambda x, y, z: (noise(x, y, z, .36, 3) > .35) & (y > 2)); paint(h, 'scar', lambda x, y, z: (np.abs(x - 13 - .5 * (z - 3)) < .5) & (z > 1) & (y > 2)); paint(h, 'lbel', lambda x, y, z: y < -3)
        for z in (-1, 1):
            with at(TR(9.0, 8.8, 6.2 * z) @ RY(-34 * z)): ball('lamp*', (.3, -.5, 0), (1.9, 1.9, 2.1)); ball('black', (1.9, -.5, 0), (.7, 1.6, .6)); tube('lsk2', [(1.5, .8, -2.9 * z), (2.3, 1.3, 0), (.2, 2.6, 3.0 * z)], 1.2)
            with at(TR(-4, 2, 10 * z) @ RY(70 if z > 0 else 118) @ RZ(96)): fin(.72, 4)
            [spike('tooth', (20.4 - 2.9 * k, -4.0, (4.6 + .8 * k) * z), (.08, -1, .1 * z), 5.4 if k % 2 == 0 else 3.4, 1.3, n=3) for k in range(5)]; ball('socket', (20.6, 3, 2.6 * z), .9)
        with at(TR(1, -5, 0) @ RZ(-5 - 25 * j)):
            jw = flesh(m, lambda: (tube(m, [(0, 0, 0), (10, -2, 0), (17, -1.4, 0)], [7, 5.6, 4.2]), ball(m, (14, -1.4, 0), (5.4, 3.4, 6.8))), vox=.7, smooth=2); paint(jw, 'lbel', lambda x, y, z: y < -1.6); tube('mouthd', [(0, 3, 0), (9, 1.8, 0), (15, 1.6, 0)], [6, 4.8, 3.2]); tube('lips', [(2, 5.4, 0), (9, 4.8, 0), (14, 4.6, 0)], [2.4, 2.2, 1.2]); [spike('tooth', (18.4 - 3.1 * k, .8, (4 + .7 * k) * z), (.05, 1, .12 * z), 5.8 if k % 2 == 0 else 3.4, 1.3, n=3) for k in range(5) for z in (-1, 1)]
        with at(TR(-1, 12, 0) @ RZ(18)): fin(1.0, 4)
        tube('lsk2', [(4, 12, 0), (7, 24, 0), (17, 30, 0), (25, 25, 0)], [1.5, 1.2, .9, .7]); ball('bio*', (26, 22.4, 0), 3.4); ball('white*', (26.6, 23, 1.4), 1.5)      # the light that you see first
