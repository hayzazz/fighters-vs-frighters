"""The scenery of the Sinister Sector as 3D models (Blender): the crashed ship, the airfield behind the fence, the fence posts, signs and lamps. aliens3d.py renders them, sector.py puts them together.
1 unit = 1 pixel of the background, the foot of every piece at (0, 0, 0)."""
import math, random
from alienkit import *
import alienkit as K
from sector3d_info import PROPS, PCOL
def draw_ship(i):
    with at(Matrix.Scale(.46, 4)): ship_()
def ship_():
    rnd = random.Random(4)
    with at(TR(0, 62, 0) @ RZ(-19) @ RX(20)):
        k = lathe('hull', [(40, -36), (74, -33), (120, -20), (168, -7), (196, 0), (200, 4), (196, 8), (150, 20), (104, 32), (76, 41), (58, 46)], 72)
        paint(k, 'hull2', lambda x, y, z: (np.abs(np.mod(np.arctan2(z, x) * 180 / np.pi, 20) - 10) < .9) & (y > 9)); paint(k, 'hull3', lambda x, y, z: (np.hypot(x, z) > 112) & (np.hypot(x, z) < 120) & (y > 0)); paint(k, 'hull3', lambda x, y, z: (noise(x, y, z, .035, 2) > .62) & (y > 0))
        a = lambda x, z: np.arctan2(z, x) * 180 / np.pi; paint(k, 'hole', lambda x, y, z: (np.hypot((x - 96) / 44, (z - 92) / 30) + .16 * np.sin(x * .25) + .14 * np.sin(z * .4) < 1) & (y > 0)); paint(k, 'hole', lambda x, y, z: (np.hypot((x + 120) / 24, (z - 60) / 18) + .2 * np.sin(x * .4) < 1) & (y > 0))
        tube('hull2', [(200 * cos(t), 4, 200 * sin(t)) for t in range(0, 360, 6)], 7.5, soft=False, closed=True)
        for t in range(0, 360, 15): c = (186 * cos(t), 15.5, 186 * sin(t)); ball('lamp*' if rnd.random() > .45 else 'lampd', c, (6, 4.5, 6))
        lathe('hull2', [(80, 36), (80, 46), (72, 50), (60, 50)], 48); d = lathe('glassd', [(60, 46), (57, 62), (48, 76), (32, 87), (14, 92), (.1, 93)], 48); paint(d, 'hole', lambda x, y, z: (np.hypot((x - 24) / 17, (y - 70) / 13) + .2 * np.sin(x * .7) < 1) & (z > 0))
        for t in range(0, 360, 45): tube('hull2', [(r * cos(t), y, r * sin(t)) for r, y in ((62, 47), (59, 62), (50, 76), (34, 87), (12, 93))], 2.4)
        tube('hull2', [(-20, 92, 0), (-28, 128, 4), (-44, 150, 8)], [3, 2, 1]); ball('purple*', (-45, 152, 8), 4)
        for q in range(9): x, z = 96 + rnd.uniform(-34, 34), 92 + rnd.uniform(-20, 20); y = 17; tube('hull3' if q % 3 else 'purple*', [(x, y, z), (x + rnd.uniform(-12, 12), y + 10, z + 6), (x + rnd.uniform(-20, 20), y + 4, z + 14)], [2.4, 1.9, 1.1])
        for q in range(7): t = q * 52; spike('hull', (96 + 42 * cos(t), 18, 92 + 29 * sin(t)), (-.5 * cos(t), 1, .3), 15, 5)
        ball('fire*', (92, 15, 90), (16, 4, 10))
    for k in range(70):      # the earth it has thrown up
        x = -235 + 470 * k / 69 + rnd.uniform(-6, 6); h = 20 * math.exp(-((x - 120) / 90) ** 2) + 9 * math.exp(-((x + 90) / 130) ** 2); r = rnd.uniform(9, 19); ball('soil' if k % 3 else 'soil2', (x, h * rnd.uniform(.1, .8) - 7, 205 + rnd.uniform(-14, 14)), (r * 1.3, r * .7 + h * .35, r), rz=rnd.uniform(-24, 24), n=10)
def draw_smoke(i):
    with whole(), at(Matrix.Scale(.5, 4)):
        for k in range(15):
            t = (k + i / 8) / 15; r = (6 + 27 * t) * (1 if t < .74 else max(.04, (1 - t) / .26))
            for q in range(3): a = k * 2.4 + q * 2.1; ball('smokec' if t < .12 else 'smokea' if (k + q) % 3 else 'smokeb', (math.sin(t * 9) * 7 * t + 46 * t * t + r * .55 * math.cos(a), 6 + 196 * t + r * .3 * math.sin(a * 1.7), r * .5 * math.sin(a)), r * (.62 + .2 * math.sin(a * 3)), n=16)
