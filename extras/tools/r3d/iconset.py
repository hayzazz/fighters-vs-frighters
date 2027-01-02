"""Every icon of a perk, stat upgrade and skill, made the same way: flat shapes shaded with the five-tone ramps of the game (core.shade_ramp), one light from the
top left, a 1 px dark outline, on a tile whose colour says whose icon it is. fx3d.py puts them on the sheet perk_icons.
    python3 extras/tools/r3d/iconset.py /tmp/a.png      all of them on one picture"""
import math
import cv2
import numpy as np
from PIL import Image, ImageDraw
from core import shade_ramp
from skillicons import *
EDGE_ = np.array((24, 18, 32, 255), np.uint8)
C.update(crimson='#a8182c', dteal='#1f5a50', lgreen='#80ec98', cream='#f2e6d6', brown='#7a4a2a', lgrey='#aeb8c6', navy='#2a4a9a', violet='#6420a8', lilac='#c890ff', amber='#d88a1c', tan='#c4a070', olive='#6c7a34')

# ---------------------------------------------------------------- shapes (about 20 in every direction round 0, 0)
def oval(x, y, rx, ry=None, c='grey'): return (circ(x, y, rx, ry), c)
def poly(c, *p): return (list(p), c)
def ln(x0, y0, x1, y1, w, c, w2=None): return (line(x0, y0, x1, y1, w, w2), c)
def hand(c, x=0, y=0, s=1.0, nail=None):
    P = lambda q: [(x + a * s, y + b * s) for a, b in q]
    out = [(P(line(fx, 2, tx, ty, 6, 5)), c) for fx, tx, ty in ((-6, -11, -14), (-2, -3, -19), (3, 5, -18), (7, 12, -12))] + [(P(line(-7, 10, -18, 0, 7, 5)), c), (P([(-10, 0), (10, -1), (10, 12), (5, 19), (-7, 19), (-11, 10)]), c)]
    return out + ([(P(circ(tx, ty - 1, 2.4)), nail) for tx, ty in ((-11, -14), (-3, -19), (5, -18), (12, -12), (-18, 0))] if nail else [])
def pumpkin(): return [oval(-9, 4, 9, 13, 'orange'), oval(9, 4, 9, 13, 'orange'), oval(0, 4, 10, 15, 'orange'), ln(0, -10, 3, -19, 5, 'dgreen'), poly('yellow', (-10, -1), (-5, -7), (-3, 0)), poly('yellow', (10, -1), (5, -7), (3, 0)), poly('yellow', (-11, 7), (-6, 10), (-2, 7), (2, 11), (6, 7), (11, 7), (6, 15), (-6, 15))]
def pawprint(c='tan'): return paw(c)
def wolfhead(c='fur', d='dfur', e='yellow'): return wolf(c, d, e)
def frost(c='ice'): return [(line(-20 * math.sin(a), 20 * math.cos(a), 20 * math.sin(a), -20 * math.cos(a), 4), c) for a in (0, math.pi / 3, -math.pi / 3)] + [(line(*[v for v in (13 * math.sin(a), -13 * math.cos(a), 19 * math.sin(a + d), -19 * math.cos(a + d))], 2.6), c) for a in [k * math.pi / 3 for k in range(6)] for d in (-.38, .38)] + [oval(0, 0, 5, 5, 'lblue')]
def swirl(c='lblue'): return [(band(0, 0, 16, 5, -90, 180, 4), c), (band(0, 2, 10, 4, 180, 420, 2.5), c), oval(1, 1, 3.5, 3.5, 'white')]
def hourglass(): return [ln(-13, -18, 13, -18, 6, 'gold'), ln(-13, 18, 13, 18, 6, 'gold'), poly('glass', (-10, -15), (10, -15), (2, 0), (10, 15), (-10, 15), (-2, 0)), poly('sand', (-6, -9), (6, -9), (0, -1)), poly('sand', (-9, 14), (0, 4), (9, 14)), ln(0, 0, 0, 7, 2, 'sand')]
def gem(c='red', h='pink'): return [poly(c, (0, -20), (12, -8), (10, 10), (0, 20), (-10, 10), (-12, -8)), poly(h, (0, -20), (-12, -8), (-5, -5), (0, -12)), poly('dred' if c == 'red' else 'blue', (12, -8), (10, 10), (0, 20), (4, 2), (5, -5))]
def tentacle(x, y, s=1, c='teal'): return [(band(x + 6 * s, y, 11, 9, 180, 330, 2) if s > 0 else band(x - 6, y, 11, 2, 210, 360, 9), c), ln(x - 5 * s, y, x - 3 * s, y + 18, 9, c, 12)] + [oval(x - 4 * s, y + k, 1.8, 1.8, 'lgreen') for k in (2, 9)]
def arm(pts, w, c='teal'):
    """a tentacle: one tapering limb through the points, with suckers along the inside"""
    n = len(pts) - 1; W_ = [w + (2 - w) * i / n for i in range(n + 1)]
    L_, R_ = [], []
    for i, (x, y) in enumerate(pts):
        ax, ay = pts[max(0, i - 1)]; bx, by = pts[min(n, i + 1)]; d = math.hypot(bx - ax, by - ay) or 1; nx, ny = -(by - ay) / d, (bx - ax) / d
        L_.append((x + nx * W_[i] / 2, y + ny * W_[i] / 2)); R_.append((x - nx * W_[i] / 2, y - ny * W_[i] / 2))
    return [(L_ + R_[::-1], c)] + [oval(x, y, 1.7, 1.7, 'lgreen') for x, y in pts[1:-2:2]]
