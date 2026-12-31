"""Jracula, the vampire: his key poses, his coat when it is flung open, and what his victims look like while he drinks. Style and colours are in styles.py, clothes in outfits.py, hair in heads.py."""
import math
import numpy as np
from core import *
import attacks
K = dict; UP = V(0, 1, 0)
# ------------------------------------------------------------------------------------------------ claws: three blows, each one straight at the enemy
SPEAR = (3, [     # the far hand goes up behind his head and comes down in one long rake through everything in front of him
    K(fn=(-7, 0, -9), ff=(6, 0, 9), px=0, py=-5, lean=6, twist=-10, hip=-4, hn=(13, 42, -19), hf=(17, 48, 18), nod=-2, lag=1, angry=1),
    K(fn=(-9, 0, -9), ff=(5, 0, 9), px=-3, py=-5, lean=-3, twist=-28, hip=-11, hn=(22, 44, -16), hf=(6, 84, 27), nod=-3, lag=-2, angry=1, mouth=.3),
    K(fn=(-11, 0, -9, -6), ff=(11, 7, 9, 14), px=-3, py=-4, lean=-8, twist=-40, hip=-16, hn=(26, 46, -14), hf=(-10, 88, 28), nod=-5, lag=-4, lift=3, angry=1, mouth=.6),
    K(fn=(-24, 1, -9, -40), ff=(28, 0, 9), px=18, py=-13, lean=28, twist=42, hip=20, hn=(-18, 52, -24), hf=(45, 48, 7), nod=-8, lag=18, lift=8, sway=-3, angry=1, mouth=1, hx=3),
    K(fn=(-23, 1, -9, -40), ff=(28, 0, 9), px=18, py=-15, lean=34, twist=52, hip=24, hn=(-21, 50, -24), hf=(35, 24, 0), nod=-8, lag=14, lift=5, sway=-5, angry=1, mouth=.8, hx=3),
    K(fn=(-17, 0, -9, -24), ff=(24, 0, 9), px=13, py=-12, lean=24, twist=36, hip=16, hn=(-12, 44, -24), hf=(25, 26, 4), nod=-5, lag=7, angry=1, mouth=.4, hx=2),
    K(fn=(-9, 0, -9), ff=(12, 0, 9), px=5, py=-8, lean=12, twist=16, hip=6, hn=(1, 39, -23), hf=(19, 40, 15), nod=-3, lag=2, angry=1, mouth=.2)])
RIP = (3, [       # the near hand answers: from down behind his hip it tears up and out in front, never higher than his chin
    K(fn=(-9, 0, -9), ff=(11, 0, 9), px=3, py=-9, lean=14, twist=22, hip=8, hf=(21, 42, 14), hn=(-3, 36, -24), nod=-4, lag=1, angry=1, mouth=.2),
    K(fn=(-9, 0, -9), ff=(10, 0, 9), px=-1, py=-12, lean=19, twist=38, hip=14, hf=(26, 45, 11), hn=(-17, 29, -26), nod=-6, lag=-2, angry=1, mouth=.4),
    K(fn=(-11, 0, -9), ff=(12, 3, 9, 8), px=-1, py=-14, lean=22, twist=44, hip=16, hf=(28, 46, 10), hn=(-22, 22, -26), nod=-7, lag=-3, angry=1, mouth=.6),
    K(fn=(-20, 1, -9, -34), ff=(24, 0, 9), px=16, py=-9, lean=17, twist=-34, hip=-16, hf=(-13, 48, 24), hn=(47, 47, -13), nod=-8, lag=16, lift=6, sway=4, angry=1, mouth=1, hx=1),
    K(fn=(-20, 2, -9, -38), ff=(23, 0, 9), px=16, py=-5, lean=8, twist=-44, hip=-19, hf=(-17, 50, 24), hn=(48, 57, -16), nod=-8, lag=12, lift=6, sway=6, angry=1, mouth=.9),
    K(fn=(-14, 0, -9, -18), ff=(18, 0, 9), px=11, py=-6, lean=11, twist=-26, hip=-10, hf=(-2, 44, 23), hn=(37, 42, -20), nod=-5, lag=5, angry=1, mouth=.4),
    K(fn=(-10, 0, -9, -8), ff=(12, 0, 9), px=5, py=-9, lean=15, twist=-10, hip=-3, hf=(12, 38, 20), hn=(18, 35, -22), nod=-4, lag=2, angry=1, mouth=.3)])
