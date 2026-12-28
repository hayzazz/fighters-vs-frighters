"""3D models for the haunted farming town (Stage 5) and the haunted port (Stage 6). Same rules as props3d.py: X along the street, Y up, Z away from the camera."""
from props3d import *

# ---- the farm ---------------------------------------------------------------------------------------------------------------------------------------------------
FARM = dict(wall='#7c3b38', wall2='#5f2c30', trim='#a39a94', roof='#3b3a4c', roof2='#4e4d62', dark='#15121b', wood='#6e5644', pale='#8b7a68', lit=dict(c='#f2b24a', flat=True), green=dict(c='#8fd67a', flat=True), who=dict(c='#3a2226', flat=True), hay='#a8873f', hay2='#c7a552', iron='#4a4c5c', glass='#2c3a52', door='#4d2a2c', brick='#5f484a', stone='#6d6a72')
def boards(step, seed): return planks(step, seed, True)
def barn(lit=True, seed=1):
    """a big red barn with a broken gambrel roof, its doors hanging open; something with a lamp is inside"""
    s = scene(24, 7); m = Mats(**FARM); W_, H_, D = 74, 74, 60; f = -D; s.group(); g = s.g; box(s, m('wall'), -W_, -6, -D, W_, H_, D, .4)
    P = [(-W_, H_), (-W_ + 24, H_ + 44), (0, H_ + 66), (W_ - 24, H_ + 44), (W_, H_)]
    for z in (-D, D):
        s.tri(m('wall'), V(*P[0], z), V(*P[1], z), V(*P[4], z), .8); s.tri(m('wall'), V(*P[1], z), V(*P[3], z), V(*P[4], z), .8); s.tri(m('wall'), V(*P[1], z), V(*P[2], z), V(*P[3], z), .8)
    s.tex.append(({g}, boards(7, seed))); q = lambda a, k: (a[0] * k, H_ + (a[1] - H_) * 1.02 + 1)
    s.group(); r = s.g; O = [(-W_ - 8, H_ - 13), P[1], P[2], P[3], (W_ + 8, H_ - 13)]
    for i in range(4): a, b = O[i], O[i + 1]; s.quad(m('roof'), V(a[0], a[1] + 2, -D - 8), V(b[0], b[1] + 2, -D - 8), V(b[0], b[1] + 2, D + 8), V(a[0], a[1] + 2, D + 8), 1.5)
    s.tex.append(({r}, roof_tex(seed)))
    s.group(); t = m('trim'); [s.cone(t, V(O[i][0], O[i][1], f - 8), V(O[i + 1][0], O[i + 1][1], f - 8), 1.7) for i in range(4)]; [box(s, t, x - 1.8, -6, f - 1.4, x + 1.8, H_, f + 1, .3) for x in (-W_ + 1, W_ - 1)]
    s.group(); box(s, m('dark'), -30, -6, f - 1.2, 30, 56, f + 1, .3)      # the doorway
    if lit: s.group(); box(s, m('lit'), -15, -6, f - 1.8, 15, 40, f - .6, .3); s.group(); [box(s, m('dark'), x - 1, -6, f - 2.4, x + 1, 42, f - 1, .2) for x in (-15, 15)]; s.cone(m('dark'), V(-15, 30, f - 2), V(15, 38, f - 2), 1.2); s.group(.6); s.ell(m('who'), V(1, 27, f - 3), (4.4, 5.2, .6)); s.ell(m('who'), V(1, 8, f - 3), (7, 14, .6)); s.cone(m('who'), V(-5, 16, f - 3), V(-9, 4, f - 3), 1.8, 1.4); s.cone(m('who'), V(7, 16, f - 3), V(11, 9, f - 3), 1.8, 1.4); s.group(); s.cone(m('who'), V(11, -4, f - 3.4), V(12, 34, f - 3.4), .8); [s.cone(m('who'), V(12 + d, 33, f - 3.4), V(12 + d, 41, f - 3.4), .7, .4) for d in (-3, 0, 3)]; s.cone(m('who'), V(9, 33, f - 3.4), V(15, 33, f - 3.4), .7)
    for sd, x0, tl in ((-1, -30, 4), (1, 30, -7)):      # two doors, one off its hinge
        s.group(); G = s.g; R = rz(tl if sd > 0 else tl * .4); c = V(x0 + sd * 15, 26, f - 3.4); s.box(m('wall2'), c, (15, 29, 1.2), R, .3); s.tex.append(({G}, boards(6, seed + sd))); s.group(); [s.box(t, c + R @ V(0, y, -1.6), (15, 1.5, .5), R, .2) for y in (-27, 0, 27)]; e = R @ V(13, 25, -1.8); s.cone(t, c + R @ V(-13, -25, -1.8), c + R @ V(13, 25, -1.8), 1.2)
    s.group(); box(s, t, -34, 56, f - 3, 34, 60, f + 1, .3); s.group(); box(s, t, -13, H_ + 14, f - 2, 13, H_ + 40, f + 1, .4); s.group(); box(s, m('dark'), -10.4, H_ + 16.6, f - 2.8, 10.4, H_ + 37.4, f, .2); s.group(); [s.ell(m('hay'), V(x, H_ + 18, f - 3), (5, 4, 2)) for x in (-6, 0, 6)]
    s.group(); s.cone(m('wood'), V(0, H_ + 60, f + 4), V(0, H_ + 58, f - 24), 2); s.cone(m('iron'), V(0, H_ + 58, f - 22), V(0, H_ + 44, f - 22), .8); s.ring(m('iron'), V(0, H_ + 41, f - 22), V(0, 0, 1), 3, .9)
    s.group(); s.quad(m('dark'), V(40, H_ + 49, f + 26), V(58, H_ + 26, f + 26), V(58, H_ + 26, f + 60), V(42, H_ + 47, f + 56), 2.0); return s, m, 260, 220, 120, 190
