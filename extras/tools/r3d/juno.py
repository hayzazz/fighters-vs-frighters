"""Juno, the kunoichi: her kunai and throwing stars and her key poses. Style and colours are in styles.py, clothes in outfits.py, hair and mask in heads.py.
Animations that end in _nk are the ones shown while her kunai is out of her hand."""
import math
import numpy as np
from core import *
import attacks
K = dict; LF = V(0, 0, 1); UP = V(0, 1, 0)
# ------------------------------------------------------------------------------------------------ weapons
def kunai(s, m, c, v, side=None, L=27):
    """c = the fist, v = where it points. A leaf-shaped blade with a raised spine, a bound grip, a ring on the end"""
    v = norm(v); e = norm(np.cross(v, LF) if side is None else side); f = np.cross(v, e); a, w, t = c + v * 5, c + v * 11, c + v * L
    s.group(); s.cone(m('wrapk'), c - v * 6, a, 1.5); s.group(); s.chain(m('kblade'), [c - v * 9.2 + (v * math.cos(q * .785) + e * math.sin(q * .785)) * 2.9 for q in range(9)], [.85] * 9); s.group(.3)
    for q in (1, -1):
        for z in (1, -1): s.tri(m('kblade'), a + f * z * .9, w + e * q * 4.3, w + f * z * 1.5, .35); s.tri(m('kblade'), w + f * z * 1.5, w + e * q * 4.3, t, .35)
    return t
def star(s, m, c, n, r=7.0, a0=.3):
    """a four-pointed throwing star lying in the plane with normal n"""
    n = norm(n); u = norm(np.cross(n, UP) if abs(n[1]) < .9 else V(1, 0, 0)); w = np.cross(n, u); at = lambda a, q: c + (u * math.cos(a) + w * math.sin(a)) * q; s.group(.3)
    for k in range(4): a = a0 + k * math.pi / 2; s.tri(m('kblade'), at(a, r), at(a + .8, r * .36), at(a - .8, r * .36), .7)
    s.ell(m('kblade'), c, (r * .36,) * 3); s.group(); s.ell(m('wrapk'), c - n * 1.2 * np.sign(n[2] or 1), (1.4, 1.4, 1.4))
def fingers(b, c, d):      # two straight fingers: the hand sign
    s, m = b.s, b.m; s.group(.3); [s.cone(m('glove'), c + LF * z, c + UP * 8.6 + LF * z * .8 + d * 1.0, 1.35, 1.1) for z in (-1.1, 1.1)]
# ------------------------------------------------------------------------------------------------ six cuts, each one starting where the last one ended. gy = height off the ground, flip = somersault (degrees, + = backwards), spin = turn on the spot
CUT1 = (2, [      # out of a crouch, flat along the ground, the blade ripped forward and up from behind her
    K(fn=(-14, 0, -10, -14), ff=(8, 0, 10), px=-8, py=-14, lean=24, twist=-46, hip=-18, hn=(26, 38, -10), hf=(-16, 40, 24), sd=(-.95, -.25, .1), nod=-12, lag=-3, angry=1),
    K(fn=(-26, 3, -9, -52), ff=(20, 9, 9, 16), gy=6, flip=-13, px=3, py=-14, lean=38, twist=-28, hip=-8, hn=(20, 40, -16), hf=(-13, 34, 24), sd=(-.88, -.46, .1), nod=-16, lag=13, angry=1, hx=2),
    K(fn=(-32, 2, -9, -56), ff=(31, 0, 9), gy=10, flip=-17, px=18, py=-19, lean=36, twist=44, hip=22, hn=(-28, 60, -24), hf=(38, 46, 4), sd=(.99, .06, 0), nod=-10, lag=20, lift=10, sway=-3, angry=1, hx=3),
    K(fn=(-31, 1, -9, -52), ff=(31, 0, 9), gy=6, flip=-11, px=19, py=-18, lean=28, twist=52, hip=24, hn=(-28, 58, -24), hf=(30, 70, 12), sd=(.58, .81, 0), nod=-10, lag=17, lift=8, sway=-5, angry=1, hx=2),
    K(fn=(-24, 0, -9, -36), ff=(27, 0, 9), gy=2, flip=-4, px=15, py=-14, lean=14, twist=40, hip=16, hn=(-20, 52, -24), hf=(13, 84, 18), sd=(-.15, .98, .1), nod=-8, lag=9, lift=4, angry=1, hx=1),
    K(fn=(-16, 0, -9, -20), ff=(20, 0, 9), px=9, py=-11, lean=5, twist=14, hip=4, hn=(4, 50, -22), hf=(4, 84, 21), sd=(-.5, .86, .1), nod=-5, lag=4, angry=1)])