def draw_hangar(i):
    n = 20; arch = [(82 * cos(t), 74 * sin(t)) for t in (180 * k / n for k in range(n + 1))]
    o = plate('roof', arch, 44); paint(o, 'wall2', lambda x, y, z: (np.mod(z + 44, 11) < 1.8) & (np.abs(z) < 42.5)); paint(o, 'wall', lambda x, y, z: z > 43)
    with at(TR(0, 0, 44.4)): box('dark', (0, 24, 0), (56, 24, .6), bev=0); box('window*', (-22, 23, .8), (14, 21, .4), bev=0); [box('wall2', (x, 24, 1.4), (1.2, 24, .9), bev=0) for x in (-56, -36, -8, 20, 38, 56)]; box('wall2', (0, 49, 1.4), (58, 1.6, 1.2), bev=0); box('signw', (0, 60, 1), (17, 5, .6), bev=.3); [box('dark', (x, 60, 1.8), (1.2, 3, .3), bev=0) for x in (-11, -6, 0, 7, 12)]; ball('red*', (0, 76, -2), 2.6)
def draw_tower(i):
    lathe('wall', [(15, 0), (13, 60), (12, 118)], 8, soft=False); [box('dark', (0, y, 12.5), (2.4, 4, 2), bev=.3) for y in (30, 62, 94)]; lathe('wall2', [(14, 116), (27, 130), (27, 134), (24, 134)], 8, soft=False); lathe('window*', [(23, 134), (27, 154), (26, 154)], 8, soft=False)
    for k in range(8): a = k * 45; tube('wall2', [(24.5 * cos(a), 133, 24.5 * sin(a)), (28 * cos(a), 155, 28 * sin(a))], 1.5)
    lathe('roof', [(31, 153), (31, 158), (18, 164), (6, 166)], 8, soft=False); tube('wall2', [(0, 164, 0), (0, 184, 0)], 1.2); tube('wall2', [(9, 163, 0), (9, 176, 0)], .9); ball('red*' if i == 0 else 'signr', (0, 185, 0), 3)
    with at(TR(0, 0, 0)): torus('wall2', (0, 137, 0), 31, .9, rx=90)
def draw_radar(i):
    [tube('wall2', [(13 * x, 0, 11 * z), (3 * x, 46, 3 * z)], 1.6) for x in (-1, 1) for z in (-1, 1)]; [tube('wall2', [(-9, y, 8), (9, y, 8)], 1.1) for y in (14, 28)]; cyl('wall', (0, 44, 0), (0, 53, 0), 6)
    with at(TR(0, 62, 0) @ RY(360 * i / 8) @ RZ(-62)): o = lathe('conc', [(.1, 0), (12, 2.4), (21, 7.4), (28, 15)], 28); o.modifiers.new('s', 'SOLIDIFY').thickness = 1.6; tube('wall2', [(0, 1, 0), (0, 22, 0)], 1.2); ball('red*', (0, 23, 0), 2.2); [tube('wall2', [(24 * cos(a), 12, 24 * sin(a)), (0, 22, 0)], .8) for a in (0, 120, 240)]