def silo(h=150, seed=1):
    s = scene(24, 7); m = Mats(a='#77747f', b='#5b5966', roof='#4a4a5e', dark='#1a1822', iron='#4a4c5c'); s.group(); g = s.g; s.cone(m('a'), V(0, 0, 0), V(0, h, 0), 23, 23); s.box(m('a'), V(0, -16, 0), (40, 16, 40), op=1); s.box(m('a'), V(0, h + 16, 0), (40, 16, 40), op=1); s.tex.append(({g}, rows(1, 11, seed))); s.group(); s.ell(m('roof'), V(0, h - 1, 0), (24, 20, 24)); s.group(); s.cone(m('iron'), V(0, h + 17, 0), V(0, h + 27, 0), 1.4, .8)
    s.group(); [s.cone(m('iron'), V(x, 6, -24), V(x, h - 4, -24), .8) for x in (6, 13)]; [s.cone(m('iron'), V(6, y, -24), V(13, y, -24), .7) for y in range(10, int(h) - 4, 8)]; s.group(); s.ell(m('dark'), V(-10, h * .62, -21), (5, 9, 3)); return s, m
def windmill(ph=0, h=176, wheel=True):
    """the iron wind pump behind every farm. ph turns the wheel"""
    s = scene(18, 6); m = Mats(iron='#5a5c70', pale='#8d8fa2', rust='#7a4a3a', wood='#6e5644'); s.group(.5); F = [(-17, -13), (17, -13), (17, 13), (-17, 13)]; [s.cone(m('iron'), V(x, -3, z), V(x * .16, h, z * .16), 1.7, 1.1) for x, z in F]
    s.group()
    for k in range(5):
        a, b = 1 - .84 * k / 5, 1 - .84 * (k + 1) / 5
        for i in range(4): (x, z), (x2, z2) = F[i], F[(i + 1) % 4]; s.cone(m('iron'), V(x * a, h * k / 5, z * a), V(x2 * b, h * (k + 1) / 5, z2 * b), .7); s.cone(m('iron'), V(x * a, h * k / 5, z * a), V(x2 * a, h * k / 5, z2 * a), .8)
    if wheel:
        c = V(0, h + 4, -9); s.group(); s.quad(m('rust'), V(14, h + 14, 10), V(40, h + 20, 22), V(40, h - 8, 22), V(14, h - 2, 10), .7); s.cone(m('iron'), V(0, h + 4, -8), V(20, h + 5, 14), 1.4); n = 12
        for i in range(n):
            if i in (4, 9): continue      # two blades are gone
            a = (i + ph) / n * math.tau; d, e = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0); s.group(); s.quad(m('pale' if i % 3 else 'rust'), c + d * 9 - e * 1.6, c + d * 33 - e * 6, c + d * 33 + e * 5 + V(0, 0, 3), c + d * 9 + e * 1.8, .5)
        s.group(); s.ell(m('iron'), c + V(0, 0, -1), (4.2, 4.2, 3)); s.group(); P = [c + V(math.cos(a / 24 * math.tau) * 22, math.sin(a / 24 * math.tau) * 22, -.8) for a in range(25)]; s.chain(m('iron'), P, [.7] * 25)
    return s, m
def corn(seed, n=7, h=40, sway=0, w=60, dead=True):
    """a stand of corn that nobody has harvested"""
    rnd = random.Random(seed); s = scene(8, 7); m = Mats(st='#7d7440' if dead else '#5f7a3c', lf='#8c8348' if dead else '#6f8a45', lf2='#6a5f38', ear='#c79a3c')
    for i in range(n):
        x = (i + rnd.uniform(.2, .8)) * w / n - w / 2; z = rnd.uniform(-8, 8); H = h * rnd.uniform(.82, 1.12); b = rnd.uniform(-3, 3); p = lambda t: V(x + b * t * t + sway * t * t * 3, H * t, z); s.group(.4); s.chain(m('st'), [p(t / 4) for t in range(5)], [1.2, 1.1, 1, .8, .5])
        for k in range(6): t = .2 + k * .14; d = (-1 if k % 2 else 1) * rnd.uniform(.8, 1.1); q = p(t); s.group(.3); s.chain(m('lf' if rnd.random() > .3 else 'lf2'), [q, q + V(d * 5, 5 + sway, rnd.uniform(-2, 2)), q + V(d * 10, 1 + sway, rnd.uniform(-3, 3)), q + V(d * 12.5, -6, 0)], [.9, 1.1, .8, .3])
        if rnd.random() > .35: q = p(.52); s.group(.4); s.cone(m('ear'), q + V(1.5, 0, -1.5), q + V(3.4, 6, -2.4), 1.6, 1)
        s.group(); [s.cone(m('lf2'), p(1), p(1) + V(d, 5, 0), .5, .3) for d in (-2, 0, 2.4)]
    return s, m
