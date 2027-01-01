"""What everything is made of. Every colour of a model has a name (cast.Mats); here each name gets a surface: creased cloth, worn leather, fur, hair, steel, bone ... (the patterns themselves: pat() in sdf.cpp).
surfaces(scene, colours, name) is called for every picture just before it is painted (build3d.one)."""
import numpy as np
KIND = dict(cloth=1, soft=2, leather=3, metal=4, fur=5, flesh=6, bone=7, wood=8, hair=9, gold=10, hide=11, straw=12, scale=13, feather=14, wrap=15)
M = dict(
    cloth='pants top shirt sleeve robe robe2 kilt vest vest2 rag shirt2 sock trou hemm band obi stole apron linen sash tie scarf cloth cloth_ wrapk wrap_ hood bracer2',
    soft='coat cloak cape lapel hat hat2 lining cuff sack blank horse_',
    leather='boot boot2 belt bracer glove leather strap strap2 strapl grip pad wrist beltm bootm collar cover',
    metal='steel gunm iron iron_ silver kblade blade_ helm mail plate gaunt anchor rust copper clip_ chain_ hilt hilt_',
    gold='gold gold2 brass trim_ ankhg gilt trimm',
    bone='bone tooth claw claw_ horn horn2 spike beak hoof fang mask mask_',
    wood='wood wood_ shaft stem plank bow twig',
    hair='hair hair2 hair_ beard tache mane stub hairm',
    fur='fur', straw='straw', hide='wing wing2 fin fin2 tent sucker')
KINDS = {n: k for k, v in M.items() for n in v.split()}
AMP = dict(cloth=.9, soft=.85, leather=.8, metal=.75, gold=.6, bone=.55, wood=.8, hair=.85, fur=1., straw=.9, hide=.7, flesh=.8, scale=.8, feather=.8, wrap=.7)
# the skin of whoever is not a living human being, and anything that is not what its name says
OWN = {
    'zombie zombie_runner zombie_thrower zombie_boss mutant oldcoffin': dict(skin='flesh'), 'stalker': dict(skin='flesh', top='straw'),
    'mummy mummy_grabber': dict(skin='wrap', top='wrap', pants='wrap', boot='wrap', rag='wrap'), 'pharaoh pharaoh_boss': dict(skin='wrap'),
    'skeleton skeleton_archer': dict(skin='bone'), 'reaper': dict(skin='bone', robe='soft', robe2='soft'), 'shinigami': dict(robe='soft', robe2='soft', kimono='cloth', lining_='cloth'), 'gargoyle': dict(rock='bone', horn_='bone'), 'murderer': dict(robe='soft', wood_='wood', belt='leather', grip_='wrap', sk_='flesh'),
    'werewolf werewolf_boss halfwolf dog wolf wolf_v jaggy_ww': dict(skin='fur', belly='fur', ear='fur', tip='fur', mane='fur', armf='fur', chest='fur', paw='fur'), 'bat bat_boss': dict(skin='fur', belly='fur'),
    'imp demon_trident': dict(skin='hide', belly='hide'), 'hellhound': dict(skin='hide'), 'dragon_boss': dict(skin='scale', belly='hide'), 'horror': dict(skin='hide', belly='hide'),
    'crow': dict(skin='feather', fe='feather', fe2='feather'), 'ghost': dict(rag='soft'), 'frank frankhand': dict(hand1='flesh', hand2='flesh', skin='flesh'), 'jack': dict(skin='wood'),
    'jackson_ride': dict(horse='fur', hoof='bone'), 'thrall vampire vampire_boss': dict(), 'abyss_boss': dict(),
}
OWN = {n: v for k, v in OWN.items() for n in k.split()}
def surfaces(sc, mats, name, z=1.0, amp=1.0):
    kind, a = np.zeros(128, np.float32), np.zeros(128, np.float32); own = OWN.get(name, OWN.get(name[:-2] if name.endswith('_v') else name, {}))
    for i, m in enumerate(mats):
        k = own.get(m.get('n'), KINDS.get(m.get('n')))
        if k and not m.get('flat'): kind[i], a[i] = KIND[k], AMP[k] * amp * m.get('fin', 1)
    sc.surf = (kind, a, z)
# ------------------------------------------------------------------------------------------------ the shared body: seams, creases, laces, fingers
import math
from core import V, norm
import detail as D
curve, over, limb = D.curve, D.over, D.limb
def pair(u, y, pts, w, dark=-1, lift=.8):
    """a crease: a dark line with the light catching the cloth just above it"""
    return over(curve(u, y, pts, w, dark), curve(u - lift, y, pts, w * .9, -5))
