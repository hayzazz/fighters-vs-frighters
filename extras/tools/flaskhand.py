"""The flask in Jasper's hand shows which one he throws next. This cuts the liquid (the glowing ring of the bombs of his other look) out of his finished sheets and paints it in the colours of each flask.
The game lays the picture over him: art/effects/jflask_<kind> and jflask_<kind>_v, with the same rows and frames as he has.
    python3 extras/tools/flaskhand.py        after every change to his sheets, before tools/pack.py"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sheets

LIQ = ((0x21, 0x63, 0x22), (0x28, 0x90, 0x25), (0x5c, 0xdc, 0x3c), (0xae, 0xf9, 0x78))      # the four greens of the liquid in his sheet, dark to light. Nothing else on him has them
COL = dict(boom=('6e1016', 'a21618', 'f03c30', 'ff907a'), flame=('8a3408', 'c4560c', 'fc8c20', 'ffb84e'), poison=('216322', '289025', '5cdc3c', 'aef978'), freeze=('1c3763', '3170c2', '5cacf8', 'a8dcff'), shock=('8a640a', 'b58810', 'fcd834', 'fff39d'))
OUT = ('smelee', 'srange', 'special', 'range', 'jrange', 'block', 'win', 'grab', 'ghit', 'throw', 'held', 'getup')      # rows in which that hand is empty or holds something else
RGB = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def liquid(f, look, hand):
    """-> which pixels belong to it, and how light each is (0 .. 3)"""
    a = np.array(f.convert('RGBA')).astype(int); r, g, b, al = (a[..., k] for k in range(4)); lev = np.zeros(r.shape)
    if not look:
        on = np.zeros(r.shape, bool)
        for k, c in enumerate(LIQ): q = (r == c[0]) & (g == c[1]) & (b == c[2]) & (al > 0); on |= q; lev[q] = k
        return on, lev
    y, x = np.mgrid[:r.shape[0], :r.shape[1]]; near = np.hypot(x - hand[0], y - hand[1] - 3) < 11      # his computer has the same colour: only what is at the hand
    on = near & (al > 200) & (b > r + 60) & (g > r + 50); lev[on] = np.interp(g[on], (90, 136, 224, 246), (0, 1, 2, 3)); return on, lev


def main():
    for look in ('', '_v'):
        m, F = sheets.load('fighters', 'jasper' + look); w, h, rows = m['w'], m['h'], m['rows']
        for kind, C in COL.items():
            C = np.stack([RGB(c) for c in C]); S = Image.new('RGBA', (w * max(q[1] for q in rows), h * len(rows)))
            for j, (row, n, *_) in enumerate(rows):
                if row in OUT or look and row == 'dead': continue      # (on the floor the computer lies at that hand)
                for i, f in enumerate(F[row]):
                    H = m['hands'].get(row); hand = (m['ax'] + H[i * 4 + 2], m['ay'] - H[i * 4 + 3]) if H else (-99, -99); on, lev = liquid(f, look, hand); o = np.zeros((h, w, 4), np.uint8)
                    for k in range(3): o[..., k] = np.where(on, np.interp(lev, range(4), C[:, k]), 0)
                    o[..., 3] = on * 255; S.paste(Image.fromarray(o, 'RGBA'), (i * w, j * h))
            sheets.save('effects', 'jflask_' + kind + look, S, dict(w=w, h=h, ax=m['ax'], ay=m['ay'], res=m['res'], rows=rows))


if __name__ == '__main__': main()
