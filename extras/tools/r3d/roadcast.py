"""The people one meets on The Road between two stages (v68): the hooded old man, the dodgy dealer. And Jack's little helper, who walks behind the fighter.
    python3 extras/tools/r3d/roadcast.py      -> art/road/ and art/effects/littlejack, then tools/pack.py"""
import sys, os, math
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]
import build3d, cast, moves, finish, hd, heads, outfits, styles as Y, sheets, harvest
from core import *
from PIL import Image
from creatures import Mats, Scene
T_ = 2 * math.pi
# ---- the old man: a brown hooded cloak, a long white beard, kind eyes
def kindhood(b):
    heads.hood(b); s, m, hl, HR = b.s, b.m, b.hl, b.HR; sw, lag = b.g('sway'), b.g('lag'); s.group(2.0); s.ell(m('beard'), hl(8.4, -14.4, 0), (6.4, 5.2, 8.4), HR); s.cone(m('beard'), hl(9.6, -16, 0), hl(12.2, -26, sw * .3), 6.4, 3.8); s.cone(m('beard'), hl(12.2, -26, sw * .3), hl(12.4, -33, sw * .8), 3.8, .7)
    for z in (-1, 1): s.cone(m('beard'), hl(3.4, -6.5, z * 11.4), hl(7.4, -14.6, z * 6.4), 2.9, 3.6)
    s.group(.8)
    for z in (-1, 1): s.chain(m('beard'), [hl(16.0, -7.8, z * .7), hl(15.4, -9.0, z * 5), hl(12.6, -12.4, z * 8.6)], [1.5, 1.9, .5]); s.cone(m('beard'), hl(14.6, 3.4, z * 3.0), hl(12.4, 3.6, z * 9.0), 1.4, .9)
heads.kindhood = kindhood
def pilgrim(b):
    outfits.cassock(b); outfits.mantle(b); s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; b.sheet('hood', tl, T, 20, 11.4, 8.0, 50, 11.4, 1.9); s.group(.8); s.ell(m('cord'), tl(.3, 2.8, 0), (8.6, 1.6, 9.4), T); s.group(); s.chain(m('cord'), [tl(8.6, 2.4, -2), tl(9.8, -4, -2.6), tl(9.4, -11, -2.2)], [.9, .9, 1.4]); s.shift({s.g}, -10 * b.k)
outfits.pilgrim = pilgrim
WHITE = ('#8c8c98', '#b8b8c2', '#dcdce2', '#f0f0f4', '#ffffff'); BROWN = ('#2c1a10', '#4a2e1c', '#6b462c', '#8a6040', '#ac825c')
STRANGER = Y.S('stranger', face=dict(gaunt=.5, ch=1.1, ns=1.3, br=1.0, jw=.92), head='kindhood', outfit=['pilgrim'], sleeve='top', wide=True, skirt=False, k=1.0, booth=.4, leg=1.0, hclear=22, cuffmat='top', eyes=dict(soft=1, c='#6aa0c8', brow='#e6e6ee'),
               c=dict(skin=Y.OLD, hair=WHITE, beard=WHITE, hood=BROWN, hoodin='#1c100a', top=('#3a2616', '#5a3e26', '#7c5a3a', '#9a7650', '#bc9a72'), cord=('#6a5024', '#a07c38', '#d0a850', '#e8c878', '#f8e4a8'), pants='#4a3420', boot='#3a2416', sole='#1c120a', belt='#4a2e1c', grip='#5a3420'))
# ---- the dealer: top hat, tails, a curled moustache, a grin
def tophat(b):
    s, m, hl, HR = b.s, b.m, b.hl, b.HR; heads.base(b, ears=True); s.group(1.4); s.ell(m('hair'), hl(-2.0, 2.6, 0), (15.0, 14.4, 15.0), HR); s.ell(m('hair'), hl(16.6, -6.4, 0), (15.6, 16.0, 17.2), HR, op=1); B = HR @ rz(5) @ rx(-5)
    s.group(1.0); s.ell(m('hat'), hl(-.6, 9.6, 0), (22, 1.9, 20), B); s.group(.5); s.cone(m('hat'), hl(-1.0, 10, 0), hl(-3.0, 34, -1.6), 13.8, 15.4); s.box(m('hat'), hl(-3.6, 47.4, -1.8), (26, 13, 26), B, 1.0, op=1, k=.6); s.group(); s.cone(m('band'), hl(-1.2, 12.0, 0), hl(-1.4, 15.6, -.2), 14.6, 14.8)
    s.group(.6)
    for z in (-1, 1): s.chain(m('hair'), [hl(16.0, -8.6, z * .6), hl(15.8, -9.6, z * 4.6), hl(13.8, -9.4, z * 9.0), hl(12.6, -5.6, z * 11.4), hl(13.8, -3.6, z * 10.0)], [1.5, 2.0, 1.5, 1.0, .5]); s.cone(m('hair'), hl(14.6, 3.0, z * 2.8), hl(12.6, 6.0, z * 9.4), 1.3, .7)
    s.group(.5); s.cone(m('hair'), hl(11.6, -15.6, 0), hl(14.4, -20.6, 0), 2.2, .5)
