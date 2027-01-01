"""The letters of the game: TeX Gyre Pagella Bold (a free Palatino, GUST Font License), traced dot by dot on a grid that is somewhat finer than the pixels of the pictures: they look like pixel letters, but stay easy to read. Every size has a set of its own.
   python3 make.py       writes night-<size>.woff2 next to this file and puts them into index.html as text, so that the game also opens straight from the disk"""
import base64, os, re, sys
from PIL import Image, ImageDraw, ImageFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
OUT = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(OUT, 'texgyrepagella-%s.otf')
CH = [chr(c) for c in range(32, 127)] + list('\u00a0\u00a9\u00b7\u00d7\u00e0\u00e4\u00e9\u00f6\u00fc\u2013\u2014\u2018\u2019\u201c\u201d\u2022\u2026\u2212\u221e')
SIZES = {12: 18, 14: 21, 17: 25, 21: 31, 28: 36, 42: 48, 64: 64}; U = 100      # size on the 960 x 540 picture: dots per em. Fewer dots = coarser. U = units per dot
def loops(on):
    """the outline of a set of cells: closed loops of corners, filled side always on the same hand"""
    E = {}
    for (x, y) in on:
        for a, b, n in (((x, y), (x + 1, y), (x, y - 1)), ((x + 1, y), (x + 1, y + 1), (x + 1, y)), ((x + 1, y + 1), (x, y + 1), (x, y + 1)), ((x, y + 1), (x, y), (x - 1, y))):
            if n not in on: E.setdefault(a, []).append(b)
    L = []
    while E:
        a = next(iter(E)); p = [a]; d = None
        while True:
            n = E[a]; k = 0
            if len(n) > 1 and d: k = next((i for i, b in enumerate(n) if (b[0] - a[0]) * d[1] - (b[1] - a[1]) * d[0] < 0), 0)      # where two cells touch at a corner: stay with the same one
            b = n.pop(k)
            if not n: del E[a]
            d = (b[0] - a[0], b[1] - a[1]); a = b
            if a == p[0]: break
            p.append(a)
        q = [p[i] for i in range(len(p)) if (p[i][0] - p[i - 1][0]) * (p[(i + 1) % len(p)][1] - p[i][1]) != (p[i][1] - p[i - 1][1]) * (p[(i + 1) % len(p)][0] - p[i][0])]; L.append(q)
    return L
def build(name_, size):
    f = ImageFont.truetype(SRC % 'bold', size); asc, desc = f.getmetrics(); G, M, C = {'.notdef': TTGlyphPen(None).glyph()}, {'.notdef': (size // 2 * U, 0)}, {}; up = round(size * .75); dn = size - up
    for ch in CH:
        n = 'u%04x' % ord(ch); C[ord(ch)] = n; adv = max(1, round(f.getlength(ch))); im = Image.new('1', (size * 3, size * 3)); ImageDraw.Draw(im).text((size, size), ch, 1, font=f, anchor='ls'); px = im.load(); on = {(x - size, y - size) for x in range(size * 3) for y in range(size * 3) if px[x, y]}; p = TTGlyphPen(None)
        if name_ < 18 and ch not in ' \u00a0': adv = max(adv, max((x for x, y in on), default=0) + 2)      # one free dot after every letter, or small words run together
        for l in loops(on):
            for i, (x, y) in enumerate(l): (p.moveTo if i == 0 else p.lineTo)((x * U, -y * U))
            p.closePath()
        G[n] = p.glyph(); M[n] = (adv * U, min((x for x, y in on), default=0) * U)
    b = FontBuilder(size * U, isTTF=True); b.setupGlyphOrder(list(G)); b.setupCharacterMap(C); b.setupGlyf(G); b.setupHorizontalMetrics(M); b.setupHorizontalHeader(ascent=asc * U, descent=-desc * U); name = 'Night %d' % name_
    b.setupNameTable(dict(familyName=name, styleName='Regular', uniqueFontIdentifier=name, fullName=name, psName=name.replace(' ', ''), version='1.0', copyright='Traced from TeX Gyre Pagella by B. Jackowski and J. M. Nowacki (GUST e-foundry). GUST Font License.'))
    b.setupOS2(sTypoAscender=asc * U, sTypoDescender=-desc * U, usWinAscent=asc * U, usWinDescent=desc * U, sTypoLineGap=0); b.setupPost(); b.font.flavor = 'woff2'; os.makedirs(OUT, exist_ok=True); o = os.path.join(OUT, 'night-%d.woff2' % name_); b.save(o); return os.path.getsize(o)
if __name__ == '__main__':
    print({s: build(s, n) for s, n in SIZES.items()}); p = os.path.join(OUT, '..', '..', '..', 'index.html'); h = open(p).read(); h = re.sub(r'  @font-face \{ font-family:"Night[^\n]*\n', '', h)
    F = ''.join('  @font-face { font-family:"Night %d"; font-weight:100 900; src:url(data:font/woff2;base64,%s) format("woff2"); }\n' % (s, base64.b64encode(open(os.path.join(OUT, 'night-%d.woff2' % s), 'rb').read()).decode()) for s in SIZES)
    m = '  /* the letters of the whole game: tools/font/make.py */\n'; assert h.count(m) == 1; open(p, 'w').write(h.replace(m, m + F))
