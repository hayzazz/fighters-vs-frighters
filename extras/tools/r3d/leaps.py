"""The dash jump and the attack out of it, for every Fighter.
djump: 4 pictures: off the ground, stretched out, still stretched (his things flutter), feet out for the landing. One leg far ahead, the other straight out behind, the body leaning into it.
djatk: 6 pictures: two of drawing back in full flight, the blow (2 and 3), two of coming out of it. The blow goes straight ahead, not down like the ordinary jump attack."""
import math
import attacks
K = dict
G = K(angry=1, noclear=1, nochest=1, two=False, py=0)
# ---- the legs, the same idea for all of them: (near foot, far foot, lean, lag, lift)
FLY = [((-30, 4, -8, -64), (20, 23, 8, 6), 24, 13, 5), ((-39, 13, -8, -80), (30, 23, 8, 12), 30, 22, 10), ((-38, 14, -8, -78), (31, 22, 8, 12), 29, 19, 13), ((-28, 12, -8, -60), (28, 9, 8, 14), 18, 12, 14)]
HIT = [((-29, 10, -8, -68), (20, 20, 8, 8), 16, 13, 8), ((-31, 13, -8, -72), (23, 22, 8, 12), 8, 14, 10), ((-40, 16, -8, -84), (19, 17, 8, -4), 36, 24, 14), ((-39, 16, -8, -82), (17, 16, 8, -6), 39, 21, 16), ((-29, 14, -8, -66), (16, 12, 8, -2), 30, 13, 14), ((-23, 11, -8, -54), (19, 9, 8, 8), 21, 9, 11)]
def legs(T, k): fn, ff, lean, lag, lift = T[k]; return K(G, flip=(-7, -15, -14, -4)[k] if T is FLY else (-7, 0, -17, -18, -11, -4)[k], fn=fn, ff=ff, lean=lean, lag=lag, lift=lift, nod=-.42 * lean - (5 if T is FLY else 7), px=(2, 5, 5, 3)[k] if T is FLY else (1, 0, 8, 9, 6, 3)[k])
# ---- the arms while he flies: (far hand, near hand, where the weapon points, twist)
ARMS = dict(
    john=((-10, 42, 23), (22, 47, -17), (-.93, .34, .10), -16),
    jones=((-6, 40, 25), (17, 42, -23), (-.80, .58, .12), -10),
    jaggy=((30, 47, 18), (-19, 48, -27), None, 14),
    jerome=((20, 41, 16), (-14, 46, -25), (.45, .89, .05), 6),
    juno=((-17, 45, 23), (-21, 47, -25), (-.95, .28, .10), 4),
    jragon=((-8, 37, 26), (21, 42, -22), (-.86, .48, .18), -16),
    jracula=((-12, 50, 30), (-20, 47, -33), None, 2),
    jacques=((29, 45, 14), (-18, 50, -25), (.98, .18, .04), 14),
    jupiter=((-9, 43, 25), (27, 46, -18), None, -14),
    jasper=((23, 44, 13), (-16, 46, -24), (.40, .91, .06), 8),
    jackson=((-6, 40, 25), (21, 45, -20), (-.88, .46, .12), -14))
def djump(st, i):
    n = st['id'].split('_')[0]; T = []
    for k in range(4):
        p = legs(FLY, k)
        if n == 'jane': p.update(two=1, hf=(26, 42, 5), hn=(11, 36, -9), sd=(.80, .59, .08), twist=-6, club=0)      # the rifle slanted across her chest
        else:
            hf, hn, sd, tw = ARMS[n]; w = (-.45, 0, .1, -.35)[k]; p.update(hf=(hf[0] + 8 * w, hf[1] + (0, 0, 2, 4)[k], hf[2]), hn=(hn[0] + 6 * w, hn[1] + (0, 0, 2, 4)[k], hn[2]), twist=tw)
            if sd: p['sd'] = sd
        p.update(sway=(0, 2, -2, 0)[k], mouth=(.35, .2, .15, .1)[k]); T.append(p)
    return T
