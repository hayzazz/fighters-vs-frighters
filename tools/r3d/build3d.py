"""Render the 3D cast into sprite strips. usage: python3 build3d.py [names...]   -> writes the labelled master sheets in art/fighters and art/enemies. Then run python3 tools/pack.py to put them in the game."""
import json, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); HEROES = ('john', 'jane', 'jones', 'jaggy', 'jerome', 'juno', 'jragon', 'jracula', 'jracula_mad', 'jracula_wild', 'john_gold', 'jane_gold', 'jane_gold_v', 'jacques_free', 'jacques_free_v', 'jacques', 'jupiter', 'jasper', 'jackson', 'jackson_ride', 'jasper_v', 'jackson_v', 'jackson_ride_v') + tuple(n for n in ('jacques_v', 'jupiter_v', 'john_gold_v', 'john_v', 'jane_v', 'jones_v', 'jaggy_v', 'jerome_v', 'juno_v', 'jragon_v', 'jracula_v', 'jracula_mad_v', 'jracula_wild_v'))
if not os.path.exists(os.path.join(HERE, 'sdf.so')): subprocess.check_call(['g++', '-O3', '-march=native', '-ffast-math', *(() if sys.platform == 'darwin' else ('-fopenmp',)), '-shared', '-fPIC', os.path.join(HERE, 'sdf.cpp'), '-o', os.path.join(HERE, 'sdf.so')])
os.environ.setdefault('OMP_NUM_THREADS', '1')
import styles as Y, moves, cast, attacks, sheets, skins
V_ = lambda *a: np.array(a, float)
import hd, finish
from core import norm, seq
def table():
    t = open(os.path.join(HERE, 'anims.json')).read(); return json.loads(t)
GOLDEN = dict(golden=1, trailc=((236, 150, 28), (255, 212, 84), (255, 250, 214)))      # John with his sword turned to gold: a set of pictures of its own
def style_for(name, anim, i):
    import knights
    if name == 'armour' and anim == 'death' and i > 1: k = min(1, (i - 1) / 5); return dict(knights.ARMOUR, c=dict(knights.ARMOUR['c'], **{q: tuple('#%02x%02x%02x' % tuple(int(int(c[j:j + 2], 16) * (1 - k) + z * k) for j, z in ((1, 14), (3, 17), (5, 26))) for c in knights.SPI) for q in ('spirit', 'top', 'pants')}))      # the blue goes out
    if name in knights.STYLES: return knights.STYLES[name]
    import carnival
    if name in carnival.STYLES: return carnival.style(name, anim, i)
    if name.startswith(('jasper', 'jackson')): import newcast2; return newcast2.style(name, anim, i)
    if name == 'john_gold_v': q = style_for('john_v', anim, i); return dict(q, golden=1, trailc=((20, 92, 232), (74, 184, 255), (226, 248, 255)), c=dict(q['c'], blaze=('#0c3aa8', '#1470ee', '#38b0ff', '#8cdcff', '#f0fcff')))      # the other look: magic blue
    if name.startswith('jane_gold'):      # Jane during her Ultimate: the whole rifle is gold, and magic blue in her other look
        q = style_for('jane' + name[9:], anim, i); blue = name.endswith('_v')
        return dict(q, golden=1, trailc=((20, 92, 232), (74, 184, 255), (226, 248, 255)) if blue else GOLDEN['trailc'], c=dict(q['c'], blaze=('#0c3aa8', '#1470ee', '#38b0ff', '#8cdcff', '#f0fcff') if blue else ('#c07c14', '#efb42c', '#ffdc5c', '#fff2a8', '#ffffff'), stock_=('#0a2c80', '#0f50bc', '#1c7ce6', '#4cb0fa', '#9cdcff') if blue else ('#84500c', '#b8781a', '#e0a430', '#f6cc5c', '#ffeaa0')))
    if name.startswith('jacques_free'): return dict(style_for('jacques' + name[12:], anim, i), free=1)
    if name.startswith('john_gold'): return dict(style_for('john' + name[9:], anim, i), **GOLDEN)
    if name.endswith('_v'): return skins.style(name, anim, i)
    if name == 'jones': return Y.JONES_SW if anim.endswith('_sw') else Y.JONES
    if name.startswith('jracula'): return dict(jracula=Y.JRACULA, jracula_mad=Y.JRACULA_MAD, jracula_wild=Y.JRACULA_WILD)[name]      # calm, thirsty, a beast
    if name == 'juno': return Y.JUNO_NK if anim.endswith('_nk') else Y.JUNO
    if name == 'jaggy': return Y.JAGGY_WW if anim.endswith('_ww') or (anim == 'special' and i >= 2) else Y.JAGGY
    return {s['id']: s for s in vars(Y).values() if isinstance(s, dict) and 'id' in s}[name]