heads.tophat = tophat
def tailcoat(b):
    s, m, tl, T, H, p = b.s, b.m, b.tl, b.T, b.H, b.pel; c0 = tl(0, 0, 0)
    def f(P, N): d = (P - c0) @ T; w = 1.8 + np.clip(d[:, 1] - 6, 0, 18) * .32; return np.where((d[:, 0] > 2) & (np.abs(d[:, 2]) < w) & (d[:, 1] > 2), np.where((np.abs(d[:, 2]) < .9) & (np.mod(d[:, 1], 4) < 1.5), m('gold'), np.where(d[:, 1] > 15, m('shirt'), m('vest'))), 0)
    s.tex.append(((b.body_g,), f)); b.sheet('coat', tl, T, 8, 9.6, 7.6, 34, 9.0, 1.7); s.group(1.2); s.cone(m('coat'), tl(0, 4, 0), p + H @ V(-1, -3, 0), 8.2, 9.0)
    for z in (-1, 1): s.group(.5); s.quad(m('lapel'), tl(4.0, 23.4, z * 6.4), tl(8.8, 18, z * 6.4), tl(9.8, 8, z * 1.6), tl(9.0, 18.4, z * 3.2), .8)
    s.group(); s.ell(m('bow_'), tl(8.4, 21.6, -2.0), (1.6, 1.8, 2.6), T); s.ell(m('bow_'), tl(8.4, 21.6, 2.0), (1.6, 1.8, 2.6), T); s.group(); s.chain(m('gold'), [tl(9.4, 9, -1), tl(9.0, 6.6, -4.2), tl(7.6, 8.6, -7)], [.6] * 3)
outfits.tailcoat = tailcoat
INK = ('#08080c', '#121218', '#1e1e27', '#30303d', '#4c4c5e')
DEALER = Y.S('dealer', face=dict(gaunt=1.0, ch=1.25, ns=1.4, br=1.1, jw=.86, chin=1.1), head='tophat', outfit=['tailcoat'], sleeve='coat', topmat='coat', skirt=False, booth=.36, leg=1.10, waist=.84, sw=10.4, ar=4.3, lr=5.0, hclear=26, handmat='glove', cuffmat='shirt', eyes=dict(soft=1, c='#7ac040', brow='#0c0c10'),
             c=dict(skin=('#7a5a50', '#b08a74', '#d8b698', '#ead0b6', '#f8e6d4'), hair=INK, hat=INK, band='#6a2a9c', coat=INK, lapel=('#1a1a22', '#2a2a35', '#3d3d4b', '#565667', '#767688'), vest=('#2a1040', '#42205f', '#5e3484', '#7c50a6', '#a07ccc'), shirt=WHITE, bow_='#7a2cb0', gold=('#6e4410', '#ac741c', '#e2ac34', '#f8d668', '#fff4c0'), glove=WHITE, pants=INK, boot=('#050507', '#0c0c10', '#17171d', '#2e2e38', '#6a6a7c'), sole='#050507', belt=INK, grip='#5a3420', stick=('#1c0e08', '#38200f', '#563418', '#785026', '#a0743c'), potion=('#4a1480', '#7a2cc0', '#a850f0', '#d090ff', '#f8e4ff'), glassy='#c8d8e8', cork='#a07a4c'))
# ---- the woman who runs from the Masked Murderer
def ladyhair(b):
    n = len(b.s.tex); heads.longhair(b); b.s.tex.pop(n)      # (without the beard that goes with it)
