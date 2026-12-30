"""Eyes and faces that are drawn large and then reduced: the glowing eyes of the monsters, ghosts and beasts. Everything else on a face is placed pixel by pixel (cast.py)."""
import math
import numpy as np
from core import shade_ramp
from hd import hx, ss_
mixc = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(hx(a), hx(b)))
def ramp(m): return [hx(c) for c in m['ramp']] if 'ramp' in m else [tuple(c) for c in shade_ramp(m['c'])]
def almond(x, y, w, h, sl, up=1.0, lo=1.0, n=22):
    """outline of an eye: (upper lid points, lower lid points), left to right; sl = how far the right corner sits below the left"""
    T = np.linspace(-1, 1, n); f = np.clip(1 - np.abs(T) ** 2.3, 0, 1); X = x + T * w / 2; Y = y + sl * T / 2; return np.stack([X, Y - f * h / 2 * up], 1), np.stack([X, Y + f * h / 2 * lo], 1)
def eyes(b, z):
    st, g = b.st, b.g; e = st.get('eyes', {}); kind = e.get('kind', 'oval'); col = hx(e.get('c', '#4a7c34')); K = b.k * z.R * e.get('s', 1.0) * st.get('hs', 1.0); D = tuple(int(v * .8) for v in e.get('rim', (30, 20, 28))); sp = e.get('sp', 22.5); fg = b.face_groups; mad = max(g('angry'), e.get('mad', 0)); sk = ramp(b.m.l[b.m('skin')])
    for yaw, near in ((-sp - .5, 1), (sp - .5, 0)):
        x, y = z.fr(b.surf(yaw, e.get('pit', -12))); s = 1 if near else -1
        if g('shut') and kind == 'oval':      # closed for good
            T = np.linspace(-1, 1, 9); w = (6.6 if near else 5.2) * K; z.stroke(np.stack([x + T * w / 2, y + (1 - T ** 2) * 1.0 * K], 1), (.5 + .5 * (1 - T ** 2)) * K, D, fg); continue
        if kind == 'oval':
            w, h = (8.2 if near else 6.3) * K, e.get('ah', 5.2) * K * (1.0 if not e.get('soft') else 1.08); sl = s * (1.5 if mad > 0 else -.55) * K; U, L = almond(x, y, w, h, sl); P = np.concatenate([U, L[::-1]]); calm = e.get('soft') and st['id'] != 'jane'
            if calm: U, L = almond(x, y, w, h, sl, up=.70, lo=.86); P = np.concatenate([U, L[::-1]])      # a grown man's eyes: the lids sit lower
            __import__('hd').CLEAN or z.poly(P + (0, .2 * K), sk[0], fg, .45, soft=.9 * K)
            if e.get('soft'):      # living eyes: white, a large iris, pupil, a catch of light
                z.poly(P, (240, 236, 232), fg); z.poly(np.concatenate([U, (U + (0, .30 * h))[::-1]]), (150, 140, 160), fg, .55)
                ir = h * .50; ix = x + (.35 if near else .45) * K; iy = y + .05 * K + sl * (ix - x) / w; clip = lambda q: _clip(q, U, L); dk = tuple(v * .42 for v in col)
                circ = lambda r, dx=0, dy=0: clip([(ix + dx + math.cos(a) * r * .94, iy + dy + math.sin(a) * r) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)])
                z.poly(circ(ir), dk, fg); z.poly(circ(ir * .80), col, fg); z.poly(circ(ir * .62, 0, ir * .22), mixc(col, (255, 255, 235), .38), fg, .8); z.poly(circ(ir * .40), (20, 14, 20), fg); z.oval(ix - ir * .36, iy - ir * .42, .62 * K, .72 * K, (255, 255, 255), fg); z.oval(ix + ir * .42, iy + ir * .42, .30 * K, .32 * K, (255, 255, 255), fg, .8)
            elif __import__('hd').CLEAN: z.poly(P, col, fg); z.oval(x, y + .1 * K, w * .20, h * .26, mixc(col, (255, 255, 240), .75), fg)      # one glow colour, one bright core
            else:      # monsters: the whole eye glows
                dc = e.get('dotc', (255, 255, 255)); z.poly(P, mixc(col, (0, 0, 0), .32), fg); m = .74; U2, L2 = almond(x, y + .1 * K, w * .84, h * .72, sl * .84); z.poly(np.concatenate([U2, L2[::-1]]), col, fg); z.oval(x, y + .25 * K, w * .22, h * .24, mixc(col, (255, 255, 220), .55), fg, .85, soft=.4 * K); z.oval(x + .1 * K, y - .35 * K, .62 * K, .80 * K, dc, fg)
            t = np.linspace(-1, 1, len(U)); z.stroke(U, (.55 + .65 * (1 - np.abs(t + .15 * s) ** 2)) * K * 1.05, D, fg); z.stroke(L, .42 * K, mixc(sk[0], D, .5), fg, .75)
            if e.get('soft') and st['id'] == 'jane':      # lashes
                c = U[0] if near else U[-1]; z.stroke([c + (0, .1 * K), c + (-1.3 * s * K, -.9 * K)], [.9 * K, .25 * K], D, fg)
        else:
            w, h = (5.4 if near else 4.5) * K, e.get('h', 8.0) * K
            if kind == 'socket':
                z.oval(x, y, w / 2 + .3 * K, h / 2 + .3 * K, sk[1], fg, .6, soft=.5 * K); z.oval(x, y, w / 2, h / 2, D, fg); z.oval(x, y + .2 * K, 1.9 * K, 1.9 * K, mixc(col, D, .45), fg, .8, soft=.8 * K); z.oval(x, y + .2 * K, 1.05 * K, 1.05 * K, col if not g('shut') else mixc(col, D, .7), fg); g('shut') or z.oval(x - .15 * K, y - .05 * K, .45 * K, .45 * K, (255, 236, 214), fg)
            else: z.oval(x, y, w / 2, h / 2, D, fg); z.oval(x, y, w / 2 - .7 * K, h / 2 - .7 * K, (238, 236, 246), fg); z.oval(x, y, .9 * K, 1.2 * K, (40, 34, 44), fg)
        if e.get('brow'):
            n = 9; T = np.linspace(0, 1, n); q = T if near else 1 - T; hy = (3.5 if kind == 'oval' else 3) * K + h * .08; dy = q * 3.0 * K * mad if mad > 0 else ((np.abs(T - .5) ** 2) * 2.6 - (q * 2 if g('angry') < 0 else 0)) * K
            X = x - w * .56 + T * w * 1.12 - (0 if near else .4 * K); z.stroke(np.stack([X, y - hy + dy], 1), (.55 + 1.05 * np.sin(np.pi * (.12 + .74 * q))) * K, e['brow'], fg)