def webfoot(): return [oval(0, 16, 21, 6, 'navy'), oval(0, 16, 14, 3.4, 'blue'), poly('dteal', (-6, -20), (7, -20), (6, -5), (19, 10), (9, 8), (2, 14), (-7, 8), (-18, 11), (-6, -5)), ln(0, -4, 16, 9, 4, 'green', 2), ln(0, -4, 2, 12, 4, 'green', 2), ln(0, -4, -15, 10, 4, 'green', 2), ln(0, -19, 0, -5, 7, 'green'), oval(16, 9, 4, 3.6, 'lgreen'), oval(2, 12, 4, 3.6, 'lgreen'), oval(-15, 10, 4, 3.6, 'lgreen')]
def frog(): return [oval(0, 6, 15, 11, 'green'), oval(-8, -6, 6, 6, 'green'), oval(8, -6, 6, 6, 'green'), oval(-8, -6, 2.6, 3, 'black'), oval(8, -6, 2.6, 3, 'black'), ln(-9, 7, 9, 7, 2, 'black'), oval(0, 13, 7, 4, 'lgreen')]
def bell(): return [(band(0, -15, 4, 3, 0, 360), 'gold'), poly('gold', (-5, -13), (5, -13), (10, -6), (11, 6), (17, 13), (-17, 13), (-11, 6), (-10, -6)), ln(-18, 14, 18, 14, 5, 'dgold'), oval(0, 19, 4, 3, 'dgrey'), ln(-6, -8, -7, 5, 2, 'yellow')]
def shoe(c='steel'): return [(band(0, 0, 13, 8, 140, 400), c)] + [oval(13 * math.cos(math.radians(a)), 13 * math.sin(math.radians(a)), 1.6, 1.6, 'black') for a in (165, 220, 270, 320, 375)]
def angelwing(c='white', d='lgrey', x=0, y=0, s=1.0):
    P = lambda q: [(x + a * s, y + b * s) for a, b in q]
    return [(P([(-18, 8), (-14, -8), (-2, -17), (18, -20), (15, -12), (19, -10), (12, -4), (16, -1), (8, 4), (11, 8), (2, 10), (3, 15), (-8, 13)]), c), (P(line(-12, 3, 12, -14, 1.6)), d), (P(line(-9, 7, 9, -3, 1.6)), d), (P(line(-8, 10, 3, 7, 1.6)), d)]
