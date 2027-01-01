"""3D poses. Idle and walk cycles are made here; attacks reuse the key-frame timing of poses.py (arm angles -> 3D hand targets, plus body twist, lunge and cloth drag)."""
import math, os, sys
import numpy as np
import poses, attacks, jerome, juno, jracula, bosses, newcast
from core import V, norm, seq
sn = lambda a: math.sin(math.radians(a)); cs = lambda a: math.cos(math.radians(a))

def rest(st):
    """resting stance: feet, hands, weapon direction"""
    z = st.get('stance'); w = st.get('weapon'); i = st['id']
    if i == 'juno': return juno.rest()
    if i == 'jacques': return newcast.rest_j()
    if i in ('jasper', 'jackson'): import newcast2; return getattr(newcast2, 'rest_' + i)()
    if i in ('pirate', 'pirate_gunner'): import portcast; return portcast.rest_p() if i == 'pirate' else portcast.rest_g()
    if i == 'jupiter': return newcast.rest_u()
    if i == 'farmer': import harvest; return harvest.rest_f()
    if i == 'jracula': return jracula.rest()
    if i == 'jerome': return dict(fn=(-3, 0, -7), ff=(5, 0, 8), hn=(4, 33, -18), hf=(21, 39, 14), lean=1, twist=2, nochest=1)
    if i == 'zombie_boss': return dict(fn=(-5, 0, -9), ff=(5, 0, 9), hn=(8, 36, -25), hf=(17, 50, 17), sd=(-.80, .60, .10), lean=7, twist=5, py=-1.5, hx=1, nod=-3)      # the coffin lies over his far shoulder
    if i == 'zombie_thrower': return dict(fn=(-5, 0, -7), ff=(5, 0, 7), hn=(19, 41, -17), hf=(27, 52, 14), sd=(.5, .85, 0), lean=7, twist=5, py=-1.5, hx=1, nod=-3)      # (he is broad: his fist stays below his beard)
    if i == 'thrall': return dict(fn=(-5, 0, -7), ff=(5, 0, 7), hn=(23, 45, -16), hf=(27, 54, 13), sd=(.5, .85, 0), lean=7, twist=5, py=-1.5, hx=1, nod=-3)
    if z == 'zomb': return dict(fn=(-5, 0, -7), ff=(5, 0, 7), hn=(24, 47, -14), hf=(27, 58, 11), sd=(.5, .85, 0), lean=7, twist=5, py=-1.5, hx=1, nod=-3)
    if i == 'god': return dict(fn=(-10, 0, -14), ff=(9, 0, 14), hn=(9, 30, -31), hf=(20, 34, 28), lean=10, twist=3, py=-2, nod=2, hx=2)
    if i == 'stalker': return dict(fn=(-5, 0, -7), ff=(6, 0, 8), hn=(8, 40, -19), hf=(17, 36, 19), lean=9, twist=2, py=-2, nod=-4, hx=1)
    if i == 'abyss_boss': return dict(fn=(-6, 0, -12), ff=(6, 0, 12), hn=(6, 36, -27), hf=(18, 40, 25), lean=8, twist=2, py=-2, nod=-3)
    if z == 'beast': return dict(fn=(-8, 0, -9), ff=(7, 0, 9), hn=(15, 35, -20), hf=(20, 40, 18), lean=19, twist=4, py=-6, nod=-10, hx=2)
    if i == 'jaggy': return dict(fn=(-6, 0, -8), ff=(6, 0, 9), hn=(13, 37, -20), hf=(19, 42, 17), lean=9, twist=4, py=-3, nod=-4)
    if w == 'axe': return dict(fn=(-5, 0, -8), ff=(6, 0, 9), hf=(20, 38, 17), hn=(2, 33, -20), sd=(.30, .94, .16), lean=3, twist=3, py=-1.5)
    if w == 'rifle': return dict(fn=(-4, 0, -7), ff=(4, 0, 8), hf=(24, 41, 5), hn=(9, 37, -8), two=1, lean=1, twist=-6, py=-.5, noclear=1)
    if w in ('wizstaff', 'staff', 'trident'): return dict(fn=(-3, 0, -7), ff=(4, 0, 8), hf=(19 if w == 'staff' else 16, 40, 19), hn=(6, 33, -18), lean=1, twist=3)
    if st.get('idlebow'): return dict(fn=(-3, 0, -7), ff=(4, 0, 8), hf=(16, 38, 16), hn=(6, 34, -17), lean=2, twist=4, bow=0, aim=(1, -.25, .1))
    if i.startswith('vampire'): return dict(fn=(-3, 0, -6), ff=(4, 0, 7), hf=(15, 38, 16), hn=(9, 36, -17), lean=1, twist=3)
    return dict(fn=(-3, 0, -7), ff=(4, 0, 8), hn=(5, 33, -17), hf=(13, 37, 17), lean=1, twist=4)
def add(v, *d): return tuple(a + b for a, b in zip(v, d))

def stand(st, i, n):
    a = 2 * math.pi * i / n; b = math.sin(a); q = math.sin(a - .5); p = dict(rest(st)); z = st.get('stance'); m = 1.6 if z else 1.0
    p.update(py=p.get('py', 0) - .6 + .7 * b, hn=add(p['hn'], .4 * b, .9 * b * m, 0), hf=add(p['hf'], 0, 1.0 * q * m, 0), sway=1.2 * math.sin(a - 1), lag=1 + .8 * math.sin(a - 1), hyy=.4 * math.sin(a - .6), ph=.6 * math.sin(a) if not 'wings' in st.get('outfit', []) else a, flap=.35 * math.sin(a))
    if z == 'zomb': p['nod'] = -3 + 3 * math.sin(a - 1); p['hx'] = 1 + b * .5
    return p

def walk(st, i, n):
    t = i / n; a = 2 * math.pi * t; c = math.cos(a); z = st.get('stance'); run = st.get('run', 0); i_ = st['id']; r = rest(st); big = st.get('k', 1) > 1.2
    L, lift, bob = (15, 7, 1.8)
    if z == 'zomb': L, lift, bob = (15, 9, 1.8) if run else (9.5, 3.5, 1.1)
    if z == 'beast' or (i_ == 'jaggy'): L, lift, bob = 17, 11, 2.4
    if big and not run: L, lift, bob = 11.5, 6.5, 1.8
    w = abs(r['fn'][2])
    se = lambda x: (lambda v: v * v * (3 - 2 * v))(max(0., min(1., x)))
    def foot(u, sd):
        """lands on the heel, rolls over the sole at an even pace, pushes off with the toes, swings through with the knee leading"""
        u %= 1; zz = sd * w; L_, up = (L, lift) if not (z == 'zomb' and not run and sd > 0) else (L * .82, lift * .35)      # (the dead drag one leg)
        if u < .54: q = u / .54; pit = 16 * max(0, 1 - q / .18) - 38 * se((q - .60) / .40); return (L_ - 2 * L_ * q, 10.0 * math.sin(math.radians(max(0, -pit))), zz, pit)
        q = (u - .54) / .46; return (-L_ + 2 * L_ * (.35 * q + .65 * se(q)), 6.16 * (1 - se(q * 1.5)) + up * math.sin(math.pi * min(1, q * 1.04)) ** 1.15, zz, -38 * (1 - se(q / .62)) + 16 * se((q - .45) / .5))
    p = dict(r); p.update(fn=foot(t, -1), ff=foot(t + .5, 1), py=r.get('py', 0) - 1.8 - bob * math.cos(2 * a - .45), px=1 + .6 * math.sin(2 * a - .3), lean=r['lean'] + 4 + 5 * run + 1.1 * math.sin(2 * a + .4), hip=-11 * c, hyy=-.7 * math.cos(2 * a - 1.3), hx=r.get('hx', 0) + .5 * math.sin(2 * a - .9), lag=5.5 + 1.6 * math.sin(2 * a) + 3 * run, sway=2.4 * math.sin(a), ph=a, nod=r.get('nod', 0) - 3, flap=.5 * math.sin(2 * a))
    A = 13
    if z == 'zomb':
        p.update(twist=r['twist'] + 10 * math.cos(a - .3), hn=add(r['hn'], 2 - 3.5 * math.cos(a - .7), 3.2 * math.sin(a - .5), 0), hf=add(r['hf'], 2 + 3.5 * math.cos(a - .9), -3.2 * math.sin(a - .8), 0), nod=-3 + 6 * math.sin(a - .8), hx=1 + 1.4 * math.sin(a - .5), py=p['py'] - 1.6 * se(.5 + .5 * math.cos(a - 3.5)), lean=p['lean'] + 4 * math.sin(a - .3))      # he lurches: the weight falls onto the good leg
        if run: p.update(hn=(12 - 14 * c, 36 - 7 * c, -15), hf=(13 + 14 * c, 36 + 7 * c, 14), twist=13 * c, hip=-10 * c, lean=r['lean'] + 27, nod=-20 + 2 * math.sin(2 * a), hx=4, hyy=-3.5 - .6 * math.cos(2 * a - .7), hunch=1, py=r.get('py', 0) - 4.0 - 2.4 * math.cos(2 * a))      # a proper sprint: bent arms pumping close to the ribs, opposite the legs
    elif i_ == 'god': p.update(twist=8 * c, hip=-7 * c, py=r['py'] - 1.6 - 1.4 * math.cos(2 * a), hn=(8 - 12 * c, 31 + 3 * abs(c), -31), hf=(18 + 9 * c, 33 + 2 * c, 28))
    elif i_ in ('stalker', 'abyss_boss'): p.update(twist=9 * c, hn=(4 - 11 * c, 38 + 3 * abs(c), r['hn'][2]), hf=(18 + 6 * c, 38 + 2 * c, r['hf'][2]))
    elif i_ == 'farmer': p.update(twist=11 * c, lean=r['lean'] + 3 + 2 * math.sin(2 * a), hn=(6 - 6 * c, 42 + 3 * math.sin(a), -33), hf=(16 + 6 * c, 46 - 3 * math.sin(a), 31), nod=-5 + 5 * math.sin(a), hx=math.sin(2 * a))
    elif z == 'beast' or i_ == 'jaggy': p.update(twist=14 * c, hn=(6 - 17 * c, 38 + 5 * abs(c), -20), hf=(10 + 16 * c, 40 + 5 * abs(c), 18))
    elif r.get('two'): p.update(twist=r['twist'] + 7 * c, hf=add(r['hf'], 1.5 * c, 1.2 * math.cos(2 * a), 0), hn=add(r['hn'], 0, 0, 0))
    elif st.get('weapon') == 'axe': p.update(twist=8 * c, hn=(2 - 11 * c, 34 + 2 * abs(c), -21), hf=(19 + 3 * c, 38 + 1.5 * math.cos(2 * a), 21), sd=(.34 + .08 * c, .93, .16))
    elif st.get('weapon') in ('wizstaff', 'staff', 'trident'): p.update(twist=8 * c, hn=(3 - A * c, 35 + 2.5 * abs(c), -17), hf=(16 + 3 * c, 41 + 1.5 * math.cos(2 * a), 17)); s0 = st.get('sd'); p['sd'] = (s0[0] + .10 + .08 * c, s0[1], s0[2])
    else:
        d = math.cos(a - .30); p.update(twist=11 * c, hn=(3 - A * d, 35 + 2.5 * abs(d), -16), hf=(13 + 6 * d, 38 + 1.5 * d + .8 * math.sin(2 * a), 16)); s0 = st.get('sd', (.7, .62, .12))      # the arms follow a moment after the shoulders
        p['sd'] = (s0[0] + .08, s0[1] - .10 + .10 * c, s0[2])
        if not st.get('weapon') and not st.get('idlebow'): p['hf'] = (3 + A * d, 35 + 2.5 * abs(d), 16)
    return p