def scarecrow(ph=0, lit=True):
    """on his cross in the corn. Now and then his eyes are not empty"""
    s = scene(16, 6); m = Mats(wood='#5e4a3c', coat='#4a4150', coat2='#3a3342', sack='#a08a62', hay='#b8963f', hat='#33272a', rope='#8c7448', eye=dict(c='#ff8a30' if lit else '#1a1218', flat=True)); w = 1.6 * math.sin(ph * math.tau)
    s.group(); s.cone(m('wood'), V(0, -4, 4), V(0, 84, 4), 2.2, 1.9); s.cone(m('wood'), V(-36, 62, 4), V(36, 64, 4), 1.8); s.group(1.4); G = s.g; s.cone(m('coat'), V(0, 62, 0), V(w * .6, 34, 0), 9.5, 11.5); s.cone(m('coat'), V(0, 62, 0), V(-28, 61, 1), 5.4, 4.6); s.cone(m('coat'), V(0, 62, 0), V(28, 63, 1), 5.4, 4.6)
    for i in range(6): x = -11 + i * 4.4; s.group(.6); s.tri(m('coat' if i % 2 else 'coat2'), V(x - 3, 37, -4 + (i % 2) * 4), V(x + 4, 37, -4), V(x + 1 + w * 1.6, 18 + (i * 5) % 9, -3), 1.1)
    for sx in (-1, 1): s.group(); [s.cone(m('hay'), V(sx * 31, 62 + k, 0), V(sx * (39 + k % 2 * 3), 58 + k * 3, -2), .9, .4) for k in (-1, 0, 1, 2)]; s.group(.4); s.tri(m('coat2'), V(sx * 14, 59, 0), V(sx * 30, 58, 0), V(sx * 22 + w, 42, 0), .9)
    s.group(); s.ring(m('rope'), V(0, 40, 0), V(0, 1, 0), 10.6, 1.3); R = rz(-9 + w); c = V(1, 77, -1); s.group(1); s.ell(m('sack'), c, (9, 10.4, 9), R); s.group(); s.ring(m('rope'), V(0, 67, 0), V(0, 1, 0), 5.4, 1.2); [s.cone(m('hay'), V(k * 2, 68, -3), V(k * 4, 61, -6), .8, .4) for k in (-2, -1, 0, 1, 2)]
    s.group(); [s.tri(m('eye'), c + R @ V(x - 2.6, 2.6, -8.6), c + R @ V(x + 2.6, 2.0, -8.6), c + R @ V(x, -1.6, -8.9), .5) for x in (-3.6, 3.6)]; s.group(); s.chain(m('coat2'), [c + R @ V(x, -4.4 + (k % 2) * 1.8, -8.2) for k, x in enumerate((-5, -2.6, 0, 2.6, 5))], [.6] * 5)
    s.group(); s.cone(m('hat'), c + R @ V(0, 6, 0), c + R @ V(0, 7.6, 0), 15, 15); s.box(m('hat'), c + R @ V(0, 13.6, 0), (22, 6, 22), R, op=1); s.box(m('hat'), c + R @ V(0, -1.4, 0), (22, 7.4, 22), R, op=1); s.group(1); s.cone(m('hat'), c + R @ V(0, 7, 0), c + R @ V(4, 21, 0), 7.4, 3.2); return s, m
def hay(seed=1, r=13, square=False):
    s = scene(30, 9); m = Mats(hay='#a8873f', hay2='#8a6c30', rope='#5c4426'); s.group(); g = s.g
    if square: box(s, m('hay'), -18, 0, -11, 18, 17, 11, 1.6); s.group(); [box(s, m('rope'), x - .8, -.4, -11.8, x + .8, 17.6, 11.8, .2) for x in (-8, 8)]; s.tex.append(({g}, rows(1, 3, seed)))
    else: s.cone(m('hay'), V(0, r, -9), V(0, r, 9), r); s.box(m('hay'), V(0, r, -25), (30, 30, 14), op=1); s.box(m('hay'), V(0, r, 25), (30, 30, 14), op=1); s.group(); [s.ring(m('hay2'), V(0, r, -11.2), V(0, 0, 1), q, .7) for q in (3.5, 7, 10.5)]; s.tex.append(({g}, mottle(4, seed, .4, .15)))
    s.group(); rnd = random.Random(seed); [s.cone(m('hay'), V(rnd.uniform(-20, 20), 0, -10), V(rnd.uniform(-24, 24), rnd.uniform(1, 4), -13), .7, .4) for _ in range(9)]; return s, m