def one(a):
    name, anim, i, n = a
    import creatures
    if name in creatures.ALL:
        sc, mats, size, ss = creatures.ALL[name](anim, i, n)
        if name in ('reaper', 'shinigami', 'murderer') and anim == 'whirl':
            class B_: pass
            def at_(u): b = B_(); b.s = creatures.ALL[name](anim, u, n)[0]; b.segs, b.pel = b.s.segs, b.s.pel; return b
            for T_, L_ in zip(spinring(at_, i + n, size[2], size[3], back=2.5), (sc.under, sc.over)):
                if T_: L_.append(lambda z, fr, q=1, T_=T_: draw_trail(z, T_, dict(id=name), q))
        if name == 'reaper' and anim == 'swing' and 6 <= i <= 7:      # one enormous reaping cut, over and right through
            A = [[(-100, 226), (50, 284), (186, 184), (160, 54)], [(178, 120), (172, 14), (84, -2), (-26, 34)]]; A = seq(A, i - 6); bz = lambda t: sum(np.array(q, float) * w for q, w in zip(A, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))); C = np.array((26, 104.)); g_ = lambda q: (size[2] + q[0], size[3] - q[1]); po = [[(tuple(g_(C + (bz(t) - C) * .66)), tuple(g_(bz(t)))) for t in np.linspace(0, 1, 22)]]; (sc.under if i == 6 else sc.over).append(lambda z, fr, q=1: draw_trail(z, po, dict(id=name), q)); return hd.pixels(sc, mats, *size)
        hit = {'frank': 7}.get(name, 6)
        if (anim in ('swing', 'swing2', 'swing3', 'dive', 'slap', 'swoop') or anim == 'swing_h' or name == 'shinigami' and anim == 'flurry' or name == 'baron' and anim in ('swing_n', 'gold', 'gold_n')) and (i if n < 10 else hit <= i <= hit + 1):      # (rows of eleven and twelve: only the blow itself leaves a trail, not the drawing back)
            po = ribbon(lambda u: (lambda q: (q, q.segs))(creatures.ALL[name](anim, u, n)[0]), i, size[2], size[3], 50 if n < 10 else 34, 1.15 if n < 10 else 1.5)
            if name == 'murderer' and anim in ('swing', 'swing3') and 5.4 < i < 6.8:      # his axe comes down on our side of his head: over the head and round the mask, never behind it
                A = [(-80, 150), (-10, 200), (172, 212), (93, 44)]; bz = lambda t: sum(np.array(q, float) * w for q, w in zip(A, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))); C = np.array((14, 74.)); g_ = lambda q: (size[2] + q[0], size[3] - q[1]); po = [[(tuple(g_(C + (bz(t) - C) * .78)), tuple(g_(bz(t)))) for t in np.linspace(0, 1, 24)]]; front = sc.over
            else: front = sc.under
            if name == 'shinigami' and anim == 'flurry' and po and i >= 2.5 and not 0 < i % 4 < 2.5:      # the near blade: no light while it is drawn back past his head, and when it comes down the arc runs over the head, in front of him
                po = [g for g in po if max(size[3] - e[1][1] for e in g) < 90]
                if i % 4 == 0: A = [(-56, 124), (-8, 152), (108, 168), (91, 48)]; bz = lambda t: sum(np.array(q, float) * w for q, w in zip(A, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))); C = np.array((22, 72.)); g_ = lambda q: (size[2] + q[0], size[3] - q[1]); arc = [[(tuple(g_(C + (bz(t) - C) * .78)), tuple(g_(bz(t)))) for t in np.linspace(0, 1, 24)]]; sc.over.append(lambda z, fr, q=1: draw_trail(z, arc, dict(id=name), q))
            if po: front.append(lambda z, fr, q=1: draw_trail(z, po, dict(id='jragon' if name == 'dragon_boss' else 'john_gold_' if anim[:4] == 'gold' else name), q))
        finish.surfaces(sc, mats, name, max(1., (sc.S / 1.1) ** .6)); return hd.pixels(sc, mats, *size)
    st = style_for(name, anim, i); name = (name[:-2] if name.endswith('_v') else name).replace('_gold', '').replace('_free', ''); new = anim.startswith(('getup', 'smelee', 'srange', 'gale', 'win'))      # (the other look moves, and leaves trails, exactly like the normal one)
    if name == 'god':      # the veins beat: bright and dark once per loop
        q = .5 + .5 * np.cos(2 * np.pi * i / max(1, n)) if anim != 'death' else max(0, 1 - i / 3); mx = lambda a, b_: '#%02x%02x%02x' % tuple(int(x + (y - x) * q) for x, y in zip((int(a[k:k + 2], 16) for k in (1, 3, 5)), (int(b_[k:k + 2], 16) for k in (1, 3, 5)))); st = dict(st, c=dict(st['c'], vein=tuple(mx(a, b_) for a, b_ in zip(('#4a0a10', '#74121a', '#a01c1e', '#b83028', '#d0503c'), ('#a01014', '#e0281e', '#ff4a30', '#ff7a54', '#ffb090')))))
    p = moves.get(st, anim, i, n); b = cast.humanoid(st, p); W, H, ax, ay = canvas(st); poly = None
    if name == 'juno' and p.get('trail') and anim not in ('melee4', 'blink') and not new:
        import juno; un, ov = juno.trails(lambda u: cast.measure(st, moves.get(st, anim, u, n)), anim, i); px = lambda T: [[tuple((ax + q[0], ay - q[1]) for q in e) for e in t] for t in T]
        for T_, L_ in ((px(un), b.s.under), (px(ov), b.s.over)):
            if T_: L_.append(lambda size, fr, q=1, T_=T_: draw_trail(size, T_, st, q))
    elif name.startswith('jracula') and not new:
        import jracula; at_ = lambda u: cast.measure(st, moves.get(st, anim, u, n)); T_, k_ = jracula.rakes(at_, anim, i, st) or (None, 1)
        if not T_ and name == 'jracula' and anim in ('dashatk', 'djatk'): T_ = jracula.streaks(at_, anim, i)
        if T_: b.s.under.append(lambda size, fr, q=1: draw_trail(size, [[tuple((ax + v[0], ay - v[1]) for v in e) for e in t] for t in T_], dict(st, thin=1, traila=tuple(int(v * (.35 + .65 * k_)) for v in (105, 190, 245))), q))
        if st.get('mood') == 2: b.s.over.append(jracula.glare(b, ax, ay))
    elif p.get('trail') and not (p.get('spin') and st.get('weapon') == 'mysticsword'): poly = trail(st, anim, i, n, ax, ay)
    if (name, anim) in (('john', 'combo'), ('john', 'melee3'), ('juno', 'melee4'), ('juno', 'blink')) and p.get('trail') and i:
        poly = None; b.s.under[:] = [f for f in b.s.under if getattr(f, '__name__', '') != 'jtrail']; b.s.over[:] = [f for f in b.s.over if getattr(f, '__name__', '') != 'jtrail']
        for T_, L_ in zip(spinring(lambda u: cast.measure(st, moves.get(st, anim, u, n)), i, ax, ay), (b.s.under, b.s.over)):
            if T_ and not (name == 'juno' and i == 2): L_.append(lambda size, fr, q=1, T_=T_: draw_trail(size, T_, st, q))      # (with her back to us her hoop is hidden but for a scrap)
    if new:
        at_ = lambda u: cast.measure(st, moves.get(st, anim, u, n))
        if p.get('kick') and i in (2, 6): A = [(-16, 20), (2, -8), (46, -10), (62, 24)]; bz = lambda t: sum(np.array(q, float) * w for q, w in zip(A, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))); C = np.array((10, 40.)); g_ = lambda q: (ax + q[0] * b.k, ay - q[1] * b.k); poly = [[(tuple(g_(C + (bz(t) - C) * .70)), tuple(g_(bz(t)))) for t in np.linspace(.03, 1, 14)]]      # light only under the boot
        if p.get('hoop') and name == 'jragon':
            for T_, L_ in zip(spinring(at_, i, ax, ay), (b.s.under, b.s.over)):
                if T_: L_.append(lambda size, fr, q=1, T_=T_: draw_trail(size, T_, st, q))
        elif p.get('hoop'):      # the ring her boots leave in the air, half of it behind her
            a_, R_, y_ = p['hoop']; o_ = b.s.V0 @ V_(0, y_, 0); f_ = lambda t, r: (lambda v: (ax + v[0], ay - v[1] + (v[2] - o_[2]) * SPINDIR * .20))(b.s.V0 @ (V_(r * np.cos(np.radians(t)), y_, -r * np.sin(np.radians(t))) * b.k)); T_ = [a_ + 118 - 118 * k / 20 for k in range(21)]
            for far, L_ in ((True, b.s.under), (False, b.s.over)):
                run = [(f_(t, R_ - 22), f_(t, R_ + 3)) for t in T_ if (-np.sin(np.radians(t)) > 0) == far]
                if len(run) > 3: L_.append(lambda size, fr, q=1, run=run: draw_trail(size, [run], st, q))
        if p.get('fire') and b.segs: S_ = [b.s.pt(v) for v in b.segs[0]]; mid_ = (S_[0] + S_[1]) / 2; near_ = abs(mid_[0]) < 34; (b.s.under if i < 1 or near_ and mid_[2] > b.s.pt(b.pel)[2] else b.s.over).append(axefire([(ax + q[0], ay - q[1]) for q in S_], i, p['fire'] * (.5 if near_ and i else 1)))      # behind him when the axe is, and low where it passes in front of his face
    if st['id'] in ('jane','jragon') and anim in ('melee','melee3') and b.segs:
        # A full overhead swing in one frame. Interpolating the endpoints
        # alone takes a shortcut through the head. End on the actual weapon.
        impact = 6 if anim == 'melee3' else 4 if st['id']=='jane' else 5
        if i == impact:
            tip = b.s.pt(b.segs[0][1])[:2]
            pivot = np.array((5., 40.))
            arc = []
            for t in np.linspace(0, 1, 24):
                u = 1-t
                edge = u**3*np.array((-38,93)) + 3*u*u*t*np.array((21,128)) + 3*u*t*t*np.array((94,87)) + t**3*tip
                inner = edge*.74 + pivot*.26
                arc.append(((ax+inner[0],ay-inner[1]),(ax+edge[0],ay-edge[1])))
            poly = [arc]
    if name == 'god' and anim == 'swing' and i == 3:      # his near arm passes behind the head on the way over, so the arc is drawn by hand
        A = [(-70, 292), (120, 330), (214, 190), (112, 14)]; bz = lambda t: sum(np.array(q, float) * w for q, w in zip(A, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))); C = np.array((34, 150.)); poly = [[(tuple((lambda q: (ax + q[0], ay - q[1]))(C + (bz(t) - C) * .62)), tuple((lambda q: (ax + q[0], ay - q[1]))(bz(t)))) for t in np.linspace(.08, 1, 13)]]
    if name == 'jerome' and anim == 'melee2' and i == 5:      # the backhand starts at his near hip: drawn as one low sweep under and round him, so it never crosses his face
        A = [(-42, 46), (-22, -14), (62, -10), (66, 74)]; bz = lambda t: sum(np.array(q, float) * w for q, w in zip(A, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))); C = np.array((14, 58.)); g_ = lambda q: (ax + q[0], ay - q[1]); poly = [[(tuple(g_(C + (bz(t) - C) * .66)), tuple(g_(bz(t)))) for t in np.linspace(.04, 1, 14)]]
    if name == 'baron' and anim in ('swing', 'swing_n', 'gold', 'gold_n'):      # his sword passes on our side of his head: the arc is drawn by hand, in front of him, over his head and round his face
        poly = None
        if 5.4 < i < 7.6:
            A = [[(-98, 146), (-34, 202), (142, 210), (92, 20)], [(121, 112), (132, 84), (122, 44), (98, 16)]][int(i >= 6.8)]; bz = lambda t: sum(np.array(q, float) * w for q, w in zip(A, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))); C = np.array((14, 74.)); g_ = lambda q: (ax + q[0], ay - q[1]); poly = [[(tuple(g_(C + (bz(t) - C) * .74)), tuple(g_(bz(t)))) for t in np.linspace(0, 1, 24)]]
    if name == 'jaggy' and anim.replace('_ww', '') in ('melee', 'melee2', 'melee3'):      # his claws: light only follows the blow itself. The flat hook is drawn by hand, as one low sweep round in front of him
        b_ = anim.replace('_ww', ''); h_ = 4 if b_ == 'melee3' else 3
        if not h_ <= i <= h_ + 1: poly = None
        elif b_ == 'melee' and i == 3:
            K_ = st.get('k', 1); A = [(-42, 44), (-28, 2), (54, 0), (74, 44)]; bz = lambda t: sum(np.array(q, float) * w for q, w in zip(A, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))); C = np.array((16, 54.)); g_ = lambda q: (ax + q[0] * K_, ay - q[1] * K_); poly = [[(tuple(g_(C + (bz(t) - C) * .60)), tuple(g_(bz(t)))) for t in np.linspace(.03, 1, 14)]]
    if anim in ('slam', 'special') and i >= n - 1 or name == 'zombie_boss' and anim == 'swing' and i > 3: poly = None      # (he only takes the weapon back up)
    ax_ = name == 'jragon' and anim in ('melee', 'melee2')      # only his last blow burns: the first two leave a trail of plain steel
    if poly and p.get('bits') and i > 0 and not ax_: b.s.under.append(lambda size, fr, q=1: bits(size, poly, name, i, q))
    if poly: (b.s.over if name == 'baron' or p.get('wtrail') and i <= 4 or name == 'jaggy' and anim in ('melee', 'melee_ww') and i == 3 else b.s.under).append(lambda size, fr, q=1: draw_trail(size, poly, dict(st, trailc=((116, 128, 148), (186, 198, 214), (246, 250, 255))) if ax_ else st, q))
    f_ = rush(name, anim, i, b, ax, ay, st)
    if f_: b.s.under.append(f_)
    if name == 'jragon' and anim == 'melee3' and 1 <= i <= n - 2 and b.segs: b.s.over.append(axefire([(ax + q[0], ay - q[1]) for q in (b.s.pt(v) for v in b.segs[0])], i, seq((0, .45, .75, .95, 1, 1, 1.15, 1, .9, .7, .45, .2), min(11, i))))
    if name == 'jragon' and anim == 'djatk' and b.segs: b.s.over.append(axefire([(ax + q[0], ay - q[1]) for q in (b.s.pt(v) for v in b.segs[0])], i, (.3, .55, 1.1, 1.1, .8, .4)[int(min(5, i))]))
    if name == 'jragon' and anim == 'dashatk' and 1 <= i <= 4: k = seq((0, .75, 1.1, 1, .5), i); g = lambda v: (lambda q: (ax + q[0], ay - q[1]))(b.s.pt(v)); P_ = [g(b.hc + V_(0, 8, 0)), g(b.arm[-1][0]), g(b.arm[-1][1]), g(b.cn), g((b.hc + b.pel) / 2), g(b.pel), g(b.ank[-1])]; b.s.under.append(chargefire(P_, i, k, 1)); b.s.over.append(chargefire(P_[:4], i, k * .62, 0))
    if st.get('redeyes') and b.face_groups: b.s.over.append(redeyes(b, ax, ay))
    if st.get('hue'): skins.dress(b.s, st['hue'])
    finish.surfaces(b.s, b.m.l, a[0] if not (name == 'jaggy' and st.get('head') != Y.JAGGY.get('head')) else 'jaggy_ww', max(1., (b.k / 1.1) ** .6)); b.s.softface = name == 'baron'; b.s.faces = set(b.face_groups) | {getattr(b, 'nose_g', -9)}; b.s.far = set(range(b.arm_g[1], b.arm_g[-1])) | set(b.hand_g.get(1, ())) | {b.leg_g[1], b.leg_g[1] + 1}; b.s.far = b.s.far if name != 'baron' else set(); im = hd.pixels(b.s, b.m.l, W, H, ax, ay)
    if p.get('hit'):      # lying on the ground: slid up or down until he really touches it (2 = in the middle of a small bounce)
        k = b.k * (st.get('bulk', 1) ** .5); T_ = round(ay + 5.5 * k - (7 * k if p['hit'] == 2 else 0)); dy = T_ - im.getchannel('A').point(lambda v: 255 if v > 200 else 0).getbbox()[3]
        if dy: from PIL import Image; q = Image.new('RGBA', im.size, (0, 0, 0, 0)); q.paste(im, (0, dy)); im = q
    return im