def conv(st, o, anim, i, n):
    """old 2D pose dict -> 3D pose"""
    f, b, wa = o.get('f', 30), o.get('b', 20), o.get('wa'); lean = o.get('lean', 0) * 1.5; air = anim.startswith(('jmelee', 'jrange', 'jump', 'pounce')); fall = anim.startswith('fall'); w = st.get('weapon'); two = o.get('two', st['id'] == 'jane'); tuck = air or fall
    R_ = st.get('ua', 13) + st.get('fa', 12.5) - 1; bow = o.get('bow'); big = st.get('k', 1) > 1.15
    if o.get('noweapon') or bow is not None: w = 'gren' if o.get('gren') else None; two = False
    if st['id'] == 'zombie_thrower': w = 'rock' if o.get('rock', 0) else None
    def arm(th, sd, ext=1.0):
        r = R_ * ext * (.93 if cs(th) > .6 else 1); s_ = sn(th); up = max(0, -cs(th)); z = 14.5 - 5 * max(0, s_) * (1 - up) + 4.5 * up; return [sn(lean) * 20 + s_ * r, 57 - cs(th) * r, sd * z]
    hf, hn = arm(f, 1), arm(b, -1); tw = 20 * (sn(f) - sn(b)) * (.8 if cs(f) < .9 else .5); 
    if f > 180 and not fall and anim[:3] != 'com': tw += 26 * sn(f)
    if two and w: hf[2] = 5 if st['id'] != 'jane' else 6; tw = 22 * sn(f) if anim != 'combo' else 30 * sn(f)
    if two and w and cs(f) > .7: hf[0] += 11; hf[1] += 3
    p = dict(hf=hf, hn=hn, lean=lean, twist=max(-38, min(38, tw)), px=o.get('dx', 0) * 1.9, mouth=o.get('mouth', 0), angry=1 if o.get('brow', 0) > .5 else -1 if o.get('brow', 0) < 0 else 0, hyy=-o.get('hy', 0), hx=o.get('hx', 0) * .8, two=two and bool(w), gl=o.get('gl', 0), flash=o.get('flash'), weapon=w, sway=o.get('sway', 0) * -.7)
    p['lag'] = 2 - o.get('sway', 0) * 1.5 + o.get('capes', 0) * .7; p['hip'] = p['twist'] * .4; p['flap'] = -o.get('sway', 0) * .2; p['ph'] = i * .7
    if wa is None and w: p['sd'] = st.get('sd', (.7, .62, .12))
    elif w or bow is not None: p['sd'] = (sn(wa), -cs(wa), .1 if not two else .22)
    if st['id'] == 'jane' and anim in ('melee', 'melee2', 'melee3', 'jmelee'): p['club'] = 1
    if cs(b) < -.3 and not p['two'] and not fall: u_ = -cs(b); p['hn'] = [p['hn'][0] - 7 * u_, p['hn'][1], p['hn'][2] - 11 * u_]
    if anim.replace('_ww', '') in ('howl', 'summon', 'special', 'combo') and cs(b) < 0 and not p['two'] and st['id'] not in ('jragon', 'jane'):
        t_ = min(1, -cs(b) / .6); p['hn'] = [q + (r - q) * t_ for q, r in zip(p['hn'], (-13, 71, -25))]
    # legs
    a1, a2 = o.get('a1', 9), o.get('a2', -9); k1, k2 = o.get('k1', 0), o.get('k2', 0); wd = 10 if big else 8; py = -o.get('dy', 0) * 1.7
    if tuck:
        def leg(a, k, z): return (16 * sn(a) + 16 * sn(a - k), 37 - 6 - (16 * cs(a) + 16 * cs(a - k)), z, (a - k) * .5)
        p['ff'], p['fn'] = leg(a1 + (10 if air else 0), k1 + (10 if air else 0), wd), leg(a2, k2, -wd); p['py'] = 0; p['lag'] += 3 if air else 0; p['lift'] = 6 if air and i >= n / 2 else 3 if air else 0
    else:
        x1, x2 = 37 * sn(a1), 37 * sn(a2); lx = p['px'] * .75 if p['px'] > 0 else 0; p['ff'] = (x1 + lx * 1.1, max(0, k1 - 8) * .12 if a1 < 8 else 0, wd, 0); p['fn'] = (x2 + lx * .3, 0, -wd, -10 if a2 < -17 else 0)
        for q, z_ in (('ff', 5.2), ('fn', -5.2)): h = abs(p[q][0] - p['px']); py = min(py, math.sqrt(max(60, 30.5 ** 2 - h * h)) + 6 - 36 + p[q][1])
        p['py'] = py - .5 - (.04 * max(k1, k2))
    if o.get('bow') is not None:
        d = o['bow']; th = wa if wa is not None else 90; A = (sn(th), -cs(th)); cx, cy = sn(lean) * 20, 56; p.update(bow=d, arrow=o.get('arrow'), aim=(A[0], A[1], .16), hf=(cx + A[0] * 25, cy + A[1] * 25, 12), twist=-16, hip=-6, two=False)
        q = 14 - 21 * d if o.get('arrow') else 2; p['hn'] = (cx + A[0] * q, cy + A[1] * q - 5, -15 + 1 * d); p['hf'] = (p['hf'][0], p['hf'][1] - 5, 12); p['noclear'] = 1      # the string hand stays level with the arrow, just under the jaw
    if 'rot' in o:
        r_ = o['rot']
        if r_ > 0: p.update(rot=r_, gx=6 * sn(r_), gy=[10, 13, 6][min(i, 2)] if n == 3 else 8, py=0, lean=0, angry=-1)      # knocked onto the back
        else: p.update(rot=r_ * .8, gx=-20, gy=8, ff=(-14, 14, wd, -40), fn=(-22, 10, -wd, -50), hf=(27, 62, 13), hn=(24, 58, -14), lag=10, lift=12, nod=-24)
    if anim in ('special', 'combo', 'howl', 'combo_ww', 'special_ww', 'summon') and cs(f) < -.75 and st['id'] not in ('john', 'jragon') : p['nod'] = -20 if 'jaggy' in st['id'] or st['id'].startswith('were') else -8
    if p['nod'] if 'nod' in p else 0: pass
    for k in ('bfire', 'mfire', 'strand'):
        if o.get(k): p[k] = o[k]
    if o.get('strand') is not None and st['id'] == 'mummy_grabber' and o.get('strand'): p['strand'] = o['strand']
    if o.get('aura'): col, r = o['aura']; p['aura'] = (tuple(col[:3]), r)
    if o.get('orb'): p['orb'] = (o['orb'][2] * 1.5, tuple(o['orb'][3][:3]))
    return p

def firebreath(i):
    """Jragon's flamethrower: rears up to inhale, drops onto all fours and breathes fire like a dragon (frames 2-5 loop)"""
    if i == 0: return dict(fn=(-8, 0, -11), ff=(8, 0, 11), hf=(6, 62, 27), hn=(-2, 58, -30), lean=-14, py=-3, nod=-16, mouth=.3, angry=1, weapon=None, backaxe=1, lag=0, ph=0)
    if i == 1: return dict(fn=(-13, 0, -12, -20), ff=(-4, 0, 12), hf=(38, 30, 25), hn=(27, 24, -21), lean=46, py=-11, px=-2, hx=9, hyy=-7, nod=-12, mouth=.5, angry=1, weapon=None, backaxe=1, noclear=1, lag=4, ph=1)
    a = (i - 2) * math.pi / 2; s = math.sin(a); c = math.cos(a)
    return dict(fn=(-21, 0, -13, -26), ff=(-13, 0, 13, -10), hf=(43 + .6 * s, 5, 25), hn=(27 + .6 * s, 5, -22), lean=74 + 1.2 * s, py=-15 + .7 * c, px=-5 + 1.0 * s, hx=17 + 1.2 * c, hyy=-5 + .8 * s, nod=-3 + 2 * s, mouth=1, angry=1, weapon=None, backaxe=1, noclear=1, mfire=1 + .15 * s, lag=6 + 2 * s, sway=1.5 * c, ph=i)

def flying(st, anim, i, n):
    a = 2 * math.pi * i / n; s = math.sin(a); c = math.cos(a)
    if anim == 'fly': return dict(fn=(-12, 5 + 1.5 * c, -7, -50), ff=(-3, 9 + 1.5 * c, 8, -30), hf=(20, 42 + 2 * s, 17), hn=(14, 38 + 2 * s, -20), lean=20, twist=4, py=1.5 * -s, nod=-8, hx=2, flap=1.5 * s + .3, sway=2 * c, lag=2, ph=a, mouth=.3)
    if anim == 'wind': return dict(fn=(-9, 13, -8, -40), ff=(6, 16, 9, -10), hf=(-6, 74, 26), hn=(-14, 68, -28), lean=-10, twist=-8, nod=-14, flap=seq([1.7, 1.3], i), mouth=1, angry=1, sway=3 * (1 - 2 * i), lag=-1, ph=i)
    return dict(rot=seq([-34, -20, 8], i), gx=seq([-6, -4, 0], i), gy=seq([14, 9, 3], i), fn=(-20, 8, -7, -70), ff=(-15, 11, 8, -70), hf=(34, 55, 9), hn=(31, 50, -13), lean=26, nod=-20, flap=seq([.9, .2, -.6], i), mouth=1, angry=1, lag=7, sway=2, ph=i, trail=1 if i == 1 else 0)

MEL_J = [
    dict(fn=(-4, 0, -8), ff=(5, 0, 8), px=-1, py=-2, lean=-2, twist=-10, hn=(9, 42, -15), hf=(12, 60, 18), sd=(.42, .9, .05), lag=0, angry=1),
    dict(fn=(-7, 0, -8), ff=(5, 0, 8), px=-3, py=-3, lean=-6, twist=-24, hip=-8, hn=(14, 48, -12), hf=(-1, 74, 20), sd=(-.45, .88, .1), lag=-2, angry=1, hyy=-.6),
    dict(fn=(-8, 0, -8), ff=(6, 3, 8, 8), px=-5, py=-4, lean=-9, twist=-34, hip=-12, hn=(17, 50, -9), hf=(-7, 78, 19), sd=(-.95, .28, .12), lag=-3, angry=1, hyy=-1, mouth=.25),
    dict(fn=(-11, 0, -8, -10), ff=(17, 0, 8), px=6, py=-6, lean=13, twist=26, hip=12, hn=(-7, 42, -17), hf=(32, 50, 7), sd=(.985, .10, -.02), lag=9, sway=-3, angry=1, mouth=1, hx=1),
    dict(fn=(-12, 0, -8, -16), ff=(19, 0, 8), px=8, py=-8, lean=17, twist=36, hip=16, hn=(-9, 40, -18), hf=(30, 36, 4), sd=(.80, -.58, -.05), lag=11, sway=-4, angry=1, mouth=.8, hx=1),
    dict(fn=(-11, 0, -8, -12), ff=(18, 0, 8), px=7, py=-8, lean=16, twist=34, hip=14, hn=(-6, 37, -18), hf=(25, 31, 3), sd=(.72, -.66, -.1), lag=6, sway=-2, angry=1, mouth=.3),
    dict(fn=(-6, 0, -8), ff=(9, 0, 8), px=3, py=-4, lean=7, twist=15, hip=5, hn=(1, 34, -18), hf=(18, 35, 12), sd=(.93, .18, 0), lag=2, angry=1)]