def soft(v):      # a pattern of lines, one step quieter
    return np.where(v == -2, -1, np.where(v == -1, -4, np.where(v == -3, -5, v)))
def sleeve(b, sd):
    """creases in the crook of the elbow and under the shoulder, the seam where the sleeve is sewn on"""
    a, el, h, up, d, A, B = D.armframe(b, sd); L1, L2 = np.linalg.norm(el - a), np.linalg.norm(h - el); R_ = b.st.get('ar', 4.7) * 1.15; w = .34 / b.k + .20; bend = 1 - max(0, float(up @ d)); K = .5 + .5 * min(1, bend * 1.6)
    def f(P, N):
        u, y = A(P); hi = u < L1; v = y / R_
        p1 = over(np.where(np.abs(u - L1 * .10) < .30, -4, 0), pair(u, y, [(L1 * .98, 1.3 * R_), (L1 * .86, .5 * R_), (L1 * .74, -.25 * R_)], w * 1.25 * K), pair(u, y, [(L1 * .86, 1.35 * R_), (L1 * .72, .8 * R_), (L1 * .60, .35 * R_)], w * K), curve(u, y, [(L1 * .97, -.2 * R_), (L1 * .88, -.75 * R_), (L1 * .90, -1.3 * R_)], w * .9, -4),
                  curve(u, y, [(L1 * .20, 1.3 * R_), (L1 * .34, .75 * R_), (L1 * .50, .45 * R_)], w, -4), curve(u, y, [(L1 * .22, -1.2 * R_), (L1 * .40, -.7 * R_)], w * .9, -4))
        u, y = B(P); p2 = over(pair(u, y, [(L2 * .04, 1.25 * R_), (L2 * .18, .55 * R_), (L2 * .30, -.15 * R_)], w * 1.15 * K), curve(u, y, [(L2 * .20, 1.3 * R_), (L2 * .36, .7 * R_), (L2 * .52, .25 * R_)], w, -4), curve(u, y, [(L2 * .10, -.4 * R_), (L2 * .26, -.8 * R_)], w, -4), curve(u, y, [(L2 * .80, .9 * R_), (L2 * .70, .2 * R_), (L2 * .76, -.5 * R_)], w * .9, -4))
        return np.where(hi, p1, p2)
    return f
def trouser(b, sd):
    """a knee that has been knelt on, creases behind it and at the hip, the cloth bunched up on the boot"""
    hip, kn, an, F = b.leg[sd]; Q = b.H @ V(1, 0, 0); A, B = limb(b, hip, kn, Q), limb(b, kn, an, Q); L1, L2 = np.linalg.norm(kn - hip), np.linalg.norm(an - kn); R_ = b.st.get('lr', 6.0); w = .34 / b.k + .22
    def f(P, N):
        u, y = A(P); hi = u < L1
        p1 = over(curve(u, y, [(L1 * .16, 1.1 * R_), (L1 * .30, .5 * R_), (L1 * .36, -.2 * R_)], w, -4), curve(u, y, [(L1 * .34, 1.2 * R_), (L1 * .50, .7 * R_)], w, -4), pair(u, y, [(L1 * .99, -1.2 * R_), (L1 * .90, -.5 * R_), (L1 * .84, .15 * R_)], w * 1.1), curve(u, y, [(L1 * .84, -1.2 * R_), (L1 * .74, -.6 * R_)], w, -4),
                  np.where(np.hypot((u - L1 * .97) / 2.6, (y - .5 * R_) / 2.4) < 1, -5, 0))
        u, y = B(P); p2 = over(pair(u, y, [(L2 * .10, -1.1 * R_), (L2 * .18, -.4 * R_), (L2 * .14, .3 * R_)], w), curve(u, y, [(L2 * .30, .9 * R_), (L2 * .24, .2 * R_), (L2 * .34, -.5 * R_)], w * 1.1, -4), np.where((u < 2.4) & (np.abs(y - .5 * R_) < 2.2), -5, 0))
        return np.where(hi, p1, p2)
    return f