JAWS = (4, [      # arms flung wide, coat like wings, then both sets of claws snap shut on whatever is in front of him
    K(fn=(-9, 0, -9), ff=(8, 0, 10), py=-11, lean=20, twist=-6, hf=(16, 34, 18), hn=(8, 32, -21), nod=-4, lag=1, angry=1, mouth=.3),
    K(fn=(-11, 0, -9, -20), ff=(9, 3, 10), gy=5, py=-1, lean=-4, hf=(6, 64, 31), hn=(-4, 60, -35), nod=-8, lag=2, lift=8, angry=1, mouth=.6),
    K(fn=(-17, 9, -9, -54), ff=(12, 13, 10, 10), gy=15, px=5, lean=-11, hf=(-1, 72, 33), hn=(-12, 68, -37), nod=-8, lag=3, lift=14, sway=3, angry=1, mouth=1),
    K(fn=(-18, 11, -9, -56), ff=(16, 13, 10, 14), gy=13, px=9, lean=-6, hf=(3, 72, 33), hn=(-9, 68, -37), nod=-8, lag=6, lift=16, sway=-3, angry=1, mouth=1),
    K(fn=(-21, 0, -10, -36), ff=(27, 0, 10), px=20, py=-16, lean=34, twist=4, hf=(41, 42, 7), hn=(38, 35, -13), nod=-10, lag=18, lift=18, angry=1, mouth=1, hx=4, hyy=-2),
    K(fn=(-21, 0, -10, -36), ff=(27, 0, 10), px=20, py=-17, lean=37, twist=4, hf=(33, 28, 3), hn=(29, 25, -9), nod=-10, lag=13, lift=6, angry=1, mouth=.9, hx=4, hyy=-2),
    K(fn=(-17, 0, -10, -24), ff=(24, 0, 10), px=16, py=-14, lean=29, twist=3, hf=(28, 27, 10), hn=(22, 24, -16), nod=-7, lag=6, angry=1, mouth=.4, hx=3, hyy=-1),
    K(fn=(-8, 0, -9), ff=(11, 0, 9), px=5, py=-6, lean=12, hf=(18, 40, 16), hn=(8, 38, -20), nod=-3, lag=2, angry=1)])
SWOOP = [         # dash attack: low over the ground with his coat spread, then straight through them
    K(fn=(-17, 4, -9, -44), ff=(11, 5, 9, 10), px=1, py=-11, lean=30, twist=0, hf=(-10, 48, 30), hn=(-18, 46, -31), nod=-14, lag=12, lift=10, angry=1, mouth=.3, hx=2),
    K(fn=(-28, 10, -8, -66), ff=(-13, 13, 8, -52), gy=4, px=8, py=-8, lean=42, twist=-6, hf=(-14, 56, 32), hn=(-22, 52, -34), nod=-20, lag=19, lift=16, angry=1, mouth=.7, hx=3),
    K(fn=(-31, 9, -8, -68), ff=(-15, 11, 8, -56), gy=4, px=14, py=-10, lean=46, twist=36, hip=14, hf=(46, 47, 5), hn=(-20, 58, -26), nod=-22, lag=21, lift=16, sway=-3, angry=1, mouth=1, hx=4),
    K(fn=(-26, 3, -9, -56), ff=(18, 3, 9, 6), px=17, py=-14, lean=42, twist=46, hip=18, hf=(38, 36, -1), hn=(-20, 54, -25), nod=-18, lag=16, lift=8, sway=-5, angry=1, mouth=.9, hx=4),
    K(fn=(-18, 0, -9, -28), ff=(24, 0, 9), px=12, py=-13, lean=26, twist=32, hip=12, hf=(25, 34, 5), hn=(-10, 46, -24), nod=-8, lag=8, angry=1, mouth=.4, hx=2),
    K(fn=(-8, 0, -8), ff=(11, 0, 8), px=4, py=-6, lean=10, twist=8, hf=(18, 40, 15), hn=(1, 38, -20), lag=2, angry=1)]
# ------------------------------------------------------------------------------------------------ the coat, the reach, the bite, the swarm
OPEN = [          # range: he takes hold of the coat, throws it open, and a bat is out of it
    K(fn=(-5, 0, -8), ff=(6, 0, 9), py=-4, lean=8, twist=0, hf=(18, 44, 8), hn=(14, 42, -13), nod=5, angry=1, lag=1, flap=0),
    K(fn=(-7, 0, -8), ff=(8, 0, 9), px=-2, py=-4, lean=3, hf=(17, 50, 19), hn=(9, 48, -25), nod=0, angry=1, mouth=.2, lag=1, lift=3, flap=.55),
    K(fn=(-10, 0, -8, -6), ff=(12, 0, 9), px=-2, py=-3, lean=-8, hf=(15, 60, 31), hn=(-2, 58, -36), nod=-4, angry=1, mouth=.8, lag=3, lift=8, flap=1),
    K(fn=(-13, 0, -8, -14), ff=(16, 0, 9), px=3, py=-5, lean=2, hf=(17, 58, 32), hn=(0, 56, -37), nod=-4, angry=1, mouth=1, lag=8, lift=10, sway=2, flap=1),
    K(fn=(-13, 0, -8, -14), ff=(16, 0, 9), px=3, py=-5, lean=3, hf=(17, 54, 29), hn=(1, 52, -34), nod=-3, angry=1, mouth=.6, lag=6, lift=5, sway=-2, flap=.85),
    K(fn=(-7, 0, -8), ff=(9, 0, 9), px=1, py=-3, lean=5, hf=(17, 44, 17), hn=(6, 41, -21), nod=0, angry=1, lag=3, flap=.35)]
