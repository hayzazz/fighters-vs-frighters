"""What the remade bosses throw and drop, from the same models as what they hold in their hands, so it keeps its size and its look. bosspix.py --props writes them into extras/art/effects."""
from bosses3d import *
from bosses3d_b import *
from bosses3d_c import *
from bosses3d_d import *
# name: (the sheet it replaces, its rows)
def screen(): M = STACK[-1].to_3x3().inverted().to_4x4(); return M      # x = to the right, y = up, z = towards the eye, as on the picture
def prop(name, fn): BOSS[name] = (dict(), dict(stand={}), fn)
def p_shield(r, p, a):
    with at(screen() @ RX(-54) @ RZ(-22.5 * p['i'])): shield_()
def p_scythe(r, p, a):
    M = screen() @ (RZ(90 - 45 * p['i']) @ TR(-9, 8, 0) if a == 'spin' else TR(0, 4, 0) @ RX(112) @ TR(-9, 0, 0)); r.tip['x'] = (M @ V(86, -16, 0), M @ V(56, -4, 0))
    with at(M): scythe_()
def p_cleaver(r, p, a):
    M = screen() @ RZ(-45 * p['i']) @ TR(-21, 4, 0); r.tip['x'] = (M @ V(50, -10, 0), M @ V(36, -3, 0))
    with at(M): cleaver()
def p_sword(r, p, a):
    with at(screen() @ (TR(-4, 84, 0) @ RZ(-93) if a == 'fall' else TR(-4, 68, 0) @ RZ(-97))): katana()
def p_coffin(r, p, a):
    i = int(p['i']); y, rz, rx = ((46, 14, 0), (42, 42, -22), (27, 72, -42), (17, 92, -54))[i]
    with at(screen() @ TR(0, y, 0) @ RX(rx) @ RZ(rz) @ RY(24 - 6 * i) @ TR(0, 4, 0)): coffin()
def p_twigarm(r, p, a):
    M = screen(); r.arm[1] = (V(-70, 1, 0), V(-36, 1, 0), V(6, 0, 0)); q = dict(p, grip=.02 if a == 'open' else .62); r.p = dict(r.p, un=(0, 1, .1))
    with at(M @ RX(16)): vine('bark', [(-34, 0, 0), (-14, 1, 0), (6, 0, 0)], 4.8, ph=1); spike('bark2', (-12, 3, 0), (-.5, 1, .2), 9, 2); jackhand(r, q, 1)
def p_twigseg(r, p, a):
    with at(screen()), whole():
        for k in range(3): tube('bark', [(x, 3.1 * sin(360 * x / 32 + 120 * k), 3.1 * cos(360 * x / 32 + 120 * k)) for x in range(-32, 65, 4)], 3.1)
    with at(screen()): [spike('bark2', (x, 3.6, 2), (-.6, 1, .3), 6, 1.5) for x in (-20, 12, 44)]
def p_boulder(r, p, a):      # the Gargoyle's piece of the church
    with at(screen() @ RZ(-45 * p['i'])): rock('stone', V(0, 0, 0), 27, 5); rock('stone2', V(7, -6, 11), 15, 8)
for n_, f_ in (('p_boulder', p_boulder), ('p_shield', p_shield), ('p_scythe', p_scythe), ('p_cleaver', p_cleaver), ('p_sword', p_sword), ('p_coffin', p_coffin), ('p_twigarm', p_twigarm), ('p_twigseg', p_twigseg)): prop(n_, f_)