def redeyes(b, ax, ay):
    """two red lights in the shadow of the hood: Jerome's corrupted angels"""
    P = [b.s.pt(b.hl(*q))[:2] for q in ((13.4, .6, -5.4), (13.4, .6, 5.2))]
    def f(size, fr, q=1):
        from PIL import Image, ImageDraw
        L = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for x, y in P:
            X, Y_ = (ax + x) * q, (ay - y) * q
            for r, c in ((5.4, (255, 20, 30, 54)), (3.2, (255, 30, 36, 110)), (1.7, (255, 60, 56, 255)), (.8, (255, 214, 200, 255))): d.ellipse([X - r * q, Y_ - r * .8 * q, X + r * q, Y_ + r * .8 * q], fill=c)
        return L
    return f
def chargefire(P, i, k, back):
    """Jragon's shoulder charge: he burns from the horns to the boots, and the fire is torn off backwards by his speed"""
    from PIL import Image, ImageDraw
    import random
    def f(size, fr, q=1):
        A = np.zeros((size[1], size[0], 4), np.uint8); r = random.Random(i * 11 + back); n = 5 if back else 3; T = [(np.array(p, float) * q + V_(r.uniform(-9, 7), r.uniform(-9, 9)) * q, r.uniform(.6, 1.2), r.uniform(-8, 8)) for p in P for _ in range(n)]
        for col, z in (((206, 44, 18, 140 if back else 90), 1.0), ((255, 116, 30, 185 if back else 130), .74), ((255, 192, 70, 215 if back else 165), .47), ((255, 246, 196, 235 if back else 190), .22)):
            L = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
            for p, g, w in T: h = (46 if back else 26) * g * k * z * q; b_ = (8.5 if back else 5.5) * g * k ** .5 * z * q; d.ellipse([p[0] - b_, p[1] - b_, p[0] + b_, p[1] + b_], fill=col); d.polygon([(p[0], p[1] - b_), (p[0], p[1] + b_), (p[0] - h, p[1] - h * .30 + w * z * q)], fill=col)
            B = np.array(L); m = B[..., 3] > 0; A[m] = B[m]
        L = Image.fromarray(A, 'RGBA'); d = ImageDraw.Draw(L)
        for j in range(12 if back else 4): p, g, w = T[j % len(T)]; z = r.choice((1, 1.5)) * q; x, y = p[0] - r.uniform(20, 62) * k * q, p[1] - r.uniform(-6, 26) * q; d.rectangle([x, y, x + z, y + z], fill=r.choice(((255, 150, 50, 255), (255, 214, 110, 255))))
        return L
    return f
