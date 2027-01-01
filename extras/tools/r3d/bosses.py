"""The bosses' own things and poses: the Grave Giant's coffin, the Cursed Pharaoh's ankh."""
import math
import numpy as np
from core import V, norm
K = dict
def frame(v, n):      # v = long axis, n = where the front looks; returns (v, w, n), all at right angles
    v = norm(v); n = norm(n - v * (n @ v)); return v, np.cross(v, n), n
# ------------------------------------------------------------------ the coffin
def coffin(s, m, foot, v, n, L=66, k=1.0, lid=0.0):
    """an old wooden coffin. foot = middle of its foot end, v = from foot to head, n = the side the lid is on"""
    v, w, n = frame(v, n); D = 5.6 * k; S = L * .70; q = lambda t, x, z: foot + v * t + w * x * k + n * z
    out = [(0, 6.6), (S, 12.4), (L, 7.4)]; s.group(1.0)
    for (t0, a), (t1, c) in zip(out, out[1:]):
        for z in (-D, D): s.quad(m('plank'), q(t0, -a, z), q(t0, a, z), q(t1, c, z), q(t1, -c, z), .9)
        for x in (-1, 1): s.quad(m('plank'), q(t0, x * a, -D), q(t0, x * a, D), q(t1, x * c, D), q(t1, x * c, -D), .9)
    s.quad(m('plank'), q(0, -6.6, -D), q(0, 6.6, -D), q(0, 6.6, D), q(0, -6.6, D), .9); s.quad(m('plank'), q(L, -7.4, -D), q(L, 7.4, -D), q(L, 7.4, D), q(L, -7.4, D), .9); body = s.g
    if lid > 2:      # open: it is dark in there, and full of bones
        s.group(.3); Zi = D + .7
        for (t0, a), (t1, c) in zip(((2.4, 5.0), (S, 10.0), (L - 2.4, 5.6)), ((S, 10.0), (L - 2.4, 5.6))): s.quad(m('pitch'), q(t0, -a, Zi), q(t0, a, Zi), q(t1, c, Zi), q(t1, -c, Zi), .5)
        for t, x, a, r in ((9, -1, 70, 9), (19, 2, 20, 8), (30, -3, 105, 9.5), (41, 2, 60, 8.5), (52, -1, 15, 5)): bone(s, m, q(t, x, Zi + 1.5), norm(w * math.cos(math.radians(a)) + v * math.sin(math.radians(a))), r / 17)
    la = math.radians(lid); hx = 9.0; q0 = q; q = lambda t, x, z: q0(t, (hx + x) * math.cos(la) - hx - (z - D) * math.sin(la) * (1 if lid > 2 else 0), D + (z - D) * (math.cos(la) if lid > 2 else 1) + (hx + x) * math.sin(la))      # the lid swings on its far edge
    s.group(.4); Z = D + 1.3; inn = [(1.6, 5.4), (S, 10.6), (L - 1.8, 6.0)]      # the lid, a little proud of the box
    for (t0, a), (t1, c) in zip(inn, inn[1:]): s.quad(m('plank'), q(t0, -a, Z), q(t0, a, Z), q(t1, c, Z), q(t1, -c, Z), .8)
    lg = s.g
    def grain(P, N): d = P - foot; t, x = d @ v, d @ w / k; e = np.mod(x + 14 + .35 * np.sin(t * .21), 5.2); return np.where(e < .62, -2, np.where((np.abs(np.mod(x * 3.1 + 2 * np.sin(t * .13), 5.0) - 2.5) < .5) & (np.mod(t, 17) > 6), -1, np.where((np.abs(t - 13) + np.abs(x - 3) * .8 < 3.0) | (np.abs(t - 41) + np.abs(x + 5) * .9 < 2.8), m('moss'), 0)))
    s.tex.append(((lg, body), grain))
    s.group(.3); Z2 = Z + 1.5; s.quad(m('iron'), q(L * .30, -1.5, Z2), q(L * .30, 1.5, Z2), q(L * .88, 1.5, Z2), q(L * .88, -1.5, Z2), .7); s.quad(m('iron'), q(S - 3.0, -6.0, Z2), q(S - 3.0, 6.0, Z2), q(S + .4, 6.0, Z2), q(S + .4, -6.0, Z2), .7)      # an iron cross on the lid
    for t, x in ((4, 4.2), (4, -4.2), (S, 9.4), (S, -9.4), (L - 4.6, 5.0), (L - 4.6, -5.0), (S * .5, 7.2), (S * .5, -7.2)): s.group(); s.ell(m('iron'), q(t, x, Z + .8), (.95, .95, .95))
