"""The fourth Frighter minion of every stage: bloated corpse, scarab swarm, living stump, blood priestess, tesla zombie, sewn beast, lantern ghost, barnacle brute, magma crawler, fallen choirboy, bog leech, hunchbacked butler, pickpocket monkey."""
import math
import numpy as np
from core import *
from creatures import Mats, Scene
from flesh import hand, strand, gait, turn, rags, ringpts, hang, lock
from monsters import lights, K, UP, T_, ss
import monsters
from swamp import tip, FALL8, world
WHITE_ = ('#8c8878', '#b8b4a2', '#e0dccb', '#f4f1e4', '#ffffff'); DARK_ = ('#08070c', '#131119', '#201d2a', '#332f42', '#514b66')
# ------------------------------------------------------------------------------------------------ parts they share
def body(p, H): hip = V(p.get('x', 0), H + p.get('y', 0), 0); R = rx(p.get('roll', 0)) @ ry(p.get('tw', 0)) @ rz(-p.get('lean', 0)); return hip, R, (lambda x, y, z: hip + R @ V(x, y, z))
def skull(p, c, yaw=22): HR = ry(yaw + p.get('turn', 0)) @ rx(p.get('tilt', 0)) @ rz(-p.get('nod', 0)); return HR, (lambda x, y, z: c + HR @ V(x, y, z))
def dome(rx_, ry_, rz_, x0=0, y0=0):
    """the point of a rounded face that lies at height y, z to the side"""
    return lambda y, z: (x0 + rx_ * math.sqrt(max(.02, 1 - ((y - y0) / ry_) ** 2 - (z / rz_) ** 2)), y, z)
# ------------------------------------------------------------------------------------------------ how they move
HK = (.8, 1., .7, .3)
def keys(p, T, at, i):      # (what only one of the key poses speaks of is nought in the others)
    p = dict({x: 0. for q in T for x in q}, **p); return monsters.keys(p, T, list(at), i)
def hk(i): return float(np.interp(i, range(4), HK))      # how hard a blow still throws him back
def mix(p, q, k):
    """the pose p on its way to q"""
    for x, v in q.items():
        if isinstance(v, tuple): o = p.get(x, v); p[x] = tuple(a + (b - a) * k for a, b in zip(o, v))
        else: o = p.get(x, 0); p[x] = o + (v - o) * k
    return p
def more(p, q, k=1.):
    for x, v in q.items():
        if x in p or not isinstance(v, tuple): p[x] = tuple(a + b * k for a, b in zip(p[x], v)) if isinstance(v, tuple) else p.get(x, 0) + v * k
    return p
def walk(p, i, n, L, up, w, y, roll=2., bob=.9, c=0, sw=0, heel=26):
    """both feet of a walk, the weight over the foot that stands, the arms against the legs"""
    t = i / n
    for q, u, z in (('ff', 0, 1), ('fn', .5, -1)): x, l, pit = gait(t + u, L, up, 16, heel); p[q] = (c + x, y + l, z * w, pit)
    p['roll'] = -roll * math.cos(T_ * (t - .79)); p['y'] = p.get('y', 0) + bob * math.cos(2 * T_ * (t - .29)); q = math.cos(T_ * t); return more(p, dict(hf=(-sw * q, 0, 0), hn=(sw * q, 0, 0), tw=3 * q))
def knocked(s, p, anim, i, n, sh, w, tb, fy=3.6, pv=None, wf=8, hang=0., low=0.):
    """struck, held by the neck, and thrown on the back. sh = height of the shoulders, w = how far out his hands lie, tb = how far his back is behind his hip"""
    pv = pv or sh * .7
    if anim.startswith('hurt'):
        h = hk(i); more(p, dict(lean=-22, nod=-16, tilt=9, mo=.55, y=-1.2, hf=(-3, 11, 6), hn=(-4, 9, -7), fn=(-7, 0, 0, 0), ff=(3, 1.5, 0, 14)), h); tip(s, 5 * h, -3 * h, 0)
    if anim.startswith('drained'):
        sn = math.sin(T_ * i / n); mix(p, dict(lean=-2 + sn, nod=-24 + 4 * sn, tilt=10, mo=.9, y=0, hf=(7 + sn, sh - 25, w - 1), hn=(5 - sn, sh - 25, -w + 1)), 1)
        if 'ff' in p: p.update(ff=(3 + sn, fy + 1, wf, -34), fn=(-2 - sn, fy - .5, -wf, -40))
        tip(s, 9 + 3 * sn, 0, 9 + sn - hang, (0, sh, 0))
    if anim == 'death':
        mix(p, dict(hf=(15, sh + 17, w + 2), hn=(11, sh + 14, -w - 4), nod=-20, mo=.95, lean=-8), ss(i / 1.4)); k = ss((i - 2) / 2.4)
        if 'ff' in p: mix(p, dict(ff=(13, fy + 5, wf, 10), fn=(5, fy + 1, -wf, -6)), ss(i / 1.6)); mix(p, dict(ff=(-tb + 9, fy, wf + 3, 2), fn=(-tb + 11, fy + 2, -wf - 3, -4)), k)
        mix(p, dict(hf=(-tb + 5, sh - 12, w + 6), hn=(-tb + 5, sh - 17, -w - 9), nod=-8, tilt=14, mo=.5, lean=0, tw=0, y=0, roll=0), k); lie(s, i, pv, tb - low)
    return p
def lie(s, i, pv, tb): d, x, y = seq(list(FALL8), min(7, i)); tip(s, d, x, y + (6 - s.S * (pv - tb)) * ss(i / 3), (0, pv, 0))
def spots(s, g, c, R, mt, q, th): s.tex.append(((g,), lambda P, N: (lambda d: np.where(np.sin(d[:, 0] * q[0][0] + q[0][1]) + np.sin(d[:, 1] * q[1][0] + q[1][1]) + np.sin(d[:, 2] * q[2][0] + q[2][1]) > th, mt, 0))((P - c) @ R)))
def leg(s, mt, hip, foot, l1, l2, r, pole=(1, .1, 0), shoe=None, z=1, sz=1., pit=0.):
    k, f = ik(hip, foot, l1, l2, V(*pole) + V(0, 0, .18 * z)); s.group(1.4); s.cone(mt, hip, k, r[0], r[1]); s.cone(mt, k, f, r[1], r[2])
    if shoe is not None: F = ry(-9 * z) @ rz(pit); s.group(.7); s.ell(shoe, f + F @ V(-1.0, -1.4, 0) * sz, (4.2 * sz, 3.6 * sz, 4.0 * sz), F); s.ell(shoe, f + F @ V(5.0, -2.6, 0) * sz, (6.4 * sz, 2.9 * sz, 4.1 * sz), F)
    return k, f
def arm(s, mt, sh, h, l1, l2, r, z, pole=(-.6, -.8, .5), cuff=None):
    e, h = ik(sh, h, l1, l2, V(pole[0], pole[1], pole[2] * z)); s.group(1.4); s.cone(mt, sh, e, r[0], r[1]); s.cone(cuff if cuff is not None else mt, e, h, r[1], r[2]); return e, h
def skirt(s, mt, rows, drift=V(0, 0, 0), nq=18, a=0., hem=3., th=.9, pleat=.10):
    """rows = [(centre, half width forward, half width sideways)] from the waist down. returns its group"""
    G = []
    for r, (c, rx_, rz_) in enumerate(rows):
        u = r / (len(rows) - 1); G.append([c + V(rx_ * math.cos(t), 0, rz_ * math.sin(t)) * (1 + pleat * u * math.cos(q * math.pi) + .05 * u * math.sin(q * 1.7 + a)) + drift * u * u for q, t in enumerate(np.linspace(0, T_, nq + 1))])
    s.group(1.2); g = s.g
    for r in range(len(rows) - 1): [s.quad(mt, G[r][q], G[r][q + 1], G[r + 1][q + 1], G[r + 1][q], th) for q in range(nq)]
    for q in range(nq): A, B = G[-1][q], G[-1][q + 1]; s.tri(mt, A, B, (A + B) / 2 + V(drift[0] * .2, -min(hem * (.5 + .22 * ((q * 7) % 4)), max(.4, A[1] - .5) if hem < 6 else 99), 0), .8)
    return g
def embers(s, c, P, k=1.0):
    """red eyes with a glow round them, the same as those of the fallen angels (build3d.redeyes)"""
    def f(size, fr, q=1):
        from PIL import Image, ImageDraw
        L = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for e in P:
            if s.pt(e)[2] > s.pt(c)[2] - 1: continue
            X, Y_, _ = fr(e)
            for r, col in ((5.4, (255, 20, 30, 54)), (3.2, (255, 30, 36, 110)), (1.7, (255, 60, 56, 255)), (.8, (255, 214, 200, 255))): r = r * k; d.ellipse([X - r * q, Y_ - r * .8 * q, X + r * q, Y_ + r * .8 * q], fill=col)
        return L
    s.over.append(f)
def seam(z, pts, H, col, w=.7, tick=1.7, n=6):
    """a sewn wound: a line and the threads across it"""
    P = [np.array(q, float) for q in pts]; z.stroke(P, w, col, H); L = [np.linalg.norm(b - a) for a, b in zip(P, P[1:])]; T = sum(L)
    for k in range(n):
        d = (k + .5) / n * T; j = 0
        while j < len(L) - 1 and d > L[j]: d -= L[j]; j += 1
        u = (P[j + 1] - P[j]) / (L[j] + 1e-6); c = P[j] + u * d; v = np.array((-u[1], u[0])) * tick; z.stroke([c - v, c + v], w, col, H)

# ================================================================================================ 1 THE BLOATED CORPSE
def bloat(anim, i, n):
    """swollen up until the skin shines. One good blow and it is all over the place"""
    s = Scene(1.16, 32, 8); m = Mats(K(skin=('#28361f', '#46592f', '#6d8548', '#95ab68', '#c4d29a'), gut=('#4a2c44', '#74466a', '#9c6488', '#c08ca6', '#e4bccc'), boil=('#8a7a10', '#c0b020', '#ecdf48', '#f8f28c', '#ffffd0'), shirt=('#33333a', '#4e4f58', '#70727c', '#94969e', '#bcbec4'), pants=('#241c18', '#3c3028', '#58483a', '#786450', '#a08a70'), boot=('#120e0c', '#221a16', '#362a22', '#524034', '#746050'), linen_=WHITE_, hair=('#14120e', '#28241a', '#403a2a', '#5c553e', '#807856'), maw_=('#14060a', '#240a12', '#3a101c', '#541a2a', '#742a3c')))
    a = T_ * i / n; sn = math.sin(a); s.segs = []; M = m('skin'); p = K(y=.8 * sn, lean=-3 + sn, nod=12, tilt=-8 + 2 * sn, puff=1 + .025 * sn, mo=.4, hf=(13, 23, 25), hn=(8, 21, -28), ff=(4, 3.6, 10, 0), fn=(-1, 3.6, -11, 0)); gone = 0
    if anim == 'walk': walk(p, i, n, 6.5, 3.4, 10.5, 3.6, 7.5, .8, 1, 3)
    if anim == 'swing': p = keys(p, [K(lean=-12, x=-3, hf=(2, 34, 30), hn=(-6, 32, -32), nod=4), K(lean=-17, x=-7, hf=(-6, 38, 31), hn=(-14, 35, -33), nod=0, puff=1.06, mo=.2), K(lean=-19, x=-8, hf=(-8, 39, 31), hn=(-16, 36, -33), nod=0, puff=1.08, mo=.1), K(lean=13, x=9, hf=(6, 16, 31), hn=(-2, 15, -33), ff=(14, 3.6, 10, 0), nod=16, puff=1.05, mo=1.), K(lean=11, x=9, hf=(8, 16, 30), hn=(0, 15, -32), ff=(14, 3.6, 10, 0), puff=.98, mo=.8), K(lean=3, x=4, ff=(9, 3.6, 10, 0))], range(6), i)
    if anim == 'burst':      # it swells, and swells, and then there is nothing left above the belt
        p = keys(p, [K(puff=1.08, hf=(10, 34, 29), hn=(4, 32, -32), nod=0), K(puff=1.17, hf=(4, 42, 33), hn=(-2, 40, -36), nod=-10, lean=-6, mo=.8), K(puff=1.27, y=1.5, hf=(2, 46, 36), hn=(-4, 44, -39), nod=-16, lean=-8, mo=1.)], range(3), min(i, 2)); gone = i >= 2.5
        if gone: k = i - 3; d, x_, y_ = seq([(0, 0, 0), (18, -2, 1), (62, -6, 3), (88, -8, 2), (88, -8, 2)], min(4, k)); tip(s, d, x_, y_, (0, 10, 0)); mix(p, dict(ff=(9, 3.6, 11, 0), fn=(2, 3.6, -11, 0), lean=0), 1)
    knocked(s, p, anim, i, n, 28, 24, 19, wf=10, low=4)
    hip, R, tl = body(p, 21); g = p['puff']
    for z, f in ((1, p['ff']), (-1, p['fn'])): leg(s, m('pants'), tl(0, -1, z * 8), V(*f[:3]), 9.6, 9.6, (8.0, 6.4, 5.0), shoe=m('boot'), z=z, pit=f[3])
    if gone:
        s.group(2.8); s.ell(m('pants'), tl(1, 0, 0), (15.5, 8.6, 16.0), R); s.group(.8); s.ell(m('gut'), tl(.6, 6.0, 0), (13.4, 3.6, 13.8), R); rg = ringpts(tl(.6, 5.0, 0), R @ UP, 14.2, 15); rags(s, m('shirt'), rg, R @ V(0, 6.4, 0), 5, .9); s.group(.6); s.cone(m('linen_'), tl(-3, 5, 0), tl(-4, 15, 1), 2.3, 1.8); s.ell(m('linen_'), tl(-4, 16, 1), (3.0, 1.7, 3.2), R); [(s.group(.3), s.ell(m('gut'), tl(6 * math.cos(q * 2.4), 8.4, 7 * math.sin(q * 2.4)), (3.6, 2.6, 3.4), R)) for q in range(5)]
        s.pel = hip; return s, m.l, (300, 250, 150, 200), 4
    s.group(2.8); s.ell(m('pants'), tl(1, 0, 0), (15.5, 8.6, 16.0), R); s.group(1.8); s.ell(m('shirt'), tl(-2.0, 17, 0), (17.6 * g, 17.6 * g, 19.6 * g), R); sg = s.g; s.ell(m('shirt'), tl(-2, 27, 0), (12, 9, 17.0), R)
    s.group(1.4); s.ell(m('gut'), tl(6.6, 12.6, 0), (15.4 * g, 14.0 * g, 16.6 * g), R); bg = s.g
    s.tex.append(((bg,), lambda P, N: (lambda d: np.where(np.abs(np.sin(d[:, 1] * .28 + 1.4 * np.sin(d[:, 2] * .22 + 1)) * 1.0 - .2 * np.sin(d[:, 2] * .7)) < .10, -1, 0))((P - hip) @ R)))
    rags(s, m('shirt'), [tl(6 + 11 * math.cos(t) * .9, 27.0 - 2.2 * abs(math.sin(t * 3)), 17.0 * math.sin(t)) for t in np.linspace(-1.35, 1.35, 12)], R @ V(5.4, -9, 0), 3, .8)
    for k, (y, z, r) in enumerate(((19, -9.5, 2.5), (8, -11.5, 3.0), (15, 3.5, 2.2), (4.4, 1, 2.6), (22, 6.4, 2.0), (11, -3.0, 1.6))): x = 6.6 + 15.4 * g * math.sqrt(max(.05, 1 - ((y - 12.6) / (14 * g)) ** 2 - (z / (16.6 * g)) ** 2)); s.group(.4); s.ell(m('boil'), tl(x - .4, y, z), (r * (1 + .10 * math.sin(a + k)),) * 3)
    # ---- the head sits on it without a neck
    c = tl(6, 38.5, 0); HR, hl = skull(p, c); mo = p['mo']; s.group(2.2); s.ell(M, tl(2, 30, 0), (9.6, 6.4, 11.4), R); s.group(2.2); s.ell(M, c, (10.4, 10.2, 10.0), HR); s.ell(M, hl(1.6, -6.2 - 1.6 * mo, 0), (10.6, 6.0, 11.6), HR); hg = s.g; spots(s, hg, c, HR, m('gut'), ((.42, .6), (.5, 2.0), (.46, 1.2)), 2.1)
    s.group(.8); [s.ell(M, hl(-1, -.6, z * 10.0), (2.2, 3.2, 1.6), HR) for z in (-1, 1)]; [strand(s, m('hair'), hl(-3 + 2 * math.cos(q * 2.3), 9.2, z), HR @ V(-.3, .5, z * .12), 9 + 2 * (q % 3), V(-.2, -2.4, z * .16), .8, 5, .6, q) for q, z in enumerate((-7, -4, -1, 2, 5, 7.5))]
    s.group(.7); s.ell(m('boil'), hl(9.2, 2.6, -4.6), (3.4, 3.6, 3.5), HR); e1 = s.g; s.group(.4); s.ell(M, hl(11.2, -1.6, 0), (2.0, 2.0, 2.2), HR)
    def face(z):
        U = z.R * 1.16; f = dome(10.4, 10.2, 10.0); q = lambda y, zz: z.fr(hl(*f(y, zz))); x, y = z.fr(hl(12.6, 2.6, -4.9)); z.oval(x, y, 1.0 * U, 1.3 * U, (24, 16, 10), [e1]); z.stroke([z.fr(hl(9.9, 4.5, -7.0)), z.fr(hl(10.4, 3.1, -7.2))], .5 * U, (188, 40, 40), [e1])
        x, y = q(1.8, 4.6); z.oval(x, y, 2.7 * U, 2.3 * U, (24, 28, 18), [hg]); z.oval(x + .3 * U, y, .9 * U, .9 * U, (236, 226, 120), [hg])
        J = lambda y, zz: z.fr(hl(1.6 + 10.6 * math.sqrt(max(.05, 1 - (zz / 11.6) ** 2)), y, zz)); T, B = -5.2, -7.8 - 3.4 * mo; z.poly([J(T, -5.6), J(T + .6, -2), J(T + .4, 2), J(T - .4, 5.6), J(B + .8, 4.6), J(B, 0), J(B + .6, -4.4)], (30, 8, 16), [hg]); [z.poly([J(T + .5, w), J(T + .5, w + 1.6), J(T - 1.9, w + 1.2), J(T - 1.9, w + .3)], (222, 208, 150), [hg]) for w in (-4.2, -1.0, 2.4)]
        z.poly([J(B + .4, 1.4), J(B + .4, 3.6), J(B - 5, 3.0), J(B - 6.6, 2.5), J(B - 4, 2.0)], (196, 206, 70), [hg]); b = lambda y, zz: z.fr(tl(6.6 + 15.4 * g * math.sqrt(max(.03, 1 - ((y - 12.6) / (14 * g)) ** 2 - (zz / (16.6 * g)) ** 2)), y, zz)); seam(z, [b(23, -3.6), b(17, -4.8), b(11, -7), b(5.6, -7.4)], [bg], (50, 22, 44), .8 * U, 1.9 * U, 6)
    s.hd.append(face)
    for z, h in ((1, p['hf']), (-1, p['hn'])):
        sh = tl(-1, 28, z * 15.5); e, h = arm(s, M, sh, V(*h), 12, 12.4, (5.0, 4.4, 3.4), z, (-.5, -.4, .9)); s.group(.9); s.cone(m('shirt'), sh, sh + (e - sh) * .5, 6.4, 6.2); rags(s, m('shirt'), ringpts(sh + (e - sh) * .5, e - sh, 6.0, 7), norm(e - sh) * 3.6, 1, .7); hand(s, M, h, norm(h - e), V(.4, 0, -z), .35, .86, .4, z, 1.0, None, None, 1.15)
    s.pel = hip; return s, m.l, (300, 250, 150, 200), 4