CUT2 = (2, [      # a hop, and down with her whole weight
    K(fn=(-13, 7, -9, -44), ff=(13, 13, 9, 14), gy=13, flip=12, px=5, py=0, lean=-6, twist=-28, hip=-8, hn=(24, 56, -16), hf=(2, 88, 21), sd=(-.5, .86, .1), nod=-6, lag=4, lift=8, angry=1),
    K(fn=(-17, 9, -9, -54), ff=(19, 18, 9, 22), gy=22, flip=20, px=9, py=1, lean=-15, twist=-42, hip=-14, hn=(28, 58, -14), hf=(-8, 88, 22), sd=(-.92, .38, .1), nod=-6, lag=0, lift=12, angry=1),
    K(fn=(-24, 0, -10, -38), ff=(28, 0, 10), gy=9, flip=-17, px=16, py=-18, lean=38, twist=34, hip=16, hn=(-26, 64, -24), hf=(35, 38, 4), sd=(.86, -.50, 0), lag=17, lift=20, sway=-3, angry=1, hx=3, hyy=-1),
    K(fn=(-25, 0, -10, -40), ff=(28, 0, 10), gy=8, flip=-15, px=17, py=-20, lean=44, twist=48, hip=20, hn=(-28, 60, -24), hf=(20, 18, -6), sd=(.12, -.99, -.1), lag=14, lift=12, sway=-5, angry=1, hx=3, hyy=-2),
    K(fn=(-20, 0, -10, -28), ff=(25, 0, 10), gy=3, flip=-7, px=14, py=-18, lean=34, twist=50, hip=18, hn=(-24, 50, -24), hf=(2, 26, -16), sd=(-.80, -.55, -.2), lag=8, lift=4, angry=1, hx=2, hyy=-1),
    K(fn=(-15, 0, -10, -16), ff=(20, 0, 10), px=8, py=-15, lean=20, twist=30, hip=10, hn=(-16, 46, -23), hf=(-2, 36, -14), sd=(-.75, .1, -.3), lag=3, angry=1)])
CUT3 = (2, [      # everything in one line behind the point
    K(fn=(-13, 0, -10, -12), ff=(15, 0, 10), px=0, py=-16, lean=14, twist=-34, hip=-12, hn=(28, 48, -12), hf=(-10, 44, 23), sd=(.95, .10, .1), nod=-6, lag=0, angry=1),
    K(fn=(-20, 2, -10, -40), ff=(22, 8, 10, 18), gy=2, flip=8, px=5, py=-16, lean=18, twist=-44, hip=-16, hn=(31, 49, -10), hf=(-15, 46, 24), sd=(1, .02, .05), nod=-8, lag=6, angry=1),
    K(fn=(-38, 3, -8, -66), ff=(33, 0, 9), gy=9, flip=-15, px=25, py=-21, lean=43, twist=48, hip=26, hn=(-34, 62, -24), hf=(45, 55, 3), sd=(.966, .27, 0), nod=-16, lag=23, lift=12, sway=-3, angry=1, hx=4, hyy=-1),
    K(fn=(-37, 3, -8, -64), ff=(33, 0, 9), gy=8, flip=-14, px=25, py=-21, lean=42, twist=48, hip=26, hn=(-33, 60, -24), hf=(44, 54, 3), sd=(.966, .25, 0), nod=-16, lag=18, lift=8, sway=-5, angry=1, hx=4, hyy=-1),
    K(fn=(-26, 1, -9, -40), ff=(27, 0, 9), gy=2, flip=-6, px=16, py=-17, lean=28, twist=36, hip=16, hn=(-20, 52, -24), hf=(30, 44, 8), sd=(.94, .34, .05), nod=-10, lag=9, lift=4, angry=1, hx=2),
    K(fn=(-14, 0, -9, -14), ff=(19, 0, 9), px=9, py=-14, lean=16, twist=22, hip=8, hn=(-4, 46, -23), hf=(20, 44, 14), sd=(.9, .1, .3), nod=-6, lag=4, angry=1)])