def _clip(pts, U, L):
    lo, hi = np.interp([p[0] for p in pts], U[:, 0], U[:, 1]), np.interp([p[0] for p in pts], L[:, 0], L[:, 1]); return [(min(max(p[0], U[0, 0]), U[-1, 0]), min(max(p[1], a), max(a, c))) for p, a, c in zip(pts, lo, hi)]
def beast_eye(groups, at, w, h, col, rim, dot, lid):
    """round eyes of the animals; w and h in units"""
    def f(z):
        x, y = z.fr(at); R = z.R; z.oval(x, y, w / 2 * R, h / 2 * R, rim, groups); q = min(w, h) * .17 * R + .22 * R; z.oval(x, y, w / 2 * R - q, h / 2 * R - q, col, groups); z.oval(x, y + h * .12 * R, max(.4 * R, w * .26 * R), max(.4 * R, h * .22 * R), mixc(col, (255, 255, 230), .35), groups, .7, soft=.2 * R); z.oval(x - w * .06 * R, y - h * .08 * R, max(.45, dot * .52) * R, max(.5, dot * .74) * R, (255, 255, 255), groups)
        if lid: z.stroke([(x - (w / 2 + 1) * R, y - (h / 2 + 1) * R), (x + (w / 2 + 1) * R, y - (h / 2 + 1 - lid[1]) * R)], (lid[2] + .3) * R, lid[0], groups)
    return f
def bat_mouth(at, hg, big):
    def f(z):
        x, y = z.fr(at); R = z.R * (1.9 if big else 1); y += 1.2 * R; z.oval(x, y, 3.5 * R, 1.7 * R, (44, 14, 32), [hg]); [z.poly([(x + s * 1.9 * R - .7 * R, y - 1.5 * R), (x + s * 1.9 * R + .7 * R, y - 1.5 * R), (x + s * 1.9 * R, y + 1.6 * R)], (255, 252, 240), [hg]) for s in (-1, 1)]
    return f
def ghost_face(eyes_, mouth, h, hg):
    def f(z):
        R, D = z.R, (18, 24, 42)
        for at, rx, ry in eyes_:
            x, y = z.fr(at); s = 1 if rx > 3 else -1; T = np.linspace(0, 2 * math.pi, 26); z.poly([(x + math.cos(t) * rx * R, y + (math.sin(t) * ry + math.cos(t) * rx * .28 * s) * R) for t in T], D, [hg]); z.oval(x, y + R, 1.5 * R, 1.9 * R, (70, 200, 200), [hg], .7, soft=.7 * R); z.oval(x, y + R, .75 * R, 1.2 * R, (190, 255, 246), [hg])
        x, y = z.fr(mouth); z.oval(x, y, 2.9 * R, h * R, D, [hg])
    return f
def on_mat(groups, mi, s, fn, k=.62):      # stripes that only show on one colour of a part
    def f(z):
        ys, xs = np.where(np.isin(z.grp, list(groups)) & (z.mat == mi) & ~z.ink)
        if not len(ys): return
        q = np.stack([(xs + .5 - z.ox) / z.R, (z.oy - ys - .5) / z.R, z.dep[ys, xs]], 1); v = fn((q - s.V0 @ s.GT) @ s.VM / s.S); z.col[ys[v], xs[v]] *= k
    return f
