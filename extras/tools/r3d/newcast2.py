"""v65: Jasper, the professor whose experiments go off in his face, and Jackson, the farmer with a hoe, a lasso and a horse. Styles (both looks), clothes, heads, what they hold, and every pose of their own."""
import math
import numpy as np
from core import *
import attacks
from flesh import strand
from flesh import gait
K = dict; UP = V(0, 1, 0); LF = V(0, 0, 1); T_ = math.tau
GREYH = ('#4a4c56', '#73757f', '#a0a2ab', '#c6c8cf', '#ececf0'); WHITE = ('#7c8698', '#adb6c4', '#dde2e9', '#f3f5f8', '#ffffff'); SKJ = ('#7a4c3e', '#b87f64', '#e4b18d', '#f2c9a8', '#fbe0c6'); BLUEG = ('#123a7a', '#1d5bb4', '#2f86e4', '#66b0f8', '#b4dcff'); BROWNS = ('#2a170c', '#472a17', '#6c4426', '#8f6038', '#b58456')
CYAN = ('#0a5a78', '#12a0c4', '#46e0f4', '#a4f6ff', '#f0ffff'); STEELD = ('#12151c', '#232832', '#3a414f', '#586274', '#8893a8')
JASPER = dict(id='jasper', face=dict(smooth=1, jw=.98, ns=1.45, hl=0, hollow=0, lip=0), lip=(142, 74, 64), mpit=-41, head='madprof', outfit=['labcoat'], weapon='clipboard', near='flask', sleeve='coat', skirt=False, booth=.30, leg=1.03, waist=.92, sw=10.6, cuffmat='boot', handmat='glove', hclear=22, g2=-5, sd=(.26, .96, .10), eyes=None, trailc=((150, 120, 84), (226, 204, 170), (255, 252, 244)),
    c=dict(skin=SKJ, hair=GREYH, tache=('#565863', '#7f818c', '#abadb6', '#ced0d6', '#f0f0f4'), lens=('#5e8fa0', '#93c4d2', '#c6e6ee', '#e6f7fa', '#ffffff'), rim='#1c1a22', top=('#3d5a86', '#5a7fb4', '#86abdc', '#b0ccee', '#dcebfb'), coat=WHITE, tie=('#4a0f16', '#741a22', '#a42c34', '#c84c4c', '#e88880'), vest=('#3a2c24', '#594536', '#7e644e', '#a0846a', '#c4a88c'), pens='#c8323a', pens2='#2a62c8', btn='#8a94a6', board=('#4a2a14', '#754522', '#a46a38', '#c88e56', '#e8b884'), paper=('#a8a498', '#d2cec0', '#f2efe4', '#fbfaf4', '#ffffff'), clip_=('#4c5464', '#7a8496', '#aeb8c8', '#d8e0ea', '#ffffff'), glass=('#6aa0a8', '#a0ccd2', '#d0eef0', '#ecfbfb', '#ffffff'), liq=('#1c6a1c', '#2fa42a', '#5cdc3c', '#a0f868', '#e4ffb8'), cork='#a87848',
           pants=('#26222a', '#3c3842', '#57515e', '#756e7c', '#989120'[:7]), boot=BROWNS, sole='#1a100a', belt='#3a2618', glove=BLUEG, wood_=('#3a2212', '#5e3a20', '#875a34', '#ac7c4c', '#d2a674'), iron_=('#2a2c34', '#474b56', '#6c7280', '#959cac', '#c8ceda'), dark_='#120c0a', grip='#5a3420', b1=('#8a1c1c', '#c83428', '#f0603c', '#ff9a68', '#ffd8b4'), b2=('#4a1c7a', '#7a34b8', '#a85ae4', '#cc90f8', '#ecd0ff'), b3=('#0f5a80', '#1e90c0', '#4cc4ec', '#98e6fc', '#e0fbff')))
JASPER['c']['pants'] = ('#26222a', '#3c3842', '#57515e', '#756e7c', '#98919f')
SOOT = ('#0b0a0c', '#171518', '#262327', '#3a363b', '#575259')
def sooty(st): return dict(st, soot=1, c=dict(st['c'], skin=SOOT, tache=('#121114', '#1f1d21', '#322f35', '#4a464e', '#6a656f'), hair=('#1c1b20', '#34323a', '#54525c', '#7c7a84', '#a8a6b0'), coat=('#4a4a52', '#74757e', '#a0a2aa', '#bcbec6', '#d8dae0') if not st.get('variant') else st['c']['coat'], lens=('#8a8a90', '#b8b8be', '#e4e4e8', '#f6f6f8', '#ffffff') if not st.get('variant') else st['c']['lens']))
SKF = ('#7c4a34', '#ba7a54', '#e6ab7c', '#f4c698', '#fcdcb8'); DENIM = ('#101a38', '#1b2c58', '#2a437e', '#4263a4', '#6e8fc8'); GRN = ('#143a1c', '#22592a', '#36803a', '#58a454', '#8cca80'); HAY = ('#7a5418', '#ae8028', '#dcb04c', '#f0d07a', '#fdeeb4'); ROPE = ('#5e4420', '#8c6a36', '#c09a58', '#deC080'.lower(), '#f4e0ac'); DBR = ('#180e08', '#2c1a0f', '#46301f', '#644732', '#866349')
JACKSON = dict(id='jackson', face=dict(smooth=1, jw=1.12, ns=1.05, hl=0, hollow=0, lip=0), lip=(150, 82, 66), head='strawhat', outfit=['overall65', 'ljacket', 'coilkit'], weapon='hoe', near='coil', sleeve='jkt', fore='jkt', arm='jktarm', skirt=False, booth=.34, leg=1.04, waist=.96, sw=11.4, ar=5.1, lr=6.3, hand=1.08, cuffmat='hemm', hclear=22, g2=-15, blen=56, sd=(-.62, .78, .14), eyes=dict(soft=1, c='#2f86e8', brow='#3a2416'),
    c=dict(jkt=('#3e2010', '#6a3c1c', '#9c6432', '#c68a50', '#e8b880'), jkt2=('#2c160a', '#4e2a14', '#784822', '#a06a38', '#c89460'), zip_=('#6a5a3c', '#9c8a5c', '#d0be88', '#ece0b4', '#ffffff'), skin=SKF, hair=DBR, hat=HAY, band=('#2a170c', '#472a17', '#6c4426', '#8f6038', '#b58456'), straw=('#8a6418', '#c49a34', '#f0d06a', '#fbe89c', '#fff8d0'), top=GRN, checkd=('#0e2a14', '#18421e', '#265e2a', '#3e7c3c', '#66a05c'), pants=DENIM, hemm=('#2c4272', '#46639c', '#6e8cc4', '#98b2de', '#c8d8f2'), brass=('#6a4a14', '#a87a24', '#dcae42', '#f2d070', '#fff0b4'), boot=BROWNS, sole='#1a100a', rope=ROPE, wood_=('#3e2614', '#644022', '#906238', '#b48650', '#d8ae78'), iron_=('#343a44', '#5a6472', '#8c98a8', '#c0cad6', '#f2f6fa'), grip='#5a3420', leather=BROWNS))
# ================================================================================================ what they hold
def _slab(s, mt, c, v, n, hx, hy, hz, rd=.5, off=(0, 0, 0)):
    """a flat thing: v = up along it, n = the side that faces out; off = in its own (across, up, out)"""
    v = norm(v); n = norm(n - v * np.dot(n, v)); w = np.cross(v, n); R = np.stack([w, v, n], 1); s.box(mt, c + R @ V(*off), (hx, hy, hz), R, rd); return R
def facing(b): return (b.s.V0 @ b.s.GR).T @ norm(V(.10, .10, -1))      # towards whoever is looking
def clipboard(b, c, v):
    """a wooden board with a steel clip and a sheaf of notes, always turned so that the notes can be seen"""
    s, m = b.s, b.m; v = norm(v); n = facing(b); o = c + v * 14
    if b.st.get('laptop'): return laptop(b, c, v)
    s.group(); R = _slab(s, m('board'), o, v, n, 9.4, 12.6, 1.0, .9); s.group(); _slab(s, m('paper'), o, v, n, 7.8, 10.6, .6, .3, (0, -.6, 1.1)); pg = s.g; s.group(); _slab(s, m('clip_'), o, v, n, 4.4, 1.5, 1.0, .5, (0, 11.2, 1.7)); s.group(); _slab(s, m('clip_'), o, v, n, 1.8, 1.3, .8, .6, (0, 13.4, 1.5))
    s.tex.append(((pg,), lambda P, N: (lambda q: np.where((np.mod(q[:, 1] + 30, 2.9) < 1.0) & (np.abs(q[:, 0]) < 5.8 - 2.2 * (np.floor((q[:, 1] + 30) / 2.9) % 3 == 1)) & (q[:, 1] < 8.4) & (q[:, 1] > -9), -2, 0))((P - o) @ R))); b.seg = (c + v * 8, c + v * 28)
def laptop(b, c, v):
    """a small computer: open while he stands about, clapped shut when he hits somebody with it"""
    s, m = b.s, b.m; n = facing(b); g = b.p.get('lap', 0); o = c + v * 13
    s.group(); R = _slab(s, m('case'), o, v, n, 11.0, 8.6, .95, .8); s.group()
    if g:      # screen up, facing us
        _slab(s, m('scr'), o, v, n, 9.4, 7.0, .4, .3, (0, 0, .95)); pg = s.g; s.tex.append(((pg,), lambda P, N: (lambda q: np.where((np.mod(q[:, 1] + 30, 2.7) < 1.1) & (q[:, 0] > -7.6) & (q[:, 0] < -1 + 5.4 * np.sin(np.floor((q[:, 1] + 30) / 2.7) * 2.3)), -3, np.where(np.abs(np.hypot(q[:, 0] - 4.8, q[:, 1] - .6) - 2.4) < .7, -2, 0)))((P - o) @ R)))
        k = o - v * 9.0; e = norm(n * .9 - v * .35); s.group(); _slab(s, m('case'), k + e * 5.4, e, norm(v + n * .3), 11.0, 5.6, .8, .7); s.group(); _slab(s, m('key_'), k + e * 5.6, e, norm(v + n * .3), 9.0, 4.0, .3, .2, (0, 0, .9))
        s.under.append(disc([(15.5, (70, 224, 244, 34))], o + n * 3))
    else: _slab(s, m('glow_'), o, v, n, 2.4, 2.4, .3, .3, (0, 0, .95)); s.group(); _slab(s, m('glow_'), o, v, n, 9.6, .5, .3, .2, (0, -7.0, .95))
    b.seg = (c + v * 7, c + v * 24)
def flask(s, m, o, u, liq='liq', k=1.0, lit=0):
    """a conical flask held by the neck: o = where the fingers are"""
    u = norm(u); s.group(.6); s.cone(m('glass'), o - u * 10.4 * k, o - u * 2.4 * k, 5.6 * k, 2.1 * k); s.cone(m('glass'), o - u * 3 * k, o + u * 2.6 * k, 2.0 * k, 1.9 * k); s.box(m('glass'), o - u * 20 * k, (12, 8.6 * k, 12), frame_from(V(1, 0, 0) - u * u[0], u) if abs(u[0]) < .9 else np.eye(3), op=1); g = s.g; s.group(); s.ring(m('glass'), o + u * 2.8 * k, u, 2.1 * k, .8 * k); s.group(); s.cone(m('cork'), o + u * 3.0 * k, o + u * 4.6 * k, 1.5 * k)
    lv = o - u * 5.4 * k; s.tex.append(((g,), lambda P, N: (lambda t: np.where(t < 0, np.where((t > -1.1), -3 if False else m(liq), m(liq)), 0))((P - lv) @ V(0, 1, 0))))
def techbomb(s, m, o, u, k=1.0, col='glow_', kind=0):
    """a round thing of dark steel with a ring that glows. Nobody asks what is in it"""
    u = norm(u); c = o - u * 5.6 * k; s.group(.8); s.ell(m('case'), c, (5.8 * k,) * 3); g = s.g; e = norm(np.cross(u, V(.2, .1, 1))); f = np.cross(u, e); s.tex.append(((g,), lambda P, N: (lambda q: np.where(np.abs(q @ u) < 1.15 * k, m(col), np.where(np.abs(np.abs(q @ u) - 2.2 * k) < .5 * k, -2, np.where((q @ u > 2.4 * k) & (np.abs(q @ f) < .5 * k), -1, 0))))(P - c))); s.group(.5); s.cone(m('iron_'), c + u * 5.0 * k, c + u * 7.4 * k, 2.4 * k, 2.0 * k); s.group(); s.ell(m('led'), c + u * 8.2 * k, (1.4 * k,) * 3)
    s.under.append(disc([(11 * k, (70, 224, 244, 44)), (8 * k, (110, 240, 255, 60))], c))