def demonwing(c='dred', d='red'): return [poly(c, (-18, 14), (-14, -10), (2, -18), (20, -16), (13, -8), (17, 2), (8, 0), (9, 12), (0, 8), (-4, 18), (-9, 10)), ln(-16, 12, -12, -9, 3, d), ln(-12, -9, 18, -15, 3, d), ln(-12, -9, 15, 1, 2.2, d), ln(-12, -9, 7, 11, 2.2, d), ln(-12, -9, -4, 17, 2.2, d)]
def lips(): return [poly('red', (-19, -8), (-9, -16), (0, -11), (9, -16), (19, -8), (11, -2), (0, -4), (-11, -2)), poly('white', (-11, -4), (-4, -4), (-8, 11)), poly('white', (4, -4), (11, -4), (8, 11)), (circ(8, 16, 3.4, 4.4), 'red')]
def cube(): return [poly('dpurple', (0, -17), (16, -8), (0, 1), (-16, -8)), poly('black', (-16, -8), (0, 1), (0, 19), (-16, 10)), poly('dgrey', (16, -8), (0, 1), (0, 19), (16, 10))] + [oval(x, y, 3.6, 3.6, 'purple') for x, y in ((0, -17), (-16, -8), (16, -8), (0, 1), (-16, 10), (16, 10), (0, 19))]
def mirrorshape(): return [oval(2, -6, 12, 14, 'steel'), oval(2, -6, 8, 10, 'glass'), ln(-2, 6, -8, 19, 6, 'steel'), ln(-1, -10, 4, -14, 2.6, 'white')]
def doll(): return [ln(0, 12, 0, 21, 4, 'wood'), ln(-18, -1, 18, -1, 6, 'sand'), poly('sand', (-9, -3), (9, -3), (13, 16), (-13, 16)), oval(0, -11, 9, 9, 'sand'), ln(-8, -3, 8, -3, 4, 'crimson'), ln(-6, -14, -2, -10, 2, 'black'), ln(-2, -14, -6, -10, 2, 'black'), ln(2, -14, 6, -10, 2, 'black'), ln(6, -14, 2, -10, 2, 'black')]
def puppet(): return [oval(0, -2, 13, 15, 'skin'), poly('dwood', (-14, -3), (-12, -16), (0, -20), (13, -15), (14, -4), (6, -11), (-5, -10)), oval(-5, -3, 3.4, 4, 'white'), oval(5, -3, 3.4, 4, 'white'), oval(-4.4, -2.6, 1.8, 2.2, 'black'), oval(5.6, -2.6, 1.8, 2.2, 'black'), ln(-6, 6, 6, 6, 3, 'crimson'), ln(-4, 8, -4, 13, 1.6, 'dwood'), ln(4, 8, 4, 13, 1.6, 'dwood'), poly('crimson', (-9, 14), (0, 17), (9, 14), (6, 20), (0, 18), (-6, 20))]
def pentacle(): return [oval(0, 0, 19, 19, 'purple'), oval(0, 0, 15, 15, 'dpurple')] + [ln(14 * math.sin(a * .8 * math.pi), -14 * math.cos(a * .8 * math.pi), 14 * math.sin((a + 1) * .8 * math.pi), -14 * math.cos((a + 1) * .8 * math.pi), 2.4, 'lilac') for a in range(5)]
def straightjacket(): return [poly('lgrey', (-9, -16), (9, -16), (19, -6), (14, 2), (10, -2), (11, 18), (-11, 18), (-10, -2), (-14, 2), (-19, -6)), poly('white', (-6, -16), (0, -8), (6, -16)), ln(0, -8, 0, 17, 2.4, 'gold'), ln(-10, 12, 10, 12, 4, 'wood')]
def hat(c='black'): return [oval(0, -2, 11, 12, c), ln(-18, 5, 18, 5, 6, c), ln(-11, 1, 11, 1, 4, 'crimson')]
def target(c='red'): return [oval(0, 0, 18, 18, c), oval(0, 0, 13, 13, 'white'), oval(0, 0, 8, 8, c), oval(0, 0, 3, 3, 'white')]
def hood(c='dpurple', e='lblue'): return [poly(c, (0, -20), (12, -12), (16, 3), (13, 19), (-13, 19), (-16, 3), (-12, -12)), oval(0, -1, 9, 11, 'black'), oval(-4, -2, 2.4, 1.8, e), oval(4, -2, 2.4, 1.8, e)]
def gargoyle(): return [poly('grey', (-12, -6), (-20, -19), (-5, -13)), poly('grey', (12, -6), (20, -19), (5, -13)), poly('lgrey', (-13, -8), (0, -14), (13, -8), (11, 10), (0, 19), (-11, 10)), ln(-10, -6, 10, -6, 4, 'grey'), poly('red', (-9, -3), (-2, 0), (-7, 2)), poly('red', (9, -3), (2, 0), (7, 2)), ln(-6, 10, 6, 10, 3, 'dgrey'), poly('white', (-5, 10), (-3, 15), (-1, 10)), poly('white', (5, 10), (3, 15), (1, 10))]
def witchface(): return [poly('dpurple', (-19, -6), (0, -22), (6, -15), (13, -19), (10, -9), (19, -6)), oval(0, 4, 11, 12, 'olive'), ln(-19, -6, 19, -6, 4, 'dpurple'), oval(-4.4, 0, 2.4, 2, 'red'), oval(4.4, 0, 2.4, 2, 'red'), poly('olive', (-2, 2), (5, 9), (0, 9)), ln(-6, 12, 5, 11, 2, 'black')]
def fishfoot(): return [poly('dteal', (-6, -20), (6, -20), (5, 0), (18, 12), (12, 11), (10, 19), (3, 13), (-2, 20), (-6, 12), (-14, 14), (-8, 2)), ln(0, -2, 10, 13, 2, 'teal'), ln(0, -2, -2, 14, 2, 'teal'), ln(-2, -2, -10, 11, 2, 'teal'), ln(-2, -15, -2, -6, 3, 'teal')]
def mask(): return [oval(0, 0, 18, 15, 'black'), poly('skin', (-13, -5), (13, -5), (13, 2), (-13, 2)), oval(-6, -1.6, 2.8, 2, 'black'), oval(6, -1.6, 2.8, 2, 'black'), ln(-17, -9, 17, -9, 5, 'crimson'), poly('crimson', (15, -10), (23, -14), (20, -6))]
def jester(c='red'): return [oval(0, 2, 16, 16, 'black'), oval(-6, 0, 5, 4, c), oval(6, 0, 5, 4, c), oval(-6, 0, 2, 1.8, 'white'), oval(6, 0, 2, 1.8, 'white'), ln(-7, 10, 7, 10, 3, c)]
def cape(c='crimson'): return [poly(c, (-8, -17), (8, -17), (18, 16), (9, 12), (4, 19), (0, 13), (-4, 19), (-9, 12), (-18, 16)), ln(-9, -16, 9, -16, 5, 'gold'), ln(-3, -12, -8, 10, 2, 'dred'), ln(3, -12, 8, 10, 2, 'dred')]
def breastplate(): return [poly('steel', (-17, -14), (-7, -18), (0, -14), (7, -18), (17, -14), (14, -3), (10, 0), (10, 13), (0, 19), (-10, 13), (-10, 0), (-14, -3)), ln(-7, -17, 0, -12, 2.4, 'gold'), ln(7, -17, 0, -12, 2.4, 'gold'), ln(0, -12, 0, 17, 2, 'dsteel'), ln(-10, 10, 10, 10, 3, 'gold')]
def wingboot(): return [*angelwing('white', 'lgrey', -10, -6, .62), poly('wood', (-3, -17), (9, -17), (9, 1), (18, 7), (19, 14), (-3, 14)), ln(-4, 16, 20, 16, 4, 'dwood'), ln(-4, -16, 10, -16, 4, 'gold')]
def drake(): return [poly('dred', (-2, -2), (-18, -16), (-14, -6), (-19, -2), (-11, 1), (-13, 8)), oval(-1, 8, 9, 10, 'red'), oval(7, -7, 9, 8, 'red'), poly('red', (10, -8), (21, -5), (19, 1), (9, 0)), poly('gold', (2, -13), (3, -21), (7, -14)), poly('gold', (9, -14), (13, -21), (13, -12)), oval(9, -8, 2, 2.2, 'yellow'), oval(1, 11, 5, 6, 'sand'), ln(-6, 14, -18, 17, 5, 'red', 1)]
def trio(c0='orange', c1='green', c2='blue'): return [(band(0, 2, 14, 2.4, 0, 360), 'dgrey'), oval(0, -12, 7, 7, c0), oval(-12, 9, 7, 7, c1), oval(12, 9, 7, 7, c2)]
def chalice(): return [poly('gold', (-14, -15), (14, -15), (10, -1), (4, 3), (-4, 3), (-10, -1)), ln(0, 2, 0, 13, 5, 'gold'), ln(-10, 16, 10, 16, 5, 'gold'), oval(0, -15, 13, 3.4, 'red'), (circ(9, -2, 2.6, 5), 'red')]
def weight(): return [(band(0, -11, 5, 3.4, 0, 360), 'dsteel'), oval(0, 5, 14, 14, 'dgrey'), ln(-7, 0, -3, -5, 3, 'lgrey')]
def comb(): return [oval(x, y, 5.6, 5.6, 'crimson') for y, xs in ((-12, (-10, 0, 10)), (-3, (-15, -5, 5, 15)), (6, (-10, 0, 10)), (15, (-5, 5))) for x in xs]