# ================================================================================================ 2 THE SCARAB SWARM
def scarabs(anim, i, n):
    """a heap of beetles that moves like one animal"""
    s = Scene(1.20, 32, 14); BL = ('#041c26', '#083846', '#0e5c68', '#2a949a', '#8ae0d4'); m = Mats(K(skin=BL, b2=('#0c1030', '#18205a', '#283a8a', '#4c66c0', '#a0b8f4'), b3=('#4a3006', '#7c540c', '#b88418', '#e4b840', '#fff0a0'), head_=('#07090e', '#10141c', '#1c222e', '#303848', '#525e74')))
    a = T_ * i / n; s.segs = []; rnd = np.random.RandomState(5); L = []
    for q in range(27):
        t, u = rnd.uniform(0, T_), math.sqrt(rnd.uniform(0, 1)); t = q * 2.4; u = math.sqrt((q + .5) / 27); x, z = 34 * u * math.cos(t), 22 * u * math.sin(t); y = 24 * max(0, 1 - ((x - 3) / 24) ** 2 - (z / 18) ** 2) + 4.2; L.append((x, y, z, rnd.uniform(-50, 50), rnd.uniform(1.35, 1.75), q))
    if anim != 'death': s.group(.3); s.ell(m('head_'), V(3, 5, 2), (17, 13 - 4 * (anim == 'hurt'), 10))
    L += [(5, 33, -2, 12, 2.0, 93)]      # the biggest sits on top
    go = anim in ('walk', 'swarm'); fl = hk(i) if anim == 'hurt' else .35 + .15 * math.sin(a) if anim == 'drained' else 0.; dd = min(7, i) if anim == 'death' else -1
    for x, y, z, yaw, k, q in sorted(L, key=lambda v: v[1]):
        wob = 1.0 * math.sin(a + q * 1.9); up_ = 0.; fl_ = 0.; g0 = math.atan2(z + .01, x - 3); sp_ = .6 + .4 * math.sin(q * 2.7)
        if go: x += 3.4 * math.sin(a + q * 2.1) + 2; z += 2.2 * math.cos(a + q * 2.1); yaw = yaw * .5 + 10 * math.cos(a + q * 2.1); y += 1.5 * max(0, math.sin(2 * a + q * 1.3))
        if fl: x += 13 * fl * sp_ * math.cos(g0) - 5 * fl; z += 9 * fl * sp_ * math.sin(g0); up_ = 9 * fl * (.5 + .5 * math.sin(q * 3.1)); y = y * (1 - .25 * fl)
        if dd >= 0:      # blown apart: up they go, over they roll, and lie there on their backs
            t_ = min(1, dd / (3.2 + sp_)); w_ = ss(t_ * 1.2); y = y * (1 - w_) + 4.0 * k * w_; up_ = (30 + 16 * sp_) * 4 * t_ * (1 - t_) * (y > 0); x += (20 + 30 * sp_) * w_ * math.cos(g0) - 8 * w_; z += (12 + 14 * sp_) * w_ * math.sin(g0); fl_ = 180 * ss(t_ * 1.15) * (1 if q % 4 else 0)
        R = ry(yaw + 9 * wob) @ rz((-14 if x > 3 else 12) * min(1, y / 9) * (dd < 0)) @ rx(fl_); c_ = V(x + wob, y + up_ + .5 * math.sin(2 * a + q), z); P = lambda u, v, w: c_ + R @ V(u, v, w) * k; mt = m(('skin', 'skin', 'b2', 'b3', 'skin', 'b2')[q % 6])
        for w in (-1, 1):
            for j in (-1, 0, 1): s.group(.1); f = (2.2 if go else 1.0) * math.sin(a * (3 if go else 2) + j * 2 + w + q); s.chain(m('head_'), [P(j * 2.4, -.2, w * 3.2), P(j * 3.6 + f * .5, 1.2, w * 6.0), P(j * 4.6 + f, -2.2, w * 7.2)], [.8, .7, .45])
        s.group(.8); s.ell(mt, P(-1.2, .8, 0), (5.6 * k, 3.7 * k, 4.6 * k), R); g = s.g; s.group(.5); s.ell(m('head_'), P(4.6, .4, 0), (2.4 * k, 2.4 * k, 3.4 * k), R); s.group(.2); [s.chain(m('head_'), [P(6, .2, w * 1.4), P(9.0, .4, w * 2.6), P(9.8, .2, w * 1.0)], [.9, .8, .3]) for w in (-1, 1)]
        s.tex.append(((g,), lambda P_, N, c_=c_, R=R, k=k: (lambda d: np.where((np.abs(d[:, 2]) < .45 * k) & (d[:, 1] > 1) & (d[:, 0] < 2 * k), -2, np.where(np.abs(d[:, 0] - 2.2 * k) < .45 * k, -2, 0)))((P_ - c_) @ R)))
    s.pel = V(0, 10, 0); return s, m.l, (260, 170, 130, 130), 4

# ================================================================================================ 3 THE LIVING STUMP
def stump(anim, i, n):
    """somebody cut this tree down, and it kept the axe"""
    s = Scene(1.18, 32, 9); m = Mats(K(skin=('#1c140e', '#36281c', '#584230', '#7c6048', '#a88a68'), wood_=('#6a4c28', '#966e3e', '#c49a5e', '#e2c48a', '#f8e8c0'), moss=('#1c2c14', '#30481e', '#4c6c2c', '#729444', '#a4c074'), shaft=('#4a3018', '#6e4a26', '#966c3c', '#bc9258', '#e0be88'), steel=('#3c424c', '#66707c', '#9aa6b2', '#ccd6dc', '#ffffff'), cap=('#4c0f14', '#7e1c1e', '#b43430', '#dc6450', '#f8b49c'), white_=WHITE_)); a = T_ * i / n; sn = math.sin(a); s.segs = []; M = m('skin'); p = K(lean=3 + 1.4 * sn, y=.5 * sn, hf=(27, 40 + sn, 21), hn=(-15, 40 - sn, -31), mo=.55 + .1 * sn, eye=1., st=0.)
    ASL = K(lean=0, y=0, hf=(9, 57, 25), hn=(-13, 56, -27), mo=0., eye=0.)      # asleep it is nothing but a tree that somebody has cut down
    if anim == 'sleep': p.update(ASL)
    if anim == 'wake': p = keys(p, [ASL, K(ASL, eye=.35, lean=-3, y=1), K(lean=-10, y=2.5, hf=(20, 58, 28), hn=(-20, 56, -33), mo=.6, eye=1.), K(lean=9, y=1, mo=1.1, eye=1.), K()], range(5), i)
    if anim == 'walk': t = i / n; p.update(roll=5 * math.sin(a), lean=5 + 2 * math.sin(2 * a), y=1 + .8 * math.cos(2 * a), st=1.); more(p, dict(hf=(4 * math.cos(a), 0, 0), hn=(-4 * math.cos(a), 0, 0)))
    if anim == 'swing': p = keys(p, [K(lean=-4, tw=-14, hn=(-22, 48, -29)), K(lean=-9, tw=-26, hn=(-25, 53, -26), mo=.9), K(lean=-10, tw=-29, hn=(-25, 54, -25), mo=1.), K(lean=17, tw=6, hn=(27, 7, -38), mo=1.1), K(lean=15, tw=9, hn=(31, 5, -33), mo=.8), K(lean=8, tw=10, hn=(6, 26, -31))], range(6), i)
    if anim == 'grasp': p = keys(p, [K(lean=-6, hf=(24, 54, 22), hn=(-4, 54, -30)), K(lean=-13, hf=(16, 58, 23), hn=(-8, 57, -29), mo=1., y=2), K(lean=-14, hf=(15, 59, 23), hn=(-9, 57, -29), mo=1.1, y=2), K(lean=27, hf=(33, 7, 16), hn=(22, 6, -33), mo=1.2, y=-1), K(lean=27, hf=(33, 6, 16), hn=(22, 5, -33), mo=.9, y=-1), K(lean=24, hf=(32, 7, 16), hn=(21, 6, -33), mo=.7)], range(6), i)
    if anim in ('hurt', 'drained', 'death'): knocked(s, p, anim, i, n, 34, 24, 15, pv=18, hang=5, low=-10)
    if anim == 'death' and i >= 4: p['eye'] = 0.; p['mo'] = .35
    hip, R, tl = body(p, 9)
    for k in range(8):      # roots, and it stands on them
        t = T_ * k / 8 + .3; d = V(math.cos(t), 0, math.sin(t)); e = V(-d[2], 0, d[0]); w = 3.4 * math.sin(k * 2.3); g_, l_, _ = gait(i / n + (k * 3 % 8) / 8, 3.6, 3.6) if p['st'] else (0, 0, 0); O_ = V(g_, l_, 0); s.group(1.5); s.chain(M, [tl(d[0] * 9, 3.6, d[2] * 9), d * 17 + V(0, 5.4, 0) + O_ * .6, d * 24 + e * w + V(0, 2.0, 0) + O_, d * (30 + 3 * math.sin(k * 1.7)) + e * w * 2 + V(0, 1.0, 0) + O_], [6.2, 4.6, 2.7, .9]); s.group(.6); s.chain(M, [d * 20 + V(0, 3.4, 0) + O_, d * 25 - e * 5 + V(0, 1.4, 0) + O_, d * 28 - e * 9 + V(0, .8, 0) + O_], [2.2, 1.5, .6])
    s.group(2.4); nr = 11
    for k in range(nr): t = T_ * k / nr; r = 1 + .12 * math.sin(k * 2.7); s.cone(M, tl(math.cos(t) * 11.6 * r, 0, math.sin(t) * 11.8 * r), tl(math.cos(t) * 9.8, 35 + 1.8 * math.sin(k * 1.9), math.sin(t) * 10.4), 5.8, 4.4)
    s.cone(M, tl(0, 0, 0), tl(0, 34, 0), 13.5, 11.5); bg = s.g; s.tex.append(((bg,), lambda P, N: (lambda d: np.where(np.abs(np.mod(np.arctan2(d[:, 2], d[:, 0]) * 3.2 + .35 * np.sin(d[:, 1] * .24) + 20, 1) - .5) < .09, -2, 0))((P - hip) @ R)))
    s.group(.8); s.ell(m('wood_'), tl(0, 38.2, 0), (13.4, 1.6, 13.8), R @ rz(-5)); tg = s.g; s.tex.append(((tg,), lambda P, N: (lambda d: np.where(np.mod(np.hypot(d[:, 0], d[:, 2]), 3.4) < .8, -1, 0))((P - hip) @ R)))
    for q in range(9): t = T_ * q / 9 + .4; s.group(.3); L = 4 + 5 * abs(math.sin(q * 2.1)); s.cone(m('wood_' if q % 2 else 'skin'), tl(12.4 * math.cos(t), 36, 12.8 * math.sin(t)), tl(13.4 * math.cos(t), 38 + L, 13.8 * math.sin(t)), 2.4, .25)
    b0, b1 = tl(-1, 46, -3), tl(-23, 60, -9); s.group(.7); s.cone(m('shaft'), b0, b1, 1.6, 1.9); u = norm(b1 - b0); v = norm(np.cross(u, V(.2, .3, 1))); s.group(.5); s.quad(m('steel'), b0 - u * 4.4 + V(4, -11, 0), b0 + u * 5.0 + V(-1, -11, 0), b0 + u * 3.0 + V(0, 3, 0), b0 - u * 2.0 + V(1, 3, 0), 1.7)
    for q, (x, y, z, r) in enumerate(((-4, 35, -13.6, 5.0), (3, 34, -12.4, 3.6), (-9, 25, -12.6, 3.8))): s.group(.4); s.ell(m('moss'), tl(x, y, z), (r, r * .6, 2.6), R)
    for x, y, z, r in ((-9.4, 14, -13.2, 3.4), (-12.6, 19.5, -11.0, 2.7), (-6, 9.0, -14.6, 2.4)): s.group(.4); s.cone(m('white_'), tl(x, y - 3, z + 1), tl(x, y, z - 1.4), 1.3, 1.1); s.group(.3); s.ell(m('cap'), tl(x, y + .4, z - 1.6), (r, r * .58, r), R)
    HR = R @ ry(22); hl = lambda x, y, z: tl(0, 20, 0) + HR @ V(x, y, z); s.group(.8); s.cone(M, hl(14.6, 5.6, .2), hl(21.0, .8, 1.0), 3.0, 1.3)      # the stub of a branch for a nose
    for z in (-1, 1): s.group(.7); s.chain(M, [hl(16.6, 8.8, z * 1.8), hl(15.4, 11.4, z * 6.4), hl(11.6, 13.2, z * 11)], [1.5, 2.3, 1.0])
    def face(z):
        U = z.R * 1.18; f = dome(16.2, 60, 15.6); q = lambda y, zz: z.fr(hl(*f(y, zz))); D = (20, 10, 10)
        if p['eye'] < .2:      # shut: two cracks in the bark and a third below them
            [z.stroke([q(7.4, zz - 3.4), q(5.6, zz), q(6.8, zz + 3.4)], 1.1 * U, D, [bg]) for zz in (-6.0, 6.2)]; z.stroke([q(-4.4, -8), q(-5.8, -3), q(-4.8, 2), q(-5.6, 7.4)], 1.2 * U, D, [bg]); return
        for zz, k_ in ((-6.0, 1), (6.2, .92)): z.poly([q(9.6, zz + 3.6 * np.sign(zz)), q(7.4, zz - 2.6 * np.sign(zz)), q(4.6, zz - 2.0 * np.sign(zz)), q(4.0, zz + 2.4 * np.sign(zz))], D, [bg]); x, y = q(6.2, zz); z.oval(x, y, 1.35 * U, 1.45 * U, (232, 150, 40), [bg]); z.oval(x + .1 * U, y, .5 * U, .7 * U, (255, 238, 170), [bg])
        T, B = -3.0, -8.2 - 5 * p['mo']; n_ = 8; up = [q(T + (1.6 if j % 2 else -1.4) + 2.4 * abs(j / n_ * 2 - 1) ** 2, -9.6 + 19.2 * j / n_) for j in range(n_ + 1)]; lo = [q(B + (1.8 if j % 2 else -1.2) + 5.0 * abs(j / n_ * 2 - 1) ** 2, -9.0 + 18 * j / n_) for j in range(n_, -1, -1)]; z.poly(up + lo, D, [bg]); x, y = q((T + B) / 2 - 1.4, 0); z.oval(x, y, 4.2 * U, 1.7 * U, (110, 32, 30), [bg])
        for j in range(1, n_): w = -9.6 + 19.2 * j / n_; z.poly([q(T + 2.4, w - 1.1), q(T + 2.4, w + 1.1), q(T - 2.4, w)], (214, 176, 112), [bg]) if j % 2 == 0 else z.poly([q(B - .6, w * .9 - 1), q(B - .6, w * .9 + 1), q(B + 3.6, w * .9)], (196, 156, 96), [bg])
    s.hd.append(face)
    for z, h in ((1, p['hf']), (-1, p['hn'])):      # two branches it has learned to use
        sh = tl(1, 25, z * 11.5); e, h = ik(sh, V(*h), 15, 15, V(-.5, -.7, z * .9) if z > 0 or anim in ('sleep', 'grasp', 'death', 'wake') else V(-.3, -1, -.3)); s.group(1.2); s.chain(M, [sh, (sh + e) / 2 + V(0, 1.2, z), e, (e + h) / 2 + V(0, 1.0, 0), h], [4.4, 3.3, 3.6, 2.5, 2.7]); d = norm(h - e); sd = norm(np.cross(d, UP)); u = np.cross(sd, d)
        for j, (w, v, L) in enumerate(((-.8, .25, 12), (-.25, .5, 14), (.35, .4, 13), (.75, -.5, 9))): f = norm(d + sd * w + u * v); k_ = h + f * L * .55; g = norm(f - u * .9 + d * .4); s.group(.5); s.chain(M, [h, k_, k_ + g * L * .5], [2.1, 1.5, .35])
        if anim == 'swing' and z < 0: s.segs = [(h, h + d * 17)]
        t = (sh + e) / 2; s.group(.3); s.cone(M, t, t + V(-3, 7, z * 2), 1.3, .5); s.group(.2); s.ell(m('moss'), t + V(-3.4, 8.4, z * 2), (3.0, 1.2, 1.9), rz(35))
    s.pel = tl(0, 14, 0); return s, m.l, (300, 220, 150, 180), 4