def nearhand(b, cn, d2):
    """what is in the near hand: pose['near'] overrules the style ('' = nothing)"""
    p, st, s, m = b.p, b.st, b.s, b.m; w = p.get('near', st.get('near')); 
    if not w or p.get('rot') or p.get('dropped') or p.get('two') and w in ('flask', 'coil'): return
    if w == 'flask': (techbomb if st.get('variant') else flask)(s, m, cn + d2 * 1.5 + UP * 1.5, norm(UP + V(.12, 0, -.10)), **({} if st.get('variant') else {}))
    elif w == 'beaker':      # the one for his own face: it bubbles over
        g = p.get('gl', 0); o = cn + d2 * 2 + UP * (3 if not st.get('variant') else 9); u = UP
        if st.get('variant'): techbomb(s, m, o + UP * 1, u, 1.12, 'led')
        else: s.group(.4); s.cone(m('glass'), o - u * 5, o + u * 6, 5.0, 5.2); s.box(m('glass'), o - u * 15, (12, 9, 12), np.eye(3), op=1); s.box(m('glass'), o + u * 15, (12, 8.6, 12), np.eye(3), op=1); gg = s.g; s.tex.append(((gg,), lambda P, N: np.where((P - o)[:, 1] < 2.5 + math.sin(p.get('ph', 0) * 3) + .6 * np.sin(P[:, 0] * 1.4), m('b1'), 0))); s.group(.8); [s.ell(m('b1'), o + V(-2 + 2 * q, 6.6 + 1.2 * math.sin(q * 2 + p.get('ph', 0) * 4), (q % 2) * 2 - 1), (2.0, 1.8, 2.0)) for q in range(3)]
        s.under.append(disc([(16 + 16 * g, (255, 120, 40, 40)), (10 + 11 * g, (255, 190, 90, 66))], o))
    elif w == 'coil': coil(b, cn + d2 * 2, norm(V(.35, .05, -1)), 8.4, 5)
    elif w == 'grab': ropebit(b, cn, d2)
def coil(b, c, ax, r, n, hang=1):
    """rope (or chain) wound up in loops, held at the top"""
    s, m = b.s, b.m; lag, sw = b.g('lag'), b.g('sway'); ch = b.st.get('chain'); g1 = s.g + 1
    for q in range(n):
        k = r * (1 - .07 * (q % 3)); o = c + V(-lag * .22 + .5 * (q % 2), -k * 1.08 * hang, (q - n / 2) * 1.0 + sw * .12)
        if not ch: s.group(); e1 = norm(np.cross(ax, UP)); e2 = np.cross(e1, ax); a_ = q * .16; s.chain(m('rope'), [o + e1 * math.cos(t) * k * (.84 + .05 * q) + UP * math.sin(t) * k * 1.12 for t in np.linspace(a_, a_ + T_, 15)], [1.28] * 15); s.tex.append(((s.g,), lambda P, N, o=o: np.where(np.mod(np.arctan2(P[:, 1] - o[1], P[:, 0] - o[0]) * 5.4 + (P[:, 2] - o[2]) * .8, 2.2) < .75, -1, 0)))
        elif q % 2 == 0: links(s, m, [o + norm(np.cross(ax, UP)) * math.cos(t) * k * .9 + UP * math.sin(t) * k * 1.14 for t in np.linspace(0, T_, 40)], 'chain_', 4.4)
def links(s, m, path, mt, step=4.6, r=1.75, w=.72):
    """a chain along a path: links turned by a quarter from one to the next"""
    P = np.array(path); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(1, int(d[-1] / step)); at = lambda t: V(*[np.interp(t, d, P[:, j]) for j in range(3)])
    for q in range(n):
        a, e = at(q * d[-1] / n), at((q + 1) * d[-1] / n); u = norm(e - a); c = (a + e) / 2; f = norm(np.cross(u, V(.1, .2, 1))) if q % 2 else norm(np.cross(np.cross(u, V(.1, .2, 1)), u)); L = step * .62; s.group(); s.chain(m(mt), [c + u * L, c + u * L * .6 + f * r, c - u * L * .6 + f * r, c - u * L, c - u * L * .6 - f * r, c + u * L * .6 - f * r, c + u * L], [w] * 7)
def ropebit(b, c, d):      # the end of the rope in his fist while the rest of it is in the air (the game draws that)
    s, m = b.s, b.m; s.group(); a, e = c - d * 1, c + V(-1.5 - b.g('lag') * .2, -9.5, -.5)
    if b.st.get('chain'): links(s, m, [a, (a + e) / 2 + V(-1.5, 0, 0), e], 'chain_', 4.0)
    else: s.chain(m('rope'), [a, (a + e) / 2 + V(-1.5, 0, 0), e], [1.25, 1.25, 1.1])
def earth(b, g0, k):      # clods round the place where the hoe has gone in. k = 2: they are still flying
    s, m = b.s, b.m; mt = m('wood_'); s.group(1.2); [s.ell(mt, g0 + V(x, y, z), (r, r * .62, r)) for x, y, z, r in ((-5, .4, -5, 3.0), (3, .6, -8, 3.4), (10, .4, -5, 2.8), (13, .2, 2, 2.4), (-7, .2, 3, 2.3))]
    if k > 1: s.group(.5); [s.ell(mt, g0 + V(x, y, z), (1.6, 1.4, 1.6)) for x, y, z in ((-9, 13, -6), (4, 19, -8), (14, 15, -4), (20, 7, 2))]
def hoe(b, c, v):
    """a long ash handle and a blade that has turned over a lot of ground"""
    if b.p.get('planted'):      # it stands in the ground: the handle, the neck of the blade, and the earth it has thrown up. What is under the ground is not drawn
        s, m = b.s, b.m; v = norm(v); g0 = c + v * (c[1] / max(.2, -v[1])); sk_ = b.st.get('sickle'); top = g0 - v * 74; s.group(); s.chain(m('wood_'), [top, g0 - v * 50, g0 - v * 24, g0 - v * 6], [1.75, 1.65, 1.6, 1.7]); g = s.g
        if sk_: s.group(); [s.cone(m('edge'), g0 - v * q, g0 - v * (q + 1.8), 2.3) for q in (54, 44, 14)]
        else: s.tex.append(((g,), lambda P, N: np.where(np.mod((P - g0) @ v, 11) < 1.1, -1, 0)))
        s.group(.6); s.cone(m('iron_'), g0 - v * 9, g0 + V(0, 1.5, 0), 2.6, 2.8); s.group(); s.quad(m('blade_' if sk_ else 'iron_'), g0 + V(-1, 7, 3.6), g0 + V(-1, 7, -3.6), g0 + V(8, 1, -6.4), g0 + V(8, 1, 6.4), .85); earth(b, g0, b.p['planted']); b.seg = None; return
    if b.st.get('sickle'): return scythe2(b, c, v)
    s, m = b.s, b.m; v = norm(v); L = b.st['blen']; side = norm(np.cross(v, LF)); e = norm(side * b.p.get('edge', 1) + V(0, 0, .12)); e = norm(e - v * (e @ v)); w = np.cross(v, e); a, t = c - v * 26, c + v * (L - 6); s.group(); s.chain(m('wood_'), [a, c - v * 6, c + v * L * .5, t], [1.75, 1.65, 1.6, 1.7]); g = s.g; s.tex.append(((g,), lambda P, N: np.where(np.mod((P - c) @ v + 2.4 * np.sin((P - c) @ e), 11) < 1.1, -1, 0)))
    s.group(.6); s.cone(m('iron_'), t - v * 4, t + v * 2.4, 2.5, 2.3); s.chain(m('iron_'), [t + v * 1, t + v * 4.4 + e * 2.4, t + v * 3.6 + e * 6.4], [1.9, 1.7, 1.5]); s.group(); q = t + v * 3.4 + e * 6.0; f = norm(e * .96 - v * .28); r = norm(np.cross(w, f)); A, B, C, D = q + w * 4.4, q - w * 4.4, q - w * 7.4 + f * 12.4, q + w * 7.4 + f * 12.4; s.quad(m('iron_'), A, B, C, D, .85); bg = s.g; s.tex.append(((bg,), lambda P, N: np.where((P - q) @ f > 9.8, -3, np.where((P - q) @ f < 2, -1, 0)))); b.seg = (c + v * L * .45, t + v * 2 + e * 14 + v * 2)
def scythe2(b, c, v):
    """a small scythe: black handle, orange cord, one hooked blade"""
    s, m = b.s, b.m; v = norm(v); L = b.st['blen']; side = norm(np.cross(v, LF)); e = norm(side * b.p.get('edge', 1) + V(0, 0, .10)); e = norm(e - v * (e @ v)); a, t = c - v * 20, c + v * (L - 8); s.group(); s.chain(m('wood_'), [a, c - v * 4, c + v * L * .45 - e * 1.2, t], [1.7, 1.7, 1.7, 1.9]); s.group(); [s.cone(m('edge'), c + v * q, c + v * (q + 1.8), 2.3) for q in (-5, 5, L * .5, L - 14)]; s.group(.6); s.cone(m('iron_'), t - v * 3.5, t + v * 2, 2.6, 2.8)
    n = 9; P = []
    for k in range(n + 1): u = k / n; r0 = t + v * (1.5 + 6.5 * math.sin(u * 1.9)) + e * (27 * u) - v * 13.5 * u * u; w = 4.6 * (1 - u) ** .7 + .2; P.append((r0 + v * w * .55, r0 - v * w * .95 - e * .8 * w * u))
    s.group(); [s.quad(m('blade_'), P[k][0], P[k + 1][0], P[k + 1][1], P[k][1], .55) for k in range(n)]; bg = s.g; s.group(); s.chain(m('iron_'), [q[0] for q in P[:-1]], [1.0 * (1 - k / n * .7) for k in range(n)]); b.seg = (c + v * L * .45, t + e * 19 + v * 3)
def crate(s, m, o, R, op=1.0, k=1.0, glow=0):
    """the old wooden box: planks, iron corners, a lid on hinges, and in it whatever he needs"""
    q = lambda x, y, z: o + R @ (V(x, y, z) * k); W_, H_, D_ = 15.5, 8.2, 10.4
    for sg, c, h in ((-1, (0, H_, -D_), (W_, H_, 1.1)), (1, (0, H_, D_), (W_, H_, 1.1)), (0, (-W_, H_, 0), (1.1, H_, D_)), (0, (W_, H_, 0), (1.1, H_, D_))): s.group(); s.box(m('wood_'), q(*c), tuple(v * k for v in h), R, .5); s.tex.append(((s.g,), lambda P, N: (lambda d: np.where(np.mod(d[:, 1] + 20, 5.4) < .8, -2, np.where(np.mod(d[:, 0] * .9 + d[:, 2] * .9 + np.floor((d[:, 1] + 20) / 5.4) * 7 + 90, 17) < .6, -1, 0)))((P - o) @ R / k)))
    s.group(); s.box(m('dark_'), q(0, H_ * 1.2, 0), (W_ * .92 * k, H_ * .5 * k, D_ * .92 * k), R, .3)
    for x in (-1, 1):
        for z in (-1, 1): s.group(); s.box(m('iron_'), q(x * W_, H_, z * D_), (1.7 * k, (H_ + .5) * k, 1.7 * k), R, .5)
    if op > .1:      # bits of glass sticking out
        for x, z, h, mt in ((-9, -3, 21, 'b2'), (-3, 4, 23, 'glass'), (3, -4, 20, 'b1'), (9, 3, 22, 'b3'), (6, 6, 19.5, 'liq')): s.group(); s.cone(m(mt), q(x, 10, z), q(x + .6, h - 2, z), 2.3 * k, 1.7 * k); s.group(); s.ell(m('glass'), q(x + .7, h - 1, z), (1.9 * k, 1.2 * k, 1.9 * k), R)
    Rl = R @ rx(100 * op); h_ = q(0, 2 * H_ + .8, D_); c = h_ + Rl @ V(0, 0, -D_ * k); s.group(); s.box(m('wood_'), c, (W_ * 1.04 * k, 1.3 * k, (D_ + .6) * k), Rl, .5); s.group(); [s.box(m('iron_'), c + Rl @ V(x * W_ * .7 * k, .5, 0), (1.6 * k, 1.4 * k, (D_ + 1.1) * k), Rl, .4) for x in (-1, 1)]      # the lid, hinged at the back