def hands(name, rows, o=0):
    """where his hands are in every frame (game units from the feet, y up): anim -> [far x, far y, near x, near y, ...]. The Icy touch perk hangs its frost there"""
    out = {}
    for a, n, fps, lp in rows:
        L = []
        for i in range(dense(name, a, n, fps, lp) if o else n): i = i + o; st = style_for(name, a, i); b = cast.measure(st, moves.get(st, a, i, n)); L += [round(float(v)) for h in (b.cf, b.cn) for v in b.s.pt(h)[:2]]
        out[a] = L
    return out
def weapon(name, rows):
    """both ends of Jones' staff (or spell sword) in every frame, like hands(): the glow of Battle Mage runs along it"""
    out = {}
    for a, n, fps, lp in rows:
        L = []
        for i in range(n): st = style_for(name, a, i); b = cast.measure(st, moves.get(st, a, i, n)); w = getattr(b, 'wline', None) or getattr(b, 'seg', None); L += [round(float(v)) for h in w for v in b.s.pt(h)[:2]] if w else []
        if len(L) == 4 * n: out[a] = L
    return out
def eyes(name, rows):
    """where his eyes are in every frame, like hands(): anim -> [near x, near y, far x, far y, ...]; 999 = turned away from us. Two perks light them up"""
    out = {}
    for a, n, fps, lp in rows:
        L = []
        for i in range(n):
            st = style_for(name, a, i); b = cast.measure(st, moves.get(st, a, i, n)); c = b.s.pt(b.hc)[2]
            for q in ((13.2, .8, -5.0), (13.2, .8, 4.8)): e = b.s.pt(b.hl(*q)); L += [round(float(e[0])), round(float(e[1]))] if e[2] < c - 2 else [999, 0]
        out[a] = L
    return out
def mouth(name, rows, o=0):      # where the Drake's open mouth is, from the point he stands on: [throat x, y up, lips x, y up] for every frame
    import creatures; return {a: [round(float(v), 1) for i in range(dense(name, a, n, fps, lp) if o else n) for e in (lambda s: (s.pt(s.mouth[0])[:2], s.pt(s.mouth[1])[:2]))(creatures.ALL[name](a, i + o, n)[0]) for v in e] for a, n, fps, lp in rows if a[:3] == 'aim' or a == 'range'}
def axefire(seg, i, k):
    """the head of Jragon's axe alight: see-through tongues of fire standing up off the blade. k = how fierce"""
    from PIL import Image, ImageDraw
    import random
    def f(size, fr, q=1):
        A = np.zeros((size[1], size[0], 4), np.uint8); a, c = (np.array(v, float) * q for v in seg); r = random.Random(i * 5); T = [(a + (c - a) * ((j + .5) / 9 * 1.24 - .12) + V_(r.uniform(-7, 5), r.uniform(-4, 6)) * q, r.uniform(.6, 1.15), r.uniform(-7, 7)) for j in range(9)]
        for col, z in (((214, 48, 18, 150), 1.0), ((255, 118, 30, 190), .76), ((255, 190, 70, 215), .5), ((255, 246, 196, 230), .26)):
            L = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
            for p, g, w in T:
                h = 25 * g * k * z * q; b_ = 5.6 * g * k ** .5 * z * q; d.ellipse([p[0] - b_, p[1] - b_, p[0] + b_, p[1] + b_], fill=col); d.polygon([(p[0] - b_, p[1] - b_ * .2), (p[0] + b_, p[1] - b_ * .2), (p[0] + w * z * k * q, p[1] - h)], fill=col)
            B = np.array(L); m = B[..., 3] > 0; A[m] = B[m]
        L = Image.fromarray(A, 'RGBA'); d = ImageDraw.Draw(L)
        for j in range(7): p, g, w = T[j % 9]; z = r.choice((1, 1.5)) * q; x, y = p[0] + r.uniform(-14, 14) * q, p[1] - r.uniform(16, 38) * k * q; d.rectangle([x, y, x + z, y + z], fill=r.choice(((255, 150, 50, 255), (255, 214, 110, 255))))
        return L
    return f
