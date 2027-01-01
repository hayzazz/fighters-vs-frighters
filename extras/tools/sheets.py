"""The master artwork in art/: one labelled PNG per sprite plus a small .json that says how it is cut.
Every used frame sits inside a 1 px magenta box; the yellow ticks in the box mark the feet line and the body centre. Paint INSIDE the boxes, save, then run
    python3 extras/tools/pack.py
to rebuild the game's own (much smaller) sprite sheets in sprites/. The labels, boxes and ticks never reach the game."""
import json, os
from PIL import Image, ImageDraw, ImageFont

ART = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'art')
LABEL_W = 92
LABEL_BG, LABEL_FG, LABEL_DIM = (28, 22, 38, 255), (236, 226, 200, 255), (150, 140, 120, 255)
BOX, TICK = (255, 0, 255, 255), (255, 235, 60, 255)


def _font(size):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 'DejaVuSansMono.ttf'):
        try: return ImageFont.truetype(f, size)
        except Exception: pass
    return ImageFont.load_default()


def save(folder, name, strip, meta):
    """strip: the bare frames, one animation per row. meta: w h (frame size), ax ay (the point drawn at the feet), rows [[anim, frames, fps, loop], ...], res (sheet px per game unit), ..."""
    w, h, rows = meta['w'], meta['h'], meta['rows']; cw, ch = w + 2, h + 2
    out = Image.new('RGBA', (LABEL_W + max(r[1] for r in rows) * cw, len(rows) * ch)); d = ImageDraw.Draw(out); f1, f2 = _font(11), _font(9)
    for r, (anim, n, fps, loop) in enumerate(rows):
        y0 = r * ch; d.rectangle([0, y0, LABEL_W - 1, y0 + ch - 1], fill=LABEL_BG); d.line([(0, y0 + ch - 1), (LABEL_W - 1, y0 + ch - 1)], fill=(60, 50, 80, 255))
        d.text((4, y0 + ch // 2 - 12), anim[:11], font=f1, fill=LABEL_FG); d.text((4, y0 + ch // 2 + 2), '%d frame%s%s' % (n, '' if n == 1 else 's', ' loop' if loop else ''), font=f2, fill=LABEL_DIM)
        for i in range(n):
            x0 = LABEL_W + i * cw; out.paste(strip.crop((i * w, r * h, (i + 1) * w, (r + 1) * h)), (x0 + 1, y0 + 1)); d.rectangle([x0, y0, x0 + cw - 1, y0 + ch - 1], outline=BOX)
            tx, ty = x0 + 1 + max(0, min(w - 1, round(meta['ax']))), y0 + 1 + max(0, min(h - 1, round(meta['ay'])))
            for p in ((tx, y0), (tx, y0 + ch - 1), (x0, ty), (x0 + cw - 1, ty)): out.putpixel(p, TICK)
    os.makedirs(os.path.join(ART, folder), exist_ok=True); p = os.path.join(ART, folder, name); out.save(p + '.png'); json.dump(meta, open(p + '.json', 'w'))


def load(folder, name):
    """-> meta, {anim: [frame images]}"""
    p = os.path.join(ART, folder, name); meta = json.load(open(p + '.json')); im = Image.open(p + '.png').convert('RGBA'); w, h = meta['w'], meta['h']
    return meta, {a: [im.crop((LABEL_W + i * (w + 2) + 1, r * (h + 2) + 1, LABEL_W + i * (w + 2) + 1 + w, r * (h + 2) + 1 + h)) for i in range(n)] for r, (a, n, *_) in enumerate(meta['rows'])}
