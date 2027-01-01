"""Hands for the big characters: a palm with a ball of the thumb, four fingers of different length with three joints each, a jointed thumb, nails or claws.
Every finger is a part of its own, so a line runs between them. A pose says how far a hand is closed: gf / gn (far / near hand) = 0 flat open ... 1 a fist, sf / sn = how far the fingers are spread."""
import math
from core import *
LEN = (.92, 1.04, .98, .78); SEG = (3.5, 2.5, 1.9); LF = V(0, 0, 1)
def hand(b, w, d, out, grip=None, sc=1.0, curl=None):
    s, m, st, p = b.s, b.m, b.st, b.p; q = st.get('hand', 1.0) * sc; mt = getattr(b, 'hm', None) or st.get('handmat', 'skin'); sk = m(mt); far = float(np.dot(out, LF)) > 0; claws = bool(st.get('claws')); d = norm(d)
    cu = p.get('gf' if far else 'gn', st.get('curl', .35 if curl is None else curl)) if grip is None else 1.0; sp = p.get('sf' if far else 'sn', .25 + .5 * max(0, .5 - cu)) if grip is None else 0
    R = frame_from(d, out); bk = R[:, 1]; pal = -bk; ax = R[:, 2] * (-1 if far else 1)      # ax = across the knuckles, towards the thumb
    if grip is not None: ax = norm(grip) * (1 if np.dot(norm(grip), UPV) > 0 else -1); fw = norm(np.cross(ax, np.cross(d, ax))); pal = norm(np.cross(ax, fw)); pal = pal if np.dot(pal, R[:, 1]) < 0 else -pal; bk = -pal; d = fw
    c = w + d * 3.2 * q; P = lambda x, y, z: w + (d * x + bk * y + ax * z) * q; F = np.stack([d, bk, np.cross(d, bk)], 1)
    s.group(1.2 * q); s.cone(sk, P(-1.6, 0, 0), P(1.2, .1, 0), 2.55 * q, 2.5 * q); s.ell(sk, P(3.0, .25, -.1), (3.7 * q, 1.95 * q, 3.75 * q), F)      # wrist and back of the hand
    s.ell(sk, P(2.0, -1.0, 1.9), (2.8 * q, 1.5 * q, 1.7 * q), F); s.ell(sk, P(1.9, -.9, -2.3), (2.5 * q, 1.2 * q, 1.35 * q), F)      # ball of the thumb, edge of the hand
    kn = []; g0_ = s.g
    for i in range(4):      # the knuckles stand on a shallow arc, the middle one furthest forward
        z = (1.5 - i) * 1.92; k = P((5.5, 6.0, 5.8, 5.0)[i] - .45 * cu, .55 + .25 * cu - .12 * abs(i - 1.3), z); kn.append(k); s.ell(sk, k, (1.45 * q, 1.4 * q, 1.2 * q), F)
        if not claws and cu < 1.1: s.cone(sk, P(1.6, 1.1, z * .5), k + bk * .35 * q, .42 * q, .62 * q)      # tendons
    s_, c_ = lambda a: math.sin(math.radians(a)), lambda a: math.cos(math.radians(a)); an = [(8 + 78 * cu), (14 + 92 * cu), (8 + 62 * cu)]
    if claws: an = [a + e for a, e in zip(an, (-14 * (1 - cu), 22 * (1 - cu), 12 * (1 - cu)))]      # hooked fingers
    for i in range(4):
        s.group(.35 * q); a = kn[i]; side = math.radians((1.5 - i) * (4 + 16 * sp) * (1 - .9 * min(1, cu))); L = LEN[i] * (st.get('fingers', 1.0)); t = 0; f0 = norm(d * math.cos(side) + ax * math.sin(side)); r = (1.42, 1.22, 1.06, .86)
        for j in range(3):
            t += an[j] * (1 + .06 * (i - 1.5) * (1 - cu)); v = f0 * c_(t) + pal * s_(t); e = a + v * SEG[j] * L * q; s.cone(sk, a, e, r[j] * q, r[j + 1] * q)
            if j < 2: s.ell(sk, e, (r[j + 1] * 1.1 * q,) * 3)
            a = e
        up_ = norm(np.cross(v, np.cross(bk + d * .4, v)) + 1e-6)
        if claws: s.group(); n_ = v * .86 + (pal * c_(t) - f0 * s_(t)) * .5; s.chain(m('claw'), [a - v * 1.3 * q + up_ * .35 * q, a + v * 1.7 * q + up_ * .25 * q, a + norm(n_) * 4.6 * q * st.get('clawlen', 1)], [1.0 * q, .85 * q, .22])
        elif 'nail' in st['c']: s.group(); s.ell(m('nail'), a - v * .35 * q + up_ * .55 * q, (.95 * q, .5 * q, .72 * q), frame_from(v, up_))
    s.group(.5 * q); o = P(1.6, -.7, 3.0); u1 = norm(d * .62 + ax * (.80 + .3 * sp) + pal * .30); u2 = norm(d * .95 + ax * .30 + pal * .35)      # the thumb: open it stands off, closed it lies across the first two fingers
    if cu > .5: k = min(1, (cu - .5) * 2); u1 = norm(u1 * (1 - k) + norm(d * .92 + ax * .30 + pal * .75) * k); u2 = norm(u2 * (1 - k) + norm(d * .40 - ax * .72 + pal * .42) * k)
    e1 = o + u1 * 3.5 * q; e2 = e1 + u2 * 2.9 * q; s.cone(sk, o, e1, 1.75 * q, 1.35 * q); s.ell(sk, e1, (1.42 * q,) * 3); s.cone(sk, e1, e2, 1.3 * q, .98 * q); up_ = norm(np.cross(u2, np.cross(bk + ax * .6, u2)) + 1e-6)
    if claws: s.group(); s.chain(m('claw'), [e2 - u2 * 1.2 * q, e2 + u2 * 1.6 * q, e2 + norm(u2 + pal * .5) * 4.0 * q * st.get('clawlen', 1)], [1.05 * q, .85 * q, .22])
    elif 'nail' in st['c']: s.group(); s.ell(m('nail'), e2 - u2 * .3 * q + up_ * .62 * q, (1.05 * q, .5 * q, .8 * q), frame_from(u2, up_))
    if q < 1.12 and not claws and st.get('id', '')[:4] not in ('zomb',): b.fingap = getattr(b, 'fingap', []) + [(tuple(range(g0_, g0_ + 5)), P(4.6, 0, 0), ax, d, 1.92 * q, mt)]      # (small hands: finish.py draws the gaps between the fingers)
    return c
UPV = V(0, 1, 0)