# ================================================================================================ clothes
def _coat(b, trim=None, L=26, pocket=True, vest='vest', shirt='top', tie='tie', collar=0):
    """a long open coat with lapels (the white one of a laboratory; or black or grey, with a border)"""
    import outfits
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; tg = b.body_g; c0 = tl(0, 0, 0); lag, sw = b.g('lag'), b.g('sway')
    def f(P, N): d = (P - c0) @ T; w = 2.2 + np.clip(d[:, 1] - 3, 0, 18) * .26; return np.where((d[:, 0] > 2) & (np.abs(d[:, 2]) < w) & (d[:, 1] > 0), np.where((np.abs(d[:, 2]) < 1.5 + .10 * np.clip(14 - d[:, 1], 0, 9)) & (d[:, 1] > 5), m(tie), np.where(d[:, 1] < 11 - np.abs(d[:, 2]) * -.9, m(vest), m(shirt))), 0)
    s.tex.append(((tg,), f)); b.sheet('coat', tl, T, 20.5, 10.6, 7.4, 48, 10.5, 1.8); outfits._coatfront(b, 'coat', L, 12.4, 3.2, 3.4, trim)
    if trim: s.tex.append(((s.g,), lambda P, N: 0 * P[:, 0].astype(int)))
    s.group(1.6); s.cone(m('coat'), p + H @ V(-1.4, 3, 0), p + H @ V(-1.4, -5, 0), 7.4, 8.8); s.group(2.0); s.cone(m('coat'), tl(-1, 21.0, -8.6), tl(-1, 21.0, 8.6), 5.9); s.ell(m('coat'), tl(4.0, 16.8, -8.6), (4.6, 7.0, 4.4), T); s.ell(m('coat'), tl(4.0, 16.8, 8.6), (4.6, 7.0, 4.4), T); s.ell(m('coat'), tl(2.6, 8.6, -8.4), (5.0, 6.6, 3.6), T); s.ell(m('coat'), tl(2.6, 8.6, 8.4), (5.0, 6.6, 3.6), T)
    for z in (-1, 1):
        s.group(.4); A = [tl(5.4, 22.6, z * 4.8), tl(8.8, 18.0, z * 9.0), tl(9.0, 15.2, z * 7.0), tl(9.6, 7.4, z * 2.8), tl(8.8, 17.0, z * 3.0)]; s.quad(m('coat'), A[0], A[1], A[2], A[4], .85); s.tri(m('coat'), A[2], A[3], A[4], .85)
        if trim: s.group(); s.chain(m(trim), [A[0], A[1], A[2], A[3]], [.85, .95, .95, .8])
        if collar: s.group(); s.quad(m('coat'), tl(-6, 21, z * 5.6), tl(5.0, 20, z * 7.6), tl(1.0, 26.6, z * 13.0), tl(-9.4, 30.6, z * 12.0), .9); s.group(); s.chain(m(trim), [tl(5.0, 20.2, z * 7.8), tl(1.2, 26.8, z * 13.2), tl(-9.4, 30.8, z * 12.2)], [.95] * 3)
    if pocket:      # pens in the breast pocket, a deep pocket at each side
        s.group(); s.box(m('coat'), tl(9.0, 11.6, -7.0), (.8, 2.8, 2.7), T, .6); s.group(); s.cone(m('pens'), tl(9.4, 13, -8.0), tl(9.4, 16.6, -8.2), .75); s.group(); s.cone(m('pens2'), tl(9.4, 13, -6.2), tl(9.4, 16.2, -6.2), .75)
    g1 = s.g + 1
    for z in (-1, 1): s.group(); s.box(m('coat'), p + H @ V(5.4 - lag * .12, -7.4, z * 11.4), (3.8, 3.6, .8), H @ ry(z * 24), .8); s.tex.append(((s.g,), lambda P, N: np.where(np.mod(P[:, 1] - p[1] + 4.6, 100) < .9, -2, 0)))
    s.shift(set(range(g1, s.g + 1)), -7.5 * b.k)
    if not trim: [(s.group(), s.ell(m('btn'), p + H @ V(10.2 - lag * .1, y, 3.6), (.8, 1.0, 1.0), H)) for y in (0.5, -5.5)]
def labcoat(b): _coat(b)
def greytrench(b):
    """the other look: a dark grey trench coat with white borders, a standing collar and a broad belt"""
    _coat(b, 'edge', pocket=False, collar=1); s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; lag = b.g('lag'); g1 = s.g + 1; s.group(); s.ell(m('beltm'), tl(.2, 3.4, 0), (9.2, 2.3, 10.4), T); s.group(); s.box(m('edge'), tl(9.6, 3.4, -.4), (.9, 2.5, 2.7), T, .6); s.shift(set(range(g1, s.g + 1)), -5 * b.k)
def pumpcoat(b):
    """Jackson's other look: black, with orange borders, over a black shirt"""
    _coat(b, 'edge', pocket=False, collar=1, tie='edge'); s, m, tl, T = b.s, b.m, b.tl, b.T; s.group(); s.chain(m('straw'), [tl(5.4, 21.5, -5.4), tl(7.4, 20.4, 0), tl(5.4, 21.5, 5.4)], [1.7] * 3); s.group(.4); [s.cone(m('straw'), tl(6.4, 21, z), tl(8.6 + (q % 2), 16.6 - (q * 5 % 3), z * 1.2), 1.0, .4) for q, z in enumerate((-5, -2.6, 0, 2.4, 4.8))]
def cuff65(b, sd, a, el):
    """a turned-back cuff with its border"""
    s, m = b.s, b.m; h = b.arm[sd][2]; d = norm(h - el); r = b.st.get('ar', 4.7); s.group(.6); s.cone(m('coat'), h - d * 5.6, h - d * 1.4, r * .98, r * 1.14)
    if 'edge' in b.st['c']: s.group(); s.ring(m('edge'), h - d * 1.6, d, r * 1.14, .85); s.ring(m('edge'), h - d * 5.6, d, r * 1.0, .75)
