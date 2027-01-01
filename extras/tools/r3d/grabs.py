"""The grab (melee and ranged together), the same for every fighter. Rows: grab (4: gathers himself, reaches, has him, holds him), ghit (4: the knee, the hand keeps its hold), throw (6: turns in, loads him up, hurls him, follows through),
held (4: what it looks like to be the one who is held; Versus). He holds with the near hand; whatever he carries stays in the far one, out of the way. Who carries nothing uses both. Same units as moves.py."""
import attacks
K = dict
FREE_ = ('jaggy', 'jupiter', 'jracula')      # both hands are free
BACK = K(hf=(-6, 37, 22), sd=(-.62, .74, .22))      # the armed hand, held back
HOLD = K(fn=(-9, 0, -9, -6), ff=(10, 0, 9), px=1, py=-3.5, lean=5, twist=-14, hip=-5, hn=(31, 59, -5), nod=-1, gn=1, curl=1)
GRAB = [K(fn=(-7, 0, -9), ff=(7, 0, 9), px=-2, py=-4, lean=-3, twist=18, hip=6, hn=(-6, 48, -23), nod=2, lag=-2, gn=.15, mouth=.2),
        K(fn=(-14, 0, -9, -18), ff=(14, 0, 9), px=5, py=-5, lean=15, twist=-24, hip=-10, hn=(37, 55, -6), nod=-7, lag=8, gn=.1, mouth=.6),
        K(HOLD, px=3, lean=11, twist=-20, hn=(35, 58, -6), nod=-5, lag=4, mouth=.4), HOLD]
KNEE = [K(HOLD, fn=(-17, 2, -9, -34), ff=(7, 0, 9), px=-1, py=-5, lean=9, twist=-8, hn=(29, 57, -6), nod=-3, lag=2),
        K(HOLD, fn=(2, 17, -7, -30), ff=(3, 0, 8), px=1, py=-1.5, lean=-1, twist=-18, hn=(26, 51, -8), nod=-1, mouth=.4, lag=4),
        K(HOLD, fn=(12, 27, -5, -34), ff=(2, 0, 8), px=3, py=1, lean=-7, twist=-26, hip=-16, hn=(23, 47, -9), nod=3, mouth=.9, lag=7), K(HOLD, fn=(-3, 8, -8, -20), ff=(6, 0, 9), px=1, py=-2, lean=2, twist=-16, hn=(28, 55, -6), mouth=.2, lag=3)]
HURL = [K(HOLD, fn=(-8, 0, -9), ff=(9, 0, 9), py=-6, lean=9, twist=6, hip=2, hn=(24, 47, -13), nod=-3, lag=1),
        K(HOLD, fn=(-10, 0, -9), ff=(8, 0, 9), px=-4, py=-8, lean=-3, twist=34, hip=14, hn=(-7, 55, -21), nod=1, lag=-3, mouth=.4),
        K(HOLD, fn=(-9, 0, -9), ff=(11, 4, 9, 10), px=-3, py=-2, lean=-10, twist=24, hip=8, hn=(-3, 77, -15), nod=4, lag=-2, mouth=.7),
        K(HOLD, fn=(-19, 0, -9, -30), ff=(19, 0, 9), px=6, py=-7, lean=23, twist=-30, hip=-14, hn=(43, 47, -5), nod=-11, gn=0, lag=12, mouth=1),
        K(HOLD, fn=(-19, 0, -9, -32), ff=(19, 0, 9), px=7, py=-8, lean=27, twist=-36, hip=-16, hn=(33, 28, 0), nod=-11, gn=.1, lag=9, mouth=.6), K(HOLD, fn=(-9, 0, -9, -8), ff=(11, 0, 9), px=3, py=-4, lean=11, twist=-14, hn=(16, 36, -13), nod=-3, gn=.4, lag=4)]
def get(st, anim, i, n, rest):
    b = anim.replace('_ww', '').replace('_sw', ''); who = st['id'].replace('_ww', '')
    if b == 'held':
        import jracula; p = jracula.drained(st, i, rest); p.update(near='', nocoil=0); return p
    T = dict(grab=GRAB, ghit=KNEE, throw=HURL).get(b)
    if T is None: return None
    k = int(max(0, min(len(T) - 1, i))); q = dict(attacks.mix(T[k], T[min(len(T) - 1, k + 1)], max(0, i - k))); p = dict(rest); [p.pop(x, None) for x in ('two', 'near', 'club', 'hyy')]
    p.update(angry=1, noclear=1, nochest=1, two=False, near='', nk=0, ph=i * .8); p.update(BACK); p.update(q); two = who.startswith(FREE_)
    if two:
        if b == 'throw' and 1 <= i < 2.8: u = 1 - abs(i - 2) if i < 2 else 1; p['hn'] = q['hn'] = tuple(a + (b_ - a) * u for a, b_ in zip(q['hn'], (-16, 81, -29)))      # up beside the head (whoever is thrown is above it), not across the face
        x, y, z = q['hn'][:3]; p.pop('sd', None); p['hf'] = (x + (2 if x > 10 else 5), y + 3, max(5, -z * .7)) if b != 'ghit' else (x + 3, y + 6, 6); p['gf'] = q.get('gn', 1); p['twist'] = q['twist'] * .5
    if who == 'jane': p.update(weapon=None, backrifle=1); p['hf'] = (-3, 41, 21); p.pop('sd', None)
    if who == 'juno': p['sd'] = (-.80, .40, .30)
    if st.get('bulk', 1) > 1.15: p['hf'] = (p['hf'][0], p['hf'][1], p['hf'][2] + 3); p['hn'] = (p['hn'][0] + 1, p['hn'][1] + 1, p['hn'][2] - 1)
    if b == 'throw' and k in (0, 1) and not two: p['hf'] = (4 - 4 * k, 36, 23)
    return p
