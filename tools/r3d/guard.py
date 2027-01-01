"""Everything that came with the Block button: the guard itself, the attack out of a fall, and the special attacks that have pictures of their own.
Rows: block (4: raising it, held, held, struck), getup (8: 0-3 the blow to the front, 4-7 the one behind him, which the game draws the other way round), smelee and srange (Special melee / Special ranged attack). Same units as moves.py."""
import math
import numpy as np
import attacks
from core import V, ry, rz, norm
K = dict; UP = V(0, 1, 0)
def key(T, i): k = int(max(0, min(len(T) - 1, i))); return dict(attacks.mix(T[k], T[min(len(T) - 1, k + 1)], max(0, i - k)))
# ------------------------------------------------------------------------------------------------ BLOCK: low, behind whatever he has in his hands, face always clear of it
FEET = dict(fn=(-12, 0, -9, -10), ff=(9, 0, 9), px=-2, py=-7, angry=1, noclear=1, nochest=1)
BLOCK = dict(
    john=K(FEET, lean=5, twist=-8, hip=-4, two=1, hf=(27, 41, 6), sd=(.24, .97, .05), nod=5),
    jane=K(FEET, lean=5, twist=-6, hip=-4, two=1, club=1, hf=(28, 44, 7), sd=(.30, .95, .04), nod=4),
    jones=K(FEET, lean=3, twist=6, hf=(30, 43, 13), hn=(23, 36, -15), sd=(.06, 1, .02), nod=3, gl=.7),
    jones_sw=K(FEET, lean=3, twist=-4, two=1, hf=(27, 40, 7), sd=(.26, .96, .05), nod=3, gl=.7),
    jaggy=K(FEET, py=-9, lean=11, twist=0, hf=(23, 62, 16), hn=(21, 45, -9), nod=5),
    jaggy_ww=K(FEET, py=-12, lean=17, twist=0, hf=(28, 60, 18), hn=(24, 36, -11), nod=0, mouth=.3),
    jerome=K(FEET, py=-6, lean=3, twist=-2, hf=(32, 42, 8), hn=(25, 37, -13), sd=(.10, 1, 0), nod=4, holy=.6),
    juno=K(FEET, py=-9, lean=9, twist=-6, hf=(30, 45, 8), hn=(25, 40, -12), sd=(.30, .95, -.08), nod=2),
    juno_nk=K(FEET, py=-9, lean=7, twist=0, hf=(21, 60, 15), hn=(20, 45, -9), nod=5),
    jragon=K(FEET, fn=(-13, 0, -11, -10), ff=(10, 0, 11), py=-7, lean=7, twist=-6, two=1, hf=(29, 38, 9), sd=(.64, .77, .05), nod=4),
    jracula=K(FEET, py=-7, lean=4, twist=0, hf=(21, 62, 16), hn=(20, 46, -9), nod=5, open=.2),
    **__import__('newcast2').BLOCKS, jacques=K(FEET, lean=4, twist=6, hf=(28, 41, 8), hn=(20, 35, -16), sd=(.14, .98, .05), nod=3),
    jupiter=K(FEET, py=-7, lean=5, twist=0, hf=(25, 50, 12), hn=(24, 40, -12), nod=5, zf=.7, zn=.7),
    jracula_wild=K(FEET, py=-12, lean=15, twist=0, hf=(27, 61, 18), hn=(24, 38, -11), nod=0, open=.25, mouth=.4))
def block(st, i, rest):
    B = BLOCK.get(who(st)) or BLOCK[st['id']]; q = dict(B)
    if i < 1: q = attacks.mix(rest, B, .45 + .55 * i); q.update({k: B[k] for k in ('two', 'club', 'noclear', 'nochest') if k in B})
    elif i >= 3: q.update(px=q['px'] - 5, py=q['py'] - 3, lean=q['lean'] - 9, nod=q.get('nod', 0) + 5, lag=-3, sway=3, mouth=.5); [q.__setitem__(h, (q[h][0] - 5, q[h][1] + 1, q[h][2])) for h in ('hf', 'hn') if h in q]
    elif i >= 2: q.update(py=q['py'] - 1.2, lean=q['lean'] + 1); [q.__setitem__(h, (q[h][0], q[h][1] - 1.2, q[h][2])) for h in ('hf', 'hn') if h in q]
    return q
# ------------------------------------------------------------------------------------------------ UP FROM THE GROUND. Two blows out of a crouch
KNEE = dict(fn=(-13, 1, -9, -52), ff=(13, 0, 9), py=-16, lean=20, angry=1, mouth=.2, nod=-4, noclear=1, nochest=1)
LUNGE = dict(fn=(-20, 1, -9, -52), ff=(24, 0, 9), px=5, py=-18, lean=25, angry=1, mouth=1, nod=-8, lag=12, noclear=1, nochest=1)
RISE_ = dict(fn=(-8, 0, -8), ff=(10, 0, 8), px=1, py=-8, lean=11, angry=1, noclear=1, nochest=1, lag=2)
CUT_A = [      # a blade, flat over the ground
    K(KNEE, twist=-22, hf=(-4, 34, 22), hn=(18, 28, -14), sd=(-.76, .62, .2)), K(KNEE, twist=-42, hip=-14, lean=15, hf=(-15, 35, 22), hn=(20, 36, -12), sd=(-.98, .12, .15), lag=-2),
    K(LUNGE, twist=34, hip=14, hf=(36, 30, 8), hn=(-13, 40, -21), sd=(1, .0, 0), trail=1), K(LUNGE, twist=46, hip=18, lean=22, hf=(30, 27, 2), hn=(-13, 38, -21), sd=(.80, -.10, -.60), trail=1, lag=8, mouth=.6)]
CUT_B = [      # and the one behind him: from the ground up
    K(KNEE, twist=-24, hf=(-6, 30, 22), hn=(18, 30, -14), sd=(-.86, -.10, .2)), K(KNEE, twist=-40, hip=-14, lean=22, hf=(-15, 28, 22), hn=(21, 36, -12), sd=(-.98, -.02, .15), lag=-2),
    K(LUNGE, twist=32, hip=14, lean=18, hf=(37, 46, 8), hn=(-13, 40, -21), sd=(.94, .34, 0), trail=1), K(RISE_, twist=36, hip=14, lean=4, px=3, hf=(27, 66, 12), hn=(-11, 40, -20), sd=(.46, .89, 0), trail=1, mouth=.6)]