def railfence(seed, x0, x1, h=30):
    rnd = random.Random(seed); s = scene(0, 7); m = Mats(a='#7d6c60', b='#675850'); w = x1 - x0; n = max(1, round(w / 46)); P = [i * w / n for i in range(n + 1)]
    for i, x in enumerate(P): s.group(); s.cone(m('a'), V(x, -3, 0), V(x + rnd.uniform(-3, 3), h * rnd.uniform(.9, 1.1), 0), 2.6, 2.2)
    for i in range(n):
        for y in (9, 21):
            if rnd.random() < .16: y0, y1 = (y, 1) if rnd.random() < .5 else (1, y)
            else: y0, y1 = y + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2)
            s.group(); s.cone(m('b' if rnd.random() < .4 else 'a'), V(P[i] - 2, y0, -2), V(P[i + 1] + 2, y1, -2), 1.8)
    s.tex.append((set(range(1, s.g + 1)), lambda p, n_, mt: np.where(h2(np.floor(p[:, 1] / 1.6), np.floor(p[:, 0] / 9), seed) < .16, -1, 0))); return fin(s, m, w + 40, 60, 20, 50)
def pumpkin(seed=1, r=8, face=0, S=1.0):
    """face: 0 = none, 1 = carved and lit"""
    rnd = random.Random(seed); s = scene(rnd.uniform(0, 30), 14, S); m = Mats(a='#c8662a', dark=dict(c='#ffce50', flat=True) if face else '#5a2818', stem='#5c6a3a'); s.group(.4)
    for i in range(8): a = i / 8 * math.tau; s.ell(m('a'), V(math.cos(a) * r * .5, r * .74, math.sin(a) * r * .5), (r * .56, r * .78, r * .56))
    s.group(); s.chain(m('stem'), [V(0, r * 1.3, 0), V(1, r * 1.65, 0), V(3, r * 1.9, 0)], [1.8, 1.3, .9])
    if face: z = -r * 1.03; s.group(); [s.tri(m('dark'), V(x - 2.4, r * .8, z), V(x + 2.4, r * .8, z), V(x, r * 1.12, z + .8), .6) for x in (-r * .42, r * .42)]; s.chain(m('dark'), [V(-r * .56, r * .5, z + .7), V(-r * .28, r * .32, z), V(0, r * .46, z - .1), V(r * .28, r * .32, z), V(r * .56, r * .5, z + .7)], [.9, 1.2, 1.2, 1.2, .9])
    return s, m
def wagon(seed=1):
    s = scene(26, 8); m = Mats(w='#6e5644', d='#4a3a34', iron='#4a4c5c', hay='#a8873f'); s.group(); g = s.g; box(s, m('w'), -36, 17, -15, 34, 21, 15, .4); [box(s, m('w'), -36, 21, z - 1, 34, 33, z + 1, .3) for z in (-15, 15)]; s.tex.append(({g}, planks(4, seed))); s.group(); [s.cone(m('d'), V(x, 18, -17), V(x - 2, 38, -18), 1.3) for x in (-34, -12, 10, 32)]
    def wheel(x, z, r, tl=0):
        s.group(); c = V(x, r, z); s.ring(m('d'), c, V(0, tl, 1), r, 1.9); s.group(); [s.cone(m('w'), c, c + V(math.cos(a), math.sin(a), 0) * r, 1.0) for a in np.arange(8) / 8 * math.tau]; s.ell(m('iron'), c + V(0, 0, -1), (3, 3, 2.4))
    wheel(-24, -18, 13); wheel(22, -18, 11); wheel(-24, 18, 13); s.group(); s.chain(m('w'), [V(34, 17, 0), V(56, 8, -4), V(74, 2, -8)], [1.8, 1.6, 1.3]); s.group(3); [s.ell(m('hay'), V(x, 33 + (x * 7 % 5), z), (12, 6, 9)) for x, z in ((-22, 0), (-4, 3), (14, -2), (4, -6))]; return fin(s, m, 150, 80, 66, 66)
def well():
    s = scene(26, 9); m = Mats(stone='#6d6a72', moss='#4d6248', w='#6e5644', roof='#3b3a4c', dark='#100e16', iron='#4a4c5c'); s.group(); g = s.g; s.cone(m('stone'), V(0, 2, 0), V(0, 19, 0), 14, 14); s.box(m('stone'), V(0, 37, 0), (30, 18, 30), op=1); s.box(m('stone'), V(0, -14, 0), (30, 14, 30), op=1); s.tex.append(({g}, both(bricks(8, 6, 4), topcover(m('moss'), .85)))); s.group(); s.ell(m('dark'), V(0, 19, 0), (10.6, .8, 10.6)); s.group(); [box(s, m('w'), x - 1.6, 16, -1.6, x + 1.6, 50, 1.6, .3) for x in (-13, 13)]; s.cone(m('w'), V(-15, 38, 0), V(17, 38, 0), 1.8); s.cone(m('iron'), V(4, 38, 0), V(4, 24, 0), .7); s.group(); s.cone(m('w'), V(4, 17, 0), V(4, 24, 0), 3.2, 4); s.tex.append(({gable_x(s, m('roof'), -17, 17, -14, 14, 50, 13, 3, 1.1)}, roof_tex(2))); return fin(s, m, 80, 90, 40, 76)

