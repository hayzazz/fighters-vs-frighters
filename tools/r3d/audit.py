"""Arm check over every frame of every humanoid: how many pixels of the near arm are covered by the head or body, and of a far arm that should be behind the body show in front of it.
usage: python3 audit.py [names]     (the shoulder itself is not counted: it may sit under a hood, beard or pad)"""
import sys, os
os.environ.setdefault('OMP_NUM_THREADS', '1')
from multiprocessing import Pool
import numpy as np
import build3d as B, moves, cast, creatures
def f(a):
    n, an, i, N = a; st = B.style_for(n, an, i); res = []
    for fix in (0, 1):
        keep = cast.layer
        if not fix: cast.layer = lambda b: None
        b = cast.humanoid(st, moves.get(st, an, i, N)); cast.layer = keep; W, H, ax, ay = B.canvas(st); s = b.s; D = lambda g: s.depth(set(g), W, H, ax, ay); Y, X = np.mgrid[0:H, 0:W]
        first = min([b.hand_g[q].start for q in b.hand_g] or [b.head_from]); near = [*range(b.arm_g[-1], first), *b.hand_g.get(-1, ())]; far = [*range(b.arm_g[1], b.arm_g[-1]), *b.hand_g.get(1, ())]; ar = st.get('ar', 4.7)
        def off(sd, r): q = s.pt(b.arm[sd][0]); return np.hypot(X + .5 - ax - q[0], ay - Y - .5 - q[1]) > r * s.S
        with np.errstate(invalid='ignore'):
            dn, df, hd, bd = D(near), D(far), D(range(b.head_from, b.head_to + 1)), D(range(1, b.arm_g[1])); res += [int(((dn > hd) & off(-1, ar * 1.6)).sum()), 0 if b.cross else int(((df < bd) & off(1, ar * 1.3)).sum())]
    U, L = b.ul; g = []      # how far the bones are stretched, and whether an elbow folds the wrong way (checked against the joint's natural direction)
    for sd in (1, -1):
        s_, el, h, d = b.arm[sd]; g.append(max(np.linalg.norm(el - s_) / U, np.linalg.norm(h - el) / L)); v = b.T.T @ (h - s_); e = b.T.T @ (el - (s_ + h) / 2); w = v / (np.linalg.norm(v) + 1e-6); nat = np.array([w[1] - .1, -w[0] - .18, 0]); g.append(1 if np.linalg.norm(e) > 1.5 and e[:2] @ nat[:2] < -.25 * np.linalg.norm(e) * np.linalg.norm(nat) else 0)
    return n, an, i, res + g
if __name__ == '__main__':
    T = B.table(); J = [(n, r[0], i, r[1]) for n in (sys.argv[1:] or T) if n not in creatures.ALL for r in T[n]['rows'] for i in range(r[1])]
    with Pool(2) as p: R = p.map(f, J, 4)
    print('frames', len(R)); bad = lambda k: sum(1 for *_, r in R if r[k] > 6)
    print('near arm hidden by the head  : before', bad(0), 'frames, now', bad(2)); print('far arm in front of the body : before', bad(1), 'frames, now', bad(3))
    print('longest bone stretch: x%.2f' % max(max(r[4], r[6]) for *_, r in R), '| elbows bending the wrong way:', sum(int(r[5] + r[7]) for *_, r in R))
    for n, an, i, r in R:
        if r[2] > 6 or r[3] > 6 or r[5] or r[7]: print(' ', n, an, i, r[2:])
