"""The shared 3D body. humanoid(style, pose) -> Scene. Styles live in styles.py, poses in moves.py."""
import math
import numpy as np
from core import *
UP = V(0, 1, 0); FW = V(1, 0, 0); LF = V(0, 0, 1)
BASE = dict(gold='#d8932f', steel='#b4cbe0', wood='#8f5a2c', dark='#241c22', white='#eef0ea', bone='#e8dfc8', claw='#f0ead8', rock='#8b909a', fire='#ff9a2a', fire2='#ffe07a', red='#c0483c', gunm='#6f7684')
W15 = {'steel', 'gold', 'wood', 'white', 'claw', 'fletch', 'horn', 'gem', 'bow', 'trim', 'gunm'}

class Mats:
    def __init__(s, cols):
        s.i = {'none': 0}; s.l = [dict(c='#ff00ff')]      # index 0 = 'no texture'
        for n, c in {**BASE, **cols}.items():
            d = dict(c=c) if isinstance(c, str) else dict(ramp=list(c), c=c[2])
            if n in W15: d['w'] = 1.5
            if n == 'skin': d['sh'] = .42
            if n in ('cloak', 'hood', 'cape', 'lining', 'sack'): d['sh'] = .25
            d['n'] = n; s.i[n] = len(s.l); s.l.append(d)
    def __call__(s, n): return s.i[n] if n in s.i else s.i['skin']

def lerp(a, b, t): return a + (b - a) * t

def heldbolt(c, v, k, i):
    def f(size, fr, q=1):
        import fx3d; from fxlib import dist
        im = fx3d.godbolt('fly', i, 6); x, y, _ = fr(c); X, Y, _ = fr(c + v * 10); an = math.degrees(math.atan2(Y - y, X - x)); w, h = im.size; g = 2.05 * k / 2.6; P = Image.new('RGBA', (320, 320), (0, 0, 0, 0)); P.paste(im, (160 - 135, 160 - 55)); P = P.rotate(-an, resample=Image.NEAREST); o = Image.new('RGBA', size, (0, 0, 0, 0)); o.alpha_composite(P.crop((0, 0, 320, 320)), (max(0, int(x) - 160), max(0, int(y) - 160)), (max(0, 160 - int(x)), max(0, 160 - int(y))))
        a = np.array(o); yy, xx = np.mgrid[0:size[1], 0:size[0]]; d = np.hypot(xx + .5 - x, yy + .5 - y); m = d < 15.5; a[m, 3] = np.minimum(a[m, 3], 34); return Image.fromarray(a, 'RGBA')      # (inside the fist only its glow is seen)
    return f
def fr_k(fr, c): x, y, _ = fr(c); X, Y, _ = fr(c + V(0, 1, 0)); return max(.5, math.hypot(X - x, Y - y))
def redspark(c, r, i):      # lightning gathering in the hand that is lifted to the sky
    def f(size, fr, q=1):
        import fxlib as L, random; x, y, _ = fr(c); R = 10.5 * r; g = random.Random(i * 7 + 3); w, h = size; T = [L.fork((x, y), (x + math.cos(a) * R * u, y + math.sin(a) * R * u), g, .25, 4) for a, u in ((k * .9 + g.uniform(-.4, .4), g.uniform(1.0, 2.3)) for k in range(7))]; im = L.volts(w, h, [], T, .9, 'wrath', (255, 44, 30), soft=True); a = np.zeros((h, w, 4), np.uint8); yy, xx = np.mgrid[0:h, 0:w]; d = np.hypot(xx + .5 - x, yy + .5 - y) / R + .16 * L.noise(xx / 5, yy / 5, i)
        for t, col, al in ((2.6, (255, 44, 30), 18), (2.0, (255, 50, 34), 28), (1.45, (255, 60, 40), 46), (1.0, (255, 74, 50), 110), (.74, (255, 120, 90), 180), (.5, (255, 200, 176), 232), (.3, (255, 250, 244), 255)): a[d < t] = (*col, al)
        return L.stack(im, Image.fromarray(a, 'RGBA'))
    return f