def jane(st, anim, i, n):
    """Jane's rifle: stock in the near shoulder, cheek down on it, far hand under the fore-end. The near arm comes up in front of her chin to the trigger"""
    aim = dict(two=1, noclear=1, weapon='rifle', sd=(1, .02, .16), twist=-14, hip=-8, g2=-13, hn=(19, 49, -9), hy=20, hx=3, hyy=-4)
    if anim in ('range', 'jrange', 'special'):
        kick = seq([0, 0, 1, .7, .3, 0], i) if anim != 'special' else seq([0, 0, .9, .3, .9, .3], i); up = seq([.55, .15, 0, 0, 0, .3], i) if anim != 'special' else seq([.4, 0, 0, 0, 0, 0], i)
        p = dict(aim, hf=(35.5 - 3.5 * kick, 53.3 - 10 * up + 1.2 * kick, -3), sd=(1, .02 - .35 * up + .07 * kick, .16 + .2 * up), fn=(-9, 0, -9, -4), ff=(9, 0, 8), px=1 - 1.6 * kick, py=-3, lean=5 - 5 * kick, nod=-1, lag=1 + 3 * kick, sway=1.5 * kick, angry=1, ph=i, flash=1 if i == 2 or anim == 'special' and i == 4 else None)
        if anim == 'jrange': p.update(fn=(-13, 9, -8, -40), ff=(12, 14, 8, 10), py=0, lift=6, lag=6 + 3 * kick)
        return p
    if anim == 'walkfire':
        p = walk(st, i, n); kick = 1 if i % 2 == 0 else .25; q = p['py']; p.update({k: v for k, v in aim.items() if k != 'hip'}); p.update(hf=(35.5 - 3 * kick, 52.6 + kick, -3), lean=5 - 3 * kick, nod=-1, angry=1, flash=1 if i % 2 == 0 else None, sd=(1, .02 + .05 * kick, .16)); return p
    if anim == 'jump': p = dict(rest(st)); p.update(fn=seq([(-9, 5, -7, -40), (-10, 9, -7, -40), (-6, 4, -7, -20)], i), ff=seq([(8, 10, 8, 0), (8, 15, 8, 8), (8, 7, 8, 5)], i), py=0, hf=(24, 45 + 2 * i, 5), lag=4 - 2 * i, lift=seq([0, 3, 7], i), lean=seq([6, 3, 0], i), ph=i); return p
# ------------------------------------------------------------------ falling. rot tips the whole body over backwards: then x points up from the ground, y towards his head, z is still the depth
# every enemy: struck in the chest, off his feet, down on his back, one small bounce, then everything goes limp: arms and legs drop to the ground, the head rolls to the side, the light goes out of his eyes
DEATH = [
    dict(rot=10, gx=1, gy=2, fn=(-3, 0, -8, 8), ff=(8, 5, 9, 14), hf=(30, 50, 17), hn=(26, 44, -20), lean=-12, twist=6, nod=16, mouth=1, lag=-3, sway=3),
    dict(rot=34, gx=5, gy=11, fn=(9, 4, -8, 20), ff=(17, 10, 9, 24), hf=(31, 57, 20), hn=(29, 44, -23), lean=-6, twist=4, nod=15, mouth=1, lag=-5, sway=4, lift=5),
    dict(rot=62, gx=13, gy=16, fn=(15, 9, -9, 24), ff=(21, 15, 10, 28), hf=(25, 72, 22), hn=(28, 52, -25), lean=-2, twist=2, nod=10, mouth=1, lag=-4, sway=2, lift=6),
    dict(rot=89, gx=24, gy=12, fn=(17, 11, -10, 26), ff=(22, 16, 10, 30), hf=(17, 78, 25), hn=(20, 60, -29), lean=-2, twist=0, nod=-9, mouth=1, lag=-1, lift=3, lie=.5, hit=1),
    dict(rot=84, gx=25, gy=15, fn=(9, 6, -11, 16), ff=(15, 10, 11, 20), hf=(9, 72, 29), hn=(10, 55, -31), lean=2, twist=0, nod=8, mouth=.8, lift=1, lie=.7, hit=2),
    dict(rot=89, gx=26, gy=12, fn=(1, 2, -12, 4), ff=(5, 5, 13, 10), hf=(2, 66, 32), hn=(1, 50, -34), lean=0, twist=0, nod=-3, mouth=.6, lie=1, hit=1),
    dict(rot=90, gx=26, gy=12, fn=(-4, 1, -13, -6), ff=(-2, 4, 15, 2), hf=(-6, 62, 34), hn=(-7, 46, -35), lean=0, twist=-2, nod=3, hy=40, mouth=.5, lie=1, hit=1),
    dict(rot=90, gx=26, gy=12, fn=(-5, 1, -13, -10), ff=(-4, 3, 15, -2), hf=(-8, 60, 34), hn=(-8, 44, -35), lean=0, twist=-3, nod=1, hy=52, mouth=.35, lie=1, hit=1, shut=1)]
# the fighters. Knocked down: into the air, flat on the back, up on one elbow, up on one knee. Beaten for good (dead): the weapon slips out of his hand and he does not get up
KNOCK = [
    dict(rot=16, gx=2, gy=8, fn=(2, 3, -8, 14), ff=(12, 9, 9, 22), hf=(27, 52, 19), hn=(25, 45, -21), lean=-10, twist=6, nod=14, mouth=.9, lag=-3, sway=3, sd=(.75, .62, .2)),
    dict(rot=58, gx=6, gy=15, fn=(14, 9, -9, 24), ff=(20, 14, 10, 28), hf=(23, 64, 23), hn=(24, 50, -25), lean=-2, twist=2, nod=9, mouth=.9, lag=-3, sway=2, lift=5, sd=(.55, .72, .42)),
    dict(rot=89, gx=6, gy=13, fn=(3, 4, -11, 8), ff=(8, 9, 11, 16), hf=(1, 64, 31), hn=(2, 47, -32), lean=0, twist=0, nod=-4, mouth=.6, lie=1, hit=1, sd=(.02, .97, .22)),
    dict(fn=(24, 4, -9, 12), ff=(17, 0, 10, 0), px=-8, py=-24, lean=-24, twist=-10, hn=(-22, 8, -20), hf=(14, 34, 21), nod=16, mouth=.3, lag=-2, floor=1, noclear=1, nochest=1, sd=(.62, .78, .1)),
    dict(fn=(-12, 1, -9, -52), ff=(14, 0, 9), px=0, py=-14, lean=22, twist=8, hn=(17, 23, -12), hf=(24, 30, 15), nod=4, mouth=.15, lag=2, floor=1, sd=(.80, .58, .1))]
DEAD = [
    dict(rot=89, gx=6, gy=13, fn=(14, 11, -10, 24), ff=(20, 15, 10, 28), hf=(15, 72, 26), hn=(17, 56, -28), lean=-2, twist=0, nod=-8, mouth=.9, lie=.5, hit=1, sd=(.10, .86, .50)),
    dict(rot=85, gx=6, gy=15, fn=(8, 6, -11, 14), ff=(13, 9, 11, 18), hf=(7, 68, 30), hn=(9, 52, -31), lean=1, twist=0, nod=7, mouth=.7, lie=.7, hit=2, sd=(.05, .84, .54)),
    dict(rot=90, gx=6, gy=13, fn=(-2, 1, -12, -2), ff=(1, 5, 14, 6), hf=(-4, 62, 33), hn=(-5, 46, -34), lean=0, twist=-1, nod=-2, hy=38, mouth=.5, lie=1, hit=1, drop=(-4, 40, -36, .10, .97, .20)),
    dict(rot=90, gx=6, gy=13, fn=(-5, 0, -13, -10), ff=(-3, 3, 15, -4), hf=(-7, 60, 34), hn=(-8, 43, -35), lean=0, twist=-2, nod=2, hy=54, mouth=.2, lie=1, hit=1, shut=1, drop=(-7, 36, -40, .0, .98, .16))]
# struck and unable to do anything for a moment (Versus): his head snaps back, then he sways on bent knees until he has himself in hand again. What is written here is added to how he stands
HURT = [
    dict(lean=-17, twist=-12, px=-5, py=-4, nod=-15, hx=-3, hf=(-3, 13, 5), hn=(-8, 11, -6), mouth=1, lag=-5, sway=5, lift=4),
    dict(lean=-7, twist=-7, px=-5, py=-7, nod=10, hx=-1, hf=(-4, 5, 5), hn=(-6, 4, -5), mouth=.6, lag=2, sway=-4),
    dict(lean=9, twist=4, px=-4, py=-9, nod=20, hx=2, hf=(-3, -3, 3), hn=(-2, -3, -4), mouth=.4, lag=4, sway=-2),
    dict(lean=1, twist=-3, px=-5, py=-8, nod=15, hx=0, hf=(-4, 1, 4), hn=(-4, 0, -5), mouth=.5, lag=1, sway=3)]
# The Frighters take it harder: thrown back with both arms flung out, then doubled over where it hurts
REEL = [
    dict(fn=(-15, 0, -10, -12), ff=(9, 4, 10, 16), px=-8, py=-5, lean=-31, twist=-14, nod=-26, hf=(27, 63, 25), hn=(-15, 57, -31), mouth=1.2, lag=-6, lift=6, sway=4),
    dict(fn=(-15, 0, -10, -8), ff=(10, 0, 10), px=-8, py=-7, lean=-21, twist=-10, nod=-14, hf=(29, 54, 25), hn=(-13, 46, -31), mouth=1.0, lag=-2, lift=3, sway=-3),
    dict(fn=(-13, 0, -10, -6), ff=(10, 0, 10), px=-6, py=-10, lean=19, twist=4, nod=20, hf=(21, 34, 9), hn=(17, 36, -12), mouth=.7, lag=5, sway=-2),
    dict(fn=(-11, 0, -10), ff=(9, 0, 10), px=-3, py=-7, lean=12, twist=2, nod=12, hf=(22, 36, 13), hn=(16, 36, -16), mouth=.4, lag=3, sway=2)]
def reel(st, i, base=None):
    k = int(min(len(REEL) - 1, i)); p = dict(base or rest(st)); q = dict(REEL[k]); sd = p.get('sd') or st.get('sd')
    if base is not None and st['id'].startswith('angel'):      # in the air: only the body and the arms
        h = (1, .8, .5, .2)[k]; p.update(lean=p.get('lean', 0) - 36 * h, nod=p.get('nod', 0) - 20 * h, twist=p.get('twist', 0) - 12 * h, px=p.get('px', 0) - 6 * h, mouth=1.1 * h, **{n: tuple(a + (b - a) * h for a, b in zip(p[n], c)) for n, c in (('hf', (27, 60, 24)), ('hn', (-13, 54, -30)))}); return p
    if sd and p.get('weapon', st.get('weapon')) and k < 2: p['sd'] = (sd[0] - .20, sd[1] + .10, sd[2])
    p.update(q); p.update(two=False, angry=1, ph=i * 1.3); return p
