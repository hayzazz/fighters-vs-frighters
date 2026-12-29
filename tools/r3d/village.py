"""v65: the Vile Village, modelled again: the crawling child, the woman behind her hair, the spider woman."""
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
def floor(s, hl):
    """hair of somebody who lies on the ground spreads out on it instead of going through"""
    def f(x, y, z):
        w = s.GR @ (hl(x, y, z) * s.S) + s.GT; o = 1.6 * s.S - w[1]
        if o > 0: w = w + V(-.75 * o, o + .12 * abs(z), .10 * o * (1 if z >= 0 else -1))
        return (s.GR.T @ (w - s.GT)) / s.S
    return f
def limp(): t = tip(); return max(0, min(1, (t[0] - 40) / 40)) if t else 0
PALE = ('#4c5a78', '#8494ae', '#b8c6d4', '#dfe8ec', '#ffffff'); INK = ('#040407', '#0b0b12', '#171823', '#292c3c', '#444a60'); LIN = ('#585e78', '#8d94a8', '#bec4ce', '#e2e5e8', '#ffffff'); LIN2 = ('#3e4258', '#646a80', '#8f95a8', '#b6bbc6', '#d8dce2')
# ================================================================ the crawling child
CBASE = K(pit=0., b=0., rl=0., tw=0., nod=2., turn=0., tilt=0., mo=.25, hf=(17., 0., 10.5), hn=(13., 0., -11.), gf=.12, gn=.12, ff=(-17., 0., 10.), fn=(-21., 0., -10.), x=0.)
CSW = [(0, K()), (1.5, K(pit=10, b=1, x=-3, hf=(9, 9, 15), nod=6, mo=.5, tw=-6)), (3.5, K(pit=25, b=5, x=-6, hf=(-3, 36, 17), gf=.3, nod=0, mo=.9, tw=-16, turn=6)), (5, K(pit=28, b=6, x=-7, hf=(-8, 39, 17), gf=.35, nod=-3, mo=1., tw=-20)), (6, K(pit=2, b=1, x=6, hf=(41, 16, 1), gf=.05, nod=-6, mo=1., tw=16, turn=-8)), (6.8, K(pit=-7, b=-1.5, x=9, hf=(35, 3, -6), nod=-8, mo=.9, tw=22)), (8, K(pit=-4, b=-1, x=6, hf=(29, 1, -1), nod=-2, mo=.5, tw=12)), (10, K(pit=0, b=0, x=0, hf=(18, 0, 9.5), nod=2, mo=.3, tw=0, turn=0))]
def cpose(anim, i, n):
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); p = dict(CBASE)
    if anim == 'walk':
        g = lambda o, L=9.5, up=6.5: gait(i / n + o, L, up, 0, 0, .52); A, B, C, D = g(0), g(.5), g(.56), g(.06); p.update(hf=(17 + A[0], A[1], 11.), hn=(14 + B[0], B[1], -11.5), ff=(-16 + C[0], C[1] * .8, 10.5), fn=(-19 + D[0], D[1] * .8, -10.5), b=1.3 * math.sin(2 * a - .4) - .5, pit=-2 + 3.5 * math.sin(2 * a + .6), rl=7 * math.sin(a - .3), tw=8 * cs, nod=4 * math.sin(2 * a - 1), turn=-7 * cs, tilt=9 * math.sin(a - .9), mo=.35)
    elif anim == 'stand': tw_ = max(0, math.sin(2 * a + 1)) ** 6; p.update(b=.7 * sn, pit=1.2 * sn, nod=2 + 2 * math.sin(a - .8), tilt=5 * math.sin(a) + 9 * tw_, turn=4 * math.sin(a + 2), mo=.25 + .15 * sn, hf=(17., .8 * max(0, math.sin(a)), 10.5))
    elif anim == 'swing': p = curve(p, CSW, i)
    elif anim == 'hurt': h = hk(i); p.update(pit=20 * h, b=2 * h, x=-6 * h, mo=.25 + .75 * h, hf=(17 + 2 * h, 20 * h, 10.5 + 4 * h), hn=(13., 7 * h, -11. - 2 * h), nod=2 - 12 * h, tilt=14 * h, tw=-10 * h)
    elif anim == 'drained': p.update(pit=17 + 4 * sn, mo=1., hf=(20., 14 + 2 * sn, 10.), hn=(18., 10 - 2 * sn, -12.), nod=-8, tilt=8 * sn)
    elif anim == 'death': p.update(mo=.8, hf=(15., -4., 13.), hn=(12., -5., -14.), ff=(-13., -7., 12.), fn=(-17., -6., -12.), gf=.5, gn=.5, nod=-6, tilt=10.)
    return p
