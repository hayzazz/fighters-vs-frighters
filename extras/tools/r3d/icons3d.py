"""The icons of all perks, stat upgrades and skills as 3D models, rendered by Blender. iconpix.py starts this file and turns the renders into pixel art.
    blender -b --factory-startup -P extras/tools/r3d/icons3d.py -- <folder for the renders> <colours.json> blade mastery ...
1 unit = 1 pixel of the finished icon, x to the right, y up, z towards the camera, (0, 0) = the middle of the tile. A prop stands upright round (0, 0) and is about 50 tall;
P(prop, x, y, size, turn, yaw, pitch, z, ...) puts it into the picture. A colour with a star ('orange*') glows: it is not shaded by the lamp."""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

SIZE, SS = 64, 6                      # the icon in pixels, rendered SS times as large
STACK = [Matrix.Identity(4)]
MATS = []                             # names of the colours in use, number = pass index
IDS = [0]
LOCK = [False]
sin = lambda a: math.sin(math.radians(a))
cos = lambda a: math.cos(math.radians(a))

# ------------------------------------------------------------------------------------------------ placing things
def turn(rz=0, ry=0, rx=0): return Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(rx), 4, 'X')
def P(fn, x=0, y=0, s=1.0, rz=0, ry=0, rx=0, z=0, **kw):
    STACK.append(STACK[-1] @ Matrix.Translation((x, y, z)) @ turn(rz, ry, rx) @ Matrix.Scale(s, 4)); fn(**kw); STACK.pop()
def mirrored(fn, **kw): STACK.append(STACK[-1] @ Matrix.Scale(-1, 4, (1, 0, 0))); fn(**kw); STACK.pop()
def one(fn, *a, **kw):
    """several pieces that count as one: no line between them"""
    IDS[0] += 1; LOCK[0] = True; fn(*a, **kw); LOCK[0] = False

def material(name):
    if name not in MATS:
        MATS.append(name); m = bpy.data.materials.new(name); m.pass_index = len(MATS); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        h = COL[name.rstrip('*')]; rgb = [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)]; b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = .5
        if name.endswith('*'): b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = .8
    return bpy.data.materials[name]
def mesh(m, verts, faces, smooth=True):
    me = bpy.data.meshes.new('m'); me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces]); me.update()
    import bmesh
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); me.materials.append(material(m)); o = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(o); o.matrix_world = STACK[-1].copy()
    if not LOCK[0]: IDS[0] += 1
    o.pass_index = IDS[0]; return o

# ------------------------------------------------------------------------------------------------ solid shapes
def ball(m, c, r, rz=0, ry=0, rx=0, n=28):
    r = (r, r, r) if isinstance(r, (int, float)) else r; M = Matrix.Translation(v3(c)) @ turn(rz, ry, rx); V, F = [], []
    for i in range(n // 2 + 1):
        for j in range(n): t, p = math.pi * i / (n // 2), 2 * math.pi * j / n; V.append(M @ Vector((r[0] * math.sin(t) * math.cos(p), r[1] * math.cos(t), r[2] * math.sin(t) * math.sin(p))))
    for i in range(n // 2):
        for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    return mesh(m, V, F)
def v3(p): return Vector((p[0], p[1], p[2] if len(p) > 2 else 0))
def box(m, c, h, rz=0, ry=0, rx=0, bev=.8):
    o = mesh(m, *_cube(h), smooth=False); o.matrix_world = o.matrix_world @ Matrix.Translation(v3(c)) @ turn(rz, ry, rx)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(h) * .9); b.segments = 2
    return o
def _cube(h): x, y, z = h; return [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def tube(m, pts, r, soft=True, round_=True, n=16, closed=False):
    """a round limb through the points; r = one thickness, or one for every point"""
    p = [v3(q) for q in pts]; R = list(r) if isinstance(r, (list, tuple)) else [r] * len(p)
    if soft and len(p) > 2: p, R = _smooth(p, R, closed)
    k = len(p); V, F = [], []; up = None
    def ring(c, d, r, up):
        a = (up - d * up.dot(d)).normalized(); b = d.cross(a); V.extend(c + (a * math.cos(t) + b * math.sin(t)) * r for t in (2 * math.pi * j / n for j in range(n))); return a
    dirs = [((p[(i + 1) % k] if closed else p[min(k - 1, i + 1)]) - (p[i - 1] if closed else p[max(0, i - 1)])).normalized() for i in range(k)]
    up = Vector((0, 0, 1)) if abs(dirs[0].z) < .9 else Vector((0, 1, 0)); rings = 0
    if round_ and not closed:
        for a in (85, 60, 30): up = ring(p[0] - dirs[0] * R[0] * sin(a), dirs[0], R[0] * cos(a), up); rings += 1
    for c, d, r_ in zip(p, dirs, R): up = ring(c, d, r_, up); rings += 1
    if round_ and not closed:
        for a in (30, 60, 85): up = ring(p[-1] + dirs[-1] * R[-1] * sin(a), dirs[-1], R[-1] * cos(a), up); rings += 1
    for i in range(rings if closed else rings - 1):
        for j in range(n): a, b = i * n, (i + 1) % rings * n; F.append((a + j, a + (j + 1) % n, b + (j + 1) % n, b + j))
    if not closed: F += [tuple(range(n)), tuple((rings - 1) * n + j for j in range(n))]
    return mesh(m, V, F)
def _smooth(p, R, closed, q=6):
    k = len(p); P_, R_ = [], []
    for i in range(k if closed else k - 1):
        a, b, c, d = (p[(i + j) % k] for j in (-1, 0, 1, 2)) if closed else (p[max(0, i - 1)], p[i], p[i + 1], p[min(k - 1, i + 2)])
        for t in (j / q for j in range(q)): P_.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); R_.append(R[i] + (R[(i + 1) % k] - R[i]) * t)
    return (P_, R_) if closed else (P_ + [p[-1]], R_ + [R[-1]])
def cyl(m, a, b, r, r2=None, n=28):
    """a straight round bar with flat ends"""
    a, b = v3(a), v3(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); r2 = r if r2 is None else r2; e = min(.6, (b - a).length / 4); V, F = [], []
    for c, q in ((a, max(.05, r - e)), (a + d * e, r), (b - d * e, r2), (b, max(.05, r2 - e))): V += [c + (u * math.cos(t) + w * math.sin(t)) * q for t in (2 * math.pi * j / n for j in range(n))]
    for i in range(3):
        for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    o = mesh(m, V, F + [tuple(range(n)), tuple(3 * n + j for j in range(n))]); o.data.polygons.foreach_set('use_smooth', [len(p.vertices) == 4 for p in o.data.polygons]); return o
def torus(m, c, R, r, a0=0, a1=360, rz=0, ry=0, rx=0, sx=1, r1=None):
    """a ring, or a piece of one from a0 to a1 degrees (0 = right, 90 = up)"""
    n = 40; full = a1 - a0 >= 360; M = Matrix.Translation(v3(c)) @ turn(rz, ry, rx); k = n if full else n + 1
    return tube(m, [M @ Vector((R * sx * cos(a0 + (a1 - a0) * i / n), R * sin(a0 + (a1 - a0) * i / n), 0)) for i in range(k)], r if r1 is None else [r + (r1 - r) * i / n for i in range(k)], soft=False, closed=full)
def lathe(m, prof, n=32, soft=True):
    """turned round the y axis: prof = (radius, y) from bottom to top"""
    V = [(max(.02, r) * math.cos(t), y, max(.02, r) * math.sin(t)) for r, y in prof for t in (2 * math.pi * j / n for j in range(n))]; k = len(prof)
    return mesh(m, V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple(range(n)), tuple((k - 1) * n + j for j in range(n))], soft)

# ---- solids from an outline: round = a cushion, ridge = a blade or a cut stone, flat = a plate with a bevelled edge
def sm(pts, q=7):
    """a smooth closed outline; a point with a third value is a sharp corner"""
    p = [np.array(a[:2], float) for a in pts]; k = len(p); sharp = [len(a) > 2 for a in pts]; out = []
    for i in range(k):
        b, c = p[i], p[(i + 1) % k]; a = 2 * b - c if sharp[i] else p[i - 1]; d = 2 * c - b if sharp[(i + 1) % k] else p[(i + 2) % k]
        for t in (j / q for j in range(q)): out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out
def _inflate(m, poly, kind, h, R, z, cell):
    p = np.array(poly, float); a, b = p, np.roll(p, -1, 0); lo, hi = p.min(0) - cell, p.max(0) + cell; cell = max(cell, (hi - lo).max() / 150); nx, ny = np.ceil((hi - lo) / cell).astype(int) + 1
    G = np.stack(np.meshgrid(lo[0] + np.arange(nx) * cell, lo[1] + np.arange(ny) * cell, indexing='ij'), -1).reshape(-1, 2); d = b - a; L = (d * d).sum(1) + 1e-9
    t = np.clip(((G[:, None] - a) * d).sum(-1) / L, 0, 1); near = a + t[..., None] * d; D = np.hypot(*np.moveaxis(G[:, None] - near, -1, 0)); i = D.argmin(1); D_ = D[np.arange(len(G)), i]; near = near[np.arange(len(G)), i]
    c = ((a[:, 1] > G[:, 1:2]) != (b[:, 1] > G[:, 1:2])); x = a[:, 0] + (G[:, 1:2] - a[:, 1]) * d[:, 0] / np.where(d[:, 1] == 0, 1e-9, d[:, 1]); ins = ((c & (G[:, :1] < x)).sum(1) % 2).astype(bool)
    idx = np.arange(nx * ny).reshape(nx, ny); Q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); Q = Q[(ins[Q].sum(1) >= 2)]; used = np.unique(Q); new = np.full(nx * ny, -1); new[used] = np.arange(len(used)); Q = new[Q]
    XY = np.where(ins[used][:, None], G[used], near[used]); e = np.where(ins[used], D_[used], 0)
    Z = {'round': h * np.sqrt(np.clip(1 - (1 - np.minimum(e, R) / R) ** 2, 0, 1)), 'ridge': h * np.minimum(e, R) / R, 'flat': h - .9 + np.minimum(e, .9)}[kind]
    k = len(used); V = np.concatenate([np.c_[XY, z + Z], np.c_[XY, z - Z]]); F = [tuple(q) for q in Q] + [tuple(k + q[::-1]) for q in Q]
    E = {}
    for q in Q:
        for u, v in zip(q, np.roll(q, -1)): E[(min(u, v), max(u, v))] = E.get((min(u, v), max(u, v)), 0) + 1
    if kind == 'flat': F += [(u, v, v + k, u + k) for (u, v), c_ in E.items() if c_ == 1]
    return mesh(m, V, F, smooth=kind == 'round')
def puff(m, poly, h=5, R=None, z=0, cell=.45): return _inflate(m, poly, 'round', h, R or h * 1.3, z, cell)
def ridge(m, poly, h=3, R=5, z=0, cell=.4): return _inflate(m, poly, 'ridge', h, R, z, cell)
def plate(m, poly, h=1.6, z=0, cell=.45): return _inflate(m, poly, 'flat', h, 1, z, cell)
def crescent(r, w, a0, a1, n=26):
    """a sickle: w = how wide it is in the middle"""
    A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; return [(r * cos(a), r * sin(a)) for a in A] + [((r - w * math.sin(math.pi * i / n)) * cos(a), (r - w * math.sin(math.pi * i / n)) * sin(a)) for i, a in list(enumerate(A))[-2:0:-1]]
def star(n, r, r2, a0=90, jag=0): return [((r if k % 2 == 0 else r2) * (1 - jag * (k % 4 == 2)) * cos(a0 + 180 * k / n), (r if k % 2 == 0 else r2) * (1 - jag * (k % 4 == 2)) * sin(a0 + 180 * k / n)) for k in range(2 * n)]
def rrect(w, h, r, n=6): return [(sx * (w - r) + r * cos(a), sy * (h - r) + r * sin(a)) for sx, sy, b in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in (b + 90 * i / n for i in range(n + 1))]

# ------------------------------------------------------------------------------------------------ weapons
def sword(b='steel', h='gold', g='wood', w=4.8):
    ridge(b, [(-w, -11), (-w * .88, 19), (0, 28), (w * .88, 19), (w, -11)], 2.4, w); tube(h, [(-11, -10, 0), (-6, -12, 0), (0, -12, 0), (6, -12, 0), (11, -10, 0)], [2.6, 2, 2.4, 2, 2.6]); cyl(g, (0, -13), (0, -24), 2.3)
    for y in (-16, -20): torus('black', (0, y), 2.2, .6, rx=90)
    ball(h, (0, -25.5), 3.5); ball('red', (0, -12, 2.4), 1.7)
def rapier(b='steel'):
    ridge(b, [(-1.9, -10), (-1.3, 20), (0, 29), (1.3, 20), (1.9, -10)], 1.5, 2); lathe('gold', [(1, -9), (4, -9.4), (7.4, -11.5), (8.4, -14), (7.2, -14.4), (4, -12)]); torus('gold', (0, -17), 7, 1.1, 20, 215); cyl('crimson', (0, -13), (0, -24), 2); ball('gold', (0, -25.5), 3); tube('gold', [(-11, -11, 0), (11, -11, 0)], 1.3)
def arrow(tip='steel', fl='crimson', sh='wood'):
    cyl(sh, (0, -24), (0, 16), 1.5); ridge(tip, [(0, 27), (-5.4, 13), (0, 16), (5.4, 13)], 2.4, 3)
    for s in (-1, 1): plate(fl, [(s * 1, -12), (s * 6, -17), (s * 6, -27), (s * 1, -22)], .9)
    cyl('gold', (0, -12.5), (0, -10.5), 2)