def bone(s, m, c, v, k=1.0):
    """a big thigh bone, seen from its middle"""
    v = norm(v); w = norm(np.cross(v, V(0, 0, 1))); L = 17 * k; s.group(.5); s.cone(m('bone'), c - v * L * .8, c + v * L * .8, 2.3 * k)
    for e in (-1, 1):
        for x in (-1, 1): s.ell(m('bone'), c + v * L * e + w * x * 2.7 * k, (3.6 * k, 3.6 * k, 3.4 * k))
def hold_coffin(b, c, v):      # in his fist: he has it by the foot end
    p = b.p; n = V(*p.get('cn_', (.35, .30, -1))); L = 66; g = p.get('cg', 9); foot = c - norm(v) * g; coffin(b.s, b.m, foot, v, n, L, lid=p.get('lid', 0)); b.seg = (foot + norm(v) * L * .55, foot + norm(v) * L)
HULK = K(
    swing=[      # hauled off the shoulder, dragged round behind him and brought over like a club
        K(fn=(-6, 0, -9), ff=(6, 0, 9), hf=(14, 52, 17), hn=(8, 35, -25), sd=(-.86, .48, .10), lean=2, twist=10, angry=1, mouth=.3),
        K(fn=(-9, 0, -9), ff=(8, 0, 9), px=-3, py=-2, hf=(2, 62, 19), hn=(9, 34, -26), sd=(-.97, .16, .12), lean=-9, twist=26, hip=10, nod=-6, angry=1, mouth=.7),
        K(fn=(-10, 0, -9), ff=(11, 5, 9, 12), px=-5, py=-2, hf=(-2, 72, 19), hn=(12, 36, -26), sd=(-.90, .42, .12), lean=-13, twist=30, hip=12, nod=-10, angry=1, mouth=1),
        K(fn=(-16, 0, -9, -24), ff=(20, 0, 9), px=10, py=-10, hf=(33, 46, 12), hn=(24, 38, -14), sd=(.98, -.12, .05), lean=30, twist=-12, hip=-6, nod=-14, angry=1, mouth=1, hx=3, lag=8),
        K(fn=(-16, 0, -9, -26), ff=(21, 0, 9), px=11, py=-12, hf=(34, 34, 12), hn=(24, 28, -14), sd=(.90, -.42, .05), lean=34, twist=-14, hip=-7, nod=-14, angry=1, mouth=.8, hx=3, lag=5),
        K(fn=(-10, 0, -9), ff=(13, 0, 9), px=4, py=-5, hf=(24, 42, 14), hn=(12, 34, -22), sd=(.62, .78, .10), lean=16, twist=-2, nod=-5, angry=1, mouth=.3, lag=1)],
    slam=[      # stood on end in front of him and rammed into the earth, foot first
        K(fn=(-6, 0, -9), ff=(6, 0, 9), hf=(24, 52, 13), hn=(20, 40, -20), sd=(-.35, .93, .05), cn_=(.2, .1, -1), lean=3, twist=4, angry=1, mouth=.3),
        K(fn=(-7, 0, -9), ff=(7, 0, 9), py=.5, hf=(27, 74, 12), hn=(23, 47, -20), sd=(.02, 1, 0), cn_=(.2, 0, -1), cg=20, lean=-7, twist=0, nod=-8, angry=1, mouth=.7, lag=-3),
        K(fn=(-7, 0, -9), ff=(7, 0, 9), py=1.5, hf=(27, 82, 12), hn=(24, 50, -20), sd=(.0, 1, 0), cn_=(.2, 0, -1), cg=20, lean=-10, twist=0, nod=-12, angry=1, mouth=1, lag=-4),
        K(fn=(-12, 0, -9, -12), ff=(10, 0, 9), px=3, py=-12, hf=(30, 32, 12), hn=(29, 25, -14), sd=(0, 1, 0), cn_=(.2, 0, -1), cg=30, lean=22, twist=0, nod=-10, angry=1, mouth=1, lag=9),
        K(fn=(-12, 0, -9, -12), ff=(10, 0, 9), px=3, py=-10, hf=(30, 34, 12), hn=(29, 27, -14), sd=(.02, 1, 0), cn_=(.2, 0, -1), cg=32, lean=18, twist=0, nod=-14, angry=1, mouth=1, lag=3),
        K(fn=(-9, 0, -9), ff=(9, 0, 9), px=2, py=-5, hf=(29, 40, 12), hn=(27, 32, -14), sd=(-.03, 1, 0), cn_=(.2, 0, -1), cg=36, lean=10, twist=0, nod=-6, angry=1, mouth=.5)],
    drop=[      # out of the sky, the coffin over his head; then down on one knee with the ground breaking under him
        K(fn=(-9, 14, -9, -30), ff=(9, 20, 9, -20), py=8, hf=(12, 90, 14), hn=(-7, 52, -27), sd=(-.72, .70, .05), lean=-4, nod=4, angry=1, mouth=1, lag=-14, noclear=1),
        K(fn=(-17, 0, -9, -40), ff=(15, 0, 9), px=2, py=-17, hf=(30, 26, 13), hn=(20, 3, -22), sd=(.70, .60, .05), lean=38, twist=-8, nod=-16, angry=1, mouth=.4, hx=3, lag=14),
        K(fn=(-14, 0, -9, -26), ff=(13, 0, 9), px=1, py=-11, hf=(24, 38, 14), hn=(18, 18, -23), sd=(.30, .92, .06), lean=24, twist=-4, nod=-12, angry=1, mouth=.5, hx=2, lag=3)])
