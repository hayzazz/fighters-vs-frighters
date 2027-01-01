"""The tutorial (v0.1.98): the old instructor, who wears what is left of John's uniform, and his straw dummy.
    python3 extras/tools/r3d/lesson.py [picture.png]      -> art/road/teacher and art/road/strawman, then tools/pack.py. With a picture: only a look at both"""
import sys, os, math
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]
import cast, moves, finish, hd, heads, outfits, styles as Y, roadcast
from core import *
from PIL import Image
from creatures import Mats, Scene
T_ = 2 * math.pi
# ---- the instructor: John's coat after thirty more years. Bald, with a grey beard, a scar from the crown over the nose into the cheek, dull cloth with patches and a torn hem
def mentorhead(b):      # bald, a trimmed grey beard, one scar from the crown over the nose into the cheek and a short one under the eye
    s, m, hc, HR = b.s, b.m, b.hc, b.HR; heads.base(b); fg = b.face_groups[-1]
    for z in (-1, 1): s.group(.6); s.ell(m('skin'), b.hl(-1.4, -1.6, z * 14.6), (3.2, 4.6, 2.0), HR); s.ell(m('skin'), b.hl(-.8, -5.0, z * 14.2), (2.0, 2.0, 1.5), HR); s.group(); s.ell(m('earin'), b.hl(-.6, -1.4, z * 16.2), (1.5, 2.5, .9), HR)
    def beard(P, N): q = (P - hc) @ HR; z = np.abs(q[:, 2]); jaw = q[:, 1] < -11.0 + .80 * np.maximum(0, z - 3.6) + .30 * np.maximum(0, 8 - q[:, 0]); tache = (z < 5.4) & (q[:, 1] < -8.1 - .10 * z) & (q[:, 1] > -10.6 - .8 * np.maximum(0, z - 1.2)); return np.where((jaw | tache) & (q[:, 1] > -19), m('stub'), 0)
    def scars(P, N): q = (P - hc) @ HR; x, y, z = q[:, 0], q[:, 1], q[:, 2]; a = (np.abs(z + 1.2 - .62 * (y - .5)) < 1.05) & (y > -6.5) & (y < 12.5) & (x > 2); c = (np.abs(y + 4.6 - .45 * (z + 6)) < .9) & (z > -9.6) & (z < -4.4) & (x > 3); return np.where(a | c, m('scar'), 0)
    s.tex += [((fg,), beard), ((fg,), scars)]; s.group(1.2); s.ell(m('stub'), b.hl(9.4, -15.6, 0), (4.4, 4.0, 5.0), HR); s.cone(m('stub'), b.hl(10.0, -16.4, 0), b.hl(10.8, -21.0, b.g('sway') * .2), 3.6, 1.0)
def oldcoat(b):
    g0 = b.s.g; outfits.huntercoat(b); s, m, tl, T = b.s, b.m, b.tl, b.T; c0 = tl(0, 0, 0); G_ = tuple(range(g0, s.g + 1))
    def worn(P, N):      # patches sewn on, and the hem eaten away
        d = (P - c0) @ T; x, y, z = d[:, 0], d[:, 1], d[:, 2]; p1 = (np.abs(y + 9) < 3.4) & (np.abs(x + 2) < 3.2); p2 = (np.abs(y - 14) < 2.4) & (np.abs(z + 11) < 2.6) & (x > 0); return np.where((p1 | p2), m('patch_'), 0)
    s.tex.append((G_, worn)); b.rags('coat', b.H, -20, 13.4, 14, 4, 13); b.rags('patch_', b.H, -21, 12.6, 9, 1, 9)
    v = norm(T @ V(-.10, -.84, .52)); claymore(b, tl(-13.5 - b.g('lag') * .1, 27, -11), v, np.cross(v, T @ V(-1, 0, 0)))      # the claymore on his back, only its grip and guard show over the shoulder