CUT4 = (2, [      # off the ground and once right round, arms out, legs drawn up
    K(fn=(-13, 0, -10, -14), ff=(16, 0, 10), px=5, py=-16, lean=20, twist=30, hn=(-6, 38, -23), hf=(16, 40, 14), sd=(.7, -.3, .5), nod=-8, lag=2, angry=1),
    K(fn=(-16, 8, -9, -50), ff=(9, 14, 9, -10), gy=16, flip=-12, px=9, py=-4, lean=12, twist=14, hn=(-26, 54, -24), hf=(35, 49, 8), sd=(1, .02, .1), nod=-4, lag=14, lift=16, sway=4, angry=1),
    K(fn=(-20, 13, -8, -62), ff=(7, 17, 9, -24), gy=24, flip=-16, px=13, py=-3, lean=14, twist=10, hn=(-29, 58, -24), hf=(38, 50, 5), sd=(1, 0, .05), nod=-5, lag=18, lift=20, sway=6, angry=1, hx=1),
    K(fn=(-20, 13, -8, -62), ff=(7, 17, 9, -24), gy=20, flip=-12, px=14, py=-3, lean=13, twist=6, hn=(-28, 57, -24), hf=(37, 50, 8), sd=(.98, 0, .2), nod=-5, lag=16, lift=20, sway=7, angry=1, hx=1),
    K(fn=(-17, 5, -9, -44), ff=(18, 6, 9, 6), gy=7, flip=-5, px=13, py=-8, lean=18, twist=-14, hn=(-20, 54, -24), hf=(30, 46, 20), sd=(.6, -.1, .8), nod=-6, lag=11, lift=16, sway=5, angry=1),
    K(fn=(-16, 0, -10, -22), ff=(20, 0, 10), px=8, py=-19, lean=28, twist=-26, hip=-8, hn=(18, 38, -18), hf=(-2, 26, 23), sd=(-.75, -.6, .1), nod=-10, lag=6, lift=6, angry=1, hyy=-1)])
CUT5 = (2, [      # the rising cut that takes her with it: up, and over backwards
    K(fn=(-14, 0, -10, -14), ff=(16, 0, 10), px=4, py=-20, lean=30, twist=-30, hip=-12, hn=(22, 34, -16), hf=(-6, 22, 23), sd=(-.85, -.5, .1), nod=-14, lag=1, angry=1, hyy=-1),
    K(fn=(-14, 0, -10, -18), ff=(17, 1, 10, 4), px=8, py=-18, lean=26, twist=-10, hip=-4, hn=(16, 34, -20), hf=(14, 18, 18), sd=(.45, -.89, .1), nod=-12, lag=5, angry=1),
    K(fn=(-13, 3, -9, -46), ff=(15, 8, 9, 0), gy=6, flip=10, px=13, py=0, lean=3, twist=34, hip=14, hn=(-18, 38, -24), hf=(33, 66, 8), sd=(.76, .65, 0), nod=-8, lag=10, lift=-6, sway=-3, angry=1, noclear=1),
    K(fn=(-8, 10, -9, -40), ff=(13, 20, 9, 20), gy=24, flip=74, px=8, py=2, lean=-16, twist=24, hip=8, hn=(-6, 46, -26), hf=(14, 90, 16), sd=(.12, .99, .05), nod=-16, lag=2, lift=8, sway=-3, angry=1, noclear=1),
    K(fn=(4, 22, -9, 20), ff=(15, 25, 9, 30), gy=28, flip=188, px=2, py=0, lean=14, twist=8, hn=(20, 40, -20), hf=(24, 70, 17), sd=(.7, .7, .05), nod=-4, lag=3, lift=10, angry=1, noclear=1),
    K(fn=(-2, 12, -9, 0), ff=(14, 15, 9, 16), gy=16, flip=296, px=0, py=0, lean=12, twist=0, hn=(4, 44, -25), hf=(26, 50, 19), sd=(.85, .5, .05), nod=0, lag=2, lift=12, angry=1, noclear=1),
    K(fn=(-13, 0, -10, -16), ff=(14, 0, 10), flip=360, px=0, py=-17, lean=24, twist=-14, hip=-4, hn=(16, 28, -19), hf=(-4, 44, 24), sd=(-.7, .7, .1), nod=-10, lag=5, lift=14, angry=1, hyy=-1)])