def crossbow():
    box('wood', (0, -4), (2.9, 22, 3)); box('dwood', (0, -24), (4, 5, 3.4)); tube('steel', [(-22, 2, 1), (-18, 11, 1), (-9, 16, 1), (0, 17, 1), (9, 16, 1), (18, 11, 1), (22, 2, 1)], [1.5, 2, 2.6, 2.9, 2.6, 2, 1.5]); tube('cream', [(-21.5, 2.5, 2), (0, -4, 4.4), (21.5, 2.5, 2)], .8, soft=False); cyl('tan', (0, -4, 4.4), (0, 20, 4.4), 1.2); ridge('steel', [(0, 29), (-4.6, 18), (4.6, 18)], 2, 3, z=4.4); box('gold', (0, -5, 3), (3.6, 1.6, 1.6)); box('gold', (0, 13, 1), (3.8, 1.5, 3.6)); tube('dsteel', [(2, -13, 1), (7, -15, 1), (7, -19, 1)], 1.1)
def kunai(b='steel', w='pink'):
    ridge(b, [(0, 27), (-7, 8), (0, 1), (7, 8)], 3, 5); cyl('black', (0, 3), (0, -15), 1.9)
    for y in (-3, -7, -11): torus(w, (0, y), 2, .8, rx=90)
    torus(b, (0, -19), 4, 1.5)
def shuriken(c='steel', n=4, tip=.27): ridge(c, star(n, 25, 25 * tip), 3.4, 6); torus('dsteel', (0, 0, 2.6), 4.4, 1.3); ball('black', (0, 0, 2.4), (3.4, 3.4, 1))
def axe(b='steel', glow=None):
    cyl('wood', (0, -27), (0, 23), 2.2); ridge(b, sm([(1, 19, 1), (9, 21), (19, 27, 1), (23, 13), (19, -1, 1), (10, 5), (1, 7, 1)]), 3, 9); ridge(b, [(-1, 18), (-11, 16), (-13, 13), (-11, 10), (-1, 8)], 2.6, 4)
    if glow: ridge(glow, crescent(20, 4.5, -44, 46), 3.3, 3, z=.4)
    cyl('gold', (0, 21), (0, 5), 3.3); ball('gold', (0, 24), 2.9); cyl('leather', (0, -24), (0, -12), 2.8); ball('gold', (0, -27), 2.8)
def scythe():
    tube('dwood', [(-4, -28, 0), (-1, -8, 0), (1, 8, 0), (0, 24, 0)], 2); tube('dwood', [(0, -7, 0), (7, -9, 2)], 1.6); ridge('steel', sm([(-3, 24, 1), (8, 27), (20, 21), (27, 6, 1), (17, 14), (8, 17), (-3, 16, 1)]), 2.4, 5); cyl('dsteel', (0, 15), (0, 26), 3)
def hoe(b='steel'):
    cyl('wood', (0, -28), (0, 21), 2.1); tube('dsteel', [(0, 19, 0), (5, 24, 0), (11, 21, 0)], 2); ridge(b, [(7, 25), (17, 22), (25, 6), (15, 10), (6, 17)], 2.6, 5); cyl('dsteel', (0, 14), (0, 22), 3); cyl('leather', (0, -25), (0, -15), 2.7)
def staff(c='blue'):
    tube('wood', [(1, -28, 0), (-1, -10, 0), (1, 4, 0), (0, 12, 0)], 2.2)
    for s in (-1, 1): tube('gold', [(0, 9, 0), (s * 7, 12, 0), (s * 8, 20, 0), (s * 4, 26, 0)], [2.2, 2, 1.7, .8])
    ball(c + '*', (0, 18.5), 5.4); ball('white*', (-1.6, 20.5, 4.6), 1.5); cyl('gold', (0, 6), (0, 9), 3.1); cyl('gold', (0, -27), (0, -23), 3)
def hammer():
    cyl('wood', (0, -27), (0, 8), 2.5); box('steel', (0, 14), (15, 8.6, 8), bev=1.6)
    for s in (-1, 1): box('gold', (s * 14.6, 14), (2.6, 10, 9.4), bev=1.2)
    P(cross, 0, 14, .24, z=8.4); cyl('gold', (0, 3), (0, 6), 3.4); ball('gold', (0, -27), 3.3)
    for y in (-20, -16, -12): torus('leather', (0, y), 2.5, 1, rx=90)
def rifle(c='dsteel'):
    cyl(c, (0, -2), (0, 27), 2); cyl('black', (0, 24), (0, 28), 2.7); box(c, (0, -6), (3.3, 8, 2.8)); box('wood', (0, 6), (3.1, 6, 3)); plate('wood', [(-3, -12), (3.2, -12), (4.5, -28), (-6, -28)], 2.6); box('black', (-6, -1), (4, 2.5, 1.8), rz=14); torus('black', (-4, -11), 3, .8); box('black', (4.2, -4), (1.3, 6, 1.5))
def bullet(): lathe('gold', [(7, -22), (7.4, -21), (7.4, -18.4), (6, -18), (6, -16.5), (7.4, -16), (7.4, 4)]); lathe('copper', [(6.6, 4), (6.6, 8), (5.6, 14), (3.6, 19), (1, 22), (0, 22.4)])
def grenade():
    lathe('olive', [(5, -19), (10, -17), (13, -11), (13.8, -4), (13, 3), (10, 8), (5, 10)])
    for y, r in ((-12, 12.9), (-4, 13.9), (4, 12.9)): torus('dolive', (0, y), r - .3, .9, rx=90)
    for a in (-62, -22, 22, 62): tube('dolive', [(13.2 * sin(a), -14, 12.2 * cos(a)), (14.2 * sin(a), -4, 14 * cos(a)), (12.6 * sin(a), 6, 11.6 * cos(a))], .9)
    cyl('dsteel', (0, 9), (0, 16), 4.6); tube('steel', [(-1, 17, 2), (9, 17, 2), (15, 8, 2), (16, -4, 1)], 1.7); torus('gold', (-8, 18, 2), 5, 1.2)
def magazine():
    plate('dsteel', [(-9, 22), (9, 22), (8, -4), (11, -22), (-7, -22), (-10, -4)], 5)
    for y in (-15, -9, -3, 3, 9): box('black', (0 if y < -4 else -1, y, 5), (6, .9, .7), bev=.3)
    box('black', (1.8, -23), (11, 2.4, 6.4)); P(bullet, -1, 26, .42, 90); box('steel', (0, 21), (9.6, 1.6, 5.6))
def dynamite():
    for x in (-10, 0, 10):
        cyl('red', (x, -20, 3 if x == 0 else 0), (x, 13, 3 if x == 0 else 0), 5.2); cyl('cream', (x, 12.4, 3 if x == 0 else 0), (x, 14.4, 3 if x == 0 else 0), 4)
    for y in (-11, 3): box('black', (0, y, 3), (15.8, 1.9, 5.8))
    tube('tan', [(0, 14, 3), (1, 20, 3), (7, 22, 3), (12, 19, 3)], 1.1)
def whip(): cyl('leather', (-17, -24), (-8, -9), 2.9); cyl('gold', (-9, -11), (-7.6, -8.6), 3.4); tube('wood', [(-8, -9, 0), (-1, 3, 0), (13, 2, 2), (17, -11, 3), (4, -15, 3), (-4, -2, 1), (-4, 14, 0), (7, 21, 0), (18, 17, 0)], [2.5, 2.3, 2.2, 2, 1.9, 1.8, 1.6, 1.3, .7])

# ------------------------------------------------------------------------------------------------ hands, feet, faces
def fist(c='skin', cuff='navy', trim='gold'):
    cyl(cuff, (0, -27), (0, -13), 8.6, 9.4); torus(trim, (0, -13.4), 8.7, 1.7, rx=90); ball(c, (0, -2, -1), (11.6, 12, 7.5))
    for i, x in enumerate((-8.2, -2.8, 2.7, 8)): h = (13, 15, 14.6, 12.4)[i]; tube(c, [(x, 3, -2), (x, h, 0), (x, h - 1, 6.5), (x * .96, h - 9, 8), (x * .94, h - 11, 5)], [3, 3.2, 3.3, 3.1, 2.8])
    tube(c, [(-10, -9, 2), (-11.5, -2, 6), (-5, -.5, 10.5), (3, -2, 10.5)], [3.6, 3.7, 3.4, 3])
def hand(c='skin', nail=None, cuff=None):
    """an open hand, the back of it towards us"""
    puff(c, sm([(-8, -17), (-11, -6), (-10.5, 2), (-3, 5), (5, 5), (11, 1), (11, -7), (7, -17)]), 5.4, 8)
    for x, x1, x2, h, r in ((-8.4, -11.5, -13, 15, 2.7), (-2.9, -4, -4.6, 22.5, 2.9), (2.9, 4, 4.8, 21.5, 2.8), (8.4, 11.5, 13.6, 15, 2.5)):
        tube(c, [(x, -1, 2), (x1, h * .52, 3.6), (x2, h, 2)], [r + .7, r + .2, r - .4])
        if nail: ridge(nail, [(x2 - 2.3, h - 1), (x2 + (x2 - x1) * 1.4, h + 7.5), (x2 + 2.3, h - 1)], 1.6, 2, z=4)
    tube(c, [(8, -11, 1), (16, -6, 4), (20, 1.5, 4)], [4.2, 3.5, 2.6])
    if nail: ridge(nail, [(17.8, 2), (23.4, 7.6), (22, .6)], 1.6, 2, z=5.4)
    cyl(cuff or c, (0, -26), (0, -14), 6.8, 7.4)
    if cuff: torus('gold', (0, -14.5), 7.3, 1.5, rx=90)
def boot(c='wood', sole='dwood', trim='gold', plate_=None):
    tube(c, [(-5, 21, 0), (-5, 6, 0), (-4, -8, 0)], [8, 7.2, 7.6], round_=False); ball(c, (-3, -11), (8.6, 8, 7.8)); ball(c, (8, -13), (12, 7, 7)); box(sole, (4, -20), (16, 2, 7.6), bev=1.2); box(sole, (-6, -22.6), (6, 2.6, 7), bev=1); torus(trim, (-5, 20), 7.8, 2, rx=90); torus(trim, (-4.4, -3), 7.1, 1.2, rx=90)
    if plate_: ball(plate_, (12, -12.4, .6), (9.4, 7.6, 7.8)); ridge(plate_, [(-9, 15), (-1, 15), (1, 3), (-5, -3), (-10, 3)], 2.6, 4, z=7)
def skull(c='bone', e='black'):
    ball(c, (0, 6), (16.5, 15, 14)); ball(c, (0, -4, 3), (12, 9, 10)); box(c, (0, -13, 4), (8, 5.4, 6), bev=2)
    for s in (-1, 1): ball('black', (s * 6.6, 1, 11.4), (4.9, 5.4, 3.4), rz=s * -12); ball(c, (s * 11, -5, 7), (4.4, 3.6, 4))
    if e != 'black':
        for s in (-1, 1): ball(e, (s * 6.4, 1, 14.6), 1.9)
    ridge('black', [(0, -3), (-2.6, -8), (2.6, -8)], 1.4, 2, z=13)
    for x in (-5, -1.7, 1.7, 5): box('cream', (x, -14, 10.2), (1.4, 3.8, 1.2), bev=.4)
def wolf(c='fur', d='dfur', e='yellow', ry=-24):
    def head():
        for s in (-1, 1):
            ridge(d, [(s * 4, 9), (s * 13, 26), (s * 17, 6)], 4, 6, z=-3); ridge('tan', [(s * 8, 11), (s * 12.6, 21), (s * 14.5, 9)], 1.4, 3, z=1.4)
            ridge(d, [(s * 9, 9), (s * 21, 1), (s * 16, -3), (s * 19, -10), (s * 12, -10), (s * 11, -17), (s * 3, -11)], 5, 8, z=-2)
        ball(c, (0, 2), (14, 12.6, 11)); ball(c, (0, 8, 4), (9.6, 7, 8)); tube('tan', [(0, -4, 7), (0, -7, 14), (0, -8, 21)], [7.6, 6.2, 4.6]); tube(c, [(0, 4, 9), (0, -2, 15), (0, -5.5, 21)], [5, 4.3, 3.4]); ball('black', (0, -5, 25), (3.6, 2.8, 2.6)); tube('black', [(-5.4, -10, 17), (0, -12.6, 22), (5.4, -10, 17)], .9)
        for s in (-1, 1): ridge(e + '*', [(s * 3, 1), (s * 10.5, 6.4), (s * 9, .6)], 1.4, 2, z=11.4); tube(d, [(s * 2, 3.4, 12.6), (s * 11, 9, 10)], 1.7); ridge('white', [(s * 4.6, -10.6), (s * 3.4, -16.4), (s * 2, -11.4)], 1, 1.4, z=20)
    P(head, 0, 0, 1, 0, ry, 6)
def paw(c='fur', nail='bone', pad='dfur'):
    puff(c, sm([(-14, -14), (-17, -2), (-10, 9), (0, 12), (10, 9), (17, -2), (14, -14), (0, -19)]), 7, 11); puff(pad, sm([(-9, -12), (-9.6, -4), (0, 2), (9.6, -4), (9, -12), (0, -10)]), 3, 4, z=6)
    for x, y in ((-14, 8), (-5, 15), (5, 15), (14, 8)):
        ball(c, (x, y, 1), (5.6, 6.4, 6)); ball(pad, (x, y - .6, 6.2), (3, 3.6, 1.8))
        if nail: ridge(nail, [(x * 1.02 - 2.3, y + 4), (x * 1.18, y + 12.6), (x * 1.02 + 2.3, y + 4)], 1.8, 2, z=4)