def hulk(st, anim, i, n, rest, base):
    import attacks
    T = HULK.get(anim)
    if T: k = int(min(len(T) - 1, i)); p = dict(rest); p.update(attacks.mix(T[k], T[min(len(T) - 1, k + 1)], i - k)); p.update(ph=i * .8, two=False, trail=int(anim == 'swing' and k in (3, 4))); return p
    if anim in ('stand', 'walk'): c = math.cos(2 * math.pi * i / n); base.update(hf=(17 + .6 * c, 50 + .8 * c, 17), sd=(-.80, .60, .10), hn=(8 - (6 * c if anim == 'walk' else 0), 36 + (1.5 * abs(c) if anim == 'walk' else .6 * c), -25), nochest=1, noclear=1)
    return base
# ------------------------------------------------------------------ the great ankh
def ankh(s, m, c, v, w, L0=33, up=19, gem=True):
    """a slender gilded ankh, nearly as tall as a man. c = where the upper hand is, v = up the shaft, w = the way its arms spread"""
    v = norm(v); w = norm(w - v * (w @ v)); x = c + v * up; g0 = s.g + 1
    s.group(.5); s.cone(m('ankhg'), c - v * L0, c - v * 14, 1.45, 1.5); s.group(); s.cone(m('ankhg'), c - v * (L0 + 1), c - v * (L0 - 2), 2.2, 1.8)
    for q in (-L0 + 5, -L0 + 8): s.group(); s.cone(m('blue'), c + v * q, c + v * (q + 1.3), 2.0)
    low = set(range(g0, s.g + 1)); s.group(.5); s.cone(m('ankhg'), c - v * 14.5, x, 1.5, 1.55)
    for q in (up - 7, up - 4): s.group(); s.cone(m('blue'), c + v * q, c + v * (q + 1.3), 2.0)
    for z in (-1, 1): s.group(.5); s.cone(m('ankhg'), x, x + w * z * 6.6, 1.4, 2.1)
    pts = [x + v * (.5 + 14.5 * (1 - math.cos(a)) / 2) + w * 5.6 * math.sin(a) * (1 - .34 * math.cos(a + math.pi)) for a in np.linspace(.16, 2 * math.pi - .16, 15)]; s.group(.5); s.chain(m('ankhg'), pts, [1.45 + .3 * math.sin(k / 14 * math.pi) for k in range(15)])
    if gem: s.group(); s.ell(m('ankhg'), x, (2.6, 2.6, 2.6)); s.group(); s.ell(m('gem'), x + V(.7, 0, -1.9), (1.7, 1.7, 1.7))
    return x + v * 8, range(g0, s.g + 1), low