CUT6 = (5, [      # the last one: up over their heads, a somersault with the blade out, and down on one knee with it in the floor
    K(fn=(-13, 0, -10, -16), ff=(14, 0, 10), px=0, py=-20, lean=30, twist=-10, hn=(14, 24, -22), hf=(4, 26, 23), sd=(-.7, -.7, .1), nod=-14, lag=1, angry=1, hyy=-1),
    K(fn=(-15, 1, -9, -62), ff=(6, 14, 9, 0), gy=17, flip=-6, px=6, py=3, lean=-8, twist=-24, hn=(12, 74, -26), hf=(0, 88, 20), sd=(-.35, .93, .1), nod=-14, lag=7, lift=-8, angry=1, noclear=1),
    K(fn=(-4, 16, -9, -20), ff=(12, 24, 9, 10), gy=34, flip=-84, px=6, py=0, lean=14, twist=-12, hn=(-8, 56, -27), hf=(12, 92, 16), sd=(.05, 1, .05), nod=4, lag=9, lift=2, sway=3, angry=1, noclear=1),
    K(fn=(2, 24, -9, 10), ff=(14, 27, 9, 24), gy=38, flip=-186, px=8, py=0, lean=22, twist=-4, hn=(-12, 52, -27), hf=(15, 91, 15), sd=(.12, .99, .05), nod=10, lag=10, lift=4, angry=1, noclear=1),
    K(fn=(-9, 15, -9, -40), ff=(15, 18, 9, 16), gy=26, flip=-296, px=10, py=0, lean=4, twist=-22, hn=(-4, 60, -27), hf=(2, 92, 19), sd=(-.35, .93, .1), nod=2, lag=9, lift=10, angry=1, noclear=1),
    K(fn=(-26, 0, -10, -46), ff=(25, 0, 12), flip=-360, px=20, py=-22, lean=44, twist=26, hip=12, hn=(-32, 66, -24), hf=(34, 24, 5), sd=(.62, -.78, 0), nod=-14, lag=21, lift=26, sway=-3, angry=1, hx=4, hyy=-3),
    K(fn=(-26, 0, -10, -46), ff=(25, 0, 12), flip=-360, px=20, py=-23, lean=46, twist=28, hip=12, hn=(-31, 62, -24), hf=(33, 22, 5), sd=(.60, -.80, 0), nod=-12, lag=15, lift=14, sway=-5, angry=1, hx=4, hyy=-3),
    K(fn=(-24, 0, -10, -42), ff=(24, 0, 12), flip=-360, px=18, py=-21, lean=40, twist=26, hip=10, hn=(-24, 54, -24), hf=(31, 25, 6), sd=(.62, -.78, 0), nod=-10, lag=7, lift=4, angry=1, hx=3, hyy=-2),
    K(fn=(-9, 0, -9, -4), ff=(12, 0, 9), flip=-360, px=6, py=-8, lean=14, twist=8, hip=4, hn=(-2, 38, -21), hf=(20, 38, 14), sd=(.85, .5, .1), nod=-3, lag=2, angry=1)])
AIRCUT = (3, [
    K(fn=(-11, 8, -8, -36), ff=(12, 14, 8, 10), lean=-2, twist=-16, hn=(16, 50, -20), hf=(0, 84, 22), sd=(-.3, .95, .1), lag=4, angry=1),
    K(fn=(-15, 11, -8, -50), ff=(14, 17, 8, 14), lean=-10, twist=-30, hn=(21, 50, -17), hf=(-10, 86, 23), sd=(-.85, .5, .1), lag=1, lift=5, angry=1, nod=-6),
    K(fn=(-16, 12, -8, -54), ff=(15, 18, 8, 14), lean=-13, twist=-34, hn=(23, 50, -15), hf=(-13, 84, 23), sd=(-.95, .28, .1), lag=0, lift=6, angry=1, nod=-6),
    K(fn=(-22, 14, -8, -62), ff=(7, 9, 8, -10), px=5, lean=27, twist=34, hn=(-17, 56, -23), hf=(37, 52, 5), sd=(.98, -.08, 0), lag=12, lift=11, angry=1, hx=3),
    K(fn=(-23, 16, -8, -64), ff=(0, 8, 8, -20), px=6, lean=34, twist=44, hn=(-18, 58, -23), hf=(27, 30, -1), sd=(.45, -.89, 0), lag=12, lift=14, angry=1, hx=3),
    K(fn=(-16, 10, -8, -42), ff=(4, 8, 8), px=3, lean=20, twist=24, hn=(-8, 50, -22), hf=(21, 34, 8), sd=(.6, -.78, .1), lag=8, lift=9, angry=1)])