def eye(c='purple', lid=None):
    if lid:
        for s in (1, -1): puff(lid, sm([(-25, 0, 1), (-12, s * 11), (0, s * 15), (12, s * 11), (25, 0, 1), (12, s * 5), (0, s * 7), (-12, s * 5)]), 4, 4, z=3)
    puff('cream', sm([(-22, 0, 1), (-10, 10), (0, 12), (10, 10), (22, 0, 1), (10, -10), (0, -12), (-10, -10)]), 6, 11); ball(c, (0, 0, 5), (8.4, 8.4, 3)); ball('black', (0, 0, 7), (3.4, 6, 2)); ball('white*', (-3.4, 3.8, 8), 1.8)
def wing(c='white', d='lgrey'):
    """a feathered wing, its root at the left"""
    for (x, y, a, L), z in zip([(-5, -8, -62, 17), (1, -5, -48, 22), (6, -1, -33, 25), (9, 4, -16, 26), (10, 9, 2, 25)], range(5)): P(feather, x, y, 1, a, z=-z * 1.2 - 2, c=c, L=L)
    for (x, y, a, L), z in zip([(-8, -2, -58, 12), (-3, 2, -42, 15), (2, 6, -25, 16), (6, 10, -5, 16)], range(4)): P(feather, x, y, 1, a, z=3.4 - z * .8, c=d, L=L)
    tube(c, [(-20, -8, 3), (-14, 4, 4), (-3, 13, 4), (10, 16, 3), (18, 14, 2)], [3.4, 4.6, 4.4, 3.2, 1.6])
def feather(c, L): puff(c, sm([(0, -3.6), (L * .7, -4), (L, 0, 1), (L * .7, 3.4), (0, 3.6)]), 2, 3.6)
def batwing(c='dred', d='red'):
    tips = [(25, 15), (25, -1), (15, -12), (1, -18)]; w = (-7, 17); edge = []
    for a, b in zip(tips, tips[1:] + [(-20, -11)]): m_ = ((a[0] + b[0]) / 2 * .72 + w[0] * .28, (a[1] + b[1]) / 2 * .72 + w[1] * .28); edge += [(*a, 1), m_]
    plate(c, sm([(-20, -11, 1), (-16, 6), (*w, 1), (8, 19), *edge]), 1.2); tube(d, [(-20, -11, 1), (-15, 5, 2), (*w, 2)], [2.8, 2.6, 2.4])
    for t in tips: tube(d, [(*w, 2), ((w[0] + t[0]) / 2 + 1, (w[1] + t[1]) / 2 + 2, 2.4), (*t, 1)], [2, 1.6, .7])
    ridge('bone', [(-9, 17), (-9, 25), (-5, 18)], 1.6, 2, z=2)
def bat(c='dpurple', d='purple', e='yellow'):
    for s in (1, -1):
        def w(): plate(d, sm([(3, 5, 1), (11, 11), (17, 16, 1), (23, 9), (26, -4, 1), (20, -2), (17, -8, 1), (12, -4), (9, -10, 1), (3, -5, 1)]), .9, z=-2); [tube(c, [(3, 3, -1), (17, 15, -1)], 1.7), *[tube(c, [(17, 15, -1), q], [1.3, .6]) for q in ((26, -4, -1), (17, -8, -1), (9, -10, -1))]]
        w() if s > 0 else mirrored(w)
        ridge(c, [(s * 1.5, 8), (s * 6, 18), (s * 8, 6)], 2.4, 3, z=1); ridge(e + '*', [(s * 1.4, 3), (s * 5.6, 5.4), (s * 4.6, 1.6)], 1, 1.4, z=7); ridge('white', [(s * 1.2, -1.6), (s * 2.3, -6.4), (s * 3.6, -1.4)], 1, 1, z=7)
    ball(c, (0, -7, 0), (5.6, 8, 5)); ball(c, (0, 3, 1), (7.6, 7, 6.8))
def ninja():
    ball('black', (0, 0), (18, 17, 16)); puff('skin', rrect(13.5, 5.4, 4), 4, 5, z=12.6)
    for s in (-1, 1): ball('white', (s * 6, 0, 17), (3.6, 2.6, 1.2)); ball('black', (s * 5.4, 0, 18.2), 1.7); tube('black', [(s * 1.8, 2.6, 17.6), (s * 10, 5.4, 15)], 1.4)
    torus('crimson', (0, 7.4), 16.6, 3, rx=90); box('steel', (0, 7.4, 17.8), (6.6, 3, 1.2)); tube('crimson', [(16, 8, 0), (22, 11, 0), (27, 6, 0)], [2.6, 2.6, 1]); tube('crimson', [(16, 7, 0), (21, 3, 0), (24, -4, 0)], [2.6, 2.4, 1])
def dragon():
    def h():
        ball('red', (-3, 3), (11, 11, 9)); tube('red', [(-10, -24, -3), (-13, -10, -2), (-5, 2, 0)], [9, 8, 9]); tube('sand', [(-3, -24, 2), (-6, -12, 3), (-2, -5, 3)], [6, 5.4, 4]); tube('red', [(2, 3, 0), (12, 0, 0), (21, -1, 0)], [8, 6.4, 5]); tube('dred', [(2, -6, 0), (11, -9.6, 0), (18, -9.6, 0)], [4.6, 3.6, 2.6])
        for s in (-1, 1): ridge('white', [(12, -5), (14, -10), (16, -5)], 1, 1, z=s * 4); ball('black', (22.6, 1.4, s * 3), 1.2); tube('gold', [(-6, 11, s * 5), (-13, 18, s * 7), (-21, 20, s * 8)], [3, 2.2, .6])
        ball('yellow*', (4, 6.4, 7.4), (3, 2.6, 1.6)); ball('black', (4.8, 6.4, 9), (.9, 2.2, .6)); tube('dred', [(0, 9.4, 7), (9, 8, 6.6)], 1.7)
        for x, y in ((-15, 7), (-19, -2), (-21, -11)): ridge('gold', [(x + 4, y + 4), (x - 6, y + 4), (x + 3, y - 4)], 2, 3)
    P(h, 0, 2, .98, 0, -14)
def gargoyle():
    for s in (-1, 1): tube('dgrey', [(s * 8, 12, 0), (s * 16, 17, 0), (s * 18, 26, 0)], [3.8, 3, .7]); ridge('grey', [(s * 12, 5), (s * 25, 9), (s * 13, -6)], 2.4, 4); ridge('teal*', [(s * 2.6, 2), (s * 10, 6.6), (s * 9, .8)], 1.4, 2, z=13); tube('grey', [(s * 1.6, 4, 14), (s * 11, 9, 11)], 2.5); ridge('white', [(s * 7.6, -11), (s * 6, -3.6), (s * 4, -11)], 1.6, 2, z=13)
    ball('grey', (0, 3), (14.6, 14, 13)); ball('grey', (0, -9, 3), (11.6, 9, 10)); ball('lgrey', (0, -3, 13), (4, 3, 4)); tube('black', [(-8, -10.6, 12.4), (0, -9, 13.4), (8, -10.6, 12.4)], 1.1); tube('dgrey', [(-4, 16, 5), (-1, 11, 10), (-5, 8, 11)], .7)
def witch():
    for s in (-1, 1): tube('dgreen', [(s * 9, 4, 0), (s * 14, -8, 0), (s * 12, -23, 0)], [4, 4, 1.4]); ball('red*', (s * 4.6, -2, 10.6), (2.5, 1.9, 1)); tube('dolive', [(s * 1.8, 0, 11.6), (s * 8, 3, 9)], 1.4)
    ball('olive', (0, -5), (11.4, 12.6, 11)); ball('olive', (0, -16, 5), (5, 5, 5)); tube('olive', [(0, -3, 10), (1, -7, 16), (3, -11, 17)], [2.6, 2.8, 1.2]); tube('black', [(-5, -12.6, 11), (0, -11.4, 12), (5.4, -12.6, 11)], .9); ball('dolive', (-6, -9, 9.4), 1.2)
    def hat(): lathe('dpurple', [(21, 2), (22, 3), (21, 4), (12.4, 5), (11.4, 8), (9, 14)]); tube('dpurple', [(0, 12, 0), (1, 18, 0), (7, 24, 0), (13, 22, 0)], [9, 6.4, 3.4, .9]); torus('orange', (0, 6.6), 11.6, 1.8, rx=90); box('gold', (0, 6.6, 12.6), (3.2, 2.8, 1))
    P(hat, 0, 1, 1, 0, 0, 16)
def puppet():
    ball('skin', (0, 3), (13.4, 14, 12)); ball('hair', (0, 11, -2), (14.4, 10, 12.6)); tube('hair', [(-11, 13, 6), (-2, 13, 11), (11, 13, 6)], 3.4)
    for s in (-1, 1): ball('white', (s * 5, 4, 10.4), (3.8, 4.2, 2)); ball('navy', (s * 5, 3.6, 12.2), (1.9, 2.3, 1)); tube('hair', [(s * 2.6, 9.4, 12), (s * 8.6, 10, 10)], 1.1); ball('red', (s * 9, -2.4, 9.4), (2.8, 2, 1)); tube('dwood', [(s * 4.6, -3.4, 11.6), (s * 4.6, -11, 9.6)], .8); ridge('crimson', [(s * 1, -17), (s * 11, -11.6), (s * 11, -22.6)], 3, 4, z=6)
    ball('skin', (0, -.6, 12.6), 2.4); box('crimson', (0, -4.4, 11.4), (4.6, 1.7, 1.2), bev=.5); box('white', (0, -4, 12.4), (3.4, .8, .6), bev=.2); tube('black', [(-12, -25, 0), (0, -19, 0), (12, -25, 0)], [6, 7, 6]); ball('gold', (0, -17, 9), 2.6)
def strawman():
    tube('sand', [(-20, -4, 0), (0, -3, 0), (20, -4, 0)], [3.2, 4.4, 3.2]); lathe('sand', [(11, -23), (9, -14), (7, -6), (5, 0)])
    for a in range(-60, 61, 24): tube('tan', [(10 * sin(a), -23, 10 * cos(a)), (5.4 * sin(a), -4, 6 * cos(a))], .7)
    for s in (-1, 1):
        torus('crimson', (s * 15, -4), 3.5, 1.2, ry=90)
        for d in (-3, 0, 3): tube('tan', [(s * 20, -4, 1), (s * 25, -4 + d, 1)], [1, .5])
        for a in (45, -45): box('black', (s * 4.2, 11, 10), (3, .9, .8), rz=a, bev=.3)
    ball('sand', (0, 10), (10.6, 10.6, 10)); torus('crimson', (0, 0), 6, 1.8, rx=90); tube('black', [(-4, 4.4, 9), (0, 3.4, 10), (4, 4.4, 9)], .8)
    for x, y in ((-4, 25), (0, 27), (4, 25)): tube('tan', [(x * .4, 18, 0), (x, y, 0)], [1.6, .5])
def hood(e='lblue'):
    puff('dpurple', sm([(0, 27, 1), (-12, 17), (-17, 2), (-16, -12), (-23, -24, 1), (0, -21), (23, -24, 1), (16, -12), (17, 2), (12, 17)]), 10, 13); puff('black', sm([(0, 15), (-9, 9), (-11, -3), (-6, -13), (0, -15), (6, -13), (11, -3), (9, 9)]), 3, 5, z=9)
    for s in (-1, 1): ridge(e + '*', [(s * 2, -1), (s * 8, 3), (s * 7, -2)], 1.4, 2, z=12)
    tube('purple', sm([(0, 17), (-10, 10), (-12.6, -3), (-7, -15), (0, -17.6), (7, -15), (12.6, -3), (10, 10)]), 1.5, soft=False, closed=True).location.z += 10
def angel():
    for s in (1, -1): P(wing, 4, 3, .62, 8, z=-4) if s > 0 else mirrored(lambda: P(wing, 4, 3, .62, 8, z=-4))
    lathe('white', [(11, -24), (9.4, -14), (6, -2), (4, 4)]); ball('skin', (0, 9), 6.8); ball('hair2', (0, 11.4, -1.6), (7.4, 6.4, 6.6)); torus('gold*', (0, 21), 6.8, 1.5, rx=66); torus('gold', (0, -5), 6.9, 1.3, rx=90)
    for s in (-1, 1): tube('white', [(s * 5, 1, 3), (s * 8, -5, 6), (s * 1.4, -4, 9)], [2.8, 3, 2]); ball('black', (s * 2.4, 8.4, 6.5), (.8, 1.2, .5))
    ball('skin', (0, -3.4, 10), 2.2)
def ghostwolf(): wolf('lblue*', 'blue*', 'white')

# ------------------------------------------------------------------------------------------------ magic and weather
FL = [(0, -21), (-11, -18), (-16, -8), (-14, 3), (-9, 10, 1), (-7.6, 4), (-5, 14), (3, 25, 1), (4.6, 14), (9, 8), (11.6, 14, 1), (16, 3), (16.4, -8), (11, -18)]
def flame(a='red', b='orange', c='yellow'):
    puff(a + '*', sm(FL), 7, 9)
    puff(b + '*', sm([(x * .74 + .4, y * .74 - 4.4, *q) for x, y, *q in FL]), 5, 7, z=5); puff(c + '*', sm([(0, -18), (-6, -15.4), (-6.6, -8), (-1, 0), (1, 6, 1), (5, -2), (6.8, -9), (5.6, -15.4)]), 3.6, 5, z=8.6)