def boot(b, sd, kind):
    """laces or straps up the front, wrinkles over the ankle, a toe cap, a stitched welt, a heel"""
    hip, kn, an, F = b.leg[sd]; ld = norm(kn - an); Lb = np.linalg.norm(kn - an); B = limb(b, an, kn, F @ V(1, 0, 0)); w = .34 / b.k + .20
    def f(P, N):
        u, y = B(P); y = y - 3.0; q = (P - an) @ F; x, up, z = q.T; shaft = up > .8; zz = z * (1 if sd > 0 else -1)
        lace = np.where((np.abs(y) < 2.2) & (np.abs(np.mod(u * .55 + np.abs(y) * .45, 1.55) - .78) < .24), -3 if kind == 'lace' else 0, np.where(np.abs(np.abs(y) - 2.5) < .24, -1, 0)) if kind == 'lace' else np.where(np.abs(np.mod(u, 4.2) - 1.4) < .75, np.where(np.abs(np.mod(u, 4.2) - 1.4) > .5, -1, -5), 0) if kind == 'strap' else 0 * u
        s_ = over(pair(u, y, [(1.4, -10), (2.4, -6), (1.7, -2.6)], w), curve(u, y, [(3.6, -11), (4.2, -7), (3.4, -4)], w, -4), np.where((u > Lb * .62 * .84), -4, 0), lace)
        cap = np.abs(x - 7.6 - .16 * z * z * .2) < .5; foot = over(np.where(cap & (up < -.6), -1, 0), np.where((x > 8.0) & (up > -2.4), -5, 0), np.where(np.abs(up + 4.0 + .02 * x) < .48, -1, 0), np.where((x < -2.2) & (np.abs(x + 2.6 - (up + 3) * .25) < .45), -1, 0), pair(-up, z, [(.2, -9), (1.0, 0), (.2, 9)], w) if False else 0 * u,
                                                                                          np.where((x > 1.2) & (x < 6.4) & (np.abs(z) < 1.5) & (np.abs(np.mod(x, 1.9) - .95) < .28), -3, 0) if kind == 'lace' else 0 * u)
        return np.where(shaft, s_, foot)
    return f
def fingers(b, sd):
    """the gaps between the fingers and the light on the knuckles"""
    I = b.hinfo.get(sd)
    if not I: return None
    c, d, ax, R, q_, g = I; k = 1.95 * q_
    def f(P, N): q = P - c; t = (q @ ax) / k; gap = np.abs(np.mod(t + .5, 1) - .5) < .20 / min(1.4, b.k); fw = q @ d; return np.where(gap & (np.abs(t) < 1.5), -1, np.where((np.abs(fw - 3.0 * q_) < .55) & (N @ R[:, 1] > .2), -5, 0))
    return (g,), f
def drape(b, gs, mid=None):
    """long cloth: folds that start at the hip and open towards the hem, darker where they turn in. Fixed to the angle round the body, so they swing with it"""
    p, H = b.pel, b.H; T = b.T; sh = b.st.get('bulk', 1.0) ** .6
    def f(P, N):
        q = (P - p) @ H; x, y, z = q.T; a = np.arctan2(z, x + 2.0) * 9.5 * sh; lo = np.clip((6 - y) / 22, 0, 1); w = a + 1.1 * np.sin(y * .10 + 1.3) + y * .07; i = np.floor(w / 4.3); f_ = np.mod(w / 4.3, 1); r = np.mod(np.sin(i * 12.9898 + 4.1) * 43758.5, 1); st = 1 - lo * 1.25 < r * .9 + .12      # (every fold starts at a height of its own)
        wd = .10 + .10 * lo; return np.where(st & (np.abs(f_ - .5) < wd), -1, np.where(st & (f_ > .5 + wd) & (f_ < .5 + wd + .20), -5, np.where(st & (f_ < .5 - wd) & (f_ > .5 - wd - .16), -4, 0)))
    b.s.tex.insert(0, (tuple(gs), f))
def pockets(b, gs, y0=-7.5):
    """a flap pocket on each front panel of a long coat, a line of stitching inside the hem"""
    p, H = b.pel, b.H; L = [0]
    def f(P, N):
        q = (P - p) @ H; x, y, z = q.T; az = np.abs(z); flap = (np.abs(y - y0 - .10 * (az - 7)) < 1.25) & (az > 4.6) & (az < 9.8); e = flap & ((y - y0 - .10 * (az - 7) < -.75) | (az < 5.0) | (az > 9.4)); return np.where(e, -2, np.where(flap, -5, 0))
    b.s.tex.append((tuple(gs), f))
def mat(b, name, ramp):
    if name not in b.mats.i: b.mats.i[name] = len(b.mats.l); b.mats.l.append(dict(ramp=list(ramp), c=ramp[2], n=name))
    return b.mats.i[name]