def hurt(st, i, base=None):
    if st['id'].split('_')[0] not in HERO: return reel(st, i, base)
    T = HURT; k = int(min(len(T) - 1, i)); p = dict(base or rest(st)); q = dict(T[k]); two = p.get('two')
    for h in ('hf', 'hn'): d = q.pop(h); p[h] = tuple(a + b * (.45 if two else 1) for a, b in zip(p[h], d))
    for n in ('lean', 'twist', 'py', 'nod', 'hx'): p[n] = p.get(n, 0) + q.pop(n)
    if p.get('sd') and p.get('weapon', st.get('weapon')): p['sd'] = (p['sd'][0] - .16, p['sd'][1], p['sd'][2])
    wd = abs(p['fn'][2]); p.update(fn=(-12, 0, -wd - 1, -12), ff=(9, 0, wd + 1), angry=-1, ph=i * 1.3); p.update(q); return p
# Jaggy's Special attack, as a man and as a wolf: down on all fours, head low, then the throat goes up to the moon. The howl breaks loose on the sixth picture
HOWL = [
    dict(fn=(-13, 0, -11, -14), ff=(3, 0, 11), px=-1, py=-15, lean=44, hf=(30, 22, 18), hn=(21, 20, -21), hx=5, hyy=-1, nod=-4, mouth=.2),
    dict(fn=(-22, 0, -12, -28), ff=(-12, 0, 12, -10), px=-4, py=-15, lean=70, hf=(37, 4, 18), hn=(25, 4, -19), hx=12, hyy=-4, nod=4, mouth=.2, lag=4),
    dict(fn=(-22, 0, -12, -28), ff=(-12, 0, 12, -10), px=-5, py=-16, lean=66, hf=(37, 4, 18), hn=(25, 4, -19), hx=11, hyy=-3, nod=-24, mouth=.5, lag=2),
    dict(fn=(-22, 0, -12, -28), ff=(-12, 0, 12, -10), px=-6, py=-16, lean=61, hf=(37, 4, 18), hn=(25, 4, -19), hx=10, hyy=-1, nod=-50, mouth=.9, lag=4, lift=3),
    dict(fn=(-22, 0, -12, -28), ff=(-12, 0, 12, -10), px=-7, py=-17, lean=57, hf=(37, 4, 18), hn=(25, 4, -19), hx=10, hyy=0, nod=-62, mouth=1.2, lag=6, lift=5, sway=2),
    dict(fn=(-22, 0, -12, -28), ff=(-12, 0, 12, -10), px=-7, py=-17, lean=56, hf=(37, 4, 18), hn=(25, 4, -19), hx=10, hyy=1, nod=-66, mouth=1.3, lag=9, lift=8, sway=-3),
    dict(fn=(-22, 0, -12, -28), ff=(-12, 0, 12, -10), px=-7, py=-16, lean=57, hf=(37, 4, 18), hn=(25, 4, -19), hx=10, hyy=0, nod=-60, mouth=1.1, lag=7, lift=6, sway=3),
    dict(fn=(-14, 0, -11, -14), ff=(4, 0, 11), px=-1, py=-13, lean=38, hf=(28, 26, 18), hn=(18, 24, -21), hx=4, nod=-12, mouth=.4, lag=2)]
HERO = ('jasper', 'jackson', 'jacques', 'jupiter', 'john', 'jane', 'jones', 'jaggy', 'jerome', 'juno', 'jragon', 'jracula', 'jracula_mad', 'jracula_wild')
def knocked(st, anim, i):
    T = DEAD if anim.startswith('dead') else KNOCK; k = int(min(len(T) - 1, i)); p = dict(rest(st)); [p.pop(q, None) for q in ('two', 'px', 'py', 'hip', 'noclear', 'nochest')]; p.update(T[k]); p.update(ph=i, angry=-1, two=False); b = st.get('bulk', 1)
    if 'rot' in p: p.update(noclear=1); p['gy'] = p['gy'] + (b - 1) * 14 * p['rot'] / 90
    if anim.endswith('_nk'): p['weapon'] = None; p.pop('drop', None)
    elif 'drop' in p:
        p['dropped'] = st.get('weapon'); p['weapon'] = None
        if st['id'] in ('jragon', 'jones'): d = p['drop']; p['drop'] = (d[0], d[1] - (30 if st['id'] == 'jragon' else 12), d[2] - 3, *d[3:])
    if st['id'] == 'jane' and 'rot' not in p: p['club'] = 1
    return p
def death(st, i):
    k = int(min(len(DEATH) - 1, i)); q = dict(DEATH[k]); a = DEATH[k + 1] if k + 1 < len(DEATH) else None; t = i - k
    if a and t: q = {n: (tuple(x + (y - x) * t for x, y in zip(v, a.get(n, v))) if isinstance(v, tuple) else v + (a.get(n, 0) - v) * t) for n, v in q.items()}
    b = st.get('bulk', 1); q['gy'] = q['gy'] + (b - 1) * 14 * q['rot'] / 90; q.update(ph=i, angry=-1, two=False, noclear=1, flap=[.2, .8, 1.1, .6, .4, .1, -.1, -.1][k], sd=[(.75, .62, .2), (.6, .75, .3), (.4, .8, .42), (.12, .84, .52), (.05, .84, .54), (0, .82, .57), (-.02, .82, .57), (-.02, .82, .57)][k])
    if k > 2: q.update(gf=[.5, .4, .3, .22, .22][k - 3], gn=[.5, .4, .3, .22, .22][k - 3])      # the hands open
    if st.get('idlebow'): q.update(bow=0, aim=(1, -.2, .1))
    elif k > 5 and st.get('weapon') in ('rustsword', 'cutlass', 'flintlock', 'staff', 'trident', 'spear'): L_ = dict(rustsword=34, cutlass=34, flintlock=38, staff=20, trident=18).get(st['weapon'], 20); q.update(weapon=None, dropped=st['weapon'], drop=(-7, L_, -40, 0, .98, .16))
    if st.get('weapon') in ('coffin', 'ankh'): q['weapon'] = None      # it flies out of his hands (the game draws it falling)
    if st['id'].startswith(('were', 'imp')): q['gy'] += 7 * q['rot'] / 90      # room for the tail underneath
    return q
SMASH = [      # the Corrupted God: one arm hauled up over his head, then the whole weight of him behind the fist. This is the near arm; the far one mirrors it
    dict(fn=(-10, 0, -14), ff=(9, 0, 14), py=-3, lean=6, twist=14, hf=(24, 38, 27), hn=(2, 48, -34), nod=0, mouth=.2, angry=1),
    dict(fn=(-10, 0, -14), ff=(10, 0, 14), px=-3, py=-1, lean=-10, twist=24, hip=10, hf=(30, 46, 24), hn=(-4, 92, -31), nod=-8, mouth=.7, angry=1, lag=-3, sway=3),
    dict(fn=(-10, 0, -14), ff=(12, 4, 14, 10), px=-5, py=-1, lean=-15, twist=28, hip=12, hf=(32, 50, 24), hn=(-9, 96, -30), nod=-12, mouth=1, angry=1, lag=-4, sway=4),
    dict(fn=(-16, 0, -14, -20), ff=(17, 0, 14), px=9, py=-13, lean=52, twist=-18, hip=-8, hf=(8, 40, 28), hn=(45, 6, -16), nod=-18, mouth=1, angry=1, lag=9, sway=-4, hx=4, lift=9),
    dict(fn=(-16, 0, -14, -20), ff=(17, 0, 14), px=9, py=-14, lean=54, twist=-18, hip=-8, hf=(8, 38, 28), hn=(45, 3, -16), nod=-16, mouth=.8, angry=1, lag=5, sway=-2, hx=4, lift=4),
    dict(fn=(-12, 0, -14), ff=(13, 0, 14), px=4, py=-7, lean=26, twist=-6, hf=(18, 36, 28), hn=(26, 26, -28), nod=-4, mouth=.3, angry=1, lag=2)]
def mirror(p): q = dict(p); q['hn'], q['hf'] = tuple(p['hf'][:2]) + (-p['hf'][2],), tuple(p['hn'][:2]) + (-p['hn'][2],); q['twist'] = -p.get('twist', 0); q['hip'] = -p.get('hip', 0); return q
CALL = [      # he raises a burning fist to the sky and tears the lightning down with it
    dict(fn=(-10, 0, -14), ff=(9, 0, 14), py=-3, lean=4, twist=-6, hf=(22, 58, 28), hn=(6, 32, -31), nod=-4, angry=1, spark=.5),
    dict(fn=(-10, 0, -14), ff=(9, 0, 14), py=0, lean=-6, twist=-8, hf=(20, 97, 24), hn=(-2, 34, -33), nod=-14, mouth=.5, angry=1, gf=.3, sf=.8, spark=.9, lag=5, lift=5),
    dict(fn=(-10, 0, -14), ff=(9, 0, 14), py=.6, lean=-8, twist=-9, hf=(20, 99, 24), hn=(-4, 35, -33), nod=-17, mouth=.8, angry=1, gf=.3, sf=.8, spark=1.15, lag=7, lift=8, sway=2),
    dict(fn=(-10, 0, -14), ff=(9, 0, 14), py=.3, lean=-8, twist=-9, hf=(20, 98, 24), hn=(-4, 34, -33), nod=-16, mouth=.7, angry=1, gf=.3, sf=.8, spark=1.0, lag=7, lift=8, sway=-2),
    dict(fn=(-14, 0, -14, -14), ff=(15, 0, 14), px=6, py=-7, lean=26, twist=22, hip=10, hf=(46, 40, 14), hn=(-10, 36, -33), nod=-10, mouth=1, angry=1, lag=8, sway=-4, spark=.6),
    dict(fn=(-12, 0, -14), ff=(13, 0, 14), px=4, py=-6, lean=20, twist=14, hf=(38, 26, 20), hn=(-4, 34, -32), nod=-4, mouth=.4, angry=1, lag=3)]
JAVELIN = [      # the thunderbolt: drawn out of the air, hauled back until he is leaning on his heel, then thrown flat
    dict(fn=(-10, 0, -14), ff=(9, 0, 14), py=-2, lean=4, twist=10, hf=(28, 46, 24), hn=(6, 52, -36), nod=-4, mouth=.2, angry=1, gn=1, nbolt=(.9, .4, 0)),
    dict(fn=(-12, 0, -14), ff=(12, 0, 14), px=-5, py=-3, lean=-12, twist=30, hip=14, hf=(38, 64, 18), hn=(-20, 68, -36), nod=-8, mouth=.5, angry=1, lag=-3, sway=3, gn=1, nbolt=(1, .22, 0)),
    dict(fn=(-13, 0, -14), ff=(17, 9, 14, 14), px=-9, py=-4, lean=-21, twist=38, hip=18, hf=(40, 70, 16), hn=(-27, 70, -36), nod=-12, mouth=.9, angry=1, lag=-4, sway=4, gn=1, nbolt=(1, .16, 0)),
    dict(fn=(-13, 0, -14), ff=(18, 11, 14, 16), px=-10, py=-4.5, lean=-23, twist=40, hip=19, hf=(41, 72, 16), hn=(-29, 69, -36), nod=-13, mouth=1, angry=1, lag=-5, sway=5, gn=1, nbolt=(1, .12, 0)),
    dict(fn=(-15, 0, -14, -10), ff=(21, 0, 14), px=2, py=-5, lean=2, twist=8, hip=4, hf=(24, 56, 26), hn=(8, 96, -33), nod=-4, mouth=1, angry=1, lag=2, sway=2, gn=1, sn=0, nbolt=(1, .04, 0)),      # the arm comes over, the bolt is still in his fist
    dict(fn=(-19, 0, -14, -26), ff=(22, 0, 14), px=9, py=-8, lean=16, twist=-40, hip=-18, hf=(-2, 42, 30), hn=(54, 50, 14), nod=-2, mouth=1, angry=1, lag=10, sway=-5, hx=4, gn=.1, sn=1, noclear=1, nochest=1),      # and leaves it here: arm straight out, hand open
    dict(fn=(-18, 3, -14, -32), ff=(22, 0, 14), px=13, py=-12, lean=38, twist=-38, hip=-17, hf=(-8, 42, 31), hn=(44, 26, -10), nod=4, mouth=.7, angry=1, lag=11, sway=-5, hx=4),
    dict(fn=(-11, 0, -14), ff=(13, 0, 14), px=4, py=-6, lean=18, twist=-8, hf=(18, 36, 28), hn=(24, 34, -28), nod=0, mouth=.3, lag=2)]
