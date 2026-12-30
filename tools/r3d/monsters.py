"""v69: the new Shinigami (Stage 7) and two of the three monsters one can meet on The Road: the Gargoyle and the Masked Murderer. (The third, Death itself, is portcast.reaper: the Shinigami of old without his mask.)"""
import math
import numpy as np
from core import *
from creatures import Mats, Scene
from flesh import curve, hand, strand, gait, rags, turn
ZS = [1.0]      # (a head of its own size, for the perk icons)
K = dict; UP = V(0, 1, 0); T_ = math.tau
ss = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., x)))
def lights(s, c, pts, R, core=((255, 40, 36), (255, 120, 92), (255, 240, 220)), wd=(1.0, .82), k=1.0, slit=1.75, slant=.22):
    """two burning eyes, painted over everything"""
    def f(size, fr, q=1):
        from PIL import Image
        A = np.zeros((size[1], size[0], 4), np.uint8); Y_, X_ = np.mgrid[0:size[1], 0:size[0]]
        for j, (e, w) in enumerate(zip(pts, wd)):
            if s.pt(e)[2] > s.pt(c)[2] - 1.0 or getattr(s, 'cut', None) is not None and s.pt(e)[1] < 2: continue      # (turned away from us, or still under the ground)
            x, y, _ = fr(e); dx, dy = (X_ + .5 - x) / w, (Y_ + .5 - y - (X_ + .5 - x) * (slant if j == 0 else -slant)); r = np.hypot(dx, dy * slit) / q
            for R_, col, al in (((1.12 * R, core[0], 255), (.5 * R, core[2], 255)) if __import__('hd').CLEAN else ((2.4 * R, core[0], 40), (1.65 * R, core[0], 84), (R, core[0], 255), (.6 * R, core[1], 255), (.3 * R, core[2], 255))): A[r < R_ * k] = (*col, al)
        return Image.fromarray(A, 'RGBA')
    s.over.append(f)
def keys(base, T, at, i, steps=()):
    p = curve(base, list(zip(at, [{x: v for x, v in q.items() if x not in steps} for q in T])), i); j = max(q for q in range(len(at)) if at[q] <= max(0, i) + 1e-6); p.update({x: T[j].get(x, base.get(x, 0)) for x in steps}); return p
class _B: pass
def brawn(s, a, el, h, sd, ar, k):
    """what detail.armlines wants to know about an arm, for somebody who is not made by cast.humanoid"""
    b = _B(); b.s, b.k, b.st, b.arm = s, k, dict(ar=ar), {sd: (a, el, h, norm(h - el))}; return b
def scaly(s, groups, a, b_, L0, size, seed, thin=.30):
    """rows of overlapping scales along a limb from a to b_, thick on its outside and thinning out towards the inside"""
    import detail; ax = norm(b_ - a); see = (s.V0 @ s.GR).T @ V(0, 0, -1); e1 = norm(see - ax * (see @ ax) + 1e-6); e2 = np.cross(ax, e1); e2 = e2 if e2[1] > 0 else -e2
    def f(P, N): q = P - a; u = q @ ax; x, y = q @ e1, q @ e2; w = np.arctan2(y, x) * np.hypot(x, y); return detail.fish(u + L0, w, size, detail._n3(q + seed * 9., 7.0, seed) > thin - .02 * w)
    s.tex.append((tuple(groups), f))
def fist(s, m, mt, el, h, ax, k=.8, op=0., side=1, flat=None):
    """a hand at the end of the forearm el-h. closed round something that lies along ax, or open"""
    d = norm(h - el)
    if flat is not None: return hand(s, m(mt), h, norm(flat), V(0, -1, 0), .22, k, .5, side)
    if op: return hand(s, m(mt), h, d, norm(UP * .5 + V(.5, 0, 0) - d * .2), .12, k, .45, side)
    ax = norm(ax); s.group(.6); F = frame_from(d, ax); s.ell(m(mt), h + d * 1.2 * k, (4.2 * k, 5.0 * k, 3.6 * k), F); n = norm(np.cross(ax, d))
    for q in range(4): o = h + d * 3.4 * k + ax * (q - 1.5) * 2.3 * k; s.group(.2); s.ell(m(mt), o + n * 1.0 * k, (1.7 * k, 1.25 * k, 2.6 * k), F)
    s.group(.2); s.cone(m(mt), h + ax * 3.6 * k + n * 2 * k, h + d * 3.6 * k + ax * 3.4 * k + n * 2.4 * k, 1.5 * k, 1.1 * k); return h + d * 1.6

# ================================================================================================ THE SHINIGAMI
BLACK = ('#08070c', '#131119', '#201d2a', '#332f42', '#514b66'); BLACK2 = ('#060509', '#0e0c13', '#191621', '#292535', '#423c54'); PALE = ('#8f8c9c', '#bdbac8', '#e2e0e8', '#f5f4f8', '#ffffff'); HAIRB = ('#040408', '#0c0c14', '#171824', '#2a2c40', '#4d5272'); STEELK = ('#4a525e', '#7e8996', '#b8c4d0', '#e2eaf0', '#ffffff')
def katana(s, m, h, d, e, L=52):
    """h = the fist, d = along the blade, e = the side the edge is on (it curves away from the edge)"""
    d = norm(d); e = norm(e - d * (e @ d)); f = np.cross(d, e); s.group(.4); s.cone(m('wrapr'), h - d * 7.5, h + d * 5.2, 1.7, 1.8)
    for q in (-6, -3, 0, 3): s.group(.1); s.ell(m('gold'), h + d * q, (1.0, 2.0, 2.0), frame_from(d, e))
    s.group(.3); s.ell(m('gold'), h + d * 6.0, (1.0, 4.2, 4.2), frame_from(d, e)); n = 9; O, I = [], []
    for k in range(n + 1): u = k / n; c = h + d * (7 + (L - 7) * u) - e * (4.2 * u * u); w = 1.9 * (1 - .15 * u) if k < n else .05; O.append(c + e * w * (1 if k < n else -1)); I.append(c - e * 1.5 * (1 if k < n else 1))
    s.group(.15); [s.quad(m('steel'), O[k], O[k + 1], I[k + 1], I[k], .55) for k in range(n)]; return h + d * 12, h + d * L - e * 4.2