heads.ladyhair = ladyhair
def gown(b):
    s, m, pel, H = b.s, b.m, b.pel, b.H; kn = [k for k in b.knees]; s.group(5); s.cone(m('top'), pel + H @ V(0, 4, 0), pel + H @ V(-1, -8, 0), 9.4, 11.6)
    for k in kn: s.cone(m('top'), pel + H @ V(-1, -6, 0), k + V(-3, -5, 0), 9.6, 9.4)
    b.rags('top', H, -15, 13.4, 9, 3); s.shift({s.g, s.g - 1}, -5 * b.k); s.group(.8); s.ell(m('sash_'), b.tl(0, 4.6, 0), (8.2, 2.0, 8.8), b.T)
outfits.gown = gown
WOMAN = Y.S('woman', face=dict(round=1, hl=0, hollow=0, lip=0), lip=(178, 60, 66), hclear=25, head='ladyhair', outfit=['gown'], sleeve='top', skirt=False, booth=.4, leg=1.02, waist=.82, ar=3.9, lr=4.6, sw=9.4, eyes=dict(soft=1, c='#5a7ab0', brow='#6a3a1c'),
            c=dict(skin=('#8a5a48', '#c08a70', '#e8b898', '#f8d4b8', '#ffeedc'), hair=('#3a1c0c', '#64341a', '#8e5028', '#b8743c', '#dca264'), hair2=('#4a2612', '#743e20', '#a05e30', '#c88648', '#e8b678'), top=('#6a6f8e', '#969cb8', '#c4cade', '#e2e6f2', '#ffffff'), sash_='#7a2c48', pants=('#8a5a48', '#c08a70', '#e8b898', '#f8d4b8', '#ffeedc'), boot='#5a3a34', sole='#2c1a18', belt='#7a2c48', grip='#5a3420'))
W, H, AX, AY = 170, 176, 85, 158
def person(st, anim, i, n):
    p = dict(moves.get(st, 'walk' if anim == 'walk' else 'stand', i, n)); p['mouth'] = 0; u = min(1, i / 3); u = u * u * (3 - 2 * u)
    if anim == 'talk': p['mouth'] = (0, .7, .2, .9, .4, .8, .1, .6)[int(i) % 8]
    if st['id'] == 'stranger' and anim in ('cast', 'hold'): u = 1 if anim == 'hold' else u; p.update(hf=(12 + 25 * u, 36 + 22 * u, 20 - 5 * u), lean=3 + 5 * u, nod=1, mouth=.35 * u)
    if st['id'] == 'dealer':
        p['hn'] = (15 + (3 * math.sin(T_ * i / n) if anim == 'walk' else 0), 36, -17)
        if anim in ('offer', 'talk'): u = 1 if anim == 'talk' else u; p.update(hf=(12 + 19 * u, 36 + 24 * u, 21 - 3 * u), lean=2 + 5 * u, nod=1 + 2 * math.sin(T_ * i / n) * (anim == 'talk'))
    if st['id'] == 'woman':      # she runs for her life, both arms in the air
        a = T_ * i / n; q = lambda f: ((20 * math.cos(f), max(0, 13 * math.sin(f)), 0, -34 * max(0, -math.cos(f + .5)))); A, B = q(a), q(a + math.pi); p.update(ff=(A[0], A[1], 6, A[3]), fn=(B[0], B[1], -6, B[3]), hf=(17 + 3 * math.sin(2 * a), 62 + 4 * math.sin(a), 22), hn=(12 - 3 * math.sin(2 * a), 60 - 4 * math.sin(a), -24), lean=15, py=1.5 + 2.2 * math.cos(2 * a), nod=2, mouth=1, lag=11, sway=1.5 * math.sin(a), twist=7 * math.cos(a)); p.pop('two', 0)
    b = cast.humanoid(st, p); s, m = b.s, b.m
    if st['id'] == 'dealer':
        h = b.arm[-1][2]; g = V(h[0] + 3.5, 1.2, h[2] - 2); s.group(.4); s.cone(m('stick'), h + V(-.6, 3, 0), g, 1.6, 1.2); s.group(); s.ell(m('gold'), h + V(-.8, 4.6, 0), (2.9, 2.9, 2.9)); s.group(); s.cone(m('gold'), g, g + V(0, 2.4, 0), 1.5)
        if anim in ('offer', 'talk') and (anim == 'talk' or i >= 1.5):
            o = b.arm[1][2] + V(3.4, 8.6, -4); s.group(1.0); s.ell(m('potion'), o, (5.4, 5.2, 5.4)); s.group(); s.cone(m('glassy'), o + V(0, 4.4, 0), o + V(0, 9, 0), 1.9, 1.7); s.group(); s.cone(m('cork'), o + V(0, 9, 0), o + V(0, 11.4, 0), 1.7); s.group(); s.ell(m('glassy'), o + V(1.8, 1.8, -4.4), (1.1, 1.6, .8)); s.under.append(cast.disc([(15 + 1.5 * math.sin(T_ * i / n), (170, 80, 255, 44)), (10, (200, 120, 255, 70))], o))
    finish.surfaces(s, m.l, st['id'], 1.0); return hd.pixels(s, m.l, W, H, AX, AY)