def zap(c='yellow'): ridge(c + '*', [(5, 27), (-12, -1), (-2, -1), (-7, -27), (13, 5), (3, 5), (12, 27)], 4, 5)
def drop(c='red'): puff(c, sm([(0, 24, 1), (-7, 8), (-13, -4), (-11.6, -15), (0, -21), (11.6, -15), (13, -4), (7, 8)]), 9, 12); ball('white*', (-5, -4, 8.4), (1.9, 3.6, 1), rz=-14)
def heart(c='red'): puff(c, sm([(0, -22, 1), (-13, -9), (-21, 4), (-19, 15), (-10, 19), (0, 12, 1), (10, 19), (19, 15), (21, 4), (13, -9)]), 9, 12); ball('white*', (-12, 9.6, 7.4), (3.6, 2.4, 1), rz=38)
def burst(a='orange', b='yellow', n=9): ridge(a + '*', star(n, 27, 14, 80, .2), 4, 10); ridge(b + '*', star(n, 17, 9, 90, .15), 4, 7, z=3)
def fireball(a='red', b='orange', c='yellow'):
    """flying to the right"""
    puff(a + '*', sm([(-27, 12, 1), (-14, 12), (-2, 16), (12, 14), (19, 0), (12, -14), (-2, -16), (-12, -12), (-25, -14, 1), (-16, -5), (-28, -1, 1), (-17, 4)]), 8, 10); puff(b + '*', sm([(-16, 7, 1), (0, 11), (11, 9), (15, 0), (11, -9), (0, -11), (-15, -8, 1), (-8, 0)]), 5, 7, z=5); ball(c + '*', (6, 0, 7), (6.6, 6.6, 5)); ball('white*', (7.6, 1.6, 11), 2.4)
def orb(c='blue', h='lblue'): ball(c + '*', (0, 0), 15); ball(h + '*', (-2, 2, 8), (9, 9, 7)); ball('white*', (-5, 5.4, 13.4), (3.4, 3, 2)); ridge(h + '*', crescent(25, 4, 20, 150), 2, 2); ridge(h + '*', crescent(25, 4, 200, 330), 2, 2)
def cross(c='gold', gem='red'): box(c, (0, 0), (4.4, 24, 3.6), bev=1.3); box(c, (0, 7), (15, 4.4, 3.6), bev=1.3); [ball(c, q, 4.9) for q in ((-15, 7), (15, 7), (0, 23.4), (0, -23.4))]; ball(gem, (0, 7, 3.6), 3.4)
def plus(c='green'): plate(c, [(-6, 18), (6, 18), (6, 6), (18, 6), (18, -6), (6, -6), (6, -18), (-6, -18), (-6, -6), (-18, -6), (-18, 6), (-6, 6)], 5)
def cycle(c='lblue'):
    for a in (0, 180):
        def q(): torus(c + '*', (0, 0), 22, 1.6, 38, 165, r1=2.2); ridge(c + '*', [(26.6, 13), (11, 15), (21, 2)], 2.6, 3)
        P(q, 0, 0, 1, a)
def rays(c='yellow', n=12):
    for k in range(n): P(lambda: ridge(c + '*', [(-1.2, 13), (-3, 27 - 4 * (k % 2)), (3, 27 - 4 * (k % 2)), (1.2, 13)], 1, 2), 0, 0, 1, 360 * k / n, z=-6)
def slash(c='white', w=8, a0=-60, a1=80, r=25): ridge(c + '*', crescent(r, w, a0, a1), 2.4, 4)
def claws(c='red', n=3):
    for k in range(n): x = (k - (n - 1) / 2) * 12.6; L = 25 - 3 * abs(k - (n - 1) / 2); ridge(c, sm([(x + 7, L, 1), (x + .4, 7), (x - 3, -8), (x - 7, -L, 1), (x + 2.6, -10), (x + 5.6, 5)]), 3.4, 3)
def speed(c='white'):
    for y, x, w in ((12, -3, 1.7), (0, -12, 2.2), (-12, -5, 1.7)): tube(c + '*', [(x - 10, y, 0), (20, y, 0)], [.3, w])
def up(c='lblue'): ridge(c + '*', [(0, 24), (-15, 7), (-6.6, 7), (-6.6, -20), (6.6, -20), (6.6, 7), (15, 7)], 4, 6)
def tornado(c='lblue'):
    for y, r, x, t in ((18, 21, 0, 3.6), (10, 16, 2, 3.4), (2, 12, -1, 3.1), (-6, 8.4, 2, 2.8), (-13, 5.4, -1, 2.3)): torus(c if y != 10 and y != -6 else 'ice', (x, y), r, t, rx=72)
    tube(c, [(0, -16, 0), (2, -21, 0), (-2, -26, 0)], [3.4, 2.2, .7])
def cloud(c='grey', d='dgrey'):
    def q(): [ball(c, (x, y, z), r) for x, y, z, r in ((-13, -3, 0, 8.6), (-5, 4, 0, 10), (7, 5, 0, 9.4), (15, -2, 0, 8), (1, -3, 5, 8.4))]
    one(q); box(d, (0, -9), (16, 2.4, 6), bev=2)
def moon(c='cream', d='tan'):
    ball(c, (0, 0), (24, 24, 10)); [ball(d, (x, y, z), (r, r, 1.6)) for x, y, r, z in ((-9, 7, 5, 7.6), (8, -9, 6, 7.4), (10, 9, 3.4, 7.2), (-8, -11, 3, 7.2), (1, 1, 2.4, 9))]
def crescentmoon(c='yellow'): puff(c, sm([(6, 24, 1), (-10, 20), (-20, 6), (-18, -11), (-5, -22), (10, -21, 1), (-2, -12), (-6, 2), (-3, 14)]), 6, 8)
def tentacle(c='teal', s=1):
    p = [(0, -26, 0), (-3, -12, 1), (4, 2, 2), (1, 15, 3), (-9, 21, 3), (-15, 13, 4), (-9, 9, 5)]; r = [6.6, 5.8, 5, 4.1, 3.1, 2.1, .9]; tube(c, p, r)
    for x, y, k in ((-1.4, -18, 2.3), (1, -9, 2.1), (4, 0, 1.9), (4.6, 8, 1.6), (.6, 15, 1.4), (-7, 20, 1.1)): ball('lgreen', (x, y, 7 if y < 5 else 6), (k, k, 1))
def crack(c='lava'): puff('dwood', sm([(-27, 0), (-14, 7), (0, 8), (15, 6), (27, -1), (14, -8), (-2, -9), (-16, -7)]), 4, 6); ridge(c + '*', [(-24, 0), (-15, 3), (-9, -1), (-1, 4), (7, 0), (15, 3), (24, -1), (14, -2), (7, -6), (0, -2), (-9, -6), (-15, -2)], 2, 2, z=4)
def shards(c='sand'): [ridge(c, [(x - w, -8), (x + a, h), (x + w, -8)], 5, 5) for x, w, a, h in ((-19, 5, -5, 7), (-9, 6, -3, 15), (2, 6, 1, 11), (12, 6, 4, 16), (21, 4, 5, 6))]
def snow(c='ice'):
    for k in range(3): tube(c, [(25 * sin(60 * k), 25 * cos(60 * k), 0), (-25 * sin(60 * k), -25 * cos(60 * k), 0)], 2.2)
    for k in range(6):
        for s in (-1, 1): a = 60 * k; tube(c, [(13 * sin(a), 13 * cos(a), 0), (21 * sin(a + s * 23), 21 * cos(a + s * 23), 0)], 1.7)
    ridge('lblue', star(6, 11, 6.6), 4, 6, z=2)
def water(c='blue'): lathe(c, [(24, -1), (26, 0), (24, 1.4), (20, 1), (0, .6)]); torus('lblue', (0, 1.4), 17, 1.1, rx=90); torus('lblue', (0, 1.4), 9, 1, rx=90)
def waves(c='blue'):
    for y, z, x in ((3, -4, 0), (-6, 4, 5)): puff(c if z < 0 else 'lblue', [(-25, y - 9)] + [(q, y + 2.6 * math.cos((q + x * 1.6) * .48)) for q in range(-25, 26)] + [(25, y - 9)], 4, 4, z=z)
def beam(c='yellow'): cyl(c + '*', (0, -26), (0, 26), 8.6); cyl('white*', (0, -26.4, 5), (0, 26.4, 5), 4.4)
def soundwaves(c='yellow'): [torus(c + '*', (-12, 0), r, 1.7, -42, 42) for r in (12, 20, 28)]

# ------------------------------------------------------------------------------------------------ things
def shield(c='blue', rim='steel', em='gold'):
    S_ = [(0, 23, 1), (-9, 20), (-19, 20, 1), (-19, 2), (-12, -14), (0, -25, 1), (12, -14), (19, 2), (19, 20, 1), (9, 20)]
    puff(rim, sm(S_), 5, 5); puff(c, sm([(x * .78, y * .78, *q) for x, y, *q in S_]), 5, 12, z=2.4)
    if em: box(em, (0, 0, 7), (2.3, 15, 1.2), bev=.6); box(em, (0, 4, 7), (11, 2.3, 1.2), bev=.6); ball(em, (0, 4, 8), 3.4)
def book(c='crimson', em='cross'):
    def b():
        box(c, (0, 0, -5), (17, 22, 1.6), bev=.8); box('cream', (1.4, 0, 0), (15, 20, 4.4), bev=.4); box(c, (0, 0, 5), (17, 22, 1.6), bev=.8); tube(c, [(-16.6, -22, 0), (-16.6, 22, 0)], 5.6, round_=False)
        for x, y in ((14, 19), (14, -19), (-11, 19), (-11, -19)): box('gold', (x, y, 5.6), (3.4, 3.4, 1.9), bev=.8)
        P(cross, 1.5, 0, .52, z=7) if em == 'cross' else P(eye, 1.5, 0, .5, z=7, c='purple', lid='dpurple')
    P(b, 0, 0, 1, 0, 22, 8)
def flask(c='green', g='glass'):
    lathe(g, [(15, -22), (17, -20), (16.6, -17), (6, 5), (5, 8), (5, 18), (6.6, 19), (6.6, 21), (4, 21)]); cyl('tan', (0, 19), (0, 26), 4.2, 4.8); puff(c, sm([(-15, -20), (-15.4, -16), (-8.4, -3.4, 1), (0, -5), (8.4, -3.4, 1), (15.4, -16), (15, -20)]), 2.4, 3, z=14); [ball(h_, q, r) for h_, q, r in (('white*', (-5, -14, 17), 1.9), ('white*', (4, -9, 17), 1.3), ('white*', (-2.6, 12, 5), (1, 4, .8)))]
def beaker(c='orange'):
    lathe('glass', [(13, -20), (14, -18), (14, 15), (16, 18), (14, 18)]); cyl(c, (0, -18), (0, 5), 14.6); [box('white', (8, y, 13), (3.4, .8, 1.4), ry=32, bev=.3) for y in (-10, -4, 2, 9)]; [ball('yellow*', q, r) for q, r in (((-5, -8, 14), 2), ((-1, -1, 15), 1.5), ((-6, 11, 9), 2), ((2, 21, 4), 2.4))]
def anchor(c='steel'):
    cyl(c, (0, -18), (0, 15), 2.7); torus(c, (0, 20), 5, 1.9); tube(c, [(-12, 11, 0), (12, 11, 0)], 2.3); [ball(c, (s * 12, 11), 3.2) for s in (-1, 1)]; torus(c, (0, -2), 19, 2.9, 205, 335)
    for s in (1, -1): ridge(c, [(s * 24, -2), (s * 11, -7), (s * 20, -15)], 3.6, 4)
def hook(c='steel'): torus('gold', (0, 21), 4.4, 1.7); tube(c, [(0, 16, 0), (0, 2, 0), (0, -10, 0), (-7, -20, 0), (-17, -16, 0), (-19, -6, 0)], [2.4, 2.8, 3.1, 3.3, 2.8, 1.6]); ridge(c, [(-19, 3), (-23.4, -8), (-13, -7)], 2.6, 3); cyl('gold', (0, 12), (0, 16), 3.6)
def rope(c='sand', R=16):
    def t(): tube(c, [(R * cos(a) * (1 + .04 * k), R * .74 * sin(a) + k * 2.9 - 2, k * 1.2) for k in range(3) for a in range(0, 360, 20)], 2.5)
    t()
    for k in range(3): [tube('dsand', [((R - 1) * cos(a) * (1 + .04 * k), R * .74 * sin(a) + k * 2.9 - 3.6, k * 1.2 + 2), ((R + 1) * cos(a + 7) * (1 + .04 * k), R * .74 * sin(a + 7) + k * 2.9 - .4, k * 1.2 + 2)], .5) for a in range(0, 360, 30)]