def canvas(st):
    if st.get('k', 1) > 2.4: return 1000, 720, 500, 610
    big = st.get('k', 1) > 1.15; W, H = (620, 520) if st.get('k', 1) > 1.6 else (460, 380) if big else (360, 310); return W, H, W // 2, H - (100 if big else 80)
TRAIL = dict(john_gold_=((236, 150, 28), (255, 212, 84), (255, 250, 214)), spectre=((60, 150, 190), (140, 220, 240), (235, 255, 255)), armour=((60, 90, 150), (140, 170, 214), (236, 244, 255)), baron=((90, 100, 130), (170, 184, 210), (246, 250, 255)), toad=((90, 90, 60), (190, 186, 140), (250, 246, 220)), lurker=((30, 60, 34), (110, 156, 80), (226, 240, 190)), lurkling=((30, 60, 34), (110, 156, 80), (226, 240, 190)), gargoyle=((70, 74, 86), (150, 156, 170), (236, 240, 248)), murderer=((110, 20, 34), (206, 44, 52), (255, 214, 200)), shinigami=((110, 20, 34), (206, 44, 52), (255, 214, 200)), frank=((70, 70, 90), (150, 152, 176), (236, 238, 246)), onryo=((40, 34, 56), (120, 110, 150), (226, 222, 240)), crawler=((60, 60, 84), (150, 152, 180), (236, 238, 250)), spider=((58, 30, 20), (150, 92, 60), (240, 214, 186)), jack=((112, 44, 16), (236, 140, 52), (255, 244, 214)), reaper=((110, 20, 34), (206, 44, 52), (255, 214, 200)), horror=((84, 34, 96), (150, 74, 148), (214, 150, 200)), jracula=((112, 10, 26), (206, 36, 54), (255, 206, 198)), juno=((190, 24, 44), (255, 92, 96), (255, 232, 226)), jerome=((236, 156, 36), (255, 214, 90), (255, 250, 215)), god=((110, 22, 28), (214, 60, 50), (255, 206, 190)), jaggy=((255, 70, 50), (255, 150, 120), (255, 238, 225)), jaggy_ww=((255, 50, 40), (255, 130, 100), (255, 235, 220)), jragon=((255, 140, 50), (255, 214, 140), (255, 252, 235)), jones=((110, 120, 255), (160, 214, 255), (255, 255, 255)), abyss_boss=((40, 130, 110), (110, 220, 180), (226, 255, 240)), imp=((200, 60, 60), (240, 130, 110), (255, 230, 220)))
def trail(st, anim, i, n, ax, ay, back=1.15, steps=12):
    """the ribbon swept by the blade / claws between the previous frame and this one, in sheet pixels (measured on the posed 3D model)"""
    if not st.get('weapon') and i: return claw_arc(st, anim, i, n, ax, ay)
    def at(u): b = cast.measure(st, moves.get(st, anim, u, n)); return b.s, b.segs
    return None if i == 0 else ribbon(at, i, ax, ay, (48 if st.get('weapon') else 60) * st.get('k', 1), back, steps)
def claw_arc(st, anim, i, n, ax, ay, steps=14):
    """bare hands and claws: a clean arc round the shoulder from where the hand was one frame ago to where it is now. (Sampling the arm in between gave a ragged line whenever a raised arm had to step around the head)"""
    pa, pb = moves.get(st, anim, max(0, i - 1.1), n), moves.get(st, anim, i, n); A, B = cast.measure(st, pa), cast.measure(st, pb); out = []; k = st.get('k', 1); f = lambda b, q: np.array((b.s.pt(q)[0] + ax, ay - b.s.pt(q)[1]), float)
    for sd, h, z in ((1, 'cf', 'hf'), (-1, 'cn', 'hn')):
        if pb.get('th', sd) != sd: continue
        s0, s1, h0, h1 = f(A, A.arm[sd][0]), f(B, B.arm[sd][0]), f(A, getattr(A, h)), f(B, getattr(B, h)); g = lambda p: np.arctan2(p[z][1] - 57, p[z][0]); turn = (g(pb) - g(pa) + np.pi) % (2 * np.pi) - np.pi; p0, p1 = (np.arctan2(-(q - s)[1], (q - s)[0]) for q, s in ((h0, s0), (h1, s1))); d = p1 - p0
        while d * np.sign(turn) < 0: d += 2 * np.pi * np.sign(turn)      # the same way round as the pose table turns the arm
        while abs(d) > 2 * np.pi: d -= 2 * np.pi * np.sign(turn)
        r0, r1 = np.hypot(*(h0 - s0)), np.hypot(*(h1 - s1)); pts = []
        if abs(d) < .35 or abs(d) > 4.6: continue
        for q in range(steps + 1): t = q / steps; c = s0 + (s1 - s0) * t; r = r0 + (r1 - r0) * t; a = p0 + d * t; u = np.array((np.cos(a), -np.sin(a))); pts.append((tuple(c + u * (r - 9 * k)), tuple(c + u * (r + 15 * k))))
        out.append(pts)
    return out or None
OWNHIT = dict(bloat=dict(swing=[-10, 46, 0, 80]), magma=dict(swing=[-10, 66, 0, 56]), stump=dict(swing=[-10, 56, 0, 86]), lantern=dict(swing=[-10, 52, 0, 92]), monkey=dict(swing=[-6, 50, 0, 60]), baron=dict(swing=[-14, 126, 0, 170]), armour=dict(swing=[-14, 92, 0, 124]), spectre=dict(swing=[-6, 84, 0, 130]), clown=dict(swing=[-10, 62, 0, 96]), doll=dict(swing=[-10, 80, 0, 130]), angel_spear_v=dict(swing=[4, 111, 22, 44]), jacques=dict(melee=[-6, 98, 0, 88], melee2=[-6, 102, 0, 88], melee3=[-8, 98, 0, 104], melee4=[-8, 114, 0, 88], jmelee=[-2, 86, 0, 94]), jupiter=dict(melee=[-10, 74, 0, 90], melee2=[-10, 80, 0, 90], melee3=[-12, 88, 0, 90], jmelee=[-4, 80, 0, 96]), jasper=dict(melee=[-10, 68, 0, 92], melee2=[-10, 68, 0, 90], melee3=[-10, 74, 0, 114], jmelee=[-4, 68, 0, 114]), jackson=dict(melee=[-8, 90, 0, 102], melee2=[-8, 90, 0, 94], melee3=[-8, 94, 0, 96], melee4=[-8, 98, 0, 144], jmelee=[-2, 90, 0, 119]), jackson_ride=dict(melee=[-8, 90, 0, 102], melee2=[-8, 90, 0, 94], melee3=[-8, 94, 0, 96], melee4=[-8, 98, 0, 144], jmelee=[-2, 90, 0, 134]))      # Jacques and Jupiter: read off the finished pictures (tip of the rapier, light round the fists)
# Keep the reach of the two overhead attacks when the wind-up changes.
OWNHIT.update(jane=dict(melee=[-9,74,1,100], melee3=[0,71,0,115]),
              jragon=dict(melee=[-11,77,3,104], melee3=[-3,75,0,123]))