def overall65(b):
    """dark blue dungarees over a green checked shirt: a bib with a pocket, two straps with brass buttons"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; tg = b.body_g; c0 = tl(0, 0, 0)
    chk = lambda u, w: np.where((np.mod(u + 60, 4.6) < 1.1) | (np.mod(w + 60, 4.6) < 1.1), m('checkd'), 0)
    s.tex.append(((tg,), lambda P, N: (lambda d: chk(d[:, 1], np.arctan2(d[:, 2], d[:, 0]) * 9))((P - c0) @ T)))
    import outfits
    for sd in (-1, 1) if b.st.get('arm') != 'jktarm' else (): s.tex.append((outfits.Lazy(lambda sd=sd: [b.arm_g[sd]]), lambda P, N, sd=sd: (lambda a, el, h, d: chk(np.where((P - el) @ norm(el - a) < 0, (P - a) @ norm(el - a), (P - el) @ d + 13), (P - el) @ norm(np.cross(d, V(.3, .1, 1))) * 1.0 + 1.6))(*b.arm[sd])))
    s.group(2.0); s.ell(m('pants'), tl(.6, 5.4, 0), (8.6, 5.6, 9.9), T); s.ell(m('pants'), p + H @ V(-.4, -1, 0), (8.2, 6.6, 9.9), H); hg = s.g
    s.group(.8); q = lambda y, z, x=0: tl(8.3 + x + (17 - y) * .06, y, z); s.quad(m('pants'), q(17.2, -5.2), q(17.2, 5.2), q(6, 6.8, .4), q(6, -6.8, .4), 1.3); bg = s.g; s.tex.append(((bg,), lambda P, N: (lambda d: np.where((np.abs(d[:, 1] - 16.2) < .45) & (np.mod(d[:, 2] + 40, 1.6) < .9), m('hemm'), 0))((P - c0) @ T)))
    s.group(); s.quad(m('pants'), q(14.0, -3.1, 1.5), q(14.0, 3.1, 1.5), q(8.6, 2.9, 1.9), q(8.6, -2.9, 1.9), .7); s.group(); s.chain(m('hemm'), [q(14.0, -3.2, 2.3), q(14.0, 3.2, 2.3)], [.5, .5])
    for z in (-1, 1): s.group(.4); s.chain(m('pants'), [tl(8.7, 16.8, z * 4.6), tl(7.0, 21.8, z * 6.6), tl(-1, 24.0, z * 6.8), tl(-8.6, 16, z * 2)], [1.75] * 4); s.group(); s.ell(m('brass'), tl(10.0, 16.2, z * 4.6), (1.0, 1.45, 1.45), T)
    for z in (-1, 1): s.group(); s.ell(m('brass'), tl(5.6, 3.8, z * 9.0), (1.2, 1.1, 1.0), T); s.group(); s.chain(m('hemm'), [p + H @ V(6.6, 1.4, z * 7.0), p + H @ V(3.4, -4.4, z * 10.2)], [.5, .5])
def ljacket(b):
    """a worn tan-brown leather jacket, open over his shirt and dungarees: broad collar, a yoke, a zip down each edge, ribbed waist"""
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; X, U_, Z_ = T[:, 0], T[:, 1], T[:, 2]; c0 = tl(0, 0, 0); lag = b.g('lag'); n = 22; op = .62; J = []
    for r in range(7):      # one sheet round his back, from edge to edge
        t = r / 6; y = 21.6 - 18.4 * t; row = []
        for q in range(n + 1): an = op + (T_ - 2 * op) * q / n; ex = .5 * math.sin(q * 1.9 + r) * t; row.append(tl((8.8 + .5 * math.sin(math.pi * t) + ex) * math.cos(an) - .4 - lag * .05 * t, y, (10.9 + .7 * math.sin(math.pi * t) + ex) * math.sin(an)))
        J.append(row)
    s.group(.9); [s.quad(m('jkt'), J[r][q], J[r][q + 1], J[r + 1][q + 1], J[r + 1][q], 1.0) for r in range(6) for q in range(n)]; g = s.g; s.tex.append(((g,), lambda P, N: (lambda y, z: np.where((np.abs(y - 16.4) < .34) | (np.abs(np.abs(z) - 7.6) < .3) & (y < 16), -2, 0))((P - c0) @ U_, (P - c0) @ Z_)))
    s.group(.5); [s.cone(m('jkt2'), J[6][q], J[6][q + 1], 1.7, 1.7) for q in range(n)]
    for e, z in ((0, 1), (n, -1)):      # the front edges: a zip, a lapel folded back, a pocket
        s.group(.2); s.chain(m('zip_'), [J[r][e] + X * .7 for r in range(1, 7)], [.65] * 6); A, B, C = tl(4.4, 24.6, z * 6.4), tl(10.0, 18.6, z * 7.6), tl(9.6, 12.4, z * 5.0); s.group(.3); s.tri(m('jkt2'), A, B, C, .9); s.group(.3); s.quad(m('jkt2'), tl(8.6, 9.6, z * 7.0), tl(6.4, 9.2, z * 9.8), tl(6.4, 7.0, z * 10.0), tl(8.6, 7.4, z * 7.2), .9)
    s.group(.7); s.chain(m('jkt2'), [tl(5.6, 24.0, 7.0), tl(-1, 25.0, 8.6), tl(-6.6, 24.4, 5), tl(-8.2, 24.0, 0), tl(-6.6, 24.4, -5), tl(-1, 25.0, -8.6), tl(5.6, 24.0, -7.0)], [1.7, 2.2, 2.4, 2.5, 2.4, 2.2, 1.7])
def jktarm(b, sd, a, el):
    s, m = b.s, b.m; h = b.arm[sd][2]; u, d = norm(el - a), norm(h - el); ar = b.st.get('ar', 5); s.group(.8); s.ell(m('jkt'), a + u * .8, (ar * 1.26,) * 3); s.group(.2); s.ring(m('jkt2'), a + u * 4.4, u, ar * 1.12, .6); s.group(.5); s.ell(m('jkt'), el, (ar * .98,) * 3); s.group(.4); s.cone(m('jkt2'), h - d * 3.6, h - d * .6, ar * .94, ar * .98)
def coilkit(b):      # the rope hangs at his belt whenever it is not in his hand
    p, s = b.p, b.s; w = p.get('near', b.st.get('near'))
    if w in ('coil', 'grab') and not (p.get('two') or p.get('rot') or p.get('dropped')) or p.get('nocoil'): return
    g1 = s.g + 1; coil(b, b.pel + b.H @ V(1.0, 1.6, -11.6), norm(V(.18, 0, -1)), 6.6, 4); s.shift(set(range(g1, s.g + 1)), -8 * b.k)
# ================================================================================================ heads
def glint(L_, k, up=2):      # a star of light on each lens, the near one bigger
    def f(size, fr, q=1):
        from PIL import Image; a = np.zeros((size[1], size[0], 4), np.uint8); P = sorted((fr(c) for c in L_), key=lambda p: p[2])
        for j, (x, y, _) in enumerate(P):
            n = int(round((2 + 3 * k - 3 * j) * q)); X, Y = int(round(x + up * q)), int(round(y - up * q))
            for r in range(-n, n + 1):
                al = 255 if abs(r) <= n * .6 else 150
                for X_, Y_ in ((X + r, Y), (X, Y + r)):
                    if 0 <= X_ < size[0] and 0 <= Y_ < size[1]: a[Y_, X_] = (255, 255, 255, al)
            for u, w in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                if n > 4 and 0 <= X + u < size[0] and 0 <= Y + w < size[1]: a[Y + w, X + u] = (255, 255, 255, 255)
        return Image.fromarray(a, 'RGBA')
    return f
def madprof(b):
    """grey hair in every direction, a moustache like a brush, round glasses nobody can see through"""
    import heads
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b, ears=True); fg = b.face_groups[-1]; lag, sw = b.g('lag'), b.g('sway'); bl = b.p.get('blown', 0); vis = s.pt(hl(12, 0, 0))[2] < s.pt(b.hc)[2] + 1
    s.group(1.6); s.ell(m('hair'), hl(-4.2, 3.4, 0), (13.8, 13.4, 15.2), HR); s.ell(m('hair'), hl(18.6, -2.0, 0), (17.6, 19.0, 19), HR, op=1)
    s.group(1.1)      # the crown, then the wild sides
    L_ = [(110, -78, 9), (102, -58, 11), (96, -36, 12), (92, -13, 12.5), (92, 10, 12.5), (95, 33, 12), (100, 56, 11), (110, 78, 9), (128, -84, 12), (134, -52, 12), (132, -20, 12.5), (132, 14, 12.5), (134, 48, 12), (128, 82, 12), (158, -70, 11), (166, -30, 11), (166, 12, 11), (158, 60, 11), (182, -48, 9.5), (188, 0, 9.5), (182, 44, 9.5), (74, -80, 8.5), (74, 80, 8.5), (70, -30, 6), (68, 4, 6.5), (70, 34, 6)]
    for k, (th, ph, L) in enumerate(L_):
        a, f = math.radians(th), math.radians(ph); e = V(math.cos(a), math.sin(a) * math.cos(f), math.sin(a) * math.sin(f)); o = V(-2.2, 2.6, 0) + e * V(12.4, 13.0, 13.4); j = math.sin(k * 5.7); v = e + V(-.10, .20 * j, .22 * math.cos(k * 3.1)) + V(-1.5, .35, 0) * bl; g = V(-.12 - lag * .035, -.10 if not bl else .06, sw * .05); P = hl(*o); strand(s, m('hair'), P, HR @ norm(v), L * (1 + .22 * j) * (1 + .35 * bl), HR @ g + V(0, .02 * b.g('lift'), 0), 3.5, 3, tip=.3)
    s.tex.append(((s.g,), lambda P, N: (lambda q: np.where(np.mod(np.arctan2(q[:, 2], q[:, 1] + 1) * 7 + q[:, 0] * .28 + .6 * np.sin(q[:, 0] * .5), 2.5) < .6, -1, 0))((P - b.hc) @ HR)))
    s.group(1.0)      # the moustache
    for z in (-1, 1): s.chain(m('tache'), [hl(16.6, -6.2, z * .8), hl(16.2, -7.4, z * 3.6), hl(13.8, -9.2 - .6 * bl, z * 7.4), hl(11.4, -9.0 + 2.2 * bl, z * 10.0)], [2.2, 2.7, 2.0, .5])
    tg = s.g; s.tex.append(((tg,), lambda P, N: (lambda q: np.where(np.mod(q[:, 2] * 1.0 + q[:, 1] * .25 + 40, 1.9) < .55, -1, 0))((P - b.hc) @ HR)))
    G = []; tilt = b.p.get('askew', 0); GR_ = HR @ rx(tilt); gd = b.p.get('gdrop', 0); up = 3      # gdrop = how far they have slid down his nose, up = how high they sit (v111)
    for z in (-1, 1):      # bushy brows, lenses, wire
        c = hl(14.0 + .3 * gd, up - .6 - gd + tilt * .05 * z, z * 6.0); n = norm(HR @ V(1, .04, z * .30)); F = frame_from(n, UP); s.group(); s.ring(m('rim'), c, n, 5.7, 1.0); s.group(); s.ell(m('lens'), c + n * .9, (1.1, 4.7, 4.7), F); G.append((s.g, c + n * .9, F)); s.group(); s.cone(m('rim'), c + HR @ V(-1.0, .8, z * 4.6), hl(1.0, .4 + up * .5, z * 14.0), .7); s.group(.8); s.chain(m('tache'), [hl(14.6, up + 5.2 + b.p.get('brow', 0), z * 2.2), hl(14.4, up + 6.8 + 1.4 * b.p.get('brow', 0), z * 6.0), hl(11.6, up + 6.2 + b.p.get('brow', 0), z * 9.8)], [1.0, 1.7, .6])
    s.group(); s.cone(m('rim'), hl(15.4 + .3 * gd, up + .2 - gd, -1.4), hl(15.4 + .3 * gd, up + .2 - gd, 1.4), .75)
    if b.p.get('push'): h_ = b.arm[-1][2]; t_ = hl(17.6 + .3 * gd, up - .4 - gd, 0); s.group(.4); s.cone(m('glove'), h_, h_ + (t_ - h_) * .55 + V(1.2, 0, 0), 2.1, 1.8); s.cone(m('glove'), h_ + (t_ - h_) * .55 + V(1.2, 0, 0), t_, 1.8, 1.3)      # (the finger that pushes them up)
    if vis:
        def shine(z_):
            U = z_.R * b.k
            for g, c, F in G:
                x, y = z_.fr(c)
                if b.st.get('soot'): z_.stroke([(x - 2.6 * U, y - 2.8 * U), (x - .4 * U, y - .2 * U), (x - 1.4 * U, y + .8 * U), (x + 2.2 * U, y + 3.0 * U)], .7 * U, (70, 70, 80), [g]); z_.stroke([(x - .4 * U, y - .2 * U), (x + 2.6 * U, y - 1.4 * U)], .6 * U, (70, 70, 80), [g])      # cracked
                elif b.st.get('variant'): z_.stroke([(x - 2.4 * U, y - .2 * U), (x + .2 * U, y - 2.7 * U)], .85 * U, (150, 160, 176), [g]); z_.oval(x + 1.0 * U, y + 3.0 * U, 2.8 * U, 1.1 * U, (44, 48, 60), [g], .8)      # sunglasses
                else: z_.stroke([(x - 2.6 * U, y + 1.4 * U), (x + 1.6 * U, y - 2.8 * U)], 1.5 * U, (255, 255, 255), [g]); z_.stroke([(x + .2 * U, y + 2.6 * U), (x + 2.8 * U, y + .0 * U)], .7 * U, (255, 255, 255), [g]); z_.oval(x + 1.2 * U, y + 3.2 * U, 3.4 * U, 1.5 * U, (110, 176, 196), [g], .5)
                if gm: z_.oval(x, y, (3.0 + gm * .8) * U, (3.0 + gm * .8) * U, (255, 255, 255) if not b.st.get('variant') else (196, 236, 246), [g], .6)      # the light runs over them
        gm = b.p.get('gleam', 0); s.hd.append(shine)
        if gm: s.over.append(glint([q[1] + q[2] @ V(0, 0, 0) for q in G], gm))
def _hatweave(b, B, c): return lambda P, N: (lambda q: (lambda r, a: np.where(np.abs(np.mod(r * .42, 1) - .5) < .13, -1, np.where((np.mod(a * r * .30 + np.floor(r * .42 + .5) * 1.7, 2.6) < .4), -1, 0)))(np.hypot(q[:, 0], q[:, 2]) + np.clip(q[:, 1], 0, 40) * -1.0 + 30, np.arctan2(q[:, 2], q[:, 0])))((P - c) @ B)
def strawhat(b):
    """an old straw hat, brown hair under it, a straw in the corner of his mouth"""
    import heads
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b, ears=True); lag, sw = b.g('lag'), b.g('sway'); s.group(1.3); s.ell(m('hair'), hl(-2.2, 1.8, 0), (15.2, 13.6, 15.0), HR); s.ell(m('hair'), hl(16.8, -8.2, 0), (15.4, 15.0, 17.2), HR, op=1)
    for a, c, r in [((12.6, 9.6, -7), (15.0, 3.8, -9.8), 2.6), ((13.4, 10, -2), (16.0, 4.6, -4.8), 2.7), ((13.2, 9.6, 3.6), (15.8, 4.8, 1.8), 2.6), ((11.6, 9, 8), (14.2, 4.2, 7.4), 2.5), ((7, 5, -12.4), (8.2, -5.6, -13.8), 2.4), ((7, 5, 12.4), (8.2, -5, 13.6), 2.4), ((-9, -4, -10), (-13 - lag * .2, -12, -11), 3.0), ((-13, -4, -3), (-18 - lag * .3, -12, -4 + sw * .3), 3.2), ((-13, -4, 4), (-18 - lag * .3, -11, 5 + sw * .3), 3.2), ((-8, -4, 11), (-11, -11, 12), 2.8)]: s.cone(m('hair'), hl(*a), hl(*c), r, .6)
    B = HR @ rz(6); c = hl(-1, 8.6, 0); q = lambda x, y, z: c + B @ V(x, y, z); n = 28; W_ = lambda a: 1.5 * math.sin(2 * a + .4) + .7 * math.sin(5 * a) - lag * .10 * math.cos(a) * (math.cos(a) < 0)
    P = [(q(12.5 * math.cos(a), .6, 12.8 * math.sin(a)), q(19 * math.cos(a), .1 + .4 * W_(a), 18.4 * math.sin(a)), q((26.2 + .5 * math.sin(k * 2.7)) * math.cos(a), -.8 + W_(a) * 1.05, (24.0 + .5 * math.sin(k * 3.1)) * math.sin(a))) for k in range(n + 1) for a in (T_ * k / n,)]; s.group(1.0); [(s.quad(m('hat'), P[k][0], P[k + 1][0], P[k + 1][1], P[k][1], 1.0), s.quad(m('hat'), P[k][1], P[k + 1][1], P[k + 1][2], P[k][2], .9)) for k in range(n)]; g1 = s.g; s.group(.3); [s.cone(m('hat'), P[k][2] - (P[k][2] - P[k][1]) * .1, P[k][2] + norm(P[k][2] - P[k][1]) * (1.6 + (k * 7 % 3)) + V(0, .5 * math.sin(k * 5), 0), .6, .3) for k in range(n) if k % 3 != 1]
    s.group(2.2); s.ell(m('hat'), q(-1.0, 6.2, 0), (13.2, 9.8, 13.2), B); s.ell(m('hat'), q(-1.2, 11.0, 0), (10.4, 6.6, 10.2), B); s.ell(m('hat'), q(-1.0, 20.2, 0), (9.6, 4.6, 4.2), B, op=1, k=1.6); s.box(m('hat'), q(0, -9.6, 0), (30, 9.6, 30), B, op=1); g2 = s.g; s.group(); s.ell(m('band'), q(-1.0, 3.4, 0), (14.1, 2.5, 14.1), B); s.tex.append(((g1, g2), _hatweave(b, B, c)))
    if not b.p.get('nostraw'): e = .8 * b.g('sway'); s.group(); s.chain(m('straw'), [hl(14.6, -10.8, .6), hl(20.6, -10.0 + .5 * e, 4.2), hl(26.6, -11.6 + e - lag * .1, 7.4)], [.95, .9, .8]); s.group(.3); [s.cone(m('straw'), hl(26.0, -11.4 + e, 7.1), hl(30.4, -10.8 + y + e, 9.4), 1.1, .35) for y in (-2.6, 0, 2.2)]
def lanternhead(b):
    """a carved pumpkin, and somebody has left the light on"""
    import harvest
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; b.st.setdefault('face_planes', 0); s.group(); s.cone(m('stem'), hl(-2, -10, 0), b.tl(0, 21, 0), 4.2, 5.0); g = harvest.pumpkin(s, m, b.hc + V(0, .6, 0), HR, 15.2, 1.0, 0, stem_sway=b.g('sway') * .4, face=0); b.face_groups.append(g); mo = max(.25, b.g('mouth')); an = max(0, b.g('angry')); F1, F2, F3 = (255, 150, 30), (255, 208, 84), (255, 246, 190); c0 = b.hc + V(0, .6, 0)
    def f(z):
        H = [g]; q = lambda y, zz: z.fr(c0 + HR @ V(math.sqrt(max(4, 16.6 ** 2 * (1 - (y / 14.4) ** 2) - zz * zz)) - .6, y, zz)); dk = (62, 18, 6)
        def cut(P):
            C = np.mean(P, 0); [z.poly([q(*(C + (np.array(p) - C) * w)) for p in P], col, H) for w, col in ((1.30, dk), (1.0, F1), (.74, F2), (.42, F3))]
        for s_ in (-1, 1): cut([(-.4, s_ * 2.6), (1.6 - 1.2 * an, s_ * 2.4), (6.8 - 2.6 * an, s_ * 5.4), (7.4, s_ * 8.4), (4.0 + 1.6 * an, s_ * 10.4), (-.6, s_ * 9.4)])
        cut([(-1.6, 0), (-4.0, -1.8), (-4.0, 1.8)]); o = 1.0 + 3.2 * mo; up = [(-3.4, -10.8), (-5.6, -7.8), (-6.4, -4.4), (-6.4, -3.6), (-8.4, -3.6), (-8.4, -1.2), (-6.6, -1.2), (-6.6, 2.6), (-8.4, 2.6), (-8.4, 5.0), (-6.2, 5.0), (-5.6, 7.8), (-3.4, 10.8)]; lo = [(-7.0 - o * .7, 7.6), (-8.2 - o, 4.2), (-6.4 - o, 4.2), (-6.4 - o, 1.6), (-8.8 - o, 1.6), (-8.8 - o, -1.6), (-8.4 - o, -4.4), (-7.0 - o * .7, -7.6)]; P = up + lo; z.poly([q(y + (.9 if k < len(up) else -.9), zz * 1.05) for k, (y, zz) in enumerate(P)], dk, H); z.poly([q(*p) for p in P], F1, H); z.stroke([q(-7.4 - o * .45 + .028 * zz * zz, zz) for zz in np.linspace(-6.6, 6.6, 11)], (.8 + 1.5 * mo) * z.R * b.k, F2, H, .9)
    s.hd.append(f)
# ================================================================================================ the horse
HORSE = dict(coat='horse', mane='mane', hoof='hoof')
def horse(b, u, mode, demon):
    """a strong brown horse under him: u = 0..1 through its stride (or its breath). mode: stand, run, jump, rear"""
    s, m, p = b.s, b.m, b.p; keep = (s.GR, s.GT); s.place(np.eye(3), V(0, 0, 0)); a = T_ * u; sn, cs = math.sin(a), math.cos(a); bob, pit, nk = .6 * sn, 0., 2 * math.sin(a - .6); M = m('horse'); MN = m('mane'); fx, spots = [], []
    if mode == 'run': bob, pit, nk = 3.0 * math.sin(a - .5), 5.0 * math.sin(a + .7), -10 + 8 * math.sin(a + 1.6)
    if mode == 'jump': bob, pit, nk = 3, (14, 0, -12)[int(u)], (-4, -8, 6)[int(u)]
    if mode == 'rear': bob, pit, nk = 6 * u, 24 * u, 8 * u
    Rb = rz(pit); c = V(-3, 35 + bob, 0); q = lambda x, y, z: c + Rb @ V(x, y, z); rest_ = {(1, -1): 21, (1, 1): 24, (-1, -1): -25, (-1, 1): -21}
    for fr in (1, -1):
        for z in (1, -1):
            if mode == 'run': off = {(1, -1): .50, (1, 1): .62, (-1, -1): 0., (-1, 1): .12}[(fr, z)]; A = gait(u + off, 17, 12, 0, 0, .42); f = V(rest_[(fr, z)] + A[0], A[1], z * 6.6); fl = -38 * min(1, A[1] / 9)
            elif mode == 'jump': k = int(u); f = V(rest_[(fr, z)] + ((10, 16, 6)[k] if fr > 0 else (-6, -14, -2)[k]), ((16, 13, 3)[k] if fr > 0 else (0, 9, 14)[k]), z * 6.6); fl = (-50, -30, 0)[k] if fr > 0 else (-20, -60, -30)[k]
            elif mode == 'rear' and fr > 0: f = V(rest_[(fr, z)] + 10 * u - 3 * z, (26 + 5 * z) * u, z * 6.6); fl = -60 * u
            else: f = V(rest_[(fr, z)], 0, z * 6.6); fl = 0
            hoof = f + V(0, 2.0, 0); pas = hoof + rz(fl) @ V(-1.2, 4.6, 0)
            if fr > 0: sh = q(16, 1, z * 6.2); kn, pas = ik(sh, pas, 14.5, 14.0, V(1, .1, 0)); s.group(1.8); s.cone(M, sh, kn, 7.0, 3.5); s.ell(M, kn, (3.5, 3.6, 3.3)); s.cone(M, kn, pas, 3.0, 2.3)
            else: hp = q(-19, 2, z * 6.4); st_ = hp + V(6.5, -11.5, 0) + (pas - hp) * .12; hk, pas = ik(st_, pas, 11.5, 14.0, V(-1, .15, 0)); s.group(2.2); s.ell(M, hp, (9.4, 11.0, 6.8)); s.cone(M, hp, st_, 8.4, 5.6); s.cone(M, st_, hk, 5.2, 3.1); s.ell(M, hk, (3.2, 3.4, 2.9)); s.cone(M, hk, pas, 2.7, 2.3)
            s.group(.8); s.cone(m('sock'), pas + V(0, .8, 0), hoof + rz(fl) @ V(.4, 1.2, 0), 2.6, 3.1); s.group(); H_ = rz(fl); s.cone(m('hoof'), hoof + H_ @ V(.5, 1.2, 0), hoof + H_ @ V(1.0, -.9, 0), 3.2, 3.7); spots.append((hoof, z))
    s.group(4.5); s.ell(M, q(11, 1.6, 0), (14.0, 12.4, 10.6), Rb); s.ell(M, q(-4, 0, 0), (17, 11.2, 10.6), Rb); s.ell(M, q(-19, 2.6, 0), (12.6, 12.4, 10.8), Rb); bg = s.g; Rn = Rb @ rz(nk); n0 = q(18, 6, 0); nq = lambda x, y, z: n0 + Rn @ V(x, y, z); s.cone(M, q(16, 4, 0), nq(9, 14, 0), 10.0, 7.6); s.cone(M, nq(9, 14, 0), nq(14.5, 26, 0), 7.6, 5.8)
    s.tex.append(((bg,), lambda P, N: (lambda d: np.where((np.abs(np.hypot(d[:, 0] + 19, d[:, 1] - 2) - 10.5) < .5) & (d[:, 0] > -18) | (np.abs(np.hypot(d[:, 0] - 12, d[:, 1] - 2) - 10.6) < .5) & (d[:, 0] < 9) & (d[:, 1] < 6), -1, 0))((P - c) @ Rb)))
    Rh = Rn @ rz(-38 + nk * -.3); h0 = nq(15.5, 28.5, 0); hq = lambda x, y, z: h0 + Rh @ V(x, y, z); s.group(2.4); s.ell(M, hq(0, 0, 0), (7.4, 6.4, 5.6), Rh); s.cone(M, hq(2, -.5, 0), hq(15.5, -2.4, 0), 5.0, 3.6); s.ell(M, hq(16.5, -2.6, 0), (4.0, 3.8, 3.7), Rh); s.ell(M, hq(3, -4.0, 0), (5.4, 4.2, 4.0), Rh); hg = s.g
    if not demon: s.tex.append(((hg,), lambda P, N: (lambda d: np.where((np.abs(d[:, 2]) < 1.5 + .06 * d[:, 0]) & (d[:, 1] > .5) & (d[:, 0] > 1), m('sock'), np.where(d[:, 0] > 15.5, m('muzz'), 0)))((P - h0) @ Rh)))
    for z in (-1, 1): s.group(.8); s.cone(M, hq(-3.6, 4.6, z * 3.0), hq(-5.0, 11.4, z * 4.0), 2.3, .5)
    lag = b.g('lag'); st = (4 if mode == 'run' else 0) + (4 if mode == 'jump' else 0)
    s.group(.5)      # mane and tail
    for k in range(9): t = k / 8; o = nq(4 + 9.4 * t - 5.4 * (1 - t * .5), 6 + 22.5 * t, 0); strand(s, MN, o, Rn @ V(-1, .35, -.42), 13 + 2 * math.sin(k * 2.3), V(-.30 - .16 * st, -.85 + .16 * st, -.10) + V(0, .25 * math.sin(a * (2 if mode == 'run' else 1) + k), 0), 2.6, 4, 1.2, a + k, .3)
    [strand(s, MN, hq(-3.5, 5.4, z), Rh @ V(.6, .5, z * .2), 8.5, V(.2, -1.2, 0), 1.9, 4, .6, a + z, .3) for z in (-1.6, .2, 1.8)]
    for k in range(5): z = (k - 2) * 1.0; strand(s, MN, q(-29.5, 7.4, z), Rb @ V(-1, .7, z * .1), 34 + 3 * (k % 2), V(-.12 - .30 * st, -1.0 + .22 * st, 0) + V(0, .30 * math.sin(a * (2 if mode == 'run' else 1) + k * .5), 0), 2.9, 7, 2.2, a + k * .7, .3)
    def hface(z_):
        H = [hg]; U = z_.R * b.k; x, y = z_.fr(hq(4.4, 1.6, -5.0))
        if demon: z_.oval(x, y, 2.6 * U, 1.9 * U, (60, 0, 0), H); z_.oval(x, y, 2.0 * U, 1.4 * U, (255, 40, 24), H); z_.oval(x + .4 * U, y - .2 * U, .8 * U, .7 * U, (255, 220, 170), H)
        else: z_.oval(x, y, 1.7 * U, 1.8 * U, (22, 14, 12), H); z_.oval(x + .5 * U, y - .6 * U, .55 * U, .55 * U, (240, 236, 230), H)
        x, y = z_.fr(hq(17.4, -1.6, -3.4)); z_.oval(x, y, 1.1 * U, .8 * U, (255, 110, 30) if demon else (40, 22, 20), H); z_.stroke([z_.fr(hq(12.0, -4.6, -3.4)), z_.fr(hq(18.0, -4.4, -3.0))], .6 * U, (30, 16, 14), H, .8)
    s.hd.append(hface); LE = m('strapl'); s.group()      # bridle, reins, saddle
    s.ring(LE, hq(11.5, -1.6, 0), Rh @ V(1, 0, 0), 4.5, .75); s.group(); s.chain(LE, [hq(11.5, -1.4, -4.2), hq(4, -.4, -5.4), hq(-3.4, 3.8, -4.6)], [.7] * 3); s.group(); g = V(17, 46 + bob * .6, -2) ; s.chain(LE, [hq(11.8, -2.4, -4.4), (hq(11.8, -2.4, -4.4) + g) / 2 + V(0, -4.4, -2.0), g], [.65] * 3)
    s.group(2.0); s.ell(m('blank'), q(-3.4, 5.6, 0), (12.4, 8.4, 11.9), Rb); s.ell(m('blank'), q(-3.4, -8.4, 0), (22, 11.4, 22), Rb, op=1); g3 = s.g; s.tex.append(((g3,), lambda P, N: (lambda d: np.where((np.abs(d[:, 0] + 3.4) > 9.6) & (np.abs(d[:, 0] + 3.4) < 10.8), m('edgeb'), 0))((P - c) @ Rb))); s.group(1.6); s.ell(m('strapl'), q(-3, 11.4, 0), (9.0, 3.4, 7.4), Rb); s.ell(m('strapl'), q(5.0, 14.2, 0), (2.4, 3.8, 3.4), Rb); s.ell(m('strapl'), q(-11.4, 14.0, 0), (2.4, 3.8, 5.4), Rb)
    if demon:
        from build3d import axefire
        pts = [s.pt(o + V(0, 1.6, 0)) for o, z in spots]; mn = [s.pt(nq(3 + 10 * t, 9 + 22 * t, 0)) for t in (0, .33, .66, 1)]; tl_ = [s.pt(q(-31 - 4 * t - st * 2 * t, 6 - 14 * t + st * 2.4 * t, 0)) for t in (.2, .6, 1.)]
        s.under.append(blaze(pts, u * 8, 1.0, 1)); s.over.append(blaze(pts, u * 8 + 3, .62, 0)); s.under.append(blaze(mn, u * 8 + 1, 1.05, 1)); s.under.append(blaze(tl_, u * 8 + 2, .9, 1)); s.over.append(disc([(7, (255, 40, 20, 50))], hq(4.4, 1.6, -5)))
    s.place(*keep)
def blaze(pts, i, k, back):
    """tongues of fire standing on a few points: hooves, a mane"""
    from PIL import Image, ImageDraw
    import random
    def f(size, fr, q=1):
        import build3d; A = np.zeros((size[1], size[0], 4), np.uint8); r = random.Random(int(i) * 7 + back); ax, ay = size[0] // 2, size[1] - 80; T = [(np.array((ax + v[0] + r.uniform(-3.4, 3.4), ay - v[1] + r.uniform(-1.5, 2.5))) * q, r.uniform(.65, 1.15), r.uniform(-7, 1)) for v in pts for _ in range(4)]
        for col, z in (((206, 44, 14, 170), 1.0), ((255, 112, 26, 205), .74), ((255, 190, 66, 225), .47), ((255, 246, 196, 235), .22)):
            L = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
            for p, g, w in T: h = 15 * g * k * z * q; b_ = 3.3 * g * k ** .5 * z * q; d.ellipse([p[0] - b_, p[1] - b_, p[0] + b_, p[1] + b_], fill=col); d.polygon([(p[0] - b_, p[1] - b_ * .2), (p[0] + b_, p[1] - b_ * .2), (p[0] + w * z * k * q, p[1] - h)], fill=col)
            B = np.array(L); m_ = B[..., 3] > 0; A[m_] = B[m_]
        return Image.fromarray(A, 'RGBA')
    return f
# ================================================================================================ poses. T = [(frame, pose)...]
G = dict(angry=1, noclear=1, nochest=1); NOMIX = ('near', 'nocoil', 'two', 'edge', 'box', 'soot', 'weapon', 'lap', 'nostraw', 'stage')
def seq(T, i):
    """keys at any frame; hands swing round the shoulder from one to the next, a little softer at both ends"""
    ts = [t for t, _ in T]; j = max(0, max([k for k in range(len(ts)) if ts[k] <= i + 1e-6] or [0])); A = T[j][1]; B = T[min(len(T) - 1, j + 1)][1]; h = (ts[j + 1] - ts[j]) if j + 1 < len(ts) else 1; x = max(0, min(1, (i - ts[j]) / h)); x = .55 * x + .45 * x * x * (3 - 2 * x); c = lambda o: {q: v for q, v in o.items() if q not in NOMIX}; p = dict(attacks.mix(c(A), c(B), x)); p.update({q: v for q, v in A.items() if q in NOMIX}); return p
def step_in(p):
    x = max(0, p.get('px', 0)); p['hf'] = (p['hf'][0] + x * (p['hf'][0] > 18), *p['hf'][1:]); p['hn'] = (p['hn'][0] + x * (p['hn'][0] > 18), *p['hn'][1:]); return p
def ring_(i, a, b_): return int(a <= i <= b_)
# ---- Jasper
def rest_jasper(): return dict(fn=(-4, 0, -8), ff=(5, 0, 8), hn=(15, 38, -19), hf=(18, 42, 13), sd=(.26, .96, .10), lean=3, twist=4, py=-1.0, nod=2, nochest=1, noclear=1, lap=1)
JG = K(G, fn=(-7, 0, -9), ff=(7, 0, 9), px=0, py=-3, lean=4, twist=6, hf=(20, 42, 14), hn=(2, 40, -22), sd=(.30, .95, .08), lag=2)
SLAP1 = [(0, K(JG, twist=-14, hf=(6, 50, 22), sd=(-.10, .99, .1), hn=(6, 40, -21))), (1.8, K(JG, px=-3, py=-4, lean=-3, twist=-34, hip=-8, hf=(-10, 57, 23), sd=(-.72, .68, .15), hn=(12, 42, -20), mouth=.3, lag=-2)), (3, K(JG, fn=(-16, 0, -9, -20), ff=(19, 0, 9), px=7, py=-7, lean=13, twist=24, hip=12, hf=(35, 50, 9), sd=(.95, .28, -.05), hn=(-12, 46, -23), mouth=.8, lag=10, sway=-3)), (4, K(JG, fn=(-16, 0, -9, -22), ff=(20, 0, 9), px=8, py=-8, lean=14, twist=40, hip=16, hf=(29, 44, -3), sd=(.62, .06, -.78), hn=(-14, 45, -23), mouth=.6, lag=8, sway=-4)), (6, K(JG, twist=16, hf=(22, 42, 8), sd=(.42, .72, -.4)))]
SLAP2 = [(0, K(JG, twist=26, hf=(20, 44, 2), sd=(.10, .55, -.82), hn=(-8, 42, -22))), (1.8, K(JG, fn=(-10, 0, -9), ff=(7, 0, 9), px=1, py=-6, lean=6, twist=44, hip=14, hf=(12, 47, -4), sd=(-.45, .42, -.79), hn=(-13, 42, -22), mouth=.3, lag=1, edge=-1)), (3, K(JG, fn=(14, 0, -9), ff=(-15, 0, 9, -20), px=8, py=-8, lean=12, twist=-8, hip=-8, hf=(36, 52, 12), sd=(.93, .32, .18), hn=(4, 42, -23), mouth=.9, lag=10, sway=4, edge=-1)), (4, K(JG, fn=(15, 0, -9), ff=(-15, 0, 9, -22), px=9, py=-8, lean=10, twist=-34, hip=-14, hf=(24, 56, 25), sd=(.28, .50, .82), hn=(10, 40, -22), mouth=.6, lag=8, sway=5, edge=-1)), (6, K(JG, twist=-10, hf=(16, 46, 20), sd=(.12, .95, .3)))]
BONK3 = [(0, K(JG, twist=-10, hf=(10, 62, 20), sd=(-.05, .99, .1), hn=(6, 40, -22))), (2, K(JG, px=-3, py=-1, lean=-11, twist=-20, hf=(-4, 87, 17), sd=(-.42, .90, .05), hn=(14, 42, -22), nod=-7, mouth=.5, lag=-3)), (3.2, K(JG, px=-4, py=1.5, lean=-15, twist=-24, fn=(-8, 0, -9), ff=(9, 5, 9, 12), hf=(-9, 89, 17), sd=(-.70, .71, .05), hn=(18, 42, -21), nod=-9, mouth=.9, lag=-4)), (4, K(JG, fn=(-18, 0, -9, -28), ff=(22, 0, 9), px=11, py=-12, lean=30, twist=18, hf=(37, 41, 6), sd=(.88, -.47, 0), hn=(-14, 48, -24), nod=-6, mouth=1.1, lag=16, lift=8)), (5, K(JG, fn=(-18, 0, -9, -30), ff=(22, 0, 9), px=12, py=-14, lean=33, twist=20, hf=(35, 33, 5), sd=(.74, -.67, 0), hn=(-15, 46, -24), nod=-8, mouth=.8, lag=10, lift=4)), (7, K(JG, px=4, py=-6, lean=14, hf=(26, 40, 10), sd=(.66, .72, 0)))]
AIRBONK = [(0, K(JG, fn=(-10, 7, -8, -30), ff=(9, 11, 8, 6), px=0, py=0, twist=-16, hf=(6, 72, 22), sd=(-.2, .97, .1), hn=(12, 48, -21), lag=2, lift=4)), (1.7, K(JG, fn=(-13, 8, -8, -40), ff=(12, 15, 8, 12), py=0, lean=-11, twist=-30, hf=(-8, 80, 23), sd=(-.70, .70, .1), hn=(18, 50, -19), mouth=.5, nod=-5, lift=6)), (3, K(JG, fn=(-20, 12, -8, -56), ff=(8, 10, 8, -4), px=4, py=0, lean=24, twist=26, hf=(36, 42, 7), sd=(.84, -.53, 0), hn=(-14, 58, -23), mouth=1, nod=-5, lag=11, lift=14)), (5, K(JG, fn=(-16, 10, -8, -46), ff=(7, 10, 8, -4), px=3, py=0, lean=16, twist=20, hf=(28, 36, 8), sd=(.66, -.74, 0), hn=(-10, 50, -23), mouth=.4, lag=7, lift=10))]
CB = dict(hf=(12, 38, 20), sd=(.12, .98, .10), near='')
TOSS = [(0, K({**JG, **CB}, twist=14, hn=(8, 41, -17), nod=6)), (1.2, K({**JG, **CB}, px=-3, py=-4, lean=-3, twist=26, hip=8, hn=(-13, 60, -26), nod=0, lag=-1)), (2.2, K({**JG, **CB}, fn=(-11, 0, -9, -6), ff=(9, 4, 9, 10), px=-6, py=-5, lean=-9, twist=36, hip=14, hn=(-19, 70, -27), nod=-2, mouth=.5, lag=-3)), (3, K({**JG, **CB}, fn=(-17, 0, -9, -26), ff=(20, 0, 9), px=8, py=-8, lean=15, twist=-46, hip=-18, hn=(46, 52, 2), hf=(-4, 38, 23), nod=-3, mouth=.9, lag=13, lift=5, sway=3)), (4, K({**JG, **CB}, fn=(-17, 0, -9, -26), ff=(20, 0, 9), px=8, py=-8, lean=16, twist=-50, hip=-20, hn=(42, 40, 5), hf=(-6, 38, 23), nod=-3, mouth=.6, lag=9, lift=3, sway=3)), (6, K({**JG, **CB}, px=2, py=-4, lean=6, twist=-6, hn=(16, 40, -19)))]
LOB = [(0, K({**JG, **CB}, twist=10, lean=5, hn=(18, 42, -18), nod=8)), (1, K({**JG, **CB}, twist=12, lean=5, hn=(17, 45, -19), nod=7, mouth=.3)), (2.4, K({**JG, **CB}, fn=(-10, 0, -9), ff=(9, 0, 9), px=-3, py=-7, lean=9, twist=30, hip=10, hn=(-14, 34, -26), nod=0, mouth=.4, lag=-1)), (3.3, K({**JG, **CB}, fn=(-12, 0, -9, -8), ff=(11, 0, 9), px=-4, py=-9, lean=12, twist=38, hip=14, hn=(-20, 37, -27), nod=-2, mouth=.7, lag=-3)),
    (4, K({**JG, **CB}, fn=(-17, 0, -9, -26), ff=(19, 0, 9), px=5, py=-3, lean=0, twist=-42, hip=-16, hn=(46, 50, 1), hf=(-4, 38, 23), nod=-8, mouth=1, lag=10, lift=6, sway=3)), (5, K({**JG, **CB}, fn=(-17, 0, -9, -28), ff=(19, 0, 9), px=6, py=-1, lean=-5, twist=-46, hip=-18, hn=(46, 55, 3), hf=(-6, 38, 23), nod=-11, mouth=.7, lag=6, lift=2, sway=3)), (7, K({**JG, **CB}, px=2, py=-4, lean=3, twist=-4, hn=(16, 40, -19)))]
FACE_ = dict(hf=(15, 36, 21), sd=(.05, .99, .10))
BOOM = [(0, K({**JG, **FACE_}, near='beaker', twist=6, lean=2, hn=(19, 42, -15), nod=6, gl=.2)), (1, K({**JG, **FACE_}, near='beaker', twist=4, lean=5, hn=(26, 45, -14), nod=7, gl=.6, mouth=.2)), (2, K({**JG, **FACE_}, near='beaker', twist=2, lean=9, px=1, hn=(28, 47, -13), nod=5, gl=1.2, mouth=.7, brow=2.5, angry=-1)),      # 3: it goes off
    (3, K({**JG, **FACE_}, near='', fn=(-9, 0, -10, -8), ff=(9, 3, 10, 14), px=-5, py=-2, lean=-20, twist=0, hf=(20, 58, 34), hn=(14, 58, -36), sd=(.5, .85, .2), nod=-16, mouth=1.2, blown=1, askew=9, brow=4, lag=-9, lift=14, angry=-1)), (4, K({**JG, **FACE_}, near='', px=-4, py=-3, lean=-9, twist=0, hf=(18, 44, 31), hn=(12, 42, -33), sd=(.4, .9, .2), nod=-5, mouth=.9, blown=1, askew=12, brow=3.4, lag=-3, lift=6, angry=-1)), (5, K({**JG, **FACE_}, near='', px=-3, py=-1.6, lean=0, twist=2, hf=(14, 36, 25), hn=(7, 34, -26), nod=1, mouth=.5, blown=.9, askew=12, brow=3, lag=0, angry=-1)), (6.4, K({**JG, **FACE_}, near='', px=-3, py=-2, lean=1, twist=2, hf=(14, 35, 25), hn=(7, 33, -26), nod=2, mouth=.5, blown=.85, askew=12, brow=3, lag=1, angry=-1)),
    (7, K({**JG, **FACE_}, near='', px=-3, py=-4, lean=9, twist=4, hy=62, hf=(15, 34, 24), hn=(8, 33, -25), nod=6, mouth=.2, blown=.6, askew=5, sway=7, angry=1, shut=1)), (8, K({**JG, **FACE_}, near='', px=-3, py=-4.4, lean=10, twist=-2, hy=-14, hf=(15, 34, 24), hn=(8, 33, -25), nod=7, mouth=.2, blown=.45, askew=-4, sway=-7, angry=1)), (9, K({**JG, **FACE_}, near='', px=-2, py=-4, lean=9, twist=4, hy=56, hf=(15, 35, 23), hn=(8, 34, -24), nod=6, mouth=.2, blown=.25, askew=2, sway=6)), (10, K({**JG, **FACE_}, near='', px=-1, py=-3, lean=5, twist=2, hy=6, hf=(16, 37, 21), hn=(9, 36, -22), nod=4, blown=.1, sway=-3)), (11, K({**JG, **FACE_}, near='', py=-2, lean=3, twist=4, hy=29, hf=(18, 41, 15), hn=(13, 37, -20), nod=2))]
BX = (31, 0, 0); DG = K(G, weapon=None, near='', fn=(-15, 0, -10, -12), ff=(9, 0, 10), px=0, py=-13, lean=37, twist=0, nod=8, box=(*BX, 1.0))
BOXY = [(0, K(JG, weapon=None, near='', twist=10, hf=(-9, 40, 22), hn=(-13, 38, -20), nod=3)), (1, K(JG, weapon=None, near='', py=-4, lean=4, hf=(20, 44, 15), hn=(18, 42, -15), box=(22, 33, 0, 0), nod=5)), (2, K(JG, weapon=None, near='', px=2, py=-12, lean=34, hf=(35, 21, 14), hn=(33, 20, -13), box=(30, 6, 0, 0), nod=6)), (3, K(DG, py=-14, hf=(31, 22, 13), hn=(26, 25, -14), box=(*BX, .3)))] + [
    (4 + k, K(DG, py=-13 - 1.5 * (k % 2), lean=(39, 35, 32, 36, 39, 35, 32, 36)[k], twist=(14, 2, -14, -4, -14, -2, 14, 4)[k], hf=((35, 19, 10), (33, 22, 11), (8, 74, 30), (30, 34, 18))[k % 4] if k < 4 else ((35, 17, 8), (34, 19, 9), (34, 18, 10), (35, 20, 10))[k % 4], hn=((34, 17, -8), (34, 19, -9), (34, 18, -10), (34, 20, -10))[k % 4] if k < 4 else ((33, 19, -10), (31, 24, -13), (4, 74, -32), (26, 34, -20))[k % 4], hx=(1, 0, -1, 0)[k % 4], nod=(9, 6, 2, 6)[k % 4], mouth=.3 + .5 * (k % 4 == 2), lag=(1, 4, 7, 3)[k % 4], lift=(0, 3, 6, 2)[k % 4], sway=3 * math.sin(k * .8))) for k in range(8)] + [
    (12, K(DG, py=-10, lean=26, hf=(28, 26, 13), hn=(24, 28, -15), box=(*BX, .2))), (13, K(JG, weapon=None, near='', py=-4, lean=10, hf=(20, 38, 17), hn=(14, 38, -19)))]
AIRLEGS = [((-11, 8, -8, -36), (10, 12, 8, 6)), ((-12, 9, -8, -40), (11, 14, 8, 8)), ((-14, 10, -8, -46), (12, 16, 8, 12)), ((-20, 12, -8, -56), (9, 11, 8, -4)), ((-20, 12, -8, -54), (8, 10, 8, -6)), ((-16, 10, -8, -46), (8, 10, 8, 0)), ((-13, 9, -8, -36), (10, 12, 8, 6)), ((-12, 8, -8, -36), (9, 11, 8, 4)), ((-12, 8, -8, -36), (9, 11, 8, 4))]
def air(p, i):
    k = int(max(0, min(len(AIRLEGS) - 1, i))); p['fn'], p['ff'] = AIRLEGS[k]; p.update(py=0, px=0, lift=p.get('lift', 0) + 5); return p
JSETS = dict(melee=(SLAP1, 2.4, 4.2), melee2=(SLAP2, 2.4, 4.2), melee3=(BONK3, 3.5, 5.2), jmelee=(AIRBONK, 2.4, 4.1), range=(TOSS, 0, 0), jrange=(TOSS, 0, 0), srange=(LOB, 0, 0), smelee=(BOOM, 0, 0), special=(BOXY, 0, 0))
def jasper(st, anim, i, n, get_):
    if anim == 'dashatk': p = attacks.dash(dict(st, id='john'), anim, i); p.update(weapon=st['weapon'], near=''); return p
    if anim not in JSETS: p = get_(dict(st, id='jasper'), anim, i, n); return p
    T, a, e = JSETS[anim]; p = seq(T, i); p.update(ph=i * .8, two=bool(p.get('two'))); p.setdefault('weapon', st['weapon']); p['trail'] = ring_(i, a, e) if e else 0
    if anim == 'jrange': p = air(p, i)
    return step_in(p)
# ---- Jackson
def rest_jackson(): return dict(fn=(-5, 0, -8), ff=(6, 0, 9), hn=(8, 36, -21), hf=(16, 44, 19), sd=(-.62, .78, .14), lean=2, twist=5, py=-1.0, nochest=1, noclear=1)
HG = K(G, fn=(-9, 0, -10), ff=(9, 0, 10), px=0, py=-5, lean=5, twist=4, two=1, near='', hf=(25, 42, 7), hn=(12, 40, -16), sd=(.70, .70, .08), lag=2); H1 = dict(two=0, near='')
HO1 = [(0, K(HG, twist=-16, hf=(8, 46, 17), sd=(-.35, .92, .15))), (1.8, K(HG, fn=(-10, 0, -10), ff=(10, 4, 10, 10), px=-4, py=-5, lean=-4, twist=-40, hip=-14, hf=(-8, 50, 17), sd=(-.90, .40, .16), mouth=.3, lag=-3)), (3, K(HG, fn=(-20, 0, -10, -24), ff=(23, 0, 10), px=9, py=-10, lean=15, twist=20, hip=14, hf=(33, 43, 7), sd=(.99, .02, .05), mouth=.9, lag=13, sway=-4)), (4, K(HG, fn=(-20, 0, -10, -26), ff=(24, 0, 10), px=10, py=-10, lean=16, twist=44, hip=20, hf=(26, 39, -3), sd=(.62, -.10, -.78), mouth=.7, lag=11, sway=-6)), (6, K(HG, px=5, py=-7, lean=10, twist=38, hf=(18, 40, -4), sd=(.10, .10, -.99), lag=5))]
HO2 = [(0, K(HG, px=3, twist=36, hf=(17, 42, -4), sd=(.0, .22, -.97), edge=-1)), (1.4, K(HG, fn=(-8, 0, -10), ff=(8, 0, 10), px=2, py=-8, lean=9, twist=44, hip=16, hf=(12, 42, -7), sd=(-.40, .20, -.89), edge=-1, mouth=.3, lag=0)), (3, K(HG, fn=(17, 0, -10), ff=(-18, 0, 10, -26), px=10, py=-10, lean=13, twist=-4, hip=-10, hf=(33, 46, 9), sd=(.98, .12, .12), edge=-1, mouth=1, lag=13, sway=4)), (4, K(HG, fn=(18, 0, -10), ff=(-18, 0, 10, -28), px=11, py=-9, lean=10, twist=-36, hip=-18, hf=(20, 50, 17), sd=(.22, .28, .93), edge=-1, mouth=.7, lag=11, sway=7)), (6, K(HG, px=6, py=-7, lean=6, twist=-30, hf=(12, 44, 18), sd=(-.40, .10, .91), edge=-1, lag=5))]
HO3 = [(0, K(HG, px=4, py=-9, lean=16, twist=-26, hf=(6, 32, 17), sd=(-.62, -.40, .5))), (1.5, K(HG, fn=(-12, 0, -10), ff=(10, 0, 10), px=1, py=-15, lean=26, twist=-38, hip=-12, hf=(-6, 26, 18), sd=(-.80, -.58, .16), mouth=.3, lag=1)), (3, K(HG, fn=(-18, 0, -10, -24), ff=(21, 0, 10), px=10, py=-7, lean=6, twist=16, hip=12, hf=(34, 50, 8), sd=(.90, .43, .02), mouth=1, lag=13, lift=-4)), (3.5, K(HG, **H1, fn=(-18, 4, -10, -34), ff=(18, 0, 10), px=9, py=1.5, lean=-9, twist=20, hip=12, hf=(24, 74, 17), hn=(-8, 46, -24), sd=(.36, .93, .05), mouth=.9, lag=9, lift=-8, nod=-9)), (6, K(HG, **H1, px=5, py=0, lean=-12, twist=4, hf=(2, 86, 17), hn=(12, 46, -22), sd=(-.42, .90, .06), lag=2, lift=4, nod=-7, mouth=.4))]
HO4 = [(0, K(HG, **H1, hn=(16, 46, -21), px=2, py=-2, lean=-11, twist=0, hf=(0, 86, 16), sd=(-.44, .90, .03), nod=-6)), (2, K(HG, **H1, hn=(20, 48, -20), fn=(-9, 0, -10), ff=(10, 7, 10, 14), px=-3, py=1, lean=-18, twist=-14, hf=(-8, 88, 16), sd=(-.78, .62, .03), nod=-10, mouth=.6, lag=-4)), (3.4, K(HG, **H1, hn=(22, 50, -20), fn=(-9, 5, -10, -12), ff=(12, 13, 10, 16), px=-2, py=6, lean=-20, twist=-18, hf=(-11, 88, 16), sd=(-.86, .50, .03), nod=-12, mouth=.9, lag=-5, lift=6)), (4.4, K(HG, fn=(-23, 0, -10, -34), ff=(26, 0, 10), px=15, py=-13, lean=34, twist=4, hf=(39, 38, 5), sd=(.88, -.47, 0), nod=-10, mouth=1.2, lag=20, lift=12)), (5.4, K(HG, fn=(-23, 0, -10, -36), ff=(26, 0, 10), px=16, py=-17, lean=41, twist=4, hf=(37, 25, 5), sd=(.84, -.54, 0), nod=-14, mouth=1, lag=13, lift=8)), (6.6, K(HG, fn=(-23, 0, -10, -36), ff=(26, 0, 10), px=16, py=-17, lean=39, twist=4, hf=(37, 26, 5), sd=(.84, -.54, 0), nod=-12, mouth=.6, lag=6, lift=2)), (8, K(HG, px=6, py=-8, lean=17, hf=(26, 36, 8), sd=(.80, .58, .05), lag=2))]
AIRHOE = [(0, K(HG, **H1, hn=(16, 46, -21), fn=(-11, 7, -8, -30), ff=(10, 12, 8, 6), py=0, twist=-10, hf=(8, 74, 18), sd=(-.3, .95, .1), lift=4)), (1, K(HG, **H1, hn=(20, 48, -20), fn=(-14, 8, -8, -42), ff=(13, 16, 8, 12), py=0, lean=-13, twist=-18, hf=(-6, 87, 16), sd=(-.80, .60, .05), nod=-7, mouth=.5, lift=6)), (3, K(HG, fn=(-24, 13, -8, -60), ff=(7, 10, 8, -4), px=5, py=0, lean=28, twist=10, hf=(37, 42, 6), sd=(.86, -.50, 0), nod=-7, mouth=1, lag=12, lift=16)), (5, K(HG, fn=(-18, 11, -8, -48), ff=(6, 10, 8, -6), px=4, py=0, lean=21, twist=12, hf=(29, 32, 6), sd=(.58, -.81, 0), nod=-5, mouth=.5, lag=8, lift=11))]
SH = dict(hf=(15, 45, 20), sd=(-.62, .78, .14), near='grab'); WG = K({**G, **SH}, fn=(-8, 0, -10), ff=(8, 0, 10), px=0, py=-3, lean=3, twist=8, hn=(8, 42, -22), lag=2)
WH1 = [(0, K(WG, twist=16, hn=(-4, 50, -24))), (1.5, K(WG, fn=(-10, 0, -10), ff=(8, 4, 10, 10), px=-4, py=-4, lean=-9, twist=30, hip=10, hn=(-18, 76, -26), nod=-4, mouth=.4, lag=-3)), (3, K(WG, fn=(-17, 0, -10, -26), ff=(20, 0, 10), px=8, py=-8, lean=15, twist=-46, hip=-18, hn=(48, 52, 3), nod=-3, mouth=1, lag=13, sway=3)), (4, K(WG, fn=(-17, 0, -10, -26), ff=(20, 0, 10), px=8, py=-8, lean=16, twist=-50, hip=-20, hn=(47, 46, 7), nod=-3, mouth=.6, lag=9, sway=3)), (6, K(WG, px=3, py=-5, lean=7, twist=-16, hn=(28, 44, -10)))]
WH2 = [(0, K(WG, px=2, twist=-22, hn=(27, 42, -6))), (1.4, K(WG, fn=(-8, 0, -10), ff=(8, 0, 10), px=0, py=-7, lean=8, twist=-46, hip=-14, hn=(18, 34, 3), hf=(8, 42, 23), nod=2, mouth=.3, lag=0)), (3, K(WG, fn=(15, 0, -10), ff=(-15, 0, 10, -22), px=7, py=-8, lean=9, twist=-14, hip=6, hn=(46, 50, -8), nod=-2, mouth=1, lag=12, sway=-4)), (4, K(WG, fn=(15, 0, -10), ff=(-15, 0, 10, -24), px=8, py=-7, lean=4, twist=24, hip=16, hn=(34, 52, -32), nod=-3, mouth=.6, lag=9, sway=-5)), (6, K(WG, px=3, py=-4, lean=1, twist=22, hn=(2, 50, -29)))]
WH3 = [(0, K(WG, twist=20, lean=-2, hn=(-10, 70, -27), nod=-3)), (1.2, K(WG, twist=26, lean=-6, px=-2, hn=(-17, 80, -26), nod=-4, mouth=.4)), (2.2, K(WG, twist=18, lean=-5, px=-3, hn=(-6, 87, -24), nod=-5, mouth=.5)), (3.6, K(WG, fn=(-11, 0, -10, -6), ff=(10, 7, 10, 14), px=-7, py=-3, lean=-17, twist=40, hip=16, hn=(-21, 72, -27), nod=-6, mouth=.9, lag=-5)), (4.8, K(WG, fn=(-22, 0, -10, -32), ff=(25, 0, 10), px=13, py=-12, lean=23, twist=-52, hip=-22, hn=(50, 48, 4), nod=-7, mouth=1.2, lag=18, lift=8, sway=4)), (6, K(WG, fn=(-22, 0, -10, -32), ff=(25, 0, 10), px=13, py=-12, lean=24, twist=-55, hip=-22, hn=(48, 40, 7), nod=-7, mouth=.8, lag=12, lift=5, sway=4)), (8, K(WG, px=5, py=-6, lean=9, twist=-12, hn=(24, 42, -14)))]
FLURRY = [(0, K(WG, twist=14, lean=0, hn=(-8, 72, -25)))] + [(1 + k, K(WG, fn=(-11, 0, -11), ff=(11, 0, 11), py=-8 - 2 * (k % 2), lean=7 + 4 * math.sin(k * T_ / 5), twist=26 * math.cos(k * T_ / 5), hn=(2 + 24 * math.cos(k * T_ / 5 + .5), 62 + 24 * math.sin(k * T_ / 5 + 1.9), -27), nod=2, hx=1.2 * math.cos(k * T_ / 5), mouth=.6 + .4 * (k % 2), lag=8 * math.cos(k * T_ / 5 + 2), sway=8 * math.sin(k * T_ / 5), lift=5)) for k in range(10)] + [(11, K(WG, py=-4, twist=2, hn=(18, 46, -20)))]
CAST = [(k, K(WG, twist=18 + 6 * math.sin(k * 1.6), lean=-4, hn=(-10 + 6 * math.cos(k * T_ / 4), 85 + 2 * math.sin(k * T_ / 4), -24 + 3 * math.sin(k * T_ / 4)), nod=-3, mouth=.2)) for k in range(4)] + [(4, K(WG, fn=(-11, 0, -10, -6), ff=(9, 4, 10, 10), px=-6, py=-4, lean=-14, twist=38, hip=14, hn=(-21, 72, -27), nod=-4, mouth=.7, lag=-4)), (5, K(WG, fn=(-20, 0, -10, -30), ff=(23, 0, 10), px=11, py=-10, lean=19, twist=-50, hip=-20, hn=(49, 51, 3), nod=-5, mouth=1.1, lag=16, lift=6, sway=4)), (6, K(WG, fn=(-20, 0, -10, -30), ff=(23, 0, 10), px=10, py=-10, lean=17, twist=-48, hip=-19, hn=(48, 49, 4), nod=-4, mouth=.7, lag=10, sway=4)), (7, K(WG, fn=(-17, 0, -10, -16), ff=(20, 0, 10), px=5, py=-10, lean=3, twist=-14, hn=(33, 46, -17), nod=-1, mouth=.4, lag=4)),
    (8, K(WG, fn=(-16, 0, -10), ff=(19, 0, 10, 10), px=-3, py=-11, lean=-10, twist=12, hn=(14, 45, -24), nod=2, mouth=.8, lag=-2, sway=-3)), (9, K(WG, fn=(-17, 0, -10), ff=(19, 0, 10, 14), px=-8, py=-14, lean=-19, twist=34, hip=12, hn=(-16, 44, -27), nod=4, mouth=1, lag=-5, lift=4, sway=-4)), (10, K(WG, fn=(-15, 0, -10), ff=(16, 0, 10, 8), px=-6, py=-10, lean=-13, twist=28, hn=(-13, 46, -26), nod=3, mouth=.5, lag=-2)), (11, K(WG, py=-4, twist=10, hn=(4, 42, -23)))]
WHIS = [(0, K(WG, near='', twist=6, hn=(12, 46, -18), nod=2)), (1.2, K(WG, near='', nostraw=1, py=-1, lean=-1, twist=2, hn=(20, 60, -8), nod=-2, mouth=0)), (2, K(WG, near='', nostraw=1, py=-.4, lean=-4, twist=2, hn=(20.5, 60.4, -7.4), nod=-7, mouth=.1, hyy=.4)), (3, K(WG, near='', nostraw=1, py=0, lean=-5, twist=2, hn=(20.5, 60.6, -7.4), nod=-9, mouth=.1, hyy=.8)), (4, K(WG, near='', nostraw=1, py=0, lean=-5, twist=2, hn=(20.5, 60.6, -7.4), nod=-8, mouth=.1, hyy=.3)), (5, K(WG, near='', nostraw=1, py=-.4, lean=-3, twist=2, hn=(20.5, 60.2, -7.4), nod=-5, mouth=.1)), (6.4, K(WG, near='', py=-3, lean=4, twist=6, hn=(14, 44, -19), nod=1)), (9, K(WG, near='', py=-6, lean=8, twist=6, hn=(13, 40, -20), nod=2))]
FSETS = dict(melee=(HO1, 2.4, 4.3), melee2=(HO2, 2.4, 4.3), melee3=(HO3, 2.4, 4.3), melee4=(HO4, 3.8, 5.5), jmelee=(AIRHOE, 2.4, 4.2), range=(WH1, 0, 0), range2=(WH2, 0, 0), range3=(WH3, 0, 0), jrange=(WH1, 0, 0), smelee=(FLURRY, 0, 0), srange=(CAST, 0, 0), special=(WHIS, 0, 0))
def jackson(st, anim, i, n, get_):
    if anim == 'dashatk': p = attacks.dash(dict(st, id='john'), anim, i); p.update(weapon='hoe', near='', edge=1); p = p if not st.get('ride') else astride(p, anim, i, n); return p
    if anim not in FSETS: p = dict(get_(dict(st, id='jackson'), anim, i, n)); return p if not st.get('ride') else astride(p, anim, i, n)
    T, a, e = FSETS[anim]; p = seq(T, i); p.update(ph=i * .8, two=bool(p.get('two')), weapon='hoe'); p['trail'] = ring_(i, a, e) if e else 0
    if st.get('ride'): return astride(p, anim, i, n)
    if anim == 'jrange': p = air(p, i)
    return step_in(p)
def astride(p, anim, i, n):
    """the same blows from the saddle: his legs hold on to the horse, everything above the belt does the work"""
    run = anim == 'walk'; u = (i / n) % 1 if anim in ('stand', 'walk') else i / max(1, n); a = T_ * u; bob = 3.0 * math.sin(a - .9) if run else .6 * math.sin(a) if anim == 'stand' else 0.; mode = 'run' if run else 'stand'
    if anim in ('jump',): mode, u, bob = 'jump', min(2, i), 3.
    if anim in ('jmelee', 'jrange', 'djatk'): mode, u, bob = 'jump', 1, 3.
    if anim == 'djump': mode, u, bob = 'jump', (0, 1, 1, 2)[int(min(3, i))], 3.
    if anim == 'dashatk': mode, bob = 'run', 1.5 * math.sin(a * 2); u = (u * 2) % 1
    if anim in ('melee4', 'range3') : k = max(0, 1 - abs(i - 2.6) / 2.4); mode, u, bob = ('rear', k, 6 * k) if k > 0 else ('stand', 0, 0)
    ly = p.get('lean', 0); [p.pop(q, None) for q in ('px', 'hip', 'rot', 'gx', 'flip')]; p.update(fn=(5, 2, -15.5, 8), ff=(6, 2, 15.5, 8), py=0, gy=12.5 + bob, lean=max(-14, min(24, ly * .62)) + (6 if run else 0), noclear=1, nochest=1, horse=(u, mode), floor=0, nocoil=0)
    if run: p['hf'] = (15, 44, 19); p['hn'] = (18, 38 + 1.4 * math.sin(a), -13); p['sd'] = (-.62, .78, .14); p['twist'] = 3 * math.sin(a)
    if anim in ('stand', 'jump', 'hurt', 'djump'): p['hn'] = (18, 38, -13)
    p['_ride'] = 1; return p
def after(b):
    """what belongs to the picture besides the body: the box on the floor, the horse"""
    p, s, m = b.p, b.s, b.m
    if p.get('box'): x, y, z, op = p['box']; keep = (s.GR, s.GT); s.place(np.eye(3), V(0, 0, 0)); crate(s, m, V(x, y, z), ry(-14), op, .92); s.place(*keep)
    if p.get('horse'): horse(b, *p['horse'], bool(b.st.get('demon')))
# ---- blocks and victories (used by guard.py)
FEET = dict(fn=(-12, 0, -9, -10), ff=(9, 0, 9), px=-2, py=-7, angry=1, noclear=1, nochest=1)
BLOCKS = dict(jasper=K(FEET, lean=4, twist=6, hf=(27, 42, 7), hn=(17, 37, -17), sd=(.10, .99, .02), nod=5, near=''), jackson=K(FEET, lean=5, twist=-8, hip=-4, two=1, near='', hf=(27, 40, 6), sd=(.22, .97, .05), nod=4))
def wins(sway, STANCE):
    BD = dict(hf=(20, 38, 18), sd=(.14, .98, .1), near='')
    WJ = K({**STANCE, **BD}, py=0, lean=-2, twist=0, hn=(-7, 37, -24), nod=1, lag=1)
    UPG = dict(hn=(20, 61, -14), brow=.5, push=1)      # one finger on the bridge, between the lenses
    A = [K({**STANCE, **BD}, py=-2, lean=6, hn=(8, 40, -22), nod=12, gdrop=2.2), K({**STANCE, **BD}, py=-2, lean=6, hn=(19, 53, -19), nod=12, gdrop=2.2), K({**STANCE, **BD, **UPG}, py=-2, lean=5, nod=11, gdrop=2.2), K({**STANCE, **BD, **UPG}, py=-1.4, lean=3, nod=7, gdrop=1.1), K({**STANCE, **BD, **UPG}, py=-1, lean=1, nod=3, gdrop=0), K({**STANCE, **BD, **UPG}, py=-1, lean=1, nod=2, gdrop=0),
        K({**STANCE, **BD}, py=-.5, lean=0, hn=(14, 50, -22), nod=1, gleam=1), K(WJ, gleam=2), K(WJ, gleam=3), K(WJ, gleam=2), K(WJ, gleam=1)] + sway(WJ, 4, nod=.6)
    HOE = dict(weapon=None, dropped='hoe', planted=1, drop=(44.3, 23, 10, .24, -.97, .0), near='')
    WF = K({**STANCE, **HOE}, fn=(-9, 0, -9), ff=(9, 0, 10), py=0, lean=-5, twist=0, hf=(15, 46, -7), hn=(16, 51, 6), nod=-3, smug=1, nostraw=1, lag=1)
    B = [K(STANCE, py=-2, lean=3, near='', hf=(18, 44, 18), sd=(-.55, .82, .14), hn=(8, 38, -21), nod=3), K(STANCE, py=1, lean=-7, near='', two=1, hf=(18, 74, 14), sd=(-.42, .90, .1), nod=-5, lag=-2, angry=1), K(STANCE, py=1, lean=-9, near='', two=1, hf=(14, 77, 14), sd=(-.70, .71, .1), nod=-6, lag=-3, angry=1),
        K(STANCE, py=1, lean=-4, near='', two=1, hf=(26, 76, 13), ang=84, sd=(.10, .99, .1), nod=-4, lag=0, angry=1), K(STANCE, fn=(-10, 0, -9), ff=(11, 0, 10), py=-2, lean=6, near='', two=1, hf=(38, 66, 11), ang=24, sd=(.91, .41, .1), nod=-1, lag=5, angry=1, mouth=.3, trail=1), K(STANCE, fn=(-11, 0, -9), ff=(13, 0, 10), py=-5, lean=16, near='', two=1, hf=(38, 53, 10), ang=-40, sd=(.75, -.62, .2), nod=1, lag=7, angry=1, mouth=.5, trail=1),      # up over his head and down in front of him
        K({**STANCE, **HOE}, fn=(-11, 0, -9), ff=(13, 0, 10), py=-7, lean=20, hf=(38, 44, 9), hn=(10, 33, -19), nod=2, lag=7, angry=1, mouth=.5, planted=2), K({**STANCE, **HOE}, fn=(-11, 0, -9), ff=(13, 0, 10), py=-8, lean=21, hf=(38, 43, 9), hn=(12, 34, -18), nod=3, lag=4, angry=1),
        K({**STANCE, **HOE}, py=-3, lean=8, hf=(30, 42, 13), hn=(18, 38, -16), nod=3, nostraw=1), K({**STANCE, **HOE}, py=-1, lean=0, hf=(22, 47, 4), hn=(22, 49, -11), nod=0, nostraw=1), K(WF, smug=0, nod=0), K(WF, nod=-1)] + sway(WF, 4, nod=.8)
    return dict(jasper=A, jackson=B)
# ================================================================================================ the other looks
DGREY = ('#15171c', '#272a32', '#3c404b', '#565b68', '#787e8e'); EDGEW = ('#8a90a0', '#bcc2ce', '#eef0f4', '#fbfcfd', '#ffffff'); BLK3 = ('#07070a', '#101015', '#1b1b22', '#2b2b35', '#444452'); ORNG = ('#7a2c06', '#bc4e0c', '#f47a1c', '#ffa650', '#ffd49c')
JASPER_V = dict(JASPER, variant=1, laptop=1, outfit=['greytrench'], arm='cuff65', trailc=((16, 120, 160), (90, 220, 240), (232, 255, 255)), c=dict(JASPER['c'], coat=DGREY, edge=EDGEW, beltm=('#0c0d11', '#17191f', '#262932', '#3a3e4a', '#5a6070'), top=('#101216', '#1c1f26', '#2c303a', '#424856', '#626a7c'), vest=('#0c0d11', '#17191f', '#242730', '#363a46', '#505666'), tie=CYAN, pants=('#0e1014', '#1a1d24', '#292d37', '#3d4350', '#5a6272'), boot=('#0a0a0d', '#16171c', '#26282f', '#3c3f49', '#5e6270'), sole='#060608', belt='#1a1c22', glove=('#0c0d11', '#1a1c22', '#2c303a', '#464c5a', '#6c7486'), case=STEELD, scr=CYAN, key_=('#0c0e13', '#181b22', '#272b35', '#3a404d', '#586072'), glow_=CYAN, led=('#7a0c10', '#c81c1c', '#ff4030', '#ff8a70', '#ffe0d4'), rim='#0c0c10', lens=('#050507', '#09090d', '#101117', '#1c1e27', '#3c404e'),
    wood_=('#14161c', '#262a33', '#3c424f', '#586072', '#8892a6'), iron_=('#0f5a74', '#1a8caa', '#40c8e0', '#94eefa', '#e6fdff')))
JACKSON_V = dict({k_: v_ for k_, v_ in JACKSON.items() if k_ != 'arm'}, variant=1, fore='coat', chain=1, sickle=1, demon=1, head='lanternhead', eyes=None, mouthk=None, face_planes=0, outfit=['pumpcoat', 'coilkit'], arm='cuff65', sleeve='coat', blen=52, handmat='glove', cuffmat='boot', trailc=((150, 54, 10), (255, 150, 40), (255, 240, 190)),
    c=dict(JACKSON['c'], skin=ORNG, pump=('#7a2a06', '#b84a0c', '#ee7a1c', '#ffa448', '#ffd08a'), stem=('#24361a', '#3c5628', '#5c7c3a', '#82a456', '#b0cc84'), coat=BLK3, edge=ORNG, top=BLK3, vest=('#0a0a0d', '#131318', '#1e1e26', '#2e2e3a', '#464656'), tie=ORNG, pants=('#0c0b0e', '#17161b', '#24232a', '#36343f', '#524f5e'), boot=BLK3, sole='#050506', glove=('#0a090c', '#17151a', '#28252d', '#403c48', '#625c6c'), chain_=('#2c303a', '#525866', '#868e9e', '#b8c0ce', '#eef2f8'), wood_=('#0e0c10', '#1c191f', '#2e2a32', '#46414c', '#686170'), iron_=('#1c1e26', '#343842', '#545a68', '#7c8494', '#b0b8c6'), blade_=('#5a6270', '#8a94a4', '#c4ccd8', '#eaeef4', '#ffffff'), belt='#141318'))
HC = dict(horse=('#3c1e10', '#61351c', '#8a502c', '#ac7244', '#d09a66'), mane=('#120b09', '#1f1410', '#33221a', '#4c362a', '#6e5240'), hoof=('#1a1412', '#2c2320', '#443733', '#615049', '#857068'), sock=('#8a8070', '#b8ae9c', '#e4dccb', '#f4efe4', '#ffffff'), muzz=('#2c1a14', '#46302a', '#644a42', '#82665c', '#a68a7e'), strapl=('#24130a', '#422513', '#663c20', '#8a5832', '#b07c4e'), blank=('#4a1010', '#7a1c1a', '#ac3028', '#d05040', '#ee8c74'), edgeb='#e8c060')
HD = dict(horse=('#060508', '#0f0d12', '#1b1820', '#2c2834', '#48424f'), mane=('#3a0c04', '#7a1e08', '#c83c10', '#f47024', '#ffb45c'), hoof=('#2c0a04', '#6a1a08', '#c0401a', '#f07c34', '#ffd080'), sock=('#1c0a08', '#34120c', '#5a1c10', '#8a3018', '#c05428'), muzz=('#0a080c', '#16131a', '#26222c', '#3a3542', '#565060'), strapl=('#1a0c08', '#341610', '#54241a', '#783828', '#a0543c'), blank=('#0a090d', '#15131a', '#231f2a', '#36303f', '#50495c'), edgeb='#f47a1c')
RIDE = dict(JACKSON, ride=1, c=dict(JACKSON['c'], **HC)); RIDE_V = dict(JACKSON_V, ride=1, c=dict(JACKSON_V['c'], **HD))
def style(name, anim, i):
    st = dict(jasper=JASPER, jasper_v=JASPER_V, jackson=JACKSON, jackson_v=JACKSON_V, jackson_ride=RIDE, jackson_ride_v=RIDE_V)[name]
    return sooty(st) if name.startswith('jasper') and anim == 'smelee' and 3 <= i < 9.5 else st
import outfits, heads
for f_ in (labcoat, greytrench, pumpcoat, overall65, ljacket, coilkit): setattr(outfits, f_.__name__, f_)
for f_ in (madprof, strawhat, lanternhead): setattr(heads, f_.__name__, f_)