TELE = (2, [      # out of nowhere: she snatches the kunai up out of a crouch and turns once right round with it
    K(fn=(-13, 0, -10, -16), ff=(17, 0, 10), px=4, py=-17, lean=26, twist=10, hn=(-12, 46, -25), hf=(26, 24, 12), sd=(.80, -.6, .1), lag=8, lift=12, angry=1, hyy=-1),
    K(fn=(-13, 0, -10, -16), ff=(17, 0, 10), px=4, py=-14, lean=16, twist=10, hn=(-20, 50, -24), hf=(36, 44, 8), sd=(1, 0, .1), lag=12, lift=14, angry=1),
    K(fn=(-13, 0, -10, -16), ff=(17, 0, 10), px=4, py=-13, lean=14, twist=10, hn=(-22, 52, -24), hf=(38, 48, 6), sd=(1, .03, .05), lag=14, lift=16, angry=1),
    K(fn=(-13, 0, -10, -16), ff=(17, 0, 10), px=4, py=-13, lean=14, twist=10, hn=(-22, 52, -24), hf=(38, 48, 6), sd=(1, .03, .05), lag=14, lift=16, angry=1),
    K(fn=(-13, 0, -10, -16), ff=(18, 0, 10), px=5, py=-13, lean=14, twist=-14, hn=(-16, 48, -24), hf=(32, 50, 18), sd=(.7, .1, .7), lag=10, lift=10, sway=5, angry=1),
    K(fn=(-10, 0, -9), ff=(13, 0, 9), px=3, py=-9, lean=11, twist=-14, hn=(2, 42, -22), hf=(18, 44, 22), sd=(.2, .95, .3), lag=5, angry=1)])
DASHCUT = [       # head down, arms streaming back like a runner in the dark, then one long cut as she goes past
    K(fn=(-18, 5, -9, -44), ff=(12, 6, 9, 12), px=2, py=-12, lean=34, twist=6, hn=(-22, 44, -24), hf=(-16, 42, 24), sd=(-.9, .35, .1), lag=13, angry=1, nod=-12, hx=2),
    K(fn=(-27, 8, -9, -62), ff=(20, 7, 9, 14), px=9, py=-13, lean=40, twist=-8, hn=(-22, 50, -25), hf=(-14, 50, 24), sd=(-.96, .2, .1), lag=19, sway=2, angry=1, nod=-16, hx=3),
    K(fn=(-28, 1, -9, -48), ff=(29, 0, 9), px=16, py=-16, lean=34, twist=40, hip=20, hn=(-26, 58, -23), hf=(43, 46, 4), sd=(1, .02, 0), lag=20, lift=8, sway=-3, angry=1, hx=3, hyy=-1),
    K(fn=(-27, 1, -9, -48), ff=(30, 0, 9), px=17, py=-17, lean=36, twist=50, hip=22, hn=(-26, 56, -23), hf=(32, 33, -4), sd=(.72, -.7, -.1), lag=15, lift=4, sway=-4, angry=1, hx=3, hyy=-1),
    K(fn=(-18, 0, -9, -28), ff=(24, 0, 9), px=12, py=-13, lean=26, twist=38, hip=14, hn=(-14, 48, -23), hf=(22, 32, -2), sd=(.3, -.95, -.1), lag=8, angry=1, hx=2),
    K(fn=(-8, 0, -8), ff=(11, 0, 8), px=4, py=-6, lean=11, twist=10, hip=4, hn=(-2, 38, -20), hf=(19, 38, 14), sd=(.86, .5, .1), lag=2, angry=1)]