class Body:
    def __init__(b, st, p):
        b.st, b.p = st, p; b.k = st.get('k', 1.0); b.s = Scene(b.k); b.mats = Mats(st['c']); b.m = b.mats; b.face_groups = []; b.hinfo = {}; b.wingset = set()
        if 'spin' in p or p.get('gy') and 'rot' not in p: b.s.place(ry(p.get('spin', 0)), V(0, p.get('gy', 0), 0) * b.k)
        if p.get('flip'): a_ = math.radians(p['flip']); b.s.place(rz(p['flip']) @ ry(p.get('spin', 0)), V(46 * math.sin(a_), 46 - 46 * math.cos(a_) + p.get('gy', 0), 0) * b.k)      # a somersault about the middle of the body (+ = backwards)
        if 'rot' in p: b.s.place(rz(p['rot']), V(p.get('gx', 0), p.get('gy', 0), 0) * b.k)
        if 'M' in p: b.s.place(np.array(p['M'], float), V(*p['at']) * b.k)      # any position at all (guard.poledance)
    def g(b, k, d=0): return b.p.get(k, d)

    # ------------------------------------------------------------------ hands
    def hand(b, w, d, out, grip=None, sc=1.0):
        if b.st.get('nohand'): return w + norm(d) * 3.2
        if b.st.get('fine') or not (b.st.get('claws') or b.st.get('bones') or b.st.get('strawhand')): import bosshands; return bosshands.hand(b, w, d, out, grip, sc if b.st.get('fine') else sc * .93, None if b.st.get('fine') else .3 if b.st.get('stance') == 'zomb' else .8)
        if b.st.get('strawhand'): import harvest; return harvest.strawhand(b, w, d, out)
        s, m, st = b.s, b.m, b.st; sk = m(getattr(b, 'hm', None) or st.get('handmat', 'skin')); q_ = st.get('hand', 1.0) * sc; R = frame_from(d, out); c = w + d * 3.2 * q_; pal = -R[:, 1]
        if st.get('bones'):
            s.group(.6); s.ell(sk, c, (3.4, 2.2, 3.2), R); ax = R[:, 2]
            for q in range(4): a = c + d * 2.6 + ax * (q - 1.5) * 1.8; s.group(); s.cone(sk, a, a + d * 1.6 + pal * 2.4, 1.0, .8)
            return c
        s.group(.8); s.ell(sk, c, (4.3 * q_, 3.1 * q_, 4.0 * q_), R); ax = R[:, 2] if grip is None else norm(grip)
        op = b.st.get('claws') and grip is None; s.group(.3); b.hinfo[1 if 1 not in b.hinfo else -1] = (c, d, ax, R, q_, s.g)
        for q in range(4):
            a = c + (d * 2.9 + ax * (q - 1.5) * 1.95 + R[:, 1] * .6) * q_
            if op:
                e = a + (d * 2.6 + pal * 1.2 + ax * (q - 1.5) * .5) * q_; s.cone(sk, a, e, 1.3 * q_, 1.1 * q_)
            else: s.cone(sk, a, a + (pal * 3.0 - d * .6) * q_, 1.25 * q_, 1.15 * q_)
        t = c + ax * 3.4 * q_ * (1 if grip is None or np.dot(ax, UP) > 0 else -1); s.group(.3); s.cone(sk, t + (-d * 1.4 + pal * .8) * q_, t + (d * 1.8 + pal * 1.8) * q_, 1.4 * q_, 1.2 * q_)
        if op:
            s.group()
            for q in range(4): a = c + (d * 5.4 + pal * 1.0 + ax * (q - 1.5) * 2.4 + R[:, 1] * .4) * q_; s.cone(m('claw'), a, a + (d * 4.2 + pal * 2.6) * q_ * b.st.get('clawlen', 1), (1.1 if 'clawlen' not in b.st else .85) * q_, .3)
        return c

    # ------------------------------------------------------------------ weapons (c = grip point, v = axis)
    def blade(b, c, v, edge, L, w, mt, guard='gold', grip='grip', back=0):
        s, m = b.s, b.m; v = norm(v); e = norm(edge - v * np.dot(edge, v)); f = np.cross(v, e); q = c + v * 5
        s.group(); s.cone(m(grip), c - v * (6 + back), c + v * 5, 1.4); s.ell(m(guard), c - v * (7.4 + back), (2.1, 2.1, 2.1))
        s.group(.8); s.cone(m(guard), q - e * 7, q + e * 7, 1.5); s.ell(m(guard), q, (2.4, 2.4, 2.4)); s.group(); t0, t1, tip = q + v * 1.5, q + v * (L - 7), q + v * L
        for sg in (1, -1):
            for sd in (1, -1): r0, r1 = t0 + f * sg * 1.1, t1 + f * sg * .9; s.quad(m(mt), r0, t0 + e * sd * w, t1 + e * sd * w * .86, r1, .3); s.tri(m(mt), r1, t1 + e * sd * w * .86, tip, .3)
        return tip
    def weapon(b, wt, c, v):
        s, m, p, st = b.s, b.m, b.p, b.st; v = norm(v); side = np.cross(v, LF); edge = side + V(0, 0, .25); gl = p.get('gl', 0)
        if wt == 'bigclaw': import heads; heads.bigclaw(b, c, b.arm[1][3], v)
        elif wt == 'sword': b.blade(c, v, edge, st.get('blen', 63), 3.4, 'blaze' if p.get('blaze') or st.get('golden') else 'steel', back=p.get('two', 0) and 3 or 0)
        elif wt == 'hauntaxe': import knights; knights.hauntaxe(b, c, v)
        elif wt in ('cutlass', 'flintlock'): import portcast; getattr(portcast, wt)(b, c, v)
        elif wt == 'rapier': import newcast; newcast.rapier(b, c, v)
        elif wt in ('clipboard', 'hoe'): import newcast2; getattr(newcast2, wt)(b, c, v)
        elif wt == 'coffin': import bosses; bosses.hold_coffin(b, c, v)
        elif wt == 'ankh': import bosses; bosses.hold_ankh(b, c, v)
        elif wt == 'kunai': import juno, skins; e_ = (skins.sai if st.get('sai') else juno.kunai)(s, m, c, v); b.seg = (c + v * 17, c + v * 33)
        elif wt == 'book': import jerome; jerome.book(b, c, v, p.get('open', 0), p.get('bn'), p.get('holy', 0), p.get('off', (0, 0, 0))); b.seg = (c + v * 9, c + v * st.get('blen', 36))
        elif wt == 'rustsword': b.blade(c, v, edge, 42, 3.6, 'rust', 'gold')
        elif wt == 'mysticsword':
            tip = b.blade(c, v, edge, 58, 3.3, 'mystic', 'trimm', back=3); mid = c + v * 34
            s.under.append(disc([(26 + 8 * gl, (90, 170, 255, 34)), (17 + 6 * gl, (120, 200, 255, 60))], mid))
        elif wt == 'rifle':
            gm, wd, dk = ('blaze', 'stock_', 'stock_') if st.get('golden') else ('gunm', 'wood', 'dark')
            if not p.get('club'): lift = side if side[1] > 0 else -side; c = c + v * p.get('g2', st.get('g2', -19)) + lift * 3.6      # normal hold: the far hand carries the fore-end, the near hand is on the trigger grip
            a = c - v * 3; u = side if side[1] > 0 else -side
            s.group(.8); s.cone(m(wd), a - v * 1, c + v * 5, 2.4, 2.8); s.cone(m(wd), a - v * 1, a - v * 13 - u * 4.2, 2.6, 4.0)
            s.group(); s.cone(m(gm), c + v * 4, c + v * 16, 2.7, 2.3); s.group(); s.cone(m(wd), c + v * 14, c + v * 25, 2.9, 2.5); s.group(); s.cone(m(gm), c + v * 16 + u * .8, c + v * 45 + u * .8, 1.9, 1.7); s.cone(m(gm), c + v * 43 + u * .8, c + v * 46 + u * .8, 2.3)
            s.group(); s.cone(m(dk), c + v * 6 + u * 4.6, c + v * 17 + u * 4.6, 1.7, 2.0)
            b.seg = (c + v * 16, c + v * 47)
            if not p.get('club'): s.group(); s.chain(m('dark'), [c + v * 7 - u * 2, c + v * 6.4 - u * 5.4, c + v * 2.6 - u * 5.4, c + v * 1.6 - u * 2], [.7] * 4)      # trigger guard
            if p.get('flash'):
                e = c + v * 48 + u; b.burst(e, 17, v)
        elif wt == 'xbow':
            u = side if side[1] > 0 else -side; c = c + v * p.get('g2', -17) + u * 3.6; wx = np.cross(v, u); u = norm(u * .62 - wx * .78); b.crossbow(c, v, u, 1 if p.get('loaded', 1) else 0, 1); b.seg = None
        elif wt == 'wizstaff':
            a, e = c - v * 34, c + v * 36; pts = [a, c - v * 14 + side * .8, c + v * 8 - side * .8, c + v * 24 + side * .8, e]; s.group(.6); s.chain(m('wood'), pts, [1.9, 2.1, 2.2, 2.3, 2.8]); b.wline = (a, e + v * 7)
            s.group()
            for q in (-9, 9, 20): s.cone(m('trimm'), c + v * q, c + v * (q + 1.6), 3.0)
            o = e + v * 7
            for sd in (1, -1): s.group(.6); s.chain(m('wood'), [e, e + v * 4 + side * sd * 5.6, e + v * 10 + side * sd * 5.4, e + v * 13 + side * sd * 2.6], [2.4, 2.0, 1.7, 1.1])
            s.group(); s.ell(m('orb'), o, (4.6 + gl, 4.6 + gl, 4.6 + gl)); vio = st.get('staffgold'); s.under.append(disc([(12 + 17 * gl, (170, 70, 255, 44) if vio else (80, 170, 255, 40)), (8 + 11 * gl, (206, 130, 255, 80) if vio else (110, 200, 255, 74))], o)); b.tipw = o
            if vio: s.group(.5); s.chain(m('gold'), [o - side * 8.6 + v * 5.4, o - side * 7.6 - v * 1.0, o - v * 6.6, o + side * 7.6 - v * 1.0, o + side * 8.6 + v * 5.4], [.6, 1.7, 2.1, 1.7, .6]); s.group(); s.ell(m('orb'), o, (5.6 + gl, 5.6 + gl, 5.6 + gl))      # his other staff: the orb rests in a golden crescent
        elif wt == 'axe' and st.get('scepter'): import skins; skins.scepter(b, c, v, side)
        elif wt == 'axe':
            a, e = c - v * 18, c + v * 38; s.group(); s.cone(m('wood'), a, e, 2.3, 2.5); s.group()
            for q in (-14, 24, 34): s.cone(m('trimm'), c + v * q, c + v * (q + 2.2), 3.1)
            h = c + v * 30; f = side if p.get('flipaxe') else side; f = f * (1 if p.get('axeside', 1) > 0 else -1)
            for sg in (1, -1):
                t = LF * sg * 1.6; r1, r2 = h + v * 5 + t, h - v * 5 + t; tips = [h + f * 13 + v * 14, h + f * 18 + v * 6, h + f * 19.5, h + f * 18 - v * 6, h + f * 13 - v * 14]
                s.group(); s.quad(m('steel'), r1, tips[0], tips[1], (r1 + r2) / 2, .5); s.tri(m('steel'), (r1 + r2) / 2, tips[1], tips[2], .5); s.tri(m('steel'), (r1 + r2) / 2, tips[2], tips[3], .5); s.quad(m('steel'), r2, tips[4], tips[3], (r1 + r2) / 2, .5)
            bg_ = {s.g, s.g - 1}; s.tex.append((bg_, lambda P, N, h=h, f=f, v=v: (lambda x, y: np.where(np.abs(x - 14.6 + .012 * y * y) < .42, -1, np.where(x > 15.4 - .012 * y * y, -5, np.where((np.abs(np.hypot(x - 8.2, y) - 3.0) < .42) | (np.abs(np.abs(y) - x * .62 - 1.6) < .34) & (x > 3) & (x < 12.6), -1, 0))))((P - h) @ f, (P - h) @ v)))
            s.group(); s.cone(m('steel'), h - f * 2, h - f * 11, 2.6, .5); s.cone(m('steel'), e, e + v * 7, 2.0, .4)
        elif wt == 'staff':
            a, e = c - v * 36, c + v * 34; s.group(); s.cone(m('gold'), a, e, 2.0, 2.2)
            s.group()
            for q in (-20, -4, 12, 22): s.cone(m('blue'), c + v * q, c + v * (q + 2.4), 2.7)
            s.group(.6); pts = [e, e + v * 7 + side * 1.5, e + v * 13 + side * 6, e + v * 11 + side * 12, e + v * 5 + side * 12]; s.chain(m('gold'), pts, [2.4, 2.5, 2.4, 2.2, 1.6]); s.group(); o = e + v * 6 + side * 7.4; s.ell(m('gem'), o, (3.2, 3.2, 3.2)); b.tipw = o
        elif wt == 'spear':
            sl = st.get('spearlen', 38); a, e = c - v * 30, c + v * sl; s.group(); s.cone(m('wood'), a, e, 1.6, 1.7); s.group(); s.cone(m('gold'), e - v * 3, e + v * 1, 2.6); s.cone(m('gold'), a - v * 3, a + v * 2, 2.4, 1.6); s.group(); f = norm(np.cross(v, LF))
            for q in (1, -1): s.tri(m('steel'), e, e + v * 7 + f * q * 4.6, e + v * 19, 1.1)
            b.seg = (c + v * 30, c + v * (sl + 19))
        elif wt == 'trident':
            a, e = c - v * 34, c + v * 32; s.group(); s.cone(m('wood'), a, e, 2.0, 2.1); s.group(); s.cone(m('gold'), e - v * 2, e + v * 1, 3.0); s.group(.6); s.cone(m('steel'), e + v * 2 - side * 8, e + v * 2 + side * 8, 1.9)
            for q, L in ((-8, 15), (0, 19), (8, 15)): x = e + v * 2 + side * q; s.cone(m('steel'), x, x + v * (L - 6), 1.7, 1.6); s.cone(m('steel'), x + v * (L - 7), x + v * L, 2.6, .3)
            b.tipw = e + v * 12
        elif wt == 'thunder':      # a bolt of red lightning held like a spear: the same picture that flies away later (fx3d.godbolt), see-through at the edges, his fist closed round the middle
            b.s.over.append(heldbolt(c, v, b.k, b.p.get('_i', 0)))
        elif wt == 'pipe': b.pipe(c - v * 14, v)
        elif wt == 'rock':
            o = c + v * 5; s.group(2); s.ell(m('rock'), o, (7, 6, 6.5)); s.ell(m('rock'), o + V(3, 3, -2), (4.5, 4, 4.5)); s.ell(m('rock'), o + V(-3, 2, 2), (4, 4.5, 4))
        elif wt == 'gren':
            if st.get('dynamite'): import skins; skins.dynamite(s, m, c + v * 3, norm(UP + V(.35, 0, -.2))); return
            o = c + v * 4; s.group(); s.ell(m('olive'), o, (4.2, 5.2, 4.2)); s.group(); s.cone(m('gunm'), o + UP * 5, o + UP * 7.4, 1.8); s.cone(m('gunm'), o + V(1, 7, 0), o + V(4.6, 4, 0), .9)
    def pipe(b, a, v):      # Juno's blowpipe: a piece of bamboo, a = the end she blows into
        s, m = b.s, b.m; v = norm(v); s.group(); s.cone(m('bamboo'), a, a + v * 33, 1.7, 1.6); s.group()
        for q in (0, 10.5, 21, 32): s.cone(m('bamboo2'), a + v * q, a + v * (q + 1.4), 2.3)
    def crossbow(b, c, v, u, loaded, held):
        """c = trigger, v = where it points, u = its upper side"""
        s, m = b.s, b.m; v = norm(v); u = norm(u - v * np.dot(u, v)); w = np.cross(v, u); X = 8 if held else 0; s.group(.8); s.cone(m('wood'), c - v * 2, c + v * (21 + X), 2.6, 2.2); s.cone(m('wood'), c - v * 2, c - v * 14 - u * 3.4, 2.4, 3.6); s.group(); s.cone(m('gunm'), c + v * 2 - u * 2, c + v * 5 - u * 5, 1.0, .7)
        o = c + v * (20 + X) + u * .8; dr = 7.5 if loaded else 2.5; L = 21 if held else 13; tips = []; s.group(.5)
        for q in (-1, 1): pts = [o, o + w * q * L * .4 + v * .8, o + w * q * L * .75 - v * dr * .45, o + w * q * (L - dr * .3) - v * (dr + 1)]; s.chain(m('prod'), pts, [2.9, 2.6, 2.0, 1.1]); s.cone(m('silver'), pts[-1] - norm(pts[-1] - pts[-2]) * 1.5, pts[-1], 1.5, 1.2); tips.append(pts[-1])
        s.group(); s.cone(m('gunm'), c + v * (18 + X), c + v * (22.5 + X), 3.1); s.group(); s.chain(m('gunm'), [c + v * (22 + X) + w * 2.6, c + v * (26.5 + X) + w * 2.2, c + v * (26.5 + X) - w * 2.2, c + v * (22 + X) - w * 2.6], [.9] * 4); n = c + v * 4.5 + u * 2.4
        if loaded:
            for t in tips: s.lines.append((t, n, (226, 218, 198)))
            s.group(); s.cone(m('grip'), n + u * .6, c + v * (27 + X) + u * 2.6, 1.1); s.group(); s.cone(m('silver'), c + v * (26 + X) + u * 2.6, c + v * (35 + X) + u * 2.6, 2.5, .3); s.group(); s.cone(m('fletch'), n + u * .8, n + v * 4.5 + u * .8, 1.6, 1.0)
        else: s.lines.append((tips[0], tips[1], (226, 218, 198)))
    def burst(b, at, r, v=FW, core=.42, wide=.42, cols=((255, 120, 30, 210), (255, 200, 70, 255), (255, 250, 215, 255))):
        d = norm(v)
        def f(size, fr, qs=1):
            a = np.zeros((size[1], size[0], 4), np.uint8); x, y, _ = fr(at); x2, y2, _ = fr(at + d * 10); L = math.hypot(x2 - x, y2 - y) + 1e-6; ux, uy = (x2 - x) / L, (y2 - y) / L; Y, X = np.mgrid[0:size[1], 0:size[0]]; dx, dy = X + .5 - x, Y + .5 - y; al, ac = dx * ux + dy * uy, np.abs(-dx * uy + dy * ux); th = np.arctan2(dy, dx)
            for q, c in zip((1, .68, .38), cols): R_ = r * q * b.k * qs; a[(((al > -R_ * .25) & (al < R_ * 1.25) & (ac < (R_ * wide) * np.clip(1 - al / (R_ * 1.3), 0, 1) + .5)) | (np.hypot(dx, dy) < R_ * core * (1 + .48 * np.cos(th * 5))))] = c
            return Image.fromarray(a, 'RGBA')
        b.s.over.append(f)
    def bow(b, c, nock, aim, draw, arrow):
        s, m = b.s, b.m; aim = norm(aim); u = norm(UP - aim * np.dot(UP, aim)); pts = []; rs = []; bend = 9 + 4 * draw
        for i in range(13): t = i / 6 - 1; pts.append(c + u * t * (31 - 3 * draw) - aim * (bend * t * t - 1.5) + aim * (2.6 * max(0, abs(t) - .8) / .2)); rs.append(2.1 - .9 * abs(t))
        s.group(.5); s.chain(m('bow'), pts, rs); s.group(); s.cone(m('grip'), pts[5], pts[7], 2.6); n = nock if draw > .1 else (pts[0] + pts[12]) / 2
        for e in (pts[0], pts[12]): s.lines.append((e, n, (220, 212, 194)))
        if arrow: s.group(); s.cone(m('wood'), n, c + aim * 9, .8); s.group(); s.cone(m('steel'), c + aim * 8, c + aim * 15, 2.4, .3); s.group(); s.cone(m('fletch'), n + aim * 1, n + aim * 6, 1.9, 1.2)

    # ------------------------------------------------------------------ cloth
    def sheet(b, mt, tl, T, top, half, x0, length, flare=12.5, wave=2.0, lin=None):
        """a hanging cloak: curved grid from the shoulders down, trailing with lag / sway"""
        s, g = b.s, b.g; N, R_ = 15, 10; lie = g('lie'); G = []; lag, sw = max(-5, min(12, g('lag'))), g('sway'); pel = b.pel; lm = max(-6, min(8, g('lift', 0))); pts = []
        for r in range(R_):
            t = r / (R_ - 1); row = []
            for q in range(N):
                u = q / (N - 1) * 2 - 1; an = u * (1.25 + .12 * t); rad = half + flare * t; B_ = T if t < .35 else ry(g('twist') * (1 - t) + g('hip') * t)
                x = -math.cos(an) * (x0 + 4.5 * t) - lag * t * t * (1 + .06 * abs(lm)) - 2.5 * t + math.cos(u * 10 + g('ph')) * wave * t; z = math.sin(an) * rad * 1.12 + sw * t * t + math.sin(u * 7 + g('ph')) * 1.2 * t
                y = top - length * t + abs(u) * 1.5 * (1 - t) + abs(lag) * .35 * t * t + lm * t * t; x, y, z = (x, y, z) if not lie else (x + (-x0 * (.72 - .30 * t) - .5 * math.sin(u * 5 + r) - x) * lie, y, z * (1 + .22 * lie * t)); row.append(pel + (B_ @ V(x, 0, z)) + (T @ V(0, y, 0) if t < .35 else V(0, y, 0) + (T @ V(0, 6, 0) - V(0, 6, 0)) * (1 - t)))
            if g('floor'): row = [q_ if q_[1] > 1.4 else V(q_[0] - (1.4 - q_[1]) * .8, 1.4 + .4 * (r % 2), q_[2]) for q_ in row]      # down on the ground the cloth lies along the floor behind
            G.append(row)
        s.group()
        for r in range(R_ - 1):
            for q in range(N - 1): s.quad(b.m(mt), G[r][q], G[r][q + 1], G[r + 1][q + 1], G[r + 1][q], .8)
    def rags(b, mt, H_, y, rad, ln, seed=0, n=11, front=True):
        s = b.s; s.group(.6)
        for q in range(n):
            a = 2 * math.pi * q / n; a2 = 2 * math.pi * (q + 1) / n; L = ln * (.72 + .28 * math.sin(q * 2.4 + seed)); d = V(math.cos(a), 0, math.sin(a)); d2 = V(math.cos(a2), 0, math.sin(a2)); f = V(-b.g('lag') * .25, 0, b.g('sway') * .4)
            A, B_ = b.pel + H_ @ (d * rad + UP * y), b.pel + H_ @ (d2 * rad + UP * y); C_, D = b.pel + H_ @ (d * rad * 1.16 + UP * (y - L * .7)) + f, b.pel + H_ @ (d2 * rad * 1.16 + UP * (y - L * .7)) + f; E_ = b.pel + H_ @ ((d + d2) * .5 * rad * 1.24 + UP * (y - L)) + f
            if b.g('lie'): A, B_, C_, D, E_ = (b.pel + V(max(q[0], (-6.6 - .2 * i) * b.st.get('bulk', 1) ** .7), q[1], q[2]) for i, q in enumerate(x - b.pel for x in (A, B_, C_, D, E_)))      # on the ground: pressed flat under him
            s.quad(b.m(mt), A, B_, D, C_, .7); s.tri(b.m(mt), C_, D, E_, .7)
    def wing(b, tl, sd, mt, sc=1.0, flap=0):
        s, m = b.s, b.m; r = tl(-5, 18, sd * 4); q = lambda x, y, z: r + V(x, y, z * sd) * sc; up = 8 * flap
        b.wingset |= {s.g + 1, s.g + 2}; wr, t1, t2, t3, t4 = q(-7, 17 + up, 17), q(-9, 24 + up * 1.5, 40), q(-9, 6 + up, 43), q(-8, -8 + up * .6, 32), q(-6, -14, 14)
        s.group(); 
        for A, B_ in ((t1, t2), (t2, t3), (t3, t4)): s.web(m(mt), wr, A, B_, .22, .5)
        s.tri(m(mt), wr, t4, r, .5); s.group(); s.finger(m(mt + '2'), r, wr, 2.3, 2.0, .14); s.finger(m(mt + '2'), wr, t1, 1.9, .5, .12); s.finger(m(mt + '2'), wr, t2, 1.3, .4, .10); s.finger(m(mt + '2'), wr, t3, 1.3, .4, .08); s.cone(m('claw'), wr, wr + V(1, 5, 0) * sc, 1.4, .3)
    def tail(b, mt, H_, pts, rs, tip=None):
        s = b.s; sw, lg = b.g('sway'), b.g('lag'); P = [b.pel + H_ @ V(x, y, z + sw * 1.4 * i / len(pts)) + V(-lg * .2 * i, 0, 0) for i, (x, y, z) in enumerate(pts)]; s.group(1.5); s.chain(b.m(mt), P, rs)
        if tip: d = norm(P[-1] - P[-2]); e = P[-1]; sd = norm(np.cross(d, V(.6, 0, 1))); s.group(); s.tri(b.m(tip), e - d * 1 + sd * 5, e - d * 1 - sd * 5, e + d * 9, 1.2)

    # ------------------------------------------------------------------ face
    def surf(b, yaw, pit, R=None):
        r = R or b.HRAD; d = V(math.cos(math.radians(yaw)) * math.cos(math.radians(pit)), math.sin(math.radians(pit)), math.sin(math.radians(yaw)) * math.cos(math.radians(pit))); return b.hl(*(d * V(*r)))
    def eyes(b, img, grp, fr, put):
        st, g = b.st, b.g; e = st.get('eyes', {}); kind = e.get('kind', 'oval'); col = tuple(int(e.get('c', '#4a7c34')[i:i + 2], 16) for i in (1, 3, 5)); K = b.k * e.get('s', 1.0) * st.get('hs', 1.0); D = e.get('rim', (24, 16, 22)); lt = tuple(int(c + (255 - c) * .28) for c in col); sp = e.get('sp', 22.5); pt = e.get('pit', -12)
        HS = b.k * st.get('hs', 1.0); mad = max(g('angry'), e.get('mad', 0)); alm = kind == 'oval'
        for yaw, near in ((-sp - .5, 1), (sp - .5, 0)):
            X, Y, _ = fr(b.surf(yaw, pt))
            if st.get('hurt'): import faces; faces.wince(int(round(X)), int(round(Y)), 1 - near, lambda x, y, c, a=1: put(x, y, c), dict(D=D, W=lt, c=col, P=(26, 18, 26))); continue
            if g('shut') and alm and e.get('soft'):
                n = 5 if near else 4; x0, y0 = int(round(X - n / 2)), int(round(Y)); [put(x0 + q, y0 + (1 if 0 < q < n - 1 else 0), D) for q in range(n)]; continue
            if alm and e.get('soft') and K < 2:      # the fighters: placed pixel by pixel. Lash line, a darker rim, the colour, a light lower edge, one white glint
                sh = tuple(int(c * .56) for c in col); hi = tuple(int(c + (q - c) * .42) for c, q in zip(col, (255, 255, 225))); pat = ('.DDDDDD.', 'DddWWddD', '.dcWWcc.', '..chhc..') if near else ('.DDDD.', 'DdWWdD', '.cWWc.', '..hc..')
                if K > 1.2: pat = ('..DDDDDDDD..', '.DDdddddddD.', 'DDddWWPPddDD', '.DccWWPPccc.', '..ccccccch..', '....hhhh....') if near else ('.DDDDDDD.', 'DDdddddDD', 'DddWWPPdD', '.ccWWPPc.', '..cccch..', '...hhh...')      # the portraits
                w, h = len(pat[0]), len(pat); x0, y0 = int(round(X - w / 2)), int(round(Y - h * .6)); pal = dict(P=(26, 18, 26), D=D, d=sh, c=col, h=hi, W=(255, 255, 255))
                for j, row in enumerate(pat):
                    for i, q in enumerate(row):
                        if q == 'W' and i != row.index('W') and K < 1.2: q = pat[j][i + 1]
                        if q != '.': put(x0 + i, y0 + j, pal[q])
            elif alm:      # horizontal almond in one flat colour with a white dot; dark upper lid, softer lower lid
                w, h = max(6, int(round((8.0 if near else 6.2) * K))), max(4, int(round(e.get('ah', 5.2) * K))); x0, y0 = int(round(X - w / 2)), int(round(Y - h / 2)); lo = tuple((a + 2 * q) // 3 for a, q in zip(col, D)); sl = (1 if near else -1) * (.9 if mad > 0 else -.5) * K
                def dyc(i): return int(round(sl * ((i + .5) / w - .5)))
                def ins(i, j): u = (i + .5 - w / 2) / (w / 2); v = (j + .5 - h / 2) / (h / 2); return abs(u) < 1 and abs(v) <= (1 - abs(u) ** 2.4) * (1.02 if v < 0 else .98)
                dot = max(1, int(round(1.25 * K))); cx, cy = int(round(w * .5 - dot * .5)), 1
                for j in range(h):
                    for i in range(w):
                        if not ins(i, j): continue
                        up = not ins(i, j - 1); dn = not ins(i, j + 1); put(x0 + i, y0 + j + dyc(i), D if up else lo if dn and not e.get('soft') else e.get('dotc', (255, 255, 255)) if cx <= i < cx + dot and cy <= j < cy + max(dot, int(round(1.6 * K))) else col)
                    
            else:
                w, h = (5.0 if near else 4.2) * K, e.get('h', 8.0) * K; x0, y0 = int(round(X - w / 2)), int(round(Y - h / 2)); w, h = max(3, int(round(w))), max(4, int(round(h)))
                def ins(i, j): return ((i + .5 - w / 2) / (w / 2)) ** 2 + ((j + .5 - h / 2) / (h / 2)) ** 2 <= 1.08
                dot = max(1, int(round(1.0 * K))); dh = max(1, int(round(1.8 * K))); cx, cy = (w - dot) // 2, (h - dh) // 2
                for j in range(h):
                    for i in range(w):
                        if not ins(i, j): continue
                        rim = not (ins(i - 1, j) and ins(i + 1, j) and ins(i, j - 1) and ins(i, j + 1)); c = D if rim or kind == 'socket' else (236, 234, 244)
                        if cx <= i < cx + dot and cy <= j < cy + dh: c = col if kind == 'socket' else (40, 34, 44)
                        put(x0 + i, y0 + j, c)
                if kind == 'socket':
                    for j in range(-1, 2):
                        for i in range(-1, 2):
                            if abs(i) + abs(j) < 2: put(x0 + w // 2 + i, y0 + h // 2 + j, col)
            bw = e.get('brow')
            if bw:
                bc = tuple(int(bw[i:i + 2], 16) for i in (1, 3, 5)); n = w + 1; ang = max(g('angry'), e.get('mad', 0))
                for i in range(n):
                    t = i / (n - 1); dy = (t if near else 1 - t) * 3 * K * ang if ang > 0 else (abs(t - .5) * 1.4 - (0 if ang == 0 else (t if near else 1 - t) * 2)) * K
                    for q in range(max(1, int(round(K))) + (alm and bool(e.get('soft')) and st['id'] != 'jane' and .2 < (t if near else 1 - t) < .95)): put(x0 + i - (0 if near else 1), y0 - int(round((3.4 if alm else 3) * K)) + int(round(dy)) + q, bc)
    def planes(b):
        """painted light and shadow planes that make the small face read: under the cheekbones, beside and under the nose, under the lower lip"""
        F = getattr(b, 'F', None); st = b.st
        if F is None: return
        HS = st.get('hs', 1.0); fg = b.face_groups; sm = b.m.l[b.m('skin')]; from core import shade_ramp
        R = [tuple(int(q[i:i + 2], 16) for i in (1, 3, 5)) for q in sm['ramp']] if 'ramp' in sm else [tuple(q) for q in shade_ramp(sm['c'])]
        def f(img, mat, grp, dep, fr, ink):
            def step(pts, d, grps=fg):
                P = [fr(b.hl(*(v * HS for v in q)))[:2] for q in pts]; xs, ys = [p[0] for p in P], [p[1] for p in P]
                for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
                    for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
                        if not (0 <= y < img.shape[0] and 0 <= x < img.shape[1]) or grp[y, x] not in grps or ink[y, x]: continue
                        c = 0; n = len(P)
                        for i in range(n):      # even-odd point in polygon
                            (ax_, ay_), (bx, by) = P[i], P[(i + 1) % n]
                            if (ay_ > y + .5) != (by > y + .5) and x + .5 < (bx - ax_) * (y + .5 - ay_) / (by - ay_) + ax_: c ^= 1
                        if c:
                            t = tuple(int(v) for v in img[y, x, :3])
                            if t in R: img[y, x, :3] = R[min(R.index(t), 1) if d < 0 else max(R.index(t), 3)]
            ng = getattr(b, 'nose_g', None)
            if ng:      # soft outline around the nose instead of a black one
                for y, x in zip(*np.where(ink & np.isin(grp, fg))):
                    if (grp[max(0, y - 1):y + 2, max(0, x - 1):x + 2] == ng).any() and mat[y, x] == b.m('skin'): img[y, x, :3] = R[0]
            if F.get('carve'):      # one tone darker in the dip under each cheekbone and along the underside of the jaw, one lighter on the bone itself. Small, so the face stays a clean one
                c = F['carve']
                for z in (-1, 1): d_ = F.get('dip', 1); (step([(8.0, -6.9, z * 12.0), (12.9, -7.2, z * 8.4), (10.2, -7.6 - 3.0 * d_, z * 8.6)], -1) if d_ else None); step([(10.4, -2.7, z * 10.4), (13.4, -3.3, z * 7.6), (12.8, -5.0, z * 7.4), (9.8, -4.9, z * 10.4)], 1)
                step([(9.0, -15.4, -5.0), (12.6, -14.2, -2.2), (12.6, -14.2, 2.2), (9.0, -15.4, 5.0), (9.0, -17.0, 0)], -1); return
            g = F['gaunt']; ck = F.get('hollow', 1) if not st['id'].startswith(('jracula', 'vampire')) else 0      # (on white skin the hollow of a cheek is a hard-edged patch)
            for z in (-1, 1):
                if F.get('hl', 1) == 0: continue
                step([(9, -7.0, z * 11.6), (13.2, -8.4, z * 5.6), (11.6, -12.0 - g, z * 5.2), (6, -10.5 - g, z * 10)] if ck == 1 else [(7, -7.6, z * 12.4), (12.0, -8.6, z * 7), (9.6, -11.2, z * 7.6), (5, -10.4, z * 10.8)], -1) if ck else None
                step([(11.5, -4.0, z * 9.6), (14.0, -4.8, z * 6.6), (13.4, -6.4, z * 6.6), (10.6, -6.2, z * 10)], 1)
            if F.get('lip', 1): step([(13.6, -12.8, -2.6), (13.6, -12.8, 2.6), (12.8, -14.0, 2.0), (12.8, -14.0, -2.0)], -1)
        b.s.decals.append(f); b.s.px.append(f)
    def paint_face(b):
        import faces
        if 'face_planes' not in b.st: b.planes()
        st, g = b.st, b.g; fg = b.face_groups; mo = max(g('mouth'), st.get('mouth0', 0))
        def face(img, mat, grp, dep, fr, ink, eyes=True):
            def put(x, y, c, a=1):
                if 0 <= y < img.shape[0] and 0 <= x < img.shape[1] and grp[y, x] in fg: img[y, x, :3] = c if a >= 1 else [int(v * a + u * (1 - a)) for v, u in zip(c, img[y, x, :3])]
            if st.get('portrait'): faces.sculpt(b, img, mat, grp, fr, ink)
            if faces.of(b): faces.nose(b, fr, put)
            if eyes and faces.tall(b): faces.eyes(b, fr, put)
            elif st.get('eyes') is not None and eyes: b.eyes(img, grp, fr, put)
            mk = st.get('mouthk', 'human')
            if mk is None: return
            K = b.k * st.get('hs', 1.0); X, Y, _ = fr(b.surf(st.get('myaw', 1), st.get('mpit', -37))) if 'mouthat' not in st else fr(b.hl(*st['mouthat'])); X, Y = int(round(X)), int(round(Y)); hw = int(round(st.get('mw', 2) * K)); D = (58, 20, 26)
            if st.get('grin'):      # Jracula, thirsty: all teeth, the corners pulled right up. Opens into a snarl
                big = st['grin'] > 1; w = int(round((4.8 if big else 2.7) * K)); h = int(round((2.7 + 3.2 * max(0, mo - .12) if big else 1.6 + 2.4 * max(0, mo - .3)) * K)); Y -= int(round(1.0 * K)); LP = (84, 14, 26); X -= int(round(.4 * K))
                for i in range(-w, w + 1):
                    t = abs(i) / w; up = int(round((2.7 if big else 1.3) * K * t ** 2)); hh = max(1, int(round(h * (1 - t ** 2.6)))) if t < .99 else 0; put(X + i, Y - up - 1, LP); put(X + i, Y - up + hh, LP)
                    for j in range(hh):
                        fang = abs(abs(i) - round(w * .55)) < .6; tooth = j < max(2, round(1.2 * K)) and (j == 0 or i % 2 == 0 or h < 5) or fang and j < max(3, round(2.6 * K)) or h > 5 and j >= hh - max(1, round(.6 * K)) and t < .75; put(X + i, Y - up + j, (255, 252, 242) if tooth else (120, 14, 26) if j > hh * .5 else (52, 8, 16))
                if st['grin'] > 1:      # and somebody else's blood on his chin
                    for i, L_ in ((-w + 1, 2), (0, 3), (w - 2, 1)):
                        for j in range(int(round(L_ * K))): put(X + i, Y + h + j, (196, 18, 34))
                return
            if faces.mouth(b, fr, put, mo): pass
            elif g('smug'):      # one corner of the mouth goes up
                for i in range(-hw, hw + 3): put(X + i, Y + 1 - (2 if i >= hw + 2 else 1 if i >= hw or i == -hw else 0), st.get('lip', (150, 66, 58)))
            elif mo < .15:
                for i in range(-hw, hw + 1): put(X + i, Y + (0 if abs(i) >= hw - .5 else 1), st.get('lip', (150, 66, 58)))
            else:
                h = int(round((2 + mo * 3.4) * K))
                for j in range(h):
                    for i in range(-hw, hw + 1):
                        if ((i) / (hw + .6)) ** 2 + ((j + .5 - h / 2) / (h / 2 + .1)) ** 2 > 1.05: continue
                        put(X + i, Y - 1 + j, (200, 84, 88) if j >= h - max(1, h // 3) and h > 3 else D)
                for i in range(-hw + 1, hw):
                    if st.get('teeth') and i % 2 == 0: put(X + i, Y - 1 + (0 if abs(i) > 0 else 1), (250, 246, 228))
                    elif not st.get('teeth') and h > 4: put(X + i, Y - 1 + (0 if abs(i) < hw - .5 else 1), (252, 248, 240))
            if st.get('fangs') and not faces.of(b):
                for i in (-hw, hw):
                    for q in range(max(2, int(round(2 * K)))): put(X + i, Y + 1 + q, (255, 252, 240))
            for (yaw, pit, pts, c) in st.get('marks', []):
                x, y, _ = fr(b.surf(yaw, pit)); 
                for i, j in pts: put(int(round(x + i * K)), int(round(y + j * K)), c)
        import hdface; soft = (st.get('eyes') or {}).get('soft') or faces.tall(b); b.s.decals.append(face)
        if not soft and st.get('eyes') is not None: b.s.hd.append(lambda z: hdface.eyes(b, z))
        b.s.px.append(lambda *a: face(*a, eyes=bool(soft)))

def layer(b, W=360, H=300, ax=170, ay=230):
    """Which arm is in front of what, settled on the finished pose: the near arm always passes in front of the head and body, the far arm stays behind the body
    unless its hand really reaches across. Only depth changes, so no pose moves in the picture."""
    s = b.s
    if b.k > 1.15: W, H, ax, ay = (620, 520, 300, 400) if b.k > 1.6 else (460, 380, 220, 280)
    near = set(range(b.arm_g[-1], min([b.hand_g[q].start for q in b.hand_g] or [b.head_from]))) | set(b.hand_g.get(-1, ())); far = set(range(b.arm_g[1], b.arm_g[-1])) | set(b.hand_g.get(1, ()))
    head = set(range(b.head_from, b.head_to + 1)); pad = getattr(b, 'pad_g', set()); body = (set(range(1, b.arm_g[1])) | getattr(b, 'over_body', set())) - pad; Y, X = np.mgrid[0:H, 0:W]
    def off(sd, r): q = s.pt(b.arm[sd][0]); return np.hypot(X + .5 - ax - q[0], ay - Y - .5 - q[1]) > r * s.S      # the shoulder itself may sit under a hood, beard or pad
    ar = b.st.get('ar', 4.7); D = lambda g: s.depth(g, W, H, ax, ay)
    with np.errstate(invalid='ignore'):
        dn = D(near); dh = D(set(b.hand_g.get(-1, ()))); bz = 0
        for g, r in ((head, ar * 1.5), (body, ar * 2.4)) + (((set(b.hand_g.get(1, ())), 0),) if b.gun else ()):      # the trigger hand closes around the near side of a gun
            dg = D(g); v = np.concatenate([(dn - dg)[off(-1, r) & ~np.isnan(dn)], (dh - dg)[~np.isnan(dh)]]); v = v[~np.isnan(v)]      # the hand itself is never hidden, however close to the shoulder it is
            if v.size and v.max() > 0: bz = max(bz, float(v.max()) + 1.5)
        if bz: s.shift(near, -bz)
        if pad:      # a shoulder guard lies on top of the arm it protects
            v = D(pad) - D(near - set(b.hand_g.get(-1, ()))); v = v[~np.isnan(v)]
            if v.size and v.max() > -1: s.shift(pad, -float(v.max()) - 1.5)
        b.bias = [bz, 0]
        if not b.cross:
            df = D(far); v = (D(body) - df)[off(1, ar * 1.2)]; v = v[~np.isnan(v)]
            if v.size and v.max() > 0: b.bias[1] = float(v.max()) + 1.5; s.shift(far, b.bias[1])

NECK = dict(baron=7, clown=0, jester=0, doll2=0)      # how much longer the neck is than the head's own size asks for, so that a chin does not sit on the chest (everybody else: 4). The Baron's long jaw needs more; doll2's head floats
def neckup(st): return st.get('hup', 0) + NECK.get(st['id'], 4)
def leg_(hip, an, F, H, l, pole, p):
    """a leg within what a hip, a knee and an ankle allow: the thigh does not go back past the hip's reach, the heel comes up before the ankle gives"""
    r = np.linalg.norm(an - hip); an = hip + (an - hip) * (.50 * l / r) if r < .50 * l else an      # (a heel never goes through the thigh)
    for _ in range(24):
        kn, e = ik(hip, an, l, l, pole); d = H.T @ norm(e - hip); n = np.array([-d[1], d[0]]); q = H.T @ (kn - (hip + e) / 2)
        if q[:2] @ n < -.05 * np.linalg.norm(q): kn, e = ik(hip, an, l, l, H @ V(n[0], n[1], pole[2]))      # the knee always folds forwards, also with the leg up high
        t = H.T @ norm(kn - hip)
        if not (t[0] < 0 and math.degrees(math.atan2(-t[0], -t[1])) > 60): break
        an = an + V(.10 * (hip[0] - an[0]) + .3, 0, 0)
    for _ in range(4):
        s = norm(kn - e); al = math.degrees(math.acos(max(-1, min(1, float(F[:, 0] @ s))))); u = 46 - al if al < 46 else 158 - al if al > 158 else 0
        if abs(u) < 1: break
        F = F @ rz(-u)
        if u > 0 and an[1] < 12: an = an + V(0, 8 * math.sin(math.radians(u)), 0); kn, e = ik(hip, an, l, l, pole)      # (he stands on the ball of that foot)
    return kn, e, F
def humanoid(st, p):
    import heads, outfits
    b = Body(st, p); s, m, g = b.s, b.m, b.g; lg_ = st.get('leg', 1.0); up_ = 37 * (lg_ - 1) if 'rot' not in p else 0; pel = b.pel = V(g('px'), 37 + up_ + g('py'), 0); T = b.T = ry(g('twist')) @ rz(-g('lean')); H_ = b.H = ry(g('hip')); tl = b.tl = lambda *a: pel + T @ V(*a)
    sw = st.get('sw', 10.6); bk = st.get('bulk', 1.0); lr = st.get('lr', 6.0); ar = st.get('ar', 4.7); bones = st.get('bones'); neck = tl(1, 23, 0)
    # ---- legs
    b.knees = []; b.ank = []
    b.leg_g = {}; b.leg = {}
    for side, ft in ((-1, p['fn']), (1, p['ff'])):
        b.leg_g[side] = s.g + 1; hip = pel + H_ @ V(0, -1, side * 5.2 * bk); an = V(*ft[:3]) + V(0, 6, side * (bk - 1) * 6); F = ry(-side * 12) @ rz(ft[3] if len(ft) > 3 else 0); knee, an, F = leg_(hip, an, F, H_, 16 * lg_, V(1, .1, side * .22), p); b.knees.append(knee); b.ank.append(an); b.leg[side] = (hip, knee, an, F)
        if bones:
            s.group(.8); s.cone(m('skin'), hip, knee, 2.4, 2.0); s.ell(m('skin'), knee, (3.6, 3.4, 3.6)); s.cone(m('skin'), knee, an, 2.1, 1.9); s.ell(m('skin'), an, (2.8, 2.8, 2.8)); s.group(.8); s.ell(m('skin'), an + F @ V(4.5, -3.6, 0), (7, 2.4, 3.6), F); continue
        if st.get('apart'): outfits.gaplegs(b, side, hip, knee, an, F, norm(knee - an), lr); continue
        lm = m(st.get('legmat', 'pants')); bare = st.get('barelegs'); s.group(1.5); s.cone(lm, hip, knee, lr, lr * .78); s.cone(lm if not bare else m('skin'), knee, an, lr * .78, lr * .62)
        ld = norm(knee - an)
        if st.get('paws'):
            fm = m(st['paws']); s.group(1.4); s.cone(fm, knee, an, lr * .85, lr * .7); s.ell(fm, an + F @ V(4.6, -2.6, 0), (8.4, 3.8, 5.2), F); s.group()
            for q in (-1, 0, 1): a = an + F @ V(11.4, -3.6, q * 3); s.cone(m('claw'), a, a + F @ V(4.6, -1.8, 0), 1.3, .3)
            if st.get('longpants'):      # trousers down the shin, split along the hem by the bigger legs inside them
                hem = knee + (an - knee) * .60; s.group(1.2); s.cone(lm, knee, hem, lr * 1.0, lr * .98); w1 = norm(np.cross(ld, V(0, 0, 1))); w2 = np.cross(ld, w1); s.group(.4)
                for q in range(8): a0, a1 = q * math.pi / 4, (q + 1) * math.pi / 4; e0, e1 = [hem + (w1 * math.cos(a_) + w2 * math.sin(a_)) * lr * .98 for a_ in (a0, a1)]; s.tri(lm, e0, e1, (e0 + e1) / 2 - ld * (4.4 + 1.6 * (q % 3)), .6)
            continue
        bm = m('boot'); mid = an + (knee - an) * st.get('booth', .62); s.group(1.6); s.cone(bm, mid, an, lr * .85, lr * .75); s.ell(bm, an + F @ V(-.6, -2, 0), (5.2, 4.2, 4.6), F); s.ell(bm, an + F @ V(5.6, -2.9, 0), (7.0, 3.5, 4.7), F)
        s.group(); s.cone(m(st.get('cuffmat', 'boot')), mid - ld * 1.0, mid + ld * 1.4, lr * .98, lr); s.group(); s.box(m('sole'), an + F @ V(3.2, -5.3, 0), (8.6, .9, 4.5), F, .8)
    # ---- body
    b.body_g = s.g + 1
    if bones: outfits.ribcage(b)
    else:
        tm = m(st.get('topmat', 'top')); hem = m(st.get('hemmat', st.get('topmat', 'top'))); s.group(3); s.ell(tm, tl(0, 15.5, 0), (7.4 * bk ** .7, 9.5, 9.8 * bk), T); wa = st.get('waist', 1.0); s.ell(tm, tl(0, 5, 0), (6.6 * bk ** .7 * wa, 8, 8 * bk ** .8 * wa), T)
        if st.get('skirt', True): s.cone(hem, tl(0, 2, 0), pel + H_ @ V(0, -5, 0), 7.6 * bk ** .6, 8.6 * bk ** .6)
        else: s.ell(m(st.get('legmat', 'pants')), pel + H_ @ V(0, 0, 0), (7 * bk ** .6, 6, 8.6 * bk ** .8), H_)
        if 'belt' in st['c']: s.group(); s.ell(m('belt'), tl(0, 3.4, 0), (8.2 * bk ** .7, 2.1, 9.3 * bk ** .85), T); s.group(); s.box(m(st.get('buckle', 'gold')), tl(8.2 * bk ** .7, 3.4, 0), (1.0, 2.3, 2.6), T, .6)
    if g('hunch'): s.group(3); s.ell(m(st.get('topmat', 'top')), tl(-5.0, 19.5, 0), (7.6 * g('hunch'), 7.4, 9.6), T); s.ell(m(st.get('topmat', 'top')), tl(-4.6, 12.5, 0), (6.6 * g('hunch'), 7.0, 8.4), T)      # a bent back
    for f in st.get('outfit', []): getattr(outfits, f)(b)
    # ---- arms
    sh = lambda sd: tl(0, 20.5, sd * sw); ex = (sw - 10.6); wt = p.get('weapon', st.get('weapon')); two = p.get('two'); v = norm(V(*p.get('sd', st.get('sd', (.7, .62, .12))))); hfT, hnT = V(*p['hf']), V(*p.get('hn', p['hf'])); hfT[2] += ex; hnT[2] -= ex; hfT[1] += up_; hnT[1] += up_
    U, L_ = st.get('ua', 13), st.get('fa', 12.5); bowd = p.get('bow')
    # Keep hands and elbows readable: the head is bigger than the arms are long, so anything raised is moved out to the head's outline (arms stretch a little),
    # and anything crossing the chest or beard is brought forward, in front of it.
    hs0 = st.get('hs', 1.0); hc0 = neck + V(1.2 + st.get('hfwd', 0), 14.5 * hs0 + neckup(st), 0) + V(g('hx'), g('hyy'), 0); Mv = s.V0 @ s.GR; cH = Mv @ hc0; RH = st.get('hclear', 19) * hs0; cT = Mv @ tl(0, 14, 0); FD = 13 * bk + (9 if st.get('beard3') else 0)
    crossf = bool(two) or p['hf'][2] < 9
    def clear(q, sd, pad):
        if p.get('noclear') or p.get('rot'): return q, False
        w = Mv @ q; dx, dy = w[0] - cH[0], w[1] - cH[1]; r = math.hypot(dx, dy); moved = False
        if dy > -13 * hs0 and r < RH + pad:
            if r < 5: dx, dy, r = sd * .8, .6, 1.0
            lim = .42 if pad > 3 else .86      # hands stay on their own side of the head, elbows further out still
            if sd * dx < lim * r: dx, dy = sd * lim * r, math.copysign(math.sqrt(1 - lim * lim) * r, dy)
            k_ = (RH + pad) / r; w[0], w[1] = cH[0] + dx * k_, cH[1] + dy * k_; moved = True
        elif (sd < 0 or crossf) and not p.get('nochest') and dy <= -13 * hs0 and abs(w[0] - cT[0]) < 11 * bk and w[1] > cT[1] - 22: w[2] = min(w[2], cT[2] - FD)
        return Mv.T @ w, moved
    b.gun = bool(two and wt in ('rifle', 'xbow') and not p.get('club'))
    # ---- arms: the bones never stretch by more than STR, and the elbow always folds the human way round
    STR = 1.06; REACH = (U + L_) * STR * .98
    def elbow_dir(sd, a, h):
        """an elbow points straight back when the arm hangs, down when it reaches forward, up when it swings behind and forward when it is raised; always a little outwards"""
        d = T.T @ (h - a); d = d / (np.linalg.norm(d) + 1e-6); return T @ V(d[1] - .10, -d[0] - .18, sd * (.30 + .55 * max(0, d[1])))
    def bend(sd, h):
        """the elbow turns round the line from shoulder to hand if that spares the shoulder"""
        a = sh(sd); r_ = np.linalg.norm(h - a); m_ = .29 * (U + L_); h = a + (norm(h - a) if r_ > 1 else T @ V(1, 0, 0)) * m_ if r_ < m_ else h; q = elbow_dir(sd, a, h); e, h_ = ik(a, h, U * STR, L_ * STR, q); s0 = strain(sd, a, e)[0]
        if s0 < .03 or p.get('anyarm'): return e, h_
        x = norm(h_ - a); best = (s0, e, h_)
        for g_ in (12, 24, 36, 50, 65, 80):
            for sg in (1, -1): c_, s_ = math.cos(math.radians(g_)), math.sin(math.radians(g_) * sg); q2 = q * c_ + np.cross(x, q) * s_ + x * (x @ q) * (1 - c_); e2, h2 = ik(a, h, U * STR, L_ * STR, q2); k = strain(sd, a, e2)[0] + g_ * .0012; best = (k, e2, h2) if k < best[0] - 1e-6 else best
        return best[1], best[2]
    def reach(sd, T_):
        """hand target -> (elbow, hand). A raised hand goes to the nearest reachable place beside the head instead of through it"""
        t_, mv = clear(T_, sd, 4); a = sh(sd); R_ = REACH - .3
        if np.linalg.norm(t_ - a) > R_ or mv:
            n = np.arange(700) + .5; ph = np.arccos(1 - 2 * n / 700); th = math.pi * (1 + 5 ** .5) * n; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); C = np.concatenate([a + D * R_, a + D * R_ * .86, a + D * R_ * .7]); W_ = C @ Mv.T; dy = W_[:, 1] - cH[1]; far_ = np.hypot(W_[:, 0] - cH[0], dy); hide = np.where(dy > -13 * hs0, np.maximum(0, RH + (3 if sd > 0 else 1) - far_), 0) if not (p.get('noclear') or p.get('rot')) else 0
            cost = np.linalg.norm(C - t_, axis=1) + 1.6 * hide + .25 * np.maximum(0, -sd * ((C - a) @ (T @ LF)) - 8); t_ = C[np.argmin(cost)]
        return joint(sd, *bend(sd, t_))
    def strain(sd, a, el):
        """how far an upper arm is beyond what a shoulder allows: lifted behind the back, or pushed in through the ribs"""
        u = (np.atleast_2d(el) - a) @ T; u = u / (np.linalg.norm(u, axis=1, keepdims=True) + 1e-6); x, y, z = u[:, 0], u[:, 1], u[:, 2] * sd
        lim = -.42 - .30 * np.clip(z - .45, 0, .5) / .5; return np.maximum(0, lim - x) * np.clip((y + .66) / .14, 0, 1) + np.maximum(0, -.24 - z) * np.clip((.42 - x) / .2, 0, 1)
    def joint(sd, el, h):
        """an arm no shoulder could hold like that goes to the nearest place where one could"""
        if p.get('anyarm'): return el, h
        a = sh(sd); s0 = strain(sd, a, el)[0]
        if s0 < .03: return el, h
        best = None; n = np.arange(420) + .5; ph = np.arccos(1 - 2 * n / 420); th = math.pi * (1 + 5 ** .5) * n; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); r0 = min(np.linalg.norm(h - a), REACH - .5); c = h
        for step in (14., 5., 1.8, .6):      # coarse to fine, so that the arm does not jump from picture to picture
            for q in np.concatenate([[c], c + D[::6] * step, c + D[3::6] * step * .5]) if step < 14 else np.concatenate([a + D * r0, a + D[::2] * r0 * .8]):
                L = np.linalg.norm(q - a)
                if L > REACH - .3 or L < 2: continue
                e_, h_ = bend(sd, q); w = Mv @ h_; hid = max(0, RH + 2 - math.hypot(w[0] - cH[0], w[1] - cH[1])) if w[1] - cH[1] > -13 * hs0 and not p.get('rot') else 0; k = np.linalg.norm(h_ - h) + 160 * strain(sd, a, e_)[0] + 1.6 * hid
                if best is None or k < best[0]: best = (k, e_, h_)
            if best is None: return el, h
            c = best[2]
        return best[1], best[2]
    if two and wt:
        gun = wt in ('rifle', 'xbow') and not p.get('club'); g2 = -7 if p.get('club') else p.get('g2', st.get('g2', -8)); sd_ = np.cross(v, LF); under = -(sd_ if sd_[1] > 0 else -sd_) * 1.6 if gun else V(0, 0, 0)      # on a gun the trigger hand wraps the grip from below
        if not (p.get('noclear') or p.get('rot')): hfT = clear(hfT, 1, 4)[0]
        k_ = v * g2 + under; d1 = d2_ = V(1, 0, 0)
        for _ in range(24):      # slide the weapon until both hands can hold it with normal arms
            for sd, o_, dd in ((1, V(0, 0, 0), None), (-1, k_, None)):
                a = sh(sd); w_ = hfT + d1 * 3.2 * (sd < 0) + o_ - (d2_ * 3.2 if sd < 0 else 0); q = w_ - a; L0 = np.linalg.norm(q)
                if L0 > REACH - .3: hfT = hfT - q * (1 - (REACH - .3) / L0)
            far, hf = bend(1, hfT); d1 = norm(hf - far); hnT = hf + d1 * 3.2 + k_ - d2_ * 3.2; near, hn = bend(-1, hnT); d2_ = norm(hn - near)
    else:
        far, hf = reach(1, hfT); d1 = norm(hf - far); near, hn = reach(-1, hnT)
    b.ul = (U, L_)
    sm = m(st.get('sleeve', 'top')); fm = m(st.get('fore', st.get('sleeve', 'top')))
    b.arm = {}
    for sd, el, h in ((1, far, hf), (-1, near, hn)):
        a = sh(sd); d = norm(h - el); b.arm_g = getattr(b, 'arm_g', {}); b.arm_g[sd] = s.g + 1; b.arm[sd] = (a, el, h, d)
        if st.get('nohand'): continue
        if bones: s.group(.8); s.ell(m('skin'), a, (3.4, 3.4, 3.4)); s.cone(m('skin'), a, el, 2.1, 1.8); s.ell(m('skin'), el, (3.0, 3.0, 3.0)); s.cone(m('skin'), el, h, 1.9, 1.7); continue
        s.group(1.6); s.ell(sm, a, (ar * 1.1, ar * 1.1, ar * 1.06)); s.cone(sm, a, el, ar, ar * .87); s.cone(fm, el, h - d * (3 if 'bracer' in st['c'] else 0), ar * .87, ar * .72)
        if st.get('shortsleeve'): s.group(); s.cone(m('top'), a, a + (el - a) * .55, ar * 1.22, ar * 1.2)
        if st.get('wide'): s.group(1); s.cone(sm, el, h - d * 1.5, ar * .95, ar * 1.5); s.group(); s.ring(m('trimm'), h - d * 1.2, d, ar * 1.7, 2.0)
        if st.get('armfur'): outfits.armfur(b, sd, a, el, h)
        if st.get('armpad'): outfits.armpad(b, sd, a, el)
        if st.get('armcap'): outfits.armcap(b, sd, a, el)
        if st.get('armhole'): outfits.armhole(b, sd, a, el)
        if st.get('pauldron') and sd == -1: outfits.pauldron(b, a, el)
        if st.get('arm') == 'jktarm': import newcast2; newcast2.jktarm(b, sd, a, el)
        elif st.get('arm'): import skins; skins.ARMS[st['arm']](b, sd, a, el)      # the other look of some fighters
        if st.get('muscarm'):      # a boxer's arm: round deltoid, biceps and a forearm that swells below the elbow, all one smooth shape
            up = norm(el - a); fr_ = norm(d - up * (d @ up) + V(.05, .02, 0)); sk = m('skin'); L1 = np.linalg.norm(el - a); L2 = np.linalg.norm(h - el); s.ell(sk, a + up * L1 * .14, (ar * 1.26, ar * 1.22, ar * 1.24)); s.ell(sk, a + up * L1 * .60 + fr_ * ar * .30, (L1 * .34, ar * 1.0, ar * 1.02), frame_from(up, fr_)); s.ell(sk, el + d * L2 * .28, (L2 * .32, ar * 1.02, ar * 1.0), frame_from(d, fr_))
        if st.get('giantarm'):      # biceps, triceps and a forearm like a club
            up = norm(el - a); fr_ = norm(d - up * (d @ up) + 1e-3); sk = m('skin'); L1 = np.linalg.norm(el - a); L2 = np.linalg.norm(h - el); s.ell(sk, a + up * L1 * .52 + fr_ * ar * .42, (L1 * .36, ar * .92, ar * .98), frame_from(up, fr_)); s.ell(sk, a + up * L1 * .5 - fr_ * ar * .38, (L1 * .40, ar * .84, ar * .94), frame_from(up, fr_)); s.ell(sk, el + d * L2 * .30, (L2 * .40, ar * 1.08, ar * 1.06), frame_from(d, fr_))
        if st.get('armdress'): import detail, newcast; getattr(detail if hasattr(detail, st['armdress']) else newcast, st['armdress'])(b, sd)      # what the two giants wear or grow on their arms
        if 'bracer' in st['c']: s.group(); s.cone(m('bracer'), el + d * 4.6, h - d * 1.0, ar * .94, ar * .8); s.group(); s.cone(m('trim'), h - d * 1.4, h - d * .6, ar * .87)
        if 'wrist' in st['c']: outfits.wristband(b, el, h, d)
        if st.get('rune') and sd == -1:      # the gauntlet: riveted iron with runes burning through it
            s.group(); s.cone(m('gaunt'), el + d * 1.5, h - d * .4, ar * 1.12, ar * .98); gg = s.g; ax_ = d; o_ = el
            def runes(P, N, o_=o_, ax_=ax_): t = (P - o_) @ ax_; r_ = P - o_ - t[:, None] * ax_; a_ = np.arctan2(r_[:, 1], r_[:, 2] * 1.0 + r_[:, 0] * .4); z_ = np.abs(np.mod(t * .5 + .25 * np.sign(np.sin(a_ * 5)), 2.0) - 1); return np.where((t > 2.5) & (t < 10.5) & ((np.abs(np.sin(a_ * 2.5 + .5)) < .24) | (z_ < .20)), m('mystic'), 0)
            s.tex.append(((gg,), runes)); s.group(); s.ring(m('brass'), el + d * 2.0, d, ar * 1.25, 1.3); s.group(); s.ring(m('brass'), h - d * .8, d, ar * 1.12, 1.2); s.under.append(disc([(15, (90, 200, 255, 30)), (10, (120, 220, 255, 46))], (el + h) / 2))
    gh = s.g + 1; b.hand_g = {}; cross = bool(two) or p['hf'][2] < 9 or bowd is not None      # hands + what they hold. cross = the far hand really reaches across the front of the body
    if bowd is not None:
        aim = norm(hf - sh(1) * .5 - sh(-1) * .5) if p.get('aim') is None else norm(V(*p['aim'])); c = b.hand(hf, d1, norm(LF * .8 + UP * .5), UP); gn = s.g + 1; d2 = norm(hn - near); b.hm = 'gaunt' if st.get('rune') else None; cn = b.hand(hn, d2, norm(-LF + UP * .35)); b.hand_g[-1] = range(gn, s.g + 1); b.bow(c, cn + d2 * 3, norm(aim), bowd, p.get('arrow'))
    else:
        c = b.hand(hf, d1, norm(LF * .8 + UP * .5 - d1 * .2) if abs(d1[1]) < .9 else LF, v if wt else norm(V(*p['fgrip'])) if p.get('fgrip') else None); b.seg = None
        if st.get('farfn'): getattr(outfits, st['farfn'])(b, c, d1)
        b.hand_g[1] = range(gh, s.g + 1)
        if wt:
            b.weapon(wt, c, v)
            if b.seg is None: L = dict(sword=st.get('blen', 63), rustsword=46, mysticsword=61, wizstaff=46, axe=44).get(wt, 30); b.seg = (c + v * L * .34 + UP * p.get('wtrail', 0), c + v * (L + 1))
        gn = s.g + 1; d2 = norm(hn - near); b.hm = 'gaunt' if st.get('rune') else None; cn = b.hand(hn, d2, norm(-LF + UP * .35), v if two and wt else getattr(outfits, st['neargrip'])(b, d2) if st.get('neargrip') and not p.get('nosword') and not p.get('rot') else None)
        if st.get('nearfn'): getattr(outfits, st['nearfn'])(b, cn, d2)
        if st.get('near') or p.get('near'): import newcast2; newcast2.nearhand(b, cn, d2)
        if p.get('nrock'): b.weapon('rock', cn, d2)
        if p.get('nbone'): import bosses; bosses.bone(b.s, b.m, cn + d2 * 3, norm(V(.25, 1, -.1) if p['hn'][0] > 0 else V(-.75, .65, -.1)), 1.0)
        if p.get('ngren'): b.weapon('gren', cn, d2)
        if p.get('nstar'): import juno; juno.star(s, m, cn + d2 * 5 + UP * 2, V(.25, .15, -1))
        if p.get('pray'):      # palms together, fingers up
            u = norm(V(.34, .94, 0)); o = (c + cn) / 2
            for q, mt_ in ((1, None), (-1, 'gaunt' if st.get('rune') else None)): s.group(.5); w_ = V(0, 0, q * 1.3); s.quad(m(mt_ or st.get('handmat', 'skin')), o + w_ - V(2.6, 0, 0), o + w_ + V(2.6, -.6, 0), o + w_ + u * 10 + V(1.6, 0, 0), o + w_ + u * 10 - V(1.4, 0, 0), 1.2)
        if p.get('seal'): import juno; juno.fingers(b, c + d1 * 1.0, d1); juno.fingers(b, cn + d2 * 1.0, d2)
        if p.get('nbolt'): b.weapon('thunder', cn, norm(V(*p['nbolt'])))
        if p.get('anchor') == 'hand': import newcast; a_ = norm(V(*p['av'])); newcast.anchor(s, m, cn - a_ * 5, frame_from(np.cross(-a_, LF), -a_), 1.12)
        if p.get('spark'): s.over.append(redspark(c + d1 * 5, p['spark'] * b.k, p.get('_i', 0)))
        if p.get('tk'): at_ = c + d1 * 6; s.under.append(disc([(20 * b.k, (232, 40, 92, 34)), (12 * b.k, (255, 90, 130, 62))], at_)); s.over.append(disc([(3.4 * b.k, (255, 120, 150, 150)), (1.8 * b.k, (255, 224, 232, 230))], at_))
        if p.get('bfire'): b.burst(cn + d2 * 7, p['bfire'] * 2.2, FW)
    b.cf, b.cn = c, cn
    if p.get('jbolt'): import newcast; newcast.fistbolt(b, cn, norm(V(*p['jbolt'])), int(p.get('ph', 0) * 1.25 + .5))
    if p.get('stab') and b.seg: import newcast; newcast.stabs(b, p['stab'])
    if bowd is None: b.hand_g[-1] = range(gn, s.g + 1)
    b.segs = [b.seg] if bowd is None and (wt or st.get('nearfn')) and b.seg else [q for sd_, q in ((1, (c - d1 * 9, c + d1 * 15)), (-1, (cn - d2 * 9, cn + d2 * 15))) if p.get('th', sd_) == sd_] if bowd is None else []
    if p.get('backaxe'): b.weapon('axe', tl(-14, -7, 2) if st.get('scepter') else tl(-13, 6, 2), T @ V(0, .86, -.5))
    if p.get('backrifle'): p['club'] = 1; b.weapon('rifle', tl(-11.5, 4, -5), T @ V(-.06, .86, .46)); b.seg = None
    if p.get('strand'):
        pts = [c + d1 * (3 + p['strand'] * 2.4 * q / 8) + V(0, math.sin(q * 1.1) * 2.2, 0) for q in range(9)]; s.group(.6); s.chain(m('skin'), pts, [2.2] * 8 + [1.4])
    if p.get('dropped'): d_ = p['drop']; b.p = dict(p, club=1, two=False); b.weapon(p['dropped'], V(*d_[:3]), norm(V(*d_[3:]))); b.p = p; b.seg = None; b.segs = []      # it has slipped out of his hand and lies on the ground in front of him
    b.head_from = s.g + 1
    # ---- head
    HR = b.HR = ry(g('hy', st.get('hyaw', 29))) @ rz(-g('nod')); hs = st.get('hs', 1.0); b.HRAD = tuple(q * hs for q in st.get('hrad', (15, 16.8, 14.4))); hc = b.hc = neck + V(1.2 + st.get('hfwd', 0), 14.5 * hs + neckup(st), 0) + V(g('hx'), g('hyy'), 0)
    import faces
    if faces.of(b) or st['id'].startswith(tuple(faces.FACES)): q_ = b.s.pt(hc); hc = b.hc = hc + b.s.GR.T @ b.s.V0.T @ V(round(q_[0]) - q_[0], round(q_[1]) - q_[1], 0) / b.s.S      # the head of a Fighter always sits on whole pixels: otherwise eyes, glasses and masks are rounded differently in every frame and wobble
    hl = b.hl = lambda *a: hc + HR @ V(*a)
    getattr(heads, st['head'])(b); b.head_to = s.g
    if getattr(b, 'after_head', None): b.after_head()
    b.paint_face()
    b.cross = cross; import finish; st.get('nohand') or (finish.body(b), layer(b))
    if p.get('box') or p.get('horse'): import newcast2; newcast2.after(b)
    # ---- effects
    if p.get('zf') or p.get('zn'): import newcast; newcast.sparks_on(b, int(p.get('ph', 0) * 1.25 + .5))
    if p.get('aura'):
        (col, r) = p['aura']; r = r * 2.0 * min(1.25, b.k); at = tl(0, 14, 0); s.under.append(disc([(r * 1.25, (*col, 34)), (r * .95, (*col, 58)), (r * .6, (*col, 84))], at))
    if p.get('orb'):
        r, col = p['orb']; col = (176, 90, 255) if st.get('staffgold') else col; at = getattr(b, 'tipw', c); s.under.append(disc([(r * 2.4, (*col, 50)), (r * 1.6, (*col, 90))], at)); s.over.append(disc([(r * .95, (*col, 255)), (r * .55, (255, 246, 214, 255))], at))
    if p.get('pipe'): b.pipe(hl(b.HRAD[0] - .5, -7.6, 0), norm(V(1, -.02 + .10 * (p.get('nod', 0) < 0), 0)))
    if p.get('mfire'):
        q = p['mfire']; at = hl(b.HRAD[0] + 1, -9.5, 1.5); s.over.append(disc([(5.4 * b.k * q, (255, 132, 36, 255)), (3.8 * b.k * q, (255, 206, 80, 255)), (2.0 * b.k, (255, 250, 215, 255))], at)); b.mouthw = at
    return b