REACH = [         # telekinesis: one hand gathers, then the arm goes out and the fingers close on nothing (frames 2-5 loop)
    K(fn=(-6, 0, -8), ff=(6, 0, 9), py=-4, lean=2, twist=-20, hf=(-2, 58, 23), hn=(16, 40, -17), nod=0, angry=1, lag=0),
    K(fn=(-9, 0, -8), ff=(11, 3, 9, 8), px=-1, py=-5, lean=0, twist=-26, hf=(-6, 64, 23), hn=(18, 42, -17), nod=-2, angry=1, mouth=.2, lag=1)] + [
    K(fn=(-15, 0, -9, -16), ff=(17, 0, 10), px=4 - .9 * math.sin(k * 1.57), py=-7 + .4 * math.cos(k * 1.57), lean=9 - 1.6 * math.sin(k * 1.57), twist=24, hip=10, hf=(37 - 2.4 * math.sin(k * 1.57), 58 + 1.4 * math.cos(k * 1.57), 9), hn=(-12, 42 + 1.5 * math.sin(k * 1.57), -24), nod=-4, angry=1, mouth=.55 + .2 * (k % 2), lag=7 + 2 * (k % 2), lift=8 + 3 * math.sin(k * 1.57), sway=(2, -2, 3, -2)[k], hx=1, tk=1) for k in range(4)]
BITE = [          # he has them by the shoulders and his teeth are in
    K(fn=(-12, 0, -9, -10), ff=(13, 0, 10), px=5 + .7 * math.sin(k * 1.57), py=-5 + .5 * math.cos(k * 1.57), lean=20 + 1.3 * math.sin(k * 1.57), twist=6, hf=(36, 55 + .6 * math.sin(k * 1.57), 13), hn=(33, 45 + .6 * math.sin(k * 1.57), -15), nod=9 + 2.4 * math.sin(k * 1.57), angry=1, mouth=1, lag=5 + math.sin(k * 1.57), lift=4 + 2 * math.cos(k * 1.57), sway=1.6 * math.cos(k * 1.57), hx=5 + .8 * math.sin(k * 1.57), hyy=-2, hy=8) for k in range(4)]
SWARM = [         # special: wrapped in his coat like a sleeping bat, then it bursts open
    K(fn=(-6, 0, -8), ff=(6, 0, 9), py=-9, lean=16, hf=(16, 38, 3), hn=(14, 33, -12), nod=9, angry=1, lag=0, flap=0),
    K(fn=(-6, 0, -8), ff=(6, 0, 9), py=-12, lean=20, hf=(15, 36, 2), hn=(13, 30, -11), nod=10, angry=1, lag=-1, flap=0),
    K(fn=(-9, 0, -8, -6), ff=(10, 0, 9), py=-2, lean=-7, hf=(10, 74, 32), hn=(-6, 72, -37), nod=-12, angry=1, mouth=.8, lag=5, lift=14, flap=1)] + [
    K(fn=(-9, 0, -8), ff=(11, 0, 9), py=.4 * math.sin(k * 1.57), lean=-10 + math.cos(k * 1.57), hf=(8, 82 + 1.6 * math.sin(k * 1.57), 33), hn=(-9, 80 + 1.6 * math.cos(k * 1.57), -38), nod=-17, angry=1, mouth=1, lag=8 + 2 * (k % 2), lift=17 + 4 * (k % 2), sway=(3, -3, 3, -2)[k], flap=1.1 + .1 * (k % 2)) for k in range(4)] + [
    K(fn=(-7, 0, -8), ff=(9, 0, 9), py=-3, lean=4, hf=(17, 48, 20), hn=(4, 46, -24), nod=0, angry=1, mouth=.2, lag=4, lift=5, flap=.4)]