SHREST = K(y=8, x=0, lean=5, tw=4, sway=0, lag=2, hf=(15, 26, 25), hn=(12, 24, -25), df=(.74, -.60, .30), dn=(.76, -.58, -.26), ef=(-.5, -.8, 0), en=(-.5, -.8, 0), nod=3, eye=1, sf=1, sn=1, op=0, open=0, wide=0, rise=1)
def shinigami(anim, i, n):
    """a pale swordsman nobody has buried: a kabuki mask, hair to the hips, a long black cloak and two katanas. He never touches the ground"""
    s = Scene(1.50, 34, 7); m = Mats(K(skin=PALE, white_=PALE, robe=BLACK, robe2=BLACK2, kimono=('#0e0a10', '#1d1620', '#2c2331', '#433748', '#625268'), obi=('#3c0810', '#6a101c', '#9c1c2a', '#c43e44', '#e88a80'), hair=HAIRB, wrapr=('#2a0a10', '#4c121c', '#741e2a', '#9c3c42', '#c07070'), gold=('#5c3c10', '#94681c', '#c89a34', '#e8c864', '#fff0b4'), steel=STEELK, lining_=('#2a060c', '#4c0e16', '#701824', '#943038', '#b85c5c'))); m.l[m('robe')]['sh'] = .3
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); s.segs = []; p = dict(SHREST); p.update(y=8 + 1.6 * sn, sway=1.6 * sn, lag=2 + sn, hf=(15, 26 + .8 * sn, 25), hn=(12, 24 + .8 * sn, -25)); ST = ('sf', 'sn', 'op', 'open')
    if anim == 'walk': p.update(y=8 + 1.6 * math.sin(2 * a), lean=17, lag=11 + 2 * sn, sway=2.4 * cs, nod=-4, hf=(4, 25 + sn, 27), hn=(0, 24 - sn, -27), df=(-.10, -.86, .5), dn=(-.16, -.84, -.5))
    if anim == 'talk': k = (0, .8, 1, .4, .9, .6, 1, .3)[int(i) % 8]; p.update(lean=10 + 2 * k, nod=-2 + 6 * k, open=1, hf=(24, 34, 27), hn=(20, 32, -28), df=(.60, .55, .55), dn=(.62, .5, -.58), eye=.7 + .5 * k, lag=4)
    if anim == 'swing':
        T = [SHREST, K(lean=-4, tw=-18, y=9, hf=(-2, 50, 24), hn=(-4, 48, -26), df=(-.72, .66, .1), dn=(-.70, .68, -.1), ef=(.6, .7, 0), en=(.6, .7, 0), lag=-2, nod=2), K(lean=-9, tw=-26, y=10, hf=(-8, 53, 23), hn=(-8, 51, -26), df=(-.92, .36, .1), dn=(-.90, .40, -.1), ef=(.4, .9, 0), en=(.4, .9, 0), lag=-4, nod=1),
             K(lean=24, tw=16, y=6, x=8, hf=(34, 34, 6), hn=(32, 30, -10), df=(.95, -.10, -.28), dn=(.95, -.22, .20), ef=(-.1, -.9, -.3), en=(-.1, -.9, .3), lag=16, nod=-8, open=1), K(lean=26, tw=22, y=6, x=8, hf=(24, 16, -10), hn=(24, 14, 6), df=(.50, -.66, -.56), dn=(.54, -.70, .46), ef=(-.7, -.5, -.3), en=(-.7, -.5, .3), lag=13, nod=-8, open=1), K(lag=5)]
        p = keys(p, T, (0, 2.6, 5, 6, 7.2, 10), i, ST)
    if anim == 'ready': u = ss(i / 3); p.update(lean=5 + 17 * u, y=8 - 4 * u + sn * .5, tw=-14 * u, hf=(15 - 14 * u, 26 + 10 * u, 25), hn=(12 - 16 * u, 24 + 6 * u, -25), df=(.74 - 1.4 * u, -.6 + 1.1 * u, .3), dn=(.76 - 1.5 * u, -.58 + .5 * u, -.3), ef=(.2, .9, 0) if u > .5 else (-.5, -.8, 0), en=(.2, .9, 0) if u > .5 else (-.5, -.8, 0), lag=-4 * u, nod=-6 * u, eye=1 + .5 * u)
    if anim == 'flurry':      # both blades in turn, faster than one can see
        def arm(t, z): q = (.5 - .5 * math.cos(t)); fw = math.sin(t) > 0; return (6 + 32 * q, 30 + 22 * math.sin(t), z * (22 - 15 * q)), (norm(V(.30 + .7 * q, .85 * math.sin(t) + .1, z * -.25)) + 0), (0, -1 if fw else 1, 0)
        (h1, d1, e1), (h2, d2, e2) = arm(2 * a, 1), arm(2 * a + math.pi, -1); up = max(0, math.sin(2 * a + math.pi)); h2 = (h2[0] - 24 * up, h2[1] + 2 * up, h2[2] - 8 * up); d2 = norm(d2 + V(-1.15 * up, 0, 0)); p.update(lean=30, x=4, y=6 + sn, tw=16 * math.sin(2 * a), hf=h1, hn=h2, df=tuple(d1), dn=tuple(d2), ef=e1, en=e2, lag=22 + 2 * sn, nod=-14, open=1, eye=1.4, sway=2 * cs)
    if anim == 'whirl': p.update(y=9, lean=3, tw=0, hf=(6, 38, 30), hn=(-4, 34, -30), df=(.16, .06, .98), dn=(-.16, -.06, -.98), ef=(1, 0, 0), en=(-1, 0, 0), nod=0, lag=2, wide=1, eye=1.4, open=1); s.place(ry(-360.0 * i / n), V(0, 0, 0))
    if anim == 'toss':
        T = [SHREST, K(lean=20, y=4, hf=(18, 12, 22), hn=(16, 10, -22), df=(.5, -.84, .2), dn=(.5, -.84, -.2), lag=6, nod=-6), K(lean=-8, y=13, hf=(16, 66, 23), hn=(-6, 64, -27), df=(.12, .98, .1), dn=(.1, .98, -.1), ef=(1, 0, 0), en=(1, 0, 0), lag=0, nod=16, open=1), K(lean=-10, y=14, hf=(16, 68, 27), hn=(-9, 66, -30), sf=0, sn=0, op=1, nod=20, open=1, lag=-1), K(lean=-8, y=12, hf=(20, 63, 31), hn=(-14, 61, -33), sf=0, sn=0, op=1, nod=16, open=1)]
        p = keys(p, T, (0, 1.7, 3, 4, 5), i, ST)
    if anim == 'rain': p.update(y=12 + 2 * sn, lean=-8, hf=(20, 62 + 1.6 * sn, 31), hn=(-14, 60 + 1.6 * sn, -33), sf=0, sn=0, op=1, nod=14 + 2 * sn, eye=1.5, open=1, lag=1 + sn)
    fall = 0; cut = None
    if anim == 'death': fall = float(np.interp(i, range(12), (0, .05, .13, .25, .40, .56, .70, .81, .89, .93, .95, .95))); p.update(y=8 * (1 - fall), lean=4 - 18 * min(1, fall * 3) + 24 * fall, tw=0, hf=(18 + 16 * fall, 44 * (1 - fall) + 3, 26), hn=(-6 - 14 * fall, 42 * (1 - fall) + 3, -27), df=(.9, -.2 * (1 - fall), .4), dn=(-.8, -.2 * (1 - fall), -.5), nod=-14 + 24 * fall, sf=int(i < 2), sn=int(i < 2), op=int(i >= 2), open=1, eye=max(0, 1 - i * .19), lag=4, sway=0)
    if anim == 'climb':      # out of the hole: first the hands, then the head, then he hauls himself up. (What is under the ground is cut off)
        T = [K(rise=-.62, lean=26, hf=(16, 62, 24), hn=(14, 58, -24), sf=0, sn=0, op=1, nod=-20, eye=1.3, lag=0), K(rise=-.40, lean=30, hf=(27, 5, 26), hn=(23, 5, -26), sf=0, sn=0, op=1, nod=-24, eye=1.4), K(rise=-.18, lean=34, hf=(27, 3, 26), hn=(23, 3, -26), sf=0, sn=0, op=1, nod=-10, eye=1.4), K(rise=.30, lean=36, hf=(25, 3, 27), hn=(20, 3, -27), sf=0, sn=0, op=1, nod=2, eye=1.5, lag=3), K(rise=.72, lean=28, hf=(22, 6, 27), hn=(16, 6, -27), sf=0, sn=0, op=1, nod=4, eye=1.4, lag=5), K(rise=1, lean=8, hf=(17, 26, 27), hn=(12, 24, -27), sf=0, sn=0, op=1, nod=0, eye=1.2, lag=3)]
        p = keys(p, T, (0, 2, 5, 8.4, 11, 13), i, ST); cut = 0
    Yk = 1 - fall; T = ry(p['tw']) @ rz(-p['lean']); R0 = -64 * (1 - p['rise']); hip = V(p['x'], 30 * Yk + 3 + p['y'] + R0, 0); tl = lambda x, y, z: hip + T @ V(x, y * (Yk if fall else 1), z); lag, sw = p['lag'], p['sway']; fl = 1.4 if p.get('wide') else 1 + .5 * fall
    # ---- the kimono: narrow, crossed over the chest, running out in rags where his feet should be
    nq = 14; rows = []; foot = p['y'] * .9 + 1 + R0
    for r in range(6):
        u = r / 5; row = []; rr = np.interp(u, (0, .3, 1), (8.6, 8.8, 9.6 * fl))
        for q in range(nq + 1): an = T_ * q / nq; b_ = tl(0, 22 - 22 * min(1, u / .36), 0) if u < .36 else V(hip[0], (hip[1] - 1) * (1 - (u - .36) / .64) + foot * (u - .36) / .64, 0); row.append(b_ + (T if u < .36 else np.eye(3)) @ V(rr * math.cos(an), 0, rr * 1.08 * math.sin(an)) + V(-lag * u * u * .8, 0, sw * u * u))
        rows.append(row)
    s.group(1.2); gk = s.g; [s.quad(m('kimono'), rows[r][q], rows[r][q + 1], rows[r + 1][q + 1], rows[r + 1][q], 1.0) for r in range(5) for q in range(nq)]
    for q in range(nq): A, B = rows[5][q], rows[5][q + 1]; mid = (A + B) / 2; low = mid[1] - (5 + 3 * math.sin(q * 2.1 + 1)); s.tri(m('kimono'), A, B, V(mid[0] - lag * .22 + 1.2 * math.sin(a + q), max(1. + (R0 if cut is not None else 0), low), mid[2]), .8)
    c0 = tl(0, 0, 0); s.tex.append(((gk,), lambda P, N: (lambda d: np.where((d[:, 0] > 1) & (np.abs(np.abs(d[:, 2] + (d[:, 1] - 16) * .55)) < 1.2) & (d[:, 1] > 5), m('white_'), np.where(np.mod(np.arctan2(d[:, 2], d[:, 0] + lag * .3) * 4.4, 1.6) < .22, -1, 0)))((P - c0) @ T)))
    s.group(.8); s.ell(m('obi'), tl(0, 3.4, 0), (9.6, 3.9 * max(.35, Yk), 10.2), T); s.group(.4); s.chain(m('obi'), [tl(9.4, 3, -4), tl(10.4 - lag * .1, -6, -5), tl(9.6 - lag * .4, -17, -5 + sw)], [2.0, 2.2, 1.4]); s.group(.4); s.chain(m('obi'), [tl(9.4, 3, -3), tl(11.4 - lag * .1, -4, -2), tl(11 - lag * .4, -12, -1.6 + sw)], [1.8, 2.0, 1.2])
    # ---- the long cloak: open in front, a standing collar, torn at the hem
    G = []; na = 17
    for r in range(7):
        u = r / 6; row = []; R_ = np.interp(u, (0, .16, .4, 1), (8.4, 13.4, 14.6, 20.5 * fl)); y0 = 23.5 - 1.5 * u
        for q in range(na + 1):
            an = math.radians(np.interp(q / na, (0, 1), (58, 302)) + (10 * (1 - u) * (1 if q < na / 2 else -1) * 0)); x, z = R_ * math.cos(an) * (.92 + .10 * u * math.cos(q * math.pi)), R_ * 1.12 * math.sin(an) * (1 + .06 * u * math.cos(q * math.pi)); rag = (3 + 3.4 * math.sin(q * 2.3 + 1) + 2 * math.sin(q * 5.1)) if r == 6 else 0
            top = tl(-1.5, y0 - 26 * u, 0); w = ss((u - .12) / .7); b_ = top * (1 - w) + V(hip[0] - 2, (tl(0, 22, 0)[1]) * (1 - u) + (foot + 1) * u, 0) * w; row.append(b_ + (T * (1 - w) + np.eye(3) * w) @ V(x, 0, z) + V(-lag * 1.5 * u * u * (1.0 if x < 0 else .7), max(rag, -9) + (1.6 * math.sin(a + q * 1.1) if r > 4 and not fall else 0), sw * 1.4 * u * u))
        G.append(row)
    if fall or cut is not None:
        for row in G:
            for k_ in range(len(row)): row[k_] = V(row[k_][0], max(1.2, row[k_][1]) if fall else row[k_][1], row[k_][2])
    s.group(1.3); gc = s.g; [s.quad(m('robe'), G[r][q], G[r][q + 1], G[r + 1][q + 1], G[r + 1][q], 1.0) for r in range(6) for q in range(na)]
    for q in range(na): A, B = G[6][q], G[6][q + 1]; mid = (A + B) / 2; s.tri(m('robe'), A, B, V(mid[0] - lag * .4 + 1.6 * math.sin(a + q), max(1.0, mid[1] - (4 + 3 * math.sin(q * 1.7))) if cut is None else mid[1] - 4, mid[2]), .8)
    s.tex.append(((gc,), lambda P, N: (lambda w, up: np.where(w < .30, -2, np.where(w < .8, -1, np.where((w > 1.5) & (w < 1.8), -3, 0))))(np.mod(np.arctan2(P[:, 2], P[:, 0] + lag * .5 - hip[0]) * 6.5 + .5 * np.sin(P[:, 1] * .11), 2.4), P[:, 1])))
    s.group(1.6); [s.ell(m('robe'), tl(-.6, 21.4, z * 9.8), (7.8, 5.2, 6.8), T) for z in (-1, 1)]
    for z in (-1, 1): s.group(.5); s.quad(m('lining_'), tl(5.6, 20, z * 7.0), tl(-2, 23.0, z * 9.4), tl(-5, 31.0, z * 10.6), tl(4.0, 27.6, z * 9.0), .9); s.quad(m('robe2'), tl(5.2, 19.6, z * 7.8), tl(-2.6, 22.6, z * 10.4), tl(-5.8, 31.0, z * 11.6), tl(3.6, 27.4, z * 10.0), .9)
    # ---- neck, head, the mask, the hair
    HR = ry(22 + p['tw'] * .3) @ rz(-p['nod'] - p['lean'] * .35); c = tl(3.0, 40.5, 0) if not fall else tl(3, 37, 0) + V(0, 4 * fall, 0); hl = lambda x, y, z: c + HR @ V(x, y, z); s.group(1.2); s.cone(m('white_'), tl(.4, 20, 0), hl(-1, -7, 0), 4.6, 4.4); s.group(1.2); s.ell(m('white_'), hl(1.6, -1.6, 0), (10.4, 13.0, 10.2), HR); s.group(1.4); s.ell(m('hair'), hl(-2.6, 2.8, 0), (13.4, 13.6, 13.0), HR); s.ell(m('hair'), hl(1.6, 8.6, 0), (9.8, 6.8, 10.6), HR); hg = s.g
    def parted(P, N): q = (P - c) @ HR; w = np.mod(np.arctan2(q[:, 2], q[:, 0] + 3) * 9 + q[:, 1] * .05, 1.7); return np.where((np.abs(q[:, 2]) < .5) & (q[:, 1] > 6), -2, np.where(w < .26, -1, np.where((w > .9) & (w < 1.15), -3, 0)))
    s.tex.append(((hg,), parted))
    from kabuki import mask as kmask; kmask(s, m, hl, HR, c, p, 1.5, p['eye'])
    # his hair: heavy, straight, down to the hips; it lies on the shoulders and drags behind him when he moves
    L0 = [(6.4, 6.0, -10.2, 30, 2.6), (6.4, 6.0, 10.2, 29, 2.6), (9.6, 4.0, -8.6, 20, 1.5), (9.6, 4.0, 8.6, 19, 1.5)] + [(12.6 * math.cos(math.radians(q)) - 2.6, 3.0, 12.8 * math.sin(math.radians(q)), 44 + 8 * abs(math.cos(math.radians(q))), 3.9) for q in (-75, 75, -98, 98, -120, 120, -140, 140, -160, 160, 180)]
    gr = norm(V(-lag * .040, -1, sw * .05)) if not fall else norm(V(-.7, -.5, 0)); s.group(.9); hb = s.g
    for q, (x, y, z, L, r) in enumerate(L0):
        o = hl(x, y, z); n_ = 8; pts = [o]; L *= (1 if not fall else .6); cx = tl(-1, 20, 0)
        for k in range(1, n_ + 1):
            u = k / n_; b_ = pts[-1] + norm(gr + V(-lag * .05 * u - (.10 if x < 0 else 0), 0, .10 * math.sin(a + q * .8 + u * 3) * u)) * L / n_
            if x < 4 and not fall: d_ = (b_ - cx) @ T; R_ = 15.5 + 3 * u; q_ = math.hypot(d_[0], d_[2] * .92); b_ = b_ + (T @ V(d_[0], 0, d_[2])) * (R_ / q_ - 1) if -30 < d_[1] < 4 and q_ < R_ else b_      # (over the cloak, not through it)
            if fall: b_[1] = max(2.0, b_[1])
            pts.append(b_)
        if q < 4: s.group(.5)
        elif q == 4: s.g = hb; s.k = .9
        s.chain(m('hair'), pts, [r * (.9 + .25 * math.sin(math.pi * min(1, k / n_ * 1.3))) * (1 if k < n_ * .6 else 1 - ((k / n_ - .6) / .4) ** 1.5) + .3 for k in range(n_ + 1)])
    s.g = max(int(q_[1]) for q_ in s.P); s.tex.append(((hb,), lambda P, N: (lambda w: np.where(w < .30, -1, np.where((w > .9) & (w < 1.2), -3, 0)))(np.mod(np.arctan2(P[:, 2], P[:, 0] - c[0] + 6) * 9 + .3 * np.sin(P[:, 1] * .15), 1.8))))
    # ---- arms: wide sleeves pushed back to the elbow, white skin
    for z, h, d, e, sw_, sd in ((1, V(*p['hf']), p['df'], p['ef'], p['sf'], 1), (-1, V(*p['hn']), p['dn'], p['en'], p['sn'], -1)):
        sh = tl(0, 20.4, z * 11.6); h = h + V(p['x'] * .4, ((p['y'] - 8) + 9) if not fall else 9 * (1 - fall), 0) if anim != 'climb' or p['rise'] > .95 else h * V(1, 1, 1); el, h = ik(sh, h, 17.5, 18.5, T @ V(-.5, -.8, z * .6) if not fall else V(-.3, 0, z)); lo = lambda o: V(o[0], max(1.5, o[1]), o[2]) if fall else o; el = lo(el); u = norm(h - el); s.group(1.4); s.cone(m('robe'), sh, el, 5.6, 6.2); s.cone(m('robe'), el, el + u * 6.5, 6.2, 7.4); dn = norm(V(-.15, -1, 0)); s.quad(m('robe'), el + u * 6, el - u * 5, lo(el - u * 3 + dn * 15 + V(-lag * .3, 0, 0)), lo(el + u * 5 + dn * 10 + V(-lag * .3, 0, 0)), 2.2); s.group(); s.cone(m('lining_'), el + u * 6.2, el + u * 7.2, 6.4)
        s.group(.6); s.cone(m('white_'), el + u * 3, h - u * .5, 3.3, 2.3); d, e = norm(V(*d)), V(*e); g = fist(s, m, 'white_', el, h, d if not p['op'] else UP, .74, p['op'], sd, V(.93, -.30, .1 * z) if anim == 'climb' and .9 > p['rise'] > -.55 else V(.5, -.1, .9 * z) if fall > .5 else None)
        if sw_: s.segs.append(katana(s, m, g, d, e))
    s.pel = tl(0, 8, 0); s.cut = cut; return s, m.l, (560, 440, 280, 350), 3