def crawler(anim, i, n):
    """a small pale thing in a grey nightshirt, on hands and feet, its elbows the wrong way up, wet hair hanging to the ground"""
    s = _S(1.26, 32, 9); m = Mats(dict(skin=PALE, hair_=INK, cloth=('#26283a', '#454a60', '#6a7088', '#9298ac', '#bcc2ce'), claw_=('#1c1a22', '#2e2a34', '#484250', '#6a6472', '#908a98'))); p = cpose(anim, i, n); s.segs = []; q0 = cpose(anim, i - 1, n) if anim in ('walk', 'stand') else cpose(anim, max(0, i - 1), n); lp = limp(); a = T_ * i / n; M = m('skin'); wind = V(-(p['x'] - q0['x']) * .10 - (.30 if anim == 'walk' else 0), 0, 0)
    import creatures; td = creatures.TIP_[0] if creatures.TIP_ and anim == 'death' else 0; fl = min(1., max(0., (td - 70) / 85.)); fl = fl * fl * (3 - 2 * fl)      # fl: how far it has come to lie on its back
    hp = V(p['x'] * .4 - 10, 17.5 + p['b'] * .5 + 8.0 * fl, 0); p = dict(p, nod=p['nod'] + 62 * fl, turn=p['turn'] - 10 * fl, tilt=p['tilt'] + 38 * fl, mo=p['mo'] * (1 - .6 * fl)); R = ry(p['tw'] * .4) @ rx(p['rl']) @ rz(p['pit']); Rh = rx(-p['rl'] * .6) @ rz(p['pit'] * .5); P = lambda x, y, z: hp + V(10, 0, 0) * 0 + R @ V(x + 10, y, z); Q = lambda x, y, z: hp + Rh @ V(x, y, z)
    toL = lambda x, y, z: s.GR.T @ V(x, y, z)
    def flat(h, o, dx, dz, y): w = (s.GR @ (o * s.S) + s.GT) / s.S; t = V(w[0] + dx, y, w[2] + dz); return h * (1 - fl) + (s.GR.T @ (t * s.S - s.GT)) / s.S * fl      # arms and legs come to rest on the floor instead of standing up in the air
    for z in (1, -1):      # arms and legs, all elbows and knees
        sh = P(9, 1.5, z * 6.2); h = V(*(p['hf'] if z > 0 else p['hn'])) + V(p['x'] * (.2 if z > 0 else .1), 0, 0) + V(0, 2.2, 0); h = flat(h, sh, -7, z * (18 if z < 0 else 15), 2.6); e, h = ik(sh, h, 12.8, 12.8, V(-.5, 1.1, z * .85) * (1 - fl) + toL(-.5, .25, z * .6) * fl); s.group(1.2); s.ell(M, sh, (3.6, 3.6, 3.4)); s.cone(M, sh, e, 3.0, 2.3); s.ell(M, e, (2.7, 2.7, 2.7)); f_ = norm(h - e); s.cone(M, e, e + (h - e) * .45, 2.4, 2.35); s.cone(M, e + (h - e) * .45, h, 2.35, 1.6); s.group(.8); s.cone(m('cloth'), sh, sh + (e - sh) * .34, 4.6, 4.9); rags(s, m('cloth'), ringpts(sh + (e - sh) * .32, e - sh, 4.6, 6), norm(e - sh) * 3.4, 1 + z, .7)
        down = h[1] < 4.5 and not lp; d = norm(V(.95, -.10, z * .22)) if down else norm(f_ * .7 + V(.5, -.1, 0)); pal = V(0, -1, 0) if down else norm(norm(np.cross(V(0, 0, 1), d) * -1) * (1 - fl) + toL(0, 1, 0) * fl); fist = p['gf'] if z > 0 else p['gn']; o = hand(s, M, h + d * .3, d, pal, fist, .60, .62, z, 1.35)
        for q in range(4): s.group(); ax = np.cross(d, pal) * z; b_ = h + d * 13.0 * .92 + ax * (q - 1.5) * 3.4 + pal * (.6 + 4 * fist) - d * abs(q - 1.3) * .8; s.cone(m('claw_'), b_ - d * 1.4, b_ + d * 2.0 + pal * .8, .85, .2)
        hj = Q(-1, 0, z * 5.2); ft = V(*(p['ff'] if z > 0 else p['fn'])) + V(0, 2.4, 0); ft = flat(ft, hj, 22 if z > 0 else 20, z * (6 if z > 0 else 9), 2.4); k_, ft = ik(hj, ft, 13.2, 13.0, V(.55, 1.0, z * .95) * (1 - fl) + toL(.2, .5, z) * fl); fd = norm(V(1, 0, 0) * (1 - fl) + toL(.35, .9, z * .35) * fl); fu = norm(V(0, 1, 0) * (1 - fl) + toL(-.9, .35, 0) * fl); fs = np.cross(fd, fu); s.group(1.2); s.cone(M, hj, k_, 3.9, 2.8); s.ell(M, k_, (3.1, 3.1, 3.1)); s.cone(M, k_, k_ + (ft - k_) * .4, 2.8, 2.7); s.cone(M, k_ + (ft - k_) * .4, ft, 2.7, 1.8); s.group(.7); s.ell(M, ft - fd * 1.2 - fu * .6, (2.2, 1.9, 2.0), np.stack([fd, fu, fs], 1)); s.ell(M, ft + fd * 2.6 - fu * .9, (4.0, 1.6, 2.5), np.stack([fd, fu, fs], 1)); [s.cone(M, ft + fd * 5.2 - fu * 1.0 + fs * w, ft + fd * 7.0 - fu * 1.2 + fs * w * 1.2, .95, .8) for w in (-1.9, -.7, .6, 1.7)]
    s.group(3.4); s.ell(m('cloth'), P(4, 2.2, 0), (10.4, 7.0, 8.4), R); s.ell(m('cloth'), P(-6, 2.6, 0), (8.6, 6.0, 7.0), R); s.ell(m('cloth'), Q(-1.4, 1.6, 0), (8.4, 7.2, 8.0), Rh); g0 = s.g; s.tex.append(((g0,), lambda P_, N: (lambda q: np.where(np.abs(q[:, 2] + .3 * np.sin(q[:, 0])) < .6, -3, np.where((np.mod(q[:, 0] * .27 + .5 * np.sin(q[:, 2] * .5) + 9, 1) < .16) & (q[:, 1] < 6), -1, np.where((np.sin(q[:, 0] * .8 + 2) * np.sin(q[:, 2] * .9 + q[:, 1] * .6) > .78), -1, 0))))((P_ - hp) @ R)))      # you can count its back
    hem = [Q(-3 + 9.4 * math.cos(t), -2.4, 8.6 * math.sin(t)) for t in np.linspace(0, T_, 15)]; s.group(.5); rags(s, m('cloth'), hem, V(0, -8.4, 0) if not lp else Rh @ V(-7, -2, 0), 2, .8, wind * 6)
    HR = ry(24 + p['turn']) @ rx(p['tilt']) @ rz(4 - p['nod'] + p['pit'] * .15); h = P(17.5 + 8.5 * fl, 9.0 - 14.0 * fl, 0) + V(0, 2.5, 0); hl = lambda x, y, z: h + HR @ V(x, y, z); mo = p['mo']; s.group(1.6); s.cone(M, P(8, 3.5, 0), hl(-3, -4, 0), 4.0, 3.6); s.group(2.6); s.ell(M, h, (10.8, 11.2, 10.6), HR); s.ell(M, hl(3.0, -6.2 - mo * 1.4, 0), (7.2, 5.8, 6.4), HR); hg = s.g; s.group(1); s.ell(M, hl(11.0, -2.2, 0), (1.6, 2.0, 1.7), HR); ng = s.g
    s.group(1.0); s.ell(m('hair_'), hl(-1.4, 2.2, 0), (11.9, 12.0, 11.7), HR); s.ell(m('hair_'), hl(16.6, -5.0, 0), (15.2, 12.0, 10.4), HR, op=1); G = HR.T @ (V(0, -1, 0) + wind * .5) if not lp else HR.T @ (s.GR.T @ V(0, -1, 0)); C_, Rr = V(-1.4, 1.8, 0), np.array((11.8, 12.2, 11.6))
    s.group(.3); [lock(s, m('hair_'), floor(s, hl) if lp else hl, hang(C_, Rr, G, az, (20 if abs(az) > 60 else 13) + 4 * ((q * 5) % 3) / 2, 14 + 9 * (q % 3), 96, 6, .9, a + q), 2.1) for q, az in enumerate(range(-180, 180, 12)) if abs(az) > 38]
    s.group(.3); [lock(s, m('hair_'), floor(s, hl) if lp else hl, hang(C_, Rr, G, az, 3.5 + 3.2 * ((q * 5) % 3), 20, 74, 5, .8, a + q), 1.6) for q, az in enumerate((-33, -21, -10, 3, 15, 27, 36))]      # wet ends in front of the eyes
    def face(z):
        H_ = [hg, ng]; g = lambda y, zz, x=0: z.fr(hl(11.0 + x - .052 * zz * zz - max(0, -y - 5) * .16, y, zz)); U = z.R * 1.26
        for zz, w in ((-4.7, 1), (4.3, .88)):
            x, y = g(.4, zz); z.oval(x, y, 4.0 * U * w, 3.9 * U, (104, 112, 146), H_, .85, soft=.8 * U); z.oval(x, y, 2.9 * U * w, 3.3 * U, (4, 3, 8), H_); z.oval(x - .7 * U, y - 1.1 * U, .65 * U, .65 * U, (190, 204, 226), H_); [z.stroke([(x + dx * U * w, y + 3.0 * U), (x + dx * 1.3 * U * w, y + (4.6 + abs(dx)) * U)], .55 * U, (84, 92, 128), H_) for dx in (-1.2, .5, 1.6)]
        x, y = g(-8.0 - 1.4 * mo, 0); z.oval(x, y, 3.6 * U, (1.0 + 3.0 * mo) * U, (7, 4, 11), H_)
        if mo > .3: z.oval(x, y + 1.0 * U, 2.0 * U, (.2 + 1.3 * mo) * U, (96, 18, 38), H_); [z.poly([(x + q * U - .5 * U, y - (.6 + 2.2 * mo) * U), (x + q * U + .5 * U, y - (.6 + 2.2 * mo) * U), (x + q * U, y - (.6 + 2.2 * mo) * U + 1.5 * U)], (226, 228, 214), H_) for q in (-1.8, -.6, .6, 1.8)]
        [z.stroke([g(yy, zz), g(yy + dy, zz + dz)], .5 * U, (116, 126, 160), H_, .8) for yy, zz, dy, dz in ((6.2, -7, -2.6, 2.4), (7.6, 3, -2.2, 1.6), (-5.2, 7, 2.2, 1.4), (-6, -8, 2.8, .8))]
    s.hd.append(face); hw = V(*p['hf']) + V(p['x'] * .2, 0, 0); s.segs = [(hw - norm(hw - P(9, 1, 6)) * 6, hw + norm(hw - P(9, 1, 6)) * 14)] if anim == 'swing' else []; s.pel = P(0, 0, 0); return s, m.l, (240, 190, 116, 150), 4