CLAW_A = [
    K(KNEE, twist=-20, lean=28, hf=(-6, 40, 24), hn=(20, 20, -18)), K(KNEE, twist=-34, lean=24, hf=(-15, 54, 24), hn=(24, 22, -16), mouth=.6, lag=-2),
    K(LUNGE, twist=30, lean=36, hf=(40, 26, 7), hn=(-10, 34, -24), trail=1, th=1), K(LUNGE, twist=40, lean=36, hf=(28, 12, 0), hn=(-10, 32, -24), trail=1, th=1, mouth=.6, lag=7)]
CLAW_B = [
    K(KNEE, twist=26, lean=26, hn=(-12, 40, -26), hf=(20, 24, 18)), K(KNEE, twist=36, lean=22, hn=(-18, 52, -27), hf=(24, 26, 16), mouth=.6, lag=-2),
    K(LUNGE, twist=-30, lean=36, hn=(42, 28, -9), hf=(-6, 36, 24), trail=1, th=-1), K(RISE_, twist=-24, py=-13, lean=26, hn=(30, 16, 2), hf=(0, 36, 23), trail=1, th=-1, mouth=.4)]
KICK = [       # one hand on the ground, the boot out flat at knee height
    K(fn=(-8, 0, -9), ff=(9, 9, 9, -6), px=-3, py=-18, lean=6, twist=10, hf=(8, 34, 18), hn=(-14, 14, -20), angry=1, noclear=1, nochest=1, nod=2), K(fn=(-7, 0, -9), ff=(8, 12, 9, -16), px=-5, py=-18, lean=-4, twist=14, hf=(4, 36, 19), hn=(-19, 7, -20), angry=1, noclear=1, nochest=1, nod=4, lag=-2),
    K(fn=(-6, 0, -9, -8), ff=(43, 17, 5, 46), px=-3, py=-17, lean=-18, twist=-12, hip=-10, hf=(-4, 40, 22), hn=(-25, 5, -19), angry=1, mouth=1, noclear=1, nochest=1, nod=8, lag=9, kick=1), K(fn=(-7, 0, -9), ff=(33, 8, 7, 26), px=-1, py=-15, lean=-6, twist=-8, hf=(6, 38, 20), hn=(-18, 14, -20), angry=1, mouth=.4, noclear=1, nochest=1, nod=4, lag=5, kick=1)]
def held(T, **q): return [dict(o, **q) for o in T]
FIST = [       # Jones: the gauntlet, straight out from the knee
    K(KNEE, twist=16, hn=(-14, 34, -24), hf=(16, 32, 18), sd=(.25, .96, .1)), K(KNEE, twist=28, lean=14, hn=(-20, 38, -25), hf=(18, 34, 18), sd=(.25, .96, .1), gl=.6, lag=-2),
    K(LUNGE, twist=-44, hip=-18, lean=17, hn=(50, 40, -13), hf=(-14, 36, 22), sd=(-.50, .85, .1), gl=1), K(RISE_, twist=-26, py=-12, hn=(32, 38, -18), hf=(2, 36, 21), sd=(-.1, .98, .1), gl=.7)]
RIFLE = [
    K(KNEE, two=1, club=1, twist=-20, hf=(0, 36, 18), sd=(-.80, .55, .2)), K(KNEE, two=1, club=1, twist=-38, lean=12, hf=(-9, 38, 19), sd=(-.96, .20, .2), lag=-2),
    K(LUNGE, two=1, club=1, twist=26, hip=12, hf=(35, 32, 7), sd=(1, -.02, 0), trail=1), K(LUNGE, two=1, club=1, twist=38, hip=14, lean=22, hf=(29, 30, 2), sd=(.82, -.08, -.56), trail=1, lag=8, mouth=.6)]
STAFF = held(CUT_A, gl=.5)
AXE = [
    K(KNEE, two=1, twist=-20, hf=(0, 34, 18), sd=(-.80, .55, .2)), K(KNEE, two=1, twist=-36, lean=13, hf=(-10, 35, 19), sd=(-.97, .16, .2), lag=-2),
    K(LUNGE, two=1, twist=26, hip=12, hf=(35, 30, 7), sd=(1, .02, 0), trail=1), K(LUNGE, two=1, twist=38, hip=14, lean=22, hf=(29, 30, 2), sd=(.82, .04, -.56), trail=1, lag=8, mouth=.6)]
BOOK = [K(o, sd=s, **({'holy': h} if h else {})) for o, s, h in zip(CUT_A, ((-.5, .85, .1), (-.6, .79, .1), (.92, .40, 0), (.86, -.05, -.5)), (0, .3, .8, .5))]
STORM_A = [K(KNEE, twist=18, hf=(20, 34, 18), hn=(-6, 34, -25), zn=.6), K(KNEE, twist=32, lean=14, hf=(24, 36, 16), hn=(-18, 36, -26), zn=.9, lag=-2, mouth=.5), K(LUNGE, twist=-40, hip=-16, lean=20, hn=(48, 36, -11), hf=(-8, 36, 24), zn=1.5), K(LUNGE, twist=-42, hip=-16, lean=21, hn=(47, 33, -11), hf=(-9, 35, 24), zn=1.1, lag=8, mouth=.6)]
STORM_B = [K(KNEE, twist=-20, hn=(20, 32, -18), hf=(-6, 34, 24), zf=.6), K(KNEE, twist=-34, lean=16, hn=(24, 34, -15), hf=(-17, 32, 25), zf=.9, lag=-2, mouth=.5), K(LUNGE, twist=36, hip=14, lean=16, hf=(44, 42, 7), hn=(-12, 38, -24), zf=1.5), K(RISE_, twist=34, hip=12, lean=4, hf=(30, 62, 14), hn=(-10, 38, -23), zf=1.1, mouth=.6)]
GETUP = dict(
    jasper=held(CUT_A + CUT_B, near=''), jackson=held(CUT_A + CUT_B, near=''), jacques=CUT_A + CUT_B, jupiter=STORM_A + STORM_B,     john=CUT_A + CUT_B, jones_sw=CUT_A + CUT_B, jane=RIFLE + held(KICK, two=0, sd=(-.45, .88, .15), club=1), jones=STAFF + FIST, jaggy=CLAW_A + CLAW_B, jaggy_ww=held(CLAW_A + CLAW_B, py=-19), jerome=BOOK + held(KICK, sd=(.15, .98, 0)),
    juno=KICK + CUT_A, juno_nk=KICK + CLAW_B, jragon=AXE + held(KICK, sd=(-.60, .79, .15)), jracula=CLAW_A + CLAW_B)