# ================================================================================================ THE GARGOYLE
STONE = ('#34363e', '#575a64', '#7f838e', '#a9adb6', '#d6d9de'); STONE2 = ('#2c2e36', '#494c57', '#6a6e7a', '#8f939f', '#b9bdc7'); HARD = ('#565a5e', '#83878b', '#b2b5b6', '#d6d8d6', '#f6f6f2')
WINGS = dict(up=((-8, 34, 18), (-10, 58, 30), (-14, 90, 46), (-17, 72, 68), (-16, 46, 66), (-13, 24, 46), (-7, 4, 7)), mid=((-7, 27, 20), (-9, 38, 42), (-14, 44, 80), (-15, 22, 80), (-14, 2, 62), (-11, -4, 38), (-7, 2, 7)), down=((-4, 16, 22), (-3, 12, 44), (-4, -8, 74), (-6, -26, 60), (-8, -28, 42), (-9, -20, 24), (-7, 1, 7)),
             fold=((-14, 38, 13), (-16, 54, 15), (-30, -8, 19), (-27, -14, 15), (-23, -12, 11), (-18, -6, 9), (-8, 4, 6)), wrap=((2, 38, 25), (24, 47, 15), (32, -18, 1), (27, -24, 11), (14, -24, 20), (-2, -22, 23), (-12, -10, 14)), swept=((-16, 30, 14), (-28, 40, 26), (-64, 44, 40), (-60, 28, 42), (-48, 14, 34), (-32, 6, 22), (-8, 2, 7)))