# ================================================================ the woman behind her hair
OBASE = K(x=0., y=0., lean=5., tw=3., rl=0., hf=(15., 38., 14.), hn=(12., 36., -16.), df=(.35, -.94, 0.), dn=(.3, -.95, 0.), gf=.35, gn=.35, nod=12., turn=0., tilt=0., w=0., mo=0., cl=0.)
RAGE = K(lean=11., hf=(28., 49., 19.), hn=(17., 43., -24.), df=(.8, .4, .15), dn=(.8, .2, -.2), gf=.18, gn=.18, nod=-4., w=1., mo=.85, cl=1.)
OSW = [(0, K(**RAGE)), (1.4, K(lean=5, tw=-14, hf=(17, 64, 22), df=(.2, .95, .2), nod=0, mo=.6, x=-2)), (3.4, K(lean=-5, tw=-32, hf=(-4, 79, 23), df=(-.45, .88, .1), nod=-3, mo=1., x=-5, y=1., tilt=-6)), (5, K(lean=-8, tw=-38, hf=(-10, 80, 23), df=(-.6, .78, .1), x=-6, tilt=-9)), (6, K(lean=26, tw=26, x=8, y=-2, hf=(43, 52, 7), df=(.95, .1, -.1), hn=(-5, 50, -22), dn=(-.2, .5, -.4), nod=-12, tilt=4)), (6.8, K(lean=33, tw=44, x=11, y=-3, hf=(38, 29, -5), df=(.66, -.74, -.1), hn=(-9, 51, -22), nod=-15, tilt=8)), (8, K(lean=29, tw=38, x=10, hf=(33, 28, -3), df=(.6, -.7, 0), nod=-13, mo=.9)), (10, K(lean=14, tw=8, x=2, y=0, hf=(28, 46, 15), df=(.8, .2, .1), hn=(12, 44, -23), dn=(.7, .2, -.2), nod=-5, tilt=0, mo=.8))]
OUN = [(0, K()), (1.2, K(lean=12, nod=24, y=-2, hf=(13, 34, 12), hn=(10, 32, -14), w=.02, tilt=6)), (2.6, K(lean=-2, nod=2, y=1, w=.45, mo=.5, cl=.4, hf=(20, 44, 19), hn=(10, 42, -21), df=(.5, .2, .3), dn=(.4, 0, -.3), tilt=-5)), (4.2, K(lean=-9, nod=-16, y=2.5, w=1.15, mo=1.15, cl=1., hf=(23, 55, 28), hn=(6, 52, -31), df=(.5, .85, .3), dn=(.35, .8, -.4), gf=.05, gn=.05, tilt=3)), (5.4, K(lean=-4, nod=-12, y=1, w=1.05, mo=1.05)), (7, K(**RAGE))]
def opose(anim, i, n):
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); p = dict(OBASE); base = anim.replace('_r', '')
    if anim in ('stand_r', 'walk_r', 'drained', 'death', 'hurt_r'): p.update(RAGE)
    if base == 'stand': p.update(y=.6 * sn, rl=1.5 * math.sin(a + 1), nod=p['nod'] + 2 * math.sin(a - .6), tilt=(3 if p['w'] < .5 else 7) * math.sin(a), hf=(p['hf'][0], p['hf'][1] + sn, p['hf'][2]), hn=(p['hn'][0], p['hn'][1] - sn, p['hn'][2]))
    if base == 'walk': r = p['w'] > .5; p.update(y=(1.6 if r else 1.0) * math.sin(2 * a), lean=p['lean'] + (4 if r else 6) + 2 * math.sin(2 * a), rl=(4 if r else 5) * sn, tw=(9 if r else 6) * cs, nod=p['nod'] + (3 if r else 7) * math.sin(a - .7), tilt=(5 if r else 8) * math.sin(a - 1), hf=(p['hf'][0] + 3 * cs, p['hf'][1] + 2 * sn, p['hf'][2]), hn=(p['hn'][0] - 3 * cs, p['hn'][1] - 2 * sn, p['hn'][2]))
    if anim == 'swing': p = curve(p, OSW, i)
    if anim == 'unveil': p = curve(p, OUN, i)
    if base == 'hurt': h = hk(i); p.update(lean=p['lean'] - 34 * h, x=-5 * h, tw=3 - 14 * h, nod=p['nod'] - 14 * h, mo=max(p['mo'], .9 * h), tilt=-10 * h, w=max(p['w'], .30 * h), hf=(p['hf'][0] + 2 * h, p['hf'][1] + 12 * h, p['hf'][2] + 7 * h), hn=(p['hn'][0] - 9 * h, p['hn'][1] + 9 * h, p['hn'][2] - 6 * h))
    if anim == 'drained': p.update(lean=-8 + 3 * sn, nod=-16, mo=1., tilt=8 * sn)
    if anim == 'death': p.update(lean=0., nod=-6., mo=1.); p['w'] = 1 - .85 * limp()
    return p