LAND = [      # he has come down like a meteor: on one knee, one fist in the ground, the other hand on his thigh. Then he looks up, and stands
    dict(fn=(-20, 0, -14, -46), ff=(16, 0, 15), px=0, py=-18, lean=38, twist=-20, hip=-4, hn=(30, 3, -27), hf=(25, 15, 24), nod=22, angry=1, lag=9, lift=8, sway=4, gf=.3, noclear=1, nochest=1),
    dict(fn=(-20, 0, -14, -46), ff=(16, 0, 15), px=0, py=-19, lean=40, twist=-20, hip=-4, hn=(30, 2, -27), hf=(25, 14, 24), nod=24, angry=1, lag=4, lift=2, sway=1, gf=.3, noclear=1, nochest=1),
    dict(fn=(-20, 0, -14, -46), ff=(16, 0, 15), px=0, py=-18, lean=35, twist=-19, hip=-4, hn=(30, 3, -27), hf=(25, 16, 24), nod=-6, mouth=.1, angry=1, lag=3, sway=-1, gf=.3, noclear=1, nochest=1),
    dict(fn=(-14, 0, -14, -20), ff=(14, 0, 14), px=1, py=-10, lean=24, twist=-8, hn=(18, 22, -29), hf=(24, 24, 26), nod=-6, mouth=.1, angry=1, lag=3, sway=-2, noclear=1, nochest=1)]
FURY = [      # arms flung wide, head back, screaming at the sky
    dict(fn=(-10, 0, -14), ff=(9, 0, 14), py=-9, lean=26, twist=0, hf=(28, 40, 12), hn=(26, 38, -14), nod=10, mouth=.1, angry=1),
    dict(fn=(-12, 0, -15), ff=(11, 0, 15), py=-2, lean=-4, twist=0, hf=(18, 66, 40), hn=(2, 64, -42), nod=-10, mouth=.8, angry=1, lag=4, lift=6)] + [
    dict(fn=(-13, 0, -16), ff=(12, 0, 16), py=.5 + .5 * math.sin(k * math.pi / 2), lean=-13 + math.cos(k * math.pi / 2), twist=1.5 * math.sin(k * math.pi / 2), hf=(15 + math.cos(k * 1.57), 77, 42), hn=(-4 + math.sin(k * 1.57), 75, -44), nod=-20 + 1.5 * math.cos(k * 1.57), mouth=1, angry=1, lag=8 + 3 * math.sin(k * 1.57), lift=12, sway=4 * math.cos(k * 1.57)) for k in range(4)]
HURL = [      # the rock thrower: scoops it up, hauls it back past his shoulder on one leg, whips it forward with his whole body, stumbles through
    dict(fn=(-7, 0, -8), ff=(8, 0, 9), py=-8, lean=24, twist=2, hf=(25, 28, 9), hn=(24, 27, -9), nod=6, mouth=.2, hx=2, nrock=1),
    dict(fn=(-8, 0, -8), ff=(8, 0, 9), px=-2, py=-4, lean=2, twist=16, hip=8, hf=(27, 52, 12), hn=(4, 46, -24), nod=-2, mouth=.5, angry=1, nrock=1),
    dict(fn=(-9, 0, -8, -6), ff=(13, 12, 9, 16), px=-7, py=-3, lean=-14, twist=34, hip=16, hf=(32, 66, 12), hn=(-19, 60, -27), nod=-10, mouth=.9, angry=1, lag=-3, sway=3, nrock=1),
    dict(fn=(-9, 0, -8, -6), ff=(15, 14, 9, 18), px=-8, py=-3.5, lean=-17, twist=38, hip=18, hf=(33, 69, 12), hn=(-22, 63, -27), nod=-12, mouth=1, angry=1, lag=-4, sway=4, nrock=1),
    dict(fn=(-17, 0, -8, -24), ff=(19, 0, 9), px=8, py=-7, lean=22, twist=-30, hip=-14, hf=(-6, 42, 20), hn=(52, 66, -20), nod=2, mouth=1, angry=1, lag=8, sway=-4, hx=3),
    dict(fn=(-14, 4, -8, -34), ff=(19, 0, 9), px=11, py=-10, lean=36, twist=-40, hip=-18, hf=(-10, 44, 21), hn=(36, 24, 0), nod=8, mouth=.7, lag=10, sway=-5, hx=3),
    dict(fn=(-5, 0, -8), ff=(10, 0, 9), px=3, py=-5, lean=16, twist=-8, hf=(16, 42, 16), hn=(20, 38, -14), nod=2, mouth=.4, lag=2)]
HOIST = [      # Jane's special: she thrusts the rifle at the sky, holds it there while it catches the light, then drops it to her shoulder
    dict(fn=(-5, 0, -8), ff=(7, 0, 9), py=-7, lean=9, twist=-6, hf=(22, 32, 12), hn=(5, 32, -18), sd=(.75, .55, .3), nod=4, angry=1, lag=1),
    dict(fn=(-5, 0, -8), ff=(7, 0, 9), py=-2, lean=1, twist=-2, hf=(24, 64, 20), hn=(-3, 36, -21), sd=(.35, .92, .1), nod=-6, angry=1, mouth=.4, lag=5, lift=3),
    dict(fn=(-6, 0, -8), ff=(8, 0, 9), py=0, lean=-4, twist=4, hf=(29, 80, 16), hn=(-8, 36, -23), sd=(.10, 1, .04), nod=-13, angry=1, mouth=1, lag=7, lift=6, sway=2),
    dict(fn=(-6, 0, -8), ff=(8, 0, 9), py=.6, lean=-5, twist=5, hf=(29, 82, 16), hn=(-9, 37, -23), sd=(.0, 1, .04), nod=-15, angry=1, mouth=1, lag=8, lift=7, sway=-2),
    dict(fn=(-6, 0, -8), ff=(8, 0, 9), py=.2, lean=-4, twist=4, hf=(29, 81, 16), hn=(-8, 36, -23), sd=(.02, 1, .04), nod=-14, angry=1, mouth=.9, lag=7, lift=6, sway=1),
    dict(fn=(-6, 0, -8), ff=(8, 0, 9), py=.4, lean=-4, twist=4, hf=(29, 81, 16), hn=(-8, 37, -23), sd=(.0, 1, .04), nod=-14, angry=1, mouth=.9, lag=7, lift=6, sway=-1),
    dict(fn=(-8, 0, -9), ff=(9, 0, 8), py=-4, lean=3, twist=-14, hf=(24, 66, 10), hn=(8, 44, -16), sd=(.66, .75, .1), nod=-4, angry=1, mouth=.3, lag=3)]
BLESS = [      # John's special: he gathers himself, drives the sword at the sky, holds it there while it blazes, then cuts it down to guard
    dict(fn=(-7, 0, -8), ff=(9, 0, 9), py=-8, lean=12, twist=-12, hf=(18, 34, 12), hn=(4, 34, -18), sd=(.80, -.55, .2), nod=6, angry=1, lag=1),
    dict(fn=(-7, 0, -8), ff=(9, 0, 9), py=-4, lean=5, twist=-6, hf=(29, 52, 18), hn=(-4, 34, -21), sd=(.86, .50, .15), nod=0, angry=1, mouth=.3, lag=4, lift=3),
    dict(fn=(-7, 0, -8), ff=(9, 0, 9), py=0, lean=-4, twist=3, hf=(29, 80, 16), hn=(-12, 38, -24), sd=(.16, 1, .04), nod=-11, angry=1, mouth=1, lag=8, lift=7, sway=3),
    dict(fn=(-7, 0, -8), ff=(9, 0, 9), py=.8, lean=-6, twist=5, hf=(29, 83, 16), hn=(-15, 40, -25), sd=(.0, 1, .04), nod=-14, angry=1, mouth=1, lag=10, lift=9, sway=-3),
    dict(fn=(-7, 0, -8), ff=(9, 0, 9), py=.3, lean=-5, twist=4, hf=(29, 82, 16), hn=(-14, 39, -25), sd=(.02, 1, .04), nod=-13, angry=1, mouth=.9, lag=9, lift=8, sway=3),
    dict(fn=(-7, 0, -8), ff=(9, 0, 9), py=.6, lean=-5, twist=4, hf=(29, 82, 16), hn=(-15, 40, -25), sd=(.0, 1, .04), nod=-13, angry=1, mouth=.9, lag=10, lift=9, sway=-2),
    dict(fn=(-9, 0, -9), ff=(12, 0, 8), py=-4, lean=6, twist=-14, hf=(36, 60, 10), hn=(-4, 40, -20), sd=(.90, .45, .1), nod=0, angry=1, mouth=.6, lag=4, lift=3),
    dict(fn=(-8, 0, -9), ff=(10, 0, 8), py=-4, lean=6, twist=-6, hf=(27, 42, 10), hn=(2, 36, -19), sd=(.78, .62, .1), nod=1, angry=1, lag=2)]
CAST = [      # staff and trident casters: plant the staff, haul it up beside the head where the arm can be seen, gather, then lunge and level it at the target
    dict(fn=(-5, 0, -8), ff=(6, 0, 9), py=-3, lean=5, twist=-8, hf=(17, 42, 20), hn=(4, 34, -21), sd=(.30, .95, .05), nod=1, angry=1),
    dict(fn=(-5, 0, -8), ff=(6, 0, 9), py=-1, lean=-2, twist=-14, hf=(13, 66, 22), hn=(2, 41, -23), sd=(.10, 1, .05), nod=-4, angry=1, mouth=.2, lag=2),
    dict(fn=(-6, 0, -8), ff=(7, 0, 9), py=0, lean=-7, twist=-18, hf=(9, 88, 22), hn=(-3, 50, -26), sd=(-.06, 1, .05), nod=-9, angry=1, mouth=.5, lag=4, lift=3),
    dict(fn=(-6, 0, -8), ff=(7, 0, 9), py=.4, lean=-8, twist=-19, hf=(8, 91, 22), hn=(-5, 54, -27), sd=(-.08, 1, .05), nod=-11, angry=1, mouth=.7, lag=5, lift=5, sway=2),
    dict(fn=(-6, 0, -8), ff=(9, 5, 9, 10), py=-.5, px=-1, lean=-9, twist=-22, hf=(6, 90, 22), hn=(-6, 52, -27), sd=(-.16, .98, .05), nod=-10, angry=1, mouth=.8, lag=4, lift=5, sway=-2),
    dict(fn=(-13, 0, -9, -16), ff=(17, 0, 9), px=7, py=-7, lean=15, twist=22, hip=10, hf=(36, 48, 15), hn=(-9, 42, -22), sd=(.99, .10, 0), nod=2, angry=1, mouth=1, lag=9, sway=-4, hx=1)]