# ------------------------------------------------------------------------------------------------ throws and the hand sign
FLICK = [         # a star from the near hand: curled in across the chest, then snapped out flat
    K(fn=(-7, 0, -8), ff=(7, 0, 9), px=-1, py=-5, lean=6, twist=18, hip=6, hn=(18, 42, -13), hf=(3, 38, 23), sd=(-.55, .8, .1), angry=1, st=1),
    K(fn=(-9, 0, -8), ff=(8, 0, 9), px=-3, py=-6, lean=2, twist=38, hip=14, hn=(12, 47, -14), hf=(-7, 42, 24), sd=(-.8, .58, .1), lag=-1, angry=1, st=1),
    K(fn=(-15, 0, -8, -18), ff=(20, 0, 9), px=8, py=-9, lean=16, twist=-30, hip=-12, hn=(46, 52, -14), hf=(-14, 44, 24), sd=(-.9, .4, .1), lag=11, sway=4, angry=1, hx=-1),
    K(fn=(-15, 0, -8, -18), ff=(20, 0, 9), px=9, py=-9, lean=16, twist=-36, hip=-14, hn=(47, 50, -18), hf=(-14, 44, 24), sd=(-.9, .4, .1), lag=8, sway=5, angry=1, hx=-1),
    K(fn=(-12, 0, -8, -10), ff=(16, 0, 9), px=6, py=-7, lean=12, twist=-22, hip=-8, hn=(30, 46, -21), hf=(-4, 40, 23), sd=(-.4, .9, .1), lag=4, angry=1),
    K(fn=(-7, 0, -8), ff=(9, 0, 9), px=2, py=-5, lean=8, twist=-4, hn=(12, 40, -20), hf=(16, 38, 17), sd=(.6, .8, .1), lag=2, angry=1)]
HURL = [          # the kunai itself: right back past the ear, then the whole body after it. It leaves her hand on frame 3
    K(fn=(-9, 0, -9), ff=(7, 0, 9), px=-3, py=-6, lean=0, twist=-26, hip=-8, hn=(24, 50, -14), hf=(-6, 74, 23), sd=(.2, .95, .1), lag=0, angry=1),
    K(fn=(-11, 0, -9), ff=(7, 0, 9), px=-6, py=-7, lean=-9, twist=-40, hip=-16, hn=(29, 54, -10), hf=(-13, 80, 23), sd=(.75, .66, .05), lag=-3, angry=1, hyy=-1),
    K(fn=(-11, 0, -9), ff=(12, 7, 9, 14), px=-4, py=-7, lean=-10, twist=-44, hip=-18, hn=(30, 54, -8), hf=(-14, 80, 23), sd=(.97, .22, .05), lag=-4, angry=1, hyy=-1),
    K(fn=(-19, 0, -9, -28), ff=(27, 0, 9), px=15, py=-12, lean=26, twist=40, hip=18, hn=(-20, 48, -23), hf=(45, 53, 5), sd=(1, 0, 0), lag=15, sway=-4, angry=1, hx=2),
    K(fn=(-18, 2, -9, -36), ff=(27, 0, 9), px=16, py=-13, lean=32, twist=46, hip=20, hn=(-20, 50, -23), hf=(34, 32, -4), sd=(1, 0, 0), lag=13, sway=-4, angry=1, hx=2),
    K(fn=(-9, 0, -9), ff=(14, 0, 9), px=6, py=-7, lean=14, twist=16, hip=6, hn=(-4, 40, -21), hf=(20, 38, 13), sd=(1, 0, 0), lag=4, angry=1)]
SEAL = [          # both hands come together, two fingers up; the coat lifts
    K(fn=(-8, 0, -8), ff=(8, 0, 9), py=-9, lean=14, twist=-4, hf=(18, 36, 16), hn=(8, 36, -19), sd=(.5, -.85, .1), nod=6, angry=1, lag=1),
    K(fn=(-8, 0, -8), ff=(8, 0, 9), py=-6, lean=7, twist=-6, hf=(27, 46, 5), hn=(22, 47, -13), sd=(.30, -.94, .1), nod=3, angry=1, seal=1, lag=3, lift=3)] + [
    K(fn=(-8, 0, -8), ff=(8, 0, 9), py=-5 + .5 * math.sin(k * 1.57), lean=5, twist=-6, hf=(27, 46.5, 4), hn=(24, 47, -8), sd=(.25, -.96, .1), nod=2, angry=1, seal=1, lag=6 + 2 * (k % 2), lift=9 + 3 * (k % 2), sway=(3, -3, 3, -3)[k]) for k in range(4)] + [
    K(fn=(-8, 0, -8), ff=(8, 0, 9), py=-8, lean=10, twist=-6, hf=(27, 44, 4), hn=(24, 44, -8), sd=(.25, -.96, .1), nod=5, angry=1, seal=1, lag=8, lift=14),
    K(fn=(-8, 0, -8), ff=(8, 0, 9), py=-6, lean=8, twist=-2, hf=(20, 38, 14), hn=(6, 36, -18), sd=(.85, .5, .1), nod=1, angry=1, lag=3, lift=4)]