def onryo(anim, i, n):
    """white clothes, and hair where a face should be. Come too close and it all flies up"""
    s = _S(1.10, 32, 7); m = Mats(dict(skin=PALE, hair_=INK, robe=LIN, robe2=LIN2, sash=('#343a54', '#565e7c', '#8088a4', '#a8b0c6', '#d0d6e2'), claw_=('#141018', '#241e2a', '#3c3444', '#5c5264', '#80768a'))); a = T_ * i / n; p = opose(anim, i, n); loop = anim[:4] in ('stan', 'walk', 'drai'); q0 = opose(anim, i - 1.2 if loop else max(0, i - 1.2), n); s.segs = []; lp = limp(); w = p['w']; M = m('skin')
    def fr(p): H = V(p['x'], 33 + p['y'], 0); R = ry(p['tw']) @ rx(p['rl']) @ rz(-p['lean']); return H, R
    hip, R = fr(p); h0, R0 = fr(q0); tl = lambda x, y, z: hip + R @ V(x, y, z); vel = (h0 + R0 @ V(0, 18, 0)) - tl(0, 18, 0); drift = V(-5.5 if anim[:4] == 'walk' else -1.0, 0, 0) + vel * .8; Rl = ry(p['tw'] * .35)
    # the robe: many folds, wide and torn at the bottom
    nq, rows = 20, []
    for r, (rx_, rz_) in enumerate(((7.2, 8.2), (8.0, 9.4), (9.2, 11.0), (10.8, 13.0), (12.4, 15.0))):
        u = r / 4; b_ = V(hip[0] * (1 - .5 * u), hip[1] * (1 - u) + 1.5 * u, 0); L = []
        for q in range(nq + 1): t = T_ * q / nq; pl_ = 1 + (.10 * u) * math.cos(q * math.pi) + .06 * u * math.sin(q * 1.7 + a); L.append(b_ + Rl @ V(rx_ * math.cos(t) * pl_, 0, rz_ * math.sin(t) * pl_) + drift * u * u + V(0, (2.2 + 2.2 * math.sin(q * 2.7) + (1.0 * math.sin(a + q * 1.3) if not lp else 0)) * (r == 4), 1.6 * math.sin(a + u * 2) * u * u))
        rows.append(L)
    s.group(1.2); g0 = s.g; [s.quad(m('robe'), rows[r][q], rows[r][q + 1], rows[r + 1][q + 1], rows[r + 1][q], .9) for r in range(4) for q in range(nq)]; [s.tri(m('robe'), rows[4][q], rows[4][q + 1], (rows[4][q] + rows[4][q + 1]) / 2 + V(drift[0] * .25, -min(4.2, max(1.2, rows[4][q][1] - .4)) + (0 if q % 3 else -.6), 0), .7) for q in range(nq)]
    s.tex.append(((g0,), lambda P, N: (lambda an_: np.where(np.mod(an_ * nq / T_ / 2 + .06 * np.sin(P[:, 1] * .3) + 20, 1) < .16, -1, np.where((P[:, 1] < 9 + 4 * np.sin(an_ * 3) + 2 * np.sin(an_ * 7)), m('robe2'), np.where(np.mod(an_ * nq / T_ / 2 + 20.5, 1) < .12, -3, 0))))(np.arctan2(P[:, 2], P[:, 0] - hip[0] * .7 - drift[0] * .3))))
    s.group(3.0); s.ell(m('robe'), tl(.4, 14.5, 0), (7.8, 9.8, 9.4), R); s.ell(m('robe'), tl(0, 5, 0), (7.0, 7.4, 8.2), R); s.ell(m('robe'), tl(0, 20, 0), (5.6, 4.6, 9.6), R); bg = s.g; folds(s, bg, m, tl(0, 6, 0), tl(0, 20, 0), 9, 2.5, 1., (0, 1.), 1.4, .16)
    s.group(1.2); s.ell(m('sash'), tl(.2, 4.2, 0), (7.9, 3.8, 9.0), R); og = s.g; s.tex.append(((og,), lambda P, N: np.where(np.abs(np.mod(((P - hip) @ R)[:, 1] + 20, 2.6) - .4) < .35, -1, 0))); s.group(.6); [s.chain(m('sash'), [tl(-7.4, 5, z), tl(-10.4, 2, z * 2.4), tl(-11, -8, z * 2.0) + drift * .4, tl(-10, -15, z * 2.6) + drift * .9], [1.8, 1.9, 1.7, 1.0]) for z in (-1.4, 1.4)]
    s.group(.5); [s.chain(m('robe2'), [tl(-3.6, 24.4, z * 4.6), tl(2.4, 22.4, z * 5.4), tl(6.8, 17.4, z * 3.2), tl(8.2, 9.4, -z * 1.6)], [1.4, 1.5, 1.6, 1.3]) for z in (1, -1)]
    HR = ry(22 + p['tw'] * .2 + p['turn']) @ rx(p['tilt']) @ rz(-p['nod'] - p['lean'] * .3); c = tl(3.0, 34.5, 0); hl = lambda x, y, z: c + HR @ V(x, y, z); mo = p['mo'] * min(1, w * 1.2); s.group(1.4); s.cone(M, tl(0, 21, 0), hl(-1, -7, 0), 3.4, 3.2); s.group(2.8); s.ell(M, c, (10.4, 11.6, 10.2), HR); s.ell(M, hl(3.6, -8.0 - 3.4 * mo, 0), (6.4, 6.2, 6.2), HR); hg = s.g; s.group(.9); s.cone(M, hl(9.8, 1.6, 0), hl(11.6, -2.4, 0), 1.1, 1.5); ng = s.g
    s.group(1.2); s.ell(m('hair_'), hl(-1.8, 2.4, 0), (11.9, 12.2, 11.6), HR)
    if w > .05: s.ell(m('hair_'), hl(17.4, -7.2, 0), (17, 14.4 + 2.4 * min(1, w), 9.3), HR, op=1)
    G = HR.T @ (V(0, -1, 0) if not lp else s.GR.T @ V(0, -1, 0)); dr = HR.T @ drift; wv = lambda x: math.sin(a + x); W = min(1., max(0., w)); big = max(1., w)
    if W < .12: s.group(1); s.ell(m('hair_'), hl(2.0, -1, 0), (11.6, 13.4, 10.4), HR)      # nothing of her face shows
    C_, Rr = V(-1.4, 2.0, 0), np.array((11.6, 12.0, 11.4)); Gd = G + dr * .035
    for q, az in enumerate(range(-180, 180, 9)):      # every strand is there twice: as it hangs, and as it is when it lives. Three and three they wind round each other
        fr_ = abs(az) < 62; hg0 = hang(C_, Rr, Gd, az, (33 if fr_ else 38) + 3.4 * ((q * 5) % 3), 10 + 10 * (q % 3), 98, 8, 1.1, a + q * .8, .05 if fr_ else .03); pts = hg0
        if W > 0:
            c_ = q // 3; o = q % 3 - 1; az_ = (c_ * 27 - 167); th = (24, 58, 88, 40)[c_ % 4]; th = min(th, 34 + 12 * (c_ % 2)) if abs(az_) < 80 else th; aa, tt = math.radians(az_), math.radians(th); e = V(math.sin(tt) * math.cos(aa), math.cos(tt), math.sin(tt) * math.sin(aa)); d2 = norm(e + V(-.18, .30, 0)); s1 = norm(np.cross(d2, V(.2, .9, .4))); s2 = np.cross(d2, s1); L = (35 + 7 * math.sin(c_ * 4.1)) * big; live = [C_ + Rr * norm(e + s1 * .34 * o + s2 * .2 * (o == 0)) * (.6 + .4 * x) for x in (0, .6, 1)]; pb = live[-1]; N_ = len(hg0) - 3
            for j_ in range(1, N_ + 1): u = j_ / N_; amp = (3.0 + 8.5 * u) * u; live.append(C_ + Rr * e + d2 * L * u + s1 * (amp * math.sin(a + c_ * 2.3 - u * 4.6) + 3.4 * o * (1 - u) ** .8) + s2 * (amp * .7 * math.cos(a + c_ * 1.7 - u * 3.8) + 2.0 * (o == 0) * (1 - u)) + V(0, -6 * u * u * (e[1] < .4), 0))
            pts = [x * (1 - W) + y * W for x, y in zip(hg0, live)]
        s.group(.3) if q == 0 or (W > .3 and q % 3 == 0) else None; lock(s, m('hair_'), floor(s, hl) if lp else hl, pts, 2.0 - .35 * W)
    if w > .05:
        def face(z):
            Hg = [hg, ng]; U = z.R * 1.10; g = lambda y, zz, x=0: z.fr(hl(10.9 + x - .05 * zz * zz - max(0, -y - 7) * .12, y, zz)); D = (20, 5, 12)
            for zz, k_ in ((-4.7, 1), (4.3, .9)): x, y = g(1.6, zz); z.oval(x, y, 4.4 * U * k_, 4.3 * U, (64, 44, 76), Hg, .9, soft=.8 * U); z.oval(x, y, 3.1 * U * k_, 3.4 * U, (18, 3, 9), Hg); z.oval(x, y, 2.4 * U * k_, 2.6 * U, (208, 10, 24), Hg); z.oval(x, y, 1.5 * U * k_, 1.7 * U, (255, 74, 52), Hg); z.oval(x, y, .7 * U, 1.0 * U, (255, 232, 190), Hg); s_ = 1 if zz > 0 else -1; z.stroke([g(5.2, zz - 2.8 * s_), g(6.6, zz + 2.6 * s_)], 1.0 * U, (50, 40, 66), Hg)
            T, B = -4.6, -8.6 - 8.6 * mo; up = [(T + 1.9 * (abs(q) / 6.8) ** 2, q) for q in (-6.8, -3.6, 0, 3.6, 6.8)]; lo = [(B + 3.4 * (abs(q) / 5.8) ** 2, q) for q in (5.8, 3.1, 0, -3.1, -5.8)]; z.poly([g(*q) for q in up + lo], D, Hg); z.poly([g((q[0] + B) / 2 - .8, q[1] * .56) for q in up] + [g(q[0] + 1.8, q[1] * .66) for q in lo], (134, 16, 36), Hg)
            for k_ in range(7): q = -5.4 + k_ * 1.8; z.poly([g(T + 1.4, q - .9), g(T + 1.4, q + .9), g(T - 2.4 - 1.6 * mo - 1.2 * (k_ % 2), q)], (250, 244, 218), Hg); z.poly([g(B - .4 + abs(q) * .32, q * .8 - .8), g(B - .4 + abs(q) * .32, q * .8 + .8), g(B + 2.2 + 1.4 * mo + .8 * (k_ % 2), q * .8)], (238, 230, 200), Hg)
            [z.stroke([g(yy, zz), g(yy + dy, zz + dz)], .55 * U, (106, 104, 146), Hg, .85) for yy, zz, dy, dz in ((8.4, -5, -3, 1.6), (8.2, 3.4, -2.8, 1.2), (-2.0, -8.8, -4.4, .8), (-2.0, 8.4, -4.4, -.6), (-1.6, -7.4, -3, 1.0))]
        s.hd.append(face)
    cl = p['cl']
    for z, h, d, gr in ((1, p['hf'], p['df'], p['gf']), (-1, p['hn'], p['dn'], p['gn'])):
        sh = tl(0, 20.5, z * 8.6); h = V(*h) + V(p['x'] * .4, p['y'] * .6, 0); d = norm(V(*d))
        if lp: h = h * (1 - lp) + (sh + V(-6, 16, z * 9)) * lp; d = norm(d * (1 - lp) + V(-.4, .8, z * .3) * lp)
        el, h = ik(sh, h, 14, 14.6, R @ V(-.6, -.8, z * .5)); u = norm(h - el); wr = h - u * 4.2; g_ = norm(V(0, -1, 0) + drift * .05) if not lp else norm(s.GR.T @ V(0, -1, 0)); s.group(1.8); s.cone(m('robe'), sh, el, 4.8, 4.9); s.cone(m('robe'), el, wr, 4.9, 5.4); sg = s.g; folds(s, sg, m, sh, el, 5, 2.5, z, (.3, 1.05), 1.2, .24)
        # the wide sleeve hangs from the forearm
        A = [el + (wr - el) * t for t in (.05, .4, .75, 1.)]; Dp = (5, 9.5, 12.5, 14); lowr = [q + g_ * dp + u * (.8 * j) for j, (q, dp) in enumerate(zip(A, Dp))]; s.group(1.0); [s.quad(m('robe'), A[j], A[j + 1], lowr[j + 1], lowr[j], 1.5) for j in range(3)]; hg_ = s.g; s.tex.append(((hg_,), lambda P, N, A=A, u=u: np.where(np.mod((P - A[0]) @ u * .30 + 5, 1) < .18, -1, 0))); s.group(.4); [s.tri(m('robe2'), lowr[j], lowr[j + 1], (lowr[j] + lowr[j + 1]) / 2 + g_ * (3.4 + j), .7) for j in range(3)]
        s.group(); s.cone(M, wr - u * 3, h, 2.3, 1.8); pal = V(.3, -.9, 0) if abs(d[1]) < .8 else V(.9, -.2, 0); o = hand(s, M, h, d, pal, gr, .62 + .10 * cl, .30 + .30 * cl, z, 1.25 + .45 * cl)
        if cl > .1:
            pal_ = norm(pal - d * np.dot(pal, d)); ax = np.cross(d, pal_) * z
            for q in range(4): sp = (q - 1.5) * (.30 + .30 * cl); f = norm(d + ax * sp * (1 - .85 * gr)); b_ = h + (d * 6.6 + ax * (q - 1.5) * 2.0) + f * (7.0 + 3.0 * cl) + pal_ * (1.4 + 2.2 * gr); s.group(); s.cone(m('claw_'), b_ - f * 2, b_ + f * 6.4 * cl + pal_ * 2.2 * cl, 1.0, .2)
        if z > 0 and anim == 'swing': s.segs = [(h + d * 2, h + d * 21)]
    s.pel = hip; return s, m.l, (360, 290, 175, 220), 4
