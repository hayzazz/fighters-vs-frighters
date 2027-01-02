"""The moves of the Fighters for the Blender models. All their poses exist already, as tables for the older figures (moves.py, guard.py, leaps.py ...): this file works out where every joint is in them
and writes that down, heroes3d.py puts the new model on those joints. So every row keeps its number of pictures, its timing and its reach.
    python3 extras/tools/r3d/heropose.py <file.json> john        (bosspix.py does it by itself before it draws)
A pose: pel chest hips head (the turns as 3 x 3, z towards us), near and far arm = shoulder, elbow, wrist, near and far leg = hip, knee, ankle, tilt of the foot, seg = the blade."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
SUB = 12      # poses between two pictures, for the blurs
Z = np.diag([1., 1, -1]); R3 = lambda v: [round(float(x), 2) for x in v]; R9 = lambda M: [[round(float(x), 4) for x in q] for q in Z @ np.asarray(M, float) @ Z]; P = lambda v: R3(np.asarray(v, float) * (1, 1, -1))

X = 'anchor av ngren nstar pray open holy fl off box zn zf jbolt bfire mfire flash gn gf edge lap planted horse nostraw pipe gleam gdrop push soot tk stab gl stage'.split()      # what else a model has to know: what he holds, what burns, what shines
def plain(v): return v if isinstance(v, str) else [plain(q) for q in v] if isinstance(v, (tuple, list, np.ndarray)) else round(float(v), 2)
def pose(name, a, i, n):
    import build3d as B, cast, moves
    W_ = []; old = cast.Body.weapon      # everything he holds, carries on his back or has dropped
    def rec(b, wt, c, v): W_.append((wt, np.array(c, float), np.asarray(v, float) / np.linalg.norm(v))); return old(b, wt, c, v)
    cast.Body.weapon = rec
    try: st = B.style_for(name, a, int(i)); p = moves.get(st, a, i, n); b = cast.humanoid(st, p)
    finally: cast.Body.weapon = old
    s = b.s; o = np.asarray(b.hl(0, 0, 0), float); head = np.stack([np.asarray(b.hl(*e), float) - o for e in np.eye(3)], 1); k = float(s.S)
    tilt = lambda F: round(float(np.degrees(np.arctan2(F[1, 0], np.hypot(F[0, 0], F[2, 0])))), 1)
    arm = lambda sd: [P(np.asarray(q, float) * k) for q in b.arm[sd][:3]]; leg = lambda sd: [P(np.asarray(q, float) * k) for q in b.leg[sd][:3]] + [tilt(np.asarray(b.leg[sd][3], float))]
    w = p.get('weapon', st.get('weapon')); d = p.get('drop')
    x = {q: plain(p[q]) for q in X if p.get(q) is not None}; x['near'] = p.get('near', st.get('near')) or ''; x['dropped'] = p.get('dropped') or ''; x['soot'] = int(bool(st.get('soot')))
    return dict(x=x, weap=[[q, P(c * k), P(v)] for q, c, v in W_], root=R9(s.GR), at=P(s.GT), pel=P(np.asarray(b.pel, float) * k), chest=R9(b.T), hips=R9(b.H), head=R9(head), hc=P(o * k), near=arm(-1), far=arm(1), nleg=leg(-1), fleg=leg(1), seg=[P(np.asarray(q, float) * k) for q in b.segs[0][:2]] if b.segs else None, lean=round(float(p.get('lean', 0)), 1),
                two=int(bool(p.get('two')) and bool(w)), weapon=w, drop=[*P(d[:3]), *P(d[3:])] if d and p.get('dropped') else None, mouth=round(float(p.get('mouth', 0)), 2), angry=int(p.get('angry', 0) > .5), blaze=int(p.get('blaze', 0) > .5), loaded=int(p.get('loaded', 0) > .5), shut=int(p.get('shut', 0) > .5), lag=round(float(p.get('lag', 0)), 1), lift=round(float(p.get('lift', 0)), 1), hit=int(p.get('hit', 0) or 0), rot=int('rot' in p or bool(p.get('flip')) and a == 'flip'))
def one(j): return '%s %d' % (j[1], j[2]), pose(j[0], j[1], j[2] / SUB, j[3])
def bake(name, rows, fine):
    """fine = the rows that leave a blur: there also the poses between the pictures before and during it"""
    from multiprocessing import Pool
    near = lambda a, q: any((t[0] - 1) * SUB <= q <= t[1] * SUB for t in (lambda T: T if isinstance(T, list) else [T])(fine[a])) if a in fine else False
    with Pool(8) as p: return dict(p.map(one, [(name, a, q, n) for a, n in rows for q in range(0, (n - 1) * SUB + 1) if q % SUB == 0 or near(a, q)], chunksize=6))
def stamp(name):
    """the same as last time, as long as nothing in the tables has changed"""
    import hashlib
    from fighterrows import FROWS, FTRAIL
    h = hashlib.md5(repr((name, FROWS[name], FTRAIL.get(name))).encode()); [h.update(open(os.path.join(HERE, f), 'rb').read()) for f in sorted(os.listdir(HERE)) if f.endswith('.py') and f[:-3] in ('heropose', 'moves', 'guard', 'leaps', 'poses', 'attacks', 'cast', 'core', 'joints', 'newcast', 'newcast2', 'grabs', 'build3d', 'styles', 'jerome', 'juno', 'jracula', 'enrage')]; return h.hexdigest()
if __name__ == '__main__':
    from fighterrows import FROWS, FTRAIL
    f, n = sys.argv[1:3]; k = stamp(n)
    if not (os.path.exists(f) and json.load(open(f)).get('stamp') == k): json.dump(dict(bake(n, [r[:2] for r in FROWS[n]], FTRAIL.get(n, {})), stamp=k), open(f, 'w'))