def getup(st, i):
    T = GETUP.get(who(st)) or GETUP[st['id']]; a = 0 if i < 4 else 4; k = i - a if i >= a else 0
    if i < 4: p = key(T[:4], i)
    else: p = key(T[4:], i - 4)
    if st.get('bulk', 1) > 1.1 or st['id'] == 'jragon': p['fn'] = (p['fn'][0], p['fn'][1], -11, *p['fn'][3:]); p['ff'] = (*p['ff'][:2], 11 if p['ff'][2] > 7 else p['ff'][2], *p['ff'][3:])
    for q in ('trail', 'kick'):
        if p.get(q): p[q] = int(p[q] > .5)
    return p
# ------------------------------------------------------------------------------------------------ JOHN, Special ranged: the blade turns to gold over his shoulder, then one cut with everything he has
HURLS = [      # Special ranged: the sword goes back over his shoulder and leaves his hand, flat and spinning; he looks after it with an empty hand
    K(fn=(-8, 0, -10), ff=(8, 0, 10), px=-2, py=-7, lean=7, twist=-12, hf=(18, 40, 17), hn=(12, 37, -18), sd=(.20, .97, .1), angry=1, nod=2),
    K(fn=(-11, 0, -10), ff=(7, 0, 10), px=-6, py=-7, lean=-6, twist=-34, hip=-12, hf=(-10, 72, 25), hn=(25, 46, -14), sd=(-.55, .82, .15), lag=-3, angry=1, mouth=.2, hyy=-1),
    K(fn=(-13, 0, -10), ff=(9, 4, 10, 12), px=-9, py=-8, lean=-12, twist=-46, hip=-18, hf=(-19, 70, 26), hn=(29, 48, -12), sd=(-.93, .36, .1), lag=-5, angry=1, mouth=.5, hyy=-1),
    K(fn=(-22, 0, -10, -30), ff=(28, 0, 10), px=12, py=-13, lean=22, twist=26, hip=14, hf=(44, 46, 8), hn=(-14, 42, -22), lag=18, lift=10, sway=-4, angry=1, mouth=1, hx=2, sd=(1, .04, 0)),
    K(fn=(-23, 0, -10, -36), ff=(30, 0, 10), px=14, py=-15, lean=27, twist=38, hip=18, hf=(45, 38, 4), hn=(-16, 42, -22), lag=17, lift=8, sway=-5, angry=1, mouth=.8, hx=2, sd=(1, 0, 0)),
    K(fn=(-21, 0, -10, -28), ff=(28, 0, 10), px=13, py=-13, lean=23, twist=34, hip=15, hf=(41, 38, 6), hn=(-14, 41, -22), lag=10, lift=3, sway=-2, angry=1, mouth=.4, hx=1, sd=(1, 0, 0)),
    K(fn=(-9, 0, -9), ff=(14, 0, 9), px=6, py=-6, lean=11, twist=14, hf=(25, 41, 15), hn=(2, 38, -20), lag=3, angry=1, sd=(1, 0, 0))]
# ------------------------------------------------------------------------------------------------ JANE, Special melee: the rifle goes into the ground, she goes round it, boots first
POLE = [
    K(fn=(-7, 0, -8), ff=(9, 0, 8), px=-1, py=-2, lean=-6, twist=-6, two=1, club=1, hf=(30, 53, 9), sd=(.04, -1, 0), angry=1, nod=-4, noclear=1),
    K(fn=(-12, 0, -9, -14), ff=(12, 0, 9), px=3, py=-15, lean=26, twist=-6, two=1, club=1, hf=(30, 33, 8), sd=(0, -1, 0), angry=1, mouth=.6, nod=-6, lag=4, noclear=1)]
def poledance(i):      # i = 2..6: once round in five pictures. The whole of her is turned round the rifle, which stays where it is
    a = -(i - 2) * 72.0 - 20; T = rz(9); R0 = T @ np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float); t0 = V(50, 37, 21); S = ry(a); inv = lambda q: R0.T @ (V(*q) - t0); d = R0.T @ UP
    return dict(M=(S @ R0), at=tuple(S @ t0), fn=(5, 6, -9, -30), ff=(7, -3, 9, -50), py=-1, lean=8, twist=0, hf=tuple(inv((0, 57, 0))), hn=tuple(inv((0, 27, 0))), weapon=None, dropped='rifle', drop=(*inv((0, 44, 0)), *(-d)), two=False, angry=1, mouth=1, noclear=1, nochest=1, nod=-6, hy=10, lag=-8, sway=6, lift=4, hoop=(a, 64, 36))
# ------------------------------------------------------------------------------------------------ JONES, Special ranged: the staff comes down level and pure light goes out of it
BEAM = [
    K(fn=(-7, 0, -8), ff=(8, 0, 9), px=-1, py=-3, lean=0, twist=-6, hf=(16, 52, 19), hn=(-6, 40, -24), sd=(.30, .95, .05), angry=1, gl=.4, nod=-2),
    K(fn=(-9, 0, -8), ff=(8, 0, 9), px=-4, py=-5, lean=-8, twist=-14, hf=(2, 58, 22), hn=(8, 50, -22), sd=(.70, .71, .05), angry=1, gl=.8, mouth=.4, lag=-2, nod=-4),
    K(fn=(-15, 0, -9, -16), ff=(17, 0, 9), px=5, py=-9, lean=9, twist=8, hf=(29, 47, 12), hn=(-16, 48, -27), sd=(1, .05, 0), angry=1, gl=1.5, mouth=1, lag=9, lift=6),
    K(fn=(-17, 0, -9, -20), ff=(17, 0, 9), px=3, py=-10, lean=5, twist=6, hf=(27, 48, 12), hn=(-19, 52, -27), sd=(1, .06, 0), angry=1, gl=1.7, mouth=1, lag=13, lift=11, sway=3),
    K(fn=(-17, 0, -9, -20), ff=(17, 0, 9), px=3, py=-10.5, lean=6, twist=6, hf=(27.6, 47, 12), hn=(-19, 51, -27), sd=(1, .04, 0), angry=1, gl=1.5, mouth=.9, lag=15, lift=9, sway=-3),
    K(fn=(-12, 0, -8), ff=(12, 0, 9), px=2, py=-6, lean=5, twist=2, hf=(22, 45, 14), hn=(-6, 42, -24), sd=(.80, .60, .05), angry=1, gl=.6, mouth=.2, lag=4)]