# ================================================================================================ 4 THE BLOOD PRIESTESS
def priestess(anim, i, n):
    """nobody has seen what is behind her hair. What she carries in the cup is not hers"""
    s = Scene(1.10, 32, 7); m = Mats(K(skin=('#6a6480', '#9c94ac', '#cec6d4', '#ece6ee', '#ffffff'), robe=('#1c0a16', '#301024', '#4a1a36', '#6c2e50', '#985474'), robe2=('#40060e', '#700c18', '#a81a26', '#d43c3c', '#f08a78'), gold=('#5c3c10', '#94681c', '#c89a34', '#e8c864', '#fff0b4'), hair=('#1c1016', '#341c24', '#542c36', '#7a444c', '#a86a6c'), claw_=('#2a0408', '#520a10', '#84141c', '#b43030', '#d86858'), blood=('#4c0008', '#84040e', '#c40c18', '#ec3a38', '#ff9080'), linen=('#7c7468', '#aaa294', '#d2cabc', '#ece6da', '#ffffff')))
    a = T_ * i / n; sn = math.sin(a); s.segs = []; M = m('skin'); p = K(lean=-3 + sn, y=.7 * sn, tw=5, nod=-3 + 2 * sn, tilt=5 * sn, hf=(26, 57 + 1.2 * sn, 13), hn=(19, 41 - sn, -23), mo=.3); dr = V(-3 - sn, 0, 1.2 * sn)
    if anim == 'walk': p.update(lean=5 + sn, tw=5 + 4 * sn, y=.9 * math.cos(2 * a), roll=1.6 * sn); dr = V(-9 - 1.6 * math.cos(2 * a), 0, 3.4 * sn)
    if anim == 'cast': p.update(lean=-8 + sn, nod=-8 + 2 * sn, hf=(19, 69 + 1.6 * sn, 17), hn=(31, 52 + 1.4 * sn, -17), tw=12); dr = V(-5 - 2 * sn, 0, 2 * math.cos(a))
    knocked(s, p, anim, i, n, 57, 20, 14, pv=34, hang=3); hip, R, tl = body(p, 37)
    g0 = skirt(s, m('robe'), [(V(0, 41, 0), 6.0, 7.0), (V(0, 33, 0), 8.4, 9.6), (V(0, 22, 0), 9.6, 11.4), (V(0, 11, 0), 11.6, 14.2), (V(0, 3, 0), 14.6, 18.0)], dr, 20, a, 2.2)
    s.group(.8); [s.quad(m('robe2'), *(lambda y0, y1, x0, x1, w0, w1: (V(x0, y0, -w0), V(x0, y0, w0), V(x1, y1, w1), V(x1, y1, -w1)))(*q), 1.0) for q in ((40, 26, 8.0, 10.2, 3.0, 3.8), (26, 13, 10.2, 11.6, 3.8, 4.6), (13, 4, 11.6, 13.0, 4.6, 5.2))]; ag = s.g; s.tex.append(((ag,), lambda P, N: np.where(np.abs(np.abs(P[:, 2]) - (3.0 + (40 - P[:, 1]) * .06)) < .55, m('gold'), 0)))
    s.group(2.4); s.ell(m('robe'), tl(0, 5, 0), (6.4, 6.6, 7.4), R); s.ell(m('robe'), tl(.6, 16, 0), (7.0, 7.6, 8.6), R); s.ell(m('robe'), tl(0, 21, 0), (5.2, 3.6, 9.0), R); s.group(.7); s.ell(m('gold'), tl(.4, 5, 0), (7.4, 1.9, 8.4), R); s.group(.4); s.ell(m('blood'), tl(8.0, 5, 0), (1.6, 2.6, 2.4), R)
    s.group(.8); s.ell(m('gold'), tl(1.6, 21.4, 0), (6.4, 2.5, 7.4), R @ rz(-14)); s.group(.3); s.ell(m('blood'), tl(7.6, 18.2, 0), (1.3, 2.4, 1.8), R)
    for z in (-1, 1):      # a collar like two wings of a bat
        A = [tl(2, 20.5, z * 7), tl(-5, 21, z * 6), tl(-10, 41, z * 14), tl(-4, 36.5, z * 16.5), tl(1, 37, z * 18.5), tl(2.6, 28, z * 15)]; s.group(.7); s.tri(m('robe'), A[0], A[1], A[2], .8); s.tri(m('robe2'), A[0], A[2], A[3], .8); s.tri(m('robe2'), A[0], A[3], A[4], .8); s.tri(m('robe2'), A[0], A[4], A[5], .8); s.group(.3); [s.finger(m('robe'), A[0], q, 1.1, .5) for q in (A[2], A[4])]
    c = tl(2.6, 34.5, 0); HR, hl = skull(p, c); mo = p['mo']; s.group(1.2); s.cone(M, tl(0, 20, 0), hl(-1, -6, 0), 3.4, 3.1); s.group(.9); s.ell(m('hair'), hl(-3.0, 1.6, 0), (10.0, 11.2, 10.6), HR); s.ell(m('hair'), hl(-7, 8, 0), (6.6, 6.2, 6.6), HR); s.group(2.2); s.ell(M, hl(1, 0, 0), (9.6, 10.8, 9.2), HR); s.ell(M, hl(3.8, -7.0 - mo, 0), (5.6, 5.0, 5.4), HR); hg = s.g; s.group(.8); s.cone(M, hl(9.8, 1, 0), hl(11.8, -2.8, 0), 1.0, 1.4)
    s.group(.9); s.ell(m('hair'), hl(.4, 2.0, 0), (11.6, 11.8, 11.2), HR); s.ell(m('hair'), hl(3.4, -5, 0), (9.0, 10.5, 9.0), HR); hairg = [s.g]; G_ = HR.T @ V(-.02 - .02 * sn, -1, 0)
    for q, az in enumerate(range(-180, 180, 12)):      # it falls over her face and down to her chest
        if q % 3 == 0: s.group(.35); hairg.append(s.g)
        lock(s, m('hair'), hl, hang(V(.2, 1.8, 0), np.array((11.4, 11.8, 11.2)), G_, az, (25 if abs(az) < 70 else 33) + 3.4 * ((q * 5) % 3), 14 + 9 * (q % 3), 96, 7, .9, a + q * .8, .06), 2.2)
    s.tex.append((tuple(hairg), lambda P, N: (lambda q: (lambda w: np.where(w < .24, -2, np.where((w > .8) & (w < 1.15), -3, 0)))(np.mod(np.arctan2(q[:, 2], q[:, 0]) * 6.2 + .35 * np.sin(q[:, 1] * .16) + 20, 1.9)))((P - c) @ HR)))
    for q in (-2, -1, 0, 1, 2): t = q * .5; o = hl(9.8 * math.cos(t), 10.2, 9.6 * math.sin(t)); s.group(.4); s.cone(m('gold'), o, hl(11.0 * math.cos(t), 21 - 2.4 * abs(q), 11.4 * math.sin(t)), 1.6, .3)
    s.group(.4); s.chain(m('gold'), [hl(10.8 * math.cos(t), 9.6, 10.6 * math.sin(t)) for t in np.linspace(-1.5, 1.5, 9)], [1.4] * 9)
    E = [hl(13.2, .6, z * 4.6) for z in (-1, 1)]; anim == 'death' and i >= 5 or embers(s, c, E, 1.15 if anim == 'cast' else .95)
    def wisps(size, fr, q=1):      # a few hairs hang in front of the light
        from PIL import Image, ImageDraw
        L = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for zz, dx in ((-6.2, .5), (3.2, .4)): A, B = fr(hl(13.6, 5.4, zz)), fr(hl(13.8, -6.0, zz + dx)); d.line([A[:2], B[:2]], fill=(30, 14, 20, 255), width=max(1, int(1.15 * q)))
        return L
    s.over.append(wisps)
    for z, h in ((1, p['hf']), (-1, p['hn'])):
        sh = tl(0, 20.5, z * 8.4); e, h = arm(s, m('robe'), sh, V(*h), 14, 14.6, (4.2, 3.7, 2.6), z); u = norm(h - e); A = [e + (h - e) * t for t in (.05, .45, .85)]; lo = [q + V(-1.0, -d, 0) for q, d in zip(A, (4, 9, 15))]; s.group(.9); [s.quad(m('robe2'), A[j], A[j + 1], lo[j + 1], lo[j], 1.4) for j in (0, 1)]; s.group(.5); s.cone(m('gold'), h - u * 3.0, h - u * 1.2, 3.3, 3.4)
        if z > 0 and not (anim == 'death' and i >= 1.5) and anim != 'drained':      # the cup, held up by its stem
            hand(s, M, h, norm(V(.75, .35, -.2)), V(.1, .5, -1), .72, .70, .3, z, 1.1, m('claw_')); q = h + V(6.4, 0, -2.0); s.group(.6); s.cone(m('gold'), q + V(0, -5.4, 0), q + V(0, -4.4, 0), 4.0, 3.4); s.cone(m('gold'), q + V(0, -4.4, 0), q + V(0, 4, 0), 1.2, 1.4); s.cone(m('gold'), q + V(0, 5.6, 0), q + V(0, 11.0, 0), 3.8, 5.4); s.group(.3); s.ell(m('blood'), q + V(0, 14.6, 0), (6.0, 1.9, 6.0)); s.group(.2); s.chain(m('blood'), [q + V(5.4, 14.0, -1.5), q + V(6.0, 9.6, -1.8), q + V(5.4, 6.8, -1.7)], [1.3, 1.0, 1.2])
        else: hand(s, M, h, norm(V(.85, .30, -.1)), V(0, 1, .1), .18, .70, .5, z, 1.2, m('claw_'))
    for q in range(5 if anim in ('stand', 'walk') else 0): t = a + q * T_ / 5; w = V(28 + 4 * math.cos(t), 47 + 4.5 * math.sin(t) + q * .6, -25 + 3 * math.sin(t)); s.group(.2); s.ell(m('blood'), w, (1.3 + .4 * (q % 2),) * 3)
    if anim == 'cast':      # it runs out of the cup, round and round, and away over her other hand
        for q in range(11): u = (q / 11 + i / n / 1) % 1; A_, B_ = V(25, 80, 14), V(43, 55, -19); w = A_ + (B_ - A_) * u + V(8 * math.sin(math.pi * u), 7 * math.sin(math.pi * u), 0) + V(0, math.cos(u * 14), math.sin(u * 14)) * 2.6; s.group(.2); s.ell(m('blood'), w, (1.2 + 1.1 * math.sin(math.pi * u),) * 3)
    s.pel = hip; return s, m.l, (300, 270, 145, 210), 4

# ================================================================================================ 5 THE TESLA ZOMBIE
def arcs(P, i, q_=1.0):
    """little lightning between the points of P"""
    import random
    def f(size, fr, q=1):
        from PIL import Image, ImageDraw
        L = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = random.Random(int(i) * 7 + 3)
        for a, b in P:
            A, B = np.array(fr(a)[:2]), np.array(fr(b)[:2]); n = 6; v = B - A; nn = np.array((-v[1], v[0])) / (np.hypot(*v) + 1e-6); pts = [tuple(A + v * t + nn * (r.uniform(-4.2, 4.2) * q_ * q * (0 < k < n))) for k, t in enumerate(np.linspace(0, 1, n + 1))]
            d.line(pts, fill=(54, 150, 255, 255), width=max(1, int(2.6 * q))); d.line(pts, fill=(222, 248, 255, 255), width=max(1, int(1.1 * q)))
        return L
    return f
def tesla(anim, i, n):
    """the Professor wanted to know how much current a dead man can take. He is still counting"""
    s = Scene(1.12, 32, 8); m = Mats(K(skin=('#38484c', '#5c7472', '#88a298', '#b2c6b4', '#dce8d4'), gown=('#3c5a68', '#5e8494', '#8ab2be', '#b8d6dc', '#e6f6f8'), pants=('#2c3440', '#465262', '#66768a', '#8c9cae', '#bac6d2'), copper=('#5a2810', '#8c4218', '#c46a2c', '#e89a58', '#ffd4a0'), steel=('#343a44', '#5a646e', '#8c98a2', '#c2ccd2', '#ffffff'), cable=('#0c0c12', '#181820', '#282834', '#40404e', '#5e5e6e'), glow=('#1c78e0', '#40a4ff', '#8ad6ff', '#d2f4ff', '#ffffff'), belt=('#24160e', '#40281a', '#64422a', '#8c6442', '#b89068')))
    a = T_ * i / n; sn = math.sin(a); s.segs = []; M = m('skin'); p = K(lean=9 + sn, y=.6 * sn, tw=4, nod=6, tilt=6 * sn, mo=.5, hf=(23, 33 + sn, 20), hn=(15, 27, -24), ff=(6, 3.4, 8, 0), fn=(-6, 3.4, -9, 0), arc=0.)
    if anim == 'walk': walk(p, i, n, 8, 3, 8.5, 3.4, 3.4, .9, 0, 3)
    if anim == 'charge': j = (-1) ** int(i) * .8; p.update(lean=22 + j, y=-2.5, nod=14 + 2 * j, tilt=3 * j, mo=.15, hf=(21, 41 + j, 12), hn=(19, 37 - j, -14), ff=(8, 3.4, 10, 0), fn=(-7, 3.4, -11, 0), arc=1.)
    if anim == 'zap': p = keys(p, [K(lean=24, y=-4, nod=16, hf=(20, 38, 12), hn=(18, 34, -14), arc=1.), K(lean=-9, y=1.5, nod=-20, mo=1.3, hf=(20, 58, 33), hn=(12, 54, -36), ff=(9, 3.4, 11, 0), fn=(-7, 3.4, -12, 0), arc=2.), K(lean=-11, y=1.5, nod=-22, mo=1.4, hf=(19, 60, 33), hn=(11, 56, -36), ff=(9, 3.4, 11, 0), fn=(-7, 3.4, -12, 0), arc=2.), K(lean=-9, y=1.2, nod=-19, mo=1.3, hf=(20, 57, 33), hn=(12, 53, -36), ff=(9, 3.4, 11, 0), fn=(-7, 3.4, -12, 0), arc=2.), K(lean=14, y=-1.5, nod=14, mo=.6, hf=(16, 34, 22), hn=(10, 30, -26), arc=0.), K(lean=17, y=-1.5, nod=18, mo=.5, hf=(15, 29, 20), hn=(11, 24, -24), arc=0.)], range(6), i)
    knocked(s, p, anim, i, n, 52, 21, 18, 3.4, pv=33, hang=3); hip, R, tl = body(p, 31)
    for z, f in ((1, p['ff']), (-1, p['fn'])): Fp = rz(f[3]); k, f = leg(s, m('pants'), tl(0, -1, z * 5.2), V(*f[:3]), 14.6, 14.6, (6.0, 4.8, 3.6), z=z); s.group(.6); s.ell(M, f + Fp @ V(-.6, -1.2, 0), (3.2, 2.6, 3.0), Fp); s.ell(M, f + Fp @ V(4.4, -2.0, z * .6), (5.0, 1.9, 3.3), Fp); [s.ell(M, f + Fp @ V(8.8, -2.2, z * .6 + w), (1.5, 1.2, 1.0)) for w in (-2.2, 0, 2.2)]
    g0 = skirt(s, m('gown'), [(tl(0, 6, 0), 8.0, 9.6), (tl(0, 0, 0), 8.8, 10.4), (tl(-.5, -7, 0), 9.8, 12.0), (tl(-1, -12, 0), 10.4, 13.0)], V(-1.5, 0, sn), 16, a, 4.5)
    s.group(2.6); s.ell(m('gown'), tl(.4, 6, 0), (8.0, 8.6, 9.6), R); s.ell(m('gown'), tl(0, 17, 0), (9.0, 9.4, 11.6), R); tg = s.g; s.group(.8)
    for z in (-1, 1): s.chain(m('belt'), [tl(-6, 25, z * 8), tl(4.0, 24, z * 8.4), tl(9.0, 16, z * 6.6), tl(8.6, 7, z * 7.0), tl(3, 2.8, z * 9.6)], [1.9] * 5)
    s.group(.7); s.ell(m('steel'), tl(9.4, 14, 0), (2.4, 5.6, 5.6), R); s.group(.4); s.ell(m('glow'), tl(11.2, 14, 0), (1.9, 3.6, 3.6), R)
    # ---- a battery on his back and two coils that look over his shoulders
    s.group(1.0); s.box(m('steel'), tl(-13, 14, 0), (4.6, 9.4, 9.2), R, 1.6); tips = []
    for z in (-1, 1):
        o, e = tl(-12, 23, z * 7.4), tl(-15, 47, z * 13.5); s.group(.7); s.cone(m('cable'), o, e, 2.6, 2.2); u = norm(e - o); L = np.linalg.norm(e - o); [(s.group(.35), s.ell(m('copper'), o + u * L * t, (1.35, 4.8 - 1.7 * t, 4.8 - 1.7 * t), frame_from(u, V(1, 0, 0)))) for t in np.linspace(.08, .82, 7)]; s.group(.6); s.ell(m('steel'), e, (4.4, 4.4, 4.4)); s.group(.1); tips.append(e + V(1, 2.4, 0))
    c = tl(4.6, 35, 0); HR, hl = skull(p, c); mo = p['mo']; s.group(1.4); s.cone(M, tl(1, 22, 0), hl(-1, -6, 0), 4.6, 4.2); s.group(2.2); s.ell(M, hl(0, 1, 0), (10.4, 10.4, 10.0), HR); s.ell(M, hl(3.0, -6.4 - 2 * mo, 0), (7.6, 5.4, 7.8), HR); hg = s.g; s.group(.9); s.cone(M, hl(10, 0, 0), hl(12.2, -2.6, 0), 1.3, 1.8); [s.ell(M, hl(-1, -.6, z * 10.2), (2.4, 3.4, 1.5), HR) for z in (-1, 1)]
    s.group(.8); s.ell(m('steel'), hl(-1.0, 6.2, 0), (10.6, 6.6, 10.4), HR); cg = s.g; s.group(.4); s.chain(m('copper'), [hl(-1 + 10.8 * math.cos(t), 4.0, 10.6 * math.sin(t)) for t in np.linspace(0, T_, 17)], [1.4] * 17)
    for z in (-1, 1): s.group(.5); s.cone(m('copper'), hl(-1, 10, z * 5.4), hl(-1.4, 17, z * 7.4), 1.6, 1.3); s.group(.4); s.ell(m('glow'), hl(-1.5, 18.4, z * 7.8), (2.3, 2.3, 2.3)); s.group(.5); s.chain(m('cable'), [hl(-7, 8, z * 5), hl(-15, 8, z * 8), tl(-15, 30, z * 7), tl(-13, 23, z * 4)], [1.3] * 4)
    def face(z):
        U = z.R * 1.12; f = dome(10.4, 11, 10.0, 0, 1); q = lambda y, zz: z.fr(hl(*f(y, zz)))
        for zz, k_ in ((-4.6, 1.15), (4.4, .85)): x, y = q(.4, zz); z.oval(x, y, 3.1 * U * k_, 2.9 * U * k_, (30, 34, 46), [hg]); z.oval(x, y, 1.9 * U * k_, 1.9 * U * k_, (110, 210, 255), [hg]); z.oval(x, y, .9 * U * k_, .9 * U * k_, (255, 255, 255), [hg])
        J = lambda y, zz: z.fr(hl(3.0 + 7.6 * math.sqrt(max(.05, 1 - (zz / 8.4) ** 2)), y, zz)); T, B = -5.0, -7.4 - 3.8 * mo; z.poly([J(T, -5.4), J(T, 5.2), J(B + .6, 4.6), J(B, 0), J(B + .6, -4.6)], (18, 12, 26), [hg]); [z.poly([J(v, w), J(v, w + 1.7), J(v - g_, w + 1.4), J(v - g_, w + .3)], (226, 222, 186), [hg]) for v, g_, o in ((T + .2, 2.0, 0), (B - .2, -1.8, .9)) for w in (-4.6 + o, -2.2 + o, .2 + o, 2.6 + o)]
        seam(z, [q(-1.4, -8.4), q(-4.0, -7.0), q(-6.6, -6.4)], [hg], (52, 40, 60), .7 * U, 1.6 * U, 3); t = lambda y, zz: z.fr(tl(8.2 * math.sqrt(max(.05, 1 - (zz / 11.6) ** 2)), y, zz)); z.oval(*t(5, 3.6), 2.6 * U, 1.6 * U, (110, 74, 60), [tg])
    s.hd.append(face); H = []
    for z, h in ((1, p['hf']), (-1, p['hn'])):
        sh = tl(1, 21, z * 11.4); e, h = arm(s, M, sh, V(*h), 13.6, 13.6, (4.6, 4.1, 3.0), z); s.group(.9); s.cone(m('gown'), sh, sh + (e - sh) * .6, 5.8, 5.8); u = norm(h - e); [(s.group(.3), s.ell(m('copper'), e + (h - e) * t, (1.1, 4.4, 4.4), frame_from(u, UP + V(.1, 0, 0)))) for t in (.35, .52, .69)]; s.group(.4); s.chain(m('cable'), [tl(-10, 18, z * 9), (sh + e) / 2 + V(-7, 1, z * 4), e + V(-4, -1, z * 3), e + (h - e) * .35 + V(0, -3, z * 3)], [1.3] * 4); hand(s, M, h, norm(u + V(.3, .15, 0)), V(.1, -.4, -z), .3, .80, .55, z, 1.15); H.append(h + u * 9)
    A_ = [(tips[0], tips[1])] + ([(tips[0], tl(-20, 58, -22))] if int(i) % 2 else [(tips[1], tl(-12, 60, 22))])
    if p['arc'] > .5: A_ += [(H[0], H[1]), (H[1], tl(10, 6, -8)), (tl(-14, 16, -10), V(-26, 0, -16)), (tl(2, -8, -8), V(14 - 7 * (int(i) % 3), 0, -26))]
    if p['arc'] > 1.5: A_ += [(H[1], V(24, 0, -34)), (H[0], V(38, 0, 26)), (H[1], V(-10, 0, -40)), (H[0], V(4, 0, 38)), (tl(0, 4, -8), V(-24 + 9 * (int(i) % 3), 0, -24))]
    if anim == 'death' and i >= 3: A_ = A_[:1] if i < 6 else []
    s.over.append(arcs(A_, i, 1.4 if p['arc'] > 1.5 else 1.0)); s.pel = hip; return s, m.l, (300, 270, 150, 200), 4