BECKON = [      # the pharaoh calls his mummies: staff and open hand lifted wide
    dict(hf=(17, 44, 21), hn=(6, 38, -21), lean=4, nod=1, sd=(.28, .95, .05), angry=1), dict(hf=(18, 62, 24), hn=(2, 56, -28), lean=0, nod=-4, sd=(.22, .97, .05), mouth=.4, angry=1, lag=3),
    dict(hf=(18, 76, 27), hn=(-5, 70, -32), lean=-6, nod=-11, sd=(.18, .98, .06), mouth=.8, angry=1, lag=6, lift=4), dict(hf=(18, 79, 27), hn=(-7, 73, -33), lean=-8, nod=-13, sd=(.16, .98, .06), mouth=1, angry=1, lag=8, lift=6, sway=2), dict(hf=(18, 78, 27), hn=(-6, 71, -33), lean=-7, nod=-12, sd=(.17, .98, .06), mouth=.9, angry=1, lag=7, lift=7, sway=-2)]
LOB = [      # Jane's grenade: pin out at the chest, hauled back over the shoulder with the other arm pointing the way, a step, and a high overhand throw. The rifle hangs on her back
    dict(fn=(-6, 0, -8), ff=(6, 0, 8), py=-2, lean=4, twist=0, hf=(24, 44, 3), hn=(19, 43, -10), nod=5, angry=1, ngren=1, noclear=1),
    dict(fn=(-8, 0, -8), ff=(7, 0, 8), px=-3, py=-3, lean=-6, twist=26, hip=12, hf=(31, 56, 12), hn=(-6, 50, -26), nod=-2, angry=1, mouth=.2, lag=-2, sway=2, ngren=1),
    dict(fn=(-9, 0, -8, -6), ff=(13, 10, 8, 16), px=-6, py=-3, lean=-14, twist=36, hip=17, hf=(33, 66, 12), hn=(-20, 62, -27), nod=-9, angry=1, mouth=.5, lag=-3, sway=4, ngren=1),
    dict(fn=(-13, 0, -8, -16), ff=(18, 1, 8), px=3, py=-4, lean=-2, twist=8, hip=4, hf=(20, 48, 17), hn=(-2, 90, -24), nod=-6, angry=1, mouth=.9, lag=5, sway=0, ngren=1),
    dict(fn=(-17, 0, -8, -26), ff=(19, 0, 8), px=8, py=-6, lean=11, twist=-26, hip=-13, hf=(-7, 42, 21), hn=(56, 47, -22), nod=-3, angry=1, mouth=1, lag=9, sway=-4, hx=2),
    dict(fn=(-14, 3, -8, -34), ff=(19, 0, 8), px=10, py=-8, lean=29, twist=-34, hip=-15, hf=(-8, 44, 21), hn=(36, 32, -6), nod=6, angry=1, mouth=.4, lag=9, sway=-4, hx=2),
    dict(fn=(-6, 0, -8), ff=(10, 0, 8), px=3, py=-4, lean=11, twist=-6, hf=(17, 41, 14), hn=(15, 38, -15), nod=1, lag=2)]
CASTERS = ('pharaoh', 'demon_trident')
def lope(i, n):
    """the werewolf runs on two legs, but not like a man: doubled over, head pushed out in front, long bounding strides, and his arms rake through the air ahead of him as if he were pulling the ground closer"""
    a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); L = 31
    def foot(u, z):
        u %= 1
        if u < .42: q = u / .42; return (L - 2 * L * q - 4, 0 if q < .7 else (q - .7) * 14, z, 16 * max(0, 1 - q * 4) - 52 * max(0, (q - .55) / .45))
        q = (u - .42) / .58; return (-L - 4 + 2 * L * (q * q * (3 - 2 * q)), 4 + 17 * math.sin(math.pi * min(1, q * 1.05)), z, -62 * (1 - q) ** 1.1 + 16 * max(0, (q - .6) / .4))
    arm = lambda c_, s_, z: (18 + 27 * c_, 33 + 7 * max(0, s_) + 4 * c_, z)
    return dict(fn=foot(i / n, -10), ff=foot(i / n + .5, 11), gy=5 * abs(math.sin(a + .5)) ** 1.4, px=2, py=-11 - 2.6 * math.cos(2 * a), lean=37 + 3 * math.sin(2 * a), hunch=1, nod=-20 - 2.5 * math.sin(2 * a), hx=6, hyy=-1.5, twist=17 * c, hip=-11 * c, hn=add(arm(-c, -s, -21), 5, -5, 0), hf=arm(c, s, 18), lag=17 + 3 * math.sin(2 * a), lift=11, sway=3 * s, mouth=.55 + .25 * math.sin(2 * a), angry=1, noclear=1, nochest=1, ph=a)
def somersault(st, i):
    """the second jump: knees to the chest, once head over heels, and open again. Juno's own roll, with everybody's own hands and weapon"""
    T = juno.ROLL; k = int(min(len(T) - 1, i)); q = attacks.mix(T[k], T[min(len(T) - 1, k + 1)], i - k); u = [.1, .72, 1, 1, 1, .92, .45, .06][k]; w = st.get('weapon'); r = rest(st); p = dict(r); p.update(q); p.update(ph=i * .9, weapon=w, two=False, nochest=1, noclear=1, angry=1, mouth=.15)
    L = lambda a, b: tuple(x + (y - x) * u for x, y in zip(a, b))
    if w == 'rifle': p.update(two=1, hf=L((27, 44, 5), (24, 40, 4)), hn=L((12, 38, -8), (12, 31, -9)), sd=(.72, .69, .1), club=0)
    elif w in ('wizstaff', 'mysticsword'): p.update(hf=L((22, 52, 19), (20, 40, 19)), sd=(.45, .89, .12))
    elif w == 'axe': p.update(hf=L((24, 50, 19), (22, 38, 18)), sd=(.62, .78, .14))
    elif w == 'sword': p.update(hf=L((24, 60, 18), (23, 38, 16)), sd=(.80, .59, .1))
    if st['id'].startswith('jaggy') or st['id'] == 'jracula': p.update(hf=L((30, 62, 20), (27, 34, 15)), hn=L((-12, 60, -27), (25, 28, -18)), mouth=.5)
    return p
LOOPS = ('stand', 'walk', 'run', 'fly', 'talk', 'drained', 'reload', 'hold', 'drain', 'descend', 'walkfire')
def nearly(A, B): return all(k_ in A and k_ in B and all(abs(x - y) < 1e-6 for x, y in zip(np.ravel(A[k_]), np.ravel(B[k_]))) for k_ in set(A) & set(B) & {'fn', 'ff', 'hf', 'hn', 'rot', 'gx', 'gy', 'lean', 'twist', 'py', 'px', 'M', 'at'})
def between(A, B, t):
    """a pose on the way from one key picture to the next, for everything that is kept as a list of pictures"""
    o = {}
    for k in set(A) | set(B):
        a, b = A.get(k), B.get(k)
        if k in ('spin', 'flip'): a = a or 0; b = b or 0; d = (b - a + 180) % 360 - 180; o[k] = a + d * t; continue      # the short way round
        z = a if a is not None else b
        if k in ('M',):
            a = np.eye(3) if a is None else a; b = np.eye(3) if b is None else b; M = np.array(a, float) * (1 - t) + np.array(b, float) * t; u, _, v = np.linalg.svd(M); o[k] = u @ v; continue
        if isinstance(z, (bool, str)) or z is None or k in ('hit', 'floor', 'noclear', 'nochest', 'weapon', 'two', 'club', 'arrow', 'shut', 'gun', 'dropped', 'drop', 'aura', 'orb'):
            v = a if t < .5 or k not in B else b; v = v if k in A or t >= .5 else None
            if v is not None or k in (A if t < .5 else B): o[k] = v
            continue
        if isinstance(z, (tuple, list)) and a is not None and b is not None and k in ('fn', 'ff'): a, b = (tuple(a) + (0,))[:4], (tuple(b) + (0,))[:4]
        if k == 'at': a = a or (0, 0, 0); b = b or (0, 0, 0)
        if a is None or b is None: a = (z if isinstance(z, (tuple, list)) else 0) if a is None else a; b = (z if isinstance(z, (tuple, list)) else 0) if b is None else b
        if isinstance(a, (tuple, list)) != isinstance(b, (tuple, list)): o[k] = a if t < .5 else b; continue
        try: o[k] = attacks.slerp(a, b, t) if k == 'sd' else attacks.swing(a, b, t) if k in ('hf', 'hn') else attacks.lerp(a, b, t)
        except TypeError: o[k] = a if t < .5 else b
    if ('rot' in A or 'rot' in B) and (A.get('hit') or B.get('hit')): o['hit'] = max(A.get('hit') or 0, B.get('hit') or 0) if A.get('hit') and B.get('hit') else 1      # somebody on the ground, or on his way up, keeps touching it
    return o
MID = {('jane', 'smelee'): (1, 6), ('jragon', 'smelee'): (6,)}      # turns that have to be walked through, not looked up
def get(st, anim, i, n):
    """the pose at picture i, which may lie between two pictures"""
    if abs(i - round(i)) < 1e-6 or i < 0 or i > n - 1 and not anim.startswith(LOOPS): return get1(st, anim, int(round(i)) if abs(i - round(i)) < 1e-6 else i, n)
    a = int(i); c = (a + 1) % n if anim.startswith(LOOPS) else a + 1; A = get1(st, anim, a, n)
    if a in MID.get((st['id'], anim), ()): return between(A, get1(st, anim, c, n), i - a)
    try: q = get1(st, anim, i, n)
    except (TypeError, KeyError): q = None
    if q is None or nearly(q, A):
        B = get1(st, anim, c, n)
        if q is None or not nearly(A, B): return between(A, B, i - a)
    elif nearly(q, get1(st, anim, c, n)): return between(A, get1(st, anim, c, n), i - a)
    return q
def get1(st, anim, i, n):
    """a pose, with the near hand kept off the face where a move would carry it across"""
    p = get2(st, anim, i, n); b_ = anim.replace('_ww', ''); h = p.get('hn') if isinstance(p, dict) else None
    if h is None: return p
    if st['id'].startswith('jaggy') and b_ in ('range', 'special') and h[0] > 8 and h[1] > 54: p['hn'] = (h[0], 50, h[2])
    if st['id'] == 'jackson' and b_ == 'smelee' and h[0] > 0 and h[1] > 70: p['hn'] = (-9, 84, -28)
    return p
def get2(st, anim, i, n):
    q = pose_for(st, anim, i, n)
    if st['id'] == 'vampire_boss' and (anim == 'jump' and i < 1.5 or anim == 'summon' and i < .5): x, y, z = q['hn'][:3]; q['hn'] = (x + 3, y - 15, z)      # (his hand stays below his face)
    if st.get('ride') and not q.get('_ride'): import newcast2; q = newcast2.astride(dict(q), anim, i, n)
    if st['id'] == 'god': q['_i'] = int(i)      # (his lightning flickers from picture to picture)
    return q