# ---- the blows
def six(*A):      # hf, hn, sd, twist and whatever else differs, for each of the six
    return [K(legs(HIT, k), hf=a[0], hn=a[1], **({'sd': a[2]} if a[2] else {}), twist=a[3], hip=a[3] * .4, mouth=(.4, .7, 1, 1, .6, .3)[k], **(a[4] if len(a) > 4 else {})) for k, a in enumerate(A)]
ATK = dict(
    # John: the sword comes round flat from behind him with the whole flight in it
    john=six(((-10, 48, 23), (21, 48, -18), (-.92, .38, .10), -30), ((-17, 54, 23), (25, 50, -16), (-.98, .18, .10), -40), ((41, 50, 6), (-20, 54, -22), (.99, .06, 0), 34), ((38, 38, 1), (-22, 54, -22), (.88, -.46, -.06), 44), ((31, 37, 6), (-17, 50, -22), (.84, -.54, 0), 34), ((24, 39, 13), (-9, 47, -21), (.93, .35, .06), 18)),
    # Jane: a flying kick, the rifle held clear behind her
    jane=[K(G, fn=(-24, 9, -9, -62), ff=(17, 24, 7, 4), lean=14, twist=-8, hf=(6, 47, 21), hn=(-10, 44, -21), sd=(-.35, .93, .1), lag=11, lift=6, nod=-5, mouth=.4, club=1), K(G, fn=(-14, 17, -9, -58), ff=(24, 35, 7, 20), flip=10, lean=-6, twist=-12, hip=-4, hf=(-2, 49, 22), hn=(-16, 40, -22), sd=(-.55, .83, .1), lag=12, lift=9, nod=0, mouth=.7, club=1),
          K(G, fn=(-5, 17, -10, -52), ff=(44, 34, 6, 58), flip=22, lean=-24, twist=-18, hip=-8, hf=(-13, 48, 23), hn=(-22, 37, -22), sd=(-.76, .64, .1), lag=15, lift=11, nod=7, mouth=1, hx=-1, club=1), K(G, fn=(-5, 17, -10, -52), ff=(44, 33, 6, 57), flip=21, lean=-23, twist=-18, hip=-8, hf=(-13, 47, 23), hn=(-22, 36, -22), sd=(-.80, .60, .1), lag=13, lift=13, sway=2, nod=7, mouth=.9, hx=-1, club=1),
          K(G, fn=(-13, 14, -9, -50), ff=(33, 24, 7, 32), flip=9, lean=-6, twist=-10, hf=(4, 45, 20), hn=(-13, 38, -21), sd=(-.30, .95, .1), lag=9, lift=11, nod=2, mouth=.5, club=1), K(G, fn=(-18, 11, -8, -46), ff=(20, 11, 8, 10), lean=9, twist=-6, hf=(18, 42, 11), hn=(6, 37, -15), sd=(.60, .79, .1), lag=6, lift=9, nod=-3, mouth=.2, club=1)],
    # Jones: the staff driven straight ahead like a spear, crystal first
    jones=six(((-4, 43, 24), (14, 42, -24), (.92, .38, .08), -16), ((-12, 45, 24), (17, 44, -24), (.98, .18, .06), -24), ((44, 47, 9), (-16, 44, -26), (1, .02, 0), 26), ((44, 45, 9), (-17, 44, -26), (1, -.02, 0), 28), ((31, 43, 13), (-13, 43, -25), (.96, .27, .04), 16), ((21, 41, 18), (-6, 41, -23), (.72, .69, .08), 8)),
    # Jaggy, man and wolf: the near claw hauled right back, then the whole arm comes through ahead of him
    jaggy=six(((32, 48, 16), (-22, 52, -28), None, 28), ((34, 50, 14), (-30, 62, -30), None, 42), ((-17, 42, 27), (52, 50, -11), None, -36), ((-20, 40, 28), (45, 30, -9), None, -44), ((-10, 40, 26), (33, 30, -15), None, -26), ((10, 41, 22), (21, 38, -19), None, -8)),
    # Jerome: the book from over his head, straight down in front of him
    jerome=six(((-9, 74, 23), (-6, 43, -25), (-.55, .83, .10), -16), ((-17, 80, 23), (-9, 45, -26), (-.86, .50, .10), -22), ((42, 53, 12), (-18, 46, -26), (.98, .20, 0), 20), ((40, 38, 11), (-19, 46, -26), (.88, -.48, 0), 22), ((31, 37, 13), (-15, 44, -25), (.82, -.56, 0), 14), ((23, 39, 15), (-9, 42, -24), (.80, .60, .05), 8)),
    # Juno: head first past them, one long cut over the top
    juno=six(((-6, 66, 24), (20, 46, -20), (-.72, .68, .10), -22), ((-14, 76, 24), (24, 47, -18), (-.92, .38, .10), -32), ((45, 50, 5), (-24, 55, -24), (1, .04, 0), 38), ((40, 36, 1), (-26, 54, -24), (.86, -.50, 0), 46), ((30, 38, 7), (-20, 50, -24), (.90, -.42, 0), 32), ((22, 40, 14), (-12, 47, -23), (.92, .38, .08), 16)),
    # Jragon: the axe in both hands, wound up over the near shoulder, and down through whatever is in front of him
    jragon=six(((8, 52, -12), (2, 40, -22), (-.55, .72, -.42), 22, K(two=1)), ((5, 56, -15), (0, 42, -23), (-.84, .40, -.36), 38, K(two=1)), ((37, 48, 2), (22, 40, -10), (.99, .12, 0), -4, K(two=1)), ((32, 33, 4), (18, 32, -8), (.74, -.67, 0), -16, K(two=1)), ((26, 34, 6), (14, 34, -10), (.70, -.71, 0), -10, K(two=1)), ((21, 38, 15), (3, 38, -21), (.60, .79, .14), 2)),
    # Jracula: out of the open coat, both claws ahead
    jracula=six(((-8, 58, 31), (-16, 54, -34), None, 0), ((-13, 64, 32), (-22, 58, -35), None, -4), ((48, 48, 9), (43, 39, -15), None, 8), ((44, 35, 6), (38, 27, -13), None, 10), ((31, 33, 12), (25, 28, -18), None, 6), ((18, 42, 20), (4, 42, -25), None, 4)),
    # Jacques: a fleche: nothing but the point, the arm behind it and a man in the air
    jacques=six(((8, 47, 20), (6, 48, -23), (1, .08, .03), -14), ((-4, 49, 21), (13, 50, -21), (1, .05, .02), -28, K(stab=.0)), ((46, 50, 5), (-25, 56, -24), (1, .01, 0), 40, K(stab=1.4)), ((46, 49, 5), (-26, 55, -24), (1, -.01, 0), 42, K(stab=1)), ((34, 46, 10), (-20, 52, -24), (.99, .12, .02), 28), ((27, 44, 14), (-14, 48, -24), (.95, .30, .04), 14)),
    # Jupiter: one fist and the storm behind it
    jupiter=six(((24, 47, 18), (-14, 46, -27), None, 22, K(zn=.7)), ((31, 50, 14), (-23, 50, -29), None, 40, K(zn=1.1)), ((-14, 44, 26), (53, 51, -10), None, -38, K(zn=1.6)), ((-15, 43, 26), (53, 50, -10), None, -40, K(zn=1.5)), ((-3, 42, 25), (36, 46, -17), None, -22, K(zn=.8)), ((12, 41, 22), (18, 42, -22), None, -6, K(zn=.4))),
    # Jasper: the clipboard, flat, with a long run-up
    jasper=six(((-12, 44, 25), (18, 45, -20), (-.90, .42, .10), -24), ((-23, 47, 25), (21, 46, -19), (-.99, .10, .10), -34), ((41, 50, 6), (-17, 50, -24), (.98, .20, 0), 30), ((38, 38, 2), (-18, 50, -24), (.90, -.42, 0), 38), ((30, 37, 8), (-15, 48, -24), (.80, -.60, 0), 26), ((23, 41, 13), (-13, 46, -24), (.55, .83, .06), 12)),
    # Jackson: the hoe from behind his shoulder in one great arc
    jackson=six(((4, 62, 21), (18, 46, -21), (-.62, .78, .10), -20, K(near='')), ((-8, 74, 21), (21, 47, -20), (-.92, .38, .08), -30, K(near='')), ((40, 50, 6), (14, 41, -14), (.97, .22, 0), 18, K(near='', two=1)), ((36, 35, 5), (12, 34, -14), (.90, -.44, 0), 24, K(near='', two=1)), ((29, 33, 7), (10, 34, -15), (.86, -.51, 0), 16, K(near='', two=1)), ((20, 40, 17), (9, 40, -21), (.10, .98, .12), 6, K(near=''))))