# ------------------------------------------------------------------------------------------------ JAGGY, Special ranged: a leap over their heads, both hands coming down
RAVAGE = [
    K(fn=(-14, 0, -11, -20), ff=(6, 0, 11), px=-2, py=-18, lean=42, hf=(17, 10, 20), hn=(8, 9, -23), nod=-16, mouth=.4, angry=1, hyy=-1),
    K(fn=(-29, 8, -9, -66), ff=(-14, 10, 9, -52), gy=5, lean=26, hf=(6, 82, 26), hn=(-5, 78, -30), nod=-14, mouth=.9, angry=1, lag=12, lift=6),
    K(fn=(-25, 14, -10, -58), ff=(9, 20, 10, 6), gy=8, lean=-5, hf=(0, 88, 27), hn=(-10, 84, -31), nod=-12, mouth=1, angry=1, lag=8, lift=5),
    K(fn=(-27, 11, -10, -62), ff=(11, 9, 10, -8), gy=4, px=9, lean=42, hf=(45, 38, 10), hn=(39, 32, -15), nod=-14, mouth=1, angry=1, lag=19, lift=12, hx=3, trail=1),
    K(fn=(-18, 0, -11, -36), ff=(23, 0, 11), px=13, py=-19, lean=47, hf=(35, 8, 13), hn=(29, 6, -19), nod=-16, mouth=1, angry=1, lag=11, hx=3, hyy=-2, trail=1),
    K(fn=(-17, 0, -11, -32), ff=(22, 0, 11), px=12, py=-17, lean=42, hf=(32, 11, 14), hn=(26, 9, -20), nod=-14, mouth=.6, angry=1, lag=5, hx=2, hyy=-1),
    K(fn=(-8, 0, -10), ff=(10, 0, 10), px=4, py=-7, lean=18, hf=(18, 35, 17), hn=(12, 34, -20), lag=2, angry=1)]
# ------------------------------------------------------------------------------------------------ JEROME, Special ranged: the book leaves his hands and opens in the air, he calls the light into it with both arms, then he throws it all forward
OPN = (-.44, .66, -.62)
SUMMON = [
    K(fn=(-5, 0, -8), ff=(6, 0, 9), py=-3, lean=5, twist=-4, hf=(25, 42, 10), hn=(19, 39, -15), open=.5, bn=OPN, nod=8, angry=1),
    K(fn=(-8, 0, -9), ff=(8, 0, 10), py=-10, lean=15, twist=0, hf=(14, 32, 25), hn=(4, 29, -29), open=.75, bn=OPN, nod=6, angry=1, holy=.4, fl=(33, 38, -4)),
    K(fn=(-8, 0, -9), ff=(8, 0, 10), py=-3, lean=1, twist=0, hf=(8, 56, 35), hn=(-10, 54, -39), open=1, bn=OPN, nod=-3, angry=1, mouth=.5, holy=.8, lag=4, lift=8, fl=(34, 44, -4)),
    K(fn=(-8, 0, -9), ff=(8, 0, 10), py=.4, lean=-8, twist=0, hf=(3, 78, 32), hn=(-15, 75, -37), open=1, bn=OPN, nod=-13, angry=1, mouth=1, holy=1.2, lag=9, lift=14, sway=3, fl=(35, 48, -4)),
    K(fn=(-8, 0, -9), ff=(8, 0, 10), py=.8, lean=-9, twist=0, hf=(2, 80, 32), hn=(-16, 77, -37), open=1, bn=OPN, nod=-15, angry=1, mouth=.9, holy=1.5, lag=10, lift=16, sway=-3, fl=(35, 49.5, -4)),
    K(fn=(-8, 0, -9), ff=(8, 0, 10), py=.4, lean=-8, twist=0, hf=(3, 79, 32), hn=(-15, 76, -37), open=1, bn=OPN, nod=-14, angry=1, mouth=1, holy=1.7, lag=11, lift=15, sway=2, fl=(35, 48.5, -4)),
    K(fn=(-20, 0, -9, -28), ff=(25, 0, 10), px=11, py=-11, lean=22, twist=0, hf=(36, 48, 14), hn=(33, 42, -18), open=1, bn=(.40, .82, -.40), nod=-4, angry=1, mouth=1, holy=2.0, lag=19, lift=14, sway=-5, fl=(58, 47, -2)),
    K(fn=(-20, 0, -9, -28), ff=(25, 0, 10), px=10, py=-11, lean=20, twist=0, hf=(35, 47, 14), hn=(32, 41, -18), open=1, bn=(.34, .85, -.40), nod=-3, angry=1, mouth=.9, holy=1.2, lag=13, lift=8, sway=-3, fl=(56, 45, -2)),
    K(fn=(-7, 0, -8), ff=(10, 0, 9), px=3, py=-4, lean=7, twist=-3, hf=(25, 42, 11), hn=(16, 41, -18), open=.6, bn=OPN, nod=3, angry=1, mouth=.2, holy=.3, lag=3)]
# ------------------------------------------------------------------------------------------------ JUNO, Special ranged: a needle out of a bamboo pipe
PIPE = [
    K(fn=(-7, 0, -8), ff=(7, 0, 9), px=-1, py=-5, lean=8, twist=4, hf=(12, 34, 17), hn=(-8, 34, -21), nod=2, angry=1),
    K(fn=(-8, 0, -8), ff=(8, 0, 9), px=-1, py=-6, lean=5, twist=2, hf=(30, 48, 9), hn=(18, 46, -14), hy=16, nod=1, angry=1, hold=(.92, .38, 0)),
    K(fn=(-10, 0, -8, -4), ff=(10, 0, 9), px=-3, py=-7, lean=-1, twist=0, hf=(36, 58, 6), hn=(25, 55, -9), hy=14, nod=-3, angry=1, pipe=1, lag=1),
    K(fn=(-14, 0, -8, -16), ff=(15, 0, 9), px=4, py=-9, lean=11, twist=0, hf=(41, 56, 6), hn=(31, 53, -9), hy=14, nod=5, angry=1, pipe=1, lag=8, sway=-3, lift=3),
    K(fn=(-13, 0, -8, -12), ff=(14, 0, 9), px=3, py=-8, lean=9, twist=0, hf=(39, 56, 6), hn=(29, 53, -9), hy=14, nod=4, angry=1, pipe=1, lag=5, sway=-2),
    K(fn=(-8, 0, -8), ff=(9, 0, 9), px=1, py=-5, lean=8, twist=0, hf=(24, 44, 11), hn=(10, 42, -18), hy=22, angry=1, lag=2, hold=(.80, .60, .1))]