# ================================================================ the spider woman
CHIT = ('#0c0608', '#241310', '#44271a', '#6c4428', '#a07048'); CHIT2 = ('#060406', '#150c10', '#2a181a', '#482e2a', '#70504a')
SBASE = K(y=0., pit=0., lean=3., tw=4., rl=0., hf=(17., 34., 13.), hn=(14., 33., -15.), nod=2., turn=0., tilt=0., rear=0., x=0., f1=(0., 0., 0.), f2=(0., 0., 0.), ab=0., mo=0., cu=0.)
SSW = [(0, K()), (1.6, K(rear=.6, lean=-3, pit=7, f1=(8, 22, 0), f2=(3, 18, 0), hf=(14, 38, 22), hn=(8, 36, -24), mo=.3, x=-2)), (3.6, K(rear=1., lean=-11, pit=17, f1=(7, 48, 0), f2=(0, 41, 0), hf=(12, 42, 26), hn=(1, 38, -29), mo=.9, x=-5, y=1.)), (5, K(rear=1., lean=-14, pit=20, f1=(1, 53, 0), f2=(-6, 46, 0), hf=(12, 43, 27), hn=(0, 38, -30), mo=1., x=-6, tilt=-6)), (6, K(rear=1., lean=14, pit=-5, x=8, y=0., f1=(42, 14, -2), f2=(36, 8, 2), hf=(25, 37, 17), hn=(18, 34, -19), nod=-5, tilt=3)), (6.8, K(lean=20, pit=-9, x=10, y=-1.5, f1=(40, 0, -2), f2=(34, 0, 2), hf=(27, 34, 15), hn=(21, 31, -17), nod=-8)), (8.2, K(lean=16, pit=-6, x=8, mo=.7)), (10, K(rear=.4, lean=6, pit=-1, x=1, y=0., f1=(12, 0, 0), f2=(8, 0, 0), hf=(18, 34, 13), hn=(15, 33, -15), nod=1, mo=.1, tilt=0))]
SSH = [(0, K()), (2, K(lean=-2, ab=12, hf=(15, 37, 9), hn=(14, 36, -10), nod=8, cu=.35, pit=2)), (4, K(lean=-9, ab=24, pit=5, hf=(14, 36, 9), hn=(12, 34, -10), nod=5, cu=1.1, mo=.3)), (5, K(lean=-14, ab=30, pit=7, x=-4, hf=(9, 37, 10), hn=(7, 35, -11), nod=3, mo=.5, cu=1.35)), (5.9, K(cu=1.35)), (6, K(lean=17, ab=10, pit=-5, x=5, hf=(33, 43, 7), hn=(32, 42, -8), nod=-7, mo=1., cu=0.)), (7, K(lean=19, ab=4, pit=-6, x=5, hf=(34, 39, 9), hn=(32, 38, -10), nod=-6, mo=.8)), (10, K(lean=5, ab=1, pit=0, x=0, hf=(18, 35, 13), hn=(15, 34, -15), nod=2, mo=.1))]
def spose(anim, i, n):
    a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); p = dict(SBASE)
    if anim == 'stand': p.update(y=.9 * sn, ab=3 * math.sin(a - .7), lean=3 + 1.2 * math.sin(a - .4), hf=(17., 34 + 1.4 * math.sin(a - .8), 13.), hn=(14., 33 + 1.4 * math.sin(a - 1.6), -15.), nod=2 + 2 * math.sin(a - 1), tilt=4 * math.sin(a + .5), turn=3 * sn)
    if anim == 'walk': p.update(y=1.1 * math.sin(4 * a), pit=2 * math.sin(2 * a), rl=3 * sn, lean=8 + 2 * math.sin(2 * a), tw=7 * cs, nod=4 + 3 * math.sin(2 * a - 1), tilt=4 * sn, ab=4 * math.sin(2 * a - .8), hf=(18 + 3 * cs, 35 + 1.6 * sn, 13.), hn=(15 - 3 * cs, 34 - 1.6 * sn, -15.))
    if anim == 'swing': p = curve(p, SSW, i)
    if anim == 'shoot': p = curve(p, SSH, i)
    if anim == 'hurt': h = hk(i); p.update(lean=3 - 34 * h, pit=12 * h, x=-5 * h, nod=2 - 16 * h, mo=.95 * h, tilt=-8 * h, tw=4 - 12 * h, hf=(17 + 2 * h, 34 + 12 * h, 13 + 9 * h), hn=(14 - 11 * h, 33 + 10 * h, -15 - 9 * h), rear=.25 * h, f1=(4 * h, 14 * h, 0), f2=(2 * h, 10 * h, 0))
    if anim == 'drained': p.update(lean=-12 + 3 * sn, nod=-16, mo=1., pit=6 + 2 * sn, tilt=6 * sn)
    if anim == 'death': p.update(lean=-6, mo=1., nod=-8)
    return p