def claymore(b, c, v, edge, *_, **k):      # the Highlanders' two-handed sword: a long grip, a guard that slopes towards the point and ends in rings, a broad blade with a groove
    s, m = b.s, b.m; v = norm(v); e = norm(edge - v * np.dot(edge, v)); f = np.cross(v, e); q = c + v * 5.5; L = 62; w = 4.3
    s.group(); s.cone(m('grip'), c - v * 14, q, 1.6, 1.9); s.group(); s.ell(m('iron'), c - v * 15.5, (2.7, 2.7, 2.7)); s.group(.6); s.ell(m('iron'), q, (2.6, 2.6, 2.6))
    for sd in (1, -1): s.cone(m('iron'), q, q + e * sd * 11 + v * 5, 1.7, 1.3); s.ell(m('iron'), q + e * sd * 12 + v * 5.6, (2.2, 2.2, 2.2))
    t0, t1, tip = q + v * 1.5, q + v * (L - 9), q + v * L
    for mt, ww, up in (('steel', w, 1.1), ('groove', 1.0, 1.35)):
        s.group()
        for sg in (1, -1):
            for sd in (1, -1):
                E1 = t1 if mt == 'steel' else q + v * L * .5; r0, r1 = t0 + f * sg * up, E1 + f * sg * up * .85; s.quad(m(mt), r0, t0 + e * sd * ww + f * sg * (up - 1.1), E1 + e * sd * ww * .86 + f * sg * (up - 1.1), r1, .3)
                if mt == 'steel': s.tri(m(mt), r1, t1 + e * sd * ww * .86, tip, .3)
    return tip
outfits.oldcoat = oldcoat; heads.mentorhead = mentorhead
DULL = ('#1c211c', '#2c342c', '#414a3e', '#585f50', '#747a68')
TEACHER = dict(Y.JOHN, newface=dict(lift=17, mouth=3, brow=2), head='mentorhead', outfit=['oldcoat'], weapon=None, bulk=1.06, face=dict(carve=1, jw=1.08, hl=0, hollow=.4, lip=0, br=1.1), eyes=dict(soft=1, c='#6a7a72', brow='#77716a'),
    c=dict(Y.JOHN['c'], hair=('#3a3a3e', '#56565a', '#78787a', '#9a9a9a', '#bcbcba'), hair2=('#2e2e33', '#48484d', '#68686b', '#88888a', '#a8a8a8'), stub=('#4a4a4c', '#67676a', '#87878a', '#a5a5a5', '#c2c2c0'), coat=DULL, top=DULL, vest='#5e3a3a', shirt='#b8b0a0', edge=('#3a3226', '#554a38', '#73664e', '#8c7e64', '#a6987c'), pants='#3c3a3c', boot='#443830', glove='#4e3e32', cuff='#5c4a3a', silver='#6a5038', iron='#6e747c', steel=('#4c545e', '#78828c', '#a2acb4', '#c4ccd0', '#e6eaea'), groove='#76808a', earin='#c07a5c', scar='#b4483c', patch_='#6a5a40'))