LEGS = [((-10, 7, -8, -34), (9, 12, 8, 4)), ((-12, 9, -8, -40), (11, 14, 8, 8)), ((-16, 11, -8, -50), (12, 15, 8, 8)), ((-18, 12, -8, -54), (9, 12, 8, -4)), ((-17, 11, -8, -50), (8, 11, 8, -4)), ((-12, 8, -8, -38), (8, 10, 8, 2))]
# ------------------------------------------------------------------------------------------------ THIRST. st['mood'] 1 = grinning and spoiling for a fight, 2 = hardly a man any more: red eyes, on all fours, everything he does is a leap
B_ = dict(big=1)
MAUL1 = (4, [     # mood 2, first blow: flat on the ground like a cat, then both hands through whatever is in front of him
    K(fn=(-14, 0, -11, -14), ff=(10, 0, 11), py=-17, lean=44, nod=-26, hf=(28, 16, 16), hn=(24, 12, -20), lag=2, angry=1, mouth=.6),
    K(fn=(-19, 0, -11, -24), ff=(8, 0, 11), px=-7, py=-20, lean=50, nod=-32, twist=-18, hf=(18, 14, 24), hn=(20, 8, -22), lag=-3, lift=4, angry=1, mouth=.7),
    K(fn=(-22, 0, -11, -32), ff=(5, 0, 11), px=-10, py=-21, lean=46, nod=-32, twist=-40, hip=-14, hf=(-14, 34, 30), hn=(24, 8, -20), lag=-6, lift=8, angry=1, mouth=1),
    K(fn=(-22, 2, -11, -40), ff=(8, 4, 11, 10), px=-6, py=-18, gy=3, lean=40, nod=-28, twist=-46, hip=-18, hf=(-24, 62, 30), hn=(22, 14, -20), lag=-6, lift=10, angry=1, mouth=1),
    K(fn=(-34, 9, -11, -66), ff=(18, 8, 11, 24), gy=9, px=24, py=-13, lean=50, nod=-30, twist=50, hip=24, hf=(46, 48, 2), hn=(-20, 60, -28), lag=22, lift=16, sway=-4, angry=1, mouth=1, hx=5),
    K(fn=(-30, 3, -11, -56), ff=(26, 0, 11), px=26, py=-19, lean=52, nod=-30, twist=58, hip=26, hf=(30, 18, -6), hn=(-22, 62, -27), lag=18, lift=10, sway=-6, angry=1, mouth=1, hx=5),
    K(fn=(-22, 0, -11, -34), ff=(22, 0, 11), px=18, py=-19, lean=46, nod=-26, twist=30, hip=12, hf=(26, 14, 6), hn=(-4, 40, -26), lag=9, angry=1, mouth=.7, hx=3),
    K(fn=(-13, 0, -11, -10), ff=(12, 0, 11), px=6, py=-14, lean=36, nod=-20, twist=4, hf=(26, 22, 16), hn=(16, 22, -22), lag=3, angry=1, mouth=.4)])
MAUL2 = (3, [     # second: up off the floor, spinning, the near hand tearing upwards
    K(fn=(-14, 0, -11, -12), ff=(14, 0, 11), px=2, py=-18, lean=44, nod=-24, twist=36, hip=14, hf=(24, 20, 14), hn=(-16, 14, -28), lag=2, angry=1, mouth=.6),
    K(fn=(-15, 0, -11, -14), ff=(16, 0, 11), px=0, py=-22, lean=48, nod=-28, twist=52, hip=22, hf=(26, 22, 10), hn=(-26, 18, -28), lag=-4, angry=1, mouth=.8),
    K(fn=(-14, 0, -11, -18), ff=(18, 3, 11, 8), px=5, py=-20, lean=38, nod=-24, twist=26, hip=12, hf=(18, 30, 20), hn=(8, 8, -28), lag=6, angry=1, mouth=1),
    K(fn=(-30, 14, -11, -64), ff=(16, 16, 11, 10), gy=16, px=20, py=-6, lean=16, nod=-18, twist=-42, hip=-22, hf=(-20, 50, 30), hn=(48, 60, -8), lag=22, lift=14, sway=6, angry=1, mouth=1, hx=2),
    K(fn=(-26, 18, -11, -70), ff=(8, 20, 11, -10), gy=22, px=20, py=0, lean=-8, nod=-16, twist=-54, hip=-26, hf=(-24, 44, 30), hn=(49, 64, -16), lag=15, lift=16, sway=8, angry=1, mouth=1),
    K(fn=(-20, 6, -11, -40), ff=(16, 5, 11, 6), gy=8, px=14, py=-10, lean=16, nod=-16, twist=-26, hf=(4, 40, 26), hn=(38, 42, -22), lag=7, lift=8, sway=4, angry=1, mouth=.8),
    K(fn=(-13, 0, -11, -10), ff=(14, 0, 11), px=8, py=-15, lean=34, nod=-20, twist=-6, hf=(24, 26, 18), hn=(17, 28, -24), lag=3, angry=1, mouth=.5)])