# ---- Jack's little helper: a pumpkin far too big for him on a body of three twigs
def little(anim, i, n):
    s = Scene(.74, 34, 7); m = Mats(dict(harvest.COLS)); a = T_ * i / n; sn, cs = math.sin(a), math.cos(a); walk = anim == 'walk'; bob = abs(cs) * 2.4 if walk else .9 * sn; up = 0; lean = 5 if walk else 1; bomb = 0
    ha, hb = V(13, 17 + 3 * sn, 11), V(11, 17 - 3 * sn, -12)
    if anim == 'throw': k = min(5, i); up = seq([.3, 1, 1, .25, 0, 0], k); lean = seq([-3, -14, -18, 22, 16, 4], k); bomb = k < 2.6; ha = V(*seq([(8, 26, 10), (-3, 47, 8), (-6, 50, 8), (22, 34, 6), (20, 20, 8), (13, 17, 11)], k)); hb = V(*seq([(9, 26, -10), (-2, 47, -8), (-5, 50, -8), (21, 34, -8), (18, 20, -10), (11, 17, -12)], k)); bob = seq([-2, 2, 4, -2, -2, 0], k)
    T = rz(-lean); hip = V(0, 13 + bob, 0); tl = lambda x, y, z: hip + T @ V(x, y, z); W_ = 'wood_'
    for z, ph in ((-1, 0), (1, math.pi)):
        ft = V((8 * math.cos(a + ph)) if walk else (3 if z > 0 else -3), 1.6 + (max(0, 6 * math.sin(a + ph)) if walk else 0), z * 5); k, ft = ik(hip + V(0, 0, z * 3), ft, 7.4, 7.4, V(1, .1, z * .3)); s.group(.4); s.chain(m(W_), [hip + V(0, 0, z * 3), k, ft], [2.4, 1.9, 1.8])
        for q in (-1, 0, 1): s.chain(m(W_), [ft, ft + V(5, -.6, q * 3)], [1.7, .5])
    s.group(.8); s.chain(m(W_), [tl(0, -1, 0), tl(-.8, 6, 0), tl(.6, 13, 0)], [3.8, 3.2, 3.4]); s.group(.3)
    for q in range(8): t = q * .8; s.cone(m('leaf_' if q % 3 else 'straw'), tl(2.6 * math.cos(t), 13.5, 3 * math.sin(t)), tl(7 * math.cos(t), 9.4 - q % 3, 7.4 * math.sin(t)), 2.3, .4)
    for z, h in ((1, ha), (-1, hb)):
        sh = tl(0, 11, z * 5); h = h + V(0, bob, 0); el, h = ik(sh, h, 13, 13, V(-.4, -.8, z * .6)); s.group(.3); s.chain(m(W_), [sh, el, h], [2.0, 1.7, 1.6])
        for q in (-1, 0, 1): s.cone(m('twig'), h, h + norm(h - el + V(0, q * 3, q * 4)) * 5.4, 1.4, .4)
    HR = ry(20) @ rz(-lean * .5 + 2 * sn); c = tl(2.0, 31, 0); harvest.pumpkin(s, m, c, HR, 17.5, 1, .1 + .7 * (anim == 'throw'), stem_sway=2 * sn)
    if bomb: o = (ha + hb) / 2 + V(1, 12 + bob, 0); f = harvest.bomb_at(s, m, o, r=9); s.over.append(lambda size, fr, q=1: harvest._halo(size, [fr(f)], 5, q, (255, 220, 120)))
    finish.surfaces(s, m.l, 'jack', 1.0); return hd.pixels(s, m.l, 96, 110, 44, 96)