# ---------------------------------------------------------------- the icons: a list of (shape, x, y, size, turn), as in skillicons.I
def one(*shapes, s=1.0): return [([p for p in shapes], 24, 24, s, 0)]
S = lambda sh, x=24, y=24, s=1.0, r=0: (sh, x, y, s, r)
N = {
    'hp': [S(heart(), 23, 23, 1.1), S(plus('white'), 35, 34, .85)], 'dmg': [S(sword(), 24, 24, 1.05, 45)], 'dur': [S(hourglass())], 'energy': [S([poly('lblue', (0, -21), (7, -9), (6, 14), (0, 20), (-6, 14), (-7, -9)), poly('ice', (0, -21), (-7, -9), (-6, 14), (-2, 12), (-2, -8))], 21, 24), S([poly('blue', (0, -12), (5, -4), (4, 12), (-4, 12), (-5, -4))], 35, 29), S(plus('white'), 36, 13, .55)],
    'dr': [S(breastplate(), 24, 24, 1.08)],
    'boots': [S(wingboot())], 'flame': [S(flame())], 'thunder': [S(zap())], 'heal': [S([ln(0, -17, 0, 17, 12, 'green'), ln(-17, 0, 17, 0, 12, 'green')]), S([oval(0, 0, 2.6, 2.6, 'white')], 38, 12), S([oval(0, 0, 1.8, 1.8, 'white')], 11, 37)],
    'flameA': [S(flame(), 11, 28, .65, -12), S(flame(), 37, 28, .65, 12), S(flame(), 24, 23, .95)], 'guard': [S(shield()), S(cross('white'), 24, 23, .62)], 'thorns': [S([(band(0, 0, 13, 5, 0, 360), 'dgreen')] + [(line(13 * math.cos(a), 13 * math.sin(a), 22 * math.cos(a + .25), 22 * math.sin(a + .25), 5, 1), 'sand') for a in [k * math.pi / 4 for k in range(8)]]), S([oval(0, 0, 7, 7, 'crimson'), oval(0, 0, 3, 3, 'red')], 14, 33)],
    'dog': [S(pawprint())], 'demon': [S(demonwing())], 'angel': [S(angelwing('cream', 'tan'))], 'celestial': [S(angelwing('lblue', 'blue')), S(plus('white'), 38, 35, .5)],
    'necro': [S(book('black', 'dpurple')), S(eye('purple'), 22, 23, .52)], 'ankh': [S([(band(0, -10, 8, 6, 0, 360), 'gold'), ln(0, -3, 0, 20, 7, 'gold', 10), ln(-15, 0, 15, 0, 7, 'gold'), oval(0, 0, 3.4, 3.4, 'teal')])], 'spirit': [S([oval(0, 0, 13, 13, 'blue'), oval(-3, -3, 7, 7, 'lblue'), oval(-5, -6, 3, 3, 'white')]), S([(band(0, 0, 19, 4, 20, 140, 1), 'lblue'), (band(0, 0, 19, 4, 200, 320, 1), 'lblue')])],
    'vamp': [S(lips())], 'icy': [S(frost())], 'drake': [S(drake())], 'shroud': [S(hood())], 'agility': [S(claws('gold'), 24, 24, 1, 15), S([(band(0, 0, 18, 1, 100, 250, 4), 'white')], 24, 24)], 'effic': [S(drop('lblue'), 24, 25, .85)] + [S([ln(0, -17, 0, -22, 3.4, 'white')], 24, 25, 1, a) for a in (-70, -35, 35, 70)],
    'hammer': [S([ln(0, -4, 0, 21, 6, 'wood'), poly('steel', (-16, -17), (16, -17), (16, -1), (-16, -1)), ln(-16, -17, -16, -1, 5, 'gold'), ln(16, -17, 16, -1, 5, 'gold'), ln(0, -14, 0, -4, 3, 'gold'), ln(-5, -9, 5, -9, 3, 'gold')], 24, 24, 1, 30)],
    'berserk': [S([oval(0, 0, 17, 18, 'dred'), poly('black', (-14, -9), (14, -9), (12, 4), (-12, 4)), oval(-6, -2, 4, 2.6, 'red'), oval(6, -2, 4, 2.6, 'red'), ln(-8, 10, 8, 10, 3, 'black'), ln(-14, -12, -3, -6, 3, 'black'), ln(14, -12, 3, -6, 3, 'black')])], 'gravebell': [S(bell())], 'evade': [S(mask())],
    'mecheye': [S([oval(0, 0, 19, 19, 'dsteel'), oval(0, 0, 14, 14, 'steel'), oval(0, 0, 10, 10, 'navy'), oval(0, 0, 6, 6, 'lblue'), oval(-2, -2, 2.2, 2.2, 'white')] + [oval(16.5 * math.cos(a), 16.5 * math.sin(a), 1.8, 1.8, 'gold') for a in [k * math.pi / 3 for k in range(6)]])],
    'poison': [S(hand('green'), 23, 24), S(drop('lgreen'), 38, 36, .45)], 'monhand': [S(hand('olive', nail='black'), 24, 24, 1, -55), S([ln(-4, -3, 4, 3, 2, 'black')], 27, 28)], 'hex': [S(witchface())], 'ventdoll': [S(puppet())], 'stone': [S(gem())], 'dream': [S(tentacle(-9, 2, -1), 24, 24), S(tentacle(9, 2, 1), 24, 24), S(eye('yellow'), 24, 18, .78)],
    'kraken': [S(arm([(-8, 20), (-10, 10), (-16, 2), (-18, -7), (-13, -13), (-7, -10)], 10)), S(arm([(9, 20), (10, 10), (16, 3), (19, -5), (16, -11), (11, -10)], 10)), S(arm([(0, 21), (2, 9), (-3, -1), (-2, -11), (4, -18), (10, -17)], 12))], 'helper': [S(pumpkin())], 'blessing': [S(zap('lblue'), 9, 22, .75, 20), S(zap('lblue'), 39, 26, .75, 20), S(fist('skin', 'navy'), 24, 24, .95)], 'mirror': [S(mirrorshape())], 'magicskin': [S([oval(0, -11, 10, 10, 'lblue'), poly('lblue', (-15, 2), (-9, -2), (9, -2), (15, 2), (13, 20), (-13, 20)), oval(0, -11, 6.4, 6.4, 'navy'), poly('navy', (-11, 4), (11, 4), (9, 17), (-9, 17))])], 'decoy': [S(doll())], 'emp': [S(cube()), S(zap('lilac'), 39, 11, .4)],
    'stoneform': [S(gargoyle())], 'deathtouch': [S(hand('bone'), 24, 25, 1), S(skull('black'), 24, 30, .42)], 'frenzy': [S(flame('dred', 'red', 'orange'), 24, 23, 1.1), S(skull(), 24, 30, .6)], 'lurkfeet': [S(webfoot(), 24, 23)],
    'clear': [S(swirl())], 'wolf': [S(wolfhead())], 'restore': [S(heart(), 24, 23, .95), S([(band(0, 0, 19, 4, 35, 145, 2), 'gold')], 24, 25), S(cross('gold'), 24, 22, .45)], 'crit': [S(target(), 24, 24, .95), S(shuriken('steel', .35), 28, 20, .75)], 'hellfire': [S(flame(), 24, 19, .9), S(skull(), 24, 30, .8)], 'taste': [S(drop(), 24, 26, .9), S(drop(), 9, 16, .45, -20), S(drop(), 39, 16, .45, 20)],
    'anchor2': [S(anchor('gold'), 24, 25, 1.05), S([(band(0, 0, 5, 3, 0, 360), 'steel')], 11, 14), S([(band(0, 0, 5, 3, 0, 360), 'steel')], 37, 14)], 'shock': [S(zap('lblue'), 24, 24, 1.1), S([ln(-4, -2, 4, 2, 3, 'yellow')], 9, 14), S([ln(-4, 2, 4, -2, 3, 'yellow')], 39, 33), S([ln(-3, -4, 3, 4, 3, 'yellow')], 38, 11)],
    'lasting': [S(flask('green'), 18, 23, .9, -8), S([oval(0, 0, 12, 12, 'gold'), oval(0, 0, 8.4, 8.4, 'white'), ln(0, 1, 0, -7, 3.4, 'black'), ln(-1, 0, 7, 0, 3.4, 'black')], 33, 33, .95)], 'chain': [S(hoe(), 24, 23, 1, 40), S(rope(), 22, 30, .68)],
    'blade': [S(sword(), 24, 24, 1, 45), S(sword(), 24, 24, 1, -45)], 'mastery': [S([ln(0, -12, 0, 21, 7, 'wood'), (band(0, 6, 19, 5, 225, 315, 5), 'steel'), ln(-13, -7, 0, 2, 1.6, 'white'), ln(13, -7, 0, 2, 1.6, 'white'), ln(0, -20, 0, 2, 2.6, 'sand'), poly('steel', (-4, -14), (0, -22), (4, -14))], 24, 25, 1.05, 45)],
    'riposte': [S(shield(), 19, 26, .9), S(rapier(), 29, 21, 1, 45)], 'pointblank': [S(target(), 22, 25, .9), S(bullet(), 33, 16, .85, -135)], 'ricochet': [S([ln(-18, 16, 18, 16, 6, 'dsteel')]), S([oval(x, y, 2.2, 2.2, 'lgrey') for x, y in ((-15, -13), (-10, -6), (-5, 1))]), S(boom('orange', 'yellow'), 23, 36, .45), S(bullet(), 33, 20, .9, 45)],
    'demolition': [S([ln(x, -6, x, 17, 9, 'crimson') for x in (-9, 0, 9)] + [ln(-14, 5, 14, 5, 5, 'sand'), (band(8, -8, 8, 2.4, 180, 290), 'dgrey')], 22, 26), S(boom(), 35, 11, .52)], 'battlemage': [S(staff(), 30, 24, .95, 35), S(sword('lblue', 'blue'), 20, 25, .95, -35)], 'weaver': [S(trio())],
    'sharpclaws': [S(claw(), 24, 25)], 'fullmoon': [S([oval(0, 0, 18, 18, 'cream'), oval(-7, -5, 4, 4, 'tan'), oval(6, 7, 5, 5, 'tan'), oval(8, -8, 2.6, 2.6, 'tan')]), S(claws('crimson'), 24, 24, 1.05, 30)], 'lonewolf': [S([oval(0, 0, 20, 20, 'lblue'), oval(0, 0, 16, 16, 'ice')]), S(wolfhead('dgrey', 'black', 'yellow'), 24, 26, .85)],
    'judgement': [S(boom('dred', 'orange'), 24, 24, 1.1), S(cross(), 24, 24, .95)], 'guardangel': [S(angelwing(), 12, 22, .65, 0), S([(p, c) for p, c in angelwing()], 24, 22, 0.01), S([oval(0, -9, 6, 6, 'skin'), poly('white', (-6, -2), (6, -2), (11, 19), (-11, 19)), (band(0, -18, 6, 2.6, 0, 360), 'gold'), ln(0, 2, 0, 12, 3, 'gold'), ln(-4, 5, 4, 5, 3, 'gold')]), S([([(-a, b) for a, b in p], c) for p, c in angelwing()], 11, 22, .6), S(angelwing(), 37, 22, .6)],
    'shadowdance': [S([oval(-9, 9, 9, 9, 'dpurple'), oval(4, 12, 8, 8, 'dpurple'), oval(-2, 2, 8, 8, 'dpurple')], 22, 25), S(kunai(), 29, 19, .95, 45)], 'bounceknife': [S([ln(-18, 12, -6, 0, 3, 'yellow'), ln(-6, 0, 2, 15, 3, 'yellow')], 24, 24), S(kunai(), 31, 19, .95, 40)],
    'scales': [S(comb(), 24, 24)], 'moltencore': [S([oval(0, 10, 19, 9, 'dwood'), oval(0, 9, 13, 5.4, 'lava')]), S(flame(), 24, 19, .85)],
    'vthrall': [S(coffin(), 24, 24), S(drop(), 36, 35, .45)], 'bloodpact': [S(chalice())], 'duellist': [S(rapier(), 20, 25, 1, 45), S([ln(-5, 5, 5, -5, 3, 'red'), ln(0, 10, 10, 0, 3, 'red'), ln(5, 15, 15, 5, 3, 'red')], 30, 27, .8)], 'deadweight': [S(weight(), 23, 25), S(anchor('steel'), 36, 13, .42)],
    'stocktake': [S(flask('orange'), 16, 27, .85, -16), S(flask('green'), 32, 22, .85, 16)], 'chainreact': [S(flask('green'), 15, 30, .7, -10), S(flask('orange'), 34, 19, .7, 10), S(zap('yellow'), 24, 24, .6, 40)],
    'borntoride': [S(shoe())], 'hogtie': [S(rope(), 24, 22, 1.1), S([(band(0, 0, 7, 4, 0, 360), 'sand'), ln(-9, 7, 9, 7, 4, 'sand')], 24, 34)], 'chainbolt': [S([ln(-14, 10, -4, -4, 5, 'lblue'), ln(-4, -4, 4, 6, 5, 'lblue'), ln(4, 6, 14, -10, 5, 'lblue')] + [oval(x, y, 5.6, 5.6, 'gold') for x, y in ((-15, 11), (0, 1), (15, -11))])],
    'discharge': [S([(burst(21, 8, 6, .3), 'lblue')]), S([oval(0, 0, 9, 9, 'blue'), oval(-2, -2, 4, 4, 'white')]), S(zap('yellow'), 37, 37, .45), S(zap('yellow'), 10, 11, .45)],
}
N['guardangel'] = [N['guardangel'][3], N['guardangel'][4], N['guardangel'][2]]
I.update(N)