def hold_ankh(b, c, v): v = norm(v); b.tipw, b.ankh_g, low = ankh(b.s, b.m, c, v, V(v[1], -v[0], .5)); b.s.shift(low, -11 * b.k); b.seg = (c + norm(v) * 20, c + norm(v) * 34)
def corpse(b):
    """the Pharaoh's rags: rotten linen wound round arms and legs with dead skin showing through, loose ends trailing"""
    s, m, tl = b.s, b.m, b.tl; sw, lag = b.g('sway'), b.g('lag'); k = b.k
    for pts, r in (([(-7, 12, -10), (-13 - lag * .5, 5, -14 + sw), (-16 - lag, -6, -13 + sw * 1.5), (-15 - lag * 1.2, -15, -14 + sw * 2)], 1.9), ([(-7, 6, 9), (-14 - lag * .5, -2, 12 + sw), (-19 - lag, -10, 11 + sw * 1.6)], 1.6)): s.group(); s.chain(m('linen'), [tl(*q) for q in pts], [r, r, r * .8, r * .4][:len(pts)])
    import outfits as O
    def linen(what):
        def f(P, N): y, q = O.winding(P, O.bones(b, what)); a = np.mod(y, 5.4); hole = np.sin(q[:, 0] * .31 + 1.3) + np.sin(q[:, 0] * .23 + q[:, 1] * .19) + np.sin(q[:, 1] * .33) > 1.75; return np.where(hole, m('skin'), np.where(a < .95, -2, np.where(a > 4.3, -1, 0)))
        return f
    for sd in (-1, 1): s.tex.append(((b.leg_g[sd],), linen(('leg', sd)))); s.tex.append((O._Lazy(lambda sd=sd: {b.arm_g[sd]}), linen(('arm', sd))))
def deadface(b):
    """what is left of him under the crown: leather drawn over the skull, the lips gone, bare teeth, a hole in one cheek, a strip of linen across the brow"""
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; import heads; heads.sunnemes(b); hc = b.hc; h = b.st.get('hs', 1.0)
    def f(P, N):
        d = (P - hc) @ HR / h; x, y, z = d.T; mouth = (np.abs(y + 10.4) < 2.7) & (np.abs(z) < 7.6) & (x > 4); gap = np.abs(np.mod(z + .2, 2.5) - 1.25) > .95
        cheek = (np.hypot((y + 5.6) * 1.0, (z + 9.0) * .9) + .7 * np.sin(y * 1.7 + z) < 3.3) & (x > 2); line = np.mod(y * .9 + z * .25, 3.0) < .6
        return np.where(mouth, np.where(np.abs(y + 10.4) < .5, -2, np.where(gap, m('rotk'), m('bone'))), np.where(cheek, np.where(np.abs(np.mod(y, 2.4) - 1.2) < .8, m('bone'), m('rotk')), np.where((y > 3.4) & (y < 7.4) & (z < 5), np.where(np.mod(y + z * .3, 4) < .7, -2, m('linen')), np.where((np.sin(y * .9 + 2) + np.sin(z * .8 + x * .4) > 1.35), m('rot'), 0))))
    s.tex.append((tuple(b.face_groups), f))