# ------------------------------------------------------------------------------------------------ JRAGON, Special melee: the axe catches fire and goes once round
def firespin(i):
    if i < 1: return dict(fn=(-10, 0, -11), ff=(8, 0, 11), px=-3, py=-9, lean=10, twist=-30 - 14 * i, hip=-12, two=1, hf=(-6 - 4 * i, 40, 19), sd=(-.92, .30, .2), lag=-2, angry=1, mouth=.4, fire=.7 + .3 * i, noclear=1)
    if i > 6: return dict(fn=(-12, 0, -11, -10), ff=(16, 0, 11), px=6, py=-9, lean=15, twist=14, two=1, hf=(28, 36, 9), sd=(.82, .56, .1), lag=5, angry=1, mouth=.5, fire=.6, noclear=1)
    u = (i - 1) / 5.0; a = -30 + 390 * (u ** .9); c = math.cos(math.radians(a * 2)); return dict(spin=-a, fn=(-12, 1 + c, -10, -10), ff=(11, 1 - c, 10), hf=(34, 42 - 2 * c, 5), hn=(27, 40, -5), two=1, sd=(1, .04, .08), lean=12, twist=10, py=-8, lag=11, lift=10, sway=5, mouth=1, angry=1, noclear=1, fire=1.15, hoop=1)
# ------------------------------------------------------------------------------------------------ JRACULA, Special melee: he wraps himself up and is gone in a burst of bats (the game shows those), then they are him again
BURST = [
    K(fn=(-6, 0, -8), ff=(6, 0, 9), py=-9, lean=16, hf=(16, 38, 3), hn=(14, 33, -12), nod=9, angry=1), K(fn=(-6, 0, -8), ff=(6, 0, 9), py=-15, lean=24, hf=(14, 34, 2), hn=(12, 28, -11), nod=14, angry=1, lag=-2),
    K(fn=(-12, 0, -9, -12), ff=(13, 0, 10), py=-6, lean=-4, hf=(16, 66, 34), hn=(-2, 62, -40), nod=-10, angry=1, mouth=1, lag=9, lift=16, open=1),
    K(fn=(-9, 0, -8), ff=(9, 0, 9), py=-15, lean=26, hf=(14, 33, 2), hn=(12, 27, -11), nod=15, angry=1, lag=3, lift=6), K(fn=(-11, 0, -9, -8), ff=(12, 0, 10), py=-7, lean=2, hf=(22, 52, 27), hn=(4, 48, -32), nod=-6, angry=1, mouth=.8, lag=6, lift=9, open=.8),
    K(fn=(-7, 0, -8), ff=(8, 0, 9), py=-4, lean=3, hf=(20, 43, 18), hn=(4, 39, -22), nod=0, angry=1, mouth=.2, lag=3, lift=2, open=.3)]
# ------------------------------------------------------------------------------------------------ WON (Versus): what each of them does once the other one is down (row `win`). The last pictures go round and round: see WINS in js/game.js
STANCE = dict(fn=(-8, 0, -9), ff=(8, 0, 9), noclear=1, nochest=1)
def sway(o, n, **amp):      # n pictures of standing there: the cloth moves, the chest rises and falls
    L = []
    for k in range(n): a = 2 * math.pi * k / n; L.append(K(o, py=o.get('py', 0) + .55 * math.sin(a), sway=3 * math.sin(a), lag=o.get('lag', 0) + 1.6 * math.cos(a), lift=o.get('lift', 0) + 1.5 * math.sin(a + 1), **{q: o.get(q, 0) + v * math.sin(a) for q, v in amp.items()}))
    return L
W_JOHN = K(STANCE, fn=(-10, 0, -9), ff=(10, 0, 9), py=0, lean=-6, twist=-8, hf=(14, 88, 17), hn=(-9, 37, -24), sd=(.09, .99, .04), nod=-9, lag=4, lift=6, mouth=.35)
WIN_JOHN = [K(STANCE, py=-5, lean=9, twist=6, hf=(24, 38, 14), hn=(4, 36, -21), sd=(.86, .50, .05), nod=6), K(STANCE, fn=(-11, 0, -9), ff=(11, 0, 9), py=-10, lean=15, twist=14, hf=(22, 27, 15), hn=(0, 32, -22), sd=(.95, -.30, .1), nod=9, lag=-3),
    K(STANCE, fn=(-11, 0, -9), ff=(11, 0, 9), py=-4, lean=3, twist=2, hf=(32, 58, 12), hn=(-7, 38, -24), sd=(.84, .54, .05), nod=-2, lag=7, lift=9, mouth=.6), K(W_JOHN, py=1, lag=9, lift=13, mouth=.8)] + sway(W_JOHN, 4)
W_JANE = K(STANCE, fn=(-7, 0, -9), ff=(9, 0, 9), py=0, lean=-4, twist=6, hip=4, club=1, weapon=None, dropped='rifle', drop=(6, 52, 16, -.94, .34, -.05), hf=(6, 52, 15), hx=4, hn=(-8, 38, -23), nod=0)      # it lies on her far shoulder: the stock in front of her, the barrel out behind her head
WIN_JANE = [K(STANCE, club=1, py=-3, lean=4, hf=(27, 45, 13), hn=(6, 38, -20), sd=(.40, .92, .05), nod=3)] + [K(STANCE, club=1, py=-2 + .8 * math.sin(k), lean=1, twist=-5, hf=(31 + 1.5 * math.sin(k * 1.3), 51 + 1.2 * math.cos(k * 1.3), 13), hn=(-6, 38, -23), sd=(math.cos(math.radians(66 - 58 * k)), math.sin(math.radians(66 - 58 * k)), .05), nod=2, lag=1) for k in range(1, 11)] + [
    K(STANCE, club=1, py=0, lean=0, twist=0, weapon=None, dropped='rifle', drop=(27, 46, 13, .10, .99, .02), hf=(26, 45, 12), hn=(-7, 38, -23), nod=0, lag=1), K(STANCE, club=1, lean=1, weapon=None, dropped='rifle', drop=(24, 50, 17, -.26, .96, .02), hf=(23, 49, 16), hn=(-7, 38, -23), hx=1, lag=1), K(STANCE, club=1, lean=-1, twist=3, weapon=None, dropped='rifle', drop=(17, 54, 20, -.62, .78, .0), hf=(17, 54, 19), hn=(-8, 38, -23), hx=3), K(W_JANE, py=-1.8, lean=-2, nod=4, lag=-1)] + sway(W_JANE, 4, nod=.6)