def spider(anim, i, n):
    """the upper half of a woman in white, and under it something with eight legs"""
    s = _S(1.26, 32, 9); m = Mats(dict(skin=PALE, hair_=INK, robe=LIN, robe2=LIN2, chit=CHIT, chit2=CHIT2, mark=('#560a14', '#92141e', '#d42c2c', '#ff6048', '#ffb090'), obi=('#3c0812', '#6e1220', '#a8242e', '#d64848', '#f08a7c'), claw_=('#141018', '#241e2a', '#3c3444', '#5c5264', '#80768a'), web='#e8ecf0')); a = T_ * i / n; s.segs = []; lp = limp(); p = spose(anim, i, n); loop = anim in ('stand', 'walk', 'drained'); q0 = spose(anim, i - 1 if loop else max(0, i - 1), n); M = m('skin'); wind = V((q0['x'] - p['x']) * .5 + (q0['lean'] - p['lean']) * -.12 - (3.0 if anim == 'walk' else 0), 0, 0)
    Rb = rx(p['rl']) @ rz(p['pit']); c = V(p['x'], 24 + p['y'], 0); P = lambda x, y, z: c + Rb @ V(x, y, z)
    Ra = rz(p['pit'] * .5 - p['ab'] * .6 + 12); ac = P(-26, 7 + p['ab'] * .25, 0); s.group(2); s.cone(m('chit'), P(-8, 0, 0), ac + Ra @ V(14, -3, 0), 4.6, 4.4); s.group(3.4); s.ell(m('chit2'), ac + Ra @ V(3, 0, 0), (15, 13.4, 14.2), Ra); s.ell(m('chit2'), ac + Ra @ V(-7, .6, 0), (15.4, 14.6, 15.8), Ra); s.ell(m('chit2'), ac + Ra @ V(-17, -2.6, 0), (8.6, 8.4, 8.6), Ra); ag = s.g; s.group(.6); [s.cone(m('chit'), ac + Ra @ V(-24, -4 - z, z * 2), ac + Ra @ V(-29, -6 - z * 1.5, z * 2.4), 2.0, .8) for z in (-1, 1)]
    def marks(Q, N):
        d = (Q - ac) @ Ra; X, Y, Z_ = d[:, 0] + 3, d[:, 1], d[:, 2] + 3.4; hour = (np.abs(Z_) < 1.4 + .75 * np.abs(X)) & (np.abs(X) < 8.4) & (Y > 0); eye = (np.hypot(X, Z_) < 2.0) & (Y > 0); ring = (np.abs(np.hypot((X) / 1.25, Z_) - 9.6) < .75) & (Y > 0); hair = np.sin(X * 1.9 + Z_ * 1.1) * np.sin(Z_ * 2.1 - Y * 1.3) > .66; return np.where(eye, -2, np.where(hour, m('mark'), np.where(ring, m('chit'), np.where(hair, -1, 0))))
    s.tex.append(((ag,), marks)); [(s.group(), s.cone(m('chit'), ac + Ra @ (V(-7, 0, 0) + v * V(14.6, 13.8, 15)), ac + Ra @ (V(-9, 0, 0) + v * V(18.8, 18.2, 19)), .75, .2)) for k in range(16) for v in (norm(V(math.cos(k * 2.4) * .9, .55 + .5 * math.sin(k * 1.3), math.sin(k * 2.4) * .95)),) if v[1] > -.1]
    s.group(2.4); s.ell(m('chit'), P(-1, 0, 0), (13.4, 7.8, 10.8), Rb); s.ell(m('chit'), P(8, 1.4, 0), (7, 7.0, 8.6), Rb); tg = s.g; s.tex.append(((tg,), lambda Q, N: (lambda d: np.where(np.abs(np.mod(np.arctan2(d[:, 2], d[:, 0] + 1) * 8 / T_ + .5, 1) - .5) < .08, -1, 0))((Q - c) @ Rb)))
    for z in (1, -1):      # eight legs, knees above her hips, bristles on every one
        for k in range(4):
            o = P(8 - k * 5.6, -.6, z * 8.4); gx = (28, 12, -14, -33)[k]; gz = z * (18 + (3, 10, 10, 3)[k])
            if anim == 'walk': A = gait(i / n + (.5 if (k + (z > 0)) % 2 else 0) + k * .05, 7.5, 9, 0, 0, .56); f = V(p['x'] * .3 + gx + A[0], A[1], gz)
            else: f = V(p['x'] * (.3 if k else .8) + gx, (1.6 * max(0, math.sin(a - 2)) ** 4 if anim == 'stand' and k == 1 and z < 0 else 0), gz)
            if k == 0 and p['rear'] > 0: q = V(*(p['f1'] if z > 0 else p['f2'])); f = f * (1 - p['rear']) + (V(p['x'] + 8, 0, z * 9) + q) * p['rear']
            if lp: f = f * (1 - lp) + (o + V((k - 1.5) * -7, -16 + k, z * 7)) * lp      # they curl up
            kn, f = ik(o, f, 21.5, 28, V(.25 * (1 - k * .5), 1, z * .55)); far = z > 0; c1, c2 = m('chit2' if far else 'chit'), m('chit2'); s.group(1.0); s.ell(c1, o, (3.6, 3.4, 3.6)); mid = o + (kn - o) * .5 + V(0, .8, 0); s.cone(c1, o, mid, 3.0, 3.5); s.cone(c1, mid, kn, 3.5, 2.7); s.group(.6); s.ell(m('chit'), kn, (3.3, 3.3, 3.3)); u = norm(f - kn); bend = norm(np.cross(np.cross(u, V(0, 1, 0)), u) + 1e-6); md = kn + (f - kn) * .50 + bend * 1.6; s.group(.7); s.cone(c1, kn, md, 2.6, 2.2); s.group(.5); s.ell(m('chit'), md, (2.3, 2.3, 2.3)); s.cone(c2, md, f, 1.8, .45)
            for q in range(5): t = .18 + q * .17; b_ = kn + (md - kn) * min(1, t * 2) if t < .5 else md + (f - md) * (t - .5) * 2; e = norm(bend * (1 if q % 2 else -.6) + V(0, 0, z * .8) - u * .1); s.group(); s.cone(c1, b_, b_ + e * 4.0 + u * 1.4, .6, .2)
            for q in range(3): b_ = o + (kn - o) * (.4 + q * .22); s.group(); s.cone(c1, b_, b_ + norm(V((q - 1) * .5, 1, z * .5)) * 5.4, .65, .2)
            if k == 0 and anim == 'swing': s.segs.append((md, f))
    R = ry(p['tw']) @ rz(-p['lean']); hip = P(9, 5, 0); tl = lambda x, y, z: hip + R @ V(x, y, z); s.group(2.6); s.ell(m('robe'), tl(.4, 15, 0), (7.2, 9.0, 8.6), R); s.ell(m('robe'), tl(2.6, 15.5, -3.4), (5.4, 4.8, 4.8), R); s.ell(m('robe'), tl(2.6, 15.5, 3.4), (5.4, 4.8, 4.8), R); s.ell(m('robe'), tl(0, 5, 0), (6.4, 7, 7.2), R); bg = s.g; folds(s, bg, m, tl(0, 6, 0), tl(0, 20, 0), 8, 2.5, 1., (0, .7), 1.4, .16)
    s.group(1.0); s.ell(m('obi'), tl(.2, 5.6, 0), (7.4, 4.6, 8.2), R); og = s.g; s.tex.append(((og,), lambda Q, N: (lambda d: np.where(np.abs(d[:, 1] - 5.6) < .6, m('robe'), np.where(np.abs(np.abs(d[:, 1] - 5.6) - 3.4) < .4, -1, 0)))((Q - hip) @ R))); s.group(1.4); [s.ell(m('obi'), tl(-8.6, 8, z * 4.2), (2.8, 4.0, 4.6), R @ rx(z * 24)) for z in (-1, 1)]; s.ell(m('obi'), tl(-9, 7.6, 0), (3.0, 2.6, 2.2), R)      # her sash and its bow
    s.group(.9); nq = 14; top = [tl(6.6 * math.cos(t), 1.6, 7.6 * math.sin(t)) for t in np.linspace(0, T_, nq + 1)]; low = [tl(13.2 * math.cos(t), -8.4 + 1.2 * math.sin(q * 2.2), 13.8 * math.sin(t)) + wind * .5 for q, t in enumerate(np.linspace(0, T_, nq + 1))]; [s.quad(m('robe'), top[q], top[q + 1], low[q + 1], low[q], .8) for q in range(nq)]; kg = s.g; s.tex.append(((kg,), lambda Q, N: (lambda d: np.where(np.mod(np.arctan2(d[:, 2], d[:, 0]) * nq / T_ / 2 * 1.5 + 9, 1) < .18, -1, 0))((Q - hip) @ R))); s.group(.4); rags(s, m('robe2'), low, V(0, -5.4, 0), 1, .7, wind)
    s.group(.5); [s.chain(m('robe2'), [tl(-3.4, 23.6, z * 4.4), tl(2.2, 21.8, z * 5.0), tl(6.6, 17, z * 2.9), tl(7.4, 10, -z * 1.4)], [1.3, 1.4, 1.5, 1.2]) for z in (1, -1)]
    HR = ry(22 + p['tw'] * .2 + p['turn']) @ rx(p['tilt']) @ rz(-p['nod'] - p['lean'] * .3); h0 = tl(2.0, 34, 0); hl = lambda x, y, z: h0 + HR @ V(x, y, z); mo = p['mo']; s.group(1.4); s.cone(M, tl(0, 21, 0), hl(-1, -7, 0), 3.2, 3.0); s.group(3); s.ell(M, h0, (10.0, 10.9, 9.8), HR); s.ell(M, hl(3.6, -6.4 - mo * 1.6, 0), (6.2, 5.8, 5.8), HR); hg = s.g; s.group(.9); s.cone(M, hl(9.6, .8, 0), hl(11.2, -2.6, 0), .9, 1.3); ng = s.g
    s.group(1.4); s.ell(m('hair_'), hl(-1.6, 2.0, 0), (11.6, 12.0, 11.3), HR); s.ell(m('hair_'), hl(16.4, -5.4, 0), (15.4, 13.4, 9.6), HR, op=1); G = HR.T @ (V(0, -1, 0) + wind * .05 if not lp else s.GR.T @ V(0, -1, 0)); C_, Rr = V(-1.4, 1.8, 0), np.array((11.4, 12.0, 11.2))
    s.group(.3); [lock(s, m('hair_'), floor(s, hl) if lp else hl, hang(C_, Rr, G + V(-.10, 0, 0) * (abs(az) > 100), az, (30 if abs(az) < 100 else 42) + 4 * ((q * 5) % 3), 12 + 8 * (q % 3), 98, 8, 1.2, a + q * .8, .10 if abs(az) < 100 else -.02), 2.1) for q, az in enumerate(range(-180, 180, 10)) if abs(az) > 56]
    s.group(.4); [lock(s, m('hair_'), floor(s, hl) if lp else hl, [C_ + Rr * norm(V(.62, .80, z * .06)), C_ + Rr * norm(V(.74, .52, z * .42)), C_ + Rr * norm(V(.62, .10, z * .84)), C_ + Rr * norm(V(.45, -.2, z * .98)) + G * 3, C_ + Rr * norm(V(.4, -.2, z * .98)) + G * 16, C_ + Rr * norm(V(.3, -.2, z * .9)) + G * (27 + 3 * q)], 1.9) for z in (-1, 1) for q in range(2)]      # parted in the middle
    def face(z):
        H = [hg, ng]; U = z.R * 1.26; g = lambda y, zz, x=0: z.fr(hl(10.4 + x - .052 * zz * zz - max(0, -y - 6) * .14, y, zz))
        for zz, k_ in ((-4.4, 1), (4.1, .88)):
            x, y = g(-.2, zz); s_ = 1 if zz < 0 else -1; z.oval(x, y, 3.6 * U * k_, 2.4 * U, (150, 96, 122), H, .55, soft=.8 * U); z.poly([(x - 3.1 * U * k_, y + (.2 - 1.2 * (s_ < 0)) * U), (x, y - 1.7 * U), (x + 3.1 * U * k_, y + (.2 - 1.2 * (s_ > 0)) * U), (x, y + 1.5 * U)], (18, 6, 14), H); z.oval(x, y, 1.45 * U, 1.35 * U, (228, 24, 36), H); z.oval(x, y - .1 * U, .55 * U, .8 * U, (255, 226, 190), H); z.stroke([g(4.4, zz - 2.6), g(5.0, zz), g(4.6, zz + 2.2)], .8 * U, (52, 52, 78), H)
        x, y = g(-7.4 - .8 * mo, 0); z.oval(x, y, 2.1 * U, (.95 + 2.3 * mo) * U, (168, 16, 34), H); z.stroke([(x - 1.9 * U, y), (x + 1.9 * U, y)], .5 * U, (84, 8, 22), H, 1 - min(1, mo * 2))
        if mo > .3: z.oval(x, y + .2 * U, 1.5 * U, 1.8 * U * mo, (22, 5, 11), H); [z.poly([(x + q * 1.0 * U - .5 * U, y - 1.9 * U * mo), (x + q * 1.0 * U + .5 * U, y - 1.9 * U * mo), (x + q * .95 * U, y + .9 * U)], (252, 246, 224), H) for q in (-1, 1)]
    s.hd.append(face)
    for z, h in ((1, p['hf']), (-1, p['hn'])):
        sh = tl(0, 19.8, z * 8.2); h = hip + V(*h) - V(0, 14, 0) + V(p['x'] * .2, 0, 0)
        if lp: h = h * (1 - lp) + (sh + V(-6, 15, z * 8)) * lp
        el, h = ik(sh, h, 12.8, 13.2, R @ V(-.6, -.8, z * .5)); u = norm(h - el); wr = h - u * 3.6; g_ = norm(V(0, -1, 0) + wind * .06) if not lp else norm(s.GR.T @ V(0, -1, 0)); s.group(1.6); s.cone(m('robe'), sh, el, 4.2, 4.3); s.cone(m('robe'), el, wr, 4.3, 4.8); sg = s.g; folds(s, sg, m, sh, el, 4.4, 2.5, z, (.3, 1.05), 1.2, .24); A = [el + (wr - el) * t for t in (.05, .4, .75, 1.)]; lowr = [q + g_ * dp + u * (.7 * j) for j, (q, dp) in enumerate(zip(A, (4, 8, 10.6, 12)))]; s.group(.9); [s.quad(m('robe'), A[j], A[j + 1], lowr[j + 1], lowr[j], 1.3) for j in range(3)]; hg_ = s.g; s.tex.append(((hg_,), lambda P_, N, A=A, u=u: np.where(np.mod((P_ - A[0]) @ u * .32 + 5, 1) < .18, -1, 0))); s.group(.4); s.chain(m('obi'), lowr, [.8] * 4)
        s.group(); s.cone(M, wr - u * 3, h, 2.0, 1.6); hand(s, M, h, norm(u + V(0, .1, 0)), V(.3, -.9, 0), .2 + .3 * (p['cu'] > .2), .56, .34, z, 1.25, m('claw_'))
    if p['cu'] > .2 and not lp: o = hip + V(20 + p['x'], 19, 0); s.group(); s.ell(m('web'), o, (3.4 * p['cu'] + 1.2,) * 3); wg = s.g; s.tex.append(((wg,), lambda Q, N: np.where(np.abs(np.sin((Q - o) @ V(1.1, .5, .3)) * np.sin((Q - o) @ V(-.4, 1.2, .5))) < .12, -1, 0)))
    s.pel = c; return s, m.l, (400, 270, 215, 205), 4