MAUL3 = (5, [     # third: a bound high into the air with the coat out like wings, and down on top of them with everything he has
    K(fn=(-16, 0, -12, -16), ff=(12, 0, 12), py=-22, lean=48, nod=-28, hf=(22, 10, 22), hn=(18, 6, -26), lag=2, angry=1, mouth=.6),
    K(fn=(-20, 4, -12, -56), ff=(4, 9, 11, -30), gy=14, px=2, py=2, lean=6, nod=-18, hf=(-2, 78, 36), hn=(-12, 74, -40), lag=-3, lift=16, angry=1, mouth=.9),
    K(fn=(-22, 18, -11, -70), ff=(10, 22, 11, 0), gy=28, px=6, lean=-16, nod=-12, hf=(-10, 90, 38), hn=(-22, 84, -42), lag=4, lift=24, sway=4, angry=1, mouth=1),
    K(fn=(-26, 20, -11, -76), ff=(14, 24, 11, 8), gy=30, px=12, lean=-10, nod=-14, hf=(-6, 92, 38), hn=(-18, 86, -42), lag=8, lift=26, sway=-4, angry=1, mouth=1),
    K(fn=(-28, 17, -11, -80), ff=(12, 20, 11, 0), gy=24, px=17, lean=8, nod=-20, hf=(8, 92, 34), hn=(-4, 88, -38), lag=12, lift=26, angry=1, mouth=1),
    K(fn=(-32, 4, -12, -66), ff=(22, 0, 12), px=26, py=-20, lean=58, nod=-34, twist=4, hf=(46, 28, 8), hn=(42, 20, -15), lag=24, lift=26, angry=1, mouth=1, hx=6),
    K(fn=(-30, 0, -12, -54), ff=(22, 0, 12), px=27, py=-24, lean=62, nod=-36, twist=4, hf=(38, 8, 8), hn=(34, 5, -14), lag=17, lift=12, angry=1, mouth=1, hx=6),
    K(fn=(-24, 0, -12, -36), ff=(20, 0, 12), px=20, py=-23, lean=56, nod=-32, hf=(34, 9, 12), hn=(28, 6, -18), lag=8, lift=3, angry=1, mouth=.9, hx=4),
    K(fn=(-13, 0, -11, -12), ff=(12, 0, 11), px=7, py=-15, lean=38, nod=-22, hf=(26, 20, 16), hn=(18, 20, -22), lag=3, angry=1, mouth=.5)])
LUNGE2 = [        # mood 2, dash attack: a leap at the throat
    K(fn=(-20, 6, -11, -50), ff=(4, 5, 11, -20), px=0, py=-19, lean=46, nod=-26, hf=(6, 22, 26), hn=(-2, 18, -30), lag=10, lift=8, angry=1, mouth=.7, hx=2),
    K(fn=(-36, 20, -9, -86), ff=(-18, 23, 9, -70), gy=12, px=12, py=-6, lean=60, nod=-34, hf=(22, 62, 26), hn=(14, 58, -32), lag=26, lift=22, angry=1, mouth=1, hx=5),
    K(fn=(-40, 18, -9, -92), ff=(-20, 21, 9, -76), gy=10, px=20, py=-8, lean=64, nod=-38, twist=20, hf=(50, 50, 10), hn=(44, 40, -16), lag=28, lift=20, sway=-3, angry=1, mouth=1, hx=6),
    K(fn=(-34, 6, -10, -70), ff=(12, 4, 11, 0), gy=2, px=24, py=-19, lean=56, nod=-34, twist=30, hf=(38, 22, 6), hn=(30, 16, -18), lag=20, lift=12, sway=-5, angry=1, mouth=1, hx=5),
    K(fn=(-24, 0, -11, -40), ff=(20, 0, 11), px=16, py=-20, lean=50, nod=-30, twist=12, hf=(30, 12, 12), hn=(22, 10, -22), lag=9, angry=1, mouth=.8, hx=3),
    K(fn=(-13, 0, -11, -10), ff=(12, 0, 11), px=6, py=-14, lean=36, nod=-20, hf=(26, 22, 16), hn=(16, 22, -22), lag=3, angry=1, mouth=.4)]
attacks.DASHERS['jracula'] = SWOOP; attacks.DASHERS['jracula2'] = LUNGE2
def table(st):
    m = st.get('mood', 0)
    if m == 1: big = attacks.big; return dict(melee=(big(SPEAR, 'chop', .9), 5, dict(th=1, **B_)), melee2=(big(RIP, 'rise', .9), 5, dict(th=-1, noclear=1, **B_)), melee3=(big(JAWS, 'slam', .85), 7, B_), jmelee=(big(attacks.AIRCLAW, 'chop', .5), 4, dict(th=1)))
    if m == 2: return dict(melee=(MAUL1, 5, dict(th=1, **B_)), melee2=(MAUL2, 5, dict(th=-1, noclear=1, **B_)), melee3=(MAUL3, 7, B_), jmelee=(MAULAIR, 4, B_))
    return dict(melee=(SPEAR, 5, dict(th=1)), melee2=(RIP, 5, dict(th=-1, noclear=1)), melee3=(JAWS, 7), jmelee=(attacks.AIRCLAW, 4, dict(th=1)))
MAULAIR = (3, [   # in the air: both hands, straight down
    K(fn=(-14, 9, -10, -50), ff=(8, 14, 10, -10), lean=6, nod=-10, hf=(4, 76, 30), hn=(-8, 72, -36), lag=4, lift=10, angry=1, mouth=.7),
    K(fn=(-18, 12, -10, -60), ff=(6, 16, 10, -20), lean=-12, nod=-10, hf=(-8, 86, 32), hn=(-20, 80, -38), lag=6, lift=16, angry=1, mouth=1),
    K(fn=(-20, 13, -10, -66), ff=(4, 16, 10, -26), lean=-6, nod=-14, hf=(0, 90, 30), hn=(-10, 86, -36), lag=8, lift=18, angry=1, mouth=1),
    K(fn=(-28, 16, -10, -80), ff=(-6, 18, 10, -50), px=8, lean=46, nod=-30, hf=(44, 34, 10), hn=(38, 26, -16), lag=16, lift=22, angry=1, mouth=1, hx=4),
    K(fn=(-26, 15, -10, -74), ff=(-4, 16, 10, -46), px=8, lean=48, nod=-30, hf=(28, 14, 6), hn=(22, 10, -14), lag=13, lift=16, angry=1, mouth=1, hx=4),
    K(fn=(-16, 10, -10, -44), ff=(6, 12, 10, -10), px=4, lean=28, nod=-20, hf=(24, 24, 14), hn=(14, 22, -20), lag=6, lift=8, angry=1, mouth=.6)])