# ================================================================================================ 6 THE SEWN BEAST
def beast(anim, i, n):
    """a pig's head, a cow's body, the legs of a goat and the arms of a chicken. None of them asked for it"""
    s = Scene(1.20, 32, 8); m = Mats(K(skin=('#7a3c44', '#ac6468', '#dc9690', '#f2beb0', '#ffe4d8'), hide_=('#8c8880', '#b8b4a8', '#e2ded2', '#f6f4ea', '#ffffff'), patch=('#16121a', '#262029', '#3a323e', '#564c5a', '#7a6e7e'), goat=('#33261c', '#54402e', '#7c6046', '#a48662', '#d0b68e'), hoof=('#0e0c10', '#1c181e', '#302a32', '#4c444e', '#726872'), plum=('#8a6a52', '#b89a78', '#e2cca6', '#f6ecd0', '#ffffff'), plum2=('#5a2c1c', '#8a482a', '#bc6e3e', '#de9a62', '#f6cc9c'), foot_=('#7a4a0c', '#b07418', '#e0a02c', '#f6c860', '#ffecb0'), claw_=('#1c1a22', '#2e2a34', '#484250', '#6a6472', '#908a98'), gold=('#5c3c10', '#94681c', '#c89a34', '#e8c864', '#fff0b4'), belt=('#3a1210', '#601e18', '#8c3224', '#b45440', '#dc8c70'), tooth=WHITE_, horn=('#5a5040', '#8a7c62', '#bcae8c', '#e2d8ba', '#fffbe8')))
    a = T_ * i / n; sn = math.sin(a); s.segs = []; M = m('skin'); p = K(lean=12 + sn, y=.8 * sn, tw=4, nod=4 + 2 * sn, tilt=-6 + 2 * sn, mo=.45, hf=(33, 38 + sn, 20), hn=(8, 32 - sn, -40), ff=(6, 0, 9, 0), fn=(-7, 0, -10, 0), kick=0.)
    if anim == 'walk': walk(p, i, n, 9, 4.6, 9.5, 0, 3.4, 1.0, 0, 3, 0)
    RUN = K(lean=57, nod=20, tilt=0, mo=.15, y=-3, x=-9, hf=(-12, 52, 27), hn=(-17, 48, -30))
    if anim == 'low': t = i / (n - 1); more(mix(p, RUN, ss(t * 1.6)), dict(fn=(-10 * abs(math.sin(math.pi * 2 * t)), 2.6 * max(0, -math.sin(T_ * 2 * t)), 0, 0)))
    if anim == 'charge': mix(p, RUN, 1); q_ = p['y']; walk(p, i, n, 15, 10, 8.5, 0, 2.5, 2.2, -4, 0, 0); p['nod'] += 3 * math.sin(2 * a)
    if anim == 'kick': FR = K(lean=80, x=-4, y=-5, nod=-26, hf=(37, 11, 17), hn=(33, 9, -23)); p = keys(p, [K(lean=32, nod=-4, y=-3, hf=(38, 30, 17), hn=(32, 26, -24)), FR, K(FR, y=-3, ff=(2, 3, 8, 0), fn=(-6, 3, -9, 0), mo=.7), K(FR, lean=93, y=5, ff=(-39, 40, 7, 0), fn=(-41, 33, -9, 0), kick=1., mo=1.1), K(FR, lean=92, y=5, ff=(-37, 38, 7, 0), fn=(-39, 31, -9, 0), kick=1., mo=.9), K(lean=46, nod=-8, x=0, y=-4, hf=(38, 24, 17), hn=(32, 20, -24), ff=(6, 0, 9, 0), fn=(-7, 0, -10, 0), kick=0., mo=.5)], range(6), i)
    knocked(s, p, anim, i, n, 61, 25, 17, 0, pv=38, hang=2); hip, R, tl = body(p, 35)
    if anim == 'kick' and 2.5 < i < 4.5: s.segs = []
    for z, f in ((1, p['ff']), (-1, p['fn'])):      # goat's legs: the knee forward, the hock back, on cloven hooves
        o = tl(-1, -2, z * 7.4); f = V(*f[:3]); kk = p['kick']; hk_ = f + V(-8.6, 14.0, 0) * (1 - kk) + V(14.6, -4.0, 0) * kk; kn, hk_ = ik(o, hk_, 13.6, 13.4, V(1, .15, z * .25)); fl = f + V(-1.0, 5.4, 0) * (1 - kk) + V(5.2, -1.2, 0) * kk; s.group(1.8); s.cone(m('goat'), o, kn, 8.4, 5.6); s.cone(m('goat'), kn, hk_, 5.4, 3.3); s.cone(m('goat'), hk_, fl, 3.0, 2.4); [strand(s, m('goat'), kn + (hk_ - kn) * t, V(-.7, -.5, z * .3), 6.4, V(-.1, -1, 0), 1.7, 4) for t in (.15, .5, .85)]; [strand(s, m('goat'), o + (kn - o) * t + V(-5.5, 0, z * 2), V(-.6, -.7, z * .2), 6.6, V(0, -1, 0), 2.0, 4) for t in (.4, .8)]
        for w in (-1, 1): s.group(.4); s.cone(m('hoof'), fl + V(.4, -.6, w * 1.4), f + V(3.0 * (1 - kk) - 1.6 * kk, 1.6 + 1.6 * kk, w * 2.0), 2.4, 2.5)
        s.group(.4); s.ell(m('goat'), fl + V(-.6, .6, 0), (3.2, 2.3, 3.2))
    s.group(3.2); s.ell(m('hide_'), tl(.6, 5, 0), (12.6, 11.6, 13.0), R); s.ell(m('hide_'), tl(0, 19, 0), (13.2, 13.2, 15.4), R); s.ell(m('hide_'), tl(-3, 28, 0), (10.6, 7.6, 14.0), R); bg = s.g; PT = [(V(10, 11, -9), 6.4), (V(9, 23, -11), 5.6), (V(12, 3, 3), 5.4), (V(-6, 14, -13), 7.5), (V(12, 18, 8), 6.0), (V(-9, 28, 4), 9.0)]; s.tex.append(((bg,), lambda P, N: (lambda d: np.where(np.min([np.linalg.norm(d - q, axis=1) - w - 1.1 * np.sin(np.arctan2(d[:, 1] - q[1], d[:, 2] - q[2]) * 3 + w) for q, w in PT], axis=0) < 0, m('patch'), 0))((P - hip) @ R)))
    c = tl(9.0, 38.5, 0); HR, hl = skull(p, c); mo = p['mo']; s.group(1.6); s.cone(M, tl(2, 27, 0), hl(-3, -3, 0), 9.6, 8.6); ng = s.g; s.group(.7); s.chain(m('belt'), [tl(3.4, 28.5, 0) + R @ rz(-24) @ V(10.6 * math.cos(t), 0, 11.0 * math.sin(t)) for t in np.linspace(0, T_, 17)], [1.7] * 17); s.group(.6); bl = tl(15.4, 20.0, -2); s.cone(m('gold'), bl + V(0, 3.6, 0), bl + V(0, -3.6, 0), 2.8, 4.8); s.group(.3); s.ell(m('hoof'), bl + V(.4, -8.0, 0), (1.7, 1.7, 1.7))
    s.group(2.6); s.ell(M, hl(-1, 1, 0), (11.4, 11.0, 11.4), HR); s.ell(M, hl(3, -4.6, 0), (9.4, 7.4, 11.0), HR); s.cone(M, hl(6, -1.0, 0), hl(14.4, -1.8, 0), 7.2, 5.6); hg = s.g; s.group(1.0); s.ell(M, hl(6.4, -8.0 - 3.0 * mo, 0), (8.0, 3.4, 6.6), HR @ rz(-10 * mo)); jg = s.g; s.group(.9); s.ell(M, hl(18.6, -1.6, 0), (2.2, 5.4, 6.2), HR @ rz(9)); sg = s.g
    for z in (-1, 1): s.group(.8); d = norm(HR @ (V(.55, .62, z * .55) if z > 0 else V(.35, -.25, z * .9))); o = hl(-1, 8.6, z * 7.6); s.ell(M, o + d * 5.4, (7.2, 1.6, 4.6), frame_from(d, HR @ V(.8, .5, 0))); s.group(.4); q0 = hl(9.6, -7.0, z * 6.4); s.chain(m('tooth'), [q0, q0 + HR @ V(2.2, 2.0, z * 2.4), q0 + HR @ V(2.2, 6.4, z * 3.0)], [1.6, 1.3, .3])
    if mo > .2: [(s.group(.1), s.cone(m('tooth'), hl(12.6 - abs(w) * .4, -7.2 - 2.4 * mo, w), hl(12.8 - abs(w) * .4, -4.8 - 2.0 * mo, w), .9, .3)) for w in (-3, -1, 1, 3)]
    s.group(.4); [s.cone(m('patch'), hl(-5 + 2 * q, 11 - .4 * q * q, 0), hl(-8 + 2.6 * q, 16.4 - .5 * q * q, 1), 1.2, .2) for q in range(-1, 4)]
    def face(z):
        U = z.R * 1.2; q = lambda x, y, zz: z.fr(hl(x, y, zz))
        for zz, k_ in ((-5.6, 1), (5.4, .9)): x, y = q(9.0, 4.4, zz); z.oval(x, y, 3.1 * U * k_, 2.9 * U * k_, (74, 16, 26), [hg]); z.oval(x, y, 2.1 * U * k_, 2.0 * U * k_, (255, 28, 26), [hg]); z.oval(x + .3 * U, y - .1 * U, .8 * U, .8 * U, (255, 226, 190), [hg]); g_ = np.sign(zz); z.stroke([q(9.6, 6.2, zz - 3.0 * g_), q(8.0, 9.0, zz + 2.6 * g_)], 1.3 * U, (112, 48, 54), [hg])
        for zz in (-2.2, 2.2): x, y = q(20.4, -1.4, zz); z.oval(x, y, 1.1 * U, 1.9 * U, (84, 26, 36), [sg])
        S_ = (44, 18, 30); seam(z, [q(2, 11.0, -3), q(2.6, 7, -8.6), q(1.0, 1, -11.6), q(1, -4, -11.8)], [hg], S_, .8 * U, 1.9 * U, 6); t = lambda y, zz: z.fr(tl(13.0 * math.sqrt(max(.04, 1 - (zz / 15.2) ** 2)), y, zz)); seam(z, [t(25, -1), t(18, -2.4), t(10, -1.2), t(2, -2.4)], [bg], (120, 20, 34), .9 * U, 2.1 * U, 8); seam(z, [t(12, -14), t(9, -10), t(7, -4)], [bg], S_, .8 * U, 1.9 * U, 5)
    s.hd.append(face)
    for z, h in ((1, p['hf']), (-1, p['hn'])):      # a chicken's wing, plucked half bare, with a chicken's foot sewn on for a hand
        sh = tl(0, 26, z * 14); e, h = ik(sh, V(*h), 15, 15, V(-1, -.3, z * .5)); s.group(1.4); s.cone(m('plum2'), sh, e, 6.0, 4.4); s.cone(m('plum2'), e, h, 4.4, 2.4); s.ell(m('plum2'), sh, (7.2, 6.6, 6.2)); u = norm(h - e); u0 = norm(e - sh)
        for A, B, w_, r0, r1, nj in ((sh, e, u0, 6.0, 4.4, 4), (e, h, u, 4.5, 2.6, 4)):
            e1 = norm(np.cross(w_, V(.2, .3, 1))); e2 = np.cross(w_, e1)
            for j in range(nj):
                f_ = (j + .35) / nj; o = A + (B - A) * f_; R_ = r0 + (r1 - r0) * f_
                for k in range(7): th = T_ * (k + .5 * (j % 2)) / 7; v = e1 * math.cos(th) + e2 * math.sin(th); d = norm(w_ + v * .16); s.group(.12); s.ell(m('plum' if (j + k) % 3 == 0 else 'plum2'), o + v * (R_ + .3) + d * 1.4, (4.0, .9, 2.4), frame_from(d, v))
        s.group(.5); s.cone(m('foot_'), h - u * 1.4, h + u * 5.0, 2.3, 2.0); w0 = h + u * 5.0; sd = norm(np.cross(u, UP)); v = np.cross(sd, u)
        for w, y_, L in ((-.85, .25, 7.4), (0, .40, 8.6), (.85, .25, 7.4), (0, -1.2, 5.4)): d = norm(u * (.9 if y_ > 0 else .1) + sd * w + v * y_); k_ = w0 + d * L; s.group(.4); s.cone(m('foot_'), w0, k_, 1.8, 1.35); s.ell(m('foot_'), k_, (1.6,) * 3); s.group(.2); s.cone(m('claw_'), k_, k_ + norm(d - v * .9 * np.sign(y_)) * 4.8, 1.2, .2)
    s.pel = hip; return s, m.l, (320, 280, 155, 210), 4