def gargoyle(anim, i, n):
    """old church stone that flies: hunched, horned, a wing on each side as long as he is tall, two red lights in the skull"""
    s = Scene(1.42 * ZS[0], 34, 7); hard = 0; a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); s.segs = []; W = dict(mid=1.); fall = 0
    p = K(y=40, x=0, lean=26, tw=6, hf=(20, 12, 17), hn=(17, 8, -19), cf=.45, cn=.45, ff=(-6, -30, 8), fn=(-2, -32, -9), nod=-14, jaw=.15, eye=1, tail=0, ground=0)
    if anim in ('fly', 'walk'):
        f = math.cos(a); up = max(0, f); dn = max(0, -f); W = dict(up=up, down=dn, mid=1 - up - dn); p.update(y=40 - 3.0 * f, hf=(20, 12 - 2 * f, 17), hn=(17, 8 - 2 * f, -19), ff=(-12, -25 - 1.5 * f, 8), fn=(-4, -29 - 1.5 * f, -9), tail=6 * sn, lean=22 if anim == 'fly' else 34)
        if anim == 'walk': p.update(ff=(-15, -26, 8), fn=(-11, -29, -9), nod=-22)
    GR = K(y=25, lean=30, hf=(24, 10, 17), hn=(21, 6, -20), ff=(-3, -25, 12), fn=(9, -25, -13), nod=-22, ground=1, cf=.3, cn=.3)
    if anim == 'stand': p.update(GR); p.update(y=25 + .8 * sn, tail=5 * sn, hf=(24, 10 + sn, 17), hn=(21, 6 + sn, -20)); W = dict(fold=1)
    if anim == 'land': u = ss(i / 2.5); p.update(GR); p.update(y=np.interp(i, (0, 1.5, 5), (17, 14, 25)), lean=np.interp(i, (0, 1.5, 5), (44, 48, 30)), hf=(28, -6 + 3 * i, 18), hn=(26, -8 + 3 * i, -20), nod=np.interp(i, (0, 2, 5), (-10, -8, -22))); W = dict(up=1 - u, fold=u)
    if anim == 'roar': k = (.7, 1, .85, 1, .8, 1, .9, 1)[int(i) % 8]; p.update(GR); p.update(y=30 + .8 * sn, lean=4, hf=(18, 22 + 2 * sn, 32), hn=(12, 20 + 2 * sn, -34), cf=.1, cn=.1, nod=12 + 3 * sn, jaw=k, eye=1.4, tail=8 * sn); W = dict(up=.72, mid=.28)
    if anim == 'swoop':      # 0-1 drawn back in the air, 2-3 down with the talons first, 4 the rake, 5 rising again
        T = [K(lean=6, hf=(4, 34, 20), hn=(0, 32, -22), ff=(-4, -30, 8), fn=(0, -32, -9), nod=-6, jaw=.3, cf=.1, cn=.1), K(lean=-6, y=43, hf=(-8, 44, 20), hn=(-12, 42, -22), ff=(4, -28, 8), fn=(8, -30, -9), nod=2, jaw=.6, cf=.05, cn=.05), K(lean=52, y=36, hf=(34, 18, 15), hn=(33, 0, -18), ff=(-20, -18, 8), fn=(-18, -21, -9), nod=-34, jaw=1, eye=1.4, cf=.05, cn=.05), K(lean=54, y=34, hf=(38, 8, 14), hn=(33, -8, -17), ff=(-22, -16, 8), fn=(-20, -19, -9), nod=-36, jaw=1, eye=1.4, cf=.1, cn=.1), K(lean=44, y=36, hf=(18, -14, 8), hn=(16, -17, -10), nod=-26, jaw=.7, cf=.7, cn=.7), K(lean=30, y=40, nod=-16, jaw=.2)]
        p = keys(p, T, (0, 1, 2, 3, 4, 5), i); q_ = seq([(0, 1, 0), (0, 1, 0), (1, 0, 0), (1, 0, 0), (0, .3, .7), (0, .4, .6)], min(5, i)); W = dict(swept=q_[0], up=q_[1], down=q_[2])
    if anim == 'rock':      # a boulder over his head, then away with it
        T = [K(lean=4, y=41, hf=(8, 52, 12), hn=(5, 50, -14), nod=-2), K(lean=-4, y=42, hf=(4, 54, 12), hn=(1, 52, -14), nod=0, jaw=.4), K(lean=-12, y=43, hf=(-5, 55, 12), hn=(-8, 53, -14), nod=2, jaw=.7, eye=1.3), K(lean=40, y=39, hf=(38, 14, 17), hn=(32, 4, -18), nod=-20, jaw=1, eye=1.3), K(lean=48, hf=(28, -4, 12), hn=(26, -8, -14), nod=-26, jaw=.6), K(lean=30)]
        p = keys(p, T, (0, 1, 2, 3, 4, 5), i); f = math.cos(T_ * i / 6); W = dict(up=max(0, f), down=max(0, -f), mid=1 - abs(f)); p['rk'] = i < 2.6; p['cf'] = p['cn'] = .1 if p['rk'] else .3
    if anim == 'stone': u = ss(i / 3.2); hard = ss((i - 3) / 3); p.update(GR); p.update(y=25 - 3 * u, lean=30 - 14 * u, hf=(24 - 14 * u, 10 + 8 * u, 17 - 5 * u), hn=(21 - 12 * u, 6 + 8 * u, -20 + 6 * u), nod=-22 - 8 * u, eye=max(0, 1 - i / 3.4)); W = dict(fold=max(0, 1 - 2 * u), mid=0 if u > .5 else 2 * u * .4, wrap=max(0, 2 * u - 1) if u > .5 else 0); t_ = sum(W.values()); W = {k: v / t_ for k, v in W.items()} if t_ > .05 else dict(fold=1)
    if anim == 'stone' and i < 3.2: W = dict(fold=1 - u, wrap=u)
    if anim == 'death': fall = float(np.interp(i, (0, 2, 4, 6, 8, 11), (0, .06, .30, .75, .97, 1))); hard = ss((i - 3) / 5); p.update(y=40 * (1 - fall) + 11 * fall, lean=10 + 58 * fall, hf=(20 + 14 * fall, 26 - 32 * fall, 24), hn=(14 + 14 * fall, 24 - 32 * fall, -26), ff=(-6 - 22 * fall, -30 * (1 - fall) - 5 * fall, 10), fn=(-2 - 24 * fall, -32 * (1 - fall) - 5 * fall, -11), nod=10 - 30 * fall, jaw=.9, eye=max(0, 1 - i * .16)); W = dict(up=max(0, 1 - 1.6 * fall), swept=min(1, 1.6 * fall))
    mx = lambda A, B: tuple('#%02x%02x%02x' % tuple(int(round(int(x[k:k + 2], 16) * (1 - hard) + int(y[k:k + 2], 16) * hard)) for k in (1, 3, 5)) for x, y in zip(A, B))
    m = Mats(K(skin=mx(STONE, HARD), st=mx(STONE, HARD), st2=mx(('#262934', '#3a3e4c', '#4e5364', '#656a7c', '#828798'), HARD), crack=mx(('#1c1e26', '#2a2d37', '#3a3d49', '#4a4e5b', '#5c606e'), HARD), stw=mx(('#23252f', '#383b49', '#505566', '#6b7084', '#8d92a4'), HARD), moss=mx(('#26331a', '#3d5024', '#5a7034', '#7a9048', '#a0b268'), HARD), horn_=mx(('#22232a', '#3a3c45', '#565964', '#787c88', '#a2a6b0'), HARD), mouth_=('#0c0608', '#1a0a0c', '#2c1012', '#4a1a1a', '#6a2a26'), rock=('#3a3630', '#5e584e', '#867e70', '#aea693', '#d8d2c0')))
    T = ry(p['tw']) @ rz(-p['lean']); hip = V(p['x'], p['y'], 0); tl = lambda x, y, z: hip + T @ V(x, y, z)
    def rough(P, N): v = np.sin(P[:, 0] * .53 + 1.3) + np.sin(P[:, 1] * .47 + P[:, 2] * .31) + np.sin(P[:, 2] * .61 - P[:, 0] * .2 + 2); c_ = np.abs(np.sin(P[:, 0] * .21 + P[:, 1] * .16 + 1.6 * np.sin(P[:, 2] * .2 + P[:, 1] * .09))); return np.where((c_ < .035) & (v > -.6), -2, np.where(v > 2.25, -5, np.where(v < -2.2, -4, 0)))
    st = []
    def split(g, a, b, at, turn):      # one jagged crack part of the way round a limb, fixed to the limb
        u = norm(b - a); e1 = norm(np.cross(u, T @ V(1, 0, .2))); e2 = np.cross(u, e1); L = float(np.linalg.norm(b - a))
        def f(P, N): q = P - a; y = q @ u; w = (np.arctan2(q @ e2, q @ e1) - turn + math.pi) % math.tau - math.pi; z = np.abs((w * 2.2) % 2 - 1); return np.where((np.abs(y - L * at - 3.4 * w - 2.6 * z) < .8) & (np.abs(w) < 1.5), m('crack'), 0)
        s.tex.append(((g,), f))
    # ---- wings
    for z in (-1, 1):
        q = lambda k: sum(np.array(WINGS[w][k], float) * v for w, v in W.items()) * np.array((1, 1, z)); L = [tl(*(q(k) if fall < .8 else q(k) * np.array((1, .35, 1)))) for k in range(7)]
        if fall or p['ground']: L = [V(o[0], max(1.2, o[1]), o[2]) for o in L]
        r0 = tl(-6, 20, z * 6); el, wr, t1, t2, t3, t4, bs = L; s.group(.7); s.finger(m('stw'), r0, el, 4.6, 3.9, -.08); s.finger(m('stw'), el, wr, 3.9, 3.0, .08); s.cone(m('horn_'), wr, wr + norm(wr - el) * 7 + T @ V(3, 2, 0), 2.0, .4); st.append(s.g); s.group(.5); gw = s.g; st.append(gw)
        for t in (t1, t2, t3, t4): s.finger(m('stw'), wr, t, 2.4, .7, .08)
        s.group(.2); gm = s.g; st.append(gm); P_ = [t1, t2, t3, t4, bs]
        for A, B in zip(P_, P_[1:]): s.web(m('st2'), wr, A, B, .24, .7)
        s.tri(m('st2'), el, wr, bs, .7); s.tri(m('st2'), r0, el, bs, .7)
    # ---- legs: haunch, hock, talons
    for z, ft in ((1, V(*p['ff'])), (-1, V(*p['fn']))):
        h = tl(0, -1, z * 6); ft = V(hip[0], p['y'], 0) + ft; ft[1] = max(1.6, ft[1]); kn, ft = ik(h, ft, 15.5, 16.5, V(1, .35, z * .25)); s.group(1.4); s.cone(m('st'), h, kn, 7.0, 4.6); s.cone(m('st'), kn, ft + V(-1, 2, 0), 4.2, 2.9); st.append(s.g); split(s.g, h, kn, .55, 0.0 if z > 0 else math.pi)
        for q in (-1, 0, 1): d = norm(V(1, -.10 if p['ground'] or fall > .5 else -.75, q * .5)); s.group(.3); s.cone(m('st'), ft, ft + d * 6, 2.5, 1.9); s.cone(m('horn_'), ft + d * 6, ft + d * 11 - UP * 1.4, 1.8, .3)
        s.group(.2); s.cone(m('horn_'), ft, ft + V(-6, -.4, 0), 1.8, .4)
    # ---- tail
    b0 = tl(-6, -2, 0); tp = [b0, b0 + V(-9, -5, 0), b0 + V(-18, -8 - p['tail'] * .3, p['tail'] * .5), b0 + V(-27, -4 - p['tail'] * .5, p['tail']), b0 + V(-33, 4, p['tail'] * 1.3)]; tp = [V(o[0], max(2.2, o[1]), o[2]) for o in tp]; s.group(.6); s.chain(m('st'), tp, [4.2, 3.4, 2.7, 2.1, 1.6]); st.append(s.g); s.group(.2); e = tp[-1]; [s.tri(m('horn_'), e + V(-2, -1, 0), e + V(-9, 7, 0), e + V(0, 5, q * 5), .8) for q in (-1, 1)]
    # ---- trunk
    s.group(2.0); s.ell(m('st'), tl(0, 2, 0), (8.6, 7.4, 9.4), T); s.ell(m('st'), tl(1, 11, 0), (8.8, 9.0, 9.6), T); s.ell(m('st'), tl(0, 20, 0), (10.4, 8.8, 14.4), T); [s.ell(m('st'), tl(6.0, 20.4, z * 5.4), (5.2, 5.0, 5.8), T) for z in (-1, 1)]; [s.ell(m('st'), tl(-1, 24, z * 12), (7.6, 6.6, 7.0), T) for z in (-1, 1)]; st.append(s.g); gt = s.g; c0 = tl(0, 0, 0)
    s.tex.append(((gt,), lambda P, N: (lambda d: np.where((d[:, 0] > 4) & (np.abs(d[:, 2]) < .55) & (d[:, 1] > 2) & (d[:, 1] < 22), -1, np.where((d[:, 0] > 4) & (np.abs(d[:, 2]) < 6) & (d[:, 1] < 15) & (d[:, 1] > 1) & (np.abs(np.mod(d[:, 1], 4.4) - 2.2) < .45), -1, 0)))((P - c0) @ T)))
    for q in range(4): o = tl(-9.4 + .6 * abs(q - 1), 24 - 6.5 * q, 0); s.group(.2); s.cone(m('horn_'), o, o + T @ V(-6.5, 2.4, 0), 2.4, .4)
    # ---- head
    s.head = s.g + 1; HR = ry(20 + p['tw'] * .3) @ rz(-p['nod'] - p['lean'] * .5); c = tl(10.5, 36.5, 0); hl = lambda x, y, z: c + HR @ V(x, y, z); jw = 3.4 * p['jaw']; s.group(1.8); s.cone(m('st'), tl(2, 24, 0), hl(-3, -2, 0), 7.2, 6.4); s.ell(m('st'), hl(-1, 1.8, 0), (10.2, 9.6, 9.6), HR); s.ell(m('st'), hl(7.0, -1.6, 0), (6.6, 4.4, 6.0), HR); [s.ell(m('st'), hl(5.8, 4.4, z * 4.6), (4.6, 2.5, 4.2), HR @ rz(-10) @ rx(-z * 16)) for z in (-1, 1)]; st.append(s.g); hg = s.g
    for z in (-1, 1): s.ell(m('mouth_'), hl(8.6, 1.5, z * 4.3), (2.9, 2.1, 2.9), HR, op=1, k=0)
    JR = HR @ rz(-7 * p['jaw'] * 3.2); jl = lambda x, y, z: hl(-1, -4.6, 0) + JR @ V(x, y, z); s.group(.8); s.ell(m('st'), jl(6.2, -1.8, 0), (7.4, 2.6, 5.6), JR); s.ell(m('st'), jl(12, -2.2, 0), (2.8, 2.4, 3.2), JR); st.append(s.g); s.group(.2); s.ell(m('mouth_'), hl(6.4, -5.0 - jw * .3, 0), (6.6, 1.4 + jw, 5.0), HR)
    for z in (-1, 1): s.group(.1); s.cone(m('horn_'), jl(12, -.6, z * 3.2), jl(12.6, 5.0, z * 3.6), 1.3, .3); s.cone(m('horn_'), hl(12, -3.6, z * 2.2), hl(12.6, -7.4, z * 2.2), 1.1, .3)
    for z in (-1, 1):
        s.group(.4); s.chain(m('horn_'), [hl(-1, 9, z * 6), hl(-5, 17, z * 9.6), hl(-13, 21, z * 11), hl(-21, 19.5, z * 9)], [3.4, 2.8, 2.0, .5]); s.group(.3); s.tri(m('st'), hl(-2, 4, z * 9), hl(-5, -3, z * 9), hl(-14, 7, z * 17), 1.2); st.append(s.g)
    s.tex.insert(0, (tuple(st), rough)); E = [hl(10.4, 1.7, z * 4.4) for z in (-1, 1)]
    def worn(o, R, y0, seed):      # moss where the rain lies, and cracks. Both are fixed to him, so they move with him
        def f(P, N):
            q = (P - o) @ R; w = np.sin(q[:, 0] * .34 + seed) + np.sin(q[:, 2] * .42 + seed * 2) + .7 * np.sin(q[:, 1] * .5 + q[:, 2] * .2); k = np.abs(q[:, 2] * .8 + 3.0 * np.sin(q[:, 1] * .32 + seed) + 1.2 * np.sin(q[:, 1] * .9) - 5.5 * np.sign(q[:, 2])) < .95
            return np.where(((N @ R)[:, 1] - .45 * (N @ R)[:, 0] > .30) & (q[:, 1] > y0 + 1.6 * w), m('moss'), np.where(k & (w > -.9), m('crack'), 0))
        return f
    s.tex.append(((gt,), worn(c0, T, 19, 1.0))); s.tex.append(((hg,), worn(c, HR, 4.5, 2.2)))
    if p['eye'] > .1: lights(s, c, E, 3.1, k=min(1.25, p['eye']))
    s.head = (s.head, s.g, c); 
    # ---- arms, claws
    for z, h, cu in ((1, p['hf'], p['cf']), (-1, p['hn'], p['cn'])):
        sh = tl(1, 23, z * 14); h = V(*h) + V(hip[0], p['y'], 0); h[1] = max(3.5, h[1]); el, h = ik(sh, h, 17, 18, T @ V(-.7, -.5, z * .7)); d = norm(h - el); s.group(1.2); s.cone(m('st'), sh, el, 6.0, 4.4); s.ell(m('st'), (sh * .45 + el * .55), (6.4, 5.4, 5.4), frame_from(norm(el - sh), UP + V(.01, 0, 0))); s.cone(m('st'), el, h, 4.8, 3.2); st.append(s.g); split(s.g, sh, el, .5, 0.0 if z > 0 else math.pi); s.group(.2); s.cone(m('horn_'), el, el - d * 6 + V(-1, 0, 0), 2.2, .4); ax = norm(np.cross(d, UP + V(.02, 0, .01))); s.group(.6); s.ell(m('st'), h + d * 2.4, (4.6, 3.0, 4.4), frame_from(d, UP + V(.01, 0, 0)))
        tips = []
        for q in range(4): o = h + d * 5 + ax * (q - 1.5) * 2.5; dd = norm(d + ax * (q - 1.5) * .22 * (1 - cu)); e1 = o + norm(dd - UP * .8 * cu) * 4.6; s.group(.2); s.cone(m('st'), o, e1, 1.8, 1.5); t = e1 + norm(dd - UP * (.35 + 1.4 * cu)) * 7.4; s.cone(m('horn_'), e1, t, 1.5, .25); tips.append(t)
        s.group(.2); s.cone(m('horn_'), h + d * 2 - UP * 1.5, h + d * 6 - UP * 5, 1.6, .3); s.segs.append((h + d * 2, (tips[1] + tips[2]) / 2)); p['h%d' % z] = h + d * 6
    if p.get('rk'): boulder(s, m, (p['h1'] + p['h-1']) / 2 + V(0, 8, 0), 12.5)
    s.pel = tl(0, 8, 0); s.stone = 1; return s, m.l, (520, 420, 260, 330), 3
def boulder(s, m, c, r, R=np.eye(3), seed=3):
    g = np.random.RandomState(seed); s.group(1.4)
    for q in range(9): d = norm(g.normal(size=3)); s.box(m('rock'), c + R @ (d * r * .34), (r * g.uniform(.44, .62), r * g.uniform(.40, .58), r * g.uniform(.44, .62)), R @ ry(g.uniform(0, 360)) @ rz(g.uniform(0, 90)), 2.2)
    G = s.g; s.tex.append(((G,), lambda P, N: (lambda q: np.where(np.abs(np.sin(q[:, 0] * .5 + 1.5 * np.sin(q[:, 1] * .4))) < .10, -2, np.where(np.sin(q[:, 0] * .9) + np.sin(q[:, 2] * 1.1 + q[:, 1]) > 1.6, -3, 0)))((P - c) @ R)))