def lasso(c='sand'): torus(c, (-2, 9), 15, 2.3, rx=32, rz=12); ball(c, (9, -3, 6), 4); tube(c, [(9, -3, 4), (14, -12, 3), (4, -17, 2), (-8, -15, 1), (-16, -24, 0)], 2.2); [tube('dsand', [(-2 + 14 * cos(a), 9 + 11.4 * sin(a), 6 * sin(-a)), (-2 + 15.6 * cos(a + 9), 9 + 13.4 * sin(a + 9), 7 * sin(-a) + 2)], .6) for a in range(0, 360, 30)]
def crown(): [puff('gold', [(-20, -9), (-23, 13), (-11, 2), (0, 18), (11, 2), (23, 13), (20, -9)], 4, 3), box('gold', (0, -9), (20.6, 3.6, 5.4), bev=1.4), ball('gold', (-23, 14), 2.9), ball('gold', (23, 14), 2.9), ball('gold', (0, 19), 3.1), ball('red', (0, -9, 5.4), 3), ball('blue', (-12, -9, 5.2), 2.3), ball('blue', (12, -9, 5.2), 2.3)]
def coffin(em=True):
    S_ = [(-7, 26), (7, 26), (15, 12), (8, -26), (-8, -26), (-15, 12)]; plate('dwood', S_, 6); plate('wood', [(x * .82, y * .88) for x, y in S_], 2, z=6)
    if em: P(cross, 0, 3, .5, z=9)
    [ball('gold', (x, y, 8), 1.2) for x, y in ((-5, 20), (5, 20), (-5.4, -20), (5.4, -20))]
def chalice(): lathe('gold', [(12, -25), (12, -23), (4, -20), (2.4, -14), (2.4, -8), (4, -6), (2.6, -4), (8, 0), (13, 8), (14.6, 18), (15.4, 19), (13, 19)]); P(lambda: cyl('red', (0, 0), (0, 1.6), 13.6), 0, 18.4); [ball('red' if k % 2 else 'blue', (12.4 * sin(a), 8.6, 12.4 * cos(a)), 2.1) for k, a in enumerate((-56, -18, 18, 56))]; tube('red', [(9, 20, 10.6), (10, 13, 11.4), (10, 6, 10.4)], [2, 2, 2.6])
def bell(): lathe('gold', [(20, -16), (20.6, -14), (17, -10), (13, -2), (11.4, 8), (8, 15), (2, 18)]); torus('dgold', (0, -11), 17.6, 1.2, rx=90); torus('dgold', (0, 7), 11.4, 1, rx=90); ball('dsteel', (0, -19), 5); torus('gold', (0, 21), 4, 1.7); P(skull, 0, -2, .3, z=12)
def hourglass():
    [cyl('gold', (0, y), (0, y + 4.4), 15) for y in (-25, 20.6)]; lathe('glass', [(11, -20), (11.6, -14), (7, -5), (2, 0), (7, 5), (11.6, 14), (11, 20)]); puff('sand', sm([(-9, -19, 1), (0, -8), (9, -19, 1)]), 2, 3, z=10.4); puff('sand', sm([(-8, 11, 1), (8, 11, 1), (0, 2, 1)]), 2, 3, z=8); tube('sand', [(0, 3, 6), (0, -12, 8)], .8); [cyl('wood', (s * 13.4, -21, z), (s * 13.4, 21, z), 1.6) for s in (-1, 1) for z in (0,)]
def gemstone(c='red', h='pink'): ridge(c, [(0, 25), (-11, 15), (-15, -2), (-8, -18), (0, -25), (8, -18), (15, -2), (11, 15)], 10, 13); ball('white*', (-5, 11, 8.4), (1.6, 3.4, 1), rz=-30)
def crystal(c='lblue', h='ice'): ridge(c, [(0, 27), (-8, 13), (-7, -18), (0, -25), (7, -18), (8, 13)], 7, 7); ridge(h, [(-1, 21), (-5.6, 12), (-5, -14), (-1.6, -8)], 1.4, 2, z=5)
def breastplate():
    puff('steel', sm([(-8, 20, 1), (0, 13), (8, 20, 1), (16, 18), (21, 9, 1), (15, 4), (14, -8), (11, -20, 1), (0, -23), (-11, -20, 1), (-14, -8), (-15, 4), (-21, 9, 1), (-16, 18)]), 9, 13); tube('gold', [(-8, 19, 3), (0, 12, 8), (8, 19, 3)], 1.6); tube('gold', [(-12, -14, 4), (0, -17, 9), (12, -14, 4)], 1.8); tube('dsteel', [(0, 10, 9.4), (0, -15, 9.4)], 1); [tube('dsteel', [(s * 2, -1, 9.4), (s * 8, -4, 8.6), (s * 13, 0, 4)], .9) for s in (-1, 1)]; ball('blue', (0, 4, 9.6), 3); [ball('steel', (s * 18, 13, 1), (6, 6.6, 7)) for s in (-1, 1)]
def pumpkin():
    [ball('orange', (11 * sin(a), -3, 7.4 * cos(a)), (8.4, 15, 8.4)) for a in (-90, -50, -18, 18, 50, 90)]; tube('dgreen', [(0, 11, 0), (1, 17, 0), (6, 22, 0)], [3.6, 2.6, 2.2]); [ridge('yellow*', [(s * 3, -1), (s * 7, 6.4), (s * 12, -1)], 1.6, 2, z=14.6) for s in (-1, 1)]; ridge('yellow*', [(0, 0), (-2, -4), (2, -4)], 1.4, 2, z=16); ridge('yellow*', [(-12, -6), (-6, -8), (-4, -6.4), (-1, -9), (2, -6.6), (5, -8.6), (12, -6), (6, -14), (2, -12), (-2, -15), (-6, -13)], 1.6, 2, z=15.4)
def mirror(): torus('steel', (0, 8), 15, 2.9, sx=.9); ball('glass', (0, 8), (12.6, 14, 2.4)); tube('steel', [(0, -7, 0), (0, -24, 0)], [3, 2.4]); ball('gold', (0, -25), 3.4); ball('gold', (0, -7), 3.4); ball('gold', (0, 24), 3); ridge('white*', [(-7, 8), (1, 18), (5, 17), (-6, 2)], .6, 1, z=2.6); ridge('white*', [(-3, 1), (7, 13), (8, 10), (-1, -2)], .6, 1, z=2.6)
def cube():
    def c():
        box('dgrey', (0, 0), (15, 15, 15), bev=1.4)
        for a, b in ((0, 0), (90, 0), (0, -90)): P(lambda: (box('black', (0, 0, 14.6), (11.4, 11.4, .9), bev=.5), torus('purple*', (0, 0, 15.6), 6.4, 1.5), ball('lilac*', (0, 0, 15.6), 2.8)), 0, 0, 1, 0, a, b)
    P(lambda: P(c, 0, 0, 1, 0, -40), 0, 0, 1, 0, 0, 28)
def target(): [cyl(c, (0, 0, -3), (0, 0, z), r) for c, r, z in (('red', 23, 0), ('cream', 17, 1), ('red', 11, 2), ('cream', 5, 3))]
def ankh(): tube('gold', [(-2, 2, 0), (-9, 13, 0), (-6, 23, 0), (0, 25, 0), (6, 23, 0), (9, 13, 0), (2, 2, 0)], 2.9); plate('gold', [(-3, 2), (3, 2), (5, -26), (-5, -26)], 2.8); plate('gold', [(-3, 3), (-17, 5), (-17, -5), (-3, -3), (3, -3), (17, -5), (17, 5), (3, 3)], 2.8); ball('teal', (0, 0, 3), 4)
def horseshoe():
    tube('steel', [(-12, -23, 0), (-17, -8, 0), (-16, 8, 0), (-9, 18, 0), (0, 21, 0), (9, 18, 0), (16, 8, 0), (17, -8, 0), (12, -23, 0)], [4, 4.4, 5, 5.2, 5.4, 5.2, 5, 4.4, 4]); [ball('black', (x, y, 4.4), 1.5) for x, y in ((-16, -9), (-16, 4), (-10, 15), (0, 20), (10, 15), (16, 4), (16, -9))]; [box('steel', (s * 12, -23), (5.4, 2.6, 4.4)) for s in (-1, 1)]
def weight(): ball('dgrey', (0, -6), 18); torus('steel', (0, 15), 5.4, 2.1); cyl('steel', (0, 9), (0, 13), 5.6); torus('dsteel', (0, -6), 17.6, 1.6, rx=90); P(skull, 0, -6, .42, z=14)
def chainlinks(n=4, c='steel'): [torus(c, (0, 12 * (n - 1) / 2 - 12 * k), 5.4, 1.7, sx=.72 if k % 2 == 0 else .2) for k in range(n)]
def pouch(): lathe('leather', [(8, -24), (15, -21), (18, -12), (15, -1), (7, 7), (6, 9), (9, 14), (10, 15), (6, 15)]); torus('gold', (0, 8), 6.6, 1.7, rx=90); ball('gold', (0, 7, 8), 2.6); box('wood', (0, -12, 15), (7, 5.4, 3), rx=-6, bev=1.4)
def goggles():
    tube('leather', [(-28, 3, -8), (-14, 1, 2), (14, 1, 2), (28, 3, -8)], 3.6)
    for s in (-1, 1): cyl('gold', (s * 12, 0, -3), (s * 12, 0, 6), 12); cyl('dwood', (s * 12, 0, 5), (s * 12, 0, 7), 10); ball('lblue', (s * 12, 0, 6), (8.6, 8.6, 3.4)); ridge('white*', [(s * 12 - 6, 1), (s * 12 + 1, 6.6), (s * 12 + 4, 5), (s * 12 - 5, -2)], .6, 1, z=8.6)
    box('gold', (0, 0, 4), (3, 2.2, 2))
def mecheye():
    cyl('dsteel', (0, 0, -6), (0, 0, 2), 23); torus('steel', (0, 0, 2), 20, 3.4); [cyl('gold', (20 * cos(a), 20 * sin(a), 2), (20 * cos(a), 20 * sin(a), 6.4), 2.4) for a in range(0, 360, 60)]; [box('dsteel', (25 * cos(a), 25 * sin(a), -2), (2.4, 4, 3), rz=a) for a in range(30, 360, 60)]
    ball('navy', (0, 0, 1), (15, 15, 9)); torus('gold', (0, 0, 8.4), 8.6, 1.5); ball('lblue*', (0, 0, 8), (6.6, 6.6, 4)); ball('white*', (-2.4, 2.8, 11.6), 2)
def webfoot():
    tube('teal', [(-4, 25, 0), (-4, 10, 0), (-2, -4, 2)], [7, 6, 6.6], round_=False); plate('lgreen', sm([(-7, -1, 1), (-25, -17, 1), (-13, -18), (-3, -24, 1), (8, -20), (22, -19, 1), (8, -1, 1)]), 1.8, z=2)
    for x, y in ((-24, -16), (-3, -23), (21, -18)): tube('teal', [(-1, -3, 4), (x * .55, y * .6, 6), (x, y, 5)], [5, 3.6, 2.7]); ridge('bone', [(x - 2.4, y), (x * 1.12, y - 5.4), (x + 2.4, y)], 1.8, 2, z=6)
    ridge('dteal', [(-9, 21), (-19, 20), (-10, 8)], 2, 4)
def scales():
    for r, (y, xs) in enumerate(((-15, (-8, 8)), (-5, (-16, 0, 16)), (5, (-24, -8, 8, 24)), (15, (-16, 0, 16)))):
        for k, x in enumerate(xs): S_ = [(0, 9), (-8, 7), (-9, -2), (-6, -8), (0, -12, 1), (6, -8), (9, -2), (8, 7)]; P(lambda: (puff('dred', sm(S_), 4, 5), puff('red' if r % 2 else 'crimson', sm([(a * .8, b * .8 + .4, *q) for a, b, *q in S_]), 4, 5, z=1.6)), x, y, 1, z=r * 5)
def lips():
    puff('red', sm([(-25, 4, 1), (-9, 14), (0, 9, 1), (9, 14), (25, 4, 1), (10, 3), (0, 2), (-10, 3)]), 5, 5); puff('crimson', sm([(-25, 4, 1), (-11, -4), (0, -6), (11, -4), (25, 4, 1), (13, -11), (0, -15), (-13, -11)]), 5, 5, z=1); puff('black', sm([(-20, 3, 1), (0, 4), (20, 3, 1), (0, -8)]), 1.4, 2, z=-1); box('white', (0, 1, 1), (9, 2.4, 1.6))
    [ridge('white', [(s * 6, 4), (s * 9, -13), (s * 12.6, 4)], 2.8, 3, z=5) for s in (-1, 1)]; P(drop, 9, -20, .28, z=6)
def thorns():
    torus('dgreen', (0, 0), 16, 3, rx=0); tube('green', [(18 * cos(a) + 2 * cos(a * 4), 16 * sin(a) + 2 * sin(a * 4), 4 * sin(a * 4)) for a in range(0, 360, 15)], 1.9, closed=True)
    for a in range(10, 370, 36): P(lambda: ridge('sand', [(-3, 17), (1.4, 27), (3, 17)], 2, 2), 0, 0, 1, a, z=2)
    def rose(): [ball('crimson', (5.6 * cos(a), 5.6 * sin(a), 0), (5, 5, 4)) for a in range(0, 360, 60)]; ball('red', (0, 0, 3), 5); torus('crimson', (0, 0, 6.6), 2.4, .9, 0, 300)
    P(rose, -11, -13, 1, z=7)
def spiritman():
    ball('lblue*', (0, 12), (9.4, 10, 9)); puff('lblue*', sm([(-9, 3), (-16, -2), (-18, -14), (-20, -25, 1), (-10, -19), (-3, -27, 1), (5, -19), (14, -27, 1), (17, -14), (16, -2), (9, 3)]), 7, 9); [ball('navy', (s * 3.6, 12.6, 8.4), (2, 2.8, 1.2)) for s in (-1, 1)]; ball('navy', (0, 6, 8.2), (1.7, 2.2, 1.2))