# ================================================================================================ 7 THE LANTERN GHOST
def lantern(anim, i, n):
    """she lights the way for the others"""
    s = Scene(1.10, 32, 7); m = Mats(K(skin=('#5c6888', '#8e9cb6', '#c4ceda', '#e6ecee', '#ffffff'), robe=('#101a3c', '#1c2c5c', '#2e4684', '#4e6cac', '#8aa4d4'), robe2=('#2a4a80', '#4672a8', '#74a0cc', '#a8cae4', '#dcf0fa'), obi=('#4c0c14', '#7c1620', '#b02a30', '#d85a50', '#f4a890'), hair_=('#040407', '#0b0b12', '#171823', '#292c3c', '#444a60'), gold=('#5c3c10', '#94681c', '#c89a34', '#e8c864', '#fff0b4'), paper=('#a03c10', '#d86a1c', '#fca038', '#ffd070', '#fff4c4'), wood_=('#140e0c', '#261a16', '#3c2a22', '#584036', '#7c5e4e'), cherry=('#a06878', '#cc94a0', '#f0c0c8', '#fce0e4', '#ffffff')))
    a = T_ * i / n; sn = math.sin(a); s.segs = []; M = m('skin'); p = K(y=2 + 1.6 * sn, lean=6 + sn, tw=6, nod=9 + 2 * sn, tilt=12 + 3 * sn, mo=.7, hf=(22, 42 + 1.6 * sn, 10), hn=(16, 38 + 1.6 * sn, -15)); dr = V(-9 - 2 * sn, 0, 2 * math.sin(a - 1)); bare = anim.endswith('_n') or anim in ('swing', 'death')
    if bare: p.update(hf=(27, 49 + 1.6 * sn, 14), hn=(24, 42 - 1.6 * sn, -19), lean=10 + sn, nod=2, tilt=-10 + 3 * sn, mo=1.1)      # without her lantern she only has her nails
    if anim[:4] == 'walk': p['lean'] += 7; more(p, dict(y=1.0 * math.cos(2 * a), hf=(2, 2, 0), hn=(2, 2, 0))); dr = V(-17 - 2.6 * math.cos(2 * a), 0, 3 * sn)
    if anim == 'swing': p = keys(p, [K(lean=-2, tw=-12, hn=(-6, 62, -27), mo=.8), K(lean=-9, tw=-24, hn=(-13, 66, -26), mo=1.2), K(lean=-11, tw=-26, hn=(-14, 67, -26), mo=1.3), K(lean=24, tw=22, x=6, hn=(33, 32, -22), mo=1.4), K(lean=22, tw=28, x=6, hn=(30, 25, -16), mo=1.), K(lean=14, tw=8, x=3, hn=(24, 34, -22))], range(6), i); dr = V(-12, 0, 0)
    knocked(s, p, anim, i, n, 56, 20, 13, pv=34, hang=3); hip, R, tl = body(p, 36); y0 = p['y']
    g0 = skirt(s, m('robe'), [(V(0, 38 + y0, 0), 6.6, 7.6), (V(0, 29 + y0, 0), 8.2, 9.6), (V(0, 19 + y0, 0), 8.8, 10.4), (V(0, 11 + y0, 0), 9.6, 11.6)], dr, 18, a, 7.5); s.tex.append(((g0,), lambda P, N: np.where(P[:, 1] < 17 + y0 + 2.5 * np.sin(np.arctan2(P[:, 2], P[:, 0]) * 4 + 1), m('robe2'), np.where(np.sin(P[:, 1] * .55 + 1) + np.sin(np.arctan2(P[:, 2], P[:, 0] + 4) * 6.0) > 1.62, m('cherry'), 0))))
    s.group(2.4); s.ell(m('robe'), tl(0, 5, 0), (7.0, 7, 8.2), R); s.ell(m('robe'), tl(.2, 15, 0), (7.4, 8.6, 9.0), R); s.ell(m('robe'), tl(0, 20.4, 0), (5.6, 4.0, 9.2), R); s.group(1.0); s.ell(m('obi'), tl(.2, 6, 0), (8.2, 4.8, 9.2), R); s.group(.6); s.box(m('obi'), tl(-9.4, 9, 0), (2.4, 5.0, 6.4), R, 1.4); s.group(.4); s.chain(m('gold'), [tl(8.4 * math.cos(t), 6, 9.4 * math.sin(t)) for t in np.linspace(-1.5, 1.5, 9)], [.9] * 9); s.group(.5); [s.chain(m('robe2'), [tl(-3, 24, z * 4.8), tl(3.4, 21.6, z * 5), tl(7.4, 15, z * 2.4), tl(8.0, 11, -z * .6)], [1.4, 1.6, 1.5, 1.2]) for z in (1, -1)]
    c = tl(3.4, 34, 0); HR, hl = skull(p, c); mo = p['mo']; s.group(1.4); s.cone(M, tl(0, 20, 0), hl(-1, -7, 0), 3.2, 3.2); s.group(2.4); s.ell(M, hl(1.0, -.4, 0), (9.6, 11.4, 9.6), HR); s.ell(M, hl(3.2, -7.4 - 1.6 * mo, 0), (6.2, 5.2, 6.0), HR); hg = s.g
    s.group(1.0); s.ell(m('hair_'), hl(-3.2, 3.4, 0), (10.4, 11.4, 11.4), HR); s.ell(m('hair_'), hl(3.0, 8.6, 0), (8.0, 4.4, 9.4), HR); [s.ell(m('hair_'), hl(-3.4, 1.0, z * 9.4), (6.4, 7.4, 4.2), HR) for z in (-1, 1)]; s.group(.9); s.ell(m('hair_'), hl(-4.4, 16.0, 0), (7.2, 5.4, 7.4), HR); s.group(.3); s.cone(m('gold'), hl(-4, 14.8, -14), hl(-4, 17.0, 14), .8, .8); [s.ell(m('gold'), hl(-4, 14.8 + (1.1 + z * 1.1), z * 14.4), (1.7,) * 3) for z in (-1, 1)]
    for q in range(5): t = T_ * q / 5; s.group(.15); s.ell(m('cherry'), hl(3.4, 11.4 + 2.2 * math.cos(t), -8.2 + 2.2 * math.sin(t)), (1.5,) * 3)
    s.group(.2); s.ell(m('gold'), hl(4.8, 11.4, -8.6), (1.2,) * 3); [strand(s, m('hair_'), hl(5.4, 6, z * 8.4), HR @ V(.2, -1, z * .1), 21, V(-.15, -1, 0), 1.0, 6, 1.2, a + z) for z in (-1, 1)]
    anim == 'death' and i >= 5 or embers(s, c, [hl(10.8, 1.6, z * 4.4) for z in (-1, 1)], 1.1 if bare else .9)
    def face(z):
        U = z.R * 1.1; f = dome(9.6, 13.5, 9.6, 1); q = lambda y, zz: z.fr(hl(*f(y, zz)))
        for zz in (-4.4, 4.2): x, y = q(1.6, zz); z.oval(x, y, 3.0 * U, 2.5 * U, (20, 10, 26), [hg]); z.stroke([q(6.4, zz - 1.7), q(6.8, zz + 1.7)], 1.2 * U, (120, 132, 164), [hg])
        T, B = -3.2, -6.6 - 5 * mo; z.poly([q(T + 2.4, -6.8), q(T - .4, -3.4), q(T - .9, 0), q(T - .4, 3.4), q(T + 2.4, 6.6), q(B + 3.4, 4.6), q(B, 0), q(B + 3.4, -4.8)], (12, 6, 16), [hg])
        for w in (-4.6, -2.8, -1.0, .8, 2.6, 4.4): z.poly([q(T + .5, w - .8), q(T + .5, w + .8), q(T - 2.6, w)], (236, 238, 240), [hg]); z.poly([q(B + .4 + abs(w) * .55, w * .85 - .7), q(B + .4 + abs(w) * .55, w * .85 + .7), q(B + 2.9 + abs(w) * .4, w * .85)], (214, 220, 230), [hg])
    s.hd.append(face); hf, hn = V(*p['hf']), V(*p['hn']); u = norm(hf + V(4, 0, -1) - hn); P0, P1 = hn - u * 9, hn + norm(u + V(0, .34, 0)) * 40
    for z, h in ((1, hf), (-1, hn)):
        sh = tl(0, 20, z * 8.4); e, h = arm(s, m('robe'), sh, h, 13.4, 13.6, (4.4, 4.2, 3.0), z); w = norm(h - e); A = [e + (h - e) * t for t in (0, .4, .8)]; lo = [q + V(-1.4, -d, 0) for q, d in zip(A, (5, 11, 14))]; s.group(1.0); [s.quad(m('robe'), A[j], A[j + 1], lo[j + 1], lo[j], 1.5) for j in (0, 1)]; s.group(.4); s.chain(m('robe2'), lo, [1.3] * 3); d = norm(V(.8, .1, -z * .5)); w_ = norm(w + V(.2, .1, 0)); hand(s, M, h, w_, V(.3, -.8, 0), .30, .68, .55, z, 1.3, m('hair_')) if bare or anim == 'drained' else hand(s, M, h - d * 2, d, V(.1, -.6, -z * .6), .85, .60, .1, z, 1.0)
        if anim == 'swing' and z < 0: s.segs = [(h, h + w_ * 14)]
    if bare or anim == 'drained': s.pel = hip; return s, m.l, (320, 270, 140, 210), 4
    s.group(.7); s.chain(m('wood_'), [P0, hn, hn + (P1 - hn) * .6, P1, P1 + V(3.4, -1.8, 0)], [1.3, 1.3, 1.2, 1.0, .8]); q0 = P1 + V(3.4, -2.2, 0); sw = 2.2 * math.sin(a - .8); lc = q0 + V(sw, -17.5, 0); s.group(.2); s.cone(m('wood_'), q0, lc + V(0, 11, 0), .5, .5)
    s.group(.9); s.ell(m('paper'), lc, (9.4, 11.0, 9.4)); lg = s.g; s.tex.append(((lg,), lambda P, N: np.where(np.mod(P[:, 1] - lc[1] + 40, 3.3) < .7, -1, 0))); s.group(.4); [s.cone(m('wood_'), lc + V(0, y - .9, 0), lc + V(0, y + .9, 0), 4.6, 4.6) for y in (-10.6, 10.6)]; s.group(.3); s.chain(m('obi'), [lc + V(0, -12, 0), lc + V(-1 - sw * .4, -16, 0), lc + V(-2 - sw, -20, 0)], [1.0, 1.6, .7])
    L_ = ry(26); lf = lambda y, zz: lc + L_ @ V(9.4 * math.sqrt(max(.05, 1 - (y / 11.0) ** 2 - (zz / 9.4) ** 2)), y, zz)
    def lamp(z):      # the lantern has a face as well
        U = z.R * 1.1; q = lambda y, zz: z.fr(lf(y, zz)); x, y = q(3.0, 0); z.oval(x, y, 4.0 * U, 3.0 * U, (255, 250, 226), [lg]); z.oval(x, y, 1.8 * U, 2.1 * U, (150, 16, 20), [lg]); z.oval(x, y, .8 * U, 1.3 * U, (20, 6, 8), [lg]); z.poly([q(-2.4, -6.6), q(-3.6, 0), q(-2.4, 6.4), q(-6.2, 4), q(-7.2, 0), q(-6.2, -4)], (110, 14, 14), [lg]); [z.poly([q(-2.7 - .1 * (4 - abs(w)), w - .9), q(-2.7 - .1 * (4 - abs(w)), w + .9), q(-5.2, w)], (255, 246, 210), [lg]) for w in (-3.8, -1.3, 1.3, 3.8)]
    s.hd.append(lamp); s.under.append(disc([(27, (255, 170, 60, 34)), (20, (255, 196, 90, 52))], lc)); s.pel = hip; return s, m.l, (320, 270, 140, 210), 4

# ================================================================================================ 8 THE BARNACLE BRUTE
def brute(anim, i, n):
    """he was a ship's carpenter. The sea gave him back with a few things added"""
    s = Scene(1.6, 32, 8); m = Mats(K(skin=('#1c3440', '#305462', '#4e7c86', '#7ca4a6', '#b4ccc6'), shell=('#5c1810', '#92301a', '#cc5a2c', '#ee8e54', '#ffd0a0'), belly=('#5e7470', '#8ca09a', '#bccac0', '#dfe6da', '#fbfcf2'), barn=('#565248', '#88826f', '#b8b29a', '#dcd8c4', '#f8f6ea'), hole_=('#0c0c12', '#16161e', '#24242e', '#383844', '#545464'), pants=('#1c1c28', '#30303f', '#4a4a5c', '#6a6a7e', '#9494a6'), weed=('#12301c', '#1e4c2a', '#32703a', '#58984c', '#94c47c'), rope=('#5a4424', '#846a3c', '#b0955c', '#d6c08c', '#f4e6c0'), tooth=WHITE_, claw_=('#14181c', '#222a30', '#364048', '#525e66', '#78868c')))
    a = T_ * i / n; sn = math.sin(a); s.segs = []; M = m('skin'); p = K(lean=16 + sn, y=.8 * sn, tw=-14, nod=-6, tilt=3 * sn, mo=.5, hf=(-4, 15 + sn, 29), hn=(20, 22 + sn, -27), ff=(7, 3.8, 12, 0), fn=(-7, 3.8, -12, 0), op=.45 + .1 * sn, cd=0.)
    if anim == 'walk': walk(p, i, n, 8, 4, 12.5, 3.8, 4, 1.2, 0, 0); more(p, dict(hf=(-4 * math.cos(a), 0, 0), hn=(0, 1.2 * math.cos(2 * a), 0)))
    if anim == 'block': h = (1., .7, .3)[min(2, int(i))]; more(p, dict(lean=-12, hn=(-7, 2, 0), y=-1.5, nod=8, fn=(-4, 0, 0, 0), cd=9), h); p['op'] = .1
    if anim == 'swing': p = keys(p, [K(lean=4, tw=-26, hn=(-1, 47, -33), cd=58, op=.6), K(lean=-5, tw=-32, hn=(-9, 57, -31), cd=88, op=.9, mo=.9, nod=2), K(lean=-7, tw=-34, hn=(-10, 58, -31), cd=93, op=1., mo=1., nod=2), K(lean=33, tw=6, hn=(27, 17, -25), cd=-18, op=.05, mo=1.2, ff=(14, 3.8, 12, 0), y=-3), K(lean=34, tw=6, hn=(27, 14, -25), cd=-15, op=.05, mo=.8, ff=(14, 3.8, 12, 0), y=-3), K(lean=32, tw=0, hn=(26, 14, -26), cd=-14, op=.1, mo=.6, ff=(12, 3.8, 12, 0), y=-2.6)], range(6), i)
    if anim == 'tired': p.update(lean=32 + 2 * sn, tw=0, hn=(26, 14 + .4 * sn, -26), cd=-14, op=.12, mo=.7 + .3 * sn, nod=8 + 3 * sn, ff=(12, 3.8, 12, 0), y=-2.6 + .6 * sn, hf=(12, 17 + sn, 25))
    knocked(s, p, anim, i, n, 55, 26, 19, 3.8, pv=32, wf=11, hang=3)
    if anim in ('drained', 'death'): p['cd'] = -58 if anim == 'drained' else 60 * ss(i / 1.2) - 90 * ss((i - 1.5) / 2.5)
    hip, R, tl = body(p, 28)
    for z, f in ((1, p['ff']), (-1, p['fn'])): Fp = rz(f[3]); k, f = leg(s, m('pants'), tl(0, -1, z * 7.6), V(*f[:3]), 13.4, 13.0, (8.4, 7.0, 5.0), z=z); s.group(.6); rags(s, m('pants'), ringpts(f + V(0, 4, 0), V(0, -1, 0), 5.6, 8), V(0, -4, 0), 2, .8); s.group(.7); s.ell(M, f + Fp @ V(-1, -1, 0), (4.4, 3.4, 4.4), Fp); s.ell(M, f + Fp @ V(4.6, -1.9, z * .8), (6.6, 2.5, 5.0), Fp); [(s.group(.2), s.cone(m('claw_'), f + Fp @ V(9.4, -2.2, z * .8 + w), f + Fp @ V(12.6, -3.0, z + w * 1.2), 1.3, .3)) for w in (-3, 0, 3)]
    s.group(3.2); s.ell(m('pants'), tl(0, 0, 0), (11.4, 8.4, 12.8), R); s.group(3.0); s.ell(M, tl(0, 13, 0), (13.6, 13.0, 15.6), R); s.ell(M, tl(-2, 26, 0), (14.0, 11.6, 20.0), R); bg = s.g; s.group(1.2); s.ell(m('belly'), tl(6.6, 13.6, 0), (9.2, 13.4, 11.6), R); yg = s.g; s.tex.append(((yg,), lambda P, N: np.where(np.mod(((P - hip) @ R)[:, 1] + 40, 5.0) < .8, -1, 0)))
    s.group(1.0); s.chain(m('rope'), [tl(12.0 * math.cos(t), 2.4, 13.6 * math.sin(t)) for t in np.linspace(0, T_, 19)], [1.9] * 19)
    def barnacle(o, d, r): d = norm(d); s.group(.4); s.cone(m('barn'), o - d * r * .4, o + d * r * .9, r, r * .62); s.group(.15); s.ell(m('hole_'), o + d * r * 1.45, (r * .22, r * .44, r * .44), frame_from(d, V(.1, .3, 1)))
    for x, y, z, r in ((-6, 36, -13, 4.6), (2, 34, -17, 3.4), (-12, 30, -14, 3.8), (-1, 38, -7, 3.2), (-11, 36, -4, 4.2), (-8, 37, 9, 4.0), (0, 37, 15, 3.6), (-13, 22, -13, 3.0), (-7, 27, -20, 3.0)): barnacle(tl(x, y, z), R @ V(x * .8 + 1, y - 24, z), r)
    c = tl(11, 35, 0); HR, hl = skull(p, c, 30); mo = p['mo']; s.group(2.0); s.ell(M, hl(0, 0, 0), (10.0, 9.4, 10.0), HR); s.ell(M, hl(3.6, -5.0 - 2 * mo, 0), (8.6, 5.6, 9.6), HR); hg = s.g; s.group(.8); s.ell(M, hl(9.0, 4.4, 0), (2.8, 2.0, 8.0), HR); s.group(.6); s.ell(M, hl(10.8, -.6, 0), (2.0, 1.8, 2.6), HR); barnacle(hl(1, 8.4, 5), HR @ V(.2, 1, .5), 3.4); barnacle(hl(-4, 8.6, -2), HR @ V(-.4, 1, -.2), 3.0)
    for q in range(8): z = (q - 3.5) * 2.3; s.group(.3); strand(s, m('weed'), hl(10.6 - abs(z) * .34, -7.4 - 1.8 * mo, z), HR @ V(.5, -1, 0), 11 + 3 * (q % 3), V(0, -1, 0), 1.5, 5, 1.2, a + q)
    [s.cone(m('tooth'), hl(11.4 - abs(w) * .3, -5.8 - 2 * mo, w), hl(12.0 - abs(w) * .3, -2.4 - mo, w), 1.3, .3) for w in (-5, 4.8)]; lights(s, c, [hl(10.2, 1.8, z * 4.6) for z in (-1, 1)] if not (anim == 'death' and i >= 5) else [], 2.2, ((90, 255, 190), (170, 255, 220), (244, 255, 250)))
    def face(z): U = z.R * 1.2; J = lambda y, zz: z.fr(hl(3.6 + 8.4 * math.sqrt(max(.05, 1 - (zz / 9.8) ** 2)), y, zz)); z.stroke([J(-4.4, -7.6), J(-3.4 - mo, -3), J(-3.4 - mo, 3), J(-4.4, 7.6)], (1.2 + 2 * mo) * U, (14, 16, 26), [hg])
    s.hd.append(face)
    # ---- his far arm is still his own
    sh = tl(0, 28, 18); e, h = arm(s, M, sh, V(*p['hf']), 15, 15, (7.4, 6.0, 4.6), 1); s.group(.5); s.chain(m('rope'), [q for q in ringpts(e + (h - e) * .75, h - e, 5.2, 10)], [1.2] * 11); hand(s, M, h, norm(h - e + V(3, 0, 0)), V(.2, -.2, -1), .45, 1.12, .4, 1, 1.0, m('claw_'), None, 1.15)
    # ---- the near one ends in a crab's claw as big as his chest
    sh = tl(1, 27, -18); e, h = ik(sh, V(*p['hn']), 13, 11, V(-.6, -.7, -.9)); s.group(1.4); s.cone(M, sh, e, 7.6, 6.6); s.group(1.0); s.ell(m('shell'), sh + V(-1, 3, -2), (9.6, 7.4, 8.4), R @ rx(-25)); s.group(1.2); s.cone(m('shell'), e, h, 6.8, 7.4); s.ell(m('shell'), e, (7.2, 7.2, 7.2)); d = rz(p['cd']) @ norm(V(.97, .02, .10)); u = rz(p['cd']) @ norm(V(-.02, 1, 0)); F = frame_from(d, u); C = lambda x, y, z=0: h + F @ V(x, y, z); op = p['op']
    s.group(1.4); s.ell(m('shell'), C(10, 0), (13.4, 12.0, 8.4), F); s.ell(m('shell'), C(17, 5.0), (10.0, 8.0, 7.0), F); cg = s.g; s.chain(m('shell'), [C(20, 8), C(30, 11), C(38, 7.0), C(42, 1.0)], [7.4, 5.8, 3.6, .8]); spots(s, cg, h, F, m('belly'), ((.6, .3), (.7, 1.3), (.5, 2.4)), 2.2); pv = C(15, -7); Q = F @ rz(-20 * op); X = lambda x, y: pv + Q @ V(x, y, 0); s.group(1.0); s.chain(m('shell'), [X(0, 0), X(9, -3.6), X(18, -1.0), X(23, 5.0)], [6.4, 5.0, 3.2, .7])
    for q in range(4): s.group(.2); s.cone(m('tooth'), C(24 + q * 4.0, 4.4 + .4 * q - (q == 3) * 1.6), C(23.4 + q * 3.8, .6 + .4 * q), 1.8, .5); s.cone(m('tooth'), X(5 + q * 4, .2 + .5 * q), X(5.4 + q * 3.8, 3.8 + .7 * q), 1.6, .5) if q < 3 else None
    if anim == 'swing': s.segs = [(C(8, 4), C(42, 4))]
    barnacle(C(6, 3, -7.4), F @ V(0, .3, -1), 3.2); barnacle(C(1, -5, -6.8), F @ V(-.2, -.3, -1), 2.6); barnacle(C(13, 10.4, -4), F @ V(0, 1, -.6), 2.8)
    s.group(.4); [strand(s, m('weed'), tl(-3 + 3 * q, 33 - q, -20), V(0, -1, -.2), 15 + 4 * (q % 2), V(0, -1, 0), 1.6, 5, 1.4, a + q) for q in range(-1, 2)]
    s.pel = hip; return s, m.l, (446, 368, 210, 276), 4