def rile(p, m):      # the poses all three share, wilder with every step
    fn, ff = (tuple(p['fn']) + (0,))[:4], (tuple(p['ff']) + (0,))[:4]
    p.update(lean=p.get('lean', 0) + 5 * m, py=p.get('py', 0) - 3.5 * m, nod=p.get('nod', 0) - 4.5 * m, lag=p.get('lag', 0) * (1 + .3 * m), lift=p.get('lift', 0) + 5 * m, sway=p.get('sway', 0) * (1 + .4 * m), angry=1, mouth=max(p.get('mouth', 0), .3 * m), fn=(fn[0] - 3 * m, fn[1], fn[2] - 1.2 * m, fn[3]), ff=(ff[0] + 2.5 * m, ff[1], ff[2] + 1.2 * m, ff[3])); return p
def rest(): return dict(fn=(-3, 0, -7), ff=(5, 0, 8), hn=(3, 34, -19), hf=(18, 38, 16), lean=0, twist=3, nod=1, nochest=1)
def pose(st, anim, i, n, get_):
    T = dict(range=OPEN, jrange=OPEN, combo=REACH, drain=BITE, special=SWARM).get(anim)
    if T:
        k = int(min(len(T) - 1, i)); p = dict(rest()); p.update(attacks.mix(T[k], T[min(len(T) - 1, k + 1)], i - k)); p.update(ph=i * .9, two=False, weapon=None, nochest=1)
        if anim in ('range', 'jrange', 'special'): p['noclear'] = int(p.get('flap', 0) > .3)
        if anim == 'jrange': p['fn'], p['ff'] = LEGS[k]; p['py'] = 0; p['lift'] = p.get('lift', 0) + 6
        if anim == 'drain': p['noclear'] = 1
        p['open'] = p.pop('flap', 0)
        if st.get('mood') and anim != 'drain' and p['open'] < .6:      # hunched over, he would hold his hands in front of his mouth
            for h in ('hf', 'hn'): p[h] = (p[h][0] + 5 * st['mood'], p[h][1] - 8 * st['mood'], p[h][2])
        if st.get('mood'): rile(p, st['mood'] * (.45 if anim == 'drain' else 1)); p['open'] *= 1 + .12 * st['mood']
        for h in ('hf', 'hn'): p[h] = (p[h][0] + max(0, p.get('px', 0)) * (1 if p[h][0] > 20 else 0), *p[h][1:])
        return p
    p = get_(st, 'walk' if anim == 'run' else anim, i, n); p.pop('flap', None)
    if anim == 'walk': c = math.cos(2 * math.pi * i / n); p.update(lean=5, nod=-1, hn=(1 - 9 * c, 35 + 2 * abs(c), -19), hf=(8 + 9 * c, 36 + 2 * abs(c), 17), nochest=1)
    elif anim == 'run':      # the emptier he is, the more of an animal he becomes: bent low, claws first, coat flat out behind him
        a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); w = 8; ft = lambda u, z: (lambda q: (17 - 68 * q, 0, z, -30 * max(0, (q - .3) / .2)) if q < .5 else (-17 + 68 * (q - .5), 3 + 13 * math.sin(math.pi * (q - .5) * 2), z, -40 * (1 - (q - .5) * 2)))(u % 1)
        p.update(fn=ft(i / n, -w), ff=ft(i / n + .5, w), px=3, py=-8 - 2.2 * math.cos(2 * a), lean=36, nod=-19 + 2 * math.sin(2 * a), hx=3, hyy=-2, twist=8 * c, hip=-10 * c, hf=(30 + 5 * c, 38 + 3 * s, 17), hn=(24 - 5 * c, 34 - 3 * s, -20), lag=17 + 2 * math.sin(2 * a), lift=12, sway=2.4 * s, mouth=.7, angry=1, nochest=1)
    elif anim in ('jump', 'fall'): p['nochest'] = 1
    m = st.get('mood', 0)
    if m: moody(p, anim, i, n, m)
    return p
