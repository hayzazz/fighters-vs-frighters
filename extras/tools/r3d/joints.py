"""Joint check over every frame of every human shape: which poses could no body take up?
usage: python3 extras/tools/r3d/joints.py [names]     prints every frame beyond the limits, with the joint and by how much"""
import os, sys, math; os.environ.setdefault('OMP_NUM_THREADS', '1'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
import numpy as np
import build3d as B, moves, cast, creatures
from core import V, norm
ang = lambda a, b: math.degrees(math.acos(max(-1, min(1, float(norm(a) @ norm(b))))))
def look(b, p):
    """-> [(joint, how far)]"""
    out = []; T, H = b.T, b.H
    for sd, nm in ((1, 'far'), (-1, 'near')):
        a, el, h, d = b.arm[sd]; u, f = T.T @ norm(el - a), T.T @ norm(h - el); fold = 180 - ang(u, f)
        if fold < 26: out.append((nm + ' elbow folded shut', round(fold)))
        if u[0] < -.55 and u[1] > -.50 and u[2] * sd < .62: out.append((nm + ' shoulder lifted behind the back', round(math.degrees(math.atan2(-u[0], -u[1])))))
        if u[2] * sd < -.32 and u[0] < .12: out.append((nm + ' upper arm through the body', round(float(u[2] * sd), 2)))
        v = T.T @ (h - a); e = T.T @ (el - (a + h) / 2); w = norm(v); nat = np.array([w[1] - .1, -w[0] - .18])
        if np.linalg.norm(e) > 1.5 and e[:2] @ nat < -.25 * np.linalg.norm(e) * np.linalg.norm(nat): out.append((nm + ' elbow the wrong way', 0))
        hip, kn, an, F = b.leg[sd]; t, s = H.T @ norm(kn - hip), H.T @ norm(an - kn); k = 180 - ang(t, s); l = norm(H.T @ (an - hip)); q = H.T @ (kn - (hip + an) / 2)
        if k < 24: out.append((nm + ' knee folded shut', round(k)))
        if k < 172 and np.linalg.norm(q) > 1.5 and q[:2] @ np.array([-l[1], l[0]]) < -.10 * np.linalg.norm(q): out.append((nm + ' knee the wrong way', round(k)))
        bk = math.degrees(math.atan2(-t[0], -t[1]))
        if bk > 64 and t[0] < 0: out.append((nm + ' thigh too far back', round(bk)))
        ft = H.T @ F[:, 0]; al = ang(ft, -s)
        if al < 38 or al > 172: out.append((nm + ' ankle', round(al)))
    tw = p.get('twist', 0) - p.get('hip', 0)
    if abs(tw) > 58: out.append(('waist twisted', round(tw)))
    hy = p.get('hy', b.st.get('hyaw', 29)) - p.get('twist', 0)
    if not -70 <= hy <= 88: out.append(('neck twisted', round(hy)))
    return out
def f(a):
    n, an, i, N = a; st = B.style_for(n, an, i); p = moves.get(st, an, i, N)
    try: b = cast.humanoid(st, p); return n, an, i, look(b, p)
    except Exception as e: return n, an, i, [('ERROR ' + repr(e)[:80], 0)]
if __name__ == '__main__':
    T = B.table(); J = [(n, r[0], i, r[1]) for n in (sys.argv[1:] or T) if n not in creatures.ALL for r in T[n]['rows'] for i in range(r[1])]
    with Pool(10) as p: R = p.map(f, J, 4)
    import collections; C = collections.Counter(q[0].replace('far ', '').replace('near ', '') for r in R for q in r[3]); print('frames', len(R), 'with something wrong', sum(1 for r in R if r[3])); [print('  ', v, k) for k, v in C.most_common()]
    G = {}
    for n, an, i, q in R:
        for k, v in q: G.setdefault((n, an), []).append(f'{i}:{k} {v}')
    for k, v in G.items(): print(*k, '|', '; '.join(v))