# ================================================================================================ 9 THE MAGMA CRAWLER
def magma(anim, i, n):
    """it is what the floor of the Inferno looks like when it gets up"""
    s = Scene(1.24, 34, 12); m = Mats(K(skin=('#120c10', '#221a1e', '#383034', '#5a4e50', '#847674'), lava=('#a81c08', '#e84c10', '#ff8c20', '#ffc84c', '#fff4b0'), hot=('#e84c10', '#ff9020', '#ffd050', '#fff0a0', '#ffffff'), crust=('#1a1012', '#2c1a1a', '#442624', '#5c3630', '#7a4c40'), horn=('#2c1814', '#4c2c22', '#744a38', '#a07458', '#ccaa88'), tooth=('#8c6c4c', '#bc9c70', '#e8d0a0', '#fff0cc', '#ffffff'))); a = T_ * i / n; s.segs = []; M = m('skin'); N_ = 7; dead = anim == 'death'; over = dead or anim == 'drained'
    p = K(rear=.50, mo=.6 + .1 * math.sin(a), x=0., curl=0.); P = []
    if anim == 'walk': p.update(rear=.34 + .06 * math.sin(a))
    if anim == 'swing': p = keys(p, [K(rear=.9, mo=.5, x=-3), K(rear=1.35, mo=.9, x=-7), K(rear=1.45, mo=1., x=-8), K(rear=.12, mo=.12, x=13), K(rear=.10, mo=.05, x=13), K(rear=.3, mo=.4, x=6)], range(6), i)
    if anim == 'hurt': h = hk(i); more(p, dict(rear=.75, mo=.4, x=-7), h)
    if anim == 'drained': p.update(rear=.2, mo=.8 + .1 * math.sin(a), curl=.7 + .3 * math.sin(a)); s.place(rx(150 + 6 * math.sin(a)), V(0, 54, 0))
    if dead: d_, x_, y_ = seq([(24, -4, 26), (75, -9, 52), (125, -14, 58), (168, -17, 50), (188, -18, 47), (177, -18, 44), (180, -18, 43), (180, -18, 43)], min(7, i)); s.place(rx(d_), V(x_, y_, 0)); p.update(rear=.35 * (1 - ss((i - 2) / 2)), mo=.9 - .4 * ss((i - 3) / 3), curl=ss((i - 1) / 4))
    lv = 'crust' if dead and i >= 5.5 else 'lava'      # it goes out like a coal
    for k in range(N_): x = 24 - k * 10.4; up = p['rear'] * max(0, 1 - k / 2.6) ** 1.5; P.append(V(x - 5 * up + p['x'] * max(0, 1 - k / 4), 10.6 + 17 * up + 1.0 * math.sin(a - k * .9) - 3.4 * max(0, k - 4) / 2, 3.4 * math.sin(k * .85 + .4 * math.sin(a))))
    s.group(1.0); s.chain(m(lv), P, [9.4, 9.4, 9.8, 9.8, 9.0, 7.2, 4.6])
    for k in range(N_):
        o = P[k]; d = norm(P[max(0, k - 1)] - P[min(N_ - 1, k + 1)]); F = frame_from(d, UP); r = (10.2, 11.2, 12.2, 12.0, 10.8, 8.6, 5.6)[k]; Q = lambda x, y, z: o + F @ V(x, y, z) * r / 12
        if k: s.group(.9); s.ell(M, Q(-.4, 2.6, 0), (4.9, r * .96, r * 1.12), F); g = s.g; s.tex.append(((g,), lambda P_, N, o=o, F=F, k=k: (lambda q: np.where(np.abs(np.sin(q[:, 2] * .34 + k) * 2.4 + 1.4 * np.sin(q[:, 1] * .9 + k * 2) - .3) < .34, m(lv), 0))((P_ - o) @ F))); [(s.group(.5), s.cone(M, Q(-1, 11.0 - abs(w) * 3.0, w * 7), Q(-5.4, 19.5 - abs(w) * 5.0, w * 9.5), 3.4 * r / 12, .4)) for w in (-1, 0, 1)]
        if 0 < k < N_ - 1:
            for z in (1, -1):
                u = i / n + k * .17 + (.5 if z > 0 else 0); free = k <= 2 and p['rear'] > .8 and k == 1 or over; A = gait(u, 5.5, 4.2)[:2] if anim == 'walk' else (0, 1.2 * max(0, math.sin(T_ * u))); f = V(o[0] + 3 + A[0], 1.6 + A[1], z * 22) if not free else V(o[0] + 15, o[1] + 3 + 1.6 * math.sin(a + z), z * 14) if not over else V(o[0] + 4 + 3 * math.sin(a + k * 2 + z), o[1] - 20 + 6 * p['curl'], z * (22 - 12 * p['curl'])); b = Q(0, -2, z * 9); kn, f = ik(b, f, 11.4, 12.6, V(.1, 1, z * .5) if not free else V(-.2, -.4, z)); s.group(.9); s.cone(M, b, kn, 3.8, 3.2); s.group(.3); s.ell(m(lv), kn, (3.1,) * 3); s.group(.7); s.cone(M, kn + (f - kn) * .12, f, 3.5, 2.1); [(s.group(.2), s.cone(m('horn'), f, f + norm((V(1, -.1, w * .7) if not free else V(1, -.6, w * .6)) + V(0, 0, z * .2)) * 5.4, 1.5, .3)) for w in (-1, 0, 1)]
    o = P[0]; HR = ry(20) @ rz(-10 + (34 * max(0, p['rear'] - .5) if anim == 'swing' else 0) + (16 * hk(i) if anim == 'hurt' else 0)); hl = lambda x, y, z: o + V(4, 2.4, 0) + HR @ V(x, y, z); mo = p['mo']; s.group(.6); s.ell(m('hot' if lv == 'lava' else 'crust'), hl(3.6, -2.0, 0), (7.4, 3 + 3.6 * mo, 7.8), HR); s.group(1.4); s.ell(M, hl(0, 4.6, 0), (11.8, 7.0, 11.4), HR @ rz(9)); s.ell(M, hl(7.6, 4.8, 0), (6.8, 4.6, 7.6), HR @ rz(4)); hg = s.g; s.group(1.2); s.ell(M, hl(3.4, -6.6 - 3.4 * mo, 0), (10.2, 3.6, 9.2), HR @ rz(-14 * mo)); jg = s.g
    for q in range(7): w = (q - 3) * 2.2; x = 13.4 - w * w * .10; s.group(.15); s.cone(m('tooth'), hl(x - .6, 1.8, w), hl(x + .2, -3.0 - (q % 2) * 1.4, w), 1.3, .25); s.cone(m('tooth'), hl(x - 1.6, -5.0 - 4.2 * mo, w * .9), hl(x - .8, -1.4 - 3.4 * mo, w * .9), 1.2, .25)
    for z in (-1, 1): s.group(.7); s.chain(m('horn'), [hl(-3, 9, z * 6.6), hl(-9, 14, z * 10.5), hl(-10, 21, z * 11.6), hl(-5, 25, z * 11.0)], [3.2, 2.6, 1.7, .4])
    s.tex.append(((hg, jg), lambda P_, N: (lambda q: np.where((np.abs(np.sin(q[:, 2] * .42 + .6) * 2 + 1.2 * np.sin(q[:, 0] * .5 + q[:, 1] * .3) - .8) < .24) & (q[:, 0] < 7), m(lv), 0))((P_ - o) @ HR))); lights(s, hl(0, 4, 0), [hl(11.6, 7.4, z * 4.8) for z in (-1, 1)] if lv == 'lava' else [], 2.5, ((255, 120, 20), (255, 190, 60), (255, 250, 210)))
    dr = [hl(12.8, -6.4 - 4 * mo, -2.0), hl(13.2, -11 - 5 * mo, -2.2)]; s.group(.2); over or s.cone(m('hot'), dr[0], dr[1], 1.2, 1.5)
    for q, (x, z, r) in enumerate(((-8, 3, 27), (-30, -2, 18), (12, -1, 16)) if not over else ()): s.group(.1); s.ell(m('lava'), V(x, .3, z), (r, .9, 13 - 3 * (q > 0)))
    s.pel = V(-8, 12, 0); return s, m.l, (340, 210, 190, 160), 4

# ================================================================================================ 10 THE FALLEN CHOIRBOY
def choir(anim, i, n):
    """the choir has been silent since heaven fell, all but one voice"""
    ASH = ('#3a3f4a', '#5f6672', '#878f9b', '#a9b0ba', '#ccd2d9'); SMOKE = ('#23262e', '#3f444f', '#666c79', '#8f95a2', '#bfc4cd'); SMOKE2 = ('#1c1e25', '#343842', '#555a66', '#7a808d', '#a8adb8'); BLOODY = ('#3a060c', '#6e0c16', '#a81824', '#d0343a', '#f07068')
    s = Scene(1.10, 32, 7); m = Mats(K(skin=ASH, robe=SMOKE2, robe2=SMOKE, hoodm=SMOKE, inner_=('#050406', '#09080b', '#0d0b10', '#121016', '#18151d'), red=BLOODY, wing=('#1f2229', '#3b404b', '#626875', '#8b919e', '#b9bec8'), wing2=('#191b21', '#30343e', '#505662', '#747a87', '#a0a6b1'), page=('#5a5450', '#8a827a', '#bab0a4', '#d8d0c4', '#efe9de'), book=('#1a0408', '#3a0a10', '#64141c', '#8e2228', '#b84440')))
    a = T_ * i / n; sn = math.sin(a); s.segs = []; M = m('skin'); y0 = 9 + 1.8 * sn; p = K(y=y0, lean=2, tw=4, nod=-6 + 3 * sn, tilt=5 * sn, mo=.75 + .25 * math.sin(2 * a), hf=(16, 33 + y0 + sn, 8), hn=(14, 32 + y0 + sn, -10)); WK = 1.; dx = 0
    if anim == 'walk': p.update(lean=13, nod=2 + 3 * sn, mo=.5); dx = 3
    if anim == 'sing': p.update(lean=-7 + sn, nod=-17 + 4 * sn, mo=1.35 + .3 * math.sin(2 * a), tilt=4 * sn); WK = 1.35; dx = -2
    knocked(s, p, anim, i, n, 43 + y0, 17, 12, pv=34, hang=8)
    if anim == 'hurt': more(p, dict(hf=(-3, -4, -3), hn=(-2, -4, 4)), hk(i))      # he does not let go of the book
    if anim == 'death': y0 = 9 * (1 - ss((i - 1) / 3)); p['y'] = 9
    hold = not (anim == 'death' and i >= 1.5 or anim == 'drained'); hip, R, tl = body(p, 25)
    for z in (1, -1): o = tl(0, -8, z * 3.6); f = V(-3 - 2 * (z < 0) - 2 * dx, 10 + 1.8 * sn if anim != 'death' else 10, z * 3.6); s.group(1); s.cone(m('robe'), o, f, 3.0, 2.3); s.group(.6); F = rz(-48); s.ell(M, f, (2.7, 2.7, 2.6)); s.ell(M, f + F @ V(4, -.6, 0), (4.4, 2.1, 2.5), F)
    for z in (1, -1):      # the wings of the others, only smaller
        r = tl(-6, 19, z * 4); W = (1 + .16 * math.sin(2 * a)) * WK; el = r + V(-12, 15 * W, z * 9); tp = el + V(-13, 5 * W, z * 9); fl_ = ss((i - .5) / 2.5) if anim == 'death' else 0.; el = el * (1 - fl_) + (r + V(-1, 13, z * 13)) * fl_; tp = tp * (1 - fl_) + (r + V(-1, 15, z * 28)) * fl_      # (on the ground they lie spread out on both sides of him)
        for q in range(8): t = q / 7; o = r + (el - r) * min(1, t * 2) if t < .5 else el + (tp - el) * (t * 2 - 1); L = 14 + 9 * math.sin(t * 2.6); d = norm(V(-.42 - .45 * t, -1 + .75 * t, z * .30) * (1 - fl_) + V(0, -1, z * (.1 + .5 * t)) * fl_); s.group(.4); s.ell(m('wing' if q % 2 else 'wing2'), o + d * L * .5, (L * .56, 1.1, 3.1), frame_from(d, V(1, .2, 0)))
        s.group(.9); s.chain(m('wing'), [r, el, tp], [3.2, 2.9, 1.9])
    skirt(s, m('robe'), [(tl(0, 6, 0), 6.4, 7.4), (tl(0, -2, 0), 8.6, 10.0), (tl(-1, -10, 0), 10.6, 12.6), (tl(-2, -17, 0), 12.0, 14.6)], V(-2 - sn, 0, sn), 16, a, 4.5); skirt(s, m('robe2'), [(tl(0, 16, 0), 6.6, 8.6), (tl(0, 8, 0), 8.6, 10.2), (tl(0, 0, 0), 10.2, 12.2), (tl(-.4, -5, 0), 11.2, 13.4)], V(-1.2 - sn * .6, 0, sn * .6), 16, a, 5.0)
    s.group(2.0); s.ell(m('robe2'), tl(0, 14, 0), (7.0, 7.4, 9.0), R); s.group(.5); s.chain(m('red'), [tl(8.8 * math.cos(t), 5.6, 10.2 * math.sin(t)) for t in np.linspace(0, T_, 17)], [1.3] * 17); s.group(.4); s.cone(m('red'), tl(7.0, 16.5, -1), tl(7.8, 9.6, -1), 1.0, 1.0); s.cone(m('red'), tl(7.4, 14.2, -3.2), tl(7.4, 14.2, 1.2), 1.0, 1.0)
    c = tl(2, 33.4, 0); HR, hl = skull(p, c); mo = p['mo']; s.group(1.2); s.cone(m('inner_'), tl(0, 20, 0), hl(-1, -7, 0), 4.6, 4.6); s.group(1.6); s.ell(M, hl(0, -.6, 0), (10.0, 10.4, 9.8), HR); s.ell(M, hl(2.6, -6.6 - 1.8 * mo, 0), (7.4, 5.4, 7.4), HR); hg = s.g; s.group(.5); s.ell(M, hl(10.2, -1.6, 0), (1.3, 1.5, 1.5), HR)
    s.group(1.6); s.ell(m('hoodm'), hl(-1.2, 1.4, 0), (14.0, 14.4, 13.4), HR); s.cone(m('hoodm'), hl(-4, 8, 0), hl(-15, 13.5, 0), 8.0, 2.2); s.ell(m('hoodm'), hl(-3, -9, 0), (10.5, 9.0, 12.4), HR); s.ell(m('hoodm'), hl(16.0, -3.6, 0), (12.4, 13.4, 9.4), HR, op=1)
    rim = [hl(8.6 + 3.4 * math.cos(u) - 1.2 * abs(math.sin(u)), .2 + 12.2 * math.cos(u), 9.9 * math.sin(u)) for u in np.linspace(-2.5, 2.5, 19)]; s.group(.8); s.chain(m('hoodm'), rim, [2.3] * 19)
    s.group(.9); s.ell(m('hoodm'), tl(-1, 20.4, 0), (9.2, 4.4, 11.0), R)
    def face(z):
        U = z.R * 1.1; f = dome(10.0, 11.5, 9.8, 0, -.6); q = lambda y, zz: z.fr(hl(*f(y, zz))); D = (10, 6, 12); z.poly([q(9.6, -9.6), q(9.6, 9.6), q(-9, 9.6), q(-2.6, 6.0), q(-1.2, 0), q(-2.6, -6.0), q(-9, -9.6)], (24, 20, 28), [hg])
        J = lambda y, zz: z.fr(hl(2.6 + 7.8 * math.sqrt(max(.05, 1 - (zz / 8.2) ** 2)), y, zz)); x, y = J(-6.0 - 1.2 * mo, 0); z.oval(x, y, 2.6 * U, (1.3 + 2.4 * mo) * U, D, [hg]); z.oval(x, y + (.8 + .9 * mo) * U, 1.5 * U, .9 * U, (130, 24, 40), [hg])
    s.hd.append(face); anim == 'death' and i >= 5 or embers(s, c, [hl(10.8, 1.2, z * 4.6) for z in (-1, 1)], 1.2 if anim == 'sing' else 1.0); bk = V(18.5, 34 + y0 + sn, -1) if anim != 'hurt' else V((p['hf'][0] + p['hn'][0]) / 2 + 3.5, (p['hf'][1] + p['hn'][1]) / 2 + 1.5, -1); BR = ry(8) @ rz(-6) @ rx(-24)
    for z in (-1, 1) if hold else (): Z = BR @ rx(z * 13); s.group(.7); s.box(m('book'), bk + Z @ V(0, -.6, z * 5.4), (6.6, .8, 5.6), Z, .4); s.group(.4); s.box(m('page'), bk + Z @ V(0, 1.0, z * 5.0), (5.8, 1.0, 4.8), Z, .5); g = s.g; s.tex.append(((g,), lambda P, N, Z=Z: np.where((np.mod(((P - bk) @ Z)[:, 0] + 20, 2.6) < .7) & (((P - bk) @ Z)[:, 1] > 1.4), -1, 0)))
    for z, h in ((1, p['hf']), (-1, p['hn'])): sh = tl(0, 18.4, z * 8.0); e, h = arm(s, m('robe2'), sh, V(*h), 10.6, 11, (4.0, 4.0, 4.4), z, (-.5, -.9, .6)); u = norm(h - e); s.group(.4); s.cone(m('red'), h - u * 2.2, h - u * .2, 4.2, 4.0); hand(s, M, h, norm(u + V(.6, 0, -z * .1)), V(0, 1, -z * .2), .35, .56, .2, z, 1.0)
    s.pel = hip; return s, m.l, (300, 270, 150, 200), 4

