"""Blender side of the aliens of the Sinister Sector: the bones and the soft shapes that aliens3d.py is made of (solid shapes come from icons3d.py).
Model space: x = where he looks, y = up, z = towards the camera (his right side), the point he stands on = (0, 0, 0), 1 unit = 1 pixel of the sprite. view() turns it the way all sprites are seen (core.YAW, core.PITCH)."""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import icons3d as I
from icons3d import ball, box, tube, cyl, torus, lathe, ridge, plate, puff, STACK, IDS, LOCK, MATS, sin, cos
V = lambda *a: Vector(a)
DRY = [False]                         # True: only the bones are worked out, nothing is built
_mesh = I.mesh
def _m(m, verts, faces, smooth=True): return _Nothing() if DRY[0] else _mesh(m, verts, faces, smooth)
class _Nothing:
    def __getattr__(s, k): return _Nothing()
    def __setattr__(s, k, v): pass
    def __call__(s, *a, **k): return _Nothing()
    def __matmul__(s, o): return s
    def __iter__(s): return iter(())
I.mesh = _m

def view(yaw=38, pitch=9):
    c, s, a, b = cos(yaw), sin(yaw), cos(pitch), sin(pitch); Y = Matrix(((c, 0, -s, 0), (0, 1, 0, 0), (s, 0, c, 0), (0, 0, 0, 1))); return Matrix(((1, 0, 0, 0), (0, a, -b, 0), (0, b, a, 0), (0, 0, 0, 1))) @ Y
RX = lambda a: Matrix.Rotation(math.radians(a), 4, 'X')
RY = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y')
RZ = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')
TR = lambda *a: Matrix.Translation(a if len(a) == 3 else a[0])
class at:
    """with at(M): everything in here is built in the frame M"""
    def __init__(s, M): s.M = M
    def __enter__(s): STACK.append(STACK[-1] @ s.M)
    def __exit__(s, *a): STACK.pop()
class whole:
    """with whole(): several pieces that count as one, no dark line between them"""
    def __enter__(s): s.was = LOCK[0]; IDS[0] += 0 if s.was else 1; LOCK[0] = True
    def __exit__(s, *a): LOCK[0] = s.was
def frame(x, y=V(0, 1, 0), o=V(0, 0, 0)):
    """the frame at o whose x axis points along x and whose y axis is as near to y as it can be"""
    x = x.normalized(); y = y - x * y.dot(x)
    if y.length < 1e-4: y = x.orthogonal()
    y = y.normalized(); z = x.cross(y); return Matrix(((x.x, y.x, z.x, o.x), (x.y, y.y, z.y, o.y), (x.z, y.z, z.z, o.z), (0, 0, 0, 1)))