# ================================================================================================ THE MASKED MURDERER
MWOOD = ('#2c1a10', '#52331d', '#7f5430', '#a87848', '#d0a46c'); CLOAK = ('#070609', '#100e14', '#1b1821', '#2c2834', '#474152')
def axe(s, m, h, d, e, L=46, back=16):
    d = norm(d); e = norm(e - d * (e @ d)); f = np.cross(d, e); a, t = h - d * back, h + d * (L - back); s.group(.6); s.chain(m('shaft'), [a - e * 1.8, a + d * 6 - e * .4, h + d * 8 + e * .6, t], [2.6, 2.0, 2.0, 2.1]); s.group(.2); [s.cone(m('grip_'), h + d * q, h + d * (q + 1.6), 2.5) for q in (-10, -7, -4, 0, 3)]
    o = t - d * 4.6; s.group(.5); s.box(m('steel'), o - e * 1.2, (4.2, 4.0, 2.6), frame_from(e, d), .8); n = 6; P = []
    for k in range(n + 1): u = k / n * 2 - 1; P.append((o + e * 3 + d * u * 4.0, o + e * (15.6 - 2.4 * u * u) + d * (u * 10.6 - 1.4)))
    s.group(.2); [s.quad(m('steel'), P[k][0], P[k][1], P[k + 1][1], P[k + 1][0], 1.0) for k in range(n)]; s.tex.append(((s.g,), lambda P, N, o=o, e=e, d=d: (lambda x, y: np.where(x > 12.2 + 1.1 * np.sin(y * .45 + 1) + .8 * np.sin(y * 1.1), m('gore'), np.where(np.abs(x - 11.2) < .5, -3, 0)))((P - o) @ e, (P - o) @ d))); return h + d * 14, o + e * 14.5 + d * 6
def cleaver(s, m, h, d, e, k=1.0):
    d = norm(d); e = norm(e - d * (e @ d)); s.group(.5); s.cone(m('shaft'), h - d * 7 * k, h + d * 6 * k, 2.1 * k, 1.9 * k); [s.ell(m('steel'), h + d * q * k + np.cross(d, e) * -1.7 * k, (.7, .7, .7)) for q in (-4, 0, 4)]; s.group(.2); A, B, C, D = h + d * 6 * k - e * 2.6 * k, h + d * 29 * k - e * 3.4 * k, h + d * 30.5 * k + e * 11 * k, h + d * 7.5 * k + e * 10 * k; s.quad(m('steel'), A, B, C, D, .9 * k); o = h
    s.tex.append(((s.g,), lambda P, N: (lambda x, y: np.where(np.hypot(x - 26 * k, y + .2 * k) < 1.7 * k, m('hole'), np.where(y > (8.0 + 1.3 * np.sin(x * .42 / k) + .8 * np.sin(x * .95 / k)) * k, m('gore'), np.where(np.abs(y - 6.0 * k) < .5, -3, 0))))((P - o) @ d, (P - o) @ e))); return h + d * 6 * k, h + d * 30 * k + e * 10 * k