W, H, AX, AY = 230, 220, 110, 190
def teacher(anim, i, n):
    p = dict(moves.get(TEACHER, 'walk' if anim == 'walk' else 'stand', i, n)); p.pop('trail', None); a = T_ * i / n; p['mouth'] = 0; k = lambda *v: v[min(len(v) - 1, int(i))]
    p.update(weapon=None, two=0, hf=(9 + .5 * math.sin(a), 21 + .5 * math.cos(a), 19), hn=(5 + .5 * math.sin(a), 21 + .5 * math.cos(a), -19)); w = math.sin(a)      # his hands are free: whatever he shows, he shows with them
    if anim == 'walk': p.update(hf=(7 - 11 * w, 22 + 2 * abs(w), 18), hn=(7 + 11 * w, 22 + 2 * abs(w), -18))
    if anim in ('talk', 'point'): p.update(mouth=(0, .7, .2, .9, .4, .8, .1, .6)[int(i) % 8], nod=1.5 * w)
    if anim == 'talk': p.update(hf=(22 + 3 * math.cos(a), 34 + 4 * w, 19), hn=(16 + 3 * w, 28 + 3 * math.cos(a), -17))      # explaining, both hands in front of him
    if anim == 'point': p.update(hf=(34 + 1.2 * w, 50 + 1.5 * math.cos(a), 15), lean=3)      # one arm stretched out at what he means
    if anim == 'toss': p.update(hf=k((2, 34, 21), (-10, 52, 20), (22, 60, 18), (33, 42, 17), (18, 28, 19)), lean=k(0, -6, 6, 10, 4), nod=1)
    if anim == 'cheer': u = min(1, i / 2); p.update(hf=(10 + 8 * u, 24 + 38 * u + 1.5 * w, 21), mouth=.6 * u, lean=-2 * u, nod=-3 * u)
    b = cast.humanoid(TEACHER, p); s, m = b.s, b.m; finish.surfaces(s, m.l, 'john', 1.0); return hd.pixels(s, m.l, W, H, AX, AY)
# ---- the dummy: a sack stuffed with straw on a post, a painted target on his chest, a stitched smile
COL = dict(sack=('#5e4526', '#8a6a3c', '#b8945a', '#d8b87c', '#f0d8a2'), head=('#6a5030', '#967648', '#c4a068', '#e0c48c', '#f6e2b4'), straw=('#7a5a1c', '#a8822c', '#d4ac44', '#f0ce68', '#fff0a4'), wood=('#3a2416', '#5a3a22', '#7e5432', '#a07246', '#c0925e'), rope=('#4a3420', '#6e5030', '#947044', '#b8925c', '#d6b47c'), red='#c23a34', white='#f2e6cc', ink='#33201a')
SW, SH, SX, SY = 220, 186, 110, 156
def straw(anim, i, n):
    s = Scene(1.12, 34, 7); m = Mats(dict(COL)); a = T_ * i / n; k = lambda *v: v[min(len(v) - 1, int(i))]; tilt, up, arms, post = 1.2 * math.sin(a), 0, .6 * math.sin(a), True
    if anim == 'hurt': tilt = k(20, 13, -8, 4); arms = k(9, 5, -5, 2)
    if anim == 'drained': tilt = k(-5, 5); arms = k(7, -7); post = False; up = -10
    if anim == 'death': tilt = k(18, 42, 66, 84, 90, 88, 90, 90); arms = k(6, 12, 14, 10, 5, 7, 5, 5); post = False; up = k(-4, 2, 4, 0, -4, -2, -4, -4)
    base = V(0, 9 if anim == 'death' and i > 3 else 0, 0); R = rz(tilt); t = lambda x, y, z: base + R @ V(x, y + up, z)
    if post:
        s.group(.5); s.cone(m('wood'), V(0, 0, 0), t(0, 26, 0), 3.4, 3.0)
        for z in (-1, 1): s.group(.4); s.cone(m('wood'), V(-9 * z, .8, 8 * z), V(9 * z, .8, -8 * z), 2.2)
    s.group(1.6); s.ell(m('sack'), t(0, 34, 0), (11.4, 12.6, 12.6), R); s.ell(m('sack'), t(0, 45, 0), (10.8, 10.4, 13.4), R); G = s.g
    def target(P, N): q = (P - t(0, 41, 0)) @ R; r = np.hypot(q[:, 1], q[:, 2]); f = q[:, 0] > 0; return np.where(f & (r < 2.4), m('red'), np.where(f & (r < 5.0), m('white'), np.where(f & (r < 7.6), m('red'), 0)))
    s.tex.append(((G,), target)); s.group(.5); s.ell(m('rope'), t(0, 27.5, 0), (9.4, 1.9, 10.2), R); s.ell(m('rope'), t(0, 54, 0), (6.4, 1.8, 6.6), R)
    for z in (-1, 1):      # sleeves on the crossbar, straw for hands
        A, B = t(0, 48, z * 10), t(1, 47 + arms * z * .5, z * 29); s.group(.8); s.cone(m('sack'), A, B, 5.6, 4.6); s.group(.3); s.cone(m('rope'), B - norm(B - A) * 2.4, B - norm(B - A) * 1.0, 5.2)
        for q in range(9): w = q * .7; d = norm(B - A) * 9 + R @ V(4.6 * math.cos(w), 4.6 * math.sin(w), 0); s.cone(m('straw'), B - norm(B - A), B + d, 1.6, .4)
    s.group(.3)
    for q in range(16): w = q * T_ / 16; s.cone(m('straw'), t(6.8 * math.cos(w), 27.5, 7.4 * math.sin(w)), t(10.5 * math.cos(w), 18.5 - 2.2 * (q % 3), 11.2 * math.sin(w)), 1.9, .5)
    HR = R @ rz(-tilt * .2) @ ry(8); c = t(1.2, 65, 0); s.group(2); s.ell(m('head'), c, (11.6, 11.8, 11.8), HR); s.ell(m('head'), c + HR @ V(1, -5, 0), (10.0, 7.4, 10.4), HR); G2 = s.g
    def face(P, N):      # two button eyes and a crooked, friendly line of stitches
        q = (P - c) @ HR; x, y, z = q[:, 0], q[:, 1], q[:, 2]; f = x > 3; eye = (np.hypot(y - 1.8, z - 4.4) < 1.7) | (np.hypot(y - 1.8, z + 4.4) < 1.7); yy = -6.6 + .085 * z * z; mouth = (np.abs(z) < 6.4) & (np.abs(y - yy) < .7); st = (np.abs(z) < 6.4) & (np.abs(y - yy) < 1.8) & (np.mod(z + 6.4, 3.2) < .9); return np.where(f & (eye | mouth | st), m('ink'), 0)
    s.tex.append(((G2,), face)); s.group(.3)
    for q in range(11): w = q * T_ / 11; s.cone(m('straw'), c + HR @ V(3 * math.cos(w), 9.4, 3 * math.sin(w)), c + HR @ V(8.4 * math.cos(w), 15.5 + 2 * (q % 2), 8.4 * math.sin(w)), 1.9, .5)
    return hd.pixels(s, m.l, SW, SH, SX, SY)
