"""The faces of the Fighters (v112): a small soft head, tall eyes full of colour, a nose of three pixels, a short mouth. Placed pixel by pixel.
FACES says who has one and what is different about it; everybody else keeps the face of cast.py and heads.py.
    head   soft (round cheeks) or heart (a small chin)
    lift   how far eyes and nose sit above the middle of the face, in degrees: a high hairline needs more, a mask less
    mouth  how far the mouth sits up, in degrees; with a beard it stays down in the beard
    brow   how many pixels thick the brows are"""
import math
from core import *
FACES = dict(john=dict(mouth=-1), jane=dict(head='heart', mouth=9), jones=dict(mouth=3), jaggy=dict(mouth=4), jerome=dict(head='heart', mouth=9), juno=dict(head='heart', lift=8), jackson=dict(mouth=9),
             jacques=dict(lift=15, mouth=5, brow=2), jupiter=dict(lift=16, mouth=5, brow=2), jasper=dict(lift=14, mouth=4), jracula=dict(lift=12, mouth=8), jragon=dict(mouth=6, brow=2))
# D lash, d iris dark, c iris, h iris light, P pupil, W white, w white in shadow. The eye on our side, then the far one; the face looks to the right
EYES = (['.DDDD.','DDdddD','WWdWdW','WWcPPW','.wchc.','..hh..'],['DDD.','dddD','WdWd','WcPP','.hh.'])
LARGE = (['.DDDDDDD.', 'DDDDDDDDD', 'DWddddDWD', '.WdWWdWW.', '.WcWPcWW.', '.WcPPcWW.', '.wchhcw..', '..chhc...'], ['.DDDDD.', 'DDDDDDD', 'DddddWD', 'WdWWdW.', 'WcWPcW.', 'WcPPcW.', '.chhc..', '..hh...'])      # the portraits
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
mix = lambda a, b, t: tuple(int(x + (y - x) * t) for x, y in zip(a, b))
def of(b): return b.st.get('newface') or FACES.get(b.st['id'])      # newface = the trainer of the tutorial, who is a John with another head
def scale(b): return b.k * b.st.get('hs', 1.0)
def tall(b): f = of(b); e = b.st.get('eyes'); return bool(f and e and (e.get('soft') or f.get('tall')))
def ramp(b): sm = b.m.l[b.m('skin')]; return [hx(q) for q in sm['ramp']] if 'ramp' in sm else [tuple(int(v) for v in q) for q in shade_ramp(sm['c'])]

# Head scale, turn towards the opponent, pixel offsets for nose and mouth.
FIT = {
    'john':    (.90,4,-1, 0,-1,-1),
    'jane':    (.88,3,-1, 1,-2, 0),
    'jones':   (.89,4,-1, 1,-1, 2),
    'jaggy':   (.91,3,-1, 0,-1, 0),
    'jerome':  (.88,3,-1, 1,-2, 1),
    'jackson': (.89,4,-1, 1,-1, 0),
    'jacques': (.90,4,-1, 1,-1, 1),
    'jupiter': (.88,4,-1, 1,-1, 1),
    'jasper':  (.88,5,-1, 1,-2, 2),
    'jragon':  (.90,4,-1, 0,-1,-1),
    'jracula': (.89,4,-1, 0,-2,-1),
    'juno':    (.88,4, 0, 0, 0, 0),
}
def fit(st):
    return FIT.get(st['id'], (1,0,0,0,0,0))

def fitted_head(b, draw, factor):
    # Scale everything built around the skull, including hats and hair. The
    # face painters run later, with the scene back at its normal scale.
    s, origin = b.s, b.hc
    size, offset, start = s.S, s.GT, len(s.tex)
    s.GT = offset + s.GR @ (origin * size * (1-factor))
    s.S *= factor
    draw(b)
    for i in range(start, len(s.tex)):
        groups, paint = s.tex[i]
        s.tex[i] = (groups, lambda P,N,f=paint: f(origin+(P-origin)/factor,N))
    s.S, s.GT = size, offset
    b.hl = lambda *v: origin + b.HR @ V(*v) * factor
    if b.st['id'] in ('jragon','jracula'): s.soft_chin = True

def head(b, mat, ears):
    s, hl, HR = b.s, b.hl, b.HR; h = b.st.get('hs', 1.0); M = b.m(mat); q = lambda x, y, z: hl(x * h, y * h, z * h); r = lambda *a: tuple(v * h for v in a); b.F = dict(hl=0, hollow=0, lip=0, gaunt=0)
    slim = of(b).get('head') == 'heart' or b.st['id'] == 'jracula'
    w = .90 if slim else 1.04 if b.st['id'] in ('jaggy','jackson','jragon','jacques','jupiter') else .97
    L = 15.6 if slim else 15.1 if b.st['id'] in ('jones','jasper','jupiter','jacques') else 16.1
    s.group(3.7)
    s.ell(M,q(-1,3.2,0),r(14.7,13.8,13.5),HR)
    s.ell(M,q(3.6,-3.5,0),r(10.9,9.6,11.6),HR)
    s.ell(M,q(7.8,-8.8,0),r(6.6,6.1,8.1*w),HR)
    for z in (-1,1):
        s.cone(M,q(.4,-7.5,8.1*w*z),q(8.2,3.35-L,3.1*w*z),3.45*h,3.0*h,k=3.5)
        s.ell(M,q(7.5,-2.6,z*7.15),r(5.2,4.4,4.5),HR,k=3.6)
    s.ell(M,q(9.4,3.2-L,0),r(4.45,3.2,5.1*w),HR,k=2.1)
    b.face_groups.append(s.g); b.nose_g = s.g; s.group(); s.cone(M, hl(-2, -10 * h, 0), b.tl(0, 21, 0), 4.8, 5.2)
    if ears:
        for z in (-1, 1): s.group(); s.ell(M, q(-.8, -3.0, z * 13.3), r(2.6, 3.6, 1.7), HR)
    if b.st['head']=='shaggy':
        s.group(.8)
        for z in (-1,1):
            s.chain(b.m('hair'),[q(14.8,-7.7,z*.8),q(14,-8.8,z*4.6),q(12.5,-11.6,z*6.5),q(10,-14,z*6.1)],[1.25,1.65,1.95,2.2])
        b.face_groups.append(s.g)
    return h
