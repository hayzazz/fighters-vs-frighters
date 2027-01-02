"""The campaign map (v67): ten places as little islands of land, the bosses who wait there, the land itself in two shapes (on its side and upright) and the fog that lies over whatever is not known yet.
    python3 extras/tools/r3d/mapart.py      -> art/map/, then tools/pack.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, props3d, props4, props5, sheets
from PIL import Image
import bgcore
K = [1.0]; SMALL = 1.0
def small(yaw=24, pitch=9, S=1.0): return bgcore.Scene(S * K[0], yaw, max(pitch, 16))
for m in (props3d, props4, props5): m.scene = small
A = props5
ZK = .74; SW, SH, AX, AY = 144, 146, 72, 116      # one place: size, and the middle of its ground
LAND = dict(grave=('#3f5138', '#4a3a34'), desert=('#a8743c', '#8a5a34'), forest=('#2f5236', '#3a3426'), cave=('#4e3f66', '#3a2f50'), lab=('#4a5a5c', '#3a484c'), farm=('#6a4a34', '#54603a'), village=('#4a6048', '#5c5246'), port=('#5a686a', '#4a565a'), hell=('#4a2428', '#341a20'), heaven=('#8a8c98', '#74767f'), swamp=('#2c4630', '#4a3a28'), castle=('#4a5068', '#383d52'), carnival=('#5e4a3c', '#6a5a34'), sector=('#7a6248', '#5c4a3a'))
IDS = list(LAND)
def hx(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
def ground(k, seed):
    """a patch of land seen from above at a slant, with an edge of earth below it"""
    a, b = map(hx, LAND[k]); Y, X = np.mgrid[0:SH, 0:SW].astype(float); n = bgcore.fbm(X, Y * 2.2, 26, seed); n2 = bgcore.fbm(X, Y * 2.2, 9, seed + 5); ang = np.arctan2((Y - AY) * 2.4, X - AX); rr = np.hypot((X - AX) / (80 * ZK), (Y - AY) / (31 * ZK)); lim = 1 + .07 * np.sin(ang * 5 + seed) + .05 * np.sin(ang * 9 + seed * 2)
    on = rr < lim; im = np.zeros((SH, SW, 4), np.uint8); c = np.where((n > .53)[..., None], b, a); c = c * np.where(n2 > .62, 1.16, np.where(n2 < .36, .84, 1))[..., None]; c[(rr > lim - .07) & on] *= 1.18
    if k == 'port': c[on & (Y < AY - 6)] = np.where((np.sin(Y * 1.9 + np.sin(X / 9) * 1.4) > .72)[..., None], hx('#3f7c82'), hx('#1f4a55'))[on & (Y < AY - 6)]
    if k == 'swamp': v = (n > .58) & (Y > AY - 14); c[v & on] = np.where((np.sin(Y * 1.9 + np.sin(X / 9) * 1.4) > .8)[..., None], hx('#4c7a68'), hx('#1c302c'))[v & on]
    if k == 'hell': v = np.abs(n - .5) < .022; c[v & on] = hx('#ff9a3a')
    if k == 'heaven': v = np.abs(n - .5) < .014; c[v & on] = hx('#c8402e')
    if k == 'lab': v = (n > .6) & (Y > AY); c[v & on] = hx('#58c850')
    im[on, :3] = np.clip(c[on], 0, 255); im[on, 3] = 255; h = 7
    for d in range(1, h + 1):      # the edge
        s = np.roll(on, d, 0); s[:d] = False; e = s & (im[..., 3] == 0); im[e, :3] = np.clip(b * (.62 if d < 4 else .46), 0, 255); im[e, 3] = 255
    f = im[..., 3] > 0; o = ~f & (np.roll(f, 1, 0) | np.roll(f, -1, 0) | np.roll(f, 1, 1) | np.roll(f, -1, 1)); o[:3] = False; im[o] = (13, 10, 18, 255); return Image.fromarray(im, 'RGBA')
def put(im, r, x, y):
    p, ax, ay = r[0], r[1], r[2]
    if isinstance(p, list): p = p[0]
    im.alpha_composite(p, (0, 0)) if 0 else None
    X, Y = int(round(AX + x * ZK - ax)), int(round(AY + y * ZK - ay)); t = Image.new('RGBA', im.size); t.paste(p, (X, Y)); im.alpha_composite(t)
def at(k, f, *a, **q):
    K[0] = k * SMALL; r = f(*a, **q)
    if not isinstance(r[0], (Image.Image, list)): r = props3d.fin(r[0], r[1], 420, 420, 210, 350)      # (some of them hand back the model instead of a picture)
    return r
def frames(r): return r
import stages as ST
def keep():
    """the castle seen from far away: four towers with pointed hats, a gate, a few lit windows"""
    s = props3d.scene(26, 12, .62); m = bgcore.Mats(st='#6a7088', st2='#555a70', roof='#3a3450', dark='#10121c', lit=dict(c='#8ac0ff', flat=True), flag='#8a2434'); B = props3d.bricks(9, 6, 3, .2, .12); V = bgcore.V
    s.group(); props3d.box(s, m('st'), -40, 0, -16, 40, 50, 16, .4); s.tex.append(({s.g}, B)); [(s.group(), props3d.box(s, m('st'), x, 50, -17, x + 6, 56, -11, .3)) for x in range(-38, 38, 11)]
    for x, z, h, r in ((-42, -12, 84, 12), (42, -12, 74, 12), (-16, 12, 112, 13), (22, 14, 98, 11)): s.group(1); s.cone(m('st2'), V(x, 0, z), V(x, h, z), r, r * .94); s.tex.append(({s.g}, B)); s.group(); s.cone(m('roof'), V(x, h, z), V(x, h + r * 2.6, z), r * 1.35, .5); s.group(); s.box(m('lit' if x != 42 else 'dark'), V(x, h - 16, z - r), (2.4, 4.4, 1), rd=.2)
    s.group(); s.ell(m('dark'), V(0, 12, -16), (10, 17, 2)); s.group(); s.cone(m('st2'), V(-16, 140, 12), V(-16, 162, 12), .9); s.group(); s.tri(m('flag'), V(-16, 161, 12), V(-16, 150, 12), V(6, 154, 12), .6); return s, m
def s16(n, k, i=0):
    """a moving piece of the Sinister Sector, made small"""
    import json; d = os.path.join(sheets.ART, 'stages'); p = next(q for q in json.load(open(os.path.join(d, 'props_16.json'))) if q['s'].endswith('_' + n)); c = p.get('cols') or p['n']; w, h = p['w'], p['h']; im = Image.open(os.path.join(d, p['s'] + '.png')).convert('RGBA').crop((i % c * w, i // c * h, (i % c + 1) * w, (i // c + 1) * h)); b = im.getbbox(); c = im.crop(b); im = Image.new('RGBA', (c.width + 12, c.height + 12)); im.paste(c, (6, 6)); im = shrink(im, k); return im, im.width // 2, im.height - 3
PLACES = dict(
    sector=lambda: [(s16('ship', .42), 14, -8), (s16('tower', .36), -52, -4), (s16('radar', .42), 54, 6), (s16('sign1', .36), -16, 17), (s16('sign4', .4), 22, 18)],
    grave=lambda: [(at(.42, A.dead_tree, 3), -42, -12), (at(.62, A.mausoleum), 8, -9), (at(.6, A.tomb, 'cross', 2), 52, 2), (at(.6, A.tomb, 'round', 4), -22, 10), (at(.6, A.tomb, 'round', 7), 34, 14), (at(.6, A.lantern), 12, 15)],
    desert=lambda: [(at(.62, A.pyramid, 92, 104, 1), 10, -8), (at(.5, A.glyph_obelisk), -48, 4), (at(.55, A.cactus, 2), 56, 8), (at(.5, A.jackal), -16, 14), (at(.5, A.urn), 28, 16)],
    forest=lambda: [(at(.62, A.pine, 2), -50, -8), (at(.42, A.big_tree, 1, 24, 230), -14, -10), (at(.42, A.big_tree, 2, 22, 210), 26, -13), (at(.6, A.pine, 5), 54, 2), (at(.7, A.mushroom, 3), -30, 14), (at(.6, A.log, 1), 20, 14), (at(.8, A.fern, 2), 48, 16)],
    cave=lambda: [(at(.75, A.spike, 2, 118, 34), -34, -8), (at(.8, A.spike, 5, 96, 30), 36, -10), (at(.82, A.mine), 2, 0), (at(.8, A.crystals, 1), -46, 12), (at(.7, A.crystals, 3, 40, 5, '#4a7ae0'), 46, 14)],
    lab=lambda: [(at(.52, A.house, 1), 4, -8), (at(.6, A.coil), -52, 2), (at(.52, A.tank, None, 'g') if 0 else at(.7, A.coil, .5), 56, 6), (at(.6, A.bin_) if 0 else at(.7, A.bookpile), -20, 17)],
    farm=lambda: [(at(.52, A.barn), -14, -7), (at(.44, A.silo), 40, -11), (at(.62, A.scarecrow), 50, 13), (at(.7, A.pumpkin, 1, 9, 1), -40, 16), (at(.7, A.pumpkin, 2, 8), 16, 17), (at(.6, A.hay), -4, 14)],
    village=lambda: [(at(.5, A.bamboos, 2), -58, -8), (at(.52, A.minka), -8, -8), (at(.52, A.torii), 42, 8), (at(.62, A.toro), -42, 14), (at(.6, A.bamboos, 4, 5, 40, 120), 66, -4)],
    port=lambda: [(at(.52, A.ship), 2, 2), (at(.6, A.lighthouse), 60, -12), (at(.6, A.crate), -44, 16), (at(.6, A.barrel), -26, 19), (at(.6, A.bollard), 40, 18)],
    hell=lambda: [(at(.62, A.volcano, 3, 128, 92), 2, -8), (at(.7, A.obsidian, 2, 70, 11), -58, 4), (at(.7, A.obsidian, 4, 58, 10), 58, 6), (at(.6, A.brazier), 30, 16), (at(.55, A.carcass), -24, 18)],
    heaven=lambda: [(at(.6, A.temple), -6, -10), (at(.6, A.heaven_arch), 30, 6), (at(.6, A.column, 3, 80) if 0 else at(.55, A.angel, 'slump', 1), -42, 14)],
    swamp=lambda: [(at(.30, ST.swamptree, 31, 26, 340), -50, -10), (at(.27, ST.swamptree, 34, 26, 340), 52, -8), (at(.62, ST.hut), 4, -4), (at(.7, ST.cattail, 3), -30, 14), (at(.7, ST.cattail, 6), 34, 16), (at(.8, A.mushroom, 3, 1.0, '#7a5ac8'), -8, 17)],
    carnival=lambda: [(at(.40, ST.ferris), 34, -12), (at(.30, ST.coaster, 2, 330, False), -66, -8), (at(.50, ST.bigtop, 1, 92, 62, 116), -14, 4), (at(.46, ST.stall, 1), 50, 14), (at(.42, ST.poleflag), -56, 12)],
    castle=lambda: [(at(1.0, keep), 2, -2), (at(.6, A.tomb, 'cross', 2), -52, 12), (at(.42, A.dead_tree, 5), 56, 4)],
)
BOSS = [('zombie_boss', .72), ('pharaoh_boss', .78), ('werewolf_boss', .8), ('vampire_boss', .82), ('frank', .62), ('jack', .62), ('shinigami', .66), ('abyss_boss', .6), ('dragon_boss', .66), ('god', .42)]
BW, BH, BX, BY = 160, 126, 80, 118
def shrink(im, k):      # smaller, but still flat pixels with a dark outline
    a = np.array(im).astype(float); a[..., :3] *= a[..., 3:] / 255; s = np.array(Image.fromarray(a.astype(np.uint8), 'RGBA').resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.BOX)).astype(float); on = s[..., 3] > 120; c = np.where(on[..., None], s[..., :3] * 255 / np.maximum(s[..., 3:], 1), 0)
    n = np.array(im.convert('RGB').resize((s.shape[1], s.shape[0]), Image.NEAREST)); c = c * .6 + n * .4; o = np.zeros(s.shape, np.uint8); o[on, :3] = (np.clip(c, 0, 255)[on] // 10 * 10 + 4).clip(0, 255); o[on, 3] = 255
    e = ~on & (np.roll(on, 1, 0) | np.roll(on, -1, 0) | np.roll(on, 1, 1) | np.roll(on, -1, 1)); o[e] = (15, 12, 20, 255); return Image.fromarray(o, 'RGBA')
def boss(n, k):
    m, F = sheets.load('enemies', n); im = F['stand'][0].transpose(Image.FLIP_LEFT_RIGHT); ax = m['w'] - m['ax']; k *= 1.5 / m['res']; s = shrink(im, k); o = Image.new('RGBA', (BW, BH)); o.paste(s, (round(BX - ax * k), round(BY - m['ay'] * k))); return o
def land(w, h, seed=11):
    """the land by night, from above: sea all round, hills and dead woods, everything in a few dark tones"""
    Y, X = np.mgrid[0:h, 0:w].astype(float); e = bgcore.fbm(X, Y, 190, seed); d = bgcore.fbm(X, Y, 60, seed + 3); ed = np.minimum(np.minimum(X, w - X) / (w * .09), np.minimum(Y, h - Y) / (h * .09)); v = np.minimum(ed, 1.6) * .42 + e * .8 + d * .25; c = np.zeros((h, w, 3)); sea = v < .78
    for t, q in ((-9, '#0f1626'), (.6, '#131d30'), (.72, '#1a2a3e'), (.78, '#4a4450'), (.81, '#2b2636'), (1.0, '#302b38'), (1.14, '#363039'), (1.28, '#3d3640')): c[v >= t] = hx(q)
    wv = sea & (np.sin(Y * .9 + np.sin(X / 13 + Y / 31) * 2.2) > .93) & (bgcore.fbm(X, Y, 22, 4) > .55); c[wv] = hx('#2c4258'); moss = ~sea & (v > .83) & (bgcore.fbm(X, Y, 44, 21) > .56); c[moss] = c[moss] * .72 + hx('#2c4636') * .34; spk = ~sea & (v > .83) & (np.random.RandomState(3).rand(h, w) > .988); c[spk] *= 1.3
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).convert('RGBA'); r = np.random.RandomState(5); L = []
    for _ in range(int(w * h / 2600)): L.append((r.randint(20, w - 20), r.randint(30, h - 12)))
    K[0] = .3; T = [at(.3, A.dead_tree, i, 110, 7) for i in range(3)]; K[0] = .34; T += [at(.34, A.pine, i + 1) for i in range(3)]; K[0] = .4; T += [at(.4, A.spike, i + 1, 62, 26, '#4c4458') for i in range(3)]; T = T[:6] + [(p.crop((0, 0, p.width, int(p.height * .72))), ax, int(p.height * .7)) for p, ax, ay in T[6:]]
    grp = bgcore.fbm(X, Y, 80, 33)
    for x, y in sorted(L, key=lambda q: q[1]):
        if v[y, x] < .86: continue
        g = grp[y, x]; k = 0 if g < .47 else 3 if g < .57 else 6; p, ax, ay = T[k + r.randint(3)][:3]; p = bgcore.tint(p, '#211d30', .42); t = Image.new('RGBA', im.size); t.paste(p, (int(x - ax), int(y - ay))); im.alpha_composite(t)
    return im
def fog(w=480, h=480):
    """clouds that repeat in both directions, four flat tones"""
    g = np.zeros((h, w)); r = np.random.RandomState(8); Y, X = np.mgrid[0:h, 0:w].astype(float); out = np.zeros((h, w, 3)); out[:] = hx('#15111f')
    L = sorted([(r.randint(w), r.randint(h), r.randint(26, 58)) for _ in range(150)], key=lambda q: q[1])
    for x, y, s in L:
        dx = (X - x + w / 2) % w - w / 2; dy = (Y - y + h / 2) % h - h / 2; q = np.hypot(dx / 1.5, dy) / s; m = q < 1; lit = np.hypot((dx + s * .2) / 1.5, dy + s * .28) / s; out[m] = hx('#1b1629'); out[m & (lit < .86)] = hx('#231c33'); out[m & (lit < .58)] = hx('#2b233e'); 
    return Image.fromarray(out.astype(np.uint8)).convert('RGBA')
def write(name, F, w, h, ax, ay, row):
    s = Image.new('RGBA', (w * len(F), h)); [s.paste(f, (i * w, 0)) for i, f in enumerate(F)]; sheets.save('map', name, s, dict(w=w, h=h, ax=ax, ay=ay, res=1, rows=[[row, len(F), 1, False]]))
if __name__ == '__main__':
    P = []; SMALL = ZK
    for i, k in enumerate(IDS):
        im = ground(k, i * 7 + 3)
        for r, x, y in PLACES[k](): put(im, r, x, y)
        P.append(im)
    SMALL = 1.0; (Image.new('RGBA', (SW * 3, SH)), [P[-1].resize((SW * 4, SH * 4), 0).save('/tmp/place.png')])
    if 'one' in sys.argv: write('mapplace', P, SW, SH, AX, AY, 'p'); sys.exit()
    write('mapplace', P, SW, SH, AX, AY, 'p')
    a, b = land(960, 540), land(540, 960, 12); write('mapland', [a], 960, 540, 0, 0, 'l'); write('maplandp', [b], 540, 960, 0, 0, 'l'); write('mapfog', [fog()], 480, 480, 0, 0, 'f')
    S = Image.new('RGBA', (SW * 5, SH * 2 + 256 + 540), (60, 54, 70, 255)); [S.alpha_composite(p, (i % 5 * SW, i // 5 * SH)) for i, p in enumerate(P)]; S.paste(a.crop((0, 0, 880, 540)), (0, SH * 2 + 256)); S.save('/tmp/w/map.png')