W_JAGGY = K(STANCE, fn=(-13, 0, -11), ff=(13, 0, 11), px=4, py=-9, lean=-33, twist=30, hf=(24, 66, 28), hn=(-23, 62, -30), nod=-66, hy=8, mouth=1.5, lag=7, lift=8, angry=1)
WIN_JAGGY = [K(STANCE, py=-6, lean=16, hf=(18, 36, 18), hn=(12, 34, -21), nod=6, angry=1), K(STANCE, fn=(-11, 0, -11), ff=(12, 0, 11), py=-13, lean=27, hf=(14, 26, 24), hn=(6, 24, -28), nod=10, mouth=.2, angry=1, lag=-2),
    K(STANCE, fn=(-11, 0, -11), ff=(12, 0, 11), py=-8, lean=-10, hf=(16, 52, 36), hn=(-16, 46, -40), nod=-18, hy=18, mouth=.7, angry=1, lag=6, lift=8), K(W_JAGGY, lean=-36, nod=-72, lag=10, lift=12)] + sway(W_JAGGY, 4, lean=1.4, nod=1.6)
ST_ = dict(hf=(15, 47, 23), sd=(.03, 1, .03))
BK_ = dict(dropped='book')
W_JONES = K({**STANCE, **ST_}, py=-1, lean=5, twist=4, hn=(20, 33, -15), nod=13, open=1, bn=(-.50, .78, -.38), bk=(27, 37, -13), lag=1)
WIN_JONES = [K({**STANCE, **ST_}, py=-2, lean=4, twist=0, hn=(10, 34, -21), nod=3), K({**STANCE, **ST_}, py=-2, lean=3, twist=-14, hn=(-9, 40, -17), nod=6), K({**STANCE, **ST_}, py=-3, lean=5, twist=-18, hn=(-12, 38, -15), nod=8),
    K({**STANCE, **ST_}, py=-2, lean=4, twist=-6, hn=(5, 32, -22), nod=8, open=0, bk=(8, 34, -24), bv=(.35, .93, .1)), K({**STANCE, **ST_}, py=-1, lean=3, twist=2, hn=(20, 35, -17), nod=8, open=0, bk=(24, 38, -17), bv=(.10, .99, .05)),
    K(W_JONES, open=.45, nod=10)] + [dict(o, leaf=q) for o, q in zip(sway(W_JONES, 8, nod=.7), (0, 0, 0, 0, .2, .5, .8, 0))]
W_JEROME = K(STANCE, fn=(-5, 0, -8), ff=(6, 0, 8), py=-1, lean=4, twist=0, weapon=None, hf=(18, 46, 3), hn=(18, 46, -4.5), nod=13, shut=1, pray=1)
WIN_JEROME = [K(STANCE, py=-2, lean=4, hf=(25, 42, 10), hn=(16, 40, -17), sd=(.10, .99, 0), nod=5), K(STANCE, py=-3, lean=6, twist=12, hf=(12, 34, 19), hn=(8, 38, -20), sd=(-.1, .99, 0), nod=8), K(STANCE, py=-3, lean=5, twist=20, hf=(-4, 31, 17), hn=(8, 38, -20), sd=(-.3, .95, 0), nod=9),
    K(STANCE, py=-2, lean=3, twist=6, weapon=None, hf=(8, 38, 21), hn=(6, 38, -23), nod=5), K(STANCE, py=-1, lean=3, weapon=None, hf=(20, 44, 9), hn=(20, 44, -11), nod=8, shut=1)] + sway(W_JEROME, 4, nod=.8)
W_JUNO = K(STANCE, fn=(-4, 0, -7), ff=(4, 0, 7), py=0, lean=1, weapon=None, hf=(21, 51, 2.5), hn=(21, 51, -4), nod=4, pray=1)
BOW_ = K(W_JUNO, py=-1.5, lean=37, hf=(32, 38, 2.5), hn=(32, 38, -4), nod=16, shut=1, lag=-1)
WIN_JUNO = [K(STANCE, py=-3, lean=5, weapon=None, hf=(2, 34, 17), hn=(8, 34, -19), nod=3), K(STANCE, py=-1, lean=2, weapon=None, hf=(15, 45, 13), hn=(14, 44, -15), nod=3), K(W_JUNO), K(W_JUNO, lean=16, hf=(27, 47, 2.5), hn=(27, 47, -4), nod=9, shut=1), K(BOW_, lean=34), K(BOW_), K(BOW_, lean=38), K(BOW_), K(W_JUNO, lean=17, hf=(27, 47, 2.5), hn=(27, 47, -4), nod=8)] + sway(W_JUNO, 4)
AX_ = dict(hf=(15, 46, 20), sd=(-.66, .75, .10))
W_JRAGON = K({**STANCE, **AX_}, fn=(-11, 0, -11), ff=(11, 0, 11), py=-2, lean=-14, hn=(-20, 58, -40), nod=-26, hy=20, mouth=1.6, angry=1, lag=3, lift=3)
WIN_JRAGON = [K({**STANCE, **AX_}, fn=(-11, 0, -11), ff=(11, 0, 11), py=-5 - (k % 2) * 1.6, lean=13 + (k % 2) * 3, hn=(20, 33, -23), nod=9 + (k % 2) * 3, mouth=.25 + .3 * (k % 2), angry=1) for k in range(4)] + [K({**STANCE, **AX_}, fn=(-11, 0, -11), ff=(11, 0, 11), py=-3, lean=0, hn=(4, 46, -36), nod=-8, mouth=1.1, angry=1, lag=4, lift=5)] + [
    K(W_JRAGON, py=-2 - 1.8 * q, lean=-12 - 6 * q, nod=-24 - 9 * q, mouth=1.7 - .7 * q, hn=(-20 - q, 56 + 4 * q, -40), sway=(2, -1, -2, 1)[k]) for k, q in enumerate((0, 1, .2, .9))]