# ---- the port ---------------------------------------------------------------------------------------------------------------------------------------------------
SHIP = dict(hull='#4a3b3c', hull2='#5d4a44', trim='#8a7350', dark='#120f18', mast='#5a4a48', sail='#8f9a98', sail2='#73807f', rope='#4c4650', lit=dict(c='#8affd0', flat=True), warm=dict(c='#f2b24a', flat=True), iron='#4a4c5c', flag='#1c1a24', bone='#c9c6b4', weed='#3f6152')
def ship(kind=0, sway=0, lit=True, fl=0, S=1.0):
    """a ghost ship from the days of sail, seen from the side and a little from behind. sway = roll in degrees, fl = the wind in the rags. kind 0 = three-masted galleon, 1 = two-masted brig"""
    s = scene(-20, 5, S); s.place(rz(sway * .5) @ rx(sway * .3), V(0, 0, 0)); m = Mats(**SHIP); L, D, B = (118, 40, 25) if kind == 0 else (88, 32, 20); q = lambda x: (x / L)
    s.group(3); g = s.g; n = 11      # the hull: rows of thick planks that swell in the middle and run together at the bow
    for r in range(6):
        t = r / 5; y0 = -14 + t * (D + 8); hw = B * (.5 + .5 * math.sin(math.pi * (.28 + .5 * t))); P = []
        for i in range(n): u = i / (n - 1) * 2 - 1; nar = (1 - max(0, u) ** 2.6 * .96) * (1 - max(0, -u) ** 4 * .35); P.append((u * L * (.80 + .17 * t), y0 + (u * u * 13 if u > 0 else u * u * 9) * t, hw * nar))
        for sd in (-1, 1): s.chain(m('hull'), [V(x, y, sd * z) for x, y, z in P], [4.6] * n)
    for i in range(12): u = i / 11 * 1.7 - .86; z = B * (1 - max(0, u) ** 2.6 * .9) * .84; s.cone(m('hull'), V(u * L * .9, 0, -z), V(u * L * .9, 0, z), 14, 14)
    s.tex.append(({g}, both(rows(1, 5.4, 2), mottle(9, 3, .32, .08, m('weed'), .30)))); top = D - 6
    s.group(1); ql = -L * .92; box(s, m('hull2'), ql, top - 2, -B * .74, ql + L * .5, top + 24, B * .74, 1); G2 = s.g; s.group(); [box(s, m('trim'), ql - 2, top + y, -B * .78, ql + L * .5 + 2, top + y + 2.4, B * .78, .4) for y in (4, 23)]      # the castle at the stern
    s.tex.append(({G2}, planks(5, 4))); s.group(); [box(s, m('lit' if lit and (k + fl) % 3 else 'dark'), ql + 6 + k * 11, top + 9, -B * .78 - .6, ql + 12 + k * 11, top + 18, -B * .7, .2) for k in range(int(L * .42 / 11))]
    s.group(); [box(s, m('trim'), x - 3.6, 9, -B - 5.6, x + 3.6, 16, -B - 1, .3) for x in np.linspace(-L * .42, L * .46, 6)]; s.group(); [box(s, m('dark'), x - 2.4, 10, -B - 6.6, x + 2.4, 15, -B - 2, .2) for x in np.linspace(-L * .42, L * .46, 6)]
    s.group(); [s.cone(m('iron'), V(x, 12.4, -B - 3), V(x, 13, -B - 12), 1.8, 1.5) for x in np.linspace(-L * .42, L * .46, 6)[::2]]
    s.group(); s.chain(m('trim'), [V(ql + L * .5, top + 4, -B * .98), V(0, top - 4, -B * 1.04), V(L * .5, top, -B * .86), V(L * .92, top + 12, -B * .2)], [1.5] * 4); s.group(); s.cone(m('mast'), V(L * .9, top + 10, 0), V(L * 1.36, top + 38, 0), 2.8, 1.2)
    s.group(.8); s.ell(m('bone'), V(L * .985, top + 3, 0), (5, 6, 4)); s.cone(m('bone'), V(L * .96, top - 2, 0), V(L * .9, top - 20, 0), 3.4, 1.4)      # what is left of the figurehead
    M_ = ((-L * .5, 118), (L * .06, 150), (L * .56, 116)) if kind == 0 else ((-L * .34, 110), (L * .34, 118))
    for j, (x, h) in enumerate(M_):
        broken = (kind == 0 and j == 2) or (kind == 1 and j == 0 and False); H_ = h * (.62 if broken else 1); s.group(); s.cone(m('mast'), V(x, top - 6, 0), V(x - 3, top + H_, 0), 3, 1.5); Y = [top + H_ * .40, top + H_ * .72] + ([] if broken else [top + H_ * .95])
        for k, y in enumerate(Y):
            w = (34, 27, 16)[k] * (1.1 if kind == 0 else .95); s.group(); s.cone(m('mast'), V(x - w, y + (2 if j % 2 else -2), -4), V(x + w, y - (2 if j % 2 else -2), -4), 1.5)
            if k == 2 or broken and k: continue
            hh = (Y[k] - (top + 12 if k == 0 else Y[k - 1] + 5)) * .92; nn = 9      # a sail in rags: strips of different length that belly in the wind
            s.group(.9); gs = s.g
            for c in range(nn):
                r = random.Random(j * 50 + k * 9 + c); a, b = -w + 2 * w * c / nn, -w + 2 * w * (c + 1) / nn; ln = hh * (1 if r.random() > .42 else r.uniform(.35, .8)); bl = lambda t: V(4 * math.sin(t * 3.1) + 1.4 * math.sin(fl * 1.57 + c + t * 3), 0, -7 * math.sin(t * 2.6))
                if r.random() < .10: continue
                for d in range(4): t0, t1 = d / 4, (d + 1) / 4; s.quad(m('sail'), V(x + a, y - 1 - ln * t0, -5) + bl(t0), V(x + b + .4, y - 1 - ln * t0, -5) + bl(t0), V(x + b + .4 - (0 if d < 3 else 2), y - 1 - ln * t1, -5) + bl(t1), V(x + a, y - 1 - ln * t1 + (0 if d < 3 else 4), -5) + bl(t1), .6)
            s.tex.append(({gs}, mottle(9, j * 5 + k, .34, .05)))
        if not broken: s.group(); [s.quad(m('flag'), V(x - 3 - 7 * f, top + h + 3 + 1.6 * math.sin(fl * 1.57 + f), 0), V(x - 3 - 7 * f, top + h - 8 + 1.6 * math.sin(fl * 1.57 + f), 0), V(x - 10 - 7 * f, top + h - 8 + 1.6 * math.sin(fl * 1.57 + f + 1), 0), V(x - 10 - 7 * f, top + h + 3 + 1.6 * math.sin(fl * 1.57 + f + 1), 0), .5) for f in range(3 if j != 1 else 4)]
        s.group(); [s.cone(m('rope'), V(x + d * 22, top - 2, sd * B * .8), V(x - 2, Y[1], 0), .55) for d in (-1, -.4, .4, 1) for sd in (-1,)]
    s.group(); [s.cone(m('rope'), V(*a), V(*b), .5) for a, b in (((L * 1.34, top + 36, 0), (M_[-1][0], top + M_[-1][1] * .6, 0)), ((M_[0][0], top + M_[0][1] * .95, 0), (ql, top + 26, 0)), ((M_[0][0], top + M_[0][1] * .95, 0), (M_[1][0], top + M_[1][1] * .7, 0)))]
    s.group(); s.cone(m('iron'), V(ql + 3, top + 24, -B * .5), V(ql + 3, top + 33, -B * .5), .9); s.group(); s.ell(m('lit' if lit else 'dark'), V(ql + 3, top + 36, -B * .5), (3, 3.8, 3)); return s, m