def triad(): torus('steel', (0, -2), 16, 1.5); P(flame, 0, 15, .46, z=5); P(snow, -15, -12, .42, z=5); P(zap, 15, -12, .46, -12, z=5)
def orbs3(): [P(orb, x, y, .42, z=5) for x, y in ((0, 14), (-14, -11), (14, -11))]
def clock(): cyl('gold', (0, 0, -4), (0, 0, 3), 20); cyl('cream', (0, 0, 2), (0, 0, 4), 16); tube('black', [(0, 0, 5), (0, 11, 5)], 1.8); tube('black', [(0, 0, 5), (8, -4, 5)], 1.8); ball('gold', (0, 0, 5), 2.4); cyl('gold', (0, 19), (0, 25), 4)
def gauntlet():
    fist('dsteel', 'dpurple', 'gold'); [ball('gold', (x, h, 7.6), 2.4) for x, h in ((-8.2, 12), (-2.8, 14), (2.7, 13.6), (8, 11.4))]; ball('blue*', (0, -19, 9), 4)
def shockring(c='lblue'): [torus(c + '*', (0, 0), r, t, rx=66) for r, t in ((27, 1.5), (18, 1.9))]
def trap(): lathe('grey', [(11, -22), (13, -20), (16, 8), (18, 10), (18, 13), (15, 13)]); torus('dsteel', (0, 2), 15.4, 1.2, rx=90); torus('dsteel', (0, -13), 13.8, 1.2, rx=90); P(lambda: cyl('green*', (0, 0), (0, 1.4), 15.4), 0, 12.6); [tube('green', [(x, 13, z), (x, y, z + 1.4)], [2.4, 3.2]) for x, y, z in ((-9, 2, 13.4), (1, -8, 16), (9, 4, 13.4))]
def rune(c='lblue'): tube(c + '*', [(0, 7, 0), (0, -7, 0)], .9); tube(c + '*', [(0, 6, 0), (3.6, 2, 0), (0, -1, 0)], .9, soft=False)