# ================================================================================================ 11 THE BOG LEECH
def leech(anim, i, n):
    """there is no front and no back to it, only a mouth"""
    s = Scene(1.22, 32, 10); m = Mats(K(skin=('#1e1424', '#382440', '#5a3c5e', '#825e80', '#b494aa'), belly=('#5c3c34', '#8c6450', '#bc9474', '#deBe9c', '#f6e6cc'), mud=('#17170e', '#29291a', '#404028', '#5c5c3c', '#82825a'), gum=('#4c0c1c', '#80182e', '#b83448', '#dc6872', '#f8b0ac'), maw_=('#0c0408', '#180610', '#280a18', '#401226', '#602238'), tooth=WHITE_, weed=('#12301c', '#1e4c2a', '#32703a', '#58984c', '#94c47c'))); a = T_ * i / n; sn = math.sin(a); s.segs = []
    B = [V(-15, 2, 5), V(-15, 14, 4), V(-13, 27, 2), V(-7, 39, 0), V(3, 47, -1), V(14, 48, -2), V(23, 43.5, -2.4)]; sink = 0.; mud = 1.; gulp = 0.
    if anim == 'dive': sink = (0, .22, .55, .84, 1.)[min(4, int(i))] if i == int(i) else i / 4
    if anim == 'swim': sink = 1.
    if anim in ('leap', 'latch', 'death', 'drained', 'hurt'):
        mud = 1. if anim == 'hurt' else 0.
        if anim == 'hurt': h = hk(i); B = [b + V(-13, 1, 0) * h * (k / 6) ** 1.4 for k, b in enumerate(B)]
        if anim == 'leap': k_ = min(2, i) / 2; A_ = [V(-22, 2, 4), V(-20, 13, 3), V(-14, 24, 2), V(-5, 31, 0), V(6, 34, -1), V(17, 34, -2), V(27, 31, -2)]; C_ = [V(-46, 34, 3), V(-34, 37, 2), V(-22, 39, 1), V(-10, 40, 0), V(2, 40, -1), V(14, 39, -2), V(26, 37, -2)]; B = [x + (y - x) * k_ for x, y in zip(A_, C_)]
        if anim == 'latch': gulp = 1.; B = [V(-21, 9, 3), V(-25, 17, 2), V(-25, 27, 1), V(-20, 37, 0), V(-11, 44, -1), V(-1, 45, -2), V(8, 42, -2)]; B = [b + V(1.5 * math.sin(a - k * .9), 1.2 * math.cos(a - k * .9), 0) * (1 - k / 6) for k, b in enumerate(B)]
        if anim == 'drained': B = [V(-6, 8, 3), V(-8, 18, 2), V(-9, 29, 1), V(-7, 40, 0), V(-2, 50, -1), V(6, 55, -2), V(15, 54, -2)]; B = [b + V(2.4 * math.sin(a - k * .9), 0, 0) * (1 - k / 6) for k, b in enumerate(B)]
        if anim == 'death':      # a last twist in the air, and then it is as flat as a wet sock
            U_ = [V(-15, 4, 5), V(-20, 17, 4), V(-26, 29, 2), V(-29, 41, 0), V(-24, 52, -1), V(-13, 56, -2), V(-2, 53, -2)]; V__ = [V(2, 14, 5), V(-9, 23, 4), V(-21, 30, 2), V(-33, 33, 0), V(-44, 29, -1), V(-52, 21, -2), V(-57, 12, -2)]; W_ = [V(17, 9, 6), V(3, 9.5, 2), V(-11, 9.5, -3), V(-25, 9, -3), V(-39, 9, 1), V(-52, 9, 3), V(-64, 9, 0)]; X_ = [w * V(1, .82, 1) for w in W_]; B = [seq([u * .5 + b * .5, u, v, (v + w) / 2, w, x, x, x], min(7, i)) for b, u, v, w, x in zip(B, U_, V__, W_, X_)]
    B = [b + V(1.6 * math.sin(a - k * .5), .6 * math.sin(a - k * .7), 0) * (k / 6) * (anim in ('stand', 'dive')) - V(0, 62 * sink, 0) for k, b in enumerate(B)]; f = lambda t: seq(B, 0) if t <= 0 else (lambda q: B[int(q)] + (B[min(6, int(q) + 1)] - B[int(q)]) * (q - int(q)))(min(5.999, t * 6)); rr = lambda t: float(np.interp(t, (0, .2, .45, .7, .9, 1), (13.5, 13.6, 12.2, 10.4, 10.0, 11.0))) * (1 if not mud or t > .2 else 1) * (float(np.interp(t, (0, .25), (.42, 1))) if not mud else 1) * (1 + .13 * gulp * math.sin(a * 2 - t * 9)) * (1 - .12 * ss((i - 4) / 2) if anim == 'death' else 1)
    N_ = 19; C = [sum((f(max(0, min(1, k / (N_ - 1) + o))) for o in (-.08, -.04, 0, .04, .08)), V(0, 0, 0)) / 5 for k in range(N_)]
    for k in range(N_):
        if mud and C[k][1] < 1.5: continue
        t = k / (N_ - 1); d = norm(C[min(N_ - 1, k + 1)] - C[max(0, k - 1)]); r = rr(t) * (1 + .035 * math.sin(a * 2 - k * .8)); F = frame_from(d, V(-.5, .8, 0)); s.group(.45); s.ell(m('skin'), C[k], (3.3, r, r * 1.04), F); g = s.g
        s.tex.append(((g,), lambda P, N, c=C[k], F=F, r=r, k=k: (lambda q: np.where(q[:, 1] < -.42 * r - .8 * math.sin(k * 1.7), m('belly'), np.where(np.abs(np.arctan2(q[:, 1], -q[:, 2]) - .75) < .12 + .05 * math.sin(k * 2.2), m('gum'), 0)))((P - c) @ F)))
    e = C[-1]; d = norm(V(.80, -.12, -.62)) if anim not in ('leap', 'latch', 'death') else norm(V(.95, -.10, -.35)) if anim != 'death' else norm(norm(C[-1] - C[-4]) + V(0, .1, -.55)); F = frame_from(d, UP)
    if e[1] > 13 or not mud: leechhead(s, m, e, d, F, a, anim, i)
    for x, y, z, r, h in ((-14, .4, 3, 27, 2.6), (3, .2, -5, 17, 1.8), (-30, .2, -2, 14, 1.6)) if mud else ():
        w_ = 1 - .25 * sink; s.group(.4); s.ell(m('mud'), V(x * (1 if anim != 'swim' else 1.15), y, z), (r * w_, h, r * .60 * w_))
    if anim == 'swim':      # all there is to see of it: the mud heaps up in front, and its back comes through now and then
        up_ = .5 + .5 * math.sin(a); s.group(1.4); s.ell(m('mud'), V(2, 1.0, 0), (15, 6.6 + 1.2 * up_, 11)); s.ell(m('mud'), V(-13, .6, 1), (17, 4.6, 10)); s.group(.6)
        for q in range(6): x = -20 + q * 6.4; h_ = 2.0 + 6.6 * math.sin(math.pi * (q + .5) / 6) * (.62 + .38 * up_); s.group(.4); s.ell(m('skin'), V(x, h_, -1 + .8 * math.sin(a + q)), (3.6, 4.2, 5.4)); s.tex.append(((s.g,), lambda P, N, q=q: np.where(np.abs(P[:, 2] + 3.4 + .6 * math.sin(q)) < .8, m('gum'), 0)))
        for q in range(8): t = T_ * q / 8 + .3; s.group(.3); s.ell(m('mud'), V(-4 + 23 * math.cos(t), .8, 13 * math.sin(t)), (4.6, 1.6 + 1.0 * math.sin(a + q * 2.1), 3.2))
        s.pel = V(0, 6, 0); return s, m.l, (300, 220, 160, 170), 4
    if mud:
        for q in range(11): t = T_ * q / 11; s.group(.3); o = V(-15 + 16.4 * math.cos(t), 1.8, 4 + 14.6 * math.sin(t)); s.ell(m('mud'), o, (4.2, 3.4 + (1.4 + 2.2 * (anim == 'dive')) * math.sin(q * 2.3 + a), 3.8))
        [(s.group(.2), s.ell(m('mud'), V(x, 1.8 + r * .4, z), (r, r, r))) for x, z, r in ((9, -10, 2.4 + .5 * sn), (14, -6, 1.7), (-34, -6, 2.0 - .4 * sn))]
    if C[7][1] > 12 and anim != 'latch': s.group(.4); s.chain(m('weed'), [C[7] + V(-10, 4, -7), C[7] + V(-2, 3.0, -12.6), C[7] + V(6, -4, -11)], [1.3, 1.7, .8]); anim in ('death', 'leap') or strand(s, m('weed'), C[7] + V(-2, 3.0, -12.8), V(0, -1, 0), 15, V(0, -1, 0), 1.4, 5, 1.6, a)
    s.pel = V(-14, 14, 0); return s, m.l, (300, 220, 160, 170), 4
def leechhead(s, m, e, d, F, a, anim, i):
    X = lambda x, r, t: e + F @ V(x, r * math.cos(t), r * math.sin(t)); s.group(1.2); s.ell(m('skin'), e + d * 2, (6.0, 11.6, 11.6), F); s.group(.8); s.chain(m('gum'), [X(6.4, 9.8 + .5 * math.sin(q * 2 + a), T_ * q / 18) for q in range(19)], [2.9] * 19); s.group(.5); s.ell(m('maw_'), e + d * 5.6, (2.4, 9.0, 9.0), F)
    for ring, (nq, r0, r1, L) in enumerate(((12, 8.2, 4.4, 2.0), (7, 4.6, 1.8, 1.4))):
        for q in range(nq): t = T_ * (q + .5 * ring) / nq; s.group(.12); s.cone(m('tooth'), X(9.2 - ring * 1.4, r0, t), X(10.2 - ring * 1.4, r1, t), L, .2)
    s.group(.3); s.ell(m('gum'), e + d * 7.0, (1.3, 1.6, 1.6), F)
    for q in range(3): t = -.3 + .32 * q; lights(s, e, [X(2.6, 12.2, T_ - .55 + .34 * q)], 1.35, ((214, 220, 60), (240, 240, 120), (255, 255, 220)), slit=1.0, slant=0)
    for q in range(4): o = X(6.6, 10.4, math.pi + (q - 1.5) * .42); s.group(.2); s.chain(m('belly'), [o, o + V(.4, -4 - 2 * (q % 2), 0), o + V(.2, -7.0 - 5 * (q % 2) - 1.4 * math.sin(a + q), 0)], [1.0, .6, .9])

# ================================================================================================ 12 THE HUNCHBACKED BUTLER
def fork(s, m, o, d, u, k=1.0):
    d = norm(d); u = norm(u - d * (u @ d)); s.group(.5); s.cone(m('silver'), o - d * 9 * k, o + d * 6 * k, 1.5 * k, 1.0 * k); b = o + d * 8 * k; s.ell(m('silver'), b, (2.8 * k, 3.6 * k, 1.1 * k), frame_from(d, u)); [s.cone(m('silver'), b + u * w * k + d * k, b + u * w * 1.05 * k + d * 9 * k, .85 * k, .5 * k) for w in (-2.8, 0, 2.8)]
def knife(s, m, o, d, u, k=1.0): d = norm(d); u = norm(u - d * (u @ d)); s.group(.5); s.cone(m('wood_'), o - d * 7 * k, o + d * 1 * k, 1.7 * k, 1.6 * k); s.group(.3); a = o + d * 2 * k; s.quad(m('silver'), a - u * 1.4 * k, a + u * 2.6 * k, a + d * 12 * k + u * 2.6 * k, a + d * 17 * k - u * 1.4 * k, .7)
def butler(anim, i, n):
    """he has laid the table every evening for two hundred years, and nobody has ever praised the soup"""
    s = Scene(1.14, 32, 8); m = Mats(K(skin=('#4c4a34', '#78744e', '#a8a272', '#ccc89c', '#ecead0'), coat=('#0c0d14', '#181a26', '#282b3c', '#404458', '#62677e'), vest=('#3a1018', '#5e1c28', '#84303c', '#aa5058', '#d08c88'), linen=('#8a8674', '#b6b29c', '#dedac6', '#f4f1e2', '#ffffff'), pants=('#1c1a20', '#302d36', '#494550', '#66626e', '#8c8894'), boot=('#08070a', '#121016', '#201d26', '#3a3542', '#645e70'), silver=('#4a505c', '#7e8894', '#b8c4ce', '#e4ecf2', '#ffffff'), wood_=('#2a160c', '#4a2a16', '#704426', '#986640', '#c49468'), hair=('#565450', '#82807a', '#b0aea6', '#d8d6ce', '#fafaf4'), gold=('#5c3c10', '#94681c', '#c89a34', '#e8c864', '#fff0b4'), wine=('#3c0614', '#641022', '#942036', '#c04a54', '#e88e8c'), wart=('#584434', '#80644a', '#a88868', '#ceb090', '#ecd8bc')))
    a = T_ * i / n; sn = math.sin(a); s.segs = []; M = m('skin'); p = K(lean=30 + sn, y=.6 * sn, tw=4, nod=-8 + 2 * sn, tilt=8 + 2 * sn, mo=.4, hf=(34, 45 + sn, 17), hn=(-12, 57 + sn, -31), ff=(7, 3.4, 8, 0), fn=(-6, 3.4, -9, 0)); held = 'cut'
    if anim == 'walk': walk(p, i, n, 7, 2.6, 8.5, 3.4, 3.4, 1.4, 0, 0); more(p, dict(hf=(0, 1.2 * math.cos(2 * a), 0), hn=(2 * math.cos(a), 1.2 * math.sin(2 * a), 0)))
    if anim == 'throw': p = keys(p, [K(tw=-14, hn=(-19, 55, -32), lean=25), K(tw=-24, hn=(-23, 58, -31), lean=20, mo=.7), K(tw=-26, hn=(-24, 59, -31), lean=19, mo=.8), K(tw=4, hn=(30, 22, -40), lean=33, mo=1.1, ff=(12, 3.4, 8, 0)), K(tw=6, hn=(24, 12, -38), lean=34, mo=.9, ff=(12, 3.4, 8, 0)), K(tw=2, hn=(4, 22, -36), lean=32, ff=(9, 3.4, 8, 0))], range(6), i); held = 'cut' if i < 2.5 else None
    if anim == 'lob': p = keys(p, [K(tw=0, hn=(0, 28, -36)), K(tw=-16, hn=(-14, 26, -35), lean=33), K(tw=-24, hn=(-21, 25, -35), lean=36, mo=.7), K(tw=2, hn=(29, 22, -41), lean=25, mo=1.), K(tw=2, hn=(33, 26, -42), lean=24, mo=1.), K(tw=0, hn=(6, 26, -37), lean=28)], range(6), i); held = 'plate' if i < 2.5 else None
    knocked(s, p, anim, i, n, 47, 24, 25, 3.4, pv=31, hang=2, low=4)
    if anim == 'hurt': p['lean'] += 6 * hk(i); more(p, dict(hf=(3, -9, 1)), hk(i))      # (his back does not straighten any more, and the tray stays level)
    if anim == 'death': p['lean'] = 24 - 22 * ss((i - 2) / 2); p['nod'] = -20 - 22 * ss((i - 2) / 2); held = held if i < .5 else None
    if anim == 'drained': p['lean'] = 22; held = None
    tray = anim != 'drained' and not (anim == 'death' and i >= .5); hip, R, tl = body(p, 27)
    for z, f in ((1, p['ff']), (-1, p['fn'])): leg(s, m('pants'), tl(0, -1, z * 5), V(*f[:3]), 13.4, 13.4, (5.8, 4.4, 3.4), (1, .1, .5 * z), m('boot'), z, .95, f[3])
    for z in (-1, 1): s.group(.9); s.quad(m('coat'), tl(-6, 6, z * 1), tl(1, 5, z * 9.6), tl(-6, -14, z * 11.5) + V(-3, 0, 0), tl(-15, -16, z * 4) + V(-3 - sn, 0, 0), 1.2); s.tri(m('coat'), tl(-6, -14, z * 11.5) + V(-3, 0, 0), tl(-15, -16, z * 4) + V(-3 - sn, 0, 0), tl(-14, -24, z * 7) + V(-5 - sn, 0, 0), 1.0)
    s.group(2.6); s.ell(m('coat'), tl(-1, 5, 0), (8.0, 8.4, 9.6), R); s.ell(m('coat'), tl(-2, 16, 0), (9.6, 10.4, 12.0), R); s.ell(m('coat'), tl(-12, 23, -1), (12.0, 12.6, 13.4), R @ rz(20)); hb = s.g; s.group(1.0); s.ell(m('vest'), tl(3.6, 9.4, 0), (6.4, 10.4, 7.4), R); vg = s.g; s.group(.7); s.ell(m('linen'), tl(6.4, 18.4, 0), (4.0, 6.0, 4.4), R); s.group(.5); [s.chain(m('coat'), [tl(2, 25, z * 7), tl(8.6, 18, z * 6.0), tl(9.6, 8, z * 5.6), tl(6.4, 1, z * 7)], [2.0, 2.4, 1.9, 1.2]) for z in (-1, 1)]; s.group(.2); [s.ell(m('gold'), tl(10.0, y, 0), (1.0, 1.0, 1.0)) for y in (12, 8, 4)]
    def patch(z): U = z.R * 1.14; f = lambda x, y, zz: z.fr(tl(x, y, zz)); seam(z, [f(-14, 34, -8), f(-8, 28, -13.6), f(-10, 19, -14)], [hb], (120, 124, 150), .7 * U, 1.8 * U, 5)
    s.hd.append(patch)
    c = tl(16, 27.5, 0) + V(0, 2.4, 0); HR, hl = skull(p, c, 24); mo = p['mo']; s.group(1.2); s.cone(M, tl(2, 22, 0), hl(-4, -3, 0), 5.0, 4.6); s.group(.5); q0 = hl(4, -12.4, 0); [s.cone(m('wine'), q0, q0 + HR @ V(.6, w * .3, w * 5.4), 1.2, 3.2) for w in (-1, 1)]; s.ell(m('wine'), q0 + V(.8, 0, 0), (1.8,) * 3)
    s.group(2.4); s.ell(M, hl(-1, 2.6, 0), (10.6, 10.6, 10.0), HR); s.ell(M, hl(3.6, -6.4 - mo, 0), (8.4, 5.4, 9.4), HR); hg = s.g; s.group(.9); s.chain(M, [hl(9.0, 2.8, 0), hl(13.4, .4, 0), hl(14.6, -4.0, 0)], [2.0, 2.8, 3.1]); s.group(.6); s.ell(M, hl(9.0, 6.4, -4.6), (3.0, 2.0, 4.0), HR @ rx(10)); s.ell(M, hl(8.8, 4.2, 4.6), (2.8, 2.2, 3.8), HR @ rx(16))
    for z in (-1, 1): s.group(.7); s.ell(M, hl(-2, 1, z * 11.4), (3.2, 5.4, 2.2), HR @ rx(-z * 18)); s.group(.4); [strand(s, m('hair'), hl(-4 - q, 2.4 - 2 * q, z * 9.8), HR @ V(-.4, .3 - .3 * q, z), 9, V(-.3, -.8, 0), 1.5, 4, .8, q) for q in range(3)]
    s.group(.3); [strand(s, m('hair'), hl(1 - q * 2, 12.6, 3 - q * 2.2), HR @ V(-.2, 1, -.5), 13, HR @ V(-.3, -.8, -1.0), .75, 6, 0, q) for q in range(3)]; [(s.group(.2), s.ell(m('wart'), hl(*q), (r,) * 3)) for q, r in (((15.6, -2.0, -2.4), 1.2), ((10.2, -4.4, -6.6), 1.4), ((5.4, 10.2, -5), 1.5), ((7.4, -8.6, 6.2), 1.2))]
    s.group(.3); [s.cone(m('linen'), hl(11.0 - abs(w) * .2, -7.2 - 1.4 * mo, w), hl(11.6 - abs(w) * .2, -2.6 - .6 * mo, w), 1.35, .5) for w in (-4.4, 3.4)]
    def face(z):
        U = z.R * 1.14; f = dome(9.8, 12, 10.0, 0, 2.6); q = lambda y, zz: z.fr(hl(*f(y, zz))); x, y = q(2.4, -4.8); z.oval(x, y, 3.3 * U, 3.3 * U, (56, 40, 40), [hg]); z.oval(x, y, 2.7 * U, 2.7 * U, (250, 244, 214), [hg]); z.oval(x + .8 * U, y, .95 * U, 1.1 * U, (150, 20, 20), [hg]); z.oval(x + .9 * U, y, .45 * U, .6 * U, (10, 6, 8), [hg]); x, y = q(1.2, 4.8); z.oval(x, y, 2.4 * U, 1.3 * U, (56, 40, 40), [hg]); z.oval(x, y, 1.2 * U, .75 * U, (250, 236, 180), [hg]); z.stroke([q(-1.6, -6.6), q(-2.0, -3.8)], .8 * U, (92, 86, 58), [hg])
        J = lambda y, zz: z.fr(hl(3.6 + 8.0 * math.sqrt(max(.05, 1 - (zz / 9.6) ** 2)), y, zz)); z.poly([J(-4.0, -8.0), J(-5.2, -3), J(-5.2, 3), J(-4.4, 7.4), J(-6.6 - 2 * mo, 4), J(-7.4 - 2.2 * mo, 0), J(-6.8 - 2 * mo, -4.6)], (40, 14, 18), [hg]); [z.poly([J(-4.9, w), J(-4.9, w + 1.5), J(-6.9, w + 1.2), J(-6.9, w + .3)], (214, 190, 110), [hg]) for w in (-2.6, .4)]
    s.hd.append(face)
    for z, h in ((1, p['hf']), (-1, p['hn'])):
        sh = tl(1, 22, z * 11); e, h = arm(s, m('coat'), sh, V(*h), 14, 14, (5.0, 4.4, 3.5), z, (-.7, -.8, .7) if z > 0 else (-1, -.5, .5)); u = norm(h - e); s.group(.5); s.cone(m('linen'), h - u * 2.4, h - u * .4, 3.9, 3.9)
        if not tray and z > 0: hand(s, m('linen'), h, u, V(.2, -.6, -z), .30, .72, .4, z, 1.0)
        elif z > 0:      # the tray on his spread fingers, and what is left on it
            hand(s, m('linen'), h, norm(V(.55, .75, 0)), V(-.6, .7, 0), .12, .72, .5, z, 1.0); t = h + V(4.6, 9.6, 0); s.group(.6); s.ell(m('silver'), t, (15, 1.1, 11.5)); tg = s.g; s.group(.3); s.chain(m('silver'), [t + V(14.6 * math.cos(q), .8, 11.2 * math.sin(q)) for q in np.linspace(0, T_, 21)], [1.0] * 21)
            for q in range(3): s.group(.3); s.ell(m('linen'), t + V(-5, 2.2 + 1.7 * q, 1), (6.6 - .3 * q, 1.1, 6.0 - .3 * q))
            o = t + V(6.4, 1.4, -2); s.group(.5); s.cone(m('gold'), o, o + V(0, 1, 0), 3.0, 1.6); s.cone(m('gold'), o + V(0, 1, 0), o + V(0, 5.4, 0), 1.0, 1.2); s.cone(m('gold'), o + V(0, 7.2, 0), o + V(0, 12, 0), 2.8, 3.9); s.group(.2); s.ell(m('wine'), o + V(0, 14.8, 0), (4.0, 1.2, 4.0))
        elif held is None: hand(s, m('linen'), h, u, V(.2, -.6, .6), .22 if anim in ('throw', 'lob') else .35, .74, .5, z, 1.0)
        elif held == 'plate':
            w_ = norm(u + V(.1, -.2, 0)); hand(s, m('linen'), h, w_, V(0, .3, -1), .55, .74, .1, z, 1.0); q = h + w_ * 13; Z = frame_from(w_, V(0, .3, -1)); s.group(.5); s.ell(m('linen'), q, (9.4, 1.3, 9.4), Z); s.group(.3); s.ell(m('silver'), q + Z @ V(0, .8, 0), (5.6, 1.1, 5.6), Z)
        else: hand(s, m('linen'), h, norm(V(.30, .95, 0)), V(.95, -.3, .2), .82, .74, .2, z, 1.0); g = h + V(2.6, 5.0, 0); knife(s, m, g + V(1.2, 0, -1), V(.42, .86, -.1), V(.7, -.6, 0), .95); fork(s, m, g + V(-1.6, .6, -1.4), V(-.45, .9, -.12), V(.5, .3, .6), .95)
    s.pel = hip; return s, m.l, (330, 270, 160, 200), 4