def pier(L=120, w=34, seed=1, broken=False):
    """a wooden jetty that runs away from the quay, out over the water"""
    rnd = random.Random(seed); s = scene(-14, 17); m = Mats(w='#6f5d54', d='#4c3f3e', rope='#94804f', iron='#4a4c5c', weed='#3f6152', lit=dict(c='#8affd0', flat=True)); n = int(L / 7)
    for i in range(n):
        if broken and i in (n - 2, n - 4) or rnd.random() < .05: continue
        z = i * 7; s.group(); s.box(m('w' if rnd.random() > .3 else 'd'), V(rnd.uniform(-1.5, 1.5), rnd.uniform(-.4, .4), z), (w / 2 + rnd.uniform(-1, 2.4), 1.4, 3.0), rz(rnd.uniform(-1.2, 1.2)), .3)
    for sd in (-1, 1):
        s.group(); s.cone(m('d'), V(sd * w * .42, -4, 0), V(sd * w * .42, -4, L - 6), 2.2)
        for k in range(int(L / 28) + 1): z = k * 28; H_ = rnd.uniform(14, 20); s.group(); s.cone(m('d'), V(sd * (w / 2 + 1), -26, z), V(sd * (w / 2 + 1), H_, z), 3.2, 3); s.ell(m('w'), V(sd * (w / 2 + 1), H_ + 1, z), (3.4, 1.4, 3.4)); s.group(); s.ring(m('rope'), V(sd * (w / 2 + 1), H_ - 4, z), V(0, 1, 0), 3.6, 1.1)
        s.group(); [s.chain(m('rope'), [V(sd * (w / 2 + 1), 13, k * 28), V(sd * (w / 2 + 1), 8, k * 28 + 14), V(sd * (w / 2 + 1), 13, k * 28 + 28)], [.9] * 3) for k in range(int(L / 28))]
    return s, m