def trails(at, anim, i):
    """clean arcs for her cuts, in units round her feet: (polygons under her, polygons over her). at(u) = the posed model at frame u"""
    un, ov = [], []; f = lambda b, q: np.array(b.s.pt(q)[:2], float)
    if anim == 'melee3':      # the stab: one straight streak
        if i != 2: return un, ov
        t = f(at(2), at(2).segs[0][1]); w = lambda q: 4.6 * math.sin(math.pi * q ** 1.5); return [[((t[0] - 46 + 62 * q, t[1] - w(q)), (t[0] - 46 + 62 * q, t[1] + w(q))) for q in np.linspace(0, 1, 15)]], ov
    if anim in ('melee4', 'blink'):      # a flat ring round her, the front half passing in front
        big = anim == 'blink'; w = {1: (0, 80), 2: (30, 215), 3: (190, 340), 4: (300, 400)}
        if i not in w: return un, ov
        a0, a1 = w[i]; rx, ry_, c = (66, 15, (4, 45)) if big else (64, 14, (11, 48 + (0, 10, 16, 13, 4)[int(i)])); run = []
        for q in range(29):      # angle 0 = out in front of her, 90 = away from the camera, 180 = behind, 270 = nearest the camera
            a = math.radians(a0 + (a1 - a0) * q / 28); k = q / 28; p = lambda r, y=0: (c[0] + math.cos(a) * rx * r, c[1] + math.sin(a) * ry_ * r + y); th = .06 + .10 * k; run.append((p(1 - th, 3 + 4 * k), p(1.0), math.sin(a) >= 0))
        for side, out in ((True, un), (False, ov)):
            seg = []
            for x in run + [None]:
                if x and x[2] == side: seg.append((x[0], x[1]))
                elif seg: out.append(seg) if len(seg) > 3 else 0; seg = []
        return un, ov
    if anim == 'melee5' and 3 <= i <= 5 or anim == 'melee6' and 1 <= i <= 4:      # head over heels: the point draws a circle round her middle
        A, B = at(i - 1.05), at(i); g = lambda b: np.array((b.p.get('px', 0) * .6, 46 + b.p.get('gy', 0)), float); c0, c1, t0, t1 = g(A), g(B), f(A, A.segs[0][1]), f(B, B.segs[0][1]); up = 1 if anim == 'melee5' else -1; p0, p1 = (math.atan2(*(t - c)[::-1]) for c, t in ((c0, t0), (c1, t1))); d = p1 - p0
        while d * up < 0: d += 2 * math.pi * up
        r0, r1 = np.hypot(*(t0 - c0)), np.hypot(*(t1 - c1)); pts = []
        for q in range(19): t = q / 18; c = c0 + (c1 - c0) * t; r = r0 + (r1 - r0) * t; a = p0 + d * t; u = np.array((math.cos(a), math.sin(a))); pts.append((tuple(c + u * (r - 20)), tuple(c + u * (r + 3))))
        return [pts], ov
    A, B = at(max(0, i - 1.1)), at(i); s0, s1, t0, t1 = f(A, A.arm[1][0]), f(B, B.arm[1][0]), f(A, A.segs[0][1]), f(B, B.segs[0][1]); up = {'melee': 1, 'melee5': 1}.get(anim, -1)
    p0, p1 = (math.atan2(*(t - s)[::-1]) for s, t in ((s0, t0), (s1, t1))); d = p1 - p0
    while d * up < -.5: d += 2 * math.pi * up
    while abs(d) > 1.8 * math.pi: d -= 2 * math.pi * up
    if abs(d) < .25: return un, ov
    r0, r1 = max(38, np.hypot(*(t0 - s0))), np.hypot(*(t1 - s1)); pts = []
    for q in range(17): t = q / 16; c = s0 + (s1 - s0) * t; r = r0 + (r1 - r0) * t; a = p0 + d * t; u = np.array((math.cos(a), math.sin(a))); pts.append((tuple(c + u * (r - 20)), tuple(c + u * (r + 3))))
    return [pts], ov