def flesh(m, fn, vox=.85, smooth=5, k=.5):
    """everything fn builds grows together into one soft body. -> the object, its points still in the frame that holds now"""
    if DRY[0]: fn(); return None
    S = bpy.context.scene.collection; old = set(S.objects); was = LOCK[0]; n0 = IDS[0]; LOCK[0] = True; fn(); LOCK[0] = was; new = [o for o in S.objects if o not in old]; inv = STACK[-1].inverted(); vs, fs = [], []
    bpy.context.view_layer.update()
    for o in new:
        b = len(vs); M = inv @ o.matrix_world; d = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); vs += [M @ v.co for v in d.vertices]; fs += [tuple(b + i for i in p.vertices) for p in d.polygons]; me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    IDS[0] = n0 + (0 if was else 0); o = _mesh(m, vs, fs); o.matrix_world = Matrix.Identity(4); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox * (1.5 if os.environ.get('FAST') else 1); r.use_smooth_shade = True
    q = o.modifiers.new('s', 'SMOOTH'); q.factor = k; q.iterations = smooth; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); old_ = o.data; o.modifiers.clear(); o.data = me; bpy.data.meshes.remove(old_)
    me.materials.clear(); me.materials.append(I.material(m)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o.matrix_world = STACK[-1].copy(); return o
def paint(o, m, fn, F=None):
    """the faces for which fn(points) is true get the colour m. F = the frame the points are measured in (a limb: limb(a, b))"""
    if o is None or DRY[0]: return o
    me = o.data; c = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('center', c); c = c.reshape(-1, 3)
    if F is not None: J = np.array(F.inverted()); c = c @ J[:3, :3].T + J[:3, 3]
    hit = np.asarray(fn(c[:, 0], c[:, 1], c[:, 2])); M = I.material(m); names = [q.name for q in me.materials]
    if m not in names: me.materials.append(M); names.append(m)
    i = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', i); i[hit] = names.index(m); me.polygons.foreach_set('material_index', i); return o
def limb(a, b, up=V(0, 1, 0)): return frame(b - a, up, a)
def noise(x, y, z, f=.3, s=0):
    """soft blotches, -1 .. 1"""
    return (np.sin(x * f * 1.7 + s * 2.1 + 1.9 * np.sin(y * f + s)) + np.sin(y * f * 1.5 - s * 1.3 + 1.7 * np.sin(z * f * 1.2 + s * 3)) + np.sin(z * f * 1.9 + s + 1.5 * np.sin(x * f * .8 - s))) / 3
def spike(m, a, d, L, r, bow=None, n=5):
    """a thorn from a along d, bent towards bow"""
    d = V(*d).normalized(); a = V(*a); w = V(*(bow or (0, 0, 0))); return tube(m, [a + d * L * t + w * t * t for t in (i / n for i in range(n + 1))], [max(.12, r * (1 - t) ** .8) for t in (i / n for i in range(n + 1))], n=10)
def worm(m, a, d, L, r, wave=3, ph=0, n=12, tip=.25, up=V(0, 1, 0), curl=None):
    """a tendril: starts at a along d, waves, gets thin"""
    d = V(*d).normalized(); F = frame(d, up); P = []
    for i in range(n + 1): t = i / n; w = wave * t ** .8; P.append(V(*a) + d * L * t + F.col[1].xyz * w * math.sin(math.tau * (t * 1.15 - ph)) + F.col[2].xyz * w * .7 * math.cos(math.tau * (t * .9 - ph)) + (V(*curl) * t * t if curl else V(0, 0, 0)))
    tube(m, P, [r * ((1 - i / n) * (1 - tip) + tip) * (1 if i < n else .3) for i in range(n + 1)], n=12); return P

def ik(a, b, l1, l2, pole):
    v = b - a; L = max(v.length, 1e-6); d = v / L; L = min(max(L, abs(l1 - l2) + .5), (l1 + l2) * .992); e = a + d * L; x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); p = pole - d * pole.dot(d); return a + d * x + p.normalized() * h, e
class Rig:
    """the bones of somebody on two legs. p: px py pelvis, lean bend (degrees forward: hip, chest), twist (the near shoulder comes forward), open (the chest turns to the camera), nod (head, forwards), turn (head, towards the camera), fn ff = near and far foot (x, y, tilt, z),
    hn hf = near and far hand, measured from the shoulder (x, y, z outwards), en ef = where the elbow points, rot rx ry = the whole body (falls over backwards when rot grows)"""
    D = dict(px=0, py=0, lean=0, bend=0, twist=0, nod=0, turn=0, tilt=0, fn=(4, 0, 0, 0), ff=(-4, 0, 0, 0), hn=(4, -40, 3), hf=(4, -40, 3), en=(-1, -.3, .35), ef=(-1, -.3, .35), rot=0, rx=0, ry=0, grip=.35, open=0, jaw=0)
    def __init__(s, p, leg=(26, 26), hip=5, torso=30, chest=.55, sw=11, arm=(24, 24), neck=8, ank=4, drop=0):
        s.p = q = dict(Rig.D, **p); s.root = TR(q['rx'], q['ry'], 0) @ TR(q['px'], leg[0], 0) @ RZ(q['rot']) @ TR(-q['px'], -leg[0], 0); H = leg[0] + leg[1] + ank - 1.5 - drop
        s.pel = P = TR(q['px'], H + q['py'], 0) @ RY(.35 * (q['twist'] - q['open'])); s.T = T = P @ RY(.65 * (q['twist'] - q['open'])) @ RZ(-q['lean']); s.C = C = T @ TR(0, torso * chest, 0) @ RZ(-q['bend']); up = torso * (1 - chest); s.N = C @ TR(0, up, 0); s.H = s.N @ RZ(-q['nod'] + .45 * (q['lean'] + q['bend'])) @ RY(-q['turn'] - .6 * (q['twist'] - q['open'])) @ RX(q['tilt']) @ TR(0, neck, 0)
        s.leg, s.arm, s.tw, s.tip, s.mark, s.fing = {}, {}, q['twist'], {}, {}, {}
        for sd, f, h, e in ((1, q['fn'], q['hn'], q['en']), (-1, q['ff'], q['hf'], q['ef'])):
            f = (*f, 0, 0, 0)[:4]; a = P @ V(0, 0, hip * sd); an = V(f[0], ank + f[1], (hip * 1.15 + f[3]) * sd); k, an = ik(a, an, *leg, V(1, 0, .12 * sd)); s.leg[sd] = (a, k, an, f[2])
            sh = C @ V(0, up * .78, sw * sd); R = RY(.5 * q['twist'] - .25 * q['open']); w = sh + (R @ V(h[0], h[1], h[2] * sd)); el, w = ik(sh, w, *arm, R @ V(e[0], e[1], e[2] * sd)); s.arm[sd] = (sh, el, w)
    def hand(s, sd, up=None):
        """the frame of a hand: x = along the forearm, y = the back of the hand"""
        a, e, w = s.arm[sd]; return frame(w - e, up if up is not None else V(0, 1, .3 * sd), w)