MUR = K(y=0, x=0, lean=9, tw=6, hf=(17, 30, 24), hn=(13, 26, -25), df=(.80, .56, .14), dn=(.70, .70, -.12), ef=(.55, -.8, 0), en=(.7, -.7, 0), ff=(-9, 0, 10, 0), fn=(10, 0, -11, 0), nod=-4, eye=1, sf=1, sn=1, op=0, sway=0, lag=2, cross=0)
def murderer(anim, i, n):
    """a mountain of a man in a black cloak, a mask hacked out of a plank, a woodcutter's axe in one hand and a cleaver in the other"""
    s = Scene(1.62 * ZS[0], 34, 7); m = Mats(K(skin=('#4a3230', '#74504a', '#a07668', '#c29a88', '#e0c0ac'), sk_=('#4a3230', '#74504a', '#a07668', '#c29a88', '#e0c0ac'), cloak=CLOAK, robe=CLOAK, pants=('#141014', '#231c22', '#352c34', '#4c414b', '#6a5e6a'), boot=('#0c0a0a', '#1a1514', '#2c2422', '#443936', '#665854'), belt=('#1c100a', '#341f14', '#523422', '#735036', '#987454'), steel=('#3c4048', '#686e78', '#9aa2ac', '#c8d0d8', '#f4f8fa'), gore=('#2e0608', '#560c10', '#84161a', '#ac302e', '#cc5a50'), hole='#141016', shaft=('#24140c', '#442818', '#6a4428', '#8e6440', '#b48c60'), grip_=('#1a1210', '#30221c', '#4c382e', '#6a5244', '#8c7260'), wood_=MWOOD, straw=('#4a3818', '#745a28', '#a08240', '#c6a860', '#e6d094'), white_=('#8c8474', '#b8b0a0', '#dcd6c6', '#efeadc', '#fffcf0'), paintr=('#4a0c0c', '#741414', '#a02420', '#c44a3a', '#e08068'), bone_='#d8ceb0', gold=('#5c4a20', '#8c7434', '#b89c50', '#dcc47c', '#f6e8b4')))
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); s.segs = []; p = dict(MUR); ST = ('sf', 'sn', 'op'); p.update(y=.8 * sn, hf=(17, 30 + sn, 24), hn=(13, 26 + sn, -25), sway=.8 * sn)
    if anim == 'walk':
        A, B = gait(i / n, 15, 6), gait(i / n + .5, 15, 6); p.update(y=-2.2 + 1.6 * math.cos(2 * a), lean=14, tw=6 + 9 * cs, ff=(A[0], A[1], 10, A[2]), fn=(B[0], B[1], -11, B[2]), hf=(13 - 7 * cs, 29 + sn, 25), hn=(11 + 7 * cs, 26 - sn, -26), nod=-7, lag=8 + 2 * sn, sway=2 * cs)
    if anim == 'talk': k = (0, .7, 1, .35, .85, .5, 1, .4)[int(i) % 8]; p.update(lean=8 + 3 * k, nod=-3 - 5 * k, hn=(15 + 3 * k, 24 + 4 * k, -25), eye=.9 + .4 * k)
    if anim == 'swing':      # the axe, over the head and down
        T = [MUR, K(lean=5, tw=14, hn=(-9, 42, -29), dn=(-.45, .88, -.12), en=(.88, .45, 0), nod=-2, lag=1), K(lean=0, tw=22, hn=(-4, 62, -25), dn=(-.55, .83, -.05), en=(.83, .55, 0), nod=0, lag=0), K(lean=-9, tw=34, hn=(-7, 66, -22), dn=(-.76, .64, -.05), en=(.64, .76, 0), nod=2, lag=-3, hf=(24, 34, 20)), K(lean=30, tw=-22, x=8, y=-6, hn=(40, 36, -9), dn=(.90, -.10, .10), en=(-.10, -.99, 0), ff=(-18, 0, 10, -14), fn=(20, 0, -11, 0), nod=-16, lag=15, hf=(2, 30, 27)), K(lean=36, tw=-28, x=9, y=-8, hn=(32, 13, -4), dn=(.62, -.72, .1), en=(-.74, -.66, 0), ff=(-18, 0, 10, -16), fn=(20, 0, -11, 0), nod=-18, lag=11, hf=(0, 30, 27)), K(lag=4)]
        p = keys(p, T, (0, 1, 2.6, 5, 6, 7.2, 10), i, ST)
    if anim == 'swing2':      # the cleaver, from low behind him flat across
        T = [MUR, K(lean=8, tw=-26, hf=(-4, 34, 29), df=(-.72, .30, .60), ef=(.6, .2, -.8), nod=0, lag=-2, hn=(18, 28, -24)), K(lean=4, tw=-40, hf=(-10, 38, 28), df=(-.88, .30, .34), ef=(.4, .2, -.9), nod=0, lag=-3, hn=(20, 30, -23)), K(lean=22, tw=36, x=8, y=-5, hf=(40, 40, 4), df=(.90, -.06, -.42), ef=(-.4, -.1, -.92), ff=(18, 0, 10, 0), fn=(-15, 0, -11, -14), nod=-12, lag=14, hn=(0, 26, -28)), K(lean=24, tw=50, x=8, y=-6, hf=(24, 34, -18), df=(.24, -.08, -.96), ef=(-.95, -.1, -.3), ff=(18, 0, 10, 0), fn=(-15, 0, -11, -14), nod=-12, lag=10, hn=(-2, 26, -28)), K(lag=4)]
        p = keys(p, T, (0, 2.6, 5, 6, 7.2, 10), i, ST)
    if anim == 'swing3':      # both together
        T = [MUR, K(lean=3, hf=(20, 46, 25), hn=(-9, 42, -29), df=(.45, .88, .1), dn=(-.45, .88, -.12), ef=(.88, -.45, 0), en=(.88, .45, 0), nod=0, y=1, lag=1), K(lean=-4, hf=(-2, 60, 24), hn=(-4, 60, -26), df=(-.5, .86, .1), dn=(-.5, .86, -.1), ef=(.86, .5, 0), en=(.86, .5, 0), nod=6, y=3, lag=-1), K(lean=-13, hf=(-10, 64, 22), hn=(-12, 64, -24), df=(-.84, .54, .1), dn=(-.84, .54, -.1), ef=(.54, .84, 0), en=(.54, .84, 0), nod=9, y=4, lag=-4, eye=1.4), K(lean=38, x=10, y=-9, hf=(42, 30, 9), hn=(40, 28, -12), df=(.90, -.30, -.1), dn=(.90, -.32, .1), ef=(-.3, -.95, 0), en=(-.3, -.95, 0), ff=(-19, 0, 11, -16), fn=(21, 0, -12, 0), nod=-20, lag=18, eye=1.4), K(lean=43, x=10, y=-12, hf=(32, 9, 12), hn=(30, 8, -14), df=(.6, -.78, 0), dn=(.6, -.78, 0), ef=(-.8, -.6, 0), en=(-.8, -.6, 0), ff=(-19, 0, 11, -18), fn=(21, 0, -12, 0), nod=-22, lag=12), K(lag=4)]
        p = keys(p, T, (0, 1, 2.6, 5, 6, 7.2, 10), i, ST)
    if anim == 'throw':
        T = [MUR, K(lean=0, tw=-24, hf=(-8, 56, 26), df=(-.62, .78, .1), ef=(.78, .62, 0), nod=0, hn=(20, 30, -22)), K(lean=-9, tw=-36, hf=(-16, 58, 25), df=(-.86, .50, .1), ef=(.5, .86, 0), nod=2, lag=-3, hn=(22, 32, -22), eye=1.3), K(lean=26, tw=30, x=6, y=-4, hf=(42, 44, 8), sf=0, op=2, ff=(-16, 0, 10, -14), fn=(18, 0, -11, 0), nod=-14, lag=14, hn=(0, 28, -27)), K(lean=20, tw=24, x=5, y=-3, hf=(38, 42, 10), sf=0, op=2, ff=(-15, 0, 10, -8), fn=(17, 0, -11, 0), nod=-10, lag=6, hn=(4, 28, -26))]
        p = keys(p, T, (0, 2, 4.4, 6, 8), i, ST)
    if anim == 'pull': p.update(lean=4 + sn, tw=20, hf=(34 + 1.6 * sn, 50 + 2 * cs, 14), sf=0, op=2, nod=-2, hn=(4, 27, -26), ff=(-14, 0, 10, 0), fn=(14, 0, -11, 0), eye=1.4 + .2 * sn, lag=2 + sn)
    if anim == 'flash': u = ss(i / 3); p.update(lean=9 - 5 * u, tw=0, hf=(17 - 2 * u, 30 + 10 * u, 24 - 32 * u), hn=(13 + 4 * u, 26 + 12 * u, -25 + 33 * u), df=(.8 - .7 * u, .56 + .3 * u, .14 - .7 * u), dn=(.7 - .6 * u, .7 + .1 * u, -.12 + .7 * u), nod=-4 - 6 * u, eye=1 + 1.1 * u, lag=2 + 3 * u); p['cross'] = u
    if anim == 'whirl': p.update(lean=6, tw=0, y=-3, hf=(5, 40, 31), hn=(-4, 38, -31), df=(.12, .02, .99), dn=(-.12, .02, -.99), ef=(1, 0, 0), en=(-1, 0, 0), ff=(-6, 0, 13, 0), fn=(6, 0, -13, 0), nod=-2, eye=1.4, lag=0); p['wide'] = 1; s.place(ry(-360.0 * i / n), V(0, 0, 0))
    fall = 0
    if anim == 'death': fall = float(np.interp(i, range(12), (0, .03, .08, .18, .32, .50, .72, .92, 1, .97, 1, 1))); p.update(tw=0, lean=6 - 8 * fall, hf=(20 - 24 * fall, 44 - 30 * fall, 28 + 8 * fall), hn=(10 - 12 * fall, 42 - 32 * fall, -30 - 6 * fall), df=(.5, .8, .2), dn=(.3, .9, -.2), sf=int(i < 3), sn=int(i < 3), op=int(i >= 3), nod=6 - 14 * fall, eye=max(0, 1 - i * .14), ff=(-4, 0, 10, 0), fn=(6, 0, -11, 0)); g_ = 88 * fall; pv = V(-8, 0, 0) * s.S; R = rz(g_); s.place(R, pv - R @ pv + V(-6 * fall, 17 * fall, 0))
    LG = 42; hip = V(p['x'], LG + p['y'], 0); T = ry(p['tw']) @ rz(-p['lean']); tl = lambda x, y, z: hip + T @ V(x, y, z); lag, sw = p['lag'], p['sway']
    # ---- legs
    for ft, z in ((p['ff'], 1), (p['fn'], -1)):
        h = hip + ry(p['tw'] * .4) @ V(0, 0, z * 6.4); an = V(ft[0], ft[1] + 6.4, ft[2]); kn, an = ik(h, an, 19.5, 19.5, V(1, .05, z * .3)); s.group(1.4); s.cone(m('pants'), h, kn, 8.2, 6.4); s.cone(m('pants'), kn, an + UP * 3, 6.2, 5.4); F = rz(ft[3]); s.group(1.0); s.cone(m('boot'), an + UP * 7, an, 5.8, 5.0); s.ell(m('boot'), an + F @ V(4.6, -2.6, 0), (9.4, 4.0, 5.2), F); s.ell(m('boot'), an + F @ V(-1, -2.2, 0), (5.4, 4.4, 5.0), F); s.box(m('boot'), an + F @ V(3.2, -5.4, 0), (9.6, 1.1, 4.8), F, .6)
    # ---- trunk
    s.group(2.4); s.ell(m('pants'), tl(0, 0, 0), (9.6, 7.4, 11.0), T); s.group(2.6); s.ell(m('robe'), tl(1, 8, 0), (12.4, 10.0, 13.0), T); s.ell(m('robe'), tl(.4, 20, 0), (12.8, 11.6, 16.4), T); gt = s.g; s.group(.8); s.ell(m('belt'), tl(.2, .8, 0), (11.4, 2.7, 12.6), T); s.group(.3); s.box(m('gold'), tl(11.0, .4, -1.6), (1.4, 3.0, 3.2), T, .6)
    s.group(.6); s.chain(m('belt'), [tl(4, 29, 9), tl(12.6, 18, 2), tl(11.4, 6, -8)], [1.7, 1.7, 1.7])      # a strap of teeth across his chest
    for q in range(6): o = tl(*(np.array((4, 29, 9.)) * (1 - q / 5) ** 2 + 2 * np.array((15.5, 18, 2.)) * (q / 5) * (1 - q / 5) + np.array((11.4, 6, -8.)) * (q / 5) ** 2)); s.group(.1); s.cone(m('white_'), o, o + T @ V(1.4, -4.4, 0), 1.2, .3)
    # ---- the cloak: over the shoulders, open in front
    G = []; na = 16; fl = 1.35 if p.get('wide') else 1
    for r in range(7):
        u = r / 6; R_ = np.interp(u, (0, .18, .45, 1), (11, 17.4, 17.6, 22.0 * fl)); w = ss((u - .15) / .7); row = []
        for q in range(na + 1): an = math.radians(72 + 216 * q / na); x, z = R_ * math.cos(an) * (.86 + .09 * u * math.cos(q * math.pi)), R_ * 1.10 * math.sin(an) * (1 + .05 * u * math.cos(q * math.pi)); rag = (2.5 + 3 * math.sin(q * 2.3 + 1)) if r == 6 else 0; b_ = tl(-2, 29 - 30 * u, 0) * (1 - w) + V(hip[0] - 3, tl(0, 29, 0)[1] * (1 - u) + 10 * u, 0) * w; row.append(b_ + (T * (1 - w) + np.eye(3) * w) @ V(x, 0, z) + V(-lag * 1.4 * u * u * (1. if x < 0 else .6), rag, sw * 1.6 * u * u))
        G.append(row)
    s.group(1.4); gc = s.g; [s.quad(m('robe'), G[r][q], G[r][q + 1], G[r + 1][q + 1], G[r + 1][q], 1.2) for r in range(6) for q in range(na)]
    for q in range(na): A, B = G[6][q], G[6][q + 1]; mid = (A + B) / 2; s.tri(m('robe'), A, B, mid + V(-lag * .3, -(3 + 2.6 * math.sin(q * 1.7)), 0), .8)
    s.tex.append(((gc,), lambda P, N: (lambda w: np.where(w < .28, -2, np.where(w < .8, -1, np.where((w > 1.5) & (w < 1.8), -3, 0))))(np.mod(np.arctan2(P[:, 2], P[:, 0] + lag * .5 - hip[0]) * 6.5 + .5 * np.sin(P[:, 1] * .11), 2.4))))
    s.group(2.4); [s.ell(m('robe'), tl(-1, 28.4, z * 13.4), (9.4, 6.6, 8.4), T) for z in (-1, 1)]; s.ell(m('robe'), tl(-2, 31, 0), (9, 5.4, 12), T)
    # ---- hood and mask
    s.head = s.g + 1; HR = ry(22 + p['tw'] * .3) @ rz(-p['nod'] - p['lean'] * .4); c = tl(6.0, 46.0, 0); hl = lambda x, y, z: c + HR @ V(x, y, z); s.group(3.0); s.ell(m('robe'), hl(-3.6, 1.8, 0), (13.6, 14.8, 13.6), HR); s.cone(m('robe'), hl(-6, 8, 0), hl(-16, 5, 0), 8.4, 3.4); s.cone(m('robe'), hl(-4, -7, 0), tl(-2, 29, 0), 11, 12); s.group(.8); s.chain(m('robe'), [hl(4.6, -13, -10.4), hl(6.4, -3, -12.8), hl(7.8, 7, -10.4), hl(9.0, 13.4, 0), hl(7.8, 7, 10.4), hl(6.4, -3, 12.8), hl(4.6, -13, 10.4)], [1.8, 2.2, 2.4, 2.8, 2.4, 2.2, 1.8])
    for q in range(15): t = math.radians(-128 + 256 * q / 14); o = hl(6.6, 13.2 * math.cos(t) - 1.0, 10.4 * math.sin(t)); dd = HR @ norm(V(.25, math.cos(t), math.sin(t) * 1.05)); s.group(.1); s.cone(m('straw'), o, o + dd * (5.4 + 2.6 * ((q * 7) % 3)) + UP * -1.2, 1.5, .4)      # dry grass all round it
    s.group(1.0); s.ell(m('wood_'), hl(6.2, .4, 0), (7.0, 15.6, 11.2), HR); s.ell(m('wood_'), hl(7.4, -8.4, 0), (6.2, 8.2, 8.0), HR); G_ = s.g; s.group(.6); s.chain(m('wood_'), [hl(12.4, 6.4, 0), hl(16.0, -1.0, 0), hl(16.4, -3.6, 0)], [1.7, 2.2, 2.8]); GN = s.g; s.group(.5)
    for z in (-1, 1): s.chain(m('wood_'), [hl(13.2, 7.0, z * 1.6), hl(13.0, 7.6, z * 5.4), hl(9.8, 5.4, z * 10.0)], [2.0, 2.3, 1.3])
    GB = s.g; c1 = c
    def grain(P, N): q = (P - c1) @ HR; v = np.mod(q[:, 2] * 1.0 + .7 * np.sin(q[:, 1] * .22 + 1), 3.1); cr = (np.abs(q[:, 2] + 3.4 + .8 * np.sin(q[:, 1] * .5)) < .42) & (q[:, 1] > 4); return np.where(cr, -2, np.where(v < .34, -1, np.where((v > 1.5) & (v < 1.8), -3, 0)))
    s.tex.append(((G_, GN, GB), grain))
    if s.pt(hl(12, 0, 0))[2] < s.pt(c)[2] - 1.0:
        def paint(z):
            H = [G_]; U = z.R * 1.62; g = lambda y, zz: z.fr(hl(6.2 + 7.0 * math.sqrt(max(.04, 1 - ((y - .4) / 16.4) ** 2 - (zz / 12.0) ** 2)), y, zz)); D = (16, 8, 8); W_ = (222, 214, 196); R_ = (158, 34, 30)
            for q in (-1, 1):
                z.poly([g(4.6, q * 1.9), g(5.6, q * 5.4), g(3.0, q * 9.2), g(-.6, q * 7.6), g(-.2, q * 3.0)], D, H)      # eye holes, hacked out
                for k_, y in enumerate((-3.0, -5.6, -8.2)): z.stroke([g(y, q * 4.6), g(y + 1.2, q * 9.4)], [1.2 * U, .5 * U], W_ if k_ % 2 == 0 else R_, H, .92)
                z.stroke([g(13.4, q * 3.0), g(9.0, q * 5.8)], [1.3 * U, .7 * U], W_, H, .9); z.stroke([g(12.0, q * 6.6), g(8.6, q * 8.8)], [1.1 * U, .5 * U], R_, H, .9)
            z.stroke([g(15, 0), g(9.4, 0)], [1.4 * U, .9 * U], R_, H, .95)
            up = [(-9.8, -6.4), (-9.2, -3.2), (-9.0, 0), (-9.2, 3.2), (-9.8, 6.4)]; lo = [(-13.2, 4.6), (-14.0, 0), (-13.2, -4.6)]; z.poly([g(*q) for q in up + lo], D, H)
            for k_ in range(5): x = -4.6 + 2.3 * k_; z.poly([g(-9.4, x - 1.0), g(-9.4, x + 1.0), g(-12.0, x)], W_, H); z.poly([g(-13.4, x - .2), g(-13.4, x + 1.6), g(-11.0, x + .8)], W_, H)
        s.hd.append(paint)
    if p['eye'] > .1: lights(s, c, [hl(12.4, 2.4, z) for z in (-5.0, 4.9)], 2.7, k=min(2.1, p['eye']), slant=.12)
    s.head = (s.head, s.g, c)
    # ---- arms: bare, thick, leather round the wrists
    for z, h, d, e, on, wp in ((1, V(*p['hf']), p['df'], p['ef'], p['sf'], cleaver), (-1, V(*p['hn']), p['dn'], p['en'], p['sn'], axe)):
        sh = tl(-.4, 25.6, z * 16.4); h = h + V(p['x'] * .5, p['y'] + 22, 0); el, h = ik(sh, h, 21, 22, T @ V(-.5, -.8, z * .6)); u = norm(h - el); s.group(1.6); s.cone(m('robe'), sh, sh + (el - sh) * .20, 8.4, 8.2); up = norm(el - sh); fl = u - up * (u @ up); fl = norm(fl) if np.linalg.norm(fl) > .15 else norm(V(.9, .2, 0)); ex = norm(-up + u * (up @ u) + 1e-6); A_, B_ = frame_from(up, fl), frame_from(u, ex)
        s.group(1.5); s.cone(m('sk_'), sh + (el - sh) * .08, el, 7.0, 5.0); s.ell(m('sk_'), sh + (el - sh) * .64 + fl * 2.7, (7.0, 4.7, 5.2), A_); s.ell(m('sk_'), sh + (el - sh) * .58 - fl * 2.5, (7.6, 4.0, 4.8), A_); s.cone(m('sk_'), el, h, 5.4, 4.0); s.ell(m('sk_'), el + (h - el) * .25 + ex * 1.8, (7.2, 4.6, 4.9), B_); s.ell(m('sk_'), el + (h - el) * .30 - ex * 1.6, (6.4, 3.8, 4.4), B_)      # biceps and triceps, and the two thick muscles of the forearm
        import detail; bw = brawn(s, sh, el, h, z, 5.6, 1.6); AL = detail.armlines(bw, z); s.tex.append(((s.g,), AL)); s.group(.4); s.cone(m('belt'), el + (h - el) * .74, h - u * .8, 5.6, 4.9); [s.cone(m('grip_'), el + (h - el) * q, el + (h - el) * (q + .06), 6.0) for q in (.78, .9)]
        op = p['op'] and not on; d, e = norm(V(*d)), V(*e); g = fist(s, m, 'sk_', el, h, d, 1.08, 1 if op else 0, z)
        if on: s.segs.insert(0 if z < 0 else len(s.segs), wp(s, m, g, d, e))
    if anim == 'swing': s.segs = s.segs[:1]
    if anim in ('swing2', 'throw'): s.segs = s.segs[1:]
    s.pel = tl(0, 10, 0); return s, m.l, (600, 460, 300, 350), 3