# ================================================================================================ 13 THE PICKPOCKET MONKEY
def loot_sack(s, m, hn, k):
    bg = hn + V(-14 * (.5 + .5 * k), -9.0 * k, -1); s.group(1.4); s.ell(m('sack'), bg + V(-1, -3.4, 0), (11.4 * k, 10.6 * k, 10.4 * k)); s.cone(m('sack'), bg + V(2, 3, 0), hn + V(-3.6, -1, 0), 7.4 * k, 2.4)
    s.group(.5); s.ell(m('rope'), hn + V(-3.8, -1.2, 0), (1.5, 3.3, 3.3), frame_from(V(1, .75, 0), UP)); s.group(.4); s.box(m('gold'), bg + V(6, -5, -9.4 * k), (2.8, 2.8, .7), rz(20) @ ry(10), .5); [(s.group(.2), s.ell(m('gold'), bg + V(x, y, -9.8 * k), (1.7, 1.7, .8))) for x, y in ((-1, -9), (-5, -1))]
def monkey(anim, i, n):
    """the organ grinder is gone. The monkey still collects"""
    s = Scene(1.12, 32, 8); m = Mats(K(skin=('#6a4434', '#9c6c50', '#cc9a76', '#ecc6a0', '#fff0d8'), fur=('#241610', '#402a1c', '#64442c', '#8e6642', '#bc9468'), top=('#4c0c14', '#801820', '#b82c2e', '#e05a4c', '#f8a890'), gold=('#5c3c10', '#94681c', '#c89a34', '#e8c864', '#fff0b4'), sack=('#3c3020', '#5e4c32', '#86704c', '#b0986e', '#d8c49c'), rope=('#5a4424', '#846a3c', '#b0955c', '#d6c08c', '#f4e6c0'), claw_=('#1c1412', '#30221e', '#4a362e', '#6c5246', '#947a68'), steel=('#3c424c', '#66707c', '#9aa6b2', '#ccd6dc', '#ffffff')))
    a = T_ * i / n; sn = math.sin(a); s.segs = []; F_ = m('fur'); M = m('skin'); p = K(lean=20 + sn, y=.7 * sn, tw=4, nod=0, tilt=-8 + 3 * sn, mo=1., hf=(23, 19 + 2 * sn, 11), hn=(-3, 33, -15), ff=(6, 2.6, 9, 0), fn=(-5, 2.6, -10, 0)); full = 1.; loot = 1
    if anim == 'walk': walk(p, i, n, 8, 4, 9.5, 2.6, 4, 1.6, 0, 6); p['lean'] += 6; p['hn'] = (-3, 33 + 1.4 * math.cos(2 * a), -15)
    if anim == 'flee': walk(p, i, n, 11, 7, 9.5, 2.6, 4, 3.0, 0, 9); p['lean'] += 16; p['nod'] = -14; p['hn'] = (-2, 33 + 2.6 * math.cos(2 * a), -15); full = 1.28; loot = 0
    if anim == 'swing': p = keys(p, [K(y=-3, lean=30, hf=(2, 16, 21), nod=-8), K(y=-4.5, lean=34, hf=(-7, 19, 23), nod=-12), K(y=-5, lean=35, hf=(-8, 20, 23), nod=-12), K(y=2.5, lean=36, x=5, hf=(37, 27, 7), nod=-14, ff=(15, 2.6, 9, 0)), K(y=1, lean=26, x=4, hf=(30, 26, 8), ff=(14, 2.6, 9, 0), nod=-6), K(lean=16, hf=(17, 27, 12), ff=(8, 2.6, 9, 0))], range(6), i); loot = i >= 3.5
    if anim == 'gloat': p.update(y=2.4 * abs(math.sin(a)), hf=(18, 43 + 3 * math.sin(2 * a), 17), nod=-10 + 4 * sn, tilt=9 * sn, lean=8); full = 1.28
    knocked(s, p, anim, i, n, 31, 17, 13, 2.6, pv=20, hang=-4, low=3); sack = anim != 'drained' and not (anim == 'death' and i >= 1.5)
    if anim == 'hurt': p['hn'] = (-3 - 3 * hk(i), 33, -15)
    if anim in ('drained', 'death'): loot = 0
    hip, R, tl = body(p, 15)
    TL = [tl(-6, 0, 2), V(-17, 8, 5), V(-28, 9, 6), V(-36, 17, 5 + sn), V(-36, 28, 4 + 2 * sn), V(-29, 34, 3 + 2 * sn), V(-23, 30, 3 + 2 * sn), V(-25, 25, 3 + 2 * sn)]
    if anim == 'death': k = ss(i / 2.5); TL = [q * (1 - k) + w * k for q, w in zip(TL, [tl(-6, 0, -2), V(-9, 8, -11), V(-10, 0, -17), V(-10, -9, -19), V(-10, -17, -16), V(-10, -22, -9), V(-10, -19, -3), V(-10, -14, -5)])]
    s.group(1.0); s.chain(F_, TL, [2.6, 2.4, 2.2, 2.1, 2.0, 1.9, 1.7, 1.5])
    for z, f in ((1, p['ff']), (-1, p['fn'])):
        Fp = rz(f[3]); k, f = leg(s, F_, tl(0, 0, z * 5), V(*f[:3]), 9.4, 9.2, (5.6, 4.0, 2.7), (1, .3, .9 * z), z=z); s.group(.6); s.ell(M, f + Fp @ V(1.6, -1.0, 0), (4.6, 1.8, 2.8), Fp); [s.cone(M, f + Fp @ V(5, -1.0, w), f + Fp @ V(9.4, -1.6, w * 1.5 + z * .4), 1.2, 1.0) for w in (-1.8, 0, 1.8)]; s.cone(M, f + Fp @ V(2.6, -1, -z * 2), f + Fp @ V(5.4, -1.4, -z * 5.4), 1.3, 1.0)
    s.group(2.4); s.ell(F_, tl(0, 4, 0), (7.8, 7.8, 8.6), R); s.ell(F_, tl(0, 13, 0), (7.6, 8.2, 9.0), R); s.group(1.0); s.ell(M, tl(3.6, 6.6, 0), (5.8, 7.0, 6.2), R)
    s.group(1.0); s.ell(m('top'), tl(-1.4, 13.0, 0), (8.6, 8.8, 10.2), R); s.ell(m('top'), tl(9.4, 8.0, 0), (5.0, 12.8, 4.2), R, op=1); s.group(.4); [s.chain(m('gold'), [tl(3.4, 19.4, z * 4.4), tl(6.6, 13, z * 5.6), tl(5.6, 5.6, z * 6.4)], [1.1] * 3) for z in (-1, 1)]; [(s.group(.2), s.ell(m('gold'), tl(7.6, y, z * 6.8), (1.2,) * 3)) for z in (-1, 1) for y in (15, 11)]
    c = tl(7, 28, 0); HR, hl = skull(p, c, 24); mo = p['mo']; s.group(1); s.cone(F_, tl(1, 18, 0), hl(-2, -4, 0), 5, 5); s.group(2.0); s.ell(F_, hl(-1.4, 1.6, 0), (11.0, 10.8, 11.4), HR); [s.ell(F_, hl(1.4, -3, z * 8.6), (4.6, 6.4, 3.2), HR) for z in (-1, 1)]; s.group(1.0); s.ell(M, hl(4.4, 2.6, 0), (7.4, 6.8, 8.6), HR); fg = s.g; s.group(1.2); s.ell(M, hl(7.0, -5.0, 0), (8.2, 6.0, 8.8), HR); mg = s.g
    for z in (-1, 1): s.group(.8); s.ell(F_, hl(-2, 2.6, z * 13.2), (2.4, 5.4, 4.8), HR @ ry(z * 25)); s.group(.5); s.ell(M, hl(.0, 2.4, z * 13.8), (1.8, 3.8, 3.4), HR @ ry(z * 25)); s.group(.6)
    s.ell(F_, hl(8.4, 8.0, 0), (3.0, 1.8, 8.0), HR); s.group(.8); f0, f1 = hl(-2.4, 11.0, 3), hl(-4.4, 20.6, 5); s.cone(m('top'), f0, f1, 7.0, 5.2); u = norm(f1 - f0); s.group(.4); s.ell(m('gold'), f0 + u * 1.0, (1.4, 7.7, 7.7), frame_from(u, V(1, 0, 0))); tp = f1 + u * 5.2; s.group(.3); s.chain(m('gold'), [tp, tp + V(-5, .4, -3), tp + V(-8.6, -6 - sn, -5)], [.8, .8, 1.0]); s.ell(m('gold'), tp + V(-8.8, -8.4 - sn, -5), (1.7, 3.0, 1.7))
    def face(z):
        U = z.R * 1.12; q = lambda x, y, zz: z.fr(hl(x, y, zz)); D = (34, 12, 14)
        for zz, k_ in ((-4.2, 1), (4.0, .9)): x, y = q(11.0, 3.6, zz); z.oval(x, y, 3.2 * U * k_, 3.2 * U * k_, D, [fg]); z.oval(x, y, 2.6 * U * k_, 2.6 * U * k_, (255, 214, 50), [fg]); z.oval(x + .2 * U, y + .3 * U, 1.0 * U, 1.2 * U, (16, 6, 8), [fg]); g_ = np.sign(zz); z.stroke([q(11.6, 6.6, zz - 2.6 * g_), q(10, 8.2, zz + 2.4 * g_)], 1.3 * U, (62, 38, 26), [fg])
        for zz in (-1.2, 1.2): z.oval(*q(14.8, -1.6, zz), .8 * U, .6 * U, D, [mg])
        J = lambda y, zz: z.fr(hl(7.0 + 8.2 * math.sqrt(max(.04, 1 - (zz / 8.8) ** 2 - ((y + 5) / 9) ** 2)), y, zz)); z.poly([J(-1.6, -8.0), J(-4.0, -4), J(-4.6, 0), J(-4.0, 4), J(-1.6, 7.8), J(-6.6, 5.6), J(-8.8, 0), J(-6.8, -5.6)], D, [mg]); [z.poly([J(-4.3 + abs(w) * .22, w - 1), J(-4.3 + abs(w) * .22, w + .9), J(-6.2 + abs(w) * .16 - 1.0 * (abs(w) > 3 and abs(w) < 5), w)], (255, 248, 220), [mg]) for w in (-6.0, -4.0, -2, 0, 2, 4.0, 6.0)]; [z.poly([J(-8.2 + abs(w) * .22, w - .9), J(-8.2 + abs(w) * .22, w + .9), J(-6.2 + abs(w) * .1, w)], (240, 226, 190), [mg]) for w in (-3, -1, 1, 3)]
    s.hd.append(face)
    if sack: loot_sack(s, m, V(*p['hn']), full)
    for z, h in ((1, p['hf']), (-1, p['hn'])):
        sh = tl(0, 16, z * 8.6); e, h = arm(s, F_, sh, V(*h), 12, 12, (4.2, 3.4, 2.6), z, (-.6, -.7, .8)); s.group(.6); s.ell(m('top'), sh, (4.9, 4.9, 4.4)); s.chain(m('gold'), ringpts(sh + norm(e - sh) * 4, e - sh, 4.0, 8), [.9] * 9)
        if z > 0: d = norm(h - e + V(3, 2, 0)); hand(s, M, h, d, V(.1, 1, 0), .30, .66, .4, z, 1.25, m('claw_')); [(s.group(.2), s.ell(m('gold'), h + d * 5.4 + V(x, 2.6 + y, w), (1.9, .8, 1.9), rz(12))) for x, y, w in ((0, 0, 0), (1.4, 1.4, .8)) if loot]; s.segs = [(h, h + d * 13)] if anim == 'swing' else []
        elif sack: hand(s, M, h, V(-.6, .5, 0), V(-.4, -.8, .3), .85, .64, .2, z, 1.0)
        else: hand(s, M, h, norm(h - e), V(.3, -.6, .5), .35, .64, .4, z, 1.0)
    s.pel = hip; return s, m.l, (290, 210, 160, 170), 4

NEW = dict(bloat=bloat, scarabs=scarabs, stump=stump, priestess=priestess, tesla=tesla, beast=beast, lantern=lantern, brute=brute, magma=magma, choir=choir, leech=leech, butler=butler, monkey=monkey)
BODY = dict(bloat=[58, 82], scarabs=[70, 44], stump=[50, 80], priestess=[44, 106], tesla=[48, 104], beast=[58, 112], lantern=[40, 98], brute=[74, 112], magma=[80, 48], choir=[42, 92], leech=[48, 74], butler=[50, 88], monkey=[36, 62])
ANCHOR = {k: f('stand', 0, 6)[2][2:] for k, f in NEW.items()}
