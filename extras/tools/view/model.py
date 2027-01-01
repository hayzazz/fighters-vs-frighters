"""Frames straight from the 3D model, without building the whole sheet: for trying out poses.
    python3 extras/tools/view/model.py out.png zoom columns name row:frames ...
    python3 extras/tools/view/model.py /tmp/a.png 2 5 baron charge:0,2,4 toss:*"""
import os, sys; T_ = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tools'); sys.path[:0] = [os.path.join(T_, 'r3d'), T_]
import build3d as B
from PIL import Image
out, z, C, name = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; N = {r[0]: r[1] for r in B.rowsof(B.table(), name)}; L = []
for a in sys.argv[5:]:
    r, f = a.split(':')
    for i in range(N[r]) if f == '*' else map(int, f.split(',')): im = B.one((name, r, i, N[r])); L.append(im[0] if isinstance(im, tuple) else im)
bb = [(min if k < 2 else max)(i.getbbox()[k] for i in L) for k in range(4)]; w, h = (bb[2] - bb[0]) * z, (bb[3] - bb[1]) * z; S = Image.new('RGB', (w * C, h * ((len(L) + C - 1) // C)), (92, 88, 104))
for k, i in enumerate(L): j = i.crop(bb).resize((w, h), 0); S.paste(j, (k % C * w, k // C * h), j)
S.save(out); print(S.size)