JR_ = K(STANCE, fn=(-4, 0, -7), ff=(5, 0, 7), py=1.4, lean=-3, twist=0)
W_JRACULA = K(JR_, hf=(-6, 37, 20), hn=(5, 40, -22), nod=-6, lag=2)
WIN_JRACULA = [K(STANCE, py=-3, lean=8, hf=(18, 38, 16), hn=(14, 36, -19), nod=5), K(JR_, hf=(12, 36, 18), hn=(8, 35, -21), nod=0, lag=2, lift=2), K(JR_, hf=(24, 60, 26), hn=(-9, 62, -32), nod=2),
    K(JR_, hf=(13, 88, 11), hn=(-7, 79, -21), nod=3, lag=1), K(JR_, hf=(3, 92, 11), hn=(1, 88, -14), nod=-3), K(JR_, hf=(-8, 86, 10), hn=(-6, 84, -15), nod=-10, lag=2), K(JR_, hf=(-11, 76, 12), hn=(-9, 75, -16), nod=-12, lag=3), K(JR_, hf=(-10, 60, 20), hn=(-8, 62, -19), nod=-9, lag=3, sway=2)] + sway(W_JRACULA, 4, nod=.6)
ANK_ = dict(hn=(-9, 38, -23))
W_JACQUES = K(STANCE, fn=(-12, 0, -9), ff=(13, 0, 9), py=-2, lean=-5, twist=14, hf=(33, 62, 11), hn=(-10, 38, -23), sd=(.80, .60, .04), nod=-7, lag=5, lift=5)
def blade(a): a = math.radians(a); return (math.cos(a), math.sin(a), .10 + .5 * max(0, -math.sin(a)))      # (pointing down it leans away, so that it clears the ground)
def twirl(k): a = math.radians(38 - 60 * k); c, s_ = math.cos(a), math.sin(a); return K({**STANCE, **ANK_}, py=-1 + .7 * s_, lean=1 + 1.5 * c, twist=12, hf=(31 + 2 * c, 51 - 9 * s_, 14), ang=38 - 60 * k, sd=blade(38 - 60 * k), nod=1, lag=2 - 2 * c, trail=int(k > 0))
WIN_JACQUES = [K({**STANCE, **ANK_}, py=-3, lean=5, twist=10, hf=(25, 42, 13), sd=(.92, .38, .04), nod=4)] + [twirl(k) for k in range(13)] + [K(W_JACQUES, py=-4, lean=0, hf=(35, 58, 11), sd=(.95, .30, .04), nod=-2, lag=8, lift=8, trail=1), W_JACQUES] + [K(W_JACQUES, tip=k) for k in (1, 2, 3, 2, 1)] + sway(W_JACQUES, 4, nod=.6)      # the blade goes round twice in his hand, and then it stands out in front of him, and its very tip catches the light
FOLD = dict(hf=(15, 46, -7), hn=(16, 51, 6), hold=0)      # arms folded: the near one lies on top
W_JUPITER = K({**STANCE, **FOLD}, fn=(-9, 0, -11), ff=(9, 0, 11), py=0, lean=-3, twist=0, nod=3, shut=1, lag=1)
WIN_JUPITER = [K(STANCE, fn=(-8, 0, -10), ff=(8, 0, 10), py=-2, lean=4, hf=(22, 38, 17), hn=(12, 34, -23), nod=3), K(STANCE, fn=(-9, 0, -11), ff=(9, 0, 11), py=-1, lean=2, hf=(23, 46, 5), hn=(22, 48, -11), nod=2), K(W_JUPITER, shut=0, nod=0), K(W_JUPITER, nod=4)] + [K(W_JUPITER, hy=29 + 21 * math.sin(math.pi * k / 4), nod=4 + abs(math.sin(math.pi * k / 4)), sway=1.6 * math.sin(math.pi * k / 4 - .6)) for k in range(8)]      # no, no, no
WINS = dict(**__import__('newcast2').wins(sway, STANCE), jacques=WIN_JACQUES, jupiter=WIN_JUPITER, john=WIN_JOHN, jane=WIN_JANE, jaggy=WIN_JAGGY, jones=WIN_JONES, jerome=WIN_JEROME, juno=WIN_JUNO, jragon=WIN_JRAGON, jracula=WIN_JRACULA)
def won(st, i, rest):
    T = WINS[st['id']]; j = int(max(0, min(len(T) - 1, i))); q = T[j]; p = dict(rest);
    if 'ang' in q and i > j and 'ang' in T[min(len(T) - 1, j + 1)]: q = dict(q, sd=blade(q['ang'] + (T[j + 1]['ang'] - q['ang']) * (i - j)), hf=tuple(u + (v - u) * (i - j) for u, v in zip(q['hf'], T[j + 1]['hf'])))      # (between two pictures, for the trail of the blade)
    [p.pop(k, None) for k in ('two', 'px', 'py', 'hip', 'noclear', 'nochest', 'hyy')]; p.update(q); p.update(two=False, ph=i * .8); p.setdefault('weapon', st.get('weapon'))
    if st['id'] == 'jones' and 'bk' in p: p.update(dropped='book', drop=(*p['bk'], *(p.get('bv') or (.1, 1, 0))))
    return p
# ------------------------------------------------------------------------------------------------ JONES, Special melee (row `smelee`): down on one knee, and the gauntlet goes into the ground. The staff stays upright beside him
SF_ = dict(hf=(12, 40, 23), sd=(-.14, .99, .04))
QUAKEFIST = [
    K(SF_, fn=(-9, 0, -9), ff=(9, 0, 9), px=-2, py=-5, lean=6, twist=16, hn=(-8, 44, -26), nod=2, angry=1, gl=.3, noclear=1, nochest=1),
    K(SF_, fn=(-10, 0, -9), ff=(10, 0, 9), px=-3, py=-1, lean=-9, twist=30, hn=(-13, 84, -28), nod=-6, angry=1, mouth=.5, gl=.6, lag=-3, lift=5, noclear=1, nochest=1),
    K(SF_, fn=(-10, 0, -9), ff=(11, 0, 9), px=-2, py=.5, lean=-12, twist=34, hn=(-10, 88, -28), nod=-8, angry=1, mouth=.8, gl=1, lag=-4, lift=8, noclear=1, nochest=1),
    K(KNEE, hf=(2, 38, 24), sd=(-.34, .94, .04), px=2, py=-21, lean=56, twist=-24, hn=(30, 1, -15), nod=-22, hyy=2, mouth=1, gl=1.4, lag=17, lift=14),
    K(KNEE, hf=(2, 37, 24), sd=(-.34, .94, .04), px=2, py=-22, lean=58, twist=-25, hn=(30, 1, -15), nod=-24, hyy=2, mouth=1, gl=1.7, lag=12, lift=16, sway=4),
    K(KNEE, hf=(2, 37, 24), sd=(-.34, .94, .04), px=2, py=-21.6, lean=57, twist=-25, hn=(30, 1, -15), nod=-24, hyy=2, mouth=.9, gl=1.5, lag=9, lift=12, sway=-4),
    K({**RISE_, **SF_}, py=-9, lean=15, twist=-8, hn=(18, 26, -21), nod=-3, gl=.6, mouth=.2)]