A_ROWS = [('stand', 8, 6, True), ('walk', 8, 9, True), ('talk', 8, 8, True), ('point', 8, 8, True), ('toss', 5, 11, False), ('cheer', 8, 7, True)]
B_ROWS = [('stand', 8, 5, True), ('hurt', 4, 12, False), ('drained', 2, 7, True), ('death', 8, 12, False)]
if __name__ == '__main__':
    if len(sys.argv) > 1:
        L = [[teacher(a, i, 8 if a != 'toss' else 5) for a, i in (('stand', 0), ('walk', 2), ('talk', 3), ('point', 3), ('toss', 2), ('toss', 1), ('cheer', 4))], [straw(a, i, n) for a, i, n in (('stand', 0, 8), ('hurt', 0, 4), ('drained', 0, 2), ('death', 1, 8), ('death', 6, 8))]]
        P = Image.new('RGBA', (W * 7, H + SH), (120, 150, 110, 255)); [P.alpha_composite(f, (j * W, r * H)) for r, q in enumerate(L) for j, f in enumerate(q)]; P.resize((P.width * 2, P.height * 2), 0).convert('RGB').save(sys.argv[1]); sys.exit()
    roadcast.write('road', 'teacher', W, H, AX, AY, A_ROWS, teacher); roadcast.write('road', 'strawman', SW, SH, SX, SY, B_ROWS, straw)