def bust(f, k, dy=0, eye=1):
    """only the head of one of them, 48 px square"""
    import hd, finish; ZS[0] = k; s, ml, _, _ = f('stand', 0, 8); ZS[0] = 1.0; a, b, c = s.head; s.P = [q for q in s.P if a <= int(q[1]) <= b]; x, y = s.pt(c)[:2]; finish.surfaces(s, ml, f.__name__, 1.0); return hd.pixels(s, ml, 48, 48, 23 - x, 25 + dy + y)
# ================================================================================================ THE SWAMP LURKER, and the small ones he calls
SCALE = ('#0e2418', '#1d4029', '#34623a', '#56864c', '#86ac66'); FISHB = ('#4a5a32', '#73844a', '#a3b06a', '#c8d094', '#e6e8c0'); MOSS = ('#1a260c', '#2e4014', '#4a5e20', '#6a7e30', '#90a24c'); FINC = ('#23382a', '#42684a', '#6c9c62', '#9cc684', '#cce8a8')
LUR = K(y=0, x=0, lean=20, tw=6, hf=(25, 12, 27), hn=(20, 8, -29), cf=.35, cn=.35, ff=(-9, 0, 12, 0), fn=(11, 0, -12, 0), nod=-10, jaw=.25, eye=1, sway=0, lag=2, rise=1)
def webhand(s, m, h, d, pal, cu, k=1.0, sd=1):
    """four long fingers with claws and skin between them"""
    d = norm(d); pal = norm(pal - d * (pal @ d) + 1e-6); ax = np.cross(d, pal) * sd; s.group(1.0 * k); s.ell(m('sc'), h + d * 2.4 * k, (5.6 * k, 3.6 * k, 6.2 * k), frame_from(d, pal)); J, E = [], []
    for q in range(4):
        z = q - 1.5; o = h + d * 5.4 * k + ax * z * 2.9 * k; f = norm(d + ax * z * .34 * (1 - .7 * cu) + pal * .25 * cu); b = o + f * 6.4 * k; g = norm(f + pal * (.25 + 1.0 * cu)); e = b + g * 6.0 * k; s.group(.4); s.chain(m('sc'), [o, b, e], [2.3 * k, 2.0 * k, 1.5 * k]); s.group(.2); s.cone(m('claw_'), e, e + norm(g + pal * .4) * 6.4 * k, 1.5 * k, .25); J.append(b); E.append(o * .1 + b * .35 + e * .55)
    s.group(.2)
    for q in range(3): r = (J[q] + J[q + 1]) / 2 * .55 + (h + d * 4 * k) * .45; s.web(m('fin_'), r, E[q], E[q + 1], .22, .5, 5); s.tri(m('fin_'), r, J[q], E[q], .5); s.tri(m('fin_'), r, J[q + 1], E[q + 1], .5)
    t = h + d * 1.5 * k - ax * 4.6 * k; u = norm(d * .6 - ax * .8 + pal * .3); s.group(.4); s.cone(m('sc'), t, t + u * 5.6 * k, 2.2 * k, 1.7 * k); s.group(.2); s.cone(m('claw_'), t + u * 5.6 * k, t + u * 10.4 * k + pal * 1.5 * k, 1.5 * k, .25); return h + d * 5 * k, h + norm(d + pal * .3) * 21 * k