# ---------------------------------------------------------------- whose tile
OWN = dict(john='#1f5c34', jane='#6e2a1c', jones='#4a2c78', jaggy='#6a4424', jerome='#8a6a1c', juno='#7a1c44', jragon='#8a3410', jracula='#3a1850', jacques='#14545a', jasper='#2c5a1c', jackson='#765420', jupiter='#1c3c86',
           perk='#33405c', boss='#6e121e', road='#1c4c4c')

def _put(im, shape, x, y, s, r, K=.9):
    a = math.radians(r); ca, sa = math.cos(a), math.sin(a)
    for pts, col in shape:
        q = [(x + s * (px * ca - py * sa), y + s * (px * sa + py * ca)) for px, py in pts]; q = [(round(24 + (px - 24) * K), round(24 + (py - 24) * K)) for px, py in q]
        m = Image.new('1', (48, 48)); ImageDraw.Draw(m).polygon(q, fill=1); M = np.array(m)
        if not M.any(): continue
        R = [np.array(c, np.uint8) for c in shade_ramp(C[col])]
        # a flat shape gets a round body: the further from its edge the higher, and lit from the top left
        d = cv2.distanceTransform(np.pad(M, 1).astype(np.uint8), cv2.DIST_L2, 3)[1:-1, 1:-1]; top = min(4.5, max(1.0, float(d.max())))
        h = cv2.GaussianBlur((np.sqrt(np.clip(1 - (1 - np.minimum(d, top) / top) ** 2, 0, 1)) * top).astype(np.float32), (0, 0), .8); gy, gx = np.gradient(h)
        lit = (gx * .6 + gy * .8) / np.sqrt(gx * gx + gy * gy + 1)
        yy, xx = np.nonzero(M); span = max(1, (xx + yy).max() - (xx + yy).min()); Y, X = np.mgrid[:48, :48]; slope = .5 - ((X + Y) - (xx + yy).min()) / span
        v = lit + .28 * slope
        tone = np.full((48, 48), 2); tone[v > .17] = 3; tone[v > .45] = 4; tone[v < -.13] = 1; tone[v < -.42] = 0
        if M.sum() <= 20: tone[:] = 2
        tone = np.maximum(tone, 1) if M.sum() <= 60 else tone
        A = np.array(im)
        ring = cv2.dilate(M.astype(np.uint8), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)).astype(bool) & ~M
        inner = ring & A[..., 3].astype(bool); A[inner] = (*(R[0] * .55).astype(np.uint8), 255)      # parts are told apart by a line of their own dark tone
        A[ring & ~inner] = EDGE_
        for t in range(5): A[M & (tone == t), :3] = R[t]
        A[M, 3] = 255; im = Image.fromarray(A, 'RGBA')
    return im