def crate(seed=1, S=1.0, open_=False):
    s = scene(28, 9, S); m = Mats(w='#7d6650', d='#4f4038', dark='#15121b'); s.group(); g = s.g; box(s, m('w'), -13, 0, -12, 13, 24, 12, .4); s.tex.append(({g}, planks(6, seed))); s.group(); [box(s, m('d'), x - 1.8, 0, -13.2, x + 1.8, 24, -11, .3) for x in (-11, 11)]; [box(s, m('d'), -13, y - 1.8, -13.2, 13, y + 1.8, -11, .3) for y in (2, 22)]; [box(s, m('d'), 12, y - 1.8, -12, 14.2, y + 1.8, 12, .3) for y in (2, 22)]; s.group(); s.cone(m('d'), V(-10, 4, -12.8), V(10, 20, -12.8), 1.5); return s, m
def barrel(seed=1, lying=False, S=1.0, eyes=False):
    s = scene(24, 11, S); m = Mats(w='#7a5a42', iron='#565a6c', dark='#1a1420', top='#5a4434', eye=dict(c='#8affd0', flat=True)); R = rz(90) if lying else np.eye(3); o = V(0, 10, 0) if lying else V(0, 0, 0); q = lambda x, y, z: o + R @ V(x, y - (14 if lying else 0), z)
    s.group(1); g = s.g; s.cone(m('w'), q(0, 1, 0), q(0, 14, 0), 8.6, 10.6); s.cone(m('w'), q(0, 14, 0), q(0, 27, 0), 10.6, 8.6); s.box(m('w'), q(0, 38, 0), (22, 10, 22), R, op=1); s.box(m('w'), q(0, -10, 0), (22, 10, 22), R, op=1); s.group(); [s.ring(m('iron'), q(0, y, 0), R @ V(0, 1, 0), r, 1.1) for y, r in ((4, 9.9), (10, 10.9), (19, 10.9), (25, 9.9))]; s.group(); s.ell(m('top'), q(0, 28, 0), (7.6, .8, 7.6), R)
    s.tex.append(({g}, lambda p, n, mt: np.where(np.floor(np.arctan2(p[:, 2], p[:, 0]) * 3.2) % 2 == 0, 0, -1))); return s, m
def bollard(S=1.0, rope=True):
    s = scene(24, 12, S); m = Mats(i='#4c4e60', r='#94804f'); s.group(1); s.cone(m('i'), V(0, 0, 0), V(0, 13, 0), 6.4, 4.6); s.ell(m('i'), V(0, 15, 0), (7.6, 3.6, 7.6)); s.ell(m('i'), V(0, 0, 0), (8.6, 2, 8.6))
    if rope: s.group(); [s.ring(m('r'), V(0, y, 0), V(.06, 1, .1), 6.6, 1.4) for y in (5, 7.6, 10.2)]; s.chain(m('r'), [V(6, 8, -2), V(14, 3, -3), V(24, 1, 2), V(34, 1, 10)], [1.4] * 4)
    return s, m
def coil(S=1.0): s = scene(24, 14, S); m = Mats(r='#94804f'); s.group(.3); [s.ring(m('r'), V(0, 1.6 + k * 2.2, 0), V(.02 * k, 1, 0), 9 - k * .7, 1.7) for k in range(4)]; s.chain(m('r'), [V(8, 2, -4), V(16, 1.4, -8), V(24, 1.4, -6)], [1.4] * 3); return s, m
def oldanchor(S=1.0):
    s = scene(16, 7, S); m = Mats(i='#5a6070', rust='#7a4f3e', r='#94804f'); s.place(rz(16), V(0, 0, 0)); s.group(1); g = s.g; s.cone(m('i'), V(0, 2, 0), V(0, 54, 0), 2.8, 2.3); s.chain(m('i'), [V(-23, 17, 0), V(-17, 6, 0), V(0, 0, 0), V(17, 6, 0), V(23, 17, 0)], [2, 2.8, 3.4, 2.8, 2]); [s.tri(m('i'), V(x, 23, 0), V(x - 7, 13, 0), V(x + 7 , 13, 0), 1.6) for x in (-23, 23)]; s.group(); s.cone(m('i'), V(-14, 46, -3), V(14, 46, 3), 2); s.ring(m('i'), V(0, 60, 0), V(0, 0, 1), 5, 1.3); s.tex.append(({g}, mottle(5, 4, .3, .05, m('rust'), .4))); return s, m
def netrack(ph=0):
    """nets hung up to dry, long ago"""
    s = scene(18, 7); m = Mats(w='#5e4c48', n='#77806c', cork='#a8744a'); w = math.sin(ph * math.tau); s.group(); [s.cone(m('w'), V(x, -3, 0), V(x, 54, 0), 2.2) for x in (-38, 38)]; s.cone(m('w'), V(-44, 51, 0), V(44, 52, 0), 1.8); s.group(.2); f = lambda i, j: V(-34 + i * 8.5 + 1.5 * w * j / 5, 50 - j * 7.4 - 5 * math.sin(i / 8 * math.pi) * (j > 0), -2 - 2 * math.sin(i * .9 + j * .5) + w * j * .5)
    for i in range(9):
        for j in range(6):
            if (i * 7 + j * 3) % 11 == 0: continue
            if i < 8 and j < 5: s.cone(m('n'), f(i, j), f(i + 1, j + 1), .55); s.cone(m('n'), f(i + 1, j), f(i, j + 1), .55)
    s.group(); [s.ell(m('cork'), f(i, 0), (2, 2.4, 2)) for i in range(0, 9, 2)]; return s, m