def nose(b, fr, put):
    if b.st.get('eyes') is None and b.st['id'] != 'jasper': return
    R = ramp(b); x, y, _ = fr(b.surf(1, -23 + of(b).get('lift', 11))); x, y = int(round(x)), int(round(y)); c = mix(R[0], (70, 26, 30) if R[0][0] >= R[0][1] else (10, 20, 24), .25)
    dx,dy = fit(b.st)[2:4]
    x += dx; y += dy
    for i, j in ((1, -1), (0, 0), (1, 0)) if scale(b) < 1.12 else ((1, -2), (2, -1), (0, 0), (1, 0), (2, 0)): put(x + i, y + j, c)
def eyes(b, fr, put):
    st, g, f = b.st, b.g, of(b); e = st['eyes']; col = hx(e.get('c', '#4a7c34')); D = (30, 20, 26); big = scale(b) >= 1.12; bc = hx(e.get('brow') or '#7c7e8a'); mad = max(g('angry'), e.get('mad', 0)); sad = g('angry') < 0
    pal = dict(D=D, W=(250, 246, 240), w=(206, 196, 204), c=col, d=mix(col, (16, 10, 24), .5), h=mix(col, (255, 255, 225), .42), P=(24, 16, 26))
    for side, yaw in enumerate((-23, 22)):
        X, Y, _ = fr(b.surf(yaw, -13 + f.get('lift', 11))); pat = (LARGE if big else EYES)[side]; w, h = len(pat[0]), len(pat); x0, y0 = int(round(X - w / 2)), int(round(Y - h / 2))
        if g('shut'):      # closed: one line, hanging a little in the middle
            n = w - 1 - side
            for i in range(n): put(x0 + i + (1 - side), y0 + h // 2 + (0 < i < n - 1), D)
        else:
            for j, row in enumerate(pat):
                for i, q in enumerate(row):
                    if q != '.': put(x0 + i, y0 + j, pal[q])
        n = max(w - 1, 5 - side) - (1 if big else 0); th = f.get('brow', 1) + big
        for i in range(n):
            t = i / (n - 1); u = t if side == 0 else 1 - t; dy = round((2.2 * u * mad - .4) * (1.3 if big else 1)) if mad > 0 else -int(1.6 * u + .3) if sad else int(u + .45)      # angry: down towards the nose. Hurt or afraid: up
            for q in range(th if u > .2 else max(1, th - 1)): put(x0 + i + (0 if side else 1), y0 - 2 - th + (th > 1 and not big) + dy + q, bc)
def mouth(b, fr, put, mo):
    """False = no face of this kind, or the grin of a vampire: that is drawn in cast.py"""
    st, g, f = b.st, b.g, of(b)
    if not f: return False
    R = ramp(b); big = scale(b) >= 1.12; L = st['lip'] if st.get('variant') and 'lip' in st else (112, 48, 46) if R[0][0] >= R[0][1] else (24, 40, 30); L = mix(L, (60, 16, 24), .3) if st['id'] != 'jragon' else (44, 8, 14) if R[0][0] >= R[0][1] else (6, 24, 12)
    x, y, _ = fr(b.hl(*st['mouthat'])) if 'mouthat' in st else fr(b.surf(st.get('myaw', 1), -37 + f.get('mouth', 0))); x, y = int(round(x)), int(round(y)); a, z = (-2, 4) if big else (-1, 3)
    dx,dy = fit(st)[4:]
    x += dx; y += dy
    if st['head'] in ('longhair','kinghead','shaggy'):
        a0,t = map(round,fr(b.surf(0,-13+f.get('lift',11)))[:2])
        if st['id']=='john':
            L = (37,16,17)
            for u,v in [(-4,7),(-3,6),(-2,6),(-1,6),(0,6),(1,7),(-3,10),(-2,10),(-1,10)]:
                put(a0+u,t+v,(79,50,37))
        else:
            for v,row in enumerate(['..xxxxx..','.xxxxxxx.','xx.....xx','xx.....xx','xx.....xx']):
                for u,p in enumerate(row):
                    if p=='x': put(a0+u-5,t+v+6,(72,46,31))
    if mo > .3 and not g('smug'):
        h = int(round((3 + mo * 2) * (1.25 if big else 1)))
        for j in range(h):
            for i in range(a - 1, z + 1):
                if not (j in (0, h - 1) and i in (a - 1, z)): put(x + i, y - 1 + j, (250, 246, 238) if j == 0 else (206, 86, 86) if j == h - 1 else (62, 20, 28))
    else:
        for i in range(a, z + (1 if g('smug') else 0)): put(x + i, y - (1 if g('smug') and i >= z - 1 else 0), L)
    if st.get('fangs'):
        for i in (a, z - 1): [put(x + i, y + (1 if mo <= .3 else 0) + q, (255, 252, 240)) for q in range(2 + big)]
    return True