def boxes(name, rows):
    """hit boxes measured on the 3D model, in screen px relative to the feet: body = [width, height] without hats, horns, wings, weapons; hit[anim] = [x0, x1, y0, y1] swept by the attack"""
    import creatures
    if name.endswith(('_v', '_gold', '_free')): j = json.load(open(os.path.join(sheets.ART, 'enemies' if name in creatures.ALL else 'fighters', name.replace('_v', '').replace('_gold', '').replace('_free', '').replace('angel_bow', 'angel') + '.json'))); r_ = {k: j[k] for k in ('body', 'hit') if k in j}; return dict(r_, hit=dict(r_.get('hit', {}), **OWNHIT[name])) if name in OWNHIT else r_      # never measured again: both looks are the same size to the game
    hit = {}; body = creatures.BODY.get(name) or dict(doll2=[64, 262]).get(name)
    if body is None:
        a0, n0 = ('fly' if any(r[0] == 'fly' for r in rows) else 'stand'), 6; st = style_for(name, a0, 0); b = cast.measure(st, moves.get(st, a0, 0, n0))
        # Cosmetic head scale must not change the standing collision height.
        import faces
        offset = (1 - faces.fit(st)[0]) * 8
        top = b.s.pt(b.hc + V_(0, b.HRAD[1] * 1.04 + offset, 0))[1]
        body = [round(2 * st.get('k', 1) * max(b.HRAD[0] * 1.08, 12.5 * st.get('bulk', 1))), round(top - cast.NECK.get(st['id'], 4) * st.get('k', 1))]      # (the longer neck does not make him easier to hit)
    for a, n, *_ in rows:
        if name in creatures.ALL:
            if a != 'swing': continue
            at = lambda u: (lambda q: (q, q.segs))(creatures.ALL[name](a, u, n)[0]); h = {'dragon_boss': 5, 'frank': 7}.get(name, 6 if n > 9 else 3)
        else:
            st = style_for(name, a, 3); T = attacks.table(st) if name != 'god' else dict(swing=(0, 3), swing2=(0, 3)); key = a.replace('_ww', ''); key = key if key in T else key.replace('_sw', '')
            if key.startswith(('dashatk', 'djatk')):      # a dash attack hits with everything in front of him: blade, fist, boot or horns
                P = []
                for u in (1.6, 2, 2.5): b = cast.measure(st, moves.get(st, a, u, n)); P += [b.s.pt(q) for s_ in (b.segs if st['id'] != 'jane' else ()) for q in s_] + [b.s.pt(b.arm[1][2]), b.s.pt(b.arm[-1][2]), b.s.pt(b.ank[1] + V_(8, 0, 0)), b.s.pt(b.hc + V_(b.HRAD[0], 0, 0))]
                hit[a] = [-14, round(max(q[0] for q in P)) + 6, 0, round(max(88, max(q[1] for q in P)))]; continue
            if key not in T: continue
            h = T[key][1]; at = lambda u: (lambda b: (b.s, b.segs))(cast.measure(st, moves.get(st, a, u, n)))
        P = []
        for k in range(13):
            sc, sg = at(h - .8 + 1.5 * k / 12); P += [sc.pt(q) for s_ in sg for q in s_]
        if not P: continue      # (a belly or a horned head: no weapon to measure, see OWNHIT)
        hit[a] = [round(max(-14, min(4, min(q[0] for q in P)))), round(max(q[0] for q in P)), round(max(0, min(q[1] for q in P))), round(max(q[1] for q in P))]
    hit.update(OWNHIT.get(name, {})); return dict(body=body, hit=hit)
def ribbon(at, i, ax, ay, minlen, back=1.15, steps=14):
    R = []
    for k in range(steps + 1):
        u = i - back + back * k / steps
        if u < 0: continue
        sc, sg = at(u); f = lambda q: (lambda v: (v[0] + ax, ay - v[1]))(sc.pt(q)); R.append([(f(a), f(c)) for a, c in sg])
    out = []
    for j in range(min(len(r) for r in R)):
        pts = [r[j] for r in R]; L = sum(((pts[q + 1][1][0] - pts[q][1][0]) ** 2 + (pts[q + 1][1][1] - pts[q][1][1]) ** 2) ** .5 for q in range(len(pts) - 1))
        if L > minlen: out.append(pts)
    return out or None
def spinring(at, i, ax, ay, back=1.05, steps=20):
    """a full turn on the spot: the light lies round him like a hoop, opened a little so that it can be seen. Returns (what is behind him, what is in front of him)"""
    b = at(i); q = at(max(0, i - .25)); w = lambda b, p: b.s.V0.T @ b.s.pt(p); tip = lambda b: w(b, b.segs[0][1]) - w(b, b.pel); ang = lambda b: np.arctan2(tip(b)[2], tip(b)[0]); a1 = ang(b); d = (a1 - ang(q) + np.pi) % (2 * np.pi) - np.pi      # (measured after the turn of the whole body)
    if abs(d) < .06: return None, None
    e = at(max(0, i - back)); sw = (a1 - ang(e)) % (2 * np.pi); sw = sw if d > 0 else sw - 2 * np.pi; sw = np.sign(d) * min(abs(sw), 2.3); T = tip(b); R = np.hypot(T[2], T[0]) * 1.02; c = w(b, b.pel); P = []
    for k in range(steps + 1):
        t = a1 - sw * (1 - k / steps); g = lambda r: b.s.V0 @ (c + V_(r * np.cos(t), T[1], r * np.sin(t))); o = b.s.V0 @ (c + V_(0, T[1], 0)); f = lambda r: (lambda v: (v[0] + ax, ay - v[1] + (v[2] - o[2]) * SPINDIR * .20))(g(r)); P.append(((f(R * .64), f(R)), (g(R)[2] - o[2]) * SPINDIR))
    out = ([], [])
    for side in (0, 1):
        cur = []
        for p, z in P:
            if (z > 0) == bool(side): cur.append(p)
            elif cur: out[side].append(cur); cur = []
        if cur: out[side].append(cur)
    return [t for t in out[0] if len(t) > 2] or None, [t for t in out[1] if len(t) > 2] or None
SPINDIR = -1      # which way depth counts in Scene.pt: the near side of the hoop hangs lower
def smooth(pts, k=4):
    """a rounder path through the sampled blade positions"""
    P = np.array(pts, float); n = len(P)
    if n < 4: return pts
    out = []
    for i in range(n - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        for t in np.arange(k) / k: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(map(tuple, q)) for q in [*out, P[-1]]]