def world(M, p): return tuple(STACK[-1] @ M @ V(*p))
def lerp(a, b, t):
    if isinstance(a, tuple): return tuple(lerp(x, y, t) for x, y in zip(a, (*b, *a[len(b):])))
    return a if a is None or b is None else a + (b - a) * t
def keys(K, i, base=None):
    """K = one dict of values per picture (only what changes: the rest stays as it was before); i may lie between two pictures"""
    full, cur = [], dict(Rig.D, **(base or {}))
    for k in K: cur = dict(cur, **k); full.append(cur)
    a = max(0, min(len(full) - 1, int(math.floor(i)))); b = min(len(full) - 1, a + 1); t = i - math.floor(i) if i >= 0 else 0; return full[a] if t < 1e-6 else {k: lerp(full[a].get(k), full[b].get(k, full[a].get(k)), t) for k in full[a]}
def step(u, A=14, lift=7, z=0):
    """one foot of a walk, u = 0..1: half the time on the floor going back, half the time in the air coming forward"""
    u %= 1
    if u < .5: return (A - 4 * A * u, 0, 0, z)
    t = (u - .5) * 2; return (-A + 2 * A * t, lift * math.sin(math.pi * t), -26 * math.sin(math.pi * t) * (1 - t) + 10 * t * t * (1 - t) * 4, z)

def setup(out, W, H, ax, ay, SS):
    I.SIZE, I.SS = max(W, H), SS; I.stage(out + os.sep); S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y = W * SS, H * SS; S.cycles.samples = 6; S.render.threads = int(os.environ.get('BTHREADS', 1)); cam = S.camera; cam.location = (W / 2 - ax, ay - H / 2, 900); cam.data.clip_end = 2000; cam.data.ortho_scale = max(W, H)
def shoot(path, tmp, extra):
    S = bpy.context.scene; S.render.filepath = os.path.join(tmp, 'x.png'); bpy.ops.render.render(write_still=False); f = '%04d.exr' % S.frame_current; r = {n: I.read(os.path.join(tmp, n + f)) for n in ('z', 'n', 'ob', 'ma', 'dd', 'di')}
    np.savez_compressed(path, z=r['z'][..., 0].astype(np.float32), n=r['n'].astype(np.float16), ob=r['ob'][..., 0].round().astype(np.int16), ma=r['ma'][..., 0].round().astype(np.int16), lit=(r['dd'] + r['di']).mean(-1).astype(np.float16), mats=np.array(MATS), **extra)
def clear():
    for o in list(bpy.context.scene.collection.objects):
        if o.type == 'MESH': me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    IDS[0] = 0; del STACK[1:]; LOCK[0] = False