# ---- v71: a dying angel by the side of the road. One knee has gone, one hand holds the ground, the wings hang; with the other hand it lifts a scroll that shines blue
FALLEN = dict(Y.ANGEL, id='fallen', weapon=None, c=dict(Y.ANGEL['c'], scroll=('#0c3c8c', '#2268c8', '#58a8ff', '#a8dcff', '#ffffff'), rod=('#5c3c10', '#94681c', '#c89a34', '#e8c864', '#fff0b4')))
def fallen(anim, i, n):
    a = T_ * i / n; br = math.sin(a); u = 0.
    if anim == 'lift': u = min(1, i / (n - 1)); u = u * u * (3 - 2 * u)
    if anim == 'hold': u = 1.
    p = dict(moves.get(FALLEN, 'stand', 0, 6)); p.pop('trail', None); fold = 9 - 3 * u
    p.update(py=-24 + .8 * br + 2 * u, lean=34 - 16 * u + 2.4 * br, twist=0, nod=-16 + 22 * u + 2 * br, ff=(15, 0, 9), fn=(-26, 0, -8, -58), hn=(17 - 2 * u, 3, -15), hf=(20 + 15 * u, 13 + 36 * u + br, 13), flap=-.45 + .2 * u, mouth=.25 + .35 * max(0, br) + .3 * u, lag=0, sway=0)
    b = cast.humanoid(FALLEN, p); s, m = b.s, b.m
    if u > .15:
        h = b.arm[1][2] + V(2.5, 3.0, -1); d = norm(V(.12, .25, 1)); s.group(.5); s.cone(m('scroll'), h - d * 9, h + d * 9, 3.2); [(s.group(.3), s.cone(m('rod'), h + d * q * 9, h + d * q * 12, 1.5), s.ell(m('rod'), h + d * q * 12.6, (2.0, 2.0, 2.0))) for q in (-1, 1)]; k = u * (1 + .08 * math.sin(a * 2)); s.under.append(cast.disc([(24 * k, (60, 140, 255, 40)), (15 * k, (120, 200, 255, 70))], h)); s.over.append(cast.disc([(11 * k, (120, 210, 255, 60))], h))
    finish.surfaces(s, m.l, 'angel', 1.0); return hd.pixels(s, m.l, 300, 250, 150, 200)
def write(folder, name, w, h, ax, ay, rows, fn):
    S = Image.new('RGBA', (w * max(r[1] for r in rows), h * len(rows)))
    for j, (an, n, fps, lp) in enumerate(rows):
        for i in range(n): S.paste(fn(an, i, n), (i * w, j * h))
    sheets.save(folder, name, S, dict(w=w, h=h, ax=ax, ay=ay, res=1.5, rows=[list(r) for r in rows])); return S
if __name__ == '__main__' and 'fallen' in sys.argv: write('road', 'fallen', 160, 130, 80, 112, [('lie', 8, 5, True), ('lift', 6, 6, False), ('hold', 8, 5, True)], lambda *a: fallen(*a).crop((70, 88, 230, 218))); sys.exit()
if __name__ == '__main__' and 'woman' in sys.argv: write('road', 'woman', W, H, AX, AY, [('run', 8, 13, True)], lambda *a: person(WOMAN, *a)).save('/tmp/w/woman.png'); sys.exit()
if __name__ == '__main__':
    A = write('road', 'stranger', W, H, AX, AY, [('stand', 8, 6, True), ('walk', 8, 7, True), ('cast', 4, 7, False), ('hold', 8, 6, True)], lambda *a: person(STRANGER, *a)); B = write('road', 'dealer', W, H, AX, AY, [('stand', 8, 6, True), ('walk', 8, 9, True), ('offer', 4, 7, False), ('talk', 8, 8, True)], lambda *a: person(DEALER, *a)); C = write('effects', 'littlejack', 96, 110, 44, 96, [('stand', 8, 6, True), ('walk', 8, 11, True), ('throw', 6, 11, False)], little)
    P = Image.new('RGBA', (1360, H * 8 + 330), (74, 78, 96, 255)); P.alpha_composite(A, (0, 0)); P.alpha_composite(B, (0, H * 4)); P.alpha_composite(C, (0, H * 8)); P.save('/tmp/w/v67/road.png')