def fatten(pts, w):
    """a blow seen edge-on (a spin on the spot) would leave nothing but a line: wherever the ribbon is narrower than w pixels its inner edge is moved down"""
    out = []
    for k, (a, b) in enumerate(pts):
        p, q = pts[max(0, k - 1)][1], pts[min(len(pts) - 1, k + 1)][1]; g = np.array(q) - p; L = np.hypot(*g)
        if L > 1e-6: n = np.array((-g[1], g[0])) / L; n = n * (1 if n[1] >= 0 else -1); d = (np.array(a) - b) @ n; a = tuple(np.array(a) + n * (w - abs(d))) if abs(d) < w else a
        out.append((a, b))
    return out
def draw_trail(size, polys, st, scale=1):
    from PIL import ImageDraw
    c0, c1, c2 = st.get('trailc') or TRAIL.get(st['id'], ((150, 190, 225), (214, 232, 246), (255, 255, 255)) if st.get('weapon') else ((150, 140, 130), (205, 196, 180), (244, 238, 226))); A = np.zeros((size[1], size[0], 4), np.uint8)
    for pts in polys:
        pts = smooth([tuple((x * scale, y * scale) for x, y in p) for p in pts]); m = len(pts) - 1
        if not st.get('thin'): pts = fatten(pts, 7 * scale)
        for col, al, lo in zip((c0, c1, c2), st.get('traila', (105, 190, 245)), (.0, .34, .66)):      # hard-edged bands: wide and dim at the tail, narrow and bright at the edge
            L = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
            def at(k, t): (x0, y0), (x1, y1) = pts[k]; u = max(0, (t - lo * .7) / (1 - lo * .7)); w = 1 - (.88 - lo * .74) * u ** .8; return (x0 + (x1 - x0) * w, y0 + (y1 - y0) * w), (x1, y1)      # every band runs out to a point
            for q in range(m):
                if (q + 1) / m <= lo * .7: continue
                (a0, b0), (a1, b1) = at(q, q / m), at(q + 1, (q + 1) / m); d.polygon([a0, b0, b1, a1], fill=(*col, al))
            B = np.array(L); k = B[..., 3] > 0; A[k] = B[k]
    from scipy.ndimage import binary_opening, label
    on = binary_opening(A[..., 3] > 0, np.ones((2 * scale + 1, 2 * scale + 1)) if not st.get('thin') else np.ones((2, 2))); lab, k = label(on); n = np.bincount(lab.ravel(), minlength=k + 1); n[0] = 0; A[n[lab] < (30 if st.get('fine') else 70) * scale * scale] = 0; return Image.fromarray(A, 'RGBA')      # nothing thinner than three pixels and no loose crumbs: a sliver of light looks like a stray line
def rush(name, anim, i, b, ax, ay, st):
    """the light behind a blow that goes straight ahead, in the pictures of the blow itself (2 and 3): a streak along the weapon for a thrust, a sweep under Jane's boot. Always behind the body. -> a function for s.under, or None"""
    a = anim.replace('_sw', ''); k = {2: 1., 3: .72}.get(i); sw = name == 'john' or anim == 'dashatk_sw'
    if not k or not (a == 'dashatk' and (sw or name in ('jane', 'jasper') or name.startswith('jackson')) or a == 'djatk' and name == 'jane'): return None
    P = lambda v: (lambda q: np.array((ax + q[0], ay - q[1]), float))(b.s.pt(v)); z = b.k
    if name == 'jasper' or a == 'djatk':      # the clipboard and the flying boot come up from below: one sweep that ends at them
        h, o = (P(b.arm[1][2]), P(b.arm[1][0])) if name == 'jasper' else (P(b.ank[1] + V_(6, 2, 0)), P(b.pel)); y = .66 if name == 'jasper' else 1; A = [o + V_(-16 * z, 44 * z * y), o + V_(26 * z, 60 * z * y), h + V_(30 * z, 44 * z * y), h + (V_(20 * z, -8 * z) if name == 'jasper' else V_(11 * z, -5 * z))]
        bz = lambda t: sum(q * w for q, w in zip(A, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))); C = o + V_(10 * z, 4 * z); poly = [(tuple(C + (bz(t) - C) * .62), tuple(bz(t))) for t in np.linspace(1.03 - k, 1, 14)]
        return lambda size, fr, q=1: draw_trail(size, [poly], st, q)
    if name == 'jane': s0, s1, back, on, w = P(b.pel), P(b.ank[1] + V_(9, 1, 0)), 8, 9, 15
    elif name.startswith('jackson'): s0, s1, back, on, w = P(b.arm[1][2]) if P(b.arm[1][2])[0] > P(b.arm[-1][2])[0] else P(b.arm[-1][2]), sum(P(v) for v in b.segs[0]) / 2, 30, 12, 13
    else: (s0, s1), back, on, w = sorted((P(v) for v in b.segs[0]), key=lambda q: q[0]), 30, 7, 10
    d = (s1 - s0) / np.hypot(*(s1 - s0)); T, H, w = s0 - d * back * z, s1 + d * on * z, w * z
    n = V_(-d[1], d[0]); L = H - T
    def f_(size, fr, q=1):
        from PIL import ImageDraw
        c = st.get('trailc') or TRAIL.get(st['id'], ((150, 190, 225), (214, 232, 246), (255, 255, 255))); im = Image.new('RGBA', size, (0, 0, 0, 0)); e = ImageDraw.Draw(im)
        for col, al, r, t0 in zip(c, (105, 190, 245), (1, .66, .34), (0, .22, .42)): e.polygon([tuple((T + L * u + n * w * k * r * m) * q) for u, m in ((1 - k + t0 * k, 0), (.66, .78), (.86, 1), (1 - .02 / r, 0), (.86, -1), (.66, -.78))], fill=(*col, al))
        return im
    return f_