# ------------------------------------------------------------------------------------------------ the icons
def many(fn, L, **kw): [P(fn, *q, **kw) for q in L]
I = {
    # stat upgrades
    'hp': lambda: (P(heart, -2, 2, 1.06, ry=14), P(plus, 15, -14, .56, z=16, c='green')),
    'dmg': lambda: P(sword, 0, 0, 1.06, -45, 0, 0),
    'dr': lambda: P(breastplate, 0, 0, 1.04, ry=-16),
    'dur': lambda: P(hourglass, 0, 0, .96, -12, 0, 12),
    'energy': lambda: (P(crystal, -3, 2, .98, 8), P(crystal, -15, -9, .56, 24, z=4, c='blue', h='lblue'), P(crystal, 13, -9, .62, -20, z=6, c='blue', h='lblue')),
    # neutral perks
    'boots': lambda: (P(boot, 7, -1, .9, ry=-14), P(wing, -10, 9, .54, 0, 180, z=10)),
    'flame': lambda: (P(boot, 2, 6, .76, ry=-14, c='dwood', sole='black'), many(flame, [(-16, -14, .46), (16, -15, .42), (0, -16, .52, 0, 0, 0, 12)])),
    'thunder': lambda: (P(boot, 7, 0, .86, ry=-14, c='navy', sole='black'), P(zap, -14, 2, .84, 12, z=10)),
    'heal': lambda: (P(plus, 0, 0, 1.14, 0, 20, 12), many(plus, [(18, 17, .26, 0, 0, 0, 8), (-19, -16, .22, 0, 0, 0, 8)], c='lgreen*')),
    'flameA': lambda: (P(flame, -13, -4, .72, 14), P(flame, 13, -4, .72, -14), P(flame, 0, 1, .98, z=8), P(skull, 0, -11, .44, z=22, c='black', e='yellow*')),
    'thorns': lambda: P(thorns, 0, 0, .92),
    'dog': lambda: P(dog, 0, 0, 1),
    'drake': lambda: P(dragon),
    'spirit': lambda: (P(spiritman, 0, 0, .98, ry=-12), P(sword, 16, -3, .6, -28, z=10, b='lblue*', h='blue*', g='blue*')),
    'icy': lambda: (P(hand, 0, -2, .94, 8, c='lblue', nail=None, cuff='navy'), P(snow, 2, -7, .44, z=12, c='white*')),
    'effic': lambda: (P(cycle, 0, 0, .96, 0), P(crystal, 0, 0, .66, -10, z=8)),
    'hammer': lambda: P(hammer, 0, 0, .98, -32, -24, 10),
    'berserk': lambda: P(berserker),
    'gravebell': lambda: P(bell, 0, 0, .98, 14, 0, 8),
    'evade': lambda: P(ninja, -2, -1, .98, 0, -16),
    'mecheye': lambda: P(mecheye, 0, 0, .96, 0, -20, 10),
    'poison': lambda: (P(hand, -4, 0, .92, 10, c='green', nail='dgreen'), P(drop, 15, -14, .46, z=12, c='lgreen')),
    'kraken': lambda: (P(tentacle, -13, -2, .8, 8), P(tentacle, 15, -3, .8, -6, 180), P(tentacle, 2, 2, .96, 0, z=8)),
    'blessing': lambda: (P(fist, 0, -2, .9), P(zap, -17, 4, .52, 16, z=10, c='lblue'), P(zap, 17, 4, .52, -24, z=10, c='lblue')),
    'mirror': lambda: P(mirror, 0, 0, .98, -28, 16),
    'magicskin': lambda: (P(shield, 0, 0, .98, 0, 18, 0, c='lblue*', rim='blue*', em=None), P(spiritman, 0, 0, .54, z=14)),
    'decoy': lambda: P(strawman, 0, -1, .98, 0, -12),
    'emp': lambda: (P(lambda: torus('lilac*', (0, 0), 27, 1.2, rx=72), 0, -5, .9), P(cube, 0, 1, .86, z=4)),
    # wings
    'demon': lambda: P(batwing, 0, -1, .98), 'angel': lambda: P(wing, -4, 1, .9, 8), 'celestial': lambda: (P(wing, -4, 1, .9, 8, c='lblue*', d='blue*'), P(lambda: ridge('white*', star(4, 12, 3), 2, 4), 14, -14, .8, z=10)),
    # boss perks
    'guard': lambda: P(shield, 0, 0, 1.02, 0, 22, 4),
    'necro': lambda: P(book, 0, 0, .98, -6, c='dpurple', em='eye'),
    'ankh': lambda: (P(rays, 0, 0, .98), P(ankh, 0, 0, .92, 0, 16)),
    'vamp': lambda: P(lips, 0, 4, 1),
    'shroud': lambda: P(hood, 0, 0, .98, 0, -14),
    'agility': lambda: (P(paw, -2, -2, .92, 12), P(slash, 4, 2, 1, 20, z=10, w=5), P(slash, -3, 6, .9, 24, z=12, w=4)),
    'monhand': lambda: P(monsterhand),
    'hex': lambda: P(witch, 0, 0, .98, 0, -16),
    'ventdoll': lambda: P(puppet, 0, 2, .98, 0, -14),
    'dream': lambda: (P(tentacle, -18, -7, .6, 14), P(tentacle, 18, -7, .6, -14, 180), P(eye, 0, 3, .94, z=10, c='yellow', lid='teal')),
    'helper': lambda: P(pumpkin, 0, 0, 1.06, 0, -12, 10),
    # perks of the road
    'stone': lambda: (P(rays, 0, 0, .94, c='gold'), P(gemstone, 0, 0, .9, -8, z=6)),
    'stoneform': lambda: P(gargoyle, 0, -1, .98, 0, -14),
    'deathtouch': lambda: (P(hand, 0, -1, .96, 8, c='bone', nail='black'), P(skull, 1, -8, .4, z=14, c='black', e='red*')),
    'frenzy': lambda: (P(drop, 0, 3, 1.02, c='crimson'), P(skull, 0, -5, .58, z=12), P(claws, 16, 14, .36, 0, z=14, c='white*')),
    'lurkfeet': lambda: (P(water, 0, -15, .88, 0, 0, 24, c='blue'), P(webfoot, 1, 2, .92, 0, -8, z=14)),
    # John
    'blade': lambda: (P(sword, 0, 0, 1, 45), P(sword, 0, 0, 1, -45, z=8)),
    'mastery': lambda: P(crossbow, 0, 0, .98, -38, -14),
    'riposte': lambda: (P(shield, -5, -3, .86, 0, 18), P(sword, 6, 4, .9, -40, z=16)),
    'skyward': lambda: (P(sword, -7, 0, .96, -14), P(up, 15, 0, .76, z=8)),
    'quickload': lambda: (P(cycle), P(arrow, 0, 0, .74, -45, z=8)),
    'shockwave': lambda: (P(sword, -12, 4, .84, 168), many(slash, [(-10, -9, .84), (0, -9, 1, 0, 0, 0, 3)], c='lblue', w=7, a0=-50, a1=62)),
    'tripleshot': lambda: (P(arrow, -6, 0, .88, 24), P(arrow, 6, 0, .88, -24, z=2), P(arrow, 0, 1, .98, 0, z=8, tip='gold', fl='dgreen')),
    'goldensword': lambda: (P(rays, 0, 0, .98, c='orange'), P(sword, 0, 0, 1, -45, z=8, b='yellow', h='gold', g='crimson', w=5.4)),
    'fallingstar': lambda: (P(burst, 0, -12, .8, a='blue', b='lblue'), P(sword, 0, 4, .88, 180, z=12)),
    'explobolts': lambda: (P(burst, 10, 10, .72), P(arrow, -4, -4, .92, -45, z=12)),
    # Jane
    'pointblank': lambda: (P(target, -4, -4, .88, 0, 18, 10), P(bullet, 11, 11, .68, 135, z=14)),
    'ricochet': lambda: (P(lambda: tube('yellow*', [(-25, 15, 0), (-4, -15, 0), (10, 4, 0)], [.5, 1.8, 2.4], soft=False), z=-2), P(burst, -4, -17, .44), P(bullet, 12, 9, .78, -35, z=8), P(lambda: box('dsteel', (0, 0), (24, 2.6, 7)), 0, -23, 1)),
    'steelboots': lambda: (P(speed, -14, -4, .7, z=-4), P(boot, 4, 0, 1, 0, -14, c='dsteel', sole='black', plate_='steel')),
    'heavynades': lambda: (P(burst, 0, 0, 1), P(grenade, 0, -1, .86, -14, z=14)),
    'extmag': lambda: (P(magazine, -7, -3, .92, 8, -14), many(bullet, [(14, 11, .5, 0), (14, -12, .5, 0)])),
    'boomstick': lambda: (P(burst, 13, 13, .6), P(rifle, -3, -3, .98, -45, z=10)),
    'demolition': lambda: (P(dynamite, -3, -3, .96, 8, -14), P(burst, 14, 16, .38, z=16)),
    'shocktrooper': lambda: (P(fist, -7, -5, .8, 10, cuff='olive'), P(bullet, 13, 9, .68, -40, z=8), P(speed, 1, 20, .36, 0, z=4, c='yellow')),
    'carpetbomb': lambda: (many(flame, [(-16, -14, .5), (16, -14, .5), (0, -15, .58, 0, 0, 0, 6)]), many(grenade, [(-15, 9, .46, 18, 0, 0, 10), (15, 9, .46, -18, 0, 0, 10), (0, 13, .52, 0, 0, 0, 14)])),
    'bulletstorm': lambda: (many(speed, [(-16, 13, .42, 30), (-14, -12, .42, 30), (2, -3, .42, 30)], c='yellow'), many(bullet, [(5, 15, .52, -60, 0, 0, 6), (15, -2, .56, -60, 0, 0, 8), (1, -14, .52, -60, 0, 0, 6)])),
    # Jones
    'battlemage': lambda: (P(staff, 0, 0, .98, -42), P(sword, 0, 0, .98, 42, z=8, b='lblue*', h='blue')),
    'clear': lambda: P(mind),
    'runedstaff': lambda: (P(staff, -10, 0, .98, 8), many(orb, [(9, 16, .3), (16, 0, .34), (9, -16, .3)])),
    'stormgaunt': lambda: (P(gauntlet, -4, -2, .94, 0, 10), P(zap, 15, 9, .66, -18, z=12, c='lblue')),
    'weaver': lambda: P(triad, 0, 0, 1.02),
    'chargedstaff': lambda: (P(staff, 0, 0, 1.02, c='yellow'), P(zap, -15, 7, .56, 14), P(zap, 15, 7, .56, -24)),
    'overflow': lambda: (P(cycle, c='lilac'), P(orb, 0, 0, .58, z=8)),
    'runeblade': lambda: (P(sword, 0, 0, 1.06, -45, z=8, b='lblue*', h='purple', w=6), P(rune, 4, 4, .9, -45, z=14, c='blue'), P(rune, -12, 12, 1.5, 0, c='lilac'), P(rune, 13, -12, 1.5, 0, c='lilac')),
    'stormeye': lambda: (P(tornado, 0, 0, 1), P(eye, 0, 14, .46, z=26, c='blue'), P(zap, 14, -12, .5, -10, z=16)),
    'archmage': lambda: (P(orb, -9, 9, .62), P(fireball, 6, -6, .84, -45, z=10)),
    # Jaggy
    'sharpclaws': lambda: P(paw, 0, -3, 1),
    'wolf': lambda: P(wolf, 0, 0, 1.04),
    'lonewolf': lambda: (P(moon, 0, 0, 1.04, c='lblue', d='blue'), P(wolf, 0, -3, .78, z=14, c='dgrey', d='black')),
    'fullmoon': lambda: (P(moon, 0, 0, 1.04), P(claws, 0, 0, .78, -8, z=14, c='crimson')),
    'packleader': lambda: (P(wolf, -14, -7, .56, ry=24), P(wolf, 14, -7, .56, ry=-24), P(wolf, 0, -3, .82, z=14, ry=0), P(crown, 0, 18, .44, z=24)),
    'savageleap': lambda: (P(claws, -8, 7, .7, -14, c='crimson'), P(paw, 6, -5, .8, -32, z=10)),
    'callwild': lambda: P(howl),
    'ripntear': lambda: (P(claws, -1, 2, 1.02, c='crimson'), many(drop, [(15, -15, .36, 0, 0, 0, 8), (-18, 12, .24, 0, 0, 0, 8)])),
    'alpha': lambda: (P(crescentmoon, -4, 5, .98), P(wolf, 3, -4, .9, z=12, c='dgrey', d='black', e='red')),
    'endlesspack': lambda: (P(ghostwolf, 9, 7, .76), P(wolf, -6, -5, .8, z=18)),
    # Jerome
    'judgement': lambda: (P(burst, 0, 0, 1.02, a='orange', b='yellow'), P(cross, 0, 0, .84, 0, 14, z=12, c='white')),
    'guidinglight': lambda: (P(speed, -11, -11, .8, 45, c='gold'), P(lambda: (ridge('yellow*', [(0, 27), (-7, 9), (-2, 11), (-2, -24), (2, -24), (2, 11), (7, 9)], 3, 4), ball('white*', (0, 13, 3), 3.4)), 4, 4, .98, -45, z=6)),
    'heavyscript': lambda: P(book, 0, 0, 1.02, -8),
    'restore': lambda: (P(cycle, 0, 0, 1, c='yellow'), P(heart, 0, -1, .72, z=8), P(cross, 0, 0, .32, z=16)),
    'radiance': lambda: (P(beam, 0, 0, 1.2, -45, z=-2), P(cross, 0, 0, .8, 0, 14, z=14, c='white')),
    'absolution': lambda: (P(rays, 0, 0, 1), P(skull, 0, -4, .74, z=6), P(lambda: torus('gold*', (0, 0), 14, 2.2, rx=68), 0, 15, 1, z=12)),
    'guardangel': lambda: P(angel, 0, 0, .98),
    'lastjudge': lambda: (P(beam, 0, 0, 1, z=-4), P(sword, 0, 0, .9, 180, z=10, b='steel', h='gold', g='crimson')),
    'grace': lambda: (P(shield, 0, 0, 1.02, 0, 16, c='lblue', rim='gold', em=None), P(heart, 1, 1, .5, z=14)),
    'heavenhost': lambda: (P(angel, -13, 7, .58), P(angel, 13, 7, .58), P(angel, 0, -6, .74, z=14)),
    # Juno
    'crit': lambda: (P(target, -2, -2, .96, 0, 16, 10), P(shuriken, 5, 5, .62, 20, z=16)),
    'bounceknife': lambda: (P(lambda: tube('pink*', [(-24, 18, 0), (-13, -14, 0), (1, 12, 0), (13, -11, 0)], [.6, 1.8, 2, 2.2], soft=False), z=-2), P(shuriken, 12, -10, .62, 15, z=8), P(shuriken, 1, 13, .44, 30, z=6), P(shuriken, -14, -13, .36, 0, z=4)),
    'quickhands': lambda: (P(speed, -14, 0, .84, c='pink'), P(kunai, 6, 9, .78, -80, z=6), P(kunai, 6, -9, .78, -100, z=10)),
    'shadowdance': lambda: (P(smoke, -2, -7, .98), P(kunai, 5, 6, .86, -40, z=14)),
    'pockets': lambda: (P(kunai, -8, 13, .56, 14), P(shuriken, 8, 14, .44, 10), P(pouch, 0, -5, .9, z=8)),
    'backstab': lambda: (P(back, -7, 0, 1), P(kunai, 11, 5, .84, 132, z=16), P(drop, 2, -15, .26, z=18)),
    'steelring': lambda: (P(lambda: torus('pink*', (0, 0), 11, 1.8), 0, 0, 1), [P(shuriken, 19 * cos(a), 19 * sin(a), .32, a, z=6) for a in range(30, 390, 60)]),
    'thousandcuts': lambda: ([P(slash, 0, 0, 1.02, a, z=i * 2, c=c, w=6, a0=0, a1=130) for i, (a, c) in enumerate(((0, 'white'), (125, 'pink'), (240, 'white')))], P(kunai, 0, 0, .74, -45, z=14)),
    'onenight': lambda: (P(crescentmoon, -3, 1, 1.02, c='lblue'), P(ninja, 6, -4, .62, 0, -16, z=12)),
    'bladerain': lambda: (many(shuriken, [(-13, 9, .48, 10), (13, 12, .48, 30), (1, -4, .56, 20, 0, 0, 6)]), many(drop, [(-14, -12, .3), (14, -9, .3), (2, -21, .26, 0, 0, 0, 8)], c='lgreen')),
    # Jragon
    'moltenedge': lambda: (P(flame, 9, 7, .78, -10), P(axe, -5, -2, .98, -18, z=10, glow='orange*')),
    'greatfire': lambda: P(fireball, 2, -2, 1.06, -40),
    'scales': lambda: P(scales, 0, 0, .76),
    'hellfire': lambda: (P(flame, 0, 4, 1.04), P(skull, 0, -8, .62, z=16)),
    'moltencore': lambda: (P(lambda: (lathe('dwood', [(25, -5), (24, 1), (18, 3), (16, 1)]), P(lambda: cyl('lava*', (0, 0), (0, 1), 17), 0, 1.4)), 0, -14, 1, 0, 0, 24), P(flame, 0, 4, .8, z=12)),
    'stoke': lambda: (P(flame, 5, 3, .98), P(axe, -9, -4, .76, 18, z=14), P(up, 17, -13, .42, z=16, c='yellow')),
    'wildfire': lambda: (P(burst, 0, 0, 1.04, a='red', b='orange'), many(flame, [(-16, 8, .42), (16, 8, .42), (0, 15, .46)]), P(skull, 0, -6, .7, z=14)),
    'earthsplit': lambda: (P(crack, 0, -15, 1, 0, 0, -20), many(flame, [(12, -5, .48, 0, 0, 0, 4), (20, -10, .3, 0, 0, 0, 8)]), P(axe, -6, 6, .78, -146, z=12)),
    'eternal': lambda: (P(cycle, c='yellow'), P(flame, 0, 0, .7, z=8)),
    'dragonbreath': lambda: many(fireball, [(2, 14, .54, 14), (4, -14, .54, -14), (2, 0, .66, 0, 0, 0, 8)]),
    # Jracula
    'taste': lambda: (P(drop, 0, -1, 1.02), many(drop, [(-18, 10, .4, 14), (18, 10, .4, -14)])),
    'hungrybats': lambda: (P(bat, 0, 5, 1.02), P(drop, 0, -16, .42, z=10)),
    'nothinglose': lambda: P(brokenheart),
    'bloodpact': lambda: P(chalice, 0, 0, 1, 0, 0, 14),
    'twinbats': lambda: (P(bat, -6, 11, .78, 10), P(bat, 7, -10, .84, -10, z=8, c='dred', d='red')),
    'bloodfeast': lambda: (P(drop, -3, 0, 1.02), P(claws, 6, 4, .74, 0, z=16, c='bone')),
    'vthrall': lambda: (P(coffin, 0, 0, .96, 0, 18), P(drop, 13, -14, .44, z=16)),
    'undying': lambda: (P(coffin, -2, -2, .94, 10, 16, em=False), P(heart, -1, 2, .44, z=16), P(bat, 13, 14, .48, -10, z=16)),
    'bloodlord': lambda: (many(drop, [(-15, -9, .56), (15, -9, .56), (0, -11, .72, 0, 0, 0, 8)]), P(crown, 0, 14, .72, z=12)),
    'lordbats': lambda: (P(bat, 0, 15, .6), P(bat, -13, -8, .56, 12, z=4), P(bat, 13, -8, .56, -12, z=4), P(crown, 0, -1, .4, z=14)),
    # Jacques
    'duellist': lambda: (P(rapier, 0, 0, .98, 42), P(rapier, 0, 0, .98, -42, z=8)),
    'anchor2': lambda: (P(anchor, 8, 6, .8, -14, c='dsteel'), P(anchor, -6, -4, .92, 10, z=10, c='gold')),
    'footwork': lambda: (P(speed, -15, -8, .6), P(boot, 1, -2, .88, 0, -14), P(rapier, 11, 9, .62, -50, z=14)),
    'reelin': lambda: (P(rope, 8, 9, .8), P(hook, 0, -3, .94, -14, z=12)),
    'deadweight': lambda: (P(weight, 0, -4, .9), P(chainlinks, 9, 17, .74, -48, n=2)),
    'opening': lambda: (P(shield, -3, -2, .92, 0, 16, c='crimson', rim='dsteel', em=None), P(rapier, 7, 6, .94, 135, z=18)),
    'undertow': lambda: (P(anchor, 2, 7, .84, -18), P(waves, 0, -13, 1, z=10)),
    'masterthrust': lambda: (P(burst, 13, 13, .58, a='blue', b='lblue'), P(rapier, -2, -2, 1.1, -45, z=10)),
    'keelhaul': lambda: (P(chainlinks, 15, 12, .8, -50, n=3), P(skull, 9, -7, .56, z=2), P(hook, -3, 0, .98, 0, z=14)),
    'unmoored': lambda: (P(lambda: puff('green*', sm([(0, -25), (-15, -18), (-22, -3), (-17, 12), (-10, 8), (-7, 26, 1), (2, 14), (8, 25, 1), (13, 9), (20, 16, 1), (22, -4), (15, -18)]), 4, 6), z=-4), P(anchor, 0, -2, .84, -10, z=10, c='dteal')),
    # Jasper
    'volatile': lambda: (P(burst, 0, 0, 1.04), P(flask, 0, -2, .82, -10, z=14, c='red')),
    'stocktake': lambda: (P(flask, -9, 0, .8, 12, c='orange'), P(flask, 9, -2, .84, -10, z=16, c='purple')),
    'goggles': lambda: P(goggles, 0, 0, .9, -8, -12, 8),
    'lasting': lambda: (P(flask, -6, 2, .9, 8), P(clock, 11, -11, .6, 0, -12, z=18)),
    'rushed': lambda: (P(speed, -14, -3, .86), P(flask, 5, 0, .92, -24, z=8)),
    'chainreact': lambda: (P(flask, -11, -6, .7, 8), P(flask, 11, 4, .7, -8, c='orange'), P(zap, 0, 2, .62, -50, z=18)),
    'contaminated': lambda: (P(trap, 0, -3, .9), P(skull, 0, 13, .46, z=10, c='lgreen')),
    'critmass': lambda: (P(burst, 0, 0, 1.08, a='crimson', b='orange', n=11), P(burst, 0, 0, .62, 15, z=6, a='yellow', b='white'), P(beaker, 0, 0, .66, -8, z=18)),
    'formula': lambda: P(formula),
    'clearshelf': lambda: (P(flask, -14, 6, .54, 26), P(beaker, 14, 7, .54, -22), P(flask, 0, -7, .66, 0, z=12, c='purple')),
    # Jackson
    'sharphoe': lambda: (P(hoe, -2, -2, 1, -14, z=8), P(glint, 17, 15, .8, z=16), P(glint, -16, 10, .5, z=16)),
    'longrope': lambda: P(lasso, 0, 0, 1),
    'groundbreak': lambda: (P(shards, 2, -13, 1), P(hoe, -3, 5, .86, -150, z=12)),
    'chain': lambda: (P(wheat, 4, 0, 1, -14), P(hoe, -4, 0, .9, 24, z=10)),
    'hogtie': lambda: P(hogtied),
    'reap': lambda: (P(cycle, c='yellow'), P(hoe, 0, 0, .74, -35, z=8)),
    'crackwhip': lambda: (P(burst, 14, 15, .44), P(whip, -2, -1, 1, z=10)),
    'grimharvest': lambda: (P(scythe, -3, 0, .98, -6), P(skull, 8, -9, .6, z=12)),
    'endlessharv': lambda: (P(cycle, c='yellow'), P(wheat, 0, 0, .7, z=8)),
    'borntoride': lambda: P(horseshoe, 0, 0, .98, -12, 14),
    # Jupiter
    'stormfists': lambda: (P(fist, 8, 2, .7, -10), P(fist, -8, -3, .78, 10, z=14), P(zap, 1, 14, .44, -14, z=30), P(zap, 18, -14, .4, -14, z=26)),
    'chainbolt': lambda: P(chained),
    'thunderstep': lambda: (P(boot, 4, 2, .9, 0, -14, c='blue', sole='navy'), P(zap, -15, -3, .6, 14, z=10), P(zap, 10, -15, .36, -70, z=14)),
    'shock': lambda: (P(lambda: [torus('lblue*', (0, 0), 24, 1.5, a, a + 62) for a in (0, 90, 180, 270)]), P(zap, 0, 0, .9, -6, z=6)),
    'conductor': lambda: (P(lambda: (cyl('wood', (0, -26), (0, -10), 3), cyl('steel', (0, -10), (0, 14), 1.9), torus('gold', (0, -4), 4.4, 1.4, rx=90), torus('gold', (0, 2), 4.4, 1.4, rx=90), ball('gold', (0, 17), 5.4)), -5, -3, .98, 14), P(zap, 11, 8, .78, -26, z=10)),
    'discharge': lambda: (P(burst, 0, 0, 1.04, a='blue', b='lblue', n=8), P(orb, 0, 0, .56, z=12), P(zap, 16, 14, .36, -40, z=14), P(zap, -16, -14, .36, -40, z=14)),
    'overload': lambda: (P(burst, 0, 0, 1.04, a='blue', b='lblue'), P(skull, 0, -1, .76, z=10, e='yellow*'), P(zap, 15, 13, .46, -20, z=26)),
    'heavenfists': lambda: (P(cloud, 0, 15, .92), P(zap, -13, -2, .62, 6, z=6), P(zap, 14, -2, .62, -12, z=6), P(fist, 0, -10, .68, z=14)),
    'stormheart': lambda: (P(heart, 0, 0, 1.08, 0, 12, c='blue'), P(zap, 0, 0, .78, -6, z=16)),
    'wrathless': lambda: (P(beam, 0, 0, 1.2, -45, c='blue'), P(zap, 0, 0, 1, -18, z=12)),
}
# ---- pictures that are a model of their own
def glint(): ridge('white*', star(4, 12, 2.6), 2, 4)
def dog():
    def h():
        ball('tan', (0, 5), (14, 13, 12)); ball('cream', (0, -3, 9), (8.4, 7, 8)); ball('black', (0, .4, 17), (4, 3, 2.6)); tube('black', [(-5, -5, 15.4), (0, -4, 17.4), (5, -5, 15.4)], 1); puff('pink', sm([(-3, -5), (-3, -11), (0, -13), (3, -11), (3, -5)]), 2, 2, z=14); ball('cream', (0, 13, 9), (2.4, 6, 3))
        for s in (-1, 1): puff('wood', sm([(s * 7, 17), (s * 17, 17), (s * 21, 4), (s * 17, -7), (s * 12, 2)]), 4, 5, z=3); ball('black', (s * 5.6, 6, 11), (2.3, 2.9, 1.4)); ball('white*', (s * 5.6 - .8, 7.2, 12.4), .9)
        torus('crimson', (0, -10), 10, 2.6, rx=80); ball('gold', (0, -16, 10), 3.6)
    P(h, 0, 1, 1.06, 0, -18, 4)