def swampman(anim, i, n, small=0):
    """half fish, half lizard, as wide as a door: a crest of spines, gills, a mouth full of needles, a cloak of moss. small = one of his brood: thin, crooked, without the cloak"""
    S_ = (1.02 if small else 1.66) * ZS[0]; s = Scene(S_, 34, 7); m = Mats(K(skin=SCALE, sc=SCALE, belly_=FISHB, moss=MOSS, moss2=('#142208', '#263a10', '#40581c', '#61792c', '#8a9e48'), fin_=FINC, spine_=('#2a2c16', '#4a4c26', '#74743c', '#a09c5c', '#ccc68c'), claw_=('#5c5844', '#8c866a', '#bcb694', '#dedabc', '#f8f6e4'), mouth_=('#14060a', '#280c12', '#44141c', '#68242a', '#904044'), white_=('#8c8a70', '#bcb898', '#e0dcc0', '#f2f0dc', '#ffffff'), pants=SCALE))
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); s.segs = []; p = dict(LUR); cut = None; ST = (); p.update(y=.9 * sn, hf=(25, 12 + 1.4 * sn, 27), hn=(20, 8 + 1.4 * sn, -29), sway=sn, jaw=.25 + .12 * sn)
    if anim == 'walk':
        A, B = gait(i / n, 14, 6), gait(i / n + .5, 14, 6); p.update(y=-2 + 1.8 * math.cos(2 * a), lean=27, tw=6 + 11 * cs, ff=(A[0], A[1], 12, A[2]), fn=(B[0], B[1], -12, B[2]), hf=(24 - 11 * cs, 10 + 2 * sn, 27), hn=(20 + 11 * cs, 8 - 2 * sn, -29), nod=-15, lag=7 + 2 * sn, sway=2.4 * cs)
    if anim == 'swing':      # one huge arm, from behind his head across and down
        T = [LUR, K(lean=8, tw=-26, hf=(0, 52, 30), cf=.1, nod=-4, jaw=.6, lag=0, hn=(24, 10, -26)), K(lean=0, tw=-42, hf=(-14, 56, 28), cf=.05, nod=-2, jaw=.9, lag=-3, hn=(26, 12, -25)), K(lean=36, tw=34, x=8, y=-6, hf=(42, 18, 4), cf=.3, ff=(17, 0, 12, 0), fn=(-15, 0, -12, -14), nod=-20, jaw=1, lag=15, hn=(0, 12, -30)), K(lean=38, tw=48, x=9, y=-7, hf=(24, 2, -14), cf=.5, ff=(17, 0, 12, 0), fn=(-15, 0, -12, -14), nod=-20, jaw=.8, lag=11, hn=(-3, 12, -30)), K(lag=4)]
        p = keys(p, T, (0, 2.6, 5, 6, 7.2, 10), i * 10 / (n - 1), ST)
    if anim == 'wind':       # bent back, both arms behind him
        u = ss(i / 4); p.update(lean=20 - 34 * u + sn, y=-3 * u, x=-5 * u, hf=(25 - 41 * u, 12 + 20 * u, 27 + 5 * u), hn=(20 - 38 * u, 8 + 20 * u, -29 - 5 * u), cf=.05, cn=.05, ff=(-9 - 5 * u, 0, 12, 0), fn=(11 + 3 * u, 0, -12, 0), nod=-10 + 16 * u, jaw=.3 + .6 * u, eye=1 + .4 * u, lag=-4 * u)
    if anim == 'lunge':      # flat out through the air, claws first
        p.update(lean=62, y=-9 + 1.5 * sn, x=2, hf=(50, 13 + 1.5 * sn, 21), hn=(45, 4 - 1.5 * sn, -25), cf=.1, cn=.1, ff=(-34, 9, 11, -40), fn=(-30, 5, -11, -36), nod=-42, jaw=1, eye=1.4, lag=20 + 3 * sn)
    if anim == 'cry':        # head back, arms wide: it calls
        u = ss(i / 2.2); k = (.8, 1, .85, 1, .9, 1, .85, 1)[int(i) % 8]; p.update(lean=20 - 36 * u, y=2 * u, hf=(25 - 12 * u, 12 + 30 * u + 2 * sn, 27 + 12 * u), hn=(20 - 16 * u, 8 + 32 * u - 2 * sn, -29 - 12 * u), cf=.05, cn=.05, nod=-10 + 42 * u, jaw=k * u + .25 * (1 - u), eye=1 + .5 * u, lag=-3)
    if anim == 'climb':
        T = [K(rise=-.55, lean=34, hf=(22, 48, 28), hn=(18, 44, -30), cf=.1, cn=.1, nod=-22, jaw=.1, eye=1.3, lag=0), K(rise=-.38, lean=38, hf=(34, 4, 30), hn=(29, 4, -31), cf=.4, cn=.4, nod=-26, eye=1.3), K(rise=-.05, lean=42, hf=(34, 3, 30), hn=(29, 3, -31), cf=.5, cn=.5, nod=-24, eye=1.4, jaw=.4), K(rise=.38, lean=42, hf=(32, 3, 30), hn=(26, 3, -31), cf=.5, cn=.5, nod=-14, jaw=.7, lag=3), K(rise=.78, lean=36, hf=(29, 5, 30), hn=(23, 5, -31), cf=.4, cn=.4, nod=-14, jaw=.6, lag=4), K(rise=1, lean=22, hf=(25, 12, 28), hn=(20, 8, -29), nod=-10, jaw=.3, lag=3)]
        p = keys(p, T, (0, 2, 5, 8.4, 11, 13) if n > 10 else (0, 1, 3, 5, 6, 7), i, ST); cut = 0
    fall = 0
    if anim == 'death': fall = float(np.interp(i, (0, 2, 4, 6, 8, 11) if n > 9 else (0, 1.4, 2.8, 4.2, 5.6, 7), (0, .08, .34, .78, .98, 1))); p.update(tw=0, lean=8 - 6 * fall, hf=(20 - 24 * fall, 46 - 36 * fall, 30 + 8 * fall), hn=(12 - 14 * fall, 44 - 36 * fall, -31 - 7 * fall), cf=.1, cn=.1, nod=14, jaw=.9, eye=max(0, 1 - 1.3 * fall), ff=(-4, 0, 12, 0), fn=(6, 0, -12, 0)); pv = V(-8, 0, 0) * s.S; R = rz(88 * fall); s.place(R, pv - R @ pv + V(-6 * fall, 17 * fall * S_ / 1.66, 0))
    if anim == 'hurt': h = hk(i); p.update(lean=20 - 38 * h, tw=6 - 18 * h, x=-5 * h, y=-3 * h, hf=(25 - 3 * h, 12 + 24 * h, 27 + 5 * h), hn=(20 - 20 * h, 8 + 22 * h, -29 - 5 * h), cf=.1, cn=.1, nod=-10 + 24 * h, jaw=.2 + .8 * h, lag=-6 * h)
    if anim == 'drained': p.update(lean=-12 - 3 * (i % 2), nod=14, hf=(12, 6, 28), hn=(6, 4, -30), jaw=.9)
    LG = 36; w_ = .74 if small else 1.0; R0 = -70 * (1 - p['rise']); hip = V(p['x'], LG + p['y'] + R0, 0); T = ry(p['tw']) @ rz(-p['lean']); tl = lambda x, y, z: hip + T @ V(x, y, z * w_); lag, sw = p['lag'], p['sway']; body = []
    # ---- tail
    b0 = tl(-8, 0, 0); tp = [b0] + [b0 + V(*(np.array(u_) * (1 - fall) + np.array(v_) * fall)) for u_, v_ in (((-11, -7, sw), (-1, -12, 4)), ((-22, -15 - lag * .1, sw * 2.4), (1, -24, 9)), ((-33, -19, sw * 4), (2, -35, 15)), ((-44, -17, sw * 6), (1, -45, 21)))]; tp = [V(o[0], max(3. + R0, o[1]) if not fall else o[1], o[2]) for o in tp]; s.group(.9); s.chain(m('sc'), tp, [7.4 * w_ + 1, 6.0 * w_ + .6, 4.4 * w_ + .4, 2.9 * w_, 1.0]); body.append(s.g); s.group(.2); [s.web(m('fin_'), (tp[k] + tp[k + 1]) / 2 - V(0, 2, 0), tp[k] + V(-3, (8, 9, 8, 5)[k], 0), tp[k + 1] + V(-3, (9, 8, 5, 2)[k], 0), .2, .6, 5) for k in range(4)]
    # ---- legs: thick, bent, webbed feet
    for ft, z in ((p['ff'], 1), (p['fn'], -1)):
        h = hip + ry(p['tw'] * .4) @ V(0, -1, z * 7.4 * w_); an = V(ft[0], ft[1] + 6 + R0, ft[2] * w_); kn, an = ik(h, an, 18, 18, V(1, .1, z * .45)); s.group(1.8); s.cone(m('sc'), h, kn, 9.4 * w_, 6.8 * w_); s.cone(m('sc'), kn, an, 6.6 * w_, 4.6 * w_); body.append(s.g); F = rz(ft[3]); o = an + F @ V(0, -2.6, 0); s.group(.8); s.ell(m('sc'), o + F @ V(2, 0, 0), (7.4, 3.6, 5.4 * w_), F); body.append(s.g); tt = []
        for q in (-1, 0, 1): e = o + F @ V(14 - abs(q) * 2, -2.0, q * 7.4); s.group(.3); s.cone(m('sc'), o + F @ V(4, 0, q * 2.6), e, 2.7, 1.6); s.group(.2); s.cone(m('claw_'), e, e + F @ V(5.4, -.6, q * 1.4), 1.6, .3); tt.append(e)
        s.group(.2); [s.web(m('fin_'), o + F @ V(5, -.6, 0), tt[k], tt[k + 1], .16, .6, 5) for k in (0, 1)]
    # ---- trunk: a barrel of scales, a pale belly
    s.group(3.0); s.ell(m('sc'), tl(0, 1, 0), (11.4 * w_ + 1, 9, 12.4), T); s.ell(m('sc'), tl(.6, 11, 0), (13.4 * w_, 11.4, 14.4), T); s.ell(m('sc'), tl(-1, 23, 0), (14.4 * w_, 12.4, 19.4), T); [s.ell(m('sc'), tl(-1, 28, z * 16), (10.0 * w_, 9.0 * w_, 9.4), T) for z in (-1, 1)]; gt = s.g; body.append(gt); c0 = tl(0, 0, 0); bl = m('belly_')
    def front(P, N): d = (P - c0) @ T; w = (8.4 - .012 * (d[:, 1] - 12) ** 2) * w_; b_ = (d[:, 0] > 3) & (np.abs(d[:, 2]) < w) & (d[:, 1] > -3) & (d[:, 1] < 27); return np.where(b_, np.where(np.abs(np.mod(d[:, 1] + 1, 5.2) - 2.6) < .42, -2, bl), 0)
    s.tex.append(((gt,), front))
    for q in range(5): o = tl(-13.0 * w_ + .5 * abs(q - 1), 32 - 7.6 * q, 0); L = (11, 14, 13, 10, 7)[q] * w_; s.group(.3); s.cone(m('spine_'), o, o + T @ V(-L, L * .55, 0), 2.6 * w_, .4)
    [s.web(m('fin_'), tl(-9 * w_, 28 - 7.6 * q, 0), tl(-13 * w_, 32 - 7.6 * q, 0) + T @ V(*(np.array((-.8, .45, 0)) * (11, 14, 13, 10, 7)[q] * w_)), tl(-13 * w_, 24.4 - 7.6 * q, 0) + T @ V(*(np.array((-.8, .45, 0)) * (11, 14, 13, 10, 7)[q + 1] * w_)), .2, .6, 5) for q in range(4)] if not fall else None
    # ---- the cloak: moss in thick wet clumps over the shoulders and down his back, holes in it, weed hanging off
    if not small:
        G = []; na = 15
        for r in range(6):
            u = r / 5; R_ = np.interp(u, (0, .2, .5, 1), (11, 19, 20.5, 21)); w = ss((u - .15) / .75); row = []
            for q in range(na + 1): an = math.radians(82 + 196 * q / na); x, z = R_ * math.cos(an) * .84, R_ * 1.12 * math.sin(an); lump = 1.5 * math.sin(q * 1.9 + r * 2.3); b_ = tl(-2, 32 - 28 * u, 0) * (1 - w) + V(hip[0] - 4, tl(0, 32, 0)[1] * (1 - u) + (16 + R0) * u, 0) * w; row.append(b_ + (T * (1 - w) + np.eye(3) * w) @ V(x - lump * .5, lump * .5, z) + V(-lag * 1.3 * u * u, 0, sw * 1.4 * u * u))
            G.append(row)
        s.group(2.2); gc = s.g
        for r in range(5):
            for q in range(na):
                if (r, q) in ((3, 4), (4, 4), (4, 9), (3, 10), (4, 12), (2, 7)): continue      # (holes)
                s.quad(m('moss'), G[r][q], G[r][q + 1], G[r + 1][q + 1], G[r + 1][q], 1.7)
        for q in range(na + 1): o = G[5][q] if q not in (4, 5, 9, 10, 12, 13) else G[3][q]; s.group(.5); s.chain(m('moss2' if q % 3 == 0 else 'moss'), [o, o + V(-lag * .2, -5, 0), o + V(-lag * .45 + sw, -9 - 5 * ((q * 7) % 3) / 2, 0)], [2.8, 2.1, .5])
        g_ = np.random.RandomState(4)
        for q in range(26): r, c_ = g_.randint(0, 5), g_.randint(0, na); o = (G[r][c_] + G[r + 1][c_ + 1]) / 2; s.group(1.0); s.ell(m('moss2' if q % 3 == 0 else 'moss'), o, (g_.uniform(2.6, 4.6), g_.uniform(2.4, 3.8), g_.uniform(2.6, 4.6)))
        s.group(1.6); [s.ell(m('moss'), tl(-1 + 2 * math.sin(q * 2.1), 33.4 + 1.4 * math.sin(q * 1.3), -20 + 5.0 * q), (6.0, 4.6, 5.4), T) for q in range(9)]
        for q in range(7): o = tl(7 - abs(q - 3) * 1.6, 31, -15 + 5 * q); s.group(.4); s.chain(m('moss2' if q % 2 else 'moss'), [o, o + V(1, -5, 0), o + V(.4 - lag * .1, -10 - 4 * ((q * 5) % 3) / 2, 0)], [2.8, 2.0, .5])
    # ---- head: broad, flat, a jaw like a pike's
    s.head = s.g + 1; HR = ry(20 + p['tw'] * .3) @ rz(-p['nod'] - p['lean'] * .5); c = tl(13 if not small else 9, 40 if not small else 37, 0); hl = lambda x, y, z: c + HR @ V(x, y, z); jw = p['jaw']; hs = []; s.group(2.6); s.cone(m('sc'), tl(2, 28, 0), hl(-4, -2, 0), 10.4 * w_ + 1, 9.4); s.ell(m('sc'), hl(-1, 2.4, 0), (12.6, 10.4, 12.0), HR); s.ell(m('sc'), hl(9.6, .4, 0), (9.6, 5.6, 9.0), HR); s.ell(m('sc'), hl(15, -.6, 0), (6.0, 4.0, 7.0), HR); [s.ell(m('sc'), hl(5.4, 6.8, z * 7.0), (5.6, 3.8, 4.4), HR @ rz(-8)) for z in (-1, 1)]; hs.append(s.g); hg = s.g
    s.group(.3); s.ell(m('mouth_'), hl(9.5, -5.4 - 2.6 * jw, 0), (9.0, 1.8 + 4.4 * jw, 7.6), HR); JR = HR @ rz(-22 * jw); jl = lambda x, y, z: hl(-2, -5.6, 0) + JR @ V(x, y, z); s.group(1.4); s.ell(m('sc'), jl(9, -2.8, 0), (11.4, 3.4, 8.2), JR); s.ell(m('sc'), jl(16, -2.6, 0), (5.4, 2.8, 6.4), JR); hs.append(s.g)
    s.tex.append(((s.g,), lambda P, N: np.where(((P - jl(0, 0, 0)) @ JR)[:, 1] < -3.6, bl, 0)))
    for q in range(8): z = -6.6 + 13.2 * q / 7; x = 20.4 - .16 * z * z; s.group(.1); s.cone(m('white_'), hl(x - 1.4, -2.6, z), hl(x - .8, -6.6 - (q % 2) * 1.6, z), 1.15, .2); s.cone(m('white_'), jl(x - 1.6, -.8, z * .92), jl(x - 1.0, 3.0 + ((q + 1) % 2) * 1.6, z * .92), 1.1, .2)
    for z in (-1, 1):      # ears of fin, gills
        T3 = [hl(-9, 16, z * 17), hl(-15, 7, z * 21), hl(-12, -3, z * 18)]; o = hl(-3, 1.4, z * 10.4); s.group(.2); [s.web(m('fin_'), o, x_, y_, .24, .6, 6) for x_, y_ in zip(T3, T3[1:])]; s.group(.2); [s.finger(m('spine_'), o, x_, 1.5, .35, .06) for x_ in T3]
    cr = [hl(8, 11.6, 0), hl(3, 20, 0), hl(-5, 22, 0), hl(-13, 18, 0), hl(-18, 9, 0)]; o = hl(-3, 6, 0); s.group(.2); [s.web(m('fin_'), o, x_, y_, .16, .8, 6) for x_, y_ in zip(cr, cr[1:])]; s.group(.2); [s.finger(m('spine_'), o, x_, 1.7, .4, .05) for x_ in cr[1:]]
    s.tex.append(((hg,), lambda P, N: (lambda q: np.where((q[:, 0] < 2.4) & (q[:, 0] > -7) & (np.abs(q[:, 2]) > 7.5) & (q[:, 1] < 1.5) & (np.abs(np.mod(q[:, 0], 2.8) - 1.4) < .42), -2, np.where((np.abs(np.abs(q[:, 2]) - 2.4) < .8) & (q[:, 0] > 17.4) & (q[:, 1] > .8), m('mouth_'), 0)))((P - c) @ HR)))
    s.head = (s.head, s.g, c)
    if p['eye'] > .1: lights(s, c, [hl(9.8, 5.2, z) for z in (-6.4, 6.4)], (3.4 if not small else 2.5) * (ZS[0] if ZS[0] < 1 else 1), core=((255, 196, 20), (255, 236, 90), (40, 30, 6)), k=min(1.4, p['eye']), slit=1.35, slant=.30)
    # ---- arms: too long, a fin along each forearm
    k_ = .82 if small else 1.08
    for z, h, cu in ((1, p['hf'], p['cf']), (-1, p['hn'], p['cn'])):
        sh = tl(1, 27, z * 18.6); h = V(h[0], h[1], h[2] * w_) + V(p['x'] * .5, p['y'] + (16 if anim != 'climb' or p['rise'] > .95 else 1), 0); L1, L2 = (20, 23) if not small else (17, 20); el, h = ik(sh, h, L1, L2, T @ V(-.7, -.45, z * .75) if anim != 'climb' else V(-.6, .7, z * .6)); d = norm(h - el); s.group(1.6); s.cone(m('sc'), sh, el, 8.4 * w_, 5.6 * w_); s.group(1.2); s.cone(m('sc'), el, h, 6.8 * w_, 4.0 * w_ + .4); body.append(s.g); scaly(s, (s.g - 1,), sh, el, 0, 3.3 if not small else 3.0, 3 + z); scaly(s, (s.g,), el, h, 1.2, 3.1 if not small else 2.8, 6 + z); bk = norm(np.cross(d, V(0, 0, 1)) * (1 if d[0] > 0 else -1) + V(-.3, .5, 0)); s.group(.2)
        P0 = [el + d * L2 * t for t in (0, .3, .6, .85)]; tp_ = [o + bk * l - d * 4 for o, l in zip(P0, (9.6, 11.6, 9.0, 5.4))]; [s.web(m('fin_'), (P0[q] + P0[q + 1]) / 2, tp_[q], tp_[q + 1], .2, .6, 5) for q in range(3)]; s.group(.2); [s.finger(m('spine_'), o, t, 1.4, .3, .05) for o, t in zip(P0, tp_)]
        s.segs.append(webhand(s, m, h, d if not (anim == 'climb' and .95 > p['rise'] > -.5) else V(.92, -.3, .1 * z), V(.35, -1, 0) if anim != 'climb' else V(0, -1, 0), cu, k_, z))
    if anim == 'swing': s.segs = s.segs[:1]
    s.pel = tl(0, 10, 0); s.cut = cut; return s, m.l, (620, 440, 310, 340) if not small else (400, 300, 200, 230), 3
def lurker(anim, i, n): return swampman(anim, i, n)
def lurkling(anim, i, n): return swampman(anim, i, n, 1)
NEW = dict(lurker=lurker, lurkling=lurkling, shinigami=shinigami, gargoyle=gargoyle, murderer=murderer)