def bits(size, polys, name, i, scale=1):
    """what flies off the big swings: Jragon's axe burns, Jones' staff sheds runes, Jerome's book little crosses of light, Jane's rifle strikes sparks"""
    from PIL import ImageDraw
    import random
    r = random.Random(i * 7 + len(name)); L = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for pts in polys:
        pts = smooth([tuple((x * scale, y * scale) for x, y in p) for p in pts]); m = len(pts) - 1; tot = sum(np.hypot(*(np.array(pts[q + 1][1]) - pts[q][1])) for q in range(m))
        if tot < 46 * scale / 1.5: continue
        def at(u): q = min(m - 1, int(u * m)); a, b = np.array(pts[q][1], float), np.array(pts[q + 1][1], float); o = a + (b - a) * (u * m - q); g = b - a; g = g / (np.hypot(*g) + 1e-6); w = o - np.array(pts[q][0], float); w = w / (np.hypot(*w) + 1e-6); return o, g, w      # a point on the outer edge, the way it moves, outwards
        S = scale
        if name == 'jragon':
            N = int(tot / (6.0 * S)); K = []
            for q in range(N): u = (q + r.random() * .8) / N; u = min(.985, u); o, g, w = at(u); ln = (4 + 15 * u ** .8 * r.uniform(.55, 1.15)) * S; wd = (2.0 + 3.6 * u) * S; K.append((o, g, w, ln, wd))
            for col, k in (((190, 44, 16, 235), 1.0), ((255, 128, 34, 245), .72), ((255, 216, 104, 255), .42)):
                for o, g, w, ln, wd in K: b = o - w * 3 * S; t = o + (w * .62 - g * .75) * ln * k; d.polygon([tuple(b - g * wd * k), tuple(b + g * wd * k), tuple(t)], fill=col)
            for q in range(12): o, g, w = at(min(.98, .2 + .8 * r.random())); p_ = o + w * r.uniform(6, 26) * S - g * r.uniform(4, 22) * S; z = r.choice((1, 1.6)) * S; d.rectangle([*p_, *(p_ + z)], fill=r.choice(((255, 150, 50, 255), (255, 214, 110, 255), (214, 60, 24, 255))))
        elif name == 'jones':
            for q in range(11):
                o, g, w = at(min(.98, .12 + .86 * (q + r.random()) / 11)); p_ = o + w * r.uniform(-14, 17) * S - g * r.uniform(0, 14) * S; z = (1.4 + 2.6 * q / 11) * S; col = r.choice(((255, 255, 255, 255), (176, 222, 255, 255), (150, 140, 255, 255)))
                if q % 2: d.polygon([tuple(p_ + V_(0, -z * 2)), tuple(p_ + V_(z * .55, 0)), tuple(p_ + V_(0, z * 2)), tuple(p_ + V_(-z * .55, 0))], fill=col); d.polygon([tuple(p_ + V_(-z * 1.6, 0)), tuple(p_ + V_(0, z * .5)), tuple(p_ + V_(z * 1.6, 0)), tuple(p_ + V_(0, -z * .5))], fill=col)
                else: d.polygon([tuple(p_ + V_(0, -z)), tuple(p_ + V_(z, 0)), tuple(p_ + V_(0, z)), tuple(p_ + V_(-z, 0))], outline=col, fill=(90, 110, 255, 120))
        elif name == 'jerome':
            for q in range(9):
                o, g, w = at(min(.98, .15 + .83 * (q + r.random()) / 9)); p_ = np.round(o + w * r.uniform(-10, 18) * S - g * r.uniform(0, 14) * S); z = max(1, round((.7 + 1.0 * q / 9) * S)); col = r.choice(((255, 250, 214, 255), (255, 222, 110, 255), (255, 240, 170, 255))); x, y = p_
                d.rectangle([x - z // 2, y - z * 2, x + (z - 1) // 2, y + z * 3], fill=col); d.rectangle([x - z * 3 // 2, y - z, x + z * 3 // 2, y - z + max(0, z - 1)], fill=col)
        elif name == 'jane':
            o, g, w = at(.985)
            for q in range(9): v = (g * r.uniform(-.4, 1) + w * r.uniform(-.2, 1)); p_ = o + v * r.uniform(8, 26) * S; e_ = p_ + v * r.uniform(3, 7) * S; d.line([tuple(p_), tuple(e_)], fill=r.choice(((255, 236, 170, 255), (255, 196, 84, 255), (255, 255, 240, 255))), width=max(1, round(S)))
    return L
def crop_all(ims, ax, ay):
    bs = [im.getchannel('A').point(lambda v: 255 if v > 0 else 0).getbbox() for im in ims]; bs = [b for b in bs if b]; x0 = min(b[0] for b in bs) - 3; y0 = min(b[1] for b in bs) - 3; x1 = max(b[2] for b in bs) + 3; y1 = max(b[3] for b in bs) + 3
    assert x0 >= 0 and y0 >= 0 and x1 <= ims[0].width and y1 <= ims[0].height, ('frame canvas too small', x0, y0, x1, y1); h = max(ax - x0, x1 - ax); h += h % 2; return ax - h, y0, ax + h, y1 + (y1 - y0) % 2
BASE = lambda T, n: n if n in T else (n[:-2] if n.endswith('_v') else n).replace('_gold', '').replace('_free', '')
def rowsof(T, n): return [r for r in T[BASE(T, n)]['rows'] if not (n.startswith('jacques_free') and r[0].startswith(('range', 'jrange', 'smelee', 'srange')))]
def dense(name, a, n, fps, loop): return 0 if a in ('icons',) else n if loop else n - 1      # how many pictures lie between the others: one after each (a row that repeats: after the last one too)
HALVES = False      # True = also the pictures half way between two others (v66 to v69: twice as many, twice the size, and too smooth for pixel art)
def sheet(name, rows, pool):
    """two master sheets: name.png with the pictures the game counts with, name_half.png with the one that comes half way after each of them"""
    import creatures
    full = [(name, a, i, n) for a, n, *_ in rows for i in range(n)]; half = [(name, a, i + .5, n) for a, n, fps, lp in rows for i in range(dense(name, a, n, fps, lp))] if HALVES else []; ims = pool.map(one, full + half, 4)
    ax, ay = creatures.ANCHOR[name] if name in creatures.ALL else canvas(style_for(name, rows[0][0], 0))[2:]; x0, y0, x1, y1 = crop_all(ims, ax, ay); w, h = x1 - x0, y1 - y0; hero = name in HEROES; T = table(); folder = 'fighters' if hero or name.startswith('angel') else 'enemies'
    def put(ims, R, tag, **more):
        S = Image.new('RGBA', (max(r[1] for r in R) * w, len(R) * h), (0, 0, 0, 0)); k = 0
        for r, (a, n, *_) in enumerate(R):
            for i in range(n): S.paste(ims[k].crop((x0, y0, x1, y1)), (i * w, r * h)); k += 1
        sheets.save(folder, name + tag, S, dict(w=w, h=h, ax=ax - x0, ay=ay - y0, res={'dragon_boss': 2}.get(name, 1.5), rows=[list(r) for r in R], **more))      # res = sheet pixels per game unit; the game draws the dragon larger, so one sprite pixel stays one screen pixel
    R2 = [(a, dense(name, a, n, fps, lp), fps, lp) for a, n, fps, lp in rows if dense(name, a, n, fps, lp)]
    put(ims[:len(full)], rows, '', sf=T[BASE(T, name)]['sf'], **boxes(name, rows), **(dict(hands=hands(name, rows), eyes=eyes(name, rows)) if hero else {}), **(dict(weapon=weapon(name, rows)) if name in ('jones', 'jones_v') else {}), **(dict(mouth=mouth(name, rows)) if name == 'dragon_boss' else {}))
    if HALVES: put(ims[len(full):], R2, '_half', **(dict(hands=hands(name, rows, .5)) if hero else {}), **(dict(mouth=mouth(name, rows, .5)) if name == 'dragon_boss' else {})); return w, h
if __name__ == '__main__':
    import time; T = table(); names = sys.argv[1:] or list(T)
    with Pool(2) as pool:
        for n in names: t = time.time(); print(n, sheet(n, rowsof(T, n), pool), round(time.time() - t, 1), 's', flush=True)