def shiplamp(on=True, h=92):
    """a post on the quay with a ship's lantern; the light in it is not a flame any more"""
    s = scene(24); m = Mats(w='#5e4c48', iron='#4a4c5c', lit=dict(c='#a8ffdc' if on else '#34404a', flat=on), hot=dict(c='#f2fff6' if on else '#34404a', flat=on), rope='#94804f'); s.group(); s.cone(m('w'), V(0, -4, 0), V(0, h, 0), 3.4, 2.7); s.cone(m('w'), V(-4, h - 6, 0), V(24, h - 2, 0), 2); s.cone(m('w'), V(1, h - 26, 0), V(15, h - 5, 0), 1.5); s.group(); s.ring(m('rope'), V(0, h - 40, 0), V(0, 1, 0), 3.8, 1.3); s.ring(m('rope'), V(0, h - 37, 0), V(0, 1, 0), 3.8, 1.3)
    x, y = 20, h - 26; s.group(); s.cone(m('iron'), V(x, h - 3, 0), V(x, y + 15, 0), .7); s.cone(m('iron'), V(x, y + 11, 0), V(x, y + 16, 0), 6, 1.4); s.cone(m('iron'), V(x, y - 3, 0), V(x, y - 1, 0), 5.4); s.group(); s.ell(m('lit'), V(x, y + 5, 0), (4.6, 6, 4.6)); s.group(); s.ell(m('hot'), V(x, y + 4, -4), (2, 3, 1)); s.group(); [s.cone(m('iron'), V(x + a * 4.2, y - 2, b * 4.2), V(x + a * 4.2, y + 11, b * 4.2), .6) for a in (-1, 1) for b in (-1, 1)]; return s, m
def lighthouse(on=True):
    s = scene(24, 5); m = Mats(a='#8a8894', b='#6a3a40', dark='#1a1822', roof='#3a3a4c', lit=dict(c='#d8ffe8' if on else '#46505a', flat=True), stone='#4e4c5a'); s.group(); g = s.g; s.cone(m('a'), V(0, 0, 0), V(0, 104, 0), 17, 10); s.box(m('a'), V(0, 116, 0), (22, 11, 22), op=1); s.tex.append(({g}, lambda p, n, mt: np.where(np.floor((p[:, 1] + p[:, 0] * .3) / 21) % 2 == 0, m('b'), 0))); s.group(); s.cone(m('stone'), V(0, 105, 0), V(0, 108, 0), 13); s.box(m('stone'), V(0, 124, 0), (22, 14, 22), op=1); s.group(); s.cone(m('lit'), V(0, 112, 0), V(0, 122, 0), 6.4); s.group(); s.cone(m('roof'), V(0, 126, 0), V(0, 141, 0), 9.4, 1.2); s.group(); [s.ell(m('dark'), V(3, y, -14 + y * .06), (2.4, 4, 2)) for y in (28, 62, 90)]; s.group(2); [s.ell(m('stone'), V(x, -3, z), (15, 12, 12)) for x, z in ((-16, 0), (14, 4), (0, -8), (26, 2), (-28, 4))]; return s, m
def rockpile(seed):
    """cliffs on the horizon"""
    rnd = random.Random(seed); s = scene(20, 5); m = Mats(stone='#4e5a60', moss='#4d6248'); [rock(s, m, (x, 6, rnd.uniform(-6, 6)), rnd.uniform(16, 30), seed * 9 + i, 3, rnd.uniform(.7, 1.3)) for i, x in enumerate(range(-70, 80, 22))]; return s, m
def fishbone(seed=1):
    s = scene(24 + seed * 40 % 90, 34); m = Mats(b='#b4b8a8', hole='#1a1620'); s.group(); s.cone(m('b'), V(-9, 1, 0), V(9, 1, 0), .8); [s.cone(m('b'), V(x, 1, -4 + abs(x) * .3), V(x, 1, 4 - abs(x) * .3), .6) for x in (-6, -3, 0, 3)]; [s.cone(m('b'), V(-9, 1, 0), V(-13, 1, z), .9, .5) for z in (-3, 3)]; s.group(1); s.ell(m('b'), V(9, 1.6, 0), (4, 2.6, 3)); s.group(); s.ell(m('hole'), V(10, 3.4, -1), (1, 1, 1)); return fin(s, m, 44, 34, 22, 20)
def shell(seed=1): s = scene(seed * 37 % 90, 24); m = Mats(a=('#b49a90', '#a8b0a4', '#b48a7a')[seed % 3]); s.group(.3); [s.ell(m('a'), V(k * 1.5, 1.4, -abs(k) * .5), (1.1, 1.6 - abs(k) * .2, 3.2)) for k in (-2, -1, 0, 1, 2)]; return fin(s, m, 24, 20, 12, 12)