SUN = K(
    cast=[      # lifted, held up until it burns, then thrust out with both arms
        K(fn=(-5, 0, -8), ff=(6, 0, 9), py=-2, hf=(30, 31, 5), sd=(0.70, 0.71, 0), lean=3, twist=8, angry=1),
        K(fn=(-6, 0, -8), ff=(7, 0, 9), hf=(30, 43, 6), sd=(0.44, 0.90, 0), lean=-3, twist=12, nod=-5, angry=1, mouth=.3, lag=2),
        K(fn=(-8, 0, -8), ff=(8, 0, 9), py=.4, px=-2, hf=(30, 50, 7), sd=(0.39, 0.92, 0.05), lean=-8, twist=16, nod=-10, angry=1, mouth=.6, lag=4, lift=3),
        K(fn=(-8, 0, -8), ff=(8, 0, 9), py=.6, px=-2, hf=(30, 51, 7), sd=(0.37, 0.93, 0.05), lean=-9, twist=17, nod=-11, angry=1, mouth=.8, lag=5, lift=5, sway=2),
        K(fn=(-9, 0, -8), ff=(11, 5, 9, 10), px=-3, hf=(29, 50, 7), sd=(0.30, 0.95, 0.05), lean=-11, twist=19, nod=-11, angry=1, mouth=.8, lag=4, lift=5, sway=-2),
        K(fn=(-14, 0, -9, -16), ff=(18, 0, 9), px=8, py=-8, hf=(33, 42, 6), sd=(.86, .50, 0), lean=18, twist=-4, nod=-4, angry=1, mouth=1, lag=9, sway=-4)],
    summon=[      # lifted straight up before him, then struck on the ground
        K(py=-1, hf=(30, 31, 5), sd=(0.70, 0.71, 0), lean=3, angry=1), K(hf=(30, 45, 5), sd=(0.43, 0.90, 0), lean=-3, nod=-6, angry=1, mouth=.4, lag=3), K(py=.5, hf=(30, 52, 5), sd=(0.41, 0.91, 0), lean=-7, nod=-12, angry=1, mouth=.9, lag=6, lift=4),
        K(py=.5, hf=(30, 53, 5), sd=(0.40, 0.92, 0), lean=-8, nod=-13, angry=1, mouth=1, lag=7, lift=6, sway=2), K(fn=(-7, 0, -8), ff=(8, 0, 9), py=-6, hf=(31, 25, 5), sd=(0.70, 0.71, 0), lean=12, nod=-6, angry=1, mouth=1, lag=8, sway=-3)],
    raise_=[
        K(py=-1, hf=(30, 31, 5), sd=(0.70, 0.71, 0), lean=3, angry=1), K(hf=(30, 47, 6), sd=(0.41, 0.91, 0), lean=-5, nod=-9, angry=1, mouth=.5, lag=4), K(py=1, hf=(30, 54, 6), sd=(0.38, 0.92, 0), lean=-9, nod=-15, angry=1, mouth=.9, lag=7, lift=6),
        K(py=1.4, hf=(30, 56, 6), sd=(0.37, 0.93, 0), lean=-10, nod=-17, angry=1, mouth=1, lag=9, lift=8, sway=2), K(py=1.2, hf=(30, 55, 6), sd=(0.37, 0.93, 0), lean=-10, nod=-16, angry=1, mouth=1, lag=9, lift=8, sway=-2), K(hf=(29, 40, 6), sd=(0.70, 0.71, 0), lean=-1, nod=-4, angry=1, mouth=.4, lag=3)])
def pharaoh(st, anim, i, n, rest, base):
    import attacks
    T = SUN.get('raise_' if anim == 'raise' else anim)
    if T: k = int(min(len(T) - 1, i)); p = dict(rest); p.update(attacks.mix(T[k], T[min(len(T) - 1, k + 1)], i - k)); p['orb'] = dict(cast=(0, 2.4, 3.4, 4.4, 5, 4), summon=(0, 2.4, 3.6, 4.6, 3), raise_=(0, 2.6, 4.6, 6, 6.6, 3))['raise_' if anim == 'raise' else anim][k], ((255, 214, 90) if anim == 'raise' else (255, 122, 230))
    else: c = math.cos(2 * math.pi * i / n); p = base; p.update(hf=(31, 30 + .8 * c, 5), sd=(.70 - (.04 * c if anim == 'walk' else 0), .71, 0))
    if anim != 'death':
        x, y, _ = p['sd']; zz = .52 * min(1, max(0, x) / .6); q = math.sqrt(1 - zz * zz); p['sd'] = (x * q, y * q, zz)      # held slantwise across him: the foot of the shaft passes in front of his belt, not through it
        p.update(ph=i * .8, two=True, nochest=1, noclear=1)
    return p
# ------------------------------------------------------------------ the old man and the wolf in him
def rest_old(): return dict(fn=(-3, 0, -5), ff=(4, 0, 6), hn=(13, 33, -11), hf=(16, 36, 9), lean=20, twist=2, py=-3, nod=2, hx=2, hunch=.72)
AGONY = [      # it starts: he stops, clutches his chest, his head goes back, his arms fly out, he doubles over
    K(hn=(9, 45, -8), hf=(11, 47, 7), lean=16, nod=4, mouth=.2), K(hn=(9, 47, -8), hf=(10, 49, 7), lean=30, nod=16, mouth=.6, py=-6, fn=(-6, 0, -6), ff=(6, 0, 7)),
    K(hn=(-9, 38, -22), hf=(7, 44, 24), lean=-10, nod=-26, mouth=1, py=-1, angry=1, lag=-4), K(hn=(-14, 52, -25), hf=(10, 60, 28), lean=-16, nod=-32, mouth=1, py=1, angry=1, lag=-6, sway=2),
    K(hn=(12, 60, -19), hf=(15, 62, 17), lean=34, nod=14, mouth=1, py=-9, angry=1, fn=(-8, 0, -7, -14), ff=(8, 0, 8), lag=6), K(hn=(16, 20, -17), hf=(20, 22, 15), lean=46, nod=2, mouth=1, py=-13, angry=1, fn=(-11, 0, -7, -26), ff=(9, 0, 8), lag=8)]