def tile(col):
    base = np.array(rgb(col), float); Y, X = np.mgrid[:48, :48] + .5; r = np.hypot(X - 24, Y - 21); A = np.zeros((48, 48, 4), np.uint8)
    def box(i, rad): m = Image.new('1', (48, 48)); ImageDraw.Draw(m).rounded_rectangle([i, i, 47 - i, 47 - i], rad, fill=1); return np.array(m)
    A[box(0, 8)] = EDGE_
    o = box(1, 7); A[o, :3] = np.clip(base * 1.55 + 28, 0, 255).astype(np.uint8)[None]; A[o & (X + Y > 50), :3] = np.clip(base * 1.05 + 8, 0, 255).astype(np.uint8)
    A[box(3, 5)] = EDGE_
    i = box(4, 4)
    for lim, k in ((99, .34), (21, .46), (15, .60), (9, .74)): A[i & (r < lim)] = (*np.clip(base * k + 6, 0, 255).astype(np.uint8), 255)
    return Image.fromarray(A, 'RGBA')

def icon(k, owner='perk'):
    sym = Image.new('RGBA', (48, 48), (0, 0, 0, 0))
    for q in I[k]: sym = _put(sym, *q)
    a = np.array(sym); im = np.array(tile(OWN[owner])); solid = a[..., 3] > 0
    shadow = np.roll(np.roll(solid, 2, 0), 1, 1) & ~solid; inside = np.zeros((48, 48), bool); inside[4:44, 4:44] = True
    im[shadow & inside, :3] = (im[shadow & inside, :3] * .45).astype(np.uint8); im[solid] = a[solid]
    return Image.fromarray(im, 'RGBA')