# ------------------------------------------------------------------------------------------------ JONES, Special ranged: a straight punch with the gauntlet, and the storm leaves his fist (row `gale`)
GALE = [
    K(SF_, fn=(-9, 0, -9), ff=(8, 0, 9), px=-2, py=-6, lean=4, twist=18, hip=4, hn=(-8, 44, -25), nod=2, angry=1, gl=.3, noclear=1, nochest=1),
    K(SF_, fn=(-12, 0, -9, -8), ff=(9, 0, 9), px=-6, py=-10, lean=-5, twist=36, hip=12, hn=(-20, 47, -26), nod=2, angry=1, mouth=.3, gl=.7, lag=-3, noclear=1, nochest=1),
    K(SF_, fn=(-13, 0, -9, -10), ff=(9, 0, 9), px=-7, py=-11, lean=-7, twist=40, hip=14, hn=(-22, 47, -26), nod=2, angry=1, mouth=.4, gl=1.1, lag=2, lift=6, sway=3, noclear=1, nochest=1),
    K(SF_, fn=(-13, 0, -9, -10), ff=(9, 0, 9), px=-7, py=-11.6, lean=-7, twist=41, hip=14, hn=(-22.6, 47, -26), nod=2, angry=1, mouth=.5, gl=1.3, lag=3, lift=8, sway=-3, noclear=1, nochest=1),
    K(fn=(-21, 0, -9, -30), ff=(22, 0, 9), px=9, py=-13, lean=1, twist=-58, hip=-22, hx=-3, hn=(56, 40, -8), hf=(-13, 40, 23), sd=(-.44, .89, .05), nod=-4, angry=1, mouth=1, gl=1.5, lag=19, lift=13, sway=-4, noclear=1, nochest=1),
    K(fn=(-21, 0, -9, -30), ff=(22, 0, 9), px=8, py=-13, lean=0, twist=-56, hip=-21, hx=-3, hn=(54, 40, -8), hf=(-12, 40, 23), sd=(-.42, .90, .05), nod=-3, angry=1, mouth=.9, gl=1.1, lag=21, lift=15, sway=4, noclear=1, nochest=1),
    K(SF_, fn=(-11, 0, -8), ff=(12, 0, 9), px=3, py=-6, lean=6, twist=-14, hn=(24, 43, -20), nod=1, angry=1, mouth=.2, gl=.4, lag=5, noclear=1, nochest=1)]
# ------------------------------------------------------------------------------------------------
def who(st):
    i = st['id']
    if i == 'jones' and st.get('weapon') == 'mysticsword': return 'jones_sw'
    if i == 'juno' and not st.get('weapon'): return 'juno_nk'
    if i == 'jracula' and st.get('mood') == 2: return 'jracula_wild'
    return i
ROWS = dict(gale=dict(jones=GALE), srange=dict(john=HURLS, jones=BEAM, jaggy=RAVAGE, jaggy_ww=RAVAGE, jerome=SUMMON, juno=PIPE), smelee=dict(jracula=BURST, jones=QUAKEFIST))
def get(st, anim, i, n, rest):
    base = anim.replace('_ww', '').replace('_sw', '').replace('_nk', '').replace('_gd', '')
    if base == 'win': return won(st, i, rest)
    if base not in ('block', 'getup', 'smelee', 'srange', 'gale') or st['id'] in ('jacques', 'jupiter', 'jasper', 'jackson') and base in ('smelee', 'srange'): return None
    s = st['id']; p = dict(rest); [p.pop(q, None) for q in ('two', 'px', 'py', 'hip', 'noclear', 'nochest', 'hyy')]
    if base == 'block': p.update(block(st, i, rest))
    elif base == 'getup': p.update(getup(st, i))
    elif base == 'smelee' and s == 'jane': p.update(key(POLE, i) if i < 1.5 else poledance(i) if i < 6.6 else K(POLE[1], lean=18, py=-11))
    elif base == 'smelee' and s == 'jragon': p.update(firespin(i))
    else: p.update(key(ROWS[base][s], i))
    p.setdefault('weapon', st.get('weapon')); p['two'] = bool(p.get('two', 0)) and bool(p['weapon']); p['ph'] = i * .8
    if s == 'jerome' and base == 'srange' and .5 < i < 7.5: p.update(weapon=None, dropped='book', drop=(*p['fl'], 0, 1, 0), nochest=1)      # the book hangs in the air in front of him
    if s == 'john' and base == 'srange' and i > 2.5: p.update(weapon=None, flown=1)      # (it has left his hand)
    if s == 'juno' and base == 'srange':
        p['nochest'] = 1; p['weapon'] = None
        p['pipe'] = int(1.5 < i < 4.6)
        if not p['pipe']: p.update(weapon='pipe', sd=p.get('hold') if p.get('hold') and i >= .5 else (.88, .46, 0))
    if s == 'jracula' and st.get('mood') and base in ('getup',): p['lean'] = p.get('lean', 0) + 4 * st['mood']
    for q in ('trail', 'pipe'):
        if q in p: p[q] = int((p[q] or 0) > .5)
    if s == 'jones' and base in ('smelee', 'gale'): return p
    if base != 'block' and 'M' not in p:      # the hands go with the step he takes
        x = max(0, p.get('px', 0)); p['hf'] = (p['hf'][0] + x * (.0 if base == 'smelee' else 1) * (1 if p['hf'][0] > 20 else 0), *p['hf'][1:])
        if 'hn' in p: p['hn'] = (p['hn'][0] + x * (.0 if base == 'smelee' else 1) * (1 if p['hn'][0] > 20 else 0), *p['hn'][1:])
    return p