def moody(p, anim, i, n, m):
    """standing, running and jumping when he is thirsty"""
    a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a)
    if anim == 'stand' and m == 1:      # shoulders forward, claws up in front of him, rocking, a wide grin
        p.update(fn=(-13, 0, -10, -8), ff=(12, 0, 11), px=2 + 1.2 * s, py=-8 - 1.4 * c, lean=17 + 1.6 * s, twist=-12 + 3 * s, hip=-5, nod=-8 + 1.5 * c, hf=(29 + 2 * s, 50 + 2.4 * c, 18), hn=(21 + 2 * c, 31 + 2.4 * s, -23), lag=4 + 2 * s, lift=4, sway=1.5 * c, angry=1, mouth=.12, nochest=1, hx=1)
    elif anim == 'stand':      # down on his haunches, one hand on the ground, chest heaving
        p.update(fn=(-17, 0, -12, -16), ff=(11, 0, 12), px=2 + 1.2 * s, py=-17 - 1.5 * c, lean=43 + 3 * s, twist=-8 + 4 * s, hip=-4, nod=-27 + 3 * c, hf=(30 + 1.5 * s, 25 + 3.5 * c, 19), hn=(24, 2, -22), lag=6 + 3 * s, lift=7 + 2 * c, sway=2.4 * c, angry=1, mouth=.7 + .3 * c, nochest=1, noclear=1, hx=3)
    elif anim == 'run' and m == 1: p.update(lean=p['lean'] + 7, py=p['py'] - 3, nod=p['nod'] - 5, lag=p['lag'] * 1.35, lift=17 + 3 * s, sway=p['sway'] * 1.6, mouth=.35, hf=(37 + 5 * c, 44 + 6 * s, 18), hn=(23 - 9 * c, 27 - 5 * s, -23))
    elif anim == 'run':      # he comes in low and straight like a thrown knife: head down, both arms swept back with the claws spread, the coat streaming, long hard strides
        ft = lambda u, z: (lambda q: (24 - 84 * q, 0, z, -42 * max(0, (q - .28) / .22)) if q < .5 else (-18 + 84 * (q - .5), 4 + 17 * math.sin(math.pi * (q - .5) * 2), z, -58 * (1 - (q - .5) * 2)))(u % 1)
        p.update(fn=ft(i / n, -8), ff=ft(i / n + .5, 8), gy=3.5 * abs(s), px=5, py=-13 - 2 * math.cos(2 * a), lean=50 + 1.5 * math.sin(2 * a), nod=-31 - 1.5 * math.sin(2 * a), hx=5, hyy=-1, twist=5 * c, hip=-9 * c, hf=(-21 + 3 * c, 41 + 2.5 * s, 25), hn=(-26 - 3 * c, 38 - 2.5 * s, -29), lag=27 + 3 * math.sin(2 * a), lift=24 + 3 * s, sway=2.6 * s, mouth=.55, angry=1, nochest=1, noclear=1)
    elif anim == 'jump': rile(p, m); p.update(hf=(24, 66, 26), hn=(6, 62, -32), lift=p['lift'] + 6)
RAKES = dict(melee=(5, (1,)), melee2=(5, (-1,)), melee3=(7, (1,)), jmelee=(4, (1,)), dashatk=(2, (1, -1)), djatk=(2, (1, -1)))      # the frame of the blow, and which hand strikes
def rakes(at, anim, i, st):
    """his claws leave smooth thin lines in the air along the way the hand has just gone. They grow with the blow, then run out behind it and fade: (polygons, how solid they still are). The path is one clean curve through the sampled positions of the hand"""
    m = st.get('mood', 0); H = RAKES.get(anim)
    if anim in ('dashatk', 'djatk') and not m or not H: return None
    h, sides = H; last = h + (2 if anim in ('dashatk', 'djatk') else 3)
    if not h - 1 < i <= last or anim in ('dashatk', 'djatk') and i < h: return None
    u1 = min(i, h + .9); u0 = max(h - (.85 if anim in ('dashatk', 'djatk') else 1.9), i - 2.3); out = []; S = np.linspace(u0, u1, 11); B = [at(u) for u in S]; f = lambda b, q: np.array(b.s.pt(q)[:2], float); n_ = 3 if not m else 4; fade = 1 - max(0, i - h) / (last - h + 1)
    for sd in sides:
        P = np.array([f(b, getattr(b, 'cf' if sd > 0 else 'cn')) for b in B]); C = np.array([f(b, b.arm[sd][0]) for b in B])
        D = np.hypot(*np.diff(P, axis=0).T); far = np.r_[np.cumsum(D[::-1])[::-1], 0]
        if D.sum() < 34: continue      # (too short to read as a cut: a few loose crumbs)
        k0 = max(0, int(np.argmax(far <= (52 if anim == 'melee2' and m < 2 else 96))) - 1); P, C = (np.array([(np.interp(np.linspace(k0, 10, 11), np.arange(11), A[:, k])) for k in (0, 1)]).T for A in (np.array([f(b, getattr(b, 'cf' if sd > 0 else 'cn')) for b in B]), np.array([f(b, b.arm[sd][0]) for b in B])))      # never longer than about an arm and a half
        T = np.linspace(0, 1, 11); fit = lambda A: [np.poly1d(np.polyfit(T, A[:, k], 3)) for k in (0, 1)]; px, py = fit(P); cx, cy = fit(C); at_ = lambda t: (np.array((px(t), py(t))), np.array((cx(t), cy(t))))
        for k in range(n_):
            off = (k - (n_ - 1) / 2) * (4.8, 5.6, 7.0)[m] + 7; j = (k * 7 % 5) * .03; L = []
            for t in np.linspace(j, 1, 15):
                p_, c_ = at_(t); r_ = p_ - c_; r_ = r_ / (np.hypot(*r_) + 1e-6); w = (2.3, 2.7, 3.7)[m] * (.45 + .55 * fade) * math.sin(math.pi * min(1, .04 + .96 * ((t - j) / (1 - j))) ** 1.6) + .2; o = p_ + r_ * off; L.append((tuple(o - r_ * w), tuple(o + r_ * w)))
            out.append(L)
    return (out, fade) if out else None