def owners():
    """whose each icon is, read from the game's own lists, so that nothing has to be kept twice"""
    import os, re
    js = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'js'); out = {}
    for line_ in open(os.path.join(js, 'balance.js'), encoding='utf-8'):
        m = re.search(r"\{ id: '(\w+)'", line_)
        if m: out[m[1]] = 'boss' if re.search(r"\bboss: '", line_.split('desc:')[0]) else 'road' if 'road: true' in line_ else 'perk'
    who = None
    for line_ in open(os.path.join(js, 'skills.js'), encoding='utf-8'):
        m = re.match(r"\s*(\w+):\s*[\[\{]\s*$", line_)
        if m and m[1] in OWN: who = m[1]
        for i in re.findall(r"id: '(\w+)'", line_):
            if who: out[i] = who
    return out

if __name__ == '__main__':
    import sys
    O = owners(); import os, re; ids = re.findall(r"'(\w+)'", re.search(r'const PERK_ICONS = \[(.*?)\]', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'js', 'game.js'), encoding='utf-8').read())[1]); O = {i: O.get(i, 'perk') for i in ids}; missing = [i for i in ids if i not in I]
    sheet = Image.new('RGBA', (14 * 104, ((len(ids) + 13) // 14) * 116), (20, 14, 28, 255)); d = ImageDraw.Draw(sheet)
    for n, k in enumerate([i for i in ids if i in I]):
        x, y = (n % 14) * 104, (n // 14) * 116; sheet.alpha_composite(icon(k, O[k]).resize((96, 96), 0), (x + 4, y + 2)); d.text((x + 6, y + 102), k, fill=(255, 255, 255, 255))
    sheet.save(sys.argv[1]); print(len(ids), 'missing:', missing)