TALKS = dict(      # what a boss does with his hands while he says his line on the way in
    zombie_boss=dict(hf=(33, 47, 15), hn=(27, 42, -22), lean=15, nod=-10, open=1.15), pharaoh_boss=dict(hf=(34, 52, 12), lean=3, nod=-8, open=.62), oldman=dict(hf=(31, 50, 12), lean=10, nod=-2, open=.8),
    vampire_boss=dict(hf=(28, 47, 21), lean=5, nod=2, open=.7, gf=.05, sf=.7), abyss_boss=dict(hf=(30, 48, 24), hn=(24, 46, -22), lean=10, nod=-3, open=1, gf=.1, gn=.1, sf=1, sn=1), god=dict(hf=(35, 41, 27), lean=8, nod=-6, open=.95, gf=.1, sf=.6), werewolf_boss=dict(lean=8, open=.8))
def talking(st, i, n):
    T = dict(TALKS[st['id']]); op = T.pop('open'); q = dict(pose_for(st, 'stand', i % 6, 6)); k = [np.interp(i % 6, range(7), (0, 1, .35, .85, .15, .7, 0))][0]; hf = T.pop('hf', None); w = math.sin(2 * math.pi * i / 6)
    if hf: T['hf'] = (hf[0] + 1.6 * k, hf[1] + 2.0 * w, hf[2])
    T['nod'] = T.get('nod', 0) + 3 * k; q.update(T); q.update(mouth=op * k, angry=1, nochest=1, noclear=1); return q
def pose_for(st, anim, i, n):
    if anim.startswith(('djump', 'djatk')): import leaps; return leaps.get(st, anim, i, n)
    if st.get('own'):      # (v72: figures that bring poses of their own)
        import importlib; q_ = importlib.import_module(st['own']).pose(st, anim, i, n)
        if q_: return q_
    if anim == 'talk': return talking(st, i, n)
    if anim in ('fall', 'fall_nk', 'dead', 'dead_nk'): return knocked(st, anim, i)
    if anim.startswith('hurt'): return hurt(st, i, jerome.angel(st, 'stand', 0, 6) if st['id'].startswith('angel') else None)
    if anim.startswith(('grab', 'ghit', 'throw', 'held')) and 'zombie' not in st['id'] and st['id'].split('_')[0] in HERO: import grabs; return grabs.get(st, anim, i, n, rest(st))
    import guard; q_ = guard.get(st, anim, i, n, rest(st)) if anim.startswith(('block', 'getup', 'smelee', 'srange', 'gale', 'win')) else None
    if q_: return q_
    if st['id'].startswith('jaggy') and anim.startswith('combo'): return dict(HOWL[int(min(len(HOWL) - 1, i))], angry=1, noclear=1, nochest=1, ph=i * .9)
    if st['id'].startswith('angel') and anim not in ('death', 'drained'): return jerome.angel(st, anim, i, n)
    if anim == 'drained': return jracula.drained(st, i, rest(st))
    import enrage; q_ = enrage.get(st, anim, i, rest(st))
    if q_: return q_
    if anim.startswith('flip') and st['id'] != 'juno': return somersault(st, i)
    if st['id'] == 'juno': return juno.pose(st, anim, i, n, get_)
    if st['id'] == 'pirate_gunner' and anim in ('shoot', 'reload'): import portcast; return portcast.crew(st, anim, i, n, get_)
    if st['id'] in ('jacques', 'jupiter'): return getattr(newcast, st['id'])(st, anim, i, n, get_)
    if st['id'] == 'john' and st.get('free') and anim in newcast.BARE: return newcast.bare(anim, i)
    if st['id'] in ('jasper', 'jackson'): import newcast2; return getattr(newcast2, st['id'])(st, anim, i, n, get_)
    if st['id'] == 'jracula': return jracula.pose(st, anim, i, n, get_)
    if st['id'] == 'jerome' and jerome.table(anim): return jerome.pose(st, anim, i, n, rest(st))
    if st['id'] in CASTERS and anim in ('cast', 'summon'):
        T_ = CAST if anim == 'cast' else BECKON; k = int(min(len(T_) - 1, i)); q = conv(st, poses.pose(dict(id=st['id'], stance='norm', weapon=st.get('weapon'), ww=False), anim, i, n), anim, i, n); p = dict(rest(st)); p.update(attacks.mix(T_[k], T_[min(len(T_) - 1, k + 1)], i - k)); p.update(ph=i * .8, two=False)
        if q.get('orb'): p['orb'] = (q['orb'][0], {'pharaoh': (120, 255, 214), 'pharaoh_boss': (255, 122, 230)}.get(st['id'], (255, 122, 42)))
        if q.get('aura'): p['aura'] = q['aura']
        return p
    if st['id'] == 'jane' and anim == 'combo':
        k = int(min(len(LOB) - 1, i)); p = dict(rest(st)); p.pop('two', None); p.pop('noclear', None); p.update(attacks.mix(LOB[k], LOB[min(len(LOB) - 1, k + 1)], i - k)); p.update(ph=i, weapon=None, backrifle=1, two=False, ngren=1 if k < 4 else 0); p['noclear'] = 1 if k in (0, 4) else 0; return p
    if st['id'] == 'god' and anim in ('swing', 'swing2', 'call', 'bolt', 'fury', 'land'):
        T_ = dict(swing=SMASH, swing2=[mirror(x) for x in SMASH], call=CALL, bolt=JAVELIN, fury=FURY, land=LAND)[anim]; k = int(min(len(T_) - 1, i)); p = dict(rest(st)); p.update(attacks.mix(T_[k], T_[min(len(T_) - 1, k + 1)], i - k)); p.update(ph=i * .8, two=False)
        if anim[:5] == 'swing': p.update(th=-1 if anim == 'swing' else 1, trail=int(k == 3))
        return p
    if st['id'] == 'john' and anim == 'special':
        k = int(min(len(BLESS) - 1, i)); p = dict(rest(st)); p.pop('two', None); p.update(attacks.mix(BLESS[k], BLESS[min(len(BLESS) - 1, k + 1)], i - k)); p.update(ph=i, two=False, blaze=int(2 <= i < 7)); return p
    if st['id'] == 'zombie_thrower' and anim == 'throw' or st['id'] == 'jane' and anim == 'special':
        T_ = HURL if anim == 'throw' else HOIST; k = int(min(len(T_) - 1, i)); p = dict(rest(st)); p.pop('two', None); p.update(attacks.mix(T_[k], T_[min(len(T_) - 1, k + 1)], i - k)); p['ph'] = i
        if anim == 'throw': p.update(weapon=None, nrock=1 if k < 4 else 0)
        if anim == 'special': p.update(two=False, club=1)
        return p
    if anim == 'death': return death(st, i)
    if st['id'] == 'pharaoh_boss': return bosses.pharaoh(st, anim, i, n, rest(st), {} if anim in ('cast', 'summon', 'raise') else get_(st, anim, i, n))
    if st['id'] in ('oldman', 'halfwolf'): return bosses.oldman(st, anim, i, n)
    if st['id'] == 'zombie_boss': return bosses.hulk(st, anim, i, n, rest(st), {} if anim in bosses.HULK else get_(st, anim, i, n))
    p = get_(st, anim, i, n); base = anim.replace('_sw', '')
    if st['id'] == 'jones':
        p['nochest'] = 1
        if base == 'stand': p['hf'] = add(p['hf'], 1, 0, 3); p['hn'] = add(p['hn'], -4, 0, -4)
        if base == 'walk': c = math.cos(2 * math.pi * i / n); p['hf'] = add(p['hf'], 1, 0, 4); p['hn'] = (-1 - 9 * c, 35 + 2 * abs(c), -22); p['twist'] = 5 * c
        if base in ('range', 'cast', 'jrange', 'jump'): u = 1 if base == 'jump' else min(1, i / 2) if i < 4 else .5; p['two'] = False; p['hn'] = (-4 - 9 * u, 38 + 5 * u, -24); p['hf'] = (*p['hf'][:2], 14); p['twist'] = max(-14, min(14, p.get('twist', 0)))
    if st['id'] == 'jragon':
        if base in ('stand', 'walk'): p['nochest'] = 1
        if base in ('range', 'jrange'): p['hn'] = (p['hn'][0], min(p['hn'][1], 46), p['hn'][2])      # the fire leaves his palm below the chin, so his face stays clear
        if base == 'jump': p.update(two=False, nochest=1, hf=(20, 42 + 3 * i, 23), hn=(-5, 40 + 4 * i, -25), sd=(.30, .94, .16), twist=2)
    return p
CLIMB = [      # zombies pull themselves out of the ground (the game sinks the sprite into the soil and raises it frame by frame)
    dict(fn=(-3, 0, -7), ff=(4, 0, 8), hf=(8, 96, 14), hn=(-4, 78, -18), lean=0, nod=6, mouth=.4),
    dict(fn=(-3, 0, -7), ff=(4, 0, 8), hf=(14, 92, 16), hn=(2, 92, -18), lean=2, nod=8, mouth=.6),
    dict(fn=(-3, 0, -7), ff=(4, 0, 8), hf=(24, 66, 20), hn=(16, 62, -22), lean=8, nod=10, mouth=1, angry=1),
    dict(fn=(-3, 0, -7), ff=(4, 0, 8), hf=(25, 34, 22), hn=(17, 32, -24), lean=20, nod=4, mouth=.8, angry=1, hx=2),
    dict(fn=(-9, 0, -8, -20), ff=(13, 10, 9), hf=(26, 27, 20), hn=(16, 26, -23), lean=30, py=-7, nod=-2, mouth=.8, angry=1, hx=3),
    dict(fn=(-9, 0, -8, -14), ff=(11, 0, 9), hf=(24, 38, 18), hn=(14, 34, -22), lean=20, py=-5, nod=-6, mouth=.6, angry=1, hx=2)]
RAISE = [      # the pharaoh lifts his staff to the sun
    dict(hf=(15, 50, 18), hn=(6, 36, -20), lean=2, nod=0, sd=(.05, 1, .05)), dict(hf=(12, 74, 22), hn=(2, 42, -24), lean=-2, nod=-6, sd=(.08, 1, .05), mouth=.3),
    dict(hf=(9, 95, 22), hn=(-6, 54, -28), lean=-7, nod=-14, sd=(.05, 1, .04), mouth=.8, angry=1, lag=6, lift=3), dict(hf=(9, 98, 22), hn=(-8, 60, -30), lean=-8, nod=-16, sd=(.03, 1, .04), mouth=1, angry=1, lag=8, lift=6, sway=2),
    dict(hf=(9, 97, 22), hn=(-8, 58, -30), lean=-8, nod=-15, sd=(.05, 1, .04), mouth=1, angry=1, lag=7, lift=7, sway=-2), dict(hf=(16, 60, 20), hn=(4, 42, -24), lean=6, nod=0, sd=(.3, .95, .05), mouth=.3, angry=1, lag=3)]