def glare(b, ax, ay):
    """two hard red lights where his eyes are (no streak behind them: it looked like a stray line): painted over the finished sprite"""
    pts = [b.s.pt(b.surf(y, -12))[:2] for y in (-23, 22)]; lag = b.g('lag')
    def f(size, fr, q=1):
        from PIL import Image, ImageDraw
        A = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(A)
        for k, (x, y) in enumerate(pts):
            X, Y = (ax + x) * q, (ay - y) * q
            for r, al in ((7.5, 46), (4.6, 70)): d.ellipse([X - r * q, Y - r * .8 * q, X + r * q, Y + r * .8 * q], fill=(255, 20, 30, al))
        return A
    return f
def streaks(at, anim, i):
    """four claws leave four thin red lines hanging in the air behind a straight thrust"""
    if not (anim in ('dashatk', 'djatk') and i in (2, 3)): return None
    b = at(i); f = lambda q: np.array(b.s.pt(q)[:2], float); h = f(b.cf); s_ = f(b.arm[1][0]); a = math.atan2(*(h - s_)[::-1]) if i == 3 and anim == 'melee' or i == 2 and anim in ('dashatk', 'djatk') else -.95; d = np.array((math.cos(a), math.sin(a))); n = np.array((-d[1], d[0])); L = 62 if anim == 'melee' else 84; out = []
    for k in range(4):
        e = h + d * (15 - abs(k - 1.5) * 2) + n * (k - 1.5) * 6.4; w = lambda q: 2.4 * math.sin(math.pi * q ** 1.7) + .2; out.append([(tuple(e - d * L * (1 - q) * (1 - .12 * k) - n * w(q)), tuple(e - d * L * (1 - q) * (1 - .12 * k) + n * w(q))) for q in np.linspace(0, 1, 11)])
    return out
# ------------------------------------------------------------------------------------------------ being drained: held up on tiptoe, head thrown back, arms jerking and going limp. 4 frames, loops
DRAINED = [
    K(fn=(-7, 2, -7, -30), ff=(3, 3, 7, -18), gy=4, py=-1, lean=-15, twist=-5, hn=(-8, 31, -20), hf=(3, 30, 20), nod=-26, mouth=.9, hx=-1),
    K(fn=(-6, 3, -7, -36), ff=(4, 2, 7, -14), gy=5, py=0, lean=-17, twist=-9, hn=(4, 43, -23), hf=(-2, 34, 21), nod=-29, mouth=1, hx=-2),
    K(fn=(-7, 2, -7, -30), ff=(2, 4, 7, -24), gy=4, py=-1, lean=-14, twist=-3, hn=(-6, 34, -20), hf=(12, 45, 21), nod=-25, mouth=.8, hx=-1),
    K(fn=(-8, 3, -7, -34), ff=(3, 2, 7, -16), gy=5, py=0, lean=-18, twist=-8, hn=(-10, 30, -19), hf=(1, 28, 19), nod=-30, mouth=1, hx=-2)]
def drained(st, i, rest_):
    k = int(i) % 4; p = dict(rest_); p.pop('two', None); p.pop('sd', None); p.update(DRAINED[k]); w = abs(rest_['fn'][2]) - 7; b = st.get('bulk', 1)
    p['fn'] = (p['fn'][0], p['fn'][1], p['fn'][2] - w, p['fn'][3]); p['ff'] = (p['ff'][0], p['ff'][1], p['ff'][2] + w, p['ff'][3]); p.update(two=False, weapon=None, angry=-1, noclear=1, nochest=1, ph=i * 1.4, lag=-3, clean=1, sway=(1.5, -1.5, 1, -1)[k], flap=(.2, .8, .4, 1.0)[k], hf=(p['hf'][0], p['hf'][1], p['hf'][2] * b ** .5), hn=(p['hn'][0], p['hn'][1], p['hn'][2] * b ** .5))
    if st.get('idlebow'): p.update(bow=0, aim=(.2, -1, .1))
    if st['id'].startswith('imp'): p['gy'] += 4
    return p