BURST = [      # what stands up again is not him
    K(fn=(-9, 0, -9, -20), ff=(9, 0, 9), hn=(17, 16, -20), hf=(21, 18, 18), lean=48, nod=4, py=-14, hunch=1, lag=9), K(fn=(-8, 0, -9, -12), ff=(9, 0, 9), hn=(11, 34, -25), hf=(20, 38, 22), lean=36, nod=-8, py=-11, hunch=1, lag=5, sway=3),
    K(fn=(-8, 0, -9), ff=(9, 0, 9), hn=(-10, 48, -29), hf=(12, 56, 29), lean=6, nod=-22, py=-6, lag=-3, sway=-3, hunch=.6), K(fn=(-9, 0, -10), ff=(9, 0, 10), hn=(-14, 66, -30), hf=(10, 72, 30), lean=-12, nod=-32, py=-1, lag=-7, sway=3, hunch=.4),
    K(fn=(-9, 0, -10), ff=(10, 0, 10), hn=(-12, 70, -30), hf=(12, 76, 30), lean=-14, nod=-34, py=0, lag=-7, sway=-3, hunch=.4), K(fn=(-9, 0, -10), ff=(10, 0, 10), hn=(8, 44, -26), hf=(24, 48, 22), lean=22, nod=-10, py=-7, lag=3, hunch=.8)]
def oldman(st, anim, i, n):
    import attacks
    p = rest_old()
    if anim in ('agony', 'burst'): T = AGONY if anim == 'agony' else BURST; k = int(min(len(T) - 1, i)); p.update(attacks.mix(T[k], T[min(len(T) - 1, k + 1)], i - k)); p.update(ph=i * .9, noclear=1, angry=T[k].get('angry', 1 if anim == 'burst' else 0)); p.setdefault('mouth', 1); return p
    a = 2 * math.pi * i / n; c, q = math.cos(a), math.sin(a)
    if anim == 'walk':      # a shuffle: the feet hardly leave the ground, the whole man sways
        def foot(u, z): u %= 1; L = 7; return (L - 4 * L * u if u < .5 else -L + 4 * L * (u - .5), 0 if u < .5 else 3 * math.sin(math.pi * (u - .5) * 2), z)
        p.update(fn=foot(i / n, -5), ff=foot(i / n + .5, 6), py=-3.4 + .7 * abs(c), hn=(13 - 2 * c, 32 + q, -11), hf=(17 + 2 * c, 37 + q, 9), lean=21 + 1.5 * q, twist=3 * c, sway=2 * q, lag=1 + c, ph=i * .6, nod=3)
    else: p.update(hn=(13, 33 + .6 * q, -11), hf=(16, 36 + .8 * q, 9), py=-3 + .5 * q, lean=20 + q, ph=i * .6, nod=3 - 5 * (anim == 'stand'))
    return p