def level(p, a):      # he dives with the blow: whatever goes straight ahead is turned back up by as much, so that it stays level
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); r = lambda v, oy: (v[0] * c - (v[1] - oy) * s, oy + v[0] * s + (v[1] - oy) * c, v[2])
    for h in ('hf', 'hn'):
        if p[h][0] > 34: p[h] = r(p[h], 46)
    if 'sd' in p: p['sd'] = r(p['sd'], 0)
for n_, T_ in ATK.items():
    if n_ != 'jane': level(T_[2], 15)
    if n_ in ('jones', 'jacques', 'jupiter', 'jracula'): level(T_[3], 16); level(T_[4], 8)
def get(st, anim, i, n):
    n_ = st['id'].split('_')[0]; base = anim.split('_')[0]; sw = anim.endswith('_sw')
    T = djump(dict(st, id='john') if sw else st, i) if base == 'djump' else ATK['john' if sw else n_]
    i = max(0., min(len(T) - 1., i)); k = int(i); p = attacks.mix(T[k], T[min(len(T) - 1, k + 1)], i - k); p.update(ph=i * .9, two=bool(T[min(len(T) - 1, int(i + .5))].get('two')))
    if n_ in ('jacques', 'jupiter', 'jasper', 'jackson', 'jracula'): p['nochest'] = 1
    p['weapon'] = {'jacques': 'rapier', 'jackson': 'hoe'}.get(n_, st.get('weapon'))
    if n_ == 'jacques': p['stab'] = T[k].get('stab', 0) if i == k else 0
    if n_ == 'jaggy' or n_ == 'jupiter': p['th'] = -1
    if n_ == 'jasper' and 'near' in p: p.pop('near')
    if base == 'djatk':
        p['trail'] = int(1.6 <= i <= 3.4 and n_ not in ('jane', 'jacques') and (n_ != 'jones' or sw)); p['sway'] = (0, 2, -3, -4, -2, 0)[k]
        if n_ == 'jones': p['gl'] = (.3, .7, 1, 1, .5, .2)[k]
        if n_ == 'jerome' and 1 <= k <= 3: p['holy'] = (0, .6, 1.2, 1)[k]
        for h in ('hf', 'hn'): p[h] = (p[h][0] + max(0, p.get('px', 0)) * (p[h][0] > 20), *p[h][1:])      # the hands go with the step he takes
    if st.get('k', 1) > 1.15: p['px'] = p.get('px', 0) * .7
    if st.get('mood'): import jracula; jracula.rile(p, st['mood']); p['py'] = 0
    if st.get('ride'): import newcast2; p = newcast2.astride(p, anim, i, n)
    return p