def berserker():
    def h():
        ball('dred', (0, 0), (16, 18, 14)); tube('crimson', [(0, 2, 13), (0, -5, 17)], [2.4, 3.4]); puff('black', sm([(-9, -7), (0, -5.4), (9, -7), (8, -13), (0, -15), (-8, -13)]), 2, 3, z=11.6)
        for s in (-1, 1): ridge('yellow*', [(s * 2.6, 2), (s * 11, 6), (s * 9, .4)], 2, 2, z=12); tube('black', [(s * 1.6, 4, 15), (s * 12, 10, 11)], 2); tube('bone', [(s * 12, 11, 0), (s * 20, 13, 0), (s * 22, 24, 0)], [4, 3.4, .8]); ridge('white', [(s * 3.6, -14), (s * 5.4, -6), (s * 7.4, -13)], 1.6, 1.6, z=14)
        for x in (-2, 2): box('white', (x, -7.6, 14), (1.7, 1.6, 1), bev=.3)
    P(h, 0, -1, 1, 0, -18, 4)
def monsterhand():
    P(hand, 0, 1, .98, 42, c='olive', nail='black'); P(lambda: (torus('dolive', (0, -13), 7.6, 1, rx=90), *[box('black', (x, -13, 7.6), (.7, 3, .8), bev=.2) for x in (-4, 0, 4)], cyl('bone', (0, -31), (0, -24), 2.6), ball('bone', (-2, -31), 3), ball('bone', (2, -31), 3)), 0, 1, .98, 42); P(lambda: [box('black', (x, 0, 6), (.7, 2.6, .8), bev=.2) for x in (-3, 0, 3)] + [box('black', (0, 0, 6), (5, .7, .8), bev=.2)], 1, 1, 1, 20, z=3)
def mind():
    ball('ice', (0, 0), (9, 9, 9)); ball('white*', (-3, 3, 8), 2.4); [P(lambda: ridge('lblue*', crescent(24, 7, 0, 150), 3, 4), 0, 0, 1, a) for a in (20, 200)]; [P(lambda: ridge('blue*', crescent(16, 4, 0, 130), 2, 3), 0, 0, 1, a, z=3) for a in (110, 290)]
def howl():
    """a wolf from the side, its nose in the air"""
    def h():
        tube('fur', [(-9, -26, 0), (-9, -12, 0), (-3, 1, 0)], [12, 10, 9]); tube('tan', [(0, -26, 4), (0, -14, 6), (4, -5, 5)], [7, 6, 4]); ball('fur', (-2, 4), (10, 9, 9)); tube('fur', [(2, 6, 0), (9, 14, 0), (14, 22, 0)], [7, 5, 3.4]); tube('tan', [(5, 0, 0), (13, 7, 0), (19, 13, 0)], [4.4, 3, 1.9]); ball('black', (15, 24), 2.7); ridge('dfur', [(-4, 11), (-20, 15), (-10, 1)], 3, 5, z=6); ball('yellow*', (4, 9, 8), (2.2, 1.3, 1)); [ridge('dfur', [(x, y), (x - 9, y - 6), (x + 2, y - 9)], 3, 4, z=5) for x, y in ((-12, -3), (-15, -12))]
        ridge('white', [(13, 12), (12, 16.4), (15.4, 14)], 1, 1, z=3)
    P(h, -4, -2, .9); P(soundwaves, 15, 13, .5, 45, z=4)
def smoke(c='dpurple', d='purple'): [ball(c if k % 2 else d, (x, y, z), r) for k, (x, y, z, r) in enumerate(((-14, -4, 0, 9), (13, -6, 0, 9.6), (-5, 6, -2, 10), (7, 5, -3, 9), (0, -8, 5, 9), (-18, 7, -4, 5), (-9, -11, 4, 7), (18, 5, -4, 4.6)))]
def back(): ball('dgrey', (0, 13), (8.6, 9.4, 8)); puff('dgrey', sm([(-6, 4), (-15, 0), (-17, -12), (-16, -25, 1), (16, -25, 1), (17, -12), (15, 0), (6, 4)]), 8, 11); tube('black', [(0, 1, 8), (0, -22, 8.6)], .9)
def brokenheart():
    L = [(0, 12, 1), (-10, 19), (-19, 15), (-21, 4), (-13, -9), (0, -22, 1)]; Z = [(-4, -12, 1), (3, -5, 1), (-4, 3, 1)]
    P(lambda: puff('crimson', sm(L + Z), 8, 10), -3, 0, 1, 6); P(lambda: puff('red', sm([(-x, y, *q) for x, y, *q in L][::-1] + [(0, 12, 1), (-4, 3, 1), (3, -5, 1), (-4, -12, 1)][:0] + [(-4 + 1, 3, 1), (4, -5, 1), (-3, -12, 1)]), 8, 10), 4, 0, 1, -8); P(claws, 0, 2, .6, 0, z=14, c='bone')
def formula():
    P(flask, 0, 0, 1.04, c='blue'); P(lambda: (puff('orange', sm([(0.4, -20, 1), (15, -20), (15.4, -16), (8.4, -3.4, 1), (0.4, -5, 1)]), 2.6, 3), ball('yellow*', (6, -14, 3), 1.9)), 0, 0, 1.04, z=15.4); P(lambda: ridge('yellow*', star(4, 12, 3), 2, 4), 15, 14, .8, z=10); P(lambda: ridge('yellow*', star(4, 12, 3), 2, 4), -17, 5, .5, z=10)
def wheat():
    for x, a in ((-7, 16), (7, -16), (0, 0)):
        def s():
            tube('dsand', [(0, -26, 0), (0, 10, 0)], 1.2); [ball('gold', (d * 3.2, y, 1), (2.5, 4.4, 2.6), rz=-d * 24) for y in (2, 8, 14) for d in (-1, 1)]; ball('gold', (0, 21), (2.6, 5, 2.6))
        P(s, x * .4, 0, 1, a, z=6 if x == 0 else 0)
    box('crimson', (0, -11, 5), (5.6, 2.4, 4))
def hogtied():
    def w(): tube('sand', [(-16, 0, 0), (16, 0, 0)], 2.6)
    [P(tube, 0, 0, 1, m='sand', pts=p, r=2.9) for p in ([(-26, -12, 0), (-10, -6, 0), (8, 7, 4), (17, 14, 2), (22, 5, 0), (12, -2, -3), (-6, 3, -4), (-14, 12, -2), (-22, 9, 0), (-18, -1, 2), (-4, -4, 5), (14, -7, 4), (26, -13, 0)],)]
    [ball('dsand', q, 3.6) for q in ((-26, -12, 0), (26, -13, 0))]; [torus('sand', (x, 1.6, 2), 7, 2.3, ry=78, rz=8) for x in (-3.4, 1, 5.4)]
def chained():
    p = [(-17, 15, 0), (6, 9, 0), (-7, -6, 0), (17, -16, 0)]
    for a, b in zip(p, p[1:]):
        d = np.array(b) - np.array(a); n = np.array((-d[1], d[0], 0)) / np.hypot(d[0], d[1]); q = [np.array(a), np.array(a) + d * .4 + n * 4, np.array(a) + d * .55 - n * 4, np.array(b)]; tube('yellow*', q, [2, 2.4, 2.4, 2], soft=False)
    [(ball('blue*', q, 6.4), ball('lblue*', (q[0] - 1, q[1] + 1, 5), 3.6), ball('white*', (q[0] - 2, q[1] + 2, 8), 1.5)) for q in p]

# ------------------------------------------------------------------------------------------------ the tile behind it, lamp, camera, the renders
def tile():
    """a frame of the colour of its owner round a dark panel: the picture throws its shadow on it"""
    plate('panel', rrect(29, 29, 6), 1.5, z=-13); tube('rim', rrect(28.9, 28.9, 7), 2.2, soft=False, closed=True, n=12).location.z -= 11
def stage(out):
    S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 12; S.cycles.use_denoising = False; S.cycles.max_bounces = 2; S.cycles.pixel_filter_type = 'BOX'; S.render.resolution_x = S.render.resolution_y = SIZE * SS; S.render.film_transparent = True; S.render.threads_mode = 'FIXED'; S.render.threads = 2; S.render.use_persistent_data = False
    S.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = SIZE; cam.location = (0, 0, 200); cam.data.clip_end = 500; S.collection.objects.link(cam); S.camera = cam
    for d, e, a in (((-.50, .66, .62), 3.0, 1), ((.7, -.1, .6), .45, 30)):
        L = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); L.data.energy = e; L.data.angle = math.radians(a); L.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); S.collection.objects.link(L)
    w = S.world or bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .22
    V = S.view_layers[0]; V.use_pass_z = V.use_pass_normal = V.use_pass_object_index = V.use_pass_material_index = V.use_pass_diffuse_direct = V.use_pass_diffuse_indirect = True
    S.use_nodes = True; T = S.node_tree; T.nodes.clear(); R = T.nodes.new('CompositorNodeRLayers'); F = T.nodes.new('CompositorNodeOutputFile'); F.base_path = out; F.format.file_format = 'OPEN_EXR'; F.format.color_depth = '32'; F.format.color_mode = 'RGB'; F.file_slots.clear()
    for n, s in (('z', 'Depth'), ('n', 'Normal'), ('ob', 'IndexOB'), ('ma', 'IndexMA'), ('dd', 'DiffDir'), ('di', 'DiffInd')): F.file_slots.new(n); T.links.new(R.outputs[s], F.inputs[n])
def read(p): im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], -1)[::-1, :, :3].copy(); bpy.data.images.remove(im); os.remove(p); return a

if __name__ == '__main__':
    OUT, COL, NAMES = sys.argv[sys.argv.index('--') + 1], json.load(open(sys.argv[sys.argv.index('--') + 2])), sys.argv[sys.argv.index('--') + 3:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    tmp = os.path.join(OUT, 'tmp_' + NAMES[0]); os.makedirs(tmp, exist_ok=True); stage(tmp + os.sep); S = bpy.context.scene
    for k in NAMES:
        IDS[0] = 0; del STACK[1:]; LOCK[0] = False
        try:
            tile(); I[k](); S.render.filepath = os.path.join(OUT, k + '.png'); bpy.ops.render.render(write_still=True); f = '%04d.exr' % S.frame_current; r = {n: read(os.path.join(tmp, n + f)) for n in ('z', 'n', 'ob', 'ma', 'dd', 'di')}
            np.savez_compressed(os.path.join(OUT, k + '.npz'), z=r['z'][..., 0], n=r['n'], ob=r['ob'][..., 0].round().astype(np.int16), ma=r['ma'][..., 0].round().astype(np.int16), lit=(r['dd'] + r['di']).mean(-1), mats=np.array(MATS)); print('ICON', k)
        except Exception as e: import traceback; print('FAILED', k, repr(e)); traceback.print_exc(limit=-3)
        for o in list(S.collection.objects):
            if o.type == 'MESH': me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    os.rmdir(tmp) if not os.listdir(tmp) else None