# ------------------------------------------------------------------ the Grave Giant's jacket: red once, lined in dark grey, buried with him
T_ = 2 * math.pi
def redcoat(b):
    """open over his ribs, the lining folded out along both edges, a stand-up collar and a torn hem"""
    s, m, tl, T = b.s, b.m, b.tl, b.T; X = T[:, 0]; k = b.st.get('bulk', 1.0) ** .70; lag, sw, lie = b.g('lag'), b.g('sway'), b.g('lie'); n = 22; op = .74; c0 = tl(0, 0, 0)
    def sheet(d, w=0):
        G = []
        for r in range(8):
            t = r / 7; y = 23.0 - 26.0 * t; row = []
            for q in range(n + 1): an = op + (T_ - 2 * op) * q / n; ex = (.7 * math.sin(q * 1.9 + r) + 2.0 * max(0, t - .5)) * t; back = max(0, -math.cos(an)); row.append(tl(((9.0 + .9 * math.sin(math.pi * t) + ex) * k - d) * math.cos(an) - .4 - (0 if lie else lag * .10 * t * t * back), y + (1.6 if t == 0 else 0) * back, ((11.6 + .9 * math.sin(math.pi * t) + ex) * k - d) * math.sin(an) + sw * .3 * t * t))
            G.append(row)
        return G
    A, B = sheet(0), sheet(1.1); s.group(.5); [s.quad(m('lining'), B[r][q], B[r][q + 1], B[r + 1][q + 1], B[r + 1][q], .6) for r in range(7) for q in range(n)]; s.group(.9); [s.quad(m('jkt'), A[r][q], A[r][q + 1], A[r + 1][q + 1], A[r + 1][q], 1.0) for r in range(7) for q in range(n)]; g = s.g
    for q in range(0, n, 2): e = (A[7][q] + A[7][q + 2]) / 2; s.tri(m('jkt'), A[7][q], A[7][q + 2], e + (tl(0, -1, 0) - tl(0, 0, 0)) * (2.4 + 2.2 * math.sin(q * 2.3 + 1)), .9)      # the hem hangs in rags
    s.tex.append(((g,), lambda P, N: (lambda y, z, x: np.where((np.abs(np.abs(z) - 8.6 * k + .04 * y * y * .2) < .34) & (y < 17) & (x < 4), -2, np.where((np.abs(y - 1.5 - .4 * np.sin(z)) < .32), -2, 0)))((P - c0) @ T[:, 1], (P - c0) @ T[:, 2], (P - c0) @ X)))
    for e, z in ((0, 1), (n, -1)):      # both edges turned out: broad lapels in dark grey, a border all the way down
        s.group(.4); [s.quad(m('lining'), A[r][e] + X * .8, A[r + 1][e] + X * .8, A[r + 1][e] * .72 + A[r + 1][e + z * 2] * .28 + X * 1.1, A[r][e] * .72 + A[r][e + z * 2] * .28 + X * 1.1, .7) for r in range(2, 7)]
        s.group(.4); s.tri(m('lining'), tl(4.0 * k, 25.0, z * 6.4 * k), tl(9.6 * k, 19.4, z * 8.4 * k), tl(9.8 * k, 10.4, z * 5.8 * k), 1.0); s.tri(m('lining'), tl(4.0 * k, 25.0, z * 6.4 * k), tl(9.6 * k, 19.4, z * 5.0 * k), tl(9.8 * k, 10.4, z * 5.8 * k), 1.0)
    s.group(.8); s.chain(m('jkt'), [tl(5.4 * k, 24.6, 7.4 * k), tl(-1, 26.6, 9.0 * k), tl(-6.8 * k, 26.6, 5.2 * k), tl(-8.4 * k, 26.4, 0), tl(-6.8 * k, 26.6, -5.2 * k), tl(-1, 26.6, -9.0 * k), tl(5.4 * k, 24.6, -7.4 * k)], [1.8, 2.4, 2.7, 2.8, 2.7, 2.4, 1.8])
def redarm(b, sd, a, el):
    """a sleeve as far as the elbow, torn off there"""
    s, m = b.s, b.m; ar = b.st.get('ar', 5); u = norm(el - a); L = np.linalg.norm(el - a); s.group(1.2); s.ell(m('jkt'), a + u * .6, (ar * 1.34, ar * 1.30, ar * 1.34)); s.cone(m('jkt'), a, a + u * L * .92, ar * 1.26, ar * 1.20); g = s.g; e1 = norm(np.cross(u, V(.2, 0, 1))); e2 = np.cross(u, e1); o = a + u * L * .92
    s.tex.append(((g,), lambda P, N: np.where(np.abs(np.mod((P - a) @ u + .6 * np.sin((P - a) @ e1 * .8), 5.2) - 2.6) < .34, -1, 0))); s.group(.3); s.ring(m('lining'), o, u, ar * 1.10, 1.0); s.group(.4)
    for q in range(7): t0, t1 = T_ * q / 7, T_ * (q + 1) / 7; f = lambda t, r_, d: o + (e1 * math.cos(t) + e2 * math.sin(t)) * ar * r_ + u * d; s.tri(m('jkt'), f(t0, 1.16, 0), f(t1, 1.16, 0), f((t0 + t1) / 2, 1.18, 3.0 + 1.6 * math.sin(q * 2.7)), .8)
import outfits as _O, skins as _S
_O.redcoat = redcoat; _S.ARMS['redarm'] = redarm