LEGS = [((-11, 8, -8, -36), (9, 12, 8, 4)), ((-13, 9, -8, -42), (11, 14, 8, 8)), ((-18, 12, -8, -54), (10, 13, 8, 0)), ((-18, 12, -8, -54), (9, 12, 8, -4)), ((-16, 11, -8, -48), (8, 11, 8, -4)), ((-12, 8, -8, -38), (8, 10, 8, 2))]
attacks.DASHERS['juno'] = DASHCUT
def _roll(f, u, **q):      # one key of the somersault: f = how far round she is, u = how tightly she is tucked
    L = lambda a, b: tuple(x + (y - x) * u for x, y in zip(a, b))
    return K(dict(fn=L((-14, 1, -8, -46), (7, 27, -8, 8)), ff=L((10, 5, 8, -8), (17, 29, 8, 14)), flip=f, py=0, lean=6 + 34 * u, twist=-8, hn=L((-16, 60, -26), (23, 30, -17)), hf=L((26, 66, 18), (25, 36, 14)), sd=(.82, .55, .1), nod=6 + 14 * u, lag=16 + 6 * u, lift=12, angry=1, noclear=1), **q)
ROLL = [_roll(-14, .10, lag=8, lift=-6), _roll(-62, .72), _roll(-122, 1), _roll(-178, 1), _roll(-234, 1), _roll(-290, .92), _roll(-334, .45), _roll(-360, .06, lag=5, lift=14)]      # her jump in mid-air: knees to the chest, head over heels, and open again
def table(st): return dict(melee=(CUT1, 2), melee2=(CUT2, 2), melee3=(CUT3, 2), melee4=(CUT4, 2), melee5=(CUT5, 2), melee6=(CUT6, 5), jmelee=(AIRCUT, 3), blink=(TELE, 2))
def rest(): return dict(fn=(-6, 0, -8), ff=(6, 0, 9), hn=(1, 35, -19), hf=(20, 39, 15), sd=(.86, .50, .1), lean=5, twist=6, py=-2.6, nod=-2, nochest=1)
def pose(st, anim, i, n, get_):
    base = anim.replace('_nk', ''); T = dict(range=FLICK, jrange=FLICK, combo=HURL, special=SEAL, flip=ROLL).get(base); held = st.get('weapon')
    if T:
        k = int(min(len(T) - 1, i)); p = dict(rest()); p.update(attacks.mix(T[k], T[min(len(T) - 1, k + 1)], i - k)); p.update(ph=i * .9, two=False, weapon=held, nochest=1)
        if base in ('range', 'jrange'): p['nstar'] = int(k < 2)
        if base == 'jrange': p['fn'], p['ff'] = LEGS[k]; p['py'] = 0; p['lift'] = p.get('lift', 0) + 6
        if base == 'combo' and i >= 2.6: p['weapon'] = None
        if base == 'special': p['seal'] = int(1 <= k <= 6)
        for h in ('hf', 'hn'): p[h] = (p[h][0] + max(0, p.get('px', 0)) * (1 if p[h][0] > 20 else 0), *p[h][1:])
        return p
    p = get_(st, base, i, n)
    if base == 'dashatk': p['trail'] = int(1.5 <= i < 4)
    elif base.startswith(('melee', 'jmelee')):
        h = table(st)[base][1]; p['trail'] = int((h - .6 <= i <= h + 1.6) or base == 'melee4' and 1 <= i <= 4 or base == 'melee5' and 2 <= i <= 5 or base == 'melee6' and 1 <= i <= 6); p['nochest'] = 1
        if base == 'melee4': u = max(0.0, min(1.0, (i - .3) / 4.0)); p['spin'] = -360 * u if u < 1 else 0
    elif base == 'blink': u = max(0.0, min(1.0, (i - .3) / 3.9)); p.update(spin=-360 * u if u < 1 else 0, trail=int(.8 <= i <= 4.4), nochest=1, wtrail=0)
    elif base == 'walk': c = math.cos(2 * math.pi * i / n); p.update(lean=17, nod=-8, hn=(-3 - 13 * c, 37 + 3 * abs(c), -21), hf=(8 + 13 * c, 38 + 3 * abs(c), 18), sd=(.72 + .2 * c, .55 - .3 * c, .1), lag=8, nochest=1)
    elif base == 'fall': p.update(sd=(.7, .7, .1), nochest=1)
    elif base == 'jump': p.update(nochest=1)
    return p