RAW = ('#3c0c14', '#5e1620', '#862430', '#a43a40', '#c25a58')
def rotten(b):
    """the walking dead: trousers through at the knees, open sores, skin torn from the forearm"""
    m = b.m; sk = m('skin'); raw = mat(b, 'raw_', RAW); w = .5
    for sd in (-1, 1):
        hip, kn, an, F = b.leg[sd]; Q = b.H @ V(1, 0, 0); A, B = limb(b, hip, kn, Q), limb(b, kn, an, Q); L1 = np.linalg.norm(kn - hip); R_ = b.st.get('lr', 6.0); up = norm(kn - hip); z0 = (1.0, -1.6)[sd > 0]
        def leg(P, N, A=A, B=B, L1=L1, kn=kn, up=up, z0=z0, sd=sd):
            u, y = A(P); t, y2 = B(P); hi = (P - kn) @ up < 0; u = np.where(hi, u - L1, t); y = np.where(hi, y, y2); r = np.hypot((u - z0) / 3.4, (y - .35 * R_) / 3.6) + .10 * np.sin(y * 1.9 + sd)
            return np.where(r < .95, sk, np.where(r < 1.18, -1, 0))
        b.s.tex.append(((b.leg_g[sd],), leg))
        a, el, h, u_, d, A2, B2 = D.armframe(b, sd); L2 = np.linalg.norm(h - el); ar = b.st.get('ar', 4.7)
        def arm(P, N, B2=B2, L2=L2, ar=ar, sd=sd, el=el, d=d):
            u, y = B2(P); on = (P - el) @ d > 0; r = np.hypot((u - L2 * .42) / 3.0, (y + (.15 if sd < 0 else -.3) * ar) / 1.5) + .14 * np.sin(u * 2.6 + sd * 2); return np.where(on & (r < 1.15), raw, 0) * (sd < 0) if __import__('hd').CLEAN else np.where(on & (r < .80), raw, np.where(on & (r < 1.18), -1, 0))
        b.s.tex.append(((b.arm_g[sd],), arm))
def body(b):
    """called for every human shape once it stands (cast.humanoid)"""
    s, m, st = b.s, b.m, b.st; n = {i: k for k, i in b.mats.i.items()}; off = set(st.get('nofinish', ())); front = []; own = OWN.get(st.get('id'), {})
    if st.get('bones') or 'all' in off: return
    kind = lambda nm: own.get(nm, KINDS.get(nm)); parts = {}
    for a in s.P: parts.setdefault(int(a[1]), []).append((int(a[0]), n.get(int(a[2]))))
    if 'legs' not in off:
        for sd in (-1, 1):
            g = b.leg_g[sd]
            if kind(st.get('legmat', 'pants')) == 'cloth' or st.get('id', '')[:4] in ('jone',): front.append(((g,), trouser(b, sd)))
            if not st.get('paws') and kind('boot') == 'leather': front.append(((g + 1,), boot(b, sd, st.get('bootkind', 'plain'))))
    if 'arms' not in off:
        for sd in (-1, 1):
            g = b.arm_g[sd]; mt = st.get('sleeve', 'top')
            if kind(mt) in ('cloth', 'soft', 'leather'): front.append(((g,), sleeve(b, sd)))
            elif mt == 'skin' and not st.get('muscarm') and not st.get('giantarm') and kind('skin') in (None, 'flesh', 'hide'): L = D.armlines(b, sd); front.append(((g,), lambda P, N, L=L: soft(L(P, N))))
    if 'hands' not in off:
        for sd in (-1, 1):
            q = fingers(b, sd)
            if q: front.append(q)
        for gs, c, ax, d, w, mt in getattr(b, 'fingap', ()):      # the gaps between the fingers of a closed hand: a colour of their own, two shades down
            r = b.mats.l[m(mt)]; r = r['ramp'] if 'ramp' in r else ['#%02x%02x%02x' % tuple(int(v) for v in q) for q in __import__('core').shade_ramp(r['c'])]; gm = mat(b, 'gap' + mt, [r[0], r[0], r[1], r[1], r[2]]); front.append((gs, lambda P, N, c=c, ax=ax, d=d, w=w, gm=gm: (lambda q: (lambda t, f: np.where((f > 0) & (np.abs(t) < 1.3) & (np.abs(np.mod(t + .5, 1) - .5) < .29), gm, 0))((q @ ax) / w, q @ d))(P - c)))
    s.tex[:0] = front
    if st.get('id') in ('zombie', 'zombie_runner', 'pirate'): rotten(b)
    long_ = [g for g, v in parts.items() if g not in b.wingset and all(t == 3 for t, _ in v) and len(v) in (4, 252, 96) or g not in b.wingset and len(v) > 30 and all(t == 3 for t, _ in v) and kind(v[0][1]) in ('cloth', 'soft')]; long_ = [g for g in long_ if kind(parts[g][0][1]) in ('cloth', 'soft') and g < b.head_from]
    if long_ and 'drape' not in off: drape(b, long_)
    if st.get('pockets') and long_: pockets(b, [g for g in long_ if len(parts[g]) in (4, 96)], st['pockets'])