LEAP = [      # the alpha's slashing leap: crouch, crouch deeper, launch, claws back, slash, land
    dict(fn=(-12, 0, -11), ff=(9, 0, 11), py=-13, lean=34, hf=(24, 18, 24), hn=(16, 16, -26), nod=-16, mouth=.5, angry=1, hyy=-1),
    dict(fn=(-14, 0, -11), ff=(8, 0, 11), py=-17, px=-5, lean=40, hf=(14, 12, 26), hn=(4, 10, -28), nod=-20, mouth=.9, angry=1, hyy=-2, lag=-3),
    dict(fn=(-24, 6, -10, -60), ff=(-8, 12, 10, -40), lean=26, hf=(-6, 82, 27), hn=(-16, 74, -30), nod=-16, mouth=1, angry=1, lag=10, lift=6),
    dict(fn=(-20, 14, -10, -50), ff=(14, 18, 10, 10), lean=-6, twist=-34, hf=(-15, 88, 27), hn=(24, 52, -16), nod=-8, mouth=1, angry=1, lag=6, lift=4),
    dict(fn=(-22, 14, -10, -60), ff=(8, 10, 10, -10), px=6, lean=32, twist=40, hf=(38, 40, 4), hn=(-16, 60, -26), mouth=1, angry=1, lag=14, lift=12, hx=3),
    dict(fn=(-15, 0, -11, -30), ff=(23, 0, 11), px=12, py=-17, lean=42, twist=20, hf=(30, 12, 12), hn=(18, 14, -24), mouth=.7, angry=1, lag=7, hx=4, hyy=-2)]
DASH = [      # the scarecrow's dashing slash: claw drawn right back, a long low rush, one huge raking cut
    dict(fn=(-10, 0, -9), ff=(7, 0, 9), px=-3, py=-7, lean=12, twist=-36, hip=-12, hf=(-10, 66, 23), hn=(20, 44, -15), sd=(-.8, .55, .1), angry=1, mouth=.3, lag=-2),
    dict(fn=(-11, 0, -9), ff=(8, 0, 9), px=-6, py=-10, lean=17, twist=-46, hip=-16, hf=(-16, 72, 23), hn=(23, 44, -12), sd=(-.75, .66, .1), angry=1, mouth=.7, lag=-4),
    dict(fn=(-24, 7, -9, -60), ff=(22, 5, 9, 14), px=6, py=-9, lean=32, twist=-34, hip=-10, hf=(-15, 70, 23), hn=(16, 40, -19), sd=(-.86, .5, .1), angry=1, mouth=1, lag=17, sway=2, hx=3),
    dict(fn=(-25, 9, -9, -64), ff=(18, 0, 9), px=9, py=-10, lean=34, twist=-10, hip=0, hf=(8, 82, 20), hn=(8, 40, -21), sd=(.3, .95, .05), angry=1, mouth=1, lag=18, sway=-2, hx=3),
    dict(fn=(-19, 0, -9, -30), ff=(27, 0, 9), px=15, py=-14, lean=33, twist=40, hip=18, hf=(37, 40, 6), hn=(-13, 48, -22), sd=(.94, -.34, 0), angry=1, mouth=1, lag=17, sway=-5, hx=3),
    dict(fn=(-14, 0, -9, -20), ff=(22, 0, 9), px=11, py=-10, lean=26, twist=42, hip=14, hf=(26, 26, 3), hn=(-9, 44, -21), sd=(.7, -.7, 0), angry=1, mouth=.4, lag=8, hx=2)]
SPIT = [      # the drowned god breathes in, then spits
    dict(lean=6, nod=-2, hf=(14, 40, 26), hn=(4, 36, -30), mouth=.1, flap=.2), dict(lean=-5, nod=-10, hf=(6, 50, 30), hn=(-6, 48, -34), mouth=.35, flap=.9, py=-1), dict(lean=-9, nod=-13, hf=(2, 54, 31), hn=(-10, 52, -35), mouth=.5, flap=1.3, py=-1),
    dict(lean=16, nod=-6, hf=(10, 34, 31), hn=(-4, 30, -34), mouth=1, flap=-.3, py=-4, px=5, hx=5, angry=1), dict(lean=12, nod=-4, hf=(13, 36, 29), hn=(0, 32, -32), mouth=.6, flap=0, py=-3, px=3, hx=3, angry=1)]
POUND = [      # both fists up, then into the street
    dict(lean=4, hf=(12, 66, 27), hn=(2, 62, -31), nod=-6, flap=.6, mouth=.3, angry=1), dict(lean=-9, hf=(-3, 90, 28), hn=(-12, 84, -33), nod=-14, flap=1.3, mouth=.7, angry=1, py=1), dict(lean=-13, hf=(-8, 94, 28), hn=(-17, 88, -33), nod=-16, flap=1.5, mouth=.9, angry=1, py=1),
    dict(lean=46, hf=(38, 8, 17), hn=(31, 6, -21), fn=(-15, 0, -13, -24), ff=(17, 0, 13), px=9, py=-19, nod=-16, flap=-.7, mouth=1, angry=1, lag=10, hx=3), dict(lean=44, hf=(37, 6, 17), hn=(30, 5, -21), fn=(-15, 0, -13, -24), ff=(17, 0, 13), px=9, py=-18, nod=-14, flap=-.2, mouth=.8, angry=1, lag=6, hx=3),
    dict(lean=22, hf=(26, 30, 22), hn=(18, 28, -26), px=4, py=-8, nod=-6, flap=.2, mouth=.4, angry=1, lag=2)]
def john_xbow(anim, i):
    """the sword goes to his belt and the crossbow comes up: raise, aim, aim, loose, recoil, lower"""
    up = seq([.6, .12, 0, 0, 0, .4], i); kick = seq([0, 0, 0, 1, .5, 0], i)
    p = dict(weapon='xbow', two=1, g2=-15, noclear=1, loaded=1 if i < 3 else 0, sd=(1, .02 - .38 * up + .10 * kick, .16 + .2 * up), twist=-24, hip=-10, hn=(14, 52, -8), hf=(34 - 4 * kick, 51.5 - 11 * up + 1.5 * kick, -3), fn=(-9, 0, -9, -4), ff=(10, 0, 8), px=1 - 2 * kick, py=-4, lean=5 - 6 * kick, nod=-1, hx=1.5, lag=1 + 3.5 * kick, sway=1.6 * kick, angry=1, ph=i)
    if anim == 'jrange': p.update(fn=(-13, 9, -8, -40), ff=(12, 14, 8, 10), py=0, lift=6, lag=6 + 3 * kick)
    return p
def get_(st, anim, i, n):
    if st['id'] == 'john' and anim in ('range', 'jrange'): return john_xbow(anim, i)
    if st['id'] == 'stalker' and anim == 'dash' or st['id'] == 'abyss_boss' and anim in ('range', 'slam'):
        T = dict(dash=DASH, range=SPIT, slam=POUND)[anim]; a = int(min(len(T) - 1, i)); p = dict(rest(st)); p.update(attacks.mix(T[a], T[min(len(T) - 1, a + 1)], i - a)); p['ph'] = i * .9
        if anim == 'dash': p['trail'] = 1 if i >= 3.5 and i < 5 else 0
        return p
    if anim in ('climb', 'raise', 'leap'):
        T = dict(climb=CLIMB, leap=LEAP).get(anim, RAISE); a = int(min(len(T) - 1, i)); f = i - a; p = dict(rest(st)); p.pop('two', None); p.update(attacks.mix(T[a], T[min(len(T) - 1, a + 1)], f)); p['ph'] = i * .7
        if anim == 'climb': p.update(weapon=None, **(dict(noclear=1) if i >= 2 else {}))
        if anim == 'raise' and i in (2, 3, 4): p['orb'] = (3 + i, (255, 214, 90))
        if anim == 'leap': p['th'] = 1; p['trail'] = 1 if i in (4,) else 0
        return p
    if st['id'] == 'jane':
        p = jane(st, anim, i, n)
        if p: return p
    p = attacks.get(st, anim, i, n)
    if p: return p
    if anim in ('combo', 'combo_u', 'combo_d') and st['id'] == 'jragon':      # (up or down the street: he turns his head and leans on the other hand)
        p = firebreath(i); k = {'combo': 0, 'combo_u': -1, 'combo_d': 1}[anim]
        if k: p.update(hy=29 + (8 if k > 0 else 20) * k, twist=3 * k, nod=p['nod'] - 4 * k)
        return p
    if anim in ('fly', 'wind', 'dive'): return flying(st, anim, i, n)
    base = anim.replace('_ww', '').replace('_sw', '')
    if base == 'stand': return stand(st, i, n)
    if anim == 'walk_ww': return lope(i, n)
    if base == 'walk': return walk(st, i, n)
    if base == 'melee' and st['id'] == 'john' or (base == 'melee' and st.get('weapon') == 'mysticsword' and n == 7): return dict(MEL_J[i])
    old = dict(id='jaggy' if st['id'] == 'jaggy_ww' else st['id'], stance=st.get('stance') or ('hero' if st['id'] in ('john', 'jane', 'jones', 'jaggy', 'jaggy_ww', 'jragon', 'jerome', 'juno', 'jracula', 'jacques', 'jupiter', 'jasper', 'jackson') else 'norm'), weapon=st.get('weapon'), ww=st.get('ww', False))
    if st['id'] == 'mummy_grabber': old['strand'] = 1
    if base == 'combo' and st['id'] == 'john':      # whirlwind: the whole body spins, blade held out flat
        a = 360.0 * i / (n - 1); c = math.cos(math.radians(a * 2)); return dict(trail=1, noclear=1, weapon='sword', spin=-a, fn=(-9, 1 + c, -8, -8), ff=(9, 1 - c, 8), hf=(31, 50 - 4 * c, 4), hn=(24, 48, -4), two=1, sd=(1, .06, .1), lean=9, twist=14, py=-5, lag=9, lift=9, sway=5, mouth=.6, angry=1, ph=i)
    o = poses.pose(old, base, i, n)
    if base == 'jrange':      # jump shots fly flat, so aim level
        o['wa'] = 90
        if st['id'] == 'john': o['f'] = 90
        elif st['id'] == 'jones': o['f'] = seq([100, 96, 90, 88, 90, 96], i)
        elif st['id'] == 'jane': o['f'] = seq([150, 215, 180, 92, 74, 60], i); o['b'] = seq([80, 90, 84, 40, 30, 40], i)
        elif st['id'] == 'jragon': o['wa'] = 196; o['b'] = seq([40, 78, 94, 90, 84, 60], i)
    if base == 'swing': o['mouth'] = .6 if i >= 2 else 0
    if base == 'special' and st['id'] == 'jane' and o.get('flash'): o['flash'] = 1
    if base in ('cast',) and st.get('weapon') in ('staff', 'trident') and o.get('orb'): o['orb'] = (*o['orb'][:3], (120, 255, 214) if st['id'] == 'pharaoh' else (255, 122, 230) if st['id'] == 'pharaoh_boss' else (255, 122, 42))
    p = conv(st, o, anim, i, n)
    if base == 'jmelee' and st['id'] == 'john' and i >= 3: p.update(hf=(30, 52 if i >= 4 else 50, 6), sd=(.42, -.90, .1) if i >= 4 else (.30, -.95, .1), two=True, noclear=1); (p.update(fn=(-9, 0, -10, -10), ff=(12, 0, 10), py=-8, lean=9, hx=-2, nod=-4, lift=10, lag=5) if i >= 4 else None)
    if st.get('stance') == 'beast' and 'rot' not in p: p['lean'] += 8
    if st.get('idlebow') and 'bow' not in p: p['bow'] = 0
    return p