def draw_jet(i):
    m, d = 'jet', 'jet2'; tube(m, [(-52, 21, 0), (-30, 22, 0), (10, 22, 0), (42, 20, 0), (72, 17, 0), (84, 16, 0)], [7, 9, 9.4, 7.6, 3.4, .5]); ball('glassd', (36, 28, 0), (15, 5.4, 4.6)); cyl('hole', (-58, 21, 0), (-50, 21, 0), 6, 7)
    for z in (-1, 1): I.mesh(m, [(18, 21, 7 * z), (-26, 21, 7 * z), (-38, 20, 46 * z), (-26, 20, 46 * z), (18, 23, 7 * z), (-26, 23, 7 * z), (-38, 21, 46 * z), (-26, 21, 46 * z)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False); I.mesh(d, [(-34, 26, 5 * z), (-54, 26, 5 * z), (-66, 52, 13 * z), (-56, 52, 13 * z), (-34, 26, 6.6 * z), (-54, 26, 6.6 * z), (-66, 52, 14 * z), (-56, 52, 14 * z)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False); tube('wall2', [(-16, 16, 13 * z), (-16, 4, 13 * z)], 1.5); cyl('dark', (-16, 4, 11 * z), (-16, 4, 15 * z), 4.4)
    tube('wall2', [(46, 14, 0), (46, 4, 0)], 1.4); cyl('dark', (46, 3.6, -2), (46, 3.6, 2), 3.8); ball('red*', (-61, 53, 13.5), 1.6)
def draw_ufo(i):
    with at(RZ(5 * math.sin(math.tau * i / 6))):
        lathe('hull', [(8, -7), (20, -5), (34, -.6), (35, 1), (30, 3.4), (16, 7), (12, 8)], 40); lathe('lamp*', [(.1, -9), (5, -8.6), (8, -6.6)], 24); ball('glassd', (0, 8, 0), (11.5, 8.6, 11.5))
        for k in range(12): a = k * 30; ball('lamp*' if (k + i) % 3 == 0 else 'lampd', (28.5 * cos(a), 3.8, 28.5 * sin(a)), 2.3)
def draw_post(i): cyl('post', (0, -4), (0, 97), 2.1); tube('post', [(0, 96, 0), (-9, 110, 0)], 1.6); ball('post', (0, 97.5, 0), 2.6); [cyl('hull3', (0, y - 1), (0, y + 1), 2.7) for y in (12, 50, 88)]
def draw_board(i):
    w, h = ((40, 19), (40, 25), (33, 17), (18, 18))[i]; c = ('signw', 'signy', 'signw', 'signy')[i]; r = (2, -4, 5, 0)[i]
    with at(RZ(r)):
        if i == 3: plate('dark', [(0, 21), (-22, -16), (22, -16)], 1.2); plate(c, [(0, 17), (-18, -14), (18, -14)], 1.2, z=1)
        else: plate('signr' if i != 1 else 'dark', I.rrect(w, h, 2.5), 1.3); plate(c, I.rrect(w - 2.4, h - 2.4, 1.5), 1.3, z=1); [ball('hull3', (sx * (w - 5), sy * (h - 5), 2.6), 1.1) for sx in (-1, 1) for sy in (-1, 1)]
def draw_flood(i):
    cyl('post', (0, 0), (0, 158), 2.8, 2); box('wall2', (0, 3, 0), (5, 4, 5)); tube('post', [(-15, 158, 0), (15, 158, 0)], 1.8); [tube('post', [(-3, y, 0), (3, y, 0)], .8) for y in range(14, 150, 9)]
    for x in (-13, 0, 13):
        with at(TR(x, 163, 3) @ RX(22)): box('wall2', (0, 0, 0), (5.4, 5, 3.4), bev=1); box('white*' if i == 0 else 'lampd', (0, 0, 3.4), (4, 3.7, .7), bev=.3)
def draw_rock(i):
    rnd = random.Random(20 + i)
    for k in range(1 + i % 3): from_aliens_clod(rnd, 'stone' if (k + i) % 2 else 'stone2', (k * 8 - 5 * (i % 3), 2, k * 4), rnd.uniform(4, 7.5))
def draw_wreck(i):
    if i == 0: I.mesh('hull', [(-16, 1, 0), (-4, 9, -5), (14, 5, 0), (10, 1, 9), (-9, 1, 8), (0, -2, 0)], [(0, 1, 4), (1, 2, 3), (1, 3, 4), (0, 4, 5), (4, 3, 5), (3, 2, 5), (2, 1, 5), (1, 0, 5)], False); ball('lamp*', (2, 6, 5), 1.8)
    if i == 1: torus('hull2', (0, 2, 0), 9, 2.4, rx=78); ball('lampd', (0, 3, 0), (5, 2.4, 5))
    if i == 2: tube('hull3', [(-15, 1, 0), (-4, 5, 2), (7, 2, 3), (16, 6, 0)], [2.6, 2.4, 2, 1]); ball('purple*', (17, 6.5, 0), 2)
    if i == 3: cyl('signy', (-7, 4, 3), (9, 4, -1), 4.6); cyl('dark', (-3.5, 4, 2.1), (-1, 4, 1.5), 4.9); cyl('dark', (4, 4, .2), (6, 4, -.3), 4.9)
def draw_scrub(i):
    rnd = random.Random(i)
    for k in range(13): a = rnd.uniform(25, 155); L = rnd.uniform(9, 19); tube('scrub' if k % 2 else 'scrub2', [(rnd.uniform(-4, 4), 0, rnd.uniform(-3, 3)), (L * .5 * cos(a), L * .6 * sin(a), 0), (L * cos(a) * 1.2, L * sin(a), rnd.uniform(-3, 3))], [1.5, 1.2, .5])
def from_aliens_clod(rnd, m, c, r):
    import __main__; __main__.clod(rnd, m, c, r)
